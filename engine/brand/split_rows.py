"""Run after stage.py brand/rows.py out/street.png 3240 1920 36 0 1 2."""
from pathlib import Path
import sys
import cv2
import numpy as np

out = Path(__file__).resolve().parents[1] / 'out'
if len(sys.argv) > 1:
    out = Path(sys.argv[1])
dest = out / 'covers'
dest.mkdir(exist_ok=True)
profile = []
for i in (2, 1, 0):
    row = cv2.imread(str(out / f'street_{i:05.2f}.png'))
    assert row.shape == (1920, 3240, 3)
    tiles = []
    for j, tile in enumerate(np.hsplit(row, 3)):
        name = dest / f'cover_{6 + 3*i - j:02}.png'
        assert cv2.imwrite(str(name), tile)
        assert np.array_equal(cv2.imread(str(name)), tile)
        tiles.append(cv2.resize(tile[240:1680], (270, 360), interpolation=cv2.INTER_AREA))
    profile.append(np.hstack(tiles))
assert cv2.imwrite(str(out / 'Profile-04-12.png'), np.vstack(profile))
