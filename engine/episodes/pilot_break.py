"""The pilot's on his break: the plane falls, nobody flies it, and the pilot sits on the wing with a sandwich. Only you are worried."""
import copy
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np
from mathutils import Vector as V

import cutouts
import folk
import pace
import props
import town
import trees
import voice
from acting import seated, Act, alive, arm, pose, sit, stand
from pixel import Skin, pal, slab
from robbing_the_bank import Robber
from stage import N, P, SM, Actor, Bits, Stage, planks, shine, stones
from town import letters

FILM = os.path.basename(__file__)[:-3]
S, F = lambda **q: q, lambda *a: {**folk.feel(*a), 'mask': None}
WHO = town.people()
TALK = ('press', 'ah', 'ee', 'oo')
said = lambda name, rest='press': voice.mouth(FILM, LINES[NAMES[name]], 0, rest)
step = lambda t, n=12: math.floor(t * n + 1e-6) / n             # people change 12 times a second
grow = lambda t, a, b: SM((t - a) / (b - a))
NAVY = pal('0c1430', '16224a', '243668', '3a5290', '6a86c0')
WHITE = pal('b8b0a8', 'd8d2c8', 'f2ede2', 'ffffff')
TEAL = pal('0c3038', '145059', '1f7a80', '3fa8a4', '8ad8cc')


# ---------- what they carry ----------
def sandwich(bites=0):
    """Ham, cheese, a lot of salad. He is in no hurry."""
    s = Skin(24, 17, 3)
    x, y = s.x, s.y
    s.a = (abs(x - 11.5) < 11.4 - .25 * abs(y - 8)) & (y > 1) & (y < 16)
    s.tone(np.clip(.85 - y / 22, 0, 1), pal('7a4418', 'b87432', 'e4aa5c', 'f8d898'), .4)
    wave = np.sin(x * 1.3)
    for a, b, c in ((6, 8 + wave * .6, '5aa03c'), (8, 9.5, 'f2b83a'), (9.5, 11, 'e07a80'), (11, 12 + wave * .5, 'c8342c')):
        s.c[(y >= a) & (y < b)] = pal(c)[0]
    for i in range(bites):                                     # each bite is gone for good
        s.a &= np.hypot(x - 1.5 - 5 * i, y - 5) > 5.4
    return s


def paper():
    """The boss reads the news. It is about the boss."""
    s = Skin(52, 36, 3)
    x, y = s.x, s.y
    s.tone(np.clip(.9 - abs(x - 25.5) / 90 - (abs(x - 25.5) < 1.5) * .4, 0, 1), pal('8a8478', 'c2baa8', 'ece6d6', 'fbf8ee'), .25)
    ink = pal('2a2630')[0]
    s.c[letters(s, 'BANK', 13, 5, 8) | letters(s, 'ROBBED', 38, 5, 8)] = ink
    s.c[letters(s, 'AGAIN', 13, 13, 8)] = pal('b02a24')[0]
    s.c[(abs(x - 38) < 9) & (abs(y - 18) < 7)] = pal('8a8890')[0]
    s.c[np.hypot((x - 38) / .8, y - 18) < 5.4] = WHITE[3]          # the mask
    s.c[(np.hypot(abs(x - 38) - 1.8, y - 17) < 1)] = ink
    s.c[(y > 19) & (y % 3 == 0) & (x > 3) & (x < 23)] = pal('8a8478')[0]
    s.c[(y > 27) & (y % 3 == 0) & (x > 29) & (x < 48)] = pal('8a8478')[0]
    return s


def knitting():
    """A scarf. It has been getting longer since take-off."""
    s = Skin(30, 58, 3)
    x, y = s.x, s.y
    cloth = (x > 8) & (x < 23) & (y > 10)
    s.a = cloth | (abs(y - 9 - (x - 15) * .35) < 1) | (abs(y - 9 + (x - 15) * .35) < 1)
    s.c[:] = pal('c8b488')[0]
    s.tone(np.clip(.6 + .3 * np.sin(x * 2.1) * np.cos(y * 1.1), 0, 1), pal('6a1c30', 'a8384e', 'd86a76'), .3, cloth)
    s.tone(np.clip(.6 + .3 * np.sin(x * 2.1) * np.cos(y * 1.1), 0, 1), pal('8a6a1c', 'd8a83a', 'f6d878'), .3, cloth & ((y // 7) % 2 == 0))
    return s


def toy():
    """The kid has a plane too. It flies fine."""
    s = Skin(26, 14, 3)
    x, y = s.x, s.y
    s.a = (((x - 12) / 12) ** 2 + ((y - 8) / 3.4) ** 2 < 1) | (abs(x - 2.5 - y * .2) < 2) & (y < 8) | (abs(x - 12) < 3) & (abs(y - 9) < 5)
    s.tone(np.clip(.9 - y / 16, 0, 1), pal('8a1c18', 'c8342c', 'f07858'), .2)
    s.c[(abs(x - 12) < 3) & (abs(y - 9) < 5)] = pal('f2c83a')[0]
    s.c[(abs(y - 7) < 1) & (x > 15) & (x < 19)] = pal('8ad8f0')[0]
    return s


def tray():
    """Two cups and one peanut."""
    s = Skin(42, 18, 3)
    x, y = s.x, s.y
    dish = (y > 14) & (y < 17)
    cups = [(abs(x - c) < 4.2 - (y - 5) * .08) & (y > 4) & (y < 15) for c in (9, 21)]
    s.a = dish | cups[0] | cups[1] | (np.hypot((x - 33) / 1.4, y - 12.5) < 2)
    s.tone(np.clip(.9 - x / 60, 0, 1), pal('5a5e6a', '9aa0ac', 'd8dce2'), .2)
    for c, k in zip(cups, ('d84a3a', '3a7ac8')):
        s.tone(np.clip(.9 - (x % 12) / 14, 0, 1), WHITE, .2, c)
        s.c[c & (y > 8) & (y < 11)] = pal(k)[0]
    s.c[np.hypot((x - 33) / 1.4, y - 12.5) < 2] = pal('c88a3a')[0]
    return s


def score():
    """The examiner tests everybody."""
    s = Skin(22, 30, 3)
    s.tone(np.clip(.6 - s.x / 40, 0, 1), pal('4a2a14', '7a4a22', 'a8703a'), .3)
    page = (s.x > 1) & (s.x < 20) & (s.y > 4) & (s.y < 28)
    s.c[page] = pal('f4ecd8')[0]
    s.c[letters(s, 'PILOT', 11, 9, 6)] = pal('2a2630')[0]
    s.c[letters(s, 'FAILED', 11, 18, 6)] = pal('b02a24')[0]
    s.c[page & (s.y > 21) & (s.y % 3 == 0)] = pal('9a9080')[0]
    s.c[(abs(s.x - 10.5) < 4) & (s.y < 4)] = pal('b8bcc4')[0]
    return s


THINGS = {'pilot': (('bread0', lambda: sandwich(0)), ('bread1', lambda: sandwich(1)), ('bread2', lambda: sandwich(2))), 'host': (('tray', tray),), 'boss': (('paper', paper),), 'gran': (('knit', knitting),), 'kid': (('toy', toy),), 'examiner': (('score', score),)}
PEOPLE = {
    'you': S(), 'gran': WHO['gran'], 'kid': WHO['kid'], 'boss': WHO['boss'], 'learner': WHO['learner'], 'examiner': WHO['examiner'], 'chief': WHO['chief'],
    'host': S(skin='deep', top='suit', coat=TEAL, shirt=pal('b83a28', 'e0603c', 'f8a070'), hair=town.BLACK_, locks=folk.bun, skirt=.44, trousers=pal('0a2028', '123840', '1c5860', '3a8088'), shoes=pal('081014', '10242c', '1c4048', '3a6a74'), made_up=True, smart=True, seed=61, body=S(tall=1.04, wide=.90, limb=.88, chest=.6)),
    'pilot': S(skin='fair', top='suit', coat=NAVY, shirt=WHITE, trousers=pal('0a0f1e', '141c34', '20294a', '323f66'), shoes=pal('0b0b10', '1c1a22', '3a3640', '7a7480'), hair=pal('3a1c0c', '64341a', '965628', 'c8843e', 'eebc78'), locks=folk.swept, moustache=True, smart=True, hat=S(kind='peaked'), seed=63,
               body=S(tall=1.04, belly=.7, chest=.5, wide=1.06))}
BUSY = ('gran', 'kid', 'boss', 'learner', 'examiner', 'chief')


def person(k):
    def make():
        return Robber(name=k, **PEOPLE[k], far=True, things={n: slab(f'{k}_{n}', f(), (0, 0, 0), .012, pixel=.0105) for n, f in THINGS.get(k, ())})
    return cutouts.known(make, PEOPLE[k], THINGS.get(k, ()))


# ---------- how they sit, point, chew ----------
each = lambda name, p, face, much=1.: folk.talk(name, p, face, TALK, much)
cycle = lambda name, n, make, face: {f'{name}{i}': (make(i / n), face) for i in range(n)}
hold = lambda thing, yaw, side='R', at=(0, -.04, .0), tilt=0: S(held={thing: (side, at, tilt - yaw, 0)})
LAP = S(L=arm(22, 6, 58, 24, 40), R=arm(20, 6, 60, 24, 40))
SOFT, HARD = .34, .40                                          # how high the seats of the cabin are, and how far the pilot's feet hang below the wing
tall_of = lambda k: (PEOPLE[k].get('body') or {}).get('tall', 1.)


def on(k, face, twist=-26, **q):
    """On a seat of the plane, which faces the front (right). face: where the head looks, 0 is into the camera. The hips and legs belong to the seat, the chest turns a little, the head turns most."""
    return seated(top=SOFT, tall=tall_of(k), yaw=76, twist=twist, look=face - 76, **q)


def edge(face, yaw=50, twist=-20, **q):
    """On the edge of the wing. Nothing under the feet."""
    return seated(top=HARD, floor=None, tall=tall_of('pilot'), yaw=yaw, twist=twist, look=face - yaw, **q)

YOU = {
    'grip': (on('you', 24, lean=-7, nod=2, shrug=.045, L=arm(8, 14, 82, -4, 80), R=arm(6, 14, 84, -4, 80), lc='claw', rc='claw'), F('panic', 'grit')),
    'hear': (on('you', 60, lean=2, nod=-6, shrug=.03, L=arm(8, 14, 82, -4, 80), R=arm(6, 14, 84, -4, 80), lc='claw', rc='claw'), F('shock', 'press')),
    'left': (on('you', -30, twist=-38, lean=-2, shrug=.03, L=arm(8, 14, 82, -4, 80), R=arm(6, 14, 84, -4, 80), lc='claw', rc='claw'), F('scared', 'press')),
    'right': (on('you', 72, twist=-8, lean=6, shrug=.03, L=arm(8, 14, 82, -4, 80), R=arm(6, 14, 84, -4, 80), lc='claw', rc='claw'), F('scared', 'press')),
    'me': (on('you', 12, twist=-34, lean=-6, nod=6, shrug=.04, L=arm(8, 14, 82, -4, 80), R=arm(34, 16, 126, 52, 30), rc='point', lc='claw'), F('shock', 'oo')),
    **each('game', on('you', 16, twist=-34, lean=2, nod=6, tilt=9, shrug=.05, L=arm(34, 26, 100, -20, -40), R=arm(30, 24, 96, -20, -40), lc=.15, rc=.15), F('nervous', 'smile'), .75),
    'up': (S(yaw=66, lean=16, nod=-6, hips=.62, sway=(0, .02), arms={'L': arm(62, 14, 34, 6, 40), 'R': arm(-24, 24, 40, 0, 40)}, curl={'L': 'grip', 'R': 'claw'}, feet={'L': (.10, -.22, 0), 'R': (-.10, .10, 0)}, toes={'R': -16}), F('panic', 'grit')),
    **cycle('climb', 8, lambda ph: pose(folk.walk(ph, .20, 26), yaw=74, lean=17, nod=-10, L=arm(66 + 14 * math.sin(6.283 * ph), 16, 34, 6, 40), lc='grip'), F('panic', 'grit')),
    **each('glass', S(yaw=-14, lean=9, nod=-3, hips=.66, arms={'L': arm(74, 26, 62, -14, -20), 'R': arm(74, 26, 62, -14, -20)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.13, -.05, 0), 'R': (-.13, .02, 0)}), F('panic')),
    'pull': (S(yaw=72, lean=-20, nod=6, hips=.55, arms={'L': arm(72, 4, 22, 6, 0), 'R': arm(68, 4, 26, 6, 0)}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.10, -.42, .14), 'R': (-.10, -.36, .10)}, toes={'L': 34, 'R': 30}), F('effort', 'grit')),
    'cover': (on('you', 24, twist=-22, lean=16, nod=16, shrug=.05, L=arm(66, 14, 128, 26, 10), R=arm(62, 14, 132, 26, 10), lc='spread', rc='spread'), F('terror', 'press')),
    **each('beg', on('you', 36, twist=-20, lean=18, nod=-8, shrug=.03, L=arm(60, 2, 88, 40, 30), R=arm(60, 2, 88, 40, 30), lc=0., rc=0.), F('crying')),
    'gape': (on('you', 56, twist=-20, lean=-6, nod=-4, L=arm(8, 14, 82, -4, 80), R=arm(6, 14, 84, -4, 80), lc=.3, rc=.3), F('shock', 'oo')),
    'melt': (on('you', 26, twist=-28, lean=-9, nod=-10, tilt=12, slope=8, shrug=-.02, L=arm(8, 20, 40, 0, 70), R=arm(4, 24, 30, 0, 70)), F('happy', 'wobble')),
    'ear': (on('you', 40, twist=-24, lean=0, nod=-6, tilt=-5, L=arm(8, 14, 82, -4, 80), R=arm(56, 34, 136, -20, -20), rc=0.), F('confused')),
    'no': (on('you', 10, twist=-34, lean=-6, nod=12, shrug=.05, L=arm(52, 18, 104, -30, -10), R=arm(52, 18, 104, -30, -10), lc='spread', rc='spread'), F('terror', 'frown'))}

HOST = {
    **each('fly', stand(1, yaw=-24, tilt=8, nod=-2, L=arm(16, 34, 86, -20, -70), R=arm(-8, 30, 74, 44, 30), lc=.2, rc='fist', **hold('tray', -24, 'L', (0, -.07, .035))), F('happy', 'smile')),
    'wait': (stand(1, yaw=-24, tilt=4, L=arm(16, 34, 86, -20, -70), R=arm(6, 14, 30, 16), lc=.2, **hold('tray', -24, 'L', (0, -.07, .035))), F('kind')),
    'point': (stand(-1, yaw=-66, tilt=6, lean=3, R=arm(74, 6, 32, 4, 20), L=arm(16, 34, 86, -20, -70), rc='point', lc=.2, **hold('tray', -66, 'L', (0, -.07, .035))), F('happy', 'smile')),
    'clap0': (stand(1, yaw=-20, tilt=5, L=arm(44, 14, 82, 10, 0), R=arm(44, 14, 82, 10, 0), lc=0., rc=0.), F('happy', 'smile')),
    'clap1': (stand(1, yaw=-20, tilt=-3, L=arm(44, 4, 82, 40, 0), R=arm(44, 4, 82, 40, 0), lc=0., rc=0.), F('happy', 'laugh'))}

bread = lambda n, yaw, at=(0, -.05, .015): S(held={f'bread{n}': ('R', at, -yaw, 0)})
PILOT = {
    **{f'hum{i}': (edge(16, 70, lean=-2, nod=-4, tilt=5 - 10 * i, L=arm(-6, 14, 16, 0, 70), R=arm(34, 8, 92, 30, 20), lc=0., rc='pinch', **bread(0, 50)), F('happy', 'smile')) for i in (0, 1)},
    **each('break', edge(-6, 70, twist=-34, lean=0, nod=0, tilt=6, L=arm(30, 34, 80, -50, -50), R=arm(30, 8, 92, 30, 20), lc=.1, rc='pinch', **bread(0, 36)), F('kind')),
    **{f'bite{i}': (edge(14, lean=6 - 4 * i, nod=10 - 8 * i, L=arm(-6, 16, 14, 0, 70), R=arm(58 - 12 * i, 8, 124 - 14 * i, 34, 20), lc=0., rc='pinch', **bread(i + 1, 30, (0, -.04, .0))), F('happy', ('ah', 'press')[i])) for i in (0, 1)},
    **{f'chew{i}': (edge(14, lean=1, nod=2 - 6 * (i % 2), tilt=4, L=arm(-6, 16, 14, 0, 70), R=arm(30, 8, 84, 26, 20), lc=0., rc='pinch', **bread(1 + i // 2, 30)), F('happy', ('press', 'oo')[i % 2])) for i in range(4)},
    'time': (edge(24, lean=8, nod=20, L=arm(52, 12, 104, 50, 40), R=arm(18, 12, 70, 26, 20), lc='fist', rc='pinch', **bread(1, 30)), F('strict')),
    **each('four', edge(40, twist=-10, lean=3, nod=-2, tilt=-7, L=arm(54, 30, 110, -10, -20), R=arm(18, 12, 70, 26, 20), lc='spread', rc='pinch', **bread(1, 40)), F('kind')),
    'last': (edge(14, lean=5, nod=-10, L=arm(-6, 16, 14, 0, 70), R=arm(60, 8, 132, 34, 20), lc=0., rc='pinch', **bread(2, 30, (0, -.03, .0))), F('happy', 'ah')),
    'in0': (S(yaw=-84, lean=34, nod=-20, hips=.62, arms={'L': arm(50, 14, 66, 6, 40), 'R': arm(56, 14, 62, 6, 40)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.10, .20, .24), 'R': (-.10, -.34, .30)}, toes={'L': -40}), F('kind')),
    'in1': (S(yaw=-76, lean=12, nod=-4, hips=.64, arms={'L': arm(18, 18, 40, 6, 40), 'R': arm(22, 14, 44, 6, 40)}, curl={'L': 'rest', 'R': 'grip'}, feet={'L': (.10, -.18, .0), 'R': (-.10, .24, .16)}, toes={'R': -36}), F('kind')),
    **{f'dust{i}': (stand(1, yaw=-24, nod=7, lean=4, L=arm(24 + 8 * i, 8, 96 - 10 * i, 48, 20), R=arm(30 - 8 * i, 8, 86 + 10 * i, 48, 20), lc=0., rc=0.), F('calm')) for i in (0, 1)},
    **each('hello', on('pilot', -30, twist=-40, lean=0, nod=-4, tilt=7, L=arm(16, 8, 60, 20, 50), R=arm(62, 40, 86, -30, -30), rc='spread'), F('happy', 'smile')),
    'tick0': (on('pilot', 58, twist=-6, lean=16, nod=2, L=arm(20, 8, 50, 14, 40), R=arm(106, 6, 86, 6, 10), rc='pinch'), F('kind')),
    'tick1': (on('pilot', 58, twist=-6, lean=26, nod=2, L=arm(20, 8, 50, 14, 40), R=arm(138, 6, 34, 6, 10), rc='pinch'), F('happy', 'smile')),
    'fly': (on('pilot', 52, twist=-14, lean=-3, nod=-2, tilt=4, L=arm(62, 4, 18, 10, 40), R=arm(62, 4, 16, 10, 40), lc='grip', rc='grip'), F('happy', 'smile'))}


def rider(k, busy, face, **own):
    """Somebody on seat such-and-such. Falling out of the sky is no reason to stop what you do."""
    return {
        **{f'busy{i}': (on(k, **{'face': 40, 'tilt': 2 - 4 * i, **q}), face) for i, q in enumerate(busy)},
        'look': (on(k, 44, lean=2, nod=-10, **LAP), F('calm')),
        'ahead': (on(k, 34, twist=-14, lean=9, nod=-2, tilt=4, R=arm(82, 6, 10, 4, 20), L=arm(16, 8, 60, 16, 40), rc='point'), F('happy', 'smile')),                # you, there in front
        'back': (on(k, -34, twist=-40, lean=-2, nod=2, tilt=-4, R=arm(60, 62, 30, 0, 10), L=arm(16, 8, 60, 16, 40), rc='point'), F('happy', 'smile')),               # you, there behind
        'clap0': (on(k, 24, lean=4, nod=-4, tilt=4, L=arm(44, 14, 82, 10, 0), R=arm(44, 14, 82, 10, 0), lc=0., rc=0.), F('happy', 'smile')),
        'clap1': (on(k, 24, lean=4, nod=-2, tilt=-2, L=arm(44, 4, 82, 40, 0), R=arm(44, 4, 82, 40, 0), lc=0., rc=0.), F('happy', 'laugh')), **own}


both = lambda thing, at, a=0: S(held={thing: ('LR', at, -46, 0)})
CASTING = {
    'you': (person('you'), YOU), 'host': (person('host'), HOST), 'pilot': (person('pilot'), PILOT),
    'gran': (person('gran'), rider('gran', [S(lean=8, nod=16, L=arm(36, 8, 82, 34 - 8 * i, 0), R=arm(36, 8, 78, 26 + 8 * i, 0), lc='pinch', rc='pinch', **both('knit', (0, -.05, -.22))) for i in (0, 1)], F('calm'))),
    'kid': (person('kid'), rider('kid', [S(lean=4, nod=-10, L=arm(20, 8, 50, 14, 40), R=arm(96 + 10 * i, 12, 22, 0, 20), rc='pinch', **hold('toy', 40, 'R', (.02, -.02, .05), tilt=0)) for i in (0, 1)], F('happy', 'laugh'))),
    'boss': (person('boss'), rider('boss', [S(lean=0, nod=8 + 4 * i, L=arm(44, 12, 80, 20, 0), R=arm(44, 12, 80, 20, 0), lc='pinch', rc='pinch', **both('paper', (0, -.10, -.05))) for i in (0, 1)], F('calm'))),
    'learner': (person('learner'), rider('learner', [S(face=34, lean=-7 + i, nod=-6 + 3 * i, tilt=17, **LAP) for i in (0, 1)], {**F('calm', 'ah'), 'eye': 'shut'})),
    'examiner': (person('examiner'), rider('examiner', [S(lean=5, nod=14, L=arm(34, 8, 88, 28, -40), R=arm(40 + 5 * i, 8, 92 - 6 * i, 40, 20), lc=.4, rc='pinch', **hold('score', 40, 'L', (0, -.05, .06), tilt=-14)) for i in (0, 1)], F('strict'))),
    'chief': (person('chief'), rider('chief', [S(lean=0, nod=-2, face=46 - 12 * i, L=arm(20, 10, 60, 40, 30), R=arm(20, 10, 64, 40, 30), lc=.5, rc=.5) for i in (0, 1)], F('calm')))}
_ride = [(SOFT, 0., 76, ('busy', 'look', 'ahead', 'back', 'clap'))]
SEATED = {**{k: _ride for k in ('gran', 'boss', 'learner', 'examiner', 'chief')}, 'kid': _ride, 'you': [(SOFT, 0., 76, ('grip', 'hear', 'left', 'right', 'me', 'game', 'cover', 'beg', 'gape', 'melt', 'ear', 'no'))],
          'pilot': [(HARD, None, 70, ('hum', 'break')), (HARD, None, 50, ('bite', 'chew', 'time', 'four', 'last')), (SOFT, 0., 76, ('hello', 'tick', 'fly'))]}
for _, _poses in CASTING.values():
    alive(_poses, *[k for k in _poses if '@' not in k and '_' not in k and not k[-1].isdigit()])
    _all = sorted(_poses.items(), key=lambda q: abs(q[1][0].get('yaw', 0)))
    _poses.clear(), _poses.update(_all)


# ---------- the plane ----------
A = lambda *q: np.array(q[0] if len(q) == 1 and np.ndim(q[0]) else q, float)
CREAM = pal('5c4a3e', '8a735c', 'b69c7a', 'd8c098', 'efdeba')
SEAT = pal('0e2c34', '164450', '226470', '3c8c92', '70b8b0')
RUST_ = pal('4a1c10', '7c3218', 'b45426', 'dc8440', 'f4b878')
METAL = pal('343c4c', '566072', '828c9c', 'b2bac4', 'e0e4e6')
PAINT = pal('8a8c94', 'b6b8ba', 'dcdad2', 'f8f2e2')
SKY_ = ('4a6a8a', '6a8c9e', '94aeae', 'c4c8ac', 'eed8a4', 'ffe6b4')
body_ = lambda x, z: (z < 2.42 - .42 * np.clip(x - 3.0, 0, 9) ** 2) & (z > -1.30 + .20 * np.clip(x - 2.2, 0, 9) ** 2) & (x < 4.95)
X0, Z0, WL, HL = -5.6, -1.50, N(10.7), N(4.1)                  # the corner of everything that is cut out of the body


def sheet_():
    s = Skin(WL, HL, 3)
    return s, X0 + s.x * P, Z0 + (HL - 1 - s.y) * P


@town.kept
def ring():
    """The cut edge of the plane: metal outside, orange wool inside, and the floor."""
    s, x, z = sheet_()
    import cv2
    whole = body_(x, z)
    inner = cv2.erode(whole.astype(np.uint8), np.ones((23, 23), np.uint8)) > 0
    inner |= x < X0 + .2
    inner &= whole
    skin_ = cv2.erode(whole.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    beam = inner & (z < 0) & (z > -.17)
    s.a = whole & ~inner | beam
    s.tone(np.clip(.62 + (s.blotch(8, 3) - .5) * .5, 0, 1), METAL, .3)
    wool = s.a & skin_ & ~beam
    s.tone(np.clip(.55 + .25 * np.sin(s.x * .5) * np.sin(s.y * .5) + (s.blotch(3, 4) - .5) * .5, 0, 1), RUST_, .4, wool)
    s.c[whole & ~skin_ & (s.x % 14 == 0) & (s.y % 3 == 0)] = METAL[4]
    s.tone(np.clip(.7 - (-z / .17) * .5, 0, 1), METAL, .2, beam)
    hole = beam & (np.hypot((s.x % 34) - 17, (z + .085) / P) < 4.4)
    s.a &= ~hole
    s.tone(np.clip(.8 + (s.blotch(3, 7) - .5) * .4, 0, 1), RUST_, .5, beam & (z > -.03))        # the carpet
    return s


@town.kept
def far_wall():
    """Panels, round windows, a stripe. In front the pilot's window, and it is open."""
    s, x, z = sheet_()
    s.a = body_(x, z) & (z > 0) | body_(x, z) & (z < -.17)
    up = z > 0
    seam = (s.x % N(.96) < 1.2)
    s.tone(np.clip(.60 + .10 * z + (s.blotch(18, 5) - .5) * .22 - .3 * seam, 0, 1), CREAM, .35, up)
    s.tone(np.clip(.50 + .3 * (s.x % 9 < 2) + (s.blotch(9, 6) - .5) * .3, 0, 1), SEAT, .35, up & (z < .62))
    s.c[up & (abs(z - .64) < .02)] = RUST_[3]
    s.c[up & (abs(z - .70) < .008)] = RUST_[2]
    s.tone(np.clip(.34 + .22 * ((s.x // 26 + s.y // 18) % 2) + (s.blotch(9, 8) - .5) * .4, 0, 1), METAL, .4, ~up)       # the hold
    s.c[~up & ((s.x % 26 == 4) | (s.x % 26 == 22)) & (s.y % 18 == 4)] = METAL[4]
    for i in range(7):                                         # the windows
        X = -4.72 + .96 * i
        R = np.maximum(abs(x - X) / .17, abs(z - 1.20) / .23) ** 1 * .5 + .5 * np.hypot((x - X) / .17, (z - 1.20) / .23)
        rim = (R < 1.42) & up
        s.tone(np.clip(.95 - .5 * (R - 1) - .2 * (z < 1.2), 0, 1), PAINT, .2, rim)
        s.a &= ~(R < 1.0)
        shade = rim & (R < 1.0) & (z > 1.30 - .08 * (i % 3))
        s.a |= shade
        s.c[shade] = CREAM[4]
        s.c[shade & (s.y % 3 == 0)] = CREAM[2]
    for a, b, c, d in ((2.60, 3.52, 1.02, 1.80), (3.72, 4.62, 1.02, 1.72)):       # the pilots have big ones
        slope = (z - c) * .55 * (a > 3.6)
        q = (x > a - .06) & (x < b + .06 - slope) & (z > c - .06) & (z < d + .06) & up
        s.tone(np.clip(.8 - (z - c) * .3, 0, 1), METAL, .2, q & s.a)
        s.a &= ~((x > a) & (x < b - slope) & (z > c) & (z < d) & body_(x + .12, z + .08))
    return s


def seat_side(n, cloth=SEAT):
    """An aeroplane seat from the side, with its number."""
    s = Skin(50, 87, 3)                                        # short legs: whoever sits here has the feet on the floor
    x, y = s.x, s.y
    back = (x > 1 + (99 - y) * .0) & (x < 15 + (y - 10) * .05) & (y > 2) & (y < 64) & ~((y < 5) & (abs(x - 8) > 5))
    cushion = (x > 6) & (x < 46) & (y > 58) & (y < 72) & ~((x > 43) & ((y < 60) | (y > 70)))
    leg = ((abs(x - 14 - (y - 72) * .1) < 2) | (abs(x - 38 + (y - 72) * .1) < 2) | (y > 83) & (x > 8) & (x < 44)) & (y > 70)
    s.a = back | cushion | leg
    s.tone(np.clip(.6 + .3 * ((x + y * 2) % 8 < 2) - .3 * (y > 66) + (s.blotch(6, 3) - .5) * .3, 0, 1), cloth, .3, back | cushion)
    s.tone(np.clip(.8 - (y - 70) / 60, 0, 1), METAL, .2, leg)
    cap = back & (y < 20)
    s.tone(np.clip(.9 - x / 40, 0, 1), RUST_, .2, cap)
    s.c[letters(s, str(n), 8, 12, 7)] = PAINT[3]
    pocket = back & (x < 6) & (y > 34) & (y < 54)
    s.c[pocket & (y > 36)] = RUST_[1]
    return s


def armrest():
    """In front of the hips: that is what makes somebody sit IN a seat."""
    s = Skin(26, 19, 2)
    s.a = (s.y < 5) & ~((s.x > 23) & (s.y < 1)) | (s.x < 19) & (s.y > 4)
    s.tone(np.clip(.52 - s.y / 60 + (s.blotch(5, 3) - .5) * .3, 0, 1), METAL, .25)
    s.tone(np.clip(.9 - s.y / 8, 0, 1), pal('241c20', '43363a', '6a565a', '94807e'), .2, s.y < 5)
    s.c[(np.hypot(s.x - 14, s.y - 11) < 1.6)] = pal('ffd060')[0]
    return s


def lockers(w=N(6.9)):
    """Over the heads. One of them never closes."""
    s = Skin(w, 40, 4)
    x, y = s.x, s.y
    k = x % N(1.15)
    s.tone(np.clip(.95 - y / 60 - .4 * (k < 2) + (s.blotch(9, 3) - .5) * .12, 0, 1), CREAM, .25)
    s.c[(abs(y - 30) < 2) & (abs(k - N(.575)) < 8)] = METAL[1]
    s.c[(abs(y - 29) < 1) & (abs(k - N(.575)) < 8)] = METAL[4]
    s.c[(y > 37)] = RUST_[2]
    for i, word in enumerate(('NOT YOURS', 'FULL', 'ALSO FULL', '94', 'EMPTY', 'SHOES')):
        s.c[letters(s, word, N(1.15) * i + N(.575), 13, 9)] = SEAT[1]
    return s


def lit_sign(rows, ink='ffd27a', ground='1a2026', w=None, size=9):
    rows = [q.replace(' ', '  ') for q in rows]                 # the small letters need a wide gap between two words
    s = Skin(w or 14 + 7 * max(map(len, rows)), 10 + 12 * len(rows), 2)
    s.tone(np.clip(.7 - s.y / s.h * .5, 0, 1), pal(ground), .2)
    s.c[(np.minimum(s.x, s.w - 1 - s.x) < 1) | (np.minimum(s.y, s.h - 1 - s.y) < 1)] = METAL[3]
    for i, r in enumerate(rows):
        q = letters(s, r, s.w / 2, 10 + 12 * i, size)
        s.c[q], s.glow[q] = pal(ink)[0], 1.5
    return s


def air_mask(long=44):
    """They always fall out when it is not a drill."""
    s = Skin(18, long + 20, 3)
    x, y = s.x, s.y
    cup = (y > long) & (abs(x - 8.5) < 7.5 - (y - long) * .12)
    s.a = (abs(x - 8.5 - 1.2 * np.sin(y * .5)) < .9) & (y <= long) | cup | (np.hypot(x - 8.5, y - long - 14) < 5)
    s.c[:] = pal('e8e2d2')[0]
    s.tone(np.clip(.95 - x / 24, 0, 1), pal('a86a10', 'e0a01c', 'ffd040', 'fff0a0'), .2, cup)
    s.c[cup & (abs(y - long - 3) < 1)] = pal('a86a10')[0]
    return s


def crate_(rows, w=70, h=56, seed=3):
    s = planks(w, h, trees_wood, 11, seed, along=True)
    s.c[(np.minimum(s.x, w - 1 - s.x) < 4) | (np.minimum(s.y, h - 1 - s.y) < 4)] *= .72
    for i, r in enumerate(rows):
        s.c[letters(s, r, w / 2, h / 2 - 6 * (len(rows) - 1) + 12 * i, 10)] = pal('2a140c')[0]
    return s


trees_wood = pal('3a2010', '5e3818', '8a5a2a', 'b8823e', 'dcb068')


def dials(w=N(.62), h=N(.62), seed=4):
    """The cockpit from the side: a tall desk full of lights. Nobody knows what half of them do."""
    s = Skin(w, h, seed)
    s.tone(np.clip(.42 - s.y / h * .2 + (s.blotch(7, 3) - .5) * .2, 0, 1), METAL, .3)
    r = np.random.default_rng(seed)
    for j in range(6):
        for i in range(6):
            X, Y = 5 + i * (w - 9) / 5, 5 + j * 8
            c = pal('ff5a3c', 'ffb040', '7ae08a', '6ac8f0', 'f0e8d0')[r.integers(5)]
            q = np.hypot(s.x - X, s.y - Y) < (2.6 if (i + j) % 3 == 0 else 1.5)
            s.c[q], s.glow[q] = c, 1.1 * (r.random() < .7)
    return s


@town.kept
def puff(seed, w=260, h=120, colors=('7a8ca6', 'a8aeb4', 'd8ccb4', 'f8e2b8', 'fff4d8')):
    """A cloud with a flat bottom and a warm side."""
    s = Skin(w, h, seed)
    r = np.random.default_rng(seed)
    f = np.full(s.x.shape, 9.)
    for i in range(16):
        u = i / 15
        R = (.16 + .30 * math.sin(math.pi * u) * (.6 + .5 * r.random())) * h * 1.02
        X, Y = 26 + u * (w - 52), h * .74 - R * .55 * r.random()
        f = np.minimum(f, np.hypot((s.x - X) / R, (s.y - Y) / R))
    s.a = (f < 1) & (s.y < h * .86 + 3 * np.sin(s.x * .08))
    s.tone(np.clip(1.05 - s.y / h * .75 + (.25 - f * .3) + (s.blotch(8, seed) - .5) * .25, 0, 1), pal(*colors), .6)
    s.glow[:] = .30
    return s


@town.kept
def fields(seed=3):
    """The country from far above: fields, a river, one road, a few roofs."""
    s = Skin(620, 300, seed)
    x, y = s.x + 24 * np.sin(s.y * .021), s.y + 14 * np.sin(s.x * .017)
    k = ((x // 58).astype(int) * 7 + (y // 34).astype(int) * 13) % 6
    P_ = pal('6a7a3a', '8a8c42', 'b09a4a', '7a6a3a', '5a7a4a', 'c4ac5c')
    s.c[:] = P_[k]
    s.c[(x % 58 < 2) | (y % 34 < 2)] = pal('3a4a2a')[0]
    s.c *= (1 + ((x + y) % 5 < 1) * .10)[..., None]
    river = abs(s.y - 150 - 46 * np.sin(s.x * .012 + 1)) < 9
    s.c[river] = pal('8ac0c8')[0]
    s.c[abs(s.x - 330 - 40 * np.sin(s.y * .02)) < 3] = pal('d8c8a0')[0]
    r = np.random.default_rng(seed)
    for _ in range(90):
        X, Y = r.normal(350, 60), r.normal(120, 34)
        q = (abs(s.x - X) < 4) & (abs(s.y - Y) < 3)
        s.c[q] = pal('a8523a', 'c87a4a', 'e8d8b0')[r.integers(3)]
    for _ in range(130):
        X, Y = r.random(2) * (620, 300)
        s.c[np.hypot(s.x - X, s.y - Y) < 3 + 2 * r.random()] = pal('2e4a2a', '46602e')[r.integers(2)]
    s.glow[:] = .34
    return s


def heaven(h=760):
    s = Skin(760, h, 3)
    s.tone(np.clip(s.y / h * 1.05 + (s.blotch(70, 4) - .5) * .08, 0, 1), pal(*SKY_), .8)
    s.glow[:] = .78
    return s


class Air(Stage):
    """Outside is always the same: clouds, wind, and the ground, which comes closer."""
    air, mood, colors = (.13, .115, .10), (1.35, 1.2, .64), ('16283a', '8a6a52', 'ffe0a6', .15)

    def pull(self):
        super().more()
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', make, poses, P) for k, (make, poses) in CASTING.items()}

    def more(self):
        self.pull()

    def outside(self, near=2.6, front=True):
        slab('sky', heaven(), (0, 60, -34), .01, pixel=.115)
        self.land = slab('land', fields(), (0, 40, -30), .01, pixel=.075)
        self.puffs = [(slab('puff', puff(3 + i % 5), (0, 0, 0), .20, pixel=P * k), y, sx, sz) for i, (y, k, sx, sz) in enumerate(((near, 1.0, .1, .2), (near + 2, 1.5, .55, .7), (near + 3.5, 1.9, .8, .1), (near + 6, 2.6, .3, .45), (near + 8, 3.2, .7, .9), (near + 11, 4.2, .05, .75), (near + 14, 5.2, .5, .3), (-3.4, .9, .35, .55)))]
        self.wind_ = []
        for i in range(16):
            q = Skin(60 + 14 * (i % 4), 1, 2)
            q.c[:], q.glow[:] = pal('fff6e0')[0], .8
            self.wind_.append((slab('gust', q, (0, 0, 0), .004, pixel=P), (near - .4) if i % 3 or not front else -1.6, (i * .618) % 1, (i * .382) % 1))

    def drop(self, t, T, x=0., z=0., fall=1., low=0., gusts=True):
        """T: how long this has been going on. fall: 1 straight down, 0 all is well. low: how near the ground is, 0 to 1."""
        T_ = pace.now(T)
        vx, vz = 1.4 + 4.2 * fall, 7.6 * fall
        for o, y, sx, sz in self.puffs:
            far = 1 + max(y, 0) * .24
            W, H = 5.5 + 1.05 * max(y, 0), 6.5 + 1.15 * max(y, 0)
            u, v = ((sx * 2 * W - vx * T_ / far ** .5) % (2 * W)) - W, ((sz * 2 * H + vz * T_ / far ** .5) % (2 * H)) - H
            o.location = (x + u, y, z + v - .6)
        a = math.atan2(vz, vx)
        for o, y, sx, sz in self.wind_:
            o.hide_render = not gusts or fall < .3
            u, v = ((sx * 9 - vx * 2.6 * T_) % 9) - 4.5, ((sz * 9 + vz * 2.2 * T_) % 9) - 4.5
            o.location, o.rotation_euler = (x + u, y, z + v), (0, a, 0)
        k = 1 + 2.4 * low
        self.land.scale = (k, 1, k)
        self.land.location = (x * .9 - 5 * math.sin(T_ * .09), 40, z - 30 - 8 * low)

    def halo(self, x, y, z, big, k=.5, rgb=(1, .72, .38)):
        v, u = np.mgrid[0:100, 0:100] / 100.
        g = np.clip(1 - np.hypot(u - .5, v - .5) * 2, 0, 1) ** 2.2
        shine('halo', g[..., None] * np.array(rgb), (x, y - .04, z), (big, big), k, steps=0)


NEAR = {'kid': (-1.36, 71), 'you': (-.24, 94), 'gran': (.88, 12)}
FAR = {'chief': (-2.78, 1), 'examiner': (-1.86, 100), 'boss': (-.82, 7), 'learner': (.30, 13)}


class Plane(Air):
    """The whole plane, open on one side like a doll's house: people above, suitcases below, the pilots in front."""

    def build(self):
        self.outside(1.9, False)
        self.puffs.pop()[0].hide_render = True                     # the one in front would fly through the cabin
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., pixel=P: slab(n, s, (x, y, z), thick, turn, pixel=pixel)
        mid = X0 + WL * P / 2
        put('ring', ring(), mid, -1.02, Z0, .12)
        put('wall', far_wall(), mid, 1.12, Z0, .10)
        deck = Skin(N(9.3), N(.06), 3)
        deck.tone(np.clip(.7 + (deck.blotch(3, 3) - .5) * .5, 0, 1), RUST_, .5)
        put('deck', deck, X0 + 4.65, -.90, -.06, 2.02)
        rug = Skin(N(9.3), N(2.02), 5)
        X, Y = rug.x, rug.y                                        # Y: 0 at the wall, down towards us
        rug.tone(np.clip(.48 + (rug.blotch(7, 4) - .5) * .5 - .22 * (Y % 28 < 1), 0, 1), METAL, .4)
        run = abs(Y - rug.h * .52) < 34                            # the way between the seats
        rug.tone(np.clip(.50 + .30 * (((X // 7) + (Y // 7)) % 2) * (abs(Y - rug.h * .52) < 27) + (rug.blotch(6, 5) - .5) * .4, 0, 1), pal('3a1614', '62241c', '8c3a26', 'b45c38'), .4, run)
        rug.c[run & (abs(abs(Y - rug.h * .52) - 30) < 1.2)] = RUST_[3]
        for q in np.random.default_rng(6).uniform(0, 1, (26, 3)):  # somebody walked here with their coffee
            k = np.hypot((X - q[0] * rug.w) / 1.6, Y - q[1] * rug.h) < 2 + 5 * q[2]
            rug.c[k] *= .84
        for i in range(60):                                        # small lamps along the carpet
            k = (abs(X - 6 - i * 13) < 1.2) & (abs(Y - rug.h * .52 - 36) < 1.2)
            rug.c[k], rug.glow[k] = pal('ffe2a0')[0], .9
        o = put('rug', rug, X0 + 4.65, -.90, .004, .006)
        o.rotation_euler = (math.radians(-90), 0, 0)
        keel = Skin(N(8.6), 8, 3)
        keel.tone(np.clip(.4 + (keel.blotch(5, 3) - .5) * .5, 0, 1), METAL, .3)
        put('keel', keel, X0 + 4.3, -.90, -1.20, 2.02)
        top = Skin(N(8.6), 9, 4)
        top.tone(np.clip(.8 - top.y / 20, 0, 1), CREAM, .2)
        put('ceiling', top, X0 + 4.3, -.90, 2.20, 2.02)
        # --- light panels in the ceiling
        for x in (-2.6, -.7, 1.2):
            q = Skin(N(.95), 4, 2)
            q.c[:], q.glow[:] = pal('ffe6b0')[0], 1.3
            put('tube', q, x, -.2, 2.17, .5)
            self.halo(x, 1.02, 2.08, 1.3, .16)
        self.lamp('cab', (-.7, .1, 2.12), (-.7, .1, 0), 2.6, 40, (1, .80, .54))
        # --- lockers, signs, masks
        put('lockers', lockers(), -1.46, .70, 1.74, .42)
        door = Skin(N(1.1), 38, 5)
        door.tone(np.clip(.95 - door.y / 60, 0, 1), CREAM, .25)
        o = put('lid', door, .60, .68, 1.80, .03)
        o.rotation_euler.x = math.radians(-62)
        put('sleeve', props.shoe(), .42, .62, 1.80, .06, pixel=P)
        for x, rows in ((-1.90, ['PLEASE', 'STAY CALM']), (.02, ['THIS IS', 'NORMAL']), (1.72, ['PILOT'])):
            q = lit_sign(rows)
            put('sign', q, x, .66, 1.78 - q.h * P * .0, .03)
        self.masks = []
        for i, (x, y) in enumerate(((-2.46, .52), (-1.52, .50), (-1.02, -.56), (-.52, .50), (.10, -.58), (.80, .52), (1.20, -.56), (1.74, .48))):
            q = air_mask(22 + 5 * (i % 4))                     # they end above the heads: no cup in front of a face
            o = slab('mask', q, (0, 0, -q.h * P), .05, pixel=P)
            pin = bpy.data.objects.new('pin', None)
            bpy.context.scene.collection.objects.link(pin)
            o.parent = pin
            self.masks.append((o, pin, x, y, i))
        # --- seats
        for who, y, rows in (('near', -.50, NEAR), ('far', .62, FAR)):
            for i, (k, (x, n)) in enumerate(rows.items()):
                put('seat', seat_side(n, SEAT if (i + (y > 0)) % 2 else pal('2a1a3a', '44305a', '644a7c', '8a6ca0', 'b698c4')), x - .01, y, 0, .40)
                put('rest', armrest(), x + .02, y - .10, .335, .05)
        # --- the front: a wall with a door, two seats, the desk, the stick
        q = Skin(10, N(2.2), 3)
        q.tone(np.clip(.7 - q.x / 14, 0, 1), CREAM, .2)
        put('bulk', q, 2.06, .62, 0, .5)
        put('bulk', q, 2.06, -.95, 1.86, 1.6)
        for x, y in ((3.12, -.52), (2.50, .48)):
            put('rest', armrest(), x + .02, y - .10, .335, .05)
            put('pilotseat', seat_side('P', pal('3a1810', '642a18', '944426', 'c06a3c', 'e4a070')), x - .01, y, 0, .40)
        put('desk', dials(), 4.02, -.60, .44, 1.5)
        foot = Skin(N(.56), N(.46), 3)
        foot.tone(np.clip(.4 + (foot.blotch(7, 3) - .5) * .4, 0, 1), METAL, .3)
        put('foot', foot, 4.04, -.60, 0, 1.5)
        for y in (-.66, .34):
            q = Skin(20, 58, 2)
            q.a = (abs(q.x - 9 - (q.y - 20) * .10) < 2) & (q.y > 6) | (np.hypot((q.x - 8) / 1.0, (q.y - 8) / 1.2) < 7) & (np.hypot((q.x - 8) / 1.0, (q.y - 8) / 1.2) > 4)
            q.tone(np.clip(.6 - q.x / 30, 0, 1), pal('14161c', '2a2e38', '4a5060', '8a92a0'), .2)
            put('stick', q, 3.62 if y < 0 else 3.06, y, 0, .04, pixel=P)
        self.lever = put('lever', self.knob(), 3.66, -.72, .88, .05)
        for i, (x, w) in enumerate(((2.30, 'HATS'), )):
            put('hook', lit_sign([w], 'f0e2c4', '3a2a1e'), x, 1.06, 1.60, .03)
        self.alarm = put('alarm', lit_sign(['UP. PLEASE.'], 'ff5a3c', '2a0c0a'), 3.10, 1.02, 1.90, .03)
        self.lamp('red', (3.3, .4, 1.95), None, .06, 0, (1, .16, .08))
        self.halo(4.0, -.62, 1.1, 1.1, .34, (.5, .9, .7))
        self.lamp('desk', (3.7, -.5, 1.0), None, .08, 3.0, (.70, 1, .80))
        self.lamp('nose', (4.4, .2, 1.9), (2.8, .1, .9), .5, 34, (1, .84, .60))
        # --- the hold: everybody's suitcases, and one that looks back
        import wrong_suitcase
        for i, (x, y) in enumerate(((-3.3, .10), (-1.95, .25), (-.10, .35), (1.55, .20))):
            put('cases', town.cases(3 + i), x, y, -1.10, .34, pixel=P * .86)
        put('crate', crate_(['MIND THE', 'FLOWERS']), -2.6, -.35, -1.10, .5)
        put('crate', crate_(['LEFT', 'SHOES'], 54, 44, 5), 1.05, -.42, -1.10, .42)
        put('crate', crate_(['HAM'], 40, 34, 6), 2.55, -.30, -1.10, .36)
        from street import flowers
        put('bloom', flowers(62, 22, 8), -2.6, -.30, -1.10 + 56 * P, .05)
        self.red = [put('red', wrong_suitcase.case(mouth=1, eye=e), -.42, -.45, -1.10, .22, pixel=P * .72) for e in ((1, 1), (1, -1), (0, 0))]
        self.bulb = put('bulb', self.pear(), .40, .30, -.42, .06)
        self.halo(.40, .24, -.36, 1.5, .40)
        self.lamp('hold', (.40, .0, -.38), None, .08, 12, (1, .66, .34))
        # --- loose things
        self.cup = [put('cup', self.beaker(c), 0, 0, 0, .05) for c in ('d84a3a', '3a7ac8', 'e0a83a')]
        self.nuts = Bits('nuts', 46, (.82, .52, .20), .05, .7)
        self.mags = [put('mag', self.magazine(i), 0, 0, 0, .01) for i in range(3)]
        # --- people
        self.who = {k: Actor(self, k, q, pixel=P) for k, q in self.cast.items()}
        self.rims(warm=(1, .80, .50), cold=(.60, .76, 1), face=30)
        self.lamp('room', (-.6, -5.4, 2.6), (0, .2, .6), 2.6, 175, (1, .86, .70))
        self.lamp('sun', (7, 9, 7), (0, 0, .6), .8, 900, (1, .82, .52))
        for i in range(5):                                         # the evening through the windows
            self.lamp(f'pane{i}', (-3.76 + .96 * i, 1.05, 1.22), (-3.5 + .96 * i, -.6, .2), .30, 4, (1, .84, .58))

    @staticmethod
    def knob():
        s = Skin(9, 26, 2)
        s.a = (abs(s.x - 4) < 1.4) & (s.y > 6) | (np.hypot(s.x - 4, s.y - 4) < 4.2)
        s.tone(np.clip(.8 - s.y / 40, 0, 1), METAL, .2)
        s.c[np.hypot(s.x - 4, s.y - 4) < 4.2] = pal('e03a26')[0]
        s.c[np.hypot(s.x - 3, s.y - 3) < 1.4] = pal('ffb090')[0]
        return s

    @staticmethod
    def pear():
        s = Skin(12, 20, 2)
        s.a = (np.hypot(s.x - 5.5, s.y - 13) < 5.4) | (abs(s.x - 5.5) < 1) & (s.y < 6) | (abs(s.x - 5.5) < 2.6) & (s.y > 4) & (s.y < 9)
        s.c[:], s.glow[s.y > 8] = pal('4a4038')[0], 2.4
        s.c[s.y > 8] = pal('ffe2a0')[0]
        return s

    @staticmethod
    def beaker(c):
        s = Skin(11, 14, 2)
        s.a = abs(s.x - 5) < 5.2 - (s.y * .12)
        s.tone(np.clip(.95 - s.x / 16, 0, 1), WHITE, .2)
        s.c[(s.y > 4) & (s.y < 8)] = pal(c)[0]
        return s

    @staticmethod
    def magazine(i):
        s = Skin(26, 34, 3)
        s.tone(np.clip(.8 - s.y / 60, 0, 1), pal(('8a2a1c', '1c5a6a', '8a6a1c')[i], ('d85a3a', '3a9aa8', 'e0b03a')[i], ('f8a880', '9adce0', 'fbe49a')[i]), .3)
        s.c[letters(s, ('FLY!', 'HOW TO', 'WINGS')[i], 13, 7, 8)] = pal('fff6e4')[0]
        s.c[np.hypot(s.x - 13, s.y - 21) < 7] = pal('fff6e4')[0]
        s.c[(abs(s.y - 21) < 1.6) & (abs(s.x - 13) < 6) | (abs(s.x - 13) < 1.4) & (abs(s.y - 21) < 5)] = pal('2a2630')[0]
        return s

    def ride(self, t, T, tip=0., fall=1., low=0., cups=None, masks=1., gone=()):
        """What the plane does with everything that is not tied down. tip: how far the nose is down."""
        h = step(t)
        for a in self.who.values():
            a.hide()
        self.drop(t, T, .3, .4, fall, low)
        T_ = pace.now(T)
        for o, pin, x, y, i in self.masks:
            k = min(1, max(0, masks * 1.5 - .06 * i))
            o.hide_render = k <= 0
            pin.location = (x, y, 1.76 + .50 * (1 - k))
            pin.rotation_euler = (0, math.radians(-tip - 9 * fall * math.sin(T_ * 4.2 + i * 1.7) - 2 * math.sin(T_ * 1.4 + i)), 0)
        for i, o in enumerate(self.cup):
            u = (T_ * (.10 + 1.1 * fall) + .37 * i) % 1.6
            o.hide_render = cups is None or i >= cups
            o.location = (-2.6 + 3.4 * u, (-.86, .28, -.80)[i], .01 + .06 * abs(math.sin(u * 14)) * fall)
            o.rotation_euler = (0, u * 21 if fall > .2 else 1.57, 0)
        r = np.random.default_rng(4)
        n = 46
        p = np.stack([r.uniform(-3.2, 2.0, n), r.uniform(-.8, .5, n), r.uniform(.25, 1.7, n)], 1)
        w = r.uniform(0, 6.28, n)
        drift = np.stack([.10 * np.sin(T_ * 1.3 + w) + .16 * T_ * fall, .05 * np.cos(T_ + w), .10 * np.sin(T_ * 1.9 + w * 2)], 1)
        q = p + drift
        q[:, 0] = (q[:, 0] + 3.2) % 5.2 - 3.2
        if fall < .3:
            q[:, 2] = .015
        s = .013
        c_, s_ = np.cos(w + T_ * 3 * fall) * s, np.sin(w + T_ * 3 * fall) * s
        self.nuts.set(q, np.stack([c_ * 1.5, 0 * c_, s_ * 1.5], 1), np.stack([-s_, 0 * c_, c_], 1))
        for i, o in enumerate(self.mags):
            o.location = ((-2.34, -.92, .70)[i] + (.20, .10, .06)[i] * math.sin(T_ * .9 + i), (.30, -.84, .30)[i], (1.05, .26, 1.58)[i] + (.26, .10, .07)[i] * math.sin(T_ * 1.1 + i * 2) if fall > .3 else .02)
            o.rotation_euler = (0, T_ * .9 + i * 2 if fall > .3 else 1.5, 0)
        look = 0 if (T_ % 3.1) < 1.6 else 1 if (T_ % 3.1) < 2.9 else 2
        for i, o in enumerate(self.red):
            o.hide_render = i != look
        blink = (T_ * 2.2) % 1 < .5 and fall > .3
        self.alarm.hide_render = not blink
        self.lamps['red'][0].data.energy = 22 * blink
        dim = 1 - .55 * fall * (abs(math.sin(T_ * 17)) > .93)
        self.level('cab', dim), self.level('hold', dim)
        self.lever.rotation_euler = (0, math.radians(-34 if fall > .3 else 10), 0)

    def full(self, t, pose_, skip=(), extra=None):
        """Everybody who sits in the cabin. pose_(who, x): what they do."""
        for rows, y in ((NEAR, -.52), (FAR, .60)):
            for k, (x, _) in rows.items():
                if k not in skip:
                    q = pose_(k, x)
                    if q:
                        self.who[k].show(q, x, 0, y)

    # ---- 1 ----
    def fly(self, t):
        """She has a question. The cups have already left."""
        h = step(t)
        tip = 17 * SM((t - .95) / 1.1) + 1.6 * math.sin(t * 6) * SM((t - .95) / .8)
        self.ride(t, t + 1, tip, SM((t - .95) / .7), cups=int(np.clip((t - .9) * 4, 0, 3)), masks=SM((t - 2.35) / .35))
        a = DO['fly']
        self.who['host'].show(a['host'].at(t, said('fly')), 1.52, 0, .22, roll=-tip * .55)
        self.full(t, lambda k, x: a.get(k, a['all']).at(t) if k == 'you' else f'busy{int(h * 1.3 + x * 3) % 2}')
        p, q = SM((t - .55) / 1.7), SM(t / 4)
        self.follow(1.4 - 1.5 * p, .1)
        self.look((1.30 - 1.45 * p, -5.4 - 1.5 * p, 1.42 - .55 * p), (1.40 - 1.45 * p, .4, 1.36 - .66 * p), 64 - 25 * p, 5.6, roll=tip, focus=5.6 + 1.3 * p, shake=.012 * SM((t - 1) / .6), t=t)

    # ---- 2 ----
    def game(self, t):
        """You look left. You look right. Everybody looks at you."""
        h = step(t)
        tip = 17 + 1.4 * math.sin(t * 5)
        self.ride(t, t + 5, tip, 1, cups=2)
        a = DO['game']
        self.who['host'].show(a['host'].at(t), 1.40, 0, .22, roll=-tip * .5)

        def what(k, x):
            if k == 'you':
                return a['you'].at(t, said('game'))
            late = .05 * abs(x) * 2
            return POINT[k].at(h - 1.25 - late) if h > 1.25 + late else f'busy{int(h * 1.3 + x * 3) % 2}'
        self.full(t, what)
        p = SM((t - .2) / 2.4)
        self.follow(-.24, -.5)
        self.look((-.24 + .06 * p, -6.6 + 1.5 * p, 1.05 + .06 * p), (-.20, .2, .86 + .12 * p), 42 + 10 * p, 4.5, roll=tip * (1 - .25 * p), focus=6.1 - 1.5 * p, shake=.008, t=t)

    # ---- 9 ----
    def hello(self, t):
        """His watch beeps. The break is over, and so is the end of the world."""
        h = step(t)
        FIX = 3.95
        k = SM((t - FIX) / .35)
        tip = 20 * (1 - k) - 5 * math.sin(math.pi * min(1, max(0, (t - FIX) / .9))) * (t > FIX) + 1.8 * math.sin(t * 9) * (1 - k)
        self.ride(t, t + 21, tip, 1 - k, low=.30 * (1 - SM((t - FIX) / 1.8)), cups=2)      # and the ground goes back to where it belongs
        self.lever.rotation_euler = (0, math.radians(-34 + 44 * SM((t - FIX + .12) / .2)), 0)
        a = DO['hello']
        x, z, y = (float(np.interp(h, q0, q1)) for q0, q1 in (((0, .45, .95, 1.35, 2.25, 2.6, 3.5, 3.7, 3.83, 3.95, 4.5, 4.8), (3.06, 3.08, 3.20, 3.44, 3.44, 3.12, 3.12, 3.18, 3.18, 3.20, 3.20, 3.18)), ((0, .30, .52, .95, 1.35), (.04, .16, .46, .56, 0)), ((0, .40, .48, .95, 1.35, 2.25, 2.6), (1.36, 1.30, 1.00, .84, -.20, -.20, -.54))))
        self.who['pilot'].show(a['pilot'].at(t, said('afternoon')), x, z, y, roll=-tip * .45 if h < 2.4 else 0)
        self.who['you'].show(a['you'].at(t), 2.50, 0, .46)
        self.full(t, lambda q, X: f'clap{int(h * 5 + X * 2) % 2}' if h > FIX + .55 + .04 * X else f'busy{int(h * 1.3 + X * 3) % 2}', skip=('you',))
        self.who['host'].show(f'clap{int(h * 5) % 2}' if h > FIX + .5 else 'wait', 1.50, 0, .22, roll=-tip * .5)
        g = SM((t - FIX - .55) / 1.3)
        self.follow(2.9 - 2.2 * g, -.4)
        self.look((2.95 - 2.5 * g, -5.6 - .9 * g, 1.10 - .10 * g), (2.98 - 2.5 * g, .2, 1.02 - .16 * g), 52 - 10 * g, 5.0, roll=tip, focus=5.2 + 1.0 * g, shake=.014 * (1 - k), t=t)

    # ---- 11 ----
    def again(self, t):
        """It is very quiet. She has a question."""
        h = step(t)
        tip = 9 * SM((t - .2) / 3.8)
        self.ride(t, t + 32, tip, .12 + .2 * SM((t - 2.4) / 1.4), cups=1)
        a = DO['again']
        self.who['host'].show(a['host'].at(t, said('fly2')), 1.40, 0, .22, roll=-tip * .5)

        def what(k, x):
            if k == 'you':
                return a['you'].at(t)
            return ('back' if x > -.24 else 'ahead') if h > 2.62 + .08 * abs(x) else 'look'
        self.full(t, what)
        p = SM((t - 1.9) / 2.2)
        self.follow(.5 - .74 * p, -.3)
        self.look((.50 - .72 * p, -6.5 + 2.3 * p, 1.12), (.52 - .74 * p, .2, .98 + .02 * p), 44 + 12 * p, 4.5, roll=tip, focus=6.6 - 2.6 * p, t=t)


# ---------- the cockpit, with your own eyes ----------
Q = .0085


def dash(w=236, h=86):
    """Everything you need to fly. And a button for snacks."""
    s = Skin(w, h, 4)
    x, y = s.x, s.y
    s.tone(np.clip(.50 - y / h * .25 + (s.blotch(9, 3) - .5) * .18, 0, 1), pal('10161c', '1c262e', '2c3a42', '44565e', '6a7e84'), .35)
    s.c[(x % 59 < 1) | (y < 2)] = METAL[2]
    r = np.random.default_rng(6)
    for j, Y in enumerate((20, 50)):
        for i in range(8):
            X = 17 + i * 29 - (4 if i > 3 else 0)
            if abs(X - w / 2) < 22:
                continue
            R = np.hypot(x - X, y - Y)
            s.c[R < 11.5], s.c[R < 9.6] = METAL[3], pal('0c1014')[0]
            a = r.uniform(0, 6.28)
            face = R < 9.6
            tick = face & (R > 7) & ((np.degrees(np.arctan2(y - Y, x - X)) % 45) < 9)
            s.c[tick], s.glow[tick] = pal('f4ead0')[0], .6
            d = abs((x - X) * math.sin(a) - (y - Y) * math.cos(a))
            hand = face & (d < 1) & ((x - X) * math.cos(a) + (y - Y) * math.sin(a) > -2) & (R < 7.5)
            s.c[hand], s.glow[hand] = pal('ff5a3c')[0], 1.1
            if (i + j) % 3 == 0:                               # half sky, half ground, and the wrong way round
                q = face & (R < 7) & ~hand
                s.c[q & (y - Y > (x - X) * .5)], s.c[q & (y - Y <= (x - X) * .5)] = pal('5ab0e0')[0], pal('9a5a2a')[0]
                s.glow[q] = .4
    for i in range(30):
        X, Y = 6 + i * 7.8, 72 + 6 * (i % 2)
        if abs(X - w / 2) < 24:
            continue
        q = (abs(x - X) < 2) & (abs(y - Y) < 2)
        c = pal('ff5a3c', 'ffb040', '7ae08a', '6ac8f0')[r.integers(4)]
        s.c[q], s.glow[q] = c, 1.3 * (r.random() < .6)
    for X, word in ((36, 'UP'), (66, 'DOWN'), (172, 'SNACKS'), (208, 'HOME')):
        s.c[letters(s, word, X, 34.5, 6)] = pal('e8dcc0')[0]
    return s


def slot():
    """Even the runway makes you wait."""
    s = Skin(52, 66, 3)
    s.tone(np.clip(.8 - s.y / 120, 0, 1), pal('6a1418', 'a8242a', 'd84a3a', 'f28a6a'), .25)
    s.c[(np.minimum(s.x, 51 - s.x) < 1) | (np.minimum(s.y, 65 - s.y) < 1)] = pal('4a0c10')[0]
    q = (abs(s.x - 25.5) < 21) & (s.y > 4) & (s.y < 34)
    s.c[q] = pal('140a0c')[0]
    for word, Y, size in (('LANDING', 10.5, 8), ('13', 24, 17)):
        k = letters(s, word, 25.5, Y, size)
        s.c[k], s.glow[k] = pal('ff5a3c')[0], 2.6
    s.c[(abs(s.x - 25.5) < 17) & (abs(s.y - 45) < 2)] = pal('100608')[0]
    s.c[letters(s, 'TAKE ONE', 25.5, 56, 7)] = pal('fff0d8')[0]
    return s


def card_break():
    s = Skin(96, 62, 3)
    s.tone(np.clip(.9 - s.y / 260 + (s.blotch(9, 3) - .5) * .12, 0, 1), pal('c8b894', 'e4d8b8', 'f6efdc', 'fffaee'), .3)
    e = np.minimum(np.minimum(s.x, 95 - s.x), np.minimum(s.y, 61 - s.y))
    s.c[(e > 2) & (e < 5)] = pal('b8242a')[0]
    s.a = np.minimum(np.hypot(s.x - 15, s.y - 4), np.hypot(s.x - 80, s.y - 4)) > 1.6      # two holes for the string
    s.c[letters(s, 'BACK IN', 48, 20, 19)] = pal('14121a')[0]
    s.c[letters(s, '5 MINUTES', 48, 42, 16)] = pal('b8242a')[0]
    s.c[(np.hypot(s.x - 84, s.y - 53) < 4)] = pal('b89a5c')[0]  # and a little mustard
    return s


def yoke():
    s = Skin(48, 74, 2)
    x, y = s.x - 23.5, s.y
    horn = (abs(abs(x) - 18) < 3.4) & (y < 26) & (y > 1) | (abs(y - 22) < 3.4) & (abs(x) < 19) | (np.hypot(x, y - 22) < 8)
    s.a = horn | (abs(x) < 3.2) & (y > 22)
    s.tone(np.clip(.75 - y / 90 - .25 * (x % 4 < 1) * (y < 18), 0, 1), pal('3a2418', '6a4228', '9a6a3e', 'c89a62', 'f0d0a0'), .25)
    s.c[np.hypot(x, y - 22) < 5] = RUST_[3]
    s.c[np.hypot(x - 18, y - 4) < 2] = pal('ff5a3c')[0]
    s.glow[np.hypot(x - 18, y - 4) < 2] = 1.2
    return s


def frame_(w=236, h=96):
    """Two big windows. A small dancing pilot on the shelf? No. A list of what to do."""
    s = Skin(w, h, 3)
    x, y = s.x - w / 2 + .5, s.y
    hole = (abs(x) > 5) & (abs(x) < 112 - (h - y) * .10) & (y > 8) & (y < h - 4)
    corner = (np.minimum(abs(x) - 5, 112 - (h - y) * .10 - abs(x)) + np.minimum(y - 8, h - 4 - y)) < 7
    s.a = ~hole | corner
    s.tone(np.clip(.6 - y / h * .2 + (s.blotch(8, 3) - .5) * .2, 0, 1), pal('1a2228', '2a363e', '40525a', '64787e'), .3)
    s.c[(s.x % 12 == 5) & ((y < 4) | (y > h - 3))] = METAL[4]
    return s


def runway_(w=640, h=480):
    """It is there. It is very short. Behind it lives somebody you know."""
    s = Skin(w, h, 5)
    x, y = s.x - w / 2, s.y
    H = 200
    s.tone(np.clip(y / H * .95 + .08, 0, 1), pal(*SKY_), .7, y < H)
    hill = y > H - 16 - 9 * np.sin(s.x * .02) - 5 * np.sin(s.x * .053)
    s.tone(np.clip(.4 + (s.blotch(9, 3) - .5) * .4, 0, 1), pal('4a4a5c', '6a5e62', '8a7468'), .4, hill & (y < H + 4))
    s.tone(np.clip(.2 + (y - H) / 300 + (s.blotch(6, 4) - .5) * .35, 0, 1), pal('3a4a22', '566a2c', '7a8a3a', 'a8a84c', 'd0c468'), .5, y >= H + 2)
    k = (y - H) / (h - H)
    half = 16 + 250 * k
    way = (abs(x) < half) & (y > H + 34)
    s.tone(np.clip(.35 + .25 * k + (s.blotch(5, 6) - .5) * .3, 0, 1), pal('2a2a34', '42424e', '5c5a64', '7c7880'), .4, way)
    depth = 1 / np.maximum(k, .02)
    s.c[way & (abs(abs(x) - half * .92) < half * .025)] = pal('f4ead0')[0]
    s.c[way & (abs(x) < half * .035) & ((depth * 2.2) % 1 < .5)] = pal('f4ead0')[0]
    for i in range(9):                                         # lights along both sides
        d = .13 + .87 * (i / 8) ** 1.8
        for e in (-1, 1):
            q = np.hypot(x - e * (16 + 250 * d) * 1.08, y - H - d * (h - H)) < 1.4 + 5 * d
            s.c[q], s.glow[q] = pal('ffd27a')[0], 1.6
    # the end of it: a fence, a sign, and number 9
    q = (abs(y - H - 32) < 3) & (abs(x) < 74)
    s.c[q] = np.where(((s.x // 7) % 2 == 0)[..., None], pal('d8342a')[0], pal('f8f0e0')[0])[q]
    q = (abs(x) < 27) & (y > H - 40) & (y < H + 30)
    s.tone(np.clip(.6 + (s.blotch(4, 5) - .5) * .4 - .3 * (y % 5 == 0), 0, 1), town.RED, .4, q)
    roof = (y > H - 62 + abs(x) * .74) & (y < H - 38) & (abs(x) < 32)
    s.c[roof] = pal('2a2236')[0]
    for X, Y in ((-14, -22), (14, -22), (-14, 8)):
        q = (abs(x - X) < 6) & (abs(y - H - Y) < 8)
        s.c[q], s.glow[q] = pal('ffd48a')[0], 1.3
        s.c[q & ((abs(x - X) < .8) | (abs(y - H - Y) < .8))] = pal('6a4a2a')[0]
    q = (abs(x - 13) < 6.5) & (y > H + 2) & (y < H + 30)
    s.c[q] = pal('8a2a1c')[0]
    s.c[letters(s, '9', 13, H + 10, 9)] = pal('ffd27a')[0]
    q = (abs(x + 92) < 24) & (y > H - 6) & (y < H + 16)
    s.c[q] = pal('2a5aa8')[0]
    s.c[letters(s, 'END', -92 + w / 2, H + 5, 14)] = pal('ffffff')[0]
    s.c[(abs(abs(x + 92) - 16) < 1.4) & (y >= H + 16) & (y < H + 36)] = METAL[2]
    s.glow[:] = np.maximum(s.glow, .36)
    return s


from robbing_the_bank import INK, MARBLE, Eyes, writing


def beside():
    """What you see through the side window: the same sky, and under it the fields, not more sky."""
    s, f = copy.deepcopy(heaven()), fields()
    down = (s.y - (s.h - 40 / .115)).astype(int)                 # pixels under the horizon
    far = np.clip(down / 150., 0, 1)[..., None]
    q = f.c[np.clip((down * (1.5 - .5 * far[..., 0])).astype(int), 0, f.h - 1), (s.x * .8).astype(int) % f.w]
    haze = np.clip(.62 - far * .9, 0, 1)
    s.c = np.where((down > 0)[..., None], q * (1 - haze) + s.c * haze, s.c)
    s.glow[down > 0] = .5
    return s


class Front(Air):
    """The two seats in front, as you see them. y goes forward, out through the glass."""
    hand, reach = Eyes.hand, Eyes.reach
    mood = 1.40, 1.2, .66

    def more(self):
        super().pull()
        # A new close-up clears the Blender scene. Prepare it before building the cockpit.
        self.near_pilot = cutouts.sprites(f'{FILM}_close_pilot', CASTING['pilot'][0], {k: q for k, q in PILOT.items() if k.startswith(('hum', 'break_'))}, P * .62, far=False)      # you sit right behind the glass

    def build(self):
        self.outside(5.)
        for o, y, _, sz in self.puffs[-1:]:
            o.location.z = -90
        self.world = self.pin((0, 46, 1.2))
        q = fields()
        o = slab('ahead', q, (0, 0, -150 * .20), .01, pixel=.20)
        o.parent = self.world
        self.ahead = o
        self.end = self.pin((0, 44, 1.2))
        r_ = slab('runway', runway_(), (0, 0, -280 * .10), .01, pixel=.10)
        r_.parent = self.end
        self.strip = r_
        slab('side', beside(), (-46, 10, -40), .01, 90, pixel=.115)
        B = lambda n, s, x, y, z, thick=.03, turn=0., tilt=0., pixel=Q: self.tilt(slab(n, s, (x, y, z), thick, turn, pixel=pixel), tilt)
        # --- desk, windows, ceiling
        B('dash', dash(), 0, .62, .40, .30)
        B('shelf', Skin(236, 26, 3).tone(np.clip(.4 + (Skin(236, 26, 3).blotch(4, 3) - .5) * .4, 0, 1), pal('10161c', '1c262e', '2c3a42'), .4), 0, .60, 1.131, .24, tilt=0, pixel=Q * .16)
        B('frame', frame_(), 0, .86, 1.12, .06, tilt=-14)
        over = dash(200, 60)
        B('over', over, 0, .30, 1.78, .02, tilt=62)
        roof = Skin(150, 150, 3)
        roof.tone(np.clip(.6 + (roof.blotch(12, 3) - .5) * .3 - .3 * (roof.x % 30 < 1), 0, 1), CREAM, .3)
        B('roof', roof, 0, -.10, 2.02, .02, tilt=90, pixel=.0145)
        # --- the sides: a round window on the right, and on the left an open one
        for X, open_ in ((-1.02, True), (1.02, False)):
            s = Skin(N(3.2), N(2.2), 4)
            y_, z_ = (s.x / s.w - .5) * 3.2, (s.h - 1 - s.y) * P
            y_ = y_ - .7
            s.tone(np.clip(.52 + .1 * z_ + (s.blotch(10, 3) - .5) * .24, 0, 1), CREAM, .35)
            s.tone(np.clip(.45 + (s.blotch(6, 4) - .5) * .4, 0, 1), SEAT, .35, z_ < .8)
            w0, w1, z0, z1 = (-.74 if open_ else -.30, .50, .98, 1.74)
            q = (y_ > w0 - .07) & (y_ < w1 + .07) & (z_ > z0 - .07) & (z_ < z1 + .07)
            s.tone(np.clip(.8 - z_ * .2, 0, 1), METAL, .2, q)
            s.a = ~((y_ > w0) & (y_ < w1) & (z_ > z0) & (z_ < z1))
            slab('flank', s, (X, -.7, 0), .06, 90, pixel=P)
        pane = Skin(74, 60, 2)
        pane.a = (np.minimum(pane.x, 73 - pane.x) < 4) | (np.minimum(pane.y, 59 - pane.y) < 4)
        pane.tone(np.clip(.8 - pane.y / 90, 0, 1), METAL, .2)
        slab('pane', pane, (-1.10, -1.36, 1.02), .02, 90, pixel=P)
        # --- two seats, two sticks, one card
        self.chairs = []
        for i, X in enumerate((-.46, .46)):
            s = Skin(58, 86, 3 + i)
            x, y = s.x - 28.5, s.y
            s.a = (abs(x) < 27 - 5 * np.clip((20 - y) / 20, 0, 1) ** 2) & (y > 16) | (abs(x) < 13) & (y < 15) | (abs(abs(x) - 7) < 1.6) & (y < 20)
            s.tone(np.clip(.6 - y / 150 + (s.blotch(8, 4) - .5) * .3 - .25 * (abs(abs(x) - 17) < 1), 0, 1), pal('3a1810', '642a18', '944426', 'c06a3c', 'e4a070'), .35)
            s.tone(np.clip(.9 - y / 30, 0, 1), PAINT, .2, (y < 13) & (abs(x) < 13))
            self.chairs.append(B('seat', s, X, -.16, .40, .12, tilt=-5))
        hat = Skin(34, 18, 3)
        hat.a = (np.hypot((hat.x - 16) / 15, (hat.y - 9) / 9) < 1) & (hat.y < 13) | (abs(hat.x - 16) < 16) & (abs(hat.y - 14) < 2)
        hat.tone(np.clip(.8 - hat.y / 22, 0, 1), NAVY, .3)
        hat.c[(abs(hat.y - 11) < 1.2) & hat.a] = pal('d8a83a')[0]
        B('hat', hat, .46, -.20, 1.13, .16)
        self.yokes = [B('yoke', yoke(), X, .40, .52, .05) for X in (-.46, .46)]
        self.card = B('card', card_break(), 0, 0, -31 * Q, .004, pixel=Q / 2)
        self.string = self.pin((-.46, -.262, 1.075))               # round the head of the seat, for everybody who comes in
        self.card.parent = self.string
        for e in (-1, 1):
            q = Skin(1, 14, 2)
            q.c[:] = pal('b8242a')[0]
            B('cord', q, .138 * e, .0, -.02, .003, turn=0).parent = self.string
        self.flyer = B('flyer', card_break(), 0, 0, 0, .004, pixel=Q / 2)
        # --- the machine
        B('slot', slot(), 0, .57, .60, .05)
        t = writing(['94'], 3, 52, 58, ink=INK, ground=MARBLE[2:], light=0)
        t.a = ~((t.y < 2) & (t.x % 4 < 2)) & ~((t.y > t.h - 3) & (t.x % 4 < 2))
        t.c[(abs(t.x - 26) < 17) & (abs(t.y - 8) < 1.2)] = INK
        self.paper = slab('paper', t, (0, 0, 0), .003, pixel=.0028)
        self.red = B('red', lit_sign(['UP. PLEASE.'], 'ff5a3c', '2a0c0a', size=9), .46, .575, 1.0, .03)
        ship = Skin(N(.9), N(2.2), 3)                          # the door you come through
        for X in (-1.0, 1.0):
            ship.tone(np.clip(.6 + (ship.blotch(9, 3) - .5) * .3, 0, 1), CREAM, .3)
            slab('jamb', ship, (X * .98, -1.62, 0), .08, pixel=P)
        # --- out there: the wing, and him
        w_ = Skin(N(5.4), N(.20), 3)
        w_.tone(np.clip(.9 - w_.y / 20 + (w_.blotch(5, 3) - .5) * .2, 0, 1), PAINT, .3)
        w_.c[(w_.x % 24 < 1)] = METAL[2]
        slab('wing', w_, (-4.1, .25, .56), 1.9, pixel=P)
        g = Skin(N(.95), N(.62), 3)
        g.a = np.hypot((g.x - g.w / 2) / (g.w / 2), (g.y - g.h / 2) / (g.h / 2)) < 1
        g.tone(np.clip(.9 - np.hypot(g.x - g.w * .4, g.y - g.h * .3) / 50, 0, 1), PAINT, .3)
        q = np.hypot((g.x - g.w / 2) / (g.w * .34), (g.y - g.h / 2) / (g.h * .34)) < 1
        g.tone(np.clip(.4 + (g.y % 5 < 2) * .3, 0, 1), METAL, .3, q)
        slab('pod', g, (-3.9, -.45, .46), 1.0, pixel=P)
        self.him = Actor(self, 'pilot', self.near_pilot, pixel=P * .62)
        self.blade = [slab('blade', self.blade_(), (0, 0, 0), .02, pixel=P) for _ in range(3)]
        self.hands = [self.hand(), self.hand(left=True)]
        # --- light
        self.lamp('front', (0, 1.7, 2.0), (0, 0, .9), .9, 58, (1, .84, .58))
        self.lamp('dash', (0, .30, .80), None, .06, 1.8, (.80, 1, .84))
        self.lamp('door', (0, -1.9, 1.9), (0, .4, .9), .5, 20, (1, .80, .54))
        self.lamp('red', (.4, .4, 1.25), None, .05, 0, (1, .16, .08))
        self.lamp('left', (-1.25, -1.9, 1.75), (-2.3, .3, 1.35), .7, 150, (1, .86, .62))      # low, so that the cap does not shade his face
        self.lamp('slot', (0, .42, 1.02), None, .05, 1.2, (1, .5, .3))

    def pin(self, at):
        o = bpy.data.objects.new('pin', None)
        bpy.context.scene.collection.objects.link(o)
        o.location = at
        return o

    @staticmethod
    def tilt(o, a):
        o.rotation_euler.x = math.radians(a)
        return o

    @staticmethod
    def blade_():
        s = Skin(9, 62, 2)
        s.a = abs(s.x - 4) < 1.6 + 2.6 * np.sin(np.clip(s.y / 61, 0, 1) * math.pi)
        s.tone(np.clip(.8 - s.x / 12, 0, 1), METAL, .2)
        s.c[s.y < 9] = pal('ffd040')[0]
        return s

    def scene_(self, t, T, spin=0., low=0., where='fields'):
        self.drop(t, T, 0, 1, 1, low, gusts=False)
        T_ = pace.now(T)
        self.world.rotation_euler = self.end.rotation_euler = (0, math.radians(spin), 0)
        self.ahead.hide_render, self.strip.hide_render = where != 'fields', where != 'runway'
        k = 1 + 2.0 * low
        self.world.scale = self.end.scale = (k, 1, k)
        self.him.hide()
        for o in (*self.blade, self.paper, self.flyer):
            o.hide_render = True
        for me in self.hands:
            for o in me.objects():
                o.hide_render = True
        blink = (T_ * 2.2) % 1 < .5
        self.red.hide_render = not blink
        self.lamps['red'][0].data.energy = 2.4 * blink
        self.level('slot', 1)
        for i, o in enumerate(self.blade):
            o.hide_render = False
            o.location, o.rotation_euler = (-3.9, -.56, .77), (0, T_ * 31 + i * 2.094, 0)
        self.string.rotation_euler = (math.radians(3 * math.sin(T_ * 5)), math.radians(8 * math.sin(T_ * 3.7)), 0)
        self.card.hide_render = self.chairs[0].hide_render = False
        self.string.scale = (1, 1, 1)
        for i, o in enumerate(self.yokes):
            o.rotation_euler = (0, math.radians(3 * math.sin(T_ * 6 + i)), 0)

    def hold(self, k, turn=0., pull=0., frm=(.37, -.27, -.13)):
        """Your hands on the stick. k: how far they are there. You sit in the seat, so you do not see it.
        frm: where the arms come from. Their ends must stay outside the picture."""
        self.chairs[0].hide_render = self.card.hide_render = True
        self.string.scale = (.001,) * 3
        c = (-.46, .33 - .12 * pull, 1.02 - .02 * pull)
        for me, e in ((self.hands[0], 1), (self.hands[1], -1)):
            for o in me.objects():
                o.hide_render = k <= 0
            a = math.radians(turn)
            x, z = .155 * e, .06
            at = (c[0] + x * math.cos(a) + z * math.sin(a) + .10 * e * (1 - k), c[1] - .34 * (1 - k), c[2] + z * math.cos(a) - x * math.sin(a) - .26 * (1 - k))
            f = .6 * k + .15
            self.reach(me, at, (frm[0] * e, frm[1], frm[2]), (-.15 * e, .75, .5), (-e * .9, .1, -.2), [f, .9 * k, .95 * k, .95 * k, .9 * k], 'R' if e == 1 else 'L')
        self.yokes[0].rotation_euler = (math.radians(9 * pull), math.radians(turn), 0)

    # ---- 3 ----
    def empty(self, t):
        """Two seats. Nobody. And a card."""
        h = step(t)
        self.scene_(t, t + 9, 10 * math.sin(t * .9), .10 + .10 * SM(t / 5))
        a = DO['empty']
        self.him.show(a.at(t, said('break')), -2.30, .764 - HARD, .37, left=True, turn=70)      # he sits on its edge (top of the wing: .764) and faces the propeller
        p, w = SM(t / 1.7), SM((t - 2.45) / .75)
        at = (-.10 - .30 * p + .16 * w, -2.15 + .66 * p + 1.04 * w, 1.44 - .06 * p - .02 * w)
        aim = V((-.12 - .32 * p, .60, 1.04 - .16 * p)).lerp(V((-2.36, .30, 1.10)), w)
        self.look(at, tuple(aim), 34 + 12 * p + 2 * w, 4.0, roll=11 + 3 * math.sin(t * 2.2), focus=float(np.interp(t, (0, 1.7, 2.45, 3.2), (2.2, 1.24, 1.24, 2.2))), shake=.006, t=t)

    # ---- 5 ----
    def grab(self, t):
        """You have played the game."""
        h = step(t)
        k = grow(h, .30, .72)
        pull = grow(h, .95, 1.25)
        turn = -58 * grow(h, 1.35, 1.65)
        roll = 82 * SM((t - 1.45) / .85)
        self.scene_(t, t + 17, 12 * math.sin(t), .45 + .35 * SM(t / 2.6))
        self.hold(k, turn, pull)
        off = t - .72                                          # the wind tears the card off the back of your seat: it comes up from below and leaves on the right
        if off > 0:
            self.card.hide_render, self.flyer.hide_render = True, False
            self.flyer.location = (-.54 + .58 * off, .02 - .30 * off, .55 + 1.95 * off - .9 * off ** 2)
            self.flyer.rotation_euler = (off * 7, off * 4, off * 5)
        self.look((-.44, -.62 - .10 * pull, 1.36), (-.42, .7, 1.12 + .22 * pull), 33, 5.6, roll=14 + roll, focus=1.2, shake=.010 + .012 * pull, t=t)

    # ---- 7 ----
    def ticket(self, t):
        """You are number ninety-four."""
        h = step(t)
        self.scene_(t, t + 19, 30 * math.sin(t * .7), .5)
        self.hold(1, 14 * math.sin(h * 5), .3)
        g = grow(h, 2.15, 2.45)
        away = grow(h, .70, 1.05)                                  # the hand lets go, so that you can read the number
        self.level('slot', 1 - .85 * grow(h, 2.10, 2.30))           # it would burn the sleeve
        up = grow(h, 2.65, 3.0)
        me = self.hands[0]
        out = SM((t - 1.75) / .30)
        o = self.paper
        o.hide_render = out <= 0
        slot_ = V((0, .545, .60 + 21 * Q))
        eye = V((-.28, -.10, 1.10))
        spot = slot_.lerp(eye, up)
        o.location = spot + V((0, 0, (-.155 + .11 * out) * (1 - up)))
        o.rotation_euler = (math.radians(-10 * up), 0, math.radians(6 * up))
        if away > 0 and g <= 0:
            self.reach(me, tuple(V((-.31, .29, 1.05)).lerp(V((.30, .02, .98)), away)), (.37, -.27, -.13), (-.15, .75, .5), (-.9, .1, -.2), [.5] * 5, 'R')
        if g > 0:
            rest = V((.30, .02, .98))
            q = rest.lerp(V((.028, .50, .60 + 21 * Q + .02)), g) if up <= 0 else V((.028, .50, .78)).lerp(V((-.225, -.12, 1.085)), up)
            self.reach(me, tuple(q), (.22, -.30, -.16), (-.35, .9, .30), (-.7, .1, -.6), [.45, .5, .35, .3, .3], 'R')
        p = SM((t - .15) / 1.4)
        aim = V((-.30, .7, 1.12)).lerp(V((-.02, .58, .86)), p).lerp(V((-.27, .10, 1.16)), up)
        self.look((-.42, -.62 + .12 * p, 1.38), tuple(aim), 36 + 14 * p - 6 * up, 4.0, roll=10 + 5 * math.sin(t * 2), focus=float(np.interp(t, (0, 1.2, 2.6, 3.0), (1.4, 1.2, 1.2, .54))), shake=.006, t=t)

    # ---- 8 ----
    def runway(self, t):
        """There it is. It is not long."""
        h = step(t)
        self.scene_(t, t + 25, 9 * math.sin(t * 2.4) * (1 - t / 6), .0, 'runway')
        for q in self.puffs:                                       # so near the ground there are no clouds
            q[0].location.z = -200
        k = 1.05 * math.exp(t * .52)
        self.end.scale = (k, 1, k)
        self.hold(1, 8 * math.sin(h * 9), .9 + .1 * math.sin(h * 13))
        self.card.hide_render = True
        self.look((-.44, -.66 + .16 * SM(t / 2.4), 1.38), (-.30, .8, 1.24), 32 + 6 * SM(t / 2.4), 5.6, roll=9 * math.cos(t * 2.1), focus=1.6 + 5 * SM(t / 1.2), shake=.012, t=t)


# ---------- outside ----------
@town.kept
def hull():
    """ALMOST AIR. You are nearly there."""
    s = Skin(N(9.4), N(3.0), 3)
    x, z = (s.x - s.w / 2) * P, (s.h - 1 - s.y) * P
    s.tone(np.clip(.95 - abs(z - 2.0) * .22 + (s.blotch(20, 4) - .5) * .16 - .3 * (s.x % N(1.6) < 1) - .3 * (s.y % 74 < 1), 0, 1), PAINT, .35)
    s.c[(s.x % 12 == 3) & ((s.y % 74 == 3) | (s.y % 74 == 71))] = PAINT[0]
    s.tone(np.clip(.6 + (s.blotch(9, 4) - .5) * .3, 0, 1), SEAT, .3, (z > .78) & (z < 1.16))
    s.tone(np.clip(.7 + (s.blotch(9, 5) - .5) * .3, 0, 1), RUST_, .3, (z > .66) & (z <= .78))
    s.c[letters(s, 'ALMOST AIR', s.w / 2 + N(-1.95), s.h - 1 - N(2.62), 34)] = SEAT[1]
    for i in range(9):
        X = -4.15 + 1.04 * i
        R = .5 * np.maximum(abs(x - X) / .27, abs(z - 1.78) / .32) + .5 * np.hypot((x - X) / .27, (z - 1.78) / .32)
        rim = R < 1.32
        s.tone(np.clip(1 - .7 * (R - 1), 0, 1), METAL, .2, rim)
        s.a &= ~(R < 1)
    r = np.random.default_rng(2)
    for _ in range(26):                                        # it has been flying for a while
        X, Z = r.uniform(-4.5, 4.5), r.uniform(.1, .7)
        q = (abs(x - X) < .012 * r.integers(1, 3)) & (z < Z) & (z > Z - r.uniform(.1, .4))
        s.c[q] *= .82
    q = (abs(x + .92) < .13) & (abs(z - 1.02) < .09)           # a plaster
    s.c[q] = pal('e8b48a')[0]
    return s


def foil(w, h):
    """The end of the wing: round in front, thin behind."""
    s = Skin(w, h, 3)
    u = 1 - s.x / (w - 1)
    half = h / 2 * np.clip(2.6 * (np.sqrt(np.clip(u, 0, 1)) * .55 - .12 * u - .38 * u ** 2 + .0 * u), .16, 1)
    s.a = abs(s.y - h / 2 + .5) < np.maximum(half, 2)
    s.tone(np.clip(.95 - s.y / h * .7 + (s.blotch(6, 3) - .5) * .2, 0, 1), PAINT, .3)
    s.c[(s.x % 26 < 1) & s.a] = METAL[2]
    return s


@town.kept
def pod_side(n):
    """An engine. Round, warm, tired."""
    s = Skin(104, 58, 3 + n)
    x, y = s.x, s.y - 28.5
    half = 27 * np.clip(1 - ((x - 62) / 64) ** 2 * .9, .1, 1) ** .6
    s.a = abs(y) < np.where(x > 92, 18, half)
    s.tone(np.clip(.95 - (y + 28) / 60 + (s.blotch(9, 3) - .5) * .2 - .3 * (abs(x - 40) < 1) - .3 * (abs(x - 74) < 1), 0, 1), PAINT, .3)
    s.tone(np.clip(.7 + (s.blotch(5, 5) - .5) * .3, 0, 1), (SEAT, RUST_)[n % 2], .3, (abs(x - 84) < 6) & s.a)
    grill = (abs(x - 57) < 13) & (abs(y - 2) < 12)
    s.c[grill] = pal('14161c')[0]
    s.tone(np.clip(.9 - (y + 10) / 30, 0, 1), METAL, .2, grill & (s.y % 5 < 2))
    pipe = (x < 26) & (abs(y - 9) < 4)
    s.a |= pipe & (x > 6)
    s.tone(np.clip(.6 - x / 60, 0, 1), RUST_, .4, pipe)
    s.c[letters(s, str(n + 1), 84, 28, 10)] = PAINT[3]
    return s


def lunch(c):
    """Tiny. With an apple."""
    s = Skin(40, 34, 3)
    x, y = s.x, s.y
    box = (y > 17) & (y < 33) & (x > 3) & (x < 37)
    lid = (y > 1) & (y < 16) & (x > 3 - 0) & (x < 37) & (abs(x - 20) < 16.5)
    s.a = box | lid | (y == 16) & (x > 6) & (x < 34)
    dark, mid_, hi = c
    s.tone(np.clip(.8 - (y - 17) / 30, 0, 1), pal(dark, mid_, hi), .2, box)
    s.tone(np.clip(.5 - (y) / 40, 0, 1), pal(dark, mid_), .2, lid)
    s.c[(abs(y - 25) < 1.5) & (abs(x - 20) < 5)] = pal('f0d8a0')[0]
    for X, k in ((11, 'c8342c'), (20, 'e4aa5c'), (29, '5aa03c')):
        q = (np.hypot((x - X) / 1.1, y - 15) < 4.4) & (y < 18)
        s.c[q] = pal(k)[0]
        s.c[q & (np.hypot((x - X) + 1.2, y - 13) < 1.4)] = pal('fff0d8')[0]
    return s


class Wing(Air):
    """On the wing. The best seat on the plane."""

    def build(self):
        self.outside(4.2, front=False)                             # no wind lines across a face
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., pixel=P: slab(n, s, (x, y, z), thick, turn, pixel=pixel)
        put('hull', hull(), 0, 1.50, -.35, .10)
        inside = Skin(N(9.4), N(1.4), 3)
        inside.tone(np.clip(.6 + (inside.blotch(14, 3) - .5) * .3, 0, 1), CREAM, .3)
        inside.glow[:] = .22
        put('inside', inside, 0, 2.6, .8, .05)
        put('wing1', foil(N(3.5), 20), .10, -.10, -.24, 1.65)          # the inner half stands further forward
        put('wing0', foil(N(2.75), 15), -.62, -1.55, -.185, 1.50)
        self.tips = [put('tip', self.tiplamp(c), -.10, -1.60, -.17, .05) for c in ('ff5a3c',)]
        self.lamp('tip', (-.10, -1.75, -.10), None, .05, 0, (1, .3, .2))
        # --- two engines
        self.spots = ((1.02, -1.10, -.42), (2.14, .30, -.40))
        self.flap_, self.box_, self.blades, self.grills, self.hubs = [], [], [], [], []
        for i, (x, y, z) in enumerate(self.spots):
            put('pod', pod_side(i), x, y, z, .52)
            lid = Skin(34, 5, 2)
            lid.tone(A([[.7]]) * np.ones(lid.x.shape), PAINT, .2)
            o = put('flap', lid, 0, 0, 0, .34)
            self.flap_.append(o)
            self.box_.append(put('box', lunch((('1c5a6a', '3a9aa8', '9adce0'), ('8a2a1c', 'd85a3a', 'f8a880'))[i]), x - .04, y + .04, z, .16, pixel=P * .92))
            self.blades.append([put('blade', Front.blade_(), 0, 0, 0, .05, pixel=P) for _ in range(3)])
            hub = Skin(18, 22, 2)
            hub.a = np.hypot((hub.x - 1) / 16, (hub.y - 10.5) / 11) < 1
            hub.tone(np.clip(.95 - hub.y / 26, 0, 1), (RUST_, SEAT)[i], .2)
            self.hubs.append(put('hub', hub, x + .70, y + .18, z + .23, .20))
            v, u = np.mgrid[0:60, 0:26] / A(60., 26.).reshape(2, 1, 1)
            g = np.clip(1 - np.hypot((u - .5) * 2, (v - .5) * 2), 0, 1) ** .6
            self.grills.append(shine('blur', g[..., None] * A(.80, .84, .90), (x + .66, y + .10, z + .345), (.30, 1.70), .22, steps=0))
        # --- his table
        put('flask', self.thermos(), -1.36, -1.50, .0, .08)
        self.lunch_ = put('lunch', lunch(('16224a', '3a5290', '8aa8e0')), -1.12, -1.46, .0, .16)
        put('napkin', town.plate(20, 3, WHITE, 3, (0, 0), .7, .2), -.98, -1.56, .0, .20)
        put('shoes', props.shoe(), -1.62, -1.44, .0, .10, pixel=P)
        note = lit_sign(['NO STEP', 'SITTING OK'], 'f8f0e0', '8a2a1c', size=8)
        note.glow[:] = 0
        put('note', note, -.10, 1.47, .42, .02)
        # --- people
        self.who = {k: Actor(self, k, q, pixel=P) for k, q in self.cast.items()}
        self.rims(warm=(1, .82, .52), cold=(.62, .78, 1), face=36)
        self.lamp('sun', (6, -7, 7), (0, 0, .3), 1.0, 800, (1, .78, .48))
        self.lamp('sky', (-5, -6, 4), (0, 1, .5), 3.2, 210, (.66, .80, 1))
        self.lamp('glass', (0, 2.2, 2.3), (0, 1.8, 1.4), .8, 26, (1, .80, .52))
        self.crumbs = self.scraps('crumbs', 40, (.92, .70, .38), (0, 0, 0), (.05, .05, .05), ((.3, .2, .3), (-.7, -.1, 1.4)), big=1, g=-2.2, drag=1.2, seed=4)
        self.bits_ = self.scraps('peel', 24, (.42, .70, .30), (0, 0, 0), (.05, .05, .05), ((.3, .2, .3), (-.9, -.1, 1.5)), big=2, g=-2.2, drag=1.2, seed=6)

    @staticmethod
    def tiplamp(c):
        s = Skin(12, 9, 2)
        s.a = np.hypot((s.x - 5.5) / 6, (s.y - 6) / 6) < 1
        s.c[:], s.glow[:] = pal(c)[0], 2.6
        return s

    @staticmethod
    def thermos():
        s = Skin(16, 40, 2)
        s.a = (abs(s.x - 7.5) < 7) & (s.y > 9) | (abs(s.x - 7.5) < 5.5) & (s.y <= 9)
        s.tone(np.clip(.95 - s.x / 18, 0, 1), pal('5a1410', '8c241c', 'bc4430', 'f08060'), .2)
        s.tone(np.clip(.95 - s.x / 18, 0, 1), METAL, .2, (s.y <= 9) | (s.y > 36))
        s.c[(s.y > 18) & (s.y < 22)] = PAINT[3]
        return s

    def engines(self, T, speed=1., open_=0., talk=0.):
        """speed: 1 they turn, 0 they do not. open_: how far the flap on top is open."""
        for i, (x, y, z) in enumerate(self.spots):
            o = self.flap_[i]
            u = SM(open_ * 1.4 - .4 * i)
            o.location, o.rotation_euler = (x - .04 - .20 * u, y + .06, z + .66 + .16 * u), (0, math.radians(-100 * u), 0)
            b = self.box_[i]
            b.hide_render = u < .05
            b.location = (x - .02, y + .02, z + .28 + .40 * SM(open_ * 1.6 - .6 - .4 * i))
            turn = self.turned(T, speed) + i
            for j, q in enumerate(self.blades[i]):
                c = math.cos(turn + j * 2.094)
                q.location, q.scale = (x + .72, y + .16 + .20 * math.sin(turn + j * 2.094), z + .345), (1, 1, c if abs(c) > .06 else .06)
                q.hide_render = False
            self.grills[i].hide_render = speed < .35

    @staticmethod
    def turned(T, speed):
        return T * 34 * speed

    def common(self, t, T, fall):
        for a in self.who.values():
            a.hide()
        self.drop(t, T, 0, .6, fall)
        self.crumbs(0), self.bits_(0)
        on = (pace.now(T) * 1.1) % 1 < .3
        self.tips[0].hide_render = not on
        self.lamps['tip'][0].data.energy = .9 * on
        h = step(t)
        for i, k in enumerate(('gran', 'boss', 'kid', 'learner', 'examiner')):
            x = (-3.11, -2.07, 1.05 - .0, 2.09, 3.13)[i]
            self.who[k].show('clap%d' % (int(h * 5 + i) % 2) if fall < .3 else f'busy{int(h * 1.3 + i) % 2}', x, {'kid': .79, 'learner': .50}.get(k, .62), 1.95)      # so high that the face is in the window

    # ---- 4 ----
    def break_(self, t):
        """You explain the problem to him. He explains the clock to you."""
        h = step(t)
        self.common(t, t + 13, 1)
        self.engines(t, 1)
        a = DO['break_']
        jolt = .02 * math.sin(h * 17)
        self.who['you'].show(a['you'].at(t, said('falling')), .01, .20 + jolt, 1.72)
        self.who['pilot'].show(a['pilot'].at(t, said('four')), -.62, -.04 - HARD, -1.60)
        c = t - 4.18
        self.crumbs(c, (-.70, -1.66, .72)), self.bits_(c, (-.70, -1.66, .72))
        tip = 13 + 1.5 * math.sin(t * 3.1)
        p, q = SM(t / 1.6), SM((t - 1.9) / 1.4)
        self.follow(-.62, -1.6)
        self.lamps['face'][0].location = (-1.6, -4.4, 2.0)
        self.look((-.10 - .30 * q, -7.6 + .7 * p + 1.1 * q, 1.25 - .15 * q), (-.12 - .34 * q, .2, .86 - .10 * q), 42 + 5 * p + 8 * q, 5.6, roll=tip, focus=float(np.interp(t, (0, 1.6, 2.4), (8.6, 8.4, 4.4))), shake=.010, t=t)

    # ---- 10 ----
    def lunch(self, t):
        """Ding. It is one o'clock for everybody."""
        h = step(t)
        STOP = 1.15
        s = max(0, 1 - max(0, t - .35) / STOP)
        self.common(t, t + 28, .0)
        T = float(np.interp(t, np.linspace(0, .35 + STOP, 40), np.concatenate([[0], np.cumsum([(max(0, 1 - max(0, q - .35) / STOP)) * (.35 + STOP) / 39 for q in np.linspace(0, .35 + STOP, 40)[1:]])])))
        self.engines(T, 1, SM((t - 1.75) / .7))
        for g in self.grills:
            g.hide_render = s < .4
        p, q = SM(t / 2.0), SM((t - 1.6) / 2.6)
        self.follow(1.4, -1)
        self.look((1.10 + .30 * p, -7.0 + .8 * p + 1.0 * q, 1.90), (1.30 + .28 * p, .1, .52 + .06 * q), 48 + 6 * q, 5.6, focus=6.4 - .7 * p - .9 * q, roll=-1.5 + 4.5 * SM((t - 3.6) / 1.6), t=t)


# ---------- between the houses ----------
@town.kept
def above(k=.62):
    """The plane from above, because it lies on its side. k: how big its pixels are."""
    px = P * k
    W, H = round(6.7 / px), round(5.5 / px)
    s = Skin(W, H, 3)
    x, y = (s.x - W * .5) * px, (H / 2 - s.y) * px               # y: along the wings
    a = abs(y)
    half = .46 * np.clip(1 - ((x - .3) / 2.95) ** 6, 0, 1) ** .5 * np.clip((x + 3.2) / 1.9, .28, 1)
    tube_ = a < half
    wing = (a < 2.70) & (x < .95 - .16 * a) & (x > -.45 + .16 * a)
    tail = (a < 1.0) & (x < -2.35 - .22 * a) & (x > -2.95)
    s.a = tube_ | wing | tail
    u = np.clip((x + .45 - .16 * a) / (1.40 - .32 * a), 0, 1)       # from the back edge of the wing to the front
    dirt = (s.blotch(26, 4) - .5) * .30 + (s.blotch(7, 6) - .5) * .16
    s.tone(np.clip(.62 + .34 * np.sin(math.pi * u ** .7) + dirt - .22 * np.clip(1 - (a - half) / .16, 0, 1), 0, 1), PAINT, .35, wing)
    s.tone(np.clip(.62 + dirt - .4 * (x + 2.95), 0, 1), PAINT, .35, tail)
    edge = lambda v, w=px * .75: abs(v) < w
    ink = METAL[1]
    seam = wing & (edge(x - (-.12 + .10 * a)) | edge(x - (.62 - .10 * a)) | edge((a - .62) % .52 - .26)) | tail & (edge(x + 2.72) | edge(a - .42))
    flap = wing & (a > .60) & (a < 2.45) & (edge(x - (-.20 + .15 * a), px * 1.3) | edge(abs(a - 1.52) - .90, px * 1.2) & (x < -.20 + .15 * a))
    s.c[seam & ~tube_] = METAL[3]
    s.c[flap & ~tube_] = ink
    dot = lambda q, n=5: q & ((s.x + s.y) % n == 0)
    s.c[dot(wing & (edge(x - (-.07 + .10 * a)) | edge(x - (.57 - .10 * a))))] = METAL[2]
    walk = wing & (a > .52) & (a < 1.9) & edge(x - (.44 - .08 * a), .02) & (s.y % 9 < 5)      # where feet may go
    s.c[walk] = RUST_[2]
    s.tone(np.clip(.6 + dirt, 0, 1), SEAT, .3, (wing & (a > 2.1) | tail & (a > .7)) & s.a)
    s.tone(np.clip(.7 + dirt, 0, 1), RUST_, .3, wing & (abs(a - 2.02) < .07))
    s.c[edge(a - 2.10) & wing] = SEAT[0]
    r = np.random.default_rng(6)
    for _ in range(9):                                         # plasters and mended places
        X, Y = r.uniform(-.1, .5), r.uniform(.7, 1.9) * r.choice((-1, 1))
        q = (abs(x - X) < r.uniform(.04, .08)) & (abs(y - Y) < r.uniform(.04, .09)) & wing
        s.tone(np.clip(.55 + dirt, 0, 1), METAL, .2, q)
        s.c[dot(q & ((abs(abs(x - X) - .03) < px) | (abs(abs(y - Y) - .03) < px)), 3)] = ink
    # the body: a tube with light on top, rings, a stripe, two rows of windows
    v = np.clip(y / np.maximum(half, .05), -1, 1)
    s.tone(np.clip(.90 - .62 * abs(v - .25) ** 1.8 + dirt * .7, 0, 1), PAINT, .35, tube_)
    s.c[tube_ & edge((x + .1) % .44 - .22)] = METAL[3]
    s.c[dot(tube_ & (edge((x + .1) % .44 - .22 + px * 2.2)), 4)] = METAL[2]
    s.tone(np.clip(.62 + dirt - .3 * abs(v), 0, 1), SEAT, .3, tube_ & (abs(v) > .84))
    s.c[tube_ & (abs(abs(v) - .82) < .035)] = RUST_[2]
    pane = tube_ & (abs(a - .30) < .050) & (x < 1.80) & (x > -1.62)
    c = (x + 1.62) % .22
    s.c[pane & (c < .135)] = METAL[1]
    q = pane & (c > px * 1.2) & (c < .135 - px * 1.2) & (abs(a - .30) < .050 - px * 1.1)
    s.c[q], s.glow[q] = pal('ffd48a')[0], .9
    door = tube_ & (abs(x - 2.0) < .085) & (a > .08) & (half - a > .02)
    s.c[door & ((abs(abs(x - 2.0) - .080) < px) | (a < .08 + px * 1.5))] = ink
    s.tone(np.clip(.4 + (x - 2.4) * .6, 0, 1), METAL, .2, tube_ & (x > 2.92))      # the nose
    s.c[tube_ & edge(x - 2.92)] = ink
    glass = tube_ & (abs(x - 2.45) < .19 - .12 * a) & (a < .36)
    s.c[glass] = METAL[0]
    q = tube_ & (abs(x - 2.45) < .165 - .12 * a) & (a < .33) & (a > .018) & (abs(a - .19) > .012)
    s.tone(np.clip(.45 + (x - 2.45) * 2 + .5 * (((x + y) % .19) < .05), 0, 1), pal('2a5a78', '4a8cac', '86c4d8', 'd8f0f0'), .2, q)
    s.glow[q] = .25
    for X, Y, R in ((.96, .12, .035), (-1.15, -.02, .05), (1.30, -.06, .028)):      # aerials and a beacon
        q = np.hypot(x - X, y - Y) < R
        s.c[q] = (pal('c8301c')[0] if R == .05 else ink)
        s.glow[q] = 1.4 if R == .05 else 0
    fin = (a < .035) & (x < -1.75) & (x > -2.98)                # the tail fin seen from its edge
    s.c[fin] = RUST_[2]
    s.c[(abs(a - .035) < px) & (x < -1.75) & (x > -2.98)] = ink
    for e in (-1, 1):                                          # engines: a cowl, rings, slots, a spinner, soot behind
        Y = y - e
        soot = wing & (abs(Y) < .13 + .05 * (.2 - x)) & (x < .10)
        s.c[soot] *= (.62 + .38 * np.clip((.12 - x) / .55, 0, 1))[soot][..., None]
        pod = np.hypot((x - .72) / .72, Y / .25) < 1
        s.a |= pod
        s.tone(np.clip(.92 - 1.9 * abs(Y - .07) + dirt * .6, 0, 1), PAINT, .3, pod)
        s.c[pod & (np.hypot((x - .72) / .72, Y / .25) > .955)] = ink
        s.c[pod & (edge(x - .55) | edge(x - .95))] = METAL[2]
        s.tone(np.clip(.75 + dirt, 0, 1), RUST_, .3, pod & (abs(x - 1.16) < .075))
        s.c[pod & (abs(Y) < .11) & (abs(x - .75) < .12) & ((s.x // 2) % 3 == 0)] = METAL[0]
        s.c[pod & (abs(abs(Y) - .19) < .022) & (abs(x - .55) < .15)] = METAL[0]
        s.tone(np.clip(.8 - abs(Y - .03) * 5, 0, 1), METAL, .2, pod & (x > 1.27))
    s.c[letters(s, 'ALMOST AIR', W * .47, H / 2, round(24 / k)) & tube_] = SEAT[1]
    s.up = s.up + (pane | walk) * .5 - (seam | flap) * .6 if s.up is not None else s.up
    s.c[:] = np.clip(s.c, 0, 1) ** 1.18 * np.array((.62, .57, .59))          # white paint in the evening is not white
    return s


class Low(town.Town):
    """Your street, from a plane that lies on its side."""
    evening = 1.

    def more(self):
        super().more()
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', make, poses, P) for k, (make, poses) in CASTING.items() if k in ('pilot', 'you')}
        self.walkers = {k: cutouts.sprites(f'late_funeral_{k}', *late_funeral.CASTING[k], P) for k in ('vicar', 'gran', 'uncle', 'niece')}

    def build(self):
        self.street()
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., pixel=P: slab(n, s, (x, y, z), thick, turn, pixel=pixel)
        self.ship = bpy.data.objects.new('ship', None)
        bpy.context.scene.collection.objects.link(self.ship)
        o = put('ship', above(), 0, 0, -2.75, .16, pixel=P * .62)
        o.parent = self.ship
        self.disc = []
        for e in (-1, 1):
            q = put('disc', Front.blade_(), 1.50, .02, e * 1.0 - .37, .05, pixel=P)
            q.parent = self.ship
            self.disc.append((q, e))
        self.lines, r = [], np.random.default_rng(4)
        for X in (-13.0, -4.6, 6.8):
            rope = Skin(N(4.4), 34, 3)
            rope.a = abs(rope.y - 28 * (1 - (2 * rope.x / rope.w - 1) ** 2)) < 1
            rope.c[:] = pal('5a4a3a')[0]
            put('rope', rope, X, .72, 3.40, .01)
            for i in range(5):
                u = .12 + .19 * i
                s = late_funeral.wash(('sheet', 'shirt', 'socks', 'dress', 'pants')[(i + int(X)) % 5], i * 3 + 1)
                pin = bpy.data.objects.new('pin', None)
                bpy.context.scene.collection.objects.link(pin)
                pin.location = (X - 2.2 + 4.4 * u, .72, 3.40 + 34 * P - 28 * P * (1 - (2 * u - 1) ** 2) - .02)
                c = put('wash', s, 0, 0, -s.h * P, .02)
                c.parent = pin
                self.lines.append((pin, X - 2.2 + 4.4 * u, i))
        nine = Skin(54, 60, 3)
        nine.tone(np.clip(.8 - nine.y / 90, 0, 1), pal('5a1410', '8a2a1c', 'b8462e'), .2)
        nine.c[letters(nine, '9', 27, 28, 44)] = pal('ffd27a')[0]
        nine.glow[letters(nine, '9', 27, 28, 44)] = 1.2
        put('nine', nine, 9.6, 1.30, 2.0, .05)
        put('steeple', town.church(), 14.5, 7.5, 0, .3, pixel=P * 1.5)
        self.who = {k: Actor(self, k, q, pixel=P) for k, q in {**self.cast, **{f'w_{k}': q for k, q in self.walkers.items()}}.items()}
        self.rims(warm=(1, .74, .42), cold=(.62, .70, 1), face=34)
        self.lamp('noon', (-9, -6, 6), (-9, 1, 2), 2.2, 520, (1, .84, .58))
        self.leaf_ = self.scraps('leaf_', 90, (.80, .44, .18), (0, .6, .2), (1.4, .3, .1), ((1.6, .5, .8), (2.4, -.2, 2.0)), big=2, g=1.0, drag=1.8, seed=3)

    # ---- 6 ----
    def between(self, t):
        """Sideways, it fits."""
        h = step(t)
        X = -9.6 + 5.7 * t
        for a in self.who.values():
            a.hide()
        self.view(X)
        self.sky_.location.x = 1 + .75 * X                         # the sky is wide, but not that wide
        self.life(t, 1.2, at=(X, 1.2))
        z = 2.95 + .16 * math.sin(t * 2.7)
        tip = 3.0 * math.sin(t * 3.3)
        self.ship.location, self.ship.rotation_euler = (X, -.35, z), (0, math.radians(tip), 0)
        for o, e in self.disc:
            c = math.cos(t * 41 + e)
            o.scale = (1, 1, c if abs(c) > .1 else .1)
            o.location.z = e * 1.0 - .37 * o.scale.z
        top = (X + .03 + 2.72 * math.sin(math.radians(tip)), z + 2.70)
        self.who['pilot'].show(f'chew{2 + int(h * 4) % 2}', top[0], top[1] - HARD, -.40, roll=tip)
        for pin, x, i in self.lines:                           # the washing gets out of the way
            d = X - x
            pin.rotation_euler = (math.radians(-64 * math.exp(-((d - .4) / 1.3) ** 2) + 5 * math.sin(t * 6 + i)), 0, math.radians(10 * math.sin(t * 9 + i) * math.exp(-(d / 2) ** 2)))
        for i, (k, x) in enumerate((('w_vicar', -7.9), ('w_uncle', -3.0), ('w_gran', 2.6), ('w_niece', 8.6))):
            q = 'watch' if k in ('w_vicar', 'w_uncle', 'w_niece') else 'turn'
            self.who[k].show(q, x, .14, 1.40, X < x)
        self.leaf_(max(0, t - .2), (X - 2.6, 0, 0))
        self.lamps['noon'][0].location.x = X - 1
        self.follow(top[0], -.4, top[1] - .5)
        p = SM(t / 4)
        self.look((X + .55 - .7 * p, -7.6, 1.9 + .5 * p), (X + .60 - .7 * p, .4, 3.05), 35 + 3 * p, 5.6, roll=5 * math.sin(t * 2.3), focus=7.3, shake=.014, t=t)


import late_funeral

# ---------- who does what, and when ----------
_act = lambda who, *beats: Act(CASTING[who][1], *beats)
POINT = {k: _act(k, (0, 'busy0'), (.01, 'back' if x > -.24 else 'ahead', 5)) for k, (x, _) in {**NEAR, **FAR}.items() if k != 'you'}
DO = {
    'fly': dict(host=_act('host', (0, 'fly_')), you=_act('you', (0, 'grip'), (.55, 'hear', 4), (1.25, 'grip', 3), (2.6, 'left', 5)), all=None),
    'game': dict(host=_act('host', (0, 'wait'), (1.35, 'point', 4)), you=_act('you', (0, 'left'), (.65, 'right', 5), (1.35, 'hear', 4), (1.85, 'me', 4), (2.45, 'game_', 5), (4.02, 'grip', 4))),
    'empty': _act('pilot', (0, 'hum0'), (2.7, 'hum1', 6), (3.35, 'break_', 6)),
    'break_': dict(you=_act('you', (0, 'glass_')), pilot=_act('pilot', (0, 'chew0'), (.6, 'chew1', 4), (1.1, 'chew0', 4), (1.55, 'time', 6), (2.70, 'four_', 6), (4.0, 'bite0', 5), (4.35, 'bite1', 3), (4.7, 'chew3', 4))),
    'hello': dict(pilot=_act('pilot', (0, 'in0'), (.70, 'in1', 5), (1.45, 'dust0', 4), (1.65, 'dust1', 3), (1.85, 'dust0', 3), (2.05, 'dust1', 3), (2.55, 'hello_', 5), (3.60, 'tick0', 5), (3.85, 'tick1', 3), (4.7, 'fly', 7)),
                  you=_act('you', (0, 'cover'), (.55, 'gape', 5), (3.95, 'cover', 3), (4.55, 'gape', 5), (5.1, 'melt', 8))),
    'again': dict(host=_act('host', (0, 'fly_'), (2.65, 'point', 4)), you=_act('you', (0, 'ear'), (1.3, 'hear', 5), (2.75, 'left', 3), (3.3, 'no', 5)))}

T, SHOTS = [0], []                                              # each shot and how long it lasts
for _long, _place, _what in ((4.0, Plane, 'fly'), (4.3, Plane, 'game'), (5.0, Front, 'empty'), (5.2, Wing, 'break_'), (2.5, Front, 'grab'), (4.2, Low, 'between'), (4.0, Front, 'ticket'), (2.4, Front, 'runway'), (6.6, Plane, 'hello'), (5.2, Wing, 'lunch'), (4.4, Plane, 'again')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), _place, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])
SHOTS = PACE.shots(SHOTS)

say = lambda shot, t, *a, **k: voice.say(AT[shot] + t, *a, **k)
LINES = PACE.lines([
    say('fly', .12, 'fly', 'CAN ANYBODY|FLY A PLANE?', .20, 'near'),
    say('game', 2.45, 'game', "I'VE PLAYED|THE GAME.", .20, 'near'),
    say('empty', 3.55, 'break', "I'M ON MY BREAK.", .20, 'glass'),
    say('break_', .10, 'falling', "WE'RE FALLING!", .20, 'glass', db=3),
    say('break_', 2.85, 'four', 'FOUR|MORE MINUTES.', .20, 'near'),
    say('ticket', .25, 'thirteen', 'LANDING|NUMBER THIRTEEN.', .20, 'near'),
    say('runway', .55, 'please', 'PLEASE!', .20, 'near', db=1),
    say('hello', 2.60, 'afternoon', 'GOOD AFTERNOON!', .20, 'near'),
    say('lunch', 2.55, 'turn_a', 'OUR TURN.', .20, 'near'),
    say('lunch', 2.63, 'turn_b', '', .20, 'near', pan=.35),
    say('again', .20, 'fly2', 'CAN ANYBODY|FLY A PLANE?', .20, 'near')])
NAMES = {q['name']: i for i, q in enumerate(LINES)}
ROOMS = {'Plane': 'cabin', 'Front': 'cabin', 'Wing': 'field', 'Low': 'street'}


def cues():
    """Every sound and the moment it belongs to. The engines are always there, until they are not."""
    from soundtrack import bed, cue
    at = lambda shot, t, name, *a, **k: cue(AT[shot] + t, name, *a, **k)
    b = lambda name, a, e, level: bed(AT[a], AT[e] if e else T[-1], name, level)
    out = [b('plane_in', 'fly', 'break_', -40), b('wind', 'break_', 'grab', -38), b('plane_in', 'grab', 'between', -38), b('prop_1', 'between', 'ticket', -36), b('plane_in', 'ticket', 'hello', -38), bed(AT['hello'], AT['hello'] + 4.0, 'plane_in', -38), bed(AT['hello'] + 4.0, AT['lunch'], 'plane_in', -47),
           bed(AT['lunch'], AT['lunch'] + .40, 'prop_1', -34), bed(AT['lunch'] + .4, T[-1], 'e_wind', -46)]
    # a question, and the cups leave
    out += [at('fly', .02, 'chime_1', 'foley', -5, anchor='start', cut=1.0, fade_out=.4, label='seat belt sign'), at('fly', 1.05, 'rattle_1', 'foley', -5, cut=1.1, fade_out=.3, label='cups slide'), at('fly', 1.55, 'e_creak', 'foley', -4, cut=.9, label='the plane tips over'),
            at('fly', 2.55, 'e_tile_1', 'foley', -6, with_=[cue(.07, 'e_tile_3', 'foley', -8), cue(.13, 'e_tile_5', 'foley', -9)], label='air masks drop')]
    # everybody looks at you
    out += [at('game', 1.38, 'cloth_1', 'foley', -2, label='everybody turns round'), at('game', 4.05, 'rattle_1', 'foley', -9, cut=.5, fade_out=.1, label='cups')]
    # nobody there
    out += [at('empty', .06, 'latch_2', 'foley', -3, cut=.3, label='the cockpit door'), at('empty', .35, 'creak_1', 'foley', -7, cut=.6, label='the door swings'), at('empty', 2.50, 'whoosh_2', 'whoosh', -9, label='you look out')]
    # his break
    out += [at('break_', 1.62, 'cloth_1', 'foley', -9, cut=.3, label='he lifts his arm'), at('break_', 4.20, 'bite_1', 'foley', 1, label='he bites'), at('break_', 4.72, 'munch_1', 'foley', -7, cut=.45, fade_out=.1, label='he chews')]
    # you have played the game
    out += [at('grab', .70, 'e_slap', 'hit', -7, label='your hands on the stick'), at('grab', .80, 'flap_3', 'foley', -5, cut=.45, fade_out=.1, label='the card flies off'), at('grab', 1.02, 'rubber_1', 'foley', -4, cut=.4, label='you pull'), at('grab', 1.45, 'e_creak', 'foley', -2, cut=.9, label='everything goes sideways')]
    # between the houses
    out += [at('between', .02, 'flyby_1', 'vehicle', 2, anchor='start', cut=4.1, fade_in=.05, fade_out=.2, label='the plane goes through the street'), at('between', 1.35, 'e_flag', 'foley', -3, cut=.5, label='washing'), at('between', 3.05, 'e_flag', 'foley', -4, cut=.5, label='washing'), at('between', 2.1, 'e_leaves', 'foley', -6, cut=.7, label='leaves')]
    # take a number
    out += [at('ticket', .02, 'ding_1', 'foley', -3, cut=.9, fade_out=.3, label='the machine'), at('ticket', 1.72, 'receipt_1', 'foley', -4, anchor='start', cut=.45, fade_out=.05, label='your ticket'), at('ticket', 2.62, 'tear_1', 'paper', -4, cut=.35, label='you tear it off')]
    out += [at('runway', .04 + .42 * i, 'beep_1', 'foley', -9, anchor='start', cut=.16, pitch=3, fade_out=.02, label='alarm') for i in range(5)]
    # five minutes are over
    out += [at('hello', .06, 'beep_1', 'foley', -2, anchor='start', cut=.4, label='his watch'), at('hello', .72, 'cloth_1', 'foley', -5, cut=.4, label='in through the window'), at('hello', 1.38, 'body_1', 'hit', -7, label='he lands on his feet'), at('hello', 1.86, 'cloth_1', 'foley', -7, cut=.3, label='crumbs'),
            at('hello', 3.94, 'e_switch_1', 'hit', 1, label='one small lever'), at('hello', 4.55, 'fewclaps', 'foley', -3, anchor='start', cut=2.0, fade_out=.3, label='everybody claps')]
    # our turn
    out += [at('lunch', .30, 'chime_1', 'foley', -3, anchor='start', cut=1.1, fade_out=.5, label='ding'), at('lunch', .42, 'propstop_1', 'vehicle', 0, anchor='start', cut=1.5, fade_out=.3, label='both engines stop'), at('lunch', 1.92, 'hinge_1', 'foley', -4, cut=.5, label='a flap opens'), at('lunch', 2.30, 'hinge_1', 'foley', -6, cut=.4, pitch=2, label='the other flap')]
    # it is very quiet
    out += [at('again', 2.72, 'cloth_1', 'foley', -2, label='everybody turns round'), at('again', 3.40, 'e_creak', 'foley', -5, cut=.9, fade_out=.1, label='the nose goes down')]
    # what else you would hear if you stood there
    out += [at('fly', .75, 'cloth_1', 'foley', -9, label='she leans over'), at('fly', 3.2, 'plate_1', 'foley', -9, cut=.4, pan=.4, label='a cup lands'), at('game', .5, 'murmur', 'voice', -17, anchor='start', cut=3.4, fade_in=.3, fade_out=.5, label='the other rows'), at('game', 2.2, 'gulp_1', 'voice', -14, cut=.5, label='you swallow'),
            at('game', 3.0, 'rubber_1', 'foley', -12, label='your seat'), at('empty', 1.4, 'breath', 'voice', -11, anchor='start', cut=1.1, fade_out=.3, label='you hold your breath'), at('empty', 2.9, 'card_1', 'paper', -6, label='the card'), at('empty', 4.0, 'e_boom', 'hit', -9, label='nobody'),
            at('break_', .9, 'e_flag', 'foley', -8, cut=.8, label='his jacket in the wind'), at('break_', 2.5, 'crumple_1', 'paper', -10, cut=.5, label='sandwich paper'), at('break_', 3.4, 'e_flag', 'foley', -8, cut=.8, label='your coat in the wind'),
            at('grab', .15, 'body_2', 'hit', -4, label='you fall into the seat'), at('grab', 1.75, 'e_roar', 'hit', -9, cut=.7, fade_out=.2, label='the engines'), at('between', 1.0, 'whoosh_low', 'whoosh', 0, label='house left, house right'), at('between', 2.7, 'whoosh_4', 'whoosh', -4, label='washing'),
            at('ticket', .75, 'rattle_1', 'foley', -9, label='everything rattles'), at('ticket', 3.3, 'crumple_2', 'paper', -7, cut=.4, label='your number'), at('runway', .7, 'rattle_1', 'foley', -8, label='everything rattles'), at('runway', 1.95, 'e_roar', 'hit', -8, cut=.5, fade_out=.15, label='the ground comes'),
            at('hello', 2.7, 'latch_1', 'foley', -8, label='his lunch box'), at('hello', 5.4, 'cheer_2', 'voice', -14, anchor='start', cut=1.6, fade_in=.2, fade_out=.5, label='the rows behind'), at('lunch', 1.0, 'e_flag', 'foley', -9, cut=.8, label='two jackets'), at('lunch', 3.1, 'bite_1', 'foley', -8, label='lunch'), at('lunch', 3.6, 'munch_1', 'foley', -9, cut=.5, label='lunch'),
            at('again', 2.05, 'gulp_1', 'voice', -14, cut=.5, label='you swallow'), at('again', 3.9, 'rattle_1', 'foley', -7, label='the cups')]
    return PACE.cues(out)


def music():
    """The music of a plane that is waiting. It comes out of the ceiling, and it goes on whatever happens."""
    from music import tune
    s = lambda shot, t: AT[shot] + t
    return [tune(.02, s('empty', .10), 'lounge', -2, how='speaker', room='cabin'), tune(s('empty', .12), s('empty', 2.45), 'lounge', -5, at=8.4, how='far', end='cut', room='cabin'),
            tune(s('break_', .1), s('break_', 5.2), 'picnic', -5, end='cut', fade=(.4, .1), room='field'), tune(s('grab', .02), s('hello', .06), 'rupture', 1, end='cut', room='cabin'),
            tune(s('hello', 3.92), s('lunch', .42), 'lounge', -2, at=2.3, how='speaker', end='stop', room='cabin'), tune(s('again', .02), s('again', 3.36), 'lounge', -2, how='speaker', end='stop', room='cabin')]
