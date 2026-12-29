"""Bodies bend like bodies. Goes through every pose of the films that are made with acting.py, and every picture on the way from one pose to the next."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import acting
import folk

FILMS = ('driving_test', 'late_funeral', 'pilot_break', 'open_wide', 'on_a_hook', 'ran_past', 'floor_is_lava', 'five_minutes', 'dont_swipe')
deg = lambda a, b: math.degrees(math.acos(np.clip(np.dot(folk.unit(a), folk.unit(b)), -1, 1)))


def joints(p, side):
    S, E, W, fd, pn, o = folk.arm_of(p, side, folk.PLAIN)
    x = 1 if side == 'L' else -1
    u = folk.unit(W - S)
    return dict(wrist=deg(fd, W - E), elbow=deg(E - S, W - E), upper=np.linalg.norm(E - S), fore=np.linalg.norm(W - E), wing=o[0] * x > .80 and u[1] < -.6 and u[2] < .3 and p.get('arms', {}).get(side) is None)


def check(name, p, bad):
    for side in 'LR':
        j = joints(p, side)
        if j['wrist'] > 62:
            bad.append(f'{name} {side}: the hand is bent {j["wrist"]:.0f} degrees')
        if j['elbow'] > 150:
            bad.append(f'{name} {side}: the elbow is folded {j["elbow"]:.0f} degrees')
        if abs(j['upper'] - folk.UPPER) > .004 or abs(j['fore'] - folk.FORE) > .012:
            bad.append(f'{name} {side}: an arm changed its length')
        if j['wing']:
            bad.append(f'{name} {side}: the elbow sticks out sideways')
        for thing, on in (p.get('held') or {}).items():
            if not isinstance(on[0], str):
                bad.append(f'{name}: {thing} is not in a hand')


def test_natural_elbows():
    for u, way in (((0, 0, -1), (0, 1, 0)), ((0, -1, 0), (0, 0, -1)), ((0, -.1, 1), (0, -1, 0))):
        for x in (1, -1):
            assert deg(folk.natural(np.array(u, float), x), way) < 40, (u, x)


def test_steps():
    for make, k in ((folk.walk, 40), (folk.run, 40)):
        q = [make(i / k) for i in range(k)]
        low = [min(p['feet']['L'][2], p['feet']['R'][2]) for p in q]
        assert min(low) >= 0
        assert np.mean(np.array(low) < .012) > (.95 if make is folk.walk else .55), 'the feet slide over the ground'
        hips = np.array([p['hips'] for p in q])
        assert np.abs(np.diff(np.append(hips, hips[0]))).max() < .02, 'the hips jump'
        for p in q:
            bad = []
            check(make.__name__, p, bad)
            assert not bad, bad


def test_films():
    for f in FILMS:
        film = __import__(f)
        bad, n = [], 0
        for who, (_, poses) in film.CASTING.items():
            for name, (p, _) in list(poses.items()):
                n += 1
                check(f'{who} {name}', p, bad)
        print(f, n, 'poses')
        assert not bad, '\n'.join(bad[:40])


def test_seats():
    """SEATED in a film: {who: [(cushion height, floor or None, where the seat faces, names of poses)]}."""
    for f in FILMS:
        film = __import__(f)
        bad, n = [], 0
        for who, rows in getattr(film, 'SEATED', {}).items():
            poses = film.CASTING[who][1]
            for top, floor, yaw, names in rows:
                for k in names:
                    for name in [q for q in poses if q.split('@')[0].rstrip('0123456789').rstrip('_') == k]:
                        n += 1
                        bad += [f'{who} {name}: {w}' for w in acting.on_seat(poses[name][0], top, floor, film.tall_of(who), yaw)]
        print(f, n, 'poses on seats')
        assert not bad, '\n'.join(bad[:40])


if __name__ == '__main__':
    wrong = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'):
            try:
                f()
                print('ok  ', k)
            except AssertionError as e:
                wrong += 1
                print('BAD ', k, e)
    sys.exit(bool(wrong))
