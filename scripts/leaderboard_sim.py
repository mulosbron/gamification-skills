#!/usr/bin/env python3
"""Simulate a cumulative class leaderboard and show who gets stuck at the bottom.

Python 3.12 stdlib only. Deterministic for a given seed (uses random.Random(seed)).
This is a toy model for design discussion, not a prediction about real students.

Model: each student has a fixed ability a_i = exp(N(0, spread)). Weekly points =
10 * a_i * U(0.7, 1.3) * (1 + growth)^(week-1). If "catch_up" > 0, students whose
cumulative total is below the class median get weekly points multiplied by (1 + catch_up).

Input (JSON, file path or '-' for stdin; every key optional):
{
  "students": 28,       # default 28
  "weeks": 10,          # default 10
  "seed": 1,            # default 1
  "spread": 0.3,        # ability spread (std dev of log-ability), default 0.3
  "growth": 0.02,       # weekly improvement for everyone, default 0.02
  "catch_up": 0.0       # bonus multiplier for below-median students, default 0.0
}

Metrics per week (cumulative leaderboard):
  below_half_leader   students whose total is under 50% of the leader's total
  bottom_quartile_always  students who have been in the bottom quartile every week so far
  new_personal_best   students whose weekly score is their best so far (the personal view,
                      which stays motivating even when the ranking does not)
  rank_up             students who moved up at least one place this week

Usage:
  python leaderboard_sim.py                       # defaults
  python leaderboard_sim.py params.json --format json
  python leaderboard_sim.py params.json --format csv
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import random
import statistics
import sys


def simulate(spec: dict) -> dict:
    n = int(spec.get("students", 28))
    weeks = int(spec.get("weeks", 10))
    seed = int(spec.get("seed", 1))
    spread = float(spec.get("spread", 0.3))
    growth = float(spec.get("growth", 0.02))
    catch_up = float(spec.get("catch_up", 0.0))
    if n < 4 or weeks < 1:
        raise ValueError("need students >= 4 and weeks >= 1")
    if spread < 0 or catch_up < 0:
        raise ValueError("spread and catch_up must be >= 0")

    rng = random.Random(seed)
    ability = [math.exp(rng.gauss(0, spread)) for _ in range(n)]
    total = [0.0] * n
    best = [0.0] * n
    always_bottom = set(range(n))
    prev_rank = None
    rows = []
    q = max(1, n // 4)
    for wk in range(1, weeks + 1):
        med = statistics.median(total) if wk > 1 else 0.0
        weekly = []
        for i in range(n):
            pts = 10 * ability[i] * rng.uniform(0.7, 1.3) * (1 + growth) ** (wk - 1)
            if catch_up and wk > 1 and total[i] < med:
                pts *= 1 + catch_up
            weekly.append(pts)
        new_best = sum(1 for i in range(n) if weekly[i] >= best[i])
        for i in range(n):
            total[i] += weekly[i]
            best[i] = max(best[i], weekly[i])
        order = sorted(range(n), key=lambda i: (-total[i], i))
        rank = {s: r for r, s in enumerate(order)}
        bottom = set(order[-q:])
        always_bottom &= bottom
        leader = total[order[0]]
        rank_up = 0 if prev_rank is None else sum(1 for i in range(n) if rank[i] < prev_rank[i])
        rows.append({
            "week": wk,
            "below_half_leader": sum(1 for t in total if t < 0.5 * leader),
            "bottom_quartile_always": len(always_bottom),
            "new_personal_best": new_best,
            "rank_up": rank_up,
        })
        prev_rank = rank

    final = rows[-1]
    summary = {
        "students": n, "weeks": weeks,
        "final_below_half_leader": final["below_half_leader"],
        "final_bottom_quartile_always": final["bottom_quartile_always"],
        "advice": ("A raw cumulative board leaves these students watching a race they cannot win. "
                   "Prefer personal-progress ranks (places gained, gap to the next player), team boards, "
                   "or a catch-up rule; keep the full board optional."
                   if final["below_half_leader"] or final["bottom_quartile_always"]
                   else "Few students are stranded under these parameters."),
    }
    return {"params": {"students": n, "weeks": weeks, "seed": seed, "spread": spread,
                       "growth": growth, "catch_up": catch_up},
            "weekly": rows, "summary": summary}


def to_markdown(res: dict) -> str:
    lines = ["# Leaderboard simulation", "",
             "| Week | Below half of leader | Bottom quartile every week | New personal best | Moved up |",
             "|---|---|---|---|---|"]
    for r in res["weekly"]:
        lines.append(f"| {r['week']} | {r['below_half_leader']} | {r['bottom_quartile_always']} | "
                     f"{r['new_personal_best']} | {r['rank_up']} |")
    s = res["summary"]
    lines += ["", f"Of {s['students']} students after {s['weeks']} weeks: {s['final_below_half_leader']} sit under "
                  f"half the leader's total; {s['final_bottom_quartile_always']} were in the bottom quartile "
                  "every single week.", "", s["advice"]]
    return "\n".join(lines) + "\n"


def to_csv(res: dict) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(res["weekly"][0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(res["weekly"])
    return buf.getvalue()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Simulate a cumulative leaderboard and count stranded students.")
    p.add_argument("input", nargs="?", default=None, help="JSON params file, or '-' for stdin (default: built-in defaults)")
    p.add_argument("--format", choices=["markdown", "json", "csv"], default="markdown")
    args = p.parse_args(argv)
    try:
        if args.input is None:
            spec = {}
        else:
            raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
            spec = json.loads(raw)
        res = simulate(spec)
    except (OSError, ValueError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(res, indent=2, ensure_ascii=False))
    elif args.format == "csv":
        sys.stdout.write(to_csv(res))
    else:
        sys.stdout.write(to_markdown(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
