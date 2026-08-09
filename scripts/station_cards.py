#!/usr/bin/env python3
"""Turn a station-chain JSON (same schema as validate_chain.py) into printable
Markdown facilitator cards: one card per station with solution slot, materials,
hints and the content link. Extra optional station fields used here:
  puzzle (str), solution (str), lock (str), materials (list), narrative (str).
Cards are emitted in dependency order. Use --no-solutions for student-facing
sheets (the solution line is replaced with a blank).
"""
import argparse
import json
import sys


def order(stations):
    by_id = {s["id"]: s for s in stations}
    done, out = set(), []
    pending = list(stations)
    while pending:
        progressed = False
        for s in list(pending):
            if all(d in done or d not in by_id for d in s.get("requires", [])):
                out.append(s)
                done.add(s["id"])
                pending.remove(s)
                progressed = True
        if not progressed:
            out.extend(pending)
            break
    return out


def render(chain, show_solutions=True):
    lines = [f"# {chain.get('title', 'Escape game')} - station cards", ""]
    for n, s in enumerate(order(chain.get("stations", [])), 1):
        lines += [f"## Station {n}: {s.get('name', s['id'])} (`{s['id']}`)", ""]
        if s.get("narrative"):
            lines += [f"*Story:* {s['narrative']}", ""]
        lines.append(f"- Time: {s.get('minutes', '?')} min | Difficulty: {s.get('difficulty', '?')}/5")
        lines.append(f"- Puzzle: {s.get('puzzle', '(describe)')}")
        lines.append(f"- Lock: {s.get('lock', '(none)')}")
        lines.append("- Solution: " + (s.get("solution", "(fill in)") if show_solutions else "________"))
        lines.append(f"- Teaches: {s.get('curriculum_link', '(missing)')}")
        if s.get("requires"):
            lines.append("- Opens after: " + ", ".join(s["requires"]))
        if s.get("needs_items"):
            lines.append("- Team must hold: " + ", ".join(s["needs_items"]))
        if s.get("gives_items"):
            lines.append("- Yields: " + ", ".join(s["gives_items"]))
        if s.get("materials"):
            lines.append("- Materials: " + ", ".join(s["materials"]))
        hints = s.get("hints") or ([s["hint"]] if s.get("hint") else [])
        if show_solutions or hints:
            for i, h in enumerate(hints, 1):
                lines.append(f"- Hint {i}: {h}")
        lines.append("")
    return "\n".join(lines)


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Generate Markdown station cards from a chain JSON.")
    ap.add_argument("chain")
    ap.add_argument("--no-solutions", action="store_true", help="blank out solutions")
    ap.add_argument("-o", "--output", help="write to file instead of stdout")
    a = ap.parse_args(argv)
    try:
        with open(a.chain, encoding="utf-8") as fh:
            chain = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot read chain: {exc}", file=sys.stderr)
        return 2
    text = render(chain, not a.no_solutions)
    if a.output:
        with open(a.output, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
