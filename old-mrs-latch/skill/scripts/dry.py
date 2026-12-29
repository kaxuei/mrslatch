"""Run every moment of a story without drawing the room, to find mistakes in minutes, not after half an hour of filming.
python3 dry.py ep8 [step in seconds, .5]"""
import sys
import traceback

import project

project.enter()
if len(sys.argv) < 2:
    sys.exit(__doc__)
m = project.story(sys.argv[1])
step = float(sys.argv[2]) if len(sys.argv) > 2 else .5
import numpy as np

bad = {}
n = 0
for i, S in enumerate(m.SC):
    for t in np.arange(m.CUT[i] + .05, m.CUT[i + 1] - .01, step):
        n += 1
        try:
            S.pose(t)
            S.draw(S.state(t))
            m.page(t)
        except Exception as e:
            f = [x for x in traceback.extract_tb(e.__traceback__) if x.filename.endswith(m.__name__ + '.py')]
            bad.setdefault((i + 1, f[-1].lineno if f else 0, type(e).__name__, str(e)[:110]), round(float(t), 2))
for (i, line, kind, msg), t in bad.items():
    print(f'scene {i}, second {t}, line {line}: {kind}: {msg}')
print('moments', n, 'problems', len(bad))
sys.exit(1 if bad else 0)
