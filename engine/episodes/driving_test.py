"""Getaway driving test: you robbed the bank, and your driver is in the middle of his driving test."""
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
import folk
import pace
import props
import town
import voice
from acting import Act, alive, arm, drive, pose, sit, stand
from pixel import Skin, pal, slab
from robbing_the_bank import CAST, Clerk, Robber, lolly, sandwich
from stage import N, P, SM, Actor, power, shine
from town import AMBER, BRASS, CHROME, KERB, ZEBRA, Car, Town, again, learner, letters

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


def needles():
    """Two needles and the beginning of a very long scarf."""
    s = Skin(24, 30, 3)
    x, y = s.x, s.y
    wool = (abs(x - 11.5) < 7) & (y > 9)
    s.a = wool | (abs(x - 3 - y * .7) < .9) & (y < 14) | (abs(x - 20 + y * .7) < .9) & (y < 14)
    s.c[:] = pal('fff0cf')[0]
    s.c[wool] = pal('d8385a')[0]
    s.c[wool & ((y // 4) % 2 == 0)] = pal('f0b84a')[0]
    s.c[wool & ((x + y) % 3 == 0)] *= .8
    return s


def scarf(k=0):
    """Three metres of it, seen from the side. It leaves her hands on the left and comes along on the ground."""
    w, h = N(3.4), N(1.0)
    s = Skin(w, h, 3)
    x = s.x * P
    mid = h - 7 - (h - 13) * np.exp(-x / .24) - 3.2 * np.sin(x * 5.5 + k * 2.1) * np.clip(x * 1.2, 0, 1) - 2
    d = s.y - mid
    s.a = abs(d) < 6.2 + 1.4 * np.sin(x * 9 + k)
    c = pal('d8385a', 'f0b84a', '3f8a86', 'e6dcc4', '7a5a9a')[(s.x // 15) % 5]
    s.c[:] = c * (.95 - .30 * np.clip(d / 6, -1, 1) - .16 * ((s.x + s.y) % 3 == 0))[..., None]
    tip = (s.x > w - 9) & (s.x % 3 > 0)
    s.a &= ~((s.x > w - 9) & (s.x % 3 == 0)) & (s.x < w - 1)
    s.c[tip] = pal('d8385a')[0]
    return s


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
    return make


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
    'back': (sit(yaw=46, look=112, twist=16, lean=4, nod=-4, L=arm(-16, 30, 44, -10, 60), R=(-.16, -.34, .80), rc=.8), UPHAIR(F('panic'))),       # looks behind
    'sink': (sit(yaw=54, look=8, lean=-10, hips=.41, shrug=.035, nod=12, L=arm(34, 4, 112, 36, 40), R=arm(30, 4, 118, 40, 40), lc=.9, rc=.9), UPHAIR(F('nervous'))),
    'howl': (sit(yaw=70, lean=34, nod=-26, L=arm(96, 20, 30, 0, 70), R=arm(82, 24, 40, 0, 70), lc='spread', rc='spread', hair=(.05, 0), cloth=(.03, 0)), UPHAIR(F('terror'))),
    'clap0': (sit(yaw=24, lean=4, L=arm(42, 10, 92, 14), R=arm(42, 10, 92, 14), lc=.12, rc=.12), UPHAIR(F('confused'))),
    'clap1': (sit(yaw=24, lean=5, nod=5, L=arm(44, 6, 92, 38), R=arm(44, 6, 92, 38), lc=.12, rc=.12), UPHAIR(F('confused', 'smile'))),
    'front': (sit(yaw=4, lean=14, nod=-6, L=(.18, -.33, .86), R=(-.18, -.33, .86), lc=.75, rc=.75), UPHAIR(F('nervous'))),
    'spin': (S(yaw=74, lean=-14, hips=.60, nod=8, twist=-12, slope=-8, side=-5, held=hold(74), arms={'L': arm(40, 12, 70, 10, -30), 'R': arm(40, 12, 70, 10, -30)}, curl={'L': .7, 'R': .7}, feet={'L': (.16, -.30, .06), 'R': (-.14, .16, 0)}, toes={'L': 24, 'R': 0}, cloth=(-.09, .05), hair=(-.05, .02)), UPHAIR(F('shock'))),
    'lost': (stand(1, yaw=24, look=26, nod=0, held=hold(24), **BOARD), UPHAIR(F('shock', 'press'))),
    'lost2': (stand(1, yaw=24, look=0, nod=22, lean=6, shrug=-.015, held=hold(24), **BOARD), UPHAIR(F('sad', 'press'))),                               # reads the board
    'hear': (stand(-1, yaw=14, look=-34, nod=-2, shrug=.02, held=hold(14), **BOARD), UPHAIR(F('shock', 'press'))),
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
    'hug': (S(yaw=80, lean=18, nod=2, tilt=16, hips=.69, twist=10, arms={'L': arm(78, 14, 48, 62), 'R': arm(66, 10, 56, 58)}, curl={'L': .35, 'R': .35}, feet={'L': (.08, .06, 0), 'R': (-.06, .34, .22)}, toes={'L': -34, 'R': -60}), OFF(F('joy', 'wobble'))),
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
COP = {'drive': (drive(yaw=78, lean=2, nod=0), OFF(F('strict'))), 'yes': (drive(yaw=78, lean=4, nod=20), OFF(F('proud'))), 'f_drive': (drive(yaw=4, lean=2, nod=0), OFF(F('strict'))), 'f_bored': (drive(yaw=4, lean=4, nod=10, tilt=10, side=5), OFF(F('tired'))),
       'fly': (sit(yaw=72, lean=-12, nod=-14, shrug=.03, L=arm(128, 26, 44, -20), R=arm(116, 36, 58, -30), lc='spread', rc='spread', hair=(-.06, 0)), OFF(F('terror'))),
       **cycle('lift', 8, lambda ph: pose(folk.walk(ph, .17, 1), yaw=76, look=0, nod=-10, L=arm(164, 14, 26), R=arm(156, 16, 34), lc=.3, rc=.3), OFF(F('happy')))}

# the street
wool = lambda yaw: {'wool': ('LR', (0, -.03, -.19), -yaw, 0)}
KNIT = lambda i=0: S(L=arm(34, 8, 92 + 8 * i, 26, 20), R=arm(34, 8, 100 - 8 * i, 26, 20), lc=.8, rc=.8)
GRAN = {**cycle('go', 10, lambda ph: pose(folk.walk(ph, .11, 4), yaw=-78, look=0, nod=14, **KNIT(int(ph * 4) % 2), held=wool(-78)), OFF(F('calm'))),
        **each('thank', stand(1, yaw=-100, look=-14, twist=-10, nod=-6, tilt=8, L=arm(56, 8, 88, 24, 20), R=arm(40, 46, 96, -62), lc=.8, rc=.12, held={'wool': ('L', (-.02, -.03, -.19), 100, 0)}), OFF(F('kind'))),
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
       **{f'ride{i}': (sit(yaw=66, hips=.56, lean=16 + 3 * i, nod=-10, L=arm(70, 6, 58, 36), R=arm(66, 6, 62, 36), lc=.8, rc=.8, l=(.19, -.33, .22), r=(-.19, -.33, .22), held={'no': ('R', (.02, -.04, -.10), -66, 0)}), ON) for i in (0, 1)},
       'point': (sit(yaw=66, hips=.57, lean=22, nod=-8, twist=-12, L=arm(98, 4, 6, 0, 80), R=arm(66, 6, 62, 36), lc='point', rc=.8, l=(.19, -.33, .22), r=(-.19, -.33, .22)), ON)}
CASTING = {'you': (person('you'), YOU), 'learner': (person('learner'), DRIVER), 'examiner': (person('examiner'), EXAM), 'chief': (person('chief', lower=False), CHIEF), 'chief2': (person('chief'), CHIEF2), 'cop': (person('cop'), COP), 'cop2': (person('cop2'), COP),
           'gran': (person('gran'), GRAN), 'kid': (person('kid'), KID), 'red': (person('red'), RED), 'guard': (person('guard', **{**WHO['chief'], 'moustache': False, 'coat': pal('1c2414', '303c20', '4a5a30', '6c7e46', '9aac6a'), 'skin': 'warm', 'hair': town.BLACK_, 'seed': 18}), GUARD),
           'boss': (person('boss'), QUEUE), 'teal': (person('teal', **{k: v for k, v in CAST['teal'][1].items() if k != 'name'}), QUEUE)}
