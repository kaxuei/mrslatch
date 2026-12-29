"""What sitting 2 needs (the look): one finished full-size picture per moment, and the first five seconds moving with sound.
python3 stop4.py ep8 "The house" 4.6,15.4,32.0,39.0,57.4,67.3
Pictures go to out/s4_ep8/, the film to "out/The house - first 5 seconds.mp4". Run the sound file first."""
import os
import subprocess
import sys
import time

import project

project.enter()
if len(sys.argv) != 4:
    sys.exit(__doc__)
name, title, times = sys.argv[1].removesuffix('.py'), sys.argv[2], sys.argv[3]
tag = project.tag_of(name)
if not os.path.exists(f'out/{tag}.wav'):
    sys.exit(f'No sound yet: python3 {name}mix.py')
B = os.environ['BUFDIR'] = f'/dev/shm/s4_{tag}'
os.makedirs(B, exist_ok=True)
project.drop_stale(B, tag)
m = project.story(name)
if __name__ == '__main__':
    t0 = time.time()
    say = lambda *a: print(*a, round(time.time() - t0), 's', flush=True)
    R = m.Reel(vars(m), tag, light=m.LIGHT, cam=m.MID, you=m.you)
    away = lambda N: [os.remove(f + e) for f in (R.buf(1080, p) for p in N) for e in ('', '.tex', '.cards') if f.startswith('/dev/shm/') and os.path.exists(f + e)]
    N = R.need(1080, list(range(120)))
    say('drawings for five seconds', len(N))
    R.render(1080, N, (25, 16), 4)
    R.film(1080, 0, 120, f'out/_{tag}_first.mp4', k=3, crf=14)
    film = f'out/{title} - first 5 seconds.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'out/_{tag}_first.mp4', '-i', f'out/{tag}.wav', '-t', '5', '-c:v', 'libx264', '-crf', '17',
                    '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', film], check=True)
    away(N)
    say(film)
    D = f'out/s4_{name}'
    os.makedirs(D, exist_ok=True)
    ns = [int(float(t) * 24) for t in times.split(',')]
    for i in range(0, len(ns), 4):
        M = R.need(1080, ns[i:i + 4])
        R.shots(1080, ns[i:i + 4], (25, 16), D + '/%04d.png')
        away(M)
        say(*[f'{D}/{n:04d}.png' for n in ns[i:i + 4]])
