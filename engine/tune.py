"""Finds the fastest way to film on this computer, once: python tune.py
It films the same small piece at full size in a few ways (processor or graphics card for the light, more or fewer programs), and keeps the winner in work/computer.json. film.py uses it from then on. Three to six minutes.
Run it again after you put a new part into the computer."""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

import spare

HERE = os.path.dirname(os.path.abspath(__file__))
FILM, AT = 'already_home', 9.                                  # a piece with people, rain and lamps
PIECE = 12                                                     # pictures for each program


def card():
    """The name of a graphics card that Blender can use, or None."""
    q = subprocess.run([sys.executable, '-c', 'import core; print("CARD", *core.pick_device())'], cwd=HERE, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    q = next((r for r in q.splitlines() if r.startswith('CARD')), 'CARD CPU')
    return None if q.startswith('CARD CPU') else q[5:]


def speed(programs, use_card, rounds, pictures=None):
    """Pictures a second, all programs together. Building the place does not count, a film does it only a few times."""
    cores = os.cpu_count() or 4
    env = {**os.environ, 'THREADS': str(-(-cores // programs)), 'CPU': '0' if use_card else '1', 'CHUNK': str(PIECE), 'PYTHONUTF8': '1'}
    d = f'{HERE}/work/tune'
    shutil.rmtree(d, ignore_errors=True)                       # our own folder
    n = pictures or PIECE * programs
    cmd = [sys.executable, f'{HERE}/stage.py', f'{HERE}/episodes/{FILM}.py', f'{d}/%04d.png', '1080', '1920', str(rounds), str(AT), str(AT + n / 24)]
    run = [subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace') for _ in range(programs)]
    out = [p.communicate()[0] for p in run]
    done = [re.findall(r'light drawn for \d+ of (\d+), (\d+) s', q) for q in out]
    if any(p.returncode for p in run) or len(glob.glob(f'{d}/*.png')) < n:
        print('   did not work:', ' | '.join(r for q in out for r in q.splitlines() if 'rror' in r)[-300:])
        return 0
    return sum(sum(int(a) for a, _ in q) / max(sum(int(b) for _, b in q), 1) for q in done)


def main():
    T, c, cores = time.time(), card(), os.cpu_count() or 4
    free, _ = spare.now()
    print(f'{cores} threads, {free:.0f} GB of memory free, graphics card: {c or "none that Blender can use"}', flush=True)
    most = spare.plan()[0]
    print('Getting ready (the first time takes a minute or two)', flush=True)
    speed(1, False, 2, 4)
    ways = [(n, False) for n in sorted({most, max(1, most - 1)}, reverse=True)] + ([(n, True) for n in sorted({most, max(1, most // 2)}, reverse=True)] if c else [])
    best = (0,)
    for n, g in ways:
        v = speed(n, g, 2)
        print(f'   {n} programs, light by the {"graphics card" if g else "processor"}: {v:.2f} pictures a second', flush=True)
        best = max(best, (v, n, g))
    if not best[0]:
        sys.exit('Nothing worked. Send the lines above to whoever helps you with the engine.')
    v, n, g = best
    os.makedirs(f'{HERE}/work', exist_ok=True)
    with open(spare.CHOICE, 'w', encoding='utf-8') as f:
        json.dump(dict(programs=n, card=g, cores=cores, name=c, pictures_a_second=round(v, 2)), f, indent=1)
    print(f'Best here: {n} programs, light by the {"graphics card" if g else "processor"}. A film of 50 seconds: about {50 * 24 / v / 60:.0f} minutes at full size, plus a few for building the places.')
    print(f'{time.time() - T:.0f} s')


if __name__ == '__main__':
    main()
