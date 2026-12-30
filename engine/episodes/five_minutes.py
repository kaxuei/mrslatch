"""I sold five minutes: in this town you pay with minutes of your life. Somebody had used yours very well."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np
from mathutils import Matrix
from mathutils import Vector as V

import company
import cutouts
import folk
import pace
import town
import townsfolk
import voice
from acting import Act, arm, pose, seated, stand
from company import F, S, cycle, each, halo, hand, step
from pixel import Skin, pal, slab
from ran_past import HOURS, aim, power
from robbing_the_bank import Eyes
from stage import N, P, SM, Actor, Bits, Stage, planks, shine, stones, wet
from town import BLACK_, GREY_, letters
from townsfolk import Local

FILM = os.path.basename(__file__)[:-3]
WHO = town.people()
said = lambda name, rest='press': voice.mouth(FILM, LINES[NAMES[name]], 0, rest)
A = np.array
WOOL = pal('8a2a24', 'c84a34', 'e8b84a', '2e7a74', 'e8dcc0', '5a4a8a')      # the colors she knits with, in every film
WOOD_ = pal('2a1810', '4a2e1c', '6e4a2e', '94683f', 'b88a58')
GOLD = pal('6a3a08', 'b06a10', 'f0a828', 'ffd868', 'fff4c0')
INK = pal('1c1420')[0]


# ---------- things ----------
def brolly(colors, hole=False, w=100, h=92):
    """An umbrella from the side. Its handle is at the bottom. hole: the one that costs five minutes."""
    s = Skin(w, h, 3)
    x, y = s.x - w / 2 + .5, s.y
    c = np.asarray(colors)
    top = 44 - 38 * np.sqrt(np.clip(1 - (x / 49) ** 2, 0, 1))
    hem = 44 - 5 * np.abs(np.sin((x / 49) * math.pi * 2.5)) * (abs(x) < 49)
    roof_ = (y > top) & (y < hem) & (abs(x) < 49)
    stick = (abs(x) < 1.3) & (y > 2) & (y < h - 5) | (abs(np.hypot(x - 4, y - h + 7) - 4) < 1.4) & (y > h - 8)
    s.a = roof_ | stick
    s.tone(np.clip(.6 - x / 60, 0, 1), WOOD_[1:], .3, stick)
    fold = np.abs(((x / np.sqrt(np.clip(1 - ((y - 46) / 46) ** 2, .05, 1)) / 49) * 2.5) % 1 - .5) * 2      # the ribs meet at the tip
    s.tone(np.clip(.95 - (y - top) / 70 - x / 190 - .30 * (fold > .90) + (s.blotch(7, 4) - .5) * .25, 0, 1), c, .35, roof_)
    if hole:
        r = np.hypot((x - 9) * .9, y - 24) + 5 * (s.blotch(4, 8) - .5)
        s.c[roof_ & (r < 11.5)] = c[0] * .7
        s.a &= ~(roof_ & (r < 9))
        s.a |= stick
    s.up = np.where(fold > .85, .1, .6)
    return s


def jar(k=0, name='', left=1., tint=GOLD, big=1):
    """Minutes, kept in glass. left: how full it is. k: which kind of jar."""
    w, h = ((40, 54), (48, 44), (34, 62), (44, 50))[k % 4]
    w, h = w * big, h * big
    s = Skin(w, h, 3 + k)
    x, y = (s.x - w / 2 + .5) / (w / 2), s.y / h
    neck = .70 + .06 * (k % 3)
    body = np.where(y < .20, neck, np.where(y < .30, neck + (1 - neck) * (y - .20) / .10, 1.)) * .98
    lid = (y < .15) & (abs(x) < neck + .06)
    s.a = (abs(x) < body) & (np.hypot(np.maximum(abs(x) - .82, 0) / .18, np.maximum(y - .93, 0) / .07) < 1.02) & (y > .02)
    glass = s.a & ~lid
    s.tone(np.clip(.34 + .4 * (abs(x) > body - .12) + .5 * ((x > -.74) & (x < -.60)) + (s.blotch(8 * big, 2) - .5) * .2, 0, 1), pal('14202c', '2a4250', '5c8490', 'b4d8d8', 'f0fffa'), .35, glass)
    top = .94 - .58 * left
    sand = glass & (abs(x) < body - .12) & (y > top + .03 * np.sin(x * 5 + k)) & (y < .94)
    v = np.clip(.35 + .55 * s.blotch(5 * big, 5 + k) + .25 * np.sin((x + y * 1.4) * 9) - abs(x) * .3, 0, 1)
    s.tone(v, tint, .4, sand)
    s.glow[sand] = (.35 + 1.0 * v[sand] ** 2)
    s.tone(np.clip(.75 - abs(x) * .4 - .3 * ((s.x // max(2 * big, 2)) % 2 == 0) * (y > .06), 0, 1), [pal('3a2410', '6a4620', 'a8763a', 'e0b468'), pal('2c3440', '566270', '8c98a4', 'd4dcdc'), pal('4a1214', '7c2426', 'b84a40', 'ea8a70')][k % 3], .3, lid)
    if name:
        n, tag = 8 * big, (abs(x) < .74) & (y > .52) & (y < .80)
        s.c[tag], s.glow[tag] = pal('f2e6c8')[0], .05
        s.c[tag & ((abs(x) > .70) | (y < .535) | (y > .785))] = pal('b89a68')[0]
        s.c[letters(s, name, w / 2, h * .66, n + 2 * big) & tag] = INK
    return s


def hanky():
    s = Skin(20, 24, 3)
    s.a = (abs(s.x - 9.5) < 8.5 - .2 * np.sin(s.y * .8)) & (s.y > 1) & (s.y < 21 + 2 * np.sin(s.x * .9))
    s.tone(np.clip(.75 + .3 * np.sin(s.x * .7 + s.y * .2) - s.y / 80, 0, 1), pal('8a8ea0', 'bcc0ca', 'e8e8e8', 'ffffff'), .3)
    return s


def cone(k):
    """Three scoops, and nobody else gets any."""
    s = Skin(26, 58, 3 + k)
    x, y = s.x - 12.5, s.y
    s.a[:] = False
    w = (y > 30) & (abs(x) < 8 - (y - 30) * .29)
    s.a |= w
    s.tone(np.clip(.7 - x / 20 - .35 * (((s.x + s.y) % 7 < 1) | ((s.x - s.y) % 7 < 1)), 0, 1), pal('6a3a14', 'a8682c', 'dca458', 'f8d490'), .3, w)
    for i, (cy, c) in enumerate(((26, ('8a4a5a', 'd88a9a', 'ffc8cc', 'fff0ec')), (17, ('8a7a4a', 'd8c484', 'f8ecb8', 'fffbe4')), (8, ('3a6a5a', '6ab09a', 'a8e0c8', 'e4fff4'))) if k else
                            ((26, ('3a1c10', '6a3a20', 'a06438', 'd49a68')), (17, ('8a4a5a', 'd88a9a', 'ffc8cc', 'fff0ec')), (8, ('4a3a7a', '8070b8', 'b8a8e8', 'ece4ff')))):
        d = np.hypot(x / 1.12, y - cy)
        m = d < 8.6
        s.a |= m
        s.tone(np.clip(.9 - (d / 8.6) ** 2 * .35 - (x * .3 + (y - cy)) / 8.6 * .28, 0, 1), pal(*c), .3, m)
    return s


TODO = 'HORSE', '2 ICE CREAMS', 'CHURCH ROOF', 'HIS HAT', 'DANCE'


def notes():
    """It was in your pocket. It is not your handwriting."""
    s = Skin(190, 250, 3)
    x, y = s.x, s.y
    s.a = (x + 3 * np.sin(y * .05) > 4) & (x < 186 + 2 * np.sin(y * .09)) & (y > 3 + 2 * np.sin(x * .3) * (x % 9 < 5)) & (y < 246)
    s.tone(np.clip(.80 + (s.blotch(18, 3) - .5) * .35 - .12 * (abs(y - 126) < 1.5) - .1 * (abs(x - 95) < 1.5), 0, 1), pal('a89468', 'd0bf94', 'ecdfba', 'fbf4da'), .35)
    s.c[(y % 40 > 38) & (y > 40)] = pal('b8b4b8')[0]
    for i, r in enumerate(TODO):
        w = 17 if len(r) > 9 else 20
        s.c[letters(s, r, 106, 34 + 44 * i, w)] = pal('2a3a7a')[0]
        s.c[(abs(x - 24) < 9) & (abs(y - 34 - 44 * i) < 9) & ~((abs(x - 24) < 7.4) & (abs(y - 34 - 44 * i) < 7.4))] = pal('2a3a7a')[0]
        if i < 4:                                                  # done
            q = np.where(x < 22, (x - 16) * 1.0 + 30, 58 - x * 1.0) + 44 * i
            s.c[(abs(y - np.where(x < 23, x + 14, 60 - x) - 44 * i) < 2.4) & (x > 15) & (x < 38)] = pal('c83a2a')[0]
    for X, Y in ((150, 60), (60, 150), (128, 214)):                # rain
        r = np.hypot(x - X, y - Y) < 7
        s.c[r] = s.c[r] * .86
    return s


def seg(s, p, q, r0, r1, colors, dark=0.):
    """A rounded piece from p to q."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    t = np.clip(((s.x - p[0]) * dx + (s.y - p[1]) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
    r = r0 + (r1 - r0) * t
    ex, ey = s.x - p[0] - t * dx, s.y - p[1] - t * dy
    m = np.hypot(ex, ey) < r
    s.a |= m
    s.tone(np.clip(.60 - dark - (ey * .34 + ex * .10) / r + (s.blotch(7, 3) - .5) * .30, 0, 1), colors, .35, m)
    return m


BAY, MANE = pal('2a1008', '54240e', '8a4418', 'b86c30', 'e0a060'), pal('08060a', '181218', '2e242c', '4a3c44')


def horse(ph):
    """The horse of the police. It has waited years for this."""
    s = Skin(256, 196, 3)
    s.a[:] = False
    up = 6 * math.sin(2 * math.pi * ph)
    a = lambda q, k: math.sin(2 * math.pi * (ph + q)) * k
    X0, X1, Y = 74, 158, 84 - up                                   # hips, shoulders, back
    for far in (1, 0):                                             # the legs on the other side first
        for X, q, back in ((X0, .0 + .12 * far, 1), (X1, .46 + .12 * far, 0)):
            h = a(q, 50) + (6 if back else 10)
            f = h - (46 + 34 * math.cos(2 * math.pi * (ph + q))) * (1 if back else -.0) + (0 if back else -30 - 40 * max(-math.cos(2 * math.pi * (ph + q)), 0))
            kx, ky = X + 44 * math.sin(math.radians(h)), Y + 26 + 44 * math.cos(math.radians(h))
            fx, fy = kx + 44 * math.sin(math.radians(f)), min(ky + 44 * math.cos(math.radians(f)), 186)
            seg(s, (X, Y + 20), (kx, ky), 17 if back else 13, 8, BAY, .22 * far), seg(s, (kx, ky), (fx, fy), 7.5, 5, BAY, .22 * far)
            seg(s, (fx, fy), (fx + 5, fy + 5), 6, 7, MANE, .1 * far)
    for i in range(7):                                             # the tail
        seg(s, (X0 - 24 - i * 7, Y - 2 + i * i * .5 - a(i * .06, 5)), (X0 - 31 - i * 7, Y + (i + 1) ** 2 * .5 - 2 - a(i * .06, 5)), 6 - i * .3, 5.6 - i * .3, MANE)
    seg(s, (X0 - 6, Y + 6), (X1 + 2, Y + 6), 27, 25, BAY), seg(s, (X0 - 4, Y + 2), (X0 + 4, Y + 10), 28, 26, BAY)
    n = 4 * math.sin(2 * math.pi * ph + 1)
    seg(s, (X1 + 6, Y - 4), (X1 + 42, Y - 44 + n), 21, 13, BAY), seg(s, (X1 + 42, Y - 46 + n), (X1 + 70, Y - 26 + n), 13, 8, BAY)
    seg(s, (X1 + 54, Y - 44 + n), (X1 + 74, Y - 29 + n), 3, 3, pal('d8ccb8', 'f0e8d8', 'ffffff'))      # its blaze
    seg(s, (X1 + 36, Y - 58 + n), (X1 + 33, Y - 70 + n), 5, 2, BAY)
    for i in range(9):
        seg(s, (X1 + 32 - i * 5, Y - 58 + i * 6 + n * (1 - i / 9)), (X1 + 20 - i * 6, Y - 54 + i * 6.6 + n * (1 - i / 9) + a(i * .1, 3)), 6, 5, MANE)
    e = np.hypot(s.x - X1 - 48, s.y - Y + 46 - n) < 2.6
    s.c[e] = pal('0a0608')[0]
    s.c[(abs(s.x - X1 - 47) < .8) & (abs(s.y - Y + 47 - n) < .8)] = 1
    m = s.a & (abs(s.x - 112 + (s.y - Y) * .05) < 24) & (s.y > Y - 24) & (s.y < Y + 22)      # its blanket, with the star
    s.tone(np.clip(.7 - (s.y - Y) / 90 + (s.blotch(6, 4) - .5) * .2, 0, 1), pal('0c1430', '16224a', '243668', '3a5290'), .3, m)
    s.c[m & ((abs(abs(s.x - 112) - 21) < 1.6) | (s.y > Y + 18))] = pal('d8b040')[0]
    s.c[m & (np.abs(s.x - 112) + np.abs(s.y - Y - 2) < 8)] = pal('d8b040')[0]
    return s


BACK = 1.34                                                    # how high its back is


# ---------- people ----------
class Scarfed(Local):
    """Somebody in the scarf that she has been knitting in four other films."""
    def __init__(self, *a, **q):
        super().__init__(*a, **q)

        def wool(w, h):
            s = Skin(max(w, 6), max(h, 6), 5)
            s.c[:] = WOOL[(s.y * 7 // s.h + s.x * 9 // s.w) % 6] if s.h < s.w else WOOL[(s.y * 11 // s.h) % 6]
            s.c *= (.80 + .24 * (((s.x + s.y // 2) % 4) < 2))[..., None]
            s.up = ((s.x + s.y // 2) % 4 < 2) * .8
            return s
        self.fixed['scarf'] = folk.loft([(.052, .096, .104, .004), (.036, .126, .134, .002), (-.010, .142, .152, -.004), (-.046, .124, .136, -.008)], 14)
        self.parts['scarf'] = folk.Part(f'{self.name}_scarf', self.fixed['scarf'], wool, True)
        ring = lambda x, y, z, w: [(x - w, y, z), (x - w, y - .022, z), (x + w, y - .022, z), (x + w, y, z)]
        for i, (x, long) in enumerate(((.050, .40), (.098, .30))):
            self.fixed[f'tail{i}'] = A([ring(x + .004 * j, -.150 - .030 * min(j, 2) + .010 * i, -.012 - long * j / 6, .036) for j in range(7)])
            self.parts[f'tail{i}'] = folk.Part(f'{self.name}_tail{i}', self.fixed[f'tail{i}'], wool, True)


class Pulled(Local):
    """His own hat, down to the nose."""
    def __init__(self, *a, **q):
        super().__init__(*a, **q)
        for k in ('hat', 'peak', 'visor', 'brim'):
            if k in self.fixed:
                self.fixed[k] = self.fixed[k] * A((1.06, 1.06, 1.)) - A((0, 0, .098))


HIM = S(skin='deep', coat=pal('2a1c3a', '46305a', '6a4c82', '9a78b0', 'c8b0d8'), shirt=pal('b0a088', 'd4c8ac', 'f0e8d0'), hair=BLACK_, locks=folk.curly, trousers=pal('2a2c30', '44484e', '646a72', '8a929c'), shoes=pal('1c0f0a', '3a2014', '5e3822', '8a5a38'), smart=True, seed=135, body=S(tall=1.05, wide=.96))
HER = S(skin='fair', top='plain', coat=pal('5a2c10', '8a4a1c', 'c07434', 'e4a45c', 'f8d49c'), shirt=pal('d8c890', 'f0e6b8', 'fff8dc'), hair=pal('3a1408', '6a2810', 'a04a1c', 'd07a34', 'f0b070'), locks=folk.long_hair, skirt=.56, trousers=pal('3a1c1c', '5c3030', '805048', 'a87c6c'), shoes=pal('14304a', '245070', '4a80a0', '88b8cc'), smart=True, made_up=True, seed=137, body=S(tall=.96, wide=.94))
PEOPLE = {
    **townsfolk.FOLK, **townsfolk.POLICE, 'you': S(), 'you2': S(), 'chief': WHO['chief'], 'chief2': WHO['chief'], 'cop': WHO['cop'], 'cop2': WHO['cop2'], 'gran': WHO['gran'],
    'ghost': {**{k: v for k, v in WHO['gran'].items() if k in ('skin', 'hair', 'locks', 'age', 'glasses', 'seed', 'body')}},      # her, in your coat. Only puddles show it
    'old': S(skin='fair', top='knit', coat=pal('14261c', '213d2c', '35593f', '5a8262', '93b494'), shirt=pal('b0a488', 'd4c9ac', 'f0e9d2'), trousers=pal('2c1e18', '48342a', '6a5040', '927460'), shoes=pal('1c0f0a', '3a2014', '5e3822', '8a5a38'), smart=True,
             hair=GREY_, locks=folk.swept, moustache=True, age=1, iris=('1c3a5a', '5a90b8'), seed=131, body=S(tall=1.04, wide=.94, hunch=8, limb=.94)),
    'trader': S(skin='warm', top='coat', coat=pal('1a0c20', '321a3c', '502c5c', '7a4c86', 'ae84b6'), shirt=pal('5a3a08', '9a6a14', 'd8a838', 'f8dc84'), trousers=pal('101016', '1e1e28', '32323e', '50505e'), shoes=pal('0b0b10', '1c1a22', '3a3640', '7a7480'), smart=True, hair=BLACK_, locks=folk.swept, moustache=True,
                hat=S(kind='bowler', colors=pal('120a18', '241630', '3a2648', '5c4070'), band=pal('d8a838')[0]), seed=133, body=S(tall=1.10, wide=.88, limb=.90)),
    'him': HIM, 'her': HER, 'him2': {**HIM, 'hair': GREY_, 'beard': True, 'glasses': True, 'age': 1}, 'her2': {**HER, 'hair': GREY_, 'locks': folk.bun, 'age': 1, 'glasses': True}}
BROLLIES = {'lady': ('5a0c14', '98202a', 'd84a4a', 'f49a80'), 'postie': ('16304a', '24507a', '3a78aa', '6aa4cc'), 'grandpa': ('24380e', '4a6a20', '7a9a3a', 'b8d078'), 'nurse': ('4a1c3c', '783060', 'a85088', 'd484b0'), 'punk': ('08080c', '1a1a22', '30303c', '505060')}
THINGS = {'you': (('holed', lambda: brolly(pal('1c2c44', '30507a', '5a84ac', '9cc0d8'), True)), ('cone0', lambda: cone(0)), ('cone1', lambda: cone(1))), 'ghost': (('none', hanky), ('holed', lambda: brolly(pal('1c2c44', '30507a', '5a84ac', '9cc0d8'), True))),
          'trader': (('sale', lambda: brolly(pal('1c2c44', '30507a', '5a84ac', '9cc0d8'), True)),), 'gran': (('jar', lambda: jar(0, '', .55)),), 'baker': (('till', lambda: jar(1, '', .85)),),
          **{k: (('brolly', lambda c=c: brolly(pal(*c))),) for k, c in BROLLIES.items()}, **{k: (('hanky', hanky),) for k in ('chief', 'cop', 'cop2', 'cop3', 'cop4', 'cop5', 'cop6')}}
person = company.maker(PEOPLE, THINGS, {'old': Scarfed, 'you2': Scarfed, 'chief2': Pulled})
HOLD = lambda yaw, side='R', **q: {'held': {'brolly': (side, (0, 0, -.05), -yaw, 0)}, **q}

ROUND = 24                                                     # one turn of the dance


def waltz(lead, face, tall=1.):
    """Once around each other. Whoever leads holds the other's back, the other one the shoulder. Frame 0: standing on the right, looking left."""
    out = {}
    for k in range(ROUND):
        a, b = 2 * math.pi * k / ROUND, 2 * math.pi * k / 8
        yaw = math.degrees(math.atan2(-math.cos(a), math.sin(a)))
        side, near = ('L', 'R') if lead else ('R', 'L')
        s = 1 if lead else -1
        p = pose(stand(1 if math.sin(b) > 0 else -1), yaw=yaw, lean=-3, nod=2, look=10 * s, hips=.690 + .010 * math.cos(2 * b),
                 l=(.09, -.10 * math.sin(b), .040 * max(math.cos(b), 0)), r=(-.09, .10 * math.sin(b), .040 * max(-math.cos(b), 0)), lt=-12 * max(math.cos(b), 0), rt=-12 * max(-math.cos(b), 0), lc='rest', rc='rest', cloth=(.03 * s, .01), hair=(.01 * s, 0))
        out[f'waltz{k}'] = pose(p, **{side: (.41 * s, -.35, 1.12 / tall), near: (-.11 * s, -.44, (1.02 if lead else 1.24) / tall)}), face
    return out


_front = lambda yaw, **q: stand(1, yaw=yaw, **{side: v for side, v in (('L', (.41, -.35, 1.12)), ('R', (-.11, -.44, 1.02)))}, **q)
COLD = dict(L=arm(44, -4, 112, 28, 30), R=arm(38, -4, 106, 32, 30), lc='fist', rc='fist', shrug=.05)
GRIP = arm(58, 0, 26, 4, 80)                                    # a hand to shake
YOU = {
    **{f'wet{i}': (stand(1, yaw=62, lean=6, nod=8 + 2 * i, sway=(.006 * (-1) ** i, 0), **COLD), F('tired', 'wobble')) for i in (0, 1)},
    'look': (stand(1, yaw=62, lean=4, nod=-6, **COLD), F('hopeful', 'press')),
    'take': (stand(1, yaw=66, lean=7, nod=-4, R=arm(6, 10, 30, 12), L=arm(60, 8, 58, 0, 30), lc='grip'), F('hopeful')),                # the other hand, for the umbrella
    'have': (stand(1, yaw=66, lean=4, nod=-6, R=arm(6, 10, 30, 12), L=arm(44, 6, 100, 6, 30), lc='fist', held={'holed': ('L', (0, 0, -.05), -66, 0)}), F('hopeful')),
    'shake': (stand(1, yaw=74, lean=5, nod=0, R=GRIP, L=arm(40, 6, 104, 6, 20), lc='fist', rc='grip', held={'holed': ('L', (0, 0, -.05), -74, 0)}), F('hopeful')),
    **{f'under{i}': (stand(-1, yaw=30, lean=0, nod=n, look=l, R=arm(46, 2, 112, 10, 20), L=arm(4, 9, 20, 10), rc='fist', **{'held': {'holed': ('R', (0, 0, -.05), -30, 0)}}), F(*f)) for i, (n, l, f) in enumerate(((-2, 0, ('hopeful',)), (-24, 6, ('confused',)), (4, 0, ('bored', 'press'))))},
    **cycle('walk', 12, lambda ph: pose(folk.walk(ph), yaw=78, nod=14, lean=6, **COLD), F('tired', 'wobble')),
    **waltz(False, F('happy', 'smile')),
    **{f'lost_{m}': (pose(_front(64, nod=(-2, -6, 0, -3)[i], tilt=(0, 3, -2, 1)[i], lean=-5), R=(-.41, -.35, 1.12), L=(.11, -.44, 1.24)), F('confused', m)) for i, m in enumerate(company.TALK)},
    'freeze': (pose(_front(64, nod=-2, lean=-6, look=-30), R=(-.41, -.35, 1.12), L=(.11, -.44, 1.24)), F('shock', 'press')),
    'let': (stand(-1, yaw=56, nod=2, L=arm(30, 20, 60, 10, 40), R=arm(30, 20, 56, 10, 40), lc='spread', rc='spread'), F('confused', 'oo')),
    'after': (stand(-1, yaw=100, nod=4, look=-10, L=arm(10, 10, 30, 10, 20), R=arm(10, 10, 26, 10, 20)), F('sad', 'press')),
    'hear': (stand(1, yaw=120, nod=10, look=-20, L=arm(8, 9, 30, 10, 20), R=arm(8, 9, 26, 10, 20)), F('shock', 'press')),
    'soft': (stand(1, yaw=60, nod=8, look=10, L=arm(8, 9, 30, 10, 20), R=arm(8, 9, 26, 10, 20)), F('sad', 'press')),
    **{f'tap{i}': (stand(-1, yaw=30, nod=36, L=arm(6, 9, 24, 10, 20), R=arm(6, 9, 24, 10, 20), **q), F('sad', 'smile')) for i, q in enumerate((dict(lt=0, rt=0), dict(lt=26, rt=0), dict(lt=0, rt=26)))},
    **each('more', stand(1, yaw=66, lean=8, nod=0, R=arm(64, 4, 24, 4, 30), L=arm(60, 4, 30, 4, 30), rc='rest', lc='rest'), F('hopeful'), .6),
    'ride': (seated(top=0., floor=None, yaw=80, lean=8, nod=-6, L=arm(150, 22, 14, 0, 0), R=arm(52, 4, 40, 10, 20), lc='spread', rc='grip', cloth=(.10, .03), hair=(.05, .01)), F('joy', 'laugh')),
    'eat': (stand(1, yaw=10, nod=6, look=26, L=(.27, -.30, 1.02), R=(-.27, -.30, 1.04), lc='grip', rc='grip', held={'cone0': ('L', (.01, 0, -.20), -10, 0), 'cone1': ('R', (-.01, 0, -.20), -10, 0)}), F('happy', 'oh')),
    'eat2': (stand(-1, yaw=10, nod=6, look=-26, L=(.27, -.30, 1.04), R=(-.27, -.30, 1.02), lc='grip', rc='grip', held={'cone0': ('L', (.01, 0, -.20), -10, 0), 'cone1': ('R', (-.01, 0, -.20), -10, 0)}), F('joy', 'tongue')),
    'slide': (S(yaw=80, lean=-16, nod=-2, hips=.125, feet={'L': (.10, -.74, .10), 'R': (-.10, -.66, .16)}, toes={'L': 58, 'R': 48}, arms={'L': arm(160, 16, 12, 0, 0), 'R': arm(150, 18, 16, 0, 0)}, curl={'L': 'spread', 'R': 'spread'}, cloth=(-.08, .06), hair=(-.05, .02)), F('joy', 'laugh')),
    'pull0': (stand(1, yaw=78, lean=2, nod=-10, hips=.70, L=(.12, -.44, 1.60), R=(-.12, -.44, 1.60), lc='grip', rc='grip'), F('sly', 'grin')), 'pull1': (stand(1, yaw=78, lean=6, nod=-2, L=(.12, -.44, 1.44), R=(-.12, -.44, 1.44), lc='grip', rc='grip'), F('joy', 'laugh'))}
YOU2 = {'alone': (stand(1, yaw=16, nod=6, L=arm(6, 9, 24, 10, 20), R=arm(44, -8, 128, 44, 60), rc='rest'), F('sad', 'smile')), 'alone2': (stand(-1, yaw=16, nod=-8, look=20, L=arm(6, 9, 24, 10, 20), R=arm(44, -8, 128, 44, 60), rc='rest'), F('hopeful', 'smile')),
        'alone3': (stand(-1, yaw=16, nod=14, look=0, L=arm(40, -8, 124, 44, 60), R=arm(44, -8, 128, 44, 60), lc='grip', rc='grip'), F('relief', 'smile'))}
GHOST = {**cycle('walk', 12, lambda ph: pose(folk.walk(ph), yaw=78, nod=8, lean=6, **COLD), F('kind', 'smile')), **{f'wet{i}': (stand(1, yaw=62, lean=6, nod=8 + 2 * i, sway=(.006 * (-1) ** i, 0), **COLD), F('kind', 'smile')) for i in (0, 1)}, 'look': (stand(1, yaw=62, lean=4, nod=-6, **COLD), F('kind', 'smile')), 'shake': (stand(1, yaw=74, lean=5, nod=0, R=GRIP, L=arm(-4, 10, 24, 10, 10), rc='grip'), F('kind', 'smile')),
         **waltz(False, F('joy', 'smile'), .90), 'ready': (pose(_front(64, nod=-6), R=(-.41, -.35, 1.2), L=(.11, -.44, 1.34)), F('joy', 'smile'))}
GHOST.update({k: (YOU[k][0], F('kind', 'smile')) for k in ('take', 'have', 'shake')})      # what you do, she does down there
YOU['ready'] = pose(_front(64, nod=-4, tilt=6), R=(-.41, -.35, 1.12), L=(.11, -.44, 1.24)), F('kind', 'smile')      # she is in there
_seat = dict(top=.46, tall=1.04)
OLD = {
    **waltz(True, F('joy', 'smile'), 1.04), 'hold': (_front(64, nod=2), F('hopeful', 'smile')),
    **each('stopped', stand(-1, yaw=64, nod=8, L=arm(14, 12, 40, 14, 40), R=arm(14, 12, 36, 14, 40)), F('sad'), .5),
    **cycle('go', 12, lambda ph: pose(folk.walk(ph), yaw=150, nod=12), F('sad')), 'turn': (stand(1, yaw=30, nod=10, L=arm(10, 10, 30, 10, 20), R=arm(10, 10, 30, 10, 20)), F('sad', 'press')),
    'sit': (seated(**_seat, yaw=8, lean=2, nod=6, L=arm(24, 6, 58, 24, 40), R=arm(24, 6, 58, 24, 40)), F('sad', 'press')), 'past': (seated(**_seat, yaw=8, lean=-2, nod=-6, look=26, L=arm(24, 6, 58, 24, 40), R=arm(24, 6, 58, 24, 40)), F('tired', 'calm')),
    **each('here', stand(1, yaw=62, lean=4, nod=2, L=arm(56, 4, 30, 0, 90), R=arm(48, 8, 36, 0, 90), lc='rest', rc='rest'), F('hopeful'), .5), **cycle('walk', 12, lambda ph: pose(folk.walk(ph), yaw=78, look=-14, R=arm(26, 20, 84, 40, 20)), F('kind', 'smile'))}
_lap = dict(top=.46, tall=.90, L=arm(26, 4, 74, 40, 40), R=arm(26, 4, 74, 40, 40), lc='grip', rc='grip', held={'jar': ('LR', (0, -.05, -.16), 14, 0)})
GRAN = {
    'calm': (seated(**_lap, yaw=-14, lean=8, nod=10), F('calm')), 'watch': (seated(**_lap, yaw=-14, lean=6, nod=0, look=40), F('kind', 'smile')),
    **each('me', seated(**_lap, yaw=-14, lean=6, nod=-10, look=-34), F('kind'), .6), **each('knows', seated(**_lap, yaw=-14, lean=6, nod=2, look=46), F('sad'), .5),
    **cycle('walk', 12, lambda ph: pose(folk.walk(ph, stride=.17), yaw=78, look=20, nod=-6, L=arm(48, 24, 70, 0, 30)), F('kind', 'smile'))}
CRY = {'cry0': (stand(1, yaw=30, nod=12, R=arm(58, -10, 134, 34, 40), L=arm(6, 9, 26, 10, 20), rc='grip', held={'hanky': ('R', (.01, -.02, -.14), -30, 0)}), F('crying')), 'cry1': (stand(-1, yaw=20, nod=4, tilt=8, L=arm(34, -8, 112, 44, 40), R=arm(34, -8, 112, 44, 40)), F('joy', 'wobble')),
       'cry2': (stand(1, yaw=24, nod=18, L=arm(60, -8, 140, 40, 40), R=arm(60, -8, 140, 40, 40)), F('crying', 'frown'))}
CHIEF = {**CRY, **each('where', stand(-1, yaw=22, nod=2, R=arm(50, -4, 122, 30, 40), L=arm(24, 26, 70, 0, 80), rc='grip', lc='spread', held={'hanky': ('R', (.01, -.02, -.14), -22, 0)}), F('crying'), 1.),
         'proud': (stand(1, yaw=26, nod=0, L=arm(-10, 30, 80, 60), R=arm(-10, 30, 80, 60), lc='fist', rc='fist'), F('strict')), 'blind': (stand(-1, yaw=26, lean=-6, nod=4, L=arm(60, 50, 40, 0, 20), R=arm(66, 50, 40, 0, 20), lc='spread', rc='spread'), F('shock', 'oh'))}
SHOP = {'shop': (stand(1, yaw=70, nod=4, R=arm(46, 2, 112, 10, 20), L=arm(4, 9, 20, 10), rc='fist', **HOLD(70)), F('calm')), **cycle('walk', 12, lambda ph: pose(folk.walk(ph), yaw=78, R=arm(46, 2, 112, 10, 20), rc='fist', **HOLD(78)), F('calm')), 'shop2': (stand(-1, yaw=30, nod=8, look=20, R=arm(46, 2, 112, 10, 20), L=arm(30, 9, 70, 10, 40), rc='fist', **HOLD(30)), F('kind'))}
BUYER = {'pay': (stand(1, yaw=66, lean=4, nod=12, R=arm(58, 0, 22, 0, 170), L=arm(4, 9, 22, 10), rc='spread'), F('calm')), 'ouch': (stand(1, yaw=66, lean=0, nod=14, R=arm(50, 0, 40, 0, 170), L=arm(4, 9, 22, 10), rc='spread'), F('confused', 'press'))}
BAKER = {'till': (stand(-1, yaw=58, nod=12, L=arm(40, 0, 66, 24, 60), R=arm(40, 0, 66, 24, 60), lc='grip', rc='grip', held={'till': ('LR', (0, -.06, -.10), -58, 0)}), F('kind')), 'thanks': (stand(-1, yaw=58, nod=2, L=arm(40, 0, 66, 24, 60), R=arm(40, 0, 66, 24, 60), lc='grip', rc='grip', held={'till': ('LR', (0, -.06, -.10), -58, 0)}), F('happy', 'smile'))}
TRADER = {**each('offer', stand(1, yaw=60, lean=8, nod=4, tilt=6, L=arm(20, 10, 80, 30, 40), R=arm(58, 10, 60, 0, 30), rc='fist', held={'sale': ('R', (0, 0, -.05), -60, 0)}), F('sly'), .8), 'let': (stand(1, yaw=60, lean=8, nod=4, tilt=6, L=arm(20, 10, 80, 30, 40), R=arm(58, 10, 60, 0, 30), rc='spread'), F('smug', 'grin')), 'deal': (stand(1, yaw=74, lean=5, nod=2, R=GRIP, L=arm(10, 10, 60, 30, 40), rc='grip'), F('smug', 'grin')),
          'rub': (stand(-1, yaw=60, lean=4, nod=2, tilt=-6, L=arm(34, -8, 104, 40, 40), R=arm(34, -8, 104, 40, 40), lc='rest', rc='rest'), F('sly', 'grin'))}
WALK = lambda yaw, **q: cycle('walk', 12, lambda ph: pose(folk.walk(ph), yaw=yaw, **q), F('happy', 'smile'))
IN = lambda: cycle('in', 12, lambda ph: pose(folk.walk(ph), yaw=172), F('happy'))
YOUNG = {**WALK(78, look=-20), **IN()}
AGED = {'old0': (stand(1, yaw=26, nod=0, look=14, L=arm(30, -6, 100, 40, 40), R=arm(10, 10, 30, 10, 20)), F('kind', 'smile')), 'old1': (stand(1, yaw=26, nod=4, look=40, tilt=8, L=arm(30, -6, 100, 40, 40), R=arm(10, 10, 30, 10, 20)), F('happy', 'laugh'))}
COPS = 'cop5', 'cop4', 'cop3', 'cop2', 'cop6', 'cop'
CASTING = {'you': (person('you'), YOU), 'you2': (person('you2'), YOU2), 'ghost': (person('ghost'), GHOST), 'old': (person('old'), OLD), 'gran': (person('gran'), GRAN), 'chief': (person('chief'), CHIEF), 'trader': (person('trader'), TRADER), 'baker': (person('baker'), BAKER), 'student': (person('student'), BUYER),
           **{k: (person(k), dict(SHOP)) for k in BROLLIES}, **{k: (person(k), dict(CRY)) for k in COPS}, 'him': (person('him'), YOUNG), 'her': (person('her'), YOUNG), 'him2': (person('him2'), AGED), 'her2': (person('her2'), AGED)}
CASTING['cop4'][1].update(waltz(False, F('joy', 'smile'), .96)), CASTING['cop5'][1].update(waltz(True, F('joy', 'smile'), 1.10))
CASTING['cop2'][1].update(waltz(False, F('joy', 'laugh'), 1.06)), CASTING['cop3'][1].update(waltz(True, F('joy', 'laugh'), 1.))
CASTING['chief2'] = person('chief2'), {'blind': CHIEF['blind']}
company.breathe(CASTING)
NEAR = {'you': (person('you'), {k: YOU[k] for k in ('eat', 'eat2')})}
FINE = P * .62
SEATED = {'old': [(.46, 0., 8, ('sit', 'past'))], 'gran': [(.46, 0., -14, ('calm', 'watch', 'me_press', 'knows_press'))]}
tall_of = lambda who: PEOPLE[who].get('body', {}).get('tall', 1.)


def who(k, *beats):
    if k == 'you' and all(q[1] in GHOST for q in beats):       # the puddle moves with you, also between two poses
        Act(GHOST, *beats)
    return Act(CASTING[k][1], *beats)


# ---------- the market ----------
POOLS = (3.55, -2.72, 1.55, 1.12), (11.65, -2.70, 1.75, 1.16), (8.30, -2.62, 1.95, 1.26), (6.05, -.95, .55, .26), (13.9, -1.1, .60, .28), (.9, -1.9, .70, .40), (10.2, -.42, .40, .16)      # x, y, half its size


@town.kept
def cobbles(pools, x0=-6., long=30., far=2.6, near=-5.2):
    """The square from above. Where water stands there is a hole: under it lies the same town upside down, so a puddle shows it exactly."""
    w, h = N(long), N(far - near)
    s = stones(w, h, pal('12141e', '20232f', '323744', '4a505c', '6a707a'), 19, 8, .13)
    X, Y = x0 + s.x * P, far - s.y * P
    s.c *= (.84 + .32 * s.blotch(70, 5))[..., None]
    s.rough[:] = .10 + s.blotch(20, 6) * .28
    drain = abs(Y - .30) < .10                                 # a gutter runs through the market
    s.c[drain] *= .62
    s.rough[drain] = .05
    n, m = s.blotch(34, 21) - .5, s.blotch(9, 22) - .5
    for x, y, rx, ry in pools:
        d = np.hypot((X - x) / rx, (Y - y) / ry) + n * .55 + m * .16
        s.a &= d > 1
        q = (d > 1) & (d < 1.16)
        s.c[q], s.rough[q], s.up[q] = s.c[q] * .55, .04, s.up[q] * .5
        q = (d > 1) & (d < 1 + .022 / ry)
        s.c[q] = pal('7c8ca4')[0]
    return s


def booth(kind, w=N(1.95)):
    """A table with things on it. Every trader built their own."""
    h = N(1.05)
    s = Skin(w, h, 5 + len(kind))
    x, y, r = s.x, s.y, np.random.default_rng(len(kind) + 3)
    s.a[:] = False
    top = h - N(.66)

    def lump(cx, cy, rx, ry, c, lit=.88):
        d = np.hypot((x - cx) / rx, (y - cy) / ry)
        m = d < 1
        s.a[m] = True
        s.tone(np.clip(lit - d ** 2 * .34 - ((x - cx) / rx * .3 + (y - cy) / ry) * .28, 0, 1), c, .3, m)
        return m
    base = (y >= top) & (y < h)
    s.a |= base
    if kind == 'bread':                                        # flour sacks and boards
        s.tone(np.clip(.7 - (y - top) / 120 + (s.blotch(9, 3) - .5) * .3 - .4 * ((y - top) % 18 < 1), 0, 1), WOOD_, .4, base)
        for i, cx in enumerate(range(14, w, 27)):
            lump(cx, h - 17, 14, 18, pal('6a5a44', 'a08c6a', 'cdb88e', 'ecdcb4'))
            s.c[(abs(x - cx) < 6) & (abs(y - h + 16) < 1.4)] = pal('8a4a2a')[0]
        for i in range(17):                                    # loaves
            lump(8 + i % 9 * 17 + 6 * (i // 9), top - 6 - 10 * (i // 9), 9.5, 6.5, [pal('5a2810', '96501c', 'cc8434', 'f0bc6c'), pal('4a2010', '7a3c18', 'a8602a', 'd89650'), pal('7a5020', 'b88438', 'e4b860', 'fce4a4')][i % 3])
        for i in range(5):                                     # long ones, standing in a basket
            q = abs(x - (w - 30 + i * 5) - (top - y) * (.04 * i - .06)) < 3
            q &= (y > top - 46 + 4 * (i % 2)) & (y < top - 4)
            s.a |= q
            s.tone(np.clip(.8 - .4 * ((y + x) % 9 < 1), 0, 1), pal('6a3010', 'b06a24', 'e4a850', 'fcdc90'), .3, q)
        q = (abs(x - w + 20) < 17 - (y - top + 18) * .12) & (y > top - 18) & (y < top)
        s.a |= q
        s.tone(np.clip(.6 + .3 * (((x // 3 + y // 3) % 2) == 0) - .1, 0, 1), pal('3a2410', '6a4620', 'a8763a', 'd8a860'), .3, q)
    elif kind == 'time':                                       # a chest with brass corners, scales, umbrellas in a bucket
        s.tone(np.clip(.62 - (y - top) / 130 + (s.blotch(8, 4) - .5) * .3 - .35 * (x % 40 < 1.4), 0, 1), pal('1a0c20', '321a3c', '4c2a58', '6e447a', '9468a0'), .4, base)
        q = base & ((y < top + 4) | (y > h - 5) | (x < 7) | (x > w - 8) | (abs(y - top - 27) < 1.6))
        s.tone(np.clip(.7 - x / w * .3 + .2 * (y % 9 < 2), 0, 1), GOLD[:4], .3, q)
        s.c[letters(s, 'YOUR TIME', w / 2, top + 16, 16)] = GOLD[3]
        s.c[letters(s, 'MY PRICE', w / 2, top + 40, 14)] = GOLD[2]
        q = (abs(x - 24) < 1.5) & (y > top - 40) & (y < top) | (abs(y - top + 38 - (x - 24) * .12) < 1.3) & (abs(x - 24) < 20) | (abs(x - 24) < 10) & (y > top - 3) & (y < top)
        for cx, dy in ((5, -2.4), (43, 2.4)):
            q |= (abs(abs(x - cx) - (y - top + 38 - dy) * .5) < .8) & (y > top - 38 + dy) & (y < top - 20 + dy) | (abs(x - cx) < 9) & (abs(y - top + 19 - dy) < 2.2)
        s.a |= q
        s.tone(np.clip(.8 - (y - top + 40) / 80, 0, 1), GOLD, .3, q)
        s.glow[q] = .1
    elif kind == 'clocks':
        s.tone(np.clip(.66 - (y - top) / 110 - .3 * (np.sin(x * .2) > .55) + (s.blotch(7, 4) - .5) * .2, 0, 1), pal('0c2a24', '17473c', '2a6c5a', '4c9a80'), .4, base & (y < h - 9 - 3 * np.sin(x * .2)))
        s.a &= ~(base & (y >= h - 9 - 3 * np.sin(x * .2))) | (x % (w - 8) < 7)
        for i in range(7):
            cx, R = 14 + i * (w - 28) / 6, (12, 9, 14, 10, 13, 8, 12)[i]
            cy = top - R - 1
            c = [pal('4a1214', '8a2624', 'c84a3c', 'f49878'), pal('14304a', '245070', '4a80a0', '88b8cc'), GOLD[:4], pal('2c3a10', '4a6018', '76902a', 'a4c044')][i % 4]
            m = lump(cx, cy, R, R, c)
            q = np.hypot(x - cx, y - cy) < R - 3
            s.c[q], s.glow[q] = pal('f6ecd0')[0], .35
            a = i * 1.3
            for L, a_ in ((R - 5, a), (R - 7, a * 2.1 + 1)):
                u = (x - cx) * math.sin(a_) - (y - cy) * math.cos(a_)
                s.c[(u > -1) & (u < L) & (abs((x - cx) * math.cos(a_) + (y - cy) * math.sin(a_)) < 1)] = INK
            for d in (-1, 1):
                if i % 2 == 0:
                    lump(cx + d * R * .6, cy - R * .95, 4, 3.4, GOLD[:4])
    elif kind == 'fish':                                       # ice in crates
        s.tone(np.clip(.6 - .35 * ((y - top) % 13 < 1.4) + (s.blotch(8, 3) - .5) * .3, 0, 1), pal('14242c', '24404a', '3e6470', '6a94a0'), .4, base)
        q = (y > top - 9 + 2 * np.sin(x * .7)) & (y < top + 1)
        s.a |= q
        s.tone(np.clip(.8 + (s.blotch(3, 5) - .5) * .5, 0, 1), pal('7a98b0', 'a8c4d4', 'd8ecf0', 'ffffff'), .4, q)
        for i in range(9):
            cx, cy, c = 14 + i % 6 * 25 + 12 * (i // 6), top - 8 - 8 * (i // 6), [pal('2a3a4a', '4a6478', '8aa4b0', 'd4e4e4'), pal('7a2418', 'c04a30', 'ec8860', 'fcd0b0'), pal('1a3a3a', '2e6460', '5c9c90', 'a8d8c8')][i % 3]
            lump(cx, cy, 12, 4.6, c)
            q = (abs(y - cy) < (cx - 9 - x) * .8) & (x > cx - 19) & (x < cx - 10)
            s.a |= q
            s.tone(np.clip(.6 - abs(y - cy) / 12, 0, 1), c, .3, q)
            s.c[(abs(x - cx - 8) < 1) & (abs(y - cy + 1) < 1)] = INK
    else:                                                      # fruit, in steps
        s.tone(np.clip(.66 - (y - top) / 130 + (s.blotch(10, 3) - .5) * .3 - .4 * (x % 33 < 1.4), 0, 1), pal('3a1c0c', '5e3216', '885026', 'b47a44'), .4, base)
        for row in range(4):
            for i in range(int(w / 12) - row * 2):
                k = (i // 5 + row) % 4
                lump(8 + row * 12 + i * 12, top - 5 - row * 8, 6.4, 6, [pal('3a0a0a', '8a1c18', 'd0402c', 'f8a070'), pal('5a3a0a', 'b07818', 'ecb838', 'fff0a0'), pal('2a1a3a', '4a2c60', '7a4c90', 'b48cc4'), pal('24380e', '5a7a20', '98b43a', 'dce890')][k])
    return s


def lampion(k):
    """A paper lantern. No two are cut alike."""
    w, h = ((40, 44), (28, 56), (48, 48), (46, 34), (34, 42))[k % 5]
    c = (pal('8a2418', 'd8482a', 'ff9a50', 'ffe0a0'), pal('8a5a10', 'd89a24', 'ffd060', 'fff4c0'), pal('14606a', '2a9a98', '80dcc8', 'e4fff0'), pal('8a2a5a', 'd05a88', 'ffa4b8', 'ffe8e4'), pal('3a4a9a', '6a80d8', 'a8c0ff', 'eef4ff'))[k % 5]
    s = Skin(w, h + 14, 3 + k)
    x, y = s.x - w / 2 + .5, s.y - 10
    v = (y - h / 2) / (h / 2)
    if k % 5 == 2:                                             # a star
        a = np.arctan2(x, -(y - h / 2))
        R = 15 + 8.5 * np.abs(((a / (2 * np.pi) * 5) % 1) - .5) * 2 * -1 + 8.5
        m = np.hypot(x, y - h / 2) < R
    else:
        m = (abs(x) < (w / 2) * np.sqrt(np.clip(1 - np.abs(v) ** (2.2 if k % 2 == 0 else 5), 0, 1))) & (abs(v) < 1)
    cap = (abs(x) < 6) & ((abs(y) < 2.4) | (abs(y - h) < 2)) & (k % 5 != 2)
    cord = (abs(x) < .9) & (y < 1) | (abs(x) < 1.4) & (y > h) & (k % 2 == 0)
    s.a = m | cap | cord
    glow = np.clip(1.05 - np.hypot(x / (w / 2), v) * .75 - .22 * ((y % 6 < 1) if k % 2 == 0 else (abs(x) % 7 < 1)), 0, 1)
    s.tone(glow, c, .35, m)
    s.glow[m] = .22 + .62 * glow[m] ** 1.6
    s.c[(cap | cord) & ~m] = pal('2a1c18')[0]
    return s


def bulbs(w, sag=30):
    """A string of little lamps over the street."""
    s = Skin(w, sag + 16, 3)
    k = 2 * s.x / w - 1
    line = sag * (1 - k ** 2)
    s.a = abs(s.y - line) < .9
    s.c[:] = pal('14121c')[0]
    for i in range(int(w / 22)):
        cx = 11 + i * 22
        cy = sag * (1 - (2 * cx / w - 1) ** 2) + 5
        q = np.hypot(s.x - cx, s.y - cy) < 3.4
        s.a |= q
        s.c[q], s.glow[q] = pal(('ffd88a', 'ffb060', 'ffe8b8')[i % 3])[0], 2.1
    return s


HOLE = (.10, .70)                                              # where the rain comes through: right of the handle, how high over it


class Market(town.Town):
    """The night market. It rains. Whoever has a minute left spends it here."""
    air, colors, evening = HOURS['night'][5], ('0c1026', '4a4a78', 'ffd8a0', .17), .5
    mood = 1.4, 1.2, .56

    def more(self):
        super().more()
        self.cast = company.load(FILM, CASTING, P)
        self.close = {k: cutouts.sprites(f'{FILM}_close_{k}', make, poses, FINE, far=False) for k, (make, poses) in NEAR.items()}

    def build(self):
        self.street()
        for o in bpy.data.objects:
            if o.name.split('.')[0] in ('ground', 'church', 'swarm', 'jet'):
                o.hide_render = True
        for o in self.stuff:                                   # the market needs the room
            if o.name.split('.')[0] in ('bench', 'board3', 'hydrant', 'board2', 'pile', 'board4', 'phone', 'news', 'getaway', 'bags'):
                o.hide_render = True
        for o in self.front:
            o.location.z = -90
        put = lambda n, s, x, y, z=0., thick=.05, turn=0.: slab(n, s, (x, y, z), thick, turn, pixel=P)
        g = wet(slab('square', cobbles(POOLS), (9, -5.2, -.02), .02, pixel=P, tile=.004))
        g.rotation_euler = (math.radians(-90), 0, 0)
        from ran_past import day
        self.night = slab('sky_night', day('night'), (8, 26.4, -4), .01, pixel=.055)
        self.sky_.hide_render = True
        self.goods, stripes = [], (('e8dcc0', 'a83a2c'), ('4a2c5a', 'd8a838'), ('e4e8d8', '2a7a6a'), ('d8e4ec', '2a5a8a'), ('f0dca0', '6a8a2a'))
        for i, (x, k, sign, ink) in enumerate(((3.95, 'bread', ['BREAD', '1 MINUTE'], 'c84a3a'), (12.7, 'time', ['TIME', 'BOUGHT.', 'SOLD.'], 'd8a838'), (15.6, 'clocks', ['CLOCKS', '10 MINUTES'], '2a7a6a'), (-.9, 'fish', ['FISH', '3 MINUTES'], '2a5a8a'), (1.55, 'fruit', ['PLUMS', '20 SECONDS'], '6a3a7a'))):
            q = [put('booth', booth(k), x, .95, 0, .60)]
            a, b = stripes[i]
            roof = town.awning(N(2.35), N(.80), pal(a) * A([[.45], [.72], [1.]]), pal(b) * A([[.45], [.72], [1.]]))
            q.append(put('booth_roof', roof, x, .42, 2.10 + .08 * (i % 3), .02))
            q[-1].rotation_euler.x = math.radians(-58 + 7 * (i % 3))
            for X in (-1.08, 1.08):
                pole = Skin(5, N(2.42 + .08 * (i % 3)), 3)
                pole.tone(np.clip(.8 - pole.x / 6, 0, 1), WOOD_, .3)
                q.append(put('booth_pole', pole, x + X, 1.10, 0, .05))
            t = town.aboard(sign, '1a1420', gold=(1,), w=N(1.05), size=15)
            q.append(put('booth_sign', t, x - 1.45, .30, 0, .04))
            self.goods += q
        self.pots = []                                         # what stands on the trader's chest
        for i, (dx, k, n, left) in enumerate(((.02, 1, 'BEN', .8), (.40, 2, 'MISS OH', .35), (.74, 0, 'IVO', .95))):
            self.pots.append(put('pot', jar(k, n, left, tint=(GOLD, pal('6a2408', 'c0501c', 'f49040', 'ffd090', 'fff0d0'), pal('5a4a10', 'a89020', 'e8d850', 'fff8a0', 'fffce0'))[i]), 12.7 + dx, .90, .66, .06))
        self.offer = put('brolly_table', brolly(pal('1c2c44', '30507a', '5a84ac', '9cc0d8'), True), 0, 0, 0, .05)
        self.lying = put('brolly_lying', brolly(pal('1c2c44', '30507a', '5a84ac', '9cc0d8'), True), 6.42, -.42, .03, .05)      # nobody dances with an umbrella. It lies there until you bring it back
        self.lying.rotation_euler = (0, math.radians(45), 0)       # on its rim and the end of its handle
        self.lights = []
        for i, (x, y, z) in enumerate(((2.75, .20, 2.05), (5.15, .24, 2.20), (6.75, .55, 2.36), (9.85, .50, 2.42), (11.45, .22, 2.02), (13.95, .24, 2.16), (.35, .25, 2.12), (-2.1, .25, 2.2), (16.9, .25, 2.1))):
            o = put('lampion', lampion(i), x, y, z, .08)
            self.lights.append((o, x))
            self.halo(x, y - .05, z + .32, 1.7, .20, ((1, .60, .30), (1, .80, .40), (.55, .95, .85), (1, .62, .70), (.62, .74, 1))[i % 5])
        for x, y, z in ((1.6, -.1, 2.95), (6.8, .1, 3.15), (12.2, -.1, 3.0)):
            put('bulbs', bulbs(N(5.6)), x, y, z, .02)
        self.seat = put('seat', self.cuts['bench'], 8.0, .75, 0, .34)
        # --- the same town, upside down, for the puddles
        flip = Matrix.Diagonal((1, 1, -1, 1))
        self.under = []
        bpy.context.view_layer.update()
        self.lying_low = bpy.data.objects.new('brolly_low', self.lying.data)
        bpy.context.scene.collection.objects.link(self.lying_low)
        self.lying_low.matrix_world = flip @ self.lying.matrix_world
        for o in [*self.row.all, *self.goods, *self.pots, *(q for q, _ in self.lights), self.seat, *self.stuff, *(o for o in bpy.data.objects if o.name.split('.')[0] in ('bulbs', 'post'))]:
            if o.hide_render or not -4 < o.location.x < 20:
                continue
            q = bpy.data.objects.new(o.name, o.data)
            bpy.context.scene.collection.objects.link(q)
            q.matrix_world = flip @ o.matrix_basis
            self.under.append(q)
        # --- people, and who they are down there
        self.who = {k: Actor(self, k, self.cast[k], pixel=P) for k in self.cast if k not in COPS}
        self.low = {k: company.Twin(self, f'{k}_low', self.cast[k], first=a, pixel=P) for k, a in self.who.items()}
        self.eater = Actor(self, 'eater', self.close['you'], pixel=FINE)
        self.cops = company.many(self, self.cast, COPS, 50)
        self.pair = {k: company.Twin(self, f'{k}_pair', self.cast[k], first=next(a for a in self.cops if a.tag.startswith(k) and a.tag[len(k):].isdigit() and len(a.tag) < len(k) + 3), pixel=P) for k in ('cop5', 'cop4', 'cop3', 'cop2')}
        # --- light
        self.rims(warm=(1, .72, .42), cold=(.50, .66, 1), face=96, tone=(1, .88, .74))
        for i, (x, y, z) in enumerate(((3.9, -.35, 2.1), (8.3, -.2, 2.6), (12.4, -.35, 2.1))):
            self.lamp(f'lantern{i}', (x, y, z), None, .12, 62, (1, .66, .34))
        self.lamp('low_sky', (0, -6.4, -3.4), (0, .8, -1.2), 2.6, 300, (.62, .70, 1))
        self.lamp('low_warm', (0, -.9, -2.3), None, .3, 74, (1, .68, .38))
        self.lamp('low_face', (0, -3.6, -1.7), (0, 0, -1.2), .8, 70, (1, .88, .74), True)
        self.rain(rows=[-3.6, -2.2, -.9, .2], n=420)
        r = np.random.default_rng(6)
        self.spark, self.gold = r.random((40, 5)), Bits('minutes', 40, (1, .60, .14), 3.2, .4)
        self.leak, self.leaky = r.random((26, 3)), Bits('leak', 26, (.66, .80, .95), .5)
        self.streak = put('streak', self.lock(), 0, 0, -9, .02)

    def lock(self):
        s = Skin(4, 13, 3)
        s.a = abs(s.x - 1.5 - .1 * s.y) < 1.4
        s.tone(np.clip(1 - s.y / 16, 0, 1), GREY_[1:], .3)
        return s

    def street(self):
        super().street()
        k = HOURS['night']
        for n, (o, e) in list(self.lamps.items()):
            if n.startswith(('shop', 'post')):
                self.lamps[n] = o, e * 1.15
                o.data.energy = e * 1.15

    def base(self, t, x, rain=True):
        for a in (*self.who.values(), *self.low.values(), *self.cops, *self.pair.values(), self.eater):
            a.hide()
        for o in (*self.beacons[1::2], self.offer, self.lying, self.lying_low, self.gold.o, self.leaky.o, self.streak):
            o.hide_render = True
        self.view(x)
        self.life(t, None, at=(x + 60, 1))
        self.leaves.o.hide_render = True
        c, e, at, sc, se, _, _ = HOURS['night']
        sun, sky = self.lamps['sun'][0], self.lamps['sky'][0]
        sun.data.color, sun.data.energy, sun.location = c, e * .8, (x + at[0], at[1], at[2])
        aim(sun, (x, 1.0, .9))
        sky.data.color, sky.data.energy = sc, se * .8
        self.ray.hide_render = True
        for n in ('low_sky', 'low_warm', 'low_face'):
            self.lamps[n][0].location.x = x + (-1.2 if n == 'low_face' else 0)
        T = pace.now(t)
        for i, (o, X) in enumerate(self.lights):               # the wind moves them
            o.rotation_euler.y = math.radians(4 * math.sin(T * 1.7 + X))
        if rain:
            self.box = (x - 4.5, 9.)
            self.weather(T)
        else:
            self.sky = None

    def both(self, k, pose, x, z=0., y=0., left=False, low=None, up=True, wave=.012, **q):
        """Somebody, and what the puddle shows. low: who that is down there, if it is somebody else. False: nobody."""
        o = self.who[k].show(pose, x, z, y, left=left, **q) if up else None
        if low is not False:
            a = self.low[low or k]
            p = a.show(pose if pose in a else 'ready' if 'ready' in a else 'hold', x + wave * math.sin(pace.now(0) * 5.3), -z, y + .002, left=left)
            p.scale.z, p.location.z = -p.scale.z, -z
        return o

    def minutes(self, t, a, b, n=9, drop=0.):
        """n glowing minutes on their way from a to b. t: 0 to 1."""
        q = self.spark[:n]
        u = np.clip(t * 1.5 - q[:, 0] * .5, 0, 1)[:, None]
        at = A(a) + (A(b) - A(a)) * u + (q[:, 1:4] - .5) * .10 * np.sin(u * math.pi)
        at[:, 2] += drop * np.sin(u[:, 0] * math.pi)
        big = P * (1.4 + 1.8 * q[:, 4]) * (u[:, 0] < .999) * (u[:, 0] > .001)
        self.gold.o.hide_render = not 0 < t < 1
        self.gold.put(at, big, big)

    def crowd(self, t, dance=False):
        """Fifty police officers, all crying."""
        h = step(t)
        for i, a in enumerate(self.cops):
            row, k = divmod(i, 10)
            x = 8.3 + (k - 4.5) * .60 + .30 * (row % 2) + .05 * math.sin(i * 7.1)
            y = (.10, .42, 1.30, 1.62, 1.94)[row] + .06 * math.sin(i * 3.3)
            if row < 2 and abs(x - 8.2) < 1.55:                # room for the bench and the two of them
                x += 1.9 * (1 if x > 8.2 else -1) + (.0 if row else .0)
                y -= .5 + .22 * (k % 3)
            bob = .012 * math.sin(h * 5 + i * 1.7)
            a.show(f'cry{(i + int(h * 1.5 + i * .37)) % 3}', x + (.05 * math.sin(h * 3.1 + i % 2 * math.pi) if dance else 0), max(bob, 0), y, left=x > 8.3)

    # ---- one method for each shot ----
    def sale(self, t):
        """One minute for one bread."""
        self.base(t, 3.7)
        h = step(t)
        hx, hz = hand(BUYER['pay'][0], 'R')
        jx, jz = hand(BAKER['till'][0], 'R', .95)
        bx, cx = 4.25, 4.25 - jx - hx - .02
        self.both('baker', 'thanks' if t > 2.0 else 'till', bx, 0, -.12, left=True)
        self.both('student', 'ouch' if 1.55 < t < 2.5 else 'pay', cx, 0, -.10)
        top, k = (cx + hx, -.30, hz - .06), float(np.clip((t - .55) / .85, 0, 1))
        self.minutes(k * .999, top, (bx - jx, -.36, jz + .05), 1 if k else 0)
        if 0 < k < 1:                                          # one single minute, big enough to see it on a phone
            self.gold.put(A([[top[0] + (bx - jx - top[0]) * k, -.36, top[2] + (jz + .08 - top[2]) * k ** 2 + .16 * math.sin(k * math.pi)]]), P * 7, P * 7)
        self.streak.hide_render = t < 1.5
        self.streak.location = (cx + .10, -.32, 1.585)
        for i, (n, x, y, l) in enumerate((('lady', 1.75, .15, False), ('postie', 5.55, .10, True))):
            self.both(n, 'shop' if (h + i) % 3 < 2 else 'shop2', x, 0, y, left=l, low=False)
        w = f'walk{int(h * 11) % 12}'
        x = 1.15 + 1.12 * t
        self.both('you', w, x, 0, -1.35, low='ghost')
        self.follow(3.7, -.2)
        p = SM(t / 3.6)
        self.look((3.45 + .15 * p, -8.3 + .5 * p, 2.25), (3.62, -.4, .62 + .06 * p), 46, 5.0, t=t, shake=.002)

    def deal(self, t):
        """Five of yours for one of his."""
        self.base(t, 11.7)
        h = step(t)
        gx, gz = hand(YOU['shake'][0], 'R')
        kx, _ = hand(TRADER['deal'][0], 'R', 1.10)
        tx = 11.25 + gx + kx - .03
        self.both('you', self.do['deal']['you'].at(t), 11.25, 0, -.95, low='ghost')
        self.both('trader', self.do['deal']['trader'].at(t, said('umbrella', 'press')), tx, 0, -.95, left=True)
        k = float(np.clip((t - 2.55) / .7, 0, 1))
        self.minutes(k, (11.25 + gx, -1.2, gz), (12.72, .70, 1.02), 5, .35)
        self.both('grandpa', 'shop', 14.3, 0, -.1, left=True, low=False)
        self.both('nurse', 'shop2', 10.15, 0, .10, low=False)
        self.follow(11.8, -.95)
        p = SM(t / 3.2)
        self.look((11.55 + .12 * p, -8.4 + 1.0 * p, 2.22), (11.86, -.6, .60 + .12 * p), 48, 4.5, t=t, shake=.002)

    def rain_(self, t):
        """It has a hole."""
        self.base(t, 11.7)
        h = step(t)
        x, y = 11.3, -1.3
        n = 'under0' if t < .45 else 'under1' if t < 1.05 else 'under2'
        self.both('you', self.do['rain_']['you'].at(t), x, 0, y, low=False)
        ux, uz = hand(YOU[n][0], 'R')
        q, T = self.leak, pace.now(t)                          # and it rains on you all the same
        f = (q[:, 0] + T * 1.9) % 1
        top, head = uz + .62, 1.60
        fall = np.where(f < .62, top - (top - head) * (f / .62) ** 1.4, head - 1.3 * (np.maximum(f - .62, 0.) / .38) ** 1.6)
        side = np.where(f < .62, 0, (q[:, 1] - .5) * 1.1 * (f - .62) / .38)
        self.leaky.o.hide_render = False
        self.leaky.put(np.stack([x + ux * .45 + .02 + side + (q[:, 2] - .5) * .035, np.full(26, y - .16), fall], 1), P * .9, P * (2.2 + 2 * q[:, 1]))
        self.both('trader', 'rub', 13.0, 0, -.35, left=True, low=False)
        self.follow(x, y)
        p = SM(t / 1.6)
        self.look((11.30, -5.9 + .4 * p, 1.75), (11.42, -1.2, 1.16 + .04 * p), 50, 3.4, t=t, shake=.002)

    def pack(self, t, you, old, turn=None, low='ghost', x=8.3, y=-1.25):
        """The two who dance. turn: how far around, in pictures."""
        r = .40
        if turn is None:
            self.both('old', old, x - r, 0, y), self.both('you', you, x + r, 0, y, left=True, low=low)
            return
        k = int(turn) % ROUND
        a = 2 * math.pi * k / ROUND
        for n, s, low_ in (('old', -1, None), ('you', 1, low)):
            m = k if s > 0 else (k + ROUND // 2) % ROUND
            self.both(n, f'waltz{m}', x + s * r * math.cos(a), 0, y + s * r * math.sin(a), low=low_)

    def what(self, t):
        """Somebody holds your hands. Fifty police officers are crying."""
        self.base(t, 8.3)
        self.crowd(t)
        self.lying.hide_render = self.lying_low.hide_render = False
        self.pack(t, self.do['what']['you'].at(t, said('did')), 'hold', low='ghost' if t < .55 else 'you')
        self.who['gran'].show('calm', 8.45, 0, .62)
        self.follow(8.3, -1.2)
        p = SM((t - .45) / 1.9)
        self.look((8.3 + .1 * p, -6.2 - 2.4 * p, 1.75 + .5 * p), (8.32, -.6, 1.12 - .30 * p), 50 - 8 * p, 4.5, t=t, shake=.003 * (t < .5))

    def where(self, t):
        """He has never been this sad."""
        self.base(t, 9.9)
        self.crowd(t)
        self.who['chief'].show(self.do['where']['chief'].at(t, said('start')), 9.7, 0, -1.5, left=True)
        self.follow(9.7, -1.5)
        p = SM(t / 2.)
        self.look((9.62, -4.9 + .3 * p, 1.58), (9.66, -1.5, 1.30), 50, 3.0, t=t, shake=.002)

    def cream_(self, t):
        """Two at once."""
        self.base(t, 5.4)
        n = int(step(t) * 4) % 2
        self.eater.show('eat2' if n else 'eat', 5.3, 0, -1.4)
        self.both('punk', 'shop2', 6.3, 0, -.2, left=True, low=False), self.both('postie', 'shop', 4.35, 0, .1, low=False)
        self.follow(5.3, -1.4)
        self.look((5.25, -3.7 + .22 * t, 1.42), (5.30, -1.4, 1.30), 50, 2.4, t=t, shake=.004, roll=3)

    def hat_(self, t):
        """His hat."""
        self.base(t, 9.9)
        self.crowd(t)
        y, on = -1.4, t > .34
        gx, _ = hand(YOU['pull0'][0], 'R')
        self.who['chief'].hide()
        (self.who['chief2'] if on else self.who['chief']).show('blind' if on else 'proud', 9.55 + gx + .06, 0, y + .06, left=True)
        self.who['you'].show('pull1' if on else 'pull0', 9.55, 0, y)
        self.follow(9.9, y)
        self.look((9.75, -5.6 + .3 * t, 1.55), (9.85, -1.4, 1.30), 50, 3.0, t=t, shake=.006 * (.3 < t < .6), roll=-2)

    def stopped(self, t):
        """He lets go. He is looking for somebody else."""
        self.base(t, 8.0)
        self.crowd(t)
        self.lying.hide_render = self.lying_low.hide_render = False
        h = step(t)
        a = self.do['stopped']['old'].at(t, said('stopped', 'press'))
        k = SM((h - 1.45) / 1.0)
        self.both('old', a, 7.9 - .38 * k, 0, -1.25 + 1.93 * k)
        self.both('you', self.do['stopped']['you'].at(t), 8.7, 0, -1.25, left=True)
        self.who['gran'].show('watch' if t > 2.6 else 'calm', 8.45, 0, .62)
        self.follow(8.1 - .4 * k, -1.2 + 1.8 * k)
        p = SM((t - 1.2) / 2.)
        self.look((8.2 - .1 * p, -7.6 + 1.3 * p, 2.1 - .2 * p), (8.2 - .15 * p, -.5, .86), 46 + 4 * p, 4.5, t=t)

    def two(self, t, old, gran):
        self.who['old'].show(old, 7.55, 0, .62), self.who['gran'].show(gran, 8.45, 0, .62)

    def me(self, t):
        """At the other end of the bench."""
        self.base(t, 8.3)
        self.crowd(t)
        self.lying.hide_render = self.lying_low.hide_render = False
        self.two(t, 'past', self.do['me']['gran'].at(t, said('me')))
        self.follow(8.45, .5)
        p = SM((t - .1) / 1.2)
        self.look((7.75 + .75 * p, -3.6, 1.32), (7.70 + .72 * p, .6, .98), 52, 2.8, t=t)

    def knows(self, t):
        """He looks at the rain."""
        self.base(t, 8.0)
        self.crowd(t)
        self.lying.hide_render = self.lying_low.hide_render = False
        self.two(t, 'past', self.do['knows']['gran'].at(t, said('dancing')))
        self.follow(8.0, .5)
        p = SM(t / 3.1)
        self.look((8.0, -4.4 - .5 * p, 1.35), (8.0, .6, .92), 50, 3.4, t=t)

    def knees(self, t):
        """Her knees. Your shoes."""
        self.base(t, 8.5)
        self.crowd(t)
        self.two(t, 'past', 'calm')
        h = step(t)
        beat = 1.55 <= h
        self.both('you', self.do['knees']['you'].at(t), 9.25, 0, -.55, left=True)
        self.follow(9.0, -.5)
        a, b = SM((t - 1.25) / .8), SM((t - 2.5) / .9)
        at = V((8.42, -2.9, .74)).lerp(V((9.15, -3.5, .42)), a).lerp(V((9.10, -4.6, 1.34)), b)
        to = V((8.45, .5, .52)).lerp(V((9.22, -.5, .20)), a).lerp(V((9.10, -.5, 1.14)), b)
        self.look(tuple(at), tuple(to), 50, 3.2, t=t)

    def more_(self, t):
        """You bring it back."""
        self.base(t, 11.7)
        gx, gz = hand(YOU['more_press'][0], 'R')
        self.both('you', self.do['more_']['you'].at(t, said('more')), 11.25, 0, -.95)
        self.both('trader', self.do['more_']['trader'].at(t), 12.95, 0, -.35, left=True)
        o = self.offer
        o.hide_render = False
        k = SM((t - .15) / .35)
        o.location, o.rotation_euler = (11.80 + .28 * k, -.45 + 1.05 * k, 1.12 - .36 * k), (0, math.radians(-90 + 6 * (1 - k)), 0)
        self.follow(11.8, -.8)
        p = SM(t / 2.4)
        self.look((11.7 + .1 * p, -6.6 + .7 * p, 1.75), (12.0, -.6, 1.02), 50, 3.8, t=t)

    def there_(self, t):
        """The music starts. The puddle knows who is dancing."""
        self.base(t, 8.3)
        self.crowd(t, dance=t > 1.6)
        h = step(t)
        go = 1.55
        if h < go:
            self.pack(t, 'ready', 'hold' if h > 1.0 else 'here_' + said('there'), low='ghost')
        else:
            self.pack(t, '', '', (h - go) * 9)
            for (a, b), x, y, d in ((('cop5', 'cop4'), 6.15, -.75, 0), (('cop3', 'cop2'), 10.45, -.75, 9)):
                m = int((h - go) * 9 + d) % ROUND
                g = 2 * math.pi * m / ROUND
                for n, s in ((a, -1), (b, 1)):
                    self.pair[n].show(f'waltz{m if s > 0 else (m + ROUND // 2) % ROUND}', x + s * .40 * math.cos(g), 0, y + s * .40 * math.sin(g))
        self.who['gran'].show('calm', 8.45, 0, .62)            # her body has a rest
        self.lamps['lantern1'][0].data.energy = self.lamps['lantern1'][1] * (1 + 1.1 * SM((t - go) / .8))
        self.lamps['low_warm'][0].data.energy = self.lamps['low_warm'][1] * (1 + .9 * SM((t - go) / .8))
        self.follow(8.3, -1.25)
        p, q = SM((t - 1.2) / 1.6), SM((t - 2.9) / 2.3)
        at = V((8.3, -6.4, 1.8)).lerp(V((8.3, -8.6, 2.5)), p).lerp(V((8.3, -6.6, 2.1)), q)
        to = V((8.3, -1.0, 1.10)).lerp(V((8.3, -.6, .72)), p).lerp(V((8.3, -2.3, -.42)), q)
        self.look(tuple(at), tuple(to), 46, 5.0, t=t)

    def alone(self, t):
        """The rain has stopped. The scarf is still warm."""
        self.base(t, 8.3, rain=False)
        h = step(t)
        x = 9.6 + .62 * h
        w = int(h * 9) % 12
        self.both('old', f'walk{w}', x, 0, -.10), self.both('gran', f'walk{(w + 6) % 12}', x - .36, 0, .06)
        self.both('you2', self.do['alone']['you2'].at(t), 8.1, 0, -1.25)
        self.follow(8.1, -1.25)
        p = SM(t / 4.8)
        self.look((8.15 + .25 * p, -7.0 - 1.7 * p, 1.9 + .5 * p), (8.45, -.8, .80 - .12 * p), 46, 5.0, t=t)


# ---------- a house for eleven years ----------
def ivy(k, w=150, h=330):
    """What grows on a wall in eleven years. k: 0 to 1."""
    s = Skin(w, h, 7)
    s.a[:] = False
    r = np.random.default_rng(5)
    G = pal('10240f', '1e4018', '3a682a', '66963e', 'a4c868')
    for b in range(7):                                         # stems that climb
        x, y = w * (.30 + .06 * b), float(h - 2)
        d = r.uniform(-.9, .9)
        while y > h * (1 - k * (.62 + .055 * b)):
            y -= 3
            d = np.clip(d + r.uniform(-.35, .35), -1.3, 1.3)
            x = np.clip(x + d * 2, 6, w - 7)
            s.a |= (abs(s.x - x) < 1.2) & (abs(s.y - y) < 2.4)
            if r.random() < .85:
                cx, cy, R = x + r.uniform(-9, 9), y + r.uniform(-5, 5), r.uniform(3.2, 6.2)
                q = (abs(s.x - cx) / R + abs(s.y - cy) / (R * .9)) < 1.15
                s.a |= q
                s.tone(np.clip(r.uniform(.35, .85) - (s.y - cy) / R * .16 - (s.x - cx) / R * .10, 0, 1), G, .3, q)
            if r.random() < .10 and k > .4:
                q = np.hypot(s.x - x - 4, s.y - y) < 3.4
                s.a |= q
                s.tone(np.clip(.9 - np.hypot(s.x - x - 3, s.y - y + 1) / 6, 0, 1), pal('8a2a4a', 'd8587a', 'f8a0b0', 'ffe8e4'), .3, q)
    s.c[s.a & (s.c.sum(2) == 0)] = G[1]
    return s


def forsale(paid):
    s = Skin(104, 176, 3)
    x, y = s.x, s.y
    b = (y > 14) & (y < 92) & (x > 3) & (x < 101)
    s.a = b | (abs(x - 52) < 4) | (abs(y - 9) < 3) & (abs(x - 52) < 46)
    s.tone(np.clip(.66 + (s.blotch(5, 3) - .5) * .4 - .02 * (x % 9), 0, 1), WOOD_, .4)
    s.tone(np.clip(.86 - (y - 14) / 260 + (s.blotch(12, 5) - .5) * .2, 0, 1), pal('8a7a5c', 'c4b48c', 'ead9b0', 'fbf0d0'), .3, b)
    s.c[b & ((x < 6) | (x > 98) | (y < 17) | (y > 89))] = pal('6e4a2e')[0]
    for t, Y, z in (('FOR SALE', 28, 17), ('11', 51, 32), ('YEARS', 75, 20)):
        s.c[letters(s, t, 52, Y, z) & b] = INK if z < 30 else pal('c83a2a')[0]
    if paid:                                                   # a stamp, a little crooked
        u, v = (x - 52) * math.cos(.32) - (y - 54) * math.sin(.32), (x - 52) * math.sin(.32) + (y - 54) * math.cos(.32)
        frame = (abs(u) < 44) & (abs(v) < 17)
        s.c[b & frame] = pal('b8261c')[0]
        s.c[b & frame & ((abs(u) > 41) & (abs(u) < 42.6) | (abs(v) > 14) & (abs(v) < 15.4))] = pal('fbf0d0')[0]
        q = letters(Skin(104, 176, 3), 'PAID', 52, 54, 32)
        j, i = np.clip(np.round(54 + v).astype(int), 0, 175), np.clip(np.round(52 + u).astype(int), 0, 103)
        s.c[b & frame & q[j, i]] = pal('fbf0d0')[0]
    return s


class Home(Stage):
    """Two people go in. The house gets older and so do they."""
    air, mood, colors = (.055, .055, .075), (1.4, 1.2, .54), ('101430', '5a5078', 'ffd8a0', .15)
    DOOR, PANE = (-.95, .52, 2.16), (.98, .74, 1.02, 2.30)      # middle, half its width, top. middle, half its width, from, to

    def more(self):
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', *CASTING[k], P) for k in ('him', 'her', 'him2', 'her2')}
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.pots = [c('potted_plant_02', size=.75), c('potted_plant_04', size=.85), c('planter_box_02', wide=.95)]

    def build(self):
        put = lambda n, s, x, y, z=0., thick=.05, turn=0.: slab(n, s, (x, y, z), thick, turn, pixel=P)
        W, H = N(6.4), N(6.6)
        wall = town.bricks(W, H, town.CLAY, 12)
        X, Z = (wall.x - W / 2 + .5) * P, (H - wall.y - .5) * P
        (d, dw, dh), (p, pw, z0, z1) = self.DOOR, self.PANE
        hole = (abs(X - d) < dw) & (Z < dh) | (abs(X - p) < pw) & (Z > z0) & (Z < z1)
        near = (abs(X - d) < dw + .12) & (Z < dh + .14) | (abs(X - p) < pw + .12) & (Z > z0 - .14) & (Z < z1 + .14)
        wall.tone(np.clip(.72 + (wall.blotch(9, 3) - .5) * .4 - .3 * ((wall.y % 26 < 1) | (wall.x % 40 < 1)), 0, 1), town.SAND, .4, near & ~hole)
        wall.a = ~hole
        put('wall', wall, 0, 0, 0, .22)
        # --- the room behind
        room = Skin(W, N(3.0), 4)
        stripe = (room.x // 9) % 2 == 0
        room.tone(np.clip(.62 + .16 * stripe + (room.blotch(16, 3) - .5) * .25 - .2 * (room.y / room.h), 0, 1), pal('5a3020', '96583a', 'd09a64', 'f4d098'), .35)
        room.c[(np.hypot((room.x % 18) - 4.5, (room.y % 24) - 12) < 2.4)] = pal('b0402c')[0]
        put('room', room, 0, 2.1, 0, .05)
        boards = planks(W, N(2.2), WOOD_, 13, 4)
        o = put('boards', boards, 0, .1, 0, .02)
        o.rotation_euler = (math.radians(-90), 0, 0)
        for x, w, h, c in ((.62, 40, 50, ('24405a', '4a7a9a', 'a8cce0')), (1.42, 52, 38, ('5a2c10', 'a86a2c', 'f0c070')), (-1.35, 34, 42, ('2a4a2a', '5a8a4a', 'c0dc98'))):
            f = town.plate(w, h, GOLD[:4], 3, (0, 0), .3, .5, .2)
            q = (f.x > 4) & (f.x < w - 5) & (f.y > 4) & (f.y < h - 5)
            f.tone(np.clip(f.y / h + .3 * np.sin(f.x * .25) * .4, 0, 1), pal(*c), .3, q)
            put('frame', f, x, 2.06, 1.55, .03)
        shade = Skin(46, 40, 3)
        shade.a = abs(shade.x - 22.5) < 10 + shade.y * .32
        shade.tone(np.clip(1 - shade.y / 60, 0, 1), pal('a85a20', 'f0a84a', 'ffe0a0', 'fff8dc'), .3)
        shade.glow[:] = 1.5
        put('shade', shade, 1.55, 1.7, 1.42, .1), put('stand', town.plate(5, N(1.42), WOOD_, 3), 1.55, 1.76, 0, .05)
        # --- outside
        leaf = town.shop_door(N(1.04), N(2.16), pal('123a34', '1e5a50', '34867a', '66b8a4'))
        self.leaf = slab('leaf', leaf, (d - dw, .02, 0), .05, pixel=P, left=0)
        for i, w in enumerate((1.7, 1.4)):
            put('step', town.plate(N(w), 10, town.SAND, 4 + i, (0, 0), .4, .6), d, -.42 + .2 * i, -.12 + .12 * i - .12 * (1 - i) * 0, .42)
        for z in (3.15,):
            for i, x in enumerate((-1.9, -.2, 1.55)):
                put('lintel', town.lintel(74, 3 + i), x, -.04, z + 96 * P, .08)
                put('pane', __import__('props').window(58, 96, 11 + i, ('curtain', 'plant', 'someone')[i], .28), x, -.03, z, .06)
                put('sill', town.plate(70, 7, town.SAND, 3, (0, 0), .4, .7), x, -.10, z - .06, .14)
        put('sill2', town.plate(N(pw * 2 + .3), 9, town.SAND, 5, (0, 0), .4, .7), p, -.12, z0 - .11, .20)
        for x in (p - pw, p, p + pw):
            put('bar', town.plate(5, N(z1 - z0), town.FRAME['green'], 3), x, .06, z0, .04)
        put('bar', town.plate(N(pw * 2), 5, town.FRAME['green'], 3), p, .06, z0 + .86, .04)
        self.cloth = []
        for x, k in ((p - pw + .16, 1), (p + pw - .16, -1)):
            c = Skin(30, N(z1 - z0), 5)
            c.a = (c.x if k > 0 else 29 - c.x) < 28 - 12 * np.sin(np.clip(c.y / c.h, 0, 1) * math.pi)
            c.tone(np.clip(.6 + .35 * np.sin(c.x * .7), 0, 1), pal('5a1c1c', '943430', 'c85a48', 'f09a7c'), .3)
            self.cloth.append(put('curtain', c, x, .16, z0, .03))
        self.green = [put('ivy', ivy(k), -2.05, -.05, 0, .03) for k in (.12, .38, .68, 1.)]
        self.green2 = [put('ivy2', ivy(k, 120, 380), 2.35, -.05, 0, .03) for k in (.10, .34, .62, 1.)]
        self.sign = [put('forsale', forsale(k), 1.0, -.95, 0, .05) for k in (0, 1)]
        for i, (x, k) in enumerate(((-2.15, 0), (.02, 1))):
            put('pot', self.pots[k], x, -.55, 0, .12)
        put('box', self.pots[2], 1.1, -.30, z0 - .46, .24)
        from street import flowers
        self.bloom = [put('bloom', flowers(N(.9), n, 5), 1.1, -.22, z0 - .06, .02) for n in (10, 18, 26, 34)]
        ground = stones(W, N(4), pal('1a1a24', '2e303c', '484c58', '6a6e78', '8c9098'), 17, 6)
        g = wet(slab('path', ground, (0, -4.0, -.14), .02, pixel=P, tile=.004))
        g.rotation_euler = (math.radians(-90), 0, 0)
        lampion_ = put('porch', lampion(1), d + .86, -.18, 2.05, .08)
        self.porch = company.halo(self, d + .86, -.24, 2.36, 1.3, .5)
        self.snow = put('snow', self.drift(), 0, -.62, -.14, .3)
        self.flake, self.flakes = np.random.default_rng(3).random((240, 5)), Bits('flakes', 240, (.95, .97, 1), .6)
        self.who = {k: Actor(self, k, self.cast[k], pixel=P) for k in self.cast}
        self.rims(warm=(1, .74, .46), cold=(.58, .72, 1), face=80, tone=(1, .90, .80))
        self.lamp('day', (-2.6, -5.0, 5.4), (0, 0, 1.4), 1.2, 460, (1, .70, .46))
        self.lamp('air', (2.5, -6, 4), (0, 0, 1.6), 3., 240, (.60, .70, 1))
        self.lamp('inside', (.3, 1.2, 2.5), (.3, 1.4, .6), .5, 70, (1, .72, .40))
        self.lamp('porch', (d + .86, -.36, 2.2), None, .08, 18, (1, .70, .36))

    def drift(self):
        s = Skin(N(6.4), 26, 3)
        s.a = s.y > 12 + 5 * np.sin(s.x * .021) + 3 * np.sin(s.x * .07 + 2)
        s.tone(np.clip(1.1 - s.y / 34 + (s.blotch(9, 3) - .5) * .2, 0, 1), pal('6c7ea4', '9cacc8', 'c4d0de', 'e8eef4'), .35)
        return s

    def house(self, t):
        """In at the front door. Out of the window."""
        h = step(t)
        d, dw, _ = self.DOOR
        for a in self.who.values():
            a.hide()
        u = SM((h - .55) / 1.3)
        gone = h > 2.02
        self.leaf.rotation_euler.z = math.radians(-100 * (1 - SM((t - 2.0) / .28)) if t > 1.2 else -100 * SM(t / .4))
        if not gone:
            f = int(h * 11) % 12
            for n, x, y, k in (('her', d + .26, -1.75, 0), ('him', d - .30, -2.05, 6)):
                q = SM((h - .12) / 1.75)
                self.who[n].show(f'in{(f + k) % 12}', x + (d + (.16 if n == 'her' else -.18) - x) * q, -.13 + .13 * SM((h - .9) / .5), y + 2.75 * q)
        # eleven years, about five a second
        years = float(np.clip((t - 2.30) / 1.35, 0, 1))
        k = int(years * 11)
        stage_ = min(int(years * 4), 3)
        for q in (self.green, self.green2, self.bloom):
            for i, o in enumerate(q):
                o.hide_render = i != stage_
        self.sign[0].hide_render, self.sign[1].hide_render = t > 1.55, t <= 1.55
        self.sign[1].hide_render = t <= 1.55 or years > .15
        season = k % 4 if 0 < years < 1 else 1
        C = {0: ((.80, 1, .74), 520, (.62, .84, 1)), 1: ((1, .70, .46), 460, (.60, .70, 1)), 2: ((1, .56, .26), 520, (.80, .62, .60)), 3: ((.70, .82, 1), 420, (.66, .80, 1))}[season]
        for n, c, e in (('day', C[0], C[1]), ('air', C[2], 240)):
            o = self.lamps[n][0]
            o.data.color, o.data.energy = c, e * (1 if not 0 < years < 1 or int(t * 24) % 5 else .35)      # and a night after each one
        self.lamps['day'][0].location.x = -2.6 + (5.2 * ((years * 11) % 1) if 0 < years < 1 else 0)
        self.snow.hide_render = season != 3
        q, T = self.flake, pace.now(t)
        self.flakes.o.hide_render = season != 3
        self.flakes.put(np.stack([-2.4 + 4.8 * q[:, 0], -3 + 2.7 * q[:, 1], (q[:, 2] * 5 - T * (1.6 + q[:, 3])) % 5], 1), P * (.7 + q[:, 4]), P * (.7 + q[:, 4]))
        p = self.PANE[0]
        if t > 3.45:                                           # they come to the window
            s = SM((h - 3.45) / .30)
            z = -.10 - .5 * (1 - s) * 0
            f = 'old1' if (h * 1.6) % 2 < 1 else 'old0'
            self.who['her2'].show('old0' if f == 'old1' else 'old1', p - .30 - .5 * (1 - s), z, .46)
            self.who['him2'].show(f, p + .34 + .5 * (1 - s), z, .56, left=True)
        self.lamps['inside'][0].data.energy = 70 * (1 + .5 * SM((t - 3.3) / .3))
        self.follow(d if t < 2.4 else p, -1.6 if t < 2.4 else .3)
        a = SM((t - 2.7) / 1.3)
        self.look((-.35 + .95 * a, -7.0 + 2.0 * a, 1.75 + .1 * a), (-.10 + .98 * a, 0, 1.62 + .06 * a), 45 + 3 * a, 4.5, t=t)


# ---------- the shelf ----------
NAMED = ('MARTA', 0, .7), ('OLD TED', 1, .25), ('BELL', 2, .85), ('KAI', 3, .5), ('POLLY', 0, .15), ('MR FOX', 3, .9), ('JUNE', 1, .6), ('NOBODY', 2, 0.02), ('', 0, .55)


class Shelf(Stage):
    """Other people's time. All of it ticks."""
    air, mood, colors = (.030, .024, .034), (1.4, 1.2, .56), ('140c20', '6a4636', 'ffd494', .17)
    Q = .0072

    def more(self):
        self.cast = {'trader': cutouts.sprites(f'{FILM}_trader', *CASTING['trader'], P)}

    def build(self):
        Q = self.Q
        back = planks(300, 260, pal('140c10', '2a1a1c', '42292a', '5e3e36', '7e5844'), 26, 5)
        slab('back', back, (.3, 1.6, -.2), .04, pixel=P)
        self.pots, self.tags = [], []
        r = np.random.default_rng(3)
        for row, z in enumerate((-.02, .56, 1.14)):
            b = planks(620, 13, WOOD_, 13, 4 + row)
            slab('board', b, (.6, .02, z - .09), .34, pixel=Q)
            for X in (-1.2, .22, 1.62):
                q = town.plate(9, 26, GOLD[:4], 3)
                slab('bracket', q, (X, .0, z - .26), .05, pixel=Q)
            for i in range(9):
                x = -1.42 + i * .47 + .05 * (row % 2)
                name, k, left = NAMED[(i + row * 4) % 8] if (row, i) != (1, 6) else NAMED[8]
                tint = (GOLD, pal('6a2408', 'c0501c', 'f49040', 'ffd090', 'fff0d0'), pal('5a4a10', 'a89020', 'e8d850', 'fff8a0', 'fffce0'))[(i * 2 + row) % 3]
                o = slab('jar', jar(k + (row + i) % 2 * 0, name if row == 1 else '', left, tint, 1), (x, .08 + .05 * r.random(), z), .09, pixel=Q * 1.12)
                self.pots.append((o, r.random() * 6, left))
                if (row, i) == (1, 6):
                    self.mine = x
                    self.tag = slab('mine', jar(0, 'YOU', .55, GOLD, 1), (x, o.location.y - .002, z), .09, pixel=Q * 1.12)
                    self.blank = o
        self.lens = shine('sheen', np.repeat(np.linspace(0, .5, 60)[None, :, None], 20, 0) * A((.7, .8, 1)), (.4, -.02, .2), (2.8, .02), .0001, flat=True)
        self.who = Actor(self, 'trader', self.cast['trader'], pixel=P)
        self.dust, self.d = Bits('dust', 60, (1, .82, .5), 1.2), r.random((60, 5))
        self.rims(warm=(1, .66, .34), cold=(.50, .62, 1), face=20, tone=(1, .84, .66))
        self.lamp('key', (-.6, -1.3, 1.7), (.4, .1, .5), .35, 20, (1, .74, .44))
        self.lamp('cool', (2.4, -1.5, 1.0), (.5, .1, .5), .6, 9, (.56, .66, 1))
        self.lamp('glow', (.6, .60, .75), None, .5, 13, (1, .66, .28))
        self.halos = [company.halo(self, o.location.x, -.01, o.location.z + .16, .46, .16 + .3 * left) for o, _, left in self.pots if o.location.z > .3 and o.location.z < 1]

    def jars(self, t):
        """The last one has no name yet."""
        T, h = pace.now(t), step(t)
        for i, (o, a, left) in enumerate(self.pots):           # they tremble a little when they tick
            o.rotation_euler.y = math.radians(1.6 * math.sin(T * 34 + a) * max(1 - ((T * 1.0 + a) % 1) * 5, 0))
        for i, q in enumerate(self.halos):
            power(q, (.22 + .10 * math.sin(T * 2 + i * 1.3)) * (.4 + .6 * (i != 7)))
        named = t > 3.05
        self.blank.hide_render, self.tag.hide_render = named, not named
        k = 1 - min(max((t - 3.05) / .22, 0), 1)
        self.tag.scale = (1 + .16 * k,) * 3
        x = -.95 + 1.9 * SM((t - .2) / 2.6)
        self.who.show('rub', x + .45, -.62, 1.05, left=True)
        q = self.d
        self.dust.put(np.stack([-1.5 + 3.4 * q[:, 0] + .04 * np.sin(T + 9 * q[:, 1]), -.5 + .5 * q[:, 1], (q[:, 2] * 1.4 + T * .05 * (1 + q[:, 3])) % 1.4], 1), .003 * (1 + q[:, 4]), .003 * (1 + q[:, 4]))
        self.follow(x + .45, 1.05, -.6)
        p, z = SM(t / 2.9), SM((t - 2.85) / 1.5)
        m = self.mine
        self.look((-.75 + (m + .02 + .75) * p, -1.72 + .55 * z, .84 - .02 * z), (-.62 + (m + .62) * p, .1, .76 - .02 * z), 42, 2.6, t=t, shake=.0008)


# ---------- your pocket ----------
class Pocket(Stage):
    """A list in your own hands. It is not your handwriting."""
    air, mood, colors = (.030, .036, .070), (1.4, 1.2, .56), ('0c1026', '4a4a78', 'ffd8a0', .16)
    hand, reach = Eyes.hand, Eyes.reach

    def build(self):
        s = stones(330, 330, pal('12141e', '20232f', '323744', '4a505c', '6a707a'), 19, 8, .13)
        g = wet(slab('square', s, (0, -.8, -.02), .02, pixel=P, tile=.004))
        g.rotation_euler = (math.radians(-90), 0, 0)
        self.list = slab('list', notes(), (0, 0, 0), .003, pixel=.00165)
        self.coat = []
        c = Skin(90, 60, 3)                                    # your own coat, below the picture
        c.a = abs(c.x - 44.5) < 40 + c.y * .1
        c.tone(np.clip(.6 + .3 * np.sin(c.x * .3) + (c.blotch(8, 3) - .5) * .3, 0, 1), pal('6b3410', 'a8590f', 'd9860f', 'f2ad1f'), .4)
        self.me = self.hand(), self.hand(True)
        self.shoe = slab('shoe', __import__('props').shoe(), (.0, 0, -9), .1, pixel=P * .8)
        self.lamp('lantern', (.7, .9, 2.3), (0, .4, 1.1), .3, 26, (1, .70, .38))
        self.lamp('moon', (-.9, -.5, 2.6), (0, .4, 1.1), .6, 15, (.60, .72, 1))
        self.lamp('eyes', (.1, -.35, 1.75), (0, .40, 1.15), .3, 3.2, (1, .92, .82))
        self.rain(rows=[.55, .9, 1.4, 2.0], box=(-1.2, 2.4), n=160)

    def paper(self, t, up=1., tilt=0.):
        T = pace.now(t)
        z = .985 + .012 * math.sin(T * 2.1) - .5 * (1 - up)
        o = self.list
        o.location, o.rotation_euler = (.004 * math.sin(T * 1.6), .44, z), (math.radians(-20), math.radians(1.5 * math.sin(T * 1.9) + tilt), 0)
        return z

    def list_(self, t):
        """Four ticks."""
        z = self.paper(t, SM((t + .10) / .30))
        self.reach(self.me[0], (.200, .435, z + .03), (.20, -.30, -.18), (-.55, .55, .6), (-.8, .2, .2), [.45, .5, .55, .6, .6], 'R')
        self.reach(self.me[1], (-.198, .435, z + .008), (-.20, -.30, -.18), (.55, .55, .6), (.8, .2, .2), [.45, .5, .55, .6, .6], 'L')
        self.weather(pace.now(t))
        p = SM((t - .25) / 1.1)
        self.look((0, -.26, 1.50), (.0, .50, 1.24 - .05 * p), 36 + 3 * p, 5.6, focus=.80, shake=.002, t=t)

    def thumb(self, t):
        """Your thumb is on the last word."""
        z = self.paper(t)
        k = SM((step(t) - .95) / .55)
        go = lambda a, b: tuple(p + (q - p) * k for p, q in zip(a, b))     # flat on the word with the back of the hand to you, then back to the edge, thumb in front
        self.reach(self.me[0], go((.088, .400, z + .030), (.196, .425, z + .020)), (.24, -.30, -.18), go((-.72, .15, .66), (-.55, .45, .65)), go((.05, .95, -.20), (-.45, .75, .2)), go((.20, .22, .26, .32, .40), (.25, .5, .55, .6, .6)), 'R')
        self.reach(self.me[1], (-.198, .435, z + .008), (-.20, -.30, -.18), (.55, .55, .6), (.8, .2, .2), [.45, .5, .55, .6, .6], 'L')
        self.weather(pace.now(t))
        p = SM((t - .2) / 2.2)
        self.look((0, -.24 + .10 * p, 1.46 - .06 * p), (.01, .50, 1.16 - .06 * p), 40 + 6 * p, 5.0, focus=.74 - .08 * p, shake=.002, t=t)


# ---------- five minutes, well used ----------
class Hall(Stage):
    """The bank from inside. Horses are not on the list of robbers."""
    air, mood, colors = (.060, .046, .034), (1.4, 1.2, .55), ('1a1012', 'a9713a', 'ffe6b0', .18)
    KIND = 'lady', 'grandpa', 'postie', 'nurse'

    def more(self):
        self.cast = {k: cutouts.sprites(f'{FILM}_{k}', *CASTING[k], P) for k in ('you', 'chief', *self.KIND)}

    def build(self):
        from robbing_the_bank import Bank, bank_wall
        slab('wall', bank_wall(N(12), N(6.2)), (0, 1.5, 0), .10, pixel=P)
        Bank.floor(self, 0, 12, -3.6, 5.2)
        for x in (-3.3, .1, 3.5):
            slab('column', town.column(N(4.4)), (x, 1.05, 0), .32, pixel=P)
        counter = town.plate(N(7), N(1.12), WOOD_, 5, (60, 0), .3, .5, .2)
        counter.c[counter.y < 9] = town.MARBLE[3]
        slab('counter', counter, (0, .72, 0), .30, pixel=P)
        grid = Skin(N(7), N(.95), 3)
        grid.a = (grid.x % 9 < 1.6) & (grid.x % 168 > 34) | (grid.y < 5) | (grid.x % 168 < 5)
        grid.tone(np.clip(.8 - grid.y / 160, 0, 1), GOLD[:4], .3)
        slab('grid', grid, (0, .80, 1.12), .02, pixel=P)
        for i, x in enumerate((-2.4, -.35, 1.65)):
            slab('sign', town.shop_sign(('ROBBERIES', 'LOANS', 'SORRY')[i], N(1.0), pal('0d2420', '16403a', '226055'), GOLD[3], 16, 18), (x, .70, 2.12), .04, pixel=P)
            s = lampion(1)
            slab('lamp', s, (x, .2, 2.86), .08, pixel=P)
            company.halo(self, x, .14, 3.2, 1.8, .4)
            self.lamp(f'lamp{i}', (x, -.1, 3.0), None, .15, 40, (1, .72, .40))
        for i, x in enumerate((-2.7, -1.6, -.5, .6, 1.7, 2.8)):
            slab('post', town.plate(7, 78, GOLD[:4], 3), (x, -.10, 0), .07, pixel=P)
            if i < 5:
                r = Skin(N(1.1), 26, 3)
                r.a = abs(r.y - 18 * (1 - (2 * r.x / r.w - 1) ** 2) - 3) < 2.6
                r.tone(np.clip(1 - r.y / 40, 0, 1), pal('4a0c14', '8a1a22', 'c8302e'), .3)
                slab('cord', r, (x + .55, -.08, .62), .03, pixel=P)
        self.gallop = [slab('horse', horse(i / 8), (0, 0, 0), .05, pixel=P) for i in range(8)]
        self.who = {k: Actor(self, k, self.cast[k], pixel=P) for k in self.cast}
        self.lamp('door', (-5.2, -2.2, 2.4), (0, 0, 1.2), 1.0, 420, (1, .76, .50))
        self.lamp('cool', (4.0, -5, 4), (0, 0, 1.2), 2.0, 170, (.56, .68, 1))
        self.rims(warm=(1, .74, .46), cold=(.58, .72, 1), face=84, tone=(1, .90, .80))
        self.notes = self.scraps('notes', 90, (.44, .62, .40), (0, 0, 1.0), (.5, .3, .4), ((1.4, .7, .9), (2.4, -.3, 2.6)), big=7, g=1.5, drag=1.6)
        self.grit = self.scraps('grit', 50, (.74, .66, .58), (0, 0, .05), (.3, .2, .03), ((.9, .4, .6), (-1.2, 0, .9)), big=3, g=2.2, drag=1.6, seed=4)

    def horse_(self, t):
        """In at the front door, out at the other side."""
        h = step(t, 24)
        x = -3.6 + 5.6 * t
        ph = (t * 2.6) % 1
        k = int(ph * 8)
        for i, o in enumerate(self.gallop):
            o.hide_render = i != k
        up = .07 + .10 * abs(math.sin(2 * math.pi * ph))
        self.gallop[k].location = (x, -1.15, up)
        self.who['you'].show('ride', x - .10, up + BACK + .072 * math.sin(2 * math.pi * ph) - .02, -1.10, roll=4 * math.sin(2 * math.pi * ph))
        for i, (n, X) in enumerate(zip(self.KIND, (-2.15, -1.05, .95, 2.15))):
            self.who[n].show('shop2', X, .16 * max(math.sin(min(max((t - .12 * i - .08) / .34, 0), 1) * math.pi), 0), .28, left=i % 2 == 1)
        self.who['chief'].show('blind' if 'blind' in self.who['chief'] else 'proud', 3.1, 0, .1, left=True)
        self.notes(max(t - .02, 0) + .12, (x * .35 - 1.0, -.9, .6)), self.grit(max(t, 0) + .1, (x - .6, -1.1, 0))
        self.follow(x, -1.15, .8)
        self.look((-1.35 + 2.7 * t, -6.4, 1.75), (-1.35 + 2.75 * t, -.6, 1.40), 36, 4.0, t=t, shake=.008, roll=-1.5)


def slates(w, h):
    s = Skin(w, h, 6)
    row = s.y // 11
    k = (s.x + (row % 2) * 9) // 18
    r = np.random.default_rng(4).random((200, 200))[row % 200, k % 200]
    gap = (s.y % 11 > 9) | ((s.x + (row % 2) * 9) % 18 == 0)
    s.tone(np.clip(.46 + (r - .5) * .4 + (s.blotch(40, 3) - .5) * .3 - .4 * gap + .2 * (s.y % 11 == 0), 0, 1), pal('0c1020', '1a2036', '2c3450', '46506e', '6a7694'), .4)
    s.rough[:] = .12 + .3 * s.blotch(14, 5)
    moss = (s.blotch(16, 9) > .70) & ~gap
    s.tone(np.clip(.5 + (s.blotch(4, 5) - .5) * .8, 0, 1), pal('1c2a14', '34482a', '587040'), .4, moss)
    s.up = np.where(gap, 0, .5 + .3 * r)
    return s


class Roof(Stage):
    """The church, from the point of view of a coat with nothing to lose."""
    air, mood, colors = (.030, .040, .085), (1.4, 1.2, .56), ('0a1026', '3a4a78', 'ffe6b0', .18)
    A_ = 34.                                                   # how steep it is

    def more(self):
        self.cast = {'you': cutouts.sprites(f'{FILM}_you', *CASTING['you'], P)}

    def build(self):
        from ran_past import day
        from street import town as roofs
        put = lambda n, s, x, y, z=0., thick=.05, turn=0., px=P: slab(n, s, (x, y, z), thick, turn, pixel=px)
        sky = day('night')
        R = np.hypot(sky.x - 420, sky.y - 150)
        sky.c[R < 32] = pal('1a2a5c')[0]
        sky.glow[R < 32] = .5
        put('sky', sky, 3, 24, -9, .01, px=.055)
        m = Skin(150, 150, 3)                                  # tonight it is full
        R = np.hypot(m.x - 74.5, m.y - 74.5)
        m.a = R < 74
        m.tone(np.clip(.92 - .4 * (m.blotch(22, 4) > .58) * m.blotch(9, 5) - .25 * (R / 74) ** 4, 0, 1), pal('a89a78', 'd8c89c', 'f8ecc4', 'fffbe8'), .4)
        m.glow[:] = .42
        put('moon', m, 1.9, 16, 3.0, .01, px=.034)
        company.halo(self, 1.9, 15.8, 5.5, 12, .15, (1, .92, .70))
        a = math.radians(self.A_)
        s = slates(N(11), N(1.9))
        self.top = slab('slates', s, (0, .0, 0), .10, pixel=P)
        self.top.rotation_euler = (math.radians(-38), 0, 0)    # it leans back; the whole roof then tilts with its empty
        e = bpy.data.objects.new('slope', None)
        bpy.context.scene.collection.objects.link(e)
        e.rotation_euler = (0, a, 0)
        e.location = (0, 0, 1.6)
        self.top.parent = e
        self.top.location = (0, 0, -1.5)
        ridge = town.plate(N(11), 12, town.SAND, 5, (22, 0), .4, .6)
        o = slab('ridge', ridge, (0, 1.12, -.06), .16, pixel=P)
        o.parent = e
        gutter = town.plate(N(11), 9, town.CHROME[:4], 3, (90, 0), .3, .4)
        o = slab('gutter', gutter, (0, -.12, -1.62), .16, pixel=P)
        o.parent = e
        wall = town.bricks(N(11), N(5), town.SLATE, 4, 26, 13)
        wall.a = (wall.y * P) > (wall.x * P) * math.tan(a) - 1.35
        put('wall', wall, 0, .10, -5.2, .2)
        tower = town.church(260, 470)
        put('tower', tower, -4.1, 3.4, -1.6, .2, px=.0165)
        for i, (x, z, y, c) in enumerate(((3, -7.2, 9, ('1c2040', '2a3052', '3c446a')), (3, -7.8, 13, ('28305a', '384270', '4c5888')))):
            put('town', roofs(N(26), N(5), 5 + i, pal(*c), pal('ffc878')[0], 90), x, y, z, .05, px=P * 1.7)
        g = town.plate(16, 60, town.CHROME[:4], 3)             # a weathercock, and it turns after you
        c = Skin(70, 60, 3)
        c.a = (abs(c.y - 34) < 2) & (abs(c.x - 35) < 32) | (np.hypot((c.x - 33) / 1.5, c.y - 24) < 9) | (np.hypot(c.x - 47, c.y - 12) < 6) | (abs(c.y - 14) < (56 - c.x) * .6) & (c.x > 46) & (c.x < 56) | (np.hypot(c.x - 16, c.y - 14) < 11) & (c.x < 21) & (c.y < 24) | (abs(c.x - 35) < 1.6) & (c.y > 30)
        c.tone(np.clip(.8 - c.y / 90 - c.x / 160, 0, 1), GOLD[:4], .3)
        self.cock = put('cock', c, -1.0, .9, 2.62, .03)
        self.who = Actor(self, 'you', self.cast['you'], pixel=P)
        self.rims(warm=(1, .84, .54), cold=(.50, .66, 1), face=80, tone=(1, .90, .78))
        self.lamp('moonlight', (5, -4, 7), (0, 0, 0), 1.2, 620, (.62, .76, 1))
        self.lamp('back', (3.5, 6, 6), (0, 0, 0), 1.0, 520, (1, .90, .62))
        self.bats = [slab('bird', town.pigeon(2 + i % 2), (0, 0, 0), .02, pixel=P * 1.3) for i in range(6)]
        self.tiles = self.scraps('tiles', 34, (.22, .26, .40), (0, 0, .0), (.10, .10, .04), ((.7, .4, .5), (-1.4, -.3, 1.7)), big=7, g=2.6, drag=.8)

    def roof_(self, t):
        """All the way down."""
        a = math.radians(self.A_)
        s = -2.6 + 3.2 * t + 1.6 * t * t                       # metres along the slope
        x, z = s * math.cos(a), 1.6 - s * math.sin(a)
        n = V((math.sin(a), 0, math.cos(a)))                   # away from the slates
        self.who.show('slide', x + n.x * .0, z + n.z * .0 + .02 * math.sin(t * 40), -.55, roll=self.A_)
        self.tiles(t + .12, (x - .2, -.55, z - .45))
        for i, b in enumerate(self.bats):
            u = t + .12 * i
            b.location = (.6 + i * .5 + u * (1.3 + .2 * i), 2.4 + .3 * i, 1.9 + .32 * i + u * (1.4 + .15 * i))
        self.cock.scale.x = -1 if t > .42 else 1
        self.follow(x, -.55, z - .8)
        self.look((x * .82 + .35, -5.6, 1.35 + (z - 1.6) * .72), (x * .82 + .45, 0, 1.75 + (z - 1.6) * .72), 45, 4.0, t=t, shake=.006, roll=3)


DO = {
    'deal': dict(you=who('you', (0, 'wet0'), (.5, 'look', 4), (1.50, 'take', 4), (23 / 12, 'have', 3), (2.42, 'shake', 4)), trader=who('trader', (0, 'offer_'), (23 / 12, 'let', 0), (2.42, 'deal', 4))),
    'rain_': dict(you=who('you', (0, 'under0'), (.45, 'under1', 3), (1.05, 'under2', 3))),
    'what': dict(you=who('you', (0, 'freeze'), (.95, 'lost_', 4))),
    'where': dict(chief=who('chief', (0, 'where_'))),
    'stopped': dict(old=who('old', (0, 'hold'), (.45, 'stopped_', 4), (1.45, 'go*12', 1.), (2.42, 'turn', 0), (2.62, 'sit', 4), (3.05, 'past', 5)), you=who('you', (0, 'freeze'), (.60, 'let', 4), (1.8, 'after', 6))),
    'me': dict(gran=who('gran', (0, 'calm'), (.42, 'me_', 5))),
    'knows': dict(gran=who('gran', (0, 'watch'), (.42, 'knows_', 5))),
    'knees': dict(you=who('you', (0, 'tap0'), (1.65, 'tap1', 2), (1.90, 'tap0', 2), (2.15, 'tap2', 2), (2.40, 'tap0', 2))),
    'more_': dict(you=who('you', (0, 'more_')), trader=who('trader', (0, 'rub'))),
    'there_': dict(old=who('old', (0, 'here_'), (1.0, 'hold', 4))),
    'alone': dict(you2=who('you2', (0, 'alone'), (1.7, 'alone2', 6), (3.2, 'alone3', 6)))}
Market.do = DO

T, SHOTS = [0], []
for _long, _place, _what in ((3.8, Market, 'sale'), (4.5, Home, 'house'), (4.6, Shelf, 'jars'), (3.4, Market, 'deal'), (1.6, Market, 'rain_'), (2.8, Market, 'what'), (2.0, Market, 'where'), (1.4, Pocket, 'list_'), (1.1, Hall, 'horse_'), (.8, Market, 'cream_'),
                             (1.0, Roof, 'roof_'), (.95, Market, 'hat_'), (3.6, Market, 'stopped'), (2.8, Pocket, 'thumb'), (2.3, Market, 'me'), (3.2, Market, 'knows'), (3.7, Market, 'knees'), (2.5, Market, 'more_'), (5.6, Market, 'there_'), (5.0, Market, 'alone')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), _place, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])
SHOTS = PACE.shots(SHOTS)

say = lambda shot, t, *a, **k: voice.say(AT[shot] + t, *a, **k)
LINES = PACE.lines([
    say('sale', .15, 'town', '', .20, 'near'),
    say('house', .10, 'bread', '', .20, 'near'),
    say('jars', .10, 'sell', '', .20, 'near'),
    say('deal', .10, 'umbrella', 'FIVE MINUTES|FOR AN UMBRELLA?', .20, 'near'),
    say('rain_', .35, 'raining', 'IT WAS RAINING.', .20, 'near'),
    say('what', 1.00, 'did', 'WHAT DID I DO?', .20, 'near'),
    say('where', .10, 'start', 'WHERE DO I START?', .20, 'near'),
    say('list_', .75, 'well', '', .16, 'near'),
    say('stopped', .45, 'stopped', 'YOU STOPPED.', .20, 'near'),
    say('thumb', .15, 'tick', 'ONLY ONE THING|HAD NO TICK.', .16, 'near'),
    say('me', .42, 'me', 'THAT WAS ME, DEAR.', .20, 'near'),
    say('knows', .42, 'dancing', 'HE ONLY REMEMBERS|THE DANCING.', .20, 'near'),
    say('knees', .15, 'knees', '', .20, 'near'),
    say('more_', .15, 'more', 'FIVE MORE, PLEASE.', .20, 'near'),
    say('there_', .15, 'there', 'THERE YOU ARE.', .20, 'near'),
    say('alone', .45, 'best', '', .20, 'near')])
NAMES = {q['name']: i for i, q in enumerate(LINES)}


def halves(shot, t, *parts):
    """A long line in parts that can be read: (from, to, text, seconds of each word)."""
    return [(AT[shot] + t + a, AT[shot] + t + b, text, .20, when, False) for a, b, text, when in parts]


WORDS = [*halves('sale', .15, (0, 1.64, 'IN THIS TOWN,|YOU PAY', [0, .16, .30, 1.25, 1.42]), (1.66, 3.40, 'WITH MINUTES|OF YOUR LIFE.', [0, .14, .46, .62, .82])),
         *halves('house', .10, (.03, 1.70, 'BREAD COSTS ONE.', [0, .34, .74]), (2.32, 4.15, 'A HOUSE COSTS|ELEVEN YEARS.', [0, .10, .48, .86, 1.24])),
         *halves('jars', .10, (.03, 1.80, 'YOU CAN SELL|SOME, TOO.', [0, .16, .32, .62, .92]), (2.32, 4.25, 'SOMEBODY ELSE|GETS TO BE YOU.', [.12, .55, .82, 1.02, 1.14, 1.34])),
         *halves('list_', .25, (.02, 1.13, 'SOMEBODY|HAD USED', [0, .56, .72])), *halves('horse_', 0, (.02, 1.08, 'MY FIVE|MINUTES', [0, .18, .46])), *halves('cream_', 0, (.02, .78, 'VERY WELL.', [0, .26])),
         *halves('knees', .15, (.03, 1.80, 'HER KNEES|WERE NINETY.', [0, .14, .46, .62]), (2.18, 3.35, 'MINE WERE NOT.', [0, .28, .50])),
         *halves('alone', .45, (.03, 1.16, 'THE BEST|FIVE MINUTES', [0, .14, .46, .68]), (1.18, 2.40, 'OF MY LIFE.', [0, .16, .34]), (3.42, 4.45, "I WASN'T THERE.", [0, .14, .44]))]
ROOMS = {'Market': 'street', 'Home': 'street', 'Shelf': 'room', 'Pocket': 'street', 'Hall': 'hall', 'Roof': 'field'}


def cues():
    """Every sound and the moment it belongs to."""
    from soundtrack import bed, cue
    at = lambda shot, t, name, *a, **k: cue(AT[shot] + t, name, *a, **k)
    foot = lambda shot, t, db=-9, **k: at(shot, t, f'wet_{int(t * 7) % 8 + 1}', 'foley', db, cut=.3, label='a step', **k)
    out = [bed(AT['sale'], AT['house'], 'e_rain', -42), bed(AT['house'], AT['jars'], 'night', -48), bed(AT['jars'], AT['deal'], 'clock', -42), bed(AT['deal'], AT['horse_'], 'e_rain', -42), bed(AT['horse_'], AT['cream_'], 'room', -48),
           bed(AT['cream_'], AT['roof_'], 'e_rain', -44), bed(AT['roof_'], AT['hat_'], 'e_wind', -42), bed(AT['hat_'], AT['alone'], 'e_rain', -43), bed(AT['alone'], T[-1], 'night', -44)]
    out += [at('sale', 1.38, 'coin_1', 'foley', -4, cut=.9, label='one minute in the jar'), at('sale', 1.62, 'till_1', 'foley', -9, cut=1.2, label='paid')] + [foot('sale', 2.0 + .5 * i, -10) for i in range(4)]
    out += [at('house', .06, 'creak_1', 'foley', -8, cut=.7, label='front door')] + [at('house', .35 + .42 * i, f'tile_{i + 1}', 'foley', -10, cut=.3, label='steps') for i in range(4)]
    out += [at('house', 1.55, 'e_slap', 'foley', -6, cut=.4, label='PAID'), at('house', 2.10, 'latch_1', 'foley', -6, label='the door shuts')] + [at('house', 2.42 + 1.2 * (i / 6) ** .9, 'tick_1' if i % 2 else 'tick_2', 'foley', -5, label='years') for i in range(6)]
    out += [at('house', 3.72, 'giggle_1', 'voice', -12, cut=.8, label='they are happy')]
    out += [at('jars', .5 + .8 * i, f'tick_{i % 2 + 1}', 'foley', -4 - i % 2 * 2, pan=(-.4, .3, .5)[i % 3], label='a jar') for i in range(3)] + [at('jars', 3.05, 'e_slap', 'foley', -6, cut=.35, label='your name'), at('jars', 3.12, 'ding_1', 'foley', -13, cut=.8, label='it starts')]
    out += [at('deal', 2.70, 'e_slap', 'foley', -4, cut=.35, label='a handshake'), at('deal', 2.84, 'coin_2', 'foley', -7, cut=.9, label='five minutes')]
    out += [at('rain_', .02, 'cloth_1', 'foley', -9, cut=.4, label='the umbrella'), at('rain_', .52, 'plop_1', 'foley', -4, label='on your head'), at('rain_', 1.20, 'plop_1', 'foley', -7, label='on your head')]
    out += [at('what', .0, 'accordion_1', 'hit', -7, cut=.50, fade_out=.04, label='music, and then none'), at('what', .95, 'sob_1', 'voice', -12, cut=1.8, pan=.4, label='fifty police')]
    out += [at('where', 1.45, 'sniff_1', 'voice', -5, label='the chief')]
    out += [at('list_', .02, 'crumple_1', 'foley', -6, cut=.5, label='a list')]
    out += [at('horse_', .10 + .22 * i, ('wood_1', 'wood_2', 'wood_3')[i % 3], 'foley', -3 - i % 2, cut=.18, label='hooves') for i in range(4)] + [at('horse_', .02, 'gasps_1', 'voice', -9, cut=.9, label='the queue')]
    out += [at('cream_', .10, 'bite_1', 'foley', -4, label='left'), at('cream_', .45, 'munch_1', 'foley', -6, cut=.35, label='right')]
    out += [at('roof_', .0, 'e_slide', 'foley', -2, cut=1.0, label='down the roof'), at('roof_', .30, 'tile_3', 'foley', -6, cut=.25, label='slates'), at('roof_', .66, 'tile_5', 'foley', -7, cut=.25, label='slates')]
    out += [at('hat_', .30, 'squeak_1', 'foley', -4, cut=.4, label='his hat')]
    out += [foot('stopped', 1.52 + .30 * i, -10) for i in range(3)] + [at('stopped', 2.72, 'e_creak', 'foley', -9, cut=.6, label='the bench')]
    out += [at('thumb', 1.0, 'card_1', 'foley', -8, cut=.4, label='your thumb'), at('thumb', 1.62, 'toll_1', 'hit', -15, cut=1.1, fade_out=.6, label='far away')]
    out += [at('me', .10, 'tick_1', 'foley', -9, label='the jar in her lap'), at('me', 2.0, 'tick_2', 'foley', -9, label='the jar in her lap')]
    out += [at('knees', 1.72, 'wet_2', 'foley', -5, cut=.25, label='your left foot'), at('knees', 2.22, 'wet_5', 'foley', -5, cut=.25, label='your right foot')]
    out += [at('more_', .36, 'wood_2', 'foley', -6, cut=.3, label='the umbrella is back'), at('more_', 1.85, 'coin_1', 'foley', -8, cut=.65, label='five more')]
    out += [at('there_', 1.35, 'accordion_1', 'hit', -4, cut=4.25, fade_out=.5, label='the music')] + [foot('there_', 1.6 + .44 * i, -14) for i in range(9)]
    out += [foot('alone', .1 + .55 * i, -13 - i, pan=.2 + .06 * i) for i in range(8)] + [at('alone', 2.75, 'plop_1', 'foley', -9, label='the last drop')]
    # what else you would hear if you stood there
    out += [bed(AT['house'], AT['jars'], 'e_rain', -52), bed(AT['rain_'], AT['horse_'], 'e_rain', -43), bed(AT['stopped'], AT['alone'], 'e_rain', -43), at('sale', .6, 'murmur', 'voice', -17, anchor='start', cut=2.8, fade_in=.4, fade_out=.6, label='the market'), at('jars', 1.7, 'latch_1', 'foley', -10, label='a glass lid'), at('jars', 3.9, 'gulp_1', 'voice', -13, cut=.5, label='you swallow'),
            at('deal', 1.92, 'cloth_1', 'foley', -9, label='the umbrella'), at('what', .3, 'gasps_3', 'voice', -11, label='the whole market'), at('where', .4, 'cloth_1', 'foley', -9, label='he bends down'), at('cream_', .55, 'laugh_1', 'voice', -14, cut=.5, fade_out=.1, pitch=2, label='two at once'), at('roof_', .15, 'screams_1', 'voice', -11, label='all the way down'), at('hat_', .5, 'whoosh_2', 'whoosh', -7, label='his hat'),
            at('stopped', .8, 'sigh_2', 'voice', -10, label='he lets go'), at('thumb', .45, 'breath', 'voice', -12, anchor='start', cut=.6, label='your thumb stops'), at('me', 1.2, 'tick_1', 'foley', -5, label='the last minute'), at('knows', .7, 'plop_1', 'foley', -10, label='the hole in the umbrella'), at('knows', 1.9, 'plop_1', 'foley', -11, label='the hole in the umbrella'), at('knows', 2.6, 'cloth_1', 'foley', -10, label='he looks at the rain'),
            at('knees', .8, 'cloth_1', 'foley', -10, label='she looks down'), at('knees', 3.0, 'sniff_1', 'voice', -12, label='she nearly cries'), at('more_', 1.1, 'sniff_2', 'voice', -12, label='and he'), at('there_', 2.7, 'cloth_1', 'foley', -9, label='her coat turns'), at('there_', 4.0, 'cloth_1', 'foley', -9, label='her coat turns'), at('alone', 4.4, 'sigh_1', 'voice', -12, label='still warm')]
    return PACE.cues(out)


def music():
    """A piano in the rain. Four minutes go by like a fairground. The last one is a waltz."""
    from music import tune
    s = lambda shot, t: AT[shot] + t
    return [tune(.05, s('rain_', .5), 'sad', -2, fade=(.5, 1.0)), tune(s('list_', .75), s('stopped', .10), 'city', 1, end='stop', fade=(.05, .1)), tune(s('stopped', 1.3), s('thumb', 1.52), 'true', 0, at=6, end='cut', fade=(1.0, .1), room='street'),
            tune(s('me', .5), s('more_', 1.85), 'true', 0, at=12, end='cut', fade=(1.0, .1), room='street'), tune(s('there_', 1.40), s('alone', .30), 'stargazing', 2, end='cut', fade=(.2, .1), room='street'), tune(s('alone', .35), T[-1] - .25, 'stargazing', -7, at=5.9, how='far', fade=(.6, 2.2))]
