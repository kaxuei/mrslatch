"""You're already home. The street, the window, then the dead end, the one who saves you, the key, the car. The first 9.6 seconds come from tests/looks/street.py."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/tests/looks']
import bpy
import numpy as np
from mathutils import Matrix, Vector as V

import cutouts
import folk
from home import CROWN, crown, kin, KIN
from pixel import TX, Skin, pal, slab
from stage import GREY, N, P, SM, Actor, Stage, cloud, planks, power, shine, slash, stones
from street import Street, ground, town

A = np.array
SHOCK, MAD, SAD = dict(eye='wide', brow='worry', mouth='oh'), dict(eye='open', brow='cross', mouth='press'), dict(eye='open', brow='worry', mouth='smile')
ONE = lambda **q: q
POSES = {
    **{f'run{i}': (dict(yaw=-90, **folk.run(i / 8)), SHOCK) for i in range(8)},
    'skid': (ONE(yaw=-90, lean=-24, nod=16, hips=.52, hands={'L': (.30, -.34, 1.02), 'R': (-.30, .22, 1.0)}, curl={'L': .1, 'R': .1}, feet={'L': (.08, -.44, 0), 'R': (-.08, -.16, 0)}, toes={'L': 22}), SHOCK),
    'wall': (ONE(yaw=-104, lean=10, nod=-14, look=-8, hands={'L': (.17, -.38, 1.16), 'R': (-.15, -.38, 1.22)}, points={'L': (0, -.1, 1), 'R': (0, -.1, 1)}, palms={'L': (0, -1, 0), 'R': (0, -1, 0)}, curl={'L': .1, 'R': .1}, feet={'L': (.08, -.10, 0), 'R': (-.08, .14, 0)}), SHOCK),
    'back': (ONE(yaw=74, lean=-8, look=6, hips=.66, hands={'L': (.24, .12, .74), 'R': (-.24, .12, .74)}, curl={'L': .1, 'R': .1}, feet={'L': (.08, -.12, 0), 'R': (-.08, -.04, 0)}), SHOCK),
    'cower': (ONE(yaw=62, lean=20, nod=10, hips=.36, hands={'L': (.10, -.30, 1.02), 'R': (-.10, -.32, .98)}, points={'L': (-.3, .1, 1), 'R': (.3, .1, 1)}, palms={'L': (0, -1, 0), 'R': (0, -1, 0)}, curl={'L': .15, 'R': .15}, feet={'L': (.12, -.12, 0), 'R': (-.12, -.02, 0)}), dict(eye='shut', brow='worry', mouth='oh')),
    'peek': (ONE(yaw=66, lean=8, hips=.46, hands={'L': (.16, -.24, .74), 'R': (-.16, -.24, .70)}, feet={'L': (.12, -.12, 0), 'R': (-.12, -.02, 0)}), SHOCK),
    'jump': (ONE(yaw=78, lean=14, nod=-6, hips=.72, hands={'L': (.32, -.24, 1.40), 'R': (-.32, -.12, 1.44)}, elbows={'L': (1, 0, .2), 'R': (-1, 0, .2)}, curl={'L': .8, 'R': .8}, feet={'L': (.10, -.26, .34), 'R': (-.10, .20, .24)}, toes={'L': 10, 'R': -40}), MAD),
    'land': (ONE(yaw=70, lean=38, nod=-22, hips=.34, hands={'L': (.24, -.40, .20), 'R': (-.42, .14, .78)}, curl={'L': .2, 'R': .8}, feet={'L': (.16, -.18, 0), 'R': (-.14, .14, 0)}), MAD),
    'wind': (ONE(yaw=80, lean=8, twist=-42, look=34, hips=.58, hands={'L': (-.16, .10, 1.06), 'R': (-.34, .18, 1.10)}, curl={'L': .9, 'R': .9}, feet={'L': (.10, -.26, 0), 'R': (-.10, .22, 0)}), MAD),
    'swing': (ONE(yaw=80, lean=22, twist=38, look=-26, nod=-8, hips=.54, hands={'L': (.22, -.42, .98), 'R': (.06, -.46, .94)}, curl={'L': .9, 'R': .9}, feet={'L': (.10, -.36, 0), 'R': (-.10, .28, 0)}, toes={'R': -34}), MAD),
    'tuck': (ONE(at=(-.10, 0, 0), yaw=84, lean=-10, nod=6, hips=.70, hands={'L': (.24, -.30, 1.12), 'R': (-.18, -.24, 1.14)}, curl={'L': .9, 'R': .9}, feet={'L': (.05, -.26, .50), 'R': (-.06, .06, 0)}, toes={'L': 14}), MAD),
    'kick': (ONE(at=(-.22, 0, 0), yaw=86, lean=-30, nod=24, hips=.72, hands={'L': (.34, .18, .98), 'R': (-.22, -.22, 1.10)}, elbows={'L': (.7, .7, -.2)}, curl={'L': .9, 'R': .9}, feet={'L': (.04, -.72, .90), 'R': (-.06, .10, 0)}, toes={'L': 74, 'R': -14}), MAD),
    'proud': (ONE(yaw=78, lean=4, look=-10, hands={'L': (.26, -.05, .74), 'R': (-.26, -.02, .74)}, curl={'L': .8, 'R': .8}, feet={'L': (.12, -.10, 0), 'R': (-.12, .08, 0)}), MAD)}
BRICK = pal('160f1c', '2c1a2a', '4a2733', '6e3a3c', '94554a')


def bricks(w, h, seed=1, colors=BRICK, dark=.45):
    s = Skin(w, h, seed)
    row = s.y // 7
    x = s.x + (row % 2) * 9
    k = np.random.default_rng(seed).random((h // 7 + 2, w // 18 + 3))[row, x // 18]
    gap = (s.y % 7 == 6) | (x % 18 == 17)
    v = .34 + k * .34 + (s.blotch(24, seed) - .5) * .34 + (s.blotch(4, seed + 1) - .5) * .2 + .14 * (s.y % 7 == 0) - .42 * gap - dark * np.clip((s.y / h - .80) / .2, 0, 1)
    s.tone(np.clip(v, 0, 1), colors, .4)
    s.up = np.where(gap, 0, .55 + k * .45)
    moss = (s.blotch(15, seed + 5) + .45 * (s.y / h) > 1.02)
    m = Skin(w, h, 3).tone(np.clip(v + .1, 0, 1), pal('0d1f1c', '1a3a30', '2f5f45'), .4)
    s.c[moss] = m.c[moss]
    s.rough[:] = .42
    return s


def poster(seed, c):
    s = Skin(34, 46, seed)
    s.tone(np.clip(.6 + (s.blotch(6, seed) - .5) * .4, 0, 1), pal(*c), .4)
    s.c[(np.hypot(s.x - 17, s.y - 17) < 9)] = pal(c[0])[0]
    for y, w in ((32, 24), (36, 18), (40, 21)):
        s.c[(abs(s.y - y) < 1.2) & (abs(s.x - 17) < w / 2)] = pal(c[0])[0]
    s.a = ~((s.x + s.y > 62 + s.blotch(4, seed) * 14) | (s.y < 1 + (s.x % 7 == 0)))
    return s


def letters(rows, ink, paper, pad=6, big=1):
    """A real piece of paper with pixel writing on it."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(f'{HERE}/fonts/PixelifySans-Medium.ttf', 12 * big)
    w = max(int(f.getlength(r)) for r in rows) + pad * 2
    im = Image.new('1', (w, len(rows) * 13 * big + pad * 2))
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    for i, r in enumerate(rows):
        d.text((pad + (w - pad * 2 - f.getlength(r)) // 2, pad + i * 13 * big - 2), r, 1, f)
    s = Skin(w, im.height, 4)
    s.tone(np.clip(.62 + (s.blotch(7, 2) - .5) * .5, 0, 1), paper, .3)
    q = A(im)
    s.c[q], s.up[q] = ink, 0
    return s


class Side(Stage):
    """The dead end, seen from the side."""
    def more(self):
        self.pics = cutouts.sprites('home2', lambda: folk.Person('you'), POSES, P)
        self.kin = {'mum': kin('mum', 6, 0, eye='open'), 'dad': kin('dad', 0, 0, True, eye='open'), 'gran': kin('gran', -6, 0, eye='open')}
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.things = {'bin': c('metal_trash_can', size=.82), 'bag': c('trashbag', size=.46), 'box': c('wooden_crate_01', wide=.62, turn=8), 'crate': c('plastic_crate_02', wide=.46), 'air': c('exterior_aircon_unit', wide=.80), 'power': c('power_box_01', size=.52), 'card': c('cardboard_box_01', wide=.5, turn=12)}

    def build(self):
        s = self.s
        slab('wall', bricks(N(7.4), N(4.6), 1), (1.9, 1.1, 0), .05, pixel=P)
        slab('end', bricks(N(2.4), N(4.6), 2), (-1.62, 0, 0), .34, turn=90, pixel=P)
        slab('cap', bricks(N(.36), N(4.6), 3), (-1.80, -1.205, 0), .02, pixel=P)
        slab('top', planks(N(7.6), N(.10), GREY, 60, 4, wear=.3), (1.9, 1.02, 4.58), .2, pixel=P)
        g = slab('ground', ground(N(9), N(6.4)), (1.6, -4.4, -.02), .02, pixel=P, tile=.004)
        g.rotation_euler = (math.radians(-90), 0, 0)
        for k, x, y, z in (('air', 1.35, .96, 2.35), ('power', .36, 1.02, 1.30), ('bin', 1.62, .70, 0), ('bag', 2.08, .60, 0), ('box', -1.10, .74, 0), ('crate', -1.16, .72, .60), ('card', 2.62, .68, 0), ('bag', -.62, .86, 0)):
            slab(k, self.things[k], (x, y, z), .05, pixel=P)
        for x, z, q in ((.92, 1.36, ('2a1b2c', 'b9a88a', 'd8caa8', 'efe6cc')), (2.20, 1.28, ('1e2a3c', '8f3a34', 'b9544a', 'd98a70'))):
            slab('poster', poster(int(x * 9), q), (x, 1.085, z), .006, pixel=P)
        pipe = planks(N(.09), N(4.5), GREY, 70, 14, wear=.45, along=True)
        slab('pipe', pipe, (-.18, 1.02, 0), .07, pixel=P)
        slab('pipe2', pipe, (3.0, 1.02, 0), .07, pixel=P)
        plate = Skin(N(.34), N(.07), 3)
        plate.tone(.5 + 0 * plate.x, GREY, .4)
        slab('shade', plate, (.55, .80, 2.62), .26, pixel=P)
        self.lamp('lamp', (.55, .74, 2.52), None, .05, 30, (1, .64, .30))
        self.lamp('wash', (.2, -1.2, 3.4), (-.2, 1.0, 1.2), 1.2, 34, (1, .72, .46))
        self.lamp('moon', (-3, -3.6, 5.2), (.4, .6, 1.2), 1.6, 330, (.46, .62, 1))
        self.lamp('street', (5.4, -.6, 2.0), (-1, .6, 1.2), .9, 210, (.50, .66, 1))
        self.rims(face=46)
        y, x = np.mgrid[0:200, 0:200] / 200.
        halo = np.clip(1 - np.hypot(x - .5, y - .5) * 2, 0, 1) ** 2.2
        self.halo = shine('halo', halo[..., None] * A((1, .64, .30)), (.55, .70, 2.50), (2.2, 2.2), .8, flat=True, steps=0)
        beam = np.clip(1 - abs(x - .5) * 2 / (.16 + y * .84), 0, 1) ** .8 * (1 - y) ** 1.1 * np.clip(y * 14, 0, 1)
        self.beam = shine('beam', beam[..., None] * A((1, .64, .30)), (.55, .66, 1.28), (2.4, 2.5), .40, flat=True, steps=0)
        self.mist = [shine(f'mist{i}', cloud(300, 70, 30 + i, c, lambda x, y: np.clip(y * 1.5, 0, 1) * np.clip((1 - y) * 6, 0, 1)), at, (8, 1.3), q, flat=True, steps=0) for i, (at, c, q) in enumerate((((1.4, .55, .50), (.50, .52, .62), .13), ((1.4, -1.6, .40), (.40, .50, .72), .10)))]
        self.rain((-1.9, -.8, .3))
        self.you = Actor(self, 'you', self.pics, ghosts=[f'run{i}' for i in range(8)])
        self.him = Actor(self, 'him', self.pics, ghosts=['jump', 'land', 'wind', 'swing', 'kick', 'tuck'], color=(1, .60, .10))
        self.cards = {k: slab(f'card_{k}', v, (0, 0, 0), .018) for k, v in self.kin.items()}
        for o in self.cards.values():
            self.only.objects.link(o)
        self.arc = slash('arc', (1, .72, .30), 2.1)
        yy, xx = np.mgrid[0:80, 0:80] / 40. - 1                 # a burst of light where the shoe lands
        star = np.clip(1.15 - np.hypot(xx, yy) * (1 + 2.6 * np.abs(np.sin(np.arctan2(yy, xx) * 4 + .4)) ** .6), 0, 1)
        self.arc2 = shine('hit_star', star[..., None] * A((1, .80, .46)), (0, 0, 0), (1.15, 1.15), 0, flat=True, steps=4)
        self.bits = [self.scraps('bits0', 150, pal('9c2b45')[0].tolist(), (-.05, -.10, .35), (.18, .05, .12), ((1.2, .8, .9), (.3, -.5, 1.5)), seed=2),
                     self.scraps('bits1', 150, pal('28505f')[0].tolist(), (.55, -.20, .75), (.12, .05, .16), ((1.0, .8, .9), (1.6, -.4, 1.2)), seed=3),
                     self.scraps('bits2', 150, pal('8d78bd')[0].tolist(), (.95, .10, .85), (.12, .05, .16), ((1.1, .8, .9), (1.0, -.5, 1.1)), seed=4),
                     self.scraps('dust', 90, pal('8a93a3')[0].tolist(), (-.05, -.10, .05), (.22, .10, .02), ((1.3, .7, .5), (0, -.3, .7)), seed=5)]

    def card(self, k, x, z=.02, y=0., turn=0., roll=0., pitch=0.):
        o = self.cards[k]
        o.hide_render, o.location, o.rotation_euler = False, (x, y, z), (math.radians(pitch), math.radians(roll), math.radians(turn))

    def base(self, t):
        self.weather(t)
        self.him.hide()
        self.arc.hide_render = self.arc2.hide_render = True
        for o in self.cards.values():
            o.hide_render = True
        for b in self.bits:
            b(0)
        for i, m in enumerate(self.mist):
            m.location.x = 1.4 + math.sin(t * .4 + i * 2) * .3

    def dead_end(self, t):
        self.base(9.6 + t)
        h = math.floor(t * 12 + 1e-6) / 12
        if h < .62:
            x, k = 1.25 - 2.75 * h, f'run{int(h * 14 + 3) % 8}'
            if t > .1:
                self.you.show(k, x, y=-.24)
                self.you.ghost(f'run{int(h * 14 + 2) % 8}', x + .22, y=-.24, how=.16)
            else:
                self.you.show(k, x, y=-.24)
        elif h < .86:
            x = -.455 - .56 * SM((h - .62) / .24)
            self.you.show('skid', x, y=-.24)
        elif h < 1.24:
            x = -1.06
            self.you.show('wall', x, y=-.24)
        else:
            x = -1.12
            self.you.show('back', x, y=-.24)
        self.follow(x, -.24)
        cx = np.interp(t, (0, .62, .95, 1.6), (1.02, -.42, -.58, -.50))
        jolt = .035 * math.exp(-max(t - .84, 0) * 9) * (t > .84)
        self.look((cx + .25, -4.9 + .9 * SM((t - .7) / .8), 1.05), (cx, .3, 1.42), 42, 2.8, roll=3.5 * (1 - SM(t / .8)), focus=4.6 - .9 * SM((t - .7) / .8), shake=jolt, t=t)

    def fight(self, t):
        # a short freeze on each hit makes it feel heavy
        T = float(np.interp(t, (0, .36, .44, .86, .96, 1.44, 1.54, 3.0), (0, .36, .372, .80, .815, 1.30, 1.315, 2.76)))
        h = math.floor(T * 12 + 1e-6) / 12
        self.base(14 + T)
        self.you.show('cower' if T < 1.6 else 'peek', -1.16, y=.06)
        him, B = self.him, self.bits
        LAND, HIT, KICK = .36, .80, 1.30
        # the family
        if T < LAND:
            self.card('mum', -.42 + .30 * SM(T / .3) * 0 - .10 * SM(T / .3), y=-.12, turn=-14 * math.sin(T * 9), z=.02 + .04 * abs(math.sin(T * 14)))
        elif T < HIT - .24:
            u = SM((T - LAND) / .10)
            self.card('mum', -.30, z=.02 + .03 * u, y=-.12, pitch=0, roll=82 * u)
        elif T < HIT + .02:                                       # he picks her up like a bat
            u = SM((T - HIT + .24) / .16)
            v = SM((T - HIT + .06) / .07)
            self.card('mum', -.52 + .74 * v, z=1.02 + .16 * u - .30 * v, y=-.10, roll=-70 * u + 160 * v)
        else:
            q = T - HIT
            self.card('mum', .22 + 2.2 * q, z=max(.02, .9 + 1.1 * q - 4 * q * q), y=-.10 + .3 * q, roll=90 + 500 * q, turn=700 * q)
        if T < HIT:
            self.card('dad', .72 - .20 * SM(T / .7), y=-.05, turn=10 * math.sin(T * 8), z=.02 + .04 * abs(math.sin(T * 13 + 1)))
        else:
            q = T - HIT
            self.card('dad', .52 + 4.6 * q, z=.02 + max(0, 2.1 * q - 2.6 * q * q), y=-.05 - .5 * q, turn=900 * q, roll=260 * q)
        if T < KICK:
            u = SM((T - HIT - .10) / .34)
            self.card('gran', 1.75 - .92 * u, y=.10, z=.02 + .34 * math.sin(math.pi * min(u, .6)), turn=-360 * u, roll=-10 * u)
        else:                                                    # flat against the wall, like one more poster
            u = SM((T - KICK) / .14)
            self.card('gran', .83 + .45 * u, y=.10 + .95 * u, z=.25 + .95 * u - .55 * SM((T - KICK - .5) / 1.2), roll=-14 * u - 6 * SM((T - KICK - .5) / 1.2), turn=0)
        # him
        if T < LAND:
            u = h / LAND
            x, z, k = 1.30 - 1.55 * u, 2.3 * (1 - u * u) + .5 * u * (1 - u), 'jump'
            him.show(k, x, z, y=-.14, left=False, roll=-14 * (1 - u))
            for g in (1, 2):
                q = max(u - .16 * g, 0)
                if g == 1:
                    him.ghost(k, 1.30 - 1.55 * q, 2.3 * (1 - q * q) + .5 * q * (1 - q), y=-.14, how=.22)
        elif T < HIT - .26:
            x, k = -.25, 'land'
            him.show(k, x, y=-.14)
        elif T < HIT - .03:
            x, k = -.30, 'wind'
            him.show(k, x, y=-.14)
        elif T < KICK - .28:
            x, k = -.18 + .10 * SM((T - HIT) / .15), 'swing'
            him.show(k, x, y=-.14)
            if T < HIT + .12:
                him.ghost('wind', -.34, y=-.14, how=.16)
        elif T < KICK - .03:                                     # knee up
            x, k = .02 + .10 * SM((T - KICK + .28) / .22), 'tuck'
            him.show(k, x + .10, y=-.14)
        elif T < KICK + .36:                                     # leg straight out, and hold it
            x, k = .14, 'kick'
            him.show(k, x + .22, y=-.14, roll=-3 * math.exp(-max(T - KICK, 0) * 9))
            if T < KICK + .10:
                him.ghost('tuck', .16, y=-.14, how=.16)
        elif T < KICK + .52:                                     # and back
            x, k = .10, 'tuck'
            him.show(k, x + .10, y=-.14)
        else:
            x, k = .04, 'proud'
            him.show(k, x, y=-.14, z=.006 * math.sin(T * 5))
        self.follow(x, -.14)
        for o, a, at in ((self.arc, HIT - .05, (.20, -.20, .98)), (self.arc2, KICK - .02, (.90, -.24, 1.06))):
            q = T - a
            if 0 <= q < .17:
                o.hide_render, o.location = False, at
                power(o, 2.6 * (1 - q / .17) ** 1.2)
        B[0](T - LAND)
        B[3](T - LAND)
        B[1](T - HIT)
        B[2](T - KICK)
        jolt = sum(.075 * math.exp(-(T - a) * 11) for a in (LAND, HIT, KICK) if T >= a)
        flash = sum(math.exp(-(T - a) * 22) for a in (LAND, HIT, KICK) if T >= a)
        self.level('warm', 1 + 3 * flash)
        self.level('lamp', 1 + .5 * flash)
        u = SM((T - 1.7) / 1.0)
        cx = -.40 + .16 * SM((T - .5) / .5) - .16 * u + .30 * SM((T - 1.12) / .24) * (1 - SM((T - 1.95) / .5))
        self.look((cx + .16 - .1 * u, -4.6 + .75 * u, .82 + .25 * u), (cx, .3, 1.22 - .08 * u), 40, 2.8, roll=-4 + 7 * SM((T - .6) / .25) - 3 * u, focus=4.2 - .75 * u, shake=jolt, t=t)


def car(w, h):
    """The front of an old car, lights on."""
    s = Skin(w, h, 6)
    x, y = (s.x - w / 2 + .5) / (w / 2), s.y / h
    body = (abs(x) < .98 - .10 * (y < .52) - .5 * np.clip(.42 - y, 0, 1)) & (y > .06) & (y < .90)
    body &= ~((y < .42) & (abs(x) > .80 - .55 * (.42 - y)))
    v = .52 + .30 * (np.abs(y - .47) < .02) - .3 * (y > .80) + (s.blotch(10, 3) - .5) * .2 - .25 * abs(x) ** 3
    s.tone(np.clip(v, 0, 1), pal('0c1a26', '15394a', '1f6070', '3c9196', '8fd0c4'), .4)
    glass = (y > .12) & (y < .40) & (abs(x) < .66 - .5 * (.40 - y))
    s.tone(np.clip(.35 + (x + y) * .3, 0, 1), pal('0a0f1a', '18243a', '3a4c66'), .5, glass)
    s.rough[glass] = .1
    grill = (y > .58) & (y < .72) & (abs(x) < .46)
    s.tone(np.where(s.y % 3 == 0, .9, .1) + 0. * x, pal('0b0e14', '4d5966', 'cfd6d8'), .3, grill)
    bump = (y > .78) & (y < .86)
    s.tone(np.clip(.6 + (s.y % 5) * .08 + 0 * x, 0, 1), pal('3c4558', '828d9a', 'd2d6d4'), .3, bump & (abs(x) < .96))
    lamp = np.hypot((abs(x) - .70) * w / h / 1.0, (y - .63) * 1.0) < .105
    s.c[lamp], s.glow[lamp] = pal('fff3cf')[0], 9
    wheel = (y > .84) & (abs(abs(x) - .76) < .15)
    s.c[wheel] = pal('0b0e14')[0]
    s.a = body | bump & (abs(x) < .98) | wheel
    return s


KEY = '''
...KKKK.................
..KLLLLK................
.KLLHHLLK...............
KLLK..KLLKKKKKKKKKKKKK..
KLHK..KLLLLHHHHHHHHHLLK.
KLLK..KLLLLLLLLLLLLLLLK.
KLLLKKLLLKKKKKKLLKLLKKK.
.KLLLLLLK.....KLLKLLK...
..KLLLLK......KLK.KLK...
...KKKK........K...K....'''.strip('\n').split('\n')


class Down(Stage):
    """The same alley through your own eyes."""
    def more(self):
        self.kin = {'mum': kin('mum', 6, 0, eye='open'), 'dad': kin('dad', 0, 0, True, eye='open'), 'gran': kin('gran', -6, 0, eye='open')}
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.things = {'bin': c('metal_trash_can', size=.82), 'bag': c('trashbag', size=.46), 'box': c('wooden_crate_01', wide=.62, turn=8), 'card': c('cardboard_box_01', wide=.5, turn=12)}
        self.steps = cutouts.sprites('small_walk', lambda: self.child('kid', V((0, 0, 0)), 1.)[0], {f's{i}': (ONE(yaw=22, **{**folk.walk(i / 8, stride=.17, lean=3), 'nod': 2, 'look': 0, 'hips': .74, 'twist': 0}), dict(eye='wide', brow='calm', mouth='smile')) for i in range(8)}, TX / .72)
        self.small = cutouts.cut_person('small_flat2', lambda: self.child('kid', V((0, 0, 0)))[1])

    KID = dict(skin='warm', hair=pal('120d1a', '221629', '3a2340', '5b3856', '8d5a76'), iris=('1d3b2c', '4f9a63'), locks=folk.tousled, top='knit', seed=7, coat=pal('14414d', '1f6675', '2f8f98', '58b8b4', 'a2e0d0'), shirt=pal('7a2f1c', 'c4552f', 'f08a4b', 'ffd08a'))

    def child(self, name, at, size=.72):
        p = folk.Person(name, **self.KID)
        p.look_like(eye='wide', brow='calm', mouth='smile')
        p.pose(at=(0, 0, 0), hands={'L': (.21, -.05, .73), 'R': (-.21, -.05, .73)}, look=0, nod=2)
        c = slab(f'{name}_crown', crown(), (0, -.13, 1.44), .004, turn=0, pixel=.0068)
        c.rotation_euler = (math.radians(-8), 0, 0)
        os_ = p.objects() + [c]
        for o in os_:
            o.scale = (size,) * 3
            o.location = o.location * size + at
        return p, os_

    def build(self):
        slab('left', bricks(N(9), N(4.6), 4), (-1.2, 3.3, 0), .05, turn=90, pixel=P)
        slab('right', bricks(N(9), N(4.6), 5), (1.2, 3.3, 0), .05, turn=-90, pixel=P)
        g = slab('ground', ground(N(9), N(15)), (0, -2, -.02), .02, pixel=P, tile=.004)
        g.rotation_euler = (math.radians(-90), 0, 0)
        for k, x, y, z, turn in (('bin', -1.02, 3.5, 0, 0), ('bag', -.90, 4.3, 0, 0), ('box', .98, 3.1, 0, 0), ('card', .92, 4.6, 0, 0), ('bag', .92, 5.6, 0, 0)):
            slab(k, self.things[k], (x, y, z), .06, pixel=P, turn=turn)
        slab('town', town(N(12), N(4.2), 8, pal('13243f', '1a3050', '233e62'), pal('ffb65a')[0]), (0, 12, 0), .05, pixel=P)
        sky = Skin(400, 300, 3)
        c = sky.blotch(40, 3) * .6 + sky.blotch(16, 4) * .4
        sky.tone(np.clip(sky.y / 300 * .9 + (c - .5) * .5, 0, 1), pal('0b1228', '121d3d', '1d3157', '2f4b75', '4d6c91'), .8)
        sky.glow[:] = .75
        slab('sky', sky, (0, 26, -6), .01, pixel=.08)
        plate = Skin(N(.30), N(.06), 3)
        plate.tone(.5 + 0 * plate.x, GREY, .4)
        slab('shade', plate, (-.96, 2.3, 2.56), .26, pixel=P)
        self.lamp('lamp', (-.92, 2.42, 2.46), None, .05, 30, (1, .64, .30))
        self.lamp('moon', (.4, -.8, 3.6), (0, 2.4, .8), .8, 80, (.45, .62, 1))
        self.lamp('street', (0, 9, 3.2), (0, 2, .8), 1.2, 160, (.50, .66, 1))
        self.lamp('face', (.25, -.35, 1.75), (0, 1.6, 1.0), .5, 9, (1, .84, .68), True)
        self.lamp('near', (.35, -.10, 1.62), (0, .7, 1.0), .3, .9, (1, .82, .62))
        self.lamp('beams', (0, 6.6, .95), (0, 0, 1.1), .9, 0, (1, .88, .66))
        self.lamps['beams'] = (self.lamps['beams'][0], 260)
        y, x = np.mgrid[0:200, 0:200] / 200.
        halo = lambda p: np.clip(1 - np.hypot(x - .5, y - .5) * 2, 0, 1) ** p
        self.halo = shine('halo', halo(2.2)[..., None] * A((1, .64, .30)), (-.92, 2.38, 2.46), (2, 2), .8, flat=True, steps=0)
        self.mist = [shine(f'mist{i}', cloud(300, 90, 40 + i, (.42, .52, .74), lambda x, y: np.clip(y * 1.4, 0, 1) * np.clip((1 - y) * 6, 0, 1)), (0, yy, .8), (6, 2.4), q, flat=True, steps=0) for i, (yy, q) in enumerate(((1.5, .05), (3.6, .10), (6.0, .18), (9.5, .30)))]
        self.glare = [shine(f'glare{i}', halo(2.6)[..., None] * A((1, .90, .70)), (sx * .66, 6.9, .62), (3.0, 3.0), 0, flat=True, steps=0) for i, sx in enumerate((-1, 1))]
        self.car = slab('car', car(N(1.9), N(1.45)), (0, 7.0, 0), .5, pixel=P)
        self.rain((1.0, 1.7, 2.6, 3.8, 5.4), (-1.6, 3.2), .04, 420)
        self.cards = {k: slab(f'card_{k}', v, (0, 0, 0), .014) for k, v in self.kin.items()}
        self.him = folk.Person('him')
        self.real = {k: folk.Person(f'real_{k}', **KIN[k]) for k in KIN}
        self.kid, self.kid_all = self.child('kid', V((0, 0, 0)))
        self.thin = slab('thin', self.small, (0, 0, 0), .010)
        self.toddle = [slab(f'toddle{i}', self.steps[f's{i}'], (0, 0, 0), .010) for i in range(8)]
        self.me = folk.Person('me', lower=False)
        for k in list(self.me.parts):
            if not k.endswith('R') and 'fingerR' not in k or k == 'earR':
                bpy.data.objects.remove(self.me.parts.pop(k).o)
        self.me.fixed = {}
        ks = Skin(24, 10, 1)
        ks.a[:] = False
        q = {'K': pal('5a3410')[0], 'L': pal('d99a34')[0], 'H': pal('ffe39a')[0]}
        for j, row in enumerate(KEY):
            for i, c in enumerate(row):
                if c in q:
                    ks.a[j, i], ks.c[j, i], ks.rough[j, i] = True, q[c], .3
        self.key = slab('key', ks, (0, 0, 0), .010, pixel=.006)
        note = letters(["DON'T COME", 'HOME.', 'WE GOT OUT.'], pal('2b2230')[0], pal('b99f74', 'd8c296', 'efe0bb', 'fff6dc'))
        note.a &= ~((note.x < 5) & (note.y < 5 - note.x)) & ~((note.x > note.w - 6) & (note.y < note.x - note.w + 6))
        note.a &= np.hypot(note.x - note.w / 2 + .5, note.y - 3) > 1.6
        self.note = slab('note', note, (0, 0, 0), .004, pixel=.0026)
        self.all = [o for p in (self.him, *self.real.values()) for o in p.objects()] + self.kid_all + [self.thin, *self.toddle, *self.cards.values()]
        for o in self.all:
            self.only.objects.link(o)

    # ---- helpers ----
    def base(self, t, car=0., him=False, real=False, kid=False, hand=False, key=False):
        self.weather(t)
        for o in self.all:
            o.hide_render = True
            o.rotation_euler = o.rotation_euler if o in self.kid_all or o in self.cards.values() else (0, 0, 0)
        for p, on in ((self.him, him), *((p, real) for p in self.real.values())):
            for o in p.objects():
                o.hide_render, o.matrix_world = not on, Matrix()
        for o in self.kid_all:
            o.hide_render = not kid
        for p in self.me.parts.values():
            p.o.hide_render = not hand
        self.key.hide_render, self.note.hide_render = not key, key != 'note'
        self.level('face', 1)
        self.level('moon', 1)
        self.level('street', 1)
        self.level('near', 1.0 * bool(hand))
        self.car.hide_render = car <= 0
        self.level('beams', car)
        for g in self.glare:
            g.hide_render = car <= 0
            power(g, .42 * car)
        for i, m in enumerate(self.mist):
            m.location.x = math.sin(t * .4 + i * 2) * .3

    def flat(self, p, line, y0, soft=.14):
        """Everything below the line has lost its depth."""
        for q in p.parts.values():
            me = q.o.data
            c = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get('co', c)
            c = c.reshape(-1, 3)
            w = np.clip((line - c[:, 2]) / soft, 0, 1)
            w = w * w * (3 - 2 * w)
            c[:, 1] = y0 + (c[:, 1] - y0) * (1 - w * .97)
            me.vertices.foreach_set('co', c.ravel())
            me.update()

    def turn(self, objs, x, y, deg, z=0., tip=0.):
        m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Rotation(math.radians(tip), 4, 'X') @ Matrix.Translation((-x, -y, 0))
        for o in objs:
            o.matrix_world = m

    def eye(self, t, at, to, lens=30, stop=6, **q):
        breath = V((.006 * math.sin(t * 2.6), 0, .008 * math.sin(t * 5.2)))
        self.look(V(at) + breath, V(to) + breath * .6, lens, stop, t=t, **q)

    # ---- moments ----
    def lines(self, t):
        """They slide in, they stop, they turn, and there is nothing left of them but three lines."""
        self.base(11.2 + t)
        h = math.floor(t * 12 + 1e-6) / 12
        SPOTS = (('mum', -.44, 1.70, 0), ('dad', .02, 2.0, .10), ('gran', .46, 1.75, .05))
        for i, (k, x, y, late) in enumerate(SPOTS):
            o = self.cards[k]
            o.hide_render = False
            u = SM((h - late) / .75)
            yy = y + 5.2 * (1 - u)
            v = SM((h - 1.35) / .16)                                # all three at the same time
            gone = max(h - 1.78 - .07 * i, 0)
            o.location = (x + (-1, .1, 1)[i] * 3.4 * gone * gone * 6, yy, .02 + .03 * abs(math.sin(h * 13 + i)) * (u < 1))
            o.rotation_euler = (0, 0, math.radians(360 * 1.5 * (1 - u) * (-1) ** i + 90 * v))
            o.hide_render = gone > .30
        q = t - 2.18
        jolt = 0
        if q > 0:                                                  # she was beside you the whole time
            o = self.cards['mum']
            o.hide_render = False
            hq = math.floor(q * 12 + 1e-6) / 12
            o.location, o.rotation_euler = (.10 * (1 - SM(hq / .1)), .16 - .10 * SM(q / .6), .52), (0, 0, math.radians(90 - 90 * SM(hq / .09)))
            jolt = .012 * math.exp(-q * 5)
        k = 1 if t < 1.78 else .12 + .9 * (math.sin(t * 60) > .3) * (t < 2.0)
        self.level('lamp', k)
        self.level('moon', 2.1)
        self.level('street', 1.8)
        self.level('face', 3.4 * k if t < 2.1 else 1.5)
        power(self.halo, .8 * k)
        sway = .16 * math.sin(max(t - 1.95, 0) * 11) * (1.95 < t < 2.2)
        self.eye(t, (0, -.30 - .10 * SM(t / 1.2), 1.12), (sway, 2, .80 + .26 * SM((t - 2.0) / .2)), 28, 5, focus=2.2 if q < 0 else .50, shake=jolt)

    def flat_him(self, t):
        """He goes flat from the feet up, and the last thing left of him is a smile."""
        self.base(17 + t, him=True, hand=t > 1.0, key=t > .8)
        h = math.floor(t * 12 + 1e-6) / 12
        give = SM((h - .75) / .45)
        took = SM((h - 1.55) / .25)
        gone = SM((h - 3.10) / .75)
        line = np.interp(h, (.35, 1.4, 2.1, 2.9), (0, .55, 1.02, 1.75))
        look = np.interp(h, (.3, .55, 1.0, 1.25), (0, 1, 1, 0))
        self.him.look_like(eye='half' if .30 < h < .55 or 1.9 < h < 1.98 else 'open', brow='worry' if h < 1.7 else 'calm', mouth='calm' if h < 1.5 else 'smile')
        puff = .012 * math.sin(h * 7) * (h < 2)
        out = give * (1 - SM((h - 1.80) / .30))
        rh = A((-.24, -.06, .74)) * (1 - out) + A((-.12, -.42, 1.02)) * out
        self.him.pose(at=(.02, 1.18, 0), bob=puff, nod=4 + 20 * look, lean=4, hands={'L': (.24, -.04, .74), 'R': tuple(rh)}, elbows={'R': (-.8, .4, -.6)}, points={'R': tuple(A((0, -.2, -1)) * (1 - out) + A((.1, -1, .1)) * out)}, palms={'R': (1, .2, -.4)}, curl={'R': .55, 'L': .3})
        self.flat(self.him, line, 1.18)
        deg = 42 * SM((h - 1.95) / .40) + 48 * SM(gone * 1.25)           # half turned, you see how thin he already is
        if deg > 0:
            self.turn(self.him.objects(), .02, 1.18, deg, z=.9 * gone ** 2, tip=-8 * gone)
        # the key goes from him to you
        self.key.hide_render = give < .02
        a, b = V((-.22, 1.08, .69)).lerp(V((-.095, .68, 1.045)), give), V((.045, .56, 1.03))
        p = a.lerp(b, took)
        self.me.pose(at=(.50, .50 - .14 * (1 - SM((h - 1.0) / .4)), -.26), hands={'R': (-.42, .02 - .16 * (1 - SM((h - 1.0) / .4)), 1.22)}, elbows={'R': (.9, -.1, -.8)}, points={'R': (-.25, .75, .6)}, palms={'R': (-.8, 0, .4)}, curl={'R': .30 + .35 * took})
        self.key.location, self.key.rotation_euler = p + V((-.01, -.03, .02)), (0, math.radians(76), 0)
        self.note.location, self.note.rotation_euler = p + V((-.0, -.035, -.20)), (math.radians(4 * math.sin(h * 5)), math.radians(7 * math.sin(h * 3.4)), math.radians(14 - 10 * took))
        self.eye(t, (-.02, -.16 + .10 * SM(t / 3), 1.20), (.02, 1.18, 1.12 + .06 * gone), 32, 4, focus=1.34)

    def note_shot(self, t):
        """Don't come home. We got out. And light comes up behind it."""
        car = SM((t - 1.25) / .5)
        self.base(21 + t, car=car * .9, hand=True, key='note')
        h = math.floor(t * 12 + 1e-6) / 12
        self.car.hide_render = True
        up = SM(h / .35)
        p = V((.115, .50, .98 + .16 * up))
        self.me.pose(at=(.62, .46, -.26 + .16 * up - .16), hands={'R': (-.45, .06, 1.36)}, elbows={'R': (.9, -.1, -.8)}, points={'R': (-.35, .3, .85)}, palms={'R': (-.6, .2, -.2)}, curl={'R': .62})
        self.key.location, self.key.rotation_euler = p + V((.03, -.02, .02)), (0, math.radians(68), 0)
        self.note.location, self.note.rotation_euler = p + V((-.108, -.045, -.085)), (math.radians(3 * math.sin(h * 5)), math.radians(4 * math.sin(h * 3.4)), 0)
        self.level('lamp', 1)
        self.eye(t, (0, .02 + .05 * SM(t / 2), 1.10), (0, .6, 1.05), 30, 5, focus=.46)

    def family(self, t):
        """Round, breathing, alive."""
        self.base(23.2 + t, car=.9, real=True)
        h = math.floor(t * 12 + 1e-6) / 12
        for k, x0, x1, y1, late, seed in (('mum', -.20, -.26, .92, 0, 0), ('dad', .55, .42, 1.55, .25, .3), ('gran', -.62, -.72, 1.95, .35, .6)):
            u = np.clip((h - late) / 2.0, 0, 1)
            y = 4.9 - (4.9 - y1) * (1 - (1 - u) ** 1.5)
            going = u < .97
            q = folk.walk(h * 1.25 + seed, stride=.20) if going else dict(lean=8, nod=4)
            open_ = SM((h - 1.1 - late) / .5)
            if k == 'mum':
                q['hands'] = {'L': (.24 + .16 * open_, -.05 - .30 * open_, .74 + .36 * open_), 'R': (-.24 - .16 * open_, -.05 - .30 * open_, .74 + .36 * open_)}
                q['curl'] = {'L': .15, 'R': .15}
            q['look'] = 9 * math.sin(h * 3 + seed * 9)
            q['tilt'] = 5 * math.sin(h * 2.2 + seed * 5)
            self.real[k].look_like(eye='shut' if (h + seed) % 1.7 < .09 else 'open', brow='worry' if h < 1.2 else 'calm', mouth='smile')
            self.real[k].pose(at=(x0 + (x1 - x0) * u, y, 0), **q)
        self.level('face', 2.6)
        self.eye(t, (.02, -.28, 1.22), (.02, 2, 1.12), 30, 5, focus=1.5 + 2.6 * (1 - SM(t / 2)), roll=1.2 * math.sin(t * 1.3))

    def smallest(self, t):
        """Over her shoulder: the smallest one. And then it turns."""
        self.base(26.4 + t, car=.8, real=True)
        h = math.floor(t * 12 + 1e-6) / 12
        self.real['mum'].look_like(eye='shut', brow='calm', mouth='smile')
        self.real['mum'].pose(at=(-.40, .62, -.03), yaw=-26, look=-20, tilt=9, lean=14, bob=.004 * math.sin(h * 4), hands={'L': (.34, -.40, 1.06), 'R': (-.30, -.42, 1.08)}, curl={'L': .15, 'R': .15})
        for k in ('dad', 'gran'):
            for o in self.real[k].objects():
                o.hide_render = True
        # first only a crown behind the bin, then the smallest one steps out and walks up to you
        w = np.clip((h - .42) / 1.0, 0, 1)
        path = A([(-.62, 3.80, 0), (-.18, 3.42, 0), (.17, 2.35, 0)])
        x, y = (np.interp(w, (0, .38, 1), path[:, i]) for i in (0, 1))
        turn = 90 * SM((h - 1.95) / .70)
        o = self.toddle[int((h - .42) * 12) % 8] if 0 < w < 1 else self.thin
        o.hide_render = False
        o.location, o.rotation_euler = (x, y, .0), (0, 0, math.radians(turn))
        u = SM(t / 1.6)
        self.level('face', 6)
        self.eye(t, (.06 + .02 * u, -.30 + .34 * u, 1.10 - .06 * u), (.16, 2.35, .80), 34 + 8 * u, 3, focus=2.6 - .3 * u)


S = 9.6
SHOTS = [(0, S, Street, 'at'), (S, S + 1.6, Side, 'dead_end'), (S + 1.6, S + 4.4, Down, 'lines'), (S + 4.4, S + 7.4, Side, 'fight'), (S + 7.4, S + 11.3, Down, 'flat_him'),
         (S + 11.3, S + 13.5, Down, 'note_shot'), (S + 13.5, S + 16.5, Down, 'family'), (S + 16.5, S + 19.7, Down, 'smallest')]


WORDS = [(.30, 2.45, 'YOU GOT HOME|LATE.', .20), (4.55, 6.25, "YOU'RE ALREADY|INSIDE.", .74), (7.95, 9.35, 'RUN.', .20)]


HALL = None                                                   # outdoors


def cues():
    """Every sound and the moment it belongs to. One clear sound for one thing you see, and nearly silence between them."""
    from soundtrack import bed, cue
    a, wet = S, [f'e_wet_{i}' for i in range(1, 10)]           # nine different footsteps
    step = lambda t, i, db=0., **k: cue(t, wet[i % 9], 'foley', db, cut=.42, label='step in the wet', **k)
    out = [bed(0, 4.05, 'e_rain', -41, (.02, .03)), bed(4.05, 6.50, 'rain_dull', -50, (.03, .05)), bed(7.05, a + 11.3, 'e_rain', -41, (.01, .4)), bed(a + 11.3, a + 19.7, 'e_rain', -45, (.4, .3))]
    out += [step(.12 + i * .4167, i, -1) for i in range(7)]
    # inside: a quiet dinner, a switch, nothing at all
    out += [cue(4.28, 'e_plate_1', 'foley', -3, lowpass=4200), cue(5.12, 'e_plate_2', 'foley', -3, lowpass=4200),
            cue(6.36, 'e_switch_2', 'hit', -6, cut=.5, with_=[cue(0, 'e_switch_1', 'hit', -9, pitch=-5, cut=.6)], label='light switch')]
    # through the window
    out += [cue(7.08, 'window_1', 'hit', 1.5, anchor='peak', with_=[cue(0, 'slam_1', 'hit', -4, lowpass=420), cue(.30, 'shards_2', 'foley', -4)], label='window'),
            cue(7.96, 'body_1', 'hit', -4, with_=[cue(0, 'e_wet_2', 'foley', -2, pitch=-4)], label='landing')]
    out += [step(8.25 + i * .263, i + 7, 0) for i in range(6) if i != 3]
    out += [cue(9.01, 'e_bulb', 'hit', 0, label='street lamp pops', pan=-.2)]
    # the dead end
    out += [step(a + .07, 4, 1), step(a + .36, 5, 1),
            cue(a + .86, 'body_1', 'hit', -3, pitch=-2, label='into the wall'),
            cue(a + 1.0, 'e_pant', 'foley', -4, anchor='start', cut=1.5, fade_in=.05, fade_out=.3, label='out of breath')]
    # three lines that turn round
    b = a + 1.6
    out += [cue(b + .56 + .16 * i, f'flap_{(2, 1, 3)[i]}', 'paper', 2 + i, anchor='peak', cut=.9, pan=(-.4, 0, .4)[i], pitch=(0, 2, -2)[i], label='card turns') for i in range(3)]
    out += [cue(b + 2.18, 'slam_1', 'hit', 1, with_=[cue(0, 'e_boom', 'hit', -3)], label='scare')]
    # the fight
    c = b + 2.8
    out += [cue(c + .36, 'body_1', 'hit', -4, with_=[cue(.05, 'e_ball', 'hit', -4, cut=.6)], label='lands on the card'),
            cue(c + .76, 'e_whoosh', 'whoosh', 0),
            cue(c + .87, 'bin_1', 'hit', -3, cut=.8, pan=.3, with_=[cue(0, 'body_2', 'hit', -4)], label='into the bin'),
            cue(c + 1.36, 'whoosh_3', 'whoosh', 0),
            cue(c + 1.46, 'body_1', 'hit', 0, pan=.2, with_=[cue(0, 'e_land', 'hit', -3), cue(.08, 'crumple_3', 'hit', -7, cut=.7)], label='kick'),
            cue(c + 2.05, 'e_pant', 'foley', -5, anchor='start', cut=.95, fade_in=.05, fade_out=.2, label='out of breath')]
    # the keys, and the hand goes flat
    d = c + 3
    out += [cue(d + 1.02, 'keys_1', 'foley', -1, pan=-.2), cue(d + 1.60, 'keys_2', 'foley', 1), cue(d + 3.50, 'flap_1', 'paper', 0, label='flat')]
    # the note, and a car behind it
    e = d + 3.9
    out += [cue(e + .20, 'flap_3', 'paper', 1, label='the note'),
            cue(e + .95, 'car', 'vehicle', 6, anchor='start', cut=1.5, fade_in=.8, fade_out=.35, label='car stops')]
    # the family
    f = e + 2.2
    out += [cue(f + .10, 'e_door', 'hit', -8, anchor='peak', lowpass=1500, label='car door')]
    out += [step(f + .40 + .40 * i, i, -5 + 1.6 * i) for i in range(4)]
    out += [step(f + .56 + .40 * i, i + 4, -9 + 1.4 * i, pan=.35) for i in range(4)]
    # the smallest one
    g = f + 3
    out += [cue(g + .42 + i / 3, wet[8 - i], 'foley', -7 + 1.6 * i, cut=.3, pitch=4, pan=(-.4, -.25, -.1, 0)[i], label='small step') for i in range(4)]
    out += [cue(g + 2.36, 'flap_2', 'paper', 2, label='flat'),
            cue(g + 2.62, 'e_boom', 'hit', 0, with_=[cue(0, 'slam_1', 'hit', -11, lowpass=300)], label='the end')]
    return out
