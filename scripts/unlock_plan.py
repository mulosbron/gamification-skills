#!/usr/bin/env python3
"""Turn a list of game elements into a week-by-week unlock timeline.

Python 3.12 stdlib only. Deterministic.

Principle: do not reveal the whole system on day one. Simple, individual elements
(badges) come first; social elements (teams) later; the reward market after that.
Every element is announced through the story.

Input (JSON, file path or '-' for stdin):
{
  "title": "Protectors of the Galaxy",           # optional
  "weeks": 8,                            # int >= 1, required
  "retune_weeks": [2, 5],                # optional; default [2] (look at what students do, then adjust)
  "elements": [
    {"name": "Badges",        "stage": 1, "story_line": "The first stars relight.", "low_tech": "Stickers on a wall chart"},
    {"name": "Crew teams",    "stage": 2, "story_line": "Crews form to reach Mars.", "requires": ["Badges"]},
    {"name": "Reward market", "stage": 3, "week": 6, "story_line": "A trading outpost opens."}
  ]
}

Per element:
  name        required, unique
  stage       optional int (1 = earliest). Used to auto-place when "week" is absent.
              Default: position in the list (1-based).
  week        optional explicit week (1..weeks). Overrides auto placement.
  story_line  how the element is announced in the narrative (warned if missing)
  low_tech    no-device fallback (warned if missing)
  requires    optional list of element names that must unlock in an earlier-or-same week

Auto placement: distinct stages S sorted ascending; the stage at position p (0-based)
goes to week 1 + floor(p * weeks / S).

Output: Markdown (default) or JSON. Warnings: more than 2 new elements in week 1,
missing story line or fallback, unmet "requires".

Usage:
  python unlock_plan.py design.json
  python unlock_plan.py design.json --format json
"""
from __future__ import annotations

import argparse
import json
import sys


def build(spec: dict) -> dict:
    weeks = spec.get("weeks")
    if not isinstance(weeks, int) or isinstance(weeks, bool) or weeks < 1:
        raise ValueError("'weeks' must be an integer >= 1")
    elements = spec.get("elements")
    if not isinstance(elements, list) or not elements:
        raise ValueError("'elements' must be a non-empty list")
    names = [e.get("name") for e in elements]
    if any(not n for n in names) or len(set(names)) != len(names):
        raise ValueError("every element needs a unique 'name'")

    stages = []
    for idx, e in enumerate(elements, start=1):
        stages.append(int(e.get("stage", idx)))
    distinct = sorted(set(stages))

    placed = []
    for e, st in zip(elements, stages):
        if "week" in e:
            wk = int(e["week"])
            if not 1 <= wk <= weeks:
                raise ValueError(f"element '{e['name']}': week {wk} outside 1..{weeks}")
        else:
            pos = distinct.index(st)
            wk = 1 + (pos * weeks) // len(distinct)
        placed.append({
            "name": e["name"], "week": wk, "stage": st,
            "story_line": e.get("story_line", ""), "low_tech": e.get("low_tech", ""),
            "requires": list(e.get("requires", [])),
        })
    placed.sort(key=lambda r: (r["week"], r["stage"], r["name"]))

    warnings = []
    by_name = {r["name"]: r for r in placed}
    week1 = [r["name"] for r in placed if r["week"] == 1]
    if len(week1) > 2:
        warnings.append(f"Week 1 introduces {len(week1)} elements ({', '.join(week1)}). Keep it to one or two.")
    for r in placed:
        if not r["story_line"]:
            warnings.append(f"'{r['name']}' has no story_line: announce it through the narrative.")
        if not r["low_tech"]:
            warnings.append(f"'{r['name']}' has no low_tech fallback.")
        for req in r["requires"]:
            if req not in by_name:
                warnings.append(f"'{r['name']}' requires unknown element '{req}'.")
            elif by_name[req]["week"] > r["week"]:
                warnings.append(f"'{r['name']}' (week {r['week']}) unlocks before its requirement "
                                f"'{req}' (week {by_name[req]['week']}).")

    retune = sorted({int(w) for w in spec.get("retune_weeks", [2]) if 1 <= int(w) <= weeks})
    timeline = []
    for wk in range(1, weeks + 1):
        timeline.append({
            "week": wk,
            "unlocks": [r for r in placed if r["week"] == wk],
            "retune": wk in retune,
        })
    return {"title": spec.get("title", "Unlock plan"), "weeks": weeks, "timeline": timeline,
            "retune_weeks": retune, "warnings": warnings}


def to_markdown(plan: dict) -> str:
    lines = [f"# {plan['title']}: unlock timeline ({plan['weeks']} weeks)", "",
             "| Week | Unlocks | Story announcement | No-tech fallback |", "|---|---|---|---|"]
    for w in plan["timeline"]:
        if w["unlocks"]:
            names = "; ".join(u["name"] for u in w["unlocks"])
            story = "; ".join(u["story_line"] or "-" for u in w["unlocks"])
            low = "; ".join(u["low_tech"] or "-" for u in w["unlocks"])
        else:
            names, story, low = "(nothing new: let students play)", "-", "-"
        if w["retune"]:
            names += " **+ retune check**"
        lines.append(f"| {w['week']} | {names} | {story} | {low} |")
    lines += ["", "Retune check: look at who participates, who is stuck, which player types have nothing to do; "
                  "adjust before adding the next element."]
    if plan["warnings"]:
        lines += ["", "## Warnings", ""] + [f"- {x}" for x in plan["warnings"]]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Build a week-by-week unlock timeline from a JSON design.")
    p.add_argument("input", help="JSON file path, or '-' to read stdin")
    p.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = p.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
        plan = build(json.loads(raw))
    except (OSError, ValueError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(plan, indent=2, ensure_ascii=False))
    else:
        sys.stdout.write(to_markdown(plan))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
