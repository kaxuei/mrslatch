"""In this town, whatever a kid says comes true. So we are very, very polite to them. Today I was not."""
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import bpy
import numpy as np
from mathutils import Matrix

import company
import cutouts
import folk
import pace
import props
import town
import townsfolk
import voice
from acting import Act, arm, pose, seated, stand
from cars import Car
from company import F, S, Line, Twin, cycle, each, hand, hold, step
from pixel import Skin, pal, slab
from ran_past import aim, day, knitting, power
from robbing_the_bank import Robber
from stage import N, P, SM, Actor, Bits, Stage, cloud, planks, shine, wet
from town import letters

FILM = os.path.basename(__file__)[:-3]
WHO = town.people()
said = lambda name, rest='press': voice.mouth(FILM, LINES[NAMES[name]], 0, rest)
A = np.array
CRUST = pal('140608', '2a0c0c', '4a1410')
MOLTEN = pal('6a1206', 'b0260a', 'ee5a12', 'ffa02a', 'ffe27a', 'fffbd8')


# ---------- the floor ----------
def cells(w, h, size, seed=1):
    """Plates of cooled stone: how far every spot is from the nearest crack, 0 on it, and which plate it is on."""
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x = x + 5 * np.sin(y * .09 + 2) + 3 * np.sin(y * .23)
    gx, gy = np.arange(-1, w // size + 2), np.arange(-1, h // int(size * .7) + 2)
    pts = A([((i + r.random()) * size, (j + r.random()) * size * .7, r.random()) for i in gx for j in gy], np.float32)
    a, b, who = np.full((h, w), 1e9, np.float32), np.full((h, w), 1e9, np.float32), np.zeros((h, w), np.float32)
    for px, py, k in pts:
        i0, i1, j0, j1 = int(max(px - size * 2, 0)), int(min(px + size * 2, w)), int(max(py - size * 1.6, 0)), int(min(py + size * 1.6, h))
        if i0 >= i1 or j0 >= j1:
            continue
        d = np.hypot(x[j0:j1, i0:i1] - px, (y[j0:j1, i0:i1] - py) * 1.35)
        A_, B_, W_ = a[j0:j1, i0:i1], b[j0:j1, i0:i1], who[j0:j1, i0:i1]
        new = d < A_
        B_[:] = np.where(new, A_, np.minimum(B_, d))
        W_[new] = k
        A_[:] = np.where(new, d, A_)
    return b - a, who


def lava(w, h, seed=1, size=52):
    """Molten below, a crust that breaks into plates on top. Seen from above."""
    s = Skin(w, h, seed)
    d, who = cells(w, h, size, seed)
    flow = np.repeat(Skin(max(w // 6, 8), h, seed + 3).blotch(9, 6), 6, 1)[:, :w]
    if flow.shape[1] < w:
        flow = np.pad(flow, ((0, 0), (0, w - flow.shape[1])), 'edge')
    bare = who > .80                                               # here the crust has gone under
    heat = np.clip(1.10 - d / (5 + 9 * who), 0, 1) * .9 + .15 * (flow - .5)
    heat = np.where(bare, .62 + (flow - .5) * .9, heat)
    s.tone(np.clip(.4 + (s.blotch(6, 4) - .5) * .8 + (who - .5) * .5, 0, 1), CRUST, .4)
    q = heat > .10
    s.tone(np.clip(heat, 0, 1), MOLTEN, .4, q)
    s.glow[:] = np.where(q, .12 + .32 * np.clip(heat, 0, 1) ** 1.6, 0)
    s.rough[:] = .5
    return s


def stone(w, h, seed=1, size=52):
    """The same, an hour later. Or one sentence later."""
    s = Skin(w, h, seed)
    d, who = cells(w, h, size, seed)
    s.tone(np.clip(.42 + (s.blotch(6, 4) - .5) * .7 + (who - .5) * .5 + .25 * np.clip(1 - abs(d - 5) / 3, 0, 1), 0, 1), pal('0e1016', '1c2028', '2e343e', '464e5a', '667078'), .4)
    s.tone(np.clip(d / 4, 0, 1), pal('04050a', '0e1016'), .3, d < 2.6)
    s.rough[:] = np.where(s.blotch(20, 8) > .6, .22, .7)
    return s


def wave(seed=1, w=380, h=300):
    """A wall of it, with a crest that leans over to the right."""
    s = Skin(w, h, seed)
    x, y = s.x / w, 1 - s.y / h                                    # up is up
    back = np.clip(x / .62, 0, 1) ** 1.7 * .92                      # it rises towards the front
    lip = np.hypot((x - .70) / .24, (y - .66) / .32)
    hollow = np.hypot((x - .80) / .21, (y - .47) / .27) < 1
    front = (x > .60) & (y < .20 + .55 * np.clip((.92 - x) / .32, 0, 1) ** 1.6)
    s.a = (y < back + .012 * np.sin(s.x * .11 + seed * 2) + .008 * np.sin(s.x * .31 + seed)) & (x < .64) | (lip < 1) & (x > .55) | front
    s.a &= ~(hollow & ~front)
    r = np.random.default_rng(seed)
    for _ in range(26):                                            # drops off the crest
        X, Y, q = .55 + .45 * r.random(), .60 + .38 * r.random(), 1 + 3 * r.random()
        s.a |= np.hypot(s.x - X * w, s.y - (1 - Y) * h) < q
    a = np.arctan2(y - .47, x - .80)
    R = np.hypot((x - .80) / .21, (y - .47) / .27)
    t = np.sin(R * 15 + a * 2.0 - seed * 2.1 + 3 * s.blotch(26, seed + 2)) * .5 + .5
    v = .30 + .45 * t * np.clip(y * 1.6 + .2, 0, 1) + .35 * np.clip((y - .72) / .2, 0, 1) + (s.blotch(9, 4) - .5) * .4
    v = v + .3 * np.clip(1 - abs(R - 1.08) / .10, 0, 1)
    s.tone(np.clip(v * .78, 0, .86), MOLTEN[:5], .5)
    dark = (s.blotch(22, 9) > .66) & (y < .55)
    s.tone(np.clip(.5 + (s.blotch(5, 3) - .5), 0, 1), CRUST, .4, dark)
    s.glow[:] = np.where(dark, .04, .05 + .13 * np.clip(v, 0, 1) ** 1.6)
    return s


def bubble(k):
    """0 to 3: it swells. 4: it has burst."""
    s = Skin(54, 34, 3)
    x, y = s.x - 26.5, 33 - s.y
    if k < 4:
        r = (9, 15, 20, 24)[k]
        d = np.hypot(x / r, y / (r * .86))
        s.a = d < 1
        s.tone(np.clip(.90 - np.hypot(x + r * .35, y - r * .6) / r * .62, 0, 1), MOLTEN[1:5], .3)
        s.glow[:] = .26
    else:
        s.a = (abs(np.hypot(x / 24, (y - 4) / 5) - 1) < .22) | (abs(abs(x) - 17) < 2) & (y < 16) | (abs(x) < 2) & (y > 14) & (y < 24)
        s.tone(np.clip(.7 + (s.blotch(5, 3) - .5), 0, 1), MOLTEN[2:5], .3)
        s.glow[:] = .45
    return s


# ---------- things ----------
def mug():
    s = Skin(26, 24, 3)
    s.a = (s.x < 18) & (s.y > 1) | (abs(np.hypot(s.x - 18, s.y - 12) - 6) < 1.8) & (s.x > 16)
    s.tone(np.clip(.85 - s.x / 26, 0, 1), pal('2a4a5a', '4a7a8a', '8ab4bc', 'd4e4e0'), .3)
    s.c[(s.x < 18) & (abs(s.y - 12) < 3)] = pal('e8e0cc')[0]
    s.c[(s.y < 4) & (s.x > 1) & (s.x < 16)] = pal('3a1c0c')[0]
    return s


def cone(k=0):
    """Two scoops. k: 1 it leans, 2 it was."""
    s = Skin(26, 40, 3)
    x, y = s.x - 12.5, s.y
    s.a = (y > 19) & (abs(x) < (40 - y) * .27 + .6)
    s.tone(np.clip(.7 - x / 14 - .35 * (((s.x + s.y) % 5 < 1) | ((s.x - s.y) % 5 < 1)), 0, 1), pal('6a3a14', 'a86a2a', 'd89a4a', 'f4c880'), .3)
    if k < 2:
        for X, Y, r, c in ((2 * k, 15 + k, 7.6 + .6 * k, ('b85a74', 'e88aa0', 'f8bcc8', 'ffe8ec')), (1 + 5 * k, 6 + 4 * k, 6.2, ('8a5a3a', 'd8b48a', 'f4e0bc', 'fffaf0'))):
            q = np.hypot(x - X, y - Y) < r
            s.a |= q
            s.tone(np.clip(1 - np.hypot(x - X + 3, y - Y + 3) / r * .55, 0, 1), pal(*c), .3, q)
        drip = (abs(x - 5) < 1.3) & (y > 16) & (y < 23 + 10 * k) | (abs(x + 4) < 1.2) & (y > 16) & (y < 21 + 6 * k)
        s.a |= drip
        s.c[drip] = pal('f0a0b4')[0]
    else:
        q = (y > 17) & (y < 21) & (abs(x) < 6)
        s.a |= q
        s.c[q] = pal('d88098')[0]
    return s


def suitcase():
    """The red one, lying flat. It has been through worse."""
    s = Skin(N(1.20), N(.30), 3)
    x, y = s.x - s.w / 2 + .5, s.y
    s.a = (abs(x) < s.w / 2 - np.maximum(4 - y, 0) - np.maximum(y - s.h + 5, 0))
    s.tone(np.clip(.82 - y / s.h * .6 + (s.blotch(8, 3) - .5) * .25 - .3 * (abs(y - s.h * .5) < 1.2), 0, 1), pal('4a060c', '8a1018', 'c8202a', 'f0483a', 'ff9a80'), .3)
    s.c[(abs(abs(x) - 30) < 3) & (y > s.h * .5 - 4) & (y < s.h * .5 + 4)] = pal('d8dcd8')[0]
    return s


def bus():
    """Two floors. Everybody in it is reading, and will go on reading."""
    w, h = N(5.2), N(3.45)
    s = Skin(w, h, 3)
    x, y = s.x, s.y
    edge = np.minimum(np.minimum(x, w - 1 - x), y)
    s.a = (edge >= 0) & (np.hypot(np.maximum(16 - x, 0), np.maximum(16 - y, 0)) < 16.5) & (np.hypot(np.maximum(x - w + 27, 0), np.maximum(26 - y, 0)) < 26.5) & (y < h - 24)
    s.tone(np.clip(.78 - y / h * .35 + (s.blotch(20, 4) - .5) * .22 - .3 * (y == 6), 0, 1), pal('0c3a3c', '145a58', '208078', '4ab0a0', '9adcc8'), .35)
    cream = (y > N(1.52)) & (y < N(1.86))
    s.tone(np.clip(.8 - (y - N(1.52)) / 60 + (s.blotch(9, 3) - .5) * .2, 0, 1), pal('a89068', 'd4c094', 'f0e4c0', 'fffbe8'), .3, cream)
    word = letters(s, 'NUMBER 9   TOWN AND BACK', w // 2, N(1.69), 19)
    s.c[word] = pal('163c3c')[0]
    r = np.random.default_rng(5)
    for f, (a, b) in enumerate(((N(.40), N(1.30)), (N(2.02), N(2.74)))):
        n = 6
        for i in range(n):
            x0, x1 = 16 + i * (w - 34) // n, 16 + (i + 1) * (w - 34) // n - 7
            if f and i == n - 1:                                   # the door
                q = (x > x0) & (x < x1 + 4) & (y > a - 6) & (y < h - 30)
                s.tone(np.clip(.5 - .4 * (abs(x - (x0 + x1) / 2 - 2) < 1.5) + (y - a) / 300, 0, 1), pal('10262c', '2a5058', '6a9aa0', 'b4d8d4'), .3, q)
                continue
            q = (x >= x0) & (x < x1) & (y >= a) & (y < b)
            s.tone(np.clip(.75 - (y - a) / (b - a) * .4 + .3 * (((x + y) // 9) % 7 == 0), 0, 1), pal('2a3a44', '56707a', '94b0b0', 'd8e4d4'), .3, q)
            s.c[(x >= x0 - 2) & (x < x1 + 2) & (y >= a - 2) & (y < b + 2) & ~q] = pal('0e2c30')[0]
            if (i * 3 + f) % 5 == 4:
                continue
            j = i + 6 * f
            cx = (x0 + x1) / 2 + (-2, 3, 0, -4, 2, 1, 4, -3, 1, 0, -1, 2)[j] - 5
            skin = pal('8a5638', 'e8b48c', 'c48a62', '5e3a28', 'f0c8a4', 'a8704a')[(j * 5 + f) % 6]
            hair = pal('2a1a16', '8a2e1c', 'a8a4a0', '6a3a1c', 'd8b05a', '1c1420', '3a7a6a')[(j * 3 + 1) % 7]
            coat = pal('3a4a6a', '8a3a4a', '4a6a3a', 'b8843a', '6a4a7a', 'c8c0ac', '2a6a72')[(j * 2 + f) % 7]
            tall = (0, 5, 2, 8, 3, 6, 1, 4, 7, 0, 5, 2)[j]
            s.c[q & (y > b - 14 - tall) & (abs(x - cx) < 11 + tall % 4)] = coat
            top = b - 22 - tall
            hd = q & (np.hypot((x - cx) / 7.5, (y - top) / 9.5) < 1)
            s.c[hd] = skin
            how = j % 6
            if how == 0:                                           # short hair
                s.c[hd & (y < top - 3)] = hair
            elif how == 1:                                         # long hair
                s.c[q & (np.hypot((x - cx) / 10, (y - top) / 11) < 1) & ((y < top - 4) | (abs(x - cx) > 5.5))] = hair
                s.c[q & (abs(abs(x - cx) - 7.5) < 2.5) & (y > top) & (y < top + 14)] = hair
            elif how == 2:                                         # a hat with a brim
                s.c[q & (abs(x - cx) < 12) & (abs(y - top + 5) < 1.5) | q & (abs(x - cx) < 7) & (y < top - 5) & (y > top - 15)] = coat * .6
            elif how == 3:                                         # a bun
                s.c[hd & (y < top - 3) | q & (np.hypot(x - cx, y - top + 12) < 5)] = hair
            elif how == 4:                                         # nothing on top, all of it underneath
                s.c[hd & (y > top + 3)] = hair
            else:                                                  # a cap
                s.c[q & (np.hypot((x - cx) / 8.5, (y - top + 3) / 8) < 1) & (y < top - 2) | q & (abs(x - cx - 7) < 5) & (abs(y - top + 3) < 1.3)] = hair
            s.c[hd & (abs(y - top - 1) < 1) & (abs(x - cx - 3) < 1)] = pal('1a1018')[0]
            what = (j * 7 + 2) % 5
            mid, low_ = cx + 11, b - 12 - tall // 2
            if what in (0, 3):                                     # a newspaper
                pa = q & (abs(x - mid) < 11) & (abs(y - low_) < 9)
                s.c[pa] = pal('e8e4d8', 'e4c8b4')[what // 3]
                s.c[pa & (y % 3 == 0) & (abs(x - mid) < 9)] = pal('9a988e')[0]
                s.c[pa & (abs(x - mid) < 1)] = pal('b8b4a8')[0]
            elif what in (1, 4):                                   # a book
                pa = q & (abs(x - mid + 3) < 7) & (abs(y - low_) < 5)
                s.c[pa] = pal('a83a2c', '2c5a8a')[what // 4]
                s.c[pa & (abs(y - low_ + 4) < 1)] = pal('f0e8d4')[0]
            else:                                                  # a map, held up high
                pa = q & (abs(x - mid) < 9) & (abs(y - low_ + 3) < 10)
                s.c[pa] = pal('c8d8a8')[0]
                s.c[pa & ((abs(x - mid - 3 * np.sin(y * .5)) < 1) | (abs(y - low_ + 6 - (x - mid) * .4) < .8))] = pal('c0483a')[0]
    q = (x > w - 12) & (y > N(2.0)) & (y < N(2.6))                  # the driver's window
    s.c[q] = pal('b4d0d0')[0]
    s.c[(x > w - 7) & (abs(y - N(2.92)) < 5)] = pal('fff0b8')[0]
    s.glow[(x > w - 7) & (abs(y - N(2.92)) < 5)] = 1.2
    s.c[(x < 5) & (abs(y - N(2.92)) < 5)] = pal('e03a28')[0]
    sign = (abs(x - 60) < 40) & (y > N(1.56)) & (y < N(1.82)) & False
    s.c[sign] = 1
    low = (y > h - 42) & (y < h - 24)
    s.tone(np.clip(.4 + (s.blotch(9, 6) - .5) * .4, 0, 1), pal('0a2226', '123a3c', '1c5450'), .3, low)
    for wx in (N(1.05), w - N(1.25)):
        s.a &= ~(np.hypot(x - wx, y - h + 30) < 36) | (y < h - 60)
    return s


def pram():
    """Black, polished, with a crest. Inside: a very small person with a very large word."""
    s = Skin(110, 104, 3)
    x, y = s.x, s.y
    body = (np.hypot((x - 52) / 42, (y - 44) / 30) < 1) & (y > 44)
    hood = (np.hypot((x - 36) / 30, (y - 44) / 38) < 1) & (y <= 46) & (x < 40)
    s.a = body | hood | (abs(np.hypot(x - 96, y - 30) - 10) < 2) & (y < 34) | (abs((x - 86) - (44 - y) * .55) < 1.8) & (y > 28) & (y < 48)
    s.tone(np.clip(.7 - y / 130 - .28 * (hood & ((np.degrees(np.arctan2(y - 44, x - 40)) % 22) < 2.5)) + (s.blotch(9, 3) - .5) * .2, 0, 1), pal('0c1428', '1a2848', '30447a', '6a86b8', 'c0d4ec'), .3)
    s.c[body & (abs(y - 47) < 1.6)] = pal('e8c060')[0]
    crest = np.hypot(x - 54, y - 58) < 6
    s.c[crest & body] = pal('e8c060')[0]
    for X in (30, 76):
        d = np.hypot(x - X, y - 88)
        w = (abs(d - 13) < 1.8) | (d < 2.4) | (d < 13) & ((np.degrees(np.arctan2(y - 88, x - X)) % 45) < 6)
        s.a |= w
        s.c[w] = pal('c8ccd0')[0]
        s.c[abs(d - 13) < 1.2] = pal('2a2c34')[0]
    bars = (abs((x - 30) - (88 - y) * .4) < 1.4) & (y > 66) & (y < 88) | (abs((x - 76) + (88 - y) * .4) < 1.4) & (y > 66) & (y < 88)
    s.a |= bars
    s.c[bars] = pal('a8acb0')[0]
    f = np.hypot((x - 54) / 12, (y - 32) / 12) < 1                 # the baby
    s.a |= f & (y < 46)
    s.tone(np.clip(.9 - np.hypot(x - 50, y - 27) / 24, 0, 1), pal('b06a4a', 'e0a07c', 'f8c8a4', 'ffe4cc'), .3, f & (y < 46))
    cap = f & (y < 25) | (np.hypot(x - 54, y - 18) < 3.4)
    s.a |= cap
    s.c[cap] = pal('f4ecd8')[0]
    for X in (50, 60):
        s.c[(abs(x - X) < 1.2) & (abs(y - 31) < 1.6)] = pal('1a1018')[0]
        s.c[(np.hypot(x - X - (2 if X > 54 else -2), y - 36) < 2)] = pal('f09a84')[0]
    s.c[(abs(x - 55) < 2.4) & (abs(y - 38) < .8)] = pal('7a2a24')[0]
    return s


def calendar():
    """MONDAY has been burnt out of it, neatly."""
    w, h = N(2.0), N(1.70)
    s = Skin(w, h, 3)
    x, y = s.x, s.y
    s.tone(np.clip(.82 + (s.blotch(20, 3) - .5) * .25 - .1 * (y / h), 0, 1), pal('7a6c54', 'a08f70', 'bfae8c', 'd2c4a4'), .3)
    top = y < 34
    s.tone(np.clip(.7 - y / 60, 0, 1), pal('5a1014', '96202a', 'd04a3e'), .3, top)
    s.c[letters(s, 'JANUARY', w // 2, 17, 24)] = pal('e4d4b0')[0]
    ink = pal('3a2c34')[0]
    n, x0, cw = 7, 7, (w - 14) / 7
    for i, k in enumerate(('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')):
        X = x0 + cw * i
        s.c[letters(s, k, int(X + cw / 2), 45, 10)] = pal('b03a30' if i > 4 else '3a2c34')[0]
        s.c[(abs(x - X) < .8) & (y > 38)] = ink
        for j in range(4):
            Y = 56 + j * (h - 60) / 4
            s.c[(abs(y - Y) < .8) & (y > 38)] = ink
            s.c[letters(s, str(4 + 7 * j + i), int(X + cw / 2), int(Y + 13), 13)] = pal('b03a30' if i > 4 else '3a2c34')[0]
    edge = x0 + cw + 3 * np.sin(y * .19) + 2 * np.sin(y * .53)      # the hole, and its burnt edge
    hole = (x > x0 - 1 + 2 * np.sin(y * .3)) & (x < edge) & (y > 38 + 2 * np.sin(x * .5)) & (y < h - 5)
    ring = (x < edge + 5 + 2 * np.sin(y * .8)) & (y > 34) & ~hole & (x < x0 + cw + 12)
    s.tone(np.clip((x - edge) / 7, 0, 1), pal('140a08', '4a2412', 'a8702a'), .4, ring & (x > edge - 1))
    s.a = ~hole
    s.a &= ~((x + y) < 6)
    return s


def easel(w, h):
    s = Skin(w, h, 3)
    x = abs(s.x - w / 2 + .5)
    s.a = (abs(x - s.y / h * w * .42 - 2) < 2.6) | (abs(s.y - h * .72) < 2.4) & (x < w * .40)
    s.tone(np.clip(.6 + (s.blotch(5, 3) - .5) * .4, 0, 1), pal('2a1a0e', '5a3a20', '8a6238', 'b88c58'), .3)
    return s


def park():
    """From very high up: grass, paths, trees. And a pond somebody small has asked for."""
    w, h = 620, 900
    s = Skin(w, h, 3)
    x, y = s.x - w / 2, s.y - h / 2
    s.tone(np.clip(.5 + (s.blotch(60, 3) - .5) * .6 + (s.blotch(6, 4) - .5) * .35 + .06 * ((s.x // 26) % 2), 0, 1), pal('2c4a22', '41682c', '5c8838', '82aa4c'), .45)
    k = math.radians(-14)
    u, v = x * math.cos(k) + y * math.sin(k), -x * math.sin(k) + y * math.cos(k)
    # the slipper: a sole, narrow in the middle, open at the back, and a pompom
    half = 96 + 34 * np.cos((v + 120) / 105.) * np.exp(-((v + 60) / 260) ** 2) - 26 * np.exp(-((v - 60) / 70) ** 2)
    sole = (abs(u) < half * np.sqrt(np.clip(1 - np.clip((abs(v + 0) - 190) / 78, 0, 1) ** 2, 0, 1))) & (abs(v) < 268)
    s_ = lambda e: (abs(u) < (half + e) * np.sqrt(np.clip(1 - np.clip((abs(v) - 190) / (78 + e), 0, 1) ** 2, 0, 1))) & (abs(v) < 268 + e)
    path = s_(46) & ~s_(20)
    s.tone(np.clip(.7 + (s.blotch(7, 5) - .5) * .4, 0, 1), pal('8a7048', 'b49a68', 'd8c090'), .4, path | (abs(y + x * .2 - 20) < 17) & ~s_(20) | (abs(x - 230 + y * .1) < 15))
    bank_ = s_(20) & ~sole
    s.tone(np.clip(.6 + (s.blotch(5, 5) - .5) * .5, 0, 1), pal('4a5a30', '7a8a48', 'a4b068'), .4, bank_)
    strap = sole & (v < 20)
    s.tone(np.clip(.55 + (s.blotch(24, 6) - .5) * .5 + .4 * (np.sin(s.y * .35 + 4 * s.blotch(20, 7) + s.x * .05) > .93), 0, 1), pal('1c5a74', '2e88a0', '5ab8c4', 'b4ecec'), .35, sole)
    edge = v + 20 - (u / 12) ** 2 * .35                                    # the front half is all pink water lilies: that is the part your toes go into
    s.tone(np.clip(.50 + (s.blotch(5, 6) - .5) * 1.1 + .15 * (s.blotch(30, 9) - .5), 0, 1), pal('6a2a4a', '9a4470', 'c46a94', 'e49ab8'), .35, strap & (edge < 0))
    s.tone(np.clip(.7 + (s.blotch(4, 6) - .5) * .6, 0, 1), pal('b88a9c', 'e0c0cc', 'f8e8ee'), .35, strap & (abs(edge) < 7))
    d = np.hypot(u, v + 150)
    s.tone(np.clip(.7 - d / 90 + (s.blotch(5, 8) - .5) * .8, 0, 1), pal('8a6a78', 'd4aabc', 'f4dce4', 'ffffff'), .4, d < 33 + 4 * np.sin(np.arctan2(v + 150, u) * 9))      # a pompom of blossom trees, on an island
    r = np.random.default_rng(3)
    for _ in range(46):                                            # trees, with their shadows
        X, Y, R = r.integers(-300, 300), r.integers(-440, 440), 15 + 13 * r.random()
        U, V = X * math.cos(k) + Y * math.sin(k), -X * math.sin(k) + Y * math.cos(k)
        if abs(U) < 190 and abs(V) < 330 or abs(Y + X * .2 - 20) < 36:
            continue
        s.c[(np.hypot(x - X - 7, y - Y - 9) < R)] *= .55
        q = np.hypot(x - X, y - Y) < R + 2.5 * np.sin(np.arctan2(y - Y, x - X) * 7 + _)
        s.tone(np.clip(.85 - np.hypot(x - X + 5, y - Y + 6) / R * .55 + (s.blotch(4, 5) - .5) * .5, 0, 1), (pal('5a2c10', '96501c', 'c87a30', 'eeb060'), pal('1c3a1c', '2e5a28', '4a8038', '7aac50'))[_ % 3 > 0], .4, q)
    for X, Y, c in ((-150, 60, 'e8c040'), (-132, 66, 'd84a3a'), (170, -40, 'f4ecd8'), (188, 200, '5a7ac0'), (-60, -330, 'e8c040'), (196, 150, 'd84a3a'), (-190, -120, '8a5aa0')):      # people, from above: a hat and a shadow
        s.c[(np.hypot((x - X - 5) / 9, (y - Y - 4) / 4) < 1)] *= .5
        s.c[np.hypot(x - X, y - Y) < 5] = pal(c)[0]
        s.c[np.hypot(x - X, y - Y) < 2] = pal('3a2418')[0]
    boat = (abs(x + 8) < 9 - abs(y - 110) * .3) & (abs(y - 110) < 26)
    s.c[boat], s.c[boat & (abs(x + 8) < 5 - abs(y - 110) * .2)] = pal('8a5228')[0], pal('d8a468')[0]
    s.c[np.hypot(x + 8, y - 112) < 4] = pal('d84a3a')[0]
    for X, Y in ((40, 170), (54, 178), (30, 184)):                 # ducks
        s.c[np.hypot((x - X) / 5, (y - Y) / 3) < 1] = pal('fffaea')[0]
        s.c[np.hypot(x - X - 5, y - Y) < 1.6] = pal('f0a030')[0]
    s.rough[:] = np.where(sole, .2, .8)
    return s


# ---------- people ----------
KID = dict(skin='warm', hair=pal('120d1a', '221629', '3a2340', '5b3856', '8d5a76'), iris=('1d3b2c', '4f9a63'), locks=folk.tousled, top='knit', seed=7, coat=pal('14414d', '1f6675', '2f8f98', '58b8b4', 'a2e0d0'),
           shirt=pal('7a2f1c', 'c4552f', 'f08a4b', 'ffd08a'), shoes=pal('5a1814', '96281e', 'cc4430', 'ee7a50', 'ffb58a'), head=1.42, body=S(tall=.68, limb=.95))


class Crowned(Robber):
    """The one from the poster. A paper crown, cut with scissors by somebody small. It sits on top of the hair, as in the first film: tall points, red and blue jewels."""
    POINTS, LOW, BAND, HIGH = 7, .285, .352, .468                  # where the paper begins, how high the band goes, how high the points

    def __init__(self, *a, **q):
        super().__init__(*a, **q)

        def paint(w, h):
            s = Skin(max(w, 8), max(h, 8), 5)
            w, h, n = s.w, s.h, self.POINTS
            u, v = (s.x + .5) / w * n + .5, (s.y + .5) / h             # v: 0 at the points, 1 at the hair
            i, c = np.floor(u).astype(int), abs(u % 1 - .5) * 2        # which point, and how far from its middle
            s.tone(np.clip(.66 + (s.blotch(4, 2) - .5) * .35 - .30 * (v > .93) - .22 * (abs(v - .60) < .035) + .2 * (c < .25), 0, 1), pal('8a4a0c', 'c87e16', 'f2b832', 'ffe07a'), .35)
            for r, red, blue in ((.21, 'a83020', '22588c'), (.13, 'f0604a', '6cbcec')):
                m = np.hypot(c * .5, (v - .78) * h / (w / n)) < r
                s.c[m & (i % 2 == 0)], s.c[m & (i % 2 == 1)] = pal(red)[0], pal(blue)[0]
            s.glow[:] = .10
            return s

        def ring(k):                                               # the points are cut out of the shape itself
            n = self.POINTS * 4
            r = folk.loft([(self.HIGH, .150 * k, .158 * k, .010), (self.BAND, .136 * k, .144 * k, .010), (self.LOW, .130 * k, .138 * k, .010)], n)
            for j in range(n):
                i, up = j // 4, 1 - abs((j % 4) - 2) / 2
                tall = self.HIGH - (0, .014, .004, .018, .006, .012, .002)[i % 7]      # no two are the same height
                r[0, j, 2] = self.BAND + (tall - self.BAND) * up
                r[0, j, :2] = r[1, j, :2] + (r[0, j, :2] - r[1, j, :2]) * up
            return r
        dark = lambda w, h: Skin(max(w, 4), max(h, 4), 2).tone(np.full((max(h, 4), max(w, 4)), .5), pal('5a2c08', '7a4410', '9a5c18'), .3)
        for k, r, how in (('crown', ring(1.), paint), ('crown_in', ring(.95), dark)):
            self.fixed[k] = r
            self.parts[k] = folk.Part(f'{self.name}_{k}', r, how, True, (False, False))


class Mom(Robber):
    """One slipper is in the park. She is still looking for it."""
    def shoe(self, c):
        self.first = not getattr(self, 'first', False)

        def bare(w, h):
            s = folk.flesh('warm', 5)(w, h)
            return s
        return bare if self.first else folk.knit(pal('b45a84', 'e48cb0', 'ffc8dc', 'fff0f4'), 5)

    def sole(self):
        self.other = not getattr(self, 'other', False)
        return folk.flesh('warm', 6) if self.other else folk.cloth(pal('8a6a78', 'd4aabc', 'f4dce4'), 5, .3)


THINGS = {'you': (('mug', mug), ('cone0', lambda: cone(0)), ('cone1', lambda: cone(1)), ('cone2', lambda: cone(2))), 'gran': (('knit', knitting),)}
PEOPLE = {
    **townsfolk.FOLK, **townsfolk.POLICE,
    'you': S(shoes=pal('3a5a7a', '5a86a8', '8ab4cc', 'c4dce4', 'f4fafa')), 'gran': WHO['gran'], 'boss': WHO['boss'], 'red': WHO['red'], 'learner': WHO['learner'], 'examiner': WHO['examiner'], 'chief': WHO['chief'], 'cop': WHO['cop'], 'cop2': WHO['cop2'],
    'kid': KID, 'girl': S(skin='fair', top='knit', coat=pal('5a1a4a', '8a2e6c', 'c04a92', 'e484bc', 'ffc4e0'), shirt=pal('e0d2b0', 'f0e6cc', 'fbf4e0'), skirt=.55, trousers=pal('3a1a4a', '5a2e6c', '804a92', 'b084bc'), hair=pal('6a2408', 'a8440e', 'de6e1c', 'f8a040', 'ffd080'), locks=folk.ponytail, seed=33, head=1.42,
                          shoes=pal('d8d4c8', 'eceae0', 'ffffff'), body=S(tall=.60, limb=.95)),
    'mom': S(skin='warm', hair=KID['hair'], iris=KID['iris'], locks=folk.long_hair, top='knit', seed=2, coat=pal('3d0f22', '6b1b33', '9c2b45', 'c9455a', 'e87a7c'), shirt=pal('5c4a55', 'c9b2ae', 'e8d6c8', 'fff1df'), skirt=.66,
             trousers=pal('2a1c3a', '46305a', '6a4c82', '9a78b0'), shoes=pal('b45a84', 'e48cb0', 'ffc8dc', 'fff0f4'), body=S(belly=.3, wide=1.04))}
person = company.maker(PEOPLE, THINGS, {'kid': Crowned, 'mom': Mom})
TALL = PEOPLE['kid']['body']['tall']
CUP = {'mug': ('R', (.02, -.03, -.13), -48, 0)}
CONE = lambda k: {'held': {f'cone{k}': ('R', (0, -.03, -.16), -62, 0)}}
CLIMB = lambda ph: S(yaw=64, lean=10, nod=-16, hips=.70, arms={'L': arm(150 + 14 * ph, 8, 30, 10, 0), 'R': arm(136 - 14 * ph, 8, 34, 10, 0)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.10, -.16 - .06 * ph, .26 + .12 * ph), 'R': (-.08, .02, .10 - .06 * ph)}, toes={'L': -10, 'R': -30})
LEAP = lambda yaw=70, up=0: S(yaw=yaw, lean=14, nod=-8, hips=.72, arms={'L': arm(118, 18, 30, 10, 0), 'R': arm(-40, 20, 40, 10, 0)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.10, -.36, .30), 'R': (-.10, .36, .18)}, toes={'L': 0, 'R': -50}, cloth=(.10, .05), hair=(.05, 0))
HOP = lambda k=1: {**stand(k, yaw=58, lean=14, hips=.56, nod=-6, L=arm(40, 44, 50, 20), R=arm(30, 48, 50, 20), lc='spread', rc='spread')}
CLING = lambda yaw=78: S(yaw=yaw, lean=4, nod=-4, look=-30, hips=.62, arms={'L': arm(96, -10, 84, 40, 20), 'R': arm(78, -10, 92, 44, 20)}, curl={'L': 'grip', 'R': 'grip'}, feet={'L': (.05, -.30, .34), 'R': (-.05, -.28, .20)}, toes={'L': 10, 'R': 0})
RUN = lambda ph, **q: pose(folk.run(ph), yaw=78, **q)
YOU = {
    'coffee': ({**stand(1, yaw=48, nod=-10, look=10, R=arm(36, 8, 96, 26, 40), L=arm(-10, 32, 78, 60), lc='fist', rc='grip'), 'held': CUP}, F('suspicious', 'press')),
    'scold': ({**stand(1, yaw=52, lean=6, nod=-20, look=8, R=arm(30, 8, 96, 26, 40), L=arm(112, 12, 34, 6, 10), lc='point', rc='grip'), 'held': CUP}, F('angry', 'grit')),
    'oops': ({**stand(-1, yaw=48, lean=-6, nod=-14, look=10, shrug=.03, R=arm(30, 8, 96, 26, 40), L=arm(30, 14, 90, 20, 40), lc='spread', rc='grip'), 'held': CUP}, F('nervous', 'press')),
    'foot': ({**stand(-1, yaw=34, lean=10, nod=28, look=0, R=arm(30, 8, 96, 26, 40), L=arm(16, 34, 60, 20, 30), lc='spread', rc='grip'), 'held': CUP}, F('shock', 'gasp')),
    **each('stop', CLING(70), F('panic'), .5), 'cling': (CLING(70), F('terror', 'grit')),
    **cycle('run', 10, lambda ph: RUN(ph, look=0), F('effort')), 'leap': (LEAP(), F('effort', 'gasp')), 'hop': (HOP(), F('effort', 'grit')),
    'give': ({**stand(1, yaw=62, lean=8, nod=-10, R=arm(94, 6, 14, 6, 60), L=arm(-10, 20, 40, 20)), **CONE(0)}, F('hopeful', 'smile')), 'melt': ({**stand(1, yaw=62, lean=8, nod=0, R=arm(94, 6, 14, 6, 60), L=arm(-10, 20, 40, 20)), **CONE(1)}, F('shock', 'oo')),
    'soup': ({**stand(-1, yaw=56, lean=4, nod=16, R=arm(86, 6, 24, 6, 60), L=arm(4, 9, 18, 10), shrug=-.02), **CONE(2)}, F('sad', 'frown')),
    'gone': (stand(-1, yaw=56, lean=5, nod=20, R=arm(82, 8, 26, 6, 60), L=arm(4, 9, 18, 10), rc='spread', shrug=-.02), F('sad', 'frown')),      # it slips out of your hand
    'surf': (S(yaw=66, lean=18, nod=-8, hips=.50, arms={'L': arm(70, 40, 30, 10, 0), 'R': arm(10, 66, 24, 10, 0)}, curl={'L': 'spread', 'R': 'spread'}, feet={'L': (.10, -.26, 0), 'R': (-.10, .26, 0)}, cloth=(.10, .03), hair=(.06, .02)), F('terror', 'scream')),
    **each('got', stand(1, yaw=56, lean=12, nod=-4, R=arm(56, 6, 12, 0, 20), L=arm(20, 16, 40, 14, 30), rc='grip'), F('tired'), .7),
    'pant': (stand(1, yaw=56, lean=14, nod=4, R=arm(56, 6, 12, 0, 20), L=arm(30, 6, 44, 10, 30), rc='grip'), F('tired', 'gasp')),
    'still': (stand(1, yaw=50, nod=6, look=8, R=arm(56, 6, 12, 0, 20), L=arm(4, 9, 18, 10), rc='grip'), F('strict')),
    **each('mom', stand(1, yaw=50, lean=8, nod=12, look=10, R=arm(56, 6, 12, 0, 20), L=arm(-12, 34, 78, 60), rc='grip', lc='fist'), F('angry'), .4),
    'proud': (stand(1, yaw=36, lean=-4, nod=-4, L=arm(-18, 40, 82, 62), R=arm(-18, 40, 82, 62), lc='fist', rc='fist'), F('proud')),
    'high': (stand(-1, yaw=24, lean=-10, nod=-34, look=0, shrug=.02, L=arm(8, 14, 24, 10), R=arm(8, 14, 24, 10), lc='spread', rc='spread'), F('terror', 'gasp'))}
KIDS = {
    'back': (stand(1, yaw=196, nod=4), F('calm')), 'half': (stand(1, yaw=250, nod=2, look=-30), F('calm', 'press')), 'side': (stand(1, yaw=296, nod=6, look=-14), F('suspicious', 'press')),
    **each('lava', stand(1, yaw=336, nod=10, L=arm(6, 10, 14, 10), R=arm(6, 10, 14, 10), lc='fist', rc='fist'), F('strict'), .55),
    'stare': (stand(1, yaw=336, nod=10, L=arm(6, 10, 14, 10), R=arm(6, 10, 14, 10), lc='fist', rc='fist'), F('suspicious', 'press')),
    **cycle('run', 10, lambda ph: RUN(ph), F('hopeful', 'grin')), **{f'catch{m}{i}': (RUN(i / 10, look=-60, twist=-24), F('hopeful', v)) for m, v in (('', 'grin'), ('A', 'ah')) for i in range(10)},
    'leap': (LEAP(), F('hopeful', 'grin')), 'hop': (HOP(-1), F('hopeful', 'grin')),
    'want': (stand(1, yaw=-62, lean=8, nod=4, L=arm(84, 8, 30, 6, 40), R=arm(76, 8, 34, 6, 40), lc='spread', rc='spread'), F('hopeful', 'smile')), 'lost': (stand(-1, yaw=-60, nod=22, L=arm(50, 8, 60, 6, 40), R=arm(40, 8, 60, 6, 40)), F('sad', 'frown')),
    'caught': (stand(-1, yaw=-50, lean=-8, nod=-8, L=arm(66, 24, 20, 0, 20), R=arm(10, 14, 30, 10)), F('shock', 'gasp')),
    **each('cross', stand(1, yaw=-34, nod=-10, L=arm(50, 20, 20, 0, 20), R=arm(34, 16, 126, 0, 20), rc='point'), F('proud'), .5),
    'cool': (stand(1, yaw=-34, nod=-10, L=arm(50, 20, 20, 0, 20), R=arm(8, 12, 20, 10)), F('calm', 'press')), 'worry': (stand(-1, yaw=-44, nod=-16, shrug=.03, L=arm(66, 20, 20, 0, 20), R=arm(30, 10, 100, 40, 40)), F('nervous', 'press')),
    **each('church', stand(1, yaw=-28, nod=-14, tilt=6, L=arm(50, 20, 20, 0, 20), R=arm(8, 12, 20, 10)), F('kind'), .7),
    'grin': (stand(1, yaw=-28, nod=-14, tilt=6, L=arm(50, 20, 20, 0, 20), R=arm(8, 12, 20, 10)), F('kind', 'grin')), 'high': (stand(1, yaw=-14, nod=-32, L=arm(8, 12, 20, 10), R=arm(8, 12, 20, 10)), F('hopeful', 'smile'))}
GIRL = {'stand': (stand(1, yaw=70, nod=4), F('calm', 'press')), 'point': (stand(1, yaw=74, lean=4, nod=-10, R=arm(116, 8, 10, 0, 10), rc='point'), F('hopeful', 'smile')), 'pleased': (stand(1, yaw=60, nod=-28, L=arm(20, 8, 110, 40, 20), R=arm(24, 8, 110, 40, 20)), F('hopeful', 'grin'))}
UP = lambda f, g: {**cycle('run', 10, lambda ph: RUN(ph), f), 'climb0': (CLIMB(0), f), 'climb1': (CLIMB(1), f), 'leap': (LEAP(), f), 'hop': (HOP(), g), 'cling': (CLING(74), g), 'walk': (stand(1, yaw=60, nod=2), F('calm')),
                   'perch': (stand(-1, yaw=36, lean=4, nod=16, hips=.70, L=arm(16, 26, 40, 14, 30), R=arm(16, 26, 40, 14, 30)), g), 'turn': (stand(1, yaw=60, nod=-2, look=16, L=arm(12, 10, 30, 14), R=arm(12, 10, 30, 14)), F('nervous', 'press'))}
BOW = {**{f'bow{i}': (stand(1, yaw=70, lean=(6, 30, 52)[i], nod=(0, 14, 24)[i], hips=.74, L=arm(6, 8, 20, 10), R=arm(40, -4, 88, 40, 30)), F('kind', 'smile') if i == 0 else F('nervous', 'press')) for i in range(3)}}
SALUTE = {'guard': (stand(1, yaw=14, L=arm(4, 8, 8, 4), R=arm(4, 8, 8, 4), nod=-2), F('suspicious', 'press')), 'salute': (stand(1, yaw=14, L=arm(4, 8, 8, 4), R=arm(70, 34, 128, 20, 20), nod=-2), F('suspicious', 'press'))}
_kn = {'held': {'knit': ('LR', (0, -.04, -.76), -34, 0)}}
WALL = .95                                                     # her garden wall. She has sat on it since she was eighty
KNIT = lambda i, **q: seated(**{**dict(top=WALL, floor=None, tall=.90, yaw=34, lean=8, nod=14, twist=-6, L=arm(36, 8, 86 + 8 * i, 30, 0), R=arm(36, 8, 94 - 8 * i, 30, 0), lc='pinch', rc='pinch'), **q})
GRAN = {**{f'knit{i}': ({**KNIT(i), **_kn}, F('calm')) for i in (0, 1)}, **each('again', {**KNIT(0, nod=-8, look=10), **_kn}, F('tired'), .5), 'hush': ({**KNIT(0, nod=-6, look=30), **_kn}, F('shock', 'press'))}
CHIEF = {**UP(F('scared', 'gasp'), F('nervous', 'grit')), **each('nobody', stand(1, yaw=20, lean=0, nod=-6, L=arm(60, 58, 14, 0, 20), R=arm(60, 58, 14, 0, 20), lc='spread', rc='spread'), F('angry'), .6),
         'tip0': (stand(-1, yaw=20, lean=6, nod=6, L=arm(80, 62, 14, 0, 20), R=arm(40, 58, 14, 0, 20), lc='spread', rc='spread', hips=.72), F('shock', 'oo')), 'tip1': (stand(1, yaw=20, lean=-6, nod=8, L=arm(40, 58, 14, 0, 20), R=arm(84, 62, 14, 0, 20), lc='spread', rc='spread', hips=.72), F('panic', 'gasp'))}
POLICE = 'cop2', 'cop5', 'cop4', 'cop3', 'cop6', 'cop'
CROWD = 'boss', 'cop2', 'cop5', 'examiner', 'lady', 'gardener', 'builder', 'cop4', 'baker', 'student', 'punk', 'cop3', 'grandpa', 'postie', 'nurse', 'cop6', 'red', 'learner'      # eighteen people, nobody twice
CASTING = {'you': (person('you'), YOU), 'kid': (person('kid'), KIDS), 'girl': (person('girl'), GIRL), 'gran': (person('gran'), GRAN), 'chief': (person('chief'), CHIEF),
           **{k: (person(k), {**UP(F('scared', 'gasp'), F('nervous', 'press')), **(SALUTE if k in POLICE else BOW)}) for k in CROWD}}
SQUEEZE = lambda **q: S(**{**dict(yaw=30, lean=6, nod=6, hips=.46, arms={'L': arm(40, 4, 120, 30, 30), 'R': arm(44, 4, 116, 30, 30)}, curl={'L': 'rest', 'R': 'rest'}, feet={'L': (.10, -.10, 0), 'R': (-.10, .02, 0)}), **q})
NEAR = {'you': (person('you'), {**{k: v for k, v in YOU.items() if k.startswith(('mom_', 'got_')) or k in ('pant', 'still', 'proud', 'high')},
                                'listen': (SQUEEZE(look=-10, nod=-10), F('scared', 'press')), 'see': (SQUEEZE(look=34, nod=8), F('shock', 'press')), 'slot': (SQUEEZE(look=0, nod=-6), F('terror', 'press'))}),
        'kid': (person('kid'), {**{k: v for k, v in KIDS.items() if k.startswith(('lava_', 'cross_', 'church_')) or k in ('stare', 'cool', 'worry', 'grin', 'high', 'caught')},
                                **each('hide', SQUEEZE(yaw=-34, hips=.60, nod=-14, look=-10, arms={'L': arm(20, 6, 40, 10, 30), 'R': arm(52, 6, 128, 10, 30)}, curl={'L': 'rest', 'R': 'point'}), F('hopeful'), .4)})}
HANDS = dict(L=arm(92, -2, 118, 26, 40), R=arm(92, -2, 118, 26, 40), lc='spread', rc='spread')
MOMS = {'mom': (person('mom'), {**each('ten', stand(1, yaw=6, nod=12, **HANDS), F('kind'), .8), 'peek': (stand(1, yaw=6, nod=6, look=14, L=arm(92, -2, 118, 26, 40), R=arm(74, 16, 118, 10, 40), lc='spread', rc='spread'), F('kind', 'grin'))})}
company.breathe(CASTING), company.breathe(NEAR), company.breathe(MOMS)
SEATED = {'gran': [(WALL, None, 34, ('knit0', 'knit1', 'again_press', 'hush'))]}
tall_of = lambda who: PEOPLE[who].get('body', {}).get('tall', 1.)
BIG = 14.                                                      # Mom
FINE = P * .62
close = lambda: {k: cutouts.sprites(f'{FILM}_close_{k}', make, poses, FINE, far=False) for k, (make, poses) in NEAR.items()}      # for every shot from close by


def burning_sky(k):
    """The day, and what a kid can do to it."""
    s = day('noon')
    if k == 'hot':
        s.c = np.clip(s.c ** 1.5 * A((1.25, .56, .30)), 0, 1).astype(s.c.dtype)
        s.glow *= .8
    if k == 'cold':
        s.c = np.clip(s.c * A((.60, .68, .80)), 0, 1).astype(s.c.dtype)
        s.glow *= .7
    return s


def strip(s, a, b):
    """Some columns of a picture."""
    q = Skin(b - a, s.h, 1)
    for k in ('a', 'c', 'glow', 'rough', 'up'):
        v = getattr(s, k, None)
        if isinstance(v, np.ndarray) and v.shape[:2] == (s.h, s.w):
            getattr(q, k)[...] = v[:, a:b]
    return q


LIGHT = {                                                      # sun: color and strength, sky lamp, air, grade, how much the lava shines
    'day': ((1, .95, .84), 700, (.72, .86, 1), 1000, (.215, .235, .255), ('1c2c44', '6e8898', 'fff6dc', .16)),
    'hot': ((1, .74, .50), 430, (1, .72, .60), 420, (.150, .080, .050), ('2a0e14', '8a4a34', 'ffd89a', .22)),
    'cold': ((.80, .90, 1), 340, (.70, .84, 1), 420, (.120, .140, .165), ('141c2c', '5c7080', 'f0f4ea', .20))}
FRONT, DEEP, PX = -7.4, 9.8, .018                              # the lava: where it begins, how far it goes, the size of its pixels
LONG, MIDDLE = 34., 4.


class Day(town.Town):
    """The same street on a clear morning. Everybody is being very careful."""
    air, mood, colors = LIGHT['day'][4], (1.4, 1.2, .54), LIGHT['day'][5]
    wide = 1.25

    def more(self):
        super().more()
        self.cast = company.load(FILM, CASTING, P)
        self.fine = close()
        self.big = cutouts.sprites(f'{FILM}_mom', MOMS['mom'][0], MOMS['mom'][1], P * 1.5 / BIG, far=False)

    def build(self):
        from street import flowers
        self.street()
        self.sky_.hide_render = True
        town.fade([o for o in bpy.data.objects if o.name.startswith(('pane', 'shop', 'sdoor', 'post', 'bankwin'))], off=.35)
        self.skies = {k: slab(f'sky_{k}', burning_sky(k), (0, 26.4, -4), .01, pixel=.055) for k in LIGHT}
        put = lambda n, s, x, y, z=0., thick=.05, turn=0.: slab(n, s, (x, y, z), thick, turn, pixel=P)
        K = self.cuts
        slab('church2', town.church(), (18.6, 13, 2.6), .05, pixel=.026)
        # --- her wall, a crate, signs
        put('wall', town.bricks(N(1.9), N(WALL - .08), town.SLATE, 4), 9.75, 1.02, 0, .34)
        put('cap', town.plate(N(2.0), 8, town.SAND, 3, (90, 0), .4, .5), 9.75, .98, WALL - .08, .44)
        put('ivy', flowers(N(1.7), N(.42), 12), 9.75, .96, 0, .02), put('roses', flowers(N(1.8), N(.40), 21), 9.75, 1.40, WALL - .04, .02)
        self.crates = [put('crate', K['crate'], 5.0, 1.0, 0, .4), put('crate', K['crate'], 5.02, 1.0, .55, .4)]
        cup = mug()
        cup.c = cup.c * np.array((.50, .52, .62))                 # he stands in his own shadow, and so does the mug
        # Match the held props in company.maker. Rotate around the body of each
        # object, not the bottom of its picture, once it leaves the hand.
        self.loose = []
        for tag, skin, center in (('mug_', cup, 12), ('cone_', cone(2), 11)):
            prop = slab(tag, skin, (0, 0, -9), .012, pixel=.0105)
            for vertex in prop.data.vertices:
                vertex.co.z -= center * .0105
            self.loose.append(prop)
        self.mine = put('mine', town.pillar(), 3.95, .50, 0, .45)
        note = Skin(52, 38, 3)
        note.a = (note.x + note.y > 3)
        note.tone(np.clip(.85 + (note.blotch(9, 3) - .5) * .2, 0, 1), pal('d8ccaa', 'f4ecd0', 'fffbe8'), .3)
        for i, q in enumerate(('MINE.', 'NOT A', 'CHAIR.')):
            note.c[letters(note, q, 26, 8 + 11 * i, 11)] = pal('8a1c1c')[0]
        self.note = put('note', note, 3.95, .485, .74, .006)
        # --- what they ask for, they get
        self.bus = slab('bus', bus(), (0, 0, 0), 1.2, pixel=P)
        w = Skin(74, 74, 3)
        R = np.hypot(w.x - 36.5, w.y - 36.5)
        w.a = R < 34
        w.tone(np.clip(.6 - R / 80 + (w.blotch(6, 3) - .5) * .3, 0, 1), pal('0c0e14', '1c2028', '363c48'), .3)
        w.tone(np.clip(.8 - (w.x + w.y) / 160 - .4 * ((np.degrees(np.arctan2(w.y - 36.5, w.x - 36.5)) % 60) < 8), 0, 1), pal('5a6470', 'a4acb0', 'e8ecec'), .3, R < 20)
        self.wheels = [slab('wheel', w, (0, 0, 0), .22, pixel=P) for _ in range(2)]
        for o in self.wheels:
            o.data.transform(Matrix.Translation((0, 0, -37 * P)))
        stop = town.signpost(['TOWN', 'AND BACK'], big='9', w=70, size=13, post=170)
        self.pole = put('busstop', stop, -5.35, .95, 0, .04)
        self.pram, self.box = put('pram', pram(), 5.55, .15, .30, .30), put('podium', town.plate(N(1.6), N(.30), pal('5a1018', '96202a', 'd04038'), 3, (0, 0), .4, .6), 5.55, .0, 0, .7)
        self.toys = [put('toys', town.shop_sign('TOY SHOP', N(2.6), pal('3a1a5a', '5a2e8a', '8a58bc'), pal('ffe48a')[0], 26, 34), 4.85, 2.34, 1.98, .08), put('toyboard', town.aboard(['BY ORDER', 'OF ANYBODY', 'UNDER TEN'], '3a1a5a', gold=(2,), w=82), 6.55, 1.64)]
        # --- a week without a Monday
        self.week = [put('easel', easel(N(1.5), N(2.35)), 18.65, 1.30, 0, .05), put('calendar', calendar(), 18.65, 1.20, .62, .03), put('hours2', town.signpost(['OPEN', 'TUESDAY', 'TO', 'SUNDAY'], '1c4a3a', w=88, size=17, post=62), 20.35, 1.05, 0, .05)]
        self.peep = []                                             # who is in there?
        for shut in (0, 1):
            e = Skin(26, 9, 3)
            e.a = np.hypot((e.x - 12.5) / 13, (e.y - 4) / 5) < 1
            e.c[:] = pal('0a0408')[0]
            for X in (5, 9, 16, 20):
                m = (abs(e.x - X) < 1.6) & (abs(e.y - 4) < (.6 if shut else 2.1))
                e.c[m] = pal('fff4dc' if not shut else 'c48a62')[0]
                if not shut:
                    e.c[m & (abs(e.x - X) < .8) & (e.y > 3)] = pal('141018')[0]
            self.peep.append(slab(f'peep{shut}', e, (3.93, .47, 1.06), .006, pixel=P))
        # --- lava
        w, h = int(LONG / PX), int(DEEP / PX)
        L = lava(w, h, 1)
        self.molten = slab('molten', L, (MIDDLE, FRONT, 0), .02, pixel=PX, tile=.004)
        C = stone(w, h, 1)
        n = 34
        self.strips = []
        for i in range(n):
            a, b = w * i // n, w * (i + 1) // n
            X = MIDDLE - LONG / 2 + (a + b) / 2 * PX
            q = [slab(k, strip(s, a, b), (X, FRONT, 0), .02, pixel=PX, tile=.004) for k, s in (('hotstrip', L), ('coldstrip', C))]
            self.strips.append((X, *q))
        for o in (self.molten, *[o for q in self.strips for o in q[1:]]):
            o.rotation_euler = (math.radians(-90), 0, 0)
        self.waves = [slab(f'wave{i}', wave(i + 1), (0, 0, 0), .5, pixel=.0145) for i in range(3)]
        self.case = slab('case', suitcase(), (0, 0, 0), .42, pixel=P)
        self.pops = [[slab('pop', bubble(k), (0, 0, 0), .02, pixel=P) for k in range(5)] for _ in range(9)]
        v, u = np.mgrid[0:90, 0:20] / A([90., 20.])[:, None, None]
        self.heat = [shine(f'heat{i}', np.clip(v, 0, 1)[..., None] ** 2.0 * A((1, .36, .08)), (0, y, 0), (24, hh), k, flat=True, steps=0) for i, (y, hh, k) in enumerate(((-2.2, 2.4, .20), (1.9, 3.6, .34)))]
        self.embers, self.ember = Bits('embers', 150, (1, .50, .12), 7.), np.random.default_rng(4).random((150, 5))
        # --- people
        for o in bpy.data.objects:
            if o.name.startswith('treeC'):                         # it stood in front of the phone box
                o.location.x += 3.3
            elif o.name.startswith('bunting') and o.location.x > 12:      # and these hung in front of your face
                o.location.z += 40
        self.trees[2].x += 3.3
        r_ = town.road(38, -14, zebra=town.ZEBRA)                  # the pavement goes on towards us
        k, m = N(1.0), N(8.0)
        fore = Skin(r_.w, m, 1)
        way = r_.h - k + np.arange(m) % k
        fore.c, fore.up, fore.rough = r_.c[way], r_.up[way], r_.rough[way]
        fore = slab('fore', fore, (5, -13.2, -.02), .02, pixel=P, tile=.004)
        fore.rotation_euler = (math.radians(-90), 0, 0)
        self.who = {k: Actor(self, k, self.cast[k], pixel=P) for k in ('you', 'kid', 'girl', 'gran', 'chief')}
        self.crowd = company.many(self, self.cast, CROWD, 18)
        self.near_ = {k: Actor(self, f'near_{k}', self.fine[k], pixel=FINE) for k in ('you', 'kid')}
        self.mom = Actor(self, 'mom', self.big, size=BIG, pixel=P * 1.5 / BIG)
        self.cars = [Car(k, k) for k in ('taxi', 'cherry', 'bakery', 'plum', 'wagon', 'chiefs')]
        # --- light
        self.rims(warm=(1, .84, .62), cold=(.66, .80, 1), face=70, tone=(1, .95, .88))
        for i, X in enumerate((-3.6, -1.2, 1.2, 3.6)):
            self.lamp(f'lava{i}', (X, -1.6, .3), (X, -1.2, 4), 1.6, 0, (1, .40, .10))
        self.lamp('lavab', (0, .9, .3), (0, 3.4, 3.2), 3.4, 0, (1, .42, .12))
        self.lamp('spot', (0, -9, 20), (0, 2, 19), 3., 0, (1, .92, .78))
        self.shade = slab('shade', Skin(40, 40, 1), (0, -5.2, 7.6), .02, pixel=.3)      # somebody stands in the sun
        self.shade.rotation_euler = (math.radians(-90), 0, 0)
        self.steam = [shine(f'steam{i}', cloud(70, 80, 60 + i, (.80, .86, .92), lambda x, y: np.clip(1 - np.hypot(x - .5, y - .5) * 2.1, 0, 1) ** .8), (0, 0, 0), (1.7, 1.9), .8, flat=True, steps=0) for i in range(26)]
        self.smoke1 = [shine(f'wisp{i}', cloud(24, 60, 90 + i, (.62, .56, .54), lambda x, y: np.clip(1 - abs(x - .5 - .12 * np.sin(y * 9)) * 4, 0, 1) * np.clip(y * 3, 0, 1) * np.clip((1 - y) * 4, 0, 1)), (0, 0, 0), (.34, .85), .8, flat=True, steps=0) for i in range(3)]
        self.splash = [self.scraps(f'splash{i}', 90, (1, .46, .10), (0, 0, .3), (.34, .3, .05), ((1.0, .5, 1.0), (0, -.3, 2.6)), glow=4.5, big=4, g=5.0, drag=.7, seed=3 + i) for i in range(6)]
        self.drips = self.scraps('drips', 34, (.95, .70, .72), (0, 0, 0), (.05, .03, .06), ((.12, .05, .2), (0, 0, -.1)), big=3, g=4.5, drag=.3, seed=2)
        self.dustup = self.scraps('dustup', 70, (.74, .70, .62), (0, 0, .05), (.9, .3, .04), ((1.4, .3, .4), (0, -.1, .5)), big=4, g=.8, drag=2., seed=6)
        self.sparkle = self.scraps('sparkle', 40, (1, .9, .55), (0, 0, 0), (1.4, .2, .8), ((.5, .1, .5), (0, 0, .3)), glow=3., big=2, g=.4, drag=1.6, seed=9)

    def follow(self, x, y=0., z=0.):
        """The lamp for the faces goes along when they stand high up."""
        super().follow(x, y, z)
        o = self.lamps['face'][0]
        o.location = x - 1.2, min(y, 0) - 2.6, 2.2 + z
        o.data.energy = self.lamps['face'][1] * (2.6 if z > 2 else 1.3)
        aim(o, (x, y, 1.0 + z))

    def light(self, k, x, mix=0., to='hot', shade=1.):
        a, b = LIGHT[k], LIGHT[to]
        m = lambda i: tuple(np.array(a[i]) * (1 - mix) + np.array(b[i]) * mix) if isinstance(a[i], tuple) and not isinstance(a[i][0], str) else a[i] * (1 - mix) + b[i] * mix if np.isscalar(a[i]) else (b[i] if mix > .5 else a[i])
        sun, sky = self.lamps['sun'][0], self.lamps['sky'][0]
        sun.data.color, sun.data.energy, sun.location = m(0), m(1) * shade, (x + 3.4, -6.4, 9.)
        aim(sun, (x, 1., .9))
        sky.data.color, sky.data.energy = m(2), m(3) * (.45 + .55 * shade)
        self.s.world.color, self.colors = m(4), m(5)
        for n, o in self.skies.items():
            o.hide_render = n != (to if mix > .5 else k)
            o.location.x, o.scale = x, (self.wide, 1, self.wide)
        self.ray.hide_render = True
        for o in (*self.halos, *self.beacons[1::2]):               # the crossing on this side would stand in the picture
            o.hide_render = True
        for o in self.beacons[::2]:
            o.hide_render = bool(1. < x < 5.)
        for n, (o, e) in self.lamps.items():
            if n.startswith(('shop', 'post')):
                o.data.energy = e * .15

    def base(self, t, x, k='day', level=None, mix=0., to='hot', wide=1.25, shade=1.):
        """level: how high the lava stands. None: there is none."""
        self.wide = wide
        for a in (*self.who.values(), *self.near_.values(), *self.crowd, self.mom):
            a.hide()
        for i, o in enumerate(self.crates):
            o.location = (5.0 + .02 * i, 1.0, .55 * i)
        for o in self.loose:
            o.hide_render = True
        for f in (*self.splash, self.drips, self.dustup, self.sparkle):
            f(0)
        for o in (self.bus, *self.wheels, self.pram, self.box, *self.toys, *self.waves, self.case, self.molten, self.shade, *self.steam, *self.smoke1, *self.heat, *self.peep, *[o for q in self.strips for o in q[1:]], *[o for q in self.pops for o in q]):
            o.hide_render = True
        self.embers.o.hide_render = True
        for c in self.cars:
            c.show(False)
        self.view(x)
        self.life(t, .2 if level is not None else None, at=(x + .9, 1.3))
        self.light(k, x, mix, to, shade)
        T_ = pace.now(t)
        self.lamps['spot'][0].data.energy = 0
        if level is None:
            for i in range(4):
                self.lamps[f'lava{i}'][0].data.energy = 0
            self.lamps['lavab'][0].data.energy = 0
        else:
            self.flood(T_, x, level)
        q = f'knit{int(step(t) * 3) % 2}'
        self.who['gran'].show(q, 9.75, 0, 1.12)

    def flood(self, T_, x, z, much=1., strips=False):
        if not strips:
            self.molten.hide_render, self.molten.location = False, (MIDDLE + 1.6 * math.sin(T_ * .06), FRONT, z + .012 * math.sin(T_ * 1.7))
        k = much * (.86 + .10 * math.sin(T_ * 3.1) + .05 * math.sin(T_ * 7.7))
        for i in range(4):
            o = self.lamps[f'lava{i}'][0]
            o.data.energy, o.location = 30 * k, (x + (-3.6, -1.2, 1.2, 3.6)[i], -1.9, z + .12)
        o = self.lamps['lavab'][0]
        o.data.energy, o.location = 78 * k, (x, .3, z + .14)
        for i, o in enumerate(self.heat):
            o.hide_render, o.location = False, (x, o.location.y, z + (1.2, 1.8)[i])
            power(o, (.12, .22)[i] * k)
        q = self.ember
        self.embers.o.hide_render = False
        u = (q[:, 2] + T_ * (.10 + .16 * q[:, 3])) % 1
        self.embers.put(np.stack([x - 5 + 10 * q[:, 0] + .25 * np.sin(T_ * 1.7 + 9 * q[:, 4]), -3.0 + 5 * q[:, 1], z + .1 + 4.6 * u], 1), *(2 * [P * (.5 + .9 * q[:, 4]) * (1 - u) ** .5 * much]))
        for i, pop in enumerate(self.pops):                        # they swell, they burst, somewhere else another one begins
            c = (T_ + i * .37) / 1.5
            n, u = int(c), c % 1
            r = np.random.default_rng(i * 97 + n * 13).random(2)
            j = min(int(u * 6), 4)
            if u < .90 and much > .5:
                o = pop[j]
                o.hide_render, o.location = False, (x - 3.4 + 6.8 * r[0], -2.9 + 3.2 * r[1], z + .01)

    PERCH = [                                                      # who, where from, where to: right, deep, high, how they stand there
        (0, 6.2, 6.55, 1.62, 1.06, 'hop'), (1, 8.4, 7.35, 1.40, .62, 'perch'), (2, 7.7, 8.36, 1.30, 1.50, 'cling'), (3, 4.2, 5.02, 1.12, 1.10, 'perch'), (4, 10.6, 11.35, 1.92, 1.98, 'perch'), (5, 12.0, 11.2, 1.90, .98, 'hop'),
        (6, None, 8.0, 2.62, 5.90, 'turn'), (7, None, 9.4, 2.62, 5.90, 'perch'), (8, None, 6.05, 2.62, 7.52, 'turn'), (9, None, 3.9, 2.62, 7.52, 'turn'), (10, None, 1.1, 2.62, 5.90, 'turn'), (11, None, 12.6, 2.62, 6.10, 'perch'), (12, None, 15.2, 2.62, 7.52, 'turn'),
        (13, -.9, .10, 1.86, 1.42, 'hop'), (14, None, 2.1, 2.62, 5.90, 'perch'), (15, None, -4.4, 1.98, 4.40, 'turn'), (16, None, -2.4, 1.98, 4.40, 'perch')]

    def refuge(self, t, start=None, stare=False):
        """Everybody is up on something. start: the second at which they notice; they have practised this."""
        h = step(t)
        for i, x0, x, y, z, how in self.PERCH:
            a = self.crowd[i]
            left = i % 3 == 1 and x0 is None or x0 is not None and x < x0
            if start is None or h > start + 1.15 + .05 * (i % 5):
                a.show('turn' if stare and how != 'cling' else how, x, z, y, left=i % 2 == 1 and not stare)
                continue
            u = h - start - .06 * (i % 5)
            if x0 is None:                                         # they come up behind the edge of the roof
                if u > .35:
                    k = SM((u - .35) / .45)
                    a.show(f'climb{int(h * 8) % 2}' if k < .8 else how, x, z - 1.5 * (1 - k), y + .5)
                continue
            if u < 0:
                a.show('walk' if u < -.35 else 'turn', x0 - .5 * max(-u - .35, 0) * (1 if x > x0 else -1), 0, y - .3, left=left)
            elif u < .40:
                a.show(f'run{int(h * 20) % 10}', x0 + (x - x0) * .55 * u / .40, 0, y - .3 + .3 * u / .40, left=left)
            else:
                f = min((u - .40) / .50, 1)
                a.show('leap' if f < .85 else how, x0 + (x - x0) * (.55 + .45 * f), z * f + .8 * 4 * f * (1 - f) * .5, y, left=left)

    # ---- a day like any other ----
    def drive(self, x, z=0., tip=0., y=.1, roll=0.):
        """The bus and its wheels. tip: how far its nose points up."""
        m = Matrix.Translation((x, y, z + .05)) @ Matrix.Rotation(math.radians(-tip), 4, 'Y')
        self.bus.hide_render, self.bus.matrix_world = False, m
        for o, wx in zip(self.wheels, (N(1.05) * P - 2.6, 2.6 - N(1.25) * P)):
            o.hide_render, o.matrix_world = False, m @ Matrix.Translation((wx, -.10, .36)) @ Matrix.Rotation(roll, 4, 'Y')

    def town_(self, t):
        """She points. It goes. Nobody on board turns a page faster because of that."""
        self.base(t, -5.2, wide=1.9)
        h = step(t)
        up = max(t - .30, 0)
        z = .55 * up ** 2 + .12 * up
        for i, o in enumerate(self.crates):
            o.location = (-8.02 + .02 * i, .10, .55 * i)
        self.who['girl'].show(DO['town_']['girl'].at(t), -8.0, 1.10, -.05)
        self.drive(-4.75 + .22 * up ** 2, z, tip=9 * SM(up / 1.6) + 1.2 * math.sin(t * 5), roll=t * 1.2)
        self.dustup(t - .40, (-4.8, -.2, 0))
        self.crowd[0].show('turn', -5.95, 0, .72)                  # he has seen this before
        r = min(3.4 * t, 5.4)                                      # and somebody is too late for it
        self.crowd[1].show(f'run{int(h * 17) % 10}' if r < 5.4 else 'turn', -9.6 + r, 0, .55)
        self.crowd[2].show('turn', -3.0, 0, 1.30, left=True)
        self.follow(-7.2, .2)
        k = SM((t - .5) / 2.4)
        self.look((-5.55 + .20 * k, -10.4 - .5 * k, 1.85 - .75 * k), (-5.55 + .25 * k, .4, 2.05 + 1.75 * k), 31 - 2 * k, 6.5, focus=10.5, shake=.003, roll=.5 * math.sin(t), t=t)

    def polite(self, t):
        """The deepest bow of the day."""
        self.base(t, 5.5)
        for o in (self.pram, self.box, *self.toys):
            o.hide_render = False
        self.pram.location.z = .30 + .012 * abs(math.sin(t * 7))
        d = lambda a: f'bow{int(np.clip((step(t) - a) * 7, 0, 2))}'
        self.crowd[0].show(d(.30), 4.55, 0, -.10)
        self.crowd[3].show(d(.45), 6.62, 0, -.15, left=True)
        self.crowd[4].show(d(.62), 4.05, 0, .55)
        self.crowd[5].show(d(.75), 7.10, 0, .60, left=True)
        self.crowd[2].show('guard', 4.02, 0, 1.95), self.crowd[1].show('salute' if t > 1.1 else 'guard', 5.74, 0, 1.95, left=True)
        self.follow(5.55, 0)
        k = SM(t / 2.2)
        self.look((5.50, -6.4 + .9 * k, 1.05 + .25 * k), (5.45, .3, 1.42 - .10 * k), 44, 5.5, focus=6.3 - .8 * k, shake=.002, t=t)

    def monday(self, t):
        """It is not covered up. It is gone."""
        self.base(t, 19.0)
        h = step(t)
        u = min(1.15 * t, 1.38)
        self.crowd[3].show('turn' if u >= 1.38 else f'run{int(h * 9) % 10}', 15.9 + u, 0, 1.05)
        self.follow(18.2, .8)
        self.smoke1[0].hide_render, self.smoke1[0].location = False, (17.86, 1.17, 1.98 + .10 * math.sin(t * 2))
        power(self.smoke1[0], .35)
        k = SM((t - 1.0) / 2.6)
        self.look((18.75 - .35 * k, -7.2 + 4.9 * k, 1.50 + .05 * k), (18.75 - .42 * k, 1.2, 1.55 - .05 * k), 41 + 5 * k, 5.5, focus=8.4 - 4.9 * k, shake=.002, t=t)

    def letterbox(self, t):
        """It says so on the note. It is a very clear note."""
        self.base(t, 3.6)
        a = DO['letterbox']
        self.who['you'].show(a['you'].at(t), 2.88, 0, .30)
        self.who['kid'].show(a['kid'].at(t), 3.95, 1.41, .52)
        self.crowd[0].show('walk' if t < 1.0 else 'turn', 6.0 - .5 * min(t, 1.0), 0, 1.35, left=True)
        self.follow(3.4, .3)
        k = SM((t - .8) / 2.6)
        self.look((3.30 + .12 * k, -5.9 + 1.7 * k, 1.35 + .10 * k), (3.42 + .10 * k, .4, 1.55 + .32 * k), 46, 5., focus=6.2 - 1.7 * k, shake=.002, t=t)

    def lava(self, t):
        """Six words would have been worse."""
        self.base(t, 3.9, mix=.45 * SM((t - 2.4) / 1.2), wide=1.5)
        self.near_['kid'].show(DO['lava']['kid'].at(t, said('lava')), 3.95, 1.41, .52)
        self.follow(3.95, .5, 1.3)
        k = SM(t / 3.4)
        self.look((3.70, -2.75 + .95 * k, 1.55 + .25 * k), (3.96, .5, 2.30 + .05 * k), 46 + 8 * k, 3.4, focus=3.35 - .95 * k, shake=.0015, roll=-1.6 * k, t=t)

    def slipper(self, t):
        """Something smells of rubber."""
        self.base(t, 2.9, level=-.05 + .062 * SM((t - .45) / .7), mix=.45 + .55 * SM(t / 1.2))
        a = DO['slipper']['you'].at(t)
        hop = max(math.sin(min(max((t - 1.02) / .34, 0), 1) * math.pi), 0)
        self.who['you'].show(a, 2.88, .30 * hop, .30)
        for i, o in enumerate(self.smoke1):
            u = (t * 1.1 + i * .33) % 1
            o.hide_render, o.location = False, (2.78 + .14 * i + .05 * math.sin(t * 3 + i), .20, .12 + .55 * u)
            power(o, 1.1 * math.sin(u * math.pi) * SM(t / .4))
        T = t - 14 / 12                                        # nobody jumps with a full mug
        if T >= 0:
            hx, hz = hand(YOU['hop'][0], 'R')
            self.loose[0].hide_render = False
            release = .30 * math.sin((14 / 12 - 1.02) / .34 * math.pi)
            self.loose[0].location = (2.88 + hx + .02 + .75 * T, .27 - .15 * T,
                                      hz + release - .13 + 12 * .0105 + .65 * T - 4.9 * T * T)
            self.loose[0].rotation_euler = (0, 5.5 * T, math.radians(10))
        self.follow(2.9, .3, -.7)
        self.look((2.62, -1.85, .42), (2.90, .3, .30), 40, 3.2, focus=2.15, shake=.002 + .006 * (t > .5), t=t)

    # ---- the drill ----
    def again(self, t):
        """Two seconds. The record is one point eight."""
        k = SM((t - 1.0) / .8)
        lv = -.05 + .20 * SM((t - 1.75) / 1.1)
        self.base(t, 8.6 if t > 1.0 else 9.4, level=lv if t > 1.7 else None, mix=.45 + .55 * SM((t - 1.6) / 1.0), wide=1.7)
        self.refuge(t, start=.85)
        self.who['gran'].show(DO['again']['gran'].at(t, said('again')), 9.75, 0, 1.12)
        self.follow(9.6 - .8 * k, .9 - .6 * k, .5)
        self.look((9.55 - 1.0 * k, -3.0 - 6.6 * k, 1.75 + .75 * k), (9.72 - 1.1 * k, 1.1, 1.62 + 1.45 * k), 50 - 13 * k, 4.8, focus=4.1 + 6.4 * k, shake=.003 + .004 * k, t=t)

    def stop(self, t):
        """This post belongs to you now."""
        self.base(t, 1.9, level=.15, mix=1)
        self.refuge(t + 9)
        self.crowd[14].hide()
        c = self.cars[0]
        c.show(True), c.put(2.55, .35, -.08 + .02 * math.sin(t * 3), roll=0)
        self.who['you'].show(DO['stop']['you'].at(t, said('stop')), .60, .72, 1.28)
        self.who['kid'].show('grin' if t < 1.0 else 'stare', 2.45, 1.25 + .02 * math.sin(t * 3), .35)
        self.follow(1.2, .9, .6)
        self.look((1.55, -4.9 + .5 * t, 1.75), (1.52, .9, 1.82), 42, 5., focus=6.0 - .5 * t, shake=.004, roll=1.5 * math.sin(t * 2), t=t)

    ROOFS = [('wagon', -9.9, 1.99, -1.40, .83), ('bakery', -5.9, 1.99, -1.40, .83), ('taxi', -2.75, 1.33, -.53, .26), ('plum', .35, 1.50, -.86, .24), ('cherry', 2.75, 1.44, -.12, .17), ('chiefs', 5.6, 1.50, -.86, .24)]

    def path(self, x):
        """Where somebody who runs over the roofs is right now: how high, on which roof (or None), how far through the jump."""
        for i, (_, X, z, a, b) in enumerate(self.ROOFS):
            if x <= X + b + .06:
                if x >= X + a - .06:
                    return z, i, 0.
                _, X0, z0, _, b0 = self.ROOFS[i - 1] if i else (0, x - 1, z, 0, 0)
                u = (x - X0 - b0) / (X + a - X0 - b0)
                return z0 + (z - z0) * u + 2.4 * u * (1 - u), None, u
        return z, i, 0.

    def catch(self, t):
        """The kid is faster. The kid is lighter. The cars know the difference."""
        v = 3.45
        xk, xy = -7.0 + v * t, -8.9 + v * t
        x = xk - .85
        self.base(t, x, level=.15, mix=1)
        self.refuge(t + 9)
        h = step(t)
        sink = {}
        for i, (name, X, z, a, b) in enumerate(self.ROOFS):
            c = next(q for q in self.cars if q.name == name)
            away = t - (X + b - -8.9) / v                          # you have jumped off
            on = SM((t - (X + a + 8.9) / v) / .12) * .07
            sink[i] = on + 1.9 * min(max(away, 0) / 1.0, 1.4) ** 1.6
            c.show(True), c.put(X, 0, -.10 - sink[i], tip=9 * min(max(away, 0), 1) * (1 if i % 2 else -1), roll=0)
            self.splash[i](away - .05, (X + (.7 if i % 2 else -.7), -.7, 0))
        for k, xx, shift in (('kid', xk, 0), ('you', xy, .3)):
            xx = xx - v * (t - h)                                  # people move twelve times a second
            z, i, u = self.path(xx)
            if i is None:
                p = 'leap'
            elif k == 'kid':
                m = said('catch')
                p = f"catch{'A' if m in ('ah', 'oo', 'ee') else ''}{int((h + shift) * 17.5) % 10}"
            else:
                p = f'run{int((h + shift) * 17.5) % 10}'
            low = 0 if i is None else -.10 - sink[i]
            self.who[k].show(p, xx, z + (low if i is not None else -.10), .05, roll=0 if i is not None else -14 + 26 * u)
        self.follow(x + .1, 0, 1.4)
        self.look((x + .15, -6.7, 2.15), (x + .30, .2, 2.05), 40, 5.5, focus=6.8, shake=.012, roll=1.2 * math.sin(t * 3), t=t)

    def nobody(self, t):
        """It is an order. The car is not in the police."""
        self.base(t, 12.0, level=.15, mix=1)
        self.refuge(t + 9)
        c = next(q for q in self.cars if q.name == 'chiefs')
        g = max((t - .85) / 1.05, 0)
        q = 30 * g ** 1.8
        c.show(True, bar=int(t * 5) % 2), c.put(12.0, .1, -.12 - .22 * g, tip=q, roll=0)
        self.who['chief'].hide()
        c.seat(self.who['chief'], DO['nobody']['chief'].at(t, said('nobody')), -.34 + .55 * max(g - .55, 0), -.05, 1.49, roll=-q * .8)
        self.splash[0](t - 1.55, (13.4, -.7, 0))
        self.follow(11.8, .1, 1.3)
        self.look((11.95, -5.6, 2.0), (11.95, .2, 2.0), 42, 5., focus=5.7, shake=.004 + .006 * g, roll=2.5 * SM(g), t=t)

    def soup(self, t):
        """Strawberry and vanilla. Then strawberry. Then nothing."""
        self.base(t, 4.4, level=.15, mix=1)
        self.refuge(t + 9)
        self.crowd[3].hide(), self.crowd[0].hide()
        a = DO['soup']
        self.who['you'].show(a['you'].at(t), 5.02, 1.07, .72, left=True)
        self.who['kid'].show(a['kid'].at(t), 3.95, 1.41, .52, left=True)
        self.drips(t - .95, (4.36, .66, 2.32))
        T = t - 28 / 12                                        # what is left of it follows the ice cream
        if T >= 0:
            hx, hz = hand(YOU['soup'][0], 'R')
            self.loose[1].hide_render = False
            self.loose[1].location = (5.02 - hx, .69, 1.07 + hz - .16 + 11 * .0105 - 4.9 * T * T)
            self.loose[1].rotation_euler = (0, -3.0 * T, math.radians(6))
        self.lamps['lavab'][0].data.energy *= .35                  # the pillar box stands right next to it
        self.follow(4.6, .6, 1.2)
        k = SM(t / 2.6)
        self.look((4.50, -3.9 + .7 * k, 2.30), (4.48, .6, 2.32), 44, 4.2, focus=4.5 - .7 * k, shake=.003, t=t)

    # ---- the big one ----
    BOX_ = 13.70, 14.24, 1.72, 2.352                               # on the phone box: you, the kid, how deep, how high

    def wave_(self, t):
        """It comes round the corner like a bus. You have the red suitcase, and a plan for about two seconds."""
        h = step(t)
        c = 4.3 + 3.45 * min(t, 2.45) + 1.3 * max(t - 2.45, 0)     # where its front is
        go = 2.05                                                  # you let go
        x = np.interp(t, (0, 2.0, 2.7), (c + .9, c + 1.3, 13.6)) if t < 2.7 else 13.6
        self.base(t, x, level=.15 + .05 * SM((t - 2.6) / .6), mix=1, wide=1.7)
        self.refuge(t + 9)
        flat = SM((t - 2.35) / .85)
        w = self.waves[int(h * 9) % 3]
        w.hide_render, w.location, w.scale = False, (c - .55, .20, -.10), (1 + .5 * flat, 1, (1 - .86 * flat) * (1 + .03 * math.sin(t * 9)))
        sx = lambda s: 4.3 + 3.45 * s - .55 + .30
        top = 3.02 + .05 * math.sin(h * 9)
        X, K, Y, Z = self.BOX_
        self.who['kid'].show(DO['wave_']['kid'].at(t), K, Z, Y)
        if h < go:
            self.who['you'].show('surf', sx(h), top + .24, -.05, roll=4 * math.sin(h * 7))
        else:
            u = min((h - go) / .50, 1)
            a = sx(go)
            p = 'leap' if u < 1 else DO['wave_']['you'].at(t, said('got'))
            self.who['you'].show(p, a + (X - a) * u, top + .24 + (Z - top - .24) * u + 1.9 * u * (1 - u), -.05 + (Y + .05) * u, roll=(-12 + 14 * u) * (u < 1))
        self.case.hide_render = False                              # on its own it does not float for long
        f = max(t - go, 0)
        self.case.location, self.case.rotation_euler = (sx(min(t, go)) + 1.6 * f, -.05, top - .03 + .6 * f - 4.6 * f ** 2 if t > go else 3.02 - .03 + .05 * math.sin(t * 9)), (0, math.radians(4 * math.sin(t * 7) + 150 * f), 0)
        self.splash[0](t - 2.95, (sx(go) + 1.4, -.1, 0)), self.splash[1](t - 2.5, (12.4, -.4, .6)), self.splash[2](t - 2.62, (13.3, -.5, .3)), self.splash[3](t - .02, (4.6, -.4, 1.2)), self.splash[4](t - .8, (7.0, -.4, 1.6)), self.splash[5](t - 1.6, (9.6, -.4, 1.8))
        self.follow(x, .2, 2.6)
        k = SM((t - 2.35) / 1.1)
        self.look((x - .1, -8.3 + 4.4 * k, 2.6 + .55 * k), (x + .30 * k, .4 + 1.2 * k, 2.55 + .68 * k), 36 + 8 * k, 5.6, focus=8.4 - 2.8 * k, shake=.018 * (1 - k) + .003, roll=2.0 * math.sin(t * 1.7) * (1 - k), t=t)

    def crossed(self, t):
        """There it is."""
        self.base(t, 14.0, level=.18, mix=1)
        self.refuge(t + 9)
        X, K, Y, Z = self.BOX_
        a = DO['crossed']
        self.near_['you'].show(a['you'].at(t), X, Z, Y)
        self.near_['kid'].show(a['kid'].at(t, said('crossed')), K, Z, Y)
        self.follow(14.0, Y, 2.4)
        self.look((14.02, -1.55 + .25 * t, 3.30), (13.99, Y, 3.32), 46, 4., focus=3.3 - .25 * t, shake=.002, t=t)

    def worst(self, t):
        """Nobody breathes. Even the wool stops."""
        lv = .18 + .05 * SM(t / 2)
        self.base(t, 9.4, level=lv, mix=1)
        self.refuge(t + 9, stare=True)
        self.who['gran'].show(DO['worst']['gran'].at(t), 9.75, 0, 1.12)
        k = SM((t - .1) / 2.1)
        self.follow(9.5, .9, .5)
        self.look((9.0 + .62 * k, -8.2 + 5.2 * k, 2.55 - .80 * k), (9.0 + .72 * k, 1.1, 2.75 - 1.05 * k), 40 + 8 * k, 5., focus=9.2 - 5.1 * k, shake=.002, t=t)

    def mom_(self, t):
        """You did not want to do this."""
        self.base(t, 13.8, level=.2, mix=1)
        self.refuge(t + 9)
        X, K, Y, Z = self.BOX_
        self.near_['you'].show(DO['mom_']['you'].at(t, said('mom')), X, Z, Y)
        self.near_['kid'].show(DO['mom_']['kid'].at(t), K, Z, Y)
        self.follow(13.8, Y, 2.4)
        self.look((13.62, -.95 + .22 * t, 3.55), (13.74, Y, 3.62), 50, 3.2, focus=2.65 - .22 * t, shake=.002, t=t)

    def ground(self, t, at, r, z=.18):
        """Everything nearer than r to that spot has gone cold."""
        n = 0
        for i, (X, hot, cold) in enumerate(self.strips):
            d = abs(X - at) - r + .35 * math.sin(i * 2.7)
            c = d < 0
            hot.hide_render, cold.hide_render = c, not c
            for o in (hot, cold):
                o.location.z = z
            if abs(d + .8) < 1.7 and n + 1 < len(self.steam) and t > 0:   # here it hisses
                for j in range(2):
                    s = self.steam[n]
                    u = np.clip((-d + .5 + .5 * j) / 2.6, 0, 1)
                    s.hide_render, s.location = False, (X + .5 * math.sin(i * 3 + j), -1.9 + 1.7 * j + .4 * math.sin(i), z + 2.0 * u)
                    power(s, .75 * math.sin(u * math.pi))
                    n += 1

    def cold(self, t):
        """You can hear it freeze, house after house."""
        r = 1.0 + 13.5 * min(max(t - .15, 0) / 1.75, 1) ** 1.35
        m = SM((t - .2) / 1.7)
        x = 11.6 - 2.3 * SM(t / 2.0)
        self.base(t, x, 'cold', level=.18, mix=1 - m, to='hot', wide=1.8)
        self.molten.hide_render = True
        self.flood(pace.now(t), x, .18, much=(1 - m) ** 1.4 + .02, strips=True)
        self.refuge(t + 9, stare=True)
        self.ground(t, 13.9, r)
        X, K, Y, Z = self.BOX_
        self.who['you'].show('mom_press', X, Z, Y), self.who['kid'].show('worry', K, Z, Y)
        for q in self.pops:
            for o in q:
                o.hide_render = o.hide_render or m > .3
        self.follow(12.0, .4, 1.5)
        k = SM(t / 2.1)
        self.look((x - .2, -9.6 - .8 * k, 4.3 + .7 * k), (x, 1.0, 1.75), 35, 6.5, focus=10.8, shake=.003, t=t)

    def after(self, t, x, shade=1., wide=1.25):
        self.base(t, x, 'cold', wide=wide, shade=shade)
        self.ground(0, 13.9, 99)
        self.refuge(t + 9, stare=True)

    def church(self, t):
        """You have won. That is what the kid is smiling about."""
        d = SM((t - 3.25) / .9)
        self.after(t, 14.0, shade=1 - .72 * d)
        self.shade.hide_render, self.shade.location = False, (14.0 - 13.2 + 12.4 * SM((t - 2.9) / 1.0), -4.6, 7.6)
        X, K, Y, Z = self.BOX_
        a = DO['church']
        self.near_['you'].show(a['you'].at(t), X, Z, Y)
        self.near_['kid'].show(a['kid'].at(t, said('church')), K, Z, Y)
        for i, s in enumerate(self.steam[:5]):
            u = (t * .16 + i * .21) % 1
            s.hide_render, s.location = False, (12.4 + .85 * i, .6 + .5 * (i % 2), .4 + 2.4 * u)
            power(s, .28 * math.sin(u * math.pi))
        self.follow(14.0, Y, 2.4)
        q = t - 3.35
        k = SM(t / 3.0)
        self.look((14.05, -1.75 + .35 * k, 3.25 - .10 * k), (13.99, Y, 3.32), 45, 4., focus=3.45 - .35 * k, shake=.0015 + .05 * math.exp(-max(q, 0) * 7) * (q > 0), t=t)

    def ten(self, t):
        """She has all day. She has one slipper."""
        k = SM((t - .85) / 2.7)
        x = 5.7                                                    # your letterbox is on the left
        self.after(t, x + .2, shade=.80, wide=2.7)
        a = DO['ten']['mom'].at(t, said('ten'))
        self.mom.show(a, 6.15, .15, 1.95)
        self.peep[0 if t % 1.6 > .12 else 1].hide_render = False
        self.lamps['spot'][0].data.energy = 900
        self.lamps['spot'][0].location = (x - 5, -9., 20)
        aim(self.lamps['spot'][0], (6.2, 1.9, 19))
        self.follow(4.6, .4, .6)
        z = 1.2 + 11.2 * k
        self.look((4.30 + 1.5 * k, -4.3 - 13.4 * k, 1.05 + 8.6 * k), (4.55 + 1.55 * k, 1.6, z + 2.2 * k), 34 - 6.5 * k, 7., focus=5.4 + 14 * k, shake=.003, roll=-1.2 * k, t=t)


class Park(Stage):
    """The same town from the top of the sky. Somebody small has asked for a pond."""
    air, mood, colors = (.20, .22, .24), (1.2, 1.1, .50), ('1c2c34', '6e8878', 'fff6dc', .14)

    def build(self):
        o = self.lawn = slab('park', park(), (0, 0, 0), .02, pixel=.02, tile=.004)
        o.data.transform(Matrix.Translation((0, 0, -9.)))
        o.rotation_euler = (math.radians(-90), 0, 0)
        s = Skin(74, 260, 3)                                       # the bus, from above
        x, y = s.x - 36.5, s.y
        s.a = (abs(x) < 34 - np.maximum(8 - y, 0) - np.maximum(y - 251, 0)) & ~((abs(x) > 31) & (y > 30) & (y < 34))
        s.tone(np.clip(.8 - abs(x) / 90 + (s.blotch(14, 3) - .5) * .3 - .25 * (abs(x) > 30) - .2 * (y % 40 < 1.5), 0, 1), pal('0c3a3c', '145a58', '208078', '4ab0a0', '9adcc8'), .35)
        s.c[(abs(x) < 28) & (y > 7) & (y < 14)] = pal('2a4450')[0]
        nine = letters(s, '9', 37, 128, 92)
        s.c[nine] = pal('f4e8c8')[0]
        for a, b in ((-14, 52), (12, 214)):
            s.c[(abs(x - a) < 7) & (abs(y - b) < 9)] = pal('6a8a8a')[0]
            s.c[(abs(x - a) < 5) & (abs(y - b) < 7)] = pal('183438')[0]
        self.roof = slab('busroof', s, (0, 0, 2.4), .4, pixel=.0105)
        self.roof.data.transform(Matrix.Translation((0, 0, -1.36)))
        self.birds = []
        for i in range(5):
            b = Skin(22, 12, 3)
            X = abs(b.x - 10.5)
            b.a = (abs(b.y - 3 - X * (.45 if i % 2 else .15)) < 1.6) | (X < 2) & (b.y < 11)
            b.tone(np.clip(.9 - X / 20, 0, 1), pal('8a8e98', 'd8dce0', 'ffffff'), .3)
            o = slab('gull', b, (0, 0, 1.2 + .3 * i), .01, pixel=.012)
            o.data.transform(Matrix.Translation((0, 0, -.07)))
            self.birds.append(o)
        self.lamp('sun', (4.5, 3.5, 9), (0, 0, 0), .5, 760, (1, .94, .82))
        self.lamp('sky', (-3, -4, 8), (0, 0, 0), 6, 190, (.72, .86, 1))
        self.mist = [shine(f'mist{i}', cloud(120, 80, 30 + i, (.9, .95, 1), lambda x, y: np.clip(1 - np.hypot(x - .5, y - .5) * 2.1, 0, 1)), (0, 0, 3 + i * .3), (4.5, 3.0), .30, flat=True, steps=0) for i in range(3)]

    def pond(self, t):
        """If you know, you know."""
        flat = lambda o, x, y, z, turn: (setattr(o, 'location', (x, y, z)), setattr(o, 'rotation_euler', (math.radians(-90), 0, math.radians(turn))))
        flat(self.roof, 2.3 - 1.1 * t, -5.4 + 3.4 * t, 2.4, 18)
        for i, o in enumerate(self.birds):
            flat(o, -2.2 + .55 * i + .55 * t, 1.6 - .45 * i - .9 * t + .1 * math.sin(t * 6 + i), 1.2 + .3 * i, -140 + 6 * i)
            o.scale = (1 - .35 * abs(math.sin(t * 9 + i * 2)), 1, 1)
        for i, o in enumerate(self.mist):
            o.location, o.rotation_euler = (-2.4 + 2.3 * i + .25 * t, 2.6 - 2.2 * i, 3 + .3 * i), (0, 0, 0)
        self.look((0, -.35 + .10 * t, 13.4 - .9 * t), (0, 0, 0), 40, 8., focus=13., t=t)


class Inside(Stage):
    """Your letterbox. It is bigger than you thought, and smaller than you hoped."""
    air, mood, colors = (.012, .010, .014), (1.5, 1.4, .60), ('10080c', '7a3a30', 'ffdca8', .20)

    def more(self):
        super().more()
        self.cast = close()

    def build(self):
        w, h = N(1.62), N(2.1)
        s = Skin(w, h, 3)
        x, y = s.x - w / 2, s.y
        bend = np.sqrt(np.clip(1 - (x / (w / 2)) ** 2, 0, 1))
        s.tone(np.clip(.20 + .55 * bend + (s.blotch(12, 3) - .5) * .35 - .25 * (y % 58 < 2), 0, 1), pal('14040a', '2e080e', '5a1216', '8a2220', 'b84434'), .4)
        s.tone(np.clip(.4 + (s.blotch(4, 5) - .5) * .8, 0, 1), pal('2a1008', '5a2a14', '8a4a24'), .4, (s.blotch(18, 9) > .70))      # rust
        for X in range(-60, 61, 20):
            for Y in range(12, h, 58):
                s.c[np.hypot(x - X, y - Y) < 2.4] = pal('a04a3a')[0]
        word = letters(s, 'LAST POST 6 PM', w // 2 + 2, 74, 13)
        s.c[word] = pal('d8a07a')[0]
        slab('back', s, (0, .62, 0), .05, pixel=P)
        for side in (-1, 1):
            q = Skin(N(1.4), h, 5)
            q.tone(np.clip(.30 + (q.blotch(12, 3) - .5) * .4 - .2 * (q.y % 58 < 2) + .2 * q.x / q.w, 0, 1), pal('10040a', '26070d', '4a0f14', '74201e'), .4)
            o = slab('side', q, (side * .80, 0, 0), .05, pixel=P)
            o.rotation_euler.z = math.radians(90)
        top = town.plate(N(1.8), N(1.4), pal('0c0408', '1c060c', '3a0c12'), 3, (0, 0), .4, .5)
        o = slab('lid', top, (0, .7, 1.52), .04, pixel=P)
        o.rotation_euler.x = math.radians(90)
        # --- the slot, and what comes in through it
        q = Skin(N(.60), N(.11), 3)
        q.tone(np.full((q.h, q.w), .9), pal('ffe0a8', 'fff4d8'), .1)
        q.glow[:] = 4.
        slab('slot', q, (.0, .56, 1.24), .02, pixel=P)
        rim = Skin(N(.70), N(.21), 3)
        rim.a = (abs(rim.x - rim.w / 2) > N(.30)) | (abs(rim.y - rim.h / 2) > N(.055))
        rim.tone(np.clip(.8 - rim.y / rim.h * .5 + (rim.blotch(4, 3) - .5) * .3, 0, 1), pal('3a1a10', '7a4424', 'c08a50', 'f0c890'), .3)
        slab('rim', rim, (.0, .55, 1.19), .03, pixel=P)
        toe = Skin(N(.60), N(.11), 3)
        toe.tone(np.clip(.35 + .5 * (np.hypot((toe.x % 17) - 8, toe.y - 3) < 7) + (toe.blotch(4, 3) - .5) * .3, 0, 1), pal('3a1c18', '8a5038', 'c88a68'), .4)
        self.toe = slab('toe', toe, (0, .545, 1.24), .01, pixel=P)
        # --- letters, all of them yours
        r = np.random.default_rng(8)
        col = (('8a7a5c', 'd8c8a0', 'f4ead0'), ('4a5a7a', '8aa0c0', 'c8d8e8'), ('7a4a3a', 'c08a6a', 'e8c0a0'), ('6a6a5a', 'b8b8a0', 'e8e8d8'), ('5a3a5a', 'a07aa0', 'd8b8d8'))
        for i in range(34):
            e = Skin(N(.26 + .10 * r.random()), N(.17 + .05 * r.random()), i)
            e.tone(np.clip(.75 + (e.blotch(7, 3) - .5) * .3, 0, 1), pal(*col[i % 5]), .3)
            u = abs(e.x - e.w / 2) / e.w * 2
            if i % 3:
                e.c[(e.x > e.w - 8) & (e.y < 8) & (e.x < e.w - 2) & (e.y > 1)] = pal(('c8402e', '3a7a5a', '3a5aa0')[i % 3])[0]
                for k in range(3):
                    e.c[(abs(e.y - 6 - 3 * k) < .7) & (e.x > 4) & (e.x < 14 + 3 * k)] = pal('4a4048')[0]
            else:
                e.c[abs(e.y - (1 - u) * e.h * .55) < .8] = pal('6a5a48')[0]
            y = -.45 + .95 * r.random()
            o = slab('letter', e, (-.70 + 1.40 * r.random(), y, .02 + .16 * r.random() * (y > 0) + .05 * r.random()), .01, pixel=P)
            o.rotation_euler = (math.radians(-14 - 60 * r.random()), math.radians(r.uniform(-50, 50)), math.radians(r.uniform(-30, 30)))
        self.who = {k: Actor(self, k, self.cast[k], pixel=FINE) for k in ('you', 'kid')}
        self.lamp('slot', (0, -.2, 1.42), (-.05, -.1, .5), .30, 13, (1, .80, .52))
        self.lamp('fill', (0, -2.4, 1.3), (0, 0, .7), 1.4, 9, (.62, .60, .90))
        self.lamp('bounce', (.4, -.5, .15), (0, .2, .9), .5, 3.2, (1, .46, .30))
        self.rims(warm=(1, .72, .44), cold=(.60, .66, 1), face=11, tone=(1, .84, .70))
        v, u = np.mgrid[0:90, 0:70] / A([90., 70.])[:, None, None]
        self.beam = shine('beam', (np.clip(1 - abs(u - .5) * (2.6 - 1.0 * v), 0, 1) * (1 - v) ** .8)[..., None] * A((1, .78, .46)), (0, .30, .68), (.95, 1.25), .5, flat=True, steps=0)
        self.dust = Bits('dust', 60, (1, .85, .6), 1.6)
        self.q = np.random.default_rng(2).random((60, 4))

    def hide(self, t):
        """You are not alone in there. You never were."""
        T_, h = pace.now(t), step(t)
        dark = SM((t - 1.25) / .25)                                # something stands in the light
        for a in self.who.values():
            a.hide()
        a = DO['hide']
        self.who['you'].show(a['you'].at(t), -.27, .06, -.02)
        self.who['kid'].show(a['kid'].at(t, said('hide')), .31, .16, .05)
        self.toe.hide_render = dark < .5
        self.lamps['slot'][0].data.energy = 13 * (1 - .86 * dark)
        power(self.beam, .5 * (1 - .9 * dark))
        q = self.q
        self.dust.put(np.stack([-.45 + .9 * q[:, 0] + .03 * np.sin(T_ + 9 * q[:, 3]), -.3 + .5 * q[:, 1], .2 + 1.0 * ((q[:, 2] - T_ * .05) % 1)], 1), *(2 * [P * .28 * np.ones(60)]))
        self.follow(.0, -.05, -.15)
        self.look((.02, -2.35 + .22 * t, .92), (.02, .1, .80), 40, 3., focus=2.35 - .22 * t, shake=.0015 + .02 * math.exp(-max(t - 1.25, 0) * 7) * (t > 1.25), t=t)


# ---------- who does what, and when ----------
who = lambda k, *w: Act(CASTING[k][1], *w)
near = lambda k, *w: Act(NEAR[k][1], *w)
DO = {
    'town_': dict(girl=who('girl', (0, 'point'), (2.2, 'pleased', 5))),
    'letterbox': dict(you=who('you', (0, 'coffee'), (.55, 'scold', 4), (3.05, 'oops', 4)), kid=who('kid', (0, 'back'), (1.75, 'half', 7), (2.55, 'side', 7), (3.2, 'stare', 7))),
    'lava': dict(kid=near('kid', (0, 'lava_'))),
    'slipper': dict(you=who('you', (0, 'oops'), (.30, 'foot', 4), (.98, 'hop', 2))),
    'again': dict(gran=who('gran', (0, 'again_'))),
    'stop': dict(you=who('you', (0, 'stop_'))),
    'nobody': dict(chief=who('chief', (0, 'nobody_'), (1.12, 'tip0', 3), (1.45, 'tip1', 3), (1.75, 'tip0', 2))),
    'soup': dict(you=who('you', (0, 'give'), (.85, 'melt', 3), (1.65, 'soup', 4), (28 / 12, 'gone', 0)), kid=who('kid', (0, 'want'), (1.75, 'lost', 5))),
    'wave_': dict(you=who('you', (0, 'got_')), kid=who('kid', (0, 'worry'), (2.5, 'caught', 4))),
    'crossed': dict(you=near('you', (0, 'pant'), (1.45, 'still', 5)), kid=near('kid', (0, 'cross_'))),
    'worst': dict(gran=who('gran', (0, 'knit0'), (.45, 'knit1', 3), (.90, 'hush', 4))),
    'mom_': dict(you=near('you', (0, 'mom_')), kid=near('kid', (0, 'cool'), (1.05, 'worry', 4))),
    'church': dict(you=near('you', (0, 'proud'), (3.45, 'high', 5)), kid=near('kid', (0, 'church_'), (3.75, 'high', 5))),
    'hide': dict(you=near('you', (0, 'listen'), (.80, 'see', 4), (1.35, 'slot', 3)), kid=near('kid', (0, 'hide_'))),
    'ten': dict(mom=Act(MOMS['mom'][1], (0, 'ten_'), (6.05, 'peek', 4)))}

T, SHOTS = [0], []
for _long, _place, _what in ((3.3, Day, 'town_'), (2.1, Day, 'polite'), (1.5, Park, 'pond'), (3.8, Day, 'monday'), (4.1, Day, 'letterbox'), (3.5, Day, 'lava'), (1.5, Day, 'slipper'), (3.4, Day, 'again'), (1.6, Day, 'stop'), (3.2, Day, 'catch'),
                             (2.0, Day, 'nobody'), (2.9, Day, 'soup'), (4.7, Day, 'wave_'), (2.4, Day, 'crossed'), (2.5, Day, 'worst'), (1.7, Day, 'mom_'), (2.3, Day, 'cold'), (4.7, Day, 'church'), (2.0, Inside, 'hide'), (6.7, Day, 'ten')):
    SHOTS.append((T[-1], round(T[-1] + _long, 3), _place, _what))
    T.append(SHOTS[-1][1])
AT = {what: a for a, _, _, what in SHOTS}
PACE = pace.Pace([(0, 0), (T[-1], T[-1])])
SHOTS = PACE.shots(SHOTS)

say = lambda shot, t, *a, **k: voice.say(AT[shot] + t, *a, **k)
LINES = PACE.lines([
    say('town_', .20, 'town', 'WHATEVER|A KID SAYS|COMES TRUE.', .20, 'near'),
    say('polite', .10, 'polite', 'SO WE ARE VERY,|VERY POLITE.', .20, 'near'),
    say('monday', .10, 'monday', 'A BOY|CANCELLED MONDAY.', .20, 'near'),
    say('letterbox', .10, 'letterbox', 'GET OFF|MY LETTERBOX.', .20, 'near'),
    say('lava', .20, 'lava', 'THE FLOOR|IS LAVA.', .20, 'near', db=1),
    say('again', .10, 'again', 'NOT AGAIN.', .20, 'near', db=1),
    say('stop', .12, 'stop', 'MAKE IT STOP!', .20, 'near', db=2),
    say('catch', .35, 'catch', 'CATCH ME FIRST!', .20, 'near', db=2),
    say('nobody', .10, 'nobody', 'NOBODY MOVE!', .20, 'near', db=1),
    say('soup', .10, 'soup', '', .20, 'near'),
    say('wave_', 2.75, 'got', 'GOT YOU!', .20, 'near', db=1),
    say('crossed', .30, 'crossed', 'MY FINGERS|WERE CROSSED.', .20, 'near', db=1),
    say('worst', .15, 'worst', 'THE WORST THING|A GROWN-UP|CAN SAY.', .20, 'near'),
    say('mom_', .30, 'mom', "I'M TELLING|YOUR MOM.", .20, 'near', db=1),
    say('church', .30, 'church', "OKAY. SHE'S BIGGER|THAN THE CHURCH.", .20, 'near', db=1),
    say('hide', .30, 'hide', 'HIDE.', .20, 'ear', db=2),
    say('ten', 1.30, 'ten', 'TEN.|NINE.', .20, 'near', db=3, words=(0, 2.6))])
WORDS = [(AT['soup'] + .13, AT['soup'] + 1.40, 'I TRIED|ICE CREAM.', .20, [0, .22, .52, .70], False), (AT['soup'] + 1.42, AT['soup'] + 2.88, 'IT TURNED|INTO SOUP.', .20, [0, .16, .52, .84], False)]      # two halves of one line
NAMES = {q['name']: i for i, q in enumerate(LINES)}
ROOMS = {'Day': 'street', 'Park': 'street', 'Inside': 'street'}


def cues():
    """Every sound and the moment it belongs to."""
    from soundtrack import bed, cue
    at = lambda shot, t, name, *a, **k: cue(AT[shot] + t, name, *a, **k)
    b = lambda name, a, e, level, **k: bed(AT[a], AT[e] if e else T[-1], name, level, **k)
    foot = lambda shot, t, db=-6., **k: at(shot, t, f'run_{int(t * 9.1) % 8 + 1}', 'foley', db, cut=.28, label='a step', **k)
    out = [b('town', 'town_', 'pond', -46), b('e_wind', 'pond', 'monday', -42), b('town', 'monday', 'lava', -50), b('room', 'lava', 'slipper', -52), b('lava', 'slipper', 'worst', -35), b('crackle', 'slipper', 'worst', -44),
           b('lava', 'worst', 'cold', -42), b('e_wind', 'cold', 'hide', -46), b('room', 'hide', 'ten', -44), b('e_wind', 'ten', None, -42)]
    out += [at('town_', .12, 'truck_1', 'vehicle', -5, anchor='start', cut=1.9, fade_out=.5, label='the bus'), at('town_', .42, 'gravel_2', 'foley', -9, cut=.5, label='it leaves the ground'), at('town_', 1.15, 'whoosh_2', 'whoosh', -3, pitch=-4, label='up it goes'), at('town_', 2.35, 'whoosh_4', 'whoosh', -8, pitch=-5, label='over the roofs'),
            *(foot('town_', .95 + .30 * i, -11 + .8 * i) for i in range(3))]
    out += [at('polite', .40, 'cloth_1', 'foley', -8, cut=.3, label='a bow'), at('polite', .86, 'cloth_1', 'foley', -10, cut=.3, pitch=-3, label='another bow'), at('polite', 1.12, 'e_slap', 'foley', -12, cut=.2, label='the salute'), at('polite', 1.35, 'giggle_1', 'foley', -9, pitch=4, label='the baby is pleased')]
    out += [at('pond', .10, 'gulls', 'foley', -14, anchor='start', cut=1.2, fade_out=.3, label='gulls'), at('pond', .45, 'whoosh_2', 'whoosh', -6, pitch=-5, label='the bus over the park')]
    out += [foot('monday', .12 + .42 * i, -13) for i in range(3)] + [at('monday', 1.75, 'crumple_2', 'foley', -13, cut=.5, fade_out=.2, label='burnt paper in the wind'), at('monday', 2.3, 'e_wind', 'foley', -9, anchor='start', cut=1.6, fade_in=.4, fade_out=.3, label='the hole')]
    out += [at('letterbox', .60, 'cloth_1', 'foley', -9, cut=.3, label='your arm'), at('letterbox', 1.80, 'scrape_1', 'foley', -13, cut=.3, label='one shoe turns'), at('letterbox', 2.62, 'scrape_1', 'foley', -12, cut=.3, pitch=-2, label='and the other')]
    out += [at('lava', 3.34, 'e_boom', 'hit', -7, cut=1.0, fade_out=.5, pitch=-7, label='far below')]
    out += [at('slipper', .06, 'e_rain', 'foley', -9, anchor='start', cut=1.0, fade_out=.3, pitch=5, label='the slipper hisses'), at('slipper', .62, 'plop_1', 'foley', -6, pitch=-5, label='it comes up'), at('slipper', 1.02, 'run_3', 'foley', -3, label='you jump')]
    out += [at('again', .74, 'siren_1', 'foley', -7, anchor='start', cut=2.4, fade_out=.5, label='the siren'), at('again', 1.92, 'wood_1', 'foley', -5, label='onto the crates'), at('again', 2.22, 'window_1', 'foley', -9, cut=.4, label='a window'), at('again', 2.62, 'plop_1', 'foley', -6, pitch=-6, label='the lava')]
    out += [cue(AT['again'] + .98 + .17 * i, f'run_{i % 8 + 1}', 'foley', -4 - i % 3, cut=.3, with_=[cue(.06, f'run_{(i + 3) % 8 + 1}', 'foley', -5, pan=.5), cue(.11, f'run_{(i + 5) % 8 + 1}', 'foley', -6, pan=-.5)], label='everybody runs') for i in range(5)]
    out += [at('stop', .30, 'e_creak', 'foley', -9, cut=.6, label='the lamp post')]
    v = 3.45
    for i, (_, X, _, a_, b_) in enumerate(Day.ROOFS):              # every roof is hit twice, and then it is gone
        for x0, db in ((-7.0, -8), (-8.9, -3)):
            q = (X + a_ - x0) / v
            if .05 < q < 3.3:
                out += [at('catch', q, f'tile_{i % 8 + 1}' if db < -5 else f'slam_{i % 4 + 1}', 'foley', db, cut=.35, label='a roof')]
        q = (X + b_ + 8.9) / v
        if q < 3.1:
            out += [at('catch', q + .12, 'splash_1' if i % 2 else 'plop_1', 'foley', -4, cut=.7, pitch=-6, label='the car goes down')]
    out += [at('nobody', .86, 'e_creak', 'foley', -2, cut=1.0, label='the car tips'), at('nobody', 1.55, 'splash_2', 'foley', -3, cut=.5, pitch=-5, label='its nose goes in')]
    out += [at('soup', .95, 'e_wet_3', 'foley', -4, label='it runs'), at('soup', 1.45, 'plop_1', 'foley', -5, pitch=3, label='one scoop'), at('soup', 1.82, 'e_wet_5', 'foley', -6, label='soup'), at('soup', 2.62, 'plop_1', 'foley', -6, pitch=-3, cut=.18, label='the cone, too')]
    out += [at('wave_', .02, 'e_roar', 'hit', -3, anchor='start', cut=2.6, fade_out=.5, pitch=-4, label='the wave'), at('wave_', .15, 'e_slide', 'foley', -7, cut=1.8, label='the suitcase'), at('wave_', 1.30, 'whoosh_4', 'whoosh', -5, pitch=-4, label='it leans over'), at('wave_', 2.06, 'whoosh_3', 'whoosh', -1, label='you jump'),
            at('wave_', 2.56, 'e_land', 'foley', -1, label='on the phone box'), at('wave_', 2.95, 'splash_1', 'foley', -5, pitch=-5, label='the suitcase')]
    out += [at('crossed', .22, 'cloth_1', 'foley', -11, cut=.3, label='the other hand')]
    out += [at('worst', q, 'pencil_2' if i % 2 else 'pencil_1', 'foley', -13, cut=.14, label='knitting needles') for i, q in enumerate((.10, .32, .54, .76))]
    out += [at('cold', .10, 'e_whoosh', 'whoosh', -1, pitch=-3, label='the cold'), at('cold', .28, 'e_rain', 'foley', -4, anchor='start', cut=1.9, fade_out=.7, pitch=6, label='it hisses'), *(at('cold', .55 + .32 * i, f'e_tile_{i + 2}', 'foley', -5, pitch=-4, label='it cracks') for i in range(4))]
    out += [at('church', 3.36, 'e_boom', 'hit', 1, cut=1.3, fade_out=.5, with_=[cue(.02, 'slam_3', 'hit', -6)], label='a step'), at('church', 3.62, 'flap_1', 'foley', -8, cut=.7, label='pigeons'), at('church', 3.1, 'e_creak', 'foley', -12, cut=.5, label='the sky goes dark')]
    out += [at('hide', .04, 'latch_1', 'foley', -5, label='the little door'), at('hide', .95, 'breath', 'foley', -11, anchor='start', cut=.9, fade_out=.2, label='you hold your breath'), at('hide', 1.27, 'e_boom', 'hit', -2, cut=.7, fade_out=.3, pitch=-3, label='right outside')]
    out += [at('ten', .10, 'e_creak', 'foley', -8, cut=.8, pitch=-6, label='a very big toe'), at('ten', 6.05, 'cloth_1', 'foley', -6, cut=.4, pitch=-6, label='two fingers open')]
    # what else you would hear if you stood there
    out += [bed(AT['polite'], AT['pond'], 'town', -50), bed(AT['letterbox'], AT['lava'], 'town', -50), bed(AT['stop'], AT['worst'], 'lava', -42), bed(AT['mom_'], AT['cold'], 'lava', -46), bed(AT['church'], AT['hide'], 'e_wind', -50), at('town_', .75, 'laugh_1', 'voice', -17, cut=1., fade_out=.3, pan=.5, label='a kid at play'), at('polite', .75, 'claps_2', 'voice', -17, cut=.8, fade_out=.3, label='very polite'),
            at('pond', .9, 'splash_2', 'foley', -9, label='the pond'), at('monday', 3.1, 'gasps_1', 'voice', -12, label='it is gone'), at('letterbox', 1.2, 'bike_1', 'foley', -17, cut=1.1, fade_out=.3, pan=-.5, label='a bicycle'), at('letterbox', 3.3, 'gulp_1', 'voice', -12, cut=.5, label='he is the letterbox'), at('lava', 1.7, 'gasps_3', 'voice', -11, label='everybody stops'), at('lava', 2.5, 'breath', 'voice', -12, anchor='start', cut=.7, label='nobody breathes'),
            at('slipper', .35, 'screams_1', 'voice', -9, label='the whole street'), at('again', .35, 'screams_1', 'voice', -12, pitch=2, pan=-.4, label='somebody jumps'), at('catch', .9, 'whoosh_2', 'whoosh', -6, label='from car to car'), at('catch', 2.2, 'whoosh_3', 'whoosh', -6, label='from car to car'), at('nobody', .4, 'horn_1', 'vehicle', -13, cut=.4, fade_out=.1, label='the car sinks'), at('soup', .4, 'gasp_1', 'voice', -11, label='his ice cream'), at('soup', 2.4, 'sob_1', 'voice', -14, cut=.8, fade_out=.2, label='nothing left'),
            at('wave_', .7, 'screams_1', 'voice', -9, label='it is as big as a bus'), at('wave_', 3.6, 'whoosh_low', 'whoosh', 0, label='on the suitcase'), at('crossed', 1.0, 'giggle_1', 'voice', -10, label='fingers crossed'), at('worst', 2.0, 'gulp_1', 'voice', -12, cut=.5, label='nobody breathes'), at('mom_', .4, 'breath', 'voice', -10, anchor='start', cut=.6, label='you breathe in'), at('cold', 2.0, 'sigh_1', 'voice', -10, label='it is over'),
            at('church', 1.4, 'cheer_2', 'voice', -13, anchor='start', cut=1.8, fade_in=.2, fade_out=.4, label='the street'), at('hide', .5, 'gulp_1', 'voice', -11, cut=.5, label='somebody is in here'), at('ten', 1.8, 'e_boom', 'hit', -10, label='she taps with one foot'), at('ten', 3.4, 'e_boom', 'hit', -10, label='she taps with one foot'), at('ten', 5.0, 'gulp_1', 'voice', -13, cut=.5, label='you')]
    return PACE.cues(out)


def music():
    """A happy little game. Then somebody says the word."""
    from music import tune
    s = lambda shot, t: AT[shot] + t
    return [tune(.05, s('lava', 3.24), 'country', -1, end='cut', room='street'), tune(s('slipper', .02), s('stop', .28), 'boss', 1, end='cut', room='street'), tune(s('catch', .02), s('crossed', 2.35), 'boss', 1, at=12.5, end='stop'),
            tune(s('worst', 1.0), s('mom_', 1.65), 'stare', -5, fade=(.8, .1), end='cut'), tune(s('church', .5), s('church', 3.34), 'country', -4, at=8, end='cut', fade=(.7, .1), room='church'), tune(s('ten', .7), s('ten', 6.0), 'working', -2, fade=(.6, .1), end='stop')]

