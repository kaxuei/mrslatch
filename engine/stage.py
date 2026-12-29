"""The stage every pixel film stands on: lamps, fog, rain, loose bits, game people that move, and the camera."""
import importlib.util
import math
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import bpy
import numpy as np
from mathutils import Vector as V

import between
import cutouts
import light
import pace
import pixel
import spare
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


def wet(o):
    """A film of water on top: it mirrors the lamps and whoever stands there."""
    b = next(n for n in o.active_material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for k, v in (('Coat Weight', 1.), ('Coat IOR', 2.2), ('Coat Roughness', .06)):
        b.inputs[k].default_value = v
    return o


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
    steps = steps or 10                                        # light falls off in steps, like everything else
    if rgb.ndim == 3:
        rgb = pixel.deep(rgb, 1.5)
    if steps:
        y, x = np.mgrid[0:h, 0:w]
        v = rgb.max(2) if rgb.ndim == 3 else rgb               # the brightness goes in steps, the color stays; only the border between two steps is dotted
        u = np.sqrt(np.maximum(v, 0)) * steps                  # small steps where it is faint, so the rim never shows as a disc
        q = np.floor(u)
        k = ((q + (np.clip((u - q - .3) / .7, 0, 1) > BAYER[y % 4, x % 4] * .98 + .01)) / steps) ** 2 / np.maximum(v, 1e-6)
        rgb = rgb * (k[..., None] if rgb.ndim == 3 else k)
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
    ob['air'] = 1                                          # only light: it is never in front of anything
    return ob


def power(o, v):
    pixel.stamp(f'power {o.name}', round(float(v), 2))
    o.active_material.node_tree.nodes['Emission'].inputs[1].default_value = v


def cloud(w, h, seed, color, fade=lambda x, y: 1):
    s = Skin(w, h, seed)
    y, x = np.mgrid[0:h, 0:w]
    v = np.clip(s.blotch(46, seed) * .6 + s.blotch(20, seed + 1) * .3 + s.blotch(8, seed + 2) * .1 - .28, 0, 1) * 1.6
    return np.clip(v * fade(x / w, y / h), 0, 1)[..., None] * A(color)


def low(z, h):
    """The fade of a sheet of mist with its middle at height z: thin at the top, gone where it meets the ground."""
    return lambda x, y: np.clip(y * 1.5, 0, 1) * np.clip(((z + h / 2) / h - .01 - y) * 5, 0, 1)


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
        pixel.stamp(self.o.name, q)
        self.me.vertices.foreach_set('co', q.ravel())
        self.me.update()

    def put(self, at, w, h, roll=0.):
        """Upright and facing us. at: middles (n, 3), w and h: half width and half height, roll: how far each one is turned."""
        w, h, r = (np.broadcast_to(np.asarray(q, float), len(at)) for q in (w, h, roll))
        c, s, o = np.cos(r), np.sin(r), np.zeros(len(at))
        self.set(np.asarray(at, float), np.stack([c * w, o, s * w], 1), np.stack([-s * h, o, c * h], 1))


def breath(s):
    """Breathing out: everything above the belt one pixel lower."""
    y = np.flatnonzero(s.a.any(1))
    k = (y[0] + y[-1]) // 2
    t = Skin(s.w, s.h, 1)
    for q in ('c', 'a', 'n', 'glow', 'up', 'rough'):
        v = getattr(s, q)
        if v is not None:
            v = v.copy()
            v[1:k + 1] = v[:k].copy()
            v[0] = 0
            setattr(t, q, v)
    return t


class Actor:
    """A person as game pictures. pics: {pose: picture} from cutouts.sprites."""
    def __init__(self, stage, tag, pics, size=1., fast={}, pixel=cutouts.FINE):
        """fast: {pose: (right, up)}, the poses that are hit so fast that they leave streaks. They are shown as pose~"""
        self.stage, self.size, self.beat = stage, size, sum(map(ord, tag)) * .37 % 3
        pose = lambda k: pics[k].small()                       # read when it is needed, then it lives in the room and nowhere else
        pics_ = {k: lambda k=k: pose(k) for k in pics}
        pics_ |= {f'{k}~': lambda k=k, d=d: cutouts.smear(pose(k), *d) for k, d in fast.items()}      # streaks, and breathing out
        pics_ |= {k + '+': lambda k=k: breath(pose(k)) for k in pics if not k[-1].isdigit() and k[-1] != '!'}
        self.tag, self.pixel, self.drawn, self.made = tag, pixel, pics_, {}      # a picture becomes a thing in the room the first time it is needed
        self.out = None

    def __contains__(self, pose):
        return pose in self.drawn

    def thing(self, pose):
        if pose not in self.made:
            s = self.drawn[pose]
            o = self.made[pose] = slab(f'{self.tag}_{pose}', s() if callable(s) else s, (0, 0, 0), .024, pixel=self.pixel, tile=.0009)
            self.stage.only.objects.link(o)
            o['who'] = self.tag
        return self.made[pose]

    def hide(self):
        if self.out:
            self.out.hide_render = True
        self.out = None

    def show(self, pose, x, z=0., y=0., left=False, roll=0., turn=0.):
        self.hide()
        t = pace.now(0.) + self.beat
        alive = pose + '!' if t % 3.4 < .13 else pose + '+' if t % 2.9 < 1.25 else pose          # blink, breathe out
        o = self.out = self.thing(alive if alive in self.drawn else pose)
        o.hide_render, o.location = False, (x, y, z)
        o.scale = (-self.size if left else self.size, 1, self.size)
        o.rotation_euler = (0, math.radians(roll), math.radians(turn))
        return o


def save(a, path, Z=None, view=None, sky=None, place=None, glare=0., bent=()):
    """a: 0 to 255. Rain, the glow around bright things, and into the folder. It gets its real name only when it is finished, so a stopped film never keeps half a picture."""
    import cv2
    if sky:
        a = between.rain(a, Z, view, sky)
    if bent:
        import fire
        a = fire.bend(a, Z, view, bent)
    a = pixel.bloom(a / 255., .45, .70)
    if place is not None and place.colors:
        a = pixel.grade(a, *place.colors)
    if glare > .01:                                            # a blow lights up everything for a moment
        a = np.clip(a * (1 + 1.6 * glare) + np.array((.16, .24, .32)) * glare, 0, 1)
    cv2.imwrite(path + '.part.png', (a * 255).round().astype(np.uint8))
    pixel.settle(path + '.part.png', path)


def drops(d, t, rows, box, wind, fall=5.6, slow=1.):
    """Where the rain is. d: four random numbers for each drop."""
    T = t * slow
    z = 5.4 - ((d[:, 2] * fall + T * (5.2 + d[:, 3] * 2)) % fall)
    y = rows[(d[:, 1] * len(rows)).astype(int)] + (d[:, 1] * 37 % 1) * .4
    at = np.stack([box[0] + d[:, 0] * box[1] + z * wind, y, z], 1)
    e = d[:110]                                                # small crowns where drops land
    k, q = np.floor(T * 5 + e[:, 3]) + 1, (T * 5 + e[:, 3]) % 1
    hits = np.stack([box[0] + ((e[:, 0] * 7 + k * 2.399) % 1) * box[1], rows.min() * .6 + ((e[:, 1] * 5 + k * 1.618) % 1) * 2.6, 0 * q + .012], 1)
    return dict(at=at, long=(.075 + .085 * d[:, 3]) * slow + .008, lean=wind, hits=hits, when=q)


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
    sky = None                                                 # the rain of this moment
    burst = 0.                                                 # how much a blow lights everything up right now
    bent = ()                                                  # hot air and pressure waves right now (fire.bend)
    mood = 1.45, 1.2, .8                                       # deep shadows, strong lamp colors, how bright the middle is (light.mood)
    colors = None                                              # shadows, middle, light, how strong (pixel.grade)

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

    def rims(self, warm=(1, .74, .50), cold=(.50, .70, 1), face=62, tone=(.80, .84, 1), side=1):
        """Three small lamps only the people feel. They follow whoever matters."""
        self.lamp('warm', (0, 0, 1), None, .05, 3.0, warm, True)
        self.lamp('cold', (0, 0, 1), None, .05, 2.8, cold, True)
        self.lamp('face', (-1.2, -2.6, 2.2), (0, 0, 1), .8, face, tone, True)
        self.side = side

    def follow(self, x, y=0., z=0.):
        k = self.side
        self.lamps['warm'][0].location, self.lamps['cold'][0].location = (x + .46 * k, y - .09, z + 1.25), (x - .50 * k, y - .10, z + 1.45)
        self.lamps['face'][0].location.x = x - 1.2

    # ---- weather ----
    def rain(self, rows, box=(-4, 8), wind=.10, n=420):
        self.drops, self.rows, self.box, self.wind = self.r.random((n, 4)), A(rows), box, wind

    def weather(self, t):
        self.sky = drops(self.drops, t, self.rows, self.box, self.wind)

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



def slash(name, color, size, a=200, b=340, wide=.30):
    """The bright arc a fast swing leaves behind."""
    y, x = np.mgrid[0:120, 0:120] / 60. - 1
    r, an = np.hypot(x, y), np.degrees(np.arctan2(-y, x)) % 360
    k = np.clip((an - a) / (b - a), 0, 1)
    v = np.clip(1 - np.abs(r - .78) / (wide * k * .6 + .004), 0, 1) * ((an > a) & (an < b)) * k
    return shine(name, np.clip(v * 1.4, 0, 1)[..., None] * A(color), (0, 0, 0), (size, size), 2.4, flat=True, steps=4)


CHUNK = int(os.environ.get('CHUNK', 36))                                                     # one worker takes this many pictures in a row


def main():
    """python stage.py episodes/film.py out.png width height samples second...        pictures
    python stage.py episodes/film.py frames/%04d.png width height samples from to    a film; start it several times and they share the work"""
    spec = importlib.util.spec_from_file_location('film', sys.argv[1])
    film = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(film)
    out, size, rest = sys.argv[2], tuple(map(int, sys.argv[3:6])), sys.argv[6:]
    clock, now = getattr(film, 'PACE', None), [None, None, None]    # slow and fast moments (pace.py)

    def moment(t):
        """Puts everything where it is at second t."""
        a, _, place, name = next(q for q in film.SHOTS if q[0] - 1e-6 <= t < q[1] - 1e-6)
        if now[0] is not place:
            now[:] = None, None, None
            pixel.STAMP.clear()
            pace.NOW[0] = None
            now[:2] = place, place(*size)
            now[2] = light.Eye(now[1].s, now[1].mood)
        pace.NOW[0], now[1].burst, now[1].bent = t, 0., []
        getattr(now[1], name)(clock.picture(t) - clock.picture(a) if clock else t - a)
        return between.View(now[1].s), dict(sky=now[1].sky, place=now[1], glare=now[1].burst, bent=now[1].bent)

    writer, busy = ThreadPoolExecutor(1), []

    def later(*a, **k):
        """Rain, glow and the file, while the next picture is already being painted."""
        busy.append(writer.submit(save, *a, **k))
        while len(busy) > 2:
            busy.pop(0).result()

    def take(frames):
        last, wait, drawn = None, [], 0
        for n, i in enumerate(frames):
            v, more = moment(i / 24)
            eye = now[2]
            q = eye.see(v)
            if last and n < len(frames) - 1 and not between.must_draw(last[1].view, v, len(wait) + 1):
                wait.append((i, v, q, more))
                continue
            this = i, eye.light(v, q, last and last[1], 1 if last else 2)      # the first one has no picture before it to lean on
            drawn += 1
            for j, u, p, m in wait:
                a, Z = eye.picture(u, p, light.mix(p[2], u, last[1], this[1], (j - last[0]) / (i - last[0])))
                later(a, out % j, Z, u, **m)
            a, Z = eye.picture(v, q, this[1].L)
            later(a, out % i, Z, v, **more)
            last, wait = this, []
        while busy:
            busy.pop(0).result()
        return drawn

    if '%' not in out:
        for t in rest:
            T = time.time()
            v, more = moment(float(t))
            q = now[2].see(v)
            a, Z = now[2].picture(v, q, now[2].light(v, q, None, 3).L)
            save(a, out.replace('.png', f'_{float(t):05.2f}.png'), Z, v, **more)
            print(t, round(time.time() - T, 1), flush=True)
        return
    folder, (a, b) = os.path.dirname(out), (float(rest[0]), film.SHOTS[-1][1] if rest[1] == 'end' else float(rest[1]))
    os.makedirs(folder, exist_ok=True)
    jobs = []
    for x, y, place, _ in film.SHOTS:
        f = [i for i in range(math.ceil(x * 24 - 1e-4), math.ceil(y * 24 - 1e-4)) if round(a * 24) <= i < round(b * 24)]
        n = max(1, round(len(f) / CHUNK))
        jobs += [(place.__name__, [int(i) for i in q]) for q in np.array_split(f, n) if len(q)]
    while True:
        left = [q for q in jobs if not all(os.path.exists(out % i) for i in q[1]) and not os.path.exists(f'{folder}/{q[1][0]:04d}.taken')]
        left.sort(key=lambda q: now[0] is None or q[0] != now[0].__name__)      # stay in the same place as long as possible
        if not left:
            break
        if now[0] is not None and left[0][0] != now[0].__name__:
            sys.exit(7)                                                # the next place needs its own 2 to 3 GB: film.py starts a fresh program for it
        try:
            f = os.open(f'{folder}/{left[0][1][0]:04d}.taken', os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(f, spare.who().encode())
            os.close(f)
        except FileExistsError:
            continue
        T = time.time()
        drawn = take(left[0][1])
        print(f'{left[0][0]} {left[0][1][0]}-{left[0][1][-1]}: light drawn for {drawn} of {len(left[0][1])}, {time.time() - T:.0f} s', flush=True)


if __name__ == '__main__':
    sys.modules['stage'] = sys.modules['__main__']
    try:
        main()
    except Exception as e:
        if isinstance(e, MemoryError) or 'nsufficient memory' in str(e) or 'ut of memory' in str(e):
            print('no memory left:', e, flush=True)
            sys.exit(9)                                            # film.py gives its pictures to the others
        raise
