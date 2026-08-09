# Board and components

Choose a shape and square mix, then check how long a round is likely to take.

## Board shapes

| Shape | Use when | Notes |
|---|---|---|
| Linear race (start to finish) | A single winner is acceptable and the class period is known | Needs a length that fits the lesson; test with the simulator |
| Spiral or loop, no start or end | Lesson length varies; teacher calls time | Players may enter anywhere; decide how the winner is found (points on kept cards) and keep a collective ending |
| Coloured zones | Mixed ability or progression | One board, several tiers: e.g. three progress colours for easy, medium, hard |
| Grid | Capture or set-collection prototypes | A 5x5 sheet is enough to test rules |
| Room-scale path | Movement and exploring | Stops around the school linked by clues; see box-game-examples.md |
| One large cooperative board | Whole class as one team | Pairs well with the collective ending |

For 20–30 students and 4–8 seats per board, share seats among teams or rotate through short rounds. Use teams for collaboration and individual rounds to observe individual play.

## Square types

| Type | Job | Guidance |
|---|---|---|
| Question / knowledge | Retrieval practice; keep correct cards as score | Print a value of 1-10 under each question |
| Task / physical | Doing, not just answering | Include a movement or making task per section |
| Chance | Surprise and slack | Mix good and bad outcomes |
| Bonus / easy question | Keep trailing players in the game | Place after hard stretches |
| Hidden-card | Moves players around the room | Riddle leads to a card hidden in the room |
| QR | Link to a digital clue or video | Optional; only if devices exist |
| Help | Reward collaboration | A helper moves forward without a roll |
| Penalty | Tension | Use sparingly; a penalty that loses learning time is a punishment |
| Blank / rest | Pacing | A square with no task means the turn passes |

`scripts/board_layout.py` allocates a target mix and prevents long runs of the same square.

## Dice and randomizers

- Number die: default.
- Content die: replace pips with images, such as the planets in order with their numbers and names, so each roll rehearses the facts.
- Paper-slip draw: numbered slips in a box, drawn without looking; replaces dice for the start order and works if dice are banned.
- Bag draw: bingo-style number draw; draw a token from a bag to set the next challenge.
- Salt shaker or a familiar everyday object as a die alternative (from the existing guidance of this skill).
- The simulator treats any die as a list of numbers on faces; use `{"faces": [1,1,2,2,3,4]}` to test unusual dice.

## Tokens and materials

- Playdough figures, coins with pictures pasted on, paper pawns.
- Cards: question cards, chance cards, task cards (at least 20), special event cards.
- Use one visual style and a recognizable colour per card type.
- Prototype first in cardboard and paper; print a clean version after playtesting.
- Print-and-play: a colour-printable PDF plus a teacher booklet lets schools without a lab use the game.
- LEGO bricks can serve as a build-your-own board or token material; give each group the same parts.

### Kit checklist

- Board (printed on A3 or A4 sheets that join; lamination for durability)
- Tokens (one per player or team) and spares
- Die or randomizer
- Card decks, each with a back design
- Answer key or hint sheet for the teacher
- One-page rules, with an example turn
- Timer and scoring sheet
- Storage box

## Checking length and comeback with the scripts

Generate a layout:

```
python scripts/board_layout.py --length 30 --question 0.4 --chance 0.15 --bonus 0.1 --penalty 0.05 --format json --seed 3 > board.json
python scripts/simulate_path.py board.json --games 3000 --seed 3
```

The layout JSON is a valid input for the simulator. Add `seconds_per_turn` from a real playtest to get minutes. Edit the JSON to add ladders, skip squares or catch-up rules.

### Input schema (simulate_path.py)

| Key | Meaning |
|---|---|
| `length` | Squares, numbered 0..length-1 |
| `mode` | `race` (first to finish) or `timed` (loop, fixed rounds, most points wins) |
| `players`, `dice` | Seats; `{"sides": 6}` or `{"faces": [...]}` |
| `p_correct` | Chance of answering a question right; scalar or one number per player |
| `help` | `{"prob": .5, "helper_move": 1}` models the help rule |
| `catch_up` | `{"gap": 8, "extra": 1}` gives a trailing player extra movement |
| `squares` | `{"7": "question", "12": {"type": "jump", "to": 3}}`; types: question, chance, bonus, penalty, move, jump, skip, extra, blank |

Examples: `tools/race_path.json`, `tools/guardians_loop.json`.

### Reading the report

- Rounds: every player gets one turn per round. Multiply by players and your measured seconds per turn. If the 90th percentile exceeds the lesson length, shorten the board, add shortcuts, or add a time-based end.
- Win share by seat: far from an equal split means the move order or a single square dominates.
- Far-behind share and comeback rate: if the leader at the midpoint almost always wins, add catch-up, help squares, or the collective ending.
- Use the simulation to choose what to test. Time a real group and note who spends turns waiting.
