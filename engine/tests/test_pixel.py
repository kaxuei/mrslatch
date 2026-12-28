"""Checks the pixel people and the flat pieces in a few seconds, without filming: v/bin/python tests/test_pixel.py"""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)
sys.path[:0] = [HERE]
import bpy
import numpy as np

import cutouts
import folk
import pixel

bad = []


def check(name, ok, more=''):
    print(('ok    ' if ok else 'FAIL  ') + name + (f'  ({more})' if more else ''), flush=True)
    if not ok:
        bad.append(name)


bpy.ops.wm.read_factory_settings(use_empty=True)
# a flat piece: one closed shell, the right size, standing on its foot
s = pixel.Skin(9, 12, 1)
s.a[:] = False
s.a[2:, 3:7] = True
s.a[5:8, 1:9] = True
o = pixel.slab('t', s, (0, 0, 0), .02, pixel=.01)
v = np.array([p.co[:] for p in o.data.vertices])
check('a flat piece has the size of its picture', np.allclose(np.ptp(v, 0), (.08, .02, .10), atol=1e-5), str(np.ptp(v, 0).round(3)))
check('it stands on the ground', abs(v[:, 2].min()) < 1e-6)
area = sum(p.area for p in o.data.polygons if abs(p.normal.y) > .9)
check('front and back cover every pixel once', abs(area - 2 * s.a.sum() * 1e-4) < 1e-6)
check('its front looks at the camera', all(p.normal.y < 0 for p in o.data.polygons if abs(p.normal.y) > .9 and p.center.y < .001))
# few colors
c = np.random.default_rng(1).random((40, 40, 3))
q = cutouts.few_colors(c, np.ones((40, 40), bool), 12)
check('a picture really comes down to a few colors', len(np.unique(q.reshape(-1, 3), axis=0)) <= 12)
# people: feet on the ground, no jumps between two pictures of a step
p = folk.Person('t')
for name, way, n, reach in (('walk', folk.walk, 10, .20), ('run', folk.run, 8, .36)):
    low, gaps, last = [], [], None
    for i in range(n * 2 + 1):
        p.pose(**way(i / n / 2))
        f = {k: np.array([v.co[:] for v in p.parts[k].o.data.vertices]) for k in ('soleL', 'soleR')}
        low.append(min(x[:, 2].min() for x in f.values()))
        mid = np.array([f['soleL'].mean(0), f['soleR'].mean(0)])
        if last is not None:
            gaps.append(np.abs(mid - last).max())
        last = mid
    check(f'{name}: no foot goes into the ground', min(low) > -.03, f'lowest {min(low):.3f} m')
    check(f'{name}: feet never jump', max(gaps) < reach, f'biggest step between pictures {max(gaps):.2f} m')
a, b = (np.array([v.co[:] for v in (p.pose(**folk.run(x)), p.parts['soleL'].o)[1].data.vertices]) for x in (0., 1.))
check('the run is a perfect circle', np.abs(a - b).max() < 1e-4)
print('\n' + ('ALL GOOD' if not bad else f'{len(bad)} FAILED: ' + ', '.join(bad)))
sys.exit(bool(bad))
