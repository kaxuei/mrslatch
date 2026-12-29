# What every new film must have

The user's rule from December 29, 2026: every video looks good and is better than the last one, no bare scenes, and nothing that was improved before gets lost.
Go through this list on the small version, before anybody sees it. Compare it with the film before it, side by side.

## Places
- Something to discover in every third of the picture: signs with a joke, things people left there, wear, dirt, plants.
- At least one thing from an earlier film, and one hint at a later one.
- Something moves that nobody is acting with: smoke, leaves, birds, washing, a sign, a curtain.
- Three depths: something blurred close to the camera, the place, something far away in the haze.
- Its own colors and its own time of day.
- Things that stand side by side differ in shape, color and lettering. Ten police cars are five kinds of car.
- The inside of a thing is finished too: floor, seats, dials, what people left there.

## Light
- Every light has a lamp you can see, with a glow around it. Lamps keep their color.
- A light edge on people. A dark line where things touch the ground. Wet or shiny floors mirror the scene.
- One clear bright spot where you should look.
- You can see who sits in a car or behind a window: a small lamp only for people (`people=True`).
- Trees come from `trees.py`, never as flat pictures pushed through each other.
- Down the road there is always something: shops on both sides, a tower, lit windows. No gaps in a row of houses, and a row across the end.
- The camera shows whoever is talking. If the line comes from a car, start with the car in the middle.
- Fire, sparks and explosions come from `fire.py` and light what stands near them.

## People
- Far away: flat game sprites with a clear face (version 3). Close: the detailed model. The main character's face never changes.
- Everybody looks different: body, age, hair, hat, clothes, shoes. Everybody holds something or does something.
- Faces change with each thing that happens. Eyes look at what matters. They blink and breathe.
- Moves have a wind-up, go a little too far and come back. Coat and hair follow later.
- Poses come from `acting.py`: arms as angles, the weight on one leg, hips and shoulders tilted against each other. `Act` draws the way from one pose to the next, so nobody snaps.
- Held things hang on the hand (`held={'bag': ('R', ...)}`). Run `tests/test_body.py`, then look at every pose on a sheet before building the scenes.
- Feet stand on the ground, a jump lands. Long cloth hangs from what holds it and then lies on the ground, never stiff in the air.
- What touches must be seen touching. Ask the pose where its hand is (`hand(pose, side)` in `episodes/open_wide.py`) and put the thing there, never by eye. A held thing needs its handle at that spot, and fingers around it.
- Whatever saves the day stands in the picture long before it is needed: the umbrella in its mug, the rope with its loop. Then: take it, run, swing, hit, hold. Five poses, not one pose five times.
- Nothing of the same color hangs behind the spot where it happens.
- Take a place from an older film, and hide everybody that film left there. The night of film 7 showed a body without a head, because film 1 keeps somebody behind that window.
- Nobody and nothing stands in one picture twice. Look at the crowd person by person, the police too, and at bins, hydrants, boxes on the walls.
- A thing must read as what it is at first look, small, on a phone. A crown has a zigzag you can see the sky through.
- An arm belongs to a body. Whoever is seen from the front is one whole figure, shoulder to fingertips. The loose hand (`Eyes.hand`) is only for shots through your own eyes, and its cut-off end never shows.
- Two hands, two legs, nothing goes through anything. Nobody pops in, and whoever leaves is seen leaving.

## Camera, time, sound, words
- The camera always moves for a reason. From the side, then through your eyes.
- Its own music, not one of the last film's pieces. It starts, stops and changes with the story, it steps back for every word, and it is gone just before a scare.
- No dead air: `tests/test_films.py` finds every stretch longer than .9 seconds. Rooms and streets can be heard, and everything that moves makes its own real sound.
- Hands keep what they hold from one shot to the next, and a thing that broke stays broken (film 7: the red umbrella is on the drill, so the old lady brings hers). Look at every cut: last picture before, first picture after (`$B tests/cuts.py <film> <pictures> <sheet>`).
- Nothing appears in a hand or leaves it on its own. `$B tests/held.py <film>` lists every moment where that happens, with the second. For each line say where the thing comes from: they reach for it and take it (film 5: cake from the table; film 8: both hands in the burger), somebody hands it over (film 11: the umbrella), or it falls and stays there (film 4: the money bag; film 5: the card; film 10: the mug).
- Whoever comes or goes is seen doing it. `$B tests/pops.py <film>` finds everybody who blinks in or out, or jumps, inside the picture. It found the police of film 9, who ran in and vanished right behind you, and you, who sat on the tower's hand without ever getting there.
- Everything on the screen makes sense to somebody who has never seen another film of ours.
- A beat without music before each surprise and after each important line. Only blows and escapes are fast. Blows shake and slow down time.
- Something happens outside the story too: traffic on the other side, somebody waving, a bird that is faster than you.
- One clear real sound for each thing you see. Voices with feeling, echo of the place.
- Fat white and gold words, each line under 8 words, never over a face.
- The last picture leads back into the first.
- Look at the edges of every picture and through every window: no end of a painting, no cut head, no blank wall.
- A hand that pulls, pushes or takes something is on it, in the picture where it happens.
