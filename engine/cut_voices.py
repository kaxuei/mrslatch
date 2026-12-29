"""Turns one recording with several lines into one file for each line, in voice/<film>/.
python cut_voices.py answer.txt driving_test drive test seventh [--pitch .72]
answer.txt: the saved answer of the voice call (JSON), or a .wav. Then the film, and the names of the lines in the order they were spoken.
The longest silences part the lines. If it cuts at a breath instead, say how many stretches of sound each line has: "drive*1" "test*2" "seventh*1". --pitch: lower for giants (.70), higher for small ones (1.4)."""
import base64
import io
import json
import os
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))


def recording(f):
    if f.endswith(('.wav', '.ogg')):
        x, sr = sf.read(f, always_2d=True)
        return x.mean(1), sr
    d = json.load(open(f, encoding='utf8'))
    b = d.get('body', d)
    b = json.loads(b) if isinstance(b, str) else b
    x = []
    for q in b['candidates'][0]['content']['parts']:
        if 'inlineData' in q:
            y, sr = sf.read(io.BytesIO(base64.b64decode(q['inlineData']['data'])), always_2d=True)
            x.append(y.mean(1))
    return np.concatenate(x), sr


def stretches(x, sr):
    """Where somebody speaks: (from, to) in samples. A silence is longer than .12 seconds."""
    h = int(.01 * sr)
    e = np.sqrt(np.convolve(x ** 2, np.ones(3 * h) / (3 * h), 'same')[::h])
    i = np.flatnonzero(e > .045 * np.percentile(e, 97))
    g = np.flatnonzero(np.diff(i) > 12)
    return [(a * h, b * h) for a, b in zip([i[0], *i[g + 1]], [*i[g], i[-1]])]


def main(answer, film, names, pitch=1.):
    x, sr = recording(answer)
    x, sr = recording(answer)
    parts = stretches(x, sr)
    if len(parts) < len(names):
        raise SystemExit(f'only {len(parts)} stretches of sound for {len(names)} lines')
    if any('*' in n for n in names):
        size = [int((n + '*1').split('*')[1]) for n in names]
    else:
        gap = sorted(range(1, len(parts)), key=lambda i: parts[i - 1][1] - parts[i][0])[:len(names) - 1]
        ends = [0, *sorted(gap), len(parts)]
        size = [b - a for a, b in zip(ends, ends[1:])]
    if sum(size) != len(parts):
        print(f'{len(parts)} stretches of sound, but the names ask for {sum(size)}:')
        print('\n'.join(f'  {i + 1}: {a / sr:.2f} to {b / sr:.2f} s' for i, (a, b) in enumerate(parts)))
        return 1
    want = [(n.split('*')[0], k) for n, k in zip(names, size)]
    os.makedirs(f'{HERE}/voice/{film}', exist_ok=True)
    for name, k in want:
        (a, _), (_, b) = parts[0], parts[k - 1]
        parts = parts[k:]
        y = x[max(a - int(.05 * sr), 0):b + int(.12 * sr)].copy()
        y[:int(.012 * sr)] *= np.linspace(0, 1, int(.012 * sr))
        y[-int(.05 * sr):] *= np.linspace(1, 0, int(.05 * sr))
        on = np.abs(y) > .08 * np.abs(y).max()
        y *= min(.8 / np.abs(y).max(), 10 ** (-14.5 / 20) / np.sqrt((y[on] ** 2).mean()))       # every line equally loud
        wav, out = io.BytesIO(), f'{HERE}/voice/{film}/{name}.ogg'
        sf.write(wav, y, sr, format='WAV')
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-f', 'wav', '-i', 'pipe:', '-af', f'asetrate={int(sr * pitch)},aresample=48000', '-ac', '1', '-c:a', 'libvorbis', '-q:a', '7', out], input=wav.getvalue(), check=True)
        print(f'{name}: {a / sr:.2f} to {b / sr:.2f} s of the recording, {len(y) / sr / pitch:.2f} s long')
    return 0


if __name__ == '__main__':
    a, p = sys.argv[1:], 1.
    if '--pitch' in a:
        i = a.index('--pitch')
        p = float(a[i + 1])
        del a[i:i + 2]
    if len(a) < 3:
        sys.exit(__doc__)
    sys.exit(main(a[0], a[1], a[2:], p))
