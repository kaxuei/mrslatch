"""Finished-look pictures of chosen moments, on one sheet with the time on each.
python3 look.py ep8                       the times in the story's own LOOK list
python3 look.py ep8 1.2,5.4,9.0           these seconds
python3 look.py ep8 1.2,5.4 1080          full size: one file per moment, no sheet
OUT=/path/sheet.png and COLS=6 change where the sheet goes and how wide it is."""
import os
import sys
import time

import project

project.enter()
if len(sys.argv) < 2:
    sys.exit(__doc__)
name = sys.argv[1].removesuffix('.py')
tag = project.tag_of(name)
D = os.environ.setdefault('BUFDIR', f'/dev/shm/look_{tag}')
os.makedirs(D, exist_ok=True)
project.drop_stale(D, tag)
m = project.story(name)
T = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else m.LOOK
w = int(sys.argv[3]) if len(sys.argv) > 3 else 432
import cv2
import numpy as np

if __name__ == '__main__':
    t0 = time.time()
    R = m.Reel(vars(m), tag, light=m.LIGHT, cam=m.MID, you=m.you)
    N = [int(t * 24) for t in T]
    R.shots(w, N, (25, 16) if w >= 1000 else (9, 4))
    F = [f'out/_{tag}_{n:04d}.png' for n in N]
    if w >= 1000:
        print('\n'.join(os.path.abspath(f) for f in F))
    else:
        c = int(os.environ.get('COLS', 5))
        I = []
        for f, t in zip(F, T):
            i = cv2.imread(f)
            cv2.putText(i, f'{t:g}', (6, 20), 0, .6, (255, 255, 255), 1, cv2.LINE_AA)
            I.append(i)
        while len(I) % c and len(I) > c:
            I.append(I[0] * 0)
        o = os.environ.get('OUT', f'out/_{tag}_look.png')
        cv2.imwrite(o, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]))
        print(os.path.abspath(o))
    print(round(time.time() - t0, 1), 's')
