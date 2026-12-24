"""The whole film: draw, film, lay in the sound, export, run both checks, and save 40 frames to look at.
python3 full.py ep8 "Episode 8 - The house"          full size, about 20 to 30 minutes. It picks up where it stopped
W=432 python3 full.py ep8 "draft"                    small and fast, to look at the movement (about 5 to 10 minutes)"""
import glob
import os
import subprocess
import sys
import time

import project

here = os.path.dirname(os.path.abspath(__file__))
project.enter()
if len(sys.argv) != 3:
    sys.exit(__doc__)
name, title = sys.argv[1].removesuffix('.py'), sys.argv[2]
tag, w = project.tag_of(name), os.environ.get('W', '1080')
if not os.path.exists(f'out/{tag}.wav'):
    sys.exit(f'No sound yet: python3 {name}mix.py')
newest = max(os.path.getmtime(f) for f in (name + '.py', 'draw'))
old = [f for f in glob.glob(f'out/{tag}c[0-9][0-9]_{w}.mp4') if os.path.getmtime(f) < newest]
if old:
    sys.exit(f'{len(old)} pieces of film are older than {name}.py or draw. Delete them if the story changed, then start again:\n' + ' '.join(sorted(old)))
B = f'/dev/shm/{tag}'
os.makedirs(B, exist_ok=True)
project.drop_stale(B, tag)
t0 = time.time()
subprocess.run([sys.executable, 'film_full.py', name, tag, B, 'go'], check=True)
parts = [os.path.basename(f)[len(tag):-4] for f in sorted(glob.glob(f'out/{tag}c[0-9][0-9]_{w}.mp4'))]
subprocess.run([sys.executable, 'fin.py', tag, title, *parts], check=True)
film = f'out/{title}.mp4'
ok = subprocess.run([sys.executable, 'quality.py', film]).returncode
subprocess.run([sys.executable, 'chk.py', film, name], check=True)
subprocess.run([sys.executable, os.path.join(here, 'frames.py'), film, f'out/_{tag}_40.png'], check=True)
print('minutes', round((time.time() - t0) / 60, 1), '| quality', 'has a FAIL line, read it above' if ok else 'passes')
