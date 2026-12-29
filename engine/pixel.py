"""People: 3D, few flat faces, skins made of square pixels. The world: flat pixel pictures with real thickness.
Every pixel is the same size everywhere (TX), and each one is a tiny tile that catches the light."""
import math
import os
import time
import zlib
import bpy
import numpy as np
from numba import njit

TX = .005                                                   # one pixel is 5 mm
STAMP = {}                                                  # what every thing that can change looks like now (between.py)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32



NUMBER = {}                                                 # every thing keeps its number, also when new things come into the room


def numbered(s):
    return [(NUMBER.setdefault(o.name, len(NUMBER) + 1), o) for o in s.objects]


def stamp(name, q):
    STAMP[name] = q if np.isscalar(q) else zlib.crc32(np.ascontiguousarray(q).tobytes())


# ---------- pixels ----------
def pal(*hexes):
    return np.array([[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] for h in hexes])


SKIN = {'warm': pal('5a2a2b', '8a4537', 'b56a4a', 'd8936a', 'eeb68a', 'fbd3a9'),
        'deep': pal('2f1620', '53292a', '7a4031', 'a05b3e', 'c17a50', 'dc9c6d'),
        'fair': pal('74383a', 'a85c4e', 'cf8468', 'e6a684', 'f1bf9d', 'f9d4b6')}


class Skin:
    """A picture for one part: color, height of each tile, roughness and glow."""
    def __init__(self, w, h, seed=0):
        self.w, self.h, self.r = max(int(w), 1), max(int(h), 1), np.random.default_rng(seed)
        self.c = np.zeros((self.h, self.w, 3))
        self.up = self.r.random((self.h, self.w)) * .5
        self.rough = np.full((self.h, self.w), .7) + (self.r.random((self.h, self.w)) - .5) * .25
        self.glow = np.zeros((self.h, self.w))
        self.a = np.ones((self.h, self.w), bool)
        self.n = None                                          # which way each pixel faces, for flat pictures of round things

    def __getattr__(self, k):
        if k not in ('x', 'y') or 'h' not in self.__dict__:
            raise AttributeError(k)
        self.y, self.x = np.mgrid[0:self.h, 0:self.w]        # y counts down from the top. Made when somebody asks for it: a finished picture does not need it
        return self.__dict__[k]

    def small(self):
        """A finished picture, a third as big in memory."""
        for k in ('x', 'y'):
            self.__dict__.pop(k, None)
        for k in ('c', 'up', 'rough', 'glow', 'n'):
            v = getattr(self, k)
            if v is not None and v.dtype != np.float32:
                setattr(self, k, v.astype(np.float32))
        return self

    def tone(self, v, colors, dither=.75, where=None):
        n = len(colors)
        b = BAYER[self.y % 4, self.x % 4]
        i = np.clip(np.floor(np.broadcast_to(v, self.c.shape[:2]) * (n - 1) + .5 + (b - .5) * dither), 0, n - 1).astype(int)
        w = np.ones(self.c.shape[:2], bool) if where is None else where
        self.c[w] = colors[i][w]
        return self

    def blotch(self, size=5, seed=1):                          # soft patches, in steps
        r = np.random.default_rng(seed)
        g = r.random((self.h // size + 3, self.w // size + 3))
        fy, fx = self.y / size, self.x / size
        y, x = fy.astype(int), fx.astype(int)
        u, v = fx - x, fy - y
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        return (g[y, x] * (1 - u) + g[y, x + 1] * u) * (1 - v) + (g[y + 1, x] * (1 - u) + g[y + 1, x + 1] * u) * v

    def put(self, x, y, rows, key, flip=False):                 # a small drawing, letter by letter
        for j, row in enumerate(rows):
            for i, ch in enumerate(row[::-1] if flip else row):
                yy, xx = int(y) + j, int(x) + i
                if ch in key and 0 <= yy < self.h and 0 <= xx < self.w:
                    k = key[ch]
                    self.c[yy, xx] = k[:3]
                    self.rough[yy, xx], self.up[yy, xx] = (.18, .5) if len(k) > 3 else (.6, .3)
                    self.glow[yy, xx] = k[3] if len(k) > 3 else 0

    def line(self, where, color, up=0., rough=.7):
        self.c[where], self.up[where], self.rough[where] = color, up, rough


def patient(f, *a):
    """Reads or saves a file that another program may be using this very moment. Linux doesn't mind, Windows says no. Then we wait a little and try again."""
    for i in range(20):
        try:
            return f(*a)
        except PermissionError:
            time.sleep(.02 * (i + 1))
    return f(*a)


def settle(a, b):
    """The finished file gets its real name in one step, so nobody can ever read half a file."""
    patient(os.replace, a, b)


def image(name, a, data=False):
    h, w = a.shape[:2]
    m = bpy.data.images.get(name)
    if m:
        stamp(name, a)
    if m and tuple(m.size) != (w, h):
        bpy.data.images.remove(m)
        m = None
    m = m or bpy.data.images.new(name, w, h, alpha=False, float_buffer=False)
    m.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    q = np.ones((h, w, 4), np.float32)
    q[..., :3] = a if a.ndim == 3 else a[..., None]
    m.pixels.foreach_set(q[::-1].ravel())
    m.update()
    m.pack()
    return m


def deep(c, k=1.7):
    """The same color, stronger. A lamp painted almost white would burn out to plain white."""
    c = np.asarray(c, float)
    m = np.maximum(c.max(-1, keepdims=True), 1e-6)
    return m * (c / m) ** k


def material(name, s, sss=0., tile=.0011, metal=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t, L = m.node_tree, m.node_tree.links
    b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')

    def tex(a, tag, data):
        n = t.nodes.new('ShaderNodeTexImage')
        n.image, n.interpolation, n.extension = image(f'{name}_{tag}', a, data), 'Closest', 'EXTEND'
        n.name = tag
        return n
    hot = s.glow > 1.05
    if hot.any():
        s.c[hot] = deep(s.c[hot])
    c = tex(s.c, 'color', False)
    fire = s.glow < 0                                          # below 0: it makes its own light and no lamp changes it. Kept as .3 to 1 for 0 to 3, everything else in this picture glows less than .28
    if fire.any():
        m['fire'] = True
    x = tex(np.dstack([s.up, np.clip(s.rough, 0, 1), np.where(fire, .3 + .7 * np.minimum(-s.glow / 3, 1), np.minimum(s.glow, .27) if fire.any() else np.where(hot, np.minimum(1 + (s.glow - 1) * .55, 3.4), s.glow))]), 'more', True)
    sp = t.nodes.new('ShaderNodeSeparateColor')
    L.new(x.outputs[0], sp.inputs[0])
    L.new(c.outputs[0], b.inputs['Base Color'])
    L.new(sp.outputs[1], b.inputs['Roughness'])
    L.new(c.outputs[0], b.inputs['Emission Color'])
    if fire.any():
        a = t.nodes.new('ShaderNodeMath')
        a.operation, a.inputs[1].default_value = 'MULTIPLY', 2.4
        L.new(sp.outputs[2], a.inputs[0])
        L.new(a.outputs[0], b.inputs['Emission Strength'])
    else:
        L.new(sp.outputs[2], b.inputs['Emission Strength'])
    u = t.nodes.new('ShaderNodeBump')
    u.inputs['Distance'].default_value, u.inputs['Strength'].default_value = tile, .55
    L.new(sp.outputs[0], u.inputs['Height'])
    L.new(u.outputs[0], b.inputs['Normal'])
    if s.n is not None:
        q, k = tex(s.n, 'faces', True), t.nodes.new('ShaderNodeNormalMap')
        L.new(q.outputs[0], k.inputs['Color'])
        L.new(k.outputs[0], u.inputs['Normal'])
    b.inputs['Metallic'].default_value = metal
    if sss:
        b.inputs['Subsurface Weight'].default_value, b.inputs['Subsurface Scale'].default_value = sss, .02
        b.inputs['Subsurface Radius'].default_value = (1, .35, .18)
    return m


# ---------- shapes ----------
def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


class Part:
    """Rings of points joined up. The skin is unrolled so that its pixels stay square."""
    def __init__(self, name, rings, paint, closed=True, ends=(True, True), uv=None, **mat):
        self.name, r = name, np.asarray(rings, float)
        R, C = r.shape[:2]
        q = np.concatenate([r, r[:, :1]], 1) if closed else r
        if uv is None:
            u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=1), axis=2).max(0))])
            v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=2).max(1))])
            U, V = np.meshgrid(u, v)
        else:
            U, V = uv
        W, H = max(1, round(U.max() / TX)), max(1, round(V.max() / TX))
        s = paint(W, H)
        self.skin = s
        f, w = [], []
        n = C if closed else C - 1
        for i in range(R - 1):
            for j in range(n):
                k = (j + 1) % C
                a, b, c, d = i * C + j, i * C + k, (i + 1) * C + k, (i + 1) * C + j
                ta, tb, tc, td = (i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)
                if (i + j) % 2:
                    f += [(a, d, c), (a, c, b)]
                    w += [(ta, td, tc), (ta, tc, tb)]
                else:
                    f += [(a, d, b), (d, c, b)]
                    w += [(ta, td, tb), (td, tc, tb)]
        for e, on in zip((0, R - 1), ends):
            if on and closed:
                ring = [e * C + j for j in range(C)]
                f.append(tuple(ring) if e == 0 else tuple(ring[::-1]))
                t = [(e, j) for j in range(C)]
                w.append(tuple(t) if e == 0 else tuple(t[::-1]))
        me = bpy.data.meshes.new(name)
        me.from_pydata(r.reshape(-1, 3).tolist(), [], f)
        L = me.uv_layers.new().data
        L.foreach_set('uv', np.array([(min(U[i, j] / TX / s.w, 1), 1 - min(V[i, j] / TX / s.h, 1)) for t in w for i, j in t]).ravel())
        me.materials.append(material(name, s, **mat))
        self.o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.o)

    def move(self, rings):
        q = np.asarray(rings, float)
        stamp(self.o.name, q)
        self.o.data.vertices.foreach_set('co', q.ravel())
        self.o.data.update()


def frames(p):
    """A steady frame at each point of a path: along, side, up."""
    p = np.asarray(p, float)
    t = unit(np.gradient(p, axis=0))
    s = [unit(np.cross(t[0], (0, 0, 1) if abs(t[0][2]) < .9 else (0, 1, 0)))]
    for i in range(1, len(p)):
        s.append(unit(s[-1] - t[i] * np.dot(s[-1], t[i])))
    s = np.array(s)
    return t, s, np.cross(s, t)


def tube(p, r, n=7, turn=0., side=None):
    """r: one number, or (across, up), for each point."""
    t, s, u = frames(p)
    if side is not None:
        s = unit(np.asarray(side, float) - t * (t @ np.asarray(side, float))[:, None])
        u = np.cross(s, t)
    r = np.array([(x, x) if np.isscalar(x) else x for x in r])
    a = np.arange(n) / n * 2 * math.pi + turn
    return np.asarray(p)[:, None] + s[:, None] * (np.cos(a) * r[:, :1])[..., None] + u[:, None] * (np.sin(a) * r[:, 1:])[..., None]


def turn_m(axis, deg):
    a, (x, y, z) = math.radians(deg), unit(axis)
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


# ---------- the flat world ----------
def slab(name, s, at=(0, 0, 0), thick=.02, turn=0., pixel=TX, sss=0., tile=.0011, left=None):
    """A flat pixel picture with real thickness, cut out along its pixels. at: middle of its foot. Faces -y."""
    H, W = s.a.shape
    v, f, uv = [], [], []

    def quad(ps, i, j, i2=None):
        k = len(v)
        v.extend(ps)
        f.append((k, k + 1, k + 2, k + 3))
        y = 1 - (j + .5) / H
        if i2 is None:
            uv.extend([((i + .5) / W, y)] * 4)
        else:
            uv.extend([(i / W, 1 - (j + 1) / H), (i2 / W, 1 - (j + 1) / H), (i2 / W, 1 - j / H), (i / W, 1 - j / H)])
    me = bpy.data.meshes.new(name)
    name = me.name                                        # two slabs with one name would otherwise share one picture
    A = np.pad(s.a, 1)
    X = lambda i: (i - (W / 2 if left is None else left)) * pixel          # left: which column stands on the spot
    Z = lambda j: (H - j) * pixel
    b, r = thick, 2 if getattr(s, 'rim', False) else 0        # the line of light is on the front. The thin side has the colors behind it, or a card turned sideways glows like a stick
    for j in range(H):
        d = np.flatnonzero(np.diff(A[j + 1].astype(int)))
        for i, i2 in zip(d[::2], d[1::2]):
            quad([(X(i), 0, Z(j + 1)), (X(i2), 0, Z(j + 1)), (X(i2), 0, Z(j)), (X(i), 0, Z(j))], i, j, i2)
            quad([(X(i2), b, Z(j + 1)), (X(i), b, Z(j + 1)), (X(i), b, Z(j)), (X(i2), b, Z(j))], i, j, i2)
            quad([(X(i), b, Z(j + 1)), (X(i), 0, Z(j + 1)), (X(i), 0, Z(j)), (X(i), b, Z(j))], min(i + r, i2 - 1), j)
            quad([(X(i2), 0, Z(j + 1)), (X(i2), b, Z(j + 1)), (X(i2), b, Z(j)), (X(i2), 0, Z(j))], max(i2 - 1 - r, i), j)
        for side in (0, 1):                                  # tops and undersides
            row = A[j + 1] & ~A[j + 2 * side]
            d = np.flatnonzero(np.diff(row.astype(int)))
            for i, i2 in zip(d[::2], d[1::2]):
                z = Z(j + side)
                q = [(X(i), 0, z), (X(i2), 0, z), (X(i2), b, z), (X(i), b, z)]
                k = len(v)
                v.extend(q if side == 0 else q[::-1])
                f.append((k, k + 1, k + 2, k + 3))
                y = 1 - (j + .5) / H
                e = [(i / W, y), (i2 / W, y), (i2 / W, y), (i / W, y)]
                uv.extend(e if side == 0 else e[::-1])
    me.from_pydata(v, [], f)
    me.uv_layers.new().data.foreach_set('uv', np.array(uv).ravel())
    me.materials.append(material(name, s, sss=sss, tile=tile))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = at, (0, 0, math.radians(turn))
    return o


def bloom(a, power=.35, over=.72):
    """Bright things spill a little light onto what is next to them. a: 0 to 1, height x width x 3."""
    import cv2
    a = np.ascontiguousarray(a, np.float32)
    h, w = a.shape[:2]
    hot, k, up = _hot(a, over), w / 1080, None
    for size, much, n in ((60, .2, 15), (20, .3, 6), (6, .5, 2)):    # a wide soft glow looks the same worked out on a small copy
        small = (max(w // n, 1), max(h // n, 1))
        q = cv2.GaussianBlur(hot if n == 2 else cv2.resize(hot, small, interpolation=cv2.INTER_AREA), (0, 0), max(size * k / n, .5)) * (much * power * 2)
        up = q if up is None else q + cv2.resize(up, q.shape[1::-1], interpolation=cv2.INTER_CUBIC)
    return _add(a, cv2.resize(up, (w, h), interpolation=cv2.INTER_LINEAR))


@njit(cache=True, fastmath=True)
def _hot(a, over):
    """What is brighter than `over`, at half size."""
    h, w = a.shape[0] // 2, a.shape[1] // 2
    out = np.zeros((h, w, 3), np.float32)
    for y in range(h):
        for x in range(w):
            for j in range(2 * y, 2 * y + 2):
                for i in range(2 * x, 2 * x + 2):
                    b, g, r = a[j, i, 0], a[j, i, 1], a[j, i, 2]
                    k = min(max(max(b, g, r) - over, 0), 1) / (1 - over) / 4
                    out[y, x, 0] += k * b
                    out[y, x, 1] += k * g
                    out[y, x, 2] += k * r
    return out


@njit(cache=True, fastmath=True)
def _add(a, b):
    out = np.empty(a.shape, np.float32)
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            for q in range(3):
                out[y, x, q] = min(max(a[y, x, q] + b[y, x, q], 0), 1)
    return out


def grade(a, dark, middle, light, k=.2, rich=.15):
    """Every place has its own colors: shadows lean to `dark`, lamps to `light`. a: 0 to 1, blue green red. rich: more color in the middle tones."""
    n = np.linspace(0, 1, 256)
    c = np.stack([np.interp(n, (0, .5, 1), q) for q in pal(dark, middle, light).T[::-1]], 1)
    c = np.clip(c * (n / np.maximum(c @ np.array([.0722, .7152, .2126]), 1e-3))[:, None], 0, 1.2).astype(np.float32)
    return _grade(a.astype(np.float32), c, k, rich)


@njit(cache=True, fastmath=True)
def _grade(a, c, k, rich):
    out = np.empty(a.shape, np.float32)
    for i in range(a.shape[0]):
        for j in range(a.shape[1]):
            b, g, r = a[i, j]
            y = b * .0722 + g * .7152 + r * .2126
            t = c[int(min(max(y * 255, 0), 255))]
            h = k * (1 - .7 * min(max((r - b) * 4, 0), 1))        # skin and yellow cloth stay what they are
            m = 1 + rich * 4 * y * (1 - y)
            for q in range(3):
                out[i, j, q] = min(max(y + (a[i, j, q] * (1 - h) + t[q] * h - y) * m, 0), 1)
    return out
