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
| 4 Getaway driving test | Sat Jan 2 | finished at full size, sent December 29 | nothing |
| 5 Late for your funeral | Sun Jan 3 | built, checked, repaired. Filmed at full size since December 29 | look at 40 moments of the finished file, send it |
| 6 The pilot's on his break | Mon Jan 4 | built, checked, repaired (everybody sits on the seats and on the wing now) | full size, look, send |
| 7 Open wide | Tue Jan 5 | rebuilt after the owner's list (section 9), checked | full size, look, send |
| 8 Suitcase on a hook | Wed Jan 6 | built, checked, repaired. 50 seconds | full size, look, send |
| 9 Police ran past you | Thu Jan 7 | built, checked, repaired. 47 seconds | full size, look, send |
| 10 In this town, whatever a kid says comes true | Fri Jan 8 | built, checked, repaired (the crown is a real zigzag now). 60 seconds | full size, look, send |
| 11 In this town, you pay with minutes of your life | Sat Jan 9 | built, checked, repaired. 57 seconds | full size, look, send |
| 12 In this town, we only exist while you're watching | Sun Jan 10 | the film file is written, `episodes/dont_swipe.py`. 42 seconds | see section 9 |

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
| "the sfx are bad and don't match" | real recordings, one clear sound for each thing you see |
| "the videos seem silent and theres a lot of dead air" | Every film from 4 on has its own music (`music()` in the film file), rooms and streets you can hear, and a real sound for everything you see. The test for dead air must be good. The music stops before a scare, that is the only silence |
| "the sign randomly appeared in his hand" | What somebody holds goes with them over the cut. First picture of the next shot: same things in the same hands |
| "what is that at the top and why are the mom and clock tower there" | Nothing in a film may need another film to make sense. If it has to be explained, it goes |
| "his arm is floating" | Whoever is seen from the front is one whole figure. The loose hand is only for shots through your own eyes, and its end never shows |
| "the lights look like they come from nowhere" | every light has a lamp you can see |
| "details are lacking" | something to discover in every third of the picture. Every film better than the one before |
| "all of the cars are just the same car reused" | things that stand side by side differ in shape, color and lettering |
| "the trees look weird" | nothing in the background may look like a flat cut-out |
| "double check everything for reused stuff and models" | nobody and nothing stands twice in one picture. Crowds come from `townsfolk.py` (nine people of the town, also in black for a funeral) plus the people of the film, the police too |
| "they're all sitting weirdly" | hips on the seat, thighs along it, feet on the floor or over the edge. `acting.seated()`, a line in `SEATED`, `tests/test_body.py` measures it |
| "his crown does not look like a crown" | a thing must read as what it is at first look. Holes and zigzags are cut out of the shape, never painted |
| "boring" | something big at stake, a real story, a fast start, no puzzle |
| "stop with the egg and the cat" | no mascots |

**Two stops for each film.** Stop 1: story, lines and the price of the voices (passed for all of films 4 to 12). Stop 2: the small moving version with sound, plus one picture that compares it with the film before. **Full size only after the owner's yes to stop 2.** For films 4 to 12 that yes was given on December 29, 2026, with one condition: every film is checked and repaired first ("make sure all episodes are okay and there are no issues", "render all remaining episodes"). New films need a new yes.

**Money and safety, in the owner's words:**
- "Each voice call costs about 0.6 to 0.9 US cents, from a shared balance. Tell me the total and get a yes before the first paid call. Never go over 10 cents for one video without asking again."
- "Never ask for a key or password in chat, and never save one in a file."
- "I do every sign-up, login and post. The AI label goes on in every app."
- "Ask before you delete anything." Leave the old account's files (`old-mrs-latch/`) alone.
- No suicide, self-harm, sexual content or gore. Fine for teenagers. No "Part 2" endings, no asking for likes or shares, no real people, no brands. No famous song in a video file. Films 4 to 12 have public domain music inside (`engine/music/CREDITS.csv`), so no second song goes on top in the app.
- Nobody can promise a viral video. Say what the numbers suggest and how few there are.
- Sounds must be CC0 or free to use, with a line in `engine/sounds/CREDITS.csv`. These sites don't want AI helpers to fetch from them, so don't: BigSoundBank, OpenGameArt, Kenney, TikTok, Freesound without the owner's own API key.

**How to talk to the owner:** short, plain sentences. Pictures and moving clips, often looked at on a phone. Say what you will do before you start. Ask when an answer would change the story, the money or the posting day, otherwise go on.

## 4. How you can work here

| You are | You can | So |
| --- | --- | --- |
| **Codex or another helper that runs commands in this folder on the owner's PC** | everything: write, test, film, look at pictures | the best way. Go through section 5 once, then section 6 |
| **ChatGPT in the browser, with the files or the repository** | read and write code, but not run Blender | change one file at a time, say exactly which menu number the owner should pick in `MAKE.bat`, and let them send back the picture from `engine\out` or the lines from the window |

Never say that something works or looks good before a test ran or you saw the picture. If you could not check something, say so.

## 5. On a Windows PC

```
git clone -b claude/laughing-einstein-i06ur2 https://github.com/kaxuei/mrslatch
```

or on GitHub: choose the branch, Code, Download ZIP (it has no history, so nobody can push from it), unpack it to a short path such as `C:\mrslatch`, outside OneDrive.

1. Double-click `engine\INSTALL.bat` once. It fetches Python 3.13, Blender 5.3.1 as a Python part, and a few small programs into this folder (about 3 GB). Nothing else on the PC changes. Then it runs the quick tests and `tune.py`.
2. Double-click `engine\MAKE.bat`: pick a film, then what to do (look, small version, full size, people, sound, test, measure again).
3. By hand: `cd engine`, then `v\Scripts\python film.py late_funeral sharp`. On Linux it is `v/bin/python`.

**The engine chooses its own settings.** `tune.py` films the same small piece with the light drawn by the processor and by the graphics card, with more and with fewer programs, and keeps the fastest way in `work/computer.json`. `film.py` uses it. Without that file it makes a careful guess from the memory and the number of cores (`spare.plan`). An NVIDIA card is used through OptiX. Without a card everything works too.

**Everything is in the repository:** all films, voices, sounds, letters, the cut-out objects (`ready/`), the sound mixer (`real_sfx/`), the tests, the skill. The first time a film is opened, its people are drawn once (one or two minutes), then they are kept in `work/cache`. The internet is only needed for the installation and for new Poly Haven objects.

**What was tested, and what was not (December 29, 2026):**
- The real Windows Blender, Python and all other Windows programs ran inside Wine 9 on Linux:
  - A fresh copy of the repository with an empty cache filmed three pieces of film 1 with three programs at once and made the finished video, picture and sound. The other pictures were already there, so a whole film has not been filmed that way.
  - `MAKE.bat`, the menu and the film test in it worked in the Windows command window.
  - `run_all.py quick`'s tests for sound, programs, memory and files passed, and six full-size pictures of film 5 came out like the Linux ones (0.2 to 0.3 of 255 apart; one in-between picture 2.6, because the piece ended there).
  - All 22 parts in `requirements.txt` have a ready-made Windows version for Python 3.13.
- **On the owner's PC** (their report from December 29): installed in `C:\badcoatday`, and film 7 was filmed small there. Nobody has sent its speed or its three changed files. All three repairs they listed are in this repository, only the way `spare.py` recognizes its workers on Windows is their own. Compare that file before you replace it. No other PC and no other graphics card was tried.
- Mistakes that only Windows showed, so that you don't make them again: a path split at `/`; more than one program reading or saving the same file (use `pixel.patient` and `pixel.settle`); the installed `python.exe` is only a starter with a process number of its own (`spare.who`); a temporary folder deleted while a file in it was still open; `.bat` files need CRLF line ends (`.gitattributes` does it); a killed program gives any number, not one below 0.

## 6. How to make a film, step by step

`B` is the engine's Python. Work in `engine/`.

1. Copy `.claude/skills/bad-coat-day/assets/film.py.txt` to `episodes/<name>.py`, or start from the film that is closest. `five_minutes.py` is the newest and fullest example. `company.py` holds what every film needs (crowds, twins, ropes, held things, talking poses), `townsfolk.py` nine more people for crowds.
2. **People first.** `CASTING = {who: (how to make them, {pose: (body, face)})}`. Bodies only from `acting.py` (`stand`, `sit`, `drive`, `arm`), faces from `folk.feel`. Then `$B tests/test_body.py` and `$B people.py <film> out/people.png`. Look at every pose, big.
3. **Places** are classes based on `stage.Stage`: `more()` loads people, `build()` puts up the place, one function for each shot gets the second `t` and puts everything where it is at that moment. Nothing may depend on the picture before, because several programs film different parts.
4. **Acting:** `DO = {shot: {who: Act((second, pose, pictures the way takes), ...)}}`. People change pose 12 times a second, the camera moves 24 times.
5. `SHOTS`, `PACE` (which moments are slow), `LINES` (who says what, when, from where), `cues()` (one real sound for each thing you see), `ROOMS` (the echo of each place).
6. Look early and often: `$B look.py <film> out/look.png zebra:1.6 passed:4.2` or `0 end 24`. Zoom in on hands, feet, faces, lettering and the edges.
7. `$B tests/test_moments.py <film>` before every filming. It takes one to two minutes and saves an hour. Then `tests/held.py <film>` and `tests/pops.py <film>`: they list every thing that enters or leaves a hand, and everybody who appears or vanishes inside the picture. Look at each moment they name.
8. `$B soundtrack.py episodes/<film>.py`, then `$B film.py <film> sharp`.
9. Go through `BETTER.md` line by line, next to the film before. Fix what is missing.
10. **Stop 2:** show the owner the small version and one picture that compares it with the film before. After the yes: `$B film.py <film> best`.
11. Hand over: video under 100 MB, YouTube title, caption, pinned comment, cover, tags, posting time, what it cost, what you could not check. Then update the table in section 2 and in `next_nine.md`, commit and push.

To film a part again: move its pictures out of `out/<film>_<kind>/` (the number is the second times 24) and run the same command. It only makes what is missing. Change no engine file while a film runs. Lamps that a shot moves must be put back in the place's `clear()` or `base()`.

## 7. The engine: what makes it fast, and what you can make better

**How one picture is made.** `surface.py` paints every surface itself, four spots for each pixel, like a game does. Blender (Cycles) only draws the light, at a third of the size, and only when something important moved (`between.must_draw`). Intel's cleaner takes the grain out. `light.py` lays the light on the painted surfaces, adds contact shadows, the mood of the place, the blur of the lens and the film's colors. `stage.save` adds rain, glow and the colors of the place. Several programs film different pieces (`film.crew`).

**What changed on December 29, 2026** (same second of film 5, full size, one program with four threads):

| | Before | Now |
| --- | --- | --- |
| One picture | 2.2 s | 1.1 s |
| Memory of one program | 3.6 GB | 2.1 to 2.7 GB, so four programs fit in 16 GB instead of three |
| Light drawn for | every picture | about every second one |
| Trembling of the light | 1.58 | 0.74, so it is calmer than before |
| The same check on the road, in the car and in the bank | | the look is the same, the light is as calm or calmer |
| Four programs together on 4 cores | not measured the same way | 1.2 pictures a second, a 50 s film in roughly 16 minutes plus building |

How: every step of the painter runs on all threads (`surface.share`), the lens blur makes one pass instead of a dozen, poses are read when somebody needs them (`cutouts.Poses`), a flame or a flapping bird no longer asks for new light, and the file is written while the next picture is painted.

**Where the time goes now** (seconds for one picture, four threads):

| Step | Seconds |
| --- | --- |
| Light in Blender (`light.Lamp.draw`) | 0.35 |
| Rain, glow, file (`stage.save`, second thread) | 0.18 |
| Painting the surfaces (`surface.Painter.paint`) | 0.17 |
| Blur of the lens (`light.focus`) | 0.10 |
| Laying the light on (`light.lay`) | 0.08 |
| Taking the grain out (`light.clean`) | 0.07 |
| Finding out where everything is (`between.View`) | 0.04 |
| Everything else | 0.10 |

**What to try next, the most useful first.** Do one at a time. Measure before and after.

1. **Run `tune.py` on the owner's PC** and write its lines into this file. Everything below depends on whether the light or the painting is the slow part there.
2. **Grain cleaner on the graphics card.** `light._cleaner` asks for device 1, the processor. The Windows Blender comes with `OpenImageDenoise_device_cuda.dll`. Device 3 is CUDA. It needs buffers made with `oidnNewBuffer` in place of `oidnSetSharedFilterImage`. Fall back to the processor when it fails.
3. **Paint on the graphics card.** `surface.fill`, `surface.shade`, `light.lay`, `light.focus` and `light.develop` are plain loops over pixels and would be small shaders (for example with `moderngl` or `wgpu`). Keep the processor version: it is the measure for "still the same picture", and computers without a card need it.
4. **Paint only what moved.** When the camera stands still, the background is the same in every picture. Keep its sheets and paint only the people and what they covered.
5. **Send less to Blender.** Things that never move could be joined into one mesh for each material. Watch out: light is stored for each thing by its number (`pixel.numbered`).
6. **More rounds of light with a card.** `final` uses 20 rounds in place of 2. On a card that may cost almost nothing and gives softer, truer shadows. Compare `full` and `final` in the same second.
7. **Memory.** Blender keeps every pose it ever showed. Removing poses that are not needed for the next 36 pictures would let one more program run.
8. **Better pictures, in small steps the owner says yes to:** cloth that swings (scarves, coats, flags) with a small chain of points instead of a fixed picture, hands that close around what they hold, more small faces between two feelings, reflections of people in wet ground.

**The rule for every change:** film the same second before and after, then

```
$B tests/compare.py before after sheet.png
$B tests/run_all.py
```

If the change should not touch the picture, it has to stay below 0.05 apart. If it changes the light, the trembling must not go up, and the owner has to like it side by side.

## 8. Traps that cost hours

- A pose that shows shirt, face and hands must come first in `CASTING`: the first pose drawn picks the colors for all of them.
- A change in `folk.py`, or in the functions of `cutouts.py` that draw people, draws all people again. That is right, it only takes a while.
- Never leave a lamp, a color or a hidden thing changed for the next shot.
- Something that lies on the ground needs `rotation_euler = (radians(-90), 0, direction)`.
- `slab(name, picture, (x, y, z of the middle of its foot))`. y grows away from the camera. The picture width at a distance is distance x 20.25 / lens, the height is distance x 36 / lens.
- People far away: `Robber(name=..., far=True)`. Close by: the detailed model, `.look_like(**face)` and `.pose(**pose)`.
- Close-ups through your own eyes: `robbing_the_bank.Eyes`, with `hand()` and `reach()`.
- A film over 100 MB: `CRF=20` in front of the command, or make it 720 x 1280 for the small version.
- `.claude/skills/bad-coat-day/references/fixes.md` has many more, with cures. Look there before you investigate.

## 9. Film 7, Open wide (`episodes/open_wide.py`): what was wrong and how it works now

The owner watched the first small version and sent it back. Each fault, its cause, and what stands there now:

| Fault | Cause | Now |
| --- | --- | --- |
| Small you pops into the town | the door never opened, and it was lower than you | door 9 swings open, behind it is a lit hallway, you walk out of it |
| The swing comes out of nowhere | rope and umbrella were never shown before | the floss with its loop (`ROPE`, `LONG`) and the umbrella in its mug are there from the first picture of the town |
| Unclear grip, one pose again and again | things were placed by eye | `hand(pose, side)` says where a hand is, `hold()` and `by_hand()` put rope and umbrella there. New poses: take, runb, tug, coil, fly0, fly1, thrust, hang, drop, land, in, peek |
| The umbrella does not touch the drill | it was off by a hand, and a red sheet hung behind it | `HANDLE` and `LEAN` come from the pose at the end of the swing, so its tip always meets the drill. The cloth winds round the bit (`wound`), the washing hangs elsewhere |
| Sparks and light hide everything | too many, too bright | 34 small sparks three times, the sun of the town at about a third |
| The dentist's tools glitch | they turned round the foot of their picture and were 60 cm long | `tool(name, picture, grip, pixel)` turns round the spot the hand holds. Real size, fingers round it |
| The patient does not sit, the cup floats | the body did not fit the chair, the picture cut off the shoes | the pose fits back and leg rest (`SEAT_`), an armrest in front, the cup sits in the hand |
| A body without a head at night | the person behind the window in film 1 was never hidden | `Night.gone` hides everybody film 1 left there |
| The night sky and the big mirror are unclear | a flat slit, a mirror cut off by the house | the night is one painting and opens like a mouth (`sky_mouth`). Behind it the same dentist, 34 times as big, with the same little mirror. In it you see your own house |

43 seconds now, 47.5 before, 33 in the first plan. The giant line alone takes 5 seconds, and the rescue needs its steps. New shot: `loom`, the town from behind, looking at a glass as big as the weather.

Repaired after that, on December 29: the little mirror is empty until it is in your mouth (`small_mirror(k, teeth=False)`), the glass in the doors and the street lamps go out when the teeth close, the light of the water is weaker, and the night is taller, with a real moon and ground up to the camera.

**Which of the changes made on the owner's PC are in here:** the lamp that is imported from `stage`, the sound of the film, and the pictures between two poses for each person of the crowd (`_all`). `spare.py` has the 3.4 GB rule for each worker (`GROWS, KEEP`). The PC's own repair of how `spare.py` recognizes its workers on Windows is **not** in here: nobody has sent it. Compare the two files before you replace one.

**Old pictures of people:** the engine keeps every drawn pose. Until December 29 it did not notice when somebody's clothes or a thing in their hand changed, and the old picture stayed in the film. Now `cutouts.known(make, wears, things)` tells it. All people of films 4 to 7 are drawn again once after this change (a few minutes). A new film needs the same line at the end of its `person()`.

Films 8 to 12 are written: `on_a_hook.py`, `ran_past.py`, `floor_is_lava.py`, `five_minutes.py`, `dont_swipe.py`. Their stories, lines, clues and texts are in `next_nine.md`. Rules for the picture: 8, the suitcase and the burger are the only bright things in a grey morning. 9, everybody runs, nobody looks at you. 10, grown-ups are small and careful, every kid stands higher. 11, puddles tell the truth. 12, the edge of the screen is the edge of their world.

## 10. Voices and sounds

- **Voices for all twelve films are recorded.** If a line must change, tell the owner the new line and the price first. They were made with Gemini text-to-speech (`gemini-3.8-flash-tts`) through the Treg connector, about half a US cent for each call: you = Puck, kid = Leda, old lady = Vindemiatrix, giant = Charon, mom = Sulafat (pitch .80), small lady = Laomedeia, old man = Algenib. `cut_voices.py` cuts a recording into lines, `voice.py` puts them into their room.
- **Sounds:** `sounds/*.ogg`, all CC0 or computed, listed in `sounds/CREDITS.csv`. At most three sounds in any half second. The loudest point of a sound sits on the moment you see it. Something can be heard in the first half second. The finished film has about -16 LUFS.

## 11. Posting

One film a day, 11 PM Manila, the same time on TikTok, Instagram and YouTube. Titles, captions and pinned comments: `ideas_new_account/posts.md` (films 1 to 3) and `next_nine.md` (4 to 12). YouTube: not made for kids, no age limit, AI use yes. The AI label goes on in every app. The profile shows rows of three, and the covers of three films join into one picture, so the number of films stays a multiple of three. Two days after a post, ask for views and average watch time and write them into `posts.md`.

## 12. The first message for ChatGPT

> Read AGENTS.md and HANDOFF.md completely, then ideas_new_account/next_nine.md. Tell me in a few short sentences where we are and what you will do next. Then start with the first film in the table that is not finished. Show me pictures early. Don't film anything at full size and don't spend money before I say yes.
