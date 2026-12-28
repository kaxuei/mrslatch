"""The stage every pixel film stands on: lamps, fog, rain, loose bits, game people that move, and the camera."""
import importlib.util
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Vector as V

import pace
import pixel
from pixel import BAYER, TX, Skin, pal, slab

A = np.array
P = .012                                                       # one pixel outside: 12 mm
SM = lambda x: max(0., min(1., x)) ** 2 * (3 - 2 * max(0., min(1., x)))
N = lambda m: int(round(m / P))
GREY = pal('3c4558', '5d6779', '828d9a', 'aab3b8', 'd2d6d4')
WHITE = pal('5b6478', '8f99a8', 'c3cbd0', 'eceee8', 'ffffff')


def planks(w, h, colors, step=15, seed=1, cut=None, along=False, wear=.0):
    s = Skin(w, h, seed)
    a, b = (s.x, s.y) if along else (s.y, s.x)
    k = a // step
    r = np.random.default_rng(seed).random(400)
    grain = np.random.default_rng(seed + 1).random((400 * 3, 60))
    g = grain[(a + k * 7) % 1200, (b // 11 + k * 5) % 60]
    v = .45 + (r[k % 400] - .5) * .25 + (g - .5) * .22 + (s.blotch(10, seed) - .5) * .25 + .22 * (a % step == 0) - .42 * (a % step == step - 1)
    s.tone(np.clip(v, 0, 1), colors, .4)
    s.up = np.where(a % step == step - 1, 0, .55 + g * .4)
    if wear:
        bare = s.blotch(7, seed + 9) * .6 + s.blotch(3, seed + 4) * .4 > 1 - wear
        t = Skin(w, h, seed).tone(np.clip(v, 0, 1), pal('3d2a20', '6b4a35', '94704f'), .4)
        s.c[bare], s.up[bare] = t.c[bare], .1
    if cut is not None:
        s.a &= ~cut(s.x, s.y)
    return s


def lamp(at, to, size, power, color):
    d = bpy.data.lights.new('lamp', 'AREA' if size > .2 else 'POINT')
    d.energy, d.color = power, color
    if d.type == 'AREA':
        d.size = size
    else:
        d.shadow_soft_size = size
    o = bpy.data.objects.new('lamp', d)
    bpy.context.scene.collection.objects.link(o)
    o.location = at
    if to:
        o.rotation_euler = (V(to) - V(at)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = o.visible_glossy = False
    return o


def stones(w, h, colors, size, seed, gap=.16):
    s = Skin(w, h, seed)
    r = np.random.default_rng(seed)
    gx, gy = w // size + 3, h // size + 3
    j = r.random((gy, gx, 2)) * .8 + .1
    t = r.random((gy, gx))
    X, Y = s.x / size + 1, s.y / size + 1
    cx, cy = X.astype(int), Y.astype(int)
    best = np.full((h, w), 9.), np.full((h, w), 9.), np.zeros((h, w))
    a, b, k = best
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            ix, iy = np.clip(cx + dx, 0, gx - 1), np.clip(cy + dy, 0, gy - 1)
            d = np.hypot((X - ix - j[iy, ix, 0]) * .8, Y - iy - j[iy, ix, 1])
            near = d < a
            b = np.where(near, a, np.minimum(b, d))
            k = np.where(near, t[iy, ix], k)
            a = np.where(near, d, a)
    edge = b - a
    v = .35 + k * .35 + (edge > .34) * .10 + (s.blotch(5, seed) - .5) * .3 - .45 * (edge < gap)
    s.tone(np.clip(v, 0, 1), colors, .4)
    s.up = np.clip(edge * 2.2, 0, 1)
    s.edge = edge
    return s


def fence(w, h):
    s = Skin(w, h, 41)
    r = np.random.default_rng(4)
    k, x = s.x // 12, s.x % 12
    drop = (r.random(200) * 7 * (r.random(200) < .4))[k]
    gone = (r.random(200) < .10)[k]
    picket = (x < 8) & (s.y > drop + abs(x - 3.5) * 1.3) & ~gone
    rail = (abs(s.y - h * .30) < 2.6) | (abs(s.y - h * .72) < 2.6)
    v = .55 + (s.blotch(7, 3) - .5) * .4 + (r.random(200)[k] - .5) * .25 - .3 * (x == 7) + .2 * (x == 0) - .35 * (s.y / h > .85) - .25 * (rail & ~picket)
    s.tone(np.clip(v, 0, 1), GREY, .4)
    s.a &= picket | rail
    return s


def shine(name, rgb, at, size, power, turn=0., tilt=0., flat=False, steps=9, mask=None):
    """A sheet that only adds light: fog, beams, halos, after-images. rgb: how bright each spot is, 0 to 1."""
    h, w = rgb.shape[:2]
    if steps:
        y, x = np.mgrid[0:h, 0:w]
        rgb = np.floor(rgb * steps + BAYER[y % 4, x % 4].reshape(h, w, *[1] * (rgb.ndim - 2)) * .999) / steps
    im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    k = rgb if rgb.ndim == 3 else np.repeat(rgb[..., None], 3, 2)
    im.pixels.foreach_set(np.concatenate([k, np.ones((h, w, 1))], 2)[::-1].astype(np.float32).ravel())
    im.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    i, e, c, a, o = (t.nodes.new(f'ShaderNode{n}') for n in ('TexImage', 'Emission', 'BsdfTransparent', 'AddShader', 'OutputMaterial'))
    i.image, i.interpolation, i.extension = im, 'Closest' if steps else 'Linear', 'CLIP'
    e.inputs[1].default_value = power
    for x, y in ((i.outputs[0], e.inputs[0]), (e.outputs[0], a.inputs[0]), (c.outputs[0], a.inputs[1]), (a.outputs[0], o.inputs[0])):
        t.links.new(x, y)
    me = bpy.data.meshes.new(name)
    X, Z = size[0] / 2, size[1] / 2
    me.from_pydata([(-X, 0, -Z), (X, 0, -Z), (X, 0, Z), (-X, 0, Z)], [], [(0, 1, 2, 3)])
    me.uv_layers.new().data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler = at, (math.radians(tilt), 0, math.radians(turn))
    ob.visible_shadow = ob.visible_diffuse = False
    ob.visible_glossy = not flat
    return ob


def power(o, v):
    o.active_material.node_tree.nodes['Emission'].inputs[1].default_value = v


def cloud(w, h, seed, color, fade=lambda x, y: 1):
    s = Skin(w, h, seed)
    y, x = np.mgrid[0:h, 0:w]
    v = np.clip(s.blotch(46, seed) * .6 + s.blotch(20, seed + 1) * .3 + s.blotch(8, seed + 2) * .1 - .28, 0, 1) * 1.6
    return np.clip(v * fade(x / w, y / h), 0, 1)[..., None] * A(color)


class Bits:
    """Many small flat squares that can sit anywhere: rain, sparks, glass, splashes."""
    def __init__(self, name, n, color, glow, rough=.4):
        self.n = n
        me = self.me = bpy.data.meshes.new(name)
        me.from_pydata(np.zeros((n * 4, 3)).tolist(), [], np.arange(n * 4).reshape(-1, 4).tolist())
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (*color, 1), rough
        b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (*color, 1), glow
        me.materials.append(m)
        self.o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.o)
        self.o.visible_shadow = self.o.visible_diffuse = False

    def set(self, at, u, v):
        """at: middles, u and v: half sides, all (n, 3)."""
        q = np.zeros((self.n, 4, 3), np.float32)
        k = min(len(at), self.n)
        q[:k] = np.stack([at - u - v, at + u - v, at + u + v, at - u + v], 1)[:k]
        self.me.vertices.foreach_set('co', q.ravel())
        self.me.update()


class Actor:
    """A person as game pictures. pics: {pose: picture} from cutouts.sprites."""
    def __init__(self, stage, tag, pics, size=1., ghosts=(), color=(1, .26, .05)):
        self.stage, self.size = stage, size
        self.pics = {k: slab(f'{tag}_{k}', v, (0, 0, 0), .024, pixel=P, tile=.0009) for k, v in pics.items()}
        for o in self.pics.values():
            stage.only.objects.link(o)
        self.trail = {k: shine(f'{tag}_trail_{k}', pics[k].a.astype(float)[..., None] * A(color), (0, 0, 0), (pics[k].a.shape[1] * P, pics[k].a.shape[0] * P), .2, flat=True, steps=0) for k in ghosts}
        self.high = {k: v.a.shape[0] * P / 2 for k, v in pics.items()}
        self.hide()

    def hide(self):
        for o in (*self.pics.values(), *self.trail.values()):
            o.hide_render = True

    def show(self, pose, x, z=0., y=0., left=False, roll=0., turn=0.):
        self.hide()
        o = self.pics[pose]
        o.hide_render, o.location = False, (x, y, z)
        o.scale = (-self.size if left else self.size, 1, self.size)
        o.rotation_euler = (0, math.radians(roll), math.radians(turn))
        return o

    def ghost(self, pose, x, z=0., y=0., left=False, how=.2):
        o = self.trail[pose]
        o.hide_render, o.location, o.scale = False, (x, y + .03, z + self.high[pose] * self.size), (-self.size if left else self.size, 1, self.size)
        power(o, how)


def save(s, path):
    """Draws the picture. It gets its real name only when it is finished, so a film that was stopped never keeps half a picture."""
    import cv2
    part = f'{path}.part.png'
    s.render.image_settings.file_format, s.render.filepath = 'PNG', part
    bpy.ops.render.render(write_still=True)
    cv2.imwrite(part, (pixel.bloom(cv2.imread(part) / 255., .45, .70) * 255).round().astype(np.uint8))
    os.replace(part, path)


def graphics_card(s):
    """Uses the card if there is one. Without one nothing changes."""
    from core import pick_device
    kind, _ = pick_device(os.environ.get('CPU') == '1')
    if kind != 'CPU':
        s.cycles.device = 'GPU'
        if kind == 'OPTIX':
            s.cycles.denoiser = 'OPTIX'
    elif os.environ.get('THREADS'):                           # several workers share the cores instead of fighting over them
        s.render.threads_mode, s.render.threads = 'FIXED', int(os.environ['THREADS'])


class Stage:
    """One place. Fill in more() (pictures that need an empty scene), build() (the place) and at(t) (what happens)."""
    air = (.022, .034, .068)

    def __init__(self, w, h, spp):
        self.more()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = self.s = bpy.context.scene
        s.render.engine, s.cycles.samples, s.cycles.use_denoising = 'CYCLES', spp, True
        s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces, s.cycles.transparent_max_bounces = 4, 2, 2, 16
        s.cycles.sample_clamp_indirect, s.cycles.adaptive_threshold, s.cycles.use_light_tree = 4, .03, False
        s.cycles.denoising_quality, s.cycles.denoising_prefilter = 'HIGH', 'ACCURATE'      # costs almost nothing, and 6 rounds of light then look like 14
        graphics_card(s)
        s.render.use_persistent_data, s.render.resolution_x, s.render.resolution_y = True, w, h
        s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = 'AgX', 'AgX - Medium High Contrast', .25
        s.world = bpy.data.worlds.new('w')
        s.world.color = self.air
        self.only = bpy.data.collections.new('people')
        c = bpy.data.cameras.new('eyes')
        c.sensor_fit, c.sensor_height, c.clip_start, c.dof.use_dof = 'VERTICAL', 36, .02, True
        self.eyes = bpy.data.objects.new('eyes', c)
        s.collection.objects.link(self.eyes)
        s.camera = self.eyes
        self.r = np.random.default_rng(5)
        self.lamps = {}
        self.build()
        for m in bpy.data.materials:
            m.cycles.emission_sampling = 'NONE'

    def more(self):
        pass

    # ---- light ----
    def lamp(self, name, at, to, size, energy, color, people=False):
        o = lamp(at, to, size, energy, color)
        self.lamps[name] = (o, energy)
        if people:
            o.light_linking.receiver_collection = self.only
        return o

    def level(self, name, k):
        o, e = self.lamps[name]
        o.data.energy = e * k

    def rims(self, warm=(1, .74, .50), cold=(.50, .70, 1), face=40, tone=(.80, .84, 1), side=1):
        """Three small lamps only the people feel. They follow whoever matters."""
        self.lamp('warm', (0, 0, 1), None, .05, 1.9, warm, True)
        self.lamp('cold', (0, 0, 1), None, .05, 1.8, cold, True)
        self.lamp('face', (-1.2, -2.6, 2.2), (0, 0, 1), .8, face, tone, True)
        self.side = side

    def follow(self, x, y=0., z=0.):
        k = self.side
        self.lamps['warm'][0].location, self.lamps['cold'][0].location = (x + .46 * k, y - .09, z + 1.25), (x - .50 * k, y - .10, z + 1.45)
        self.lamps['face'][0].location.x = x - 1.2

    # ---- weather ----
    def rain(self, rows, box=(-4, 8), wind=.10, n=420):
        self.wet = Bits('rain', n, (.62, .74, .95), .45), Bits('splash', 240, (.70, .80, .95), .7)
        self.drops, self.rows, self.box, self.wind = self.r.random((n, 4)), A(rows), box, wind

    def weather(self, t):
        d, n = self.drops, len(self.drops)
        z = 5.4 - ((d[:, 2] * 5.6 + t * (5.2 + d[:, 3] * 2)) % 5.6)
        y = self.rows[(d[:, 1] * len(self.rows)).astype(int)] + (d[:, 1] * 37 % 1) * .4
        x = self.box[0] + d[:, 0] * self.box[1] + z * self.wind
        long = .062 + .07 * d[:, 3]
        self.wet[0].set(np.stack([x, y, z], 1), np.tile([.0032, 0, 0], (n, 1)), np.stack([long * self.wind, 0 * x, long], 1))
        k, q = np.floor(t * 6 + d[:80, 3]) + 1, (t * 6 + d[:80, 3]) % 1
        px, py = self.box[0] + ((d[:80, 0] * 7 + k * 2.399) % 1) * self.box[1], self.rows.min() * .6 + ((d[:80, 1] * 5 + k * 1.618) % 1) * 2.6
        at = np.concatenate([np.stack([px + s * (.010 + q * .035), py, .012 + np.sin(q * math.pi) * (.045 if s == 0 else .024)], 1) for s in (-1, 0, 1)])
        self.wet[1].set(at, np.tile([.004, 0, 0], (240, 1)), np.tile([0, 0, .004], (240, 1)))

    # ---- loose pieces ----
    def fall(self, p, v, T, drag=.6, floor=.012, g=4.6):
        k = (1 - math.exp(-drag * T)) / drag
        q = p + v * k
        q[:, 2] -= g * T * T
        lie = q[:, 2] < floor
        hit = np.maximum((v[:, 2] + np.sqrt(np.maximum(v[:, 2] ** 2 + 4 * g * (p[:, 2] - floor), 0))) / (2 * g), .02)
        rest = p + v * ((1 - np.exp(-drag * hit)) / drag + np.minimum(np.maximum(T - hit, 0), .25) * .35)[:, None]
        rest[:, 2] = floor
        return np.where(lie[:, None], rest, q), lie

    def scraps(self, name, n, color, at, spread, speed, glow=0., big=3, g=1.6, drag=2.4, seed=1):
        """Paper, dust, confetti: scraps[name](T) puts them where they are T seconds after they came loose."""
        r = np.random.default_rng(seed)
        b = Bits(name, n, color, glow, .7)
        p, v = A(at) + r.normal(0, 1, (n, 3)) * A(spread), r.normal(0, 1, (n, 3)) * A(speed[0]) + A(speed[1])
        size, a0, w = r.integers(1, big + 1, (n, 2)) * P * .5, r.uniform(0, 7, n), r.normal(0, 7, n)

        def put(T, shift=(0, 0, 0)):
            b.o.hide_render = T <= 0
            if T <= 0:
                return
            q, lie = self.fall(p + A(shift), v, T, drag, .012, g)
            t = np.where(lie, .5, T)
            a, e = a0 + w * t, np.abs(np.cos(a0 * 2 + w * .8 * t)) * .8 + .2
            b.set(q, np.stack([np.cos(a), .3 * np.sin(a), np.sin(a)], 1) * size[:, :1] * e[:, None], np.stack([-np.sin(a), .3 * np.cos(a), np.cos(a)], 1) * size[:, 1:])
        return put

    # ---- camera ----
    def look(self, at, to, lens=50, stop=4., roll=0., focus=None, shake=0., t=0.):
        c = self.eyes.data
        c.lens, c.dof.aperture_fstop = lens, stop
        r = np.random.default_rng(int(t * 24) + 3)
        j = V(r.normal(0, 1, 3) * shake) if shake else V((0, 0, 0))
        at, to = V(at) + j, V(to) + j * .7
        c.dof.focus_distance = focus or (to - at).length
        self.eyes.location = at
        q = (to - at).to_track_quat('-Z', 'Y').to_euler()
        q.rotate_axis('Z', math.radians(roll + (r.normal() * shake * 14 if shake else 0)))
        self.eyes.rotation_euler = q

    def draw(self, path):
        save(self.s, path)


def slash(name, color, size, a=200, b=340, wide=.30):
    """The bright arc a fast swing leaves behind."""
    y, x = np.mgrid[0:120, 0:120] / 60. - 1
    r, an = np.hypot(x, y), np.degrees(np.arctan2(-y, x)) % 360
    k = np.clip((an - a) / (b - a), 0, 1)
    v = np.clip(1 - np.abs(r - .78) / (wide * k * .6 + .004), 0, 1) * ((an > a) & (an < b)) * k
    return shine(name, np.clip(v * 1.4, 0, 1)[..., None] * A(color), (0, 0, 0), (size, size), 2.4, flat=True, steps=4)


def main():
    """python stage.py episodes/film.py out.png width height samples second...        pictures
    python stage.py episodes/film.py frames/%04d.png width height samples from to worker workers [every]        a film"""
    spec = importlib.util.spec_from_file_location('film', sys.argv[1])
    film = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(film)
    out, size, rest = sys.argv[2], tuple(map(int, sys.argv[3:6])), sys.argv[6:]
    now = [None, None]

    def picture(t, path):
        for a, b, place, name in film.SHOTS:
            if a - 1e-6 <= t < b - 1e-6:
                if now[0] is not place:
                    now[0] = None
                    now[1] = None
                    now[:] = place, place(*size)
                clock = getattr(film, 'PACE', None)                # slow and fast moments (pace.py)
                pace.NOW[0] = t
                getattr(now[1], name)(clock.picture(t) - clock.picture(a) if clock else t - a)
                now[1].draw(path)
                return
    T = time.time()
    if '%' in out:
        a, b, i, n, every = float(rest[0]), film.SHOTS[-1][1] if rest[1] == 'end' else float(rest[1]), int(rest[2]), int(rest[3]), int(rest[4]) if len(rest) > 4 else 1
        os.makedirs(os.path.dirname(out), exist_ok=True)
        for k, f in enumerate(range(round(a * 24), round(b * 24), every)):
            if k % n == i and not os.path.exists(out % f):
                picture(f / 24, out % f)
        print('done', round(time.time() - T, 1), flush=True)
    else:
        for t in rest:
            T = time.time()
            picture(float(t), out.replace('.png', f'_{float(t):05.2f}.png'))
            print(t, round(time.time() - T, 1), flush=True)


if __name__ == '__main__':
    sys.modules['stage'] = sys.modules['__main__']
    main()
