"""You wake up on a ledge between giant steel spirals. They turn. You're next.
1 unit is about 5 cm, so the person outside is 35 units tall. -y points at the glass."""
import math
import os
import random

import bpy
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import assets
import core as k
import parts as P
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

TITLE = 'Where did you wake up'
LENGTH = 20.5
ANSWER = 'a vending machine'
WORDS = [(0.15, 2.3, 'You wake up here.\nWhere are you?')]   # shown on screen: from, to, text
STEP, EDGE, GLASS, R = 2.2, -3.1, -7.4, 1.2         # one turn moves everything P forward; EDGE is where the ledge stops
LEVEL, ROWS = 5.2, (-5.8, -2.9, 0., 2.9, 5.8)
ONE, TWO, SNAG, LAST = 3.2, 10.0, 12.05, 19.3     # the two turns, the moment you get stuck, the moment you drop
SLAPS = [15.3, 15.95, 16.55]
TEETER, DROP, LAND = ONE + .98, ONE + 1.78, ONE + 2.90   # the first packet reaches the edge, lets go, hits the bottom
COINS = [1.5, 1.95, 8.2, 8.65, 18.2, 18.6]
BEEPS = [2.5, 2.75, 9.2, 9.45, 18.95]


# ---------- pictures printed on things ----------
font = lambda name, size: ImageFont.truetype(f'{k.HERE}/fonts/{name}.ttf', size)
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
BRANDS = {   # our own, no real ones: back colour, second colour, letters, outline, words, what is inside, the small line
    'moo': ('#0b63c9', '#4fc3f7', '#fff6dc', '#0a2a66', 'MOO', 'milk', 'MILK BITES'),
    'pip': ('#e0185f', '#ff7fb0', '#ffe14a', '#7a0638', 'Pip!', 'pop', 'POPPING CANDY'),
    'oomf': ('#ff6a00', '#ffc233', '#ffffff', '#47126b', 'OOMF', 'loops', 'SMOKY LOOPS'),
    'nub': ('#0c7a4d', '#7ed957', '#fff3d1', '#06331f', 'nub', 'nuts', 'SALTED NUTS'),
    'bolt': ('#ffd400', '#fff27a', '#d3122a', '#2a0408', 'BOLT', 'bar', 'CRUNCH BAR'),
    'klik': ('#5b2bd6', '#b79bff', '#d8ff3e', '#1e0a5c', 'KLIK', 'pop', 'FIZZY MINTS')}


def food(d):
    """Small 3D pictures of what is in the bags."""
    kinds = {'loops': (.80, .30, .05), 'milk': (.88, .74, .52), 'nuts': (.58, .28, .09), 'bar': (.16, .06, .025), 'pop': (.9, .1, .3)}
    todo = [n for n in kinds if not os.path.exists(f'{d}/food_{n}.png')]
    for n in todo:
        s = k.start('look', scale=1., samples=24)
        s.render.resolution_x, s.render.resolution_y, s.render.film_transparent = 900, 760, True
        s.render.image_settings.color_mode, s.render.use_motion_blur = 'RGBA', False
        k.sky((.9, .95, 1), .45)
        r = random.Random(n)
        for i in range({'loops': 13, 'milk': 15, 'nuts': 22, 'bar': 3, 'pop': 30}[n]):
            c = kinds[n] if n != 'pop' else r.choice([(.9, .06, .25), (.98, .62, .02), (.15, .75, .85), (.95, .95, .9)])
            m = P.Look(n, tuple(x * r.uniform(.85, 1.1) for x in c), .5 if n != 'pop' else .12, sss=.2 if n == 'milk' else 0, sss_size=.2, coat=.5 if n == 'pop' else .05)
            if n in ('loops', 'nuts'):
                m.paint(m.mix(c, tuple(x * .4 for x in c), m.ramp(m.noise(5, detail=8), 0, 1, .48, .72))).bump(m.noise(14, detail=6), .12)
            if n == 'loops':
                bpy.ops.mesh.primitive_torus_add(major_radius=.62, minor_radius=.25, major_segments=60, minor_segments=24)
            elif n in ('milk', 'nuts'):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=.52, segments=48, ring_count=24)
            else:
                bpy.ops.mesh.primitive_cube_add(size=1)
            o = bpy.context.object
            if n == 'nuts':
                o.scale = (.62, .55, 1.05)
            if n == 'bar':
                o.scale = (3.2, 1.0, .75)
            if n == 'pop':
                q = r.uniform(.45, .75)
                o.scale = (q, q * .8, q * .9)
            if n in ('pop', 'bar'):
                b = o.modifiers.new('b', 'BEVEL')
                b.width, b.segments = .16, 4
            if n == 'bar':
                m.bump(m.noise(3.5, detail=6), .4)
            o.data.materials.append(m.m)
            o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
            a = i * 2.4
            rr = .62 * i ** .5
            o.location = (rr * math.cos(a), i * .05, rr * .72 * math.sin(a)) if n != 'bar' else ((-.5, .7, .1)[i], (0, 1.2, 1.4)[i], (-.7, .5, 1.5)[i])
            o.rotation_euler = [r.uniform(-1.2, 1.2) for _ in range(3)] if n != 'bar' else (.5, (-.25, .3, -.1)[i], .2)
        s.view_settings.view_transform, s.view_settings.look = 'Standard', 'None'
        k.lamp((-4, -6, 6), (0, 0, 0), 2, 700)
        k.lamp((5, -2, 1), (0, 0, 0), 2, 350, (1, .8, .6))
        e = k.Eyes(50)
        e.o.data.sensor_fit, e.o.data.sensor_width = 'HORIZONTAL', 36
        e.o.rotation_mode, e.o.rotation_euler, e.o.location = 'XYZ', (math.radians(90), 0, 0), (0, -9.4, 0)
        s.render.filepath = os.path.abspath(f'{d}/food_{n}.png')
        bpy.ops.render.render(write_still=True)


def logo(word, fill, line, size, tilt=8):
    """Fat letters with an outline and a thick lower edge."""
    f = font('Titan' if word.isupper() else 'Lilita', size)
    im = Image.new('RGBA', (1500, 700))
    q = ImageDraw.Draw(im)
    w = size // 11
    for i in range(size // 9, -1, -2):
        q.text((750 + i * .5, 350 + i), word, line, f, 'mm', stroke_width=w, stroke_fill=line)
    q.text((750, 350), word, fill, f, 'mm')
    shine = Image.new('RGBA', im.size)
    ImageDraw.Draw(shine).text((750, 350), word, (255, 255, 255, 90), f, 'mm')
    shine.paste((0, 0, 0, 0), (0, 335, 1500, 700))
    im.alpha_composite(shine)
    im = im.rotate(tilt, resample=Image.BICUBIC)
    return im.crop(im.getbbox())


def front(n, d, size=(1000, 1500)):
    a, b, c, e, word, inside, line = BRANDS[n]
    w, h = size
    im = Image.new('RGB', size, a)
    glow = Image.new('L', size)
    q = ImageDraw.Draw(glow)
    if n in ('oomf', 'pip', 'klik'):
        for i in range(18):
            t, u = i * math.pi / 9, (i + .5) * math.pi / 9
            q.polygon([(w / 2, h * .62), (w / 2 + 2000 * math.cos(t), h * .62 + 2000 * math.sin(t)), (w / 2 + 2000 * math.cos(u), h * .62 + 2000 * math.sin(u))], fill=150)
    elif n == 'nub':
        for i in range(-20, 24):
            q.polygon([(i * 110, 0), (i * 110 + 46, 0), (i * 110 + 640, h), (i * 110 + 594, h)], fill=120)
    elif n == 'moo':
        g = random.Random(4)
        for _ in range(11):
            x, y, r = g.uniform(0, w), g.uniform(0, h), g.uniform(70, 190)
            for _ in range(4):
                xx, yy = x + g.uniform(-r, r) * .7, y + g.uniform(-r, r) * .6
                q.ellipse([xx - r * .8, yy - r * .6, xx + r * .8, yy + r * .6], fill=200)
    else:
        q.polygon([(w * .74, 0), (w * .10, h * .60), (w * .46, h * .60), (w * .22, h), (w * .96, h * .42), (w * .58, h * .42), (w, 0)], fill=230)
    im.paste(Image.new('RGB', size, b), (0, 0), glow)
    halo = Image.new('L', size)
    ImageDraw.Draw(halo).ellipse([w * .08, h * .40, w * .92, h * .92], fill=150)
    im.paste(Image.new('RGB', size, '#ffffff'), (0, 0), halo.filter(ImageFilter.GaussianBlur(110)))
    f = Image.open(f'{d}/food_{inside}.png').convert('RGBA')
    f = f.crop(f.getbbox())
    f.thumbnail((int(w * .66), int(h * .40)))
    x, y = (w - f.width) // 2, int(h * .655 - f.height / 2)
    sh = Image.new('RGBA', size)
    sh.paste((30, 0, 20, 130), (x + 14, y + 26), f.split()[3])
    im = im.convert('RGBA')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    im.alpha_composite(f, (x, y))
    l = logo(word, c, e, 330 if len(word) < 4 else 265)
    l.thumbnail((int(w * .68), int(h * .27)))
    im.alpha_composite(l, ((w - l.width) // 2, int(h * .295 - l.height / 2)))
    q = ImageDraw.Draw(im)
    q.rounded_rectangle([w * .22, h * .845, w * .78, h * .895], 36, fill=e)
    q.text((w / 2, h * .870), line, c if n != 'bolt' else a, font('Archivo', 54), 'mm')
    q.text((w * .24, h * .125), '40 g', e, font('Archivo', 46), 'lm')
    for y0, y1 in ((0, h * .062), (h * .938, h)):
        q.rectangle([0, y0, w, y1], fill=e)
    im.convert('RGB').save(f'{d}/{n}_front.png')


def back(n, d, size=(1000, 1500)):
    a, b, c, e, word, inside, line = BRANDS[n]
    w, h = size
    im = Image.new('RGBA', size, a)
    q = ImageDraw.Draw(im)
    g, A = random.Random(n), lambda s: font('Archivo', s)
    for y0, y1 in ((0, h * .062), (h * .938, h)):
        q.rectangle([0, y0, w, y1], fill=e)
    ink, paper = '#16181c', '#cfcbc0'
    q.rounded_rectangle([w * .15, h * .12, w * .85, h * .425], 26, fill=paper)
    q.text((w / 2, h * .185), 'BEST BEFORE', ink, A(74), 'mm')
    q.text((w / 2, h * .293), 'TODAY', '#cf1228', font('Titan', 178), 'mm')
    q.text((w / 2, h * .385), 'after that, nobody wants it', ink, A(44), 'mm')
    q.rounded_rectangle([w * .15, h * .45, w * .52, h * .87], 14, fill=paper)
    q.text((w * .17, h * .475), 'per 100 g', ink, A(40), 'lm')
    for i, (t, v) in enumerate((('energy', '2140 kJ'), ('fat', '26 g'), ('sugar', '31 g'), ('salt', '1.2 g'), ('protein', '7 g'), ('hope', '0 g'))):
        y = h * (.52 + .058 * i)
        q.line([w * .17, y - 34, w * .50, y - 34], ink, 3)
        q.text((w * .17, y), t, ink, A(40), 'lm')
        q.text((w * .50, y), v, ink, A(40), 'rm')
    q.rounded_rectangle([w * .56, h * .45, w * .85, h * .64], 14, fill=paper)
    x = w * .585
    while x < w * .825:
        z = g.choice((4, 4, 8, 12))
        q.rectangle([x, h * .463, x + z, h * .605], fill='black')
        x += z + g.choice((4, 7, 10))
    q.text((w * .705, h * .622), ' '.join(str(g.randrange(10)) for _ in range(9)), 'black', A(26), 'mm')
    l = logo(word, c, e, 260)
    l.thumbnail((int(w * .29), int(h * .13)))
    im.alpha_composite(l, (int(w * .705 - l.width / 2), int(h * .72 - l.height / 2)))
    q.text((w * .705, h * .83), 'keep cool.\nkeep calm.', c, A(38), 'mm', align='center')
    im.convert('RGB').save(f'{d}/{n}_back.png')


def art(d):
    os.makedirs(d, exist_ok=True)
    food(d)
    for n in BRANDS:
        for side, make in (('front', front), ('back', back)):
            if not os.path.exists(f'{d}/{n}_{side}.png'):
                make(n, d)
    f = f'{d}/sign.png'                              # stuck on the outside of the glass, so you read it backwards
    if not os.path.exists(f):
        im = Image.new('RGBA', (2400, 620))
        l = logo('SNACKS', '#ffcf33', '#c3122c', 330, 0)
        im.alpha_composite(l, ((2400 - l.width) // 2, 20))
        q = ImageDraw.Draw(im)
        q.text((1200, 540), 'OPEN ALL NIGHT', 'white', font('Archivo', 120), 'mm', stroke_width=3, stroke_fill='#c3122c')
        im.save(f)
    for s, c in enumerate('ABCDE'):
        f = f'{d}/tags_{c}.png'
        if not os.path.exists(f):
            im = Image.new('RGB', (3480, 170), '#d9dad6')
            q, g = ImageDraw.Draw(im), random.Random(c)
            for j in range(5):
                x = 348 + j * 696
                q.rounded_rectangle([x - 250, 14, x + 250, 156], 14, fill='#fbfaf4')
                q.rounded_rectangle([x - 240, 24, x - 60, 146], 12, fill='#c3122c')
                q.text((x - 150, 86), f'{c}{j + 1}', 'white', font('Titan', 96), 'mm')
                q.text((x + 95, 88), f'{g.choice((1, 2, 2, 3))}.{g.choice((20, 50, 80))}', '#16181c', font('Archivo', 112), 'mm')
            im.save(f)
    f = f'{d}/push.png'
    if not os.path.exists(f):
        im = Image.new('L', (1200, 340), 0)
        ImageDraw.Draw(im).text((600, 170), 'PUSH', 255, font('Archivo', 250), 'mm')
        im.save(f)
    return {f[:-4]: f'{d}/{f}' for f in os.listdir(d) if f.endswith('.png')}


# ---------- surfaces ----------
def coated(name, color, rough=.42, worn=.35):
    """Powder-coated steel that has been in a station for years: orange-peel skin, scratches, dust."""
    s = P.Look(name, color, rough, coat=.12, coat_rough=.3)
    sc = s.picture(assets.marks('Scratches005'), 'Object', .16, True, True)
    du = s.noise(9, detail=8, rough=.7)
    base = s.mix(color, tuple(min(1, c * 1.5 + .10) for c in color), s.ramp(sc, 0, worn, .35, .9))
    base = s.mix(base, (.30, .28, .25), s.ramp(du, 0, .28, .60, .82))
    s.paint(base).set('Roughness', s.ramp(s.noise(2.2, detail=6), rough * .75, min(1, rough * 1.35), .3, .7))
    return s.bump(s.noise(46, detail=2), .0022, .6).bump(sc, .003, .5).m


def steel():
    s = P.Look('steel', (.62, .63, .65), .2, 1.)
    s.set('Roughness', s.ramp(s.noise(6, detail=6), .13, .34, .3, .7))
    s.paint(s.mix((.66, .67, .69), (.34, .31, .28), s.ramp(s.noise(3.1, detail=8, rough=.7), 0, .7, .55, .8)))
    return s.bump(s.noise(60, detail=3, stretch=(1, .1, 1)), .003, .6).m


def door():
    """The glass: clear, a faint mirror, and years of fingerprints that only show where light hits them."""
    m = bpy.data.materials.new('door')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    N = lambda x: n.new('ShaderNode' + x)
    out = next(x for x in n if x.type == 'OUTPUT_MATERIAL')
    clear, gloss, film, a, b, edge = N('BsdfTransparent'), N('BsdfGlossy'), N('BsdfTranslucent'), N('MixShader'), N('MixShader'), N('LayerWeight')
    gloss.inputs['Roughness'].default_value, edge.inputs['Blend'].default_value = .015, .14
    clear.inputs[0].default_value = (.93, .97, .955, 1)
    film.inputs[0].default_value = (.85, .9, 1, 1)
    c, tot = N('TexCoord'), None
    for file, scale, much, off in (('Fingerprints009', 2.2, .22, 0), ('Smear002', 1.3, .10, .37)):
        p, t, r = N('Mapping'), N('TexImage'), N('MapRange')
        p.inputs['Scale'].default_value, p.inputs['Location'].default_value = (scale, scale * 1.55, 1), (off, off, 0)
        t.image = bpy.data.images.load(assets.marks(file), check_existing=True)
        t.image.colorspace_settings.name = 'Non-Color'
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value, r.inputs['To Max'].default_value = .25, .95, much
        l.new(c.outputs['UV'], p.inputs[0])
        l.new(p.outputs[0], t.inputs[0])
        l.new(t.outputs[0], r.inputs[0])
        if tot is None:
            tot = r.outputs[0]
        else:
            q = N('Math')
            l.new(tot, q.inputs[0])
            l.new(r.outputs[0], q.inputs[1])
            tot = q.outputs[0]
    l.new(tot, a.inputs[0])
    l.new(clear.outputs[0], a.inputs[1])
    l.new(film.outputs[0], a.inputs[2])
    l.new(edge.outputs['Fresnel'], b.inputs[0])
    l.new(a.outputs[0], b.inputs[1])
    l.new(gloss.outputs[0], b.inputs[2])
    l.new(b.outputs[0], out.inputs['Surface'])
    return m


def sticker(name, picture, corners, light=0.):
    """A picture with a see-through ground."""
    s = P.Look(name, rough=.45)
    t = s.node('TexImage')
    t.image = bpy.data.images.load(picture, check_existing=True)
    s.paint(t.outputs[0]).set('Alpha', t.outputs[1])
    if light:
        s.set('Emission Color', t.outputs[0])
        s.b.inputs['Emission Strength'].default_value = light
    return k.mesh(name, corners, [(0, 1, 2, 3)], s.m, [(0, 0), (1, 0), (1, 1), (0, 1)], soft=False)


# ---------- the place ----------
def prepare(work):
    art(work + '/art2')


def build(work):
    A = art(work + '/art2')
    P.place('dresden_station_night', .80, 137, (.80, .93, 1.20), dim=.62, top=.95)
    bpy.context.scene.view_settings.exposure = .22
    bpy.context.scene.view_settings.look = 'AgX - High Contrast'
    W = {'near': []}
    wire, tray, wall = steel(), coated('tray', (.045, .052, .060)), coated('wall', (.030, .035, .042), .5, .2)
    rail, black = coated('rail', (.42, .43, .44), .35), P.Look('black', (.012, .012, .014), .5).m
    turns = [(R * math.cos(a), STEP * a / (2 * math.pi), R * math.sin(a)) for a in (2 * math.pi * i / 56 for i in range(int(-1.38 * 56), int(3.2 * 56)))]
    first = k.pipe(wire, turns, .055)
    first.data.bevel_resolution = 6
    # what is for sale
    goods = {n: P.bag(n, P.foil(n + 'f', A[n + '_front']), P.foil(n + 'b', A[n + '_back']), fat=(3.2, 2.7, 3.6, 3.0)[i % 4]) for i, n in enumerate(('pip', 'oomf', 'nub', 'klik'))}
    goods['bolt'] = P.bag('bolt', P.foil('boltf', A['bolt_front']), P.foil('boltb', A['bolt_back']), w=1.25, h=2.75, fat=3.4)
    moo_f, moo_b = P.foil('moof', A['moo_front']), P.foil('moob', A['moo_back'])
    goods['moo'] = P.bag('moo', moo_f, moo_b)
    front_bag = P.bag('mooshort', moo_f, moo_b, w=1.95, h=1.95, fat=3.0)
    cover = k.pane('cover', .3)
    names = ['oomf', 'pip', 'bolt', 'nub', 'klik', 'moo']
    g = random.Random(11)
    for row in range(-3, 2):
        z = row * LEVEL
        k.box(tray, (0, 1.6, z - .06), (17.4, 9.4, .12), .03)
        k.box(tray, (0, EDGE + .03, z - .20), (17.4, .10, .62), .03)
        sticker('tags', A['tags_' + 'ABCDE'[1 - row]], [(-7.25, EDGE - .045, z - .46), (7.25, EDGE - .045, z - .46), (7.25, EDGE - .045, z + .02), (-7.25, EDGE - .045, z + .02)])
        k.mesh('cover', [(-7.35, EDGE - .09, z - .49), (7.35, EDGE - .09, z - .49), (7.35, EDGE - .09, z + .05), (-7.35, EDGE - .09, z + .05)], [(0, 1, 2, 3)], cover, soft=False)
        for i, x in enumerate(ROWS):
            c = first if row == 0 and x == 0 else k.copy(first, (x, 0, z + 1.28), (0, 1.3 * i + row, 0))
            if row == 0 and x == 0:
                c.location, W['coil'] = (0, 0, 1.28), c
            k.box(black, (x, 6.0, z + 1.28), (1.1, .5, 1.1), .08)                      # the motor that turns it
            if x < 5 and row > -3:
                for h in (.34, .72):                                                  # wire rails between the rows
                    k.pipe(rail, [(x + 1.45, EDGE + .25, z), (x + 1.45, EDGE + .25, z + h), (x + 1.45, 5.6, z + h)], .035)
            kind = names[(i * 2 + row) % 6]
            if row == 0 and kind == 'moo':
                kind = 'bolt'
            for j in range(-1, 2 if row else 3):
                if (row == 0 and x == 0) or (row == -1 and i == 3 and j == -1):        # one gap: somebody was here before
                    continue
                o = k.copy(goods[kind], (x + g.uniform(-.06, .06), j * STEP + g.uniform(-.1, .1), z + .01), (g.uniform(-.07, .05), g.uniform(-.03, .03), g.uniform(-.10, .10)))
                o.scale = (1, 1, g.uniform(.97, 1.02))
                if row == 0 and j < 1:                                                 # neighbours: they shake when the machine is hit
                    W['near'].append((o, tuple(o.rotation_euler), len(W['near'])))
    crumb = coated('crumb', (.42, .24, .09), .8)                       # crumbs: somebody tore a bag in here once
    for i in range(46):
        c = k.box(crumb, (g.uniform(-3.8, 3.8), g.uniform(EDGE + .15, 3), .03), [g.uniform(.03, .10) for _ in range(3)], .012, (g.uniform(0, 3), g.uniform(0, 3), 0))
    W['front'], W['behind'] = front_bag, k.copy(goods['pip'], (0, STEP, .01))
    front_bag.rotation_mode = 'XYZ'
    for o in goods.values():
        o.location = (0, 90, 0)                       # the originals wait out of sight, only their copies are seen
    # walls, back, the bin and its flap
    for x in (-8.8, 8.8):
        k.box(wall, (x, 0, -6), (.2, 15.2, 34), .02)
        k.box(rail, (x * .985, GLASS + .55, -6), (.22, .5, 34), .04)                  # the frame that holds the lamps
        for z in range(-20, 12, 4):                                                 # screws
            q = k.pipe(wire, [(x * .966, GLASS + 1.4, z), (x * .960, GLASS + 1.4, z)], .10)
    k.box(wall, (0, 6.5, -6), (17.6, .2, 34), .02)
    rubber = P.Look('mat', (.03, .03, .032), .8).scan('rubber_tiles', .35, (.055, .057, .06), .05, True, 'Object').m
    k.box(rubber, (0, -1.2, -20.7), (17.6, 13, .3), .02, (.05, 0, 0))
    flap = P.Look('flap', (.02, .02, .023), .35, coat=.3)
    f = k.mesh('flap', [(-5.2, GLASS + .25, -17.2), (5.2, GLASS + .25, -17.2), (5.2, GLASS + 1.5, -20.3), (-5.2, GLASS + 1.5, -20.3)], [(0, 1, 2, 3)], flap.m, [(1, 0), (0, 0), (0, 1), (1, 1)], soft=False)
    t = flap.picture(A['push'], data=True)
    flap.paint(flap.mix((.02, .02, .023), (.85, .85, .80), t)).bump(t, .05)
    k.box(rail, (0, GLASS + .18, -17.0), (11.2, .3, .3), .05)
    coin = P.Look('coin', (.75, .56, .28), .3, 1.).m
    for x, y in ((3.4, -3.6), (-2.9, -1.9), (4.6, -.4)):                              # money that never came back out
        k.pipe(coin, [(x, y, -20.5), (x, y, -20.44)], .24)
    k.mesh('glass', [(-9, GLASS, -17), (9, GLASS, -17), (9, GLASS, 11), (-9, GLASS, 11)], [(0, 1, 2, 3)], door(), [(0, 0), (1, 0), (1, 1), (0, 1)], soft=False)
    sticker('sign', A['sign'], [(-5.6, GLASS - .03, 5.5), (5.6, GLASS - .03, 5.5), (5.6, GLASS - .03, 8.4), (-5.6, GLASS - .03, 8.4)], .10)      # backwards from in here
    # light: a strong cold tube on one side, a tired warm one on the other, and a strip under every shelf
    cold, warm = P.Look('cold', (.80, .93, 1)), P.Look('warm', (1, .70, .42))
    for q, c, e in ((cold, (.80, .93, 1, 1), 7), (warm, (1, .62, .32, 1), 3)):
        q.b.inputs['Emission Color'].default_value, q.b.inputs['Emission Strength'].default_value = c, e
    k.pipe(cold.m, [(8.35, GLASS + .95, z) for z in (-19, 10)], .16)
    k.pipe(warm.m, [(-8.35, GLASS + .95, z) for z in (-19, 10)], .16)
    k.lamp((8.1, GLASS + 1.1, -4), (0, .5, -4), .35, 3600, (.80, .93, 1), 26)
    k.lamp((-8.1, GLASS + 1.1, -4), (0, .5, -4), .35, 1100, (1, .70, .42), 26)
    for row in (-2, -1, 0):
        z = (row + 1) * LEVEL - .16
        bars = [k.box(cold.m, (0, EDGE + .55, z), (15.5, .16, .05), 0)]
        bars += [k.lamp((0, EDGE + .55, z - .06), (0, EDGE + 1.3, z - 4), 15.5, 210, (.88, .96, 1), .2)]
        bars += [k.box(cold.m, (0, 1.75, z), (15.5, .12, .05), 0), k.lamp((0, 1.75, z - .06), (0, -.4, z - 4), 15.5, 260, (.88, .96, 1), .2)]
        for b in bars:
            b.visible_glossy = False                                                   # no lines of light across the glass
    # the three lamps that lead your eye. pose() turns them up and down
    W['lamps'] = {'packet': k.lamp((-1.6, EDGE - 1.2, 5.0), (0, EDGE + .4, 1.2), 1.2, 1, (1, .95, .86)),
                  'bin': k.lamp((0, GLASS + 1.6, -13.5), (0, -4.0, -20), 3.0, 1, (.92, .97, 1)),
                  'person': k.lamp((-10, GLASS - 4, 14), (0, -25, 3.0), 5.0, 1, (.90, .96, 1))}
    for o in (W['lamps']['packet'], W['lamps']['bin']):
        o.visible_glossy = False                                                       # and no square of light in the glass
    # the person
    who = W['who'] = P.Person()
    who.body.scale = (20,) * 3
    who.body.rotation_mode = who.head.rotation_mode = 'XYZ'
    who.hand.rotation_mode = 'QUATERNION'
    W['eyes'] = k.Eyes(17, blur=1, sharp_at=3)
    W['moving'] = [W['coil'], front_bag, W['behind'], *who.moving(), W['eyes'].o, *W['lamps'].values(), *(o for o, *_ in W['near'])]
    return W


# ---------- what happens ----------
focus = k.track((0, 3.2), (.4, 3.2), (1.3, 2.2), (3.6, 2.4), (4.5, 2.9), (4.98, 3.4), (5.75, 17.), (6.8, 17.), (7.6, 21.), (8.9, 21.), (9.25, 2.9), (9.8, 2.9), (10.4, 18.), (11.4, 15.), (12.6, 8.), (13.9, 8.), (14.6, 5.4), (15.1, 5.4), (15.32, 3.2), (15.5, 3.2), (15.8, 5.6), (15.97, 3.2), (16.1, 3.2), (16.4, 5.6), (17.2, 5.6), (18., 13.), (20.5, 13.))
turned = lambda t: k.smooth((t - ONE) / 2.2) + k.smooth((t - TWO) / 2.2) + 1.0 * k.smooth((t - LAST) / 1.6)
TIP = TWO + .93                                       # your middle passes the edge
gaze = k.track((0, (-58., -4.)), (.35, (-54., -6.)), (1.35, (6., 3.)), (2.4, (0., 2.)), (3.1, (0., -6.)), (4.2, (0., -10.)), (4.95, (0., -22.)), (5.75, (2., -60.)), (6.7, (-3., -66.)),
               (7.5, (0., -30.)), (8.1, (0., 5.)), (8.9, (0., 4.)), (9.2, (-82., -8.)), (9.75, (-78., -10.)), (10.3, (0., -14.)), (10.9, (0., -22.)))


LIGHTS = {'packet': k.track((0, 700.), (4.7, 700.), (5.4, 60.), (8.9, 60.), (9.4, 420.), (10.6, 420.), (11.2, 40.)),
          'bin': k.track((0, 60.), (4.7, 60.), (5.6, 2600.), (7.9, 2600.), (8.5, 120.), (10.9, 120.), (11.6, 2200.), (13.6, 1800.), (14.4, 120.), (LAST, 120.), (19.8, 2600.)),
          'person': k.track((0, 900.), (6.2, 900.), (7.0, 6000.), (9.0, 7000.), (9.4, 1500.), (13.2, 2000.), (14.4, 6500.), (18.6, 6500.), (19.6, 1500.))}


def eye(t, W):
    """What you should be looking at, as a place. None: the middle of the picture. make.py sheet checks that nothing else is brighter."""
    if 1.2 < t < DROP + .25:
        return W['front'].matrix_world @ V((0, 0, 1.2))
    if LAND < t < 7.3:
        return W['front'].matrix_world.translation
    if 7.3 < t < 7.9 or 8.3 < t < 9.05 or 14.7 < t < 17.4:
        return W['who'].head.matrix_world @ V((0, -.08, .10))
    return None


def pose(t, W):
    n = turned(t)
    W['coil'].rotation_euler = (0, -2 * math.pi * n, 0)
    # the one in front goes over
    y, f = -STEP - STEP * n, W['front']
    s = t - TEETER
    if s < 0:
        f.location, f.rotation_euler = (0, y, .02), (.05 * k.trail(lambda q: turned(q) * 3, t, 2.6, 5), 0, .04)
    else:                                            # it leans out over the edge, rocks back as if it might stay, and goes
        e, d = max(0, s - .44), max(0, t - DROP)
        a = min(1.75, .24 * k.smooth(s / .24) - .15 * k.smooth((s - .20) / .22) * (1 - k.smooth(e / .2)) + 9 * e * e)
        f.location = (.1 * d, -STEP * 1.47 - .22 * k.smooth(s / .3) - 1.5 * e - .4 * d, .02 - .05 * k.smooth(s / .3) - .5 * e - 15.4 * d * d)
        f.rotation_euler = (a + 2.2 * d, .3 * d, .04)
        if t > LAND:                                 # a small bounce at the bottom
            q = t - LAND
            f.location = (.12, -4.3, -19.9 + 1.1 * max(0, math.sin(min(math.pi, q * 9))) * math.exp(-2 * q))
            f.rotation_euler = (1.45, .25 + .25 * math.exp(-6 * q) * math.sin(16 * q), .5)
    if t > 7.7:
        f.location = (0, 60, 0)                      # taken
    W['behind'].location = (0, STEP - STEP * min(n, 2.35), .02)
    knock = k.jolt(t, [(x, .13) for x in SLAPS] + [(SNAG, .05), (LAND, .03)], 5., 21.)
    for o, rest, i in W['near']:
        o.rotation_euler = (rest[0] + knock * (1 if i % 2 else .7), rest[1] + .4 * knock * (-1) ** i, rest[2])
    W['coil'].location.z = 1.28 + .25 * knock
    # light: one bright place at a time. The lamps dip whenever the old motor starts
    dip = 1 - .45 * sum(math.exp(-((t - x - .10) / .09) ** 2) + .5 * math.exp(-((t - x - .34) / .07) ** 2) for x in (ONE, TWO, LAST))
    for name, x in W['lamps'].items():
        x.data.energy = max(.01, LIGHTS[name](t) * dip)
    # you
    turn, nod = gaze(t)
    shake = k.jolt(t, [(c, .010) for c in COINS] + [(ONE, .03), (TWO, .03), (LAND, .04), (SNAG, .22), (LAST, .06)] + [(x, .30) for x in SLAPS])
    hum = .006 * math.sin(t * 118) * (1 if ONE < t < ONE + 2.2 or TWO < t < SNAG or t > LAST else 0)
    if t < TIP:
        at = (.03 * k.wobble(t, 1), -STEP * n + .02 * k.wobble(t, 2) - 1.75 * k.smooth((t - 4.8) / .9) * (1 - k.smooth((t - 7.2) / .7)), 2.02 + .03 * k.wobble(t, 3, 1.4) + hum)
        tilt = 1.2 * k.wobble(t, 5) + 40 * shake
        tilt += .10 * k.trail(lambda q: gaze(q)[0], t, 1.8, 5)            # heads don't stop dead either
        nod += 60 * shake
    else:                                            # tipped over, hanging by the heel
        s, h = t - TIP, t - SNAG
        lean = 8 + 100 * k.smooth(s / 1.12) ** 1.6
        if h > 0:
            lean += 17 * math.exp(-.55 * h) * math.sin(3.6 * h)
        slip = .16 * sum(k.smooth((t - x) / .12) for x in SLAPS)
        a, r = math.radians(lean), 2.0 + slip
        fall = max(0, t - LAST - .28)
        at = (.10 * k.wobble(t, 4) + .5 * shake, EDGE - .30 - r * math.sin(a) * .92, .1 + r * math.cos(a) - 14 * fall * fall)
        spin = 180 * k.smooth((t - 12.5) / 1.9)                       # twirling on the hook while you look straight down
        over = k.smooth((t - 14.0) / .9) * (1 - k.smooth((t - 17.4) / .8))
        nod = -lean * .84 * (1 - over) - 191 * over + 45 * shake
        turn = spin + 5 * k.wobble(t, 8) * k.smooth(h)
        tilt = 5 * math.sin(2.1 * max(0, h) + .4) * math.exp(-.25 * max(0, h)) + 60 * shake + 26 * fall
    label = f.location + f.rotation_euler.to_matrix() @ V((0, .42, 1.1))                # sharp on the label for as long as it matters
    w = k.smooth((t - 1.0) / .5) * (1 - k.smooth((t - DROP - .05) / .45))
    W['eyes'].look(at, turn, nod, tilt, focus(t) + ((label - V(at)).length - focus(t)) * w)
    stranger(t, W['who'], at)


# where the stranger is: hips (x, y, z), lean, and what the right hand wants
hips = k.track((0, (9., -46., -8.)), (2.0, (.8, -25., -8.)), (3.0, (.6, -24., -8.)), (6.5, (-.3, -26.5, -8.)), (7.4, (0., -25., -14.5)), (7.9, (0., -25., -14.5)), (8.7, (.6, -26., -8.)),
               (10., (0., -26., -8.)), (12.3, (0., -26.5, -8.)), (13.2, (0., -25., -8.4)), (14.5, (-.2, -18.4, -10.6)), (16.9, (-.2, -18.4, -10.6)), (18.0, (.4, -25., -8.)), (20.5, (0., -25., -8.)))
lean = k.track((0, 4.), (2., 2.), (6.3, 3.), (6.72, -2.5), (7.4, 48.), (7.9, 48.), (8.7, 4.), (12.3, 3.), (13.2, 9.), (14.5, 24.), (16.9, 24.), (18., 5.), (20.5, 12.))
PAD, DOWN, FLAP = (9.2, GLASS - 4.4, -.4), (5.4, -24.5, -10.6), (1.6, GLASS - 4.6, -17.2)
hand = k.track((0, (14., -44., -10.6)), (1.0, (7.5, -31., -10.)), (1.5, PAD), (2.9, PAD), (3.7, DOWN), (6.6, DOWN), (7.4, FLAP), (7.9, FLAP), (8.35, PAD), (9.6, PAD), (10.4, DOWN), (14.3, DOWN),
               (14.9, (4.2, -13.5, -.6)), (16.8, (3.8, -13., -1.)), (17.7, DOWN), (18.2, PAD), (19.1, PAD), (19.8, DOWN))
watch = k.track((0, 0.), (13.0, 0.), (13.6, 1.))          # 0: looks at the buttons and the packets, 1: looks at you


def swing(t):
    """One slap: the arm pulls back (-1), hits (1), lets go (0)."""
    v = 0.
    for x in SLAPS:
        v += -k.smooth((t - x + .36) / .20) * (1 - k.smooth((t - x + .13) / .10)) + k.smooth((t - x + .10) / .10) * (1 - k.smooth((t - x - .10) / .16))
    return v


leaning = lambda t: lean(t) + (4.5 if swing(t) > 0 else 3.) * swing(t)
forward = lambda t: hips(t)[1] / 20 + .45 * math.sin(math.radians(leaning(t)))      # how far forward the neck is, for the loose things that hang from it


def stranger(t, who, you):
    walk = 1 - k.smooth((t - 1.2) / .9)
    b, h = who.body, V(hips(t))
    b.location = h + V((.25 * math.sin(t * 6.2) * walk + .15 * k.wobble(t, 11), 0, .35 * abs(math.sin(t * 6.2)) * walk + .10 * k.wobble(t, 12, .8)))
    a = math.radians(leaning(t) + 1.2 * k.wobble(t, 13))
    b.rotation_euler = (a, math.radians(2.5 * math.sin(t * 6.2) * walk), math.pi)
    world = Matrix.LocRotScale(b.location, b.rotation_euler.to_quaternion(), V((20,) * 3))
    # head and eyes
    w = watch(t)
    target = V(hand(t)).lerp(V((0, -2, 1)), .55).lerp(V(you), w)
    loc = world.inverted() @ target - who.head.location - V((0, 0, .11))
    turn, nod = math.atan2(loc.x, -loc.y), math.atan2(-loc.z, math.hypot(loc.x, loc.y))
    who.head.rotation_euler = (max(-.5, min(.6, nod * .75)) + .03 * k.wobble(t, 15), math.radians(9) * w * math.sin(t * .9), max(-.8, min(.8, turn * .8)))
    inner = Matrix.LocRotScale(who.head.location, who.head.rotation_euler.to_quaternion(), V((1, 1, 1)))
    for o in who.eyes:
        o.rotation_mode = 'QUATERNION'
        d = (world @ inner).inverted() @ target - o.location
        d.x, d.z = max(-.6 * abs(d.y), min(.6 * abs(d.y), d.x)), max(-.45 * abs(d.y), min(.35 * abs(d.y), d.z))
        o.rotation_quaternion = d.to_track_quat('-Y', 'Z')
    # the right hand: wait, press, or slap
    sw = swing(t)
    hit = max(0, sw)
    press = sum(k.smooth((t - x + .10) / .09) * (1 - k.smooth((t - x - .03) / .12)) for x in COINS + BEEPS)      # a finger that really pushes the button
    p = V((0, 1.1 * press, 0)) + V(hand(t)).lerp(V((1.3, GLASS - .62, -1.75)), hit) + V((1.2, -3.4, 1.0)) * max(0, -sw)
    lean_up = max(hit, k.smooth((t - 14.4) / .5) * (1 - k.smooth((t - 16.9) / .5)))
    point = (1 - lean_up) * k.smooth((p.z + 9) / 6) + k.smooth((t - 6.8) / .4) * (1 - k.smooth((t - 8.0) / .3))
    who.hand.location = who.reach_to('R', world.inverted() @ p, V((-1, .35, -.75)).lerp(V((-.35, .15, -1)), lean_up))       # elbow low when he leans on the glass
    X, Z = V((1, 0, 0)), V((0, 0, 1))
    raise_it = math.radians(-90 * point - 178 * lean_up) - a - .12 * math.sin(t * 9) * point        # 0 hangs down, -90 points, -180 is flat on the glass
    rest = max(0, 1 - point - lean_up)
    q = Quaternion(X, raise_it) @ Quaternion(Z, 1.0 * rest)
    q = q.slerp(who.relaxed('R'), k.smooth(rest))
    if who.hand.rotation_quaternion.dot(q) < 0:
        q.negate()
    who.hand.rotation_quaternion = q
    who.wrist('R')
    keys = who.hand.data.shape_keys.key_blocks
    keys['point'].value, keys['flat'].value, keys['relax'].value = min(1, point), lean_up, rest
    who.hold(a)
    who.hang(a, 3.0 * k.trail(forward, t, 1.15, 2.6), -2.2 * k.trail(lambda q: hips(q)[0] / 20, t, 1.15, 2.6) + .05 * math.sin(t * 6.2) * walk + .02 * k.wobble(t, 21))
    # legs: feet stay put, or walk
    floor = -27.
    flat = lambda x: V((-x.x / 20, -x.y / 20, 0))
    now, gone = flat(h), {}
    speed = min(1, (flat(V(hips(t + .1))) - flat(V(hips(t - .1)))).length / .2 / 1.1)
    for n, x, ph in (('L', 1, 0.), ('R', -1, math.pi)):
        w = t * 6.2 + ph
        step = flat(V(hips(t + (.10 if x > 0 else -.10))))
        gone[n] = (step.x + x * .105, step.y + .02 * x + .30 * speed * math.sin(w), .09 * speed * max(0, math.cos(w)), .35 * speed * math.sin(w))
    who.ground.location, who.ground.rotation_euler, who.ground.scale = (0, 0, floor), (0, 0, math.pi), (20,) * 3
    who.stand(V((now.x - (b.location.x - h.x) / 20, now.y, (b.location.z - floor) / 20)), a, gone)


# ---------- what you hear ----------
def sounds(s):
    s.hum(0, LENGTH, .05)
    s.breath(0, LENGTH, .05)
    s.thud(.02, .75)                                   # you land. The last picture is a fall, so the video runs in a circle
    s.crinkle(.04, .34)
    s.clang(.10, .16)
    s.breath(.35, 1.6, .16)
    for a, b in ((ONE, ONE + 2.2), (TWO, SNAG), (LAST, LENGTH)):
        s.motor(a, b, .22)
    for x in COINS:
        s.coin(x, .30)
    for x in BEEPS:
        s.beep(x, .13)
    for x in (ONE + .9, ONE + 1.3, TWO + 1.0, TWO + 1.5, SNAG, 13.0, 14.1, 17.7, LAST + .1):
        s.crinkle(x, .22)
    s.crinkle(TEETER + .22, .26)
    s.thud(LAND, .8)
    s.crinkle(LAND + .05, .3)
    s.thud(LAND + .36, .25)
    s.creak(7.2, .16)
    s.crinkle(7.45, .30)
    s.thud(7.95, .45)
    s.whoosh(DROP, 1.05, .24)
    s.quiet(TIP - .62, TIP + .12)                       # the edge. Nothing at all
    s.whoosh(TIP + .15, .95, .34)
    s.clang(SNAG, .55)
    for x in (12.9, 13.7, 14.5, 17.4, 18.0):
        s.creak(x, .14)
    for x in SLAPS:
        s.whoosh(x - .20, .22, .20)
        s.thud(x, 1.0)
        s.rattle(x + .02, .5)
    s.whoosh(LAST + .3, .9, .45)
    for a, b, rate in ((LAND, 8.0, 1.7), (8.6, TWO, 2.3), (SNAG + .4, 15.3, 2.0), (16.9, 19.2, 1.6)):
        s.heart(a, b, rate, .42)
