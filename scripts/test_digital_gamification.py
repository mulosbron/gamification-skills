"""Tests for the digital-gamification scripts."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


xp = load("xp_curve")
unlock = load("unlock_plan")
lb = load("leaderboard_sim")


def run(script, *args, stdin=None):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], input=stdin,
                          capture_output=True, text=True, encoding="utf-8")


# --- xp_curve ---------------------------------------------------------------
@pytest.mark.parametrize("curve", ["linear", "quadratic", "exponential"])
def test_xp_monotonic_and_endpoints(curve):
    res = xp.build({"levels": 12, "max_xp": 1860, "curve": curve})
    values = [r["xp"] for r in res["levels"]]
    assert values[0] == 0 and values[-1] == 1860
    assert values == sorted(values)


def test_xp_quadratic_is_front_loaded():
    res = xp.build({"levels": 10, "max_xp": 1000, "curve": "quadratic"})
    deltas = [r["delta"] for r in res["levels"][1:]]
    assert deltas[0] < deltas[-1]


def test_xp_grades_and_ranks():
    res = xp.build({"levels": 12, "max_xp": 1860,
                    "grades": ["F", "D-", "D", "D+", "C-", "C", "C+", "B-", "B", "B+", "A-", "A"]})
    assert res["levels"][0]["grade"] == "F" and res["levels"][-1]["grade"] == "A"
    assert res["levels"][0]["rank"] == "Novice" and res["levels"][-1]["rank"] == "Master"


def test_xp_budget_warnings():
    low = xp.build({"levels": 5, "max_xp": 1000, "sources": [{"name": "q", "xp": 10, "count": 10}]})
    assert any("nobody can reach" in w for w in low["warnings"])
    high = xp.build({"levels": 5, "max_xp": 1000, "sources": [{"name": "q", "xp": 1000, "count": 2}]})
    assert any("trivial" in w for w in high["warnings"])


def test_xp_validation_errors():
    for bad in ({"levels": 1, "max_xp": 10}, {"levels": 5, "max_xp": 0},
                {"levels": 5, "max_xp": 10, "curve": "zigzag"}):
        with pytest.raises(ValueError):
            xp.build(bad)


def test_xp_cli_formats_and_determinism():
    spec = json.dumps({"levels": 6, "max_xp": 500, "curve": "exponential"})
    a = run("xp_curve.py", "-", "--format", "json", stdin=spec)
    b = run("xp_curve.py", "-", "--format", "json", stdin=spec)
    assert a.returncode == 0 and a.stdout == b.stdout
    assert len(json.loads(a.stdout)["levels"]) == 6
    csv_out = run("xp_curve.py", "-", "--format", "csv", stdin=spec)
    assert csv_out.stdout.splitlines()[0].startswith("level,xp")
    md = run("xp_curve.py", "-", stdin=spec)
    assert "| Level |" in md.stdout


def test_xp_cli_bad_input_exit_code():
    r = run("xp_curve.py", "-", stdin="{not json")
    assert r.returncode == 2 and "error" in r.stderr
    assert run("xp_curve.py", "--help").returncode == 0


# --- unlock_plan ------------------------------------------------------------
def test_unlock_auto_placement_spreads_stages():
    plan = unlock.build({"weeks": 8, "elements": [
        {"name": "Badges", "stage": 1, "story_line": "s", "low_tech": "l"},
        {"name": "Teams", "stage": 2, "story_line": "s", "low_tech": "l"},
        {"name": "Market", "stage": 3, "story_line": "s", "low_tech": "l"}]})
    weeks = {u["name"]: w["week"] for w in plan["timeline"] for u in w["unlocks"]}
    assert weeks == {"Badges": 1, "Teams": 3, "Market": 6}
    assert plan["warnings"] == []
    assert plan["timeline"][1]["retune"] is True  # default retune week 2


def test_unlock_warnings():
    plan = unlock.build({"weeks": 4, "elements": [
        {"name": "A", "week": 1}, {"name": "B", "week": 1}, {"name": "C", "week": 1},
        {"name": "D", "week": 2, "requires": ["E"], "story_line": "x", "low_tech": "y"},
        {"name": "E", "week": 3, "story_line": "x", "low_tech": "y"}]})
    text = " ".join(plan["warnings"])
    assert "Week 1 introduces 3" in text
    assert "no story_line" in text and "no low_tech" in text
    assert "unlocks before its requirement" in text


def test_unlock_validation():
    with pytest.raises(ValueError):
        unlock.build({"weeks": 4, "elements": [{"name": "A"}, {"name": "A"}]})
    with pytest.raises(ValueError):
        unlock.build({"weeks": 4, "elements": [{"name": "A", "week": 9}]})


def test_unlock_cli_markdown():
    spec = json.dumps({"title": "T", "weeks": 3, "elements": [{"name": "Badges"}]})
    r = run("unlock_plan.py", "-", stdin=spec)
    assert r.returncode == 0 and "| Week |" in r.stdout and "Badges" in r.stdout
    assert run("unlock_plan.py", "--help").returncode == 0


# --- leaderboard_sim --------------------------------------------------------
def test_leaderboard_deterministic_and_shape():
    a = lb.simulate({"seed": 7})
    b = lb.simulate({"seed": 7})
    assert a == b
    assert len(a["weekly"]) == 10
    assert a["weekly"][0]["new_personal_best"] == a["params"]["students"]
    always = [r["bottom_quartile_always"] for r in a["weekly"]]
    assert always == sorted(always, reverse=True)  # can only shrink


def test_leaderboard_catch_up_helps_bottom():
    base = lb.simulate({"seed": 3, "spread": 0.8, "weeks": 12})
    help_ = lb.simulate({"seed": 3, "spread": 0.8, "weeks": 12, "catch_up": 0.5})
    assert help_["summary"]["final_below_half_leader"] <= base["summary"]["final_below_half_leader"]


def test_leaderboard_validation_and_cli():
    with pytest.raises(ValueError):
        lb.simulate({"students": 2})
    r = run("leaderboard_sim.py", "--format", "csv")
    assert r.returncode == 0 and r.stdout.splitlines()[0].startswith("week,")
    assert run("leaderboard_sim.py", "--help").returncode == 0
