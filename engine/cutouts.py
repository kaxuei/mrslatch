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


def few_colors(c, a, n=28, dither=.05, seed=0, k=None):
    """Brings a picture down to n colors, the way pixel art is painted."""
    p = c[a]
    r = np.random.default_rng(seed)
    known = k is not None
    k = k if known else p[r.choice(len(p), min(n, len(p)), False)].copy()
    q = p[r.choice(len(p), min(6000, len(p)), False)]
    for _ in range(0 if known else 14):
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
    return out if not known else (out, k)


def faces_pass(s, f):
    """The same picture again, but each pixel says which way the surface looks."""
    m = bpy.data.materials.get('faces') or bpy.data.materials.new('faces')
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    g, a, b = t.nodes.new('ShaderNodeNewGeometry'), t.nodes.new('ShaderNodeVectorMath'), t.nodes.new('ShaderNodeSeparateXYZ')
    c, e, o = t.nodes.new('ShaderNodeCombineXYZ'), t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeOutputMaterial')
    a.operation = 'MULTIPLY_ADD'
    a.inputs[1].default_value, a.inputs[2].default_value = (.5, -.5, .5), (.5, .5, .5)
    for x, y in ((g.outputs['Normal'], a.inputs[0]), (a.outputs[0], b.inputs[0]), (b.outputs[0], c.inputs[0]), (b.outputs[2], c.inputs[1]), (b.outputs[1], c.inputs[2]), (c.outputs[0], e.inputs[0]), (e.outputs[0], o.inputs[0])):
        t.links.new(x, y)
    v, old, spp = bpy.context.view_layer, s.view_settings.view_transform, s.cycles.samples
    v.material_override, s.view_settings.view_transform, s.cycles.samples, s.render.filepath = m, 'Raw', 8, f
    bpy.ops.render.render(write_still=True)
    v.material_override, s.view_settings.view_transform, s.cycles.samples = None, old, spp
    from PIL import Image
    q = np.asarray(Image.open(f)).astype(float)[..., :3] / 255
    os.remove(f)
    return q


def keep(path, **q):
    """Saved in one step, so two workers can never read half a file."""
    tmp = f'{path[:-4]}_{os.getpid()}.npz'
    np.savez_compressed(tmp, **q)
    os.replace(tmp, path)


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
    f = f'{CACHE}/{key}_{os.getpid()}.png'
    s.render.image_settings.file_format, s.render.image_settings.color_mode, s.render.filepath = 'PNG', 'RGBA', f
    bpy.ops.render.render(write_still=True)
    from PIL import Image
    a = np.asarray(Image.open(f)).astype(float) / 255
    os.remove(f)
    n = faces_pass(s, f)
    m = a[..., 3] > .5
    c = few_colors(np.clip(a[..., :3] / np.maximum(a[..., 3:], .01), 0, 1), m, colors)
    ys, xs = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0))
    q = np.s_[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    keep(f'{CACHE}/{key}.npz', c=c[q], a=m[q], n=n[q])


def skin_of(key):
    q = np.load(f'{CACHE}/{key}.npz')
    s = Skin(q['a'].shape[1], q['a'].shape[0], 1)
    s.c, s.a, s.n = q['c'], q['a'], q['n']
    lum = s.c.mean(2)
    s.up = lum * .7 + s.r.random(lum.shape) * .3
    return s


def cut(name, turn=0, nod=0, size=None, wide=None, part=None, pixel=TX, light=1., colors=28):
    """name: a Poly Haven object. size: its height in metres, wide: its width (neither keeps the real one). part: only pieces with this in their name."""
    key = f'{name}_{hashlib.md5(repr((turn, nod, size, wide, part, pixel, light, colors, 4)).encode()).hexdigest()[:8]}'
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
    key = f'person_{tag}_n'
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(f'{CACHE}/{key}.npz'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        shoot(make(), 0, 0, pixel, key, colors=colors)
    return edged(skin_of(key))


def edged(s):
    """The outline turns sideways and a little lighter, so the lamps next to a person draw a thin line of light around them."""
    a = np.pad(s.a, 1)
    in_, light = a[1:-1, 1:-1], np.clip(s.c.mean(2, keepdims=True) * 2.2, 0, 1) * .65 + .35
    warm, cold = np.array((1, .74, .42)), np.array((.50, .72, 1))
    for m, n, c, g in ((in_ & ~a[1:-1, 2:], (.97, .54, .66), cold, .24), (in_ & ~a[:-2, 1:-1], (.50, .92, .76), warm, .32), (in_ & ~a[1:-1, :-2], (.03, .54, .66), warm, .32)):
        s.c[m] = np.clip(s.c[m] * .40 + c * light[m] * .60, 0, 1)
        s.glow[m] = np.maximum(s.glow[m], g)
        if s.n is not None:
            s.n[m] = n
    s.rim = True                                               # pixel.slab
    return s


def smear(s, dx, dy=0, long=26):
    """One picture of a very fast move: the colors stay behind as streaks. dx, dy: where the move goes (right, up)."""
    H, W = s.a.shape
    t = Skin(W + 2 * long, H, 1)
    t.a[:], t.n = False, None if s.n is None else np.full((H, W + 2 * long, 3), (.5, .5, 1.))
    r = np.repeat(np.random.default_rng(4).random(H // 3 + 1) ** .8, 3)[:H]
    for j in range(long):
        y, x = np.nonzero(s.a & (r[:, None] * long >= j))
        Y, X = y + round(dy * j), x + long - round(dx * j)
        ok = (Y >= 0) & (Y < H)
        y, x, Y, X = y[ok], x[ok], Y[ok], X[ok]
        new = ~t.a[Y, X]
        y, x, Y, X = y[new], x[new], Y[new], X[new]
        t.a[Y, X], t.c[Y, X], t.up[Y, X], t.glow[Y, X] = True, s.c[y, x] * (1 - .45 * j / long), s.up[y, x], np.maximum(s.glow[y, x], .10 * (j > 0))
        if s.n is not None:
            t.n[Y, X] = s.n[y, x]
    return t


OPEN = ('open', 'wide', 'fear', 'half', 'aside', 'aback', 'wet', 'squint')          # eyes that blink
BOX = (1.30, 1.72)                                           # how wide and how high the picture of a person is, in metres


def sprites(tag, make, poses, pixel, colors=44, sun=(.5, .75, -.8), faces=True, far=True):
    """Many poses of one person as flat pixel pictures that still know their shape. poses: {name: (pose, face)}.
    Whoever stands still also gets a picture with closed eyes, called name!
    far: seen from far away, so the eyes are only a dark pupil. For a shot from close by: far=False, half the pixel size, and the same pixel for Actor."""
    poses = {**poses, **{k + '!': (p, {**f, 'eye': 'shut'}) for k, (p, f) in poses.items() if not k[-1].isdigit() and f.get('eye') in OPEN}}
    os.makedirs(CACHE, exist_ok=True)
    key = {k: f'{CACHE}/{tag}_{hashlib.md5(repr((k, q, pixel, colors, sun, open(HERE + "/folk.py").read())).encode()).hexdigest()[:10]}.npz' for k, q in poses.items()}
    if not all(os.path.exists(f) for f in key.values()):
        from PIL import Image
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s, p = bpy.context.scene, make()
        p.far = far
        W, H = round(BOX[0] / pixel), round(BOX[1] / pixel)
        s.render.engine, s.cycles.samples, s.cycles.use_denoising, s.render.film_transparent = 'CYCLES', 24, False, True
        s.cycles.filter_width, s.render.resolution_x, s.render.resolution_y = .35, W, H
        s.render.use_persistent_data = True
        s.view_settings.view_transform = 'Standard'
        c = bpy.data.cameras.new('cut')
        c.type, c.ortho_scale = 'ORTHO', max(W, H) * pixel
        co = bpy.data.objects.new('cut', c)
        s.collection.objects.link(co)
        s.camera, co.location, co.rotation_euler = co, (0, -6, H * pixel / 2), (math.pi / 2, 0, 0)
        s.world = bpy.data.worlds.new('w')
        s.world.color = (.80,) * 3
        l = bpy.data.lights.new('l', 'SUN')
        l.energy, l.angle = 1.5, 0
        lo = bpy.data.objects.new('l', l)
        s.collection.objects.link(lo)
        lo.rotation_euler = V(sun).to_track_quat('-Z', 'Y').to_euler()
        s.render.image_settings.file_format, s.render.image_settings.color_mode = 'PNG', 'RGBA'
        k = None
        for name, (pose, face) in poses.items():
            p.look_like(**face)
            p.pose(**pose)
            f = f'{CACHE}/{tag}_{os.getpid()}.png'
            s.render.filepath = f
            bpy.ops.render.render(write_still=True)
            a = np.asarray(Image.open(f)).astype(float) / 255
            n = faces_pass(s, f)
            m = a[..., 3] > .5
            q = np.clip(a[..., :3] / np.maximum(a[..., 3:], .01), 0, 1)
            if k is None:
                x, r = q[m], np.random.default_rng(1)
                k = x[r.choice(len(x), colors, False)].copy()
                for _ in range(16):
                    i = ((x[:, None] - k[None]) ** 2).sum(2).argmin(1)
                    k = np.array([x[i == j].mean(0) if (i == j).any() else k[j] for j in range(colors)])
            c_, _ = few_colors(q, m, dither=.03, k=k)
            keep(key[name], c=c_, a=m, n=n)
    out = {}
    for name, f in key.items():
        s = skin_of(os.path.basename(f)[:-4])
        if not faces:
            s.n = None
        out[name] = edged(s)
    return out
