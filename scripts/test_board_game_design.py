"""Tests for the board-game-design scripts."""
import importlib.util
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
EXAMPLES = ROOT / "tools"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


sim = load("simulate_path")
layout = load("board_layout")


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args],
                          capture_output=True, text=True)


def test_one_face_die_is_deterministic():
    cfg = sim.normalise({"length": 11, "players": 2, "dice": {"faces": [1]}})
    res = sim.analyse(cfg, games=20, seed=1)
    # 10 steps from square 0 to square 10; seat 1 moves first so it always wins on round 10
    assert res["rounds"]["median"] == 10
    assert res["win_share"] == [1.0, 0.0]


def test_same_seed_same_result_and_seed_matters():
    cfg = sim.normalise(json.loads((EXAMPLES / "race_path.json").read_text()))
    a = sim.analyse(cfg, 300, seed=5)
    b = sim.analyse(cfg, 300, seed=5)
    c = sim.analyse(cfg, 300, seed=6)
    assert a == b
    assert a != c


def test_jump_square_shortens_game():
    plain = sim.normalise({"length": 40, "players": 3})
    ladder = sim.normalise({"length": 40, "players": 3,
                            "squares": {"3": {"type": "jump", "to": 30}, "4": {"type": "jump", "to": 30},
                                        "5": {"type": "jump", "to": 30}, "6": {"type": "jump", "to": 30}}})
    assert sim.analyse(ladder, 400, 2)["rounds"]["median"] < sim.analyse(plain, 400, 2)["rounds"]["median"]


def test_timed_mode_runs_fixed_rounds_and_reports_margin():
    cfg = sim.normalise(json.loads((EXAMPLES / "guardians_loop.json").read_text()))
    res = sim.analyse(cfg, 200, seed=3)
    assert res["rounds"]["median"] == cfg["rounds"]
    assert "winning_margin_points" in res and "minutes" in res
    assert sum(res["win_share"]) == pytest.approx(1.0)


def test_bad_config_rejected():
    for bad in ({"length": 2}, {"length": 10, "squares": {"99": "bonus"}},
                {"length": 10, "squares": {"3": "lava"}}, {"length": 10, "p_correct": [0.5]},
                {"length": 10, "squares": {"3": {"type": "jump"}}}):
        with pytest.raises(sim.ConfigError):
            sim.normalise(bad)


def test_cli_json_and_error(tmp_path):
    ok = run("simulate_path.py", str(EXAMPLES / "race_path.json"), "--games", "100", "--seed", "2", "--json")
    assert ok.returncode == 0
    assert json.loads(ok.stdout)["games"] == 100
    bad = tmp_path / "bad.json"
    bad.write_text('{"length": 1}')
    err = run("simulate_path.py", str(bad))
    assert err.returncode == 2 and "length" in err.stderr


def test_help_flags():
    for s in ("simulate_path.py", "board_layout.py"):
        assert run(s, "--help").returncode == 0


def test_layout_counts_and_constraints():
    sq = layout.build(30, {"question": 0.4, "chance": 0.1, "bonus": 0.1, "penalty": 0.1}, "race", 2, 3, seed=9)
    assert len(sq) == 30 and sq[0] == "start" and sq[-1] == "finish"
    assert sq.count("question") == 11  # 28 inner squares * 0.4 = 11.2
    assert "penalty" not in sq[:3] and "chance" not in sq[:3]
    for i in range(len(sq) - 3):
        window = sq[i:i + 3]
        assert not (window[0] == window[1] == window[2] != "blank")


def test_layout_is_deterministic():
    a = run("board_layout.py", "--seed", "4", "--format", "json").stdout
    b = run("board_layout.py", "--seed", "4", "--format", "json").stdout
    c = run("board_layout.py", "--seed", "5", "--format", "json").stdout
    assert a == b != c


def test_layout_json_feeds_simulator(tmp_path):
    out = run("board_layout.py", "--length", "24", "--shape", "loop", "--format", "json", "--seed", "2")
    assert out.returncode == 0
    path = tmp_path / "b.json"
    path.write_text(out.stdout)
    res = run("simulate_path.py", str(path), "--games", "50", "--json")
    assert res.returncode == 0
    assert json.loads(res.stdout)["mode"] == "timed"


def test_layout_svg_is_wellformed_and_markdown_has_table():
    svg = run("board_layout.py", "--length", "20", "--format", "svg").stdout
    root = ET.fromstring(svg)
    assert root.tag.endswith("svg")
    md = run("board_layout.py", "--length", "20", "--format", "markdown").stdout
    assert md.startswith("| col 1")


def test_layout_rejects_overfull_shares():
    r = run("board_layout.py", "--question", "0.9", "--chance", "0.3")
    assert r.returncode != 0
