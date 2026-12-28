"""Puts pictures, words and sound together: python finish.py episodes/film.py frames_folder out.mp4 [width] [only the first seconds]
The film file holds WORDS = [(from, to, 'line|line', height 0 to 1)], or LINES when people talk (voice.py). Its finished sound is sfx/film.ogg, made by soundtrack.py from cues().
A test clip may have sound(s) in place of cues(): it fills a Real (real_sound.py: only recordings)."""
import importlib.util
import math
import os
import subprocess
import sys

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import voice
from real_sound import Real, SR

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = ImageFont.truetype(f'{HERE}/fonts/PixelifySans-Medium.ttf', 12)
CREAM, GOLD, INK, ICE, LILAC = (np.array([int(c[i:i + 2], 16) for i in (4, 2, 0)], float) for c in ('fff0cf', 'f7c879', '140d1c', 'e4f1ff', '9fb6e6'))   # blue, green, red


def sign(lines, shown, late, cold=False):
    """The first `shown` words as chunky pixels: color and cover. late: the newest word sits one pixel low."""
    w, h = max(int(FONT.getlength(q)) for q in lines) + 6, len(lines) * 13 + 6
    im = Image.new('1', (w, h))
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    n = 0
    for i, q in enumerate(lines):
        x = (w - FONT.getlength(q)) // 2
        for word in q.split(' '):
            n += 1
            if n <= shown:
                d.text((x, 1 + i * 13 + (late and n == shown)), word, 1, FONT)
            x += FONT.getlength(word + ' ')
    a = np.pad(np.array(im), 2)
    ink = np.zeros_like(a)
    for y, x in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1), (2, -1), (2, 0), (2, 1)):
        ink |= np.roll(a, (y, x), (0, 1))
    c = np.zeros((*a.shape, 3))
    c[ink] = INK
    row = np.arange(a.shape[0])[:, None] + 0 * a
    c[a] = ICE if cold else CREAM
    c[a & ((row - 5) % 13 > 6)] = LILAC if cold else GOLD
    return c, a | ink


def write(p, t, words):
    """Letters on one finished picture."""
    H, W = p.shape[:2]
    for a, b, text, high, *more in words:                        # more: the second of each word, and whether something dead says it
        if not a <= t < b:
            continue
        lines, k = text.split('|'), len(text.replace('|', ' ').split())
        when, cold = more if more else ([i * .11 for i in range(k)], False)
        n = max(sum(t - a >= w - 1e-6 for w in when), 1)
        c, m = sign(lines, n, t - a - when[n - 1] < .045, cold)
        k = max(1, round(W / 1080 * (10 if m.shape[1] < 84 else 8)))
        c, m = (np.repeat(np.repeat(q, k, 0), k, 1) for q in (c, m))
        y, x = int(H * high - m.shape[0] / 2), (W - m.shape[1]) // 2
        q = p[y:y + m.shape[0], x:x + m.shape[1]]
        q[m] = c[m]
    return p


def sound_of(f, name, end, out):
    """The film's sound as a wav file next to the video."""
    if not hasattr(f, 'cues'):
        s = Real(end)
        f.sound(s)
        return s.save(out)
    import soundfile as sf
    x, sr = sf.read(f'{HERE}/sfx/{name}.ogg')
    n = round(end * SR)
    if sr != SR or abs(len(x) - n) > SR // 24:
        raise SystemExit(f'sfx/{name}.ogg is {len(x) / sr:.2f} s long and the film {end:.2f} s: run soundtrack.py again')
    x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    sf.write(out, x, SR, subtype='PCM_16')
    return x


def main(film, frames, out, W=1080, until=0):
    spec = importlib.util.spec_from_file_location('film', film)
    f = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(f)
    end, H = f.SHOTS[-1][1], W * 16 // 9
    if hasattr(f, 'LINES'):
        f.WORDS = sorted([*getattr(f, 'WORDS', []), *voice.words_of(os.path.splitext(os.path.basename(film))[0], f.LINES, f.SHOTS)])
    x = sound_of(f, os.path.splitext(os.path.basename(film))[0], end, out + '.wav')
    if until:
        end = until
        f.SHOTS = [q for q in f.SHOTS if q[0] < until]
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', out + '.wav',
           '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', os.environ.get('CRF', '17'), '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
    pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    missing, last = [], None
    for i in range(round(end * 24)):
        p = cv2.imread(f'{frames}/{i:04d}.png')
        if p is None:
            missing.append(i)
            p = last
        last = p
        p = cv2.resize(p, (W, H), interpolation=cv2.INTER_LANCZOS4) if p.shape[1] != W else p.copy()
        pipe.stdin.write(write(p, i / 24, f.WORDS).tobytes())
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit('ffmpeg stopped')
    os.remove(out + '.wav')
    db = lambda a, b: round(float(20 * math.log10(np.sqrt((x[int(a * 48000):int(b * 48000)] ** 2).mean()) + 1e-9)))
    print(out, f'{end:.1f} s', 'missing pictures:', missing[:9] if missing else 'none')
    print('loudness of each shot:', ' '.join(f'{a:.1f}s {db(a, b)}' for a, b, *_ in f.SHOTS), 'peak', round(float(np.abs(x).max()), 2))


if __name__ == '__main__':
    main(*sys.argv[1:4], *map(int, sys.argv[4:6]))
