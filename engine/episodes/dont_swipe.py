"""Don't swipe: in this town they only exist while somebody watches. The edge of the picture is the edge of their world."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np
from mathutils import Matrix

import company
import cutouts
import folk
import pace
import town
import townsfolk
import voice
from acting import Act, arm, pose, seated, sit, stand
from cars import Car
from company import F, Line, S, cycle, each, halo, hand, step
from five_minutes import BACK, Scarfed, horse
from five_minutes import PEOPLE as OF_THE_MARKET
from fire import Rocket, SkyWord
from floor_is_lava import CLIMB, KID, Crowned
from late_funeral import PEOPLE as OF_THE_FUNERAL
from late_funeral import book, wash
from late_funeral import CASTING as FUNERAL
from on_a_hook import PEOPLE as OF_THE_HOOK
from on_a_hook import OneShoe
from open_wide import PEOPLE as OF_THE_DENTIST
from pilot_break import PEOPLE as OF_THE_PLANE
from pilot_break import sandwich
from pixel import Skin, pal, slab
from ran_past import HOURS, aim, knitting, power
from stage import N, P, SM, Actor, Bits, Stage, shine, stones, wet
from town import BLACK_, GREY_, letters
from wrong_suitcase import case

FILM = os.path.basename(__file__)[:-3]
WHO, A = town.people(), np.array
FINE = P * .62
UP = 14.4                                                      # how high the street above hangs
said = lambda name, rest='press': voice.mouth(FILM, LINES[NAMES[name]], 0, rest)


# ---------- things ----------
def bread():
    """The last one."""
    s = Skin(46, 22, 3)
    x, y = (s.x - 22.5) / 22, (s.y - 11) / 9.5
    s.a = abs(x) ** 2.6 + abs(y) ** 2.2 < 1
    s.tone(np.clip(.95 - .42 * (y + 1) / 2 + (s.blotch(6, 3) - .5) * .4 - .15 * abs(x), 0, 1), pal('6a3410', 'a05c20', 'd08c3c', 'f0bc6c', 'ffe2a4'), .35)
    for k in (-.5, -.05, .4):                                  # cut before it was baked
        m = (abs(x - k + y * .22) < .085) & (y < .25) & (y > -.8)
        s.tone(np.clip(.9 - (y + .8) * .3, 0, 1), pal('d8a860', 'f4d8a0', 'fff0cc'), .3, m)
    return s


def list_():
    """Everybody has a mark. Breathing: 7."""
    s = Skin(30, 38, 3)
    s.tone(np.clip(.8 - s.y / 90, 0, 1), pal('4a2c14', '7a4a22', 'a06a34'), .3)
    q = (s.x > 2) & (s.x < 27) & (s.y > 5) & (s.y < 36)
    s.c[q] = pal('f0e6d0')[0]
    for i in range(6):
        s.c[q & (abs(s.y - 10 - 4.4 * i) < .6) & (s.x > 5) & (s.x < 22 - i % 3 * 3)] = pal('3a3a4a')[0]
    s.c[(abs(s.x - 14.5) < 5) & (s.y < 5)] = pal('c4ccd4')[0]
    return s


def swag():
    s = Skin(40, 46, 4)
    x, y = s.x - 19.5, s.y
    R = np.hypot(x / 19, (y - 29) / 16.5)
    s.a = (R < 1) | (abs(x) < 4 + abs(y - 10) * .5) & (y < 17) & (y > 1)
    s.tone(np.clip(.9 - R * .5 + (s.blotch(6, 3) - .5) * .4, 0, 1), pal('5a4a30', '8a7448', 'b89c68', 'dcc494'), .4)
    s.c[(abs(y - 13) < 1.6) & s.a] = pal('6a2c1c')[0]
    s.c[letters(s, '$', 20, 30, 20)] = pal('2a2018')[0]
    return s


def drill():
    s = Skin(34, 10, 3)
    s.a = (s.x < 20) & (abs(s.y - 5) < 3.4 - .06 * s.x) | (s.x >= 20) & (abs(s.y - 5) < 1.1)
    s.tone(np.clip(1 - s.y / 12, 0, 1), town.CHROME[1:], .3)
    s.c[(s.x > 6) & (s.x < 10) & s.a] = pal('58c0b0')[0]
    return s


def letter():
    s = Skin(22, 15, 2)
    s.tone(np.clip(.9 - s.y / 50, 0, 1), pal('c8bc9c', 'ece2c8', 'fff8e4'), .2)
    s.c[(abs(s.y - 7 + abs(s.x - 10.5) * .55 - 1) < .8) & (s.y < 9)] = pal('9a8c70')[0]
    s.c[np.hypot(s.x - 10.5, s.y - 8) < 2.2] = pal('b83028')[0]
    return s


def can():
    s = Skin(34, 26, 3)
    s.a = (s.x > 10) & (s.x < 28) & (s.y > 6) | (abs(s.y - 8 - (10 - s.x) * -.7) < 1.8) & (s.x <= 11) | (abs(np.hypot(s.x - 28, s.y - 14) - 5) < 1.1) & (s.x > 26)
    s.tone(np.clip(.95 - abs(s.x - 17) / 16, 0, 1), pal('1c4a3a', '2c7458', '48a47c', '80d0a8'), .3)
    return s


def thumb():
    """It belongs to whoever is watching. From in here you see the side that touches the glass."""
    w, h = 190, 330
    s = Skin(w, h, 7)
    x, y = (s.x - w / 2 + .5) / (w / 2), s.y
    top = 118.
    half = np.where(y < top, np.sqrt(np.clip(1 - (np.maximum(top - y, 0.) / top) ** 2.3, 0, 1)) * .97, .97 - .07 * np.exp(-((y - 205) / 26.) ** 2) + .02 * np.sin(y * .02))
    s.a = abs(x) < half
    v = .84 - .46 * (abs(x) / np.maximum(half, .05)) ** 4 - .20 * np.clip((y - 150) / 170, 0, 1) + .06 * np.exp(-(np.hypot(x / .5, (y - 262) / 40.)) ** 2) + (s.blotch(26, 4) - .5) * .10
    s.tone(np.clip(v, 0, 1), pal('4a2430', '7c4444', 'ac6e62', 'd09a84', 'e8bfa6', 'f8dcc8'), .25)
    # its lines: a loop in the middle, arches that follow the tip, flat ones above the crease
    X, Y = x * 95, y - 104
    loop = np.hypot(X + 5 + .16 * np.clip(Y, 0, 90), Y / (1.0 + .55 * (Y > 0))) + 2.4 * np.sin(np.arctan2(Y, X) * 2 + 1) + 5 * (s.blotch(22, 6) - .5)
    flat = (Y - 78) * 1.0 - 10 * (X / 95) ** 2
    k = np.clip((Y - 34) / 34, 0, 1) * np.clip(np.hypot(X / 95, 0) * 1.1 + (Y - 34) / 60, 0, 1)
    u = loop * (1 - k) + (62 + flat * .9) * k
    ridge = .5 + .5 * np.sin(u * 2 * math.pi / 5.2)
    fade = np.clip((half - abs(x)) * 5.5, 0, 1) * np.clip((196 - y) / 14, 0, 1) * np.clip(y / 14, 0, 1)
    s.c *= (1 - .17 * (ridge < .42) * fade)[..., None]
    for Yc, k in ((201, .58), (209, .72), (219, .66)):         # where it bends
        s.c[(abs(y - Yc - 6 * x ** 2 - 1.5 * np.sin(x * 9 + Yc)) < 1.2) & s.a & (abs(x) < half * .95)] *= k
    r = np.random.default_rng(5)
    for _ in range(26):                                        # the lower part only has small wrinkles
        X0, Y0, n = r.uniform(-.7, .7), r.uniform(232, 322), r.uniform(.05, .16)
        s.c[(abs(y - Y0 - 6 * (x - X0)) < .7) & (abs(x - X0) < n)] *= .86
    cut = (abs(x - .34 - (y - 150) * .006) < .012) & (y > 134) & (y < 166)      # an old cut. Whoever it is cooks
    s.c[cut] = pal('f4d4c4')[0]
    q = np.hypot((x + .02) / .74, (y - 98) / 80.)              # pressed flat: the blood goes out of it, with an edge
    s.c = s.c + (A((1., .93, .86)) - s.c) * (.26 * (q < 1) + .10 * (q < .82))[..., None]
    s.c[(abs(q - 1) < .016) & s.a] *= .80
    s.glow[:] = .20 + .14 * (q < 1)
    return s


def void(w, h, seed=3):
    """Where a house has been. Its shape is still there. Nothing else is."""
    s = Skin(w, h, seed)
    r = np.random.default_rng(seed)
    x, y = s.x, s.y
    lines = r.integers(0, 15, (h // 7 + 2, 2))
    side = lines[y // 7]                                       # the bricks next door stick out, each a bit differently
    top = N(.62) + (x // 15 % 3 == 1) * 6 + (x // 30 % 2) * 3
    s.a = (x > side[..., 0]) & (x < w - side[..., 1]) & (y > top)
    for k in (.22, .72):                                       # it had two chimneys
        s.a |= (abs(x - w * k) < 13) & (y > 8) & (y <= top + 12)
    s.c[:] = pal('030206')[0]
    s.rough[:] = 1
    return s


def soil(w, h, seed=3):
    """What is under a street: stones, a pipe that drips, somebody's boot, a bone, old coins. Then nothing."""
    s = Skin(w, h, seed)
    x, y = s.x, s.y
    edge = h - 16 - 12 * np.sin(x * .021 + seed) - 7 * np.sin(x * .067 + seed * 2) - 6 * (s.blotch(7, 5) - .5)
    s.a = y < edge
    v = .62 - .42 * y / h + (s.blotch(18, 4) - .5) * .42 + (s.blotch(5, 6) - .5) * .26
    s.tone(np.clip(v, 0, 1), pal('140c10', '2a1a18', '463022', '6a4a30', '8c6844'), .5)
    q = y < 13
    s.tone(np.clip(.7 + (s.blotch(6, 3) - .5) * .3 - .4 * (x % 24 < 2) - .3 * (y > 11), 0, 1), pal('2c2c38', '4a4a58', '6e6e7c', '9a9aa4'), .3, q)
    r = np.random.default_rng(seed)
    for _ in range(w // 16):                                   # stones
        X, Y, a, b = r.integers(6, w - 6), r.integers(20, h - 18), r.uniform(4, 11), r.uniform(3, 7)
        m = np.hypot((x - X) / a, (y - Y) / b) < 1
        s.tone(np.clip(.9 - (y - Y + b) / (2 * b) * .7, 0, 1), pal('3a3438', '5c545a', '867c80', 'b0a6a4'), .3, m & s.a)
    Y = int(h * .40)
    pipe = abs(y - Y) < 7
    s.tone(np.clip(1 - (y - Y + 7) / 15, 0, 1), pal('2c1a12', '6a3a20', 'a8643a', 'dc9c68'), .3, pipe & s.a)
    s.c[pipe & (x % 92 < 7) & s.a] *= .62
    for X, k in ((w * .23, 0), (w * .61, 1), (w * .84, 2)):
        Y2 = h * (.62, .66, .60)[k]
        if k == 0:                                             # a bone
            m = (abs(y - Y2 - (x - X) * .2) < 2.6) & (abs(x - X) < 15) | (np.hypot(abs(x - X) - 15, abs(y - Y2 - (x - X) * .2) - 2.6) < 3.4)
            s.tone(np.clip(.9 - (y - Y2) / 14, 0, 1), pal('a89878', 'd8ccaa', 'f4ecd4'), .3, m & s.a)
        elif k == 1:                                           # one red shoe
            m = (abs(x - X) < 13) & (abs(y - Y2 - 4) < 4) | (x > X - 13) & (x < X - 1) & (abs(y - Y2 + 4) < 8)
            s.tone(np.clip(.9 - (y - Y2 + 8) / 22, 0, 1), pal('5c1410', '9c2318', 'd43d24'), .3, m & s.a)
            s.c[(abs(x - X) < 14) & (abs(y - Y2 - 9) < 1.6) & s.a] = pal('e8e0d0')[0]
        else:                                                  # a pot of gold minutes
            m = (np.hypot((x - X) / 12, (y - Y2) / 10) < 1) & (y > Y2 - 5)
            s.tone(np.clip(.8 - abs(x - X) / 16, 0, 1), pal('3a2418', '6a4428', 'a07040'), .3, m & s.a)
            m = (np.hypot((x - X) / 10, (y - Y2 + 6) / 4) < 1)
            s.c[m & s.a], s.glow[m & s.a] = pal('ffc83c')[0], .9
    root = s.a & (abs(x - w * .42 - 16 * np.sin(y * .07)) < 2.4 - y / h * 2)
    s.c[root] = pal('7a5838')[0]
    return s


def aeroplane():
    """ALMOST AIR from the side, all of it."""
    w, h = 330, 128
    s = Skin(w, h, 5)
    x, y = s.x, s.y
    k = np.clip((x - 40) / 210., 0, 1)
    half = 27 * np.sqrt(np.clip(1 - ((x - 205) / 112) ** 4, 0, 1)) * (x >= 205) + (9 + 18 * k ** .7) * (x < 205)
    mid = 72 - 8 * (1 - k)
    hull = (abs(y - mid) < half) & (x > 14) & (x < 317)
    tail = (x > 8) & (x < 66) & (y < mid) & (y > 14 + (x - 10) * .95) & (x < 60)
    flap = (x > 6) & (x < 74) & (abs(y - 58) < 4)
    wing = (x > 150) & (x < 236) & (abs(y - 84 - (x - 150) * -.02) < 7)
    leg = (abs(x - 196) < 2) & (y > 92) & (y < 114) | (abs(x - 282) < 2) & (y > 88) & (y < 114)
    wheel = (np.hypot(x - 196, y - 114) < 9) | (np.hypot(x - 282, y - 114) < 7)
    s.a = hull | tail | flap | wing | leg | wheel
    white, red = pal('7a8494', 'a8b2bc', 'd4dadc', 'f4f4ec'), pal('5a1014', '94201e', 'c83a2c', 'f06a4c')
    s.tone(np.clip(1 - (y - mid + half) / (2 * np.maximum(half, 1)) * .75 + (s.blotch(12, 4) - .5) * .16, 0, 1), white, .3, hull)
    s.tone(np.clip(.8 - (y - mid) / 60, 0, 1), red, .3, hull & (y > mid + 4) & (y < mid + 13))
    s.tone(np.clip(.95 - y / 90 + (s.blotch(9, 5) - .5) * .2, 0, 1), red, .3, tail & ~hull)
    s.tone(np.clip(1 - (y - 54) / 9, 0, 1), red, .3, flap)
    s.tone(np.clip(1 - (y - 78) / 13, 0, 1), pal('5e6a7c', '97a4b2', 'ccd6dc', 'f6faf8'), .3, wing)
    for i in range(7):                                         # windows, and somebody behind most of them
        X = 104 + 20 * i
        m = (abs(x - X) < 6) & (abs(y - mid + 9) < 6.5) & (abs(x - X) + abs(y - mid + 9) < 10.5)
        s.c[m], s.glow[m] = pal('ffd88a')[0], .8
        if i % 3:
            q = m & (np.hypot(x - X, y - mid + 5) < 4)
            s.c[q], s.glow[q] = pal('3a2430')[0], 0
    m = (x > 262) & (x < 298) & (y > mid - 21) & (y < mid - 5) & (y > mid - 21 + (x - 280) * .55)      # where the pilot sits
    s.tone(np.clip(.9 - (y - 50) / 40, 0, 1), pal('31506c', '5c86a0', 'a8ccd8'), .3, m)
    q = m & (np.hypot(x - 276, y - mid + 12) < 5.4)
    s.c[q] = pal('e8b48a')[0]
    s.c[q & (y < mid - 14)] = pal('14213c')[0]
    s.c[letters(s, 'ALMOST AIR', 158, 78, 11)] = pal('fff8e4')[0]
    s.tone(np.clip(.8 - (y - 92) / 40, 0, 1), town.TYRE, .3, wheel)
    s.c[(np.hypot(x - 196, y - 114) < 3) | (np.hypot(x - 282, y - 114) < 2.4)] = pal('c8d0d4')[0]
    return s


def prop(k):
    s = Skin(9, 78, k)
    s.a = abs(s.x - 4) < (1.3 if k else 3.4) * (1 - ((s.y - 38.5) / 40) ** 2) + .4
    s.tone(np.clip(.7 - abs(s.x - 4) / 8, 0, 1), town.CHROME, .3)
    return s


def tip():
    """The top of the church, seen from as near as nobody wanted to see it."""
    w, h = N(2.2), N(3.1)
    s = Skin(w, h, 4)
    x, y = s.x - w / 2 + .5, s.y
    cone = abs(x) < (y - 46) * .40
    rod = (abs(x) < 2.2) & (y < 60)
    cross = (abs(y - 17) < 2) & (abs(x) < 13) | (np.hypot(x, y - 40) < 6.5)
    s.a = cone & (y > 46) | rod | cross
    row = (y // 9) % 2
    v = .66 - x / np.maximum((y - 46) * .40, 1) * .30 + (s.blotch(8, 3) - .5) * .3 - .35 * ((y % 9) == 0) - .3 * (((x + row * 7) % 14) < 1)
    s.tone(np.clip(v, 0, 1), pal('1e1a34', '34305a', '504a7e', '7a74a4', 'a8a2c8'), .4)
    g = rod | cross
    s.tone(np.clip(.8 - x / 14, 0, 1), pal('6a4a10', 'a87c20', 'e0b440', 'ffe08a'), .3, g & ~(cone & (y > 46)))
    return s


def ledge():
    """A stone ring round the top. Pigeons know it."""
    s = Skin(N(1.70), N(.24), 6)
    s.a = (s.y < 9) | (s.y < s.h - 5 * (s.x // 9 % 2)) & (abs(s.x - s.w / 2) < s.w / 2 - 7)
    v = .92 - .55 * s.y / s.h - .30 * (abs(s.y - 9) < 1) - .18 * ((s.x + 5) % 38 < 1) + (s.blotch(8, 3) - .5) * .34
    s.tone(np.clip(v, 0, 1), pal('2a2636', '4c465c', '787088', 'a8a0b0', 'd4ccd0'), .4)
    for X, n in ((22, 9), (61, 5), (118, 11)):                 # what pigeons leave, and moss
        s.c[(abs(s.x - X) < 2) & (s.y < n)] = pal('e8e6dc')[0]
        s.c[(np.hypot((s.x - X - 11) / 7, (s.y - 9) / 2.4) < 1)] = pal('4a6a3a')[0]
    return s


def smudges(w=300, h=520):
    """Somebody has touched this glass before."""
    r = np.random.default_rng(6)
    v, u = np.mgrid[0:h, 0:w].astype(float)
    out = np.zeros((h, w))
    for X, Y, a in ((62, 420, .4), (236, 396, -.3), (250, 440, -.2)):
        q = np.hypot((u - X) * 1.35, v - Y)
        ring = (np.hypot((u - X) * 1.25, (v - Y + 4)) % 3.4) < 1.3
        out = np.maximum(out, (q < 19) * ring * .55)
    for _ in range(60):                                        # dust
        X, Y = r.integers(0, w), r.integers(0, h)
        out[Y:Y + 1 + r.integers(2), X:X + 1 + r.integers(2)] = r.uniform(.3, .8)
    d = u * .55 + v
    out += .13 * ((abs(d - 330) < 34) | (abs(d - 388) < 9)) * np.clip(1 - abs(v - h * .45) / (h * .5), 0, 1)
    return out[..., None] * A((.72, .84, 1.))


class Blown(Scarfed):
    """When he runs, the scarf flies behind him."""
    def pose(self, **q):
        if not hasattr(self, 'hangs'):
            self.hangs = {k: self.fixed[k] for k in ('tail0', 'tail1')}
        for i, (x, long) in enumerate(((.050, .40), (.098, .30))):
            band = lambda y, z, w: [(x, y, z + w), (x - .022, y, z + w), (x - .022, y, z - w), (x, y, z - w)]
            fly = abs(q.get('yaw', 0)) > 60 and abs(q.get('lean', 0)) > 4
            self.fixed[f'tail{i}'] = A([band(.09 + long * j / 5.4, .02 - .008 * j - .03 * i + .018 * math.sin(j * 1.3 + i * 2 + q.get('hips', 0) * 40), .036) for j in range(7)]) if fly else self.hangs[f'tail{i}']
        super().pose(**q)


# ---------- people ----------
THINGS = {'gran': (('knit', knitting),), 'baker': (('bread', bread),), 'vicar': (('book', book),), 'examiner': (('list', list_),), 'red': (('swag', swag),), 'doc': (('drill', drill),),
          'pilot': (('bun', lambda: sandwich(1)),), 'postie': (('letter', letter),), 'gardener': (('can', can),)}
UPPER = 'builder', 'postie', 'nurse', 'lady', 'student', 'punk', 'grandpa', 'gardener'
BLACK = 'uncle', 'niece', 'cousin', 'tall', 'learner', 'examiner', 'boss', 'red', 'postie', 'nurse', 'baker', 'student', 'punk', 'grandpa', 'builder', 'lady', 'gran', 'gardener'
black = lambda k: {**OF_THE_FUNERAL[k]} if k in OF_THE_FUNERAL and k in ('uncle', 'niece', 'cousin', 'tall') else townsfolk.mourning(k)
def other(k, drop=(), **q):
    """Somebody you have not met yet, in black."""
    return {a: b for a, b in {**townsfolk.mourning(k), **q}.items() if a not in drop}


GINGER, WHITE, INK = pal('4a1808', '8a3410', 'c8581c', 'f08a3c', 'ffc080'), pal('6a6a78', '9a9aa8', 'c4c4ce', 'e4e4ea', 'fafaff'), pal('08080c', '14141c', '24242e', '3a3a48', '565666')
NEW = {'driver': {**OF_THE_FUNERAL['driver']}, 'trader': {**OF_THE_MARKET['trader']}, 'mum': other('lady', ('hat',), skin='fair', hair=GINGER, locks=folk.long_hair, body=dict(tall=1.0, wide=1.02, limb=1.)),
       'son': other('student', skin='warm', hair=GINGER, locks=folk.curly, body=dict(tall=.90, wide=.94, limb=.92)), 'aunt': other('nurse', skin='deep', hair=WHITE, locks=folk.curly, glasses=True, body=dict(tall=.94, wide=1.16, limb=1.08)),
       'clerk': other('postie', ('hat',), skin='fair', hair=INK, locks=folk.swept, glasses=True, body=dict(tall=1.02, wide=.92, limb=.92)), 'baron': other('grandpa', ('glasses',), skin='fair', hair=WHITE, locks=folk.swept, hat=dict(kind='bowler', colors=INK[:5]), body=dict(tall=1.04, wide=1.14, belly=.8, limb=1.06)),
       'twin': other('punk', skin='fair', hair=pal('3a0a24', '7a1c4c', 'c03c80', 'ec78b0', 'ffc0dc'), locks=folk.bob, body=dict(tall=.98, wide=.96, limb=.94)), 'wool': other('gardener', ('beard', 'glasses'), skin='fair', hair=GINGER, locks=folk.swept, hat=dict(kind='beanie', colors=INK[:4]), body=dict(tall=.98, wide=1.02, limb=1.)),
       'judge': other('learner', skin='fair', hair=GREY_, locks=folk.bun, glasses=True, body=dict(tall=.97, wide=1.04, limb=1.)), 'diver': other('red', skin='deep', hair=INK, locks=folk.bob, body=dict(tall=1.04, wide=1.08, limb=1.08)), 'granddad': other('builder', ('hat',), skin='warm', hair=WHITE, locks=folk.swept, beard=True, body=dict(tall=.95, wide=1.1, belly=.7, limb=1.04)),
       **{f'cop{i}': townsfolk.mourning(f'cop{i}') for i in (3, 4, 5, 6)}, 'baby': other('baker', ('hat',), skin='deep', hair=INK, locks=folk.bun, body=dict(tall=.96, wide=.98, limb=.96)), 'cook': other('boss', ('hat',), skin='fair', hair=GINGER, locks=folk.swept, beard=True, body=dict(tall=1.03, wide=1.2, belly=.9, limb=1.1))}
BLACK += tuple(NEW)
PEOPLE = {
    'you': S(), 'gran': WHO['gran'], 'chief': WHO['chief'], 'learner': WHO['learner'], 'examiner': WHO['examiner'], 'red': WHO['red'], 'cop2': WHO['cop2'], 'kid': KID,
    'baker': townsfolk.FOLK['baker'], 'vicar': OF_THE_FUNERAL['vicar'], 'pilot': OF_THE_PLANE['pilot'], 'doc': OF_THE_DENTIST['doc'], 'man': OF_THE_HOOK['man'], 'old': OF_THE_MARKET['old'],
    **{f'up_{k}': townsfolk.FOLK[k] for k in UPPER}, **{f'black_{k}': NEW[k] if k in NEW else black(k) for k in BLACK}}
THINGS |= {'up_postie': THINGS['postie'], 'up_gardener': THINGS['gardener']}
person = company.maker(PEOPLE, THINGS, {'kid': Crowned, 'man': OneShoe, 'old': Blown})
RUN = lambda ph, **q: pose(folk.run(ph), yaw=78, **q)
at_ = lambda thing, yaw, side='R', spot=(0, -.04, .0), tilt=0: {'held': {thing: (side, spot, tilt - yaw, 0)}}
_plain = person


def person(k):
    make = _plain(k)
    return cutouts.known(make, (make.wears, 'the scarf flies'), make.things) if k == 'old' else make


# --- when nobody watches they are switched off: everything hangs
OFF = lambda k=1, yaw=20: pose(stand(k, yaw=yaw, nod=30, lean=8, hips=.672, slope=6 * k, tilt=8 * k, side=2 * k, L=arm(8, 6, 8, 4), R=arm(10, 5, 10, 4)))
LOOKUP = lambda yaw=20, k=1: stand(k, yaw=yaw, lean=-9, nod=-34, L=arm(6, 14, 20, 10), R=arm(4, 14, 24, 10), lc='spread', rc='spread')
GRAB = lambda yaw=78: S(yaw=yaw, lean=2, nod=-4, look=-24, hips=.655, arms={'L': arm(88, -8, 70, 34, 20), 'R': arm(74, -8, 80, 40, 20)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.07, -.13, 0), 'R': (-.08, .15, 0)}, toes={'R': -14})
TADA = lambda k=1, yaw=8: stand(k, yaw=yaw, nod=-6, lean=-3, L=arm(128, 34, 26, 4, 0), R=arm(124, 36, 30, 4, 0), lc='spread', rc='spread')
PANT = lambda yaw=16: stand(1, yaw=yaw, lean=16, nod=2, hips=.665, L=arm(20, 8, 30, 10, 20), R=arm(18, 8, 34, 10, 20))
common = lambda k=1, yaw=20, f='calm': {
    'off': (OFF(k, yaw), F('calm', 'press')), **cycle('run', 8, lambda ph: RUN(ph), F('scared', 'press')), 'grab': (GRAB(), F('terror', 'scream')), 'up': (LOOKUP(yaw, k), F('shock', 'oo')), 'up2': (LOOKUP(-yaw, -k), F('shock', 'gasp')),
    'tada': (TADA(k), F('nervous', 'grin')), 'pant': (PANT(yaw), F('tired', 'gasp'))}
TIGHT = lambda ph: S(yaw=74, lean=2 + 3 * math.sin(ph * 6.28), nod=10, side=6 * math.sin(ph * 6.28), sway=(.02 * math.sin(ph * 6.28), 0), hips=.665, splay=2, arms={'L': arm(16, 84 + 12 * math.sin(ph * 6.28), 14, -4, 60), 'R': arm(8, 84 - 12 * math.sin(ph * 6.28), 14, -4, 60)},
                      curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.012, -.20 * math.cos(ph * 6.28), .06 * max(math.sin(ph * 6.28), 0)), 'R': (-.012, .20 * math.cos(ph * 6.28), .06 * max(-math.sin(ph * 6.28), 0))}, cloth=(.02, .03), hair=(.02, .02))
SPIRE = lambda yaw=30, **q: pose(S(yaw=yaw, lean=5, nod=-8, hips=.675, arms={'L': arm(70, -6, 76, 34, 20), 'R': arm(30, 20, 40, 10, 0)}, curl={'L': 'grip', 'R': 'rest'}, feet={'L': (.09, -.07, 0), 'R': (-.09, .06, 0)}, cloth=(.03, .05), hair=(.02, .03)), **q)
YOU = {
    **common(-1, 30), **each('town', stand(1, yaw=12, nod=0, tilt=3, L=arm(28, 24, 74, -30, -50), R=arm(6, 9, 22, 12), lc=.1), F('strict'), .7),
    **each('above', stand(-1, yaw=16, nod=-12, tilt=-3, L=arm(158, 14, 16, 0, 0), R=arm(6, 9, 22, 12), lc='point'), F('strict'), .7),
    **{f'shout{m}': (stand(1, yaw=6, lean=9, nod=-4, shrug=.03, L=arm(64, 30, 52, -10, 10), R=arm(66, 30, 48, -10, 10), lc='spread', rc='spread'), F('terror', v)) for m, v in (('_press', 'grit'), ('_ah', 'scream'), ('_ee', 'grit'), ('_oo', 'oo'))},
    'climb0': (CLIMB(0), F('effort')), 'climb1': (CLIMB(1), F('effort', 'grit')), 'still': (stand(1, yaw=16, nod=4, L=arm(3, 9, 16, 10), R=arm(3, 9, 16, 10), lc='fist', rc='fist'), F('strict')),
    'glance': (stand(1, yaw=30, nod=-26, look=4, L=arm(3, 9, 16, 10), R=arm(3, 9, 16, 10), lc='fist', rc='fist'), F('strict')),
    **cycle('tight', 8, TIGHT, F('scared', 'press')),
    'spire0': (SPIRE(50, lean=34, nod=-20, hips=.52, feet={'L': (.10, -.16, 0), 'R': (-.10, .10, 0)}), F('effort', 'grit')), 'spire': (SPIRE(40), F('tired', 'gasp')), 'spire2': (SPIRE(24, nod=-24, R=arm(128, 52, 22, 0, 0), rc='spread'), F('hopeful', 'oh')),
    'touch': (S(yaw=166, lean=6, nod=-22, hips=.69, arms={'L': arm(20, 10, 30, 10, 0), 'R': arm(150, 8, 10, 0, 0)}, curl={'L': 'rest', 'R': 'spread'}, feet={'L': (.07, -.04, 0), 'R': (-.07, .05, 0)}, cloth=(.01, .04), hair=(.01, .03)), F('calm')),
    **each('long', SPIRE(20, nod=-10, lean=2), {**F('kind'), 'eye': 'open'}, .5), 'gaze': (SPIRE(26, nod=-34, lean=-3), F('hopeful', 'oh'))}
knit_ = {'held': {'knit': ('LR', (0, -.04, -.76), -34, 0)}}
GRAN = {**common(1, 24), 'knit0': (pose(seated(top=.46, floor=0., tall=.90, yaw=34, nod=14, L=arm(26, 6, 84, 28, 40), R=arm(22, 6, 88, 32, 40), lc='fist', rc='fist'), **{'held': {'knit': ('LR', (0, -.04, -.66), -34, 0)}}), F('kind', 'smile')),
        'knit1': (pose(seated(top=.46, floor=0., tall=.90, yaw=34, nod=16, L=arm(30, 6, 80, 26, 40), R=arm(26, 6, 82, 28, 40), lc='fist', rc='fist'), **{'held': {'knit': ('LR', (0, -.04, -.66), -34, 0)}}), F('kind', 'smile')),
        **each('here', stand(1, yaw=30, nod=-20, lean=-2, tilt=4, L=arm(30, 6, 108, 40, 20), R=arm(26, 6, 104, 40, 20), lc='fist', rc='fist'), {**F('kind'), 'eye': 'open'}, .5)}
CHIEF = {**common(-1, 16), 'direct': (stand(1, yaw=20, nod=-4, L=arm(94, 40, 8, 0, 40), R=arm(60, 16, 122, 20, 20), lc=.05, rc='fist'), F('strict', 'oo')), 'direct2': (stand(-1, yaw=20, nod=-4, L=arm(150, 16, 20, 0, 20), R=arm(60, 16, 122, 20, 20), lc=.05, rc='fist'), F('strict', 'oo')),
         **{f'help{m}': (S(yaw=84, lean=2, nod=-24, look=-40, hips=.70, arms={'L': arm(168, -4, 8, 6, 0), 'R': arm(160, -4, 12, 6, 0)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.07, .10, .05), 'R': (-.07, -.08, .02)}, toes={'L': -40, 'R': -34}, cloth=(.05, 0), hair=(.03, 0)), F('terror', v))
            for m, v in (('_press', 'grit'), ('_ah', 'scream'), ('_ee', 'grit'), ('_oo', 'oo'))},
         'ball': (S(yaw=78, lean=62, nod=30, hips=.40, arms={'L': arm(66, 4, 96, 20, 20), 'R': arm(60, 4, 100, 20, 20)}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.08, -.24, .16), 'R': (-.08, -.20, .12)}, toes={'L': -10, 'R': -10}), F('shock', 'oh'))}
SEAT_ = .44
CHIN = lambda **q: seated(top=SEAT_, floor=0., tall=.68, yaw=10, **q)
KIDS = {**common(1, 12), 'lick': (stand(1, yaw=-20, nod=-4, L=arm(-10, 34, 78, 60), R=arm(-10, 34, 78, 60), lc='fist', rc='fist'), F('proud')),
        **each('seen', CHIN(lean=16, nod=4, tilt=10, L=arm(38, 4, 128, 30, 20), R=arm(16, 6, 58, 16, 50), lc='fist'), F('bored'), .45), **each('again', stand(1, yaw=8, nod=-10, lean=-2, L=arm(160, 22, 14, 0, 0), R=arm(156, 24, 18, 0, 0), lc='fist', rc='fist'), F('happy'), .9)}
BAKER = {**common(1, 20), 'show': (stand(1, yaw=14, nod=4, L=arm(40, 14, 66, 20, -60), R=arm(40, 14, 66, 20, -60), lc=.3, rc=.3, held={'bread': ('LR', (0, -.06, -.02), -14, 0)}), F('proud', 'smile')),
         'turn': (stand(-1, yaw=160, nod=-8, L=arm(40, 14, 66, 20, -60), R=arm(40, 14, 66, 20, -60), lc=.3, rc=.3, held={'bread': ('LR', (0, -.06, -.02), -160, 0)}), F('shock')),
         'gone': (stand(-1, yaw=16, nod=-2, slope=4, L=arm(40, 14, 66, 20, -60), R=arm(40, 14, 66, 20, -60), lc=.3, rc=.3, held={'bread': ('LR', (0, -.06, -.02), -16, 0)}), F('shock', 'press')),
         'gone2': (stand(1, yaw=16, nod=24, slope=5, tilt=7, L=arm(38, 12, 62, 20, -60), R=arm(38, 12, 62, 20, -60), lc=.3, rc=.3, held={'bread': ('LR', (0, -.06, -.02), -16, 0)}), F('sad', 'frown'))}
YAWN = {**common(-1, 22), 'wait': (stand(1, yaw=30, nod=6, L=arm(4, 8, 20, 12), R=arm(6, 8, 22, 12)), F('bored')),
        'yawn0': (stand(1, yaw=24, nod=-8, lean=-4, shrug=.02, L=arm(40, 30, 110, 10, 20), R=arm(36, 30, 116, 10, 20), lc='fist', rc='fist'), {**F('tired', 'ah'), 'eye': 'half'}),
        'yawn1': (stand(-1, yaw=20, nod=-24, lean=-9, shrug=.03, L=arm(136, 42, 40, 10, 20), R=arm(130, 40, 48, 10, 20), lc='fist', rc='fist'), {**F('tired', 'scream'), 'eye': 'shut'}),
        'oops': (stand(1, yaw=30, nod=-2, shrug=.04, L=arm(66, 6, 122, 40, 20), R=arm(10, 14, 30, 10), lc='rest', rc='spread'), F('terror', 'press')), 'oops2': (stand(-1, yaw=60, look=20, nod=2, shrug=.045, L=arm(66, 6, 122, 40, 20), R=arm(62, 8, 120, 40, 20)), F('nervous', 'press'))}
own = lambda yaw, k, name, p, f: {**common(k, 16 if yaw > 0 else -16), name: (p, f)}
VICAR = own(-30, 1, 'read', stand(1, yaw=-30, nod=16, L=arm(22, 8, 72, 24, -60), R=arm(18, 5, 60, 40, 30), lc=.3, rc=.5, **at_('book', -30, 'L', (0, -.05, .015))), F('kind'))
PILOT = own(20, -1, 'eat', stand(-1, yaw=24, nod=6, L=arm(4, 9, 24, 12), R=arm(46, 8, 118, 28, 30), rc='grip', **at_('bun', 24, 'R', (0, -.04, -.02))), F('happy', 'press'))
DOC = own(20, 1, 'offer', stand(1, yaw=30, nod=2, L=arm(4, 10, 30, 14), R=arm(64, 8, 46, 6, 0), rc='grip', **at_('drill', 30, 'R', (.10, -.05, -.03), -8)), F('kind', 'grin'))
MAN = own(20, 1, 'wait', stand(1, yaw=30, look=-10, nod=0, L=arm(4, 9, 20, 12), R=arm(48, 12, 104, 40, 40), rc='fist'), F('nervous', 'smile'))
OLD = own(20, 1, 'hold', stand(1, yaw=36, nod=0, L=arm(62, 26, 40, 8, 20), R=arm(40, 14, 70, 14, 20)), F('happy', 'smile'))
EXAM = own(-20, 1, 'write', stand(1, yaw=-24, nod=18, L=arm(24, 6, 80, 24, -60), R=arm(38, 8, 84, 30, 20), lc=.3, rc='pinch', **at_('list', -24, 'L', (0, -.06, -.31))), F('strict', 'press'))
RED = {**common(1, 20), **{f'sneak{i}': (S(yaw=74, lean=16, nod=-6, look=(-30, -10)[i], hips=(.64, .655)[i], arms={'L': arm(-20, 10, 60, 10), 'R': arm(70, 18, 88, 10, 20)}, curl={'L': 'grip', 'R': 'spread'}, feet={'L': ((.07, -.24, .16), (.07, -.04, 0))[i], 'R': ((-.07, .08, 0), (-.07, .22, .04))[i]},
                                            toes={'L': (10, 0)[i], 'R': (0, -34)[i]}, held={'swag': ('L', (.02, .05, -.36), -74, 0)}), F('suspicious', 'press')) for i in (0, 1)}}
COP = own(20, 1, 'stand', stand(1, yaw=16, L=arm(4, 8, 8, 4), R=arm(70, 34, 128, 20, 20), nod=-2), F('strict', 'press'))
# --- the street above: whoever watched them left in the middle of this
mid = lambda ph, yaw=78, **q: pose(folk.walk(ph), yaw=yaw, **q)
FROZEN = {
    'builder': ((mid(.12, 76), F('calm')), (stand(1, yaw=20, L=arm(150, 24, 30, 0, 0), lc='spread'), F('happy'))),
    'postie': ((mid(.60, -72, R=arm(70, 8, 30, 6, 0), rc='pinch', **at_('letter', -72, 'R', (0, -.04, -.02))), F('calm', 'smile')), (stand(1, yaw=-24, nod=-4, R=arm(130, 20, 30, 6, 0), rc='pinch', **at_('letter', -24, 'R', (0, -.04, -.02))), F('happy'))),
    'nurse': ((mid(.36, 74), F('strict', 'press')), (stand(1, yaw=16, nod=16, L=arm(66, 4, 118, 40, 20), R=arm(60, 6, 122, 40, 20)), F('happy', 'smile'))),
    'lady': ((stand(1, yaw=14, nod=-6, tilt=4, L=arm(4, 9, 20, 10), R=arm(146, 26, 34, 6, 0), rc='spread'), F('kind', 'smile')), (stand(1, yaw=14, nod=-6, tilt=-4, L=arm(4, 9, 20, 10), R=arm(152, 44, 24, 6, 0), rc='spread'), F('happy', 'smile'))),
    'student': ((mid(.85, -76), F('happy')), (TADA(-1, -14), F('happy'))),
    'punk': ((mid(.10, 70, L=arm(60, 8, 116, 24, 20)), F('proud', 'smirk')), (stand(-1, yaw=22, L=arm(160, 20, 12, 0, 0), lc='fist', R=arm(-10, 30, 80, 60)), F('happy'))),
    'grandpa': ((mid(.40, -74), F('calm')), (stand(1, yaw=-20, nod=-8, R=arm(120, 26, 40, 6, 0), rc='spread'), F('happy', 'smile'))),
    'gardener': ((stand(1, yaw=40, lean=12, nod=16, R=arm(52, 8, 40, 8, 20), rc='grip', **at_('can', 40, 'R', (.05, -.04, -.20), 16)), F('calm', 'smile')), (stand(-1, yaw=20, nod=-4, R=arm(20, 14, 30, 8, 20), rc='grip', L=arm(146, 26, 30, 4, 0), lc='spread', **at_('can', 20, 'R', (.05, -.04, -.20), 0)), F('happy')))}
FROZEN = {f'up_{k}': {'stop': a, 'go': b, 'dark': (OFF(1 if i % 2 else -1, 24 if i % 3 else -24), F('calm', 'press'))} for i, (k, (a, b)) in enumerate(FROZEN.items())}
# --- fifty people in black, on each other's shoulders
CARRY = lambda k, yaw: S(yaw=yaw, lean=0, nod=-3, tilt=2 * k, hips=.684, sway=(.006 * k, 0), arms={'L': arm(64, 24, 122, -8, 20), 'R': arm(62, 24, 124, -8, 20)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.10, -.02, 0), 'R': (-.10, .02, 0)})
PILE = {'low': (CARRY(1, 6), F('effort', 'grit')), 'mid': (CARRY(-1, -6), F('nervous', 'grin')), 'top': (TADA(1, 4), F('joy', 'grin'))}
CASTING = {
    'you': (person('you'), YOU), 'gran': (person('gran'), GRAN), 'chief': (person('chief'), CHIEF), 'kid': (person('kid'), KIDS), 'baker': (person('baker'), BAKER), 'learner': (person('learner'), YAWN), 'vicar': (person('vicar'), VICAR),
    'pilot': (person('pilot'), PILOT), 'doc': (person('doc'), DOC), 'man': (person('man'), MAN), 'old': (person('old'), OLD), 'examiner': (person('examiner'), EXAM), 'red': (person('red'), RED), 'cop2': (person('cop2'), COP),
    **{k: (person(k), p) for k, p in FROZEN.items()}, **{f'black_{k}': (person(f'black_{k}'), {n: q for n, q in PILE.items() if n != 'top' or k == 'gran'}) for k in BLACK}}
HANG = {'L': arm(8, 10, 20, 10), 'R': arm(8, 10, 20, 10)}          # behind the glass stands one whole live body, arms and all
for _k in ('chief', 'man', 'examiner'):
    CASTING[_k][1]['back'] = LOOKUP(166), F('hopeful')
company.breathe(CASTING)
SEATED = {'gran': [(.46, 0., 34, ('knit',))], 'kid': [(SEAT_, 0., 10, ('seen_press', 'seen_ah', 'seen_ee', 'seen_oo'))]}
tall_of = lambda who: PEOPLE[who].get('body', {}).get('tall', 1.)
who = lambda k, *b: Act(CASTING[k][1], *b)


# ---------- the street, and the one above it ----------
HOUSES = dict(coats=(-9.6, -6.2), bank=(-6.2, -.8), masks=(-.8, 2.9), school=(2.9, 6.8), cakes=(6.8, 10.2), cases=(10.2, 14.), teeth=(14., 17.4), time=(17.4, 21.))
OVER = (-3.0, .8, 4.2, 7.8, 11.4)                              # where the houses of the street above begin
ROPE_ = pal('8a6a3c', 'd0b078', 'f8e8c0')
SPX, SPY, TIP = .95, 4.6, 10.55                                # the top of the church
POST = .78                                                     # the lamp post you climb
# who is where: in the dark, and where they belong. x, y, facing left, what they do there
PLACE = {
    'chief': ((1.2, -.2), (3.15, -.45), False, 'direct'), 'vicar': ((7.9, .7), (6.35, .30), False, 'read'), 'pilot': ((5.2, .9), (7.30, -.55), False, 'eat'), 'doc': ((2.3, .85), (.10, -.35), False, 'offer'),
    'man': ((-.9, -.7), (1.60, -.95), False, 'wait'), 'old': ((6.4, -.9), (8.30, -1.05), True, 'hold'), 'examiner': ((3.7, .95), (5.45, .45), True, 'write'), 'kid': ((6.9, -1.35), (5.75, -1.55), True, 'lick'), 'red': ((8.7, .45), (2.35, .55), True, 'sneak'),
    'baker': ((10.6, .55), (9.25, .60), False, 'gone'), 'learner': ((-1.7, .5), (-.75, .55), False, 'wait'), 'cop2': ((9.7, -.4), (9.95, .85), True, 'stand')}
ABOVE = {'builder': (.55, 1.55), 'postie': (2.05, 1.30), 'nurse': (3.15, 1.60), 'lady': (4.55, 1.22), 'student': (6.05, 1.62), 'punk': (7.15, 1.28), 'grandpa': (8.45, 1.55), 'gardener': (-.70, 1.35)}
OFFSTAGE = -90


def dimmed(objs, **q):
    """The same things with paint of their own, faded. For when nobody watches."""
    out = []
    for o in objs:
        k = o.copy()
        k.data = o.data.copy()
        bpy.context.scene.collection.objects.link(k)
        for i, m in enumerate(k.data.materials):
            m = k.data.materials[i] = m.copy()
            for n in ('color', 'more'):
                if n in m.node_tree.nodes:
                    m.node_tree.nodes[n].image = m.node_tree.nodes[n].image.copy()
        out.append(k)
    town.fade(out, **q)
    return out


def held_at(p, side, X, Z, roll, tall=1.):
    """Where somebody has to stand so that this hand is at (X, Z) while the whole body is turned by roll."""
    x, z = hand(p, side, tall)
    a = math.radians(roll)
    return X - x * math.cos(a) - z * math.sin(a), Z + x * math.sin(a) - z * math.cos(a)


class Street(town.Town):
    """Your street, and over it the next one. When somebody watches, the light is on."""
    air, colors, evening = HOURS['night'][5], ('0a0e24', '4c4a78', 'ffd8a0', .17), .5
    mood = 1.4, 1.2, .56
    SHOW = False                                               # the pyramid, the plane, the horse and the rest need a lot of room

    def more(self):
        super().more()
        names = [k for k in CASTING if self.SHOW or not k.startswith('black_')]
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', *CASTING[k], P) for k in names}
        self.fine = {k: cutouts.sprites(f'{FILM}_near_{k}', CASTING[k][0], {n: q for n, q in CASTING[k][1].items() if n.startswith(w)}, FINE, far=False)
                     for k, w in (('you', ('shout', 'spire', 'long', 'gaze', 'still', 'glance')), ('kid', ('seen',)), ('gran', ('here',)), ('baker', ('up',)))}

    def build(self):
        from ran_past import day
        self.street()
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., px=P: slab(n, s, (x, y, z), thick, turn, pixel=px)
        gone = 'bench', 'board1', 'board2', 'board3', 'bike', 'hydrant', 'news', 'plant'
        for o in bpy.data.objects:
            n = o.name.split('.')[0]
            if n in ('church', 'swarm', 'jet') or n in gone:
                o.hide_render = True
        self.stuff = [o for o in self.stuff if o.name.split('.')[0] not in gone]
        for o in self.front:
            o.location.z = OFFSTAGE
        self.trees[0].x = 5.35                                 # it stood in front of the bakery
        for o in bpy.data.objects:
            if o.name.startswith('treeA'):
                o.location.x -= 1.8
        for o in bpy.data.objects:                             # this one stood in front of the bakery, too
            if abs(o.location.x - 8.45) < .3 and 1.1 < o.location.y < 1.6 and o.name.split('.')[0] in ('post', 'halo'):
                o.location.x += 1.80
        self.lamps['post2'][0].location.x += 1.80
        self.sky_.hide_render = True
        sky = day('night')
        q = put('sky_night', sky, 4.5, 26.4, -8, .01, px=.055)
        q.scale = (1.9, 1, 2.35)
        self.night = [q]
        up = day('night')                                      # and on, for whoever looks straight up
        up.c[np.hypot(up.x - 420, up.y - 150) < 34], up.glow[np.hypot(up.x - 420, up.y - 150) < 34] = pal('121d4e')[0], .5
        up.c, up.glow = up.c[::-1].copy(), up.glow[::-1].copy()
        q = put('sky_more', up, 4.5, 26.4, -8 + 520 * .055 * 2.35 - .05, .01, px=.055)
        q.scale = (1.9, 1, 2.35)
        self.night.append(q)
        self.bench = put('bench_', self.cuts['bench'], 1.75, 1.98, 0, .34)
        # --- the church, near enough to climb
        put('church_', town.church(), SPX + 1.43, SPY, 0, .3, px=.026)
        put('tip', tip(), SPX, SPY - .06, TIP - 2.55, .34)
        put('ledge', ledge(), SPX, SPY - .52, TIP - 1.28 - N(.24) * P, .40)
        # --- signs only this street has
        put('rule1', town.aboard(['NO', 'YAWNING'], '3a1418', gold=(1,), w=78, size=17), 2.62, 1.62, 0, .05)
        put('rule2', town.signpost(['LOOK', 'ALIVE'], big='!', w=70, size=17, post=130), 5.02, 1.34, 0, .03)
        put('case_', case(1, eye=(.5, .6)), 1.22, -.98, 0, .20)
        # --- each house twice: with light, and without
        r = self.row.all
        self.house = {}
        for k, (a, b) in HOUSES.items():
            lit = [o for o in r if a - .01 <= o.location.x < b - .01]
            glow = [o for o in self.halos if a <= o.location.x < b and o.location.y > 1.7]
            if k in ('masks', 'school', 'cakes', 'cases', 'teeth', 'bank'):
                self.house[k] = lit, dimmed(lit, off=.05, grey=.35, dark=.80), glow
        near = [o for o in bpy.data.objects if o.name.split('.')[0] in ('post', 'beacon', 'phone', 'wanted', 'missing', 'hours', 'ac') and -8 < o.location.x < 18 and not o.hide_render]
        self.lit, self.unlit = near, dimmed(near, off=.03, grey=.25, dark=.85)
        self.shine = [o for o in self.halos if o.location.y <= 1.7]
        w = N(3.4 + 15 * P * 2)
        self.nothing = [put('nothing', void(w, N(6.75)), 8.5, 2.34, 0, .02)]
        f = void(w, N(.9), 5)                                  # the pavement in front of it has gone too, a little
        f.a = (f.y < f.h - 12 - 9 * f.blotch(9, 3)) & (f.x > 8 * f.blotch(6, 2)) & (f.x < w - 8 * f.blotch(6, 4))
        q = town.lay('nothing', f, 8.5, 1.98, .006)
        self.nothing.append(q)
        self.nothing.append(put('stump', self.stump(), 6.98, 2.20, 2.0, .06))
        # --- under us: the edge of the world
        self.edge = put('edge', soil(N(26), N(3.4), 3), 5, -5.24, -3.4, .10)
        self.below = put('below', self.dark(N(26) // 4, N(16) // 4), 5, -5.0, -16.2, .02, px=P * 4)
        # --- the street above
        o = town.Row(2.75)
        x = OVER[0]
        for i, (wide, floors, wall, frame, what, sign, stripes, seed, top) in enumerate((
                (3.8, 2, town.OLIVE, 'red', 'coats', 'GOODBYE HATS', ('e8e0cc', '8a3a2a'), 31, 'flat'), (3.4, 3, town.CLAY, 'plum', 'clocks', 'LAST NEWS', None, 37, 'roof'), (3.6, 2, town.SLATE, 'wood', 'masks', 'OLD JOKES', ('f0e6d0', '2a5a7a'), 41, 'flat'),
                (3.6, 2, town.RED, 'green', 'cases', 'LOST KEYS', ('f4ecd8', '6a7a2a'), 47, 'roof'), (3.6, 3, town.OLIVE, 'blue', 'teeth', 'PAST TENTS', None, 53, 'flat'))):
            a = len(o.all)
            x = o.house(x, wide, floors, wall, frame, what, sign, stripes, seed=seed, top=top)
            for q in o.all[a:]:
                q['house'] = i
        move = Matrix.Translation((0, 0, UP))
        for q in o.all:
            q.location.z += UP
        self.over = []
        for i in range(len(OVER)):
            lit = [q for q in o.all if q['house'] == i]
            glows = [self.halo(X + .06, y - .04, UP + z - .02, big, .32) for X, y, z, big in o.glow[2 * i:2 * i + 2]]
            self.over.append((lit, dimmed(lit, off=.03, grey=.55, dark=.85), glows))
        g = town.lay('ground_up', stones(N(20), N(2.4), pal('1c1c28', '30303e', '4a4a5a', '6c6c7c', '9494a2'), 26, 9), 6.0, .52, UP - .004)
        self.edge2 = put('edge2', soil(N(20), N(1.42), 8), 6.0, .50, UP - 1.42, 2.4)
        self.floor_up = g
        first = slab('post_up', town.burning(self.cuts['post']), (1.35, .95, UP), .05, pixel=P)
        posts = [first] + town.again([first], (6.2, 0, 0))
        self.posts_up = posts, dimmed(posts, off=.02, grey=.5, dark=.85), [self.halo(q.location.x + .06, .88, UP + 2.90, 1.9, .42) for q in posts]
        # --- people
        self.who = {k: Actor(self, k, self.cast[k], pixel=P) for k in self.cast if not k.startswith('black_')}
        self.near_ = {k: Actor(self, f'near_{k}', self.fine[k], pixel=FINE) for k in self.fine}
        # --- what only turns up later
        self.thumb = put('thumb', thumb(), 0, 14, OFFSTAGE, .6, px=.052)
        self.mist2 = company.halo(self, 0, 14.4, OFFSTAGE, 16, .16, (1, .84, .70))
        self.line_ = Line('washing', company.rope(9., 3, ROPE_), .035)
        self.wash = []
        for i in range(6):
            s = wash(('shirt', 'socks', 'sheet', 'pants', 'dress', 'shirt')[i], 3 + i * 5)
            pin = bpy.data.objects.new('pin', None)
            bpy.context.scene.collection.objects.link(pin)
            c = put('wash', s, 0, 0, -s.h * P, .02)
            c.parent = pin
            self.wash.append((pin, c))
        self.crate = put('crate_', self.cuts['crate'], 4.40, -4.35, OFFSTAGE, .36)
        self.crumbs = self.scraps('crumbs', 80, (.40, .30, .22), (0, 0, 0), (2.4, .05, .1), ((1.0, .5, .5), (0, -.6, .4)), big=5, g=3.4, drag=.5)
        self.dust = self.scraps('dust', 90, (.50, .44, .42), (8.5, 2.1, 1.6), (1.1, .1, 1.2), ((.6, .3, .6), (0, -1.2, .2)), big=3, g=.9, drag=2.2, seed=4)
        self.car = Car('cherry', 'cherry')
        self.car.put(0, 0, OFFSTAGE)
        # --- light
        self.rims(warm=(1, .74, .44), cold=(.52, .66, 1), face=92, tone=(1, .90, .78))
        self.lamp('up_sky', (4.6, -5.5, UP + 5.5), (4.6, 1.5, UP + .8), 2.4, 1100, (.42, .56, 1))
        self.lamp('under', (4.4, -9.5, -1.5), (4.4, -5.2, -2.6), 2.0, 1, (.46, .58, 1))
        for i, q in enumerate(posts):
            self.lamp(f'up_post{i}', (q.location.x + .05, .70, UP + 2.90), None, .06, 46, self.WARM)
        for i, X in enumerate(OVER):
            self.lamp(f'up_shop{i}', (X + 1.7, 2.45, UP + 1.5), (X + 1.7, -.4, UP), .9, 70, (1, .68, .34))
        self.lamp('you_', (0, 0, 5), (0, 1, 5), .7, 1, (.86, .90, 1), people=True)
        self.lamp('screen', (4.4, -8.5, 7.0), (4.4, 0, 1.0), 3.0, 1, (.80, .88, 1))      # the light that comes on when somebody looks
        if self.SHOW:
            self.extra(put)

    def dark(self, w, h, c=('020206', '04050c', '080a16')):
        s = Skin(w, h, 3)
        s.tone(np.clip((s.blotch(30, 3) - .5) * .5 + .5, 0, 1), pal(*c), .3)
        s.rough[:] = 1
        return s

    def stump(self):
        """What is left of the sign."""
        s = Skin(N(.95), 30, 3)
        s.a = s.x < s.w - 6 - 5 * (s.y // 6 % 3)
        s.tone(np.clip(.8 - s.y / 50, 0, 1), town.FRAME['wood'][:3], .3)
        s.c[letters(s, 'FUN', 40, 15, 22)] = pal('ffe9a4')[0]
        return s

    def extra(self, put):
        pass

    # ---- light: 0 nobody is there, 1 somebody watches ----
    def light(self, t, x, own=1., over=(), keep=None, lost=True, above=True):
        """own: this street. over: which houses above have light. keep: only these houses of ours still have it."""
        h = own > .5
        c, e, at, sc, se, _, _ = HOURS['night']
        sun, sky = self.lamps['sun'][0], self.lamps['sky'][0]
        sun.data.color, sun.data.energy, sun.location = c, e * (1.35 - .25 * own), (x + at[0], at[1], at[2])
        aim(sun, (x, 1.0, .9))
        sky.data.color, sky.data.energy = sc, se * (1.9 - .85 * own)
        self.ray.hide_render = True
        for k, (lit, unlit, glow) in self.house.items():
            on = h and (keep is None or k in keep)
            away = k == 'cakes' and lost
            for o in lit:
                o.hide_render = not on or away
            for o in unlit:
                o.hide_render = on or away
            for o in glow:
                o.hide_render = not on or away
        for o in self.nothing:
            o.hide_render = not lost
        for o in self.lit:
            o.hide_render = not h
        for o in self.unlit:
            o.hide_render = h
        for o in self.shine:
            o.hide_render = not h
        shops = dict(shop0='coats', shop1='masks', shop2='school', shop3='cakes', shop4='cases')
        for n, (o, e) in self.lamps.items():
            if n.startswith('shop'):
                k = shops.get(n)
                o.data.energy = e * 1.2 * own * (0 if k == 'cakes' and lost or keep is not None and k not in keep else 1)
            elif n.startswith('post'):
                o.data.energy = e * 1.5 * own * (1 if keep is None or len(keep) > 1 or n == 'post1' else .25)
            elif n.startswith('up_shop'):
                o.data.energy = e * (int(n[-1]) in over)
            elif n.startswith('up_post'):
                o.data.energy = e * (len(over) > 1 + 2 * int(n[-1]))
        self.level('screen', 0), self.level('you_', 0)
        for i, (lit, unlit, glow) in enumerate(self.over):
            for o in (*lit, *glow):
                o.hide_render = i not in over
            for o in unlit:
                o.hide_render = i in over
        lit, unlit, glow = self.posts_up
        for i in range(2):
            on = len(over) > 1 + 2 * i
            lit[i].hide_render, unlit[i].hide_render, glow[i].hide_render = not on, on, not on
        self.level('up_sky', (.9 + .06 * len(over)) * above)
        self.level('under', 0)
        if not above:
            for a, b, c in (*self.over, self.posts_up):
                for o in (*a, *b, *c):
                    o.hide_render = True
        self.edge2.hide_render = self.floor_up.hide_render = not above

    def base(self, t, x, own=1., over=(), above=True, **q):
        for a in (*self.who.values(), *self.near_.values()):
            a.hide()
        self.view(x)
        self.life(t, None, at=(x + 60, 1))
        for o in self.beacons[1::2]:
            o.hide_render = True
        self.light(t, x, own, over, above=above, **q)
        self.leaves.o.hide_render = own < .5
        self.thumb.location.z = self.mist2.location.z = self.crate.location.z = OFFSTAGE
        self.line_.hide()
        for pin, c in self.wash:
            c.hide_render = True
        self.crumbs(0), self.dust(0)
        self.car.put(0, 0, OFFSTAGE)
        self.sky = None
        for o in self.night:
            o.location.x = 4.5

    def finger(self, x, y, z, roll=10., big=1.):
        """The pad of the thumb at (x, z), as if the sky were made of glass."""
        a = math.radians(roll)
        d = (330 - 100) * .052 * big                           # from its end down to the pad
        self.thumb.location, self.thumb.rotation_euler, self.thumb.scale = (x - d * math.sin(a), y, z - d * math.cos(a)), (0, a, 0), (big, 1, big)
        self.mist2.location = x, y + .9, z

    def crowd(self, t, k=1., pose=None, skip=(), go=None):
        """Everybody. k: 0 where they stand in the dark, 1 where they belong. go: they run there. pose: all of them do this."""
        h = step(t)
        for i, (n, ((a, b), (c, d), left, act)) in enumerate(PLACE.items()):
            if n in skip:
                continue
            u = np.clip((k - .02 * i) / .76, 0, 1) if go else k
            x, y = a + (c - a) * u, b + (d - b) * u
            if go and 0 < u < 1:
                self.who[n].show(f'run{int(h * 12 + i * 3) % 8}', x, 0, y, left=(c < a) == (go > 0))
                continue
            p = pose[i % len(pose)] if pose else act if u >= 1 else 'off'
            if p == 'direct':
                p = 'direct' if int(h * 2.2) % 2 else 'direct2'
            elif p == 'sneak':
                p, x = f'sneak{int(h * 3) % 2}', x + .30 * math.sin(h * .9)
            elif p in ('up', 'up2'):
                p = ('up', 'up2')[i % 2]
            self.who[n].show(p, x, 0, y, left=left if u >= 1 else i % 2 == 0)

    def upstairs(self, wave=False, go=(), t=0.):
        """The people in the street above. They stopped in the middle of a step."""
        for i, (n, (x, y)) in enumerate(ABOVE.items()):
            p = 'go' if n in go else 'stop'
            swing = 7 * math.sin(t * 11) if (n == 'lady' and wave) or n in go and i % 2 else 0
            self.who[f'up_{n}'].show(p, x, UP + (.10 * abs(math.sin(t * 6 + i)) if n in go and i % 3 == 0 else 0), y, roll=swing * .35)

    def spot(self, x, y, z, k=60):
        """The light of your phone, on whoever is up there."""
        o = self.lamps['you_'][0]
        o.location = x - .7, y - 2.2, z + 1.9
        aim(o, (x, y, z + 1.2))
        self.level('you_', k)

    # ---- one method for each shot ----
    def wide(self, k):
        """k: 0 both streets at once, 1 right in front of you."""
        a, b = (3.9, -14.6, 7.9), (4.52, -4.75, 1.62)
        c, d = (3.9, 1.0, 8.4), (4.50, -1.35, 1.36)
        m = lambda p, q: tuple(u + (v - u) * k for u, v in zip(p, q))
        return m(a, b), m(c, d), 23.5 + 18.5 * k

    def town_(self, t):
        """Somebody is there. Everybody to their places."""
        on = .52
        self.base(t, 4.2, own=0. if t < on else 1.)
        u = np.clip((t - on) / 1.0, 0, 1)
        self.crowd(t, float(u) if t >= on else 0, go=1)
        self.upstairs(wave=t < on + .1, t=t)
        self.who['gran'].show(f'knit{int(step(t) * 3) % 2}' if t > on + .25 else 'knit0', 1.75, 0, 1.90)
        h, X, Y = step(t), 4.5, -1.35
        x = 2.75 + (X - 2.75) * np.clip((t - on - .05) / .55, 0, 1)
        self.who['you'].show('off' if t < on + .05 else f'run{int(h * 12) % 8}' if x < X else 'town_' + said('town'), float(x), 0, Y)
        if on <= t < on + .30:
            self.level('screen', 1300 * (1 - (t - on) / .30))
        self.follow(float(x), Y, .1)
        k = SM((t - .62) / 1.15)
        at, to, lens = self.wide(k)
        self.look(at, to, lens, 5.6 - 1.4 * k, t=t, shake=.002)

    def above(self, t):
        """Over the roofs hangs the next one. It has no light."""
        k = SM((t - .75) / 1.55)
        self.base(t, 4.4)
        self.crowd(t, 1.)
        self.upstairs()
        self.who['gran'].show(f'knit{int(step(t) * 3) % 2}', 1.75, 0, 1.90)
        self.who['you'].show('above_' + said('above'), 4.5, 0, -1.35)
        z = 1.55 + (UP + .15) * k
        self.follow(4.5 + .2 * k, -1.35 + 2.5 * k, z - 1.45)
        self.look((4.52 + .15 * t * k, -4.6 - 1.5 * k, z + .35 * k), (4.45 + .30 * t * k, -1.0 + 2.2 * k, z + .30 * (1 - k)), 42 - 7 * k, 4.6, t=t, shake=.002)

    def bakery(self, t):
        """It takes one yawn."""
        cut = 1.55
        lost = t >= cut
        self.base(t, 8.4, lost=lost)
        self.upstairs()
        self.crowd(t, 1., skip=('baker', 'learner', 'pilot', 'old', 'vicar', 'kid', 'examiner'))
        self.who['learner'].show(DO['bakery']['learner'].at(t), 7.45, 0, .15)
        self.who['baker'].show(DO['bakery']['baker'].at(t), 9.05, 0, .30)
        self.dust(t - cut)
        self.follow(8.6, .2)
        k = SM((t - cut) / 1.3)
        self.look((8.35 + .10 * k, -5.4 - .8 * k, 1.85 + .55 * k), (8.38 + .10 * k, .8, 1.72 + .78 * k), 40 - 4 * k, 4.6, t=t, shake=.002 + .03 * math.exp(-max(t - cut, 0) * 9) * lost)

    def jolt(self, t, at=.16):
        """The picture jumps up a little, and falls back."""
        u = t - at
        return 0. if u < 0 else .75 * math.exp(-u * 3.2) * math.sin(min(u * 9, math.pi * 1.0) if u < math.pi / 9 else math.pi + (u - math.pi / 9) * 14) * (1 if u < math.pi / 9 else .35)

    def cling(self, n, X, y, left=False, back=0):
        """n holds on to something thin that stands at X. back: he holds on to whoever holds on to it."""
        reach = hand(GRAB(), 'L')[0] * PEOPLE[n].get('body', {}).get('tall', 1.) + .30 * back
        self.who[n].show('grab', X + reach * (1 if left else -1), 0, y, left=left)

    def swipe(self, t):
        """A thumb."""
        self.base(t, 4.4, above=False)
        j, h = self.jolt(t), step(t)
        if t < .26:
            self.crowd(t, 1., skip=('kid', 'chief', 'learner'))
            self.who['gran'].show('knit0', 1.75, 0, 1.90)
        else:
            for n, X, y, left, back in (('doc', POST, 1.36, False, 0), ('man', POST, 1.44, True, 0), ('red', 2.62, 1.52, True, 0), ('gran', 3.65, 1.26, False, 0), ('examiner', 3.65, 1.34, True, 0),
                                        ('pilot', 5.25, 1.22, False, 0), ('vicar', 5.25, 1.36, True, 0), ('old', 5.25, 1.20, True, 1.9), ('baker', 10.25, 1.36, False, 0), ('cop2', 10.25, 1.44, True, 0)):
                self.cling(n, X, y, left, back)
        self.who['chief'].show(f'run{int(h * 12) % 8}' if t > .30 else 'direct', 6.2 + 2.3 * max(t - .30, 0), 0, -.30)
        self.near_['you'].show('shout_' + said('swipe', 'press') if t > .10 else 'glance', 4.30, 0, -2.6)
        rise = SM((t + .12) / .70)
        self.spot(4.30, -2.6, 0, 46)
        self.finger(9.4 - 2.7 * rise, 13., 10.0 + 13.2 * rise + 2.6 * j, -21, 1.02)
        self.follow(4.30, -2.6)
        self.look((4.35, -6.7, .85 - j), (4.62, 0, 5.05 - j), 24, 7.0, focus=5.6, roll=3 * math.sin(t * 5) + 4 * j, t=t, shake=.010 + .02 * math.exp(-t * 4))

    def something(self, t):
        """He is holding on to the only thing that does not move."""
        self.base(t, 9.8, above=False)
        j = .22 * math.sin(t * 6.5)
        X, Z = 10.25 - .04, 2.36
        r = 74 + 7 * math.sin(t * 9)
        x, z = held_at(CHIEF['help_press'][0], 'R', X, Z, r)
        self.who['chief'].show('help_' + said('something', 'press'), x, z, 1.18, roll=r)
        for n, y, left, back in (('old', 1.34, False, 0), ('baker', 1.30, False, 1.6), ('cop2', 1.44, True, 0), ('vicar', 1.40, True, 1.7)):
            self.cling(n, 10.25, y, left, back)
        self.follow(9.6, 1.1, .8)
        self.look((9.85 + .3 * j, -4.0, 1.90 - .5 * j), (9.62, 1.2, 2.02 - .5 * j), 32, 4.6, roll=-13 + 5 * math.sin(t * 4), t=t, shake=.016)

    def seen(self, t):
        """You can hear it from the first word. This one is bored."""
        go = 1.22
        u = max(t - go, 0)
        push = 4.6 * SM(u / 1.05) + .5 * u
        self.base(t, 4.4)
        self.upstairs()
        self.crate.location.z = 0
        self.level('under', 900 * SM((t - go) / .4))
        self.near_['kid'].show('seen_' + said('seen'), 4.40, 0, -4.40)
        self.crowd(t, 1., pose=('pant',) if t < go else ('grab',), skip=('kid', 'chief', 'man', 'old'))
        self.who['you'].show('pant' if t < go else 'grab', 3.05 if t < go else POST - .30, 0, -1.2 if t < go else 1.30)
        self.who['gran'].show('up' if t < go else 'grab', 2.05, 0, .9)
        # everything that is not tied to something comes down the street, over the edge, and past you
        def fall(s, x, y0, v, side=0.):
            """s seconds after it broke loose: where it is, and how far it has turned."""
            y = y0 - v * s - 2.2 * s * s
            z = 0. if y > -5.4 else -2.3 * ((-5.4 - y) / (v + 3)) ** 2 * 4
            return x + side * s, max(y, -6.6), z
        x, y, z = fall(u, 6.35, -.6, 2.2, -.5)
        self.car.put(x, y, z, 0, 10 * SM(u / .4) + 60 * max(u - .75, 0), roll=u * 2)
        x, y, z = fall(max(u - .18, 0), 2.75, -.8, 2.6, .35)
        a = 420 * max(u - .18, 0)
        self.who['chief'].show('ball' if u > .10 else 'pant', x + .42 * math.sin(math.radians(a)) * -1, z + .42 - .42 * math.cos(math.radians(a)) if u > .10 else 0, y, roll=a)
        x, y, z = fall(max(u - .32, 0), 5.3, -.2, 2.8, -.25)
        a = -300 * max(u - .32, 0)
        self.who['old'].show('grab' if u < .3 else 'run2', x, z, y)
        if u > 0:
            self.crumbs(u, (4.4, -5.3, -.1))
        self.finger(6.0, 13., 11.6 + 6.5 * SM(u / 1.0), 12)
        self.follow(4.4, -4.4, -.5)
        k = SM((t - go + .10) / .8)
        self.look((4.44, -7.35 - 5.4 * k, 1.28 + .8 * k - push), (4.44, -4.4, .98 + 1.7 * k - push), 44 - 8 * k, 4.6 + 2 * k, focus=2.95 + 5.4 * k, roll=5 * k * math.sin(u * 3 + 1), t=t, shake=.002 + .02 * k)

    def climb(self, t):
        """Nobody has ever done this."""
        self.base(t, 1.0)
        h = step(t)
        self.crowd(t, 1., pose=('up', 'up2'), skip=('doc', 'man', 'red'))
        self.who['gran'].show('up', 1.95, 0, .55, left=True), self.who['man'].show('up', 1.55, 0, .2, left=True), self.who['doc'].show('up2', -.15, 0, .35), self.who['red'].show('up', -.75, 0, .75)
        z = .22 + 1.10 * t + .05 * math.sin(h * 14)
        self.who['you'].show(f'climb{int(h * 5) % 2}', POST - .26, z, 1.32)
        self.follow(POST - .2, 1.2, z)
        self.look((.35, -2.9, .95 + .45 * t), (.66, 1.35, 1.35 + 1.02 * t), 34, 4.2, t=t, shake=.004, roll=2)

    LX, LZ = (-4.6, SPX - .30), (7.35, 7.95)                      # the washing line: from the roof of the bank to the church

    def washing(self, x):
        """How high the line hangs at x while you stand on it at that place."""
        a, b = self.LX
        k = np.clip((x - a) / (b - a), 0, 1)
        return self.LZ[0] + (self.LZ[1] - self.LZ[0]) * k - .55 * 4 * k * (1 - k)

    def line(self, t):
        """Somebody's trousers are out there."""
        self.base(t, -1.2, above=False)
        h = step(t, 24)
        x = -2.75 + 1.62 * t
        z, y = float(self.washing(x)), 1.55
        a, b = self.LX
        self.line_.put(a, y, self.LZ[0], x, z)
        if not hasattr(self, 'line2'):
            self.line2 = Line('washing2', company.rope(9., 3, ROPE_), .035)
        self.line2.put(x, y, z, b, self.LZ[1])
        for i, (pin, c) in enumerate(self.wash):               # they swing because you shake the line
            c.hide_render = False
            X = a + .7 + .88 * i
            q, w = (self.LZ[0] + (z - self.LZ[0]) * (X - a) / (x - a)) if X < x else z + (self.LZ[1] - z) * (X - x) / (b - x), math.sin(h * 7 + i)
            pin.location, pin.rotation_euler = (X, y - .02, q), (0, math.radians(9 * w), 0)
        self.crowd(t, 1., pose=('up', 'up2'))
        self.who['you'].show(f'tight{int(step(t) * 9) % 8}', x, z + .02, y, roll=5 * math.sin(h * 8))
        self.follow(x, y, z)
        self.look((x + .25, -3.3, z + 3.0), (x + .30, 1.5, z + .55), 36, 5.0, t=t, shake=.005, roll=-5 + 4 * math.sin(t * 5))

    def church(self, t):
        """The last thing there is to climb."""
        self.base(t, SPX)
        if hasattr(self, 'line2'):
            self.line2.hide()
        self.crowd(t, 1., pose=('up', 'up2'))
        self.upstairs()
        k = SM((t - .42) / .55)
        z = TIP - 1.28
        self.near_['you'].show('spire0' if t < .22 else 'spire' if t < .60 else 'spire2', SPX - .30, z, SPY - .30)
        self.follow(SPX - .3, SPY - .3, z)
        self.spot(SPX - .3, SPY - .3, z)
        push = SM((t - .55) / .9)
        self.look((SPX - .10, SPY - 4.4 + 2.2 * push, z + .75 + .35 * push), (SPX - .22, SPY - .3, z + 1.08 + .22 * push), 36, 3.6, t=t, shake=.004)

    def here(self, t):
        """The thumb has stopped."""
        self.base(t, SPX, above=False)
        for o in self.night:                                   # the moon beside the thumb, not under it
            o.location.x = 8.2
        z = TIP - 1.28
        self.who['you'].show('touch', SPX + .02, z, SPY - .32)
        self.near_['gran'].show('here_' + said('here'), SPX - .62, 0, -1.6)
        self.near_['baker'].show('up', SPX + .72, 0, -1.25, left=True)
        for n, x, y, l in (('chief', SPX - 1.35, -.35, False), ('learner', SPX + 1.75, -.2, True), ('vicar', SPX + .25, .2, True), ('man', SPX - .35, .55, False), ('cop2', SPX + 2.3, .5, True), ('examiner', SPX - 2.0, .4, False), ('kid', SPX + 1.25, -.75, True)):
            self.who[n].show('back' if n in ('chief', 'man', 'examiner') else 'up' if n != 'vicar' else 'up2', x, 0, y, left=l)
        hx, hz = hand(YOU['touch'][0], 'R')
        a = (z + hz - .75) / (SPY + 5.4)                       # seen from here, the pad lies exactly on your hand
        self.finger(SPX + (hx + .02 - .05) * (18.6 / 10.), 13., .75 + a * 18.4 - .4, 9, 1.12)
        self.follow(SPX - .5, -1.6)
        self.look((SPX + .05, -5.4 + .12 * t, .75), (SPX + .06, 0, 4.05), 23, 6.0, focus=6.5, t=t, shake=.0015)

    BACK_ON = ((1, 1.70), (3, 2.15), (0, 2.60), (2, 2.95), (4, 3.30))   # which house above, and when

    def long(self, t):
        """One, and one more, and one more."""
        over = [i for i, s in self.BACK_ON if t >= s]
        self.base(t, SPX + 1.0, over=over)
        z = TIP - 1.28
        self.spot(SPX - .3, SPY - .3, z)
        self.near_['you'].show('long_' + said('long') if t < 1.55 else 'gaze', SPX - .30, z, SPY - .30)
        near = {'postie': 1, 'nurse': 1, 'punk': 3, 'grandpa': 3, 'builder': 1, 'gardener': 0, 'lady': 2, 'student': 2}
        self.upstairs(go=[n for n, i in near.items() if i in over], wave=True, t=t)
        k = SM((t - 1.35) / 1.25)
        self.follow(SPX - .3 + 4.2 * k, SPY - .3 - 3.2 * k, z + (UP - z) * k)
        at = A((SPX + .05, SPY - 3.0, z + 1.35)) * (1 - k) + A((SPX + 3.05 + .12 * t, -7.6, UP + 1.75)) * k
        to = A((SPX - .24, SPY - .3, z + 1.30)) * (1 - k) + A((SPX + 3.1 + .12 * t, 1.6, UP + 2.35)) * k
        self.look(tuple(at), tuple(to), 38 - 7 * k, 3.6 + 1.6 * k, t=t, shake=.002)

    def again(self, t):
        """From the beginning."""
        off = 2.45
        go = .98
        u = float(np.clip((t - go) / 1.15, 0, 1))
        self.base(t, 4.2, own=1. if t < off else 0.)
        self.crowd(t, 1. - u if t >= go else 1., go=-1 if t >= go else None, skip=('kid',) if t < go + .2 else ())
        self.upstairs(wave=t >= off, t=t - T[-1] - .0)
        self.who['gran'].show(f'knit{int(step(t) * 3) % 2}' if t < off else 'knit0', 1.75, 0, 1.90)
        if t < go + .2:
            c, d = PLACE['kid'][1]
            j = .16 * abs(math.sin(max(t - .22, 0) * 9)) * (t < .9)
            self.who['kid'].show('again_' + said('again') if .15 < t < .92 else 'lick', c, j, d, left=t < .15 or t > .92)
        X, a = 4.5, 2.75
        x = X + (a - X) * float(np.clip((t - go - .12) / .85, 0, 1))
        h = step(t)
        self.who['you'].show('town_press' if x >= X else 'off' if x <= a else f'run{int(h * 12) % 8}', x, 0, -1.35, left=a < x < X)
        k = SM((t - .90) / 1.5)
        at, to, lens = self.wide(1 - k)
        near = 1 - SM((t - .78) / .75)
        at, to = (at[0] + 1.24 * near, at[1] + .15 * near, at[2] - .42 * near), (to[0] + 1.26 * near, to[1], to[2] - .46 * near)
        self.follow(5.4 * (1 - k) + 3.4 * k, -1.4)
        self.look(at, to, lens, 4.2 + 1.4 * k, t=t, shake=.002)


HEAD_ = 1.150                                                  # from the feet to the shoulders you can stand on, for somebody 1.0 tall
WIDE_ = .50                                                    # and how far apart the ones below stand


class Show(Street):
    """Everything they have."""
    SHOW = True

    def extra(self, put):
        put_ = put
        self.pile = []                                         # eight rows. Everybody is made equally tall, or the ones above would stand on nothing
        first, k = {b: company.Twin(self, f'black_{b}0', self.cast[f'black_{b}'], pixel=P) for b in BLACK}, 0
        order = [b for b in BLACK if b != 'gran']
        for row in range(8):
            for i in range(8 - row):
                b = 'gran' if row == 7 else order[k * 11 % len(order)]      # everybody once
                k += 1
                size = 1 / PEOPLE[f'black_{b}'].get('body', {}).get('tall', 1.)
                self.pile.append((row, i, company.Twin(self, f'black_{b}{k}', self.cast[f'black_{b}'], first=first[b], pixel=P, size=size)))
        self.gallop = [put_('horse', horse(i / 8), 0, 0, OFFSTAGE, .05) for i in range(8)]
        self.plane = put_('plane', aeroplane(), 0, 0, OFFSTAGE, .22)
        self.plane.data.transform(Matrix.Translation((0, -.11, -.72)))      # it turns around its middle
        self.props = [put_('prop', prop(i), 0, 0, OFFSTAGE, .03) for i in range(2)]
        self.trail = [company.halo(self, 0, 0, OFFSTAGE, .9 - .05 * i, .10, (.80, .86, 1)) for i in range(9)]
        self.tooth = []
        for i in range(3):
            s = Skin(20, 24, i)
            x, y = abs(s.x - 9.5), s.y
            s.a = (x < 9 - .25 * abs(y - 8)) & (y > 1) & ~((x < 2.4) & (y > 15)) & (x + max(0, 1) * np.maximum(2 - y, 0) < 9)
            s.tone(np.clip(1 - y / 34, 0, 1), pal('b8a888', 'e8dcc0', 'fffaf0'), .3)
            self.tooth.append(put_('tooth', s, 0, 0, OFFSTAGE, .06))
        # what they can still shoot into the sky: (when, x, z, the firework)
        self.word = SkyWord('stay', 'STAY!')
        self.rockets = [(w, x, z, Rocket(f'rocket{i}', c, R=R, seed=i + 2, ring=ring, climb=.36)) for i, (w, x, z, c, R, ring) in enumerate((
            (-.30, 1.0, 10.9, (1, .22, .14), 1.7, False), (-.12, 8.3, 11.6, (.16, .80, .74), 1.9, False), (.16, 9.5, 14.9, (.62, .30, 1), 1.8, True), (.34, -.3, 15.0, (.20, .56, 1), 2.0, False),
            (.62, 4.6, 15.6, (1, .20, .42), 1.8, True), (.84, 8.7, 10.7, (1, .60, .14), 1.6, False), (1.00, .3, 11.4, (.28, .92, .36), 1.6, False)))]
        self.lamp('sky_', (4.4, -3.5, 14.5), (4.4, .6, 2.0), 3.0, 1, (1, .78, .44))
        self.confetti = self.scraps('confetti', 190, (.96, .70, .22), (4.4, -.4, 10.6), (.3, .2, .1), ((2.0, .5, 1.3), (0, -.2, 2.2)), glow=.4, big=5, g=1.1, drag=1.5, seed=6)
        self.confetti2 = self.scraps('confetti2', 150, (.34, .72, .80), (4.4, -.5, 10.6), (.3, .2, .1), ((2.2, .5, 1.2), (0, -.2, 2.0)), glow=.4, big=5, g=1.0, drag=1.5, seed=9)
        for a in first.values():
            a.show('mid', 0, OFFSTAGE)                         # the first of each kind only lends its pictures
            a.hide()

    def base(self, t, x, *a, **q):
        super().base(t, x, *a, **q)
        for _, _, p in self.pile:
            p.hide()
        for o in (*self.gallop, self.plane, *self.props, *self.trail, *self.tooth):
            o.location.z = OFFSTAGE
        self.confetti(0), self.confetti2(0), self.word.put(-1, 0, 0, 0)
        for _, _, _, o in self.rockets:
            o.put(-1, 0, 0, 0)
        self.level('sky_', 0)

    def pyramid(self, t, x):
        h = step(t)
        for row, i, a in self.pile:
            lean = .011 * row ** 1.35 * math.sin(h * 2.6 + .3) + .004 * row * math.sin(h * 6.1 + row)
            p = 'low' if row < 3 else 'mid'
            if row == 7:
                p = 'top' if t > .75 else 'mid'
            a.show(p, x + (i - (7 - row) / 2) * WIDE_ + lean, row * HEAD_, .02 * row + .012 * (i % 2), left=(i + row) % 2 == 1)

    def fly(self, t):
        """Under the washing, and over it, and under it."""
        cx, cz, R = 7.25, 8.65, 1.50
        w = 2.55
        a = -2.35 + w * t                                      # 0: at the bottom of the loop, flying to the right
        x, z = cx + R * math.sin(a), cz - R * math.cos(a)
        r = -math.degrees(a)
        self.plane.location, self.plane.rotation_euler = (x, 1.0, z), (0, math.radians(r), 0)
        q = self.props[int(t * 24) % 2]
        c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
        nose = 1.86
        q.location, q.rotation_euler = (x + nose * c - 39 * P * s, .98, z - nose * s - 39 * P * c), (0, math.radians(r), 0)
        for i, o in enumerate(self.trail):
            b = a - 1.05 - .20 * i
            o.location = cx + R * math.sin(b), 1.3, cz - R * math.cos(b)
        X0, Z0, X1, Z1 = 5.6, 8.60, 9.3, 7.95
        self.line_.put(X0, 1.75, Z0, X1, Z1)
        for i, (pin, o) in enumerate(self.wash[:5]):
            k = .13 + .175 * i
            o.hide_render = False
            pin.location, pin.rotation_euler = (X0 + (X1 - X0) * k, 1.72, Z0 + (Z1 - Z0) * k - .02), (0, math.radians(15 * math.sin(t * 7 + i * 1.3)), 0)

    def gave(self, t):
        """Fifty people, a plane, a horse. There is no more."""
        self.base(t, 4.4, above=False)
        h = step(t)
        self.pyramid(t, 4.35)
        self.level('screen', 900 * SM(t / .4))
        self.fly(t)
        x = 7.20 + .16 * math.sin(h * 5)
        k = int(h * 9) % 8
        up = .10 * abs(math.sin(h * 9))
        rear = -9 * max(math.sin(h * 4.5), 0)
        o = self.gallop[k]
        o.location, o.rotation_euler = (x, -2.05, up), (0, math.radians(rear), 0)
        self.who['examiner'].show('tada', x - .12, up + BACK + .05, -2.02, roll=rear)
        self.who['doc'].show('tada', .95, 0, -.9)
        for i, o in enumerate(self.tooth):
            a = h * 5.2 + i * 2.094
            o.location, o.rotation_euler = (.95 + .42 * math.cos(a), -.96, 1.98 + .44 * math.sin(a)), (0, a, 0)
        for n, x_, y_, l in (('vicar', 1.75, .55, False), ('man', .05, .35, False), ('pilot', 9.15, .2, True), ('kid', 2.05, -1.55, False)):
            self.who[n].show('tada', x_, .12 * abs(math.sin(h * 6 + x_)), y_, left=l)
        self.who['old'].show('hold', 6.75, 0, .5), self.who['chief'].show('direct2' if int(h * 3) % 2 else 'direct', 9.3, 0, -1.7, left=True)
        self.confetti(t - .85), self.confetti2(t - .98)
        self.follow(4.35, -.2, .4 + 7. * SM((t - .3) / 1.4))
        k = SM((t - .15) / 1.9)
        self.look((4.45, -7.4 - 5.6 * k, 1.9 + 4.1 * k), (4.45, 0, 1.75 + 4.45 * k), 30 - 4 * k, 6.0, t=t, shake=.003)

    LAST = ((2.20, ('teeth', 'cases')), (2.46, ('bank',)), (2.72, ('masks',)), (3.00, ('school',)))      # which light goes, and when

    def enough(self, t):
        """The last thing they have: it stands in the sky, as big as four houses. And then it goes dark, house after house."""
        gone = {k for s, ks in self.LAST if t >= s for k in ks}
        keep = [k for k in ('coats', 'bank', 'masks', 'school', 'cases', 'teeth') if k not in gone]
        self.base(t, 4.4, own=1. - .10 * len(gone), keep=keep, above=False)
        h, sad = step(t), t > 1.95
        shine_ = 1.9 * self.word.put(t - .06, 4.5, 4.2, 12.2, off=1.72)
        for w, x, z, o in self.rockets:
            shine_ += 1.1 * o.put(t - w, x, 4.6, z, ground=6.)
        self.level('sky_', 700 * shine_)
        for n, (_, (c, d), left, act) in PLACE.items():
            if n in ('baker', 'old', 'pilot'):
                c -= 2.2
            i = len(n) + ord(n[0])
            self.who[n].show('off' if t > 3.18 else 'pant' if t > 2.0 + .05 * (i % 9) else 'tada', c, 0 if sad else .11 * abs(math.sin(h * 6 + i)), d, left=left)
        self.who['gran'].show('off' if t > 3.18 else 'pant' if sad else 'tada', 2.35, 0, 1.3)
        self.who['you'].show('glance' if t > 3.28 else 'still' if t > 1.96 else 'tada', 4.42, 0, -2.1)
        self.follow(4.42, -2.1, .1)
        k = SM((t - 1.85) / 1.5)
        self.look((4.45, -13.0 + 4.6 * k, 5.6 - 2.9 * k), (4.45, 0, 5.85 - 3.65 * k), 26 + 6 * k, 6.0, focus=13.4 - 6.8 * k, t=t, shake=.004 * (1 - k) + .001)


# ---------- the glass ----------
class Glass(Stage):
    """The other side of your screen."""
    air, mood, colors = (.030, .040, .080), (1.35, 1.15, .52), ('0a0e24', '4c4a78', 'ffd8a0', .16)

    def build(self):
        from ran_past import day
        from street import town as roofs
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., px=P: slab(n, s, (x, y, z), thick, turn, pixel=px)
        q = put('sky', day('night'), .5, 24, -7.7, .01, px=.055)      # the moon just above the picture: out of focus and cut off, it looked full
        for i, (z, y, c) in enumerate(((-4.4, 5.5, ('2a1a2c', '4a2c40', '6c4452')), (-4.0, 9, ('1c2040', '2a3052', '3c446a')), (-4.9, 14, ('28305a', '384270', '4c5888')))):      # the town, far down
            put('town', roofs(N(26), N(5), 5 + i * 3, pal(*c), pal('ffc878')[0], 130 - 20 * i), .4 * i, y, z, .05, px=P * (1.1 + .35 * i))
        for i, (x, y, z) in enumerate(((-.72, 4.8, .28), (.66, 5.2, .10), (.15, 7.5, .35), (-1.3, 7.0, .55), (1.45, 8.0, .60))):
            halo(self, x, y, z, (.9, .8, 1.0, .9, 1.1)[i], .30, (1, .74, .40))
        t = tip()
        put('tip', t, -.36, .80, 1.17 - 3.1, .16)
        self.you = folk.Person('you_glass')
        shine('smudges', smudges(), (0, .0, 1.50), (1.05, 1.82), .20, flat=True, steps=0)
        v, u = np.mgrid[0:96, 0:128] / A([96., 128.])[:, None, None]
        r = np.hypot((u - .5) / .5, (v - .46) / .46)
        n = Skin(128, 96, 4)
        cloud = np.clip(1.25 - r * 1.25 + (n.blotch(16, 4) - .5) * .5, 0, 1) ** 1.5
        self.fog = shine('fog', cloud[..., None] * A((.80, .90, 1.)), (0, .004, 1.35), (.46, .34), .0, flat=True, steps=7)
        ring = np.clip(1 - np.hypot((u - .5) / .5, (v - .5) / .5), 0, 1) ** 1.2
        self.warm = shine('warmth', ring[..., None] * A((.85, .92, 1.)), (0, .006, 1.35), (.40, .46), .0, flat=True, steps=6)
        self.rims(warm=(1, .74, .46), cold=(.52, .66, 1), face=5, tone=(.92, .94, 1))
        self.lamp('screen', (.1, -1.5, 1.9), (0, .7, 1.4), .9, 7, (.82, .90, 1))      # the light of your phone
        self.lamp('town_', (.8, 2.2, .2), (0, .6, 1.3), .6, 20, (1, .62, .32))
        self.lamp('handlight', (-.7, -.8, 1.9), (-.1, .1, 1.4), .3, 2.8, (1, .88, .72))

    def base(self):
        power(self.fog, 0), power(self.warm, 0)

    def breath(self, u, x, z, big=1.):
        """A little cloud on the glass, u seconds after it was breathed there."""
        if u <= 0:
            return
        a = min(u / .22, 1) * math.exp(-max(u - .3, 0) * 1.15)
        k = big * (.56 + .20 * min(u / .3, 1)) * (1 - .10 * max(u - .4, 0))
        self.fog.location, self.fog.scale = (x, .004, z), (k, 1, k)
        power(self.fog, .24 * a)

    def hi(self, t):
        """No sound at all."""
        self.base()
        up = 1 - math.exp(-max(t, 0) * 5.5)
        h = step(t)
        pant = .5 + .5 * math.sin(h * 12)
        self.you.look_like(**{**F('hopeful', said('hi') if 1.18 < t < 1.75 else 'gasp' if pant > .5 else 'press'), 'eye': 'open'})
        self.you.pose(at=(.01, .62, -.62 + .62 * up), yaw=0, lean=6 + 1.5 * pant, nod=-2 + 2 * pant, shrug=.012 * pant, hips=.69, arms=HANG, curl={'L': 'rest', 'R': 'rest'})
        self.follow(.0, .62, .15)
        self.lamps['face'][0].location = (-.4, -1.0, 1.9)
        puffs = [s for s in (.55, 1.30) if t > s]
        if puffs:
            self.breath(t - puffs[-1], .015, 1.292, 1 if puffs[-1] < 1 else .86)
        k = SM(t / 2.4)
        self.look((.02, -1.52 + .16 * k, 1.47), (.01, .62, 1.455), 58, 2.4, focus=2.0 - .15 * k, t=t, shake=.0008)

    def scrolling(self, t):
        """You put your hand on it."""
        self.base()
        h = step(t, 24)
        near = SM(t / .75)                                     # a step closer, or the arm would not reach
        X, Y = .055, .62 - .19 * near
        self.you.look_like(**{**F('kind', said('scrolling') if t < 2.25 else 'smile'), 'eye': 'open'})
        up = SM((t - .16) / .62)
        lie = SM((t - .70) / .16)
        low, high = A((-.135, Y - .10, .60)), A((-.165, .030 + .10 * (1 - lie), 1.245))
        at = low + (high - low) * up + A((-.05, -.05, 0)) * math.sin(math.pi * up)      # from the hip, out and up, then flat onto the glass
        body = dict(at=(X, Y, .004 * math.sin(h * 3)), yaw=0, lean=4 + 5 * near, nod=2 - 4 * near, tilt=5, hips=.69, curl={'L': 'rest', 'R': 'rest'})
        if up <= 0:
            self.you.pose(**body, arms=HANG)
        else:                                                  # the shoulder, the elbow and the hand belong to the same body
            self.you.pose(**{**body, 'curl': {'L': 'rest', 'R': .30 * (1 - lie) + .02}}, arms={'L': HANG['L']}, hands={'R': (at[0] - X, at[1] - Y, at[2])}, elbows={'R': (-.8, .2, -.8)},
                          points={'R': (-.06, -.35 * (1 - lie), 1 if up > .4 else .2 + 2 * up)}, palms={'R': (0, -1, 0)})
        self.follow(X, Y, .15)
        self.lamps['face'][0].location = (-.4, -1.0, 1.9)
        a = lie * (.42 + .10 * math.sin(t * 2.2))
        self.warm.location = (at[0] + .01, .008, at[2] + .085)
        power(self.warm, .34 * a)
        k = SM(t / 2.6)
        self.look((-.01 - .02 * k, -1.36 + .20 * k, 1.44), (-.02 - .02 * k, .6, 1.44), 54, 2.6, focus=1.62 - .20 * k, t=t, shake=.0006)


DO = {
    'bakery': dict(learner=who('learner', (0, 'wait'), (.30, 'yawn0', 4), (.78, 'yawn1', 5), (1.55, 'oops', 2), (2.45, 'oops2', 4)), baker=who('baker', (0, 'show'), (1.66, 'turn', 3), (2.30, 'gone', 4), (2.85, 'gone2', 5)))}

T, SHOTS = [0], []
for _long, _place, _what in ((3.1, Street, 'town_'), (3.6, Street, 'above'), (3.4, Street, 'bakery'), (1.5, Street, 'swipe'), (1.3, Street, 'something'), (3.0, Show, 'gave'), (2.7, Street, 'seen'), (3.6, Show, 'enough'),
                             (1.80, Street, 'climb'), (1.35, Street, 'line'), (1.45, Street, 'church'), (2.4, Glass, 'hi'), (2.7, Glass, 'scrolling'), (2.7, Street, 'here'), (4.2, Street, 'long'), (3.4, Street, 'again')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), _place, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])
SHOTS = PACE.shots(SHOTS)

say = lambda shot, t, *a, **k: voice.say(AT[shot] + t, *a, **k)
LINES = PACE.lines([
    say('town_', .15, 'town', '', .20, 'near'),
    say('above', .12, 'above', '', .20, 'near'),
    say('bakery', .10, 'bakery', '', .20, 'near'),
    say('swipe', .28, 'swipe', "DON'T SWIPE!", .20, 'near', db=3),
    say('something', .20, 'something', 'DO SOMETHING!', .20, 'near', db=2),
    say('gave', .25, 'gave', '', .20, 'near'),
    say('seen', .28, 'seen', 'SEEN IT.', .20, 'near'),
    say('enough', 2.30, 'enough', "IT WASN'T ENOUGH.", .20, 'near'),
    say('climb', .10, 'never', '', .20, 'near'),
    say('hi', 1.20, 'hi', 'HI.', .16, 'ear'),
    say('scrolling', .78, 'scrolling', '', .16, 'ear'),
    say('here', .55, 'here', "THEY'RE STILL HERE.", .16, 'ear'),
    say('long', .15, 'long', 'NOBODY EVER|STAYS THIS LONG.', .16, 'ear'),
    say('again', .18, 'again', 'AGAIN!', .20, 'near', db=2)])
NAMES = {q['name']: i for i, q in enumerate(LINES)}


def halves(shot, t, *parts):
    """A long line in parts that can be read: (from, to, text, seconds of each word)."""
    return [(AT[shot] + t + a, AT[shot] + t + b, text, .20, when, False) for a, b, text, when in parts]


WORDS = [*halves('town_', .15, (-.13, .73, 'IN THIS|TOWN,', [.13, .30, .55]), (.74, 2.90, "WE ONLY EXIST|WHILE YOU'RE|WATCHING.", [0, .08, .26, .58, .70, .90])),
         *halves('above', .12, (.03, 1.80, 'SEE THE STREET|ABOVE US?', [0, .20, .30, .46, .80]), (1.98, 3.42, 'THEIR PERSON|LEFT YESTERDAY.', [0, .16, .50, .72])),
         *halves('bakery', .10, (.03, 1.90, 'SOMEBODY|YAWNED ONCE.', [0, .55, .95]), (2.06, 3.25, 'WE LOST|THE BAKERY.', [0, .20, .48, .60])),
         *halves('gave', .25, (-.05, 1.10, 'SO WE GAVE YOU', [0, .20, .34, .52]), (1.11, 2.60, 'EVERYTHING|WE HAD.', [-.25, .10, .24])),
         *halves('climb', .10, (-.06, 1.68, 'THEN I DID|THE ONE THING', [.04, .28, .50, .72, .80, .94])), *halves('line', 0, (.02, 1.25, 'WE NEVER DO.', [-.1, .10, .40])),
         *halves('scrolling', .78, (.02, 1.88, "YOU'VE BEEN|SCROLLING|FOR A WHILE.", [0, .18, .44, .82, .96, 1.10]))]
ROOMS = {'Street': 'street', 'Show': 'street', 'Glass': 'room'}


def cues():
    """Every sound and the moment it belongs to."""
    from soundtrack import bed, cue
    at = lambda shot, t, name, *a, **k: cue(AT[shot] + t, name, *a, **k)
    foot = lambda shot, t, db=-10, **k: at(shot, t, f'run_{int(t * 9) % 8 + 1}', 'foley', db, cut=.25, label='somebody runs', **k)
    out = [bed(AT['town_'], AT['swipe'], 'night', -44), bed(AT['swipe'], AT['gave'], 'e_wind', -36), bed(AT['gave'], AT['seen'], 'town', -34), bed(AT['seen'], AT['climb'], 'night', -44), bed(AT['climb'], AT['hi'], 'e_wind', -38),
           bed(AT['scrolling'], AT['here'], 'room', -50), bed(AT['here'], T[-1], 'night', -46)]
    out += [at('town_', .02, 'cloth_1', 'foley', -12, cut=.4, label='somebody waves'), at('town_', .52, 'breaker_1', 'hit', -4, cut=.6, label='the light comes on')] + [foot('town_', .72 + .19 * i, -9 - i) for i in range(4)] + [at('town_', 1.75, 'siren_1', 'foley', -24, cut=.5, fade_out=.3, label='a street like any other')]
    out += [at('above', .92, 'wind', 'foley', -17, cut=2.2, fade_out=.8, label='up over the roofs'), at('above', 2.5, 'creak_2', 'foley', -14, cut=.7, label='a sign that nobody oils')]
    out += [at('bakery', .78, 'sigh_1', 'voice', -4, cut=.72, label='a yawn'), at('bakery', 1.55, 'slam_1', 'hit', -3, cut=.7, label='a house less'), at('bakery', 1.98, 'gasp_1', 'voice', -8, cut=.45, label='the baker')]
    out += [at('swipe', .06, 'whoosh_2', 'hit', -4, cut=.6, label='the picture jumps'), at('swipe', .98, 'clang_1', 'foley', -9, cut=.5, label='everybody holds on')]
    out += [at('something', .04, 'e_creak', 'foley', -6, cut=.7, label='the lamp post bends'), at('something', 1.02, 'whoosh_3', 'foley', -9, cut=.28, label='his legs')]
    out += [at('gave', .02, 'plane_in', 'foley', -13, cut=2.8, fade_out=.5, label='the plane'), at('gave', .88, 'cheer_1', 'voice', -8, cut=1.4, fade_out=.4, label='ta-da')] + [at('gave', 1.60 + .33 * i, ('wood_1', 'wood_2', 'wood_3')[i % 3], 'foley', -9, cut=.18, label='the horse') for i in range(4)]
    out += [at('seen', 1.22, 'whoosh_1', 'hit', -3, cut=.7, label='the thumb pushes'), at('seen', 1.52, 'rattle_1', 'foley', -7, cut=.9, label='everything slides'), at('seen', 2.12, 'crash_1', 'foley', -9, cut=.55, fade_out=.2, label='over the edge')]
    sky = lambda t, n, db=-3, label='fireworks', **k: at('enough', t, n, 'hit', db, label=label, **k)
    out += [sky(.06, 'rocket_1', -8), sky(.26, 'fw_3', 1, with_=[cue(.06, 'fw_1', 'hit', -4)]), at('enough', .56, 'gasps_2', 'voice', -12, cut=.9, label='a whole street says oh'), sky(.80, 'fw_2', -3, pan=.5), sky(1.20, 'fw_1', -2, pan=-.5), sky(1.62, 'fw_crackle', -7, label='the sparks let go')]
    out += [at('enough', s, f'e_switch_{i % 2 + 1}', 'hit', -1 - .5 * i, cut=.3, label='a light goes out') for i, (s, _) in enumerate(Show.LAST)]
    out += [at('climb', .12 + .30 * i, ('clang_2', 'cloth_1')[i % 2], 'foley', -13, cut=.22, label='up the post') for i in range(5)]
    out += [at('line', .05, 'e_flag', 'foley', -8, cut=1.2, fade_out=.2, label='washing in the wind')]
    out += [at('church', .10, 'tile_4', 'foley', -6, cut=.3, label='a slate'), at('church', .60, 'pant_1', 'voice', -7, cut=.8, fade_out=.1, label='nearly there')]
    out += [at('scrolling', .76, 'squeak_1', 'foley', -9, cut=.35, label='your hand on the glass')]
    out += [at('here', .10, 'e_wind', 'foley', -26, cut=2.3, fade_out=.6, label='nobody moves')]
    out += [at('long', s, f'e_switch_{i % 2 + 1}', 'hit', -3 - (i % 2), cut=.4, pan=(-.2, .3, -.5, .1, .5)[i], label='a light comes back') for i, (_, s) in enumerate(Street.BACK_ON)] + [at('long', 3.62, 'fewclaps', 'voice', -16, cut=.58, fade_out=.2, label='upstairs')]
    out += [foot('again', 1.05 + .17 * i, -9 - .5 * i) for i in range(7)] + [at('again', 2.45, 'breaker_1', 'hit', -3, cut=.6, label='the light goes out')]
    # what else you would hear if you stood there
    out += [bed(AT['bakery'], AT['swipe'], 'town', -48), bed(AT['climb'] + 1.8, AT['hi'], 'e_wind', -44), bed(AT['hi'], AT['scrolling'], 'room', -52), at('town_', 1.6, 'murmur', 'voice', -16, anchor='start', cut=1.4, fade_in=.3, fade_out=.3, label='everybody to their places'), at('above', 1.7, 'e_boom', 'hit', -10, label='another street up there'),
            at('bakery', 2.7, 'gasps_1', 'voice', -12, label='the shop is gone'), at('swipe', .35, 'e_boom', 'hit', -3, label='a thumb'), at('swipe', .7, 'screams_1', 'voice', -8, label='the whole street'), at('something', .5, 'pant_1', 'voice', -11, cut=.8, label='he holds on'), at('gave', 2.1, 'cheer_2', 'voice', -11, anchor='start', cut=1.3, fade_in=.1, fade_out=.4, label='fifty people'), at('seen', .7, 'gulp_1', 'voice', -14, cut=.5, label='everybody waits'),
            at('climb', .25, 'pant_1', 'voice', -11, cut=1.3, label='you climb'), at('church', .3, 'whoosh_low', 'whoosh', -5, label='very high'), at('hi', .55, 'breath', 'voice', -9, anchor='start', cut=.55, label='you breathe on the glass'), at('here', 1.3, 'gasps_1', 'voice', -14, label='the street looks up'), at('long', 2.9, 'cheer_2', 'voice', -15, anchor='start', cut=1.3, fade_in=.4, fade_out=.4, label='very careful joy'), at('again', .55, 'laugh_1', 'voice', -15, cut=.8, fade_out=.2, label='relief')]
    return PACE.cues(out)


def music():
    """The music of a show that is afraid you will leave. When nobody looks, there is none."""
    from music import tune
    s = lambda shot, t: AT[shot] + t
    return [tune(s('town_', .48), s('above', .05), 'mascot', 0, fade=(.02, .1), end='cut', room='street'), tune(s('above', .10), s('above', 3.5), 'mascot', -5, at=2.6, how='far', fade=(.4, .1), end='cut', room='street'), tune(s('bakery', .02), s('swipe', .05), 'mascot', -1, at=6.2, end='stop'),
            tune(s('gave', .02), s('seen', 1.42), 'rock', 1, end='stop'), tune(s('enough', .02), s('enough', 1.95), 'final', 1, end='stop'), tune(s('climb', .02), s('hi', .02), 'facing', 1, at=1., end='cut', room='field'),
            tune(s('scrolling', .5), s('again', .10), 'piano', -1, fade=(1.2, .1), end='cut', room='street'), tune(s('again', .75), s('again', 2.42), 'mascot', 0, end='stop')]

