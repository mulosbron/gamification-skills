#!/usr/bin/env python3
"""Validate an escape-game station chain (JSON) before you build it.

Checks: unique ids, known dependencies, no cycles, every station reaches the
final station, items are produced before they are needed, every station has a
hint and a curriculum link, difficulty ramps up, and the critical path fits the
session once the debrief is subtracted. Prints the critical path.

Input schema (JSON object):
  title            str   optional
  session_minutes  int   total slot length
  debrief_minutes  int   optional, default 8; reserved for the debrief
  parallel_tracks  int   optional, default 1; how many stations a team can work at once
  final            str   id of the last station
  stations         list of objects:
    id               str   unique
    name             str
    minutes          num   expected solve time
    difficulty       int   1 (easy) to 5 (hard)
    requires         list  ids that must be solved first (default [])
    needs_items      list  items the team must hold to start (default [])
    gives_items      list  items or codes this station yields (default [])
    hints            list  in-story hint texts, weakest first (>= 1 required)
    curriculum_link  str   what content the puzzle forces students to use

Exit code 0 = no errors (warnings allowed), 1 = errors found, 2 = bad input.
"""
import argparse
import json
import sys
from collections import deque


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def analyse(chain):
    errors, warnings = [], []
    stations = chain.get("stations") or []
    if not stations:
        return {"errors": ["no stations"], "warnings": [], "critical_path": [],
                "critical_minutes": 0, "total_minutes": 0, "available_minutes": 0}
    by_id = {}
    for s in stations:
        sid = s.get("id")
        if not sid:
            errors.append("station without id")
            continue
        if sid in by_id:
            errors.append(f"duplicate id: {sid}")
        by_id[sid] = s
    final = chain.get("final")
    if final not in by_id:
        errors.append(f"final station '{final}' not found")

    # dependencies
    for sid, s in by_id.items():
        for dep in s.get("requires", []):
            if dep not in by_id:
                errors.append(f"{sid}: requires unknown station '{dep}'")
            elif dep == sid:
                errors.append(f"{sid}: requires itself")

    # topological order (Kahn)
    indeg = {sid: 0 for sid in by_id}
    children = {sid: [] for sid in by_id}
    for sid, s in by_id.items():
        for dep in s.get("requires", []):
            if dep in by_id and dep != sid:
                indeg[sid] += 1
                children[dep].append(sid)
    queue = deque(sorted(k for k, v in indeg.items() if v == 0))
    order = []
    while queue:
        cur = queue.popleft()
        order.append(cur)
        for ch in sorted(children[cur]):
            indeg[ch] -= 1
            if indeg[ch] == 0:
                queue.append(ch)
    if len(order) != len(by_id):
        stuck = sorted(set(by_id) - set(order))
        errors.append("dependency cycle involving: " + ", ".join(stuck))
        return {"errors": errors, "warnings": warnings, "critical_path": [],
                "critical_minutes": 0, "total_minutes": 0, "available_minutes": 0}

    # ancestors for reachability and item checks
    ancestors = {}
    for sid in order:
        anc = set()
        for dep in by_id[sid].get("requires", []):
            if dep in by_id:
                anc |= ancestors[dep] | {dep}
        ancestors[sid] = anc
    if final in by_id:
        for sid in by_id:
            if sid != final and sid not in ancestors[final]:
                errors.append(f"{sid}: does not lead to the final station (dead end)")

    # items
    producers = {}
    for sid, s in by_id.items():
        for item in s.get("gives_items", []):
            producers.setdefault(item, set()).add(sid)
    for sid, s in by_id.items():
        for item in s.get("needs_items", []):
            sources = producers.get(item, set())
            if not sources:
                errors.append(f"{sid}: needs '{item}' but no station gives it")
            elif not (sources & ancestors[sid]):
                errors.append(f"{sid}: needs '{item}' but no earlier required station gives it")

    # content checks
    for sid, s in by_id.items():
        hints = s.get("hints") or ([s["hint"]] if s.get("hint") else [])
        if not hints:
            errors.append(f"{sid}: no hint prepared")
        if not str(s.get("curriculum_link", "")).strip():
            errors.append(f"{sid}: no curriculum link (decoration risk)")
        m = s.get("minutes")
        if not isinstance(m, (int, float)) or m <= 0:
            errors.append(f"{sid}: minutes must be a positive number")
        elif m > 10:
            warnings.append(f"{sid}: {m} min is long; split it or add a mid-station hint")
        d = s.get("difficulty")
        if not isinstance(d, int) or not 1 <= d <= 5:
            errors.append(f"{sid}: difficulty must be an integer 1-5")

    # difficulty ramp: first stations easy, no station easier than start+... on path
    starts = [s for s in by_id.values() if not s.get("requires")]
    for s in starts:
        if isinstance(s.get("difficulty"), int) and s["difficulty"] > 2:
            warnings.append(f"{s['id']}: opening station difficulty {s['difficulty']} > 2")
    if final in by_id:
        fd = by_id[final].get("difficulty")
        others = [s.get("difficulty") for k, s in by_id.items() if k != final and isinstance(s.get("difficulty"), int)]
        if isinstance(fd, int) and others and fd < max(others):
            warnings.append("final station is easier than an earlier one; the climax should be the peak")

    # critical path
    best = {}
    prev = {}
    for sid in order:
        mins = by_id[sid].get("minutes") or 0
        mins = mins if isinstance(mins, (int, float)) else 0
        top, who = 0, None
        for dep in by_id[sid].get("requires", []):
            if dep in best and best[dep] > top:
                top, who = best[dep], dep
        best[sid] = top + mins
        prev[sid] = who
    end = final if final in by_id else max(best, key=best.get)
    path, cur = [], end
    while cur:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    total = sum((s.get("minutes") or 0) for s in by_id.values() if isinstance(s.get("minutes"), (int, float)))
    tracks = max(1, int(chain.get("parallel_tracks", 1)))
    session = chain.get("session_minutes")
    debrief = chain.get("debrief_minutes", 8)
    available = (session - debrief) if isinstance(session, (int, float)) else 0
    if not isinstance(session, (int, float)):
        errors.append("session_minutes missing")
    else:
        if best[end] > available:
            errors.append(f"critical path {best[end]} min exceeds available {available} min "
                          f"(session {session} - debrief {debrief})")
        elif best[end] > 0.85 * available:
            warnings.append(f"critical path {best[end]} min uses over 85% of {available} min; "
                            "no slack for hints and slow teams")
        if total / tracks > available:
            warnings.append(f"total work {total} min across {tracks} track(s) exceeds {available} min")
    return {"errors": errors, "warnings": warnings, "critical_path": path,
            "critical_minutes": best[end], "total_minutes": total, "available_minutes": available}


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Validate an escape-game station chain JSON file.")
    ap.add_argument("chain", help="path to chain JSON")
    ap.add_argument("--json", action="store_true", help="emit machine-readable result")
    args = ap.parse_args(argv)
    try:
        chain = load(args.chain)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot read chain: {exc}", file=sys.stderr)
        return 2
    res = analyse(chain)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Chain: {chain.get('title', '(untitled)')}")
        print(f"Critical path: {' -> '.join(res['critical_path'])} ({res['critical_minutes']} min)")
        print(f"Total station minutes: {res['total_minutes']}  Available: {res['available_minutes']}")
        for e in res["errors"]:
            print("ERROR  " + e)
        for w in res["warnings"]:
            print("WARN   " + w)
        if not res["errors"]:
            print("OK: no blocking errors")
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
