"""The music under a film. The film's music() is a list of tune(): what plays from when to when, and how it ends.
The pieces are in music/ (public domain, see music/CREDITS.csv). It steps back while somebody talks, and it stops before a scare: that silence is on purpose."""
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
USUAL = -25.                                                       # dB, the music alone. Voices are at -19
UNDER = -13.                                                       # dB more while somebody talks
WAYS = ('fade', 'cut', 'stop')


def tune(a, b, name, db=0., at=0., end='fade', fade=(.02, .8), how=None, backwards=False, room='hall'):
    """a, b: seconds in the film. at: second in the piece. db: louder or softer than usual.
    end: 'fade' away, 'cut' (dead, only the room still rings) or 'stop' (somebody pulls the plug of the record player, half a second long).
    how: 'speaker' (out of a small box in the ceiling) or 'far' (behind a wall). backwards: played from the end."""
    assert end in WAYS and b > a, (name, a, b, end)
    return dict(a=a, b=b, name=name, db=db, at=at, end=end, fade=fade, how=how, backwards=backwards, room=room)


def piece(name):
    import soundfile as sf
    x, sr = sf.read(f'{HERE}/music/{name}.ogg', always_2d=True)
    assert sr == SR, (name, sr)
    return x if x.shape[1] == 2 else np.repeat(x, 2, 1)


def band(x, lo, hi, order=4):
    n = 2 ** math.ceil(math.log2(len(x)))
    f = np.fft.rfftfreq(n, 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** order) / (1 + (f / hi) ** order)
    return np.fft.irfft(np.fft.rfft(x, n, axis=0) * g[:, None], n, axis=0)[:len(x)]


def play(q):
    """One piece, cut to length, with its beginning and its end. Returns the sound; it may ring on after q['b']."""
    from voice import echo
    x, n, i = piece(q['name']), round((q['b'] - q['a']) * SR), round(q['at'] * SR)
    if q['backwards']:
        x = x[::-1]
    more = round(.55 * SR) if q['end'] == 'stop' else 0
    y = x[i:i + n + more]
    if len(y) < n:
        raise SystemExit(f"music/{q['name']}.ogg is too short: {len(x) / SR:.1f} s, and the film wants {q['at']:.1f} to {q['at'] + n / SR:.1f}")
    y = y * 10 ** ((USUAL + q['db']) / 20) / np.sqrt((y[:n] ** 2).mean() + 1e-12)
    if q['how'] == 'speaker':
        y = band(np.repeat(y.mean(1, keepdims=True), 2, 1), 420, 3400) * 1.25
    if q['how'] == 'far':
        y = band(y, 40, 420) * 1.2
    if more:                                                       # slower and slower, and lower, and then it stands still
        k = np.arange(more) / more
        spot = n + np.cumsum((1 - k) ** 1.25)
        slow = np.stack([np.interp(spot, np.arange(len(y)), y[:, c]) for c in (0, 1)], 1) * (1 - k[:, None] ** 6)
        y = np.concatenate([y[:n], slow])
    a, b = (max(round(f * SR), 1) for f in q['fade'])
    a = min(a, n)
    y[:a] *= np.sin(np.linspace(0, math.pi / 2, a))[:, None] ** 2
    if q['end'] == 'fade':
        b = min(b, n)
        y[n - b:n] *= np.cos(np.linspace(0, math.pi / 2, b))[:, None] ** 2
        y = y[:n]
    if q['end'] == 'cut':
        y = y[:n]
        c = round(.012 * SR)
        y[-c:] *= np.linspace(1, 0, c)[:, None]
        last = np.concatenate([y[-round(.7 * SR):], np.zeros((round(1.6 * SR), 2))])
        ring = echo(last, q['room']) * 1.6
        ring[:min(round(.7 * SR), len(y))] = 0
        y = np.concatenate([y, np.zeros((round(1.6 * SR), 2))])
        y[-len(ring):] += ring[-len(y):]
    return y


def lay(tunes, n, v=None):
    """All of them on one track of n samples. v: the voices, for stepping back."""
    out = np.zeros((n, 2))
    for q in tunes:
        y, i = play(q), round(q['a'] * SR)
        y = y[:n - i]
        out[i:i + len(y)] += y
    if v is not None:
        h = SR // 50                                               # fiftieths of a second
        loud = np.sqrt((np.pad(v, ((0, -len(v) % h), (0, 0))).mean(1).reshape(-1, h) ** 2).mean(1)) > 10 ** (-42 / 20)
        talk = np.convolve(loud, np.ones(21), 'same') > 0          # it does not come back between two words
        g, k = np.zeros(len(talk)), 0.
        for i, on in enumerate(talk):
            k += (on - k) * (.22 if on else .07)
            g[i] = k
        out *= 10 ** (UNDER * np.interp(np.arange(n) / h, np.arange(len(g)), g) / 20)[:, None]
    return out


def above(film, line, tunes, end):
    """How many dB a spoken line stands above the music under it. Voices are at -19."""
    import voice
    v = np.zeros((round(end * SR), 2))
    c, i = voice.clip(film, line['name']), round(line['t'] * SR)
    c = (c if c.ndim > 1 else np.stack([c, c], 1))[:len(v) - i]
    v[i:i + len(c)] = c
    under = [q for q in tunes if q['a'] < line['t'] + len(c) / SR and q['b'] > line['t']]
    if not under:
        return 99.
    m = lay(under, len(v), v)[i:i + len(c)]
    return -19. + line['db'] - 20 * math.log10(np.sqrt((m ** 2).mean()) + 1e-9)


def used(film):
    """The names of the pieces a film plays."""
    return sorted({q['name'] for q in film.music()}) if hasattr(film, 'music') else []
