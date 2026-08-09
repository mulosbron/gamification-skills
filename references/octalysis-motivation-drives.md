# Octalysis, MDA and the emotions behind mechanics

Choose mechanics by the feeling you want to create, then check that the eight core drives are balanced.

## Choose the outcome before the rule

Choose the feeling or motivation first, then select a mechanic that supports it.

MDA separates what the designer builds from what the player feels:

| Mechanic (rules the designer sets) | Dynamic (what happens in play) | Aesthetic (what the player feels) |
|---|---|---|
| Tick a name on the attendance list | Students try to be ticked first | Winning, tension |
| Vote for the "most helpful hero" | Students notice who helps | Cooperation, sharing |
| One-minute countdown for ten sticky notes | Fast, noisy brainstorm | Excitement, hurry |

Design backwards: write the aesthetic you want, find the dynamic that produces it, then choose the smallest mechanic that sets that dynamic going.

## The eight core drives

| # | Drive | Classroom example | Hat |
|---|---|---|---|
| 1 | Epic meaning and calling | "Protectors of the Galaxy" class story; donating to a shelter | White |
| 2 | Development and accomplishment | Level ladder, badges, personal best | White |
| 3 | Empowerment of creativity and feedback | Students invent a rule or a quest; try combinations and get quick feedback | White |
| 4 | Ownership and possession | Team avatar, collection, a corner of the wall | Middle |
| 5 | Social influence and relatedness | Guilds, mentoring, group challenge | Middle |
| 6 | Scarcity and impatience | Countdown, limited slots, a quest that opens Friday | Black |
| 7 | Unpredictability and curiosity | Sealed envelope task, random draw, hidden clue | Black |
| 8 | Loss and avoidance | A title you keep only by acting; streak that can break | Black |

Use the drive labels to identify motivational trade-offs, especially where scarcity or loss can add pressure.

## Balance rule

- White-hat drives make people feel good about the work. Black-hat drives make them feel an urge to act. Use both; weight toward white for any long-running system.
- A timed quiz combines progress feedback with time pressure. Test whether that pressure helps the group.
- Another example: a rewarded status plus a duty to keep it. The class "book president" picks the week's book and reads first, and holds the post only while doing the tasks. That is loss avoidance (8) wrapped around accomplishment (2).
- Do not run on black-hat drives alone. Constant countdowns and loss threats raise anxiety and push players out of the flow channel.

## McGonigal's four traits

Voluntary participation (autonomy), instant feedback, progression loops, and a worthy outcome. Check which rule supports each condition.

## Fun types

| Fun type | What players enjoy | Classroom example |
|---|---|---|
| Easy fun | Casual exploration, short loops, no prep | Bubble pop review, bingo draw |
| Hard fun | Mastery of a demanding challenge | Escape-room code, tower build |
| People fun | Succeeding and bonding together | Team relay, thumb wrestling team draft |
| Serious fun | Fun that changes behavior or teaches | Quiz show, presentation contest |

Combine two kinds of fun. For example, add a small chance event to a skill challenge if it gives trailing teams a chance to recover.

## Using the audit

`scripts/audit_design.py` counts drives per mechanic and warns when white and black hats are out of balance, when no drive from 1, 3 or 5 is used, or when fewer than five drives appear.
