"""What every film with the people of the town needs: making them, letting them talk, hold things and turn up in crowds. A film file says only what is its own."""
import math

import bpy
import numpy as np

import cutouts
import folk
import town
from acting import alive
from pixel import pal, slab
from stage import N, P, SM, Actor, shine
from townsfolk import Local, Robber, body

TALK = 'press', 'ah', 'ee', 'oo'
S = lambda **q: q
F = lambda *a: {**folk.feel(*a), 'mask': None}                 # a face without the robber's mask
step = lambda t, n=12: math.floor(t * n + 1e-6) / n            # people change 12 times a second
grow = lambda t, a, b: SM((t - a) / (b - a))
track = lambda t, *q: float(np.interp(t, q[::2], q[1::2]))     # track(t, second, value, second, value, ...): straight from one to the next
each = lambda name, p, face, much=1.: folk.talk(name, p, face, TALK, much)
cycle = lambda name, n, make, face: {f'{name}{i}': (make(i / n), face) for i in range(n)}
hold = lambda thing, yaw, side='R', at=(0, -.04, .0), tilt=0: S(held={thing: (side, at, tilt - yaw, 0)})


def maker(people, things, cls={}):
    """person(k): how to make somebody. people: {who: what folk.Person needs}. things: {who: ((name, picture), ...)} what they may hold. cls: {who: a class of their own}."""
    cls = {**{k: body(q) for k, q in people.items() if body(q) is Local}, **cls}

    def person(k):
        def make():
            return cls.get(k, Robber)(name=k, **people[k], far=True, things={n: slab(f'{k}_{n}', f(), (0, 0, 0), .012, pixel=.0105) for n, f in things.get(k, ())})
        return cutouts.known(make, {**people[k], 'its class': cls[k]} if k in cls else people[k], things.get(k, ()))      # a change to the class draws them again
    return person


def breathe(casting):
    """Whoever holds a pose breathes in it. And the pose that shows shirt, face and hands comes first: it picks the colors for all the others."""
    done = []
    for _, poses in casting.values():
        if any(poses is q for q in done):
            continue
        done.append(poses)
        alive(poses, *[k for k in poses if '@' not in k and '_' not in k and not k[-1].isdigit()])
        q = sorted(poses.items(), key=lambda q: abs(q[1][0].get('yaw', 0)))
        poses.clear(), poses.update(q)


def hand(p, side='R', tall=1.):
    """Where a hand holds things in this pose: how far to the right of the feet, how high. From the pose itself, so nothing can float. Times size, and mirrored, if the person is."""
    me = {**folk.PLAIN, 'tall': tall}
    _, E_, W_, way, palm, _ = folk.arm_of(folk.full(p), side, me)
    g, a = (W_ + way * .070 + palm * .022) * tall, math.radians(p.get('yaw', 0.))
    x, _, z = p.get('at', (0, 0, 0))
    return float(x + g[0] * math.cos(a) - g[1] * math.sin(a)), float(z + g[2])


def load(film, casting, pixel=P, **more):
    return {k: cutouts.sprites(f'{film}_{k}', make, poses, pixel, **more) for k, (make, poses) in casting.items()}


class Twin(Actor):
    """Somebody who stands there more than once. All of them share their pictures. first: the one they copy; it never comes out itself."""
    def __init__(self, stage, tag, pics, first=None, **k):
        super().__init__(stage, tag, pics, **k)
        self.first = first

    def thing(self, name):
        if name not in self.made and self.first:
            q = self.first.thing(name)
            o = self.made[name] = bpy.data.objects.new(q.name, q.data)
            bpy.context.scene.collection.objects.link(o)
            self.stage.only.objects.link(o)
            o['who'] = self.tag
        o = super().thing(name)
        if self.first is None:
            o.hide_render = True
        return o


def many(stage, cast, kinds, n, spread=.10):
    """A crowd: n people, a little taller and smaller than each other. With enough kinds nobody comes twice; else the same ones stand far apart."""
    m = len(kinds)
    far = 1 if n <= m else next(k for k in range(max(1, round(m * .4)), m + 2) if math.gcd(k, m) == 1)
    pick = [kinds[i * far % m] for i in range(n)]
    first = {k: Twin(stage, f'{k}0', cast[k], pixel=P) for k in set(pick)}
    return [Twin(stage, f'{k}{i + 1}', cast[k], first=first[k], pixel=P, size=1 - spread / 2 + spread * ((i * 37) % 10) / 10) for i, k in enumerate(pick)]


def halo(stage, x, y, z, big, k=.5, rgb=(1, .72, .38)):
    """The glow around a lamp."""
    v, u = np.mgrid[0:100, 0:100] / 100.
    g = np.clip(1 - np.hypot(u - .5, v - .5) * 2, 0, 1) ** 2.2
    return shine('halo', g[..., None] * np.array(rgb), (x, y, z), (big, big), k, steps=0)


def swing(t, a=1., k=0., slow=1.):
    """A soft, uneven sway, in units of a."""
    return a * (.7 * math.sin(t * 2.1 * slow + k) + .3 * math.sin(t * 3.7 * slow + k * 2.3))


class Line:
    """A rope, a scarf, an arm of iron: a flat band from one point to another in the plane of the picture. put() moves its ends, length and all."""
    def __init__(self, name, skin, thick=.02, pixel=P):
        self.long = skin.h * pixel
        self.o = slab(name, skin, (0, 0, 0), thick, pixel=pixel)

    def put(self, x, y, z, X, Z):
        """from (x, z) below to (X, Z) above"""
        d = math.hypot(X - x, Z - z)
        self.o.hide_render = False
        self.o.location, self.o.rotation_euler, self.o.scale = (x, y, z), (0, math.atan2(X - x, Z - z), 0), (1, 1, d / self.long)

    def hide(self):
        self.o.hide_render = True


def rope(long=9., wide=4, colors=pal('3a2a1a', '6a5030', 'a08050', 'd0b47c'), seed=3):
    """Twisted hemp."""
    from pixel import Skin
    s = Skin(wide, N(long), seed)
    s.tone(np.clip(.55 + .45 * (((s.x + s.y) % 6) < 3) - .25 * (s.x > wide - 2), 0, 1), colors, .3)
    return s
