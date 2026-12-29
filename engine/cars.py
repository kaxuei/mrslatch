"""The cars of the street. Each kind has its own shape, its own front and its own way of being painted.
Seen from the side a car is a flat picture with holes for windows. Seen from the front (show(front=True)) it also gets a bonnet, a dashboard, seats and a rear window."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix

import pace
from paint import plate
from pixel import Skin, pal, slab
from stage import N, P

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
NAVY, WHITE = pal('0a1024', '132044', '1f3468', '35539a', '6c8cc8'), pal('5b6478', '8f99a8', 'b6c0c8', 'd6dcdc', 'eef2f0')
# corners of the car from the side, in pixels, the ground at the bottom. rear, front: the holes for the windows. sill: where they end. screen: the slanted glass in front, top and bottom.
SHAPES = {
    'mini': dict(w=256, h=118, sill=48, low=103, nose=251, tail=4, wheels=(50, 206), r=21, screen=((160, 9), (194, 47)), back=((40, 10), (18, 47)), roof=(56, 146, 4), seats=(60, 118), face=(104, 58, 'round', 'slats')),
    'saloon': dict(w=300, h=116, sill=47, low=101, nose=294, tail=4, wheels=(58, 244), r=21, screen=((188, 11), (222, 47)), back=((92, 11), (62, 47)), roof=(106, 172, 5), seats=(92, 150), face=(106, 52, 'square', 'mesh'),
                   shell=[(3, 66), (5, 54), (12, 50), (62, 48), (92, 10), (106, 5), (172, 5), (188, 10), (222, 47), (280, 54), (293, 62), (296, 94), (290, 101), (8, 101), (3, 95)],
                   rear=[(76, 47), (98, 13), (133, 13), (133, 47)], front=[(142, 47), (142, 13), (174, 13), (207, 47)], seams=(137, 214, 74)),
    'van': dict(w=290, h=172, sill=70, low=153, nose=287, tail=4, wheels=(56, 236), r=23, screen=((230, 13), (260, 69)), back=((8, 16), (5, 69)), roof=(28, 214, 6), seats=(120, 196), face=(110, 74, 'round', 'oval'),
                shell=[(3, 60), (4, 22), (12, 10), (28, 6), (214, 6), (230, 12), (262, 70), (284, 78), (288, 92), (288, 146), (280, 153), (8, 153), (3, 146)],
                rear=[(114, 60), (114, 28), (180, 28), (180, 60)], front=[(196, 69), (196, 24), (224, 24), (248, 69)], more=[[(30, 60), (30, 28), (102, 28), (102, 60)]], seams=(108, 188, 252)),
    'bubble': dict(w=168, h=124, sill=53, low=108, nose=163, tail=5, wheels=(34, 132), r=17, screen=((124, 13), (147, 52)), back=((40, 13), (14, 52)), roof=(74, 98, 4), seats=(48, 84), face=(92, 52, 'pods', 'smile'),
                   shell=[(4, 72), (8, 52), (22, 28), (46, 10), (74, 4), (98, 4), (124, 12), (147, 52), (156, 62), (163, 74), (166, 96), (160, 108), (10, 108), (4, 98)],
                   rear=[(28, 52), (42, 26), (62, 16), (70, 16), (70, 52)], front=[(78, 52), (78, 14), (98, 14), (117, 22), (134, 52)], seams=(74, 140)),
    'oldie': dict(w=276, h=132, sill=49, low=114, nose=267, tail=4, wheels=(52, 222), r=23, screen=((170, 13), (179, 49)), back=((54, 14), (44, 47)), roof=(66, 158, 7), seats=(74, 126), face=(102, 62, 'big', 'bars'),
                  shell=[(3, 84), (7, 62), (22, 50), (46, 46), (54, 14), (66, 7), (158, 7), (170, 12), (179, 50), (196, 52), (250, 56), (262, 66), (268, 84), (270, 106), (262, 114), (8, 114), (3, 104)],
                  rear=[(58, 48), (64, 17), (104, 17), (104, 48)], front=[(112, 48), (112, 17), (156, 17), (166, 48)], seams=(108, 178, 54))}
KINDS = {'mini': dict(low=pal('1c4a48', '2c6c66', '4a968a', '7cbeaa', 'b4e0cc'), high=pal('7a6a50', 'a8967a', 'd4c6a4', 'efe5c8', 'fffaea'), roof='L', plate='GO SL0W', back=("HOW'S MY DRIVING?", 14, 9)),
         'police': dict(low=pal('0a1024', '132044', '1f3468', '35539a', '6c8cc8'), high=pal('5b6478', '8f99a8', 'c3cbd0', 'eceee8', 'ffffff'), roof='bar', plate='COP 1'),
         'patrol': dict(shape='saloon', low=WHITE, high=NAVY, band='check', roof='bar', plate='COP 2'),
         'wagon': dict(shape='van', low=WHITE, high=WHITE, band='blocks', roof='bar', plate='COP 3', word='POLICE'),
         'beat': dict(shape='bubble', low=pal('1c3a5e', '2c5a8a', '4a86bc', '84b6dc', 'c0def0'), high=WHITE, band='line', roof='cone', plate='COP 4', back=('ONLY 20', 17, 11), word='POLICE'),
         'chiefs': dict(shape='oldie', low=pal('08090e', '12141c', '20242e', '3a404e', '6a7484'), high=pal('08090e', '14161e', '242832', '3e4452', '6e7888'), band='doors', roof='cone', plate='COP 5', back=('THE CHIEF', 16, 12), word='POLICE'),
         'taxi': dict(shape='saloon', low=pal('6a3e08', 'a8680c', 'd89818', 'f2c23c', 'ffe488'), high=pal('7a4a08', 'b87a14', 'e0a428', 'f6cc50', 'ffec9c'), band='taxi', roof='taxi', plate='CAB 20', back=('NO GETAWAYS', 21, 9)),
         'bakery': dict(shape='van', low=pal('5a3a28', '94683e', 'd0a468', 'f0d4a0', 'fff0d0'), high=pal('6a4a34', 'a88258', 'dcbc88', 'f6e2ba', 'fff6e0'), band='bread', roof=None, plate='BUN 1', back=('HONK IF YOU ARE A BUN', 24, 8)),
         'cherry': dict(shape='bubble', low=pal('3a0a10', '701420', 'a82430', 'd8483e', 'f49078'), high=pal('6a5a4c', 'a8967a', 'd8caa8', 'f2e8cc', 'fffaea'), band='dots', roof=None, plate='OLA 7', back=('PLEASE OVERTAKE', 17, 8)),
         'plum': dict(shape='oldie', low=pal('1e1030', '38204e', '5a3a74', '8860a0', 'c09ccc'), high=pal('120c1c', '22182e', '362842', '56466a', '86789a'), band='line', roof=None, plate='MUM 4', back=('MY OTHER CAR IS A BUS', 16, 7))}


def shape(kind):
    return SHAPES[KINDS[kind].get('shape', 'mini')]


def trim(s, holes, h):
    """Rubber around each window, and a thin bright line on its lower edge."""
    import cv2
    k = getattr(s, 'k', 1)
    for q in holes:
        out = cv2.dilate(q.astype(np.uint8), np.ones((3 * k + (k > 1), 3 * k + (k > 1)), np.uint8)) > 0
        ring = out & ~q & s.a
        s.c[ring], s.rough[ring] = pal('10121a')[0], .5
        low = ring & (s.y > h - 1) & (s.y < h + 2)
        s.c[low], s.rough[low] = CHROME[3], .2


def body(kind='mini', hatch=True, seed=1, fine=1):
    """A car from the side, driving to the right. The holes in it are the windows: whoever sits inside shows. hatch=False: the back is open."""
    if KINDS[kind].get('shape', 'mini') != 'mini':
        return other(kind, seed, fine)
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
    s.tone(np.clip(.70 - .010 * y + (s.blotch(20, 4) - .5) * .12 - .12 * (y < 9), 0, 1), c['high'], .35, y < top)
    s.tone(np.clip(.7 - .25 * (y > top), 0, 1), CHROME, .3, (abs(y - top) < 1.6) & shell)          # a chrome line under the windows
    if kind == 'police':
        band = shell & (y > 63) & (y < 83) & (x > 6) & (x < 249)
        sq = ((x // 10 + (y - 63) // 10) % 2 == 0)
        s.tone(np.clip(.7 + (s.blotch(9, 3) - .5) * .3, 0, 1), c['high'], .3, band)
        s.tone(np.clip(.6 + (s.blotch(9, 3) - .5) * .3, 0, 1), c['low'], .3, band & sq & ((x < 74) | (x > 184)))
        q = letters(s, 'POLICE', 129, 73, 24)
        s.c[q & band], s.up[q & band] = c['low'][0], 0
    else:                                                          # a very careful driving school
        for i, (q, z) in enumerate((('SLOW & STEADY', 15), ('LESSONS', 12))):
            q = letters(s, q, 128, 73 + i * 11, z) & shell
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
    hy = 62 if kind == 'mini' else 66
    for hx in (92, 172):                                           # handles
        q = (abs(x - hx) < 5.5) & (abs(y - hy) < 1.6)
        s.c[q], s.rough[q] = CHROME[3 if kind == 'mini' else 2], .2
        s.c[(abs(x - hx) < 5.5) & (abs(y - hy - 2) < .8)] *= .5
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
    trim(s, (back, front), 48)
    if kind == 'mini':                                             # small things: a cap for the petrol, a light on the wing, a magnet, a phone number
        cap = np.hypot(x - 20, y - 74)
        s.c[(abs(cap - 5) < .7) & shell] *= .5
        s.c[(np.hypot(x - 20, y - 74) < 1.2)] = CHROME[4]
        lamp = (abs(x - 197) < 3.4) & (abs(y - 62) < 1.6)
        s.c[lamp], s.glow[lamp] = AMBER, .35
        if fine > 1:
            s.c[letters(s, 'CALL 20 20 20', 128, 91, 6.5) & shell] = pal('d4c6a4')[0]
        for px, py, L in ((60, 84, 9), (166, 84, 7), (228, 88, 6)):      # it has met a wall or two
            q = shell & (abs(y - py - .22 * np.sin((x - px) * .9)) < .55) & (abs(x - px) < L)
            s.c[q] = c['low'][4]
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


def other(kind, seed=1, fine=1):
    """Every car that is not the little one."""
    q, c = shape(kind), KINDS[kind]
    w, h, sill, low = q['w'], q['h'], q['sill'], q['low']
    s = Fine(w, h, seed, fine) if fine > 1 else Skin(w, h, seed)
    x, y = s.x, s.y
    shell = poly(s, q['shell'], 3)
    holes = [poly(s, p, 2) & (y < sill) for p in (q['rear'], q['front'], *q.get('more', ()))]
    d = swell(s, shell & (y >= sill - 3), 13)
    swell(s, shell & (y < sill), 7, .8)
    zx, zy = q['screen'][1]
    top = sill + np.clip((x - zx) / (q['nose'] - zx), 0, 1) * 6
    v = .60 - .0042 * (y - sill) * 55 / (low - sill) + (s.blotch(40, seed) - .5) * .12 + (s.blotch(5, seed + 2) - .5) * .07 + .22 * (d < .16) * (y < sill + 12) - .16 * (d < .10) * (y > low - 22)
    v += .24 * (abs(y - sill - 9 - .02 * x) < .8) - .20 * (abs(y - sill - 11 - .02 * x) < .8)
    v += .10 * (np.clip(np.sin((x + y * .55) / 34) - .72, 0, 1) > 0) * (y > sill + 12) * (y < low - 14)
    s.tone(np.clip(v, 0, 1), c['low'], .35)
    s.tone(np.clip(.70 - .010 * y * 48 / sill + (s.blotch(20, 4) - .5) * .12 + .2 * (y < 9), 0, 1), c['high'], .35, y < top)
    s.tone(np.clip(.7 - .25 * (y > top), 0, 1), CHROME, .3, (abs(y - top) < 1.6) & shell)
    mid, b, word = (sill + low) / 2 + 1, c.get('band'), c.get('word', 'POLICE')
    say = lambda t, X, Y, size, ink: s.c.__setitem__(letters(s, t, X, Y, size) & shell, pal(ink)[0])
    if b == 'check':                                               # two rows of squares, a word on the door
        band = shell & (abs(y - mid + 7) < 7)
        sq = ((x // 7 + (y - mid) // 7) % 2 == 0)
        s.tone(np.clip(.6 + (s.blotch(9, 3) - .5) * .3, 0, 1), NAVY, .3, band & sq)
        plain = shell & (abs(x - w * .55) < 47) & (abs(y - mid + 1) < 13)
        s.tone(np.clip(.6 + (s.blotch(9, 3) - .5) * .3, 0, 1), NAVY, .3, plain)
        say(word, w * .55, mid - 1, 22, 'f6faf8')
        say('AT 20 WE GET YOU', w * .55, mid + 9, 6, 'c3cbd0') if fine > 1 else None
    elif b == 'blocks':                                            # big blocks, blue and yellow
        band = shell & (y > sill + 12) & (y < sill + 42)
        sq = ((x // 24 + (y - sill - 12) // 15) % 2 == 0)
        s.tone(np.clip(.62 + (s.blotch(9, 3) - .5) * .3, 0, 1), NAVY, .3, band & sq)
        s.tone(np.clip(.66 + (s.blotch(9, 5) - .5) * .3, 0, 1), pal('8a7a0c', 'c0b01c', 'e0d63c', 'f4f07a'), .3, band & ~sq)
        say(word, w * .505, sill + 58, 25, '1f3468')
        bars = np.logical_or.reduce(holes[2:] + holes[:1]) & ((x % 10 < 1.5) | (abs(y - 44) < .8))
    elif b == 'line':
        band = shell & (abs(y - mid + 9) < 2.6)
        s.tone(np.clip(.8 + (s.blotch(9, 3) - .5) * .3, 0, 1), WHITE, .3, band)
        if c.get('word'):
            say(word, w * .50, mid + 5, 17, 'f6faf8')
    elif b == 'doors':                                             # black, with white doors and a big star
        a0, a1 = q['front'][0][0] - 3, q['seams'][1]
        door = shell & (x > a0) & (x < a1) & (y > sill + 2) & (y < low - 6)
        s.tone(np.clip(.68 - .003 * (y - sill) + (s.blotch(9, 3) - .5) * .2, 0, 1), WHITE, .3, door)
        X, Y = (a0 + a1) / 2 - 2, mid - 4
        an, R = np.arctan2(y - Y, x - X), np.hypot(x - X, y - Y)
        star = R < 9.5 + 4.5 * np.cos(5 * an + math.pi / 2)
        s.tone(np.clip(.8 - (y - Y + 12) / 40, 0, 1), BRASS, .3, star & door)
        say('CHIEF', X, mid + 16, 10, '14161e')
        board = (abs(y - low + 7) < 2.4) & (x > 78) & (x < 196)       # you step on it to get in
        s.tone(np.clip(.85 - (y - low + 9) / 8, 0, 1), CHROME, .3, board)
    elif b == 'taxi':
        band = shell & (abs(y - mid + 9) < 4)
        s.c[band & ((x // 4 + (y - mid + 13) // 4) % 2 == 0)] = pal('14141c')[0]
        say('TAXI', w * .56, mid + 6, 20, '14141c')
    elif b == 'bread':
        say('WARM', w * .37, sill + 20, 24, '7a3418'), say('BREAD', w * .37, sill + 42, 24, '7a3418')
        for i in range(3):                                          # a loaf
            X, Y = w * .60 + i * 11, sill + 34
            loaf = ((x - X) / 9) ** 2 + ((y - Y) / 11) ** 2 < 1
            s.tone(np.clip(.85 - (y - Y + 11) / 26, 0, 1), pal('7a3e14', 'b06a24', 'd8983e', 'f2c672'), .3, loaf & shell)
            s.c[loaf & shell & (abs(x - X - (y - Y) * .4) < 1)] = pal('fbe3a8')[0]
        s.c[shell & (y > sill + 4) & (y < sill + 8) & (x % 12 < 6)] = pal('b8402e')[0]
    elif b == 'dots':
        X, Y = (x + 9 * ((y - sill) // 13 % 2)) % 18 - 9, (y - sill) % 13 - 6.5
        s.c[(X * X + Y * Y < 9) & shell & (y > sill + 6) & (y < low - 14) & (x > 16) & (x < w - 18)] = c['high'][3]
    seam = np.zeros_like(shell)
    for i, X in enumerate(q['seams']):
        seam |= shell & (y > top + 1) & (y < low - 5) & (abs(x - X + (y - sill) * .10 * (i == 1)) < .8)
    seam |= shell & (y < top) & (abs(x - q['seams'][0]) < .8)
    s.c[seam], s.up[seam] = s.c[seam] * .45, 0
    for hx in (q['seams'][0] - (14 if b != 'bread' else 84), q['seams'][1] - 14 if q['seams'][1] - q['seams'][0] > 70 else q['seams'][0] + 12):
        g = (abs(x - hx) < 5.5) & (abs(y - sill - 17) < 1.6)
        s.c[g & shell], s.rough[g] = CHROME[3], .2
        s.c[(abs(x - hx) < 5.5) & (abs(y - sill - 19) < .8) & shell] *= .5
    if q['h'] > 150:                                               # the rail of the sliding door
        s.c[shell & (abs(y - sill - 6) < 1) & (x > 20) & (x < 108)] *= .55
    cap = np.hypot(x - q['tail'] - 20, y - sill - 24)
    s.c[(abs(cap - 5) < .7) & shell] *= .5
    under = shell & (y > low - 10)
    s.tone(np.clip(.5 - (y - low + 10) * .05 + .3 * (y < low - 8), 0, 1), CHROME, .4, under & ((x < 28) | (x > w - 30)))
    s.c[under & (x >= 28) & (x <= w - 30)] *= .55
    dirt = shell & (y > low - 21) & (s.blotch(7, 9) * .6 + s.blotch(3, 8) * .4 > .92 - (y - low + 21) / 60)
    s.c[dirt] = s.c[dirt] * .6 + pal('5a4636')[0] * .25
    s.rough[:] = .26
    ly = sill + (low - sill) * .38
    for g, cols, k in (((x > q['nose'] - 7) & (abs(y - ly) < 7), 'fff2c8', 1.6), ((x < q['tail'] + 6) & (abs(y - ly) < 8), 'd8281e', .8), ((abs(x - zx - 14) < 3.2) & (abs(y - sill - 15) < 1.6), 'ff9a1e', .35)):
        g &= shell
        s.c[g], s.glow[g], s.rough[g] = pal(cols)[0], k, .2
    s.a = shell & ~np.logical_or.reduce(holes)
    trim(s, holes, sill)
    if b == 'blocks':                                              # nobody gets out of the back of this one
        s.a |= bars
        s.c[bars], s.glow[bars] = pal('2a2e38')[0], 0
    k = (x + y * .9) % 64
    streak = np.logical_or.reduce(holes) & (k < 5) & (x % 2 == 0) & (y % 2 == 0)
    s.a |= streak
    s.c[streak], s.rough[streak], s.glow[streak] = pal('b8a0b0')[0], .1, .10
    for wx in q['wheels']:
        r = np.hypot(x - wx, y - (h - q['r']))
        s.a &= ~(r < q['r'] + 3)
        lip = s.a & (r < q['r'] + 6)
        s.c[lip] = s.c[lip] * .55 if b != 'doors' else CHROME[2]
    return s


def hatch():
    """The back door of the car, seen from the side: it hangs from the roof."""
    s = Skin(9, 46, 3)
    s.tone(np.clip(.6 - s.y / 90, 0, 1), KINDS['mini']['high'], .3)
    s.tone(np.clip(.7 - s.y / 80, 0, 1), GLASS, .3, (s.y > 7) & (s.y < 36) & (s.x < 6))
    return s


def wheel(spokes=5, r=ROUND, cap=None):
    """cap: the color of a full metal cap."""
    s = Skin(2 * r, 2 * r, 4)
    x, y = s.x - r + .5, s.y - r + .5
    R, an = np.hypot(x, y), np.degrees(np.arctan2(y, x)) % 360
    s.tone(np.clip(.5 - .3 * (R > r - 2) + .25 * (abs(R - r + 5) < .8) + (an % 12 < 5) * .2 * (R > r - 3), 0, 1), TYRE, .3)
    hub = R < r - 7
    s.tone(np.clip(.72 - y / 40 - .5 * ((abs(an % (360 / spokes) - 180 / spokes) * R < 110) & (R > 5) & (R < r - 9)), 0, 1), CHROME, .3, hub)
    s.rough[hub] = .2
    if cap is not None:                                            # an old wheel: a painted ring, a shining cap
        s.tone(np.clip(.75 - y / 40, 0, 1), cap, .3, hub)
        s.tone(np.clip(.8 - y / 24, 0, 1), CHROME, .3, R < r * .30)
        s.c[(abs(R - r * .46) < .8)] *= .5
    s.c[R < 1.6] = CHROME[1]
    s.a = R < r
    return s


def nose(kind='mini', tail=False, seed=2):
    """The front of a car (or its back), up to the bonnet: lamps with glass in them, a grille, a badge, a bumper, a number plate that says something."""
    q, c = shape(kind), KINDS[kind]
    w, h, lamp, grill = q['face']
    s = Fine(w, h, seed, 2)
    x, y, r = abs(s.x - w / 2), s.y, w / 2
    m = poly(s, [(5, 8), (15, 1), (w - 15, 1), (w - 5, 8), (w - 1, h * .5), (w - 2, h - 6), (w - 7, h - 1), (7, h - 1), (2, h - 6), (1, h * .5)], 2)
    d = swell(s, m, 12)
    say = lambda t, X, Y, size, ink: s.c.__setitem__(letters(s, t, X, Y, size) & m, pal(ink)[0])
    v = .60 - y * .22 / h + .2 * (d < .2) * (y < 12) + (s.blotch(20, 3) - .5) * .10 + (s.blotch(5, 4) - .5) * .06
    v += .20 * (abs(y - 5 - x * .03) < .5) - .26 * (abs(y - 6.2 - x * .03) < .7)                  # where the bonnet closes
    s.tone(np.clip(v, 0, 1), c['low'], .35)
    s.rough[:] = .26
    ly, bump = h * .44, h - 16
    if c.get('band') == 'check' or kind == 'police':
        band = m & (y > 5) & (y < 14.5)
        s.tone(np.clip(.7 + (s.blotch(9, 3) - .5) * .3, 0, 1), WHITE, .3, band)
        s.c[band & ((s.x // 5 + (y - 5) // 4.75) % 2 == 0) & (x > 25)] = NAVY[1]
        say('POLICE', w / 2, 9.7, 10, '132044')
    elif c.get('band') == 'blocks':
        band = m & (y > h - 32) & (y < h - 17)
        s.tone(np.clip(.7 + (s.blotch(9, 3) - .5) * .3, 0, 1), pal('8a7a0c', 'c0b01c', 'e0d63c', 'f4f07a'), .3, band)
        s.c[band & ((s.x + (y if True else 0)) // 9 % 2 == 0)] = NAVY[1]
        say('POLICE', w / 2, 12, 15, '1f3468')
    elif c.get('band') == 'taxi':
        band = m & (y > 9) & (y < 15)
        s.c[band & ((s.x // 3 + (y - 9) // 3) % 2 == 0)] = pal('14141c')[0]
    elif c.get('band') == 'bread':
        say('BREAD', w / 2, 13 if not tail else 11, 17 if not tail else 14, '7a3418')
    if tail:
        lid = (abs(x - r * .92) < .6) & (y < h * .7) | (abs(y - h * .62) < .6) & (x < r * .92)
        s.c[lid & m] *= .5
        lamps = m & (abs(x - r * .84) < 5.2) & (abs(y - ly) < 9)
        s.c[lamps], s.glow[lamps] = pal('8a1210')[0], .15
        hot = lamps & (abs(y - ly - 4) < 4) & (abs(x - r * .84) < 4.2)
        s.c[hot], s.glow[hot] = pal('f0382a')[0], .75
        s.c[lamps & (y < ly - 4)] = AMBER * .7
        g = (x < 9) & (abs(y - h * .52) < 1.4)
        s.c[g] = CHROME[3]
        slogan, sy, size = c.get('back', ('', 9, 9))
        say(slogan, w / 2, sy, size, '14141c' if c.get('band') == 'taxi' else '7a3418' if c.get('band') == 'bread' else 'f4ecd8')
    else:
        X, Y, W_ = s.x - w / 2, y - ly, r * (.50 if lamp != 'square' else .56)
        if grill == 'slats':                                       # a wide chrome mouth
            f = (abs(X) / W_) ** 4 + (abs(Y - 1) / 9.5) ** 4
            s.tone(np.clip(.85 - (Y + 9) / 24, 0, 1), CHROME, .3, f < 1)
            i = f < .70
            s.tone(np.clip(.05 + .85 * ((Y + 20) % 3.4 < 1.3) - abs(X) / 90, 0, 1), CHROME, .3, i)
            s.c[i & (abs(X) < .7)] = CHROME[3]
        elif grill == 'mesh':
            f = (abs(X) < W_) & (abs(Y) < 7.5)
            s.tone(np.clip(.8 - (Y + 8) / 22, 0, 1), CHROME, .3, f)
            i = (abs(X) < W_ - 1.6) & (abs(Y) < 6)
            s.tone(np.clip(.02 + .55 * (((X + Y) % 3.4 < .8) | ((X - Y) % 3.4 < .8)), 0, 1), CHROME, .3, i)
        elif grill == 'oval':
            f = (X / (W_ * .9)) ** 2 + ((Y - 2) / 10) ** 2
            s.tone(np.clip(.8 - (Y + 9) / 24, 0, 1), CHROME, .3, f < 1)
            s.tone(np.clip(.04 + .5 * ((X + 60) % 4 < 1.2), 0, 1), CHROME, .3, f < .78)
        elif grill == 'bars':                                      # tall and serious
            i = (abs(X) < 13 - .10 * Y) & (y > 7) & (y < bump - 1)
            s.tone(np.clip(.9 - (y - 7) / 60, 0, 1), CHROME, .3, i)
            j = (abs(X) < 11 - .10 * Y) & (y > 9.5) & (y < bump - 3)
            s.tone(np.clip(.02 + .80 * ((X + 60) % 3.2 < 1.1), 0, 1), CHROME, .3, j)
        else:                                                      # no grille, only a thin chrome bar with the badge in it
            i = (abs(y - h * .30 - .012 * abs(X)) < 1.1) & (abs(X) < 17)
            s.tone(np.clip(.9 - (y - h * .30) / 3, 0, 1), CHROME, .3, i)
            s.c[(abs(y - h * .30 - 2 - .012 * abs(X)) < .6) & (abs(X) < 17)] *= .5
            slot = (abs(X) < 12) & (abs(y - h * .60) < 3) & (y % 2 < 1)
            s.c[slot] = pal('0e1016')[0]
        R = np.hypot(X, y - (ly - 14 if grill in ('slats', 'mesh') else 10 if grill == 'oval' else 5 if grill == 'bars' else h * .30))
        if c.get('band') not in ('taxi', 'bread', 'check', 'blocks') and kind != 'police':
            s.tone(np.clip(.9 - (Y + 20) / 30, 0, 1), BRASS, .3, R < 4.6)      # the badge
            s.c[R < 3.1] = c['low'][1]
            s.c[(R < 3.1) & (abs(X) < .8)] = pal('fff4d8')[0]
        big, lx = {'round': (9.2, .74), 'square': (9., .78), 'pods': (8.4, .62), 'big': (10.5, .74)}[lamp]
        LX, LY = x - r * lx, y - (ly if lamp != 'pods' else h * .34)
        R = np.hypot(LX, LY) if lamp != 'square' else np.maximum(abs(LX) * .92, abs(LY) * 1.18)
        s.c[m & (R >= big) & (R < big + 1.1)] *= .45                # its shadow in the metal
        s.tone(np.clip(.95 - (LY + big) / (big * 2.3), 0, 1), CHROME, .3, R < big)
        glass = R < big - 1.9
        g = np.clip(1.0 - np.hypot(LX, LY + 1) / big * .72 + .13 * ((LX + 40) % 2.6 < .9) - .13 * (abs(LY - 3.2) < .5), 0, 1)      # ribs in the glass, a bulb behind it
        s.tone(g, pal('6e5236', '9a7648', 'c89c5e', 'eac88a', 'fff0cc'), .25, glass)
        s.glow = np.where(glass, .10 + .42 * g ** 3, s.glow)
        o = m & (abs(x - r * lx - (0 if lamp != 'pods' else 6)) < 6) & (abs(y - (ly + big + 4.4 if lamp != 'pods' else h * .62)) < 1.9)      # the orange ones
        s.c[o], s.glow[o] = AMBER * .85, .25
    f = m & (y > bump) & (y < bump + 9)
    s.tone(np.clip(.95 - (y - bump) / 10, 0, 1), CHROME, .3, f)
    s.c[f & (abs(y - bump - 6) < .6)] *= .5
    for ox in (r * .56,):                                           # two chrome fists on the bumper
        o = m & (abs(x - ox) < 2.4) & (y > bump - 2) & (y < bump + 10)
        s.tone(np.clip(.95 - abs(x - ox - .8) / 3, 0, 1), CHROME, .3, o)
    num = (x < 20) & (y > bump - 1) & (y < bump + 10)
    s.c[num] = pal('eac84a' if tail else 'e4ddc8')[0] * (.94 if tail else .9)
    s.c[num & ((x > 19) | (y < bump) | (y > bump + 9))] = pal('14141c')[0]
    say(c.get('plate', 'SL0W 20'), w / 2, bump + 4.6, 9, '14121a')
    low = m & (y > h - 6)
    s.c[low] *= .4
    s.c[low & (x < r * .5) & (s.y % 2 < 1)] *= .4
    dirt = m & (y > h * .6) & (s.blotch(6, 9) * .6 + s.blotch(3, 8) * .4 > .96 - (y - h * .6) / 90)
    s.c[dirt] = s.c[dirt] * .7 + pal('5a4636')[0] * .2
    s.a = m
    return s


# ---------- what you see when it drives towards you ----------
CREAM = pal('4a4238', '7a6e5c', 'a89a80', 'cdbf9f', 'eadfc2')
SEATS = {'mini': CREAM, 'taxi': pal('1a1420', '34283a', '54445a', '78667a', '9c8c9c'), 'cherry': pal('4a3a30', '8a705a', 'c4a888', 'e6d2b4', 'f8ecd8')}


def bonnet(kind):
    q, c = shape(kind), KINDS[kind]
    w, L = q['face'][0] - 6, round(math.hypot(q['nose'] - q['screen'][1][0], q['h'] - q['sill'] - (q['h'] - q['low'] - 6) - q['face'][1]) + 1)
    s = Fine(w, L, 6, 2)
    x, u = abs(s.x - w / 2), s.y / L                                # u: 0 at the glass, 1 at the nose
    v = .40 + .12 * u + (s.blotch(16, 5) - .5) * .16 + .14 * np.exp(-((x - w * .20) / 5) ** 2) - .10 * (x > w * .42)      # the sky lies on it in two long strokes
    v += .22 * (abs(x - w * .30 - 4 * u) < .5) - .22 * (abs(x - w * .30 - 1.2 - 4 * u) < .6)      # creases
    s.tone(np.clip(v, 0, 1), c['low'], .35)
    s.rough[:] = .42
    seam = abs(x - w * .44) < .6
    s.c[seam] *= .45
    vents = (abs(s.y - L * .20) < 2.6) & (abs(x - w * .16) < 7)
    s.c[vents & (s.y % 1.8 < .9)] = pal('0e1016')[0]
    top = s.y < 3.4                                                 # the gap below the glass
    s.c[top] = pal('101218')[0]
    s.c[top & (s.x % 3 < 1)] = pal('22252f')[0]
    jets = (abs(x - w * .22) < 1) & (abs(s.y - 5.4) < .8)
    s.c[jets] = CHROME[4]
    if kind in ('patrol', 'police', 'wagon'):
        s.c[letters(s, 'POLICE', w / 2, L * .62, 17)] = (NAVY if kind != 'police' else WHITE)[1 if kind != 'police' else 3]
    if kind in ('chiefs', 'plum'):                                  # a hinge down the middle
        s.tone(np.clip(.85 - abs(s.x - w / 2) / 3, 0, 1), CHROME, .3, x < 1.2)
    if kind == 'mini':
        t = Fine(w, L, 1, 2)
        X, Y = (s.x - w * .74) * .97 + (s.y - L * .62) * .22, (s.y - L * .62) * .97 - (s.x - w * .74) * .22
        plate_ = (abs(X) < 6.5) & (abs(Y) < 7)                      # an L stuck on a little crooked
        s.c[plate_], s.rough[plate_] = pal('e8e2d2')[0], .6
        s.c[(abs(X + 1.6) < 1.5) & (abs(Y) < 5) | (abs(X - .4) < 3.5) & (abs(Y - 3.5) < 1.5)] = pal('c80a14')[0]
        for lx, ly, a in ((w * .2, L * .3, .4), (w * .33, L * .8, 1.9), (w * .62, L * .16, 2.6)):      # leaves
            X, Y = (s.x - lx) * math.cos(a) + (s.y - ly) * math.sin(a), -(s.x - lx) * math.sin(a) + (s.y - ly) * math.cos(a)
            leaf = (abs(Y) < 1.9 * (1 - (X / 3.6) ** 2)) & (abs(X) < 3.6) | (abs(Y) < .4) & (X > 3) & (X < 5)
            s.c[leaf] = pal('c0762a')[0] if a < 2 else pal('9a3a1c')[0]
            s.c[leaf & (Y > .5)] *= .8
            s.c[leaf & (abs(Y) < .26)] = pal('6a3410')[0]
    return s


def screen(kind):
    """The glass in front with its rubber, two wipers, a strip against the sun and what people stick on it."""
    q, c = shape(kind), KINDS[kind]
    (x0, y0), (x1, y1) = q['screen']
    w, h = N(1.12 * q['face'][0] / 104), round(math.hypot(x1 - x0, y1 - y0)) + 3
    s = Fine(w, h, 3, 2)
    x, y = s.x, s.y
    e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y))
    corner = np.hypot(np.maximum(9 - np.minimum(x, w - x), 0), np.maximum(9 - np.minimum(y, h - y), 0))
    e = np.where(corner > 0, np.minimum(e, 9 - corner), e)
    s.a = e < 4.6
    s.tone(np.clip(.7 - y / h * .25 + (s.blotch(9, 4) - .5) * .1, 0, 1), c['high'], .3, e < 3.4)
    s.rough[:] = .3
    rubber = (e >= 2.6) & (e < 4.6)
    s.c[rubber] = pal('0e1016')[0]
    s.c[(abs(e - 3.3) < .35)] = CHROME[3]
    strip = (y > 3) & (y < 9) & (e >= 4.2)
    s.a |= strip
    s.tone(np.clip(.36 - y / 60, 0, 1), GLASS if kind != 'mini' else pal('0c2a28', '123e3a', '1c5650', '2c746c'), .3, strip)
    word = {'mini': 'SLOW & STEADY', 'taxi': 'NO GETAWAYS', 'bakery': 'STILL WARM', 'cherry': 'OLA', 'plum': 'BE NICE'}.get(kind, 'POLICE')
    t = letters(s, word, w / 2, 6.3, 6.6) & strip
    s.c[t] = pal('d8d0bc')[0]
    for X in (w * .30, w * .70):                                    # wipers, lying down
        d = abs((y - (h - 5)) + (x - X) * .16)
        wip = (d < .8) & (x > X - 17) & (x < X + 15)
        s.a |= wip
        s.c[wip], s.rough[wip] = pal('0a0b10')[0], .5
        s.c[(np.hypot(x - X - 14, y - h + 6.8) < 1.6)] = CHROME[2]
    disc = np.hypot(x - 10.5, y - h + 12) < 4                         # paid until next year
    s.a |= disc
    s.c[disc] = pal('d8d0b8')[0]
    s.c[disc & (np.hypot(x - 10.5, y - h + 12) < 2.6)] = pal('3a6a8a')[0]
    if kind == 'mini':                                              # a note from the last time
        n = (abs(x - w + 17) < 6) & (abs(y - h + 13) < 4.5)
        s.a |= n
        s.c[n] = pal('f0d84a')[0]
        s.c[n & (abs(y - h + 13) % 2.6 < .8) & (abs(x - w + 17) < 4.4)] = pal('6a5a10')[0]
    k = (x + y * .8)                                                # light that slides over the glass, away from the faces
    shiny = ((abs(k - 16) < 1.6) | (abs(k - 22) < .7)) & (y > 12) & (y < h - 14) & (e > 5)
    s.a |= shiny & (s.X % 2 == 0) & (s.Y % 2 == 0)
    s.c[shiny], s.glow[shiny] = pal('c8b0bc')[0], .12
    return s


def row(kind, back=False):
    """Two seats and their headrests, or the bench behind them."""
    c = SEATS.get(kind, pal('0e1018', '1c202c', '2e3444', '464e62', '667086'))
    w, h = 92, 44
    s = Fine(w, h, 7, 2)
    s.a[:] = False
    v = .42 + (s.blotch(5, 3) - .5) * .3
    for X in ((w * .26, w * .74) if not back else (w / 2,)):
        half = 17 if not back else 41
        x = abs(s.x - X)
        rest, seat = (x < 8.5) & (s.y < 11), (x < half - np.clip(17 - s.y, 0, 9) * .5) & (s.y > 13)
        post = (abs(x - 4) < .8) & (s.y >= 10) & (s.y <= 14)
        if back:
            rest = post = np.zeros_like(seat)
        q = rest | seat
        s.a |= q | post
        s.tone(np.clip(v + .2 * (1 - x / half) - .22 * (((s.x - X + 100) % 6) < 1) * seat + .25 * (s.y < 2.5) * rest + .25 * (abs(s.y - 14.5) < 1.2) * seat, 0, 1), c, .35, q)
        s.c[post] = CHROME[3]
    return s


def view_back(kind):
    """The rear window from inside: the evening behind you."""
    w, h = 88, 34
    s = Fine(w, h, 8, 2)
    e = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y))
    s.tone(np.clip(.42 + (s.blotch(9, 3) - .5) * .2, 0, 1), pal('0c0e16', '181c28', '282e3e', '3c4458'), .3)
    glass = e > 5
    s.tone(np.clip(s.y / h * 1.1, 0, 1), pal('8a4a5e', 'b86a62', 'd89068', 'eab078'), .4, glass)
    s.glow = np.where(glass, .24, 0.)
    roofs_ = glass & (s.y > h * .62 - 5 * (np.sin(s.x * .35) > .2) - 3 * (np.sin(s.x * .8 + 1) > .4))
    s.c[roofs_], s.glow[roofs_] = pal('4a3048')[0], .10
    wires = glass & (s.y % 4 < .5)
    s.c[wires] *= .78
    return s


def inside_top(kind):
    """What lies on the dashboard, and the dark behind it."""
    q = shape(kind)
    w, L = 90, round(q['screen'][1][0] - q['back'][1][0] - 6)
    s = Fine(w, L, 9, 2)
    s.tone(np.clip(.25 + (s.blotch(7, 3) - .5) * .3, 0, 1), pal('07080c', '0e1018', '181b26'), .4)
    pad = s.y < 22
    c = pal('0c2422', '16403c', '225a54', '347a70') if kind == 'mini' else pal('0c0e14', '181b24', '262b38', '384050')
    s.tone(np.clip(.55 - s.y / 60 + (s.blotch(4, 3) - .5) * .4, 0, 1), c, .4, pad)
    s.rough[:] = .85
    return s


def things(kind):
    """The things that stand on the dashboard, behind the glass."""
    w, h = 90, 17
    s = Fine(w, h, 5, 2)
    s.a[:] = False
    x, y = s.x, s.y
    def put(m, v, colors):
        s.a |= m
        s.tone(np.clip(v, 0, 1), colors, .3, m)
    hood = ((x - w * .25) / 14) ** 2 + ((y - h) / 5.5) ** 2 < 1          # the hood over the dials
    put(hood, .8 - (y - 9) / 12, pal('0a0c12', '181b24', '2c3240', '464e60'))
    put(y > h - 3, .7 - (y - h + 3) / 6, pal('0c2422', '16403c', '225a54', '347a70') if kind == 'mini' else pal('0c0e14', '181b24', '262b38', '384050'))
    if kind == 'mini':
        cup = (abs(x - 45) < 3.4 - (y - 7) * .10) & (y > 7) & (y < h - 2)
        put(cup, .85 - abs(x - 44) / 6, pal('8a7a6a', 'c4b8a4', 'eae2d0', 'fffaf0'))
        s.c[cup & (abs(y - 11) < 1.2)] = pal('b8402e')[0]
        box = (abs(x - 57) < 5.5) & (y > 9) & (y < h - 2)
        put(box, .7 - (y - 9) / 12, pal('5a7a94', '8aaac0', 'b8d0dc', 'dcecf0'))
        put((abs(x - 57 - np.sin(y) * 1.2) < 2.4 - (9 - y) * .3) & (y > 6) & (y < 9.5), .9, pal('c8c8c8', 'f4f4f0'))      # it has been needed a lot
        pile = (abs(x - 73) < 8 + (y % 2 < 1)) & (y > 8) & (y < h - 2)
        put(pile, .85 - .5 * (y % 2 < .8), pal('8a7e6a', 'c4b89c', 'e8dec4', 'fff8e4'))
        s.c[pile & (y < 9.6) & (abs(x - 73) < 5)] = pal('c8281e')[0]
    elif kind in ('police', 'patrol', 'wagon', 'beat', 'chiefs'):
        box = (abs(x - 62) < 10) & (y > 8) & (y < h - 2)
        put(box, .8 - (y - 8) / 14, pal('b86a80', 'e094a4', 'f4bcc4', 'ffe0e0'))
        for X in (55, 62, 69):                                      # six of them, two are gone
            R = np.hypot((x - X) / 1.15, (y - 7.4) * 1.1)
            put((R < 3) & (R > 1), .8 - (y - 5) / 6, pal('8a4a1c', 'c4783a', 'e8a868', 'f8d0a0'))
        put((abs(x - 45) < 3) & (y > 7) & (y < h - 2), .8 - abs(x - 44) / 6, pal('5a5048', 'a89c8c', 'e0d8c8', 'fffaf0'))
    else:
        put((abs(x - 62) < 7) & (y > 9) & (y < h - 2), .7 - (y - 9) / 12, pal('7a5a34', 'b08850', 'd8b47c', 'f0d8a8'))
    return s


def charm(kind):
    """The mirror in the middle, and what swings from it."""
    s = Fine(26, 34, 4, 2)
    s.a[:] = False
    x, y = s.x - 13, s.y
    glass = (abs(x) / 11.5) ** 4 + ((y - 4.5) / 4.2) ** 4 < 1
    s.a |= glass
    s.tone(np.clip(.65 - y / 14, 0, 1), pal('0a0c12', '1c202c', '343a4a', '5a6276'), .3, glass)
    line = (abs(x) < .45) & (y > 8) & (y < 18)
    s.a |= line
    s.c[line] = pal('c8281e')[0]
    if kind == 'mini':                                              # one of the masks. Nobody in this car has seen it yet
        x, y = x * 1.5, (y - 17) * 1.5 + 17
        f = (x / 6.4) ** 2 + ((y - 25) / 8.2) ** 2 < 1
        s.a |= f
        s.tone(np.clip(.92 - (y - 17) / 34 - abs(x - 1.4) / 26, 0, 1), pal('a89a90', 'd4c8bc', 'f2eae0', 'fffaf4'), .3, f)
        s.c[f & (np.hypot((abs(x) - 2.5) / 1.1, (y - 23.4) / 1.7) < 1)] = pal('14121a')[0]
        s.c[f & (np.hypot(abs(x) - 4.1, y - 27) < 1.2)] = pal('e06a6a')[0]
        s.c[f & (abs(y - 28.4 + (x / 2.6) ** 2 * .9) < .5) & (abs(x) < 2.6)] = pal('b02a30')[0]
    else:                                                           # a little tree that smells of pine
        f = (abs(x) < ((y - 17) % 5) * 1.0 + 1.3) & (y > 17) & (y < 31)
        s.a |= f
        s.tone(np.clip(.8 - (y - 17) / 26, 0, 1), pal('123a1c', '1e5c2c', '34843e', '5cae58'), .3, f)
    return s


def brow(kind):
    """The front edge of the roof."""
    c = KINDS[kind]
    s = Fine(N(1.10 * shape(kind)['face'][0] / 104), 9, 3, 2)
    s.tone(np.clip(.82 - s.y / 12 + (s.blotch(8, 3) - .5) * .12, 0, 1), c['high'], .3)
    s.c[abs(s.y - 5.5) < .6] *= .55
    s.a = ~((np.minimum(s.x, s.w / 2 - s.x) < 4 - s.y * .8) & (s.y < 5))
    return s


def ear(kind, front=False):
    """The mirror on the door."""
    s = Fine(15 if front else 11, 10, 2, 2)
    w = s.w / 2
    x, y = s.x - w / 2, s.y - 5
    s.a = (abs(x) / (w / 2)) ** 3 + (abs(y) / 5) ** 3 < 1
    s.tone(np.clip(.85 - s.y / 12 + (s.blotch(4, 3) - .5) * .1, 0, 1), KINDS[kind]['low'], .3)
    s.c[(abs(y - 2.6) < .6)] = CHROME[3]
    s.rough[:] = .3
    return s


def learner(dim=1.):
    """The red L. dim: darker, for the side that looks into the sun."""
    w, h = 30, 32
    s = Skin(w, h, 2)
    s.tone(np.clip(.8 + (s.blotch(6, 3) - .5) * .3, 0, 1), pal('a8a498', 'd8d4c8', 'f6f2e8', 'ffffff'), .3)
    q = (s.x > 7) & (s.x < 14) & (s.y > 4) & (s.y < 27) | (s.x > 7) & (s.x < 24) & (s.y > 20) & (s.y < 27)
    s.c[q], s.glow[q] = pal('c80a14')[0], .12
    s.c[~q] *= .86
    s.c *= dim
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


def cone(on):
    """One blue light under a glass dome."""
    s = Fine(15, 13, 2, 2)
    x, y = abs(s.x - 7.5), s.y
    dome, foot = (x / 5.4) ** 2 + ((y - 9) / 8.6) ** 2 < 1, (y >= 9) & (x < 7)
    s.a = dome & (y < 9) | foot
    s.tone(np.clip(.8 - (y - 9) / 7, 0, 1), CHROME, .3, foot)
    d = dome & (y < 9)
    s.tone(np.clip((.85 if on else .3) - np.hypot(x - 1.5, y - 5) / 14, 0, 1), pal('10245a', '1e4ab8', '3a7cff', 'a8d0ff', 'f0f8ff'), .3, d)
    s.glow[d] = .95 if on else .12
    return s


def cab_sign():
    s = Fine(30, 12, 2, 2)
    s.a = poly(s, [(2, 11), (5, 1), (25, 1), (28, 11)], 1)
    s.tone(np.clip(.9 - s.y / 24, 0, 1), pal('d8a030', 'f6d060', 'fff0a8'), .3)
    s.glow[:] = .55
    q = letters(s, 'TAXI', 15, 6.4, 10)
    s.c[q], s.glow[q] = pal('1a1408')[0], 0
    return s


def about(o, x, z):
    """Moves the point a thing turns around: x, z in metres from its foot."""
    o.data.transform(Matrix.Translation((-x, 0, -z)))
    return o


class Car:
    """Everything that belongs to one car moves as one piece. put(x, y, z, turn, tip): turn is the way it drives (0: right), tip is how far its nose is down, about the front wheel."""
    WIDE = 1.24
    made = {}                                                     # the pictures are drawn once for each place

    def __init__(self, name, kind='mini', people=(), open=False, front=False):
        """open: its back can open. front: it will also be seen from the front."""
        q = self.q = shape(kind)
        look, W_, H_ = KINDS[kind], q['w'], q['h']
        self.name, self.kind, self.parts, self.people, self.roll, self.look = name, kind, {}, people, 0., look
        w = self.wide = self.WIDE * q['face'][0] / 104
        m = self.m = lambda i: (i - W_ / 2) * P
        up = lambda j: (H_ - j) * P
        mid = sum(x for x, _ in q.get('front', ((109, 0), (109, 0), (147, 0), (181, 0)))) / 4
        tall = up(q['sill']) - .84
        self.driver = (-.06, -.30, .04) if kind in ('mini', 'police') else (m(mid) - .17, -.30 * w / self.WIDE, .04 + tall)
        self.zmid = up(q['sill'] / 2)
        def cut(a, b, shut=True):                                  # only some rows of the car: the roof, the frame of the windows, everything below
            def draw():
                s = body(kind, shut, fine=2 if front and kind == 'mini' else 1)
                s.a &= (s.y >= a) & (s.y < b)
                return s
            draw.fine = front and kind == 'mini'
            return draw
        sill = q['sill']
        self.add('low', cut(sill - 1, H_), (0, -w / 2, 0), w)
        self.add('roof', cut(0, q['roof'][2] + 7), (0, -w / 2 + .06, 0), w - .12)
        for k, y in (('n', -w / 2), ('f', w / 2 - .06)):
            self.add(f'body{k}', cut(0, sill - 1), (0, y, 0), .06)
            if open:
                self.add(f'open{k}', cut(0, sill - 1, False), (0, y, 0), .06)
        if open:
            self.add('hatch', hatch, (m(47), -w / 2 + .03, 1.36), w - .06, pivot=(0, 46 * P))
        r = q['r']
        cap = {'oldie': look['low'], 'bubble': look['high']}.get(look.get('shape'))
        for i, wx in enumerate(q['wheels']):
            for k, y in (('n', -w / 2 - .02), ('f', w / 2 - .18)):
                self.add(f'wheel{k}{i}', lambda: wheel(5 if look.get('shape') != 'van' else 6, r, cap), (m(wx), y, r * P), .20, pivot=(0, r * P))
        z0 = (H_ - q['low'] - 6 + (2 if kind == 'mini' else 0)) * P
        z0 = .11 if kind in ('mini', 'police') else z0
        self.add('front', lambda: nose(kind), (m(q['nose']) + .045, 0, z0), .05, 90, fine=True)
        self.add('rear', lambda: nose(kind, True), (m(q['tail']) - .035, 0, z0), .05, -90, fine=True)
        ex, ez = m(q['screen'][1][0] - 12), up(sill) - .06
        for k, y in (('n', -w / 2 - .13), ('f', w / 2 + .01)):
            self.add(f'ear{k}', lambda: ear(kind), (ex, y, ez), .12, fine=True)

        def whip():
            s = Skin(16, 44, 2)
            s.a = abs(s.x - 14 + (43 - s.y) * .30) < .8
            s.c[:] = pal('1a1e28')[0]
            return s
        self.add('whip', whip, (m(q['roof'][0] + 10), .30, up(q['roof'][2]) - .01), .012)

        def pipe():
            s = Skin(12, 5, 2)
            s.tone(np.clip(.8 - s.y / 6, 0, 1), CHROME, .3)
            return s
        self.add('pipe', pipe, (m(0), .30, .16), .06)
        a, b = q['seats']
        self.add('floor', lambda: plate(b - a + 90, 40, TYRE, 3, (0, 0), .2, .4), (m((a + b) / 2 + 22), -.02, .30 + tall), .05)
        for i, x in enumerate(q['seats']):
            def seat():
                s = Skin(20, 62, 5)
                s.tone(np.clip(.6 + (s.blotch(5, 3) - .5) * .4 - .2 * (s.x > 15), 0, 1), SEATS.get(kind, pal('0e1018', '1c202c', '2e3444', '464e62')), .4)
                s.a = (abs(s.x - 9.5 + (s.y - 40) * .10) < 7 - 2.5 * (s.y < 14)) & ~((s.y > 14) & (s.y < 18) & (abs(s.x - 9.5 + (s.y - 40) * .10) > 2))
                return s
            self.add(f'seat{i}', seat, (m(x), -.02, .34 + tall), .10)

        def ring():
            s = Skin(30, 30, 2)
            R = np.hypot(s.x - 14.5, s.y - 14.5)
            s.tone(np.clip(.8 - s.y / 40, 0, 1), TYRE, .3)
            s.a = (abs(R - 13) < 1.9) | (abs(s.y - 14.5) < 1.6) & (R < 13) | (R < 4)
            return s
        dx, dy, dz = self.driver
        self.add('steer', ring, (dx + .33, dy, .68 + dz), .035, 90, tilt=-24)
        for k, x, yy in (('sigF', q['nose'] - 4, 1), ('sigB', q['tail'] + 2, -1)):      # the orange lights: side, front and back
            def lampy():
                s = Skin(8, 7, 2)
                s.c[:], s.glow[:] = AMBER, 6
                return s
            z = up(sill + 35)
            self.add(k, lampy, (m(x), -w / 2 - .012, z), .02)
            for j in (-1, 1):
                self.add(f'{k}{j}', lampy, (m(x) + .062 * yy, .50 * w / self.WIDE * j, z), .02, 90 * yy)
        self.sig = [k for k in self.parts if k.startswith('sig')]
        x, z = m((q['roof'][0] + q['roof'][1]) / 2), up(q['roof'][2])
        if look.get('roof') == 'bar':
            for i in (0, 1):
                self.add(f'bar{i}', lambda: light_bar(i), (x, -.40, z - .008), .80)
        elif look.get('roof') == 'cone':
            for i in (0, 1):
                self.add(f'bar{i}', lambda: cone(i), (x + .1, -.08, z - .008), .16, fine=True)
                self.add(f'bar{i}F', lambda: cone(i), (x + .1 + .095, 0, z - .008), .01, 90, fine=True)
        elif look.get('roof') == 'taxi':
            self.add('L', cab_sign, (x + .1, -.10, z - .008), .20, fine=True)
            self.add('Lf', cab_sign, (x + .1 + .19, 0, z - .008), .02, 90, fine=True)
        elif look.get('roof') == 'L':
            self.add('L', learner, (m(100), -.17, 1.38), .34)
            self.add('Lf', lambda: learner(.62), (m(100) + 15 * P + .012, 0, 1.38), .02, 90)
            self.add('Lb', learner, (m(100) - 15 * P - .012, 0, 1.38), .02, -90)
        (tx, ty), (bx, by) = q['screen']
        lean = -math.degrees(math.atan2(bx - tx, by - ty))
        self.add('shield', lambda: screen(kind), (m(bx) + .012, 0, up(by) - .01), .008, 90, tilt=lean, fine=True)
        if front:
            f = q['face']
            n, top = m(q['nose']) + .012, z0 + f[1] * P
            flat = -90 + math.degrees(math.atan2(up(by) - top, n - m(bx)))
            self.add('F_bonnet', lambda: bonnet(kind), (n + .03, 0, top - .004), .010, 90, tilt=flat, fine=True)
            self.add('F_top', lambda: inside_top(kind), (m(bx) - .03, 0, up(sill) + .010), .008, -90, tilt=90, fine=True)
            self.add('F_row', lambda: row(kind), (dx - .13, 0, up(sill) - .14), .08, 90, fine=True)
            self.add('F_bench', lambda: row(kind, True), (m(a) - .10, 0, up(sill) - .26), .08, 90, fine=True)
            self.add('F_back', lambda: view_back(kind), (m(q['back'][0][0]) - .05, 0, up(sill) + .05), .01, 90, fine=True)
            self.add('F_things', lambda: things(kind), (m(bx) - .16, 0, up(sill) + .012), .02, 90, fine=True)
            self.add('F_charm', lambda: charm(kind), (m(tx) - .03, 0, up(ty) - .02), .01, 90, pivot=(0, 34 * P), fine=True)
            self.add('F_brow', lambda: brow(kind), (m(tx) + .012, 0, up(ty) - .02), .03, 90, tilt=-28, fine=True)
            for k, y in (('n', -w / 2 - .07), ('f', w / 2 + .07)):
                self.add(f'F_ear{k}', lambda: ear(kind, True), (ex + .07, y, ez), .02, 90, fine=True)
        self.show(True)

    def add(self, key, draw, at, thick, turn=0., pivot=None, tilt=0., fine=False):
        """The first car of a kind makes the shape, the others borrow it."""
        k = self.kind, key
        d = Car.made.get(k)
        try:
            d = d and bpy.data.meshes.get(d.name) and d
        except ReferenceError:
            d = None
        if d is None:
            o = slab(f'{self.kind}_{key}', draw(), (0, 0, 0), thick, pixel=P / 2 if fine or getattr(draw, 'fine', False) else P)
            if pivot:
                about(o, *pivot)
            Car.made[k] = o.data
        else:
            o = bpy.data.objects.new(f'{self.name}_{key}', d)
            bpy.context.scene.collection.objects.link(o)
        self.parts[key] = o, Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'X')

    def show(self, on=True, sign=False, bar=None, open=None, hide=(), front=False):
        """sign: the orange lights burn. bar: which half of the light on the roof burns (0 red, 1 blue). open: how far the back door is open, 0 to 1. front: the camera stands in front of it."""
        for k, (o, _) in self.parts.items():
            o.hide_render = not on or k in self.sig and not sign or k[:3] == 'bar' and k[:4] != f'bar{bar or 0}' or k[:2] == 'F_' and not front or front and k[:4] == 'seat' or k in ('openn', 'openf', 'hatch') and open is None or k in ('bodyn', 'bodyf') and 'openn' in self.parts and open is not None or k in hide
        self.open = open

    def put(self, x, y=0., z=0., turn=0., tip=0., roll=None, squat=0., spin=0.):
        """roll: how far it has driven, for the wheels (metres). squat: the body sinks on its springs. spin: degrees of a somersault."""
        self.roll = x if roll is None else roll
        fx, r = self.m(self.q['wheels'][1]), self.q['r']
        base = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
        tip = base @ Matrix.Translation((fx, 0, .05)) @ Matrix.Rotation(math.radians(tip), 4, 'Y') @ Matrix.Translation((-fx, 0, -.05))
        if spin:                                                   # a somersault around its own middle
            tip = tip @ Matrix.Translation((0, 0, .70)) @ Matrix.Rotation(math.radians(spin), 4, 'Y') @ Matrix.Translation((0, 0, -.70))
        self.at = tip @ Matrix.Translation((0, 0, -squat))
        spin = Matrix.Rotation(self.roll / (r * P), 4, 'Y')
        for k, (o, m) in self.parts.items():
            if k[:5] == 'wheel':
                o.matrix_world = tip @ m @ spin
            elif k == 'hatch':
                o.matrix_world = self.at @ m @ Matrix.Rotation(math.radians(34 + 78 * (self.open or 0)), 4, 'Y')
            elif k == 'F_charm':                                   # it swings, and never quite stops
                T = pace.now(0.)
                o.matrix_world = self.at @ m @ Matrix.Rotation(math.radians(5 * math.sin(T * 3.1) + 2 * math.sin(T * 5.3)), 4, 'Y')
            else:
                o.matrix_world = self.at @ m
        return self

    def seat(self, actor, pose, x, y=0., z=0., left=False, roll=0., turn=0.):
        """Somebody sits in the car: x and y from its middle, z from the ground. They tip over with it. turn: 90 when the camera stands in front of the car."""
        o = actor.show(pose, 0, 0, 0, left)
        o.matrix_world = self.at @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Diagonal((-actor.size if left else actor.size, 1, actor.size, 1))
        return o
