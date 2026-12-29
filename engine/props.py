"""Things drawn in code: windows with a life behind them, a fire escape, washing, signs, puddles, a phone. And how people hold things.
Every function gives a Skin (a pixel picture). `slab` from pixel.py puts it into the room."""
import math
import os

import bpy
import numpy as np

import folk
from pixel import Skin, pal, slab, turn_m

HERE = os.path.dirname(os.path.abspath(__file__))
A = np.array
IRON = pal('0d1017', '1b202b', '2f3744', '4b5666', '76828f')
RUST = pal('2a1511', '4d2718', '7b3f22', 'a86234')


def text(s, rows, x, y, color, glow=0., big=1, mid=True):
    """Pixel letters straight onto a picture. x: the middle (or the left edge), y: the top."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(f'{HERE}/fonts/PixelifySans-Medium.ttf', 12)
    for i, r in enumerate(rows):
        w = int(f.getlength(r)) + 2
        im = Image.new('1', (w, 15))
        d = ImageDraw.Draw(im)
        d.fontmode = '1'
        d.text((0, 0), r, 1, f)
        q = np.kron(A(im), np.ones((big, big), bool))
        x0, y0 = int(x - q.shape[1] / 2 if mid else x), int(y + i * 13 * big)
        for j, k in zip(*np.nonzero(q)):
            if 0 <= y0 + j < s.h and 0 <= x0 + k < s.w:
                s.c[y0 + j, x0 + k], s.up[y0 + j, x0 + k], s.glow[y0 + j, x0 + k] = color, .1, glow
    return s


def window(w, h, seed=1, life='curtain', glow=1.6, warm=pal('8a3f16', 'd8812e', 'ffc163', 'ffe9ad')):
    """A window in a wall at night. life: curtain, blind, plant, someone, dark."""
    s = Skin(w, h, seed)
    f = 4
    inner = (s.x >= f) & (s.x < w - f) & (s.y >= f) & (s.y < h - f - 3)
    s.tone(np.clip(.6 + (s.blotch(5, seed) - .5) * .5 + .3 * (s.y < 2) - .35 * (s.y > h - 3), 0, 1), pal('2a2533', '4a4452', '6f6872', '9a939a'), .4)
    s.up = np.where(inner, 0, .9)
    if life == 'dark':
        v = .3 + (s.x - s.y) / (w + h) * .7 + (s.blotch(7, seed) - .5) * .4
        s.tone(np.clip(v, 0, 1), pal('0b1120', '14203a', '22355a', '3d5880'), .5, inner)
        s.rough[inner] = .12
    else:
        v = .85 - .5 * np.hypot((s.x - w * .5) / w, (s.y - h * .30) / h) + (s.blotch(8, seed) - .5) * .25
        if life == 'blind':
            v = v - .5 * (s.y % 4 == 0) - .25 * (s.y % 4 == 1)
        if life == 'curtain':
            side = np.minimum(s.x, w - 1 - s.x) / w
            v = v - .55 * (side < .26 - .07 * np.cos(s.y / h * 3)) * (.7 + .3 * (s.x % 4 < 2))
        s.tone(np.clip(v, 0, 1), warm, .5, inner)
        s.glow[inner] = glow * np.clip(v, .15, 1)[inner]
        if life == 'someone':                                    # a shape that only watches
            cx = w * .56
            who = (np.hypot((s.x - cx) / (w * .15), (s.y - h * .46) / (h * .14)) < 1) | ((abs(s.x - cx) < w * .26 * np.clip((s.y - h * .54) / (h * .12), 0, 1)) & (s.y > h * .56))
            s.c[who & inner], s.glow[who & inner] = pal('1c0f14')[0], .02
        if life == 'plant':
            r = np.random.default_rng(seed)
            for _ in range(9):
                a, n = r.uniform(-1.2, 1.2), int(h * r.uniform(.2, .42))
                for i in range(n):
                    xx, yy = int(w * .4 + math.sin(a) * i * .8), int(h - f - 9 - math.cos(a) * i)
                    if inner[min(max(yy, 0), h - 1), min(max(xx, 0), w - 1)]:
                        s.c[yy, xx:xx + 2], s.glow[yy, xx:xx + 2] = pal('12291c')[0], .02
            pot = (abs(s.x - w * .4) < w * .11) & (s.y > h - f - 11) & inner
            s.c[pot], s.glow[pot] = pal('3a1a12')[0], .05
    bar = inner & ((abs(s.x - w // 2) < 1) | (abs(s.y - int(h * .42)) < 1))
    s.c[bar], s.glow[bar], s.up[bar] = pal('3a3540')[0], 0, .9
    sill = s.y >= h - 3
    s.c[sill] = pal('8c858c')[0]
    return s


def escape(w, h, floors=1):
    """The iron stairs on the back of a house: a platform with a rail, and a ladder down."""
    s = Skin(w, h, 7)
    s.a[:] = False
    s.tone(np.clip(.55 + (s.blotch(4, 3) - .5) * .8 + .2 * (s.y % 5 == 0), 0, 1), IRON, .4)
    rust = s.blotch(5, 9) > .66
    q = Skin(w, h, 7).tone(np.clip(.5 + (s.blotch(3, 5) - .5), 0, 1), RUST, .4)
    s.c[rust] = q.c[rust]
    rail = int(h * .30)
    s.a |= (s.y < 3) | ((s.y >= rail - 4) & (s.y < rail)) | ((s.y > rail // 2 - 1) & (s.y <= rail // 2))
    s.a |= (s.y < rail) & (s.x % 9 < 1) | (s.y < rail) & ((s.x < 3) | (s.x > w - 4))
    k = (s.y - rail) / max(h - rail, 1)                           # two braces under it
    for x0, d in ((3, 1), (w - 4, -1)):
        s.a |= (s.y >= rail) & (s.y < rail + 16) & (abs(s.x - x0 - d * (16 - (s.y - rail))) < 1.4)
    lx = int(w * .66)
    lad = (s.y >= rail) & (s.x >= lx) & (s.x < lx + 19)
    s.a |= lad & ((s.x < lx + 2) | (s.x > lx + 16) | ((s.y - rail) % 9 < 2))
    s.up[:] = .8
    s.rough[:] = .4
    return s


def washing(w, h, seed=3):
    """A line between two houses with somebody's week on it."""
    s = Skin(w, h, seed)
    s.a[:] = False
    sag = (6 * (1 - ((s.x - w / 2) / (w / 2)) ** 2)).astype(int)
    s.a |= s.y == sag
    s.c[:] = pal('b9b3a8')[0]
    r = np.random.default_rng(seed)
    x = 5
    C = (pal('5a1f2c', '9c3a44', 'c9655c', 'e89a80'), pal('2b3a52', '4c6482', '7f9ab2', 'bccdd8'), pal('6b5a3a', 'a8925e', 'd6c48e', 'f3e8c2'), pal('1f4a48', '2f716a', '5aa394', '9ad2bf'))
    i = 0
    while x < w - 24:
        kind, k = ('shirt', 'sheet', 'sock', 'shirt', 'trousers', 'sock', 'small')[i % 7], C[r.integers(4)]
        ww, hh = dict(shirt=(20, 22), sheet=(30, 26), sock=(6, 11), trousers=(13, 28), small=(12, 13))[kind]
        X, Y = s.x - x, s.y - sag - 1
        m = (X >= 0) & (X < ww) & (Y >= 0) & (Y < hh)
        if kind in ('shirt', 'small'):
            t = ww * .24
            m &= (Y < hh * .36) | ((X >= t) & (X < ww - t))
            m &= ~((Y < 2) & (abs(X - ww / 2 + .5) < ww * .14))
        if kind == 'trousers':
            m &= ~((Y > hh * .3) & (abs(X - ww / 2 + .5) < 1.5))
        if kind == 'sock':
            m = m & (X < 4) | (X >= 0) & (X < 7) & (Y >= hh - 4) & (Y < hh)
        v = .62 + .22 * np.sin(X * .9 + Y * .12) - .3 * (Y > hh - 2) + (s.blotch(5, seed + i) - .5) * .3
        s.tone(np.clip(v, 0, 1), k, .4, m & (Y >= 0))
        if kind == 'shirt' and i % 2:
            st = m & (Y % 6 < 2)
            s.c[st] = s.c[st] * .55
        s.a |= m
        for px in (1, ww - 2):
            s.a |= (X == px) & (abs(Y + 1) < 2)
        x += ww + int(r.integers(3, 8))
        i += 1
    s.up[:] = .5
    return s


def neon(rows, color, w=None, back='15101c'):
    """A glowing sign: letters of light in an iron box."""
    n = max(len(r) for r in rows)
    w = w or n * 8 + 14
    s = Skin(w, len(rows) * 13 + 13, 2)
    s.tone(np.clip(.4 + (s.blotch(5, 3) - .5) * .5, 0, 1), pal(back, '221a2a', '30263a'), .4)
    rim = (s.x < 2) | (s.x > w - 3) | (s.y < 2) | (s.y > s.h - 3)
    s.c[rim], s.up[rim] = pal('4b5666')[0], 1
    tube = (s.x > 3) & (s.x < w - 4) & (s.y > 3) & (s.y < s.h - 4) & ((s.x == 4) | (s.x == w - 5) | (s.y == 4) | (s.y == s.h - 5))
    s.c[tube], s.glow[tube] = pal(color)[0], 3.2
    return text(s, rows, w / 2 + 1, 5, pal(color)[0] * .5 + .5, 5.5)


def puddle(w, h, seed=1):
    """Lies on the ground: smooth as glass, with a dark edge."""
    s = Skin(w, h, seed)
    d = np.hypot((s.x - w / 2) / (w / 2), (s.y - h / 2) / (h / 2)) + (s.blotch(max(h // 3, 4), seed) - .5) * .85 + (s.blotch(max(h // 8, 2), seed + 1) - .5) * .3
    s.a = d < .80
    s.tone(np.clip(.25 + (s.blotch(9, seed) - .5) * .4 - .5 * (d > .72), 0, 1), pal('070b16', '0d1528', '16223c', '22335a'), .4)
    s.rough[:], s.up[:] = .03, .5
    return s


def cable(w, h, sag, seed=1):
    s = Skin(w, h, seed)
    s.a = s.y == (sag * (1 - ((s.x - w / 2) / (w / 2)) ** 2) + (h - sag - 2) * s.x / w).astype(int)
    s.c[:] = pal('0c0f17')[0]
    return s


def letterbox(name=('9',)):
    s = Skin(34, 92, 3)
    s.a = ((s.y < 27) & (s.y >= 3 - 3 * (abs(s.x - 16) < 12))) | ((abs(s.x - 16.5) < 3) & (s.y >= 27))
    s.tone(np.clip(.5 + (s.blotch(6, 2) - .5) * .5 + .3 * (s.y < 3) - .3 * (s.x > 30), 0, 1), pal('3a1015', '7a2524', 'b03a30', 'd9604a'), .4)
    post = s.y >= 27
    s.tone(np.clip(.5 + (s.blotch(3, 4) - .5) * .8, 0, 1), pal('2a1c14', '4b3323', '6d4d34', '8f6b48'), .4, post)
    slot = (s.y > 6) & (s.y < 9) & (abs(s.x - 14) < 9)
    s.c[slot] = pal('1a0a0c')[0]
    flag = (s.x > 29) & (s.y > 1) & (s.y < 14) & ((s.x < 32) | (s.y < 6))
    s.c[flag] = pal('f2c14e')[0]
    paper = (s.y > 7) & (s.y < 13) & (abs(s.x - 11) < 5)          # post nobody has taken in
    s.c[paper] = pal('e9dfc8')[0]
    return text(s, name, 17, 12, pal('fff0cf')[0])


def mat(rows=('HOME',), w=64, h=26):
    s = Skin(w, h, 5)
    s.tone(np.clip(.5 + (s.r.random((h, w)) - .5) * .5, 0, 1), pal('2b1c12', '4a3220', '6e4c30', '8f6a45'), .5)
    s.a = ~((s.x % 63 == 0) & (s.y % 3 == 0))
    rim = (s.x < 3) | (s.x > w - 4) | (s.y < 3) | (s.y > h - 4)
    s.c[rim] = pal('241610')[0]
    return text(s, rows, w / 2, 6, pal('1a0f0a')[0])


def missing(w=46, h=60):
    """A poster you only understand the second time: the smallest one, with the crown."""
    s = Skin(w, h, 9)
    s.tone(np.clip(.72 + (s.blotch(8, 2) - .5) * .5 - .25 * (s.x % 23 == 0), 0, 1), pal('6d5c48', 'a8957a', 'd9c9a8', 'f1e6cb'), .3)
    s.a = ~((s.x + s.y > w + h - 9 + s.blotch(3, 2) * 5) | ((s.x < 6) & (s.y > h - 4)))
    ink = pal('2a1a1e')[0]
    pic = (s.x > 7) & (s.x < w - 8) & (s.y > 14) & (s.y < 46)
    s.c[pic] = pal('8c9a9c')[0]
    cx = w / 2 - .5
    head = np.hypot((s.x - cx) / 7.5, (s.y - 33) / 8.5) < 1
    body = (s.y > 40) & (abs(s.x - cx) < 5 + (s.y - 40) * 1.4) & pic
    s.c[body] = pal('2f8f98')[0]
    s.c[head] = pal('c99a78')[0]
    hair = head & (s.y < 30 + (s.x % 4 > 1) * 2)
    s.c[hair] = pal('2a1a2c')[0]
    for q in (-3, 3):
        s.c[34, int(cx + q)] = s.c[33, int(cx + q)] = ink
    s.c[38, int(cx - 2):int(cx + 4)] = ink
    top = (s.y > 17) & (s.y < 26) & (abs(s.x - cx) < 8) & (s.y > 18 + abs((s.x - int(cx) + 8) % 6 - 3) * 1.4)
    s.c[top] = pal('f0b83c')[0]
    text(s, ('MISSING',), cx, 1, pal('a3241f')[0])
    for y, k in ((49, 15), (52, 11), (55, 13)):
        s.c[y, int(cx - k):int(cx + k)][::1] = ink
    s.up[:] = .3
    return s


def graffito(rows, color, w, h):
    s = Skin(w, h, 4)
    s.a[:] = False
    s.c[:] = pal(color)[0]
    t = text(Skin(w, h, 4), rows, w / 2, 0, A([1., 1., 1.]) * 7, big=2)
    s.a = (t.c[..., 0] > 5) & (s.r.random((h, w)) > .10)
    drip = np.zeros_like(s.a)
    for x in np.flatnonzero(s.a.any(0))[::7]:
        y = np.flatnonzero(s.a[:, x])[-1]
        drip[y:y + 3 + (x * 7) % 8, x] = True
    s.a |= drip
    return s


def phone_front(rows=('MUM',), sub='00:41', k=1):
    """The lit side: who is calling, and for how long already."""
    w, h = 54, 100
    s = Skin(w, h, 3)
    s.tone(np.clip(.25 + s.y / h * .6, 0, 1), pal('0c1526', '14233c', '1d3252', '2a4a72'), .5)
    s.glow[:] = .9
    face = np.hypot(s.x - w / 2 + .5, s.y - 26) < 13
    s.c[face], s.glow[face] = pal('b8354f')[0], 1.6
    head = np.hypot((s.x - w / 2 + .5) / 6, (s.y - 24) / 7) < 1
    hair = np.hypot((s.x - w / 2 + .5) / 8, (s.y - 23) / 8.5) < 1
    s.c[hair & face] = pal('2a1a2c')[0]
    s.c[head & (s.y > 20)] = pal('e2b48e')[0]
    text(s, rows, w / 2, 41, pal('f2f7ff')[0], 2.4, big=2)
    text(s, (sub,), w / 2, 67, pal('9cc4dc')[0], 1.4)
    red = np.hypot(s.x - w / 2 + .5, s.y - 88) < 6.5
    s.c[red], s.glow[red] = pal('e5383b')[0], 2.4
    rim = (s.x < 2) | (s.x > w - 3) | (s.y < 3) | (s.y > h - 4)
    s.c[rim], s.glow[rim], s.rough[rim] = pal('10131a')[0], 0, .2
    s.a = ~((np.minimum(s.x, w - 1 - s.x) + np.minimum(s.y, h - 1 - s.y)) < 4)
    return s


def tiny_phone(w=7, h=13):
    """The same phone as game pixels: dark, with a bright edge where the screen shines out."""
    s = Skin(w, h, 1)
    s.c[:] = pal('1b2230')[0]
    s.c[:, 0], s.c[0, :] = pal('d8efff')[0], pal('7fa8c8')[0]
    s.c[2:4, w - 3:w - 1] = pal('5d6f86')[0]
    s.a = ~((np.minimum(s.x, w - 1 - s.x) + np.minimum(s.y, h - 1 - s.y)) < 1)
    return s


RAT = (('..............................',
        '.....................##.......',
        '............#######.####......',
        '.........################.....',
        '#.......##################....',
        '.#.....##################o#...',
        '..##..######################p.',
        '....########################..',
        '.......##################.....',
        '........##.##.....##..##......',
        '.......##...##...##....##.....'),
       ('..............................',
        '.....................##.......',
        '............#######.####......',
        '..##.....################.....',
        '.#..#...##################....',
        '#....#.##################o#...',
        '.....#######################p.',
        '......######################..',
        '.......##################.....',
        '.........##.##...##.##........',
        '..........##.##...##.##.......'))


def rat(step=0):
    """A small runner in side view, facing right. Two steps."""
    rows = RAT[step]
    s = Skin(len(rows[0]), len(rows), 4)
    s.tone(np.clip(.85 - s.y / len(rows) * .8, 0, 1), pal('1d1a24', '3c3543', '65596a', '9a8b97'), .4)
    k = np.array([list(r) for r in rows])
    s.a = k != '.'
    s.c[k == 'o'], s.c[k == 'p'] = pal('ffd98a')[0], pal('d58a8f')[0]
    s.glow[k == 'o'] = 1.5
    return s


def torch():
    s = Skin(26, 9, 2)
    s.tone(np.clip(.8 - s.y / 9, 0, 1), IRON[1:], .4)
    s.a = (s.x > 17) | ((s.y > 1) & (s.y < 7))
    s.c[(s.x > 17) & (s.x < 20)] = pal('d43d24')[0]
    s.c[s.x > 23], s.glow[s.x > 23] = pal('fff3cf')[0], 7
    return s


def umbrella(name, colors, size=.50, ribs=8):
    """A round one, for people who are alive: eight cloth triangles, a stick and a hook. Its handle is at 0, 0, 0."""
    mat_ = lambda n, c, r=.6: _plain(f'{name}_{n}', c, r)
    v, f = [(0, 0, .92)], []
    for ring, (r, z) in enumerate(((.45, .86), (.80, .74), (1, .58))):
        v += [(math.cos(2 * math.pi * i / ribs) * r * size, math.sin(2 * math.pi * i / ribs) * r * size, z + (.018 * (i % 2) if ring == 2 else 0)) for i in range(ribs)]
    for i in range(ribs):
        j = (i + 1) % ribs
        f.append((0, 1 + i, 1 + j))
        for k in (0, 1):
            f.append((1 + k * ribs + i, 1 + (k + 1) * ribs + i, 1 + (k + 1) * ribs + j, 1 + k * ribs + j))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    for c in colors:
        me.materials.append(mat_(c, pal(c)[0]))
    for i, p in enumerate(me.polygons):
        p.material_index = (i // 3) % len(colors)
    top = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(top)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=.011, depth=1.04, location=(0, 0, .44))
    stick = bpy.context.object
    stick.data.transform(stick.matrix_basis)
    stick.matrix_basis.identity()
    stick.data.materials.append(mat_('stick', pal('8f6b48')[0]))
    return [top, stick]


def _plain(name, c, rough=.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    lin = np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.asarray(c) + .055) / 1.055) ** 2.4)
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (*lin, 1), rough
    return m


class Holder(folk.Person):
    """A person with things in their hands. pose(..., held={'phone': (place, turn, tip)}): place in the body's own measures.
    held={'phone': ('R', (right, away, up), turn, tip)}: it stays in the right hand, so it can never float. The three numbers are seen from the camera."""
    def __init__(self, *a, things=None, **k):
        super().__init__(*a, **k)
        self.things = {n: (o if isinstance(o, list) else [o]) for n, o in (things or {}).items()}

    def pose(self, held=None, **q):
        from mathutils import Matrix, Vector
        super().pose(**q)
        body = Matrix.Translation(q.get('at', (0, 0, 0))) @ Matrix.Rotation(math.radians(q.get('yaw', 0.)), 4, 'Z')
        for n, objs in self.things.items():
            on = (held or {}).get(n)
            for o in objs:
                o.hide_render = on is None
                if on is not None:
                    if isinstance(on[0], str):                 # ('R', how far from the hand, turn, tip): it stays in that hand. 'LR': between both hands
                        where, off, turn, tip = on
                        g = sum(self.grip[k] for k in where) / len(where)
                        at = Matrix.Rotation(math.radians(-q.get('yaw', 0.)), 3, 'Z') @ (Vector(g) - Vector(q.get('at', (0, 0, 0))) + Vector(off))
                    else:
                        at, turn, tip = on
                    o.matrix_world = body @ Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(tip), 4, 'X')

    def objects(self):
        return super().objects() + [o for q in self.things.values() for o in q]


# ---------- phones that talk, and things in an airport or a bank ----------
def call_screen(rows=('ME',), sub='00:03'):
    """Somebody is talking. The middle is left free: that is where the voice moves (Voice)."""
    w, h = 54, 100
    s = Skin(w, h, 3)
    s.tone(np.clip(.15 + s.y / h * .5, 0, 1), pal('0c1526', '14233c', '1d3252', '2a4a72'), .5)
    s.glow[:] = .9
    big = 2 if len(rows[0]) < 5 else 1
    text(s, rows, w / 2, 9 if big == 2 else 10, pal('f2f7ff')[0], 2.4, big=big)
    text(s, (sub,), w / 2, 34 if big == 2 else 24, pal('9cc4dc')[0], 1.4)
    red = np.hypot(s.x - w / 2 + .5, s.y - 86) < 7.5
    s.c[red], s.glow[red] = pal('e5383b')[0], 2.4
    rim = (s.x < 2) | (s.x > w - 3) | (s.y < 3) | (s.y > h - 4)
    s.c[rim], s.glow[rim], s.rough[rim] = pal('10131a')[0], 0, .2
    s.a = ~((np.minimum(s.x, w - 1 - s.x) + np.minimum(s.y, h - 1 - s.y)) < 4)
    return s


def photo_screen(thing, rows, dark=0.):
    """A picture somebody sent: one thing, alone under a lamp."""
    w, h = 54, 100
    s = Skin(w, h, 5)
    beam = np.clip(1 - abs(s.x - w / 2 + .5) / (5 + s.y * .30), 0, 1) * (s.y > 12)
    s.tone(np.clip(.10 + beam * .75 + (s.blotch(9, 3) - .5) * .2 - .3 * (s.y > 82), 0, 1), pal('060b16', '12203a', '3a4a5e', 'a08f6e', 'f0d49a'), .5)
    s.glow[:] = .9 - .5 * dark
    text(s, rows, w / 2 + 4, 82, pal('f2f7ff')[0], 2.0)
    s.c[(np.hypot(s.x - 13, s.y - 89) < 2.6)], s.glow[(np.hypot(s.x - 13, s.y - 89) < 2.6)] = pal('ff3b30')[0], 3.
    j, i = np.nonzero(thing.a)
    y, x = j + 81 - thing.h, i + (w - thing.w) // 2
    q = (y >= 0) & (y < h) & (x >= 0) & (x < w)
    s.c[y[q], x[q]], s.glow[y[q], x[q]] = thing.c[j[q], i[q]], np.maximum(.8 - .5 * dark, thing.glow[j[q], i[q]] * .3)
    rim = (s.x < 2) | (s.x > w - 3) | (s.y < 3) | (s.y > h - 4)
    s.c[rim], s.glow[rim], s.rough[rim] = pal('10131a')[0], 0, .2
    s.a = ~((np.minimum(s.x, w - 1 - s.x) + np.minimum(s.y, h - 1 - s.y)) < 4)
    return s


def trolley():
    """An airport cart, seen from the side."""
    s = Skin(74, 82, 6)
    s.tone(np.clip(.6 + (s.blotch(5, 2) - .5) * .5, 0, 1), pal('2d3b52', '50647c', '8296a8', 'c0ced4'), .4)
    x, y = s.x, s.y
    post = (abs(x - 9 - (y - 6) * .10) < 1.6) & (y > 5) & (y < 72)
    grip = (y > 4) & (y < 9) & (x > 3) & (x < 14)
    tray = (y > 68) & (y < 72) & (x > 12) & (x < 70)
    nose = (abs(x - 69) < 1.6) & (y > 58) & (y < 72)
    shelf = (y > 30) & (y < 33) & (x > 10) & (x < 34) | (abs(x - 33) < 1.4) & (y > 23) & (y < 33)
    wheel = (np.hypot(x - 18, y - 76) < 5.2) | (np.hypot(x - 62, y - 76) < 5.2)
    s.a = post | grip | tray | nose | shelf | wheel
    s.c[grip], s.c[wheel] = pal('d23a34')[0], pal('141a26')[0]
    hub = (np.hypot(x - 18, y - 76) < 1.8) | (np.hypot(x - 62, y - 76) < 1.8)
    s.c[hub] = pal('8296a8')[0]
    return s


def poster(rows, ground, ink, w=60, h=78, art=None, big=1, seed=2):
    """A printed sheet in a thin frame. art(s) draws on it."""
    s = Skin(w, h, seed)
    s.tone(np.clip(.6 + (s.blotch(9, seed) - .5) * .5 - .2 * (s.y / h), 0, 1), pal(*ground), .4)
    if art is not None:
        art(s)
    rim = (s.x < 2) | (s.x > w - 3) | (s.y < 2) | (s.y > h - 3)
    s.c[rim] = pal('2b3444')[0]
    s.rough[:] = .3
    return text(s, rows, w / 2, h - 6 - 13 * big * len(rows), pal(ink)[0], 0., big)


def notice(rows, ground='d8b23a', ink='1c1a20', w=None):
    w = w or max(len(r) for r in rows) * 7 + 12
    s = Skin(w, len(rows) * 13 + 9, 3)
    s.tone(np.clip(.6 + (s.blotch(6, 2) - .5) * .5, 0, 1), np.clip(pal(ground) * A([.6, .8, 1., 1.12])[:, None], 0, 1), .4)
    rim = (s.x < 1) | (s.x > w - 2) | (s.y < 1) | (s.y > s.h - 2)
    s.c[rim] = pal(ink)[0]
    return text(s, rows, w / 2, 3, pal(ink)[0])


def shoe():
    """One shoe, alone on the floor."""
    s = Skin(26, 13, 3)
    x, y = s.x, s.y
    s.a = ((x < 10) & (y > 1) & (y < 11)) | ((x >= 10) & (y > 3 + (x - 10) * .34) & (y < 11) & (x < 25)) | ((y >= 10) & (y < 12) & (x < 25) & ~((x > 8) & (x < 11) & (y > 10)))
    s.tone(np.clip(.7 - y / 13 * .7 + (s.blotch(3, 2) - .5) * .4, 0, 1), pal('0b0b10', '1c1a22', '3a3640', '7a7480'), .3)
    s.c[(x > 2) & (x < 9) & (y > 1) & (y < 4)] = pal('05050a')[0]
    s.rough[:] = .25
    return s


def phone_back(w=12, h=24):
    s = Skin(w, h, 1)
    s.tone(np.clip(.4 + (s.blotch(4, 2) - .5) * .3, 0, 1), pal('10141d', '1b2230', '2f3a4c'), .3)
    s.c[:, 0], s.c[0, :] = pal('d8efff')[0], pal('7fa8c8')[0]
    s.c[2:6, w - 5:w - 2] = pal('5d6f86')[0]
    s.a = ~((np.minimum(s.x, w - 1 - s.x) + np.minimum(s.y, h - 1 - s.y)) < 1)
    return s
