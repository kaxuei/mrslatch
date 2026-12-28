"""Profile pictures for the new account, made with the same people, paint and light as the films.
python stage.py brand/profile.py out.png 1080 1080 64 0 1 2 3     one picture for each second (0 coat, 4 door, 5 zipped, 6 mask, 7 suitcase)"""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np

import folk
from paint import plate, tiles
from pixel import Part, Skin, pal, slab
from robbing_the_bank import Robber
from stage import N, P, Stage, planks, shine
from wrong_suitcase import case

A = np.array
WALL = pal('06101f', '0b1c33', '12304e', '1c4a6c', '2f6f90')
GONE = ('palm', 'finger', 'neck', 'shirt', 'collar', 'seat', 'leg', 'roll', 'shoe', 'sole', 'tongue')


class Portrait(Stage):
    air = (.020, .040, .070)

    def build(self):
        w = Skin(N(4), N(4), 5)
        w.tone(np.clip(.52 + (w.blotch(26, 4) - .5) * .55 + (w.blotch(7, 6) - .5) * .18, 0, 1), WALL, .6)
        slab('wall', w, (0, 1.5, -.6), .05, pixel=P)
        y, x = np.mgrid[0:200, 0:200] / 199. - .5
        ring = np.clip(1 - np.hypot(x, y) * 2.0, 0, 1) ** 1.2
        self.halo = shine('halo', ring[..., None] * A((.30, .62, .86)), (0, 1.40, .98), (1.75, 1.75), .34, flat=True, steps=0)
        self.empty = self.person('empty', hollow=True)
        self.you = self.person('you')
        self.lamp('key', (-1.0, -1.5, 2.3), (0, 0, 1.0), .5, 44, (1, .84, .62))
        self.lamp('rim', (.9, .8, 1.9), (0, 0, 1.1), .3, 60, (.45, .72, 1))
        self.lamp('rim2', (-.9, .9, 1.5), (0, 0, 1.0), .3, 26, (1, .66, .34))
        self.lamp('low', (.6, -1.6, .5), (0, 0, 1.0), .6, 9, (.50, .72, 1))
        self.lamp('wall', (0, .2, 2.6), (0, 1.5, 1.2), .8, 7, (.36, .66, 1))

    def person(self, name, hollow=False):
        p = folk.Person(name=name, lower=False)
        if hollow:
            for k in list(p.parts):
                if k in p.fixed or k.startswith(GONE):
                    bpy.data.objects.remove(p.parts.pop(k).o)
            p.fixed = {}
        return p

    def only_show(self, who):
        for p in (self.empty, self.you):
            for q in p.parts.values():
                q.o.hide_render = p is not who

    def hips(self, t):
        """Nobody is in it, and it is very sure of itself."""
        self.only_show(self.empty)
        self.empty.pose(yaw=14, lean=-3, hands={'L': (.21, -.10, .80), 'R': (-.21, -.10, .80)}, elbows={'L': (1, .15, 0), 'R': (-1, .15, 0)})
        self.look((.05, -1.95, 1.52), (.0, 0, .99), 78, 5, roll=0)

    def wave(self, t):
        """Nobody is in it, and it says hello."""
        self.only_show(self.empty)
        self.empty.pose(yaw=10, lean=-2, tilt=0, hands={'L': (.40, -.10, 1.40), 'R': (-.20, -.06, .76)}, elbows={'L': (1, .2, -.8), 'R': (-1, .3, 0)})
        self.look((.05, -2.25, 1.46), (.09, 0, 1.06), 68, 5, roll=-2)

    def face(self, t):
        self.only_show(self.you)
        self.you.look_like(eye='aside', brow='worry', mouth='press')
        self.you.pose(yaw=-10, look=-4, nod=2, tilt=5, hands={'L': (.24, -.05, .72), 'R': (-.24, -.05, .72)})
        self.look((0, -1.6, 1.36), (.0, 0, 1.25), 80, 5)

    def back(self, t):
        self.only_show(self.you)
        self.you.pose(yaw=168, look=-34, nod=2, hands={'L': (.24, -.05, .72), 'R': (-.24, -.05, .72)})
        self.look((0, -1.9, 1.36), (.0, 0, 1.18), 78, 5)


HANG = {'L': (.24, -.05, .72), 'R': (-.24, -.05, .72)}
DOOR = pal('14100f', '3a1a1c', '6a2a26', '9a4234', 'c8664a')
STONE = pal('10131c', '232a3a', '3b4558', '5c687a', '8d98a4')


class Peephole(Portrait):
    """The round picture is the hole in your own door. Somebody inside is looking at you."""
    def build(self):
        self.you = self.person('you')
        W, D = 1.25, 2.6
        w = Skin(N(2.5), N(2.6), 5)
        low = w.y > w.h - N(1.0)
        w.tone(np.clip(.60 + (w.blotch(20, 4) - .5) * .5 - .25 * ((w.x % 40 < 1) & low), 0, 1), WALL, .5)
        w.tone(np.clip(.45 + (w.blotch(12, 6) - .5) * .4, 0, 1), pal('1a0d10', '3a1a1c', '5c2a26', '7d4234'), .4, low)
        slab('back', w, (0, D, 0), .05, pixel=P)
        s = Skin(N(3.2), N(2.6), 7)
        low = s.y > s.h - N(1.0)
        s.tone(np.clip(.55 + (s.blotch(20, 4) - .5) * .5, 0, 1), WALL, .5)
        s.tone(np.clip(.45 + (s.blotch(12, 6) - .5) * .4, 0, 1), pal('1a0d10', '3a1a1c', '5c2a26', '7d4234'), .4, low)
        for k in (-1, 1):
            slab('side', s, (k * W, 1.0, 0), .05, turn=-90 * k, pixel=P)
        d = planks(N(.86), N(2.0), DOOR, 26, 4, wear=.1)
        d.c[(np.hypot(d.x - 10, d.y - d.h * .52) < 4)] = pal('eebd55')[0]
        slab('far_door', d, (.25, D - .06, 0), .05, pixel=P)
        t = tiles(N(2.6), N(3.4), 30, STONE, 4, .10, .5)
        g = slab('floor', t, (0, -.7, -.02), .02, pixel=P, tile=.004)
        g.rotation_euler = (math.radians(-90), 0, 0)
        c = slab('roof', plate(N(2.6), N(3.4), WALL, 4, (0, 0), .2, .7), (0, -.7, 2.6), .02, pixel=P)
        c.rotation_euler = (math.radians(-90), 0, 0)
        b = Skin(34, 9, 2)
        b.c[:], b.glow[:] = pal('ffe2a0')[0], 7
        slab('bulb', b, (0, 1.0, 2.50), .30, pixel=P)
        self.lamp('hall', (0, .95, 2.35), (0, .6, 0), .5, 95, (1, .78, .46))
        self.lamp('back', (0, 1.7, 2.3), (0, 2.6, 1.0), .6, 60, (.40, .72, 1))
        self.lamp('face', (-.30, -.75, 1.80), (0, 0, 1.25), .25, 17, (1, .86, .66))
        self.lamp('cold', (.6, .5, 1.7), (0, 0, 1.2), .2, 26, (.42, .70, 1))

    def knock(self, t):
        self.you.look_like(eye='open', brow='worry', mouth='smile')
        self.you.pose(at=(0, .02, 0), yaw=4, lean=9, look=0, nod=-3, tilt=8, hands={'L': (.215, -.30, 1.17), 'R': (-.24, -.05, .72)}, elbows={'L': (1, .2, -.6)}, points={'L': (-.1, -.2, 1)}, palms={'L': (0, -1, 0)}, curl={'L': .95, 'R': .5})
        c = self.eyes.data
        self.look((.035, -.455, 1.30), (.035, 0, 1.235), 50, 16, focus=.4)
        c.type = 'PANO'
        for o in (c, getattr(c, 'cycles', None)):
            if o is not None and hasattr(o, 'panorama_type'):
                o.panorama_type, o.fisheye_fov = 'FISHEYE_EQUIDISTANT', math.radians(150)

    def draw(self, path):
        import cv2
        super().draw(path)
        p = cv2.imread(path).astype(float)
        h, w = p.shape[:2]
        k = max(1, round(w / 180))                                # the ring is made of the same square pixels as the films
        y, x = (np.mgrid[0:h, 0:w] // k + .5) * k
        x, y = (x - w / 2) / (w / 2), (y - h / 2) / (h / 2)
        r, a = np.hypot(x, y), np.arctan2(y, x)
        p *= (1 - .55 * np.clip((r - .60) / .28, 0, 1) ** 2)[..., None]
        light = .50 + .36 * np.cos(a + 2.2) + .30 * np.cos((r - .935) / .065 * 1.6) - .30
        dots = (((x * w / 2 / k).astype(int) + (y * h / 2 / k).astype(int)) % 2) * .10
        brass = pal('2a1206', '6e3a10', 'b8721c', 'eab043', 'ffe6a0')
        tone = np.clip(((light + dots) * 5).astype(int), 0, 4)
        ring = r > .875
        p[ring] = (brass * 255)[tone][..., ::-1][ring]
        p[(r > .855) & (r <= .875)] = (8, 6, 10)
        p[r > 1] = brass[0][::-1] * 255
        cv2.imwrite(path, p)


class Masked(Portrait):
    """The mask from the bank. You are not the only one who has it."""
    def person(self, name, hollow=False):
        return super().person(name, True) if hollow else Robber(name='you', lower=False)

    def on(self, t):
        self.only_show(self.you)
        self.you.look_like(mask=1)
        self.you.pose(yaw=-8, look=0, nod=3, tilt=11, hands=HANG)
        self.look((0, -1.62, 1.33), (.0, 0, 1.255), 82, 6)


class Hug(Portrait):
    """The red suitcase. You hold on to it, and you should not."""
    def build(self):
        super().build()
        self.bag = slab('bag', case(1, True, handle=False), (0, 0, 0), .12, pixel=.0088)

    def hold(self, t):
        self.only_show(self.you)
        self.you.look_like(eye='aside', brow='worry', mouth='press')
        self.you.pose(yaw=0, lean=2, look=3, nod=5, tilt=-5, hands={'L': (.200, -.33, .90), 'R': (-.200, -.33, .80)}, elbows={'L': (1, .1, -.2), 'R': (-1, .1, -.2)}, points={'L': (-.75, -.5, .1), 'R': (.75, -.5, .1)}, palms={'L': (-1, .5, 0), 'R': (1, .5, 0)}, curl={'L': .45, 'R': .45})
        self.bag.location, self.bag.rotation_euler = (0, -.27, .585), (0, math.radians(-6), 0)
        self.look((0, -2.0, 1.40), (.0, 0, 1.115), 74, 6)


class Zipped(Portrait):
    """Your coat, zipped up to your eyes. You are not coming out."""
    def build(self):
        super().build()
        for k in ('coat', 'lining', 'hood', 'collar', 'shirt', 'neck'):
            bpy.data.objects.remove(self.you.parts.pop(k).o)
        rows = [(1.246, .150, .166, -.010), (1.252, .161, .178, -.010), (1.240, .165, .184, -.009), (1.212, .163, .180, -.006), (1.180, .152, .164, .000), (1.162, .142, .146, .004), (1.150, .150, .140, .006), (1.120, .186, .138, .004), (1.02, .194, .142, 0), (.90, .190, .140, 0), (.78, .194, .142, 0), (.66, .200, .145, 0)]
        self.you.parts['zipped'] = Part('zipped', folk.loft(rows, 18), self.front(pal('6b3410', 'a8590f', 'd9860f', 'f2ad1f', 'ffd35a')), True, (False, False))

    def front(self, c):
        def paint(w, h):
            s = Skin(w, h, 8)
            x = s.x - w // 2
            seam = int(h * .235)
            v = .62 + (s.blotch(14, 5) - .5) * .44 + (s.blotch(5, 9) - .5) * .10 - .16 * np.clip(1 - abs(s.y - seam) / 5, 0, 1)
            s.tone(np.clip(v, 0, 1), c, .38)
            band = abs(x) < 6
            s.tone(np.clip(v + .12, 0, 1), c, .5, band)
            s.line(abs(x) == 6, c[0], 0)
            s.line((abs(x) == 1) & (s.y % 2 == 0) | (abs(x) == 0) & (s.y % 2 == 1), pal('cfd6d8')[0], .9, .25)
            s.line((abs(x) < 3) & (s.y >= 5) & (s.y < 9) | (abs(x) < 2) & (s.y >= 9) & (s.y < 17), pal('f4f0dc')[0], .9, .2)
            s.line((s.y == seam) & ~band, c[0], 0)
            s.line((s.y == seam + 2) & (s.x % 3 > 0) & ~band, c[-1], .7)
            s.line((s.y == 5) & (s.x % 3 > 0) & ~band, c[1], 0)
            return s
        return paint

    def hide(self, t):
        self.only_show(self.you)
        self.you.look_like(eye='wide', brow='worry', mouth='press')
        self.you.pose(yaw=0, look=-3, nod=-5, tilt=5, hands=HANG)
        self.look((0, -1.62, 1.34), (.0, 0, 1.262), 82, 6)


SHOTS = [(i, i + 1, place, what) for i, (place, what) in enumerate((
    (Portrait, 'hips'), (Portrait, 'wave'), (Portrait, 'face'), (Portrait, 'back'),
    (Peephole, 'knock'), (Zipped, 'hide'), (Masked, 'on'), (Hug, 'hold')))]
