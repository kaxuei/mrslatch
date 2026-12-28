"""Checks the pixel people and the flat pieces in a few seconds, without filming: v/bin/python tests/test_pixel.py"""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)
sys.path[:0] = [HERE]
import bpy
import cv2
import numpy as np

import between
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
# clothes swing, the shoulders do not
r = [np.array([v.co[:] for v in (p.pose(cloth=(b, 0)), p.parts['coat'].o)[1].data.vertices]) for b in (0., .1)]
move = np.abs(r[1] - r[0]).max(1)
check('the hem swings and the shoulders stay', move[r[0][:, 2] < .75].max() > .08 and move[r[0][:, 2] > 1.05].max() < 1e-4)
# streaks: the person stays where it was, the colors only trail behind
t = cutouts.smear(s, 1, 0, 10)
check('streaks trail behind and cover nothing of the person', t.a[:, 10:-10][s.a].all() and t.a[:, :10].any() and not t.a[:, -10:].any())
# pictures worked out from the one before
S = bpy.context.scene
S.render.resolution_x, S.render.resolution_y = 90, 160
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
S.collection.objects.link(cam)
cam.location, cam.rotation_euler, S.camera = (.04, -.6, .05), (np.pi / 2, 0, 0), cam
cam.data.sensor_fit = 'VERTICAL'
old = between.View(S)
yy, xx = np.mgrid[0:160, 0:90].astype(np.float32)
where = np.stack([(xx - 45) / old.f * .6 + .04, 0 * xx, (80 - yy) / old.f * .6 + .05, 0 * xx + S.objects.find('t') + 1], 2)
a = np.random.default_rng(1).integers(0, 255, (160, 90, 3), np.uint8)
q, Z, guess = between.between((a, where, old), old)
check('nothing moved, nothing changed', np.abs(q.astype(int) - a).max() <= 1 and guess == 0)
cam.location.x += 6 * .6 / old.f                               # six pixels to the right
new = between.View(S)
q, Z, guess = between.between((a, where, old), new)
check('the camera moves and the picture moves with it', np.abs(q[:, :80].astype(int) - a[:, 6:86]).mean() < 2 and .05 < guess < .08, f'guessed {guess:.1%}')
check('nobody moved: no new picture', not between.must_draw(old, new, 2))
pixel.stamp('t', 5.)
check('somebody changed: a new picture', between.must_draw(old, between.View(S), 2))
# a flat person turned sideways
k = pixel.Skin(9, 12, 1)
k.c[:], k.a[:], k.n = (.1, .3, .3), True, None
o = pixel.slab('thinside', cutouts.edged(k), (0, 0, 0), .02)
u = np.array([d.uv[:] for d in o.data.uv_layers[0].data])
side = np.repeat([abs(q.normal.x) > .9 for q in o.data.polygons], 4)
col = np.floor(u[side][:, 0] * 9).astype(int)
check('the thin side of a flat person does not glow', k.glow[0].max() > .2 and k.glow[6, col].max() == 0, f'columns {sorted(set(col.tolist()))}')
# colors of a place
skin = np.full((4, 4, 3), (.42, .55, .78), np.float32)         # blue green red
wall = np.full((4, 4, 3), (.55, .52, .50), np.float32)
g = [pixel.grade(q, '03191c', '2c8078', 'e6fff2', .24)[0, 0] for q in (skin, wall)]
check('a teal place does not turn skin green', g[0][2] - g[0][1] > .16, f'red minus green {g[0][2] - g[0][1]:.2f}, was .23')
check('the wall still gets the color of the place', g[1][2] - g[1][1] < -.05, f'red minus green {g[1][2] - g[1][1]:.2f}')
# the glow
lit = np.zeros((960, 540, 3), np.float32)
lit[400:440, 250:300] = (.6, .9, 1.)
hot, slow = np.clip(lit.max(2, keepdims=True) - .7, 0, 1) / .3 * lit, lit.copy()
for size, w in ((3, .5), (10, .3), (30, .2)):
    slow += cv2.GaussianBlur(hot, (0, 0), size) * w * .9
check('the quick glow is the same glow', np.abs(pixel.bloom(lit, .45, .7) - np.clip(slow, 0, 1)).max() * 255 < 2.5, f'{np.abs(pixel.bloom(lit, .45, .7) - np.clip(slow, 0, 1)).max() * 255:.1f} of 255 apart')
# light from the picture before
flat = np.full((160, 90, 3), 100, np.uint8)
pixel.STAMP.clear()
v = between.View(S)
spots = (flat + cv2.GaussianBlur(np.random.default_rng(3).normal(0, 60, flat.shape).astype(np.float32), (0, 0), 6)).clip(0, 255).astype(np.uint8)
one = between.steady(spots, where, v, (flat, where, v))
check('blotches of light calm down where nobody moved', np.abs(one.astype(int) - 100)[20:-20, 20:-20].mean() < .55 * np.abs(spots.astype(int) - 100)[20:-20, 20:-20].mean())
check('a lamp that goes on is seen at once', (between.steady(flat + 100, where, v, (flat, where, v)) == 200).all())
pixel.stamp('t', 6.)
check('somebody who moved keeps nothing of the old picture', (between.steady(spots, where, between.View(S), (flat, where, v)) == spots).all())
sky = dict(at=np.array([[.05, .9, .05]]), long=np.array([.05]), lean=0, hits=np.zeros((0, 3)), when=np.zeros(0))
grey = np.full((160, 90, 3), 60, np.uint8)
check('rain falls in front of things, never through them', (between.rain(grey.copy(), Z * 0 + 9, new, sky) != grey).any() and (between.rain(grey.copy(), Z * 0 + 1, new, sky) == grey).all())
print('\n' + ('ALL GOOD' if not bad else f'{len(bad)} FAILED: ' + ', '.join(bad)))
sys.exit(bool(bad))
