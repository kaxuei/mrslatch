"""Does the video move at once, does the lie fall in time, and does it ever go quiet? Reads the story file, films nothing, takes seconds.
python3 opening.py ep10
The story file names the line where the lie falls: TWIST=1 (the first line is 0)."""
import math
import sys

FPS = 24


def moves(m, upto=None):
    """the seconds at which the lamp, an object or a shadow is somewhere else than one frame before"""
    out, last = [], None
    for n in range(int((upto or m.END) * FPS)):
        t = n / FPS
        i = max(k for k in range(len(m.SC)) if t >= m.CUT[k] - 1e-6)
        S = m.SC[i]
        now = (i, round(float(m.lx(t)), 2), repr(S.pose(t)), repr(S.state(t)))
        if last is not None and now != last:
            out.append(t)
        last = now
    return out


def check(m):
    R = []
    add = lambda ok, name, why: R.append((ok, name, why))
    M = moves(m)
    first = M[0] if M else math.inf
    add(first <= .25, 'first movement', f'second {first:.2f}, at the latest .25. A still picture gets swiped away')
    L = [float(m.lx(n / FPS)) for n in range(int(.8 * FPS))]
    add(max(L) - min(L) >= .5, 'lamp at the start', f'moves {max(L) - min(L):.1f} in the first .8 seconds, at least .5. The video starts in the middle of a swing')
    tw = getattr(m, 'TWIST', None)
    add(tw is not None and m.E[tw] <= 6.5, 'twist', f'line {tw} ends at second {m.E[tw]:.1f}, at the latest 6.5' if tw is not None else 'write TWIST=1 in the story file: the number of the line where the lie falls')
    gap = [b - a for a, b in zip(m.E, m.V[1:])]
    worst = max(gap[:-1], default=0)
    k = gap.index(worst) if worst else 0
    add(worst <= 1.3 and gap[-1] <= 2., 'silence', f'longest {worst:.1f} s after line {k}, at most 1.3. Before the last line {gap[-1]:.1f}, at most 2')
    talk = 100 * sum(b - a for a, b in zip(m.V, m.E)) / (m.E[-1] - m.V[0])
    add(talk >= 75, 'she talks', f'{talk:.0f}% of the time between her first and last word, at least 75. Episodes 2 to 8 had 61 to 72')
    edge = [0.] + M + [m.END]
    still, at = max((b - a, a) for a, b in zip(edge, edge[1:]))
    add(still <= 3., 'longest still', f'{still:.1f} s from second {at:.1f}, at most 3')
    off = []
    for i, S in enumerate(m.SC):
        t = math.tan(math.radians((S.view[2] if isinstance(getattr(S, 'view', None), tuple) else 27.) / 2)) * 9 / 16
        c = getattr(S, 'cam', None)
        off += [f'scene {i + 1}, {w}: sideways {abs(c[1][k]):.2f}, at most {c[0][k] * t:.2f}' for k, w in enumerate(('start', 'end')) if c and abs(c[1][k]) > c[0][k] * t + .005]
    add(not off, 'edges', 'the camera slides past the edge of the picture and smears it. ' + '; '.join(off) if off else 'the camera stays inside the picture')
    n = sum(hasattr(S, 'view') for S in m.SC)
    add(True if 1 <= n <= 2 else None if n == 0 else False, 'close-ups', f'{n} scenes with a view of their own. One or two')
    return R


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    import project
    project.enter()
    R = check(project.story(argv[0]))
    for ok, name, why in R:
        print(f"{'PASS' if ok else 'LOOK' if ok is None else 'FAIL'}  {name:20s}{why}")
    return 1 if any(ok is False for ok, _, _ in R) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
