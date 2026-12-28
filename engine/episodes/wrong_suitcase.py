"""The wrong suitcase: two red bags look the same. One is full of money. The other one is yours."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/tests/looks']
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector as V

import cutouts
import folk
import pace
import props
import voice
from paint import plate, tiles, writing
from pixel import Skin, pal, slab
from street import caller, calling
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


def case(mouth=0, sticker=False, seed=1, handle=True, eye=None):
    """The red suitcase. mouth: how far the zip is open, 0 to 3. eye: (how far open 0 to 1, where it looks -1 to 1). Only ever one eye, never more."""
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
        if eye:
            wide, to = eye
            e = hole & (((x + 1) / 13.5) ** 2 + ((y - line) / (11 * wide + .01)) ** 2 < 1)
            s.tone(np.clip(.95 - ((x + 1) / 13.5) ** 2 * .8 + (s.blotch(3, 2) - .5) * .25, 0, 1), pal('6a2c12', 'b9824a', 'f0d8a0', 'fff4cf'), .3, e)
            ix, iy = (x + 1 - 4.6 * to), (y - line)
            iris = e & (np.hypot(ix, iy) < 6.6)
            s.tone(np.clip(.85 - np.hypot(ix, iy) / 11 + .25 * (iy > 1), 0, 1), pal('5a1206', 'b8400c', 'ff8a1e', 'ffc04a'), .3, iris)
            pupil = e & (np.hypot(ix, iy) < 2.7)
            s.c[pupil] = pal('05030a')[0]
            s.glow[e], s.glow[iris], s.glow[pupil] = .35, .9, 0
            glint = e & (abs(ix + 2) < 1) & (abs(iy + 2) < 1)
            s.c[glint], s.glow[glint], s.rough[e] = 1., 3., .1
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
drag = lambda q, hand=(.17, .33, .90): {**q, 'hands': {**q.get('hands', {}), 'L': hand}, 'curl': {'L': .9, 'R': .7}, 'points': {'L': (0, .5, -.9)}}
SHOCK = S(eye='wide', brow='up', mouth='oh')
FEAR, HOWL = S(eye='fear', brow='sad', mouth='grit', more=('sweat',)), S(eye='wide', brow='sad', mouth='scream', more=('sweat',))
TALK = ('press', 'ah', 'ee', 'oo')


def phoned(side='R', **q):
    """calling() for a body that leans or sits: the phone goes where the ear is."""
    q = calling(side, **q)
    a, drop = math.radians(q.get('lean', 0)) * .95, q.get('hips', .69) + q.get('bob', 0.) - .74

    def move(p):
        dz = p[2] + .05 - .74
        return (p[0], p[1] * math.cos(a) - dz * math.sin(a), p[1] * math.sin(a) + dz * math.cos(a) + .74 + drop)
    q['hands'] = {**q['hands'], side: move(q['hands'][side])}
    at, turn, tip = q['held']['phone']
    q['held'] = {'phone': (move(at), turn, tip)}
    return q


POSES = {
    **{f'walk{i}': (dict(yaw=90, **pull(folk.walk(i / 10))), CALM) for i in range(10)},
    **{f'free{i}': (dict(yaw=90, **folk.walk(i / 10)), CALM) for i in range(10)},
    **{f'run{i}': (dict(yaw=90, **pull(folk.run(i / 8), (-.17, .34, .92))), S(eye='wide', brow='sad', mouth='ah', more=('sweat',))) for i in range(8)},
    **{f'shout{i}_{m}': (phoned('R', yaw=78, **{**drag(folk.run(i / 8, lean=20)), 'look': -14}), S(eye='wide', brow='sad', mouth='grit' if m == 'press' else 'scream' if m == 'ah' else m, more=('sweat',))) for i in range(8) for m in TALK[:3]},
    # waiting at the belt
    'wait': (S(yaw=22, look=-34, lean=2, nod=6, hips=.68, twist=-6, hands={'L': (.24, .02, .74), 'R': (-.23, .02, .76)}, curl={'L': .7, 'R': .7}, feet={'L': (.13, -.02, 0), 'R': (-.08, .04, 0)}), S(eye='half', brow='calm', mouth='calm')),
    'yawn': (S(yaw=18, look=-8, lean=-6, nod=-10, hips=.69, hands={'L': (.24, .02, .74), 'R': (-.04, -.20, 1.16)}, points={'R': (.5, -.1, .8)}, palms={'R': (.3, .9, 0)}, curl={'L': .7, 'R': .12}, feet={'L': (.13, -.02, 0), 'R': (-.08, .04, 0)}), S(eye='shut', brow='up', mouth='scream')),
    **{f'spot_{m}': (S(yaw=-24, look=-24, lean=6, nod=2, hips=.67, hands={'L': (.24, -.06, .80), 'R': (-.20, -.34, .98)}, points={'R': (-.2, -1, .1)}, palms={'R': (0, 0, -1)}, curl={'L': .5, 'R': [.6, .05, .9, .9, .9]}, feet={'L': (.10, -.06, 0), 'R': (-.10, .06, 0)}), S(eye='wide' if m == 'press' else 'open', brow='up', mouth='smile' if m == 'press' else m)) for m in TALK[:3]},
    'reach': (S(yaw=-66, lean=20, nod=6, hips=.66, hands={'L': (.10, -.40, .98), 'R': (-.12, -.42, .96)}, curl={'L': .3, 'R': .3}, feet={'L': (.10, -.10, 0), 'R': (-.10, .08, 0)}), S(eye='open', brow='calm', mouth='smile')),
    'haul': (S(yaw=20, lean=8, twist=-20, nod=8, hips=.62, hands={'L': (.24, -.10, .80), 'R': (-.30, -.10, .78)}, curl={'L': .5, 'R': .9}, feet={'L': (.12, -.08, 0), 'R': (-.12, .04, 0)}), S(eye='squint', brow='cross', mouth='grit')),
    # in the stall
    **{f'lap_{k}': (S(yaw=6, hips=.42, lean=q, nod=n, tilt=c, hands={'L': (.31, -.30, .72), 'R': (-.31, -.30, .72)}, points={'L': (0, -.6, .6), 'R': (0, -.6, .6)}, palms={'L': (-1, 0, 0), 'R': (1, 0, 0)}, curl={'L': .35, 'R': .35}, feet={'L': (.14, -.38, 0), 'R': (-.14, -.36, 0)}), f)
       for k, q, n, c, f in (('busy', 12, 12, 0, S(eye='half', brow='calm', mouth='calm')), ('glad', 8, 4, 0, S(eye='open', brow='calm', mouth='smile')), ('oh', 2, -2, 0, S(eye='wide', brow='up', mouth='oh')),
                              ('greed', 8, 2, 6, S(eye='squint', brow='up', mouth='smirk')), ('greed2', 8, 2, -5, S(eye='happy', brow='up', mouth='smile', more=('blush',))),
                              *((f'whis_{m}', -2, -6, 0, S(eye='fear', brow='sad', mouth=m, more=('sweat',))) for m in TALK))},
    **{f'sit_{m}': (phoned('R', yaw=18, hips=.42, lean=8, nod=4, look=-10, hands={'L': (.22, -.34, .98)}, points={'L': (.2, -.8, .5)}, palms={'L': (0, 0, 1)}, curl={'L': .2}, feet={'L': (.12, -.38, 0), 'R': (-.12, -.34, 0)}), S(eye='wide', brow='sad', mouth=m, more=('sweat',))) for m in TALK},
    'listen': (phoned('R', yaw=18, hips=.42, lean=5, nod=8, look=-14, hands={'L': (.14, -.30, .62)}, curl={'L': .5}, feet={'L': (.12, -.38, 0), 'R': (-.12, -.34, 0)}), S(eye='aside', brow='worry', mouth='press', more=('sweat',))),
    **{f'dread_{m}': (phoned('R', yaw=12, hips=.42, lean=1, nod=-4, look=-8, hands={'L': (.04, -.25, .76)}, points={'L': (-.8, 0, .4)}, palms={'L': (0, 1, 0)}, curl={'L': .8}, feet={'L': (.12, -.38, 0), 'R': (-.12, -.34, 0)}), S(eye='fear', brow='sad', mouth=m, more=('sweat',))) for m in TALK},
    'situp': (phoned('R', yaw=18, hips=.42, lean=0, nod=-14, look=-14, hands={'L': (.14, -.26, .66)}, curl={'L': .2}, feet={'L': (.12, -.38, 0), 'R': (-.12, -.34, 0)}), S(eye='wide', brow='sad', mouth='oh', more=('sweat',))),
    # at the gate
    'stop': (S(yaw=70, lean=-12, nod=8, hips=.60, hands={'L': (.28, -.20, .98), 'R': (-.18, .32, .82)}, curl={'L': .1, 'R': .9}, feet={'L': (.10, -.34, 0), 'R': (-.10, .10, 0)}, toes={'L': 14}), HOWL),
    **{f'ask_{m}': (S(yaw=64, lean=10, nod=2, hips=.65, hands={'L': (.25, -.30, .84), 'R': (-.10, -.34, .98)}, points={'L': (.2, -1, 0), 'R': (.1, -1, .2)}, palms={'L': (0, 0, -1), 'R': (0, 0, -1)}, curl={'L': .12, 'R': .12}, feet={'L': (.10, -.16, 0), 'R': (-.10, .10, 0)}), S(eye='open', brow='sad', mouth=m, more=('sweat',))) for m in TALK},
    'brace': (S(yaw=70, lean=-16, nod=16, hips=.60, hands={'L': (.24, -.26, 1.22), 'R': (-.24, -.16, 1.14)}, points={'L': (-.3, -.2, 1), 'R': (.3, -.2, 1)}, palms={'L': (0, -1, 0), 'R': (0, -1, 0)}, curl={'L': .1, 'R': .15}, feet={'L': (.10, -.30, 0), 'R': (-.10, .18, 0)}, toes={'L': 16}), HOWL),
    **{f'order_{m}': (S(yaw=66, lean=16, nod=8, hips=.62, hands={'L': (.27, .02, .82), 'R': (-.12, -.46, 1.02)}, points={'R': (.05, -1, -.35)}, palms={'R': (.2, 0, -1)}, curl={'L': .95, 'R': [.6, .04, .95, .95, .95]}, feet={'L': (.13, -.22, 0), 'R': (-.13, .14, 0)}), S(eye='squint', brow='angry', mouth='scream' if m == 'ah' else 'grit' if m == 'press' else m)) for m in TALK[:3]},
    'proud': (S(yaw=60, lean=4, look=-10, hands={'L': (.27, -.05, .80), 'R': (-.27, -.05, .80)}, elbows={'L': (.9, .4, -.2), 'R': (-.9, .4, -.2)}, curl={'L': .7, 'R': .7}, feet={'L': (.13, -.06, 0), 'R': (-.13, .06, 0)}), S(eye='squint', brow='cross', mouth='press')),
    **{f'over_{m}': (S(yaw=-62, look=112, lean=3, nod=2, twist=14, hands={'L': (.22, -.10, .74), 'R': (-.18, .24, .84)}, curl={'L': .4, 'R': .9}, feet={'L': (.10, -.14, 0), 'R': (-.10, .10, 0)}), S(eye='half', brow='calm', mouth='calm' if m == 'press' else m)) for m in TALK}}
POSES = folk.swing(POSES, haul=(.02, -.06, 0), stop=(-.09, 0, -.04), brace=(.08, 0, .04), reach=(.03, 0, .01))
FREEZE = S(eye='wide', brow='sad', mouth='press', more=('sweat',))
HUG = dict(hands={'L': (.12, -.38, .72), 'R': (-.12, -.38, .72)}, curl={'L': .6, 'R': .6}, feet={'L': (.10, -.26, .0), 'R': (-.10, -.24, .0)})
MANS = {
    'ball': (S(yaw=-52, hips=.30, lean=30, nod=2, **HUG), FREEZE),
    'ball2': (S(yaw=-52, hips=.29, lean=33, nod=4, **HUG), S(eye='wide', brow='sad', mouth='grit', more=('sweat', 'tears'))),
    **{f'bite{i}': (S(yaw=-46, hips=.30, lean=26 + 2 * i, nod=-4, hands={'L': (.10, -.36, .74), 'R': (-.02, -.33, .86 + .01 * i)}, elbows={'R': (-.8, -.2, -.5)}, points={'R': (.7, 0, .6)}, palms={'R': (0, 1, 0)}, curl={'L': .6, 'R': .7}, feet={'L': (.10, -.26, 0), 'R': (-.10, -.24, 0)}), S(eye='wide' if i else 'fear', brow='sad', mouth='grit', more=('sweat',))) for i in (0, 1)},
    **{f'tell_{m}': (S(yaw=-50, hips=.30, lean=24, nod=-4, tilt=5, **HUG), S(eye='wet', brow='sad', mouth=m, more=('sweat', 'tears'))) for m in TALK},
    'cling': (S(yaw=-90, lean=4, nod=-12, hands={'L': (.12, .20, 1.50), 'R': (-.12, .20, 1.52)}, points={'L': (0, .2, 1), 'R': (0, .2, 1)}, curl={'L': .9, 'R': .9}, feet={'L': (.10, -.16, .06), 'R': (-.10, .20, .10)}, toes={'L': -30, 'R': -40}), HOWL),
    'fly': (S(yaw=-80, lean=10, nod=-20, hands={'L': (.16, -.30, 1.50), 'R': (-.20, .10, 1.54)}, points={'L': (0, -.3, 1), 'R': (0, .2, 1)}, curl={'L': .05, 'R': .05}, feet={'L': (.10, -.20, .10), 'R': (-.10, .24, .16)}, toes={'L': -30, 'R': -40}), HOWL),
    'kick0': (S(yaw=20, hips=.72, hands={'L': (.18, 0, .72), 'R': (-.18, 0, .72)}, feet={'L': (.16, -.30, .20), 'R': (-.10, .10, .02)}, toes={'L': 20, 'R': -30}), HOWL),
    'kick1': (S(yaw=20, hips=.72, hands={'L': (.18, 0, .72), 'R': (-.18, 0, .72)}, feet={'L': (.10, .10, .02), 'R': (-.18, -.28, .22)}, toes={'L': -30, 'R': 20}), HOWL),
    'still': (S(yaw=20, hips=.72, hands={'L': (.18, 0, .72), 'R': (-.18, 0, .72)}, feet={'L': (.13, 0, 0), 'R': (-.13, 0, 0)}, toes={'L': -20, 'R': -20}), HOWL),
    **{f'what_{m}': (S(yaw=-46, hips=.15, lean=-14, nod=8, hands={'L': (.30, .26, .04), 'R': (-.12, -.40, .72)}, points={'R': (.1, -1, .1)}, palms={'R': (0, 0, -1)}, curl={'L': .1, 'R': [.6, .05, .9, .9, .9]}, feet={'L': (.13, -.52, 0), 'R': (-.13, -.40, 0)}), S(eye='wide', brow='sad', mouth='oh' if m == 'press' else m, more=('sweat', 'tears', 'dirt'))) for m in TALK},
    'dazed': (S(yaw=-46, hips=.14, lean=-22, nod=16, tilt=10, hands={'L': (.32, .28, .04), 'R': (-.32, .26, .04)}, curl={'L': .1, 'R': .1}, feet={'L': (.13, -.52, 0), 'R': (-.13, -.40, 0)}), S(eye='pin', brow='sad', mouth='ah', more=('sweat', 'dirt'))),
    **{f'run{i}': (dict(yaw=90, **folk.run(i / 8)), HOWL) for i in range(8)},
    # he watches you go, and then he gets up faster than his feet can
    'after0': (S(yaw=-46, look=-26, hips=.15, lean=-12, nod=2, hands={'L': (.32, .28, .04), 'R': (-.32, .26, .04)}, curl={'L': .1, 'R': .1}, feet={'L': (.13, -.52, 0), 'R': (-.13, -.40, 0)}), S(eye='wide', brow='worry', mouth='ah', more=('sweat', 'dirt'))),
    'after1': (S(yaw=-46, look=42, hips=.15, lean=-8, nod=0, hands={'L': (.32, .28, .04), 'R': (-.32, .26, .04)}, curl={'L': .1, 'R': .1}, feet={'L': (.13, -.50, 0), 'R': (-.13, -.36, 0)}), S(eye='wide', brow='sad', mouth='grit', more=('sweat', 'dirt'))),
    'up0': (S(yaw=78, hips=.36, lean=58, nod=-34, hands={'L': (.20, -.50, .04), 'R': (-.20, -.44, .04)}, points={'L': (.1, -1, 0), 'R': (-.1, -1, 0)}, palms={'L': (0, 0, -1), 'R': (0, 0, -1)}, curl={'L': .1, 'R': .1}, feet={'L': (.12, -.06, 0), 'R': (-.12, .34, 0)}, toes={'R': -50}), HOWL),
    'up1': (S(yaw=78, hips=.32, lean=64, nod=-40, hands={'L': (.22, -.56, .04), 'R': (-.26, -.30, .26)}, points={'L': (.1, -1, 0)}, palms={'L': (0, 0, -1)}, curl={'L': .1, 'R': .2}, feet={'L': (.12, .46, 0), 'R': (-.12, .20, 0)}, toes={'L': -60, 'R': -40}), HOWL),
    'up2': (S(yaw=82, hips=.50, lean=46, nod=-28, hands={'L': (.24, -.44, .34), 'R': (-.24, .22, .62)}, curl={'L': .2, 'R': .7}, feet={'L': (.10, .40, 0), 'R': (-.10, -.18, 0)}, toes={'L': -46}), HOWL)}
MANS = folk.swing(MANS, cling=(.12, .02, .05), fly=(.10, -.05, .05), kick=(-.06, .03, -.04))
SLEEPER = dict(name='sleeper', skin='fair', hair=pal('3a1c12', '6b3318', '9c4f24', 'c97a3a', 'eeb06a'), locks=folk.long_hair, seed=11, coat=pal('1c3a34', '2f5e52', '4b8a76', '74b39a', 'aadbc0'), shoes=pal('3a1015', '7a2524', 'b03a30', 'd9604a'))


class Port(Stage):
    """What every airport place shares: cold light, the two bags, you."""
    air = (.030, .044, .078)
    colors = ('03191c', '2c8078', 'e6fff2', .24)
    who = tuple(POSES)

    def more(self):
        self.pics = cutouts.sprites('port_you3', caller, {k: POSES[k] for k in self.who}, P)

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


def dead(s):
    """Nobody has watered it."""
    g = s.c.mean(2)
    q = s.a & (s.c[..., 1] > s.c[..., 0] * .92) & (s.y < s.h * .58)
    s.c[q] = (g[q][:, None] * A((1.10, .80, .48))).clip(0, 1)
    s.a &= ~(q & (s.blotch(5, 3) > .60))
    return s


def said(name, rest='press'):
    return voice.mouth(FILM, LINES[NAMES[name]], 0, rest)


def case_art(s):
    q = (abs(s.x - s.w / 2) < 9) & (s.y > 10) & (s.y < 26) | (abs(s.x - s.w / 2) < 4) & (s.y > 6) & (s.y < 11) & ~((abs(s.x - s.w / 2) < 2) & (s.y > 7))
    s.c[q] = RED[3]
    s.c[q & (s.y == 17)] = INK


class Belt(Port):
    """You wait, half asleep. Two red bags. You take the first one."""
    who = ('wait', 'yawn', 'spot_press', 'spot_ah', 'spot_ee', 'reach', 'haul') + tuple(f'walk{i}' for i in range(10))

    def more(self):
        super().more()
        self.wet = cutouts.cut('WetFloorSign_01', size=.62, pixel=P)

    def build(self):
        slab('wall', plate(N(9), N(4.6), BLUE, 1, (84, 0), .4, .46), (0, 1.0, 0), .05, pixel=P)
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
        self.flaps = [slab(f'flap{i}', plate(4, N(1.06), pal('1a2230', '2c3848', '445364', '6b7c8c'), 11 + i, (0, 0), .3, .6, .5), (-2.42, .27 + i * .06, .50), .075, pixel=P) for i in range(6)]
        board = lambda rows: slab('sign', writing(rows, 2, 156, 62, ink=pal('ffb65a')[0], ground=pal('0a0f1a', '101828', '182238'), glow=.3, light=3.0), (-.04, .80, 1.95), .06, pixel=P)
        self.sign = [board(['MANY BAGS', 'LOOK ALIKE.']), board(['PLEASE', 'CHECK YOURS.'])]      # it shows what the voice says
        for x in (-.77, .70):
            slab('hang', plate(2, N(1), STEEL, 2, (0, 0), 0, .5), (x, .84, 2.68), .02, pixel=P)
        BAG = ((34, 46, pal('101c30', '1d3350', '305277', '5480a0'), 21), (46, 36, pal('1a1f2c', '313a4c', '56637a', '8a99aa'), 22), (30, 52, pal('0f2a30', '1c4a52', '2f7078', '5fa5a5'), 23), (40, 40, pal('231c3a', '3b3260', '5d538c', '8f86b8'), 24))
        self.other = [slab(f'bag{i}', bag(*q), (0, .30, .48), .16, pixel=P) for i, q in enumerate(BAG)]
        # what other people left here
        slab('trolley', props.trolley(), (1.62, -.46, 0), .05, pixel=P)
        slab('left', bag(38, 40, pal('0f2a30', '1c4a52', '2f7078', '5fa5a5'), 31), (1.70, -.42, .13), .14, pixel=P)
        slab('lost', props.poster(('LOST', 'IT?'), ('0f2a30', '1c4a52', '2f7078'), 'ffd98a', 58, 74, big=2), (-1.80, .97, 1.42), .02, pixel=P)
        slab('hold', props.poster(('KEEP IT', 'CLOSED'), ('2a1c14', '7a3f1c', 'c8782c'), 'fff0cf', 58, 58, art=lambda s: case_art(s)), (1.42, .97, 1.52), .02, pixel=P)
        slab('wet', self.wet, (-1.55, -.75, 0), .04, pixel=P)
        self.cases()
        for x in (-1.9, .9):
            self.beam(f'beam{x}', x, 2.62, h=2.62, k=.24)
            self.lampshade(x, 2.62)
        self.lamp('top', (.9, -.7, 3.4), (.7, .4, .5), .6, 150, (1, .78, .50))
        self.lamp('fill', (0, -3.6, 3.6), (0, .4, .8), 2, 130, (.56, .74, 1))
        self.lamp('left', (-1.6, -.9, 3.2), (-2.0, .4, .6), .6, 120, (1, .74, .44))
        self.lamp('sign', (-.04, .35, 2.2), (-.04, .2, .5), .5, 16, (1, .66, .30))
        self.rims(face=52)
        self.you = Actor(self, 'you', self.pics)

    def roll(self, t, v=.95):
        for i, o in enumerate(self.seg):
            o.location.x = (i * .42 + v * t) % (22 * .42) - 4.6

    def grab(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        v, TAKE, X = .43, 4.32, .42
        self.roll(t, v)
        for o, x0 in zip(self.other, (-.85, .35, -3.05, 1.35)):
            o.location.x = x0 + v * t
            o.rotation_euler = (0, math.radians(1.2 * math.sin(h * 9 + x0 * 5)), 0)
        if t < TAKE:
            self.put(self.a, 0, -1.62 + v * t, .48, .22, roll=1.2 * math.sin(h * 11))
            pose = 'yawn' if .85 < t < 1.95 else 'wait' if t < 2.95 else f"spot_{said('mine')}" if t < 4.18 else 'reach'
            pose = {'spot_oo': 'spot_ee', 'spot_press': 'spot_press'}.get(pose, pose)
            self.you.show(pose, X, .05 * math.exp(-(t - 2.95) * 9) * (2.95 < t < 3.3), y=-.12)
            self.follow(X, -.12)
        elif t < TAKE + .28:                                       # off the belt in one swing
            u = SM((t - TAKE) / .28)
            self.put(self.a, 0, .28 - .06 * u, .48 * (1 - u) + .42 * math.sin(u * math.pi) * .6, .22 - .62 * u, roll=-24 * math.sin(u * math.pi))
            self.you.show('haul', X + .10, y=-.20)
            self.follow(.5, -.2)
        else:
            q = h - TAKE - .28
            x = .60 + 1.35 * q
            self.you.show(f'walk{int(q * 12) % 10}', x, y=-.24)
            self.put(self.a, 0, x - .60, .012 * (int(q * 12) % 2), -.40, roll=24)
            self.follow(x, -.24)
        # and here comes the other one. The moment it is alone, it holds its breath
        c = t - 4.30
        self.away(self.b)
        if c > 0:
            hush = 1 if c > 1.05 else 0
            wob = 1.6 * math.sin(h * 11) + (4 * math.sin(h * 40) if c > 1.05 else 0)
            self.put(self.b, hush, -2.70 + .62 * c, .48, .20, roll=wob, sx=1 + .03 * math.sin(h * 30) * hush)
        for i, o in enumerate(self.flaps):
            q = c - .22 - .015 * i
            an = math.radians(50 * SM(q / .30) if q < 1.05 else 50 * math.exp(-(q - 1.05) * 2.6) * math.cos((q - 1.05) * 9))
            o.location.x, o.location.z, o.rotation_euler = -2.42 + 1.06 * math.sin(an), 1.56 - 1.06 * math.cos(an), (0, -an, 0)
        u = SM((t - 4.55) / .90)
        cx = (-.36 + .46 * SM((t - .5) / 2.9)) * (1 - u) - 2.00 * u
        for k, o in enumerate(self.sign):
            o.hide_render = (t < 1.90 or 1.96 < t < 2.0) != (k == 0)
        near = SM((t - 2.7) / .5) * (1 - SM((t - 4.15) / .5))
        z = 4.55 - .35 * SM(t / 2.6) - .55 * near - .15 * u - .95 * SM((t - 5.0) / .9)
        self.look((cx + .2, -z, 1.10 - .1 * u), (cx, .3, 1.30 - .06 * near - .36 * SM((t - 4.75) / .8)), 38, 2.8, roll=-2.5 * (1 - SM(t / .8)), focus=z + .1, t=t)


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
        # the phone: first who is calling, then what he shows you
        q = .0024
        self.phone = {'ring': slab('ring', props.call_screen(('NOBODY',), 'CALLING'), (0, 0, 0), .010, pixel=q), 'talk': slab('talk', props.call_screen(('NOBODY',), '00:03'), (0, 0, 0), .010, pixel=q),
                      **{f'live{k}': slab(f'live{k}', props.photo_screen(case(k), ('LIVE',)), (0, 0, 0), .010, pixel=q) for k in (0, 1)}}
        self.wave = Bits('wave', 9, pal('9fe0ff')[0].tolist(), 3.2)

    def screen(self, k, p, rot, name=None):
        """Shows one of the phone pictures. name: whose voice moves in the middle of it."""
        for n, o in self.phone.items():
            o.hide_render = n != k
        o = self.phone[k]
        o.location, o.rotation_euler = p, rot
        o.matrix_basis = (M := Matrix.Translation(p) @ Euler(rot).to_matrix().to_4x4())
        self.wave.o.hide_render = k != 'talk'
        if k == 'talk':
            c = voice.loud(voice.clip(FILM, name), .05) if name else np.zeros(1)
            n = (pace.now(0) - LINES[NAMES[name]]['t']) / .05 if name else -99
            up, side = M.to_3x3() @ V((0, 0, 1)), M.to_3x3() @ V((1, 0, 0))
            high = [.0035 + .021 * (c[int(n - abs(i - 4))] if 0 <= n - abs(i - 4) < len(c) else 0) * (1 - .10 * abs(i - 4)) for i in range(9)]
            self.wave.set(A([M @ V(((i - 4) * .0095, -.002, .110)) for i in range(9)]), np.tile(A(side) * .0030, (9, 1)), A([A(up) * k for k in high]))

    def hands(self, R, L, pr=(.2, 1, -.35), pl=(-.2, 1, -.35), cr=.35, cl=.35, palm=None):
        """Your own two hands, in the room's measures."""
        loc = lambda p: (-p[0], -p[1], p[2] + .10)
        self.me.pose(at=(0, -.12, -.10), yaw=180, lean=12, hands={'R': loc((R[0], R[1] + .12, R[2])), 'L': loc((L[0], L[1] + .12, L[2]))},
                     elbows={'R': (-.9, .3, -.7), 'L': (.9, .3, -.7)}, points={'R': (-pr[0], -pr[1], pr[2]), 'L': (-pl[0], -pl[1], pl[2])},
                     palms=palm or {'R': (0, -.3, -1), 'L': (0, -.3, -1)}, curl={'R': cr, 'L': cl})

    def cash_view(self, t):
        """Money, to the top."""
        h = math.floor(t * 12 + 1e-6) / 12
        self.lid.rotation_euler = (math.radians(-10), 0, 0)
        for q in self.phone.values():
            q.hide_render = True
        self.wave.o.hide_render = True
        self.level('gold', 1)
        self.level('phone', 0)
        g = SM((h - .55) / .55)                                  # your hands come closer. They almost touch it
        w = .012 * math.sin(h * 9) * g
        self.hands((.29 - .13 * g, .20 + .10 * g, .93 - .08 * g + w), (-.29 + .13 * g, .20 + .10 * g, .93 - .08 * g - w), pr=(-.15, 1, .15 - .3 * g), pl=(.15, 1, .15 - .3 * g), cr=.12, cl=.12)
        push = SM(t / 2.3)
        self.look((0, -.24 + .16 * push, 1.31 - .10 * push), (0, .49, .65 + .03 * push), 26, 5, focus=.92 - .1 * push, roll=1.4 * math.sin(t * .9), t=t)

    def ring(self, t):
        """A phone rings between the notes."""
        h = math.floor(t * 12 + 1e-6) / 12
        self.lid.rotation_euler = (math.radians(-10), 0, 0)
        UP = 1.05
        buzz = (.004 * (-1) ** int(h * 24)) * ((h % .62) < .36) * (h < UP)
        up = SM((h - UP) / .42)
        rot = (math.radians(-78 + 56 * up), 0, math.radians(10 * (1 - up) + buzz * 900))
        self.screen('ring' if h < UP + .35 else 'talk', V((.04, .47, .690)).lerp(V((-.008, .185, 1.030)), up) + V((buzz, 0, 0)), rot, 'have')
        self.level('gold', 1 - .6 * up)
        self.level('phone', .5 + .5 * up + .5 * (abs(buzz) > 0))
        g = SM((h - .45) / .5)                                   # the hand waits before it dares
        rest, at = A((.30, .10, .84)), A((.06, .33, .74)) * (1 - up) + A((.082, .245, .985)) * up
        self.hands(tuple(rest * (1 - g) + at * g), (-.34, .02, .80), pr=(-.45 * up - .1, 1 - .85 * up, -.3 + 1.2 * up), cr=[.35] + [.45 - .42 * up] * 4, palm={'R': (-.25 * up, 1.0 * up, -1 + .95 * up), 'L': (0, -.3, -1)})
        self.look((0, -.12, 1.22 + .02 * up), (0, .50 - .20 * up, .70 + .34 * up), 26 + 4 * up, 5, focus=.75 - .42 * up, roll=1.0 * math.sin(t * 1.3), t=t)

    def live(self, t):
        """He turns his camera around. Your suitcase, alone under a lamp. Then the zip moves."""
        h = math.floor(t * 12 + 1e-6) / 12
        self.lid.rotation_euler = (math.radians(-10), 0, 0)
        OPENS = 2.70
        jolt = .004 * math.exp(-(h - OPENS) * 6) * (-1) ** int(h * 24) * (h >= OPENS)
        near = SM(t / 3.2)
        self.screen('live1' if h >= OPENS else 'live0', V((-.008 + jolt, .185, 1.030 + .003 * math.sin(h * 4))), (math.radians(-22), 0, math.radians(1.5 * math.sin(h * 2.2))))
        self.level('gold', .4)
        self.level('phone', 1)
        self.hands((.082 + jolt, .245, .985 + .003 * math.sin(h * 4)), (-.34, .02, .80), pr=(-.55, .15, .9), cr=[.35] + [.03] * 4, palm={'R': (-.25, 1, -.05), 'L': (0, -.3, -1)})
        self.look((0, -.12 + .12 * near, 1.24 - .06 * near), (0, .24, 1.10 + .03 * near), 30, 5, focus=.36 - .10 * near, roll=-1.5 + 2 * near, t=t)


class Row(Port):
    """The bathroom from the front. Your face while you find out. Then the lights go out, one by one, toward you."""
    who = ('listen', 'situp', *(f'lap_{k}' for k in ('busy', 'glad', 'oh', 'greed', 'greed2')), *(f'{k}_{m}' for k in ('lap_whis', 'sit', 'dread') for m in TALK))
    X = (-2.6, -1.56, -.52, .52)

    def more(self):
        super().more()
        self.wet = cutouts.cut('WetFloorSign_01', size=.62, pixel=P)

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
        roll = Skin(12, 20, 3)
        roll.tone(np.clip(.8 - np.hypot(roll.x - 5.5, roll.y - 5.5) / 14, 0, 1), WHITE, .3)
        roll.a = (np.hypot(roll.x - 5.5, roll.y - 5.5) < 6) | (roll.x > 8) & (roll.y > 5)
        roll.c[np.hypot(roll.x - 5.5, roll.y - 5.5) < 2] = STEEL[0]
        roll.c *= .8
        slab('roll', roll, (.90, .60, 1.06), .08, pixel=P)
        for x, z, rows, big in ((.98, 1.30, ('CALL', 'NOBODY'), 1),):      # what somebody wrote on the wall
            slab('scrawl', props.graffito(rows, '12203a', 104, 56), (.52, .93, 1.39), .01, pixel=.0086)
        slab('floorsign', self.wet, (-1.30, -.55, 0), .04, pixel=P)
        # the open bag on your knees, seen from the front: the box, and the lid that hides the money from us
        w, l = 46, 27
        lid = Skin(w, l, 4)
        lid.tone(np.clip(.60 + (lid.blotch(9, 3) - .5) * .3 - .20 * (lid.x % 7 == 3) + .10 * (lid.x % 7 == 4) + .2 * (lid.y < 2), 0, 1), RED, .4)
        lid.c[(lid.x < 2) | (lid.x > w - 3)] = RED[0]
        lid.a = ~((np.minimum(lid.x, w - 1 - lid.x) + np.minimum(lid.y, l - 1 - lid.y)) < 3)
        box = Skin(w, 11, 6)
        box.tone(np.clip(.5 + (box.blotch(9, 3) - .5) * .3 - .4 * (box.y > 8), 0, 1), RED, .4)
        zipp = box.y < 2
        box.c[zipp & (box.x % 2 == 0)], box.c[zipp & (box.x % 2 == 1)] = STEEL[4], RED[0]
        self.lap = [slab('lapbox', box, (.52, -.22, .50), .30, pixel=P), slab('laplid', lid, (.52, -.24, .63), .02, pixel=P)]
        self.glow = self.beam('glow', .52, .62, 1.0, 1.3, c=(.86, 1, .48), y=-.12, k=0)
        self.glow.rotation_euler = (0, math.pi, 0)
        self.glow.location.z = .62 + .65
        self.cases()
        self.rims(cold=(.50, .75, 1), face=48)
        self.lamp('gold', (.52, -.34, .76), None, .05, 0, (.86, 1, .46), True)
        self.lamps['gold'] = (self.lamps['gold'][0], 15)
        self.lamp('phone', (.42, -.46, 1.0), None, .04, 3.2, (.60, .82, 1))
        self.lamp('fill', (-.6, -3.6, 3.0), (-.4, .4, .9), 1.8, 60, (.50, .70, 1))
        slab('dark', plate(N(9), N(1.4), STEEL, 6, (0, 0), .3, .2), (-1, .94, 3.1), .05, pixel=P)
        self.you = Actor(self, 'you', self.pics)
        self.drip = self.scraps('sparks', 60, pal('bfe0ff')[0].tolist(), (0, .2, 2.55), (.2, .04, .02), ((.5, .3, .5), (0, -.3, -.2)), glow=6, big=1, g=3)

    def tubes(self, t, OUT=(99,) * 4):
        last = None
        for i, (on, off) in enumerate(self.tube):
            q = t - OUT[i]
            k = 1 if q < -.14 else .3 + .7 * (math.sin(q * 90) > 0) if q < 0 else 0
            on.hide_render, off.hide_render = k < .5, k >= .5
            self.level(f't{i}', k)
            power(self.halo[i], .30 * k)
            last = i if q > 0 else last
        self.drip(t - OUT[last] if last is not None else 0, (self.X[last or 0], 0, 0))
        self.away(self.a, self.b)
        for o in self.lap:
            o.hide_render = True
        self.level('gold', 0)
        power(self.glow, 0)
        for k, v in (('warm', .7), ('cold', 1), ('face', 1), ('phone', 0)):
            self.level(k, v)
        self.follow(.52, .12)

    def lift(self, u, h):
        """The bag lies on your knees. u: how far it is open. The light of the money lands on your face."""
        for o in self.lap:
            o.hide_render = False
        self.lap[1].rotation_euler = (math.radians(-88 + 142 * u), 0, 0)
        k = u * (1 + .06 * math.sin(h * 13))
        self.level('gold', k)
        power(self.glow, .10 * k)

    def peek(self, t):
        """You sit down, open it, and something shines on your face."""
        h = math.floor(t * 12 + 1e-6) / 12
        self.tubes(t)
        u = np.interp(h, (.95, 1.17, 1.3, 1.45), (0, 1.05, .96, 1))
        self.lift(u, h)
        self.you.show('lap_busy' if h < 1.05 else 'lap_oh', .52, .008 * (int(h * 12) % 2) * (.25 < h < .85), .12)
        z = 3.3 - 1.05 * SM(t / 2.0)
        self.look((.60, -z, 1.10), (.52, .2, .98 + .06 * SM(t / 2)), 38, 2.8, focus=z + .1, t=t)

    def whisper(self, t):
        """For one second you are rich. Then you understand whose bag this is, and where yours is."""
        h = math.floor(t * 12 + 1e-6) / 12
        self.tubes(t)
        self.lift(1, h)
        m = said('notmine')
        pose = ('lap_greed', 'lap_greed2')[int(h * 3) % 2] if h < 1.0 else 'lap_oh' if h < 1.35 else f'lap_whis_{m}'
        self.you.show(pose, .52, .02 * math.exp(-(h - 1.0) * 9) * (h >= 1.0), .12)
        z = 2.25 - .62 * SM(t / 3.6)
        self.look((.58, -z, 1.13), (.52, .2, 1.06 + .03 * SM(t / 3.6)), 40, 2.8, focus=z + .1, roll=1.5 * SM((t - 1.0) / .6), t=t)

    def beg(self, t):
        self.talk(t, f"sit_{said('back')}", 0)

    def fear(self, t):
        """Did you open it? Only a little."""
        h = math.floor(t * 12 + 1e-6) / 12
        self.talk(t, 'listen' if h < .30 else f"dread_{said('open')}" if h < 2.7 else 'dread_oo', 1)

    def talk(self, t, pose, k):
        h = math.floor(t * 12 + 1e-6) / 12
        self.tubes(t)
        self.put(self.a, 0, 1.00, 0, -.22)
        self.you.show(pose, .52, .004 * (int(h * 12) % 2) * (not pose.endswith('press')), .12)
        self.level('phone', 1)
        z = (2.75 - .30 * SM(t / 2.4)) if not k else (2.05 - .55 * SM(t / 3.2))
        cx = .54 if not k else .50
        self.look((cx + (.34 - .10 * t) * (1 - k) - .12 * k, -z, 1.12), (cx, .2, 1.04 + .06 * k), 38, 2.8, focus=z + .1, roll=-1.5 * k * SM(t / 3), t=t)

    def dark(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        OUT = (.30, .75, 1.20, 1.72)
        self.tubes(t, OUT)
        self.put(self.a, 0, 1.00, 0, -.22)
        self.you.show('dread_press' if t < OUT[1] else 'situp', .52, y=.12)
        end = SM((t - OUT[3]) / .1)
        self.level('warm', .7 * (1 - end))
        self.level('cold', 1 - .4 * end)
        self.level('face', 1 - .8 * end)
        self.level('phone', 1 + 1.4 * end)
        cx = np.interp(t, (0, .5, 1.6, 2.2), (-1.95, -1.55, .34, .46))
        self.look((cx + .1, -3.9 + .9 * SM((t - 1.2) / 1.0), 1.16), (cx, .2, 1.36 - .28 * SM((t - 1.2) / .9)), 36, 2.8, focus=3.9 - .9 * SM((t - 1.2) / 1.0), t=t)


NAP = {**{f'nap{i}': (S(yaw=8, hips=.42, lean=-8, nod=20 + 3 * i, tilt=16, look=8, hands={'L': (.08, -.22, .70), 'R': (-.08, -.22, .70)}, curl={'L': .6, 'R': .6}, feet={'L': (.14, -.50, 0), 'R': (-.12, -.46, 0)}, toes={'L': 16, 'R': 12}), S(eye='shut', brow='calm', mouth='ah' if i else 'oo')) for i in (0, 1)},
       'awake': (S(yaw=20, hips=.42, lean=-14, nod=-2, look=20, hands={'L': (.30, -.10, .60), 'R': (-.30, -.10, .60)}, curl={'L': .2, 'R': .2}, feet={'L': (.14, -.52, .10), 'R': (-.12, -.50, .06)}, toes={'L': 26, 'R': 22}), SHOCK)}


class Hall(Port):
    """The run. You shout into the phone. Then every screen in the airport means you."""
    who = tuple(f'shout{i}_{m}' for i in range(8) for m in TALK[:3])
    SCREEN = ((1.3, ['YELLOW', 'COAT']), (4.9, ['YELLOW', 'COAT']), (8.3, ['PLEASE', 'HURRY']), (12.1, ['PLEASE', 'HURRY']))
    SPEED = 3.05
    CHIME = 2.05

    def more(self):
        super().more()
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.things = {'seat': c('modular_street_seating', wide=1.6), 'bin': c('metal_trash_can', size=.80), 'cart': c('CoffeeCart_01', size=1.9, turn=12), 'plant': c('potted_plant_04', size=1.0), 'wet': c('WetFloorSign_01', size=.62), 'case': c('cardboard_box_01', wide=.5)}
        self.nap = cutouts.sprites('port_sleeper', lambda: folk.Person(**SLEEPER), NAP, P)

    def build(self):
        slab('glass', pane(N(20), N(4.2), 122), (7, 1.5, 0), .08, pixel=P)
        slab('out', apron(1100, 300), (7, 6.2, -1.2), .02, pixel=.030)
        self.floor(7, 20, size=40, rough=.10)
        slab('ceil', plate(N(20), N(1.5), STEEL, 6, (122, 28), .3, .30), (7, .9, 3.62), .3, pixel=P)
        for k, x, y in (('seat', .2, .95), ('seat', 3.2, .95), ('plant', 2.1, 1.05), ('bin', 6.7, .9), ('seat', 6.0, 1.0), ('cart', 9.9, .85), ('plant', 11.4, 1.0), ('seat', 13.6, .95)):
            slab(k, self.things[k], (x, y, 0), .06, pixel=P)
        self.wet = slab('wet', self.things['wet'], (0, 0, 0), .04, pixel=P)
        slab('trolley', props.trolley(), (7.65, .55, 0), .05, pixel=P)
        slab('box', self.things['case'], (7.80, .60, .13), .10, pixel=P)
        for x, rows, ground, ink in ((.75, ('SLEEP', 'WELL'), ('1a1f3c', '2d3468', '4a549c'), 'ffd98a'), (5.05, ('FLY', 'LIGHT'), ('3a1015', '7a2524', 'c0452f'), 'fff0cf'), (11.0, ('MISS', 'HOME?'), ('0f2a30', '1c4a52', '2f7078'), 'ffd98a')):
            slab('poster', props.poster(rows, ground, ink, 62, 84, big=2), (x, 1.40, .95), .03, pixel=P)
        self.nap = Actor(self, 'nap', self.nap)
        self.pillar = [slab('pillar', plate(N(.22), N(4), pal('070b15', '0d1526', '162238'), 8, (0, 60), .3, .4), (x, -1.35, 0), .2, pixel=P) for x in (4.25, 10.2)]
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
        self.you = Actor(self, 'you', self.pics)
        self.notes = self.stream('notes', 150, pal('a9d09a')[0].tolist(), .5, 5.0)

    def where(self, t):
        return -1.2 + self.SPEED * t

    def run(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        x = self.where(h)
        i = int(h * 15) % 8
        m = said('feet', said('run'))
        self.you.show(f"shout{i}_{'ee' if m == 'oo' else m}", x, y=-.22)
        self.put(self.a, 1 if t > .5 else 0, x - .66, .05 * abs(math.sin(h * 17)), -.02, roll=30 + 9 * math.sin(h * 13))
        self.notes(t, lambda b: (self.where(b) - .55, -.06, .55))
        self.follow(x, -.22)
        # somebody sleeps through everything, until you come by
        self.nap.show('awake' if x > 2.2 else f'nap{int(h * 1.6) % 2}', 3.38, 0, .80)
        # the suitcase takes the floor sign with it
        q = np.clip((x - .62 - 5.3) / 1.0, 0, 1)
        self.wet.location, self.wet.rotation_euler = (5.3 + 1.1 * q ** .7, .10, .9 * math.sin(math.pi * q) * .5), (0, math.radians(470 * q), 0)
        for k, (a, b) in enumerate(self.sc):
            d = t - self.CHIME - .10 * k
            on = d > 0 and (d > .25 or int(t * 24) % 2)
            a.hide_render, b.hide_render = on, not on
        near = min(range(len(self.SCREEN)), key=lambda k: abs(self.SCREEN[k][0] - x - .5))
        self.lamps['screen'][0].location.x = self.SCREEN[near][0]
        # the dark runs after you
        edge = x - 1.5 + .5 * SM((t - 3.9) / 1.2)
        lit = [q for q in self.LAMP if q > edge]
        for k, q in enumerate(self.LAMP):
            power(self.cone[k], .30 if q > edge else 0)
        for name, k in (('hall', 0), ('hall2', 1)):
            self.lamps[name][0].location.x = lit[min(k, len(lit) - 1)]
        self.lamps['sky'][0].location.x = x + .6
        cx = x + .22 + .30 * math.sin(t * 2.4)
        z = 3.10 + .65 * SM((t - 1.7) / .8)                        # near while you shout, then back, so the screens fit
        self.look((cx - .25, -z, .92 + .06 * math.sin(h * 15)), (cx, .3, 1.22 + .28 * SM((t - 1.7) / .8)), 30, 3.5, roll=-3 + 2.5 * math.sin(t * 1.9), focus=z, shake=.008, t=t)


class Gate(Port):
    """An empty gate at night. He sits as far away from it as he can."""
    who = tuple(f'run{i}' for i in range(8)) + ('stop', 'brace', 'proud') + tuple(f'free{i}' for i in range(10)) + tuple(f'{k}_{m}' for k in ('ask', 'over') for m in TALK) + tuple(f'order_{m}' for m in TALK[:3])
    SEATS = (-2.3, -.65, 1.12)
    MONEY = 2.62                                                 # where the bag with the money is left standing

    def more(self):
        super().more()
        self.mans = cutouts.sprites('port_man4', lambda: Suit(**MAN), MANS, P)
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.things = {'seat': c('modular_street_seating', wide=1.6), 'bin': c('metal_trash_can', size=.80), 'plant': dead(c('potted_plant_04', size=1.0))}

    def build(self):
        slab('glass', pane(N(13), N(4.2), 122), (1, 1.5, 0), .08, pixel=P)
        slab('out', apron(1000, 300, 8), (1, 6.2, -1.2), .02, pixel=.030)
        self.floor(1, 13, size=40, rough=.10)
        slab('ceil', plate(N(13), N(1.5), STEEL, 6, (122, 28), .3, .30), (1, .9, 3.62), .3, pixel=P)
        slab('sign', writing(['GATE 13'], 2, 120, 34, ink=pal('ffb65a')[0], ground=pal('0a0f1a', '101828', '182238'), glow=.3, light=2.6), (.1, .80, 2.72), .06, pixel=P)
        self.seats = [slab('seat', self.things['seat'], (x, .62, 0), .06, pixel=P) for x in (-2.3, -.65, 1.12)]
        slab('plant', self.things['plant'], (3.12, .42, 0), .06, pixel=P)
        slab('bin', self.things['bin'], (-1.42, .8, 0), .06, pixel=P)
        slab('shoe', props.shoe(), (.60, -.55, 0), .07, pixel=P)      # not his. He is not the first
        slab('warn', props.notice(('DO NOT', 'LEAVE BAGS', 'ALONE'), '8a6a20'), (1.42, 1.42, 1.62), .02, pixel=P)
        self.lampshade(self.MONEY, 1.82, .30, .40, 1.7)
        self.cone2 = self.beam('cone2', self.MONEY, 1.82, 1.5, 1.82, (1, .74, .42), k=0, y=.26)
        self.lamp('alone', (self.MONEY, -.40, 1.95), (self.MONEY, -.2, .2), .10, 0, (1, .80, .54))
        self.lamps['alone'] = (self.lamps['alone'][0], 42)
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
        self.eyes_in = {k: slab(f'eye{k}', case(3, True, eye=e), (0, 0, 0), .10, pixel=P) for k, e in (('slit', (.35, 0)), ('left', (.85, -.8)), ('mid', (1., 0)), ('right', (.85, .8)))}
        self.a.update({k: slab(f'money{k}', case(k, True), (0, 0, 0), .10, pixel=P) for k in (2, 3)})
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

    def base(self, money=1):
        self.away(self.a, self.b, self.eyes_in)
        self.you.hide()
        self.man.hide()
        self.notes(0)
        for o, x in zip(self.seats, self.SEATS):
            o.location.x, o.rotation_euler = x, (0, 0, 0)
        self.level('gold', 0)
        power(self.warm, 0)
        self.level('alone', .25 * money)
        power(self.cone2, .07 * money)

    def bag(self, h, m, k=0.):
        """Your suitcase breathes. k: how angry it is."""
        breath = math.sin(h * 5.2)
        self.put(self.b, m, .012 * (-1) ** int(h * 12) * k, 0, -.10, roll=1.6 * breath * (1 - k) + 5 * k * math.sin(h * 26), sx=1 + .030 * breath + .10 * k, sz=1 - .020 * breath + .05 * k)

    def spot(self, f):
        self.level('spot', f)
        power(self.cone, .42 * f)

    def ask(self, t):
        """He sits up there. It stands down there. You come in running, and then nobody moves."""
        self.base()
        self.suck(0, t)
        h = math.floor(t * 12 + 1e-6) / 12
        self.bag(h, 1)
        m = said('asked')
        self.man.show(f'tell_{m}' if 3.90 < t < 5.40 else f'bite{int(h * 12) % 2}', 1.06, .35, .42)
        IN = .45
        q = h - IN
        if q > 0:
            x = -2.75 + 3.3 * q
            if x < -1.10:
                self.you.show(f'run{int(h * 15) % 8}', x, y=-.2)
                self.put(self.a, 0, x - .66, .05 * abs(math.sin(h * 17)), -.32, roll=30)
            else:
                k = q - 1.65 / 3.3
                x = -1.10 + .24 * SM(k / .25)
                self.you.show('stop' if k < .45 else f"ask_{said('why')}", x, .004 * (int(h * 6) % 2), -.2)
                self.put(self.a, 0, x - .50, 0, -.32, roll=14 if k < .45 else 0)
        self.follow(1.06 if t < 1.0 else np.interp(t, (1.0, 1.5, 3.6, 4.0), (.6, -.9, -.9, .95)), -.2)
        self.spot(1 if (t < .4 or t > .55) and not (1.35 < t < 1.46) else .2)
        a, b = SM((t - .75) / .70), SM((t - 3.45) / 1.1)
        cx = .92 * (1 - a) + .04 * a + .56 * b
        z = 3.1 * (1 - a) + 4.5 * a - 1.35 * b
        self.look((cx + .2, -z, 1.02), (cx, .3, 1.04 + .02 * a - .04 * b), 36, 2.8, roll=-2 + 2 * a, focus=z + .1, t=t)

    def zip(self, t):
        """The slow walk of the eye toward the zip. It opens a little more. By itself."""
        self.base()
        self.suck(0, t)
        h = math.floor(t * 12 + 1e-6) / 12
        WIDER = 1.12
        self.bag(h, 1 if h < WIDER else 2)
        self.man.show(f'bite{int(h * 12) % 2}', 1.06, .35, .42)
        self.follow(.1, -.1)
        self.spot(.85 if t < WIDER else .85 * (.4 + .6 * (math.sin(t * 50) > 0)))
        u = SM(t / 1.7)
        z = 1.75 - .95 * u
        self.look((.10 - .06 * u, -z, .62 - .10 * u), (0, 0, .40 - .02 * u), 34, 4, roll=2 * u, focus=z - .10, t=t)

    def drop(self, t):
        """It bursts open and pulls him in, up to the shoes. You talk to it like to a dog."""
        self.base()
        h = math.floor(t * 12 + 1e-6) / 12
        FLY, IN, HEAR, SPIT = .62, .92, 2.42, 2.95
        k = SM(t / .12) * (1 - SM((t - HEAR) / .20))
        self.bag(h, 3 if t < SPIT + .12 else 2, k)
        self.suck(k if k > .02 else 0, t)
        if h < FLY:                                                # holding on to the seat, feet in the air
            u = SM(h / .22)
            self.man.show('cling', 1.24 - .10 * u, .62 + .10 * u + .03 * math.sin(h * 20), .30, roll=-62 * u + 4 * math.sin(h * 23))
        elif h < IN:
            u = (h - FLY) / (IN - FLY)
            self.man.show('fly', 1.14 - 1.0 * u, .72 + .75 * u, .10, roll=-62 - 100 * u)
            self.burst = .35 * math.exp(-max(IN - .04 - t, 0) * 30)
        elif h < SPIT:                                             # head first
            jerk = .05 * abs(math.sin(h * 14)) * k
            self.man.show('still' if k < .4 else f'kick{int(h * 8) % 2}', .02 * math.sin(h * 25) * k, 1.42 - jerk - .10 * SM((h - IN) / .8), .06, roll=180 + 5 * math.sin(h * 18) * k)
        else:                                                      # and out again
            u = min((h - SPIT) / .42, 1)
            self.man.show('fly' if u < .8 else 'dazed', .05 + 1.05 * u, 1.35 * (1 - u) + .55 * math.sin(math.pi * u), .02, roll=(180 - 180 * u) if u < .8 else 0)
        m = said('drop')
        self.burst = max(self.burst, .45 * math.exp(-t * 26))
        x = -.86 + .06 * k
        self.you.show('brace' if h < 1.0 else f"order_{'ee' if m == 'oo' else m}" if h < 3.1 else 'proud', x, y=-.2, roll=3 * k * math.sin(h * 19) * (h < 1.0))
        self.put(self.a, 0, -1.42, 0, -.32)
        self.follow(np.interp(t, (0, .8, 1.1), (.6, .3, -.7)), -.2)
        for o, x in zip(self.seats, self.SEATS):
            o.location.x += (-.10 * np.sign(x) + .012 * math.sin(h * 30 + x)) * k
        self.spot(1 - .55 * k * (math.sin(h * 40) > 0))
        b = SM((t - .95) / .35)
        self.look((.12, -4.0 + .45 * b - .5 * SM((t - SPIT) / .3), 1.10), (-.10 - .12 * b + .42 * SM((t - SPIT) / .3), .3, 1.12), 34, 2.8, roll=3 * k * math.sin(t * 9), focus=3.9 - .45 * b, shake=.022 * k, t=t)

    def mine(self, t):
        """What is that? Mine. And it hops after you like a dog."""
        self.base()
        self.suck(0, t)
        h = math.floor(t * 12 + 1e-6) / 12
        self.spot(.25)
        self.level('gold', 1)
        power(self.cone, .08)
        power(self.warm, .40)
        GO = 2.85
        m = said('what')
        self.man.show('dazed' if h < .25 else f'what_{m}', 1.10, 0, .02)
        self.put(self.a, 0, self.MONEY, 0, -.24)
        q = max(h - GO, 0)
        hop = abs(math.sin(q * 7.5))
        if q > 0:
            x = -.62 - 1.12 * q
            self.you.show(f'free{int(h * 12) % 10}', x, y=-.2, left=True)
        else:
            x = -.62
            self.you.show(f"over_{said('mine2')}", x, y=-.2)
        wag = 4 * math.sin(h * 16) * (h > 2.3)
        self.put(self.b, 0, .02 - 1.12 * q, .07 * hop, -.24, roll=(-9 + 8 * math.sin(q * 7.5) if q > 0 else wag), sx=1 + .05 * (1 - hop) * (q > 0), sz=1 - .05 * (1 - hop) * (q > 0), left=True)
        self.follow(np.interp(t, (1.9, 2.2), (1.05, -.5)), -.2)
        a = SM((t - 1.95) / .55)
        cx = .52 - .62 * a - .35 * SM((t - GO) / .8)
        z = 3.5 - .55 * a + .5 * SM((t - GO) / .8)
        self.look((cx + .15, -z, 1.0), (cx, .3, .80 + .16 * a), 36, 2.8, focus=z + .1, t=t)

    def last(self, t):
        """He gets up and runs, all the way out, past the other red bag. The camera goes with him and stays there. The bag's zip opens by itself, and for half a second something looks back."""
        self.base(0)
        self.suck(0, t)
        h = math.floor(t * 12 + 1e-6) / 12
        self.spot(.30)
        UP, GO, PAST = .95, 1.52, 2.30
        flees = lambda q: 1.20 + (2.5 * q - .42 * (1 - math.exp(-3 * q)) if q > 0 else 0)      # slow for two steps, then as fast as he can
        THERE, OPENS, WIDER, EYE = 3.20, 4.75, 5.75, 6.35
        flick = 1 if not (OPENS < t < OPENS + .30) else .25 + .75 * (math.sin(t * 60) > 0)
        self.level('alone', flick)
        power(self.cone2, .30 * flick)
        man = 1.10
        if h < UP:
            self.man.show('after0' if h < .60 else 'after1', man, 0, .02)
        elif h < GO:
            k = 'up0' if h < UP + .17 else 'up1' if h < UP + .38 else 'up2'
            man = 1.10 + .10 * (h - UP) / (GO - UP)
            self.man.show(k, man, 0, .02)
        else:
            man = flees(h - GO)
            if man < 5.4:
                self.man.show(f'run{int((h - GO) * 15) % 8}', man, y=.05)
        self.follow(man if t < THERE - .6 else self.MONEY, -.1 if t < THERE - .6 else -.24)
        w = max(h - PAST, 0)                                       # the wind of him makes the bag rock, once
        shiver = 5 * math.exp(-4 * w) * math.sin(w * 13) * (w > 0) + 3 * math.sin(h * 40) * (OPENS - .1 < h < OPENS + .35)
        if h < EYE or h > EYE + .62:
            self.put(self.a, 0 if h < OPENS else 1 if h < WIDER else 2 if h < WIDER + .34 else 3, self.MONEY, 0, -.24, roll=shiver)
        else:
            e = h - EYE
            k = 'slit' if e < .08 or e > .54 else 'left' if e < .25 else 'mid'
            self.put(self.eyes_in, k, self.MONEY, 0, -.24)
        END = self.MONEY + .06                                     # the camera runs with him, a little behind, and stays at the bag
        cx = sum(1.02 + min(max(flees(t - GO - i * .05) - 1.20, 0), END - 1.20) * (END - 1.02) / (END - 1.20) for i in range(-2, 9)) / 11
        u, v = (cx - 1.02) / (END - 1.02), SM((t - THERE - .1) / 3.0)
        z = 3.2 - .6 * u - 1.05 * v
        self.look((cx + .10 * (1 - v), -.2 - z, .90 - .35 * v), (cx, .1, .84 - .12 * u - .33 * v), 36, 2.8, focus=z, t=t)


class Kneel(Port):
    """Down on your knees in front of it. Through your own eyes."""
    who = ()
    PIX = .0066

    def more(self):
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.things = {'seat': c('modular_street_seating', wide=1.6)}
        self.mans = cutouts.sprites('port_man_near', lambda: Suit(**MAN), {k: MANS[k] for k in ('dazed', 'what_press')}, P / 2, far=False)        # he is close to you here

    def build(self):
        slab('glass', pane(N(7), N(4.2), 122), (.3, 3.2, 0), .08, pixel=P)
        slab('out', apron(700, 300, 8), (0, 7.5, -1.6), .02, pixel=.030)
        self.floor(0, 8, -1.2, 5, size=40, rough=.10)
        slab('seat', self.things['seat'], (.55, 2.3, 0), .06, pixel=P)
        slab('seat', self.things['seat'], (-1.2, 2.5, 0), .06, pixel=P)
        self.man = Actor(self, 'man', {k: v for k, v in self.mans.items() if k[-1] != '!'}, pixel=P / 2)
        self.b = {k: slab(f'yours{k}', case(k, handle=False), (0, 0, 0), .16, pixel=self.PIX * 1.5) for k in range(4)}
        tag = writing(['MINE'], 1, 30, 16, ink=INK, ground=pal('b99f74', 'd8c296', 'efe0bb'), light=0)
        self.tag = slab('tag', tag, (0, 0, 0), .004, pixel=.0045, left=0)
        self.lamp('spot', (.1, .3, 2.7), (0, .8, .4), .4, 60, (.80, .88, 1))
        self.lamp('gold', (.1, .2, 2.4), (0, .8, .4), .5, 0, (1, .72, .42))
        self.lamps['gold'] = (self.lamps['gold'][0], 48)
        self.lamp('sky', (0, 3.0, 3.2), (0, 1, .4), 1.2, 110, (.48, .66, 1))
        self.lamp('man', (.2, 1.4, 1.7), (.7, 2.4, .8), .5, 24, (.80, .88, 1), True)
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
        """Good boy. A pat, a scratch behind the handle, and it closes by itself."""
        t = t + .62
        h = math.floor(t * 12 + 1e-6) / 12
        CALMS = 1.28
        k = 1 - SM((t - CALMS) / .16)
        self.suck(k if k > .02 else 0, t, (0, .78, .42))
        m = 2 if t < 1.85 else 1 if t < 2.55 else 0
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
        self.tag.location, self.tag.rotation_euler = (.215 * (1 + .05 * k), .772, .40 * (1 - dip)), (0, math.radians(18 + wag - 70 * k * abs(math.sin(h * 19))), 0)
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
        self.man.show('dazed' if t < 1.9 else 'what_press', .46, .02, 1.75)
        d = SM(t / 1.0)
        self.look((0, -.30 + .34 * d, 1.26 - .30 * d), (.03, .80, .50 - .04 * d + .04 * w), 27, 4, focus=1.10 - .33 * d, roll=2.5 * k * math.sin(t * 7), shake=.007 * k, t=t)


FILM = 'wrong_suitcase'
T = [0]                                                        # each shot and how long it lasts
SHOTS = []
for _long, _place, _what in ((5.9, Belt, 'grab'), (1.8, Row, 'peek'), (2.1, Stall, 'cash_view'), (3.5, Row, 'whisper'), (3.3, Stall, 'ring'), (2.2, Row, 'beg'), (3.6, Stall, 'live'), (3.3, Row, 'fear'), (2.1, Row, 'dark'),
                             (5.1, Hall, 'run'), (5.6, Gate, 'ask'), (1.7, Gate, 'zip'), (3.5, Gate, 'drop'), (2.8, Kneel, 'pat'), (3.8, Gate, 'mine'), (7.4, Gate, 'last')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), _place, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])                     # picture second, film second: put more pairs in between to slow a moment down
SHOTS = PACE.shots(SHOTS)

say = lambda shot, t, *a, **k: voice.say(AT[shot] + t, *a, **k)
LINES = PACE.lines([
    say('grab', .06, 'bags', '', .20, 'street', cold=True, db=-2),
    say('grab', 1.95, 'please', '', .20, 'street', cold=True, db=-2),
    say('grab', 3.40, 'mine', "THAT ONE'S MINE.", .115, 'near'),
    say('whisper', 1.50, 'notmine', "THIS ISN'T|MINE.", .14, 'near', db=-1),
    say('ring', 1.62, 'have', 'I HAVE|YOUR SUITCASE.', .66, 'phone'),
    say('beg', .15, 'back', "I'LL BRING THE|MONEY BACK!", .14, 'near'),
    say('live', .22, 'keep', 'KEEP THE MONEY.', .20, 'phone'),
    say('live', 1.36, 'take', 'JUST TAKE|YOURS BACK.', .20, 'phone'),
    say('fear', .45, 'open', 'DID YOU|OPEN IT?', .14, 'near'),
    say('fear', 1.95, 'little', 'ONLY A LITTLE.', .13, 'phone'),
    say('run', .15, 'run', "DON'T RUN!", .115, 'near', db=2),
    say('run', .92, 'feet', 'FEET OFF|THE FLOOR!', .14, 'near', db=2),
    say('run', 2.35, 'yellow', 'PASSENGER IN THE|YELLOW COAT.', .20, 'street', cold=True, db=-1),
    say('run', 4.32, 'hurry', 'PLEASE HURRY.', .20, 'street', cold=True, db=-1),
    say('ask', 1.72, 'why', 'WHY DID YOU|OPEN IT?', .29, 'near'),
    say('ask', 4.02, 'asked', 'IT ASKED ME TO.', .21, 'near', pan=.35),
    say('drop', 1.00, 'drop', 'HEY!|DROP IT!', .29, 'near', db=4),
    say('pat', .95, 'good', 'GOOD BOY.', .24, 'ear'),
    say('mine', .25, 'what', 'WHAT IS THAT?', .21, 'near', pan=.35),
    say('mine', 2.30, 'mine2', 'MINE.', .29, 'near', pan=-.2),
    say('last', 3.30, 'bags', 'MANY BAGS|LOOK ALIKE.', .20, 'street', cold=True, db=-3),
    say('last', 5.55, 'please', 'PLEASE|CHECK YOURS.', .20, 'street', cold=True, db=-3)])
NAMES = {q['name']: i for i, q in enumerate(LINES)}


HALL = (-13, .9)                                              # big, tiled, empty


def cues():
    """Every sound and the moment it belongs to. One clear sound for one thing you see, and nearly silence between them. The voices (LINES) go on top."""
    from soundtrack import bed, cue
    at = lambda shot, t, name, *a, **k: cue(AT[shot] + t, name, *a, **k)
    room = lambda shot, end, *a, **k: bed(AT[shot], AT[end] if end else T[-1], *a, **k)
    tile = lambda shot, t, i, db=0., **k: at(shot, t, f'e_tile_{i % 9 + 1}', 'foley', db, cut=.32, label='step', **k)
    lights = lambda shot, t, i=0, **k: at(shot, t, 'e_switch_2', 'hit', -7 + 2.4 * i, cut=.6, pan=-.4 + .15 * i, with_=[cue(0, 'e_switch_1', 'hit', -9 + 2.4 * i, pitch=-5, cut=.8)], label='lights out', **k)
    out = [room('grab', 'peek', 'e_belt', -39, (.01, .02)), room('peek', 'run', 'room', -52), room('ask', 'drop', 'room', -52), room('pat', None, 'room', -54, (.4, .3))]
    # the belt
    out += [at('grab', .02, 'e_dingdong', 'chime', -7, lowpass=4200, cut=1.2, label='airport chime'),
            at('grab', 4.32, 'hinge_1', 'foley', 0, anchor='peak', cut=.6, label='takes the handle'), at('grab', 4.52, 'body_1', 'hit', -5, label='suitcase lands'),
            at('grab', 4.62, 'e_roll', 'foley', -3, anchor='start', cut=1.2, fade_in=.08, fade_out=.8, pan=.4, label='rolls away'),
            at('grab', 4.90, 'e_flag', 'foley', 2, cut=.5, pitch=-4, pan=-.3, with_=[cue(0, 'rubber_2', 'foley', -7, cut=.4)], label='rubber flap'),
            at('grab', 5.40, 'zip_1', 'foley', -4, anchor='start', cut=.22, pan=-.2, label='the zip moves')]
    # open
    out += [at('peek', .28, 'zip_2', 'foley', 1, anchor='start', cut=.8, label='zip'), at('peek', 1.16, 'body_3', 'foley', 1, with_=[cue(.02, 'cloth_1', 'foley', -5, cut=.4)], label='lid'),
            at('peek', 1.45, 'gasp_1', 'foley', -5)]
    out += [at('cash_view', 1.05, 'crumple_2', 'foley', -9, cut=.5, label='fingers on paper')]
    # the phone
    out += [at('ring', t, 'buzz_3', 'foley', 1, anchor='start', cut=.36, label='phone buzzes') for t in (.02, .62)]
    out += [at('ring', 1.32, 'e_switch_2', 'foley', -10, pitch=7, cut=.3, label='answers')]
    out += [at('live', 2.72, 'zip_1', 'foley', -2, anchor='start', cut=.35, lowpass=3000, label='the zip moves, on the phone')]
    # the lights go out, one row after the other
    out += [lights('dark', t, i) for i, t in enumerate((.30, .75, 1.20, 1.72))]
    # run
    out += [at('run', 2.02, 'e_dingdong', 'chime', -2, lowpass=4200, cut=1.3, label='airport chime'),
            at('run', 0, 'e_roll', 'foley', 0, anchor='start', loop_to=5.1, cut=5.1, fade_in=.03, fade_out=.10, pitch=2, label='wheels, fast'),
            at('run', 2.42, 'clang_1', 'hit', -5, cut=.7, label='the floor sign flies')]
    out += [tile('run', .10 + i * .2667, i, 1) for i in range(19) if i != 8]          # the chime is louder than that step
    # the gate
    out += [tile('ask', .50, 7, -2, pan=-.5), tile('ask', .77, 8, 0, pan=-.45), at('ask', .98, 'rubber_1', 'foley', 0, cut=.4, pan=-.3, label='you stop'),
            at('ask', 1.10, 'breath', 'foley', -9, anchor='start', cut=.6, fade_in=.05, fade_out=.3, label='out of breath')]
    out += [at('zip', 1.10, 'zip_1', 'foley', 3, anchor='start', cut=.40, label='two fingers more'), at('zip', .10, 'growl_1', 'hit', -13, anchor='start', cut=1.4, fade_in=.5, fade_out=.3, label='it breathes')]
    out += [at('drop', .06, 'slam_2', 'hit', 1.5, with_=[cue(-.22, 'zip_2', 'foley', 1, anchor='start', cut=.24), cue(0, 'e_boom', 'hit', -4)], label='it bursts open'),
            at('drop', .10, 'e_wind', 'hit', -9, anchor='start', cut=2.45, fade_in=.25, fade_out=.10, label='it pulls'), at('drop', .55, 'e_roar', 'hit', -3, label='roar'),
            at('drop', .94, 'body_2', 'hit', -2, label='he goes in'), at('drop', 2.96, 'e_whoosh', 'hit', -3, cut=.5, label='and out'), at('drop', 3.36, 'body_1', 'hit', 0, pan=.35, label='he lands')]
    # the hand
    out += [at('pat', t, 'body_2', 'foley', 1, pitch=3, cut=.3, label='pat') for t in (.66, 1.73, 2.10)]
    out += [at('pat', 1.35, 'e_purr', 'foley', 3, anchor='start', cut=1.45, fade_in=.3, fade_out=.3, lowpass=2600, label='it purrs'), at('pat', 1.93, 'zip_1', 'foley', -4, anchor='start', cut=.3, label='shut')]
    # and away
    out += [tile('mine', 2.98, 0, -1, pan=-.2)]
    out += [at('mine', 3.06 + i * .419, 'body_1', 'foley', 2, pitch=2, cut=.3, pan=-.05 - .1 * i, with_=[cue(0, 'hinge_1', 'foley', -6, cut=.2)], label='it hops after you') for i in range(2)]
    # the other one
    out += [at('last', .98, 'cloth_1', 'foley', 0, cut=.4, pan=.05, label='he turns over'), at('last', 1.16, 'rubber_1', 'foley', 0, cut=.35, pan=.05, label='his foot slips')]
    out += [tile('last', 1.60 + i * .2667, i, 1 - 2.2 * max(i - 3, 0), pan=min(.1 + .12 * i, .8)) for i in range(8)]
    out += [at('last', 2.40, 'hinge_1', 'foley', -5, cut=.3, pan=.1, label='the other bag rocks')]
    out += [at('last', 4.78, 'e_switch_2', 'foley', -8, pitch=5, cut=.4, label='lamp flickers'), at('last', 4.80, 'zip_1', 'foley', 0, anchor='start', cut=.40, label='its zip'), at('last', 5.76, 'zip_1', 'foley', 1, anchor='start', cut=.55, pitch=-2, label='wider')]
    return PACE.cues(out)
