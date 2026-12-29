"""The light of one place. Blender works it out at half size with a few rounds, Intel's cleaner (the copy inside Blender) takes the grain out,
and it is laid on the full-size surfaces of surface.py. Between two drawn lights the light follows whatever moves."""
import ctypes
import glob
import os
import struct
import tempfile

import bpy
import cv2
import numpy as np
from numba import njit

import surface
from surface import FAST, share

F = np.float32
TIMES = 3                                                      # the light is drawn this many times smaller than the picture
TOUCH, REACH = .75, .16                                        # how dark it gets where things touch, and how far that reaches, in metres


# ---------- the cleaner ----------
def _cleaner():
    here = os.path.dirname(bpy.utils.resource_path('LOCAL'))      # the folder of Blender itself
    found = [q for q in glob.glob(f'{here}/**/*OpenImageDenoise*', recursive=True) if '_core' not in q and '_device' not in q]
    if not found:
        raise RuntimeError('The light cleaner that comes with Blender is missing. Run INSTALL again.')
    if hasattr(os, 'add_dll_directory'):
        os.add_dll_directory(os.path.dirname(found[0]))
    o, V, Z, C, I, B = ctypes.CDLL(sorted(found)[0]), ctypes.c_void_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.c_int, ctypes.c_bool
    for n, r, a in (('NewDevice', V, [I]), ('CommitDevice', None, [V]), ('SetDeviceInt', None, [V, C, I]), ('SetDeviceBool', None, [V, C, B]), ('NewFilter', V, [V, C]), ('SetSharedFilterImage', None, [V, C, V, I, Z, Z, Z, Z, Z]),
                    ('SetFilterBool', None, [V, C, B]), ('SetFilterInt', None, [V, C, I]), ('CommitFilter', None, [V]), ('ExecuteFilter', None, [V]), ('ReleaseFilter', None, [V]), ('GetDeviceError', I, [V, ctypes.POINTER(C)])):
        f = getattr(o, 'oidn' + n)
        f.restype, f.argtypes = r, a
    d = o.oidnNewDevice(1)
    o.oidnSetDeviceInt(d, b'numThreads', int(os.environ.get('THREADS', 0)))
    o.oidnSetDeviceBool(d, b'setAffinity', False)
    o.oidnCommitDevice(d)
    return o, d


O = D = None


def clean(color, albedo, normal, best=False):
    """Takes the grain out of light. albedo and normal come from surface.py and have none."""
    global O, D
    if O is None:
        O, D = _cleaner()
    f, out, (h, w) = O.oidnNewFilter(D, b'RT'), np.empty(color.shape, F), color.shape[:2]
    a = [np.ascontiguousarray(q, F) for q in (color, albedo, normal)] + [out]
    for n, q in zip((b'color', b'albedo', b'normal', b'output'), a):
        O.oidnSetSharedFilterImage(f, n, q.ctypes.data, 3, w, h, 0, 0, 0)
    O.oidnSetFilterBool(f, b'hdr', True)
    O.oidnSetFilterBool(f, b'cleanAux', True)
    O.oidnSetFilterInt(f, b'quality', 6 if best else 5)
    O.oidnCommitFilter(f)
    O.oidnExecuteFilter(f)
    m = ctypes.c_char_p()
    e = O.oidnGetDeviceError(D, ctypes.byref(m))
    O.oidnReleaseFilter(f)
    if e:
        raise RuntimeError(m.value.decode())
    return out


# ---------- the drawing ----------
def layers(path):
    """An uncompressed picture file with many layers, straight into numpy: {name: height x width}."""
    b = np.fromfile(path, np.uint8)
    q, i, ch = b[:200000].tobytes(), 8, []
    while q[i]:
        e = q.index(b'\0', i)
        n, i = q[i:e], q.index(b'\0', e + 1) + 1
        k = struct.unpack('<i', q[i:i + 4])[0]
        v, i = q[i + 4:i + 4 + k], i + 4 + k
        if n == b'channels':
            j = 0
            while v[j]:
                e = v.index(b'\0', j)
                ch.append((v[j:e].decode(), struct.unpack('<i', v[e + 1:e + 5])[0]))
                j = e + 17
        if n == b'dataWindow':
            x0, y0, x1, y1 = struct.unpack('<4i', v)
    w, h, size, kind = x1 - x0 + 1, y1 - y0 + 1, {0: 4, 1: 2, 2: 4}, {0: np.uint32, 1: np.float16, 2: F}
    row = sum(size[t] * w for _, t in ch)
    a, out, o = b[i + 1 + 8 * h:][:h * (row + 8)].reshape(h, row + 8)[:, 8:], {}, 0
    for n, t in ch:
        out[n], o = np.ascontiguousarray(a[:, o:o + size[t] * w]).view(kind[t]).astype(F), o + size[t] * w
    return out


class Lamp:
    """Lets Blender work out the light, and nothing but the light."""
    def __init__(self, s):
        self.s, self.path = s, f'{"/dev/shm" if os.name != "nt" and os.path.isdir("/dev/shm") else tempfile.gettempdir()}/light_{os.getpid()}.exr'
        v, m, c = s.view_layers[0], s.render.image_settings, s.cycles
        v.use_pass_diffuse_color = v.use_pass_glossy_color = v.use_pass_emit = True
        m.media_type, m.file_format, m.exr_codec, m.color_depth, m.use_exr_interleave = 'MULTI_LAYER_IMAGE', 'OPEN_EXR_MULTILAYER', 'NONE', '16', True
        c.use_denoising, c.pixel_filter_type, c.filter_width = False, 'BOX', 1.
        self.rounds = c.samples

    def draw(self, more=1):
        """The light on everything (the color of the things taken out of it), and how shiny each spot is."""
        c, d = self.s.cycles, self.s.camera.data.dof
        c.samples, c.seed, on, d.use_dof = self.rounds * more, c.seed + 1, d.use_dof, False      # blur is added at the end (focus)
        r = self.s.render
        size, r.filepath = (r.resolution_x, r.resolution_y), self.path
        r.resolution_x, r.resolution_y = size[0] // TIMES, size[1] // TIMES
        bpy.ops.render.render(write_still=True)
        (r.resolution_x, r.resolution_y), d.use_dof = size, on
        q = layers(self.path)
        os.remove(self.path)
        a, e, g, k = (np.dstack([next(v for n, v in q.items() if n.endswith(f'{t}.{x}')) for x in 'RGB']) for t in ('Combined', 'Emission', 'Glossy Color', 'Diffuse Color'))
        return np.clip((a - e) / np.maximum(g + k, .02), 0, 50), g.mean(2)


# ---------- laying it on ----------
@njit(**FAST)
def small_(C, N, B, K, n, c, d, m, b, k, p, top, end):
    """What the light sees in each of its own, larger pixels: color, direction, distance, thing, and how much of the pixel is that thing."""
    h, w = k.shape
    for y in range(top, end):
        for x in range(w):
            Y, X, j = y * n + n // 2, x * n + n // 2, 0
            i = k[y, x] = K[Y, X]
            for v in range(y * n, y * n + n):
                for u in range(x * n, x * n + n):
                    same = K[v, u] == i and N[v, u, 0] * N[Y, X, 0] + N[v, u, 1] * N[Y, X, 1] + N[v, u, 2] * N[Y, X, 2] > .9
                    j += same
                    for q in range(3):
                        c[y, x, q] += C[v, u, q]
                        m[y, x, q] += N[v, u, q]
                        if same:
                            d[y, x, q] += N[v, u, q]
            for q in range(3):
                c[y, x, q] /= n * n
                m[y, x, q] /= n * n
                d[y, x, q] /= max(j, 1)
            b[y, x], p[y, x] = B[Y, X], j / (n * n)


def small(C, N, B, K, n):
    h, w = K.shape[0] // n, K.shape[1] // n
    c, d, m = (np.zeros((h, w, 3), F) for _ in range(3))
    b, k, p = np.zeros((h, w), F), np.zeros((h, w), np.int32), np.zeros((h, w), F)
    share(small_, h, C, N, B, K, n, c, d, m, b, k, p)
    return c, d, b, k, p, m


@njit(**FAST)
def follow(Lo, do, bo, ko, po, fo, d, b, k, f, move, near):
    """The older light Lo on what the light sees now. move: for each thing, from this camera to the older one. Gives the light and how sure it is (0 to 1)."""
    h, w = k.shape
    out, sure, at, way = np.zeros((h, w, Lo.shape[2]), np.float32), np.zeros((h, w), np.float32), np.zeros(3, np.float32), np.zeros(3, np.float32)
    for y in range(h):
        for x in range(w):
            i = k[y, x]
            if i == 0 or b[y, x] <= 0:
                continue
            z = 1 / b[y, x]
            px, py, pz, M = (x + .5 - w * .5) / f * z, -(y + .5 - h * .5) / f * z, -z, move[i]
            if M[3, 3] == 0:
                continue
            for r in range(3):
                at[r] = M[r, 0] * px + M[r, 1] * py + M[r, 2] * pz + M[r, 3]
                way[r] = M[r, 0] * d[y, x, 0] + M[r, 1] * d[y, x, 1] + M[r, 2] * d[y, x, 2]
            qx, qy, qz, nx, ny, nz = at[0], at[1], at[2], way[0], way[1], way[2]
            if qz > -.02:
                continue
            u, v = w * .5 - fo * qx / qz - .5, h * .5 + fo * qy / qz - .5
            x0, y0, t = int(np.floor(u)), int(np.floor(v)), 0.
            for Y in range(y0, y0 + 2):
                for X in range(x0, x0 + 2):
                    if X < 0 or Y < 0 or X >= w or Y >= h or ko[Y, X] != i or abs(bo[Y, X] * -qz - 1) > near:
                        continue
                    g = nx * do[Y, X, 0] + ny * do[Y, X, 1] + nz * do[Y, X, 2]
                    if g < .5:
                        continue
                    g = (1 - abs(u - X)) * (1 - abs(v - Y)) * g ** 6 * (po[Y, X] ** 2 + .01)
                    t += g
                    for q in range(Lo.shape[2]):
                        out[y, x, q] += Lo[Y, X, q] * g
            if t > 1e-6:
                sure[y, x] = min(t * 1.5, 1.)
                for q in range(Lo.shape[2]):
                    out[y, x, q] /= t
    return out, sure


TURNS = np.array([(np.cos(i * 2.39996), np.sin(i * 2.39996), np.sqrt((i + .5) / 20)) for i in range(20)], F)


@njit(**FAST)
def touch_(d, b, k, flat, f, out, top, end):
    """How much light still gets in where things touch: under shoes, in corners, between boards. 1: all of it."""
    h, w = k.shape
    for y in range(top, end):
        for x in range(w):
            i = k[y, x]
            if i == 0 or b[y, x] <= 0 or flat[i]:
                continue
            z = 1 / b[y, x]
            px, py, r, t = (x + .5 - w * .5) / f * z, -(y + .5 - h * .5) / f * z, min(REACH * f / z, 60.), 0.
            if r < 1.5:
                continue
            for q in range(len(TURNS)):
                X, Y = int(x + TURNS[q, 0] * TURNS[q, 2] * r + .5), int(y + TURNS[q, 1] * TURNS[q, 2] * r + .5)
                if X < 0 or Y < 0 or X >= w or Y >= h or b[Y, X] <= 0:
                    continue
                Z = 1 / b[Y, X]
                vx, vy, vz = (X + .5 - w * .5) / f * Z - px, -(Y + .5 - h * .5) / f * Z - py, z - Z
                g = np.sqrt(vx * vx + vy * vy + vz * vz) + 1e-6
                t += max((vx * d[y, x, 0] + vy * d[y, x, 1] + vz * d[y, x, 2]) / g - .15, 0.) * max(1 - g / (REACH * 1.6), 0.)
            out[y, x] = 1 - TOUCH * min(t / len(TURNS) * 3.2, 1.)


def touch(d, b, k, flat, f):
    out = np.ones(k.shape, F)
    share(touch_, len(k), d, b, k, flat, f, out)
    return out


@njit(**FAST)
def lay_(L, d, b, k, p, C, E, N, A, B, K, T, n, m, out, top, end):
    """The picture: light times color plus glow, for every pixel, with each of its spots lit by the light that fell on that same thing. n: spots across one pixel, m: spots across one of the light's pixels.
    A whole square of a surface gets one light, the light in its middle, as if it had been painted by hand."""
    H, W = K.shape
    h, w = H // n, W // n
    lh, lw = k.shape
    l = np.zeros(4, np.float32)
    for y in range(top, end):
        old, last, ox, oy, oz = -1, -2, 0., 0., 0.
        for x in range(w):
            for v in range(y * n, y * n + n):
                for u in range(x * n, x * n + n):
                    i, s0 = K[v, u], T[v, u]
                    nx, ny, nz = N[v, u, 0], N[v, u, 1], N[v, u, 2]
                    if i != old or s0 != last or (s0 < 0 and (v % n == 0 and u % n == 0)) or nx * ox + ny * oy + nz * oz < .999:
                        old, last, ox, oy, oz = i, s0, nx, ny, nz
                        for r in range(6):                      # look close by first, then further; then the same from the spot itself
                            if r % 3 == 0:
                                a, c, z = ((A[v, u, 0] + .5) / m - .5, (A[v, u, 1] + .5) / m - .5, A[v, u, 2]) if r == 0 else ((u + .5) / m - .5, (v + .5) / m - .5, B[v, u])
                                x0, y0 = int(np.floor(a)), int(np.floor(c))
                            j, t = r % 3, 0.
                            l[:] = 0
                            for Y in range(max(y0 - j, 0), min(y0 + 2 + j, lh)):
                                for X in range(max(x0 - j, 0), min(x0 + 2 + j, lw)):
                                    g = max(1 - abs(a - X) / (1 + j), 0.) * max(1 - abs(c - Y) / (1 + j), 0.) + 1e-3
                                    if k[Y, X] != i:
                                        g *= 1e-5
                                    else:
                                        s = max(nx * d[Y, X, 0] + ny * d[Y, X, 1] + nz * d[Y, X, 2], 0.)
                                        s *= s
                                        s *= s
                                        g *= (s * s + 1e-3) * (p[Y, X] * p[Y, X] + .003) * (1. if abs(b[Y, X] / max(z, 1e-9) - 1) < .03 else .01)
                                    t += g
                                    for q in range(4):
                                        l[q] += L[Y, X, q] * g
                            if t > 3e-3:
                                break
                        for q in range(4):
                            l[q] /= max(t, 1e-20)
                    for q in range(3):
                        out[y, x, q] += (l[q] * (C[v, u, q] * (1 - l[3]) + l[3]) if i else 0.) + E[v, u, q]
            for q in range(3):
                out[y, x, q] /= n * n


def lay(L, d, b, k, p, C, E, N, A, B, K, T, n, m):
    out = np.zeros((K.shape[0] // n, K.shape[1] // n, 3), F)
    share(lay_, len(out), L, d, b, k, p, C, E, N, A, B, K, T, n, m, out)
    return out


@njit(**FAST)
def mood(L, dark, flat, contrast, color, middle):
    """The light of a place gets a character: lamps make clear pools, shadows get deep, and the color of a lamp shows. dark: from touch().
    People (flat) get half of it, so faces stay clear, and a strong lamp does not burn them out. What mirrors the room keeps what it mirrors."""
    out = np.empty(L.shape, np.float32)
    for y in range(L.shape[0]):
        for x in range(L.shape[1]):
            v = .21 * L[y, x, 0] + .72 * L[y, x, 1] + .07 * L[y, x, 2]
            w = max(1 - 3 * L[y, x, 3], 0.)
            k = min(max(((v + .02) / middle) ** ((contrast - 1) * w * (.5 if flat[y, x] else 1.)), .35), 1.12) * (1 - (1 - dark[y, x]) * w)
            if flat[y, x] and v > .9:
                k *= (.9 + (v - .9) * .3) / v
            for q in range(3):
                out[y, x, q] = max(v + (L[y, x, q] - v) * (1 + (color - 1) * w), 0.) * k
            out[y, x, 3] = L[y, x, 3]
    return out


# ---------- from picture to picture ----------
def ways(old, new, names):
    """For each thing: from where it is now, seen by this camera, to where it was, seen by the older one. People keep their light when they change pose."""
    back, out = np.linalg.inv(new.eye), np.zeros((len(names) + 1, 4, 4), F)
    then = {names[i]: m for i, m in old.at.items()}
    for i, m in new.at.items():
        if names[i] in then and abs(np.linalg.det(m)) > 1e-9:
            out[names[i]] = old.eye @ then[names[i]] @ np.linalg.inv(m) @ back
    return out


def fill_in(L, sure):
    """Where nobody knows the light, the light next to it goes on."""
    if sure.min() > .02:
        return L
    levels, a, w = [], L * sure[..., None], sure.astype(F)
    while min(w.shape) > 8:
        levels.append((a, w))
        a, w = cv2.pyrDown(a), cv2.pyrDown(w)
    out = a / np.maximum(w, 1e-6)[..., None]
    for a, w in reversed(levels):
        k = np.clip(w * 4, 0, 1)[..., None]
        out = cv2.resize(out, w.shape[::-1], interpolation=cv2.INTER_LINEAR) * (1 - k) + a / np.maximum(w, 1e-6)[..., None] * k
    return out


class Light:
    """The light of one moment: L (three colors and how shiny), and what it fell on."""
    def __init__(self, L, low, view, painter):
        self.L, self.low, self.view, self.painter = L, low, view, painter

    def on(self, low, view):
        """This light on the things of another moment, and how sure it is."""
        (_, do, bo, ko, po, _), (_, d, b, k, _, _), n = self.low, low, self.painter.things      # the table of now: things that came later are in it too
        return follow(self.L, do, bo, n[ko], po, self.view.f / TIMES, d, b, n[k], view.f / TIMES, ways(self.view, view, n), .03)


def calm(L, low, view, last):
    """Few rounds of light leave soft blotches, and they would flicker. What was there before is mixed in, except where the light really changed."""
    H, sure = last.on(low, view)
    y, h = L[..., :3].mean(2), H[..., :3].mean(2)
    d = cv2.GaussianBlur(np.abs(cv2.GaussianBlur((h - y) * (sure > 0), (0, 0), 3)), (0, 0), 2) / (.12 * cv2.GaussianBlur(np.maximum(y, h), (0, 0), 3) + .01)
    w = (.65 * np.exp(-d * d) * sure)[..., None]
    return L * (1 - w) + H * w


def mix(low, view, before, after, k):
    """The light between two drawn ones. k: 0 is the first, 1 the second."""
    (a, p), (b, q) = before.on(low, view), after.on(low, view)
    p, q = p * (1 - k), q * k
    t = p + q
    return fill_in((a * p[..., None] + b * q[..., None]) / np.maximum(t, 1e-6)[..., None], np.minimum(t * 2, 1))


class Eye:
    """Everything needed to film one place."""
    def __init__(self, s, mood=(1.45, 1.2, .8)):
        """mood: how deep the shadows are (1: as they fall), how much color the light has, and how bright `middle` is."""
        self.mood = mood
        self.painter, self.table = surface.Painter(s), film(s)
        self.lamp = Lamp(s)

    def see(self, view):
        q, air = self.painter.paint(view)
        return q, air, small(*q[:1], q[2], *q[4:6], TIMES * self.painter.times)

    def light(self, view, seen, last=None, more=1):
        L, shine = self.lamp.draw(more)
        c, *_, n = seen[2]
        L = np.dstack([clean(L, np.clip(c, 0, 1), n), shine])
        return Light(calm(L, seen[2], view, last) if last else L, seen[2], view, self.painter)

    def picture(self, view, seen, L):
        """0 to 255, blue green red, and the distance of each pixel."""
        (C, E, N, A, B, K, _, T), air, (_, d, b, k, p, _) = seen
        flat = self.painter.people
        L = mood(L.astype(F), touch(d, b, k, flat, view.f / TIMES), flat[k], *self.mood)
        a, n = lay(L, d, b, k, p, C, E, N, A, B, K, T, self.painter.times, TIMES * self.painter.times), self.painter.times
        Z = B[n // 2::n, n // 2::n]
        Z = np.where(Z > 0, 1 / np.maximum(Z, 1e-9), 1e4).astype(F)
        self.painter.done(seen[0])
        a += air
        return develop(focus(a, Z, view), self.table), Z


# ---------- the lens and the film ----------
@njit(**FAST)
def depth_(z, soft, far, q, near, top, end):
    """How wide a point gets behind (q) and in front of (near) what the eye looks at, in pixels, at most 60."""
    for y in range(top, end):
        for x in range(z.shape[1]):
            c = soft * (z[y, x] - far) / z[y, x]
            q[y, x], near[y, x] = min(max(c, 0.), 60.), min(max(-c, 0.), 60.)


@njit(**FAST)
def cover_(q, r, keep, m, k, top, end):
    """m: how much of this round a pixel gets. 0: too sharp for it, 1: at least this soft. k: how much a pixel may spill onto the others."""
    for y in range(top, end):
        for x in range(q.shape[1]):
            m[y, x] = min(max(q[y, x] / r * 2.2 - 1, 0.), 1.)
            k[y, x] = m[y, x] if keep else min(max(q[y, x] / r * 3, 0.), 1.)


@njit(**FAST)
def spill_(a, k, s, top, end):
    for y in range(top, end):
        for x in range(k.shape[1]):
            for i in range(3):
                s[y, x, i] = a[y, x, i] * k[y, x]


@njit(**FAST)
def even_(b, t, top, end):
    for y in range(top, end):
        for x in range(t.shape[1]):
            for i in range(3):
                b[y, x, i] /= max(t[y, x], 1e-4)


@njit(**FAST)
def blend_(a, b, m, t, near, top, end):
    for y in range(top, end):
        for x in range(m.shape[1]):
            k = min(max(t[y, x] * 1.4, 0.), 1.) if near else m[y, x]      # something near spills over what is behind it
            for i in range(3):
                a[y, x, i] += (b[y, x, i] - a[y, x, i]) * k


def focus(a, z, view):
    """What is nearer or further than the eye looks gets soft. a: light (it is painted over), z: distance."""
    h, w = z.shape
    if not view.soft:
        return a
    q = np.empty((2, h, w), F)
    share(depth_, h, z, view.soft, view.far, *q)
    if q.max() < 1:
        return a
    m, k = np.empty((h, w), F), np.empty((h, w), F)
    for near, q in enumerate(q):
        top = float(np.quantile(q[::8, ::8], .995))
        if top < 1:
            continue
        for r in [v for v in (1.6, 4., 9., 20., 44.) if v / 2.2 < top]:      # each round is softer than the one before
            n = 1 if r < 6 else 2 if r < 15 else 4
            share(cover_, h, q, r, bool(near), m, k)
            if m.max() <= 0:
                break
            u, v = (cv2.resize(x, (w // n, h // n), interpolation=cv2.INTER_AREA) for x in (a, k)) if n > 1 else (a, k)
            s, p = r / 4 / n * 1.15, np.empty(u.shape, F)
            share(spill_, len(v), u, v, p)
            b, t = cv2.GaussianBlur(p, (0, 0), s), cv2.GaussianBlur(v, (0, 0), s)
            share(even_, len(t), b, t)
            b, t = (cv2.resize(x, (w, h), interpolation=cv2.INTER_LINEAR) if n > 1 else x for x in (b, t))
            share(blend_, h, a, b, m, t, bool(near))
    return a


SIDE, LOW, HIGH = 65, -11., 7.


def film(s):
    """The film's color step (light to screen), asked from Blender once, as a table."""
    v = 2 ** np.linspace(LOW, HIGH, SIDE) * .18
    b, g, r = np.meshgrid(v, v, v, indexing='ij')
    a = np.stack([r, g, b, np.ones_like(r)], -1).reshape(SIDE * SIDE, SIDE, 4).astype(F)
    i, m = bpy.data.images.new('film', SIDE, SIDE * SIDE, float_buffer=True), s.render.image_settings
    i.colorspace_settings.name = 'Linear Rec.709'
    i.pixels.foreach_set(a[::-1].ravel())
    p = f'{tempfile.gettempdir()}/film_{os.getpid()}.png'
    m.media_type, m.file_format, m.color_mode, m.color_depth, m.compression = 'IMAGE', 'PNG', 'RGB', '16', 0
    i.save_render(p, scene=s)
    bpy.data.images.remove(i)
    t = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(F).reshape(SIDE, SIDE, SIDE, 3) / 257
    os.remove(p)
    return t


@njit(**FAST)
def develop_(a, t, out, top, end):
    """Light to what a screen shows: 0 to 255, blue green red."""
    v, n = np.zeros(3, np.float32), t.shape[0]
    for y in range(top, end):
        for x in range(a.shape[1]):
            for q in range(3):
                v[q] = min(max((np.log2(max(a[y, x, q], 1e-7) / .18) - LOW) / (HIGH - LOW), 0.), .99999) * (n - 1)
            r, g, b = v[0], v[1], v[2]
            i, j, k = int(r), int(g), int(b)
            r, g, b = r - i, g - j, b - k
            for q in range(3):
                out[y, x, q] = (((t[k, j, i, q] * (1 - r) + t[k, j, i + 1, q] * r) * (1 - g) + (t[k, j + 1, i, q] * (1 - r) + t[k, j + 1, i + 1, q] * r) * g) * (1 - b)
                                + ((t[k + 1, j, i, q] * (1 - r) + t[k + 1, j, i + 1, q] * r) * (1 - g) + (t[k + 1, j + 1, i, q] * (1 - r) + t[k + 1, j + 1, i + 1, q] * r) * g) * b)


def develop(a, t):
    out = np.empty(a.shape, F)
    share(develop_, len(a), a, t, out)
    return out
