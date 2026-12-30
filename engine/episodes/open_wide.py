"""Open wide: the dentist finds somebody living in your mouth. You both look. Then the sky over your own street opens."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np
from mathutils import Matrix, Vector as V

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
from stage import N, P, SM, Actor, Bits, Stage, cloud, lamp, planks, power, shine, stones, wet
import street
from street import Street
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
    return A([[(r * math.cos(q), -.160 - .010 * (r < .02) - .008 * (r > .05), .250 + r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 13)] for r in (.001, .030, .052, .058)])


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
def small_mirror(k=1, teeth=True):
    """The little mirror. Look closely: there is a light on in there. teeth=False: it is not in your mouth yet, so it shows the ceiling."""
    s = Skin(40 * k, 76 * k, 3)
    x, y = s.x / k, s.y / k
    stick = (abs(x - 14 - (y - 26) * .34) < 1.5) & (y > 25)
    R = np.hypot(x - 14, y - 14)
    s.a = stick | (R < 13.4)
    s.tone(np.clip(.78 - (x - 8) / 60 - .4 * (y % 5 < 1) * (y > 44), 0, 1), METAL[:4], .3)
    glass_ = R < 11.4
    s.tone(np.clip(.25 + (s.blotch(3 * k, 3) - .5) * .3 + .3 * (y > 19), 0, 1), pal('24080e', '5a1a26', '943a44'), .3, glass_)
    if not teeth:
        s.tone(np.clip(.92 - (x + y) / 52 + (s.blotch(3 * k, 3) - .5) * .16, 0, 1), pal('2c4a48', '4c7670', '86aea4', 'c4dcd2'), .3, glass_)
        s.c[glass_ & (abs(x + y - 21) < 2.0)] = pal('e8f4ee')[0]
    for cx, w in ((4.6, 3.4), (12.4, 4.0), (21.2, 3.8)) if teeth else ():       # three of your teeth, and the windows are lit
        u = (x - cx) / w
        tooth_ = glass_ & (abs(u) < .90) & (y > 8.0 + 1.0 * np.cos(u * 6)) & (y < 21)
        s.tone(np.clip(.95 - .35 * abs(u) ** 2 - .35 * (y - 8) / 12 + (s.blotch(2 * k, 6) - .5) * .25, 0, 1), pal('3a2c2a', '6a564a', '94806a', 'b8a488'), .3, tooth_)
        for q in (-.42, .42):
            frame_, pane_ = (tooth_ & (abs(u - q) < a) & (abs(y - 13.6) < b) for a, b in ((.36, 2.5), (.26, 2.0)))
            s.c[frame_] = pal('5a2c1a')[0]
            s.c[pane_], s.glow[pane_] = pal('ffb23e')[0], 1.1
        door_ = tooth_ & (abs(u) < .22) & (y > 17.4)
        s.c[door_] = pal('8a2a20')[0]
    s.c[glass_ & (abs(x + y - 14) < .9)] = pal('c8d4e0')[0]
    return s


def drill(k=1, spin=0):
    """Held like a pen, the sharp end up beside the ear, and the hose goes back to the machine."""
    s = Skin(46 * k, 96 * k, 3)
    x, y = s.x / k, s.y / k
    u = (x - 8) * .42 + (y - 14) * .907                        # along the tool
    v = -(x - 8) * .907 + (y - 14) * .42
    body = (u > 6) & (u < 46) & (abs(v) < 3.5 - .9 * (u < 14) + .5 * np.sin(u * .22))
    neck = (u > 0) & (u <= 7) & (abs(v) < 2.5)
    bit_ = (u > -13) & (u <= 0) & (abs(v) < .95 + .5 * (u < -9))
    X, Y = 8 + 46 * .42, 14 + 46 * .907                         # the hose starts here
    d = np.clip((y - Y) / (96 - Y), 0, 1)
    hose = (y > Y - 1) & (abs(x - X - 2 - 12 * np.sin(d * 1.7)) < 1.8)
    s.a = body | neck | bit_ | hose
    s.tone(np.clip(.80 - (v + 4) / 9 - .35 * ((u % 5 < 1) & (u > 30)), 0, 1), METAL[:4], .3)
    s.tone(np.clip(.8 - (v + 4) / 9, 0, 1), TEAL, .3, body & (u > 14) & (u < 25))
    s.tone(np.clip(.6 - .5 * (y % 3 < 1), 0, 1), pal('14181e', '2c343c', '56626c'), .3, hose & ~body)
    s.c[bit_ & (((u * 1.1 + v * 1.4 + spin * 1.1) % 3.3) < 1.3)] = pal('3a3e48')[0]
    return s


def bent(k=1):
    """What is left of it."""
    s = drill(k)
    x, y = s.x / k, s.y / k
    u = (x - 8) * .42 + (y - 14) * .907
    s.a &= u > -2
    s.a |= (abs(np.hypot(x - 2.6, y - 9.5) - 3.6) < .9) & (y < 12.5)
    s.a |= (abs(x + .6 - (y - 4) * .1) < .9) & (y > 2) & (y < 9)
    rag = (np.hypot((x - 5) / 5.2, (y - 12) / 2.6) < 1) | (abs(x - 1 - (y - 13) * .2) < 1.4) & (y > 12) & (y < 20)
    s.a |= rag                                                 # and a piece of something red. How did that get there?
    s.tone(np.clip(.8 - (y - 9) / 16, 0, 1), pal('5a1016', 'a8242a', 'e05a48'), .3, rag)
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


def brolly(open_=False, hers=False):
    """Yours is red, and stronger than it looks. The old lady's is blue with dots. The hook is at the foot of the picture, where the hand is."""
    RED = pal('0c2438', '1c4c6e', '3a86a8', '84c8d8') if hers else pal('4a0c12', '8a1a20', 'c83432', 'f06a54')
    if open_:
        s = Skin(74, 76, 3)
        x, y = s.x - 36.5, s.y
        R = np.hypot(x / 36, (y - 30) / 28)
        s.a = (R < 1) & (y < 30 - 3.5 * abs(np.sin(x * .13))) | (abs(x) < 1.6) & (y >= 26)
        s.tone(np.clip(.9 - R * .5 - .22 * (np.sin(x * .26) > .6), 0, 1), RED, .4)
        if hers:
            s.c[s.a & (y < 26) & (np.hypot((x + 6 * (np.floor(y / 9) % 2) + 60) % 12 - 6, y % 9 - 4.5) < 2.3)] = pal('f0ead8')[0]
        s.c[(y >= 28) & (abs(x) < 8)] = pal('5a3a22')[0]
        return s
    s = Skin(17, 80, 3)
    x, y = abs(s.x - 8), s.y
    s.a = (x < np.clip(y * .30, .8, 5.6)) & (y > 5) & (y < 56) | (x < 1.1) & (y <= 5) | (x < 1.7) & (y >= 56) & (y < 73) | (abs(np.hypot(s.x - 11, y - 73) - 3.4) < 1.5) & (y > 72)
    s.tone(np.clip(.95 - s.x / 17 - .25 * (y % 11 < 1), 0, 1), RED, .3)
    s.c[y >= 56] = pal('9a6a3a')[0]
    s.c[(y >= 56) & (y < 59)] = GOLD[3]
    s.c[y <= 5] = METAL[3]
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


THINGS = {'kid': (('ring', ring),)}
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
    return cutouts.known(make, {**PEOPLE[k], 'is': Masked if k == 'doc' else Robber}, THINGS.get(k, ()))


# ---------- how they stand, look up, run and swing ----------
each = lambda name, p, face, much=1.: folk.talk(name, p, face, TALK, much)
cycle = lambda name, n, make, face: {f'{name}{i}': (make(i / n), face) for i in range(n)}
LYING = S(at=(-.28, 0, 0), yaw=78, lean=-39, l=(.10, -.565, .155), r=(-.09, -.540, .145), hips=.47, lt=18, rt=15)
hold_ = lambda n, yaw, side='R', off=(0, -.05, .02): {n: (side, off, -yaw, 0)}
UP2 = S(L=arm(168, 10, 14, 4), R=arm(172, 8, 12, 4), lc='fist', rc='fist')

YOU = {
    'gape': (sit(**{**LYING, 'nod': 2}, L=arm(20, 8, 54, 8, 50), R=arm(16, 10, 58, 8, 50), lc=.8, rc=.8), F('scared', 'ah')),
    'eye': (sit(**{**LYING, 'nod': 6, 'look': -32}, L=arm(20, 8, 54, 8, 50), R=arm(16, 10, 58, 8, 50), lc=.6, rc=.6), F('suspicious', 'press')),
    **each('thanks', sit(**{**LYING, 'lean': -30, 'nod': 4, 'look': -31}, L=arm(74, 6, 24, 4, 60, -50), R=arm(16, 10, 58, 8, 50), lc=.05, rc=.5), F('kind'), .5),
    'pat': (sit(**{**LYING, 'lean': -34, 'nod': 2, 'look': -29, 'tilt': 5}, L=arm(20, 8, 54, 8, 50), R=arm(41, 19, 118, 13, 10), lc=.4, rc=.15), F('kind', 'smile'))}
SEAT_ = -.46, .30, .40                                          # where the chair is, and where you are in it: to the right, up

DOC_X = .30                                                     # the picture of the dentist is shifted, or the hand with the glass is cut off
DOC = {
    'offer': (stand(-1, at=(DOC_X, 0, 0), yaw=-66, lean=10, nod=10, L=arm(4, 10, 30, 14), R=arm(72, 6, 26, 6, 0), rc=.6), M('tired')),
    'back': (stand(1, at=(DOC_X, 0, 0), yaw=-58, lean=-6, nod=2, L=arm(4, 10, 30, 14), R=arm(34, 10, 74, 10, 0), rc=.6), M('confused')),
    'shrug': (stand(1, at=(DOC_X, 0, 0), yaw=-30, tilt=9, shrug=.05, nod=0, L=arm(20, 34, 84, -46, -40), R=arm(30, 16, 80, 6, 0), lc=.1, rc=.6), M('tired')),
    'hear': (stand(-1, at=(DOC_X, 0, 0), yaw=-72, lean=22, nod=14, tilt=-8, L=arm(40, 20, 128, 30, 10), R=arm(31, 16, 67, 7, 4), lc=.1, rc=.6), M('shock'))}

BEAR = arm(26, 8, 92, 8, 14, 0)                                    # the umbrella carried up in front, like a lance
HIGH, UP = arm(170, 9, 10, 4), arm(164, 8, 16, 4)
FISTS = S(lc='fist', rc='fist')
ME = {
    'out': (stand(1, yaw=-18, nod=6, tilt=4, L=arm(16, 8, 60, 20, 20), R=arm(52, 14, 128, 26, 20), lc='rest', rc='fist'), F('tired', 'oo')),
    **cycle('stroll', 8, lambda ph: pose(folk.walk(ph, .16, 3), yaw=-22, nod=2), F('tired', 'press')),
    'look': (stand(-1, yaw=-20, nod=-26, lean=-6, look=0, L=arm(6, 12, 28, 10), R=arm(4, 12, 24, 10)), F('shock', 'press')),
    'fear': (stand(-1, yaw=-14, nod=-30, lean=-12, look=0, shrug=.03, L=arm(30, 22, 80, 10, 10), R=arm(34, 24, 84, 10, 10), lc='spread', rc='spread'), F('terror', 'gasp')),
    **each('wait', stand(1, yaw=16, lean=6, nod=-22, L=arm(150, 22, 26, 4), R=arm(146, 24, 30, 4), lc='spread', rc='spread'), F('scared')),
    'take': (stand(-1, yaw=-58, lean=17, nod=8, hips=.665, L=arm(-10, 20, 40, 14), R=arm(80, 6, 12, 6, 0, 0), rc='fist'), F('effort', 'press')),
    **cycle('runb', 8, lambda ph: pose(folk.run(ph, .30, 12), yaw=-82, nod=-6, R=BEAR, rc='fist'), F('effort')),
    **cycle('tug', 8, lambda ph: pose(folk.run(ph, .24, 10), yaw=-82, nod=-4, look=0, L=arm(158, 10, 20, 4), R=BEAR, **FISTS), F('effort')),
    'coil': (S(yaw=74, lean=4, nod=-14, hips=.60, arms={'L': arm(162, 10, 22, 4), 'R': BEAR}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.10, .16, .03), 'R': (-.09, -.20, 0)}, toes={'L': -24, 'R': 0}, hair=(.02, 0), cloth=(.03, 0)), F('rage', 'grit')),
    'fly0': (S(yaw=78, lean=6, nod=-18, hips=.70, arms={'L': HIGH, 'R': arm(60, 10, 70, 8)}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.09, .30, .16), 'R': (-.08, .40, .30)}, toes={'L': -34, 'R': -40}, hair=(.05, 0), cloth=(.08, .02)), F('rage', 'scream')),
    'fly1': (S(yaw=78, lean=-20, nod=2, hips=.68, arms={'L': HIGH, 'R': arm(96, 10, 50, 8)}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.09, -.42, .30), 'R': (-.08, -.34, .14)}, toes={'L': 26, 'R': 14}, hair=(.06, 0), cloth=(.09, .02)), F('rage', 'scream')),
    'thrust': (S(yaw=76, lean=-4, nod=-24, hips=.70, arms={'L': HIGH, 'R': arm(146, 8, 12, 4)}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.09, -.22, .14), 'R': (-.08, .14, .20)}, toes={'L': 10, 'R': -30}, hair=(.02, 0), cloth=(.04, .02)), F('rage', 'scream')),
    **{f'hang{i}': (S(yaw=60, lean=-5 + 6 * i, nod=-14, tilt=5 - 10 * i, hips=.70, arms={'L': HIGH, 'R': UP}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.10, -.20 + .32 * i, .10), 'R': (-.09, .16 - .30 * i, .08)}, toes={'L': -20 * i, 'R': -24 * (1 - i)}, hair=(.03 - .06 * i, 0), cloth=(.05 - .10 * i, .02)), F('effort', 'grit')) for i in (0, 1)},
    'hangup': (S(yaw=34, lean=-2, nod=-24, tilt=-4, hips=.70, arms={'L': HIGH, 'R': UP}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.10, -.02, .05), 'R': (-.09, .05, .07)}, toes={'L': -18, 'R': -22}), F('shock', 'press')),
    'drop': (S(yaw=24, lean=6, nod=6, hips=.69, arms={'L': arm(120, 34, 40, 8), 'R': arm(116, 36, 44, 8)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.13, -.16, .12), 'R': (-.12, .02, .06)}, toes={'L': 6, 'R': -16}, hair=(-.05, 0), cloth=(-.07, .02)), F('panic', 'ah')),
    'land': (S(yaw=24, lean=26, nod=-20, hips=.47, splay=18, arms={'L': arm(34, 30, 60, 10), 'R': arm(10, 34, 50, 10)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.17, -.10, 0), 'R': (-.15, .06, 0)}, hair=(.02, 0)), F('panic', 'press')),
    **cycle('in', 8, lambda ph: pose(folk.run(ph, .26, 14), yaw=150, nod=4), F('panic', 'ah')),
    'peek': (stand(1, yaw=-30, lean=16, nod=-10, hips=.64, L=arm(50, 14, 70, 14, 20), R=arm(16, 10, 50, 10)), F('scared', 'press')),
    'dry': (stand(1, yaw=-8, nod=-4, L=arm(10, 10, 30, 12), R=arm(12, 8, 36, 12)), F('blank', 'press')),
    'under': (stand(-1, yaw=-20, nod=2, lean=3, tilt=-13, L=arm(16, 14, 50, 12), R=arm(8, 6, 40, 14)), F('blank', 'press')),
    'dryb': (stand(-1, yaw=170, nod=-22, lean=-6, shrug=.03, L=arm(14, 16, 46, 12), R=arm(12, 16, 40, 12), lc='fist', rc='fist'), F('shock', 'press')),
    'phew': (stand(-1, yaw=-20, nod=6, tilt=8, L=arm(10, 10, 30, 12), R=arm(60, 20, 128, 20, 10), rc=.2), F('relief', 'smile')),
    'step0': (stand(1, yaw=-30, nod=4, L=arm(6, 10, 26, 12), R=arm(6, 10, 30, 12)), F('calm')),
    'lit': (stand(1, yaw=-40, nod=-12, lean=-3, L=arm(6, 12, 26, 12), R=arm(8, 12, 34, 12)), F('confused')),
    **cycle('back', 8, lambda ph: pose(folk.walk(ph, .15, -4), yaw=-162, nod=-22), F('shock', 'press')),
    'awe': (stand(-1, yaw=-150, nod=-30, lean=-8, L=arm(8, 16, 26, 10), R=arm(8, 16, 26, 10), lc='spread', rc='spread'), F('shock', 'gasp')),
    'awe2': (stand(-1, yaw=-150, nod=-38, lean=-14, shrug=.03, L=arm(30, 26, 60, 10), R=arm(30, 26, 60, 10), lc='spread', rc='spread'), F('terror', 'gasp')),
    'turn': (stand(1, yaw=-16, nod=4, lean=4, shrug=.035, L=arm(20, 12, 70, 10), R=arm(20, 12, 70, 10), lc='fist', rc='fist'), F('terror', 'press'))}


def hand(p, side, me=folk.PLAIN):
    """Where a hand holds things in this pose: how far to the right of the feet, how high. From the pose itself, so nothing can float."""
    q = folk.full(p)
    _, E_, W_, way, palm, _ = folk.arm_of(q, side, me)
    g, a = (W_ + way * .070 + palm * .022) * me['tall'], math.radians(p.get('yaw', 0.))
    x, _, z = p.get('at', (0, 0, 0))
    return x + g[0] * math.cos(a) - g[1] * math.sin(a), z + g[2]


def grip(name, side, roll):
    """Follow the same rotation around the feet that Actor.show applies."""
    x, z = hand(ME[name][0], side)
    a = math.radians(roll)
    return x * math.cos(a) + z * math.sin(a), z * math.cos(a) - x * math.sin(a)


def chair_mouth(p):
    """Match the seated actor's head pivot so the cheer starts at his lips."""
    yaw = folk.turn_m((0, 0, 1), p['yaw'])
    neck = folk.spine(A([0, .012, 1.175]), p, folk.PLAIN, .95)
    pivot = neck + A([0., -.03 * math.sin(math.radians(p['lean'])), .038])
    head = folk.turn_m((0, 0, 1), p.get('look', 0)) @ folk.turn_m((1, 0, 0), p.get('nod', 0)) @ folk.turn_m((0, 1, 0), p.get('tilt', 0))
    x, _, z = yaw @ (pivot + head @ A([0., -.133, .052])) + A(p['at'])
    return x, z

# the rescue: where the floss hangs, how long it is, where the drill comes down
ROPE, LONG, DRILL, TIP = (-1.62, 4.35), 3.0, .72, 2.58
TOUCH, HIGHEST = TIP + .34, 45.                                 # the umbrella goes in here. So far does the floss swing


def _handle():
    """Where the handle is when the umbrella goes in, and how it leans: it points from the hand to the drill."""
    a, b, r = hand(ME['thrust'][0], 'L'), hand(ME['thrust'][0], 'R'), math.radians(HIGHEST)
    x, z = ROPE[0] + LONG * math.sin(r) - a[0] + b[0], ROPE[1] - LONG * math.cos(r) - a[1] + b[1]
    return (x, z), math.degrees(math.atan2(DRILL - x, TOUCH - z))


HANDLE, LEAN = _handle()


def town_(k):
    """The neighbors."""
    ring_ = lambda yaw: hold_('ring', yaw, 'LR', (0, .02, -.04)) if k == 'kid' else None      # the boy never lets go of his swimming ring
    both = lambda yaw, **q: S(L=arm(14, 20, 50, 14), R=arm(14, 20, 50, 14), lc=.5, rc=.5, held=ring_(yaw)) if k == 'kid' else q
    dry = {'kid': {'R': arm(14, 20, 50, 14), 'rc': .5, 'held': ring_(-6)}, 'gran': {'R': arm(34, 6, 108, 20, 10), 'rc': 'fist'}}.get(k, {'R': arm(18, 4, 62, 42, 30), 'rc': .5})      # she has lived here for a long time: she brings her umbrella
    return {
        'stand': (stand(1, yaw=-30, tilt=3, **both(-30, L=arm(10, 8, 40, 14), R=arm(14, 8, 50, 16))), F('calm')),
        'look': (stand(-1, yaw=-16, nod=-26, lean=-5, **both(-16, L=arm(8, 12, 30, 10), R=arm(8, 12, 30, 10))), F('shock', 'oo')),
        **cycle('run', 8, lambda ph: pose(folk.run(ph, .30, 12), yaw=-84, nod=-6, **both(-84)), F('panic', 'ah')),
        'backs': (stand(-1, yaw=172 if k != 'red' else 156, nod=-20, lean=-5, shrug=.03, **both(172, L=arm(12, 16, 40, 12), R=arm(12, 16, 40, 12) if k != 'gran' else dry['R'], lc='fist', rc='fist')), F('shock', 'press')),
        'backs2': (stand(1, yaw=176 if k != 'red' else 160, nod=-26, lean=-9, shrug=.05, **both(176, L=arm(22, 18, 64, 12), R=arm(22, 18, 64, 12) if k != 'gran' else dry['R'], lc='fist', rc='fist')), F('shock', 'press')),
        'stare': (stand(1, yaw=-6, nod=-6, L=arm(20, 4, 58, 40, 30) if k != 'kid' else arm(14, 20, 50, 14), lc=.5, **dry), F('blank', 'press')),
        **{f'cheer{i}': (stand(1 if i else -1, yaw=-10, nod=-8, hips=.67 + .03 * i, L=arm(150 + 14 * i, 22, 30 - 14 * i, 4), R=arm(158 - 14 * i, 22, 16 + 14 * i, 4), lc='fist', rc='fist', **({'held': ring_(-10)} if k == 'kid' else {})), F('happy', 'ah' if i else 'laugh')) for i in (0, 1)}}


CROWD = 'gran', 'boss', 'kid', 'red', 'learner'
GRAN = {**folk.PLAIN, **PEOPLE['gran'].get('body', {})}
CASTING = {'you': (person('you'), YOU), 'doc': (person('doc'), DOC), 'me': (person('me'), ME), **{k: (person(k), town_(k)) for k in CROWD}}
alive(YOU, 'gape', 'pat', 'eye'), alive(ME, 'look', 'fear', 'dry', 'under', 'awe', 'awe2', 'turn', 'peek', 'hangup'), alive(DOC, 'offer', 'shrug')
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


def front_door(color, number, w=72, h=132, seed=3, lit=True):
    s = Skin(w, h, seed)
    x, y, R = abs(s.x - w / 2 + .5), s.y, w / 2
    s.a = (y > R) | (np.hypot(x, y - R) < R)
    s.tone(np.clip(.55 + (s.blotch(5, 3) - .5) * .4, 0, 1), WOOD, .4)
    d = (y > R) & (x < R - 5) | (np.hypot(x, y - R) < R - 5)
    s.tone(np.clip(.78 - .4 * (s.x % 11 < 1) - y / h * .25 + (s.blotch(4, 5) - .5) * .35, 0, 1), np.stack([pal(color)[0] * k for k in (.4, .7, 1., 1.35)]).clip(0, 1), .4, d)
    q = d & (np.hypot(x, y - R) < R * .52)
    s.tone(np.clip(1 - np.hypot(x, y - R) / R, 0, 1), WARM if lit else pal('0c0e16', '161a26', '262c3c'), .3, q)
    s.glow[q] = .6 * lit
    s.c[q & (x < 1)] = WOOD[1]
    s.c[np.hypot(s.x - 14, y - h * .60) < 2.8] = GOLD[3]
    m = letters(s, number, w / 2, h * .48, 19)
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


def gums(w, h, seed=3, up=False, bays=(), gates=()):
    """Pink, soft, and it holds everything. bays: (middle, half as wide) of each tooth, in pixels. gates: the same for each door, there it is open down to the ground."""
    s = Skin(w, h, seed)
    v = s.h - 1 - s.y if up else s.y
    top = np.full(w, 0.)
    X = np.arange(w)
    for m, k in bays:
        top = np.maximum(top, h * .46 * np.sqrt(np.clip(1 - ((X - m) / k) ** 2, 0, 1)))
    for m, k in gates:
        top = np.maximum(top, np.where(abs(X - m) < k, h + 9, np.clip(1 - (abs(X - m) - k) / 7, 0, 1) * h * .8))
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
    """Your mouth from outside, as wide as it goes. This is the way in."""
    s = Skin(420, 620, 3)
    x, y = (s.x - 209.5) / 104, (s.y - 300) / 168
    y = y + .025 * np.exp(-(x / .3) ** 2) * (y < 0)             # the small dip under the nose
    R = np.hypot(x, y)
    s.a = R > 1
    s.tone(np.clip(.62 - (R - 1) * .10 + .10 * y + (s.blotch(26, 4) - .5) * .30 + (s.blotch(5, 6) - .5) * .16, 0, 1), pal('22100c', '3a1c14', '58301f', '784a30', '946648'), .5)
    lip = (R > 1) & (R < 1.27 + .05 * (y > 0))
    k = (R - 1) / .27
    s.tone(np.clip(.30 + 1.0 * np.sin(np.clip(k, 0, 1) * math.pi) ** .8 * (.62 + .30 * (y > 0)) + .10 * np.sin(np.arctan2(y, x) * 52) + (s.blotch(5, 4) - .5) * .2, 0, 1), pal('380c16', '5c1c26', '803638', 'a0544e', 'bc7a70'), .5, lip)
    s.c[(abs(R - 1.30 - .05 * (y > 0)) < .022) & (R > 1)] *= .6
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


def pick(lit=True):
    """A street lamp. It used to be a toothpick."""
    s = Skin(30, N(2.3), 3)
    x, y = s.x - 14.5, s.y
    s.a = (abs(x) < 2.6) & (y > 24) | (np.hypot(x, y - 13) < 12) | (abs(x) < 6) & (y > s.h - 7)
    s.tone(np.clip(.8 - x / 8 + (s.blotch(5, 3) - .5) * .4, 0, 1), pal('8a6438', 'c49a5c', 'ecc88c', 'fff0c4'), .3)
    q = np.hypot(x, y - 13) < 10
    s.c[q], s.glow[q] = pal('fff0c8' if lit else '3c4048')[0], 2.2 * lit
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


def hallway(w=72, h=132, arch=True):
    """Behind the red door: a lamp, a coat hook, the first steps of a stair. Somebody lives in there."""
    s = Skin(w, h, 7)
    x, y, R = abs(s.x - w / 2 + .5), s.y, w / 2
    s.a = (y > R) | (np.hypot(x, y - R) < R) | (not arch)
    s.tone(np.clip(.95 - np.hypot((s.x - w * .42) / 52, (y - 40) / 78) + (s.blotch(7, 3) - .5) * .22 - .10 * (s.x % 9 < 1), 0, 1), pal('3a1a10', '7a3e1c', 'c07a34', 'eab45e', 'ffdf9a'), .4)
    s.tone(np.clip(.8 - (y - 112) / 34, 0, 1), WOOD, .3, y > 112)
    for i in range(5):                                         # the stair
        q = (s.x > 40 + i * 6) & (y > 110 - i * 9)
        s.tone(np.clip(.85 - .5 * ((y - 110 + i * 9) > 3), 0, 1), WOOD[1:], .2, q & (y < 121 - i * 9))
    coat = (abs(s.x - 17) < 5 + (y - 52) * .10) & (y > 52) & (y < 84)
    s.c[coat] = pal('34587c')[0]
    s.c[(np.hypot(s.x - 17, y - 50) < 2)] = GOLD[3]
    bulb = np.hypot(s.x - 32, y - 24) < 5
    s.glow[:] = .36
    s.c[bulb], s.glow[bulb] = pal('fff4cc')[0], 1.6
    return s


def mug():
    """A tooth mug. They keep their umbrella in it."""
    s = Skin(30, 32, 3)
    x, y = s.x - 12.5, s.y
    s.a = (abs(x) < 12 - y * .05) & (y > 0) | (abs(np.hypot(x - 11, (y - 15) * .8) - 5.5) < 1.5) & (x > 9)
    s.tone(np.clip(.9 - (x + 12) / 30 + (s.blotch(5, 3) - .5) * .2, 0, 1), pal('14485a', '2a7a8c', '62b4bc', 'b4e8e0'), .3)
    s.c[(y > 9) & (y < 13) & (abs(x) < 12)] = pal('fff2d8')[0]
    s.c[(y < 3) & (abs(x) < 10)] = pal('0c2a34')[0]
    return s


def floss(long_, loop=True):
    """Dental floss, mint. The strongest rope in town."""
    h = N(long_) + (14 if loop else 0)
    s = Skin(15, h, 3)
    x, y = s.x - 7, s.y
    s.a = (abs(x) < 1.6) & (y < h - (12 if loop else 0))
    if loop:
        s.a |= abs(np.hypot(x / .9, y - h + 8) - 5.4) < 1.6
        s.a |= (abs(x) < 3) & (abs(y - h + 15) < 2.2)
    s.tone(np.clip(.75 - (x + 1) * .18 - .35 * ((y + x) % 6 < 2), 0, 1), pal('0c4a44', '1c8474', '3cc0a4', 'a4f4dc'), .3)
    s.glow[:] = .10
    return s


def wound(i=0):
    """What the drill made of the umbrella: red cloth, round and round."""
    s = Skin(40, 40, 5)
    x, y = s.x - 19.5, s.y
    s.a = (abs(x) < 15 + 2.5 * np.sin(y * .9 + i * 2)) & (y > 3) & (y < 37) | (abs(y - 9 - 4 * i - x * .5) < 2.6) & (abs(x) < 19)
    s.tone(np.clip(.72 - x / 34 - .55 * ((y + x * .45 + i * 4) % 9 < 2.2), 0, 1), pal('3a080c', '8a1a20', 'c83432', 'f06a54'), .3)
    q = s.a & (abs((y + x * .45 + i * 4) % 18 - 9) < .9)
    s.c[q] = METAL[2]
    return s


def tool(name, s, grip, pixel):
    """A thing for a hand. grip: the spot of the picture that the hand holds."""
    o = slab(name, s, (0, 0, 0), .010, pixel=pixel)
    o.data.transform(Matrix.Translation((-(grip[0] - s.w / 2) * pixel, 0, -(s.h - grip[1]) * pixel)))
    return o


def sky_(w=600, h=880, px=.06):
    """The whole night as one painting: clouds, stars, a moon. It is about to be opened."""
    s = Skin(w, h, 3)
    k = s.y / s.h
    c = s.blotch(60, 3) * .6 + s.blotch(22, 4) * .4
    s.tone(np.clip(k * .95 + (c - .5) * .42, 0, 1), pal('0b1228', '121d3d', '1d3157', '2f4b75', '4d6c91'), .8)
    s.glow[:] = .75
    r = np.random.default_rng(4)
    for x, y, big in zip(r.integers(4, w - 4, 90), r.integers(4, int(h * .75), 90), r.random(90)):
        s.c[y, x], s.glow[y, x] = pal('dfe8ff')[0], 1.1
        if big > .8:
            s.c[y, x - 1:x + 2] = s.c[y - 1:y + 2, x] = pal('9fb4e0')[0]
    return s


def mirror_home(k=3):
    """The little mirror again. This time it looks at your house."""
    s = small_mirror(k)
    x, y = s.x / k, s.y / k
    R = np.hypot(x - 14, y - 14)
    g = R < 11.4
    x, y = 28 - x, 28 - y                                         # it hangs head down
    s.glow[g] = .55
    s.tone(np.clip(.25 + y / 34 + (s.blotch(3 * k, 3) - .5) * .25, 0, 1), pal('0e1834', '1c3058', '34507c', '5878a0'), .3, g)
    s.c[g & (y > 20)] = pal('16302a')[0]
    wall = g & (abs(x - 15) < 7) & (y > 11.5) & (y < 20.6)
    s.tone(np.clip(.7 - .4 * (y % 1.5 < .4), 0, 1), pal('1c3a68', '2e5c98', '4a80bc'), .3, wall)
    roof = g & (y > 6.8) & (y <= 11.8) & (abs(x - 15) < 5.2 + (y - 6.8) * .62)
    s.tone(np.clip(.8 - .4 * (y % 1.4 < .4), 0, 1), pal('141c40', '2a3a70', '4a5c9c'), .3, roof)
    for a, b, c, d, col, glow in ((11.2, 14.6, 1.7, 1.9, 'ffcf6a', 1.7), (18.6, 17.4, 1.4, 3.0, 'ffdf9a', 1.9)):
        q = g & (abs(x - a) < c) & (abs(y - b) < d)
        s.c[q], s.glow[q] = pal(col)[0], glow
        s.c[g & (abs(x - a) < c) & (abs(y - b) < d) & (abs(x - a) < .2) & (b < 16)] = pal('f4f0e4')[0]
    for a in (8.6, 13.8):
        s.c[g & (abs(x - a) < .8) & (abs(y - 14.6) < 2.1)] = pal('d8402a')[0]
    body = g & (abs(x - 15.2) < .9) & (y > 18.0) & (y < 20.4)
    s.c[body], s.glow[body] = pal('ffc22e')[0], .9
    s.c[g & (np.hypot(x - 15.2, y - 17.2) < .9)] = pal('4a2414')[0]
    s.c[g & (abs(x - 15.2) < .8) & (y >= 20.4) & (y < 22.2)] = pal('2c4a80')[0]
    s.c[g & (abs(x + y - 13) < .7)] = pal('c8d4e0')[0]
    return s


class Lips(Stage):
    """The way out. Whatever comes in, comes in here."""
    air = (.030, .030, .034)
    mood = 1.3, 1.15, .9
    BIG, SHIFT = 30., V((-1.5, 3.2, -4.4))

    def more(self):
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', *CASTING[k], P) for k in ('me', *CROWD)}

    def build(self):
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., pixel=P: slab(n, s, (x, y, z), thick, turn, pixel=pixel)
        g = wet(slab('road', tongue(N(12), N(5.2)), (0, -3.4, -.02), .02, pixel=P, tile=.004))
        g.rotation_euler = (math.radians(-90), 0, 0)
        put('lipL', gums(N(12), N(.62), 5), 0, 1.75, -.10, .3)
        for i, (x, w, h) in enumerate(((-4.6, 1.5, .85), (-3.0, 1.45, .70), (-1.45, 1.5, .62), (.10, 1.5, .60), (1.65, 1.5, .64), (3.2, 1.5, .74), (4.7, 1.4, .9))):
            put('low', tooth(N(w), N(h), 40 + i), x, 1.55, .02, .3)
        for i, (x, w, h) in enumerate(((-3.6, 1.6, 1.5), (-1.95, 1.6, 1.2), (-.30, 1.65, 1.05), (1.4, 1.65, 1.1), (3.0, 1.6, 1.4))):
            put('up', tooth(N(w), N(h), 50 + i, up=True), x, 1.55, 4.75 - h, .3)
        put('gumU', gums(N(12), N(1.0), 7, True), 0, 1.50, 4.35, .3)
        for x, turn in ((-3.9, 62), (3.9, -62)):                    # the corners
            put('side', gums(N(5), N(5), 9), x * 1.02, .4, -.1, .1, turn)
        room = Skin(300, 260, 5)
        room.tone(np.clip(.80 - .30 * np.hypot((room.x - 150) / 150, (room.y - 120) / 130) + (room.blotch(30, 3) - .5) * .3, 0, 1), pal('2a5c54', '4a8474', '78ac98', 'aed4c0', 'e4f6e4'), .5)
        room.glow[:] = .55
        put('surgery', room, 0, 44, -16, .05, pixel=.17)
        # --- the dentist with the glass, as big as weather
        self.big = Masked(name='giantess', **PEOPLE['doc'], lower=False, things={})
        self.top = bpy.data.objects.new('high', None)
        bpy.context.scene.collection.objects.link(self.top)
        self.top.location, self.top.scale = self.SHIFT, (self.BIG,) * 3
        crew = bpy.data.collections.new('giant')
        k = 3
        self.cup = tool('g_cup', glass(k), (10 * k, 19 * k), .0062 / k)
        for o in self.big.objects():
            o.parent = self.top
            crew.objects.link(o)
        crew.objects.link(self.cup)
        self.roof = put('roof', brolly(True, True), 0, 0, 0, .06)
        v, u = np.mgrid[0:120, 0:120] / 120.
        rip = np.mgrid[0:150, 0:260]
        q = np.clip(np.sin(rip[1] / 9 + 2.2 * np.sin(rip[0] / 13)) * np.sin(rip[0] / 8 + 2 * np.sin(rip[1] / 17)), 0, 1) ** 3
        self.ripple = shine('ripple', q[..., None] * np.array((.40, .80, 1.)), (0, 1.2, 2.2), (9.5, 5.6), .3, steps=0)
        self.who = {k: Actor(self, k, s, pixel=P) for k, s in self.cast.items()}
        self.lamp('day', (-3.5, 7, 7.5), (0, 0, .6), 2.4, 900, (.94, 1, .95))
        self.lamp('blue', (1.6, 5.0, 3.0), (0, -.6, .4), 1.6, 0, (.38, .74, 1))
        self.lamp('in', (-1.5, -5.0, 4.0), (0, 1, 1.4), 1.5, 90, (1, .62, .56))
        for n, at, to, big, e in (('g1', (-14, 9, 26), (2, 22, 8), 9., 4200), ('g2', (14, 10, 4), (2, 20, 6), 5., 1500)):
            self.lamp(n, at, to, big, e, (1, .97, .90)).light_linking.receiver_collection = crew
        self.rims(warm=(1, .94, .84), cold=(.40, .74, 1), face=26, tone=(1, .74, .70))

    # ---- 9 ----
    def loom(self, t):
        """A glass of water, seen from a tooth."""
        for a in self.who.values():
            a.hide()
        T_, h = pace.now(t), step(t)
        a = DO['loom']
        come = SM((t - .05) / 1.5)
        Room.doctor(self, t, F('tired'), x=.10, y=.86, lean=24, nod=16, R=arm(16, 8, 60, 14), L=(.17 - .05 * come, .50 - .04 * come, .10 + .115 * come), lc=[.5, .62, .66, .7, .75])
        g = self.big.grip['L']
        self.cup.matrix_world = Matrix.Translation(self.SHIFT) @ Matrix.Scale(self.BIG, 4) @ Matrix.Translation(V(g)) @ Matrix.Rotation(math.radians(-9 * come + 2 * math.sin(T_ * 2.6)), 4, 'Y')
        self.lamps['blue'][0].data.energy = 420 * come * (1 + .18 * math.sin(T_ * 5.1) + .10 * math.sin(T_ * 8.7))
        power(self.ripple, .11 * come)
        self.ripple.location = (.35 * math.sin(T_ * .9), 1.2, 2.2 + .22 * math.sin(T_ * 1.3))
        for who, x, y in (('boss', -1.18, .22), ('gran', -.56, .02), ('me', .12, -.10), ('kid', .66, -.22), ('red', 1.22, .16)):
            name = (a['me'] if who == 'me' else a['all'][who]).at(t)
            self.who[who].show(name, x, .02, y)
            if who == 'gran':                                       # hers. Yours is on the drill
                g = hand(CASTING['gran'][1][name][0], 'R', GRAN)
                self.roof.location, self.roof.rotation_euler = (x + g[0], y + .03, .02 + g[1] - .10), (0, math.radians(3 + 1.5 * math.sin(T_ * 2.2)), 0)
        self.follow(.1, -.1)
        self.look((.02, -5.9 + .35 * come, .95), (.04, .8, 1.70 + .10 * come), 41, 6, focus=6.2, shake=.006 * come, t=t)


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
        DOORS = (.70, 'c23a2c', '9', 3), (-1.02, '6a4a12', '€', 3), (-3.36, 'e86a9a', '6', 5), (-4.98, '4a6a8a', '5', 7), (3.86, '2e7a5a', '12', 9), (5.6, '7a4a8a', '13', 11), (-6.0, '3a5a6a', '4', 12)
        put('gum', gums(N(17), N(.62), 5, bays=bays, gates=[(N(8.5 + x), 37) for x, *_ in DOORS]), 0, 1.06, -.08, .16)
        # --- the houses
        self.panes, self.shines = [], []

        def windows(x, y, z, seed, w=36, h=48, frame='8a4a2a', life=None, order=1., on=True):
            a, b = put('pane', pane(w, h, True, seed, frame, life), x, y, z, .05), put('dark', pane(w, h, False, seed, frame), x, y, z, .05)
            self.panes.append((a, b, order, on))
            if on:
                self.shines.append((self.halo(x, y - .05, z + h * P / 2, 1.1, .16), order))

        colors = {'bank': GOLD}
        for x, w, h, what, seed in ROW:
            put('tooth', tooth(N(w), N(h), seed, colors=colors.get(what, ENAMEL), hole=(.66, .30) if what == 'hole' else None), x, 1.30, 0, .55)
            f = {'bank': '3a2a1a', 'nine': '9a3a2a', 'sweets': 'c8527a', 'hole': '4a5a6a', 'braces': '3a6a5a'}.get(what, '6a4a3a')
            if what != 'hole':
                windows(x - w * .22, 1.27, h * .65, seed, frame=f, order=2 + seed % 3)
                windows(x + w * .20, 1.27, h * .66, seed + 1, frame=f, life=what in ('sweets', 'far'), order=2 if what == 'nine' else 2.4 + seed % 2)
            if what == 'far':
                windows(x - w * .2, 1.27, .62, seed + 2, frame=f, order=3)
        for x, color, n, seed in DOORS:
            if n != '9':
                self.panes.append((*(put('door', front_door(color, n, seed=seed, lit=k), x, 1.24, .02, .06) for k in (True, False)), 9, True))
        # your door: it opens, and there is a room behind it
        self.hall = put('hall', hallway(), .70, 1.285, .02, .01)
        self.leaf, self.leaf0 = (slab(f'leaf{k:d}', front_door('c23a2c', '9', lit=k), (.70 + 36 * P, 1.19, .02), .04, pixel=P, left=72) for k in (True, False))
        put('step', planks(N(.98), 8, GUM[1:], 50, 4), .70, 1.00, 0, .22)
        windows(-.10, 1.25, .52, 8, 40, 50, '9a3a2a', order=1.2)
        windows(3.15, 1.25, .52, 11, 40, 50, '3a6a5a', True, 2.2)
        # a sweet shop, next to the hole
        put('awn', town.awning(N(1.2), N(.42), pal('8a3a5a', 'c8648a', 'f8a8c0'), pal('a89a8a', 'dccfc0', 'fff8ec')), -2.62, .98, 1.18, .02).rotation_euler.x = math.radians(-46)
        windows(-2.62, 1.25, .42, 6, 52, 54, 'c8527a', order=2.6)
        put('sweetsign', plate_(['SWEETS'], 'b83a6a', 'fff2d8', size=17), -2.72, 1.20, 1.50, .06)
        put('banksign', plate_(['GOLD TOOTH', 'BANK'], '2a1c10', 'ffd878', size=14), -1.38, 1.20, 1.66, .06)
        put('tolet', plate_(['TO LET', 'NICE VIEW', 'SMALL HOLE'], 'e8dcc0', '7a1c1c', size=13), -4.30, 1.16, .74, .05)
        put('street', plate_(['CROWN STREET'], '1c4a7a', size=14), 1.86, 1.12, 2.02, .04)
        pole = Skin(6, N(2.05), 3)
        pole.tone(np.clip(.85 - pole.x / 8, 0, 1), METAL, .3)
        put('pole', pole, 1.86, 1.16, 0, .05)
        # braces: the scaffold never comes down
        for z in (1.10, 1.75):
            wire = Skin(N(1.8), 26, 3)
            wire.a = (abs(wire.y - 12.5) < 1.2) | (abs(wire.x % 48 - 24) < 8) & (abs(wire.y - 12.5) < 8)
            wire.tone(np.clip(.9 - wire.y / 30 + .3 * (abs(wire.x % 48 - 24) < 2), 0, 1), METAL, .3)
            put('wire', wire, 3.55, 1.14, z + .55, .05)
        put('works', plate_(['STRAIGHT', 'BY 2031'], 'e8b83a', '1c1a20', size=13), 4.10, .92, .42, .04)
        # --- between the teeth: a small green park
        put('broc', broccoli(), 2.32, 1.42, 0, .30)
        put('broc2', broccoli(5, .7), 2.70, 1.05, 0, .20)
        put('bench', planks(N(.86), 16, WOOD, 22, 5), 2.50, .70, .34, .26)
        for dx in (-.32, .32):
            put('foot', planks(8, 28, METAL, 9, 5), 2.50 + dx, .74, 0, .2)
        # --- lamps, pots, a letterbox, a mat
        for i, x in enumerate((-3.95, -.52, 2.95, 6.1)):
            self.panes.append((*(put('pick', pick(k), x, .98, 0, .06) for k in (True, False)), 9, True))
            self.shines.append((self.halo(x, .92, 2.3 - .16, 1.1, .30), 9))
            self.lamp(f'pick{i}', (x, .78, 2.14), None, .06, 7, (1, .74, .42))
        for x, w in ((-2.6, .9), (-.10, .55), (3.15, .55), (5.0, .9)):
            put('box', planks(N(w), 14, WOOD, 40, 4), x, 1.02, .30, .16)
            put('bloom', flowers(N(w) - 4, N(.24), int(20 + x * 7)), x, 1.00, .44, .03)
        put('letters', props.letterbox(), 1.42, .78, 0, .16)
        put('mat', props.mat(), .70, .80, .03, .02).rotation_euler.x = math.radians(-84)
        put('paste', tube_(), -2.45, .52, 0, .22)
        put('crumbs', stones(N(.5), N(.30), pal('6a4420', 'a87434', 'dcaa5c', 'f8d898'), 12, 3), 4.75, .46, 0, .3)
        self.missing = put('missing', props.missing(), -.52, .965, 1.02, .01)
        # --- the umbrella in its mug, right beside your door, where you will need it
        put('mug', mug(), .44 + hand(ME['take'][0], 'R')[0] + .02, .86, .02, .12)
        self.waits = put('waits', brolly(), 0, 0, 0, .06)
        g = hand(ME['take'][0], 'R')                           # the handle is where the hand will be
        self.waits.location, self.waits.rotation_euler = (.44 + g[0], .92, .06 + g[1]), (0, math.radians(177), 0)
        # --- up there: the other half of the street
        self.jaw = self.pin((0, 0, 0))
        ups = [(-5.4, 1.7, 2.2, 13), (-3.7, 1.6, 2.5, 14), (-2.26, 1.24, 2.0, 15), (-.64, 1.92, 2.4, 16), (1.2, 1.6, 2.1, 17), (2.85, 1.6, 2.5, 18), (4.5, 1.6, 2.1, 19), (6.1, 1.5, 2.3, 20)]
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
        # --- washing on dental floss: to the right and far back, never in front of the roof the drill is after
        self.line = []
        for y, z, x0, x1, sag, kinds in ((.95, 3.35, 1.55, 4.9, .30, ('shirt', 'socks', 'dress', 'pants')), (1.55, 3.85, -4.9, -2.1, .26, ('sheet', 'socks', 'shirt'))):
            L = x1 - x0
            rope = Skin(N(L), N(sag) + 4, 3)
            rope.a = abs(rope.y - 1 - N(sag) * (1 - (2 * rope.x / rope.w - 1) ** 2)) < 1
            rope.c[:] = pal('3cc0a4')[0]
            put('line', rope, (x0 + x1) / 2, y, z - sag, .01)
            for i, k in enumerate(kinds):
                u = (i + .6) / (len(kinds) + .2)
                s = wash(k, i * 3 + 1)
                pin = self.pin((x0 + L * u, y, z + .01 - sag * (1 - (2 * u - 1) ** 2)))
                o = put('wash', s, 0, 0, -s.h * P * .82, .02, pixel=P * .82)
                o.parent = pin
                self.line.append((pin, i * 1.7 + x0))
        # --- the way in, the drill, its shadow
        self.gate = put('lips', lips(), 0, -5.9, -1.95, .3, pixel=.0135)
        self.gate.visible_shadow = False                        # the light of the big lamp comes through
        self.tool = self.pin((0, 0, 9))
        self.bits = [put('bit', bit(i), 0, 0, 0, .16) for i in range(4)]
        self.broken = [put('bit', bit(0, k), 0, 0, 0, .16) for k in ('top', 'low')]
        self.cloth = [put('wound', wound(i), 0, -.05, .20, .04) for i in range(2)]
        for o in (*self.bits, *self.cloth):
            o.parent = self.tool
        self.rest = slab('rest', bit(0, 'low'), (.02, .62, .13), .16, pixel=P)               # what is left of it, on the pavement
        self.rest.rotation_euler = (0, math.radians(84), 0)
        shade = Skin(60, 300, 3)
        shade.a = (abs(shade.x - 29.5) < 24) & (shade.y < 150) | (abs(shade.x - 29.5) < 9)
        shade.c[:] = .05
        self.shade = put('shade', shade, -9, -4.6, 2.6, .05, pixel=.016)
        self.shade.visible_camera = False
        # --- floss: it hangs between two teeth, all the time, with a loop at the end
        self.rope = self.pin((ROPE[0], .84, ROPE[1]))
        put('floss', floss(LONG), 0, 0, -LONG - .06, .02).parent = self.rope
        put('flosstop', floss(1.5, False), ROPE[0], .84, ROPE[1], .02)
        knot = Skin(22, 16, 3)
        knot.a = np.hypot((knot.x - 10.5) / 10, (knot.y - 7.5) / 7) < 1
        knot.tone(np.clip(.9 - knot.y / 18 - .4 * ((knot.x + knot.y) % 6 < 2), 0, 1), pal('0c4a44', '1c8474', '3cc0a4', 'a4f4dc'), .3)
        put('knot', knot, ROPE[0], .82, ROPE[1] - .09, .06)
        put('nofloss', town.aboard(['PLEASE', 'DO NOT', 'FLOSS'], '1c4a34', gold=(2,), w=62, size=13), -2.06, .94, 0, .05)
        # --- the umbrella on its own, so that it is exactly where the hand is
        self.red = put('red', brolly(), 0, 0, 0, .05)
        self.roof = put('roof', brolly(True, True), 0, 0, 0, .06)
        self.spark = [fire.Sparks(f'spark{i}', 34, seed=3 + i, speed=3.4, up=.7, life=.55, size=.7) for i in range(3)]
        self.dust = self.scraps('dust', 70, (.92, .86, .74), (0, 0, .1), (.12, .1, .05), ((.7, .2, .4), (0, -.2, .2)), big=2, g=1.8, drag=2.0)
        self.chips = self.scraps('chips', 60, (.90, .84, .70), (0, 0, .1), (.5, .2, .1), ((1.1, .3, .6), (0, -.2, .9)), big=3, g=1.4, drag=2.2, seed=4)
        self.motes = Bits('motes', 40, (1, .90, .80), .5)
        self.mote = np.random.default_rng(5).random((40, 5))
        rip = np.mgrid[0:150, 0:260]
        k = np.clip(np.sin(rip[1] / 9 + 2.2 * np.sin(rip[0] / 13)) * np.sin(rip[0] / 8 + 2 * np.sin(rip[1] / 17)), 0, 1) ** 3
        self.ripple = [shine(f'ripple{i}', k[..., None] * np.array((.40, .80, 1.)), (0, y, 2.2), (9.5, 5.6), .5, steps=0) for i, y in enumerate((.86, .40))]
        # --- people and light
        self.who = {k: Actor(self, k, q, pixel=P) for k, q in self.cast.items()}
        self.lamp('sun', (-3.0, -7.4, 6.2), (.2, 1, 1.4), .5, 440, (1, .92, .80))
        self.lamp('sky', (3.5, -6, 3.5), (0, 1, 1.5), 3.0, 100, (1, .66, .66))
        self.lamp('deep', (0, 4.6, 3.4), (0, 8, 2), 1.4, 300, (1, .42, .40))
        self.lamp('water', (.5, -4.2, 3.2), (0, 1, 1.4), 1.2, 0, (.38, .74, 1))
        self.lamp('home', (.70, .75, 1.3), None, .10, 0, (1, .70, .36))
        self.rims(warm=(1, .74, .46), cold=(1, .70, .74), face=58, tone=(1, .92, .84))
        self.face_ = self.lamps['face'][0].data.energy

    def base(self, t, T, light=1., on=None, tool=None, spin=0., shade=None, door=1., swing=None, umbrella=True, stuck=False, down=0.):
        """Everybody goes home before each picture. light: how wide your mouth is open. on: which windows are lit, None is all. tool: where the tip of the drill is.
        door: how far your own door is open, 0 to 1. swing: how the floss hangs, in degrees. umbrella: it is still in its mug. down: how far the upper teeth have come."""
        for a in self.who.values():
            a.hide()
        for f in (self.dust, self.chips):
            f(0)
        for q in self.spark:
            q.put(-1)
        T_ = pace.now(T)
        for o in (self.gate, self.red, self.roof, self.rest, *self.broken, *self.ripple):
            o.hide_render = True
        self.jaw.location = (0, -1.10 * SM(down * 1.6), -1.9 * down)      # they come down in front of the lower ones, like teeth do
        for o, there in ((self.leaf, on is None or on > 2), (self.leaf0, not (on is None or on > 2))):
            o.rotation_euler, o.hide_render = (0, 0, math.radians(104 * door)), not there
        self.waits.hide_render = not umbrella
        self.rope.rotation_euler = (0, math.radians(-(1.6 * math.sin(T_ * 1.5) if swing is None else swing)), 0)
        i = int(spin) % 4
        for j, o in enumerate(self.bits):
            o.hide_render = tool is None or i != j
        for j, o in enumerate(self.cloth):
            o.hide_render = tool is None or not stuck or i % 2 != j
        self.tool.rotation_euler = (0, 0, 0)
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
        for n, k in (('sun', light), ('sky', light), ('deep', (.15 + .85 * light) if on is None or on > 0 else .03), *((f'pick{i}', on is None) for i in range(4))):
            self.level(n, max(float(k), .0001))
        self.lamps['water'][0].data.energy = 0
        self.lamps['home'][0].location, self.lamps['home'][0].data.energy = (.70, .75, 1.3), 7 * door * (on is None)
        self.lamps['face'][0].location, self.lamps['face'][0].data.energy = (0, -2.6, 2.2), self.face_ * max(light, .12)
        self.bell.rotation_euler = (0, math.radians(5 * math.sin(T_ * 1.7)), 0)
        for o, k in self.line:
            o.rotation_euler = (math.radians(6 * math.sin(T_ * 2.0 + k) + 3 * math.sin(T_ * 3.3 + k * 2)), 0, math.radians(2 * math.sin(T_ * 1.3 + k)))
        q = self.mote
        self.motes.put(np.stack([-4 + 8 * ((q[:, 0] + T_ * .012) % 1), -3 + 4 * q[:, 1], .3 + 4 * ((q[:, 2] - T_ * .015) % 1)], 1), .005 + .004 * q[:, 3], .005 + .004 * q[:, 3])
        return T_

    # ---- 3 ----
    def dive(self, t):
        """You say what, and the whole street shakes. A door opens, and somebody in slippers comes out."""
        OPEN, OUT = 2.05, 2.45
        door = grow(step(t), OPEN, OPEN + .45)
        T_ = self.base(t, t, door=door)
        h = step(t)
        a = DO['dive']
        loud = math.exp(-max(t - .30, 0) * 3.4) * (t > .30)
        self.gate.hide_render = t > 1.6
        p, q = SM((t - .20) / 1.7), SM((t - 1.7) / 2.3)
        if h >= OPEN:                                          # in the hallway first, then over the mat, then on the pavement
            u = min(max((h - OUT) / 1.0, 0), 1)
            self.who['me'].show(a['me'].at(t), .70 - .12 * u, .03 * (1 - u) + .02, 1.25 - .55 * u if u else 1.255)
        for k, x, y, left in (('gran', -1.05, .62, False), ('kid', 2.05, .50, True), ('boss', -2.55, .55, False)):
            self.who[k].show(a['all'][k].at(t), x, .02, y, left)
        self.follow(.6, .4)
        self.look((-.02 + .30 * p, -13.2 + 7.1 * p + .9 * q, 2.10 - .45 * p - .30 * q), (-.02 + .34 * p + .06 * q, 1.0, 2.10 + .02 * p - .72 * q), 36 + 2 * p + 6 * q, 5.6, focus=lerp(t, (0, .5, 1.6, 4.5), (7.6, 7.8, 7.6, 6.2)), shake=.05 * loud, t=t)

    # ---- 5 ----
    def shadow(self, t):
        """Something passes in front of the light. It is not a cloud."""
        k = SM((t - .1) / 1.3)
        z = 6.9 - (6.9 - TIP) * SM((t - .75) / 1.65) + .012 * math.sin(t * 90)
        self.base(t, t + 9, light=1 - .34 * k, tool=(DRILL + .008 * math.sin(t * 71), 1.0, z), spin=t * 60, shade=-6.5 + 4.6 * k)
        a = DO['shadow']
        h = step(t)
        for who, x, y, left in (('me', .50, .70, False), ('gran', -.62, .62, False), ('kid', 1.62, .46, True), ('boss', -2.3, .52, False), ('red', 2.45, .52, True)):
            self.who[who].show((a['me'] if who == 'me' else a['all'][who]).at(t), x, .02, y, left)
        self.dust(t - 2.25, (DRILL, .95, TIP))
        p, q = SM(t / 1.4), SM((t - .95) / 1.5)
        self.follow(.4, .5)
        self.look((.02, -6.9 + .5 * p, 1.30), (.04 + .10 * q, .9, 1.45 + .55 * q), 42 - 4 * q, 5.6, focus=7.0, shake=.012 * q, t=t)

    # ---- 6 ----
    def wait_(self, t):
        """Not on my house. The umbrella from the mug, the floss from the tooth, and a very bad idea."""
        TAKE, RUN, ROPE_, TURN, FLY, JAM, STOP = 1.0, 1.333, 2.0, 2.5, 2.75, 3.583, 4.75
        a, h, me = DO['wait_'], step(t), self.who['me']
        name = a['me'].at(t, said('wait'))
        out = SM((t - JAM) / (STOP - JAM))                     # the drill gets slower and slower
        rough = (t > JAM) * (1 - out)
        turns = t * 60 if t < JAM else JAM * 60 + 60 * ((t - JAM) - (t - JAM) ** 2 / (2 * (STOP - JAM))) if t < STOP else JAM * 60 + 30 * (STOP - JAM)
        low, high = -25., HIGHEST
        # how the floss hangs: still, pulled back on foot, one long swing, and then empty again
        if t < ROPE_:
            ang = 1.6 * math.sin(pace.now(t + 13) * 1.5) * (1 - SM((t - ROPE_ + .3) / .3))
        elif t < FLY:
            ang = low * SM((h - ROPE_) / (TURN - ROPE_ + .06))
        elif t < JAM:
            u = (h - FLY) / (JAM - FLY)
            ang = low + (high - low) * (.5 - .5 * math.cos(math.pi * min(u, 1)))
        else:
            ang = high * math.exp(-(t - JAM) * .55) * math.cos((t - JAM) * 2.75)
        tip = V((DRILL, 1.0, TIP - .03 * SM(t / 2.4)))
        self.base(t, t + 13, light=.95, tool=tip + V((.012 * math.sin(t * 71) * (1 + 2.4 * rough) * (t < STOP), 0, .010 * math.sin(t * 90) * (1 + 3 * rough) * (t < STOP))), spin=turns, shade=-1.9, swing=ang,
                  umbrella=h < TAKE + .17, stuck=t >= JAM)
        self.tool.rotation_euler = (0, math.radians(rough * 2.2 * math.sin(t * 47) - 3.5 * out), 0)
        self.dust((t + .75) % 1.1 if t < JAM else 0, (DRILL, .95, TIP))
        for who, x, y, way in (('gran', -.62, .52, -1), ('boss', -2.3, .44, -1), ('kid', 1.62, .40, 1), ('red', 2.45, .46, 1), ('learner', 3.0, .34, 1)):
            go = max(0, h - .12 - .05 * (abs(x) % 1))
            self.who[who].show(f'run{int(h * 1.8 * 8 + x * 3) % 8}', x + way * 2.7 * go, .02, y, way > 0)
        Y = .80
        rad = math.radians(ang)
        # While the feet are planted, intersect the line with the actual hand height.
        far_ = LONG
        if ROPE_ <= h < FLY:
            far_ = min(LONG, (ROPE[1] - .02 - hand(ME[name][0], 'L')[1]) / math.cos(rad))
        end = ROPE[0] + far_ * math.sin(rad), ROPE[1] - far_ * math.cos(rad)
        shake = V((.016 * math.sin(t * 60), 0, .012 * math.sin(t * 47))) * rough
        red = None
        if h < RUN:                                            # the shout, one step, and the hand is on the handle
            x = .50 - .06 * grow(h, TAKE, TAKE + .25)
            me.show(name, x, .02, Y)
            if h >= TAKE + .17:
                g = hand(ME[name][0], 'R')
                red = x + g[0], .02 + g[1], -14
        elif h < ROPE_:                                        # along the pavement, the umbrella up like a lance
            u = (h - RUN) / (ROPE_ - RUN)
            g = hand(ME[name][0], 'R')
            goal = ROPE[0] - hand(ME['tug0'][0], 'L')[0]
            x = .44 + (goal - .44) * u
            me.show(name, x, .02, Y)
            red = x + g[0], .02 + g[1], -20
        elif h < FLY:                                          # the other hand has the loop. Back, back, turn round
            g = hand(ME[name][0], 'L')
            x = end[0] - g[0]
            me.show(name, x, .02, Y)
            r = hand(ME[name][0], 'R')
            red = x + r[0], .02 + r[1], lerp(h, (TURN - .1, FLY), (-20, 26))
        elif h < JAM:                                          # nothing under your feet
            q = self.by_hand(name, 'L', end[0], end[1], Y)
            red = *q, lerp(h, (FLY, JAM - .1), (26, LEAN))
        else:                                                  # both hands on the handle, and it holds
            fall = SM((h - JAM) / .17)
            roll = rough * 5 * math.sin(t * 9) + 2.5 * math.exp(-max(t - STOP, 0)) * math.sin(t * 3.1) * out
            red = HANDLE[0] + shake.x, HANDLE[1] + shake.z - .02 * fall, LEAN + rough * 2.0 * math.sin(t * 53)
            g = grip(name, 'R', roll)
            me.show(name, red[0] - g[0], red[1] - g[1], Y - .04, roll=roll)
            for i, q in enumerate(self.spark):
                s = t - JAM - .33 * i
                q.put(s % .99 if 0 < s < STOP - JAM - .15 else -1, (DRILL + .12, .92, TOUCH), floor=.03)
        if red:
            self.hold(red[0], red[1], Y + (.03 if RUN <= h < JAM else -.02) if h < JAM else .90, red[2])
        glow = rough * (.7 + .3 * math.sin(t * 57))
        self.lamps['home'][0].location, self.lamps['home'][0].data.energy = (DRILL + .1, .62, TOUCH) if t > JAM else (.70, .75, 1.3), 9 * glow if t > JAM else 7
        hit = math.exp(-max(t - JAM, 0) * 6) * (t > JAM)
        slow = SM((t - JAM - .1) / 1.7)
        T, X = (0, .9, 1.35, 2.05, 2.55, 2.85, 3.55, 5.6), (.30, .30, .05, -1.40, -2.35, -2.25, .30, .42)
        Z = (1.72, 1.72, 1.55, 1.45, 1.48, 1.60, 2.10, 2.16)
        cx, cz = (np.mean([lerp(t + d, T, v) for d in np.linspace(-.24, .24, 9)]) for v in (X, Z))
        self.follow(.5 if h < RUN else me.out.location.x, .5, max(0., me.out.location.z))
        self.look((cx - .02, -6.2 + 1.0 * slow, 1.35 + .55 * (cz - 1.45)), (cx + .04, .8, cz), 41 + 5 * slow, 5.0, roll=2.2 * math.sin(math.pi * SM((t - FLY) / (JAM - FLY))), focus=7.0 - 1.0 * slow, shake=.05 * hit + .010 * rough, t=t)

    # ---- 7 ----
    def bite(self, t):
        """The drill is dead. Then the whole sky of teeth comes down. Home, quickly. Dark. And one small lamp."""
        LET, LAND, DASH, IN, BITE, LIGHT, PEEK = .34, .62, .82, 1.12, 1.20, 2.35, 3.0
        a, h, me = DO['bite'], step(t), self.who['me']
        name = a['me'].at(t)
        down = .10 * SM((t - .10) / .5) + .90 * SM((t - .60) / (BITE - .60)) ** 2.2
        dark = SM((t - BITE + .05) / .12)
        on = None if t < BITE else -1 if t < LIGHT else 1.5 if t < LIGHT + .65 else 2.4
        flick = t > LIGHT and int((t - LIGHT) * 24) in (2, 3, 6)
        door = 1. if t < IN else 1 - SM((t - IN) / .09) if t < PEEK - .3 else .72 * SM((t - PEEK + .3) / .45)
        self.base(t, t + 21, light=.95 * (1 - .5 * down) * (1 - dark), on=-1 if flick else on, tool=None if t >= BITE else (DRILL, 1.0, TIP - .03), door=door, umbrella=False, stuck=True, down=down + .03 * math.sin(min(max(t - BITE, 0) / .25, 1) * math.pi))
        self.tool.rotation_euler = (0, math.radians(-3.5), 0)
        Y, red = .76, (HANDLE[0], HANDLE[1] - .02, LEAN)
        # Keep the grip across the cut, then carry the hips onto the landing mark.
        sway = lambda s: 2.5 * math.exp(-.65 - s) * math.sin((5.4 + s) * 3.1)
        if t < LET:
            roll = sway(t)
            g = grip(name, 'R', roll)
            me.show(name, red[0] - g[0], red[1] - g[1], Y, roll=roll)
        elif t < LAND:
            g = grip('hangup', 'R', sway(LET))
            u = (t - LET) / (LAND - LET)
            me.show(name, (red[0] - g[0]) * (1 - u) + .46 * u, .02 + (red[1] - g[1] - .02) * (1 - u * u), Y, roll=sway(LET) * (1 - u))
        elif h < IN + .05:
            u = SM((h - DASH) / (IN - DASH))
            me.show(name, .46 + .24 * u, .02 + .02 * u, Y + (1.255 - Y) * u)
        elif t > PEEK - .3:
            u = grow(h, PEEK + .55, PEEK + 1.0)
            me.show(name, .66 - .06 * u, .04 - .02 * u, 1.255 - .30 * u)
        s = t - BITE
        if s < 0:
            self.hold(red[0], red[1], .90, red[2])
        else:                                                  # it breaks where the teeth meet. The end falls down, the umbrella with it
            top, low = self.broken
            top.hide_render = s > 1.0
            top.location, top.rotation_euler = (DRILL, 1.0, TIP - .03 + 1.6 * SM((s - .25) / .6)), (0, 0, 0)
            u = max(s - .10, 0)
            # The last moving frame and the resting prop must share a transform.
            v = min(1., u / math.sqrt((TIP - .03 - .13) / 4.9))
            low.hide_render, self.rest.hide_render = v >= 1., v < 1.
            low.location = (DRILL + (.02 - DRILL) * v, 1.0 - .38 * v, .13 + (TIP - .03 - .13) * (1 - v * v))
            low.rotation_euler = (0, math.radians(-3.5 + 87.5 * v), 0)
            w = min(1., u / math.sqrt((red[1] - .10) / 4.9))
            self.hold(red[0] - (.25 + red[0]) * w, .10 + (red[1] - .10) * (1 - w * w), .90 - .34 * w, red[2] + (86 - red[2]) * w)
            self.chips(s * .7, (.4, .6, 2.2))
        L = self.lamps['home'][0]
        if t > BITE:
            L.location, L.data.energy = (.30, .62, 1.15), 0 if flick or t < LIGHT else 11 * SM((t - LIGHT) / .3)
        self.lamps['face'][0].data.energy = self.face_ * (.7 if t < BITE else .018 if t < LIGHT or flick else .018 + .282 * SM((t - LIGHT) / .3))       # really dark: the engine lifts a picture without any lamp in it
        p = SM((t - LIGHT + .3) / 1.9)
        hit = math.exp(-max(t - BITE, 0) * 5) * (t > BITE)
        fall = SM((t - LET) / .5)
        self.follow(.7, .9)
        self.look((.38 + .08 * fall + .06 * p, -5.2 - .4 * fall * (1 - p) + 1.1 * p, 1.90 - .45 * fall - .15 * p), (.44 + .04 * fall + .04 * p, .8, 2.16 - .56 * fall - .56 * p), 46 - 5 * fall + 9 * p, 5.0, focus=6.1 + .3 * fall - 1.0 * p, shake=.07 * hit + .012 * (.1 < t < BITE), t=t)

    # ---- 9 ----
    def stare(self, t):
        """They have seen what a glass of water can do."""
        T_ = self.base(t, t + 29, light=.72, door=.9, umbrella=False)
        a = DO['stare']
        k = SM(t / .8)
        self.rest.hide_render = False
        self.lamps['water'][0].data.energy = 110 * k * (1 + .18 * math.sin(T_ * 5.1) + .10 * math.sin(T_ * 8.7))
        for i, o in enumerate(self.ripple):
            o.hide_render = False
            power(o, (.13, .08)[i] * k)
            o.location = (.35 * math.sin(T_ * .9 + i * 2), (.86, .40)[i], 2.2 + .22 * math.sin(T_ * 1.3 + i))
        for who, x, y, left in (('boss', -1.32, .30, False), ('gran', -.66, .10, False), ('me', .14, .04, False), ('kid', .72, -.12, True), ('red', 1.30, .26, True), ('learner', -1.95, .55, False)):
            name = (a['me'] if who == 'me' else a['all'][who]).at(t)
            self.who[who].show(name, x, .02, y, left)
            if who == 'gran':
                g = hand(CASTING['gran'][1][name][0], 'R', GRAN)
                self.hold(x + g[0], .02 + g[1] - .10, y - .02, 4 + 1.5 * math.sin(T_ * 2.2), self.roof)
        p = SM(t / 1.6)
        self.follow(.2, 0)
        self.look((.02 + .10 * p, -6.9 + 1.2 * p, 1.35), (.04 + .06 * p, .6, 1.50 - .28 * p), 42 + 6 * p, 5.0, focus=6.9 - 1.2 * p, t=t)

    def hold(self, x, z, y, roll, what=None):
        """The umbrella: its handle is at (x, z), its tip is roll degrees to the right of straight up."""
        o = what or self.red
        o.hide_render, o.location, o.rotation_euler = False, (x, y, z), (0, math.radians(roll), 0)

    def by_hand(self, name, side, x, z, y, **q):
        """Shows the small you so that one hand is exactly at (x, z). Gives back where the other hand is."""
        a, b = hand(ME[name][0], side), hand(ME[name][0], 'L' if side == 'R' else 'R')
        self.who['me'].show(name, x - a[0], z - a[1], y, **q)
        return x - a[0] + b[0], z - a[1] + b[1]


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
def tiles(w, h, seed=3, high=None):
    """White tiles below, mint above, and somebody has stopped cleaning at the height they can reach."""
    s = Skin(w, h, seed)
    x, y, line = s.x, s.y, h - N(high) if high else int(h * .56)
    s.tone(np.clip(.58 + (s.blotch(40, 4) - .5) * .30 + (s.blotch(6, 5) - .5) * .12 - .10 * (y / h), 0, 1), pal('33564f', '4f7a70', '76a294', 'a2c8b6'), .5)
    row = (y - line) // 21
    gap = ((y - line) % 21 < 1) | ((x + 10 * (row % 2)) % 21 < 1)
    one = (s.blotch(21, 3) - .5) * .20
    s.tone(np.clip(.80 + one - .5 * gap + .16 * ((y - line) % 21 == 1) - .22 * (y - line) / h + (s.blotch(5, 6) - .5) * .10, 0, 1), pal('5c6e6c', '92a8a2', 'c4d4cc', 'ecf4ea'), .4, y > line)
    s.tone(np.clip(.8 - (y - line + 8) / 14, 0, 1), TEAL, .3, (y > line - 8) & (y <= line))
    s.rough[y > line] = .25
    return s


def lino(w, h):
    """Clinic floor: big squares, two greens, a little worn where the chair turns."""
    s = Skin(w, h, 5)
    a, b = s.x // 46, s.y // 34
    v = .62 - .30 * ((a + b) % 2) + (s.blotch(18, 3) - .5) * .30 - .30 * ((s.x % 46 < 1) | (s.y % 34 < 1))
    s.tone(np.clip(v, 0, 1), pal('1e3c3c', '34605c', '5c8c80', '94b8a4', 'c4dcc4'), .4)
    return s


def blinds(w=110, h=120):
    """The street outside, in stripes."""
    s = Skin(w, h, 4)
    x, y = s.x, s.y
    fr = (x < 6) | (x > w - 7) | (y < 7) | (y > h - 7)
    slat = (y % 9 < 6)
    s.tone(np.clip(.95 - (y % 9) / 8 + (s.blotch(20, 3) - .5) * .2, 0, 1), pal('6a7a70', 'a8b8a8', 'dce8d4', 'ffffee'), .3, slat)
    s.tone(np.clip(.4 + (s.blotch(16, 3) - .5) * .8, 0, 1), pal('e8a65e', 'ffd08a', 'fff0c4'), .3, ~slat)
    s.glow[~slat] = .55
    s.glow[slat] = .04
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
    s.tone(np.clip(.34 + .22 * np.cos(R * .8), 0, 1), METAL[:3], .3, inner)
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        q = np.hypot(x - 22 * math.cos(a), y - 21 * math.sin(a)) < 8.0
        s.c[q], s.glow[q] = pal('fff6dc')[0], 1.9
    q = R < 6
    s.c[q], s.glow[q] = pal('fff0c8')[0], 1.2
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


def armrest(w=74, h=22):
    """On your side of the chair. You hold on to it."""
    s = Skin(w, h, 6)
    x, y = s.x, s.y
    pad = (np.hypot(np.maximum(abs(x - w / 2 + .5) - 28, 0), y - 6) < 5.5)
    post = (abs(x - 24) < 3) & (y > 8) | (abs(x - 50) < 3) & (y > 8)
    s.a = pad | post
    s.tone(np.clip(.8 - y / 40, 0, 1), METAL, .3, post)
    s.tone(np.clip(.9 - y / 14 + (s.blotch(5, 3) - .5) * .2, 0, 1), pal('0f3a40', '1c6468', '379694', '74c8bc'), .3, pad)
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
        W += [put('blinds', blinds(), -1.12, 2.30, .10, .06), put('xray', xray(), 1.06, 2.28, .72, .08)]
        W.append(put('poster', plate_(['BRUSH TWICE.', 'THEY', 'COMPLAIN.'], 'c8402e', 'fff0d0', w=104, size=15), -.58, 2.32, 1.97, .02, pixel=.0078))
        W.append(put('tank', tank(), 1.34, 1.9, -.18, .30))
        W.append(put('shelf', planks(N(1.3), 12, WOOD, 40, 5), 1.34, 1.92, -.32, .34))
        self.tray = put('tray', tray_things(), -.62, .86, -.22, .22, pixel=.0085)
        self.trayarm = put('trayarm', planks(9, 70, METAL, 9, 5), -.62, .90, -1.0, .05)
        # --- the lamp on its arm
        self.top = bpy.data.objects.new('top', None)
        bpy.context.scene.collection.objects.link(self.top)
        self.top.location = (.42, .98, 2.05)
        for n, s, x, y, z, th, px in (('arm', planks(9, N(1.0), pal('5c706c', '98aca4', 'd4e2da'), 60, 5), 0, .06, -1.0, .06, P), ('head', lamp_head(), 0, 0, -1.42, .14, .0065)):
            put(n, s, x, y, z, th, pixel=px).parent = self.top
        v, u = np.mgrid[0:120, 0:120] / 120.
        g = np.clip(1 - np.hypot(u - .5, v - .5) * 2, 0, 1) ** 2.0
        self.halo = shine('halo', g[..., None] * np.array((1, .94, .78)), (0, -.10, -1.11), (1.3, 1.3), .75, steps=0)
        self.halo.parent = self.top
        k = 3
        things = {'mirror': tool('d_mirror', small_mirror(k), (26 * k, 61 * k), .0050 / k), 'plain': tool('d_plain', small_mirror(k, False), (26 * k, 61 * k), .0050 / k), 'bent': tool('d_bent', bent(k), (22 * k, 46 * k), .0050 / k), 'glass': tool('d_glass', glass(k), (10 * k, 19 * k), .0062 / k),
                  **{f'drill{i}': tool(f'd_drill{i}', drill(k, i), (22 * k, 46 * k), .0050 / k) for i in range(3)}}
        self.big = Masked(name='doc3d', **PEOPLE['doc'], lower=False, things=things)
        self.me = self.hand()
        for o in (*self.big.objects(), *self.me.objects()):
            self.only.objects.link(o)
        self.lamp('ceil', (-1.0, -.4, 2.6), (0, 1.6, .4), 1.2, 42, (.94, 1, .92))
        self.lamp('back', (-1.1, 2.0, 1.2), (.1, .5, .3), .5, 26, (1, .80, .52))
        self.lamp('lampe', (.3, .55, .95), None, .12, 0, (1, .94, .80))
        self.lamp('tank', (1.34, 1.5, .1), None, .1, 5, (.4, .8, 1))
        self.lamp('fill', (-.5, -.5, .4), (.0, .6, .35), .6, 7, (.86, .96, 1), True)
        self.rims(warm=(1, .84, .60), cold=(.62, .90, 1), face=5, tone=(1, .96, .88))

    def doctor(self, t, face, x=.04, y=.78, z=-1.02, lean=24, nod=14, tilt=0, yaw=0, look=0, R=None, L=None, held=None, lc='rest', points=(-.10, -.35, 1.), palm=(.9, -.42, 0)):
        """The dentist bends over you. R, L: where the hands are in the room, or arm(...). held: what is in which hand."""
        self.big.look_like(**{**face, 'mask': 1.})
        breath = .004 * math.sin(pace.now(t) * 1.7)
        p = stand(1, yaw=yaw, lean=lean, nod=nod + breath * 90, tilt=tilt, look=look, rc=[.45, .82, .86, .9, .95], lc=lc)
        at = (x, y, z + breath)
        tall, a = self.big.body['tall'], math.radians(-yaw)

        def inside(q):                                          # a place in the room, seen from the body
            u, v, w = (q[0] - at[0]) / tall, (q[1] - at[1]) / tall, (q[2] - at[2]) / tall
            return u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a), w
        for side, q in (('R', R or arm(20, 8, 70, 14, 0)), ('L', L or arm(10, 12, 50, 14))):
            if len(q) == 3:
                m = 1 if side == 'R' else -1
                p = pose(p, **{side: inside(q)})
                p.setdefault('elbows', {})[side] = (-.55 * m, .25, -1)
                p.setdefault('points', {})[side] = (points[0] * m, *points[1:])
                p.setdefault('palms', {})[side] = (palm[0] * m, *palm[1:])
            else:
                p = pose(p, **{side: q})
        if held:
            p['held'] = {n: (side, (0, -.004, 0), -yaw, 0) for n, side in held.items()}
        self.big.pose(**{**p, 'at': at})
        for o in self.big.parts.values():
            o.o.hide_render = False

    def base(self, t, on=1., swing=0.):
        T_ = pace.now(t)
        for o in self.me.objects():
            o.hide_render = True
        self.top.rotation_euler = (0, math.radians(swing + .5 * math.sin(T_ * 1.3)), 0)
        power(self.halo, .30 * on)
        self.lamps['lampe'][0].data.energy = 13 * on
        return T_

    # ---- 1 ----
    def open_(self, t):
        """A lamp, a mask, two words."""
        on = 0 if t < .16 else .5 if t < .22 else .1 if t < .27 else 1
        self.base(t, on, swing=lerp(t, (0, .8, 1.3), (-24, 3, 0)))
        h = step(t)
        come, bring = grow(h, .60, 1.25), grow(h, 2.35, 3.05)
        face = F('strict' if h < 2.3 else 'calm')
        self.doctor(t, face, x=.75 - .69 * come, lean=10 + 16 * come + 2 * bring, nod=6 + 10 * come + 3 * math.sin(h * 9) * (1.45 < h < 2.35), tilt=-9 + 9 * come + 5 * grow(h, 1.45, 1.65) * (1 - bring), yaw=26 - 24 * come,
                    R=(.45 - .69 * come + .06 * bring, .46 - .06 * bring, -.20 + .20 * bring), held={'plain': 'R'})
        self.follow(.1, .7)
        p = SM(t / 3.2)
        self.look((-.02, -.62 + .10 * p, .20), (.03 - .02 * p, 1.0, .46 + .03 * p), 27 + 3 * p, 5.0, roll=1.4 * math.sin(t * .9), focus=lerp(t, (0, .6, 1.2), (1.9, 1.5, 1.26)), shake=.004, t=t)

    # ---- 2 ----
    def lives(self, t):
        """He looks into the little mirror. Somebody has a light on. He looks again. Then he makes sure that nobody is listening."""
        self.base(t)
        h = step(t)
        near, back = grow(h, .10, .55), grow(h, 1.32, 1.68)
        side = -34 * grow(h, 1.50, 1.65) + 62 * grow(h, 1.76, 1.92) - 28 * grow(h, 2.02, 2.16)       # left, right, you
        low = grow(h, 2.00, 2.35)
        f = 'confused' if h < .85 else 'shock' if h < 1.5 else 'suspicious' if h < 2.1 else 'scared'
        jit = .007 * near * (1 - low) * (h > .95)               # the mirror starts to shake
        self.doctor(t, F(f), x=.06, lean=26 + 3 * near - 8 * back + 13 * low, nod=16 + 8 * near - 12 * back + 9 * low, tilt=-6 * near + 6 * back, look=side,
                    R=(-.18 + .125 * near - .15 * back + jit * math.sin(h * 77), .40 - .32 * near + .28 * back, .0 - .075 * near + .03 * back - .04 * low + jit * math.cos(h * 61)),
                    L=arm(10 + 40 * low, 10, 50 + 70 * low, 14 + 14 * low), held={'mirror' if near > .55 and back < .55 else 'plain': 'R'})
        self.follow(.1, .7)
        q = SM((t - .15) / .5) * (1 - SM((t - 1.30) / .40))
        self.look((-.02, -.50 + .03 * q, .20), (.01 - .05 * q, 1.0, .47 - .08 * q), 30 + 5 * q + 3 * low, 4.5, roll=1.2 * math.sin(t * .9 + 2), focus=lerp(t, (0, .3, .85, 1.1, 1.4, 1.75), (1.0, .57, .57, 1.06, 1.08, 1.2)), t=t)

    # ---- 4 ----
    def tickle(self, t):
        """It will not tickle."""
        self.base(t)
        h = step(t)
        up, down = grow(h, .08, .45), grow(h, 1.45, 2.05)
        runs = t > .35
        b = .0035 * runs
        self.doctor(t, F('calm' if h < .5 else 'kind'), x=.05, lean=22 + 8 * down, nod=12 + 6 * down, tilt=7 * up,
                    R=(-.26 + .06 * up + .05 * down + b * math.sin(t * 150), .46 - .02 * up - .26 * down, -.22 + .20 * up - .20 * down + b * math.cos(t * 131)), held={f'drill{int(t * 24) % 3 if runs else 0}': 'R'})
        self.follow(.1, .7)
        self.look((-.02, -.55, .20), (.02, 1.0, .46 - .07 * down), 29 + 4 * down, 5.0, roll=1.2 * math.sin(t * .9 + 4), focus=lerp(t, (0, 1.3, 2.0), (1.12, 1.10, .90)), shake=.002 + .003 * down, t=t)

    # ---- 8 ----
    def rinse(self, t):
        """One eye twitches. He is a professional."""
        self.base(t)
        h = step(t)
        swap = grow(h, .60, 1.0)
        tic = .25 < h < .36 or .46 < h < .55
        f = F('blank' if h < .8 else 'tired')
        if tic:
            f['eye'] = 'half'
        two = {'bent': 'R'}
        if h > .60:
            two['glass'] = 'L'
        self.doctor(t, f, x=.05, lean=20 + 4 * swap, nod=10 + 4 * swap, tilt=-5 * swap, look=12 * grow(h, .05, .2) * (1 - swap) * -1, R=(-.19 - .06 * swap, .44, .02 - .16 * swap), L=(.30 - .10 * swap, .50 - .12 * swap, -.42 + .46 * swap), held=two, lc=[.5, .62, .66, .7, .75])
        self.follow(.1, .7)
        p = SM(t / 2.4)
        self.look((-.02, -.55 + .05 * p, .20), (.02, 1.0, .45), 30 + 2 * p, 5.0, roll=1.2 * math.sin(t * .9 + 6), focus=1.08, t=t)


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
        put('wall', tiles(N(7.4), N(3.9), 3, 1.36), 0, 1.7, 0)
        put('ceiling', planks(N(7.4), N(.5), MINT, 60, 5), 0, 1.60, 3.72, .3)
        g = wet(slab('floor', lino(N(8), N(5.4)), (0, -3.8, -.02), .02, pixel=P, tile=.004))
        g.rotation_euler = (math.radians(-90), 0, 0)
        put('blinds', blinds(), -1.42, 1.62, 1.20, .06), put('xray', xray(), .62, 1.60, 1.90, .08, pixel=.0095)
        put('pulled', plate_(['PULLED TODAY:', '0'], 'e8dcc0', '2a4a4a', w=92, size=13), .62, 1.64, 2.74, .02, pixel=.0085)
        put('tank', tank(), 1.72, 1.32, .78, .34), put('cab', planks(N(1.3), N(.76), pal('4a6a62', '7a9e92', 'b0ccba', 'dcf0e0'), 31, 5), 1.72, 1.32, 0, .42)
        put('chair', chair(), SEAT_[0], .06, 0, .46, pixel=.0105)
        put('armrest', armrest(), SEAT_[0] + .02, -.36, .62, .07, pixel=.0105)
        self.tray = put('tray', tray_things(), -1.42, .50, .96, .30, pixel=.0085)
        put('trayleg', planks(7, N(.98), METAL, 9, 5), -1.42, .56, 0, .05)
        put('pot', self.pots, 2.42, .92, 0, .2)
        put('bin', plate_(['TEETH', 'ONLY'], '5a6a70', 'f0f4f0', w=40, size=11), 1.02, 1.22, 0, .3)
        self.top = bpy.data.objects.new('top2', None)
        bpy.context.scene.collection.objects.link(self.top)
        self.top.location = (-.72, .62, 3.25)
        put('arm', planks(7, N(.72), pal('5c706c', '98aca4', 'd4e2da'), 60, 5), 0, .06, -.72, .06).parent = self.top
        put('head', lamp_head(), 0, 0, -1.10, .20, pixel=.0060).parent = self.top
        v, u = np.mgrid[0:120, 0:120] / 120.
        g = np.clip(1 - np.hypot(u - .5, v - .5) * 2, 0, 1) ** 2.2
        self.halo = shine('halo', g[..., None] * np.array((1, .94, .78)), (0, -.12, -.84), (1.2, 1.2), .24, steps=0)
        self.halo.parent = self.top
        b = np.clip(1 - abs(u - .5) * 2 / (.22 + v * .78), 0, 1) ** .8 * (1 - v) ** 1.1
        self.cone = shine('cone', b[..., None] * np.array((1, .94, .78)), (-.72, .30, 1.72), (1.7, 1.3), .14, steps=0)
        self.tiny = shine('tiny', g[..., None] * np.array((1, .72, .34)), (0, 0, 0), (.30, .30), 0, steps=0)
        self.bits = Bits('confetti', 26, (1, .8, .4), 1.2)
        self.cup = tool('cup', glass(1), (10, 19), .0092)
        self.who = {k: Actor(self, k, q, pixel=P) for k, q in self.cast.items()}
        self.lamp('ceil', (-1.4, -2.6, 3.0), (0, .6, .9), 1.4, 110, (.94, 1, .92))
        self.lamp('lampe', (-.72, .25, 2.12), None, .10, 20, (1, .94, .80))
        self.lamp('window', (-1.42, 1.2, 1.9), (-.4, -.6, .6), .6, 30, (1, .80, .52))
        self.lamp('tank', (1.72, 1.0, 1.1), None, .1, 8, (.4, .8, 1))
        self.rims(warm=(1, .84, .60), cold=(.62, .90, 1), face=34, tone=(1, .96, .88))

    # ---- 10 ----
    def nothanks(self, t):
        """You would rather not rinse. From somewhere comes a very small cheer."""
        T_ = pace.now(t)
        a, h = DO['nothanks'], step(t)
        CHEER = 2.0
        self.top.rotation_euler = (0, math.radians(.8 * math.sin(T_ * 1.3)), 0)
        you, doc = a['you'].at(t, said('nothanks')), a['doc'].at(t)
        self.who['you'].show(you, SEAT_[0] + SEAT_[1], SEAT_[2], -.20)
        lean = grow(h, 2.45, 2.85)
        dx = .78 - .10 * lean
        self.who['doc'].show(doc, dx - DOC_X, .02, .70)
        g = hand(DOC[doc][0], 'R', {**folk.PLAIN, **PEOPLE['doc']['body']})
        self.cup.location, self.cup.rotation_euler = (dx - DOC_X + g[0], .68, .02 + g[1]), (0, math.radians(3 * math.sin(T_ * 2.3)), 0)
        k = (CHEER < t) * math.exp(-max(t - CHEER, 0) * .9)
        s = np.clip(t - CHEER, 0, None)
        mx, mz = chair_mouth(YOU[you][0])
        m = SEAT_[0] + SEAT_[1] + mx, SEAT_[2] + mz
        self.tiny.location = (m[0], -.32, m[1])
        power(self.tiny, .8 * k * (.8 + .2 * math.sin(t * 40)))
        r = np.random.default_rng(8).random((26, 4))
        live = (t > CHEER) * (s < .5 + r[:, 3])
        self.bits.put(np.stack([m[0] + .02 + (r[:, 0] * .5) * s ** .6, np.full(26, -.36), m[1] + (.24 + .30 * r[:, 1]) * s - .30 * s * s], 1), (.0045 + .003 * r[:, 2]) * live, (.0045 + .003 * r[:, 2]) * live)
        p, q = SM(t / 1.8), SM((t - 1.9) / 1.3)
        self.follow(-.1, -.5)
        self.look((-.08 + .10 * q, -5.7 + .4 * p + .5 * q, 1.35), (-.08 + .12 * q, .2, 1.28 + .10 * q), 45 + 3 * p + 3 * q, 5.0, focus=5.4 - .4 * p - .5 * q, t=t)


def sky_mouth(night, box, k):
    """The piece of night in the box, opened k: lips made of clouds, and a row of teeth above and below."""
    x0, y0, w, h = box
    s = Skin(w, h, 3)
    s.c[:], s.glow[:] = night.c[y0:y0 + h, x0:x0 + w], night.glow[y0:y0 + h, x0:x0 + w]
    x, y = (s.x - w / 2 + .5) / (w * .455), (s.y - h / 2) / (h * .40)
    round_ = np.clip(1 - x * x, 0, 1) ** .60
    up, low = -k * (round_ - .16 * np.exp(-(x / .16) ** 2)), k * round_ * .98
    inside = (abs(x) < 1) & (y > up) & (y < low)
    far = np.where(y < (up + low) / 2, up - y, y - low)          # how far into the lip
    wide = .19 * np.clip(1.05 - x * x, 0, 1) ** .5 * min(1, k * 3) + 1e-6
    lip = (abs(x) < 1.02) & ~inside & (far < wide)
    v = far / wide
    s.tone(np.clip(.22 + .78 * np.sin(np.clip(v, 0, 1) * math.pi) ** .8 + .10 * np.sin(x * 60) + (s.blotch(9, 4) - .5) * .3, 0, 1), pal('1c2348', '3a3a6c', '6a5a8c', 'a8809c', 'e8b89c'), .5, lip)
    s.glow[lip] = .45
    s.a = ~inside
    for edge, sign, n, long_ in ((up, 1, 11, .30), (low, -1, 13, .22)):
        u = (x + 1) * n / 2
        mid = abs(u % 1 - .5) * 2                                  # 0 in the middle of a tooth, 1 between two
        deep = (y - edge) * sign
        size = long_ * (1 - .30 * mid ** 4) * (.45 + .55 * round_)
        tooth_ = inside & (deep < size) & (mid < .94)
        s.a |= tooth_
        s.tone(np.clip(.30 + deep / long_ * .75 - .25 * (mid > .74) + (s.blotch(4, 6) - .5) * .2, 0, 1), pal('3c4470', '6a7098', 'a8a8b4', 'ddd4c8', 'fff4e0'), .4, tooth_)
        s.glow[tooth_] = .30
        gum = inside & (deep < size + .02) & (deep < .05 + .06 * mid ** 2)
        s.a |= gum
        s.tone(np.clip(.8 - deep * 6, 0, 1), GUM, .4, gum)
        s.glow[gum] = .25
        q = tooth_ & (mid < .34) & (abs(deep - long_ * .60) < .035)      # somebody lives there too
        s.c[q], s.glow[q] = pal('ffc85a')[0], 1.5
    return s


class Night(Street):
    """Number 9. The street from the very first film. Somebody lives in here too."""
    BIG, SHIFT = 34., V((-2.6, 3.9, 8.6))                          # the dentist, seen from a tooth

    def more(self):
        super().more()
        self.mine = cutouts.sprites(f'{FILM}_me', *CASTING['me'], P)
        self.wood_ = trees.pictures(4, 'olive')

    def __init__(self, w, h, spp):
        super().__init__(w, h, spp)
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., pixel=P: slab(n, s, (x, y, z), thick, turn, pixel=pixel)
        self.only = self.face.light_linking.receiver_collection
        self.me_ = Actor(self, 'me', self.mine, pixel=P)
        # --- what the first film needed and nobody may see tonight: the person behind the window, your hands, the family, the flat trees, the old sky
        self.gone = [*self.him.objects(), *self.me.objects(), *self.left.objects(), *self.kin.values(), *self.cast.values(), *self.fly.values()]
        self.gone += [o for o in self.s.collection.objects if o.name.split('.')[0] in ('tree', 'tree2', 'sky', 'door', 'broom')]
        # --- round trees, and the garden goes on behind the house
        first = trees.Tree('homeA', self.wood_, -4.3, 2.5, 'olive', ground=False)
        self.woods = [first, trees.Tree('homeB', None, 5.6, 2.3, 'olive', like=first, flip=True, ground=False)]
        g = wet(slab('ground2', street.ground(N(7), N(5.2)), (7.2, -3.2, -.024), .02, pixel=P, tile=.004))
        g.rotation_euler = (math.radians(-90), 0, 0)
        g = wet(slab('ground3', street.ground(N(15), N(5.4)), (1.5, -8.0, -.030), .02, pixel=P, tile=.004))
        g.rotation_euler = (math.radians(-90), 0, 0)
        put('fence2', street.fence(N(4.2), N(.92)), 5.8, 1.55, 0, .03)
        for i, (x, y, w_) in enumerate(((5.2, .84, 4.0), (6.2, -1.35, 7.))):
            put(f'grassR{i}', street.tufts(N(w_), N(.28), 40 + i, pal('0a1716', '10251f', '1a3a2c', '2f5c3f'), 1.2), x, y, -.02, .015)
        # --- your door is open, like the red one in the tooth
        put('homehall', hallway(N(.86), N(1.95), False), 1.75, .985, .14, .01)
        self.leaf = slab('homeleaf', street.door(N(.86), N(1.95)), (1.75 + .43, .93, .14), .05, pixel=P, left=N(.86))
        put('nine', plate_(['9'], '1c2c48', 'ffe2a0', w=26, size=22), 1.06, .95, 1.52, .04)
        # --- the sky. A piece of it can open
        px, night = .06, sky_()
        box = (100, 320, 400, 290)                                 # left, top, wide, high, in pixels
        x0, y0, w_, h_ = box
        z = -2.
        left = -.8 - night.w * px / 2
        moon = np.hypot(night.x - 452, night.y - 322)
        disc = moon < 17
        night.tone(np.clip(.95 - .30 * (night.blotch(7, 8) > .52) - .22 * (night.blotch(4, 5) > .62) - moon / 60, 0, 1), pal('5c6684', '98a0b0', 'd0ccb8', 'f4ead0'), .2, disc)
        night.glow[disc] = .62
        self.lids = [put(f'open{i}', sky_mouth(night, box, k), left + (x0 + w_ / 2) * px, 20, z + (night.h - y0 - h_) * px, .3, pixel=px) for i, k in enumerate(self.STEPS)]
        night.a[y0:y0 + h_, x0:x0 + w_] = False
        put('night', night, left + night.w * px / 2, 20, z, .02, pixel=px)
        self.mid = V((left + (x0 + w_ / 2) * px, 20, z + (night.h - y0 - h_ / 2) * px))
        # --- the same dentist, the same lamp, the same little mirror. Only you are smaller now
        self.big = Masked(name='giant', **PEOPLE['doc'], lower=False)
        self.top = bpy.data.objects.new('high', None)
        self.s.collection.objects.link(self.top)
        self.top.location, self.top.scale = self.SHIFT, (self.BIG,) * 3
        crew = bpy.data.collections.new('giant')
        room = Skin(300, 260, 5)
        room.tone(np.clip(.75 - .22 * np.hypot((room.x - 150) / 150, (room.y - 120) / 130) + (room.blotch(30, 3) - .5) * .3, 0, 1), pal('2a5c54', '4a8474', '78ac98', 'aed4c0', 'e4f6e4'), .5)
        room.glow[:] = .50
        put('surgery', room, self.mid.x, 46, -4, .05, pixel=.20)
        self.head = put('bighead', lamp_head(), self.mid.x - 5.2, 31., self.mid.z - 2.6, 1., pixel=.105)
        for o in self.big.objects():
            o.parent = self.top
            crew.objects.link(o)
        self.glass_ = tool('g_mirror', mirror_home(3), (26 * 3, 61 * 3), .0050 / 3)
        v, u = np.mgrid[0:120, 0:120] / 120.
        g = np.clip(1 - np.hypot(u - .5, v - .5) * 2, 0, 1) ** 2
        self.flood = shine('flood', g[..., None] * np.array((1, .95, .84)), (self.mid.x, 19, self.mid.z), (30, 26), 0, steps=0)
        b = np.clip(1 - abs(u - .5) * 2 / (.30 + v * .70), 0, 1) ** .8 * (1 - v) ** .7 * np.clip(v * 9, 0, 1)
        self.shaft = shine('shaft', b[..., None] * np.array((1, .95, .84)), (.2, 1.6, 3.4), (5.5, 8), 0, steps=0)
        self.high = lamp((.6, 4.6, 12.), (.4, -.4, .4), 2.4, 0, (1, .95, .82))
        self.front_ = lamp((-3.6, -4.2, 6.5), (-.2, 0, 1.0), 1.4, 0, (1, .95, .84))
        m = self.mid
        self.crew = [(lamp((m.x - 9, 21.5, m.z + 9), (m.x, 28, m.z), 9., 0, (1, .96, .88)), 13000), (lamp((m.x + 7, 21.5, m.z + 6), (m.x, 27, m.z), 4., 0, (.80, 1, .94)), 4600), (lamp((m.x + 3, 3, 9), (m.x, 27, m.z), 5., 0, (1, .90, .74)), 1500), (lamp((m.x - 6, -6, 16), (m.x - 3, 8, 12), 6., 0, (1, .96, .88)), 900)]
        for o, _ in self.crew:
            o.light_linking.receiver_collection = crew
        for mat in bpy.data.materials:
            mat.cycles.emission_sampling = 'NONE'

    # ---- 11 ----
    STEPS = (0., .03, .07, .13, .20, .28, .37, .47, .57, .67, .76, .84, .90, .95, .98, 1.)

    def giant(self, t):
        """You go outside for a moment. It is a nice, quiet night."""
        OUT, OPEN, COME = .30, 1.20, 2.75
        T_, h = pace.now(t), step(t)
        self.show(True)
        self.weather(T_)
        self.sky = None                                            # no rain tonight
        for o in self.gone:
            o.hide_render = True
        for q in self.woods:
            q.wind(T_)
        self.leaf.rotation_euler = (0, 0, math.radians(100))
        # --- out of the door, down the step, two steps into the garden. Then there is light where no light should be
        name = DO['giant']['me'].at(t)
        u, v = grow(h, OUT, 1.05), grow(h, 1.45, 2.35)
        self.me_.show(name, lerp(h, (0, 1.05, 1.45, 2.35), (1.72, 1.36, 1.36, .62)), .15 * (1 - grow(h, .45, .75)), lerp(h, (0, OUT, 1.05, 1.45, 2.35), (.86, .80, .16, .16, -.34)))
        k = SM((t - OPEN) / 1.9)
        i = int(np.argmin(np.abs(np.array(self.STEPS) - k)))
        for j, o in enumerate(self.lids):
            o.hide_render = i != j
        power(self.flood, .30 * k)
        power(self.shaft, .13 * k)
        # --- who is up there
        come = SM((t - COME) / 2.0)
        near = SM((t - COME + .6) / 2.6)
        eye = 'confused' if h < 3.7 else 'suspicious' if h < 5.35 else 'shock'
        hand_ = V((-.080, .055 + .02 * (1 - come), .235 + .34 * (1 - come) + .002 * math.sin(T_ * 1.3)))
        Room.doctor(self, t, F(eye), x=.125, y=.86 + .10 * (1 - near), z=-.96, lean=30 + 4 * near, nod=40 + 6 * near, tilt=-6 * near, look=-14 * come, R=tuple(hand_), points=(.05, -.8, -.6), palm=(.2, -.5, -1))
        up = Matrix.Translation(self.SHIFT) @ Matrix.Scale(self.BIG, 4)
        g = self.big.grip['R']
        self.glass_.matrix_world = up @ Matrix.Translation(V(g)) @ Matrix.Rotation(math.pi + math.radians(9 * (1 - come) + 1.2 * math.sin(T_ * .9)), 4, 'Y')
        for o in (*self.big.objects(), self.glass_, self.head):
            o.hide_render = k < .02
        self.high.data.energy, self.front_.data.energy = 2600 * k, 420 * k
        for o, e in self.crew:
            o.data.energy = e * k
        for o in (self.moon, self.back):
            o.data.energy *= 1 - .4 * k
        x, y = self.me_.out.location.x, self.me_.out.location.y
        self.edge.location, self.cold.location, self.face.location = (x + .46, y - .10, 1.25), (x - .50, y - .10, 1.45), (x - 1.2, y - 2.6, 2.2)
        # --- one move: from your slippers to all of it
        p, q, r = SM(t / 1.3), SM((t - 1.35) / 2.3), SM((t - 7.0) / .8)
        jolt = .025 * math.exp(-max(t - COME - 2.0, 0) * 5) * (t > COME + 2.0) + .012 * math.exp(-max(t - OPEN, 0) * 2) * (t > OPEN)
        at = V((1.30 - .25 * p - 1.55 * q, -4.3 + .3 * p - 4.2 * q, 1.35 - .55 * q))
        to = V((1.58 - .28 * p - 1.60 * q, .6, 1.22 - .04 * p + 3.35 * q + 1.0 * r))
        self.look(at + V((jolt * math.sin(t * 70), 0, jolt * math.cos(t * 57))), to, 46 - 18 * q + 10 * r, 4.5 + 6 * q, focus=5.0 + 4.2 * q)
        self.burst = .9 * SM((t - 7.35) / .40)                     # the lamp. And we are back at the start


# ---------- the film ----------
_act = lambda who, *beats: Act(CASTING[who][1], *beats)
def _all(*beats):
    """The neighbors, each with their own way from pose to pose."""
    return {k: _act(k, *beats) for k in CROWD}


DO = {
    'dive': dict(me=_act('me', (0, 'out'), (2.5, 'stroll*8', 1.1), (3.45, 'look', 5)), all=_all((0, 'stand'), (.42, 'look', 3), (1.9, 'stand', 7), (3.7, 'look', 6))),
    'shadow': dict(me=_act('me', (0, 'look'), (1.45, 'fear', 4)), all=_all((0, 'look'))),
    'wait_': dict(me=_act('me', (0, 'wait_'), (.92, 'take', 3), (1.333, 'runb*8', 2.1), (2.0, 'tug*8', 1.9), (2.5, 'coil', 3), (2.75, 'fly0', 2), (3.0, 'fly1', 4), (3.417, 'thrust', 2), (3.583, 'hang0', 2), (3.833, 'hang1', 4), (4.167, 'hang0', 4), (4.5, 'hang1', 4), (4.85, 'hangup', 5))),
    'bite': dict(me=_act('me', (0, 'hangup'), (.333, 'drop', 2), (.583, 'land', 2), (.833, 'in*8', 2.2), (2.6, 'peek', 0), (3.55, 'phew', 6))),
    'loom': dict(me=_act('me', (0, 'dryb')), all=_all((0, 'backs'), (.75, 'backs2', 4))),
    'stare': dict(me=_act('me', (0, 'dry'), (.70, 'under', 5)), all=_all((0, 'stare'))),
    'nothanks': dict(you=_act('you', (0, 'gape'), (.20, 'eye', 4), (.50, 'thanks_', 5), (1.90, 'pat', 9)), doc=_act('doc', (0, 'offer'), (.80, 'back', 5), (1.55, 'shrug', 6), (2.65, 'hear', 6))),
    'giant': dict(me=_act('me', (0, 'step0'), (.30, 'stroll*8', 1.0), (1.05, 'lit', 4), (1.45, 'back*8', 1.0), (2.35, 'awe', 5), (3.3, 'awe2', 6), (6.0, 'turn', 8)))}

T, SHOTS = [0], []                                                 # each shot and how long it lasts
for _long, _place, _what in ((3.2, Room, 'open_'), (4.0, Room, 'lives'), (4.4, Mouth, 'dive'), (2.2, Room, 'tickle'), (2.5, Mouth, 'shadow'), (5.4, Mouth, 'wait_'), (4.3, Mouth, 'bite'), (2.4, Room, 'rinse'), (1.7, Lips, 'loom'), (1.6, Mouth, 'stare'),
                             (3.8, Practice, 'nothanks'), (7.8, Night, 'giant')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), _place, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])
SHOTS = PACE.shots(SHOTS)

say = lambda shot, t, *a, **k: voice.say(AT[shot] + t, *a, **k)
LINES = PACE.lines([
    say('open_', 1.42, 'open', 'OPEN WIDE.', .20, 'near'),
    say('lives', 2.10, 'lives', 'SOMEBODY|LIVES IN THERE.', .20, 'near'),
    say('dive', .20, 'what', 'WHAT?', .20, 'near', db=2),
    say('tickle', .60, 'tickle', 'THIS MAY TICKLE.', .20, 'near'),
    say('wait_', .15, 'wait', 'WAIT!', .20, 'near'),
    say('rinse', 1.22, 'rinse', 'RINSE, PLEASE.', .20, 'near'),
    say('nothanks', .55, 'nothanks', 'NO, THANK YOU.', .20, 'near'),
    say('giant', 2.45, 'giant', 'SOMEBODY|LIVES IN THERE.', .20, 'near', db=2)])
NAMES = {q['name']: i for i, q in enumerate(LINES)}
ROOMS = {'Room': 'room', 'Practice': 'room', 'Mouth': 'mouth', 'Lips': 'mouth', 'Night': 'field'}


def cues():
    """Every sound and the moment it belongs to. A quiet room, a wet little street, and one drill."""
    from soundtrack import bed, cue
    at = lambda shot, t, name, *a, **k: cue(AT[shot] + t, name, *a, **k)
    b = lambda name, a, e, level: bed(AT[a], AT[e] if e else T[-1], name, level)
    out = [b('room', 'open_', 'dive', -40), b('wind', 'dive', 'tickle', -44), b('room', 'tickle', 'shadow', -42), b('wind', 'shadow', 'rinse', -44), b('room', 'rinse', 'loom', -40), b('wind', 'loom', 'nothanks', -46), b('room', 'nothanks', 'giant', -40), b('e_wind', 'giant', None, -42)]
    out += [at('open_', .15, 'e_switch_1', 'hit', -1, label='the lamp goes on'), at('open_', .32, 'e_creak', 'foley', -7, cut=.8, label='it swings over you'), at('open_', .80, 'cloth_1', 'foley', -6, label='somebody leans over you'), at('open_', 2.55, 'coin_1', 'foley', -9, cut=.35, label='the little mirror')]
    out += [at('lives', .30, 'cloth_1', 'foley', -9, cut=.3, label='the mirror comes near'), at('lives', .98, 'rattle_1', 'foley', -6, cut=.5, fade_out=.1, label='the mirror shakes'), at('lives', 1.52, 'cloth_1', 'foley', -9, cut=.3, label='a look to the left and to the right')]
    out += [at('dive', .32, 'e_boom', 'hit', -3, cut=1.2, fade_out=.4, label='your voice shakes the street'), at('dive', 1.10, 'e_flag', 'foley', -8, cut=.6, label='the washing'), at('dive', 2.05, 'hinge_1', 'foley', -1, cut=.6, label='a small door'), at('dive', 2.68, 'e_wet_2', 'foley', -4, label='slippers'), at('dive', 3.12, 'e_wet_5', 'foley', -5, label='slippers')]
    drill_ = lambda shot, a, long_, db, pitch: at(shot, a, 'buzz_2', 'foley', db, anchor='start', cut=long_, fade_in=.05, fade_out=.06, pitch=pitch, label='the drill')
    out += [at('tickle', .22, 'e_switch_2', 'foley', -3, label='a switch'), drill_('tickle', .35, 1.85, -7, 9)]
    out += [drill_('shadow', .05, 2.45, -6, 5), at('shadow', 1.42, 'gasps_1', 'foley', -4, cut=.8, label='everybody sees it'), at('shadow', 2.28, 'scrape_1', 'foley', -9, cut=.2, fade_out=.05, label='it touches the roof')]
    out += [drill_('wait_', .02, 4.2, -8, 5), *(at('wait_', q, f'run_{i + 1}', 'foley', d) for i, (q, d) in enumerate(((.22, -5), (.44, -7), (.66, -10)))), at('wait_', 1.10, 'clang_2', 'foley', -9, cut=.35, fade_out=.1, label='the umbrella comes out of the mug'),
            *(at('wait_', q, f'run_{i % 8 + 1}', 'foley', -4) for i, q in enumerate((1.40, 1.62, 1.84, 2.06))), at('wait_', 2.36, 'e_creak', 'foley', -8, cut=.4, fade_out=.1, pitch=4, label='the floss is pulled tight'), at('wait_', 3.10, 'whoosh_3', 'whoosh', 0, label='you swing over on the floss'),
            at('wait_', 3.58, 'clang_1', 'hit', 1, with_=[cue(.03, 'tear_1', 'foley', -5)], label='the umbrella goes into the drill'), at('wait_', 3.95, 'breaker_1', 'hit', -7, cut=.7, fade_out=.3, label='a few sparks'), at('wait_', 4.12, 'propstop_1', 'vehicle', -5, anchor='start', cut=.85, fade_out=.25, pitch=9, label='the drill gives up'),
            at('wait_', 5.02, 'e_creak', 'foley', -13, cut=.35, fade_out=.1, pitch=3, label='you hang there')]
    out += [at('bite', .14, 'e_boom', 'hit', -9, cut=.6, fade_out=.2, label='something moves above'), at('bite', .60, 'e_land', 'foley', -3, label='you land'), at('bite', .86, 'run_3', 'foley', -5), at('bite', 1.20, 'slam_3', 'hit', 2, with_=[cue(.04, 'crash_2', 'hit', -5)], label='you bite'), at('bite', 1.98, 'tile_3', 'foley', -5, label='a piece falls down'),
            at('bite', 2.40, 'bulb_1', 'foley', -2, label='one small lamp'), at('bite', 2.76, 'hinge_1', 'foley', -5, cut=.5, pitch=3, label='the small door'), at('bite', 3.60, 'sigh_1', 'foley', -9, cut=.6, label='still there')]
    out += [at('rinse', .28, 'e_creak', 'foley', -11, cut=.3, label='one eye twitches'), at('rinse', .84, 'e_wet_7', 'foley', -3, label='water in a glass')]
    out += [at('loom', .22, 'e_whoosh', 'whoosh', -7, pitch=-6, label='a glass as big as the weather'), at('loom', .95, 'e_wet_3', 'foley', -4, pitch=-5, label='the water moves'), at('stare', .62, 'e_wet_8', 'foley', -8, pitch=-5, label='the water moves')]
    out += [at('nothanks', .66, 'e_wet_4', 'foley', -9, label='water'), at('nothanks', 2.02, 'cheer_1', 'foley', -13, anchor='start', cut=1.5, fade_out=.4, pitch=10, label='a very small cheer')]
    out += [at('giant', .08, 'latch_1', 'foley', -4, label='your own door'), *(at('giant', q, n, 'foley', -6, label='slippers') for q, n in ((.42, 'e_wet_6'), (.80, 'e_wet_2'), (1.62, 'e_wet_5'), (2.04, 'e_wet_6'))), at('giant', 1.24, 'thunder', 'hit', -4, anchor='start', cut=1.6, fade_out=.7, pitch=-2, label='the sky opens'),
            at('giant', 3.60, 'e_whoosh', 'whoosh', -7, pitch=-6, label='something very big comes down'), at('giant', 4.76, 'coin_1', 'hit', -4, pitch=-12, label='it stops'), at('giant', T[-1] - AT['giant'] - .42, 'e_switch_1', 'hit', 0, label='the lamp goes on')]
    # what else you would hear if you stood there
    out += [bed(AT['bite'], AT['rinse'], 'fan', -50), at('open_', 1.9, 'clang_2', 'foley', -14, label='his tools'), at('lives', 2.6, 'sigh_2', 'voice', -12, label='he looks again'), at('lives', 3.3, 'rubber_1', 'foley', -11, label='his gloves'), at('dive', 1.45, 'body_3', 'foley', -10, label='the street shakes'),
            at('dive', 3.7, 'gasp_1', 'voice', -12, label='you see the sky'), at('tickle', 1.3, 'rubber_2', 'foley', -11, label='his glove'), at('shadow', .75, 'whoosh_low', 'whoosh', -3, label='something passes'), at('wait_', .9, 'dog_1', 'voice', -14, pan=.5, label='the neighbours have a dog'), at('wait_', 2.85, 'cloth_1', 'foley', -5, label='the umbrella opens'),
            at('bite', .35, 'screams_1', 'voice', -10, label='the whole street'), at('bite', 3.1, 'gulp_1', 'voice', -13, cut=.5, label='in the dark'), at('rinse', 1.6, 'e_wet_3', 'foley', -11, label='water'), at('loom', .1, 'gasps_3', 'voice', -12, label='the street looks up'), at('stare', .1, 'whoosh_low', 'whoosh', -8, label='closer'),
            at('nothanks', 2.3, 'claps_2', 'voice', -15, cut=1.1, fade_out=.3, pitch=6, label='very small hands'), at('giant', 5.2, 'dog_1', 'voice', -16, pan=.5, label='a dog'), at('giant', 6.3, 'gulp_1', 'voice', -13, cut=.5, label='you swallow')]
    return PACE.cues(out)


def music():
    """A dentist's radio that knows something."""
    from music import tune
    s = lambda shot, t: AT[shot] + t
    return [tune(s('open_', .12), s('dive', .28), 'upside', -2, end='cut', room='room'), tune(s('dive', 1.7), s('tickle', 2.1), 'upside', -3, at=8, fade=(.6, .3)),
            tune(s('shadow', .9), s('bite', .06), 'villain', 0, end='cut', fade=(1.2, .1), room='mouth'), tune(s('bite', 2.45), s('rinse', 2.3), 'upside', -6, at=16, fade=(.8, .5)),
            tune(s('loom', .2), s('stare', 1.5), 'villain', -1, at=6.67, end='cut', fade=(.5, .1)), tune(s('nothanks', 1.95), s('giant', .9), 'ready', -2, fade=(.1, .9)), tune(s('giant', 2.4), s('giant', 7.36), 'upside', -5, at=0, end='stop', fade=(1.2, .1))]
