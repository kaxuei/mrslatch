"""Frames of a film on one sheet.
python3 frames.py film.mp4 sheet.png                    40 frames, evenly spread, 10 in a row
python3 frames.py film.mp4 sheet.png 3.0,3.1,3.2 [6]    these seconds, 6 in a row (to follow one movement)
python3 frames.py film.mp4 sheet.png 3.0-4.0 [8]        every second frame from 3.0 to 4.0"""
import sys

import cv2
import numpy as np

if len(sys.argv) < 3:
    sys.exit(__doc__)
c = cv2.VideoCapture(sys.argv[1])
n, fps = int(c.get(7)), c.get(5) or 24
if n < 1:
    sys.exit('Cannot read ' + sys.argv[1])
if len(sys.argv) > 3:
    s = sys.argv[3]
    if '-' in s:
        a, b = map(float, s.split('-'))
        T = [i / fps for i in range(int(a * fps), int(b * fps) + 1, 2)]
    else:
        T = [float(x) for x in s.split(',')]
    cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    width = 270
else:
    T, cols, width = [(i + .5) * n / 40 / fps for i in range(40)], 10, 240
want, got = {}, {}
for k, t in enumerate(T):
    want.setdefault(min(n - 1, int(round(t * fps))), []).append(k)
for i in range(max(want) + 1):                      # read in order: jumping in a film can land on the wrong frame
    if not c.grab():
        break
    if i in want:
        f = c.retrieve()[1]
        f = cv2.resize(f, (width, round(f.shape[0] * width / f.shape[1])), interpolation=cv2.INTER_AREA)
        cv2.putText(f, f'{i / fps:.2f}', (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA)
        for k in want[i]:
            got[k] = f
I = [got[k] for k in sorted(got)]
while len(I) % cols and len(I) > cols:
    I.append(I[0] * 0)
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[k:k + cols]) for k in range(0, len(I), cols)]))
print(sys.argv[2], len(got), 'frames of', n, '|', round(n / fps, 2), 's |', int(c.get(3)), 'x', int(c.get(4)))
