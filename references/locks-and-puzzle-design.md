# Locks, puzzles and ciphers

Choose a lock that fits the answer students need to produce.

## Lock types

| Lock | Opens with | Use for | Notes |
|---|---|---|---|
| 3-4 digit combination | number | numeric answers, dates, results | Four digits is much harder to guess by brute force than three; for kids prefer 3 |
| Letter (ABC) lock | word | spelling, vocabulary, a keyword | Word length equals wheel count |
| Direction lock | sequence of arrows | map reading, step order, algorithms | Good for coding-thinking tasks |
| Key lock | physical key | search tasks, hidden objects | The hunt is the puzzle |
| Multi-lock hasp | several locks at once | final challenge | One lock per sub-team means everyone contributes |
| Pencil-case or pouch with padlock | any of the above | cheap kit | Use a small box if available |

Include at least one locked secret per game, matched to task and time.

## Puzzle templates

| Template | How it works | Content link |
|---|---|---|
| Jigsaw message | Message written on the back of an empty puzzle; assembled picture reveals the next step. Cooperation speeds it up and forces careful reading | Reading, key passage |
| UV pen and blacklight | Invisible message; leave the pen and light next to the first hidden sheet so discovery is play | Any short text |
| Math-to-code | Solve problems; the result is the lock digit | Number work |
| Anagram / word search | Hidden word is the letter-lock answer | Vocabulary |
| Logic grid, sequence | Deduce who/what/where | Reasoning |
| Matching | Pair term to definition, image to word, dots to numeral | Recall, recognition |
| Sorting | Classify cards; ordering gives a code | Classification |
| Search and observe | A detail in a poster or text gives the clue | Close reading |

## Cipher ladder (by difficulty)

| Level | Cipher | Why |
|---|---|---|
| Beginner | Morse, Braille | Reference chart makes it a lookup, not a guess |
| Easy | A1Z26 (letter = position) | Needs only counting |
| Easy-medium | Caesar shift, Atbash | Chart or paper wheel |
| Medium | Keyword substitution | Needs the keyword from another station |
| Later | Pigpen and custom symbol sets | Introduce after the group has experience |

Rules of thumb:
- Always supply the key or the means to find it. Check that students can locate the key during the trial.
- Choose cipher difficulty by age and experience of the group, not by how clever it looks.
- For a custom writing system, provide its ordered characters with `cipher_kit.py --alphabet`, then test every puzzle answer with the group that will solve it.
- Generate answers with `scripts/cipher_kit.py` and check them by decoding in the reverse direction.

## Making a lock code from content

The code should be an answer students could only produce with the content. Examples:
- Sum or digits of solved results (math).
- Letter positions of a vocabulary answer (`cipher_kit.py lockcode --answer WORD --method positions`).
- Count of items found in a passage.
Avoid codes guessable from the format (1234, birth years).

## Quality checks

- Test without the story: if a student still finds the answer by guessing, tighten the lock.
- One answer, one lock: keep the solution unambiguous (spell variants, units).
- Non-digital Plan B for any digital lock (see hybrid-and-digital-escapes.md).
- Safety: no heavy, fragile or sharp props; hide objects safely.
