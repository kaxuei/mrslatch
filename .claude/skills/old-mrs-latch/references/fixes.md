# What has gone wrong before, and the cure

| You see | Why | Do this |
| --- | --- | --- |
| A change in `draw.cpp` does nothing | Saved drawings don't notice that the program changed | `sh build.sh`. The tools here throw old drawings away by themselves. If you run `epN.py stills` yourself, clear that story's files in your `BUFDIR`, or raise its number in `VER` |
| A pale ghost of an object that has moved | Light was borrowed from a drawing where it stood elsewhere | If the object was swapped, use a whole number in the pose. If it only moved, `nearby()` in `eng6.py` already fills the spot |
| Thin dark spikes on the table beside a body | The body reaches past `lo` or `hi` in `settle` | `lo=-2.4`, or `hi=9` on the right |
| A ledge where a body meets its object | The lamp rests on the other side in that part | Give `settle` the side: `L=-1.2` or `L=1.2` |
| A person vanishes in front of a door or wall | Dark on dark | `halo(P,F,person)`. The wall must be in P, not in B |
| Black and white stripes on a turned object | Its shape comes from a steep height map | Build it from real shapes |
| A dark smudge on a stack of paper | The sheets lie too close and cut through each other | .0125 apart, and `o.seed=9` for flat sheets |
| Lettering in the wrong style | A font is missing, and another one is used without a word | `setup.py check` names it |
| Words hard to read | They lie on the bare wall, on fine lines, or behind an object | Move them onto a shadow, use `quiet`, or move the object |
| A flat dark strip across the wall | People stand on one shared block | Give each body its own outline, and don't build on `mass()` or a bar at height `G` |
| A helper stops during filming | Memory ran out | `film_full.py` tries again with fewer helpers. Run one film at a time, and clear your own folders in `/dev/shm` |
| "No space left on device" | Saved drawings fill the disk or the memory | Delete the drawings you made in `buf/` and `/dev/shm`. Finished films and story files stay |
| Her voice is higher in one piece | The piece was too long, or an unlucky take | Pieces of 20 seconds, and record that one again |
| Few people stay after the first seconds | The film opens on a still picture | `opening.py`. Start inside a swing with `OPEN`, and give the first object a small movement |
| The first words lie on the bare wall | They come before the opening shadow is wide | Their "on" time is .15, not -1 |
| A strip of horizontal lines at the left or right edge | The camera slides past the picture | `scenes.md`, "Edges": less sideways, or start further in |
| Her voice is less than 15 dB above the rest in every line | The place is too loud | `bed_of(...,.005)`. The number is its real loudness, not a factor |
| A sound comes too early or too late | It was placed by its start | `hit()` places its loudest moment. For a row such as three knocks use `start=True` |
| `KeyError: no sound "..."` | The name is not in the box | The message lists all names. `sfx.py make` adds one |
| earshot or Openverse can't be reached | The cloud computer blocks package installs or the site | Use the box. The person can allow them on claude.ai under Settings, Capabilities, and a new chat picks it up |
| `quality.py` fails "small figures" | Figures under a quarter of the frame | Raise `u`, or show fewer people closer |

## How fast it should be

On a 4-core cloud computer: tables alone 10 seconds, 7 small pictures 10 seconds, small film 5 to 10 minutes, sitting 2 about 10 minutes for each video, full film 20 to 30 minutes. If it takes much longer, check that `./draw` exists. Without AVX-512 the slow program does the work, and the pictures are just as good. `SPEED.md` explains the rest. Speed never comes from fewer samples, smaller frames or skipped checks.
