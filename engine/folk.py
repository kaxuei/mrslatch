"""One person, built from numbers: big flat faces, pixel skins, posed by moving hands, feet and head."""
import math
import numpy as np
import pace
from pixel import TX, SKIN, Part, Skin, pal, tube, turn_m, unit

A = np.array
# ---------- small drawings ----------
EYE = {'open': ["..KKKKKKKK..", ".KKKKKKKKKKK", "KKwwIIIIwwKK", "K.wHHIIIIwK.", ".WWHHIIIIWW.", ".WWIIIJJIWW.", ".WWIIJJJIWW.",
                "..WWIJJIWW..", "...sSSSSs..."],
       'wide': ["..KKKKKKKK..", ".KKwwwwwwKKK", "KKwWIIIIWwKK", "K.WHHIIIIWK.", ".WWHHIIIIWW.", ".WWIIIJJIWW.", ".WWIIJJJIWW.",
                ".WWWIJJIWWW.", "..WWWWWWWW..", "...sSSSSs..."],
       'half': ["............", "..KKKKKKKK..", ".KLLLLLLLLKK", "KKKKKKKKKKKK", "K.wHHIIIIwK.", ".WWIIIJJIWW.", ".WWIIJJJIWW.",
                "..WWIJJIWW..", "...sSSSSs..."],
       'shut': ["............", "............", "............", "............", "............", "K..........K", ".KK......KKK",
                "..KKKKKKKK.K", "............"],
       'happy': ["............", "............", "............", "...KKKKKK...", "..KKKKKKKK..", ".KKK....KKK.", "KK........KK", "............", "............"],
       'squint': ["............", "............", ".KKKKKKKKKK.", "KKLLLLLLLLKK", "KKKKKKKKKKKK", ".WWIIJJJIWW.", "..WWIJJIWW..", "...sSSSSs...", "............"],
       'pin': ["..KKKKKKKK..", ".KKwwwwwwKKK", "KKwWWWWWWwKK", "K.WWWWWWWWK.", ".WWWWIIWWWW.", ".WWWIJJIWWW.", ".WWWWIIWWWW.", ".WWWWWWWWWW.", "..WWWWWWWW..", "...sSSSSs..."],
       'wet': ["..KKKKKKKK..", ".KKKKKKKKKKK", "KKwwIIIIwwKK", "K.wHHIIIIwK.", ".WWHHIIIIWW.", ".WWIIIJHIWW.", ".WWIIJJJIWW.", "..HHHHHHHH..", "...sHHHHs..."],
       'glare': ["............", "..........KK", ".......KKKKK", "...KKKKKKKKK", "KKKKKKIIwwKK", "KKKIIIIIIWK.", ".WWIIJJJIWW.", "..WWIJJIWW..", "...sSSSSs..."],
       'tired': ["............", "............", "..LLLLLLLL..", ".LLLLLLLLLLK", "KKKKKKKKKKKK", ".wwIIJJJIww.", "..wwIJJIww..", "..SSSSSSSS..", "...sSSSSs..."],
       'up': ["..KKKKKKKK..", ".KKHHIIIIKKK", "KKWHHIIIIWKK", "K.WIIIJJIWK.", ".WWIIJJJIWW.", ".WWWIJJIWWW.", ".WWWWWWWWWW.", "..WWWWWWWW..", "...sSSSSs..."],
       'dead': ["............", "KK........KK", ".KKK....KKK.", "...KKKKKK...", "....KKKK....", "...KKKKKK...", ".KKK....KKK.", "KK........KK", "............"]}


def glance(rows, d):
    """The same eye, looking d pixels to its right."""
    out = []
    for q in rows:
        n, on = list(q), [i for i, c in enumerate(q) if c in 'IJH']
        white = next((c for c in q if c in 'Ww'), None)
        if on and white:
            for i in on:
                n[i] = white
            for i in on:
                if 0 <= i + d < len(q) and q[i + d] in 'WwIJH':
                    n[i + d] = q[i]
        out.append(''.join(n))
    return out


# the eye on the right side of the picture, then the left one (it is drawn as a mirror image)
EYE.update({'aside': (glance(EYE['open'], 2), glance(EYE['open'], -2)), 'aback': (glance(EYE['open'], -2), glance(EYE['open'], 2)),
            'fear': (glance(EYE['wide'], 2), glance(EYE['wide'], -2))})
BROW = {'calm': ["..BBBBBBB....", "BBBBBBBBBBB..", "BB......BBBBB"], 'worry': ["BBBB.........", "BBBBBBBB.....", "...BBBBBBBBB.", ".........BBBB"],
        'cross': [".........BBBB", ".....BBBBBBBB", "BBBBBBBBBB...", "BBBBB........"],
        'sad': ["BBB..........", "BBBBB........", "..BBBBB......", "....BBBBBB...", "......BBBBBB.", ".........BBBB"],
        'angry': [".........BBBB", ".......BBBBBB", ".....BBBBBB..", "..BBBBBBB....", "BBBBBBB......", "BBBB........."],
        'up': ["...BBBBBB....", ".BBBBBBBBBB..", "BBB....BBBBB.", "..........BB."],
        'flat': ["BBBBBBBBBBBB.", "BBBBBBBBBBBBB"]}
MOUTH = {'calm': ["..............", "D............D", ".DDDDDDDDDDDD.", "..LLLLLLLLLL..", "...lLLLLLLl..."],
         'smile': ["D............D", ".DDDDDDDDDDDD.", ".DTTTTTTTTTTD.", "..DTTTTTTTTD..", "...LLLLLLLL..."],
         'oh': ["....DDDDDD....", "...DDDDDDDD...", "...DDDDDDDD...", "...DDRRRRDD...", "....DRRRRD....", "....LLLLLL...."],
         'press': ["..............", "..............", ".DDDDDDDDDDDD.", "D..LLLLLLLL..D", ".............."],
         # talking
         'ah': ["...DDDDDDDD...", "..DTTTTTTTTD..", "..DDDDDDDDDD..", "..DDDRRRRDDD..", "...DRRRRRRD...", "....LLLLLL...."],
         'ee': [".DDDDDDDDDDDD.", "DTTTTTTTTTTTTD", ".DTTTTTTTTTTD.", "..DDDDDDDDDD..", "...LLLLLLLL..."],
         'oo': ["..............", ".....DDDD.....", "....DDDDDD....", "....DDRRDD....", ".....DDDD.....", ".....LLLL....."],
         # feeling
         'scream': ["...DDDDDDDD...", "..DDTTTTTTDD..", ".DDTTTTTTTTDD.", ".DDDDDDDDDDDD.", ".DDDDRRRRDDDD.", "..DDRRRRRRDD..", "...DDRRRRDD...", "....LLLLLL...."],
         'grit': [".DDDDDDDDDDDD.", ".DTTDTTDTTDTD.", ".DDDDDDDDDDDD.", ".DTTDTTDTTDTD.", "..DDDDDDDDDD..", "...LLLLLLLL..."],
         'laugh': ["D............D", "DDDDDDDDDDDDDD", "DTTTTTTTTTTTTD", ".DDDDDDDDDDDD.", "..DDRRRRRRDD..", "...DDRRRRDD...", "....LLLLLL...."],
         'frown': ["..............", "...DDDDDDDD...", ".DDDDDDDDDDDD.", "DD..LLLLLL..DD", "....LLLLLL...."],
         'smirk': [".............D", "...DDDDDDDDDD.", "..DLLLLLLLL...", "...LLLLLLL....", ".............."],
         'gasp': ["....DDDDDD....", "...DDTTTTDD...", "..DDDDDDDDDD..", "..DDDDDDDDDD..", "..DDDRRRRDDD..", "...DDRRRRDD...", "....LLLLLL...."],
         'wobble': ["..DDDD..DDDD..", ".DTTTTDDTTTTD.", "DDTTTTTTTTTTDD", "DDDDDTTTTDDDDD", "DD..DDDDDD..DD", "....LLLLLL...."],
         'pout': ["..............", "....DDDDDD....", "...DDDDDDDD...", "..DD.LLLL.DD..", ".....LLLL....."],
         'tongue': ["DDDDDDDDDDDDDD", ".DDDDDDDDDDDD.", "...LLLRRRRR...", "......RRRRR...", ".......RRR...."],
         # nobody alive smiles like this
         'grin': ["D..................D", "DD................DD", ".DDDDDDDDDDDDDDDDDD.", ".DTTDTTDTTTTDTTDTTD.", ".DDTTDTTDTTDTTDTTDD.", "..DDTDTTDTTDTTDTDD..", "....DDDDDDDDDDDD...."]}
# head: half of each ring, front middle to back middle. z, then (x, y)
HEAD = [(.292, [(0, -.045), (.035, -.042), (.060, -.028), (.072, .020), (.060, .070), (.030, .092), (0, .096)]),
        (.262, [(0, -.092), (.042, -.088), (.078, -.064), (.100, .015), (.084, .092), (.044, .124), (0, .130)]),
        (.212, [(0, -.124), (.050, -.119), (.096, -.088), (.120, .010), (.102, .108), (.054, .145), (0, .152)]),
        (.166, [(0, -.133), (.052, -.128), (.102, -.094), (.125, .005), (.106, .108), (.056, .146), (0, .153)]),
        (.128, [(0, -.126), (.052, -.120), (.101, -.092), (.123, .002), (.104, .100), (.055, .136), (0, .142)]),
        (.084, [(0, -.132), (.050, -.124), (.096, -.088), (.115, -.002), (.096, .086), (.050, .116), (0, .122)]),
        (.044, [(0, -.129), (.043, -.119), (.082, -.080), (.099, -.008), (.080, .066), (.042, .088), (0, .092)]),
        (.006, [(0, -.118), (.030, -.110), (.054, -.078), (.070, -.012), (.060, .046), (.032, .062), (0, .066)])]
UB = .36
PIVOT = A([0, .02, .02])                                       # where the head turns


def head_rings():
    r = []
    for z, h in HEAD:
        right = [(x, y, z) for x, y in h]
        r.append([right[6]] + [(-x, y, z) for x, y, z in right[5:0:-1]] + right[:6])
    return A(r)


def head_uv():
    U, V = [], []
    for z, h in HEAD:
        u = [h[0][0], h[1][0], h[2][0], .175, .255, .315, UB]
        U.append([UB - x for x in u[6:0:-1]] + [UB + x for x in u])
        V.append([HEAD[0][0] - z] * 13)
    return A(U), A(V)


def oval(w, d, z, a, y=0., p=.8):
    c, s = np.cos(a), np.sin(a)
    return np.stack([w * np.sign(c) * abs(c) ** p, y + d * np.sign(s) * abs(s) ** p, np.full_like(a, z)], -1)


def loft(rows, n=12, gap=None):
    if gap is None:
        a = math.pi / 2 + np.arange(n) / n * 2 * math.pi
        return A([oval(w, d, z, a, y) for z, w, d, y in rows])
    out = []
    for i, (z, w, d, y) in enumerate(rows):
        g = math.radians(gap if np.isscalar(gap) else gap[i])
        out.append(oval(w, d, z, np.linspace(1.5 * math.pi + g, 3.5 * math.pi - g, n), y))
    return A(out)


# ---------- skins ----------
def flesh(tone, seed=0, shade=0., nails=False):
    def paint(w, h):
        s = Skin(w, h, seed)
        v = .66 + (s.blotch(6, seed) - .5) * .22 - shade
        s.tone(v, SKIN[tone], .55)
        if nails:
            q = (s.y > h - 4) & (abs(s.x - w * nails) < 2.2)
            s.line(q & (s.y < h - 1), SKIN[tone][-1], .5, .3)
        return s
    return paint


def cloth(colors, seed=0, folds=1., level=.55, hem=0, weave=0., creases=()):
    """creases: (how far down, how wide, how strong) of the folds that run round a sleeve or a leg."""
    def paint(w, h):
        s = Skin(w, h, seed)
        v = level + (s.blotch(9, seed) - .5) * .34 * folds + (s.blotch(4, seed + 5) - .5) * .16
        for at, wide, how in creases:
            z = s.y - at * h + np.abs((s.x * 1.0 + seed * 3) % 14 - 7) * .8
            v = v - how * np.exp(-(z / wide) ** 2) + how * .7 * np.exp(-((z + wide * 1.3) / wide) ** 2)
        v = v + weave * (((s.x + s.y) % 2) - .5)
        s.tone(np.clip(v, 0, 1), colors, .42)
        s.up += ((s.x + s.y) % 2) * .2
        if hem:
            s.line(s.y == h - hem, colors[0], 0)
            q = (s.y == h - hem + 1) & (s.x % 3 != 0)
            s.line(q, colors[-1], .8)
        return s
    return paint


def knit(colors, seed=0, bands=(), level=.62):
    def paint(w, h):
        s = Skin(w, h, seed)
        k = (s.x + np.where((s.x // 2) % 2, s.y, -s.y)) % 4                # little v-shaped stitches
        x, y = s.x % 6, s.y % 4
        vee = np.isin(y * 6 + x, [0, 5, 7, 10, 14, 15])
        v = level + (s.blotch(8, seed) - .5) * .3 + np.where(vee, .16, -.10) + (k == 0) * .03
        s.tone(np.clip(v, 0, 1), colors, .35)
        s.up = np.where(vee, .95, .15) + s.r.random((h, w)) * .1
        for a, b, c in bands:
            q = (s.y >= a * h) & (s.y < b * h)
            t = Skin(w, h, seed).tone(np.clip(v, 0, 1), c, .35)
            s.c[q] = t.c[q]
        s.rough[:] = .85
        return s
    return paint


def hair_skin(colors, seed=0, shine=.34):
    def paint(w, h):
        s = Skin(w, h, seed)
        strand = s.r.random(w)[None] * .34 + (s.x % 3 == 0) * -.10
        ring = np.exp(-((s.y - shine * h - (s.x * 5 % 4)) / 3.) ** 2) * .42
        s.tone(np.clip(.40 + strand + ring - .18 * (s.y / h) + (s.blotch(5, seed) - .5) * .2, 0, 1), colors, .35)
        s.up = np.broadcast_to(s.r.random(w)[None], (h, w)) * .9
        s.rough[:] = .62
        return s
    return paint


OPEN = ('coat', 'suit')                                         # tops that are open in front
# thumb, then the four fingers: 0 straight, 1 closed
HAND = {'rest': [.3, .28, .36, .44, .5], 'flat': 0., 'fist': [.8, 1, 1, 1, 1], 'point': [.7, 0, 1, 1, 1], 'grip': [.6, .72, .75, .78, .8], 'thumb': [-.35, 1, 1, 1, 1], 'claw': [.2, .5, .5, .5, .55],
        'spread': [-.3, -.08, 0, -.05, .05], 'pinch': [.55, .55, .3, .2, .15], 'two': [.8, 0, 0, 1, 1], 'phone': [.3, .5, .55, .6, .65]}


def flesh_shirt(seed):
    return cloth(pal('8e9cb0', 'c4cfdb', 'eef3f6', 'ffffff'), seed, level=.75)


# ---------- joints ----------
UPPER, FORE = .235, .225                                      # upper arm, forearm


def natural(u, x):
    """Where an elbow goes when nobody thinks about it. u: from the shoulder to the hand, x: 1 left, -1 right.
    Hanging: behind you. Hand in front: it points down. Hand over the head: in front."""
    out = math.degrees(math.asin(np.clip(u[0] * x, -1, 1)))
    fwd = math.degrees(math.atan2(-u[1], -u[2]))
    return turn_m((1, 0, 0), -fwd) @ turn_m((0, 1, 0), -out * x) @ A([x * .34, 1, 0]) + A([0, 0, -.35])


def arm(fwd=0, out=8, bend=14, inn=0, pro=0, wr=0):
    """An arm the way a body moves it, in degrees. fwd: the upper arm goes forward (90 straight ahead, 180 up, -40 back). out: away from the body.
    bend: the elbow (0 straight, 90 a right angle, 140 all the way). inn: the forearm turns inwards, across the body. pro: the palm turns down (90) or up (-90). wr: the hand bends towards its palm."""
    return fwd, out, bend, inn, pro, wr


def chest(q, me, f=.95):
    """How the chest is turned."""
    return turn_m((1, 0, 0), q.get('lean', 0.) * f + me['hunch'] * f * f) @ turn_m((0, 0, 1), q.get('twist', 0.) * f) @ turn_m((0, 1, 0), q.get('slope', 0.) * f)


def spine(p, q, me, f=None):
    """Bends the body: hips that shift and tilt, a back that leans, turns and sways, shoulders that tilt the other way."""
    p = np.asarray(p, float)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    dz = z - .74
    f = np.clip(dz / .42, 0, 1) if f is None else np.full_like(z, f)
    a, t = np.radians(q.get('lean', 0.)) * f + np.radians(me['hunch']) * f * f, np.radians(q.get('twist', 0.)) * f + np.radians(q.get('hipturn', 0.)) * (1 - f)
    s = np.radians(q.get('tip', 0.)) * (1 - f) + np.radians(q.get('slope', 0.)) * f
    x, dz = x * np.cos(s) + math.tan(math.radians(q.get('side', 0.))) * np.maximum(dz, 0), dz - x * np.sin(s)
    x, y = x * np.cos(t) - y * np.sin(t), x * np.sin(t) + y * np.cos(t)
    sx, sy = q.get('sway', (0., 0.))
    return np.stack([x + sx, y * np.cos(a) - dz * np.sin(a) - sy, y * np.sin(a) + dz * np.cos(a) + .74 + q.get('hips', .69) - .74 + q.get('bob', 0.)], -1)


def limit(v, u, most):
    """v, but never further than so many degrees away from u."""
    v, u = unit(v), unit(u)
    c = float(np.dot(v, u))
    if c >= math.cos(math.radians(most)):
        return v
    w = v - u * c
    w = unit(w) if np.linalg.norm(w) > 1e-6 else unit(np.cross(u, (0, 0, 1)) + 1e-6)
    return u * math.cos(math.radians(most)) + w * math.sin(math.radians(most))


def arm_of(q, side, me):
    """Shoulder, elbow, wrist, where the hand points, where the palm looks, and which way the elbow sticks out.
    q['arms'][side] = arm(...) moves with the body. q['hands'][side] = a place in the room, for hands that touch something."""
    x = 1 if side == 'L' else -1
    R = chest(q, me)
    S0 = spine(A([x * .150 * me['wide'], .004, 1.098]), q, me, .95) + R @ A([0, 0, q.get('shrug', 0.)])
    blade = lambda u: R @ A([-x * .012 * max(-u[1], 0), -.030 * max(-u[1], 0), .040 * np.clip((u[2] + .25) / 1.25, 0, 1)])      # the shoulder helps when an arm reaches out or up
    way = (q.get('arms') or {}).get(side)
    if way is not None and len(way) == 4:                         # four directions, from between()
        up, fore, fd, pn = (R @ unit(A(v, float)) for v in way)
        S = S0 + blade(R.T @ up)
        E = S + up * UPPER
        W = E + fore * FORE
        return S, E, W, fd, unit(pn - fd * np.dot(pn, fd)), unit(E - (S + W) / 2 + 1e-9)
    if way is not None:
        fwd, out, bend, inn, pro, wr = (*way, *(0,) * (6 - len(way)))
        F = R @ turn_m((1, 0, 0), -fwd) @ turn_m((0, 1, 0), -out * x)
        i, b = math.radians(inn), math.radians(np.clip(bend, 2, 148))
        up, b0, pn = F @ A([0, 0, -1.]), F @ A([-x * math.sin(i), -math.cos(i), 0]), F @ A([-x * math.cos(i), math.sin(i), 0])
        fore = up * math.cos(b) + b0 * math.sin(b)
        pn = turn_m(fore, pro * x) @ pn
        fd = unit(fore * math.cos(math.radians(wr)) + pn * math.sin(math.radians(wr)))
        S = S0 + blade(R.T @ up)
        E = S + up * UPPER
        return S, E, E + fore * FORE, fd, unit(pn - fd * np.dot(pn, fd)), -b0
    W = A((q.get('hands') or {}).get(side, (x * (.226 + .03 * me['belly']), -.050, .662)), float)
    S = S0 + blade(R.T @ unit(W - S0))
    d = W - S
    D = min(max(np.linalg.norm(d), .150), UPPER + FORE - .002)
    u = unit(d)
    W = S + u * D
    hint = (q.get('elbows') or {}).get(side)
    hint = natural(u, x) if hint is None else A(hint, float)
    k = (UPPER ** 2 - FORE ** 2 + D * D) / (2 * D)
    o = unit(hint - u * np.dot(hint, u))
    E = S + u * k + o * math.sqrt(max(UPPER ** 2 - k * k, 0))
    fore = unit(W - E)
    fd = limit((q.get('points') or {}).get(side, fore + A([0, -.10, -.08])), fore, 58)
    pn = A((q.get('palms') or {}).get(side, (-x, 0, 0)), float)
    pn = pn - fd * np.dot(pn, fd)
    return S, E, W, fd, unit(pn) if np.linalg.norm(pn) > 1e-4 else unit(np.cross(fd, (0, 1, .1))), o


class Person:
    def __init__(self, name='you', skin='warm', hair=pal('1c1018', '33191d', '552a22', '7e4128', 'b26a3a'), iris=('3a2116', 'a3672f'), locks=None,
                 top='coat', coat=pal('6b3410', 'a8590f', 'd9860f', 'f2ad1f', 'ffd35a'), shirt=pal('10222e', '1b3a4b', '28566a', '3f8090'), trousers=pal('141b33', '22305a', '35498a', '5470b4', '89a3d6'),
                 shoes=pal('5c1410', '9c2318', 'd43d24', 'f2684a'), seed=1, lower=True, face='open', beard=False,
                 body=None, head=None, age=0, glasses=False, moustache=False, made_up=False, hat=None, skirt=0., smart=False):
        """body: {tall, wide, belly, chest, limb, hunch}, all 1 or 0 when left out. head: how big. top: coat, suit, knit or plain.
        skirt: how far down it goes, 0 to 1 (a vicar has .95). smart: leather shoes in place of sneakers. hat: {'kind': 'peaked', 'bowler', 'beanie' or 'scarf', 'colors': ...}."""
        self.body = {'tall': 1., 'wide': 1., 'belly': 0., 'chest': 0., 'limb': 1., 'hunch': 0., **(body or {})}
        self.size, self.age, self.glasses, self.moustache, self.made_up, self.skirt = head, age, glasses, moustache, made_up, skirt
        self.name, self.tone, self.seed = name, skin, seed
        self.hair, self.iris, self.beard = hair, [pal(c)[0] for c in iris], beard
        self.face = dict(eye=face, brow='calm', mouth='calm')
        self.far = False                                       # cutouts.sprites sets this
        self.big = head or 1.
        self.parts, self.build, self.shut = {}, {}, False
        p = self.rest(top, lower)
        self.top, self.lower = top, lower
        S = lambda k: seed * 17 + k
        for side in 'LR':
            self.build[f'sleeve{side}'] = dict(paint=cloth(coat, S(1), creases=((.2, 2, .12), (.47, 3, .28), (.58, 2.5, .22), (.86, 2, .14)), level=.6) if top != 'knit'
                                               else knit(coat, S(1), ((.30, .36, shirt), (.40, .43, shirt))), ends=(True, False))
            self.build[f'cuff{side}'] = dict(paint=knit(shirt if top != 'knit' else coat, S(2)) if top != 'suit' else flesh_shirt(S(2)))
            self.build[f'palm{side}'] = dict(paint=flesh(skin, S(3)), sss=.25)
            for i in range(5):
                self.build[f'finger{side}{i}'] = dict(paint=flesh(skin, S(4 + i), nails=.37), sss=.25)
        self.build['neck'] = dict(paint=flesh(skin, S(9), .16), sss=.25)
        self.build['shirt'] = dict(paint=self.tee(shirt) if top == 'coat' else self.tie(shirt) if top == 'suit' else cloth(coat, S(10), level=.6, hem=2, creases=((.72, 3, .2), (.5, 4, .12))) if top == 'plain' else knit(coat, S(10), ((.30, .36, shirt), (.40, .43, shirt))))
        self.build['collar'] = dict(paint=knit(shirt if top != 'knit' else coat, S(11)) if top != 'suit' else flesh_shirt(S(11)))
        if top in OPEN:
            self.build['coat'] = dict(paint=self.coat_skin(coat, top == 'suit'), closed=False)
            self.build['hood' if top == 'coat' else 'lapel'] = dict(paint=cloth(coat, S(12), 1.4 if top == 'coat' else .5, .5 if top == 'coat' else .72), closed=False)
            self.build['lining'] = dict(paint=cloth(shirt, S(13), level=.35), closed=False)
        if lower:
            self.build['seat'] = dict(paint=cloth(trousers, S(14), .8, .45, weave=.12))
            if skirt:
                self.build['skirt'] = dict(paint=cloth(coat if top == 'plain' else trousers, S(16), 1.2, .5, 2), ends=(False, True))
            for side in 'LR':
                self.build[f'leg{side}'] = dict(paint=self.jean(trousers, side) if top in ('coat', 'knit') and not skirt else cloth(trousers, S(14), .8, .5, creases=((.5, 3, .2), (.62, 3, .16), (.93, 2, .2))), ends=(True, True))
                self.build[f'roll{side}'] = dict(paint=cloth(trousers, S(15), .5, .85, 2, .12))
                self.build[f'shoe{side}'] = dict(paint=cloth(shoes, 5, .4, .62) if smart else self.shoe(shoes))
                self.build[f'sole{side}'] = dict(paint=cloth(pal('0c0a0e', '1a161c', '2a242c', '3c343e'), 5, .3) if smart else self.sole())
                self.build[f'tongue{side}'] = dict(paint=cloth(shoes, 3, level=.8))
        for k, q in self.build.items():
            closed = q.get('closed', True)
            self.parts[k] = Part(f'{name}_{k}', p[k], q['paint'], closed, q.get('ends', (True, True)), sss=q.get('sss', 0))
        # head: its own parts, moved as one piece
        self.fixed = {}
        self.fixed['head'] = head_rings()
        self.parts['head'] = Part(f'{name}_head', self.fixed['head'], self.face_skin, uv=head_uv(), sss=.28)
        self.fixed['nose'] = A([[(-.009, -.120, .146), (-.005, -.129, .146), (.005, -.129, .146), (.009, -.120, .146)],
                                [(-.014, -.122, .118), (-.006, -.142, .116), (.006, -.142, .116), (.014, -.122, .118)],
                                [(-.022, -.122, .094), (-.010, -.161, .092), (.010, -.161, .092), (.022, -.122, .094)],
                                [(-.018, -.122, .080), (-.009, -.140, .080), (.009, -.140, .080), (.018, -.122, .080)]])
        self.parts['nose'] = Part(f'{name}_nose', self.fixed['nose'], self.nose_skin, False, sss=.3)
        for q, x in (('L', 1), ('R', -1)):
            self.fixed[f'ear{q}'] = tube([(x * .116, .004, .168), (x * .130, .012, .150), (x * .132, .012, .122), (x * .117, .004, .092)],
                                         [(.004, .012), (.010, .030), (.009, .024), (.004, .009)], 6, side=(1, 0, 0))
            self.parts[f'ear{q}'] = Part(f'{name}_ear{q}', self.fixed[f'ear{q}'], flesh(skin, 31, .08), sss=.5)
        if hat:
            self.wear(**hat)
        for i, r in enumerate(locks(seed) if locks else tousled(seed)):
            k = f'hair{i}'
            self.fixed[k] = r
            self.parts[k] = Part(f'{name}_{k}', r, hair_skin(hair, S(40 + i)))

    def wear(self, kind='peaked', colors=pal('0c1430', '16224a', '243668', '3a5290'), band=pal('c89a3c')[0], badge=True):
        """Something on the head."""
        def paint(w, h):
            q = cloth(colors, 5, .7, .6)(w, h)
            if kind == 'peaked':
                b = (q.y > h * .66) & (q.y < h * .66 + 4)
                q.line(b, band, .6, .3)
                q.line((q.y >= h * .66 + 4), colors[0], .2)
                if badge:
                    d = np.hypot(q.x - w / 2, (q.y - h * .60) * .9)
                    q.line(d < 5.2, band * .7, .5, .3)
                    q.line(d < 3.6, np.clip(band * 1.35, 0, 1), .9, .2)
            elif kind == 'bowler':
                q.line((q.y > h * .62) & (q.y < h * .84), colors[0] * .6, .3)
            elif kind == 'beanie':
                q.up = ((q.x % 4) < 2) * .8
                q.c = q.c * np.where(q.x % 4 < 1, .72, 1)[..., None]
            else:
                dots = (q.x % 9 == 2) & (q.y % 8 == 3) | (q.x % 9 == 6) & (q.y % 8 == 7)
                q.line(dots, band, .5)
            return q
        rows = {'peaked': [(.356, .050, .060, 0), (.350, .150, .162, -.002), (.326, .176, .190, -.002), (.282, .156, .176, .006), (.236, .148, .168, .010)],
                'bowler': [(.372, .040, .045, .004), (.366, .092, .104, .006), (.338, .138, .156, .008), (.270, .152, .172, .010), (.236, .152, .172, .010)],
                'beanie': [(.352, .030, .034, .010), (.340, .088, .100, .012), (.300, .140, .160, .012), (.240, .156, .178, .010), (.218, .162, .184, .010), (.206, .158, .180, .010)],
                'scarf': [(.322, .040, .044, .012), (.312, .092, .104, .012), (.270, .140, .158, .012), (.210, .152, .176, .014), (.140, .150, .168, .024), (.060, .124, .130, .040), (.010, .096, .096, .036)]}[kind]
        gap = [0, 0, 24, 40, 47, 44, 24]
        self.fixed['hat'] = loft(rows, 16) if kind != 'scarf' else loft(rows, 16, [max(g, 1) for g in gap])
        if kind == 'peaked':                                   # higher in front
            self.fixed['hat'][..., 2] -= (self.fixed['hat'][..., 1]) * .16
        self.parts['hat'] = Part(f'{self.name}_hat', self.fixed['hat'], paint, kind != 'scarf')
        edge = lambda w, h: cloth(np.asarray(colors) * (.4 if kind == 'peaked' else 1), 3, .4, .7)(max(w, 3), max(h, 3))
        if kind == 'peaked':
            x = np.linspace(-.125, .125, 9)
            bow = np.sqrt(1 - (x / .150) ** 2)
            self.fixed['peak'] = A([[(p, -.160 * b, .252) for p, b in zip(x, bow)], [(p * 1.02, -.160 * b - .066 * b, .224) for p, b in zip(x, bow)]])
            self.parts['peak'] = Part(f'{self.name}_peak', self.fixed['peak'], edge, False)
        if kind == 'bowler':
            self.fixed['brim'] = loft([(.238, .150, .170, .010), (.232, .196, .216, .010), (.244, .206, .226, .010), (.236, .196, .216, .010)], 16)
            self.parts['brim'] = Part(f'{self.name}_brim', self.fixed['brim'], edge, True, (False, False))

    # ---- skins that belong to one part ----
    def tie(self, c):
        """A white shirt and a tie in the colors of `shirt`."""
        def paint(w, h):
            s = Skin(w, h, 4)
            s.tone(np.clip(.66 + (s.blotch(9, 3) - .5) * .35, 0, 1), pal('8e9cb0', 'c4cfdb', 'eef3f6', 'ffffff'), .4)
            x = abs(s.x - w / 2 + .5)
            s.tone(np.clip(.5 + ((s.x + s.y) % 7 < 2) * .4, 0, 1), c, .2, (x < 2.6 + s.y / h * 3.6 - (abs(s.y - 7) < 2) * 1.2) & (s.y > 2))
            return s
        return paint

    def tee(self, c):
        def paint(w, h):
            s = Skin(w, h, 4)
            v = .5 + (s.blotch(9, 3) - .5) * .4
            s.tone(v, c, .5)
            light = pal('b9b7a3', 'd9d6bf', 'efecd6', 'fffbe8')
            t = Skin(w, h, 4).tone(v + .15, light, .5)
            q = (s.y // 6) % 2 == 0
            s.c[q] = t.c[q]
            return s
        return paint

    def coat_skin(self, c, suit=False):
        def paint(w, h):
            s = Skin(w, h, 8)
            v = .62 + (s.blotch(14, 5) - .5) * .46 + (s.blotch(5, 9) - .5) * .10 - .15 * (s.y / h > .9)
            s.tone(np.clip(v, 0, 1), c, .38)
            if suit:
                return self.suit_skin(s, v, c)
            for x0 in (0, w - 5):                                 # the two front edges: a band, a zip and press studs
                band = (s.x >= x0) & (s.x < x0 + 5)
                s.tone(np.clip(v + .12, 0, 1), c, .5, band)
                s.line((s.x == (x0 + 5 if x0 == 0 else x0 - 1)), c[0], 0)
                s.line(band & (s.x == x0 + 2) & (s.y % 14 == 5), pal('cfd6d8')[0], .9, .2)
                s.line(band & (s.x == (0 if x0 == 0 else w - 1)) & (s.y % 2 == 0), pal('8d9499')[0], .8, .3)
            for x0 in (int(w * .085), int(w * .915) - 19):          # pockets with a flap
                q = (s.x >= x0) & (s.x < x0 + 19) & (s.y > h * .60) & (s.y < h * .84)
                edge = q & ((s.x == x0) | (s.x == x0 + 18) | (s.y == int(h * .84)) | (s.y == int(h * .60) + 1))
                s.tone(np.clip(v + .08, 0, 1), c, .5, q)
                s.line(edge, c[0], 0)
                f = q & (s.y < h * .60 + 8)
                s.tone(np.clip(v + .22, 0, 1), c, .5, f)
                s.line(q & (s.y == int(h * .60) + 8), c[0], 0)
                s.line(q & (abs(s.x - x0 - 9) < 1) & (abs(s.y - int(h * .60) - 5) < 1), pal('cfd6d8')[0], .9, .2)
            for y0 in (int(h * .24),):
                s.line(s.y == y0, c[1], 0)
                s.line((s.y == y0 + 1) & (s.x % 3 > 0), c[-1], .7)
            s.line(s.y == h - 5, c[1], 0)
            s.line((s.y == h - 4) & (s.x % 3 > 0), c[-1], .7)
            return s
        return paint

    def suit_skin(self, s, v, c):
        w, h = s.w, s.h
        x = np.minimum(s.x, w - 1 - s.x)                       # from the front edge
        wide = 15 * np.clip(1 - s.y / (h * .52), 0, 1) ** .8
        s.tone(np.clip(v + .20, 0, 1), c, .4, x < wide)
        s.line((x >= wide) & (x < wide + 1.2) & (s.y < h * .50), c[0] * .7, 0)
        s.line((x < 1) & (s.y > h * .5), c[0], 0)
        for at in (.56, .72):
            s.line((np.hypot(x - 4, s.y - h * at) < 1.7), c[-1], .9, .3)
        s.line((abs(x - w * .16) < 9) & (abs(s.y - h * .74) < 1), c[0] * .8, 0)
        s.line((s.x > w * .80) & (s.x < w * .80 + 9) & (abs(s.y - h * .30) < 1), c[0] * .8, 0)
        s.line((s.x > w * .80 + 1) & (s.x < w * .80 + 8) & (s.y < h * .30 - 1) & (s.y > h * .30 - 5 - abs(s.x - w * .80 - 4) % 3), pal('eef3f6')[0], .6)
        return s

    def jean(self, c, side):
        def paint(w, h):
            s = Skin(w, h, 6 if side == 'L' else 7)
            v = .42 + (s.blotch(8, 2) - .5) * .3
            front = np.exp(-((s.x / w - .5) / .16) ** 2)
            v = v + .30 * front * np.exp(-((s.y / h - .30) / .22) ** 2) + .26 * front * np.exp(-((s.y / h - .56) / .07) ** 2)
            for at, how in ((.50, .24), (.62, .26), (.66, .16), (.90, .22), (.95, .2), (.06, .14)):
                z = s.y - at * h + np.abs((s.x + 5) % 16 - 8) * .7
                v = v - how * np.exp(-(z / 1.8) ** 2) + how * .6 * np.exp(-((z + 3) / 1.8) ** 2)
            v = v + .10 * ((s.x + s.y * 2) % 3 == 0)
            s.tone(np.clip(v, 0, 1), c, .5)
            for x0 in (int(w * .25), int(w * .75)):
                s.line(s.x == x0, c[0], 0)
                s.line((s.x == x0 + 1) & (s.y % 3 > 0), pal('d9964a')[0], .7)
            return s
        return paint

    def shoe(self, c):
        def paint(w, h):
            s = Skin(w, h, 5)
            s.tone(.62 + (s.blotch(5, 1) - .5) * .3, c, .5)
            top = abs(s.x / w - .75) if False else np.minimum(abs(s.x / w - .25), abs(s.x / w - .25 - 1))
            s.tone(.8 + 0 * s.x, pal('b9b2a2', 'd8d2c2', 'f3eee0', 'ffffff'), .5, s.y > h * .80)
            s.line(s.y == int(h * .80), c[0], 0)
            s.line((top < .10) & (s.y > h * .38) & (s.y < h * .76) & (s.y % 4 < 2), pal('fff6e4')[0], .9)
            s.line((top < .13) & (s.y > h * .38) & (s.y < h * .76) & (s.y % 4 == 2), c[0], 0)
            s.line(s.y < h * .10, c[0], .2)
            return s
        return paint

    def sole(self):
        def paint(w, h):
            s = Skin(w, h, 5)
            s.tone(.7 + (s.blotch(4, 1) - .5) * .5, pal('8f8778', 'c9c1b0', 'ece6d8', 'fffdf6'), .5)
            return s
        return paint

    def nose_skin(self, w, h):
        s = Skin(w, h, 3)
        side = abs(s.x - (w - 1) / 2) / (w / 2)
        s.tone(np.clip(.78 - side * .28 + (s.y > h * .55) * .02 - (s.y > h * .85) * .34, 0, 1), SKIN[self.tone], .3)
        s.line((s.y > h * .55) & (s.y < h * .78) & (side < .5), (SKIN[self.tone][3] + A([.10, -.06, -.04])).clip(0, 1), .4, .4)
        return s

    def bold(self, rows):
        """Seen from far away a thin line falls between two pixels. Lids and lips get one more row."""
        if not self.far:
            return rows
        out = [list(q) for q in rows]
        for j in range(len(rows) - 1, 0, -1):
            for i, q in enumerate(rows[j - 1]):
                if q in 'KD' and out[j][i] in '.sSLlwW':
                    out[j][i] = q
        return [''.join(q) for q in out]

    def face_skin(self, w, h):
        P, s = SKIN[self.tone], Skin(w, h, self.seed)
        top = HEAD[0][0]
        X, Z = s.x * TX - UB + TX / 2, top - (s.y + .5) * TX
        g = lambda x, z, a, b: np.exp(-((abs(X) - x) / a) ** 2 - ((Z - z) / b) ** 2)
        v = .74 + (s.blotch(7, self.seed) - .5) * .12
        v = v - .22 * g(.052, .148, .036, .016) - .20 * (Z < .018) - .12 * np.clip((abs(X) - .085) / .04, 0, 1) + .10 * g(.0, .20, .05, .03) + .08 * g(.062, .098, .02, .012)
        s.tone(np.clip(v, 0, 1), P, .26)
        blush = g(.068, .084, .026, .016) > .36 + (((s.x + s.y) % 2) * .22)
        s.c[blush] = s.c[blush] * A([1.0, .80, .78])
        r = np.random.default_rng(self.seed)
        for _ in range(16):                                    # freckles
            x, z = r.normal(0, .045), r.normal(.098, .010)
            q = (abs(X - x) < TX * .55) & (abs(Z - z) < TX * .55)
            s.c[q] = P[2]
        H = self.hair
        if self.beard:
            q = (Z < .074 - .3 * np.clip(.045 - abs(X), 0, 1)) & (abs(X) < .30) & ~((abs(X) < .034) & (Z > .034) & (Z < .062))
            t = Skin(w, h, 4).tone(np.clip(.45 + (s.blotch(3, 7) - .5) * .7, 0, 1), H, .5)
            s.c[q], s.up[q] = t.c[q], t.r.random(q.sum())
            q = (abs(X) < .042) & (Z > .062) & (Z < .076)
            s.c[q] = t.c[q]
        lash = H[0] * .55
        white, dim = pal('f4f1ea')[0], pal('b9b6c4')[0]
        K = {'K': lash, 'W': white, 'w': dim, 'I': self.iris[0], 'J': self.iris[1], 'H': (1, 1, 1, 1.2), 's': P[2], 'S': P[1] * .5 + P[2] * .5, 'L': P[3], 'B': H[0] * .6 + H[1] * .4}
        if self.far:                                           # a few pixels tall: only a dark pupil on a calm white can still be read
            K.update(W=pal('d2cec8')[0], w=pal('a9a6b2')[0], H=self.iris[0] * .22, I=self.iris[0] * .22, J=self.iris[0] * .10)
        M = {'D': pal('4a1620')[0], 'L': P[2] * A([1.12, .78, .80]), 'l': P[3], 'T': pal('f6efe2')[0], 'R': pal('c4474a')[0]}
        cx = UB / TX
        e, brows = EYE[self.face['eye']], ('up', 'cross') if self.face['brow'] == 'one' else (self.face['brow'],) * 2      # one: only one goes up
        y = (top - .152) / TX - (self.face['eye'] == 'wide')
        e, e2 = e if isinstance(e, tuple) else (e, e)
        if self.face['eye'] in ('shut', 'happy', 'squint', 'glare', 'dead'):
            e, e2 = self.bold(e), self.bold(e2)
        thick = 3 if self.far else 1
        if self.age:                                           # folds next to the mouth and under the eyes
            fold = P[1] * .45 + P[2] * .55
            s.line((Z < .100) & (Z > .040) & (abs(abs(X) - .046 - (.100 - Z) * .28) < thick * TX * .5), fold, 0)
            s.line((abs(abs(X) - .056) < .026) & (abs(Z - .112 - ((abs(X) - .056) / .026) ** 2 * .008) < thick * TX * .4), fold, 0)
        if self.made_up:
            M.update(L=pal('c8324c')[0], l=pal('e2607a')[0], D=pal('6e1226')[0])
            s.line((abs(abs(X) - .074) < .016) & (abs(Z - .098) < .010), P[3] * A([1., .74, .72]), .3)
        s.put(round(cx + .052 / TX - 6), y, e, K)
        s.put(round(cx - .052 / TX - 6), y, [q.replace('HHIIII', 'IIIIHH') for q in e2], K, True)   # the light sits on the same side of both eyes
        for q, x, flip in zip(brows, (cx + .046 / TX - 5, cx - .046 / TX - 8), (False, True)):
            yb = (top - .186) / TX - {'worry': 1, 'sad': 2, 'angry': -1, 'up': 4}.get(q, 0) - 2 * (self.face['eye'] in ('wide', 'pin', 'fear'))
            s.put(round(x), yb, BROW[q], K, flip)
        m = MOUTH[self.face['mouth']]
        if self.face['mouth'] in ('press', 'frown', 'smirk', 'wobble', 'pout'):
            m = self.bold(m)
        s.put(round(cx - len(m[0]) / 2), (top - .062) / TX, m, M)
        if self.moustache:
            x = abs(X) / .050
            q = (x < 1) & (abs(Z - .074 + .012 * x * x) < .0125 * (1 - x ** 3))
            t = Skin(w, h, 4).tone(np.clip(.55 + (s.blotch(3, 7) - .5) * .6, 0, 1), H, .5)
            s.c[q], s.up[q] = t.c[q], .8
        if self.glasses:
            x, z, t = abs(abs(X) - .053), abs(Z - top + (y + 4.5) * TX), thick * TX * (1.1 if self.far else 1)
            rim = (x < .046) & (z < .041) & ((x > .046 - t) | (z > .041 - t)) | (abs(X) < .010) & (z < t / 2)
            s.line(rim, pal('2a2230')[0], .8, .3)
        more = self.face.get('more') or ()
        drop = {'H': (.92, .97, 1., 1.3), 'h': pal('9cc4dc')[0], 'R': P[2] * A([1.05, .62, .62]), 'r': P[2] * A([1.05, .78, .74]), 'G': pal('4b3a3a')[0], 'P': pal('e9c9a0')[0], 'p': pal('c79f74')[0]}
        if 'tears' in more:
            for q in (1, -1):
                s.put(round(cx + q * .062 / TX - 1), y + 9, ["hH", "hH", "hh", ".H", "hH", ".h"], drop, q < 0)
        if 'sweat' in more:
            s.put(round(cx + .098 / TX), (top - .205) / TX, [".H.", ".H.", "HHh", "HHh", ".h."], drop)
        if 'scratch' in more:                                  # from the fight
            s.put(round(cx + .060 / TX), (top - .108) / TX, ["R.....", ".RR...", "...RR.", "R....R", ".RR...", "...RR."], drop)
        if 'dirt' in more:
            s.put(round(cx - .088 / TX), (top - .100) / TX, ["..GG...", ".G.GGG.", "GG.G...", "..G..G."], drop)
        if 'blush' in more:
            for q in (1, -1):
                s.put(round(cx + q * .075 / TX - 4), (top - .108) / TX, [".r.r.r.r", "r.r.r.r.", ".r.r.r.r"], drop, q < 0)
        return s

    def look_like(self, **face):
        """eye: open wide half shut happy squint pin wet glare tired up dead aside aback fear. brow: calm worry cross sad angry up flat one.
        mouth: calm smile oh press ah ee oo scream grit laugh frown smirk gasp wobble pout tongue grin. more: tears sweat scratch dirt blush."""
        self.face.update({'more': (), **face})
        self.paint_face()

    def blinks(self):
        """Stares do not blink: that is how you know the wrong ones."""
        return pace.NOW[0] is not None and self.face['eye'] in ('open', 'wide', 'fear', 'half', 'aside', 'aback', 'wet', 'tired', 'up') and (pace.NOW[0] + self.seed * .73) % 3.6 < .14

    def on_head(self, p):
        """A spot on the head, in the head's own measures, to where it is now."""
        return ((p - PIVOT) * self.big @ self.headm.T + self.headm @ A([0, .008, .02])) * self.body['tall'] + self.heado

    def paint_face(self):
        from pixel import image
        eye, self.shut = self.face['eye'], self.blinks()
        if self.shut:
            self.face['eye'] = 'shut'
        s = self.face_skin(self.parts['head'].skin.w, self.parts['head'].skin.h)
        self.face['eye'] = eye
        image(f'{self.name}_head_color', s.c)

    # ---- pose ----
    def rest(self, top='coat', lower=True, at=(0, 0, 0), yaw=0., lean=0., twist=0., bob=0., nod=0., look=0., tilt=0., hands=None, elbows=None, points=None, palms=None, curl=None, feet=None, hips=.69, toes=None, cloth=(0, 0),
             arms=None, sway=(0., 0.), tip=0., slope=0., side=0., shrug=0., hipturn=0., splay=7.):
        """sway: the hips go sideways (+ left) and forward, in metres. tip: the left hip sinks. slope: the left shoulder sinks. side: the back leans to the left. shrug: shoulders up, in metres.
        hipturn: the hips turn while the feet stay. splay: how far the toes point outwards. arms: arm(...) for each side."""
        B, self.grip = {}, {}                                  # grip: where each hand holds things
        yawm = turn_m((0, 0, 1), yaw)
        hands = hands or {}
        me, coat = self.body, top in OPEN
        limb = me['limb']

        def shape(rows):
            """Belly, chest and width, before the body bends."""
            out = []
            for z, w, d, y in rows:
                b, c = me['belly'] * math.exp(-((z - .84) / .13) ** 2), me['chest'] * math.exp(-((z - 1.06) / .08) ** 2)
                out.append((z, w * (me['wide'] + .30 * b + .16 * c), d * (.5 + .5 * me['wide'] + .55 * b + .10 * c), y - .050 * b))
            return out

        Q = dict(lean=lean, twist=twist, bob=bob, hips=hips, sway=sway, tip=tip, slope=slope, side=side, shrug=shrug, hipturn=hipturn, hands=hands, elbows=elbows, points=points, palms=palms, arms=arms)

        def bend(p, f=None):
            return spine(p, Q, me, f)
        n = 12
        fat = 0 if coat else .012
        body = [(1.168, .070, .066, .010), (1.150, .110, .080, .008), (1.115, .160, .096, .004), (1.03, .166, .112, 0), (.93, .160, .110, 0), (.82, .158, .108, 0), (.72, .166, .114, 0)]
        if not coat:                                           # a jumper hangs over its own tight hem
            body = [(1.168, .070, .066, .010), (1.150, .104, .080, .008), (1.112, .150, .096, .004), (1.03, .158, .112, 0), (.93, .150, .108, 0), (.83, .156, .112, 0), (.755, .166, .120, 0), (.735, .152, .106, 0), (.700, .150, .104, 0)]
        B['shirt'] = bend(loft([(z, w + fat, d + fat, y) for z, w, d, y in shape(body)], n))
        B['collar'] = bend(loft([(1.196, .056, .056, .008), (1.200, .068, .068, .008), (1.178, .078, .076, .008), (1.160, .076, .074, .010)], n))
        if coat:
            rows = [(1.166, .092, .086, .010), (1.140, .138, .100, .008), (1.108, .186, .116, .004), (1.02, .192, .134, 0), (.90, .188, .134, 0), (.78, .192, .138, 0), (.66, .200, .142, 0), (.645, .194, .137, 0)]
            gap = [26, 19, 15, 13, 14, 17, 21, 21]
            if top == 'suit':                                  # closer to the body, one button closed
                rows, gap = [(z, w * k, d * k, y) for (z, w, d, y), k in zip(rows, (1, .97, .93, .90, .88, .90, .93, .92))], [34, 32, 28, 20, 9, 7, 13, 14]
            rows = shape(rows)
            B['coat'] = bend(loft(rows, 14, gap))
            B['lining'] = bend(loft([(z, w - .008, d - .008, y) for z, w, d, y in rows], 14, gap))[:, ::-1]
            for k in ('coat', 'lining'):                       # the hem stays behind (cloth: back, sideways), the shoulders do not
                f = np.clip((1.02 - A([q[0] for q in rows])) / .375, 0, 1)[:, None] ** 1.6
                B[k] = B[k] + A([cloth[1], cloth[0], abs(cloth[0]) * .30]) * (f[..., None])
            if top == 'suit':
                B['lapel'] = bend(loft([(1.186, .074, .072, .012), (1.198, .092, .090, .018), (1.178, .112, .104, .020), (1.146, .128, .106, .012)], 14, [30, 34, 36, 40]))
            else:
                B['hood'] = bend(loft([(1.190, .088, .084, .012), (1.206, .108, .118, .030), (1.186, .134, .162, .052), (1.140, .150, .168, .050), (1.104, .136, .134, .030)], 14, [30, 34, 40, 46, 50]))
        # head
        self.headm = yawm @ turn_m((0, 0, 1), look) @ turn_m((1, 0, 0), nod) @ turn_m((0, 1, 0), tilt)
        base = bend(A([0, .012, 1.175]), .95)
        self.heado = yawm @ (base + A([0, 0, .038]) + (0, -math.sin(math.radians(lean)) * .03, 0)) * me['tall'] + A(at)
        chin = base + A([0, 0, .038])
        B['neck'] = tube([chin + A([0, .012, .035]), (chin + base) / 2 + A([0, .010, -.005]), base + A([0, .006, -.03])], [.054, .050, .056], 8)
        for side, x in (('L', 1), ('R', -1)):
            S, E, W, fd, pn, o = arm_of(Q, side, me)
            u = unit(W - S)
            self.grip[side] = yawm @ ((W + fd * .070 + pn * .022) * me['tall']) + A(at)
            th = np.cross(fd, pn) * (1 if side == 'R' else -1)        # towards the thumb
            j = .010 if top == 'coat' else .004
            inn = S + A([-x * .030, 0, .012])
            pts = [inn, S * .80 + E * .20, S * .45 + E * .55, S * .12 + E * .88 + o * .004, E * .86 + W * .14 + o * .004, E * .5 + W * .5, E * .15 + W * .85, W - unit(W - E) * .004]
            B[f'sleeve{side}'] = tube(pts, [(r + j) * limb for r in (.054, .062, .056, .052, .053, .050, .046, .042)], 8, side=(1, 0, 0) if abs(u[0]) < .8 else (0, 1, 0))
            t = unit(W - E)
            B[f'cuff{side}'] = tube([W - t * .012, W + t * .004, W + t * .020, W + t * .024], [.036, .040, .037, .030], 8)
            c = (curl or {}).get(side, 'rest')
            c = HAND[c] if isinstance(c, str) else c
            c = [c] * 5 if np.isscalar(c) else c
            P0 = W + t * .012
            B[f'palm{side}'] = tube([P0, P0 + fd * .030, P0 + fd * .062, P0 + fd * .084, P0 + fd * .090], [(.025, .017), (.034, .018), (.039, .017), (.038, .014), (.034, .009)], 8, math.pi / 8, side=th)
            for i, (q, L, out) in enumerate(((.029, .064, .10), (.010, .073, .03), (-.010, .068, -.03), (-.028, .054, -.11))):
                p = P0 + fd * (.082 - .004 * (i in (0, 3))) + th * q
                g, path, rad = unit(fd + th * out), [p], [.0098]
                ang = 0
                for m, (frac, k2) in enumerate(((.46, 42), (.30, 62), (.24, 46))):
                    ang += c[i + 1] * k2
                    p = p + (g * math.cos(math.radians(ang)) + pn * math.sin(math.radians(ang))) * L * frac
                    path.append(p)
                    rad.append((.0096, .0088, .0066)[m] * (1.25 if self.far else 1))
                B[f'finger{side}{i + 1}'] = tube(path, rad, 5, math.pi / 4, side=th)
            p, g = P0 + fd * .018 + th * .024 + pn * .004, unit(fd * .72 + th * .70 + pn * .18)
            path = [p]
            for m, (L, k2) in enumerate(((.034, 12), (.026, 34), (.018, 26))):
                g = unit(g + (fd * .5 + pn * .6 - th * .5) * c[0] * k2 / 40)
                p = p + g * L
                path.append(p)
            B[f'finger{side}0'] = tube(path, [.0135, .0118, .0108, .0074], 5, math.pi / 4, side=pn)
            if self.far:                                       # hands act too, so they are drawn a little bigger
                for k in ('palm', *(f'finger{i}' for i in range(5))):
                    k = k + side if k == 'palm' else f'finger{side}{k[-1]}'
                    B[k] = (B[k] - W) * 1.24 + W
            if lower:
                f = A((feet or {}).get(side, (x * .095, 0, 0)), float)
                h = spine(A([x * .078, .004, .735]), Q, me, 0.)
                knee = turn_m((0, 0, 1), hipturn * .5 + splay * x) @ A([x * .06, -1, 0])
                up = (toes or {}).get(side, 0.)                       # toes up (+) on the heel, heel up (-) on the ball of the foot
                spot, tip = f + A([0, .075 if up > 0 else -.085, 0]), turn_m((1, 0, 0), -up)
                lift = A([0, 0, (.030 if up > 0 else .096) * abs(math.sin(math.radians(up)))])      # the tip stays on the ground, not in it
                an = (f + A([0, .018, .085]) - spot) @ tip.T + spot + lift
                l = .312
                d = an - h
                D = min(np.linalg.norm(d), 2 * l - .001)
                u = unit(d)
                kn = h + u * D / 2 + unit(knee - u * np.dot(knee, u)) * math.sqrt(max(l * l - D * D / 4, 0))
                B[f'leg{side}'] = tube([h + A([0, 0, .02]), h * .72 + kn * .28, h * .30 + kn * .70, kn, kn * .72 + an * .28, kn * .35 + an * .65, an + A([0, 0, .012])],
                                       [(a * limb, b * limb) for a, b in ((.082, .092), (.081, .088), (.067, .074), (.061, .068), (.064, .070), (.058, .061), (.055, .056))], 8, side=(1, 0, 0))
                B[f'roll{side}'] = tube([an + A([0, 0, .040]), an + A([0, 0, .034]), an + A([0, 0, .000]), an + A([0, 0, -.004])], [.054, .063, .064, .055], 8, side=(1, 0, 0))
                big = 1.13
                y = lambda *v: [f + A([x * .02 * (-q[0]) / .15, q[0], q[1]]) * big for q in v]
                B[f'shoe{side}'] = tube(y((.075, .060), (.060, .062), (.005, .066), (-.060, .050), (-.115, .040), (-.150, .034), (-.160, .030)),
                                        [(a * big, b * big) for a, b in [(.024, .030), (.037, .046), (.043, .056), (.047, .042), (.050, .030), (.040, .022), (.022, .012)]], 9, side=(1, 0, 0))
                B[f'sole{side}'] = tube(y((.084, .016), (.070, .016), (.005, .016), (-.060, .016), (-.118, .016), (-.158, .018), (-.170, .020)),
                                        [(a * big, b * big) for a, b in [(.024, .014), (.042, .016), (.047, .016), (.052, .016), (.055, .016), (.044, .015), (.022, .011)]], 9, side=(1, 0, 0))
                B[f'tongue{side}'] = tube(y((-.052, .088), (-.030, .108), (-.012, .130), (-.010, .134)), [(.020, .006), (.024, .008), (.025, .008), (.018, .003)], 5, side=(1, 0, 0))
                for k in ('shoe', 'sole', 'tongue'):
                    B[k + side] = ((B[k + side] - spot) @ tip.T + spot + lift - an) @ turn_m((0, 0, 1), splay * x).T + an
        if lower:
            B['seat'] = bend(loft(shape([(.80, .150, .100, 0), (.75, .160, .108, .002), (.69, .158, .106, .004), (.655, .095, .066, .004)]), n), 0.)
            if self.skirt:                                     # hangs around both legs
                rows, L, R = [], *(A([B[f'leg{q}'][i].mean(0) for i in range(7)]) for q in 'LR')
                a = math.pi / 2 + np.arange(16) / 16 * 2 * math.pi
                for u in np.linspace(0, self.skirt * 6, 7):
                    l, r = (A([np.interp(u, range(7), v[:, i]) for i in range(3)]) for v in (L, R))
                    c, e = (l + r) / 2, (l - r) / 2
                    k = 1 if not rows else 0
                    w, d = np.hypot(e[0], .02) + .092 + .006 * u, abs(e[1]) + .098 + .010 * u
                    z = np.full(16, c[2] + .05 * k)
                    fold = 1 + .035 * u / 6 * np.cos(a * 8 + .4)
                    rows.append(np.stack([c[0] + w * np.cos(a) * fold + e[0] * 0, c[1] + d * np.sin(a) * fold - e[1] * np.cos(a) * -.6, z], -1))
                B['skirt'] = A(rows)
        return {k: v * me['tall'] @ yawm.T + A(at) for k, v in B.items()}

    def pose(self, hair=(0, 0), **q):
        """cloth and hair: how far the hem and the ends of the hair stay behind, back and sideways, in metres."""
        t = None if pace.NOW[0] is None else math.floor(pace.NOW[0] * 6) / 6
        air = 0 if t is None else .0035 * math.sin(t * 2.1 + self.seed)          # everybody breathes
        for k, r in self.rest(self.top, self.lower, **q).items():
            if k in self.parts:
                if air and k in ('coat', 'lining', 'shirt', 'collar', 'hood'):
                    r = r + A([0, 0, air]) * np.clip((r[..., 2:] - r[..., 2].min()) / .3, 0, 1)
                self.parts[k].move(r)
        if 'head' in self.parts and self.blinks() != self.shut:
            self.paint_face()
        for k, r in self.fixed.items():
            if any(hair) and k[:4] == 'hair' and k != 'hair0':
                r = r + A([hair[1], hair[0], abs(hair[0]) * .35]) * (np.linspace(0, 1, len(r)) ** 1.4)[:, None, None]
            self.parts[k].move(self.on_head(r))

    def objects(self):
        return [p.o for p in self.parts.values()]


# ---------- hair ----------
C0, R0 = A([0, .010, .152]), A([.136, .152, .156])


def on_head(az, pol, r=1.):
    a, p = np.radians(az), np.radians(pol)
    return C0 + R0 * A([np.sin(p) * np.sin(a), -np.sin(p) * np.cos(a), np.cos(p)]) * r


def lock(az, p0, p1, w, lift=.10, flick=0., swirl=0., hang=0., n=6, thick=.42):
    path = []
    for t in np.linspace(0, 1, n):
        p = p0 + (p1 - p0) * t
        path.append(on_head(az + swirl * t * t, p, 1 + lift * math.sin(math.pi * min(t * 1.05, 1)) + flick * t ** 3))
    if hang:
        e = path[-1]
        for t in (.3, .6, .85, 1):
            path.append(e + A([0, 0, -hang * t]) + (e - C0) * A([1, 1, 0]) * (.10 * math.sin(math.pi * t) + flick * t * t))
    m = len(path)
    f = np.interp(np.linspace(0, 1, m), [0, .15, .45, .75, .9, 1], [.55, .95, 1, .80, .50, .04])
    a = math.radians(az + swirl * .5)
    return tube(path, [(w * k, w * k * thick) for k in f], 5, side=(math.cos(a), math.sin(a), 0))


def cap(front=48, side=92, back=122, grow=1.0):
    az = 180 - np.arange(14) / 14 * 360                       # the back first, then round by the right-hand side of the picture
    az = -(180 - np.arange(14) / 14 * 360) if True else az
    rows = []
    for i, t in enumerate((.10, .35, .60, .82, .95, 1)):
        r = []
        for a in az:
            c = math.cos(math.radians(a))
            m = side + (front - side) * max(c, 0) ** .7 + (back - side) * max(-c, 0) ** .7
            r.append(on_head(a, m * t, grow * (1 if i < 5 else .955)))
        rows.append(r)
    return A(rows)


def tousled(seed=1):
    r = np.random.default_rng(seed)
    out = [cap()]
    j = lambda s: r.normal(0, s)
    for az in (180, 150, -150, 120, -120, 96, -96):                                    # back and sides
        out.append(lock(az + j(4), 62, 124 if abs(az) > 110 else 104, .046, .05, .10, j(8)))
    for az in range(-170, 180, 36):                                                    # over the top
        out.append(lock(az + j(6), 26 + j(4), 94 + j(6), .048, .11, .14 + j(.03), j(12)))
    for az, p1, w, f, sw in ((-64, 86, .036, .06, -14), (-38, 82, .038, .05, -18), (-12, 78, .040, .06, -20), (14, 72, .036, .08, -16), (40, 76, .036, .10, 18), (66, 88, .034, .06, 12)):
        out.append(lock(az, 14, p1, w, .15, f, sw))                                    # the fringe
    for az, p1, w in ((-30, 62, .028), (75, 66, .030), (165, 60, .032), (-120, 64, .030)):   # tufts that stand up
        out.append(lock(az, 12, p1, w, .16, .20, 24))
    return out


def long_hair(seed=2):
    r = np.random.default_rng(seed)
    out = [cap(44, 100, 130)]
    j = lambda s: r.normal(0, s)
    for az in (180, 155, -155, 130, -130, 106, -106, 86, -86):
        out.append(lock(az, 30, 96, .052, .08, .03, j(4), .20 + j(.02)))
    for az, p1, sw in ((-70, 98, -8), (-44, 88, -26), (-18, 70, -46), (8, 60, 40), (30, 72, 40), (56, 88, 24), (76, 98, 8)):
        out.append(lock(az, 6, p1, .040, .12, .04, sw, .05 if abs(az) > 65 else 0))
    return out


def swept(seed=3):
    r = np.random.default_rng(seed)
    out = [cap(46, 88, 118)]
    for az in range(-170, 180, 34):
        out.append(lock(az, 40, 98 if abs(az) > 60 else 60, .046, .05, .02, 6))
    for az in (-50, -28, -6, 16, 38):
        out.append(lock(180 + az * .7, -52, 46, .042, .20, .02, 0))
    return out


def bun(seed=4):
    out = [cap(46, 96, 124)]
    for az in range(-180, 180, 30):
        out.append(lock(az, 118 if abs(az) > 100 else (92 if abs(az) > 50 else 56), 24, .044, .05, 0, 0))
    out.append(loft([(z, w, w * .94, .062) for z, w in ((.392, .014), (.384, .040), (.362, .060), (.330, .064), (.302, .050), (.284, .034))], 9))
    return out


def bald(seed=5):
    """Only a ring of hair around the back."""
    out = []
    for az in range(80, 281, 20):
        out.append(lock(az, 78, 118, .034, .015, .02, 0, thick=.30))
    return out


def curly(seed=6):
    r = np.random.default_rng(seed)
    out = [cap(46, 96, 122, 1.10)]
    for az, pol in [(a, p) for p in (22, 48, 74, 98) for a in range(0, 360, 60 if p < 30 else 32)]:
        if pol < 70 or 60 < az < 300 or pol < 80:
            q = on_head(az + r.normal(0, 7), pol, 1.12 + r.random() * .10)
            out.append(tube([q + A([0, 0, k]) for k in (-.040, -.022, .012, .034, .042)], [.012, .040, .046, .028, .006], 6))
    return out


def ponytail(seed=7):
    out = [cap(44, 94, 118, 1.05)]
    for az in range(-180, 180, 30):
        out.append(lock(az, 112 if abs(az) > 100 else (88 if abs(az) > 50 else 54), 40, .044, .05, 0, 0))
    tail = [A([0, .165, .215]), A([.004, .225, .225]), A([.010, .262, .165]), A([.012, .262, .080]), A([.004, .240, .000]), A([-.006, .225, -.050])]
    out.append(tube(tail, [.022, .040, .050, .046, .034, .008], 7))
    out.append(tube(tail[:3], [.034, .030, .012], 6))
    return out


def bob(seed=8):
    out = [cap(46, 104, 132)]
    for az in range(70, 291, 20):
        out.append(lock(az, 40, 116, .050, .10, .02, 0, .045))
    for az, sw in ((-52, 10), (-32, 6), (-12, 3), (8, -2), (28, -6), (50, -10)):
        out.append(lock(az, 8, 72, .042, .10, .02, sw))
    return out


def swing(poses, **how):
    """Clothes and hair for the big moves. how: name=(coat back, coat sideways, hair back). A name covers all its versions (say covers say_ah)."""
    at = lambda k: how.get(k) or how.get(k.split('_')[0].rstrip('0123456789'))
    return {k: (dict(p, cloth=at(k)[:2], hair=(at(k)[2], at(k)[1] * .3)) if at(k) else p, f) for k, (p, f) in poses.items()}


def around(ph, keys):
    """A soft curve through a cycle. keys: (when, how much), when from 0 to 1."""
    k, v = A(keys, float).T
    p = (np.arange(-120, 240) + .5) / 120
    y = np.interp(p, np.concatenate([k - 1, k, k + 1]), np.concatenate([v, v, v]))
    w = np.exp(-.5 * (np.arange(-9, 10) / 3.4) ** 2)
    y = np.convolve(y, w / w.sum(), 'same')
    return float(np.interp(ph % 1, p, y))


# One leg through one cycle, from the moment its foot lands: how far the thigh swings forward, how far the knee is bent, how far the toes point up. In degrees.
WALK = dict(thigh=((0, 24), (.12, 19), (.30, 3), (.48, -15), (.58, -13), (.70, 9), (.82, 26), (.92, 29)), knee=((0, 6), (.12, 20), (.30, 9), (.46, 9), (.58, 38), (.70, 64), (.82, 44), (.93, 8)),
            toes=((0, 20), (.08, 3), (.30, 0), (.44, -12), (.56, -40), (.66, -46), (.80, -10), (.92, 18)))
RUN = dict(thigh=((0, 34), (.10, 26), (.22, 4), (.35, -24), (.46, -26), (.58, 6), (.70, 44), (.80, 62), (.90, 54)), knee=((0, 22), (.10, 42), (.22, 34), (.35, 16), (.46, 46), (.58, 104), (.70, 116), (.80, 92), (.90, 48)),
           toes=((0, 8), (.09, 0), (.20, -4), (.34, -46), (.46, -70), (.60, -62), (.74, -30), (.88, 4)))
LEG = .312


def foot_of(thigh, knee, up, x, hip):
    """Where the foot is for these angles. hip: height of the hip joint."""
    a, b = math.radians(thigh), math.radians(thigh - knee)
    an = A([x, .004 - LEG * (math.sin(a) + math.sin(b)), hip - LEG * (math.cos(a) + math.cos(b))])
    s = A([0, .075 if up > 0 else -.085, 0])
    off = (A([0, .018, .085]) - s) @ turn_m((1, 0, 0), -up).T + s + A([0, 0, (.030 if up > 0 else .096) * abs(math.sin(math.radians(up)))])
    return an - off


def steps(curves, ph, k=1., wide=.07):
    """Both feet, and how high the hips have to be so that the lower foot stands on the ground."""
    feet, toes, low = {}, {}, []
    for s, x, q in (('L', wide, ph), ('R', -wide, ph + .5)):
        up = around(q, curves['toes']) * min(1, .4 + .6 * k)
        th, kn = around(q, curves['thigh']) * k, around(q, curves['knee']) * (.35 + .65 * k)
        feet[s], toes[s] = foot_of(th, kn, up, x, 0.), up
        low.append(-feet[s][2])
    return feet, toes, max(low) - .004


def walk(ph, stride=.21, lean=6, arms=1., wide=.062):
    """One moment of a walk. ph: 0 to 1 is two steps. The hips sway over the foot that carries, shoulders and arms go the other way, the head stays calm."""
    k = stride / .21
    feet, toes, high = steps(WALK, ph, k, wide)
    c, s2 = math.cos(2 * math.pi * ph), math.sin(2 * math.pi * ph)
    feet = {s: (p[0], p[1], max(p[2] + high, 0)) for s, p in feet.items()}
    a = 26 * k * (arms if arms > .3 else 1)
    late = math.cos(2 * math.pi * (ph - .04))
    return dict(feet=feet, toes=toes, hips=high + .004, lean=lean, twist=11 * c * k, hipturn=-9 * c * k, sway=(.022 * s2, 0), tip=-4.5 * s2, slope=3.5 * s2, nod=4 + 1.5 * math.cos(4 * math.pi * ph), look=-9 * c * k, tilt=-1.5 * s2, splay=6,
                cloth=(.022 + .022 * math.sin(4 * math.pi * ph - 1.2), .018 * math.sin(2 * math.pi * ph - .8)), hair=(.012 + .011 * math.sin(4 * math.pi * ph - 1.7), 0),
                arms={'L': arm(-4 - a * c, 7, 20 - 12 * late, 14, 10, 8 * late), 'R': arm(-4 + a * c, 7, 20 + 12 * late, 14, 10, -8 * late)}, curl={'L': 'rest', 'R': 'rest'})


def run(ph, stride=.34, lean=17, wide=.05):
    """One moment of a run. ph: 0 to 1 is two steps. The back leg pushes all the way out, the front knee comes up, and both feet leave the ground twice."""
    k = stride / .34
    feet, toes, high = steps(RUN, ph, k, wide)
    h = np.mean([steps(RUN, ph + d, k, wide)[2] for d in np.linspace(-.12, .12, 9)])         # the body flies in a soft line
    fly = .034 * max(0, math.cos(4 * math.pi * (ph - .455)))
    feet = {s: (p[0], p[1], max(p[2] + max(high, h) + fly, 0)) for s, p in feet.items()}
    c, s2 = math.cos(2 * math.pi * ph + .35), math.sin(2 * math.pi * ph)
    pump = lambda c: arm(-14 - 46 * c, 12, 96 - 16 * c, 16 + 12 * max(-c, 0), 4, 0)
    return dict(feet=feet, toes=toes, hips=max(high, h) + fly, lean=lean, twist=16 * c, hipturn=-12 * c, sway=(.012 * s2, .0), tip=-5 * s2, slope=5 * s2, nod=-8, look=-13 * c, splay=2,
                cloth=(.085 + .035 * math.sin(4 * math.pi * ph - 1.4), .02 * math.sin(2 * math.pi * ph)), hair=(.034 + .016 * math.sin(4 * math.pi * ph - 2), 0),
                arms={'L': pump(c), 'R': pump(-c)}, curl={'L': .9, 'R': .9})


# ---------- feelings and moves ----------
_F = lambda eye, brow, mouth, *more: dict(eye=eye, brow=brow, mouth=mouth, more=more)
FEEL = {'calm': _F('open', 'calm', 'calm'), 'happy': _F('happy', 'up', 'laugh', 'blush'), 'kind': _F('happy', 'calm', 'smile'), 'proud': _F('shut', 'up', 'smile'), 'hopeful': _F('up', 'worry', 'smile'),
        'scared': _F('fear', 'worry', 'press', 'sweat'), 'terror': _F('pin', 'sad', 'scream', 'sweat'), 'shock': _F('wide', 'up', 'gasp'), 'panic': _F('fear', 'sad', 'wobble', 'sweat'), 'nervous': _F('aside', 'worry', 'wobble', 'sweat'),
        'angry': _F('glare', 'angry', 'grit'), 'rage': _F('glare', 'angry', 'scream'), 'strict': _F('half', 'flat', 'press'), 'suspicious': _F('squint', 'one', 'press'), 'smug': _F('half', 'one', 'smirk'), 'sly': _F('aside', 'one', 'smirk'),
        'sad': _F('wet', 'sad', 'frown'), 'crying': _F('wet', 'sad', 'wobble', 'tears'), 'joy': _F('wet', 'sad', 'laugh', 'tears'), 'tired': _F('tired', 'flat', 'calm'), 'bored': _F('half', 'flat', 'calm'), 'disgust': _F('squint', 'cross', 'tongue'),
        'confused': _F('open', 'one', 'pout'), 'blank': _F('pin', 'calm', 'press'), 'wrong': _F('pin', 'calm', 'grin'), 'effort': _F('squint', 'cross', 'grit', 'sweat'), 'relief': _F('shut', 'sad', 'smile', 'sweat'), 'knocked': _F('dead', 'sad', 'tongue')}


def feel(name, mouth=None, *more):
    q = dict(FEEL[name])
    return {**q, 'mouth': mouth or q['mouth'], 'more': tuple(q['more']) + more}


REST = dict(yaw=0., lean=0., twist=0., bob=0., nod=0., look=0., tilt=0., hips=.69, hands={'L': (.226, -.05, .662), 'R': (-.226, -.05, .662)}, elbows={'L': (.38, .92, -.15), 'R': (-.38, .92, -.15)},
            points={'L': (0, -.2, -1), 'R': (0, -.2, -1)}, palms={'L': (-1, 0, 0), 'R': (1, 0, 0)}, curl={'L': HAND['rest'], 'R': HAND['rest']}, feet={'L': (.095, 0, 0), 'R': (-.095, 0, 0)}, toes={'L': 0., 'R': 0.}, cloth=(0., 0.), hair=(0., 0.),
            sway=(0., 0.), tip=0., slope=0., side=0., shrug=0., hipturn=0., splay=7.)
LATE = {'hips': 0, 'bob': 0, 'feet': 0, 'toes': 0, 'look': 0, 'sway': 0, 'tip': 0, 'hipturn': 0, 'side': .04, 'slope': .06, 'shrug': .08, 'arms': .12, 'yaw': .03, 'lean': .05, 'twist': .06, 'nod': .10, 'tilt': .10, 'elbows': .10, 'hands': .12, 'points': .20, 'palms': .20, 'curl': .20}


def full(pose):
    """A pose with everything in it that it left out."""
    q = {}
    pose = {k: v for k, v in pose.items() if v is not None}
    for k, v in REST.items():
        w = pose.get(k, v)
        if isinstance(v, dict):
            w = {**v, **w}
            w = {i: HAND[j] if isinstance(j, str) else [j] * 5 if k == 'curl' and np.isscalar(j) else j for i, j in w.items()}
        q[k] = w
    return {**{k: v for k, v in pose.items() if k not in q}, **q}


def between(a, b, u):
    """u: a function that says for each kind of joint how far it is (0: a, 1: b, and it may swing past both)."""
    a, b, q = full(a), full(b), {}
    mix = lambda x, y, k: tuple(np.asarray(x, float) * (1 - k) + np.asarray(y, float) * k) if not np.isscalar(x) else x * (1 - k) + y * k
    for k in REST:
        w = u(k)
        if k in ('hands', 'elbows', 'points', 'palms'):        # arms are mixed as directions, so a hand travels in a curve around its shoulder
            continue
        if k == 'feet':                                        # a foot that goes somewhere is lifted
            q[k] = {}
            for i in 'LR':
                p, r = np.asarray(a[k][i], float), np.asarray(b[k][i], float)
                e = min(max(w, 0), 1)
                q[k][i] = tuple(p * (1 - e) + r * e + A([0, 0, min(.09, .45 * np.linalg.norm((r - p)[:2])) * math.sin(math.pi * e)]))
        elif isinstance(REST[k], dict):
            q[k] = {i: (list if k == 'curl' else lambda v: v)(mix(a[k][i], b[k][i], min(max(w, 0), 1) if k in ('curl', 'toes') else w)) for i in 'LR'}
        else:
            q[k] = mix(a[k], b[k], w)
    q['arms'] = {}
    for i in 'LR':
        x, y = (p.get('arms', {}).get(i) for p in (a, b))
        w = u('arms')
        if x is not None and y is not None and len(x) == len(y) == 6:
            q['arms'][i] = tuple(p * (1 - w) + r * w for p, r in zip(x, y))
        else:
            x, y = ways(a, i), ways(b, i)
            q['arms'][i] = tuple(tuple(swing_to(p, r, u(j))) for p, r, j in zip(x, y, ('arms', 'elbows', 'points', 'palms')))
    return {**{k: v for k, v in b.items() if k not in q and k not in ('hands', 'elbows', 'points', 'palms')}, **q}


PLAIN = {'tall': 1., 'wide': 1., 'belly': 0., 'chest': 0., 'limb': 1., 'hunch': 0.}


def ways(q, side):
    """An arm as four directions in the measures of the chest: upper arm, forearm, hand, palm."""
    S, E, W, fd, pn, _ = arm_of(q, side, PLAIN)
    R = chest(q, PLAIN).T
    return R @ unit(E - S), R @ unit(W - E), R @ fd, R @ pn


def swing_to(a, b, w):
    """From one direction to another along a curve. w may be a little under 0 or over 1."""
    a, b = unit(A(a, float)), unit(A(b, float))
    c = float(np.clip(np.dot(a, b), -1, 1))
    n = np.cross(a, b)
    if np.linalg.norm(n) < 1e-4:
        if c > 0:
            return b
        n = np.cross(a, (1., .05, 0))                           # straight up from straight down: past the front
    return turn_m(n, math.degrees(math.acos(c)) * w) @ a


def move(name, a, b, n=8, wind=.10, over=.10, faces=None, hold=0):
    """From pose a to pose b in n pictures (12 a second), the way a body does it: a small wind-up the other way, hips first and hands last,
    a little too far, and back. Coat and hair stay behind. faces: (face at the start, face at the end). Gives {name0: (pose, face), ...}."""
    def curve(t):
        t = min(max(t, 0), 1)
        if t < .22:
            return -wind * math.sin(math.pi * t / .22)
        t = (t - .22) / .78
        return 1 - (1 - t) ** 3 * math.cos(t * math.pi * 1.35) - 0 if over else t * t * (3 - 2 * t)
    out, last = {}, None
    f0, f1 = faces or (FEEL['calm'],) * 2
    for i in range(n):
        t = (i + 1) / n
        q = between(a, b, lambda k: curve((t - LATE.get(k, 0)) / (1 - LATE.get(k, 0))))
        v = curve(t) - (curve((i) / n) if i else 0)
        reach = (full(b)['lean'] - full(a)['lean']) / 30 + 3 * (full(a)['hips'] - full(b)['hips'])
        q['cloth'], q['hair'] = (.05 * v * reach, .02 * v), (.03 * v * reach, .01 * v)
        out[f'{name}{i}'] = q, (f0 if t < .35 else f1)
    return out


def talk(name, pose, face, mouths=('press', 'ah', 'ee', 'oo'), much=1.):
    """The same pose for each mouth, but the head and the hands talk too. Gives {name_ah: ...}."""
    out, p = {}, full(pose)
    for m, (nod, tilt, up) in zip(mouths, ((0, 0, 0), (-4, 2, .022), (2, -3, .010), (3, 1, -.008))):
        h = {k: (v[0], v[1], v[2] + up * much * (v[2] > .75)) for k, v in p['hands'].items()}
        more = {}
        if p.get('arms'):                                      # the whole arm talks, from the elbow
            more['arms'] = {k: (v[0] + 140 * up * much, v[1], v[2] + 300 * up * much * (v[2] > 40), *v[3:]) if len(v) == 6 else v for k, v in p['arms'].items()}
        out[f'{name}_{m}'] = {**p, 'nod': p['nod'] + nod * much, 'tilt': p['tilt'] + tilt * much, 'slope': p['slope'] + tilt * .6 * much, 'shrug': p['shrug'] + max(up, 0) * .4 * much, 'hands': h, **more}, {**face, 'mouth': m if m != 'press' else face['mouth'] if face['mouth'] not in ('laugh', 'scream', 'gasp', 'oh') else 'calm'}
    return out
