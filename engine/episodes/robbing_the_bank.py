"""Everyone's robbing the bank: you pull down your mask, and so has everybody else."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np
from mathutils import Vector as V

import cutouts
import folk
import pace
import props
import voice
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
        s.c[:], s.glow[:] = pal('f2ece2')[0] * (1 - .22 * np.clip(abs(x) * 1.2 + y * .5 - .7, 0, 1))[..., None], .30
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


def shell(m, slide=False):
    """The mask as a bent sheet. m: 0 up on the hair, 1 down over the face."""
    a = np.radians(np.linspace(-72, 72, 9))
    g = A([[(k * .155 * math.sin(q), -k ** .5 * .176 * math.cos(q) + .012, z) for q in a] for z, k in ROWS])
    c = A([0, .012, .150])
    g = c + (g - c) * (1 + A([.05, .14, .04]) * m)            # out in front of the fringe, or hair pokes through the mask
    if slide:
        return g + A([0, .012 * (1 - m), .22 * (1 - m)])
    q = (g - c) * (1 + .16 * (1 - m))
    return q @ turn_m((1, 0, 0), -86 * (1 - m)).T + c


class Robber(props.Holder):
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


# ---------- what they carry ----------
def handbag():
    """Hers. The knitting comes along to every robbery."""
    s = Skin(26, 34, 3)
    x, y = s.x, s.y
    body = (y > 15) & (abs(x - 12.5) < 11 - (y < 18) * 1.5)
    strap = (abs(np.hypot((x - 12.5) / 7.5, (y - 15) / 13) - 1) < .13) & (y < 16)
    s.tone(np.clip(.7 - (y - 15) / 30 + (s.blotch(5, 3) - .5) * .4, 0, 1), pal('2a140a', '5a2c14', '8f4a22', 'c0743a'), .4)
    s.a = body | strap
    s.c[body & (abs(x - 12.5) < 2) & (y > 20) & (y < 24)] = BRASS[4]
    yarn = np.hypot(x - 9, y - 13) < 5.6
    s.a |= yarn
    s.c[yarn] = pal('d8385a')[0] * (1 - .35 * ((x + y) % 3 == 0))[yarn][:, None]
    for x0, k in ((12, .38), (16, -.22)):
        n = (abs(x - x0 - (15 - y) * k) < .8) & (y < 16) & (y > 1)
        s.a |= n
        s.c[n] = pal('fff0cf')[0]
        s.c[n & (y < 4)] = pal('3fa8a4')[0]
    return s


def lolly():
    s = Skin(13, 26, 3)
    r, a = np.hypot(s.x - 6, s.y - 6), np.arctan2(s.y - 6, s.x - 6)
    s.a = (r < 6.2) | (abs(s.x - 6) < .8) & (s.y > 11)
    s.c[:] = pal('fff4e4')[0]
    s.c[(r < 6.2) & ((a * 3 / np.pi + r * .45) % 2 < 1)] = pal('ff3f6c')[0]
    return s


def sandwich():
    s = Skin(20, 13, 3)
    x, y = s.x, s.y
    s.a = (x > 0) & (x < 19) & (y < 12) & (y > abs(x - 9.5) * .12)
    s.tone(np.clip(.75 - y / 24, 0, 1), pal('8a5a24', 'c8924a', 'ecc684', 'fbe6b8'), .3)
    s.c[(y == 4) | (y == 5)], s.c[y == 6], s.c[y == 7] = pal('5fae4a')[0], pal('e8503a')[0], pal('ffd25a')[0]
    s.a &= np.hypot(x - 19, y - 3) > 4.4                          # one bite is gone
    return s


def sack():
    """For the money. Empty."""
    s = Skin(24, 34, 5)
    x, y = s.x, s.y
    wide = np.where(y < 5, 5, np.where(y < 8, 3.4, 5 + np.sqrt(np.clip(y - 8, 0, 26)) * 1.05))
    s.a = abs(x - 11.5 + np.sin(y * .5) * .8) < wide
    s.tone(np.clip(.62 - (y / 34) * .3 + (s.blotch(4, 3) - .5) * .7, 0, 1), pal('4a3a24', '7a6340', 'a88d60', 'd4bc8c'), .4)
    s.c[(y > 5) & (y < 8)] = pal('5a2c14')[0]
    return props.text(s, ['$'], 12, 15, pal('2a1c10')[0], big=1)


THINGS = {'gran': (('bag', handbag),), 'kid': (('pop', lolly),), 'guard': (('lunch', sandwich),), 'boss': (('sack', sack),)}


def make(k, **q):
    def person():
        things = {n: slab(f'{k}_{n}', f(), (0, 0, 0), .014, pixel=.0165 if n == 'lunch' else .0105) for n, f in THINGS.get(k, ())}
        return CAST[k][0](**{**CAST[k][1], **q}, things=things)
    return person


TALK = ('press', 'ah', 'ee', 'oo')
said = lambda name, rest='press': voice.mouth(FILM, LINES[NAMES[name]], 0, rest)
talks = lambda name: said(name) != 'press'                    # behind a mask you only see that somebody moves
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
BAG = {'bag': ((.27, -.10, .36), 40, 0)}
KNIT = {'bag': ((.02, -.36, .74), 40, 0)}
GRAN = {**{k: ({**q, 'held': BAG if k not in ('front', 'nod') else {'bag': ((.34, .05, 0), 0, 0)}}, f) for k, (q, f) in CROWD.items()},
        'after': (S(yaw=-34, lean=8, nod=8, hands={'L': (.46, -.10, 1.00), 'R': (-.20, -.14, .82)}, points={'L': (1, -.1, .1)}, palms={'L': (0, -.3, 1)}, curl={'L': .1, 'R': .9}, feet={'L': (.10, 0, 0), 'R': (-.10, .06, 0)}, held={'bag': ((-.20, -.16, .44), 34, 0)}), S(mask=1)),
        'after2': (S(yaw=-34, lean=16, nod=16, hands={'L': (.47, -.12, .92), 'R': (-.20, -.16, .80)}, points={'L': (1, -.1, 0)}, palms={'L': (0, -.3, 1)}, curl={'L': .1, 'R': .9}, feet={'L': (.10, 0, 0), 'R': (-.10, .06, 0)}, held={'bag': ((-.20, -.18, .42), 34, 0)}), S(mask=1)),
        # a queue is a queue: one finger up, very kind
        'tell0': (S(yaw=-44, look=4, lean=5, nod=2, tilt=6, hands={'L': (.37, -.12, 1.16), 'R': (-.20, -.14, .82)}, points={'L': (0, -.1, 1)}, palms={'L': (0, -1, 0)}, curl={'L': [.7, .04, .9, .9, .9], 'R': .9}, held={'bag': ((-.20, -.16, .44), 44, 0)}), S(mask=1)),
        'tell1': (S(yaw=-44, look=4, lean=9, nod=10, tilt=-5, hands={'L': (.38, -.18, 1.09), 'R': (-.20, -.14, .81)}, points={'L': (0, -.3, 1)}, palms={'L': (0, -1, 0)}, curl={'L': [.7, .04, .9, .9, .9], 'R': .9}, held={'bag': ((-.20, -.17, .43), 44, 0)}), S(mask=1)),
        'sweet0': (S(yaw=52, look=6, lean=12, nod=-2, tilt=7, hands={'L': (.12, -.32, .92), 'R': (-.08, -.32, .92)}, points={'L': (-.7, -.4, .2), 'R': (.7, -.4, .2)}, curl={'L': .6, 'R': .6}, held={'bag': ((.02, -.36, .52), -52, 0)}), S(mask=1)),
        'sweet1': (S(yaw=52, look=6, lean=17, nod=6, tilt=-4, hands={'L': (.12, -.34, .90), 'R': (-.08, -.34, .90)}, points={'L': (-.7, -.4, .2), 'R': (.7, -.4, .2)}, curl={'L': .6, 'R': .6}, held={'bag': ((.02, -.38, .50), -52, 0)}), S(mask=1))}
pop = lambda x, y, z, t: {'pop': ((x, y, z), t, 0)}
KID = {**{k: ({**q, 'hands': {**q['hands'], 'R': (-.26, -.16, .98)}, 'curl': {'R': .85}, 'points': {'R': (0, -.6, .8)}, 'held': pop(-.26, -.20, .98, -q['yaw'])}, f) for k, (q, f) in CROWD.items()},
       'up0': (S(yaw=-52, look=2, lean=-6, nod=-22, hands={'L': (.26, -.04, .74), 'R': (-.10, -.32, 1.02)}, points={'R': (0, -.4, 1)}, curl={'R': .85, 'L': .8}, held=pop(-.10, -.36, 1.02, 52)), S(mask=1)),
       'up1': (S(yaw=-52, look=2, lean=2, nod=-14, tilt=7, bob=.012, hands={'L': (.26, -.04, .80), 'R': (-.08, -.42, 1.12)}, points={'R': (0, -.7, .8)}, curl={'R': .85, 'L': .8}, held=pop(-.08, -.46, 1.12, 52)), S(mask=1))}
BOSS = {k: ({**q, 'held': {'sack': ((-.25, -.08, .34), -q['yaw'], 0)}} if k not in ('front', 'nod') else q, f) for k, (q, f) in CROWD.items()}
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
    **{f'shout_{m}': (S(yaw=6, lean=10, hips=.60, hands={'L': (.34, -.20, 1.30), 'R': (-.10, -.44, 1.18)}, points={'R': (0, -1, 0), 'L': (.2, -.2, 1)}, palms={'L': (0, -1, 0)}, curl={'R': [.6, 0, .9, .9, .9], 'L': .1}, feet={'L': (.18, -.20, 0), 'R': (-.18, .10, 0)}), S(mask=None, eye='open', brow='angry', mouth='scream' if m == 'ah' else m)) for m in TALK},
    **{f'quiet_{m}': (S(yaw=8, look=6, lean=9, nod=2, tilt=9, hands={'L': (.24, -.05, .72), 'R': (-.17, -.25, 1.15)}, points={'R': (.1, -.2, 1)}, palms={'R': (1, -.2, 0)}, curl={'R': .08}), S(mask=None, eye='aside', brow='up', mouth=m)) for m in TALK},
    'left': (S(yaw=4, look=-44, hands=HANG), S(mask=None, eye='wide', brow='worry', mouth='press')),
    'right': (S(yaw=4, look=44, hands=HANG), S(mask=None, eye='wide', brow='worry', mouth='press')),
    'plain': (S(yaw=4, hands=HANG), S(mask=None, eye='open', brow='calm', mouth='press')),
    'pull0': (S(yaw=4, nod=4, hands=up(1.50, -.18), points=TUG, curl={'R': .6}), S(mask=.25, eye='shut', brow='calm', mouth='press')),
    'pull1': (S(yaw=4, nod=4, hands=up(1.36, -.27), points=TUG, curl={'R': .6}), S(mask=.62)),
    'pull2': (S(yaw=4, nod=6, hands=up(1.18, -.26), points=TUG, curl={'R': .6}), S(mask=1)),
    'done': (S(yaw=4, hands=HANG), S(mask=1)),
    'want': CROWD['want'], 'want2': CROWD['want2']}
LUNCH = {'lunch': ((.10, -.31, 1.05), -8, 0)}
eats = lambda **q: {**S(yaw=8, hands={'L': (.12, -.27, 1.04), 'R': (-.24, -.05, .72)}, points={'L': (-.5, -.5, .6)}, curl={'L': .55}, held=LUNCH), **q}
GUARD = {**COP, 'chew0': (eats(nod=8, look=12), S(mask=None, eye='half', brow='calm', mouth='oo', more=('blush',))), 'chew1': (eats(nod=6, look=12), S(mask=None, eye='half', brow='calm', mouth='press', more=('blush',))),
         **{f'break_{m}': (eats(look=24, tilt=6, nod=-2, hands={'L': (.20, -.30, .90), 'R': (-.24, -.05, .72)}, held={'lunch': ((.20, -.36, .98), -8, 0)}), S(mask=None, eye='half', brow='calm', mouth=m)) for m in TALK},
         **{k: (eats(nod=4, hands={'L': (.12, -.27, 1.00), 'R': COP[k][0]['hands']['R']}, points={'L': (-.5, -.5, .6), 'R': (.2, .1, 1)}, curl={'L': .55, 'R': .6}, held={'lunch': ((.10, -.31, 1.01), -8, 0)}), COP[k][1]) for k in ('pull0', 'pull1', 'pull2')},
         'lunchtime': (eats(nod=4, hands={'L': (.12, -.27, 1.00), 'R': (-.24, -.05, .72)}, held={'lunch': ((.10, -.31, 1.01), -8, 0)}), S(mask=1))}


# ---------- the room ----------
def bank_wall(w, h):
    """Warm stone above, green panels below, brass lines between."""
    s = Skin(w, h, 3)
    x = s.x % 92
    row = s.y // 44
    bx = (s.x + (row % 2) * 46) // 92                         # blocks, laid like bricks, each cut from another stone
    X, Y, r = (s.x + (row % 2) * 46) % 92, s.y % 44, np.random.default_rng(4)
    k, tilt, off = (r.random((row.max() + 1, bx.max() + 1))[row, bx] for _ in range(3))
    vein = abs(X * (.35 + tilt * .8) - Y + 40 * off - 14 + np.sin(X * .16 + off * 9) * 3.2 + (s.blotch(5, 8) - .5) * 5) < .8
    v = .54 + (k - .5) * .20 + (s.blotch(60, 4) - .5) * .10 - .26 * ((Y == 0) | (X == 0)) + .14 * ((Y == 1) | (X == 1)) - .10 * (Y == 43) - .16 * vein * (k > .35)
    s.tone(np.clip(v, 0, 1), MARBLE, .4)
    s.tone(np.clip(.72 - abs(s.y % 9 - 4) * .10 + (s.x % 18 < 2) * .2, 0, 1), BRASS, .3, (s.y > h - 262) & (s.y < h - 253))      # a brass line above the heads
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
    mood = 1.4, 1.2, .55
    colors = ('1a1012', 'a9713a', 'ffe6b0', .18)
    who = {}

    def more(self):
        self.pics = {k: cutouts.sprites(f'bank7_{k}', make(k, far=True), q) for k, q in self.who.items()}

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
    who = {'you': YOU, 'gran': GRAN, 'boss': BOSS, 'teal': CROWD, 'kid': KID, 'chief': COP, 'guard': GUARD}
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
        # the best ones hang on the wall. Nobody can tell them apart
        def photo(month):
            q = Skin(46, 56, 4)
            q.tone(np.clip(.6 + (q.blotch(8, 3) - .5) * .4 - .2 * q.y / 56, 0, 1), pal('1c3a5a', '2f5f86', '5a93b4'), .4)
            m = flat_mask()
            j, i = np.nonzero(m.a)
            q.c[j + 9, i + 10] = m.c[j, i]
            rim = (q.x < 3) | (q.x > 42) | (q.y < 3) | (q.y > 52)
            q.c[rim] = BRASS[3]
            q.c[(q.y > 41) & ~rim] = MARBLE[4]
            return props.text(q, [month], 23.5, 40, INK)
        for x0 in (-1.62, 4.35):
            slab('best', writing(['ROBBER OF', 'THE MONTH'], 1, 74, 32, ink=BRASS[4], ground=GREEN[:3], light=.4), (x0, 1.10, 2.02), .03, pixel=P)
            for k, m in enumerate(('MAY', 'JUNE', 'JULY')):
                slab('photo', photo(m), (x0 + (k - 1) * .60, 1.10, 1.28), .03, pixel=P)
        # leaflets nobody reads
        stand = Skin(40, 104, 3)
        stand.a = (abs(stand.x - 19.5) < 2) | (stand.y < 70) & (stand.y % 24 > 3) & (abs(stand.x - 19.5) < 18) | (stand.y > 99) & (abs(stand.x - 19.5) < 12)
        stand.tone(np.clip(.6 + (stand.blotch(6, 3) - .5) * .3, 0, 1), BRASS, .3)
        for i in range(6):
            q = (stand.y < 70) & (stand.y % 24 > 5) & (abs(stand.x - (11 if i % 2 else 28)) < 7) & (stand.y // 24 == i // 2)
            stand.c[q] = pal('d8705a', '3f8090', 'e9dfc8', '8fbf7a', 'f2ad1f', '8d78bd')[i]
            stand.c[q & (stand.y % 6 == 0)] = INK
        slab('leaflets', stand, (6.95, .80, 0), .08, pixel=P)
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
            self.actors[k] = Actor(self, k, {q: self.pics[src][q] for q in (CROWD if k == 'boss2' else ('shout_press', 'shout_ah', 'left', 'right', 'plain', 'done', 'want', 'want2'))})
        self.you = Actor(self, 'you', self.pics['you'])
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
        self.burst = .5 * math.exp(-t * 26)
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
        """One head after the other, from the far end to the one right in front of you."""
        self.base(np.interp(t, (0, 1.1), (5.2, 2.2)))
        self.swing(1)
        h = math.floor(t * 12 + 1e-6) / 12
        for i, (k, x, _) in enumerate(self.LINE):
            at = .14 + .17 * (4 - i)
            pose = ('back', 'back2')[int(h * 3 + i) % 2] if t < at else 'stare' if t < 1.05 or i else 'tell1' if talks('queue') and int(h * 5) % 2 else 'tell0'
            pose = 'tilt' if i and t > 1.3 + .2 * i and i != 2 else pose
            hop = .05 * math.sin(math.pi * np.clip((t - at) / .16, 0, 1))
            self.person(k, pose, x, .10 if i else -.02, hop)
        self.you.show('point' if t < 1.0 else 'limp', 1.12, y=-.05)
        self.follow(np.interp(t, (0, .95), (5.0, 2.15)), .0)
        u, v = SM(t / 1.05), SM((t - .95) / 1.6)
        cx = 4.75 - 2.95 * u + .10 * v
        d = 3.75 - .35 * math.sin(math.pi * u) - .85 * v
        self.look((cx + .25 * (1 - u), -d, 1.12), (cx, .2, 1.08 + .05 * v), 35, 3.2, roll=2.5 * math.sin(math.pi * u), focus=d + .1, t=t)

    def small(self, t):
        """You look down. It looks up."""
        self.base(3.8)
        h = math.floor(t * 12 + 1e-6) / 12
        self.person('boss', 'tilt', 4.42, .35)
        self.person('kid', 'up1' if talks('first') and int(h * 6) % 3 else 'up0', 3.80, 0)
        self.you.show('limp', 3.02, y=-.05)
        self.follow(3.7, 0, -.3)
        self.look((3.72, -2.5 + .35 * SM(t / 1.5), .50), (3.62, .1, .86), 36, 2.8, roll=-2, focus=2.4 - .35 * SM(t / 1.5), t=t)

    def after(self, t):
        h = math.floor(t * 12 + 1e-6) / 12
        self.base(1.9)
        self.person('boss', 'tilt', 3.05, .30)
        self.person('gran', 'after2' if talks('after') and int(h * 4) % 2 == 0 else 'after', 2.35, .05)
        self.you.show('ticket', 1.52, y=.0)
        self.follow(2.2, 0)
        self.look((2.1, -3.0 + .25 * t, 1.16), (1.95, .2, 1.12), 38, 2.8, roll=1.5, t=t)

    def lunch(self, t):
        """The guard has seen you. He has also seen the clock."""
        h = math.floor(t * 12 + 1e-6) / 12
        self.base(-1.7)
        PULL = 1.68
        q = t - PULL
        pose = f'chew{int(h * 6) % 2}' if t < .14 else f"break_{said('brk')}" if q < 0 else 'pull0' if q < .14 else 'pull1' if q < .24 else 'pull2' if q < .38 else 'lunchtime'
        self.person('guard', pose, -1.72, .45)
        self.follow(-1.40, .10)
        self.level('fill', 1.9)                                   # the cap keeps the light off the face
        self.look((-1.58, -1.95 + .30 * SM(t / 2.3), 1.40), (-1.64, .45, 1.38), 37, 2.4, roll=-1.5, t=t)

    def police(self, t):
        """Three seconds of shouting. Then he sees the queue."""
        self.base(0)
        h = math.floor(t * 12 + 1e-6) / 12
        u = np.interp(t, (.0, .16, .30, .45), (.10, 1.06, .96, 1))
        self.swing(u)
        self.burst = .35 * math.exp(-t * 26)
        self.level('door', 1)
        power(self.ray, .22 * min(u, 1))
        self.chips(t + .02)
        on = int(pace.now(t) * 5) % 2
        self.level('red', on)
        self.level('blue', 1 - on)
        self.level('a', .45)
        self.level('b', .45)
        self.level('fill', .3)
        self.level('door', .6)
        y = 1.5 - 1.75 * SM(t / .34)
        PULL = 3.80
        look = f"shout_{said('down')}" if t < 1.68 else 'left' if t < 2.02 else 'right' if t < 2.40 else f"quiet_{said('long')}" if t < PULL else 'pull0' if t < PULL + .20 else 'pull1' if t < PULL + .34 else 'pull2' if t < PULL + .50 else 'done'
        self.person('chief', look, .0, y, .02 * abs(math.sin(h * 20)) * (t < .4))
        side = ('shout_ah' if int(h * 8) % 2 else 'shout_press') if t < 1.5 else 'plain' if t < PULL + .16 else 'done'
        self.person('cop1', side, -.66, y + .62)
        self.person('cop2', side, .66, y + .62, left=True)
        pose = 'nod' if 4.30 < t < 4.46 else 'front'
        self.person('gran', pose, -1.02, -1.10)
        self.person('teal', pose, 1.04, -1.05)
        self.follow(0, y)
        push = SM((t - 1.7) / 2.0)
        self.look((.12, -3.9 + 1.15 * push, .92 + .30 * push), (0, .2, 1.22 + .04 * push), 34 + 6 * push, 3, roll=-3 * (1 - SM(t / .5)), focus=3.65 - 1.15 * push, shake=.04 * math.exp(-t * 8), t=t)

    def all(self, t):
        """Slowly, along the masks. They all look at the same thing: you."""
        self.base(6.8)
        h = math.floor(t * 12 + 1e-6) / 12
        MASK = 3.42
        for i, (k, x, y) in enumerate((('boss2', 4.30, .42), ('teal', 4.86, -.02), ('guard', 5.30, .50), ('boss', 5.72, .02), ('chief', 6.22, .22), ('kid', 6.34, -.30), ('gran', 6.86, .02))):
            near = t > MASK + .1 + .04 * (6 - i)
            pose = ('sweet1' if talks('nobody2') and int(h * 4) % 2 else 'sweet0') if k == 'gran' and not near else 'want2' if near else 'want'
            self.person(k, pose, x + .10 * near, y, .006 * math.sin(h * 2.2 + i * 1.7))
        m = t - MASK
        k = 'uh' if t < 2.15 else 'uh2' if m < 0 else 'slow0' if m < .26 else 'slow1' if m < .42 else 'slow2'
        self.you.show(k, 7.72, y=-.20)
        u, v = SM(t / 2.3), SM((t - 2.2) / 1.6)
        cx = 4.75 + 2.32 * u + .22 * v
        self.follow(cx + .1, -.1)
        d = 2.55 + .15 * u - .30 * v
        self.look((cx - .22 * (1 - u) + .12 * v, -d, 1.20), (cx, .1, 1.05 + .05 * v), 36, 3.0, focus=d + .1, roll=1.5 * (1 - u), t=t)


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
        """Number thirteen, please. You are ninety-four."""
        h = math.floor(t * 12 + 1e-6) / 12
        g = SM((h - .95) / .32)                                    # reach
        tear = SM((h - 1.38) / .12)
        up_ = SM((h - 1.48) / .34)                                  # up to your eyes
        down = SM((h - 3.24) / .30)
        spot, eye = V((-.18, .88, .86)), V((.015, .40, 1.265))
        p = spot.lerp(eye, up_) + V((.06, .02, -.16)) * down
        hp = V((.42, .52, .72)).lerp(spot, g) if up_ == 0 else p
        self.reach(self.me, (hp.x + .030, hp.y - .015, hp.z - .010), (.20, -.30, -.16), (-.35, .8, .5), (-.7, .1, -.3), [.35, .5, .55, .6, .7])
        self.paper.hide_render = g < .98
        self.paper.location = p + V((-.012, -.002, -.155 + .02 * (1 - tear))).lerp(V((-.060, .014, -.045)), up_)      # it hangs, then it stands in your hand
        self.paper.rotation_euler = (math.radians(-6 + 5 * math.sin(h * 7) * up_), math.radians(-7 + 3 * math.sin(h * 5)), math.radians(6))
        for i, o in enumerate(self.led):
            o.hide_render = i != (t > .10)
        look = V((0, 1.8, 1.86)).lerp(V((0, 1.8, 1.60)), SM((t - .40) / .40)).lerp(V((-.06, 1.2, 1.12)), SM((t - .95) / .35)).lerp(V((.01, 1.0, 1.21)), SM((t - 1.46) / .30)).lerp(V((0, 1.8, 1.96)), SM((t - 3.16) / .35))
        end = SM((t - 3.2) / .4)
        self.look((0, -.40 + .35 * SM(t / .9) + .12 * end, 1.32), look, 27 + 5 * end, 5, roll=2 * math.sin(t * 1.2), focus=float(np.interp(t, (1.0, 1.25, 1.48, 1.78, 3.2, 3.5), (1.8, .95, .9, .42, .42, 1.7))), t=t)


STEEL_ = pal('172132', '2d3b52', '50647c', '8296a8', 'c0ced4')


class Desk(Eyes):
    """The person at the counter has seen this before."""
    def build(self):
        slab('wall', bank_wall(N(5), N(3.6)), (0, 1.9, .3), .05, pixel=P)
        slab('skirt', plate(N(5), N(1.1), GREEN, 4, (0, 0), .2, .6), (0, 1.88, -.8), .05, pixel=P)      # no grey nothing under the counter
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
        # a pen on a chain, so that nobody steals it
        pen = Skin(6, 42, 3)
        pen.a = (abs(pen.x - 2.5) < 2) | (pen.y > 38) & (abs(pen.x - 2.5) < 1)
        pen.tone(np.clip(.7 - pen.x * .1, 0, 1), NAVY, .3)
        pen.c[(pen.y > 9) & (pen.y < 12)] = BRASS[3]
        o = slab('pen', pen, (-.40, .40, .90), .012, pixel=.0045)
        o.rotation_euler = (math.radians(-22), math.radians(16), 0)
        for i in range(12):
            u = i / 11
            c = Skin(3, 3, 1)
            c.c[:], c.rough[:] = BRASS[3 + i % 2], .2
            slab('link', c, (-.35 - .02 * u, .41 + .34 * u, 1.08 - .24 * u - .09 * math.sin(math.pi * u)), .008, pixel=.0045)
        slab('stamp', props.notice(('WE CARE',), 'c8302e', 'fff0cf'), (.47, .74, .86), .02, pixel=.0055)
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
        """She looks at the note. She looks at you. She has had a long day."""
        h = math.floor(t * 12 + 1e-6) / 12
        BREATH, WORDS_, MASK = 1.95, 3.0, 4.86
        s = SM((h - BREATH) / .30) * (1 - SM((h - BREATH - .55) / .30))        # one long breath
        r = SM((h - MASK + .30) / .26)
        m = SM((h - MASK) / .20)
        back = SM((h - MASK - .25) / .20)
        blink = 1.30 < h < 1.42
        eye = 'open' if h < .55 else 'half' if h < BREATH else 'shut' if h < BREATH + .75 else 'half'
        down = SM((h - .45) / .15) * (1 - SM((h - .95) / .15))       # reads it
        talk = said('came')
        self.cl.look_like(mask=m, eye='shut' if blink or .5 < h < .95 else eye, brow='up' if h < .5 else 'calm' if h < WORDS_ else 'sad', mouth='press' if h < BREATH else 'oh' if h < BREATH + .6 else talk)
        z = 1.56 - .38 * m
        R = A((-.20, -.20, .92)) * (1 - r) + A((-.07, -.15 - .10 * m, z)) * r
        R = R * (1 - back) + A((-.20, -.20, .92)) * back
        lift = .035 * (talk != 'press') * (h > WORDS_)
        self.cl.pose(at=(0, 1.12, -.06), lean=6 - 8 * s, bob=.022 * s - .010 * r, nod=6 - 14 * s + 14 * down, tilt=8 * (1 - r) * SM((h - WORDS_ + .2) / .25), hands={'L': (.24, -.24, .94 + lift), 'R': tuple(R)},
                     points={'R': tuple(A((0, -1, -.1)) * (1 - r * (1 - back)) + A((.2, .1, 1)) * r * (1 - back)), 'L': (.2, -1, .1)}, palms={'L': (0, 0, 1 if lift else -1)}, curl={'L': .15 if lift else .3, 'R': .35 + .3 * r})
        g = SM(h / .30)
        away = SM((h - 1.50) / .35)
        n = V((.10, .28, .857)).lerp(V((.0, .60, .857)), g)
        self.note.hide_render = False
        self.note.location, self.note.rotation_euler = n, (math.radians(-80), 0, math.radians(5 - 8 * g))
        self.reach(self.me, (n.x + .07 + .28 * away, n.y + .03 - .30 * away, .888), (.22, -.32, .10), (-.35, 1, -.10), (0, 0, -1), [.2, .1, .15, .2, .25])
        p = SM((t - .4) / 4.4)
        self.look((0, -.18 + .30 * p, 1.30 - .03 * p), (0, 1.1, 1.13 + .06 * SM((t - .5) / .6)), 30 + 5 * p, 4, focus=float(np.interp(t, (.2, .6), (.80, 1.22))) - .24 * p, roll=.8 * math.sin(t * 1.5), t=t)

    def lean(self, t):
        """Suddenly she is very friendly."""
        h = math.floor(t * 12 + 1e-6) / 12
        self.note.hide_render = True
        u = SM(h / .22)
        self.cl.look_like(mask=0, eye='happy' if h > .12 else 'wide', brow='up', mouth=said('much', 'smile'), more=('blush',))
        self.cl.pose(at=(0, 1.12 - .06 * u, -.06), lean=8 + 14 * u, nod=-4 - 6 * u, tilt=6 * math.sin(h * 5), hands={'L': (.10, -.42, .98), 'R': (-.10, -.42, .98)}, points={'L': (-.7, -.5, .5), 'R': (.7, -.5, .5)}, palms={'L': (-.5, .6, 0), 'R': (.5, .6, 0)}, curl={'L': .5, 'R': .5})
        self.reach(self.me, (.42, .30, .86), (.22, -.32, .10), (-.35, 1, -.10), (0, 0, -1), .2)
        self.look((0, .02 + .10 * SM(t / 1.4), 1.26), (0, 1.0, 1.15), 33, 4, focus=.86 - .10 * SM(t / 1.4), t=t)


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
        tw = max(0, math.sin((t - 1.05) * 6)) * (1.05 < t < 1.57) + max(0, math.sin((t - 2.9) * 6)) * (t > 2.9)
        power(self.star, 1.6 * tw)
        self.star.rotation_euler = (0, t * .8, 0)
        see = SM((h - 1.75) / .20)
        wave = SM((h - 2.20) / .20)
        w = .03 * math.sin(h * 9) * wave
        tell = talks('halves')
        self.man.look_like(mask=1)
        self.man.pose(at=(-.46, 2.42, .02), yaw=16, hips=.17, lean=4 + 6 * wave, look=-8 + 22 * see, nod=10 - 14 * see + 5 * tell, tilt=6 + 8 * wave,
                      hands={'R': (-.16, -.34, .72), 'L': tuple(A((.18, -.36, .72)) * (1 - wave) + A((.36 + w, -.36, .90)) * wave)}, points={'L': tuple(A((0, -.8, -.4)) * (1 - wave) + A((1, -.35, -.05)) * wave), 'R': (0, -.8, -.4)},
                      palms={'L': (0, -.3, -1)}, curl={'R': .4, 'L': [.6, .05 + .3 * (1 - wave), .4 + .5 * wave, .4 + .5 * wave, .4 + .5 * wave]}, feet={'L': (.12, -.36, 0), 'R': (-.12, -.32, 0)})
        p = SM(t / 1.6)
        self.look((.05, -1.15 + 1.35 * p, 1.42 - .16 * p), (.02 - .06 * SM((t - 1.5) / .4), 2.1, 1.02 - .22 * p), 27 + 3 * p, 5, roll=1.0 * math.sin(t * 1.4), focus=float(np.interp(t, (0, .9), (2.4, 2.1))), t=t)


class Face(Eyes):
    """What the person at the counter sees: you, giving up."""
    def build(self):
        slab('wall', bank_wall(N(6), N(4)), (0, 3.6, 0), .05, pixel=P)
        self.floor(0, 6, .3, 3.4)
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

    def body(self, h, m, r, back, put, lift=0., **q):
        rest = A((-.24, -.10, .74))
        R = rest * (1 - r) + A((-.07, -.15 - .10 * m, 1.18 + .38 * (1 - m))) * r
        R = R * (1 - back) + rest * back
        g = SM((h - .72) / .25)
        lx = A((.24, -.06, .72)) * (1 - g) + A((.12, -.36, 1.06 - .15 * put)) * g
        self.you.pose(at=(0, .98, 0), hands={'R': tuple(R + A((.10, -.12, .30)) * lift), 'L': tuple(lx)}, points={'R': tuple(A((0, -.1, -1)) * (1 - max(r * (1 - back), lift)) + A((.6, .1, .8)) * max(r * (1 - back), lift)), 'L': (0, -1, -.1)},
                      palms={'L': (0, 0, -1)}, curl={'R': .5 + .4 * lift, 'L': [.4, .25, .25, .3, .3]}, **q)
        w = V((.12, .525, .95)).lerp(V((.10, .50, .856)), put)
        self.wal.hide_render = self.bill.hide_render = g < .15
        self.wal.location, self.wal.rotation_euler = w, (math.radians(-72), 0, math.radians(-8))
        self.bill.location, self.bill.rotation_euler = w + V((.01, .10, .034)), (math.radians(-72), 0, math.radians(-8))

    def give(self, t):
        """The mask comes off. The wallet goes down. Can I open an account?"""
        h = math.floor(t * 12 + 1e-6) / 12
        r, m, back, put = SM((h - .05) / .18), 1 - SM((h - .22) / .24), SM((h - .56) / .20), SM((h - .98) / .18)
        eye = 'shut' if .42 < h < .95 or 2.42 < h < 2.52 else 'half' if h < 1.2 else 'wet'
        self.you.look_like(mask=m, eye=eye, brow='sad', mouth='frown' if h < 1.15 else said('account', 'smile'))
        ask = SM((h - 1.2) / .2)
        self.body(h, m, r, back, put, bob=-.012 * back, lean=6 + 4 * put, nod=10 * back - 12 * ask, tilt=-7 * ask)
        self.thump(t - 1.12)
        p = SM(t / 3.2)
        self.look((0, -.36 + .18 * p, 1.27), (.0, .98, 1.16 + .03 * p), 33 + 3 * p, 3, focus=1.24 - .16 * p, shake=.006 * math.exp(-max(t - 1.12, 0) * 9) * (t > 1.12), t=t)

    def proud(self, t):
        """All my savings. Then nobody says anything."""
        h = math.floor(t * 12 + 1e-6) / 12
        FALLS = 1.28
        up_, sink = SM(h / .12), SM((h - FALLS) / .22)
        self.you.look_like(mask=0, eye='happy' if h < FALLS - .12 else 'open' if h < FALLS else 'aside', brow='up' if h < FALLS else 'sad', mouth=said('savings', 'laugh' if h < FALLS - .05 else 'smile' if h < FALLS + .1 else 'press'), more=('blush',) if h > FALLS else ())
        self.body(9 + h, 0, 1, 1, 1, lift=up_ * (1 - sink), bob=.016 * up_ * (1 - sink) - .014 * sink, lean=4 - 4 * up_ + 5 * sink, nod=-8 + 14 * sink, tilt=5 - 5 * sink)
        self.thump(0)
        p = SM(t / 1.9)
        self.look((0, -.14 + .10 * p, 1.26), (.0, .98, 1.20), 36, 3, focus=1.04 - .10 * p, t=t)


FILM = 'robbing_the_bank'
T = [0]                                                        # each shot and how long it lasts
SHOTS = []
for _long, _place, _what in ((2.35, Lobby, 'enter'), (3.35, Lobby, 'queue'), (1.55, Lobby, 'small'), (4.05, Ticket, 'take'), (1.6, Lobby, 'after'), (2.4, Lobby, 'lunch'), (5.75, Desk, 'sigh'), (3.6, Vault, 'safe'),
                             (4.8, Lobby, 'police'), (3.2, Face, 'give'), (1.75, Desk, 'lean'), (1.9, Face, 'proud'), (4.4, Lobby, 'all')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), _place, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])                     # picture second, film second: put more pairs in between to slow a moment down
SHOTS = PACE.shots(SHOTS)

say = lambda shot, t, *a, **k: voice.say(AT[shot] + t, *a, **k)
LINES = PACE.lines([
    say('enter', 1.16, 'nobody', 'NOBODY MOVE!', .20, 'near', db=3),
    say('queue', 1.22, 'queue', "THERE'S A|QUEUE, DEAR.", .275, 'near'),
    say('small', .18, 'first', 'I WAS|HERE FIRST.', .68, 'near'),
    say('take', .08, 'thirteen', 'ROBBERY NUMBER|THIRTEEN.', .715, 'phone'),
    say('take', 2.14, 'ninety', 'NINETY-FOUR?', .80, 'ear'),
    say('after', .15, 'after', 'AFTER YOU,|DEAR.', .20, 'near'),
    say('lunch', .12, 'brk', "I'M ON|MY BREAK.", .76, 'near'),
    say('sigh', .08, 'give', 'GIVE ME ALL|THE MONEY!', .20, 'near', db=3),
    say('sigh', 3.0, 'came', "THAT'S WHAT|I CAME FOR.", .68, 'near'),
    say('safe', .30, 'where', "WHERE'S|THE MONEY?", .20, 'near'),
    say('safe', 2.32, 'halves', 'HALVES?', .20, 'near', pan=-.3),
    say('police', .20, 'down', 'EVERYBODY|DOWN!', .20, 'near', db=4),
    say('police', 2.46, 'long', 'HOW LONG IS|THE QUEUE?', .20, 'near', db=-1),
    say('give', 1.20, 'account', 'CAN I OPEN|AN ACCOUNT?', .15, 'near'),
    say('lean', .18, 'much', 'HOW MUCH HAVE|YOU GOT?', .68, 'near'),
    say('proud', .12, 'savings', 'ALL MY SAVINGS.', .150, 'near'),
    say('all', 2.10, 'nobody2', 'NOBODY MOVE.', .20, 'near')])
NAMES = {q['name']: i for i, q in enumerate(LINES)}


HALL = (-15, .7)                                              # a stone hall


def cues():
    """Every sound and the moment it belongs to. One clear sound for one thing you see, and nearly silence between them. The voices (LINES) go on top."""
    from soundtrack import bed, cue
    at = lambda shot, t, name, *a, **k: cue(AT[shot] + t, name, *a, **k)
    tile = lambda shot, t, i, db=0., **k: at(shot, t, f'e_tile_{i % 9 + 1}', 'foley', db, cut=.30, label='step', **k)
    mask = lambda shot, t, i, db=0., **k: at(shot, t, f'e_mask_{i}', 'foley', db, with_=[cue(0, 'cloth_1', 'foley', -6, cut=.35)], label='mask', **k)
    tick = lambda shot, t, i, db=-3.: at(shot, t, f'tick_{i % 2 + 1}', 'foley', db, label='clock', pan=.3)
    out = [bed(1.2, AT['police'], 'room', -52, (.5, .05)), bed(AT['police'] + 1.2, T[-1], 'room', -52)]
    # one boot, both doors
    out += [cue(.04, 'slam_2', 'hit', 1.5, with_=[cue(.0, 'e_door', 'hit', -3), cue(.14, 'shards_2', 'foley', -6)], label='doors kicked open'),
            cue(.98, 'body_1', 'hit', -6, with_=[cue(0, 'e_tile_2', 'foley', 0, cut=.3)], label='landing'), mask('enter', 1.40, 1, -2)]
    # heads turn, one after the other
    out += [tile('queue', .20 + .17 * i, i, -3 + .8 * i, pan=.6 - .3 * i, pitch=(-3, 2, 5, 0, -1)[i]) for i in range(5)]
    # the ticket
    out += [at('take', .06, 'bell_1', 'chime', 0, cut=1.0, label='next, please'), at('take', 1.30, 'tear_2', 'paper', 3, anchor='start', fit_dur=.45, label='ticket')]
    # after you, and lunch
    out += [mask('lunch', 1.88, 2)]
    # the counter
    out += [at('sigh', .20, 'e_slide', 'paper', 0, cut=.5, label='note slides'), tick('sigh', 1.55, 0, -1), at('sigh', 2.28, 'sigh_1', 'foley', 0, cut=1.2, fade_out=.2, label='sigh'), mask('sigh', 4.92, 3)]
    # the safe
    out += [at('safe', .08, 'e_creak', 'foley', -1, anchor='start', cut=.9, label='safe turns'),
            at('safe', 1.03, 'slam_1', 'hit', 0, with_=[cue(0, 'e_vault', 'hit', -4), cue(0, 'clang_2', 'foley', 0)], label='the door stops'), at('safe', 1.40, 'coin_1', 'coin', 1, pan=.3, label='one coin')]
    # the police
    out += [at('police', .04, 'slam_3', 'hit', 0, label='doors again'), at('police', 0, 'siren_1', 'hit', -9, anchor='start', cut=1.55, fade_in=.02, fade_out=.10, label='siren'),
            tick('police', 1.80, 0, -1), tick('police', 2.24, 1, -1), mask('police', 4.10, 4, 1)]
    # you give up
    out += [mask('give', .30, 2, 0), at('give', .72, 'sigh_2', 'foley', -1, cut=.40, fade_out=.08, label='sigh'), at('give', 1.12, 'e_slap', 'hit', -3, label='wallet on the counter'), tick('proud', 1.30, 0), tick('proud', 1.72, 1)]
    # every head
    out += [tick('all', .55, 0, -2), tick('all', 1.15, 1, -2), tick('all', 1.75, 0, -2),
            at('all', 3.58, 'e_tile_1', 'foley', 2, cut=.3, with_=[cue(.04, 'e_tile_2', 'foley', 0, cut=.3, pitch=-3), cue(.09, 'e_tile_3', 'foley', -2, cut=.3, pitch=3)], label='they lean in'), mask('all', 3.90, 1, 2)]
    return PACE.cues(out)
