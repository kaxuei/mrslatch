# Why filming is faster now

Changed on December 23, 2026, after the chess film took 106 minutes. Nothing was cut: still 25 and 16 light samples a dot, 1080 x 1920, 24 frames a second.

## What takes how long

Measured on the 4-core cloud computer, full size.

| Step | Before | Now |
|---|---|---|
| One finished drawing (all the light in the room) | 110 s | 33 s |
| One quick drawing in a row of 17 | 16.6 s | 1.6 s |
| Cleaning the light of one drawing | 2.2 s | 0.3 s |
| Casting the shadows once | 1.7 s | 0.16 s |
| Saving 48 frames of the in-between film | 3.2 s | 0.9 s |

## What changed

1. **Neighbors share their work.** From one drawing to the next, mostly the lamp or one object moves. The program keeps what every ray hit, and only redoes the rays that pass a changed object. If the lamp moved, it redoes the lamp's rays. 166 drawings made this way were equal to the same drawings made alone, to the last number. (The idea is from Jevans 1992 and from Lightspeed 2007.)
2. **Sixteen at a time.** The processor can do the same sum on 16 numbers at once. The rays, the cleaning and the shadows all use that now.
3. **Rays fly through empty air.** Around every object there is a map of how far a ray can go without touching it.
4. **The bare wall and table are lit once.** For each finished drawing the program first works out how much light every spot of the wall and table gets. The other rays look it up.
5. **Light in-between files.** The pieces are saved quickly and in better quality (51.4 dB, was 48.5). `fin.py` makes the small final file as before.

## How we know the picture is as good

- Drawings: compared with a very slow reference (900 samples a dot) of one scene each from episodes 3, 4 and 5. The new light in the room is nearer to it than the old one was. The error went from 5.1 to 5.0%, 2.7 to 2.6% and 2.4 to 2.2%. The brightness is within 0.2%. Light straight from the lamp is about the same (3.5 and 3.6%, 2.3 and 2.3%, 2.2 and 2.5%).
- Frames: the new finishing program gives the old frames, at most 1 step of 255 apart.
- `check_draw.py` draws a whole story small with both programs and names every square that looks different. Run it after changing `draw.cpp`: `python3 check_draw.py chess6 b3`

## Which file does what

- `draw.cpp` draws the scenes whose names start with "f". **Add new objects and scenes here.** It can take a list of drawings: `./draw -f list.txt`, with scene, width, height, samples, file, lens, lamp, quick (1) or finished (0), pose and shadow file on each line. Keep neighbors next to each other, because that is where the speed comes from.
- `finish.cpp` cleans the light and casts the shadows.
- `rt.cpp` and `comp.cpp` are the slow twins. `build.sh` uses them by itself on a computer without AVX-512. `OLDRT=1` in front of a command draws with `rt`.

## Looked at and left out

- **Ready-made noise removers** (OIDN): not steady from one picture to the next, so the wall would crawl.
- **Fewer samples where the picture is calm:** changes the grain from place to place.
- **Blurring the shadow in place of 64 lamp samples:** only exact when the lamp, the object and the wall are flat and parallel. Ours aren't.
- **A graphics card made of software:** uses the same four cores.

## Read for this

- [Jevans 1992, only redo the rays that crossed a change](https://graphicsinterface.org/wp-content/uploads/gi1992-21.pdf)
- [Lightspeed 2007, keep what the camera hit and redo the light](https://people.csail.mit.edu/jrk/lightspeed/lightspeed_preprint.pdf)
- [ISPC, how much many-at-a-time sums help](https://ispc.github.io/perf.html)
- [Soler and Sillion 1998, soft shadows by blurring](https://www.graphicon.ru/oldgr/library/siggraph/98/papers/soler/soler.pdf)
- [Open Image Denoise](https://www.openimagedenoise.org/documentation.html)
