"""Knows where the camera and everything you can see are at one moment, and whether the light has to be drawn again.
People change pose about twelve times a second, the camera glides at twenty-four. The surfaces are painted for every picture (surface.py),
the light is only drawn when somebody moves (light.py), and between two drawn lights it follows. Rain is added at the end."""
import bpy
import cv2
import numpy as np

import pixel


SMALL = .5                                                     # metres. What is smaller may come and go without new light


class View:
    """Where the camera and everything you can see are at one moment."""
    def __init__(self, s):
        bpy.context.view_layer.update()
        c, d, (w, h) = s.camera, s.camera.data, (s.render.resolution_x, s.render.resolution_y)
        self.eye = np.linalg.inv(np.array(c.matrix_world))
        self.f, self.w, self.h = h * d.lens / d.sensor_height, w, h
        seen = [(i, o) for i, o in pixel.numbered(s) if not o.hide_render]
        self.at = {i: np.array(o.matrix_world) for i, o in seen if o.type == 'MESH' and not o.get('air')}
        names = {o.name for _, o in seen}
        little = lambda o: o.type == 'MESH' and max(o.dimensions) < SMALL
        self.who = frozenset(o.get('who') or o.name for _, o in seen if not little(o))      # a person who changes pose is still the same person, and a bird that flaps changes no light
        self.own = {i for i, o in seen if o.type == 'MESH' and (little(o) or o.data.materials and o.data.materials[0] and o.data.materials[0].get('fire'))}      # a flame that flickers changes none either
        self.shape = {k: v for k, v in pixel.STAMP.items() if k in names or k not in s.objects}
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
    still = new.at.keys() == old.at.keys()                       # somebody took a new pose: light for every second picture is enough
    for i, m in new.at.items():
        if i not in old.at or i in new.own:
            continue
        d = m @ np.linalg.inv(old.at[i]) - np.eye(4) if abs(np.linalg.det(old.at[i])) > 1e-9 else np.zeros((4, 4))
        if np.abs(d[:3, :3]).max() > .06:                          # it turns or grows a lot
            return True
        still &= np.abs(m - old.at[i]).max() < 1e-5
    still &= new.shape == old.shape and len(new.light) == len(old.light) and np.allclose(new.light, old.light, rtol=.02, atol=1e-3)
    return not still and steps > 1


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
