#!/usr/bin/env python3
"""Monte Carlo check for a path board game (stdlib only, deterministic with --seed).

Reads a JSON board description, plays many simulated games and reports how long
games last, who wins, and how often a player is left far behind.  Use it to
check the lesson-length fit and the comeback mechanics BEFORE a real playtest.
It models movement and chance only; it cannot tell you whether the game is fun.

Input schema (all keys optional except "length"):

  length         int >= 3   number of squares, numbered 0..length-1 (0 = start).
  mode           "race"     first player to reach/pass square length-1 wins (default)
                 "timed"    board is a loop; the game stops after "rounds" rounds and the
                            player with most points wins (teacher calls time).
  players        int >= 2   (default 4)
  dice           {"faces": [..]}  face values, e.g. [1,2,3,4,5,6]; or {"sides": 6}.
                 A content die (planet die) is still a number die for this model.
  exact_finish   bool       race only: a roll that would pass the finish is wasted.
  rounds         int        timed mode: rounds to play (default 12).
  max_rounds     int        safety cap for race games (default 200).
  p_correct      float or list per player; chance a question is answered correctly
                 (default 0.7).  A list must have one value per player.
  points         [lo, hi]   points printed on a question card, uniform (default [1, 10]).
  help           {"prob": p, "helper_move": n}  when a player misses a question, with
                 probability p a peer helps: the answer counts as right and the
                 helper moves forward n squares (default off).
  catch_up       {"gap": g, "extra": n}  a player at least g behind the leader (squares in
                 race mode, points in timed mode) adds n to every roll (default off).
  far_gap        number     what "far behind" means (default: 25% of length in race mode,
                 10 points in timed mode).
  seconds_per_turn  number  your measured/estimated time for one turn; adds a minutes
                 estimate to the report.  Never assumed by the tool.
  squares        {"7": spec, ...}  special squares keyed by square number.  spec is a type
                 string or an object {"type": ..., ...}.  Types:
                   question  correct -> points (+ "reward_move"), wrong -> "wrong_move"
                             (both default 0)
                   chance    random pick from "outcomes" (list of {"move": n} /
                             {"skip": true} / {"extra": true}); default outcomes are
                             +2, -2 and an extra turn (placeholders: replace them)
                   bonus     move "move" squares (default +2)
                   penalty   move "move" squares (default -2)
                   move      move "move" squares (any sign)
                   jump      go to square "to" (ladder or snake)
                   skip      lose the next turn
                   extra     take another turn now
                   blank     nothing happens
Only one square effect is applied per landing (no chains).

Usage:
  python simulate_path.py board.json --games 5000 --seed 7
  python simulate_path.py board.json --json
"""
from __future__ import annotations

import argparse
import json
import random
import sys

SPECIAL_TYPES = {"question", "chance", "bonus", "penalty", "move", "jump", "skip", "extra", "blank"}
DEFAULT_CHANCE = [{"move": 2}, {"move": -2}, {"extra": True}]


class ConfigError(ValueError):
    pass


def normalise(cfg: dict) -> dict:
    """Validate the config and fill defaults.  Raises ConfigError with a clear message."""
    if not isinstance(cfg, dict):
        raise ConfigError("config must be a JSON object")
    length = cfg.get("length")
    if not isinstance(length, int) or length < 3:
        raise ConfigError("'length' must be an integer >= 3")
    mode = cfg.get("mode", "race")
    if mode not in ("race", "timed"):
        raise ConfigError("'mode' must be 'race' or 'timed'")
    players = cfg.get("players", 4)
    if not isinstance(players, int) or players < 2:
        raise ConfigError("'players' must be an integer >= 2")
    dice = cfg.get("dice", {"sides": 6})
    if "faces" in dice:
        faces = list(dice["faces"])
    else:
        sides = dice.get("sides", 6)
        if not isinstance(sides, int) or sides < 2:
            raise ConfigError("dice.sides must be an integer >= 2")
        faces = list(range(1, sides + 1))
    if not faces or not all(isinstance(f, int) and f >= 0 for f in faces) or max(faces) == 0:
        raise ConfigError("dice faces must be non-negative integers with at least one > 0")
    pc = cfg.get("p_correct", 0.7)
    if isinstance(pc, list):
        if len(pc) != players:
            raise ConfigError("'p_correct' list needs one value per player")
        skills = [float(x) for x in pc]
    else:
        skills = [float(pc)] * players
    if any(not 0 <= s <= 1 for s in skills):
        raise ConfigError("p_correct values must be between 0 and 1")
    pts = cfg.get("points", [1, 10])
    if len(pts) != 2 or pts[0] > pts[1]:
        raise ConfigError("'points' must be [lo, hi] with lo <= hi")
    squares = {}
    for key, spec in (cfg.get("squares") or {}).items():
        try:
            idx = int(key)
        except ValueError:
            raise ConfigError(f"square key {key!r} is not an integer")
        if not 0 <= idx < length:
            raise ConfigError(f"square {idx} is outside 0..{length - 1}")
        if isinstance(spec, str):
            spec = {"type": spec}
        stype = spec.get("type")
        if stype not in SPECIAL_TYPES:
            raise ConfigError(f"square {idx}: unknown type {stype!r}")
        if stype == "jump":
            if not isinstance(spec.get("to"), int) or not 0 <= spec["to"] < length:
                raise ConfigError(f"square {idx}: jump needs 'to' inside the board")
        squares[idx] = spec
    far = cfg.get("far_gap")
    if far is None:
        far = 0.25 * length if mode == "race" else 10
    return {
        "length": length, "mode": mode, "players": players, "faces": faces,
        "exact_finish": bool(cfg.get("exact_finish", False)),
        "rounds": int(cfg.get("rounds", 12)), "max_rounds": int(cfg.get("max_rounds", 200)),
        "skills": skills, "points": pts, "help": cfg.get("help"),
        "catch_up": cfg.get("catch_up"), "far_gap": far,
        "seconds_per_turn": cfg.get("seconds_per_turn"), "squares": squares,
    }


def play_game(c: dict, rng: random.Random) -> dict:
    n, length = c["players"], c["length"]
    race = c["mode"] == "race"
    finish = length - 1
    pos = [0] * n
    pts = [0] * n
    skip = [False] * n
    history: list[list[float]] = []  # metric per player at end of each round
    winner = None
    rounds_played = 0
    limit = c["max_rounds"] if race else c["rounds"]

    def metric(i):
        return pos[i] if race else pts[i]

    def move_to(i, target):
        if race:
            pos[i] = max(0, min(finish, target))
        else:
            pos[i] = target % length

    def ask(i):
        """Return True if the asker gets credit; may trigger a helper move."""
        ok = rng.random() < c["skills"][i]
        h = c["help"]
        if not ok and h and rng.random() < h.get("prob", 0):
            helper = rng.choice([j for j in range(n) if j != i])
            move_to(helper, pos[helper] + h.get("helper_move", 1))
            ok = True
        return ok

    def land(i):
        """Apply the effect of the square player i stands on.  Returns True for an extra turn."""
        spec = c["squares"].get(pos[i])
        if not spec:
            return False
        t = spec["type"]
        if t == "question":
            if ask(i):
                pts[i] += rng.randint(*c["points"])
                if spec.get("reward_move"):
                    move_to(i, pos[i] + spec["reward_move"])
            elif spec.get("wrong_move"):
                move_to(i, pos[i] + spec["wrong_move"])
        elif t == "chance":
            out = rng.choice(spec.get("outcomes") or DEFAULT_CHANCE)
            if out.get("move"):
                move_to(i, pos[i] + out["move"])
            if out.get("skip"):
                skip[i] = True
            if out.get("extra"):
                return True
        elif t == "bonus":
            move_to(i, pos[i] + spec.get("move", 2))
        elif t == "penalty":
            move_to(i, pos[i] + spec.get("move", -2))
        elif t == "move":
            move_to(i, pos[i] + spec.get("move", 0))
        elif t == "jump":
            move_to(i, spec["to"])
        elif t == "skip":
            skip[i] = True
        elif t == "extra":
            return True
        return False

    while rounds_played < limit and winner is None:
        rounds_played += 1
        for i in range(n):
            extra_turns = 0
            while True:
                if skip[i]:
                    skip[i] = False
                    break
                roll = rng.choice(c["faces"])
                cu = c["catch_up"]
                if cu and max(metric(j) for j in range(n)) - metric(i) >= cu["gap"]:
                    roll += cu.get("extra", 1)
                target = pos[i] + roll
                if race and target >= finish:
                    if c["exact_finish"] and target > finish:
                        target = pos[i]
                    else:
                        pos[i] = finish
                        winner = i
                        break
                if race:
                    pos[i] = target
                else:
                    pos[i] = target % length
                again = land(i)
                if race:
                    # a bonus square or a helper's bonus move can also reach the finish
                    done = [j for j in range(n) if pos[j] >= finish]
                    if done:
                        winner = i if i in done else done[0]
                        break
                if again and extra_turns < 3:
                    extra_turns += 1
                    continue
                break
            if winner is not None:
                break
        history.append([metric(j) for j in range(n)])

    if race:
        winners = [winner] if winner is not None else []
    else:
        top = max(pts)
        winners = [j for j in range(n) if pts[j] == top]
    return {"winners": winners, "rounds": rounds_played, "history": history,
            "finished": bool(winners) if race else True, "points": pts}


def percentile(sorted_vals, q):
    if not sorted_vals:
        return float("nan")
    k = (len(sorted_vals) - 1) * q
    lo = int(k)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def analyse(c: dict, games: int, seed: int) -> dict:
    rng = random.Random(seed)
    n = c["players"]
    rounds_list, wins = [], [0.0] * n
    unfinished = 0
    far_rounds = total_rounds = 0
    hopeless_mid = comeback = decided = 0
    margins = []
    for _ in range(games):
        g = play_game(c, rng)
        rounds_list.append(g["rounds"])
        if not g["winners"]:
            unfinished += 1
            continue
        for w in g["winners"]:
            wins[w] += 1 / len(g["winners"])
        h = g["history"]
        for snap in h:
            lead = max(snap)
            far_rounds += sum(1 for v in snap if lead - v >= c["far_gap"])
            total_rounds += n
        mid = h[max(0, len(h) // 2 - 1)] if len(h) >= 2 else h[0]
        lead = max(mid)
        if any(lead - v >= c["far_gap"] for v in mid):
            hopeless_mid += 1
        decided += 1
        last = min(mid)
        last_set = {j for j in range(n) if mid[j] == last}
        if len(last_set) < n and any(w in last_set for w in g["winners"]):
            comeback += 1
        if c["mode"] == "timed":
            ps = sorted(g["points"], reverse=True)
            margins.append(ps[0] - ps[1])
    rs = sorted(rounds_list)
    res = {
        "games": games, "seed": seed, "mode": c["mode"], "players": n,
        "rounds": {"p10": percentile(rs, .1), "median": percentile(rs, .5),
                   "p90": percentile(rs, .9)},
        "unfinished_rate": unfinished / games,
        "win_share": [w / max(1, decided) for w in wins],
        "first_seat_edge": wins[0] / max(1, decided) - 1 / n,
        "far_behind_round_share": far_rounds / total_rounds if total_rounds else 0.0,
        "games_with_a_hopeless_player_at_midpoint": hopeless_mid / max(1, decided),
        "comeback_rate": comeback / max(1, decided),
        "far_gap": c["far_gap"],
    }
    if margins:
        ms = sorted(margins)
        res["winning_margin_points"] = {"median": percentile(ms, .5), "p90": percentile(ms, .9)}
    spt = c.get("seconds_per_turn")
    if spt:
        res["minutes"] = {k: v * n * spt / 60 for k, v in res["rounds"].items()}
    return res


def render(res: dict) -> str:
    r = res["rounds"]
    lines = [
        f"Mode: {res['mode']}   players: {res['players']}   games: {res['games']}   seed: {res['seed']}",
        f"Rounds (every player has played once per round): p10 {r['p10']:.1f} | median {r['median']:.1f} | p90 {r['p90']:.1f}",
    ]
    if "minutes" in res:
        m = res["minutes"]
        lines.append(f"Minutes at your seconds_per_turn: p10 {m['p10']:.1f} | median {m['median']:.1f} | p90 {m['p90']:.1f}")
    else:
        lines.append("Minutes: not estimated (add seconds_per_turn from a real playtest).")
    if res["mode"] == "race":
        lines.append(f"Unfinished race games (hit max_rounds): {res['unfinished_rate']:.1%}")
    lines.append("Win share by seat: " + ", ".join(f"seat {i + 1} {w:.1%}" for i, w in enumerate(res["win_share"])))
    lines.append(f"First-seat edge vs fair share: {res['first_seat_edge']:+.1%}"
                 + ("  (mixed with skill gaps if p_correct is a list)" if res["mode"] == "timed" else ""))
    lines.append(f"'Far behind' = trailing the leader by >= {res['far_gap']:g}")
    lines.append(f"  share of player-rounds spent far behind: {res['far_behind_round_share']:.1%}")
    lines.append(f"  games with someone far behind at the midpoint: {res['games_with_a_hopeless_player_at_midpoint']:.1%}")
    lines.append(f"  comeback rate (winner was last at the midpoint): {res['comeback_rate']:.1%}")
    if "winning_margin_points" in res:
        w = res["winning_margin_points"]
        lines.append(f"Winning margin in points: median {w['median']:.1f} | p90 {w['p90']:.1f}")
    lines.append("Reading: a fair seat share is 1/players; a comeback rate near zero means the leader at the "
                 "midpoint almost always wins.  Treat these as design signals, then confirm with a real playtest.")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Simulate a path board game described in JSON "
                                 "(game length, win spread, comeback rate).")
    ap.add_argument("config", help="path to the board JSON (see module docstring for the schema)")
    ap.add_argument("--games", type=int, default=2000, help="number of simulated games (default 2000)")
    ap.add_argument("--seed", type=int, default=1, help="random seed for reproducible output (default 1)")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON instead of text")
    args = ap.parse_args(argv)
    if args.games < 1:
        ap.error("--games must be >= 1")
    try:
        with open(args.config, encoding="utf-8") as fh:
            cfg = normalise(json.load(fh))
    except (OSError, json.JSONDecodeError, ConfigError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    res = analyse(cfg, args.games, args.seed)
    print(json.dumps(res, indent=2) if args.json else render(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
