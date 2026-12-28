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
import pace
import props
import voice
from stage import GREY, N, P, SM, Actor, Stage, cloud, planks, power, shine, slash, stones
from street import Street, ground, lay, part, town

A = np.array
SHOCK, MAD, SAD = dict(eye='wide', brow='worry', mouth='oh'), dict(eye='open', brow='cross', mouth='press'), dict(eye='open', brow='worry', mouth='smile')
HURT = ('scratch', 'dirt')
FEAR, HOWL = dict(eye='fear', brow='sad', mouth='grit', more=('sweat',)), dict(eye='wide', brow='sad', mouth='scream', more=('sweat',))
RAGE, YELL = dict(eye='squint', brow='angry', mouth='grit', more=HURT), dict(eye='open', brow='angry', mouth='scream', more=HURT)
ONE = lambda **q: q
POINT = ONE(yaw=62, lean=8, look=-36, nod=2, hands={'L': (.27, -.02, .76), 'R': (-.14, -.45, 1.10)}, points={'R': (.05, -1, -.10)}, palms={'R': (.2, 0, -1)}, curl={'L': .95, 'R': [.6, .04, .95, .95, .95]}, feet={'L': (.13, -.14, 0), 'R': (-.13, .10, 0)})
POSES = {
    **{f'run{i}': (dict(yaw=-90, **folk.run(i / 8)), FEAR) for i in range(8)},
    **{f'rear{i}': (dict(yaw=-90, **{**folk.run(i / 8), 'look': 68, 'nod': 2}), HOWL) for i in range(8)},
    'skid': (ONE(yaw=-90, lean=-24, nod=16, hips=.52, hands={'L': (.30, -.34, 1.02), 'R': (-.30, .22, 1.0)}, curl={'L': .1, 'R': .1}, feet={'L': (.08, -.44, 0), 'R': (-.08, -.16, 0)}, toes={'L': 22}), SHOCK),
    'wall': (ONE(yaw=-104, lean=10, nod=-14, look=-8, hands={'L': (.17, -.38, 1.16), 'R': (-.15, -.38, 1.22)}, points={'L': (0, -.1, 1), 'R': (0, -.1, 1)}, palms={'L': (0, -1, 0), 'R': (0, -1, 0)}, curl={'L': .1, 'R': .1}, feet={'L': (.08, -.10, 0), 'R': (-.08, .14, 0)}), HOWL),
    'pound': (ONE(yaw=-104, lean=14, nod=-20, look=-8, hands={'L': (.16, -.34, 1.34), 'R': (-.14, -.24, 1.36)}, points={'L': (0, -.3, 1), 'R': (0, .3, 1)}, palms={'L': (0, -1, 0), 'R': (0, -1, 0)}, curl={'L': .95, 'R': .95}, feet={'L': (.08, -.10, 0), 'R': (-.08, .16, 0)}, toes={'R': -26}), HOWL),
    'pant': (ONE(yaw=70, lean=2, look=4, nod=4, bob=-.02, hips=.62, hands={'L': (.20, -.16, .70), 'R': (-.20, -.16, .70)}, curl={'L': .3, 'R': .3}, feet={'L': (.10, -.12, 0), 'R': (-.10, -.02, 0)}), dict(eye='wide', brow='sad', mouth='ah', more=('sweat',))),
    'back': (ONE(yaw=74, lean=-8, look=6, hips=.66, hands={'L': (.24, .12, .74), 'R': (-.24, .12, .74)}, curl={'L': .1, 'R': .1}, feet={'L': (.08, -.12, 0), 'R': (-.08, -.04, 0)}), FEAR),
    'cower': (ONE(yaw=62, lean=20, nod=10, hips=.36, hands={'L': (.10, -.30, 1.02), 'R': (-.10, -.32, .98)}, points={'L': (-.3, .1, 1), 'R': (.3, .1, 1)}, palms={'L': (0, -1, 0), 'R': (0, -1, 0)}, curl={'L': .15, 'R': .15}, feet={'L': (.12, -.12, 0), 'R': (-.12, -.02, 0)}), dict(eye='shut', brow='sad', mouth='scream', more=('sweat',))),
    'peek': (ONE(yaw=66, lean=12, hips=.46, hands={'L': (.12, -.30, .96), 'R': (-.14, -.24, .78)}, points={'L': (-.3, .1, 1)}, palms={'L': (0, -1, 0)}, curl={'L': .2, 'R': .3}, feet={'L': (.12, -.12, 0), 'R': (-.12, -.02, 0)}), dict(eye='wide', brow='up', mouth='oh')),
    'awe': (ONE(yaw=70, lean=2, look=-4, nod=-2, hips=.66, hands={'L': (.20, -.12, .78), 'R': (-.06, -.17, 1.02)}, points={'R': (.5, -.1, .8)}, palms={'R': (.4, .9, 0)}, curl={'L': .3, 'R': .3}), dict(eye='wide', brow='up', mouth='ah')),
    'jump': (ONE(yaw=78, lean=14, nod=-6, hips=.72, hands={'L': (.32, -.24, 1.40), 'R': (-.32, -.12, 1.44)}, elbows={'L': (1, 0, .2), 'R': (-1, 0, .2)}, curl={'L': .8, 'R': .8}, feet={'L': (.10, -.26, .34), 'R': (-.10, .20, .24)}, toes={'L': 10, 'R': -40}), YELL),
    'land': (ONE(yaw=70, lean=38, nod=-22, hips=.34, hands={'L': (.24, -.40, .20), 'R': (-.42, .14, .78)}, curl={'L': .2, 'R': .8}, feet={'L': (.16, -.18, 0), 'R': (-.14, .14, 0)}), RAGE),
    'wind': (ONE(yaw=80, lean=8, twist=-42, look=34, hips=.58, hands={'L': (-.16, .10, 1.06), 'R': (-.34, .18, 1.10)}, curl={'L': .9, 'R': .9}, feet={'L': (.10, -.26, 0), 'R': (-.10, .22, 0)}), RAGE),
    'swing': (ONE(yaw=80, lean=22, twist=38, look=-26, nod=-8, hips=.54, hands={'L': (.22, -.42, .98), 'R': (.06, -.46, .94)}, curl={'L': .9, 'R': .9}, feet={'L': (.10, -.36, 0), 'R': (-.10, .28, 0)}, toes={'R': -34}), YELL),
    'tuck': (ONE(at=(-.10, 0, 0), yaw=84, lean=-10, nod=6, hips=.70, hands={'L': (.24, -.30, 1.12), 'R': (-.18, -.24, 1.14)}, curl={'L': .9, 'R': .9}, feet={'L': (.05, -.26, .50), 'R': (-.06, .06, 0)}, toes={'L': 14}), RAGE),
    'kick': (ONE(at=(-.22, 0, 0), yaw=86, lean=-30, nod=24, hips=.72, hands={'L': (.34, .18, .98), 'R': (-.22, -.22, 1.10)}, elbows={'L': (.7, .7, -.2)}, curl={'L': .9, 'R': .9}, feet={'L': (.04, -.72, .90), 'R': (-.06, .10, 0)}, toes={'L': 74, 'R': -14}), YELL),
    'proud': (ONE(yaw=70, lean=4, look=-30, hands={'L': (.26, -.05, .74), 'R': (-.26, -.02, .74)}, curl={'L': .8, 'R': .8}, feet={'L': (.12, -.10, 0), 'R': (-.12, .08, 0)}), dict(eye='squint', brow='angry', mouth='press', more=HURT)),
    'wipe': (ONE(yaw=70, lean=2, look=-22, nod=6, hands={'L': (.27, -.02, .76), 'R': (-.02, -.20, 1.24)}, elbows={'R': (-.9, -.4, .1)}, points={'R': (.9, 0, .3)}, palms={'R': (0, 1, 0)}, curl={'L': .9, 'R': .8}, feet={'L': (.13, -.14, 0), 'R': (-.13, .10, 0)}), dict(eye='squint', brow='angry', mouth='press', more=HURT)),
    **{f'say_{m}': (POINT, dict(eye='squint', brow='angry', mouth=m, more=HURT)) for m in ('press', 'ah', 'ee', 'oo')}}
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


SWEET, WRONG = dict(eye='happy', brow='up', mouth='smile'), dict(eye='pin', brow='up', mouth='grin')


def CARDS(face=SWEET):
    return {'mum': kin('mum', 6, 0, **face), 'dad': kin('dad', 0, 0, True, **face), 'gran': kin('gran', -6, 0, **face)}


class Side(Stage):
    """The dead end, seen from the side."""
    def more(self):
        self.pics = cutouts.sprites('home2', lambda: folk.Person('you'), POSES, P)
        self.kin = CARDS(WRONG)
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.things = {'bin': c('metal_trash_can', size=.82), 'bag': c('trashbag', size=.46), 'box': c('wooden_crate_01', wide=.62, turn=8), 'crate': c('plastic_crate_02', wide=.46), 'air': c('exterior_aircon_unit', wide=.80), 'power': c('power_box_01', size=.52), 'card': c('cardboard_box_01', wide=.5, turn=12),
                       'barrel': c('wine_barrel_01', size=.80), 'tyre': c('old_tyre', size=.56), 'gas': c('propane_tank', size=.55), 'truck': c('hand_truck', size=1.15), 'broom': c('plastic_broom', size=1.2), 'rim': c('rusted_wheel_rim_01', size=.40),
                       'milk': c('plastic_crate_01', wide=.46), 'wine': c('wine_bottles_01', size=.30), 'spray': c('spray_paint_bottles', size=.20), 'stool': c('painted_wooden_stool', size=.46), 'cement': c('cement_bag', wide=.5), 'utility': c('utility_box_01', size=.92)}

    def build(self):
        s = self.s
        slab('wall', bricks(N(7.4), N(4.6), 1), (1.9, 1.1, 0), .05, pixel=P)
        slab('end', bricks(N(2.4), N(4.6), 2), (-1.62, 0, 0), .34, turn=90, pixel=P)
        slab('cap', bricks(N(.36), N(4.6), 3), (-1.80, -1.205, 0), .02, pixel=P)
        slab('top', planks(N(7.6), N(.10), GREY, 60, 4, wear=.3), (1.9, 1.02, 4.58), .2, pixel=P)
        g = slab('ground', ground(N(9), N(6.4)), (1.6, -4.4, -.02), .02, pixel=P, tile=.004)
        g.rotation_euler = (math.radians(-90), 0, 0)
        for k, x, y, z in (('air', 2.62, .96, 2.30), ('power', .36, 1.02, 1.30), ('bin', 1.62, .70, 0), ('bag', 2.08, .60, 0), ('box', -1.10, .74, 0), ('crate', -1.16, .72, .60), ('card', 2.62, .68, 0), ('bag', -.62, .86, 0)):
            slab(k, self.things[k], (x, y, z), .05, pixel=P)
        for x, z, q in ((1.10, 1.30, ('2a1b2c', 'b9a88a', 'd8caa8', 'efe6cc')), (2.20, 1.28, ('1e2a3c', '8f3a34', 'b9544a', 'd98a70'))):
            slab('poster', poster(int(x * 9), q), (x, 1.085, z), .006, pixel=P)
        # people live here: windows, iron stairs, washing, a sign for a place that sells dinners
        self.watcher = [slab(f'window{i}', props.window(N(.66), N(.86), 5, k, g), (-.80, 1.04, 1.98), .05, pixel=P) for i, (k, g) in enumerate((('someone', 1.5), ('dark', 0)))]
        slab('window2', props.window(N(.70), N(.92), 8, 'blind', 1.5), (1.72, 1.04, 2.66), .05, pixel=P)
        slab('escape', props.escape(N(1.6), N(2.1)), (1.78, .80, 1.72), .05, pixel=P)
        slab('wash', props.washing(N(3.6), N(.46), 5), (-.2, .30, 3.02), .012, pixel=P)
        sign = props.neon(['HOT', 'DINNERS'], 'ff5a6e')
        slab('neon', sign, (2.42, .86, 1.70), .10, pixel=P)
        slab('missing', props.missing(), (-.56, 1.085, 1.06), .006, pixel=P)
        slab('missing2', props.missing(), (1.62, 1.085, .98), .006, pixel=P)
        T = self.things
        for k, x, y, z in (('utility', -.02, .88, 0), ('barrel', .96, .74, 0), ('milk', .92, .70, .80), ('wine', .92, .68, .80 + .34), ('tyre', .44, .84, 0), ('truck', 2.96, .84, 0), ('gas', 3.36, .70, 0), ('rim', 2.36, .62, 0), ('stool', -.86, .90, 0), ('spray', -.86, .88, .46), ('cement', 3.0, .46, 0)):
            slab(k, T[k], (x, y, z), .08, pixel=P)
        slab('broom', T['broom'], (1.30, .92, 0), .03, pixel=P).rotation_euler = (0, math.radians(-8), 0)
        self.rat = [slab(f'rat{i}', props.rat(i), (0, 0, 0), .03, pixel=P) for i in (0, 1)]
        for i, (x, y, w_, h_) in enumerate(((.95, -.55, 1.7, .60), (-.55, -.75, 1.3, .52), (2.6, -.35, 1.5, .55), (.10, .42, .9, .34))):
            lay(f'puddle{i}', props.puddle(N(w_), N(h_), 11 + i), x, y - h_ / 2, .006 + .001 * i)
        for i, (x, z, sag) in enumerate(((.8, 3.3, 18), (1.6, 3.62, 26))):
            slab(f'cable{i}', props.cable(N(5.4), N(.5), sag, i), (x, .5 + .3 * i, z), .006, pixel=P)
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
        self.lamp('neon', (2.42, .55, 1.95), None, .10, 4.5, (1, .26, .36))
        self.lamp('window', (-.80, .60, 2.40), None, .10, 3.2, (1, .62, .28))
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
        t = pace.now(t)
        self.weather(t)
        self.him.hide()
        self.arc.hide_render = self.arc2.hide_render = True
        for o in self.cards.values():
            o.hide_render = True
        self.watcher[0].hide_render, self.watcher[1].hide_render = False, True
        self.level('window', 1)
        self.level('neon', 1 if math.sin(t * 31) + math.sin(t * 13.7) > -1.2 else .25)
        for b in self.bits:
            b(0)
        for i, m in enumerate(self.mist):
            m.location.x = 1.4 + math.sin(t * .4 + i * 2) * .3

    def dead_end(self, t):
        self.base(10.85 + t)
        q = math.floor(t * 12 + 1e-6) / 12                       # the only one who gets away
        for i, o in enumerate(self.rat):
            o.hide_render, o.location = q < .42 or int(q * 12) % 2 != i, (-.40 + 2.9 * (q - .42), .20, .012 * i)
        h = math.floor(t * 12 + 1e-6) / 12
        if h < .62:
            x, k = 1.25 - 2.75 * h, f"{'rear' if h < .34 else 'run'}{int(h * 14 + 3) % 8}"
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
            self.you.show('wall' if h < 1.0 or h > 1.12 else 'pound', x, y=-.24)
        else:
            x = -1.12
            self.you.show('back' if h < 1.34 else 'pant', x, y=-.24)
        self.follow(x, -.24)
        cx = np.interp(t, (0, .62, .95, 1.6), (1.02, -.42, -.58, -.50))
        jolt = .035 * math.exp(-max(t - .84, 0) * 9) * (t > .84)
        self.look((cx + .25, -4.9 + .9 * SM((t - .7) / .8), 1.05), (cx, .3, 1.42), 42, 2.8, roll=3.5 * (1 - SM(t / .8)), focus=4.6 - .9 * SM((t - .7) / .8), shake=jolt, t=t)

    def fight(self, t):
        # a short freeze on each hit makes it feel heavy
        T = float(np.interp(t, (0, .36, .44, .86, .96, 1.44, 1.54, 3.5), (0, .36, .372, .80, .815, 1.30, 1.315, 3.26)))
        h = math.floor(T * 12 + 1e-6) / 12
        self.base(17.1 + T)
        for o in self.rat:
            o.hide_render = True
        self.watcher[0].hide_render, self.watcher[1].hide_render = True, False           # whoever stood in that window is gone
        self.level('window', 0)
        self.you.show('cower' if T < 1.55 else 'peek' if T < 2.2 else 'awe', -1.16, y=.06)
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
        else:                                                    # out of breath, wipes his face, and tells them
            m = voice.mouth(FILM, LINES[OVER], 17.1 + math.floor(t * 12 + 1e-6) / 12)
            x, k = .04, 'proud' if t < 2.02 else 'wipe' if t < 2.32 else f'say_{m}'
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
        self.kin, self.grin = CARDS(), kin('mum', 6, 0, **WRONG)
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.things = {'bin': c('metal_trash_can', size=.82), 'bag': c('trashbag', size=.46), 'box': c('wooden_crate_01', wide=.62, turn=8), 'card': c('cardboard_box_01', wide=.5, turn=12),
                       'barrel': c('wine_barrel_01', size=.80), 'tyre': c('old_tyre', size=.56), 'gas': c('propane_tank', size=.55), 'milk': c('plastic_crate_01', wide=.46), 'wine': c('wine_bottles_01', size=.30), 'utility': c('utility_box_01', size=.92),
                       'truck': c('hand_truck', size=1.15), 'rim': c('rusted_wheel_rim_01', size=.40), 'air': c('exterior_aircon_unit', wide=.62), 'pot': c('potted_plant_02', size=.46), 'broom': c('plastic_broom', size=1.2)}
        self.steps = cutouts.sprites('small_walk', lambda: self.child('kid', V((0, 0, 0)), 1.)[0], {f's{i}': (ONE(yaw=22, **{**folk.walk(i / 8, stride=.17, lean=3), 'nod': 2, 'look': 0, 'hips': .74, 'twist': 0}), dict(eye='wide', brow='calm', mouth='smile')) for i in range(8)}, TX / .72)
        self.small = cutouts.cut_person('small_flat2', lambda: self.child('kid', V((0, 0, 0)))[1])
        self.small2 = cutouts.cut_person('small_flat_grin', lambda: self.child('kid', V((0, 0, 0)), face=WRONG)[1])

    KID = dict(skin='warm', hair=pal('120d1a', '221629', '3a2340', '5b3856', '8d5a76'), iris=('1d3b2c', '4f9a63'), locks=folk.tousled, top='knit', seed=7, coat=pal('14414d', '1f6675', '2f8f98', '58b8b4', 'a2e0d0'), shirt=pal('7a2f1c', 'c4552f', 'f08a4b', 'ffd08a'))

    def child(self, name, at, size=.72, face=dict(eye='wide', brow='calm', mouth='smile')):
        p = folk.Person(name, **self.KID)
        p.look_like(**face)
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
        # a street where people live, going away from you
        T = self.things
        for i, (side, y, z, kind, w_, h_) in enumerate(((-1, 3.55, 1.75, 'curtain', .74, .96), (1, 4.35, 1.85, 'plant', .74, .96), (-1, 5.35, 1.9, 'dark', .70, .92), (1, 6.2, 1.95, 'blind', .74, .96), (-1, 4.4, 3.15, 'someone', .70, .92), (1, 3.3, 3.05, 'curtain', .74, .96), (1, 5.3, 3.2, 'dark', .70, .92))):
            slab(f'window{i}', props.window(N(w_), N(h_), 20 + i, kind, 1.5), (side * 1.13, y, z), .05, turn=-90 * side, pixel=P)
        for i, (x, y, z, w_, h_) in enumerate(((-.86, 4.9, 1.55, .72, 2.1), (.90, 6.9, 1.7, .62, 2.0))):
            slab(f'escape{i}', props.escape(N(w_), N(h_)), (x, y, z), .30, pixel=P)
        for i, (y, z, seed) in enumerate(((3.9, 2.42, 5), (5.9, 2.86, 9), (7.4, 3.3, 13))):
            slab(f'wash{i}', props.washing(N(2.36), N(.46), seed), (0, y, z), .012, pixel=P)
        for i, (y, z, sag) in enumerate(((2.9, 2.62, 10), (4.6, 3.3, 16), (6.6, 3.1, 12))):
            slab(f'cable{i}', props.cable(N(2.4), N(.4), sag, i), (0, y, z), .006, pixel=P)
        self.neon = slab('neon', props.neon(['HOT', 'DINNERS'], 'ff5a6e'), (.80, 4.75, 1.62), .10, pixel=P)
        self.lamp('neon', (.62, 4.45, 1.70), None, .10, 6, (1, .26, .36))
        self.lamp('window', (-.85, 3.55, 2.2), None, .10, 5, (1, .62, .28))
        slab('missing', props.missing(), (-1.165, 2.75, 1.05), .006, turn=90, pixel=P)
        self.last = [slab('last_bin', T['bin'], (.13, 2.78, 0), .10, pixel=P), slab('last_poster', props.missing(), (.13, 2.71, .10), .006, pixel=.0105)]      # only in the last shot
        self.lamp('poster', (.45, 1.5, 1.35), (.13, 2.75, .45), .10, 7, (1, .86, .70))                          # his torch finds the poster first
        for k, x, y, z in (('barrel', .92, 3.95, 0), ('wine', .92, 3.93, .80), ('tyre', -.98, 4.0, 0), ('utility', -.98, 5.0, 0), ('milk', .96, 3.08, self.things['box'].h * P), ('gas', .98, 5.1, 0), ('rim', -.72, 4.6, 0), ('truck', .92, 6.1, 0), ('air', -.95, 6.1, 2.2), ('pot', -.80, 5.6, 0)):
            slab(k, T[k], (x, y, z), .10, pixel=P)
        slab('broom', T['broom'], (1.06, 3.5, 0), .03, pixel=P).rotation_euler = (0, math.radians(6), 0)
        pipe = planks(N(.09), N(4.4), GREY, 70, 14, wear=.45, along=True)
        for i, (x, y) in enumerate(((-1.12, 3.0), (1.12, 5.0), (-1.12, 6.6))):
            slab(f'pipe{i}', pipe, (x, y, 0), .07, pixel=P)
        for i, (x, y, w_, h_) in enumerate(((.10, 1.9, 1.2, .8), (-.35, 3.2, 1.0, .9), (.32, 4.6, 1.1, 1.0), (-.10, 6.0, 1.5, .9))):
            lay(f'puddle{i}', props.puddle(N(w_), N(h_), 30 + i), x, y - h_ / 2, .006 + .001 * i)
        plate = Skin(N(.30), N(.06), 3)
        plate.tone(.5 + 0 * plate.x, GREY, .4)
        slab('shade', plate, (-.96, 2.3, 2.56), .26, pixel=P)
        self.lamp('lamp', (-.92, 2.42, 2.46), None, .05, 30, (1, .64, .30))
        self.lamp('moon', (.4, -.8, 3.6), (0, 2.4, .8), .8, 80, (.45, .62, 1))
        self.lamp('street', (0, 9, 3.2), (0, 2, .8), 1.2, 160, (.50, .66, 1))
        self.lamp('face', (.25, -.35, 1.75), (0, 1.6, 1.0), .5, 9, (1, .84, .68), True)
        self.lamp('small', (.92, 1.15, 1.60), (.62, 2.25, .80), .25, 9, (1, .86, .70), True)             # his torch, from beside you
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
        self.wrong = slab('card_wrong', self.grin, (0, 0, 0), .014)
        self.him = folk.Person('him')
        torch = slab('torch', props.torch(), (0, 0, 0), .05, pixel=.0085)
        things = {'dad': {'torch': torch}, 'gran': {'umbrella': props.umbrella('umbrella', ('43326b', 'd8b75c'))}, 'mum': {}}
        self.real = {k: props.Holder(f'real_{k}', things=things[k], **KIN[k]) for k in KIN}
        self.kid, self.kid_all = self.child('kid', V((0, 0, 0)))
        self.thin, self.thin2 = slab('thin', self.small, (0, 0, 0), .010), slab('thin2', self.small2, (0, 0, 0), .010)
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
        self.all = [o for p in (self.him, *self.real.values()) for o in p.objects()] + self.kid_all + [self.thin, self.thin2, self.wrong, *self.toddle, *self.cards.values()]
        for o in self.all:
            self.only.objects.link(o)

    # ---- helpers ----
    def base(self, t, car=0., him=False, real=False, kid=False, hand=False, key=False):
        t = pace.now(t)                                          # the rain and the sign never slow down
        self.weather(t)
        for o in self.all:
            o.hide_render = True
            o.rotation_euler = o.rotation_euler if o in self.kid_all or o in self.cards.values() or o is self.wrong else (0, 0, 0)
        for p, on in ((self.him, him), *((p, real) for p in self.real.values())):
            for o in p.objects():
                o.hide_render, o.matrix_world = not on, Matrix()
        for o in self.kid_all:
            o.hide_render = not kid
        for p in self.me.parts.values():
            p.o.hide_render = not hand
        self.key.hide_render, self.note.hide_render = not key, key != 'note'
        self.level('face', 1)
        self.level('small', 0)
        self.level('poster', 0)
        for o in self.last:
            o.hide_render = True
        self.level('moon', 1)
        self.level('street', 1)
        self.level('near', 1.0 * bool(hand))
        self.neon.location.z = 1.62                               # it hangs higher where words are on the screen
        self.level('neon', 1 if math.sin(t * 31) + math.sin(t * 13.7) > -1.2 else .25)
        self.car.hide_render = car <= 0
        self.level('beams', car)
        for g in self.glare:
            g.hide_render = car <= 0
            power(g, .42 * car)
        for i, m in enumerate(self.mist):
            m.location.x = math.sin(t * .4 + i * 2) * .3

    def flat(self, p, line, y0, soft=.14):
        """Everything below the line has lost its depth."""
        for k, q in p.parts.items():
            # legs from the feet up, then the body with its clothes and arms in one piece, then the head: so nothing cuts through anything
            head, legs = k in ('head', 'nose') or k.startswith(('ear', 'hair')), k.startswith(('leg', 'roll', 'shoe', 'sole', 'tongue'))
            me = q.o.data
            c = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get('co', c)
            c = c.reshape(-1, 3)
            w = np.clip((line - c[:, 2]) / soft, 0, 1) if legs else np.full(len(c), np.clip((line - (1.30 if head else .72)) / (.34 if head else .44), 0, 1))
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
        """They slide in smiling. Each one says a thing families say, turns sideways, and is only a line. Then the lamp dies."""
        self.base(12.45 + t)
        self.neon.location.z = 2.6
        h = math.floor(t * 12 + 1e-6) / 12
        DARK, BOO = 2.78, 4.0
        for i, (k, x, y, late, off) in enumerate((('mum', -.44, 1.70, 0, 2.46), ('dad', .02, 2.0, .10, 1.34), ('gran', .46, 1.75, .05, 2.38))):
            o = self.cards[k]
            o.hide_render = False
            u = SM((h - late) / .72)
            v = SM((h - off) / .16)
            talk = {'dad': (.74, 1.3), 'gran': (1.66, 2.3)}.get(k, (9, 9))
            nod = 4 * math.sin((h - talk[0]) * 16) if talk[0] < h < talk[1] else 0     # it rocks a little, its mouth never moves
            gone = max(h - DARK - .06 * i, 0)
            o.location = (x + (-1, .1, 1)[i] * 20 * gone * gone, y + 5.2 * (1 - u), .02 + .03 * abs(math.sin(h * 13 + i)) * (u < 1))
            o.rotation_euler = (0, math.radians(nod), math.radians(540 * (1 - u) * (-1) ** i + 90 * v))
            o.hide_render = gone > .30
        q, jolt = t - BOO, 0
        if q > 0:                                                  # she was beside you the whole time
            o = self.wrong
            o.hide_render = False
            hq = math.floor(q * 12 + 1e-6) / 12
            o.location, o.rotation_euler = (.10 * (1 - SM(hq / .1)), .16 - .10 * SM(q / .6), .52), (0, 0, math.radians(90 - 90 * SM(hq / .09)))
            jolt = .012 * math.exp(-q * 5)
        k = 1 if t < DARK else .10 + .9 * (math.sin(t * 60) > .3) * (t < DARK + .22)
        self.level('lamp', k)
        self.level('moon', 2.1 if k > .5 or q > 0 else 1.1)
        self.level('street', 1.8 if k > .5 or q > 0 else 1.1)
        self.level('face', 3.4 * k if q <= 0 else 1.7)
        power(self.halo, .8 * k)
        to = np.interp(t, (0, .7, 1.0, 1.5, 1.8, 2.5, 2.8, 3.05, 3.5, 3.85, 4.0), (0, 0, .02, .02, .40, .40, 0, -.34, -.34, .40, 0))        # you look for them
        low = np.interp(t, (0, .75, 1.3, 2.7, 3.05, 4.0), (.80, .68, .60, .56, .78, .80))               # and you look at the one who speaks, closer each time
        lens = np.interp(t, (0, .75, 1.30, 1.75, 2.45, 2.80, 3.05, 4.0), (28, 30, 38, 38, 45, 45, 30, 28))
        self.eye(t, (0, -.30 - .10 * SM(t / 1.2), 1.12), (to, 2, low + .26 * SM((t - BOO + .15) / .2)), lens, 5, focus=2.2 if q < 0 else .50, shake=jolt)

    def flat_him(self, t):
        """Who are you? He gives you the key, tells you, waves, and goes flat from the feet up."""
        clock = lambda x: float(np.interp(x, (0, .9, 1.35, 1.8, 2.1, 3.2, 4.2, 4.4, 5.05), (0, .55, 1.0, 1.5, 1.8, 2.2, 2.9, 3.10, 3.85)))
        now = math.floor(t * 12 + 1e-6) / 12
        h = clock(now)
        self.base(20.4 + t, him=True, hand=h > 1.0, key=h > .8)
        give = SM((h - .75) / .45)
        took = SM((h - 1.55) / .25)
        gone = SM((h - 3.10) / .75)
        line = np.interp(h, (.35, 1.4, 2.1, 2.9), (0, .55, 1.02, 1.75))
        look = np.interp(h, (.3, .55, 1.0, 1.25), (0, 1, 1, 0))
        T = 20.4 + now
        said = voice.mouth(FILM, LINES[ONE_WHO], T, voice.mouth(FILM, LINES[GOT_OUT], T, 'press' if now < 1.2 else 'smile'))
        blink = any(q < now < q + .09 for q in (.60, 2.70, 4.0))
        self.him.look_like(eye='shut' if blink else 'open' if now < 1.0 else 'wet', brow='worry' if now < 1.0 else 'sad' if now < 4.1 else 'up', mouth=said, more=HURT + (('tears',) if now > 2.9 else ()))
        puff = .012 * math.sin(h * 7) * (h < 2)
        out = give * (1 - SM((h - 1.80) / .30))
        rh = A((-.24, -.06, .74)) * (1 - out) + A((-.12, -.42, 1.02)) * out
        me, bye = SM((now - 1.30) / .25) * (1 - SM((now - 2.75) / .25)), SM((now - 3.05) / .25)       # a hand on his own chest, later a small wave
        lh = A((.24, -.04, .74)) * (1 - me - bye) + A((.04, -.20, 1.03)) * me + A((.30 + .045 * math.sin(now * 15), -.18, 1.24)) * bye
        self.him.pose(at=(.02, 1.18, 0), bob=puff, nod=4 + 20 * look, tilt=7 * me - 8 * bye, lean=4, hands={'L': tuple(lh), 'R': tuple(rh)}, elbows={'R': (-.8, .4, -.6), 'L': (.8, .2, -.6)},
                      points={'R': tuple(A((0, -.2, -1)) * (1 - out) + A((.1, -1, .1)) * out), 'L': tuple(A((0, -.2, -1)) * (1 - me - bye) + A((-.9, -.1, .4)) * me + A((.35 * math.sin(now * 15), 0, 1)) * bye + A((.01, 0, 0)))},
                      palms={'R': (1, .2, -.4), 'L': tuple(A((-1, 0, 0)) * (1 - me - bye) + A((0, 1, 0)) * me + A((0, -1, 0)) * bye + A((0, .01, 0)))}, curl={'R': .55, 'L': .3 - .22 * bye})
        self.flat(self.him, line, 1.18)
        turned = SM((now - 3.62) / .34)                          # on the last two words he turns, and you see how thin he already is
        deg = 42 * turned + 48 * SM(gone * 1.25)
        self.level('face', 1 + 1.3 * turned)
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
        self.base(25.45 + t, car=car * .9, hand=True, key='note')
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
        """Round, breathing, talking, alive."""
        self.base(27.65 + t, car=.9, real=True)
        h = math.floor(t * 12 + 1e-6) / 12
        T = 27.65 + h
        speak = voice.mouth(FILM, LINES[THERE], T, voice.mouth(FILM, LINES[CAR], T, 'ah' if h < .9 else 'smile'))
        for k, x0, x1, y1, late, seed in (('mum', -.14, -.20, .92, 0, 0), ('dad', .58, .46, 1.55, .25, .3), ('gran', .22, .15, 2.15, .35, .6)):
            u = np.clip((h - late) / 1.75, 0, 1)
            y = 4.9 - (4.9 - y1) * (1 - (1 - u) ** 1.5)
            q = folk.walk(h * 1.5 + seed, stride=.24) if u < .97 else dict(lean=8, nod=4)
            arms = {'L': (.24, -.05, .74), 'R': (-.24, -.05, .74)}
            q['look'], q['tilt'] = 9 * math.sin(h * 3 + seed * 9), 5 * math.sin(h * 2.2 + seed * 5)
            blink = (h + seed) % 1.7 < .09
            if k == 'mum':
                o, come = SM((h - .85) / .4), SM((h - 1.95) / .25) * (.5 + .5 * math.sin((h - 1.95) * 11))        # arms open, then one hand says: come, come
                q['hands'] = {'L': (.24 + .16 * o, -.05 - .30 * o, .74 + .36 * o), 'R': tuple(A((-.24 - .14 * o, -.05 - .28 * o, .74 + .38 * o)) + A((.16, .16, .10)) * come)}
                q['curl'] = {'L': .15, 'R': .15 + .4 * come}
                face = dict(eye='shut' if blink else 'wide' if h < .9 else 'wet', brow='sad', mouth=speak, more=('tears', 'blush') if h > .8 else ())
            elif k == 'dad':                                     # a torch, and one look back over his shoulder
                back = SM((h - 1.35) / .2) * (1 - SM((h - 2.35) / .25))
                q['hands'] = {**arms, 'R': (-.17, -.32, 1.00)}
                q['points'], q['curl'], q['palms'] = {'R': (.1, -1, 0)}, {'R': .8, 'L': .4}, {'R': (1, 0, -.3)}
                q['held'], q['look'] = {'torch': ((-.165, -.42, .985), -90, 0)}, q['look'] * (1 - back) + 74 * back
                face = dict(eye='shut' if blink else 'wide' if back > .5 else 'open', brow='sad' if back > .5 else 'worry', mouth='grit' if back > .5 else 'press', more=('sweat',))
            else:                                                # an umbrella, and tears of joy
                q['hands'] = {'L': (.19, -.24, 1.02), 'R': (-.07, -.17, 1.06) if h > 1.2 else arms['R']}
                q['points'], q['curl'], q['palms'] = {'L': (0, -.7, .5), **({'R': (.5, -.1, .8)} if h > 1.2 else {})}, {'L': .85, 'R': .3}, {'L': (-1, 0, 0), 'R': (.4, .9, 0)}
                q['held'] = {'umbrella': ((.19, -.27, .98), 0, 5)}
                face = dict(eye='happy' if h > 1.2 else 'wide', brow='up' if h > 1.2 else 'sad', mouth='laugh' if h > 1.2 else 'ah', more=('tears', 'blush') if h > 1.2 else ())
            self.real[k].look_like(**face)
            self.real[k].pose(at=(x0 + (x1 - x0) * u, y, 0), **q)
        self.level('face', 1.9)
        self.eye(t, (.02, -.28, 1.22), (.02, 2, 1.12), 30, 5, focus=1.5 + 2.6 * (1 - SM(t / 1.8)), roll=1.2 * math.sin(t * 1.3))

    def smallest(self, t):
        """In her arms. Small steps in the wet. A voice you know. She opens her eyes, and then, slowly, you turn to look."""
        STEPS, SAYS, PAN, THERE, CLICK, TURN = .85, 2.30, 4.05, 6.95, 7.70, 8.35
        click = CLICK <= t < CLICK + .13                         # the same switch as in the house
        self.base(30.9 + t, car=.06 if click else .8, real=True)
        self.neon.location.z = 2.6
        h = math.floor(t * 12 + 1e-6) / 12
        for o in self.last:
            o.hide_render = False
        # her face: happy, then listening, then she knows that voice, and she knows it cannot be
        opened, knows = h > SAYS + .55, h > SAYS + 1.15
        self.real['mum'].look_like(eye='shut' if not opened else 'open' if not knows else 'aback', brow='calm' if not opened else 'sad', mouth='smile' if not opened else 'press' if not knows else 'oh', more=('tears',) if not knows else ('tears', 'sweat'))
        stiff = SM((h - SAYS - .45) / .4)
        self.real['mum'].pose(at=(-.07, .86, -.05), yaw=-8, look=4 + 5 * SM((h - SAYS - 1.1) / .9), tilt=(8 + 2 * math.sin(h * 1.7)) * (1 - stiff), nod=3 * (1 - stiff) - 2 * stiff, lean=12 - 7 * stiff, bob=.005 * math.sin(h * 2.6),
                              hands={'L': (.21, -.32, .84), 'R': (-.24, -.40, .98)}, elbows={'L': (.5, .5, -.9)}, curl={'L': .15 + .5 * stiff, 'R': .15 + .4 * stiff})
        for k in ('dad', 'gran'):
            for o in self.real[k].objects():
                o.hide_render = True
        # it has been standing there for a while
        o = self.thin if t < CLICK else self.thin2
        o.hide_render = False
        turn = 90 * SM((h - TURN) / .85)
        rock = 2.5 * math.sin((h - SAYS) * 8) if SAYS < h < SAYS + 1.6 else 0
        o.location, o.rotation_euler = (.62, 2.25, 0), (0, math.radians(rock), math.radians(turn))
        # the slow look: past her hair, past a poster on a bin, to a small crown
        v = SM((t - PAN) / (THERE - PAN))
        near = SM((t - THERE) / 2.2)
        dark = 0 if click else 1
        self.level('face', 1.05 * dark)
        self.level('poster', dark * SM((t - PAN - .5) / .8) * (1 - .45 * SM((t - THERE + .4) / .5)))
        self.level('small', 2.6 * dark * SM((t - THERE + .75) / .7))                    # first only a shape in front of the headlights
        if click:
            self.level('neon', 0)
        aim = V((-.12, .86, 1.16)).lerp(V((-.02, 1.6, 1.0)), SM(v * 2)).lerp(V((.60, 2.25, .80 + .05 * near)), SM(v * 1.35 - .35))
        self.eye(t, (.04 + .30 * v + .05 * near, -.30 + .62 * v + .16 * near, 1.12 - .14 * v), aim, 40 + 4 * near, 3.2, focus=1.14 + (1.90 - 1.14) * SM(v * 1.6 - .3) - .14 * near, roll=-1.2 * v)


FILM = 'already_home'
S, A1, B1, C1, D1, E1, G1, END = 10.85, 12.45, 17.10, 20.40, 25.45, 27.65, 30.90, 40.55        # where each shot starts on the picture clock
PACE = pace.Pace([                                             # picture second, film second
    (0, 0), (2.75, 3.2), (4.15, 4.9),                          # a walk home, and a look through the window
    (4.86, 6.0), (6.28, 7.9), (6.94, 8.7), (7.10, 9.0), (7.57, 10.2),       # "You're already home." Then a long quiet
    (8.15, 10.85), (9.06, 11.9), (9.35, 12.45), (10.85, 14.1),              # the window: fast
    (11.47, 14.75), (12.09, 15.55), (12.45, 16.2),             # the dead end
    (13.12, 17.1), (13.17, 17.5), (13.79, 18.4), (13.95, 18.65), (14.07, 19.0), (14.83, 20.4), (14.99, 20.65), (15.23, 21.2),          # a sentence, a silence, a line
    (15.50, 21.8), (15.53, 22.3), (15.95, 22.9), (16.30, 23.5), (16.45, 23.9), (17.10, 24.7),       # you look for her in the dark
    (18.70, 26.35), (19.12, 27.0), (19.42, 27.4), (20.40, 29.0),            # the fight: fast, then he gets his breath back
    (20.52, 29.4), (21.35, 30.7), (21.75, 31.2), (23.35, 33.3), (24.02, 33.95), (24.36, 34.5), (24.80, 35.3), (25.45, 36.5),           # the one who stayed
    (27.65, 39.2), (28.65, 40.4), (29.55, 41.7), (30.90, 43.3),             # the note, the family
    (END, 43.3 + END - 30.90)])                                # the last look, already slow by itself
SHOTS = PACE.shots([(0, S, Street, 'at'), (S, A1, Side, 'dead_end'), (A1, B1, Down, 'lines'), (B1, C1, Side, 'fight'), (C1, D1, Down, 'flat_him'), (D1, E1, Down, 'note_shot'), (E1, G1, Down, 'family'), (G1, END, Down, 'smallest')])

say = voice.say
LINES = PACE.lines([
    say(.10, 'where', 'WHERE ARE YOU?', .20, 'phone', cold=True),
    say(1.18, 'dinner', "DINNER'S|GETTING COLD.", .20, 'phone', cold=True),
    say(2.40, 'outside', "I'M RIGHT|OUTSIDE.", .20, 'street'),
    say(3.42, 'sweetheart', 'NO, SWEETHEART.', .20, 'phone', cold=True, words=[.06, .60]),
    say(4.86, 'home', "YOU'RE ALREADY|HOME.", .20, 'phone', cold=True),
    say(7.65, 'run', 'RUN!', .33, 'glass', db=4),
    say(9.18, 'death', "YOU'LL CATCH|YOUR DEATH!", .20, 'street', cold=True, pan=.25),
    say(A1 + .72, 'shoes', 'SHOES OFF.', .20, 'street', cold=True),
    say(A1 + 1.62, 'hands', 'HANDS WASHED.', .20, 'street', cold=True, pan=.45),
    say(A1 + 3.08, 'sit', 'SIT DOWN.', .20, 'ear', cold=True, pan=.75, db=-1),
    say(B1 + 2.02, 'over', "DINNER'S OVER.", .20, 'street', words=[.42, .74]),
    say(C1 + .12, 'who', 'WHO ARE YOU?', .20, 'near'),
    say(C1 + 1.35, 'one', 'THE ONE|WHO STAYED.', .20, 'near'),
    say(C1 + 2.95, 'out', 'SO THEY COULD|GET OUT.', .20, 'near', db=-1),
    say(E1 + 1.0, 'there', 'THERE YOU ARE!', .20, 'near'),
    say(E1 + 1.9, 'car', 'GET IN THE CAR!', .20, 'near'),
    say(G1 + 2.30, 'kid', "DINNER'S|GETTING COLD.", .74, 'street', cold=True, pan=.45)])
OVER, ONE_WHO, GOT_OUT, THERE, CAR = (next(i for i, q in enumerate(LINES) if q['name'] == n) for n in ('over', 'one', 'out', 'there', 'car'))


HALL = None                                                   # outdoors


def cues():
    """Every sound and the moment it belongs to. One clear sound for one thing you see, and nearly silence between them. The voices (LINES) go on top."""
    from soundtrack import bed, cue
    wet = [f'e_wet_{i}' for i in range(1, 10)]                # nine different footsteps
    step = lambda t, i, db=0., **k: cue(t, wet[i % 9], 'foley', db, cut=.42, label='step in the wet', **k)
    IN, SWITCH, BANG = 4.15, 7.02, 8.15
    out = [bed(0, IN, 'e_rain', -41, (.02, .03)), bed(IN, SWITCH + .14, 'rain_dull', -50, (.03, .05)), bed(BANG, A1 + 2.86, 'e_rain', -41, (.01, .10)),
           bed(A1 + 4.02, D1, 'e_rain', -41, (.02, .4)), bed(D1, END - .9, 'e_rain', -45, (.4, .3))]
    out += [step(.12 + i * .4167, i, -1) for i in range(7)]
    # inside: a quiet dinner, a switch, nothing at all
    out += [cue(6.28, 'e_plate_2', 'foley', -3, lowpass=4200),
            cue(SWITCH, 'e_switch_2', 'hit', -6, cut=.5, with_=[cue(0, 'e_switch_1', 'hit', -9, pitch=-5, cut=.6)], label='light switch')]
    # through the window
    out += [cue(BANG + .03, 'window_1', 'hit', 1.5, anchor='peak', with_=[cue(0, 'slam_1', 'hit', -4, lowpass=420), cue(.30, 'shards_2', 'foley', -4)], label='window'),
            cue(BANG + .91, 'body_1', 'hit', -4, with_=[cue(0, 'e_wet_2', 'foley', -2, pitch=-4)], label='landing')]
    out += [step(BANG + 1.20 + i * .263, i + 7, 0) for i in range(6) if i != 3]
    out += [cue(BANG + 1.96, 'e_bulb', 'hit', -1, label='street lamp pops', pan=-.2)]
    # the dead end
    out += [step(S + .07, 4, 1), step(S + .36, 5, 1),
            cue(S + .86, 'body_1', 'hit', -3, pitch=-2, label='into the wall'),
            cue(S + 1.08, 'body_2', 'hit', -7, cut=.4, label='fists on the wall'),
            cue(S + 1.16, 'e_pant', 'foley', -5, anchor='start', cut=1.0, fade_in=.05, fade_out=.3, label='out of breath')]
    # each one says a thing and turns round, then the lamp dies
    out += [cue(A1 + 1.42, 'flap_1', 'paper', 1, anchor='peak', cut=.9, label='he turns'),
            cue(A1 + 2.50, 'flap_3', 'paper', 3, anchor='peak', cut=.9, label='they turn'),
            cue(A1 + 2.80, 'e_switch_2', 'hit', -5, cut=.5, with_=[cue(0, 'e_switch_1', 'hit', -8, pitch=-5, cut=.6)], label='the same switch: the lamp dies'),
            cue(A1 + 4.04, 'slam_1', 'hit', 1, with_=[cue(0, 'e_boom', 'hit', -3)], label='scare')]
    # the fight
    out += [cue(B1 + .36, 'body_1', 'hit', -4, with_=[cue(.05, 'e_ball', 'hit', -4, cut=.6)], label='lands on the card'),
            cue(B1 + .76, 'e_whoosh', 'whoosh', 0),
            cue(B1 + .87, 'bin_1', 'hit', -3, cut=.8, pan=.3, with_=[cue(0, 'body_2', 'hit', -4)], label='into the bin'),
            cue(B1 + 1.36, 'whoosh_3', 'whoosh', 0),
            cue(B1 + 1.46, 'body_1', 'hit', 0, pan=.2, with_=[cue(0, 'e_land', 'hit', -3), cue(.08, 'crumple_3', 'hit', -7, cut=.7)], label='kick')]
    # the keys, and the hand goes flat
    out += [cue(C1 + 1.22, 'keys_1', 'foley', -3, pan=-.2), cue(C1 + 2.66, 'keys_2', 'foley', 0), cue(C1 + 4.72, 'flap_1', 'paper', 0, label='flat')]
    # the note, and a car behind it
    out += [cue(D1 + .20, 'flap_3', 'paper', 1, label='the note'),
            cue(D1 + .95, 'car', 'vehicle', 6, anchor='start', cut=1.9, fade_in=1.0, fade_out=.45, label='car stops')]
    # the family
    out += [cue(E1 + .10, 'e_door', 'hit', -8, anchor='peak', lowpass=1500, label='car door')]
    out += [step(E1 + .34 + .34 * i, i, -5 + 1.6 * i) for i in range(4)]
    out += [step(E1 + .51 + .68 * i, i + 4, -8 + 2 * i, pan=.35) for i in range(2)]
    # the smallest one: you hear it before you see it
    out += [cue(G1 + .85 + .42 * i, wet[8 - i], 'foley', -8 + 1.8 * i, cut=.3, pitch=4, pan=(.7, .6, .5)[i], label='small step') for i in range(3)]
    out += [cue(G1 + 7.70, 'e_switch_2', 'hit', -6, cut=.5, with_=[cue(0, 'e_switch_1', 'hit', -9, pitch=-5, cut=.6)], label='the same switch'),
            cue(G1 + 8.72, 'flap_2', 'paper', 1, label='flat'),
            cue(G1 + 9.22, 'e_boom', 'hit', 0, with_=[cue(0, 'slam_1', 'hit', -11, lowpass=300)], label='the end')]
    return PACE.cues(out)
