# Design process: from learning objective to station chain

Turn a topic, age group and time slot into a tested chain of stations.

## The sequence

1. **Collect constraints before designing.** Age or grade, group size, session length, space, materials budget, digital access. If any is missing, ask.
2. **Pick the length.** A 15-minute escape works as an opener; about an hour can carry several cognitive and behavioural goals. For a 30-minute session, set aside 8 minutes for the debrief. Leave room for hints and transitions.
3. **Set the learning objectives and content.** Single subject first; after a few runs, move to an interdisciplinary design. Write each objective as something a student must *do* with content to progress.
4. **Choose difficulty from the group, not from your own taste.** Older groups can take more indirect links between clues. Young or first-time groups need simple to medium difficulty.
5. **Choose the frame.** Teams might recover a lost object or decode a message. Pick the one your players like (see scenario-bank.md).
6. **Decide cooperation structure.** Decide whether teams race or work toward a shared finish. See [hints and timing](escape-room-hints-and-debrief.md).
7. **Draft the chain.** Write stations as a dependency list: what each needs, what it gives. Put the easiest first, ramp up, end on a visible climax.
8. **Attach to each station:** puzzle, content link, lock or reveal mechanism, solution, materials, hint ladder, minutes.
9. **Validate and card it.** Run `scripts/validate_chain.py`, then `scripts/station_cards.py` for facilitator cards.
10. **Playtest and time it.** Time your own run, then observe a trial team. Note where players ask for a hint or wait for another group.

## Mapping onto the six-step model

Use the six steps below to turn a learning objective into a playable chain.

| Model step (paraphrased) | Escape-game decision |
|---|---|
| Define the goal / learning objective | Objectives and content per station |
| Know the context and constraints | Time, space, materials, tech access |
| Know the players | Theme, difficulty, team composition, player-type roles |
| Design the mechanics and story | Station chain, locks, hint system, narrative |
| Build and test | Prototype, solo timing, pilot with a team |
| Measure and iterate | Debrief, station solve times, revise weakest station |

## Station chain checklist

- [ ] Opening station is solvable by every student within a few minutes.
- [ ] Every later station needs the output of an earlier one (item, code, location, word).
- [ ] No station can be solved by one strong student while others watch: give roles or split the information.
- [ ] Each puzzle needs target content; test by asking "could someone who skipped the lesson solve this?"
- [ ] Instructions are unambiguous; a station that drags makes teams give up.
- [ ] At least one physical "locked secret" appears (box, case, pencil case with a padlock).
- [ ] Climax is the hardest station and has a visible payoff.
- [ ] Each station has a hint ladder, in story voice.

## Worked skeleton (30 minutes, ages 10-11, fractions)

| # | Station | Mechanic | Min | Content link |
|---|---|---|---|---|
| 1 | Torn map | Jigsaw reveals a clue sentence | 3 | Reading instructions |
| 2 | Compass chest | Compare fractions, largest gives digit | 5 | Fraction comparison |
| 3 | Cipher wall | Caesar shift = a fraction answer | 6 | Equivalent fractions |
| 4 | Vault | 3-digit lock from previous digits | 4 | Operations with fractions |
| - | Buffer | Movement, reset and extra hints | 4 | |
| - | Debrief | Explain one solution or solve a new fraction problem | 8 | Consolidation |
