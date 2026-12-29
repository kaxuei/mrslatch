"""The last picture of each shot next to the first one of the next shot. Whatever appears out of nowhere shows here.

    python tests/cuts.py <film> <folder with its pictures> <sheet name without ending>
"""
import importlib
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes']
SIZE = 190, 338


def picture(folder, i):
    path = f'{folder}/{i:04d}.png'
    a = cv2.imread(path) if os.path.exists(path) else np.zeros((1920, 1080, 3), 'uint8')
    return cv2.resize(a, SIZE, interpolation=cv2.INTER_AREA)


def main(film, folder, out):
    shots, pairs = importlib.import_module(film).SHOTS, []
    for a, b in zip(shots, shots[1:]):
        i = round(a[1] * 24)
        pair = np.hstack([picture(folder, i - 2), picture(folder, i + 2)])
        cv2.putText(pair, f'{a[1]:.1f} {a[3]} > {b[3]}', (4, 16), 0, .45, (255, 255, 255), 1)
        pairs.append(cv2.copyMakeBorder(pair, 0, 4, 0, 10, cv2.BORDER_CONSTANT, value=(255, 255, 255)))
    pairs += [np.full_like(pairs[0], 255)] * (-len(pairs) % 3)
    rows = [np.hstack(pairs[i:i + 3]) for i in range(0, len(pairs), 3)]
    for k in range(0, len(rows), 3):
        cv2.imwrite(f'{out}_{k // 3}.png', np.vstack(rows[k:k + 3]))
    print(film, len(shots) - 1, 'cuts')


if __name__ == '__main__':
    main(*sys.argv[1:4])
