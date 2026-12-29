# Building the pictures

Start from `assets/film.py.txt`: copy it to `engine/episodes/<film>.py`. It runs as it is: one street, one shot, you. `episodes/five_minutes.py` is the newest and fullest example: 20 shots, a crowd, puddles that mirror another truth.

## Numbers that hold everywhere

- 1 unit is 1 metre. x goes right, y goes away from the camera, z goes up. One pixel of the world is `P` = 12 mm.
- The picture is upright, 9:16. From the side the camera stands at about y -7.4, height 1.3, with a lens of 38 to 78.
- People change 12 times a second (`step(t)`), the film has 24 pictures a second, and things and camera move in all of them.
- The painted ground of the street begins at y -5.2. Nearer to the camera there is nothing, so keep it out of the picture or lay your own.
- `level('lamp', k)` multiplies the lamp's own power. A lamp built with power 0 stays dark forever: build it with 1 and give `level` the watts.
- `show(pose, x, z, y, left=, roll=)`: z comes before y. A positive roll turns to the right.
- Street (`town.Town`): cars drive at y 0, the pavement begins at `KERB` 1.12, the middle line is at `MID` -1.22, the crossing at x `ZEBRA` 4.8.

## A place

| Part | For |
| --- | --- |
| `more()` | Pictures that need an empty scene: `cutouts.sprites(tag, make, poses, P)` for people, `cutouts.cut('football', size=.22, pixel=P)` for real CC0 objects from Poly Haven. They load by themselves |
| `build()` | Everything that stands there, the lamps, `Actor`s |
| one method for each shot, with `t` | Seconds since the shot began. It puts everybody where they are. Nothing may depend on the picture before, because four programs film different parts |

- `Skin(w, h, seed)` is a picture in world pixels: `.c` color, `.a` shape, `.glow`, `.rough`. `s.tone(brightness, palette, grain)` paints with few colors.
- `slab(name, skin, at, thick, turn)` cuts it out with real thickness. `at` is the middle of its foot. `turn=90` faces right.
- `Part(name, loft([...]), paint)` for round low-poly things.
- `props.py`, `town.py`, `trees.py`, `cars.py`, `fire.py` hold about 100 finished things. Look there before you build one: signs, shop fronts, plants, bins, birds, washing, umbrellas, phones, trolleys, posters.
- Things that stand side by side differ in shape, color and lettering. Lettering carries a joke that fits the story.

## People

- `folk.Person(name, skin=, hair=, locks=, top=, coat=, body={...}, hat=, glasses=, ...)`. Everybody differs in body, age, hair, clothes and shoes. `town.people()` and `robbing_the_bank.CAST` hold those who already live here. Use them again as passers-by.
- Poses come from `acting.py`: `stand(1 or -1)`, `sit()`, `drive()`, and changes on top: `stand(1, yaw=-20, lean=8, L=arm(60, 20, 100), rc='fist')`. `yaw` 0 looks at the camera, 80 to the right, -80 to the left.
- Faces: `folk.feel('panic', 'grit')`, 25 feelings in `folk.FEEL`. A face changes with each thing that happens.
- Held things: `held={'bag': ('R', (x, y, z), tilt, turn)}` hangs on that hand.
- `Act(poses, (0, 'wait'), (1.5, 'jump', 3), ...)` plays them. The third value is how many pictures the way takes. `'walk*10', 1.2` is a cycle of 10 pictures, 1.2 rounds a second. `'pass_'` is a pose with mouths (`pass_ah`, `pass_ee`, ...), and `.at(t, said('line'))` moves the lips.
- `alive(poses, ...)` lets those who wait breathe and shift their weight.
- `company.py` is the tool box since film 8: `maker` (person with clothes and things), `each` (one talking pose, four mouths), `cycle` (walking, running), `many` and `Twin` (crowds that share their pictures), `Line` and `rope`, `hand(pose, side)` (where a hand is), `halo`, `breathe`.
- Crowds: `townsfolk.py` holds nine more people of the town, `townsfolk.mourning(k)` dresses them in black. Nobody may stand in one picture twice.
- Who sits: `acting.seated(top=, floor=, tall=, yaw=)`. Add `SEATED` and `tall_of` to the film file, and the film to `FILMS` in `tests/test_body.py`. It measures hips, thighs and feet against the seat.
- A held thing keeps facing the camera with `turn` = minus the yaw of the pose.
- Poses made from hand positions (`L=(x, y, z)`) need their four mouths made by hand from `company.TALK`. `each` would give them elbows that stick out.
- Close by: build `folk.Person` itself in the place and call `self.act(person, pose, face, seat)` (see `Cabin` in the driving test).

## Light

- `self.lamp(name, at, to, size, energy, color, people=False)`. Up to .2 it is a point lamp. Bigger, it is a surface that needs a target, or it shines straight down. `people=True` lights only people, for faces that would drown.
- Each lamp belongs to something you can see. `self.halo` gives the glow around it.
- `self.rims(...)` is the light edge on people, `self.follow(x, y)` moves it with whoever matters.
- `colors` and `mood` on the place set its own colors and how deep the shadows are. Every place has its own time of day.
- Fire: `fire.flames`, `fire.blast`, `fire.Sparks`, shown with `fire.Flip` (`tests/looks/burning.py` shows all of them). Its light flickers with `fire.flicker` and falls on what stands near.

## Camera

`self.look(at, to, lens, stop, roll=, focus=, shake=, t=t)`

- Know where it starts, where it ends, and why it moves. From the side for actions, through your own eyes for what you feel.
- It moves all the time, a little. `SM(t / 4)` starts and ends softly.
- Something blurred stands close to the camera, and something hazy far behind.
- A blow: three to six hundredths of `shake` that die away, and a slower clock (`PACE`).
- Look at every shot's first and last moment. That is where edges, cut-off heads and hidden faces turn up.

## Darkness

`town.fade(things, off, grey, tone, dark)` changes the paint itself. For a house that goes dark and comes back, make a second set with its own paint (`dimmed()` in `dont_swipe.py`) and switch between the two.

## Before stop 2

`$B look.py <film> sheet.png 0 end 40 --size 270x480 --cols 8`. Then the critical moments big: `--size 1080x1920 --cols 2`.
