#!/usr/bin/env python3
"""Encode, decode and generate lock codes for classroom ciphers.

Subcommands:
  caesar   --shift N [--decode]        shift letters
  atbash                                reverse alphabet (self-inverse)
  a1z26                [--decode]       letters <-> positions, e.g. KEY -> 11-5-25
  keyword  --keyword WORD [--decode]    keyword substitution alphabet
  morse                [--decode]       Morse (Latin letters, digits)
  lockcode --answer WORD --digits N [--method sum|positions|length]
           derive a numeric lock code from a puzzle answer

Alphabets: use the `en` preset (26 letters, default) or provide an ordered
custom character sequence with `--alphabet`. Alphabet characters must normalize
to unique, single uppercase characters. Characters outside the alphabet pass
through unchanged. Morse uses the standard A-Z table. Output is deterministic.
"""
import argparse
import sys

ALPHABETS = {"en": "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.",
    "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.",
    "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-", "U": "..-",
    "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
}


def alphabet_chars(alpha="en"):
    raw = ALPHABETS.get(alpha, alpha)
    chars = []
    for char in raw:
        normalized = char.upper()
        if len(normalized) != 1:
            raise ValueError("alphabet characters must uppercase to one character")
        chars.append(normalized)
    if len(chars) < 2 or len(set(chars)) != len(chars):
        raise ValueError("alphabet must contain at least two unique characters")
    return "".join(chars)


def _map(text, src, dst):
    table = dict(zip(src, dst))
    return "".join(table.get(ch.upper(), ch.upper()) for ch in text)


def caesar(text, shift, alpha="en", decode=False):
    a = alphabet_chars(alpha)
    n = len(a)
    s = (-shift if decode else shift) % n
    return _map(text, a, a[s:] + a[:s])


def atbash(text, alpha="en"):
    a = alphabet_chars(alpha)
    return _map(text, a, a[::-1])


def a1z26(text, alpha="en", decode=False):
    a = alphabet_chars(alpha)
    if decode:
        out = []
        for word in text.strip().split("/"):
            letters = []
            for tok in word.strip().split("-"):
                tok = tok.strip()
                if not tok:
                    continue
                i = int(tok)
                if not 1 <= i <= len(a):
                    raise ValueError(f"number {i} outside 1-{len(a)}")
                letters.append(a[i - 1])
            out.append("".join(letters))
        return " ".join(out)
    words = []
    for word in text.upper().split():
        words.append("-".join(str(a.index(c) + 1) for c in word if c in a))
    return " / ".join(words).replace(" / ", "/")


def keyword_alphabet(keyword, alpha="en"):
    a = alphabet_chars(alpha)
    seen = []
    for c in keyword.upper() + a:
        if c in a and c not in seen:
            seen.append(c)
    return "".join(seen)


def keyword(text, kw, alpha="en", decode=False):
    a = alphabet_chars(alpha)
    k = keyword_alphabet(kw, alpha)
    return _map(text, k, a) if decode else _map(text, a, k)


def morse(text, decode=False):
    if decode:
        rev = {v: k for k, v in MORSE.items()}
        words = text.strip().split("/")
        return " ".join("".join(rev.get(t, "?") for t in w.split()) for w in words)
    words = []
    for w in text.upper().split():
        words.append(" ".join(MORSE[c] for c in w if c in MORSE))
    return " / ".join(words).replace(" / ", "/")


def lockcode(answer, digits, method="sum", alpha="en"):
    a = alphabet_chars(alpha)
    letters = [c for c in answer.upper() if c in a]
    if not letters:
        raise ValueError("answer has no letters in the chosen alphabet")
    pos = [a.index(c) + 1 for c in letters]
    if method == "sum":
        return str(sum(pos) % (10 ** digits)).zfill(digits)
    if method == "positions":
        return "".join(str(pos[i % len(pos)] % 10) for i in range(digits))
    if method == "length":
        return str(len(letters) * 111).zfill(digits)[-digits:]
    raise ValueError("unknown method")


def build_parser():
    ap = argparse.ArgumentParser(description="Classroom cipher and lock-code toolkit.")
    ap.add_argument("--alphabet", default="en",
                    help="preset 'en' or an ordered custom character sequence")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("caesar", "atbash", "a1z26", "keyword", "morse"):
        p = sub.add_parser(name)
        p.add_argument("text")
        if name != "atbash":
            p.add_argument("--decode", action="store_true")
        if name == "caesar":
            p.add_argument("--shift", type=int, required=True)
        if name == "keyword":
            p.add_argument("--keyword", required=True)
    p = sub.add_parser("lockcode", help="derive a numeric lock code from an answer")
    p.add_argument("--answer", required=True)
    p.add_argument("--digits", type=int, default=4)
    p.add_argument("--method", choices=["sum", "positions", "length"], default="sum")
    return ap


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    al = args.alphabet
    try:
        if args.cmd == "caesar":
            out = caesar(args.text, args.shift, al, args.decode)
        elif args.cmd == "atbash":
            out = atbash(args.text, al)
        elif args.cmd == "a1z26":
            out = a1z26(args.text, al, args.decode)
        elif args.cmd == "keyword":
            out = keyword(args.text, args.keyword, al, args.decode)
        elif args.cmd == "morse":
            if al != "en":
                raise ValueError("Morse uses the standard A-Z alphabet")
            out = morse(args.text, args.decode)
        else:
            out = lockcode(args.answer, args.digits, args.method, al)
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
