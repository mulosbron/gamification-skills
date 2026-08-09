# Six-step gamification design (D6) with a recycling worked example

Use this six-step process for a lesson, unit, or term. See the [digital-gamification agent](../agents/digital-gamification-agent.md) for the core workflow.

## The six steps

| # | Question | Output | Typical mistakes |
|---|---|---|---|
| 1 | What? (Define goals) | Topic and goals tied to curriculum | Goals like "have fun" |
| 2 | How? (Describe target behaviors) | Small behaviors that add up to the goal | Rewarding results not behaviors |
| 3 | For whom? (Describe players) | Player types, age, interests, devices | Designing for the teacher |
| 4 | How much? (Behavior loops) | Start/end, easy to hard, triggers, rewards | No trigger; rewards inflate |
| 5 | Fun | Mix of fun types | Only competition |
| 6 | Game structure and story | Dynamics and mechanics, story, staged reveal | All mechanics on day one |

1. **Goals.** Choose the topic and say what students should do differently by the end.
2. **Behaviors.** Break each goal into small actions you can observe.
3. **Players.** Use Bartle's four types (achievers, explorers, killers/competitors, socializers) plus age and interests. Watch how preferences change by task. Offer different roles before changing team assignments. Young children: colors and stories; older students: digital games and video references.
4. **Loops.** How does play start small and get harder; when does it start and end; what triggers it (clock, teacher, surprise envelope); what rewards appear.
5. **Fun.** Fun differs per person. Revisit the four fun types and decide what is fun here, from popping a balloon to sitting in the teacher's chair.
6. **Structure and story.** Add dynamics and mechanics, tell it as a story, and stage the reveal: badges, then teams, then reward market. Use `scripts/unlock_plan.py`.

## Worked example: "Recycling Will Be Magnificent"

Audience: primary and lower-secondary, a full school year.

| Step | Design |
|---|---|
| 1 What | Why recycling matters; collecting recyclables; spotting wrongly binned waste; organizing recycling bins |
| 2 How | Core target behavior: sorting waste into the right bin. Sub-behaviors: rinse, sort, carry to the station, correct a mistake |
| 3 For whom | Each bin is a superhero with a signature color: paper, metal, glass, plastic. Avatars and group names come from heroes. Younger children get color themes and heroes; older groups take cues from digital games and video |
| 4 Loop | Use a habit loop: cue, action, reward, repeated until it sticks. Weekly measurement of the recycled amount |
| 5 Fun | A weekly "superhero party" where the measured amount is revealed |
| 6 Story | Back-story: the planet is 4.54 billion years old; species vanish one by one; the class must find a fix. Mechanics: cooperation and mutual help, feedback, recycling badges, leaderboards, points, quests, statuses. Rewards fit the story: a "Plastic Titan" badge for the biggest plastic collectors, a presentation to other classes by the most helpful group, wearing a hero mask for a day |

For a short pilot, try one sorting task and observe which mistakes repeat.
- The reward for the top group is a service to others (presenting to other classes), which is status and purpose.
- The back-story ends on a question, so students author the solution.
- The reveal is gradual: bins and hero names first; badges and leaderboards later.

Concerns to handle: if a real-world measurement (kilos recycled) is the score, check fairness across classes of different sizes (use per-student or per-bin averages), and never make students touch unsafe waste. Superhero characters are trademarked: in your own design use original heroes or generic colors if the work will be published.

## Reusable template

```
Goal (what):
Behaviors (how):
Players (for whom): types / age / devices
Loop (how much): start, escalation, triggers, rewards, end
Fun: easy / hard / people / serious
Story + mechanics: premise, mechanics list, reveal order, fallback
Adjust: what we check after two weeks
```
