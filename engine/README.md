# The engine

It turns one story file into one finished phone video: pictures, words and sound. It costs nothing and works without the internet after the first film.

It was built on a Linux computer with 4 cores and no graphics card. The Windows version was tested with the real Windows Blender in an emulator (Wine), **not yet on a real Windows PC or with an NVIDIA card**. `../HANDOFF.md`, section 5, says exactly what was checked.

## Make a film

```
B=v/bin/python                                                      on Windows: v\Scripts\python
$B people.py driving_test sheet.png                                 everybody in all their poses, on one sheet
$B tests/test_moments.py driving_test                               does every moment work? One minute, nothing is drawn
$B look.py driving_test sheet.png chase:.5 zebra:2.1                single moments, or: 0 end 24
$B soundtrack.py episodes/driving_test.py                           the sound, after a change to cues()
$B film.py driving_test sharp                                       small moving version
$B film.py driving_test best                                        full size, ready to post
$B tune.py                                                          once: finds the fastest way to film on this computer
$B tests/run_all.py                                                 all tests
$B tests/compare.py before after sheet.png                          is it still the same picture?
```

If it stops halfway, start it again: it goes on where it stopped. The video lands in `out/`.

On Windows: double-click `INSTALL.bat` once (about 3 GB in this folder, nothing else changes), then `MAKE.bat`, and pick a film and what to do.

## Write a film

Copy `.claude/skills/bad-coat-day/assets/film.py.txt` to `episodes/<name>.py`. It runs as it is. The skill's `references/` explain story, scenes and sound. `BETTER.md` lists everything that was approved: use all of it.

## How it works

People are real 3D bodies with few faces and a drawn pixel skin. From the side they become game sprites: flat pixel pictures that still know their shape, so every lamp in the scene lights them properly. The world is flat pixel pieces with real thickness, standing at different depths.

| File | What it does |
| --- | --- |
| `pixel.py` | Pixel pictures (`Skin`), few-color painting, 3D parts with square pixels (`Part`), flat pieces with thickness (`slab`), glow |
| `folk.py` | A person from numbers: face, hair, clothes, any pose, `walk(0..1)` and `run(0..1)` |
| `cutouts.py` | Turns free CC0 objects from Poly Haven, and our own people, into flat pixel pictures (`cut`, `sprites`). `FINE` is the size of one pixel of a person, `FLAT` how flat the light of the room falls on them: big pixels and flat light look 2D, small pixels look 3D |
| `acting.py` | Poses (`stand`, `sit`, `seated`, `drive`) and the way from one to the next (`Act`), breathing (`alive`) |
| `company.py` | What every film needs: people with their things, talking poses, crowds, ropes, where a hand is, glows |
| `townsfolk.py` | Nine more people for crowds, also dressed for a funeral |
| `town.py` | The evening street: seven shops, the bank, lamps, signs, birds, traffic, and the people who live there |
| `trees.py` | Trees with a trunk, branches and clumps of leaves that move in the wind. `python -c "import trees; trees.pictures(1, 'rust')"` draws one |
| `cars.py` | Ten cars of five kinds, inside and out: `KINDS`, `SHAPES`, `Car` |
| `props.py` | Small things: umbrellas, phones, trolleys, posters |
| `fire.py` | Flames, explosions and sparks, and the light they throw. Fireworks (`Rocket`) and words written with them (`SkyWord`). `tests/looks/burning.py` shows them all |
| `voice.py`, `cut_voices.py` | Puts the voices into their rooms, and cuts a new recording into lines |
| `look.py` | Draws single moments of a film on one sheet |
| `people.py` | Everybody of a film on one sheet, in all poses |
| `tune.py` | Films a small piece in several ways, once, and keeps the fastest one for this computer |
| `menu.py` | What `MAKE.bat` opens |
| `ready/` | The cut-out objects of all films, so that nothing has to be downloaded |
| `real_sfx/` | The mixer that puts recordings on their moments (MIT, see its README) |
| `music.py` | The music under a film: what plays when, how it ends, and how it steps back for words. The pieces are in `music/` |
| `spare.py` | How many programs still fit into the memory. A running film comes first, so `look.py`, `people.py` and `tests/test_moments.py` wait until it is done |
| `tests/looks/home.py` | The dinner seen through the window, with your own eyes |
| `tests/looks/street.py` | The street in the rain: walk, stop, your eyes, the burst, the chase |
| `tests/looks/street_sound.py` | Its sound |
| `tests/looks/cast.py` | Seven people of the next films in the bank hall: bodies, hats, hands, 25 feelings (`folk.FEEL`) and moves (`folk.move`) |
| `tests/test_pixel.py` | Checks sizes, steps and feet in a few seconds |

### The films

`python film.py already_home preview` makes a whole film: pictures, words, sound. `full` is full size for a computer without a graphics card (few rounds of light, steadied with the light before: `light.calm`), `final` is full size with more light and wants a card. `best` picks between the two. On Windows, MAKE.bat asks what you want.

| File | What it does |
| --- | --- |
| `episodes/already_home.py` | You get home late, and you're already inside |
| `episodes/wrong_suitcase.py` | Two red bags look the same. One is full of money, the other one is yours |
| `episodes/robbing_the_bank.py` | You pull down your mask, and so has everybody else |
| `episodes/driving_test.py` | Your getaway car is a driving school. The fullest example of a film file |
| `stage.py` | What every place needs: lamps, fog, rain, loose bits, people who move, the camera. `python stage.py episodes/x.py out.png 270 480 8 3.5 7.2` draws single moments |
| `surface.py` | Paints every surface itself, the way a game does, at full size for every picture. About half a second each |
| `light.py` | Lets Blender draw only the light, at a third of the size and only when somebody moves, cleans it, adds the shadows where things touch (`touch`) and the character of the place (`mood`: how deep the shadows are and how much color the lamps have; each place can set its own), lays it on the painted surfaces with one light for each whole square, then the blur of the lens and the film's colors. In between, the light follows the things it fell on |
| `between.py` | Where the camera and everybody are, whether new light is needed, and the rain. Each film leaves a `film.log` that says how often light was drawn |
| `paint.py` | Painted metal, polished tiles, pixel writing on signs and screens |
| `soundtrack.py` | Makes a film's finished sound from its `cues()`: which sound sits on which moment. A film can give each place its own echo: `ROOMS = {'Lobby': 'stone', 'Vault': 'metal'}`. It uses `real_sfx/`. The result is kept in `sfx/` |
| `sfx/` | The finished sound of each film |
| `real_sound.py` | An older, simpler way to add recordings. The street test still uses it |
| `sounds/` | About 100 public-domain recordings (CC0) from FSD50K, the Freesound team's dataset, and about 45 sounds computed by [Earshot](https://github.com/Leonxlnx/earshot), which learned them from public-domain recordings. `CREDITS.csv` says where each one is from |
| `cut_sounds.py` | How the recordings were cut. Only needed to change them |
| `finish.py` | Joins pictures, word cards and sound into a phone-ready video |
| `film.py` | All of it in one command |
| `tests/run_all.py` | All tests, side by side. `quick` leaves out the walk through every film |
| `tests/compare.py` | Compares pictures from before and after a change to the engine |
| `tests/test_port.py` | What must be the same on Windows and Linux |
| `tests/test_sound.py` | Checks the echo of each place (`voice.ROOMS`) and that a phone can play the low blows |
| `tests/test_crew.py` | The film programs: one place each, and nobody's pictures get lost |
| `tests/test_moments.py` | Sets up every moment of a film, so that no program stops halfway |
| `tests/held.py` | Every moment where a thing enters or leaves a hand. Each needs a reason you can see |
| `tests/pops.py` | Who or what appears, vanishes or jumps in the middle of a shot, inside the picture. Run it before every filming, about 4 minutes |
| `tests/cuts.py` | The last picture before and the first picture after every cut, on one sheet |
| `tests/test_body.py` | Checks every pose: how far elbows and wrists bend, and whether hands reach what they hold |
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

## Whose work is in it

- Places and surfaces: [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com), both CC0.
- Human shapes: Blender Studio's Human Base Meshes, CC0.
- Letters: Archivo, Titan One and Lilita One from Google Fonts (SIL Open Font License), and TeX Gyre Adventor (GUST Font License). All are free to use in videos that earn money.
- The brands on the packets are made up.

## The first test: a vending machine

An older look, fully 3D, kept because it still runs.

### By hand

```
v/bin/python make.py check                    which card it found, and how long a video takes
v/bin/python make.py sheet vending            40 moments on one page, plus the light check
v/bin/python make.py look vending 3.8 12.5    big pictures of those seconds
v/bin/python make.py preview vending          the whole thing, small
v/bin/python make.py final vending            full size, ready to post
v/bin/python tests/test_engine.py             the tests, about 10 seconds
```

On Windows, write `v\Scripts\python` instead of `v/bin/python`.

### Decide this before frame one

| | Rule | In the engine |
| --- | --- | --- |
| Movement | Pull back, go, pass the mark, settle. Loose things keep moving after the body stops | `core.leap`, `core.trail`, `Person.hang` |
| Light | One bright place in each picture, and it is the thing that matters | lamps with their own `track` in `LIGHTS`, checked by `make.py sheet` through `eye()` |
| Camera | Know where it starts, where it ends and why it moves. Sharp on what matters | `gaze` and `focus` in the story file |
| Sound | Every big move has a sound. One moment, before the biggest one, has none | `sounds()` and `Sound.quiet` |

### What is where

| File | What it does |
| --- | --- |
| `episodes/vending.py` | The first story. Copy it to start a new one |
| `parts.py` | Surfaces, bags full of air, cloth, and the person: `Person`, `reach_to`, `wrist`, `hold`, `stand`, `hang` |
| `core.py` | Speed settings, shapes, lamps, movement, your eyes |
| `sound.py` | Every sound, made from scratch |
| `assets.py` | Fetches the real places and surfaces |
| `make.py` | The commands, the light check and the last test before you post |

`assets/`, `work/`, `out/`, `tools/` and `v/` are made on your computer and are not in the repository.
