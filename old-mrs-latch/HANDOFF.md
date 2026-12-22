# Handoff: make one Old Mrs Latch video today

You are taking over a faceless short-story account, @oldmrslatch, for TikTok, Reels and YouTube Shorts. Today is December 23, 2026. If you open this on another day, use that day.

**The job:** come up with one new story, get my yes at each stop below, and finish a video I can post today. It has to match episode 1 on every check under "Done means". Episodes 2 to 5 don't.

Talk to me in short, plain sentences and show me pictures. I often read on my phone.

Before you start, tell me in a sentence or two what you plan to do. While you work, give me a short update alongside your next tool call whenever you start a major new part of the work, change your plan, or launch something slow.

## First, before you ask me anything

1. Read `CLAUDE.md` (the rules) and `README.md` (how to run it).
2. Open the pictures in `reference/` and look at them. Number 4 is the finish to match. Watch frames from both small videos there too.
3. Load the `creator-profile` skill, so you don't ask what it already answers.
4. Check that g++, ffmpeg, the Python packages, the fonts and the treg connector work here. On Windows, this needs WSL. If something is missing, give me the exact steps to install it. Change nothing else yet.

Then ask round one and wait.

## Four stops

Don't pass a stop until I answer. A yes covers that stop only. If I ask for a change, show me the change and ask again. If I say "you pick", take your own recommendation and go on to the next stop. If I like none of the ideas, ask me what felt off and bring 4 new ones.

| Stop | You show me | I decide |
| --- | --- | --- |
| 1. Questions | Round one, below | Time, type, what to fix |
| 2. Ideas | 4 ideas, with the one you would pick | The story |
| 3. Script | Every line, what we see on each line, two sources, voice cost | The words and the spending |
| 4. Look | One finished full-size frame per scene, plus the first 5 seconds moving with sound | Whether to make the rest |

After stop 4, finish the video without more questions, unless something would change the story, the cost or the posting time.

### Round one

Ask these four together with your question tool. Mark the first answer as recommended, except in question 3, where I can pick any:

1. **When does it need to be ready?** 8 PM Manila time / Earlier / Take longer and make it better
2. **What kind of story?** Whichever idea is strongest / A true secret / A monster with a rule / Something new for the account
3. **What dropped the most in episodes 2 to 5?** Small, rough figures / Shadows that don't belong to the object / Movement that says nothing / Plain objects and empty tables
4. **What about episodes 2 to 5?** The butter is planned for December 24, 8 PM. Today's video first, then repair The butter / Post them as they are / Hold all four until they are repaired

If your setup check found a problem, tell me with these questions. Ask a second round only if an answer changes what you would make.

## Ideas

1. Run `antialgorithm` first. List its past moves, roll an idea seed, and write one line for each idea that starts "The default here is". The look is locked, so use it on the story, the object, the plot and the shots.
2. Use `creative-ideation` to make at least 12 ideas. Throw away the first 5.
3. Check each idea against what this account has already done:
   - Used: the Brontë sisters, the nisse and the butter, the chess machine, the Reynisdrangar trolls, the 1944 crossword.
   - Three of the five were about a hidden person nobody knew about. Don't make that the main idea again.
   - "Now you do" and "Now you know too" are used up as last lines.
   - Christmas and December 23 are the obvious way in. Use the date only if the story still works in July.
4. Run `council` once on your best 6. Show me 4 that differ in kind. One can be the safe one, if you label it.

For each idea, show:

- **First line**, 9 words or fewer
- **Object and shadow:** the lie on the table, and the truth on the wall
- **The turn:** what changes halfway that nobody expects
- **Last line**
- **Why a stranger stays** at 3, 20 and 45 seconds
- **Proof:** two links you opened, or "folklore", with the parts we would invent

When you show the ideas, also ask if episode 1 is posted yet and how it did. Real numbers beat your guess and mine.

Drop an idea if you can't draw its object and its shadow, or if the proof is thin. Van Gogh's ear happened on a December 23. Skip it: no self-harm stories.

## Fix the drop in quality

I compared the files. This is what changed:

| | Episode 1 | Episodes 2 to 5 |
| --- | --- | --- |
| Lamp swings that change the shadow | 4 | 1 each |
| Time with a flat dark strip across the wall | 26% | 71 to 100% |
| Height of the tallest shadow, typical | 46% of the frame | 26 to 34% |
| Light samples during a lamp swing | 25 | 9 in episodes 3 to 5 |

What it means:

- **The trick got lost.** In episode 1 a shadow starts at the foot of its object and fills the wall. Later I got small figures standing on a bar, with the object as a prop. In code that bar is `mass()` and the dark block at height `G`. Don't build scenes on it. Use the scenes in `sets.py` as the model.
- **More movement, less meaning.** Episodes 2 to 5 move more than episode 1. Most of it is heads bobbing and popping up. Every movement should change what we know.
- **Rough drawing.** Arms look like sticks, hands have no fingers, one schoolboy appears twice, and most men have the same wavy hair down to the collar.
- **Rushed finishing.** Samples and export were cut to save time. The defaults are back to full quality. Leave them there.

The finish I approved is in `CLAUDE.md`, under "The finish to keep". Use it for today's video, and for repairing episodes 2 to 5.

For today's video:

- Make visuals look better.
- Draw every figure for this story, as large as the scene allows, with a face and clothes you could name from the outline alone.
- Swing the lamp at least 3 times, and let each swing reveal something.
- Give each object wear, lettering or a moving part. Show at least one object change during the story.
- Before you animate a figure, put it next to the sisters in `reference/1_good_episode1.jpg` at the same size. If it looks weaker, redraw it.

If time runs short, cut a scene or a line. Never cut samples, frame size or drawing time.

## Skills

Load each one when its step starts. The names may have a prefix here. If one is missing, tell me which and carry on without pretending you used it. Where a skill disagrees with `CLAUDE.md`, `CLAUDE.md` wins.

| Step | Skill | Use it for |
| --- | --- | --- |
| Start | `creator-profile` | My taste, gear and past lessons |
| Ideas | `antialgorithm` | Moving off the first answer |
| Ideas | `creative-ideation` | Making the first 12 or more ideas |
| Ideas | `superpowers:brainstorming` | Its habit of asking. The four stops replace its design document and plan |
| Ideas | `council` | One debate, on the best 6 |
| Facts | `deep-research` | Only the idea I pick, with 3 researchers at most |
| Script | `impossible-rules-story-engine` | Scoring first lines and checking the script |
| Script | `no-ai-slop` | Cleaning the script, caption and comment |
| Script | `clip-crew` | The first two seconds, caption and pinned comment |
| Look | `lean-studio` | One clear focus per frame, and its 10-point score |
| Look | `high-end-visual-design`, `gpt-taste`, `design-taste-frontend`, `ultimate-fullstack-designer` | Read as critics: scale, contrast, variety between scenes. Ignore their web code, fonts and page layouts |
| Look | `impeccable` | A critique of the stop 4 frames before I see them |
| Voice | `treg` | Recording her, within the agreed cost |
| End | `senior-prompt-engineer` | Improving this file with what you learned |

## Time

These were measured on a small 2-core cloud computer, before the programs could use every core: a background took 4 to 6 minutes, a lamp swing 10 to 20, filming about 20, and export 3 to 7. Time one background here first, then tell me the real finish time at stop 2.

Work on small previews until stop 4. Don't render full size before I approve the script, except to time that one background.

Make slow commands finish sooner:

- Split slow jobs into parts that don't depend on each other, such as separate backgrounds or scenes, and run them at the same time. Each render takes every core by default, so share the cores between them with `THREADS=`.
- When you write a script to check or measure something, make it finish in about a minute, unless you need a longer run to get a reliable answer.
- Still run every check, just as often, including the slow ones. Don't save time in a way that could overload the computer, damage the project or lower the quality.

## Done means

- `python3 quality.py "out/<file>.mp4"` passes every line. Episode 1 passes. Episodes 2 to 5 each fail at least two. If the story needs a sea or ground line across the whole frame, the flat strip line can fail, but show me why at stop 4.
- `python3 chk.py "out/<file>.mp4" ep6` (your story file's name, without `.py`) shows no black frames, and each key sound is within 0.1 seconds of its key.
- You looked at 40 frames across the video, and at every scene at full size.
- The words match what she says, sit between 250 and 1450 pixels from the top, and are spelled right.
- Every fact in the script has a source you opened.

Then give me the video (1080 x 1920, under 100 MB), a caption, a pinned comment that says what is legend, invented or disputed, a YouTube title, and the total voice cost. Tell me honestly what you couldn't check, such as how it sounds. I do the posting.
