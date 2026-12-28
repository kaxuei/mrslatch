"""Profile pictures for the new account, made with the same people, paint and light as the films.
python stage.py brand/profile.py out.png 1080 1080 64 0 1 2 3     one picture for each second"""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import bpy
import numpy as np

import folk
from paint import plate
from pixel import Skin, pal, slab
from stage import N, P, Stage, shine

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


SHOTS = [(0, 1, Portrait, 'hips'), (1, 2, Portrait, 'wave'), (2, 3, Portrait, 'face'), (3, 4, Portrait, 'back')]
