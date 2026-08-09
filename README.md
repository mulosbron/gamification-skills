# Gamification Toolkit

An English-language toolkit for designing, testing, and improving educational games and gamified learning experiences. It brings together five specialist agents, 35 focused reference guides, 14 standard-library Python tools, and reusable input examples.

Use [`SKILL.md`](SKILL.md) as the top-level router. It selects the relevant specialist in `agents/`, points to the references that matter, and describes how to validate a design with the bundled scripts.

## Toolkit layout

```text
gamification-toolkit/
  README.md
  SKILL.md
  agents/       # Five focused Markdown agent prompts
  references/   # Flat reference library
  scripts/      # Flat Python tools, validator, and tests
  tools/        # Flat JSON/CSV tool input examples
```

Every directory is flat. Run commands from the repository root. Paths in this guide and in `SKILL.md` are root-relative unless a Markdown link is explicitly relative to its file.

## Specialist agents

| Agent | Use it for | Main deliverables |
|---|---|---|
| [`board-game-design-agent`](agents/board-game-design-agent.md) | Physical board, box, tabletop, path, or classroom kit | Board layout, components, rules, example turn, end condition, playtest plan |
| [`card-game-design-agent`](agents/card-game-design-agent.md) | Educational decks, flash cards, team card activities, or adapting a known card format | Deck specification, turn rules, sample hand, difficulty variants, printable-card plan |
| [`digital-gamification-agent`](agents/digital-gamification-agent.md) | XP, levels, quests, badges, course arcs, platforms, or digital/hybrid progression | Behavior map, progression timeline, reward rules, privacy checks, paper fallback |
| [`escape-game-design-agent`](agents/escape-game-design-agent.md) | Classroom escape rooms, puzzle chains, stations, ciphers, or timed team challenges | Dependency chain, station cards, hint ladder, timing plan, debrief |
| [`game-engineering-agent`](agents/game-engineering-agent.md) | Motivation, difficulty, flow, feedback loops, player needs, or reward-system diagnosis | Evidence-based diagnosis, proposed rule changes, measures, and a retuning plan |

Use `game-engineering-agent` alongside a format specialist when motivation, difficulty, flow, or reward design is a central concern.

## Quick start

1. Give the toolkit `SKILL.md` to the orchestrating agent.
2. Provide the learning objective, learner age or level, group size, session length, available materials/devices, and any accessibility or safety constraints.
3. Let the router select one or more specialist agents.
4. Read only the referenced guides needed for the design.
5. Run the matching scripts, inspect their output, then validate with a classroom prototype or pilot. Simulations are design aids, not evidence that a game is fun or educationally effective.

## Bundled scripts

All tools use Python 3.10+ and the standard library. Run them with `python` or `python3`, depending on the environment.

### Board games

```bash
python scripts/board_layout.py --length 30 --question 0.4 --chance 0.15 --bonus 0.1 --penalty 0.05 --format svg --seed 3
python scripts/simulate_path.py tools/race_path.json --games 3000 --seed 7
```

### Card games

```bash
python scripts/deck_check.py tools/example_deck.csv --players 4 --hand 5
python scripts/deal_sim.py tools/example_deck.csv --players 4 --hand 5 --seed 3 --target type=power --trials 5000
python scripts/print_cards.py tools/example_deck.csv -o deck.html --name "Class Deck"
```

### Digital gamification

```bash
python scripts/xp_curve.py tools/four-week-xp.json
python scripts/unlock_plan.py tools/four-week-unlocks.json
python scripts/leaderboard_sim.py
```

### Escape games

```bash
python scripts/validate_chain.py tools/kindergarten-shapes-chain.json
python scripts/cipher_kit.py caesar "GAME" --shift 3
python scripts/station_cards.py tools/kindergarten-shapes-chain.json
```

### Motivation and game-system analysis

```bash
python scripts/audit_design.py tools/design_reading_quest.json
python scripts/reward_ladder.py tools/rewards_balanced.json
python scripts/flow_curve.py tools/curve_healthy.json
```

Use `--help` on any script to see supported inputs and output formats. Inputs in `tools/` are examples, not prescriptions; adapt them to the class and learning goal.

## Validation

The dependency-free validator checks the toolkit structure, Markdown links, example files, and 13 script smoke cases:

```bash
python scripts/validate_skillset.py
```

The regression suite requires `pytest`:

```bash
python -m pytest -p no:cacheprovider scripts -q
```

## Design principles

- Make the target learning skill part of the move, choice, or puzzle, not an unrelated quiz after play.
- Include a non-competitive way to participate and an offline or paper fallback for digital designs.
- Avoid public systems that shame or permanently rank learners; make catch-up and re-entry possible.
- Check physical safety, accessibility, student privacy, platform terms, and school policies before use.
- Treat script output as a model of supplied assumptions. Validate the real experience with learners.
