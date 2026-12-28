"""Real surfaces and good models: bags full of air, boxes, and a dressed person. Uses assets.py for scans and human shapes.
Sizes of the person are in metres; put them under something scaled up if your story happens in a small world."""
import hashlib
import math
import os
import random

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, noise
from mathutils import Vector as V

import assets
import core as k

CACHE = os.path.join(k.HERE, 'work', 'cache')


# ---------- surfaces ----------
class Look:
    """Builds one surface step by step. Every method returns self."""
    def __init__(self, name, color=(.8, .8, .8), rough=.5, metal=0., coat=0., coat_rough=.05, sss=0., sss_size=.1, sheen=0., aniso=0., see=0.):
        self.m = m = bpy.data.materials.new(name)
        m.use_nodes = True
        self.n, self.l = m.node_tree.nodes, m.node_tree.links
        self.b = next(x for x in self.n if x.type == 'BSDF_PRINCIPLED')
        for a, v in {'Base Color': (*color, 1), 'Roughness': rough, 'Metallic': metal, 'Coat Weight': coat, 'Coat Roughness': coat_rough, 'Subsurface Weight': sss,
                     'Subsurface Scale': sss_size, 'Sheen Weight': sheen, 'Anisotropic': aniso, 'Transmission Weight': see}.items():
            self.b.inputs[a].default_value = v
        if sss:
            self.b.inputs['Subsurface Radius'].default_value = (1, .36, .2)
        self.color, self.height, self.last_bump = None, [], None

    def node(self, kind, **inputs):
        x = self.n.new('ShaderNode' + kind)
        for a, v in inputs.items():
            x.inputs[a.replace('_', ' ')].default_value = v
        return x

    def where(self, space, scale=1.):
        """space: UV, Object or Generated"""
        c, p = self.node('TexCoord'), self.node('Mapping')
        p.inputs['Scale'].default_value = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        self.l.new(c.outputs[space], p.inputs['Vector'])
        return p.outputs[0]

    def picture(self, path, space='UV', scale=1., data=False, box=False):
        t = self.node('TexImage')
        t.image = bpy.data.images.load(path, check_existing=True)
        if data:
            t.image.colorspace_settings.name = 'Non-Color'
        if box:
            t.projection, t.projection_blend = 'BOX', .3
        self.l.new(self.where(space, scale), t.inputs['Vector'])
        return t.outputs['Color']

    def ramp(self, src, a, b, lo=0., hi=1.):
        """Turns values lo..hi of a picture or a noise into a..b"""
        r = self.node('MapRange', From_Min=lo, From_Max=hi, To_Min=a, To_Max=b)
        self.l.new(src, r.inputs['Value'])
        return r.outputs[0]

    def noise(self, scale, space='Object', detail=4., stretch=(1, 1, 1), rough=.55):
        t = self.node('TexNoise', Scale=1., Detail=detail, Roughness=rough)
        self.l.new(self.where(space, tuple(scale * s for s in stretch)), t.inputs['Vector'])
        return t.outputs[0]

    def mix(self, a, b, how, kind='MIX'):
        x = self.n.new('ShaderNodeMix')
        x.data_type, x.blend_type = 'RGBA', kind
        c = [i for i in x.inputs if i.type == 'RGBA']
        for s, v in ((c[0], a), (c[1], b), (x.inputs[0], how)):
            if isinstance(v, (tuple, list)):
                s.default_value = (*v, 1)
            elif isinstance(v, (int, float)):
                s.default_value = v
            else:
                self.l.new(v, s)
        return next(o for o in x.outputs if o.type == 'RGBA')

    def paint(self, src):
        self.color = src
        self.l.new(src, self.b.inputs['Base Color'])
        return self

    def set(self, name, src):
        self.l.new(src, self.b.inputs[name])
        return self

    def bump(self, src, size, strength=1.):
        """size: how high the bumps are, in the units of the scene"""
        u = self.node('Bump', Strength=strength, Distance=size)
        self.l.new(src, u.inputs['Height'])
        if self.last_bump:
            self.l.new(self.last_bump, u.inputs['Normal'])
        self.last_bump = u.outputs[0]
        self.l.new(self.last_bump, self.b.inputs['Normal'])
        return self

    def scan(self, name, scale=1., tint=None, height=.02, box=False, space='UV', rough=1.):
        """A scanned real surface from assets.py: colour, roughness and height."""
        f = assets.surface(name)
        if tint:                                        # our own colour, darker down between the threads
            self.paint(self.mix(tuple(c * .30 for c in tint), tint, self.ramp(self.picture(f['height'], space, scale, True, box), 0, 1, .25, .75)))
        else:
            self.paint(self.picture(f['color'], space, scale, box=box))
        self.set('Roughness', self.ramp(self.picture(f['rough'], space, scale, True, box), 0, rough))
        return self.bump(self.picture(f['height'], space, scale, True, box), height)


def place(name, power=1., turn=0., tint=(1, 1, 1), dim=1., top=50.):
    """A real place all around: it is the background, and its lamps light the scene. turn in degrees.
    dim and top hold back how bright it looks behind the scene, so it never wins from what matters. The light it gives stays."""
    w = bpy.data.worlds.new(name)
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    b = next(x for x in n if x.type == 'BACKGROUND')
    c, p, t = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping'), n.new('ShaderNodeTexEnvironment')
    t.image = bpy.data.images.load(assets.place(name), check_existing=True)
    p.inputs['Rotation'].default_value = (0, 0, math.radians(turn))
    l.new(c.outputs['Generated'], p.inputs['Vector'])
    l.new(p.outputs[0], t.inputs['Vector'])
    x = n.new('ShaderNodeVectorMath')
    x.operation, x.inputs[1].default_value = 'MULTIPLY', tint
    l.new(t.outputs[0], x.inputs[0])
    cap, ray, pick = n.new('ShaderNodeVectorMath'), n.new('ShaderNodeLightPath'), n.new('ShaderNodeMix')
    low = n.new('ShaderNodeVectorMath')
    low.operation, low.inputs[1].default_value = 'MULTIPLY', (dim,) * 3
    cap.operation, cap.inputs[1].default_value = 'MINIMUM', tuple(top * c for c in tint)
    pick.data_type = 'RGBA'
    a = [i for i in pick.inputs if i.type == 'RGBA']
    l.new(x.outputs[0], low.inputs[0])
    l.new(low.outputs[0], cap.inputs[0])
    l.new(x.outputs[0], a[0])
    l.new(cap.outputs[0], a[1])
    l.new(ray.outputs['Is Camera Ray'], pick.inputs[0])
    l.new(next(o for o in pick.outputs if o.type == 'RGBA'), b.inputs[0])
    b.inputs[1].default_value = power
    w.cycles.sampling_method, w.cycles.sample_map_resolution = 'MANUAL', 1024
    return w


def stitches():
    """One knitted stitch as a height picture that repeats: two slanted loops that make a V."""
    f = f'{CACHE}/stitch.png'
    if not os.path.exists(f):
        from PIL import Image
        n = 256
        y, x = np.mgrid[0:n, 0:n] / n
        h = np.zeros((n, n))
        for side in (-1, 1):
            for up in (-1, 0, 1, 2):
                dx, dy = x - (.5 + side * .25), y - up - .0
                a = side * math.radians(24)
                u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
                e = 1 - (u / .235) ** 2 - (v / .74) ** 2
                strand = .90 + .10 * np.cos(2 * math.pi * (u * 13 + v * 2.2))      # the twist of the yarn
                h = np.maximum(h, np.sqrt(np.maximum(e, 0)) * strand)
        os.makedirs(CACHE, exist_ok=True)
        Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).save(f)
    return f


def knitted(name, color, repeat, height):
    s = Look(name, color, .95, sheen=.10)
    h = s.picture(stitches(), 'UV', (*repeat, 1), True)
    fuzz = s.noise(900, detail=2)
    s.paint(s.mix(tuple(c * .16 for c in color), s.mix(color, tuple(min(1, c * 1.45) for c in color), s.ramp(fuzz, 0, 1, .35, .7)), s.ramp(h, 0, 1, .05, .75)))
    return s.bump(h, height).bump(fuzz, height * .12, .6).m


# ---------- cloth ----------
def tube(nu, nv, at):
    """at(u, v) with u going round (0..1) and v along (0..1). Returns points, faces, map."""
    p = [at(i / nu, j / nv) for j in range(nv + 1) for i in range(nu)]
    f = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
    return p, f


def tube_mesh(name, nu, nv, pts, m, faces, repeat=(1, 1), flip=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(x) for x in pts], [], [q[::-1] for q in faces] if flip else faces)
    uv = me.uv_layers.new()
    for p in me.polygons:
        wrap = any(q % nu == nu - 1 for q in p.vertices) and any(q % nu == 0 for q in p.vertices)
        for li in p.loop_indices:
            q = me.loops[li].vertex_index
            i, j = q % nu, q // nu
            uv.data[li].uv = ((1. if wrap and i == 0 else i / nu) * repeat[0], j / nv * repeat[1])
    me.materials.append(m)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update()
    return k.link(bpy.data.objects.new(name, me))


def blow(name, pts, faces, pressure=3., frames=30, pins=None, grow=0., stiff=20., bend=.05, mass=.2, air=4., gravity=0.):
    """Real cloth physics: fill it with air and let it crease. pins: points that stay where they are. The result is kept in work/cache."""
    key = hashlib.sha1(repr((np.asarray(pts, np.float32).round(4).tobytes(), len(faces), pressure, frames, sorted(pins or ()), grow, stiff, bend, mass, air, gravity)).encode()).hexdigest()[:12]
    f = f'{CACHE}/{name}_{key}.npy'
    if os.path.exists(f):
        return np.load(f)
    s = bpy.data.scenes.new('sim')
    s.gravity = (0, 0, -gravity)
    me = bpy.data.meshes.new('sim')
    me.from_pydata([tuple(x) for x in pts], [], faces)
    o = bpy.data.objects.new('sim', me)
    s.collection.objects.link(o)
    q = o.modifiers.new('cloth', 'CLOTH')
    c = q.settings
    c.quality, c.mass, c.air_damping = 6, mass, air
    c.tension_stiffness = c.compression_stiffness = stiff
    c.shear_stiffness, c.bending_stiffness = stiff * .4, bend
    c.tension_damping = c.compression_damping = c.shear_damping = 5
    c.use_pressure, c.uniform_pressure_force = pressure != 0, pressure
    c.shrink_min = -grow
    q.collision_settings.use_collision = q.collision_settings.use_self_collision = False
    if pins:
        g = o.vertex_groups.new(name='pin')
        g.add(list(pins), 1, 'REPLACE')
        c.vertex_group_mass = 'pin'
    s.frame_start, s.frame_end = 1, frames
    q.point_cache.frame_start, q.point_cache.frame_end = 1, frames
    for i in range(1, frames + 1):
        s.frame_set(i)
    dg = s.view_layers[0].depsgraph
    e = o.evaluated_get(dg).to_mesh()
    out = np.empty(len(e.vertices) * 3, np.float32)
    e.vertices.foreach_get('co', out)
    out = out.reshape(-1, 3).copy()
    bpy.data.scenes.remove(s)
    bpy.data.objects.remove(o)
    os.makedirs(CACHE, exist_ok=True)
    np.save(f, out)
    return out


def bag(name, front, back, w=1.75, h=2.7, fat=3.2, res=1., seal=.055, grow=.02):
    """A sealed snack bag. The front points at -y, the foot stands at z = 0."""
    nx, ny = int(64 * res), int(100 * res)
    a = round(ny * seal)
    pts, ids = [], {}
    r = random.Random(name)
    for side in (0, 1):
        for j in range(ny + 1):
            for i in range(nx + 1):
                flat = j <= a or j >= ny - a
                key = (0 if flat or i in (0, nx) else side, i, j)
                if key not in ids:
                    ids[key] = len(pts)
                    x, z = i / nx - .5, j / ny
                    pts.append((x * w, (0 if flat or i in (0, nx) else (side - .5) * .12) + r.uniform(-.002, .002), z * h))
                ids[(side, i, j)] = ids[key]
    faces, side_of = [], []
    for side in (0, 1):
        for j in range(ny):
            for i in range(nx):
                if side and (j < a or j >= ny - a):
                    continue
                q = [ids[(side, i, j)], ids[(side, i + 1, j)], ids[(side, i + 1, j + 1)], ids[(side, i, j + 1)]]
                faces.append(q if side == 0 else q[::-1])
                side_of.append(side)
    p = blow(name, pts, faces, pressure=fat, frames=34, grow=grow, stiff=26, bend=.02, mass=.25)
    p[:, 2] -= np.percentile(p[:, 2], .5)
    uv = {v: key for key, v in ids.items()}
    ribs = np.array([(1 if (uv[i][2] <= a or uv[i][2] >= ny - a) else 0) for i in range(len(p))])
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(x) for x in p], [], faces)
    layer = me.uv_layers.new()
    for q in me.polygons:
        for li in q.loop_indices:
            _, i, j = uv[me.loops[li].vertex_index]
            layer.data[li].uv = (i / nx if side_of[q.index] == 0 else 1 - i / nx, j / ny)
    me.materials.append(front)
    me.materials.append(back)
    me.polygons.foreach_set('material_index', side_of)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = k.link(bpy.data.objects.new(name, me))
    m = o.modifiers.new('thick', 'SOLIDIFY')            # the seal is one sheet: give it a back
    m.thickness, m.offset = .012, 0
    if back is not front:
        m.material_offset = 0
    return o


def foil(name, picture):
    """Printed plastic film: glossy, a little uneven, with tiny creases and ribs pressed into both seals."""
    s = Look(name, rough=.3, coat=.55, coat_rough=.12)
    s.paint(s.picture(picture))
    s.set('Roughness', s.ramp(s.noise(3.2, detail=6), .20, .46, .3, .7))
    s.bump(s.noise(5.5, detail=7, rough=.62), .028).bump(s.noise(26, detail=3), .004)
    w = s.node('TexWave', Scale=1.)
    w.bands_direction = 'Y'
    s.l.new(s.where('UV', (0, 26, 0)), w.inputs['Vector'])
    sep = s.node('SeparateXYZ')
    s.l.new(s.where('UV'), sep.inputs[0])
    edge = s.n.new('ShaderNodeMath')
    edge.operation = 'PINGPONG'
    edge.inputs[1].default_value = .5
    s.l.new(sep.outputs[1], edge.inputs[0])
    mask = s.ramp(edge.outputs[0], 1, 0, .050, .056)
    x = s.n.new('ShaderNodeMath')
    x.operation = 'MULTIPLY'
    s.l.new(w.outputs[1], x.inputs[0])
    s.l.new(mask, x.inputs[1])
    s.bump(x.outputs[0], .03)
    return s.m


# ---------- hands that can do things ----------
JOINTS = {   # where each finger bends, read from the hand model: knuckle, middle, last, and the tip
    'index': ((.034, -.004, -.097), (.045, -.001, -.142), (.051, .007, -.167), (.054, .012, -.189)),
    'middle': ((.011, -.004, -.098), (.014, -.001, -.149), (.017, .008, -.180), (.018, .013, -.205)),
    'ring': ((-.010, 0, -.095), (-.014, .002, -.146), (-.013, .013, -.170), (-.012, .020, -.194)),
    'little': ((-.029, .006, -.088), (-.044, .011, -.129), (-.048, .016, -.146), (-.052, .021, -.166)),
    'thumb': ((.036, .012, -.047), (.063, .019, -.068), (.075, .023, -.091), (.086, .026, -.113))}
POSES = {    # degrees at knuckle, middle, last, then spread sideways, and for a thumb how far it swings across the palm
    'flat': {'index': (-6, -5, -8, 3), 'middle': (-5, -4, -9, 0), 'ring': (-5, -5, -12, -2), 'little': (-8, -4, -8, -5), 'thumb': (-6, -4, -4, 0)},
    'point': {'index': (4, 6, 0, 0), 'middle': (62, 82, 45, 0), 'ring': (70, 84, 42, 0), 'little': (74, 80, 40, 3), 'thumb': (26, 34, 26, 0)},
    'relax': {'index': (16, 22, 10, 0), 'middle': (24, 30, 14, 0), 'ring': (30, 34, 16, 0), 'little': (34, 36, 18, 2), 'thumb': (10, 10, 10, 0)},
    'hold': {'index': (30, 44, 24, 1), 'middle': (34, 47, 26, 0), 'ring': (36, 48, 26, 0), 'little': (38, 46, 26, -1), 'thumb': (0, 10, 16, 0, 62)}}


def turn_about(p, w, at, axis, angle):
    """Turns points p round an axis through at, each by its own share w of the angle."""
    a, q = np.asarray(axis, float), p - at
    a = a / np.linalg.norm(a)
    t = (angle * w)[:, None]
    return at + q * np.cos(t) + np.cross(a, q) * np.sin(t) + a * (q @ a)[:, None] * (1 - np.cos(t))


def bend(points, pose):
    """The hand's points with every finger bent. Fingers hang down (-z), the palm looks at +y, the thumb is at +x."""
    p = np.array(points, float)
    chains = {n: np.array(j, float) for n, j in JOINTS.items()}
    dist = []
    for j in chains.values():                            # which finger does each point belong to?
        d = np.full(len(p), 9.)
        for a, b in zip(j, j[1:]):
            u = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
            d = np.minimum(d, np.linalg.norm(p - a - u[:, None] * (b - a), axis=1))
        dist.append(d)
    dist = np.array(dist)
    own = np.exp(-(dist / .0085) ** 2)
    own = own ** 3 / (own ** 3).sum(0).clip(1e-12)
    out = p.copy()
    for i, (n, j) in enumerate(chains.items()):
        q, palm = p.copy(), np.array((-.62, .75, -.2) if n == 'thumb' else (0, 1, 0))
        *angles, spread = pose[n][:4]
        across = pose[n][4] if len(pose[n]) > 4 else 0
        for c in (2, 1, 0):
            d = (j[c + 1] - j[c]) / np.linalg.norm(j[c + 1] - j[c])
            back = (j[c] - j[c - 1]) / np.linalg.norm(j[c] - j[c - 1]) if c else d
            along = (p - j[c]) @ ((d + back) / np.linalg.norm(d + back))
            w = np.clip(along / (.017 if c else .026) + .5, 0, 1)
            w = w * w * (3 - 2 * w)
            q = turn_about(q, w, j[c], np.cross(d, palm), math.radians(angles[c]))
            if c == 0 and spread:
                q = turn_about(q, w, j[0], (0, 1, 0), math.radians(-spread))
            if c == 0 and across:
                q = turn_about(q, w, j[0], (0, 0, 1), math.radians(across))
        out += (q - p) * own[i][:, None]
    return out


# ---------- a person ----------
def ring(hw, hd, cy, n, a):
    c, s = math.cos(a), math.sin(a)
    return hw * math.copysign(abs(c) ** (2 / n), c), cy + hd * math.copysign(abs(s) ** (2 / n), s)


def between(rows, z):
    """rows: [(z, a, b, ...)], smooth in between"""
    z = min(max(z, rows[0][0]), rows[-1][0])
    for p, q in zip(rows, rows[1:]):
        if z <= q[0]:
            u = (z - p[0]) / (q[0] - p[0])
            u = u * u * (3 - 2 * u)
            return [x + (y - x) * u for x, y in zip(p[1:], q[1:])]


def quilted(name, nu, nv, at, rows, seams=(), pressure=9., grow=.10, down=False):
    """A padded jacket part: stitched along rows (0..1 along it) and seams (0..1 round it), pushed out by the filling in between."""
    pts, faces = tube(nu, nv, at)
    faces = [q[::-1] for q in faces] if down else faces     # the outside must point out, or the air sucks it in
    js = {round(r * nv) for r in rows} | {0, nv}
    pins = [j * nu + i for j in range(nv + 1) for i in range(nu) if j in js or any(abs((i / nu - s + .5) % 1 - .5) * nu < 1.01 for s in seams)]
    r = random.Random(name)
    pts = [tuple(c + r.uniform(-.0006, .0006) for c in p) for p in pts]
    return blow(name, pts, faces, pressure=pressure, frames=26, pins=pins, grow=grow, stiff=9, bend=.012, mass=.12, air=3), faces


class Person:
    """Someone in a padded jacket, scarf and knitted hat. body is an Empty at the hips; feet are .95 below it.
    Move body, then head, then call reach() to put the right hand somewhere (all in the body's own metres, facing -y)."""
    HIP, NECK, SHOULDER = .95, V((0, -.012, .50)), V((-.192, -.010, .372))      # his right shoulder; he faces -y
    UP, FORE, WRIST = .285, .265, .031             # upper arm, sleeve below the elbow, and what looks out of it

    def __init__(self, jacket=(.62, .035, .03), wool=(.05, .30, .33), hat=(.85, .55, .12), skin=(.58, .31, .205)):
        s = bpy.context.scene
        self.body = k.link(bpy.data.objects.new('body', None))
        self.head = k.link(bpy.data.objects.new('head', None))
        self.head.parent, self.head.location = self.body, self.NECK
        self.parts = []
        with bpy.data.libraries.load(assets.human()) as (a, b):
            b.objects = ['GEO-body_male_realistic', 'Hand  - Realistic']
        man, hand = b.objects
        for o, lv in ((man, 2), (hand, 1)):
            s.collection.objects.link(o)
            o.location, o.rotation_euler = (0, 0, 0), (0, 0, 0)
            o.modifiers[0].levels = o.modifiers[0].render_levels = lv
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        full, hand_me = (bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in (man, hand))
        for o in (man, hand):
            bpy.data.objects.remove(o)
        self.elbow, self.wrists = {}, {}
        self.skull(full, self.skin(skin), hat, wool)
        self.clothes(full, jacket)
        base = np.empty(len(hand_me.vertices) * 3, np.float32)
        hand_me.vertices.foreach_get('co', base)
        base = base.reshape(-1, 3)
        thin = 1 - .26 * np.clip((base[:, 2] - .002) / .022, 0, 1)                    # inside the sleeve the arm is thinner than the cuff
        for c, m in ((0, .002), (1, -.003)):
            base[:, c] = m + (base[:, c] - m) * thin
        hand_me.vertices.foreach_set('co', base.ravel())
        side = np.empty(len(hand_me.vertices) * 3, np.float32)
        hand_me.vertices.foreach_get('normal', side)
        for n, kind, v in (('rest', 'FLOAT_VECTOR', base), ('inner', 'FLOAT', side.reshape(-1, 3)[:, 1])):     # lets the skin know where it is, however the hand bends
            hand_me.attributes.new(n, kind, 'POINT').data.foreach_set('vector' if v.ndim > 1 else 'value', v.astype(np.float32).ravel())
        # right hand: goes from relaxed to pointing to flat. left hand: closed round a cup
        self.hand = self.part('hand', hand_me.copy(), self.hand_skin(skin), None)
        self.hand.shape_key_add(name='as it is')
        for n in ('flat', 'point', 'relax'):
            self.hand.shape_key_add(name=n).data.foreach_set('co', bend(base, POSES[n]).astype(np.float32).ravel())
        other = hand_me
        other.vertices.foreach_set('co', (bend(base, POSES['hold']) * (-1, 1, 1)).astype(np.float32).ravel())
        other.flip_normals()
        self.left = self.part('left', other, self.hand.data.materials[0], None)
        nail = Look('nail', (.62, .33, .26), .28, coat=.5, coat_rough=.15).m
        for o in (self.hand, self.left):
            o.rotation_mode = 'QUATERNION'
            o.data.materials.append(nail)
            sets = o.data.attributes.get('.sculpt_face_set')
            if sets:
                o.data.polygons.foreach_set('material_index', [int(q.value == 10) for q in sets.data])
            arm = bpy.data.armatures.new('wrist')
            rig = k.link(bpy.data.objects.new('wrist', arm))
            rig.parent, rig.hide_render = o, True
            bpy.context.view_layer.objects.active = rig
            bpy.ops.object.mode_set(mode='EDIT')
            for n, z in (('palm', -.06), ('arm', .06)):
                e = arm.edit_bones.new(n)
                e.head, e.tail = (0, -.002, -.004), (0, -.002, z)
            bpy.ops.object.mode_set(mode='OBJECT')
            self.wrists['R' if o is self.hand else 'L'] = rig.pose.bones['arm']
            up = np.clip((base[:, 2] + .024) / .036, 0, 1)
            up = up * up * (3 - 2 * up)
            for n, w in (('palm', 1 - up), ('arm', up)):
                g = o.vertex_groups.new(name=n)
                for i, v in enumerate(w):
                    if v > 0:
                        g.add([i], float(v), 'REPLACE')
            d = o.modifiers.new('wrist', 'ARMATURE')
            d.object, d.use_deform_preserve_volume = rig, True
            q = o.modifiers.new('s', 'SUBSURF')
            q.levels = q.render_levels = 1
        self.cup()
        self.hold(0.)

    def cup(self):
        """Station coffee, to go. Its axis runs along the hand's x."""
        paper, lid = Look('paper', (.72, .68, .60), .7), Look('lid', (.02, .02, .022), .35, coat=.2)
        band = Look('band', (.36, .20, .09), .85)
        w = band.node('TexWave', Scale=1.)
        band.l.new(band.where('UV', (0, 0, 0)), w.inputs['Vector'])
        o = k.link(bpy.data.objects.new('cup', None))
        for m, prof in ((paper, [(0, 0), (.0275, 0), (.028, .001), (.0385, .100)]), (band, [(.0305, .026), (.0318, .027), (.0364, .070), (.0352, .071)]),
                        (lid, [(.0385, .096), (.0415, .097), (.0415, .102), (.0395, .104), (.0385, .112), (.0365, .113), (.0355, .108), (0, .108)])):
            n = 72
            pts = [(rr * math.cos(2 * math.pi * i / n), rr * math.sin(2 * math.pi * i / n), z) for rr, z in prof for i in range(n)]
            fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
            c = k.mesh('cup', pts, fs, m.m)
            b = c.modifiers.new('e', 'EDGE_SPLIT')
            b.split_angle = math.radians(40)
            c.parent = o
        o.parent, o.location, o.rotation_euler = self.left, (-.002, .050, -.088), (0, math.radians(-90), 0)
        o.location.x = .050

    def part(self, name, me, m, parent):
        me.materials.clear()
        me.materials.append(m)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        o = k.link(bpy.data.objects.new(name, me))
        o.parent = parent or self.body
        return o

    def skin(self, color, blush=1.):
        c = V(color)
        s = Look('skin', color, .5, sss=.22, sss_size=.16, coat=.06, coat_rough=.35)
        red = (c.x * 1.02, c.y * .62, c.z * .60)
        base = s.mix(tuple(color), red, s.ramp(s.noise(16, detail=5), 0, .55, .42, .72))
        if blush:                                       # colder nose and cheeks: it is winter out there
            g = s.node('TexGradient')
            g.gradient_type = 'SPHERICAL'
            p = s.node('Mapping')
            p.inputs['Location'].default_value, p.inputs['Scale'].default_value = (0, 1.95, -1.02), (11, 15, 14)
            tc = s.node('TexCoord')
            s.l.new(tc.outputs['Object'], p.inputs['Vector'])
            s.l.new(p.outputs[0], g.inputs[0])
            base = s.mix(base, (c.x, c.y * .42, c.z * .40), s.ramp(g.outputs[0], 0, .5))
        base = s.mix(base, (c.x * .45, c.y * .32, c.z * .30), s.ramp(s.noise(210, detail=1), 0, .35, .70, .80))
        s.paint(base).set('Roughness', s.ramp(s.noise(60), .38, .60, .3, .7))
        v = s.node('TexVoronoi', Scale=1.)
        s.l.new(s.where('Object', 620.), v.inputs['Vector'])
        return s.bump(v.outputs[0], .00045, .6).bump(s.noise(70, detail=5), .0009, .5).m

    def hand_skin(self, color):
        """Skin with palm lines, finger creases and knuckles, drawn over the open hand and carried along when it bends."""
        f = f'{CACHE}/hand_lines.png'
        X, Z, W, H = (-.07, .11), (-.215, .085), 1080, 1800
        if not os.path.exists(f):
            from PIL import Image, ImageDraw, ImageFilter
            spot = lambda x, z: ((x - X[0]) / (X[1] - X[0]) * W, (Z[1] - z) / (Z[1] - Z[0]) * H)
            sheets = [Image.new('L', (W, H), 0) for _ in range(3)]                 # palm lines, knuckles on the back, red places
            palm, back, red = (ImageDraw.Draw(i) for i in sheets)

            def line(q, pts, w, deep=255):
                a = [V((*p, 0)) for p in pts]
                a = [a[0]] + a + [a[-1]]
                out = []
                for p0, p1, p2, p3 in zip(a, a[1:], a[2:], a[3:]):
                    for i in range(60):
                        t = i / 60
                        out.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
                for i, p in enumerate(out):
                    e = 1.25 * w * (.35 + .65 * math.sin(math.pi * min(1, i / len(out) + .08)))
                    x, y = spot(p.x, p.y)
                    q.ellipse([x - e, y - e, x + e, y + e], fill=deep)
            line(palm, [(-.037, -.076), (-.018, -.074), (.004, -.083), (.018, -.096)], 4.2)
            line(palm, [(.041, -.074), (.020, -.066), (-.004, -.056), (-.024, -.044)], 4.0)
            line(palm, [(.041, -.077), (.022, -.066), (.010, -.044), (.007, -.018), (.011, -.004)], 4.6)
            line(palm, [(.001, -.012), (.000, -.040), (.004, -.070)], 2.0, 130)
            line(palm, [(-.028, .001), (0, .004), (.029, .000)], 3.4)
            line(palm, [(-.028, .008), (0, .0105), (.029, .007)], 2.4, 170)
            for n, j in JOINTS.items():
                j = [V((p[0], p[2], 0)) for p in j]
                wide = .0085 if n != 'thumb' else .0105
                for c in range(3):
                    d = (j[c + 1] - j[c]).normalized()
                    s, p = V((-d.y, d.x, 0)), j[c] + d * (.022 if c == 0 and n != 'thumb' else 0)
                    for o in ((-.0011, .0011) if c < 2 else (0,)):
                        line(palm, [(p + s * (u * wide) + d * (o + .0012 * (1 - u * u)))[:2] for u in (-1, -.5, 0, .5, 1)], 2.8 if c < 2 else 2.4, 210)
                    if c:
                        for o in (-.0036, -.0018, 0, .0018, .0036):
                            line(back, [(p + s * (u * wide * .62) + d * (o * (1 + .35 * u * u)))[:2] for u in (-1, -.4, .3, 1)], 1.7, 150)
                    x, y = spot(*j[c][:2])
                    e = 62 if c == 0 else 44
                    red.ellipse([x - e, y - e, x + e, y + e], fill=120)
                x, y = spot(*j[3][:2])
                red.ellipse([x - 62, y - 70, x + 62, y + 70], fill=235)
            for x, z, a, b in ((.040, -.040, 120, 170), (-.028, -.040, 80, 190), (.010, -.090, 220, 70)):      # the soft pads
                x, y = spot(x, z)
                red.ellipse([x - a, y - b, x + a, y + b], fill=130)
            sheets = [i.filter(ImageFilter.GaussianBlur(b)) for i, b in zip(sheets, (3.2, 3.0, 34))]
            os.makedirs(CACHE, exist_ok=True)
            Image.merge('RGB', sheets).save(f)
        c, s = V(color), Look('hand', color, .5, sss=.16, sss_size=.10, coat=.05, coat_rough=.35)
        rest, side = s.node('Attribute'), s.node('Attribute')
        rest.attribute_name, side.attribute_name = 'rest', 'inner'
        turn, move, t = s.node('CombineXYZ'), s.node('SeparateXYZ'), s.node('TexImage')
        t.image = bpy.data.images.load(f, check_existing=True)
        t.image.colorspace_settings.name = 'Non-Color'
        s.l.new(rest.outputs['Vector'], move.inputs[0])
        s.l.new(s.ramp(move.outputs[0], 0, 1, *X), turn.inputs[0])
        s.l.new(s.ramp(move.outputs[2], 0, 1, *Z), turn.inputs[1])
        s.l.new(turn.outputs[0], t.inputs['Vector'])
        part = s.node('SeparateColor')
        s.l.new(t.outputs['Color'], part.inputs[0])
        inside, outside = s.ramp(side.outputs['Fac'], 0, 1, .05, .55), s.ramp(side.outputs['Fac'], 1, 0, -.55, -.05)

        def times(a, b):
            m = s.node('Math')
            m.operation = 'MULTIPLY'
            s.l.new(a, m.inputs[0])
            s.l.new(b, m.inputs[1])
            return m.outputs[0]
        lines, folds = times(part.outputs[0], inside), times(part.outputs[1], outside)
        skin = s.mix((c.x * .90, c.y * .84, c.z * .80), (c.x * 1.04, c.y * .98, c.z * .96), inside)
        skin = s.mix(skin, (c.x * .98, c.y * .60, c.z * .56), s.ramp(s.noise(34, detail=5), 0, .45, .42, .72))
        skin = s.mix(skin, (c.x * 1.0, c.y * .52, c.z * .47), s.ramp(part.outputs[2], 0, .62))
        skin = s.mix(skin, (c.x * .55, c.y * .24, c.z * .20), s.ramp(lines, 0, .50))
        skin = s.mix(skin, (c.x * .60, c.y * .34, c.z * .30), s.ramp(folds, 0, .42))
        s.paint(skin).set('Roughness', s.ramp(s.noise(60), .40, .60, .3, .7))
        v = s.node('TexVoronoi', Scale=1.)
        s.l.new(s.where('Object', 900.), v.inputs['Vector'])
        s.bump(v.outputs[0], .0004, .6).bump(s.noise(130, detail=5), .0006, .5)
        return s.bump(s.ramp(lines, 1, 0), .0011).bump(s.ramp(folds, 1, 0), .0007).m

    def skull(self, full, skin, hat, wool):
        from mathutils.bvhtree import BVHTree
        co = np.empty(len(full.vertices) * 3, np.float32)
        full.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        tree = BVHTree.FromPolygons([tuple(x) for x in co], [tuple(p.vertices) for p in full.polygons])
        neck = self.NECK + V((0, 0, self.HIP))
        import bmesh
        x, y, z = np.abs(co[:, 0]), co[:, 1], co[:, 2]
        front = y < -.085
        spot = lambda cx, cz, sx, sz: np.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2) * front
        co[:, 2] -= .0050 * spot(.013, 1.592, .012, .008) + .0024 * spot(.033, 1.5815, .017, .0045)
        co[:, 1] -= .0030 * spot(.010, 1.590, .009, .008)
        full.vertices.foreach_set('co', co.ravel())
        full.update()
        tree = BVHTree.FromPolygons([tuple(q) for q in co], [tuple(p.vertices) for p in full.polygons])
        me = full.copy()
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 1.40 or abs(v.co.x) > .14], context='VERTS')
        bmesh.ops.translate(bm, verts=bm.verts, vec=-neck)
        bm.to_mesh(me)
        bm.free()
        self.face = self.part('face', me, skin, self.head)
        # eyes: wet balls that can look around
        e = Look('eye', (.9, .9, .9), .25, coat=1., coat_rough=.01, sss=.1, sss_size=.05)
        tc, sep = e.node('TexCoord'), e.node('SeparateXYZ')
        e.l.new(tc.outputs['Object'], sep.inputs[0])
        y = sep.outputs[1]                              # -1 at the middle of the pupil
        fibre = e.noise(9, 'Object', 6, (6, .3, 6))
        iris = e.mix((.05, .022, .010), (.30, .15, .055), e.ramp(fibre, 0, 1, .35, .7))
        col = e.mix(iris, (.004, .004, .005), e.ramp(y, 1, 0, -.976, -.966))
        col = e.mix(col, (.03, .015, .01), e.ramp(y, 0, 1, -.880, -.862))
        white = e.mix((.62, .58, .55), (.55, .24, .20), e.ramp(e.noise(7, 'Object', 8, rough=.7), 0, .55, .55, .75))
        e.paint(e.mix(col, white, e.ramp(y, 0, 1, -.862, -.842)))
        self.eyes = []
        for x in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1)
            o = bpy.context.object
            o.data.materials.append(e.m)
            for p in o.data.polygons:
                p.use_smooth = True
            o.scale = (.01385,) * 3
            o.parent, o.location = self.head, V((x * .0329, -.1218, 1.5737)) - neck
            self.eyes.append(o)
        # brows and lashes, hair by hair
        hair = Look('hair', (.050, .026, .015), .5)
        r = random.Random(5)
        c = bpy.data.curves.new('brows', 'CURVE')
        c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', .00024, 1
        for side in (-1, 1):
            for i in range(260):
                u = r.random()
                x, z = .0100 + .043 * u, 1.5865 + .0115 * math.sin(min(1, u * 1.25) * math.pi * .58) - .004 * u ** 3 + r.uniform(-1, 1) * (.0036 - .0027 * u)
                hit = tree.ray_cast(V((side * x, -.4, z)), V((0, 1, 0)))
                if hit[0] is None:
                    continue
                out = V((side * (.35 + u * .8), -.25, .75 - 1.0 * u)).normalized()
                n = hit[1]
                step = (out - n * out.dot(n)).normalized() * r.uniform(.0042, .0068)
                sp = c.splines.new('POLY')
                sp.points.add(2)
                for q, (pt, w) in zip(sp.points, ((hit[0], .9), (hit[0] + step * .55 + n * .0011, .8), (hit[0] + step + n * .0009, .08))):
                    q.co, q.radius = (*(pt - neck), 1), w
            for i in range(46):
                a = math.radians(18 + 144 * i / 45)
                p = V((side * .0329 + .0138 * math.cos(a) * 1.02, -.1218, 1.5737)) + V((0, -.0124 + .0045 * abs(math.cos(a)), .0052 * math.sin(a) + .0004))
                sp = c.splines.new('POLY')
                sp.points.add(2)
                for q, (pt, w) in zip(sp.points, ((p, .6), (p + V((.0012 * math.cos(a), -.0032, .0003)), .5), (p + V((.0028 * math.cos(a), -.0058, .0024)), .06))):
                    q.co, q.radius = (*(pt - neck), 1), w
        c.materials.append(hair.m)
        o = k.link(bpy.data.objects.new('brows', c))
        o.parent = self.head
        # the hat: follows the skull, ribbed, with a turned-up edge and a slack top
        knit = knitted('hat', hat, (96, 26), .0022)
        mid = V((0, -.050, 1.585))

        def skull_at(a, e):
            d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            h = tree.ray_cast(mid, d)
            return (h[0] - mid).length if h[0] else .11, d
        nu, nv = 288, 60

        def cap(u, v, extra=0., rib=.0022):
            a = 2 * math.pi * u
            low = math.radians(11 - 24 * (.5 + .5 * math.sin(a)))
            e = low + (math.pi / 2 - low) * v
            rr, d = skull_at(a, e)
            rr = min(rr, .118) if e < .35 else rr       # over the ears
            slack = .030 * max(0, (v - .45) / .55) ** 1.5
            f = noise.noise(V((3 * math.cos(a), 3 * math.sin(a), 5 * v))) * .010 * v * (1 - v) * 4
            rr = rr + .010 + slack + f + extra + rib * math.cos(a * 48) * (1 - v) ** .5
            return tuple(mid + d * rr - neck)
        p, f = tube(nu, nv, cap)
        self.hat = tube_mesh('hat', nu, nv, p, knit, f)

        def cuff(u, v):
            t = 2 * math.pi * v
            hgt, thick = .30 * (.5 + .5 * math.cos(t)), .0055 * math.sin(t)
            q = V(cap(u, max(0, hgt) * .62 + .0, .0075 + thick, .0032)) + V((0, 0, -.004))
            return tuple(q)
        p, f = tube(nu, 26, cuff)
        cu = tube_mesh('cuff', nu, 26, p, knit, f, (1, .35))
        # scarf: two loose turns, high enough to hide the chin
        wool_m = knitted('scarf', wool, (104, 34), .0034)
        for i, (z, rx, ry, cy, tall, fat, seed, tip) in enumerate(((1.452, .108, .112, -.052, .040, .023, 1, .05), (1.497, .094, .112, -.066, .037, .021, 7, .16))):
            def loop(u, v):
                a, b = 2 * math.pi * u, 2 * math.pi * v
                n1 = noise.noise(V((2.2 * math.cos(a), 2.2 * math.sin(a), seed)))
                n2 = noise.noise(V((2.6 * math.cos(a), 2.6 * math.sin(a), 3.2 * math.sin(b) + seed)))
                fold = .0060 * math.sin(4 * b + 3 * n1 + 1.2 * math.sin(a * 2)) + .0045 * n2
                rad = fat + fold
                x, y = (rx + rad * math.cos(b)) * math.cos(a), cy + (ry + rad * math.cos(b)) * math.sin(a)
                zz = z + (tall + fold) * math.sin(b) + .012 * n1 - tip * (y - cy) * .6 * -1 * (1 if i else .6)
                return (x - neck.x, y - neck.y, zz - neck.z)
            p, f = tube(360, 48, loop)
            tube_mesh('scarf', 360, 48, p, wool_m, f, flip=True).parent = self.head
        self.hat.parent = cu.parent = self.head
        # a pom-pom on the hat: thousands of loose ends of wool, on its own hinge
        tip = max((v.co for v in self.hat.data.vertices), key=lambda c: c.z)
        self.pom = k.link(bpy.data.objects.new('pom', None))
        self.pom.parent, self.pom.rotation_mode, self.pom.location = self.head, 'XYZ', (tip.x, tip.y, tip.z - .006)
        ran, pts, fs, rad = random.Random(5), [], [], .036
        for i in range(5200):
            d = V([ran.gauss(0, 1) for _ in range(3)]).normalized()
            side = d.cross(V([ran.gauss(0, 1) for _ in range(3)])).normalized()
            curl, far = side.cross(d) * ran.uniform(-.006, .006), rad * ran.uniform(.86, 1.06)
            j = len(pts)
            for u, w in ((.30, .0011), (.72, .0011), (1., .0005)):
                c = d * (far * u) + curl * u * u + V((0, 0, rad * .92))
                pts += [tuple(c - side * w), tuple(c + side * w)]
            fs += [(j, j + 1, j + 3, j + 2), (j + 2, j + 3, j + 5, j + 4)]
        fur = Look('pom', hat, .95, sheen=.1)
        depth = fur.node('TexGradient')
        depth.gradient_type = 'SPHERICAL'
        put = fur.node('Mapping')
        put.inputs['Location'].default_value, put.inputs['Scale'].default_value = (0, 0, -.92), (1 / rad,) * 3
        c = fur.node('TexCoord')
        fur.l.new(c.outputs['Object'], put.inputs['Vector'])
        fur.l.new(put.outputs[0], depth.inputs[0])
        fur.paint(fur.mix((min(1, hat[0] * 1.15), min(1, hat[1] * 1.35), min(1, hat[2] * 1.9)), tuple(x * .30 for x in hat), fur.ramp(depth.outputs[0], 0, 1, .16, .62)))
        o = k.mesh('pom', pts, fs, fur.m)
        o.parent = self.pom
        # the loose end of the scarf, hanging in front of the jacket
        self.tail(wool)

    def tail(self, wool):
        length, wide, n = .29, .046, 4
        arm = bpy.data.armatures.new('tail')
        rig = k.link(bpy.data.objects.new('tail', arm))
        rig.parent, rig.location, rig.hide_render = self.body, (-.058, -.178, .492), True
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode='EDIT')
        last = None
        for i in range(n):
            e = arm.edit_bones.new(f't{i}')
            e.head, e.tail, e.parent = (0, -.018, -length * i / n), (0, -.018, -length * (i + 1) / n), last
            last = e
        bpy.ops.object.mode_set(mode='OBJECT')
        self.tails = [rig.pose.bones[f't{i}'] for i in range(n)]

        def at(u, v):
            a, z = 2 * math.pi * u, -length * v
            x = wide * math.cos(a) * (1 + .07 * noise.noise(V((0, v * 4, 3))))
            out = -.040 * k.smooth(v / .55)                                                   # over the curve of the chest
            return x + .006 * math.sin(v * 7), out + .0095 * math.sin(a) + .0075 * math.sin(x * 95 + 2.2 * math.sin(v * 5)) * min(1, .3 + v), z
        nu, nv = 120, 90
        pts, faces = tube(nu, nv, at)
        strip = tube_mesh('tail', nu, nv, pts, knitted('tail', wool, (28, 36), .0034), faces, flip=True)
        fp, ff, ran = [], [], random.Random(8)
        for i in range(15):                                                                    # the fringe
            x = -wide * .93 + 2 * wide * .93 * i / 14
            y = at(math.acos(max(-1, min(1, x / wide))) / (2 * math.pi), 1)[1]
            for q in range(3):
                bx, by, ph = x + ran.uniform(-.002, .002), y + ran.uniform(-.004, .004), ran.uniform(0, 6)
                j, deep = len(fp), ran.uniform(.034, .046)
                for a in range(9):
                    for b in range(6):
                        t = 2 * math.pi * b / 6
                        fp.append((bx + .0016 * math.cos(t) + .003 * math.sin(a * .7 + ph), by + .0016 * math.sin(t), -length + .004 - deep * a / 8))
                ff += [(j + a * 6 + b, j + a * 6 + (b + 1) % 6, j + (a + 1) * 6 + (b + 1) % 6, j + (a + 1) * 6 + b) for a in range(8) for b in range(6)]
        yarn = Look('yarn', tuple(c * .8 for c in wool), .95, sheen=.1)
        for o in (strip, k.mesh('fringe', fp, ff, yarn.m)):
            o.parent = rig
            z = [-v.co.z / length * n - .5 for v in o.data.vertices]
            for i in range(n):
                g = o.vertex_groups.new(name=f't{i}')
                for j, q in enumerate(z):
                    q = max(0, min(n - 1, q))
                    w = max(0, 1 - abs(q - i))
                    if w > 0:
                        g.add([j], w, 'REPLACE')
            o.modifiers.new('tail', 'ARMATURE').object = rig

    def hang(self, lean, push=0., side=0.):
        """Loose things: the scarf end hangs straight down however far he leans, and swings by push and side (radians). The pom-pom follows."""
        X, Y = V((1, 0, 0)), V((0, 1, 0))
        out = max(-.03, lean + push)                                                           # it can't go into the chest
        for i, (pb, w) in enumerate(zip(self.tails, (.34, .30, .22, .14))):
            q = Quaternion(X, -(out * w + push * .10 * i * (1 if out > 0 else 0))) @ Quaternion(Y, side * w * 1.4)
            m = pb.bone.matrix_local.to_quaternion()
            pb.rotation_quaternion = m.inverted() @ q @ m
        self.pom.rotation_euler = (-.25 * lean - .9 * push, .9 * side, 0)

    def clothes(self, full, color):
        n = Look('nylon', color, .36, coat=.22, coat_rough=.28, sheen=.08)
        n.paint(n.mix(color, tuple(c * .55 for c in color), n.ramp(n.noise(7, detail=6), 0, .5, .45, .75)))
        n.set('Roughness', n.ramp(n.noise(11, detail=5), .28, .50, .3, .7))
        n.bump(n.noise(24, detail=5, rough=.55), .0045, .7).bump(n.noise(1500, detail=1), .0003, .5)
        nylon, h = n.m, self.HIP
        form = [(.73, .205, .160, -.018), (.90, .214, .166, -.018), (1.05, .206, .162, -.022), (1.20, .214, .163, -.022), (1.30, .212, .150, -.016), (1.36, .186, .130, -.010),
                (1.405, .128, .108, -.010), (1.445, .092, .098, -.014)]

        def torso(u, v):
            z = form[0][0] + (form[-1][0] - form[0][0]) * v
            hw, hd, cy = between(form, z)
            x, y = ring(hw, hd, cy, 2.5, 2 * math.pi * u)
            return x, y, z - h
        rows = [i / 9.5 for i in range(1, 10)]
        nu, nv = 280, 170
        p, f = quilted('torso', nu, nv, torso, rows, (.75,), 17., .06)
        tube_mesh('torso', nu, nv, p, nylon, f, (6, 5)).parent = self.body

        def collar(u, v):
            t = v * 2
            z, out = (1.425 + .052 * t, .004) if t < 1 else (1.477 - .052 * (t - 1), -.012)
            hw, hd = .094 + .004 * min(t, 2 - t) + out, .102 + .002 * min(t, 2 - t) + out
            x, y = ring(hw, hd, -.026, 2.2, 2 * math.pi * u)
            return x, y, z - h - .018 * (y < -.026) * (-(y + .026) / .11)
        p, f = quilted('collar', 240, 64, collar, (.25, .5, .75), (), 9., .04)
        tube_mesh('collar', 240, 64, p, nylon, f, (4, 1)).parent = self.body
        # the zip
        dark, brass = Look('tape', (.05, .012, .012), .8).m, Look('teeth', (.70, .72, .75), .3, 1).m
        zy = lambda z: ring(*between(form, z)[:3], 2.5, -math.pi / 2)[1]
        tape = k.pipe(dark, [(0, zy(z) - .001, z - h) for z in np.linspace(.735, 1.435, 60)], .0042)
        tape.parent = self.body
        tooth = k.box(brass, (0, 0, 0), (.0062, .0034, .0016), .0004)
        tooth.parent, tooth.location = self.body, (0, zy(.75) - .0055, .75 - h)
        for i, z in enumerate(np.linspace(.753, 1.43, 220)):
            c = k.copy(tooth, (.0008 * (-1) ** i, zy(z) - .0052, z - h))
            c.parent = self.body
        pull = k.box(brass, (0, zy(1.40) - .012, 1.40 - h), (.007, .003, .024), .0012, (.25, 0, .1))
        pull.parent = self.body

        def sleeve(length, r0, r1, cap0, cap1):
            def at(u, v):
                a, z = 2 * math.pi * u, -cap0 + (length + cap0 + cap1) * v
                end = max(.0004, 1 - (z / cap0) ** 2) ** .5 if z < 0 else 1        # round over the shoulder and the elbow
                if cap1 and z > length:
                    end = max(.0004, 1 - ((z - length) / cap1) ** 2) ** .5
                rr = (r0 + (r1 - r0) * v) * end
                return rr * math.cos(a), rr * 1.03 * math.sin(a), -z
            return at
        rows = [i / 5 for i in range(1, 5)]
        p1, f1 = quilted('upper', 150, 110, sleeve(self.UP, .080, .067, .062, .050), rows, (), 15., .05, True)
        p2, f2 = quilted('fore', 150, 100, sleeve(self.FORE, .068, .043, .055, 0), rows, (), 15., .05, True)
        cuff_m = Look('rib', tuple(c * .45 for c in color), .85, sheen=.2).m
        def rib(u, v):
            a, w = 2 * math.pi * u, .0012 * math.cos(2 * math.pi * u * 38)
            rr = .0375 - .0065 * min(1, v * 1.6) + .0025 * math.sin(math.pi * v) + w if v < .9 else .0335 - .012 * (v - .9) * 10 + w
            return rr * math.cos(a) + .002, rr * 1.03 * math.sin(a) - .0035, -self.FORE + .020 - .050 * min(v, .93)
        p3, f3 = tube(150, 40, rib)
        self.arms = {}
        for side in ('R', 'L'):
            a, b = tube_mesh('upper', 150, 110, p1, nylon, f1, (3, 3)), tube_mesh('fore', 150, 100, p2, nylon, f2, (3, 3))
            c = tube_mesh('rib', 150, 40, p3, cuff_m, f3)
            c.parent = b
            for o in (a, b):
                o.parent, o.rotation_mode = self.body, 'QUATERNION'
            self.arms[side] = (a, b)
        self.legs()

    def reach_to(self, side, wrist, elbow_out):
        """Bends one arm so its wrist gets to a spot. Too far away: the arm goes straight."""
        s = V(self.SHOULDER)
        if side == 'L':
            s.x = -s.x
        d, low = wrist - s, self.FORE + self.WRIST
        far = min(d.length, (self.UP + low) * .995)
        d.normalize()
        out = (elbow_out - d * elbow_out.dot(d)).normalized()
        c = (self.UP ** 2 + far ** 2 - low ** 2) / (2 * self.UP * far)
        c = min(1, max(-1, c))
        elbow = s + (d * c + out * math.sqrt(1 - c * c)) * self.UP
        end = s + d * far
        for o, a, b in ((self.arms[side][0], s, elbow), (self.arms[side][1], elbow, end)):
            q = (b - a).to_track_quat('-Z', 'Y')
            if o.rotation_quaternion.dot(q) < 0:
                q = Quaternion([-x for x in q])
            o.location, o.rotation_quaternion = a, q
        self.elbow[side] = elbow - end
        return end

    def relaxed(self, side, twist=1., curl=.22):
        """How a hand hangs when it has nothing to do: in line with the forearm, a little bent. Use after reach_to()."""
        return V((0, 0, 1)).rotation_difference(self.elbow[side].normalized()) @ Quaternion(V((0, 0, 1)), twist) @ Quaternion(V((1, 0, 0)), curl)

    def wrist(self, side, most=60.):
        """Bends the skin at the wrist, so the hand goes one way and the forearm stays inside its sleeve. Call it after the hand is turned.
        Returns the bend in degrees. Real wrists stop at about 75, so past `most` the whole hand turns instead."""
        o = self.hand if side == 'R' else self.left
        arm, up = self.elbow[side].normalized(), o.rotation_quaternion @ V((0, 0, 1))
        bend = math.degrees(up.angle(arm))
        if bend > most:
            o.rotation_quaternion = Quaternion(up.cross(arm).normalized(), math.radians(bend - most)) @ o.rotation_quaternion
        pb = self.wrists[side]
        q = V((0, 0, 1)).rotation_difference(o.rotation_quaternion.inverted() @ self.elbow[side].normalized())
        m = pb.bone.matrix_local.to_quaternion()
        new = m.inverted() @ q @ m
        if pb.rotation_quaternion.dot(new) < 0:
            new.negate()
        pb.rotation_quaternion = new
        return math.degrees(2 * math.acos(min(1, abs(q.w))))

    def hold(self, lean, wrist=(.175, -.265, .125)):
        """The left arm holds the cup in front, and keeps it upright when he leans."""
        self.left.location = self.reach_to('L', V(wrist), V((1, .5, -1)))
        m = Matrix(((0, -1, 0), (0, 0, 1), (-1, 0, 0)))       # fingers forward, palm inward, thumb on top
        turn = Quaternion(V((0, 0, 1)), math.radians(38)) @ m.to_quaternion()
        self.left.rotation_quaternion = Quaternion(V((1, 0, 0)), -lean) @ turn
        self.wrist('L')

    def legs(self):
        """ground is where he stands, in metres, z = 0 is the floor. Set it once; stand() does the rest."""
        self.ground = g = k.link(bpy.data.objects.new('ground', None))
        arm = bpy.data.armatures.new('legs')
        rig = k.link(bpy.data.objects.new('legs', arm))
        rig.parent, rig.hide_render = g, True
        self.TOP, self.KNEE, self.ANKLE = V((.098, 0, .90)), V((.100, -.012, .48)), V((.102, .012, .085))
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode='EDIT')
        for n, x in (('L', 1), ('R', -1)):
            f = V((x, 1, 1))
            for b, p, q in (('thigh', self.TOP, self.KNEE), ('shin', self.KNEE, self.ANKLE)):
                e = arm.edit_bones.new(b + n)
                e.head, e.tail = p * f, q * f
        bpy.ops.object.mode_set(mode='OBJECT')
        self.bones = {b.name: b for b in rig.pose.bones}
        form = [(.035, .076, .092, .004), (.10, .073, .086, .008), (.28, .074, .084, .010), (.48, .078, .086, -.004), (.66, .090, .102, 0), (.80, .098, .118, 0), (.93, .100, .128, .004)]

        def at(u, v):
            z = .93 - .895 * v
            rx, ry, cy = between(form, z)
            a = 2 * math.pi * u
            return .100 + rx * math.cos(a), cy + ry * math.sin(a), z
        nu, nv = 132, 190
        pts, faces = tube(nu, nv, at)
        faces = [q[::-1] for q in faces]
        ran = random.Random(3)
        pts = [tuple(c + ran.uniform(-.0008, .0008) for c in p) for p in pts]
        pins = list(range(nu)) + list(range(nv * nu, (nv + 1) * nu))
        p = blow('leg', pts, faces, pressure=.9, frames=40, pins=pins, grow=.13, stiff=12, bend=.9, mass=.3, air=3, gravity=5)
        denim = Look('denim', (.05, .08, .16), .85, sheen=.1).scan('denim_fabric', (6, 11, 1), (.040, .075, .17), .0009)
        cloth = denim.color
        worn = denim.ramp(denim.noise(5.5, detail=7, rough=.6), 0, .55, .45, .78)
        denim.paint(denim.mix(cloth, (.13, .20, .34), worn))
        for n, x in (('L', 1), ('R', -1)):
            q = p * (x, 1, 1)
            o = tube_mesh('leg' + n, nu, nv, q, denim.m, faces if x > 0 else [f[::-1] for f in faces])
            o.parent = g
            low = np.clip((.48 - q[:, 2]) / .15 + .5, 0, 1)
            low = low * low * (3 - 2 * low)
            for b, w in (('thigh', 1 - low), ('shin', low)):
                vg = o.vertex_groups.new(name=b + n)
                for i, v in enumerate(w):
                    if v > .001:
                        vg.add([i], float(v), 'REPLACE')
            o.modifiers.new('rig', 'ARMATURE').object = rig
        # shoes: a rubber sole, a leather top, laces
        rubber, leather = Look('sole', (.62, .60, .55), .75), Look('leather', (.10, .055, .028), .42, coat=.25, coat_rough=.3)
        leather.bump(leather.noise(120, detail=6), .0008, .7)
        wide = [(0, .020), (.06, .034), (.25, .037), (.45, .036), (.70, .047), (.86, .043), (.96, .028), (1, .006)]
        high = [(0, .085), (.05, .108), (.34, .112), (.50, .078), (.72, .052), (.90, .040), (.97, .026), (1, .008)]
        long = lambda t: .085 - .290 * t
        nt, na = 60, 28
        up = [(between(wide, i / nt)[0] * math.cos(math.pi * j / na), long(i / nt), .020 + between(high, i / nt)[0] * max(0, math.sin(math.pi * j / na)) ** .75) for i in range(nt + 1) for j in range(na + 1)]
        fs = [(i * (na + 1) + j, i * (na + 1) + j + 1, (i + 1) * (na + 1) + j + 1, (i + 1) * (na + 1) + j) for i in range(nt) for j in range(na)]
        edge = [(between(wide, t)[0] * 1.10 + .002, long(t) * 1.03) for t in np.linspace(0, 1, 40)]
        outline = edge + [(-x, y) for x, y in edge[::-1]]
        m = len(outline)
        so = [(x * q, y, z) for z, q in ((0, .96), (.004, 1), (.022, 1), (.026, .95)) for x, y in outline]
        sf = [(a * m + i, a * m + (i + 1) % m, (a + 1) * m + (i + 1) % m, (a + 1) * m + i) for a in range(3) for i in range(m)] + [tuple(range(m))[::-1], tuple(range(3 * m, 4 * m))]
        self.feet = {}
        for n, x in (('L', 1), ('R', -1)):
            f = k.link(bpy.data.objects.new('foot' + n, None))
            f.parent = g
            for o in (k.mesh('upper', up, fs, leather.m), k.mesh('sole', so, sf, rubber.m)):
                o.parent, o.location = f, (0, 0, -self.ANKLE.z)
            for i in range(5):
                t = .40 + .07 * i
                w, hh = between(wide, t)[0] * .55, .020 + between(high, t)[0]
                l = k.pipe(rubber.m, [(w * math.cos(a) * (1 if i % 2 else -1), long(t) + .010 * math.cos(a), hh * .97 + .006 * math.sin(a)) for a in np.linspace(.25, math.pi - .25, 12)], .0024)
                l.parent, l.location = f, (0, 0, -self.ANKLE.z)
            self.feet[n] = f

    def stand(self, hips, lean, feet):
        """hips: where the hips are in ground metres. feet: {'L': (x, y, height, toe up), 'R': ...}. The knees find their own place."""
        turn = Quaternion(V((1, 0, 0)), lean)
        for n, x in (('L', 1), ('R', -1)):
            f = V((x, 1, 1))
            fx, fy, up, tip = feet[n]
            foot = V((fx, fy, self.ANKLE.z + up))
            self.feet[n].location = foot
            self.feet[n].rotation_euler = (-tip, 0, math.radians(9) * x)
            top = hips + turn @ (self.TOP * f - V((0, 0, self.HIP)))
            a, b = (self.KNEE - self.TOP).length, (self.ANKLE - self.KNEE).length
            d = foot - top
            far = min(d.length, (a + b) * .998)
            d.normalize()
            out = V((x * .22, -1, 0))
            out = (out - d * out.dot(d)).normalized()
            c = min(1, max(-1, (a * a + far * far - b * b) / (2 * a * far)))
            knee = top + (d * c + out * math.sqrt(1 - c * c)) * a
            for name, p, q, p0, q0 in (('thigh', top, knee, self.TOP * f, self.KNEE * f), ('shin', knee, top + d * far, self.KNEE * f, self.ANKLE * f)):
                pb = self.bones[name + n]
                old = pb.rotation_quaternion.copy()
                rot = (q0 - p0).rotation_difference(q - p).to_matrix().to_4x4()
                m = pb.bone.matrix_local
                pb.matrix_basis = m.inverted() @ Matrix.Translation(p) @ rot @ Matrix.Translation(-p0) @ m
                if pb.rotation_quaternion.dot(old) < 0:
                    pb.rotation_quaternion = [-c for c in pb.rotation_quaternion]

    def moving(self):
        return [self.body, self.head, self.hand, self.left, *self.arms['R'], *self.arms['L'], *self.eyes, *self.bones.values(), *self.wrists.values(), *self.feet.values(), *self.tails, self.pom]
