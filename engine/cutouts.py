"""Turns real free objects (Poly Haven, CC0) and our own people into flat pixel pictures."""
import hashlib
import json
import math
import os
import urllib.request
import bpy
import numpy as np
from mathutils import Vector as V
from pixel import BAYER, TX, Skin

HERE = os.path.dirname(os.path.abspath(__file__))
SHELF, CACHE = f'{HERE}/assets/objects', f'{HERE}/work/cache/cuts'


def fetch(name):
    d = f'{SHELF}/{name}'
    if os.path.exists(f'{d}/done'):
        return open(f'{d}/done').read()
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=60).read()
    q = json.loads(get(f'https://api.polyhaven.com/files/{name}'))['blend']['1k']['blend']
    os.makedirs(d, exist_ok=True)
    main = f'{d}/{name}.blend'
    for path, u in [(main, q['url'])] + [(f'{d}/{k}', v['url']) for k, v in q.get('include', {}).items()]:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'wb').write(get(u))
    open(f'{d}/done', 'w').write(main)
    return main


def few_colors(c, a, n=28, dither=.05, seed=0):
    """Brings a picture down to n colors, the way pixel art is painted."""
    p = c[a]
    r = np.random.default_rng(seed)
    k = p[r.choice(len(p), min(n, len(p)), False)].copy()
    q = p[r.choice(len(p), min(6000, len(p)), False)]
    for _ in range(14):
        i = ((q[:, None] - k[None]) ** 2).sum(2).argmin(1)
        for j in range(len(k)):
            if (i == j).any():
                k[j] = q[i == j].mean(0)
    H, W = a.shape
    y, x = np.mgrid[0:H, 0:W]
    v = c + (BAYER[y % 4, x % 4][..., None] - .5) * dither
    out = np.zeros_like(c)
    for y0 in range(0, H, 32):
        b = v[y0:y0 + 32].reshape(-1, 1, 3)
        out[y0:y0 + 32] = k[((b - k[None]) ** 2).sum(2).argmin(1)].reshape(-1, W, 3)
    return out


def shoot(objs, turn, nod, pixel, key, zoom=1., light=1., colors=28):
    """An even-lit picture straight from the front, one sample point per pixel."""
    s = bpy.context.scene
    bpy.context.view_layer.update()
    R = np.array([[math.cos(math.radians(turn)), -math.sin(math.radians(turn)), 0], [math.sin(math.radians(turn)), math.cos(math.radians(turn)), 0], [0, 0, 1]])
    root = bpy.data.objects.new('root', None)
    s.collection.objects.link(root)
    for o in objs:
        if o.parent is None:
            o.parent = root
    root.rotation_euler, root.scale = (math.radians(nod), 0, math.radians(turn)), (zoom,) * 3
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = np.concatenate([np.array([(o.matrix_world @ V(b))[:] for b in o.evaluated_get(dg).bound_box]) for o in objs if o.type == 'MESH'])
    lo, hi = pts.min(0), pts.max(0)
    W, H = int((hi[0] - lo[0]) / pixel) + 3, int((hi[2] - lo[2]) / pixel) + 3
    s.render.engine, s.cycles.samples, s.cycles.use_denoising, s.render.film_transparent = 'CYCLES', 48, False, True
    s.cycles.filter_width = .01
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100
    s.view_settings.view_transform, s.view_settings.look = 'Standard', 'None'
    c = bpy.data.cameras.new('cut')
    c.type, c.ortho_scale, c.clip_end = 'ORTHO', max(W, H) * pixel, 100
    co = bpy.data.objects.new('cut', c)
    s.collection.objects.link(co)
    s.camera, co.location, co.rotation_euler = co, ((lo[0] + hi[0]) / 2, lo[1] - 5, (lo[2] + hi[2]) / 2), (math.pi / 2, 0, 0)
    w = s.world or bpy.data.worlds.new('w')
    s.world, w.color = w, (.55 * light,) * 3
    l = bpy.data.lights.new('l', 'SUN')
    l.energy, l.angle = 2.2 * light, .3
    lo_ = bpy.data.objects.new('l', l)
    s.collection.objects.link(lo_)
    lo_.rotation_euler = V((.45, .8, -.75)).to_track_quat('-Z', 'Y').to_euler()
    f = f'{CACHE}/{key}.png'
    s.render.image_settings.file_format, s.render.image_settings.color_mode, s.render.filepath = 'PNG', 'RGBA', f
    bpy.ops.render.render(write_still=True)
    from PIL import Image
    a = np.asarray(Image.open(f)).astype(float) / 255
    os.remove(f)
    m = a[..., 3] > .5
    c = few_colors(np.clip(a[..., :3] / np.maximum(a[..., 3:], .01), 0, 1), m, colors)
    ys, xs = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0))
    q = np.s_[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    np.savez_compressed(f'{CACHE}/{key}.npz', c=c[q], a=m[q])


def skin_of(key):
    q = np.load(f'{CACHE}/{key}.npz')
    s = Skin(q['a'].shape[1], q['a'].shape[0], 1)
    s.c, s.a = q['c'], q['a']
    lum = s.c.mean(2)
    s.up = lum * .7 + s.r.random(lum.shape) * .3
    return s


def cut(name, turn=0, nod=0, size=None, wide=None, part=None, pixel=TX, light=1., colors=28):
    """name: a Poly Haven object. size: its height in metres, wide: its width (neither keeps the real one). part: only pieces with this in their name."""
    key = f'{name}_{hashlib.md5(repr((turn, nod, size, wide, part, pixel, light, colors, 3)).encode()).hexdigest()[:8]}'
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(f'{CACHE}/{key}.npz'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(fetch(name)) as (a, b):
            b.objects = a.objects
        objs = [o for o in b.objects if o and (o.type != 'MESH' or not part or part in o.name)]
        for o in objs:
            bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        zoom = 1.
        if size or wide:
            q = np.ptp(np.concatenate([np.array([(o.matrix_world @ V(b))[:] for b in o.bound_box]) for o in objs if o.type == 'MESH']), axis=0)
            zoom = size / q[2] if size else wide / q[0]
        shoot(objs, turn, nod, pixel, key, zoom, light, colors)
    return skin_of(key)


def cut_person(tag, make, pixel=TX, colors=40):
    """make(): builds and poses one person in an empty scene and gives the objects back."""
    key = f'person_{tag}'
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(f'{CACHE}/{key}.npz'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        shoot(make(), 0, 0, pixel, key, colors=colors)
    return skin_of(key)
