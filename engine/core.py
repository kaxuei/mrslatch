"""The 3D half of the engine: picks the graphics card, sets the quality, and gives an episode its tools.
An episode never talks to Blender directly unless it wants to. See episodes/vending.py."""
import math
import os
import random

import bpy
from mathutils import Vector as V

FPS = 24
# mode: width, height, samples, noise threshold
QUALITY = {'preview': (432, 768, 8, .10), 'look': (1080, 1920, 64, .02), 'final': (1080, 1920, 40, .035)}
HERE = os.path.dirname(os.path.abspath(__file__))


# ---------- the machine ----------
def pick_device(force_cpu=False):
    """Fastest thing in this computer. Returns (kind, names). OPTIX is the good one on an NVIDIA RTX card."""
    if not force_cpu:
        p = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
            try:
                p.compute_device_type = kind
                p.refresh_devices()
            except Exception:
                continue
            cards = [d for d in p.devices if d.type == kind]
            if cards:
                for d in p.devices:
                    d.use = d.type == kind      # the processor would only hold the card back
                return kind, [d.name for d in cards]
    return 'CPU', [f'{os.cpu_count()} processor threads']


def start(mode='preview', force_cpu=False, scale=1.0, samples=None):
    """An empty scene with every speed setting in place."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    w, h, spp, noise = QUALITY[mode]
    s.render.engine = 'CYCLES'
    kind, names = pick_device(force_cpu)
    s.cycles.device = 'CPU' if kind == 'CPU' else 'GPU'
    s.render.resolution_x, s.render.resolution_y = int(w * scale) // 2 * 2, int(h * scale) // 2 * 2
    s.render.fps = FPS
    c = s.cycles
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = samples or spp, True, noise
    c.use_denoising = True
    try:
        c.denoiser = 'OPTIX' if kind == 'OPTIX' else 'OPENIMAGEDENOISE'
    except TypeError:
        pass
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 6, 3, 3
    c.transmission_bounces, c.transparent_max_bounces = 4, 6
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4                 # no white sparkles
    s.render.use_persistent_data = True         # keep the scene on the card between frames: the biggest saving
    s.render.use_motion_blur, s.render.motion_blur_shutter = True, .5
    s.render.image_settings.file_format, s.render.image_settings.compression = 'PNG', 15
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Punchy'
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    s['device'] = f'{kind}: {", ".join(names)}'
    return s


# ---------- movement ----------
def smooth(x):
    x = min(1, max(0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


def track(*keys):
    """track((0, 1), (2, 5)) is a function of time that glides from 1 to 5. Values may be numbers or tuples."""
    def f(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if t < b:
                u = smooth((t - a) / (b - a))
                return tuple(x + (y - x) * u for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * u
        return keys[-1][1]
    return f


def wobble(t, seed=0, speed=1.0):
    """Never repeats, stays between about -1 and 1. For breathing and hands that aren't steady."""
    return (math.sin(t * 1.7 * speed + seed) + math.sin(t * 2.9 * speed + seed * 2.3) * .6 + math.sin(t * 5.3 * speed + seed * 4.1) * .25) / 1.85


def jolt(t, hits, fall=7., rate=34.):
    """The picture shakes after each hit. hits: [(time, strength)]"""
    return sum(k * math.exp(-fall * (t - a)) * math.sin(rate * (t - a)) for a, k in hits if t >= a)


def leap(t, start, length, wind=.10, over=.09):
    """Goes from 0 to 1 like something with weight: pulls back a little first, goes, passes the mark and settles."""
    w = min(.35, length * .7)
    back = smooth((t - start + w) / w) * (1 - smooth((t - start) / (length * .5)))
    s = max(0, t - start - length * .90)
    return smooth((t - start) / length) - wind * back + over * smooth(s / .12) * math.exp(-6 * s) * math.cos(11 * s)


def trail(f, t, rate=1.6, fall=3.5):
    """How far something loose lags behind, or swings past, the thing it hangs on. f(t) is where that thing is.
    The body stops, the scarf doesn't."""
    dt, w = 1 / 30, 2 * math.pi * rate
    v = [f(t - i * dt) for i in range(-1, 46)]
    return -sum((v[i - 1] - 2 * v[i] + v[i + 1]) / dt * math.exp(-fall * (i - 1) * dt) * math.sin(w * (i - 1) * dt) / w for i in range(1, 46))


def bake(moving, pose, frames):
    """Turns pose(t) into real keyframes, so motion blur is right and any frame can be drawn on its own."""
    for f in range(-1, frames + 2):
        pose(f / FPS)
        for o in moving:
            if getattr(o, 'type', '') == 'CAMERA':
                for path in ('focus_distance', 'aperture_fstop'):
                    o.data.dof.keyframe_insert(path, frame=f)
            if getattr(o, 'type', '') == 'LIGHT':
                o.data.keyframe_insert('energy', frame=f)
            keys = getattr(getattr(o, 'data', None), 'shape_keys', None)
            for q in keys.key_blocks[1:] if keys else ():
                q.keyframe_insert('value', frame=f)
            for path in ('location', 'rotation_quaternion' if getattr(o, 'rotation_mode', '') == 'QUATERNION' else 'rotation_euler', 'scale'):
                if hasattr(o, path):
                    o.keyframe_insert(path, frame=f)


# ---------- things ----------
def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def mat(name, color=(.8, .8, .8), rough=.5, metal=0., coat=0., glow=0., see=0., sss=0., bump=0., grain=40, image=None):
    """One surface. glow lights things up, see lets light through, image is a picture file wrapped by the shape's own map."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    for k, v in {'Base Color': (*color, 1), 'Roughness': rough, 'Metallic': metal, 'Coat Weight': coat, 'Transmission Weight': see, 'Subsurface Weight': sss}.items():
        b.inputs[k].default_value = v
    if glow:
        b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (*color, 1), glow
    if image:
        t = n.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(image)
        l.new(t.outputs['Color'], b.inputs['Base Color'])
        if glow:
            l.new(t.outputs['Color'], b.inputs['Emission Color'])
    if bump:
        c, t, u = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeBump')
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = grain, 4
        u.inputs['Strength'].default_value, u.inputs['Distance'].default_value = bump, .02
        l.new(c.outputs['Object'], t.inputs['Vector'])
        l.new(t.outputs[0], u.inputs['Height'])
        l.new(u.outputs[0], b.inputs['Normal'])
    return m


def pane(name='pane', shine=.16):
    """A big sheet of glass, cheap to draw: you see straight through it, plus a faint mirror image."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    out = next(x for x in n if x.type == 'OUTPUT_MATERIAL')
    clear, gloss, mix, edge = (n.new('ShaderNode' + k) for k in ('BsdfTransparent', 'BsdfGlossy', 'MixShader', 'LayerWeight'))
    gloss.inputs['Roughness'].default_value, edge.inputs['Blend'].default_value = .02, shine
    l.new(edge.outputs['Fresnel'], mix.inputs[0])
    l.new(clear.outputs[0], mix.inputs[1])
    l.new(gloss.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs['Surface'])
    return m


def mesh(name, verts, faces, m, uv=None, soft=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uv:
        layer = me.uv_layers.new()
        for loop in me.loops:
            layer.data[loop.index].uv = uv[loop.vertex_index]
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = soft
    me.update()
    return link(bpy.data.objects.new(name, me))


def copy(o, loc=(0, 0, 0), rot=(0, 0, 0)):
    """A second one that costs no extra memory."""
    c = link(bpy.data.objects.new(o.name, o.data))
    for q in o.modifiers:
        n = c.modifiers.new(q.name, q.type)
        if q.type == 'BEVEL':
            n.width, n.segments = q.width, q.segments
    c.location, c.rotation_euler = loc, rot
    return c


def box(m, loc, size, bevel=.02, rot=(0, 0, 0)):
    x, y, z = (a / 2 for a in size)
    v = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    o = mesh('box', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, soft=bevel > 0)
    o.location, o.rotation_euler = loc, rot
    if bevel:
        q = o.modifiers.new('b', 'BEVEL')
        q.width, q.segments = bevel, 3
        o.modifiers.new('n', 'WEIGHTED_NORMAL')
    return o


def pipe(m, points, r, closed=False):
    c = bpy.data.curves.new('pipe', 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = '3D', r, 4, True
    s = c.splines.new('POLY')
    s.points.add(len(points) - 1)
    for p, q in zip(s.points, points):
        p.co = (*q, 1)
    s.use_cyclic_u, s.use_smooth = closed, True
    c.materials.append(m)
    return link(bpy.data.objects.new('pipe', c))


def clay(m, balls, fine=.08):
    """Soft shapes melted together out of balls: [(x, y, z, radius)]. Good for hands."""
    d = bpy.data.metaballs.new('clay')
    d.resolution = d.render_resolution = fine
    o = link(bpy.data.objects.new('clay', d))
    for x, y, z, r in balls:
        e = d.elements.new()
        e.co, e.radius = (x, y, z), r * 1.75
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    me.materials.clear()
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    return link(bpy.data.objects.new('clay', me))


def lamp(loc, to, size, power, color=(1, 1, 1), size_y=None):
    d = bpy.data.lights.new('lamp', 'AREA')
    d.energy, d.color, d.size = power, color, size
    if size_y:
        d.shape, d.size_y = 'RECTANGLE', size_y
    o = link(bpy.data.objects.new('lamp', d))
    o.location, o.rotation_euler = loc, (V(to) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False                      # you see what it lights, never the lamp
    return o


def sky(color, power=1.):
    w = bpy.data.worlds.new('sky')
    bpy.context.scene.world = w
    w.use_nodes = True
    b = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND')
    b.inputs[0].default_value, b.inputs[1].default_value = (*color, 1), power


class Eyes:
    """You. The camera at eye height: look(t position, turn, nod, tilt) in degrees. turn 0 looks along -y."""
    def __init__(self, lens=20, blur=0., sharp_at=4.):
        d = bpy.data.cameras.new('eyes')
        d.lens, d.sensor_fit, d.sensor_height, d.clip_start, d.clip_end = lens, 'VERTICAL', 36, .01, 500
        if blur:
            d.dof.use_dof, d.dof.aperture_fstop, d.dof.focus_distance = True, blur, sharp_at
        self.o = link(bpy.data.objects.new('eyes', d))
        self.o.rotation_mode = 'YXZ'
        bpy.context.scene.camera = self.o

    def look(self, at, turn=0., nod=0., tilt=0., focus=None, soft=2.2):
        """focus: how far away things are sharp. soft: how blurred the far background gets, in degrees."""
        d = self.o.data
        if focus and d.dof.use_dof:
            d.dof.focus_distance, d.dof.aperture_fstop = focus, d.lens / 1000 / (math.radians(soft) * focus)
        from mathutils import Euler
        r = math.radians
        q = Euler((r(90 + nod), 0, r(180 + turn)), 'XYZ').to_quaternion() @ Euler((0, 0, r(tilt)), 'XYZ').to_quaternion()
        old = self.o.rotation_euler.copy()
        self.o.location = at
        self.o.rotation_euler = q.to_euler('YXZ', old)      # stays close to the last frame, so it never spins round
