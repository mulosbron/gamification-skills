# Mechanics catalogue

Choose a move that asks students to use the target skill. Time it and check who gets left out.

## How to choose

Start from the verb the objective demands (recall, classify, explain, compare, calculate), then choose the mechanic whose core action is that verb. A trade exercises classification only if players must decide what the other person needs; a duel exercises recall only if the question comes from the card.

| Mechanic | Core action | Suits learning that is... | Watch out for |
|---|---|---|---|
| Set collection | Gather all cards of one group | Categorised: regions, families, parts of a whole | One strong collector snowballs; tell players which sets are scarce |
| Blind trade | Swap cards face-down with a chosen player | Social, hidden-information play; builds alliances | Players with nothing to offer sit out; allow refusal |
| Challenge duel | Ask the holder a question from the card; right answer keeps it, wrong answer loses a card | Recall and recognition under mild risk | Try a cap of three questions per turn to keep play moving |
| Swap with the pile | Replace a held card with one from the draw pile | Gives a low-stakes turn and a chance element | Slow if every turn is a swap; use as the fallback action |
| Power card | One-shot effect (draw from all, peek, steal a type, block, force a reveal) | Any, as spice | A card that wins alone breaks the game |
| Wildcard | Counts as any card | Reducing frustration | Overuse removes the need to know the content |
| Direction change / extra move | Reverse order, extra turn | Pacing only | Adds noise without learning |
| Avoidance goal | Do not end up with a certain card | Risk and elimination of wrong answers | Can feel punishing; pair with a way back in |

A turn menu of three actions (trade, challenge, swap) is a good default: players always have something legal to do, and each option exercises a different skill.

## Win conditions

Common card-game endings: highest total, complete a set or collect all, empty the hand, reach a target value, avoid a card type. Pick the one that rewards the objective:

- Complete a set: rewards knowing category membership.
- Highest total: rewards breadth; weak players trail early, so add catch-up.
- Empty the hand: rewards fluency; fast and short, suits young players.
- Avoid a card: rewards discrimination; good for review of common mistakes.

Weight sets by size when sets differ in length. Give more points for larger sets and award them to the player who completes the set.

## Chance and the initial deal

Chance enters twice: in the deal and in what players draw. The shuffle and deal are the moments players care about most, so do them visibly and fairly.

- Use the deal size to tune game length: more cards in hand means fewer turns before sets complete. Compare hand size with the smallest set to see whether a player can finish a set on the opening deal.
- Check that the deal fits: players x hand size must be less than the deck, and leave a draw pile. Run `python scripts/deck_check.py deck.csv --players N --hand H`.
- To see how lucky an opening hand is, compute the hypergeometric chance of holding at least one card of a type: `1 - C(D-K, H) / C(D, H)` for a deck of D with K target cards and hand H. Example: a 20-card deck with 4 power cards and a 5-card hand gives about 72 percent. `python scripts/deal_sim.py deck.csv --target type=power` computes it and checks it by simulation.
- Reduce the weight of luck as learning grows: let players choose which cards to keep, or give a swap action, so knowledge matters more as the game goes on. Playtest check: does the luck effect shrink as players gain experience?

## Special and power cards

Keep 2 to 6 per deck, themed to the unit. Give each figure an effect tied to what students are learning: the traveller makes everyone hand over a card, the world explorer peeks at a hand, an admiral takes a coastal city, an architect forces players holding certain cities to raise a hand, a general blocks challenges, an aviation pioneer names any city and its holder must surrender it. The pattern to copy is "a figure from the unit whose famous trait explains the effect", which reinforces content as well as adding variety.

Rules of thumb:
- A used power card still counts as used even if the target has nothing to lose; this prevents fishing.
- A defensive card (block) and an offensive card (steal) should be present together.
- Never give a power card that can finish the game alone.
