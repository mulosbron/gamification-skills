from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
AGENTS = [
    "board-game-design-agent.md",
    "card-game-design-agent.md",
    "digital-gamification-agent.md",
    "escape-game-design-agent.md",
    "game-engineering-agent.md",
]

EXPECTED_TOOL_SCRIPTS = 14
EXPECTED_REFERENCES = 35
EXPECTED_EXAMPLES = 12
EXPECTED_TESTS = 5

SMOKE_COMMANDS = [
    ("card-game-design", ["scripts/deck_check.py", "tools/example_deck.csv", "--players", "4", "--hand", "4"]),
    ("card-game-design", ["scripts/deal_sim.py", "tools/example_deck.csv", "--players", "4", "--hand", "4", "--seed", "3", "--target", "type=power", "--trials", "200"]),
    ("board-game-design", ["scripts/board_layout.py", "--length", "20", "--format", "json", "--seed", "3"]),
    ("board-game-design", ["scripts/simulate_path.py", "tools/race_path.json", "--games", "200", "--seed", "7"]),
    ("escape-game-design", ["scripts/validate_chain.py", "tools/kindergarten-shapes-chain.json"]),
    ("escape-game-design", ["scripts/cipher_kit.py", "--alphabet", "en", "caesar", "GAME", "--shift", "3"]),
    ("escape-game-design", ["scripts/station_cards.py", "tools/kindergarten-shapes-chain.json"]),
    ("digital-gamification", ["scripts/xp_curve.py", "tools/four-week-xp.json"]),
    ("digital-gamification", ["scripts/unlock_plan.py", "tools/four-week-unlocks.json"]),
    ("digital-gamification", ["scripts/leaderboard_sim.py"]),
    ("game-engineering", ["scripts/audit_design.py", "tools/design_reading_quest.json"]),
    ("game-engineering", ["scripts/reward_ladder.py", "tools/rewards_balanced.json"]),
    ("game-engineering", ["scripts/flow_curve.py", "tools/curve_healthy.json"]),
]


def add_error(errors: list[str], message: str) -> None:
    errors.append(message)


def check_flat_directory(name: str, errors: list[str]) -> list[Path]:
    directory = ROOT / name
    if not directory.is_dir():
        add_error(errors, f"Missing directory: {name}/")
        return []
    nested = [path.relative_to(ROOT).as_posix() for path in directory.rglob("*") if path.is_dir()]
    if nested:
        add_error(errors, f"Nested directories are not allowed under {name}/: {', '.join(nested)}")
    return sorted(path for path in directory.iterdir() if path.is_file())


def check_markdown_links(errors: list[str]) -> int:
    markdown = [ROOT / "README.md", ROOT / "SKILL.md"]
    markdown.extend(sorted((ROOT / "agents").glob("*.md")))
    markdown.extend(sorted((ROOT / "references").glob("*.md")))
    link_pattern = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    checked = 0

    for source in markdown:
        text = source.read_text(encoding="utf-8")
        for raw_target in link_pattern.findall(text):
            target = raw_target.strip().split(maxsplit=1)[0].strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or target.startswith("//") or not parsed.path:
                continue
            destination = (source.parent / unquote(parsed.path)).resolve()
            checked += 1
            if not destination.exists():
                add_error(errors, f"Broken Markdown link in {source.relative_to(ROOT).as_posix()}: {target}")
    return checked


def main() -> int:
    errors: list[str] = []
    expected_root = {"README.md", "SKILL.md", "agents", "references", "scripts", "tools", ".git"}
    actual_root = {entry.name for entry in ROOT.iterdir()}
    unexpected_root = actual_root - expected_root
    missing_root = {"README.md", "SKILL.md", "agents", "references", "scripts", "tools"} - actual_root
    if unexpected_root:
        add_error(errors, f"Unexpected root entries: {', '.join(sorted(unexpected_root))}")
    if missing_root:
        add_error(errors, f"Missing root entries: {', '.join(sorted(missing_root))}")

    agent_files = check_flat_directory("agents", errors)
    reference_files = check_flat_directory("references", errors)
    script_files = check_flat_directory("scripts", errors)
    tool_files = check_flat_directory("tools", errors)

    actual_agents = sorted(path.name for path in agent_files)
    if actual_agents != AGENTS:
        add_error(errors, f"Agent files differ from expected set: {actual_agents}")
    for agent in agent_files:
        if agent.suffix.lower() != ".md":
            add_error(errors, f"Agent directory must contain Markdown only: {agent.name}")
        elif not agent.read_text(encoding="utf-8").startswith("---\n"):
            add_error(errors, f"Agent is missing YAML frontmatter: {agent.name}")

    markdown_references = [path for path in reference_files if path.suffix.lower() == ".md"]
    if len(markdown_references) != EXPECTED_REFERENCES:
        add_error(errors, f"Expected {EXPECTED_REFERENCES} reference guides, found {len(markdown_references)}")


    tool_scripts = [
        path for path in script_files
        if path.name != "validate_skillset.py" and not path.name.startswith("test_")
    ]
    if len(tool_scripts) != EXPECTED_TOOL_SCRIPTS:
        add_error(errors, f"Expected {EXPECTED_TOOL_SCRIPTS} design scripts, found {len(tool_scripts)}")
    tests = [path for path in script_files if path.name.startswith("test_") and path.name.endswith(".py")]
    if len(tests) != EXPECTED_TESTS:
        add_error(errors, f"Expected {EXPECTED_TESTS} regression test modules, found {len(tests)}")
    if not (ROOT / "scripts" / "validate_skillset.py").is_file():
        add_error(errors, "Validator is missing from scripts/validate_skillset.py")

    if len(tool_files) != EXPECTED_EXAMPLES:
        add_error(errors, f"Expected {EXPECTED_EXAMPLES} input examples, found {len(tool_files)}")
    for example in tool_files:
        if example.suffix.lower() == ".json":
            try:
                json.loads(example.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                add_error(errors, f"Invalid JSON in {example.relative_to(ROOT).as_posix()}: {exc}")

    checked_links = check_markdown_links(errors)

    passed_scripts = 0
    for domain, command in SMOKE_COMMANDS:
        process = subprocess.run(
            [sys.executable, *command],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if process.returncode:
            add_error(errors, f"Smoke test failed ({domain}): {' '.join(command)}\n{process.stderr.strip()}")
        else:
            passed_scripts += 1

    if errors:
        print("VALIDATION FAILED:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(
        f"OK: {len(agent_files)} agents, {len(markdown_references)} references, "
        f"{len(tool_scripts)} design scripts, {len(tool_files)} examples, "
        f"{checked_links} Markdown links, and {passed_scripts}/{len(SMOKE_COMMANDS)} smoke tests passed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
