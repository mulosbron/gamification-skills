#!/usr/bin/env python3
"""Render a deck to a printable, self-contained HTML file.

Layout: 9 cards per A4 page (3 x 3, 63 x 88 mm poker size). Fronts and
backs alternate page by page; back pages are mirrored so that duplex
printing with "flip on long edge" lines each back up behind its front.
Uses the deck schema of deck_check.py. Stdlib only, deterministic.
"""
from __future__ import annotations

import argparse
import html
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_check import expand, load_deck  # noqa: E402

PALETTE = ["#cfe8ff", "#ffe2b8", "#d9f2c9", "#f5d0e6", "#e4dcff",
           "#fff3b0", "#c9f0ee", "#ffd0cc"]
# Each type also gets a distinct symbol so cards stay readable in greyscale.
SYMBOLS = ["●", "▲", "■", "★", "◆", "✦", "◐", "♥"]
PER_PAGE, COLS = 9, 3

CSS = """
@page { size: A4; margin: 0; }
body { margin: 0; font-family: Arial, Helvetica, sans-serif; }
.page { width: 210mm; height: 297mm; display: grid;
  grid-template-columns: repeat(3, 63mm); grid-template-rows: repeat(3, 88mm);
  justify-content: center; align-content: center; page-break-after: always; }
.card { box-sizing: border-box; width: 63mm; height: 88mm; border: 0.3mm dashed #888;
  padding: 4mm; display: flex; flex-direction: column; overflow: hidden; }
.card .kind { font-size: 9pt; font-weight: bold; text-transform: uppercase; }
.card .title { font-size: 15pt; font-weight: bold; margin: 3mm 0; }
.card .text { font-size: 11pt; line-height: 1.25; flex: 1; }
.card .obj { font-size: 8pt; color: #333; }
.back { align-items: center; justify-content: center; text-align: center; }
.back .deckname { font-size: 18pt; font-weight: bold; }
.back .sym { font-size: 40pt; }
"""


def type_style(cards: list[dict]) -> dict[str, tuple[str, str]]:
    types = sorted({c["type"] for c in cards})
    return {t: (PALETTE[i % len(PALETTE)], SYMBOLS[i % len(SYMBOLS)])
            for i, t in enumerate(types)}


def front_html(c: dict, style: dict) -> str:
    color, sym = style[c["type"]]
    e = html.escape
    obj = f'<div class="obj">{e(c["objective"])}</div>' if c["objective"] else ""
    return (f'<div class="card" style="background:{color}">'
            f'<div class="kind">{sym} {e(c["type"])}</div>'
            f'<div class="title">{e(c["title"])}</div>'
            f'<div class="text">{e(c["text"])}</div>{obj}</div>')


def back_html(c: dict, style: dict, name: str) -> str:
    color, sym = style[c["type"]]
    return (f'<div class="card back" style="background:{color}">'
            f'<div class="sym">{sym}</div>'
            f'<div class="deckname">{html.escape(name)}</div></div>')


def chunks(seq: list, n: int):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def render(cards: list[dict], name: str = "Deck", backs: bool = True,
           shuffle_seed: int | None = None) -> str:
    deck = expand(cards)
    if shuffle_seed is not None:
        random.Random(shuffle_seed).shuffle(deck)
    style = type_style(deck)
    pages = []
    for group in chunks(deck, PER_PAGE):
        pages.append('<div class="page">' + "".join(front_html(c, style) for c in group)
                     + "</div>")
        if backs:
            rows = list(chunks(group, COLS))
            mirrored = [c for row in rows for c in reversed(row)]
            pages.append('<div class="page">'
                         + "".join(back_html(c, style, name) for c in mirrored) + "</div>")
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8">'
            f'<title>{html.escape(name)}</title><style>{CSS}</style></head>'
            f'<body>{"".join(pages)}</body></html>')


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("deck", help="deck .csv or .json (schema: see deck_check.py --help)")
    ap.add_argument("-o", "--output", default="deck.html", help="output HTML path")
    ap.add_argument("--name", default="Deck", help="deck name printed on card backs")
    ap.add_argument("--no-backs", action="store_true", help="fronts only")
    ap.add_argument("--seed", type=int, help="shuffle card order with this seed "
                                             "(default: keep file order)")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cards = load_deck(args.deck)
        text = render(cards, args.name, not args.no_backs, args.seed)
        Path(args.output).write_text(text, encoding="utf-8")
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    n = sum(c["count"] for c in cards)
    print(f"wrote {args.output}: {n} cards, {-(-n // PER_PAGE)} sheet(s) of fronts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
