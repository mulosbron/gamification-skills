#!/usr/bin/env python3
"""Audit a gamification design against the game-engineering checklist.

Scores a design description for: Octalysis core-drive coverage, white-hat vs
black-hat balance, the four player types, the three-phase journey, the SAPS
reward mix, and a few structural basics (voluntary entry, measurement plan,
update plan). Deterministic, standard library only.

Usage:
    python audit_design.py design.json                 # Markdown report
    python audit_design.py design.json --format json   # machine-readable
    python audit_design.py --help

Input JSON schema:
{
  "name": "Reading Quest",                      # optional
  "voluntary": true,                            # can students opt out or choose?
  "measurement_plan": true,                     # is there a plan to measure outcomes?
  "update_plan": true,                          # is there a plan to revise the design?
  "mechanics": [
    {
      "name": "Weekly book vote",
      "drives": [1, 3],                         # Octalysis drives 1-8, or names
      "player_types": ["socializer", "explorer"],
      "phase": "scaffolding",                   # onboarding | scaffolding | endgame
      "rewards": ["power"]                      # status | access | power | stuff
    }
  ]
}

Drive names accepted (case-insensitive, spaces/hyphens/underscores ignored):
epic_meaning(1), accomplishment(2), empowerment(3), ownership(4), social(5),
scarcity(6), unpredictability(7), loss(8).
Player types: achiever, explorer, socializer, competitor (aliases: killer,
socialiser, socialite). Rewards: status, access, power, stuff.

Exit code is 0 unless the input is invalid (2). Gaps never change the exit code.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DRIVE_NAMES = {
    1: "Epic Meaning and Calling",
    2: "Development and Accomplishment",
    3: "Empowerment of Creativity and Feedback",
    4: "Ownership and Possession",
    5: "Social Influence and Relatedness",
    6: "Scarcity and Impatience",
    7: "Unpredictability and Curiosity",
    8: "Loss and Avoidance",
}
WHITE_HAT = (1, 2, 3)
BLACK_HAT = (6, 7, 8)

DRIVE_ALIASES = {
    "epicmeaning": 1, "meaning": 1, "epic": 1, "calling": 1, "purpose": 1,
    "accomplishment": 2, "development": 2, "achievement": 2, "progress": 2,
    "empowerment": 3, "creativity": 3, "feedback": 3, "autonomy": 3,
    "ownership": 4, "possession": 4,
    "social": 5, "relatedness": 5, "socialinfluence": 5,
    "scarcity": 6, "impatience": 6,
    "unpredictability": 7, "curiosity": 7,
    "loss": 8, "avoidance": 8, "lossavoidance": 8,
}
PLAYER_TYPES = ("achiever", "explorer", "socializer", "competitor")
PLAYER_ALIASES = {"killer": "competitor", "socialiser": "socializer",
                  "socialite": "socializer", "socialiser/socializer": "socializer"}
PHASES = ("onboarding", "scaffolding", "endgame")
REWARDS = ("status", "access", "power", "stuff")


class DesignError(ValueError):
    """Raised when the input JSON does not match the schema."""


def _norm(text: str) -> str:
    return "".join(ch for ch in str(text).lower() if ch.isalnum() or ch == "/")


def parse_drive(value) -> int:
    if isinstance(value, bool):
        raise DesignError(f"invalid drive: {value!r}")
    if isinstance(value, int):
        if 1 <= value <= 8:
            return value
        raise DesignError(f"drive number out of range 1-8: {value}")
    key = _norm(value)
    if key.isdigit() and 1 <= int(key) <= 8:
        return int(key)
    if key in DRIVE_ALIASES:
        return DRIVE_ALIASES[key]
    raise DesignError(f"unknown drive: {value!r}")


def parse_player(value) -> str:
    key = _norm(value)
    key = PLAYER_ALIASES.get(key, key)
    if key in PLAYER_TYPES:
        return key
    raise DesignError(f"unknown player type: {value!r}")


def parse_reward(value) -> str:
    key = _norm(value)
    if key in REWARDS:
        return key
    raise DesignError(f"unknown reward type: {value!r}")


def parse_phase(value):
    if value is None:
        return None
    key = _norm(value)
    if key in PHASES:
        return key
    raise DesignError(f"unknown phase: {value!r}")


def load_design(data: dict) -> dict:
    if not isinstance(data, dict):
        raise DesignError("top-level JSON must be an object")
    mechanics = data.get("mechanics")
    if not isinstance(mechanics, list) or not mechanics:
        raise DesignError("'mechanics' must be a non-empty list")
    parsed = []
    for i, m in enumerate(mechanics):
        if not isinstance(m, dict):
            raise DesignError(f"mechanics[{i}] must be an object")
        parsed.append({
            "name": str(m.get("name", f"mechanic {i + 1}")),
            "drives": sorted({parse_drive(d) for d in m.get("drives", [])}),
            "player_types": sorted({parse_player(p) for p in m.get("player_types", [])}),
            "phase": parse_phase(m.get("phase")),
            "rewards": sorted({parse_reward(r) for r in m.get("rewards", [])}),
        })
    return {
        "name": str(data.get("name", "Untitled design")),
        "voluntary": data.get("voluntary"),
        "measurement_plan": data.get("measurement_plan"),
        "update_plan": data.get("update_plan"),
        "mechanics": parsed,
    }


def audit(design: dict) -> dict:
    mechs = design["mechanics"]
    drive_counts = {d: 0 for d in DRIVE_NAMES}
    player_counts = {p: 0 for p in PLAYER_TYPES}
    phase_counts = {p: 0 for p in PHASES}
    reward_counts = {r: 0 for r in REWARDS}
    for m in mechs:
        for d in m["drives"]:
            drive_counts[d] += 1
        for p in m["player_types"]:
            player_counts[p] += 1
        if m["phase"]:
            phase_counts[m["phase"]] += 1
        for r in m["rewards"]:
            reward_counts[r] += 1

    gaps: list[str] = []
    notes: list[str] = []

    # Voluntary entry and plans.
    if design["voluntary"] is not True:
        gaps.append("Participation is not confirmed voluntary. Add an opt-out or a choice of path.")
    if design["measurement_plan"] is not True:
        gaps.append("No measurement plan. Decide which behavior and which human outcome you will track.")
    if design["update_plan"] is not True:
        gaps.append("No update plan. Gamification is revised from player response, not launched once.")

    # Drives.
    missing_drives = [d for d, n in drive_counts.items() if n == 0]
    white = sum(drive_counts[d] for d in WHITE_HAT)
    black = sum(drive_counts[d] for d in BLACK_HAT)
    if white == 0:
        gaps.append("No white-hat drive (meaning, accomplishment, empowerment). The design has nothing intrinsic.")
    if black == 0:
        gaps.append("No black-hat drive (scarcity, unpredictability, loss). Add a countdown, a hidden element or a status that must be defended so the mild pressure keeps people in flow.")
    elif white and black > white:
        gaps.append(f"Black-hat drives ({black}) outweigh white-hat ({white}). Expect short-term activity and later burnout; add meaning or creative choice.")
    for d in (1, 3, 5):
        if drive_counts[d] == 0:
            gaps.append(f"Drive {d} ({DRIVE_NAMES[d]}) is unused.")
    if len(missing_drives) > 4:
        notes.append(f"{8 - len(missing_drives)} of 8 drives are covered; most strong designs use at least five.")

    # Player types.
    for p in PLAYER_TYPES:
        if player_counts[p] == 0:
            gaps.append(f"Nothing is aimed at {p}s.")
    total_pt = sum(player_counts.values())
    if total_pt and max(player_counts.values()) / total_pt > 0.5:
        lead = max(player_counts, key=lambda k: player_counts[k])
        gaps.append(f"Over half the mechanics target {lead}s. Rebalance toward the other types.")

    # Phases.
    for ph, label in (("onboarding", "individual, easy, personal goals"),
                      ("scaffolding", "social comparison and cooperation"),
                      ("endgame", "mentoring, contributing, leading, advanced challenge")):
        if phase_counts[ph] == 0:
            gaps.append(f"No {ph} mechanic ({label}).")
    tagged = sum(phase_counts.values())
    if tagged < len(mechs):
        notes.append(f"{len(mechs) - tagged} mechanic(s) have no phase tag.")

    # Rewards.
    total_r = sum(reward_counts.values())
    if total_r == 0:
        gaps.append("No rewards listed. Name what players earn and rank it status, access, power, stuff.")
    else:
        if reward_counts["stuff"] / total_r > 0.5:
            gaps.append("More than half the rewards are stuff. Replace some with status, access or power.")
        if reward_counts["status"] == 0:
            gaps.append("No status reward (title, role, recognition).")
        if reward_counts["access"] + reward_counts["power"] == 0:
            gaps.append("No access or power reward (unlock something, choose something).")

    checks = [
        design["voluntary"] is True,
        design["measurement_plan"] is True,
        design["update_plan"] is True,
        white > 0 and black > 0 and black <= white,
        len(missing_drives) <= 3,
        all(player_counts[p] > 0 for p in PLAYER_TYPES),
        all(phase_counts[p] > 0 for p in PHASES),
        total_r > 0 and reward_counts["stuff"] / total_r <= 0.5,
        reward_counts["status"] > 0,
        reward_counts["access"] + reward_counts["power"] > 0,
    ]
    return {
        "name": design["name"],
        "mechanic_count": len(mechs),
        "drive_counts": {str(d): n for d, n in drive_counts.items()},
        "white_hat": white,
        "black_hat": black,
        "player_type_counts": player_counts,
        "phase_counts": phase_counts,
        "reward_counts": reward_counts,
        "score": sum(checks),
        "score_max": len(checks),
        "gaps": gaps,
        "notes": notes,
    }


def to_markdown(result: dict) -> str:
    lines = [f"# Design audit: {result['name']}", "",
             f"Score: {result['score']}/{result['score_max']} checks passed "
             f"({result['mechanic_count']} mechanics)", ""]
    lines += ["## Octalysis drives", "", "| Drive | Mechanics |", "|---|---|"]
    for d, n in result["drive_counts"].items():
        hat = "white" if int(d) in WHITE_HAT else "black" if int(d) in BLACK_HAT else "middle"
        lines.append(f"| {d}. {DRIVE_NAMES[int(d)]} ({hat}) | {n} |")
    lines += ["", f"White-hat {result['white_hat']} / black-hat {result['black_hat']}", ""]
    for title, key in (("Player types", "player_type_counts"),
                       ("Journey phases", "phase_counts"),
                       ("Reward mix (SAPS)", "reward_counts")):
        lines += [f"## {title}", ""]
        lines += [f"- {k}: {v}" for k, v in result[key].items()]
        lines.append("")
    lines += ["## Gaps", ""]
    lines += [f"- {g}" for g in result["gaps"]] or ["- None found."]
    if result["notes"]:
        lines += ["", "## Notes", ""] + [f"- {n}" for n in result["notes"]]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Audit a gamification design JSON against drives, player types, journey phases and reward mix.")
    ap.add_argument("input", help="path to the design JSON file")
    ap.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = ap.parse_args(argv)
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        result = audit(load_design(data))
    except (OSError, json.JSONDecodeError, DesignError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(to_markdown(result), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
