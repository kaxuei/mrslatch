"""Puts pictures, words and sound together: python finish.py episodes/film.py frames_folder out.mp4 [width] [only the first seconds]
The film file holds WORDS = [(from, to, 'line|line', height 0 to 1)], or LINES when people talk (voice.py). Its finished sound is sfx/film.ogg, made by soundtrack.py from cues().
A test clip may have sound(s) in place of cues(): it fills a Real (real_sound.py: only recordings)."""
import bisect
import importlib.util
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import voice
from real_sound import Real, SR

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = ImageFont.truetype(f'{HERE}/fonts/Lilita.ttf', 17)
WHITE, GOLD, ICE, INK = (np.array([int(c[i:i + 2], 16) for i in (4, 2, 0)], float) for c in ('fff3da', 'ffc93c', 'e2f0ff', '140d1c'))   # blue, green, red


def sign(lines, shown, late, cold=False):
    """The first `shown` words as fat pixels: color and cover. The last of two rows is gold. late: the newest word sits one pixel low."""
    rows, n = [], 0
    for q in lines:
        x, put = 0, []
        for word in q.split(' '):
            n += 1
            for ch in word:
                put.append((ch, x, n))
                x += round(FONT.getlength(ch)) + 1
            x += 6
        rows.append((put, x - 7))
    w, h = max(x for _, x in rows) + 6, len(lines) * 16 + 8
    a, gold = np.zeros((h, w), bool), np.zeros((h, w), bool)
    for i, (put, x) in enumerate(rows):
        im = Image.new('1', (w, h))
        d = ImageDraw.Draw(im)
        d.fontmode = '1'
        for ch, cx, k in put:
            if k <= shown:
                X, Y = 3 + (w - 6 - x) // 2 + cx, 2 + i * 16 + (late and k == shown)
                d.text((X, Y), ch, 1, FONT)
                if ch == '!':                                   # at this size its dot would melt into the line above it
                    d.rectangle((X, Y + 11, X + 4, Y + 12), fill=0)
        a |= np.array(im)
        if i and i == len(rows) - 1:
            gold |= np.array(im)
    a, gold = np.pad(a, 2), np.pad(gold, 2)
    ink = np.zeros_like(a)
    for y in (-1, 0, 1, 2):
        for x in (-1, 0, 1):
            ink |= np.roll(a, (y, x), (0, 1))
    c = np.zeros((*a.shape, 3))
    c[ink], c[a], c[gold] = INK, ICE if cold else WHITE, GOLD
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
        k = max(1, W * min(7, 980 // m.shape[1]) // 1080)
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
    sf.write(out, x, SR, subtype='FLOAT')
    return x


def level(wav, target=-14.5, most=7.):
    """As loud as the other videos on a phone: everything is lifted evenly, and only the hardest blows are held back so that they don't crackle. Gives back how many dB it was lifted."""
    run = lambda *q: subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-nostats', '-y', '-i', wav, *q], capture_output=True, text=True, encoding='utf-8', errors='replace', check=True).stderr
    now = float(re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', run('-af', 'ebur128', '-f', 'null', '-'))[-1])
    up = min(max(target - now, 0), most)
    run('-af', f'volume={up:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=4:release=90:level=false:latency=true,aresample=48000', '-c:a', 'pcm_s16le', wav + '.wav')
    os.replace(wav + '.wav', wav)
    return up


def main(film, frames, out, W=1080, until=0):
    spec = importlib.util.spec_from_file_location('film', film)
    f = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(f)
    end, H = f.SHOTS[-1][1], W * 16 // 9
    if hasattr(f, 'LINES'):
        f.WORDS = sorted([*getattr(f, 'WORDS', []), *voice.words_of(os.path.splitext(os.path.basename(film))[0], f.LINES, f.SHOTS)])
    x = sound_of(f, os.path.splitext(os.path.basename(film))[0], end, out + '.wav')
    up = level(out + '.wav')
    if until:
        end = until
        f.SHOTS = [q for q in f.SHOTS if q[0] < until]
    top = int(92e6 * 8 / end / 1000) - 200                      # kilobits a second: every app and mail takes a file under 100 MB
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', out + '.wav',
           '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', os.environ.get('CRF', '17'), '-maxrate', f'{top}k', '-bufsize', f'{2 * top}k', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
    pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = round(end * 24)
    missing = [i for i in range(n) if not os.path.exists(f'{frames}/{i:04d}.png')]
    if len(missing) == n:
        raise SystemExit(f'There are no pictures in {frames}')
    have = [i for i in range(n) if i not in set(missing)]
    near = lambda i: have[max(bisect.bisect_right(have, i) - 1, 0)]      # a missing picture: the one before it stays

    def ready(i):
        p = cv2.imread(f'{frames}/{near(i):04d}.png')
        p = cv2.resize(p, (W, H), interpolation=cv2.INTER_LANCZOS4) if p.shape[1] != W else p
        return write(p, i / 24, f.WORDS).tobytes()
    with ThreadPoolExecutor() as pool:
        for i in range(0, n, 48):                              # two seconds at a time, so that the memory stays free
            for p in pool.map(ready, range(i, min(i + 48, n))):
                pipe.stdin.write(p)
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit('ffmpeg stopped')
    os.remove(out + '.wav')
    db = lambda a, b: round(float(20 * math.log10(np.sqrt((x[int(a * 48000):int(b * 48000)] ** 2).mean()) + 1e-9)))
    print(out, f'{end:.1f} s', 'missing pictures:', missing[:9] if missing else 'none')
    print('loudness of each shot:', ' '.join(f'{a:.1f}s {db(a, b)}' for a, b, *_ in f.SHOTS), 'peak', round(float(np.abs(x).max()), 2), f'then all of it {up:.1f} dB louder')


if __name__ == '__main__':
    main(*sys.argv[1:4], *map(int, sys.argv[4:6]))
