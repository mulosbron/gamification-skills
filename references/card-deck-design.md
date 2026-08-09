# Deck design

Choose the deck size and card types first. Print one sample sheet and check what players can read at a glance.

## Deck composition

1. List the learning objectives first. Tag every content card with exactly one objective (`deck_check.py` reads the tag).
2. Give each objective enough cards to appear in a typical hand. A rule of thumb: at least two cards per objective, and no objective with three times the cards of another unless the game is meant to weight it.
3. Add utility cards (power, chance, wild) after the content cards, not before.
4. Fix the deal: choose hand size so that players x hand leaves a draw pile of at least about five cards, then check it.
5. Aim for a game that fits in a 40-minute lesson including explaining the rules; the opening deal is the easiest dial for length.

Run `python scripts/deck_check.py deck.csv --players 4 --hand 7 --objectives a,b,c`. It reports composition, coverage, over-long card text, duplicates and opening-hand odds.

## Card anatomy

Each card has two layers: an information layer (the content to learn) and a mechanic layer (what the card does in play). Keep them visually separate.

| Zone | Content | Rule |
|---|---|---|
| Type band | Colour plus symbol | Colour for category, plus a symbol so black-and-white copies still work |
| Title | One word or short phrase | Readable at arm's length |
| Content | Clue, question, term, or picture | Under about 20 words; fewer for young readers |
| Mechanic | Effect or point value | Icon first, words second |
| Answer / objective tag | Small, on the front edge or back | Never hides the answer from the questioner |

## One visual concept

Use a single consistent concept across the deck: same layout, border and type band on every card. It helps players recognise cards faster and keeps the game moving. If cards can double as puzzle pieces that form a picture when a set is complete, opponents can guess which set you are collecting, which adds a bluffing layer.

## Readability checklist

- Card type recognisable in one second.
- Text legible at 11 pt or larger when printed.
- No colour-only coding (colourblind players, grayscale printers).
- Answers not printed where the player holding the card can read them if they should not.
- Same icon always means the same effect.

## Print and cut

- Poker size 63 x 88 mm gives 9 cards per A4 page. `scripts/print_cards.py` produces front and back pages; print duplex flipping on the long edge. Back pages are mirrored so they line up.
- Print on plain paper and slip cards into card sleeves with a standard playing card behind them if you want opaque backs; or print backs on a different colour of paper.
- A4 paper cut with scissors is enough for a first prototype.
- Number cards on the back edge for restocking after the lesson.
- Budget: one deck per team of 4 to 5, so a class of 24 needs about 5 copies. Laminate only after playtesting.
