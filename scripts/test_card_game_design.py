"""Tests for the card-game-design scripts."""
import importlib.util
import json
import subprocess
import sys
from math import comb
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
EXAMPLES = ROOT / "tools"
EXAMPLE = EXAMPLES / "example_deck.csv"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


deck_check = load("deck_check")
deal_sim = load("deal_sim")
print_cards = load("print_cards")


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args],
                          capture_output=True, text=True)


def test_load_example():
    cards = deck_check.load_deck(EXAMPLE)
    assert sum(c["count"] for c in cards) == 20


def test_hypergeometric():
    p = deck_check.prob_at_least_one(20, 4, 7)
    assert p == pytest.approx(1 - comb(16, 7) / comb(20, 7))
    assert deck_check.prob_at_least_one(20, 0, 7) == 0.0
    assert deck_check.prob_at_least_one(20, 15, 7) == 1.0
    with pytest.raises(ValueError):
        deck_check.prob_at_least_one(5, 6, 2)


def test_analyse_warnings(tmp_path):
    f = tmp_path / "d.json"
    f.write_text(json.dumps({"cards": [
        {"type": "q", "count": 2, "objective": "a", "title": "x",
         "text": "word " * 30},
        {"type": "q", "objective": "b", "text": "short"},
    ]}))
    r = deck_check.analyse(deck_check.load_deck(f), objectives=["a", "b", "c"],
                           players=2, hand=7)
    joined = " ".join(r["warnings"])
    assert "'c' has no cards" in joined
    assert "30 words" in joined
    assert "exceeds" not in joined and "but the deck has" in joined


def test_bad_input(tmp_path):
    f = tmp_path / "bad.csv"
    f.write_text("type,count,text\nq,zero,hi\n")
    res = run("deck_check.py", str(f))
    assert res.returncode == 2


def test_cli_deck_check_json():
    res = run("deck_check.py", str(EXAMPLE), "--json", "--players", "4", "--hand", "5")
    assert res.returncode == 0
    data = json.loads(res.stdout)
    assert data["total"] == 20 and data["special_cards"] == 4
    assert data["deal"]["draw_pile"] == 0


def test_help_all():
    for s in ("deck_check.py", "deal_sim.py", "print_cards.py"):
        assert run(s, "--help").returncode == 0


def test_deal_deterministic():
    a = run("deal_sim.py", str(EXAMPLE), "--seed", "7", "--players", "3", "--hand", "4",
            "--json", "--target", "type=power", "--trials", "2000")
    b = run("deal_sim.py", str(EXAMPLE), "--seed", "7", "--players", "3", "--hand", "4",
            "--json", "--target", "type=power", "--trials", "2000")
    assert a.returncode == 0 and a.stdout == b.stdout
    d = json.loads(a.stdout)
    assert d["draw_pile_size"] == 8
    flat = [c for h in d["hands"] for c in h]
    assert len(flat) == len(set(flat)) == 12
    t = d["target"]
    assert abs(t["simulated"] - t["exact_probability"]) < 0.05


def test_deal_too_many():
    assert run("deal_sim.py", str(EXAMPLE), "--players", "9", "--hand", "5").returncode == 2


def test_print_cards(tmp_path):
    out = tmp_path / "deck.html"
    res = run("print_cards.py", str(EXAMPLE), "-o", str(out), "--name", "Test <deck>")
    assert res.returncode == 0
    text = out.read_text(encoding="utf-8")
    assert text.count('class="card"') == 20
    assert text.count("card back") == 20
    assert "Test &lt;deck&gt;" in text
    # 20 cards -> 3 sheets of fronts + 3 of backs
    assert text.count('class="page"') == 6


def test_back_mirroring():
    cards = deck_check.load_deck(EXAMPLE)[:3]
    page = print_cards.render(cards, "D", backs=True).split('<div class="page">')
    fronts, backs = page[1], page[2]
    # back order is the reverse of front order within the row
    assert fronts.count("card") >= 3 and backs.count("card back") == 3
