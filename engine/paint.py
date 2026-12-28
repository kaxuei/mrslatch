"""Things every place needs: painted metal, polished tiles, and pixel writing."""
import os

import numpy as np

from pixel import Skin, pal

A = np.array
HERE = os.path.dirname(os.path.abspath(__file__))


def plate(w, h, colors, seed=1, every=(64, 0), wear=.5, light=.5, rough=.35):
    """Painted metal or laminate in panels."""
    s = Skin(w, h, seed)
    v = light + (s.blotch(40, seed) - .5) * .34 + (s.blotch(5, seed + 2) - .5) * .12
    seam = np.zeros((h, w), bool)
    if every[0]:
        seam |= s.x % every[0] == 0
        v = v + .10 * (s.x % every[0] == 1)
    if every[1]:
        seam |= s.y % every[1] == 0
        v = v + .10 * (s.y % every[1] == 1)
    v = v - .34 * seam - .22 * (s.blotch(9, seed + 5) > 1 - wear * .30)
    s.tone(np.clip(v, 0, 1), colors, .4)
    s.up = np.where(seam, 0, .6)
    s.rough[:] = rough
    return s


def tiles(w, h, size, colors, seed=1, rough=.16, light=.5):
    """A polished floor: every tile a little different, thin dark lines."""
    s = Skin(w, h, seed)
    k = np.random.default_rng(seed).random((h // size + 2, w // size + 2))[s.y // size, s.x // size]
    gap = (s.x % size == 0) | (s.y % size == 0)
    s.tone(np.clip(light + (k - .5) * .22 + (s.blotch(30, seed) - .5) * .3 - .3 * gap, 0, 1), colors, .4)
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
