"""Tests for the game-engineering skill scripts."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
EXAMPLES = ROOT / "tools"


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


audit_design = load("audit_design")
reward_ladder = load("reward_ladder")
flow_curve = load("flow_curve")


def run(script: str, *args: str):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        capture_output=True, text=True, encoding="utf-8",
    )


# ---------- CLI behaviour ----------

@pytest.mark.parametrize("script", ["audit_design.py", "reward_ladder.py", "flow_curve.py"])
def test_help_works(script):
    r = run(script, "--help")
    assert r.returncode == 0
    assert "usage" in r.stdout.lower()


@pytest.mark.parametrize("script,example", [
    ("audit_design.py", "design_reading_quest.json"),
    ("reward_ladder.py", "rewards_class_store.json"),
    ("flow_curve.py", "curve_unit_plan.json"),
])
def test_json_output_is_valid_and_deterministic(script, example):
    path = str(EXAMPLES / example)
    a = run(script, path, "--format", "json")
    b = run(script, path, "--format", "json")
    assert a.returncode == 0
    json.loads(a.stdout)
    assert a.stdout == b.stdout


@pytest.mark.parametrize("script", ["audit_design.py", "reward_ladder.py", "flow_curve.py"])
def test_bad_input_exits_2(script, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    assert run(script, str(bad)).returncode == 2
    assert run(script, str(tmp_path / "missing.json")).returncode == 2


# ---------- audit_design ----------

def test_audit_flawed_design_reports_gaps():
    data = json.loads((EXAMPLES / "design_reading_quest.json").read_text(encoding="utf-8"))
    res = audit_design.audit(audit_design.load_design(data))
    text = " ".join(res["gaps"])
    assert "voluntary" in text
    assert "explorers" in text and "socializers" in text
    assert "endgame" in text
    assert "stuff" in text
    assert res["score"] < 5


def test_audit_fixed_design_scores_full():
    data = json.loads((EXAMPLES / "design_reading_quest_fixed.json").read_text(encoding="utf-8"))
    res = audit_design.audit(audit_design.load_design(data))
    assert res["gaps"] == []
    assert res["score"] == res["score_max"]


def test_drive_names_and_numbers_are_equivalent():
    assert audit_design.parse_drive("Epic Meaning") == 1
    assert audit_design.parse_drive("loss-avoidance") == 8
    assert audit_design.parse_drive("5") == 5
    assert audit_design.parse_player("Killer") == "competitor"


@pytest.mark.parametrize("bad", [0, 9, "nonsense", True])
def test_invalid_drive_rejected(bad):
    with pytest.raises(audit_design.DesignError):
        audit_design.parse_drive(bad)


def test_black_hat_heavy_design_flagged():
    data = {"voluntary": True, "measurement_plan": True, "update_plan": True,
            "mechanics": [{"name": "timer", "drives": [6, 8], "player_types": ["achiever"],
                           "phase": "onboarding", "rewards": ["status"]},
                          {"name": "meaning", "drives": [1], "player_types": ["explorer"],
                           "phase": "endgame", "rewards": ["access"]}]}
    res = audit_design.audit(audit_design.load_design(data))
    assert any("outweigh" in g for g in res["gaps"])


def test_empty_mechanics_rejected():
    with pytest.raises(audit_design.DesignError):
        audit_design.load_design({"mechanics": []})


def test_markdown_report_has_sections():
    data = json.loads((EXAMPLES / "design_reading_quest.json").read_text(encoding="utf-8"))
    out = run("audit_design.py", str(EXAMPLES / "design_reading_quest.json")).stdout
    assert out.startswith("# Design audit")
    assert "## Gaps" in out and "## Octalysis drives" in out
    assert data["name"] in out


# ---------- reward_ladder ----------

def test_reward_ladder_flags_stuff_inflation_and_loved_activity():
    data = json.loads((EXAMPLES / "rewards_class_store.json").read_text(encoding="utf-8"))
    res = reward_ladder.check(reward_ladder.load_rewards(data))
    msgs = [f["message"] for f in res["findings"]]
    assert any("stuff" in m and "75%" in m for m in msgs)
    assert any("every action" in m for m in msgs)
    assert any("already love" in m for m in msgs)
    assert res["findings"][0]["severity"] == "high"
    assert res["health"] < 5


def test_reward_ladder_balanced_set_is_clean():
    data = json.loads((EXAMPLES / "rewards_balanced.json").read_text(encoding="utf-8"))
    res = reward_ladder.check(reward_ladder.load_rewards(data))
    assert res["findings"] == []
    assert res["health"] == 10
    assert res["ladder"][0]["type"] == "status"
    assert res["ladder"][-1]["type"] == "stuff"


def test_reward_ladder_rejects_unknown_type():
    with pytest.raises(reward_ladder.RewardError):
        reward_ladder.load_rewards({"rewards": [{"name": "x", "type": "gold"}]})


# ---------- flow_curve ----------

def test_flow_curve_detects_spike_hard_start_and_flat_run():
    data = json.loads((EXAMPLES / "curve_unit_plan.json").read_text(encoding="utf-8"))
    res = flow_curve.analyze(flow_curve.load_steps(data))
    text = " ".join(res["findings"])
    assert "Start is too hard" in text
    assert "Spike" in text
    assert "Flat stretch" in text
    zones = [r["zone"] for r in res["steps"]]
    assert zones[0] == "anxiety" and "boredom" in zones


def test_flow_curve_healthy_plan_is_clean():
    data = json.loads((EXAMPLES / "curve_healthy.json").read_text(encoding="utf-8"))
    res = flow_curve.analyze(flow_curve.load_steps(data))
    assert res["findings"] == []
    assert res["flow_share"] == 1.0


def test_flow_curve_tolerance_option():
    data = {"steps": [{"name": "a", "challenge": 2, "skill": 2},
                      {"name": "b", "challenge": 4, "skill": 2.5}]}
    strict = flow_curve.analyze(flow_curve.load_steps(data), tolerance=1.0)
    loose = flow_curve.analyze(flow_curve.load_steps(data), tolerance=2.0)
    assert strict["steps"][1]["zone"] == "anxiety"
    assert loose["steps"][1]["zone"] == "flow"


@pytest.mark.parametrize("payload", [
    {"steps": [{"name": "only", "challenge": 1, "skill": 1}]},
    {"steps": [{"challenge": 11, "skill": 1}, {"challenge": 1, "skill": 1}]},
    {"steps": [{"challenge": "x", "skill": 1}, {"challenge": 1, "skill": 1}]},
])
def test_flow_curve_invalid_input(payload):
    with pytest.raises(flow_curve.CurveError):
        flow_curve.load_steps(payload)
