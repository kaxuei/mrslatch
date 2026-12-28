# The engine

It turns one story file into one finished phone video, with sound. It runs on your own PC, costs nothing, and works without the internet after the install.

**Not tested yet on Windows or on an NVIDIA card.** It was built and tested on a Linux computer without a graphics card. `INSTALL.bat` ends with a test of your card and tells you how long a video will take.

## On Windows

1. Double-click `INSTALL.bat`, once. It puts everything in this folder (about 2 GB) and changes nothing else on your PC.
2. Double-click `MAKE.bat`. Pick a story, then 1 (quick look), 2 (small moving preview) or 3 (full size).
3. Your video is in `out/`.

If you close it halfway, start it again: it goes on where it stopped.

## The same by hand

```
v/bin/python make.py check                    which card it found, and how long a video takes
v/bin/python make.py sheet vending            40 moments on one page, plus the light check
v/bin/python make.py look vending 3.8 12.5    big pictures of those seconds
v/bin/python make.py preview vending          the whole thing, small
v/bin/python make.py final vending            full size, ready to post
v/bin/python tests/test_engine.py             the tests, about 10 seconds
```

On Windows, write `v\Scripts\python` instead of `v/bin/python`.

## Decide this before frame one

| | Rule | In the engine |
| --- | --- | --- |
| Movement | Pull back, go, pass the mark, settle. Loose things keep moving after the body stops | `core.leap`, `core.trail`, `Person.hang` |
| Light | One bright place in each picture, and it is the thing that matters | lamps with their own `track` in `LIGHTS`, checked by `make.py sheet` through `eye()` |
| Camera | Know where it starts, where it ends and why it moves. Sharp on what matters | `gaze` and `focus` in the story file |
| Sound | Every big move has a sound. One moment, before the biggest one, has none | `sounds()` and `Sound.quiet` |

## What is where

| File | What it does |
| --- | --- |
| `episodes/vending.py` | The first story. Copy it to start a new one |
| `parts.py` | Surfaces, bags full of air, cloth, and the person: `Person`, `reach_to`, `wrist`, `hold`, `stand`, `hang` |
| `core.py` | Speed settings, shapes, lamps, movement, your eyes |
| `sound.py` | Every sound, made from scratch |
| `assets.py` | Fetches the real places and surfaces |
| `make.py` | The commands, the light check and the last test before you post |

`assets/`, `work/`, `out/`, `tools/` and `v/` are made on your computer and are not in the repository.

## Whose work is in it

- Places and surfaces: [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com), both CC0.
- Human shapes: Blender Studio's Human Base Meshes, CC0.
- Letters: Archivo, Titan One and Lilita One from Google Fonts (SIL Open Font License), and TeX Gyre Adventor (GUST Font License). All are free to use in videos that earn money.
- The brands on the packets are made up.
