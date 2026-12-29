# Handoff: Bad Coat Day

Written December 29, 2026, for ChatGPT (Codex, or ChatGPT in the browser) or anybody else who carries on. Read this file to the end before you do anything. It tells you what exists, what the owner has decided, what comes next, and how to make it faster and better.

**What it is:** short films, 35 to 60 seconds, 1080 x 1920, for TikTok, Reels and Shorts, on the account `badcoatday`. Something ordinary goes wrong, everybody else thinks it is normal, and "you" are in the middle of it in a yellow coat. Low-poly pixel people in a flat 2.5D world with rich light. Everything is computed by the engine in `engine/`. No picture generator is used.

**Branch:** `claude/laughing-einstein-i06ur2`. Work there. `main` only holds a README. Never push to `main` without a clear yes from the owner.

## 1. Read these, in this order

1. This file.
2. `ideas_new_account/next_nine.md`: the stories of films 4 to 12, every line, titles, captions, pinned comments, posting days, and a table of where each film stands.
3. `.claude/skills/bad-coat-day/SKILL.md` and its `references/` (story, scenes, sound, fixes). They were written for Claude, and they are plain instructions that work for you too.
4. `engine/BETTER.md`: what every film must have.
5. `engine/README.md`: what each file does.

## 2. Where things stand

| Film | Post (11 PM Manila) | State | Next step |
| --- | --- | --- | --- |
| 1 You're already home | Tue Dec 29 | finished, sent | nothing |
| 2 The wrong suitcase | Wed Dec 30 | finished, sent | nothing |
| 3 Everyone's robbing the bank | Fri Jan 1 | finished, sent | nothing |
| 4 Getaway driving test | Sat Jan 2 | small version shown. The owner sent back two things: in the hug his feet hung in the air, and the old lady's scarf floated. **Both are rewritten in the code, and nobody has looked at them yet** | draw `zebra` and `passed`, look, fix, show a picture, ask for the yes, then film full size |
| 5 Late for your funeral | Sun Jan 3 | all scenes built, tested, looked at in single pictures. The small version was filmed on the cloud computer and is not checked | film it small, check 40 moments, show it |
| 6 The pilot's on his break | Mon Jan 4 | people, places, sounds and words are written. **No scene has ever been drawn** | `tests/test_moments.py pilot_break`, then draw every shot and repair the staging |
| 7 Open wide | Tue Jan 5 | voices recorded. `episodes/open_wide.py` has people, props, the dentist's room and the street of teeth. Missing: the last place (the night street, `giant`), the shot list, words, acting beats (`DO`), sounds (`cues`) | see section 9 |
| 8 Suitcase on a hook | Wed Jan 6 | story approved, voices recorded | build it |
| 9 Police ran past you | Thu Jan 7 | story approved, voices recorded | build it |
| 10 In this town, whatever a kid says comes true | Fri Jan 8 | story approved, voices recorded | build it |
| 11 In this town, you pay with minutes of your life | Sat Jan 9 | story approved, voices recorded | build it |
| 12 In this town, we only exist while you're watching | Sun Jan 10 | story approved, voices recorded | build it |

All voices are in `engine/voice/<film>/<line>.ogg`. **No voice needs to be bought any more for these twelve films.** Finished videos are not in git: the owner has them.

## 3. What the owner has decided. This is fixed

**The look is approved. Improve it in small steps, never replace it.**
- Low-poly faces with flat sides, muted moody colors, small painted details. The main character's face never changes.
- Far away and from the side, people are flat 2D game sprites with big pixels and a clear face, like in Dead Cells. Close by they are the detailed 3D model. Not smooth, not blurry, not rounder.
- The world is 2.5D: flat pieces with thickness at different depths, real lamps, wet or shiny ground, a light edge on people, bloom, soft contact shadows.
- The camera watches from the side, then jumps into your own eyes. Cinematic. Movement: quiet, then explosive.
- Captions: fat letters, white, the last of two rows gold.
- Every film has its own colors and one rule for the picture.

**What was sent back before. Don't repeat it:**

| The owner said | So |
| --- | --- |
| "it looks uglier compared to before" | never a new style |
| "poses look awkward and stiff, the bends look off" | poses only with `acting.py`, then `tests/test_body.py`, then look at every pose |
| "his legs ... stay in the air", "the long cloth is floating" | who stands has both feet on the ground, a jump lands, long things hang from the hand that holds them and then lie on the ground |
| "the pacing of everything is too fast" | a beat of silence before a scare and after an important line. Only blows and escapes are fast. The last surprise comes with a slow camera move, sound first |
| "the man just disappears", "the kid just appears" | whoever comes or goes is seen doing it, in full |
| "the sfx are bad and don't match" | real recordings, one clear sound for each thing you see, near silence between |
| "the lights look like they come from nowhere" | every light has a lamp you can see |
| "details are lacking" | something to discover in every third of the picture. Every film better than the one before |
| "all of the cars are just the same car reused" | things that stand side by side differ in shape, color and lettering |
| "the trees look weird" | nothing in the background may look like a flat cut-out |
| "boring" | something big at stake, a real story, a fast start, no puzzle |
| "stop with the egg and the cat" | no mascots |

**Two stops for each film.** Stop 1: story, lines and the price of the voices (passed for all of films 4 to 12). Stop 2: the small moving version with sound, plus one picture that compares it with the film before. **Full size only after the owner's yes to stop 2.**

**Money and safety, in the owner's words:**
- "Each voice call costs about 0.6 to 0.9 US cents, from a shared balance. Tell me the total and get a yes before the first paid call. Never go over 10 cents for one video without asking again."
- "Never ask for a key or password in chat, and never save one in a file."
- "I do every sign-up, login and post. The AI label goes on in every app."
- "Ask before you delete anything." Leave the old account's files (`old-mrs-latch/`) alone.
- No suicide, self-harm, sexual content or gore. Fine for teenagers. No "Part 2" endings, no asking for likes or shares, no real people, no brands. No famous song in a video file: the owner adds music inside the app.
- Nobody can promise a viral video. Say what the numbers suggest and how few there are.
- Sounds must be CC0 or free to use, with a line in `engine/sounds/CREDITS.csv`. These sites don't want AI helpers to fetch from them, so don't: BigSoundBank, OpenGameArt, Kenney, TikTok, Freesound without the owner's own API key.

**How to talk to the owner:** short, plain sentences. Pictures and moving clips, often looked at on a phone. Say what you will do before you start. Ask when an answer would change the story, the money or the posting day, otherwise go on.
