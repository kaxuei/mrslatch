---
name: old-mrs-latch
description: Makes, repairs and checks videos for Old Mrs Latch (@oldmrslatch), the faceless short-story account where a real-looking object sits on a painted table and its shadow on the wall tells the truth. Covers the whole job - questions, ideas, script with sources, her voice, 3D tables, shadow people, sound, filming, checks and post text - with tools that already work. Use it whenever someone mentions Old Mrs Latch, Mrs Latch, the shadow videos, "the next episode", "today's video", a new monster or true-secret story for the account, a repair of an episode, a story file such as ep7.py, "film it", "show me the look", or a caption or pinned comment for one of these videos, even if they never name the skill.
---

# Old Mrs Latch

An old woman tells you one secret across a small table. A real-looking object stands on the table. **The object is the lie. Its shadow is the truth. People are only ever shadows.** Every video is about 66 seconds, 1080 x 1920, for TikTok, Reels and Shorts.

The work happens in the `mrslatch` repository, in the folder `old-mrs-latch/`, because the drawing programs, her recordings and the finished episodes live there. If you are not in it, open that repository first. Ideas and scripts can be written without it. Nothing can be drawn without it.

If the repository has its own copy of this skill in `.claude/skills/old-mrs-latch/`, follow that copy. It is the one that gets updated.

## Read first

1. `CLAUDE.md` in the project: the standing rules. **They win over this skill.**
2. `HANDOFF.md`: which video is next, the round-one questions, and which other skills to load at each step.
3. Memory for this project, if there is any. The approved look is recorded there too.
4. `reference/1_good_episode1.jpg` and `reference/4_good_episode6.jpg`: the first is how strong a figure must be, the second is the finish to match.

Then run `python3 <skill>/scripts/setup.py`. A cloud computer starts empty, and this builds the programs, installs the fonts and paints the printed things. Skip it for idea and script work.

Tell the person in one or two sentences what you plan before you start. Use short, plain sentences and pictures, because they often read on a phone.

## The four stops

The person decides at each stop. Wait for the answer. A yes covers that stop only, because each one unlocks something costly: the next one spends money or hours. If they say "you pick", take your own recommendation and go on.

| Stop | Show | They decide |
| --- | --- | --- |
| 1. Questions | The four questions in `HANDOFF.md`, asked together with the question tool | Time, kind of story, what to improve |
| 2. Ideas | 4 ideas that differ in kind, each with a small 3D picture | The story |
| 3. Script | Every line, what we see on it, sources, voice cost | The words and the spending |
| 4. Look | One finished full-size picture per scene, plus the first 5 seconds moving with sound | Whether to film the rest |

After stop 4, finish without more questions unless something would change the story, the cost or the posting time. A **repair** keeps the story, the words and the voice, costs nothing, and starts at stop 4.

Formats for the ideas, the script and the post text, and the rules for facts, are in `references/story.md`. Read it for stops 1 to 3 and for the caption.

## Making one, step by step

`S` stands for this skill's `scripts` folder. Run these from the project folder. Each one except `setup.py` prints its help when you run it without arguments.

1. **Voice**, after a yes to the words and the cost: `references/voice-and-sound.md`. Then `python3 S/words.py v10a v10b` prints when each word is said.
2. **Start the files:** `python3 S/new_episode.py 10 "The clock" blue` (red for a true secret, blue for a monster). You get a story file, a sound file and post text that already run, with borrowed lines and people. Replace every line marked CHANGE.
3. **Tables:** `python3 S/tables.py list` shows every table there is. Draw a new one for each new story. `references/scenes.md` says how. `python3 S/tables.py sheet.png fstump "0,0,1"` draws one alone in seconds.
4. **Shadows:** `references/scenes.md`. Look often: `python3 S/look.py ep10 1.2,5.4,9.0`.
5. **Mistakes:** `python3 S/dry.py ep10` runs every moment without drawing the room. Do this before anything slow.
6. **Sound:** `python3 ep10mix.py`. Her voice must stay 15 dB above the rest.
7. **Small film first:** `W=432 python3 S/full.py ep10 "draft"`. Watch the movement with `python3 S/frames.py "out/draft.mp4" sheet.png 3.0-4.0`. Fix the staging here, where it is cheap.
8. **Stop 4:** `python3 S/stop4.py ep10 "The clock" 1.2,9.4,17.0`, one moment per scene. Open every picture at full size before you send it.
9. **After the yes:** `python3 S/full.py ep10 "Episode 10 - The clock"` films, adds the sound, exports and runs the checks. It takes 20 to 30 minutes and picks up where it stopped.
10. **Deliver** what is listed under "Done means", update the table in `HANDOFF.md`, and save the work in the repository, because a cloud computer is wiped after the session.
11. **Leave the skill better:** if you solved something new, add one line to `references/fixes.md`. If the person corrected you, put the rule where the next session will meet it.

Run one film at a time. Each one already uses every core, and two together run out of memory.

## What makes a video good

These come from what the person praised, and from what went wrong in episodes 2 to 5.

- **Every shadow has a shape of its own** and starts at the foot of its object. People standing on a shared dark bar were the biggest drop in quality.
- **Big figures, each drawn for this story.** The tallest shadow is usually about half the frame. Cover the words and ask who each person is. If you can't tell from the outline, redraw it.
- **At least 3 lamp swings, and each one reveals something new.** The first comes by about 3 seconds.
- **Every movement changes what we know.** Heads that only bob are filler.
- **Something new every 2 to 3 seconds,** then one quiet moment before the last line.
- **A full table:** wear, lettering, and small things that belong to the story. At least one real object changes.
- **Real 3D pictures from the first day,** even tiny ones. A flat sketch was sent back at once.
- **If time runs short, cut a scene or a line.** Never cut samples, frame size or drawing time. That is how the quality slipped before.

## Money, safety and posting

- Say the voice cost and get a yes before the first paid call. Keep to the limits in `CLAUDE.md`. A yes covers only the words that were shown: if a line changes, show the new line first.
- Never ask for a key or password in chat, and never save one.
- The person does every login and every post, and turns on the AI label.
- Ask before you delete anything you did not make. Leave old story files alone.
- True stories hold no invented facts. The words need sources you opened, and folklore says which parts are ours.
- Keep it fine for teenagers: no gore, no sexual content, nothing about suicide or self-harm.

## Done means

- `quality.py` passes every line and `chk.py` shows no black frames (`full.py` runs both).
- You looked at the 40-frame sheet, and at every scene at full size, zoomed in on hands, faces and hems.
- Her words and the words on screen match, are spelled right, and sit 250 to 1450 pixels from the top.
- Every fact has a source you opened.

Then give them the video (under 100 MB), the YouTube title, the caption, the pinned comment, the voice cost, and what you could not check. You can't hear it, so say so.

## When something looks wrong

`references/fixes.md` lists what has already gone wrong, how to recognize it, and the cure: ghosts of moving things, spikes on the table, striped walls, faces that vanish in front of dark shapes, old drawings that ignore a change. Look there before you investigate. Add to it when you solve something new.
