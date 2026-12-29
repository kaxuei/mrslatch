"""The people of the next films, in the bank hall: who they are, how they stand, what they feel, how they move.
python stage.py tests/looks/cast.py out.png 1080 1920 2 1.5"""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import numpy as np

import cutouts
import folk
from paint import plate
from pixel import pal, slab
from robbing_the_bank import BRASS, GREEN, WOOD, Bank, bank_wall
from stage import N, P, SM, Actor

F, S = folk.feel, lambda **q: q
GREY, BLACK = pal('6d6a7a', '9a97a5', 'c2bfca', 'e0dde2', 'ffffff'), pal('0f0f16', '1d1c28', '34303f', '554d5c', '80737a')
CAST = {
    'you': S(),
    'examiner': S(skin='fair', top='suit', coat=pal('3a1a2c', '5c2a44', '864064', 'b06088', 'd890b0'), shirt=pal('1c4a4a', '2c7a74', '5ab8a8'), hair=pal('3a1408', '6a2810', 'a04a1c', 'd07a34', 'f0b070'), locks=folk.bun, skirt=.45,
                  trousers=pal('2a1420', '44223a', '643456', '8a5078'), shoes=pal('10080c', '241018', '402030', '604050'), glasses=True, made_up=True, smart=True, seed=31, body=S(limb=.88, wide=.92, chest=.6)),
    'learner': S(skin='deep', top='knit', coat=pal('0c3a24', '14603a', '208a54', '4ab87c', '90e0ac'), shirt=pal('d8c890', 'f0e6b8', 'fff8dc'), shoes=pal('101820', '243848', '3c5c74', '6a90ac'), hair=BLACK, locks=folk.curly, seed=12, body=S(tall=1.08, wide=.88, limb=.86)),
    'chief': S(skin='fair', top='suit', coat=pal('0c1430', '16224a', '243668', '3a5290', '6a86c0'), trousers=pal('0a0f1e', '141c34', '20294a', '323f66'), shoes=pal('0b0b10', '1c1a22', '3a3640', '7a7480'), shirt=pal('0a0f1e', '20294a', '4a5a88'),
               hair=GREY, locks=folk.swept, moustache=True, smart=True, hat=S(kind='peaked'), seed=15, body=S(belly=1., wide=1.12, limb=1.1)),
    'gran': S(skin='fair', top='knit', coat=pal('2a1f45', '43326b', '644e94', '8d78bd', 'bcaade'), shirt=pal('4d3a18', 'a88436', 'd8b75c', 'f7e29b'), hair=GREY, locks=folk.bun, skirt=.62, trousers=pal('2c1a26', '4a2c3e', '6b4258', '94627a'),
              shoes=pal('1c1018', '3a2430', '5c3c4c', '80586a'), smart=True, age=1, glasses=True, seed=5, body=S(tall=.90, hunch=22, belly=.5, limb=.92)),
    'kid': S(skin='fair', top='knit', shoes=pal('2a2408', '6a5a10', 'b89a1c', 'e8cc4a'), coat=pal('5a1814', '96281e', 'cc4430', 'ee7a50', 'ffb58a'), shirt=pal('e0d2b0', 'f0e6cc', 'fbf4e0'), hair=pal('4a2408', '8a4a10', 'c67a1c', 'eea83a', 'ffd880'), seed=7,
             hat=S(kind='beanie', colors=pal('0c3038', '145059', '1f7a80', '3fa8a4')), head=1.42, body=S(tall=.68, limb=.95)),
    'boss': S(skin='deep', top='suit', coat=pal('14161d', '24272f', '3a3f4a', '565e6c', '7f8996'), shirt=pal('5a0c14', '98202a', 'd84a4a'), trousers=pal('0f1116', '1c1f27', '2d313b', '454c5a'), shoes=pal('140c0c', '2c1a18', '4a2e28', '7a5244'), smart=True, hair=BLACK, locks=folk.swept, moustache=True, hat=S(kind='bowler', colors=pal('08080c', '14141a', '24242e', '3c3c48')),
              seed=9, body=S(tall=1.12, belly=.6, chest=.8, wide=1.15))}
REST = S(yaw=-20)
# who: (how they stand, what they do, face before, face after)
ACTS = {
    'examiner': (S(yaw=-26, nod=14, hands={'L': (.12, -.26, .98), 'R': (-.14, -.28, 1.02)}, curl={'L': 'grip', 'R': 'pinch'}),
                 S(yaw=-26, nod=-4, tilt=6, hands={'L': (.12, -.26, .98), 'R': (-.26, -.20, 1.34)}, points={'R': (0, -.1, 1)}, curl={'L': 'grip', 'R': 'point'}), F('strict'), F('suspicious')),
    'learner': (S(yaw=-14, hips=.67, hands={'L': (.10, -.24, 1.02), 'R': (-.10, -.24, 1.02)}, curl={'L': 'claw', 'R': 'claw'}),
                S(yaw=-14, lean=-10, hips=.62, nod=-8, hands={'L': (.30, -.16, 1.34), 'R': (-.30, -.16, 1.34)}, points={'L': (.2, -.2, 1), 'R': (-.2, -.2, 1)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.14, -.06, 0), 'R': (-.14, .08, 0)}), F('nervous'), F('panic')),
    'chief': (S(yaw=-30, hands={'L': (.30, -.02, .80), 'R': (-.30, -.02, .80)}, elbows={'L': (1, .3, -.1), 'R': (-1, .3, -.1)}, curl={'L': 'fist', 'R': 'fist'}),
              S(yaw=-46, lean=12, twist=10, hands={'L': (.28, -.04, .84), 'R': (-.14, -.50, 1.22)}, points={'R': (0, -1, .1)}, curl={'L': 'fist', 'R': 'point'}, feet={'L': (.10, .12, 0), 'R': (-.10, -.20, 0)}), F('strict'), F('rage')),
    'gran': (S(yaw=-24, hands={'L': (.10, -.26, .86), 'R': (-.10, -.26, .86)}, curl={'L': 'grip', 'R': 'grip'}),
             S(yaw=-18, tilt=10, hands={'L': (.10, -.26, .86), 'R': (-.28, -.18, 1.24)}, points={'R': (-.1, -.1, 1)}, palms={'R': (0, -1, 0)}, curl={'L': 'grip', 'R': 'spread'}), F('calm'), F('kind')),
    'kid': (S(yaw=-10, hips=.62, lean=8, hands={'L': (.20, .04, .62), 'R': (-.20, .04, .62)}, curl={'L': 'fist', 'R': 'fist'}),
            S(yaw=-10, hips=.73, lean=-6, hands={'L': (.30, -.06, 1.52), 'R': (-.30, -.06, 1.52)}, points={'L': (.2, 0, 1), 'R': (-.2, 0, 1)}, curl={'L': 'spread', 'R': 'fist'}, toes={'L': -30, 'R': -30}), F('hopeful'), F('happy')),
    'boss': (S(yaw=-30, hands={'L': (.22, -.10, .74), 'R': (-.12, -.26, 1.04)}, curl={'R': 'grip'}),
             S(yaw=-22, tilt=-8, lean=-4, hands={'L': (.22, -.10, .74), 'R': (-.24, -.34, 1.14)}, points={'R': (0, -1, .2)}, palms={'R': (1, 0, 0)}, curl={'R': 'thumb'}), F('bored'), F('smug')),
    'you': (S(yaw=20), S(yaw=8, lean=-12, hips=.64, nod=-4, hands={'L': (.40, -.20, 1.04), 'R': (-.40, -.16, 1.00)}, points={'L': (.5, -.3, .8), 'R': (-.5, -.3, .8)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.12, -.14, 0), 'R': (-.10, .16, 0)}), F('calm'), F('shock'))}
ORDER = 'examiner', 'learner', 'chief', 'gran', 'kid', 'boss', 'you'
STEP, LONG = .92, 9                                            # metres between two people, pictures in one move


def poses(who):
    a, b, f, g = ACTS[who]
    out = {'a': (a, f), 'b': (b, g), 'b!': (b, {**g, 'eye': 'shut'}), **folk.move('go', a, b, LONG, faces=(f, g))}
    if who == 'you':
        out |= {f'run{i}': ({**folk.run(i / 8), 'yaw': 78}, F('panic')) for i in range(8)}
    return out


class Hall(Bank):
    def more(self):
        self.pics = {k: cutouts.sprites(f'cast_{k}', lambda k=k: folk.Person(k, **CAST[k]), poses(k)) for k in ORDER}
        self.clock = cutouts.cut('wall_clock', pixel=P, size=.62)
        self.plant = cutouts.cut('potted_plant_02', pixel=P, size=1.2)

    def build(self):
        w = STEP * len(ORDER) + 5
        x0 = STEP * (len(ORDER) - 1) / 2
        slab('wall', bank_wall(N(w), N(4.2)), (x0, 1.15, 0), .10, pixel=P)
        self.floor(x0, w)
        slab('clock', self.clock, (2.3, 1.10, 2.05), .06, pixel=P)
        for i, x in enumerate((-1.1, 3.25, 6.5)):
            slab('plant', self.plant, (x, .78, 0), .06, pixel=P)
        for i, x in enumerate((.45, 2.7, 4.95)):
            slab('shade', self.shade(), (x, .32, 2.62), .12, pixel=P)
            slab('cord', plate(2, N(1.6), WOOD, 2, (0, 0), 0, .3), (x, .36, 2.78), .02, pixel=P)
            self.beam(f'cone{i}', x, 2.62, 2.2, 2.5, y=.30, k=.22)
            self.lamp(f'l{i}', (x, -.7, 2.5), None, .05, 58, (1, .76, .46))
        self.lamp('fill', (x0, -3.8, 3.4), (x0, .4, 1.1), 3, 90, (.86, .88, 1))
        self.rims(warm=(1, .80, .56), cold=(.70, .82, 1), face=88, tone=(1, .93, .84))
        self.actors = {k: Actor(self, k, v) for k, v in self.pics.items()}

    def shade(self):
        from pixel import Skin
        s = Skin(34, 14, 3)
        s.tone(np.clip(.75 - abs(s.x - 16.5) / 26, 0, 1), GREEN, .3)
        s.a = abs(s.x - 16.5) < 5 + s.y
        s.c[s.y > 11], s.glow[s.y > 11] = pal('ffe2a0')[0], 5
        return s

    def line(self, t):
        """The camera walks past them, and each one does one thing when it gets there."""
        h = math.floor(t * 12 + 1e-6)
        for i, k in enumerate(ORDER):
            n = h - round((.35 + i * .80) * 12)
            x, pose = i * STEP, 'a' if n < 0 else f'go{n}' if n < LONG else 'b'
            if k == 'you' and n >= LONG + 5:
                q = n - LONG - 5
                x, pose = x + q * .30, f'run{q % 8}'
            self.actors[k].show(pose, x, 0, .05 * (i % 2))
        c = -.15 + (len(ORDER) - 1) * STEP * SM((t - .2) / 5.6)
        self.follow(c, 0)
        self.look((c - .25, -4.3, 1.12), (c, .1, .98), 44, 4, focus=4.4, t=t)

    def group(self, who, x):
        """Everybody at the end of their move, for one still picture."""
        for k in ORDER:
            self.actors[k].hide()
        for i, k in enumerate(who):
            self.actors[k].show('b', x + (i - (len(who) - 1) / 2) * .70, 0, .14 * (i % 2))
        self.follow(x, 0)
        self.look((x, -5.0, 1.0), (x, .1, 1.2), 43, 5.6, focus=5.0)

    def three(self, t):
        self.group(('chief', 'learner', 'kid'), 2.7)

    def others(self, t):
        self.group(('boss', 'examiner', 'gran'), 2.7)


SHOTS = [(0, 7., Hall, 'line'), (7., 8., Hall, 'three'), (8., 9., Hall, 'others')]
