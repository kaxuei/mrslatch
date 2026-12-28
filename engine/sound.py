"""The sound half of the engine. Everything is made from numbers, so it is free and nobody else owns it.
An episode says what happens when:  s.thud(5.7, .8)   time in seconds, loudness from 0 to 1."""
import wave

import numpy as np

SR = 48000


class Sound:
    def __init__(self, seconds, seed=7):
        self.n = int(seconds * SR)
        self.out = np.zeros((self.n + SR, 2), np.float32)
        self.r = np.random.default_rng(seed)
        self.still = []

    # ---------- building blocks ----------
    def put(self, t, x, vol, pan=0.):
        a = int(t * SR)
        if a < 0:
            x, a = x[-a:], 0
        x = x[:max(0, len(self.out) - a)]
        self.out[a:a + len(x), 0] += (x * vol * min(1, 1 - pan)).astype(np.float32)
        self.out[a:a + len(x), 1] += (x * vol * min(1, 1 + pan)).astype(np.float32)

    def time(self, d):
        return np.arange(int(d * SR)) / SR

    def noise(self, d, low, high):
        """Hiss between two pitches, in Hz."""
        n = int(d * SR)
        f = np.fft.rfft(self.r.standard_normal(n))
        q = np.fft.rfftfreq(n, 1 / SR)
        f *= 1 / (1 + (q / high) ** 6) * (1 - 1 / (1 + (q / max(low, 1)) ** 6))
        x = np.fft.irfft(f, n)
        return x / (np.abs(x).max() + 1e-9)

    def ends(self, x, a=.05, b=.05):
        a, b = int(a * SR), int(b * SR)
        x = x.copy()
        x[:a] *= np.linspace(0, 1, a)
        x[len(x) - b:] *= np.linspace(1, 0, b)
        return x

    def ring(self, d, tones, fall):
        """A struck thing: tones is [(Hz, loudness)]."""
        t = self.time(d)
        return sum(v * np.sin(2 * np.pi * f * t + i) * np.exp(-t * fall * (1 + .25 * i)) for i, (f, v) in enumerate(tones))

    # ---------- things that happen ----------
    def hum(self, a, b, vol):
        t = self.time(b - a)
        x = sum(v * np.sin(2 * np.pi * f * t) for f, v in ((60, .5), (120, 1), (180, .3), (240, .25))) / 2 + .5 * self.noise(b - a, 60, 500)
        self.put(a, self.ends(x, .2, .2), vol)

    def breath(self, a, b, vol, every=2.6):
        t = a
        while t < b - 1:
            for off, d, lo, hi, v in ((0, .9, 500, 2600, .7), (1.15, 1.1, 300, 1700, 1.)):
                x = self.noise(d, lo, hi) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 1.6
                self.put(t + off, x, vol * v)
            t += every

    def heart(self, a, b, rate, vol):
        t = a
        while t < b:
            for off, v in ((0, 1), (.17, .7)):
                q = self.time(.22)
                self.put(t + off, np.sin(2 * np.pi * (58 * q + 1.1 * np.exp(-q * 30))) * np.exp(-q * 19), vol * v)
            t += 1 / rate

    def motor(self, a, b, vol):
        d = b - a
        t = self.time(d)
        w = 1 + .015 * np.sin(2 * np.pi * 7 * t)
        ph = 2 * np.pi * np.cumsum(92 * w * np.minimum(1, .55 + t * 3)) / SR
        x = .6 * np.sign(np.sin(ph)) * .5 + .4 * np.sin(2 * ph) + .3 * np.sin(5 * ph) + .35 * self.noise(d, 300, 3200)
        x *= .8 + .2 * np.sin(2 * np.pi * 11 * t)
        self.put(a, self.ends(x, .05, .09), vol)

    def coin(self, t, vol):
        for i in range(4):
            g = float(self.r.uniform(.94, 1.06))
            self.put(t + .055 * i + .02 * i * i, self.ring(.5, [(3180 * g, 1), (5230 * g, .7), (7410 * g, .4), (9120 * g, .2)], 17), vol * .8 ** i, .3)
        self.put(t + .30, self.ring(.4, [(210, 1), (640, .5), (1130, .3)], 22), vol)

    def beep(self, t, vol):
        q = self.time(.12)
        self.put(t, self.ends(np.sin(2 * np.pi * 1760 * q) + .25 * np.sin(2 * np.pi * 3520 * q), .004, .03), vol, .3)

    def thud(self, t, vol):
        q = self.time(.9)
        x = np.sin(2 * np.pi * (46 * q + 2.4 * (1 - np.exp(-q * 16)))) * np.exp(-q * 6.5)
        x[:int(.12 * SR)] += .5 * self.noise(.12, 80, 1400) * np.exp(-self.time(.12) * 40)
        self.put(t, x, vol)

    def clang(self, t, vol):
        self.put(t, self.ring(1.6, [(233, 1), (587, .8), (1046, .6), (1735, .45), (2610, .3)], 3.4), vol * .4)
        self.put(t, self.noise(.05, 800, 7000) * np.exp(-self.time(.05) * 60), vol * .6)

    def rattle(self, t, vol):
        for i in range(9):
            g = float(self.r.uniform(.8, 1.25))
            self.put(t + i * .045 + float(self.r.uniform(0, .02)), self.ring(.25, [(820 * g, 1), (1930 * g, .6), (3340 * g, .4)], 26), vol * .30 * .82 ** i, float(self.r.uniform(-.7, .7)))

    def creak(self, t, vol):
        d = .7
        q = self.time(d)
        f = 210 + 130 * np.sin(np.pi * q / d) + 9 * np.sin(2 * np.pi * 21 * q)
        ph = 2 * np.pi * np.cumsum(f) / SR
        self.put(t, self.ends((np.sin(ph) + .6 * np.sin(2.02 * ph) + .4 * np.sin(3.1 * ph)) * (.4 + .6 * (np.sin(2 * np.pi * 34 * q) > -.2)), .08, .2), vol * .6, -.2)

    def crinkle(self, t, vol):
        x = self.noise(.55, 2200, 11000)
        g = np.zeros(len(x))
        for _ in range(26):
            i = int(self.r.integers(0, len(x) - 2400))
            g[i:i + 2400] += float(self.r.uniform(.2, 1)) * np.exp(-np.arange(2400) / 420)
        self.put(t, x * np.minimum(g, 1.4), vol)

    def whoosh(self, t, d, vol):
        x = self.noise(d, 120, 1900) * np.sin(np.pi * np.linspace(0, 1, int(d * SR)) ** 1.7) ** 1.4
        self.put(t, x, vol)

    def roar(self, a, b, vol):
        """Something very big and heavy, far away and coming closer."""
        d = b - a
        self.put(a, self.ends(self.noise(d, 24, 170), .1, .05) * np.linspace(.12, 1, int(d * SR)) ** 2, vol)

    def rain(self, a, b, vol, muffled=False):
        d = b - a
        lo, hi = (90, 700) if muffled else (500, 9000)
        for pan in (-.8, .8):
            x = self.noise(d, lo, hi) * .5
            for _ in range(int(d * (14 if muffled else 60))):        # single drops you can pick out
                i, g = int(self.r.integers(0, max(1, len(x) - 900))), float(self.r.uniform(.2, 1)) ** 2
                f = float(self.r.uniform(300, 700) if muffled else self.r.uniform(1400, 5200))
                x[i:i + 900] += g * np.sin(2 * np.pi * f * np.arange(900) / SR) * np.exp(-np.arange(900) / 130)
            self.put(a, self.ends(x, .03, .03), vol, pan)

    def step(self, t, vol, pan=0.):
        """A shoe on wet stone."""
        q = self.time(.16)
        self.put(t, np.sin(2 * np.pi * (70 * q + 1.2 * (1 - np.exp(-q * 40)))) * np.exp(-q * 32), vol, pan)
        self.put(t + .012, self.noise(.16, 700, 5200) * np.exp(-q * 26), vol * .55, pan)

    def glass(self, t, vol):
        self.put(t, self.noise(.5, 1800, 14000) * np.exp(-self.time(.5) * 9), vol)
        for _ in range(46):
            f, at = float(self.r.uniform(2100, 8600)), float(self.r.exponential(.22))
            self.put(t + at, self.ring(.35, [(f, 1), (f * 1.52, .6), (f * 2.31, .35)], float(self.r.uniform(14, 34))), vol * float(self.r.uniform(.05, .28)) * np.exp(-at), float(self.r.uniform(-.8, .8)))

    def wub(self, t, d, vol):
        """A stiff sheet spinning through the air."""
        q = self.time(d)
        self.put(t, self.ends(self.noise(d, 90, 900) * (.5 + .5 * np.sin(2 * np.pi * (6 * q + 7 * q * q / d))) ** 3, .04, .1), vol)

    # ---------- the finished file ----------
    def quiet(self, a, b, down=.10, up=.02):
        """Everything stops from a to b. Use it once, right before the biggest moment."""
        self.still.append((a, b, down, up))

    def save(self, path):
        x, t = self.out[:self.n].copy(), np.arange(self.n) / SR
        for a, b, down, up in self.still:
            x *= (1 - np.clip((t - a) / down, 0, 1) * np.clip((b - t) / up, 0, 1))[:, None]
        x = np.tanh(x / max(.35, np.abs(x).max() * .72)) * .92      # loud parts are rounded off, never cracked
        m = int(.03 * SR)
        x[-m:] *= np.linspace(1, 0, m)[:, None]
        with wave.open(path, 'wb') as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((x * 32767).astype('<i2').tobytes())
        return x
