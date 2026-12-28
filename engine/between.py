"""Works out most pictures instead of drawing them. People change pose about twelve times a second, the camera glides at twenty-four.
So a picture is drawn when somebody moves, and the ones after it show the same things from where the camera is now: every point of the
drawn picture is carried to its new spot, and what comes into view is taken from the next drawn picture. That takes half a second, not a minute."""
import os
import tempfile

import bpy
import cv2
import numpy as np

import pixel

BLOCK = np.ones((3, 3), np.uint8)


class Camera:
    """Draws pictures of one place, and knows for each pixel how far away it is and which thing it shows."""
    def __init__(self, s):
        self.s, self.name = s, f'{tempfile.gettempdir()}/drawn_{os.getpid()}_'
        s.render.compositor_device = 'CPU'                         # the other way needs a screen
        s.render.image_settings.file_format, s.render.image_settings.compression = 'PNG', 0
        v = bpy.context.view_layer
        v.use_pass_position = v.use_pass_object_index = True
        for i, o in enumerate(s.objects):
            o.pass_index = i + 1
        g = s.compositing_node_group = bpy.data.node_groups.new('where', 'CompositorNodeTree')
        r, x, c, f, out = (g.nodes.new(k) for k in ('CompositorNodeRLayers', 'ShaderNodeSeparateXYZ', 'CompositorNodeCombineColor', 'CompositorNodeOutputFile', 'NodeGroupOutput'))
        g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        f.format.media_type = 'IMAGE'
        f.format.file_format, f.format.color_mode, f.format.color_depth, f.format.exr_codec = 'OPEN_EXR', 'RGBA', '32', 'NONE'
        f.directory, f.file_name = os.path.split(self.name)
        f.file_output_items.new('RGBA', 'where')
        g.links.new(r.outputs['Image'], out.inputs[0])
        g.links.new(r.outputs['Position'], x.inputs[0])
        for i in range(3):
            g.links.new(x.outputs[i], c.inputs[i])
        g.links.new(r.outputs['Object Index'], c.inputs[3])
        g.links.new(c.outputs[0], f.inputs[0])

    def draw(self, more=1):
        """The picture, and x, y, z and thing for each pixel. more: this many times the usual light."""
        c = self.s.cycles
        self.rounds = getattr(self, 'rounds', c.samples)
        c.samples, c.seed = self.rounds * more, c.seed + 1
        self.s.render.filepath = self.name + 'picture.png'
        bpy.ops.render.render(write_still=True)
        m = bpy.data.images.load(self.name + 'where.exr')
        w, h = m.size
        q = np.empty(w * h * 4, np.float32)
        m.pixels.foreach_get(q)
        bpy.data.images.remove(m)
        a = cv2.imread(self.name + 'picture.png')
        os.remove(self.name + 'picture.png')
        os.remove(self.name + 'where.exr')
        return a, q.reshape(h, w, 4)[::-1]


class View:
    """Where the camera and everything you can see are at one moment."""
    def __init__(self, s):
        bpy.context.view_layer.update()
        c, d, (w, h) = s.camera, s.camera.data, (s.render.resolution_x, s.render.resolution_y)
        self.eye = np.linalg.inv(np.array(c.matrix_world))
        self.f, self.w, self.h = h * d.lens / d.sensor_height, w, h
        seen = [(i + 1, o) for i, o in enumerate(s.objects) if not o.hide_render]
        self.at = {i: np.array(o.matrix_world) for i, o in seen if o.type == 'MESH' and not o.get('air')}
        self.who = frozenset(o.name for _, o in seen)
        self.shape = {k: v for k, v in pixel.STAMP.items() if k in self.who or k not in s.objects}
        looks = {}
        for k, v in pixel.STAMP.items():
            looks.setdefault(k if k in s.objects else k.rsplit('_', 1)[0], []).append((k, v))
        self.look = {i: (self.at[i].round(4).tobytes(), tuple(looks.get(o.name, ()))) for i, o in seen if i in self.at}
        f, far = d.lens / 1000, d.dof.focus_distance
        self.soft = f / d.dof.aperture_fstop * f / (far - f) / d.sensor_height * 1000 * h if d.dof.use_dof and far > f else 0.      # how fast things blur, in pixels
        self.far = far
        self.light = np.array([o.data.energy for _, o in seen if o.type == 'LIGHT'] + [d.dof.focus_distance * 1., d.dof.aperture_fstop])

    def see(self, p):
        """World points to pixels (x right, y down) and distance."""
        q = p @ self.eye[:3, :3].T.astype(np.float32) + self.eye[:3, 3].astype(np.float32)
        z = np.maximum(-q[..., 2], 1e-3)
        return self.w / 2 + self.f * q[..., 0] / z, self.h / 2 - self.f * q[..., 1] / z, z


def must_draw(old, new, steps):
    """steps: how many pictures ago the last one was drawn."""
    if new.who != old.who or steps > 3:
        return True
    still = True
    for i, m in new.at.items():
        d = m @ np.linalg.inv(old.at[i]) - np.eye(4) if abs(np.linalg.det(old.at[i])) > 1e-9 else np.zeros((4, 4))
        if np.abs(d[:3, :3]).max() > .06:                          # it turns or grows a lot
            return True
        still &= np.abs(m - old.at[i]).max() < 1e-5
    still &= new.shape == old.shape and len(new.light) == len(old.light) and np.allclose(new.light, old.light, rtol=.02, atol=1e-3)
    return not still and steps > 1


def carry(a, where, old, new):
    """The drawn picture `a` seen from `new`. Returns it with the distance of each pixel (-1: nobody knows) and the thing it shows."""
    h, w = a.shape[:2]
    p, k = where[..., :3].copy(), np.rint(where[..., 3]).astype(np.int32)
    x0, y0, _ = old.see(p)
    for i in np.unique(k):
        i = int(i)
        if i in new.at and i in old.at and np.abs(new.at[i] - old.at[i]).max() > 1e-6 and abs(np.linalg.det(old.at[i])) > 1e-9:
            t, q = (new.at[i] @ np.linalg.inv(old.at[i])).astype(np.float32), k == i
            p[q] = p[q] @ t[:3, :3].T + t[:3, 3]
    x1, y1, z = new.see(p)
    dx, dy, none = x1 - x0, y1 - y0, k == 0
    dx[none], dy[none], z[none] = 0, 0, 1e4
    # something close to the camera is blurred, so its edge is wide and mixed. It moves as one soft piece, or it would fall apart into dots
    size = old.soft * np.clip(old.far - z, 0, None) / z
    if size.max() > 1.5:
        r = min(float(np.quantile(size[size > 1.5], .9)), 40.)
        n = int(r) * 2 + 1
        near = cv2.GaussianBlur(cv2.dilate((size > 1.5).astype(np.float32), np.ones((n, n), np.uint8)), (0, 0), max(r / 2, 1))[..., None]
        d = cv2.GaussianBlur(np.dstack([cv2.medianBlur(dx, 5), cv2.medianBlur(dy, 5)]), (0, 0), max(r, 1.5))
        dx, dy = np.moveaxis(np.dstack([dx, dy]) * (1 - near) + d * near, 2, 0)
    # a pixel on the far side of an edge is half the near thing. It would stay behind as a thin ghost, so it is left out
    edge = np.maximum(cv2.dilate(dx, BLOCK) - cv2.erode(dx, BLOCK), cv2.dilate(dy, BLOCK) - cv2.erode(dy, BLOCK)) > .35
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = np.rint(xx + dx).astype(np.int32), np.rint(yy + dy).astype(np.int32)
    src = np.flatnonzero(~(edge & (z > cv2.erode(z, BLOCK) * 1.01)) & (X >= 0) & (X < w) & (Y >= 0) & (Y < h))
    src = src[np.argsort(-z.ravel()[src], kind='stable')]          # far first, so what is near ends on top
    t = Y.ravel()[src] * w + X.ravel()[src]
    DX, DY, Z, K = np.zeros(h * w, np.float32), np.zeros(h * w, np.float32), np.full(h * w, -1, np.float32), np.zeros(h * w, np.int32)
    DX[t], DY[t], Z[t], K[t] = dx.ravel()[src], dy.ravel()[src], z.ravel()[src], k.ravel()[src]
    DX, DY, Z, K = (q.reshape(h, w) for q in (DX, DY, Z, K))
    for ax in (0, 1):                                              # cracks one pixel wide: the thing only came closer
        q, n = [np.roll(v, 1, ax) for v in (DX, DY, Z)], [np.roll(v, -1, ax) for v in (DX, DY, Z)]
        c = (Z < 0) & (q[2] > 0) & (n[2] > 0) & (np.abs(q[2] - n[2]) < .02 * q[2])
        K[c] = np.roll(K, 1, ax)[c]
        for v, u, o in zip((DX, DY, Z), q, n):
            v[c] = (u[c] + o[c]) / 2
    return cv2.remap(a, xx - DX, yy - DY, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE), Z, K


def steady(a, where, new, last):
    """Few rounds of light leave soft blotches, and they would flicker. The light on whatever stood still is averaged with the picture before.
    Only the light: every edge stays from the new picture, and where the light really changed the new picture wins."""
    b, Z, K = carry(*last, new)
    k = np.rint(where[..., 3]).astype(np.int32)
    ok = (Z > 0) & (K == k) & np.isin(k, [0, *(i for i, q in new.look.items() if last[2].look.get(i) == q)])
    d = b.astype(np.float32) - a
    g = cv2.GaussianBlur(np.abs(cv2.GaussianBlur(d.mean(2), (0, 0), 5)), (0, 0), 3)
    w = cv2.erode((.7 * np.exp(-(g / 8) ** 2) * ok).astype(np.float32), BLOCK)[..., None]
    d = cv2.GaussianBlur(w * d, (0, 0), 1.5) * (w > 0)
    return np.clip(a + d, 0, 255).round().astype(np.uint8)


def between(last, new, after=None):
    """last and after: (picture, where, view) of the drawn pictures around it."""
    b, Z, _ = carry(*last, new)
    hole = Z < 0
    if after and hole.any():
        b2, Z2, K2 = carry(*after, new)
        same = [i for i, q in last[2].look.items() if after[2].look.get(i) == q]      # never a piece of somebody who has moved on
        ok = hole & (Z2 > 0) & np.isin(K2, [0, *same])
        b[ok], Z[ok] = b2[ok], Z2[ok]
        hole = Z < 0
    guess = float(hole.mean())
    for _ in range(48):                                            # nobody saw it: the wall behind goes on
        if not hole.any():
            break
        z0, b0, best = Z.copy(), b.copy(), np.full(Z.shape, -1, np.float32)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
            n = np.roll(z0, d, ax)
            c = hole & (n > best)
            b[c], best[c] = np.roll(b0, d, ax)[c], n[c]
        Z = np.where(hole, best, Z)
        hole = Z < 0
    return b, Z, guess


# ---------- weather: added at the end, pixel by pixel, so it moves in every picture and costs nothing ----------
CROWN = [((0, 0), (-1, 0), (1, 0)), ((0, 2), (-1, 1), (1, 1), (0, 0)), ((-2, 2), (2, 2), (-1, 0), (1, 0)), ((-3, 1), (3, 1)), ((-3, 0), (3, 0), (-2, 0), (2, 0))]


def rain(a, Z, v, sky):
    """sky: {'at': (n, 3) middles, 'long': metres, 'lean': sideways for each metre down, 'hits': (m, 3) on the ground, 'when': 0 to 1}."""
    h, w = a.shape[:2]
    unit = w / 1080
    lit = cv2.GaussianBlur(cv2.resize(a, (w // 24, h // 24), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 1.2)

    def dot(x, y, c, z, color, how):
        x, y = int(x), int(y)
        q = np.s_[max(y, 0):max(y + c, 0), max(x, 0):max(x + c, 0)]
        s = a[q]
        if s.size:
            m = Z[q] > z
            s[m] = s[m] * (1 - how) + color * how

    def tone(x, y, k, blue):
        return np.minimum(lit[min(max(int(y) // 24, 0), lit.shape[0] - 1), min(max(int(x) // 24, 0), lit.shape[1] - 1)] * k + np.array([255, 205, 175.]) * blue, 255)
    x, y, z = v.see(np.asarray(sky['at'], np.float32))
    for i in np.flatnonzero((z > .9) & (x > -20) & (x < w + 20) & (y > -200 * unit) & (y < h + 200 * unit)):
        c = max(1, round(min(.0125 * v.f / z[i], 7 * unit)))
        n = max(3, round(sky['long'][i] * 2 * v.f / z[i] / c))
        n = min(n, 18)
        col = tone(x[i], y[i], 1.3, .55)
        X, Y = np.floor(x[i] / c) * c, np.floor(y[i] / c) * c
        for j in range(n):                                         # the head is bright, the tail fades in three steps
            dot(X + round((n / 2 - j) * sky['lean']) * c, Y + (j - n // 2) * c, c, z[i], col, (.34, .62, .95)[min(3 * j // n, 2)])
    x, y, z = v.see(np.asarray(sky['hits'], np.float32))
    for i in np.flatnonzero((z > .5) & (x >= 0) & (x < w) & (y >= 0) & (y < h)):
        X, Y = int(x[i]), int(y[i])
        if abs(Z[Y, X] - z[i]) > .06 * z[i]:                       # only where the ground can be seen
            continue
        c, u = max(1, round(min(.011 * v.f / z[i], 6 * unit))), sky['when'][i]
        k = min(int(u * 5), 4)
        for q in CROWN[k]:
            dot(X + q[0] * c, Y - q[1] * c, c, z[i] * .97, tone(X, Y, 1.4, .5), (.9, .85, .7, .5, .35)[k])
    return a
