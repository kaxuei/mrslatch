"""One command for the pixel films: python film.py already_home preview | sharp | full | final
preview: small and quick, to judge the movement (360 x 640)
sharp:   648 x 1152, made larger at the end
full:    full size (1080 x 1920) with few rounds of light; this is the one to post from a computer without a graphics card
final:   full size with many rounds of light; this one wants a graphics card
Every picture is painted anew (surface.py). The light is drawn at a third of the size, and only when somebody moves (light.py). It picks up where it stopped. Pictures are in out/<name>_<kind>/, the video next to them."""
import glob
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = {'preview': (360, 640, 6), 'sharp': (648, 1152, 6), 'full': (1080, 1920, 2), 'final': (1080, 1920, 20)}      # width, height, rounds of light


OTHER = 7                                                      # what stage.py answers when only pictures of another place are left


def crew(start, workers, folder):
    """Keeps the programs going. Each one films one place and then makes room for a fresh one, because a place takes 2 to 3 GB. If the computer kills one (no memory left), the others get its pictures.
    True when everything is filmed, False when a film has a mistake in it."""
    run, good, lost = [start() for _ in range(workers)], True, False
    while run:
        time.sleep(.2)
        for p in [q for q in run if q.poll() is not None]:
            run.remove(p)
            if p.returncode == 0:
                continue
            for q in glob.glob(f'{folder}/*.taken'):               # what it was working on is free again
                if open(q).read() == str(p.pid) and p.returncode != 1:
                    os.remove(q)
            if p.returncode == OTHER:
                run.append(start())
            elif p.returncode < 0:
                lost = True
                print(f'One program ran out of memory. {len(run)} go on.', flush=True)
            else:
                good = False
        if lost and not run:                                      # was something left over?
            lost = run.append(start())
    return good


def main(name, kind='preview', workers=2):
    name = os.path.basename(name).removesuffix('.py')
    w, h, spp = KIND[kind]
    film, folder = f'{HERE}/episodes/{name}.py', f'{HERE}/out/{name}_{kind}'
    if not os.path.exists(film):
        sys.exit('No such film. There are: ' + ', '.join(sorted(f[:-3] for f in os.listdir(f'{HERE}/episodes') if f.endswith('.py'))))
    os.makedirs(folder, exist_ok=True)
    os.environ.setdefault('THREADS', str(-(-(os.cpu_count() or 4) // workers)))
    free = lambda: [os.remove(q) for q in glob.glob(f'{folder}/*.taken')]                  # who works on which piece
    free()
    T = time.time()
    start = lambda: subprocess.Popen([sys.executable, f'{HERE}/stage.py', film, f'{folder}/%04d.png', str(w), str(h), str(spp), '0', 'end'], stdout=open(f'{folder}/film.log', 'a'))
    if not crew(start, workers, folder):
        sys.exit('The filming stopped. Run the same command again and it goes on from there.')
    free()
    print(f'filmed in {(time.time() - T) / 60:.0f} minutes')
    os.environ.setdefault('CRF', '23' if kind == 'preview' else '17')
    subprocess.run([sys.executable, f'{HERE}/finish.py', film, folder, f'{HERE}/out/{name}_{kind}.mp4'], check=True)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:3], *map(int, sys.argv[3:4]))
