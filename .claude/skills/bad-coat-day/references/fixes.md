# What has gone wrong before, and the cure

| You see | Why | Do this |
| --- | --- | --- |
| A film stops halfway, `KeyError` or `must be real number, not complex` | One moment can't be set up. Often picture 0, or a pose that somebody else reaches in another number of pictures | `$B tests/test_moments.py <film>` before filming. A power like `u ** 1.15` needs `max(u, 0)` |
| Three programs film instead of four | One crashed, the others went on | `grep Traceback out/<film>_*/film.log`. Stop, fix, start again: finished pictures stay |
| Every person is drawn again, 2 minutes | `folk.py` changed, or the part of `cutouts.py` that draws people, or a pose did | Normal. Never change those two while a film runs |
| People in a car are black | A lamp bigger than .2 without a target shines straight down | Size .12, so it is a point lamp, and more energy |
| A light seems to come from nowhere | No lamp to be seen | Put the lamp in the picture, with a glow |
| A white hole where a sign or a lamp is | It glows more than 1, and is cut off there | Lower `glow`, darker colors. A sign in front of the camera: `learner(.62)` |
| Fire is white, not orange | Filmed too bright | Keep `glare` low. Color comes from being dark |
| A strip covers something on the front of a car | The side of the body sticks out | Move the front piece outward by .045 |
| Two flying things overlap | Too close in time | .78 s apart is enough for cars |
| The inside of a place is empty or grey | Only the shell was built | Floor, seats, dashboard, things on it, a thing that swings |
| An arm bends like rubber, a hand goes through a thing | Angles by guess | `arm(fwd, out, bend, inn, pro, wr)`, `held={...}`, then `test_body.py`. A wrist bends 62 degrees at most |
| Somebody snaps from one pose to the next | No way between them | `Act` with the number of pictures as the third value, 3 for a jump, 6 to 8 for a turn |
| A kick looks odd | A bent leg and no hold | Straight leg, held for two pictures, body leaning back |
| A mirror shows hair instead of eyes | Big hair moves the face down in the picture | Cut lower for that person |
| The camera ends behind something blurred | It moves past seats or hands | Hide your own hands after they have done their work, and end between the seats |
| A far-away face can't be read | Eyes get one pixel | The far version draws only a dark pupil (`far=True`). Keep it |
| A tree or a bush looks like a cut-out, with straight edges | Flat pictures pushed through each other | Model it once, then turn it into layered pictures: `trees.py` shows how |
| Eyes in a mirror are a smear | They were cut out of a big face | Paint them: `in_mirror` in the driving test |
| Things pop into the picture | They start inside the frame | Start outside, or behind something |
| The words flash past | The line is short and the shot ends | Longer shot, or start the line earlier. `tests/test_films.py` finds it |
| Voices too loud against the place | Two places in one shot | `ROOMS`, one name for each place |
| Someone hugs or hangs with legs in the air | The pose was made for a jump and then held | Leap, then a planted pose: `hop` ends on the ground. Look at the feet in `look.py` |
| A scarf, rope or flag stands in the air | One flat picture, turned as a whole | Cut it into short pieces: they hang from the hand, and the rest lies on the ground (`Knit` in `episodes/driving_test.py`) |
| `PermissionError` on Windows | Two programs want the same file | `pixel.patient` for reading, `pixel.settle` for saving |
| The computer kills a program | Four film programs take about 10 GB of 16 | `film.py` gives its pictures to the others and goes on. `look.py`, `people.py` and `test_moments.py` refuse to start beside a film (`spare.py`): write the next film's file meanwhile. Never read the whole chat log into memory |
| Somebody has grey hands or a grey shirt on small pictures | The first pose of a person picks the colors for all of them, and it showed the back | Put the pose that faces the camera first in the list of poses (`late_funeral.py` sorts them) |
| A pitch-black figure stands in the middle of the picture and covers everything | All poses of somebody lie on top of each other at the zero point: the copies of a crowd were never put into the scene, or never hidden | `Twin` in `late_funeral.py`: link the copy to the scene, and the one the others copy never comes out itself |
| Somebody seen close by suddenly wears a white mask on their hair | A loop showed all of their parts again, the pushed-up mask too | `for k, q in who.parts.items(): q.o.hide_render = k == 'mask'` |
| The same scene is lit differently from one run to the next | A lamp was moved in one scene and never put back. Each program draws other scenes | Put every lamp you move back in `clear()` |
| A face is hidden in the wildest pose | The body turns one way, the head the other, and the hair flies in front | Try five or six versions of the pose side by side and keep the one with the readable face |
| A sign or a card cannot be read close by | It was painted with as few pixels as far away | A second, finer picture for the close view: `card(4)` in `late_funeral.py` |
| The street goes dark when a car drives off | `view(x)` moves the sun and the sky with the car | Give `view()` the place of whoever stays: `min(X, 3.0)` |
| Somebody carried on a back seems to stand behind it | Their legs are hidden behind the carrier | Show the near leg a second time in front: `near_leg` in `driving_test.py`, for the poses in between too |
| `'float' object is not iterable` in a move between two poses | `lc='flat'` is a number, the other hand shapes are lists | `lc=0.` in place of `'flat'` |
| A pale, empty wall between two shops | A gap in a copied row of houses, with the sky behind | Look down the road from inside: every row needs a house in every place (`BAD LAWYERS` in `town.py`) |
| `No space left on device` | Old pictures in `out/` | Delete the folders of films you have handed over. Keep the mp4 files |
| A tool in a hand jumps around when the hand turns | The thing turns round the foot of its picture, not round the spot the hand holds | `tool(name, picture, grip, pixel)` in `open_wide.py`: the grip pixel is its zero point. Real size, fingers round it |
| Somebody seems to grab beside the rope, or hits beside the thing | Placed by eye | `hand(pose, side)` in `open_wide.py` says where the hand is. Put the thing there, and work out its length from the two ends |
| A rescue comes from nowhere | Rope, tool and way were never shown | They stand in the picture from the first shot of that place. Then: see the danger, take the tool, run, swing, hit, hold. One pose for each step |
| Sparks hide what happens | Too many, too bright, too long | 30 to 40 small ones, a third of a second, and look at the touching point in single pictures |
| Somebody sits in the air | `show()` puts the feet at that height, not the seat | Seat height is hips minus .08. Compare it with the top of the step or chair in the code, then zoom in |
| A body without a head, or a stranger, in a place from an older film | That place keeps its own people, shadows and hands | List them and hide them in your class: `Night.gone` in `open_wide.py` |
| A mirror, a photo or a screen gives the surprise away | It shows the surprise from the first picture on | Two pictures: empty glass before and after, the surprise only in its moment |
| Somebody holds a thing or wears clothes you already changed | The engine keeps drawn poses, and nobody told it | `return cutouts.known(make, clothes, things)` at the end of `person()` |
| A head is missing behind a small window | The person stands too high for the hole | Lower them until the face is in it. Look at every window of every shot |
| A blank block behind the scene, with a straight edge | The painted ground, sky or street ends there, often because it drifts with the time | Let it sway (`sin`) instead of drift, or move it along with the camera |
| Dark was asked for, and the picture comes out grey | The engine lifts a picture that has no lamp in it | Leave one very weak lamp (energy about 2 percent), and put out everything that glows: windows, doors, street lamps |
| Somebody seen through a side window looks squashed | A person is a flat picture. It is turned too far from the camera | `turn` between half and all of the angle to the camera |
| White lines or clouds cross a face indoors | Wind and clouds in front of the cut-away wall | Outside things stay behind the wall in an indoor shot |
| A zigzag or a hole shows up as a filled shape | A `Part` ignores see-through paint | Build the shape itself: the crown in `floor_is_lava.py`. `slab` does cut real holes where `s.a` is False |
| A shot stops with "not callable" or shows nothing | The shot has the same name as something set in `build()` | Give one of them an underscore: `town_` |
| `hide_render expected True/False` | A number from numpy | `float()` around `np.clip`, `bool()` around the comparison |
| "Error opening sfx/<film>.ogg" in the tests | The sound was never mixed | `$B soundtrack.py episodes/<film>.py` first |
| Hair comes through a hat | Big curls under a cap | Another cut under the hat, or no hat |
| People hold on to nothing | Placed by eye | `cling()` in `dont_swipe.py`: from the hand in the pose to the pole |
| Your own hand looks like a stump, or the thumb is on the wrong side | In `reach()` the fifth value is where the palm looks, not the back of the hand | Right hand on the front of a sheet: palm `(.05, .95, -.20)`, fingers `(-.72, .15, .66)`, bends .20 to .40. `thumb` in `five_minutes.py` shows it |
| Something appears in a hand after a cut | The next shot starts with a pose that holds nothing | Give the first poses of the next shot the same `held`, and take it out of the hand of whoever gave it |
| A thing pops into a hand, or out of it, in the middle of a shot | `held` changes from one pose to the next, and nothing shows why | `tests/held.py <film>` finds them all. Then: a pose that reaches for it, or a loose `slab` that falls from `hand(pose)` in the same twelfth of a second (`notyet` in `late_funeral.py`, `again` in `driving_test.py`) |
| Somebody in a crowd blinks out in the middle of the picture | Their place becomes `None` at a border that was outside the picture with an older camera | `tests/pops.py <film>`. Move the border, or let them arrive only when the shot ends (`thief` in `ran_past.py`) |
| A whole place is black or `Collection has been removed` | Somebody is drawn (`cutouts.sprites`) after the place was built, and drawing empties the scene | Draw everybody in `more()`, never in `build()` |
| Sparks and lights turn white | They glow too strongly, so their color burns out | Glow 2 or less for colored light, 3 for the hottest core |
| An arm floats beside a person | The loose hand of `Eyes` next to somebody seen from the front | One whole live figure: `folk.Person` with `hands=` for the arm that reaches and `arms=` for the other (`Glass` in `dont_swipe.py`). Bring the body closer if the arm does not reach |
| The cut-off end of your own arm shows in the picture | The arm comes from below or behind while the camera looks down | Let it come in from the side: `frm=(.37, -.27, -.13)` in `reach`. Look at the first, middle and last moment of the shot |
| A scarf blows forward when somebody runs | It hangs in front of the chest and the chest leans | `Blown` in `dont_swipe.py` |
| A check says BAD but the program ends with 0 | It printed without failing | A test has to end with `sys.exit(1)` |

## How fast it is

4 cores, no graphics card, measured December 28 and 29, 2026: 8 moments at 432 x 768 take 45 seconds, all people of a film 2 minutes, every moment without drawing 1 minute. The person asked for about 30 minutes for a finished film. Write the real time of each film into the table in `next_nine.md`, and don't quote times for their own computer: the engine has never been run there.
