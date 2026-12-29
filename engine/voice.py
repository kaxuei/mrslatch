"""People who talk: the recordings, when each one is heard, how the mouth moves, and the words on the screen.
A film holds LINES = [say(...), ...]. The recordings are voice/<film>/<name>.ogg, one short file for each sentence.
soundtrack.py mixes them in and lowers everything else under them. finish.py writes them on the screen, word by word."""
import functools
import math
import os

import numpy as np

import pace

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000


@functools.lru_cache(None)
def clip(film, name):
    import soundfile as sf
    x, sr = sf.read(f'{HERE}/voice/{film}/{name}.ogg')
    if sr != SR:
        raise SystemExit(f'voice/{film}/{name}.ogg should be 48000 Hz')
    return x if x.ndim == 1 else x.mean(1)


def loud(x, step):
    """How loud each piece of `step` seconds is, 0 to 1."""
    n = int(step * SR)
    k = [np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, max(len(x) - n // 2, 1), n)]
    return np.array(k) / (np.percentile(k, 95) + 1e-9)


def say(t, name, text, high=.20, how='near', cold=False, db=0., pan=0., words=None):
    """t: when it starts. text: 'ROW ONE|ROW TWO'. how: near, phone, glass (behind a window), street, ear (a whisper right beside you).
    text can stay empty when a sign in the picture shows the words. cold: said by something that is not alive, so the letters are cold too. words: seconds from t at which each word is said."""
    return dict(t=t, name=name, text=text, high=high, how=how, cold=cold, db=db, pan=pan, words=words)


SHUT, HALF, WIDE = 'press', ('ee', 'oo'), 'ah'


def mouth(film, line, t, rest='press'):
    """The mouth for this moment. It follows the recording: loud is open, soft is half open, silence is shut."""
    k, t = loud(clip(film, line['name']), 1 / 12), pace.now(t)
    i = int(math.floor((t - line['t']) * 12 + 1e-6))
    if not 0 <= i < len(k) or k[i] < .10:
        return rest
    return WIDE if k[i] > .52 else HALF[(i // 2) % 2]


def words_of(film, lines, shots=(), hold=.45):
    """The lines as WORDS for finish.py: from, to, text, height, seconds of each word, cold. They leave with the picture they belong to."""
    out = []
    for i, q in enumerate(lines):
        if not q['text']:                                        # a sign in the picture already says it
            continue
        x, n = clip(film, q['name']), len(q['text'].replace('|', ' ').split())
        on = np.flatnonzero(loud(x, .02) > .08) * .02
        a, b = on[0], on[-1]
        when = q['words'] or [a + (b - a) * .92 * j / n for j in range(n)]
        end = q['t'] + b + max(hold, .29 * n - (b - a))             # quick talkers: the words still stay long enough to read
        after = next((w for w in lines[i + 1:] if w['text']), None)      # a second voice without words doesn't push them away
        if after and abs(after['high'] - q['high']) < .14:
            end = min(end, after['t'] + .02)
        end = min([end, *(s[1] for s in shots if s[0] <= q['t'] < s[1])])
        out.append((q['t'] + max(when[0] - .02, 0), end, q['text'], q['high'], [w - when[0] for w in when], q['cold']))
    return out


# how a place answers: metres to the nearest wall, how loud (dB), how long it rings (seconds), and up to which tone
ROOMS = {'street': (7., -15, .8, 2200), 'hall': (13., -13, 1.2, 3600), 'stone': (8., -14, .9, 3000), 'room': (2.6, -16, .32, 4200), 'metal': (3.2, -11, 1.0, 6000),
         'car': (.8, -15, .10, 2600), 'cabin': (1.6, -16, .22, 3000), 'church': (18., -11, 2.2, 2800), 'mouth': (.7, -9, .30, 1200), 'field': (30., -24, .5, 1500)}


def echo(x, room, seed=1):
    """Only what the walls give back, for two ears: a few clear first answers, then a tail that gets darker."""
    size, wet, seconds, dark = ROOMS[room]
    x = x if x.ndim == 2 else np.stack([x, x], 1)
    n = int((seconds + size / 343 * 4) * SR)
    t, r = np.arange(n) / SR, np.random.default_rng(seed)
    N = 2 ** math.ceil(math.log2(len(x) + n))
    f = np.fft.rfftfreq(N, 1 / SR)
    band = 1 / (1 + (170 / np.maximum(f, 1)) ** 4) / (1 + (f / dark) ** 4)
    dry, out = np.fft.rfft(x.mean(1), N), np.zeros_like(x)
    for ear in (0, 1):
        late = size / 343 * 2.2
        ir = r.standard_normal(n) * 10 ** (-3 * t / seconds) * np.clip((t - late * .6) / late, 0, 1)
        ir /= np.sqrt((ir ** 2).sum()) + 1e-9
        for i in range(6):
            ir[int(size / 343 * (1 + i * .62 + .25 * r.random()) * SR)] += .42 * .74 ** i * r.choice((-1, 1))
        out[:, ear] = np.fft.irfft(dry * np.fft.rfft(ir / np.sqrt((ir ** 2).sum()), N) * band, N)[:len(x)] * 10 ** (wet / 20)
    return out


def small_speaker(x, much=.9):
    """A phone cannot play the low part of a blow. It can play the overtones, and the ear then hears the low part too."""
    N = 2 ** math.ceil(math.log2(len(x) + 1))
    f = np.maximum(np.fft.rfftfreq(N, 1 / SR), 1)
    m = np.fft.irfft(np.fft.rfft(x.mean(1), N) / (1 + (f / 115) ** 8) / (1 + (32 / f) ** 4), N)
    top = np.abs(m).max() + 1e-9
    y = np.fft.irfft(np.fft.rfft(np.tanh(np.maximum(m, 0) / top * 3) * top, N) / (1 + (150 / f) ** 8) / (1 + (f / 420) ** 6), N)[:len(x)]
    return x + much * y[:, None]


def shape(x, how, room=None):
    """The same voice on a phone, behind glass, or in the street. Gives two ears back. room: the place answers in its own way."""
    n = 2 ** math.ceil(math.log2(len(x) + (3 if room else 1) * SR))
    f, X = np.fft.rfftfreq(n, 1 / SR), np.fft.rfft(x, n)
    low = lambda hz, k: 1 / (1 + (f / hz) ** (2 * k))
    high = lambda hz, k: 1 / (1 + (hz / np.maximum(f, 1)) ** (2 * k))
    back = lambda F: np.fft.irfft(F, n)
    if how == 'phone':
        y = back(X * high(420, 3) * low(3300, 4))
        y = np.tanh(y / (np.abs(y).max() + 1e-9) * 2.4)              # a small, hard loudspeaker
        y = np.fft.irfft(np.fft.rfft(y, n) * high(380, 2) * low(3600, 4), n)
        return np.stack([y, y], 1)
    if how == 'glass':
        y = back(X * low(1500, 1) * high(110, 2))
        return np.stack([y, y], 1)
    y = back(X * high(75, 2))
    if how == 'ear':                                             # dry and close, a touch of low warmth, nothing around it
        y = y + .35 * back(X * low(260, 2) * high(90, 2))
        return np.stack([y, y], 1)
    out = np.stack([y, y], 1)
    if room:
        return (out + echo(out, room) * 1.25)[:n]
    wet, late, dark = {'near': (.10, .28, 2600), 'street': (.24, .75, 2200)}[how]
    r = np.random.default_rng(3)
    k = int(late * SR)
    s = np.arange(k) / SR
    for ear in (0, 1):                                           # wet walls close by
        tail = r.standard_normal(k) * 10 ** (-3 * s / late) * np.clip((s - .012) / .01, 0, 1)
        t = np.fft.irfft(np.fft.rfft(y, 2 * n) * np.fft.rfft(tail / np.sqrt((tail ** 2).sum()), 2 * n), 2 * n)[:n]
        T = np.fft.rfft(t, n) * low(dark, 1) * high(200, 1)
        out[:, ear] += wet * back(T)
    return out


def level_of(y):
    """Loudness of the spoken parts only, in dB."""
    m = y.mean(1)
    k = np.array([(m[i:i + 960] ** 2).mean() for i in range(0, len(m) - 960, 960)])
    k = k[k > k.max() * .03]
    return 10 * math.log10(k.mean() + 1e-12)


def mix(film, lines, x, speech=-19., under=-8., where=lambda t: None, ease=.09):
    """x: the finished effects, two ears. The voices go on top, everything else steps back a little while somebody talks, over ease seconds. where(t): the room at that moment."""
    v, duck = np.zeros_like(x), np.zeros(len(x))
    for q in lines:
        c = clip(film, q['name'])
        y = shape(c, q['how'], where(q['t']))
        y *= 10 ** ((speech + q['db'] - level_of(y)) / 20)
        p = q['pan']
        y = y * np.array([math.cos((p + 1) * math.pi / 4), math.sin((p + 1) * math.pi / 4)]) * math.sqrt(2)
        i = int(q['t'] * SR)
        y = y[:len(x) - i]
        v[i:i + len(y)] += y
        duck[max(i - int(max(.06, ease / 2) * SR), 0):i + len(c)] = 1
    k = np.ones(int(ease * SR)) / int(ease * SR)                    # no hard steps
    size = 2 ** math.ceil(math.log2(len(duck) + len(k)))
    soft = np.fft.irfft(np.fft.rfft(duck, size) * np.fft.rfft(k, size), size)[len(k) // 2:][:len(x)]
    out = x * 10 ** (under * soft / 20)[:, None] + v
    peak = np.abs(out).max(1)                                    # a gentle limit for the loudest moments
    ceil = .89
    if peak.max() > ceil:
        n = int(.004 * SR)
        pad = np.pad(peak, (0, -len(peak) % n)).reshape(-1, n).max(1)
        near = np.maximum.reduce([np.roll(pad, s) for s in range(-3, 4)])
        g = np.minimum(1, ceil / near)
        g = np.convolve(np.pad(g, 3, 'edge'), np.ones(7) / 7, 'valid')
        out = out * np.minimum(np.interp(np.arange(len(x)), np.arange(len(g)) * n + n / 2, g), ceil / np.maximum(peak, ceil))[:, None]
    return out, v
