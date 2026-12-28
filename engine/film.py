"""One command for the pixel films: python film.py already_home preview | sharp | full | final
preview: small and quick, every second picture, to judge the movement (360 x 640)
sharp:   every picture at 648 x 1152, made larger at the end; the quick one for a computer without a graphics card
full:    every picture at full size (1080 x 1920) with few rounds of light; crisper, takes about twice as long as sharp
final:   full size with many rounds of light; this one wants a graphics card
It picks up where it stopped. Pictures are in out/<name>_<kind>/, the video next to them."""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = {'preview': (360, 640, 6, 2), 'sharp': (648, 1152, 6, 1), 'full': (1080, 1920, 4, 1), 'final': (1080, 1920, 20, 1)}      # width, height, rounds of light, every how many pictures


def main(name, kind='preview', workers=2):
    name = os.path.basename(name).removesuffix('.py')
    w, h, spp, every = KIND[kind]
    film, folder = f'{HERE}/episodes/{name}.py', f'{HERE}/out/{name}_{kind}'
    if not os.path.exists(film):
        sys.exit('No such film. There are: ' + ', '.join(sorted(f[:-3] for f in os.listdir(f'{HERE}/episodes') if f.endswith('.py'))))
    os.makedirs(folder, exist_ok=True)
    os.environ.setdefault('THREADS', str(-(-(os.cpu_count() or 4) // workers)))
    T = time.time()
    run = [subprocess.Popen([sys.executable, f'{HERE}/stage.py', film, f'{folder}/%04d.png', str(w), str(h), str(spp), '0', 'end', str(i), str(workers), str(every)], stdout=subprocess.DEVNULL) for i in range(workers)]
    if any([p.wait() for p in run]):
        sys.exit('The filming stopped. Run the same command again and it goes on from there.')
    print(f'filmed in {(time.time() - T) / 60:.0f} minutes')
    os.environ.setdefault('CRF', '23' if kind == 'preview' else '17')
    subprocess.run([sys.executable, f'{HERE}/finish.py', film, folder, f'{HERE}/out/{name}_{kind}.mp4'], check=True)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:3], *map(int, sys.argv[3:4]))
