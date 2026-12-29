---
name: bad-coat-day
description: Use when someone mentions Bad Coat Day, badcoatday, the yellow coat, the pixel films, the film engine or one of the films (You're already home, The wrong suitcase, Everyone's robbing the bank, Getaway driving test, Late for your funeral, The pilot's on his break, Open wide, Suitcase on a hook, Police ran past you, The floor is lava, I sold five minutes, Don't swipe), or asks for the next film or video, new story ideas for the account, a repair of a film, a file such as episodes/driving_test.py, the faces, poses, cars, fire, light, voices or sounds of a film, "film it", "show me the small version", how the videos are doing, when to post, or a caption, title, cover or pinned comment, even if they never name the skill.
---

# Bad Coat Day

Short stories in a pixel town, 35 to 60 seconds, 1080 x 1920, for TikTok, Reels and Shorts. **Something ordinary goes wrong, everybody else thinks it is normal, and you are in the middle of it in your yellow coat.** People are low-poly pixel figures in a flat world with rich light. The camera watches from the side like a game, then jumps into your own eyes.

Everything is made by the engine in `engine/` of the `mrslatch` repository. Nothing can be filmed without it. If the repository has its own copy of this skill in `.claude/skills/bad-coat-day/`, follow that copy.

The account before this one was Old Mrs Latch. They started from zero on December 28, 2026. Its skill is kept in `old-mrs-latch/skill/SKILL.md`. Read it only when they ask for that account.

## Before anything else

1. `ideas_new_account/next_nine.md`: the stories, their lines and texts, and at the top where each film stands.
2. `engine/BETTER.md`: what every film must have. Each film is better than the one before.
3. Your memories about this account. The person's newest words win over this skill.
4. On a fresh computer: `python3 <this skill>/scripts/setup.py`. It prints the line to start with (`B=`). About 5 minutes. On Windows: `engine/INSTALL.bat`, then `engine/MAKE.bat`.

Say in one or two short sentences what you will do before you start, and a line at each new part. They often read on a phone: short plain words, pictures, moving clips.

## The two stops

| | You show, all at once | Their yes covers |
| --- | --- | --- |
| **Stop 1: story** | Each story as a table (who, line, what you see), the YouTube title, caption and pinned comment, the posting slot, and the price of the voices | The words and that amount of money. Then record and build without more questions |
| **Stop 2: small moving version** | The whole film at 648 x 1152 with voices, sound and words, and one picture that compares it with the film before | Filming at full size, checking, handing over |

- Nothing costs money before stop 1 is answered. Nothing is filmed at full size before stop 2 is answered.
- After stop 1 you may show single pictures, but don't wait for an answer to them.
- "Film the rest" or "do them all" is a yes to stop 1 for those stories. Each film still gets its own stop 2.
- Ask in between only when an answer would change the story, the cost or the posting day.
- A repair of a finished film keeps story, words and voices, and starts at stop 2.

## Making one film

`B` is the engine's Python. Work in `engine/`.

1. **Story:** `references/story.md`. Lines under 8 words, one clear rule for the picture, a turn at the end.
2. **Voices,** after the yes: `references/sound.md`, part 1. Then `$B cut_voices.py`.
3. **People first:** clothes, hats, hands, poses with `acting.py`. Then `$B tests/test_body.py`, and `$B people.py <film> <sheet.png>` draws every pose on one sheet: open it and zoom in. Bodies were sent back twice, so do this before any scene.
4. **Places, props, light, camera:** `references/scenes.md`. Start from `assets/film.py.txt`. `episodes/driving_test.py` is the fullest example.
5. **Look often:** `$B look.py <film> <sheet.png> crawl:1.6 zebra:2.1`. Open the sheet and zoom in.
6. **Hands:** `$B tests/held.py <film>` lists every moment where a thing enters or leaves a hand. Each one needs a reason you can see: taken from somewhere, handed over, or dropped.
   **Nobody pops:** `$B tests/pops.py <film>` lists everybody and everything that appears, vanishes or jumps inside the picture. Look at each moment with `look.py`.
   **Every moment runs:** `$B tests/test_moments.py <film>` (1 minute). Do it before every filming. A film that stops halfway costs half an hour.
7. **Sound:** `cues()` in the film file, then `$B soundtrack.py episodes/<film>.py`. `references/sound.md`, part 2.
8. **Tests:** `$B tests/run_all.py`. It ends with ALL GOOD.
9. **BETTER.md,** line by line, next to the film before it. Fix what is missing.
10. **Small version:** `$B film.py <film> sharp`, in the background. Watch it as a sheet of 40 moments, and every fast move picture by picture. Then stop 2.
11. **Full size,** after the yes: `$B film.py <film> best`. It picks up where it stopped. One film at a time. Change no engine file while it runs.
12. **Hand over** what "Done means" lists, update the table in `next_nine.md`, commit and push. The computer is wiped, and videos are not in git.
13. **Two days after posting** ask for views and average watch time, and write them into `ideas_new_account/posts.md`.
14. **Corrected by the person?** Put the rule where the next session will meet it: `BETTER.md` for every film, `references/fixes.md` for a mistake with a cure.

## The look is approved. Improve it, never replace it

- Low-poly faces with flat sides, muted moody colors, small painted details. **The main character's face never changes.**
- **Far away** a person is a flat game sprite with big pixels and a clear face. **Close by** it is the detailed model. Not smooth, not blurry, not rounder.
- The world is 2.5D: flat pieces with thickness at different depths, real lamps, wet or shiny ground, a light edge on people.
- One change at a time. Show old and new side by side in the same film moment, and keep it when they say so.
- Fire and explosions come from `fire.py`, cars from `cars.py`, trees from `trees.py`.

## What the person has sent back

| They said | So |
| --- | --- |
| "it looks uglier compared to before" | Never a new style. See above |
| "poses look awkward and stiff, the bends look off" | `acting.py`, `test_body.py`, a sheet of all poses |
| "the pacing of everything is too fast" | A beat of silence before a scare and after an important line. Only blows and escapes are fast. The last surprise gets a slow camera move, sound first |
| "his legs stay in the air" and "the long cloth is floating" | Both feet on the ground, a jump lands. Scarves, ropes and coats hang from what holds them and then lie on the ground |
| "the man just disappears" and "the kid just appears" | Whoever comes or goes is seen doing it, in full |
| "the sfx are bad and don't match" | Real recordings, one for each thing you see |
| "the videos seem silent and theres a lot of dead air" | Every film from 4 on has its own music (`music()` in the film file), rooms and streets you can hear, and a real sound for everything you see. The test for dead air must be good. The music stops before a scare, that is the only silence |
| "the sign randomly appeared in his hand" | What somebody holds goes with them over the cut. First picture of the next shot: same things in the same hands |
| "what is that at the top and why are the mom and clock tower there" | Nothing in a film may need another film to make sense. If it has to be explained, it goes |
| "the lights look like they come from nowhere" | Every light has a lamp you can see |
| "details are lacking" | Something to discover in every third of the picture |
| "all of the cars are just the same car reused" | Things that stand next to each other differ in shape, color and lettering |
| "the trees look weird" | Nothing in the background is a flat cut-out, from any camera direction: `trees.py` |
| "pops into" a place, "swings in from nowhere", "the action lacks setup", "the pose repeats" | Doors open, tools and ropes stand there from the first picture, each step of the action has its own pose |
| "does not visibly contact", "grip is unclear", "is not seated properly" | Hands, tools and seats meet by calculation: `hand()` and `tool()` in `open_wide.py`. Then look at the touching point in single pictures |
| "sparks and highlights obscure the action" | Few and small. The touching point stays readable |
| "boring" | Something big at stake, a real story, fast start, no puzzle |
| "stop with the egg and the cat" | No mascots |

## Money, safety, posting

- Voices cost about 0.6 to 0.9 US cents a call, from a shared balance (Treg). Say the total and get a yes before the first paid call. Never over 10 cents for one video without asking again. If Treg isn't connected, ask them to connect it.
- Never ask for a key or password in chat, and never save one.
- They do every sign-up, login and post, and turn on the AI label in every app. YouTube: not made for kids, no age limit, AI use yes.
- Ask before you delete anything you did not make. Leave the old account's files alone.
- No gore, no sexual content, nothing about suicide or self-harm. Fine for teenagers. No asking for likes. No "Part 2" endings. No real people, no brands, no famous songs in the file (they add music inside the app).
- Sounds are CC0 or free to use, and each one has a line in `sounds/CREDITS.csv`.
- Nobody can promise a viral video. Say what the numbers suggest, and how few there are.

## Done means

- All tests end without BAD, and `film.log` has no Traceback.
- You looked at 40 moments of the finished file, and at every scene at full size, zoomed in on hands, faces, feet, lettering and the edges.
- Voices and words match. No word covers a face.
- It has more to discover than the film before.

Then give them the video (under 100 MB), the YouTube title, caption, pinned comment, cover, tags, the posting slot, what it cost, how long filming took, and what you could not check. You can't hear like a person, so name three moments to listen to.

## Read when you need it

| File | For |
| --- | --- |
| `references/story.md` | Ideas, plots, lines, titles, captions, times, covers |
| `references/scenes.md` | The film file, people, poses, props, cars, fire, lamps, camera |
| `references/sound.md` | Recording voices, finding real sounds, placing them |
| `references/fixes.md` | Something looks, sounds or runs wrong. Look here before you investigate |
| `engine/README.md` | What each engine file does, the Windows version |
