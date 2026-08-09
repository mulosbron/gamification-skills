# Semester arcs

Match the progression to the course length. A term can carry several milestones while a single lesson may need only one goal.

## Three scales

| Scale | Example | Design weight |
|---|---|---|
| One lesson | Stars have gone out: solve a class puzzle to save the nearest planet (1 lesson, 1 game) | One mechanic and one story beat |
| One week or unit | Save all eight galaxies with eight games in eight weeks; help students who are behind | Linked games, progress, team formation |
| Whole term | The class become Protectors of the Galaxy; prepare for new tests together and share experience | Story arc, progression, reward economy |

A lesson can use one loop. A unit adds milestones and teams. A semester needs a shared progression system.

## XP-based progression

Core moves:

1. **Start at zero and add.** Start at 0 XP and award it for completing the stated work.
2. **Map XP to grades.** Set a threshold for each grade and generate the curve with `python scripts/xp_curve.py`.
3. **Quests instead of homework, ranks instead of grades**.

### Mapping levels to grades safely

- Make the top threshold reachable by doing about the expected volume of work, not by grinding (use the XP budget check in `xp_curve.py`).
- Offer several routes to the same XP: individual quests, group quests, creative quests, helping quests. This covers all player types and several skills.
- Provide a catch-up path for late starters: bonus quests, pause tokens, or extra attempts. Failure should cost time, not status.
- Check your institution's grading rules and what you must disclose to students and parents. Gamified grading needs a clear written syllabus.
- Keep an equivalent paper route for students who opt out of the digital layer (voluntary participation).

## Quest-based progression

Use missions for assignments and give students a short rank ladder. Set the middle ranks within reach of most students.

## Term skeleton

| Phase | Weeks | Content |
|---|---|---|
| Onboarding | 1-2 | Story reveal, avatar, personal goals, first badges. Individual and easy |
| Scaffolding | 3-8 | Teams, quests, social points, the first boss, reward market |
| Endgame | 9-12 | Mentoring, student-created quests, final boss or showcase |

For motivation behind the three phases, see the [game-engineering agent](../agents/game-engineering-agent.md). Try `python scripts/unlock_plan.py tools/four-week-unlocks.json` from the toolkit root.

## Quest design

- A quest = story frame + learning task + success criteria + XP + optional route choice.
- Types: solo, pair, crew, class-wide, "side" quests for interests, "help" quests for peer tutoring.
- Offer mentoring or an extension quest to students who finish early. Let the rest advance on their own work.
- Retire quests that nobody picks and rebalance XP if the whole class finishes the top level early.

## Retune after two weeks

Review: who participates, which player types are idle, who is stuck, what the XP curve does, what students say. Adjust XP values, add side quests, fix confusing names, then announce the change through the story.
