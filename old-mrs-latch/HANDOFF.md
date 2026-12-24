# Handoff: make the next Old Mrs Latch video

You are taking over a faceless short-story account, @oldmrslatch, for TikTok, Reels and YouTube Shorts. Look up today's date first.

## Start here

1. **Get the right copy.** All the work is on the branch `claude/laughing-einstein-i06ur2`. The main copy (`main`) holds only the first, nearly empty commit. If you don't see this file's folder, run `git fetch origin claude/laughing-einstein-i06ur2` and check that branch out.
2. **Load the skill `old-mrs-latch`** (`.claude/skills/old-mrs-latch/`). It has the steps, the tools and the cure for everything that has gone wrong before. Below, `S` means its `scripts` folder: `../.claude/skills/old-mrs-latch/scripts` from this folder.
3. **Get the computer ready:** `python3 S/setup.py` from this folder, about a minute. Skip it for ideas and scripts.
4. **Check what I answered** under "Waiting for my answer", then do the first unfinished line in the table. If The colander and The house still wait for my yes, ask me, and build The Hidebehind in the meantime. Every video has to pass "Done means".

## Where things stand (December 24, 2026, 1 PM Manila)

I post every video myself at 8 PM Manila time. The text for each one is in `post/`.

| Post on | Video | State | Files |
| --- | --- | --- | --- |
| Posted | Episode 6, The paper fairies | Done | `ep6.py`, `post/ep6_post.md` |
| December 24 | Episode 2, The butter | Repaired and sent | `butter6.py`, `post/ep2_post.md` |
| December 25 | Episode 3, The chess machine | Repaired and sent | `chess6.py`, `post/ep3_post.md` |
| December 26 | Episode 4, The rock | Repaired and sent | `rock6.py`, `post/ep4_post.md` |
| December 27 | Episode 5, The crossword spy | Repaired and sent | `spy6.py`, `post/ep5_post.md` |
| December 28 | The colander | **At stop 4.** Waits for my yes | `ep7.py`, `ep7mix.py`, `post/ep7_post.md`, `ideas/look/ep7_the_colander.jpg` |
| December 29 | The house | **At stop 4.** Waits for my yes | `ep8.py`, `ep8mix.py`, `post/ep8_post.md`, `ideas/look/ep8_the_house.jpg` |
| December 30 | The Hidebehind | **Being built.** Voice and tables are done | See "Next to build" |
| Later | Something new | Only when I ask | |

For the last three, the words and the voice cost are approved and every line is recorded: 2.1, 2.4 and 1.7 US cents. Nothing more needs to be paid. The scripts and their sources are in `ideas/scripts_december28.md`.

### Waiting for my answer

I had not answered these when this was written. Ask again if I haven't said yes:

1. May all the work be copied into `main`? Until then, a new chat that starts from `main` finds nothing.
2. May The colander be filmed in full?
3. May The house be filmed in full?

### After a yes

| Video | Command | Say this when you hand it over |
| --- | --- | --- |
| The colander | `python3 S/full.py ep7 "Episode 7 - The colander"` | The goblin wears the colander as a hat, where the script said it hangs from the rim. A pause was added so the black rooster can crow. |
| The house | `python3 S/full.py ep8 "Episode 8 - The house"` | The pigeon is a running joke. There are no keys, because nobody can count who knew. The ball is "they say". |

Run one at a time, and `python3 S/dry.py ep7` (or `ep8`) first. Each takes about 20 to 30 minutes. Then go through "Done means". Nobody has heard the finished sound of either one: ask me to listen to her voice, the rooster and the knocking.

### Next to build: The Hidebehind

Blue, a monster, no keys, 18 lines. This doesn't need an answer from me until its stop 4.

- **Start:** `python3 S/new_episode.py 9 "The Hidebehind" blue` makes `ep9.py`, `ep9mix.py` and `post/ep9_post.md`.
- **Voice:** `voice/v9a` holds lines 1 to 5, `v9b` lines 6 to 12, `v9c` lines 13 to 18. Each starts with "These three men never existed.", which gets cut off. `python3 tk.py v9a` inside `voice/` prints the times.
- **Tables, all drawn in `draw.cpp`:** `fstump` (axe in the stump), `fmug9` (tin mugs with names), `fclaw` (scratched log and a lost cap), `flant` (lantern, map, compass), `flogs` (every tree cut down). `python3 S/tables.py list` explains the numbers each one takes. Run `python3 props9.py` first to paint the names, the dial and the map. `flogs` has not been looked at with its logs in place, and the tuft of hair in `fclaw` looks a little shiny. Look at both.
- **Shadows, not started:** `ideas/3_the_hidebehind.jpg` is the picture I picked. Its code is in `ideas/code/pv.py`: `trunk`, `pines`, `beast` and `claw`. Fur, claws and hands are in `goblin7.py`. `ep7.py` is the blue episode to copy.
- **The beast:** we see parts of it, never all of it, and one eye of light. At the end a second head rises behind the viewer's own shadow.
- **We made up** the camp that cut down every tree, and the ending. The pinned comment has to say so.

### Then: look at the finished episodes

I asked for a look at every episode and a list of ways to improve, and then questions. Episodes 1, 2 and 6 are done, and I chose to leave them as they are. Look at 3, 4 and 5 and bring me a short list. `ideas/look/` has 20 frames of each.

### What is not in the project

The finished videos are too big for it and exist only where I saved them and on the computer that made them. That computer gets wiped. Any of them can be filmed again from its files.

## How the work goes

**A repair** keeps the story, the words and her voice, so it costs nothing. Draw everything we see again, with `reel6.py`. Skip stops 2 and 3, and start at stop 4.

**A new video** goes through all four stops.

Talk to me in short, plain sentences and show me pictures. I often read on my phone.

Before you start, tell me in a sentence or two what you plan to do. While you work, give me a short update alongside your next tool call whenever you start a major new part of the work, change your plan, or launch something slow.

## When I ask for a new story or a repair

1. Read `CLAUDE.md` (the rules) and `README.md` (how to run it).
2. Open the pictures in `reference/` and look at them. Number 4 is the finish to match.
3. Load the `creator-profile` skill, so you don't ask what it already answers.
4. Run `python3 S/setup.py check`. It names anything that is missing. Check treg too, if she has to speak new lines. On Windows, this needs WSL. If something is missing, give me the exact steps to install it. Change nothing else yet.

For a repair, tell me your plan and start. For a new story, ask round one and wait. Skip all of this for the videos in the table above, which are past those questions.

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
3. **What should be better than in the last video?** Figures / Shadows / Movement / Objects and tables
4. **What about the unfinished repairs?** New video first, then the repairs / Repairs first / Leave them

If your setup check found a problem, tell me with these questions. Ask a second round only if an answer changes what you would make.

## Ideas

1. Run `antialgorithm` first. List its past moves, roll an idea seed, and write one line for each idea that starts "The default here is". The look is locked, so use it on the story, the object, the plot and the shots.
2. Use `creative-ideation` to make at least 12 ideas. Throw away the first 5.
3. Check each idea against what this account has already done:
   - Used: the Brontë sisters, the nisse and the butter, the chess machine, the Reynisdrangar trolls, the 1944 crossword, the Cottingley fairies, the kallikantzaroi and the colander, the false house at Leinster Gardens, the Hidebehind.
   - Three of the first six were about a hidden person. Don't make that the main idea again.
   - "Now you do" and "Now you know too" are used up as last lines.
   - Use the date only if the story still works in July.
4. Run `council` once on your best 6. Show me 4 that differ in kind. One can be the safe one, if you label it.

For each idea, show:

- **First line**, 9 words or fewer
- **Object and shadow:** the lie on the table, and the truth on the wall
- **The turn:** what changes halfway that nobody expects
- **Last line**
- **Why a stranger stays** at 3, 20 and 45 seconds
- **Proof:** two links you opened, or "folklore", with the parts we would invent

When you show the ideas, also ask if episode 1 is posted yet and how it did. Real numbers beat your guess and mine.

Drop an idea if you can't draw its object and its shadow, or if the proof is thin.

## Fix the drop in quality

I compared the files. This is what changed, and what episode 6 got back:

| | Episode 1 | Episodes 2 to 5 | Episode 6 |
| --- | --- | --- | --- |
| Lamp swings that change the shadow | 4 | 1 each | 5 |
| Time with a flat dark strip across the wall | 26% | 71 to 100% | 20% |
| Height of the tallest shadow, typical | 46% of the frame | 26 to 34% | 46% |
| Light samples during a lamp swing | 25 | 9 in episodes 3 to 5 | 16, plus light borrowed from finished drawings |

What it means:

- **The trick got lost.** In episode 1 a shadow starts at the foot of its object and fills the wall. Later I got small figures standing on a bar, with the object as a prop. In code that bar is `mass()` and the dark block at height `G`. Don't build scenes on it.
- **More movement, less meaning.** Episodes 2 to 5 move more than episode 1. Most of it is heads bobbing and popping up. Every movement should change what we know.
- **Rough drawing.** Arms look like sticks, hands have no fingers, and most men have the same hair.
- **Rushed finishing.** Samples and export were cut to save time. The defaults are back to full quality. Leave them there.

The finish I approved is in `CLAUDE.md`, under "The finish to keep". Use it for every repair and every new video.

For each video:

- Make visuals look better.
- Draw every figure for its own story, as large as the scene allows, with a face and clothes you could name from the outline alone.
- Swing the lamp at least 3 times, and let each swing reveal something.
- Give each object wear, lettering or a moving part. Show at least one object change during the story.
- Before you animate a figure, put it next to the sisters in `reference/1_good_episode1.jpg` at the same size. If it looks weaker, redraw it.

I picked these four for the new videos, from December 28 on:

- **No dark boxes.** Every shadow has a shape of its own, like the train behind the house. People never stand on a shared flat block.
- **More surprises.** The same figure in the same place never fills more than one line. Something on the wall or the table changes what we know.
- **Better faces and hands.** Bigger, and like the real person.
- **Fuller tables.** Small things around the object that belong to the story, like the ball ticket beside the house.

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

## Lessons from episode 6

- Send 3D pictures from the first day, even tiny ones. I sent back a flat sketch.
- Put recordings, movements and sounds on one clock before you draw.
- Film the full story small first and run `quality.py` on it. Fix the staging there.
- Then open a full-size picture of each scene and zoom in on hands, hems and joints. Small ones hid a boxy skirt, fairies floating off their pins, and planks that bent beside near objects.
- Watch each movement as a strip of frames. One man stood still while she said he died.
- Cover the words and ask who each figure is. One Conan Doyle looked like a bird in a hood.
- Put cream words on a shadow. On the bare red wall they are hard to read.

## Time

Measured on a 4-core cloud computer:

| Step | Time |
| --- | --- |
| Get a new computer ready | 1 minute |
| Test pictures | under 1 minute |
| Small film of the whole story | 4 to 10 minutes |
| Stop 4: 12 pictures and the first 5 seconds | 6 minutes |
| Full film | 17 to 23 minutes |
| Sound, export and checks | 2 to 3 minutes |

`SPEED.md` says why this is so much faster than the 106 minutes of episode 3.

Time one background here first, then give me an honest finish time. Until I approve the script and the look, work small.

Make slow commands finish sooner:

- Split slow jobs into parts that don't depend on each other, such as separate backgrounds or scenes, and run them at the same time. Each render takes every core by default, so share the cores between them with `THREADS=`. `film_full.py` and `./draw -f` already keep every core busy, so run one of those at a time.
- When you write a script to check or measure something, make it finish in about a minute, unless you need a longer run to get a reliable answer.
- Still run every check, just as often, including the slow ones. Don't save time in a way that could overload the computer, damage the project or lower the quality.

## Done means

- `python3 quality.py "out/<file>.mp4"` passes every line. Episodes 1 and 6 pass. The old versions of 2, 3, 4 and 5 each fail at least two. If the story needs a sea or ground line across the whole frame, the flat strip line can fail, but show me why at stop 4.
- `python3 chk.py "out/<file>.mp4" ep6` (use your story file's name, without `.py`) shows no black frames, and each key sound is within 0.1 seconds of its key.
- You looked at 40 frames across the video, and at every scene at full size.
- The words match what she says, sit between 250 and 1450 pixels from the top, and are spelled right.
- Every fact in the script has a source you opened.

Then give me the video (1080 x 1920, under 100 MB), a caption, a pinned comment that says what is legend, invented or disputed, a YouTube title, and the total voice cost. Tell me honestly what you couldn't check, such as how it sounds. I do the posting.
