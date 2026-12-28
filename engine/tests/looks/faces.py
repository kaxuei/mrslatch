"""Every face the people can make, on one sheet: python tests/looks/faces.py out.png"""
import math
import os
import sys
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [HERE, f'{HERE}/tests/looks']
import bpy
import numpy as np
import cutouts
import folk
from home import KIN

F = lambda eye='open', brow='calm', mouth='calm', *more: dict(eye=eye, brow=brow, mouth=mouth, more=more)
SHEET = [('you', dict(calm=F(), worried=F('open', 'worry', 'press'), listening=F('aside', 'up', 'calm'), talking=F('open', 'calm', 'ah'), smirk=F('squint', 'calm', 'smirk'), shocked=F('wide', 'up', 'oh'), scared=F('fear', 'sad', 'grit', 'sweat'), shouting=F('wide', 'angry', 'scream'))),
         ('him', dict(angry=F('squint', 'angry', 'grit', 'scratch', 'dirt'), sad=F('wet', 'sad', 'frown', 'tears'), brave=F('wet', 'sad', 'smile', 'tears', 'scratch'), happy=F('happy', 'up', 'laugh', 'blush'), tired=F('half', 'worry', 'calm'), oo=F('open', 'calm', 'oo'), ee=F('open', 'up', 'ee'), aback=F('aback', 'worry', 'press'))),
         ('mum', dict(sweet=F('happy', 'calm', 'smile'), wrong=F('pin', 'calm', 'grin'), relief=F('wet', 'sad', 'laugh', 'tears'), calling=F('wide', 'worry', 'ah'))),
         ('gran', dict(sweet=F('happy', 'up', 'laugh', 'blush'), wrong=F('pin', 'up', 'grin'), cross=F('squint', 'angry', 'press'), kind=F('half', 'calm', 'smile')))]


def main(out):
    cells = []
    for who, faces in SHEET:
        pose = dict(yaw=0, hands={'L': (.20, -.10, .80), 'R': (-.20, -.10, .80)})
        make = lambda: folk.Person(who, **KIN.get(who, {}))
        for i, (k, s) in enumerate(cutouts.sprites(f'faces_{who}', make, {k: (dict(pose, look=(-14, 0, 12)[i % 3]), f) for i, (k, f) in enumerate(faces.items())}, .0045).items()):
            a = np.full((*s.a.shape, 3), (.10, .13, .20))
            a[s.a] = s.c[s.a]
            h, w = s.a.shape
            m = w // 2
            y = np.flatnonzero(s.a.any(1))[0]
            head = a[max(y - 4, 0):y + 96, m - 48:m + 48]
            cells.append(head)
    while len(cells) % 8:
        cells.append(np.full_like(cells[0], .12))
    g = np.vstack([np.hstack(cells[i:i + 8]) for i in range(0, len(cells), 8)])
    import cv2
    cv2.imwrite(out, np.kron((g[..., ::-1].clip(0, 1) * 255).astype(np.uint8), np.ones((3, 3, 1), np.uint8)))


if __name__ == '__main__':
    main(sys.argv[1])
