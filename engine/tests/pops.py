"""Who or what appears, vanishes or jumps in the middle of a shot, inside the picture. Goes through a film twelve times a second without drawing anything.
Not every line is a mistake: somebody may come out from behind a door, and smoke comes and goes. Look at each one (look.py): you must see where they come from, or how they leave.
python tests/pops.py <film> [shot ...]      people first, then things"""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np
from mathutils import Vector as V

import pace
import pixel

SMALL = .07                                                     # of the height of the picture: smaller things are dust
FAST = {'who': 1.8, 'thing': 1.8}                               # metres in a twelfth of a second; nobody runs that fast


def seen(o, eyes, turned):
    """How tall it is in the picture, or 0 if it is outside."""
    b = [V(q) for q in o.bound_box]
    lo, hi = min(q.z for q in b), max(q.z for q in b)
    wide = [min(q.x for q in b), max(q.x for q in b)]
    at = [o.matrix_world @ V((x, 0, z)) for x in (wide[0], sum(wide) / 2, wide[1]) for z in (lo, (lo + hi) / 2, hi)]
    h = 18 / eyes.data.lens
    p = [turned @ (q - eyes.location) for q in at]
    if min(-q.z for q in p) < .05:
        return 0
    p = [(q.x / -q.z / h / (9 / 16), q.y / -q.z / h) for q in p]
    (a, b), (c, d) = ((min(q[i] for q in p), max(q[i] for q in p)) for i in (0, 1))
    if (min(b, 1) - max(a, -1)) / max(b - a, 1e-6) < .2 or (min(d, 1) - max(c, -1)) / max(d - c, 1e-6) < .1:
        return 0                                                # only a sliver of it is in the picture
    return max(max(y for _, y in p) - min(y for _, y in p), (max(x for x, _ in p) - min(x for x, _ in p)) * 9 / 16) / 2


DUST = 'gust', 'dust', 'smoke', 'ember', 'heat', 'spark', 'pop', 'snow', 'rain', 'sky', 'ray', 'glow', 'ring', 'fire', 'flame', 'bird', 'paper', 'grit', 'flash', 'splash', 'bubble', 'confetti', 'puff', 'plume', 'light', 'shine'      # comes and goes by itself


def walk(name, only):
    film, out = __import__(name), []
    clock = getattr(film, 'PACE', None)
    for place in dict.fromkeys(q[2] for q in film.SHOTS):
        shots = [q for q in film.SHOTS if q[2] is place and (not only or q[3] in only)]
        if not shots:
            continue
        pixel.STAMP.clear()
        pace.NOW[0] = None
        room = place(90, 160, 1)
        for a, b, _, what in shots:
            old = None
            for i in range(math.ceil(a * 24 - 1e-4), math.ceil(b * 24 - 1e-4), 2):
                t = i / 24
                pace.NOW[0], room.burst, room.bent = t, 0., []
                u = clock.picture(t) - clock.picture(a) if clock else t - a
                getattr(room, what)(u)
                bpy.context.view_layer.update()
                turned = room.eyes.rotation_euler.to_matrix().transposed()
                now = {}
                for o in bpy.data.objects:
                    if o.type == 'MESH' and not o.hide_render and o.location.z > -8 and not o.name.startswith(DUST):
                        now[('who', o['who']) if 'who' in o else ('thing', o.name)] = (seen(o, room.eyes, turned), o.matrix_world.translation.copy(), o.name)
                if old is not None:
                    base = lambda k: (k[0], k[1].split('.')[0].rstrip('0123456789'))
                    new, went = ([(base(k), a[k][1]) for k in a.keys() - b.keys()] for a, b in ((now, old), (old, now)))
                    flip = lambda k, at, others: k[0] == 'thing' and any(n == base(k) and (at - w).length < 1.2 for n, w in others)      # a bird that beats its wings is two things that take turns
                    for k in now.keys() | old.keys():
                        p, q = old.get(k), now.get(k)
                        if p is None and q[0] > SMALL and not flip(k, q[1], went):
                            out.append((t, what, u, k, 'appears', q))
                        elif q is None and p[0] > SMALL and not flip(k, p[1], new):
                            out.append((t, what, u, k, 'vanishes', p))
                        elif p and q and max(p[0], q[0]) > SMALL and min(p[0], q[0]) > 0 and (p[1] - q[1]).length > FAST[k[0]]:
                            out.append((t, what, u, k, f'jumps {(p[1] - q[1]).length:.1f} m', q))
                old = now
    return out


if __name__ == '__main__':
    got = walk(sys.argv[1], sys.argv[2:])
    for kind, title in (('who', 'PEOPLE'), ('thing', 'THINGS')):
        q = sorted((e for e in got if e[3][0] == kind), key=lambda e: (e[1], e[2]))
        print(f'{title}: {len(q)}')
        for t, what, u, (_, n), how, (size, at, full) in sorted(q, key=lambda e: e[0]):
            print(f'  {t:5.1f} s  {what}:{u:.2f}  {n} {how}   {100 * size:.0f} % of the picture, at {at.x:.1f} {at.y:.1f} {at.z:.1f}   ({full})')
