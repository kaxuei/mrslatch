"""The town where the films of Bad Coat Day happen: cars, shops, the bank from outside, a street you can walk along.
Everything is a flat pixel picture with thickness, one pixel is 12 mm (stage.P)."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix

import cutouts
import props
from paint import plate, tiles, writing
from pixel import Skin, pal, slab
from stage import SM, Actor, Bits, N, P, Stage, planks, power, shine, stones, wet

A = np.array
HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = pal('2c3444', '5e6a7c', '97a4b2', 'ccd6dc', 'f6faf8')
GLASS = pal('0c1626', '1a2c44', '31506c', '5c86a0', 'a8ccd8')
MARBLE = pal('5a4a3c', '8f7a60', 'c0a883', 'e2cfa8', 'f8ecce')
BRASS = pal('4a2f0c', '8a5c18', 'c68d2c', 'eebd55', 'ffe9a4')
TYRE = pal('0a0b10', '14161e', '22252f', '343844')
AMBER = pal('ff9a1e')[0]


class Fine(Skin):
    """The same drawing with k times as many pixels, for a shot from close by. x and y still count in the big pixels."""
    def __init__(self, w, h, seed=0, k=2):
        super().__init__(w * k, h * k, seed)
        self.k, self.X, self.Y = k, self.x, self.y
        self.x, self.y = self.x / k, self.y / k

    def tone(self, *a, **q):
        x, y = self.x, self.y
        self.x, self.y = self.X, self.Y
        super().tone(*a, **q)
        self.x, self.y = x, y
        return self


def letters(s, word, x, y, size):
    """Where the fat letters of a word are, with their middle at x, y."""
    from PIL import Image, ImageDraw, ImageFont
    k = getattr(s, 'k', 1)
    x, y, size = x * k, y * k, size * k
    f = ImageFont.truetype(f'{HERE}/fonts/Lilita.ttf', size)
    im = Image.new('1', (s.w, s.h))
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    d.text((x, y), word, 1, f, anchor='mm')
    return A(im)


# ---------- cars ----------
def poly(s, pts, soft=2.5):
    """Where a shape with these corners is. Its corners get rounded."""
    import cv2
    k = getattr(s, 'k', 1)
    pts, soft = A(pts, float) * k, soft * k
    m = np.zeros((s.h * 4, s.w * 4), np.uint8)
    cv2.fillPoly(m, [np.round(A(pts, float) * 4).astype(np.int32)], 255)
    if soft:
        m = cv2.GaussianBlur(np.pad(m, 40), (0, 0), soft * 4)[40:-40, 40:-40]
    return cv2.resize(m, (s.w, s.h), interpolation=cv2.INTER_AREA) > 127


def swell(s, inside, deep=11, much=1.):
    """The metal bends away towards its edges, so lamps slide over it."""
    import cv2
    deep = deep * getattr(s, 'k', 1)
    d = np.minimum(cv2.distanceTransform(np.pad(inside, 1).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1] / deep, 1)
    z = cv2.GaussianBlur((np.sqrt(1 - (1 - d) ** 2) * deep * .8 * much).astype(np.float32), (0, 0), 1.6)
    gy, gx = np.gradient(z)
    n = np.stack([-gx, gy, np.ones_like(z)], 2)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    s.n = np.full((s.h, s.w, 3), (.5, .5, 1.)) if s.n is None else s.n
    s.n[inside] = (n * .5 + .5)[inside]
    return d


W, H, SILL = 256, 118, 52                                        # one car, in pixels: 3.07 m long, 1.42 m high. SILL: where its windows end
WHEELS, ROUND = (50, 206), 21                                    # where the wheels sit, how big they are
KINDS = {'mini': dict(low=pal('1c4a48', '2c6c66', '4a968a', '7cbeaa', 'b4e0cc'), high=pal('7a6a50', 'a8967a', 'd4c6a4', 'efe5c8', 'fffaea')),
         'police': dict(low=pal('0a1024', '132044', '1f3468', '35539a', '6c8cc8'), high=pal('5b6478', '8f99a8', 'c3cbd0', 'eceee8', 'ffffff'))}


def body(kind='mini', hatch=True, seed=1, fine=1):
    """A car from the side, driving to the right. The holes in it are the windows: whoever sits inside shows. hatch=False: the back is open."""
    s, c = Fine(W, H, seed, fine) if fine > 1 else Skin(W, H, seed), KINDS[kind]
    x, y = s.x, s.y
    shell = poly(s, [(3, 66), (5, 52), (14, 47), (40, 9), (56, 4), (146, 4), (160, 8), (194, 46), (238, 53), (249, 62), (252, 96), (246, 103), (8, 103), (3, 96)], 3)
    back, front = poly(s, [(27, 48), (49, 13), (100, 12), (100, 48)], 2) & (y < 48), poly(s, [(109, 48), (109, 12), (147, 12), (181, 48)], 2) & (y < 48)
    d = swell(s, shell & (y >= 44), 13)
    swell(s, shell & (y < 49), 7, .8)
    top = 48 + 5 * np.clip((x - 190) / 50, 0, 1)
    v = .60 - .0042 * (y - 48) + (s.blotch(40, seed) - .5) * .12 + (s.blotch(5, seed + 2) - .5) * .07 + .22 * (d < .16) * (y < 60) - .16 * (d < .10) * (y > 80)
    v += .24 * (abs(y - 57 - .02 * x) < .8) - .20 * (abs(y - 59 - .02 * x) < .8)      # a crease along the doors
    v += .10 * (np.clip(np.sin((x + y * .55) / 34) - .72, 0, 1) > 0) * (y > 60) * (y < 88)      # the sky, once more, in the paint
    s.tone(np.clip(v, 0, 1), c['low'], .35)
    s.tone(np.clip(.70 - .010 * y + (s.blotch(20, 4) - .5) * .12 + .2 * (y < 7), 0, 1), c['high'], .35, y < top)
    s.tone(np.clip(.7 - .25 * (y > top), 0, 1), CHROME, .3, (abs(y - top) < 1.6) & shell)          # a chrome line under the windows
    if kind == 'police':
        band = shell & (y > 63) & (y < 83) & (x > 6) & (x < 249)
        sq = ((x // 10 + (y - 63) // 10) % 2 == 0)
        s.tone(np.clip(.7 + (s.blotch(9, 3) - .5) * .3, 0, 1), c['high'], .3, band)
        s.tone(np.clip(.6 + (s.blotch(9, 3) - .5) * .3, 0, 1), c['low'], .3, band & sq & ((x < 74) | (x > 184)))
        q = letters(s, 'POLICE', 129, 73, 24)
        s.c[q & band], s.up[q & band] = c['low'][0], 0
    else:                                                          # a very careful driving school
        for i, (q, z) in enumerate((('SLOW &', 13), ('STEADY', 13))):
            q = letters(s, q, 139, 73 + i * 12, z) & shell
            s.c[q], s.up[q] = pal('fff4d8')[0], 0
        q = letters(s, 'LESSONS', 78, 74, 11) & shell
        s.c[q], s.up[q] = pal('fff4d8')[0], 0
        dent = np.hypot((x - 214) / 1.6, y - 72)
        s.c[(dent < 6) & shell] *= .82
        s.c[(abs(dent - 6.5) < .8) & shell & (y < 72)] *= .7
        plaster = (abs(x - 214) < 9) & (abs(y - 72 - (x - 214) * .3) < 2.6) | (abs(y - 72) < 7) & (abs(x - 214 + (y - 72) * .3) < 2.4)
        s.tone(np.clip(.7 + (s.blotch(3, 7) - .5) * .4, 0, 1), pal('a8784a', 'd8a878', 'f4cca0'), .3, plaster & shell)
        star = (np.hypot(x - 34, y - 62) < 4.5)
        s.c[star & shell] = pal('f2c14e')[0]
        s.c[(np.hypot(x - 34, y - 62) < 1.4)] = pal('3a1418')[0]
    seam = shell & (y > top + 1) & (y < 98) & ((abs(x - 105) < .8) | (abs(x - 186 + (y - 50) * .12) < .8) | (abs(x - 24) < .8) & (y < 88)) | shell & (y < top) & (abs(x - 104.5) < 1)
    s.c[seam], s.up[seam] = s.c[seam] * .45, 0
    for hx in (92, 172):                                           # handles
        q = (abs(x - hx) < 5.5) & (abs(y - 66) < 1.6)
        s.c[q], s.rough[q] = CHROME[3 if kind == 'mini' else 2], .2
        s.c[(abs(x - hx) < 5.5) & (abs(y - 68) < .8)] *= .5
    low = shell & (y > 93)
    s.tone(np.clip(.5 - (y - 93) * .05 + .3 * (y < 95), 0, 1), CHROME, .4, low & ((x < 30) | (x > 226)))      # bumpers
    s.c[low & (x >= 30) & (x <= 226)] *= .55
    dirt = shell & (y > 82) & (s.blotch(7, 9) * .6 + s.blotch(3, 8) * .4 > .92 - (y - 82) / 60)
    s.c[dirt] = s.c[dirt] * .6 + pal('5a4636')[0] * .25
    s.rough[:] = .26
    glass = shell & ~back & ~front & (y < top - 2) & ((x > 146) & (x + 1.02 * (46 - y) * .86 > 186) | (x < 40) & (y > 12) & (x + (y - 12) * .72 < 36))      # the slanted screens, seen edge-on
    s.tone(np.clip(.35 + .5 * (1 - y / 48) + (s.blotch(9, 6) - .5) * .3, 0, 1), GLASS, .3, glass)
    s.rough[glass] = .08
    for q, cols in (((x > 243) & (abs(y - 68) < 7), 'fff2c8'), ((x < 9) & (abs(y - 68) < 8), 'd8281e')):       # lamps
        q &= shell
        s.c[q], s.glow[q], s.rough[q] = pal(cols)[0], 1.6 if cols[0] == 'f' else .8, .2
    s.a = shell & ~back & ~front
    k = (x + y * .9) % 64                                          # the sky slides over the side windows
    streak = (back | front) & (k < 5) & (x % 2 == 0) & (y % 2 == 0)
    s.a |= streak
    s.c[streak], s.rough[streak], s.glow[streak] = pal('b8a0b0')[0], .1, .10
    s.a |= (abs(x - 150 - (24 - y) * .0) < 1.6) & (y > 38) & (y < 50) & (x > 200)
    for wx in WHEELS:
        r = np.hypot(x - wx, y - (H - ROUND))
        s.a &= ~(r < ROUND + 3)
        lip = s.a & (r < ROUND + 6)
        s.c[lip] *= .55
    if not hatch:
        s.a &= ~((x < 50 - (y - 6) * .70) & (y < 50) & (y > 6))
    return s


def hatch():
    """The back door of the car, seen from the side: it hangs from the roof."""
    s = Skin(9, 46, 3)
    s.tone(np.clip(.6 - s.y / 90, 0, 1), KINDS['mini']['high'], .3)
    s.tone(np.clip(.7 - s.y / 80, 0, 1), GLASS, .3, (s.y > 7) & (s.y < 36) & (s.x < 6))
    return s


def wheel(spokes=5):
    r = ROUND
    s = Skin(2 * r, 2 * r, 4)
    x, y = s.x - r + .5, s.y - r + .5
    R, an = np.hypot(x, y), np.degrees(np.arctan2(y, x)) % 360
    s.tone(np.clip(.5 - .3 * (R > r - 2) + .25 * (abs(R - r + 5) < .8) + (an % 12 < 5) * .2 * (R > r - 3), 0, 1), TYRE, .3)
    hub = R < r - 7
    s.tone(np.clip(.72 - y / 40 - .5 * ((abs(an % (360 / spokes) - 180 / spokes) * R < 110) & (R > 5) & (R < r - 9)), 0, 1), CHROME, .3, hub)
    s.rough[hub] = .2
    s.a = R < r
    return s


def nose(kind='mini', tail=False, seed=2):
    """The front of a car (or its back), up to the bonnet."""
    w, h = 104, 58
    s, c = Skin(w, h, seed), KINDS[kind]
    x, y = abs(s.x - w / 2 + .5), s.y
    m = poly(s, [(5, 6), (14, 1), (90, 1), (99, 6), (103, 30), (102, 52), (97, 57), (7, 57), (2, 52), (1, 30)], 2)
    d = swell(s, m, 12)
    s.tone(np.clip(.62 - y * .004 + .2 * (d < .2) * (y < 12) + (s.blotch(20, 3) - .5) * .14, 0, 1), c['low'], .35)
    s.rough[:] = .26
    if kind == 'police':
        band = m & (y > 9) & (y < 20)
        s.tone(np.clip(.7 + (s.blotch(9, 3) - .5) * .3, 0, 1), c['high'], .3, band)
        s.c[band & ((s.x // 6 + (y - 9) // 6) % 2 == 0) & (x > 26)] = c['low'][1]
        s.c[letters(s, 'POLICE', w / 2, 14.5, 13) & band] = c['low'][0]
    if tail:
        lamps = (x > 36) & (x < 47) & (y > 22) & (y < 38)
        s.c[lamps], s.glow[lamps] = pal('d8281e')[0], .9
    else:
        grill = (x < 27) & (y > 24) & (y < 38)
        s.tone(np.clip(.15 + .75 * (y % 4 < 2) - x / 90, 0, 1), CHROME, .3, grill)
        R = np.hypot(x - 38, y - 30)
        s.tone(np.clip(.8 - (y - 22) / 30, 0, 1), CHROME, .3, R < 9.5)
        s.c[R < 7.2], s.glow[R < 7.2] = pal('fff2c8')[0], 2.6
    bump = m & (y > 42) & (y < 51)
    s.tone(np.clip(.85 - (y - 42) / 11, 0, 1), CHROME, .3, bump)
    num = (x < 17) & (y > 40) & (y < 52)
    s.c[num] = pal('f2d25a' if tail else 'f4efe2')[0]
    s.c[num & (x < 13) & (abs(y - 46) < 2.6) & (s.x % 5 < 3)] = pal('1a1620')[0]
    s.c[m & (y > 52)] *= .4
    s.a = m
    return s


def learner(big=2):
    """The red L."""
    w, h = 30, 32
    s = Skin(w, h, 2)
    s.tone(np.clip(.8 + (s.blotch(6, 3) - .5) * .3, 0, 1), pal('a8a498', 'd8d4c8', 'f6f2e8', 'ffffff'), .3)
    q = (s.x > 7) & (s.x < 14) & (s.y > 4) & (s.y < 27) | (s.x > 7) & (s.x < 24) & (s.y > 20) & (s.y < 27)
    s.c[q], s.glow[q] = pal('c80a14')[0], .12
    s.c[~q] *= .86
    return s


def light_bar(on):
    """on: 0 the red half burns, 1 the blue one."""
    s = Skin(40, 11, 2)
    s.tone(np.clip(.6 - s.y / 14, 0, 1), CHROME, .3)
    red, blue = (s.x < 19) & (s.y < 8), (s.x > 20) & (s.y < 8)
    s.c[red], s.c[blue] = pal('ff2a22')[0] * (1 if not on else .35), pal('2a62ff')[0] * (1 if on else .35)
    s.glow[red], s.glow[blue] = (.2, 7) if on else (7, .2)
    s.a = ~((s.y < 2) & (abs(s.x - 19.5) > 17))
    return s


def about(o, x, z):
    """Moves the point a thing turns around: x, z in metres from its foot."""
    o.data.transform(Matrix.Translation((-x, 0, -z)))
    return o


class Car:
    """Everything that belongs to one car moves as one piece. put(x, y, z, turn, tip): turn is the way it drives (0: right), tip is how far its nose is down, about the front wheel."""
    WIDE = 1.24
    made = {}                                                     # the pictures are drawn once for each place

    def __init__(self, name, kind='mini', people=(), open=False):
        self.name, self.kind, self.parts, self.people, self.roll = name, kind, {}, people, 0.
        w = self.WIDE
        side = lambda o, x, y, z: Matrix.Translation((x, y, z))
        m = lambda i: (i - W / 2) * P
        def cut(a, b, shut=True):                                  # only some rows of the car: the roof, the frame of the windows, everything below
            def draw():
                s = body(kind, shut)
                s.a &= (s.y >= a) & (s.y < b)
                return s
            return draw
        self.add('low', cut(47, H), (0, -w / 2, 0), w)
        self.add('roof', cut(0, 11), (0, -w / 2 + .06, 0), w - .12)
        for k, y in (('n', -w / 2), ('f', w / 2 - .06)):
            self.add(f'body{k}', cut(0, 47), (0, y, 0), .06)
            if open:
                self.add(f'open{k}', cut(0, 47, False), (0, y, 0), .06)
        if open:
            self.add('hatch', hatch, (m(47), -w / 2 + .03, 1.36), w - .06, pivot=(0, 46 * P))
        self.add('shield', self.shield, (m(194), 0, 47 * -P + H * P), .008, 90, tilt=-41)
        for i, wx in enumerate(WHEELS):
            for k, y in (('n', -w / 2 - .02), ('f', w / 2 - .18)):
                self.add(f'wheel{k}{i}', wheel, (m(wx), y, ROUND * P), .20, pivot=(0, ROUND * P))
        self.add('front', lambda: nose(kind), (m(251), 0, .11), .05, 90)
        self.add('rear', lambda: nose(kind, True), (m(4), 0, .11), .05, -90)
        def ear():                                                 # the mirror on the door
            s = Skin(11, 9, 2)
            s.tone(np.clip(.8 - s.y / 12, 0, 1), KINDS[kind]['low'], .3)
            s.a = ~((np.minimum(s.x, 10 - s.x) + np.minimum(s.y, 8 - s.y)) < 1)
            return s
        for k, y in (('n', -w / 2 - .13), ('f', w / 2 + .01)):
            self.add(f'ear{k}', ear, (m(182), y, .80), .12)

        def whip():
            s = Skin(16, 44, 2)
            s.a = abs(s.x - 14 + (43 - s.y) * .30) < .8
            s.c[:] = pal('1a1e28')[0]
            return s
        self.add('whip', whip, (m(66), .30, 1.38), .012)

        def pipe():
            s = Skin(12, 5, 2)
            s.tone(np.clip(.8 - s.y / 6, 0, 1), CHROME, .3)
            return s
        self.add('pipe', pipe, (m(0), .30, .16), .06)

        def wiper():
            s = Skin(34, 20, 2)
            s.a = abs(s.y - 18 + s.x * .5) < 1
            s.c[:] = pal('0c0e14')[0]
            return s
        for k in (-.26, .26):
            self.add(f'wiper{k}', wiper, (m(196), k, 48 * .012 + .30), .01, 90)
        self.add('floor', lambda: plate(150, 40, TYRE, 3, (0, 0), .2, .4), (m(112), -.02, .30), .05)
        for i, x in enumerate((60, 118)):                          # seats
            def seat():
                s = Skin(20, 62, 5)
                s.tone(np.clip(.6 + (s.blotch(5, 3) - .5) * .4 - .2 * (s.x > 15), 0, 1), pal('2a140a', '56301a', '7e4a2c', 'a86e46'), .4)
                s.a = (abs(s.x - 9.5 + (s.y - 40) * .10) < 7 - 2.5 * (s.y < 14)) & ~((s.y > 14) & (s.y < 18) & (abs(s.x - 9.5 + (s.y - 40) * .10) > 2))
                return s
            self.add(f'seat{i}', seat, (m(x), -.02, .34), .10)
        def ring():
            s = Skin(30, 30, 2)
            R = np.hypot(s.x - 14.5, s.y - 14.5)
            s.tone(np.clip(.8 - s.y / 40, 0, 1), TYRE, .3)
            s.a = (abs(R - 13) < 1.9) | (abs(s.y - 14.5) < 1.6) & (R < 13) | (R < 4)
            return s
        self.add('steer', ring, (.27, -.30, .72), .035, 90, tilt=-24)
        for k, x, yy in (('sigF', 247, 1), ('sigB', 6, -1)):       # the orange lights: side, front and back
            def lampy():
                s = Skin(8, 7, 2)
                s.c[:], s.glow[:] = AMBER, 6
                return s
            self.add(k, lampy, (m(x), -w / 2 - .012, (H - 82) * P), .02)
            for j in (-1, 1):
                self.add(f'{k}{j}', lampy, (m(x) + .062 * yy, .50 * j, (H - 82) * P), .02, 90 * yy)
        self.sig = [k for k in self.parts if k.startswith('sig')]
        if kind == 'police':
            for i in (0, 1):
                self.add(f'bar{i}', lambda: light_bar(i), (m(100), -.40, 1.36), .80)
        else:
            self.add('L', learner, (m(100), -.17, 1.38), .34)
            self.add('Lf', learner, (m(100) + 15 * P + .012, 0, 1.38), .02, 90)
            self.add('Lb', learner, (m(100) - 15 * P - .012, 0, 1.38), .02, -90)
        self.show(True)

    @staticmethod
    def shield():
        """The glass in front: a few bright strokes, and a strip against the sun."""
        s = Skin(N(1.12), 50, 3)
        k = (s.x + s.y * .8) % 70
        s.a = (k < 5) & (s.x % 2 == 0) & (s.y % 2 == 0) & (s.y > 7) | (s.x < 2) | (s.x > s.w - 3) | (s.y > 48)
        s.c[:], s.glow[:], s.rough[:] = pal('c8b0bc')[0], .10, .1
        strip = s.y < 7
        s.a |= strip
        s.tone(np.clip(.6 - s.y / 14, 0, 1), GLASS, .3, strip)
        edge = (s.x < 2) | (s.x > s.w - 3) | (s.y > 48)
        s.c[edge], s.glow[edge] = CHROME[2], 0
        return s

    def add(self, key, draw, at, thick, turn=0., pivot=None, tilt=0.):
        """The first car of a kind makes the shape, the others borrow it."""
        k = self.kind, key
        d = Car.made.get(k)
        try:
            d = d and bpy.data.meshes.get(d.name) and d
        except ReferenceError:
            d = None
        if d is None:
            o = slab(f'{self.kind}_{key}', draw(), (0, 0, 0), thick, pixel=P)
            if pivot:
                about(o, *pivot)
            Car.made[k] = o.data
        else:
            o = bpy.data.objects.new(f'{self.name}_{key}', d)
            bpy.context.scene.collection.objects.link(o)
        self.parts[key] = o, Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'X')

    def show(self, on=True, sign=False, bar=None, open=None, hide=()):
        """sign: the orange lights burn. bar: which half of the light on the roof burns (0 red, 1 blue). open: how far the back door is open, 0 to 1."""
        for k, (o, _) in self.parts.items():
            o.hide_render = not on or k in self.sig and not sign or k[:3] == 'bar' and k != f'bar{bar or 0}' or k in ('openn', 'openf', 'hatch') and open is None or k in ('bodyn', 'bodyf') and 'openn' in self.parts and open is not None or k in hide
        self.open = open

    def put(self, x, y=0., z=0., turn=0., tip=0., roll=None, squat=0., spin=0.):
        """roll: how far it has driven, for the wheels (metres). squat: the body sinks on its springs. spin: degrees of a somersault."""
        self.roll = x if roll is None else roll
        fx = (WHEELS[1] - W / 2) * P
        base = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
        tip = base @ Matrix.Translation((fx, 0, .05)) @ Matrix.Rotation(math.radians(tip), 4, 'Y') @ Matrix.Translation((-fx, 0, -.05))
        if spin:                                                   # a somersault around its own middle
            tip = tip @ Matrix.Translation((0, 0, .70)) @ Matrix.Rotation(math.radians(spin), 4, 'Y') @ Matrix.Translation((0, 0, -.70))
        self.at = tip @ Matrix.Translation((0, 0, -squat))
        spin = Matrix.Rotation(self.roll / (ROUND * P), 4, 'Y')
        for k, (o, m) in self.parts.items():
            if k[:5] == 'wheel':
                o.matrix_world = tip @ m @ spin
            elif k == 'hatch':
                o.matrix_world = self.at @ m @ Matrix.Rotation(math.radians(34 + 78 * (self.open or 0)), 4, 'Y')
            else:
                o.matrix_world = self.at @ m
        return self

    def seat(self, actor, pose, x, y=0., z=0., left=False, roll=0., turn=0.):
        """Somebody sits in the car: x and y from its middle, z from the ground. They tip over with it. turn: 90 when the camera stands in front of the car."""
        o = actor.show(pose, 0, 0, 0, left)
        o.matrix_world = self.at @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Diagonal((-actor.size if left else actor.size, 1, actor.size, 1))
        return o


# ---------- houses ----------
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
    from robbing_the_bank import mask_skin
    s = Skin(w, h, 6)
    x = abs(s.x - w / 2 + .5)
    slope = h - x * h / (w / 2)
    s.a = (h - s.y) < np.maximum(slope, 9)
    s.tone(np.clip(.30 + (s.blotch(40, 3) - .5) * .22 + (s.blotch(7, 5) - .5) * .10, 0, 1), MARBLE, .4)
    rim = s.a & (((slope - (h - s.y)) < 7) | (s.y > h - 9))
    s.tone(np.clip(.6 - .10 * (s.y % 3), 0, 1), MARBLE, .3, rim)
    m = mask_skin(30, 34, far=True)
    m.a = (((m.x - 14.5) / 15.2) ** 2 + ((m.y - 15.5) / 18.5) ** 2) < 1
    j, i = np.nonzero(m.a)
    s.c[j + h - 60, i + w // 2 - 15] = m.c[j, i] * .8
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


def bricks(w, h, colors, seed=1, long=15, high=7):
    s = Skin(w, h, seed)
    row = s.y // high
    k = (s.x + (row % 2) * (long // 2)) // long
    r = np.random.default_rng(seed).random((200, 200))[row % 200, k % 200]
    gap = (s.y % high == high - 1) | ((s.x + (row % 2) * (long // 2)) % long == 0)
    v = .48 + (r - .5) * .34 + (s.blotch(46, seed) - .5) * .22 + (s.blotch(5, seed + 3) - .5) * .12 + .14 * (s.y % high == 0) - .34 * gap - .22 * np.clip(1 - (h - s.y) / 60, 0, 1)
    s.tone(np.clip(v, 0, 1), colors, .4)
    s.up = np.where(gap, 0, .6 + r * .3)
    return s


def awning(w, h, a, b):
    s = Skin(w, h, 3)
    band = (s.x // 13) % 2 == 0
    v = .78 - s.y / h * .34 + (s.blotch(9, 3) - .5) * .2
    s.tone(np.clip(v, 0, 1), a, .3, band)
    s.tone(np.clip(v, 0, 1), b, .3, ~band)
    s.a = s.y < h - 6 + 6 * np.sqrt(np.clip(1 - ((s.x % 13 - 6) / 6.5) ** 2, 0, 1))
    return s


def shop_window(w, h, wood, what, seed=3):
    """what: masks, cars, cakes, coats, cases. The things stand on two shelves in warm light."""
    s = Skin(w, h, seed)
    f = 6
    inner = (s.x >= f) & (s.x < w - f) & (s.y >= f) & (s.y < h - f - 6)
    s.tone(np.clip(.6 + (s.blotch(6, seed) - .5) * .4 + .25 * (s.y < 2) - .3 * (s.y > h - 5), 0, 1), wood, .4)
    warm = np.clip(.92 - .55 * np.hypot((s.x - w / 2) / w, (s.y - h * .2) / h * .9) + (s.blotch(9, seed) - .5) * .2, 0, 1)
    s.tone(warm, pal('5a2a12', 'a85c22', 'e8a04a', 'ffd690'), .5, inner)
    s.glow[inner] = .85 * warm[inner]
    s.rough[inner] = .1
    r = np.random.default_rng(seed)
    shelf = [h - f - 7, f + (h - 2 * f) // 2]
    for y0 in shelf:
        q = inner & (abs(s.y - y0) < 1.6)
        s.c[q], s.glow[q] = wood[1], .1

    def put(t, x, y, k=1.):
        j, i = np.nonzero(t.a)
        Y, X = j + int(y) - t.h, i + int(x) - t.w // 2
        q = (Y > f) & (Y < h - f) & (X > f) & (X < w - f)
        s.c[Y[q], X[q]], s.glow[Y[q], X[q]] = t.c[j[q], i[q]] * k, .55
    n = max(2, (w - 20) // 34)
    for a, y0 in enumerate(shelf):
        for i in range(n):
            x = 10 + (i + .5) * (w - 20) / n
            if what == 'masks':
                from robbing_the_bank import flat_mask
                put(flat_mask(), x, y0 - 2)
            elif what == 'cars':
                t = learner()
                put(t, x, y0 - 2, .95)
            elif what == 'cakes':
                t = Skin(26, 26, 5 + i)
                X = abs(t.x - 12.5)
                t.a = (t.y > 8) & (X < 12 - 4 * (t.y < 17)) | (X < 1) & (t.y > 2)
                t.tone(np.clip(.8 - (t.y % 9) / 14, 0, 1), pal(*(('8a3a4a', 'd87a8a', 'ffd0d0'), ('5a3018', '9a5a30', 'e8c090'), ('8a7a5a', 'd8c8a0', 'fff4d8'))[(i + a) % 3]), .3)
                t.c[(X < 1) & (t.y < 9)] = pal('ff5a4a')[0]
                put(t, x, y0 - 2)
            elif what == 'teeth':
                t = Skin(24, 28, i)
                X = abs(t.x - 11.5)
                t.a = (X < 10.5 - .02 * (t.y - 8) ** 2) & (t.y > 1) & (t.y < 16) | (abs(X - 5.5) < 4.2 - (t.y - 14) * .28) & (t.y > 13) & (t.y < 27)
                t.tone(np.clip(.9 - t.y / 50 - X / 40, 0, 1), pal('8a8478', 'd0c8b4', 'f6f0de', 'ffffff'), .3)
                put(t, x, y0 - 2)
            elif what == 'clocks':
                t = Skin(28, 28, i)
                R = np.hypot(t.x - 13.5, t.y - 13.5)
                t.a = R < 13.5
                t.tone(np.clip(.9 - t.y / 60, 0, 1), pal('d8caa8', 'f4e8c8', 'fffaea'), .3)
                t.c[R > 11] = pal(('7a3d20', '2a6a6a', 'c89a3c')[(i + a) % 3])[0]
                t.c[(abs(t.x - 13.5) < 1.2) & (t.y > 5) & (t.y < 14) | (abs(t.y - 13.5) < 1.2) & (t.x > 13) & (t.x < 20)] = pal('1c1430')[0]      # all of them say three
                put(t, x, y0 - 2)
            elif what == 'cases':
                t = Skin(28, 24, i)
                t.a = (t.y > 5) | (abs(abs(t.x - 13.5) - 5) < 1.2) | (abs(t.x - 13.5) < 5) & (t.y < 2)
                t.tone(np.clip(.7 - t.y / 50 - .4 * (t.x % 9 == 4), 0, 1), pal(*(('2a1c30', '4a3458', '7a5a88'), ('14303a', '2a5a66', '5a94a0'), ('3a2414', '6a4426', 'a8784a'))[(i + a) % 3]), .3)
                put(t, x, y0 - 2)
            else:
                t = Skin(24, 40, i)
                X = abs(t.x - 11.5)
                t.a = (t.y > 4) & (X < 5 + np.minimum(t.y - 4, 7)) | (X < 1) & (t.y < 5)
                t.tone(np.clip(.7 - X / 30 - .5 * (X < .6), 0, 1), pal('6b3410', 'a8590f', 'd9860f', 'f2ad1f', 'ffd35a'), .3)
                put(t, x, y0 - 2)
    sheen = inner & (((s.x + s.y * .8) % 97 < 9) | ((s.x + s.y * .8 + 16) % 97 < 3))
    s.c[sheen] = s.c[sheen] * .8 + A((.5, .6, .72)) * .22
    bar = inner & (abs(s.x - w // 2) < 1.5)
    s.c[bar], s.glow[bar] = wood[2], 0
    return s


def shop_door(w, h, wood, lit=True):
    s = planks(w, h, wood, 12, 4, along=True)
    pane = (s.x > 7) & (s.x < w - 8) & (s.y > 9) & (s.y < h * .66)
    s.tone(np.clip(.8 - .4 * s.y / h + (s.blotch(6, 3) - .5) * .4, 0, 1), pal('5a2a12', 'a85c22', 'e8a04a', 'ffd690') if lit else GLASS, .5, pane)
    s.glow[pane] = .6 if lit else 0
    s.rough[pane] = .1
    knob = np.hypot(s.x - w + 5, s.y - h * .56) < 2.2
    s.c[knob] = BRASS[4]
    s.a[:] = True
    return s


def shop_sign(word, w, ground, ink=pal('ffe9a4')[0], size=22, h=30):
    s = plate(w, h, ground, 3, (0, 0), .4, .45, .5)
    q = letters(s, word, w / 2, h / 2 + 1, size)
    low = np.roll(q, 2, 0) & ~q
    s.c[low], s.up[low] = ground[0] * .5, 0
    s.c[q], s.up[q], s.glow[q] = ink, .6, .35
    rim = (s.x < 2) | (s.x > w - 3) | (s.y < 2) | (s.y > h - 3)
    s.c[rim] = ink * .55
    return s


def round_sign(word, d=44, post=150):
    """A red ring with a number in it, on a pole."""
    s = Skin(d, d + post, 3)
    x, y = s.x - d / 2 + .5, s.y - d / 2 + .5
    R = np.hypot(x, y)
    s.tone(np.clip(.62 - abs(x) / 8, 0, 1), CHROME, .3)
    s.a = (R < d / 2) | (abs(x) < 2.6) & (y > 0)
    disc = R < d / 2
    s.c[disc] = pal('d2202a')[0]
    s.c[R < d / 2 - 6] = pal('f6f2e6')[0]
    s.c[letters(s, word, d / 2 + .5, d / 2, 24) & (R < d / 2 - 6)] = pal('16141c')[0]
    s.glow[disc] = .22
    return s


def beacon(h=176):
    """The striped pole with an orange ball that stands at a crossing."""
    s = Skin(20, h, 3)
    x = abs(s.x - 9.5)
    s.tone(np.clip(.8 - x / 7, 0, 1), pal('101218', '20242e', '343a48'), .3)
    white = (s.y // 18) % 2 == 0
    s.tone(np.clip(.9 - x / 7, 0, 1), pal('8f99a8', 'c3cbd0', 'eceee8'), .3, white)
    ball = np.hypot(s.x - 9.5, s.y - 10) < 9.6
    s.a = ball | (x < 3) & (s.y > 16)
    s.tone(np.clip(.9 - np.hypot(s.x - 7, s.y - 7) / 16, 0, 1), pal('b8560c', 'ff8a1a', 'ffc060'), .3, ball)
    s.glow[ball] = 2.6
    return s


def burning(s):
    """The street lamp, switched on: warm glass, a hot middle, the iron frame stays dark."""
    y, x = s.y, s.x - 25
    half = np.interp(y, (26, 50), (11, 5.5))
    glass = s.a & (y >= 27) & (y <= 49) & (abs(x) < half) & (abs(abs(x) - half * .36) > .55)
    d = np.hypot(x / 6., (y - 40) / 9.)
    v = np.clip(1.05 - d * .55, .25, 1)
    s.tone(v, pal('a8561c', 'd88434', 'f2b45c', 'ffd890', 'fff0c4'), .5, glass)
    s.glow = np.where(glass, .55 + .45 * v, s.glow)
    return s


def dusk(w=900, h=900, line=.60):
    """The sky after the sun has gone: warm at the bottom, dark blue at the top, long thin clouds."""
    s = Skin(w, h, 3)
    k = s.y / h / line
    band = s.blotch(150, 3) * .5 + s.blotch(60, 4) * .3 + s.blotch(22, 5) * .2
    long = np.repeat(Skin(w // 9 + 1, h, 5).blotch(14, 6), 9, 1)[:, :w]      # nine times as wide as they are high
    v = np.clip(k * .98 + (band - .5) * .10 + (s.x / w - .5) * .10, 0, 1)
    s.tone(v, pal('12183a', '1d2450', '343364', '584472', '885670', 'b87068', 'd89464', 'eebc80', 'f8daa6'), .8)
    c = np.clip((long * .7 + band * .3 - .56) * 7, 0, 1) * np.clip(1.25 - k, 0, 1) * np.clip(k * 3, 0, 1)
    q = Skin(w, h, 6).tone(np.clip(k + .06, 0, 1), pal('22244c', '3c3664', '644a76', '9a6072', 'cc7e68', 'eca874'), .7)
    m = c > BAYER_(s)
    s.c[m] = q.c[m]
    s.glow[:] = .82
    return s


def BAYER_(s):
    from pixel import BAYER
    return BAYER[s.y % 4, s.x % 4]


RED, CLAY, SAND = pal('281218', '482028', '6a3436', '8c5048', 'ac7466'), pal('33201c', '5c3a30', '8a5c48', 'b48466', 'd8ac88'), pal('4a3c38', '746058', 'a08a78', 'c8b098', 'e6d4b8')
SLATE, OLIVE = pal('1c2030', '323a50', '505c76', '74849c', 'a0b0c0'), pal('1c241e', '324034', '4e5e4c', '728068', '9caa8c')
FRAME = dict(green=pal('0c2418', '184230', '2a6a4c', '4a9470'), blue=pal('0e1a34', '1c305a', '305088', '5480b8'), plum=pal('240e24', '48204a', '703a70', 'a0649c'), red=pal('3a0c12', '6a1a20', 'a03030', 'd05a48'), wood=pal('2a120c', '4d2415', '7a3d20', 'a85d30'))


def quoin(h, seed=1):
    s = Skin(20, h, seed)
    s.a = (s.x < 12) | ((s.y // 16) % 2 == 0)
    s.tone(np.clip(.55 + (s.blotch(8, seed) - .5) * .5 + .2 * (s.y % 16 == 0) - .4 * (s.y % 16 == 15), 0, 1), SAND, .4)
    return s


def lintel(w, seed=1):
    s = Skin(w, 13, seed)
    X = abs(s.x - w / 2 + .5)
    s.a = X < w / 2 - (12 - s.y) * .0 - np.clip(s.y - 6, 0, 9) * .5
    s.tone(np.clip(.6 + (s.blotch(5, seed) - .5) * .4 - .35 * ((X + s.y * .25) % 11 < 1) + .25 * (X < 5), 0, 1), SAND, .4)
    return s


def drainpipe(h, seed=1):
    s = Skin(13, h, seed)
    s.a = (abs(s.x - 6) < 3.4) | (s.y % 74 < 5) | (s.y > h - 9) & (s.x < 12)
    s.tone(np.clip(.7 - abs(s.x - 5) / 9 + (s.blotch(4, seed) - .5) * .4 - .3 * (s.y % 74 == 5), 0, 1), pal('10141c', '232a36', '3c4654', '5e6a78'), .4)
    rust = (s.blotch(5, seed + 3) > .70)
    s.c[rust] = s.c[rust] * .5 + pal('7b3f22')[0] * .35
    return s


def dish():
    s = Skin(34, 34, 3)
    x, y = s.x - 15, s.y - 15
    R = np.hypot(x, y * 1.05)
    s.a = (R < 14) | (abs(x - y) < 1.6) & (x > 0) & (x < 17)
    s.tone(np.clip(.42 - (x + y) / 60 - .2 * (abs(R - 13) < 1), 0, 1), CHROME, .3)
    arm = (abs(x + y * .2) < 1) & (y > -10) & (y < 2) | (np.hypot(x - 1, y + 9) < 2.4)
    s.c[arm] = pal('1a1e28')[0]
    return s


def neck():
    """A small lamp on a bent neck."""
    s = Skin(20, 22, 3)
    x, y = s.x, s.y
    s.a = (abs(np.hypot(x - 9.5, y - 9) - 7) < 1.1) & (y < 9) & (x < 11) | (y > 8) & (y < 15) & (abs(x - 14) < 2 + (y - 8) * .6) | (abs(x - 2.5) < 1) & (y > 8) & (y < 12)
    s.tone(np.clip(.7 - x / 40, 0, 1), pal('10141c', '2a3340', '566272'), .3)
    q = (y > 12) & s.a & (x > 8)
    s.c[q], s.glow[q] = pal('ffe2a0')[0], 5
    return s


# ---------- things on the pavement ----------
def aboard(rows, ground='1b2a24', ink='f4ecd8', gold=(), w=66, size=15):
    """A folding board with chalk on it. gold: which rows are in gold."""
    h = 18 + len(rows) * (size + 1) + 12
    s = Skin(w, h, 3)
    s.tone(np.clip(.6 + (s.blotch(5, 3) - .5) * .5, 0, 1), FRAME['wood'], .4)
    face = (s.x > 4) & (s.x < w - 5) & (s.y > 4) & (s.y < h - 13)
    g = pal(ground)[0]
    s.c[face] = (g * (.8 + .5 * s.blotch(14, 5)[..., None]))[face]
    s.a = (s.y < h - 9) | (s.x < 5) | (s.x > w - 6)
    for i, r in enumerate(rows):
        q = letters(s, r, w / 2, 13 + i * (size + 1), size) & face
        s.c[q], s.up[q], s.glow[q] = pal('ffcf5a' if i in gold else ink)[0], .3, .22
    return s


def pillar():
    """A round red box for letters."""
    s = Skin(42, 118, 3)
    x, y = abs(s.x - 20.5), s.y
    s.a = (x < 18.5) & (y > 12) | (x < 20.5 * np.sqrt(np.clip(1 - ((13 - y) / 14) ** 2, 0, 1))) & (y <= 13) | (y > 11) & (y < 17) | (y > 108)
    s.tone(np.clip(.80 - ((s.x - 13) / 22) ** 2 * .6 + (s.blotch(9, 3) - .5) * .2 - .3 * (y == 17) - .2 * (y > 108), 0, 1), pal('3a060a', '7a1016', 'b81f22', 'e04a3a', 'ff8a70'), .3)
    s.c[(x < 11) & (y > 24) & (y < 28)] = pal('12060a')[0]
    note = (x < 7) & (y > 36) & (y < 52)
    s.c[note] = pal('f4ecd8')[0]
    s.c[note & (y % 4 == 0) & (x < 5)] = pal('3a3040')[0]
    s.c[(y > 100) & (y < 108)] *= .5
    s.rough[:] = .3
    return s


def phonebox(lit=True):
    s = Skin(78, 196, 4)
    x, y, w, h = s.x, s.y, 78, 196
    red = pal('3a060a', '7a1016', 'b81f22', 'e04a3a', 'ff8a70')
    X = abs(x - w / 2 + .5)
    s.a = (y > 10) | (X < 30 * np.sqrt(np.clip(1 - ((11 - y) / 11) ** 2, 0, 1)))
    s.tone(np.clip(.58 + (s.blotch(9, 3) - .5) * .25 + .2 * (X > w / 2 - 3) - .2 * (y > 184), 0, 1), red, .3)
    sign = (X < 30) & (y > 13) & (y < 26)
    s.c[sign], s.glow[sign] = pal('fff0c8')[0], .9
    q = letters(s, 'PHONE', w / 2, 19.5, 13)
    s.c[q], s.glow[q] = pal('2a1010')[0], 0
    pane = (X < 29) & (y > 33) & (y < 156)
    gx, gy = (x - 10) % 20, (y - 33) % 17
    glass = pane & (gx > 1) & (gy > 1)
    s.tone(np.clip(.8 - (y - 33) / 200 + (s.blotch(8, 5) - .5) * .4, 0, 1), pal('4a2a14', 'a86a2a', 'ecb25a', 'ffe2a0') if lit else GLASS, .5, glass)
    s.glow[glass] = .8 if lit else 0
    s.rough[glass] = .1
    box = glass & (X < 12) & (y > 66) & (y < 108)              # the telephone inside
    s.c[box], s.glow[box] = pal('1a1418')[0], .04
    return s


def bike(color='2a6a6a'):
    s = Skin(118, 76, 3)
    x, y = s.x, s.y
    line = lambda a, b, r=1.2: np.abs((b[1] - a[1]) * x - (b[0] - a[0]) * y + b[0] * a[1] - b[1] * a[0]) / math.hypot(b[0] - a[0], b[1] - a[1]) < r
    seg = lambda a, b, r=1.2: line(a, b, r) & (x >= min(a[0], b[0]) - 1) & (x <= max(a[0], b[0]) + 1) & (y >= min(a[1], b[1]) - 1) & (y <= max(a[1], b[1]) + 1)
    s.a[:] = False
    s.c[:] = pal('10131a')[0]
    for cx in (24, 94):
        R = np.hypot(x - cx, y - 51)
        an = np.degrees(np.arctan2(y - 51, x - cx)) % 30
        s.a |= abs(R - 22) < 1.8
        sp = (R < 21) & (an * R < 32)
        s.a |= sp
        s.c[sp] = CHROME[2]
    P1, P2, P3, P4, P5 = (24, 51), (52, 53), (44, 22), (84, 20), (94, 51)
    fr = seg(P1, P2) | seg(P1, P3) | seg(P2, P3) | seg(P3, P4) | seg(P2, P4) | seg(P4, P5)
    s.a |= fr
    s.c[fr] = pal(color)[0]
    up = seg(P4, (81, 8)) | (abs(y - 8) < 1.3) & (x > 74) & (x < 90) | seg(P3, (42, 14)) | (abs(y - 13) < 2) & (x > 34) & (x < 50)
    s.a |= up
    s.c[up] = pal('3a2418')[0]
    bask = (x > 84) & (x < 106) & (y > 12) & (y < 26) & ((x + y) % 3 > 0)
    s.a |= bask
    s.c[bask] = pal('b08a4a')[0]
    hub = np.hypot(x - 52, y - 53) < 5
    s.a |= hub
    s.c[hub] = CHROME[3]
    return s


def meter():
    s = Skin(22, 106, 3)
    x, y = abs(s.x - 10.5), s.y
    s.a = (np.hypot(x, y - 11) < 10.6) | (x < 9) & (y > 10) & (y < 32) | (x < 2.4) & (y > 31) | (x < 6) & (y > 102)
    s.tone(np.clip(.75 - (s.x - 7) ** 2 / 200, 0, 1), CHROME, .3)
    q = (x < 7) & (y > 5) & (y < 14)
    s.c[q], s.glow[q] = pal('ff4a3a')[0], 1.6                   # the time is up
    s.c[(x < 1.2) & (y > 18) & (y < 24)] = pal('10141c')[0]
    return s


def rail(n=5, seed=3):
    """A rail with yellow coats on it."""
    w, h = n * 27 + 16, 118
    s = Skin(w, h, seed)
    s.a = (s.y < 3) | (s.x < 3) | (s.x > w - 4) | (s.y > h - 4) & ((s.x < 14) | (s.x > w - 15))
    s.tone(np.clip(.7 - s.y / 200, 0, 1), CHROME, .3)
    for i in range(n):
        cx = 21 + i * 27
        X, y = s.x - cx, s.y - 6
        body = (y > 6) & (y < 72) & (abs(X) < 6 + np.minimum(np.maximum(y - 6, 0) * .8, 7) + y * .03)
        arm = (y > 12) & (y < 58) & (abs(abs(X) - 13 - (y - 12) * .03) < 3.6)
        hook = (abs(np.hypot(X, y - 3) - 3) < 1) & (y < 6)
        s.a |= body | arm | hook
        v = .66 - abs(X) / 40 + (s.blotch(5, seed + i) - .5) * .4 - .5 * (abs(X) < .7) - .35 * (arm & (abs(abs(X) - 9.6) < .8)) - .2 * (y > 68)
        s.tone(np.clip(v, 0, 1), pal('6b3410', 'a8590f', 'd9860f', 'f2ad1f', 'ffd35a'), .35, body | arm)
        hood = (np.hypot(X, (y - 10) * 1.1) < 8) & (y > 5) & (y < 14)
        s.c[hood] = pal('8a4a10')[0]
        s.c[body & (abs(X - 1) < 1) & (y % 13 < 2) & (y > 14)] = pal('4a2a10')[0]
    return s


def cases(seed=3):
    """Suitcases nobody has asked for."""
    s = Skin(84, 92, seed)
    s.a[:] = False
    for i, (x0, y0, w, h, c) in enumerate(((4, 58, 72, 32, ('14303a', '2a5a66', '5a94a0')), (12, 30, 56, 28, ('3a2414', '6a4426', 'a8784a')), (20, 8, 42, 22, ('2a1c30', '4a3458', '7a5a88')))):
        X, Y = s.x - x0, s.y - y0
        m = (X >= 0) & (X < w) & (Y >= 0) & (Y < h) & ~((np.minimum(X, w - 1 - X) + np.minimum(Y, h - 1 - Y)) < 2)
        grip = (abs(X - w / 2) < 8) & (Y >= -4) & (Y < 0) & ~((abs(X - w / 2) < 6) & (Y > -3))
        s.a |= m | grip
        s.tone(np.clip(.7 - Y / h * .4 + (s.blotch(6, seed + i) - .5) * .3 - .4 * (abs(Y - h / 2) < .8), 0, 1), pal(*c), .35, m | grip)
        for k in (.2, .8):
            q = m & (abs(X - w * k) < 2)
            s.c[q] = pal('1a120c')[0]
            s.c[q & (abs(Y - h / 2) < 2.5)] = BRASS[3]
        tag = (X > w * .55) & (X < w * .55 + 12) & (Y > 5) & (Y < 13)
        s.c[tag] = pal(('f2e6c8', 'e8c24a', 'c8d8d8')[i])[0]
    return s


def wanted():
    """Everybody has this face, so good luck."""
    from robbing_the_bank import flat_mask
    s = Skin(48, 66, 9)
    s.tone(np.clip(.72 + (s.blotch(8, 2) - .5) * .5 - .25 * (s.y % 22 == 0), 0, 1), pal('6d5c48', 'a8957a', 'd9c9a8', 'f1e6cb'), .3)
    s.a = ~((s.x + s.y > 48 + 66 - 9 + s.blotch(3, 2) * 5))
    ink = pal('3a1418')[0]
    s.c[letters(s, 'WANTED', 24, 9, 13)] = ink
    m = flat_mask()
    j, i = np.nonzero(m.a)
    y, x = j + 34 - m.h // 2, i + 24 - m.w // 2
    q = (y >= 0) & (y < 66) & (x >= 0) & (x < 48)
    s.c[y[q], x[q]] = m.c[j[q], i[q]]
    s.c[letters(s, '94x', 24, 57, 13)] = ink
    return s


def bunting(w, sag=26, seed=1):
    """A line across the street with little flags and warm bulbs."""
    s = Skin(w, sag + 30, seed)
    line = (sag * (1 - ((s.x - w / 2) / (w / 2)) ** 2)).astype(int)
    s.a = s.y == line
    s.c[:] = pal('1a1c28')[0]
    k, X, Y = s.x // 22, s.x % 22 - 7, s.y - line
    flag = (Y > 0) & (abs(X) < 6.5 - Y * .46)
    C = pal('c8463c', 'e0a83a', '3f8a86', 'e6dcc4', '7a5a9a')
    s.a |= flag
    s.c[flag] = (C[k % 5] * (.82 + .3 * s.blotch(4, seed)[..., None]))[flag]
    b = np.hypot(X - 11, Y - 4) < 2.6
    s.a |= b | (abs(X - 11) < 1) & (Y >= 0) & (Y < 3)
    s.c[b], s.glow[b] = pal('ffd890')[0], 5
    return s


BIRD = (('........', '.##.....', '###o....', '.#####..', '..######', '...####.', '....#...', '....##..'),
        ('........', '........', '........', '..#####.', '.#######', '##.###..', '#o..#...', '....##..'),
        ('...#....', '..##....', '..###...', '.######.', 'o#######', '..###..#', '........', '........'),
        ('........', '........', '.#####..', 'o######.', '..#####.', '...###.#', '...##...', '....#...'))


def pigeon(i=0):
    """0 stands, 1 pecks, 2 wings up, 3 wings down. It looks left."""
    k = np.array([list(r) for r in BIRD[i]])
    k = np.kron(k, np.ones((2, 2), int).astype(object)) if False else np.repeat(np.repeat(k, 2, 0), 2, 1)
    s = Skin(16, 16, 4)
    s.tone(np.clip(.85 - s.y / 20 + (s.blotch(3, 4) - .5) * .4, 0, 1), pal('4a4e62', '767c94', 'a8aec0', 'dde0ea'), .4)
    s.a = k != '.'
    s.c[k == 'o'] = pal('e8903a')[0]
    neck_ = s.a & (s.y > 5) & (s.y < 9) & (s.x < 6)
    s.c[neck_] = pal('4a8a7a')[0]
    return s


def jet():
    """Very far away. Nobody seems to be flying it."""
    s = Skin(190, 60, 3)
    s.a[:] = False
    t = (s.x < 172) & (abs(s.y - 12 - ((s.x - 60).clip(0) / 60) ** 2.2 * 6) < .6 + 2.2 * (1 - s.x / 172))
    s.a |= t & (s.blotch(5, 3) > .25)
    s.c[:], s.glow[:] = pal('ffd8b8')[0], .8
    y0 = 12 + (112 / 60) ** 2.2 * 6
    b = (abs(s.y - y0 - (s.x - 172) * .35) < 1.8) & (s.x > 168) & (s.x < 184) | (abs(s.x - 175) < 1.6) & (abs(s.y - y0 - 1) < 6)
    s.a |= b
    s.c[b], s.glow[b] = pal('3a2a4a')[0], .3
    return s


class Row:
    """Houses next to each other. house(...) gives back where the next one starts. flip: the other side of the street, facing away from the camera."""
    def __init__(self, y, flip=False):
        self.y, self.flip, self.all, self.glow = y, flip, [], []        # glow: where lamps hang, and how big their light is

    def put(self, name, s, x, y=0., z=0., thick=.05, tilt=0., pixel=P):
        k = -1 if self.flip else 1
        o = slab(name, s, (x, self.y + y * k, z), thick, 180 if self.flip else 0, pixel=pixel)
        if tilt:
            o.rotation_euler.x = math.radians(tilt)
        self.all.append(o)
        return o

    def house(self, x, wide=3.6, floors=2, wall=RED, frame='green', what='cakes', sign='CAKES', stripes=('f0e6d0', 'c04a40'), seed=1, top='flat', extra=None):
        w, c = N(wide), x + wide / 2
        GF, FL = 2.36, 1.62                                        # how high the shop is, and one floor
        h = GF + FL * floors + .34
        wood = FRAME[frame]
        self.put('wall', bricks(w, N(h), wall, seed), c, .02, 0, .3)
        self.put('ledge', plate(w, 12, SAND, seed, (0, 0), .4, .6), c, -.06, GF, .14)
        self.put('cornice', plate(w + 8, 20, SAND, seed + 1, (0, 0), .4, .55), c, -.10, h - .12, .30)
        lives = ('curtain', 'dark', 'plant', 'dark', 'blind', 'someone', 'dark', 'curtain')
        n = max(2, int(wide / 1.25))
        for q in (x + .11, x + wide - .11):                        # light stones up both edges
            self.put('quoin', quoin(N(h - GF - .16), seed + int(abs(q) * 7)), q, -.02, GF + .12, .06)
        self.put('gutter', plate(w + 4, 5, CHROME[:3], 2, (90, 0), .4, .3), c, -.16, h + .01, .06)
        self.put('drain', drainpipe(N(h - .1), seed), x + wide - .02, -.13, 0, .08)
        for f in range(floors):
            for i in range(n):
                X = x + wide * (i + .5) / n
                self.put('lintel', lintel(66, seed), X, -.02, GF + .30 + f * FL + 84 * P, .06)
                if (seed + f * 2 + i) % 3 == 0:                    # somebody grows something
                    from street import flowers
                    self.put('box', plate(54, 12, FRAME['wood'], 3, (0, 0), .6, .5), X, -.26, GF + .32 + f * FL, .16)
                    self.put('bloom', flowers(56, 22, seed + i), X, -.20, GF + .32 + f * FL + 9 * P, .02)
                    self.put('bloom', flowers(50, 16, seed + i + 9), X + .01, -.27, GF + .32 + f * FL + 7 * P, .02)
                if (seed + f + i) % 7 == 5:
                    self.put('dish', dish(), X + .55, -.22, GF + .75 + f * FL, .03)
                self.put('pane', props.window(50, 84, seed * 7 + f * 5 + i, lives[(seed * 3 + f * 3 + i * 2) % 8], .72), X, -.03, GF + .32 + f * FL, .06)
                self.put('sill', plate(60, 6, SAND, 3, (0, 0), .4, .7), X, -.09, GF + .26 + f * FL, .12)
        dw = .74
        self.put('shop', shop_window(N(wide - dw - .55), N(1.50), wood, what, seed + 2), x + (wide - dw - .55) / 2 + .16, -.05, .36, .08)
        self.put('under', plate(N(wide - dw - .55), N(.36), wood, seed, (44, 0), .4, .4), x + (wide - dw - .55) / 2 + .16, -.06, 0, .09)
        self.put('sdoor', shop_door(N(dw), N(1.86), wood), x + wide - dw / 2 - .18, -.05, 0, .08)
        self.put('sign', shop_sign(sign, N(wide - .30), wood[:3]), c, -.12, GF - .36, .10)
        for k in (-.28, .28):                                      # two lamps on necks light the sign
            self.put('neck', neck(), c + k * wide, -.34, GF - .12, .03)
            self.glow.append((c + k * wide, self.y - .36, GF - .10, .55))
        self.put('slot', plate(16, 5, BRASS, 2, (0, 0), .2, .7, .2), x + wide - dw / 2 - .18, -.07, .92, .03)
        self.put('mat', plate(N(.7), 3, TYRE, 2, (0, 0), .2, .6), x + wide - dw / 2 - .18, -.42, 0, .34)
        if stripes:
            self.put('awning', awning(N(wide - dw - .45), N(.62), pal(stripes[0]) * A([[.5], [.75], [1.]]), pal(stripes[1]) * A([[.5], [.75], [1.]])), x + (wide - dw - .55) / 2 + .16, -.62, 1.62, .02, -52)
        if top == 'roof':
            from street import shingles
            self.put('roof', shingles(w + 10, N(1.3), seed), c, -.12, h + .02, .05, -40)
        for i in range(2):
            X = x + wide * (.22 + .5 * i)
            self.put('chimney', bricks(26, 44, CLAY, seed + i), X, .5, h, .3)
        return x + wide

    def bank(self, x, wide=5.4):
        """The bank from the front. Gives the two halves of the door back."""
        from robbing_the_bank import GREEN, leaf
        c, h = x + wide / 2, 4.30
        w = N(wide)
        wall = Skin(w, N(h), 3)
        wall.tone(np.clip(.46 + (wall.blotch(40, 4) - .5) * .30 + (wall.blotch(10, 5) - .5) * .16 - .24 * ((wall.y % 30 == 0) | ((wall.x + (wall.y // 30 % 2) * 26) % 52 == 0)), 0, 1), MARBLE, .4)
        wall.a = ~((abs(wall.x - w / 2 + .5) < N(.62)) & (wall.y > wall.h - N(2.02)))
        self.put('bankwall', wall, c, .02, 0, .10)
        for k in (-1.78, 1.78):
            self.put('bankwin', props.window(64, 118, 5, 'blind', 1.2), c + k, -.02, .70, .06)
        doors = [self.put('leafL', leaf(N(.62), N(2.0), False), c - .62, .0, .28, .05), self.put('leafR', leaf(N(.62), N(2.0), True), c + .62, .0, .28, .05)]
        for o, k in zip(doors, (.31, -.31)):                       # they hang from their outer edge
            o.data.transform(Matrix.Translation((k, 0, 0)))
        gl = Skin(130, 180, 3)
        gl.tone(np.clip(.9 - gl.y / 180 * .5 + (gl.blotch(20, 4) - .5) * .3, 0, 1), pal('6a3a10', 'b87428', 'f0b458', 'ffe6a8'), .5)
        gl.glow[:] = 1.5
        self.put('gold', gl, c, .45, .2, .02, pixel=.0125)
        for k in (-2.45, -1.02, 1.02, 2.45):
            self.put('column', column(N(2.56)), c + k, -.62, .28, .34)
        self.put('beam', plate(w, N(.62), MARBLE, 6, (0, 0), .3, .50), c, -.70, 2.84, .60)
        self.put('ped', pediment(w + 14, N(1.35)), c, -.76, 3.46, .60)
        self.put('bname', shop_sign('BANK', N(2.5), GREEN[:3], BRASS[4], 34, 42), c, -.76, 2.90, .08)
        st = lambda ww: stones(ww, N(.14), pal('4a3f36', '7a6a58', 'a8967c', 'd2c0a0'), 30, 8)
        self.put('step', st(w - 20), c, -.86, .14, 1.0)
        self.put('step', st(w), c, -1.10, 0, 1.2)
        self.door, self.doors = c, doors
        return x + wide

    def swing(self, u):
        """The bank doors open outwards. u: 0 shut, 1 open."""
        for o, k in zip(self.doors, (1, -1)):
            o.rotation_euler.z = math.radians(-112 * k * u)


LANE, KERB, MID = 0., 1.12, -1.22                                 # where the cars drive, where the pavement begins, the line in the middle


def kept(f):
    """A big picture is drawn once and then read from work/cache. A change in its code or in the numbers draws it again."""
    def get(*a, **k):
        import hashlib
        import inspect
        key = hashlib.md5((inspect.getsource(f) + repr((a, sorted(k.items()), P, LANE, KERB, MID))).encode()).hexdigest()[:16]
        path = f'{HERE}/work/cache/pictures/{f.__name__}_{key}.npz'
        if os.path.exists(path):
            z = np.load(path)
            s = Skin(4, 4, 1)
            s.h, s.w = z['a'].shape
            for q in z.files:
                setattr(s, q, z[q].astype(bool if q == 'a' else np.float64))
            return s
        s = f(*a, **k)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        part = f'{path[:-4]}.{os.getpid()}.npz'
        np.savez(part, **{q: getattr(s, q).astype(bool if q == 'a' else np.float32) for q in ('c', 'a', 'up', 'rough', 'glow')})
        os.replace(part, path)
        return s
    return get


@kept
def road(long, x0, zebra=None, line='solid', seed=9):
    """The street from above, from the far pavement to the near one. x0: where it starts. zebra: where people cross. line: solid (nobody may pass) or dashed."""
    near, far = -5.2, 2.6
    w, h = N(long), N(far - near)
    s = Skin(w, h, seed)
    y = far - s.y * P
    x = x0 + s.x * P
    v = .40 + (s.r.random((h, w)) - .5) * .30 + (s.blotch(60, 3) - .5) * .30 + (s.blotch(9, 5) - .5) * .12 + .08 * np.exp(-((abs(y - LANE) - .5) / .2) ** 2)
    s.tone(np.clip(v, 0, 1), pal('16161f', '23232e', '32323e', '464652', '5e5e68'), .5)
    s.rough[:] = .16 + s.blotch(24, 6) * .34
    s.up *= .4
    crack = abs(s.blotch(30, 11) - .5) < .012
    s.c[crack] *= .5
    pool = (s.blotch(44, 15) * .75 + s.blotch(12, 17) * .25 > .60) & (abs(y - MID) < 2.4)
    s.c[pool], s.rough[pool] = s.c[pool] * .55, .03
    worn = s.blotch(4, 13) * .5 + s.blotch(14, 14) * .5
    WHITE_ = pal('5a5a62', '7c7c80', '9c9b98', 'b8b6ae')
    mark = (abs(y - MID) < .055) & ((line == 'solid') | (x % 1.6 < .9))
    if zebra is not None:
        mark &= abs(x - zebra) > 1.25
        mark |= (abs(x - zebra) < .85) & ((y - KERB) % .60 < .32) & (y < KERB) & (y > 2 * MID - KERB)
        mark |= (abs(abs(x - zebra) - 1.10) < .05) & (y < KERB) & (y > 2 * MID - KERB) & ((y * 5) % 2 < 1)
    mark &= worn < .70
    s.tone(np.clip(.8 + (worn - .5) * .5, 0, 1), WHITE_, .4, mark)
    s.rough[mark] = .5
    yellow = ((abs(y - KERB + .20) < .035) | (abs(y - KERB + .31) < .035)) & (worn < .74)      # no parking. Everybody obeys
    if zebra is not None:
        yellow &= abs(x - zebra) > 1.25
    s.tone(np.clip(.75 + (worn - .5) * .5, 0, 1), pal('6a4a14', 'a87a1c', 'd8a42c', 'f0c44a'), .4, yellow)
    r = np.random.default_rng(seed)
    for i, X in enumerate(np.arange(x0 + 2.2, x0 + long, 5.3)):
        Y = (-.62, .52, -1.9)[i % 3]
        patch = (abs(x - X - 1.9) < .55 + .1 * (i % 3)) & (abs(y + .4 * (i % 2)) < .34)      # tar on top of tar
        s.c[patch], s.up[patch] = s.c[patch] * .72, .45
        s.c[patch & ((abs(abs(x - X - 1.9) - .53 - .1 * (i % 3)) < .02))] *= .5
        R = np.hypot(x - X, (y - Y))
        lid = R < .30
        an = ((x - X) * 14).astype(int) + ((y - Y) * 14).astype(int)
        s.tone(np.clip(.45 + .4 * (an % 2 == 0) - .5 * (abs(R - .27) < .02) + .3 * (R > .28), 0, 1), pal('14161c', '2a2e36', '4a505a', '70767e'), .4, lid)
        s.rough[lid], s.up[lid] = .22, np.where(an % 2 == 0, .8, .2)[lid]
        grate = (abs(x - X - 3.4) < .24) & (y > KERB - .20) & (y < KERB - .05)
        s.c[grate] = np.where((s.x % 5 < 2)[..., None], pal('0a0b10')[0], pal('4a505a')[0])[grate]
        tyre = (abs(y - LANE - .42) < .055) | (abs(y - LANE + .42) < .055)
        s.c[tyre & (s.blotch(20, 31) > .52)] *= .985
    eyes = (abs(y - MID) < .03) & (abs(x % 1.6 - 1.2) < .03)      # small glass eyes along the line
    s.c[eyes], s.glow[eyes] = pal('fff0c0')[0], 2.4
    for a, b in ((KERB, 9), (-9, 2 * MID - KERB)):                 # both pavements
        q = (y > a) & (y < b)
        t = tiles(w, h, 26, pal('2a2c38', '40444f', '5c606a', '7c808a', '9ea2a8'), 4, .2, .5)
        s.c[q], s.rough[q], s.up[q] = t.c[q], .30 + s.blotch(18, 8)[q] * .3, .5
        e = q & ((abs(y - KERB) < .10) if a == KERB else (abs(y - b) < .10))
        s.tone(np.clip(.7 + (s.blotch(9, 3) - .5) * .3 - .4 * (s.x % 60 == 0), 0, 1), SAND, .4, e)
    s.rough = np.clip(s.rough, .02, 1)
    return s


def church(w=230, h=420):
    """Far away behind the trees: a tower with a clock that is always a little early."""
    s = Skin(w, h, 4)
    x, y = s.x, s.y
    s.a = (abs(x - 60) < 34) & (y > 120) | (y > 120 - 0) & (x > 60) & (y > 250 + abs(x - 150) * .9) & (x < 226) | (abs(x - 60) < 40 * np.clip((y - 8) / 112, 0, 1)) & (y < 122) | (abs(x - 60) < 1.6) & (y < 12) | (abs(x - 60) < 5) & (abs(y - 5) < 1.2)
    s.tone(np.clip(.45 + (s.blotch(30, 3) - .5) * .4 - .2 * (y % 14 == 0), 0, 1), pal('2a2342', '3e3258', '58466e', '7a6080'), .4)
    R = np.hypot(x - 60, y - 160)
    s.c[R < 22], s.glow[R < 22] = pal('ffe2a0')[0], .9
    hands = (R < 18) & ((abs(x - 60) < 1.3) & (y < 160) | (abs(y - 160 - (x - 60) * .1) < 1.6) & (x > 60) & (x < 73))
    s.c[hands | (abs(R - 21) < 1.4)], s.glow[hands | (abs(R - 21) < 1.4)] = pal('1c1430')[0], 0
    for wx in (120, 150, 180):
        q = (abs(x - wx) < 6) & (y > 330) & (y < 372) & s.a
        s.c[q], s.glow[q] = pal('ffb65a')[0], .8
    return s


GREY_, BLACK_ = pal('6d6a7a', '9a97a5', 'c2bfca', 'e0dde2', 'ffffff'), pal('0f0f16', '1d1c28', '34303f', '554d5c', '80737a')


def people():
    """Everybody who lives here: what folk.Person needs to make them."""
    import folk
    S = lambda **q: q
    return {
        'you': S(),
        'examiner': S(skin='fair', top='suit', coat=pal('3a1a2c', '5c2a44', '864064', 'b06088', 'd890b0'), shirt=pal('1c4a4a', '2c7a74', '5ab8a8'), hair=pal('3a1408', '6a2810', 'a04a1c', 'd07a34', 'f0b070'), locks=folk.bun, skirt=.45,
                      trousers=pal('2a1420', '44223a', '643456', '8a5078'), shoes=pal('10080c', '241018', '402030', '604050'), glasses=True, made_up=True, smart=True, seed=31, body=S(limb=.88, wide=.92, chest=.6)),
        'learner': S(skin='deep', top='knit', coat=pal('0c3a24', '14603a', '208a54', '4ab87c', '90e0ac'), shirt=pal('d8c890', 'f0e6b8', 'fff8dc'), shoes=pal('101820', '243848', '3c5c74', '6a90ac'), hair=BLACK_, locks=folk.curly, seed=12, body=S(tall=1.08, wide=.88, limb=.86)),
        'chief': S(skin='fair', top='suit', coat=pal('0c1430', '16224a', '243668', '3a5290', '6a86c0'), trousers=pal('0a0f1e', '141c34', '20294a', '323f66'), shoes=pal('0b0b10', '1c1a22', '3a3640', '7a7480'), shirt=pal('0a0f1e', '20294a', '4a5a88'),
                   hair=GREY_, locks=folk.swept, moustache=True, smart=True, hat=S(kind='peaked'), seed=15, body=S(belly=1., wide=1.12, limb=1.1)),
        'gran': S(skin='fair', top='knit', coat=pal('2a1f45', '43326b', '644e94', '8d78bd', 'bcaade'), shirt=pal('4d3a18', 'a88436', 'd8b75c', 'f7e29b'), hair=GREY_, locks=folk.bun, skirt=.62, trousers=pal('2c1a26', '4a2c3e', '6b4258', '94627a'),
                  shoes=pal('1c1018', '3a2430', '5c3c4c', '80586a'), smart=True, age=1, glasses=True, seed=5, body=S(tall=.90, hunch=22, belly=.5, limb=.92)),
        'kid': S(skin='fair', top='knit', shoes=pal('2a2408', '6a5a10', 'b89a1c', 'e8cc4a'), coat=pal('5a1814', '96281e', 'cc4430', 'ee7a50', 'ffb58a'), shirt=pal('e0d2b0', 'f0e6cc', 'fbf4e0'), hair=pal('4a2408', '8a4a10', 'c67a1c', 'eea83a', 'ffd880'), seed=7,
                 hat=S(kind='beanie', colors=pal('0c3038', '145059', '1f7a80', '3fa8a4')), head=1.42, body=S(tall=.68, limb=.95)),
        'boss': S(skin='deep', top='suit', coat=pal('14161d', '24272f', '3a3f4a', '565e6c', '7f8996'), shirt=pal('5a0c14', '98202a', 'd84a4a'), trousers=pal('0f1116', '1c1f27', '2d313b', '454c5a'), shoes=pal('140c0c', '2c1a18', '4a2e28', '7a5244'), smart=True, hair=BLACK_, locks=folk.swept, moustache=True, hat=S(kind='bowler', colors=pal('08080c', '14141a', '24242e', '3c3c48')),
                  seed=9, body=S(tall=1.12, belly=.6, chest=.8, wide=1.15)),
        'cop': S(skin='warm', top='suit', coat=pal('0c1430', '16224a', '243668', '3a5290', '6a86c0'), trousers=pal('0a0f1e', '141c34', '20294a', '323f66'), shoes=pal('0b0b10', '1c1a22', '3a3640', '7a7480'), shirt=pal('5d7090', '8ea2bd', 'bccbdc'),
                 hair=pal('2d1608', '5a2c10', '8a4a1c', 'b8702e', 'e0a050'), locks=folk.ponytail, smart=True, hat=S(kind='peaked'), seed=18, body=S(limb=.95)),
        'cop2': S(skin='deep', top='suit', coat=pal('0c1430', '16224a', '243668', '3a5290', '6a86c0'), trousers=pal('0a0f1e', '141c34', '20294a', '323f66'), shoes=pal('0b0b10', '1c1a22', '3a3640', '7a7480'), shirt=pal('5d7090', '8ea2bd', 'bccbdc'),
                  hair=BLACK_, locks=folk.swept, smart=True, hat=S(kind='peaked'), seed=23, body=S(tall=1.06, chest=.8, wide=1.05)),
        'red': S(skin='warm', coat=pal('4a0c10', '7a1a1c', 'a83230', 'd05a4a', 'f09078'), shirt=pal('d8c890', 'f0e6b8', 'fff8dc'), hair=pal('6a2408', 'a8440e', 'de6e1c', 'f8a040', 'ffd080'), locks=folk.tousled, trousers=pal('1c1c22', '32323a', '4c4c56', '6c6c78'), shoes=pal('d8d4c8', 'eceae0', 'ffffff'), seed=26)}


def signpost(rows, ground='2a5aa8', ink='ffffff', w=78, size=16, post=120, big=None):
    """A square sign on a pole. big: one large letter above the rows."""
    h = 12 + (34 if big else 0) + len(rows) * (size + 1)
    s = Skin(w, h + post, 3)
    x = abs(s.x - w / 2 + .5)
    s.tone(np.clip(.62 - x / 8, 0, 1), CHROME, .3)
    s.a = (s.y < h) & ~((np.minimum(s.x, w - 1 - s.x) + np.minimum(s.y, h - 1 - s.y)) < 4) | (x < 2.6)
    q = s.y < h
    s.tone(np.clip(.7 + (s.blotch(9, 3) - .5) * .3, 0, 1), pal(ground) * A([[.6], [1.], [1.15]]), .3, q)
    s.glow[q] = .12
    e = q & ((x > w / 2 - 4) & (x < w / 2 - 2) | (abs(s.y - 2.5) < 1) | (abs(s.y - h + 3.5) < 1)) & (x < w / 2 - 2)
    s.c[e] = pal(ink)[0]
    if big:
        s.c[letters(s, big, w / 2, 23, 36)] = pal(ink)[0]
    for i, r in enumerate(rows):
        s.c[letters(s, r, w / 2, (40 if big else 6) + (i + .5) * (size + 1), size)] = pal(ink)[0]
    return s


def lay(name, s, x, y, z=.004, turn=0., pixel=P):
    o = slab(name, s, (0, 0, 0), .004, pixel=pixel)
    o.rotation_euler, o.location = (math.radians(-90), 0, math.radians(turn)), (x, y, z)
    return o


def again(objs, move=(0, 0, 0), turn=0., about=(0, 0)):
    """The same things once more somewhere else. They share their pictures, so this costs almost nothing."""
    out, c = [], Matrix.Translation((*about, 0))
    m = Matrix.Translation(move) @ c @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ c.inverted()
    for o in objs:
        q = bpy.data.objects.new(o.name, o.data)
        bpy.context.scene.collection.objects.link(q)
        q.matrix_world = m @ o.matrix_basis
        out.append(q)
    return out


ZEBRA = 4.8


class Town(Stage):
    """The street in front of the bank, just after sunset. Everything drives to the right. The camera stands at y -7.6 and looks towards +y, or on the road and looks along it."""
    air, mood, colors = (.085, .072, .112), (1.4, 1.2, .52), ('1a1030', '7a5a72', 'ffcf9a', .15)
    WARM = 1, .66, .34
    side_only, along_only = (), ()

    def more(self):
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.cuts = dict(post=c('street_lamp_01', size=3.3), bin=c('metal_trash_can', size=.80), hydrant=c('fire_hydrant', size=.62), bags=c('trashbag', size=.50), crate=c('wooden_crate_01', wide=.55), box=c('power_box_01', size=1.0),
                         pot=c('potted_plant_02', size=.75), pot2=c('potted_plant_04', size=.85), planter=c('planter_box_02', wide=.95), bench=c('painted_wooden_bench', wide=1.5), cart=c('CoffeeCart_01', size=1.9), ac=c('exterior_aircon_unit', wide=.66),
                         apples=c('plastic_crate_01', wide=.5), tyre=c('old_tyre', size=.55), cone=c('WetFloorSign_01', size=.6))

    def build(self):
        self.street()

    def thing(self, name, s, x, y, z=0., thick=.06, turn=0.):
        o = slab(name, s, (x, y, z), thick, turn, pixel=P)
        self.stuff.append(o)
        return o

    def halo(self, x, y, z, big, k=.55, rgb=None):
        if not hasattr(self, '_halo'):
            v, u = np.mgrid[0:120, 0:120] / 120.
            self._halo = np.clip(1 - np.hypot(u - .5, v - .5) * 2, 0, 1) ** 2.3
            self.halos = []
        o = shine('halo', self._halo[..., None] * A(rgb or self.WARM), (x, y, z), (big, big), k, steps=0)
        self.halos.append(o)
        return o

    def street(self):
        from street import flowers, tree
        from street import town as roofs
        self.stuff = []
        K, far = self.cuts, 1.55
        g = wet(slab('ground', road(38, -14, zebra=ZEBRA), (5, -5.2, -.02), .02, pixel=P, tile=.004))
        g.rotation_euler = (math.radians(-90), 0, 0)
        # --- the houses
        r = self.row = Row(2.55)
        a = r.house(-9.6, 3.4, 2, CLAY, 'blue', 'coats', 'BAD COATS', ('e8e0cc', '3a5a8a'), seed=3, top='roof')
        left = list(r.all)
        k = len(r.all)
        b = r.bank(a)
        bank = r.all[k:]
        k = len(r.all)
        x = r.house(b, 3.7, 2, RED, 'plum', 'masks', 'MASKS', ('f0e6d0', '7a3a70'), seed=5)
        x = r.house(x, 3.9, 3, SLATE, 'red', 'cars', 'DRIVING SCHOOL', None, seed=8, top='roof')
        x = r.house(x, 3.4, 2, OLIVE, 'wood', 'cakes', 'FUNERAL CAKES', ('f4ecd8', 'a84a5a'), seed=11)
        x = r.house(x, 3.8, 2, CLAY, 'green', 'cases', 'LOST SUITCASES', ('e8e0cc', '2a6a4c'), seed=14, top='roof')
        x = r.house(x, 3.4, 3, RED, 'blue', 'teeth', 'DENTIST', None, seed=17)
        x = r.house(x, 3.6, 2, SLATE, 'plum', 'clocks', 'LOST TIME', ('f0e6d0', '3a3a7a'), seed=21, top='roof')
        copy = left + r.all[k:]
        again(copy, (-31, 0, 0))                                   # further down the road
        again(copy[len(left):], (-52, 0, 0))
        self.near = again(copy, (0, 0, 0), 180, (4, MID)) + again(copy, (-31, 0, 0), 180, (4, MID))      # the other side: only when you look along the road
        gl = again([g], (-38, 0, 0))
        wet(gl[0])
        # --- on the walls
        for i, (X, z) in enumerate(((.72, 1.02), (6.42, 1.12), (-6.5, 1.0))):
            slab('wanted', wanted(), (X + (1.56 if i == 0 else 0), 2.44, z), .008, pixel=P)
        slab('missing', props.missing(), (10.06, 2.44, 1.05), .008, pixel=P)
        slab('hours', shop_sign('ROBBERIES 9-5', N(1.15), pal('0d2420', '16403a', '226055'), BRASS[4], 14, 22), (-3.5, 2.30, 2.44), .02, pixel=P)
        slab('ac', K['ac'], (12.3, 2.30, 2.9), .22, pixel=P)
        self.bell = slab('bell', self.alarm(), (-5.55, 2.36, 2.40), .10, pixel=P)
        # --- on the pavement
        T = self.thing
        T('coats', rail(5), -8.4, 2.05, thick=.03)
        T('news', aboard(['BANK', 'ROBBED', '94 TIMES', 'TODAY'], 'e8dcc0', '1a1418', gold=(), w=74, size=16), -6.55, 1.75)
        T('getaway', signpost(['GETAWAY', 'CARS ONLY'], big='P', w=84, size=15, post=158), -.30, 1.32, thick=.03)
        T('pillar', pillar(), .10, 1.80, thick=.30)
        T('bike', bike(), 1.02, 2.12, thick=.04)
        T('board1', aboard(['ALL MASKS', 'SAME FACE'], '2a1830', w=82), 1.95, 1.72)
        T('bin', K['bin'], 5.02, 2.18, thick=.3)
        T('bags', K['bags'], 5.42, 2.10, thick=.2)
        T('board2', aboard(['LESSON 1', 'IS FREE.', 'YOU NEED', '42.'], '3a1418', gold=(3,), w=78), 6.55, 1.72)
        T('meter', meter(), 5.25, 1.30, thick=.05)
        T('hydrant', K['hydrant'], 7.35, 1.42, thick=.14)
        T('board3', aboard(['BURY ME', 'IN CREAM'], '18302a', gold=(1,), w=78), 8.9, 1.72)
        T('plant', K['pot2'], 7.0, 2.16, thick=.08)
        T('bench', K['bench'], 8.0, 2.10, thick=.3)
        T('pile', cases(), 11.2, 2.0, thick=.24)
        T('board4', aboard(['IF IT IS RED', 'IT IS NOT', 'YOURS'], '142434', w=92), 12.35, 1.72)
        T('phone', phonebox(), 14.0, 1.75, thick=.7)
        T('crate', K['crate'], -9.9, 1.9, thick=.3)
        T('planter', K['planter'], -1.36, 2.02, thick=.3)
        slab('bloom', flowers(N(.9), N(.30), 5), (-1.36, 2.10, .34), .02, pixel=P)
        slab('bloom', flowers(N(.86), N(.22), 9), (-1.34, 2.00, .32), .02, pixel=P)
        again([self.stuff[-1]], (-4.3, 0, 0))
        BARK, LEAF = pal('1a1218', '32222a', '503840', '74545a'), pal('1e1a14', '3a2a18', '5e3e1c', '865a26', 'a87c3c')
        crown = [slab('tree', tree(N(3.6 - .5 * i), N(3.6 - .2 * i), 7 + 5 * i, BARK, LEAF, .03 - .03 * i, 1.4), (7.15, 1.70, 0), .05, a, pixel=P) for i, a in enumerate((0, 62, 118))]      # three pictures through each other: round from every side
        self.trees = [(crown, 7.15), (again(crown, (-13.2, .05, 0)), -6.05), (again(crown, (6.1, .1, 0)), 13.25)]
        slab('twenty', round_sign('20'), (2.0, 1.32, 0), .03, pixel=P)
        self.beacons = [T('beacon', beacon(), ZEBRA - 1.15, y, thick=.06) for y in (1.32, -3.72)]
        # --- lamps you can see
        first = slab('post', burning(K['post']), (-6.95, 1.42, 0), .05, pixel=P)
        posts = [-6.95, .78, 8.45, 15.2]
        again([first], (posts[1] - posts[0], 0, 0)), again([first], (posts[2] - posts[0], 0, 0)), again([first], (posts[3] - posts[0], 0, 0)), again([first], (-9, 0, 0)), again([first], (-18, 0, 0))
        for i, X in enumerate(posts):
            self.halo(X + .06, 1.34, 2.90, 2.3, .42), self.halo(X + .06, 1.33, 2.90, .75, .55)
        for X in (-15.95, -24.95):
            self.halo(X + .06, 1.34, 2.94, 2.0, .26)
        for X, y, z, big in r.glow:
            self.halo(X + .06, y - .04, z - .02, big, .32)
        for X, y in ((ZEBRA - 1.15, 1.30), (ZEBRA - 1.15, -3.74)):
            self.beacons.append(self.halo(X, y, 2.0, .8, .38, (1, .52, .12)))
        # --- across the street
        for i, (X, w, y, z) in enumerate(((-2.4, 9.4, 1.0, 3.05), (5.6, 7.4, .9, 3.2), (12.6, 7.0, 1.0, 3.1))):
            slab('bunting', bunting(N(w), 34, 3 + i), (X, y, z), .008, pixel=P)
        # --- behind it
        slab('church', church(), (-14.8, 13, 0), .05, pixel=.026)
        s = self.sky_ = slab('sky', dusk(), (4, 27, -9), .01, pixel=.046)
        t = slab('town1', roofs(N(26), N(5), 5, pal('2e2446', '40305a', '56406c'), pal('ffc878')[0], 100), (4, 14, 0), .05, pixel=P * 1.7)
        haze = slab('town2', roofs(N(26), N(5), 5, pal('a86a60', 'b87a66', 'c88c70'), pal('ffe2a0')[0], 90, .55), (4, 14, 0), .05, pixel=P * 1.7)
        haze.hide_render = True
        self.ends = []
        for X, a in ((-52, 90), (56, -90)):
            for o in again([s], (X * 1.1 - 4, -27 + MID, 0), a, (4, 27)):
                o.matrix_world = o.matrix_world @ Matrix.Diagonal((2.4, 1, 2.0, 1))
                o.location.z = -29
                self.ends.append(o)
            self.ends += again([haze], (X * .82 - 4, -14 + MID, -.2), a, (4, 14))
        for o in self.ends:
            o.hide_render = False
        wet(again([g], (38, 0, 0))[0])
        slab('jet', jet(), (7.6, 25, 11.0), .01, pixel=.034)
        # --- in front, blurred
        self.front = [slab('bloomF', flowers(N(1.5), N(.86), 31), (X, -4.75, 0), .03, pixel=P) for X in (-5.2,)] + [slab('railF', self.railing(), (-3.6, -4.5, 0), .04, pixel=P)]
        self.front += again(self.front[:2], (5.4, -.1, 0)) + again(self.front[:2], (10.8, 0, 0)) + again(self.front[:2], (16.2, -.1, 0))
        # --- light
        self.lamp('sun', (9, -4.6, 3.0), (0, 1.5, 1.0), 1.0, 760, (1, .60, .34))
        self.lamp('sky', (-3, -7, 6), (0, 0, 1.2), 3.5, 560, (.56, .66, 1))
        for i, X in enumerate((-8.4, .6, 4.4, 8.0, 11.6)):
            self.lamp(f'shop{i}', (X, 2.30, 1.5), (X, -.6, 0), .9, 46, (1, .66, .32))
        self.lamp('bankdoor', (-3.5, 2.75, 1.3), (-3.5, 0, .4), .5, 0, (1, .72, .38))
        for i, X in enumerate(posts[:3]):
            self.lamp(f'post{i}', (X + .05, 1.20, 2.90), None, .06, 34, self.WARM)
        self.leaves = Bits('leaves', 70, (.62, .24, .06), 0, .7)
        rr = np.random.default_rng(8)
        self.leaf = rr.random((70, 5))
        # --- air
        v, u = np.mgrid[0:160, 0:240] / A([160., 240.])[:, None, None]
        ray = np.clip(1 - abs(v - .20 - (1 - u) * .55) / (.10 + (1 - u) * .42), 0, 1) ** 1.3 * np.clip(u * 1.6, 0, 1) * np.clip((1 - u) * 5, 0, 1)
        self.ray = shine('ray', ray[..., None] * A((1, .62, .36)), (0, .9, 2.3), (9, 5), .13, flat=True, steps=0)
        from stage import cloud, low
        self.mist = [shine(f'mist{i}', cloud(N(w) // 3, N(h) // 3, 30 + i, c, low(at[2], h)), at, (w, h), q, flat=True, steps=0) for i, (at, w, h, c, q) in enumerate((
            ((2, 11, 1.8), 34, 5, (.92, .52, .46), .30), ((2, 1.0, .40), 26, 1.1, (.80, .56, .52), .07), ((2, -2.6, .30), 26, .9, (.60, .52, .70), .07)))]
        self.smoke = [shine('smoke', cloud(60, 110, 50 + i, (.62, .48, .56), lambda x, y: np.clip(1 - abs(x - .5) * 2.6, 0, 1) * np.clip(y * 2, 0, 1) * np.clip((1 - y) * 5, 0, 1)), (X, 3.1, z), (.9, 1.7), .55, flat=True, steps=0) for i, (X, z) in enumerate(((1.2, 7.1), (8.6, 7.0)))]
        self.birds = [[slab('bird', pigeon(i), (0, 0, 0), .02, pixel=P * .9) for i in range(4)] for _ in range(5)]
        self.swarm = slab('swarm', self.flock(), (0, 24, 12.2), .01, pixel=.03)

    def railing(self):
        s = Skin(150, 74, 3)
        s.a = (s.y < 4) | (abs(s.y - 60) < 2) | (s.x % 16 < 3) | (np.hypot(s.x % 75 - 1.5, s.y - 3) < 6)
        s.tone(np.clip(.6 - s.y / 200 + (s.blotch(5, 3) - .5) * .4, 0, 1), pal('0c1018', '1a202c', '2e3644', '4c5666'), .4)
        return s

    def alarm(self):
        s = Skin(30, 34, 3)
        x, y = abs(s.x - 14.5), s.y
        s.a = (np.hypot(x, (y - 14)) < 14) | (x < 9) & (y > 24)
        s.tone(np.clip(.8 - s.y / 40 - .3 * (abs(np.hypot(x, y - 14) - 10) < 1), 0, 1), pal('4a0c10', '9a1a1c', 'd83a2e', 'ff7a5a'), .3)
        s.glow[np.hypot(x, y - 14) < 9] = 1.2
        return s

    def flock(self):
        s = Skin(120, 40, 3)
        s.a[:] = False
        for i, (a, b) in enumerate(((60, 6), (48, 12), (72, 13), (37, 19), (85, 18), (25, 25), (98, 26))):
            s.a |= (abs(s.y - b - abs(abs(s.x - a) - 3) * .8) < 1) & (abs(s.x - a) < 6)
        s.c[:] = pal('2a2042')[0]
        return s

    def view(self, x, along=False):
        """x: what the picture is about. along: the camera looks down the road."""
        for o in self.near:
            o.hide_render = not along
        for o in self.front:
            o.hide_render = along
        L = self.lamps
        if along:
            L['sun'][0].location, L['sky'][0].location = (x + 9, 0, 3.6), (x + 3, -3.4, 6)
        else:
            L['sun'][0].location, L['sky'][0].location = (x + 7.5, -4.6, 3.0), (x - 3.4, -7, 6)
        for n, to in (('sun', (x, 1.0, .9)), ('sky', (x, 0, 1.2))):
            o = L[n][0]
            from mathutils import Vector as V
            o.rotation_euler = (V(to) - o.location).to_track_quat('-Z', 'Y').to_euler()
        self.ray.location.x = x + 1.4
        self.ray.hide_render = along

    def life(self, t, scare=None, at=(-1.9, 1.35)):
        """What moves by itself: leaves, smoke, mist, birds. scare: the second at which the pigeons fly off."""
        import pace
        T = pace.now(t)
        q = self.leaf
        X = -7 + (q[:, 0] * 22 + T * (.25 + .7 * (q[:, 3] > .55) * q[:, 1])) % 22
        up = (q[:, 3] > .80) * (1.2 + 1.1 * np.sin(T * .9 + q[:, 4] * 9)) + (q[:, 3] > .55) * .02 * abs(np.sin(T * 5 + q[:, 4] * 9))
        Y = np.where(q[:, 2] < .6, KERB - .28 + q[:, 2] * .9, -3.3 + q[:, 2] * 4)
        a = q[:, 4] * 7 + T * (q[:, 3] > .55) * 3
        s = P * (.9 + 1.2 * q[:, 1:2])
        fly = (q[:, 3] > .80)[:, None]
        self.leaves.set(np.stack([X, Y, .012 + up], 1), np.stack([np.cos(a), np.sin(a) * ~fly[:, 0], np.sin(a) * fly[:, 0]], 1) * s, np.stack([-np.sin(a) * ~fly[:, 0], np.cos(a) * ~fly[:, 0], fly[:, 0] * 1.], 1) * s * .7)
        for i, m in enumerate(self.smoke):
            m.location.z, m.location.x = (7.1, 7.0)[i] + .12 * math.sin(T * .7 + i), (1.2, 8.6)[i] + .08 * math.sin(T * .9 + i * 2)
        for i, m in enumerate(self.mist):
            m.location.x = 2 + math.sin(T * .2 + i) * .6 + .08 * T
        for i, (c, X) in enumerate(self.trees):                    # the wind
            for k, o in enumerate(c):
                o.rotation_euler.y = math.radians(.55 * math.sin(T * 1.1 + i * 2 + k * .8) + .25 * math.sin(T * 2.7 + k))
        self.swarm.location.x, self.swarm.location.z = -6 + T * .22, 12.2 + .1 * math.sin(T)
        h = math.floor(T * 12 + 1e-6)
        for i, (b, (dx, dy)) in enumerate(zip(self.birds, ((0, 0), (.34, .16), (-.30, .10), (.62, .02), (.16, .30)))):
            k, x, y, z = int((h + i * 5) % 14 in (3, 4, 7, 8)), at[0] + dx, at[1] + dy, .004
            if scare is not None and t > scare + .03 * i:
                u = t - scare - .03 * i
                k, x, z = 2 + int(h + i) % 2, x + u * (-1.6 + .5 * i), .2 + u * (2.3 + .25 * i) + .3 * u * u
            for j, o in enumerate(b):
                o.hide_render = j != k or z > 7
                o.location, o.scale.x = (x, y, z), (-1 if scare is not None and t > scare and i > 2 else 1)
