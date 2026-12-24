# Old Mrs Latch: the working files

Making a new video with Claude Code? Open this repository there and say what you want, such as "make the next Old Mrs Latch episode". The skill in `.claude/skills/old-mrs-latch/` knows the steps and has the tools: one gets a fresh computer ready, one starts a new episode, and one films it and checks it. The current job is in `HANDOFF.md`, and the standing rules are in `CLAUDE.md`.

Everything needed to make episodes 1 to 5 and the two test films again, or to start episode 6. The programs use every processor core. Put `THREADS=4` in front of a command to hold them back.

## What you need

- Linux, or WSL on Windows (not tested on your PC yet)
- g++, ffmpeg, Python 3 with numpy, scipy, opencv-python and Pillow
- The fonts in `fonts/`, installed so the system can find them
- About 12 GB of free space for the drawn backgrounds

## Episode 1

1. `sh build.sh` builds the light programs, the fast ones too if the processor can run them (`SPEED.md`).
2. `python3 plates.py` draws the first backgrounds (about 40 minutes on the small cloud computer).
3. `python3 plates_ep1.py` draws the letter, the office, the ship and the paint box lit from the other side (about 50 minutes).
4. `sh episode1.sh` films the five scenes, adds the sound and saves `out/episode1.mp4` (about 20 minutes).

To test a moment instead of filming a whole scene: `python3 ep1.py 1 23.2,29.6` saves those two seconds of scene 1 as `out/_ep1.png`. Scenes are numbered 0 to 4.

## Episodes 2 to 5

1. `sh build.sh`, then `python3 props.py` for the crossword and the notebook.
2. `python3 plates_ep2to5.py` draws the backgrounds (about 3 hours). Add `small` to draw little ones for previews in a few minutes.
3. Preview a few moments: `PREV=1 python3 ep3.py 2,9.6,21.7 1 3` saves those seconds as `out/_ep3.png`.
4. Film it: `python3 ep3.py`. Sound: `python3 ep3.py sound`. Join both: `python3 fin.py ep3 "Episode 3 - The chess machine"`.
5. Check it: `python3 chk.py "out/Episode 3 - The chess machine.mp4" ep3` looks for black frames and late keys, and saves `out/_sheet.png`. Then `python3 quality.py "out/Episode 3 - The chess machine.mp4"` compares it with episode 1.

`ep2.py` is The butter, `ep3.py` The chess machine, `ep4.py` The rock and `ep5.py` The crossword spy. `eng.py` holds what they share, so a new episode only needs its own story file. `cast2.py` has the monsters, the machine and the props that throw shadows. `sfx2.py` has the new sounds.

## Where things are

- `cues.py`: one clock for picture and sound. Change a time here and both move.
- `cast.py` and `cut.py`: the shadow people. `sets.py`: who stands where in each scene.
- `rt.cpp`: the objects on the table and the lamp. For everything new, use `draw.cpp` (see below).
- `ep1.py`: the animation. `ep1mix.py` and `sound.py`: every sound, all made from scratch.

## The voice

- `voice/ferry2.wav` is the approved recording. Keep it safe: every new reading gets compared with it.
- `voice/ep1b1.wav`, `ep1b2.wav`, `ep1b3.wav` and `ep1b3c.wav` hold the other lines of episode 1. `ep1draft.py` lists which seconds are used.
- `voice/v2a.wav` to `v5c.wav` and `vx.wav` hold episodes 2 to 5. The list `L` at the top of each story file says which seconds are used.
- Record in short pieces of about 20 seconds that start with "These three men never existed." Long readings drift to a higher voice.

## The test films

- `python3 film3.py`, then `python3 voicemix.py`: three men, with her voice.
- `python3 film.py 2`, then `python3 trollvoice.py`: the rock.

## Episode 6 (the paper fairies), the example to copy

```
sh build.sh
python3 surf6.py                     # paints the plaster wall and the plank table
python3 props6.py                    # paints the fairy, the cut sheet and the pot's stamp
python3 prints6.py                   # paints the photographs, the book, the lens picture and the envelope
python3 ep6.py stills 540            # 23 small test pictures of the whole story, out/_e6_*.png, about a minute
python3 ep6.py scene 1080 1          # draws and films scene 1 to out/ep6s1_1080.mp4. Do 1 to 5
python3 ep6mix.py                    # every sound, out/ep6.wav
python3 fin.py ep6 "Episode 6 - The paper fairies" s1_1080 s2_1080 s3_1080 s4_1080 s5_1080
python3 chk.py "out/Episode 6 - The paper fairies.mp4" ep6
python3 quality.py "out/Episode 6 - The paper fairies.mp4"
```

`python3 ep6.py stills 540 24.4,60` makes pictures of only those seconds. `python3 ep6.py clock` prints when each line and movement happens. Full-size drawings are kept in `buf/`, about 190 MB each, so film one scene at a time and clear them after.

**Start a new episode by copying `butter6.py`.** It works like `ep6.py`, and `reel6.py` does the filming for it. One list at the top (`LN`) says which seconds of the recordings to use, and every movement, word and sound takes its time from it. Each scene is a class with three parts: `pose` says what the real objects do, `state` says what the shadows do, and `draw` draws them. The program works out which drawings it needs.

## Episode 2 again (the butter, repaired)

```
python3 props2.py                    # paints the bowl's red band and the names on the pails
python3 butter6.py stills 540        # small test pictures of the whole story, out/_b2_*.png
python3 butter6.py scene 1080 1      # draws and films scene 1. Do 1 to 7
python3 butter6mix.py                # her old recordings with new sounds, out/b2.wav
# disk full? put BUFDIR=/dev/shm/b2 in front of a scene, and delete that folder's drawings after each one. They fill the memory
python3 fin.py b2 "Episode 2 - The butter (repaired)" s1_1080 s2_1080 s3_1080 s4_1080 s5_1080 s6_1080 s7_1080
python3 chk.py "out/Episode 2 - The butter (repaired).mp4" butter6
```

These files are for every episode from now on, repairs included:

- `surf6.py`: the plaster and the planks. A scene uses them when its name starts with `f`, or with `HQ=1` in front of the command.
- `sh6.py`: shadows in layers, drawn from the same numbers as the objects. `extras()` sets the softness and the tone inside the shadow.
- `eng6.py`: the lamp's swing, the camera and the words.
- `props6.py` and `prints6.py`: painted objects, as examples of one outline used for both the object and its shadow.
- `dress6.py`: people with faces, hair, ears, collars and coats. Look at a new person beside the sisters in `reference/1_good_episode1.jpg` before you film.
- `chess6.py`, `chess6mix.py`, `dress3.py`, `props3.py`: the repaired episode 3: its story, its sounds, its people, and its painted things. Run `python3 props3.py` once to paint the things.
- `rock6.py`, `rock6mix.py`, `troll6.py`, `rock4.py`, `props4.py`: the repaired episode 4: its story, its sounds, the two trolls, the sea with its ships and rocks, and the painted map. Run `python3 props4.py` once.
- `spy6.py`, `spy6mix.py`, `cast5.py`, `props5.py`: the repaired episode 5: its story, its sounds, its people, and its printed and painted things. Run `python3 props5.py` once.
- `reel6.py`: films any story file: which drawings it needs, light, shadows, words and camera. Its `MID` camera sees into a bowl and up to a tall hat. It can also let a sunrise come in from the right (`dawn`, `lit` and `after` in a scene, see `rock6.py`).
- `film_full.py`: films a whole story at full size in short pieces, so the drawings fit in memory. It picks up where it stopped. Example: `python3 film_full.py rock6 b4 /dev/shm/b4 go`. A whole film takes about half an hour. It checks the free memory before each piece. `W=180` in front films the whole story tiny in a few minutes, as a test.
- `draw.cpp`, `finish.cpp`: the fast programs that draw the rooms and finish the frames. `SPEED.md` says how they work. `check_draw.py` compares the fast drawings with the slow ones.
- `gnome6.py`: the gnome and the cow of episode 2.
- `settle()` in `spy6.py`: lets a body narrow down to the foot of its object, so nobody ends in a flat hem. Give it `L=`, where the lamp rests in that part (-1.2 or 1.2), or a ledge shows. `fit()` there makes the words as large as their shadow allows.
- `draw.cpp` holds every room and object of the new films. Run `sh build.sh` after a change. An old drawing is only made again when you raise its number in `VER`.
- `post/`: the title, caption and pinned comments for each episode.
