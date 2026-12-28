"""The two banners of Bad Coat Day, made with the same people, paint and light as the films.
python stage.py brand/banners.py out.png 1920 1080 48 0      the coat rack: the strip behind the TikTok profile (the middle 686 of 1080 is what shows)
python stage.py brand/banners.py out.png 3240 1920 48 1      the night street: cut it into three covers of 1080 x 1920 (python brand/cut.py)"""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks', f'{HERE}/brand']
import bpy
import numpy as np
from mathutils import Vector as V

import cutouts
import folk
import props
from paint import plate, tiles, writing
from pixel import Skin, pal, slab
from profile import WALL, Portrait, Zipped
from robbing_the_bank import BRASS, CROWD, GRAN, GREEN, KID, BOSS, MARBLE, WOOD, leaf, make, mask_skin
from home import Home
from stage import GREY, N, P, WHITE, Actor, Bits, planks, shine
import street
from street import Street, facade, shingles, stones
from already_home import HOWL
from wrong_suitcase import STEEL, apron, case, pane

A = np.array


class Rack(Zipped):
    """Seven coats on seven hooks. One of them is not empty."""
    X = [(i - 3) * .52 for i in range(7)]
    WHO = 4                                                     # the fifth one: right of the middle, where no profile picture or name sits

    def build(self):
        w = planks(N(6), N(2.2), pal('0a1a30', '12304e', '1c4a6c', '2c668c', '4a8cb0'), 26, 5, wear=.10, along=True)
        w.up *= .6
        slab('wall', w, (0, .42, 0), .05, pixel=P)
        slab('skirt', planks(N(6), N(.16), pal('081222', '10253f', '1a3a58', '2a5678'), 300, 4), (0, .38, 0), .06, pixel=P)
        slab('rail', planks(N(6), N(.13), WOOD, 160, 6, wear=.12), (0, .34, 1.235), .06, pixel=P)
        f = slab('floor', tiles(N(6), N(3), 30, pal('0e1826', '1a2a3e', '2b4058', '435d76', '6a86a0'), 4, .12, .5), (0, -2.4, -.02), .02, pixel=P, tile=.004)
        f.rotation_euler = (math.radians(-90), 0, 0)
        r = np.random.default_rng(12)
        self.coats = []
        for i, x in enumerate(self.X):
            hook = Skin(9, 22, i)
            q = (abs(hook.x - 4) < 1.6) & (hook.y < 17) | (np.hypot(hook.x - 4, hook.y - 3) < 3.3) | (np.hypot(hook.x - 4, hook.y - 17) < 4.2) & (hook.y > 15)
            hook.tone(np.clip(.85 - hook.y / 40, 0, 1), BRASS, .3)
            hook.a, hook.rough[:] = q, .2
            slab('hook', hook, (x, .28, 1.175), .05, pixel=P)
            if i == self.WHO:
                continue
            p = self.person(f'coat{i}', hollow=True)
            s = r.uniform(-1, 1, 4)
            p.pose(at=(x, .10, .055), yaw=9 * s[0], lean=-2, tilt=0, hands={'L': (.235 + .012 * s[1], .0, .565), 'R': (-.235 + .012 * s[2], .0, .565)}, elbows={'L': (.3, 1, 0), 'R': (-.3, 1, 0)})
            self.coats.append(p)
        self.empty = self.coats[0]
        self.you = folk.Person(name='you')                       # legs too: his shoes stand under the rail
        for k in ('coat', 'lining', 'hood', 'collar', 'shirt', 'neck'):
            bpy.data.objects.remove(self.you.parts.pop(k).o)
        rows = [(1.246, .150, .166, -.010), (1.252, .161, .178, -.010), (1.240, .165, .184, -.009), (1.212, .163, .180, -.006), (1.180, .152, .164, .000), (1.162, .142, .146, .004), (1.150, .150, .140, .006), (1.120, .186, .138, .004), (1.02, .194, .142, 0), (.90, .190, .140, 0), (.78, .194, .142, 0), (.66, .200, .145, 0)]
        from pixel import Part
        self.you.parts['zipped'] = Part('zipped', folk.loft(rows, 18), self.front(pal('6b3410', 'a8590f', 'd9860f', 'f2ad1f', 'ffd35a')), True, (False, False))
        self.you.parts['zipped'].o.location = (self.X[self.WHO], .06, 0)
        # one lamp over him, and you can see it
        sh = Skin(40, 16, 3)
        sh.tone(np.clip(.8 - abs(sh.x - 19.5) / 28, 0, 1), STEEL, .3)
        sh.a = abs(sh.x - 19.5) < 5 + sh.y
        sh.c[sh.y > 12], sh.glow[sh.y > 12] = pal('ffe2a0')[0], 6
        X = self.X[self.WHO]
        for x in (-1.04, X):
            slab('shade', sh, (x, -.10, 1.69), .16, pixel=P)
            slab('cord', plate(2, N(1.2), STEEL, 2, (0, 0), 0, .4), (x, -.06, 1.87), .02, pixel=P)
        self.lamp('him', (X, -.55, 1.78), (X, .05, 1.0), .12, 30, (1, .82, .56))
        self.lamp('other', (-1.04, -.55, 1.78), (-1.04, .1, .9), .12, 24, (1, .82, .56))
        self.lamp('fill', (-1.6, -3.2, 2.4), (0, 0, 1.0), 1.4, 44, (.62, .80, 1))
        self.lamp('low', (1.8, -2.4, .5), (0, 0, .9), .9, 14, (.44, .70, 1))

    def coats_only(self, t):
        X = self.X[self.WHO]
        self.you.look_like(eye='aside', brow='worry', mouth='press')
        self.you.pose(at=(X, .06, 0), yaw=0, look=4, nod=-5, tilt=4, hands={'L': (.245, .0, .58), 'R': (-.245, .0, .58)}, elbows={'L': (.3, 1, 0), 'R': (-.3, 1, 0)})
        self.look((.12, -4.6, 1.16), (.12, 0, 1.075), 112, 9)


def column(h):
    w = 38
    s = Skin(w, h, 4)
    x = abs(s.x - w / 2 + .5)
    flute = (s.x % 6 == 2)
    s.tone(np.clip(.86 - (s.x / w) ** 1.5 * .55 - .22 * flute + (s.blotch(9, 3) - .5) * .22, 0, 1), MARBLE, .4)
    cap = (s.y < 13) | (s.y > h - 13)
    s.tone(np.clip(.8 - .10 * (s.y % 5) + (s.blotch(6, 2) - .5) * .2, 0, 1), MARBLE, .3, cap)
    s.a = cap | (x < 14.5)
    s.a &= ~((s.y < 13) & (x > 19 - s.y * .35)) | (s.y < 5)
    return s


def pediment(w, h):
    """The triangle on top of the bank. The face in it is the mask."""
    s = Skin(w, h, 6)
    x = abs(s.x - w / 2 + .5)
    slope = h - x * h / (w / 2)
    s.a = (h - s.y) < np.maximum(slope, 9)
    s.tone(np.clip(.26 + (s.blotch(16, 3) - .5) * .4, 0, 1), MARBLE, .4)
    rim = s.a & (((slope - (h - s.y)) < 7) | (s.y > h - 9))
    s.tone(np.clip(.6 - .10 * (s.y % 3), 0, 1), MARBLE, .3, rim)
    m = mask_skin(30, 34, far=True)
    m.a = (((m.x - 14.5) / 15.2) ** 2 + ((m.y - 15.5) / 18.5) ** 2) < 1
    j, i = np.nonzero(m.a)
    s.c[j + h - 60, i + w // 2 - 15] = m.c[j, i] * .8
    return s


def tail(w=104, h=130):
    """The fin of a plane standing behind the hall, with a red light on top."""
    s = Skin(w, h, 7)
    k = s.y / h
    s.a = (s.x > 4 + 10 * k) & (s.x < 26 + 76 * k ** .9) & (s.y > 5) | (abs(s.x - 14) < 3) & (s.y < 6)
    s.tone(np.clip(.78 - k * .3 + (s.blotch(14, 3) - .5) * .25 - .5 * ((s.x > 23 + 76 * k ** .9) | (s.x < 7 + 10 * k)), 0, 1), pal('1c2c46', '35507a', '6485a8', 'a8c4d8', 'dcecf4'), .4)
    band = s.a & (s.y > 40) & (s.y < 58)
    s.tone(np.clip(.72 + (s.blotch(9, 3) - .5) * .3, 0, 1), pal('6b3410', 'a8590f', 'd9860f', 'f2ad1f', 'ffd35a'), .4, band)
    s.glow[s.a] = .16
    top = s.y < 6
    s.c[top], s.glow[top] = pal('ff4a3a')[0], 12
    return s


def board(rows, ink, ground, edge, w=184, size=30):
    """A shop sign with fat letters, so that it can be read on a phone."""
    from PIL import Image, ImageDraw, ImageFont
    f, gap = ImageFont.truetype(f'{HERE}/fonts/Lilita.ttf', size), size - 2
    h = gap * len(rows) + 14
    im = Image.new('1', (w, h))
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    for i, r in enumerate(rows):
        d.text(((w - f.getlength(r)) // 2, 6 + i * gap - size * .10), r, 1, f)
    s = plate(w, h, ground, 3, (0, 0), .4, .42, .5)
    q = A(im)
    low = np.roll(q, 2, 0) & ~q                                  # a dark edge under each letter
    s.c[low], s.up[low] = ground[0] * .5, 0
    s.c[q], s.up[q], s.glow[q] = ink, .6, .30
    rim = (s.x < 3) | (s.x > w - 4) | (s.y < 3) | (s.y > h - 4)
    s.c[rim], s.glow[rim] = edge * .6, 0
    return s


def turf(w, h):
    """The street's ground, but the grass near the camera comes in slowly instead of starting at a line."""
    s = stones(w, h, pal('151a28', '262d3e', '3b4356', '566073', '7e8896'), 17, 9, .13)
    grass = s.blotch(34, 5) * .7 + s.blotch(8, 6) * .3 + .35 * np.exp(-((s.y - h * .06) / (h * .05)) ** 2) + .25 * np.clip((s.y / h - .80) / .20, 0, 1) > .66
    g = Skin(w, h, 6)
    g.tone(np.clip(.4 + (g.blotch(3, 5) - .5) * .9, 0, 1), pal('0b1c1b', '14302a', '22493a', '3a6b4c'), .5)
    s.c[grass], s.up[grass] = g.c[grass], g.r.random((h, w))[grass]
    s.rough[:] = np.where(s.edge < .13, .16, .34)
    s.rough[grass] = .8
    pool = (s.blotch(30, 15) * .75 + s.blotch(9, 17) * .25 > .60) & ~grass
    s.c[pool], s.up[pool], s.rough[pool] = s.c[pool] * .45, .5, .03
    return s


street.ground = turf


class Night(Street):
    """One street, three films: the bank, the airport, your house. A profile shows the newest post on the left, so the first film stands on the right.
    You run home from the bank, and you are already there."""
    LEFT, WIDE = -7.55, 2.9                                       # where the first piece starts, how wide one piece is

    def more(self):
        super().more()
        self.line = {k: cutouts.sprites(f'bank7_{k}', make(k, far=True), q, P) for k, q in (('gran', GRAN), ('boss', BOSS), ('kid', KID), ('teal', CROWD))}

    def __init__(self, w, h, spp):
        super().__init__(w, h, spp)
        self.show(True)
        kill = ('rim', 'house', 'roof', 'gutter', 'door', 'step', 'post', 'letterbox', 'hydrant', 'pot', 'bin', 'bags', 'crate', 'basket', 'mat', 'fence', 'tree', 'tree2', 'corner', 'pipe', 'cable0', 'cable1', 'town0', 'ball', 'grass0', 'grass1', 'grass2', 'grass3')
        self.side_only = [o for o in self.side_only if o.name.split('.')[0] not in kill]
        for o in list(bpy.data.objects):
            if o.name.split('.')[0] in kill:
                bpy.data.objects.remove(o)
        self.house()
        self.airport()
        self.bank()
        self.air_()
        s = self.s
        s.cycles.transparent_max_bounces = 24
        for m in bpy.data.materials:
            m.cycles.emission_sampling = 'NONE'

    def lamp(self, at, to, size, energy, color, people=False):
        from stage import lamp
        o = lamp(at, to, size, energy, color)
        if people:
            o.light_linking.receiver_collection = bpy.data.collections['you']
        return o

    # ---- the three places ----
    def house(self):
        x0, x1 = -1.74, 1.70
        W = N(x1 - x0)
        slab('house', facade(W, N(3.16), [(-x0 - .33, -x0 + .33, .71, 1.83)]), ((x0 + x1) / 2, 1.02, 0), .06, pixel=P)
        r = slab('roof', shingles(N(3.5), N(1.5), 4), ((x0 + x1) / 2 - .03, .60, 3.02), .05, pixel=P)
        r.rotation_euler = (math.radians(-38), 0, 0)
        slab('gutter', planks(N(3.5), N(.09), GREY, 120, 12, wear=.35), ((x0 + x1) / 2 - .03, .54, 2.96), .08, pixel=P)
        slab('corner', planks(N(.12), N(3.1), GREY, 40, 9, wear=.3, along=True), (x0 + .02, .98, 0), .06, pixel=P)
        rim = lambda x, y: (x >= 8) & (x < N(.78) - 8) & (y >= 8) & (y < N(1.24) - 8)
        slab('frame_', planks(N(.78), N(1.24), WHITE, 400, 5, rim, wear=.24), (0, .97, .66), .06, pixel=P)
        self.lamp((0, 1.10, 1.78), (0, 1.6, 1.25), .12, 9, (1, .80, .54))
        self.lamp((0, 1.09, .90), (0, 1.5, 1.35), .12, 4, (1, .74, .46))
        self.sign(("YOU'RE", 'ALREADY', 'HOME'), (-.32, .36, 2.00), 'ffdf9a', WOOD[:3], 'ffd98a')

    def sign(self, rows, at, ink, ground, edge):
        s = board(rows, pal(ink)[0], ground, pal(edge)[0])
        slab('sign', s, at, .07, pixel=P)
        for k in (-1, 1):                                        # a small lamp on an arm at each end
            q = Skin(20, 10, 2)
            q.tone(np.clip(.8 - abs(q.x - 9.5) / 15, 0, 1), STEEL, .3)
            q.a = abs(q.x - 9.5) < 3 + q.y
            q.c[q.y > 7], q.glow[q.y > 7] = pal('ffe2a8')[0], 6
            slab('arm', q, (at[0] + k * s.w * P * .30, at[1] - .14, at[2] + s.h * P + .02), .08, pixel=P)
        self.lamp((at[0], at[1] - .55, at[2] + s.h * P + .10), (at[0], at[1], at[2] + .5), .3, 2.6, (1, .84, .60))

    def airport(self):
        L, R = -4.66, -1.76
        X = (L + R) / 2
        slab('hall', pane(N(R - L), N(3.0), 81, STEEL, 22), (X, .62, 0), .08, pixel=P)
        slab('apron', apron(300, 176, 8), (X, 2.4, -.42), .02, pixel=.0225)
        for x in (L, R):
            slab('side', plate(N(1.7), N(3.0), STEEL, 3, (40, 0), .4, .3), (x, 1.5, 0), .03, turn=90, pixel=P)
        slab('lip', plate(N(R - L + .1), N(.20), STEEL, 6, (82, 0), .4, .66), (X, .40, 2.96), .30, pixel=P)
        f = slab('inside', tiles(N(R - L), N(1.8), 34, pal('18283e', '2a435c', '43637c', '66889c', '9ab4bc'), 2, .12), (X, .60, .004), .02, pixel=P, tile=.004)
        f.rotation_euler = (math.radians(-90), 0, 0)
        slab('tail', tail(), (L + 1.0, 3.4, 2.45), .04, pixel=.0175)
        self.sign(('THE', 'WRONG', 'SUITCASE'), (X, .22, 2.00), 'ffc060', pal('0a0f1a', '101828', '182238'), 'ffb65a')
        self.lamp((X, -.05, 1.97), (X, -.5, 0), .3, 40, (.72, .86, 1))
        self.lamp((X, 1.4, 2.7), (X, 2.4, .9), .6, 34, (.44, .66, 1))

    def bank(self):
        L, R = -8.0, -4.68
        X = -6.10
        wall = Skin(N(R - L), N(3.0), 3)
        wall.tone(np.clip(.44 + (wall.blotch(40, 4) - .5) * .34 + (wall.blotch(10, 5) - .5) * .16 - .24 * ((wall.y % 30 == 0) | ((wall.x + (wall.y // 30 % 2) * 26) % 52 == 0)), 0, 1), MARBLE, .4)
        D = -6.55                                                 # the door
        col = lambda x: (x - L) / P
        wall.a = ~((abs(wall.x - col(D)) < N(.46)) & (wall.y > wall.h - N(1.86)))
        slab('bank', wall, ((L + R) / 2, .98, 0), .10, pixel=P)
        w = N(.45)
        for k, flip in ((-1, False), (1, True)):
            slab('leaf', leaf(w, N(1.85), flip), (D + k * .225, .95, .0), .05, pixel=P)
        gl = Skin(100, 190, 3)
        gl.tone(np.clip(.9 - gl.y / 190 * .5 + (gl.blotch(20, 4) - .5) * .3, 0, 1), pal('6a3a10', 'b87428', 'f0b458', 'ffe6a8'), .5)
        gl.glow[:] = 1.5
        slab('gold', gl, (D, 1.25, 0), .02, pixel=.0125)
        c = column(N(2.0))
        for x in (-7.40, -5.76, -5.02):
            slab('column', c, (x, .52, .14), .30, pixel=P)
        slab('beam', plate(N(R - L), N(.94), MARBLE, 6, (0, 0), .3, .50), ((L + R) / 2, .46, 2.12), .40, pixel=P)
        slab('ped', pediment(N(3.3), N(1.0)), (-6.22, .42, 3.06), .30, pixel=P)
        slab('step', stones(N(R - L), N(.14), pal('4a3f36', '7a6a58', 'a8967c', 'd2c0a0'), 30, 8), ((L + R) / 2, .20, 0), 1.0, pixel=P)
        self.sign(("EVERYONE'S", 'ROBBING', 'THE BANK'), (X, .20, 2.02), 'ffe9a4', GREEN[:3], 'eebd55')
        self.lamp((D, .55, 1.55), (D, -1.4, .2), .5, 60, (1, .72, .38))
        self.lamp((X, -.05, 1.98), (X, .2, 0), .4, 22, (1, .80, .54))

    def air_(self):
        """The sky, the rain, a string of lamps from roof to roof, and the money you are losing."""
        sky = bpy.data.objects['sky']
        sky.location, sky.scale = (-4.2, 26, -15.0), (-1.12, 1, 1.12)
        bpy.data.objects['ground'].location.x = -3.2
        self.only = bpy.data.collections['you']
        r = np.random.default_rng(3)
        x0, x1 = self.LEFT - .4, self.LEFT + 3 * self.WIDE + .5
        wire, n = [], 4
        for i in range(n):                                       # it hangs from roof to roof and never stops at the edge of a piece
            a = x0 + (x1 - x0) * i / n
            L = (x1 - x0) / n
            slab(f'wire{i}', props.cable(N(L), N(.5), 26, i), (a + L / 2, -.10, 3.22), .006, pixel=P)
            for k in range(6):
                u = (k + .5) / 6
                b = Skin(7, 10, k)
                b.a = (np.hypot(b.x - 3, b.y - 6) < 3.5) | (abs(b.x - 3) < 1.6) & (b.y < 4)
                b.c[:], b.glow[:] = pal('ffd48a', 'ffb65a', 'ffe6b8')[k % 3], 9
                b.c[b.y < 3], b.glow[b.y < 3] = STEEL[1], 0
                slab('bulb', b, (a + L * u, -.10, 3.22 + .5 - .03 - 26 * P * (1 - (2 * u - 1) ** 2) - .12), .05, pixel=P)
        for x in (-6.1, -3.2, -.3):
            self.lamp((x, -.75, 3.30), None, .10, 9, (1, .74, .42))
        self.lamp((-7.0, -5.0, 5.0), (-4.0, .4, .8), 1.8, 260, (.46, .64, 1))
        self.lamp((-3.6, -3.0, 2.2), (-2.9, -.4, 1.1), .7, 46, (1, .92, .82), True)
        self.lamp((-5.8, -3.0, 2.2), (-5.8, 0, 1.0), .8, 80, (1, .90, .78), True)
        b = Bits('notes', 90, pal('8fc47c')[0].tolist(), .10, .7)
        t = r.random(90) ** 1.1
        p = np.stack([-4.0 - 1.15 * t + r.normal(0, .06, 90), -.25 + r.normal(0, .35, 90), .62 + 1.1 * np.sqrt(t) * r.uniform(.1, 1.5, 90) - .35 * t], 1)
        p[:, 2] = np.maximum(p[:, 2], .02)
        q, e = r.uniform(0, 7, 90), r.uniform(.35, 1, 90)
        size = P * 8 / 2
        b.set(p, np.stack([np.cos(q), .3 * np.sin(q), np.sin(q)], 1) * size, np.stack([-np.sin(q), .3 * np.cos(q), np.cos(q)], 1) * (size * .6 * e)[:, None])
        self.who = folk.Person('runner')
        for q in self.who.parts.values():
            self.only.objects.link(q.o)
        m = Skin(92, 92, 5)
        m.a = np.hypot(m.x - 45.5, m.y - 45.5) < 45.5
        m.tone(np.clip(.80 - .35 * (m.blotch(13, 8) > .56) + (m.blotch(5, 3) - .5) * .2, 0, 1), pal('8f8a7a', 'cfc7a8', 'f0e6c4', 'fff8e0'), .4)
        m.glow[:] = .9
        slab('moon_', m, (-.62, 25.8, 8.39), .02, pixel=.037)
        self.bag = slab('bag', case(3, True), (0, 0, 0), .10, pixel=P)
        self.queue = [Actor(self, f'q{i}', {'p': self.line[k][v]}, size=z) for i, (k, v, z) in enumerate((('gran', 'stare', 1.), ('boss', 'stare', 1.04), ('kid', 'tilt', .74), ('teal', 'tilt', 1.)))]

    def wet(self):
        """Rain everywhere except in front of the letters."""
        self.weather(1.3)
        r = np.random.default_rng(9)
        n = 420
        p = np.stack([r.uniform(-8.0, 1.8, n), r.choice([-2.2, -1.1, -.1, .2], n) + r.uniform(0, .3, n), r.uniform(.1, 4.4, n)], 1)
        X, D = self.LEFT + 1.5 * self.WIDE, 9.1
        k = D / (D + p[:, 1])                                     # where the camera sees each drop
        x, z = X + (p[:, 0] - X) * k, 1.65 + (p[:, 2] - 1.65) * k
        off = np.zeros(n, bool)
        for cx in (-6.1, -3.2, -.32):
            off |= (abs(x - cx) < 1.22) & (z > 1.90) & (z < 3.40)
        off |= (abs(x) < .50) & (z > .6) & (z < 1.95)
        p[off, 2] = -9
        long = .05 + .07 * r.random(n)
        self.rain.set(p, np.tile([.0032, 0, 0], (n, 1)), np.stack([long * .10, 0 * long, long], 1))

    def window(self):
        """They are all at the window, and you are one of them."""
        self.him.look_like(eye='pin', brow='up', mouth='grin')
        self.him.pose(at=(.135, 1.36, -.02), yaw=0, look=0, nod=2, tilt=5, lean=3, hands={'L': (.235, -.05, .72), 'R': (-.275, -.20, 1.13)}, elbows={'R': (-.8, .1, -.6)}, points={'R': (0, -.1, 1)}, palms={'R': (0, -1, 0)}, curl={'R': .08, 'L': .5})
        for o in (*self.kin.values(), *self.fly.values()):
            o.hide_render = True
        for k, x, y, z, q in (('mum', .06, 1.66, .95, 1.), ('gran', .355, 1.64, .97, 1.)):
            o = self.fly[k]
            o.hide_render, o.location, o.scale = False, (x, y, z), (q, 1, q)

    def street_(self, t):
        Home.at(self, .2)
        self.show(True)
        self.wet()
        self.window()
        for o in (*self.mist, *self.cast.values(), self.halo, self.beam):
            o.hide_render = True
        for o in (self.street, self.porch):
            o.data.energy = 0
        self.spill.data.energy = 50
        self.moon.data.energy, self.moon.location = 300, (.4, -5.5, 6.0)
        self.moon.rotation_euler = (V((-4.6, .5, -.3)) - V((.4, -5.5, 6.0))).to_track_quat('-Z', 'Y').to_euler()
        self.back.data.energy = 0
        self.haze.hide_render = True
        x = -2.82
        self.who.look_like(**HOWL)
        self.who.pose(at=(x, -.42, 0), yaw=78, **{**folk.run(6 / 8), 'look': -52, 'nod': 3})
        self.bag.location, self.bag.rotation_euler, self.bag.scale = (x - 1.02, -.40, .20), (0, math.radians(15), 0), (-1.42, 1, 1.42)
        self.edge.location, self.cold.location = (x - .50, -.54, 1.25), (x + .5, -.54, 1.45)
        for a, (qx, qy, z) in zip(self.queue, ((-6.02, -.02, .14), (-5.58, -.12, .14), (-5.22, -.36, 0), (-7.04, -.06, .14))):
            a.show('p', qx, z, qy, left=True)
        X, D = self.LEFT + 1.5 * self.WIDE, 9.6
        self.look((X, .5 - D, 1.65), (X, .5, 1.65), 36 * D / (self.WIDE * 1920 / 1080), 11, focus=D - .7)


SHOTS = [(0, 1, Rack, 'coats_only'), (1, 2, Night, 'street_')]
