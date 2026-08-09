#!/usr/bin/env python3
"""Shuffle and deal a deck, and estimate by simulation how often an opening
hand holds a given card type or objective. Deterministic with --seed.

Uses the same deck schema as deck_check.py (run deck_check.py --help).
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_check import expand, load_deck, prob_at_least_one  # noqa: E402


def label(card: dict) -> str:
    return card["title"] or card["text"][:24] or card["type"]


def deal(cards: list[dict], players: int, hand: int, rng: random.Random):
    """Shuffle the expanded deck and deal `hand` cards to each player."""
    deck = expand(cards)
    if players * hand > len(deck):
        raise ValueError(f"{players} x {hand} cards exceeds deck of {len(deck)}")
    rng.shuffle(deck)
    hands = [deck[i * hand:(i + 1) * hand] for i in range(players)]
    return hands, deck[players * hand:]


def simulate(cards: list[dict], hand: int, trials: int, field: str,
             value: str, rng: random.Random) -> float:
    """Fraction of random opening hands holding >= 1 card with card[field]==value."""
    deck = expand(cards)
    hits = 0
    for _ in range(trials):
        h = rng.sample(deck, min(hand, len(deck)))
        if any(c[field] == value for c in h):
            hits += 1
    return hits / trials


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("deck", help="deck .csv or .json")
    ap.add_argument("--players", type=int, default=4)
    ap.add_argument("--hand", type=int, default=7)
    ap.add_argument("--seed", type=int, default=1, help="random seed (default 1)")
    ap.add_argument("--trials", type=int, default=0,
                    help="Monte Carlo trials for --target (0 = skip)")
    ap.add_argument("--target", help="field=value to look for, e.g. type=power "
                                     "or objective=asia")
    ap.add_argument("--json", action="store_true")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    rng = random.Random(args.seed)
    try:
        cards = load_deck(args.deck)
        hands, pile = deal(cards, args.players, args.hand, rng)
        result = {"seed": args.seed,
                  "hands": [[label(c) for c in h] for h in hands],
                  "draw_pile_size": len(pile)}
        if args.target:
            field, _, value = args.target.partition("=")
            if field not in ("type", "objective") or not value:
                raise ValueError("--target must look like type=power or objective=x")
            total = sum(c["count"] for c in cards)
            k = sum(c["count"] for c in cards if c[field] == value)
            result["target"] = {"field": field, "value": value, "copies": k,
                                "exact_probability": prob_at_least_one(total, k, args.hand)}
            if args.trials:
                result["target"]["simulated"] = simulate(
                    cards, args.hand, args.trials, field, value, rng)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for i, h in enumerate(result["hands"], 1):
            print(f"Player {i}: {', '.join(h)}")
        print(f"Draw pile: {result['draw_pile_size']} cards")
        if "target" in result:
            t = result["target"]
            line = (f"P(hand has >=1 {t['field']}={t['value']}, "
                    f"{t['copies']} copies) exact {t['exact_probability']:.1%}")
            if "simulated" in t:
                line += f", simulated {t['simulated']:.1%}"
            print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
