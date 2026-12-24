"""Get a fresh computer ready: checks the tools, installs the fonts, builds the programs, paints the printed things.
python3 setup.py          do it all (safe to run again: it skips what is done)
python3 setup.py check    only look, change nothing"""
import glob
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import time

import project

only_look = 'check' in sys.argv
P = project.enter()
print('project:', P)
bad = []

for tool, hint in (('g++', 'apt-get install -y g++'), ('ffmpeg', 'apt-get install -y ffmpeg'), ('fc-match', 'apt-get install -y fontconfig')):
    if not shutil.which(tool):
        bad.append(f'{tool} is missing: {hint}')
for mod, pkg in (('numpy', 'numpy'), ('scipy', 'scipy'), ('cv2', 'opencv-python-headless'), ('PIL', 'Pillow')):
    if not importlib.util.find_spec(mod):
        if only_look:
            bad.append(f'Python package {pkg} is missing')
        elif subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', pkg]).returncode:
            bad.append(f'could not install {pkg}: python3 -m pip install {pkg}')

# a missing font is silent: the painters get another one and the lettering comes out wrong
if shutil.which('fc-match'):
    home = os.path.expanduser('~/.local/share/fonts')
    new = [f for f in glob.glob('fonts/*.otf') if not os.path.exists(os.path.join(home, os.path.basename(f)))]
    if new and not only_look:
        os.makedirs(home, exist_ok=True)
        for f in new:
            shutil.copy(f, home)
        subprocess.run(['fc-cache', '-f'], check=False)
    want = set()
    for f in glob.glob('*.py'):
        want |= set(re.findall(r"'((?:TeX Gyre|Latin Modern)[A-Za-z ]*)'", open(f).read()))
    for fam in sorted(want):
        got = subprocess.run(['fc-match', '-f', '%{family}', fam], capture_output=True, text=True).stdout
        if fam.split()[-1] not in got:
            must = fam == 'TeX Gyre Adventor'
            line = f'font {fam} is not here, {got.split(",")[0]} would be used in its place'
            bad.append(line + ' (her words need it)') if must else print('note:', line)

if bad:
    print('\n'.join('MISSING ' + b for b in bad))
    sys.exit(1)

if not only_look:
    t = time.time()
    if not os.path.exists('draw') and not os.path.exists('rt') or max(map(os.path.getmtime, ('draw.cpp', 'finish.cpp', 'rt.cpp'))) > os.path.getmtime('draw' if os.path.exists('draw') else 'rt'):
        subprocess.run(['sh', 'build.sh'], check=True, stdout=subprocess.DEVNULL)
        print('programs built', round(time.time() - t), 's')
    os.makedirs('buf', exist_ok=True)
    os.makedirs('out', exist_ok=True)
    mark = lambda f: f'buf/.painted_{f[:-3]}'
    todo = lambda F: [f for f in F if not os.path.exists(mark(f)) or os.path.getmtime(mark(f)) < os.path.getmtime(f)]

    def paint(F, at_once=4):
        """these don't need each other, so several can work at the same time"""
        F, run = todo(F), []
        while F or run:
            while F and len(run) < min(at_once, os.cpu_count() or 1):
                f = F.pop(0)
                run.append((f, time.time(), subprocess.Popen([sys.executable, f], stdout=subprocess.DEVNULL, stderr=open(mark(f) + '.log', 'w'),
                                                             env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))))
            for r in run[:]:
                f, t, p = r
                if p.poll() is None:
                    continue
                run.remove(r)
                if p.returncode:
                    [q.kill() for _, _, q in run]
                    sys.exit(f'FAILED {f}\n' + open(mark(f) + '.log').read()[-500:])
                os.remove(mark(f) + '.log')
                open(mark(f), 'w').close()
                print('painted', f, round(time.time() - t), 's', flush=True)
            time.sleep(.1)

    paint(['surf6.py', 'props6.py'])                          # the wall, the table and the fairy come first: prints6 uses the fairy
    paint(sorted(set(glob.glob('props*.py')) - {'props6.py'}) + ['prints6.py'])

fast = os.path.exists('draw')
g = [l for l in open('/proc/meminfo') if l.startswith('MemAvailable')][0].split()[1]
print('ready.', 'fast program' if fast else 'slow program (no AVX-512 here, so drawing takes 4 to 10 times longer)',
      '| cores', os.cpu_count(), '| free memory', round(int(g) / 2**20, 1), 'GB')
