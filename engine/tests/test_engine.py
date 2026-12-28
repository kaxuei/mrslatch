"""Run with the engine's own Python:  v/bin/python tests/test_engine.py     (Windows: v\\Scripts\\python tests\\test_engine.py)
Checks the helpers in a second, then a whole episode without drawing it: nobody's skin sticks out of a sleeve, wrists bend like wrists."""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)
sys.path[:0] = [HERE]
import numpy as np
from PIL import Image, ImageDraw

import core as k
import make
from sound import SR, Sound

bad = []


def check(name, ok, more=''):
    print(('ok    ' if ok else 'FAIL  ') + name + (f'  ({more})' if more else ''), flush=True)
    if not ok:
        bad.append(name)


# movement
v = [k.leap(i / 100, 1, .8) for i in range(400)]
check('leap pulls back before it goes', min(v) < -.03)
check('leap goes past the mark and settles', max(v) > 1.02 and abs(v[-1] - 1) < .001)
check('leap never jumps', max(abs(b - a) for a, b in zip(v, v[1:])) < .06)
body = lambda t: k.smooth((t - 1) / .4)
v = [k.trail(body, i / 100) for i in range(500)]
check('loose things swing after the body stops', max(abs(x) for x in v[145:200]) > .05)
check('and come to rest', abs(v[-1]) < .001)
# light
p = Image.new('RGB', (108, 192), (30, 30, 30))
ImageDraw.Draw(p).ellipse([40, 80, 70, 110], fill=(250, 250, 250))
check('the brightest place is found', make.brightest(p, (.5, .5))[0] > .95 and make.brightest(p, (.5, .05))[0] < .4)
# sound
s = Sound(4.)
s.hum(0, 4, .3)
s.quiet(2, 2.5)
os.makedirs('work', exist_ok=True)
x = np.abs(s.save('work/test.wav')).max(1)
os.remove('work/test.wav')
check('quiet means quiet', x[int(2.12 * SR):int(2.47 * SR)].max() < .001 and x[int(1 * SR):int(1.5 * SR)].max() > .05)

# a whole episode
name = sys.argv[1] if len(sys.argv) > 1 else 'vending'
import argparse
import importlib

import bpy
t0 = time.time()
e = importlib.import_module('episodes.' + name)
if hasattr(e, 'prepare'):
    e.prepare(f'work/{name}')
k.start('preview', True)
W = e.build(f'work/{name}')
who = W.get('who')
worst, out, when = 0, 0, 0
if who:
    for o in bpy.data.objects:                               # only the hands and the arms matter here
        for m in o.modifiers:
            if m.type != 'ARMATURE' or o not in (who.hand, who.left):
                m.show_viewport = False
    links = {o: np.array([x.vertices[:] for x in o.data.edges]) for o in (who.hand, who.left)}
    for i in range(int(e.LENGTH * 8)):
        t = i / 8 + .03
        e.pose(t, W)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for side, hand in (('R', who.hand), ('L', who.left)):
            worst = max(worst, who.wrist(side))
            fore = who.arms[side][1]
            h = hand.evaluated_get(dg)
            co = np.array([v.co[:] for v in h.data.vertices])
            m = np.array(fore.matrix_world.inverted() @ hand.matrix_world)
            q = co @ m[:3, :3].T + m[:3, 3]
            cuff = -who.FORE - .0265                          # where the cuff ends, seen from the elbow
            far, z = np.hypot(q[:, 0] - .002, q[:, 1] + .0035), q[:, 2]
            a, b = links[hand].T                              # skin goes through a cuff where a line of it starts inside and ends outside
            deep = (z[a] > cuff + .008) & (z[b] > cuff + .008) & (z[a] < cuff + .038) & (z[b] < cuff + .038)
            cross = deep & (np.minimum(far[a], far[b]) < .031) & (np.maximum(far[a], far[b]) > .034)
            if cross.sum() > out:
                out, when = int(cross.sum()), t
    check('wrists bend like wrists', worst <= 78, f'at most {worst:.0f} degrees')
    check('no skin through the cuffs', out == 0, f'{out} places at {when:.2f} s' if out else f'{int(e.LENGTH * 8)} moments')
print(f'{name}: {time.time() - t0:.0f} s')
sys.exit(1 if bad else 0)
