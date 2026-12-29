"""Look at a film before it is filmed.
python look.py driving_test sheet.png chase:.5 zebra:2.1 ...       moments of the film on one sheet: shot:second, or a second of the film
python look.py driving_test sheet.png 0 end 24                     24 moments spread over the whole film
Options: --size 432x768   --cols 6   --rounds 2
Several programs share the work, as many as fit. 8 moments at 432x768 take about 45 seconds on 4 cores. After a change to a pose the people are drawn again first, about 2 minutes: run tests/test_moments.py before this, it does that too."""
import importlib.util
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import spare


def load(path):
    spec = importlib.util.spec_from_file_location('film', path)
    f = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(f)
    return f


def sheet(path, out, moments, size, cols, rounds):
    import cv2
    import numpy as np
    film = load(path)
    at = {}
    for a, _, _, what in film.SHOTS:
        at.setdefault(what, a)
    if len(moments) == 3 and moments[1] == 'end':
        a, b, n = float(moments[0]), film.SHOTS[-1][1], int(moments[2])
        moments = [str(a + (b - a) * (i + .5) / n) for i in range(n)]
    clock = getattr(film, 'PACE', None)
    second = lambda m: float(m) if ':' not in m else clock.film(clock.picture(at[m.split(':')[0]]) + float(m.split(':')[1])) if clock else at[m.split(':')[0]] + float(m.split(':')[1])
    t = [f'{second(m):.2f}' for m in moments]
    w, h = size.split('x')
    with tempfile.TemporaryDirectory() as d:
        cores = os.cpu_count() or 4
        run, n = [], spare.programs(min(8, cores, len(t)))
        turn = sorted(t, key=float)                            # neighbours together: then each program builds one or two places, not all of them
        for i in range(n):
            with open(f'{d}/{i}.log', 'w') as log:
                run.append((subprocess.Popen([sys.executable, f'{HERE}/stage.py', path, f'{d}/p.png', w, h, rounds, *turn[len(t) * i // n:len(t) * (i + 1) // n]], stdout=log, stderr=subprocess.STDOUT, env=dict(os.environ, THREADS=str(-(-cores // n)), PYTHONUTF8='1')), f'{d}/{i}.log'))
        for p, log in run:
            if p.wait():
                with open(log, encoding='utf-8', errors='replace') as f:
                    print('\n'.join(q for q in f.read().splitlines() if 'HIP' not in q and 'CUEW' not in q and 'use_nodes' not in q and 'render  ' not in q)[-1500:])
        have = [f'{d}/p_{float(q):05.2f}.png' for q in t]
        q = [cv2.imread(f) for f in have if os.path.exists(f)]
        print(len(q), 'pictures of', len(t))
        if not q:
            return True
        q += [np.zeros_like(q[0])] * (-len(q) % cols)
        cv2.imwrite(out, np.vstack([np.hstack(q[i:i + cols]) for i in range(0, len(q), cols)]))
        return len(have) != sum(map(os.path.exists, have))


if __name__ == '__main__':
    a, o = [], dict(size='432x768', cols='6', rounds='2')
    q = iter(sys.argv[1:])
    for x in q:
        if x.startswith('--') and x[2:] in o:
            o[x[2:]] = next(q)
        else:
            a.append(x)
    if len(a) < 2:
        sys.exit(__doc__)
    film = a[0] if a[0].endswith('.py') else f'{HERE}/episodes/{a[0]}.py'
    if not os.path.exists(film):
        sys.exit(f'No such film: {film}')
    sys.exit(sheet(film, os.path.abspath(a[1]), a[2:], o['size'], int(o['cols']), o['rounds']))
