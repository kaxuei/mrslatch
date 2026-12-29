"""Turns real free objects (Poly Haven, CC0) and our own people into flat pixel pictures."""
import functools
import hashlib
import inspect
import json
import math
import os
import urllib.request
from collections.abc import MutableMapping

import bpy
import numpy as np
from mathutils import Vector as V
from pixel import BAYER, TX, Skin, patient, settle

HERE = os.path.dirname(os.path.abspath(__file__))
SHELF, CACHE = f'{HERE}/assets/objects', f'{HERE}/work/cache/cuts'


def fetch(name):
    d = f'{SHELF}/{name}'
    main = f'{d}/{name}.blend'
    if os.path.exists(f'{d}/done'):
        return main
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=60).read()
    q = json.loads(get(f'https://api.polyhaven.com/files/{name}'))['blend']['1k']['blend']
    os.makedirs(d, exist_ok=True)
    for path, u in [(main, q['url'])] + [(f'{d}/{k}', v['url']) for k, v in q.get('include', {}).items()]:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(get(u))
    open(f'{d}/done', 'w').close()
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


def palette(x, n):
    """n colors for a picture. The color that is missed most always comes next, so small things such as eyes and shoes keep theirs."""
    r = np.random.default_rng(1)
    x = x[r.choice(len(x), min(9000, len(x)), False)]
    k = [x.mean(0)]
    d = ((x - k[0]) ** 2).sum(1)
    for _ in range(n - 1):
        k.append(x[np.argsort(d)[int(len(d) * .997)]])
        d = np.minimum(d, ((x - k[-1]) ** 2).sum(1))
    k = np.array(k)
    for _ in range(12):
        i = ((x[:, None] - k[None]) ** 2).sum(2).argmin(1)
        k = np.array([x[i == j].mean(0) if (i == j).any() else k[j] for j in range(n)])
    return k


ROUND = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]


def blocks(i, m, least=2, rounds=2):
    """i: the number of the color of each pixel. One that stands alone takes the color most of its neighbours have."""
    for _ in range(rounds):
        n = np.stack([np.where(np.roll(m, d, (0, 1)), np.roll(i, d, (0, 1)), -1) for d in ROUND])
        most = np.take_along_axis(n, ((n[:, None] == n[None]).sum(1) * (n >= 0)).argmax(0)[None], 0)[0]
        i = np.where(m & ((n == i).sum(0) < least) & (most >= 0), most, i)
    return i


CRISP, DOTS = .35, .05                                       # how hard the pixels are, and how strong the dots
FLAT = .4                                                    # how round a person looks in the light of the room: 1 like a statue, 0 like paper


def calm(c, m, below=.07, rounds=3):
    """Speckles on the skin go. What differs more than that stays as sharp as it was: eyes, brows, mouth, the edges of the flat faces."""
    for _ in range(rounds):
        o, w = c.copy(), np.ones(m.shape)
        for d in ROUND:
            b = np.roll(c, d, (0, 1))
            g = (abs(b - c).max(2) < below) & np.roll(m, d, (0, 1))
            o += b * g[..., None]
            w += g
        c = o / w[..., None]
    return c


def game_sprite(c, m, head, body_k, head_k):
    """A rendered person as a game sprite: hard pixels, few colors, and dots where one color goes over into the next, like on the walls."""
    y, x = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    near = lambda q, k: ((q[:, :, None] - k[None, None]) ** 2).sum(3).argmin(2)
    n = np.maximum(sum(np.roll(m, d, (0, 1)) * 1. for d in ROUND), 1)[..., None]
    hard = lambda q: np.clip(q + (q - sum(np.roll(q * m[..., None], d, (0, 1)) for d in ROUND) / n) * CRISP * m[..., None], 0, 1)       # each pixel a little further from its neighbours
    dots = (BAYER[y % 4, x % 4][..., None] - .5) * DOTS * (.35 + c.max(2, keepdims=True))
    return np.where(head[..., None], head_k[near(hard(calm(c, m)), head_k)], body_k[blocks(near(hard(c) + dots, body_k), m, 1, 1)])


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
    settle(tmp, path)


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
    mine = f'{CACHE}/{key}.npz'
    q = patient(np.load, mine if os.path.exists(mine) else f'{HERE}/ready/{key}.npz')      # the things of all films so far come with the engine
    s = Skin(q['a'].shape[1], q['a'].shape[0], 1)
    s.c, s.a, s.n = q['c'], q['a'], q['n']
    lum = s.c.mean(2)
    s.up = lum * .7 + s.r.random(lum.shape) * .3
    return s


def cut(name, turn=0, nod=0, size=None, wide=None, part=None, pixel=TX, light=1., colors=28):
    """name: a Poly Haven object. size: its height in metres, wide: its width (neither keeps the real one). part: only pieces with this in their name."""
    key = f'{name}_{hashlib.md5(repr((turn, nod, size, wide, part, pixel, light, colors, 4)).encode()).hexdigest()[:8]}'
    os.makedirs(CACHE, exist_ok=True)
    if not any(os.path.exists(f'{d}/{key}.npz') for d in (CACHE, f'{HERE}/ready')):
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


def smear(s, dx, dy=0, long=26, thick=3):
    """One picture of a very fast move: the colors stay behind as streaks. dx, dy: where the move goes (right, up). long, thick: of one streak, in pixels."""
    H, W = s.a.shape
    t = Skin(W + 2 * long, H, 1)
    t.a[:], t.n = False, None if s.n is None else np.full((H, W + 2 * long, 3), (.5, .5, 1.))
    r = np.repeat(np.random.default_rng(4).random(H // thick + 1) ** .8, thick)[:H]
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
FINE = .012                                                  # one pixel of a person: 12 mm, like the things around them. Smaller pixels make people look 3D again
BOX = (1.84, 1.94)                                           # how wide and how high the picture of a person is, in metres


@functools.cache
def drawing():
    """Everything that decides how a person looks. When it changes, all people are drawn again; a change anywhere else keeps their pictures."""
    with open(f'{HERE}/folk.py', encoding='utf-8') as f:
        return f.read() + ''.join(map(inspect.getsource, (palette, blocks, calm, game_sprite, faces_pass, sprites))) + repr((ROUND, CRISP, DOTS, FLAT, BOX, OPEN))


def told(v):
    """What a piece of clothing is, in words that are the same in every program."""
    if isinstance(v, np.ndarray):
        return repr(np.round(v, 4).tolist())
    if isinstance(v, dict):
        return repr(sorted((str(k), told(q)) for k, q in v.items()))
    if isinstance(v, type):                                    # a class of their own: a crown, a missing shoe. Its functions, because the class itself cannot be read when a film is started from outside
        return repr([(k, told(q)) for k, q in vars(v).items() if k == '__init__' or k[:2] != '__'])
    return inspect.getsource(v) if callable(v) else repr(v)


def known(make, wears, things):
    """Tells sprites what this person wears and holds. When you change one of them, the person is drawn again; without this an old picture stays in the film."""
    make.wears, make.things = wears, dict(things)
    return make


def sprites(tag, make, poses, pixel=FINE, colors=(22, 24), sun=(.5, .75, -.8), faces=True, far=True):
    """Many poses of one person as flat pixel pictures that still know their shape. poses: {name: (pose, face)}.
    Whoever stands still also gets a picture with closed eyes, called name!
    far: seen from far away, so the eyes are only a dark pupil. For a shot from close by: far=False.
    colors: how many for the clothes, and how many for the head. For a shot from close by: a smaller pixel, and the same one for Actor."""
    poses = {**poses, **{k + '!': (p, {**f, 'eye': 'shut'}) for k, (p, f) in poses.items() if not k[-1].isdigit() and f.get('eye') in OPEN}}
    os.makedirs(CACHE, exist_ok=True)
    code = drawing() + told(getattr(make, 'wears', ''))
    held = {n: hashlib.md5(b''.join(np.ascontiguousarray(v).tobytes() for v in (s.c.round(4), s.a, s.glow))).hexdigest() for n, f in getattr(make, 'things', {}).items() for s in (f(),)}
    key = {k: f'{CACHE}/{tag}_{hashlib.md5(repr((k, q, pixel, colors, sun, far, code, *(held.get(n) for n in q[0].get("held", ())))).encode()).hexdigest()[:10]}.npz' for k, q in poses.items()}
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
        def head():
            """Where the head is in the picture."""
            o = p.parts['head'].o
            q = np.array([o.matrix_world @ v.co for v in o.data.vertices])
            q = np.stack([W / 2 + q[:, 0] / pixel, H - q[:, 2] / pixel], 1)
            import cv2
            return cv2.fillConvexPoly(np.zeros((H, W), np.uint8), cv2.convexHull(np.round(q).astype(np.int32)), 1) > 0

        def look(name):
            pose, face = poses[name]
            p.look_like(**face)
            p.pose(**pose)
            f = f'{CACHE}/{tag}_{os.getpid()}.png'
            s.render.filepath = f
            bpy.ops.render.render(write_still=True)
            a = np.asarray(Image.open(f)).astype(float) / 255
            n = faces_pass(s, f)
            return np.clip(a[..., :3] / np.maximum(a[..., 3:], .01), 0, 1), a[..., 3] > .5, n, head()

        first = {next(iter(poses)), *(next((n for n, (_, f) in poses.items() if f.get(a) in b), None) for a, b in (('eye', ('wide', 'fear', 'open')), ('mouth', ('scream', 'ah', 'laugh', 'oh'))))} - {None}
        seen = [look(n) for n in sorted(first)]                # these poses pick the colors for all of them
        body_k = palette(np.concatenate([q[m & ~h] for q, m, _, h in seen]), colors[0])
        head_k = palette(np.concatenate([q[m & h] for q, m, _, h in seen]), colors[1])
        names = sorted(poses, key=lambda n: hashlib.md5(f'{os.getpid()}{n}'.encode()).digest())      # several workers share the work: each one starts somewhere else
        for name in names:
            if os.path.exists(key[name]):
                continue
            q, m, n, h = look(name)
            if far:
                n = (n - .5) * (FLAT, FLAT, 1) + .5
                n = (n - .5) / np.maximum(np.linalg.norm(n - .5, axis=2, keepdims=True), 1e-6) * .5 + .5
            keep(key[name], c=game_sprite(q, m, h, body_k, head_k), a=m, n=n)
    return Poses(key, faces)


class Poses(MutableMapping):
    """{pose: picture}. A picture is read when somebody asks for it, and nobody keeps it: a place has up to a thousand poses and shows a hundred, and all of them together took 1.7 GB."""
    def __init__(self, files, faces=True):
        self.files, self.faces = files, faces

    def __getitem__(self, name):
        f = self.files[name]
        if not isinstance(f, str):
            return f
        s = skin_of(os.path.basename(f)[:-4])
        if not self.faces:
            s.n = None
        return edged(s)

    def __setitem__(self, name, s):
        self.files[name] = s

    def __delitem__(self, name):
        del self.files[name]

    def __contains__(self, name):
        return name in self.files

    def __iter__(self):
        return iter(self.files)

    def __len__(self):
        return len(self.files)
