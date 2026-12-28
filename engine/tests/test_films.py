"""Checks every film without drawing it: python tests/test_films.py"""
import glob
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import numpy as np

import finish
from real_sound import Real

bad = []


def check(what, ok):
    print(('good  ' if ok else 'BAD   ') + what)
    if not ok:
        bad.append(what)


for path in sorted(glob.glob(f'{HERE}/episodes/*.py')):
    if 'SHOTS' not in open(path).read():
        continue
    name = os.path.basename(path)[:-3]
    spec = importlib.util.spec_from_file_location(name, path)
    f = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(f)
    end = f.SHOTS[-1][1]
    check(f'{name}: no gap between shots', all(abs(a[1] - b[0]) < 1e-6 for a, b in zip(f.SHOTS, f.SHOTS[1:])))
    check(f'{name}: every moment exists', all(hasattr(place, moment) for *_, place, moment in f.SHOTS))
    check(f'{name}: 20 to 35 seconds', 20 <= end <= 35)
    for a, b, text, high in f.WORDS:
        words = text.replace('|', ' ')
        c, m = finish.sign(text.split('|'), 99, False)
        wide, tall = m.shape[1] * (10 if m.shape[1] < 84 else 8), m.shape[0] * 10
        check(f'{name}: "{words}" is under 8 words, on screen long enough, and fits', len(words.split()) < 8 and b - a >= .28 * len(words.split()) and wide <= 960 and high * 1920 - tall / 2 >= 200 and high * 1920 + tall / 2 <= 1700)
        if len(f.SHOTS) and a >= f.SHOTS[0][0]:
            check(f'{name}: "{words}" stays inside one shot', any(s[0] <= a and b <= s[1] for s in f.SHOTS))
    s = Real(end)
    f.sound(s)
    x = s.save(os.path.join(tempfile.gettempdir(), 'film.wav'))
    check(f'{name}: sound is as long as the film and never cracks', abs(len(x) / 48000 - end) < .01 and np.abs(x).max() < .97)
    first = np.sqrt((x[:24000] ** 2).mean())
    check(f'{name}: you hear something in the first half second', first > .008)
print('ALL GOOD' if not bad else f'{len(bad)} BAD')
sys.exit(bool(bad))
