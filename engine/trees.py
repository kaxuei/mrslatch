"""Trees: a low-poly trunk, branches and clumps of leaves, turned into pixel pictures that still know their shape.
Every tree is a few layers, one behind the other, so the wind moves each clump by itself.
pictures(seed) in more(), when the scene is empty. Tree(name, pictures, x, y) in build(), then .turn('front' or 'along') and .wind(t)."""
import hashlib
import math
import os

import bpy
import numpy as np

import cutouts
from pixel import Part, Skin, pal, slab, tube, unit

P = .012
WIDE, HIGH = 3.9, 4.4                                          # of the picture, in metres
LAYERS = 'back', 'wood', 'left', 'right', 'top'
DEPTH = dict(back=.34, wood=.0, left=-.30, right=-.38, top=-.20)
KINDS = {'rust': pal('34160f', '552818', '7e4322', 'a5662f', 'c78c46', 'dfb26c'), 'olive': pal('1a2416', '2f3c1d', '4d5726', '737533', '9c9545', 'c9bb66'), 'plum': pal('241226', '40203a', '64304a', '8c4652', 'b4655c', 'd99474')}
BARK = pal('20161a', '3a2a2c', '5a4440', '7c6254', '9c8068')
SCARF = pal('c8322e', 'f0e6d0', '2a7a78', 'e8a83a', '6a3a8a')


def bark(w, h):
    s = Skin(w, h, 4)
    lines = Skin(w, h // 5 + 1, 7).blotch(3, 2).repeat(5, 0)[:h]
    s.tone(np.clip(.30 + .55 * lines + (s.blotch(5, 3) - .5) * .35, 0, 1), BARK, .5)
    s.glow[:] = .25
    return s


def knit(w, h):
    """Somebody has knitted the tree a scarf. We know who."""
    s = Skin(w, h, 2)
    row = (s.y // 7) % len(SCARF)
    s.c[:] = SCARF[row] * (.72 + .28 * (((s.x + s.y) // 2 + s.x // 4) % 2))[..., None]
    s.c[s.y % 7 == 0] *= .75
    s.glow[:] = .25
    return s


def painted(colors):
    def paint(w, h):
        s = Skin(w, h, 3)
        s.tone(np.clip(.6 + (s.blotch(4, 2) - .5) * .5, 0, 1), colors, .4)
        s.glow[:] = .27
        return s
    return paint


def tinted(name, color):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (*(np.asarray(color) ** 2.2), 1), 1
    b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (*(np.asarray(color) ** 2.2), 1), .50
    return m


def clump(name, spots, colors, r):
    """spots: (middle, radius) of each ball of leaves. The light falls on the few flat sides of the ball, so it stays low-poly. The leaves only make its edge ragged."""
    v, f, tone, face = [], [], [], []
    look = [unit(d) for d in ((0, 0, 1), (.8, -.3, .55), (-.8, -.3, .55), (0, -.9, .45), (.3, .9, .4), (.75, -.65, -.1), (-.75, -.65, -.1), (.95, .3, 0), (-.95, .3, 0), (.2, -.7, -.7), (-.4, -.4, -.8), (0, .5, -.85))]
    for c, R in spots:
        turn = np.linalg.qr(r.normal(size=(3, 3)))[0] * .25 + np.eye(3)
        sides = np.array([unit(turn @ d) for d in look])
        for k in range(int(620 * (R / .5) ** 2)):
            d = unit(r.normal(size=3))
            deep = .55 + .52 * r.random() ** .5                 # a few leaves deep inside, most at the edge
            n = sides[(sides @ d).argmax()]
            at = np.asarray(c) + d * R * deep * (1.08, 1, .86) * (1 + .10 * math.sin(d[0] * 7 + d[2] * 5))
            a = unit(np.cross(unit(n + r.normal(size=3) * .4), r.normal(size=3)))
            b = unit(np.cross(a, n) + r.normal(size=3) * .25)
            big = .036 + .030 * r.random()
            i = len(v)
            if np.dot(np.cross(a, b), n) < 0:
                b = -b
            v += [at - a * big, at - b * big * .62, at + a * big, at + b * big * .62]
            f.append((i, i + 1, i + 2, i + 3))
            tone.append(np.clip(.44 + .30 * n[2] - .22 * (deep < .8) + .14 * d[2] + (r.random() - .5) * .22, 0, 1))
            face += [tuple(n)] * 4
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(q) for q in v], [], f)
    for i, q in enumerate(colors):
        me.materials.append(tinted(f'leaf{i}_{name}', q))
    me.polygons.foreach_set('material_index', np.round(np.array(tone) * (len(colors) - 1)).astype(int))
    me.shade_smooth()
    me.normals_split_custom_set(face)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return [o]


def model(seed, kind, house, scarf):
    """One tree in an empty scene: {layer: its things}."""
    r = np.random.default_rng(seed)
    z = np.linspace(0, 1.75, 8)
    path = np.stack([.05 * np.sin(z * 2.1 + seed) - .05 * math.sin(seed), .03 * np.sin(z * 1.7), z], 1)
    out = {k: [] for k in LAYERS}
    out['wood'].append(Part('trunk', tube(path, (.17, .115, .100, .094, .090, .088, .092, .080), 7), bark).o)
    for k in range(5):                                         # roots
        a = k * 1.26 + seed
        d = np.array((math.cos(a), math.sin(a), 0))
        out['wood'].append(Part(f'root{k}', tube([d * .06 + (0, 0, .16), d * .16 + (0, 0, .07), d * .29 + (0, 0, .0)], (.07, .055, .02), 5), bark).o)
    balls = {'back': [], 'left': [], 'right': [], 'top': []}
    plan = [('left', -.86, -.10, 2.30, .50), ('left', -.52, -.40, 2.02, .40), ('left', -.50, -.34, 2.78, .48), ('right', .86, -.10, 2.42, .50), ('right', .46, -.44, 2.12, .42), ('right', .58, -.30, 2.94, .46),
            ('top', .02, -.20, 3.30, .50), ('top', -.10, -.46, 2.62, .40), ('top', -.62, .10, 3.12, .36), ('back', -.60, .46, 2.50, .52), ('back', .62, .44, 2.60, .52), ('back', .0, .50, 3.00, .56), ('back', .0, .40, 2.20, .46), ('back', 1.10, .24, 2.74, .32), ('back', -1.16, .2, 2.62, .32)]
    for layer, x, y, h, R in plan:
        c = np.array((x, y, h)) + r.normal(size=3) * (.10, .06, .08)
        balls[layer].append((c, R * (.90 + .22 * r.random())))
    for i, (x, y, h) in enumerate(((-.80, -.05, 2.25), (.82, -.05, 2.36), (-.30, .30, 2.7), (.34, .1, 2.9), (.0, -.2, 3.1), (-.48, -.3, 2.05), (.46, -.34, 2.1))):
        a = path[-1] - (0, 0, .30 - .04 * i)
        b = np.array((x, y, h))
        m = a * .5 + b * .5 + (.06 * math.sin(i * 3), 0, -.10)
        out['wood'].append(Part(f'branch{i}', tube([a, m, b], (.062, .046, .018), 5), bark).o)
    if scarf:
        out['wood'].append(Part('scarf', tube(path[2:5] + (0, 0, .02), (.118, .122, .114), 9), knit).o)
        out['wood'].append(Part('end', tube([path[4] + (.06, -.12, -.02), path[4] + (.10, -.15, -.20), path[4] + (.08, -.15, -.38)], ((.052, .014),) * 3, 6), knit).o)
    if house:                                                  # a bird house
        at = path[5] + (0, -.20, .02)
        box = lambda n, w, d, a, b, c, shift=0.: Part(n, [[(at[0] + i * w, at[1] + j * d + shift, at[2] + h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h in (a, b)], painted(c)).o
        blue, red, dark = pal('2a4a66', '3a6a8a', '5a92ac', '84b8c8'), pal('6a1f1c', '963028', 'c04c38', 'd8745a'), pal('0a0808', '140c0c')
        out['wood'] += [box('box', .125, .09, 0, .25, blue), box('hole', .036, .004, .12, .195, dark, -.093), box('perch', .012, .04, .075, .092, BARK, -.13)]
        q = [[(at[0] + i, at[1] + j, at[2] + .25 + k) for i, k in ((-.17, -.03), (0, .13), (.17, -.03), (.13, -.04), (0, .08), (-.13, -.04))] for j in (-.15, .13)]
        out['wood'].append(Part('roof', q, painted(red)).o)
    for k, q in balls.items():
        out[k] += clump(k, q, KINDS[kind], r)
    return out


def pictures(seed=1, kind='rust', house=False, scarf=False):
    """{(side, layer): picture}. Drawn once, about 20 seconds, then read from work/cache."""
    key = hashlib.md5((open(os.path.abspath(__file__)).read() + repr((seed, kind, house, scarf, P))).encode()).hexdigest()[:10]
    name = {(a, b): f'{cutouts.CACHE}/tree_{key}_{a}_{b}.npz' for a in ('front', 'along') for b in LAYERS}
    if not all(map(os.path.exists, name.values())):
        import cv2
        from PIL import Image
        os.makedirs(cutouts.CACHE, exist_ok=True)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s, parts = bpy.context.scene, model(seed, kind, house, scarf)
        W, H = round(WIDE / P), round(HIGH / P)
        s.render.engine, s.cycles.samples, s.cycles.use_denoising, s.render.film_transparent = 'CYCLES', 32, False, True
        s.cycles.filter_width, s.render.resolution_x, s.render.resolution_y, s.render.use_persistent_data = .35, W, H, True
        s.view_settings.view_transform = 'Standard'
        c = bpy.data.cameras.new('cut')
        c.type, c.ortho_scale = 'ORTHO', max(W, H) * P
        eye = bpy.data.objects.new('cut', c)
        s.collection.objects.link(eye)
        s.camera, eye.location, eye.rotation_euler = eye, (0, -9, H * P / 2), (math.pi / 2, 0, 0)
        s.world = bpy.data.worlds.new('w')
        s.world.color = (1.9,) * 3
        l = bpy.data.lights.new('l', 'SUN')
        l.energy, l.angle = 1.6, .2
        sun = bpy.data.objects.new('l', l)
        s.collection.objects.link(sun)
        sun.rotation_euler = (math.radians(38), 0, 0)
        root = bpy.data.objects.new('root', None)
        s.collection.objects.link(root)
        root.scale = (.90,) * 3
        for q in parts.values():
            for o in q:
                o.parent = root
        s.render.image_settings.file_format, s.render.image_settings.color_mode = 'PNG', 'RGBA'
        for side in ('front', 'along'):
            root.rotation_euler.z = math.radians(90 if side == 'along' else 0)
            for layer in LAYERS:
                f = f'{cutouts.CACHE}/tree_{os.getpid()}.png'
                for k, q in parts.items():
                    for o in q:                                # the others are not in the picture, but they still throw their shadows on this one
                        o.visible_camera = k == layer
                s.render.filepath = f
                bpy.ops.render.render(write_still=True)
                a = np.asarray(Image.open(f)).astype(float) / 255
                n = cutouts.faces_pass(s, f)
                m = a[..., 3] > .5
                if layer != 'wood':                            # one leaf looks this way and the next one that way. The clump as a whole is round
                    w = cv2.blur(m.astype(float), (17, 17))[..., None]
                    n = .25 * n + .75 * cv2.blur(np.where(m[..., None], n, 0), (17, 17)) / np.maximum(w, 1e-3)
                n = (n - .5) * (.75, .75, 1) + .5
                n = (n - .5) / np.maximum(np.linalg.norm(n - .5, axis=2, keepdims=True), 1e-6) * .5 + .5
                cutouts.keep(name[side, layer], c=cutouts.few_colors(np.clip(a[..., :3] / np.maximum(a[..., 3:], .01), 0, 1), m, 22 if layer == 'wood' else 14), a=m, n=n)
    return {k: cutouts.skin_of(os.path.basename(f)[:-4]) for k, f in name.items()}


def grate():
    """The iron plate around the trunk, with what has fallen on it."""
    s = Skin(86, 86, 5)
    R, a = np.hypot(s.x - 42.5, s.y - 42.5), np.arctan2(s.y - 42.5, s.x - 42.5)
    s.tone(np.clip(.5 + (s.blotch(6, 3) - .5) * .6, 0, 1), pal('14161c', '22262e', '363c46', '505862'), .4)
    s.c[(np.sin(a * 14) > .35) & (R > 17) & (R < 38) & (abs(R - 27) > 2)] = pal('07080a')[0]
    s.c[np.maximum(abs(s.x - 42.5), abs(s.y - 42.5)) > 40] = pal('5a626c')[0]
    return s


def fallen(kind, w=170, h=70, seed=3):
    s = Skin(w, h, seed)
    s.a[:] = False
    r = np.random.default_rng(seed)
    for _ in range(150):
        x, y = w / 2 + r.normal() * w * .19, h / 2 + r.normal() * h * .19
        t = r.random() * 3.14
        X, Y = (s.x - x) * math.cos(t) + (s.y - y) * math.sin(t), (s.y - y) * math.cos(t) - (s.x - x) * math.sin(t)
        q = abs(X) / 3.4 + abs(Y) / 1.9 < 1
        s.a |= q
        s.c[q] = KINDS[kind][r.integers(1, 6)]
    return s


class Tree:
    """One tree on the pavement. like: another Tree with the same pictures, so this one costs almost nothing."""
    def __init__(self, name, made, x, y, kind='rust', like=None, flip=False, ground=True):
        self.x, self.o, self.phase = x, {}, x * 1.7
        for (side, layer), s in ({} if like else made).items():
            if s.a.any():
                if layer != 'wood':
                    s.glow[:] = .05 + .09 * np.clip(s.c.mean(2) * 1.6 - .3, 0, 1)      # the evening shines through the leaves
                self.o[side, layer] = slab(f'{name}_{side}_{layer}', s, (0, 0, 0), .02, 0, pixel=P)
        if like:
            for k, o in like.o.items():
                q = self.o[k] = bpy.data.objects.new(o.name, o.data)
                bpy.context.scene.collection.objects.link(q)
        self.spot = {}
        for (side, layer), o in self.o.items():
            d = DEPTH[layer]
            o.location = (x, y + d, 0) if side == 'front' else (x + d, y, 0)
            o.rotation_mode, o.rotation_euler, o.scale = 'ZXY', (0, 0, math.radians(0 if side == 'front' else -90)), (-1 if flip else 1, 1, 1)
        if ground:
            for n, s, z, px in (('grate', grate(), .004, P), ('fallen', fallen(kind), .012, P)):
                g = slab(f'{name}_{n}', s, (x, y - s.h * px / 2 + (.05 if n == 'fallen' else 0), z), .004, 0, pixel=px)
                g.rotation_euler = (math.radians(-90), 0, 0)
        self.turn('front')

    def turn(self, way):
        """front: the camera looks across the street. along: down the road, to the right. back: down the road, to the left."""
        side = 'front' if way == 'front' else 'along'
        for (k, layer), o in self.o.items():
            o.hide_render = k != side
            if k == 'along':
                s = -1 if way == 'back' else 1
                o.rotation_euler.z = math.radians(-90 * s)
                o.location.x = self.x + s * DEPTH[layer]

    def wind(self, t):
        for i, ((_, layer), o) in enumerate(self.o.items()):
            k = dict(back=.7, wood=.12, left=1., right=1.1, top=1.3)[layer]
            o.rotation_euler.y = math.radians(k * (.60 * math.sin(t * 1.15 + self.phase + i % 5 * .9) + .30 * math.sin(t * 2.9 + i % 5 * 2.1)))
