# Game mechanics: points, badges, avatars, levels, leaderboards, profiles

Choose each mechanic for the behavior it should support. For motivation and flow, see the `game-engineering` skill.

## Quick chooser

| Mechanic | Best for | Main risk | Rule of thumb |
|---|---|---|---|
| Points | Making any measurable behavior visible | One number for everything | Several named currencies, one per behavior |
| Badges | Marking a finished milestone, identity, status | Badge for every click | Few, meaningful, visible, tied to a rank or title |
| Avatars | Younger students, role-play, ownership | Cosmetics replace learning | Let learning unlock cosmetics, not the reverse |
| Levels | Showing progress, pacing difficulty | Linear grind, no early win | First levels fast, later ones slower |
| Leaderboards | Competitors in a safe, even field | Demotivates the bottom | Personalise; make optional; use teams |
| Profile page | Reflection, portfolio, goals | Becoming a comparison wall | Individual only, never compared |

## Points

- Award points for a defined action students can recognize.
- Give each learning goal its own currency. Example: homework points for the first ten to submit, social points for helping a classmate finish. The top homework scorer chooses the next assignment topic; the top social scorer is announced and applauded. Never track every behavior with one score.
- Currencies make it possible to reward collaboration without letting speed or raw accuracy dominate.
- Keep totals modest and legible. If students cannot do the arithmetic in their heads, the number stops feeling like theirs.

## Badges

- A badge is a visual symbol of a completed task or achievement.
- Design checklist:
  - Each badge names a behavior the teacher actually wants (persistence, helping, a revised draft), not only top scores.
  - Badges are displayed where others can see them: wall chart, profile card, class screen.
  - Some badges are hidden until earned, for explorers.
  - Badges combine into ranks or titles so they matter beyond the sticker.
  - Never give a badge for something students already love doing; see the `game-engineering` skill on over-justification.
- Low-tech version: stamps on a passport card, colored cord, sticker chart on the wall.

## Avatars

- Let players earn changes to an avatar that represents them in the game.
- ClassDojo-style avatars can grow, dance or wear gear after a task is done.
- Use avatars to carry identity: the student chooses name, look, role (for example a recycling superhero crew).
- Keep avatar rewards cosmetic or role-based. If a cosmetic item can be bought with unrelated points, students optimize the shop instead of the learning.
- Low-tech version: a character card the student draws; items are stickers.

## Levels (three different systems)

Use one label for each kind of level.

| System | Meaning | Classroom use |
|---|---|---|
| Game level | Stages of the whole game, such as a 50-level ladder | The semester arc: levels 1 to N map to ranks, and optionally to grades |
| Playing level | Difficulty setting (easy / medium / impossible) | Let students choose challenge tiers; tiered task cards |
| Player level | Phases the player passes through (onboarding, scaffolding, endgame) | Matches the three-phase journey in the `game-engineering` skill |

- Give players a quick first milestone and increase the spacing between later levels.
- Martial arts belts are the everyday analogy: a visible color for a demonstrated level, replaced when the next level is reached.
- Try `python scripts/xp_curve.py tools/four-week-xp.json` from the toolkit root. Substitute your quest counts and check whether students can reach the top level.
- Let every level-up come with something concrete: a new power, a new quest line, a title change.

## Leaderboards

- Check whether the same players stay at the bottom and lose a realistic chance to advance.
- Failure picture: a student invests heavily, sees a rank below what they expected, loses motivation and quits even though progress was possible.
- Better design: personal rankings that tell the player how to move up. Prefer "you rose two places since last week, two points behind the next player" over "you are third from last".
- Options in order of safety:
  1. No public board; private progress bars (profile page).
  2. Team boards with mixed-ability teams.
  3. Relative board: show only the five places around each student.
  4. Class-wide total goal.
  5. Full public board, opt-in only, for competitor-type students.
- Run `python scripts/leaderboard_sim.py` to show how many students a cumulative board would strand under given spread.

## Profile page

- Every student should have a profile or portfolio page showing their growth, goals and achievements. It must never contain comparisons: only individual development and motivational gains.
- Can be physical (wall display, folder, passport) or digital.
- Suggested contents: current rank/level, badges, goals for this week, one reflection line, a "next unlock" preview.
- Keep personal progress private unless the student chooses to share it.
