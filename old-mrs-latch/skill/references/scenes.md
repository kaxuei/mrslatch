# Drawing the tables and the shadows

## Contents

1. How a story file works
2. Where things are on the wall
3. The four layers
4. Shadow people
5. Words
6. The opening, lamp swings and the ending
7. Close-ups
8. New real objects
9. Before you call a scene finished

## 1. How a story file works

`new_episode.py` gives you a small one that runs, with the new opening. For staging, copy the pattern of `ep8.py` (red) or `ep7.py` (blue), but not their first seconds. `reel6.py` does the filming and works out which drawings it needs.

A scene is a class with `id` (the table), `soft`, `cam`, and three parts:

- `pose(t)`: what the **real** things do, as a string of numbers for `draw.cpp`.
- `state(t)`: what the **shadow** does, as a tuple. Same tuple, same drawing, so round every number with `q2`.
- `draw(state)`: draws it and returns `[P,B,F,N],[]`.

Rules that are easy to miss:

- **A whole number in a pose means "another object"** (`3` tickets, not 2). A number with a point means the same object moved (`0.40`). Light is borrowed between neighbors only when the whole numbers match. Get this wrong and you see a ghost of the old object.
- Take times from `on2(t)`. Shadows change on every second frame.
- In `draw`, the state is often called `st`, which hides the stroke function `st()`. The starter keeps it as `sk`.

## 2. Where things are on the wall

The wall runs from x -1.9 to 1.9, but only about -1.72 to 1.72 is safely in the picture. The table line is y = 0 and the top of the picture is about 4.7. One unit is about 250 pixels.

People are drawn in their own small units, about a hundredth of a face, with y going down. `u` is the scale: .0050 for someone in a crowd, .0074 for one large person, .0080 and up for a close one. `f` is 1 for facing right and -1 for left.

## 3. The four layers

| Layer | Made with | Use |
| --- | --- | --- |
| B | `Sh(-.84)` | farthest behind, sharpest |
| P | `Sh()` | the middle |
| F | `Sh(-.36)` | the middle, in the same place as P |
| N | `Sh(-.10)` | nearest and softest. It carries the foot down onto the table |

The layers slide past each other when the lamp swings, which gives the depth. **P and F lie at the same depth, so a gap cut in P fits something drawn in F.** B does not line up with them.

`settle(N,[F],.53,cx,hw,lo=-2.4)` narrows a body down to the foot of its object. `cx` and `hw` are the middle and half width of that foot, and the third number must be .52 or more. Bodies between `lo` and `hi` are narrowed together. Anything outside runs straight down as a thin spike, so use `lo=-2.4` when a body reaches the left edge.

Drawing words: `solid` adds shadow, `open` lets part of the light through, `hole` lets all of it through, `thin` is for wings, petals and cloth.

Someone in front of a dark thing disappears. Use `halo(P,F,g)` for a person before a wall or door, and `over(F,g)` for something before a dark body. Both draw a thin line of light round it.

## 4. Shadow people

Look at what exists first: `cast8.py` (1860 to 1930), `cast5.py` (1944, school, soldiers), `dress6.py` (1917, the sisters), `dress3.py` (1770 to 1840), `goblin7.py`, `troll6.py` and `gnome6.py`. They show how faces, ears, collars, sleeves and hands are built. Draw **new** people for a new story with these parts, because the same man in two episodes is noticed.

- Give each person one thing you could name from the outline: a hat, a nose, a beard, a tool.
- Humans have no eyes, only the lid line that `eyeless` draws. A monster may have one eye of light.
- Every hand holds something or does something. Idle arms look pinned on. Leave them out instead.
- Put a new person beside the sisters in `reference/1_good_episode1.jpg` at the same size. If it looks weaker, redraw it.

## 5. Words

`fit(['Nobody has','ever answered','this door.'],x=,y=,w=,z=)` makes the words as large as the shadow allows. `w` is how wide the shadow is there and `z` is the largest letter size. Aim for .24 to .33, because smaller is hard to read on a phone.

- The words lie on a dark shadow, never on the bare wall. `quiet(layer,x0,x1,y0,y1)` closes the fine lines behind them.
- Two or three lines, split where she would breathe. Long sentences come in two or three pieces.
- No real object may stand in front of them. Check with `look.py`, not only in the drawing.

## 6. The opening, lamp swings and the ending

**The opening.** `OPEN=.10` starts the film a tenth of a second into a swing, and `wake(a)` lets the first shadow open out of it in a third of a second. The words come at second .15, when the shadow is wide enough to hold them. Before that they would lie on the bare wall. Look at the first second yourself: `look.py ep10 0,0.083,0.167,0.25,0.33,0.5`. The first object should do something too, however small: a page lifts, a flame leans, a lid settles.

`TWIST` names the line where the lie falls. `opening.py` checks that it ends by second 6.5.

**Swings.** `SW` holds the swing times and `SWS` says which scene each belongs to. In the middle of a swing the shadow is squashed thin (`turn` and `squash`), and that is the moment to change it into something else. Put the change at about `SW[i]+.20`.

A state that starts with `'end'` brings in the viewer's own shadow. Its last two numbers are how far away they still are (1 to 0) and their keyhole. Import `you` from `chess6` for a red story and from `ep7` for a blue one, or write one that does something, such as the hand that knocks in `ep8.py`.

## 7. Close-ups

One or two in a video, for the moment the story turns: a finger over a hole, a claw on a trunk, a name on a label. The camera keeps its place and looks through a longer lens, so the lamp and the shadows stay right. The table and the scene need the **same three numbers**: what the camera looks at (x, y) and its angle.

1. In `draw.cpp`, once, right after the line with `auto mid=`:
   `auto close=[&](float x,float y,float f){mid();tgt={x,y,-.70f};fov=f;};`
2. A table of its own for the close-up. Copy the table, give it a new name, and replace `mid();` with `close(-.10f,1.9f,15.f);`. Then `sh build.sh`.
3. In the scene: `id='fstumpC';view=((0,7.4,15.4),(-.10,1.9,-.70),15.)`. The starter already hands `view` to the camera.

27 is the usual angle. 15 makes everything 1.8 times as large and is the closest that has been tried. At 15, letters of size .16 look as large as .29 elsewhere, and the picture is about 1.9 units wide instead of 3.4. Keep the camera calm: `cam=((.45,.95),(-.03,.05),(.02,.05))`.

**Edges.** `cam` is (in, sideways, up), each from start to end. Moving sideways further than about .135 of what it has moved in (.074 at angle 15) slides past the picture, and the last column gets smeared. The House and The Colander had 12 to 17 smeared columns at the start of their scenes. `opening.py` checks it.

## 8. New real objects

They live in `draw.cpp` only. Each has a shape (a distance function), a paint, and a place in a scene.

1. Take the next free type numbers. `grep -o "o.type==[0-9]*" draw.cpp | grep -o "[0-9]*$" | sort -n | tail -1` shows the highest one used.
2. Write the shape beside the others, the paint in `objMat`, and the table as `if(sc=="fname"){ // what the pose numbers mean`. That comment is what `tables.py list` prints. The name must start with `f`.
3. Start a red table with `mid();` and a blue one with `blue();mid();`.
4. `sh build.sh`, then draw it alone with `tables.py`.

- Give each object wear, lettering or a moving part. `props8.py` and `props9.py` show how to paint labels, maps, dials and scratched names.
- Make objects from real shapes. A steep height map gets black and white stripes when it turns.
- Sheets of paper need about .0125 between them, or the lower one pokes through.
- Three to six things on a table: one large, some small ones that belong to the story, and room for the shadow's foot.

## 9. Before you call a scene finished

- Look at it full size and zoom in on hands, faces, hems and joints.
- Look at the frames of every swing: `frames.py film.mp4 sheet.png 3.0-4.0`.
- Cover the words. Is it clear who each person is and what just changed?
- Is there a flat dark strip from edge to edge? Then give the shadow a shape.
- Look at the outermost 20 columns on both sides at the start and the end of each scene.
- Is this the same composition as the scene before? Change near or far, left or right, one or many.
