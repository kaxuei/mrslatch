"""Every moment of a film can be set up: goes through all pictures without drawing any. Run it before filming, a film that stops halfway costs half an hour.
python tests/test_moments.py [film ...]      without a name: every film in episodes/"""
import glob
import importlib.util
import math
import os
import subprocess
import sys
import time
import traceback

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import spare


def walk(name, part, of):
    import pace
    import pixel
    film = __import__(name)
    clock, bad, n = getattr(film, 'PACE', None), {}, 0
    for place in dict.fromkeys(q[2] for q in film.SHOTS):
        shots = [q for q in film.SHOTS if q[2] is place]
        mine = [(q, i) for q in shots for i in range(math.ceil(q[0] * 24 - 1e-4), math.ceil(q[1] * 24 - 1e-4))]
        mine = mine[len(mine) * part // of:len(mine) * (part + 1) // of]     # neighbours together, like in a real film
        pixel.STAMP.clear()
        pace.NOW[0] = None
        room = place(90, 160, 1)
        for (a, _, _, what), i in mine:
            t = i / 24
            pace.NOW[0], room.burst, room.bent = t, 0., []
            u = clock.picture(t) - clock.picture(a) if clock else t - a
            n += 1
            try:
                getattr(room, what)(u)
            except Exception:
                bad.setdefault(what, []).append((round(u, 3), traceback.format_exc().strip().splitlines()))
    for what, q in bad.items():
        print(f'BAD  {name} {what}: {len(q)} pictures, the first at {q[0][0]} s')
        print('     ' + '\n     '.join(q[0][1][-6:]))
    print(f'ok   {name}: {n} moments, part {part + 1} of {of}' if not bad else f'     {name}: {sum(map(len, bad.values()))} of {n} moments stop the film')
    return bool(bad)


if __name__ == '__main__':
    if len(sys.argv) > 3 and sys.argv[2] == '--part':
        sys.exit(walk(sys.argv[1], *map(int, sys.argv[3].split('/'))))
    T, films = time.time(), sys.argv[1:] or sorted(os.path.basename(f)[:-3] for f in glob.glob(f'{HERE}/episodes/*.py') if '\nSHOTS = ' in open(f, encoding='utf-8').read())
    k, wrong = spare.programs(min(4, os.cpu_count() or 1)), 0
    for f in films:
        start = lambda i: subprocess.Popen([sys.executable, __file__, f, '--part', f'{i}/{k}'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
        run = [start(i) for i in range(k)]
        done = [(p, p.communicate()[0]) for p in run]
        for i, (p, out) in enumerate(done):
            if p.returncode not in (0, 1):                                   # the computer ran out of memory: once more, alone
                print(f'part {i + 1} was stopped, no memory left. Again, alone:', flush=True)
                p = start(i)
                out = p.communicate()[0]
            wrong |= p.returncode != 0
            print('\n'.join(q for q in out.splitlines() if q.startswith(('BAD', 'ok', '     ')) or p.returncode and 'Error: ' in q) or f'BAD  {f} part {i + 1} ended with {p.returncode} and said nothing')
    print(f'{time.time() - T:.0f} s')
    sys.exit(bool(wrong))
