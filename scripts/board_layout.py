#!/usr/bin/env python3
"""Generate a path-board layout with a target mix of square types (stdlib only).

Squares are numbered 0..length-1.  In "race" shape square 0 is the start and the
last square is the finish (both stay blank).  In "loop" shape (a spiral or a
board with no fixed start/end) every square can carry an effect.

Square types: question (Q), chance (C), bonus (B), penalty (P), blank (-).
Give the share you want for the first four (fractions that sum to <= 1); blank
fills the rest.  Counts use largest-remainder rounding, then the squares are
shuffled with --seed under two constraints: no more than --max-run identical
special squares in a row and no penalty/chance in the first --safe-start squares.

Output formats:
  json      a config you can pass straight to simulate_path.py
  markdown  a snaking table you can paste into a worksheet (rows alternate direction)
  svg       a printable snaking board (letters as well as colours, so it still
            reads in black and white)

Usage:
  python board_layout.py --length 30 --question 0.4 --chance 0.15 --bonus 0.1 --penalty 0.05 --seed 3 --format svg > board.svg
  python board_layout.py --length 24 --shape loop --question 0.5 --format json > board.json
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from xml.sax.saxutils import escape

TYPES = ["question", "chance", "bonus", "penalty"]
LETTER = {"question": "Q", "chance": "C", "bonus": "B", "penalty": "P", "blank": "-", "start": "S", "finish": "F"}
COLOUR = {"question": "#cfe3ff", "chance": "#ffe7a8", "bonus": "#c9f0c9", "penalty": "#f7c6c6",
          "blank": "#ffffff", "start": "#e0e0e0", "finish": "#e0e0e0"}


def allocate(slots: int, shares: dict[str, float]) -> dict[str, int]:
    """Largest-remainder allocation of `slots` squares to the types; blank gets the remainder."""
    raw = {t: shares[t] * slots for t in TYPES}
    counts = {t: int(v) for t, v in raw.items()}
    leftover = round(sum(raw.values())) - sum(counts.values())
    order = sorted(TYPES, key=lambda t: raw[t] - counts[t], reverse=True)
    for t in order[:max(0, leftover)]:
        counts[t] += 1
    counts["blank"] = slots - sum(counts.values())
    return counts


def valid(seq: list[str], offset: int, max_run: int, safe_start: int) -> bool:
    run, prev = 0, None
    for k, t in enumerate(seq):
        if t != "blank" and t == prev:
            run += 1
            if run > max_run:
                return False
        else:
            run = 1
        prev = t
        if offset + k < safe_start and t in ("penalty", "chance"):
            return False
    return True


def build(length: int, shares: dict[str, float], shape: str, max_run: int, safe_start: int,
          seed: int) -> list[str]:
    inner = length - 2 if shape == "race" else length
    offset = 1 if shape == "race" else 0
    counts = allocate(inner, shares)
    pool = [t for t, k in counts.items() for _ in range(k)]
    rng = random.Random(seed)
    for _ in range(5000):
        rng.shuffle(pool)
        if valid(pool, offset, max_run, safe_start):
            break
    else:
        raise ValueError("could not satisfy --max-run/--safe-start; relax them or lower the special-square share")
    return (["start"] + pool + ["finish"]) if shape == "race" else pool


def snake_rows(squares: list[str], cols: int) -> list[list[int]]:
    """Square indexes per row, alternating direction like a boustrophedon path."""
    rows = []
    for r in range(0, len(squares), cols):
        row = list(range(r, min(r + cols, len(squares))))
        if (r // cols) % 2 == 1:
            row = row[::-1]
        rows.append(row)
    return rows


def to_json(squares: list[str], shape: str, players: int) -> str:
    cfg = {
        "length": len(squares), "mode": "race" if shape == "race" else "timed",
        "players": players, "dice": {"sides": 6},
        "squares": {str(i): t for i, t in enumerate(squares) if t not in ("blank", "start", "finish")},
    }
    if shape == "loop":
        cfg["rounds"] = 12
    return json.dumps(cfg, indent=2)


def to_markdown(squares: list[str], cols: int) -> str:
    out = ["| " + " | ".join(f"col {c + 1}" for c in range(cols)) + " |",
           "|" + "---|" * cols]
    for row in snake_rows(squares, cols):
        cells = [f"{i} {LETTER[squares[i]]}" for i in row]
        pad = [""] * (cols - len(cells))
        cells = pad + cells if row and row[0] > row[-1] else cells + pad
        out.append("| " + " | ".join(cells) + " |")
    counts: dict[str, int] = {}
    for t in squares:
        counts[t] = counts.get(t, 0) + 1
    out.append("")
    out.append("Legend: Q question, C chance, B bonus, P penalty, - blank, S start, F finish.  "
               "Rows alternate direction.  Counts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    return "\n".join(out)


def to_svg(squares: list[str], cols: int, cell: int = 70) -> str:
    rows = snake_rows(squares, cols)
    w, h = cols * cell + 20, len(rows) * cell + 20
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
             f'font-family="sans-serif">', f'<rect width="{w}" height="{h}" fill="white"/>']
    for r, row in enumerate(rows):
        for c, idx in enumerate(row):
            if r % 2 == 1:
                c += cols - len(row)  # keep a short last row flush with the snake's turn
            x, y = 10 + c * cell, 10 + r * cell
            t = squares[idx]
            parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{COLOUR[t]}" '
                         f'stroke="#333" stroke-width="1.5"/>')
            parts.append(f'<text x="{x + 6}" y="{y + 16}" font-size="12">{idx}</text>')
            parts.append(f'<text x="{x + cell / 2}" y="{y + cell / 2 + 10}" font-size="26" '
                         f'text-anchor="middle">{escape(LETTER[t])}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Generate a path board with a target mix of "
                                 "question/chance/bonus/penalty squares.")
    ap.add_argument("--length", type=int, default=30, help="number of squares (default 30)")
    ap.add_argument("--shape", choices=["race", "loop"], default="race",
                    help="race = fixed start and finish; loop = no start/end, teacher calls time")
    ap.add_argument("--question", type=float, default=0.4, help="share of question squares (default 0.4)")
    ap.add_argument("--chance", type=float, default=0.15, help="share of chance squares (default 0.15)")
    ap.add_argument("--bonus", type=float, default=0.1, help="share of bonus squares (default 0.1)")
    ap.add_argument("--penalty", type=float, default=0.05, help="share of penalty squares (default 0.05)")
    ap.add_argument("--max-run", type=int, default=2, help="max identical special squares in a row (default 2)")
    ap.add_argument("--safe-start", type=int, default=3,
                    help="no penalty/chance squares among the first N squares (default 3)")
    ap.add_argument("--cols", type=int, default=6, help="squares per row in markdown/svg output (default 6)")
    ap.add_argument("--players", type=int, default=4, help="players written into the json config (default 4)")
    ap.add_argument("--format", choices=["json", "markdown", "svg"], default="markdown")
    ap.add_argument("--seed", type=int, default=1, help="random seed for a reproducible layout (default 1)")
    a = ap.parse_args(argv)
    if a.length < 5:
        ap.error("--length must be at least 5")
    if a.cols < 2:
        ap.error("--cols must be at least 2")
    shares = {"question": a.question, "chance": a.chance, "bonus": a.bonus, "penalty": a.penalty}
    if any(v < 0 for v in shares.values()) or sum(shares.values()) > 1 + 1e-9:
        ap.error("shares must be non-negative and sum to at most 1")
    try:
        squares = build(a.length, shares, a.shape, a.max_run, a.safe_start, a.seed)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if a.format == "json":
        print(to_json(squares, a.shape, a.players))
    elif a.format == "svg":
        print(to_svg(squares, a.cols))
    else:
        print(to_markdown(squares, a.cols))
    return 0


if __name__ == "__main__":
    sys.exit(main())
