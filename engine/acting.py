"""How people hold themselves, and how they get from one pose to the next.
stand(), sit() and the rest give poses for folk.Person. Everything can be changed: stand(lean=8, L=arm(90)). L and R are the arms, l and r the feet.
Act([(0, 'wait'), (.5, 'jump'), ...]) plays poses in order: a small wind-up, hips first and hands last, a little too far, and back."""
import math

import folk
from folk import arm

S = lambda **q: q
SIDES = {'L': ('arms', 'L'), 'R': ('arms', 'R'), 'l': ('feet', 'L'), 'r': ('feet', 'R'), 'lt': ('toes', 'L'), 'rt': ('toes', 'R'), 'lc': ('curl', 'L'), 'rc': ('curl', 'R')}


def pose(base, **q):
    """base with changes. L=arm(...) replaces the left arm. L=(x, y, z) puts the left hand at a place it has to touch. lc, rc: fingers. l, r: feet. lt, rt: toes."""
    p = {k: dict(v) if isinstance(v, dict) else v for k, v in base.items()}
    for k, v in q.items():
        if k in SIDES:
            group, side = SIDES[k]
            if group == 'arms' and len(v) == 3:                   # a place
                p.setdefault('hands', {})[side] = v
                p.get('arms', {}).pop(side, None)
            else:
                p.setdefault(group, {})[side] = v
        elif isinstance(v, dict) and isinstance(p.get(k), dict) and k != 'held':
            p[k].update(v)
        else:
            p[k] = v
    return p


def stand(k=1, **q):
    """The weight is on one leg: 1 on the right, -1 on the left. The hip over it is higher, the shoulder over it lower, the other knee is loose."""
    a, b = arm(3, 9, 24, 12, 8), arm(-6, 8, 17, 8, 8)
    f, g = (.125 * k, -.060, 0), (-.070 * k, .020, 0)
    base = S(sway=(-.030 * k, .004), tip=5 * k, slope=-4 * k, side=1.2 * k, lean=2, nod=2, tilt=-2 * k, hips=.688, splay=12, hipturn=5 * k,
             arms={'L': a if k > 0 else b, 'R': b if k > 0 else a}, feet={'L': f if k > 0 else g, 'R': g if k > 0 else f}, curl={'L': 'rest', 'R': 'rest'})
    return pose(base, **q)


def sit(**q):
    """On a seat, knees bent, feet on the floor. The back is round, the shoulders hang."""
    return pose(S(hips=.47, lean=6, nod=2, splay=9, feet={'L': (.10, -.40, .17), 'R': (-.10, -.37, .17)}, arms={'L': arm(20, 7, 52, 14, 50), 'R': arm(16, 7, 58, 14, 50)}, curl={'L': 'rest', 'R': 'rest'}), **q)


def seated(top=.34, floor=0., tall=1., yaw=76, **q):
    """Really on a seat: the hips on the cushion, the thighs along it, the feet on the floor. top: how high the cushion is. floor: where the feet may stand, None if there is nothing under them.
    Both in metres over the place where show() puts the person. tall: how tall this person is (body.tall). yaw: where the SEAT faces, 76 is to the right of the picture. Only the chest (twist) and the head (look) turn to the camera."""
    hips = top / tall + .072
    h, feet, toes = hips - .005, {}, {}
    for s, x, k in (('L', .085, 1), ('R', -.085, -1)):
        thigh, up = 86, 0
        need = 2. if floor is None else (h - .085 - floor / tall) / folk.LEG - math.cos(math.radians(thigh))
        if need > .995:                                            # too short for the floor: they hang and swing a little
            shin, up = 7 + 8 * k, -16
        else:
            shin = k * min(math.degrees(math.acos(max(need, .55))), 34)
        spot = folk.foot_of(thigh, thigh - shin, up, x, h)
        while up < 0 and floor is not None and spot[2] < floor / tall:   # the toes just reach the floor
            up += 4
            spot = folk.foot_of(thigh, thigh - shin, up, x, h)
        feet[s], toes[s] = tuple(float(v) for v in spot), up
    base = S(yaw=yaw, hips=hips, lean=-4, nod=2, splay=6, feet=feet, toes=toes, arms={'L': arm(20, 7, 52, 14, 50), 'R': arm(16, 7, 58, 14, 50)}, curl={'L': 'rest', 'R': 'rest'})
    return pose(base, **q)


def on_seat(p, top, floor, tall, yaw):
    """What is wrong with the way somebody sits. An empty list: nothing."""
    q, bad = folk.full(p), []
    low = (q['hips'] - .097) * tall
    if abs(low - top) > .05:
        bad.append(f'the body is {abs(low - top) * 100:.0f} cm {"over" if low > top else "inside"} the seat')
    off = abs((q['yaw'] + q['hipturn'] - yaw + 180) % 360 - 180)
    if off > 25:
        bad.append(f'the legs point {off:.0f} degrees away from where the seat faces')
    for s in 'LR':
        x, y, z = q['feet'][s]
        if floor is not None and z * tall < floor - .02:
            bad.append(f'the {s} foot is in the floor')
        if floor is not None and z * tall > floor + .05 and (q['hips'] - .09) * tall - floor < 2 * .30 * tall * .5 + .085 * tall:
            bad.append(f'the {s} foot is {(z * tall - floor) * 100:.0f} cm over the floor')
        if -y < .12:
            bad.append(f'the {s} leg stands instead of sitting')
    return bad


def drive(**q):
    """Hands at ten to two. Much too close to the wheel, like everybody in the first lesson."""
    return pose(sit(yaw=78, lean=9, nod=-3, L=(.13, -.335, .79), R=(-.13, -.335, .76), lc='fist', rc='fist', points={'L': (-.35, -.7, .5), 'R': (.35, -.7, .5)}, palms={'L': (-1, -.2, 0), 'R': (1, -.2, 0)}), **q)


LAG = {'lean': .9, 'nod': 1.6, 'tilt': 1.4, 'slope': 1.0}


def alive(poses, *names):
    """Two more pictures for each pose that is held for a while: the weight moves, the chest fills, the arms follow. Act shows them in turn."""
    for n in names:
        for k in [k for k in poses if k == n]:
            p, f = poses[k]
            q = folk.full(p)
            for tag, w in (('@a', 1), ('@b', -1)):
                more = {j: q[j] + w * d * (.7 if j != 'nod' else -1) for j, d in LAG.items()}
                more['sway'] = (q['sway'][0] + .005 * w, q['sway'][1])
                if p.get('arms'):
                    more['arms'] = {j: (v[0] + 1.6 * w, v[1] + 1.2 * w, v[2] + 2.5 * w, *v[3:]) if len(v) == 6 else v for j, v in p['arms'].items()}
                poses[k + tag] = {**p, **more}, f
    return poses


class Act:
    """beats: (second, pose), or (second, pose, how many pictures the way there takes; 12 a second). The first one is simply there.
    'run*8' is a cycle of 8 pictures; its speed is cycles a second as a third value: (0, 'run*8', 1.5). A pose with mouths (say_ah, say_ee, ...) is called 'say_'."""
    def __init__(self, poses, *beats):
        self.poses, self.beats, self.way, self.key = poses, beats, [], [''] * len(beats)
        for i, (t, name, *more) in enumerate(beats):
            if i == 0 or '*' in name or more and more[0] == 0:
                self.way.append(0)
                continue
            n = more[0] if more else 5
            a, b = self.still(i - 1, t), self.still(i, t)
            key = f'{a}>{b}'
            if f'{key}0' in poses and (f'{key}{n - 1}' not in poses or f'{key}{n}' in poses):
                key += f'~{n}_'                                    # somebody else goes the same way, but faster or slower
            self.key[i] = key
            if a != b and f'{key}0' not in poses:
                (pa, fa), (pb, fb) = poses[a], poses[b]
                poses.update(folk.move(key, pa, pb, n, faces=(fa, fb)))
                for k in range(n):                                 # what they hold stays in their hands on the way
                    if 'held' not in poses[f'{key}{k}'][0] and pa.get('held'):
                        poses[f'{key}{k}'][0]['held'] = pa['held']
                    arms = poses[f'{key}{k}'][0].get('arms') or {}
                    for side, way in arms.items():                 # no wrist bends further than a wrist can, not even for a twelfth of a second
                        if len(way) == 4:
                            up, fore, points, palm = way
                            arms[side] = up, fore, tuple(folk.limit(folk.unit(points), folk.unit(fore), 58)), palm
            self.way.append(n if a != b else 0)

    def still(self, i, t):
        """The pose of beat i at second t, as one name."""
        t0, name, *more = self.beats[i]
        if '*' in name:
            base, n = name.split('*')
            speed = more[0] if more else 1.
            return f'{base}{int(((t - t0) * speed * int(n)) % int(n) + 1e-4)}'
        return name + 'press' if name.endswith('_') else name

    def at(self, t, mouth='press'):
        """The name of the picture for second t."""
        t = math.floor(t * 12 + 1e-6) / 12
        i = max((k for k, b in enumerate(self.beats) if b[0] <= t + 1e-6), default=0)
        t0, name, *_ = self.beats[i]
        k = int((t - t0) * 12 + 1e-4)
        if self.way[i] and k < self.way[i]:
            return f'{self.key[i]}{k}'
        if name.endswith('_'):
            return name + (mouth if name + mouth in self.poses else 'press')
        n = self.still(i, t)
        if n + '@a' in self.poses:
            n += ('', '@a', '', '@b')[int((k - self.way[i]) // 5) % 4]
        return n
