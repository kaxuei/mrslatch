"""The sound of the films: only real recordings, from sounds/ (public domain, see sounds/CREDITS.csv).
s.play('window', 7.1, 1)   puts the LOUDEST moment of a recording on that second. Takes turns when there are several.
s.bed('rain', 0, 4.2, .4)  a place, as long as you like.   s.steps('wet', [1, 1.4, 1.8], .5)   single steps.
dull=400 keeps only what is below 400 Hz, as if heard through a wall. s.hall sets how much the room answers."""
import glob
import os

import numpy as np
import soundfile as sf

from sound import SR, Sound

HERE = os.path.dirname(os.path.abspath(__file__))
MADE = ('hum', 'breath', 'heart', 'motor', 'coin', 'beep', 'thud', 'clang', 'rattle', 'creak', 'crinkle', 'whoosh', 'roar', 'rain', 'step', 'glass', 'wub')


class Real(Sound):
    hall = 0.

    def __init__(self, seconds, seed=7):
        super().__init__(seconds, seed)
        self.turn, self.kept, self.cues = {}, {}, []
        self.air = np.zeros_like(self.out)

    def __getattribute__(self, name):
        if name in MADE:
            raise AttributeError(f'{name} is made from tones and noise. Use play, bed or steps.')
        return super().__getattribute__(name)

    def clip(self, name):
        if name not in self.kept:
            self.kept[name] = sf.read(f'{HERE}/sounds/{name}.ogg', dtype='float32')[0]
        return self.kept[name]

    def next(self, name):
        if os.path.exists(f'{HERE}/sounds/{name}.ogg'):
            return name
        all_ = sorted(glob.glob(f'{HERE}/sounds/{name}_[0-9].ogg'))
        if not all_:
            raise FileNotFoundError(f'no recording called {name}')
        k = self.turn[name] = self.turn.get(name, -1) + 1
        return os.path.basename(all_[k % len(all_)])[:-4]

    def below(self, x, hz):
        f = np.fft.rfft(x)
        return np.fft.irfft(f / (1 + (np.fft.rfftfreq(len(x), 1 / SR) / hz) ** 4), len(x)).astype(np.float32)

    def lay(self, t, x, vol, pan):
        a = int(t * SR)
        if a < 0:
            x, a = x[-a:], 0
        x = x[:max(0, len(self.out) - a)]
        both = np.stack([x * min(1, 1 - pan), x * min(1, 1 + pan)], 1) * vol
        self.out[a:a + len(x)] += both
        self.air[a:a + len(x)] += both * self.hall

    def play(self, name, t, vol=1., pan=0., rate=None, dull=None, long=None):
        who = self.next(name)
        x = self.clip(who)
        rate = rate or 1 + self.r.uniform(-.03, .03)
        x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x).astype(np.float32)
        if dull:
            x = self.below(x, dull)
        k = len(x) // 480
        top = int(np.sqrt((x[:k * 480].reshape(k, 480) ** 2).mean(1)).argmax()) * 480
        if long and len(x) > top + long * SR:                      # let go early
            x = x[:top + int(long * SR)].copy()
            m = min(len(x), int(.08 * SR))
            x[-m:] *= np.linspace(1, 0, m)
        self.lay(t - top / SR, x, vol, pan)
        self.cues.append((round(float(t), 3), who, round(float(vol), 2)))

    def bed(self, name, a, b, vol, fade=(.12, .12), dull=None, rate=1., grow=1.):
        x = self.clip(self.next(name))
        if rate != 1:
            x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x).astype(np.float32)
        n, m = int((b - a) * SR), int(.25 * SR)
        y, at = np.zeros(n + len(x), np.float32), 0
        w = np.sqrt(np.linspace(0, 1, m))
        while at < n:                                              # loops melt into each other
            q = x.copy()
            if at:
                q[:m] *= w
            q[-m:] *= w[::-1]
            y[at:at + len(q)] += q
            at += len(q) - m
        y = y[:n]
        if dull:
            y = self.below(y, dull)
        for k, side in zip((int(fade[0] * SR), int(fade[1] * SR)), (slice(None), slice(None, None, -1))):
            if k:
                y[side][:k] *= np.linspace(0, 1, k)
        self.lay(a, y * np.linspace(grow, 1, n), vol, 0)
        self.cues.append((round(float(a), 3), f'{name} until {b:.2f}', round(float(vol), 2)))

    def steps(self, kind, times, vol, pan=0., fall=1.):
        for i, t in enumerate(times):
            self.play(kind, float(t), vol * fall ** i, pan + .08 * (-1) ** i)

    def pulse(self, a, b, rate, vol):
        """A heartbeat: a real body landing on a floor, heard from the inside."""
        t = a
        while t < b - .1:
            self.play('body_2', t, vol, dull=150, rate=1.25, long=.16)
            self.play('body_2', t + .17, vol * .7, dull=150, rate=1.4, long=.14)
            t += 1 / rate

    def save(self, path):
        if self.air.any():                                         # a big room answers: every sound comes back 1000 times, weaker and weaker
            n = int(1.1 * SR)
            q = np.arange(n) / SR
            r = np.random.default_rng(3)
            for c in (0, 1):
                ir = r.standard_normal(n) * np.exp(-q * 5.2) * (q > .012)
                ir = self.below(ir.astype(np.float32), 3800)
                ir /= np.sqrt((ir ** 2).sum())
                size = 1 << int(np.ceil(np.log2(len(self.air) + n)))
                self.out[:, c] += np.fft.irfft(np.fft.rfft(self.air[:, c], size) * np.fft.rfft(ir, size), size)[:len(self.out)].astype(np.float32)
        return super().save(path)
