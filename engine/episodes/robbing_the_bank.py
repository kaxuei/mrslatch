"""Everyone's robbing the bank: you pull down your mask, and so has everybody else."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes']
import bpy
import numpy as np
from mathutils import Vector as V

import cutouts
import folk
from paint import plate, tiles, writing
from pixel import Part, Skin, pal, slab, turn_m
from wrong_suitcase import Suit
from stage import N, P, SM, Actor, Bits, Stage, cloud, planks, power, shine

A = np.array
MARBLE = pal('5a4a3c', '8f7a60', 'c0a883', 'e2cfa8', 'f8ecce')
GREEN = pal('0d2420', '16403a', '226055', '3a8272', '6aae98')
WOOD = pal('2a120c', '4d2415', '7a3d20', 'a85d30', 'd58d4e')
BRASS = pal('4a2f0c', '8a5c18', 'c68d2c', 'eebd55', 'ffe9a4')
FLOOR = pal('3a2f2a', '6b594a', 'a08a70', 'cdb997', 'eee0c0')
NAVY = pal('0b1226', '141f3e', '22335c', '35508a', '5f82b8')
INK = pal('241a20')[0]
S = lambda **q: q


# ---------- the mask ----------
def far_mask(w, h):
    return mask_skin(w, h, far=True)


def mask_skin(w, h, seed=1, far=False):
    """far: fewer, bigger shapes, for people a few pixels tall."""
    s = Skin(w, h, seed)
    x, y = (s.x - w / 2 + .5) / (w / 2), (s.y + .5) / h
    s.tone(np.clip(.80 - .30 * abs(x) ** 2.4 - .22 * y ** 3 + (s.blotch(9, 3) - .5) * .14, 0, 1), pal('8c8595', 'c3bcc2', 'e8e2dc', 'fffaf0'), .3)
    if far:
        s.c[:], s.glow[:] = pal('fffaf0')[0] * (1 - .16 * np.clip(abs(x) * 1.2 + y * .5 - .7, 0, 1))[..., None], .55
    ex, ey = (.19, .125) if far else (.155, .115)
    eye = (((abs(x) - (.40 if far else .37)) / ex) ** 2 + ((y - .45) / ey) ** 2) < 1
    s.c[eye], s.up[eye], s.rough[eye], s.glow[eye] = pal('140f1a')[0], 0, .9, 0
    shine_ = ~A(far) & eye & (abs(abs(x) - .37 + .05 * np.sign(x)) < .045) & (abs(y - .39) < .03)
    s.c[shine_] = pal('6f6a80')[0]
    cheek = (((abs(x) - (.70 if far else .60)) / (.20 if far else .15)) ** 2 + ((y - (.68 if far else .64)) / (.085 if far else .062)) ** 2) < 1
    s.c[cheek] = pal('ec6a5e')[0]
    brow = ~A(far) & (abs(abs(x) - .37) < .17) & (abs(y - .27 + .05 * np.sqrt(np.clip(1 - ((abs(x) - .37) / .17) ** 2, 0, 1))) < .017)
    s.c[brow] = pal('3a2c3c')[0]
    k = .34 if far else .30
    smile = (abs(x) < k) & (abs(y - .74 - .085 * (1 - (x / k) ** 2)) < (.036 if far else .022))
    s.c[smile] = pal('b02a3a' if far else '8a2434')[0]
    return s


ROWS = ((.292, .74), (.262, .92), (.212, 1.02), (.150, 1.05), (.090, 1.02), (.040, .88), (.008, .66))


def shell(m, slide=False, fat=1.):
    """The mask as a bent sheet. m: 0 up on the hair, 1 down over the face."""
    a = np.radians(np.linspace(-72, 72, 9))
    g = A([[(k * .155 * math.sin(q), -k ** .5 * .176 * math.cos(q) + .012, z) for q in a] for z, k in ROWS])
    if slide:
        return g + A([0, .012 * (1 - m), .22 * (1 - m)])
    c = A([0, .012, .150])
    q = (g - c) * (1 + .16 * (1 - m))
    return q @ turn_m((1, 0, 0), -86 * (1 - m)).T + c


class Robber(folk.Person):
    """A person with the mask. look_like(mask=0 to 1), or None for no mask at all."""
    slide = False

    def __init__(self, *a, far=False, **q):
        super().__init__(*a, **q)
        u, v = np.meshgrid(np.linspace(0, .26, 9), .292 - A([z for z, _ in ROWS]))
        self.fixed['mask'] = shell(1)
        self.parts['mask'] = Part(f'{self.name}_mask', self.fixed['mask'], far_mask if far else mask_skin, False, uv=(u, v), sss=.1)

    def look_like(self, mask=1., **face):
        self.fixed['mask'] = shell(0 if mask is None else mask, self.slide)
        self.parts['mask'].o.hide_render = mask is None or (self.slide and mask < .12)
        super().look_like(**face)


class Officer(Suit, Robber):
    """A peaked cap, and the mask comes down from under it."""
    slide = True

    def __init__(self, *a, **q):
        super().__init__(*a, **q)
        band = lambda w, h: self.cap_skin(w, h)
        self.fixed['cap'] = folk.loft([(.352, .070, .080, .012), (.350, .168, .182, .006), (.322, .192, .206, .000), (.282, .166, .182, .008), (.228, .160, .176, .010)], 14)
        self.parts['cap'] = Part(f'{self.name}_cap', self.fixed['cap'], band)
        x = np.linspace(-.125, .125, 7)
        bow = np.sqrt(1 - (x / .150) ** 2)
        self.fixed['peak'] = A([[(p, -.150 * b, .236) for p, b in zip(x, bow)], [(p, -.150 * b - .062 * b, .214) for p, b in zip(x, bow)]])
        self.parts['peak'] = Part(f'{self.name}_peak', self.fixed['peak'], lambda w, h: plate(max(w, 4), max(h, 4), pal('05060c', '0e1220', '232a40', '4a5676'), 3, (0, 0), 0, .6, .2), False)

    def cap_skin(self, w, h):
        s = Skin(w, h, 5)
        s.tone(np.clip(.6 + (s.blotch(9, 3) - .5) * .3 - .2 * (s.y > h * .62), 0, 1), NAVY, .4)
        s.c[(s.y > h * .64) & (s.y < h * .64 + 3)] = BRASS[2]
        s.c[(np.hypot(s.x - w / 2, (s.y - h * .52)) < 4.2)] = BRASS[3]
        return s


class Clerk(Suit, Robber):
    pass


CAST = {
    'you': (Robber, dict(name='you')),
    'gran': (Robber, dict(name='gran', skin='fair', hair=pal('6d6a7a', '9a97a5', 'c2bfca', 'e0dde2', 'ffffff'), locks=folk.bun, top='knit', seed=5, coat=pal('2a1f45', '43326b', '644e94', '8d78bd', 'bcaade'), shirt=pal('4d3a18', 'a88436', 'd8b75c', 'f7e29b'), trousers=pal('2c1a26', '4a2c3e', '6b4258', '94627a'), shoes=pal('2a1410', '4d2a1e', '7a4a30', 'a87650'))),
    'boss': (Clerk, dict(name='boss', skin='warm', hair=pal('0f0f16', '1d1c28', '34303f', '554d5c', '80737a'), locks=folk.swept, seed=9, coat=pal('14161d', '24272f', '3a3f4a', '565e6c', '7f8996'), trousers=pal('10121a', '1f222c', '32363f', '4c525e'), shoes=pal('0b0b10', '1c1a22', '3a3640', '7a7480'))),
    'teal': (Robber, dict(name='teal', skin='warm', hair=pal('2d1608', '5a2c10', '8a4a1c', 'b8702e', 'e0a050'), locks=folk.long_hair, seed=12, coat=pal('0c3038', '145059', '1f7a80', '3fa8a4', '86d6c4'), shirt=pal('6b2a1c', 'a84430', 'd8705a', 'f0a890'))),
    'kid': (Robber, dict(name='kid', skin='fair', hair=pal('4a2408', '8a4a10', 'c67a1c', 'eea83a', 'ffd880'), locks=folk.tousled, top='knit', seed=7, coat=pal('5a1814', '96281e', 'cc4430', 'ee7a50', 'ffb58a'), shirt=pal('e0d2b0', 'f0e6cc', 'fbf4e0', 'ffffff'))),
    'chief': (Officer, dict(name='chief', skin='fair', hair=pal('4a4a52', '77777d', 'a5a4a4', 'd6d2cb', 'f4f0e8'), locks=folk.swept, seed=15, beard=True, coat=NAVY, shirt=pal('5d7090', '8ea2bd', 'bccbdc', 'e4edf4'), trousers=pal('0a0f1e', '141c34', '20294a', '323f66'), shoes=pal('0b0b10', '1c1a22', '3a3640', '7a7480'))),
}
CAST['guard'] = (Officer, dict(CAST['chief'][1], name='guard', skin='warm', hair=pal('0f0f16', '1d1c28', '34303f', '554d5c', '80737a'), beard=False, seed=18, coat=pal('1c2414', '303c20', '4a5a30', '6c7e46', '9aac6a')))
make = lambda k, **q: lambda: CAST[k][0](**{**CAST[k][1], **q})
HANG = {'L': (.24, -.05, .72), 'R': (-.24, -.05, .72)}
CROWD = {
    'back': (S(yaw=128, hands=HANG), S(mask=1)),
    'back2': (S(yaw=128, hands=HANG, nod=5, bob=-.006), S(mask=1)),
    'stare': (S(yaw=-46, look=6, hands=HANG, lean=2), S(mask=1)),
    'tilt': (S(yaw=-46, look=6, tilt=14, hands=HANG, lean=4), S(mask=1)),
    'front': (S(yaw=6, hands={'L': (.24, -.24, 1.30), 'R': (-.24, -.24, 1.30)}, points={'L': (.1, -.1, 1), 'R': (-.1, -.1, 1)}, palms={'L': (0, -1, 0), 'R': (0, -1, 0)}, curl={'L': .1, 'R': .1}), S(mask=1)),
    'nod': (S(yaw=6, nod=18, hands={'L': (.24, -.24, 1.26), 'R': (-.24, -.24, 1.26)}, points={'L': (.1, -.1, 1), 'R': (-.1, -.1, 1)}, palms={'L': (0, -1, 0), 'R': (0, -1, 0)}, curl={'L': .1, 'R': .1}), S(mask=1)),
    'away': (S(yaw=-30, look=-20, hands=HANG), S(mask=1)),
    'want': (S(yaw=58, look=4, lean=9, nod=-4, hands=HANG), S(mask=1)),
    'want2': (S(yaw=58, look=4, lean=20, nod=-12, tilt=7, hands={'L': (.20, -.30, .98), 'R': (-.20, -.26, .94)}, curl={'L': .2, 'R': .2}), S(mask=1))}
GRAN = {'after': (S(yaw=-34, lean=8, nod=8, hands={'L': (.46, -.10, 1.00), 'R': (-.14, -.24, .96)}, points={'L': (1, -.1, .1)}, palms={'L': (0, -.3, 1)}, curl={'L': .1, 'R': .5}, feet={'L': (.10, 0, 0), 'R': (-.10, .06, 0)}), S(mask=1)),
        'after2': (S(yaw=-34, lean=16, nod=16, hands={'L': (.47, -.12, .92), 'R': (-.14, -.26, .92)}, points={'L': (1, -.1, 0)}, palms={'L': (0, -.3, 1)}, curl={'L': .1, 'R': .5}, feet={'L': (.10, 0, 0), 'R': (-.10, .06, 0)}), S(mask=1))}
up = lambda z, y=-.21: {'L': (.24, -.05, .72), 'R': (-.07, y, z)}
TUG = {'R': (.2, .1, 1)}
YOU = {
    'burst': (S(yaw=16, lean=-12, nod=16, hips=.72, hands={'L': (.42, -.10, 1.26), 'R': (-.42, .04, 1.20)}, elbows={'L': (.6, .6, -.2), 'R': (-.6, .6, -.2)}, curl={'L': .7, 'R': .7}, feet={'L': (.10, -.50, .62), 'R': (-.10, .20, .16)}, toes={'L': 40, 'R': -30}), S(mask=0, eye='open', brow='cross', mouth='press')),
    'boot': (S(at=(-.12, 0, 0), yaw=50, lean=-26, nod=20, hips=.72, hands={'L': (.40, .10, 1.02), 'R': (-.36, -.06, 1.06)}, elbows={'L': (.8, .5, -.2), 'R': (-.8, .5, -.2)}, curl={'L': .9, 'R': .9}, feet={'L': (.05, -.72, .86), 'R': (-.08, .10, 0)}, toes={'L': 76}), S(mask=0, eye='open', brow='cross', mouth='press')),
    'boot1': (S(yaw=36, lean=4, nod=4, hips=.70, hands={'L': (.34, .06, .98), 'R': (-.32, -.14, 1.04)}, curl={'L': .9, 'R': .9}, feet={'L': (.08, -.42, .24), 'R': (-.08, .14, 0)}, toes={'L': 20, 'R': -20}), S(mask=0, eye='open', brow='cross', mouth='press')),
    **{f'in{i}': (S(yaw=24, **folk.run(i / 8, lean=16)), S(mask=0, eye='open', brow='cross', mouth='press')) for i in range(8)},
    'land': (S(yaw=20, lean=18, nod=-8, hips=.52, hands={'L': (.38, -.12, .94), 'R': (-.40, .02, .92)}, curl={'L': .6, 'R': .6}, feet={'L': (.24, -.16, 0), 'R': (-.24, .06, 0)}), S(mask=0, eye='open', brow='cross', mouth='press')),
    'tug0': (S(yaw=20, lean=8, nod=4, hips=.60, hands=up(1.56, -.14), points=TUG, curl={'R': .6, 'L': .7}, feet={'L': (.22, -.12, 0), 'R': (-.22, .06, 0)}), S(mask=.15, eye='open', brow='cross', mouth='press')),
    'tug1': (S(yaw=20, lean=6, nod=2, hips=.61, hands=up(1.44, -.26), points=TUG, curl={'R': .6, 'L': .7}, feet={'L': (.22, -.12, 0), 'R': (-.22, .06, 0)}), S(mask=.62)),
    'tug2': (S(yaw=20, lean=4, nod=6, hips=.62, hands=up(1.18, -.26), points=TUG, curl={'R': .6, 'L': .7}, feet={'L': (.22, -.12, 0), 'R': (-.22, .06, 0)}), S(mask=1)),
    'point': (S(yaw=42, lean=10, nod=0, hips=.58, twist=14, hands={'L': (.12, -.46, 1.16), 'R': (-.28, .02, .86)}, points={'L': (0, -1, .05)}, curl={'L': [.6, 0, .9, .9, .9], 'R': .8}, feet={'L': (.20, -.24, 0), 'R': (-.20, .12, 0)}), S(mask=1)),
    'limp': (S(yaw=52, lean=0, nod=6, hands={'L': (.20, -.26, .96), 'R': (-.24, -.02, .70)}, points={'L': (0, -.8, -.6)}, curl={'L': [.4, .1, .9, .9, .9]}), S(mask=1)),
    'ticket': (S(yaw=74, lean=2, nod=8, hands={'L': (.12, -.30, .98), 'R': (-.24, -.02, .70)}, points={'L': (0, -.6, .8)}, curl={'L': .5}), S(mask=1)),
    'ask': (S(yaw=60, lean=6, nod=6, hands={'L': (.12, -.38, 1.02), 'R': (-.22, -.04, .72)}, points={'L': (0, -1, 0)}, curl={'L': .5}), S(mask=0, eye='open', brow='worry', mouth='smile')),
    'uh': (S(yaw=20, look=-46, lean=-2, nod=4, hands={'L': (.16, -.34, 1.00), 'R': (-.20, -.10, .80)}, curl={'L': .5, 'R': .6}), S(mask=0, eye='wide', brow='worry', mouth='press')),
    'uh2': (S(yaw=-24, look=-24, lean=-8, nod=6, hands={'L': (.16, -.30, 1.06), 'R': (-.18, -.20, .96)}, curl={'L': .6, 'R': .6}), S(mask=0, eye='wide', brow='worry', mouth='oh'))}
for i, (z, m) in enumerate(((1.56, .10), (1.44, .60), (1.18, 1.))):
    YOU[f'slow{i}'] = (S(yaw=-14, look=-8, lean=-4, nod=4, hands=up(z, -.15 - .10 * (i > 0)), points=TUG, curl={'R': .6, 'L': .6}), S(mask=m, eye='wide', brow='worry', mouth='press'))
COP = {
    'burst': (S(yaw=6, lean=10, hips=.60, hands={'L': (.34, -.20, 1.30), 'R': (-.10, -.44, 1.18)}, points={'R': (0, -1, 0), 'L': (.2, -.2, 1)}, palms={'L': (0, -1, 0)}, curl={'R': [.6, 0, .9, .9, .9], 'L': .1}, feet={'L': (.18, -.20, 0), 'R': (-.18, .10, 0)}), S(mask=None, eye='open', brow='cross', mouth='oh')),
    'left': (S(yaw=4, look=-44, hands=HANG), S(mask=None, eye='wide', brow='worry', mouth='press')),
    'right': (S(yaw=4, look=44, hands=HANG), S(mask=None, eye='wide', brow='worry', mouth='press')),
    'plain': (S(yaw=4, hands=HANG), S(mask=None, eye='open', brow='calm', mouth='press')),
    'pull0': (S(yaw=4, nod=4, hands=up(1.50, -.18), points=TUG, curl={'R': .6}), S(mask=.25, eye='shut', brow='calm', mouth='press')),
    'pull1': (S(yaw=4, nod=4, hands=up(1.36, -.27), points=TUG, curl={'R': .6}), S(mask=.62)),
    'pull2': (S(yaw=4, nod=6, hands=up(1.18, -.26), points=TUG, curl={'R': .6}), S(mask=1)),
    'done': (S(yaw=4, hands=HANG), S(mask=1)),
    'want': CROWD['want'], 'want2': CROWD['want2']}


# ---------- the room ----------
def bank_wall(w, h):
    """Warm stone above, green panels below, brass lines between."""
    s = Skin(w, h, 3)
    x = s.x % 92
    v = .50 + (s.blotch(46, 4) - .5) * .34 + (s.blotch(12, 5) - .5) * .16 - .22 * ((s.y % 44 == 0) | (s.x % 92 == 0)) + .10 * (s.y % 44 == 1)
    vein = abs(s.blotch(26, 8) - .5) < .006
    s.tone(np.clip(v - .12 * vein, 0, 1), MARBLE, .4)
    low = s.y > h - 92
    y = s.y - (h - 92)
    panel = (x > 8) & (x < 84) & (y > 14) & (y < 80)
    edge = panel & ((x < 11) | (x > 81) | (y < 17) | (y > 77))
    g = .48 + (s.blotch(20, 6) - .5) * .3 - .16 * panel + .3 * edge * ((x < 11) | (y < 17)) - .2 * edge * ((x > 81) | (y > 77))
    s.tone(np.clip(g, 0, 1), GREEN, .4, low)
    s.tone(np.clip(.7 - y * .12 + (s.x % 46 < 2) * .2, 0, 1), BRASS, .3, low & (y < 5))
    s.rough[:] = .4
    s.rough[low & (y < 5)] = .2
    return s


def leaf(w, h, flip):
    """One half of the front door: wood, glass, a brass bar."""
    s = planks(w, h, WOOD, 14, 5, wear=.15, along=True)
    x = w - 1 - s.x if flip else s.x
    glass = (x > 8) & (x < w - 9) & (s.y > 12) & (s.y < h * .56)
    s.a = ~glass | (abs(s.y - h * .30) < 1.6) | (abs(x - w / 2) < 1.2)
    s.c[(~glass) & (x > 6) & (x < w - 7) & (s.y > 10) & (s.y < h * .56 + 2)] = WOOD[0]
    bar = (x > w - 8) & (x < w - 4) & (s.y > h * .42) & (s.y < h * .72)
    s.c[bar], s.rough[bar] = BRASS[3], .2
    kick = s.y > h - 22
    s.tone(np.clip(.6 + (s.blotch(9, 3) - .5) * .5, 0, 1), BRASS, .4, kick & (x > 4) & (x < w - 5))
    return s


def flat_mask():
    s = mask_skin(26, 30, far=True)
    s.a = (((s.x - 12.5) / 13.2) ** 2 + ((s.y - 13.5) / 16.5) ** 2) < 1
    return s


class Bank(Stage):
    air = (.060, .046, .034)
    who = {}

    def more(self):
        self.pics = {k: cutouts.sprites(f'bank3_{k}', make(k, far=True), q, P) for k, q in self.who.items()}

    def beam(self, name, x, z, w=2.2, h=2.9, c=(1, .74, .42), y=.3, k=.30):
        Y, X = np.mgrid[0:160, 0:160] / 160.
        b = np.clip(1 - abs(X - .5) * 2 / (.22 + Y * .78), 0, 1) ** .8 * (1 - Y) ** 1.1 * np.clip(Y * 14, 0, 1)
        return shine(name, b[..., None] * A(c), (x, y, z - h / 2), (w, h), k, flat=True, steps=0)

    def floor(self, x, w, y0=-3.6, d=6.4):
        s = tiles(N(w), N(d), 36, FLOOR, 4, .10, .62)
        dark = ((s.x // 36 + s.y // 36) % 2 == 0) & ~((s.x % 36 == 0) | (s.y % 36 == 0))
        t = Skin(s.w, s.h, 5).tone(np.clip(.45 + (s.blotch(20, 3) - .5) * .4, 0, 1), GREEN, .4)
        s.c[dark] = t.c[dark]
        g = slab('floor', s, (x, y0, -.02), .02, pixel=P, tile=.004)
        g.rotation_euler = (math.radians(-90), 0, 0)


class Lobby(Bank):
    """The long hall: plant, guard, front door, queue, counter."""
    who = {'you': YOU, 'gran': {**CROWD, **GRAN}, 'boss': CROWD, 'teal': CROWD, 'kid': CROWD, 'chief': COP, 'guard': COP}
    LINE = (('gran', 2.15, 1.), ('boss', 3.0, 1.04), ('kid', 3.8, .74), ('teal', 4.6, 1.), ('boss2', 5.4, 1.04))

    def more(self):
        super().more()
        c = lambda n, **q: cutouts.cut(n, pixel=P, **q)
        self.things = {'plant': c('potted_plant_01', size=1.25), 'plant2': c('potted_plant_02', size=1.2), 'clock': c('wall_clock', size=.62), 'desk': c('desk_lamp_arm_01', size=.5)}

    def build(self):
        W0, W1 = -5.2, 10.2
        wall = bank_wall(N(W1 - W0), N(6.2))
        col = lambda x: (x - W0) / P
        wall.a = ~((abs(wall.x - col(0)) < N(.72)) & (wall.y > wall.h - N(2.42) + ((wall.x - col(0)) / N(.72)) ** 2 * 18))
        slab('wall', wall, ((W0 + W1) / 2, 1.15, 0), .10, pixel=P)
        self.floor((W0 + W1) / 2, W1 - W0)
        fr = plate(N(1.74), N(2.60), BRASS, 5, (0, 0), .2, .6, .25)
        fr.a = ~((abs(fr.x - fr.w / 2 + .5) < N(.70)) & (fr.y > N(.20) + ((fr.x - fr.w / 2) / N(.70)) ** 2 * 16))
        slab('frame', fr, (0, 1.08, 0), .06, pixel=P)
        w = N(.70)
        self.doors = [slab('doorL', leaf(w, N(2.3), False), (-.70, 1.10, 0), .05, pixel=P, left=0), slab('doorR', leaf(w, N(2.3), True), (.70, 1.10, 0), .05, pixel=P, left=w)]
        y, x = np.mgrid[0:160, 0:160] / 160.
        out = Skin(120, 230, 4)
        out.tone(np.clip(.9 - out.y / 230 * .6 + (out.blotch(20, 4) - .5) * .3, 0, 1), pal('2c4a78', '4a7ab0', '8ab4d8', 'd8ecf4'), .6)
        out.glow[:] = .8
        self.out = slab('street', out, (0, 2.3, -.2), .02, pixel=.018)
        ray = np.clip(1 - abs(x - .5) * 2 / (.35 + y * .65), 0, 1) * (1 - y) ** .8
        self.ray = shine('ray', ray[..., None] * A((.62, .80, 1)), (0, .6, 1.3), (3.0, 2.6), 0, flat=True, steps=0)
        for name, xx in (('plant', -3.1), ('plant2', 1.15), ('plant2', 6.1)):
            slab(name, self.things[name], (xx, .74, 0), .06, pixel=P)
        slab('clock', self.things['clock'], (3.0, 1.10, 2.15), .06, pixel=P)
        slab('name', writing(['SAVINGS & LOANS'], 2, 210, 34, ink=BRASS[4], ground=GREEN[:3], light=.4), (4.5, 1.08, 2.95), .05, pixel=P)
        # brass posts and a rope
        for i in range(6):
            post = Skin(12, N(.95), 3)
            X = abs(post.x - 5.5)
            post.tone(np.clip(.8 - X * .16, 0, 1), BRASS, .3)
            post.a = (X < 1.6) | (np.hypot(post.x - 5.5, post.y - 3) < 3.4) | ((post.y > post.h - 4) & (X < 6))
            post.rough[:] = .2
            slab('post', post, (1.75 + i * .85, -.62, 0), .05, pixel=P)
            if i < 5:
                r = Skin(N(.80), 22, 4)
                yy = 5 + 12 * (1 - ((r.x - r.w / 2) / (r.w / 2)) ** 2)
                r.tone(np.clip(.7 - (r.y - yy) * .2 + (r.x % 4 < 1) * .1, 0, 1), pal('3a0a16', '781a2c', 'b03040', 'd86058'), .3)
                r.a = abs(r.y - yy) < 2.6
                slab('rope', r, (2.175 + i * .85, -.60, .62), .03, pixel=P)
        # the counter at the far end
        c = planks(N(2.6), N(1.02), WOOD, 22, 8, wear=.1)
        q = (c.x % 72 > 6) & (c.x % 72 < 66) & (c.y > 16) & (c.y < c.h - 14)
        t = Skin(c.w, c.h, 5).tone(np.clip(.42 + (c.blotch(18, 3) - .5) * .4, 0, 1), GREEN, .4)
        c.c[q] = t.c[q]
        c.c[c.y < 5] = BRASS[3]
        slab('counter', c, (9.1, -.10, 0), .5, pixel=P)
        grid = Skin(N(1.5), N(.86), 4)
        grid.tone(np.clip(.6 + .2 * (grid.x % 9 == 0), 0, 1), BRASS, .3)
        grid.a = (grid.x % 9 < 2) | (grid.y < 6) | (grid.y > grid.h - 4) | (abs(grid.y - 26) < 1.5)
        slab('grid', grid, (9.2, .10, 1.02), .03, pixel=P)
        slab('lampd', self.things['desk'], (8.35, .06, 1.02), .05, pixel=P)
        # hanging lamps
        self.cone = []
        for i, xx in enumerate((-2.4, 1.9, 6.0, 7.9)):
            sh = Skin(34, 14, 3)
            sh.tone(np.clip(.75 - abs(sh.x - 16.5) / 26, 0, 1), GREEN, .3)
            sh.a = abs(sh.x - 16.5) < 5 + sh.y
            sh.c[sh.y > 11], sh.glow[sh.y > 11] = pal('ffe2a0')[0], 5
            slab('shade', sh, (xx, .32, 2.80), .12, pixel=P)
            slab('cord', plate(2, N(1.6), WOOD, 2, (0, 0), 0, .3), (xx, .36, 2.96), .02, pixel=P)
            self.cone.append(self.beam(f'cone{i}', xx, 2.80, 2.4, 2.7, y=.30, k=.26))
        self.lamp('a', (0, -.7, 2.7), None, .05, 74, (1, .76, .46))
        self.lamp('b', (0, -.7, 2.7), None, .05, 74, (1, .76, .46))
        self.lamp('fill', (0, -3.8, 3.4), (0, .4, 1.1), 2, 78, (.86, .88, 1))
        self.lamp('door', (0, 2.0, 2.0), (0, -1.4, .3), .9, 0, (.60, .80, 1))
        self.lamps['door'] = (self.lamps['door'][0], 170)
        self.lamp('red', (-1.0, -1.8, 2.6), (0, .8, 1.2), .5, 0, (1, .10, .08))
        self.lamps['red'] = (self.lamps['red'][0], 170)
        self.lamp('blue', (1.0, -1.8, 2.6), (0, .8, 1.2), .5, 0, (.10, .26, 1))
        self.lamps['blue'] = (self.lamps['blue'][0], 230)
        self.rims(warm=(1, .80, .56), cold=(.70, .82, 1), face=88, tone=(1, .93, .84))
        self.actors = {k: Actor(self, k, v, size=1) for k, v in self.pics.items() if k != 'you'}
        for k, src in (('boss2', 'boss'), ('cop1', 'guard'), ('cop2', 'guard')):
            self.actors[k] = Actor(self, k, {q: self.pics[src][q] for q in (CROWD if k == 'boss2' else ('burst', 'left', 'right', 'plain', 'done', 'want', 'want2'))})
        self.you = Actor(self, 'you', self.pics['you'], ghosts=[], color=(.6, .8, 1))
        fm = flat_mask()
        fm.glow[:] = 0
        self.pm = slab('pmask', fm, (0, 0, 0), .02, pixel=P)
        self.only.objects.link(self.pm)
        self.chips = self.scraps('chips', 110, WOOD[3].tolist(), (0, .9, 1.1), (.5, .1, .6), ((1.4, .7, 1.1), (0, -2.6, 1.0)), big=4, g=2.2, drag=1.4)
        self.dust = self.scraps('dust', 70, MARBLE[4].tolist(), (0, -.5, .04), (.3, .1, .02), ((1.3, .7, .4), (0, -.3, .6)), seed=5)

    # ---- helpers ----
    def base(self, x, near=(0, 1)):
        self.you.hide()
        for a in self.actors.values():
            a.hide()
        self.chips(0)
        self.dust(0)
        self.pm.hide_render = True
        self.swing(0)
        power(self.ray, 0)
        for k in ('door', 'red', 'blue'):
            self.level(k, 0)
        spots = sorted((-2.4, 1.9, 6.0, 7.9), key=lambda q: abs(q - x))
        for k, q in zip('ab', spots):
            self.lamps[k][0].location.x = q
        self.lamps['fill'][0].location.x = x
        self.level('fill', 1)
        self.level('a', 1)
        self.level('b', 1)

    def swing(self, u):
        for o, k in zip(self.doors, (-1, 1)):
            o.rotation_euler = (0, 0, math.radians(k * 104 * u))

    def person(self, k, pose, x, y=.2, z=0., left=False, roll=0.):
        size = dict(kid=.74, boss=1.04, boss2=1.04, chief=1.08).get(k, 1.)
        a = self.actors[k]
        a.size = size
        a.show(pose, x, z, y, left, roll)

    # ---- moments ----
    def enter(self, t):
        self.base(0)
        T = float(np.interp(t, (0, .16, .92, 1.02, 3), (.06, .30, .62, .74, 2.72)))       # flying through the door in slow motion
        h = math.floor(T * 24 + 1e-6) / 24
        u = np.interp(T, (.0, .22, .40, .60), (.05, 1.06, .96, 1))
        self.swing(u)
        self.level('door', 1)
        power(self.ray, .26 * min(1, u))
        self.chips(T + .02)
        g = math.floor(t * 12 + 1e-6) / 12
        if t < .96:                                               # one boot, both doors
            if g < .42:
                y, pose = .40 - .08 * SM(t / .4), 'boot'
            elif g < .50:
                y, pose = .26, 'boot1'
            else:
                q = (t - .50) / .46
                y, pose = .20 - .70 * q, f'in{int((g - .50) * 15 + 1) % 8}'
            self.you.show(pose, .12 * (pose == 'boot'), 0, y)
        else:
            y, k = -.5, t - 1.0
            pose = 'land' if k < .16 else 'tug0' if k < .28 else 'tug1' if k < .36 else 'tug2' if k < .52 else 'point'
            self.you.show(pose, 0, 0, y)
            self.dust(T - .70)
        self.follow(0, y)
        jolt = .05 * math.exp(-max(T - .70, 0) * 9) * (T > .70) + .03 * math.exp(-t * 9)
        w = SM((t - 1.0) / .3)
        self.look((.35 - .2 * w, -3.0 - .45 * SM(t / 1.0) - .1 * w, .34 + .34 * w), (0, .2, 1.22 - .06 * w), 27 + 4 * w, 4, roll=-6 + 7 * w, focus=2.6, shake=jolt, t=t)

    def queue(self, t):
        self.base(np.interp(t, (0, 1.4), (1.0, 4.6)))
        self.swing(1)
        h = math.floor(t * 12 + 1e-6) / 12
        for i, (k, x, _) in enumerate(self.LINE):
            at = .30 + .20 * i
            pose = ('back', 'back2')[int(h * 3 + i) % 2] if t < at else 'stare'
            pose = 'tilt' if t > 1.56 else pose
            hop = .05 * math.sin(math.pi * np.clip((t - at) / .16, 0, 1))
            self.person(k, pose, x, .10, hop)
        self.you.show('point' if t < .55 else 'limp', 1.0, y=-.05)
        self.follow(np.interp(t, (0, .3, 1.3), (1.2, 2.2, 5.0)), .0)
        u = SM((t - .12) / 1.25)
        cx = 1.45 + 2.70 * u + .10 * SM((t - 1.5) / .4)
        d = 4.0 - .5 * math.sin(math.pi * u) + .5 * SM((t - 1.45) / .5) * -1
        self.look((cx + .4 * (1 - u) - .3 * u, -d, 1.12), (cx, .2, 1.08), 35, 3.2, roll=-3 * math.sin(math.pi * u), focus=d + .1, t=t)

    def three(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        if t < .93:
            self.base(1.9)
            self.person('boss', 'away', 3.0, .25)
            self.person('gran', 'after' if .16 < h < .5 or h > .75 else 'after2', 2.35, .05)
            self.you.show('ticket', 1.52, y=.0)
            self.follow(2.2, 0)
            self.look((2.1, -3.0 + .3 * t, 1.16), (1.95, .2, 1.12), 38, 2.8, roll=1.5, t=t)
        elif t < 1.86:
            q = t - .93
            self.base(-1.7)
            pose = 'right' if q < .22 else 'plain' if q < .32 else 'pull0' if q < .46 else 'pull1' if q < .56 else 'pull2' if q < .70 else 'done'
            self.person('guard', pose, -1.7, .45)
            self.follow(-1.7, .45)
            self.look((-1.6, -2.35 + .5 * SM((q - .3) / .2), 1.30), (-1.7, .45, 1.26), 42, 2.4, roll=-1.5, t=t)
        else:
            q = t - 1.86
            self.base(-3.1)
            z = 1.18 - .52 * SM((q - .34) / .10) + .06 * math.exp(-max(q - .44, 0) * 8) * math.sin(q * 40) * (q > .44)
            self.pm.hide_render = False
            self.pm.location, self.pm.rotation_euler = (-3.1, .60, z), (math.radians(-50 * (1 - SM((q - .34) / .10))), math.radians(4 * math.sin(q * 30) * math.exp(-q * 2)), 0)
            self.follow(-3.1, .6)
            self.look((-3.0, -2.2 + .6 * SM((q - .3) / .2), 1.05), (-3.1, .7, .92), 40, 2.4, roll=1.5, t=t)

    def police(self, t):
        self.base(0)
        h = math.floor(t * 12 + 1e-6) / 12
        u = np.interp(t, (.0, .16, .30, .45), (.10, 1.06, .96, 1))
        self.swing(u)
        self.level('door', 1)
        power(self.ray, .22 * min(u, 1))
        self.chips(t + .02)
        on = int(t * 5) % 2
        self.level('red', on)
        self.level('blue', 1 - on)
        self.level('a', .45)
        self.level('b', .45)
        self.level('fill', .3)
        self.level('door', .6)
        y = 1.5 - 1.75 * SM(t / .34)
        look = 'burst' if t < 1.08 else 'left' if t < 1.48 else 'right' if t < 1.86 else 'plain' if t < 2.10 else 'pull0' if t < 2.42 else 'pull1' if t < 2.62 else 'pull2' if t < 2.86 else 'done'
        self.person('chief', look, .0, y, .02 * abs(math.sin(h * 20)) * (t < .4))
        side = 'burst' if t < 1.2 else 'plain' if t < 2.7 else 'done'
        self.person('cop1', side, -.66, y + .62)
        self.person('cop2', side, .66, y + .62, left=True)
        pose = 'nod' if 2.94 < t < 3.08 else 'front'
        self.person('gran', pose, -1.02, -1.10)
        self.person('teal', pose, 1.04, -1.05)
        self.follow(0, y)
        push = SM((t - 1.0) / 1.7)
        self.look((.12, -3.9 + .95 * push, .92 + .28 * push), (0, .2, 1.22 + .02 * push), 34 + 5 * push, 3, roll=-3 * (1 - SM(t / .5)), focus=3.65 - .95 * push, shake=.04 * math.exp(-t * 8), t=t)

    def all(self, t):
        self.base(7.6)
        h = math.floor(t * 12 + 1e-6) / 12
        turn = t > .42
        near = t > 1.12
        for i, (k, x, y) in enumerate((('boss2', 5.62, .55), ('guard', 5.95, .38), ('teal', 6.12, .10), ('gran', 6.55, .46), ('kid', 6.72, -.16), ('boss', 5.72, -.20), ('chief', 6.92, .20))):
            calm = 'away' if k not in ('guard', 'chief') else 'done'
            pose = 'want2' if near and t > 1.12 + .03 * i else 'want' if turn else calm
            self.person(k, pose, x + (.12 if pose == 'want2' else 0), y, .03 * math.sin(math.pi * np.clip((t - .42) / .14, 0, 1)))
        self.pm.hide_render = False
        self.pm.location, self.pm.rotation_euler = (6.12, .70, .98), (0, math.radians(6 * near), 0)
        k = 'ask' if t < .70 else 'uh' if t < 1.34 else 'uh2' if t < 2.10 else 'slow0' if t < 2.44 else 'slow1' if t < 2.66 else 'slow2'
        self.you.show(k, 7.62, y=-.20)
        self.follow(7.56 if t > .7 else 7.1, -.2)
        u = SM((t - 1.25) / 1.4)
        cx = 6.92 + .52 * u
        self.look((cx + .1, -4.25 + 1.75 * u, 1.10 + .12 * u), (cx, .1, 1.12 + .14 * u), 35 + 4 * u, 3.2, focus=4.1 - 1.75 * u, t=t)


class Eyes(Bank):
    """Shots through your own eyes share a hand."""
    def hand(self, left=False):
        me = folk.Person('meL' if left else 'meR', lower=False)
        q = 'R' if left else 'L'
        for k in list(me.parts):
            if not k.startswith(('sleeve', 'cuff', 'palm', 'finger')) or q in k:
                bpy.data.objects.remove(me.parts.pop(k).o)
        me.fixed = {}
        return me

    def reach(self, me, at, frm=(.24, -.34, -.12), point=(-.2, 1, .2), palm=(0, 0, -1), curl=.3, side='R'):
        """Puts your hand at a spot in the room; the arm comes from frm behind it."""
        k = 1 if side == 'R' else -1
        sh = V(at) + V(frm)
        base = V((sh.x - .150 * k, sh.y, sh.z - 1.098))
        me.pose(at=tuple(base), yaw=180, hands={side: (-(at[0] - base.x), -(at[1] - base.y), at[2] - base.z)}, elbows={side: (-k, .2, -.4)}, points={side: (-point[0], -point[1], point[2])}, palms={side: (-palm[0], -palm[1], palm[2])}, curl={side: curl})


class Ticket(Eyes):
    def build(self):
        slab('wall', bank_wall(N(5), N(4)), (0, 1.9, 0), .05, pixel=P)
        self.floor(0, 5, -1, 3)
        slab('sign', writing(['ROBBERIES:', 'TAKE A', 'NUMBER.'], 2, 142, 92, ink=BRASS[4], ground=GREEN[:4], light=.5), (.02, 1.80, 1.28), .06, pixel=P * .72)
        fr = plate(152, 102, BRASS, 5, (0, 0), .2, .7, .2)
        slab('signframe', fr, (.02, 1.86, 1.245), .05, pixel=P * .72)
        self.led = [slab(f'led{n}', writing(['NOW SERVING', str(n)], 2, 160, 60, ink=pal('ff5a3c')[0], ground=pal('140a0c', '1e1012', '2a1618'), glow=.2, light=3.4), (.02, 1.80, 2.06), .07, pixel=P * .66) for n in (12, 13)]
        box = plate(46, 64, pal('4a0c14', '8a1a22', 'c8302e', 'ee6a50'), 4, (0, 0), .3, .6, .3)
        box.c[(abs(box.x - 23) < 14) & (abs(box.y - 44) < 2)] = pal('14080c')[0]
        q = (abs(box.x - 23) < 16) & (box.y > 8) & (box.y < 30)
        box.c[q] = MARBLE[4]
        for y0 in (13, 19, 25):
            box.c[(abs(box.x - 23) < 11) & (abs(box.y - y0) < 1.2)] = INK
        slab('machine', box, (-.20, 1.02, .82), .16, pixel=.0065)
        slab('pole', plate(10, 150, STEEL_, 3, (0, 0), .2, .5, .2), (-.20, 1.08, 0), .05, pixel=.0065)
        t = writing(['94'], 3, 52, 58, ink=INK, ground=MARBLE[2:], light=0)
        t.a = ~((t.y < 2) & (t.x % 4 < 2)) & ~((t.y > t.h - 3) & (t.x % 4 < 2))
        q = (abs(t.x - 26) < 17) & (abs(t.y - 8) < 1.2)
        t.c[q] = INK
        self.paper = slab('paper', t, (0, 0, 0), .003, pixel=.0028)
        self.me = self.hand()
        self.lamp('room', (.5, .3, 2.7), (0, 1.8, 1.5), .5, 34, (1, .80, .52))
        self.lamp('near', (.3, -.2, 1.9), (0, .8, 1.1), .4, 7, (1, .86, .66))
        self.beam('cone', -.7, 2.9, 1.9, 2.6, y=1.5, k=.16)

    def take(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        g = SM((h - .55) / .35)                                    # reach
        tear = SM((h - 1.05) / .12)
        up_ = SM((h - 1.14) / .34)                                  # up to your eyes
        down = SM((h - 2.12) / .30)
        spot, eye = V((-.18, .88, .86)), V((.015, .40, 1.265))
        p = spot.lerp(eye, up_) + V((.06, .02, -.16)) * down
        hp = V((.42, .52, .72)).lerp(spot, g) if up_ == 0 else p
        self.reach(self.me, (hp.x + .030, hp.y - .015, hp.z - .010), (.20, -.30, -.16), (-.35, .8, .5), (-.7, .1, -.3), [.35, .5, .55, .6, .7])
        self.paper.hide_render = g < .98
        self.paper.location = p + V((-.012, -.002, -.155 + .02 * (1 - tear)))
        self.paper.rotation_euler = (math.radians(-6 + 5 * math.sin(h * 7) * up_), math.radians(-7 + 3 * math.sin(h * 5)), math.radians(6))
        for i, o in enumerate(self.led):
            o.hide_render = i != (t > 2.42)
        a = SM(t / .7)
        look = V((0, 1.8, 1.58)).lerp(V((-.06, 1.2, 1.12)), SM((t - .55) / .35)).lerp(V((.01, 1.0, 1.21)), SM((t - 1.12) / .30)).lerp(V((0, 1.8, 1.96)), SM((t - 2.02) / .35))
        self.look((0, -.45 + .40 * a + .12 * SM((t - 2.1) / .4), 1.32), look, 26 + 5 * SM((t - 2.1) / .4), 5, roll=2 * math.sin(t * 1.2), focus=float(np.interp(t, (.6, .9, 1.15, 1.45, 2.05, 2.35), (1.8, .95, .9, .42, .42, 1.7))), t=t)


STEEL_ = pal('172132', '2d3b52', '50647c', '8296a8', 'c0ced4')


class Desk(Eyes):
    """The person at the counter has seen this before."""
    def build(self):
        slab('wall', bank_wall(N(5), N(3.6)), (0, 1.9, .3), .05, pixel=P)
        slab('shelf', planks(N(3.2), N(.10), WOOD, 30, 3), (0, 1.70, 1.30), .2, pixel=P)
        for i, x in enumerate((-1.05, -.8, -.62, .66, .82, 1.08)):
            b = plate(16, 28 + i % 3 * 4, (GREEN, WOOD, pal('4a0c14', '8a1a22', 'c8302e', 'ee6a50'))[i % 3], i + 3, (0, 0), .4, .6)
            b.c[(b.y > 6) & (b.y < 10)] = BRASS[3]
            slab(f'book{i}', b, (x, 1.66, 1.40), .12, pixel=P)
        top = planks(N(2.6), N(.62) , WOOD, 26, 5, wear=.12)
        top.rough[:] = .18
        g = slab('top', top, (0, .26, .80), .05, pixel=P)
        g.rotation_euler = (math.radians(-90), 0, 0)
        grid = Skin(N(2.2), N(.95), 4)
        x = abs(grid.x - grid.w / 2 + .5)
        grid.tone(np.clip(.6 + .2 * (grid.x % 11 == 0), 0, 1), BRASS, .3)
        hole = (x < N(.33)) & (grid.y > 10 + (x / N(.33)) ** 2 * 14)
        grid.a = ((grid.x % 11 < 2) | (grid.y < 7) | (abs(grid.y - 30) < 1.5)) & ~hole | ((x >= N(.33)) & (x < N(.33) + 3) & (grid.y > 20)) | (hole & (grid.y < 14 + (x / N(.33)) ** 2 * 14))
        grid.rough[:] = .2
        slab('grid', grid, (0, .80, .80), .03, pixel=P)
        slab('next', writing(['TELLER 1'], 1, 74, 22, ink=BRASS[4], ground=GREEN[:3], light=.6), (0, .78, 1.60), .04, pixel=.0075)
        self.cl = Clerk(name='clerk', skin='fair', hair=pal('2a0f0a', '5a2015', '8f3a1f', 'c0602c', 'e89a54'), iris=('1d3b2c', '4f9a63'), locks=folk.bun, seed=21, lower=False,
                        coat=pal('123028', '1e4c40', '2f6e5c', '4f9880', '86c4a8'))
        note = writing(['MONEY.', 'PLEASE.'], 1, 62, 40, ink=INK, ground=MARBLE[2:], light=0)
        self.note = slab('note', note, (0, 0, 0), .003, pixel=.0036)
        self.me = self.hand()
        for o in self.cl.objects():
            self.only.objects.link(o)
        self.lamp('desk', (.55, .62, 1.48), None, .04, 5, (1, .78, .44))
        self.lamp('room', (-.6, .2, 2.5), (0, 1.0, 1.1), .5, 18, (1, .84, .62))
        self.lamp('face', (.2, .1, 1.5), (0, 1.1, 1.2), .4, 3.4, (1, .90, .78), True)
        self.lamp('back', (0, 1.5, 2.4), (0, 1.8, 1), .5, 6, (1, .74, .44))
        self.beam('cone', .55, 2.6, 1.4, 1.9, y=1.4, k=.12)

    def sigh(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        s = SM((h - .62) / .22) * (1 - SM((h - 1.10) / .2))           # one long breath
        r = SM((h - 1.16) / .24)
        m = SM((h - 1.46) / .22)
        back = SM((h - 1.86) / .22)
        eye = 'half' if h < .62 else 'shut' if h < 1.12 else 'half'
        self.cl.look_like(mask=m, eye=eye, brow='calm', mouth='press' if h < .62 else 'oh' if h < 1.0 else 'press')
        z = 1.56 - .38 * m
        R = A((-.20, -.20, .92)) * (1 - r) + A((-.07, -.15 - .10 * m, z)) * r
        R = R * (1 - back) + A((-.20, -.20, .92)) * back
        self.cl.pose(at=(0, 1.12, -.06), lean=6 - 8 * s, bob=.022 * s - .010 * r, nod=6 - 12 * s, tilt=7 * (1 - r), hands={'L': (.20, -.22, .92), 'R': tuple(R)}, points={'R': tuple(A((0, -1, -.1)) * (1 - r * (1 - back)) + A((.2, .1, 1)) * r * (1 - back)), 'L': (0, -1, -.1)}, curl={'L': .3, 'R': .35 + .3 * r})
        g = SM(h / .30)
        away = SM((h - .50) / .30)
        n = V((.10, .28, .857)).lerp(V((.0, .60, .857)), g)
        self.note.location, self.note.rotation_euler = n + V((0, 0, .0)), (math.radians(-80), 0, math.radians(5 - 8 * g))
        self.reach(self.me, (n.x + .07 + .28 * away, n.y + .03 - .30 * away, .888), (.22, -.32, .10), (-.35, 1, -.10), (0, 0, -1), [.2, .1, .15, .2, .25])
        self.look((0, -.18 + .20 * SM(t / 2.4), 1.30 - .02 * t), (0, 1.1, 1.13 + .06 * SM((t - .5) / .6)), 30 + 4 * SM(t / 2.4), 4, focus=float(np.interp(t, (.2, .6), (.80, 1.22))), roll=.8 * math.sin(t * 1.5), t=t)


class Vault(Eyes):
    def build(self):
        w = plate(N(5), N(4), STEEL_, 3, (70, 58), .4, .42, .3)
        x, y = w.x - w.w / 2, w.y - (w.h - N(1.22))
        w.a = np.hypot(x, y) > N(.92)
        ring = (np.hypot(x, y) < N(1.10)) & w.a
        t = Skin(w.w, w.h, 5).tone(np.clip(.7 + (w.blotch(10, 3) - .5) * .4 - .3 * (abs(np.degrees(np.arctan2(y, x)) % 30 - 15) < 1.6), 0, 1), BRASS, .4)
        w.c[ring] = t.c[ring]
        slab('front', w, (0, 1.2, 0), .16, pixel=P)
        r = N(.92)
        d = Skin(r * 2, r * 2, 6)
        x, y = d.x - r + .5, d.y - r + .5
        R, an = np.hypot(x, y), np.degrees(np.arctan2(y, x)) % 360
        d.tone(np.clip(.62 - .25 * (R / r) ** 4 + (d.blotch(14, 3) - .5) * .3 + .2 * (abs(R - r * .82) < 1.2) - .3 * (abs(R - r * .80) < 1.2), 0, 1), STEEL_, .4)
        bolt = (abs(R - r * .90) < 3.2) & (abs(an % 30 - 15) < 3)
        d.c[bolt] = BRASS[3]
        hub = (R < 9) | ((R < r * .46) & (abs((an + 9) % 60 - 30) * R < 170)) | (abs(R - r * .44) < 2.6)
        q = Skin(d.w, d.h, 4).tone(np.clip(.8 - (y / r) * .5, 0, 1), BRASS, .4)
        d.c[hub], d.rough[hub] = q.c[hub], .2
        d.rough[~hub] = .28
        d.a = R < r
        self.door = slab('door', d, (-.92, 1.16, .30), .26, pixel=P, left=0)
        # inside: boxes, all open, all empty
        b = Skin(N(3.4), N(2.9), 7)
        cx, cy = b.x % 26, b.y % 18
        box = (cx > 1) & (cx < 24) & (cy > 1) & (cy < 16)
        shut = np.random.default_rng(4).random((40, 40))[b.y // 18, b.x // 26] < .45
        v = np.where(box, np.where(shut, .55, .10), .75) + (b.blotch(16, 3) - .5) * .2 + .2 * (cy == 2) * shut
        b.tone(np.clip(v, 0, 1), BRASS, .4)
        hol = box & ~shut
        b.c[hol] = b.c[hol] * .30
        b.c[box & shut & (np.hypot(cx - 20, cy - 9) < 1.6)] = pal('1a0e06')[0]
        slab('boxes', b, (0, 3.1, 0), .05, pixel=P)
        for sx in (-1, 1):
            slab('side', b, (sx * 1.35, 2.2, 0), .05, turn=-90 * sx, pixel=P)
        self.floor(0, 6, -2, 5.4)
        ped = plate(30, 56, MARBLE, 5, (0, 0), .3, .6)
        X = abs(ped.x - 14.5)
        ped.a = (X < 9) | ((ped.y < 6) & (X < 14)) | ((ped.y > 48) & (X < 14))
        slab('ped', ped, (.26, 2.10, 0), .3, pixel=P)
        cush = Skin(26, 9, 4)
        cush.tone(np.clip(.75 - cush.y * .07 + (cush.x % 6 < 1) * .1, 0, 1), pal('3a0a16', '781a2c', 'b03040', 'd86058'), .3)
        cush.a = abs(cush.x - 12.5) + np.maximum(cush.y - 5, 0) * 2 < 13
        slab('cush', cush, (.26, 2.08, .67), .26, pixel=P)
        co = Skin(22, 22, 4)
        Rr = np.hypot(co.x - 10.5, co.y - 10.5)
        co.tone(np.clip(.8 - (co.x + co.y - 21) / 60 - .3 * (abs(Rr - 8) < .8), 0, 1), BRASS, .3)
        co.c[(abs(co.x - 10.5) < 1.6) & (abs(co.y - 10.5) < 5)] = BRASS[1]
        co.a, co.rough[:] = Rr < 11, .16
        self.coin = slab('coin', co, (.26, 2.04, .775), .018, pixel=.0075)
        self.man = Clerk(**{**CAST['boss'][1], 'name': 'sitter'})
        self.lamp('spot', (.26, 1.75, 2.5), None, .04, 48, (1, .80, .46))
        self.lamp('man', (-.2, 1.2, 1.7), (-.45, 2.3, .6), .4, 9, (1, .86, .66), True)
        self.lamp('front', (.6, -.8, 2.6), (0, 1.2, 1.1), .7, 30, (.90, .90, 1))
        self.lamp('back', (0, 2.2, 2.6), (0, 3, 1), .6, 8, (1, .72, .40))
        for o in self.man.objects():
            self.only.objects.link(o)
        self.cone = self.beam('cone', .26, 2.6, 1.5, 2.3, y=1.96, k=.34)
        y, x = np.mgrid[0:120, 0:120] / 120.
        star = np.clip(1 - np.hypot(x - .5, y - .5) * 2, 0, 1) ** 4 + np.clip(1 - abs(x - .5) * 26, 0, 1) * np.clip(1 - abs(y - .5) * 2, 0, 1) ** 2 + np.clip(1 - abs(y - .5) * 26, 0, 1) * np.clip(1 - abs(x - .5) * 2, 0, 1) ** 2
        self.star = shine('star', np.clip(star, 0, 1)[..., None] * A((1, .92, .66)), (.26, 2.0, .86), (.7, .7), 0, flat=True, steps=0)
        self.puff = self.scraps('puff', 120, MARBLE[3].tolist(), (0, 1.2, 1.2), (.6, .08, .6), ((.5, .5, .5), (0, -1.3, .2)), big=2, g=.5, drag=2)

    def safe(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        u = np.interp(t, (0, .10, .95, 1.10, 1.25), (.02, .05, 1.03, .985, 1))
        self.door.rotation_euler = (0, 0, math.radians(-112 * u))
        self.puff(t)
        power(self.cone, .34 * SM((t - .3) / .5))
        tw = max(0, math.sin((t - 1.05) * 6)) * (1.05 < t < 1.57) + max(0, math.sin((t - 2.3) * 6)) * (t > 2.3)
        power(self.star, 1.6 * tw)
        self.star.rotation_euler = (0, t * .8, 0)
        wave = SM((h - 1.80) / .25)
        w = math.sin(h * 14) * .06 * wave
        self.man.look_like(mask=1)
        self.man.pose(at=(-.46, 2.42, .02), yaw=16, hips=.17, lean=4, look=-8 + 22 * SM((h - 1.55) / .2), nod=10 - 12 * SM((h - 1.55) / .2), tilt=6,
                      hands={'L': (.18, -.36, .72), 'R': tuple(A((-.16, -.34, .72)) * (1 - wave) + A((-.32 + w, -.24, 1.34)) * wave)}, points={'R': tuple(A((0, -.8, -.4)) * (1 - wave) + A((w * 3, 0, 1)) * wave), 'L': (0, -.8, -.4)},
                      palms={'R': (0, -1, 0)}, curl={'L': .4, 'R': .15}, feet={'L': (.12, -.36, 0), 'R': (-.12, -.32, 0)})
        p = SM(t / 1.6)
        self.look((.05, -1.15 + 1.35 * p, 1.42 - .16 * p), (.02 - .06 * SM((t - 1.5) / .4), 2.1, 1.02 - .22 * p), 27 + 3 * p, 5, roll=1.0 * math.sin(t * 1.4), focus=float(np.interp(t, (0, .9), (2.4, 2.1))), t=t)


class Face(Eyes):
    """What the person at the counter sees: you, giving up."""
    def build(self):
        slab('wall', bank_wall(N(6), N(4)), (0, 3.6, 0), .05, pixel=P)
        for x in (-1.5, 1.3):
            self.beam(f'cone{x}', x, 2.9, 2.0, 2.6, y=3.0, k=.24)
        top = planks(N(2.6), N(.70), WOOD, 26, 5, wear=.12)
        top.rough[:] = .18
        g = slab('top', top, (0, .10, .80), .05, pixel=P)
        g.rotation_euler = (math.radians(-90), 0, 0)
        self.you = Robber(name='me')
        w = Skin(34, 24, 4)
        w.tone(np.clip(.6 + (w.blotch(6, 3) - .5) * .4 - .3 * ((w.x + w.y * 0) % 33 == 0) - .3 * (w.y == 12), 0, 1), pal('2a140a', '56301a', '855030', 'b47a4c'), .4)
        st = ((w.x < 3) | (w.x > 30) | (w.y < 3) | (w.y > 20)) & ((w.x + w.y) % 3 == 0)
        w.c[st] = pal('e0c090')[0]
        w.c[np.hypot(w.x - 26, w.y - 12) < 2.6] = BRASS[3]
        self.wal = slab('wallet', w, (0, 0, 0), .026, pixel=.0056)
        n = plate(28, 10, pal('1d3b2c', '3a6a4c', '7fae84', 'c9dfb8'), 3, (0, 0), 0, .7)
        self.bill = slab('bill', n, (0, 0, 0), .004, pixel=.0056)
        for o in self.you.objects():
            self.only.objects.link(o)
        self.lamp('desk', (-.45, .35, 1.42), None, .04, 6, (1, .78, .44))
        self.lamp('key', (.7, -.1, 2.1), (0, .95, 1.2), .4, 14, (1, .86, .66))
        self.lamp('face', (0, .0, 1.35), (0, 1, 1.25), .4, 3.4, (1, .92, .84), True)
        self.lamp('rim', (-.6, 1.8, 1.9), (0, 1, 1.2), .3, 16, (.62, .80, 1), True)
        self.lamp('room', (0, 2.2, 2.8), (0, 3.6, 1.2), 1, 26, (1, .76, .46))
        self.thump = self.scraps('thump', 40, MARBLE[4].tolist(), (.10, .52, .86), (.05, .04, .004), ((.35, .25, .25), (0, -.05, .25)), big=1, g=1.2, drag=3)

    def give(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        r = SM((h - .12) / .20)
        m = 1 - SM((h - .34) / .26)
        back = SM((h - .72) / .20)
        put = SM((h - 1.02) / .22)
        eye = 'shut' if .55 < h < .98 or 2.35 < h < 2.44 else 'half' if h < 1.3 else 'open'
        self.you.look_like(mask=m, eye=eye, brow='worry', mouth='press' if h < 1.35 else 'smile')
        rest = A((-.24, -.10, .74))
        R = rest * (1 - r) + A((-.07, -.15 - .10 * m, 1.18 + .38 * (1 - m))) * r
        R = R * (1 - back) + rest * back
        lx = A((.24, -.06, .72)) * (1 - SM((h - .82) / .2)) + A((.12, -.36, 1.06 - .15 * put)) * SM((h - .82) / .2)
        self.you.pose(at=(0, .98, 0), bob=-.012 * back, lean=6 + 4 * put, nod=8 * back - 10 * SM((h - 1.35) / .2), tilt=-6 * SM((h - 1.35) / .2), hands={'R': tuple(R), 'L': tuple(lx)}, points={'R': tuple(A((0, -.1, -1)) * (1 - r * (1 - back)) + A((.2, .1, 1)) * r * (1 - back)), 'L': (0, -1, -.1)}, palms={'L': (0, 0, -1)}, curl={'R': .5, 'L': [.4, .25, .25, .3, .3]})
        w = V((.12 + .0, .98 - .455, .95)).lerp(V((.10, .50, .856)), put)
        self.wal.hide_render = self.bill.hide_render = h < .86
        self.wal.location, self.wal.rotation_euler = w, (math.radians(-72), 0, math.radians(-8))
        self.bill.location, self.bill.rotation_euler = w + V((.01, .10, .034)), (math.radians(-72), 0, math.radians(-8))
        self.thump(t - 1.24)
        self.look((0, -.36 + .12 * SM(t / 3), 1.27), (.0, .98, 1.16 + .02 * SM(t / 3)), 33 + 3 * SM(t / 3), 3, focus=1.24 - .10 * SM(t / 3), shake=.006 * math.exp(-max(t - 1.24, 0) * 9) * (t > 1.24), t=t)


SHOTS = [(0, 1.9, Lobby, 'enter'), (1.9, 3.9, Lobby, 'queue'), (3.9, 6.9, Ticket, 'take'), (6.9, 9.7, Lobby, 'three'), (9.7, 12.2, Desk, 'sigh'), (12.2, 15.0, Vault, 'safe'),
         (15.0, 18.2, Lobby, 'police'), (18.2, 21.4, Face, 'give'), (21.4, 24.5, Lobby, 'all')]


WORDS = [(.98, 1.84, 'NOBODY MOVE!', .20), (6.96, 7.82, 'AFTER YOU,|DEAR.', .20), (15.22, 16.06, 'EVERYBODY|DOWN!', .20), (19.70, 21.25, 'CAN I OPEN|AN ACCOUNT?', .20)]


HALL = (-15, .7)                                              # a stone hall


def cues():
    """Every sound and the moment it belongs to. One clear sound for one thing you see, and nearly silence between them."""
    from soundtrack import bed, cue
    tile = lambda t, i, db=0., **k: cue(t, f'e_tile_{i % 9 + 1}', 'foley', db, cut=.30, label='step', **k)
    mask = lambda t, i, db=0., **k: cue(t, f'e_mask_{i}', 'foley', db, with_=[cue(0, 'cloth_1', 'foley', -6, cut=.35)], label='mask', **k)
    tick = lambda t, i, db=-3.: cue(t, f'tick_{i % 2 + 1}', 'foley', db, label='clock', pan=.3)
    out = [bed(1.2, 15.0, 'room', -52, (.5, .05)), bed(16.1, 24.5, 'room', -52)]
    # one boot, both doors
    out += [cue(.04, 'slam_2', 'hit', 1.5, with_=[cue(.0, 'e_door', 'hit', -3), cue(.14, 'shards_2', 'foley', -6)], label='doors kicked open'),
            tile(.70, 0, -2), cue(.98, 'body_1', 'hit', -6, with_=[cue(0, 'e_tile_2', 'foley', 0, cut=.3)], label='landing'), mask(1.42, 1)]
    # heads turn
    a = 1.9
    out += [tile(a + .40 + .20 * i, i, -3 + .8 * i, pan=-.6 + .3 * i, pitch=(0, 2, 5, -3, -1)[i]) for i in range(5)]
    out += [tick(a + 1.45, 0, -1)]
    # the ticket
    b = 3.9
    out += [tick(b + .45, 1, -2), cue(b + .86, 'tear_2', 'paper', 3, anchor='start', fit_dur=.62, label='ticket'), cue(b + 2.44, 'bell_1', 'chime', 2, label='next, please')]
    # three quick cuts
    c = 6.9
    out += [tile(c + .16, 2, 0), mask(c + 1.52, 2), cue(c + 2.24, 'e_leaves', 'foley', 4, anchor='start', cut=.5, with_=[cue(0, 'leaves_1', 'foley', 0, anchor='start', cut=.6)], label='plant')]
    # the counter
    d = 9.7
    out += [cue(d + .12, 'e_slide', 'paper', 2, cut=.5, with_=[cue(.05, 'flap_2', 'paper', -4, cut=.4)], label='note slides'), cue(d + .95, 'sigh_1', 'foley', 0, cut=1.9, label='sigh'), mask(d + 1.68, 3)]
    # the safe
    e = 12.2
    out += [cue(e + .10, 'e_creak', 'foley', 0, anchor='start', cut=.9, label='safe turns'),
            cue(e + 1.03, 'slam_1', 'hit', 1, with_=[cue(0, 'e_vault', 'hit', -4), cue(0, 'clang_2', 'foley', 0)], label='safe shuts'), cue(e + 1.36, 'coin_1', 'coin', 1, pan=.3, label='one coin')]
    # the police
    f = 15.0
    out += [cue(f + .04, 'slam_3', 'hit', 0, label='doors again'), cue(f, 'siren_1', 'hit', -7, anchor='start', cut=1.12, fade_in=.02, fade_out=.04, label='siren'),
            tick(f + 1.55, 0, -1), tick(f + 2.10, 1, -1), mask(f + 2.64, 4, 1)]
    # you give up
    g = 18.2
    out += [mask(g + .42, 2, 0), cue(g + 1.0, 'sigh_2', 'foley', -1, cut=.55, fade_out=.08, label='sigh'), cue(g + 1.24, 'e_slap', 'hit', -1, label='hand on the counter'), tick(g + 2.0, 0), tick(g + 2.7, 1)]
    # every head
    k = 21.4
    out += [cue(k + .62, 'gasps_3', 'foley', 4, label='everybody gasps'),
            cue(k + 1.14, 'e_tile_1', 'foley', 2, cut=.3, with_=[cue(.04, 'e_tile_2', 'foley', 0, cut=.3, pitch=-3), cue(.09, 'e_tile_3', 'foley', -2, cut=.3, pitch=3)], label='they turn'), mask(k + 2.68, 1, 2)]
    return out
