"""A test of fire and explosions in our street: a metal bin burns, and then it goes off next to you. No film."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [HERE, HERE + '/episodes', HERE + '/tests/looks']
import fire
import pace
from driving_test import Road
from pixel import Skin, pal, slab
from stage import N, P, SM
from town import Fine

STEEL = pal('14141e', '24242e', '3a3a44', '565660', '7a7a80', 'a8a6a4')


def barrel(k=0):
    """An old steel bin with holes in it. Behind the holes it glows, and the glow breathes."""
    w, h = 40, 52
    s = Fine(w, h, 4)
    u = (s.x - s.w / 2) / (s.w / 2)
    v = .62 - .55 * (u + .35) ** 2 + .12 * (s.blotch(9, 3) - .5)
    for y in (.06, .36, .66, .94):                             # ribs
        d = s.y / s.h - y
        v += .24 * np.exp(-(d / .018) ** 2) - .20 * np.exp(-((d - .035) / .02) ** 2)
    s.tone(np.clip(v, 0, 1), STEEL, .4)
    rust = (s.blotch(11, 8) > .62) | (s.y > s.h * .90) & (s.blotch(6, 9) > .4)
    s.tone(np.clip(v, 0, 1), pal('1e0e0c', '3a1a12', '5e2c18', '8a4822'), .5, rust)
    s.rough[:] = .45
    s.glow = np.zeros((s.h, s.w))
    for i in range(2):                                         # slits, so that it does not look like a face
        for j in range(5):
            X, Y = s.w * (.14 + .18 * j), s.h * (.22 + .56 * i)
            d = np.maximum(abs(s.x - X) / (s.w * .028), abs(s.y - Y) / (s.h * .075))
            m = d < 1
            q = .55 + .45 * math.sin(k * 1.57 + i * 2 + j)
            s.c[m], s.glow[m] = fire.HEAT[int(3 + 4 * q)], .8 + 1.4 * q
            s.c[(d >= 1) & (d < 1.5)] *= .45
    return s


def lid():
    s = Fine(38, 12, 5)
    s.a = ((s.x - s.w / 2) / (s.w / 2)) ** 2 + ((s.y - s.h * .8) / (s.h * .8)) ** 2 < 1
    s.tone(np.clip(.75 - s.y / s.h * .6, 0, 1), STEEL, .4)
    return s


def scrap(i):
    r = np.random.default_rng(i)
    s = Fine(int(r.integers(8, 17)), int(r.integers(6, 13)), i)
    a = r.uniform(-.5, .5)
    s.a = abs(s.x - s.w / 2 + a * (s.y - s.h / 2)) < s.w * r.uniform(.28, .46)
    s.tone(np.clip(.7 - s.y / s.h * .7 + .2 * (s.blotch(4, i) - .5), 0, 1), STEEL if i % 3 else pal('1e0e0c', '3a1a12', '5e2c18', '8a4822'), .4)
    s.glow = np.where(s.blotch(3, i + 5) > .70, -1.0, 0.)
    s.c[s.glow < 0] = fire.HEAT[4]
    return s


class Yard(Road):
    BIN = 2.78, .75, .0

    def build(self):
        super().build()
        x, y, z = self.BIN
        self.bin = [slab(f'barrel{k}', barrel(k), (x, y, z), .18, pixel=P / 2) for k in range(4)]
        self.burn = fire.Burn(self, 'binfire', wide=34, w=84, power=44)
        self.boom = fire.Boom(self, 'boom', R=70, power=330, pieces=[lid()] + [scrap(i) for i in range(9)])
        self.lights_out = {k: self.lamps[k][1] for k in ('sun', 'sky')}

    def ready(self, t):
        self.clear(t, 1)
        for k, e in self.lights_out.items():                    # later in the evening than in the film, so that you see the fire
            self.lamps[k][0].data.energy = e * .42

    def warm(self, t):
        """The bin burns. The light on the wall is never still."""
        self.ready(t)
        x, y, z = self.BIN
        for k, o in enumerate(self.bin):
            o.hide_render = k != int(t * 5) % 4
        self.burn.put(t, (x, y + .20, .46))
        self.boom.put(-1, self.BIN)
        self.who['you'].show('lost', 3.75, .14, 1.0, left=False)
        self.follow(3.75, 1)
        p = SM(t / 3)
        self.look((3.20 - .1 * p, -3.4 + .25 * p, 1.05), (3.15 - .06 * p, 1.0, 1.02), 44 + 3 * p, 4, focus=4.2, t=t)

    def bang(self, t):
        self.ready(t)
        x, y, z = self.BIN
        B = .62
        T = t - B
        grow = max(0, (t - .25) / (B - .25)) if t < B else 0
        for k, o in enumerate(self.bin):
            o.hide_render = T > 0 or k != int(t * 5) % 4
            o.scale = (1 + .05 * grow * abs(math.sin(t * 60)), 1, 1 - .03 * grow)
        self.burn.put(t + 3, (x, y + .20, .46), (1 - .8 * SM((t - .18) / .22)) if T < 0 else 0)      # it draws a breath first
        self.boom.put(T, (x, y, .05))
        you = self.who['you']
        if T < .06:
            you.show('see' if t > .3 else 'lost2', 3.75, .14, 1.0)
        elif T < .75:
            u = T - .06
            you.show('oof', 3.75 + 1.3 * (1 - math.exp(-u * 2.6)), .14 + max(0, 1.9 * u - 3.1 * u * u), 1.0, roll=min(28, 90 * u))
        else:
            you.show('see', 4.90, .14, 1.0)
        self.follow(4.2, 1)
        p = SM(max(T, 0) / 2.5)
        self.look((3.45, -6.3 - .3 * p, 1.25), (3.55, 1.0, 1.42 + .25 * p), 40, 5, focus=7.2, shake=fire.Boom.kick(T), t=t)


T = [0]
SHOTS = []
for _long, _what in ((2.6, 'warm'), (3.9, 'bang')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), Yard, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])
SHOTS = PACE.shots(SHOTS)
LINES = []
