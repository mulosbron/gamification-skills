#!/usr/bin/env python3
"""Check a reward list for over-reliance on stuff, inflation and weak delivery.

Ranks rewards on the SAPS ladder (status > access > power > stuff by
durability) and flags common reward-design faults.

Usage:
    python reward_ladder.py rewards.json
    python reward_ladder.py rewards.json --format json
    python reward_ladder.py --help

Input JSON schema:
{
  "rewards": [
    {
      "name": "Reading Champion",
      "type": "status",                  # status | access | power | stuff
      "frequency": "weekly",             # per_action | daily | weekly | milestone | once
      "requires_behavior": true,         # does holding it demand the rewarded behavior?
      "rewards_loved_activity": false,   # is the behavior something students already love?
      "ceremony": true,                  # announced, enveloped, witnessed?
      "delivery": "fixed"                # fixed | random | surprise | raffle | shared | collection
    }
  ]
}

Fields other than "name" and "type" are optional; a missing "ceremony" or
"requires_behavior" counts as false. Findings carry a severity: high, medium
or low. Exit code 0 on success, 2 on invalid input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

TYPES = ("status", "access", "power", "stuff")
FREQUENCIES = ("per_action", "daily", "weekly", "milestone", "once")
DELIVERIES = ("fixed", "random", "surprise", "raffle", "shared", "collection")
RANK = {"status": 1, "access": 2, "power": 3, "stuff": 4}


class RewardError(ValueError):
    """Raised for invalid input."""


def _choice(value, allowed, field):
    key = str(value).strip().lower().replace("-", "_").replace(" ", "_")
    if key not in allowed:
        raise RewardError(f"{field} must be one of {', '.join(allowed)}; got {value!r}")
    return key


def load_rewards(data: dict) -> list[dict]:
    if not isinstance(data, dict) or not isinstance(data.get("rewards"), list) or not data["rewards"]:
        raise RewardError("input must be an object with a non-empty 'rewards' list")
    out = []
    for i, r in enumerate(data["rewards"]):
        if not isinstance(r, dict) or "type" not in r:
            raise RewardError(f"rewards[{i}] must be an object with a 'type'")
        out.append({
            "name": str(r.get("name", f"reward {i + 1}")),
            "type": _choice(r["type"], TYPES, "type"),
            "frequency": _choice(r.get("frequency", "milestone"), FREQUENCIES, "frequency"),
            "requires_behavior": bool(r.get("requires_behavior", False)),
            "rewards_loved_activity": bool(r.get("rewards_loved_activity", False)),
            "ceremony": bool(r.get("ceremony", False)),
            "delivery": _choice(r.get("delivery", "fixed"), DELIVERIES, "delivery"),
        })
    return out


def check(rewards: list[dict]) -> dict:
    n = len(rewards)
    counts = {t: sum(1 for r in rewards if r["type"] == t) for t in TYPES}
    findings: list[dict] = []

    def add(sev, msg):
        findings.append({"severity": sev, "message": msg})

    stuff_share = counts["stuff"] / n
    if stuff_share > 0.5:
        add("high", f"{counts['stuff']} of {n} rewards are stuff ({stuff_share:.0%}). Stuff is the least durable reward; convert some to status, access or power.")
    elif stuff_share > 0.34:
        add("medium", f"Stuff is {stuff_share:.0%} of rewards. Keep it as a supporting layer.")
    if counts["status"] == 0:
        add("high", "No status reward. Add a title, role or recognition that the class can see.")
    if counts["access"] == 0 and counts["power"] == 0:
        add("medium", "No access or power reward. Add something players can unlock or decide.")

    per_action = [r for r in rewards if r["frequency"] == "per_action"]
    if per_action:
        names = ", ".join(r["name"] for r in per_action)
        sev = "high" if len(per_action) / n > 0.4 else "medium"
        add(sev, f"Rewards given for every action devalue themselves: {names}. Move to milestones.")
    for r in rewards:
        if r["rewards_loved_activity"]:
            add("high", f"'{r['name']}' rewards a behavior students already love. External reward can erode that motivation; remove it or reward a different behavior.")
        if r["type"] == "status" and not r["requires_behavior"]:
            add("medium", f"Status '{r['name']}' does not require the rewarded behavior to keep or use it. Tie the privilege to the behavior (the reading champion picks and reads first).")
        if r["type"] == "stuff" and r["frequency"] == "daily":
            add("medium", f"Daily stuff reward '{r['name']}' trains students to work for objects.")

    without_ceremony = [r["name"] for r in rewards if not r["ceremony"]]
    if without_ceremony and len(without_ceremony) / n > 0.5:
        add("medium", f"{len(without_ceremony)} of {n} rewards have no ceremony. Present them in an envelope, announce them, let others see.")
    deliveries = {r["delivery"] for r in rewards}
    if len(deliveries) == 1:
        add("low", f"Every reward uses '{next(iter(deliveries))}' delivery. Mix in random, surprise, raffle, shared or collection delivery for variety.")
    if not any(r["type"] in ("status", "access", "power") and r["frequency"] in ("milestone", "once") for r in rewards):
        add("low", "No long-horizon reward. Add a milestone or one-time reward for sustained behavior.")

    order = {"high": 0, "medium": 1, "low": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["message"]))
    ladder = sorted(rewards, key=lambda r: (RANK[r["type"]], r["name"]))
    penalty = {"high": 3, "medium": 2, "low": 1}
    health = max(0, 10 - sum(penalty[f["severity"]] for f in findings))
    return {
        "reward_count": n,
        "type_counts": counts,
        "ladder": [{"name": r["name"], "type": r["type"]} for r in ladder],
        "findings": findings,
        "health": health,
        "health_max": 10,
    }


def to_markdown(result: dict) -> str:
    lines = ["# Reward ladder check", "",
             f"Health: {result['health']}/{result['health_max']} ({result['reward_count']} rewards)", "",
             "## Ladder (most durable first)", ""]
    lines += [f"{i}. {r['name']} ({r['type']})" for i, r in enumerate(result["ladder"], 1)]
    lines += ["", "## Mix", ""] + [f"- {k}: {v}" for k, v in result["type_counts"].items()]
    lines += ["", "## Findings", ""]
    lines += [f"- [{f['severity']}] {f['message']}" for f in result["findings"]] or ["- None found."]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check a reward list (status/access/power/stuff) for stuff-heavy mixes, inflation and weak delivery.")
    ap.add_argument("input", help="path to the rewards JSON file")
    ap.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = ap.parse_args(argv)
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        result = check(load_rewards(data))
    except (OSError, json.JSONDecodeError, RewardError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(to_markdown(result), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
