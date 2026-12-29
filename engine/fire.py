"""Fire, smoke and explosions, as flat pixel pictures that belong to our world.

Nothing here is drawn by hand. A small wind tunnel (wind, heat, smoke and fuel in squares) runs for a few seconds, and each moment becomes a picture.
What makes fire look like fire:   its color comes from how hot it is; it curls; its light flickers about eight times a second; the air above it bends;
                                  sparks leave streaks and bounce; it is filmed dark enough to keep its color.
What makes an explosion look real: a flash of two pictures; a ring of bent air; it grows very fast and then slows down; it rolls into itself; it cools from the outside,
                                  so the fire ends up inside the smoke; pieces fly in arcs and pull smoke behind them; dust runs along the ground; everything around it is lit;
                                  the camera gets a push; smoke and a burnt spot stay behind."""
import hashlib
import inspect
import math
import os

import bpy
import numpy as np
from numba import njit

import pixel
from pixel import BAYER, Skin, material, pal
from stage import P, Bits

HERE = os.path.dirname(os.path.abspath(__file__))
HEAT = pal('1c0a08', '3e0e08', '7a1808', 'b82c08', 'e8520c', 'ff8420', 'ffb648', 'ffe08c', 'fff6d8')      # how hot it is: almost cold to white hot
SOOT = pal('120e18', '241c28', '3a303a', '56484e', '766468', '9a8682', 'bca69a')                            # smoke: in the shade to in the light
STEAM = pal('4a4458', '6e6678', '948a98', 'b8aeb6', 'd8ced0', 'efe8e4')
DUST = pal('2c2028', '463440', '66504e', '8a6e5e', 'ae9074', 'ceb08c')


# ---------- the wind tunnel ----------
@njit(cache=True, fastmath=True)
def carry(q, u, v, dt, out):
    """Everything moves with the wind."""
    h, w = q.shape
    for y in range(h):
        for x in range(w):
            a, b = min(max(x - dt * u[y, x], 0.), w - 1.001), min(max(y - dt * v[y, x], 0.), h - 1.001)
            i, j = int(a), int(b)
            a -= i
            b -= j
            out[y, x] = (q[j, i] * (1 - a) + q[j, i + 1] * a) * (1 - b) + (q[j + 1, i] * (1 - a) + q[j + 1, i + 1] * a) * b


@njit(cache=True, fastmath=True)
def sharp(q, u, v, dt, A, B, out):
    """The same, there and back again, which finds what was smeared and puts it back."""
    h, w = q.shape
    carry(q, u, v, dt, A)
    carry(A, u, v, -dt, B)
    for y in range(h):
        for x in range(w):
            a, b = min(max(x - dt * u[y, x], 0.), w - 1.001), min(max(y - dt * v[y, x], 0.), h - 1.001)
            i, j = int(a), int(b)
            lo = min(q[j, i], q[j, i + 1], q[j + 1, i], q[j + 1, i + 1])
            hi = max(q[j, i], q[j, i + 1], q[j + 1, i], q[j + 1, i + 1])
            out[y, x] = min(max(A[y, x] + .5 * (q[y, x] - B[y, x]), lo), hi)


@njit(cache=True, fastmath=True)
def calm(u, v, p, more, turns):
    """Wind can not pile up: what goes into a square comes out of it. more: where gas is made, it has to push everything else away. The ground is hard, the sky is open."""
    h, w = u.shape
    for _ in range(turns):
        for c in (0, 1):
            for y in range(h):
                for x in range((y + c) % 2, w, 2):
                    l = p[y, x - 1] if x > 0 else 0.
                    r = p[y, x + 1] if x < w - 1 else 0.
                    t = p[y + 1, x] if y < h - 1 else 0.
                    b = p[y - 1, x] if y > 0 else p[y, x]
                    ur = u[y, x + 1] if x < w - 1 else u[y, x]
                    ul = u[y, x - 1] if x > 0 else u[y, x]
                    vt = v[y + 1, x] if y < h - 1 else v[y, x]
                    vb = v[y - 1, x] if y > 0 else -v[y, x]
                    d = .5 * (ur - ul + vt - vb) - more[y, x]
                    p[y, x] += 1.75 * ((l + r + t + b - d) * .25 - p[y, x])
    for y in range(h):
        for x in range(w):
            l = p[y, x - 1] if x > 0 else 0.
            r = p[y, x + 1] if x < w - 1 else 0.
            t = p[y + 1, x] if y < h - 1 else 0.
            b = p[y - 1, x] if y > 0 else p[y, x]
            u[y, x] -= .5 * (r - l)
            v[y, x] -= .5 * (t - b)


@njit(cache=True, fastmath=True)
def curl(u, v, k, dt):
    """Small whirls die in a coarse tunnel. This keeps them alive, and they are what makes it look like fire."""
    h, w = u.shape
    c = np.zeros((h, w), np.float32)
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            c[y, x] = .5 * (v[y, x + 1] - v[y, x - 1] - u[y + 1, x] + u[y - 1, x])
    for y in range(2, h - 2):
        for x in range(2, w - 2):
            gx, gy = .5 * (abs(c[y, x + 1]) - abs(c[y, x - 1])), .5 * (abs(c[y + 1, x]) - abs(c[y - 1, x]))
            n = math.sqrt(gx * gx + gy * gy) + 1e-4
            u[y, x] += dt * k * gy / n * c[y, x]
            v[y, x] -= dt * k * gx / n * c[y, x]


class Tunnel:
    """w, h in squares. Row 0 is the ground. Wind in squares a second. T: heat, 0 to 1 and more. S: smoke. F: fuel that has not burnt yet."""
    def __init__(self, w, h, seed=1):
        z = lambda: np.zeros((h, w), np.float32)
        self.w, self.h, self.r = w, h, np.random.default_rng(seed)
        self.u, self.v, self.p, self.T, self.S, self.F, self.more, self.a, self.b, self.c = (z() for _ in range(10))
        self.y, self.x = np.mgrid[0:h, 0:w].astype(np.float32)
        self.t = 0.

    def noise(self, size, speed=1., k=0):
        """Soft patches that change with time, -1 to 1."""
        i = math.floor(self.t * speed)
        f = self.t * speed - i
        g = lambda n: Skin(self.w, self.h).blotch(size, 1000 * k + n).astype(np.float32)
        return ((g(i) * (1 - f) + g(i + 1) * f) - .5) * 2

    def step(self, dt, lift=240., heavy=0., whirl=6., cool=1.5, glow=.5, burn=5., make=1., thin=.4, drag=0., turns=26):
        """lift: how strongly heat rises. cool: how fast it loses heat, glow: how much faster when it is very hot. burn: how fast fuel burns, make: smoke from burnt fuel. thin: how fast smoke thins out."""
        self.t += dt
        u, v, T, S, F = self.u, self.v, self.T, self.S, self.F
        on = np.minimum(F, burn * dt * F * (T > .15) + burn * .3 * dt * (F > .02) * (T > .15))
        F -= on
        T += on * 3.2
        S += on * make
        self.more += on * 14
        v += dt * (lift * T - heavy * S)
        curl(u, v, whirl, dt)
        calm(u, v, self.p, self.more, turns)
        self.more[:] = 0
        for q in ('T', 'S', 'F'):
            sharp(getattr(self, q), u, v, dt, self.a, self.b, self.c)
            old = getattr(self, q)
            setattr(self, q, self.c)
            self.c = old
        carry(u, u, v, dt, self.a)
        carry(v, u, v, dt, self.b)
        k = 1 - drag * dt
        self.u, self.v, self.a, self.b = self.a * k, self.b * k, u, v
        self.T *= np.exp(-dt * (cool + glow * np.minimum(self.T, 2) ** 3))
        self.S *= math.exp(-dt * thin)


# ---------- how it looks ----------
def picture(T, S, smoke=SOOT, thick=1.6, hot=1., edge=.10, sky=(.55, .8), fire=1.):
    """One moment of the tunnel as a pixel picture. The hottest place is white, then yellow, orange, red, and what is cold is smoke. hot: how bright it gets. Keep it low: fire filmed too bright loses its color."""
    import cv2
    T, S = T[::-1], S[::-1]
    h, w = T.shape
    s = Skin(w, h, 1)
    b = BAYER[s.y % 4, s.x % 4]
    soft = cv2.GaussianBlur(S, (0, 0), 1.6)
    z = np.sqrt(np.clip(soft, 0, 3)) * 7                         # smoke has a shape: thick places stand out
    gy, gx = np.gradient(z)
    n = 1 / np.sqrt(1 + gx * gx + gy * gy)
    light = (-gx * sky[0] * .7 - gy * sky[1] * -1. * -1 + .55) * n
    warm = cv2.GaussianBlur(np.clip(T, 0, 1.4), (0, 0), 7)         # the fire inside lights the smoke around it
    v = np.clip(.10 + .50 * light + .10 * (1 - s.y / h), 0, 1)
    s.tone(v, smoke, .7)
    s.c = np.clip(s.c + np.minimum(warm * 1.1, .8)[..., None] * np.array((.95, .34, .10)) * (.35 + .65 * v[..., None]), 0, 1)
    cover = 1 - np.exp(-np.clip(S, 0, None) * thick)
    s.a = cover > edge + b * .72
    k = T * fire
    i = np.clip(np.floor((k - .10) / .95 * (len(HEAT) - 1) + .5 + (b - .5) * .8), 0, len(HEAT) - 1).astype(int)
    burning = (k > .16 + b * .10)
    s.c[burning] = HEAT[i][burning]
    s.a |= burning
    s.glow = np.where(burning, -glare(i, hot), np.minimum(warm * .35, .3))
    s.rough[:], s.up[:] = .95, 0
    return s


def glare(i, k=1.):
    """How bright each heat step is. Filmed on purpose too dark: a fire that is too bright turns white and loses its color."""
    return .62 + .95 * k * (i / (len(HEAT) - 1)) ** 2.2


def A3(c):
    return pal(c)[0]


class Pictures:
    """Many pictures, small in memory: each one becomes a Skin when you ask for it."""
    def __init__(self, c, a, g):
        self.c, self.a, self.g = c, a, g

    def __len__(self):
        return len(self.c)

    def __getitem__(self, i):
        s = Skin(self.c.shape[2], self.c.shape[1], 1)
        s.c, s.a, s.glow = self.c[i] / 255., self.a[i], self.g[i].astype(float)
        s.rough[:], s.up[:] = .95, 0
        return s


def kept(f):
    """Pictures are made once and then read from work/cache."""
    def get(*a, **k):
        with open(os.path.abspath(__file__), encoding='utf-8') as g:
            me = g.read()
        key = hashlib.md5((me[:me.index('\n# ---------- in the scene')] + f.__name__ + repr((a, sorted(k.items())))).encode()).hexdigest()[:14]
        path = f'{HERE}/work/cache/pictures/{f.__name__}_{key}.npz'
        if not os.path.exists(path):
            q = f(*a, **k)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            part = f'{path[:-4]}.{os.getpid()}.npz'
            np.savez_compressed(part, c=np.stack([(s.c * 255).astype(np.uint8) for s in q[0]]), a=np.stack([s.a for s in q[0]]), g=np.stack([s.glow for s in q[0]]).astype(np.float16), t=np.array(q[1]), b=np.array(q[2]))
            pixel.settle(part, path)
        z = pixel.patient(np.load, path)
        return Pictures(z['c'], z['a'], z['g']), z['t'].tolist(), z['b'].tolist()
    return get


@kept
def flames(w=70, h=110, wide=26, n=24, seed=1, tall=1., smoke=0., fps=12):
    """A fire that goes on for ever: n pictures, 12 a second, and the last one leads into the first. wide: how wide it burns at the foot, tall: 1 fills the picture.
    The air rises faster and faster and pulls in air from the sides, so the tongues get thin. Whirls that rise with it curl them."""
    q, dt, cx = Tunnel(w, h, seed), 1 / 48, w / 2 - .5
    seen, warm, over, each = [], int(1.3 * 48), 8, 48 // fps      # over: so many pictures are mixed to close the ring
    big, small = (Skin(w + 60, h * 7, 1).blotch(z, seed + z) for z in (19, 8))
    gust, spot = Skin(w * 7, h, 1).blotch(16, seed + 40), Skin(w, 640, 1).blotch(7, seed + 50)
    Y, X = np.mgrid[0:h, 0:w]
    up = (95 + 1.05 * Y) * tall
    foot = np.clip(1.25 - (abs(X - cx) / (wide / 2)) ** 2.4, 0, 1)
    for i in range(warm + (n + over) * each):
        t = i * dt
        def psi(f, speed, size):                                # whirls that travel upwards
            k = int(h * 6 - 1 - (t * speed) % (h * 5))
            return f[(np.arange(h) + k - h) % len(f)][:, 20:20 + w] * size
        s = psi(big, -78, 1500) + psi(small, -100, 420)
        gy, gx = np.gradient(s)
        ramp = np.clip((Y - 3) / 26, 0, 1)
        q.u[:] = gy * ramp - (X - cx) * (.55 + 1.5 * np.clip(Y / h, 0, 1)) * ramp + 26 * math.sin(t * 2.1 + seed) * (Y / h) ** 1.5
        q.v[:] = up - gx * ramp
        k = spot[int(t * 60) % 600]                              # some places burn higher than others, and that changes
        q.T = np.maximum(q.T, np.minimum(foot * np.clip(2.3 * k - .22, 0, 1.2), 1.12) * (Y < 6))
        if smoke:
            q.S += foot * dt * 2.4 * smoke * (Y < 8)
        for name in ('T', 'S'):
            sharp(getattr(q, name), q.u, q.v, dt, q.a, q.b, q.c)
            old = getattr(q, name)
            setattr(q, name, q.c)
            q.c = old
        q.T = np.maximum(q.T - dt * (1.05 + 1.3 * (abs(X - cx) / (wide * .8)) ** 2 + .9 * (1 - q.T)) / tall, 0).astype(np.float32)
        q.S *= math.exp(-dt * .8)
        if i >= warm and (i - warm) % each == 0:
            seen.append((q.T.copy(), q.S.copy()))
    for j in range(over):
        k = (j + 1) / (over + 1)
        seen[j] = tuple(a * k + b * (1 - k) for a, b in zip(seen[j], seen[n + j]))
    pics = [picture(T, S, thick=1.3, edge=.16) for T, S in seen[:n]]
    light = [float(np.clip(T, 0, 1).sum()) for T, _ in seen[:n]]
    return pics, [i / fps for i in range(n)], [v / max(light) for v in light]


def rolled(seed, n=96):
    """A lumpy pattern that goes on past its edges: the skin of a puff."""
    r = np.random.default_rng(seed)
    f = np.zeros((n, n))
    y, x = np.mgrid[0:n, 0:n] / n * 2 * math.pi
    for _ in range(26):
        a, b = r.integers(-5, 6, 2)
        f += np.sin(a * x + b * y + r.random() * 7) / (1 + math.hypot(a, b) * .55)
    f = (f - f.min()) / np.ptp(f)
    return f


@kept
def blast(w=230, h=230, R=62, seed=3, long=3.2, ground=True, smoke='soot', fire=1., lift=1., count=34, flat=1.):
    """An explosion from the first flash to the last smoke: many puffs that shoot out, get slower, roll and cool. R: how big the ball gets, in pixels.
    The outside cools first, so the fire ends up between and under the puffs. Gives the pictures, the second each one starts, and how bright it is then."""
    r = np.random.default_rng(seed)
    cx, cy = w / 2 - .5, R * .30 if ground else h * .45          # y counts from the ground up
    lay = {'soot': SOOT, 'steam': STEAM, 'dust': DUST}[smoke]
    skin = [rolled(seed * 10 + i) for i in range(3)]
    puffs = []                                                 # direction, how far, how big, how hot, how it turns, layer
    for i in range(count):
        core = i < count * .36
        a = r.uniform(.02, .98) * math.pi if ground else r.random() * 2 * math.pi
        far = r.uniform(.05, .42) if core else r.uniform(.55, .98) * (1.0 if .25 < a / math.pi < .75 else .92)
        big = r.uniform(.38, .54) if core else r.uniform(.17, .38)
        puffs.append((a, far, big, r.uniform(.85, 1.25) if core else r.uniform(.55, 1.), r.random(2) * 96, r.choice((-1, 1)) * r.uniform(.6, 1.4), r.uniform(0, 1), skin[i % 3]))
    if ground:                                                 # a skirt that runs along the ground
        for i in range(10):
            s = 1 if i % 2 else -1
            puffs.append((0. if s > 0 else math.pi, r.uniform(.55, 1.30), r.uniform(.15, .26), r.uniform(.25, .55), r.random(2) * 96, s * 1.2, r.uniform(.3, 1.), skin[i % 3]))
    puffs.sort(key=lambda p: p[6] + (p[1] < .45) * -.6)           # far ones first
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    Y = h - 1 - Y                                              # up is up
    B = BAYER[np.arange(h)[:, None] % 4, np.arange(w)[None] % 4]
    spot = rolled(seed + 99, 128)[np.arange(h)[:, None] % 128, np.arange(w)[None] % 128]
    when = [i / 24 for i in range(9)] + [9 / 24 + i / 12 for i in range(int((long - .375) * 12))]
    pics, bright = [], []
    for n, t in enumerate(when):
        s = Skin(w, h, 1)
        s.a[:] = False
        s.rough[:], s.up[:] = .95, 0
        out = (1 - math.exp(-t / .075)) * .86 + .14 * (1 - math.exp(-t / .6))      # very fast, then slower and slower
        rise = lift * R * (.10 * t + .56 * max(t - .15, 0) ** 1.15)
        if t < 1 / 48:                                          # one picture of nothing but light
            ang = np.arctan2(Y - cy, X - cx)
            ray = R * (.34 + .30 * np.abs(np.sin(ang * 4.5 + seed)) ** 7 + .22 * np.abs(np.sin(ang * 3 + 1)) ** 11)
            d = np.hypot(X - cx, Y - cy)
            s.a = d < ray
            s.c[:] = np.where((d < ray * .72)[..., None], A3('fffdf0'), A3('ffe9a8'))
            s.glow = np.where(s.a, -3., 0.)
            pics.append(s), bright.append(1.)
            continue
        deep, heat, nx, ny, lump = np.full((h, w), -1e9), np.zeros((h, w)), np.zeros((h, w)), np.zeros((h, w)), np.zeros((h, w))
        for a, far, big, hot, off, turn, z, tex in puffs:
            skirt = far > 1 or big < .26 and abs(math.sin(a)) < .01
            px = cx + math.cos(a) * far * R * out * (1 + .10 * t) * (1 + 1.5 * (1 - flat))
            py = cy + math.sin(a) * far * R * out * .98 * flat + rise * flat * (0 if skirt else .55 + .6 * abs(math.sin(a)) * far)
            pr = R * big * (.35 + .65 * out) * (1 + .20 * min(t, 2.5)) * (.86 if skirt else 1)
            x0, x1, y0, y1 = int(max(px - pr * 1.3, 0)), int(min(px + pr * 1.3 + 2, w)), int(max(h - 1 - py - pr * 1.3, 0)), int(min(h - 1 - py + pr * 1.3 + 2, h))
            if x0 >= x1 or y0 >= y1:
                continue
            q = np.s_[y0:y1, x0:x1]
            u, v = (X[q] - px) / pr, (Y[q] - py) / pr
            rr = np.hypot(u, v)
            ball = np.sqrt(np.clip(1.25 - rr ** 2, .02, None))
            roll = 34 * (1 - math.exp(-t * 1.7)) + 5 * t                   # the skin of the ball rolls outwards and over
            i, j = (off[0] + np.arctan2(u, ball) * 21 - roll * math.cos(a) * abs(turn)).astype(int) % 96, (off[1] + np.arctan2(v, ball) * 21 - roll * math.sin(a) * abs(turn)).astype(int) % 96
            m = tex[j, i]
            edge = 1 + .30 * (m - .5)
            inside = rr < edge
            d = np.sqrt(np.clip(edge ** 2 - rr ** 2, 0, None)) * pr + z * R * .8 + (m - .5) * pr * .55
            top = inside & (d > deep[q])
            deep[q] = np.where(top, d, deep[q])
            k = hot * fire * math.exp(-t / (.50 + .60 * max(hot - .5, 0))) * 1.75
            face = np.sqrt(np.clip(1 - np.minimum(rr / edge, 1) ** 2, 0, 1))
            H = np.minimum(k, 1.45) * (.50 + .55 * (1 - m)) - .30 * min(t * 3, 1) * (.25 + m) + .22 * (face - .75) - .34 * np.clip(np.hypot(X[q] - cx, Y[q] - cy - rise) / (R * max(out, .3)) - .45, 0, 1)
            heat[q] = np.where(top, H, heat[q])
            lump[q] = np.where(top, m, lump[q])
            nx[q], ny[q] = np.where(top, u / edge, nx[q]), np.where(top, v / edge, ny[q])
        import cv2
        on = deep > -1e8
        soft = cv2.GaussianBlur(np.where(on, deep, 0).astype(np.float32), (0, 0), 5) / np.maximum(cv2.GaussianBlur(on.astype(np.float32), (0, 0), 5), .05)
        crack = np.clip((soft - deep) / (R * .22), 0, 1) * on             # the deep places between the puffs stay hot longest
        heat += crack * 1.15 * fire * math.exp(-t / .95)
        gone = np.clip((t - .24 * long * fire) / (long - .24 * long * fire), 0, 1) ** (1.15 if fire else .7)              # smoke gets holes and is gone
        s.a = on & (spot * .75 + lump * .25 + B * .10 > gone * 1.12 - .06)
        light = np.clip(.40 + .34 * (-nx * .55 + ny * .75) + .30 * (lump - .5) - .30 * crack + .12 * gone, 0, 1)
        s.tone(light, lay, .5)
        warm = cv2.GaussianBlur(np.clip(heat, 0, 1.2).astype(np.float32) * on, (0, 0), 9)
        s.c = np.clip(s.c + np.minimum(warm * .9, .55)[..., None] * np.array((.95, .34, .10)) * (.3 + .7 * light[..., None]), 0, 1)
        i = np.clip(np.floor((heat - .12) / 1.05 * (len(HEAT) - 1) + .5 + (B - .5) * .55), 0, len(HEAT) - 1).astype(int)
        burning = on & (heat > .20 + B * .10)
        s.c[burning] = HEAT[i][burning]
        s.glow = np.where(burning, -glare(i), np.minimum(warm * .25, .25)) * s.a
        pics.append(s)
        bright.append(float((np.clip(heat, 0, 1.4) ** 2 * s.a).sum()) / (R * R * 3.2))
    return pics, when, [min(b, 1.) for b in bright]


# ---------- in the scene ----------
def sheet(name, s, pixel_=P):
    """A picture without thickness, made quickly: one strip for each run of pixels. Its foot is in the middle of its lower edge."""
    H, W = s.a.shape
    d = np.diff(np.pad(s.a, ((0, 0), (1, 1))).astype(np.int8), axis=1)
    j, a = np.nonzero(d == 1)
    _, b = np.nonzero(d == -1)
    n = len(j)
    X, Z = lambda i: (i - W / 2) * pixel_, lambda i: (H - i) * pixel_
    v = np.zeros((n, 4, 3), np.float32)
    v[:, :, 0] = np.stack([X(a), X(b), X(b), X(a)], 1)
    v[:, :, 2] = np.stack([Z(j + 1), Z(j + 1), Z(j), Z(j)], 1)
    uv = np.stack([np.stack([a, b, b, a], 1) / W, 1 - np.stack([j + 1, j + 1, j, j], 1) / H], 2)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.reshape(-1, 3).tolist(), [], np.arange(n * 4).reshape(-1, 4).tolist())
    me.uv_layers.new().data.foreach_set('uv', uv.astype(np.float32).ravel())
    me.materials.append(material(me.name, s))
    o = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(o)
    o.visible_shadow = o.visible_diffuse = False
    return o


class Flip:
    """Pictures one after the other. Each one becomes a thing in the room when it is needed. loop: it goes on for ever."""
    def __init__(self, name, made, loop=False, pixel_=P):
        (self.pics, self.when, self.bright), self.name, self.loop, self.pixel, self.made, self.out = made, name, loop, pixel_, {}, None

    def at(self, t):
        if self.loop:
            return int(t * 12 + 1e-6) % len(self.pics)
        return max(np.searchsorted(self.when, t + 1e-6) - 1, 0)

    def show(self, t, x, y=0., z=0., size=1., left=False, turn=0.):
        self.hide()
        if t < 0 or not self.loop and t > self.when[-1] + .083:
            return 0.
        i = self.at(t)
        if not self.pics.a[i].any():
            return 0.
        if i not in self.made:
            self.made[i] = sheet(f'{self.name}_{i}', self.pics[i], self.pixel)
        o = self.out = self.made[i]
        o.hide_render, o.location, o.scale, o.rotation_euler.z = False, (x, y, z), (-size if left else size, 1, size), math.radians(turn)
        return self.bright[i]

    def hide(self):
        if self.out:
            self.out.hide_render = True
        self.out = None


class Sparks:
    """Glowing bits with a streak behind them, as long as the way they fly while the shutter is open. They fall, bounce, get darker and go out."""
    COLORS = ((1, .86, .52), 7.), ((1, .50, .14), 4.), ((.85, .16, .03), 1.6)

    def __init__(self, name, n=90, seed=1, speed=5., up=1.2, spread=1., life=1.1, drag=1.6, bounce=.4, size=1., shutter=1 / 30, flat=.25):
        r = np.random.default_rng(seed)
        a = r.random(n) * 2 * math.pi
        s = speed * (.25 + .75 * r.random(n) ** 1.6)
        el = np.clip(r.normal(up, .5, n), .05, 1.5) if up else r.random(n) * math.pi - math.pi / 2
        self.v0 = np.stack([np.cos(a) * np.cos(el) * spread, np.sin(a) * np.cos(el) * flat, np.sin(el)], 1) * s[:, None]
        self.life, self.drag, self.bounce, self.size, self.shutter, self.n = life * (.35 + .65 * r.random(n)), drag, bounce, size, shutter, n
        self.bits = [Bits(f'{name}{i}', n, c, g) for i, (c, g) in enumerate(self.COLORS)]
        self.way = {}

    def path(self, at, floor):
        """Where each one is, 96 times a second."""
        key = tuple(np.round(at, 4)), floor
        if key not in self.way:
            p, v, dt, out = np.repeat(np.array([at], float), self.n, 0), self.v0.copy(), 1 / 96, []
            for _ in range(int(self.life.max() * 96) + 8):
                out.append(p.copy())
                v[:, 2] -= 9.8 * .62 * dt
                v *= 1 - self.drag * dt * .6
                p = p + v * dt
                hit = (p[:, 2] < floor) & (v[:, 2] < 0)
                p[hit, 2] = 2 * floor - p[hit, 2]
                v[hit] *= (.62, .62, -self.bounce)
            self.way[key] = np.array(out)
        return self.way[key]

    def put(self, t, at=(0, 0, 0), floor=.012, along=False):
        """t: seconds since they were made. along: the camera looks down the road."""
        if t <= 0 or t > self.life.max():
            for b in self.bits:
                b.set(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)))
            return
        w = self.path(at, floor)
        look = lambda s: w[int(np.clip(s * 96, 0, len(w) - 1))]
        a, b = look(t), look(max(t - self.shutter, 0))
        age = t / self.life
        d = (a - b) / 2
        L = np.linalg.norm(d, axis=1, keepdims=True)
        side = np.array((0, 1., 0)) if along else np.array((1., 0, 0))
        d = np.where(L < P * .5, side * P * .5, d)
        view = np.array((1., 0, 0)) if along else np.array((0, -1., 0))
        q = np.cross(d, view)
        q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6) * P * .5 * self.size
        for i, bits in enumerate(self.bits):
            m = (age < 1) & (np.digitize(age, (.28, .66)) == i)
            bits.set((a + b)[m] / 2, d[m], q[m])


class Debris:
    """Pieces that fly in arcs, turn over and over, pull a trail of smoke behind them, and lie down in the end."""
    def __init__(self, name, pics, seed=1, speed=4.2, up=1.05, spin=9., trail=10, soot='3a3038'):
        r = np.random.default_rng(seed)
        n = len(pics)
        from pixel import slab
        self.o = [slab(f'{name}{i}', s, (0, 0, 0), .02, pixel=P) for i, s in enumerate(pics)]
        for o, s in zip(self.o, pics):                             # they turn around their middle
            from mathutils import Matrix
            o.data.transform(Matrix.Translation((0, 0, -s.h * P / 2)))
        side = np.where(np.arange(n) % 2, 1, -1) * (.25 + .9 * (np.arange(n) + r.random(n)) / n)      # each one its own way
        el = np.clip(r.normal(up, .30, n), .45, 1.45)
        v = speed * (.6 + .5 * r.random(n))
        self.v0 = np.stack([np.sign(side) * np.cos(el) * v * (.5 + abs(side) * .6), (r.random(n) - .7) * .8, np.sin(el) * v], 1)
        self.spin, self.phase, self.rest = spin * (.5 + r.random(n)) * np.sign(side), r.random(n) * 6, r.integers(0, 2, n) * 90
        self.trail, self.r = trail, r.random((n * trail, 3))
        self.smoke = Bits(f'{name}smoke', n * trail * 2, pal(soot)[0].tolist(), 0)
        self.fire = Bits(f'{name}fire', n * trail, (1, .42, .10), 3.)

    def put(self, t, at=(0, 0, 0), floor=.03):
        n = len(self.o)
        if t <= 0:
            for o in self.o:
                o.hide_render = True
            for b in (self.smoke, self.fire):
                b.set(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)))
            return
        at, g = np.array(at, float), 9.8 * .62

        def where(T):
            T = np.maximum(T, 0)[:, None]
            k = (1 - np.exp(-.5 * T)) / .5
            q = at + self.v0 * k
            q[:, 2] -= .5 * g * T[:, 0] ** 2
            return q
        T = np.full(n, t)
        q = where(T)
        land = np.array([next((s for s in np.arange(.05, t, 1 / 48) if where(np.full(n, s))[i, 2] < floor), 99.) for i in range(n)])
        for i, o in enumerate(self.o):
            o.hide_render = False
            down = t > land[i]
            p = where(np.minimum(T, land))[i] if down else q[i]
            after = t - land[i]
            if down:                                               # one small hop, then it stays
                hop = .16 * abs(math.sin(min(after / .26, 1) * math.pi))
                p = p + np.array((self.v0[i, 0] * .22 * min(after, .26), 0, 0))
                p[2] = floor + hop
            o.location = p
            a = self.phase[i] + self.spin[i] * min(t, land[i] + .26)
            o.rotation_euler.y = a if not down or after < .26 else math.radians(self.rest[i])
        k = np.arange(self.trail) / self.trail
        S, F = [], []
        for i in range(n):
            for j in range(self.trail):
                s = t - .035 * (j + 1)
                if s <= .02 or s > min(land[i], .75):
                    continue
                age = t - s
                p = where(np.full(n, s))[i] + (self.r[i * self.trail + j] - .5) * .05 + (0, .01, .16 * age)
                size = P * (.8 + 5.5 * age) * (1 - .6 * k[j])
                if age < .5:
                    S.append((p, size))
                if age < .10 and s < .45:
                    F.append((p, size * .8))
        for b, L in ((self.smoke, S), (self.fire, F)):
            p, z = (np.array([a for a, _ in L]), np.array([c for _, c in L])) if L else (np.zeros((0, 3)), np.zeros(0))
            z = np.maximum(np.round(z / (P / 2)), 1) * P / 2
            b.set(p, np.stack([z, z * 0, z * 0], 1), np.stack([z * 0, z * 0, z], 1))


def flicker(t, k=.22, seed=0.):
    """How bright a fire is now: it jumps about eight times a second, never evenly."""
    q = t * 8 + seed
    i = math.floor(q)
    r = lambda n: math.sin(n * 127.1 + seed * 3.7) * 43758.5453 % 1
    f = q - i
    return 1 + k * (2 * (r(i) * (1 - f) + r(i + 1) * f) - 1) + k * .35 * math.sin(t * 23 + seed)


def flash(t):
    """How bright an explosion lights everything: two pictures of white, then fire that gets weaker."""
    if t < 0:
        return 0.
    return 1.0 if t < 1 / 24 else .85 * math.exp(-(t - 1 / 24) * 5.5) + .15 * math.exp(-t * 1.6)


def bend(a, Z, view, items):
    """Hot air and pressure waves bend what is behind them. items: ('heat', (x, y, z) of the foot, how wide, how high, how strong, second) or ('ring', (x, y, z), how big it is now, how thick, how strong)."""
    import cv2
    h, w = a.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy, add = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for kind, at, *q in items:
        x, y, z = (float(v) for v in view.see(np.array(at, np.float32)))
        m = view.f / z                                          # so many pixels is one metre there
        if kind == 'heat':
            wide, high, k, s = q
            u, v = (X - x) / (wide * m), (y - Y) / (high * m)
            on = np.exp(-(u * 1.5) ** 2) * np.clip(v * 5, 0, 1) * np.clip((1 - v) * 1.6, 0, 1) * (Z > z - .3)
            c = max(round(P * m), 1)                            # it moves in steps of one world pixel
            f = np.sin((y - Y) / (.055 * m) - s * 21) + .6 * np.sin((y - Y) / (.021 * m) - s * 33 + u * 3)
            dx += np.round(on * f * k * 1.5) * c
        else:
            big, thick, k = q
            d = np.hypot(X - x, (Y - y)) / m + 1e-6
            g = np.exp(-((d - big) / thick) ** 2) * (Z > z - .8) * k
            dx -= g * (X - x) / m / d * .11 * m
            dy -= g * (Y - y) / m / d * .11 * m
            add += g * .16 * np.clip((d - big) / thick + .6, 0, 1)
    if not (dx.any() or dy.any()):
        return a
    b = cv2.remap(a, X + dx, Y + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return np.clip(b * (1 + add[..., None]) + 34 * add[..., None], 0, 255).astype(a.dtype)


class Burn:
    """Something that burns: flames in layers, its own light that is never still, embers that rise, and air that shakes above it."""
    def __init__(self, stage, name, wide=26, w=70, h=110, power=70, layers=3, size=1., embers=26, seed=1):
        self.stage, self.name, self.size, self.power = stage, name, size, power
        self.fl = [Flip(f'{name}{i}', flames(w, h, wide - 5 * i, seed=seed + i, tall=1 - .17 * i), True) for i in range(layers)]
        stage.lamp(name, (0, 0, 1), None, .12, 0, (1, .44, .12))
        r = np.random.default_rng(seed)
        self.e, self.n = r.random((embers, 6)), embers
        self.bits = [Bits(f'{name}ember{i}', embers, c, g) for i, (c, g) in enumerate(Sparks.COLORS[1:])]

    def put(self, t, at, k=1.):
        """at: the middle of its foot. k: 0 is out, 1 is burning."""
        x, y, z = at
        for i, f in enumerate(self.fl):                        # the ones in front are smaller and do not move together
            f.hide() if k <= .02 else f.show(t + i * .71, x + (0, -.07, .08)[i % 3] * self.size, y - .035 * i, z, self.size * (.55 + .45 * k), left=i % 2 == 1)
        q, j = flicker(t), .05 * math.sin(t * 17) + .03 * math.sin(t * 29 + 1)
        o = self.stage.lamps[self.name][0]
        o.location, o.data.energy = (x + j, y - .30, z + (.42 + .10 * (q - 1)) * self.size), self.power * k * q      # it moves a little, so even the shadows on the wall move
        e = self.e
        life = 1.0 + 1.1 * e[:, 0]
        s = (t + e[:, 1] * 9) % life / life
        p = np.stack([x + (e[:, 2] - .5) * .36 * self.size + .10 * np.sin(s * 7 + e[:, 3] * 7) * s + .06 * s, y - .12 + .1 * e[:, 4], z + .25 * self.size + s * (1.0 + 1.1 * e[:, 5]) * self.size], 1)
        for i, b in enumerate(self.bits):
            m = (k > .1) & ((s > .55) == i) & (s < .93)
            c = P * .5
            b.set(p[m], np.repeat([[c, 0, 0]], m.sum(), 0), np.repeat([[.25 * c, 0, c * 1.5]], m.sum(), 0))
        if k > .1:
            self.stage.bent.append(('heat', (x, y, z + .45 * self.size), .30 * self.size, 1.25 * self.size, k, t))


class Boom:
    """An explosion: flash, ring of air, fire that turns into smoke, dust along the ground, sparks that bounce, pieces with trails, light on everything, a burnt spot."""
    def __init__(self, stage, name, R=62, power=900, pieces=(), sparks=90, seed=3, size=1.):
        w = int(R * 4.4)
        self.stage, self.name, self.R, self.power, self.size = stage, name, R * P * size, power, size
        self.fire = Flip(f'{name}ball', blast(w, int(R * 5.2), R, seed))
        self.dust = Flip(f'{name}dust', blast(int(R * 7.5), int(R * 1.2), int(R * .8), seed + 1, 1.5, True, 'dust', 0., .20, 30, .17))
        self.sparks = Sparks(f'{name}spark', sparks, seed, speed=6.4 * (R / 62) ** .5 * size)
        self.fast = Sparks(f'{name}fast', 34, seed + 5, speed=11 * (R / 62) ** .5 * size, up=.9, life=.5, drag=3.4, shutter=1 / 20, size=1.6)
        self.bits = Debris(f'{name}bit', list(pieces), seed) if pieces else None
        stage.lamp(name, (0, 0, 1), None, .35, 0, (1, .62, .28))
        r, W = np.random.default_rng(seed), int(R * 2.9)
        self.spots = []
        for i in range(5):                                      # the burnt spot, from glowing to cold
            s = Skin(W, W // 2, seed)
            d = np.hypot((s.x - W / 2) / (W / 2), (s.y - W / 4) / (W / 4))
            n = s.blotch(9, seed) * .5 + s.blotch(4, seed + 1) * .3
            s.a = d + n * .75 < 1.0 - BAYER[s.y % 4, s.x % 4] * .12
            s.tone(np.clip(d * .8 + n * .3 - .1, 0, 1), pal('0c0a0e', '16121a', '241c26', '342a34'), .6)
            hot = np.clip(1.15 - d * 1.5 + n * .6 - i * .28, 0, 1)
            j = np.clip((hot * 7).astype(int), 0, 6)
            m = (hot > .25) & (s.blotch(3, seed + 2) > .52)
            s.c[m], s.glow, s.up[:] = HEAT[j][m], np.where(m, .4 + 1.6 * hot, 0.), 1
            me = sheet(f'{name}burnt{i}', s)
            me.rotation_euler.x = -math.pi / 2
            self.spots.append(me)

    def put(self, t, at, floor=.012, scorch=True):
        """t: seconds since it went off."""
        x, y, z = at
        g = self.fire.show(t, x, y, z, self.size)
        self.dust.show(t - 1 / 24, x, y + .16, floor, self.size)
        self.sparks.put(t - 1 / 48, (x, y - .1, z + .15), floor), self.fast.put(t - 1 / 48, (x, y - .1, z + .2), floor)
        if self.bits:
            self.bits.put(t, (x, y - .15, z + .1), floor)
        for i, o in enumerate(self.spots):
            o.hide_render = not (scorch and t > .06 and i == min(int(t / .75), 4))
            o.location = (x, y + self.R * .72, floor + .003)
        o = self.stage.lamps[self.name][0]
        k = max(flash(t), .9 * g * (t > .04)) * (flicker(t, .15) if t > .1 else 1) if t >= 0 else 0
        o.location, o.data.energy = (x, y - .9 * self.R - .35, z + self.R * (.9 + .7 * min(max(t, 0), 1))), self.power * k
        o.data.color = (1, .90, .70) if t < .07 else (1, .56, .22) if t < .5 else (1, .36, .12)
        if 0 <= t < .42:
            self.stage.bent.append(('ring', (x, y, z + .3), .25 + 9.5 * t * (1 - .7 * t), .16 + .5 * t, 1 - t / .42))
        if t > .15 and g > .05:
            self.stage.bent.append(('heat', (x, y, z + self.R * .8), self.R * .9, self.R * 2.4, min(g * 2, 1), t))
        if 0 <= t < 2 / 24:
            self.stage.burst = max(self.stage.burst, .60 if t < 1 / 24 else .25)

    @staticmethod
    def kick(t, k=.055):
        """How hard the camera is shaken: the push of air gets to it a moment later."""
        t -= .04
        return 0. if t < 0 else k * math.exp(-t * 5.5)


# ---------- fireworks ----------
LETTER = {'S': '01110 10001 10000 01110 00001 10001 01110', 'T': '11111 00100 00100 00100 00100 00100 00100', 'A': '01110 10001 10001 11111 10001 10001 10001', 'Y': '10001 10001 01010 00100 00100 00100 00100',
          'H': '10001 10001 10001 11111 10001 10001 10001', 'E': '11111 10000 10000 11110 10000 10000 11111', 'L': '10000 10000 10000 10000 10000 10000 11111', 'P': '11110 10001 10001 11110 10000 10000 10000',
          'O': '01110 10001 10001 10001 10001 10001 01110', 'N': '10001 11001 10101 10011 10001 10001 10001', 'I': '111 010 010 010 010 010 111', '!': '1 1 1 1 1 0 1', ' ': '000 000 000 000 000 000 000'}


def glowing(name, n, color, glow):
    """Sparks that only shine. A lamp in front of them would turn their color white."""
    b = Bits(name, n, color, glow)
    b.o.active_material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0, 0, 0, 1)
    b.o.active_material.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
    return b


class Rocket:
    """One firework. It climbs with a tail, opens into a ball of long sparks, hangs for a moment and falls apart. color: (r, g, b)."""
    def __init__(self, name, color, n=130, R=2.1, seed=1, climb=.42, life=1.25, ring=False):
        r = np.random.default_rng(seed)
        a, up = r.random(n) * 2 * math.pi, r.uniform(-1, 1, n)
        c = np.sqrt(1 - up ** 2)
        if ring:
            self.v = np.stack([np.cos(a), .25 * np.sin(a), np.sin(a)], 1) * R * r.uniform(.94, 1.04, (n, 1))
        else:
            self.v = np.stack([np.cos(a) * c, np.sin(a) * c * .5, up], 1) * R * (.55 + .5 * r.random((n, 1)) ** .5)
        self.born, self.climb, self.life = r.random(n), climb, life * (.62 + .38 * r.random(n))
        dark = tuple(x * .34 for x in color)
        self.hot, self.main, self.last = glowing(name + 'h', n, (1, .80, .50), 1.9), glowing(name + 'm', n, color, 1.2), glowing(name + 'l', n, dark, 1.2)
        self.tail = glowing(name + 't', 26, (1, .56, .20), 2.2)

    def where(self, u):
        return self.v * (1 - np.exp(-4.2 * u))[:, None] + np.array((0, 0, -1.))[None] * (.62 * u ** 2)[:, None]

    def put(self, t, x, y, z, ground=2.):
        """t: seconds since it was lit. It opens at (x, z)."""
        none = np.zeros((0, 3))
        at, h = np.array((x, y, z)), step_(t)
        if 0 < t < self.climb + .10:
            k = np.clip(h / self.climb - .035 * np.arange(26), 0, 1)
            e = 1 - (1 - k) ** 1.9
            p = np.stack([x + .10 * np.sin(k * 9), np.full(26, y), ground + (z - ground) * e], 1)
            w = (.060 * (1 - np.arange(26) / 28) * (k > 0) * (k < 1))[:, None]
            self.tail.set(p, w * (1, 0, 0), w * (0, 0, 1.6))
        else:
            self.tail.set(none, none, none)
        u = h - self.climb
        if u <= 0 or u > self.life.max():
            for b in (self.hot, self.main, self.last):
                b.set(none, none, none)
            return 0.
        ages = np.full(len(self.v), u)
        a, b = self.where(ages), self.where(np.maximum(ages - (.10 if u < .5 else .05), 0))
        d = (a - b) / 2
        L = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
        d = d / L * np.maximum(L, .030)
        q = np.cross(d, (0, -1., 0))
        q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6) * .030
        age = u / self.life
        on = (age < 1) & ((age < .55) | (np.floor(self.born * 40 + t * 12) % 3 > 0))      # at the end they flicker
        for bits, lo, hi in ((self.hot, -1, .16), (self.main, .16, .66), (self.last, .66, 1)):
            m = on & (age > lo) & (age <= hi)
            bits.set((a + b)[m] / 2 + at, d[m], q[m])
        return max(0., 1 - u / .8) ** 1.5


class SkyWord:
    """A word made of fireworks. Each letter bursts from its middle, burns for a moment, and then the sparks let go and fall."""
    def __init__(self, name, word, color=(1, .56, .10), pitch=.40, seed=4):
        r, dots, mid, x = np.random.default_rng(seed), [], [], 0
        for ch in word:
            rows = LETTER[ch].split()
            w = len(rows[0])
            for j, row in enumerate(rows):
                for i, on in enumerate(row):
                    if on == '1':
                        dots += [(x + i + a, 6 - j + b) for a, b in ((-.21, .21), (.24, -.19))]
                        mid += [(x + (w - 1) / 2, 3)] * 2
            x += w + 1
        self.wide = (x - 2) * pitch
        self.to = (np.array(dots) - ((x - 2) / 2, 3)) * pitch
        self.frm = (np.array(mid) - ((x - 2) / 2, 3)) * pitch
        n = len(dots)
        self.r, self.late, self.size, self.drift = r.random(n), .20 * (self.frm[:, 0] / self.wide + .5) , pitch * r.uniform(.20, .30, n), r.normal(0, .5, (n, 2))
        self.hot, self.main, self.last = glowing(name + 'h', n, (1, .80, .40), 1.8), glowing(name + 'm', n, color, 1.05), glowing(name + 'l', n, (color[0] * .6, color[1] * .24, color[2] * .1), 1.3)

    def put(self, t, x, y, z, off=9.):
        """t: seconds since the first letter opened. off: when they let go."""
        t = step_(t)
        if t < 0:
            for b in (self.hot, self.main, self.last):
                b.set(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)))
            return 0.
        u = t - self.late
        k = 1 - np.exp(-9 * np.maximum(u, 0))
        p = self.frm + (self.to - self.frm) * k[:, None]
        f = np.maximum(t - off - .30 * self.r, 0)
        p = p + self.drift * f[:, None] * (.5, .3) - np.stack([f * 0, 1.9 * f ** 2], 1)
        blink = np.random.default_rng(int(t * 12) + 5).random(len(p))
        size = self.size * (.78 + .5 * blink) * np.clip(1.15 - f * 1.1, 0, 1) * (u > 0)
        P3 = np.stack([p[:, 0] + x, np.full(len(p), y), p[:, 1] + z], 1)
        w = size[:, None]
        for bits, m in ((self.hot, (u < .22) | (blink > .86) & (f <= 0)), (self.main, (u >= .22) & ~((blink > .86) & (f <= 0)) & (f < .28)), (self.last, (f >= .28) & (f < 1.05))):
            m = m & (size > 0)
            bits.set(P3[m], (w * (1, 0, 0))[m], (w * (0, 0, 1))[m])
        return float(np.clip(t / .12, 0, 1) * np.clip(1 - (t - off) / .5, 0, 1))


def step_(t):
    """Fireworks move twelve times a second, like everybody else."""
    return math.floor(t * 12 + 1e-6) / 12
