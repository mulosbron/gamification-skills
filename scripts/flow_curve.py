#!/usr/bin/env python3
"""Check a difficulty curve against estimated player skill (flow channel).

For each step you give an estimated challenge and the skill a typical player
should have at that point (both on a 1-10 scale). Each step is classified as
flow, boredom (skill well above challenge) or anxiety (challenge well above
skill), and the curve is checked for a hard start, spikes, flat runs and a
missing endgame stretch.

Usage:
    python flow_curve.py curve.json
    python flow_curve.py curve.json --tolerance 1.5 --max-jump 2 --format json
    python flow_curve.py --help

Input JSON schema:
{
  "steps": [
    {"name": "Week 1: learn the map", "challenge": 2, "skill": 2},
    {"name": "Week 2: first team task", "challenge": 3, "skill": 3}
  ]
}

Options:
  --tolerance  allowed gap between challenge and skill before a step leaves
               the flow channel (default 1.0)
  --max-jump   largest allowed challenge increase between consecutive steps
               (default 2.0)
  --max-start  highest challenge allowed on the first step (default 3.0)

Exit code 0 on success, 2 on invalid input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


class CurveError(ValueError):
    """Raised for invalid input."""


def load_steps(data: dict) -> list[dict]:
    steps = data.get("steps") if isinstance(data, dict) else None
    if not isinstance(steps, list) or len(steps) < 2:
        raise CurveError("input must be an object with a 'steps' list of at least 2 steps")
    out = []
    for i, s in enumerate(steps):
        if not isinstance(s, dict):
            raise CurveError(f"steps[{i}] must be an object")
        try:
            c, k = float(s["challenge"]), float(s["skill"])
        except (KeyError, TypeError, ValueError):
            raise CurveError(f"steps[{i}] needs numeric 'challenge' and 'skill'") from None
        if not (0 <= c <= 10 and 0 <= k <= 10):
            raise CurveError(f"steps[{i}] values must be within 0-10")
        out.append({"name": str(s.get("name", f"step {i + 1}")), "challenge": c, "skill": k})
    return out


def analyze(steps: list[dict], tolerance: float = 1.0, max_jump: float = 2.0, max_start: float = 3.0) -> dict:
    rows = []
    for s in steps:
        gap = s["challenge"] - s["skill"]
        if gap > tolerance:
            zone = "anxiety"
        elif gap < -tolerance:
            zone = "boredom"
        else:
            zone = "flow"
        rows.append({**s, "gap": round(gap, 2), "zone": zone})

    findings: list[str] = []
    if steps[0]["challenge"] > max_start:
        findings.append(f"Start is too hard: first challenge {steps[0]['challenge']:g} exceeds {max_start:g}. Begin easy and personal (onboarding).")
    for prev, cur in zip(steps, steps[1:]):
        jump = cur["challenge"] - prev["challenge"]
        if jump > max_jump:
            findings.append(f"Spike before '{cur['name']}': challenge rises {jump:g} (limit {max_jump:g}). Insert a bridging step.")
    # Flat runs: three or more identical challenge levels in a row.
    run_start = 0
    for i in range(1, len(steps) + 1):
        if i == len(steps) or steps[i]["challenge"] != steps[run_start]["challenge"]:
            if i - run_start >= 3:
                findings.append(f"Flat stretch: '{steps[run_start]['name']}' to '{steps[i - 1]['name']}' repeats challenge {steps[run_start]['challenge']:g}. Vary or raise it.")
            run_start = i
    for r in rows:
        if r["zone"] == "anxiety":
            findings.append(f"'{r['name']}' is in the anxiety zone (challenge {r['challenge']:g} vs skill {r['skill']:g}). Add scaffolding or a hint path.")
        elif r["zone"] == "boredom":
            findings.append(f"'{r['name']}' is in the boredom zone (challenge {r['challenge']:g} vs skill {r['skill']:g}). Offer a harder optional route or a mentor role.")
    top = max(s["challenge"] for s in steps)
    if steps[-1]["challenge"] < top - 1e-9 and steps[-1]["challenge"] < steps[-2]["challenge"]:
        findings.append("Curve falls at the end. Fast players need an endgame stretch, not a cool-down.")
    if steps[-1]["challenge"] <= steps[0]["challenge"] + 1:
        findings.append("Challenge barely rises across the whole curve; mastery has nowhere to go.")

    in_flow = sum(1 for r in rows if r["zone"] == "flow")
    return {
        "steps": rows,
        "flow_share": round(in_flow / len(rows), 2),
        "findings": findings,
        "params": {"tolerance": tolerance, "max_jump": max_jump, "max_start": max_start},
    }


def spark(rows: list[dict]) -> str:
    return " ".join(f"{r['challenge']:g}/{r['skill']:g}" for r in rows)


def to_markdown(result: dict) -> str:
    lines = ["# Flow curve check", "",
             f"Steps in flow: {result['flow_share']:.0%}", "",
             "| Step | Challenge | Skill | Zone |", "|---|---|---|---|"]
    for r in result["steps"]:
        lines.append(f"| {r['name']} | {r['challenge']:g} | {r['skill']:g} | {r['zone']} |")
    lines += ["", f"Challenge/skill: {spark(result['steps'])}", "", "## Findings", ""]
    lines += [f"- {f}" for f in result["findings"]] or ["- Curve looks healthy."]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Classify a challenge/skill curve into flow, boredom and anxiety zones and flag spikes, flat runs and a hard start.")
    ap.add_argument("input", help="path to the curve JSON file")
    ap.add_argument("--tolerance", type=float, default=1.0)
    ap.add_argument("--max-jump", type=float, default=2.0)
    ap.add_argument("--max-start", type=float, default=3.0)
    ap.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = ap.parse_args(argv)
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        result = analyze(load_steps(data), args.tolerance, args.max_jump, args.max_start)
    except (OSError, json.JSONDecodeError, CurveError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(to_markdown(result), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
