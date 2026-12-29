"""Is it still the same picture? For every change that is meant to make the engine faster or better.
python tests/compare.py folder_before folder_after [sheet.png]
Film the same second twice into two folders, once with the engine before the change and once after:
  python stage.py episodes/late_funeral.py before/%04d.png 1080 1920 2 9.6 10.4
Tells how far the pictures are apart, and in which of the two the light trembles more. The sheet shows three moments: before, after, and the difference six times stronger.
Light is drawn with a little chance in it, so two good versions may be 3 to 6 apart. Then the trembling decides, and your eyes. A change that must not touch the picture at all has to stay below 0.05."""
import glob
import os
import sys

import cv2
import numpy as np


def load(d):
    return {os.path.basename(f): cv2.imread(f) for f in sorted(glob.glob(f'{d}/*.png'))}


def trembling(q):
    """What changes from picture to picture after the camera's own move is taken out."""
    q = [cv2.resize(x, (x.shape[1] // 2, x.shape[0] // 2), interpolation=cv2.INTER_AREA).astype(np.float32) for x in q]
    g = [cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_BGR2GRAY) for x in q]
    yy, xx = np.mgrid[0:g[0].shape[0], 0:g[0].shape[1]].astype(np.float32)
    out = []
    for i in range(1, len(q) - 1):
        w = 0
        for j in (i - 1, i + 1):
            f = cv2.calcOpticalFlowFarneback(g[i], g[j], None, .5, 4, 25, 3, 7, 1.5, 0)
            w = w + cv2.remap(q[j], xx + f[..., 0], yy + f[..., 1], cv2.INTER_LINEAR) / 2
        out.append(np.median(np.abs(q[i] - w).mean(2)))
    return float(np.mean(out)) if out else 0.


def main(a, b, sheet=None):
    a, b = load(a), load(b)
    both = sorted(a.keys() & b.keys())
    if not both:
        sys.exit('The two folders have no picture in common.')
    d = [np.abs(a[k].astype(int) - b[k]).max(2) for k in both]
    print(f'{len(both)} pictures. Apart: {np.mean([x.mean() for x in d]):.2f} of 255 on average, {np.mean([(x > 8).mean() for x in d]):.2%} of the pixels by more than 8')
    if len(both) > 2:
        print(f'Trembling of the light: before {trembling([a[k] for k in both]):.2f}, after {trembling([b[k] for k in both]):.2f}. Lower is calmer')
    if sheet:
        rows = [np.hstack([a[k], b[k], np.clip(np.abs(a[k].astype(int) - b[k]) * 6, 0, 255).astype(np.uint8)]) for k in both[::max(1, len(both) // 3)][:3]]
        s = np.vstack(rows)
        k = min(1, 1500 / s.shape[1])
        cv2.imwrite(sheet, cv2.resize(s, None, fx=k, fy=k, interpolation=cv2.INTER_AREA))


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(*sys.argv[1:4])
