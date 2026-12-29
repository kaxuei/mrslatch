"""One command for the pixel films: python film.py already_home preview | sharp | full | final | best
preview: small and quick, to judge the movement (360 x 640)
sharp:   648 x 1152, made larger at the end
full:    full size (1080 x 1920) with few rounds of light; this is the one to post from a computer without a graphics card
final:   full size with many rounds of light; this one wants a graphics card
best:    final if tune.py found out that the graphics card is faster here, otherwise full
Every picture is painted anew (surface.py). The light is drawn at a third of the size, and only when somebody moves (light.py). It picks up where it stopped. Pictures are in out/<name>_<kind>/, the video next to them.
How many programs work together is chosen for this computer (spare.plan). A number at the end chooses it by hand: python film.py already_home full 3"""
import glob
import os
import subprocess
import sys
import time

import spare

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = {'preview': (360, 640, 6), 'sharp': (648, 1152, 6), 'full': (1080, 1920, 2), 'final': (1080, 1920, 20)}      # width, height, rounds of light
OTHER, WRONG = 7, 1                                            # what stage.py answers when only pictures of another place are left, and when the film has a mistake
TRIES = 6                                                      # so often the last program may be lost before we stop


def crew(start, workers, folder):
    """Keeps the programs going. Each one films one place and then makes room for a fresh one, because a place takes 2 to 3 GB. If the computer kills one (no memory left), the others get its pictures.
    True when everything is filmed, False when a film has a mistake in it."""
    run, good, lost, tries = [start() for _ in range(workers)], True, False, 0
    while run:
        time.sleep(.2)
        for p in [q for q in run if q.poll() is not None]:
            run.remove(p)
            if p.returncode == 0:
                continue
            if p.returncode != WRONG:
                for q in glob.glob(f'{folder}/*.taken'):           # what it was working on is free again
                    with open(q) as f:
                        his = str(p.pid) in f.read().split()
                    if his:
                        os.remove(q)
            if p.returncode == OTHER:
                run.append(start())
            elif p.returncode == WRONG:
                good = False
            else:                                                  # killed: below 0 on Linux, any other number on Windows
                lost = True
                print(f'One program ran out of memory or was stopped (number {p.returncode}). {len(run)} go on.', flush=True)
        if lost and not run:                                      # was something left over?
            tries += 1
            if tries > TRIES:
                return False
            lost = run.append(start())
    return good


def awake():
    """Windows must not fall asleep in the middle of a film."""
    if os.name == 'nt':
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)


def main(name, kind='preview', workers=None):
    name = os.path.basename(name).removesuffix('.py')
    film = f'{HERE}/episodes/{name}.py'
    if not os.path.exists(film):
        sys.exit('No such film. There are: ' + ', '.join(sorted(f[:-3] for f in os.listdir(f'{HERE}/episodes') if f.endswith('.py'))))
    workers, threads, card = spare.plan(workers)
    if kind == 'best':
        kind = 'final' if card else 'full'
    if kind not in KIND:
        sys.exit(__doc__)
    w, h, spp = KIND[kind]
    folder = f'{HERE}/out/{name}_{kind}'
    os.makedirs(folder, exist_ok=True)
    if not os.path.exists(f'{HERE}/sfx/{name}.ogg'):              # first: a film without sound would stop at the very end
        subprocess.run([sys.executable, f'{HERE}/soundtrack.py', film], check=True)
    os.environ.setdefault('THREADS', str(threads))
    os.environ['PYTHONUTF8'] = '1'
    if card is False:
        os.environ.setdefault('CPU', '1')
    free = lambda: [os.remove(q) for q in glob.glob(f'{folder}/*.taken')]                  # who works on which piece
    free()
    awake()
    print(f'{name} {kind}: {workers} programs with {os.environ["THREADS"]} threads each. Pictures in {folder}', flush=True)
    T, quiet = time.time(), getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0)          # the computer stays usable while it films
    with open(f'{folder}/film.log', 'a', encoding='utf-8') as log:
        start = lambda: subprocess.Popen([sys.executable, f'{HERE}/stage.py', film, f'{folder}/%04d.png', str(w), str(h), str(spp), '0', 'end'], stdout=log, stderr=log, creationflags=quiet)
        good = crew(start, workers, folder)
    if not good:
        with open(f'{folder}/film.log', encoding='utf-8', errors='replace') as log:
            print(''.join(q for q in log.readlines()[-40:] if 'render  ' not in q and 'HIP' not in q)[-2500:])
        sys.exit('The filming stopped. Run the same command again and it goes on from there.')
    free()
    print(f'filmed in {(time.time() - T) / 60:.0f} minutes')
    os.environ.setdefault('CRF', '23' if kind == 'preview' else '17')
    subprocess.run([sys.executable, f'{HERE}/finish.py', film, folder, f'{HERE}/out/{name}_{kind}.mp4'], check=True)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:3], *map(int, sys.argv[3:4]))
