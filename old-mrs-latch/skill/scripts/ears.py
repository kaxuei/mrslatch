"""Listens for you, as far as a program can: is every sound on its frame, are there holes, and what does each sound seem to be?
python3 ears.py ep10                 the effects track (out/<tag>_sfx.wav) against the story's own list of sounds
python3 ears.py ep10 "out/Episode 10 - The clock.mp4"     also the finished film, with earshot's listening models if they are installed
You still can't hear. Give the person three times to listen to, and say what was only measured."""
import json
import os
import subprocess
import sys
import wave

import numpy as np


def loud(y, sr, ms=5):
    n = max(1, int(sr * ms / 1000))
    y = y[:len(y) // n * n].reshape(-1, n)
    return np.sqrt((y.astype(float) ** 2).mean(1) + 1e-12), ms / 1000


def landed(y, sr, cues, near=.35, late=.06):
    """cues: (the second of its loudest moment, name, and if you know it the second it begins). Finds the strongest sudden rise close to it"""
    e, st = loud(y, sr)
    db = 20 * np.log10(e + 1e-6)
    out = []
    for t, name, *begin in cues:
        lead = t - begin[0] if begin else 0.
        a, b = max(4, int((t - near - lead) / st)), min(len(db) - 1, int((t + near) / st))
        rise = np.array([db[k:k + 4].max() - db[max(0, k - 4):k].mean() for k in range(a, b)])
        if not len(rise) or rise.max() < 4:
            out.append(dict(name=name, t=t, ok=False, off=None, rise=float(rise.max()) if len(rise) else 0.))
            continue
        good = np.where(rise >= max(4, rise.max() - 6))[0]
        k = good[np.argmin(np.abs((good + a) * st - t))]
        off = float((k + a) * st - t)
        off = off + lead if off < -lead else 0. if off < 0 and lead else off          # anywhere between its beginning and its loudest moment is on time
        out.append(dict(name=name, t=t, ok=abs(off) <= late, off=off, rise=float(rise[k])))
    return out


def holes(times, end):
    """stretches without any effect, longest first"""
    T = [0.] + sorted(times) + [end]
    return sorted((round(b - a, 2) for a, b in zip(T, T[1:])), reverse=True)


def read(f):
    with wave.open(f) as w:
        y = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).mean(1) / 32768.
        return y, w.getframerate()


def models():
    try:
        import earshot, torch, transformers      # noqa: F401
        return True
    except ImportError:
        return False


def main(argv):
    if not argv:
        sys.exit(__doc__)
    import project
    project.enter()
    name = argv[0].removesuffix('.py')
    tag = project.tag_of(name)
    f = f'out/{tag}_sfx.wav'
    if not os.path.exists(f):
        sys.exit(f'No effects track yet: python3 {name}mix.py')
    y, sr = read(f)
    C = json.load(open(f'out/{tag}_cues.json'))
    bad = 0
    alone = [c for c in C if c.get('sharp') and not any(o is not c and abs(o['hit'] - c['hit']) < .4 and o['v'] >= 1.4 * c['v'] for o in C)]      # a small sound right beside a louder one can't be told apart
    for c in landed(y, sr, [(c['hit'], c['name'], c['at']) for c in alone]):
        if not c['ok']:
            bad += 1
            print(f"LOOK  second {c['t']:.2f} {c['name']}: " + ('nothing sudden is heard there. Too quiet, or covered' if c['off'] is None else f"heard {abs(c['off']):.2f} s {'late' if c['off'] > 0 else 'early'}"))
    end = len(y) / sr
    h = holes([c['hit'] for c in C], end)
    many = 10 * len(C) / end
    print(f'sounds {len(C)}, {many:.1f} in ten seconds (4 to 9 is usual), longest stretch without one {h[0]:.1f} s (up to 5 is fine), off their frame {bad}')
    e, _ = loud(y, sr, 250)
    db = 20 * np.log10(e + 1e-6)
    print(f'quietest tenth of the effects track {np.percentile(db, 10):.0f} dB, complete silence {100 * (db < -70).mean():.0f}% of the time (a room is never completely silent, except behind the last line)')
    names = [c['name'] for c in C]
    for n in sorted(set(names)):
        if names.count(n) > 6 and n not in ('swing', 'page'):
            print(f'LOOK  "{n}" is used {names.count(n)} times. Ask for more takes of it, or it sounds like a machine')
    if not models():
        print("earshot's listening models are not installed here, so nothing listened. python3 setup.py ears installs them (about 2 GB)")
    elif len(argv) > 1:
        cues = f'out/{tag}_heard.json'
        json.dump([{'t': c['hit'], 'id': c['name']} for c in C], open(cues, 'w'))
        for c in (['timeline', argv[1], '--cues', cues, '--detail', 'low'], ['critique', argv[1], '--fast']):
            subprocess.run([sys.executable, '-m', 'earshot', *c])
    print('For the person to listen to:', ', '.join(f"{c['hit']:.1f} s ({c['name']})" for c in sorted(C, key=lambda c: -c.get('v', 0))[:3]))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
