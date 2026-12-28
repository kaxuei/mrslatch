"""Cuts the two finished banner pictures: python brand/cut.py rack.png street.png folder
folder/tiktok_banner.png (1920 x 1080), cover_1_home.png, cover_2_suitcase.png, cover_3_bank.png (1080 x 1920 each, for TikTok and Instagram, numbered as they are posted: the first post ends up on the right), and phone.png: how it looks on a profile."""
import sys

import cv2
import numpy as np

rack, street, to = cv2.imread(sys.argv[1]), cv2.imread(sys.argv[2]), sys.argv[3]
if rack.shape[:2] != (1080, 1920) or street.shape[:2] != (1920, 3240):
    sys.exit(f'the rack must be 1920 x 1080 and the street 3240 x 1920, not {rack.shape} and {street.shape}')
cv2.imwrite(f'{to}/tiktok_banner.png', rack)
W = 1080
covers = [street[:, i * W:(i + 1) * W] for i in range(3)]
for c, n in zip(covers, ('3_bank', '2_suitcase', '1_home')):
    cv2.imwrite(f'{to}/cover_{n}.png', c)
S = 3                                                          # a phone is 390 wide; drawn three times as sharp
fit = lambda p, w, h: cv2.resize(p, (w * S, h * S), interpolation=cv2.INTER_AREA)
strip = fit(rack[197:883], 390, 139)
tiles = [fit(c[240:1680], 129, 172) for c in covers]           # the profile shows the middle 1440 of 1920
gap = np.full((172 * S, S + S // 2, 3), 255, np.uint8)
row = np.hstack([tiles[0], gap, tiles[1], gap, tiles[2]])[:, :390 * S]
row = np.pad(row, ((0, 0), (0, 390 * S - row.shape[1]), (0, 0)), constant_values=255)
cv2.imwrite(f'{to}/phone.png', np.vstack([strip, np.full((14 * S, 390 * S, 3), 255, np.uint8), row]))
