"""Tests for the escape-game-design scripts."""
import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
EXAMPLE = ROOT / "tools" / "kindergarten-shapes-chain.json"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


vc = load("validate_chain")
ck = load("cipher_kit")
sc = load("station_cards")


def example():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def test_example_chain_is_valid():
    res = vc.analyse(example())
    assert res["errors"] == []
    assert res["critical_path"] == ["s1", "s2", "s3", "s4"]
    assert res["critical_minutes"] == 55


def test_cycle_detected():
    c = example()
    c["stations"][0]["requires"] = ["s4"]
    res = vc.analyse(c)
    assert any("cycle" in e for e in res["errors"])


def test_missing_hint_and_link():
    c = example()
    c["stations"][1]["hints"] = []
    c["stations"][2]["curriculum_link"] = ""
    errs = " ".join(vc.analyse(c)["errors"])
    assert "s2: no hint" in errs and "s3: no curriculum link" in errs


def test_dead_end_and_item_order():
    c = copy.deepcopy(example())
    c["stations"].append({"id": "x", "name": "Side", "minutes": 3, "difficulty": 1,
                          "hints": ["h"], "curriculum_link": "c"})
    c["stations"][1]["needs_items"] = ["nonexistent"]
    errs = " ".join(vc.analyse(c)["errors"])
    assert "x: does not lead" in errs
    assert "nonexistent" in errs


def test_time_overrun():
    c = example()
    c["session_minutes"] = 40
    assert any("exceeds available" in e for e in vc.analyse(c)["errors"])


def test_parallel_branches_use_longest_path():
    c = example()
    c["stations"][2]["requires"] = ["s1"]  # s3 parallel to s2
    c["stations"][3]["requires"] = ["s2", "s3"]
    res = vc.analyse(c)
    assert res["critical_path"] == ["s1", "s2", "s4"]
    assert res["critical_minutes"] == 10 + 20 + 15


def test_cli_exit_codes(tmp_path):
    ok = subprocess.run([sys.executable, str(SCRIPTS / "validate_chain.py"), str(EXAMPLE)],
                        capture_output=True, text=True, encoding="utf-8")
    assert ok.returncode == 0
    bad = tmp_path / "bad.json"
    c = example()
    c["session_minutes"] = 10
    bad.write_text(json.dumps(c), encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPTS / "validate_chain.py"), str(bad)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 1
    r = subprocess.run([sys.executable, str(SCRIPTS / "validate_chain.py"), str(tmp_path / "nope.json")],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 2


def test_caesar_roundtrip_and_known():
    assert ck.caesar("ABC XYZ", 3) == "DEF ABC"
    assert ck.caesar(ck.caesar("Hello", 5), 5, decode=True) == "HELLO"


def test_custom_alphabet():
    encoded = ck.caesar("ACE", 1, "ABCDE")
    assert encoded == "BDA"
    assert ck.caesar(encoded, 1, "ABCDE", decode=True) == "ACE"
    assert ck.atbash("A", "ABCDE") == "E"
    assert len(ck.alphabet_chars("ABCDE")) == 5


def test_atbash_involution():
    assert ck.atbash(ck.atbash("SECRET")) == "SECRET"


def test_a1z26():
    assert ck.a1z26("KEY") == "11-5-25"
    assert ck.a1z26("11-5-25", decode=True) == "KEY"
    assert ck.a1z26("go on") == "7-15/15-14"


def test_keyword_and_morse():
    assert ck.keyword_alphabet("ZEBRA").startswith("ZEBRAC")
    assert ck.keyword(ck.keyword("HELLO", "ZEBRA"), "ZEBRA", decode=True) == "HELLO"
    assert ck.morse("SOS") == "... --- ..."
    assert ck.morse("... --- ...", decode=True) == "SOS"


def test_lockcode_deterministic():
    assert ck.lockcode("KEY", 4) == "0041"
    assert ck.lockcode("KEY", 4) == ck.lockcode("key", 4)
    assert ck.lockcode("KEY", 3, "positions") == "155"
    assert len(ck.lockcode("LANTERN", 4, "length")) == 4


def test_cipher_cli_output():
    r = subprocess.run([sys.executable, str(SCRIPTS / "cipher_kit.py"), "--alphabet", "en",
                        "caesar", "GAME", "--shift", "1"],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0
    assert r.stdout.strip() == ck.caesar("GAME", 1, "en")


def test_station_cards():
    text = sc.render(example())
    assert "Station 1" in text and "Hint 1" in text
    blank = sc.render(example(), show_solutions=False)
    assert "Teacher approves the finished shape" not in blank
