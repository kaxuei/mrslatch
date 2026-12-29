"""Checks the pixel people and the flat pieces in a few seconds, without filming: v/bin/python tests/test_pixel.py"""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)
sys.path[:0] = [HERE]
import bpy
import cv2
import numpy as np

import between
import cutouts
import folk
import light
import pixel
import surface

bad = []


def check(name, ok, more=''):
    print(('ok    ' if ok else 'FAIL  ') + name + (f'  ({more})' if more else ''), flush=True)
    if not ok:
        bad.append(name)


bpy.ops.wm.read_factory_settings(use_empty=True)
# a flat piece: one closed shell, the right size, standing on its foot
s = pixel.Skin(9, 12, 1)
s.a[:] = False
s.a[2:, 3:7] = True
s.a[5:8, 1:9] = True
o = pixel.slab('t', s, (0, 0, 0), .02, pixel=.01)
v = np.array([p.co[:] for p in o.data.vertices])
check('a flat piece has the size of its picture', np.allclose(np.ptp(v, 0), (.08, .02, .10), atol=1e-5), str(np.ptp(v, 0).round(3)))
check('it stands on the ground', abs(v[:, 2].min()) < 1e-6)
area = sum(p.area for p in o.data.polygons if abs(p.normal.y) > .9)
check('front and back cover every pixel once', abs(area - 2 * s.a.sum() * 1e-4) < 1e-6)
check('its front looks at the camera', all(p.normal.y < 0 for p in o.data.polygons if abs(p.normal.y) > .9 and p.center.y < .001))
# few colors
c = np.random.default_rng(1).random((40, 40, 3))
q = cutouts.few_colors(c, np.ones((40, 40), bool), 12)
check('a picture really comes down to a few colors', len(np.unique(q.reshape(-1, 3), axis=0)) <= 12)
# people: feet on the ground, no jumps between two pictures of a step
p = folk.Person('t')
for name, way, n, reach in (('walk', folk.walk, 10, .20), ('run', folk.run, 8, .36)):
    low, gaps, last = [], [], None
    for i in range(n * 2 + 1):
        p.pose(**way(i / n / 2))
        f = {k: np.array([v.co[:] for v in p.parts[k].o.data.vertices]) for k in ('soleL', 'soleR')}
        low.append(min(x[:, 2].min() for x in f.values()))
        mid = np.array([f['soleL'].mean(0), f['soleR'].mean(0)])
        if last is not None:
            gaps.append(np.abs(mid - last).max())
        last = mid
    check(f'{name}: no foot goes into the ground', min(low) > -.03, f'lowest {min(low):.3f} m')
    check(f'{name}: feet never jump', max(gaps) < reach, f'biggest step between pictures {max(gaps):.2f} m')
a, b = (np.array([v.co[:] for v in (p.pose(**folk.run(x)), p.parts['soleL'].o)[1].data.vertices]) for x in (0., 1.))
check('the run is a perfect circle', np.abs(a - b).max() < 1e-4)
# clothes swing, the shoulders do not
r = [np.array([v.co[:] for v in (p.pose(cloth=(b, 0)), p.parts['coat'].o)[1].data.vertices]) for b in (0., .1)]
move = np.abs(r[1] - r[0]).max(1)
check('the hem swings and the shoulders stay', move[r[0][:, 2] < .75].max() > .08 and move[r[0][:, 2] > 1.05].max() < 1e-4)
# every feeling has a face of its own
faces = {}
for k, q in folk.FEEL.items():
    p.look_like(**q)
    faces[k] = p.face_skin(p.parts['head'].skin.w, p.parts['head'].skin.h).c.round(3).tobytes()
check('every feeling can be drawn and looks different', len(set(faces.values())) == len(faces), f'{len(faces)} feelings')
p.look_like(**folk.FEEL['calm'])
# streaks: the person stays where it was, the colors only trail behind
t = cutouts.smear(s, 1, 0, 10)
check('streaks trail behind and cover nothing of the person', t.a[:, 10:-10][s.a].all() and t.a[:, :10].any() and not t.a[:, -10:].any())
# surfaces painted by surface.py are the ones Blender sees
S = bpy.context.scene
S.render.engine, S.cycles.samples, S.cycles.pixel_filter_type, S.cycles.filter_width = 'CYCLES', 1, 'BOX', .01
S.render.resolution_x, S.render.resolution_y = 180, 320
S.world = bpy.data.worlds.new('w')
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
S.collection.objects.link(cam)
cam.location, cam.rotation_euler, S.camera = (.05, -.9, .25), (np.pi / 2 - .2, 0, .1), cam
cam.data.sensor_fit = 'VERTICAL'
for q in S.objects:
    q.hide_render = True
k = pixel.Skin(700, 90, 3)
k.c[:] = np.random.default_rng(2).integers(0, 6, (90, 700, 1)) / 6
wall = pixel.slab('wall', k, (0, .5, -.3), .02, pixel=.012)     # each strip is eight metres long and one pixel high
o.hide_render, o.location, o.rotation_euler = False, (0, 0, .05), (0, .2, .5)
o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1
S.view_layers[0].use_pass_diffuse_color = S.view_layers[0].use_pass_glossy_color = True
raised, surface.RELIEF = surface.RELIEF, 0                      # plain paint first, so that it can be compared
painter, table = surface.Painter(S), light.film(S)
view = between.View(S)
seen, air = painter.paint(view)
C, E, N, A, B, K, W, T = seen
lamp = light.Lamp(S)
S.render.resolution_percentage, S.cycles.filter_width = 100, .01
S.render.filepath = lamp.path
bpy.ops.render.render(write_still=True)
q = light.layers(lamp.path)
real, shine = (np.dstack([next(v for n, v in q.items() if n.endswith(f'{t}.{x}')) for x in 'RGB']) for t in ('Diffuse Color', 'Glossy Color'))
near = np.minimum.reduce([np.abs(C[y::2, x::2] * (1 - shine) - real).max(2) for y in (0, 1) for x in (0, 1)])
check('surfaces are painted where Blender sees them', (near < .02).mean() > .985, f'{(near < .02).mean():.1%} of the pixels')
surface.RELIEF = raised
bump = pixel.Skin(60, 60, 1)
bump.c[:], bump.up[:], bump.up[20:40] = .3, 0, 1
bump = pixel.slab('bump', bump, (0, 5, 0), .02)
m = bump.data.materials[0].name
again = surface.Painter(S)
row = again.tex[again.start[m]:again.start[m] + 3600, :3].mean(1).reshape(60, 60).mean(1)      # from the bottom up
check('a raised board has a light upper edge and a dark lower one', row[36:42].max() > 1.1 * row[30] and row[17:23].min() < .9 * row[30], f'{row[36:42].max() / row[30]:.2f} and {row[17:23].min() / row[30]:.2f} times the middle')
bpy.data.objects.remove(bump)
# the light
S.cycles.filter_width = 1.
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy, sun.rotation_euler = 3, (.6, .3, 0)
S.collection.objects.link(sun)
raw, _ = lamp.draw(64)
low = light.small(C, N, B, K, 2 * light.TIMES)
grain = raw * np.random.default_rng(1).lognormal(-.08, .4, raw.shape[:2])[..., None].astype(np.float32)
soft = light.clean(grain, low[0], low[5])
left = np.abs(soft - raw).mean() / np.abs(grain - raw).mean()
check('the cleaner takes the grain out', left < .35, f'{left:.0%} left')
L4 = np.dstack([raw * 0 + 1, raw[..., 0] * 0 + .04])
whole = light.lay(L4, *low[1:5], C, E * 0, N, A, B, K, T, 2, 2 * light.TIMES)
check('white light shows every thing in its own color', np.abs(whole - cv2.resize(C * .96 + .04, (180, 320), interpolation=cv2.INTER_AREA))[view.h // 4:-view.h // 4].mean() < .004)
yy, xx = np.mgrid[0:raw.shape[0], 0:raw.shape[1]].astype(np.float32)
first = light.Light(np.dstack([xx / xx.max(), yy / yy.max(), xx * 0 + .5, xx * 0]).astype(np.float32), low, view, painter.things)
painter.done(seen)
old = view
cam.location.x += .05
new = between.View(S)
q, _ = painter.paint(new)
low2 = light.small(*q[:1], q[2], *q[4:6], 2 * light.TIMES)
L2, sure = first.on(low2, new)
known, i = sure > .5, painter.things[low2[3]] == S.objects.find('t') + 1
gap = (first.L[..., 0][painter.things[low[3]] == S.objects.find('t') + 1].mean() - L2[..., 0][known & i].mean())
check('the camera moves and the light stays on its thing', abs(gap) < .02 and known.mean() > .6, f'{gap:.3f} apart, {known.mean():.0%} known')
full = light.mix(low2, new, first, first, .5)
check('where nobody knows the light, the light next to it goes on', np.isfinite(full).all() and full[..., 2].min() > .45 and full[..., 2].max() < .55)
flat = np.dstack([raw * 0 + 1] + [raw[..., 0] * 0]).astype(np.float32)
spots = flat + cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1.2, flat.shape).astype(np.float32), (0, 0), 6)
was = light.Light(flat, low, view, painter.things)
one = light.calm(spots, low, view, was)
check('blotches of light calm down where nobody moved', np.abs(one - 1)[20:-20, 20:-20, :3].mean() < .7 * np.abs(spots - 1)[20:-20, 20:-20, :3].mean(), f'{np.abs(one - 1)[20:-20, 20:-20, :3].mean() / np.abs(spots - 1)[20:-20, 20:-20, :3].mean():.0%} left')
check('a lamp that goes on is seen at once', light.calm(flat * 2, low, view, was)[..., :3].min() > 1.97)
# shadows where things touch, deep shadows, faces and mirrors left alone
yy, xx = np.mgrid[0:120, 0:120].astype(np.float32)
f, floor = 100., yy > 60                                       # a wall two metres away that stands on a floor
b = np.where(floor, np.maximum(yy + .5 - 60, .5) / (.25 * f), .5).astype(np.float32)
b = np.where(floor & (b < .5), .5, b)
d = np.where(floor[..., None], np.float32([0, 1, 0]), np.float32([0, 0, 1])).astype(np.float32)
dark = light.touch(d, b.astype(np.float32), np.where(floor, 2, 1).astype(np.int32), np.array([False, False, False]), f)
check('it gets darker where the wall meets the floor, and only there', dark[5:30, 20:100].min() > .97 and dark[50:75, 20:100].min() < .9, f'{dark[50:75, 20:100].min():.2f}')
L = np.zeros((1, 4, 4), np.float32)
L[0, :, :3], L[0, 1, 3], L[0, 3, :3] = .1, .45, 3.
out = light.mood(L, np.ones((1, 4), np.float32), np.array([[False, False, True, True]]), 1.45, 1.2, .8)[0, :, 0]
check('shadows get deep, a wet floor keeps its mirror, faces stay clear and never burn out', out[0] < .06 and abs(out[1] - .1) < 1e-4 and out[0] < out[2] < .1 and out[3] < 2, str(out.round(3)))
# the lens
z = np.full((320, 180), 1., np.float32)
z[:, 90:] = 6.
cam.data.dof.use_dof, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = True, 1., .35
v = between.View(S)
noise = np.random.default_rng(5).random((320, 180, 3)).astype(np.float32)
f = light.focus(noise, z, v)
check('what the eye looks at stays sharp', np.abs(f - noise)[:, :80].max() < .02)
check('what is far behind gets soft, and as bright as before', f[:, 110:].std() < .5 * noise.std() and abs(f[:, 110:].mean() - .5) < .02, f'{f[:, 110:].std() / noise.std():.0%} of the detail left')
# the film
c = (np.random.default_rng(6).random((40, 60, 3)) ** 4 * 6).astype(np.float32)
i = bpy.data.images.new('x', 60, 40, float_buffer=True)
i.colorspace_settings.name = 'Linear Rec.709'
i.pixels.foreach_set(np.dstack([c, c[..., :1] * 0 + 1])[::-1].ravel())
m = S.render.image_settings
m.media_type, m.file_format, m.color_mode, m.color_depth = 'IMAGE', 'PNG', 'RGB', '8'
i.save_render('/tmp/film_test.png' if os.path.isdir('/tmp') else 'film_test.png', scene=S)
real = cv2.imread('/tmp/film_test.png' if os.path.isdir('/tmp') else 'film_test.png').astype(np.float32)
off = np.abs(light.develop(c, table) - real)
check('the color step is the one Blender uses', np.quantile(off, .999) < 4 and off.mean() < .8, f'{off.mean():.2f} of 255 off, {off.max():.1f} at most')
old, new = between.View(S), None
cam.location.x += .01
new = between.View(S)
check('nobody moved: no new light', not between.must_draw(old, new, 2))
pixel.stamp('t', 5.)
check('somebody changed: new light', between.must_draw(old, between.View(S), 2))
# a flat person turned sideways
k = pixel.Skin(9, 12, 1)
k.c[:], k.a[:], k.n = (.1, .3, .3), True, None
o = pixel.slab('thinside', cutouts.edged(k), (0, 0, 0), .02)
u = np.array([d.uv[:] for d in o.data.uv_layers[0].data])
side = np.repeat([abs(q.normal.x) > .9 for q in o.data.polygons], 4)
col = np.floor(u[side][:, 0] * 9).astype(int)
check('the thin side of a flat person does not glow', k.glow[0].max() > .2 and k.glow[6, col].max() == 0, f'columns {sorted(set(col.tolist()))}')
# colors of a place
skin = np.full((4, 4, 3), (.42, .55, .78), np.float32)         # blue green red
wall = np.full((4, 4, 3), (.55, .52, .50), np.float32)
g = [pixel.grade(q, '03191c', '2c8078', 'e6fff2', .24)[0, 0] for q in (skin, wall)]
check('a teal place does not turn skin green', g[0][2] - g[0][1] > .16, f'red minus green {g[0][2] - g[0][1]:.2f}, was .23')
check('the wall still gets the color of the place', g[1][2] - g[1][1] < -.05, f'red minus green {g[1][2] - g[1][1]:.2f}')
# the glow
lit = np.zeros((960, 540, 3), np.float32)
lit[400:440, 250:300] = (.6, .9, 1.)
hot, slow = np.clip(lit.max(2, keepdims=True) - .7, 0, 1) / .3 * lit, lit.copy()
for size, w in ((3, .5), (10, .3), (30, .2)):
    slow += cv2.GaussianBlur(hot, (0, 0), size) * w * .9
check('the quick glow is the same glow', np.abs(pixel.bloom(lit, .45, .7) - np.clip(slow, 0, 1)).max() * 255 < 2.5, f'{np.abs(pixel.bloom(lit, .45, .7) - np.clip(slow, 0, 1)).max() * 255:.1f} of 255 apart')
Z = np.zeros((320, 180), np.float32)
sky = dict(at=np.array([[.08, .3, .15]]), long=np.array([.05]), lean=0, hits=np.zeros((0, 3)), when=np.zeros(0))
grey = np.full((320, 180, 3), 60, np.uint8)
check('rain falls in front of things, never through them', (between.rain(grey.copy(), Z * 0 + 9, new, sky) != grey).any() and (between.rain(grey.copy(), Z * 0 + 1, new, sky) == grey).all())
print('\n' + ('ALL GOOD' if not bad else f'{len(bad)} FAILED: ' + ', '.join(bad)))
sys.exit(bool(bad))
