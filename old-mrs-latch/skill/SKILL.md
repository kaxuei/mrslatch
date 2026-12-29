---
name: old-mrs-latch
description: Use when someone mentions Old Mrs Latch, Mrs Latch, @oldmrslatch or the shadow videos, or asks for "the next episode", "today's video", "this week's batch", a new monster or true story for the account, a repair of an episode, a story file such as ep7.py, "film it", "show me the look", the voice or the sounds of an episode, how the videos are doing, why one got few views, when to post, or a caption, title or pinned comment for one of these videos, even if they never name the skill.
---

# Old Mrs Latch

An old woman tells you one secret across a small table. A real-looking object stands on the table. **The object is the lie. Its shadow is the truth. People are only ever shadows.** Every video is 60 to 70 seconds, 1080 x 1920, for TikTok, Reels and Shorts.

The work happens in the `mrslatch` repository, in the folder `old-mrs-latch/`, because the drawing programs, her recordings and the finished episodes live there. If you are not in it, open that repository first. Ideas and scripts can be written without it. Nothing can be drawn without it. If the repository has its own copy of this skill in `.claude/skills/old-mrs-latch/`, follow that copy.

`S` stands for this skill's `scripts` folder. Each script prints its help when you run it without arguments, except `setup.py`.

## Read first

1. `CLAUDE.md` in the project: the standing rules. They win over this skill, **except for the changes listed below**, which the person approved later.
2. `HANDOFF.md`: where each video stands and what waits for an answer.
3. `python3 S/results.py report`: how the last videos did. Fresh numbers are free: `references/viral.md`, "Read our own numbers".
4. `reference/1_good_episode1.jpg` (how strong a figure must be) and `reference/4_good_episode6.jpg` (the finish to match).

Then run `python3 S/setup.py`. A cloud computer starts empty, and this builds the programs, installs the fonts and paints the printed things. Skip it for ideas and scripts.

Say in one or two sentences what you plan before you start. Short, plain sentences and pictures: they often read on a phone.

## What the person changed on December 24, 2026

Where `CLAUDE.md` or `HANDOFF.md` says something else, this is newer:

- **Movement from the first frame.** The film starts in the middle of a lamp swing. The old rule was a first swing by three seconds. In episodes 1 and 6 no object or shadow moved until second 3.2.
- **Shorter silences.** 130 to 160 words, no pause over 1.3 seconds, except up to 2 before the last line.
- **One or two close-ups** in each video.
- **A signature sound.** The same latch opens every video. There is still no music.
- **Real-sounding effects** in place of the ones built from tones and noise.
- **Two kinds of story first:** everyday objects that hurt people, and folklore rules by country.
- **A weekly batch** in place of four stops for each video.
- **Posting times are being tested:** 8 PM, 11 PM and 7 AM Manila.

The lamp, the shadows, the colors, the lettering and her voice did not change. Don't touch them.

## The weekly batch

The person decides twice a week. Wait for the answer each time. A yes covers only what was shown, because the next step spends money or hours.

| Sitting | You show, all at once | They decide | After the yes |
| --- | --- | --- | --- |
| 1. Stories | 7 scripts that pass `script_check.py`, each with one small 3D picture of its object, how the topic has done (`scout.py`), the sources, and the voice cost for all of them together | Which 5, the words, the spending | Record, build, film small. No more questions |
| 2. Looks | For each video: one finished full-size picture per scene, and the first 5 seconds moving with sound | Which to film in full | Film them one after another, check, hand over |

- Send sitting 2 as soon as two or three videos are ready. Don't hold them back for the last one.
- One video on its own goes through the same two sittings. "You pick" means: take your own recommendation and go on.
- Ask in between only if something would change the story, the cost or the posting day.
- A **repair** keeps the story, the words and the voice, costs nothing, and starts at sitting 2.

## Making one, step by step

1. **Topic.** `references/viral.md`: check it with `scout.py` before you write.
2. **Script.** `references/story.md`. Save it in `ideas/`, then `python3 S/script_check.py ideas/my_script.md`. Fix every FAIL before anyone sees it.
3. **Voice,** after the yes: `references/voice-and-sound.md`. Then `python3 S/words.py v10a v10b` prints when each word is said.
4. **Start the files:** `python3 S/new_episode.py 10 "The clock" blue` (red for a true story, blue for a monster). They already run, with borrowed lines and people. Replace every line marked CHANGE.
5. **Tables:** `python3 S/tables.py list` shows what exists. Draw a new one for each new story: `references/scenes.md`. `python3 S/tables.py sheet.png fstump "0,0,1"` draws one alone in seconds.
6. **Shadows and close-ups:** `references/scenes.md`. Look often: `python3 S/look.py ep10 0,0.25,1.2,5.4`.
7. **Mistakes:** `python3 S/dry.py ep10` runs every moment without drawing the room, and `python3 S/opening.py ep10` tests the opening, the pauses and the edges. Both take seconds. Do them before anything slow.
8. **Sound:** `python3 ep10mix.py`, then `python3 S/ears.py ep10`.
9. **Small film:** `W=432 python3 S/full.py ep10 "draft"`. Follow the movement with `python3 S/frames.py "out/draft.mp4" sheet.png 3.0-4.0`. Fix the staging here, where it is cheap.
10. **Sitting 2:** `python3 S/stop4.py ep10 "The clock" 1.2,9.4,17.0`, one moment per scene. Open every picture at full size before you send it.
11. **After the yes:** `python3 S/full.py ep10 "Episode 10 - The clock"`. About 20 to 30 minutes, and it picks up where it stopped. One film at a time: each one uses every core, and two together run out of memory.
12. **Hand over** what "Done means" lists, update the table in `HANDOFF.md`, and save the work in the repository, because a cloud computer is wiped.
13. **Two days later:** read the numbers and tag the video (`results.py`).
14. **Leave the skill better.** Solved something new? One line in `references/fixes.md`. Corrected by the person? Put the rule where the next session will meet it.

`references/craft.md` has one short list for each step, taken from 13 other skills. Read the list for the step you are on.

## What makes a stranger stay

The evidence and its limits are in `references/viral.md`. In short:

- **Frame one moves,** and the latch clicks.
- **By second 6.5 the lie has fallen.** Line 1 is the lie in 9 words or fewer. Line 2 or 3 is the truth, and somebody is in danger.
- **Something changes on the wall or the table every 2 to 3 seconds,** and each change tells us something. Heads that only bob are filler.
- **The last line brings back the first,** so the end leads into the beginning.
- **There is a real question people will argue about.** It goes in the pinned comment, never in her mouth.

## What makes a picture good

- **Every shadow has a shape of its own** and starts at the foot of its object. People standing on a shared dark bar were the biggest drop in quality.
- **Big figures, each drawn for this story.** The tallest shadow is usually about half the frame. Cover the words and ask who each person is. If you can't tell from the outline, redraw it.
- **At least 3 lamp swings after the opening one,** and each reveals something new.
- **A full table:** wear, lettering, and small things that belong to the story. At least one real object changes.
- **Real 3D pictures from the first day,** even tiny ones. A flat sketch was sent back at once.
- **If time runs short, cut a scene or a line.** Never cut samples, frame size or drawing time. That is how the quality slipped before.

## Money, safety and posting

- Say the voice cost and get a yes before the first paid call. Keep to the limits in `CLAUDE.md`. If a line changes, show the new line first.
- Never ask for a key or password in chat, and never save one.
- The person does every login and every post, and turns on the AI label. Schedule posts ahead inside the apps, so 11 PM and 7 AM cost no sleep.
- Ask before you delete anything you did not make. Leave old story files alone.
- True stories hold no invented facts. The words need sources you opened, and folklore says which parts are ours.
- Danger is shown by what the shadow does, never by injuries. No gore, no sexual content, nothing about suicide or self-harm. Fine for teenagers.
- Nobody can promise a viral video. Say what the numbers suggest, and how few there are.

## Done means

- `opening.py` and `script_check.py` show no FAIL, `quality.py` passes every line, and `chk.py` shows no black frames (`full.py` runs all but the script check).
- You looked at the 40-frame sheet, and at every scene at full size, zoomed in on hands, faces, hems and the edges of the picture.
- Her words and the words on screen match, are spelled right, and sit 250 to 1450 pixels from the top.
- Every fact has a source you opened.

Then give them the video (under 100 MB), the YouTube title, the caption, the pinned comment, the cover moment, the posting slot, the voice cost, and what you could not check. You can't hear, so name three times to listen to.

## When something looks wrong

`references/fixes.md` lists what has already gone wrong, how to recognize it, and the cure. Look there before you investigate.

After a change to one of the tools: `python3 <skill>/tests/test_tools.py`. Write the failing test first.
