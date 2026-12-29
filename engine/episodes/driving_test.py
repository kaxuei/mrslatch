"""Getaway driving test: you robbed the bank, and your driver is in the middle of his driving test."""
import copy
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np
from mathutils import Matrix
from mathutils import Vector as V

import cutouts
import fire
import folk
import pace
import props
import town
import voice
from acting import Act, alive, arm, drive, pose, sit, stand
from pixel import Skin, pal, slab
from robbing_the_bank import CAST, Clerk, Eyes, Robber, lolly, mask_skin, sandwich
from stage import N, P, SM, Actor, power, shine
from cars import CREAM
from folk import loft
from pixel import Part
from town import AMBER, BRASS, CHROME, KERB, MID, ZEBRA, Car, Town, about, again, body, learner, letters, poly

A = np.array
S, F = lambda **q: q, folk.feel
WHO = town.people()
TALK = ('press', 'ah', 'ee', 'oo')
OFF = lambda f: {**f, 'mask': None}                             # no mask at all
UPHAIR = lambda f: {**f, 'mask': 0}                             # the mask sits on the hair
said = lambda name, rest='press': voice.mouth(FILM, LINES[NAMES[name]], 0, rest)
step = lambda t, n=12: math.floor(t * n + 1e-6) / n             # people change 12 times a second
frame = lambda t, n=12: int(math.floor(t * n + 1e-6))
grow = lambda t, a, b: SM((t - a) / (b - a))


# ---------- what they carry ----------
def clipboard():
    s = Skin(17, 23, 3)
    s.tone(np.clip(.7 - s.y / 50, 0, 1), pal('3a2010', '6a4020', '9a6a3a'), .3)
    page = (s.x > 1) & (s.x < 15) & (s.y > 3) & (s.y < 21)
    s.c[page], s.glow[page] = pal('f6f0e0')[0], .1
    s.c[page & (s.y % 3 == 0) & (s.x > 5) & (s.x < 14)] = pal('6a6470')[0]
    s.c[page & (s.y % 3 != 2) & (s.x > 2) & (s.x < 5) & (s.y > 5)] = pal('3a9a4a')[0]
    s.c[(abs(s.x - 8) < 4) & (s.y < 4)] = CHROME[3]
    return s


def megaphone():
    """It points to the right."""
    s = Skin(34, 24, 3)
    x, y = s.x, s.y
    s.a = (abs(y - 10) < 2.6 + np.clip(x - 8, 0, 30) * .32) & (x > 3) & (x < 31) | (x > 29) & (x < 33) & (abs(y - 10) < 11) | (abs(x - 13) < 2) & (y > 10) & (y < 22) | (x < 5) & (abs(y - 10) < 3.4)
    s.tone(np.clip(.85 - y / 26, 0, 1), pal('8f99a8', 'c3cbd0', 'eceee8', 'ffffff'), .3)
    q = (x > 29) | (x > 11) & (x < 15) & (y > 13) | (x < 5)
    s.c[q] = pal('c8281e')[0]
    return s


def megaphone_front():
    """It points at you."""
    s = Skin(26, 28, 3)
    R = np.hypot(s.x - 12.5, s.y - 12.5)
    s.a = (R < 12.6) | (abs(s.x - 12.5) < 2) & (s.y > 12)
    s.tone(np.clip(.95 - R / 16, 0, 1), pal('10141c', '3a4250', '8f99a8', 'c3cbd0'), .3)
    s.tone(np.clip(R / 13, 0, 1), pal('10141c', '2a3038', '6a7480', 'dfe4e4'), .3, R < 10.5)
    s.c[(R > 10.4) & (R < 12.7) | (s.y > 25)] = pal('c8281e')[0]
    return s


YARN = pal('d8385a', 'f0b84a', '3f8a86', 'e6dcc4', '7a5a9a')          # one stripe after the other, for as long as she lives


def knitted(s, along, across, i=0):
    """Stitches: small slanted steps, a lighter middle, a new color every 18 centimetres."""
    c = YARN[(along // 15 + i) % 5]
    s.c[:] = c * (1.02 - .22 * abs(across) - .20 * ((along + abs(np.round(across * 6)).astype(int)) % 3 == 0) + .10 * ((along % 15) == 0))[..., None]


def needles():
    """Two needles, and the scarf hangs down from them to the ground. There it goes on: Knit."""
    s = Skin(56, 101, 3)
    x, y = s.x - 16, s.y
    bend = 2.6 * np.sin(y / 15.) * np.clip((y - 14) / 30, 0, 1) + 15 * np.clip((y - 62) / 38, 0, 1) ** 2.2      # soft wool: it sways, and at the bottom it turns to where it is pulled from
    wide = 6.6 + 1.6 * np.clip((y - 80) / 20, 0, 1)
    wool = (abs(x - 11.5 - bend) < wide) & (y > 9) & (y < 96)
    s.a = wool | (abs(x - 3 - y * .7) < .9) & (y < 14) | (abs(x - 20 + y * .7) < .9) & (y < 14)
    k = Skin(56, 101, 3)
    knitted(k, y, (x - 11.5 - bend) / wide)
    s.c[:] = pal('fff0cf')[0]
    s.c[wool] = k.c[wool]
    return s


class Knit:
    """The rest of it: three metres that lie on the ground and come along behind her, over the kerb and round the corner."""
    def __init__(self, n=29, step=.118):
        self.n, self.step, self.o = n, step, []
        for i in range(n):
            s = Skin(13, 13, 3)
            s.c[:] = s.c * 0 + YARN[(i + 2) % 5] * (1.02 - .22 * abs(s.y - 6) / 6.6 - .20 * ((s.x + abs(s.y - 6)) % 3 == 0))[..., None]
            if i == n - 1:                                         # the fringe
                s.a = (s.x < 6) | (s.y % 3 > 0)
            self.o.append(slab(f'knit{i}', s, (0, 0, 0), .020, pixel=P))

    def put(self, x, y):
        """x, y: where it reaches the ground, just under her hands."""
        d = np.arange(0, 6, .02)
        Y = y + d
        turn = np.clip(Y - 1.34, 0, None)                          # on the pavement it lies the way she came
        a = np.clip(turn / .34, 0, math.pi / 2)
        X = x + .17 * np.sin(np.clip(d / 1.0, 0, 1) * math.pi) + .07 * np.sin(Y * 5.2) * np.clip(d - .7, 0, 1) - .34 * (1 - np.cos(a)) - np.clip(turn - .34 * math.pi / 2, 0, None)
        Y = np.where(turn > 0, 1.34 + .34 * np.sin(a) + .05 * np.sin(np.clip(turn - .53, 0, None) * 5), Y)
        Z = np.interp(Y, (1.07, 1.17), (.018, .160))
        Z = Z + np.interp(d, (0, .05, .10, .16), (.07, .035, .010, 0))     # it comes down from her hands and bends round, in one piece
        q = np.stack([X, Y, Z], 1)
        run = np.append(0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1)))
        at = lambda s: np.array([np.interp(s, run, q[:, k]) for k in range(3)])
        for i, o in enumerate(self.o):
            a, b = at(i * self.step), at((i + 1) * self.step + .03)
            v = b - a
            way, up = math.atan2(v[1], v[0]), math.atan2(v[2], math.hypot(v[0], v[1]))
            m = (a + b) / 2 + 13 * P / 2 * np.array([math.sin(way), -math.cos(way), 0])
            o.hide_render, o.location = False, (m[0], m[1], m[2] + .003 * (i % 2))
            o.rotation_euler = (math.radians(-90), -up, way)


def swag():
    """The bag. It looks full. It is not."""
    s = Skin(30, 38, 5)
    x, y = s.x, s.y
    wide = np.where(y < 6, 6, np.where(y < 9, 4, 6 + np.sqrt(np.clip(y - 9, 0, 30)) * 1.65))
    s.a = abs(x - 14.5 + np.sin(y * .5) * .6) < wide
    s.tone(np.clip(.70 - (y / 38) * .3 - abs(x - 12) / 60 + (s.blotch(5, 3) - .5) * .5, 0, 1), pal('5a4a30', '8f774c', 'c0a472', 'e8d2a0', 'fff0cc'), .4)
    s.c[(y > 6) & (y < 9)] = pal('8a2a1c')[0]
    s.c[letters(s, '$', 14.5, 24, 19)] = pal('2a1c10')[0]
    return s


def sack(w, h):
    """The same bag from close by, all around."""
    s = Skin(w, h, 5)
    s.tone(np.clip(.62 + (s.blotch(9, 3) - .5) * .5 + (s.blotch(3, 4) - .5) * .2 + .10 * ((s.x + s.y) % 2) - .3 * np.exp(-((s.y - h * .335) / 6) ** 2), 0, 1), pal('5a4a30', '8f774c', 'c0a472', 'e8d2a0', 'fff0cc'), .4)
    s.c[s.y < h * .10] *= .35                                      # inside it is dark
    rope = abs(s.y - h * .335) < h * .02
    s.tone(np.clip(.7 - .4 * ((s.x + s.y) % 5 < 2), 0, 1), pal('4a120c', '8a2a1c', 'c04a34'), .3, rope)
    for X in (.12, .62):
        s.c[letters(s, '$', w * X, h * .63, round(h * .34))] = pal('2a1c10')[0]
    patch = (abs(s.x - w * .37) < h * .09) & (abs(s.y - h * .70) < h * .08)
    s.tone(np.clip(.6 + (s.blotch(4, 5) - .5) * .5, 0, 1), pal('4a3a5a', '6e5a80', '9a86ac'), .4, patch)
    s.c[patch & ((abs(abs(s.x - w * .37) - h * .09 + 1.5) < 1) | (abs(abs(s.y - h * .70) - h * .08 + 1.5) < 1)) & ((s.x + s.y) % 4 < 2)] = pal('f0e0c0')[0]
    s.rough[:] = .9
    return s


def ticket(n='95'):
    s = Skin(16, 18, 2)
    s.c[:], s.glow[:] = pal('fff4dc')[0], .15
    s.c[letters(s, n, 8, 9, 13)] = pal('1a1418')[0]
    return s


THINGS = {'you': (('bag', swag), ('sign', learner)), 'examiner': (('list', clipboard),), 'chief': (('horn', megaphone), ('mouthpiece', megaphone_front)), 'gran': (('wool', needles),), 'kid': (('pop', lolly),), 'guard': (('lunch', sandwich),), 'red': (('bag', swag), ('no', ticket))}


def person(k, cls=Robber, **q):
    """How to make somebody. Everybody could wear the mask, and most of them do sooner or later."""
    def make():
        things = {n: slab(f'{k}_{n}', f(), (0, 0, 0), .014, pixel=P if n in ('sign', 'bag') else .0165 if n == 'lunch' else .0105) for n, f in THINGS.get(k, ())}
        return cls(name=k, **{**WHO.get(k, {}), **q}, far=True, things=things)
    return cutouts.known(make, {**WHO.get(k, {}), **q, 'is': cls}, THINGS.get(k, ()))


def near_leg(s):
    """Only the leg on our side. It comes round in front of whoever carries him."""
    y, x = np.mgrid[:s.a.shape[0], :s.a.shape[1]]
    q = copy.copy(s)
    q.a = s.a * ((x >= 78) & (y >= 102) & (x < np.interp(y, (102, 110, 120, 123), (96, 100, 106, 116))) & (s.c[..., 0] < 1.5 * s.c[..., 1] + .02))       # his coat is red, the leg is grey
    return q


# ---------- how they sit, run, wave ----------
each = lambda name, p, face, much=1.: folk.talk(name, p, face, TALK, much)
cycle = lambda name, n, make, face: {f'{name}{i}': (make(i / n), face) for i in range(n)}
ON = S(mask=1)
hang = lambda yaw, side='R', up=-.38: {'bag': (side, (0, -.02, up), -yaw, 0)}      # the bag hangs from a fist

# you
bag_run = lambda ph: pose(folk.run(ph), yaw=58, R=arm(-30 - 10 * math.cos(6.283 * ph), 14, 34, 10), rc=.95, held=hang(58))
hold = lambda yaw: {'sign': ('LR', (0, -.035, -.10), -yaw, 0)}
BOARD = S(L=arm(2, 9, 78, 10, -40), R=arm(2, 9, 78, 10, -40), lc=.7, rc=.7)
MULE = pose({}, lean=24, hips=.625, nod=-16, hipturn=0, l=(.13, -.13, 0), r=(-.12, .14, 0), L=arm(4, 26, 84, 8, -50), R=arm(4, 26, 84, 8, -50), lc=.8, rc=.8)
YOU = {
    **cycle('run', 8, bag_run, ON),
    'leap': (S(yaw=66, lean=30, nod=-24, hips=.72, arms={'L': arm(118, 12, 22, 0, 60), 'R': arm(104, 8, 18, 0, 60)}, curl={'L': 'spread', 'R': .95}, feet={'L': (.06, .46, .16), 'R': (-.06, -.24, .20)}, toes={'L': -62, 'R': 6}, held=hang(66), cloth=(.10, .02), hair=(.05, 0)), ON),
    'dive': (S(yaw=80, lean=4, nod=-34, hips=.71, arms={'L': arm(164, 8, 12), 'R': arm(172, 6, 8)}, curl={'L': 'spread', 'R': .95}, feet={'L': (.06, .12, .02), 'R': (-.06, .26, .12)}, toes={'L': -62, 'R': -62}, cloth=(.10, 0), hair=(.05, 0)), ON),
    **{f'kick{i}': (S(yaw=80, lean=2, nod=-30, hips=.71, arms={'L': arm(164, 8, 12), 'R': arm(172, 6, 8)}, feet={'L': (.06, y, z), 'R': (-.06, .30 - y, .36 - z)}, toes={'L': -40, 'R': -40}, cloth=(.04, .01 * i)), ON) for i, (y, z) in enumerate(((-.14, .26), (.10, .20), (.36, .12), (.12, .20)))},
    'peek': (sit(yaw=66, lean=17, nod=-6, L=(.17, -.36, .84), R=(-.19, -.34, .84), lc=.75, rc=.75, tilt=2), ON),
    'peek2': (sit(yaw=60, lean=20, look=-26, nod=-4, tilt=7, side=-4, slope=4, L=(.17, -.36, .84), R=(-.19, -.34, .84), lc=.75, rc=.75), ON),
    'back': (sit(yaw=6, look=-86, twist=-14, lean=4, nod=-4, L=arm(-16, 30, 44, -10, 44), R=(-.16, -.34, .80), rc=.8), UPHAIR(F('panic'))),       # looks behind
    'sink': (sit(yaw=54, look=8, lean=-10, hips=.41, shrug=.035, nod=12, L=arm(34, 4, 112, 36, 40), R=arm(30, 4, 118, 40, 40), lc=.9, rc=.9), UPHAIR(F('nervous'))),
    'howl': (sit(yaw=70, lean=34, nod=-26, L=arm(96, 20, 30, 0, 60), R=arm(82, 24, 40, 0, 60), lc='spread', rc='spread', hair=(.05, 0), cloth=(.03, 0)), UPHAIR(F('terror'))),
    'clap0': (stand(1, yaw=30, lean=3, L=arm(42, 12, 90, 10), R=arm(42, 12, 90, 10), lc=.12, rc=.12), UPHAIR(F('confused', 'smile'))),
    'clap1': (stand(1, yaw=30, lean=4, nod=5, tilt=-3, L=arm(44, 6, 92, 36), R=arm(44, 6, 92, 36), lc=.12, rc=.12), UPHAIR(F('confused', 'smile'))),
    **cycle('trudge', 10, lambda ph: pose(folk.walk(ph, .17, 7, .3), yaw=-74, look=0, nod=20, shrug=-.02, held=hold(-74), **BOARD), UPHAIR(F('sad', 'press'))),
    'front': (sit(yaw=4, lean=14, nod=-6, L=(.18, -.33, .86), R=(-.18, -.33, .86), lc=.75, rc=.75), UPHAIR(F('nervous'))),
    'spin': (S(yaw=74, lean=-14, hips=.60, nod=8, twist=-12, slope=-8, side=-5, held=hold(74), arms={'L': arm(40, 12, 70, 10, -30), 'R': arm(40, 12, 70, 10, -30)}, curl={'L': .7, 'R': .7}, feet={'L': (.16, -.30, .06), 'R': (-.14, .16, 0)}, toes={'L': 24, 'R': 0}, cloth=(-.09, .05), hair=(-.05, .02)), UPHAIR(F('shock'))),
    'lost': (stand(1, yaw=-24, look=-8, nod=0, held=hold(-24), **BOARD), UPHAIR(F('shock', 'press'))),
    'lost2': (stand(1, yaw=-24, look=0, nod=22, lean=6, shrug=-.015, held=hold(-24), **BOARD), UPHAIR(F('sad', 'press'))),                               # reads the board
    'hear': (stand(1, yaw=-24, look=-30, nod=-2, shrug=.02, held=hold(-24), **BOARD), UPHAIR(F('shock', 'press'))),
    'see': (S(yaw=-22, look=-44, lean=-10, twist=10, nod=-2, hips=.66, sway=(.03, -.02), held=hold(-22), arms={'L': arm(4, 9, 92, 12, -40), 'R': arm(4, 9, 92, 12, -40)}, curl={'L': .8, 'R': .8}, feet={'L': (.14, -.06, 0), 'R': (-.10, .10, 0)}, toes={'R': -14}, cloth=(-.03, .02)), UPHAIR(F('shock'))),
    'oof': (pose(MULE, yaw=68, lean=40, hips=.555, nod=-28, l=(.12, -.32, 0), cloth=(.05, 0), hair=(.04, 0)), UPHAIR(F('shock'))),
    'mule': (pose(MULE, yaw=62), UPHAIR(F('tired'))),
    'mule2': (pose(MULE, yaw=30, look=-10, lean=22, nod=-10, tilt=7), UPHAIR(F('tired', 'pout'))),
    'signal': (pose(MULE, yaw=22, look=-14, lean=20, nod=-10, tilt=3, side=5, slope=6, R=arm(4, 88, 4, 0, 80), rc=.05), UPHAIR(F('tired')))}

# the one who drives
DRIVER = {
    'wait': (drive(lean=6, nod=3), OFF(F('nervous'))),
    'jump': (sit(yaw=64, look=60, lean=-14, hips=.53, nod=-8, twist=10, shrug=.03, L=arm(70, 48, 84, -40), R=arm(76, 40, 70, -30), lc='spread', rc='spread', hair=(.03, 0)), OFF(F('terror'))),
    'jump2': (drive(yaw=60, look=70, lean=-4, twist=8, shrug=.03, nod=-2), OFF(F('panic'))),
    'go0': (drive(lean=13, nod=-8, shrug=.02), OFF(F('panic'))), 'go1': (drive(lean=16, nod=-5, look=10, shrug=.03, tilt=3), OFF(F('panic', 'grit'))),
    'check': (drive(yaw=70, look=-16, nod=-14, lean=7), OFF(F('nervous', 'press'))),
    'brake': (drive(lean=38, nod=-34, hips=.50, shrug=.03, L=(.13, -.36, .90), R=(-.13, -.36, .88), hair=(.05, 0)), OFF(F('terror'))),
    'f_go': (drive(yaw=4, lean=12, nod=0, shrug=.02), OFF(F('panic', 'press'))), 'f_look': (drive(yaw=4, look=-26, lean=12, nod=2, tilt=-4), OFF(F('nervous'))), 'f_sorry': (drive(yaw=4, look=26, lean=12, nod=-4, tilt=5, shrug=.03), OFF(F('nervous', 'grit'))),
    'hope': (stand(-1, yaw=-40, lean=8, hips=.665, nod=-8, shrug=.03, L=arm(52, 4, 128, 26), R=arm(52, 4, 128, 26), lc='fist', rc='fist'), OFF(F('hopeful', 'press'))),
    'cry': (stand(-1, yaw=-24, lean=2, hips=.65, nod=-12, tilt=8, L=arm(58, 26, 138, -4), R=arm(58, 26, 138, -4), lc='rest', rc='rest'), OFF(F('crying'))),
    'yay': (S(yaw=10, hips=.735, lean=-10, side=4, slope=-6, nod=-16, arms={'L': arm(168, 24, 16), 'R': arm(158, 34, 34)}, curl={'L': 'spread', 'R': 'fist'}, feet={'L': (.12, .10, .16), 'R': (-.08, .0, .08)}, toes={'L': -50, 'R': -40}, cloth=(-.02, .02)), OFF(F('joy'))),
    **cycle('dash', 8, lambda ph: pose(folk.run(ph), yaw=78, L=arm(64, 38, 26, -10), R=arm(56, 46, 34, -10), lc='spread', rc='spread'), OFF(F('joy'))),
    'leap': (S(yaw=80, lean=20, nod=0, tilt=10, hips=.70, twist=8, arms={'L': arm(88, 24, 22, 30), 'R': arm(78, 22, 30, 30)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.08, .02, .10), 'R': (-.07, .30, .20)}, toes={'L': -30, 'R': -50}, cloth=(-.04, .02)), OFF(F('joy'))),
    'hug': (stand(-1, yaw=80, lean=17, nod=4, tilt=15, hips=.672, twist=10, L=arm(78, 14, 48, 62), R=arm(66, 10, 56, 58), lc=.35, rc=.35, feet={'L': (.10, .13, 0), 'R': (-.09, -.10, 0)}), OFF(F('joy', 'wobble'))),
    'hug2': (stand(-1, yaw=80, lean=14, nod=10, tilt=19, hips=.660, twist=12, shrug=.02, L=arm(76, 12, 54, 64), R=arm(64, 8, 62, 60), lc=.3, rc=.3, feet={'L': (.10, .13, 0), 'R': (-.09, -.10, 0)}), OFF(F('joy', 'smile'))),
    'king0': (sit(yaw=24, lean=-4, nod=-8, tilt=3, L=arm(150, 36, 40, -30), R=arm(158, 30, 30, -20), lc='fist', rc='fist'), OFF(F('joy'))),
    'king1': (sit(yaw=18, lean=-8, hips=.49, nod=-16, tilt=-4, slope=5, L=arm(166, 28, 12), R=arm(146, 44, 24, -30), lc='spread', rc='spread'), OFF(F('joy', 'scream')))}

# the one who judges
clip = lambda yaw: {'list': ('L', (.02, -.02, -.06), -yaw, -12)}
CLIP = lambda yaw: S(L=arm(34, 5, 86, 26, -50), lc='grip', held=clip(yaw))
EXAM = {
    'write0': (sit(yaw=70, nod=18, look=4, **CLIP(70), R=arm(36, 7, 84, 24, 40), rc='pinch'), OFF(F('strict'))),
    'write1': (sit(yaw=70, nod=20, look=4, tilt=2, **CLIP(70), R=arm(32, 8, 76, 26, 40), rc='pinch'), OFF(F('strict'))),
    'watch': (sit(yaw=54, nod=16, look=6, L=arm(58, 14, 104, 58, 30), R=arm(20, 8, 76, 30, 60), lc='fist'), OFF(F('bored'))),
    **each('very', sit(yaw=60, nod=0, look=-14, tilt=8, side=-3, **CLIP(60), R=arm(38, 18, 118, -6, 10), rc='pinch'), OFF(F('kind')), .8),
    **each('safe', sit(yaw=34, look=-6, nod=-6, lean=10, side=-8, slope=6, L=arm(18, 8, 70, 30, 60), R=arm(28, 40, 112, -62), rc='point'), OFF(F('strict')), .6),
    'slap': (sit(yaw=78, lean=20, twist=-14, nod=4, L=arm(82, 4, 12, 0, 88), R=arm(24, 8, 70, 24, 40), lc=.05), OFF(F('calm'))),
    'float': (sit(yaw=66, lean=18, nod=2, tilt=-5, **CLIP(66), R=arm(40, 8, 84, 24, 40), rc='pinch', hair=(.02, 0)), OFF(F('bored'))),
    'f_write': (sit(yaw=0, nod=16, **CLIP(0), R=arm(34, 8, 88, 34, 30), rc='pinch'), OFF(F('strict'))), 'f_up': (sit(yaw=0, nod=-2, look=-10, tilt=4, **CLIP(0), R=arm(38, 20, 118, -4), rc='pinch'), OFF(F('kind'))),
    'stamp0': (stand(1, yaw=34, nod=14, **CLIP(34), R=arm(66, 24, 98, 10), rc='fist'), OFF(F('strict'))),
    'stamp1': (stand(1, yaw=34, nod=20, lean=8, **CLIP(34), R=arm(34, 6, 78, 28, 40), rc='fist'), OFF(F('strict'))),
    **each('passed', stand(1, yaw=30, tilt=6, nod=-6, look=10, **CLIP(30), R=arm(26, 46, 104, -52), rc='thumb'), OFF(F('happy', 'smile'))),
    'masked': (drive(lean=2, nod=0, yaw=78), ON)}

# the police
horn = lambda yaw, side='R': {'horn' if abs(yaw) > 40 else 'mouthpiece': (side, (.045 if abs(yaw) > 40 else 0, -.03, -.035 if abs(yaw) > 40 else -.06), -yaw, 0)}
CHIEF = {**each('mega', S(yaw=74, lean=16, nod=-6, twist=-6, hips=.70, arms={'R': arm(58, 20, 108, 26), 'L': arm(82, 10, 12, 0, 80)}, curl={'R': .9, 'L': 'point'}, held=horn(74)), OFF(F('angry')), .5),
         **each('f_mega', S(yaw=26, lean=12, nod=-4, side=-4, arms={'R': arm(58, 24, 104, 26), 'L': arm(30, 58, 60, -50)}, curl={'R': .9, 'L': 'point'}, held=horn(26)), OFF(F('angry')), .5),
         'low': (S(yaw=62, lean=6, nod=6, tilt=9, slope=-5, arms={'R': arm(10, 12, 58, 14), 'L': arm(48, 22, 134, 10)}, curl={'R': .9, 'L': 'rest'}, held=horn(62)), OFF(F('confused'))),
         'nod0': (S(yaw=62, lean=4, nod=-6, arms={'R': arm(10, 12, 58, 14), 'L': arm(10, 10, 40, 14)}, curl={'R': .9}, held=horn(62)), OFF(F('strict'))),
         'nod1': (S(yaw=62, lean=9, nod=22, arms={'R': arm(10, 12, 58, 14), 'L': arm(12, 10, 44, 14)}, curl={'R': .9}, held=horn(62)), OFF(F('proud'))),
         'f_wait': (S(yaw=6, lean=10, nod=4, tilt=14, side=9, slope=8, arms={'R': arm(12, 14, 62, 10), 'L': arm(66, 14, 138, 12)}, curl={'R': .9, 'L': 'fist'}, held=horn(6)), OFF(F('bored'))),
         'f_look': (S(yaw=6, look=-30, lean=10, nod=2, tilt=10, side=8, slope=7, arms={'R': arm(12, 14, 62, 10), 'L': arm(66, 14, 138, 12)}, curl={'R': .9, 'L': 'fist'}, held=horn(6)), OFF(F('tired')))}
HIPS = S(L=arm(-20, 40, 76, 66), R=arm(-20, 40, 76, 66), lc='fist', rc='fist')
CHIEF2 = {'stand': (stand(1, yaw=-62, look=0, **HIPS), OFF(F('confused'))),
          'huh': (S(yaw=-74, lean=-14, nod=-4, hips=.665, sway=(0, -.04), arms={'L': arm(10, 56, 44, -50), 'R': arm(16, 58, 50, -50)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.10, .16, 0), 'R': (-.10, -.16, 0)}, toes={'R': 18}, cloth=(-.05, 0)), OFF(F('shock'))),
          'aww': (stand(-1, yaw=-74, lean=8, nod=8, tilt=-14, L=arm(66, 14, 62, 60), R=arm(54, 10, 72, 56), lc=.3, rc=.3), OFF(F('joy', 'smile'))),
          'pat': (stand(-1, yaw=-74, lean=8, nod=8, tilt=-14, L=arm(66, 22, 50, 46), R=arm(54, 10, 72, 56), lc=.1, rc=.3), OFF(F('joy', 'smile'))),
          'fly': (sit(yaw=60, lean=-8, nod=-12, shrug=.03, L=arm(120, 34, 50, -30), R=arm(112, 42, 62, -40), lc='spread', rc='spread'), OFF(F('terror'))),
          **cycle('march', 8, lambda ph: pose(folk.walk(ph, .25, -4, 1.25), yaw=76, nod=-8, lc='fist', rc='fist'), OFF(F('joy', 'laugh')))}
COP = {'stand': (stand(-1, yaw=-66, nod=2, L=arm(-16, 16, 40, 30), R=arm(-16, 16, 40, 30), lc='fist', rc='fist'), OFF(F('kind', 'smile'))),
       **{f'clap{i}': (stand(-1, yaw=-66, nod=4 * i, tilt=5 - 3 * i, side=3, L=arm(48, 12 - 7 * i, 88, 12 + 22 * i), R=arm(48, 12 - 7 * i, 88, 12 + 22 * i), lc=.12, rc=.12), OFF(F('happy', 'smile'))) for i in (0, 1)},
       'drive': (drive(yaw=78, lean=2, nod=0), OFF(F('strict'))), 'yes': (drive(yaw=78, lean=4, nod=20), OFF(F('proud'))), 'f_drive': (drive(yaw=4, lean=2, nod=0), OFF(F('strict'))), 'f_bored': (drive(yaw=4, lean=4, nod=10, tilt=10, side=5), OFF(F('tired'))),
       'fly': (sit(yaw=72, lean=-12, nod=-14, shrug=.03, L=arm(128, 26, 44, -20), R=arm(116, 36, 58, -30), lc='spread', rc='spread', hair=(-.06, 0)), OFF(F('terror'))),
       **cycle('lift', 8, lambda ph: pose(folk.walk(ph, .17, 1), yaw=76, look=0, nod=-10, L=arm(164, 14, 26), R=arm(156, 16, 34), lc=.3, rc=.3), OFF(F('happy')))}

# the street
wool = lambda yaw: {'wool': ('LR', (0, -.03, -.93), -yaw, 0)}
KNIT = lambda i=0: S(L=arm(34, 8, 92 + 8 * i, 26, 20), R=arm(34, 8, 100 - 8 * i, 26, 20), lc=.8, rc=.8)
GRAN = {**cycle('go', 10, lambda ph: pose(folk.walk(ph, .11, 4), yaw=-78, look=0, nod=14, **KNIT(int(ph * 4) % 2), held=wool(-78)), OFF(F('calm'))),
        **each('thank', stand(1, yaw=-100, look=-14, twist=-10, nod=-6, tilt=8, L=arm(56, 8, 88, 24, 20), R=arm(40, 46, 96, -62), lc=.8, rc=.12, held={'wool': ('L', (-.02, -.03, -1.02), 100, 0)}), OFF(F('kind'))),
        **{f'knit{i}': (stand(1, yaw=-12, nod=16, tilt=3 * i, **KNIT(i), held=wool(-12)), OFF(F('calm' if i else 'kind'))) for i in (0, 1)}}
pop = lambda yaw: {'pop': ('R', (0, -.02, -.03), -yaw, 0)}
KID = {**cycle('go', 10, lambda ph: pose(folk.walk(ph, .19, 2), yaw=76, look=-34, R=arm(48, 12, 104, 6), rc=.85, held=pop(76)), OFF(F('bored'))),
       'lick': (stand(1, yaw=26, look=-6, nod=-4, R=arm(50, 10, 116, 26), rc=.85, held=pop(26)), OFF(F('blank', 'tongue'))),
       'up': (stand(1, yaw=30, look=0, nod=-34, lean=-8, R=arm(8, 16, 62, 4), L=arm(8, 18, 40), rc=.85, held=pop(30)), OFF(F('shock')))}
bun_ = {'lunch': ('L', (.0, -.03, -.05), -8, 0)}
eats = lambda bend, **q: stand(1, yaw=10, L=arm(46, 10, bend, 30, 10), lc=.55, held=bun_, **q)
GUARD = {'chew0': (eats(114, nod=8, look=12), OFF(F('bored', 'oo'))), 'chew1': (eats(104, nod=4, look=12, tilt=2), OFF(F('bored', 'press'))),
         'wave0': (eats(100, look=20, tilt=5, R=arm(10, 66, 70, -84), rc=.05), OFF(F('kind'))), 'wave1': (eats(100, look=20, tilt=3, R=arm(10, 66, 106, -84), rc=.05), OFF(F('kind')))}
QUEUE = {**{f'bye{i}': (stand(-1, yaw=32, look=18, tilt=4 - 3 * i, R=arm(8, 64, 72 + 34 * i, -84), rc=.05), ON) for i in (0, 1)}, 'want': (stand(1, yaw=44, **HIPS), ON), 'tilt': (stand(1, yaw=30, look=10, tilt=16, side=4, L=arm(10, 8, 40, 30), R=arm(-10, 10, 30)), ON),
         'cross': (stand(-1, yaw=24, nod=4, L=arm(34, 10, 98, 74, 10), R=arm(28, 12, 102, 78, 10), lc=.4, rc=.4), ON)}

# number 95
RED = {**cycle('run', 8, lambda ph: pose(folk.run(ph), yaw=70, R=arm(-30 - 10 * math.cos(6.283 * ph), 14, 34, 10), rc=.95, held=hang(70)), ON),
       'leap': (S(yaw=74, lean=22, nod=-16, hips=.74, arms={'L': arm(104, 16, 20, 0, 60), 'R': arm(96, 18, 26, 0, 60)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.14, -.10, .42), 'R': (-.14, .36, .30)}, toes={'L': 10, 'R': -60}, cloth=(.10, 0), hair=(.04, 0)), ON),
       **{f'ride{i}': (sit(yaw=66, hips=.56, lean=16 + 3 * i, nod=-10, L=arm(70, 6, 58, 36), R=arm(66, 6, 62, 36), lc=.8, rc=.8, l=(.19, -.42, .36), r=(-.19, -.42, .36), held={'no': ('R', (.02, -.04, -.10), -66, 0)}), ON) for i in (0, 1)},
       'point': (sit(yaw=66, hips=.57, lean=22, nod=-8, twist=-12, L=arm(98, 4, 6, 0, 80), R=arm(66, 6, 62, 36), lc='point', rc=.8, l=(.19, -.42, .36), r=(-.19, -.42, .36)), ON)}
CASTING = {'you': (person('you'), YOU), 'learner': (person('learner'), DRIVER), 'examiner': (person('examiner'), EXAM), 'chief': (person('chief', lower=False), CHIEF), 'chief2': (person('chief'), CHIEF2), 'cop': (person('cop'), COP), 'cop2': (person('cop2'), COP),
           'gran': (person('gran'), GRAN), 'kid': (person('kid'), KID), 'red': (person('red'), RED), 'guard': (person('guard', **{**WHO['chief'], 'moustache': False, 'coat': pal('1c2414', '303c20', '4a5a30', '6c7e46', '9aac6a'), 'skin': 'warm', 'hair': town.BLACK_, 'seed': 18}), GUARD),
           'boss': (person('boss'), QUEUE), 'teal': (person('teal', **{k: v for k, v in CAST['teal'][1].items() if k != 'name'}), QUEUE)}
for _poses in (YOU, DRIVER, EXAM, CHIEF, CHIEF2, GUARD, QUEUE):
    alive(_poses, *[k for k in _poses if '@' not in k and '_' not in k and not k[-1].isdigit()])

# ---------- who does what, second by second ----------
_act = lambda who, *beats: Act(CASTING[who][1], *beats)
_busy = lambda a, b, name='write', every=.55: [(round(a + every * i, 2), f'{name}{i % 2}', 4) for i in range(int((b - a) / every) + 1)]
DO = {
    'out': dict(you=_act('you', (0, 'run*8', 1.7), (.98, 'leap', 3), (1.32, 'dive', 0), (1.62, 'kick*4', 2.2)), learner=_act('learner', (0, 'wait'), (1.50, 'jump', 3), (2.35, 'jump2', 6)), examiner=_act('examiner', *_busy(0, 3.6))),
    'crawl': dict(you=_act('you', (0, 'peek'), (1.0, 'back', 6), (2.5, 'sink', 7)), learner=_act('learner', (0, 'go0'), (.8, 'go1', 6), (2.2, 'check', 5)), examiner=_act('examiner', (0, 'write0'), (1.35, 'very_', 6), (3.0, 'write1', 6))),
    'chase': dict(you=_act('you', (0, 'front')), learner=_act('learner', (0, 'f_go'), (1.3, 'f_look', 5), (3.9, 'f_sorry', 5)), examiner=_act('examiner', (0, 'f_write'), (4.2, 'f_up', 6)), chief=_act('chief', (0, 'f_look'), (2.3, 'f_mega_', 7), (4.6, 'f_wait', 7))),
    'signal': dict(you=_act('you', (0, 'sink')), learner=_act('learner', (0, 'go0'), (1.4, 'check', 5)), examiner=_act('examiner', (0, 'write0'), (.10, 'safe_', 5), (2.0, 'write1', 6)), chief=_act('chief', (0, 'mega_'), (.45, 'low', 6), (1.55, 'nod1', 5), (1.95, 'nod0', 4))),
    'zebra': dict(you=_act('you', (0, 'front')), learner=_act('learner', (0, 'f_go'), (1.6, 'f_look', 6), (3.0, 'f_sorry', 6)), examiner=_act('examiner', (0, 'f_write'), (3.6, 'f_up', 6)), chief=_act('chief', (0, 'f_wait'), (2.6, 'f_look', 6), (4.0, 'f_wait', 6)),
                  gran=_act('gran', (0, 'go*10', .95), (2.10, 'thank_', 6), (4.05, 'go*10', .95))),
    'fly': dict(you=_act('you', (0, 'peek2'), (.06, 'howl', 3)), learner=_act('learner', (0, 'brake')), examiner=_act('examiner', (0, 'float')), kid=_act('kid', (0, 'lick'), (.45, 'up', 5))),
    'passed': dict(examiner=_act('examiner', (0, 'stamp0'), (.42, 'stamp1', 3), (.85, 'passed_', 6)), learner=_act('learner', (0, 'hope'), (2.05, 'cry', 6), (2.80, 'yay', 5), (3.35, 'dash*8', 1.9), (3.86, 'leap', 3), (4.05, 'hug', 3), (4.55, 'hug2', 6)), chief2=_act('chief2', (0, 'stand'), (3.40, 'huh', 4), (4.15, 'aww', 6), (4.75, 'pat', 5)), you=_act('you', *_busy(0, 5, 'clap', .25))),
    'again': dict(you=_act('you', (0, 'trudge*10', .95), (1.25, 'lost', 6), (1.70, 'lost2', 6), (2.25, 'hear', 4), (2.65, 'see', 4), (3.15, 'oof', 3), (3.50, 'mule', 5), (4.45, 'mule2', 6), (5.15, 'signal', 6)), red=_act('red', (0, 'run*8', 2.3), (2.92, 'leap', 3), (3.18, 'ride0', 3), (4.2, 'point', 5)))}

FRONT = -.06, -.30, .04                                         # where they sit: the driver, the examiner, you
BESIDE = .29, .28, .04
BEHIND = -.80, -.02, .05


class Road(Town):
    """The street in front of the bank, with everybody who has a problem today."""
    def more(self):
        super().more()
        self.cast = {k: cutouts.sprites(f'drive_{k}', make, poses, P) for k, (make, poses) in CASTING.items()}

    def build(self):
        self.street()
        self.who = {k: Actor(self, k, q, pixel=P) for k, q in self.cast.items()}
        self.leg = Actor(self, 'leg', {k: near_leg(q) for k, q in self.cast['red'].items() if k.startswith(('ride', 'point'))}, pixel=P)
        self.cops = [Actor(self, f'cop_{i}', self.cast[('cop', 'cop2')[i % 2]], pixel=P) for i in range(10)]
        self.car = Car('mini', 'mini', open=True, front=True)
        self.police = [Car(f'p{i}', k, front=i < 4) for i, k in enumerate(('chiefs', 'beat', 'patrol', 'wagon', 'police', 'beat', 'patrol', 'police', 'wagon', 'patrol'))]
        self.back = [0.]                                           # how far behind the first car each one drives, from middle to middle
        for a, b in zip(self.police, self.police[1:]):
            self.back.append(self.back[-1] + (a.q['w'] + b.q['w']) / 2 * P + .32)
        self.gap = (self.car.q['w'] + self.police[0].q['w']) / 2 * P + .32
        self.others = [Car(k, k) for k in ('taxi', 'cherry', 'bakery', 'plum')]      # they live here
        self.scarf = Knit()
        self.lost = slab('lostL', learner(), (0, 0, 0), .02, pixel=P)
        self.loot = slab('loot', swag(), (0, 0, 0), .10, pixel=P)      # the money, once nobody holds it
        self.dust = self.scraps('dust', 60, (.62, .46, .42), (0, 0, .1), (.7, .3, .05), ((.7, .3, .4), (0, -.1, .7)), big=2, g=1.4, drag=3)
        self.dust2 = self.scraps('dust2', 60, (.62, .46, .42), (0, 0, .1), (.9, .3, .05), ((.8, .3, .4), (0, -.1, .7)), big=2, g=1.4, drag=3, seed=4)
        self.sparks = [fire.Sparks(f'sparks{k}', n, seed=6 + k, speed=v, up=up, life=.9) for k, (n, v, up) in enumerate(((70, 4.2, .9), (60, 3.6, .8), (60, 3.6, .8), (50, 3.2, .8)))]        # iron on the road
        self.paper = self.scraps('paper', 14, (.92, .88, .78), (0, 0, 1.0), (.3, .2, .1), ((.6, .3, .5), (.3, -.1, 1.1)), big=4, g=.8, drag=2, seed=7)
        self.rims(warm=(1, .66, .36), cold=(.60, .62, 1), face=34, tone=(1, .84, .74))
        self.lamp('red', (0, -1, 1.7), None, .2, 0, (1, .10, .08))
        for k in ('cabin', 'cabin2'):                              # so that you see who sits in a car
            self.lamp(k, (0, -1.5, 1.15), None, .12, 0, (1, .80, .62), True)
        self.lamp('blue', (0, -1, 1.7), None, .2, 0, (.12, .30, 1))

    # ---- everybody goes home before each picture ----
    def clear(self, t, x, along=False, scare=None):
        for o in self.beacons[1::2]:                               # the one on our side stands in front of everybody
            o.hide_render = not along
        for a in (*self.who.values(), self.leg, *self.cops):
            a.hide()
        for c in (self.car, *self.police, *self.others):
            c.show(False)
        for o in (*self.scarf.o, self.lost, self.loot):
            o.hide_render = True
        for f in (self.dust, self.dust2, self.paper):
            f(0)
        for f in self.sparks:
            f.put(-1)
        for n in ('red', 'blue', 'bankdoor', 'cabin', 'cabin2'):
            self.lamps[n][0].data.energy = 0
        self.row.swing(0)
        self.view(x, along)
        self.life(t, scare)

    def ride(self, shot, t, x, tip=0., sig=False, open=None, squat=0., front=False, talk={}, who=('you', 'learner', 'examiner')):
        """The little car with the three of them in it."""
        c = self.car
        c.show(True, sign=sig, open=open, front=front)
        c.put(x, tip=tip, squat=squat)
        turn, low = (90 if front is True else front, -.09) if front else (0, 0)      # front can be the angle towards the camera
        self.inside('cabin', x, front)
        for k, (a, b, z) in (('examiner', BESIDE if not front else (.02, .28, .04)), ('learner', FRONT), ('you', BEHIND)):
            if k in who and k in DO[shot]:
                c.seat(self.who[k], DO[shot][k].at(t, talk.get(k, 'press')), a, b, z + low, turn=turn)

    def inside(self, lamp, x, front=False, k=26):
        o = self.lamps[lamp][0]
        o.location, o.data.energy = (x + .62, -.10, 1.10) if front else (x - .15, -1.7, 1.14), k * 2 if not front else 40

    def lights(self, t, x, k=1.):
        """What the lights on the police roofs do to the street."""
        a = math.sin(t * 13) > 0
        for n, on in (('red', a), ('blue', not a)):
            self.lamps[n][0].location = (x + (.4 if n == 'red' else -.4), -.9, 1.75)
            self.lamps[n][0].data.energy = 60 * k * on

    def line(self, t, x, n=10, sig=None, front=False, pose='drive', chief=None, talk='press'):
        """The police, one behind the other, all at twenty."""
        turn, low = (90 if front is True else front, -.09) if front else (0, 0)
        for i, c in enumerate(self.police[:n]):
            X = x - self.gap - self.back[i]
            on = sig is not None and t > sig + .10 * i and (t - sig - .10 * i) % .70 < .40
            c.show(True, bar=int(t * 4.2 + i) % 2, sign=on, front=front)
            c.put(X)
            p = pose if isinstance(pose, str) else pose(i)
            a, b, z = c.driver
            c.seat(self.cops[i], p, a, b, z + low, turn=turn)
            if i == 0 and chief:                                   # he hangs out of the window behind the driver
                c.seat(self.who['chief'], chief, *((a - .14, b - .44, z + .04) if front else (a - .46, b - .42, z + .06)), turn=turn)

    def traffic(self, t, x, cars, v=.22):
        """The other side of the road: everybody else goes home, also at twenty."""
        for i, a in cars:
            c = self.others[i]
            c.show(True)
            c.put(x + a - v * t, y=2 * MID, turn=180, roll=v * t)

    # ---- 1 ----
    def out(self, t):
        """The doors burst open. You run. You dive into a car. Somebody in it is doing something important."""
        self.clear(t, -2, scare=.12)
        a = DO['out']
        d = SM((t - .02) / .10) * (1 + .10 * math.exp(-max(t - .12, 0) * 7) * math.sin(max(t - .12, 0) * 30))
        self.row.swing(d)
        self.lamps['bankdoor'][0].data.energy = 130 * d
        h = step(t)
        HIT = 1.50
        k = max(t - HIT, 0)
        jolt = (t > HIT) * math.exp(-k * 6) * math.cos(k * 22)
        x0 = -.6 + .07 * (t > HIT) * (1 - math.exp(-k * 9))
        self.ride('out', t, x0, open=1., squat=.055 * jolt + .035 * (t > HIT), who=('learner', 'examiner'))
        you, p = self.who['you'], a['you'].at(t)
        if h < .98:
            u = max(h - .04, 0) / .94
            x, y = -3.62 + 1.02 * u ** 1.15, 2.60 - 2.53 * u           # from inside, as soon as the doors are open
            you.show(p, x, .28 if y > 1.69 else .14 if y > 1.45 else 0, y) if t > .03 else you.hide()
        elif h < 1.32:
            u = (h - .98) / .34
            you.show(p, -2.60 + .30 * u, .08 + .52 * math.sin(min(u, 1) * 1.7), .06 - .06 * u, roll=6 + 34 * u)
        else:
            u = SM((h - 1.32) / .20)
            slide = SM((h - 1.40) / .16)
            you.show(p, -2.42 - .22 * (1 - u) + .16 * slide, .66 + .26 * u - .02 * jolt, -.01, roll=52 + 37 * u + 2 * jolt)
        self.dust(t - HIT, (-2.0, -.5, 0))
        self.paper(t - 1.02, (-2.3, .2, -.2))
        c = float(np.interp(t, (0, .25, 1.35, 2.2, 3.6), (-3.05, -2.95, -1.85, -1.42, -1.30)))
        self.follow(float(np.interp(t, (0, 1, 1.5), (-3.4, -2.6, -1.4))), 0)
        z = float(np.interp(t, (0, .9, 1.6, 3.6), (1.9, 1.75, 1.55, 1.50)))
        self.look((c, -7.4, 1.35), (c + .05, .6, z), float(np.interp(t, (0, 1.4, 3.6), (43, 46, 50))), 5.6, roll=-1.0 * math.exp(-k * 5) * (t > HIT), focus=7.4, shake=.020 * math.exp(-k * 6) * (t > HIT) + .012 * math.exp(-t * 9), t=t)

    # ---- 3 ----
    def crawl(self, t):
        """The fastest getaway in the world. A pigeon overtakes."""
        self.clear(t, -.6)
        go = max(t - .85, 0)
        x = -.6 + .26 * go * min(1, go / .6) if go else -.6
        fall = min(1, max(0, (t - .12) / .24)) ** 2
        flap = .16 * abs(math.sin((t - .36) * 11)) * math.exp(-max(t - .36, 0) * 6) if t > .36 else 0
        shut = 1 - fall + flap
        self.ride('crawl', t, x, open=shut if t < 1.0 else None, sig=(t % .7) < .4, squat=.02 + .02 * math.exp(-max(t - .36, 0) * 6) * math.cos((t - .36) * 24) * (t > .36), talk={'examiner': said('good')})
        for k, X, y, p in (('boss', -3.02, 1.36, f'bye{frame(t, 4) % 2}'), ('guard', -2.42, 1.30, f'wave{frame(t, 3.4) % 2}'), ('teal', -3.62, 1.52, 'tilt')):
            self.who[k].show(p, X, 0, y)
        X = .55 + .84 * t
        self.who['kid'].show(f'go{frame(t, 12) % 10}', X, 0, 1.28)
        for j, o in enumerate(self.birds[0]):                      # it walks, and it wins
            o.hide_render = j != (1 if t % .5 < .12 else 0)
            o.location, o.scale = (-2.10 + .86 * step(t) + .03 * math.sin(t * 25), -1.85, .004 + .008 * (frame(t, 8) % 2)), (-1.5, 1, 1.5)
        c = float(np.interp(t, (0, .7, 3.6), (-1.35, -1.10, .35)))
        self.follow(x + .1, 0)
        self.look((c, -7.4, 1.25), (c + .05, .6, 1.52), 41 + 2 * SM(t / 3.6), 5.6, focus=7.3, shake=.010 * math.exp(-max(t - .36, 0) * 8) * (t > .36), t=t)

    # ---- 5 ----
    def chase(self, t):
        """Slowly the camera goes up. There are ten of them. Nobody drives faster than twenty."""
        x = .35 + .22 * t
        self.clear(t, x + .6, True)
        u = SM((t - 1.0) / 2.6)
        at = V((x + 4.1, -.42, 1.42)).lerp(V((x + 4.15, -2.05, 2.55)), u)
        to = V((x + .3, -.02, 1.05)).lerp(V((x - 2.4, -.28, .92)), u)
        v = SM((t - 2.5) / 1.2)
        at, to = at.lerp(V((x + 1.55, -2.10, 1.72)), v * .55), to.lerp(V((x - 3.3, -.62, 1.16)), v * .55)
        turn = 90 + .8 * math.degrees(math.atan2(at.y, at.x - x))
        self.ride('chase', t, x, front=turn)
        self.line(t, x, front=90 + .8 * math.degrees(math.atan2(at.y, at.x - x + self.gap)), pose='f_drive', chief=DO['chase']['chief'].at(t, said('pull')))
        self.lights(t, x - 2.4, SM((t - .3) / .6))
        self.inside('cabin2', x - self.gap, True)
        self.traffic(t, .35, ((0, -5.0), (1, -9.2), (2, -13.0), (3, -17.6)))
        self.follow(x - 1.8 * v, -.4)
        self.look(at, to, 38 + 6 * v, 5.6, roll=.5 * math.sin(t * .9), shake=.0012, t=t)

    # ---- 6 ----
    def signal(self, t):
        """When it's safe. He thinks about it. She is right. So everybody signals."""
        x = 1.35 + .10 * t
        WAVE = 2.05
        self.clear(t, x - 1.2 - 5 * SM((t - WAVE) / 1.8))
        on = t > WAVE - .10 and (t - WAVE + .10) % .70 < .40
        self.ride('signal', t, x, sig=on, talk={'examiner': said('safe')})
        self.line(t, x, sig=WAVE + .08, pose=lambda i: 'yes' if 0 < t - WAVE - .10 * i - .1 < .34 else 'drive', chief=DO['signal']['chief'].at(t))
        go = float(np.interp(t, (0, WAVE - .1, WAVE + .25, 3.5, 4.1), (0, 0, .5, 8.6, 9.2)))
        c = x - 1.42 - go + 1.12 * (1 - SM((t - 1.05) / .85))       # first the two who talk, then everybody behind them
        self.lights(t, x - 3.2 - go, .8)
        self.inside('cabin2', x - self.gap - go)
        self.follow(x - 1.9 - go, -.4)
        self.look((c, -7.4, 1.35), (c - .05 - .5 * math.sin(math.pi * min(go / 9, 1)), .5, 1.45), 39 + 2 * SM(t / 1.8), 5.6, focus=7.2, t=t)

    # ---- 7 ----
    def zebra(self, t):
        """Nobody has ever crossed a road more slowly. Everybody waits."""
        x = 2.30
        self.clear(t, x + 1.5, True)
        self.ride('zebra', t, x, front=True, squat=.012 * math.exp(-t * 4) * math.cos(t * 16))
        self.line(t, x, front=True, pose='f_bored', chief=DO['zebra']['chief'].at(t))
        self.lights(t, x - 2.4, .8)
        self.inside('cabin2', x - self.gap, True)
        self.traffic(t, x, ((3, -.6), (2, -5.2), (0, -10.2), (1, -14.4)))
        walked = min(t, 2.10) + max(t - 4.05, 0)
        y = 1.02 - .60 * step(walked)
        g = self.who['gran']
        g.show(DO['zebra']['gran'].at(t, said('thanks')), ZEBRA - .05, 0, y, turn=90)
        self.scarf.put(ZEBRA - .07, y - .31 - .12 * (SM((t - 2.10) / .2) - SM((t - 4.0) / .2)))                       # it hangs from her needles and trails behind her
        p = SM(t / 5.4)
        self.follow(ZEBRA, y)
        for n, d in (('warm', .46), ('cold', -.5)):                # the camera looks along the road, so left and right are y here
            self.lamps[n][0].location = (ZEBRA + .10, y + d, 1.35)
        self.lamps['face'][0].location = (ZEBRA + 2.6, y - .8, 2.0)
        self.look((8.6 - .5 * p, -.62 + .35 * p, 1.02 + .10 * p), (2.4, .12 - .20 * p, 1.02), 40 + 3 * p, 4.5, focus=float(np.interp(t, (0, 4.6, 5.2), (3.6, 3.4, 4.4))), t=t)

    # ---- 9 ----
    def fly(self, t):
        """She only wanted to see how fast you can stop."""
        X = 3.0
        self.clear(t, X)
        up = SM(t / .14)
        back = SM((t - 3.35) / .22)
        nose = 33 * up * (1 + .10 * math.sin(t * 9) * math.exp(-t * 2)) * (1 - back)
        land = max(t - 3.57, 0)
        self.ride('fly', t, X - .25 * math.exp(-t * 14), tip=nose, squat=.05 * (land > 0) * math.exp(-land * 7) * math.cos(land * 26))
        for i, c in enumerate(self.police[:4]):
            a, long = .16 + .78 * i, 1.75
            u = (t - a) / long
            x0, x1 = X - self.gap, X + self.gap + .07 + self.back[i]
            c.show(True, bar=int(t * 4.2 + i) % 2)
            if u <= 0:
                c.put(x0 + (t - a) * 6.0)                          # still coming from the left
                c.seat(self.cops[i], 'drive', *c.driver)
            else:
                e = min(u, 1)
                T = max(t - a - long, 0)
                hop = .16 * abs(math.sin(T * 9)) * math.exp(-T * 4)
                z = (2.72 + .28 * i) * 4 * e * (1 - e)
                c.put(x0 + (x1 - x0) * e, z=z + hop, spin=(-360 * SM((e - .08) / .84) if i == 0 else 0), tip=0 if i == 0 else float(np.interp(e, (0, .15, .5, .85, 1), (0, -26, -4, 20, 0))), squat=.05 * (T > 0) * math.exp(-T * 7) * math.cos(T * 26))
                c.seat(self.cops[i], 'fly' if e < 1 else 'drive', *c.driver)
                if i == 0:
                    c.seat(self.who['chief2'], 'fly', c.driver[0] - .66, -.02, c.driver[2] + .01)
                    self.inside('cabin2', x0 + (x1 - x0) * e)
                    self.lamps['cabin2'][0].location.z = 1.2 + z
        T0 = .16 + 1.75
        self.sparks[0].put(t - .02, (X + .95, -.5, .06))
        for i, s in enumerate(self.sparks[1:]):                    # and where each one comes down
            s.put(t - T0 - .78 * i, (X + self.gap + self.back[i] - .4, -.5, .06))
        self.dust(t - T0, (X + 3.4, -.5, 0))
        self.dust2(t - T0 - .78, (X + 6.2, -.5, 0))
        self.who['kid'].show(DO['fly']['kid'].at(t), 1.72, 0, 1.36)
        self.who['boss'].show('tilt', 4.62, 0, 1.42)
        self.lights(t, X + 1.5, .9)
        c = float(np.interp(t, (0, .5, 1.5, 2.2, 3.4, 4.3), (2.35, 2.6, 3.5, 5.0, 5.2, 3.9)))
        z = float(np.interp(t, (0, .4, 1.1, 1.9, 2.6, 4.3), (1.35, 1.6, 2.35, 1.70, 1.60, 1.35)))
        hit = max(math.exp(-max(t - T0, 0) * 7) * (t > T0), .6 * math.exp(-max(t - T0 - .78, 0) * 7) * (t > T0 + .78), .7 * math.exp(-t * 8))
        self.follow(X, 0)
        self.look((c, -7.9, 1.15), (c, .5, z), 37, 5.6, roll=-1.6 * SM(t / .5) * (1 - SM((t - 1.6) / .8)), focus=7.8, shake=.026 * hit, t=t)

    # ---- 11 ----
    def passed(self, t):
        """Seven tries. Everybody is very moved."""
        X = 3.0
        self.clear(t, X + 1.2)
        self.ride('passed', t, X, who=())
        self.who['you'].show(DO['passed']['you'].at(t), 2.40, 0, -1.02)
        for i, c in enumerate(self.police[:3]):
            c.show(True, bar=int(t * 4.2 + i) % 2)
            c.put(X + self.gap + .07 + self.back[i])
            self.cops[i].hide() if i == 0 else c.seat(self.cops[i], 'drive', *c.driver)
        a, h = DO['passed'], step(t)
        y = -1.20
        self.who['examiner'].show(a['examiner'].at(t, said('passed')), 3.02, 0, y)
        jump = max(0, math.sin(min(max((h - 2.95) / .36, 0), 1) * math.pi)) * .22
        x = float(np.interp(h, (0, 3.35, 3.95), (3.72, 3.72, 4.68)))
        jump += .09 * max(0, math.sin(min(max((h - 3.84) / .22, 0), 1) * math.pi))      # one hop, and then both feet are on the road again
        self.who['learner'].show(a['learner'].at(t), x, jump, y - .03)
        self.who['chief2'].show(a['chief2'].at(t), 5.20 + .10 * SM((h - 3.9) / .1) * math.exp(-max(h - 3.95, 0) * 4), 0, y + .04)
        for k, X2, y2, beat in (('cop', 5.74, -.94, 0), ('cop2', 6.22, -1.06, .13)):
            self.who[k].show(f'clap{frame(t + beat, 5) % 2}' if t > 4.0 + beat else 'stand', X2, 0, y2)
        self.lights(t, X + 3.4, .6)
        self.follow(float(np.interp(t, (0, 2, 3.4, 4.2), (3.3, 3.6, 4.0, 4.9))), y)
        o = self.lamps['cabin'][0]                                 # the zebra lamp shines on two faces
        o.location, o.data.energy = (5.02, -2.05, 1.62), 9 * SM((h - 3.7) / .4)
        c = float(np.interp(t, (0, 1.9, 3.2, 4.1, 5.2), (3.08, 3.40, 3.90, 4.70, 4.84)))
        self.look((c, -7.2, 1.22), (c, y, float(np.interp(t, (0, 5.2), (1.10, 1.04)))), float(np.interp(t, (0, 2, 3.2, 5.2), (54, 64, 58, 70))), 4.5, focus=6.0, t=t)

    # ---- 13 ----
    def again(self, t):
        """You turn around. It was five metres."""
        self.clear(t, -.9, scare=2.28)
        for o in self.front[2:4]:                                  # no flowers and no fence in front of you, not now
            o.hide_render = True
        a, h = DO['again'], step(t)
        BANG, JUMP = 2.22, 3.15
        d = SM((t - BANG) / .10) * (1 + .10 * math.exp(-max(t - BANG - .1, 0) * 7) * math.sin(max(t - BANG - .1, 0) * 30))
        self.row.swing(d)
        self.lamps['bankdoor'][0].data.energy = 160 * d
        x, y = .30, -.55
        k = max(h - JUMP, 0)
        push = .22 * (1 - math.exp(-k * 7)) * (h >= JUMP)
        self.who['you'].show(a['you'].at(t), x + 1.25 * max(1 - h / 1.25, 0) + push, 0, y)
        r = self.who['red']
        if h >= BANG:
            u = (h - BANG - .02) / .74
            if h < 2.92:
                X, Y = -3.62 + 3.10 * u, 2.05 - 2.55 * min(1, u * 1.15)
                r.show(a['red'].at(t), X, .28 if Y > 1.69 else .14 if Y > 1.45 else 0, Y + .02)
            elif h < 3.18:
                v = (h - 2.92) / .26
                r.show(a['red'].at(t), -.56 + .66 * v, .20 + .50 * math.sin(v * 1.9), y + .06, roll=4 + 8 * v)
            else:
                bob = -.05 * math.exp(-k * 6) * math.cos(k * 18)
                r.show(a['red'].at(t), x + push - .20, .34 + bob - .03 * (h < 3.5), y + .03)
                if a['red'].at(t) in self.leg.drawn:
                    self.leg.show(a['red'].at(t), x + push - .20, .34 + bob - .03 * (h < 3.5), y - .05)
        if h >= JUMP:                                             # the board falls down
            T = h - JUMP
            o = self.lost
            z = max(.80 + .5 * T - 4.5 * T * T, 0)
            o.hide_render, o.location = False, (x + .62 + .30 * min(T, .45), y - .22, z if z > 0 else .012)
            o.rotation_euler = (math.radians(-88 * SM((T - .30) / .15)), math.radians(26 * min(T, .4)), 0)
        if h >= JUMP + .10:                                       # so does the money. It lands on its bottom and stays there
            T = h - JUMP - .10
            o, land = self.loot, .50
            z = max(.92 + .5 * T - 4.9 * T * T, 0) if T < land else .07 * math.sin(min((T - land) / .16, 1) * math.pi)
            o.hide_render, o.location = False, (x + .66 + .95 * min(T, land), y + .10, z)
            o.rotation_euler = (0, math.radians(14 * math.sin(min(T / land, 1) * math.pi) + 5 * SM((T - land) / .16)), 0)
        self.dust(t - JUMP, (x, y, 0))
        self.follow(x, y)
        w = SM((t - 1.62) / .55) * (1 - SM((t - 2.86) / .60))       # a step back, so that you see how far you got
        p = SM(t / 5.8)
        c, zoom, z = .34 + .14 * p - 1.86 * w + .24 * SM((t - 3.0) / .8), 70 + 8 * p - 42 * w, 1.12 + .02 * p + .34 * w
        self.look((c, -7.4, 1.15), (c, .2, z), zoom, 5.6, focus=6.9, shake=.016 * math.exp(-k * 7) * (h >= JUMP) + .010 * math.exp(-max(t - BANG, 0) * 8) * (t > BANG), t=t)


# ---------- inside the car ----------
Q = .0062                                                       # close to the camera everything has finer pixels
VINYL, FELT, TEAL = pal('1a0c08', '3a1c10', '5e3018', '86482a', 'b06c42'), pal('4a3a34', '6e5a4c', '94806a', 'b8a488', 'd8c6a6'), town.KINDS['mini']['low']
PAPER, REDINK = pal('b8a88c', 'dccdb0', 'f4ead2', 'fffaec'), pal('c0201c')[0]


def dashboard():
    """Two dials, a radio, a drawer that never shut, and warm air that never came."""
    w, h = 200, 58
    s = Skin(w, h, 7)
    x, y = s.x, s.y
    s.tone(np.clip(.62 - y / 120 + (s.blotch(30, 3) - .5) * .2 + (s.blotch(3, 4) - .5) * .22, 0, 1), pal('0e2422', '183a37', '24534d', '357068', '54938a'), .4)
    s.tone(np.clip(.7 - .3 * (y > 5), 0, 1), CHROME, .3, (abs(y - 5) < 1.6) | (abs(y - 40) < .9))
    name_ = (x > 122) & (x < 178) & (y > 12) & (y < 34)            # a chrome name, and where the key goes
    s.c[letters(s, 'Steady 20', 150, 20, 12) & name_] = CHROME[4]
    lock = np.hypot(x - 160, y - 32)
    s.tone(np.clip(.8 - (y - 28) / 12, 0, 1), CHROME, .3, lock < 3.4)
    s.c[(lock < 2.6) & (abs(x - 160) < .8)] = pal('0a0a10')[0]
    for i in range(5):                                         # air
        q = (abs(x - 100) < 15) & (abs(y - 12 - i * 3) < .9)
        s.c[q] *= .3
    knob = [(88, 34), (112, 34), (184, 34)]
    for a, b in knob:
        r = np.hypot(x - a, y - b)
        s.tone(np.clip(.8 - (y - b + 4) / 12, 0, 1), CHROME, .3, r < 4)
    box = (x > 12) & (x < 76) & (y > 11) & (y < 37)
    s.c[box & ((x < 14) | (x > 74) | (y < 13) | (y > 35))] *= .5
    s.tone(np.clip(.7 - (y - 17) / 10, 0, 1), CHROME, .3, (abs(x - 44) < 6) & (abs(y - 18) < 2))
    wood = y > 41
    s.tone(np.clip(.55 + (s.blotch(12, 5) - .5) * .3 - .3 * (y > 54) + .12 * np.sin(x * .35 + s.blotch(20, 6) * 9), 0, 1), VINYL, .4, wood)
    s.rough[:] = .42
    return s


def pod():
    """How fast, and how much is left. It stands on the dashboard so that you can read it through the wheel."""
    w, h = 66, 27
    s = Skin(w, h, 9)
    x, y = s.x, s.y
    s.a = (abs(x - 32.5) / 33) ** 6 + np.clip((13 - y) / 13.5, 0, 1) ** 3 < 1
    s.tone(np.clip(.62 - y / 60 + (s.blotch(4, 3) - .5) * .2, 0, 1), pal('0e2422', '183a37', '24534d', '357068', '54938a'), .4)
    for cx, n in ((17, 27), (49, 40)):
        R = np.hypot(x - cx + .5, y - 14.5)
        s.tone(np.clip(.95 - (y - 3) / 30, 0, 1), CHROME, .3, R < 11.6)
        face = R < 10
        s.c[face], s.glow[face], s.up[face] = pal('140c0a')[0], .08, 0
        a = (np.degrees(np.arctan2(14.5 - y, x - cx + .5)) + 360) % 360
        mark = face & (R > 7.4) & (R < 9.4) & (np.abs(a % n - n / 2) < 5) & ~((a > 230) & (a < 310))
        s.c[mark], s.glow[mark] = pal('ffc46a')[0], .75
    s.c[letters(s, '20', 17, 21, 7) & (np.hypot(x - 17, y - 14.5) < 10)] = pal('ffc46a')[0]
    s.rough[:] = .4
    return s


def needle():
    s = Skin(3, 13, 1)
    s.c[:], s.glow[:] = pal('ff4a2a')[0], 1.8
    s.a = (s.x == 1) | (s.y > 8)
    return s


def arrow():
    s = Skin(15, 11, 1)
    s.a = (abs(s.y - 5) < (s.x + 1) * .75) & (s.x < 8) | (abs(s.y - 5) < 2.4) & (s.x > 6)
    s.c[:], s.glow[:] = pal('46ff7a')[0], 3.6
    return s


def clock(word='4:52'):
    s = Skin(44, 20, 2)
    s.tone(np.clip(.4 - s.y / 50, 0, 1), TYRE_, .3)
    s.a = ~((np.minimum(s.x, 43 - s.x) + np.minimum(s.y, 19 - s.y)) < 2)
    q = letters(s, word, 22, 10, 15)
    s.c[q], s.glow[q] = pal('ff8a3a')[0], 1.5
    return s


TYRE_ = pal('0c0d12', '191b24', '2a2e3a', '464c5c')


def failed(n):
    """There are six of these."""
    s = Skin(46, 30, 40 + n)
    s.tone(np.clip(.8 - s.y / 90 + (s.blotch(6, n + 1) - .5) * .3, 0, 1), PAPER, .3)
    s.glow[:] = .06
    s.c[letters(s, f'TEST {n}', 14, 5, 9)] = pal('3a3440')[0]
    s.c[(s.y > 10) & (s.y % 4 == 0) & (s.x > 3) & (s.x < 42) & (s.r.random((30, 46)) < .8)] *= .72
    q = letters(s, 'FAILED', 23, 19, 14)
    s.c[q] = REDINK
    s.c[(((s.y == 11) | (s.y == 27)) & (s.x > 1) & (s.x < 44) | ((s.x == 1) | (s.x == 44)) & (s.y > 10) & (s.y < 28))] = REDINK
    tape = (abs(s.x - 23) < 8) & (s.y < 3)
    s.c[tape] = pal('e8d48a')[0]
    s.up[:], s.rough[:] = 0, .8
    return s


def seat_back(who):
    """The back of a front seat. Many people have sat behind it with nothing to do."""
    w, h = 72, 104
    s = Skin(w, h, 9 + len(who))
    x, y = abs(s.x - w / 2 + .5), s.y
    s.a = (x < 34 - 7 * np.clip(1 - y / 26, 0, 1) ** 2) & ~((y < 4) & (x > 24))
    s.tone(np.clip(.60 - .010 * x + .10 * (y < 8) - .16 * (x % 11 < 1) * (y > 10) * (y < 46) + .10 * (x % 11 > 8) * (y > 10) * (y < 46) + (s.blotch(20, 3) - .5) * .14, 0, 1), CREAM, .3)
    s.c[(abs(x - 29 + 7 * np.clip(1 - y / 26, 0, 1) ** 2) < 1)] *= .55
    pocket = (x < 26) & (y > 50) & (y < 92)
    s.c[pocket & ((y < 53) | (x > 24.6))] *= .5
    s.tone(np.clip(.42 + (s.blotch(14, 8) - .5) * .14, 0, 1), CREAM, .3, pocket & (y > 53))
    q = (abs(s.x - 25) < 13) & (y > 33) & (y < 56) if who == 'learner' else (abs(s.x - 44) < 8) & (y > 40) & (y < 54)
    s.c[q] = pal('f2c14e' if who == 'learner' else '8fb8c8')[0] * .9
    word = letters(s, 'HOW TO' if who == 'learner' else 'MAP', *((25, 39, 8) if who == 'learner' else (44, 46, 7)))
    s.c[word & q] = pal('2a1c10')[0]
    if who == 'learner':
        s.c[letters(s, 'STOP', 25, 48, 10) & q] = REDINK
    patch = (abs(s.x - 54) < 6) & (abs(y - 24) < 5)
    if who == 'learner':
        s.tone(np.clip(.6 + (s.blotch(3, 5) - .5) * .5, 0, 1), pal('3a4a6a', '5a6e94', '8a9ec0'), .4, patch)
        s.c[patch & ((abs(s.x - 54) == 5) | (abs(y - 24) == 4)) & ((s.x + s.y) % 2 == 0)] = pal('e8dcc0')[0]
    s.rough[:] = .45
    return s


def heater():
    """Radio, warm air, and a slot that ate a cassette in 1994."""
    w, h = 62, 40
    s = Skin(w, h, 11)
    x, y = s.x, s.y
    s.tone(np.clip(.6 - y / 90 + (s.blotch(4, 3) - .5) * .3, 0, 1), TYRE_, .4)
    s.tone(np.clip(.8 - .3 * (y > 2), 0, 1), CHROME, .3, (y < 2) | (y > h - 2) | (x < 1) | (x > w - 2))
    dial = (abs(x - 31) < 18) & (abs(y - 9) < 4.5)
    s.c[dial], s.glow[dial] = pal('f0a848')[0], .50
    s.c[dial & (x % 4 == 0) & (y < 6.5)] = pal('4a2408')[0]
    s.c[dial & (x == 38)], s.glow[dial & (x == 38)] = pal('e02818')[0], .9
    s.c[letters(s, 'FM 20', 25, 10, 8) & dial] = pal('4a2408')[0]
    for a in (7, 55):
        R = np.hypot(x - a, y - 9)
        s.tone(np.clip(.8 - (y - 5) / 12, 0, 1), CHROME, .3, R < 4.6)
        s.c[(R < 4) & (abs(x - a) < .8) & (y < 8)] = pal('14141c')[0]
    slot = (abs(x - 31) < 15) & (abs(y - 20) < 3)
    s.c[slot] = pal('04050a')[0]
    tape = slot & (x < 40) & (x > 22)
    s.c[tape] = pal('d8d0b8')[0]
    s.c[tape & (abs(y - 20) < 1) & (abs(x - 31) < 4)] = pal('b8402e')[0]
    for i, (a, col) in enumerate(((14, '4a86c8'), (31, 'c8a04a'), (46, 'd8482e'))):      # cold, warm, hot
        s.c[(abs(y - 31) < .8) & (abs(x - a) < 6)] = pal(col)[0]
        s.tone(np.clip(.9 - (y - 28) / 8, 0, 1), CHROME, .3, (abs(x - a - (3, -4, 1)[i]) < 1.6) & (abs(y - 31) < 3))
    s.rough[:] = .5
    return s


def mat():
    """The floor between your feet: rubber, crumbs, and what fell down in six tests."""
    w, h = 200, 280
    s = Skin(w, h, 13)
    x, y = s.x, s.y
    s.tone(np.clip(.46 + .22 * (y % 6 < 2) + (s.blotch(20, 3) - .5) * .3 + (s.blotch(3, 4) - .5) * .2, 0, 1), pal('0a0c12', '161a24', '252b38', '39414f'), .4)
    crumb = s.r.random((h, w)) < .006
    s.c[crumb] = pal('d8a05a')[0]
    for a, b, t, col in ((70, 60, .5, 'e8c23a'), (128, 120, 1.9, 'c83a2e'), (88, 170, .1, 'e8c23a')):      # pencils that did not survive
        X, Y = (x - a) * math.cos(t) + (y - b) * math.sin(t), -(x - a) * math.sin(t) + (y - b) * math.cos(t)
        q = (abs(X) < 11) & (abs(Y) < 1.2)
        s.c[q] = pal(col)[0]
        s.c[q & (X > 8)] = pal('f0d8b0')[0]
    for a, b, col in ((60, 110, 'b04a8a'), (142, 70, '3a8ab0'), (112, 210, 'c88a2a')):      # sweets, eaten
        q = (abs(x - a) + abs(y - b) * .7 < 6) & ((x + y) % 7 > 0)
        s.c[q] = pal(col)[0]
    s.rough[:] = .9
    return s


def tray():
    """What lies between the front seats: coins for the meter, mints, keys, a pen on a string."""
    w, h = 30, 92
    s = Skin(w, h, 15)
    x, y = s.x, s.y
    s.tone(np.clip(.55 + (s.blotch(5, 3) - .5) * .3 + .3 * (np.minimum(x, w - 1 - x) < 2), 0, 1), TEAL, .4)
    well = (np.minimum(x, w - 1 - x) > 3) & (y > 34) & (y < 88)
    s.c[well] *= .35
    for a, b in ((9, 44), (16, 50), (11, 57), (20, 42)):
        R = np.hypot(x - a, y - b)
        s.tone(np.clip(.8 - (y - b + 3) / 9, 0, 1), BRASS, .3, R < 3.4)
        s.c[(abs(R - 2.2) < .5)] = BRASS[1]
    tin = (abs(x - 14) < 8) & (abs(y - 72) < 6)
    s.tone(np.clip(.8 - (y - 66) / 18, 0, 1), pal('1e5a6a', '3a8a9a', '7ac0c8', 'd0f0ee'), .3, tin)
    s.c[letters(s, 'MINT', 14, 72, 7) & tin] = pal('0e2a34')[0]
    boot = np.hypot((x - 15) / 11, (y - 17) / 13)                 # the leather the gear stick comes out of
    s.tone(np.clip(.7 - boot * .4 - .2 * ((np.degrees(np.arctan2(y - 17, x - 15)) + 360) % 30 < 7), 0, 1), TYRE_, .4, boot < 1)
    s.rough[:] = .6
    return s


def stick():
    s = Skin(20, 46, 5)
    x, y = abs(s.x - 9.5), s.y
    knob, rod = np.hypot(x, y - 10) < 9.4, (x < 1.8) & (y > 16)
    s.a = knob | rod
    s.tone(np.clip(.8 - x / 4, 0, 1), CHROME, .3, rod)
    s.tone(np.clip(.85 - (y + x) / 24, 0, 1), pal('0c0e14', '1c202a', '363c4a', '6a7284'), .3, knob)
    way = (y > 4) & (y < 16) & ((abs(x - 4.5) < .7) | (x < .7)) | (abs(y - 10) < .7) & (x < 5)      # where the gears are
    s.c[way] = pal('d8d0bc')[0] * .8
    s.rough[:] = .25
    return s


def handbrake():
    s = Skin(52, 26, 5)
    X, Y = s.x, s.y - (18 - s.x * .22)
    s.a = (abs(Y) < 2.4 + 1.2 * (X > 18)) & (X > 1) & (X < 50)
    s.tone(np.clip(.8 - (Y + 3) / 9 - .2 * (X % 5 < 1) * (X > 18), 0, 1), TYRE_, .3)
    s.tone(np.clip(.9 - (Y + 3) / 7, 0, 1), CHROME, .3, (X > 46) | (X < 16))
    return s


def dashtop():
    """On the dashboard: a cup for the third best parking, mum, a spare pair of glasses, tissues."""
    w, h = 200, 34
    s = Skin(w, h, 17)
    s.a[:] = False
    x, y = s.x, s.y
    def put(m, v, colors):
        s.a |= m
        s.tone(np.clip(v, 0, 1), colors, .3, m)
    cup = (abs(x - 16) < np.where(y < 16, 8 - y * .25, np.where(y < 24, 1.6, 6))) & (y > 5) | (abs(np.hypot(x - 24, y - 10) - 9) < 1.2) & (y > 4) & (y < 15)
    put(cup, .95 - abs(x - 13) / 12, BRASS)
    s.c[letters(s, '3', 16, 11, 9) & cup] = BRASS[0]
    frame_ = (abs(x - 40) < 10) & (y > 8)
    put(frame_, .8 - (y - 8) / 40, pal('4a2a14', '7a4a24', 'a8703c', 'd0a060'))
    pic = (abs(x - 40) < 8) & (y > 10) & (y < 32)
    s.c[pic], s.glow[pic] = pal('b8c8d0')[0], .08
    s.c[pic & (np.hypot(x - 40, y - 18) < 5)] = pal('241812')[0]
    s.c[pic & (np.hypot(x - 40, y - 19.5) < 3)] = pal('8a5a3a')[0]
    s.c[pic & (y > 23) & (abs(x - 40) < 6)] = pal('c04a6a')[0]
    box = (abs(x - 64) < 10) & (y > 17)
    put(box, .75 - (y - 17) / 40, pal('4a6a84', '7a9ab0', 'a8c4d0', 'd4e6ec'))
    put((abs(x - 64 - np.sin(y * .6) * 2) < 6 - (17 - y) * .30) & (y > 5) & (y < 18), .85 - abs(x - 63) / 14, pal('b8b8b4', 'dededa', 'fafaf6'))
    pile = (abs(x - 186) < 11 + (y % 3 == 0)) & (y > 22)
    put(pile, .85 - .5 * (y % 3 == 0), pal('8a7e6a', 'c4b89c', 'e8dec4', 'fff8e4'))
    glasses = (abs(np.hypot((abs(x - 186) - 5), y - 18) - 3.4) < .9) | (abs(x - 186) < 2) & (abs(y - 17) < .8)
    put(glasses, .3, pal('0c0e14', '1c202a'))
    return s


def headrest():
    s = Skin(40, 30, 4)
    x, y = abs(s.x - 19.5), s.y
    s.a = (x < 18) & (y < 20) & ~((x > 14) & ((y < 4) | (y > 16))) | (abs(x - 9) < 1.5) & (y > 15)
    s.tone(np.clip(.74 - y / 40 - .16 * (abs(x - 8) < 1) * (y < 18) + (s.blotch(14, 3) - .5) * .12, 0, 1), CREAM, .3)
    s.tone(np.clip(.8 - x / 14, 0, 1), CHROME, .3, (y > 19))
    return s


def windscreen():
    """The frame, and everything that sticks to the glass."""
    w, h = 212, 120
    s = Skin(w, h, 5)
    x, y = s.x, s.y
    hole = poly(s, [(20, 12), (w - 20, 12), (w - 10, h - 12), (10, h - 12)], 6)
    import cv2
    out = cv2.distanceTransform((~hole).astype(np.uint8), cv2.DIST_L2, 5)
    s.tone(np.clip(.62 - .012 * out + (s.blotch(9, 3) - .5) * .2, 0, 1), TEAL, .4)
    s.c[out < 3.5] = pal('0c0e14')[0]
    s.a = ~hole
    disc = (np.hypot(x - 34, y - 94) < 9) & hole
    s.a |= disc
    s.c[disc], s.glow[disc] = pal('e8dcc0')[0], .1
    s.c[letters(s, '42', 34, 94, 11) & disc] = pal('2a5aa8')[0]
    bill = (abs(x - 172) < 11) & (abs(y - 92) < 13) & hole          # you know what that is
    s.a |= bill
    s.c[bill], s.glow[bill] = pal('f0d46a')[0], .1
    s.c[letters(s, 'FINE', 172, 86, 8) & bill] = pal('2a1c10')[0]
    s.c[bill & (y > 91) & (y % 3 == 0) & (abs(x - 172) < 8)] *= .5
    return s


def lining():
    """The roof from below. Number 93 was bored."""
    w, h = 206, 320
    s = Skin(w, h, 6)
    s.tone(np.clip(.52 + (s.blotch(40, 3) - .5) * .3 - .25 * ((s.x % 5 == 2) & (s.y % 5 == 2)) - .3 * (abs(s.y % 104 - 3) < 1), 0, 1), FELT, .4)
    stain = s.blotch(26, 9) > .74
    s.c[stain] *= .86
    s.rough[:] = .95
    q = letters(s, '93 WAS', 62, 96, 17) | letters(s, 'HERE', 62, 112, 17)
    s.c[q] = s.c[q] * .35
    return s


def visor(word=None):
    s = Skin(66, 24, 8)
    s.tone(np.clip(.66 - s.y / 60 + (s.blotch(8, 3) - .5) * .25, 0, 1), FELT, .4)
    s.a = ~((np.minimum(s.x, 65 - s.x) + np.minimum(s.y, 23 - s.y)) < 3)
    s.c[(np.minimum(s.x, 65 - s.x) == 2) | (np.minimum(s.y, 23 - s.y) == 2)] *= .7
    if word:
        note = (abs(s.x - 24) < 14) & (abs(s.y - 12) < 9)
        s.c[note], s.glow[note] = pal('f8e06a')[0], .1
        s.c[letters(s, word, 24, 12, 8) & note] = pal('2a1c10')[0]
    else:
        glass = (abs(s.x - 33) < 22) & (abs(s.y - 12) < 7)
        s.tone(np.clip(.7 - (s.x + s.y) / 90, 0, 1), GLASS_, .3, glass)
    return s


GLASS_ = town.GLASS


def mirror_frame():
    s = Skin(58, 24, 3)
    s.a = ~((np.minimum(s.x, 57 - s.x) + np.minimum(s.y, 23 - s.y)) < 5)
    s.tone(np.clip(.7 - s.y / 40, 0, 1), CHROME, .3)
    s.c[(s.x > 2) & (s.x < 55) & (s.y > 2) & (s.y < 21)] = pal('0a0c12')[0]
    return s


def in_mirror(open=1., brow=0., up=0., look=(0, 0), iris=5., low=0., sweat=False):
    """The eyes of whoever drives. open: 0 shut, 1 wide. brow: the inner end goes up (sad) or down (strict). up: how high the brows are. look: where to, in pixels. low: the lower lid comes up."""
    w, h = 78, 27
    s = Skin(w, h, 2)
    x, y = s.x, s.y
    side = np.where(x < 39, -1, 1)
    skin = pal('2a140e', '4a2618', '6e3c24', '945636', 'b8784c')
    v = .46 + .10 * (x > 39) - .012 * abs(x - 39) + .006 * (y - 13)
    v += .22 * poly(s, [(34, 0), (43, 0), (47, 27), (36, 27)]) - .12 * poly(s, [(28, 0), (34, 0), (36, 27), (27, 27)])       # the nose, in flat sides
    v += .10 * poly(s, [(44, 22), (78, 19), (78, 27), (46, 27)]) + .06 * poly(s, [(0, 20), (28, 23), (28, 27), (0, 27)])
    s.tone(np.clip(v, 0, 1), skin, .35)
    for cx, k in ((17, -1), (60, 1)):
        dx, dy = x - cx, y - 14.5
        top, bottom = 7.6 * open, 6.4 * min(open * 1.3, 1) - 3.2 * low
        half = 11.5
        lid = top * np.clip(1 - (abs(dx) / half) ** 2.6, 0, 1)
        sack = bottom * np.clip(1 - (abs(dx) / half) ** 2.2, 0, 1)
        s.c[(abs(dx) < half + 1) & (dy > sack - .5) & (dy < sack + 3.2)] = skin[1]                                   # tired skin below
        eye = (abs(dx) < half) & (dy > -lid) & (dy < sack) if open > .1 else np.zeros_like(s.a)
        s.tone(np.clip(1.05 - .16 * np.clip(3.4 - (dy + lid), 0, 4) - .02 * abs(dx), 0, 1), pal('6e6268', 'a89c9c', 'ddd4c8', 'fbf5e6'), .15, eye)
        R = np.hypot(dx - look[0], dy - look[1])
        s.tone(np.clip(.35 + .09 * (dy - look[1]), 0, 1), pal('2a130c', '55290f', '8a4a1c', 'b86e2c'), .1, eye & (R < iris))
        s.c[eye & (R < iris) & (R > iris - 1.1)] = pal('1c0c08')[0]
        s.c[eye & (R < iris * .46)] = pal('07060a')[0]
        shine_ = eye & (abs(dx - look[0] - 1.5) < 1.6) & (abs(dy - look[1] + 2) < 1.6)
        s.c[shine_] = 1.
        s.c[eye & (abs(dx - look[0] + 2.5) < 1) & (abs(dy - look[1] - 2.5) < 1)] = pal('d8c0a0')[0]
        line = (abs(dx) < half + 1.5) & (dy <= -lid + .6) & (dy > -lid - 1.8) if open > .1 else (abs(dx) < half + .5) & (abs(dy - 3 + 2.2 * (dx / half) ** 2) < 1.2)
        s.c[line] = pal('0c0706')[0]
        s.c[(abs(dx) < half) & (dy > -lid - 3.4) & (dy <= -lid - 1.8)] = skin[1] if open > .1 else skin[2]
        b = -10.6 - up + brow * (dx * k + 2) / 12 + .012 * dx * dx                                                    # dx * k < 0 is towards the nose
        s.c[(abs(dx + k) < 12) & (abs(dy - b) < 1.9)] = pal('0c0808')[0]
        s.c[(abs(dx + k) < 11) & (abs(dy - b + 1.4) < .6)] = pal('2c1a16')[0]
    if sweat:
        q = (np.hypot((x - 73) * 1.3, y - 9) < 2.2) | (abs(x - 73) < 1) & (y > 5) & (y < 9)
        s.c[q] = pal('a8d4ea')[0]
        s.c[(abs(x - 72) < .6) & (abs(y - 9) < 1)] = 1.
    s.glow[:] = .30
    s.a = ~((np.minimum(x, w - 1 - x) + np.minimum(y, h - 1 - y)) < 5)
    s.up[:], s.rough[:] = 0, .3
    return s


def coin():
    s = Skin(20, 20, 3)
    R = np.hypot(s.x - 9.5, s.y - 9.5)
    s.a = R < 10
    s.tone(np.clip(.75 - (s.x + s.y - 18) / 40, 0, 1), BRASS, .3)
    s.c[abs(R - 7.6) < .8] = BRASS[1]
    s.c[letters(s, '1', 10, 10, 13)] = BRASS[0]
    s.glow[:], s.rough[:] = .5, .15
    return s


LOOKS = {'road': dict(open=.78, brow=-3, look=(3, -1)), 'road2': dict(open=.95, brow=-4, up=1, look=(-4, 0), sweat=True), 'you': dict(open=1.05, brow=-3, up=2, look=(0, 1), iris=4.4, sweat=True), 'shut': dict(open=0, brow=-1),
         'ready': dict(open=.66, brow=4, up=-2, look=(0, 0)), 'sad': dict(open=.80, brow=-6, look=(0, 2.5), iris=5.6, low=.5), 'aside': dict(open=.74, brow=-3, look=(-6, 0)), 'pin': dict(open=1.15, brow=-3, up=3, iris=2.6, sweat=True)}
BELOW = Matrix.Rotation(math.radians(-90), 4, 'Z')              # inside the car x is right, y is forward, z is up


class Cabin(Town):
    """In the car. You sit in the back. Everything belongs to one empty thing (self.home) that drives along the street."""
    hand, reach = Eyes.hand, Eyes.reach
    evening = .60                                              # in here it is dark, so the sky must not blind you

    def more(self):
        super().more()
        self.you_ = cutouts.sprites('drive_you', *CASTING['you'], P)

    def bit(self, name, skin, at, thick=.02, turn=0., tilt=0., pixel=Q):
        """Something that belongs to the car."""
        o = slab(name, skin, at, thick, turn, pixel=pixel)
        o.parent = self.home
        o.rotation_euler.x = math.radians(tilt)
        self.all_.append(o)
        return o

    def person(self, p):
        for o in p.objects():
            self.only.objects.link(o)
            if not any(o in q for q in getattr(p, 'things', {}).values()):
                o.parent = self.home
        return p

    def build(self):
        self.street()
        self.home, self.all_ = bpy.data.objects.new('home', None), []
        bpy.context.scene.collection.objects.link(self.home)
        B = self.bit
        # --- in front
        B('wall', Skin(212, 120, 3).tone(A(.2), TYRE_, .3), (0, .84, .10), .05)
        B('dash', dashboard(), (0, .60, .46), .20)
        pad = Skin(212, 44, 4).tone(np.clip(.45 + (Skin(212, 44, 4).blotch(4, 3) - .5) * .4, 0, 1), pal('0e2422', '183a37', '24534d', '357068'), .4)
        B('pad', pad, (0, .57, .826), .02, tilt=-90)
        B('dashtop', dashtop(), (0, .72, .838), .012)
        B('heater', heater(), (0, .60, .215), .16)
        B('floor', mat(), (0, -1.0, .20), .02, tilt=-90)
        B('tunnel', Skin(150, 34, 3).tone(np.clip(.5 + (Skin(150, 34, 3).blotch(6, 3) - .5) * .3, 0, 1), TEAL, .4), (.085, -.02, .21), .17, 90)
        B('tray', tray(), (0, -.12, .425), .012, tilt=-90)
        B('stick', stick(), (.01, .30, .425), .022, tilt=-14, pixel=.0042)
        B('handbrake', handbrake(), (.055, -.16, .425), .035, 90)
        B('pod', pod(), (.30, .56, .826), .12)
        self.dials = [B(f'needle{i}', needle(), (.203 + .198 * i, .546, .903), .004, pixel=Q * .8) for i in (0, 1)]
        self.arrow = B('arrow', arrow(), (.303, .546, .885), .006, pixel=Q * .72)
        self.clock = B('clock', clock(), (-.03, .66, .835), .10)
        self.slips = []
        for n in range(6):
            o = B(f'slip{n}', failed(n + 1), (-.150 + .215 * (n % 2) + .02 * (n // 2 % 2), .592 - .002 * n, .70 - .125 * (n // 2)), .002, pixel=.0044)
            o.rotation_euler.y = math.radians((-5, 4, 3, -6, -3, 5)[n])
            self.slips.append(o)
        B('screen', windscreen(), (0, .80, .80), .03, tilt=37)
        B('visor0', visor('BREATHE'), (.30, .38, 1.215), .015, tilt=16), B('visor1', visor(), (-.30, .38, 1.215), .015, tilt=16)
        B('lining', lining(), (0, .40, 1.375), .02, tilt=90)
        lit = Skin(26, 16, 2).tone(np.clip(.8 - Skin(26, 16, 2).y / 30, 0, 1), CHROME, .3)
        q = (lit.x > 3) & (lit.x < 22) & (lit.y > 3) & (lit.y < 12)
        lit.c[q], lit.glow[q] = pal('f0b860')[0], .6
        B('dome', lit, (0, -.36, 1.352), .01, tilt=90)
        # --- the mirror, and what hangs from it
        stem = Skin(5, 20, 2).tone(A(.5), CHROME, .3)
        B('stem', stem, (0, .345, 1.28), .02)
        self.glass = B('mirror', mirror_frame(), (0, .32, 1.155), .035)
        self.seen = {k: B(f'seen_{k}', in_mirror(**f), (0, .3175, 1.174), .002, pixel=.0041) for k, f in LOOKS.items()}
        m = mask_skin(22, 26, far=True)
        m.a = (((m.x - 10.5) / 11.2) ** 2 + ((m.y - 11.5) / 14.2) ** 2) < 1
        tag = Skin(22, 58, 2)
        tag.a[:] = False
        tag.a[32:58], tag.c[32:58], tag.glow[32:58] = m.a, m.c, m.glow * .4
        tag.a[:33, 10:12], tag.c[:33, 10:12] = True, pal('c8281e')[0]
        self.charm = B('charm', tag, (0, .30, 1.165), .006, pixel=.0046)
        about(self.charm, 0, 58 * .0046)
        # --- the seats
        ring = Skin(56, 56, 2)
        R = np.hypot(ring.x - 27.5, ring.y - 27.5)
        ring.tone(np.clip(.95 - ring.y / 90, 0, 1), pal('6a5c48', 'a89674', 'd6c6a0', 'f2e8cc'), .3)
        ring.a = (abs(R - 25) < 2.6) | (abs(ring.y - 27.5) < 2.4) & (R < 25) | (abs(ring.x - 27.5) < 2.4) & (R < 25) & (ring.y > 27) | (R < 8)
        ring.tone(np.clip(.8 - ring.y / 90, 0, 1), CHROME, .3, (R < 5) | (abs(ring.y - 27.5) < 1) & (R < 23))
        self.wheel = B('wheel', ring, (.30, .40, .655), .025, tilt=-20)
        for k, x in (('learner', .31), ('examiner', -.31)):
            B(f'back_{k}', seat_back(k), (x, -.24, .26), .10, tilt=-4)
            B(f'rest_{k}', headrest(), (x, -.25, .905), .08)
        # --- the sides
        for k, x in (('R', .60), ('L', -.62)):
            B(f'side{k}', body(fine=2), (x, 0, 0), .025, 90, pixel=P / 2)
        for i, wx in enumerate(town.WHEELS):
            B(f'tyre{i}', town.wheel(), (.62, (wx - town.W / 2) * P, 0), .02, 90, pixel=P)
        self.roof = B('roof', Skin(100, 200, 4).tone(np.clip(.66 + (Skin(100, 200, 4).blotch(20, 3) - .5) * .2, 0, 1), town.KINDS['mini']['high'], .3), (0, .36, 1.42), .012, tilt=90, pixel=.0125)
        self.box = B('box', learner(), (.17, -.36, 1.40), .34, 90, pixel=P)
        self.ear = B('ear', Skin(24, 18, 2).tone(np.clip(.7 - Skin(24, 18, 2).y / 40, 0, 1), TEAL, .3), (.70, .60, .86), .10, 90)
        self.blink = [B(f'blink{i}', Skin(12, 9, 1).tone(A(1.), pal('ff9a1e', 'ff9a1e'), 0), (.615, y, .50), .01, 90) for i, y in enumerate((-1.30, 1.18))]
        # --- the people
        self.driver = self.person(Robber(name='learnerB', **WHO['learner'], lower=False))
        board_ = slab('list', clipboard(), (0, 0, 0), .012, pixel=.0088)
        self.judge = self.person(Robber(name='examinerB', **{**WHO['examiner'], 'skirt': 0}, lower=False, things={'list': board_}))
        self.hands = [self.hand(), self.hand(left=True)]
        for h in self.hands:
            for o in h.objects():
                self.only.objects.link(o)
                o.parent = self.home
        self.bag = Part('bag', loft([(.150, .012, .012, 0), (.196, .064, .056, 0), (.206, .080, .070, 0), (.180, .058, .052, .004), (.128, .036, .034, 0), (.096, .062, .058, 0), (.050, .118, .108, .006), (-.030, .158, .142, 0), (-.105, .160, .146, -.004), (-.160, .128, .118, 0), (-.180, .070, .064, 0)], 11), sack).o
        self.bag.parent = self.home
        self.all_.append(self.bag)
        self.coin = B('coin', coin(), (0, 0, 0), .008, pixel=.0036)
        about(self.coin, 0, .036)
        self.you = Actor(self, 'you', self.you_, pixel=P)
        self.flying = slab('lostL', learner(), (0, 0, 0), .02, pixel=P)
        self.bits = self.scraps('bits', 26, (.95, .90, .78), (0, 0, 0), (.4, .4, .1), ((1.6, .3, .3), (1.4, 0, .9)), big=2, g=2.2, drag=1.6, seed=9)
        self.dust = self.scraps('dust', 60, (.62, .46, .42), (0, 0, .1), (.9, .3, .05), ((.8, .3, .4), (0, -.1, .7)), big=2, g=1.4, drag=3)
        # --- light
        self.lamp('dome', (0, -.36, 1.27), None, .05, 2.6, (1, .74, .44))
        self.lamp('dials', (.30, .50, .74), None, .05, .35, (1, .60, .30))
        self.lamp('front', (0, 1.3, 1.5), (0, 0, 1.0), .5, 16, (1, .68, .44))
        self.lamp('face', (0, -.9, 1.25), (0, .1, 1.05), .3, 2.4, (1, .82, .66), True)
        self.lamp('side', (1.7, .5, 1.5), (0, .1, 1.05), .4, 0, (1, .84, .70), True)
        self.lamp('you', (2.28, -.30, 1.62), None, .12, 0, (1, .84, .70), True)      # on the pavement, not in the car
        self.lamp('radio', (0, .30, .66), None, .08, 1.3, (1, .72, .44))
        self.lamp('rear', (.05, -1.15, 1.10), None, .15, 5.5, (.66, .74, 1))      # what is left of the day, through the window behind you
        for k in ('dome', 'dials', 'front', 'face', 'side', 'radio', 'rear'):
            self.lamps[k][0].parent = self.home

    # ---- the car and the camera ----
    def there(self, t, X, outside=False, wide=0.):
        self.M = Matrix.Translation((X, 0, 0)) @ BELOW
        self.home.matrix_world = self.M
        self.view(min(X, 3.0) if outside else X + 2.2, not outside)      # when the car drives off, the sun stays here with you
        self.life(t)
        for o in self.beacons[1::2]:
            o.hide_render = outside
        for o in self.front:
            o.hide_render = True
        for o in (self.coin, self.arrow, *self.blink, self.flying):
            o.hide_render = True
        for h in self.hands:
            for o in h.objects():
                o.hide_render = outside
        self.you.hide()
        self.bits(0), self.dust(0)
        self.level('side', 0), self.level('face', 0 if outside else 1), self.level('front', .4 if outside else 1), self.level('sun', 1 if outside else .35)
        self.lamps['side'][0].data.energy = 16 if outside else 0
        self.lamps['you'][0].data.energy = 0
        self.swing(0)
        T = pace.now(t)
        for o, a in zip(self.dials, (112 + 3 * math.sin(T * 7), 70 + 2 * math.sin(T * 11))):
            o.rotation_euler.y = math.radians(-a)

    def swing(self, a, side=0.):
        self.charm.rotation_euler = (math.radians(a), math.radians(side), 0)

    def reflect(self, k):
        for n, o in self.seen.items():
            o.hide_render = n != k

    def act(self, who, p, face, at):
        """p: a pose from acting.py. at: which seat."""
        who.look_like(**{'mask': None, **face})
        q = dict(p)
        q['at'] = (at[0], at[1], at[2])
        who.pose(**q)
        for things in who.things.values():
            for o in things:
                o.matrix_world = self.M @ o.matrix_world

    def grip(self, h, lift=0., right=True, left=True):
        """Your hands on the front seats."""
        j = .004 * math.sin(h * 9)
        for me, k, on in ((self.hands[0], 1, right), (self.hands[1], -1, left)):
            for o in me.objects():
                o.hide_render = not on
            if on:
                self.reach(me, (.165 * k, -.27 + .02 * lift, .925 + j + .03 * lift), (.10 * k, -.34, -.12), (-.10 * k, .9, .45), (0, .3, -1), [.55, .62, .66, .62, .55], 'R' if k == 1 else 'L')

    def eye(self, at, to, *a, **k):
        self.look(self.M @ V(at), self.M @ V(to), *a, **k)

    def loot(self, at, turn=0., tip=0., roll=0.):
        self.bag.hide_render = False
        self.bag.location, self.bag.rotation_euler = at, (math.radians(tip), math.radians(roll), math.radians(turn))

    # ---- 2 ----
    def mirror(self, t):
        """The driver looks at you. You look at the driver. Nobody planned this."""
        self.there(t, .05 + .22 * t)
        h = step(t)
        MIR, SIG = 1.35, 2.90
        breath = math.sin(h * 11) * math.exp(-h * .5)
        flick = grow(h, SIG - .15, SIG + .02) * (1 - grow(h, SIG + .22, SIG + .45))
        self.act(self.driver, drive(yaw=180, lean=12 + 1.5 * breath, nod=-4 - 5 * grow(h, 1.15, 1.3) + 5 * grow(h, 2.4, 2.6), shrug=.030 - .014 * grow(h, 2.4, 2.8), tilt=3 * grow(h, 1.2, 1.35) * (1 - grow(h, 2.4, 2.6)),
                                    L=(.13 + .05 * flick, -.335 + .03 * flick, .79 - .05 * flick)), F('panic', said('mirror')), FRONT_)
        nod = grow(h, 3.95, 4.12) * (1 - grow(h, 4.3, 4.5))
        k = frame(t, 3.5) % 2 * (h < 3.8)
        self.act(self.judge, sit(yaw=172, look=-52, nod=18 + 8 * nod - 10 * grow(h, 4.5, 4.7), tilt=-3, L=arm(34, 5, 86, 26, -50), R=arm(36 - 4 * k, 7 + k, 84 - 8 * k, 24, 40), lc='grip', rc='pinch', held={'list': ('L', (.02, .03, -.04), 0, -14)}), F('strict') if h < 4.4 else F('kind'), SIDE_)
        self.reflect('road2' if h < 1.22 else 'you' if h < 2.35 else 'shut' if h < 2.62 else 'ready' if h < 3.7 else 'road')
        self.arrow.hide_render = not (h > SIG + .12 and (h - SIG - .12) % .70 < .38)
        on = t < 3.0                                               # the camera leans forward, past your hands
        self.grip(h, right=on, left=on)
        self.loot((.02, -.60, .60), 6, -8)
        self.swing(3 * math.sin(t * 2.6), 4 * math.sin(t * 1.9))
        a, b = SM((t - .55) / 1.0), SM((t - 2.62) / .62)
        at = V((0, -1.00, 1.10)).lerp(V((-.01, -.46, 1.165)), a).lerp(V((-.015, -.06, 1.12)), b)
        to = V((0, .8, 1.03)).lerp(V((0, .32, 1.215)), a).lerp(V((.275, .56, .885)), b)
        self.eye(at, to, 23 + 19 * a - 10 * b + 2.5 * SM((t - 3.2) / 2.2), 4.5, focus=float(np.interp(t, (0, .55, 1.4, 2.6, 3.2), (1.25, 1.25, .78, .78, 1.12))), roll=.7 * math.sin(t * 1.3), t=t)

    # ---- 4 ----
    def whisper(self, t):
        """Is this your test?"""
        self.there(t, 1.02 + .22 * t)
        h = step(t)
        turn = grow(h, 1.55, 1.75) * (1 - .55 * grow(h, 3.2, 3.5))
        down = grow(h, 2.95, 3.2)
        self.act(self.driver, drive(yaw=180, look=84 * turn, twist=12 * turn, lean=11 - 3 * turn, nod=-3 + 10 * down, tilt=-6 * turn, shrug=.012 + .02 * grow(h, 2.4, 2.55) * (1 - down)), {**F('sad' if h > 2.3 else 'nervous', said('seventh')), **({'eye': 'aside'} if h < 1.5 else {})}, FRONT_)
        k = frame(t, 3.1) % 2
        self.act(self.judge, sit(yaw=172, look=-20, nod=20, tilt=2, L=arm(34, 5, 86, 26, -50), R=arm(36 - 4 * k, 7 + k, 84 - 8 * k, 24, 40), lc='grip', rc='pinch', held={'list': ('L', (.02, .03, -.04), 0, -14)}), F('strict'), SIDE_)
        self.reflect('you' if h < 1.5 else 'aside' if h < 2.3 else 'sad')
        on = t < 3.05
        self.grip(h, lift=grow(h, .0, .3), right=on, left=on)
        self.loot((.02, -.66, .56), 6, -8)
        self.swing(2 * math.sin(t * 2.2), 4 * math.sin(t * 1.7))
        a, b = SM(t / 1.5), SM((t - 2.72) / .75)
        at = V((-.02, -.86, 1.12)).lerp(V((-.05, -.74, 1.13)), a).lerp(V((-.02, -.26, 1.00)), b)
        to = V((.12, .5, 1.03)).lerp(V((.20, .3, 1.06)), a).lerp(V((-.035, .60, .655)), b)
        self.eye(at, to, 27 + 6 * a + 4 * b + 2 * SM((t - 3.2) / 1.0), 4.5, focus=float(np.interp(t, (0, 2.7, 3.35), (.98, .86, 1.0))), roll=.6 * math.sin(t * 1.4), t=t)

    # ---- 8 ----
    def brake(self, t):
        """She has waited all afternoon for this."""
        SLAP, STOP = 1.62, 1.78
        go = max(t - STOP, 0)
        self.there(t, 2.30 + .24 * min(t, STOP) + .05 * (1 - math.exp(-go * 12)))
        h = step(t)
        up, hit = grow(h, SLAP - .28, SLAP - .10), grow(h, SLAP - .08, SLAP)
        f = 1 - math.exp(-max(h - STOP, 0) * 9)
        self.act(self.driver, drive(yaw=180, lean=8 + 26 * f, nod=-4 - 24 * f, look=30 * grow(h, .2, .4) * (1 - grow(h, 1.3, 1.5)), shrug=.01 + .03 * f, hair=(.05 * f, 0)), F('nervous' if h < SLAP else 'terror'), FRONT_)
        talk = said('emergency', 'smile')
        self.act(self.judge, sit(yaw=172, look=-66 + 40 * up, nod=2 - 6 * f, tilt=-7 * (1 - up), lean=6 + 8 * hit + 6 * f, twist=-6 * up,
                                 L=arm(34 + 60 * up - 24 * hit, 5, 86 - 60 * up + 8 * hit, 26 - 20 * up, -50 + 130 * hit), R=arm(36, 7, 84, 24, 40), lc='grip', rc='pinch', hair=(.02 * f, 0), held={'list': ('L', (.02, .03, -.04), 0, -14 - 60 * hit)}), F('kind', talk) if h < SLAP - .2 else F('calm'), SIDE_)
        self.reflect('road' if h < .5 else 'aside' if h < SLAP else 'pin')
        self.grip(h, lift=1.5 * f)
        z = .62 + 1.6 * go - 1.9 * go * go
        self.loot((.04 + .10 * go, -.62 + 1.9 * go * (go < .5) + .95 * (go >= .5), z), 6 + 40 * go, -8 + 160 * go, 60 * go)
        self.swing(-70 * f + 4 * math.sin(t * 3) * (go == 0), 3 * math.sin(t * 2))
        self.bits(go, self.M @ V((-.1, .1, .95)))
        a = SM(t / 1.5)
        j = f * (1 - .35 * SM(go / .8))
        at = V((.03, -.92, 1.11)).lerp(V((.04, -.80, 1.11)), a) + V((0, .34, -.03)) * j
        to = V((-.10, .5, 1.04)).lerp(V((-.14, .4, 1.05)), a) + V((.12, .1, -.16)) * j
        self.eye(at, to, 27 + 5 * a - 5 * j, 4.5, focus=.95, roll=.5 * math.sin(t * 1.4) - 5 * j, shake=.014 * math.exp(-go * 7) * (go > 0), t=t)

    # ---- 10 ----
    def coin_(self, t):
        """Everything you stole."""
        self.there(t, 3.0)
        h = step(t)
        IN, END = .42, 1.60
        u = min(max((t - IN) / (END - IN), 0), 1)
        fall = min(max((t - END) / .16, 0), 1)
        x = .12 - .24 * (1 - (1 - u) ** 1.7)
        j = math.exp(-t * 6) * math.cos(t * 24)
        self.loot((.20, .64, .985 + .015 * j), 20, 0, -98 + 3 * j)
        c = self.coin
        c.hide_render = t < IN - .12
        c.location = (x, .60 - .03 * u, .828 + .036 - .031 * fall)
        spin = 20 - 9 * u
        c.rotation_euler = (math.radians(-86 * fall + 6 * math.sin(t * 9) * (1 - fall)), math.radians(-(x - .12) / .036 * 57.3), math.radians(spin))
        lookat = grow(h, IN, IN + .25)
        self.act(self.driver, drive(yaw=180, look=30 * lookat, lean=14, nod=-2 + 16 * lookat, shrug=.02), F('shock', 'press'), FRONT_)
        self.act(self.judge, sit(yaw=172, look=-58 * lookat, nod=4 + 12 * lookat, lean=8, tilt=-5 * lookat, L=arm(34, 5, 86, 26, -50), R=arm(36, 7, 84, 24, 40), lc='grip', rc='pinch', held={'list': ('L', (.02, .03, -.04), 0, -14)}), F('strict') if h < 1.7 else F('confused', 'press'), SIDE_)
        self.reflect('pin' if h < .5 else 'aside')
        self.grip(h)
        self.swing(-24, 64 + 3 * math.sin(t * 5) * math.exp(-t))        # it got caught on the mirror when the car stopped
        p = SM(t / 2.2)
        self.eye((-.115, -.70 + .16 * p, 1.10), (-.01, .6, .92 - .02 * p), 34 + 6 * p, 4, focus=1.30 - .14 * p, roll=.5 * math.sin(t * 1.4), shake=.010 * math.exp(-t * 8), t=t)

    # ---- 12 ----
    def mask(self, t):
        """Mirror. Signal. Somebody has been waiting for you to get out."""
        MASK, SIG, GO = .55, 2.88, 3.62
        g = max(t - GO, 0)
        X = 3.0 + (-.05 * SM(g / .12) + 9.5 * max(g - .10, 0) ** 1.6 if g else 0)
        self.there(t, X, True)
        h = step(t)
        down, up = grow(h, MASK, MASK + .20), grow(h, MASK - .28, MASK - .04) * (1 - grow(h, MASK + .24, MASK + .46))
        glance = grow(h, 1.02, 1.16) * (1 - grow(h, 2.3, 2.5))
        flick = grow(h, SIG - .2, SIG - .05) * (1 - grow(h, SIG + .1, SIG + .3))
        hand = V((-.13, -.335, .76)).lerp(V((-.09, -.20, 1.13 + .16 * (1 - down))), up)
        self.act(self.judge, drive(yaw=180, look=-38 - 26 * glance, nod=-2, lean=4 + 4 * (h > SIG), tilt=-5 * glance, shrug=.012 * up, R=tuple(hand), L=(.13 + .05 * flick, -.335, .79 - .04 * flick)), {**F('strict', said('mirror2', 'smile')), 'mask': down}, FRONT_)
        self.reflect('road')
        for o in self.driver.objects():
            o.hide_render = True
        self.loot((-.30, .02, .84), 90, -4)
        on = h > SIG and (h - SIG) % .70 < .40
        for o in self.blink:
            o.hide_render = not on
        self.box.hide_render = t > GO + .06
        self.swing(3 * math.sin(t * 2.2), 0)
        # you, on the pavement behind it
        beat = 'lost' if h > GO + .55 else f'clap{frame(t, 4) % 2}' if h < GO + .1 else 'clap0'
        self.you.show(beat, 2.62, 0, .95)
        if t > GO + .06:                                           # the L stays behind
            T = t - GO - .06
            u = min(T / .57, 1)                                    # it turns over once and lands in your hands: `lost` holds it from the same picture on
            self.flying.hide_render = beat == 'lost'
            self.flying.location, self.flying.rotation_euler = (2.60 - .105 * u, -.17 + 1.05 * u, 1.42 + 1.5 * u * (1 - u) - .76 * u), (0, math.radians(-360 * u), 0)
        self.dust(g, (2.2, -.5, 0))
        p = SM(t / 3.6)
        self.lamps['side'][0].data.energy = 11
        left = SM((t - GO - .30) / .6)                             # only you are left
        if left:
            self.lamps['you'][0].data.energy = 14 * left
        self.look((3.16 - .10 * p - .30 * left, -2.55 + .20 * p, 1.20), (3.0 - .02 * p - .28 * left, 0, 1.10 + .02 * p - .10 * left), 50 + 7 * p - 7 * left, 4.5, focus=float(np.interp(t, (GO, GO + .4), (2.10, 3.3))), shake=.012 * math.exp(-g * 5) * (g > 0), t=t)


FRONT_, SIDE_ = (.30, .02, .04), (-.30, .02, .04)


FILM = 'driving_test'
T = [0]                                                        # each shot and how long it lasts
SHOTS = []
for _long, _place, _what in ((3.4, Road, 'out'), (5.4, Cabin, 'mirror'), (3.5, Road, 'crawl'), (4.2, Cabin, 'whisper'), (5.6, Road, 'chase'), (4.1, Road, 'signal'), (5.5, Road, 'zebra'),
                            (2.6, Cabin, 'brake'), (4.3, Road, 'fly'), (2.2, Cabin, 'coin_'), (5.3, Road, 'passed'), (4.7, Cabin, 'mask'), (5.8, Road, 'again')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), _place, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])                     # picture second, film second: put more pairs in between to slow a moment down
SHOTS = PACE.shots(SHOTS)

say = lambda shot, t, *a, **k: voice.say(AT[shot] + t, *a, **k)
LINES = PACE.lines([
    say('out', 1.95, 'drive', 'DRIVE!', .20, 'near', db=4),
    say('mirror', .15, 'mirror', 'MIRROR.|SIGNAL.', .20, 'near', words=(1.2, 2.75)),
    say('crawl', 1.35, 'good', 'VERY GOOD.', .20, 'near'),
    say('whisper', .15, 'test', 'IS THIS|YOUR TEST?', .20, 'ear'),
    say('whisper', 1.80, 'seventh', 'MY SEVENTH.', .20, 'near'),
    say('chase', 2.45, 'pull', 'PULL OVER!', .20, 'phone'),
    say('signal', .10, 'safe', "WHEN IT'S SAFE.", .20, 'near'),
    say('zebra', 2.20, 'thanks', 'THANK YOU, DEAR.', .20, 'near'),
    say('brake', .15, 'emergency', 'EMERGENCY STOP,|PLEASE.', .20, 'near'),
    say('passed', .95, 'passed', 'YOU PASSED!', .20, 'near'),
    say('mask', .95, 'mirror2', 'MIRROR.|SIGNAL.', .20, 'near', words=(.05, 1.95)),
    say('again', 4.10, 'drive2', 'DRIVE!', .20, 'near', db=4)])
NAMES = {q['name']: i for i, q in enumerate(LINES)}


ROOMS = {'Road': 'street', 'Cabin': 'car'}                     # where it sounds like what


def cues():
    """Every sound and the moment it belongs to. One clear sound for one thing you see, and nearly silence between them. The voices (LINES) go on top."""
    from soundtrack import bed, cue
    at = lambda shot, t, name, *a, **k: cue(AT[shot] + t, name, *a, **k)
    wet = lambda shot, t, i, db=0., **k: at(shot, t, f'e_wet_{i % 9 + 1}', 'foley', db, cut=.30, label='step', **k)
    click = lambda shot, t, db=-6., **k: [at(shot, t, 'blink_on', 'foley', db, label='turn signal', **k)]
    clicks = lambda shot, t, n, db=-6.: [q for i in range(n) for q in (*click(shot, t + .70 * i, db), *click(shot, t + .70 * i + .39, db - 5, pitch=-4))]
    write = lambda shot, t, long, db=-8., n=1: at(shot, t, f'pencil_{n}', 'paper', db, anchor='start', cut=long, fade_in=.03, fade_out=.08, label='pencil', pan=.3)
    out = []
    for a, b, place, what in SHOTS:                                # the town far away, or the little engine around you
        if place is Road:
            out.append(bed(a, b, 'town', -50))
        if what in ('mirror', 'whisper', 'brake'):
            out.append(bed(a, b, 'idle_in', -43))
        if what in ('crawl', 'signal', 'zebra'):
            out.append(bed(a, b, 'idle_out', -46))
    # the doors, four steps, and into a car
    out += [cue(.05, 'slam_2', 'hit', 1.5, with_=[cue(0, 'e_door', 'hit', -3)], label='bank doors'), wet('out', .36, 0, -1), wet('out', .65, 3, 0, pitch=-2), wet('out', .93, 5, 1),
            at('out', 1.50, 'body_1', 'hit', 0, with_=[cue(.02, 'creak_2', 'foley', -5, cut=.5), cue(.05, 'crumple_1', 'foley', -4)], label='into the car')]
    # mirror, signal
    out += [write('mirror', .30, .85), at('mirror', 1.42, 'rubber_1', 'foley', -9, cut=.35, label='mirror turns'), write('mirror', 1.98, .60, n=2), *clicks('mirror', 3.02, 4)]
    # the fastest getaway in the world
    out += [at('crawl', .36, 'slam_4', 'hit', -1, with_=[cue(.03, 'e_door', 'hit', -7)], label='car door falls shut'), at('crawl', .80, 'drive_1', 'vehicle', -9, anchor='start', cut=2.65, fade_in=.25, fade_out=.40, label='pulls away'),
            write('crawl', 2.95, .50, -10)]
    # his seventh
    out += [at('whisper', .06, 'cloth_1', 'foley', -5, label='you lean over'), at('whisper', 3.42, 'crumple_2', 'paper', -5, cut=.5, label='six slips'), write('whisper', 3.72, .45, -9)]
    # ten of them, at twenty
    out += [at('chase', .30, 'siren', 'hit', -11, anchor='start', cut=2.05, fade_in=.15, fade_out=.25, label='sirens'), at('chase', 2.42, 'latch_2', 'foley', -4, label='megaphone on'), at('chase', 3.55, 'latch_1', 'foley', -6, label='megaphone off'),
            at('chase', 3.80, 'siren_1', 'hit', -15, anchor='start', cut=1.75, fade_in=.2, fade_out=.3, label='sirens')]
    # so everybody signals
    wave = lambda t, db: [at('signal', t + .5 * j, 'blink_on', 'foley', db, with_=[cue(.10 * i, 'blink_on', 'foley', db - i * .4, pitch=(-3, 2, -1, 4)[i - 1]) for i in range(1, 5)], label='turn signals', pan=.3 - .6 * j) for j in (0, 1)]
    out += [*click('signal', 1.95, -5), *wave(2.13, -4), *wave(3.23, -8)]
    # nobody has ever crossed a road more slowly
    out += [at('zebra', .05, 'brake_1', 'foley', -8, cut=.6, label='brakes'), *(wet('zebra', t, i, -4, pitch=2) for i, t in enumerate((.72, 1.25, 1.78))), at('zebra', 1.98, 'sigh_2', 'foley', -9, cut=.45, fade_out=.1, label='a policeman sighs'),
            *(wet('zebra', t, i + 4, -4, pitch=2) for i, t in enumerate((4.32, 4.85, 5.36)))]
    # emergency stop, please
    out += [at('brake', 1.62, 'e_slap', 'hit', 0, label='hand on the dashboard'), at('brake', 1.80, 'skid_1', 'hit', -1, anchor='start', cut=.80, fade_out=.02, label='tyres'), at('brake', 1.96, 'body_2', 'hit', -4, with_=[cue(.05, 'crumple_3', 'foley', -4)], label='everything flies')]
    # they were too close
    out += [at('fly', .01, 'skid_2', 'hit', -3, anchor='start', cut=.95, fade_out=.30, label='tyres'), at('fly', .55, 'whoosh_4', 'whoosh', 0, label='the first one flies'),
            at('fly', 1.33, 'whoosh_1', 'whoosh', -2, label='the second'), at('fly', 1.92, 'crash_2', 'hit', 1, cut=1.0, fade_out=.3, label='lands'), at('fly', 2.12, 'whoosh_3', 'whoosh', -4, label='the third'),
            at('fly', 2.70, 'crash_1', 'hit', -1, cut=.9, fade_out=.3, label='lands'), at('fly', 3.48, 'crash_2', 'hit', -3, cut=.8, fade_out=.3, pitch=-2, label='lands'), at('fly', 3.62, 'body_1', 'hit', -4, with_=[cue(.03, 'creak_1', 'foley', -8, cut=.4)], label='back on four wheels')]
    # everything you stole
    out += [at('coin_', .08, 'crumple_1', 'foley', -8, cut=.35, label='the bag'), at('coin_', .42, 'spin_2', 'coin', -1, anchor='start', cut=1.16, fade_out=.04, label='one coin rolls'), at('coin_', 1.70, 'coin_2', 'coin', 1, label='and falls over')]
    # seven tries
    out += [at('passed', .60, 'card_1', 'hit', -2, with_=[cue(0, 'body_3', 'hit', -3)], label='stamp'), at('passed', 2.42, 'sniff_1', 'foley', -3, label='sniff'), wet('passed', 3.32, 2, 1), wet('passed', 3.56, 6, -2), wet('passed', 3.80, 1, -2),
            at('passed', 4.02, 'cloth_1', 'foley', 0, with_=[cue(.02, 'body_3', 'hit', -7)], label='hug'), at('passed', 4.10, 'claps_1', 'foley', -4, anchor='start', cut=1.20, fade_in=.05, fade_out=.10, label='the police clap'), at('passed', 4.78, 'sniff_2', 'foley', -6, label='the chief too')]
    # mirror, signal
    out += [at('mask', .66, 'e_mask_1', 'foley', 1, with_=[cue(0, 'cloth_1', 'foley', -6, cut=.35)], label='mask'), *clicks('mask', 2.88, 1), at('mask', 3.64, 'skid_1', 'hit', -4, anchor='start', cut=.55, fade_out=.20, label='tyres'),
            at('mask', 3.70, 'drive_2', 'vehicle', -2, anchor='start', cut=1.0, fade_out=.5, label='and gone'), at('mask', 4.10, 'card_1', 'foley', 1, label='the L in your hands')]
    # five metres
    out += [wet('again', .26, 4, -4), wet('again', .79, 7, -4), wet('again', 1.24, 0, -5), at('again', 2.27, 'slam_2', 'hit', 1, with_=[cue(0, 'e_door', 'hit', -3)], label='bank doors'), wet('again', 2.56, 2, -2), wet('again', 2.80, 5, -1),
            at('again', 3.18, 'body_1', 'hit', 0, with_=[cue(.02, 'cloth_1', 'foley', -3)], label='on your back'), at('again', 3.63, 'e_plate_1', 'foley', -1, label='the L falls'), at('again', 3.77, 'e_land', 'foley', 0, with_=[cue(.03, 'coin_1', 'foley', -5)], label='the money lands'), at('again', 5.22, 'sigh_2', 'foley', -4, cut=.55, fade_out=.1, label='sigh')]
    # what else you would hear if you stood there
    out += [bed(AT['mirror'], AT['crawl'], 'town', -56), bed(AT['fly'], AT['passed'], 'e_wind', -48), at('out', .30, 'breaker_1', 'foley', -12, label='the alarm starts'), at('out', 1.0, 'cloth_1', 'foley', -5, label='your coat'), at('out', 2.35, 'slam_3', 'hit', -3, label='car door'),
            at('mirror', .95, 'squeak_1', 'foley', -14, label='the mirror turns'), at('mirror', 2.55, 'gulp_1', 'voice', -16, cut=.5, label='he swallows'), at('crawl', 1.9, 'flap_1', 'foley', -7, pan=.5, label='a pigeon'), at('crawl', 2.7, 'flap_3', 'foley', -10, pan=-.4, label='it overtakes'),
            at('whisper', 1.0, 'rubber_1', 'foley', -12, label='the seat'), at('chase', 1.2, 'cars_by', 'vehicle', -16, anchor='start', cut=4.6, fade_in=.6, fade_out=.8, label='ten police cars, slowly'), at('chase', 4.9, 'dog_1', 'voice', -15, pan=.6, label='a dog on the pavement'),
            at('signal', .8, 'horn_1', 'vehicle', -17, cut=.35, fade_out=.1, pan=.5, label='somebody behind'), at('zebra', 2.9, 'bike_1', 'foley', -17, cut=1.1, fade_out=.3, pan=-.6, label='a bicycle waits'), at('zebra', 3.9, 'sniff_1', 'voice', -12, pan=.3, label='a police officer is bored'),
            at('brake', .5, 'pencil_1', 'paper', -9, cut=.4, label='she smiles and writes'), at('fly', 1.05, 'whoosh_low', 'whoosh', -2, label='through the air'), at('fly', 2.9, 'screams_1', 'voice', -11, label='ten cars of police'), at('fly', 4.0, 'e_plate_2', 'foley', -7, label='a wheel cap'),
            at('passed', 2.2, 'cheer_2', 'voice', -12, anchor='start', cut=3., fade_in=.2, fade_out=.6, label='fifty police'), at('mask', 1.6, 'gasp_1', 'voice', -11, label='you see the car'), at('mask', 2.2, 'gulp_1', 'voice', -14, cut=.5, label='you swallow'), at('again', 4.3, 'dog_1', 'voice', -16, pan=-.5, label='a dog'), at('again', 4.75, 'claps_2', 'voice', -17, cut=.7, fade_out=.2, label='one officer claps')]
    return PACE.cues(out)


def music():
    """A chase, until they look at each other. From then on the slowest getaway music in the world."""
    from music import tune
    s = lambda shot, t: AT[shot] + t
    return [tune(0, s('mirror', .02), 'chase', 1, end='stop'), tune(s('mirror', 1.95), s('signal', 3.95), 'sneak', -2, end='fade', fade=(.3, .5)),
            tune(s('zebra', .15), s('brake', 1.58), 'stroll', -1, end='cut', room='car'), tune(s('coin_', 1.95), s('mask', .60), 'proud', -1, fade=(.5, 1.0)),
            tune(s('mask', .75), s('mask', 3.55), 'stare', -3, end='cut'), tune(s('mask', 3.62), s('again', 2.22), 'chase', 1, end='cut'), tune(s('again', 3.95), T[-1], 'sneak', -3, at=8, end='cut', fade=(.5, .1))]
