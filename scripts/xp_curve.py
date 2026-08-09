#!/usr/bin/env python3
"""Generate an XP / level / rank / grade table for a gamified course.

Python 3.12 stdlib only. Deterministic: the same input always gives the same output.

Input (JSON, file path or '-' for stdin):
{
  "levels": 12,                  # int >= 2, required
  "max_xp": 1860,                # XP needed for the top level, required (> 0)
  "curve": "quadratic",          # "linear" | "quadratic" | "exponential" (default quadratic)
  "growth": 8,                   # exponential only: steepness > 1 (default 8)
  "round_to": 10,                # round thresholds to a multiple of this (default 10)
  "ranks": ["Novice", "Apprentice", "Journeyman", "Senior", "Master"],  # optional
  "grades": ["F","D-","D","D+","C-","C","C+","B-","B","B+","A-","A"],  # optional; omit for none
  "sources": [                   # optional: where XP comes from, to check the budget
    {"name": "Weekly quest", "xp": 100, "count": 12},
    {"name": "Help a peer",  "xp": 20,  "count": 20}
  ]
}

Level 1 always sits at 0 XP, so every student starts with something and only gains.
Rank names are spread evenly over the levels. Grades are spread over levels
(grade index = round(level_index * (len(grades)-1) / (levels-1))).

Output: Markdown (default), JSON or CSV.  Warnings (heuristics, not rules) go to
the "warnings" list / a Markdown section.

Usage:
  python xp_curve.py design.json
  python xp_curve.py design.json --format csv
  echo '{"levels":5,"max_xp":1000}' | python xp_curve.py - --format json
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys

CURVES = ("linear", "quadratic", "exponential")
DEFAULT_RANKS = ["Novice", "Apprentice", "Journeyman", "Senior", "Master"]


def _shape(t: float, curve: str, growth: float) -> float:
    """Map progress t in [0, 1] to a share of max_xp in [0, 1]."""
    if curve == "linear":
        return t
    if curve == "quadratic":
        return t * t
    return (growth**t - 1.0) / (growth - 1.0)


def build(spec: dict) -> dict:
    levels = spec.get("levels")
    max_xp = spec.get("max_xp")
    if not isinstance(levels, int) or isinstance(levels, bool) or levels < 2:
        raise ValueError("'levels' must be an integer >= 2")
    if not isinstance(max_xp, (int, float)) or isinstance(max_xp, bool) or max_xp <= 0:
        raise ValueError("'max_xp' must be a positive number")
    curve = spec.get("curve", "quadratic")
    if curve not in CURVES:
        raise ValueError(f"'curve' must be one of {CURVES}")
    growth = float(spec.get("growth", 8))
    if curve == "exponential" and growth <= 1:
        raise ValueError("'growth' must be > 1 for the exponential curve")
    round_to = int(spec.get("round_to", 10))
    if round_to < 1:
        raise ValueError("'round_to' must be >= 1")
    ranks = spec.get("ranks") or DEFAULT_RANKS
    grades = spec.get("grades") or []

    rows = []
    prev = 0
    for i in range(levels):
        t = i / (levels - 1)
        xp = 0 if i == 0 else int(round(max_xp * _shape(t, curve, growth) / round_to)) * round_to
        if i == levels - 1:
            xp = int(round(max_xp))
        xp = max(xp, prev)  # never go backwards after rounding
        rank = ranks[min(len(ranks) - 1, i * len(ranks) // levels)]
        row = {"level": i + 1, "xp": xp, "delta": xp - prev if i else 0, "rank": rank}
        if grades:
            row["grade"] = grades[round(i * (len(grades) - 1) / (levels - 1))]
        rows.append(row)
        prev = xp

    warnings = []
    deltas = [r["delta"] for r in rows[1:]]
    if any(d == 0 for d in deltas):
        warnings.append("Some levels share the same XP threshold; raise max_xp or lower levels.")
    if levels >= 5 and deltas and deltas[0] > 0.10 * rows[-1]["xp"]:
        warnings.append("First level-up costs over 10% of max XP (heuristic): early wins should be quick.")
    if curve == "linear" and levels >= 5:
        warnings.append("Linear curve: every level costs the same, so there is no early-fast, later-slower feel. "
                        "Consider quadratic.")

    budget = None
    sources = spec.get("sources")
    if sources:
        total = 0
        for s in sources:
            total += int(s["xp"]) * int(s.get("count", 1))
        top = rows[-1]["xp"]
        budget = {"total_available": total, "top_level_xp": top, "ratio": round(total / top, 2)}
        if total < top:
            warnings.append(f"XP sources total {total} but top level needs {top}: nobody can reach it.")
        elif total > 1.5 * top:
            warnings.append(f"XP sources total {total}, over 1.5x the top level ({top}): top level will be trivial "
                            "(heuristic). Trim sources or raise max_xp.")
    return {"curve": curve, "levels": rows, "budget": budget, "warnings": warnings}


def to_markdown(result: dict) -> str:
    has_grade = "grade" in result["levels"][0]
    head = "| Level | XP needed | Step | Rank |" + (" Grade |" if has_grade else "")
    sep = "|---|---|---|---|" + ("---|" if has_grade else "")
    lines = [f"# XP table ({result['curve']} curve)", "", head, sep]
    for r in result["levels"]:
        cells = [str(r["level"]), str(r["xp"]), f"+{r['delta']}" if r["delta"] else "-", r["rank"]]
        if has_grade:
            cells.append(r["grade"])
        lines.append("| " + " | ".join(cells) + " |")
    if result["budget"]:
        b = result["budget"]
        lines += ["", f"XP budget: {b['total_available']} available vs {b['top_level_xp']} for the top level "
                      f"(ratio {b['ratio']})."]
    if result["warnings"]:
        lines += ["", "## Warnings", ""] + [f"- {w}" for w in result["warnings"]]
    return "\n".join(lines) + "\n"


def to_csv(result: dict) -> str:
    buf = io.StringIO()
    fields = list(result["levels"][0].keys())
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(result["levels"])
    return buf.getvalue()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Generate an XP/level/rank/grade table from a JSON design.")
    p.add_argument("input", help="JSON file path, or '-' to read stdin")
    p.add_argument("--format", choices=["markdown", "json", "csv"], default="markdown")
    args = p.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
        result = build(json.loads(raw))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    elif args.format == "csv":
        sys.stdout.write(to_csv(result))
    else:
        sys.stdout.write(to_markdown(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
