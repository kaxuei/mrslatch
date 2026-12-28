"""Look test, side view with game sprites, then your own eyes: python tests/looks/street.py out.png width height samples second..."""
import math
import os
import sys
import time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import bpy
import numpy as np
from mathutils import Vector as V
import cutouts
import folk
import pixel
import pace
from home import SEAT, Home, kin, lamp, planks
from props import Holder, tiny_phone
from pixel import BAYER, Skin, pal, slab

A = np.array
P = .012                                                       # one pixel outside: 12 mm
SM = lambda x: max(0., min(1., x)) ** 2 * (3 - 2 * max(0., min(1., x)))
WORRY, SHOCK = dict(brow='worry'), dict(eye='wide', brow='worry', mouth='oh')
FEAR, HOWL = dict(eye='fear', brow='sad', mouth='grit', more=('sweat',)), dict(eye='wide', brow='sad', mouth='scream', more=('sweat',))
# a phone at the ear: where the hand is, where the phone is
EAR = {'R': dict(hand=(-.205, -.055, 1.225), elbow=(-.75, -.25, -.8), point=(.10, .04, 1), palm=(1, 0, 0), phone=((-.168, -.045, 1.245), 90, 0)),
       'L': dict(hand=(.205, -.055, 1.225), elbow=(.75, -.25, -.8), point=(-.10, .04, 1), palm=(-1, 0, 0), phone=((.168, -.045, 1.245), 90, 0))}


def calling(side, **q):
    """The same pose with a phone at one ear."""
    e, q = EAR[side], {k: (dict(v) if isinstance(v, dict) else v) for k, v in q.items()}
    for name, k in (('hands', 'hand'), ('elbows', 'elbow'), ('points', 'point'), ('palms', 'palm')):
        q[name] = {**q.get(name, {}), side: e[k]}
    q['curl'] = {**q.get('curl', {}), side: .5}
    return dict(q, held={'phone': e['phone']})



ARMS = {'L': (.22, -.03, .72), 'R': (-.22, -.03, .72)}
POSES = {
    **{f'walk{i}': (calling('R', yaw=76, **{**folk.walk(i / 10), 'look': -10}), dict(brow='calm', mouth='calm')) for i in range(10)},
    **{f'talk{i}': (calling('R', yaw=74, **{**folk.walk(i / 10), 'look': -18}), dict(brow='up', mouth='ah' if i % 2 else 'ee')) for i in range(10)},
    **{f'run{i}': (dict(yaw=-90, **folk.run(i / 8)), SHOCK) for i in range(8)},
    **{f'rear{i}': (dict(yaw=-90, **{**folk.run(i / 8), 'look': 68, 'nod': 2}), HOWL) for i in range(8)},           # running, eyes on what is behind
    'stop': (calling('R', yaw=92, look=10, nod=-3, hands=ARMS), WORRY),
    'swap': (dict(yaw=112, look=14, nod=16, hands={'L': (.07, -.27, 1.04), 'R': (-.06, -.28, 1.00)}, elbows={'L': (.8, .2, -.7), 'R': (-.8, .2, -.7)}, points={'L': (-.3, -.3, .9), 'R': (.3, -.3, .9)}, curl={'L': .5, 'R': .4},
                  held={'phone': ((0, -.30, 1.05), 8, -14)}), WORRY),
    'turn': (calling('L', yaw=126, look=22, nod=-4, hands=ARMS), WORRY),
    'touch': (calling('L', yaw=140, look=16, lean=8, nod=-4, hands={'R': (-.10, -.40, 1.08)}, elbows={'R': (-.7, .2, -.8)}, points={'R': (0, -.15, 1)},
                      palms={'R': (0, -1, 0)}, curl={'R': .12}, feet={'L': (.08, -.12, 0), 'R': (-.08, .10, 0)}), WORRY),
    'blast0': (dict(at=(-.02, 0, 0), yaw=72, lean=-34, nod=20, hips=.66, hands={'L': (.32, -.46, 1.10), 'R': (-.32, -.42, 1.20)}, curl={'L': .05, 'R': .05}, feet={'L': (.12, -.52, .40), 'R': (-.12, -.40, .16)}, toes={'L': 46, 'R': 30}), SHOCK),
    'blast1': (dict(at=(-.02, 0, .14), yaw=68, lean=-58, nod=34, hips=.60, hands={'L': (.34, -.50, 1.06), 'R': (-.36, -.44, 1.18)}, curl={'L': .05, 'R': .05}, feet={'L': (.14, -.62, .62), 'R': (-.14, -.58, .40)}, toes={'L': 60, 'R': 40}), SHOCK),
    'seat': (dict(at=(-.12, 0, 0), yaw=66, lean=-26, nod=14, hips=.17, hands={'L': (.36, .34, .06), 'R': (-.38, .32, .06)}, curl={'L': .05, 'R': .05}, feet={'L': (.12, -.60, .03), 'R': (-.13, -.46, 0)}, toes={'L': 30, 'R': 0}), SHOCK),
    'low': (dict(yaw=-70, lean=44, nod=-26, hips=.44, hands={'L': (.20, -.42, .20), 'R': (-.24, .16, .70)}, curl={'L': .1, 'R': .6}, feet={'L': (.08, -.20, 0), 'R': (-.08, .26, 0)}, toes={'R': -40}), SHOCK)}


# ---------- pictures drawn in code ----------
def stones(w, h, colors, size, seed, gap=.16):
    s = Skin(w, h, seed)
    r = np.random.default_rng(seed)
    gx, gy = w // size + 3, h // size + 3
    j = r.random((gy, gx, 2)) * .8 + .1
    t = r.random((gy, gx))
    X, Y = s.x / size + 1, s.y / size + 1
    cx, cy = X.astype(int), Y.astype(int)
    best = np.full((h, w), 9.), np.full((h, w), 9.), np.zeros((h, w))
    a, b, k = best
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            ix, iy = np.clip(cx + dx, 0, gx - 1), np.clip(cy + dy, 0, gy - 1)
            d = np.hypot((X - ix - j[iy, ix, 0]) * .8, Y - iy - j[iy, ix, 1])
            near = d < a
            b = np.where(near, a, np.minimum(b, d))
            k = np.where(near, t[iy, ix], k)
            a = np.where(near, d, a)
    edge = b - a
    v = .35 + k * .35 + (edge > .34) * .10 + (s.blotch(5, seed) - .5) * .3 - .45 * (edge < gap)
    s.tone(np.clip(v, 0, 1), colors, .4)
    s.up = np.clip(edge * 2.2, 0, 1)
    s.edge = edge
    return s


SIDING = pal('12203a', '1d3150', '2d4a6c', '446488', '6a8aa8')
GREY = pal('3c4558', '5d6779', '828d9a', 'aab3b8', 'd2d6d4')
WHITE = pal('5b6478', '8f99a8', 'c3cbd0', 'eceee8', 'ffffff')


def facade(w, h, doors):
    s = Skin(w, h, 11)
    row = s.y // 13
    grain = np.random.default_rng(3).random((h, 70))[s.y, (s.x // 13 + row * 9) % 70]
    joint = ((s.x + (row * 97) % 170) % 170) == 0
    v = .50 + (grain - .5) * .20 + (s.blotch(26, 4) - .5) * .30 + (s.blotch(6, 8) - .5) * .12 + .20 * (s.y % 13 == 0) - .40 * (s.y % 13 == 12) - .16 * (s.y % 13 == 11) - .3 * joint
    v -= .30 * np.clip((s.y / h - .72) / .28, 0, 1)
    s.tone(np.clip(v, 0, 1), SIDING, .4)
    s.up = np.where(s.y % 13 >= 11, 0, .35 + (s.y % 13) / 20 + grain * .2)
    bare = (s.blotch(9, 21) * .6 + s.blotch(3, 22) * .4 > .80)
    q = Skin(w, h, 11).tone(np.clip(v, 0, 1), pal('35271f', '5d4433', '87684c'), .4)
    s.c[bare], s.up[bare] = q.c[bare], .1
    base = h - int(.30 / P)
    st = stones(w, h - base, pal('1c2026', '333a42', '515a60', '7b847f'), 22, 5)
    s.c[base:], s.up[base:] = st.c, st.up
    for x0, x1, z0, z1 in doors:
        s.a &= ~((s.x * P > x0) & (s.x * P < x1) & ((h - s.y) * P > z0) & ((h - s.y) * P < z1))
    s.rough[:] = .55
    return s


def shutter(w, h, seed):
    s = Skin(w, h, seed)
    c = pal('3a1015', '661d22', '96322d', 'c1523c')
    b = 7
    inside = (s.x >= b) & (s.x < w - b) & (s.y >= b) & (s.y < h - b) & (abs(s.y - h // 2) > 3)
    v = .55 + (s.blotch(8, seed) - .5) * .3 + np.where(inside, .25 - .16 * (s.y % 6), .12 * (s.x < 2) - .3 * (s.x == w - 1))
    s.tone(np.clip(v, 0, 1), c, .4)
    s.up = np.where(inside, 1 - (s.y % 6) / 6, 1.)
    s.rough[:] = .5
    return s


def door(w, h):
    s = Skin(w, h, 31)
    c = pal('0f2a22', '1a463a', '2c6b55', '4a9473')
    v = .5 + (s.blotch(9, 3) - .5) * .3
    for x0, x1, y0, y1 in ((.14, .46, .38, .62), (.54, .86, .38, .62), (.14, .46, .68, .94), (.54, .86, .68, .94)):
        x, y = s.x / w, s.y / h
        q = (x > x0) & (x < x1) & (y > y0) & (y < y1)
        rim = q & ~((x > x0 + .04) & (x < x1 - .04) & (y > y0 + .02) & (y < y1 - .02))
        v = v - .28 * rim + .1 * (q & ~rim)
    s.tone(np.clip(v, 0, 1), c, .4)
    pane = (s.x / w > .14) & (s.x / w < .86) & (s.y / h > .07) & (s.y / h < .31) & (abs(s.x - w / 2) > 2)
    s.tone(np.clip(.5 + (s.blotch(5, 9) - .5) * .8, 0, 1), pal('7a3a12', 'c97426', 'f4b44e'), .5, pane)
    s.glow[pane] = 1
    knob = np.hypot(s.x - w * .90, s.y - h * .56) < 3.4
    s.c[knob], s.up[knob] = pal('e9b54a')[0], 1
    return s


def shingles(w, h, seed):
    s = Skin(w, h, seed)
    row = s.y // 14
    x = (s.x + (row % 2) * 9) % 18
    k = (s.x + (row % 2) * 9) // 18
    t = np.random.default_rng(seed).random((200, 400))[row % 200, k % 400]
    cut = (s.y % 14) > 13 - np.clip((abs(x - 8.5) - 5) * .9, 0, 5)
    v = .35 + t * .34 + (s.blotch(7, seed) - .5) * .22 + .18 * ((s.y % 14) > 9) - .6 * cut - .3 * (x == 0)
    s.tone(np.clip(v, 0, 1), pal('0f1226', '1c2140', '2d3458', '474f74', '6b7295'), .4)
    s.up = np.where(cut, 0, .3 + (s.y % 14) / 20)
    s.rough[:] = .30
    wave = (s.y > h - 7) & (s.y - (h - 7) > 6 - np.clip((abs(x - 8.5) - 5) * .9, 0, 5))
    s.a &= ~wave
    return s


def ground(w, h):
    s = stones(w, h, pal('151a28', '262d3e', '3b4356', '566073', '7e8896'), 17, 9, .13)
    grass = s.blotch(34, 5) * .7 + s.blotch(8, 6) * .3 + .35 * np.exp(-((s.y - h * .06) / (h * .05)) ** 2) + .25 * (s.y > h * .82) > .66
    g = Skin(w, h, 6)
    g.tone(np.clip(.4 + (g.blotch(3, 5) - .5) * .9, 0, 1), pal('0b1c1b', '14302a', '22493a', '3a6b4c'), .5)
    s.c[grass], s.up[grass] = g.c[grass], g.r.random((h, w))[grass]
    s.rough[:] = np.where(s.edge < .13, .16, .34)
    s.rough[grass] = .8
    pool = (s.blotch(30, 15) * .75 + s.blotch(9, 17) * .25 > .60) & ~grass
    s.c[pool], s.up[pool], s.rough[pool] = s.c[pool] * .45, .5, .03
    return s


def tufts(w, h, seed, colors, thick=1.):
    """A strip of long grass."""
    s = Skin(w, h, seed)
    s.a[:] = s.y > h - 4
    r = np.random.default_rng(seed)
    v = np.zeros((h, w))
    for _ in range(int(w * .55 * thick)):
        x, top, lean, sh = r.random() * w, r.random() ** 1.6 * h, (r.random() - .5) * 16, r.random()
        for y in range(h - 1, int(h - 1 - top), -1):
            k = (h - y) / max(top, 1)
            i = int(x + lean * k * k)
            if 0 <= i < w:
                s.a[y, i] = True
                v[y, i] = sh * .5 + k * .5
                if k < .5 and i + 1 < w:
                    s.a[y, i + 1], v[y, i + 1] = True, sh * .4 + k * .4
    s.tone(np.clip(v, 0, 1), colors, .3)
    return s


def fence(w, h):
    s = Skin(w, h, 41)
    r = np.random.default_rng(4)
    k, x = s.x // 12, s.x % 12
    drop = (r.random(200) * 7 * (r.random(200) < .4))[k]
    gone = (r.random(200) < .10)[k]
    picket = (x < 8) & (s.y > drop + abs(x - 3.5) * 1.3) & ~gone
    rail = (abs(s.y - h * .30) < 2.6) | (abs(s.y - h * .72) < 2.6)
    v = .55 + (s.blotch(7, 3) - .5) * .4 + (r.random(200)[k] - .5) * .25 - .3 * (x == 7) + .2 * (x == 0) - .35 * (s.y / h > .85) - .25 * (rail & ~picket)
    s.tone(np.clip(v, 0, 1), GREY, .4)
    s.a &= picket | rail
    return s


def tree(w, h, seed, bark, leaves, lean=0., leafy=1.):
    s = Skin(w, h, seed)
    s.a[:] = False
    r = np.random.default_rng(seed)
    v, leaf = np.zeros((h, w)), np.zeros((h, w), bool)

    def grow(x, y, ang, wide, long):
        for i in range(int(long)):
            x, y = x + math.sin(ang), y - math.cos(ang)
            ang += (r.random() - .5) * .16
            k = wide * (1 - .35 * i / long)
            x0, x1, j = int(x - k), int(x + k) + 1, int(y)
            if 0 <= j < h:
                q = np.arange(max(x0, 0), min(x1, w))
                s.a[j, q] = True
                leaf[j, q] = False
                v[j, q] = .75 - .6 * (q - x + k) / (2 * k + .1) + (r.random(len(q)) - .5) * .4
            if wide < 5 and r.random() < .20 * leafy:
                tuft(x, y, 5 + r.random() * 9)
        if wide > 1.2:
            for a in (-.55, .5) if wide > 2.2 else (-.7, .1, .7):
                if r.random() < .92:
                    grow(x, y, ang + a * (.6 + r.random() * .7), wide * .62, long * (.62 + r.random() * .25))
        elif leafy:
            tuft(x, y, 9 + r.random() * 12)

    def tuft(x, y, R):
        X, Y = s.x - x, (s.y - y) * 1.35
        q = np.hypot(X, Y) + (s.r.random((h, w)) - .5) * R * .9 < R
        s.a[q], leaf[q] = True, True
        v[q] = (.55 - (X + 2 * Y)[q] / R * .22 + (s.r.random((h, w))[q] - .5) * .5)
    grow(w * (.5 - lean), h - 1, lean * .9, h * .023 + 4, h * .30)
    s.tone(np.clip(v, 0, 1), bark, .3, s.a & ~leaf)
    s.tone(np.clip(v, 0, 1), leaves, .3, leaf)
    return s


def town(w, h, seed, tone, lit, step=70):
    """Roofs far away, a few windows still lit."""
    s = Skin(w, h, seed)
    r = np.random.default_rng(seed)
    s.a[:] = False
    x = -10
    while x < w:
        n, top, peak = int(step * (.6 + r.random() * .8)), int(h * (.30 + r.random() * .30)), int(step * (.25 + r.random() * .35))
        q = (s.x >= x) & (s.x < x + n)
        roof = top - peak * (1 - abs((s.x - x) / n * 2 - 1))
        s.a |= q & (s.y > roof)
        c = int(x + n * (.2 + r.random() * .6))
        s.a |= (s.x > c) & (s.x < c + 7) & (s.y > top - peak - 6)
        for _ in range(3):
            i, j = int(x + 6 + r.random() * max(1, n - 18)), int(top + 6 + r.random() * h * .3)
            if r.random() < .55:
                p = (s.x >= i) & (s.x < i + 7) & (s.y >= j) & (s.y < j + 10) & (s.x != i + 3) & (s.y != j + 4) & s.a
                s.glow[p] = 1
        x += n + int(r.random() * 14)
    s.tone(np.clip(.5 + (s.blotch(12, seed) - .5) * .5 + .25 * (s.y / h), 0, 1), tone, .4)
    s.c[s.glow > 0] = lit
    return s


# ---------- light you can see ----------
def shine(name, rgb, at, size, power, turn=0., tilt=0., flat=False, steps=9, mask=None):
    """A sheet that only adds light: fog, beams, halos, after-images. rgb: how bright each spot is, 0 to 1."""
    h, w = rgb.shape[:2]
    if steps:
        y, x = np.mgrid[0:h, 0:w]
        rgb = np.floor(rgb * steps + BAYER[y % 4, x % 4].reshape(h, w, *[1] * (rgb.ndim - 2)) * .999) / steps
    im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    k = rgb if rgb.ndim == 3 else np.repeat(rgb[..., None], 3, 2)
    im.pixels.foreach_set(np.concatenate([k, np.ones((h, w, 1))], 2)[::-1].astype(np.float32).ravel())
    im.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    i, e, c, a, o = (t.nodes.new(f'ShaderNode{n}') for n in ('TexImage', 'Emission', 'BsdfTransparent', 'AddShader', 'OutputMaterial'))
    i.image, i.interpolation, i.extension = im, 'Closest' if steps else 'Linear', 'CLIP'
    e.inputs[1].default_value = power
    for x, y in ((i.outputs[0], e.inputs[0]), (e.outputs[0], a.inputs[0]), (c.outputs[0], a.inputs[1]), (a.outputs[0], o.inputs[0])):
        t.links.new(x, y)
    me = bpy.data.meshes.new(name)
    X, Z = size[0] / 2, size[1] / 2
    me.from_pydata([(-X, 0, -Z), (X, 0, -Z), (X, 0, Z), (-X, 0, Z)], [], [(0, 1, 2, 3)])
    me.uv_layers.new().data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler = at, (math.radians(tilt), 0, math.radians(turn))
    ob.visible_shadow = ob.visible_diffuse = False
    ob.visible_glossy = not flat
    return ob


def power(o, v):
    o.active_material.node_tree.nodes['Emission'].inputs[1].default_value = v


def cloud(w, h, seed, color, fade=lambda x, y: 1):
    s = Skin(w, h, seed)
    y, x = np.mgrid[0:h, 0:w]
    v = np.clip(s.blotch(46, seed) * .6 + s.blotch(20, seed + 1) * .3 + s.blotch(8, seed + 2) * .1 - .28, 0, 1) * 1.6
    return np.clip(v * fade(x / w, y / h), 0, 1)[..., None] * A(color)


def flowers(w, h, seed):
    s = tufts(w, h, seed, pal('0f2a1c', '1e4a2e', '37754a', '6aa562'), 1.0)
    r = np.random.default_rng(seed)
    ys, xs = np.nonzero(s.a & (s.y < h * .6))
    for i in r.choice(len(ys), min(len(ys), w // 4), False):
        c = pal(('f2708a', 'ffd25e', 'f4f0e6', 'e2503f')[r.integers(4)])[0]
        for dy, dx in ((0, 0), (0, 1), (1, 0), (1, 1), (-1, 0), (0, -1)):
            y, x = min(max(ys[i] + dy, 0), h - 1), min(max(xs[i] + dx, 0), w - 1)
            s.c[y, x], s.a[y, x] = c * (1 if dy + dx < 1 else .8), True
    return s


class Bits:
    """Many small flat squares that can sit anywhere: rain, sparks, glass, splashes."""
    def __init__(self, name, n, color, glow, rough=.4):
        self.n = n
        me = self.me = bpy.data.meshes.new(name)
        me.from_pydata(np.zeros((n * 4, 3)).tolist(), [], np.arange(n * 4).reshape(-1, 4).tolist())
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (*color, 1), rough
        b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (*color, 1), glow
        me.materials.append(m)
        self.o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.o)
        self.o.visible_shadow = self.o.visible_diffuse = False

    def set(self, at, u, v):
        """at: middles, u and v: half sides, all (n, 3)."""
        q = np.zeros((self.n, 4, 3), np.float32)
        k = min(len(at), self.n)
        q[:k] = np.stack([at - u - v, at + u - v, at + u + v, at - u + v], 1)[:k]
        self.me.vertices.foreach_set('co', q.ravel())
        self.me.update()


def part(s, a, b):
    """Only the columns from a to b (0 to 1) of a picture: one of two boots."""
    i = np.s_[:, int(s.w * a):int(s.w * b)]
    k = np.flatnonzero(s.a[i].any(0))
    y = np.flatnonzero(s.a[i][:, k[0]:k[-1] + 1].any(1))
    q = np.s_[y[0]:y[-1] + 1, int(s.w * a) + k[0]:int(s.w * a) + k[-1] + 1]
    n = Skin(k[-1] + 1 - k[0], y[-1] + 1 - y[0], 1)
    n.c, n.a, n.up = s.c[q], s.a[q], s.up[q]
    n.n = s.n[q] if s.n is not None else None
    return n


def lay(name, s, x, y, z=.004, turn=0., thick=.004):
    """Flat on the ground, seen from above."""
    o = slab(name, s, (0, 0, 0), thick, pixel=P)
    o.rotation_euler, o.location = (math.radians(-90), 0, math.radians(turn)), (x, y, z)
    return o


def caller():
    return Holder('you', things={'phone': slab('phone', tiny_phone(), (0, 0, 0), .014, pixel=P)})


class Street(Home):
    def more(self):
        self.you = cutouts.sprites('you2', caller, POSES, P)
        wrong = dict(eye='pin', mouth='grin', brow='up')
        self.stare = {'mum': kin('mum', 6, 0, **wrong), 'dad': kin('dad', 0, 0, True, **wrong), 'gran': kin('gran', -6, 0, **wrong)}
        self.post = cutouts.cut('street_lamp_01', size=3.3, pixel=P)
        c = lambda n, a=0, b=1, **q: part(cutouts.cut(n, pixel=P, **q), a, b)
        self.yard = {'boots': c('rubber_boots', 0, .5, size=.30), 'small_boots': c('rubber_boots', .5, 1, size=.17), 'hose': c('garden_hose_wall_mounted_01', size=.44), 'can': c('watering_can_metal_01', wide=.34),
                     'hydrant': c('fire_hydrant', 0, .5, size=.60), 'box': c('planter_box_02', wide=.78), 'ball': c('football', .5, 1, size=.20), 'pot': c('potted_plant_02', size=.52), 'bin': c('metal_trash_can', size=.80),
                     'crate': c('plastic_crate_01', wide=.44), 'broom': c('plastic_broom', size=1.25), 'bags': c('compost_bags', wide=1.0), 'bucket': c('wooden_bucket_01', size=.34), 'basket': c('wicker_basket_01', wide=.44), 'lamp': c('industrial_wall_lamp', size=.36)}

    def __init__(self, w, h, spp):
        super().__init__(w, h, spp)
        s = self.s
        s.cycles.denoising_quality, s.cycles.denoising_prefilter = ('HIGH', 'ACCURATE') if spp > 24 else ('FAST', 'FAST')
        s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces, s.cycles.transparent_max_bounces = 4, 2, 2, 16
        inside = set(s.collection.objects)
        self.eye_only = [o for o in inside if o.name.split('.')[0] in ('boards', 'frame', 'sill', 'plant', 'call')] + [p.o for q in (self.me, self.left) for p in q.parts.values()]
        n = lambda m: int(round(m / P))
        x0 = -1.55                                               # where the house starts
        # --- the house ---
        W, H = n(5.2), n(3.0)
        slab('house', facade(W, H, [(-x0 - .33, -x0 + .33, .71, 1.83)]), (x0 + 2.6, 1.02, 0), .06, pixel=P)
        rim = lambda x, y: (x >= 8) & (x < n(.78) - 8) & (y >= 8) & (y < n(1.24) - 8) & ~(abs(y - n(1.24) * .30) < 2.2) & ~(abs(x - n(.78) / 2 + .5) < 1.2)
        slab('rim', planks(n(.78), n(1.24), WHITE, 400, 5, rim, wear=.24), (0, .97, .66), .06, pixel=P)
        slab('ledge', planks(n(.98), n(.07), WHITE, 90, 7, wear=.3), (0, .86, .62), .18, pixel=P)
        for i, x in enumerate((-.60, .60)):
            slab(f'shutter{i}', shutter(n(.36), n(1.22), 5 + i), (x, .965, .67), .04, pixel=P)
        slab('door', door(n(.86), n(1.95)), (1.75, .97, .14), .05, pixel=P)
        slab('step', stones(n(1.3), n(.15), pal('262b31', '474f55', '737c7a', '9ba29a'), 24, 8), (1.75, .60, 0), .4, pixel=P)
        slab('corner', planks(n(.12), H, GREY, 40, 9, wear=.3, along=True), (x0, .98, 0), .06, pixel=P)
        roof = slab('roof', shingles(n(5.7), n(1.75), 4), (x0 + 2.6, .62, 2.86), .05, pixel=P)
        roof.rotation_euler = (math.radians(-38), 0, 0)
        slab('gutter', planks(n(5.7), n(.09), GREY, 120, 12, wear=.35), (x0 + 2.6, .55, 2.80), .08, pixel=P)
        slab('pipe', planks(n(.06), n(2.8), GREY, 60, 14, wear=.4, along=True), (x0 + .22, .92, 0), .06, pixel=P)
        # --- things somebody uses every day ---
        import props
        Y = self.yard
        slab('flowerbox', Y['box'], (0, .80, .34), .16, pixel=P)
        slab('flowers', flowers(n(.74), n(.24), 5), (0, .84, .52), .02, pixel=P)
        slab('flowers2', flowers(n(.70), n(.18), 8), (.02, .77, .50), .02, pixel=P)
        for k, x, y in (('hose', -1.16, .985), ('lamp', -1.16, .97)):
            slab(k, Y[k], (x, y, {'hose': .62, 'lamp': 1.62}[k]), .04, pixel=P)
        slab('boots', Y['boots'], (.62, .58, 0), .10, pixel=P)
        slab('small_boots', Y['small_boots'], (.92, .54, 0), .07, pixel=P)
        slab('can', Y['can'], (-.62, .60, 0), .12, pixel=P)
        slab('bucket', Y['bucket'], (-1.02, .66, 0), .12, pixel=P)
        slab('broom', Y['broom'], (.98, .90, 0), .03, pixel=P).rotation_euler = (0, math.radians(7), 0)
        slab('ball', Y['ball'], (-1.42, .34, 0), .09, pixel=P)
        slab('letterbox', props.letterbox(), (-1.86, .52, 0), .16, pixel=P)
        slab('hydrant', Y['hydrant'], (-3.45, .62, 0), .16, pixel=P)
        slab('pot', Y['pot'], (2.55, .62, 0), .1, pixel=P)
        slab('bin', Y['bin'], (-4.35, .80, 0), .3, pixel=P)
        slab('bags', Y['bags'], (-4.98, .74, 0), .2, pixel=P)
        slab('crate', Y['crate'], (-3.88, .84, 0), .2, pixel=P)
        slab('basket', Y['basket'], (-3.86, .80, Y['crate'].h * P), .1, pixel=P)
        lay('mat', props.mat(), 1.75, .30, .012)
        for i, (x, y, w_, h_) in enumerate(((-1.05, -.62, 1.5, .62), (-3.35, -.30, 1.9, .70), (-2.25, .02, 1.0, .40), (.55, -.85, 1.2, .5), (-5.0, -.55, 1.6, .6))):
            lay(f'puddle{i}', props.puddle(n(w_), n(h_), 3 + i), x, y - h_ / 2, .006 + .001 * i)
        for i, (x, w_, z, sag) in enumerate(((-2.3, 6.4, 3.05, 34), (-4.4, 5.0, 3.35, 22))):
            slab(f'cable{i}', props.cable(n(w_), n(.7), sag, i), (x, .9 + .5 * i, z), .006, pixel=P)
        # --- around it ---
        g = slab('ground', ground(n(12.4), n(5.2)), (0, -3.2, 0), .02, pixel=P, tile=.004)
        g.rotation_euler = (math.radians(-90), 0, 0)
        g.location = (-2.4, -3.2, -.02)
        DARK = pal('0a1716', '10251f', '1a3a2c', '2f5c3f')
        for i, (x, y, w_, h_) in enumerate(((.9, .84, 5.0, .30), (-5.0, 1.3, 7.0, .46), (-2.0, -1.35, 11., .24), (-2.5, -2.35, 11., .34))):
            slab(f'grass{i}', tufts(n(w_), n(h_), 20 + i, DARK, 1.2), (x, y, -.02), .015, pixel=P)
        BARK, LEAF = pal('0e1220', '1b2234', '2f3a4e', '4d5b6c'), pal('0b1b20', '12302f', '1f4a40', '39705a')
        slab('tree', tree(n(5.0), n(5.0), 7, BARK, LEAF, .05), (-2.75, 2.3, 0), .05, pixel=P)
        slab('tree2', tree(n(4.4), n(4.2), 12, BARK, LEAF, -.04), (-5.5, 1.9, 0), .05, pixel=P)
        slab('fence', fence(n(5.4), n(.92)), (-4.45, 1.55, 0), .03, pixel=P)
        slab('post', self.post, (-2.5, .40, 0), .05, pixel=P)
        field = Skin(120, 70, 8)
        field.tone(np.clip(.45 + (field.blotch(9, 3) - .5) * .7 - field.y / 70 * .2, 0, 1), pal('0c1824', '12242f', '1a333d', '27474c'), .6)
        slab('field', field, (-2, 2.0, -.05), .02, pixel=.2).rotation_euler = (math.radians(-90), 0, 0)
        slab('town0', town(n(12), n(3.0), 3, pal('0d1830', '142443', '1d3358'), pal('ffb65a')[0]), (-1, 7.5, 0), .05, pixel=P)
        slab('town1', town(n(18), n(5.0), 5, pal('13243f', '1a3050', '233e62'), pal('e8a65e')[0], 100), (-2, 13, 0), .05, pixel=P)
        sky = Skin(1000, 1000, 3)
        k = sky.y / sky.h
        c = sky.blotch(60, 3) * .6 + sky.blotch(22, 4) * .4
        sky.tone(np.clip(k * .95 + (c - .5) * .42, 0, 1), pal('0b1228', '121d3d', '1d3157', '2f4b75', '4d6c91'), .8)
        moon = np.hypot(sky.x - sky.w * .40, sky.y - sky.h * .30)
        sky.c[moon < 44] = np.where((sky.blotch(9, 8) > .55)[moon < 44][:, None], pal('e6d9b8')[0], pal('fff6dc')[0])
        sky.glow[:] = .75
        sky.glow[moon < 44] = .95
        veil = np.clip((c - .46) * 7, 0, 1)[..., None] * (moon < 44)[..., None] * .75
        sky.c = sky.c * (1 - veil) + pal('2f4b75')[0] * veil
        ring = np.exp(-np.maximum(moon - 44, 0) / 26)[..., None] * (moon >= 44)[..., None]
        sky.c = np.clip(sky.c + ring * A([.20, .19, .15]), 0, 1)
        slab('sky', sky, (-3, 26, -7), .01, pixel=.032)
        # --- you, one flat picture for each pose ---
        self.cast = {k: slab(k, v, (0, 0, 0), .024, pixel=P, sss=0, tile=.0009) for k, v in self.you.items()}
        only = bpy.data.collections.new('you')
        for o in self.cast.values():
            only.objects.link(o)
        # --- light ---
        self.old = {o: o.data.energy for o in s.collection.objects if o.type == 'LIGHT'}
        self.lampc, self.winc = (1, .66, .32), (1, .56, .24)
        self.street = lamp((-2.32, .22, 2.88), None, .06, 34, self.lampc)
        self.spill = lamp((0, .80, 1.35), (0, -1.2, 0), .6, 85, self.winc)
        self.porch = lamp((1.75, .55, 2.25), None, .05, 10, self.lampc)
        self.wall_lamp = lamp((-1.16, .66, 1.74), None, .04, 7, self.lampc)
        self.moon = lamp((-3.5, -3.6, 5.2), (0, .6, .8), 1.6, 150, (.42, .60, 1))
        self.back = lamp((-4.6, 5.0, 4.6), (-.6, 0, 1.0), 1.2, 260, (.45, .64, 1))
        self.edge = lamp((0, -.30, 1.35), None, .05, 1.9, (1, .74, .50))                 # warm edge on you, from the window
        self.cold = lamp((-1.2, -.34, 1.7), None, .05, 1.8, (.50, .70, 1))
        self.face = lamp((-1.2, -2.6, 2.2), (0, 0, 1), .8, 40, (.80, .84, 1))
        for o in (self.edge, self.cold, self.face):
            o.light_linking.receiver_collection = only
        # --- air ---
        y, x = np.mgrid[0:200, 0:200] / 200.
        halo = lambda p: np.clip(1 - np.hypot(x - .5, y - .5) * 2, 0, 1) ** p
        self.halo = shine('halo', halo(2.2)[..., None] * A(self.lampc), (-2.32, .28, 2.95), (2.4, 2.4), .9, flat=True, steps=0)
        self.glow2 = shine('glow2', halo(2.4)[..., None] * A(self.lampc), (-1.16, .80, 1.80), (.9, .9), .5, flat=True, steps=0)
        beam = np.clip(1 - abs(x - .5) * 2 / (.18 + y * .82), 0, 1) ** .8 * (1 - y) ** 1.1 * np.clip(y * 14, 0, 1)
        self.beam = shine('beam', beam[..., None] * A(self.lampc), (-2.32, .34, 1.50), (2.5, 2.9), .42, flat=True, steps=0)
        self.haze = shine('haze', halo(1.5)[..., None] * A(self.winc), (0, .60, 1.25), (2.2, 2.6), .30, flat=True, steps=0)
        self.mist = [shine(f'mist{i}', cloud(n(w_) // 2, n(h_) // 2, 30 + i, c, lambda x, y: np.clip(y * 1.5, 0, 1) * np.clip((1 - y) * 6, 0, 1)), at, (w_, h_), q, flat=True, steps=0)
                     for i, (at, w_, h_, c, q) in enumerate((((-1, 6.2, 1.4), 12, 3.6, (.30, .46, .80), .34), ((-1, 3.2, 1.0), 9, 2.6, (.34, .48, .78), .20), ((0, .10, .42), 7, 1.1, (.55, .52, .56), .10), ((0, -1.7, .38), 6, .9, (.40, .50, .72), .10)))]
        spot = {k: self.kin[k].location.copy() for k in self.kin}
        self.fly = {k: slab(f'fly_{k}', v, spot[k], .018) for k, v in self.stare.items()}
        for o in self.fly.values():
            only.objects.link(o)
        self.spot = spot
        jag = lambda x, y: (x >= 5) & (x < n(.78) - 5) & (y >= 5) & (y < n(1.24) - 5) & ~((abs(y - n(1.24) * .30) < 2.2) & ((x < 14) | (x > n(.78) - 10)))
        self.whole = bpy.data.objects['rim']
        self.broken = slab('broken', planks(n(.78), n(1.24), WHITE, 400, 5, jag, wear=.30), (0, .97, .66), .06, pixel=P)
        r = self.r = np.random.default_rng(5)
        self.rain = Bits('rain', 420, (.62, .74, .95), .45)
        self.drops = r.random((420, 4))
        self.splash = Bits('splash', 240, (.70, .80, .95), .7)
        self.sparks = Bits('sparks', 260, (1, .36, .07), 5)
        self.glass = Bits('glass', 420, (.62, .72, .80), .28, .08)
        self.wood = Bits('wood', 120, pal('b9c2c6')[0].tolist(), 0, .6)
        g = lambda n, *a: np.stack([r.normal(m, d, n) for m, d in a], 1)
        self.gp = np.stack([r.uniform(-.30, .30, 420), np.full(420, .93), r.uniform(.76, 1.80, 420)], 1)
        self.gv = g(420, (-.5, 1.3), (-2.6, 1.5), (1.0, 1.5)) + (self.gp - A([0, .93, 1.2])) * A([4, 0, 2.4])
        self.gs, self.ga, self.gw = r.integers(1, 5, (420, 2)) * P * .5, r.uniform(0, 7, 420), r.normal(0, 11, 420)
        self.wp = np.stack([r.uniform(-.34, .34, 120), np.full(120, .92), r.uniform(.72, 1.84, 120)], 1)
        self.wv = g(120, (-.7, 1.6), (-2.2, 1.2), (1.4, 1.5))
        self.sp, self.sv = np.tile([0, .8, 1.3], (150, 1)) + r.normal(0, .12, (150, 3)), g(150, (-.8, 2.4), (-1.6, 1.6), (1.8, 2.0))
        self.lp, self.lv = np.tile([-2.32, .22, 2.86], (110, 1)) + r.normal(0, .05, (110, 3)), g(110, (0, 1.7), (-.6, 1.0), (.7, 1.5))
        blur = lambda k, c: shine(f'ghost_{k}', np.kron(self.you[k].a.astype(float), np.ones((1, 1)))[..., None] * A(c), (0, 0, 0), (self.you[k].a.shape[1] * P, self.you[k].a.shape[0] * P), .5, flat=True, steps=0)
        self.ghosts = {k: blur(k, (1, .26, .05)) for k in self.you if k[:3] in ('run', 'bla', 'sea', 'low')}
        self.base = {o: o.data.energy for o in (self.street, self.spill, self.porch, self.wall_lamp, self.moon, self.back, self.edge, self.cold, self.face)}
        self.side_only = [o for o in s.collection.objects if o not in inside]
        s.world.color = (.022, .034, .068)
        s.cycles.use_light_tree = False                         # nearly twice as fast here, and the picture stays the same
        for m in bpy.data.materials:
            m.cycles.emission_sampling = 'NONE'

    def show(self, side):
        for o in self.side_only:
            o.hide_render = not side
        for o in (*self.fly.values(), self.broken, *self.ghosts.values(), self.sparks.o, self.glass.o, self.wood.o):
            o.hide_render = True
        for o in self.kin.values():
            o.hide_render = False
        for o in self.eye_only:
            o.hide_render = side
        for o, e in self.old.items():
            o.data.energy = e * (1.25 if side else 1)
        for o, e in self.base.items():
            o.data.energy = e
        self.beam.hide_render = self.halo.hide_render = self.glow2.hide_render = not side

    def put(self, name, x, z=0., y=0.):
        for k, o in self.cast.items():
            o.hide_render = k != name
        self.cast[name].location = (x, y, z)
        self.edge.location, self.cold.location = (x + .46, y - .09, z + 1.25), (x - .50, y - .10, z + 1.45)
        self.face.location.x = x - 1.2

    def weather(self, t, slow=1.):
        d = self.drops
        T = t * slow
        fall = 5.2 + d[:, 3] * 2
        z = 5.4 - ((d[:, 2] * 5.6 + T * fall) % 5.6)
        y = A([-1.9, -.7, .35, 1.9, 3.2])[(d[:, 1] * 5).astype(int)] + (d[:, 1] * 37 % 1) * .4
        x = -4 + d[:, 0] * 8 + z * .10
        at = np.stack([x, y, z], 1)
        long = (.05 + .07 * d[:, 3]) * slow + .012
        self.rain.set(at, np.tile([.0032, 0, 0], (420, 1)), np.stack([long * .10, 0 * x, long], 1))
        k = np.floor(T * 6 + d[:80, 3]) + 1                                   # small crowns where drops land
        q = (T * 6 + d[:80, 3]) % 1
        px, py = -3 + ((d[:80, 0] * 7 + k * 2.399) % 1) * 6, -1.9 + ((d[:80, 1] * 5 + k * 1.618) % 1) * 2.6
        at = np.concatenate([np.stack([px + s * (.010 + q * .035), py, .012 + np.sin(q * math.pi) * (.045 if s == 0 else .024)], 1) for s in (-1, 0, 1)])
        self.splash.set(at, np.tile([.004, 0, 0], (240, 1)), np.tile([0, 0, .004], (240, 1)))
        for i, m in enumerate(self.mist):
            m.location.x = (-1, -1, 0, 0)[i] + math.sin(t * .25 + i) * .3 + t * (.02 + .05 * i)

    def look(self, at, to, lens=50, stop=4., roll=0., focus=None):
        c = self.eyes.data
        c.lens, c.dof.aperture_fstop = lens, stop
        c.dof.focus_distance = focus or (V(to) - V(at)).length
        self.eyes.location = at
        q = (V(to) - V(at)).to_track_quat('-Z', 'Y').to_euler()
        q.rotate_axis('Z', math.radians(roll))
        self.eyes.rotation_euler = q


    # ---------- the film ----------
    WALK, EYES, BANG, END = 2.75, 4.15, 8.15, 10.85
    TALK, RACK = (2.40, 3.30), .62                              # when you answer; how long the phone stays sharp before you look up

    def fall(self, p, v, T, drag=.6, floor=.012):
        """Where loose pieces are T seconds after the burst."""
        k = (1 - math.exp(-drag * T)) / drag
        q = p + v * k
        q[:, 2] -= 4.6 * T * T
        lie = q[:, 2] < floor
        hit = np.maximum((v[:, 2] + np.sqrt(np.maximum(v[:, 2] ** 2 + 18.4 * (p[:, 2] - floor), 0))) / 9.2, .02)
        kh = (1 - np.exp(-drag * hit)) / drag
        rest = p + v * (kh + np.minimum(np.maximum(T - hit, 0), .25) * .35)[:, None]
        rest[:, 2] = floor
        return np.where(lie[:, None], rest, q), lie

    def streaks(self, p, v, T, long, die):
        q, lie = self.fall(p, v, T, 1.6)
        q2, _ = self.fall(p, v, max(T - long, 0), 1.6)
        live = (np.arange(len(p)) / len(p) * .7 + .3) * die > T
        d = (q - q2) / 2 + A([.004, 0, .004])
        n = np.stack([-d[:, 2], 0 * d[:, 0], d[:, 0]], 1)
        n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-6) * P * .5
        return ((q + q2) / 2)[live], d[live], n[live]

    def at(self, t):
        s, held, dim = self.s, math.floor(t * 12 + 1e-6) / 12, False
        shake = V((0, 0, 0))
        if t < self.EYES:                                      # ---- quiet, from the side
            super().at(.2 + t * .1)
            self.show(True)
            self.weather(pace.now(t))
            if t < self.WALK:
                x = -3.05 + held * 1.01
                self.put(f"{'talk' if self.TALK[0] < t else 'walk'}{int(held * 12) % 10}", x)
                u = t / self.WALK
                cx = -2.62 + 1.42 * u + .10 * SM(u)
                self.look((cx - .10, -7.4 + .7 * SM(u), 2.35 - .75 * SM(u * 1.15)), (cx + .12, .6, 2.02 - .24 * SM(u * 1.15)), 50, 2.8, focus=7.3 - .7 * SM(u))
            else:
                u = (t - self.WALK) / (self.EYES - self.WALK)
                h = held - self.WALK
                self.put('stop' if h < .34 else 'swap' if h < .62 else 'turn' if h < .84 else 'touch', -.30 + .10 * SM(h / .8), y=.26 * SM(h / .8))
                self.look((-1.12 + .22 * SM(u), -3.5 + .75 * u, 1.05 + .10 * u), (-.14, .4, 1.24), 60, 2.0, roll=-1.2 * u, focus=3.9 - .75 * u)
                self.spill.data.energy *= .55
                self.edge.data.energy *= .45
                power(self.haze, .10)
                dim = True
        elif t < self.BANG:                                    # ---- your own eyes
            q = t - self.EYES - .55
            super().at(min(max(q, 0), 2.9))
            self.show(False)
            self.weather(pace.now(t))
            self.eyes.location.y += .14 * SM(q / 2.6)
            self.eyes.data.lens = 43 + 15 * SM((q - .5) / 1.7)              # the whole family first, then closer and closer
            r = SM((t - self.EYES - self.RACK) / .30)          # first the phone in your hand, then up to the window
            self.eyes.data.dof.focus_distance, self.eyes.data.dof.aperture_fstop = .375 * (1 - r) + 2.7 * r, 9
            self.hold(t - self.EYES)
            RUN = self.BANG - .50
            if q < 2.32:                                       # they are only having dinner; you shake your head at the glass
                self.him.look_like(eye='shut' if .30 < held % 3.1 < .42 else 'fear' if int(held * 2.4) % 2 else 'wide', brow='sad', mouth='press', more=('sweat',))
            if q > 2.32:                                       # the light blinks once, and they are all looking at you
                for k in self.kin:
                    self.kin[k].hide_render, self.fly[k].hide_render = True, False
                    self.fly[k].location, self.fly[k].rotation_euler = self.spot[k], (0, 0, 0)
                self.him.look_like(eye='wide', brow='angry' if t > RUN else 'sad', mouth='scream' if t > RUN + .04 else 'press', more=('sweat',))
                if t > RUN - .08:                              # he throws himself at the window and shouts
                    k = SM((held - RUN + .08) / .16)
                    self.him.pose(at=(-.02, 2.62 - .34 * k, .06 * k), nod=-6 * k, **{**SEAT, 'hands': {'L': (.15 + .10 * k, -.34 - .06 * k, .632 + .40 * k), 'R': (-.15 - .10 * k, -.34 - .06 * k, .632 + .40 * k)},
                                  'points': {'L': (0, -.5, 1), 'R': (0, -.5, 1)}, 'palms': {'L': (0, -1, 0), 'R': (0, -1, 0)}, 'curl': {'L': .05, 'R': .05}, 'lean': 9 + 20 * k})
                self.eyes.location.y += .10 * SM((q - 2.4) / .1)
            if 2.24 < q < 2.40:
                self.bulb.data.energy *= .06
                for o in self.old:
                    if o.location.y > 1.15:
                        o.data.energy *= .08
        else:                                                  # ---- explosive, from the side
            q = t - self.BANG
            super().at(2.9)
            self.him.look_like(eye='wide', brow='angry', mouth='scream', more=())
            self.show(True)
            T = np.interp(q, (0, .04, .125, .34, .84, 1.06, 1.2, 2.8), (.015, .05, .05, .20, .35, .42, .52, 2.26))         # a short freeze, a blow, slow motion, full speed
            h = math.floor(T * 14 + 1e-6) / 14
            self.weather(7 + T)
            self.whole.hide_render, self.broken.hide_render = True, False
            for b in (self.glass, self.wood, self.sparks):
                b.o.hide_render = False
            p, lie = self.fall(self.gp, self.gv, T)
            a, b = self.ga + self.gw * np.where(lie, .4, T), self.ga * 2 + self.gw * .7 * np.where(lie, .4, T)
            c, d = np.cos(a), np.sin(a)
            e = np.abs(np.cos(b)) * .85 + .15
            self.glass.set(p, np.stack([c, .3 * d, d], 1) * self.gs[:, :1] * e[:, None], np.stack([-d, .3 * c, c], 1) * self.gs[:, 1:])
            p, lie = self.fall(self.wp, self.wv, T)
            a = self.ga[:120] + self.gw[:120] * .5 * np.where(lie, .5, T)
            self.wood.set(p, np.stack([np.cos(a), 0 * a, np.sin(a)], 1) * (P * (1 + self.ga[:120, None] * .8)), np.stack([-np.sin(a), 0 * a, np.cos(a)], 1) * P * .6)
            pop = T - 1.34                                       # the street lamp goes as you pass it
            parts = [self.streaks(self.sp, self.sv, T, .035, .75)] + ([self.streaks(self.lp, self.lv, pop, .035, .9)] if pop > 0 else [])
            self.sparks.set(*[np.concatenate(k) for k in zip(*parts)])
            # you
            if T < .36:
                k, x, z = ('blast0' if T < .08 else 'blast1'), -.22 - 2.1 * T, .12 + 2.0 * T - 6.4 * T * T
            elif T < .455:                                       # on the seat of your trousers, still sliding
                k, x, z = 'seat', -.98 - .5 * (h - .36), 0
            elif T < .52:
                k, x, z = 'low', -.98 - 1.0 * (h - .36), 0
            else:
                k, x, z = f"{'rear' if .86 < T < 1.44 else 'run'}{int((T - .52) * 14) % 8}", -1.14 - 2.45 * (T - .52), 0
            y = .26 - .5 * SM(T / .5)
            self.put(k, x, max(z, 0), y)
            self.me_x = x
            if T > .10:                                          # two after-images, the older one weaker
                for g, back in ((1, .075), (2, .15)):
                    TT = T - back
                    k2, x2 = (('blast0' if TT < .08 else 'blast1'), -.22 - 2.1 * TT) if TT < .36 else ('low', -.98 - (TT - .36)) if TT < .52 else (f'run{int((TT - .52) * 14) % 8}', -1.14 - 2.45 * (TT - .52))
                    if k2 == k:
                        continue
                    o = self.ghosts[k2]
                    o.hide_render = False
                    o.location = (x2, y + .03 * g, self.you[k2].a.shape[0] * P / 2 + max(z, 0) * .8)
                    power(o, (.20, .08)[g - 1])
            # the family come out of the window, thin as cards
            for i, (k, dx, dy, spin, late, lag, flip) in enumerate((('mum', -.28, -.30, 2.0, .00, .62, .95), ('gran', .62, -.12, -2.0, .03, .72, .75), ('dad', .22, -.74, 2.0, .05, .66, 1.15))):
                u = SM((T - late) / .32) ** .8
                a, o = self.spot[k], self.fly[k]
                self.kin[k].hide_render, o.hide_render = True, False
                go = max(T - lag, 0)
                gap = (.60, 1.22, .90)[i] + .10 * math.sin(T * 5 + i * 2)            # they slide after you like cards on ice, and gain on you
                run = SM(go / .55) ** .7
                o.location = ((a.x * (1 - u) + dx * u) * (1 - run) + (x + gap - .16 * SM((T - 1.2) / .8)) * run, a.y * (1 - u) + dy * u, a.z * (1 - u) + .62 * math.sin(math.pi * u) + .02 + .05 * abs(math.sin(go * 11)))
                wob = math.exp(-max(T - .40, 0) * 5) * math.sin(T * 26) * .14 * (T > .36)
                turn = spin * math.pi * u + 2 * math.pi * flip * go + SM((T - .50 - .07 * i) / .10) * -.42
                o.rotation_euler = (wob, -.16 * SM(go / .2), turn)
            # light
            boom = math.exp(-T * 9)
            self.spill.data.energy *= 1 + 3.5 * boom
            self.edge.data.energy *= 1 + 3 * boom
            power(self.haze, .22 + .8 * boom)
            if pop > 0:
                k = 6 * math.exp(-pop * 26)
                self.street.data.energy *= k
                power(self.halo, .9 * k)
                power(self.beam, .42 * min(k, 1))
            # camera: thrown back, then a whip after you
            r = np.random.default_rng(int(t * 24))
            j = (.10 * math.exp(-T * 5) + (.05 * math.exp(-max(pop, 0) * 7) if pop > 0 else 0)) * (T > .04)
            shake = V(r.normal(0, 1, 3) * j)
            cx = min(-.62, x + .55 - .22 * SM((T - .5) / .5))
            self.look(V((cx + .35, -4.1 - .9 * SM(T / .5), 1.10 - .25 * SM(T / .3))) + shake, V((cx, .3, 1.28)) + shake * .7, 40, 2.8, roll=-3.5 * SM(T / .2) + 5 * SM((T - .5) / .6) + r.normal() * j * 14, focus=4.4 + .9 * SM(T / .5))
            return
        for b in (self.glass, self.wood, self.sparks):
            b.o.hide_render = True
        if not dim:
            power(self.haze, .30)
        power(self.halo, .9)
        power(self.beam, .42)


if __name__ == '__main__':
    out, w, h, spp = sys.argv[1], *map(int, sys.argv[2:5])
    T = time.time()
    r = Street(w, h, spp)
    print('built', round(time.time() - T, 1), flush=True)
    if '%' in out:                                            # film: first second, last second, which worker, how many workers, every how many frames
        a, b, i, n, every = *map(float, sys.argv[5:7]), *map(int, sys.argv[7:10])
        for k, f in enumerate(range(int(a * 24), int(b * 24), every)):
            if k % n == i and not os.path.exists(out % f):
                r.at(f / 24)
                r.draw(out % f)
        print('done', round(time.time() - T, 1), flush=True)
    else:
        for t in sys.argv[5:]:
            T = time.time()
            r.at(float(t))
            r.draw(out.replace('.png', f'_{float(t):.2f}.png'))
            print(t, round(time.time() - T, 1), flush=True)
