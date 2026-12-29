"""Open wide: the dentist finds somebody living in your mouth. You both look. Then the sky over your own street opens."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np
from mathutils import Vector as V

import cutouts
import fire
import folk
import pace
import props
import town
import trees
import voice
from acting import Act, alive, arm, pose, sit, stand
from pixel import Part, Skin, pal, slab
from robbing_the_bank import INK, Eyes, Robber, writing
from stage import N, P, SM, Actor, Bits, Stage, cloud, planks, power, shine, stones, wet
from town import letters

FILM = os.path.basename(__file__)[:-3]
A = np.array
S, F = lambda **q: q, lambda *a: {**folk.feel(*a), 'mask': None}
M = lambda *a: {**folk.feel(*a), 'mask': 1.}
WHO = town.people()
TALK = ('press', 'ah', 'ee', 'oo')
said = lambda name, rest='press': voice.mouth(FILM, LINES[NAMES[name]], 0, rest)
step = lambda t, n=12: math.floor(t * n + 1e-6) / n             # people change 12 times a second
grow = lambda t, a, b: SM((t - a) / (b - a))
lerp = lambda t, ts, vs: float(np.interp(t, ts, vs))
WOOD = pal('2c1610', '4c281a', '7a4428', 'a86a3e', 'd49a60')
MINT = pal('4a6a62', '7a9e92', 'aacab8', 'd4ecdc', 'f2fcf2')
METAL = pal('2c3038', '5c6270', '949aa8', 'ccd0d8', 'f8faff')
ENAMEL = pal('6e5e50', 'a4927c', 'd2c2a4', 'ece0c4', 'faf4e2')
GOLD = pal('4a2a08', '8a5a14', 'c8922a', 'f0c654', 'fff0a8')
GUM = pal('2e0c1a', '5a1c30', '8e3448', 'bc5662', 'e08a88')
TEAL = pal('0c3038', '145059', '1f7a80', '3fa8a4', '8ad8cc')
WARM = pal('8a3f16', 'd8812e', 'ffc163', 'ffe9ad')


# ---------- the dentist ----------
def cloth(w, h):
    """The mask: mint green, three folds, and a small smile somebody drew on it."""
    s = Skin(w, h, 3)
    x, y = (s.x - w / 2 + .5) / (w / 2), (s.y + .5) / h
    fold = (abs(y - .30) < .03) | (abs(y - .52) < .03) | (abs(y - .74) < .03)
    s.tone(np.clip(.86 - .34 * abs(x) ** 2 - .16 * y - .28 * fold + (s.blotch(7, 3) - .5) * .12, 0, 1), MINT, .3)
    k = .24
    s.c[(abs(x) < k) & (abs(y - .60 - .10 * (1 - (x / k) ** 2)) < .035)] = pal('2a6a6a')[0]
    return s


def muzzle():
    a = np.radians(np.linspace(-78, 78, 9))
    rows = ((.136, .98), (.108, 1.13), (.078, 1.17), (.048, 1.12), (.020, .96), (.000, .72))
    c = A([0, .012, .150])
    g = A([[(k * .155 * math.sin(q), -k ** .5 * .180 * math.cos(q) + .012, z) for q in a] for z, k in rows])
    return c + (g - c) * (1 + A([.06, .15, .04]))


def disc():
    """The round mirror on his forehead."""
    return A([[(r * math.cos(q), -.186 - .012 * (r < .02) - .010 * (r > .05), .262 + r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 13)] for r in (.001, .030, .052, .058)])


def disc_skin(w, h):
    s = Skin(w, h, 3)
    s.tone(np.clip(.55 + .45 * np.sin(s.x / w * 12.5) * (s.y < h * .7) + .2 * (s.y > h * .8), 0, 1), METAL, .3)
    s.glow[:] = .15
    return s


class Masked(Robber):
    """A person with a cloth over mouth and nose. You have to read the eyes."""
    def __init__(self, *a, **q):
        super().__init__(*a, **q)
        u, v = np.meshgrid(np.linspace(0, .26, 9), np.linspace(0, .15, 6))
        bpy.data.objects.remove(self.parts.pop('mask').o)
        self.fixed['mask'] = muzzle()
        self.parts['mask'] = Part(f'{self.name}_cloth', self.fixed['mask'], cloth, False, uv=(u, v), sss=.1)
        self.fixed['disc'] = disc()
        self.parts['disc'] = Part(f'{self.name}_disc', self.fixed['disc'], disc_skin, False)

    def look_like(self, mask=1., **face):
        super(Robber, self).look_like(**face)


# ---------- what they hold ----------
def small_mirror(k=1):
    """The little mirror. Look closely: there is a light on in there."""
    s = Skin(34 * k, 60 * k, 3)
    x, y = s.x / k, s.y / k
    stick = (abs(x - 10 - (y - 17) * .42) < 1.6) & (y > 17)
    R = np.hypot((x - 11) / 1.0, (y - 10) / .94)
    s.a = stick | (R < 10.5)
    s.tone(np.clip(.9 - (x - 8) / 60 - .4 * (y % 7 < 1) * (y > 36), 0, 1), METAL, .3)
    glass = R < 8.6
    s.tone(np.clip(.25 + (s.blotch(3 * k, 3) - .5) * .3, 0, 1), pal('24080e', '4a1420', '7a2c38'), .3, glass)
    for cx, w in ((5.6, 2.4), (10.4, 2.8), (15.6, 2.2)):       # three of your teeth
        tooth_ = glass & (abs(x - cx) < w * .92) & (y > 6.4 + .5 * np.cos((x - cx) * 2))
        s.c[tooth_] = pal('e8dcc0')[0]
        pane = tooth_ & (abs(x - cx) < .8) & (abs(y - 10.4) < 1.1)
        s.c[pane], s.glow[pane] = pal('ffc85a')[0], 1.6
    s.c[glass & (abs(x + y - 12) < 1.2)] = pal('f0f4ff')[0]
    return s


def drill(k=1, spin=0):
    s = Skin(40 * k, 58 * k, 3)
    x, y = s.x / k, s.y / k
    u = (x - 8) * .50 + (y - 14) * .866                         # along the tool
    v = -(x - 8) * .866 + (y - 14) * .50
    body = (u > 6) & (u < 50) & (abs(v) < 3.6 - .9 * (u < 14) + .6 * np.sin(u * .22))
    neck = (u > 0) & (u <= 7) & (abs(v) < 2.6)
    bit = (u > -13) & (u <= 0) & (abs(v) < .95 + .5 * (u < -9))
    s.a = body | neck | bit
    s.tone(np.clip(.9 - (v + 4) / 9 - .35 * ((u % 5 < 1) & (u > 30)), 0, 1), METAL, .3)
    s.tone(np.clip(.8 - (v + 4) / 9, 0, 1), TEAL, .3, body & (u > 16) & (u < 28))
    s.c[bit & (((u * 1.1 + v * 1.4 + spin * 1.6) % 3.2) < 1.3)] = pal('3a3e48')[0]
    return s


def bent(k=1):
    """What is left of it."""
    s = drill(k)
    x, y = s.x / k, s.y / k
    u = (x - 8) * .50 + (y - 14) * .866
    s.a &= (u > -3) | (np.hypot(x - 1.5, y - 6) < 1.6)
    s.a |= (np.hypot(x - 2.0, y - 3.5) < 4.6) & (np.hypot(x - 2.0, y - 3.5) > 3.2) & (x > 1)
    return s


def glass(k=1, full=True):
    s = Skin(20 * k, 28 * k, 3)
    x, y = abs(s.x / k - 9.5), s.y / k
    s.a = (x < 9.2 - y * .06) & (y > .6) & (y < 27)
    s.tone(np.clip(.6 + .4 * (abs(s.x / k - 4) < 1.2) - .1 * (y / 28), 0, 1), pal('4a7a8c', '7ab0c0', 'aed8e0', 'e4f8fa'), .3)
    water = (y > 7 + .5 * np.sin(s.x / k)) & (y < 25)
    s.tone(np.clip(.8 - y / 40 + .3 * (abs(s.x / k - 4) < 1.4), 0, 1), pal('1c5a86', '2e86b4', '58b4d8', 'a4e4f4'), .3, water)
    s.glow[water] = .22
    s.c[(y > 1) & (y < 2)] = pal('f0fcff')[0]
    return s


def brolly(open_=False):
    """Red, and stronger than it looks."""
    RED = pal('4a0c12', '8a1a20', 'c83432', 'f06a54')
    if open_:
        s = Skin(74, 58, 3)
        x, y = s.x - 36.5, s.y
        R = np.hypot(x / 36, (y - 30) / 28)
        s.a = (R < 1) & (y < 30 - 3.5 * abs(np.sin(x * .13))) | (abs(x) < 1.2) & (y >= 26) & (y < 54) | (abs(np.hypot(x - 3, y - 53) - 3) < 1.2) & (y > 52)
        s.tone(np.clip(.9 - R * .5 - .22 * (np.sin(x * .26) > .6), 0, 1), RED, .4)
        s.c[(y >= 28) & (abs(x) < 8)] = pal('5a3a22')[0]
        return s
    s = Skin(13, 66, 3)
    x, y = abs(s.x - 6), s.y
    s.a = (x < np.clip(y * .30, .8, 4.2)) & (y < 44) | (x < 1.2) & (y < 60) | (abs(np.hypot(s.x - 9, y - 60) - 3) < 1.1) & (y > 59)
    s.tone(np.clip(.9 - s.x / 14 - .2 * (y % 9 < 1), 0, 1), RED, .3)
    s.c[y >= 44] = pal('6a4426')[0]
    return s


def ring():
    """The kid is ready for the water."""
    s = Skin(46, 20, 3)
    x, y = s.x - 22.5, (s.y - 9.5) * 2.2
    R = np.hypot(x, y)
    s.a = abs(R - 16) < 6
    s.tone(np.clip(.8 - (R - 10) / 26 - s.y / 60, 0, 1), pal('8a2a1c', 'd8582e', 'f89a4a', 'ffd890'), .3)
    s.c[s.a & (np.sin(np.arctan2(y, x) * 5) > .3)] = pal('f8f0dc')[0]
    return s


THINGS = {'doc': (('mirror', small_mirror), ('drill', drill), ('glass', glass), ('bent', bent)), 'me': (('brolly', brolly), ('open', lambda: brolly(True))), 'kid': (('ring', ring),)}
SLIPPERS = S(trousers=pal('22304c', '3c5278', '6480aa', '98b0d0'), shoes=pal('5a1430', '98305a', 'd85a88', 'f8a8c8'))
PEOPLE = {
    'doc': S(skin='warm', top='coat', coat=pal('5a7a78', '8eaca4', 'c0d8cc', 'e6f4ea', 'fafffa'), shirt=TEAL[:3], trousers=pal('3a5a5c', '5a8080', '86aaa6', 'b4d0c8'), shoes=pal('8a8a88', 'c4c4be', 'ecece4', 'ffffff'), hair=pal('2a2630', '4c4654', '7a7480', 'a8a2a8', 'd8d4d0'),
             locks=folk.swept, skirt=.42, smart=True, seed=71, body=S(tall=1.12, wide=.92, limb=.90)),
    'you': S(), 'me': SLIPPERS,
    'gran': {**WHO['gran'], 'coat': pal('5a2440', '8a3c60', 'c06486', 'e898b0', 'fcd0d8')},
    'boss': {**WHO['boss'], 'top': 'coat', 'coat': pal('2a1848', '462c70', '6c4a9c', '9a78c4', 'd0b8e8'), 'skirt': .55, 'hat': None},
    'kid': WHO['kid'], 'red': WHO['red'], 'learner': WHO['learner']}


def person(k):
    def make():
        q = {a: b for a, b in PEOPLE[k].items() if not (a == 'hat' and b is None)}
        return (Masked if k == 'doc' else Robber)(name=k, **q, far=True, things={n: slab(f'{k}_{n}', f(), (0, 0, 0), .012, pixel=.0105) for n, f in THINGS.get(k, ())})
    return make


# ---------- how they stand, look up, run and swing ----------
each = lambda name, p, face, much=1.: folk.talk(name, p, face, TALK, much)
cycle = lambda name, n, make, face: {f'{name}{i}': (make(i / n), face) for i in range(n)}
LYING = S(yaw=74, lean=-30, l=(.11, -.60, .33), r=(-.10, -.57, .28), hips=.47)
hold_ = lambda n, yaw, side='R', off=(0, -.05, .02): {n: (side, off, -yaw, 0)}
UP2 = S(L=arm(168, 10, 14, 4), R=arm(172, 8, 12, 4), lc='fist', rc='fist')

YOU = {
    'gape': (sit(**{**LYING, 'nod': 4}, L=arm(34, 8, 34, 8, 60), R=arm(30, 8, 36, 8, 60), lc=.9, rc=.9), F('scared', 'ah')),
    'eye': (sit(**{**LYING, 'nod': 12, 'look': -18}, L=arm(34, 8, 34, 8, 60), R=arm(30, 8, 36, 8, 60), lc=.6, rc=.6), F('suspicious', 'press')),
    **each('thanks', sit(**{**LYING, 'lean': -20, 'nod': 8, 'look': -14}, L=arm(30, 8, 40, 8, 60), R=arm(82, 4, 14, 4, 60, -40), lc=.5, rc=.05), F('kind'), .5),
    'pat': (sit(**{**LYING, 'lean': -22, 'nod': 8, 'look': -40, 'tilt': 7}, L=arm(30, 8, 40, 8, 60), R=arm(46, 16, 138, 30, 10), lc=.4, rc=.15), F('kind', 'smile'))}

DOC = {
    'offer': (stand(-1, yaw=-66, lean=10, nod=10, L=arm(4, 10, 30, 14), R=arm(72, 6, 26, 6, 0), rc=.6, held=hold_('glass', -66)), M('tired')),
    'back': (stand(1, yaw=-58, lean=-6, nod=2, L=arm(4, 10, 30, 14), R=arm(34, 10, 74, 10, 0), rc=.6, held=hold_('glass', -58)), M('confused')),
    'shrug': (stand(1, yaw=-30, tilt=9, shrug=.05, nod=0, L=arm(20, 34, 84, -46, -40), R=arm(30, 16, 80, 6, 0), lc=.1, rc=.6, held=hold_('glass', -30)), M('tired')),
    'hear': (stand(-1, yaw=-72, lean=22, nod=14, tilt=-8, L=arm(40, 20, 128, 30, 10), R=arm(8, 10, 60, 10, 0), lc=.1, rc=.6, held=hold_('glass', -72)), M('shock'))}

ME = {
    'out': (stand(1, yaw=-24, nod=6, tilt=4, L=arm(16, 8, 60, 20, 20), R=arm(52, 14, 128, 26, 20), lc='rest', rc='fist'), F('tired', 'oo')),
    'look': (stand(-1, yaw=-20, nod=-26, lean=-6, look=0, L=arm(6, 12, 28, 10), R=arm(4, 12, 24, 10)), F('shock', 'press')),
    'fear': (stand(-1, yaw=-14, nod=-30, lean=-12, look=0, shrug=.03, L=arm(30, 22, 80, 10, 10), R=arm(34, 24, 84, 10, 10), lc='spread', rc='spread'), F('terror', 'gasp')),
    **cycle('run', 8, lambda ph: pose(folk.run(ph, .30, 14), yaw=84, nod=-10), F('panic', 'ah')),
    **each('wait', stand(1, yaw=22, lean=8, nod=-22, L=arm(150, 22, 26, 4), R=arm(146, 24, 30, 4), lc='spread', rc='spread'), F('scared')),
    'grip': (stand(1, yaw=70, lean=-10, nod=-16, **{**UP2, 'R': arm(20, 10, 40, 10)}, held=hold_('brolly', 70, 'R', (.10, -.05, .22))), F('effort')),
    'swing': (S(yaw=78, lean=-26, nod=10, hips=.66, arms={'L': arm(174, 6, 8, 4), 'R': arm(78, 10, 14, 4)}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.09, -.40, .26), 'R': (-.08, -.28, .12)}, toes={'L': 30, 'R': 10}, hair=(.05, 0), cloth=(.07, .02),
                held=hold_('brolly', 78, 'R', (.16, -.05, .10))), F('rage', 'scream')),
    'jam': (S(yaw=78, lean=10, nod=-6, hips=.70, arms={'L': arm(112, 6, 14, 4), 'R': arm(104, 6, 14, 4)}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.09, -.10, .16), 'R': (-.08, .30, .20)}, toes={'L': 10, 'R': -30}, hair=(-.03, 0), cloth=(-.06, .02)), F('effort', 'grit')),
    **{f'hang{i}': (S(yaw=66, lean=-6 + 6 * i, nod=-12, tilt=6 - 12 * i, hips=.70, arms={'L': arm(170, 8, 10, 4), 'R': arm(166, 8, 14, 4)}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.10, -.22 + .34 * i, .10), 'R': (-.09, .16 - .32 * i, .08)}, toes={'L': -20 * i, 'R': -24 * (1 - i)}, hair=(.03 - .06 * i, 0), cloth=(.05 - .10 * i, 0)), F('effort', 'grit')) for i in (0, 1)},
    'peek': (stand(1, yaw=-30, lean=20, nod=-16, hips=.62, L=arm(50, 14, 70, 14, 20), R=arm(16, 10, 50, 10)), F('scared', 'press')),
    'dry': (stand(1, yaw=-8, nod=-4, L=arm(10, 10, 30, 12), R=arm(38, 6, 104, 20, 10), rc='fist', held=hold_('open', -8, 'R', (.0, -.06, .26))), F('blank', 'press')),
    'phew': (stand(-1, yaw=-20, nod=6, tilt=8, L=arm(10, 10, 30, 12), R=arm(60, 20, 128, 20, 10), rc=.2), F('kind', 'smile')),
    'door': (stand(1, yaw=-160, nod=2, L=arm(6, 10, 26, 12), R=arm(50, 8, 40, 10), rc='pinch'), F('calm')),
    'step0': (stand(1, yaw=-60, nod=4, L=arm(6, 10, 26, 12), R=arm(6, 10, 30, 12)), F('calm')),
    'awe': (stand(-1, yaw=-128, nod=-34, lean=-10, L=arm(8, 16, 26, 10), R=arm(8, 16, 26, 10), lc='spread', rc='spread'), F('shock', 'gasp')),
    'awe2': (stand(-1, yaw=-128, nod=-40, lean=-16, shrug=.03, L=arm(34, 26, 60, 10), R=arm(34, 26, 60, 10), lc='spread', rc='spread'), F('terror', 'gasp')),
    'turn': (stand(1, yaw=-16, nod=4, lean=4, shrug=.035, L=arm(20, 12, 70, 10), R=arm(20, 12, 70, 10), lc='fist', rc='fist'), F('terror', 'press'))}


def town_(k):
    """The neighbors."""
    ringed = hold_('ring', 0, 'LR', (0, .02, -.04)) if k == 'kid' else None
    dry = {'R': arm(18, 4, 62, 42, 30), 'rc': .5} if k != 'kid' else {'R': arm(14, 20, 50, 14), 'rc': .5, 'held': ringed}
    return {
        'stand': (stand(1, yaw=-30, tilt=3, L=arm(10, 8, 40, 14), R=arm(14, 8, 50, 16)), F('calm')),
        'look': (stand(-1, yaw=-16, nod=-26, lean=-5, L=arm(8, 12, 30, 10), R=arm(8, 12, 30, 10)), F('shock', 'oo')),
        **cycle('run', 8, lambda ph: pose(folk.run(ph, .30, 12), yaw=-84, nod=-6), F('panic', 'ah')),
        'stare': (stand(1, yaw=-6, nod=-6, L=arm(20, 4, 58, 40, 30) if k != 'kid' else arm(14, 20, 50, 14), lc=.5, **dry), F('blank', 'press')),
        **{f'cheer{i}': (stand(1 if i else -1, yaw=-10, nod=-8, hips=.67 + .03 * i, L=arm(150 + 14 * i, 22, 30 - 14 * i, 4), R=arm(158 - 14 * i, 22, 16 + 14 * i, 4), lc='fist', rc='fist'), F('happy', 'ah' if i else 'laugh')) for i in (0, 1)}}


CROWD = 'gran', 'boss', 'kid', 'red', 'learner'
CASTING = {'you': (person('you'), YOU), 'doc': (person('doc'), DOC), 'me': (person('me'), ME), **{k: (person(k), town_(k)) for k in CROWD}}
alive(YOU, 'gape', 'pat', 'eye'), alive(ME, 'look', 'fear', 'dry', 'awe', 'awe2', 'turn', 'peek'), alive(DOC, 'offer', 'shrug')
for _k in CROWD:
    alive(CASTING[_k][1], 'stand', 'look', 'stare')


# ---------- the street in your mouth ----------
def pane(w=36, h=48, lit=True, seed=1, frame='8a4a2a', life=None):
    """A round-topped window. life: somebody stands behind it."""
    s = Skin(w, h, seed)
    x, y, R = abs(s.x - w / 2 + .5), s.y, w / 2
    s.a = (y > R) | (np.hypot(x, y - R) < R)
    inner = (y > R) & (x < R - 4) & (y < h - 5) | (np.hypot(x, y - R) < R - 4)
    s.tone(np.clip(.75 - y / h * .4 + (s.blotch(5, 3) - .5) * .3, 0, 1), np.stack([pal(frame)[0] * k for k in (.45, .75, 1.05, 1.35)]).clip(0, 1), .3)
    if lit:
        k = np.clip(1.05 - np.hypot(x * 1.2, y - h * .42) / h * 1.1 + (s.blotch(9, 3) - .5) * .2, 0, 1)
        s.tone(k, WARM, .4, inner)
        s.glow[inner] = (1.5 * k + .2)[inner]
        curtain = inner & (x > R - 11 - 2.5 * np.sin(y * .16 + seed))
        s.tone(np.clip(.5 + .4 * np.sin(s.x * 1.3), 0, 1), (pal('8a2a24', 'c24a34', 'f08a54'), pal('2a4a6a', '4a7a9a', '9ac4d0'), pal('5a6a24', '8a9a3a', 'c8d07a'))[seed % 3], .3, curtain)
        s.glow[curtain] = .5
        if life:
            q = inner & ((np.hypot(s.x - w / 2 + 2, y - h * .58) < w * .17) | (np.hypot((s.x - w / 2 + 2) / 1.5, y - h * .98) < h * .22))
            s.c[q], s.glow[q] = pal('2a1210')[0], 0
    else:
        s.tone(np.clip(.4 + .5 * (abs(s.x + y - h * .6) < 5), 0, 1), pal('0c0a14', '1c1626', '3a3248'), .3, inner)
    bars = inner & ((x < 1) | (abs(y - h * .46) < 1))
    s.c[bars], s.glow[bars] = pal(frame)[0] * .8, 0
    return s


def front_door(color, number, w=64, h=112, seed=3):
    s = Skin(w, h, seed)
    x, y, R = abs(s.x - w / 2 + .5), s.y, w / 2
    s.a = (y > R) | (np.hypot(x, y - R) < R)
    s.tone(np.clip(.55 + (s.blotch(5, 3) - .5) * .4, 0, 1), WOOD, .4)
    d = (y > R) & (x < R - 5) | (np.hypot(x, y - R) < R - 5)
    s.tone(np.clip(.78 - .4 * (s.x % 11 < 1) - y / h * .25 + (s.blotch(4, 5) - .5) * .35, 0, 1), np.stack([pal(color)[0] * k for k in (.4, .7, 1., 1.35)]).clip(0, 1), .4, d)
    q = d & (np.hypot(x, y - R) < R * .52)
    s.tone(np.clip(1 - np.hypot(x, y - R) / R, 0, 1), WARM, .3, q)
    s.glow[q] = 1.1
    s.c[q & (x < 1)] = WOOD[1]
    s.c[np.hypot(s.x - w + 14, y - h * .62) < 2.6] = GOLD[3]
    m = letters(s, number, w / 2, h * .50, 17)
    s.c[m & d] = GOLD[4]
    return s


def tooth(w, h, seed=1, up=False, colors=ENAMEL, hole=None):
    """A house that grew by itself. up: it hangs from the ceiling."""
    s = Skin(w, h, seed)
    x, v = (s.x - w / 2 + .5) / (w / 2), s.y / h
    u = 1 - v if up else v                                     # 0 at the edge that bites
    n = 2.1 if seed % 2 else 3.1
    cusp = .050 + .045 * np.cos(x * math.pi * n + seed * .7) + .13 * abs(x) ** 5
    side = .985 - .13 * np.clip(u - .3, 0, 1) ** 1.6 - .06 * (1 - u) ** 6
    s.a = (u > cusp) & (abs(x) < side)
    edge = np.clip((side - abs(x)) * w / 2 / 11, 0, 1) * np.clip((u - cusp) * h / 9, 0, 1)
    k = .92 - .20 * abs(x + .15) ** 2.4 + (s.blotch(26, 4) - .5) * .24 + (s.blotch(6, 6) - .5) * .12 - .42 * np.clip(u - .70, 0, 1) - .10 * (x > .55)
    s.tone(np.clip(k * (.55 + .45 * edge), 0, 1), colors, .5)
    r = np.random.default_rng(seed)
    for _ in range(3):                                         # fine cracks
        X, Y, a = r.uniform(-.7, .7) * w / 2 + w / 2, r.uniform(.12, .6) * h, r.uniform(-.5, .5)
        for i in range(r.integers(12, 34)):
            X, Y, a = X + math.sin(a), Y + 1, a + r.normal() * .3
            if 0 < X < w - 1 and 0 < Y < h - 1:
                s.c[int(Y), int(X)] *= .72
    groove = (abs(np.sin(x * math.pi * n / 2 + seed * .35)) < .06) & (u < cusp + .16)
    s.c[groove] *= .78
    if hole:                                                   # somebody ate too much candy
        q = np.hypot((s.x - hole[0] * w) / 1.1, s.y - hole[1] * h) + (s.blotch(5, 8) - .5) * 9
        s.tone(np.clip(q / 26, 0, 1), pal('0c0608', '1c0e0c', '3a2018', '6a442c'), .4, (q < 26) & s.a)
    return s


def gums(w, h, seed=3, up=False, bays=()):
    """Pink, soft, and it holds everything. bays: (middle, half as wide) of each tooth, in pixels."""
    s = Skin(w, h, seed)
    v = s.h - 1 - s.y if up else s.y
    top = np.full(w, 0.)
    X = np.arange(w)
    for m, k in bays:
        top = np.maximum(top, h * .46 * np.sqrt(np.clip(1 - ((X - m) / k) ** 2, 0, 1)))
    s.a = v > top[None, :] + 2
    d = v - top[None, :]
    s.tone(np.clip(.88 - d / h * .7 + .30 * (d < 6) + (s.blotch(14, 4) - .5) * .35 + .22 * (s.blotch(4, 7) > .72), 0, 1), GUM, .5)
    return s


def tongue(w, h):
    """The road. It is a bit bumpy."""
    s = Skin(w, h, 6)
    x, y = s.x, s.y
    k = .52 + (s.blotch(44, 4) - .5) * .5 + (s.blotch(8, 5) - .5) * .25
    bump = np.hypot((x + 5 * (y // 9 % 2)) % 10 - 4.5, y % 9 - 4) < 2.6
    s.tone(np.clip(k + .20 * bump - .10 * ~bump, 0, 1), pal('3a0c1a', '66182a', '94303e', 'c05458', 'e08480'), .5)
    s.c[abs(y - h * .56 - 4 * np.sin(x / 60)) < 2.4] *= .55     # the line down the middle
    dash = (abs(y - h * .30) < 3.2) & (x % 74 < 44)             # toothpaste, neatly
    s.tone(np.clip(.8 + (s.blotch(5, 3) - .5) * .4, 0, 1), pal('8ab8b0', 'c8e8e0', 'ffffff'), .3, dash)
    zebra = (abs(x - w * .565) < 62) & (y < h * .24) & (x % 25 < 14)
    s.tone(np.clip(.8 + (s.blotch(5, 3) - .5) * .4, 0, 1), pal('8ab8b0', 'c8e8e0', 'ffffff'), .3, zebra)
    s.rough[:] = .45
    return s


def cheek(w=700, h=560):
    s = Skin(w, h, 3)
    fold = np.sin(s.x / 31 + 1.6 * np.sin(s.y / 90)) * .5 + np.sin(s.x / 13 + s.y / 60) * .2
    s.tone(np.clip(.44 + .30 * fold + (s.blotch(40, 4) - .5) * .4 - .35 * np.exp(-((s.x - w / 2) / 150) ** 2 - ((s.y - h * .6) / 170) ** 2), 0, 1), pal('14060e', '2c0e1c', '4c1a2c', '74303e', 'a04e54'), .6)
    R = np.hypot((s.x - w / 2) / 1.0, (s.y - h * .62) / 1.35) + 6 * np.sin(np.arctan2(s.y - h * .62, s.x - w / 2) * 5)
    s.tone(np.clip((R - 50) / 60, 0, 1), pal('08030a', '14060e', '2c0e1c', '4c1a2c'), .5, R < 108)
    s.glow[:] = .10
    return s


def uvula():
    s = Skin(30, 74, 3)
    x, y = abs(s.x - 14.5), s.y
    s.a = (x < 5 + .5 * np.sin(y * .2)) & (y < 50) | (np.hypot(x / .95, y - 56) < 14)
    s.tone(np.clip(.85 - s.x / 40 - y / 200 + .3 * (np.hypot(s.x - 10, y - 51) < 3), 0, 1), GUM, .4)
    return s


def lips():
    """The way in."""
    s = Skin(560, 820, 3)
    x, y = (s.x - 279.5) / 155, (s.y - 400) / 225
    R = np.hypot(x, y) + .05 * np.cos(x * 3) * (y < 0)
    s.a = R > 1
    s.tone(np.clip(.95 - (R - 1) * 1.6 + .14 * np.sin(np.arctan2(y, x) * 44) * (R < 1.5) + (s.blotch(9, 4) - .5) * .25, 0, 1), pal('5a2420', '8a4438', 'b86a58', 'd89078', 'f0b89c'), .5)
    return s


def bit(i=0, part='all'):
    """The end of the drill, as big as a tree. i: how far it has turned."""
    s = Skin(46, 250, 3)
    x, y = s.x - 22.5, s.y
    w = np.where(y < 120, 20, np.where(y < 136, 20 - (y - 120) * .6, np.where(y < 206, 7.5, np.clip(15 - abs(y - 226) * .55, 0, 12))))
    s.a = abs(x) < w
    s.tone(np.clip(.62 - .5 * x / np.maximum(w, 1) - .30 * (abs(x) > w - 2) + .25 * (abs(x / np.maximum(w, 1) + .35) < .15), 0, 1), METAL, .3)
    s.tone(np.clip(.7 - .5 * x / 20, 0, 1), TEAL, .3, s.a & (y > 24) & (y < 58))
    s.c[s.a & (y > 66) & (y < 112) & (y % 8 < 2)] = METAL[0]
    flute = s.a & (y > 206) & (((x * .9 + y * .55 + i * 4.2) % 8.4) < 3.4) | s.a & (y > 138) & (y < 204) & (((x * 1.1 + y * .5 + i * 6) % 24) < 3)
    s.c[flute] = METAL[0]
    if part != 'all':                                          # after the bite
        jag = 172 + 6 * abs(((s.x * .9) % 8) - 4) - 10
        s.a &= y < jag if part == 'top' else y > jag + 2
    return s


def pick():
    """A street lamp. It used to be a toothpick."""
    s = Skin(30, N(2.3), 3)
    x, y = s.x - 14.5, s.y
    s.a = (abs(x) < 2.6) & (y > 24) | (np.hypot(x, y - 13) < 12) | (abs(x) < 6) & (y > s.h - 7)
    s.tone(np.clip(.8 - x / 8 + (s.blotch(5, 3) - .5) * .4, 0, 1), pal('8a6438', 'c49a5c', 'ecc88c', 'fff0c4'), .3)
    q = np.hypot(x, y - 13) < 10
    s.c[q], s.glow[q] = pal('fff0c8')[0], 2.2
    s.c[(np.hypot(x, y - 13) >= 10) & (np.hypot(x, y - 13) < 12)] = WOOD[2]
    s.c[(abs(y - 25) < 1.6) & (abs(x) < 5)] = WOOD[1]
    return s


def plate_(rows, ground='2a5a7a', ink='ffffff', w=None, size=15, edge=None):
    w = w or max(len(q) for q in rows) * int(size * .62) + 16
    s = Skin(w, 10 + len(rows) * (size + 2), 3)
    s.tone(np.clip(.72 - s.y / s.h * .3 + (s.blotch(6, 3) - .5) * .25, 0, 1), np.stack([pal(ground)[0] * k for k in (.5, .8, 1.1)]).clip(0, 1), .3)
    d = np.minimum(np.minimum(s.x, w - 1 - s.x), np.minimum(s.y, s.h - 1 - s.y))
    s.c[d == 1] = pal(edge or ink)[0]
    for i, q in enumerate(rows):
        s.c[letters(s, q, w / 2, 5 + size * .55 + (size + 2) * i, size)] = pal(ink)[0]
    return s


# where, how wide, how high, what it is
ROW = ((-6.3, 1.7, 2.7, 'far', 3), (-4.65, 1.5, 3.0, 'hole', 4), (-3.05, 1.6, 2.6, 'sweets', 5), (-1.38, 1.62, 3.1, 'bank', 6), (.45, 1.86, 2.9, 'nine', 7), (3.55, 1.7, 3.0, 'braces', 8), (5.25, 1.6, 2.6, 'far', 9), (6.9, 1.6, 2.9, 'far', 10))


class Mouth(Stage):
    """Crown Street. Your teeth are houses, and the lights are on."""
    air, mood, colors = (.10, .055, .060), (1.35, 1.2, .62), ('2a1020', '8a4a48', 'ffe2b4', .16)
    wide = 7.5

    def more(self):
        super().more()
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', *CASTING[k], P) for k in ('me', *CROWD)}
        self.wood = trees.pictures(2, 'olive')

    def pin(self, at):
        o = bpy.data.objects.new('pin', None)
        bpy.context.scene.collection.objects.link(o)
        o.location = at
        return o

    def halo(self, x, y, z, big, k=.5, rgb=(1, .72, .38)):
        v, u = np.mgrid[0:100, 0:100] / 100.
        g = np.clip(1 - np.hypot(u - .5, v - .5) * 2, 0, 1) ** 2.2
        return shine('halo', g[..., None] * np.array(rgb), (x, y - .04, z), (big, big), k, steps=0)

    def build(self):
        from late_funeral import wash
        from street import flowers
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., pixel=P: slab(n, s, (x, y, z), thick, turn, pixel=pixel)
        W = self.wide
        # --- the road, the pavement, the far end
        g = wet(slab('road', tongue(N(17), N(6.2)), (0, -5.6, -.02), .02, pixel=P, tile=.004))
        g.rotation_euler = (math.radians(-90), 0, 0)
        g = put('path', gums(N(17), N(1.3), 9), 0, .22, .02, .02)
        g.rotation_euler = (math.radians(-90), 0, 0)
        put('kerb', gums(N(17), 9, 4), 0, .20, -.02, .10)
        put('cheek', cheek(), 0, 7.5, -3.2, .02, pixel=.030)
        self.bell = self.pin((0, 6.6, 5.9))
        put('uvula', uvula(), 0, 0, -74 * .026, .10, pixel=.026).parent = self.bell
        bays = [(N(8.5 + x), N(w * .5)) for x, w, *_ in ROW]
        put('gum', gums(N(17), N(.62), 5, bays=bays), 0, 1.06, -.08, .20)
        # --- the houses
        self.panes, self.shines = [], []

        def windows(x, y, z, seed, w=36, h=48, frame='8a4a2a', life=None, order=1., on=True):
            a, b = put('pane', pane(w, h, True, seed, frame, life), x, y, z, .05), put('dark', pane(w, h, False, seed, frame), x, y, z, .05)
            self.panes.append((a, b, order, on))
            if on:
                self.shines.append((self.halo(x, y - .05, z + h * P / 2, 1.5, .30), order))

        colors = {'bank': GOLD}
        for x, w, h, what, seed in ROW:
            put('tooth', tooth(N(w), N(h), seed, colors=colors.get(what, ENAMEL), hole=(.66, .30) if what == 'hole' else None), x, 1.30, 0, .55)
            f = {'bank': '3a2a1a', 'nine': '9a3a2a', 'sweets': 'c8527a', 'hole': '4a5a6a', 'braces': '3a6a5a'}.get(what, '6a4a3a')
            if what != 'hole':
                windows(x - w * .22, 1.27, h * .55, seed, frame=f, order=2 + seed % 3)
                windows(x + w * .20, 1.27, h * .56, seed + 1, frame=f, life=what in ('sweets', 'far'), order=0 if what == 'nine' else 2.4 + seed % 2)
            if what == 'far':
                windows(x - w * .2, 1.27, .62, seed + 2, frame=f, order=3)
        D = lambda x, color, n, seed=3, **k: put('door', front_door(color, n, seed=seed, **k), x, 1.24, .02, .06)
        D(.70, 'c23a2c', '9'), D(-1.02, '6a4a12', '€'), D(-3.36, 'e86a9a', '6', 5), D(-4.98, '4a6a8a', '5', 7), D(3.86, '2e7a5a', '12', 9), D(5.6, '7a4a8a', '13', 11), D(-6.0, '3a5a6a', '4', 12)
        windows(.03, 1.25, .50, 8, 40, 50, '9a3a2a', order=1.2)
        windows(3.15, 1.25, .52, 11, 40, 50, '3a6a5a', True, 2.2)
        # a sweet shop, next to the hole
        put('awn', town.awning(N(1.2), N(.42), pal('8a3a5a', 'c8648a', 'f8a8c0'), pal('a89a8a', 'dccfc0', 'fff8ec')), -2.86, .98, 1.12, .02).rotation_euler.x = math.radians(-46)
        windows(-2.76, 1.25, .42, 6, 52, 50, 'c8527a', order=2.6)
        put('sweetsign', plate_(['SWEETS'], 'b83a6a', 'fff2d8', size=20), -3.05, 1.20, 1.62, .06)
        put('banksign', plate_(['GOLD TOOTH', 'BANK'], '2a1c10', 'ffd878', size=15), -1.38, 1.20, 1.52, .06)
        put('tolet', plate_(['TO LET', 'NICE VIEW', 'SMALL HOLE'], 'e8dcc0', '7a1c1c', size=13), -4.42, 1.16, .74, .05)
        put('street', plate_(['CROWN STREET'], '1c4a7a', size=14), 1.62, 1.12, 2.02, .04)
        pole = Skin(6, N(2.05), 3)
        pole.tone(np.clip(.85 - pole.x / 8, 0, 1), METAL, .3)
        put('pole', pole, 1.62, 1.16, 0, .05)
        # braces: the scaffold never comes down
        for z in (.95, 1.75):
            wire = Skin(N(1.8), 26, 3)
            wire.a = (abs(wire.y - 12.5) < 1.2) | (abs(wire.x % 48 - 24) < 8) & (abs(wire.y - 12.5) < 8)
            wire.tone(np.clip(.9 - wire.y / 30 + .3 * (abs(wire.x % 48 - 24) < 2), 0, 1), METAL, .3)
            put('wire', wire, 3.55, 1.14, z + .55, .05)
        put('works', plate_(['STRAIGHT', 'BY 2031'], 'e8b83a', '1c1a20', size=13), 4.10, .92, .42, .04)
        # --- between the teeth: a small green park
        self.tree = trees.Tree('brocc', self.wood, 2.02, 1.65, 'olive', ground=False) if False else None
        put('broc', broccoli(), 2.10, 1.42, 0, .30)
        put('broc2', broccoli(5, .7), 2.52, 1.05, 0, .20)
        put('nofloss', town.aboard(['PLEASE', 'DO NOT', 'FLOSS'], '1c4a34', gold=(2,), w=62, size=13), 1.70, .72, 0, .05)
        put('bench', planks(N(.86), 16, WOOD, 22, 5), 2.42, .70, .34, .26)
        for dx in (-.32, .32):
            put('foot', planks(8, 28, METAL, 9, 5), 2.42 + dx, .74, 0, .2)
        # --- lamps, pots, a letterbox, a mat
        for i, x in enumerate((-3.95, -.42, 2.86, 6.1)):
            put('pick', pick(), x, .62, 0, .06)
            self.shines.append((self.halo(x, .56, 2.3 - .16, 1.7, .55), 9))
            self.lamp(f'pick{i}', (x, .42, 2.14), None, .06, 13, (1, .74, .42))
        for x, w in ((-2.6, .9), (.03, .55), (3.15, .55), (5.0, .9)):
            put('box', planks(N(w), 14, WOOD, 40, 4), x, 1.02, .30, .16)
            put('bloom', flowers(N(w) - 4, N(.24), int(20 + x * 7)), x, 1.00, .44, .03)
        put('letters', props.letterbox(), 1.18, .72, 0, .16)
        put('mat', props.mat(), .70, .82, .03, .02).rotation_euler.x = math.radians(-84)
        put('paste', tube_(), -2.02, .52, 0, .22)
        put('crumbs', stones(N(.5), N(.30), pal('6a4420', 'a87434', 'dcaa5c', 'f8d898'), 12, 3), 4.75, .46, 0, .3)
        self.missing = put('missing', props.missing(), -.36, 1.18, .82, .01)
        # --- up there: the other half of the street
        self.jaw = self.pin((0, 0, 0))
        ups = [(-5.4, 1.7, 2.2, 13), (-3.7, 1.6, 2.5, 14), (-2.05, 1.55, 2.0, 15), (-.45, 1.6, 2.4, 16), (1.2, 1.6, 2.1, 17), (2.85, 1.6, 2.5, 18), (4.5, 1.6, 2.1, 19), (6.1, 1.5, 2.3, 20)]
        for i, (x, w, h, seed) in enumerate(ups):
            z = 6.25 - h
            q = [put('upper', tooth(N(w), N(h), seed, up=True), x, 1.95, z, .5)]
            k = len(self.panes), len(self.shines)
            windows(x - .28, 1.92, z + .55, seed, 32, 42, order=3 + i % 3), windows(x + .30, 1.92, z + .62, seed + 1, 32, 42, order=3.5 + i % 2, on=i % 3 != 1)
            q += [o for a, b, *_ in self.panes[k[0]:] for o in (a, b)] + [o for o, _ in self.shines[k[1]:]]
            for o in q:
                o.parent = self.jaw
        o = put('gumU', gums(N(17), N(1.2), 7, True, [(N(8.5 + x), N(w * .5)) for x, w, *_ in ups]), 0, 1.80, 5.75, .3)
        o.parent = self.jaw
        far = [put('tooth', tooth(N(1.5), N(2.6), 30 + i), -4.4 + 1.75 * i, 4.2, -.1, .3) for i in range(6)]
        for i, o in enumerate(far):
            windows(o.location.x + .2, 4.17, 1.2, 40 + i, 30, 40, order=4 + i % 2)
        # --- washing on dental floss
        self.line = []
        for y, z, x0, x1, sag, kinds in ((.95, 3.35, -1.4, 3.5, .34, ('shirt', 'socks', 'sheet', 'pants', 'dress')), (1.55, 3.95, -4.7, -.2, .30, ('sheet', 'socks', 'shirt'))):
            L = x1 - x0
            rope = Skin(N(L), N(sag) + 4, 3)
            rope.a = abs(rope.y - 1 - N(sag) * (1 - (2 * rope.x / rope.w - 1) ** 2)) < 1
            rope.c[:] = pal('d8f0ea')[0]
            put('floss', rope, (x0 + x1) / 2, y, z - sag, .01)
            for i, k in enumerate(kinds):
                u = (i + .6) / (len(kinds) + .2)
                s = wash(k, i * 3 + 1)
                pin = self.pin((x0 + L * u, y, z + .01 - sag * (1 - (2 * u - 1) ** 2)))
                o = put('wash', s, 0, 0, -s.h * P * .82, .02, pixel=P * .82)
                o.parent = pin
                self.line.append((pin, i * 1.7 + x0))
        # --- the way in, the drill, its shadow
        self.gate = put('lips', lips(), 0, -5.4, -2.0, .5, pixel=.0165)
        self.tool = self.pin((0, 0, 9))
        self.bits = [put('bit', bit(i), 0, 0, 0, .16) for i in range(4)]
        self.broken = [put('bit', bit(0, k), 0, 0, 0, .16) for k in ('top', 'low')]
        for o in self.bits:
            o.parent = self.tool
        shade = Skin(60, 300, 3)
        shade.a = (abs(shade.x - 29.5) < 24) & (shade.y < 150) | (abs(shade.x - 29.5) < 9)
        shade.c[:] = .05
        self.shade = put('shade', shade, -9, -4.6, 2.6, .05, pixel=.016)
        self.shade.visible_camera = False
        self.stuck = put('stuck', brolly(), 0, 0, 0, .08, pixel=.0115)
        rope = Skin(2, N(4.6), 3)
        rope.c[:], rope.glow[:] = pal('d8f0ea')[0], .1
        self.rope = self.pin((-.55, .42, 6.0))
        put('rope', rope, 0, 0, -4.6, .015).parent = self.rope
        self.spark = [fire.Sparks(f'spark{i}', 90, seed=3 + i, speed=5.2, up=.5, life=.9) for i in range(3)]
        self.dust = self.scraps('dust', 90, (.92, .86, .74), (0, 0, .1), (.5, .2, .1), ((1.1, .3, .6), (0, -.2, .9)), big=3, g=1.4, drag=2.2)
        self.motes = Bits('motes', 70, (1, .90, .80), 1.0)
        self.mote = np.random.default_rng(5).random((70, 5))
        rip = np.mgrid[0:150, 0:260]
        k = np.clip(np.sin(rip[1] / 9 + 2.2 * np.sin(rip[0] / 13)) * np.sin(rip[0] / 8 + 2 * np.sin(rip[1] / 17)), 0, 1) ** 3
        self.ripple = [shine(f'ripple{i}', k[..., None] * np.array((.40, .80, 1.)), (0, y, 2.2), (9.5, 5.6), .5, steps=0) for i, y in enumerate((.86, .40))]
        # --- people and light
        self.who = {k: Actor(self, k, q, pixel=P) for k, q in self.cast.items()}
        self.lamp('sun', (-3.0, -7.4, 6.2), (.2, 1, 1.4), .5, 1250, (1, .92, .80))
        self.lamp('sky', (3.5, -6, 3.5), (0, 1, 1.5), 3.0, 260, (1, .66, .66))
        self.lamp('deep', (0, 4.6, 3.4), (0, 8, 2), 1.4, 90, (1, .42, .40))
        self.lamp('water', (.5, -4.2, 3.2), (0, 1, 1.4), 1.2, 0, (.38, .74, 1))
        self.lamp('home', (.35, .30, 1.6), (.35, 1.6, .8), .5, 0, (1, .70, .36))
        self.rims(warm=(1, .74, .46), cold=(1, .70, .74), face=34, tone=(1, .92, .84))
        self.face_ = self.lamps['face'][0].data.energy

    def base(self, t, T, light=1., on=None, tool=None, spin=0., shade=None):
        """Everybody goes home before each picture. light: how wide your mouth is open. on: which windows are lit, None is all. tool: where the tip of the drill is."""
        for a in self.who.values():
            a.hide()
        for f in (self.dust,):
            f(0)
        for q in self.spark:
            q.put(-1)
        T_ = pace.now(T)
        for o in (self.gate, self.stuck, *self.broken, *self.rope.children, *self.ripple):
            o.hide_render = True
        self.jaw.location.z = 0
        i = int(spin) % 4
        for j, o in enumerate(self.bits):
            o.hide_render = tool is None or i != j
        if tool is not None:
            self.tool.location = tool
        self.shade.hide_render = shade is None
        if shade is not None:
            self.shade.location.x = shade
        for a, b, order, lamp_ in self.panes:
            lit = lamp_ and (on is None or order <= on)
            a.hide_render, b.hide_render = not lit, lit
        for o, order in self.shines:
            o.hide_render = not (on is None or order <= on)
        for n, k in (('sun', light), ('sky', light), ('deep', .15 + .85 * light), *((f'pick{i}', on is None) for i in range(4))):
            self.level(n, max(float(k), .0001))
        self.lamps['water'][0].data.energy = self.lamps['home'][0].data.energy = 0
        self.lamps['face'][0].location, self.lamps['face'][0].data.energy = (0, -2.6, 2.2), self.face_ * max(light, .12)
        self.bell.rotation_euler = (0, math.radians(5 * math.sin(T_ * 1.7)), 0)
        for o, k in self.line:
            o.rotation_euler = (math.radians(6 * math.sin(T_ * 2.0 + k) + 3 * math.sin(T_ * 3.3 + k * 2)), 0, math.radians(2 * math.sin(T_ * 1.3 + k)))
        q = self.mote
        self.motes.put(np.stack([-4 + 8 * ((q[:, 0] + T_ * .012) % 1), -3 + 4 * q[:, 1], .3 + 4 * ((q[:, 2] - T_ * .015) % 1)], 1), .006 + .005 * q[:, 3], .006 + .005 * q[:, 3])
        return T_

    # ---- 3 ----
    def dive(self, t):
        """You say what, and the whole street shakes. A door opens."""
        OPEN = 2.75
        T_ = self.base(t, t)
        h = step(t)
        a = DO['dive']
        loud = math.exp(-max(t - .30, 0) * 3.4) * (t > .30)
        self.gate.hide_render = t > 1.35
        p, q = SM((t - .15) / 2.0), SM((t - 2.5) / 2.6)
        if h >= OPEN:
            x = lerp(h, (OPEN, 3.45), (.70, .52))
            self.who['me'].show(a['me'].at(t), x, .02, lerp(h, (OPEN, 3.45), (.98, .30)))
        for k, x, y, left in (('gran', -1.05, .62, False), ('kid', 2.35, .40, True), ('boss', -2.55, .55, False)):
            self.who[k].show(a['all'].at(t), x, .02, y, left)
        self.follow(.6, .2)
        self.look((.10 + .30 * p, -11.5 + 5.6 * p + .7 * q, 2.3 - .75 * p - .2 * q), (.10 + .32 * p, 1.0, 2.35 - .15 * p - .45 * q), 36 + 2 * p + 8 * q, 5.6, focus=lerp(t, (0, 2.1, 5), (8, 6.9, 6.2)), shake=.05 * loud, t=t)

    # ---- 5 ----
    def shadow(self, t):
        """Something passes in front of the light. It is not a cloud."""
        k = SM((t - .1) / 1.5)
        z = 7.2 - 3.7 * SM((t - 1.0) / 1.7) + .012 * math.sin(t * 90)
        self.base(t, t + 9, light=1 - .30 * k, tool=(.72 + .008 * math.sin(t * 71), .52, z), spin=t * 60, shade=-6.5 + 4.6 * k)
        a = DO['shadow']
        h = step(t)
        for who, x, y, left in (('me', .20, .28, False), ('gran', -.95, .60, False), ('kid', 1.45, .30, True), ('boss', -1.75, .42, False), ('red', 2.45, .40, True)):
            if who != 'me' and h > 2.15:
                self.who[who].show(f'run{int(h * 1.8 * 8 + x * 3) % 8}', x - 2.6 * (h - 2.15), .02, y)
            else:
                self.who[who].show(a['me' if who == 'me' else 'all'].at(t), x, .02, y, left)
        p, q = SM(t / 1.4), SM((t - 1.2) / 1.7)
        self.follow(.2, .2)
        self.look((.10, -6.6 + .5 * p, 1.25), (.12 + .16 * q, .9, 1.55 + .85 * q), 42 + 3 * p - 5 * q, 5.6, focus=6.6, shake=.010 * q, t=t)

    # ---- 6 ----
    def wait_(self, t):
        """Not on my house. Floss, umbrella, and a very bad idea."""
        GO, JAM = 1.72, 2.62
        stop = SM((t - JAM - 1.5) / .5)
        T_ = t if t < JAM else JAM + (t - JAM) * (1 - stop * .9)
        rough = (t > JAM) * (1 - stop)
        tip = V((.72, .52, 3.02 - .16 * SM(t / 2.4)))
        self.base(t, t + 13, light=.70, tool=tip + V((.02 * math.sin(t * 71) * (1 + 1.5 * rough), 0, .012 * math.sin(t * 90) * (1 + 2 * rough))), spin=T_ * (60 if t < JAM else 22), shade=-1.9)
        h = step(t)
        a = DO['wait_']
        me = self.who['me']
        self.dust(min(t * .5 % .9, .9) if t < JAM else 0, (.72, .9, 2.9))
        for who, x, y in (('gran', -.6, .62), ('kid', 1.9, .24), ('boss', -1.4, .40), ('red', 2.9, .46), ('learner', 3.8, .30)):
            self.who[who].show(f'run{int(h * 1.8 * 8 + x * 3) % 8}', x - 2.7 * h, .02, y)
        pivot = self.rope.location
        L = 3.15
        ang = lerp(t, (0, GO), (-47, -47)) if t < GO else -47 + 73 * (1 - math.cos(math.pi * min(1, (t - GO) / (JAM - GO)) * .62)) / (1 - math.cos(math.pi * .62))
        if t < JAM + .35:
            self.rope.rotation_euler = (0, math.radians(-ang if t < JAM else -26 + 60 * (t - JAM)), 0)
            self.rope.children[0].hide_render = False
        if h < 1.05:
            me.show(a['me'].at(t, said('wait')), .10, .02, .28)
        elif h < GO:                                           # to the rope, umbrella in hand
            u = (h - 1.05) / (GO - 1.05)
            x1 = pivot.x + (L - .2) * math.sin(math.radians(-47)) + .1
            me.show(f'run{int(h * 2.1 * 8) % 8}' if u < .8 else 'grip', .10 + (x1 - .10) * min(1, u / .8), .02, .34, u < .8)
        elif t < JAM:
            g = math.radians(-ang)
            hx, hz = pivot.x - L * math.sin(g), pivot.z - L * math.cos(g)
            me.show('swing', hx + .06, hz - 1.72, .36, roll=-ang * .55)
        else:
            i = int((h - JAM) * 7) % 2 if stop < .6 else 0
            me.show('jam' if h < JAM + .20 else f'hang{i}', .30 + .02 * rough * math.sin(t * 60), .62 - .10 * SM((t - JAM) / .4) - .05 * stop, .36, roll=3 * math.sin(t * 5) * (1 + rough))
            o = self.stuck
            o.hide_render = False
            o.location, o.rotation_euler = (.24 + .02 * rough * math.sin(t * 60), .40, 2.18 + .03 * rough * math.sin(t * 47)), (0, math.radians(68 + 3 * rough * math.sin(t * 53)), 0)
            for i, q in enumerate(self.spark):
                s = t - JAM - .32 * i
                q.put(s % .96 if s > 0 and s < 1.9 else -1, (.72, .40, 2.62), floor=.03)
            self.dust((t - JAM) * .6, (.72, .9, 2.6))
        glow = rough * (.7 + .3 * math.sin(t * 57))
        self.lamps['home'][0].location, self.lamps['home'][0].data.energy = (.72, .05, 2.6), 60 * glow
        p, q = SM((t - .8) / .9), SM((t - GO) / (JAM - GO))
        slow = SM((t - JAM) / 1.6)
        hit = math.exp(-max(t - JAM, 0) * 6) * (t > JAM)
        cx = .20 - .85 * p * (1 - q) + .28 * q
        self.follow(lerp(h, (0, 1.05, GO, JAM), (.1, .1, -2.2, .3)), .2, .7 * (h > GO))
        self.look((cx, -6.3 + .5 * q + .9 * slow, 1.35 + .35 * q), (cx + .04, .8, 1.62 + .42 * q), 42 - 3 * p * (1 - q) + 6 * q + 5 * slow, 5.0, roll=3 * math.sin(math.pi * q) - 2 * slow, focus=6.3 - .5 * slow, shake=.05 * hit + .012 * rough, t=t)

    # ---- 7 ----
    def bite(self, t):
        """You bite. Nothing. Then somebody lights a lamp."""
        BITE, LIGHT = .55, 2.70
        k = SM((t - BITE + .14) / .14)
        dark = SM((t - BITE) / .10)
        on = None if t < BITE + .06 else -1 if t < LIGHT else .5 if t < LIGHT + .75 else 1.5 if t < LIGHT + 1.15 else 2.9
        flick = t > LIGHT and int((t - LIGHT) * 24) in (2, 3, 6)
        self.base(t, t + 21, light=.70 * (1 - dark) if t < BITE + .3 else 0, on=-1 if flick else on, tool=None if t > BITE else (.72, .52, 2.9), shade=-1.9)
        self.jaw.location.z = -1.9 * k + .10 * math.sin(min(max(t - BITE, 0) / .25, 1) * math.pi)
        s = t - BITE
        if 0 < s < 3:
            for o, vx, vz, w, z in ((self.broken[0], .5, 2.4, 60, 2.9), (self.broken[1], .9, 1.0, 340, 2.9)):
                zz = z + vz * s - 5 * s * s
                o.hide_render = zz < -.1 and o is self.broken[0]
                o.location, o.rotation_euler = (.72 + vx * min(s, .75), .50, max(zz, .04)), (0, math.radians(min(w * s, 262) if o is self.broken[1] else w * s), 0)
            self.dust(s * .7, (.4, .6, 2.6))
        h = step(t)
        if t > LIGHT + .9:
            u = grow(h, LIGHT + .9, LIGHT + 1.3)
            self.who['me'].show(DO['bite']['me'].at(t), .98 - .26 * u, .02, .92)
        L = self.lamps['home'][0]
        L.location, L.data.energy = (.55, .15, 1.5), 0 if flick or t < LIGHT else 26 * SM((t - LIGHT) / .3)
        self.lamps['face'][0].data.energy = self.face_ * (.7 if t < BITE else .22)
        p = SM((t - LIGHT + .2) / 2.0)
        hit = math.exp(-max(t - BITE, 0) * 5) * (t > BITE)
        self.follow(.7, .9)
        self.look((.42 + .10 * p, -5.6 + 1.0 * p, 1.70 - .35 * p), (.46 + .10 * p, .9, 2.04 - .62 * p), 45 + 9 * p, 5.0, focus=6.4 - 1.0 * p, shake=.07 * hit, t=t)

    # ---- 9 ----
    def stare(self, t):
        """They have seen what a glass of water can do."""
        T_ = self.base(t, t + 29, light=.62)
        a = DO['stare']
        k = SM(t / .8)
        self.lamps['water'][0].data.energy = 420 * k * (1 + .18 * math.sin(T_ * 5.1) + .10 * math.sin(T_ * 8.7))
        for i, o in enumerate(self.ripple):
            o.hide_render = False
            power(o, (.62, .42)[i] * k)
            o.location = (.35 * math.sin(T_ * .9 + i * 2), (.86, .40)[i], 2.2 + .22 * math.sin(T_ * 1.3 + i))
        for who, x, y, left in (('boss', -1.22, .30, False), ('gran', -.55, .10, False), ('me', .24, .02, False), ('kid', .86, -.16, True), ('red', 1.42, .22, True), ('learner', -1.9, .55, False)):
            self.who[who].show(a['me' if who == 'me' else 'all'].at(t), x, .02, y, left)
        p = SM(t / 3.0)
        self.follow(.2, 0)
        self.look((.02 + .10 * p, -6.6 + 1.5 * p, 1.35), (.04 + .10 * p, .6, 1.62 - .42 * p), 42 + 8 * p, 5.0, focus=6.8 - 1.5 * p, t=t)


def broccoli(seed=3, k=1.):
    """It has been stuck there since Tuesday. They made a park of it."""
    w, h = int(150 * k), int(205 * k)
    s = Skin(w, h, seed)
    x, y = (s.x - w / 2 + .5) / k, s.y / k
    s.a[:] = False
    trunk = (abs(x + 4 * np.sin(y / 30)) < 11 + np.clip(y - 170, 0, 40) * .5) & (y > 80)
    for a, l in ((-34, 62), (30, 70), (-12, 54)):
        d = abs(x - (125 - y) * math.tan(math.radians(a)))
        trunk |= (d < 6) & (y > 125 - l) & (y <= 128)
    s.a |= trunk
    s.tone(np.clip(.8 - (x + 12) / 30 + (s.blotch(5, 3) - .5) * .3, 0, 1), pal('2c4a1c', '54803a', '8ab45e', 'c4dc92'), .4, trunk)
    r = np.random.default_rng(seed)
    heads = sorted([(r.normal() * 30, 62 + r.normal() * 16, r.uniform(15, 25)) for _ in range(13)] + [(-46, 72, 20), (46, 66, 21), (0, 40, 24)], key=lambda q: q[1])
    for X, Y, R in heads:
        d = np.hypot(x - X, y - Y) + (s.blotch(3, 5) - .5) * 9
        q = d < R
        s.a |= q
        s.tone(np.clip(.92 - ((x - X) * .5 + (y - Y) * .8 + R) / (2.3 * R) + (s.blotch(3, 8) - .5) * .8, 0, 1), pal('0e2a14', '1e4a20', '3a742e', '66a044', 'a4cc6a'), .6, q)
    return s


def tube_():
    """Toothpaste. For the road markings."""
    s = Skin(70, 40, 3)
    x, y = s.x, s.y
    s.a = (x < 56) & (abs(y - 24) < 7 + (56 - x) * .15) | (x >= 56) & (x < 66) & (abs(y - 24) < 5)
    s.tone(np.clip(.9 - (y - 8) / 34, 0, 1), pal('8a9a98', 'c4d4d0', 'f0faf6', 'ffffff'), .3)
    s.c[s.a & (x > 14) & (x < 50) & (abs(y - 24 - 3 * np.sin(x * .12)) < 3)] = pal('2a8a9a')[0]
    s.c[s.a & (x >= 56)] = pal('c83432')[0]
    return s


# ---------- the dentist's room ----------
def tiles(w, h, seed=3):
    """White tiles below, mint above, and somebody has stopped cleaning at the height they can reach."""
    s = Skin(w, h, seed)
    x, y, line = s.x, s.y, int(h * .56)
    s.tone(np.clip(.58 + (s.blotch(40, 4) - .5) * .30 + (s.blotch(6, 5) - .5) * .12 - .10 * (y / h), 0, 1), pal('33564f', '4f7a70', '76a294', 'a2c8b6'), .5)
    row = (y - line) // 21
    gap = ((y - line) % 21 < 1) | ((x + 10 * (row % 2)) % 21 < 1)
    one = (s.blotch(21, 3) - .5) * .20
    s.tone(np.clip(.80 + one - .5 * gap + .16 * ((y - line) % 21 == 1) - .22 * (y - line) / h + (s.blotch(5, 6) - .5) * .10, 0, 1), pal('5c6e6c', '92a8a2', 'c4d4cc', 'ecf4ea'), .4, y > line)
    s.tone(np.clip(.8 - (y - line + 8) / 14, 0, 1), TEAL, .3, (y > line - 8) & (y <= line))
    s.rough[y > line] = .25
    return s


def blinds(w=110, h=120):
    """The street outside, in stripes."""
    s = Skin(w, h, 4)
    x, y = s.x, s.y
    fr = (x < 6) | (x > w - 7) | (y < 7) | (y > h - 7)
    slat = (y % 9 < 6)
    s.tone(np.clip(.95 - (y % 9) / 8 + (s.blotch(20, 3) - .5) * .2, 0, 1), pal('6a7a70', 'a8b8a8', 'dce8d4', 'ffffee'), .3, slat)
    s.tone(np.clip(.4 + (s.blotch(16, 3) - .5) * .8, 0, 1), pal('e8a65e', 'ffd08a', 'fff0c4'), .3, ~slat)
    s.glow[~slat] = 1.0
    s.glow[slat] = .10
    s.tone(np.clip(.7 - y / h * .3, 0, 1), WOOD[1:], .3, fr)
    s.glow[fr] = 0
    s.c[abs(x - w * .8) < .8] = pal('f8f4e4')[0]
    return s


def xray(w=112, h=66):
    """Look at the third one from the left."""
    s = Skin(w, h, 5)
    x, y = s.x, s.y
    fr = (x < 4) | (x > w - 5) | (y < 4) | (y > h - 5)
    s.tone(np.clip(.30 + (s.blotch(12, 3) - .5) * .4, 0, 1), pal('08141c', '10283a', '1c4458'), .4)
    for up in (0, 1):
        for i in range(8):
            X, Y = 14 + i * 12, (22 if up else 45) + (-1 if up else 1) * 3 * math.cos((i - 3.5) * .5)
            d = np.hypot((x - X) / 4.6, (y - Y) / 9.5)
            root = (abs(abs(x - X) - 2.2) < 1.2) & ((y < Y) if up else (y > Y)) & (abs(y - Y) < 15)
            s.tone(np.clip(1.2 - d + (s.blotch(3, 7) - .5) * .3, 0, 1), pal('5c98a8', '9cd0d8', 'e8fcff'), .3, (d < 1) | root)
            if (i * 3 + up * 5) % 4 != 1:                      # windows. In a tooth
                q = (abs(x - X) < 1.6) & (abs(y - Y) < 2.1)
                s.c[q] = pal('ffb84a')[0]
    s.glow[:] = .75
    s.c[fr], s.glow[fr] = METAL[2], 0
    return s


def lamp_head(k=1):
    """The big round lamp over the chair: five bulbs and two handles."""
    s = Skin(112, 96, 3)
    x, y = s.x - 55.5, s.y - 48
    R = np.hypot(x, y * 1.06)
    grip = (abs(abs(x) - 50) < 4) & (abs(y) < 13) | (abs(y) < 3) & (abs(x) > 40) & (abs(x) < 52)
    s.a = (R < 44) | grip
    s.tone(np.clip(.9 - (x + y + 60) / 170 - .3 * (R > 41), 0, 1), pal('4a5c5c', '8aa09c', 'c8d8d0', 'f4faf2'), .3)
    s.c[grip & (R > 44)] = TEAL[1]
    inner = R < 37
    s.tone(np.clip(.55 + .3 * np.cos(R * .8), 0, 1), METAL[1:], .3, inner)
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        q = np.hypot(x - 22 * math.cos(a), y - 21 * math.sin(a)) < 9.4
        s.c[q], s.glow[q] = pal('fffbe8')[0], 4.5
    q = R < 6
    s.c[q], s.glow[q] = pal('fff0c8')[0], 2.5
    return s


def tank(w=96, h=70):
    """One fish. It has seen many people in this chair."""
    s = Skin(w, h, 5)
    x, y = s.x, s.y
    fr = (y < 5) | (y > h - 7) | (x < 2) | (x > w - 3)
    s.tone(np.clip(.75 - y / h * .5 + .18 * np.sin(x / 5 + 2 * np.sin(y / 9)) * (y < 34), 0, 1), pal('0e3a5a', '1a6284', '3494b0', '7ad0d8'), .4)
    s.tone(np.clip(.4 + s.blotch(3, 3) * .8, 0, 1), pal('7a5a34', 'b8905a', 'e8cc94'), .3, y > h - 15 - 2 * np.sin(x / 7))
    for X in (14, 22, 78):
        s.c[(abs(x - X - 3 * np.sin(y / 6 + X)) < 1.6) & (y > 24 + X % 9) & (y < h - 10)] = pal('3a8a4a')[0]
    f = np.hypot((x - 52) / 9, (y - 34) / 5.4) < 1
    tail_ = (x > 59) & (x < 68) & (abs(y - 34) < (x - 57) * .7)
    s.tone(np.clip(.9 - (y - 28) / 14, 0, 1), pal('a8401a', 'e87a2a', 'ffc25a'), .3, f | tail_)
    s.c[np.hypot(x - 47, y - 32.5) < 1.8] = pal('ffffff')[0]
    s.c[np.hypot(x - 46.6, y - 32.5) < .8] = INK
    house = (abs(x - 78) < 8) & (y > 46) & (y < 62) | (y > 46 - (8 - abs(x - 78))) & (y <= 46) & (abs(x - 78) < 8)
    s.tone(np.clip(.8 - (y - 40) / 30, 0, 1), pal('6a4a5a', 'a87a8a', 'd8b0b8'), .3, house)
    s.c[(abs(x - 78) < 2.4) & (y > 53) & (y < 62)] = INK
    s.glow[:] = .55
    s.c[fr], s.glow[fr] = METAL[1], 0
    return s


def tray_things(w=120, h=20):
    s = Skin(w, h, 3)
    x, y = s.x, s.y
    s.a = y > 14
    s.tone(np.clip(.9 - (y - 14) / 8, 0, 1), METAL, .3)
    for X, top, c in ((10, 3, METAL[3]), (18, 1, METAL[3]), (26, 5, METAL[2]), (88, 6, METAL[3])):
        q = (abs(x - X) < 1.3) & (y > top) & (y <= 14)
        s.a |= q
        s.c[q] = c
    cup = (abs(x - 48) < 8 - (y - 3) * .12) & (y > 2) & (y <= 14)
    s.a |= cup
    s.tone(np.clip(.9 - (x - 40) / 18, 0, 1), pal('2a6a7a', '4aa0a8', 'a0dcd8'), .3, cup)
    duck = (np.hypot((x - 68) / 7, (y - 11) / 4) < 1) | (np.hypot(x - 63, y - 6) < 3.8)
    s.a |= duck
    s.tone(np.clip(.9 - (y - 3) / 14, 0, 1), GOLD[1:], .3, duck)
    roll = np.hypot((x - 105) / 7, (y - 9) / 5.5) < 1
    s.a |= roll
    s.tone(np.clip(.9 - (y - 4) / 14, 0, 1), pal('a8b0b0', 'dfe6e2', 'ffffff'), .3, roll)
    return s


def chair(w=176, h=150):
    """The chair, from the side. It goes up, it goes down, and nobody asks you."""
    s = Skin(w, h, 6)
    x, y = s.x, s.y
    A_, B_ = np.array([(20, 26), (70, 84), (128, 92), (168, 122)]), 11
    d = np.full((h, w), 99.)
    for p, q in zip(A_, A_[1:]):
        u = np.clip(((x - p[0]) * (q[0] - p[0]) + (y - p[1]) * (q[1] - p[1])) / ((q - p) ** 2).sum(), 0, 1)
        d = np.minimum(d, np.hypot(x - p[0] - u * (q[0] - p[0]), y - p[1] - u * (q[1] - p[1])))
    pad = d < B_
    foot = (abs(x - 92) < 12) & (y > 92) & (y < h - 9) | (abs(x - 92) < 44 - (h - y) * .8) & (y >= h - 9)
    head = np.hypot((x - 13) / 11, (y - 18) / 9) < 1
    s.a = pad | foot | head
    s.tone(np.clip(.85 - (x - 80) / 50 - .3 * (y % 14 < 1), 0, 1), METAL, .3, foot)
    s.tone(np.clip(.80 - d / 22 - .10 * (y / h) - .25 * ((x + y) % 24 < 1.2) + (s.blotch(6, 4) - .5) * .2, 0, 1), pal('0f3a40', '1c6468', '379694', '74c8bc'), .4, pad | head)
    s.c[(abs(d - B_ + 1.5) < 1) & pad] *= 1.18
    return s


class Room(Eyes):
    """Through your own eyes, flat on your back. The person above you wears a mask, so watch the eyes."""
    air, mood, colors = (.16, .20, .19), (1.35, 1.2, .5), ('14262c', '6a8078', 'fff0cc', .14)

    def more(self):
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', *CASTING[k], P) for k in ('you', 'doc')}

    def build(self):
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., pixel=P: slab(n, s, (x, y, z), thick, turn, pixel=pixel)
        # --- behind the dentist: the wall. z 0 is your nose, more or less
        self.wall = [put('wall', tiles(N(6.4), N(4.2)), 0, 2.4, -1.3)]
        W = self.wall
        W += [put('blinds', blinds(), -1.12, 2.30, .10, .06), put('xray', xray(), .98, 2.28, .72, .08)]
        W.append(put('poster', plate_(['BRUSH TWICE.', 'THEY', 'COMPLAIN.'], 'c8402e', 'fff0d0', w=104, size=15), .96, 2.32, 1.60, .02))
        W.append(put('hook', plate_(['PULLED TODAY:', '0'], 'e8dcc0', '2a4a4a', w=92, size=13), -.05, 2.32, 1.86, .02))
        W.append(put('tank', tank(), 1.34, 1.9, -.18, .30))
        W.append(put('shelf', planks(N(1.3), 12, WOOD, 40, 5), 1.34, 1.92, -.32, .34))
        self.tray = put('tray', tray_things(), -.62, .86, -.22, .22, pixel=.0085)
        self.trayarm = put('trayarm', planks(9, 70, METAL, 9, 5), -.62, .90, -1.0, .05)
        # --- your bib and your feet, at the bottom of the picture
        # --- the lamp on its arm
        self.top = bpy.data.objects.new('top', None)
        bpy.context.scene.collection.objects.link(self.top)
        self.top.location = (.42, .98, 2.05)
        for n, s, x, y, z, th, px in (('arm', planks(9, N(1.0), pal('5c706c', '98aca4', 'd4e2da'), 60, 5), 0, .06, -1.0, .06, P), ('head', lamp_head(), 0, 0, -1.42, .14, .0065)):
            put(n, s, x, y, z, th, pixel=px).parent = self.top
        v, u = np.mgrid[0:120, 0:120] / 120.
        g = np.clip(1 - np.hypot(u - .5, v - .5) * 2, 0, 1) ** 2.0
        self.halo = shine('halo', g[..., None] * np.array((1, .94, .78)), (0, -.10, -1.11), (1.7, 1.7), .75, steps=0)
        self.halo.parent = self.top
        self.big = Masked(name='doc3d', **PEOPLE['doc'], lower=False, things={n: slab(f'doc3d_{n}', f(4), (0, 0, 0), .012, pixel=.0105 / 4) for n, f in (('mirror', small_mirror), ('drill', drill), ('bent', bent), ('glass', glass))})
        self.me = self.hand()
        for o in (*self.big.objects(), *self.me.objects()):
            self.only.objects.link(o)
        self.lamp('ceil', (-1.0, -.4, 2.6), (0, 1.6, .4), 1.2, 60, (.94, 1, .92))
        self.lamp('back', (-1.1, 2.0, 1.2), (.1, .5, .3), .5, 26, (1, .80, .52))
        self.lamp('lampe', (.3, .55, .95), None, .12, 0, (1, .94, .80))
        self.lamp('tank', (1.34, 1.5, .1), None, .1, 5, (.4, .8, 1))
        self.lamp('fill', (-.5, -.5, .4), (.0, .6, .35), .6, 7, (.86, .96, 1), True)
        self.rims(warm=(1, .84, .60), cold=(.62, .90, 1), face=5, tone=(1, .96, .88))

    def doctor(self, t, face, x=.04, y=.78, z=-1.02, lean=24, nod=14, tilt=0, yaw=0, look=0, R=None, L=None, held=None, curl=.6):
        """The dentist bends over you."""
        self.big.look_like(**{**face, 'mask': 1.})
        breath = .004 * math.sin(pace.now(t) * 1.7)
        p = stand(1, yaw=yaw, lean=lean, nod=nod + breath * 90, tilt=tilt, look=look, R=R or arm(20, 8, 70, 14, 0), L=L or arm(10, 12, 50, 14), rc=curl, lc='rest')
        if held:
            p['held'] = held
        q = dict(p)
        q['at'] = (x, y, z + breath)
        self.big.pose(**q)
        for k, o in self.big.parts.items():
            o.o.hide_render = False

    def base(self, t, on=1., swing=0.):
        T_ = pace.now(t)
        for o in self.me.objects():
            o.hide_render = True
        self.top.rotation_euler = (0, math.radians(swing + .5 * math.sin(T_ * 1.3)), 0)
        power(self.halo, .75 * on)
        self.lamps['lampe'][0].data.energy = 15 * on
        return T_

    # ---- 1 ----
    def open_(self, t):
        """A lamp, a mask, two words."""
        on = 0 if t < .16 else .5 if t < .22 else .1 if t < .27 else 1
        self.base(t, on, swing=lerp(t, (0, .9, 1.4), (-24, 3, 0)))
        h = step(t)
        come, bring = grow(h, .75, 1.45), grow(h, 2.75, 3.45)
        face = {**F('strict' if h < 2.6 else 'calm'), 'mask': 1.}
        self.doctor(t, face, x=.70 - .64 * come, lean=10 + 16 * come + 3 * bring, nod=6 + 10 * come + 3 * math.sin(h * 9) * (1.6 < h < 2.5), tilt=-9 + 9 * come + 5 * grow(h, 1.6, 1.8) * (1 - bring), yaw=26 - 24 * come,
                    R=arm(18 + 52 * bring, 8, 84 - 40 * bring, 10 + 14 * bring, 0), held={'mirror': ('R', (.01, -.04, .02), 0, 0)}, curl=.7)
        self.follow(.1, .7)
        p = SM(t / 3.4)
        self.look((-.02, -.62 + .10 * p, .20), (.05 - .02 * p, 1.0, .46 + .05 * p), 26 + 3 * p, 5.0, roll=1.4 * math.sin(t * .9), focus=lerp(t, (0, .8, 1.4), (1.9, 1.5, 1.32)), shake=.004, t=t)

    # ---- 2 ----
    def lives(self, t):
        """He looks. He looks again. Then he makes sure that nobody is listening."""
        self.base(t)
        h = step(t)
        near, back = grow(h, .20, .75), grow(h, 1.55, 1.95)
        side = -34 * grow(h, 1.95, 2.10) + 62 * grow(h, 2.32, 2.50) - 28 * grow(h, 2.70, 2.85)       # left, right, you
        low = grow(h, 2.75, 3.05)
        f = 'confused' if h < .70 else 'shock' if h < 1.95 else 'suspicious' if h < 2.8 else 'scared'
        self.doctor(t, {**F(f), 'mask': 1.}, x=.05, lean=27 + 5 * near - 9 * back + 13 * low, nod=16 + 5 * near - 10 * back + 9 * low, tilt=-7 * near + 7 * back, look=side,
                    R=arm(72 - 10 * back - 20 * low, 6 - 2 * near, 40 + 8 * near + 22 * back, 24, 0), L=arm(10 + 40 * low, 10, 50 + 70 * low, 14 + 14 * low), held={'mirror': ('R', (.01, -.04, .02), 0, 0)}, curl=.7)
        self.follow(.1, .7)
        q = SM((t - .3) / .6) * (1 - SM((t - 1.5) / .5))
        self.look((-.02, -.50 + .05 * q, .20), (.02 + .02 * q, 1.0, .48 - .06 * q), 29 + 13 * q + 3 * low, 4.5, roll=1.2 * math.sin(t * .9 + 2), focus=lerp(t, (0, .4, 1.5, 1.95), (1.10, .92, .92, 1.2)), t=t)

    # ---- 4 ----
    def tickle(self, t):
        """It will not tickle."""
        self.base(t)
        h = step(t)
        up, down = grow(h, .10, .55), grow(h, 1.75, 2.35)
        buzz = .006 * math.sin(t * 150) * (t > .35)
        self.doctor(t, {**F('calm' if h < .6 else 'kind'), 'mask': 1.}, x=.05, lean=22 + 8 * down, nod=12 + 6 * down, tilt=8 * up,
                    R=arm(30 + 34 * up + 10 * down, 10, 100 - 44 * up - 10 * down, 18 + 6 * down, 0), held={'drill': ('R', (.01 + buzz, -.04, .02), 0, 0)}, curl=.7)
        self.follow(.1, .7)
        self.look((-.02, -.55, .20), (.03, 1.0, .46 - .05 * down), 28 + 5 * down, 5.0, roll=1.2 * math.sin(t * .9 + 4), focus=lerp(t, (0, 1.6, 2.3), (1.25, 1.2, .95)), shake=.003 + .004 * down, t=t)

    # ---- 8 ----
    def rinse(self, t):
        """One eye twitches. He is a professional."""
        self.base(t)
        h = step(t)
        swap = grow(h, .55, .80)
        tic = .30 < h < .42 or .55 < h < .64
        f = {**F('blank' if h < .8 else 'tired'), 'mask': 1.}
        if tic:
            f['eye'] = 'half'
        two = {'bent': ('R', (.01, -.04, .02), 0, 0)}
        if h > .62:
            two['glass'] = ('L', (0, -.05, .02), 0, 0)
        self.doctor(t, f, x=.05, lean=20 + 6 * swap, nod=10 + 4 * swap, tilt=-5 * swap, R=arm(62 - 34 * swap, 10, 56 + 34 * swap, 22, 0), L=arm(14 + 56 * swap, 6, 74 - 30 * swap, 22), held=two, curl=.7)
        self.follow(.1, .7)
        p = SM(t / 2.8)
        self.look((-.02, -.55 + .06 * p, .20), (.03, 1.0, .45), 29 + 3 * p, 5.0, roll=1.2 * math.sin(t * .9 + 6), focus=lerp(t, (0, .6, .9), (1.02, 1.05, 1.02)), t=t)


class Practice(Stage):
    """The same room from the side. Everything is fine."""
    air, mood, colors = (.17, .20, .19), (1.35, 1.2, .5), ('14262c', '6a8078', 'fff0cc', .14)
    wide = 3.6

    def more(self):
        super().more()
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', *CASTING[k], P) for k in ('you', 'doc')}
        self.pots = cutouts.cut('potted_plant_02', size=.75, pixel=P)

    def build(self):
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., pixel=P: slab(n, s, (x, y, z), thick, turn, pixel=pixel)
        put('wall', tiles(N(7.4), N(3.6)), 0, 1.5, 0)
        g = wet(slab('floor', stones(N(8), N(5.4), pal('3a5652', '6a8c84', 'a0beb0', 'd2e6d8'), 42, 42), (0, -4.0, -.02), .02, pixel=P, tile=.004))
        g.rotation_euler = (math.radians(-90), 0, 0)
        put('blinds', blinds(), -1.35, 1.42, 1.25, .06), put('xray', xray(), .55, 1.40, 1.92, .08)
        put('poster', plate_(['BRUSH TWICE.', 'THEY', 'COMPLAIN.'], 'c8402e', 'fff0d0', w=104, size=15), 1.72, 1.44, 1.70, .02)
        put('pulled', plate_(['PULLED TODAY:', '0'], 'e8dcc0', '2a4a4a', w=92, size=13), -.42, 1.44, 2.35, .02)
        put('tank', tank(), 1.66, 1.12, .78, .34), put('cab', planks(N(1.3), N(.76), pal('4a6a62', '7a9e92', 'b0ccba', 'dcf0e0'), 31, 5), 1.66, 1.12, 0, .42)
        put('chair', chair(), -.12, .18, 0, .46, pixel=.0105)
        put('trayleg', planks(7, N(.98), METAL, 9, 5), -1.22, .30, 0, .05), put('tray', tray_things(), -1.22, .28, .92, .30, pixel=.0085)
        put('pot', self.pots, 2.28, .72, 0, .2)
        put('bin', plate_(['TEETH', 'ONLY'], '5a6a70', 'f0f4f0', w=40, size=11), -1.95, .72, 0, .3)
        put('hanger', planks(6, N(1.75), WOOD, 9, 5), -2.2, 1.05, 0, .05)
        self.hung = put('coat', cutouts.sprites, 0, 0) if False else None
        self.top = bpy.data.objects.new('top2', None)
        bpy.context.scene.collection.objects.link(self.top)
        self.top.location = (-.62, .40, 3.0)
        put('arm', planks(7, N(.62), pal('5c706c', '98aca4', 'd4e2da'), 60, 5), 0, .06, -.62, .06).parent = self.top
        put('head', lamp_head(), 0, 0, -.98, .20, pixel=.0060).parent = self.top
        v, u = np.mgrid[0:120, 0:120] / 120.
        g = np.clip(1 - np.hypot(u - .5, v - .5) * 2, 0, 1) ** 2.2
        self.halo = shine('halo', g[..., None] * np.array((1, .94, .78)), (0, -.12, -.72), (1.7, 1.7), .55, steps=0)
        self.halo.parent = self.top
        b = np.clip(1 - abs(u - .5) * 2 / (.22 + v * .78), 0, 1) ** .8 * (1 - v) ** 1.1
        self.cone = shine('cone', b[..., None] * np.array((1, .94, .78)), (-.62, .10, 1.55), (1.7, 1.5), .26, steps=0)
        self.tiny = shine('tiny', g[..., None] * np.array((1, .72, .34)), (0, 0, 0), (.30, .30), 0, steps=0)
        self.bits = Bits('confetti', 26, (1, .8, .4), 1.2)
        self.who = {k: Actor(self, k, q, pixel=P) for k, q in self.cast.items()}
        self.lamp('ceil', (-1.4, -2.6, 3.0), (0, .6, .9), 1.4, 150, (.94, 1, .92))
        self.lamp('lampe', (-.62, .05, 2.02), None, .10, 26, (1, .94, .80))
        self.lamp('window', (-1.35, 1.0, 1.9), (-.4, -.6, .6), .6, 30, (1, .80, .52))
        self.lamp('tank', (1.66, .8, 1.1), None, .1, 8, (.4, .8, 1))
        self.rims(warm=(1, .84, .60), cold=(.62, .90, 1), face=34, tone=(1, .96, .88))

    # ---- 10 ----
    def nothanks(self, t):
        """You would rather not rinse. From somewhere comes a very small cheer."""
        T_ = pace.now(t)
        a, h = DO['nothanks'], step(t)
        self.top.rotation_euler = (0, math.radians(.8 * math.sin(T_ * 1.3)), 0)
        self.who['you'].show(a['you'].at(t, said('nothanks')), -.48, .30, -.20)
        lean = grow(h, 2.75, 3.10)
        self.who['doc'].show(a['doc'].at(t), .72 - .26 * lean, .02, -.42)
        k = (2.30 < t) * math.exp(-max(t - 2.30, 0) * .9)
        self.tiny.location = (-.50, -.62, 1.42)
        power(self.tiny, .9 * k * (.8 + .2 * math.sin(t * 40)))
        s = np.clip(t - 2.30, 0, None)
        r = np.random.default_rng(8).random((26, 4))
        live = (t > 2.30) * (s < .5 + r[:, 3])
        self.bits.put(np.stack([-.50 + (r[:, 0] - .5) * .5 * s ** .6, np.full(26, -.66), 1.42 + (.30 + .35 * r[:, 1]) * s - .30 * s * s], 1), (.0045 + .003 * r[:, 2]) * live, (.0045 + .003 * r[:, 2]) * live)
        p, q = SM(t / 2.0), SM((t - 2.1) / 1.4)
        self.follow(-.1, -.4)
        self.look((.14 - .22 * q, -5.6 + .5 * p + 1.5 * q, 1.42), (.14 - .26 * q, .2, 1.34 + .06 * q), 54 + 6 * p + 10 * q, 5.0, focus=5.2 - .5 * p - 1.5 * q, t=t)
