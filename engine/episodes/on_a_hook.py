"""Suitcase on a hook: a red suitcase hangs in the street, and the rope goes up into the clouds. Do not touch it."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np

import company
import cutouts
import folk
import pace
import props
import town
import trees
import voice
from acting import Act, arm, pose, seated, stand
from company import F, S, Line, cycle, each, grow, hand, hold, step, swing, track
from pixel import Skin, pal, slab
from robbing_the_bank import Robber
from stage import N, P, SM, Actor, Bits, Stage, planks, shine, stones
from town import letters

FILM = os.path.basename(__file__)[:-3]
WHO = town.people()
said = lambda name, rest='press': voice.mouth(FILM, LINES[NAMES[name]], 0, rest)
A = np.array
GREYS = pal('161c26', '2c3642', '4c5864', '74808a', 'a0aab0', 'ccd2d2')
YELLOW = pal('6b3410', 'a8590f', 'd9860f', 'f2ad1f', 'ffd35a')
WHITE = pal('8a8c94', 'b8bcc0', 'e0e2e0', 'ffffff')


# ---------- things ----------
def knitting():
    """It has got long. Nobody up here is in a hurry."""
    s = Skin(26, 150, 3)
    x, y = s.x, s.y
    s.a = (y > 8) & (x > 5) & (x < 21) | (abs(y - 6 - (x - 13) * .25) < 1) | (abs(y - 6 + (x - 13) * .25) < 1)
    c = pal('8a2a24', 'c84a34', 'e8b84a', '2e7a74', 'e8dcc0', '5a4a8a')
    s.c[:] = c[((y - 8) // 17) % 6]
    s.c *= (.82 + .18 * (((x + y // 2) % 4) < 2))[..., None]
    s.c[y < 9] = pal('c8ccd0')[0]
    fringe = (y > 144) & (x % 3 == 0)
    s.a &= ~fringe
    return s


def pencil():
    s = Skin(7, 22, 2)
    s.a = (abs(s.x - 3) < 2) & (s.y > 4) | (abs(s.x - 3) < (s.y - 0) * .5) & (s.y < 5)
    s.c[:] = pal('e8b83a')[0]
    s.c[s.y < 5], s.c[s.y > 18], s.c[s.y < 2] = pal('e8d0a0')[0], pal('d8685a')[0], pal('1a1620')[0]
    return s


def hook():
    """Big, clean and patient."""
    s = Skin(30, 62, 3)
    x, y = s.x - 13, s.y
    ring = (np.hypot(x, y - 6) < 6) & (np.hypot(x, y - 6) > 2.6)
    shaft = (abs(x) < 2.2) & (y > 10) & (y < 44)
    bow = (np.hypot(x - 6, y - 43) < 10.5) & (np.hypot(x - 6, y - 43) > 5.6) & (y > 41)
    barb = (x > 11) & (x < 17) & (y > 28) & (y < 44) & (abs(x - 14) < (y - 27) * .4)
    s.a = ring | shaft | bow | barb
    s.tone(np.clip(.75 - x / 30 + (s.blotch(4, 3) - .5) * .3, 0, 1), pal('1e2632', '3a4652', '5c6874', '84909a', 'b8c0c4'), .3)
    s.rough[:] = .55
    return s


def note(rows, w=54, h=34, ink='1a1620', ground=('c8b888', 'ece0b8', 'fff8dc')):
    s = Skin(w, h, 3)
    s.tone(np.clip(.7 + (s.blotch(8, 3) - .5) * .4 - (s.y > h - 4) * .3, 0, 1), pal(*ground), .3)
    for i, r in enumerate(rows):
        s.c[letters(s, r, w / 2, h * (i + .5) / len(rows), (h - 8) / len(rows))] = pal(ink)[0]
    return s


def cone():
    s = Skin(58, 96, 3)
    x, y = s.x - 29, s.y
    wafer = (y > 44) & (abs(x) < (96 - y) * .38)
    s.a = wafer
    s.tone(np.clip(.6 - x / 60 - .35 * (((x + y) % 9 < 1.5) | ((x - y) % 9 < 1.5)), 0, 1), pal('5a3010', '9a5c20', 'd09038', 'f4c468'), .3, wafer)
    for X, Y, R, c in ((-11, 32, 15, ('8a3a52', 'd0688a', 'f2a0b8', 'ffd4e0')), (12, 32, 15, ('6a5a3a', 'b8a068', 'ecd8a0', 'fff4d0')), (0, 16, 15, ('2a5a52', '4a9a88', '8ad0bc', 'c8f4e4'))):
        q = np.hypot(x - X, y - Y) < R
        s.a |= q
        s.tone(np.clip(1.05 - np.hypot(x - X + 4, y - Y + 5) / R * .7, 0, 1), pal(*c), .35, q)
    drip = (abs(x + 17) < 2) & (y > 40) & (y < 58)
    s.a |= drip
    s.c[drip] = pal('f2a0b8')[0]
    return s


def sofa():
    s = Skin(168, 74, 3)
    x, y = s.x, s.y
    back = (y < 50) & (x > 10) & (x < 158) & ~((y < 4) & ((x < 15) | (x > 153)))
    seat = (y > 34) & (y < 60) & (x > 8) & (x < 160)
    arms = ((x < 22) | (x > 146)) & (y > 20) & (y < 64) & ~((y < 24) & ((x < 4) | (x > 164)))
    legs = (y > 62) & ((abs(x - 16) < 3) | (abs(x - 152) < 3))
    s.a = back | seat | arms | legs
    s.tone(np.clip(.62 - y / 200 + .22 * (((x // 12 + y // 10) % 2) == 0) + (s.blotch(7, 3) - .5) * .25 - .4 * (abs(x - 84) < 1) * (y > 34), 0, 1), pal('1c3a34', '2e5c50', '4a8a74', '7cb89c'), .35)
    s.tone(np.clip(.8 - (y - 34) / 60, 0, 1), pal('24483e', '3c7060', '64a088', 'a0d4b8'), .3, seat & (y < 46))
    s.c[legs] = pal('3a2010')[0]
    cush = (np.maximum(abs(x - 44 - (y - 34) * .2) / 15, abs(y - 34) / 12) < 1)
    s.tone(np.clip(.8 - (y - 24) / 30, 0, 1), pal('8a3a14', 'd07024', 'f4b050'), .3, cush)
    return s


def stop_():
    """Line 7. It is late."""
    s = Skin(64, 214, 3)
    x, y = s.x - 32, s.y
    s.a = (y < 54) & (abs(x) < 30) | (abs(x) < 2.4)
    s.tone(np.clip(.7 - x / 20, 0, 1), pal('3a444e', '6a7680', 'a8b2b8'), .3)
    q = (y < 54) & (abs(x) < 30)
    s.tone(np.clip(.7 + (s.blotch(9, 3) - .5) * .3, 0, 1), pal('8a1c18', 'c8342a', 'e85a44'), .3, q)
    s.c[letters(s, 'BUS 7', 32, 16, 16)] = 1
    s.c[letters(s, 'LATE', 32, 38, 13)] = pal('ffd870')[0]
    return s


def island(w=250, h=60):
    """The piece of pavement that came along."""
    s = Skin(w, h, 5)
    x, y = s.x, s.y
    edge = 12 + 30 * (1 - abs(x - w / 2) / (w / 2)) ** .6 + 7 * (s.blotch(9, 4) - .5)
    s.a = y < edge
    s.tone(np.clip(.5 + (s.blotch(8, 3) - .5) * .7 - y / 120, 0, 1), pal('2a1c16', '4a3222', '6e4e34', '94704c'), .4)
    s.tone(np.clip(.7 - .4 * (x % 34 < 2) + (s.blotch(12, 6) - .5) * .3, 0, 1), pal('58606a', '868e96', 'b4babc', 'd8dad6'), .3, y < 9)
    r = np.random.default_rng(3)
    for _ in range(9):
        X = r.integers(20, w - 20)
        s.a |= (abs(x - X - 3 * np.sin(y * .3)) < 1) & (y < edge + 14)
    return s


def many_ropes(seed, w=900, h=700, n=30, tone=('7a90a0', 'a4b4ba')):
    """Hundreds of them, further and further away."""
    s = Skin(w, h, seed)
    s.a[:] = False
    r = np.random.default_rng(seed)
    for i in range(n):
        X, Z = r.integers(10, w - 10), r.integers(60, h - 60)
        s.a |= (abs(s.x - X) < 1) & (s.y < Z)
        x, y = s.x - X, s.y - Z
        k = i % 7
        s.a |= [(abs(x) < 8) & (y >= 0) & (y < 12), (np.hypot(x, y - 6) < 7), (abs(x) < 14) & (y >= 4) & (y < 9) | (abs(abs(x) - 12) < 2) & (y >= 0) & (y < 14), (abs(x) < (22 - y) * .4) & (y >= 0) & (y < 22),
                (abs(x) < 5) & (y >= 0) & (y < 20), (abs(np.hypot(x - 6, y - 8) - 5) < 1.2) | (abs(np.hypot(x + 6, y - 8) - 5) < 1.2) | (abs(x) < 6) & (abs(y - 4) < 1), (abs(x) < 3) & (y >= 0) & (y < 16) | (abs(x) < 9) & (y > 14) & (y < 18)][k]
    s.tone(np.clip(.4 + (s.blotch(30, seed) - .5) * .5, 0, 1), pal(*tone), .5)
    s.glow[:] = .42
    return s


def ruler(long=3.7):
    """For fish, mostly."""
    w, h = N(long), 30
    s = Skin(w, h, 3)
    x, y = s.x, s.y
    s.tone(np.clip(.7 + (s.blotch(30, 3) - .5) * .3 + .10 * np.sin(y * 1.1 + x * .02) - y / h * .25, 0, 1), pal('6a4012', 'b07a26', 'e0b04c', 'fadc8c'), .3)
    s.c[(y < 7) & (x % 8 < 1) | (y < 12) & (x % 40 < 1)] = pal('2a1810')[0]
    for i in range(1, w // 40 + 1):
        s.c[letters(s, str(i), i * 40, 20, 12)] = pal('2a1810')[0]
    k = N(2.86)
    s.c[abs(x - k) < 2] = pal('d8281c')[0]
    s.c[(x > k + 2)] = s.c[(x > k + 2)] * A((.75, 1.0, .72))
    return s


def hull(w=N(8.4), h=N(1.75)):
    """An old rowing boat from the side. LUCKY."""
    s = Skin(w, h, 3)
    x, y = (s.x - w / 2) / (w / 2), s.y / h
    top = .10 + .10 * (1 - np.abs(x)) - .16 * np.abs(x) ** 4
    s.a = (y > top) & (np.abs(x) < 1 - .30 * np.clip(y - .1, 0, 1) ** 1.6)
    s.tone(np.clip(.62 - .45 * y + (s.blotch(20, 3) - .5) * .25 - .32 * ((s.y % 22) < 2), 0, 1), pal('10202a', '1e3a48', '2e5866', '4a7e88', '7aaab0'), .4)
    rim = s.a & (y < top + .075)
    s.tone(np.clip(.8 - (y - top) * 6, 0, 1), pal('4a2a12', '80501e', 'b8823a', 'e4b868'), .3, rim)
    q = letters(s, 'LUCKY', w * .74, h * .46, 34)
    s.c[q & s.a] = pal('f0e4c0')[0]
    s.a[s.y > h - 2] = False
    return s


def bit():
    """As much as two hands can tear off."""
    s = Skin(26, 22, 3)
    x, y = s.x - 12.5, s.y
    s.a = (abs(x) < 12.5 - .10 * (y - 11) ** 2 * .6) & (y > 1) & (y < 21)
    s.tone(np.clip(.8 - y / 14, 0, 1), pal('8a4a14', 'c87c28', 'eab050', 'ffdc90'), .3, y < 9)
    s.c[(y > 8) & (y < 11)] = pal('5a9a34')[0]
    s.c[(y > 10) & (y < 13)] = pal('d8452e')[0]
    s.tone(np.clip(.7 + (s.blotch(3, 3) - .5) * .8, 0, 1), pal('2a120a', '5a2a14', '8a4a24'), .3, (y > 12) & (y < 17))
    s.c[y > 16] = pal('dca048')[0]
    return s


def burger(bites=0, w=206, h=146):
    """As big as a car, and still warm."""
    s = Skin(w, h, 3)
    x, y = s.x - w / 2 + .5, s.y
    r = np.random.default_rng(4)
    s.a[:] = False
    top = (y < 62) & ((x / 98) ** 2 + ((y - 62) / 56) ** 2 < 1)
    s.a |= top
    s.tone(np.clip(1.02 - np.hypot(x / 110 + .25, (y - 14) / 66) * .72 + (s.blotch(9, 3) - .5) * .16, 0, 1), pal('6a3008', 'a85a14', 'd98a2a', 'f4b752', 'ffe09a'), .35, top)
    for _ in range(46):                                            # sesame
        a, b = r.uniform(-.86, .86), r.uniform(.12, .92)
        X, Y = a * 94 * math.sqrt(1 - (1 - b) ** 2), 62 - 54 * (1 - b)
        q = (np.hypot((s.x - w / 2 - X) / 3.4, (y - Y) / 1.9) < 1) & top
        s.c[q] = pal('fff0c0')[0]
        s.c[q & (y > Y)] = pal('e4b868')[0]
    wave = 5 * np.sin(x * .16) + 3 * np.sin(x * .37 + 1)
    leaf = (y > 58) & (y < 72 + wave) & (abs(x) < 101 - .02 * (y - 64) ** 2)
    s.tone(np.clip(.75 - (y - 58) / 26 + (s.blotch(4, 5) - .5) * .4, 0, 1), pal('1e4a14', '3c7a22', '6cae3a', 'aede6a'), .35, leaf)
    for k in range(5):
        q = (y > 66) & (y < 79) & (abs(x - (k - 2) * 39) < 19.4)
        s.tone(np.clip(.8 - (y - 66) / 18, 0, 1), pal('6a1410', 'b02c20', 'e0543c', 'ff9474'), .3, q & ~(leaf & (y < 70 + wave * .5)))
        s.a |= q
    cheese = (y > 77) & (y < 84 + 13 * np.clip(np.sin(x * .072 + .8), 0, 1) ** 3) & (abs(x) < 97)
    meat = (y > 81) & (y < 110) & (abs(x) < 96 - .05 * (y - 95) ** 2)
    s.a |= leaf | cheese | meat
    s.tone(np.clip(.62 - (y - 81) / 60 + (s.blotch(5, 7) - .5) * .8, 0, 1), pal('1e0c08', '40200f', '6c3a1a', '9a5c2c', 'c08848'), .4, meat)
    s.tone(np.clip(.95 - (y - 77) / 40, 0, 1), pal('b86a10', 'eca020', 'ffc83c', 'ffe88a'), .3, cheese)
    low = (y > 107) & (y < 138) & (abs(x) < 94 - .035 * np.maximum(y - 116, 0) ** 2)
    s.a |= low
    s.tone(np.clip(.86 - (y - 107) / 34 + (s.blotch(8, 9) - .5) * .14, 0, 1), pal('6a3008', 'a85a14', 'd98a2a', 'f4b752', 'ffe09a'), .35, low & (y > 109))
    s.glow[:] = .16
    if bites:                                                      # one from each side, with teeth
        for side in (-1, 1):
            for a, b, R in ((104, 70, 25), (98, 100, 22), (106, 44, 18)) if bites > 1 else ((106, 82, 20),):
                s.a &= ~(np.hypot(x - side * a, y - b) < R + 1.6 * np.sin(np.arctan2(y - b, x - side * a) * 9))
    return s


# ---------- people ----------
SOCK = pal('7a2a24', 'c04a3a', 'e88a6a')


class OneShoe(Robber):
    """He knows where the other one is. He is not going back for it."""
    def shoe(self, c):
        self.first = not getattr(self, 'first', False)
        return folk.knit(SOCK, 5, ((.30, .44, pal('d8d0c0', 'f0e8d8', 'ffffff')),)) if self.first else super().shoe(c)

    def sole(self):
        self.other = not getattr(self, 'other', False)
        return folk.cloth(SOCK, 5, .3) if self.other else super().sole()


THINGS = {'gran': (('knit', knitting),), 'man': (('pencil', pencil), ('bit', bit)), 'you': (('bit', bit),)}
PEOPLE = {
    'you': S(), 'gran': WHO['gran'], 'boss': WHO['boss'], 'kid': WHO['kid'], 'examiner': WHO['examiner'],
    'man': S(skin='fair', hair=pal('2a2430', '453b48', '675965', '8f7f86', 'bdaea9'), iris=('22324a', '5f8fc0'), locks=folk.swept, seed=9, coat=pal('39435a', '5a6680', '8290a8', 'aab7ca', 'd2dce8'),
             trousers=pal('2c3549', '465269', '68768f', '8f9cb2'), shoes=pal('0b0b10', '1c1a22', '3a3640', '7a7480')),
    'giant': S(skin='fair', coat=YELLOW, shirt=pal('2a3a4a', '46607a', '7090a8'), hair=pal('7a7a80', 'a8a8a8', 'd0d0cc', 'f0eee6', 'ffffff'), locks=folk.swept, beard=True, age=1, seed=61, hat=S(kind='bowler', colors=YELLOW), body=S(wide=1.12, belly=.6, chest=.4))}
person = company.maker(PEOPLE, THINGS, {'man': OneShoe})
eats = lambda yaw, **q: S(**hold('bit', yaw, 'LR', (0, -.05, .02)), **q)
UP = lambda i=0, **q: S(yaw=20, lean=0, nod=-14, hips=.70, arms={'L': arm(176, 5, 10, 0, 0), 'R': arm(172, 7, 12, 0, 0)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.10, -.16 + .30 * i, .10), 'R': (-.10, .16 - .30 * i, .06)}, toes={'L': -30, 'R': -34},
                        cloth=(.05, .03 - .06 * i), hair=(.02, 0), **q)
FALL = lambda i=0: S(yaw=-24, lean=-10, nod=-12, tilt=8, hips=.70, arms={'L': arm(150, 40, 24 + 20 * i, 0, 0), 'R': arm(128, 50, 44 - 20 * i, 0, 0)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.14, -.30 + .16 * i, .34), 'R': (-.14, .16 - .2 * i, .22)}, toes={'L': 10, 'R': -40},
                     cloth=(-.08, .04), hair=(-.05, 0))
YOU = {
    **cycle('walk', 10, lambda ph: pose(folk.walk(ph, .19), yaw=76, nod=6), F('tired')),
    'stop': (stand(1, yaw=62, nod=-6, look=0), F('confused')),
    'up': (stand(-1, yaw=54, nod=-30, lean=-5), F('confused', 'oo')),
    **each('whose', stand(1, yaw=24, look=6, nod=0, tilt=6, L=arm(22, 40, 80, -50, -60), R=arm(14, 34, 70, -46, -60), lc=.1, rc=.1), F('confused')),
    'who': (stand(-1, yaw=58, look=10, lean=4, nod=-2, shrug=.02), F('suspicious')),
    'finger0': (stand(1, yaw=66, lean=6, nod=-2, R=arm(52, 6, 82, 14, 10), L=arm(8, 8, 34, 14), rc='point'), F('sly')),
    'finger1': (stand(1, yaw=66, lean=13, nod=-6, sway=(0, -.05), R=arm(82, 4, 22, 6, 10), L=arm(-14, 14, 34, 10), rc='point'), F('hopeful')),
    'tight': (stand(1, yaw=58, lean=8, nod=-26, shrug=.04, R=arm(84, 4, 20, 6, 10), L=arm(6, 24, 60, 0), rc='point', lc='spread'), F('shock', 'press')),
    'grab': (S(yaw=62, lean=-6, nod=-18, hips=.70, arms={'L': arm(120, 8, 40, 10, 0), 'R': arm(126, 8, 36, 10, 0)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.10, .02, .03), 'R': (-.10, .20, .10)}, toes={'L': -30, 'R': -44}), F('shock')),
    'hang0': (UP(0), F('terror')), 'hang1': (UP(1), F('panic', 'grit')),
    'hangsee': (UP(.3, look=34, tilt=5), F('shock', 'oo')), 'hangnod': (UP(.7, look=30), F('nervous', 'smile')), 'hangup': (UP(.5, look=-6), F('scared')),
    'fall0': (FALL(0), F('terror')), 'fall1': (FALL(1), F('panic')),
    'lie': (S(yaw=90, lean=0, nod=-4, hips=.70, arms={'L': arm(4, 3, 6), 'R': arm(4, 3, 6)}, curl={'L': 'rest', 'R': 'rest'}, feet={'L': (.06, -.02, 0), 'R': (-.06, .01, 0)}), F('scared')),
    'lie2': (S(yaw=90, lean=0, nod=10, look=-20, hips=.70, arms={'L': arm(4, 3, 6), 'R': arm(4, 3, 6)}, curl={'L': 'rest', 'R': 'rest'}, feet={'L': (.06, -.02, 0), 'R': (-.06, .01, 0)}), F('nervous', 'smile')),
    'situp': (seated(top=.40, floor=None, yaw=40, twist=-8, look=-30, lean=8, nod=-10, L=arm(-10, 26, 24, 0, 60), R=arm(-10, 26, 24, 0, 60)), F('shock', 'oh')),
    **each('hey', seated(top=.40, floor=None, yaw=40, twist=-14, look=-24, lean=2, nod=-26, shrug=.02, L=arm(-18, 40, 82, 62), R=arm(-18, 40, 82, 62), lc='fist', rc='fist'), F('angry')),
    'land': (S(yaw=-24, lean=30, nod=-14, hips=.40, arms={'L': arm(40, 50, 40), 'R': arm(36, 54, 40)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.20, -.22, 0), 'R': (-.18, .06, 0)}, cloth=(.06, 0), hair=(-.05, 0)), F('knocked')),
    'sit': (seated(top=.30, yaw=60, twist=-26, look=-10, lean=12, nod=8), F('knocked', 'press')),
    'turn': (seated(top=.30, yaw=60, twist=-14, look=6, lean=10, nod=-4), F('sad', 'press')),
    **each('small', seated(top=.30, yaw=60, twist=-22, look=-10, lean=16, nod=16, slope=4, L=arm(30, 6, 52, 34, 40), R=arm(30, 6, 56, 34, 40)), F('sad'), .8),
    'mark': (seated(top=.30, yaw=60, twist=-6, look=18, lean=6, nod=-10), F('confused', 'oo')),
    'shadow': (stand(1, yaw=20, nod=-32, lean=-6), F('scared', 'press')),
    'burger': (stand(-1, yaw=56, nod=-8, lean=-4, L=arm(16, 20, 60, 0, 20), R=arm(12, 20, 60, 0, 20)), F('shock', 'oo')),
    'eye': (stand(-1, yaw=40, look=38, nod=0, L=arm(4, 10, 24, 10), R=arm(4, 10, 24, 10)), F('sly')),
    **{f'chew{i}': (stand(1, yaw=30, look=(26, 6)[i], nod=(4, -2)[i], tilt=3, L=arm(42, 10, 104, 30, 20), R=arm(42, 10, 108, 30, 20), lc='pinch', rc='pinch', **eats(30)), F('happy', ('press', 'oo')[i])) for i in (0, 1)},
    'tear': (S(yaw=104, lean=12, nod=-14, hips=.70, arms={'L': arm(98, 12, 18, 8, 0), 'R': arm(104, 10, 14, 8, 0)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.10, .14, 0), 'R': (-.09, -.12, 0)}, toes={'L': -14}), F('sly', 'grit')),      # both hands in the bun
    **each('mouthful', stand(1, yaw=24, look=16, nod=-2, tilt=6, L=arm(42, 10, 104, 30, 20), R=arm(24, 40, 84, -40, -50), lc='pinch', rc=.1, **hold('bit', 24, 'L', (0, -.05, .02))), F('confused')),
    'gulp': (stand(-1, yaw=20, nod=-30, lean=-5, L=arm(42, 10, 104, 30, 20), R=arm(20, 30, 70, 0, 20), lc='pinch', rc='spread', **hold('bit', 20, 'L', (0, -.05, .02))), F('scared', 'press'))}

MAN = {
    'hide': (stand(1, yaw=30, lean=0, nod=0, L=arm(20, -4, 100, 34, 20), R=arm(20, -4, 100, 34, 20), lc='grip', rc='grip'), F('scared', 'press')),
    **each('touch', stand(-1, yaw=52, lean=10, nod=-4, shrug=.02, L=arm(34, 4, 96, 24, 20), R=arm(66, 24, 40, -10, 60), lc='grip', rc='spread'), F('panic')),
    'no': (stand(-1, yaw=52, lean=6, nod=2, L=arm(52, 10, 118, 34, 20), R=arm(52, 10, 118, 34, 20), lc='spread', rc='spread'), F('terror', 'press')),
    'gone': (stand(1, yaw=40, nod=-34, lean=-6, L=arm(20, 10, 90, 34, 20), R=arm(50, 30, 126, 20, 10), lc='fist', rc=.1), F('sad', 'press')),
    **{f'draw{i}': (stand(1, yaw=140, nod=-14 + 2 * i, R=arm(118 + 8 * i, 8, 40, 0, 10), rc='pinch', **hold('pencil', 140, 'R', (0, -.02, .05), 40)), F('calm')) for i in (0, 1)},
    'hear': (stand(1, yaw=-30, nod=-26, look=-10, R=arm(20, 10, 70, 20, 10), rc='pinch', **hold('pencil', -30, 'R', (0, -.02, .05), 40)), F('hopeful')),
    'back': (stand(-1, yaw=-50, lean=-12, nod=0, shrug=.03, L=arm(50, 30, 90, 0, 20), R=arm(46, 30, 90, 0, 20), lc='spread', rc='pinch', **hold('pencil', -50, 'R', (0, -.02, .05), 40)), F('shock', 'press')),
    **each('say', stand(1, yaw=-56, lean=13, nod=0, tilt=-5, L=arm(26, 8, 88, 30, 20), R=arm(26, 8, 92, 30, 20), lc=.5, rc='pinch', **hold('pencil', -56, 'R', (0, -.02, .05), 40)), F('hopeful')),
    'listen': (stand(1, yaw=-56, lean=8, nod=2, tilt=-8, L=arm(26, 8, 88, 30, 20), R=arm(26, 8, 92, 30, 20), lc=.5, rc='pinch', **hold('pencil', -56, 'R', (0, -.02, .05), 40)), F('hopeful', 'press')),
    'oh': (stand(1, yaw=-46, lean=4, nod=12, tilt=-6, slope=5, L=arm(4, 8, 14, 10), R=arm(6, 8, 16, 10), rc='pinch', **hold('pencil', -46, 'R', (0, -.02, .05), 160)), F('sad', 'press')),
    **each('metoo', stand(1, yaw=-30, lean=5, nod=14, tilt=-8, slope=6, L=arm(4, 8, 14, 10), R=arm(6, 8, 16, 10), rc='pinch', **hold('pencil', -30, 'R', (0, -.02, .05), 160)), F('sad'), .6),
    'wall': (stand(-1, yaw=120, nod=-4, look=0, L=arm(4, 8, 14, 10), R=arm(74, 14, 20, 0, 20), rc='pinch', **hold('pencil', 120, 'R', (0, -.02, .05), 100)), F('sad', 'press')),      # he points with it
    'tear': (S(yaw=-104, lean=12, nod=-14, hips=.70, arms={'L': arm(104, 10, 14, 8, 0), 'R': arm(98, 12, 18, 8, 0)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.10, -.12, 0), 'R': (-.09, .14, 0)}, toes={'R': -14}), F('sly', 'grit')),
    'shadow': (stand(-1, yaw=-14, nod=-34, lean=-6), F('scared', 'press')),
    'burger': (stand(1, yaw=-56, nod=-10, lean=-6, L=arm(30, 24, 90, 0, 20), R=arm(12, 20, 60, 0, 20), lc='spread'), F('shock', 'oo')),
    'eye': (stand(1, yaw=-40, look=-38, nod=0, L=arm(4, 10, 24, 10), R=arm(4, 10, 24, 10)), F('sly')),
    **{f'chew{i}': (stand(-1, yaw=-30, look=(-8, -24)[i], nod=(6, -1)[i], tilt=-3, L=arm(42, 10, 104, 30, 20), R=arm(42, 10, 108, 30, 20), lc='pinch', rc='pinch', **eats(-30)), F('joy', ('press', 'oo')[i])) for i in (0, 1)},
    'gulp': (stand(1, yaw=-20, nod=-32, lean=-5, L=arm(42, 10, 104, 30, 20), R=arm(20, 30, 70, 0, 20), lc='pinch', rc='spread', **hold('bit', -20, 'L', (0, -.05, .02))), F('terror', 'press'))}

KNIT = lambda i, yaw, **q: S(yaw=yaw, hips=.70, L=arm(36, 8, 86 + 8 * i, 30, 0), R=arm(36, 8, 94 - 8 * i, 30, 0), lc='pinch', rc='pinch', feet={'L': (.08, -.06 + .05 * i, .06), 'R': (-.08, .02 - .05 * i, .04)}, toes={'L': -34, 'R': -38}, held={'knit': ('LR', (0, -.04, -1.62), -yaw, 0)}, **q)
_knit = lambda i, yaw, **q: pose({k: v for k, v in KNIT(i, yaw, **q).items() if k not in ('L', 'R', 'lc', 'rc')}, **{k: v for k, v in KNIT(i, yaw).items() if k in ('L', 'R', 'lc', 'rc')})
GRAN = {
    **{f'knit{i}': (_knit(i, -24, lean=8, nod=16), F('calm')) for i in (0, 1)},
    **each('first', _knit(0, -40, lean=4, nod=-2, tilt=8), F('kind'), .8),
    'wave': (pose(_knit(0, -40, lean=2, nod=0, tilt=8), R=arm(120, 24, 40, 0, 0), rc='spread'), F('happy', 'smile'))}
WAIT = {'wait': (stand(1, yaw=60, look=-8, nod=2, L=arm(4, 8, 20, 12), R=arm(50, 12, 100, 40, 40), rc='fist'), F('bored')), 'look': (stand(-1, yaw=20, look=30, nod=-4), F('blank')), 'lean': (stand(-1, yaw=64, lean=12, nod=-6), F('tired'))}
GIANT = {
    'fish': (seated(top=.34, yaw=60, twist=-10, lean=6, nod=6, L=arm(44, 6, 62, 14, 0), R=arm(34, 8, 78, 16, 0), lc='grip', rc='grip'), F('tired')),
    'jerk': (seated(top=.34, yaw=60, twist=-10, lean=-14, nod=-4, L=arm(74, 6, 60, 10, 0), R=arm(62, 8, 80, 12, 0), lc='grip', rc='grip'), F('shock', 'oo')),
    'see': (seated(top=.34, yaw=60, twist=-14, lean=4, nod=4, look=-10, L=arm(66, 6, 52, 10, 0), R=arm(54, 8, 70, 12, 0), lc='grip', rc='grip'), F('hopeful')),
    **{f'read{i}': (seated(top=.34, yaw=6, twist=0, look=-8 + 16 * i, lean=12, nod=20, L=arm(38, 16, 58, 4, 20), R=arm(38, 16, 58, 4, 20), lc='grip', rc='grip'), F('strict')) for i in (0, 1)},
    'look': (seated(top=.34, yaw=6, twist=0, look=-4, lean=12, nod=18, L=arm(38, 16, 58, 4, 20), R=arm(38, 16, 58, 4, 20), lc='grip', rc='grip'), F('confused', 'press')),
    **each('small', seated(top=.34, yaw=6, twist=0, look=-2, lean=10, nod=14, tilt=6, L=arm(38, 16, 58, 4, 20), R=arm(38, 16, 58, 4, 20), lc='grip', rc='grip'), F('sad'), .5),
    'toss': (seated(top=.34, yaw=6, twist=6, look=6, lean=4, nod=10, tilt=8, L=arm(60, 16, 58, 4, 20), R=arm(24, 16, 58, 4, 20), lc='grip', rc='grip'), F('sad', 'press'))}
CASTING = {'you': (person('you'), YOU), 'man': (person('man'), MAN), 'gran': (person('gran'), GRAN), **{k: (person(k), dict(WAIT)) for k in ('boss', 'kid', 'examiner')}}
GIANTS = {'giant': (person('giant'), GIANT)}
company.breathe(CASTING), company.breathe(GIANTS)
BIG = 4.                                                       # the giant is four times as big as you
UPZ = hand(YOU['hang0'][0], 'L')[1]                            # how high the hands are when somebody hangs by them
SIT, HEAP = .40, .30                                           # the edge of the ruler, the mattress on the roof
SEATED = {'you': [(SIT, None, 40, ('situp', 'hey_press')), (HEAP, 0., 60, ('sit', 'turn', 'small_press', 'mark'))]}
tall_of = lambda k: 1.
GREY = ('141d2c', '56687a', 'dfe8ec', .34)


class Hang:
    """Something on a hook on a rope. at(x, z): where the eye of the hook is. Everything below it swings along."""
    def __init__(self, things, y=0., size=1., line=True):
        """things: ((name, picture, right of the eye, how far the FOOT hangs below it, thickness, in front), ...)"""
        self.y, self.size, self.all = y, size, []
        if line:
            self.line = Line('rope', company.rope(3.), .02)
        else:
            self.line = None
        for n, s, dx, dz, thick, front in things:
            o = slab(n, s, (0, 0, 0), thick, pixel=P)
            self.all.append((o, dx, dz, front))

    def at(self, x, z, roll=0., up=14., far=0., y=None):
        """up: how high the other end of the rope is. far: how much further right it is."""
        y, a, k = self.y if y is None else y, math.radians(roll), self.size
        for o, dx, dz, front in self.all:
            o.hide_render = False
            o.location = (x + k * (dx * math.cos(a) - dz * math.sin(a)), y - front * k, z - k * (dz * math.cos(a) + dx * math.sin(a)))
            o.rotation_euler, o.scale = (0, a, 0), (k, k, k)
        if self.line:
            self.line.put(x - .012 * k, y, z, x + far, z + up)

    def hide(self):
        for o, *_ in self.all:
            o.hide_render = True
        if self.line:
            self.line.hide()


HOOK = ('hook', hook, .024, .672, .03, .075)


def red_case():
    from wrong_suitcase import case
    return Hang((('case', case(1), .072, 1.400, .16, 0), (HOOK[0], hook(), *HOOK[2:])), line=True)


FOOT = 1.400                                                   # from the eye of the hook down to the wheels


class Dawn(town.Town):
    """The street in front of the bank, very early. Nobody is up, and nothing has a color yet, except one thing."""
    air, mood, colors, evening = (.105, .125, .150), (1.3, 1.1, .60), GREY, .5
    WARM = 1, .80, .56

    def more(self):
        super().more()
        self.cast = company.load(FILM, {k: CASTING[k] for k in ('you', 'man')}, P)

    def build(self):
        self.street()
        town.fade(self.row.all + self.near, .10, .72, dark=.80), town.fade(self.stuff, .10, .80, dark=.78)
        for o in bpy.data.objects:                                 # the evening is over: no sunset, and nobody has lit the garlands
            if o.name.startswith(('bunting', 'jet')):
                o.hide_render = True
        s = Skin(760, 520, 3)
        s.tone(np.clip(s.y / 520 * 1.02 + (s.blotch(90, 3) - .5) * .16 + (s.blotch(30, 5) - .5) * .08, 0, 1), pal('3c4a5e', '56687c', '74889a', '98a8b2', 'c0c8c8', 'e2dccc'), .8)
        s.glow[:] = .62
        slab('dawn', s, (0, 24, -3), .01, pixel=.055)
        self.case = red_case()
        self.who = {k: Actor(self, k, self.cast[k], pixel=P) for k in ('you', 'man')}
        self.rims(warm=(1, .82, .62), cold=(.60, .74, 1), face=52, tone=(.90, .95, 1))
        self.lamp('red', (-1.2, -2.0, 2.9), (-1.2, .3, 1.0), .5, 46, (1, .90, .82))       # a little day falls on the case first
        from stage import cloud, low
        self.fog = [shine(f'fog{i}', cloud(N(14) // 4, N(h) // 4, 60 + i, (.62, .72, .80), low(z, h)), (-1, y, z), (15, h), k, flat=True, steps=0) for i, (y, z, h, k) in enumerate(((2.2, 1.5, 5, .17), (.9, .5, 1.8, .13), (-1.6, .25, 1.0, .10)))]
        self.money = slab('money', note(('100',), 34, 17, '1d3b2c', ('4a7a58', '86b088', 'c8dcb0')), (0, 0, 0), .006, pixel=P)
        self.dust = self.scraps('dust', 60, (.70, .72, .74), (-1.2, .3, .1), (.3, .2, .04), ((1.0, .4, .5), (0, -.1, .8)), big=2, g=1.1, drag=2.2)

    def base(self, t, x):
        for a in self.who.values():
            a.hide()
        self.view(x)
        for n, k in (('sun', 90), ('sky', 760), ('shop0', 3), ('shop1', 3), ('shop2', 3), ('shop3', 3), ('shop4', 3)):
            self.lamps[n][0].data.energy = k
        self.lamps['sun'][0].data.color = (.86, .90, 1)
        T_ = pace.now(t)
        for i, m in enumerate(self.fog):
            m.location.x = -1 + .5 * math.sin(T_ * .25 + i * 2)
        self.money.hide_render = True
        self.dust(0)

    # ---- 1 ----
    def find(self, t):
        """A street, very early. A red suitcase hangs on a hook. The rope goes up, and up."""
        self.base(t, -1.3)
        self.life(t, 1.7, at=(.10, .75))
        T_ = pace.now(t)
        self.case.at(-1.20 + .030 * math.sin(T_ * 1.3), 1.92, 2.2 * math.sin(T_ * 1.3) + 1.0 * math.sin(T_ * 2.9), 16, .1, y=.30)
        h = step(t)
        a = DO['find']['you']
        x = -3.55 + 1.55 * SM(h / 1.9) if h < 1.9 else -2.0
        p = f'walk{int(h * 1.55 * 10) % 10}' if h < 1.75 else a.at(t, said('whose'))
        self.who['you'].show(p, x, 0, .22)
        # a banknote sails out of the zip
        u = t - 2.15
        if u > 0:
            z = 1.38 - .62 * min(u, 2.2)
            self.money.hide_render = False
            q = min(u, 2.2)
            self.money.location = (-1.02 + .24 * math.sin(q * 3.6) + .16 * q, .02, max(z, .012))
            self.money.rotation_euler = (math.radians(-80 if u > 2.2 else -30 * math.cos(q * 3.6)), math.radians(26 * math.cos(q * 3.6) * (u < 2.2)), 0)
        self.follow(x, .2)
        k = SM((t - 1.7) / .9) * (1 - SM((t - 2.75) / .8))         # up along the rope, and back down
        self.look((-1.25 - .25 * SM(t / 3), -6.4 + .5 * SM(t / 4.6), 1.10 + .3 * k), (-1.45, .3, 1.24 + 1.55 * k), 50, 4.6, focus=6.5, shake=.004, roll=.4 * math.sin(t * .9), t=t)

    # ---- 2 ----
    def dont(self, t):
        """He stands behind the lamp post, with one shoe. One finger can't do any harm."""
        self.base(t, -.8)
        self.life(t + 5)
        T_ = pace.now(t)
        h = step(t)
        a = DO['dont']
        pull = max(t - 5.05, 0)
        tight = SM((t - 4.42) / .10)
        z = 1.92 + .05 * tight + .012 * tight * math.sin(t * 60) * (t < 5.05) + .30 * SM(pull / .25) + 15 * pull ** 2
        w = (1 - tight) * (2.2 * math.sin(T_ * 1.3 + 4.6) + math.sin(T_ * 2.9 + 1))
        poke = 5 * math.exp(-max(t - 3.72, 0) * 1.4) * math.sin(max(t - 3.72, 0) * 7) * (t > 3.72) * (1 - tight)
        self.case.at(-1.20 + .03 * math.sin(T_ * 1.3 + 4.6) * (1 - tight), z, w + poke, 16, .1, y=.30)
        foot = z - FOOT
        near = -2.0 + .06 * SM((h - 2.55) / .6) + .10 * SM((h - 3.3) / .4)
        if pull > .06:                                             # your hands are already on the wheels
            up = SM((pull - .06) / .22)
            y0 = max(foot + .02 - UPZ, 0)
            self.who['you'].show('grab' if up < .5 else f'hang{int(h * 7) % 2}', near + (-1.13 - near) * up, y0, .20)
        else:
            self.who['you'].show(a['you'].at(t), near, 0, .22)
        self.who['man'].show(a['man'].at(t, said('touch')), 1.06, 0, 1.62, left=True)
        self.dust(max(t - 5.12, 0) * 1.0)
        see = SM((t - .55) / .75) * (1 - SM((t - 1.75) / .85))     # first his voice, then he himself
        self.follow(near + 2.6 * see, .2 + 1.0 * see)
        c = -1.35 + 2.1 * see + .25 * SM((t - 3.0) / 1.0) * (t < 4.42) - .1 * tight
        up = 1.3 * SM((pull - .12) / .35)
        self.look((c, -6.1 + 1.2 * see + .55 * SM((t - 2.9) / 1.2), 1.16 + .10 * see + up * .3), (c + .05, .3 + 1.0 * see, 1.12 + .0 * see + up), 50 + 6 * see, 4.4, focus=6.3 - .2 * see, shake=.004 + .012 * tight, roll=-.6 + 1.2 * see, t=t)


class Sky(Stage):
    """Everything between the street and the lake. high: how far up you are. The world goes down past you."""
    air, mood, colors = (.15, .17, .19), (1.3, 1.15, .62), ('1c2a3e', '6c8090', 'f4f0de', .22)

    def more(self):
        self.cast = company.load(FILM, CASTING, P)

    def build(self):
        from late_funeral import wash
        from pilot_break import fields, puff
        from street import town as roofs
        sky = Skin(620, 900, 3)
        sky.tone(np.clip(sky.y / 900 * 1.05 + (sky.blotch(80, 4) - .5) * .12, 0, 1), pal('5a7a92', '7c9aa8', 'a4b8ba', 'ccd0c0', 'ecdcb8'), .8)
        sky.glow[:] = .62
        slab('sky', sky, (0, 60, -42), .01, pixel=.115)
        # --- the street you came from: it moves as one piece
        self.low = bpy.data.objects.new('low', None)
        bpy.context.scene.collection.objects.link(self.low)
        r = town.Row(2.55)
        x = r.house(-5.2, 3.7, 3, town.RED, 'plum', 'masks', 'MASKS', ('f0e6d0', '7a3a70'), seed=5)
        x = r.house(x, 3.5, 4, town.SLATE, 'green', 'cakes', 'EARLY BREAD', ('e8e0cc', '2a6a4c'), seed=14, top='roof')
        r.house(x, 3.6, 3, town.CLAY, 'blue', 'coats', 'COLD COATS', ('e8e0cc', '3a5a8a'), seed=3)
        town.fade(r.all, .30, .45)
        low = list(r.all)
        self.wash = []
        for z, y, x0, n in ((4.3, .75, -2.6, 0), (6.7, 1.0, -2.2, 3), (8.7, .7, -2.9, 5)):
            low.append(slab('string', town.plate(N(6), 2, pal('4a4a50', '8a8a8c'), 3, (0, 0), .4, .5), (x0 + 2.6, y, z), .01, pixel=P))
            X = x0
            for i in range(6):
                q = wash(('sheet', 'shirt', 'socks', 'dress', 'pants', 'shirt', 'sheet', 'socks')[(i + n) % 8], i * 3 + n)
                low.append(slab('wash', q, (X + q.w * P / 2, y, z - q.h * P), .02, pixel=P))
                X += q.w * P + .24
        low += [slab('roofs', roofs(N(26), N(6), 5, pal('4a5666', '5c6a7a', '748292'), pal('ffd890')[0], 100), (0, 14, 1), .05, pixel=P * 1.8),
                slab('land', fields(), (0, 44, -30), .01, pixel=.085)]
        for o in low:
            o.parent = self.low
        self.birds = [[slab('bird', town.pigeon(i), (0, 0, 0), .02, pixel=P) for i in (2, 3)] for _ in range(7)]
        # --- clouds, near and far. They come round again
        self.puffs = [(slab('puff', puff(3 + i % 5, colors=('8494a4', 'aab6bc', 'd0d4cc', 'f0e8d2', 'fffaf0')), (0, 0, 0), .20, pixel=P * k), y, sx, sz) for i, (y, k, sx, sz) in enumerate((
            (2.6, 1.0, .1, .2), (4.6, 1.5, .55, .7), (6.1, 1.9, .8, .1), (8.6, 2.6, .3, .45), (10, 2.9, .92, .85), (3.4, 1.2, .72, .92), (12, 3.4, .5, .25), (7.4, 2.2, .05, .6)))]
        self.gust = []
        for i in range(16):
            q = Skin(1, 60 + 14 * (i % 4), 2)
            q.c[:], q.glow[:] = pal('fff6e0')[0], .8
            self.gust.append((slab('gust', q, (0, 0, 0), .004, pixel=P), 1.8 if i % 3 else -1.4, (i * .618) % 1, (i * .382) % 1))
        # --- everybody else who could not leave it alone. [thing, right, how high, how deep]
        H = lambda n, s, dx, foot, thick=.16, size=1., y=0.: Hang(((n, s, dx, foot, thick, 0), (HOOK[0], hook(), *HOOK[2:])), y, size)
        self.sofa, self.ice, self.bus = H('sofa', sofa(), 0, 1.50, .5), H('cone', cone(), .02, 1.72, .2), Hang((('island', island(), 0, 3.62, .8, .1), ('stop', stop_(), 1.12, 2.90, .05, 0), (HOOK[0], hook(), *HOOK[2:])), 0)
        self.stays = [Line('stay', company.rope(3., 3), .015) for _ in range(2)]
        self.far = [slab('ropes', many_ropes(5 + i, n=26 - 4 * i, tone=c), (0, y, 0), .01, pixel=k) for i, (y, k, c) in enumerate(((9, .022, ('5e7688', '7c929e')), (19, .036, ('8aa0aa', 'a2b4b8'))))]
        self.grans, self.case = Hang(((HOOK[0], hook(), *HOOK[2:]),)), red_case()
        # --- the lake, from below
        s = Skin(460, 460, 3)
        a, b, c = s.blotch(16, 3), s.blotch(9, 4), s.blotch(60, 5)
        web = np.clip(1 - abs(a - .5) * 9, 0, 1) * .6 + np.clip(1 - abs(b - .5) * 11, 0, 1) * .4
        s.tone(np.clip(.26 + web * .62 + (c - .5) * .5, 0, 1), pal('0a2434', '124058', '1e6478', '3c94a0', '86ccc8', 'd8f8ec'), .5)
        s.glow[:] = np.clip(.25 + web * .5, 0, 1)
        edge = np.clip(np.minimum(s.y, 459 - s.y) / 120., 0, 1)       # far away it melts into the haze
        s.c[:] = s.c * edge[..., None] ** .7 + A((.40, .50, .54)) * (1 - edge[..., None] ** .7)
        s.a = edge * 1.5 + (s.blotch(7, 9) - .5) * .5 > .22
        self.top = slab('lake', s, (0, 0, 0), .02, pixel=.05)
        self.top.rotation_euler = (math.radians(90), 0, 0)         # we look at it from below
        v = Skin(170, 62, 3)
        v.a = ((v.x - 85) / 84.) ** 2 + ((v.y - 31) / (25. - 7 * (abs(v.x - 85) > 60))) ** 2 < 1
        v.tone(np.clip(.5 + (v.blotch(12, 3) - .5) * .5 - .3 * (abs(v.y - 31) < 2), 0, 1), pal('04101a', '0a2030', '143444'), .4)
        self.boat = slab('keel', v, (0, 0, 0), .5, pixel=.05)
        self.boat.rotation_euler = (math.radians(90), 0, math.radians(8))
        self.shafts = [shine('shaft', np.clip(1 - abs(np.mgrid[0:120, 0:60][1] / 30. - 1), 0, 1)[..., None] ** 1.5 * np.clip(1 - np.mgrid[0:120, 0:60][0] / 120., 0, 1)[..., None] * A((.5, .86, .84)), (0, 0, 0), (1.5, 7), .34, turn=6 * i, flat=True, steps=0) for i in range(4)]
        # --- people and light
        self.who = {k: Actor(self, k, self.cast[k], pixel=P) for k in ('you', 'gran', 'boss', 'kid', 'examiner')}
        self.rims(warm=(1, .82, .60), cold=(.60, .76, 1), face=74, tone=(1, .96, .90))
        self.lamp('sun', (6, -7, 5), (0, .5, 1), 1.2, 900, (1, .88, .70))
        self.lamp('sky', (-5, -6, 6), (0, 1, 1), 3.4, 420, (.72, .84, 1))
        self.lamp('water', (0, 0, 6), (0, 0, 0), 3., 0, (.46, .86, .90))

    TOP, SOFA, ICE, BUS, GRAN = 75.0, 61.3, 59.2, 64.7, 66.3      # how high things hang: the eye of each hook. The top is the lake

    def ride(self, t, H, T, wind=1.):
        """H: how high your feet are. The camera never leaves you, so everything is put at its height minus yours."""
        T_ = pace.now(t)
        self.low.location.z = -H
        for i, (o, y, sx, sz) in enumerate(self.puffs):
            w, h = 5.5 + 1.05 * y, 7.5 + 1.2 * y
            o.location = (((sx * 2 * w + .25 * T_) % (2 * w)) - w, y, ((sz * 2 * h - (H - 14)) % (2 * h)) - h)
            o.hide_render = not 9 < H + o.location.z < self.TOP - 16
        for o, y, sx, sz in self.gust:
            o.hide_render = wind < .2
            o.location = (sx * 9 - 4.5, y, ((sz * 9 - (1.3 * H if y > 0 else 2 * H)) % 9) - 4.5)
        for i, b in enumerate(self.birds):
            u = max(H - 5.4, 0) * .16
            k = int(T_ * 12 + i) % 2
            for j, o in enumerate(b):
                o.hide_render = j != k or u > 1.3
                o.location = (-2.2 + .75 * i + (i - 3) * u * 1.1, 1.2 + .1 * i, 8.6 + .25 * (i % 3) + 1.4 * u - H)
                o.scale.x = -1 if i > 3 else 1
        for i, o in enumerate(self.far):
            z = (40, 34)[i] + (.6, .9)[i] * (H - 62) - H + 18
            o.location.z = z if H > 24 else 200
            o.location.x = .15 * math.sin(T_ * .4 + i)
        sw = lambda k, a=1.6: company.swing(T_, a, k, .8)
        self.sofa.at(1.55, self.SOFA - H, sw(1), y=1.9), self.ice.at(-1.75, self.ICE - H, sw(2, 2.4), y=.55)
        b = sw(3, .8)
        X, Z, y = 1.35, self.BUS - H, 4.4
        self.bus.at(X, Z, b, y=y)
        for q, dx in zip(self.stays, (-1.40, 1.40)):
            q.put(X + dx, y + .1, Z - 3.62 + .70, X, Z)
        for k, dx, d in (('boss', -.95, 0), ('kid', -.30, .1), ('examiner', .40, 0)):
            a = math.radians(b)
            self.who[k].show(DO['first'][k].at(t if T == 'first' else 9), X + dx * math.cos(a) + 2.92 * math.sin(a), Z - 2.92 * math.cos(a) - dx * math.sin(a), y - .06 + d, roll=b)
        # the lake
        z = self.TOP - H
        self.top.location, self.boat.location = (0, 16, z), (1.2, 3.4, z - .14)
        for i, m in enumerate(self.shafts):
            m.location, m.hide_render = (-2.9 + 1.9 * i + .2 * math.sin(T_ * .7 + i), 2.2 + .7 * i, z - 3.5), z > 14
        self.lamps['water'][0].location.z = z - .4
        self.lamps['water'][0].data.energy = 1500 * SM((15 - z) / 7)
        self.lamps['sun'][0].data.energy = 900 * (1 - .75 * SM((13 - z) / 7))

    def me(self, t, pose, x, sway=0.):
        """You, and what you hold on to."""
        self.case.at(x - .08 + math.sin(math.radians(sway)) * -.7, UPZ - .03 + FOOT, sway, 14, y=.10)
        self.who['you'].show(pose, x, 0, 0, roll=sway * .5)

    def granny(self, t, pose, H, x=.92):
        """On a hook, by her cardigan. She has been here a while."""
        b = company.swing(pace.now(t), 1.3, 5, .8)
        z = self.GRAN - H
        self.grans.at(x, z, b, 14, y=.16)
        self.who['gran'].show(pose, x - .10 + .02 * b, z - 1.82, .12, roll=b)

    # ---- 3 ----
    def up(self, t):
        """Up. Shops, washing, pigeons, roofs, clouds."""
        H = .9 + 2.4 * t + 7.6 * t ** 2
        self.ride(t, H, 'up')
        self.who['gran'].hide(), self.grans.hide()
        self.me(t, f'hang{int(step(t) * 7) % 2}', -.05, 5 * math.sin(t * 5.1))
        self.follow(0, 0)
        self.look((.15 - .3 * SM(t / 2.4), -6.0, .85 + .5 * SM(t / 2)), (0, 0, 1.32), 47, 5, focus=6, shake=.022, roll=2.2 * math.sin(t * 3.1), t=t)

    # ---- 4 ----
    def first(self, t):
        """A sofa, an ice cream, a bus stop with people who still wait. And somebody who knits."""
        H = 56.0 + 8.0 * (1 - math.exp(-1.15 * t)) + .06 * t + 3.2 * max(t - 5.75, 0) ** 2.2
        self.ride(t, H, 'first', 1 - SM((t - .4) / .8))
        a = DO['first']
        gone = max(t - 5.75, 0)
        self.granny(t, a['gran'].at(t, said('first')), H)
        s = 3.4 * math.exp(-.5 * t) * math.sin(t * 2.6) + .8 * math.sin(t * 1.3)
        self.me(t, a['you'].at(t), -.78, s)
        self.follow(-.5, 0)
        see = SM((t - .15) / 1.3)
        near = SM((t - 1.9) / 1.0) * (1 - SM((t - 4.3) / .9))
        high = SM((t - 4.35) / 1.15)                               # what is that up there?
        self.look((.10 - .1 * near, -8.6 + 2.2 * near - .4 * high, 1.35 - .15 * near - .75 * high), (.12, .3, 1.50 - .28 * near + 5.4 * high), 45 + 4 * near - 13 * high, 5, focus=8.4 - 2.0 * near, shake=.004 + .02 * SM(gone / .6), roll=1.2 * math.sin(t * .8), t=t)

    # ---- 7 ----
    def down(self, t):
        """All of them again, much faster."""
        H = 68.6 - 6.0 * t - 9.2 * t ** 2
        self.ride(t, H, 'down')
        self.case.hide()
        self.granny(t, 'wave' if t < 2 else 'knit0', H, 1.02)
        h = step(t)
        self.who['you'].show(f'fall{int(h * 6) % 2}', -.30 + .15 * math.sin(t * 4), 0, 0, roll=-28 + 70 * t)
        self.follow(-.3, 0)
        self.look((-.1, -6.6, .9), (0, 0, .85), 44, 5, focus=6.6, shake=.02, roll=-3 + 3 * math.sin(t * 2.7), t=t)


class Lake(Stage):
    """Night, up there. Somebody has come a long way to be alone with his float."""
    air, mood, colors = (.030, .045, .080), (1.4, 1.25, .66), ('0a1428', '38566a', 'f0e4b8', .18)
    BOAT, ROD, FLOAT = 2.15, (-2.05, 6.6), -2.05

    def more(self):
        self.cast = company.load(FILM, {'you': CASTING['you']}, P)
        self.big = cutouts.sprites(f'{FILM}_giant', GIANTS['giant'][0], GIANT, P / BIG, far=False)
        self.cuts = dict(lamp=cutouts.cut('Lantern_01', size=1.5, pixel=P))

    def build(self):
        from street import flowers
        s = Skin(620, 640, 3)
        k = s.y / 640
        s.tone(np.clip(.02 + k * .95 + (s.blotch(70, 3) - .5) * .16, 0, 1), pal('0a1230', '101c44', '1a2e5c', '2a4a74', '48708a', '7a9a9a'), .8)
        r = np.random.default_rng(6)
        s.glow[:] = .55
        for _ in range(150):
            X, Y = r.integers(4, 616), int(560 * r.random() ** 1.4) + 3
            q = (abs(s.x - X) + abs(s.y - Y)) < (1 if r.random() < .8 else 2)
            s.c[q], s.glow[q] = pal('fff4d0', 'cfe4ff')[r.integers(2)], 1.4
        R = np.hypot(s.x - 176, s.y - 330)
        s.c[R < 40], s.glow[R < 40] = pal('fff2c8')[0], 1.35
        for X, Y, q in ((166, 318, 8), (190, 338, 6), (172, 346, 4)):
            m = np.hypot(s.x - X, s.y - Y) < q
            s.c[m], s.glow[m] = pal('e4cf98')[0], 1.1
        slab('night', s, (0, 46, -4), .01, pixel=.062)
        for i, (y, z, c) in enumerate(((36, 0, ('22385a', '2e4a6a')), (28, -.4, ('121f3a', '1c3050')))):      # hills, one hut with a light
            q = Skin(700, 110, 4 + i)
            q.a = q.y > 44 + 22 * np.sin(q.x * .011 + i * 2) + 9 * np.sin(q.x * .041 + i) + (3 * (s.blotch(3, 5)[:110, :620].max() > 9))
            q.tone(np.clip(.4 + (q.blotch(9, 3) - .5) * .7, 0, 1), pal(*c), .5)
            if i:
                for a in range(0, 700, 9):                         # a wood
                    b = int(26 + 10 * r.random())
                    y0 = 44 + 22 * math.sin(a * .011 + i * 2) + 9 * math.sin(a * .041 + i)
                    m = (q.y > y0 - b) & (q.y < y0 + 6) & (abs(q.x - a) < (q.y - y0 + b) * .22)
                    q.a |= m
                    q.c[m] = pal('0e1a32', '14243e')[a % 2]
                w = (abs(q.x - 512) < 3) & (abs(q.y - 58) < 3)
                q.c[w], q.glow[w] = pal('ffc860')[0], 2.2
            slab('hills', q, (0, y, z), .05, pixel=.056)
        self.water = []
        q = Skin(700, 560, 5)                                      # small waves, long ones further out
        d = q.y / 560
        ripple = np.sin(q.y * (.5 + .5 * (1 - d)) + 3 * np.sin(q.x * .02 + q.y * .03) + 5 * q.blotch(26, 3))
        q.tone(np.clip(.30 + .26 * (ripple > .55) + .22 * (ripple > .92) + (q.blotch(50, 4) - .5) * .4, 0, 1), pal('081426', '0e2238', '183850', '2a566a', '5a8a92'), .45)
        o = slab('water', q, (0, -12, 0), .02, pixel=.06, tile=.004)
        o.rotation_euler, o.scale.z = (math.radians(-90), 0, 0), 1.3      # as far as the woods, or the sky shines through behind it
        stage_wet(o)
        # --- the boat and everything in it
        self.boat = [slab('hull', hull(), (0, 0, 0), .40, pixel=P), slab('behind', hull(), (0, 0, 0), .10, pixel=P)]
        self.junk = [slab('lantern', self.cuts['lamp'], (0, 0, 0), .3, pixel=P)]
        b = Skin(74, 66, 3)                                        # what he has caught so far
        x, y = abs(b.x - 36.5), b.y
        b.a = (y > 8) & (x < 33 - (y - 8) * .12) | (abs(np.hypot(x, (y - 12) * 1.0) - 34) < 1.4) & (y < 12)
        b.tone(np.clip(.8 - (b.x / 74) * .5 - .2 * (y % 17 < 2), 0, 1), pal('3a4654', '74828c', 'b4c0c4', 'eef2ee'), .3)
        b.c[letters(b, 'OK', 37, 36, 24)] = pal('b83a28')[0]
        self.junk.append(slab('bucket', b, (0, 0, 0), .5, pixel=P))
        self.junk.append(slab('boots', shoe_pile(), (0, 0, 0), .3, pixel=P))
        self.wire = slab('rod', rod(), (0, 0, 0), .05, pixel=P)
        self.line = Line('line', company.rope(3., 3, pal('8a9098', 'c8ccd0', 'f0f0ec')), .012)
        f = Skin(64, 92, 3)
        x, y = f.x - 31.5, f.y - 52
        R = np.hypot(x, y)
        f.a = (R < 31) | (abs(x) < 2.4) & (f.y < 92)
        f.tone(np.clip(1 - np.hypot(x + 11, y + 13) / 46, 0, 1), pal('5a0f10', 'a82420', 'e04a34', 'ff9a78'), .3)
        f.tone(np.clip(1 - np.hypot(x + 11, y + 13) / 46, 0, 1), pal('6a7480', 'a8b0b4', 'e4e6e0', 'ffffff'), .3, (y > 0) & (R < 31))
        f.c[abs(y) < 1.5] = pal('2a0a0c')[0]
        self.bob = slab('float', f, (0, 0, 0), .5, pixel=P)
        self.rings = []
        for i in range(4):
            q = Skin(170, 60, 3)
            e = np.hypot((q.x - 84.5) / 84, (q.y - 29.5) / 29)
            q.a = abs(e - .93) < .055
            q.c[:], q.glow[:] = pal('bfe0e0')[0], .5
            o = slab('ring', q, (0, 0, 0), .004, pixel=P)
            o.rotation_euler = (math.radians(-90), 0, 0)
            self.rings.append(o)
        self.ruler, self.case = slab('ruler', ruler(), (0, 0, 0), .34, pixel=P), red_case()
        # --- in front: reeds, a lily, flies with little lamps
        self.front = []
        for X, y, n in ((-5.6, -5.2, 3), (5.4, -5.8, 5), (-4.2, -4.4, 8)):
            q = Skin(120, 190, n)
            q.a[:] = False
            for i in range(17):
                a, h = 10 + 100 * r.random(), 80 + 100 * r.random()
                u = np.clip((190 - q.y) / h, 0, 1)
                m = (abs(q.x - a - 16 * (r.random() - .5) * u ** 2 * 2) < 2.4 * (1 - u) + .7) & (q.y > 190 - h)
                q.a |= m
                q.tone(np.clip(.3 + .6 * u, 0, 1), pal('0a1c1c', '16342e', '2a5444', '5a8060'), .4, m)
                if i % 4 == 0:
                    m = (abs(q.x - a - 16 * (r.random() - .5)) < 4) & (abs(q.y - 190 + h) < 13)
                    q.a |= m
                    q.c[m] = pal('4a2a14')[0]
            self.front.append(slab('reeds', q, (X, y, 0), .03, pixel=P))
        for X, y in ((-3.6, -1.7), (-.7, -2.6), (4.9, -2.2), (-4.7, 2.4)):
            q = Skin(74, 74, 3)
            e = np.hypot(q.x - 36.5, q.y - 36.5)
            q.a = (e < 34) & ~((abs(np.arctan2(q.y - 36.5, q.x - 36.5) - .7) < .22) & (e > 5))
            q.tone(np.clip(.5 + (q.blotch(8, 3) - .5) * .6 - .3 * (np.sin(np.arctan2(q.y - 36.5, q.x - 36.5) * 9) > .93), 0, 1), pal('143a2a', '24583c', '3e7c50'), .3)
            o = slab('lily', q, (X, y, .012), .02, pixel=P)
            o.rotation_euler = (math.radians(-90), 0, 0)
            slab('bloom', flowers(24, 16, int(X * 7) % 9), (X, y + .4, .03), .02, pixel=P)
        self.flies = Bits('flies', 26, (1, .92, .45), 5.)
        self.fly = r.random((26, 5))
        self.who = {'you': Actor(self, 'you', self.cast['you'], pixel=P)}
        self.giant = Actor(self, 'giant', self.big, size=BIG, pixel=P / BIG)
        # --- light: the moon, and his lantern
        self.rims(warm=(1, .74, .42), cold=(.55, .74, 1), face=60, tone=(.86, .92, 1))
        self.lamp('moon', (-9, 6, 11), (0, 0, 1), 1.6, 900, (.62, .78, 1))
        self.lamp('sky', (-4, -9, 9), (0, 0, 2), 4., 520, (.42, .56, .95))
        self.lamp('lantern', (0, 0, 0), None, .18, 520, (1, .66, .30))
        self.lamp('warmth', (0, 0, 0), (0, 0, 0), .8, 330, (1, .74, .44))
        self.glow = [company.halo(self, 0, 0, 0, b, k, (1, .66, .30)) for b, k in ((3.4, .42), (1.1, .7))]
        self.moonlight = company.halo(self, -6.4, 40, 17.1, 13, .30, (.70, .84, 1))
        from stage import cloud, low
        self.mist = [shine(f'mist{i}', cloud(N(22) // 5, N(h) // 5, 70 + i, (.42, .56, .72), low(z, h)), (0, y, z), (24, h), k, flat=True, steps=0) for i, (y, z, h, k) in enumerate(((14, 1.4, 4, .26), (4.5, .7, 2.2, .16), (-2.8, .3, 1.1, .10)))]
        self.spray = self.scraps('spray', 170, (.74, .88, .94), (self.FLOAT, 0, .1), (.22, .16, .05), ((1.2, .7, 1.2), (0, -.4, 4.4)), glow=.55, big=5, g=4.4, drag=.9, seed=3)
        self.spray2 = self.scraps('spray2', 120, (.74, .88, .94), (0, -.7, .1), (.3, .16, .05), ((1.3, .7, 1.1), (0, -.4, 3.6)), glow=.55, big=5, g=4.4, drag=.9, seed=4)

    def base(self, t, pose, lean=0.):
        T_ = pace.now(t)
        self.who['you'].hide()
        r = .5 * math.sin(T_ * .9) + lean
        z = .05 * math.sin(T_ * 1.1)
        X = self.BOAT
        self.boat[0].location, self.boat[1].location = (X, -.55, -.42 + z), (X + .02, 1.25, -.30 + z)
        for o in self.boat:
            o.rotation_euler = (0, math.radians(r), 0)
        self.giant.show(pose, X, -.62 + z, .30, left=True, roll=r * .6)
        for o, dx, dz, y in zip(self.junk, (-2.95, 2.55, 1.55), (1.22, .92, .96), (.25, .35, .6)):
            o.location, o.rotation_euler = (X + dx, y, dz + z + dx * -math.radians(r)), (0, math.radians(r), 0)
        L = (X - 2.95, .10, 1.95 + z)
        for g in self.glow:
            g.location = L
        self.lamps['lantern'][0].location = (L[0], -.25, L[2])
        self.lamps['warmth'][0].location = (L[0] + .5, -2.6, L[2] + .6)
        aim(self.lamps['warmth'][0], (X, 0, 3.2))
        q = self.fly
        self.flies.put(np.stack([-6 + 12 * q[:, 0] + .5 * np.sin(T_ * (.5 + q[:, 3]) + 9 * q[:, 4]), -3.4 + 7 * q[:, 1], .5 + 3.2 * q[:, 2] ** 2 + .3 * np.sin(T_ * .9 + 7 * q[:, 3])], 1), *(2 * [P * 1.1 * np.clip(np.sin(T_ * (1.3 + q[:, 2]) + 7 * q[:, 1]) * 2, 0, 1)]))
        for i, m in enumerate(self.mist):
            m.location.x = .6 * math.sin(T_ * .2 + i * 2)
        for f in (self.spray, self.spray2):
            f(0)
        for o in self.rings:
            o.hide_render = True
        self.ruler.hide_render = True
        self.case.hide()

    def rod(self, pose, tip):
        """From his hands to the tip."""
        (a, b), (c, d) = hand(GIANT[pose][0], 'L'), hand(GIANT[pose][0], 'R')
        z = self.giant.out.location.z
        x0, z0 = self.BOAT - BIG * c, z + BIG * d                  # the lower hand
        x1, z1 = self.BOAT - BIG * a, z + BIG * b
        k = math.atan2(tip[0] - x0, tip[1] - z0)
        n = math.hypot(tip[0] - x0, tip[1] - z0)
        self.wire.hide_render = False
        self.wire.location, self.wire.rotation_euler = (x0 - .5 * math.sin(k), .02, z0 - .5 * math.cos(k)), (0, k, 0)
        self.wire.scale.z = (n + .5) / (560 * P)

    def ring(self, i, x, y, T, big=1.):
        o = self.rings[i]
        if 0 < T < 1.6:
            k = big * (.4 + 1.9 * T ** .7)
            o.hide_render, o.location, o.scale = False, (x, y - .36 * k, .016 + .001 * i), (k, k, 1)

    # ---- 5 ----
    def splash(self, t):
        """A float on a dark lake. And then you. Above you a rod, above the rod a hand, and it is a very big hand."""
        a = DO['splash']
        h = step(t)
        p = a['giant'].at(t)
        self.base(t, p, -1.2 * SM((t - .95) / .2) * math.exp(-max(t - .95, 0) * 1.2))
        out = t - 1.05
        T_ = pace.now(t)
        tug = .16 * max(0, math.sin((t - .55) * 22)) * (.55 < t < 1.05)
        x = self.FLOAT
        tip = (x + .05 + .35 * math.exp(-max(out, 0) * 1.6) * (out > 0) * math.cos(out * 9), 6.55 - 1.1 * SM((t - .5) / .4) * (1 - SM(out / .3)) - .4 * math.exp(-max(out, 0) * 1.5) * math.sin(max(out, 0) * 8))
        self.rod('fish' if p.startswith('fish') else 'see' if p.startswith('see') else 'jerk', tip)
        if out <= 0:
            self.bob.hide_render = False
            self.bob.location, self.bob.rotation_euler = (x, 0, -.56 + .05 * math.sin(T_ * 2.2) - tug * 2.2), (0, math.radians(5 * math.sin(T_ * 1.7)), 0)
            self.line.put(x, .1, .50 - tug * 2.2, *tip)
            for i in range(2):
                self.ring(i, x, 0, (t + .2 + .8 * i) % 1.6, .55)
            for i in range(2):
                self.ring(2 + i, x, 0, t - .58 - .2 * i, .9)
        else:
            z = 2.05 * (1 - math.exp(-4.2 * out)) * (1 + .22 * math.exp(-2 * out) * math.sin(out * 7)) - 1.4 * math.exp(-9 * out)
            sw = 11 * math.exp(-.6 * out) * math.sin(out * 3.3)
            eye = z + UPZ - .03 + FOOT
            self.case.at(x - .08 + math.sin(math.radians(sw)) * -.8, eye, sw, max(tip[1] - eye, .05), tip[0] - x + .08 + math.sin(math.radians(sw)) * .8, y=.10)
            self.line.hide()
            self.who['you'].show(a['you'].at(t), x + math.sin(math.radians(sw)) * -1.3, z, 0, roll=sw * .7)
            self.bob.location = (x - 1.25 - .3 * SM(out), -.3, -.56 + .12 * math.exp(-out) * math.sin(out * 6))
            self.bob.rotation_euler = (0, math.radians(-14 + 12 * math.exp(-out) * math.sin(out * 5)), 0)
            self.spray(out + .02)
            for i in range(4):
                self.ring(i, x, 0, out - .22 * i, 1.5)
        self.follow(x, 0, .6)
        k = SM((t - 2.0) / 2.6)                                    # slowly: the rod, the hands, him
        self.look((x + .1 + 1.75 * k, -7.4 - 6.4 * k, 1.25 + 1.55 * k), (x + 1.85 * k, .2, 1.10 + .55 * SM(out / .5) + 1.25 * k), 45 - 7.5 * k, 6, focus=7.5 + 6.4 * k, shake=.003 + .02 * math.exp(-abs(out) * 4) * (out > 0), roll=.6 * math.sin(t * .8), t=t)

    # ---- 6 ----
    def small(self, t):
        """He has very good manners, and a ruler."""
        a = DO['small']
        h = step(t)
        self.base(t, a['giant'].at(t, said('giant')))
        p = a['giant'].at(t)
        self.wire.hide_render = True
        self.line.hide()
        self.bob.location = (-3.6, 1.5, -.56)
        X, z = self.BOAT, self.giant.out.location.z
        off = SM((t - 6.55) / .34)
        lift = .0
        cx, cz = X - BIG * .5 * (1.06 - .66) / BIG, z + 2.10 + lift
        tilt = 30 * off
        self.ruler.hide_render = False
        L = 3.7
        self.ruler.location, self.ruler.rotation_euler = (cx, -.62, cz - .10 + .10 * off), (0, math.radians(tilt), 0)
        top = cz - .10 + 30 * P
        y = -.60
        left = cx - L / 2 + .06
        me = self.who['you']
        q = a['you'].at(t, said('hey'))
        if t < 4.72:
            me.show(q, left + 1.50, top + .17, y, roll=-90)
        elif t < 6.62:
            me.show(q, left + 1.05, top - SIT, y - .10)
        else:
            u = t - 6.62
            me.show(f'fall{int(h * 8) % 2}', left + 1.05 + 2.1 * u, top - .3 + 1.0 * u - 4.9 * u * u, y - .15, roll=60 * u + 25)
        self.follow(left + 1.0, -.6, top - .3)
        self.lamps['warmth'][0].location = (X - 1.6, -3.6, 4.0)
        aim(self.lamps['warmth'][0], (X, -.2, 2.8))
        k = SM((t - .1) / 2.0)
        n = SM((t - 4.75) / .7)
        self.look((X - .62 + .10 * n, -9.3 + .5 * k + 1.2 * n, 3.05 + .1 * k - .15 * n), (X - .62 + .02 * n, -.2, 2.80 + .10 * k - .16 * n), 47, 5.6, focus=8.2 - 1.0 * n, shake=.003, roll=.5 * math.sin(t * .7), t=t)


def aim(o, to):
    from mathutils import Vector as V
    o.rotation_euler = (V(to) - o.location).to_track_quat('-Z', 'Y').to_euler()


def stage_wet(o):
    from stage import wet
    return wet(o)


def shoe_pile():
    """Boots, mostly left ones."""
    a = props.shoe()
    s = Skin(74, 54, 3)
    s.a[:] = False
    for X, Y, f in ((2, 30, 1), (24, 32, -1), (40, 28, 1), (14, 12, -1), (34, 8, 1)):
        q = a.a[:, ::f], a.c[:, ::f]
        h, w = q[0].shape
        h, w = min(h, 54 - Y), min(w, 74 - X)
        m = q[0][:h, :w]
        s.a[Y:Y + h, X:X + w] |= m
        s.c[Y:Y + h, X:X + w][m] = q[1][:h, :w][m]
    return s


def rod(h=560):
    """Bamboo, with a reel."""
    s = Skin(22, h, 3)
    x, y = s.x - 10.5, s.y
    r = .9 + 3.0 * (y / h)
    s.a = (abs(x) < r) | (np.hypot(x - 6, y - h + 66) < 7)
    s.tone(np.clip(.75 - x / 9 - .35 * (y % 46 < 2) + (s.blotch(6, 3) - .5) * .2, 0, 1), pal('3a2408', '7a5018', 'b88a34', 'e8c470'), .3)
    grip = y > h - 46
    s.tone(np.clip(.6 - x / 9 + .2 * (y % 5 < 2), 0, 1), pal('1c1410', '3c2c20', '5e4836'), .3, grip)
    s.tone(np.clip(.8 - np.hypot(x - 4, y - h + 68) / 10, 0, 1), pal('2a3240', '7c8894', 'd8dee0'), .3, np.hypot(x - 6, y - h + 66) < 7)
    return s


def measured(w=N(2.5), h=N(2.3)):
    """The chimney. Forty mornings, forty marks, all at the same height."""
    s = town.bricks(w, h, pal('3a2a2c', '5c4240', '7c5a52', '98746a'), 5)
    chalk = pal('f4efe0')[0]
    y = h - N(1.47)
    for i in range(40):
        q = (abs(s.x - 14 - i * 4.55) < 1.6) & (abs(s.y - y) < 1 + (i % 7 == 3))
        s.c[q] = chalk
    s.c[(s.x > 8) & (s.x < 200) & (s.y == y + 6)] = pal('b8a898')[0]
    s.c[letters(s, 'DAY 1', 32, y - 13, 14)] = chalk
    s.c[letters(s, 'DAY 40', 168, y - 13, 14)] = chalk
    z = 24
    s.c[(s.x > 10) & (s.x < 198) & (abs(s.y - z) < 1.5) & (s.x % 12 < 8)] = pal('e8583c')[0]
    s.c[letters(s, 'BIG ENOUGH', 104, z + 13, 17)] = pal('f07a5a')[0]
    for X in (186,):                                               # how far it still is
        s.c[(abs(s.x - X) < 1) & (s.y > z + 4) & (s.y < y - 24)] = pal('e8583c')[0]
        s.c[(abs(s.x - X) < 5 - abs(s.y - z - 8) * .0) & (abs(s.y - z - 5 - abs(s.x - X)) < 1)] = pal('e8583c')[0]
    return s


class Roof(Stage):
    """The flat roof of a shop, where a man has been waiting for forty days to become big enough."""
    air, mood, colors = (.115, .120, .130), (1.35, 1.15, .60), ('1a2438', '6e7684', 'ffe6c0', .24)

    def more(self):
        self.cast = company.load(FILM, {k: CASTING[k] for k in ('you', 'man')}, P)
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.cuts = dict(ac=c('exterior_aircon_unit', wide=.66, part='rusted'), crate=c('wooden_crate_01', wide=.55), pot=c('potted_plant_02', size=.62), tyre=c('old_tyre', size=.5), bags=c('trashbag', size=.42))

    def build(self):
        from late_funeral import wash
        from street import town as roofs
        K = self.cuts
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., k=1.: slab(n, s, (x, y, z), thick, turn, pixel=P * k)
        s = Skin(760, 560, 3)
        sun = np.hypot((s.x - 250) / 1.5, s.y - 430)
        s.tone(np.clip(s.y / 560 * .80 + .30 * np.exp(-sun / 80) + (s.blotch(90, 3) - .5) * .12 + (np.repeat(Skin(85, 560, 5).blotch(12, 6), 9, 1)[:, :760] - .5) * .16, 0, 1), pal('4c6076', '70859a', '9aa8b0', 'c8bfb0', 'eccba0', 'ffdc9c'), .8)
        s.glow[:] = .62
        s.c[sun < 21], s.glow[sun < 21] = pal('fff0c8')[0], 1.3
        slab('sky', s, (0, 40, -8), .01, pixel=.062)
        slab('town2', roofs(N(26), N(6), 9, pal('7c8494', '929aa4', 'aaaeb0'), pal('ffe2a0')[0], 80, .30), (2, 24, -5.0), .05, pixel=P * 2.0)
        slab('town1', roofs(N(26), N(6), 5, pal('3a4458', '4c586c', '667284'), pal('ffd080')[0], 100), (-1, 12, -4.4), .05, pixel=P * 1.5)
        slab('church', town.church(), (4.4, 15, -5.0), .05, pixel=.022)
        # --- the roof itself: tar, a wall around it, pipes
        g = Skin(N(12), N(7.4), 3)
        g.tone(np.clip(.46 + (g.blotch(26, 3) - .5) * .5 + (g.blotch(5, 4) - .5) * .3 - .4 * (g.x % 160 < 2) - .3 * (g.y % 200 < 2), 0, 1), pal('1c222c', '323a46', '4c5662', '6a747e'), .4)
        g.rough[:] = np.where(g.blotch(34, 8) > .60, .15, .8)
        o = slab('tar', g, (0, -4.6, -.02), .02, pixel=P, tile=.004)
        o.rotation_euler = (math.radians(-90), 0, 0)
        stage_wet(o)
        put('wall', town.bricks(N(12), N(.62), town.SLATE, 4), 0, 2.5, 0, .3)
        put('cap', town.plate(N(12), 9, town.SAND, 3, (90, 0), .4, .5), 0, 2.44, .62, .42)
        self.stack = put('stack', measured(), 1.95, 1.05, 0, .9)
        put('crown', town.plate(N(2.64), 14, town.SAND, 5, (0, 0), .5, .5), 1.95, 1.0, 2.30, 1.0)
        for i, X in enumerate((1.25, 1.95, 2.65)):                 # three clay pots, one still smokes
            q = Skin(24, 40, 4 + i)
            q.a = abs(q.x - 11.5) < 8 + 2 * (q.y < 6)
            q.tone(np.clip(.8 - q.x / 26 + (q.blotch(5, 3) - .5) * .3, 0, 1), pal('4a1c10', '8a3c22', 'c0643c', 'e89a6c'), .3)
            put('clay', q, X, 1.3, 2.47, .3)
        # Use the town's packed rusted unit at the original rooftop width.
        put('ac', K['ac'], -2.55, 2.0, 0, .3, k=.80 / .66), put('pot', K['pot'], .32, 1.55, 0, .1), put('tyre', K['tyre'], 3.55, .9, 0, .2), put('bags', K['bags'], -3.3, 1.5, 0, .2)
        tank = Skin(110, 150, 3)
        x = abs(tank.x - 54.5)
        tank.a = (x < 50) & (tank.y > 16) & (tank.y < 104) | (x < 54 - (16 - tank.y) * 3.0) & (tank.y <= 16) | (abs(x - 40) < 3) & (tank.y > 100) | (abs((tank.y - 104) - (tank.x - 14) * .5) < 1.5) & (tank.y > 104) & (x < 40)
        tank.tone(np.clip(.7 - tank.x / 170 - .3 * (tank.x % 11 < 1) - .3 * (abs(tank.y - 40) < 1.5) - .3 * (abs(tank.y - 82) < 1.5), 0, 1), pal('2a2220', '54423a', '7e6452', 'a8886c'), .4)
        put('tank', tank, -3.4, 3.6, .2, .9)
        put('aerial', aerial(), -1.05, 2.3, .6, .02)
        # --- his home: a mattress, a stove, a calendar, one shoe
        m = Skin(N(1.35), N(HEAP), 3)
        m.a = (m.y > 2 + 1.5 * np.sin(m.x * .13)) & (abs(m.x - m.w / 2) < m.w / 2 - np.maximum(4 - m.y, 0))
        m.tone(np.clip(.7 - m.y / 50 + (m.blotch(6, 3) - .5) * .3, 0, 1), pal('5a5866', '8a8894', 'b8b4b8', 'e0dcd4'), .3)
        m.c[(m.x % 13 < 3) & m.a] *= A((.62, .72, 1.05))
        self.bed = [put('bed', m, -1.0, .10, 0, .62)]
        b = Skin(N(.42), N(.17), 4)
        b.a = np.hypot((b.x - b.w / 2) / (b.w / 2), (b.y - b.h * .6) / (b.h * .6)) < 1
        b.tone(np.clip(.8 - b.y / 20 + (b.blotch(4, 3) - .5) * .3, 0, 1), pal('6a2a1c', 'a84a30', 'd88058'), .3)
        self.bed.append(put('pillow', b, -1.50, .30, HEAP - .02, .3))
        put('crate', K['crate'], .42, .95, 0, .3)
        put('stove', stove(), .42, .90, .55, .16)
        put('shoe', props.shoe(), .70, .55, 0, .10)
        sign = town.aboard(['LOST:', 'ONE SHOE', 'GATE 13'], '3a1418', gold=(1,), w=70)
        put('sign', sign, -2.15, 1.35, 0, .05, 6)
        for i in range(3):
            q = Skin(13, 18, i)
            q.a = abs(q.x - 6) < 5.5
            q.tone(np.clip(.8 - q.x / 16, 0, 1), pal(*(('5a2a14', 'c8662a', 'f0b060'), ('1c4a3a', '3c8a64', '9ad0a0'), ('3a3a5a', '6c74a4', 'b4bce0'))[i]), .3)
            q.c[(q.y > 6) & (q.y < 13)] = pal('f0e8d0')[0]
            put('tin', q, .20 + .15 * i, .62 - .06 * i, 0, .13)
        # --- a line with his other shirt
        self.pins = []
        put('cord', town.plate(N(3.3), 2, pal('4a4a50', '8a8a8c'), 3, (0, 0), .4, .5), -.70, 1.75, 2.06, .01)
        put('mast', town.plate(6, N(2.1), pal('3a2a1a', '6a4c30', '9a7850'), 3, (0, 0), .4, .5), -2.32, 1.75, 0, .06)
        X = -2.05
        for i, k in enumerate(('socks', 'shirt', 'pants', 'sheet')):
            q = wash(k, 4 + i * 3)
            pin = bpy.data.objects.new('pin', None)
            bpy.context.scene.collection.objects.link(pin)
            pin.location = (X + q.w * P / 2, 1.74, 2.07)
            o = slab('wash', q, (0, 0, -q.h * P), .02, pixel=P)
            o.parent = pin
            self.pins.append((pin, i * 1.7))
            X += q.w * P + .16
        self.birds = [[slab('bird', town.pigeon(i), (0, 0, 0), .02, pixel=P * .9) for i in range(4)] for _ in range(4)]
        self.smoke = shine('smoke', __import__('stage').cloud(60, 110, 50, (.60, .58, .60), lambda x, y: np.clip(1 - abs(x - .5) * 2.6, 0, 1) * np.clip(y * 2, 0, 1) * np.clip((1 - y) * 5, 0, 1)), (1.25, 1.2, 3.7), (.8, 1.7), .5, flat=True, steps=0)
        # --- the next thing on a hook
        self.food = [Hang(((f'burger{i}', burger(i * 2), 0, 2.36, .9, 0), (HOOK[0], hook(), *HOOK[2:]))) for i in (0, 1)]
        self.flag = slab('eatup', note(('EAT', 'UP'), 50, 44), (0, 0, 0), .012, pixel=P)
        self.shade = company.halo(self, 0, 0, 0, .01, 0)
        self.who = {k: Actor(self, k, self.cast[k], pixel=P) for k in ('you', 'man')}
        self.rims(warm=(1, .78, .50), cold=(.60, .74, 1), face=64, tone=(1, .95, .90))
        self.lamp('sun', (-7, 5.5, 3.2), (0, 0, .8), .7, 900, (1, .72, .42))
        self.lamp('sky', (-3, -7, 6), (0, 0, 1), 3.4, 520, (.72, .82, 1))
        self.lamp('day', (.2, -.6, 9.), (.2, .1, 0), 1.6, 420, (.92, .94, 1))
        self.lamp('stove', (.42, .55, .82), None, .05, 5, (1, .55, .22))
        self.dust = self.scraps('dust', 90, (.66, .64, .60), (-1.0, .1, .32), (.36, .2, .04), ((1.1, .4, .6), (0, -.2, 1.2)), big=3, g=1.2, drag=2.0)
        self.crumbs = self.scraps('crumbs', 60, (.92, .70, .36), (0, -.1, 1.5), (1.1, .1, .3), ((.4, .3, .3), (0, -.1, .5)), big=2, g=2.2, drag=1.6, seed=6)
        self.feathers = self.scraps('feathers', 40, (.92, .90, .86), (-1.0, .1, .5), (.3, .2, .1), ((.9, .3, .6), (0, -.2, 1.5)), big=3, g=.5, drag=2.2, seed=9)

    def base(self, t, scare=None):
        for a in self.who.values():
            a.hide()
        for q in self.food:
            q.hide()
        for f in (self.dust, self.crumbs, self.feathers):
            f(0)
        self.flag.hide_render = True
        T_ = pace.now(t)
        for o, k in self.pins:
            o.rotation_euler = (math.radians(6 * math.sin(T_ * 2.1 + k) + 3 * math.sin(T_ * 3.7 + k * 2)), 0, math.radians(2 * math.sin(T_ * 1.3 + k)))
        self.smoke.location.z = 3.72 + .1 * math.sin(T_ * .7)
        h = math.floor(T_ * 12 + 1e-6)
        for i, b in enumerate(self.birds):
            k, x, z = int((h + i * 5) % 14 in (3, 4, 7, 8)), 2.9 + .34 * i, .74
            if scare is not None and t > scare + .03 * i:
                u = t - scare - .03 * i
                k, x, z = 2 + int(h + i) % 2, x + u * (.6 + .5 * i), .9 + u * 2.3 + .3 * u * u
            for j, o in enumerate(b):
                o.hide_render = j != k or z > 6
                o.location, o.scale.x = (x, 2.62, z), -1 if scare is not None and t > scare else 1
        self.lamps['stove'][0].data.energy = 5 + 1.2 * math.sin(T_ * 17) + .8 * math.sin(T_ * 29)

    # ---- 8 ----
    def land(self, t):
        """Forty days without a visitor, and then this."""
        self.base(t, .30)
        h = step(t)
        a = DO['land']
        me = self.who['you']
        x = -.98
        if t < .30:
            u = .30 - t
            me.show(f'fall{int(h * 8) % 2}', x - .5 * u, HEAP + 9 * u + 4 * u * u, 0, roll=-30 * u)
        else:
            me.show(a['you'].at(t), x, HEAP if t < .95 else 0, 0)
            self.dust(t - .28), self.feathers(t - .28)
            k = math.exp(-(t - .30) * 5) * math.cos((t - .30) * 22)
            for o in self.bed:
                o.scale.z = 1 - .35 * max(k, -.2)
        self.who['man'].show(a['man'].at(t, said('say')), .52 - .16 * SM((h - 1.35) / .5), 0, .30)
        self.follow(-.5, 0)
        k = SM((t - 1.0) / 1.0)
        self.look((-.20 + .05 * k, -6.2 + .8 * k, 1.35 - .1 * k), (-.22, .3, 1.16 - .16 * k), 49, 5, focus=6.4 - .7 * k, shake=.004 + .035 * math.exp(-max(t - .30, 0) * 6) * (t > .30), roll=.5 * math.sin(t * .8), t=t)

    # ---- 9 ----
    def me_too(self, t):
        """It is not easy to talk about."""
        self.base(t + 5)
        a = DO['me_too']
        self.who['you'].show(a['you'].at(t, said('small')), -.98, 0, 0)
        self.who['man'].show(a['man'].at(t, said('metoo')), .36 - .02 * SM((step(t) - 3.3) / .3), 0, .30)
        k = SM((t - 3.35) / 2.0)                                   # slowly over to the wall
        self.follow(-.4 + .7 * k, 0)
        n = SM(t / 1.2) * (1 - k)
        self.look((-.22 + 1.28 * k, -5.7 - .35 * n * 0 + .55 * k, 1.20 + .22 * k), (-.24 + 1.44 * k, .3, .94 + .42 * k), 49 + 1 * k, 5, focus=5.8 + .3 * k, shake=.003, roll=.5 * math.sin(t * .7 + 1), t=t)

    # ---- 10 ----
    def lunch(self, t):
        """A shadow. A smell. It is probably fine."""
        self.base(t + 12)
        a = DO['lunch']
        T_ = pace.now(t)
        d = max(t - 1.0, 0)
        z = 3.20 + 8.0 * max(1 - d / 1.25, 0) ** 2 + .10 * math.exp(-max(d - 1.2, 0) * 3) * math.sin(max(d - 1.2, 0) * 9) * (d > 1.2)
        eaten = t > 3.62
        tight = SM((t - 5.40) / .08)
        z += .05 * tight + .010 * tight * math.sin(t * 60)
        sw = (1.0 * math.sin(T_ * 1.2) + 2.2 * math.exp(-max(d - 1, 0)) * math.sin(d * 3)) * (1 - tight)
        q = self.food[int(eaten)]
        x = -.06
        q.at(x, z, sw, 14, y=.75)
        self.flag.hide_render = False
        b = math.radians(sw)
        self.flag.location, self.flag.rotation_euler = (x + .52 + 1.02 * math.sin(-b), .74, z - .95), (0, b + math.radians(8), 0)
        if eaten:
            self.crumbs(t - 3.55)
        h = step(t)
        near = SM((h - 2.9) / .5)
        self.who['you'].show(a['you'].at(t, said('whose2')), -1.22 + .16 * near, 0, -.10)
        self.who['man'].show(a['man'].at(t), 1.14 - .16 * near, 0, -.06)
        for o in self.bed:
            o.hide_render = False
        self.follow(-1.1, 0)
        k = SM((t - .7) / 1.2)
        up = SM((t - .55) / .5) * (1 - SM((t - 1.35) / .8))
        self.lamps['sun'][0].data.energy = 900 * (1 - .35 * SM((t - .25) / .6))
        self.look((-.04, -6.3 - 1.3 * k, 1.22 + .10 * k), (-.04, .2, 1.05 + .28 * k + .75 * up), 46 - 2 * k, 5.6, focus=6.5 + 1.2 * k, shake=.003 + .01 * tight, roll=.5 * math.sin(t * .8 + 2), t=t)


def aerial():
    s = Skin(70, 110, 3)
    s.a = (abs(s.x - 35) < 1.4) | (abs(s.y - 14) < 1.2) & (abs(s.x - 35) < 32) | (abs(s.y - 34) < 1.2) & (abs(s.x - 35) < 20)
    for i in range(6):
        s.a |= (abs(s.x - 6 - i * 11.6) < 1) & (abs(s.y - 14) < 9 - i)
    s.tone(np.clip(.6 + (s.blotch(5, 3) - .5) * .5, 0, 1), pal('2a2e38', '565e6a', '8c949c'), .3)
    return s


def stove():
    """One flame, one pan, one egg-shaped hope."""
    s = Skin(46, 34, 3)
    x, y = s.x - 22.5, s.y
    s.a = (y > 20) & (abs(x) < 15) | (y > 8) & (y < 15) & (abs(x - 1) < 15) | (abs(y - 9) < 1.4) & (x < -10)
    s.tone(np.clip(.7 - x / 40, 0, 1), pal('14323a', '2a6068', '5c9a9a'), .3, y > 20)
    s.tone(np.clip(.7 - x / 40, 0, 1), pal('16161c', '34343e', '666a74'), .3, y < 15)
    fire = (y >= 14) & (y < 21) & (abs(x - 1) < 9) & ((s.x % 5) < 3)
    s.a |= fire
    s.c[fire], s.glow[fire] = pal('6ac8ff')[0], 2.4
    return s


# ---------- who does what, and when ----------
who = lambda k, *w: Act(CASTING[k][1] if k in CASTING else GIANTS[k][1], *w)
DO = {
    'find': dict(you=who('you', (0, 'stop'), (1.95, 'up', 5), (2.8, 'whose_', 4))),
    'dont': dict(you=who('you', (0, 'stop'), (.40, 'who', 3), (2.15, 'stop', 5), (2.65, 'finger0', 5), (3.30, 'finger1', 5), (4.44, 'tight', 2)),
                 man=who('man', (0, 'hide'), (.25, 'touch_', 3), (1.9, 'no', 4), (5.05, 'gone', 4))),
    'first': dict(you=who('you', (0, 'hang1'), (.7, 'hangsee', 4), (4.05, 'hangnod', 4), (4.75, 'hangup', 4), (5.85, 'hang1', 3)),
                  gran=who('gran', *[(i * .34, f'knit{i % 2}', 2) for i in range(6)], (2.02, 'first_', 4), *[(3.95 + i * .34, f'knit{i % 2}', 2) for i in range(6)], (6.0, 'wave', 3)),
                  boss=who('boss', (0, 'wait'), (3.0, 'lean', 4)), kid=who('kid', (0, 'look'), (2.4, 'wait', 4)), examiner=who('examiner', (0, 'lean'), (3.4, 'wait', 4))),
    'splash': dict(giant=who('giant', (0, 'fish'), (.98, 'jerk', 3), (2.3, 'see', 6)), you=who('you', (0, 'hang1'), (1.6, 'hang0', 4), (2.4, 'hangup', 5))),
    'small': dict(giant=who('giant', (0, 'read0'), (.75, 'read1', 5), (1.45, 'look', 5), (2.25, 'small_', 4), (6.35, 'toss', 4)),
                  you=who('you', (0, 'lie'), (1.0, 'lie2', 3), (4.72, 'situp', 2), (4.95, 'hey_', 3))),
    'land': dict(you=who('you', (0, 'land'), (.95, 'sit', 5), (1.9, 'turn', 5)), man=who('man', (0, 'draw0'), (.15, 'draw1', 2), (.34, 'back', 2), (1.35, 'say_', 5), (2.95, 'listen', 4))),
    'me_too': dict(you=who('you', (0, 'turn'), (.45, 'small_', 4), (3.30, 'mark', 5)), man=who('man', (0, 'listen'), (1.55, 'oh', 5), (2.35, 'metoo_', 4), (3.45, 'wall', 6))),
    'lunch': dict(you=who('you', (0, 'shadow'), (1.9, 'burger', 4), (2.75, 'eye', 4), (3.25, 'tear', 4), (3.62, 'chew0', 3), (3.94, 'chew1', 2), (4.05, 'chew0', 2), (4.22, 'mouthful_', 3), (5.10, 'chew0', 2), (5.44, 'gulp', 2)),
                   man=who('man', (0, 'shadow'), (1.95, 'burger', 4), (2.70, 'eye', 4), (3.20, 'tear', 4), (3.62, 'chew1', 3), (3.94, 'chew0', 2), (4.10, 'chew1', 2), (4.34, 'chew0', 2), (4.58, 'chew1', 2), (4.82, 'chew0', 2), (5.06, 'chew1', 2), (5.46, 'gulp', 2)))}

T, SHOTS = [0], []
for _long, _place, _what in ((4.6, Dawn, 'find'), (5.7, Dawn, 'dont'), (2.3, Sky, 'up'), (7.1, Sky, 'first'), (5.0, Lake, 'splash'), (7.1, Lake, 'small'), (2.3, Sky, 'down'), (3.4, Roof, 'land'), (6.3, Roof, 'me_too'), (6.3, Roof, 'lunch')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), _place, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])
SHOTS = PACE.shots(SHOTS)

say = lambda shot, t, *a, **k: voice.say(AT[shot] + t, *a, **k)
LINES = PACE.lines([
    say('find', 2.85, 'whose', 'WHOSE IS THIS?', .20, 'near'),
    say('dont', .30, 'touch', "DON'T TOUCH IT!", .20, 'near', db=1),
    say('first', 2.10, 'first', 'FIRST TIME, DEAR?', .20, 'near'),
    say('small', 2.30, 'giant', 'TOO SMALL.', .20, 'near', db=2),
    say('small', 5.0, 'hey', 'HEY!', .20, 'near'),
    say('land', 1.60, 'say', 'WHAT DID HE SAY?', .20, 'near'),
    say('me_too', .50, 'small', 'TOO SMALL.', .20, 'near'),
    say('me_too', 2.40, 'metoo', 'ME TOO.', .20, 'near'),
    say('lunch', 4.25, 'whose2', 'WHOSE IS THIS?', .20, 'near')])
NAMES = {q['name']: i for i, q in enumerate(LINES)}
ROOMS = {'Dawn': 'street', 'Sky': 'street', 'Lake': 'street', 'Roof': 'street'}


def cues():
    """Every sound and the moment it belongs to."""
    from soundtrack import bed, cue
    at = lambda shot, t, name, *a, **k: cue(AT[shot] + t, name, *a, **k)
    road = lambda shot, t, i, db=-4., **k: at(shot, t, f'run_{i % 8 + 1}', 'foley', db, cut=.30, label='step', **k)
    out = [bed(AT['find'], AT['up'], 'wind', -45), bed(AT['up'], AT['splash'], 'e_wind', -42), bed(AT['splash'], AT['down'], 'lake', -40), bed(AT['splash'], AT['down'], 'night', -46), bed(AT['down'], AT['land'], 'e_wind', -40), bed(AT['land'], T[-1], 'gulls', -46)]
    out += [at('find', .05, 'creak_1', 'foley', -6, cut=1.0, label='the rope creaks'), road('find', .35, 0), road('find', .80, 1), road('find', 1.25, 2), road('find', 1.68, 3, -7), at('find', 1.95, 'flap_1', 'foley', -9, cut=.6, label='pigeons'), at('find', 2.45, 'crumple_1', 'paper', -13, cut=.3, label='a banknote')]
    out += [at('dont', 1.85, 'creak_2', 'foley', -9, cut=.6, label='the rope'), at('dont', 3.72, 'nails_1', 'foley', -6, cut=.12, label='one finger'), at('dont', 4.44, 'winch_1', 'hit', -1, cut=.55, label='the rope goes tight'),
            at('dont', 5.12, 'whoosh_1', 'whoosh', 1, label='up')]
    out += [at('up', .25, 'cloth_1', 'foley', -4, label='washing'), at('up', .62, 'flap_2', 'foley', -4, label='pigeons'), at('up', 1.0, 'whoosh_4', 'whoosh', -5, label='roofs'), at('up', 1.75, 'whoosh_2', 'whoosh', -8, label='a cloud')]
    out += [at('first', .45, 'creak_1', 'foley', -9, cut=.8, pan=.4, label='a sofa on a rope'), at('first', 1.40, 'bell_1', 'foley', -16, cut=.6, pan=.4, label='bus stop'), at('first', 4.72, 'winch_2', 'hit', -3, cut=.7, label='up again'), at('first', 5.80, 'whoosh_3', 'whoosh', -3, label='up')]
    out += [at('splash', .62, 'plop_1', 'foley', -5, label='a bite'), at('splash', 1.05, 'splash_1', 'hit', 3, label='you come out of the lake'), at('splash', 1.62, 'splash_2', 'foley', -9, cut=.9, label='drops'), at('splash', 3.0, 'creak_2', 'foley', -8, cut=1.0, pan=.3, label='the boat creaks')]
    out += [at('small', .25, 'wood_1', 'foley', -5, cut=.4, label='on the ruler'), at('small', 1.45, 'creak_1', 'foley', -14, cut=.7, label='the boat'), at('small', 4.74, 'wood_3', 'foley', -9, cut=.3, label='you sit up'), at('small', 6.55, 'whoosh_2', 'whoosh', -2, label='thrown back')]
    out += [at('down', .02, 'splash_1', 'hit', -5, cut=.6, label='through the lake'), at('down', .55, 'whoosh_1', 'whoosh', -5, label='past everybody'), at('down', 1.35, 'whoosh_4', 'whoosh', -4, label='clouds'), at('down', 2.0, 'cloth_1', 'foley', -4, label='washing')]
    out += [at('land', .30, 'body_1', 'hit', 3, label='you land'), at('land', .46, 'flap_1', 'foley', -5, cut=.7, label='pigeons'), at('land', 1.05, 'cloth_1', 'foley', -9, cut=.4, label='mattress')]
    out += [at('me_too', 3.75, 'pencil_1', 'foley', -11, cut=.5, pan=.3, label='his pencil')]
    out += [at('lunch', .30, 'winch_2', 'foley', -9, cut=.8, label='something comes down'), at('lunch', 1.15, 'creak_1', 'foley', -7, cut=.9, label='a big rope'), at('lunch', 2.22, 'creak_2', 'foley', -5, cut=.6, label='it hangs'), at('lunch', 3.62, 'bite_1', 'foley', 0, label='a bite'),
            at('lunch', 3.98, 'munch_1', 'foley', -5, cut=.35, label='chewing'), at('lunch', 5.42, 'winch_1', 'hit', 0, cut=.8, label='the rope goes tight')]
    # what else you would hear if you stood there
    out += [bed(AT['find'], AT['up'], 'town', -52), bed(AT['first'], AT['splash'], 'e_wind', -46), bed(AT['small'], AT['down'], 'lake', -46), bed(AT['me_too'], T[-1], 'e_wind', -48), at('find', 3.6, 'crow_1', 'voice', -15, pan=-.5, label='a bird'),
            at('dont', .6, 'run_2', 'foley', -10, label='a step closer'), at('dont', 1.1, 'run_3', 'foley', -10, label='a step closer'), at('dont', 2.9, 'gulp_1', 'voice', -14, cut=.5, label='you should not'), at('dont', 4.95, 'screams_1', 'voice', -13, pitch=3, label='you'), at('up', .15, 'whoosh_low', 'whoosh', 0, label='up'),
            at('up', 1.4, 'flap_1', 'foley', -7, label='pigeons'), at('first', .15, 'cloth_1', 'foley', -8, label='your coat'), at('first', 2.9, 'laugh_1', 'voice', -17, cut=1.2, fade_out=.3, pan=.5, label='the people at the bus stop'), at('first', 3.7, 'pencil_2', 'foley', -13, cut=.7, label='knitting'), at('first', 6.5, 'cloth_1', 'foley', -9, label='he goes up'),
            at('splash', 2.2, 'splash_2', 'foley', -14, label='water'), at('splash', 3.9, 'e_boom', 'hit', -7, label='a very big hand'), at('small', .9, 'e_wet_4', 'foley', -9, label='you drip'), at('small', 2.6, 'whoosh_low', 'whoosh', -5, label='the ruler'), at('small', 3.4, 'plop_1', 'foley', -11, label='you drip'), at('small', 5.6, 'plop_1', 'foley', -11, label='you drip'),
            at('down', .9, 'screams_1', 'voice', -12, pitch=3, label='you'), at('down', 1.7, 'gasps_1', 'voice', -12, label='all of them again'), at('land', 1.35, 'e_leaves', 'foley', -9, label='sand'), at('land', 2.2, 'gulls', 'foley', -14, anchor='start', cut=1., fade_out=.3, label='a bird'), at('me_too', 1.6, 'sigh_2', 'voice', -11, label='it is not easy'),
            at('me_too', 3.0, 'e_leaves', 'foley', -12, label='sand'), at('me_too', 5.2, 'sniff_1', 'voice', -11, label='he sniffs'), at('lunch', 1.7, 'sniff_2', 'voice', -9, label='a smell'), at('lunch', 3.1, 'gulp_1', 'voice', -13, cut=.5, label='it is probably fine')]
    return PACE.cues(out)


def music():
    """An early morning. Then up, and it gets bigger. Above the clouds there is only the sea."""
    from music import tune
    s = lambda shot, t: AT[shot] + t
    return [tune(.05, s('dont', 3.62), 'dawn', -2, end='cut', fade=(.4, .1), room='street'), tune(s('up', .02), s('first', 4.9), 'flamenco', 0, fade=(.05, 2.6)), tune(s('first', 4.3), s('splash', .58), 'prayer', -1, end='cut', fade=(1.6, .1), room='field'),
            tune(s('splash', 1.5), s('small', 6.5), 'threat', 0, at=1.5, end='cut', fade=(1.4, .1), room='field'), tune(s('small', 7.1) - .55, s('land', .26), 'flamenco', 1, at=3.7, end='cut', room='street'),
            tune(s('land', 1.7), s('lunch', 1.05), 'piano', -2, fade=(.8, 1.6)), tune(s('lunch', 2.3), s('lunch', 5.36), 'stare', -3, end='cut', fade=(.8, .1))]
