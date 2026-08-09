# Design steps: objective to playtested prototype

Use these steps to turn a learning goal into a paper prototype and test one rule at a time.

## The sequence

| Step | Question to answer | Output |
|---|---|---|
| 1. Topic and outcome | What gap or behaviour is this game for? Is the target cognitive, affective, psychomotor, or a mix? | One sentence: "After playing, students can ..." |
| 2. Win and lose conditions | What counts as winning, and what does a loss cost? | Win-state (table below), plus an end trigger |
| 3. Component design | What does each piece look like so it is read in a glance? | One visual concept for all cards/tiles/board |
| 4. Opening | How many cards/tokens does each player start with, and how does that set the game length? | Setup counts |
| 5. Mechanisms and interaction | What can a player do on a turn that involves other people? | 2-3 turn options |
| 6. Power or special pieces | Which few rare pieces break the rules in a themed way? | 2-6 named specials |
| 7. Playtest | Does it finish, fit the lesson and make students want a rematch? | Revised rules |
| 8. Name and polish | Only after the above holds. | Title, final art |

## Worked example: world cities as set collection

- Outcome: students match cities with their continents.
- Win: collect a set of cities from one continent; the set's score equals its number of cards. If a player declares a set before completing it, another player can claim the points by completing that continent. Avoid eliminating players for having no cards.
- Cards: one city per card, grouped by continent. Use the global sample deck in `tools/example_deck.csv`; a shared map can make set goals visible and invite bluffing.
- Opening: deal equal hands. With a 20-card example deck and up to six players, choose a hand size that leaves a draw pile.
- Turn options: (1) blind swap with any player, cards hidden until both put them down; (2) challenge a player with a question based on a card they hold, up to three challenges per turn, with the loser handing over a card; (3) draw or exchange one card with the deck.
- Specials can include an explorer who draws a card, a navigator who chooses the next category, a shield against challenges, or a wildcard that counts as any city. Theme specials to the learning goal.

Design notes worth reusing: a blind swap can create alliances because neither player knows what the other needs; a challenge makes learning part of the risk. Elimination is a weak point, so give every player a role throughout the game.

## Win-state menu

| Win-state | Meaning | Learning fit |
|---|---|---|
| Elimination | Last player standing | Weak for classrooms; add a role for the eliminated |
| Highest score | Most points at the end | Rewards accuracy; pair with a time limit |
| Majority / area control | Hold the most area | Maps, regions, territories |
| Streak / pattern | Complete a line or series | Sequences, word patterns |
| Empty hand | Get rid of all cards first | Classification, matching |
| First to X | First to finish a hand or reach a score | Races, mastery checks |

## Three-round prototype exercise (build it in 15 minutes)

Use it to teach students or colleagues what a playtest is.

1. Draw a 5x5 grid on A4. Cut 3 tokens each in two colours. Players start on their own first row, move one square per turn.
2. Round 1: no capturing; first to reach the far side wins.
3. Round 2: landing on an opponent captures it; first across still wins.
4. Round 3: capturing is allowed; win by removing every opposing token.
5. After each round note: minutes taken, was it fun, did flow appear, would you replay. Compare rounds. Keep what worked, drop what did not.

## Playtest checklist

Run with 4-6 students of the target age, play at least twice, observe without helping.

| Question | How to check | Red flag |
|---|---|---|
| Does it end, and in time? | Time three full games; run `scripts/simulate_path.py` first to predict | Any game that does not end; a 40-minute lesson cannot absorb overrun. Tune it with the starting deal, board length or point target |
| Chance vs experience vs learning | Do experienced players beat novices more often in later games? | Luck stays dominant: students stop caring about knowing |
| Fun and replay | Do students ask for another game, invent house rules? | Silence, side conversations |
| Enough specials | Do power pieces create trades, alliances or rivalry? | Nobody uses them, or one wins the game |
| Content breadth | How many plays before every item has been seen? | Same 10 questions each game |
| Early exits | Who finishes first and what do they do? | Eliminated students idle |

After each change replay and ask: did the edit produce the intended effect? If a game fails badly, discard it; professional designers do too. Once the prototype feels right, print a cleaner version and keep testing with it.
