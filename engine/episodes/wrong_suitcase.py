"""The wrong suitcase: two red bags look the same. One is full of money. The other one is yours."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE]
import bpy
import numpy as np
from mathutils import Vector as V

import cutouts
import folk
from paint import plate, tiles, writing
from pixel import Skin, pal, slab
from stage import GREY, N, P, SM, Actor, Bits, Stage, cloud, planks, power, shine

A = np.array
BLUE = pal('12203a', '1f3856', '345a78', '568099', '93b4bd')
STEEL = pal('172132', '2d3b52', '50647c', '8296a8', 'c0ced4')
TILE = pal('18283e', '2a435c', '43637c', '66889c', '9ab4bc')
RED = pal('3a0a12', '7a1420', 'b8202a', 'e2383a', 'ff7a66')
WHITE = pal('5f6670', '9aa3ad', 'd5d9dc', 'ffffff')
YOU = dict(name='you', shoes=WHITE)
PALE, INK, GLOW = pal('dfe9f2')[0], pal('101a2c')[0], pal('9fd0ff')[0]
S = lambda **q: q
FLAP, WORRY, CALM, SHUT = S(eye='wide', brow='worry', mouth='oh'), S(eye='open', brow='worry', mouth='press'), S(eye='open', brow='calm', mouth='calm'), S(eye='shut', brow='worry', mouth='oh')


# ---------- painted things ----------
def flights(w, h, seed):
    """An ordinary list of flights."""
    r = np.random.default_rng(seed)
    s = Skin(w, h, seed)
    s.tone(np.clip(.4 + (s.blotch(12, 2) - .5) * .3, 0, 1), BLUE, .3)
    s.glow[:] = .5
    for y in range(8, h - 6, 9):
        for x0, k in ((6, 14), (26, 34), (w - 44, 12), (w - 24, 16)):
            q = (s.y >= y) & (s.y < y + 4) & (s.x >= x0) & (s.x < x0 + k - r.integers(0, 6)) & (s.x % 4 != 3)
            s.c[q], s.glow[q] = (pal('ffb65a')[0] if x0 > w - 30 else PALE), 1.4
    return s


def case(mouth=0, sticker=False, seed=1, handle=True):
    """The red suitcase. mouth: how far the zip is open, 0 to 3. What is inside is never shown."""
    w, h = 44, 78
    s = Skin(w, h, seed)
    x, y = s.x - w / 2 + .5, s.y - 20
    H = 54
    body = (y >= 0) & (y < H) & (abs(x) < 21.5) & (abs(x) + np.maximum(3 - y, 0) + np.maximum(y - H + 4, 0) < 22.5)
    rib = (s.x % 7 == 3)
    v = .60 - .30 * (abs(x) / 21) ** 3 - .20 * (y / H) ** 2 + .16 * (y < 2) + (s.blotch(8, seed) - .5) * .26 - .20 * rib + .10 * (s.x % 7 == 4)
    s.tone(np.clip(v, 0, 1), RED, .4)
    edge = body & ((abs(x) > 20) | (y == H - 1))
    s.c[edge] = RED[0]
    corner = body & (abs(x) > 13) & ((y < 7) | (y > H - 8)) & (abs(x) - 13 > np.where(y < 7, y, H - 1 - y) - 1)
    t = Skin(w, h, 5).tone(np.clip(v + .05, 0, 1), pal('20060c', '4a0c18', '7a1622'), .4)
    s.c[corner] = t.c[corner]
    bar = (y >= -19) & (y < 0) & (((abs(x) > 7) & (abs(x) < 10)) | ((y < -16) & (abs(x) < 10)))
    bar = bar if handle else (y >= -4) & (y < 0) & (abs(x) < 9) & ((y < -2) | (abs(x) > 6))
    s.c[bar] = STEEL[3]
    s.c[bar & (y < -16)] = STEEL[1]
    wheel = (y >= H) & (y < H + 4) & (abs(abs(x) - 15) < 3)
    s.c[wheel] = STEEL[0]
    # the zip
    line = 15 + 1.5 * (x / 21) ** 2
    k = (0, 1.6, 5.5, 11)[mouth] * np.sqrt(np.clip(1 - (x / 19) ** 2, 0, 1))
    zip_ = body & (abs(x) < 20) & (abs(y - line) < k + 2.2)
    s.c[zip_] = RED[0]
    teeth = zip_ & (abs(abs(y - line) - k - .8) < .9) & (s.x % 2 == 0)
    s.c[teeth], s.rough[teeth] = STEEL[4], .25
    if mouth:
        hole = body & (abs(x) < 19) & (abs(y - line) < k)
        s.c[hole] = pal('05030a')[0]
        s.up[hole], s.rough[hole] = 0, .95
    px = 17 if mouth == 0 else -17
    pull = (abs(x - px) < 1.6) & (y > 14) & (y < 23)
    s.c[pull], s.rough[pull] = STEEL[4], .25
    if sticker:
        q = body & (np.hypot(x - 9, y - 38) < 6)
        s.c[q] = pal('d8c9a0')[0]
        s.c[q & (abs(np.hypot(x - 9, y - 38) - 4) < .7)] = BLUE[2]
    s.a = body | bar | wheel
    return s


def bag(w, h, colors, seed):
    """Somebody else's luggage, in cold colors."""
    s = Skin(w, h, seed)
    x, y = s.x - w / 2 + .5, s.y - 5
    body = (y >= 0) & (y < h - 7) & (abs(x) + np.maximum(3 - y, 0) + np.maximum(y - h + 10, 0) < w / 2)
    v = .55 - .25 * (abs(x) / w * 2) ** 3 + (s.blotch(8, seed) - .5) * .3 - .2 * (s.y % 9 == 3) + .15 * (y < 2)
    s.tone(np.clip(v, 0, 1), colors, .4)
    bar = (y < 0) & (abs(x) < 9) & ((y < -2) | (abs(x) > 6))
    s.c[bar] = STEEL[0]
    s.a = body | bar | ((y >= h - 7) & (abs(abs(x) - w * .33) < 3))
    return s


def pane(w, h, step, colors=STEEL, sill=26):
    """A wall of tall windows. The glass is left open."""
    s = plate(w, h, colors, 4, (0, 0), .3, .42)
    s.a = ~((s.x % step > 5) & (s.y > 10) & (s.y < h - sill) & (abs(s.y - h * .34) > 2))
    s.c[(s.x % step == 5) | (s.y == h - sill)] = colors[4]
    return s


def apron(w, h, seed=5):
    """The airfield at night: a tail fin or two, small blue and amber lights."""
    s = Skin(w, h, seed)
    s.tone(np.clip(s.y / h * .55 + (s.blotch(40, seed) - .5) * .4, 0, 1), pal('070d1c', '0d1830', '172a49', '274468'), .8)
    r = np.random.default_rng(seed)
    ground = s.y > h * .72
    s.tone(np.clip(.3 + (s.blotch(30, 3) - .5) * .4, 0, 1), pal('060a14', '0c1424', '14213a'), .5, ground)
    s.glow[:] = .55
    for x0 in range(140, w, 330):                                  # a parked plane: body, windows, tail
        q = ((s.x - x0) / 110) ** 2 + ((s.y - h * .66) / 15.) ** 2 < 1
        fin = (s.y > h * .66 - 52) & (s.y < h * .66) & (s.x > x0 - 104 + (h * .66 - s.y) * -.35) & (s.x < x0 - 74 - (h * .66 - s.y) * .35)
        s.tone(np.clip(.75 - (s.y - h * .60) / 40, 0, 1), pal('1c2c46', '35507a', '6485a8', 'a8c4d8'), .5, q | fin)
        s.c[q & (abs(s.y - h * .655) < 1.2) & (s.x % 7 < 3)] = pal('ffd48a')[0]
        s.glow[q & (abs(s.y - h * .655) < 1.2) & (s.x % 7 < 3)] = 2.2
    for i in range(w // 12):
        x, y = r.integers(0, w), int(h * (.74 + .2 * r.random() ** 2))
        c = pal('5ab0ff', 'ffb65a', '7affc0')[r.choice(3, p=(.65, .25, .10))]
        s.c[y:y + 2, x:x + 2], s.glow[y:y + 2, x:x + 2] = c, 5
    return s


def money(seed):
    """One bundle of notes from above."""
    s = Skin(34, 16, seed)
    s.tone(np.clip(.6 + (s.blotch(5, seed) - .5) * .4 - .4 * ((s.x < 1) | (s.y < 1) | (s.x > 32) | (s.y > 14)), 0, 1), pal('1d3b2c', '3a6a4c', '7fae84', 'c9dfb8'), .4)
    q = np.hypot((s.x - 16.5) * .8, s.y - 7.5) < 4.6
    s.c[q] = pal('d8e8c4')[0]
    s.c[(np.hypot((s.x - 16.5) * .8, s.y - 7.5) < 2.4)] = pal('3a6a4c')[0]
    band = abs(s.x - 8) < 2.5
    s.c[band] = pal('efe0bb')[0]
    return s


class Suit(folk.Person):
    """White shirt, dark tie."""
    def tee(self, c):
        def paint(w, h):
            s = Skin(w, h, 4)
            s.tone(np.clip(.62 + (s.blotch(9, 3) - .5) * .4, 0, 1), pal('8e9cb0', 'c4cfdb', 'eef3f6', 'ffffff'), .4)
            x = abs(s.x - w / 2)
            tie = (x < 2.2 + s.y / h * 3.4) & (s.y > 2)
            s.tone(np.clip(.45 + ((s.x + s.y) % 6 < 2) * .4, 0, 1), pal('111a30', '25365c', '5f83b0'), .2, tie)
            return s
        return paint


MAN = dict(name='man', skin='fair', hair=pal('2a2430', '453b48', '675965', '8f7f86', 'bdaea9'), iris=('22324a', '5f8fc0'), locks=folk.swept, seed=9,
           coat=pal('39435a', '5a6680', '8290a8', 'aab7ca', 'd2dce8'), trousers=pal('2c3549', '465269', '68768f', '8f9cb2'), shoes=pal('0b0b10', '1c1a22', '3a3640', '7a7480'))
pull = lambda q, hand=(-.17, .33, .80): {**q, 'hands': {**q.get('hands', {}), 'R': hand}, 'curl': {'L': .7, 'R': .9}, 'points': {'R': (0, .5, -.9)}}
POSES = {
    **{f'walk{i}': (dict(yaw=90, **pull(folk.walk(i / 10))), CALM) for i in range(10)},
    **{f'free{i}': (dict(yaw=90, **folk.walk(i / 10)), CALM) for i in range(10)},
    **{f'run{i}': (dict(yaw=90, **pull(folk.run(i / 8), (-.17, .34, .92))), WORRY) for i in range(8)},
    'reach': (S(yaw=-66, lean=20, nod=6, hips=.66, hands={'L': (.10, -.40, .98), 'R': (-.12, -.42, .96)}, curl={'L': .3, 'R': .3}, feet={'L': (.10, -.10, 0), 'R': (-.10, .08, 0)}), CALM),
    'haul': (S(yaw=20, lean=8, twist=-20, nod=8, hips=.62, hands={'L': (.24, -.10, .80), 'R': (-.30, -.10, .78)}, curl={'L': .5, 'R': .9}, feet={'L': (.12, -.08, 0), 'R': (-.12, .04, 0)}), CALM),
    'sit': (S(yaw=24, hips=.42, lean=10, nod=20, hands={'L': (.12, -.32, .88), 'R': (-.12, -.32, .88)}, points={'L': (-.3, -.5, .8), 'R': (.3, -.5, .8)}, curl={'L': .5, 'R': .5}, feet={'L': (.12, -.38, 0), 'R': (-.12, -.34, 0)}), WORRY),
    'situp': (S(yaw=24, hips=.42, lean=2, nod=-14, look=-10, hands={'L': (.12, -.30, .84), 'R': (-.12, -.30, .84)}, points={'L': (-.3, -.5, .8), 'R': (.3, -.5, .8)}, curl={'L': .5, 'R': .5}, feet={'L': (.12, -.38, 0), 'R': (-.12, -.34, 0)}), FLAP),
    'stop': (S(yaw=70, lean=-12, nod=8, hips=.60, hands={'L': (.28, -.20, .98), 'R': (-.18, .32, .82)}, curl={'L': .1, 'R': .9}, feet={'L': (.10, -.34, 0), 'R': (-.10, .10, 0)}, toes={'L': 14}), FLAP),
    'stand': (S(yaw=62, lean=2, nod=4, hands={'L': (.24, -.05, .72), 'R': (-.18, .28, .80)}, curl={'R': .9}, feet={'L': (.10, -.04, 0), 'R': (-.10, .05, 0)}), WORRY),
    'sigh': (S(yaw=48, lean=10, nod=16, tilt=8, hands={'L': (.22, -.04, .70), 'R': (-.22, -.04, .70)}, feet={'L': (.10, -.04, 0), 'R': (-.10, .05, 0)}), S(eye='shut', brow='worry', mouth='press')),
    'brace': (S(yaw=70, lean=-16, nod=16, hips=.60, hands={'L': (.24, -.26, 1.22), 'R': (-.24, .20, .90)}, points={'L': (-.3, -.2, 1)}, palms={'L': (0, -1, 0)}, curl={'L': .1, 'R': .6}, feet={'L': (.10, -.30, 0), 'R': (-.10, .18, 0)}, toes={'L': 16}), WORRY)}
MANS = {
    'ball': (S(yaw=-52, hips=.30, lean=30, nod=2, hands={'L': (.12, -.38, .72), 'R': (-.12, -.38, .72)}, curl={'L': .6, 'R': .6}, feet={'L': (.10, -.26, .0), 'R': (-.10, -.24, .0)}), S(eye='wide', brow='worry', mouth='press')),
    'ball2': (S(yaw=-52, hips=.29, lean=33, nod=4, hands={'L': (.11, -.38, .73), 'R': (-.13, -.38, .71)}, curl={'L': .6, 'R': .6}, feet={'L': (.10, -.26, .0), 'R': (-.10, -.24, .0)}), S(eye='wide', brow='worry', mouth='oh')),
    'yes': (S(yaw=-52, hips=.30, lean=26, nod=-14, hands={'L': (.12, -.38, .72), 'R': (-.12, -.38, .72)}, curl={'L': .6, 'R': .6}, feet={'L': (.10, -.26, .0), 'R': (-.10, -.24, .0)}), S(eye='wide', brow='worry', mouth='press')),
    'yes2': (S(yaw=-52, hips=.30, lean=30, nod=24, hands={'L': (.12, -.38, .72), 'R': (-.12, -.38, .72)}, curl={'L': .6, 'R': .6}, feet={'L': (.10, -.26, .0), 'R': (-.10, -.24, .0)}), S(eye='shut', brow='worry', mouth='press')),
    'cling': (S(yaw=-90, lean=4, nod=-12, hands={'L': (.12, .20, 1.50), 'R': (-.12, .20, 1.52)}, points={'L': (0, .2, 1), 'R': (0, .2, 1)}, curl={'L': .9, 'R': .9}, feet={'L': (.10, -.16, .06), 'R': (-.10, .20, .10)}, toes={'L': -30, 'R': -40}), FLAP),
    'reach': (S(yaw=-80, lean=26, hips=.60, nod=-6, hands={'L': (.12, -.46, .92), 'R': (-.10, -.40, .96)}, curl={'L': .15, 'R': .15}, feet={'L': (.10, -.20, 0), 'R': (-.10, .14, 0)}), S(eye='open', brow='worry', mouth='smile')),
    'jumpy': (S(yaw=-76, lean=-20, hips=.62, nod=12, hands={'L': (.26, -.14, 1.36), 'R': (-.26, -.10, 1.38)}, points={'L': (.2, 0, 1), 'R': (-.2, 0, 1)}, curl={'L': .1, 'R': .1}, feet={'L': (.12, -.24, .06), 'R': (-.12, .06, .02)}), FLAP)}


class Port(Stage):
    """What every airport place shares: cold light, the two bags, you."""
    air = (.030, .044, .078)
    who = tuple(POSES)

    def more(self):
        self.pics = cutouts.sprites('port_you', lambda: folk.Person(**YOU), {k: POSES[k] for k in self.who}, P)

    def cases(self):
        self.a = {0: slab('money0', case(0, True), (0, 0, 0), .10, pixel=P), 1: slab('money1', case(1, True), (0, 0, 0), .10, pixel=P)}
        self.b = {k: slab(f'yours{k}', case(k), (0, 0, 0), .10, pixel=P) for k in range(4)}

    def put(self, bags, k, x, z=0., y=-.10, roll=0., sx=1., sz=1., left=False):
        for q, o in bags.items():
            o.hide_render = q != k
        o = bags[k]
        o.location, o.rotation_euler, o.scale = (x, y, z), (0, math.radians(roll), 0), (-sx if left else sx, 1, sz)

    def away(self, *many):
        for bags in many:
            for o in bags.values():
                o.hide_render = True

    def floor(self, x, w, y0=-3.4, d=5.2, size=34, seed=2, rough=.14):
        g = slab('floor', tiles(N(w), N(d), size, TILE, seed, rough), (x, y0, -.02), .02, pixel=P, tile=.004)
        g.rotation_euler = (math.radians(-90), 0, 0)

    def lampshade(self, x, z, y=.3, wide=.44, cord=1.4):
        """A steel lamp with a bright bulb, so the light comes from somewhere. z: the height of its rim."""
        w, h = N(wide), 15
        s = Skin(w + w % 2, h, 3)
        m = abs(s.x - s.w / 2 + .5)
        s.tone(np.clip(.78 - m / s.w * 1.1 + .25 * (s.y == h - 4), 0, 1), STEEL, .3)
        s.a = m < np.where(s.y < 3, 3, 4 + (s.y - 2) * (s.w / 2 - 4) / (h - 5))
        s.rough[:] = .3
        q = s.y > h - 4                                           # the bulb looks out under the rim
        s.a[q] = m[q] < s.w / 2 - 5
        s.c[q], s.glow[q] = pal('ffe2a8')[0], 9
        slab('shade', s, (x, y - .03, z - .03), .12, pixel=P)
        if cord:
            slab('cord', plate(2, N(cord), STEEL, 2, (0, 0), 0, .5), (x, y, z + .13), .02, pixel=P)

    def beam(self, name, x, z, w=2.2, h=2.9, c=(1, .74, .42), y=.3, k=.34):
        Y, X = np.mgrid[0:160, 0:160] / 160.
        b = np.clip(1 - abs(X - .5) * 2 / (.22 + Y * .78), 0, 1) ** .8 * (1 - Y) ** 1.1 * np.clip(Y * 14, 0, 1)
        return shine(name, b[..., None] * A(c), (x, y, z - h / 2), (w, h), k, flat=True, steps=0)

    def stream(self, name, n, color, t0, t1, seed=1, glow=.12, size=(5, 3)):
        """Notes that keep flying out while you run. where(birth) says where the bag was."""
        r = np.random.default_rng(seed)
        b = Bits(name, n, color, glow, .7)
        born, v, a, w = np.sort(r.uniform(t0, t1, n)), r.normal(0, 1, (n, 3)) * A((.7, .5, .6)) + A((.9, -.3, 2.0)), r.uniform(0, 7, n), r.normal(0, 8, n)

        def put(t, where):
            T = np.maximum(t - born, 0)
            on = (t > born)
            p = A([where(q) for q in born])
            q = A([self.fall(p[i:i + 1], v[i:i + 1], T[i] if on[i] else 0., 2.0, .012, 1.3)[0][0] for i in range(n)])
            q[~on, 2] = -5
            k = np.where(q[:, 2] < .013, 0, 1)
            an = a + w * T * k
            f = np.abs(np.cos(a * 2 + w * .8 * T * k)) * .8 + .2
            b.set(q, np.stack([np.cos(an), .3 * np.sin(an), np.sin(an)], 1) * P * size[0] / 2, np.stack([-np.sin(an), .3 * np.cos(an), np.cos(an)], 1) * (P * size[1] / 2 * f)[:, None])
        return put


class Belt(Port):
    who = ('reach', 'haul') + tuple(f'walk{i}' for i in range(10))

    def build(self):
        slab('wall', plate(N(9), N(3.6), BLUE, 1, (84, 0), .4, .46), (0, 1.0, 0), .05, pixel=P)
        slab('rail', plate(N(9), N(.10), STEEL, 3, (0, 0), .4, .8), (0, .95, 1.12), .06, pixel=P)
        self.floor(0, 9, rough=.12)
        slab('front', plate(N(9), N(.44), STEEL, 6, (96, 0), .5, .55, .3), (0, .10, 0), .06, pixel=P)
        slab('lip', plate(N(9), N(.045), STEEL, 7, (0, 0), .2, .9, .2), (0, .06, .44), .10, pixel=P)
        rub = plate(N(.42), N(.60), pal('0a0d14', '141a26', '222a38', '39424f'), 8, (0, 0), .3, .5, .6)
        rub.c[(rub.x < 2)] = pal('05070c')[0]
        self.seg = []
        for i in range(22):
            o = slab(f'seg{i}', rub, (0, .12, .47), .012, pixel=P)
            o.rotation_euler = (math.radians(-90), 0, 0)
            self.seg.append(o)
        # the box the bags come out of, with rubber strips on its open side
        box = plate(N(1.6), N(1.30), STEEL, 9, (0, 0), .5, .5, .3)
        hz = (box.y > box.h - 24) & (box.y < box.h - 10)
        box.c[hz] = np.where((((box.x + box.y) // 8) % 2 == 0)[..., None], pal('e0a02c')[0], pal('161a24')[0])[hz]
        box.c[(box.y < 2) | (box.x > box.w - 3)] = STEEL[4]
        slab('box', box, (-3.20, -.02, .30), .10, pixel=P)
        slab('boxtop', plate(N(1.6), N(.05), STEEL, 10, (0, 0), .3, .9), (-3.20, .02, 1.60), .70, pixel=P)
        slab('dark', plate(N(.10), N(1.2), pal('04060b', '080c15', '0d1422'), 9, (0, 0), 0, .4), (-2.44, .60, .46), .02, pixel=P)
        self.flaps = [slab(f'flap{i}', plate(4, N(1.06), pal('1a2230', '2c3848', '445364', '6b7c8c'), 11 + i, (0, 0), .3, .6, .5), (-2.42, .06 + i * .085, .50), .075, pixel=P) for i in range(6)]
        slab('sign', writing(['MANY BAGS', 'LOOK ALIKE.'], 2, 156, 62, ink=pal('ffb65a')[0], ground=pal('0a0f1a', '101828', '182238'), glow=.3, light=3.0), (.18, .80, 1.95), .06, pixel=P)
        for x in (-.55, .92):
            slab('hang', plate(2, N(1), STEEL, 2, (0, 0), 0, .5), (x, .84, 2.68), .02, pixel=P)
        BAG = ((34, 46, pal('101c30', '1d3350', '305277', '5480a0'), 21), (46, 36, pal('1a1f2c', '313a4c', '56637a', '8a99aa'), 22), (30, 52, pal('0f2a30', '1c4a52', '2f7078', '5fa5a5'), 23), (40, 40, pal('231c3a', '3b3260', '5d538c', '8f86b8'), 24))
        self.other = [slab(f'bag{i}', bag(*q), (0, .30, .48), .16, pixel=P) for i, q in enumerate(BAG)]
        self.cases()
        for x in (-1.9, .9):
            self.beam(f'beam{x}', x, 2.62, h=2.62, k=.24)
            self.lampshade(x, 2.62)
        self.lamp('top', (.9, -.7, 3.4), (.7, .4, .5), .6, 150, (1, .78, .50))
        self.lamp('fill', (0, -3.6, 3.6), (0, .4, .8), 2, 130, (.56, .74, 1))
        self.lamp('left', (-1.6, -.9, 3.2), (-2.0, .4, .6), .6, 120, (1, .74, .44))
        self.lamp('sign', (.18, .35, 2.2), (.18, .2, .5), .5, 16, (1, .66, .30))
        self.rims(face=52)
        self.you = Actor(self, 'you', self.pics)

    def roll(self, t, v=.95):
        for i, o in enumerate(self.seg):
            o.location.x = (i * .42 + v * t) % (22 * .42) - 4.6

    def grab(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        v = .95
        self.roll(t, v)
        for o, x0 in zip(self.other, (-1.25, 1.15, -2.05, 2.0)):
            o.location.x = x0 + v * t
            o.rotation_euler = (0, math.radians(1.2 * math.sin(h * 9 + x0 * 5)), 0)
        TAKE = .62
        if t < TAKE:
            x = -.62 + v * t
            self.put(self.a, 0, x, .48, .22, roll=1.5 * math.sin(h * 11))
            self.you.show('reach', .56 - .06 * SM(t / .5), y=-.12)
            self.follow(.5, -.12)
        elif t < TAKE + .26:                                       # off the belt in one swing
            u = SM((t - TAKE) / .26)
            self.put(self.a, 0, -.03 + .22 * u, .48 * (1 - u) + .42 * math.sin(u * math.pi) * .6, .22 - .62 * u, roll=-24 * math.sin(u * math.pi))
            self.you.show('haul', .52, y=-.20)
            self.follow(.5, -.2)
        else:
            q = h - TAKE - .26
            x = .55 + 1.35 * q
            self.you.show(f'walk{int(q * 12) % 10}', x, y=-.24)
            self.put(self.a, 0, x - .60, .012 * (int(q * 12) % 2), -.40, roll=24)
            self.follow(x, -.24)
        # and here comes the other one
        c = t - 1.62
        self.away(self.b)
        if c > 0:
            x = -2.62 + .95 * c * .95
            hush = 1 if c > .95 else 0
            wob = 1.6 * math.sin(h * 11) + (4 * math.sin(h * 40) if c > 1.0 else 0)
            self.put(self.b, hush, x, .48, .20, roll=wob, sx=1 + .03 * math.sin(h * 30) * hush)
        for i, o in enumerate(self.flaps):
            q = c - .10 - .015 * i
            an = math.radians(58 * SM(q / .30) if q < .95 else 58 * math.exp(-(q - .95) * 2.6) * math.cos((q - .95) * 9))
            o.location.x, o.location.z, o.rotation_euler = -2.42 + 1.06 * math.sin(an), 1.56 - 1.06 * math.cos(an), (0, -an, 0)
        u = SM((t - .95) / .85)
        cx = -.10 + .30 * SM(t / .9) * (1 - u) - 2.20 * u
        self.look((cx + .2, -3.9 + .1 * t + 1.0 * SM((t - 1.9) / 1.0), 1.10 - .1 * u), (cx, .3, 1.28 - .38 * SM((t - 1.7) / .8)), 38, 2.8, roll=-2.5 * (1 - SM(t / .5)), focus=4.1 - 1.0 * SM((t - 1.9) / 1.0))


class Stall(Port):
    """A bathroom stall, through your own eyes."""
    who = ()

    def more(self):
        pass

    def build(self):
        d = plate(N(.72), N(1.72), BLUE, 3, (0, 0), .5, .52, .3)
        for x0, y0, k in ((20, 60, 9), (36, 84, 6), (14, 100, 7)):       # scratches left by other people
            q = (abs((d.x - x0) * .6 + (d.y - y0)) < .8) & (abs(d.x - x0) < k)
            d.c[q] = STEEL[3]
        q = (abs(d.x - 53) < 4) & (abs(d.y - 78) < 6)
        d.c[q], d.c[q & (abs(d.y - 78) < 2)] = STEEL[4], pal('e2383a')[0] * .5
        slab('door', d, (0, 1.02, .22), .03, pixel=P)
        for x in (-.52, .52):
            slab('post', plate(N(.30), N(2.2), BLUE, 5, (0, 0), .3, .40), (x, 1.02, 0), .05, pixel=P)
        slab('left', plate(N(1.7), N(1.95), BLUE, 6, (0, 0), .5, .48), (-.56, .3, .16), .03, turn=90, pixel=P)
        slab('right', plate(N(1.7), N(1.95), BLUE, 7, (0, 0), .5, .48), (.56, .3, .16), .03, turn=-90, pixel=P)
        self.floor(0, 4, -1, 4.2, 22, rough=.2)
        slab('far', tiles(N(5), N(3.4), 14, TILE, 6, .2, .5), (0, 2.6, 0), .05, pixel=P)
        self.lamp('tube', (0, 1.6, 2.6), (0, .5, .7), .9, 60, (.70, .86, 1))
        self.lamp('own', (0, -.1, 2.3), (0, .8, .7), .5, 26, (1, .84, .62))
        self.lamp('gold', (0, .40, .80), None, .06, 0, (.80, 1, .50))
        self.lamps['gold'] = (self.lamps['gold'][0], 2.4)
        self.lamp('phone', (0, .02, 1.05), None, .03, 0, (.60, .82, 1))
        self.lamps['phone'] = (self.lamps['phone'][0], .42)
        # the open bag on your knees: a tray and a lid
        w, l, pix = 92, 66, .006
        out = Skin(w, l, 4)
        out.tone(np.clip(.62 + (out.blotch(12, 3) - .5) * .3 - .22 * (out.x % 12 == 5) + .12 * (out.x % 12 == 6), 0, 1), RED, .4)
        e = (out.x < 3) | (out.y < 3) | (out.x > w - 4) | (out.y > l - 4)
        out.c[e & ((out.x + out.y) % 2 == 0)], out.c[e & ((out.x + out.y) % 2 == 1)] = STEEL[4], RED[0]
        out.a = ~((np.minimum(out.x, w - 1 - out.x) + np.minimum(out.y, l - 1 - out.y)) < 3)
        inn = Skin(w, l, 5)
        inn.tone(np.clip(.5 + (inn.blotch(12, 3) - .5) * .3 + .15 * (((inn.x + inn.y) % 12 == 0) | ((inn.x - inn.y) % 12 == 0)), 0, 1), pal('12182a', '1e2842', '2f3d5e'), .4)
        inn.c[e & ((inn.x + inn.y) % 2 == 0)], inn.c[e & ((inn.x + inn.y) % 2 == 1)] = STEEL[4], RED[0]
        inn.a = out.a
        side = Skin(w, 22, 6)
        side.tone(np.clip(.5 + (side.blotch(9, 3) - .5) * .3, 0, 1), RED, .4)
        W, L = w * pix, l * pix
        Y0, Z0 = .30, .56
        base = slab('base', inn, (0, Y0, Z0), .01, pixel=pix)
        base.rotation_euler = (math.radians(-90), 0, 0)
        slab('front', side, (0, Y0, Z0), .012, pixel=pix)
        slab('back', side, (0, Y0 + L - .012, Z0), .012, pixel=pix)
        for sx in (-1, 1):
            q = Skin(l, 22, 6)
            q.tone(np.clip(.45 + (q.blotch(9, 3) - .5) * .3, 0, 1), RED, .4)
            slab('sd', q, (sx * W / 2, Y0 + L / 2, Z0), .012, turn=90, pixel=pix)
        self.lid = bpy.data.objects.new('lid', None)
        self.s.collection.objects.link(self.lid)
        self.lid.location = (0, Y0 + L, Z0 + .135)
        for name, sk, y in (('lid_in', inn, -.012), ('lid_out', out, .0)):
            o = slab(name, sk, (0, y, 0), .012, pixel=pix)
            o.parent = self.lid
        # money, to the top
        r = np.random.default_rng(3)
        self.cash = []
        for j in range(5):
            for i in range(3):
                for k in (0, 1):
                    if k and r.random() < .30:
                        continue
                    o = slab(f'cash{j}{i}{k}', money(int(j * 7 + i * 3 + k)), (0, 0, 0), .026, pixel=.0048)
                    m = ((i - 1) * .172 + r.normal(0, .006), Y0 + .030 + j * .074 + r.normal(0, .004), Z0 + .062 + k * .030 + r.random() * .006)
                    o.rotation_euler = (math.radians(-90 + r.normal(0, 3)), 0, 0)
                    o.location = m
                    self.cash.append((o, V(m)))
        legs = folk.Person('legs', shoes=WHITE)
        legs.pose(at=(0, .06, 0), yaw=180, hips=.42, feet={'L': (.13, -.42, 0), 'R': (-.13, -.42, 0)})
        for k in list(legs.parts):
            if not k.startswith(('leg', 'shoe', 'sole', 'roll', 'tongue')):
                legs.parts[k].o.hide_render = True
        self.me = folk.Person('me', lower=False)
        for k in list(self.me.parts):
            if not k.startswith(('sleeve', 'cuff', 'palm', 'finger')):
                bpy.data.objects.remove(self.me.parts.pop(k).o)
        self.me.fixed = {}
        # the phone and its three messages
        self.phone = []
        for i, rows in enumerate((['I HAVE', 'YOURS.'], ['PLEASE.'], ['PLEASE.', 'TAKE IT', 'BACK.'])):
            s = self.screen(rows, i)
            self.phone.append(slab(f'phone{i}', s, (0, 0, 0), .010, pixel=.00125))

    def screen(self, rows, seed):
        s = writing(rows, 2, 108, 176, ink=INK, ground=pal('0c1526', '14233c', '1d3252'), glow=.9, light=.7)
        inkq = s.up == 0
        rows_y = np.flatnonzero(inkq.any(1))
        bub = (s.y > rows_y[0] - 9) & (s.y < rows_y[-1] + 10) & (s.x > 5) & (s.x < 102)
        bub &= ~(((s.x < 8) | (s.x > 99)) & ((s.y < rows_y[0] - 6) | (s.y > rows_y[-1] + 7)))
        s.c[bub & ~inkq], s.glow[bub & ~inkq] = pal('cfe6ff')[0], 1.5
        s.glow[inkq] = .2
        top = (s.y > 8) & (s.y < 12) & (abs(s.x - 54) < 16) & (s.x % 5 != 0)
        s.c[top], s.glow[top] = GLOW, 1.2
        rim = (s.x < 4) | (s.x > 103) | (s.y < 4) | (s.y > 171)
        s.c[rim], s.glow[rim], s.rough[rim] = STEEL[0], 0, .2
        s.a = ~((np.minimum(s.x, 107 - s.x) + np.minimum(s.y, 175 - s.y)) < 5)
        s.rough[:] = np.where(rim, .2, .35)
        return s

    def hands(self, R, L, pr=(.2, 1, -.35), pl=(-.2, 1, -.35), cr=.35, cl=.35, palm=None):
        """Your own two hands, in the room's measures."""
        loc = lambda p: (-p[0], -p[1], p[2] + .10)
        self.me.pose(at=(0, -.12, -.10), yaw=180, lean=12, hands={'R': loc((R[0], R[1] + .12, R[2])), 'L': loc((L[0], L[1] + .12, L[2]))},
                     elbows={'R': (-.9, .3, -.7), 'L': (.9, .3, -.7)}, points={'R': (-pr[0], -pr[1], pr[2]), 'L': (-pl[0], -pl[1], pl[2])},
                     palms=palm or {'R': (0, -.3, -1), 'L': (0, -.3, -1)}, curl={'R': cr, 'L': cl})

    def open(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        u = np.interp(h, (.42, .62, .78, .95), (0, 1.08, .96, 1))
        self.lid.rotation_euler = (math.radians(90 - 100 * u), 0, 0)      # flat shut, then leaning on the door
        lift = .16 * SM((h - .36) / .3)
        flinch = SM((h - .72) / .16) * (1 - .55 * SM((h - 1.5) / .5))
        for q in self.phone:
            q.hide_render = True
        self.level('gold', u)
        self.level('phone', 0)
        z = .80 + lift
        self.hands((.20 + .10 * flinch, .24 + .20 * lift - .06 * flinch, z + .02 * flinch), (-.20 - .10 * flinch, .24 + .20 * lift - .06 * flinch, z + .02 * flinch),
                   pr=(-.15, 1, .25 * flinch - .15), pl=(.15, 1, .25 * flinch - .15), cr=.5 - .4 * flinch, cl=.5 - .4 * flinch)
        for i, (o, m) in enumerate(self.cash):
            o.location = m + V((0, 0, .02 * max(0, math.sin((h - .6) * 9)) * (h > .6) * (h < .95)))
        push = SM(t / 2.8)
        self.look((0, -.22 + .10 * push, 1.30 - .08 * push), (0, .50, .66 + .03 * push), 26, 5, focus=.90, roll=1.2 * math.sin(t * 1.1), t=t)

    def ring(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        self.lid.rotation_euler = (math.radians(-10), 0, 0)
        buzz = (.003 * (-1) ** int(h * 24)) * ((h % 1.0) < .55) * (h < 1.1)
        k = 0 if t < 2.35 else 1 if t < 3.1 else 2
        up = SM((h - .62) / .34)
        jab = .006 * ((2.35 < t < 2.5) or (3.1 < t < 3.25)) * (-1) ** int(t * 24)
        for i, o in enumerate(self.phone):
            o.hide_render = i != k
            a = V((.04, .47, .690))
            b = V((-.008, .185, 1.035))
            p = a.lerp(b, up) + V((buzz + jab, 0, 0))
            o.location, o.rotation_euler = p, (math.radians(-78 + 56 * up), 0, math.radians(10 * (1 - up) + buzz * 900))
        self.level('gold', 1 - .6 * up)
        self.level('phone', .5 + .5 * up + .6 * (2.35 < t < 2.5 or 3.1 < t < 3.25))
        flick = 1 if t < 3.5 else .15 + .85 * (math.sin(t * 55) > .2)
        self.level('own', flick)
        self.level('tube', flick)
        g = SM((h - .15) / .4)
        rest = A((.30, .10, .84))
        at = A((.06, .33, .74)) * (1 - up) + A((.082, .245, .985)) * up
        R = rest * (1 - g) + at * g
        self.hands(tuple(R), (-.34, .02, .80), pr=(-.45 * up - .1, 1 - .85 * up, -.3 + 1.2 * up), cr=[.35] + [.45 - .42 * up] * 4, palm={'R': (-.25 * up, 1.0 * up, -1 + .95 * up), 'L': (0, -.3, -1)})
        self.look((0, -.12, 1.22 + .02 * up), (0, .50 - .20 * up, .70 + .34 * up), 26 + 4 * up, 5, focus=.75 - .42 * up, roll=1.0 * math.sin(t * 1.3), t=t)


class Row(Port):
    """The bathroom from the front. The lights go out, one by one, toward you."""
    who = ('sit', 'situp')
    X = (-2.6, -1.56, -.52, .52)

    def build(self):
        slab('wall', tiles(N(8), N(3.4), 14, TILE, 6, .25, .52), (-1.0, 1.0, 0), .05, pixel=P)
        self.floor(-1, 8, size=22, rough=.12)
        slab('beam', plate(N(5.6), N(.10), STEEL, 3, (0, 0), .3, .6), (-1.0, -.02, 1.95), .06, pixel=P)
        self.tube, self.halo = [], []
        for i, x in enumerate(self.X):
            for sx in (-.52, .52)[:1 + (i == 3)]:
                slab('post', plate(N(.12), N(1.95), BLUE, 5 + i, (0, 0), .3, .55), (x + sx, 0, 0), .05, pixel=P)
            if i < 3:
                d = plate(N(.90), N(1.60), BLUE, 13 + i, (0, 0), .5, .56, .3)
                q = (abs(d.x - 64) < 4) & (abs(d.y - 70) < 6)
                d.c[q] = STEEL[4]
                slab('door', d, (x, .02, .24), .03, pixel=P)
            tube = Skin(N(.62), N(.055), 3)
            tube.c[:], tube.glow[:] = pal('ffe2b0')[0], 7
            off = Skin(N(.62), N(.055), 3)
            off.tone(.5 + 0 * off.x, STEEL, .4)
            self.tube.append((slab('on', tube, (x, .30, 2.62), .04, pixel=P), slab('off', off, (x, .30, 2.62), .04, pixel=P)))
            slab('box', plate(N(.76), N(.06), STEEL, 4, (0, 0), .3, .5), (x, .28, 2.68), .10, pixel=P)
            self.lamp(f't{i}', (x, -.55, 2.60), (x, .20, .7), .5, 62, (1, .82, .56))
            self.halo.append(self.beam(f'b{i}', x, 2.62, 1.7, 2.6, k=.30, y=.24))
        seat = plate(N(.44), N(.42), WHITE, 9, (0, 0), .1, .5, .2)
        slab('seat', seat, (.52, .50, 0), .2, pixel=P)
        roll = Skin(12, 12, 3)
        roll.tone(np.clip(.8 - np.hypot(roll.x - 5.5, roll.y - 5.5) / 14, 0, 1), WHITE, .3)
        roll.a = np.hypot(roll.x - 5.5, roll.y - 5.5) < 6
        slab('roll', roll, (.90, .60, .74), .08, pixel=P)
        self.cases()
        self.rims(cold=(.50, .75, 1), face=26)
        self.lamp('phone', (.42, -.46, 1.0), None, .04, 3.2, (.60, .82, 1))
        self.lamp('fill', (-.6, -3.6, 3.0), (-.4, .4, .9), 1.8, 60, (.50, .70, 1))
        slab('dark', plate(N(9), N(1.4), STEEL, 6, (0, 0), .3, .2), (-1, .94, 3.1), .05, pixel=P)
        self.you = Actor(self, 'you', self.pics)
        self.drip = self.scraps('sparks', 60, pal('bfe0ff')[0].tolist(), (0, .2, 2.55), (.2, .04, .02), ((.5, .3, .5), (0, -.3, -.2)), glow=6, big=1, g=3)

    def dark(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        OUT = (.30, .75, 1.20, 1.72)
        last = None
        for i, (on, off) in enumerate(self.tube):
            q = t - OUT[i]
            k = 1 if q < -.14 else .3 + .7 * (math.sin(q * 90) > 0) if q < 0 else 0
            on.hide_render, off.hide_render = k < .5, k >= .5
            self.level(f't{i}', k)
            power(self.halo[i], .30 * k)
            last = i if q > 0 else last
        self.drip(t - OUT[last] if last is not None else 0, (self.X[last or 0], 0, 0))
        self.away(self.b)
        self.put(self.a, 0, .80, 0, -.02, roll=0)
        self.you.show('sit' if t < OUT[1] else 'situp', .52, y=.12)
        self.follow(.52, .12)
        end = SM((t - OUT[3]) / .1)
        self.level('warm', .7 * (1 - end))
        self.level('cold', 1 - .4 * end)
        self.level('face', 1 - .8 * end)
        self.level('phone', 1 + 1.4 * end)
        cx = np.interp(t, (0, .5, 1.6, 2.2), (-1.95, -1.55, .34, .46))
        self.look((cx + .1, -3.9 + .9 * SM((t - 1.2) / 1.0), 1.16), (cx, .2, 1.36 - .28 * SM((t - 1.2) / .9)), 36, 2.8, focus=3.9 - .9 * SM((t - 1.2) / 1.0), t=t)


class Hall(Port):
    """The run. Every screen in the airport is him."""
    who = tuple(f'run{i}' for i in range(8))
    SCREEN = ((1.3, ['KEEP', 'THE', 'MONEY.']), (4.9, ['IT', 'KNOWS']), (8.3, ["I'M", 'NOT', 'YOU.']), (12.1, ['HURRY.']))
    SPEED = 3.35

    def more(self):
        super().more()
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.things = {'seat': c('modular_street_seating', wide=1.6), 'bin': c('metal_trash_can', size=.80), 'cart': c('CoffeeCart_01', size=1.9, turn=12), 'plant': c('potted_plant_04', size=1.0), 'wet': c('WetFloorSign_01', size=.62)}

    def build(self):
        slab('glass', pane(N(20), N(4.2), 122), (7, 1.5, 0), .08, pixel=P)
        slab('out', apron(1100, 300), (7, 6.2, -1.2), .02, pixel=.030)
        self.floor(7, 20, size=40, rough=.10)
        slab('ceil', plate(N(20), N(1.5), STEEL, 6, (122, 28), .3, .30), (7, .9, 3.62), .3, pixel=P)
        for k, x, y in (('seat', .2, .95), ('seat', 3.2, .95), ('plant', 2.1, 1.05), ('bin', 6.7, .9), ('seat', 6.0, 1.0), ('cart', 9.9, .85), ('plant', 11.4, 1.0), ('seat', 13.6, .95), ('wet', 4.5, .35)):
            slab(k, self.things[k], (x, y, 0), .06, pixel=P)
        self.pillar = [slab('pillar', plate(N(.22), N(4), pal('070b15', '0d1526', '162238'), 8, (0, 60), .3, .4), (x, -1.35, 0), .2, pixel=P) for x in (3.05, 10.2)]
        self.sc = []
        for i, (x, rows) in enumerate(self.SCREEN):
            f = plate(134, 92, STEEL, 20 + i, (0, 0), .3, .4)
            slab('back', f, (x, .56, 1.86), .05, pixel=P)
            for sx in (-.5, .5):
                slab('hang', plate(3, N(.8), STEEL, 2, (0, 0), 0, .5), (x + sx, .60, 2.94), .02, pixel=P)
            a = slab('list', flights(126, 84, i), (x, .53, 1.91), .02, pixel=P)
            b = slab('says', writing(rows, 2, 126, 84, ink=PALE, ground=pal('0f2f5c', '17458a', '2461b4'), glow=1.1, light=3.4), (x, .53, 1.91), .02, pixel=P)
            self.sc.append((a, b))
        self.LAMP = [x for x in np.arange(-1.6, 16, 2.6)]
        self.cone = [self.beam(f'c{i}', x, 3.20, 2.4, 3.2, k=.30, y=.66) for i, x in enumerate(self.LAMP)]
        for x in self.LAMP:
            self.lampshade(x, 3.20, .66, .52)               # behind the screens, so that the words stay clear
        self.lamp('hall', (0, -.6, 3.4), None, .05, 150, (1, .76, .46))
        self.lamp('hall2', (0, -.6, 3.4), None, .05, 150, (1, .76, .46))
        self.lamp('screen', (0, .1, 2.3), None, .05, 16, (.45, .70, 1))
        self.lamp('sky', (0, -3.4, 4.6), (0, .6, 1), 1.6, 150, (.48, .66, 1))
        self.rims(face=40)
        self.cases()
        self.away(self.b)
        self.you = Actor(self, 'you', self.pics, ghosts=self.who, color=(1, .56, .10))
        self.notes = self.stream('notes', 150, pal('a9d09a')[0].tolist(), .5, 4.6)

    def where(self, t):
        return -1.2 + self.SPEED * t

    def run(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        x = self.where(h)
        i = int(h * 15) % 8
        self.you.show(f'run{i}', x, y=-.22)
        self.you.ghost(f'run{(i - 1) % 8}', x - .26, y=-.22, how=.14)
        self.put(self.a, 1 if t > .5 else 0, x - .66, .05 * abs(math.sin(h * 17)), -.34, roll=30 + 9 * math.sin(h * 13))
        self.notes(t, lambda b: (self.where(b) - .55, -.36, .55))
        self.follow(x, -.22)
        near = min(range(len(self.SCREEN)), key=lambda k: abs(self.SCREEN[k][0] - x - .5))
        for k, (a, b) in enumerate(self.sc):
            d = x - self.SCREEN[k][0]
            said = d > -1.75 or (d > -2.0 and int(t * 24) % 2)
            a.hide_render, b.hide_render = said, not said
        self.lamps['screen'][0].location.x = self.SCREEN[near][0]
        # the dark runs after you
        edge = x - 1.5 + .5 * SM((t - 3.6) / 1.2)
        lit = [q for q in self.LAMP if q > edge]
        for k, q in enumerate(self.LAMP):
            power(self.cone[k], .30 if q > edge else 0)
        for name, k in (('hall', 0), ('hall2', 1)):
            self.lamps[name][0].location.x = lit[min(k, len(lit) - 1)]
        self.lamps['sky'][0].location.x = x + .6
        surge = .30 * math.sin(t * 2.4)
        cx = x + .22 + surge
        self.look((cx - .25, -3.75, .92 + .06 * math.sin(h * 15)), (cx, .3, 1.50), 30, 3.5, roll=-3 + 2.5 * math.sin(t * 1.9), focus=3.7, shake=.008, t=t)


class Gate(Port):
    """An empty gate at night. He sits as far away from it as he can."""
    who = tuple(f'run{i}' for i in range(8)) + ('stop', 'stand', 'sigh', 'brace') + tuple(f'free{i}' for i in range(10))

    def more(self):
        super().more()
        self.mans = cutouts.sprites('port_man2', lambda: Suit(**MAN), MANS, P)
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.things = {'seat': c('modular_street_seating', wide=1.6), 'bin': c('metal_trash_can', size=.80), 'plant': c('potted_plant_04', size=1.0)}

    def build(self):
        slab('glass', pane(N(11), N(4.2), 122), (0, 1.5, 0), .08, pixel=P)
        slab('out', apron(900, 300, 8), (0, 6.2, -1.2), .02, pixel=.030)
        self.floor(0, 11, size=40, rough=.10)
        slab('ceil', plate(N(11), N(1.5), STEEL, 6, (122, 28), .3, .30), (0, .9, 3.62), .3, pixel=P)
        slab('sign', writing(['GATE 13'], 2, 120, 34, ink=pal('ffb65a')[0], ground=pal('0a0f1a', '101828', '182238'), glow=.3, light=2.6), (.1, .80, 2.72), .06, pixel=P)
        self.seats = [slab('seat', self.things['seat'], (x, .62, 0), .06, pixel=P) for x in (-2.3, -.65, 1.12)]
        slab('plant', self.things['plant'], (2.75, .7, 0), .06, pixel=P)
        slab('bin', self.things['bin'], (-1.42, .8, 0), .06, pixel=P)
        self.lampshade(.1, 2.50, .52, .60, 0)                      # bolted under the sign
        for x in (-.10, .30):
            slab('arm', plate(3, N(.14), STEEL, 2, (0, 0), 0, .5), (x, .56, 2.60), .02, pixel=P)
        self.cone = self.beam('cone', .1, 2.50, 2.2, 2.5, k=.42, y=.50)
        self.warm = self.beam('warm', .1, 2.50, 2.2, 2.5, (1, .72, .38), k=0, y=.24)
        self.lamp('spot', (0, -.45, 2.62), None, .05, 95, (1, .78, .50))
        self.lamp('gold', (0, -.25, 2.62), None, .05, 0, (1, .70, .38))
        self.lamps['gold'] = (self.lamps['gold'][0], 130)
        self.lamp('sky', (0, -3.4, 4.6), (0, .6, .6), 1.8, 230, (.48, .66, 1))
        self.lamp('out', (2.4, 1.0, 2.0), (1.4, 0, .6), .8, 80, (.44, .66, 1))
        self.rims(face=120)
        self.cases()
        self.you = Actor(self, 'you', self.pics)
        self.man = Actor(self, 'man', self.mans)
        self.wind = Bits('wind', 160, pal('c8dcf0')[0].tolist(), 1.0)
        self.paper = Bits('paper', 60, pal('d8e4ee')[0].tolist(), .1, .7)
        self.w = np.random.default_rng(4).random((220, 4))
        self.notes = self.scraps('notes', 90, pal('a9d09a')[0].tolist(), (.9, -.2, .5), (.12, .05, .1), ((.9, .5, .7), (-.6, -.4, 1.9)), glow=.12, big=4, g=1.3, drag=2)

    def suck(self, k, t, mouth=(0, -.12, .52)):
        """Air, dust and paper rushing into the bag."""
        m, w = A(mouth), self.w
        n = 160
        ph = (w[:n, 0] + t * (1.1 + w[:n, 1])) % 1
        an, r = w[:n, 2] * 2 * math.pi, 2.3 * (1 - ph) ** 1.3
        p = m + np.stack([np.cos(an) * r, -.1 + 0 * r, np.sin(an) * r * .62 + .25 * r], 1)
        p[:, 2] = np.maximum(p[:, 2], .02)
        d = m - p
        d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6
        self.wind.o.hide_render = k <= 0
        self.wind.set(p, d * (.10 * k * (1.1 - ph))[:, None], np.stack([-d[:, 2], 0 * ph, d[:, 0]], 1) * .003)
        n = 60
        ph = (w[160:, 0] + t * (.5 + .4 * w[160:, 1])) % 1
        an, r = w[160:, 2] * 2 * math.pi + ph * 3, 1.9 * (1 - ph)
        p = m + np.stack([np.cos(an) * r, -.12 + 0 * r, np.sin(an) * r * .5 + .2 * r], 1)
        p[:, 2] = np.maximum(p[:, 2], .02)
        a = w[160:, 3] * 7 + t * 9
        self.paper.o.hide_render = k <= 0
        self.paper.set(p, np.stack([np.cos(a), .3 * np.sin(a), np.sin(a)], 1) * P * 2 * k, np.stack([-np.sin(a), .3 * np.cos(a), np.cos(a)], 1) * P * 1.4 * k)

    def base(self):
        self.away(self.a, self.b)
        self.you.hide()
        self.man.hide()
        self.notes(0)
        for o, x in zip(self.seats, (-2.3, -.65, 1.12)):
            o.location.x, o.rotation_euler = x, (0, 0, 0)

    def meet(self, t):
        self.base()
        h = math.floor(t * 12 + 1e-6) / 12
        BIG = 3.95
        k = SM((t - BIG) / .35)
        breath = math.sin(h * 5.2)
        # the bag
        m = 1 if t < BIG else 2 if t < BIG + .17 else 3
        self.put(self.b, m, 0 + (.012 * (-1) ** int(h * 12) * k), 0, -.10, roll=1.6 * breath * (1 - k) + 5 * k * math.sin(h * 26), sx=1 + .030 * breath + .10 * k, sz=1 - .020 * breath + .05 * k)
        self.suck(k, t)
        # him
        if t < BIG + .1:
            yes = 2.95 < t < 3.75
            pose = ('yes', 'yes2')[int(h * 7) % 2] if yes else ('ball', 'ball2')[int(h * 12) % 2]
            self.man.show(pose, 1.06, .40, .42)
            fx = 1.06
        else:                                                      # holding on to the seat, feet in the air
            u = SM((t - BIG - .1) / .22)
            self.man.show('cling', 1.24 - .10 * u, .62 + .10 * u + .03 * math.sin(h * 20), .30, roll=-62 * u + 4 * math.sin(h * 23))
            fx = .95
        # you
        q = h - 1.72
        if q > 0:
            x = -2.52 + 3.3 * q
            if x < -1.04:
                i = int(h * 15) % 8
                self.you.show(f'run{i}', x, y=-.2)
                self.put(self.a, 0, x - .66, .05 * abs(math.sin(h * 17)), -.32, roll=30)
            else:
                s = q - (1.48 / 3.3)
                x = -1.04 + .24 * SM(s / .22)
                pose = 'stop' if s < .5 else 'stand' if t < BIG + .06 else 'brace'
                self.you.show(pose, x + (.05 * k), y=-.2, roll=3 * k * math.sin(h * 19))
                self.put(self.a, 0, x - .52, 0, -.32, roll=14 if s < .5 else 0)
            self.follow(x if t < 2.9 else x * .6 + fx * .4, -.2)
        else:
            self.follow(fx if t < 1.1 else .1, -.1)
        for o, x in zip(self.seats, (-2.3, -.65, 1.12)):
            o.location.x += (-.10 * np.sign(x) * k + .012 * math.sin(h * 30 + x) * k)
        f = 1 if (t < .4 or t > .55) and not (1.55 < t < 1.66) else .2
        f = f * (1 - .55 * k * (math.sin(h * 40) > 0))
        self.level('spot', f)
        power(self.cone, .42 * f)
        self.level('gold', 0)
        power(self.warm, 0)
        a = SM((t - .85) / .50)
        b = SM((t - 1.8) / .7)
        cx = 1.00 * (1 - a) + .06 * a + .08 * b
        z = 3.5 * (1 - a) + 3.6 * a + .55 * b - .35 * k
        self.look((cx + .2, -z, .98 + .1 * b), (cx, .3, 1.02 + .20 * b), 38 - 5 * b, 2.8, roll=-2 + 2 * a + 3 * k * math.sin(t * 9), focus=z - .1, shake=.022 * k, t=t)

    def leave(self, t):
        self.base()
        self.suck(0, t)
        h = math.floor(t * 12 + 1e-6) / 12
        self.level('spot', .25)
        self.level('gold', 1)
        power(self.cone, .08)
        power(self.warm, .40)
        x = -.42 - 1.12 * h
        self.you.show(f'free{int(h * 12) % 10}', x, y=-.2, left=True)
        hop = abs(math.sin(h * 7.5))
        bx = .20 - 1.12 * h
        self.put(self.b, 0, bx, .07 * hop, -.24, roll=-9 + 8 * math.sin(h * 7.5), sx=1 + .05 * (1 - hop), sz=1 - .05 * (1 - hop), left=True)
        # and the money
        GO = 1.10
        if t < GO:
            shiver = 3.5 * math.sin(h * 40) * (t > .62)
            self.put(self.a, 1 if t > .80 else 0, 1.02, 0, -.24, roll=shiver)
            self.man.show('reach' if t < .72 else 'jumpy', 1.62 + .16 * SM((t - .72) / .15), y=-.12)
        else:
            q = h - GO
            hop = abs(math.sin(q * 9))
            stop = SM((t - 2.35) / .15)
            ax = max(1.02 - 1.35 * q, -.62)
            self.put(self.a, 1, ax, .12 * hop * (1 - stop), -.26, roll=(-12 + 10 * math.sin(q * 9)) * (1 - stop), sx=1 + .06 * (1 - hop), sz=1 - .06 * (1 - hop), left=stop < .5)
            self.man.show('jumpy', 1.78, .02 * (int(h * 12) % 2), -.12)
            self.notes(q, (0, 0, 0))
        self.follow(min(x, -.3) if t < .6 else np.interp(t, (.6, 1.2, 2.6), (.9, .9, -.5)))
        u = SM((t - 1.0) / 1.5)
        cx = np.interp(t, (0, .35, .95, 1.1, 2.4), (-.10, -.05, .42, .42, -.56))
        self.look((cx + .15, -5.1 + .6 * SM(t / .9) + 1.7 * SM((t - 1.6) / 1.2), 1.0 - .2 * u), (cx, .3, 1.16 - .56 * SM((t - 1.6) / 1.2)), 36, 2.8, focus=4.9 - .6 * SM(t / .9) - 1.7 * SM((t - 1.6) / 1.2), t=t)


class Kneel(Port):
    """Down on your knees in front of it. Through your own eyes."""
    who = ()
    PIX = .0066

    def more(self):
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.things = {'seat': c('modular_street_seating', wide=1.6)}
        self.mans = cutouts.sprites('port_man2', lambda: Suit(**MAN), MANS, P)

    def build(self):
        slab('glass', pane(N(7), N(4.2), 122), (.3, 3.2, 0), .08, pixel=P)
        slab('out', apron(700, 300, 8), (0, 7.5, -1.6), .02, pixel=.030)
        self.floor(0, 8, -1.2, 5, size=40, rough=.10)
        slab('seat', self.things['seat'], (.55, 2.3, 0), .06, pixel=P)
        slab('seat', self.things['seat'], (-1.2, 2.5, 0), .06, pixel=P)
        self.man = Actor(self, 'man', {k: self.mans[k] for k in ('ball', 'ball2')})
        self.b = {k: slab(f'yours{k}', case(k, handle=False), (0, 0, 0), .16, pixel=self.PIX * 1.5) for k in range(4)}
        tag = writing(['MINE'], 1, 30, 16, ink=INK, ground=pal('b99f74', 'd8c296', 'efe0bb'), light=0)
        self.tag = slab('tag', tag, (0, 0, 0), .004, pixel=.0045, left=0)
        self.lamp('spot', (.1, .3, 2.7), (0, .8, .4), .4, 60, (.80, .88, 1))
        self.lamp('gold', (.1, .2, 2.4), (0, .8, .4), .5, 0, (1, .72, .42))
        self.lamps['gold'] = (self.lamps['gold'][0], 48)
        self.lamp('sky', (0, 3.0, 3.2), (0, 1, .4), 1.2, 110, (.48, .66, 1))
        self.lamp('man', (.2, 1.4, 1.7), (.7, 2.4, .8), .5, 10, (.66, .82, 1), True)
        self.me = folk.Person('me', lower=False)
        for k in list(self.me.parts):
            if not k.startswith(('sleeve', 'cuff', 'palm', 'finger')) or 'L' in k:
                bpy.data.objects.remove(self.me.parts.pop(k).o)
        self.me.fixed = {}
        self.wind = Bits('wind', 160, pal('c8dcf0')[0].tolist(), 1.0)
        self.paper = Bits('paper', 60, pal('d8e4ee')[0].tolist(), .1, .7)
        self.w = np.random.default_rng(4).random((220, 4))
        self.warm = self.beam('warm', 0, 2.5, 2.0, 2.6, (1, .72, .38), k=0, y=1.3)

    suck = Gate.suck

    def pat(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        CALMS = 1.28
        k = 1 - SM((t - CALMS) / .16)
        self.suck(k if k > .02 else 0, t, (0, .78, .42))
        m = 3 if t < CALMS else 2 if t < 1.75 else 1 if t < 2.05 else 0
        for q, o in self.b.items():
            o.hide_render = q != m
        o = self.b[m]
        pats = [CALMS, 2.35, 2.72]
        dip = sum(.05 * math.exp(-(h - p) * 9) for p in pats if h >= p)
        purr = math.sin(h * 26) * .004 * (t > 2.2)
        o.location = (purr + .012 * k * math.sin(h * 50), .80, 0)
        o.rotation_euler = (0, math.radians(5 * k * math.sin(h * 26) + 2.5 * math.sin(h * 6) * (t > 2.2)), 0)
        o.scale = (1 + .05 * k + dip * .6, 1, 1 + .03 * k - dip)
        wag = math.sin(h * 24) * 26 * (t > 2.45)
        self.tag.location, self.tag.rotation_euler = (.215 * (1 + .05 * k), .772, .53 * (1 - dip)), (0, math.radians(18 + wag - 70 * k * abs(math.sin(h * 19))), 0)
        # your hand
        g = SM((h - .62) / .55)
        up = sum(.09 * math.sin(math.pi * np.clip((h - a) / .30, 0, 1)) for a in (2.05, 2.42))
        ax, ay, az = .25 + .34 * (1 - g), .46 - .16 * (1 - g), -.23 + .10 * (1 - g) + up * .6
        x, y, z = ax - .19, ay + .30, az + .23 + .625 + .4 * up - dip * .6
        self.me.pose(at=(ax, ay, az), yaw=180, hands={'R': (-(x - ax), -(y - ay), z - az)}, elbows={'R': (-1, .1, .1)}, points={'R': (.85, -.6, -.10)}, palms={'R': (0, 0, -1)}, curl={'R': [.1, .22, .2, .2, .24]})
        w = SM((t - CALMS) / .7)
        self.level('spot', (.5 + .5 * (math.sin(h * 40) > 0)) * (1 - w) + .30 * w)
        self.level('gold', w)
        power(self.warm, .14 * w)
        self.man.show(('ball', 'ball2')[int(h * 12) % 2], .62, .40, 2.15)
        d = SM(t / 1.0)
        self.look((0, -.30 + .34 * d, 1.26 - .30 * d), (.03, .80, .50 - .04 * d + .04 * w), 27, 4, focus=1.10 - .33 * d, roll=2.5 * k * math.sin(t * 7), shake=.007 * k, t=t)


SHOTS = [(0, 3.0, Belt, 'grab'), (3.0, 5.9, Stall, 'open'), (5.9, 10.1, Stall, 'ring'), (10.1, 12.3, Row, 'dark'), (12.3, 16.9, Hall, 'run'),
         (16.9, 22.6, Gate, 'meet'), (22.6, 26.0, Kneel, 'pat'), (26.0, 28.8, Gate, 'leave')]


WORDS = [(4.15, 5.75, "THIS ISN'T|YOURS.", .20), (19.15, 20.75, 'YOU OPENED IT?', .30), (24.75, 25.95, 'GOOD BOY.', .18)]


HALL = (-13, .9)                                              # big, tiled, empty


def cues():
    """Every sound and the moment it belongs to. One clear sound for one thing you see, and nearly silence between them."""
    from soundtrack import bed, cue
    tile = lambda t, i, db=0., **k: cue(t, f'e_tile_{i % 9 + 1}', 'foley', db, cut=.32, label='step', **k)
    out = [bed(0, 3.0, 'e_belt', -38, (.01, .02)), bed(3.0, 10.4, 'room', -52), bed(12.3, 20.75, 'room', -52), bed(23.95, 28.8, 'room', -54, (.4, .3))]
    # the belt
    out += [cue(.70, 'hinge_1', 'foley', 0, anchor='peak', cut=.6, label='takes the handle'),
            cue(.90, 'body_1', 'hit', -5, label='suitcase lands'),
            cue(1.0, 'e_roll', 'foley', -2, anchor='start', cut=1.7, fade_in=.08, fade_out=1.0, pan=.4, label='rolls away')]
    out += [tile(1.40 + i * .4167, i, -4 - 5 * i, pan=.5) for i in range(2)]
    out += [cue(1.92, 'e_flag', 'foley', 2, cut=.5, pitch=-4, pan=-.3, with_=[cue(0, 'rubber_2', 'foley', -7, cut=.4)], label='rubber flap'), cue(2.72, 'rubber_1', 'foley', 2, cut=.4, with_=[cue(0, 'body_3', 'foley', -3)], label='flap falls')]
    # open
    a = 3.0
    out += [cue(a + .06, 'zip_2', 'foley', 1, anchor='start', cut=.8, label='zip'), cue(a + .75, 'body_3', 'foley', 1, with_=[cue(.02, 'cloth_1', 'foley', -5, cut=.4)], label='lid'),
            cue(a + 1.12, 'gasp_1', 'foley', -5)]
    # the phone
    b = 5.9
    out += [cue(b + t, 'buzz_3', 'foley', 1, anchor='start', cut=.3, label='phone buzzes') for t in (.16, .56)]
    out += [cue(b + t, 'buzz_3', 'foley', 2, anchor='start', cut=.3, label='message') for t in (2.40, 3.15)]
    out += [cue(b + t, 'e_switch_2', 'foley', -9 + i, pitch=5, label='lamp flickers') for i, t in enumerate((3.55, 3.86))]
    # the lights go out, one row after the other
    c = 10.1
    out += [cue(c + t, 'e_switch_2', 'hit', -7 + 2.4 * i, cut=.6, pan=-.4 + .15 * i, with_=[cue(0, 'e_switch_1', 'hit', -9 + 2.4 * i, pitch=-5, cut=.8)], label='lights out') for i, t in enumerate((.30, .75, 1.20, 1.72))]
    # run
    d = 12.3
    out += [cue(d + .56, 'e_dingdong', 'chime', -2, lowpass=4200, cut=1.6, label='airport chime'),
            cue(d, 'e_roll', 'foley', 1, anchor='start', loop_to=4.65, cut=4.65, fade_in=.03, fade_out=.10, pitch=2, label='wheels, fast')]
    out += [tile(d + .10 + i * .2667, i, 1) for i in range(17)]
    # the gate
    e = 16.9
    out += [cue(e + .10, 'breath', 'foley', -6, anchor='start', cut=1.5, fade_in=.05, fade_out=.4, label='out of breath'),
            tile(e + 1.80, 7, -1, pan=.4), tile(e + 2.08, 8, 1, pan=.35)]
    out += [cue(e + 3.96, 'slam_2', 'hit', 1.5, with_=[cue(-.22, 'zip_2', 'foley', 1, anchor='start', cut=.24), cue(0, 'e_boom', 'hit', -4)], label='it bursts open'),
            cue(e + 4.0, 'e_wind', 'hit', -9, anchor='start', cut=2.96, fade_in=.25, fade_out=.05, label='it pulls'),
            cue(e + 4.62, 'e_roar', 'hit', -2, label='roar'), cue(e + 5.75, 'growl_2', 'hit', -4, cut=.9, label='growl')]
    # the hand
    f = 22.6
    out += [cue(f + .05, 'e_wind', 'hit', -10, anchor='start', cut=1.24, fade_in=.02, fade_out=.04, label='it pulls'),
            cue(f + 1.30, 'body_2', 'hit', -7, label='shut')]
    out += [cue(f + t, 'body_2', 'foley', 1, pitch=3, cut=.3, label='pat') for t in (1.78, 2.06, 2.36, 2.72)]
    out += [cue(f + 1.95, 'e_purr', 'foley', 4, anchor='start', cut=2.6, fade_in=.3, fade_out=.8, lowpass=2600, label='it purrs')]
    # and away
    g = 26.0
    out += [tile(g + .10 + i * .4167, i, -1 - 1.5 * i, pan=-.2 - .08 * i) for i in range(3)]
    out += [cue(g + .66, 'latch_1', 'foley', 0, pan=.3, label='the other one')]
    out += [cue(g + 1.30 + i * .349, 'body_1', 'foley', 3, pitch=2, cut=.3, pan=.1, with_=[cue(0, 'hinge_1', 'foley', -6, cut=.2)], label='it hops after you') for i in range(4)]
    return out
