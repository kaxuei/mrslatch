"""The real things on the table, without any shadow people.
python3 tables.py list                                    every table there is, and what its pose numbers mean
python3 tables.py sheet.png fstump "0,0,1" fmug9 "1,0.2,0"   draw these poses side by side
Width 540 and 3 per row unless W= and COLS= say otherwise. LX=1.2 puts the lamp on the other side."""
import os
import re
import subprocess
import sys
import time

import project

here = os.getcwd()
project.enter()
if len(sys.argv) < 2:
    sys.exit(__doc__)
if sys.argv[1] == 'list':
    for l in open('draw.cpp'):
        for m in re.finditer(r'if\(sc=="(f\w*)"\)\{\s*(//[^\n]*)?', l):
            print(f'{m.group(1):10s}{(m.group(2) or "").strip("/ ")}')
    sys.exit()
out = os.path.join(here, sys.argv[1])
A = sys.argv[2:]
w, c, lamp = int(os.environ.get('W', 540)), int(os.environ.get('COLS', 3)), float(os.environ.get('LX', -1.2))
D = '/dev/shm/tables'
os.makedirs(D, exist_ok=True)
t, F = time.time(), []
with open(D + '/list', 'w') as f:
    for i in range(0, len(A), 2):
        b = f'{D}/{i}.buf'
        F.append(b)
        f.write(f'{A[i]} {w} {w * 16 // 9} 12 {b} .05 {lamp:.3f} 0 {A[i + 1].replace(" ", ",")} none\n')
r = subprocess.run(['./draw', '-f', D + '/list'], stderr=subprocess.PIPE, text=True)
if r.returncode:
    sys.exit(r.stderr[-600:])
from eng6 import *

I = []
extras(wall=1.)
for b in F:
    a, h = Plates().use(b)
    I.append(shade(([], []), prm(lamp, None, seed=1), a, h)[int(h * .42):])
    os.remove(b)
while len(I) % c and len(I) > c:
    I.append(I[0] * 0)
cv2.imwrite(out, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]))
print(out, round(time.time() - t, 1), 's')
