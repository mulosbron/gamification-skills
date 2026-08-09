#!/usr/bin/env python3
"""Check an educational card deck: composition, objective coverage,
readability and opening-hand odds.

Input: a CSV or JSON deck file (see --help for the schema).
Output: a plain-text report (or JSON with --json). Exit code 1 when any
warning is raised and --strict is given, otherwise 0.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

SCHEMA = """Deck schema
-----------
CSV columns : type,count,objective,title,text,answer
              (type and text are required; count defaults to 1;
               objective is a learning-objective tag, empty for utility cards)
JSON        : {"name": "...", "cards": [{"type": "...", "count": 2,
               "objective": "...", "title": "...", "text": "...",
               "answer": "..."}]}
              (a bare list of card objects is also accepted)
"""


def load_deck(path: str | Path) -> list[dict]:
    """Load a deck file and return card rows with normalised fields."""
    p = Path(path)
    raw = p.read_text(encoding="utf-8-sig")
    if p.suffix.lower() == ".json":
        data = json.loads(raw)
        rows = data["cards"] if isinstance(data, dict) else data
    else:
        rows = list(csv.DictReader(raw.splitlines()))
    cards = []
    for i, row in enumerate(rows, start=1):
        ctype = str(row.get("type", "")).strip()
        if not ctype:
            raise ValueError(f"row {i}: missing 'type'")
        try:
            count = int(str(row.get("count", "") or 1).strip())
        except ValueError:
            raise ValueError(f"row {i}: 'count' must be an integer") from None
        if count < 1:
            raise ValueError(f"row {i}: 'count' must be >= 1")
        cards.append({
            "type": ctype,
            "count": count,
            "objective": str(row.get("objective", "") or "").strip(),
            "title": str(row.get("title", "") or "").strip(),
            "text": str(row.get("text", "") or "").strip(),
            "answer": str(row.get("answer", "") or "").strip(),
        })
    if not cards:
        raise ValueError("deck is empty")
    return cards


def expand(cards: list[dict]) -> list[dict]:
    """Expand count into one entry per physical card."""
    return [dict(c, count=1) for c in cards for _ in range(c["count"])]


def prob_at_least_one(total: int, successes: int, hand: int) -> float:
    """P(hand of `hand` cards drawn without replacement holds >= 1 of
    `successes` target cards in a deck of `total`). Hypergeometric."""
    if hand < 0 or total < 1 or successes < 0 or successes > total:
        raise ValueError("invalid hypergeometric parameters")
    hand = min(hand, total)
    if successes == 0:
        return 0.0
    if hand > total - successes:
        return 1.0
    return 1.0 - comb(total - successes, hand) / comb(total, hand)


def analyse(cards: list[dict], hand: int = 7, max_words: int = 20,
            special_types: set[str] | None = None,
            objectives: list[str] | None = None, players: int | None = None,
            min_per_objective: int = 2) -> dict:
    special_types = special_types or {"special", "power", "action"}
    total = sum(c["count"] for c in cards)
    by_type: Counter = Counter()
    by_obj: Counter = Counter()
    for c in cards:
        by_type[c["type"]] += c["count"]
        if c["objective"]:
            by_obj[c["objective"]] += c["count"]
    warnings: list[str] = []

    # Coverage
    expected = list(objectives) if objectives else sorted(by_obj)
    missing = [o for o in expected if by_obj.get(o, 0) == 0]
    thin = [o for o in expected if 0 < by_obj.get(o, 0) < min_per_objective]
    unknown = [o for o in by_obj if objectives and o not in objectives]
    for o in missing:
        warnings.append(f"objective '{o}' has no cards")
    for o in thin:
        warnings.append(f"objective '{o}' has only {by_obj[o]} card(s); "
                        f"aim for at least {min_per_objective}")
    for o in unknown:
        warnings.append(f"objective '{o}' is not in the declared list")
    counts = [by_obj[o] for o in expected if by_obj.get(o)]
    if counts and max(counts) >= 3 * min(counts) and len(counts) > 1:
        warnings.append("objective coverage is lopsided "
                        f"(min {min(counts)}, max {max(counts)})")

    # Special cards
    n_special = sum(n for t, n in by_type.items() if t.lower() in special_types)
    if n_special:
        if n_special > 6:
            warnings.append(f"{n_special} special cards; 2-6 keeps them rare")
        if n_special == 1:
            warnings.append("only 1 special card; players may never see it")
        if total and n_special / total > 0.2:
            warnings.append(f"special cards are {n_special / total:.0%} of the deck")

    # Readability
    long_cards = []
    for c in cards:
        words = len(c["text"].split())
        if words > max_words:
            long_cards.append({"title": c["title"] or c["text"][:30],
                               "type": c["type"], "words": words})
    for lc in long_cards:
        warnings.append(f"card '{lc['title']}' has {lc['words']} words "
                        f"(limit {max_words})")

    # Duplicates
    seen: dict[tuple, int] = defaultdict(int)
    for c in cards:
        seen[(c["type"], c["title"].lower(), c["text"].lower())] += 1
    for (t, title, text), n in seen.items():
        if n > 1:
            warnings.append(f"duplicate card rows for '{title or text[:30]}'")

    # Opening hand odds
    odds = {t: prob_at_least_one(total, n, hand) for t, n in sorted(by_type.items())}
    odds_obj = {o: prob_at_least_one(total, n, hand) for o, n in sorted(by_obj.items())}

    deal = None
    if players:
        need = players * hand
        deal = {"players": players, "hand": hand, "cards_dealt": need,
                "draw_pile": total - need}
        if need > total:
            warnings.append(f"{players} players x {hand} cards = {need} "
                            f"but the deck has {total}")
        elif total - need < 5:
            warnings.append(f"only {total - need} cards left in the draw pile")

    return {"total": total, "by_type": dict(by_type), "by_objective": dict(by_obj),
            "special_cards": n_special, "hand": hand, "odds_by_type": odds,
            "odds_by_objective": odds_obj, "deal": deal, "warnings": warnings}


def format_report(r: dict) -> str:
    out = [f"Deck total: {r['total']} cards", "", "Composition by type"]
    for t, n in sorted(r["by_type"].items()):
        out.append(f"  {t:<16}{n:>4}  ({n / r['total']:.0%})")
    out += ["", "Coverage by objective"]
    if r["by_objective"]:
        for o, n in sorted(r["by_objective"].items()):
            out.append(f"  {o:<20}{n:>4}")
    else:
        out.append("  (no objective tags found)")
    out += ["", f"P(opening hand of {r['hand']} holds at least one)"]
    for t, p in r["odds_by_type"].items():
        out.append(f"  type {t:<16}{p:>7.1%}")
    for o, p in r["odds_by_objective"].items():
        out.append(f"  objective {o:<11}{p:>7.1%}")
    if r["deal"]:
        d = r["deal"]
        out += ["", f"Deal: {d['players']} players x {d['hand']} = "
                    f"{d['cards_dealt']} cards, draw pile {d['draw_pile']}"]
    out += ["", "Warnings" if r["warnings"] else "No warnings"]
    out += [f"  - {w}" for w in r["warnings"]]
    return "\n".join(out)


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="Check an educational card deck (CSV or JSON).",
        epilog=SCHEMA, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck", help="path to deck .csv or .json")
    ap.add_argument("--hand", type=int, default=7, help="opening hand size (default 7)")
    ap.add_argument("--players", type=int, help="player count, checks the deal fits")
    ap.add_argument("--max-words", type=int, default=20,
                    help="readability limit for card text (default 20)")
    ap.add_argument("--objectives", help="comma-separated objective tags that must be covered")
    ap.add_argument("--min-per-objective", type=int, default=2)
    ap.add_argument("--special-types", default="special,power,action",
                    help="comma-separated type names counted as special cards")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any warning")
    ap.add_argument("--seed", type=int, default=0,
                    help="accepted for CLI symmetry; this tool is deterministic")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cards = load_deck(args.deck)
        report = analyse(
            cards, hand=args.hand, max_words=args.max_words,
            special_types={s.strip().lower() for s in args.special_types.split(",") if s.strip()},
            objectives=[o.strip() for o in args.objectives.split(",")] if args.objectives else None,
            players=args.players, min_per_objective=args.min_per_objective)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2) if args.json else format_report(report))
    return 1 if (args.strict and report["warnings"]) else 0


if __name__ == "__main__":
    sys.exit(main())
