"""Checks every film without drawing it: python tests/test_films.py"""
import glob
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import numpy as np
import soundfile as sf

import finish
import music
import voice

bad = []
TUNES = {q.split(',')[0] for q in open(f'{HERE}/music/CREDITS.csv', encoding='utf8')}
CREDITS = {q.split(',')[0] for q in open(f'{HERE}/sounds/CREDITS.csv', encoding='utf8')}


def check(what, ok):
    print(('good  ' if ok else 'BAD   ') + what)
    if not ok:
        bad.append(what)


for path in sorted(glob.glob(f'{HERE}/episodes/*.py')):
    if 'SHOTS' not in open(path, encoding='utf-8').read():
        continue
    name = os.path.basename(path)[:-3]
    spec = importlib.util.spec_from_file_location(name, path)
    f = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(f)
    end = f.SHOTS[-1][1]
    check(f'{name}: no gap between shots', all(abs(a[1] - b[0]) < 1e-6 for a, b in zip(f.SHOTS, f.SHOTS[1:])))
    check(f'{name}: every moment exists', all(hasattr(place, moment) for *_, place, moment in f.SHOTS))
    check(f'{name}: 20 to 60 seconds', 20 <= end <= 60)
    lines = getattr(f, 'LINES', [])
    if lines:
        said = [(q['t'], q['t'] + len(voice.clip(name, q['name'])) / voice.SR, q['name']) for q in lines]
        chorus = {q['name'] for q in lines if not q['text']}      # two people who say the same words together: the second one has no words of its own
        check(f'{name}: nobody talks through somebody else', all(b[0] - a[1] > -.08 or b[2] in chorus for a, b in zip(said, said[1:])))
        check(f'{name}: every line ends before the film does', said[-1][1] <= end)
    for a, b, text, high, *_ in sorted([*getattr(f, 'WORDS', []), *voice.words_of(name, lines, f.SHOTS)]):
        words = text.replace('|', ' ')
        c, m = finish.sign(text.split('|'), 99, False)
        k, rows = min(7, 980 // m.shape[1]), np.flatnonzero(m.any(1))
        wide, tall = m.shape[1] * k, (rows[-1] - rows[0] + 1) * k
        check(f'{name}: "{words}" is under 8 words, on screen long enough, and fits', len(words.split()) < 8 and b - a >= .28 * len(words.split()) and k > 4 and wide <= 980 and high * 1920 - tall / 2 >= 155 and high * 1920 + tall / 2 <= 1700)
        if len(f.SHOTS) and a >= f.SHOTS[0][0]:
            check(f'{name}: "{words}" stays inside one shot', any(s[0] <= a and b <= s[1] for s in f.SHOTS))
    x = finish.sound_of(f, name, end, os.path.join(tempfile.gettempdir(), 'film.wav'))
    check(f'{name}: sound is as long as the film and never cracks', abs(len(x) / 48000 - end) < .01 and np.abs(x).max() < .97)
    wav = os.path.join(tempfile.gettempdir(), 'film.wav')
    up = finish.level(wav)
    y, _ = sf.read(wav)
    check(f'{name}: loud enough for a phone ({up:.1f} dB up), no crackle, not a moment later', abs(len(y) - len(x)) < 50 and np.abs(y).max() < .87 and np.dot(x[:len(y)].ravel(), y[:len(x)].ravel()) > .97 * np.linalg.norm(x) * np.linalg.norm(y))
    if hasattr(f, 'music'):                                        # the first three films have none
        tunes = f.music()
        check(f'{name}: every piece of music exists, has a name in music/CREDITS.csv and sits inside the film', all(os.path.exists(f"{HERE}/music/{q['name']}.ogg") and q['name'] in TUNES and 0 <= q['a'] < q['b'] <= end + .01 for q in tunes))
        check(f'{name}: no two pieces at once', all(b['a'] - a['b'] > -2.8 for a, b in zip(tunes, tunes[1:])))
        k = len(x) // 4800
        soft = 20 * np.log10(np.sqrt((x[:k * 4800].mean(1).reshape(k, 4800) ** 2).mean(1)) + 1e-9) < -44
        long, run = 0, 0
        for q in soft:
            run = run + 1 if q else 0
            long = max(long, run)
        check(f'{name}: no dead air (longest {long / 10:.1f} s, {100 * soft.mean():.0f} % of the film)', long <= 9 and soft.mean() < .06)
        apart = [music.above(name, q, tunes, end) for q in lines] if lines else [99]
        check(f'{name}: every word stands above the music ({min(apart):.0f} dB at least)', min(apart) >= 8)
    first = np.sqrt((x[:24000] ** 2).mean())
    check(f'{name}: you hear something in the first half second', first > .008)
    if hasattr(f, 'cues'):
        cues = [q for q in f.cues() if not q.get('bed')]
        files = {q['file'] for c in cues for q in (c, *c.get('layers', []))}
        check(f'{name}: every sound exists and has a name in CREDITS.csv', all(os.path.exists(q) and os.path.basename(q)[:-4] in CREDITS for q in files))
        check(f'{name}: at most 3 sounds in any half second, so nothing turns to mush', max(sum(c['t'] <= q['t'] < c['t'] + .5 for q in cues) for c in cues) <= 3)
        check(f'{name}: every sound sits inside the film', all(0 <= c['t'] < end for c in cues))
print('ALL GOOD' if not bad else f'{len(bad)} BAD')
sys.exit(bool(bad))
