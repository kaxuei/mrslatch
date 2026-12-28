"""Look test for "You're already home": python tests/looks/home.py out.png width height samples second"""
import math
import os
import sys
import time
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import bpy
import numpy as np
from mathutils import Vector as V
import cutouts
import folk
import pixel
from pixel import TX, Skin, pal, slab

A = np.array
SEAT = dict(hips=.40, hands={'L': (.17, -.36, .635), 'R': (-.17, -.36, .635)}, elbows={'L': (.7, .3, -.6), 'R': (-.7, .3, -.6)},
            points={'L': (-.45, -.9, -.02), 'R': (.45, -.9, -.02)}, palms={'L': (0, 0, -1), 'R': (0, 0, -1)}, curl={'L': .25, 'R': .25}, lean=6)
KIN = {'mum': dict(skin='warm', hair=pal('120d1a', '221629', '3a2340', '5b3856', '8d5a76'), iris=('1d3b2c', '4f9a63'), locks=folk.long_hair, top='knit', seed=2,
                   coat=pal('3d0f22', '6b1b33', '9c2b45', 'c9455a', 'e87a7c'), shirt=pal('5c4a55', 'c9b2ae', 'e8d6c8', 'fff1df')),
       'dad': dict(skin='warm', hair=pal('26262c', '4a4a52', '77777d', 'a5a4a4', 'd6d2cb'), iris=('22324a', '5f8fc0'), locks=folk.swept, top='knit', seed=3, beard=True,
                   coat=pal('0f1f2b', '1a3444', '28505f', '3f7480', '6ba3a3'), shirt=pal('5b2d10', 'b5642a', 'de9a4a', 'f6cd84')),
       'gran': dict(skin='fair', hair=pal('6d6a7a', '9a97a5', 'c2bfca', 'e0dde2', 'ffffff'), iris=('3a3350', '8a7fb8'), locks=folk.bun, top='knit', seed=5,
                    coat=pal('2a1f45', '43326b', '644e94', '8d78bd', 'bcaade'), shirt=pal('4d3a18', 'a88436', 'd8b75c', 'f7e29b'))}


def kin(tag, yaw, look, stand=False, eye='wide', mouth='smile', brow='calm', call=False, more=()):
    """One of the family as a flat picture. call: with a phone at the ear."""
    def make():
        import props
        from pixel import slab
        p = props.Holder(tag, lower=False, things={'phone': slab('phone', props.tiny_phone(12, 24), (0, 0, 0), .012, pixel=.0062)} if call else None, **KIN[tag])
        p.look_like(eye=eye, brow=brow, mouth=mouth, more=more)
        if call:
            p.pose(yaw=yaw, look=look, held={'phone': ((.166, -.075 - .10, 1.235 - .335), 78, 0)}, **{**SEAT, 'hands': {**SEAT['hands'], 'L': (.205, -.085 - .10, 1.215 - .335)}, 'elbows': {**SEAT['elbows'], 'L': (.6, -.5, -.8)}, 'points': {**SEAT['points'], 'L': (-.10, .04, 1)}, 'palms': {**SEAT['palms'], 'L': (-1, 0, 0)}, 'curl': {'R': .25, 'L': .5}})
            return p.objects()
        p.pose(yaw=yaw, look=look, **({**SEAT, 'hands': {'L': (.20, -.16, .78), 'R': (-.20, -.16, .78)}, 'lean': 4} if stand else SEAT))
        return p.objects()
    return cutouts.cut_person(f'{tag}_{yaw}_{look}_{stand}_{eye}_{mouth}_{brow}_{call}_{len(more)}_d', make)


# ---------- painted by hand (in code) ----------
def wall(w, h):
    s = Skin(w, h, 2)
    g = pal('0d2a2b', '143c3a', '1c5049', '2a6a5c', '4b8a72')
    X, Y = s.x % 30, (s.y + (s.x // 30 % 2) * 18) % 36
    x, y = np.minimum(X, 29 - X) - 0., Y
    leaf = (((x - 14 + abs(y - 18) * .45) ** 2) / 14 + ((y - 18) ** 2) / 170 < 1) | ((abs(x - 3 - (y - 4) * .35) < 1.2) & (y > 3) & (y < 20)) | (((x - 5) ** 2 + (y - 26) ** 2) < 14)
    vein = (abs(x - 14) < .8) & (abs(y - 18) < 11)
    v = .30 + (s.blotch(22, 3) - .5) * .28 + leaf * .34 - vein * leaf * .22 - .15 * (s.y < 30)
    s.tone(np.clip(v, 0, 1), g, .4)
    rail = int(h - .92 / TX)
    wood = pal('2b1410', '4a2418', '6d3a22', '93552f', 'bd7a45')
    q = s.y >= rail
    p = (s.x % 44)
    vv = .42 + (s.blotch(9, 6) - .5) * .25 + ((s.y * 0 + s.r.random(w)[None]) - .5) * .18
    vv = vv + .22 * (p == 3) - .30 * (p == 2) - .30 * (p == 41) + .2 * (p == 42) * 1. + .30 * (s.y < rail + 4) - .35 * (s.y == rail + 5) - .2 * (s.y == rail + 14) * ((p > 3) & (p < 41))
    s.tone(np.clip(vv, 0, 1), wood, .4, q)
    s.up = np.where(leaf & ~q, .9, s.up * .6)
    return s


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


def curtain(w, h, seed, flip):
    s = Skin(w, h, seed)
    c = pal('35101c', '611a28', '94283a', 'c8454b', 'ee7a63')
    x = s.x if not flip else w - 1 - s.x
    wide = w * (.50 + .50 * (s.y / h - .62) ** 2 * 2.6)
    f = (x / wide * 5.5 + .3 * np.sin(s.y / 23)) % 1
    v = .55 + .36 * np.cos(f * 2 * math.pi) + (s.blotch(8, seed) - .5) * .12
    s.tone(np.clip(v, 0, 1), c, .4)
    dot = ((x * 1 + s.y) % 12 < 2) & ((x - s.y) % 12 < 2)
    s.c[dot] = s.c[dot] * .45 + pal('ffd9a0')[0] * .55
    tie = abs(s.y - h * .62) < 3
    s.c[tie] = pal('d8a23c')[0]
    s.a = x < wide
    return s


def cloth_front(w, h):
    s = Skin(w, h, 4)
    c = pal('6e7690', 'a3aabc', 'cfd3da', 'f0efe9', 'ffffff')
    f = np.sin(s.x / 9 + np.sin(s.x / 31) * 2)
    v = .62 + .24 * f * np.clip(s.y / 14, 0, 1) + (s.blotch(9, 2) - .5) * .1 - .1 * (s.y / h)
    s.tone(np.clip(v, 0, 1), c, .4)
    r = pal('5c1220', '962338', 'c93c4c')
    for y0, n in ((h - 13, 3), (h - 7, 2)):
        q = (s.y >= y0) & (s.y < y0 + n)
        t = Skin(w, h, 4).tone(np.clip(v, 0, 1), r, .4)
        s.c[q] = t.c[q]
    zig = abs((s.x % 12) - 6)
    q = abs(s.y - (h - 20) - zig * .8) < .9
    s.c[q] = r[1]
    s.a = s.y < h - 3 + 2 * f
    return s


def cloth_top(w, h):
    s = Skin(w, h, 6)
    c = pal('8d93a8', 'c3c6ce', 'e9e7e0', 'fffdf5')
    r = pal('5c1220', '8e2136', 'b93648', 'd9606a')
    v = .66 + (s.blotch(12, 3) - .5) * .35
    s.tone(np.clip(v, 0, 1), c, .4)
    a, b = (s.x // 7) % 2, (s.y // 7) % 2
    t = Skin(w, h, 6).tone(np.clip(v - .1, 0, 1), r, .4)
    s.c[(a & b) == 1] = t.c[(a & b) == 1]
    m = (a ^ b) == 1
    s.c[m] = (s.c[m] + t.c[m]) / 2
    s.up = ((s.x + s.y) % 2) * .7
    return s


def text(rows, colors):
    s = Skin(len(rows[0]), len(rows), 1)
    s.a = A([[ch != '.' for ch in r] for r in rows])
    s.c[:] = colors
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


CROWN = pal('9a5a10', 'd8921c', 'f7c23c', 'ffe58a')


def crown(k=1):
    """A paper crown, cut with scissors by somebody small."""
    s = Skin(34 * k, 22 * k, 5)
    x, y = s.x // k, s.y // k
    tip = np.abs((x + 3) % 11 - 5) * 1.9 + A([0, 3, 1, 4])[np.clip((x + 3) // 11, 0, 3)]
    s.tone(np.clip(.62 + (s.blotch(5, 2) - .5) * .4 - .02 * y, 0, 1), CROWN, .4)
    s.a = y > tip
    for i, c in enumerate(('e0503c', '4f9fd0', 'e0503c')):                # crayon jewels, not quite in the middle
        q = np.hypot(x - 6 - 11 * i, y - 15 - (i % 2)) < 2.4
        s.c[q] = pal(c)[0]
    s.c[(y == 20) & (x % 5 < 3)] = pal('e0503c')[0]
    s.glow[:] = .10
    return s


def small_chair():
    s = Skin(48, 74, 9)
    s.tone(np.clip(.55 + (s.blotch(6, 3) - .5) * .5 - .25 * (s.x % 47 > 44) + .2 * (s.x % 42 < 1), 0, 1), pal('1d5a6b', '2f8496', '55b0b8', '9adad2'), .4)
    s.a = (s.x < 6) | (s.x > 41) | ((s.y > 4) & (s.y < 17)) | ((s.y > 25) & (s.y < 32)) | ((s.y > 52) & (s.y < 60))
    s.a &= ~((s.y < 3) & ((s.x < 1) | (s.x > 46)))
    star = np.abs(s.x - 23.5) + np.abs(s.y - 10.5) < 5
    s.c[star] = pal('ffe58a')[0]
    return s


def flame():
    s = Skin(5, 11, 1)
    s.a = np.abs(s.x - 2) * 2.6 < np.minimum(s.y + 1, (11 - s.y) * 1.6)
    s.c[:], s.glow[:] = pal('ffb347')[0], 9
    s.c[(s.y > 4) & (s.x == 2)] = pal('fff3cf')[0]
    return s


def drawing():
    """Pinned to the wall by somebody small: five people. Four of them are only lines."""
    s = Skin(64, 46, 3)
    s.tone(np.clip(.8 + (s.blotch(9, 2) - .5) * .3 - .2 * (s.y > 43), 0, 1), pal('b9ab90', 'd8ccb0', 'efe6cd', 'fbf5e2'), .3)
    for i, (x, h, c) in enumerate(((9, 26, 'c4455a'), (20, 28, '28505f'), (31, 24, '8d78bd'), (42, 22, 'e09a1f'))):
        q = (abs(s.x - x) < 1) & (s.y > 40 - h) & (s.y < 40)
        q |= (abs(s.y - 40 + h * .55) < 1) & (abs(s.x - x) < 4)
        s.c[q | (abs(np.hypot(s.x - x, s.y - 40 + h) - 3) < .8)] = pal(c)[0]
    x = 54
    s.c[np.hypot(s.x - x, s.y - 27) < 4.5] = pal('e2b48e')[0]                      # the fifth is round, and wears a crown
    s.c[(np.hypot((s.x - x) / 4.5, (s.y - 36) / 6) < 1)] = pal('2f8f98')[0]
    s.c[(s.y > 17) & (s.y < 23) & (abs(s.x - x) < 5) & (s.y > 18 + (s.x % 4) * .9)] = pal('e0a020')[0]
    s.c[(s.y == 41) & (s.x > 3) & (s.x < 60)] = pal('4f8a4a')[0]
    s.c[np.hypot(s.x - 32, s.y - 1) < 1.6] = pal('d43d24')[0]
    return s


class Home:
    def __init__(self, w, h, spp):
        cuts = {k: cutouts.cut(*v[:1], **v[1]) for k, v in dict(
            clock=('vintage_grandfather_clock_01', dict(size=1.95)), cabinet=('painted_wooden_cabinet', dict(size=.98)), painting=('fancy_picture_frame_02', dict(size=.44)),
            shade=('lantern_chandelier_01', dict(size=.62)), pot=('brass_pot_01', dict(size=.17)), bread=('croissant', dict(nod=30, wide=.19)), jug=('jug_01', dict(size=.15)),
            bowl=('wooden_bowl_01', dict(nod=20, wide=.24)), cake=('strawberry_chocolate_cake', dict(nod=26, wide=.24)), wine=('wine_bottles_01', dict(size=.30)), plant=('potted_plant_04', dict(size=.24)),
            candles=('brass_candleholders', dict(size=.42)), apple=('food_apple_01', dict(size=.07)), vase=('ceramic_vase_03', dict(size=.28)), plate=('carved_wooden_plate', dict(nod=30, wide=.26))).items()}
        cuts.update({k: cutouts.cut(*v[:1], **v[1]) for k, v in dict(goblet=('brass_goblets', dict(size=.13)), books=('decorative_book_set_01', dict(wide=.26)), candle=('brass_candleholders', dict(size=.26)), tea=('tea_set_01', dict(nod=14, wide=.26))).items()})
        family = {'mum': kin('mum', 2, 8, eye='open', call=True), 'dad': kin('dad', 10, 4, True, eye='half'), 'gran': kin('gran', -30, -6, eye='happy', brow='up')}
        self.more()                                           # pictures a bigger scene needs, made before this one opens
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = self.s = bpy.context.scene
        s.render.engine, s.cycles.samples, s.cycles.use_denoising = 'CYCLES', spp, True
        s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.sample_clamp_indirect, s.cycles.adaptive_threshold = 5, 3, 4, .03
        from stage import graphics_card
        graphics_card(s)
        s.render.use_persistent_data, s.render.resolution_x, s.render.resolution_y = True, w, h
        s.view_settings.view_transform, s.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
        s.view_settings.exposure = .25
        n = lambda m: int(round(m / TX))
        # --- the room, from the back to the front ---
        slab('wall', wall(n(3.2), n(3.1)), (0, 3.3, 0), .03)
        slab('clock', cuts['clock'], (-.80, 3.40, 0), .05)
        slab('cabinet', cuts['cabinet'], (.72, 3.36, 0), .05)
        slab('painting', cuts['painting'], (.34, 3.24, 1.42), .03)
        slab('vase', cuts['vase'], (.52, 3.40, .97), .03)
        slab('candles', cuts['candles'], (.84, 3.38, .97), .02)
        self.kin = {}
        self.kin['gran'] = slab('gran', family['gran'], (.36, 2.14, .40), .018)
        self.kin['mum'] = slab('mum', family['mum'], (-.345, 2.12, .40), .018)
        self.kin['dad'] = slab('dad', family['dad'], (-.20, 2.92, .60), .018)
        top = slab('top', cloth_top(n(1.5), n(.86)), (0, 1.52, .600), .012)
        top.rotation_euler = (math.radians(-90), 0, 0)
        slab('front', cloth_front(n(1.5), n(.34)), (0, 1.515, .272), .012)
        for k, x, y in (('pot', .10, 2.02), ('jug', -.13, 1.86), ('bread', .22, 1.68), ('bowl', -.30, 1.70), ('cake', .02, 1.66), ('apple', -.13, 1.60), ('plate', .24, 1.80)):
            slab(k, cuts[k], (x, y, .612), .02, tile=.0008)
        for k, x, y in (('goblet', .33, 1.86), ('goblet', -.20, 1.72), ('tea', -.40, 1.86), ('candle', .30, 2.04)):
            slab(k, cuts[k], (x, y, .612), .02, tile=.0008)
        for i, dx in enumerate((-.045, .045)):
            slab(f'flame{i}', flame(), (.30 + dx, 2.03, .612 + cuts['candle'].h * TX - .012), .004)
        slab('books', cuts['books'], (.62, 3.30, .97), .03)
        slab('drawing', drawing(), (-.43, 3.27, 1.40), .003)
        # the clue: a small chair, and nobody on it
        slab('chair', small_chair(), (-.10, 1.40, .42), .025)
        slab('crown', crown(), (-.045, 1.375, .725), .004, turn=6)
        slab('shade', cuts['shade'], (.03, 2.06, 1.42), .02)
        chain = Skin(3, n(.6), 1)
        chain.c[:] = pal('4a3524')[0]
        chain.a = (chain.y % 4 < 3) & ((chain.y // 4 % 2 == 0) | (chain.x == 1))
        slab('chain', chain, (.03, 2.06, 2.02), .01)
        # --- the window ---
        W, H, x0, x1, z0, z1 = n(1.5), n(2.3), .30, .30, .74, 1.80
        hole = lambda x, y: (abs(x - W / 2 + .5) < x0 / TX) & ((H - y) * TX > z0) & ((H - y) * TX < z1)
        slab('boards', planks(W, H, pal('0f1b30', '1b2d49', '2b4466', '426088', '6584a8'), 19, 3, hole, wear=.22), (0, 1.0, 0), .05)
        fw = int(.045 / TX)
        F, G = n(2 * x0 + .09), n(z1 - z0 + .09)
        rim = lambda x, y: (x >= fw) & (x < F - fw) & (y >= fw) & (y < G - fw) & ~(abs(y - G * .30) < 2.5) & ~(abs(x - F * .5) < 1.5) if False else (x >= fw) & (x < F - fw) & (y >= fw) & (y < G - fw) & ~(abs(y - G * .27) < 2.5)
        slab('frame', planks(F, G, pal('6b7285', '9aa3b0', 'c9cfd2', 'eef0ea', 'ffffff'), 400, 5, rim, wear=.26), (0, .965, z0 - .045), .04)
        slab('sill', planks(n(.84), n(.055), pal('6b7285', '9aa3b0', 'c9cfd2', 'eef0ea', 'ffffff'), 30, 7, wear=.3), (0, .90, z0 - .075), .10)
        slab('plant', cuts['plant'], (-.235, .915, z0 - .020), .03)
        for side, x in ((0, -.285), (1, .285)):
            slab(f'curtain{side}', curtain(n(.085), n(1.2), 3 + side, bool(side)), (x, 1.10, z0 - .06), .02, sss=.3)
        # --- people ---
        self.him = folk.Person('him', lower=False)
        self.me = folk.Person('me', lower=False)
        for k in list(self.me.parts):
            if not k.endswith('R') and 'fingerR' not in k or k == 'earR':
                bpy.data.objects.remove(self.me.parts.pop(k).o)
        self.me.fixed = {}
        self.left = folk.Person('left', lower=False)             # your other hand, with the phone
        for k in list(self.left.parts):
            if not k.endswith('L') and 'fingerL' not in k or k == 'earL':
                bpy.data.objects.remove(self.left.parts.pop(k).o)
        self.left.fixed = {}
        import props
        self.call = slab('call', props.phone_front(), (0, 0, 0), .008, pixel=.00125)
        # --- light ---
        self.bulb = lamp((.03, 2.02, 1.56), None, .05, 21, (1, .70, .38))
        lamp((.0, 2.0, 1.30), (0, 2.0, 0), .5, 5, (1, .74, .45))
        lamp((-1.5, -.4, 2.6), (0, 1.0, 1.1), .7, 26, (.40, .60, 1))
        lamp((.2, 2.75, 2.35), (0, 3.3, 1.1), .6, 16, (1, .55, .32))
        lamp((.0, 1.46, 1.98), (0, 2.4, 1.0), .5, 9, (1, .80, .62))
        bpy.context.scene.world = bpy.data.worlds.new('w')
        s.world.color = (.010, .016, .032)
        c = bpy.data.cameras.new('eyes')
        c.lens, c.sensor_fit, c.sensor_height, c.clip_start = 36, 'VERTICAL', 36, .02
        c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = True, 2.7, 9
        self.eyes = bpy.data.objects.new('eyes', c)
        s.collection.objects.link(self.eyes)
        s.camera = self.eyes

    def more(self):
        pass

    def hold(self, t):
        """Your left hand with the phone: MUM is calling. It sinks when you look up."""
        h = math.floor(t * 12 + 1e-6) / 12
        sink = max(0, min(1, (h - .85) / 1.5)) ** 2 * .42
        p = V((-.066 + .004 * math.sin(h * 5), .035, 1.078 - sink + .004 * math.sin(h * 7)))
        self.call.location, self.call.rotation_euler = p, (math.radians(-12), math.radians(5), math.radians(-7))
        self.left.pose(at=(-.388, .32, -.152 - sink), hands={'L': tuple(V((.335, -.245, 1.215)))}, elbows={'L': (-.9, -.1, -.8)}, points={'L': (.12, .25, 1)}, palms={'L': (0, -1, .1)}, curl={'L': [.55, .5, .5, .5, .5]})

    def at(self, t):
        sm = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))
        held = math.floor(t * 12) / 12                         # people move on every second frame
        for i in (0, 1):
            o = bpy.data.objects[f'flame{i}']
            o.scale = (1, 1, 1 + .16 * math.sin(held * 23 + i * 2))
        shake = math.sin((held - .7) * 2 * math.pi / 1.15) * 17 * sm((held - .7) / .4) * (1 - sm((held - 2.7) / .4)) if held > .7 else 0
        self.him.look_like(eye='shut' if .30 < held % 3.1 < .42 else 'wide', brow='worry', mouth='press')
        self.him.pose(at=(-.02, 2.62, 0), look=shake, nod=2, tilt=shake * .12, twist=shake * .12, bob=.003 * math.sin(held * 2.2),
                      **{**SEAT, 'hands': {'L': (.15, -.34, .632), 'R': (-.15, -.34, .632)}, 'lean': 9})
        press = sm(t / .5)
        self.me.pose(at=(.53, .40, -.22), hands={'R': (-.375, .475 - .03 * (1 - press), 1.10)}, elbows={'R': (.9, -.1, -.8)}, points={'R': (-.16, .10, 1.)}, palms={'R': (0, 1, 0)}, curl={'R': [.05, .10, .05, .06, .12]})
        step = sm((t - 3.0) / 1.0)
        x = -.03 + .02 * math.sin(t * .9) + .30 * step
        self.eyes.location = (x, -.36 + .06 * sm(t / 3), 1.20 + .004 * math.sin(t * 2.1))
        self.eyes.rotation_euler = (V((.01 - .05 * step, 2.5, 1.10)) - self.eyes.location).to_track_quat('-Z', 'Y').to_euler()
        self.bulb.data.energy = 21 * (1 + .03 * math.sin(t * 9))

    def draw(self, path):
        import cv2
        self.s.render.image_settings.file_format = 'PNG'
        self.s.render.filepath = path
        bpy.ops.render.render(write_still=True)
        a = cv2.imread(path) / 255.
        cv2.imwrite(path, pixel.bloom(a, .45, .70) * 255)


if __name__ == '__main__':
    out, w, h, spp = sys.argv[1], *map(int, sys.argv[2:5])
    T = time.time()
    r = Home(w, h, spp)
    print('built', round(time.time() - T, 1), flush=True)
    if '%' in out:                                            # a moving piece: from second, to second, one of every n workers
        a, b, i, n = float(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8])
        for f in range(int(a * 24), int(b * 24)):
            if f % n == i and not os.path.exists(out % f):
                r.at(f / 24)
                r.draw(out % f)
    else:
        for t in sys.argv[5:]:
            T = time.time()
            r.at(float(t))
            r.draw(out.replace('.png', f'_{float(t):.2f}.png'))
            print(t, round(time.time() - T, 1), flush=True)
