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

## The new look: pixel people in a flat world (December 28, 2026, being tested)

People are real 3D bodies with few faces and a drawn pixel skin. From the side they become game sprites: flat pixel pictures that still know their shape, so every lamp in the scene lights them properly. The world is flat pixel pieces with real thickness, standing at different depths.

| File | What it does |
| --- | --- |
| `pixel.py` | Pixel pictures (`Skin`), few-color painting, 3D parts with square pixels (`Part`), flat pieces with thickness (`slab`), glow |
| `folk.py` | A person from numbers: face, hair, clothes, any pose, `walk(0..1)` and `run(0..1)` |
| `cutouts.py` | Turns free CC0 objects from Poly Haven, and our own people, into flat pixel pictures (`cut`, `sprites`). `FINE` is the size of one pixel of a person, `FLAT` how flat the light of the room falls on them: big pixels and flat light look 2D, small pixels look 3D |
| `tests/looks/home.py` | The dinner seen through the window, with your own eyes |
| `tests/looks/street.py` | The street in the rain: walk, stop, your eyes, the burst, the chase |
| `tests/looks/street_sound.py` | Its sound |
| `tests/looks/cast.py` | Seven people of the next films in the bank hall: bodies, hats, hands, 25 feelings (`folk.FEEL`) and moves (`folk.move`) |
| `tests/test_pixel.py` | Checks sizes, steps and feet in a few seconds |

Both looks are places of the first film. To draw one moment: `python stage.py episodes/already_home.py out.png 432 768 12 8.6`.

### The three films (December 28, 2026)

`python film.py already_home preview` makes a whole film: pictures, words, sound. `full` is full size for a computer without a graphics card (few rounds of light, steadied with the light before: `light.calm`), `final` is full size with more light and wants a card. On Windows, MAKE.bat asks which one you want.

| File | What it does |
| --- | --- |
| `episodes/already_home.py` | You get home late, and you're already inside |
| `episodes/wrong_suitcase.py` | Two red bags look the same. One is full of money, the other one is yours |
| `episodes/robbing_the_bank.py` | You pull down your mask, and so has everybody else |
| `stage.py` | What every place needs: lamps, fog, rain, loose bits, people who move, the camera. `python stage.py episodes/x.py out.png 270 480 8 3.5 7.2` draws single moments |
| `surface.py` | Paints every surface itself, the way a game does, at full size for every picture. About half a second each |
| `light.py` | Lets Blender draw only the light, at a third of the size and only when somebody moves, cleans it, adds the shadows where things touch (`touch`) and the character of the place (`mood`: how deep the shadows are and how much color the lamps have; each place can set its own), lays it on the painted surfaces with one light for each whole square, then the blur of the lens and the film's colors. In between, the light follows the things it fell on |
| `between.py` | Where the camera and everybody are, whether new light is needed, and the rain. Each film leaves a `film.log` that says how often light was drawn |
| `paint.py` | Painted metal, polished tiles, pixel writing on signs and screens |
| `soundtrack.py` | Makes a film's finished sound from its `cues()`: which sound sits on which moment. A film can give each place its own echo: `ROOMS = {'Lobby': 'stone', 'Vault': 'metal'}`. Needs the Real SFX skill once (`REAL_SFX` = its folder). The result is kept in `sfx/`, so your PC doesn't need it |
| `sfx/` | The finished sound of each film |
| `real_sound.py` | An older, simpler way to add recordings. The street test still uses it |
| `sounds/` | About 100 public-domain recordings (CC0) from FSD50K, the Freesound team's dataset, and about 45 sounds computed by [Earshot](https://github.com/Leonxlnx/earshot), which learned them from public-domain recordings. `CREDITS.csv` says where each one is from |
| `cut_sounds.py` | How the recordings were cut. Only needed to change them |
| `finish.py` | Joins pictures, word cards and sound into a phone-ready video |
| `film.py` | All of it in one command |
| `tests/test_sound.py` | Checks the echo of each place (`voice.ROOMS`) and that a phone can play the low blows |
| `tests/test_films.py` | Checks every film for gaps, words that are too long or too short on screen, and sound that cracks |

A film file holds `SHOTS` (from, to, place, moment), `WORDS` (from, to, text, height) and `cues()`: one clear sound for each thing you see, at most three in any half second. The words are Lilita One and the signs are Pixelify Sans, both under the SIL Open Font License (`fonts/`). The last of two rows is gold: put the important words there.

### How the look is made (remaster, December 28, 2026)

| What you see | Where |
| --- | --- |
| A thin line of light around people | `cutouts.edged` |
| Coats and hair that swing, blinking, breathing | `cloth` and `hair` in `folk.Person.pose`, `folk.swing`, `stage.breath` |
| Hits: a short freeze, one stretched picture, a flash | the film's clock, `Actor(..., fast={'kick': (1, 0)})`, `self.burst` |
| Wet ground that mirrors the lamps | `street.ground` |
| Every place has its own colors | `colors = (shadow, middle, light, how strong)` on a place |
| Lamps that keep their color, light and mist in steps | `pixel.deep`, `stage.shine` |

Two things to keep: one pixel outside is 12 mm, everywhere. The light tree is off in the street, because that is almost twice as fast there and looks the same. When you move the points of a thing by hand, call `pixel.stamp`, or the engine thinks nothing changed.

The pictures in `brand/` were drawn before the remaster, at commit 28c9e36.
