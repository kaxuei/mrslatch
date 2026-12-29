"""Paints the surfaces of the pixel world itself, the way a game does: which thing is behind each pixel, its color, its glow and which way it faces.
Always full size, with smooth edges, in a fraction of a second. Blender only has to work out the light (light.py), and light is soft, so half size is enough for it."""
import os
from concurrent.futures import ThreadPoolExecutor

import bpy
import numpy as np
from numba import njit

import pixel

FAST = dict(cache=True, fastmath=True, nogil=True, error_model='numpy')
NEAR = .02
RELIEF = .55                                                   # how strongly raised edges catch the light


THREADS = int(os.environ.get('THREADS') or os.cpu_count() or 1)
POOL = ThreadPoolExecutor(THREADS)


def share(job, rows, *a, pieces=4):
    """The threads of this program share the rows of a picture. job(..., first row, last row) only writes into its own rows, so the picture is the same with any number of threads."""
    n = 1 if THREADS < 2 else THREADS * pieces
    cut = [rows * i // n for i in range(n + 1)]
    if n == 1:
        return job(*a, 0, rows)
    for q in [POOL.submit(job, *a, x, y) for x, y in zip(cut, cut[1:]) if y > x]:
        q.result()


@njit(**FAST)
def fill(P, f, w, h, B, W, top, end):
    """P: corners of all triangles seen from the camera. Writes the nearest triangle (W, from 1) and 1 / distance (B) for each spot."""
    B[top:end] = 0
    W[top:end] = 0
    q = np.empty((5, 3), np.float32)
    for t in range(len(P)):
        a, b, c = P[t, 0], P[t, 1], P[t, 2]
        if a[2] > -NEAR and b[2] > -NEAR and c[2] > -NEAR:
            continue
        ux, uy, uz, vx, vy, vz = b[0] - a[0], b[1] - a[1], b[2] - a[2], c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        d = nx * a[0] + ny * a[1] + nz * a[2]
        if abs(d) < 1e-14:                                      # seen exactly from the side
            continue
        m = 0                                                   # the part in front of the camera
        for i in range(3):
            s, e = P[t, i], P[t, (i + 1) % 3]
            if s[2] <= -NEAR:
                q[m, 0], q[m, 1], q[m, 2] = s[0], s[1], s[2]
                m += 1
            if (s[2] <= -NEAR) != (e[2] <= -NEAR):
                k = (-NEAR - s[2]) / (e[2] - s[2])
                q[m, 0], q[m, 1], q[m, 2] = s[0] + (e[0] - s[0]) * k, s[1] + (e[1] - s[1]) * k, -NEAR
                m += 1
        y0, y1 = 1e9, -1e9
        for i in range(m):
            z = -q[i, 2]
            q[i, 0], q[i, 1] = w * .5 + f * q[i, 0] / z - .5, h * .5 - f * q[i, 1] / z - .5
            y0, y1 = min(y0, q[i, 1]), max(y1, q[i, 1])
        # 1 / distance is a flat ramp over the picture
        ax, ay, a0 = nx / f / d, -ny / f / d, (nx * (.5 - w * .5) / f - ny * (.5 - h * .5) / f - nz) / d
        for y in range(max(top, int(np.ceil(y0))), min(end - 1, int(np.floor(y1))) + 1):
            x0, x1 = 1e9, -1e9
            for i in range(m):
                j = (i + 1) % m
                p, r = q[i, 1], q[j, 1]
                if (p <= y < r) or (r <= y < p):
                    x = q[i, 0] + (y - p) / (r - p) * (q[j, 0] - q[i, 0])
                    x0, x1 = min(x0, x), max(x1, x)
            if x1 < x0:
                continue
            row = a0 + ay * y
            for x in range(max(0, int(np.ceil(x0))), min(w - 1, int(np.ceil(x1)) - 1) + 1):
                v = row + ax * x
                if v > B[y, x]:
                    B[y, x], W[y, x] = v, t + 1


@njit(**FAST)
def shade(P, UV, O, M, spec, tex, air, f, w, h, B, W, C, E, N, K, A, T, top, end):
    """Color, glow and direction for each spot; and the middle of the square it belongs to (A: right, down, 1 / distance; T: which square).
    spec: for each material where its picture starts, its width and height, if it has directions, and flat values."""
    old, m, i0, tw, th, turn = -1, 0, 0, 0, 0, False
    nx = ny = nz = ux = uy = uz = vx = vy = vz = u0 = v0 = ax = ay = az = bx = by = bz = uu = uv = vv = 0.
    for y in range(top, end):
        for x in range(w):
            t = W[y, x] - 1
            if t < 0:                                           # nothing there: the air of the place
                K[y, x] = 0
                for i in range(3):
                    C[y, x, i], E[y, x, i], N[y, x, i], A[y, x, i] = 0, air[i], 0, 0
                continue
            z = 1 / B[y, x]
            px, py, pz = (x + .5 - w * .5) / f * z, -(y + .5 - h * .5) / f * z, -z
            if t != old:                                        # once for each triangle, with twice the digits: some are eight metres long and one pixel high
                old, m = t, M[t]
                a0, a1, a2 = np.float64(P[t, 0, 0]), np.float64(P[t, 0, 1]), np.float64(P[t, 0, 2])
                cx, cy, cz, dx, dy, dz = P[t, 1, 0] - a0, P[t, 1, 1] - a1, P[t, 1, 2] - a2, P[t, 2, 0] - a0, P[t, 2, 1] - a1, P[t, 2, 2] - a2
                nx, ny, nz = cy * dz - cz * dy, cz * dx - cx * dz, cx * dy - cy * dx
                g = 1 / (nx * nx + ny * ny + nz * nz)
                # how fast each corner's share grows over the triangle
                rx, ry, rz = (dy * nz - dz * ny) * g, (dz * nx - dx * nz) * g, (dx * ny - dy * nx) * g
                sx, sy, sz = (ny * cz - nz * cy) * g, (nz * cx - nx * cz) * g, (nx * cy - ny * cx) * g
                d1, d2 = np.float64(UV[t, 1, 0]) - UV[t, 0, 0], np.float64(UV[t, 2, 0]) - UV[t, 0, 0]
                e1, e2 = np.float64(UV[t, 1, 1]) - UV[t, 0, 1], np.float64(UV[t, 2, 1]) - UV[t, 0, 1]
                i0, tw, th = int(spec[m, 0]), int(spec[m, 1]), int(spec[m, 2])
                ux, uy, uz = (rx * d1 + sx * d2) * tw, (ry * d1 + sy * d2) * tw, (rz * d1 + sz * d2) * tw
                vx, vy, vz = (rx * e1 + sx * e2) * th, (ry * e1 + sy * e2) * th, (rz * e1 + sz * e2) * th
                u0, v0 = UV[t, 0, 0] * tw - ux * a0 - uy * a1 - uz * a2, UV[t, 0, 1] * th - vx * a0 - vy * a1 - vz * a2
                g = np.sqrt(g)
                nx, ny, nz = nx * g, ny * g, nz * g
                uu, uv, vv = ux * ux + uy * uy + uz * uz, ux * vx + uy * vy + uz * vz, vx * vx + vy * vy + vz * vz
                k = uu
                turn = spec[m, 3] > 0 and k > 0
                if turn:                                        # along the picture, up the picture
                    k = 1 / np.sqrt(k)
                    ax, ay, az = ux * k, uy * k, uz * k
                    bx, by, bz = ny * az - nz * ay, nz * ax - nx * az, nx * ay - ny * ax
                    k = 1. if bx * vx + by * vy + bz * vz > 0 else -1.
                    bx, by, bz = bx * k, by * k, bz * k
            K[y, x], qx, qy, qz = O[t], nx, ny, nz
            A[y, x, 0], A[y, x, 1], A[y, x, 2], T[y, x] = x, y, B[y, x], -1
            if i0 < 0:
                for i in range(3):
                    C[y, x, i], E[y, x, i] = spec[m, 4 + i], spec[m, 7 + i]
            else:
                du, dv = u0 + ux * px + uy * py + uz * pz, v0 + vx * px + vy * py + vz * pz
                i, j = min(max(int(np.floor(du)), 0), tw - 1), min(max(int(np.floor(dv)), 0), th - 1)
                q = tex[i0 + j * tw + i]
                T[y, x], du, dv, k = i0 + j * tw + i, i + .5 - du, j + .5 - dv, uu * vv - uv * uv
                g, s = 0., 0.                                   # how far it is to the middle of this square, along the surface
                if k > 1e-6 * uu * vv:
                    g, s = (du * vv - dv * uv) / k, (dv * uu - du * uv) / k
                elif uu > vv:
                    g = du / uu
                elif vv > 0:
                    s = dv / vv
                cz = pz + g * uz + s * vz
                if q[7] > 0:                                    # wet or polished: a mirror has no squares
                    T[y, x] = -1
                elif cz < -NEAR:
                    A[y, x, 0], A[y, x, 1], A[y, x, 2] = w * .5 - f * (px + g * ux + s * vx) / cz - .5, h * .5 + f * (py + g * uy + s * vy) / cz - .5, -1 / cz
                if q[3] < 0:                                    # fire makes its own light: no lamp changes it
                    K[y, x] = 0
                    for i in range(3):
                        C[y, x, i], E[y, x, i] = 0., -q[i] * q[3]
                else:
                    for i in range(3):
                        C[y, x, i], E[y, x, i] = q[i], q[i] * q[3]
                if turn:                                        # which way this pixel of a person faces
                    qx, qy, qz = ax * q[4] + bx * q[5] + nx * q[6], ay * q[4] + by * q[5] + ny * q[6], az * q[4] + bz * q[5] + nz * q[6]
                    k = 1 / max(np.sqrt(qx * qx + qy * qy + qz * qz), 1e-9)
                    qx, qy, qz = qx * k, qy * k, qz * k
            if not turn and qx * px + qy * py + qz * pz > 0:
                qx, qy, qz = -qx, -qy, -qz
            N[y, x, 0], N[y, x, 1], N[y, x, 2] = qx, qy, qz


@njit(**FAST)
def glow(M, a, b, k, tex, f, w, h, step, B, E, top, end):
    """A sheet that only adds light. M: from the camera to the sheet, a and b: half its width and height."""
    th, tw = tex.shape[:2]
    for y in range(top, end):
        for x in range(w):
            dx, dy = (x + .5 - w * .5) / f, -(y + .5 - h * .5) / f
            q = M[1, 0] * dx + M[1, 1] * dy - M[1, 2]
            if q == 0:
                continue
            z = -M[1, 3] / q
            if z < NEAR or 1 / z < B[y * step, x * step]:
                continue
            u = ((M[0, 0] * dx + M[0, 1] * dy - M[0, 2]) * z + M[0, 3]) / a * .5 + .5
            v = ((M[2, 0] * dx + M[2, 1] * dy - M[2, 2]) * z + M[2, 3]) / b * .5 + .5
            if 0 <= u < 1 and 0 <= v < 1:
                T = tex[int(v * th), int(u * tw)]
                for i in range(3):
                    E[y, x, i] += T[i] * k


LIN = np.arange(256) / 255.
LIN = np.where(LIN <= .04045, LIN / 12.92, ((LIN + .055) / 1.055) ** 2.4).astype(np.float32)


class Painter:
    """Knows every shape and picture of one place, and reads again only what has changed (pixel.STAMP)."""
    def __init__(self, s, times=2):
        self.s, self.times, self.seen, self.shape, self.skin, self.air = s, times, {}, {}, {}, {}
        self.of = {}                                            # which picture belongs to which material
        self.start, self.size, self.names, self.count = {}, 0, {}, 0
        self.tex = np.zeros((0, 8), np.float32)
        self.first = {}                                         # all the poses of one person count as one thing
        self.free = {}
        self.notice()

    def notice(self):
        """Things that came into the room since the last look: people get a new picture when they need it."""
        if len(bpy.data.materials) != len(self.names):
            self.names, new = {m.name: i for i, m in enumerate(bpy.data.materials)}, []
            for m in bpy.data.materials:
                t = {n.name: n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'}
                if 'color' in t and m.name not in self.skin:
                    w, h = t['color'].size
                    self.start[m.name], self.skin[m.name], self.size = self.size, t, self.size + w * h
                    self.of.update({i.name: m.name for i in t.values()})
                    new.append(m.name)
            if self.size > len(self.tex):
                old, self.tex = self.tex, np.zeros((int(self.size * 1.25), 8), np.float32)
                self.tex[:len(old)] = old
            for m in new:
                self.read(m)
        if len(self.s.objects) != self.count:
            self.count, q = len(self.s.objects), pixel.numbered(self.s)
            old = getattr(self, 'things', ()), getattr(self, 'people', ())
            self.things, self.people = np.zeros(len(pixel.NUMBER) + 1, np.int32), np.zeros(len(pixel.NUMBER) + 1, bool)      # people are flat pictures
            self.things[:len(old[0])], self.people[:len(old[1])] = old      # a number, once given, stays
            for i, o in q:
                self.things[i], self.people[i] = self.first.setdefault(o.get('who', o.name), i), 'who' in o

    def room(self, h, w):
        """Sheets to paint on, with old paint on them. Give them back with done()."""
        if self.free.get((h, w)):
            return self.free[h, w].pop()
        return tuple(np.zeros((h, w, 3), np.float32) for _ in range(4)) + (np.zeros((h, w), np.float32),) + tuple(np.zeros((h, w), np.int32) for _ in range(3))

    def done(self, q):
        self.free.setdefault(q[4].shape, []).append(q)

    @staticmethod
    def pixels(i):
        w, h = i.size
        q = np.empty(w * h * 4, np.float32)
        i.pixels.foreach_get(q)
        return q.reshape(-1, 4)[:, :3]

    def read(self, m):
        t, a = self.skin[m], self.start[m]
        c, more = self.pixels(t['color']), self.pixels(t['more'])
        q = self.tex[a:a + len(c)]
        q[:, :3], q[:, 3], q[:, 7] = LIN[np.rint(c * 255).astype(int)], more[:, 2], more[:, 1] < .3
        if bpy.data.materials[m].get('fire'):
            q[:, 3] = np.where(more[:, 2] > .29, (.3 - more[:, 2]) / .7 * 3, more[:, 2])
        elif 'faces' in t:
            q[:, 4:7] = self.pixels(t['faces']) * 2 - 1
        else:                                                   # relief: the upper edge of a brick or a board catches the light, the lower edge is dark
            w, h = t['color'].size
            up = more[:, 0].reshape(h, w)
            e = up - np.roll(up, -1, 0) * (np.arange(h) < h - 1)[:, None] - up * (np.arange(h) == h - 1)[:, None] + .5 * np.diff(up, axis=1, prepend=up[:, :1])
            e = np.sign(e) * np.maximum(np.abs(e) - .32, 0) * RELIEF
            q[:, :3] *= (1 + np.clip(e, -.45, .8) * (more[:, 2].reshape(h, w) < .05)).reshape(-1, 1)

    def mesh(self, o):
        me = o.data
        me.calc_loop_triangles()
        n = len(me.loop_triangles)
        t, l, v = np.empty(n * 3, np.int32), np.empty(n * 3, np.int32), np.empty(len(me.vertices) * 3, np.float32)
        me.loop_triangles.foreach_get('vertices', t)
        me.loop_triangles.foreach_get('loops', l)
        me.vertices.foreach_get('co', v)
        uv = np.zeros((len(me.loops), 2), np.float32)
        if me.uv_layers:
            me.uv_layers[0].data.foreach_get('uv', uv.ravel())
        return v.reshape(-1, 3), t, uv[l].reshape(-1, 3, 2)

    def flat(self):
        """For each material: where its picture starts, width, height, has directions, color, glow."""
        q = np.zeros((len(self.names), 10), np.float32)
        for m, i in self.names.items():
            if m in self.skin:
                q[i, :4] = self.start[m], *self.skin[m]['color'].size, 'faces' in self.skin[m]
            else:
                q[i, 0], b = -1, bpy.data.materials[m].node_tree.nodes.get('Principled BSDF')
                if b:
                    q[i, 4:7], q[i, 7:10] = b.inputs['Base Color'].default_value[:3], np.array(b.inputs['Emission Color'].default_value[:3]) * b.inputs['Emission Strength'].default_value
        return q

    def paint(self, view):
        """(color, glow, direction, middle of its square, 1 / distance, thing, triangle, square) for `times` x `times` spots in each pixel; and the glow of the air for each pixel."""
        self.notice()
        for k, v in pixel.STAMP.items():
            if self.seen.get(k) != v:
                self.seen[k] = v
                self.shape.pop(k, None)
                if k in self.of:
                    self.read(self.of[k])
        w, h, f = view.w * self.times, view.h * self.times, view.f * self.times
        P, UV, O, M, air = [], [], [], [], []
        for i, o in pixel.numbered(self.s):
            if o.type != 'MESH' or o.hide_render or not o.visible_camera or not o.data.materials:
                continue
            m = view.eye @ np.array(o.matrix_world)
            if o.get('air'):
                air.append((o, m))
                continue
            v, t, uv = self.shape.get(o.name) or self.shape.setdefault(o.name, self.mesh(o))
            if not len(t):
                continue
            c = v @ m[:3, :3].T.astype(np.float32) + m[:3, 3].astype(np.float32)
            far, x, y = -c[:, 2], view.w / view.f / 2, view.h / view.f / 2
            if far.max() < NEAR or (c[:, 0] > far * x).all() or (c[:, 0] < -far * x).all() or (c[:, 1] > far * y).all() or (c[:, 1] < -far * y).all():
                continue                                        # nowhere in the picture
            P.append(c[t].reshape(-1, 3, 3))
            UV.append(uv)
            O.append(np.full(len(uv), i, np.int32))
            M.append(np.full(len(uv), self.names[o.data.materials[0].name], np.int32))
        P, UV, O, M = (np.concatenate(q) for q in (P, UV, O, M))
        q = C, E, N, A, B, K, W, T = self.room(h, w)
        share(fill, h, P, f, w, h, B, W, pieces=1)
        share(shade, h, P, UV, O, M, self.flat(), self.tex, np.array(self.s.world.color, np.float32), f, w, h, B, W, C, E, N, K, A, T)
        G = np.zeros((view.h, view.w, 3), np.float32)
        for o, m in air:
            n = o.active_material.node_tree.nodes
            if o.name not in self.air:
                i = next(q for q in n if q.type == 'TEX_IMAGE').image
                v = np.array([q.co[:] for q in o.data.vertices])
                self.air[o.name] = self.pixels(i).reshape(i.size[1], i.size[0], 3).copy(), v[:, 0].max(), v[:, 2].max()
            t, a, b = self.air[o.name]
            k = n['Emission'].inputs[1].default_value
            if k > 0 and abs(np.linalg.det(m)) > 1e-12:
                share(glow, view.h, np.linalg.inv(m), a, b, k, t, view.f, view.w, view.h, self.times, B, G)
        return q, G
