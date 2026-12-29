"""Late for your funeral: you walk past a church, fifty people in black turn round, and the coffin is empty. They are very polite."""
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
import townsfolk
import trees
import voice
from acting import Act, alive, arm, pose, sit, stand
from company import hand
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
BLACK = pal('0b0b11', '17161f', '262430', '3b3746', '5a5364')
WHITE = pal('b8b0a8', 'd8d2c8', 'f2ede2', 'ffffff')


# ---------- what they carry ----------
def book():
    """Open, held in one hand. The page says when."""
    s = Skin(26, 18, 3)
    x, y = s.x, s.y
    s.tone(np.clip(.6 - y / 40, 0, 1), pal('2a0c10', '4a161a', '7a2a28'), .3)
    page = (x > 1) & (x < 24) & (y > 1) & (y < 15)
    s.tone(np.clip(1 - abs(x - 12.5) / 40 - (abs(x - 12.5) < 1.2) * .5, 0, 1), pal('a89878', 'e0d2b0', 'fbf3da'), .2, page)
    s.c[page & (y % 3 == 0) & (abs(x - 12.5) > 2.5) & (x > 3) & (x < 22)] = pal('6a5c50')[0]
    s.c[(abs(x - 17) < 1) & (y > 13)] = pal('c8282a')[0]
    return s


def card(k=1):
    """YOUR FUNERAL. 3:05. k: how many times finer, for close by."""
    if k > 1:
        s = Skin(30 * k, 22 * k, 3)
        s.tone(np.clip(.9 + (s.blotch(20, 4) - .5) * .4 - s.y / s.h * .15, 0, 1), pal('b8a888', 'ddd0b0', 'f0e6cc', 'f8f0dc'), .3)
        d = np.minimum(np.minimum(s.x, s.w - 1 - s.x), np.minimum(s.y, s.h - 1 - s.y))
        s.c[(d > k - 1) & (d < 2 * k - 1) | (d == 2 * k + 1)] = pal('14121a')[0]
        s.c[letters(s, 'YOU', s.w / 2, s.h * .34, 8 * k)] = pal('14121a')[0]
        s.c[letters(s, '3:05', s.w / 2, s.h * .69, 9 * k)] = pal('b8242a')[0]
        return s
    s = Skin(30, 22, 3)
    s.c[:], s.glow[:] = pal('f6efdc')[0], .10
    s.c[(np.minimum(s.x, 29 - s.x) == 1) | (np.minimum(s.y, 21 - s.y) == 1)] = pal('14121a')[0]
    s.c[letters(s, 'YOU', 15, 7, 8)] = pal('14121a')[0]
    s.c[letters(s, '3:05', 15, 15, 9)] = pal('b8242a')[0]
    return s


def wreath():
    """Lilies and roses, and a ribbon."""
    s = Skin(44, 50, 3)
    x, y = s.x - 21.5, s.y - 21.5
    R, a = np.hypot(x, y), np.arctan2(y, x)
    ring = abs(R - 14.5 + 1.2 * np.sin(a * 11)) < 6
    tail = (abs(abs(x) - 4 - (y - 14) * .22) < 2.6) & (y > 12) & (y < 28)
    s.a = ring | tail
    s.tone(np.clip(.5 + (s.blotch(4, 3) - .5), 0, 1), pal('10261a', '1e4a2c', '3a7444', '6aa468'), .5, ring)
    r = np.random.default_rng(2)
    for i in range(15):
        t = i / 15 * 6.283 + .1
        q = np.hypot(x - math.cos(t) * 14.5, y - math.sin(t) * 14.5)
        s.c[q < 3.6] = pal('fff6ea', 'e88a92', 'f6d8c8')[i % 3]
        s.c[q < 1.2] = pal('f0b84a')[0]
        s.c[(q < 3.6) & (q > 2.8) & (r.random(q.shape) < .5)] *= .75
    s.c[tail] = pal('6a2a7a')[0]
    s.c[tail & ((s.x + s.y) % 4 == 0)] = pal('9a5aa8')[0]
    return s


def slice_():
    """Funeral cake. It is very good."""
    s = Skin(24, 18, 3)
    x, y = s.x, s.y
    plate = (abs(x - 11.5) < 11.5) & (y > 14) & (y < 17)
    bit = (x > 4) & (x < 20) & (y > 3 + (x - 4) * .12) & (y < 15)
    s.a = plate | bit | (np.hypot(x - 15, y - 2.5) < 2.4)
    s.c[plate] = WHITE[2]
    s.tone(np.clip(.8 - (y - 3) / 20, 0, 1), pal('2a140c', '4a2616', '6e3e22'), .3, bit)
    s.c[bit & ((y < 6 + (x - 4) * .12) | (y == 10))] = pal('f8ecdc')[0]
    s.c[np.hypot(x - 15, y - 2.5) < 2.4] = pal('c8202c')[0]
    return s


def pillow():
    s = Skin(34, 20, 3)
    s.a = (abs(s.x - 16.5) / 17) ** 3 + (abs(s.y - 9.5) / 10) ** 3 < 1
    s.tone(np.clip(.8 - s.y / 34 - .25 * (abs(s.x - 16.5) < 2) * (abs(s.y - 8) < 3), 0, 1), pal('8a7a92', 'b8aabc', 'e2d8e0', 'fff8f4'), .4)
    return s


def flask():
    """The driver needs a cup of tea."""
    s = Skin(14, 14, 3)
    x, y = s.x, s.y
    s.a = (x < 9) & (y > 3) | (np.hypot(x - 9, y - 8) < 4.2) & (np.hypot(x - 9, y - 8) > 2.2) & (x > 8) | (abs(x - 4 - np.sin(y)) < .8) & (y < 3)
    s.tone(np.clip(.8 - x / 16, 0, 1), WHITE, .3)
    s.c[(y > 7) & (y < 10) & (x < 9)] = pal('2a6a8a')[0]
    return s


FRIENDS = 'grandpa', 'punk', 'nurse', 'baker', 'student', 'postie'      # from the town, in black
THINGS = {'vicar': (('book', book),), 'girl': (('card', card), ('cake', slice_)), 'gran': (('wreath', wreath),), 'tall': (('pillow', pillow),), 'you': (('cake', slice_), ('card', card)), 'lady': (('cake', slice_), ('wreath', wreath)), 'uncle': (('cake', slice_),), 'cousin': (('cake', slice_),), 'niece': (('cake', slice_),), 'driver': (('tea', flask),), **{f'm_{k}': (('cake', slice_),) for k in FRIENDS}}
SUIT = S(top='suit', coat=BLACK, shirt=WHITE, trousers=pal('0b0b11', '15141c', '24222c', '383442'), shoes=pal('08080c', '16151c', '2e2b36', '6a6474'), smart=True)
PEOPLE = {
    'you': S(), **{f'm_{k}': townsfolk.mourning(k) for k in FRIENDS},
    'vicar': {**SUIT, **S(skin='fair', shirt=pal('e8e4da', 'f8f4ea', 'ffffff'), skirt=.95, hair=town.GREY_, locks=folk.bald, glasses=True, age=1, seed=41, body=S(tall=1.10, wide=.92, limb=.90, belly=.5))},
    'girl': S(skin='warm', top='plain', coat=pal('101018', '1c1b27', '2e2b3a', '474252', '6a6276'), shirt=pal('d8d2c4', 'f0ebde', 'ffffff'), hair=pal('2a1008', '54240e', '8a441a', 'be6e2e', 'eaa65a'), locks=folk.bob, skirt=.42, trousers=pal('b0a8a0', 'd2ccc2', 'eee9de', 'ffffff'), smart=True,
              shoes=pal('0b0b10', '1c1a22', '3a3640', '7a7480'), seed=43, head=1.40, body=S(tall=.70, limb=.92)),
    'gran': {**WHO['gran'], 'coat': pal('15101e', '241b33', '382c4c', '554566', '7a6888')},
    'tall': {**SUIT, **S(skin='deep', hair=town.BLACK_, locks=folk.swept, moustache=True, seed=45, body=S(tall=1.12, wide=.92, limb=.90, chest=.5))},
    'lady': S(skin='fair', top='coat', coat=BLACK, shirt=pal('3a0c18', '6a1a2c', 'a03a48'), hair=pal('3a0a0a', '6a1814', 'a43420', 'd8623a', 'f6a070'), locks=folk.long_hair, skirt=.70, trousers=pal('0b0b11', '15141c', '24222c', '383442'), shoes=SUIT['shoes'], smart=True, made_up=True, seed=47,
              hat=S(kind='bowler', colors=BLACK), body=S(wide=.94, chest=.7)),
    'uncle': {**SUIT, **S(skin='warm', hair=pal('2d1608', '5a2c10', '8a4a1c', 'b8702e', 'e0a050'), locks=folk.swept, beard=True, seed=49, hat=S(kind='bowler', colors=BLACK), body=S(tall=.96, wide=1.24, belly=1.2, limb=1.12))},
    'cousin': {**SUIT, **S(top='knit', skin='deep', shirt=pal('3a3644', '565060', '7a7484'), hair=town.BLACK_, locks=folk.curly, glasses=True, seed=51, body=S(tall=1.04, limb=.86, wide=.90))},
    'niece': {**SUIT, **S(top='knit', skin='warm', shirt=pal('5a5668', '7e788a', 'aaa4b0'), hair=pal('c8a860', 'dcc07c', 'eed89c', 'fbeebf', 'fffbe4'), locks=folk.ponytail, skirt=.50, seed=53, body=S(tall=.98, limb=.9))},
    'driver': S(skin='fair', top='coat', coat=pal('1c2a14', '304620', '4c6a30', '74944c', 'a8c078'), shirt=pal('7a1a14', 'b03424', 'e0664a'), trousers=pal('141b33', '22305a', '35498a', '5470b4', '89a3d6'), hair=pal('3a1c0c', '64341a', '965628', 'c8843e', 'eebc78'), locks=folk.tousled, moustache=True, seed=55,
                hat=S(kind='beanie', colors=pal('5a1410', '8c241c', 'bc4430', 'e07050')), body=S(wide=1.12, belly=.8))}


def person(k):
    def make():
        return townsfolk.body(PEOPLE[k])(name=k, **PEOPLE[k], far=True, things={n: slab(f'{k}_{n}', f(), (0, 0, 0), .012, pixel=.0105) for n, f in THINGS.get(k, ())})
    return cutouts.known(make, PEOPLE[k], THINGS.get(k, ()))


# ---------- how they stand, turn, walk in step ----------
each = lambda name, p, face, much=1.: folk.talk(name, p, face, TALK, much)
cycle = lambda name, n, make, face: {f'{name}{i}': (make(i / n), face) for i in range(n)}
FOLDED = S(L=arm(20, 4, 58, 40, 30), R=arm(18, 4, 62, 42, 30), lc=.5, rc=.5)       # hands in front, one over the other
WATCH = S(L=arm(52, 16, 100, 52, 40), R=arm(16, 8, 34, 14, 20), lc='fist', rc='rest')
CARRY = S(L=arm(76, 26, 128, 10, 0), R=arm(8, 8, 40, 10), lc=.35, rc='rest')         # one hand up at the coffin on the shoulder
at_ = lambda n, side, spot, yaw, tilt=0: {n: (side, spot, tilt - yaw if n in ('pillow',) else -yaw, 0)}
inbook = lambda yaw: {'book': ('L', (.0, -.05, .015), -yaw, 0)}
under = lambda yaw: {'book': ('R', (.0, -.05, .015), -yaw, 0)}
READ = lambda yaw: S(L=arm(22, 8, 72, 24, -60), lc=.3, held=inbook(yaw))

YOU = {
    **cycle('walk', 10, lambda ph: pose(folk.walk(ph), yaw=76), F('calm')),
    'stop': (stand(1, yaw=54, look=26, twist=6), F('confused')),
    **each('what', stand(-1, yaw=30, look=20, tilt=7, nod=-3, side=2, L=arm(20, 40, 76, -52, -60), R=arm(14, 36, 70, -48, -60), lc=.1, rc=.1), F('nervous', 'smile')),
    'read': (stand(1, yaw=24, nod=22, lean=5, R=arm(16, 6, 78, 26, 0), rc='pinch', held={'card': ('R', (0, -.03, -.03), -24, 0)}), F('confused')),
    'cold': (stand(-1, yaw=20, look=10, lean=-6, shrug=.02, nod=-2, R=arm(8, 8, 70, 20, 0), rc='pinch', held={'card': ('R', (0, -.03, -.03), -20, 0)}), F('shock', 'press')),
    **each('alive', S(yaw=36, lean=12, nod=-6, hips=.675, sway=(.01, -.03), arms={'L': arm(38, 34, 96, -30, -40), 'R': arm(44, 30, 92, -26, -40)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.13, -.12, 0), 'R': (-.11, .12, 0)}, toes={'R': -10}), F('panic')),
    'back0': (S(yaw=40, look=14, lean=-9, hips=.665, sway=(0, .05), arms={'L': arm(46, 26, 84, 0, 60), 'R': arm(40, 26, 88, 0, 60)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.10, -.12, 0), 'R': (-.10, .20, .02)}, toes={'R': -24}), F('scared')),
    'back1': (S(yaw=40, look=14, lean=-11, hips=.655, sway=(0, .09), arms={'L': arm(52, 28, 80, 0, 60), 'R': arm(46, 28, 84, 0, 60)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.10, .14, .02), 'R': (-.10, .22, 0)}, toes={'L': -16}), F('terror', 'press')),
    # she has just given you her card, so it is in your hand until you step back and drop it
    **each('dead', S(yaw=36, lean=12, nod=-6, hips=.675, sway=(.01, -.03), arms={'L': arm(38, 34, 96, -30, -40), 'R': arm(40, 18, 92, 0, 10)}, curl={'L': 'spread', 'R': 'pinch'}, feet={'L': (.13, -.12, 0), 'R': (-.11, .12, 0)}, toes={'R': -10},
                     held={'card': ('R', (0, -.03, -.03), -36, 0)}), F('panic')),
    'off0': (S(yaw=40, look=14, lean=-9, hips=.665, sway=(0, .05), arms={'L': arm(46, 26, 84, 0, 60), 'R': arm(20, 14, 74, 14, 0)}, curl={'L': 'spread', 'R': 'pinch'}, feet={'L': (.10, -.12, 0), 'R': (-.10, .20, .02)}, toes={'R': -24}, held={'card': ('R', (0, -.03, -.03), -40, 0)}), F('scared')),
    'off1': (S(yaw=40, look=14, lean=-11, hips=.655, sway=(0, .09), arms={'L': arm(52, 28, 80, 0, 60), 'R': arm(26, 16, 70, 14, 0)}, curl={'L': 'spread', 'R': 'pinch'}, feet={'L': (.10, .14, .02), 'R': (-.10, .22, 0)}, toes={'L': -16}, held={'card': ('R', (0, -.03, -.03), -40, 0)}), F('terror', 'press')),
    **cycle('run', 8, lambda ph: pose(folk.run(ph), yaw=80), F('panic', 'grit')),
    **cycle('flee', 8, lambda ph: pose(folk.run(ph), yaw=72, look=-74, twist=-12, nod=-2), F('terror')),              # looks behind
    'jump': (S(yaw=76, lean=20, nod=-14, hips=.73, arms={'L': arm(100, 34, 26, 0, 60), 'R': arm(-50, 30, 40, 0, 0)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.08, -.34, .22), 'R': (-.06, .36, .24)}, toes={'L': 14, 'R': -56}, cloth=(.11, .02), hair=(.06, 0)), F('terror')),
    'round0': (stand(1, yaw=-40, look=-30, twist=-14, lean=4, shrug=.02, L=arm(30, 24, 74, 4, 40), R=arm(34, 24, 78, 4, 40), lc='spread', rc='spread'), F('panic')),
    'round1': (stand(-1, yaw=46, look=30, twist=14, lean=4, shrug=.02, L=arm(34, 24, 78, 4, 40), R=arm(30, 24, 74, 4, 40), lc='spread', rc='spread'), F('panic')),
    'small': (stand(1, yaw=4, lean=10, nod=10, hips=.655, shrug=.05, L=arm(40, 2, 126, 40, 30), R=arm(40, 2, 126, 40, 30), lc='fist', rc='fist'), F('terror', 'press')),
    'yank': (S(yaw=-40, look=20, lean=-24, twist=12, nod=-10, hips=.63, arms={'L': arm(84, 50, 14, -10, 40), 'R': arm(96, 10, 8, 0, 60)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.12, -.30, .10), 'R': (-.10, -.12, 0)}, toes={'L': 30, 'R': 10}, cloth=(-.10, .02), hair=(.05, 0)), F('shock', 'scream')),
    'fly': (S(yaw=-36, look=24, lean=-20, twist=14, nod=-8, hips=.66, arms={'L': arm(108, 44, 18, -10, 40), 'R': arm(74, 34, 26, 0, 60)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.13, -.34, .20), 'R': (-.10, .04, .13)}, toes={'L': 36, 'R': -30}, cloth=(-.13, .04), hair=(.07, .03)), F('terror', 'scream')),
    'land': (S(yaw=-32, look=12, lean=14, twist=-4, nod=-4, hips=.56, arms={'L': arm(58, 52, 30, -10, 30), 'R': arm(44, 60, 28, -10, 40)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.15, -.25, 0), 'R': (-.13, .16, 0)}, toes={'R': -24}, cloth=(.07, -.05), hair=(-.05, 0)), F('shock', 'grit')),
    'low': (S(yaw=-20, look=-22, lean=6, twist=8, nod=-8, tilt=4, hips=.61, arms={'L': arm(30, 40, 60, 0, 30), 'R': arm(26, 46, 56, 0, 40)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.14, -.14, 0), 'R': (-.14, .10, 0)}, toes={'R': -8}), F('terror', 'press')),
    'shake': (stand(-1, yaw=30, lean=6, shrug=.035, nod=4, L=arm(26, 14, 92, 34, 20), R=arm(26, 14, 96, 34, 20), lc='fist', rc='fist'), F('shock', 'press')),
    **{f'hand{i}': (stand(1, yaw=60, look=0, nod=2, lean=4, L=arm(4, 10, 30, 14, 10), R=arm(40 + 9 * i, 6, 44 + 10 * i, 14, 0), rc=.45), F('confused', 'smile')) for i in (0, 1)},
    'reach': (stand(-1, yaw=22, nod=12, tilt=5, L=arm(36, 8, 88, 26, -60), R=arm(6, 8, 26, 14), lc='spread'), F('confused')),
    'cake': (stand(-1, yaw=22, nod=16, tilt=5, L=arm(36, 8, 88, 26, -60), R=arm(6, 8, 26, 14), lc=.3, held={'cake': ('L', (0, -.05, .0), -22, 0)}), F('confused')),
    'cake2': (stand(-1, yaw=22, look=20, nod=-4, tilt=5, L=arm(36, 8, 88, 26, -60), R=arm(6, 8, 26, 14), lc=.3, held={'cake': ('L', (0, -.05, .0), -22, 0)}), F('confused', 'smile'))}

VICAR = {
    'pray': (stand(1, yaw=-168, nod=14, **READ(-168)), F('calm')),
    **each('late', stand(1, yaw=-36, tilt=6, nod=2, **READ(-36), R=arm(20, 34, 84, -46, -40), rc=.1), F('kind')),
    'wait': (stand(1, yaw=-36, tilt=3, **READ(-36), R=arm(18, 5, 60, 40, 30), rc=.5), F('kind')),
    'swap': (stand(-1, yaw=-34, nod=14, L=arm(24, 6, 74, 26, -20), R=arm(24, 6, 76, 28, -40), lc=.3, rc=.3, held=under(-34)), F('kind')),      # the book goes into the other hand
    'watch': (stand(-1, yaw=-30, nod=18, lean=4, **WATCH, held=under(-30)), F('strict')),
    **each('notyet', stand(-1, yaw=-32, nod=-2, tilt=-7, side=3, **WATCH, held=under(-32)), F('kind'), .8),
    'step': (S(yaw=-60, lean=8, nod=0, hips=.67, arms={'L': arm(10, 8, 34, 14, 10), 'R': arm(-12, 8, 30, 14, 10)}, curl={'L': 'rest', 'R': .3}, feet={'L': (.08, -.22, .0), 'R': (-.08, .16, 0)}, toes={'R': -26}, held=under(-60)), F('kind')),
    **cycle('run', 8, lambda ph: pose(folk.run(ph, .28, 6), yaw=78, nod=0, L=arm(40, 6, 88, 24, -60), lc=.3, held=inbook(78)), F('kind')),
    **each('ohwell', stand(1, yaw=-40, nod=10, tilt=10, slope=6, shrug=-.02, **READ(-40), R=arm(10, 30, 60, -46, -50), rc=.1), F('sad'), .8),
    **{f'hand{i}': (stand(-1, yaw=-60, nod=4, lean=5, L=arm(10, 8, 48, 30, 20), R=arm(40 + 9 * i, 6, 44 + 10 * i, 14, 0), lc=.3, rc=.45, held=inbook(-60)), F('kind')) for i in (0, 1)},
    'close': (stand(1, yaw=-30, nod=16, L=arm(34, 6, 88, 34, 0), R=arm(34, 6, 92, 38, 0), lc=.2, rc=.2, held=inbook(-30)), F('calm'))}

given = lambda yaw, side='R': {'card': (side, (0, -.04, .02), -yaw, 0)}
GIRL = {
    'stand': (stand(1, yaw=-150, nod=10, **FOLDED), F('calm')),
    'gave': (stand(1, yaw=-34, nod=-8, **FOLDED), F('bored')),                 # her card is with you now
    'turn': (stand(1, yaw=-34, nod=-8, R=arm(22, 6, 76, 24, 0), L=arm(18, 6, 74, 24, 0), lc='pinch', rc='pinch', held=given(-34)), F('bored')),
    **each('funeral', stand(1, yaw=-28, nod=12, R=arm(24, 6, 78, 24, 0), L=arm(20, 6, 76, 24, 0), lc='pinch', rc='pinch', held=given(-28)), F('bored')),
    'give': (stand(-1, yaw=-62, lean=12, nod=-14, R=arm(88, 6, 8, 6, 0), L=arm(-4, 10, 20, 12), rc='pinch', held={'cake': ('R', (0, -.05, .0), 62, 0)}), F('kind')),
    **cycle('run', 8, lambda ph: pose(folk.run(ph, .24, 10), yaw=78, nod=-8), F('happy')),
    **each('cut', S(yaw=-30, lean=10, nod=-14, hips=.68, arms={'L': arm(4, 34, 30, -20), 'R': arm(8, 34, 34, -20)}, curl={'L': 'fist', 'R': 'fist'}, feet={'L': (.11, -.05, 0), 'R': (-.11, .05, 0)}), F('angry')),
    'grab': (S(yaw=-84, lean=26, nod=-10, hips=.66, arms={'L': arm(86, 8, 6, 10, 40), 'R': arm(92, 6, 8, 10, 40)}, curl={'L': .9, 'R': .9}, feet={'L': (.10, -.28, 0), 'R': (-.08, .16, 0)}, toes={'R': -24}), F('scared', 'grit')),
    'pull': (S(yaw=70, look=-40, lean=30, nod=2, hips=.60, twist=-16, arms={'L': arm(-44, 14, 14, 10), 'R': arm(-52, 14, 10, 10)}, curl={'L': .95, 'R': .95}, feet={'L': (.10, -.34, .04), 'R': (-.08, .26, 0)}, toes={'L': 18, 'R': -34}, cloth=(.06, 0), hair=(.05, 0)), F('effort')),
    'tug': (S(yaw=66, look=-34, lean=12, nod=4, hips=.60, twist=-14, arms={'L': arm(-40, 16, 26, 10), 'R': arm(-48, 16, 22, 10)}, curl={'L': .95, 'R': .95}, feet={'L': (.10, -.14, 0), 'R': (-.08, .24, 0)}, toes={'R': -20}, cloth=(-.05, 0), hair=(-.05, 0)), F('effort', 'grit')),
    'phew': (S(yaw=-24, lean=20, nod=-10, hips=.65, arms={'L': arm(26, 20, 26, 10), 'R': arm(22, 20, 26, 10)}, curl={'L': 'rest', 'R': 'rest'}, feet={'L': (.11, -.05, 0), 'R': (-.11, .06, 0)}), F('shock', 'oo')),
    'given': (stand(-1, yaw=-62, lean=12, nod=-14, R=arm(88, 6, 8, 6, 0), L=arm(-4, 10, 20, 12), rc='spread'), F('kind')),
    'take0': (stand(-1, yaw=118, lean=10, nod=-8, R=arm(92, 4, 8, 4, 0), L=arm(4, 10, 24, 12), rc='pinch'), F('kind')),                 # up to the cake
    'take1': (stand(-1, yaw=118, lean=10, nod=-8, R=arm(92, 4, 8, 4, 0), L=arm(4, 10, 24, 12), rc='pinch', held={'cake': ('R', (0, -.05, .0), -118, 0)}), F('kind')),
    'eat0': (stand(1, yaw=24, look=8, nod=8, L=arm(36, 8, 96, 26, -60), R=arm(52, 10, 128, 30, 20), lc=.3, rc='pinch', held={'cake': ('L', (0, -.05, .0), -24, 0)}), F('bored', 'oo')),
    'eat1': (stand(1, yaw=24, look=8, nod=2, tilt=3, L=arm(36, 8, 96, 26, -60), R=arm(38, 10, 100, 26, 20), lc=.3, rc='pinch', held={'cake': ('L', (0, -.05, .0), -24, 0)}), F('happy', 'press'))}

arms_full = lambda yaw: {'wreath': ('LR', (0, -.10, -.14), -yaw, 0)}
HUG = S(L=arm(14, 12, 66, 34, 20), R=arm(14, 12, 66, 34, 20), lc=.4, rc=.4)
GRAN = {
    'stand': (stand(1, yaw=-160, nod=12, **HUG, held=arms_full(-160)), F('calm')),
    'turn': (stand(1, yaw=-40, nod=0, tilt=6, **HUG, held=arms_full(-40)), F('kind')),
    **cycle('run', 8, lambda ph: pose(folk.run(ph, .24, 8), yaw=78, nod=-4, **HUG, held=arms_full(78)), F('happy', 'smile')),
    'pack': (stand(-1, yaw=30, lean=26, nod=8, hips=.66, L=arm(46, 10, 30, 14, 20), R=arm(52, 10, 34, 14, 20), lc=.4, rc=.4, held=arms_full(30)), F('calm')),
    'pat': (stand(1, yaw=-66, lean=8, nod=-4, tilt=6, L=arm(74, 12, 40, 14, 60), R=arm(4, 8, 24, 12), lc=.1), F('kind'))}
GRAN.update({f'shout{i}{m}': (pose(folk.run(i / 8, .24, 8), yaw=70, look=10, nod=-8, **HUG, held=arms_full(70)), F('happy', m)) for i in range(8) for m in ('ah', 'ee')})

TALL = {
    'stand': (stand(-1, yaw=-160, nod=10, **FOLDED), F('calm')), 'turn': (stand(-1, yaw=-46, **FOLDED), F('kind')),
    **cycle('carry', 8, lambda ph: pose(folk.run(ph, .28, 4), yaw=78, nod=2, **CARRY), F('effort', 'press')),
    **{f'ride{i}': (sit(yaw=66, lean=-14 + 8 * i, nod=-6, L=arm(70, 30, 50, -10, 40), R=arm(24, 20, 30, 0, 60), lc='spread', rc='rest', l=(.12, -.46, .30), r=(-.10, -.42, .28), hair=(.05, 0), cloth=(.04, 0)), F('happy')) for i in (0, 1)},
    **each('comfy', sit(yaw=50, lean=-8, nod=-2, tilt=8, L=arm(12, 26, 34, 6, 70), R=arm(48, 34, 84, -40, -30), lc=.05, rc=.1, l=(.12, -.46, .30), r=(-.10, -.42, .28), hair=(.05, 0), cloth=(.04, 0)), F('happy'))}

MOURN = {
    'stand': (stand(1, yaw=-164, nod=12, **FOLDED), F('calm')), 'stand2': (stand(-1, yaw=-150, nod=16, tilt=5, **FOLDED), F('calm')),
    'half': (stand(1, yaw=-104, look=30, nod=4, **FOLDED), F('blank')),
    'turn': (stand(1, yaw=-44, look=0, nod=2, **FOLDED), F('blank')), 'smile': (stand(1, yaw=-44, look=0, nod=0, tilt=9, **FOLDED), F('wrong')),
    'step': (S(yaw=-58, lean=9, nod=0, hips=.67, arms={'L': arm(14, 8, 30, 14, 10), 'R': arm(-16, 8, 26, 14, 10)}, curl={'L': 'rest', 'R': 'rest'}, feet={'L': (.08, -.22, .0), 'R': (-.08, .16, 0)}, toes={'R': -26}), F('wrong')),
    **cycle('run', 8, lambda ph: pose(folk.run(ph, .30, 5), yaw=78, nod=2, look=0), F('kind')),
    **cycle('carry', 8, lambda ph: pose(folk.run(ph, .30, 4), yaw=78, nod=2, look=0, **CARRY), F('kind')),
    'ring': (stand(1, yaw=-20, lean=8, nod=6, **FOLDED), F('wrong')), 'ring2': (stand(-1, yaw=24, lean=8, nod=6, tilt=8, **FOLDED), F('wrong')),
    'watch': (stand(-1, yaw=-20, nod=22, lean=4, **WATCH), F('strict')),
    'sad': (stand(1, yaw=-20, nod=14, tilt=8, slope=5, L=arm(4, 8, 14, 10), R=arm(4, 8, 14, 10)), F('sad')),
    'eat': (stand(1, yaw=20, nod=8, L=arm(36, 8, 92, 26, -60), R=arm(50, 10, 124, 30, 20), lc=.3, rc='pinch', held={'cake': ('L', (0, -.05, .0), -20, 0)}), F('happy', 'press')),
    'eat_sad': (stand(1, yaw=4, nod=16, tilt=7, slope=4, L=arm(32, 8, 84, 26, -60), R=arm(6, 8, 20, 12), lc=.3, held={'cake': ('L', (0, -.05, .0), -4, 0)}), F('sad'))}      # with cake, it is easier

tea = lambda yaw: {'tea': ('LR', (0, -.04, .02), -yaw, 0)}
DRIVER = {
    'climb': (S(yaw=-150, lean=10, nod=10, hips=.62, arms={'L': arm(140, 14, 30), 'R': arm(60, 20, 50)}, curl={'L': .9, 'R': .6}, feet={'L': (.10, -.04, .0), 'R': (-.10, -.16, .30)}), F('shock')),
    'pale': (stand(-1, yaw=20, lean=8, nod=8, shrug=.03, L=arm(30, 6, 96, 40, 20), R=arm(64, 20, 134, 20, 20), lc='fist', rc=.1), F('shock', 'press')),
    **cycle('walk', 10, lambda ph: pose(folk.walk(ph, .13, 12), yaw=70, nod=16, shrug=.02), F('shock', 'press')),
    'sit': (sit(yaw=16, lean=20, nod=16, L=arm(28, 8, 84, 30, 20), R=arm(28, 8, 84, 30, 20), lc=.6, rc=.6, held=tea(16)), F('shock', 'press')),
    'up': (sit(yaw=16, look=20, lean=12, nod=-10, tilt=5, L=arm(28, 8, 84, 30, 20), R=arm(28, 8, 84, 30, 20), lc=.6, rc=.6, held=tea(16)), F('confused')),
    'oh': (sit(yaw=16, look=30, lean=-4, nod=-10, shrug=.03, L=arm(28, 8, 84, 30, 20), R=arm(28, 8, 84, 30, 20), lc=.6, rc=.6, held=tea(16)), F('scared'))}

SELLER = {'look': (stand(1, yaw=-50, look=-10, nod=2, L=arm(6, 8, 30, 12), R=arm(6, 8, 30, 12)), F('confused')),
          'bow': (stand(-1, yaw=-34, nod=30, lean=20, L=arm(30, 6, 104, 52, 20), R=arm(4, 8, 14, 10), lc='rest'), F('sad'))}
CROWD = 'lady', 'm_grandpa', 'cousin', 'm_punk', 'uncle', 'm_nurse', 'm_baker', 'niece', 'm_student', 'm_postie'
mourner = lambda i: CROWD[i * 3 % len(CROWD)]                  # neighbours are never the same person
CASTING = {'you': (person('you'), YOU), 'vicar': (person('vicar'), VICAR), 'girl': (person('girl'), GIRL), 'gran': (person('gran'), GRAN), 'tall': (person('tall'), TALL), 'driver': (person('driver'), DRIVER), **{k: (person(k), MOURN) for k in CROWD}}
for _poses in (YOU, VICAR, GIRL, GRAN, TALL, MOURN, DRIVER, SELLER):
    alive(_poses, *[k for k in _poses if '@' not in k and '_' not in k and not k[-1].isdigit()])
    _all = sorted(_poses.items(), key=lambda q: abs(q[1][0].get('yaw', 0)))      # whoever is drawn first picks the colors for all their pictures: a pose that shows shirt, face and hands
    _poses.clear(), _poses.update(_all)


# ---------- the church yard ----------
STONE = pal('3c3a3c', '5c5852', '7e776a', 'a29883', 'c6b99a', 'e2d6b4')
SLATE_ = pal('1a1e2a', '2a303e', '3e4656', '56607a')
WOOD_ = pal('1e0f0a', '3a1d10', '5c3018', '80481f', 'a8682e')
GRASS = pal('1c2a14', '2e421c', '4a6026', '6e8232', '98a044', 'c8bc62')
SATIN = pal('9a8a96', 'c2b2b8', 'e4d8d6', 'fbf4ec')


@town.kept
def meadow(w, h, path):
    """Grass with a gravel path through it, seen from above. path: from, to (rows)."""
    s = Skin(w, h, 7)
    x, y = s.x, s.y
    s.tone(np.clip(.42 + (s.blotch(40, 3) - .5) * .5 + (s.blotch(9, 4) - .5) * .35 + (s.r.random((h, w)) - .5) * .25, 0, 1), GRASS, .5)
    e = 6 * np.sin(x / 31) + 5 * np.sin(x / 13 + 2) + (s.blotch(5, 9) - .5) * 14
    way = (y > path[0] + e) & (y < path[1] + e)
    g = stones(w, h, pal('54483a', '7c6c54', 'a89470', 'd0bc90', 'ecdcb0'), 7, 5, .22)
    s.c[way], s.up[way] = g.c[way], g.up[way]
    edge = (abs(y - path[0] - e) < 5) | (abs(y - path[1] - e) < 5)
    s.c[edge] *= .72
    r = np.random.default_rng(3)
    for _ in range(420):                                       # leaves
        i, j = r.integers(4, w - 6), r.integers(4, h - 4)
        s.c[j:j + 3, i:i + 4] = pal('8c421b', 'b96526', 'd98c38', '9c7a2a', '6a2a1a')[r.integers(5)]
    s.rough[:] = .9
    return s


@town.kept
def front(w, h):
    """The church from the front: a gable, a round window, a doorway."""
    s = Skin(w, h, 4)
    x, y, c = s.x, s.y, w / 2 - .5
    s.c[:] = stones(w, h, STONE, 34, 11, .10).c
    s.c *= (.86 + .3 * (s.blotch(60, 6) - .3))[..., None]
    s.a = y > abs(x - c) * 1.05
    rim = s.a & (y < abs(x - c) * 1.05 + 12)
    s.tone(np.clip(.86 - .1 * ((x + y) % 5 == 0), 0, 1), STONE, .3, rim)
    d = N(.66)
    top = h - N(2.55)
    arch = (abs(x - c) < d) & (y > top + d) | (np.hypot(x - c, (y - top - d) * 1.0) < d)
    for k, v in ((26, .35), (18, .95), (9, .55)):                # three stone rings around the door
        ring = ((abs(x - c) < d + k) & (y > top + d) | (np.hypot(x - c, y - top - d) < d + k) & (y <= top + d))
        s.tone(np.clip(v + (s.blotch(6, 3) - .5) * .3, 0, 1), STONE, .3, ring)
    s.a &= ~arch
    R, a = np.hypot(x - c, y - h * .36), np.arctan2(y - h * .36, x - c)
    r = N(.62)
    s.tone(np.clip(.8 - (R - r) / 40, 0, 1), STONE, .3, R < r + 12)
    glass = R < r
    seg = ((a + math.pi) / (2 * math.pi) * 12).astype(int) % 4
    s.c[glass] = (pal('e8a83a', '3a7a9a', 'c0402e', '5a9a5a')[seg] * (.75 + .4 * s.blotch(5, 3))[..., None])[glass]
    s.glow[glass] = .55
    lead = glass & ((np.abs(np.sin(a * 6)) < .10) | (abs(R - r * .52) < 1.6) | (R < 5))
    s.c[lead], s.glow[lead] = pal('1a1614')[0], 0
    for X in (.17, .83):                                       # two narrow windows
        q = (abs(x - w * X) < 13) & (y > h - N(2.3)) & (y < h - N(.95)) | (np.hypot(x - w * X, y - h + N(2.3)) < 13)
        s.tone(np.clip(.9, 0, 1), STONE, .2, (abs(x - w * X) < 18) & (y > h - N(2.3)) & (y < h - N(.95) + 5) | (np.hypot(x - w * X, y - h + N(2.3)) < 18))
        s.c[q], s.glow[q] = (pal('f0c050', 'd87a3a')[((x + y) // 9) % 2])[q] * .8, .14
        s.c[q & (((x + y) % 9 == 0) | ((x - y) % 9 == 0))] = pal('1a1614')[0]
    ivy = (s.blotch(22, 8) * .7 + s.blotch(7, 9) * .5 + x / w * .55 - y / h * .25 > .92) & s.a & ~glass
    s.tone(np.clip(.4 + (s.blotch(3, 5) - .5) * .9, 0, 1), GRASS[:5], .5, ivy)
    return s


@town.kept
def tower(w, h):
    s = Skin(w, h, 5)
    x, y, c = s.x, s.y, w / 2 - .5
    s.c[:] = stones(w, h, STONE, 34, 21, .10).c
    s.c *= (.80 + .3 * (s.blotch(60, 6) - .3))[..., None]
    roof = N(2.3)
    s.a = (y >= roof) | (abs(x - c) < (y / roof) ** 1.1 * (w / 2 + 6))
    s.tone(np.clip(.55 - .35 * ((y + (x // 7 % 2) * 3) % 7 == 0) + (s.blotch(5, 3) - .5) * .4 - .2 * (x > c), 0, 1), SLATE_, .4, y < roof)
    for Y in (roof, roof + N(1.75), h - N(2.6)):
        s.tone(np.clip(.9 - (y - Y) / 14, 0, 1), STONE, .3, (y >= Y) & (y < Y + 10))
    for X in (-.24, .24):                                      # where the bell hangs
        q = (abs(x - c - w * X) < 20) & (y > roof + 60) & (y < roof + 128) | (np.hypot(x - c - w * X, y - roof - 60) < 20)
        s.c[q] = pal('14121a')[0]
        s.c[q & (y % 11 < 3)] = pal('4a4248')[0]
    for Y in (h - N(2.0), h - N(1.1)):
        q = (abs(x - c) < 7) & (abs(y - Y) < 26)
        s.a[q] = True
        s.tone(np.clip(.75 - (y - Y + 26) / 90, 0, 1), pal('5a2c10', 'a8641f', 'dc9a3c'), .4, q)
        s.glow[q] = .12
        s.c[q & (((x + y) % 9 < 1.5) | ((x - y) % 9 < 1.5))] = pal('2a1c16')[0]
        s.c[(abs(x - c) < 10) & (abs(y - Y) < 30) & ~q] = pal('4c4640')[0]
    return s


def clock(m, d=112):
    """Three o'clock, and so many minutes."""
    s = Skin(d, d, 3)
    x, y = s.x - d / 2 + .5, s.y - d / 2 + .5
    R, a = np.hypot(x, y), np.degrees(np.arctan2(x, -y)) % 360
    s.a = R < d / 2
    s.tone(np.clip(.95 - R / d * .5, 0, 1), pal('b8a070', 'dcc690', 'f8ecc4', 'fffbe8'), .3)
    s.glow[R < d * .44] = .30
    s.c[R > d * .44] = BRASS_[1]
    s.c[(R > d * .47)] = BRASS_[0]
    s.c[(R > d * .34) & (R < d * .41) & (np.minimum(a % 30, 30 - a % 30) < 3.2)] = pal('241a14')[0]
    for deg, long, wide in ((90 + m * .5, .24, 3.2), (m * 6, .37, 2.0)):
        t = math.radians(deg)
        u, v = x * math.sin(t) - y * math.cos(t), x * math.cos(t) + y * math.sin(t)
        s.c[(u > -5) & (u < d * long) & (abs(v) < wide)] = pal('1a1210')[0]
    s.c[(R > d * .34) & (R < d * .43) & (np.minimum(abs(a - 30), 360) < 4)] = pal('c0281e')[0]      # five past. That is the appointment
    s.c[R < 4.5] = pal('c0281e')[0]
    return s


BRASS_ = pal('3a2410', '7a5220', 'c08a38', 'f0c868')


def grave(rows, kind=0, seed=1, w=52, h=62):
    s = Skin(w, h, seed)
    x, y, c = abs(s.x - w / 2 + .5), s.y, w / 2
    s.a = [(y > 18) & (x < c - 2) | (np.hypot(x, (y - 20) * 1.15) < c - 2), (x < c * .30) | (abs(y - h * .30) < 7) & (x < c - 3), (y > 6 + 14 * (x > c * .55)) & (x < c - 2)][kind]
    s.tone(np.clip(.50 + (s.blotch(9, seed) - .5) * .6 - .15 * (s.x / w), 0, 1), pal('2e3036', '4a4e54', '6c7074', '93958f', 'b8b6a6'), .45)
    e = s.a & ~(np.roll(s.a, 3, 1) & np.roll(s.a, 3, 0))
    s.c[e] = pal('c2c0b0')[0]
    if kind != 1:
        for i, t in enumerate(rows):
            s.c[letters(s, t, w / 2, 24 + 12 * i, 10)] = pal('1e2026')[0]
    moss = (s.blotch(8, seed + 5) + (y / h - .6) > .72) & s.a
    s.tone(np.clip(.4 + (s.blotch(3, seed) - .5), 0, 1), GRASS[:4], .5, moss)
    return s


def irons(w, h):
    """A fence with points on it."""
    s = Skin(w, h, 3)
    k = s.x % 16
    s.a = (abs(k - 7.5) < 1.6) & (s.y > 8) | (abs(k - 7.5) < (s.y + 1) * .5) & (s.y < 9) | (abs(s.y - 18) < 1.7) | (abs(s.y - h + 12) < 1.7) | (s.x % 128 < 6) & (s.y > 2)
    s.tone(np.clip(.5 + (s.blotch(5, 3) - .5) * .6, 0, 1), pal('0c0e14', '1a1e28', '2c3240', '4a5262'), .4)
    return s


def portrait(face):
    """You, in a frame, with a black ribbon. It is your worst photo."""
    w, h = 74, 92
    s = Skin(w, h, 3)
    x, y = s.x, s.y
    e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    s.tone(np.clip(.4 + .5 * ((e % 5) / 5), 0, 1), BRASS_, .3)
    q = e > 7
    s.tone(np.clip(.8 - y / h * .6 + (s.blotch(12, 3) - .5) * .3, 0, 1), pal('2a4a5a', '4a7484', '7aa2a4', 'b8d0c0'), .5, q)
    ys, xs = np.nonzero(face.a)
    top, c = ys.min(), int(np.median(xs[ys < ys.min() + 60]))
    j, i = np.mgrid[0:h - 24, 0:w - 16]
    J, I = np.clip(j + top, 0, face.a.shape[0] - 1), np.clip(i + c - (w - 16) // 2, 0, face.a.shape[1] - 1)
    m = face.a[J, I]
    a, b = j[m] + 16, i[m] + 8
    s.c[a, b] = face.c[J, I][m]
    s.glow[q] = .10
    band = (abs(x + y - 26) < 5) & (e > 0)
    s.c[band] = pal('0e0c12')[0]
    return s


def easel(w, h):
    s = Skin(w, h, 3)
    x, y = abs(s.x - w / 2 + .5), s.y
    s.a = (abs(x - 6 - y * .13) < 2.2) | (abs(y - h * .52) < 2.4) & (x < w * .46) | (x < 1.6) & (y < h * .6)
    s.tone(np.clip(.6 - .4 * (x > 6 + y * .13), 0, 1), WOOD_, .4)
    return s


def cake():
    """Three floors, and what they wanted to say."""
    s = Skin(74, 84, 3)
    x, y = abs(s.x - 36.5), s.y
    s.a[:] = False
    for i, (r, a, b) in enumerate(((13, 14, 32), (22, 32, 54), (32, 54, 80))):
        q = (x < r) & (y >= a) & (y < b)
        s.a |= q
        s.tone(np.clip(.95 - (s.x - 37 + r) / (2 * r) * .55 - .2 * (y > b - 3), 0, 1), pal('a89ab0', 'd4c6d0', 'f4eae8', 'ffffff'), .4, q)
        drip = (x < r) & (y >= a) & (y < a + 4 + 3 * np.sin(s.x * .8 + i))
        s.c[drip] = pal('241822')[0]
        s.c[q & (y > b - 4) & (s.x % 5 < 3)] = pal('6a2a7a')[0]
    s.c[letters(s, 'SORRY', 37, 68, 13)] = pal('8a1a2a')[0]
    top = (np.hypot(s.x - 37, y - 8) < 5) | (x < 1.2) & (y < 15)
    s.a |= top
    s.c[top] = pal('c8202c')[0]
    return s


def cloth_table(w, h):
    s = Skin(w, h, 3)
    s.a = (s.y < h - 3 - 3 * np.sin(s.x * .35)) | (s.x % (w - 10) < 6)
    s.tone(np.clip(.8 - .35 * (np.sin(s.x * .35) > .3) - s.y / h * .3, 0, 1), pal('1a1622', '2c2636', '443c50', '645a70'), .4)
    s.c[s.y < 3] = pal('8a7e94')[0]
    return s


def coffin_paint(w, h):
    """From the bottom outside, over the edge, to the lining inside."""
    s = Skin(w, h, 3)
    v = s.y / h
    out = v < .44
    s.tone(np.clip(.55 + (s.blotch(20, 3) - .5) * .4 + .18 * np.sin(s.y * .9 + 3 * s.blotch(30, 2)) - .25 * (v < .05), 0, 1), pal('2a100a', '4c1e10', '78341a', 'a4562a', 'd08a4c'), .4)
    s.c[(abs(v - .06) < .015) | (abs(v - .40) < .012)] = BRASS_[2]
    s.tone(np.clip(.9, 0, 1), pal('78341a', 'a4562a', 'd08a4c', 'f0b878'), .3, (v >= .44) & (v < .53))
    q = (s.x // 1 + s.y) % 16, (s.x - s.y) % 16
    s.tone(np.clip(.78 + (s.blotch(8, 4) - .5) * .3 - .45 * ((q[0] < 1.5) | (q[1] < 1.5)), 0, 1), SATIN, .4, v >= .53)
    s.c[(v >= .53) & (q[0] < 2) & (q[1] < 2)] = BRASS_[3]
    s.glow[v >= .53] = .10
    s.rough[out] = .25
    return s


def coffin(name='coffin'):
    """It lies along x, open at the top. Its middle is at the point where you put it."""
    from pixel import Part
    plan = [(-.98, .20), (-.50, .33), (.0, .30), (.50, .25), (.98, .17)]
    loop = lambda k, z: [(x * (1 - .03 * k / .05 * .6), y - k, z) for x, y in plan] + [(x * (1 - .03 * k / .05 * .6), -y + k, z) for x, y in plan[::-1]]
    o = Part(name, [loop(.02, 0), loop(0, .38), loop(.045, .385), loop(.065, .07)], coffin_paint).o
    grips = []
    for x in (-.55, 0, .55):
        for k in (-1, 1):
            g = Skin(22, 8, 2)
            g.a = (g.y > 5) | (g.x < 3) | (g.x > 18)
            g.c[:] = BRASS_[2]
            q = slab(f'{name}_grip', g, (x, k * (.31 if x < .2 else .25), .20), .012, 0, pixel=P)
            q.parent = o
            grips.append(q)
    p = slab(f'{name}_pillow', pillow(), (-.66, -.02, .12), .22, 90, pixel=P)
    p.parent = o
    return o


def lid():
    s = Skin(N(.70), N(1.96), 3)
    x, v = abs(s.x - s.w / 2 + .5) * P, s.y / s.h
    wide = np.interp(v, (0, .25, .5, .75, 1), (.20, .33, .30, .25, .17))
    s.a = x < wide
    s.tone(np.clip(.55 + (s.blotch(20, 3) - .5) * .4 + .18 * np.sin(s.x * .9 + 3 * s.blotch(30, 2)), 0, 1), pal('2a100a', '4c1e10', '78341a', 'a4562a', 'd08a4c'), .4)
    s.c[abs(x - wide + .035) < .010] = BRASS_[2]
    plate_ = (x < .17) & (abs(v - .30) < .045)
    s.c[plate_] = BRASS_[3]
    s.c[letters(s, 'YOU', s.w / 2, s.h * .30, 13) & plate_] = pal('241a14')[0]
    return s


class Twin(Actor):
    """Somebody who stands there more than once. All of them share their pictures."""
    BOOK = {}

    def __init__(self, stage, tag, pics, first=None, **k):
        super().__init__(stage, tag, pics, **k)
        self.first = first

    def thing(self, name):
        if name not in self.made and self.first:
            q = self.first.thing(name)
            o = self.made[name] = bpy.data.objects.new(q.name, q.data)
            bpy.context.scene.collection.objects.link(o)
            self.stage.only.objects.link(o)
            o['who'] = self.tag
        o = super().thing(name)
        if self.first is None:                                     # the one the others copy never comes out itself
            o.hide_render = True
        return o




class Yard(Stage):
    """The church on a golden afternoon. Fifty people in black, and one yellow coat."""
    air, mood, colors = (.13, .115, .085), (1.35, 1.2, .62), ('16222c', '80705a', 'ffe2a6', .16)
    MINUTE = 1

    def more(self):
        super().more()
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', make, poses, P) for k, (make, poses) in CASTING.items()}
        self.photo = cutouts.sprites(f'{FILM}_photo', lambda: Robber(name='photo', lower=False), {'p': (stand(1, yaw=8, tilt=7, nod=-4), F('happy', 'grin'))}, .0072, far=False)['p']
        self.wood = trees.pictures(1, 'rust', house=True), trees.pictures(2, 'olive')
        self.cuts = dict(crate=cutouts.cut('wooden_crate_01', wide=.5, pixel=P), bench=cutouts.cut('painted_wooden_bench', wide=1.5, pixel=P), pot=cutouts.cut('potted_plant_02', size=.75, pixel=P))

    def halo(self, x, y, z, big, k=.5, rgb=(1, .72, .38)):
        v, u = np.mgrid[0:100, 0:100] / 100.
        g = np.clip(1 - np.hypot(u - .5, v - .5) * 2, 0, 1) ** 2.2
        return shine('halo', g[..., None] * np.array(rgb), (x, y, z), (big, big), k, steps=0)

    def build(self):
        from street import flowers
        # --- the ground and what is far away
        g = slab('ground', meadow(N(26), N(13), (N(5.1), N(6.9))), (1, -5.4, -.02), .02, pixel=P, tile=.004)
        g.rotation_euler = (math.radians(-90), 0, 0)
        s = Skin(900, 700, 3)
        k = s.y / 700 / .62
        long = np.repeat(Skin(101, 700, 5).blotch(12, 6), 9, 1)[:, :900]
        s.tone(np.clip(k + (s.blotch(60, 4) - .5) * .12, 0, 1), pal('3e6470', '56808a', '7a9a94', 'a4ac90', 'c8b47e', 'e0bc78', 'ecca88'), .8)
        c = np.clip((long - .55) * 6, 0, 1) * np.clip(1.2 - k, 0, 1)
        q = Skin(900, 700, 6).tone(np.clip(k + .28, 0, 1), pal('8a9a94', 'b8b49a', 'dcc08a', 'f0d08c', 'fbe2a8'), .7)
        m = c > town.BAYER_(s)
        s.c[m] = q.c[m]
        s.glow[:] = .38
        slab('sky', s, (2, 26, -6), .01, pixel=.044)
        hills = Skin(900, 150, 4)
        hills.a = hills.y > 70 + 26 * np.sin(hills.x / 90) + 14 * np.sin(hills.x / 37 + 1) + 5 * hills.blotch(6, 4)
        hills.tone(np.clip(.4 + (hills.blotch(9, 3) - .5) * .7 + hills.y / 400, 0, 1), pal('7a8a72', '92997a', 'aca884', 'c8bc8e'), .5)
        hills.glow[:] = .24
        slab('hills', hills, (1, 17, -.6), .05, pixel=.030)
        self.sun_ = self.halo(-4.6, 15.5, 4.2, 7.0, .26, (1, .76, .40)), self.halo(-4.6, 15.4, 4.2, 1.9, 1.1, (1, .92, .70))
        # --- the church
        X, Y = 2.7, 4.3
        slab('front', front(N(5.2), N(6.5)), (X, Y, .60), .35, pixel=P)
        slab('tower', tower(N(2.2), N(9.6)), (X - 3.5, Y - .25, 0), 1.8, pixel=P)
        self.clocks = {m: slab(f'clock{m}', clock(m), (X - 3.5, Y - .33, 5.0), .04, pixel=P) for m in (1, 4, 5, 6)}
        gold = Skin(N(1.4), N(2.7), 3)
        gold.tone(np.clip(.95 - gold.y / gold.h * .5 + (gold.blotch(20, 4) - .5) * .3, 0, 1), pal('5a2c10', 'a8641f', 'e8a848', 'ffe2a0'), .5)
        gold.glow[:] = 1.2
        slab('inside', gold, (X, Y + 1.2, .6), .02, pixel=P)
        for k in (-1, 1):                                      # the doors are open
            d = planks(N(.68), N(2.3), WOOD_, 14, 6 + k)
            d.c[(d.y % 60 < 5) & (d.x < N(.5))] = pal('16161c')[0]
            slab('leaf', d, (X + k * .98, Y - .32, .60), .06, k * 62, pixel=P)
        slab('missing', props.missing(), (X + 1.02, Y - .42, 1.35), .008, k * 0, pixel=P)
        for i in range(5):
            slab('step', stones(N(3.9 - .34 * i), N(.12), STONE, 26, 30 + i, .12), (X, Y - 1.62 + .28 * i, .12 * i), 1.6, pixel=P)
        for k in (-1, 1):
            slab('wallS', stones(N(.34), N(.86), STONE, 24, 5, .12), (X + k * 2.12, Y - 1.5, 0), 1.3, pixel=P)
            slab('pot', self.cuts['pot'], (X + k * 2.12, Y - 1.2, .86), .06, pixel=P)
        # --- graves, trees, fence
        for i, (x, y, rows, kind) in enumerate(((-5.6, 2.6, ('TOLD', 'YOU'), 0), (-4.7, 1.75, ('EARLY', 'BIRD'), 2), (-3.7, 2.9, (), 1), (-1.72, 2.0, ('BACK', 'SOON'), 0), (6.1, 2.2, ('JUST', 'RESTING'), 0), (7.0, 2.9, (), 1), (7.7, 1.8, ('NOT', 'HERE'), 2), (8.8, 2.5, ('94'), 0), (-6.8, 1.9, ('ON', 'TIME'), 0))):
            o = slab('grave', grave(rows, kind, 5 + i), (x, y, 0), .13, ((i * 37) % 9 - 4), pixel=P * 1.12)
            o.rotation_euler.y = math.radians((i * 53) % 11 - 5)
            slab('tuft', flowers(46, 15, 60 + i), (x + .05, y - .10, 0), .02, pixel=P)
        self.trees = [trees.Tree('yardA', self.wood[0], -4.15, 3.7, 'rust'), trees.Tree('yardB', self.wood[1], 7.35, 3.9, 'olive')]
        self.trees += [trees.Tree('yardC', None, -8.6, 5.2, 'olive', like=self.trees[1], flip=True, ground=False), trees.Tree('yardD', None, 10.6, 5.0, 'rust', like=self.trees[0], flip=True, ground=False)]
        f = slab('fence', irons(N(6.0), N(1.15)), (-6.2, 5.6, 0), .03, pixel=P)
        town.again([f], (14.6, 0, 0))
        self.front = [slab('fenceF', irons(N(3.4), N(1.05)), (-5.1, -4.5, 0), .03, pixel=P), slab('bloomF', flowers(N(1.5), N(.74), 31), (3.9, -4.7, 0), .03, pixel=P), slab('graveF', grave(('LATE',), 0, 9), (6.9, -4.3, 0), .13, 6, pixel=P * 1.5)]
        self.front += town.again(self.front[1:2], (-6.35, .1, 0)) + town.again(self.front[1:2], (-2.75, -.1, 0))
        hole = Skin(N(1.95), N(.80), 4)                        # it is ready
        u, v = abs(hole.x - hole.w / 2 + .5) / (hole.w / 2), abs(hole.y - hole.h / 2 + .5) / (hole.h / 2)
        rim = np.maximum(u ** 8, v ** 6) + (hole.blotch(5, 3) - .5) * .35
        hole.a = rim < 1
        hole.tone(np.clip(rim * .9 - .15 + (hole.blotch(4, 5) - .5) * .2 + .25 * (hole.y > hole.h * .72), 0, 1), pal('060404', '120a08', '2c1a10', '5a3a20', '8a6034'), .4)
        o = slab('hole', hole, (1.55, -1.52, .012), .01, pixel=P)
        o.rotation_euler.x = math.radians(-90)
        for i, (w, h, dy) in enumerate(((1.75, .30, 0), (1.45, .42, .14), (1.0, .50, .28))):
            heap = Skin(N(w), N(h), 6 + i)
            u = (heap.x - heap.w * (.46 + .05 * i)) / (heap.w * .52)
            top = heap.h * (1 - np.clip(1 - u * u, 0, 1) ** .8 * .95) + (heap.blotch(7, 3) - .5) * 9
            heap.a = heap.y > top
            heap.tone(np.clip(.88 - (heap.y - top) / heap.h * .8 - .15 * u + (heap.blotch(3, 2) - .5) * .8 + .06 * i, 0, 1), pal('120a08', '26160e', '40281a', '5e3e26', '86603c'), .6)
            heap.c[heap.a & (heap.r.random(heap.a.shape) > .985)] = pal('a89a84')[0]
            slab('heap', heap, (3.45, -1.0 + dy, 0), .03, pixel=P)
        spade = Skin(26, N(1.05), 3)
        spade.a = (abs(spade.x - 12.5) < 1.6) & (spade.y > 6) | (abs(spade.x - 12.5) < 6) & (spade.y < 5) | (abs(spade.x - 12.5) < 9 - np.maximum(0, spade.y - spade.h + 12) * .5) & (spade.y > spade.h - 27)
        spade.tone(np.clip(.9 - spade.x / 30 + (spade.blotch(5, 3) - .5) * .3, 0, 1), WOOD_, .4)
        spade.tone(np.clip(.9 - spade.x / 34, 0, 1), pal('3a3a44', '6a6c78', 'a8aab4', 'e8e8ec'), .4, spade.y > spade.h - 27)
        slab('spade', spade, (3.62, -.78, .30), .03, pixel=P).rotation_euler.y = math.radians(13)
        self.sign = slab('reserved', town.aboard(['RESERVED'], '3a2214', w=74, size=13), (.42, -1.02, 0), .05, 6, pixel=P)
        fallen, q = Bits('fallen', 170, (.60, .26, .07), 0, .8), np.random.default_rng(21).random((170, 5))      # what the trees have dropped
        w_ = (q[:, 3] * 6.28)
        fallen.set(np.stack([-6 + 15 * q[:, 0], -3.6 + 5.0 * q[:, 1], .012 + .01 * q[:, 2]], 1), np.stack([np.cos(w_), np.sin(w_), 0 * w_], 1) * (.018 + .018 * q[:, 4:5]), np.stack([-np.sin(w_), np.cos(w_), 0 * w_], 1) * (.012 + .010 * q[:, 4:5]))
        # --- your day
        self.box = coffin()
        self.box.location = (1.55, 1.42, .52)
        for x in (.85, 2.25):
            t = Skin(N(.62), N(.52), 3)
            t.a = (abs(abs(t.x - t.w / 2 + .5) - 6 - t.y * .30) < 2.4) | (t.y < 5)
            t.tone(np.clip(.6 + (t.blotch(5, 3) - .5) * .4, 0, 1), WOOD_, .4)
            slab('trestle', t, (x, 1.42 - .02, 0), .03, 90, pixel=P)
        self.lid = slab('lid', lid(), (3.35, 2.2, 0), .05, -14, pixel=P)
        self.lid.rotation_euler.x = math.radians(-11)
        slab('easel', easel(76, 118), (-.02, 1.52, 0), .03, 8, pixel=P)
        self.frame = slab('photo', portrait(self.photo), (-.02, 1.46, .70), .035, 8, pixel=.0088)
        self.ring = slab('ring', wreath(), (-.42, 1.18, .0), .05, 14, pixel=P * 1.15)
        slab('ring2', wreath(), (.42, 1.26, .0), .05, -10, pixel=P * .95)
        for i, (x, y, w) in enumerate(((-.02, 1.10, .9), (1.55, .98, 1.7), (2.7, 1.2, .6), (-.8, 1.4, .5))):
            slab('bloom', flowers(N(w), N(.30), 80 + i), (x, y, 0), .03, pixel=P)
        slab('table', cloth_table(N(1.25), N(.72)), (4.75, 1.5, 0), .55, pixel=P)
        slab('cake', cake(), (4.62, 1.72, .72), .30, pixel=P)
        slab('news', town.aboard(['TODAY', '3:05', 'YOU'], '16141c', gold=(1,), w=70, size=17), (-2.78, 1.12, 0), .06, pixel=P)
        slab('bench', self.cuts['bench'], (-2.3, 2.75, 0), .3, pixel=P)
        self.flames = []
        for x, y, z in ((.62, 1.02, .0), (2.62, 1.02, .0), (5.28, 1.42, .72)):
            c = Skin(12, 30 if z else 46, 3)
            c.a = (abs(c.x - 5.5) < 3) | (c.y > c.h - 4)
            c.tone(np.clip(.72 - c.x / 16, 0, 1), WHITE * .82, .3)
            slab('candle', c, (x, y, z), .06, pixel=P)
            top = z + c.h * P
            fl = Skin(6, 10, 2)
            fl.a = np.hypot((fl.x - 2.5) * 1.6, fl.y - 6) < 4
            fl.c[:], fl.glow[:] = pal('ffd878')[0], 2.4
            self.flames.append(slab('flame', fl, (x, y + .02, top), .01, pixel=P))
            self.halo(x, y - .04, top + .05, .8, .30)
            self.lamp(f'candle{x}', (x, y - .10, top + .14), None, .04, 1.4, (1, .62, .28))
        # --- birds
        from town import pigeon
        self.crows = []
        for i in range(4):
            b = [pigeon(k) for k in (0, 2, 3)]
            for q in b:
                q.c = q.c * .22
            self.crows.append([slab(f'crow{i}_{k}', q, (0, 0, 0), .02, pixel=P) for k, q in enumerate(b)])
        # --- people
        self.who = {k: Actor(self, k, q, pixel=P) for k, q in self.cast.items() if k not in CROWD}
        first = {k: Twin(self, f'{k}0', self.cast[k], pixel=P) for k in CROWD}
        self.crowd = []
        r = np.random.default_rng(12)
        spots = [(x + r.normal() * .07, 2.02 + r.normal() * .05, 0.) for x in np.arange(-1.15, 5.6, .52)] + [(x + r.normal() * .07, 2.42 + r.normal() * .05, 0.) for x in np.arange(-.9, 5.4, .50)]
        spots += [(2.7 + x + r.normal() * .05, 2.84 + .28 * i, .12 * (i + 1)) for i in range(4) for x in np.arange(-1.62 + .17 * i, 1.66 - .17 * i, .48)]
        for i, (x, y, z) in enumerate(spots):
            k = mourner(i)
            self.crowd.append((Twin(self, f'{k}{i + 1}', self.cast[k], first=first[k], pixel=P, size=.95 + .10 * r.random()), x, y, z, r.random()))
        # --- light
        self.lamp('sun', (-7.5, -3.2, 4.4), (1.6, 1.6, .9), .9, 1500, (1, .78, .44))
        self.lamp('sky', (3, -7, 6), (1.5, 1, 1), 3.5, 620, (.66, .80, 1))
        self.lamp('door', (X, Y - .2, 2.1), (X, 1.2, .4), .8, 90, (1, .70, .36))
        self.lamp('back', (-4, 9, 5), (2, 2, 1), 1.6, 420, (1, .84, .52))
        self.rims(warm=(1, .82, .50), cold=(.66, .80, 1), face=30)
        self.face_ = self.lamps['face'][0].data.energy
        self.girl = Robber(name='girl3d', **PEOPLE['girl'], things={'card': slab('girl3d_card', card(4), (0, 0, 0), .012, pixel=.0105 / 4)})
        for o in self.girl.objects():
            self.only.objects.link(o)
        self.fallen = slab('fallen', card(), (0, 0, 0), .012, pixel=P)
        self.leaves = Bits('leaves', 60, (.62, .30, .08), 0, .7)
        self.leaf = np.random.default_rng(8).random((60, 5))
        self.motes = Bits('motes', 80, (1, .86, .55), 1.1)
        self.mote = np.random.default_rng(5).random((80, 5))
        v, u = np.mgrid[0:140, 0:220] / np.array([140, 220]).reshape(2, 1, 1)
        rays = np.clip(np.sin((u * 1.0 + v * .62) * 21) * .5 + .5, 0, 1) ** 2 * np.clip(1.1 - u - v * .4, 0, 1) * np.clip(v * 5, 0, 1)
        self.rays = shine('rays', rays[..., None] * np.array((1, .82, .48)), (-1.0, 3.0, 3.0), (9.0, 6.4), .16, steps=0)

    def yard(self, t, minute=1, scare=None):
        """What moves by itself, and what time it is."""
        T_ = pace.now(t)
        for m, o in self.clocks.items():
            o.hide_render = m != minute
        for q in self.trees:
            q.turn('front'), q.wind(T_)
        q = self.leaf
        fall = (q[:, 2] - T_ * (.10 + .08 * q[:, 3])) % 1
        self.leaves.put(np.stack([-6 + 15 * ((q[:, 0] + T_ * .035) % 1) + .15 * np.sin(T_ * 2 + q[:, 4] * 9), -2.5 + 6.5 * q[:, 1], 3.6 * fall], 1), .020 + .016 * q[:, 3], .012 + .010 * q[:, 4], roll=T_ * 2.2 + q[:, 0] * 9)
        q = self.mote
        self.motes.put(np.stack([-6 + 13 * ((q[:, 0] + T_ * .012) % 1), -3 + 6 * q[:, 1], .3 + 3.2 * ((q[:, 2] + T_ * .015) % 1)], 1), .006 + .005 * q[:, 3], .006 + .005 * q[:, 3])
        for i, o in enumerate(self.flames):
            o.scale = (1 + .12 * math.sin(T_ * 17 + i), 1, 1 + .22 * math.sin(T_ * 13 + i * 2))
        h = math.floor(T_ * 12 + 1e-6)
        for i, (b, (x, y, z)) in enumerate(zip(self.crows, ((-2.05, 2.72, .86), (7.7, 1.82, .84), (-4.7, 1.76, .84), (.2, 4.0, 4.9)))):
            k = 0
            if scare is not None and t > scare + .05 * i:
                u = t - scare - .05 * i
                k, x, z = 1 + h % 2, x + (1.6 + .3 * i) * u * (1 if i % 2 else -1), z + 2.6 * u - .3 * u * u
            for j, o in enumerate(b):
                o.hide_render = j != k
                o.location = (x, y, z)
        return T_

    # ---- everybody goes home before each picture ----
    def clear(self, t, minute=1, scare=None):
        self.lid.hide_render = self.sign.hide_render = False
        self.fallen.hide_render = True
        self.lamps['face'][0].data.energy = self.face_
        for a in self.who.values():
            a.hide()
        for a, *_ in self.crowd:
            a.hide()
        for o in self.girl.objects():
            o.hide_render = True
        self.yard(t, minute, scare)

    def people(self, pose, gap=None):
        """All fifty. pose(i, x, r): the picture for each of them, and whether they look right. gap: (from, to), a place that stays free."""
        for i, (a, x, y, z, r) in enumerate(self.crowd):
            if gap and gap[0] < x < gap[1]:
                continue
            p, left = pose(i, x, r)
            a.show(p, x, z, y, left)

    # ---- 1 ----
    def late(self, t):
        """You only walk past. Fifty people have their backs to you. Then they don't."""
        TURN = 2.15
        self.clear(t, scare=TURN)
        h = step(t)
        a = DO['late']
        x = float(np.interp(h, (0, 1.92, 2.0), (-3.75, -1.98, -1.93)))
        self.who['you'].show(a['you'].at(t), x, 0, .30)
        self.people(lambda i, X, r: (a['crowd'][int(r > .5)].at(t), False))
        for k, X, y in (('vicar', -.92, 1.18), ('gran', .72, .92), ('girl', .28, .66), ('tall', 3.45, 1.52)):
            self.who[k].show(a[k].at(t, said('late') if k == 'vicar' else 'press'), X, 0, y)
        p = SM((t - 2.7) / 2.2)
        c = float(np.interp(t, (0, 1.9, 2.8), (-1.55, -.75, -.62)))
        self.follow(x + .7 * p, .3)
        self.look((c - .28 * p, -7.4 + 1.5 * p, 1.35), (c - .10 - .30 * p, 1.2, 1.78 - .42 * p), 40 + 10 * p, 5.6, focus=8.0 - 1.4 * p, t=t)

    # ---- 2 ----
    def photo_(self, t):
        """Your own face looks back at you. And a very comfortable coffin."""
        self.clear(t)
        self.people(lambda i, X, r: ('turn' if r < .8 else 'smile', False))
        for k, X, y in (('gran', .72, 1.72), ('tall', 3.45, 1.72)):
            self.who[k].show('turn', X, 0, y)
        u, v = SM((t - 1.55) / 1.25), SM((t - 2.75) / 1.3)
        bob = .012 * math.sin(t * 7.5) * math.sin(math.pi * min(1, max(0, (t - 1.5) / 1.4)))
        at = V((-.30, -.42, 1.34)).lerp(V((1.05, -.10, 1.52)), u).lerp(V((1.28, .42, 1.66)), v)
        to = V((-.02, 1.46, 1.02)).lerp(V((1.10, 1.42, .74)), u).lerp(V((1.42, 1.44, .50)), v)
        self.follow(.4 + u, .8)
        self.look(at + V((0, 0, bob)), to, 34 + 5 * SM(t / 1.4) - 9 * u + 6 * v, 4.5, focus=float(np.interp(t, (0, 1.6, 2.6, 4.4), (1.9, 1.9, 1.65, 1.45))), roll=.8 * math.sin(t * 1.2), t=t)

    # ---- 3 ----
    def card_(self, t):
        """She has practised this. The church clock says one minute past three."""
        self.clear(t)
        self.people(lambda i, X, r: ('turn' if r < .55 else 'smile', X < -.4))
        self.who['vicar'].show('wait', -1.30, 0, 1.30, True)
        h = step(t)
        read, give, up = grow(h, .12, .30), grow(h, 4.15, 4.45), SM((t - 4.72) / .85)
        glance = grow(h, 1.05, 1.2) * (1 - grow(h, 2.0, 2.2)) + grow(h, 3.55, 3.75)
        down = 1 - min(glance, 1)
        two = arm(24 + 60 * give, 6, 80 - 72 * give, 22 - 14 * give, 0)
        p = stand(1 if h < 2.4 else -1, yaw=4 - 6 * give, look=2, nod=-14 + 26 * down * read, tilt=5 * grow(h, 2.4, 2.8), lean=2 + 9 * give, R=two, L=arm(20 * (1 - give) - 4 * give, 6 + 4 * give, 78 * (1 - give) + 20 * give, 22 * (1 - give) + 12 * give, 0),
                  lc='pinch' if give < .5 else 'rest', rc='pinch', held={'card': ('R', (.02, -.045, .02), -4, 0)})
        self.girl.look_like(**{'mask': None, **F('bored' if h < 4.2 else 'kind', said('funeral'))})
        q = dict(p)
        q['at'] = (-.32, .62, 0)
        self.girl.pose(**q)
        for k, q in self.girl.parts.items():
            q.o.hide_render = k == 'mask'
        at = V((-.36, -.62, 1.30)).lerp(V((-.44, -.70, 1.30)), up)
        to = V((-.30, .62, .86)).lerp(V((-.80, 4.0, 4.72)), up)
        self.follow(-.32, 1.02)                                    # the light comes from behind her
        self.lamps['face'][0].data.energy = self.face_ * .30
        self.look(at, to, 31 + 3 * SM(t / 4) + 17 * up, 4.5, focus=float(np.interp(t, (0, 4.75, 5.3), (1.30, 1.25, 5.8))), roll=.6 * math.sin(t * 1.1), t=t)

    # ---- 4 ----
    def notyet(self, t):
        """You are not dead. He looks at his watch. Nobody breathes. One step. Then fifty."""
        ONE, ALL = 4.35, 5.30
        self.clear(t, scare=ALL)
        a, h = DO['notyet'], step(t)
        back = float(np.interp(h, (4.85, 5.05, 5.75, 5.95), (0, .16, .16, .40)))
        self.who['you'].show(a['you'].at(t, said('notdead')), -1.55 - back, 0, .30)
        go = lambda s: .30 * grow(h, s, s + .20)
        self.people(lambda i, X, r: (a['crowd'][int(r > .55)].at(t), False))
        for i, (q, x, y, z, r) in enumerate(self.crowd):           # everybody comes one step closer
            if q.out and z == 0:
                q.out.location.x = x - .8 * go(ALL)
                q.out.location.y = y - .5 * go(ALL)
        for k, X, y in (('vicar', -.38, .92), ('gran', .95, .92), ('girl', .22, .62), ('tall', 3.45, 1.52)):
            m = said('notyet') if k == 'vicar' else 'press'
            self.who[k].show(a[k].at(t, m), X - go(ONE if k == 'vicar' else ALL), 0, y)
        T = t - 65 / 12                                            # your hand opens, and her card sails down onto the grass
        if T >= 0:
            hx, hz = hand(YOU['off0'][0], 'R')
            k = min(T / .62, 1)
            self.fallen.hide_render = False
            self.fallen.location = (-1.71 + hx + .10 * k + .09 * math.sin(k * 7.5) * (1 - k), .30 - .16 - .22 * k, max((hz - .10) * (1 - k ** 1.6), .012))
            self.fallen.rotation_euler = (math.radians(-86 * SM((k - .45) / .55)), math.radians(26 * math.sin(k * 9) * (1 - k)), math.radians(-14 * k))
        p, q = SM((t - 1.7) / 1.6), SM((t - 4.1) / 1.9)
        self.follow(-1.1 + .3 * p, .4)
        self.look((-1.02 + .16 * p - .10 * q, -5.9 + .9 * p - 1.0 * q, 1.30), (-1.0 + .14 * p + .12 * q, 1.0, 1.30 - .06 * p + .10 * q), 52 + 8 * p - 9 * q, 5.6, focus=6.5 - .9 * p + 1.0 * q, shake=.006 * (h > ALL) * math.exp(-(t - ALL) * 4), t=t)

    # ---- 10 ----
    def again(self, t):
        """The truck driver needs to sit down for a moment. Fifty people turn round."""
        TURN = 2.55
        self.clear(t, minute=6, scare=TURN)
        a = DO['again']
        self.people(lambda i, X, r: (a['crowd'][int(r > .5)].at(t), X < 2.9), gap=(2.30, 3.62))
        self.lid.hide_render = self.sign.hide_render = True        # a free look at the steps
        self.who['driver'].show(a['driver'].at(t), 2.96, -.045, 2.44)              # sitting on the third step, both feet on the first
        for k, X, y, left in (('vicar', 1.92, .98, True), ('gran', 4.10, 1.20, False), ('tall', 3.82, 1.75, False)):
            self.who[k].show(a[k].at(t, said('late2') if k == 'vicar' else 'press'), X, 0, y, left)
        self.who['girl'].show(a['girl'].at(t), .98, 0, .02)
        self.who['you'].show(a['you'].at(t), .40, 0, -.06)
        p = SM((t - .5) / 4.6)
        self.follow(1.1, 0)
        self.lamps['cold'][0].location = (2.2, 1.2, 1.5)
        self.look((1.62 + .75 * p, -7.4 + 1.5 * p, 1.35), (1.72 + .72 * p, 1.2, 1.55 - .22 * p), 45 + 12 * p, 5.6, focus=float(np.interp(t, (0, 1.5, 2.3, 5.4), (7.4, 7.4, 9.3, 8.2))), t=t)


# ---------- the market, and the main road ----------
def stall(kind, w=N(1.9)):
    """A table full of things nobody needs two of."""
    h = N(1.0)
    s = Skin(w, h, 3 + len(kind))
    x, y, r = s.x, s.y, np.random.default_rng(len(kind))
    s.a[:] = False
    top = h - N(.62)
    legs = ((x % (w - 9)) < 8) & (y > top)
    s.a |= legs
    s.tone(np.clip(.5 + (s.blotch(6, 3) - .5) * .5, 0, 1), WOOD_, .4, legs)
    cloth = (y >= top) & (y < h - 14 - 4 * np.sin(x * .22))
    s.a |= cloth
    a, b = {'apples': ('5a1a1a', 'c84a3a'), 'hats': ('2a3a5a', '5a7aa8'), 'shoes': ('4a3a1a', 'c89a3a'), 'buds': ('2a4a3a', '5a9a6a')}[kind]
    q = Skin(2, 2, 1)
    ramp = np.array([pal(a)[0] * .7, pal(a)[0], (pal(a)[0] + pal(b)[0]) / 2, pal(b)[0]])
    s.tone(np.clip(.75 - (y - top) / N(.62) * .5 - .3 * (np.sin(x * .22) > .5), 0, 1), ramp, .4, cloth)
    s.c[cloth & (abs(y - top - 5) < 1.5)] = pal('f0dcb0')[0]
    def ball(cx, cy, R, colors, wide=1.):
        d = np.hypot((x - cx) / wide, y - cy)
        m = d < R
        s.a[m] = True
        s.tone(np.clip(.85 - (d / R) ** 2 * .3 - ((x - cx) * .4 + (y - cy)) / R * .28, 0, 1), colors, .3, m)
    if kind == 'apples':
        for row in range(4):
            for i in range(int(w / 11) - row * 3):
                ball(8 + row * 16 + i * 11, top - 5 - row * 8, 6, [pal('3a0a0a', '8a1c18', 'd0402c', 'f8a070'), pal('24380e', '5a7a20', '98b43a', 'dce890'), pal('5a3a0a', 'b07818', 'ecb838', 'fff0a0')][(i * 3 + row) % 3 if row else i // 6 % 3])
    elif kind == 'hats':
        for i in range(6):
            c = [pal('14161e', '262a36', '3e4454', '6a7284'), pal('3a1c10', '6a3a20', 'a06438', 'd8a060'), pal('4a1018', '8a2430', 'c84a48', 'f09080'), pal('1c3040', '34586e', '5a8aa0', 'a0cad4')][i % 4]
            cx, cy = 18 + i * (w - 36) / 5, top - 4 - (i % 2) * 10
            ball(cx, cy, 5, c, 2.7), ball(cx, cy - 7, 9, c, .95)
    elif kind == 'shoes':
        for i in range(7):
            c = [pal('3a1c10', '6a3a20', 'a06438', 'd8a060'), pal('5a1018', 'a02430', 'd84a48', 'f8a090'), pal('14161e', '262a36', '3e4454', '6a7284')][i % 3]
            cx = 14 + i * (w - 28) / 6
            ball(cx, top - 4, 5, c, 1.9), ball(cx - 5, top - 9, 6, c, .8)
    else:
        for i in range(8):
            cx, cy = 12 + i * (w - 24) / 7, top - 8
            pot = (abs(x - cx) < 7 - (y - cy) * .12) & (y > cy - 6) & (y < top)
            s.a |= pot
            s.tone(np.clip(.8 - (x - cx + 7) / 20, 0, 1), pal('5a2412', '8f4420', 'c26a36', 'ea9a5c'), .3, pot)
            for j in range(7):
                ball(cx + r.integers(-9, 10), cy - 9 - r.integers(0, 17), 3.6, [pal('1c4020', '34682e', '5c9a44', '9cc868'), pal('8a2a4a', 'd8587a', 'f8a0b0', 'ffe0e0'), pal('8a6a1a', 'd8a838', 'f8dc78', 'fff8c8'), pal('4a3a8a', '7a68c8', 'b0a4ec', 'e4e0ff')][(i + j % 2 * (j % 3)) % 4])
    return s


def price(words, ink='1a1418', ground='f2e6c4'):
    w = max(len(q) for q in words) * 9 + 14
    s = Skin(w, 12 + 14 * len(words) + 18, 3)
    s.a = (s.y < 12 + 14 * len(words)) | (abs(s.x - w / 2) < 2)
    s.c[:] = pal('6a4226')[0]
    m = s.y < 12 + 14 * len(words)
    s.tone(np.clip(.9 - s.y / 90 + (s.blotch(6, 3) - .5) * .2, 0, 1), np.array([pal(ground)[0] * k for k in (.6, .8, .95, 1.)]), .3, m)
    for i, q in enumerate(words):
        s.c[letters(s, q, w / 2, 12 + 14 * i, 12) & m] = pal(ink)[0]
    return s


def wash(kind, seed=1):
    """What hangs on the line."""
    c = [pal('6a6678', '948ea0', 'bcb4bc', 'dcd4cc'), pal('1c3450', '34587c', '5a86ac', '9cc0d8'), pal('5a1c1c', '943430', 'c85a48', 'f09a7c'), pal('6a4a0a', 'b07c14', 'e0ac2c', 'ffdc6a'), pal('24442c', '3e6a42', '66945c', 'a4c88c')][seed % 5]
    w, h = {'sheet': (128, 104), 'shirt': (74, 62), 'socks': (50, 34), 'pants': (52, 74), 'dress': (62, 92)}[kind]
    s = Skin(w, h, seed)
    x, y = abs(s.x - w / 2 + .5), s.y
    hem = h - 4 - 2.5 * np.sin(s.x * .24 + seed)
    s.a = {'sheet': y < hem, 'shirt': (x < 20) & (y < hem) | (x < 36 - abs(y - 12) * .2) & (y > 2) & (y < 20 + x * .16), 'socks': (s.x % 25 < 9) & (y < h - 6) | (s.x % 25 < 16) & (y > h - 14) & (y < h - 4),
           'pants': (x < 19) & (y < 16) | (abs(x - 11 - y * .05) < 8.5) & (y < hem), 'dress': ((x < 13) & (x > 6) & (y < 12) | (x < 14 - y * .12) & (y >= 9) & (y < 36) | (x < 9 + (y - 34) * .36) & (y >= 34)) & (y < hem)}[kind]
    fold = np.sin(s.x * .19 + s.y * .02 + seed) * .5 + np.sin(s.x * .43 + seed * 2) * .25
    s.tone(np.clip(.56 + fold * .30 - y / h * .12, 0, 1), c, .45)
    if kind == 'sheet' and seed % 2:
        s.c[(s.y % 22 < 3) & s.a] = pal('6a8ab0')[0]
    for X in (.16, .84):
        s.c[(abs(s.x - w * X) < 2) & (y < 7) & s.a] = pal('b07a3a')[0]
    return s


def truck(part='body'):
    """BETTER LATE THAN NEVER. Deliveries."""
    w, h = N(6.6), N(2.95)
    s = Skin(w, h, 3)
    x, y = s.x, s.y
    if part == 'wheel':
        s = Skin(84, 84, 3)
        R, a = np.hypot(s.x - 41.5, s.y - 41.5), np.arctan2(s.y - 41.5, s.x - 41.5)
        s.a = R < 41
        s.tone(np.clip(.6 - .3 * (R / 41) + .25 * ((a * 9).astype(int) % 2 == 0) * (R > 34), 0, 1), pal('08080c', '16161c', '282830', '44444e'), .4)
        m = R < 23
        s.tone(np.clip(.8 - (s.x + s.y - 60) / 80, 0, 1), pal('4a4640', '8a8478', 'c8c2b0', 'f4eee0'), .3, m)
        s.c[m & (abs(R - 15) < 3.4) & (np.cos(a * 6) > .72)] = pal('1a1a20')[0]
        return s
    cab = N(4.75)
    box = (x < cab - 8) & (y < h - 58)
    nose_ = (x >= cab) & (y > 62 + np.maximum(0, x - cab - 86) * 1.5) & (y < h - 40)
    low = (y > h - 64) & (y < h - 40) & (x < w - 4)
    s.a = box | nose_ | low
    s.tone(np.clip(.62 - .28 * (y / h) + (s.blotch(24, 3) - .5) * .30 - .22 * (x % 58 < 2), 0, 1), pal('5a5248', '94897a', 'c8bca4', 'ece2c8', 'fff8e4'), .4, box)
    s.tone(np.clip(.74 - (y - 62) / 200 + (s.blotch(20, 5) - .5) * .25 + .2 * (abs(y - 150) < 3), 0, 1), pal('3a0c0c', '6e1a16', 'a83224', 'd85a3c', 'f49a70'), .4, nose_)
    s.tone(np.clip(.4 + (s.blotch(5, 3) - .5) * .4, 0, 1), pal('0e0e14', '1c1c24', '30303a', '4c4c58'), .4, low)
    edge = box & ((y < 6) | (y > h - 66) | (x < 6) | (x > cab - 15))
    s.tone(np.clip(.7, 0, 1), pal('6a2018', 'a83224', 'd85a3c'), .3, edge)
    glass = (x > cab + 34) & (x < cab + 34 + 62 + (y - 74) * .55) & (y > 76) & (y < 138)
    s.tone(np.clip(.9 - (y - 76) / 90 - .3 * ((x + y) % 40 < 7), 0, 1), pal('1c2a3a', '3c5a70', '7a9aa8', 'd8dcc8'), .4, glass)
    s.c[nose_ & (abs(x - cab - 26) < 1.2) & (y > 70)] = pal('3a0c0c')[0]
    s.c[(abs(x - cab - 48) < 8) & (abs(y - 160) < 2.2)] = pal('f0e0c0')[0]
    lampm = np.hypot(x - w + 12, y - h + 84) < 10
    s.a |= lampm
    s.c[lampm], s.glow[lampm] = pal('fff2c0')[0], 2.6
    back = (x < 12) & (abs(y - h + 74) < 10)
    s.c[back], s.glow[back] = pal('ff3a20')[0], 1.6
    for t, X, Y, S_, c in (('BETTER', .32, .20, 46, '9a2a1c'), ('LATE', .72, .20, 46, 'c8502c'), ('THAN NEVER', .50, .42, 46, '9a2a1c'), ('SLOW DELIVERIES. SORRY.', .50, .60, 19, '4a4038')):
        s.c[letters(s, t, X * cab, Y * h, S_) & box] = pal(c)[0]
    dirt = (s.blotch(16, 9) + (y / h - .75) * 1.4 > .92) & s.a & ~lampm
    s.c[dirt] = s.c[dirt] * .62 + pal('5a4632')[0] * .24
    for X in (.13, .24, .86):                                  # room for the wheels
        s.a &= np.hypot(x - X * w, y - h + 42) > 46
    s.rough[:] = .45
    return s


def post_clock(m):
    """The clock of the main road, on a post, with a small roof."""
    d = clock(m, 70)
    s = Skin(82, N(3.05), 3)
    x, y = abs(s.x - 40.5), s.y
    s.a = (x < 4 + 3 * (y > s.h - 26) + 2 * (y % 88 < 5)) & (y > 70) | (np.hypot(x, y - 48) < 40.5) | (x < (y - 2) * 1.6) & (y < 18)
    s.tone(np.clip(.7 - s.x / 160 + (s.blotch(5, 3) - .5) * .3, 0, 1), pal('0c1a18', '18302c', '2c4c46', '4c746a'), .4)
    s.c[13:83, 6:76][d.a], s.glow[13:83, 6:76][d.a] = d.c[d.a], .5
    return s


class Lane(town.Town):
    """The market in front of the shops, and the main road at the end of it."""
    air, colors, evening = (.12, .095, .085), ('1a2432', '86624e', 'ffd694', .16), 1.

    def more(self):
        super().more()
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', make, poses, P) for k, (make, poses) in CASTING.items()}
        self.sellers = {k: cutouts.sprites(f'{FILM}_{k}', (lambda k=k: Robber(name=k, **WHO[k], far=True)), SELLER, P) for k in ('boss', 'chief', 'learner')}

    def build(self):
        from street import flowers
        self.street()
        put = lambda n, s, x, y, z=0., thick=.05, turn=0.: slab(n, s, (x, y, z), thick, turn, pixel=P)
        # --- the market: x from -15 to -4
        self.market = []
        for i, (x, k, words, a, b) in enumerate(((-13.6, 'apples', ('SORRY', 'APPLES'), 'f0e6d0', 'b8443a'), (-10.9, 'hats', ('HATS', 'FOR TWO'), 'e8e0cc', '3a5a8a'), (-8.2, 'buds', ('FLOWERS', 'FOR NOW'), 'f4ecd8', '4a8a5a'), (-5.5, 'shoes', ('LEFT', 'SHOES'), 'f0e6d0', 'c88a2a'), (-16.3, 'buds', ('MORE', 'FLOWERS'), 'f4ecd8', '8a4a8a'))):
            q = [put('stall', stall(k), x, 1.05, 0, .55), put('price', price(words), x + (.62 if i % 2 else -.62), .92, .98, .012)]
            q.append(put('awn', town.awning(N(2.1), N(.62), pal(a) * np.array([[.5], [.75], [1.]]), pal(b) * np.array([[.5], [.75], [1.]])), x, .62, 1.92, .02))
            q[-1].rotation_euler.x = math.radians(-50)
            for X in (-.98, .98):
                pole = Skin(5, N(2.05), 3)
                pole.tone(np.clip(.8 - pole.x / 6, 0, 1), WOOD_, .3)
                q.append(put('pole', pole, x + X, .90, 0, .05))
            c = put('crate', self.cuts['crate'], x + .3, .62, 0, .3)
            q += [c, put('bloom', flowers(N(.5), N(.28), 40 + i), x + .3, .60, .42, .03)]
            self.market += q
        self.line, r = [], np.random.default_rng(4)
        for y, z, x0 in ((-.42, 2.86, -15.2), (.30, 3.02, -14.4)):
            rope = Skin(N(11.6), 40, 3)
            rope.a = abs(rope.y - 34 * (1 - (2 * ((rope.x / (N(11.6) / 4)) % 1) - 1) ** 2)) < 1
            rope.c[:] = pal('5a4a3a')[0]
            put('rope', rope, x0 + 5.6, y, z - .38, .01)
            x, i = x0, int(y > 0) * 3
            while x < x0 + 11:
                k = ('sheet', 'shirt', 'socks', 'dress', 'pants', 'shirt', 'sheet', 'socks')[i % 8]
                s = wash(k, i * 3 + 1)
                w = s.w * P
                o = slab('wash', s, (0, 0, -s.h * P), .02, pixel=P)
                pin = bpy.data.objects.new('pin', None)
                bpy.context.scene.collection.objects.link(pin)
                u = (x + w / 2 - x0 + .2) / (11.6 / 4) % 1
                pin.location = (x + w / 2, y, z + .04 - .40 * (1 - (2 * u - 1) ** 2))
                o.parent = pin
                self.line.append((pin, r.random() * 6))
                x, i = x + w + .22 + .2 * r.random(), i + 1
        for x, w in ((-12.2, 1.2), (-9.4, 1.4), (-6.8, 1.1)):          # mind them
            self.market.append(put('bed', town.plate(N(w), 20, WOOD_, 3, (0, 0), .4, .5), x, -.02, 0, .34))
            self.market.append(put('bedB', flowers(N(w) - 6, N(.34), 70 + int(-x)), x, -.10, .20, .03))
        # --- the main road
        self.cake = [put('trolley', cloth_table(N(.86), N(.70)), 0, 0, 0, .42), put('cake', cake(), 0, 0, 0, .30)]
        piece = Skin(26, 30, 3)                                    # what is left of the first slice
        piece.a = (piece.y > 24) & (abs(piece.x - 12.5) < 12.5) | (piece.y > 6) & (piece.y < 25) & (piece.x > 5 + (piece.y - 6) * .1) & (piece.x < 20)
        piece.tone(np.clip(.9 - piece.x / 34, 0, 1), pal('8a7a90', 'd4c6d0', 'f4eae8'), .3)
        piece.c[(piece.y > 6) & (piece.y < 10) | (piece.y > 15) & (piece.y < 18) & (piece.x < 20)] = pal('5a1c34')[0]
        self.cake.append(put('piece', piece, 0, 0, 0, .12))
        self.dials = {m: put('dial', post_clock(m), 4.30, 1.42, 0, .10) for m in (4, 5, 6)}
        self.box = coffin()
        self.lid = slab('lid', lid(), (0, 0, 0), .05, pixel=P)
        self.lid.rotation_euler = (math.radians(-90), 0, math.radians(90))
        self.lorry = [slab('truck', truck(), (0, 0, 0), 1.9, pixel=P)] + [slab('tw', truck('wheel'), (0, 0, 0), .26, pixel=P) for _ in range(3)]
        self.beam = shine('beam', np.clip(1 - np.hypot((np.mgrid[0:90, 0:200][1] / 200.), (np.mgrid[0:90, 0:200][0] / 45. - 1) * (.35 + .9 * np.mgrid[0:90, 0:200][1] / 200.) ** -1 * 1.15), 0, 1)[..., None] ** 1.8 * np.clip(np.mgrid[0:90, 0:200][1] / 16., 0, 1)[..., None] * np.array((1, .9, .62)), (0, 0, 0), (5.0, 2.2), .85, steps=0)
        # --- people
        self.who = {k: Actor(self, k, q, pixel=P) for k, q in {**self.cast, **self.sellers}.items() if k not in CROWD}
        first = {k: Twin(self, f'{k}0', self.cast[k], pixel=P) for k in CROWD}
        self.many = [Twin(self, f'{mourner(i)}{i + 1}', self.cast[mourner(i)], first=first[mourner(i)], pixel=P, size=.95 + .10 * ((i * 37) % 10) / 10) for i in range(26)]
        self.rims(warm=(1, .74, .42), cold=(.62, .70, 1), face=34, tone=(1, .88, .74))
        self.lamp('head', (0, -1, 1), None, .2, 0, (1, .90, .66))
        self.lamp('crowd', (3.0, -1.9, 3.3), (3.0, 1.6, 1.3), 1.8, 120, (1, .80, .58), True)      # what the street lamps throw back at them
        self.lamp('noon', (-9, -6, 5), (-9, 1, 1), 2.2, 0, (1, .84, .58))
        self.dust = self.scraps('dust', 70, (.62, .50, .40), (0, 0, .1), (1.1, .3, .05), ((1.2, .3, .4), (1.2, -.1, .8)), big=2, g=1.2, drag=2.4)
        self.petals = self.scraps('petals', 80, (.94, .60, .66), (0, 0, .4), (.4, .2, .1), ((.9, .5, .6), (.5, -.1, 1.5)), big=2, g=1.3, drag=2.2, seed=5)
        self.cards = self.scraps('cards', 26, (.94, .90, .80), (0, 0, 1.0), (.5, .3, .3), ((1.1, .4, .7), (1.6, -.2, 1.2)), big=5, g=.7, drag=1.8, seed=7)

    def clear(self, t, x, minute=4, market=False, scare=None):
        for a in (*self.who.values(), *self.many):
            a.hide()
        for o in (*self.lorry, *self.cake, self.beam, *self.beacons[1::2]):    # the zebra lamp on our side stands in front of everybody
            o.hide_render = True
        for m, o in self.dials.items():
            o.hide_render = m != minute
        for f in (self.dust, self.petals, self.cards):
            f(0)
        self.view(x)
        self.life(t, scare, at=(x + .6, .9))
        self.lamps['head'][0].data.energy = 0
        self.lamps['noon'][0].data.energy = 420 * market
        self.lamps['crowd'][0].hide_render = market
        self.lamps['noon'][0].location.x = x - 1.5
        self.lamps['face'][0].location = (x - 1.2, -2.6, 2.2)      # every scene starts with the lamp in the same place
        T_ = pace.now(t)
        for o, k in self.line:
            o.rotation_euler = (math.radians(6 * math.sin(T_ * 2.1 + k) + 3 * math.sin(T_ * 3.7 + k * 2)), 0, math.radians(2 * math.sin(T_ * 1.3 + k)))

    def bear(self, t, x, y=-.10, z=1.34, tip=0., shut=False):
        """The coffin, wherever it is."""
        self.box.location, self.box.rotation_euler = (x, y, z), (0, math.radians(tip), 0)
        self.lid.hide_render = not shut
        self.lid.location = (x - .98, y, z + .41)

    # ---- 5 ----
    def market_(self, t):
        """They come after you in step. They are careful with the flowers."""
        x = -13.9 + 1.75 * t
        self.clear(t, x - .6, market=True, scare=.3)
        h = step(t)
        a = DO['market_']
        X = -13.9 + 1.75 * h
        jump = lambda q: next((min(1, max(0, 1 - ((q - c) / .62) ** 2)) for c in (-12.2, -9.4, -6.8) if abs(q - c) < .62), 0)      # over the flower beds
        up = jump(X)
        self.who['you'].show('jump' if up > .35 else a['you'].at(t), X, .42 * up, .0)
        r = .055 * abs(math.sin(h * 1.7 * 2 * math.pi))
        for i, (dx, y) in enumerate(((-2.28, -.46), (-2.95, -.46), (-3.62, -.46), (-2.50, .34), (-3.15, .34), (-3.80, .34))):      # six carry
            q = X + dx
            self.many[i].show(f'carry{int(h * 1.7 * 8 + 1e-4) % 8}', q, .30 * jump(q), y)
        self.bear(t, X - 3.0, -.06, 1.30 + r + .20 * jump(X - 3.0), tip=2.2 * math.sin(h * 10.7))
        g = X - 1.42
        self.who['gran'].show(a['gran'].at(t, said('flowers')).replace('press', ''), g, .34 * jump(g), -.62)
        for i in range(6, 20):                                     # and all the others behind
            q = X - 4.5 - .36 * (i - 6)
            self.many[i].show(f'run{int(h * 1.7 * 8 + 1e-4) % 8}', q, .30 * jump(q), (-.50, .05, .42)[i % 3])
        for k, sx, m in (('boss', -12.9, 'bow'), ('chief', -10.2, 'bow'), ('learner', -7.4, 'bow')):     # everybody takes off their hat
            self.who[k].show('look' if q_(X, sx) else 'bow', sx, 0, 1.46)
        c = x - .85 - .55 * SM((t - .8) / 1.8)
        self.follow(X - .3 - 1.0 * SM((t - .8) / 1.8), -.2)
        self.look((c, -7.2, 1.20), (c + .12, .4, 1.55), 46 - 3 * SM((t - .8) / 1.8), 5.6, focus=7.2, shake=.006, roll=.5 * math.sin(t * 5.3), t=t)

    def serve(self, x, y, z=0.):
        for o, dx, dy, h in zip(self.cake, (0, -.10, .29), (0, .05, .04), (0, .70, .70)):
            o.hide_render, o.location = False, (x + dx, y + dy, z + h)

    # ---- 7 ----
    def cake_(self, t):
        """The main road. There is no way out, and there is cake."""
        STRIKE = 3.15
        self.clear(t, 3.0, minute=4 if t < STRIKE else 5)
        h = step(t)
        a = DO['cake_']
        near = float(np.interp(h, (0, .30, .45, 1.10, 1.25, 1.90, 2.05), (0, 0, .33, .33, .66, .66, 1)))      # closer, all at the same time
        gone = grow(h, STRIKE + .55, STRIKE + .80)                 # and one step back, all at the same time
        self.who['you'].show(a['you'].at(t), 2.74, 0, -.35)
        self.serve(3.42 + .40 * gone, -.12 + 1.8 * gone, .14 * (gone > .6))
        ring = [(ang, i) for i, ang in enumerate(np.linspace(-28, 208, 15))]
        for ang, i in ring:
            R = 2.45 - .95 * near + 1.0 * gone
            X, y = 3.10 + R * math.cos(math.radians(ang)) * 1.05, -.35 + R * math.sin(math.radians(ang)) * .92
            self.many[i].show('eat' if i in (4, 9) and gone == 0 else a['crowd'][i % 2].at(t), X, .14 * (y > KERB_), y, X < 3.1)
        for i, X in enumerate((1.05, 5.05)):                       # two dark backs close to the camera
            self.many[20 + i].show('stand', X + (.16 if i == 0 else -.16) * near + (-1.2 if i == 0 else 1.2) * gone, 0, -2.35, i == 0)
        self.who['girl'].show(a['girl'].at(t, said('cake')), 4.06 + .40 * gone, .14 * gone, -.50 + 1.8 * gone)
        self.who['vicar'].show(a['vicar'].at(t), 1.98 - .5 * gone, .14 * gone, .05 + 1.3 * gone, True)
        self.bear(t, 5.4, 1.95, .52)
        p, q = SM(t / 2.3), SM((t - STRIKE + .1) / .7)
        L = self.lamps['head'][0]
        L.location, L.data.energy = (-.6, -1.3, .9), 130 * SM((t - STRIKE - .75) / .55)
        self.follow(2.8, -.35)
        self.look((3.12 + .16 * p, -6.6 + .9 * p - .5 * q, 1.35), (3.14 + .16 * p + .1 * q, .3, 1.40 - .12 * p + .52 * q), 48 + 8 * p - 10 * q, 5.6, focus=6.3 - .8 * p + .4 * q, t=t)

    # ---- 8 ----
    def truck_(self, t):
        """Five past three. Somebody pulls your sleeve."""
        HIT = .92
        SLOW = 2.0                                                 # how long the slow part lasts
        self.clear(t, 3.0, minute=5, scare=.25)
        h = step(t)
        a = DO['truck_']
        s = max(t - HIT, 0)
        drive_ = float(np.interp(t, (0, HIT, HIT + SLOW, HIT + SLOW + .5, 6), (-9.6, 1.1, 6.0, 8.05, 8.2)))      # where the nose is
        pull = float(np.interp(t, (0, .62, HIT, HIT + 1.1), (0, 0, .62, 1)))
        pull = 1 - (1 - pull) ** 1.3
        X, y = 2.74 + .80 * pull, -.35 - 1.37 * pull
        lift = .13 * math.sin(math.pi * min(1, max(0, (t - .76) / 1.08)))      # off the ground, and down again before `land`
        self.who['you'].show(a['you'].at(t), X, lift, y, roll=-9 * math.sin(math.pi * min(1, max(0, (t - .75) / 1.15))))
        self.who['girl'].show(a['girl'].at(t), float(np.interp(h, (0, .1, .5), (4.06, 4.02, 3.36))) + .84 * pull, 0, -.50 - 1.30 * pull)
        body, *wheels = self.lorry
        W = 6.6
        for o in self.lorry:
            o.hide_render = False
        jolt = .02 * math.sin(t * 40) * (t < HIT)
        body.location = (drive_ - W / 2, -.95, .10 + jolt)
        for o, k in zip(wheels, (.13, .24, .86)):
            o.location = (drive_ - W + k * W, -1.0, .02)
        self.beam.hide_render = drive_ > 6.5                       # it rolls out of the picture with the truck
        self.beam.location = (drive_ + 2.3, -.98, .10)             # it belongs to the truck: moved on its own, it had a hard edge in the middle of the road
        L = self.lamps['head'][0]
        L.location, L.data.energy = (min(drive_ + .5, 2.6), -1.25, .95), 240 * (t < HIT + .3) * SM(t / .3)
        self.serve(3.82, 1.68, .14)                                # the cake is where they took it
        for i in range(12):                                        # everybody watches from the pavement. They have seen this before
            Xc = .35 + .50 * i + (0, 0, 0, 0, 0, -.06, -.14, .55, .46, .36, .26, .16)[i]
            self.many[i].show(a['crowd'].at(t), Xc, .14, 1.42 + .12 * (i % 2), Xc < 3)
        self.who['vicar'].show('watch', 6.35, .14, 1.32)
        self.bear(t, 8.4, 2.0, .52)
        slow = pace.now(t)
        self.dust(s * (.35 if t < HIT + SLOW else 1), (2.6, -1.1, 0))
        self.petals(s * .45, (3.1, -1.0, .8))
        self.cards(s * .45, (3.2, -1.1, .3))
        k = max(t - HIT - SLOW, 0)
        p = SM((t - .5) / 1.2)
        e = SM((t - HIT - SLOW) / 1.0)
        self.follow(X, y)
        self.lamps['face'][0].location = (X - 1.0, y - 2.2, 2.2)
        self.look((3.20 + .46 * p + .05 * e, -7.0 + .2 * p, 1.20), (3.26 + .48 * p, -.4, 1.50 - .22 * p), 47 + 11 * p - 4 * e, 4.5, focus=float(np.interp(t, (0, .6, 1.3), (6.9, 6.7, 5.3))), roll=-2.2 * math.sin(math.pi * min(1, s / 2.2)) * (s > 0), shake=.03 * math.exp(-s * 3) * (s > 0) + .004 * SM((t - .3) / .5) * (s == 0), t=t)

    # ---- 9 ----
    def ohwell(self, t):
        """Six minutes past. Nobody is angry. Somebody gives you cake."""
        self.clear(t, 3.4, minute=5 if t < .55 else 6)
        h = step(t)
        a = DO['ohwell']
        self.serve(3.92, 1.68, .14)
        self.who['you'].show(a['you'].at(t), 2.72, .14, 1.30, 2.02 < h < 3.5)
        self.who['vicar'].show(a['vicar'].at(t, said('ohwell')), 2.12 if h < 2.0 else 2.16, .14, 1.36, True)
        self.who['girl'].show(a['girl'].at(t), 3.36 - .12 * grow(h, 3.3, 3.6), .14, 1.18)
        self.who['gran'].show(a['gran'].at(t), 5.15, .14, 1.50, True)
        self.who['tall'].show(a['tall'].at(t), .95, .14, 1.62, True)
        for i in range(12):
            X = -.45 + .62 * i
            if 1.6 < X < 3.75 or i in (2, 9):
                continue
            q = a['crowd'][i % 2].at(t)
            self.many[i].show(q, X, .14, 1.86 + .10 * (i % 2), X < 2.6)
        self.bear(t, 6.05, 1.95, .52, shut=True)
        p = SM(t / 5)
        self.follow(2.65, 1.3)
        self.lamps['face'][0].location = (1.7, -1.2, 2.3)
        self.look((2.98 - .30 * p, -5.9 + .9 * p, 1.35), (3.00 - .32 * p, 1.2, 1.46 - .09 * p), 45 + 12 * p, 5.6, focus=7.2 - .9 * p, t=t)


KERB_ = 1.0
q_ = lambda x, sx: abs(x - sx) < .5


# ---------- the long stairs ----------
RISE, RUN, WIDE = .155, .30, 2.6                               # one step


class Stairs(Stage):
    """Down to the main road, the quick way. The town and the sea lie below."""
    air, mood, colors = (.13, .11, .085), (1.35, 1.2, .62), ('1a2a34', '86725a', 'ffdfa0', .16)
    SLOPE = math.degrees(math.atan2(RISE, RUN))
    ground = staticmethod(lambda x: -x * RISE / RUN)

    def more(self):
        super().more()
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', make, poses, P) for k, (make, poses) in CASTING.items()}
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.cuts = dict(post=c('street_lamp_01', size=2.6), pot=c('potted_plant_02', size=.62), pot2=c('potted_plant_04', size=.70), bin=c('metal_trash_can', size=.74), crate=c('wooden_crate_01', wide=.5))
        self.wood = trees.pictures(2, 'olive'), trees.pictures(1, 'rust', house=True)

    def build(self):
        from street import flowers
        from street import town as roofs
        g = self.ground
        # --- the steps
        self.steps = []
        for i in range(-14, 46):
            x = i * RUN
            o = slab('stair', stones(N(RUN) + 2, N(RISE) + 26, STONE, 19, 40 + i % 6, .12), (x + RUN / 2, -1.30, g(x) - RISE - 26 * P), WIDE, pixel=P)
            self.steps.append(o)
        W, H = N(18), N(18 * RISE / RUN + 2.9)                     # the wall the stairs stand on
        s = stones(W, H, STONE, 30, 77, .12)
        y = s.y - np.floor(s.x / N(RUN)) * RISE / P
        s.a = y > 0
        s.c *= .62
        s.tone(np.clip(.5 + (s.blotch(5, 4) - .5) * .6, 0, 1), pal('1c2618', '2c3c22', '445632', '62744a'), .4, s.a & (s.blotch(16, 9) > .64) & (y > 14))      # moss
        for X, words in ((210, ('LOST', 'ONE SHOE')), (560, ('NO', 'HURRY')), (905, ('MAIN ROAD', 'THIS WAY')), (1190, ('LOST', 'ONE SHOE'))):
            k = (abs(s.x - X) < 34) & (abs(y - N(.62)) < 24)
            cy = float(np.median(s.y[k]))
            m = (abs(s.x - X) < 36) & (abs(s.y - cy) < 22)
            s.tone(np.clip(.8 + (s.blotch(6, 3) - .5) * .3, 0, 1), pal('8a7a5c', 'b8a884', 'dccfa8', 'f0e6c8'), .4, m)
            for j, q in enumerate(words):
                s.c[letters(s, q, X, cy - 9 + 17 * j, 12) & m] = pal('3a1410')[0]
        slab('under', s, (-4.2 + 9 - .0, -1.33, g(-4.2) - H * P), .03, pixel=P)
        # --- the wall behind, the houses on it: each one lower than the one before
        r = self.row = town.Row(2.1)
        x = -9.0
        for i, (w, fl, wall, frame, what, sign, st, top) in enumerate(((3.4, 1, 'CLAY', 'blue', 'coats', 'OLD COATS', ('e8e0cc', '3a5a8a'), 'roof'), (3.6, 2, 'OLIVE', 'wood', 'cakes', 'CAKE', ('f4ecd8', 'a84a5a'), 'flat'), (3.4, 1, 'RED', 'plum', 'clocks', 'EARLY CLOCKS', None, 'roof'), (3.8, 2, 'SLATE', 'red', 'masks', '', ('f0e6d0', '7a3a70'), 'roof'),
                                                              (3.4, 1, 'CLAY', 'green', 'cases', 'BAGS', ('e8e0cc', '2a6a4c'), 'flat'), (3.6, 2, 'RED', 'blue', 'teeth', 'TEETH', None, 'roof'), (3.4, 1, 'OLIVE', 'plum', 'cakes', 'BUNS', ('f4ecd8', 'c88a2a'), 'roof'))):
            k, m = len(r.all), len(r.glow)
            e = r.house(x, w, fl, getattr(town, wall), frame, what, sign, st, seed=4 + i * 3, top=top)
            z = g(x + w * .30)
            for o in r.all[k:]:
                o.location.z += z
            r.glow[m:] = [(a, b, c + z, d) for a, b, c, d in r.glow[m:]]
            slab('foot', stones(N(w), N(2.4), STONE, 30, 60 + i, .12), (x + w / 2, 1.35, z - 2.4), 1.0, pixel=P)      # the terrace each house stands on
            top_ = town.plate(N(w), 8, town.SAND, 3, (0, 0), .4, .6)
            slab('lip', top_, (x + w / 2, 1.30, z - 8 * P), 1.05, pixel=P)
            for j, (dx, n) in enumerate(((.5, 'pot'), (w - .45, 'pot2'), (w * .5, 'crate'))):
                slab('thing', self.cuts[n], (x + dx, 1.62, z), .1, pixel=P)
            slab('bloom', flowers(N(.9), N(.30), 20 + i), (x + w * .5, 1.45, z), .03, pixel=P)
            x = e
        for a, b, c, d in r.glow:
            slab_glow(self, a, b, c, d)
        # --- the rail in the middle of the stairs, lamps, flower pots, a bicycle that gave up
        rail_ = Skin(N(14), N(14 * RISE / RUN + 1.0), 3)
        yy = rail_.y - (rail_.x * RISE / RUN)
        rail_.a = (abs(yy - 4) < 3) | (abs(yy - 40) < 1.6) | (rail_.x % 46 < 4) & (yy > 0) & (yy < N(.92))
        rail_.tone(np.clip(.6 + (rail_.blotch(5, 3) - .5) * .5, 0, 1), pal('0c1a18', '18302c', '2c4c46', '4c746a'), .4)
        for X in (-4.6, 9.4):
            slab('railing', rail_, (X + 7, 1.18, g(X + 14) + .03), .05, pixel=P)
        self.front = [slab('railF', rail_, (X + 7, -3.7, g(X + 14) - .75), .05, pixel=P) for X in (-9.0, 5.0)]
        for i, X in enumerate((-4.2, .6, 5.4, 10.2)):
            z = g(math.ceil(X / RUN) * RUN)
            slab('post', town.burning(self.cuts['post']), (X, 1.10, z), .05, pixel=P)
            slab_glow(self, X + .05, 1.02, z + 2.28, 1.6)
            self.lamp(f'post{i}', (X + .05, .84, z + 2.24), None, .06, 16, (1, .70, .40))
        for i, X in enumerate(np.arange(-3.6, 13, 1.35)):
            j = math.floor(X / RUN)
            slab('pot', self.cuts[('pot', 'pot2')[i % 2]], (j * RUN + .15, .86, g(j * RUN)), .08, pixel=P)
        slab('bike', town.bike(), (3.35, 1.5, g(3.9) + .0), .04, pixel=P).rotation_euler.y = math.radians(9)
        slab('arrow', town.aboard(['MAIN ROAD', 'STRAIGHT', 'DOWN'], '1c2c3a', gold=(2,), w=84), (-2.55, .92, g(-2.7)), .06, pixel=P)
        slab('slow', town.aboard(['NO SLEDGES'], '5a1a18', w=92), (8.3, .92, g(8.1) + 1.30), .06, pixel=P)
        pole = Skin(7, N(1.45), 3)
        pole.tone(np.clip(.85 - pole.x / 9, 0, 1), WOOD_, .3)
        slab('slowpole', pole, (8.3, .98, g(8.1)), .05, pixel=P)
        # --- the bunting, the sea, the town below
        for i in range(3):
            b = slab('bunting', town.bunting(N(6.4), 30, 5 + i), (-2.2 + 5.6 * i, .95, g(-2.2 + 5.6 * i) + 2.62), .008, pixel=P)
            b.rotation_euler.y = math.radians(self.SLOPE)
        s = Skin(900, 760, 3)
        k = s.y / 760 / .70
        s.tone(np.clip(k + (s.blotch(60, 4) - .5) * .12, 0, 1), pal('3e6470', '5c8284', '88a094', 'b8b898', 'dcca94', 'f4de9e', 'ffefc0'), .8)
        s.glow[:] = .80
        slab('sky', s, (6, 34, -14), .01, pixel=.05)
        sea = Skin(900, 300, 5)
        lane = np.exp(-((sea.x - 330) / (30 + sea.y * .5)) ** 2)
        sea.tone(np.clip(.55 - sea.y / 700 + (np.repeat(sea.blotch(3, 4)[:, ::6], 6, 1)[:, :900] - .5) * .4 + lane * .6 * (np.repeat(sea.r.random((300, 150)), 6, 1) > .4), 0, 1), pal('2e5660', '4a7a7e', '7aa49a', 'bcc49c', 'ffe8a8'), .5)
        sea.glow[:] = .5
        slab('sea', sea, (6, 33, -15.6), .01, pixel=.05)
        for i, (y, z, c) in enumerate(((24, -11.6, ('8a7a70', 'a89280', 'c4ab8c')), (17, -10.6, ('6a5058', '86666a', 'a4807a')))):
            t = slab('below', roofs(N(26), N(5), 7 + i, pal(*c), pal('ffe2a0')[0], 90, .55), (5, y, z), .05, pixel=P * (1.9, 1.5)[i])
        self.trees = [trees.Tree('stA', self.wood[0], -6.6, 1.2, 'olive', ground=False), trees.Tree('stB', self.wood[1], 12.4, 1.2, 'rust', ground=False)]
        for q, X in zip(self.trees, (-6.6, 12.4)):
            q.lift(g(X)) if hasattr(q, 'lift') else None
        # --- the sledge
        self.box = coffin()
        self.sparks = [fire.Sparks(f'iron{i}', 60, seed=5 + i, speed=2.4, up=.7, life=.6) for i in range(2)]
        self.who = {k: Actor(self, k, q, pixel=P) for k, q in self.cast.items() if k not in CROWD}
        first = {k: Twin(self, f'{k}0', self.cast[k], pixel=P) for k in CROWD}
        self.many = [Twin(self, f'{mourner(i)}{i + 1}', self.cast[mourner(i)], first=first[mourner(i)], pixel=P) for i in range(12)]
        self.petals = self.scraps('petals', 60, (.94, .60, .66), (0, 0, .2), (.3, .2, .1), ((.8, .4, .5), (-.4, -.1, 1.3)), big=2, g=1.3, drag=2.2, seed=5)
        self.lamp('sun', (-7.5, -5, 6), (0, 1, 0), 1.0, 1300, (1, .78, .44))
        self.lamp('sky', (3, -7, 6), (1, 1, 0), 3.5, 620, (.66, .80, 1))
        self.rims(warm=(1, .82, .50), cold=(.66, .80, 1), face=34)

    # ---- 6 ----
    def slide(self, t):
        """There is a quicker way down, and it has a pillow."""
        g, h = self.ground, step(t)
        for a in (*self.who.values(), *self.many):
            a.hide()
        a = DO['slide']
        X = -.6 + 1.95 * h
        ph = (X / RUN) % 2
        you = X
        zy = g(math.floor(you / RUN) * RUN) - .02
        hop = .10 * abs(math.sin(math.pi * X / RUN / 2))
        self.who['you'].show(a['you'].at(t), you, zy + hop, .30)
        s = t                                                      # it comes from behind, is beside you, and stays there
        c = -.6 + 1.95 * t + float(np.interp(t, (0, 1.35, 3.7, 5.2), (-3.4, -.50, -.42, .95)))
        n = c / RUN
        bump = .030 * abs(math.sin(math.pi * n))
        tilt = self.SLOPE + 2.4 * math.sin(n * math.pi * 2)
        self.box.location, self.box.rotation_euler = (c, -.62, g(c) + .11 + bump), (0, math.radians(tilt), 0)
        self.who['tall'].show(a['tall'].at(t, said('comfy')), c - .30, g(c - .30) - .20 + bump * 1.4, -.60, roll=self.SLOPE * .55)
        for i, q in enumerate(self.sparks):
            q.put((t * 1.7 + i * .5) % 1 * .6 if t > .1 else -1, (c + (.7, -.7)[i], -.90, g(c + (.7, -.7)[i]) + .05), floor=g(c + (.7, -.7)[i]) - .10)
        for i in range(12):                                        # the others take the stairs. In step
            q = X - 2.9 - .60 * i
            if q > -7.5:
                self.many[i].show(f'run{int(h * 1.7 * 8 + 1e-4) % 8}', q, g(math.floor(q / RUN) * RUN) + .06 * abs(math.sin(h * 10.7)), (.10, -.35, .5)[i % 3])
        self.who['gran'].show(a['gran'].at(t).replace('_', ''), X - 1.75, g(math.floor((X - 1.75) / RUN) * RUN) + .05 * abs(math.sin(h * 10.7)), .55)
        self.petals((t - .4) if t > .4 else 0, (X - 1.0, -.2, g(X - 1) + .5))
        for q in self.trees:
            q.turn('front'), q.wind(pace.now(t))
        m = -.6 + 1.95 * t
        p = SM((t - 1.0) / 1.6)
        for n_, dx in (('sun', -6.5), ('sky', 3)):
            self.lamps[n_][0].location.x, self.lamps[n_][0].location.z = m + dx, g(m) + 6
        self.follow(X, -.2, g(X))
        self.lamps['face'][0].location = (X - 1.2, -2.8, g(X) + 2.2)
        self.look((m - .35 + .35 * p, -7.2 + .8 * p, g(m) + 1.30), (m - .28 + .35 * p, .4, g(m) + 1.02), 46 + 7 * p, 5.6, roll=-3.5 + 1.0 * math.sin(t * 3.1), focus=6.9 - .8 * p, shake=.010, t=t)


def slab_glow(stage, x, y, z, big):
    v, u = np.mgrid[0:100, 0:100] / 100.
    g = np.clip(1 - np.hypot(u - .5, v - .5) * 2, 0, 1) ** 2.2
    shine('halo', g[..., None] * np.array((1, .72, .38)), (x, y - .04, z), (big, big), .36, steps=0)


# ---------- who does what, and when ----------
_act = lambda who, *beats: Act(CASTING[who][1], *beats)
_all = lambda *beats: Act(MOURN, *beats)
DO = {
    'late': dict(you=_act('you', (0, 'walk*10', .95), (1.95, 'stop', 5)), vicar=_act('vicar', (0, 'pray'), (2.15, 'wait', 4), (2.85, 'late_', 4)), girl=_act('girl', (0, 'stand'), (2.15, 'turn', 4)), gran=_act('gran', (0, 'stand'), (2.15, 'turn', 4)),
                 tall=_act('tall', (0, 'stand'), (2.15, 'turn', 4)), crowd=(_all((0, 'stand'), (2.15, 'turn', 4)), _all((0, 'stand2'), (2.15, 'turn', 4)))),
    'notyet': dict(you=_act('you', (0, 'dead_'), (2.0, 'cold', 6), (4.80, 'off0', 5), (65 / 12, 'back0', 0), (5.70, 'back1', 4)), vicar=_act('vicar', (0, 'wait'), (1.60, 'swap', 3), (1.92, 'watch', 5), (2.95, 'notyet_', 6), (4.30, 'step', 5)),
                   girl=_act('girl', (0, 'gave')), gran=_act('gran', (0, 'turn')), tall=_act('tall', (0, 'turn')), crowd=(_all((0, 'turn'), (5.25, 'step', 4)), _all((0, 'smile'), (5.25, 'step', 4)))),
    'market_': dict(you=_act('you', (0, 'flee*8', 1.7), (1.7, 'run*8', 1.7)), gran=_act('gran', (0, 'run*8', 1.7))),
    'slide': dict(you=_act('you', (0, 'run*8', 1.9), (1.5, 'flee*8', 1.9)), tall=_act('tall', (0, 'ride0'), (.6, 'ride1', 5), (1.15, 'ride0', 5), (1.55, 'comfy_', 6), (3.6, 'ride1', 5), (4.2, 'ride0', 5), (4.8, 'ride1', 5)), gran=_act('gran', (0, 'run*8', 1.7))),
    'cake_': dict(you=_act('you', (0, 'round0'), (.55, 'round1', 5), (1.15, 'round0', 5), (1.75, 'small', 5), (3.75, 'round1', 6)), girl=_act('girl', (0, 'cut_')), vicar=_act('vicar', (0, 'wait'), (2.92, 'swap', 3), (3.25, 'watch', 5)),
                  crowd=(_all((0, 'ring'), (3.20, 'watch', 5)), _all((0, 'ring2'), (3.25, 'watch', 5)))),
    'truck_': dict(you=_act('you', (0, 'round0'), (.62, 'yank', 3), (1.02, 'fly', 5), (1.80, 'land', 4), (2.40, 'low', 7), (3.20, 'shake', 7)), girl=_act('girl', (0, 'cut_'), (.28, 'grab', 4), (.62, 'pull', 3), (1.35, 'tug', 6), (2.20, 'phew', 7), (3.10, 'gave', 6)), crowd=_all((0, 'watch'), (3.3, 'sad', 6))),
    'ohwell': dict(you=_act('you', (0, 'shake'), (2.05, 'hand0', 4), (2.35, 'hand1', 2), (2.6, 'hand0', 2), (2.85, 'hand1', 2), (3.1, 'hand0', 2), (3.42, 'reach', 4), (46 / 12, 'cake', 0), (4.45, 'cake2', 5)), vicar=_act('vicar', (0, 'watch'), (.42, 'swap', 3), (.75, 'ohwell_', 6), (2.0, 'hand0', 4), (2.35, 'hand1', 2), (2.6, 'hand0', 2), (2.85, 'hand1', 2), (3.1, 'hand0', 2), (3.6, 'close', 6)),
                   girl=_act('girl', (0, 'gave'), (2.42, 'take0', 5), (35 / 12, 'take1', 0), (3.08, 'give', 5), (46 / 12, 'given', 0), (4.00, 'take0', 4), (53 / 12, 'take1', 0), (4.50, 'eat0', 4), (4.92, 'eat1', 3)), gran=_act('gran', (0, 'turn'), (.9, 'pack', 7)), tall=_act('tall', (0, 'turn')),
                   crowd=(_all((0, 'eat'), (.9, 'eat_sad', 6), (3.4, 'eat', 6)), _all((0, 'watch'), (1.1, 'sad', 6)))),
    'again': dict(you=_act('you', (0, 'cake2'), (1.0, 'cake', 5), (4.1, 'cake2', 6)), girl=_act('girl', (0, 'eat0'), (.45, 'eat1', 4), (.95, 'eat0', 4), (1.45, 'eat1', 4), (3.2, 'eat0', 4), (3.7, 'eat1', 4)),
                  driver=_act('driver', (0, 'sit'), (2.95, 'up', 5), (4.35, 'oh', 4)), vicar=_act('vicar', (0, 'pray'), (2.55, 'wait', 4), (3.35, 'late_', 4)), gran=_act('gran', (0, 'stand'), (2.55, 'turn', 4)), tall=_act('tall', (0, 'stand'), (2.55, 'turn', 4)),
                  crowd=(_all((0, 'stand'), (2.55, 'turn', 4)), _all((0, 'stand2'), (2.55, 'turn', 4))))}

T, SHOTS = [0], []                                              # each shot and how long it lasts
for _long, _place, _what in ((4.9, Yard, 'late'), (4.5, Yard, 'photo_'), (6.0, Yard, 'card_'), (6.3, Yard, 'notyet'), (5.0, Lane, 'market_'), (5.2, Stairs, 'slide'), (4.5, Lane, 'cake_'), (4.2, Lane, 'truck_'), (5.4, Lane, 'ohwell'), (5.4, Yard, 'again')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), _place, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])
SHOTS = PACE.shots(SHOTS)

say = lambda shot, t, *a, **k: voice.say(AT[shot] + t, *a, **k)
LINES = PACE.lines([
    say('late', 3.0, 'late', "YOU'RE LATE.", .20, 'near'),
    say('photo_', .15, 'what', 'FOR WHAT?', .20, 'near'),
    say('card_', .20, 'funeral', 'YOUR FUNERAL.|FIVE PAST THREE.', .20, 'near', words=(0, 2.86)),
    say('notyet', .15, 'notdead', "I'M NOT DEAD!", .20, 'near', db=2),
    say('notyet', 3.05, 'notyet', 'NOT YET.', .20, 'near'),
    say('market_', 1.45, 'flowers', 'MIND THE FLOWERS!', .20, 'near', db=1),
    say('slide', 1.65, 'comfy', "IT'S VERY COMFY!", .20, 'near', db=1),
    say('cake_', .75, 'cake', 'WE ALREADY|CUT THE CAKE!', .20, 'near'),
    say('ohwell', .85, 'ohwell', 'OH WELL.', .20, 'near'),
    say('again', 3.45, 'late2', "YOU'RE LATE.", .20, 'near')])
NAMES = {q['name']: i for i, q in enumerate(LINES)}
ROOMS = {'Yard': 'stone', 'Lane': 'street', 'Stairs': 'street'}


def cues():
    """Every sound and the moment it belongs to. One clear sound for one thing you see, and nearly silence between them."""
    from soundtrack import bed, cue
    at = lambda shot, t, name, *a, **k: cue(AT[shot] + t, name, *a, **k)
    foot = lambda shot, t, i, db=-3., **k: at(shot, t, f'gravel_{i % 4 + 1}', 'foley', db, cut=.40, label='step on gravel', **k)
    road = lambda shot, t, i, db=-4., **k: at(shot, t, f'run_{i % 8 + 1}', 'foley', db, cut=.30, label='step', **k)
    fifty = lambda shot, t, db=0., **k: at(shot, t, 'gravel_1', 'hit', db, with_=[cue(.015, 'gravel_3', 'foley', db - 2, pan=.4), cue(.03, 'gravel_2', 'foley', db - 2, pan=-.4), cue(.01, 'body_3', 'hit', db - 5)], label='fifty people, one step', **k)
    out = [bed(AT['late'], AT['market_'], 'e_wind', -46), bed(AT['market_'], AT['slide'], 'town', -44), bed(AT['slide'], AT['cake_'], 'gulls', -44), bed(AT['cake_'], AT['again'], 'town', -50), bed(AT['again'], T[-1], 'e_wind', -46)]
    # a church bell. You walk by. They turn
    out += [at('late', .04, 'toll_1', 'hit', -3, anchor='start', cut=1.7, fade_out=.8, label='church bell'), foot('late', .32, 0), foot('late', .85, 1), foot('late', 1.38, 2), foot('late', 1.90, 3, -5),
            fifty('late', 2.28, 1), at('late', 2.62, 'flap_1', 'foley', -5, label='crows fly off'), at('late', 4.35, 'crow_1', 'foley', -9, pan=.4, label='a crow')]
    # your photo, and a coffin
    out += [foot('photo_', 1.75, 1, -7), foot('photo_', 2.30, 3, -7), at('photo_', 3.15, 'creak_2', 'foley', -5, cut=.8, label='the coffin creaks'), at('photo_', 4.05, 'crow_2', 'foley', -13, anchor='start', cut=.8, fade_out=.3, pan=-.5, label='crows, far away')]
    # the card, and the clock
    out += [at('card_', 4.30, 'crumple_2', 'paper', -7, cut=.4, label='she gives you the card'), at('card_', 5.05, 'tick_1', 'foley', -2, label='church clock'), at('card_', 5.60, 'tick_2', 'foley', -3, label='church clock')]
    # not yet
    out += [at('notyet', 2.05, 'latch_2', 'foley', -6, cut=.3, label='his watch opens'), at('notyet', 2.45, 'tick_1', 'foley', -7, label='his watch'), at('notyet', 2.80, 'tick_2', 'foley', -8, label='his watch'),
            foot('notyet', 4.55, 2, 1), fifty('notyet', 5.45, 3), at('notyet', 5.62, 'flap_2', 'foley', -6, label='crows fly off'), foot('notyet', 5.95, 0, -4), at('notyet', 5.42, 'crumple_3', 'paper', -6, cut=.22, label='the card slips out of your hand')]
    # in step, through the market
    n = 1 / 1.7 / 2
    out += [road('market_', .10 + n * i, i, -3 + (i % 2)) for i in range(16)]
    out += [at('market_', .42, 'whoosh_1', 'whoosh', -7, label='over the first bed'), at('market_', 2.02, 'e_leaves', 'foley', -5, cut=.5, label='over the second'), at('market_', 3.52, 'cloth_1', 'foley', -4, label='washing')]
    # the quick way down
    out += [at('slide', .05, 'stairs_1', 'vehicle', -5, anchor='start', cut=5.1, fade_in=.15, fade_out=.15, label='a coffin on stairs')]
    out += [at('slide', .30 + .62 * i, f'wood_{i % 3 + 1}', 'hit', -5 - 3 * (2 <= i <= 4), cut=.5, label='bump') for i in range(8)]
    # closer
    out += [fifty('cake_', .42, -3), fifty('cake_', 1.22, -4), fifty('cake_', 2.02, -5), at('cake_', 3.15, 'toll_1', 'hit', 1, cut=1.3, fade_out=.5, label='five past three'), fifty('cake_', 3.82, 0)]
    # five past three
    out += [at('truck_', .10, 'horn_1', 'hit', 2, anchor='start', cut=.82, pitch=-5, fade_out=.05, label='horn'), at('truck_', .62, 'cloth_1', 'foley', 0, label='she grabs your sleeve'), at('truck_', 1.00, 'truck_1', 'hit', 3, cut=2.3, fade_out=.7, pitch=-3, label='the truck'),
            at('truck_', 2.98, 'skid_2', 'hit', -4, anchor='start', cut=.60, fade_out=.10, label='brakes'), at('truck_', 3.62, 'air_1', 'foley', -4, cut=.7, fade_out=.2, label='air brakes')]
    # oh well
    out += [at('ohwell', .55, 'tick_1', 'foley', -3, label='six minutes past'), at('ohwell', 2.20, 'cloth_1', 'foley', -6, cut=.4, label='handshake'), at('ohwell', 3.86, 'plate_1', 'foley', -1, label='cake'), at('ohwell', 4.95, 'munch_1', 'foley', -5, cut=.5, fade_out=.1, label='she eats')]
    # next, please
    out += [at('again', .45, 'munch_1', 'foley', -4, cut=.5, fade_out=.1, label='she eats'), at('again', 1.45, 'plate_1', 'foley', -9, cut=.4, label='plate'), fifty('again', 2.68, 1), at('again', 2.95, 'flap_3', 'foley', -6, label='crows fly off'),
            at('again', 4.45, 'e_plate_1', 'foley', -5, cut=.5, label='his cup'), at('again', 4.85, 'toll_1', 'hit', -7, anchor='start', cut=.55, fade_out=.1, label='church bell')]
    # what else you would hear if you stood there
    bird = lambda shot, t, db=-14, **k: at(shot, t, 'gulls', 'foley', db, anchor='start', cut=1.4, fade_in=.2, fade_out=.5, label='birds', **k)
    out += [bed(AT['photo_'], AT['market_'], 'e_wind', -46), bed(AT['ohwell'], AT['again'], 'town', -50), at('late', 2.62, 'e_leaves', 'foley', -8, label='fifty coats turn'), at('late', 2.80, 'gasps_3', 'voice', -13, label='fifty people'),
            at('photo_', .75, 'gasp_1', 'voice', -12, label='you see yourself'), bird('photo_', 2.6, pan=-.5), at('card_', .25, 'crumple_1', 'paper', -8, cut=.4, label='she unfolds it'), at('card_', 5.35, 'toll_1', 'hit', -10, cut=1., fade_out=.3, label='the church clock'),
            at('notyet', .35, 'cloth_1', 'foley', -7, label='your arms'), at('notyet', 3.12, 'tick_1', 'foley', -4, label='watch'), at('notyet', 3.60, 'tick_2', 'foley', -4, label='watch'), at('notyet', 5.95, 'whoosh_low', 'whoosh', -5, label='fifty people, one step'),
            at('market_', 1.15, 'screams_1', 'voice', -12, pan=.4, label='the people at the market'), at('market_', 2.9, 'bike_1', 'foley', -13, cut=1.2, fade_out=.3, pan=-.5, label='a bicycle in the way'), at('market_', 4.05, 'dog_1', 'voice', -13, pan=.5, label='a dog joins in'),
            at('slide', 1.05, 'clang_2', 'foley', -13, label='the handles'), at('slide', 2.5, 'whoosh_3', 'whoosh', -7, label='past you'), at('slide', 4.3, 'whoosh_1', 'whoosh', -7, label='down'),
            at('cake_', .9, 'murmur', 'voice', -16, anchor='start', cut=3.4, fade_in=.4, fade_out=.5, label='they close in'), at('ohwell', 1.05, 'sigh_2', 'voice', -9, label='what a pity'), at('ohwell', 2.7, 'murmur', 'voice', -17, anchor='start', cut=3., fade_in=.5, fade_out=.6, label='small talk'),
            at('again', 2.05, 'sigh_1', 'voice', -9, pan=.3, label='he sits down'), at('again', 3.05, 'gasps_3', 'voice', -13, label='fifty people')]
    return PACE.cues(out)


def music():
    """An organ, until fifty people turn round. Then somebody runs. Cake is a quiet thing."""
    from music import tune
    s = lambda shot, t: AT[shot] + t
    return [tune(0, s('late', 2.52), 'organ', -1, end='cut', room='church'), tune(s('photo_', .9), s('card_', 4.75), 'organ', -5, at=6, fade=(1.2, 1.4)),
            tune(s('notyet', 2.3), s('notyet', 4.45), 'threat', -7, at=2, fade=(.8, .3)), tune(s('market_', 0), s('truck_', .12), 'bearing', 1, end='cut'),
            tune(s('ohwell', 1.75), s('again', 2.60), 'sunday', -3, end='cut', fade=(.6, .3), room='church')]
