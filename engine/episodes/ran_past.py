"""Police ran past you: you stole the big hand of the town clock. Fifty police are running. They are not running after you."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np

import company
import folk
import pace
import town
import townsfolk
import voice
from acting import Act, arm, pose, seated, stand
from company import F, S, Line, Twin, cycle, each, hand, hold, step
from pixel import Skin, pal, slab
from stage import N, P, SM, Actor, Bits, shine
from town import letters

FILM = os.path.basename(__file__)[:-3]
WHO = town.people()
said = lambda name, rest='press': voice.mouth(FILM, LINES[NAMES[name]], 0, rest)
A = np.array
GOLD = pal('4a2a08', '7e5210', 'ba8418', 'dcac34', 'f4d67c')
STONE = pal('2c2a34', '484450', '6c6670', '8e8686', 'b4aa9e')
BRICK = pal('3a1c1c', '5e2e2a', '86463a', 'aa6450', 'cc8a6c')


# ---------- things ----------
def knitting():
    s = Skin(26, 78, 3)
    x, y = s.x, s.y
    s.a = (y > 8) & (x > 5) & (x < 21) | (abs(y - 6 - (x - 13) * .25) < 1) | (abs(y - 6 + (x - 13) * .25) < 1)
    c = pal('8a2a24', 'c84a34', 'e8b84a', '2e7a74', 'e8dcc0', '5a4a8a')
    s.c[:] = c[((y - 8) // 17) % 6]
    s.c *= (.82 + .18 * (((x + y // 2) % 4) < 2))[..., None]
    s.c[y < 9] = pal('c8ccd0')[0]
    return s


def pointer(long=1.66):
    """The big hand of the town clock. Its round end sits on the axle."""
    h = N(long)
    s = Skin(30, h, 3)
    x, y = s.x - 14.5, s.y
    ring = (np.hypot(x, y - h + 13) < 12.5) & (np.hypot(x, y - h + 13) > 4.5)
    bar = (abs(x) < 2.6 + 2.2 * (y / h)) & (y > 24) & (y < h - 18)
    tip = (y < 34) & (abs(x) < y * .42 + .6) & ~((y > 26) & (abs(x) < (y - 24) * 1.2) & (abs(x) > 3))
    curl = (np.hypot(abs(x) - 6.5, y - 52) < 6.5) & (np.hypot(abs(x) - 6.5, y - 52) > 3.4)
    s.a = ring | bar | tip | curl
    s.tone(np.clip(.72 - x / 26 + (s.blotch(5, 3) - .5) * .3 + .25 * ((x + y * .5) % 40 < 5), 0, 1), GOLD, .3)
    s.glow[:] = .06
    s.rough[:] = .3
    return s


def sign_():
    s = Skin(96, 150, 3)
    x, y = s.x - 47.5, s.y
    s.a = (y < 66) & (abs(x) < 47) | (abs(abs(x) - 30) < 3) & (y > 60)
    s.tone(np.clip(.7 - y / 200 + (s.blotch(8, 3) - .5) * .3, 0, 1), pal('10201c', '1c3a30', '2e5a48'), .3, (y < 66))
    s.tone(np.clip(.6 - x / 90, 0, 1), pal('241810', '4a3422', '7a5a3c'), .3, y >= 66)
    s.c[(y < 66) & ((y < 3) | (y > 62) | (abs(x) > 44))] = pal('d8b040')[0]
    for i, r in enumerate(('PLEASE DO', 'NOT TOUCH', 'THE HANDS')):
        s.c[letters(s, r, 48, 14 + 19 * i, 17)] = pal('f4ecd8')[0]
    return s


# ---------- the tower: a house with a face, two arms, two legs ----------
W_, H_ = 3.1, 11.3                                              # its body: how wide, how high
DIAL, EYES, MOUTH = 7.45, 9.42, 5.02                              # how high each of them sits
SH, HIP = 6.4, .55                                             # shoulders and hips
ARM, LEG = (2.7, 2.7), (3.7, 3.7)


def torso():
    s = town.bricks(N(W_), N(H_), BRICK, 9, 17, 8)
    w, h = s.w, s.h
    x, y = s.x - w / 2 + .5, s.y
    Y = lambda z: h - z / P
    q = (abs(x) > w / 2 - 14)                                      # light stones up both edges
    s.tone(np.clip(.66 - .3 * (y % 22 < 2) + (s.blotch(6, 3) - .5) * .4 - .12 * ((y // 22) % 2), 0, 1), STONE, .35, q)
    for z, k in ((11.05, 26), (5.86, 14), (4.0, 14), (.22, 40)):
        s.tone(np.clip(.72 - (y - Y(z)) / k * .5 + (s.blotch(6, 5) - .5) * .3, 0, 1), STONE, .3, abs(y - Y(z)) < k / 2)
    # around the dial
    R = np.hypot(x, y - Y(DIAL))
    s.tone(np.clip(.9 - R / 360 + .2 * ((np.arctan2(y - Y(DIAL), x) * 12 / math.pi) % 1 < .1), 0, 1), STONE, .3, (R < 126) & (R > 107))
    # eyebrows of stone, the holes for the eyes and the mouth
    for k in (-1, 1):
        e = np.hypot((x - k * 52) / 24, (y - Y(EYES)) / 27)
        s.tone(np.clip(.8 - e * .2, 0, 1), STONE, .3, (e < 1.24) & (y < Y(EYES) + 24))
        hole = (e < 1) & (y < Y(EYES) + 22) | (abs(x - k * 52) < 24) & (abs(y - Y(EYES) - 12) < 11)
        s.a[hole] = False
    m = np.hypot(x / 62, (y - Y(MOUTH) - 18) / 48)
    hole = (m < 1) & (y < Y(MOUTH) + 20)
    s.tone(np.clip(.8 - m * .2, 0, 1), STONE, .3, (m < 1.18) & (y < Y(MOUTH) + 30) & ~hole)
    s.a[hole] = False
    # cracks, a plant in the gutter, a door far below
    for a, b, n in ((-84, 2.9, 40), (70, 3.6, 30), (-20, 1.9, 26)):
        for i in range(n):
            j, k = int(w / 2 + a + 7 * math.sin(i * .7) + i * .3), int(Y(b) + i * 2)
            s.c[k:k + 3, j:j + 2] = pal('1c0c10')[0]
    d = (abs(x) < 34) & (y > Y(2.0)) & ~((np.hypot(x, y - Y(1.6)) > 34) & (y < Y(1.6)))
    s.tone(np.clip(.6 - .3 * (s.x % 11 < 1) + (s.blotch(5, 3) - .5) * .3, 0, 1), pal('0e2420', '1c4038', '2e6254'), .3, d)
    s.c[np.hypot(x - 22, y - Y(1.0)) < 3] = GOLD[3]
    return s


def dial():
    s = Skin(218, 218, 3)
    x, y = s.x - 108.5, s.y - 108.5
    R, a = np.hypot(x, y), np.degrees(np.arctan2(x, -y)) % 360
    s.a = R < 108.5
    s.tone(np.clip(1.02 - R / 230 + (s.blotch(20, 3) - .5) * .35 + (s.blotch(5, 6) - .5) * .12, 0, 1), pal('8a7048', 'b09468', 'ccb486', 'e0cc9c'), .4)
    s.glow[:] = .06
    dark = (abs(a % 30 - 15) > 13.4) & (R > 80) & (R < 98) | (abs(a % 90 - 45) > 42.8) & (R > 72) & (R < 98) | (abs(a % 6 - 3) > 2.5) & (R > 101) & (R < 105)
    s.c[dark | (R > 105)], s.glow[dark | (R > 105)] = pal('221420')[0], 0
    s.c[R < 5] = GOLD[1]
    return s


def small_hand():
    s = Skin(24, 78, 3)
    x, y = s.x - 11.5, s.y
    s.a = (y < 26) & (abs(x) < y * .42 + .5) | (abs(x) < 3.4) & (y >= 14) & (y < 72) | (np.hypot(x, y - 69) < 8.5)
    s.c[:] = pal('221420')[0]
    return s


def eye(k):
    """k: 0 shut, 1 sleepy, 2 open, 3 smiling. A lamp behind a shutter."""
    s = Skin(48, 58, 3)
    x, y = s.x - 23.5, s.y
    s.a = (np.hypot(x / 23.5, (y - 28) / 27.5) < 1) | (y > 28) & (y < 51) & (abs(x) < 23.5)
    s.tone(np.clip(.9 - y / 90, 0, 1), pal('c87a20', 'f4b848', 'ffe08a', 'fff4c8'), .3)
    s.glow[:] = 1.0
    p = np.hypot(x / 7, (y - 32) / 11) < 1
    s.c[p], s.glow[p] = pal('1a0c14')[0], 0
    s.c[(np.hypot(x + 2.5, y - 27) < 2.4)] = 1
    lid = {0: y < 47, 1: y < 26, 2: y < 7, 3: y > 26 + abs(x) * .3}[k]
    s.tone(np.clip(.55 - .35 * (y % 6 < 2) + (s.blotch(5, 3) - .5) * .2, 0, 1), pal('12302a', '24544a', '3e7c6c'), .3, lid)
    s.glow[lid] = 0
    return s


def bell():
    s = Skin(74, 70, 3)
    x, y = abs(s.x - 36.5), s.y
    r = 13 + 20 * np.clip((y - 10) / 46, 0, 1) ** 2.2 + 3 * (y > 50)
    s.a = (y > 6) & (y < 58) & (x < r) | (x < 4) & (y < 8) | (np.hypot(x, y - 60) < 7)
    s.tone(np.clip(.8 - (s.x - 20) / 60 - .25 * (abs(y - 46) < 1.5), 0, 1), pal('3a2408', '7a5418', 'b88a34', 'f0d078'), .3)
    return s


def lip():
    """The shutter under the bell: it goes down when it speaks."""
    s = Skin(124, 58, 3)
    x, y = s.x - 61.5, s.y
    s.a = abs(x) < 60
    s.tone(np.clip(.6 - .34 * (y % 10 < 2) + (s.blotch(6, 3) - .5) * .3, 0, 1), pal('12302a', '24544a', '3e7c6c', '5c9c8a'), .3)
    return s


def roof():
    from street import shingles
    w, h = N(W_ + .5), N(2.9)
    s = shingles(w, h, 9)
    x = abs(s.x - w / 2 + .5)
    s.a = x < 4 + (w / 2 - 4) * np.clip((s.y - 30) / (h - 30), 0, 1) ** 1.25
    ball = np.hypot(x, s.y - 22) < 9
    s.a |= ball | (x < 1.6) & (s.y < 30) | (abs(s.y - 7) < 1.5) & (x < 12)
    s.tone(np.clip(.9 - (s.x - w / 2 + 9) / 20, 0, 1), GOLD, .3, ball | (s.y < 30) & s.a)
    return s


def pillar_(long, wide=.62, seed=4, fluted=True):
    """One bone of a leg or an arm: a stone column."""
    w, h = N(wide), N(long)
    s = Skin(w, h, seed)
    x, y = s.x - w / 2 + .5, s.y
    v = .70 - x / w * .7 + (s.blotch(8, seed) - .5) * .35 - (.22 * (s.x % 9 < 2) if fluted else .3 * (y % 26 < 2))
    s.tone(np.clip(v, 0, 1), STONE, .35)
    cap = (y < 14) | (y > h - 14)
    s.tone(np.clip(.8 - x / w * .5 - .3 * (y % 14 < 2), 0, 1), STONE, .3, cap)
    moss = (s.blotch(10, seed + 1) > .72) & ~cap
    s.tone(np.clip(.5 + (s.blotch(3, 5) - .5), 0, 1), pal('24361e', '3e5a2c', '5e7e40'), .4, moss)
    return s


def knee(d=62):
    s = Skin(d, d, 5)
    R = np.hypot(s.x - d / 2 + .5, s.y - d / 2 + .5)
    s.a = R < d / 2
    s.tone(np.clip(.95 - np.hypot(s.x - d * .36, s.y - d * .34) / d * 1.0 + (s.blotch(5, 3) - .5) * .25, 0, 1), STONE, .35)
    s.c[abs(R - d * .33) < 1.2] = STONE[1]
    return s


def foot_():
    """A step of the old staircase. It fits rather well."""
    s = Skin(132, 54, 3)
    x, y = s.x, s.y
    s.a = (y > 26) & (x > 4) & (x < 130) | (y > 6) & (x > 10) & (x < 74) & (y > 6 + np.maximum(x - 58, 0) * 1.1) | (y > 42)
    s.tone(np.clip(.74 - (y - 6) / 90 - .3 * (y % 18 < 2) + (s.blotch(8, 3) - .5) * .4 - .14 * ((x + (y // 18) * 14) % 34 < 2), 0, 1), STONE, .35)
    moss = (s.blotch(9, 4) > .66) & (y > 30)
    s.tone(np.clip(.5 + (s.blotch(3, 5) - .5), 0, 1), pal('24361e', '3e5a2c', '5e7e40'), .4, moss)
    return s


def palm(open_=True):
    """Five stone fingers."""
    s = Skin(104, 84, 3)
    x, y = s.x - 52, s.y
    s.a = (np.hypot(x / 34, (y - 26) / 24) < 1)
    v = .8 - np.hypot(x + 10, y - 16) / 80
    for i, a in enumerate((-34, -12, 10, 32) if open_ else (-16, -6, 5, 15)):
        k = math.radians(a)
        L = (44, 50, 48, 38)[i]
        u, w = x * math.sin(k) + (y - 30) * math.cos(k), x * math.cos(k) - (y - 30) * math.sin(k)
        q = (abs(w) < 7.2 - .03 * u) & (u > 0) & (u < L) | (np.hypot(w, u - L) < 6)
        s.a |= q
        v = np.where(q, .82 - w / 24 - .3 * (abs(u % 17 - 8) > 7.2), v)
    q = (abs((x - 38) + (y - 22) * -.6) < 8) & (y > 6) & (y < 46) & (x > 22)
    s.a |= q
    s.tone(np.clip(v + (s.blotch(6, 3) - .5) * .3, 0, 1), STONE, .35)
    return s


def bend(ax, az, bx, bz, L1, L2, side):
    """Where the knee is between hip a and foot b. side: 1 or -1."""
    d = max(min(math.hypot(bx - ax, bz - az), L1 + L2 - .01), .05)
    a = math.acos(max(-1, min(1, (L1 ** 2 + d * d - L2 ** 2) / (2 * L1 * d))))
    k = math.atan2(bz - az, bx - ax) + side * a
    return ax + L1 * math.cos(k), az + L1 * math.sin(k)


class Tower:
    """The clock tower. at(): where it stands and how. It is a house until somebody takes its hand."""
    def __init__(self, stage):
        self.s = stage
        E = lambda n, up=None: self._empty(n, up)
        self.root = E('tower')                                     # the foot of the body
        put = lambda n, s, x, y, z, thick=.1: self._on(slab(n, s, (x, y, z), thick, pixel=P))
        self.back = put('back', town.plate(N(W_ - .1), N(H_ - .1), pal('0a0610', '140c18'), 3, (0, 0), .4, .5), 0, .5, 0, .1)
        self.front = put('torso', torso(), 0, 0, 0, .06)
        side = town.bricks(N(1.5), N(H_), BRICK, 12, 17, 8)
        self.roof = put('roof', roof(), 0, -.12, H_ - .04, .9)
        self.dial = put('dial', dial(), 0, .02, DIAL - 109 * P, .05)
        self.dial.location.y = -.05
        self.short = put('short', small_hand(), 0, -.09, DIAL, .03)
        self.eyes = {k: [put('eye', eye(k), x, .12, EYES - 27 * P, .05) for x in (-.63, .63)] for k in range(4)}
        self.bell = put('bell', bell(), 0, .22, MOUTH - .20, .2)
        self.lip = put('lip', lip(), 0, .14, MOUTH - .30, .06)
        self.short.data.transform(__import__('mathutils').Matrix.Translation((0, 0, -8 * P)))      # it turns around its round end
        self.gold = slab('gold', pointer(), (0, 0, 0), .05, pixel=P)
        self.gold.data.transform(__import__('mathutils').Matrix.Translation((0, 0, -13 * P)))
        self.legs = [dict(thigh=Line('thigh', pillar_(LEG[0], .70, 4 + i), .5), shin=Line('shin', pillar_(LEG[1], .60, 6 + i), .5), knee=slab('knee', knee(), (0, 0, 0), .56, pixel=P), foot=slab('foot', foot_(), (0, 0, 0), 1.0, pixel=P)) for i in range(2)]
        self.arms = [dict(thigh=Line('upper', pillar_(ARM[0], .52, 8 + i), .4), shin=Line('fore', pillar_(ARM[1], .44, 10 + i, False), .36), knee=slab('elbow', knee(50), (0, 0, 0), .44, pixel=P), foot=slab('palm', palm(), (0, 0, 0), .30, pixel=P)) for i in range(2)]
        for a in self.arms:                                        # a hand hangs from its wrist
            a['foot'].data.transform(__import__('mathutils').Matrix.Translation((0, 0, -76 * P)))

    def _empty(self, n, up):
        o = bpy.data.objects.new(n, None)
        bpy.context.scene.collection.objects.link(o)
        o.parent = up
        return o

    def _on(self, o):
        o.parent = self.root
        return o

    def all(self):
        yield from (self.back, self.front, self.roof, self.dial, self.short, self.bell, self.lip, self.gold)
        for k in self.eyes.values():
            yield from k
        for q in self.legs + self.arms:
            yield from (q['thigh'].o, q['shin'].o, q['knee'], q['foot'])

    def hide(self):
        for o in self.all():
            o.hide_render = True

    def world(self, x, z):
        """A spot on the body, x to the right of its middle and z over its foot, in the room."""
        r, p = self.root.rotation_euler.y, self.root.location
        return p.x + x * math.cos(r) + z * math.sin(r), p.z + z * math.cos(r) - x * math.sin(r)

    def at(self, x, y, z, lean=0., feet=None, hands=None, eyes=2, say=0., hour=100., gold=None, ring=0., knees=(1, 1), elbows=(-1, 1), palms=(0, 0), limbs=True, legs=(None, None)):
        """z: how high its body stands. feet, hands: ((x, z), (x, z)), left and right in the picture. say: how far the mouth is open. gold: the angle of the big hand, None when it is stolen."""
        self.hide()
        self.root.location, self.root.rotation_euler = (x, y, z), (0, math.radians(lean), 0)
        for o in (self.back, self.front, self.roof, self.dial, self.short, self.bell, self.lip, *self.eyes[eyes]):
            o.hide_render = False
        self.short.rotation_euler.y = math.radians(hour)
        self.bell.rotation_euler.y = math.radians(ring)
        self.lip.location.z = MOUTH - .30 - .62 * say
        if gold is not None:
            a, b = self.world(0, DIAL)
            self.gold.hide_render, self.gold.location, self.gold.rotation_euler = False, (a, y - .13, b), (0, math.radians(gold + lean), 0)
        if not limbs:
            return
        for i, (q, sgn) in enumerate(zip(self.legs, (-1, 1))):
            hx, hz = self.world(sgn * .72, HIP)
            fx, fz = feet[i] if feet else (x + sgn * .8, 0)
            kx, kz = bend(hx, hz, fx, fz + .42, *LEG, knees[i])
            dy = y + (.62 if i else .34) if legs[i] is None else legs[i]
            self._limb(q, hx, hz, kx, kz, fx, fz + .42, dy)
            q['foot'].hide_render, q['foot'].location, q['foot'].rotation_euler = False, (fx + .22, dy - .35, fz), (0, 0, 0)
        for i, (q, sgn) in enumerate(zip(self.arms, (-1, 1))):
            hx, hz = self.world(sgn * (W_ / 2 + .10), SH)
            ax, az = hands[i] if hands else (hx + sgn * .15, hz - 4.9)
            kx, kz = bend(hx, hz, ax, az, *ARM, elbows[i])
            self._limb(q, hx, hz, kx, kz, ax, az, y - .42)
            q['foot'].hide_render, q['foot'].location = False, (ax, y - .50, az)
            a = math.degrees(math.atan2(-(ax - kx), -(az - kz)))
            a = a + palms[i] if not isinstance(palms[i], tuple) else a + palms[i][0] + ((palms[i][1] - a - palms[i][0] + 180) % 360 - 180) * palms[i][2]
            q['foot'].rotation_euler = (0, math.radians(a), 0)     # palms: bent at the wrist by so much, or (bent, an angle in the room, how much of it)
            q['foot'].scale.x = sgn

    def _limb(self, q, hx, hz, kx, kz, fx, fz, y):
        q['thigh'].put(kx, y, kz, hx, hz)
        q['shin'].put(fx, y + .03, fz, kx, kz)
        q['knee'].hide_render, q['knee'].location = False, (kx, y - .04, kz - 31 * P * (.8 if q in self.arms else 1))


# ---------- people ----------
THINGS = {'gran': (('knit', knitting),), 'girl': (('knit', knitting),)}
PEOPLE = {
    'you': S(), 'chief': WHO['chief'], 'cop': WHO['cop'], 'cop2': WHO['cop2'], 'gran': WHO['gran'],
    **townsfolk.FOLK, **townsfolk.POLICE,
    'girl': {**WHO['kid'], 'coat': WHO['gran']['coat'], 'shirt': WHO['gran']['shirt'], 'hair': town.GREY_, 'locks': folk.bun, 'glasses': True, 'skirt': .62, 'trousers': WHO['gran']['trousers'], 'shoes': WHO['gran']['shoes'], 'seed': 51},
    'boss': WHO['boss'], 'red': WHO['red'], 'learner': WHO['learner'], 'examiner': WHO['examiner']}
del PEOPLE['girl']['hat']
person = company.maker(PEOPLE, THINGS)
HUG = dict(L=arm(58, -6, 92, 20, 30), R=arm(40, -4, 104, 26, 30), lc='grip', rc='grip')
RUN = lambda ph, yaw=78, **q: pose(folk.run(ph), yaw=yaw, **q)
SHOUT = F('angry', 'scream')
YOU = {
    'slide': (S(yaw=40, lean=-4, nod=14, hips=.70, arms={'L': arm(168, 6, 14, 0, 0), 'R': arm(48, -4, 100, 26, 30)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.06, -.22, .20), 'R': (-.05, -.12, .10)}, toes={'L': -10, 'R': -30}, cloth=(.06, .06), hair=(.03, .02)), F('hopeful', 'press')),
    'drop': (stand(1, yaw=40, lean=16, hips=.52, nod=-10, **HUG), F('effort', 'press')),
    'hug': (stand(1, yaw=30, lean=0, nod=2, look=10, **HUG), F('shock', 'press')),
    'shut': (stand(-1, yaw=20, lean=-8, nod=14, look=-10, shrug=.05, **HUG), {**F('scared', 'grit'), 'eye': 'shut'}),
    'peek': (stand(-1, yaw=20, lean=-6, nod=10, look=20, shrug=.04, **HUG), {**F('scared', 'press'), 'eye': 'half'}),
    **each('who', stand(1, yaw=24, lean=2, nod=0, look=24, tilt=6, **HUG), F('confused'), .6),
    'left': (stand(1, yaw=24, lean=2, nod=0, look=-34, **HUG), F('confused', 'oo')),
    'dust': (stand(-1, yaw=16, lean=0, nod=12, look=34, tilt=8, **HUG), F('suspicious', 'press')),
    'slow': (stand(-1, yaw=20, lean=-4, nod=-6, look=10, shrug=.03, **HUG), F('scared', 'press')),
    'up': (stand(1, yaw=36, lean=-10, nod=-34, look=20, **HUG), F('terror', 'gasp')),
    **cycle('run', 10, lambda ph: pose(folk.run(ph), yaw=78, look=-14, arms={'L': arm(58, -4, 92, 20, 30), 'R': arm(46, -4, 100, 26, 30)}, curl={'L': 'grip', 'R': 'grip'}), F('terror', 'gasp')),
    **cycle('back', 10, lambda ph: pose(folk.run(ph), yaw=78, look=-60, twist=-20, arms={'L': arm(58, -4, 92, 20, 30), 'R': arm(46, -4, 100, 26, 30)}, curl={'L': 'grip', 'R': 'grip'}), F('terror')),
    **cycle('how', 10, lambda ph: pose(folk.run(ph), yaw=78, look=-46, nod=-20, arms={'L': arm(58, -4, 92, 20, 30), 'R': arm(46, -4, 100, 26, 30)}, curl={'L': 'grip', 'R': 'grip'}), F('terror')),
    'jump': (S(yaw=64, lean=14, nod=-14, hips=.70, arms={'L': arm(140, 10, 24, 10, 0), 'R': arm(128, 10, 30, 10, 0)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.10, -.34, .30), 'R': (-.10, .34, .16)}, toes={'L': 0, 'R': -50}, cloth=(.10, .04), hair=(.06, 0)), F('effort', 'scream')),
    'push': (S(yaw=150, lean=8, nod=-4, hips=.70, arms={'L': arm(104, 10, 26, 10, 0), 'R': arm(112, 10, 22, 10, 0)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.10, .02, .02), 'R': (-.10, .10, .04)}, toes={'L': -20, 'R': -30}), F('effort')),
    'sit': (seated(top=.34, floor=None, yaw=40, lean=-4, nod=4, twist=-10, L=arm(-10, 24, 20, 0, 60), R=arm(-10, 24, 20, 0, 60)), F('relief')),
    'proud': (stand(1, yaw=30, lean=-4, nod=-4, L=arm(-18, 40, 82, 62), R=arm(-18, 40, 82, 62), lc='fist', rc='fist'), F('proud')),
    'oh': (stand(-1, yaw=30, lean=2, nod=4, look=-20, shrug=.03, L=arm(4, 9, 18, 10), R=arm(20, 30, 126, 40, 60), rc='spread'), F('nervous', 'press')),
    'high': (stand(-1, yaw=30, lean=-8, nod=-32, L=arm(4, 9, 18, 10), R=arm(4, 9, 18, 10)), F('nervous', 'oo'))}
_r = lambda ph, yaw: pose(folk.run(ph), yaw=yaw)
COP = lambda face, n=10: {
    **cycle('run', n, lambda ph: pose(folk.run(ph), yaw=78), face), **cycle('fear', n, lambda ph: pose(folk.run(ph), yaw=78, look=-40, twist=-14, nod=-10), F('terror')),
    'high': (stand(1, yaw=24, nod=-30, lean=-6), F('confused', 'oo')), 'stop': (stand(-1, yaw=40, nod=4, lean=8, L=arm(20, 8, 40, 14, 40), R=arm(20, 8, 44, 14, 40)), F('tired', 'gasp'))}
CHIEF = {
    **COP(F('angry')), **{f'shout{m}{i}': (pose(folk.run(i / 10), yaw=78, nod=-8, R=arm(96, 10, 24, 6, 20), rc='point'), F('angry', v)) for m, v in (('', 'grit'), ('A', 'scream')) for i in range(10)},
    'under': (S(yaw=88, lean=0, nod=-52, hips=.70, arms={'L': arm(150, 10, 70, 10, 40), 'R': arm(146, 10, 74, 10, 40)}, curl={'L': 'rest', 'R': 'rest'}, feet={'L': (.10, .02, 0), 'R': (-.10, .05, 0)}, toes={'L': -40, 'R': -44}), F('scared', 'press')),
    **each('give', S(yaw=88, lean=0, nod=-50, hips=.70, arms={'L': arm(150, 10, 70, 10, 40), 'R': arm(168, 6, 14, 10, 20)}, curl={'L': 'rest', 'R': 'point'}, feet={'L': (.10, .02, 0), 'R': (-.10, .05, 0)}, toes={'L': -40, 'R': -44}), F('panic'), .5),
    **each('halt', stand(1, yaw=60, lean=8, nod=-6, L=arm(-14, 34, 70, 60), R=arm(74, 8, 16, 0, 20), lc='fist', rc='spread'), F('angry'), .6)}
OFFICER = {**COP(F('scared', 'gasp')), **{f'say_{m}{i}': (pose(folk.run(i / 10), yaw=78, look=-34, nod=-4, R=arm(60 + 20 * (m == 'ah'), 20, 60, 0, 40), rc='point'), F('panic', m)) for m in company.TALK for i in range(10)}}
KNIT = lambda i, **q: seated(yaw=34, lean=8, nod=14, twist=-6, L=arm(36, 8, 86 + 8 * i, 30, 0), R=arm(36, 8, 94 - 8 * i, 30, 0), lc='pinch', rc='pinch', **q)
_kn = {'held': {'knit': ('LR', (0, -.04, -.76), -34, 0)}}
SEAT = .46                                                     # the bench
GRAN = {f'knit{i}': ({**KNIT(i, top=SEAT, tall=.90), **_kn}, F('calm')) for i in (0, 1)}
GIRL = {**{f'knit{i}': ({**KNIT(i, top=SEAT, floor=None, tall=.68), **_kn}, F('calm')) for i in (0, 1)}, 'look': ({**KNIT(0, top=SEAT, floor=None, tall=.68, look=20), **_kn, 'nod': -8}, F('confused')),
        'stand': (stand(1, yaw=14, nod=-26, L=arm(8, 8, 60, 30, 20), R=arm(8, 8, 60, 30, 20)), F('kind', 'smile')),
        **each('dear', stand(1, yaw=14, nod=-14, tilt=8, L=arm(10, 8, 70, 30, 20), R=arm(96, 14, 30, 0, 30), rc='point'), F('kind'), .7),
        'smile': (stand(1, yaw=14, nod=0, tilt=8, L=arm(10, 8, 70, 30, 20), R=arm(10, 8, 74, 30, 20)), F('kind', 'smile'))}
MASKED = lambda f: {**f, 'mask': 1.}
QUEUE = {'wait': (stand(1, yaw=72, nod=2), MASKED(F('calm'))), 'wait2': (stand(-1, yaw=60, look=-20, nod=4, L=arm(30, 10, 104, 40, 20), R=arm(26, 10, 100, 36, 20)), MASKED(F('calm'))), 'watch': (stand(1, yaw=34, nod=-18, lean=-3), MASKED(F('calm')))}
LINE = 'boss', 'lady', 'builder', 'grandpa', 'red', 'student', 'punk', 'examiner', 'baker', 'learner', 'nurse'      # in front of the bank
CASTING = {'you': (person('you'), YOU), 'chief': (person('chief'), CHIEF), 'cop': (person('cop'), OFFICER), 'cop2': (person('cop2'), COP(F('scared', 'gasp'))), 'cop3': (person('cop3'), COP(F('terror'))), 'cop4': (person('cop4'), COP(F('panic', 'grit'))), 'cop5': (person('cop5'), COP(F('shock', 'gasp'))), 'cop6': (person('cop6'), COP(F('scared', 'grit'))),
           'gran': (person('gran'), GRAN), 'girl': (person('girl'), GIRL), **{k: (person(k), dict(QUEUE)) for k in LINE}}
company.breathe(CASTING)
SEATED = {'gran': [(SEAT, 0., 34, ('knit0', 'knit1'))], 'girl': [(SEAT, None, 34, ('knit0', 'knit1', 'look'))]}
tall_of = lambda who: PEOPLE[who].get('body', {}).get('tall', 1.)
COPS = 'cop2', 'cop4', 'cop5', 'cop3', 'cop6', 'cop'
# the hours of the day: color and strength of the big lamp, where it stands (from the middle of the picture), the sky lamp, the air, the grade
HOURS = {
    'dusk': ((1, .60, .34), 760, (7.5, -4.6, 3.0), (.56, .66, 1), 560, (.085, .072, .112), ('1a1030', '7a5a72', 'ffcf9a', .15)),
    'night': ((.52, .68, 1), 330, (-6., -5.0, 7.0), (.34, .46, .95), 300, (.030, .040, .085), ('080e24', '34486e', 'dfe6c8', .20)),
    'dawn': ((1, .62, .56), 620, (-7.5, -4.6, 2.6), (.80, .72, .95), 560, (.110, .085, .105), ('2a1838', '8a6478', 'ffd8c0', .15)),
    'noon': ((1, .95, .84), 620, (3.0, -6.0, 9.0), (.72, .86, 1), 520, (.150, .170, .190), ('1c2c44', '6e8898', 'fff6dc', .16))}
STEP, SPEED, START = .90, 3.0, -8.0                            # the tower: a step every .9 seconds. You: metres a second, from where
ORDER = 'dusk', 'night', 'dawn', 'noon', 'dusk', 'night', 'noon', 'dusk', 'night'
RISE, ROPE = 6.3, -10.75                                       # how high it stands, where the rope hangs
HOME = -11.9, 4.3                                              # where the tower lives: behind LOST TIME


def day(k):
    """The sky at another hour."""
    s = Skin(760, 520, 3)
    v, u = s.y / 520, s.x / 760
    long = np.repeat(Skin(85, 520, 5).blotch(12, 6), 9, 1)[:, :760]
    if k == 'night':
        s.tone(np.clip(v * .95 + (s.blotch(80, 3) - .5) * .14, 0, 1), pal('0a1030', '101a44', '1a2a5c', '2c4474', '4a6488'), .8)
        s.glow[:] = .50
        r = np.random.default_rng(4)
        for _ in range(170):
            X, Y = r.integers(3, 757), int(420 * r.random())
            q = abs(s.x - X) + abs(s.y - Y) < (1 if r.random() < .8 else 2)
            s.c[q], s.glow[q] = pal('fff4d0', 'cfe4ff')[r.integers(2)], 1.4
        R = np.hypot(s.x - 420, s.y - 150)
        moon = (R < 30) & (np.hypot(s.x - 434, s.y - 142) > 26)
        s.c[moon], s.glow[moon] = pal('fff2c8')[0], 1.4
        return s
    if k == 'dawn':
        s.tone(np.clip(v * 1.0 + (s.blotch(90, 3) - .5) * .12 + (long - .5) * .22, 0, 1), pal('4a4a78', '7a5e88', 'b07488', 'dc9484', 'f4bc90', 'ffe0b0'), .8)
        s.glow[:] = .80
        return s
    s.tone(np.clip(v * 1.0 + (s.blotch(90, 3) - .5) * .08, 0, 1), pal('3a78a8', '5a98bc', '86b8cc', 'b4d4d4', 'e0e8d8'), .8)
    s.glow[:] = .80
    c = np.clip((s.blotch(44, 8) * .6 + long * .4 - .54) * 6, 0, 1) * np.clip(1.3 - v, 0, 1) > .45
    s.tone(np.clip(.75 + (s.blotch(18, 9) - .5) * .6, 0, 1), pal('c8d4d4', 'e4e8e0', 'fffdf2'), .5, c)
    return s


class Street(town.Town):
    """The street with a clock tower behind it. Later the tower is in the street."""
    air, mood = (.085, .072, .112), (1.4, 1.2, .54)
    wide, evening = 1.25, .60

    def more(self):
        super().more()
        self.cast = company.load(FILM, CASTING, P)

    def build(self):
        self.street()
        for o in bpy.data.objects:                                 # one clock tower is enough
            if o.name.startswith('church'):
                o.hide_render = True
        self.skies = {'dusk': self.sky_}
        for k in ('night', 'dawn', 'noon'):
            self.skies[k] = slab(f'sky_{k}', day(k), (0, 26.4, -4), .01, pixel=.055)
        self.tower = Tower(self)
        put = lambda n, s, x, y, z=0., thick=.05, turn=0.: slab(n, s, (x, y, z), thick, turn, pixel=P)
        put('please', sign_(), -8.75, 1.72, 0, .05)
        put('cart', self.cuts['cart'], -13.0, 1.85, 0, .4), put('bin', self.cuts['bin'], -11.55, 2.1, 0, .3), put('box', self.cuts['box'], -7.4, 2.2, 0, .2)
        put('today', town.aboard(['TIME IS', 'MONEY.', 'BOTH SOLD', 'OUT'], '1c1a3a', gold=(1,), w=78), -12.25, 1.62)
        self.rope = [Line('rope', company.rope(3.), .02) for _ in range(2)]
        # --- winter, but only here
        q = Skin(N(4.6), N(4.8), 5)
        a, b = abs(q.x - q.w / 2) / (q.w / 2), q.y / q.h
        q.a = (a + .16 * (q.blotch(14, 3) - .5) + .10 * (q.blotch(5, 4) - .5) < .90) & (abs(b - .5) < .47)
        q.tone(np.clip(.74 + (q.blotch(16, 6) - .5) * .5, 0, 1), pal('5c6e94', '7a8cae', '98a8c2', 'b4c2d4'), .35)
        self.snow = slab('snow', q, (4.9, -2.7, .006), .014, pixel=P)
        self.snow.rotation_euler = (math.radians(-90), 0, 0)
        self.caps = []
        for X, y, z, w in ((4.9, 2.36, 2.02, 3.4), (5.02, 2.05, .80, .5), (3.65, 1.30, 2.12, .5), (6.55, 1.66, .98, .9)):
            c = Skin(N(w), 14, 3)
            c.a = c.y > 4 + 3 * np.sin(c.x * .11) + 3 * np.sin(c.x * .31) + 9 * np.clip(abs(c.x - c.w / 2) / (c.w / 2) - .85, 0, 1) * 6
            c.tone(np.clip(1 - c.y / 20, 0, 1), pal('6c7ea4', '9cacc8', 'c0ccdc'), .3)
            self.caps.append(put('cap', c, X, y, z, .25))
        self.flakes, self.flake = Bits('flakes', 320, (.95, .97, 1), .5), np.random.default_rng(5).random((320, 5))
        # --- people
        self.who = {k: Actor(self, k, self.cast[k], pixel=P) for k in ('you', 'chief', 'cop', 'gran', 'girl')}
        self.cops = company.many(self, self.cast, COPS, 50)
        self.line = company.many(self, self.cast, LINE, 11)
        self.rims(warm=(1, .74, .46), cold=(.58, .72, 1), face=92, tone=(1, .92, .84))
        self.lamp('spot', (0, -5, 7), (0, 1, 7), 1.8, 0, (1, .86, .66))      # on its face
        self.grit = self.scraps('grit', 60, (.74, .66, .58), (0, 0, 0), (.10, .05, .16), ((.10, .05, .2), (0, 0, -.2)), big=2, g=2.0, drag=.6)
        self.dust = [self.scraps(f'dust{i}', 70, (.66, .58, .52), (0, 0, .05), (.5, .2, .03), ((1.5, .4, .5), (0, -.2, .9)), big=3, g=1.5, drag=2.2, seed=3 + i) for i in range(2)]
        self.paper = self.scraps('paper', 34, (.92, .90, .84), (0, 0, .4), (1.2, .4, .3), ((.8, .3, .5), (1.2, 0, 1.0)), big=5, g=.5, drag=1.6, seed=8)
        self.flash = company.halo(self, 0, 0, 0, 5, .0001, (1, .84, .50))

    def hour(self, k, x):
        """What time it is. Everything knows it at once."""
        for n, o in self.skies.items():
            o.hide_render = n != k
            o.location.x, o.scale = x, (self.wide, 1, self.wide)
        c, e, at, sc, se, air, grade = HOURS[k]
        sun, sky = self.lamps['sun'][0], self.lamps['sky'][0]
        sun.data.color, sun.data.energy, sun.location = c, e, (x + at[0], at[1], at[2])
        aim(sun, (x, 1.0, .9))
        sky.data.color, sky.data.energy = sc, se
        self.s.world.color, self.colors = air, grade
        for n, (o, e) in self.lamps.items():
            if n.startswith(('shop', 'post')):
                o.data.energy = e * dict(dusk=1, night=1.7, dawn=.7, noon=.15)[k]
        self.ray.hide_render = k not in ('dusk',)

    def base(self, t, x, k='dusk', scare=None, wide=1.25):
        self.wide = wide
        for a in (*self.who.values(), *self.cops, *self.line):
            a.hide()
        for o in (*self.beacons[1::2], self.flash):
            o.hide_render = True
        for f in (self.grit, *self.dust, self.paper):
            f(0)
        for q in self.rope:
            q.hide()
        self.view(x)
        self.life(t, scare, at=(x + .8, .75))
        self.hour(k, x)
        self.lamps['spot'][0].data.energy = 0
        self.tower.hide()
        for i, a in enumerate(self.line):                          # still waiting for their turn
            a.show(('wait', 'wait2', 'wait', 'wait')[i % 4] if not hasattr(self, 'watching') else 'watch', -5.9 + .52 * i, 0, 1.52 + .05 * (i % 2))
        self.who['gran'].show(f'knit{int(step(t) * 3) % 2}', 8.0, 0, 1.98)
        q, T_ = self.flake, pace.now(t)
        self.flakes.put(np.stack([2.75 + 4.3 * ((q[:, 0] + .03 * np.sin(T_ * 1.1 + 9 * q[:, 3])) % 1), -3.4 + 5.6 * q[:, 1], (q[:, 2] * 5.4 - T_ * (.55 + .4 * q[:, 3])) % 5.4], 1), *(2 * [P * (.6 + .9 * q[:, 4])]))

    def carry(self, pose, x, z=0., y=0., lean=0., left=False, tall=1.):
        """You with the golden hand in both arms. Its round end is down by your feet, its point high over your head."""
        self.who['you'].show(pose, x, z, y, left=left)
        g = self.tower.gold
        p = YOU[pose][0] if pose in YOU else YOU['hug'][0]
        (a, b), (c, d) = hand(p, 'L'), hand(p, 'R')
        k = -1 if left else 1
        g.hide_render = False
        r = math.radians(lean)
        X, Z = x + k * (a + c) / 2 + .02, z + (b + d) / 2
        low = 1.0                                                  # how far the round end is below the hands
        g.location, g.rotation_euler = (X - low * math.sin(r), y - .19, Z - low * math.cos(r)), (0, r, 0)

    def mob(self, t, xs, name='run', dy=0., rows=lambda i: (-1.15, .95, -.75, 1.30, -1.55)[i % 5]):
        """The police. xs: where each of them is. Only who is near the picture is drawn."""
        for i, (a, x) in enumerate(zip(self.cops, xs)):
            if x is not None:
                a.show(f'{name}{int(step(t) * 1.75 * 10 + i * 3.7) % 10}', x, 0, rows(i) + dy)

    # ---- 1 ----
    def thief(self, t):
        """It is longer than you are. It is gold. It was only screwed on."""
        self.base(t, -10.6, scare=1.15)
        z = max(5.2 - 5.0 * (t + .10) ** 1.35, 0)
        T_ = pace.now(t)
        self.tower.at(*HOME, 0, eyes=0, say=0, hour=100, limbs=False)
        sway = .05 * math.sin(T_ * 2.3) * (t > 1.1)
        self.rope[0].put(ROPE + sway, 1.70, .05, ROPE, 6.12), self.rope[1].put(ROPE, 2.0, 6.10, HOME[0] + .1, DIAL)
        h = step(t)
        if z > .02:
            self.carry('slide', ROPE + .22, max(5.2 - 5.0 * (h + .10) ** 1.35, 0) - .02, 1.45, lean=26)
        else:
            u = SM((h - 1.35) / .65)                               # two steps away from the wall
            p = DO['thief']['you'].at(t)
            self.carry(p, ROPE + .22 + .75 * u, 0, 1.45 - 1.30 * u, lean=26 - 6 * u)
        self.dust[0](t - 1.02, (ROPE + .2, 1.4, 0))
        away = 2.6 * max(AT['past'] - AT['thief'] - t, 0)               # they come running, and reach you just when the next shot begins
        xs = [-11.3 - .20 * i - .30 * (i % 3) - away for i in range(50)]
        self.mob(t, [x if x > -19 else None for x in xs])
        if -11.6 - away * .72 > -19:
            talk = said('stop') in ('ah', 'oo')
            self.who['chief'].show(f"shout{'A' if talk else ''}{int(h * 17.5) % 10}", -11.6 - away * .72, 0, .45)
        self.follow(ROPE + .5, .3)
        k, m = SM((t - .25) / 1.0), SM((t - 1.6) / .8)
        w = SM((t - 1.70) / 1.0)                                   # the camera turns wider, and you see who is shouting
        c = -10.35 - .30 * m - 1.02 * w
        self.look((c, -11.5 + 4.0 * k - .75 * w, 3.6 - 2.25 * k), (c, 1.4 - 1.2 * k, 4.2 - 3.0 * k + 1.85 * w), 34 + 12 * k - 14 * w, 5.6, focus=12.4 - 4.6 * k + .75 * w, shake=.004 + .03 * math.exp(-max(t - 1.02, 0) * 8) * (t > 1.0) + .006 * m, roll=.8 * math.sin(t * .9), t=t)

    # ---- 2 ----
    def past(self, t):
        """Left and right. You are only in their way."""
        self.base(t, -9.9)
        self.tower.at(*HOME, 0, eyes=0, limbs=False)
        h = step(t)
        x0 = ROPE + .97
        a = DO['past']
        self.carry(a['you'].at(t, said('who')), x0, 0, .15, lean=36)
        self.mob(t, [-10.9 - .20 * i - .30 * (i % 3) + 3.7 * t if i < 40 else None for i in range(50)], 'fear', rows=lambda i: (-1.15, .95, -.75, 1.30, -1.55)[i % 5] if i < 13 else (.72, 1.30, .95, 1.10, .60)[i % 5])      # the rest runs behind you, or nobody would see you ask
        c = -11.8 + 3.7 * t
        self.who['chief'].show(f'fear{int(h * 17.5) % 10}', c, 0, .72) if c < -5 else None
        o = -14.1 + 4.4 * max(t - 2.55, 0) - 1.9 * max(min(t, 4.1) - 3.05, 0)      # the last one is slower next to you
        if o > -14:
            m = said('notyou')
            self.who['cop'].show(f'say_{m}{int(h * 17.5) % 10}' if t < 4.6 else f'run{int(h * 17.5) % 10}', o, 0, -.55)
        self.paper(max(t - .4, 0) * .8, (x0, 0, 0))
        self.follow(x0, .2)
        k = SM((t - 1.0) / .8) * (1 - SM((t - 2.7) / .6))
        self.look((-9.75 + .1 * k, -6.9 + 1.0 * k, 1.30), (-9.72, .2, 1.10 + .06 * k), 46 + 4 * k, 4.6, focus=7.0 - 1.0 * k, shake=.010 * (1 - SM((t - 3.6) / .8)) + .002, roll=.5 * math.sin(t * 1.3), t=t)

    # ---- 3 ----
    def rise(self, t):
        """Nobody is left. Something trickles onto your shoulder."""
        self.base(t, -10.6, wide=2.2)
        h = step(t)
        x0 = ROPE + .97
        up = SM((t - 1.75) / 3.4)
        z = RISE * up
        a = DO['rise']
        T_ = pace.now(t)
        X, y0 = HOME
        shut = 0 if t < 1.5 else 1 if t < 2.7 else 2
        come = SM((t - 4.55) / .8)                                 # out over the roofs, higher than all of them
        y, z = y0 - 2.35 * come, z + .60 * come
        lift, over, fall = SM((t - 4.85) / .42), SM((t - 5.26) / .18), min(max((t - 5.45) / .32, 0), 1) ** 2      # one leg: up behind the houses, over the roof, down into the street
        fx, fz = X + 1.0 + 1.25 * lift, (7.0 * lift) * (1 - fall)
        self.tower.at(X, y, z, lean=-1.2 * math.sin(t * 1.1) * up + 5 * up, feet=((X - 1.0, 0), (fx, fz)), knees=(1, 1), eyes=shut, say=min(up * 1.5, 1) * dict(press=.05, ah=1., ee=.55, oo=.7).get(said('hand'), 0), hour=100,
                      ring=26 * math.sin(T_ * 5.2) * (said('hand') != 'press'), hands=((X - 2.1, z + 2.0), (X + 2.3 + .5 * up, z + 1.9 + 3.6 * SM((t - 3.4) / 1.4))), elbows=(-1, -1), palms=(0, 40 * SM((t - 3.4) / 1.4)), legs=(y0 + .34, y0 + .62 + (.10 - y0) * over))
        if lift == 0:                                              # the legs behind the houses are not seen from here
            for q in self.tower.legs:
                q['foot'].hide_render = True
        boom = t - 5.77
        self.dust[0](boom, (X + 2.4, .2, 0)), self.dust[1](boom, (X + 1.4, .3, 0))
        self.carry(a['you'].at(t), x0 + .9 * SM((h - 5.5) / .4), 0, .15, lean=36)
        self.grit(t - .55, (x0 - .14, .02, 2.75))
        self.lamps['spot'][0].location, self.lamps['spot'][0].data.energy = (X + 1.5, -3.5, z + 6.4), 420 * up
        aim(self.lamps['spot'][0], (X, y, z + DIAL))
        self.follow(x0, .2)
        k = SM((t - 1.9) / 2.6)                                    # slowly up, along all of it
        d = SM((t - 5.35) / .42)                                   # and down again with the foot
        self.look((-9.8 - 1.0 * k + .9 * d, -5.9 - 7.6 * k + 5.4 * d, 1.32 - .3 * k + .3 * d), (-9.8 - 1.9 * k + 1.6 * d, .2 + 3.0 * k - 2.4 * d, 1.22 + 9.2 * k - 8.5 * d), 48 - 17 * k + 13 * d, 6.5, focus=6.2 + 11 * k - 8 * d,
                  shake=.003 + .010 * up * (1 - d) + .06 * math.exp(-max(boom, 0) * 5) * (boom > 0), roll=.4 * math.sin(t * .8) - 3 * k * (1 - d), t=t)

    # ---- 4 ----
    def hours(self, t):
        """Every step is an hour, or six. It has a lot to catch up on."""
        x = START + SPEED * t
        n = int(math.floor(t / STEP + 1e-6))
        u = max((t - n * STEP) / STEP, 0)
        k = ORDER[n % len(ORDER)]
        for a in ('watching',):                                    # the queue at the bank looks, but nobody gives up a place
            if .5 < t < 2.9:
                self.watching = True
            elif hasattr(self, a):
                delattr(self, a)
        far = 3 <= n < 6
        self.base(t, x, k, wide=2.0 if far else 1.25)
        h = step(t)
        lands = lambda i: START + SPEED * i * STEP - 2.15 + .25 * (i % 2)
        here, there = lands(n), lands(n + 1)                       # the foot that stands, the foot that flies
        old = lands(n - 1)
        fly = SM(u / .96)
        a, b = (here, .02), (old + (there - old) * fly, .02 + 3.3 * math.sin(math.pi * min(u / .96, 1)) ** .8)
        feet = (a, b) if n % 2 == 0 else (b, a)
        if far:
            self.lamps['spot'][0].location, self.lamps['spot'][0].data.energy = (x - 5, -9, 11), dict(dusk=1500, night=420, dawn=1400, noon=1900)[k]
            aim(self.lamps['spot'][0], (x - 2.6, .6, 12))
        self.tower.at(x - 2.6 + .3 * math.sin(math.pi * u), .62, 6.35 + .22 * math.sin(math.pi * u), lean=9, feet=feet, knees=(1, 1), eyes=2)
        self.dust[n % 2](t - n * STEP + .02, (here + .3, .1, 0))
        self.carry(f'{"back" if (t % 2.2) > 1.25 else "run"}{int(h * 17.5) % 10}', x, 0, -.45, lean=24)
        self.mob(t, [x + 1.55 + .8 * i + .35 * math.sin(i * 2.4 + t) if i < (14 if far else 5) else None for i in range(50)], 'fear')
        if t >= 6 * STEP - .01:                                    # what is an hour to her
            self.who['gran'].hide()
            self.who['girl'].show(f'knit{int(h * 3) % 2}', 8.0, 0, 1.98)
        self.follow(x, -.4)
        hit = math.exp(-(t - n * STEP) * 7)
        if far:                                                    # and now all of it, and how small you are
            self.look((x - .6, -19.5, 2.0), (x - .9, .6, 9.0), 36, 6, focus=20, shake=.012 + .11 * hit, roll=1.2 * math.sin(t * 1.9), t=t)
        else:
            self.look((x + .35, -8.5, 1.55), (x + .10, .2, 1.62), 40, 6, focus=8.2, shake=.006 + .045 * hit, roll=1.6 * math.sin(t * 1.9), t=t)

    # ---- 5 ----
    def bench_(self, t):
        """It is a small bench."""
        self.base(t + 9, 8.0, 'noon')
        h = step(t)
        a = DO['bench_']
        self.who['gran'].hide()
        self.who['girl'].show(a['girl'].at(t), 8.22, 0, 1.98)
        self.who['chief'].show(a['chief'].at(t, said('back')), 7.02, .13, 1.90, roll=88)
        self.tower.at(3.2, .62, 6.35, feet=((3.0, 0), (5.83, .02 + 3.0 * max(1 - t / .28, 0))), eyes=2)
        self.tower.legs[1]['foot'].location.x = 6.05
        self.lamps['spot'][0].location, self.lamps['spot'][0].data.energy = (6.9, -1.6, .55), 46      # we want to see who that is
        aim(self.lamps['spot'][0], (7.5, 1.9, .30))
        self.dust[0](t - .27, (5.9, .2, 0))
        x = 3.6 + 3.3 * max(t - 1.25, 0)
        if t > 1.2:
            self.carry(f'back{int(h * 17.5) % 10}', x, 0, -.45, lean=24)
        self.follow(7.9, 1.6)
        k = SM(t / 1.4)
        self.look((7.50 + .1 * k, -4.0 + .6 * k, .92 - .08 * k), (7.50 + .1 * k, 1.9, .74), 38 + 3 * k, 4.4, focus=5.9 - .6 * k, shake=.004 + .05 * math.exp(-max(t - .28, 0) * 7) * (t > .27), roll=.6 * math.sin(t), t=t)

    # ---- 6 ----
    X0 = 13.0                                                      # where it bows down to you
    BOW = 35.

    def bow(self, t, k, eyes=2, say=0., gold=None, down=1., ring=0., other=None):
        """It bends down over the street and lays one hand on the ground, open."""
        X = self.X0
        T_ = pace.now(t)
        self.tower.at(X, 1.55, .10, lean=-self.BOW * k + .5 * math.sin(T_ * 1.2), feet=((X - 1.3, 0), (X + 1.5, 0)), knees=(1, -1), eyes=eyes, say=say, gold=gold, ring=ring, hour=100,
                      hands=((X - 7.9 + 2.0 * (1 - down), .55 + 5.0 * (1 - down)), other or (X + 2.4, 2.6)), elbows=(1, 1), palms=(74 * down, 0))
        return self.tower

    def climb(self, t):
        """There is only one way to give it back."""
        self.base(t + 14, 9.2, 'noon' if t < 5.02 else 'dusk', wide=1.8)
        self.who['gran'].hide(), self.who['girl'].show('look', 8.0, 0, 1.98)
        h = step(t)
        down = SM((t - .35) / .55)
        lift = SM((t - 4.35) / .5)
        q = self.bow(t, 1., gold=(180 + 12) if t >= 5.02 else None, down=down, eyes=2 if t < 5.02 else 1)
        gold = q.gold.location.copy(), q.gold.rotation_euler.copy()
        fore, elbow, sh = (self.X0 - 7.75, .42), None, q.world(-W_ / 2 - .10, SH)
        w = q.arms[0]
        elbow = (w['knee'].location.x, w['knee'].location.z + .36)
        dx, dz = q.world(0, DIAL)
        path = [(1.2, .0), (self.X0 - 8.3, .0), (self.X0 - 7.7, .52), (elbow[0], elbow[1] + .34), (sh[0], sh[1] + .36)]
        L = np.cumsum([0] + [math.dist(p, r) for p, r in zip(path, path[1:])])
        at = lambda s: (float(np.interp(s, L, [p[0] for p in path])), float(np.interp(s, L, [p[1] for p in path])))
        s = 1.2 + 3.15 * h if h < 1.0 else 4.35 + (L[-1] - 4.35) * (h - 1.0) / 3.1
        self.dust[0](t - .88, (self.X0 - 7.9, .3, 0))
        if t < 4.12:
            X, z = at(min(s, L[-1]))
            p = f'how{int(h * 17.5) % 10}' if t < 1.15 else f'run{int(h * 19) % 10}'
            self.carry(p, X, z, .62 if s > 4.6 else .3, lean=20)
        else:
            u = min((h - 4.12) / .86, 1)                           # the jump
            X, z = sh[0] + (dx - .28 - sh[0]) * u, sh[1] + .36 + (dz - 1.55 - sh[1] - .36) * u + 1.15 * math.sin(math.pi * u)
            if t < 5.02:
                self.carry('jump', X, z, .75, lean=10 - 170 * SM((u - .25) / .7))
            else:
                self.who['you'].show('push', dx - .28, dz - 1.55, 1.18)
                q.gold.location, q.gold.rotation_euler = gold
        c = t - 5.02
        if c > 0:
            self.flash.hide_render, self.flash.location = False, (dx, 1.1, dz)
            power(self.flash, 1.6 * math.exp(-c * 6))
        self.lamps['spot'][0].location, self.lamps['spot'][0].data.energy = (dx - 1.5, -4.5, dz + 1.5), 90
        aim(self.lamps['spot'][0], (dx, 1.5, dz))
        self.follow(X if t < 5.02 else dx, .4, max(z - .5, 0) if t < 5.02 else dz - 1.5)
        k = SM((t - 1.0) / 2.6)
        n = SM((t - 3.9) / .9)
        cx = (1.2 + 3.15 * min(t, 1.0)) + .75
        cx = cx + (8.1 - cx) * SM((t - .8) / 2.0)
        self.look((cx, -7.0 - 5.2 * k + 3.8 * n, 1.5 + 2.4 * k + 1.6 * n), (cx + .1, .8, 1.35 + 2.65 * k + 1.9 * n), 46 - 7 * k + 4 * n, 6, focus=7.4 + 5.0 * k - 3.6 * n, shake=.005 + .05 * math.exp(-max(t - .88, 0) * 7) * (t > .87) + .03 * math.exp(-max(c, 0) * 9) * (c > 0), roll=1.2 * math.sin(t * 1.1), t=t)

    # ---- 7 ----
    def thanks(self, t):
        """For the first time in eighty years nothing ticks."""
        self.base(t + 20, 9.4, 'dusk', wide=1.8)
        up = SM(t / 1.3)
        say_ = dict(press=.06, ah=1., ee=.55, oo=.7)[said('thanks')]
        T_ = pace.now(t)
        k = 1 - .62 * up
        pal_ = (self.X0 - 3.95, 6.05 + .05 * math.sin(T_ * 1.4))
        q = self.tower
        q.at(self.X0, 1.55, .10, lean=-self.BOW * k, feet=((self.X0 - 1.3, 0), (self.X0 + 1.5, 0)), knees=(1, -1), eyes=1 if t < 1.0 else 3 if t > 3.3 else 2, say=say_, gold=192, ring=22 * math.sin(T_ * 4.6) * (say_ > .1), hour=100,
             hands=((self.X0 - 7.9 + 3.95 * up, .55 + (pal_[1] - .55) * up), (self.X0 + 2.4, 2.6)), elbows=(1, 1), palms=((74, 93, up), 0))
        w = q.arms[0]['foot'].location
        dx, dz = q.world(0, DIAL)
        off, on = .62, 1.04                                        # he lets go, and lands on its palm
        from_, to_ = (dx - .28, dz - 1.55 - .1 * min(t, off), 1.18), (w.x - .50, w.z + .03, .80)
        if t < off:
            self.who['you'].show('push', *from_)
        elif t < on:
            u = (step(t) - off) / (on - off)
            u = min(max(u, 0), 1)
            x, z, y = (a + (b - a) * u for a, b in zip(from_, to_))
            self.who['you'].show('jump', x, z + 1.5 * u * (1 - u), y, left=True, roll=8 * u)
        else:
            self.who['you'].show(DO['thanks']['you'].at(t), *to_)
        self.lamps['spot'][0].location, self.lamps['spot'][0].data.energy = (dx - 2.4, -5.5, dz + .6), 170
        aim(self.lamps['spot'][0], (dx, 1.5, dz - .4))
        self.follow(w.x, .8, w.z - .2)
        c = SM(t / 1.6)
        self.look((9.6 + .1 * c, -9.0 + .3 * c, 6.2 + .3 * c), (9.72 + .1 * c, 1.2, 6.75 + .35 * c), 41 + 2 * SM((t - 1.6) / 3), 6, focus=9.6, shake=.002, roll=.5 * math.sin(t * .6), t=t)

    # ---- 8 ----
    def dear(self, t):
        """She is eight now, and she still sees everything."""
        self.base(t + 26, 9.2, 'dusk', wide=1.8)
        self.who['gran'].hide()
        a = DO['dear']
        h = step(t)
        turn = 192 - 6 * max(math.floor((t - 3.55) / .62 + 1), 0) * (t > 3.55)      # the wrong way round
        q = self.tower
        q.at(self.X0 - 1.3, 2.0, .10, lean=-5, feet=((self.X0 - 2.6, 0), (self.X0 + .2, 0)), knees=(1, -1), eyes=3 if t < 3.4 else 2, gold=turn, hour=100 - .5 * (192 - turn), hands=((self.X0 - 4.6, 1.9), (self.X0 + 1.3, 1.9)), elbows=(1, -1))
        self.who['girl'].show(a['girl'].at(t, said('dear')), 8.95, 0, -.10)
        self.who['you'].show(a['you'].at(t), 10.02, 0, .22, left=True)
        self.who['chief'].show(a['chief'].at(t), 7.95, 0, .40)
        for i, (x, y) in enumerate(((7.35, .95), (8.40, 1.10), (9.35, 1.05), (10.75, .75), (11.35, 1.0), (6.75, .55), (10.2, 1.3), (7.9, 1.4))):
            self.cops[i].show('stop' if t < 2.95 + .06 * i else 'high', x, 0, y, left=x > 9.4)
        dx, dz = q.world(0, DIAL)
        self.lamps['spot'][0].location, self.lamps['spot'][0].data.energy = (dx - 2.4, -5.5, dz + .6), 170
        aim(self.lamps['spot'][0], (dx, 1.5, dz - .4))
        self.follow(8.95, -.1)
        k = SM((t - 3.15) / 1.7)                                   # everybody looks up, and so do we
        n = SM(t / 1.0) * (1 - k)
        self.look((9.25 + .9 * k, -6.4 + .5 * n - 2.2 * k, 1.22 + 1.0 * k), (9.22 + 1.5 * k, .3 + 1.5 * k, 1.02 + 6.3 * k), 47 - 3 * k, 5, focus=6.6 + 4.4 * k, shake=.003, roll=.5 * math.sin(t * .8), t=t)

    # ---- 9 ----
    def undo(self, t):
        """Everything runs backwards: the snow, fifty police, and you."""
        cut = ((0, .62), (.62, 1.72), (1.72, 2.72), (2.72, 3.72), (3.72, 9))
        i = next(i for i, (a, b) in enumerate(cut) if t < b)
        u = t - cut[i][0]
        if i == 0:
            self.dear(5.9 - .9 * u)
            self.who['chief'].show(DO['undo']['chief'].at(t, said('stop2')), 7.95, 0, .40)
            self.look((8.35, -4.6, 1.25), (8.25, .3, 1.16), 47, 4, focus=5, shake=.012, roll=-1.5, t=t)
        elif i == 1:
            self.hours(6.6 - 4.2 * u)
        elif i == 2:
            self.rise(5.0 - 4.2 * u)
        elif i == 3:
            self.past(3.4 - 3.2 * u)
        else:
            self.thief(max(1.95 - 1.42 * u, 0))


def aim(o, to):
    from mathutils import Vector as V
    o.rotation_euler = (V(to) - o.location).to_track_quat('-Z', 'Y').to_euler()


def power(o, v):
    from stage import power as p
    p(o, v)


# ---------- who does what, and when ----------
who = lambda k, *w: Act(CASTING[k][1], *w)
DO = {
    'thief': dict(you=who('you', (0, 'drop'), (1.35, 'hug', 4), (2.95, 'shut', 4))),
    'past': dict(you=who('you', (0, 'shut'), (.95, 'peek', 4), (1.30, 'who_', 4), (2.85, 'left', 4), (3.45, 'hug', 4))),
    'rise': dict(you=who('you', (0, 'hug'), (.85, 'dust', 5), (2.1, 'slow', 6), (3.0, 'up', 6))),
    'bench_': dict(chief=who('chief', (0, 'under'), (.45, 'give_', 3), (1.55, 'under', 4)), girl=who('girl', (0, 'knit0'), (.34, 'knit1', 3), (.75, 'look', 4), (1.7, 'knit0', 5))),
    'thanks': dict(you=who('you', (0, 'sit'), (3.4, 'sit'))),
    'dear': dict(girl=who('girl', (0, 'stand'), (.40, 'dear_', 5), (2.75, 'smile', 5)), you=who('you', (0, 'proud'), (2.75, 'oh', 4), (3.15, 'high', 5)), chief=who('chief', (0, 'stop'), (3.0, 'high', 4), (5.2, 'halt_', 4))),
    'undo': dict(chief=who('chief', (0, 'halt_')))}

T, SHOTS = [0], []
for _long, _place, _what in ((4.3, Street, 'thief'), (4.7, Street, 'past'), (6.4, Street, 'rise'), (7.2, Street, 'hours'), (2.3, Street, 'bench_'), (5.9, Street, 'climb'), (4.8, Street, 'thanks'), (5.6, Street, 'dear'), (5.5, Street, 'undo')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), _place, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])
SHOTS = PACE.shots(SHOTS)

say = lambda shot, t, *a, **k: voice.say(AT[shot] + t, *a, **k)
LINES = PACE.lines([
    say('thief', 1.80, 'stop', 'STOP!', .20, 'near', db=1),
    say('past', 1.25, 'who', 'STOP WHO?', .20, 'near'),
    say('past', 2.95, 'notyou', 'NOT YOU!|RUN!', .20, 'near', db=1),
    say('rise', 2.05, 'hand', 'MY HAND.', .20, 'near', db=2),
    say('bench_', .45, 'back', 'GIVE IT BACK!', .20, 'near'),
    say('climb', .12, 'how', 'HOW?', .20, 'near', db=2),
    say('thanks', 1.25, 'thanks', 'THANK YOU.', .20, 'near', db=1),
    say('dear', .45, 'backwards', "IT'S ON|BACKWARDS, DEAR.", .20, 'near', db=1),
    say('undo', .02, 'stop2', 'STOP!', .20, 'near', db=1)])
NAMES = {q['name']: i for i, q in enumerate(LINES)}
NAMES['dear'] = NAMES['backwards']
ROOMS = {'Street': 'street'}


def cues():
    """Every sound and the moment it belongs to."""
    from soundtrack import bed, cue
    at = lambda shot, t, name, *a, **k: cue(AT[shot] + t, name, *a, **k)
    many = lambda shot, t, db=0., **k: at(shot, t, f'run_{int(t * 9) % 8 + 1}', 'foley', db, cut=.28, with_=[cue(.05, f'run_{int(t * 7) % 8 + 1}', 'foley', db - 1, pan=.4, cut=.28), cue(.11, f'run_{int(t * 5) % 8 + 1}', 'foley', db - 2, pan=-.4, cut=.28)], label='fifty police', **k)
    boom = lambda shot, t, db=0., **k: at(shot, t, 'e_boom', 'hit', db, cut=.9, fade_out=.4, with_=[cue(.01, f'slam_{int(t * 3) % 4 + 1}', 'hit', db - 4)], label='a step of the tower', **k)
    out = [bed(AT['thief'], AT['rise'], 'town', -46), bed(AT['rise'], AT['hours'], 'e_wind', -44), bed(AT['hours'], AT['thanks'], 'e_wind', -40), bed(AT['thanks'], AT['undo'], 'town', -52), bed(AT['undo'], T[-1], 'e_wind', -40)]
    out += [at('thief', .05, 'e_slide', 'foley', -4, cut=.95, label='down the rope'), at('thief', 1.03, 'body_2', 'hit', -1, label='you land'), at('thief', 1.22, 'flap_1', 'foley', -7, cut=.6, label='pigeons')] + [many('thief', 2.35 + .33 * i, -11 + 1.5 * i) for i in range(6)]
    out += [many('past', .08 + .33 * i, -2 - .9 * i) for i in range(11)] + [at('past', .55, 'whoosh_1', 'whoosh', -6, label='past you'), at('past', 1.0, 'whoosh_3', 'whoosh', -8, label='past you')]
    out += [at('rise', .62, 'gravel_2', 'foley', -9, cut=.5, label='dust on your shoulder'), at('rise', 1.62, 'e_creak', 'foley', -4, cut=1.2, label='stone moves'), at('rise', 5.05, 'whoosh_2', 'whoosh', -3, label='a leg over the roof'), boom('rise', 5.78, 3)]
    out += [boom('hours', STEP * i + .01, 1 - (i % 2)) for i in range(8)] + [at('hours', STEP * i + .06, 'tick_1' if i % 2 else 'tick_2', 'foley', -3, label='an hour') for i in range(1, 8)] + [many('hours', .45 + .9 * i, -11) for i in range(7)]
    out += [boom('bench_', .28, 0), many('bench_', 1.5, -9), many('bench_', 1.9, -9)]
    out += [at('climb', .88, 'slam_2', 'hit', 0, cut=.8, label='its hand on the street')] + [at('climb', 1.15 + .29 * i, f'gravel_{i % 4 + 1}', 'foley', -6, cut=.25, label='steps on stone') for i in range(10)] + [at('climb', 4.20, 'whoosh_4', 'whoosh', -2, label='you jump'), at('climb', 5.02, 'latch_1', 'hit', 3, with_=[cue(.01, 'e_vault', 'hit', -6, cut=.6)], label='click')]
    out += [at('thanks', .35, 'e_creak', 'foley', -9, cut=1.0, label='stone moves'), at('thanks', 1.25, 'toll_1', 'hit', -9, cut=2.2, fade_out=.8, label='its bell'), at('thanks', 4.0, 'bell_1', 'foley', -12, cut=.6, label='bell')]
    out += [at('dear', 3.58 + .62 * i, 'tick_1' if i % 2 else 'tick_2', 'foley', -1, label='the wrong way round') for i in range(4)]
    out += [at('undo', .66, 'whoosh_2', 'whoosh', 0, label='backwards'), at('undo', 1.74, 'whoosh_4', 'whoosh', -1, label='backwards'), at('undo', 2.74, 'whoosh_1', 'whoosh', -1, label='backwards'), at('undo', 3.74, 'whoosh_3', 'whoosh', -1, label='backwards'), at('undo', 4.15, 'e_slide', 'foley', -5, cut=.8, label='up the rope')]
    # what else you would hear if you stood there
    out += [bed(AT['past'], AT['rise'], 'town', -46), bed(AT['bench_'], AT['thanks'], 'town', -50), bed(AT['dear'], AT['undo'], 'e_wind', -50), at('thief', .55, 'coin_1', 'hit', -7, pitch=-5, label='gold on stone'), at('thief', 2.0, 'breaker_1', 'foley', -13, label='an alarm'), at('past', .05, 'siren_1', 'vehicle', -16, cut=1.4, fade_out=.4, pan=-.5, label='one of them has a siren'),
            at('past', 3.0, 'whoosh_4', 'whoosh', -6, label='the last one'), at('past', 3.9, 'sigh_1', 'voice', -10, label='you breathe out'), at('rise', 1.1, 'gravel_3', 'foley', -9, label='it trickles'), at('rise', 3.2, 'gulp_1', 'voice', -13, cut=.5, label='you do not turn round'), at('rise', 4.3, 'e_creak', 'foley', -8, pitch=-7, cut=.9, fade_out=.2, label='it bends down'),
            at('hours', 2.45, 'screams_1', 'voice', -13, pan=-.4, label='people at the windows'), at('hours', 4.2, 'dog_1', 'voice', -14, pan=.5, label='a dog'), at('bench_', .85, 'body_3', 'foley', -8, label='under the bench'), at('climb', .25, 'pant_1', 'voice', -12, cut=1.2, fade_out=.3, label='you'), at('climb', 2.3, 'e_wind', 'foley', -15, cut=1.6, fade_in=.3, fade_out=.5, label='high up'),
            at('thanks', .85, 'latch_2', 'foley', -5, label='the hand is back'), at('thanks', 1.04, 'cloth_1', 'foley', -4, label='you land on its palm'), at('thanks', 2.6, 'flap_2', 'foley', -9, pan=.4, label='pigeons'), at('dear', 1.2, 'laugh_1', 'voice', -16, cut=1., fade_out=.3, label='people in the square'), at('dear', 2.6, 'cloth_1', 'foley', -10, label='she looks'), at('undo', 2.2, 'run_3', 'foley', -9, label='backwards'), at('undo', 3.2, 'run_6', 'foley', -9, label='backwards'), at('undo', 4.9, 'run_2', 'foley', -8, label='he runs')]
    return PACE.cues(out)


def music():
    """Fifty police and a guitar. When everything runs backwards, so does the music."""
    from music import tune
    s = lambda shot, t: AT[shot] + t
    return [tune(.02, s('past', 3.7), 'punk', 1, fade=(.02, .9)), tune(s('past', 3.6), s('rise', 1.4), 'punk', -4, at=8.0, how='far', fade=(.4, 1.6)), tune(s('rise', 2.9), s('rise', 5.70), 'evil', -5, end='cut', fade=(1.8, .1), room='street'),
            tune(s('hours', .02), s('bench_', .24), 'evil', 1, at=2.8, end='cut', room='street'), tune(s('climb', .1), s('climb', 5.75), 'machine', -1, fade=(.1, .7)), tune(s('thanks', 1.1), s('dear', 3.5), 'four', -1, fade=(.8, .5)), tune(s('undo', .02), T[-1], 'punk', 1, at=2, backwards=True, end='cut', fade=(.3, .1))]
