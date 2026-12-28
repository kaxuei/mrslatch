"""One command for the pixel films: python film.py already_home preview | sharp | full | final
preview: small and quick, to judge the movement (360 x 640)
sharp:   648 x 1152, made larger at the end
full:    full size (1080 x 1920) with few rounds of light, helped by the picture before; this is the one to post from a computer without a graphics card
final:   full size with many rounds of light; this one wants a graphics card
A picture is only drawn when somebody moves. The others are worked out from the one before (between.py). It picks up where it stopped. Pictures are in out/<name>_<kind>/, the video next to them."""
import glob
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = {'preview': (360, 640, 6), 'sharp': (648, 1152, 6), 'full': (1080, 1920, 2), 'final': (1080, 1920, 20)}      # width, height, rounds of light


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
    run = [subprocess.Popen([sys.executable, f'{HERE}/stage.py', film, f'{folder}/%04d.png', str(w), str(h), str(spp), '0', 'end'], stdout=open(f'{folder}/film.log', 'a')) for _ in range(workers)]
    if any([p.wait() for p in run]):
        sys.exit('The filming stopped. Run the same command again and it goes on from there.')
    free()
    print(f'filmed in {(time.time() - T) / 60:.0f} minutes')
    os.environ.setdefault('CRF', '23' if kind == 'preview' else '17')
    subprocess.run([sys.executable, f'{HERE}/finish.py', film, folder, f'{HERE}/out/{name}_{kind}.mp4'], check=True)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:3], *map(int, sys.argv[3:4]))
