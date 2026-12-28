"""Things every place needs: painted metal, polished tiles, and pixel writing."""
import os

import numpy as np

from pixel import Skin, pal

A = np.array
HERE = os.path.dirname(os.path.abspath(__file__))


def plate(w, h, colors, seed=1, every=(64, 0), wear=.5, light=.5, rough=.35):
    """Painted metal or laminate in panels."""
    s = Skin(w, h, seed)
    r = np.random.default_rng(seed)
    v = light + (s.blotch(60, seed) - .5) * .12 + (s.blotch(5, seed + 2) - .5) * .08
    if any(every):                                             # no two panels were painted on the same day
        px, py = s.x // (every[0] or w), s.y // (every[1] or h)
        v = v + (r.random((py.max() + 1, px.max() + 1))[py, px] - .5) * .16
    if w > 60 and h > 60:                                      # water ran down from the top, trolleys scraped along at knee height, dirt sits at the foot
        run = (r.random(w) < .05 * wear) * r.random(w) * h * .45
        v = v - .17 * (s.y < run) * (s.y > 2)
        for _ in range(int(w * wear / 34)):
            x, y, n = r.integers(w), int(h - r.normal(58, 9)), r.integers(5, 26)
            v = v + .16 * ((s.y == y) & (s.x > x) & (s.x < x + n)) - .14 * ((s.y == y + 1) & (s.x > x) & (s.x < x + n))
        v = v - .20 * np.clip((s.y - h + 26) / 26, 0, 1) * s.blotch(6, seed + 7)
    seam = np.zeros((h, w), bool)
    if every[0]:
        seam |= s.x % every[0] == 0
        v = v + .10 * (s.x % every[0] == 1)
    if every[1]:
        seam |= s.y % every[1] == 0
        v = v + .10 * (s.y % every[1] == 1)
    v = v - .34 * seam
    if every[0] and every[1] == 0 and h > 60:                  # two screws at the top and bottom of every panel
        k = s.x % every[0]
        v = v + .22 * (((k == 4) | (k == every[0] - 4)) & ((s.y % 80 == 6) | (s.y % 80 == 74)))
    chip = (r.random((h, w)) < .5 * wear) & ((s.y < 1) | (s.y > h - 2) | (s.x < 1) | (s.x > w - 2))      # paint goes first at the edges
    v = v + .20 * chip
    s.tone(np.clip(v, 0, 1), colors, .4)
    s.up = np.where(seam, 0, .6)
    s.rough[:] = rough
    return s


def tiles(w, h, size, colors, seed=1, rough=.16, light=.5):
    """A polished floor: every tile a little different, thin dark lines."""
    s = Skin(w, h, seed)
    k = np.random.default_rng(seed).random((h // size + 2, w // size + 2))[s.y // size, s.x // size]
    gap = (s.x % size == 0) | (s.y % size == 0)
    s.tone(np.clip(light + (k - .5) * .26 + (s.blotch(50, seed) - .5) * .12 - .3 * gap + .10 * ((s.x % size == 1) | (s.y % size == 1)) - .16 * (k > .93) * (abs((s.x % size) - (s.y % size) * .7 - 3) < 1), 0, 1), colors, .4)
    s.rough = np.where(gap, .6, rough + s.blotch(18, seed + 3) * .22)
    return s


def writing(rows, big=1, w=None, h=None, ink=(.74, .82, .89), ground=None, glow=.0, light=2.2, gap=12, pad=6, seed=3):
    """Pixel letters on a board, a screen or paper. ground: colors of the board. light: how strongly the letters shine."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(f'{HERE}/fonts/PixelifySans-Medium.ttf', 12 * big)
    w = w or max(int(f.getlength(r)) for r in rows) + pad * 2
    h = h or len(rows) * gap * big + pad * 2
    im = Image.new('1', (w, h))
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    y0 = (h - len(rows) * gap * big) // 2
    for i, r in enumerate(rows):
        d.text(((w - f.getlength(r)) // 2, y0 + i * gap * big - 2 * big), r, 1, f)
    s = Skin(w, h, seed)
    ground = pal('12203a', '1f3856', '345a78') if ground is None else ground
    s.tone(np.clip(.45 + (s.blotch(12, 2) - .5) * .3, 0, 1), ground, .3)
    q = A(im)
    s.c[q], s.up[q] = ink, 0
    s.glow[:] = glow
    s.glow[q] = light
    return s
