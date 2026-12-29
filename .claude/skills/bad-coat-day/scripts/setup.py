"""Get a fresh computer ready for the film engine.
python3 setup.py [folder of the repository]
Makes engine/v with Blender and the other programs (about 1.6 GB), looks for Real SFX, runs the quick tests, and prints what to type. Safe to run again."""
import glob
import os
import shutil
import subprocess
import sys

here = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
while not os.path.exists(f'{here}/engine/film.py'):
    if here == os.path.dirname(here):
        sys.exit('No engine/film.py found. Run this inside the mrslatch repository, or give its folder.')
    here = os.path.dirname(here)
E = f'{here}/engine'
B = f'{E}/v/bin/python'


def works():
    return os.path.exists(B) and subprocess.run([B, '-c', 'import bpy, numba, cv2, soundfile, imageio_ffmpeg, PIL'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


if not works():
    uv, py = shutil.which('uv'), shutil.which('python3.13')
    if not uv and not py:
        sys.exit('Blender needs Python 3.13. Install uv (python3 -m pip install uv) and run this again.')
    if not os.path.exists(B):
        subprocess.run([uv, 'venv', '--python', '3.13', f'{E}/v'] if uv else [py, '-m', 'venv', f'{E}/v'], check=True)
    pip = [uv, 'pip', 'install', '--python', B] if uv else [B, '-m', 'pip', 'install', '-q']
    subprocess.run(pip + ['-r', f'{E}/requirements.txt'], check=True)
    if not works():
        sys.exit('The programs are installed, but Blender does not start. On Linux it needs: apt-get install -y libxrender1 libxi6 libxkbcommon0 libsm6 libgl1')
bad = [t for t in ('test_pixel', 'test_engine', 'test_body', 'test_sound') if subprocess.run([B, f'tests/{t}.py'], cwd=E, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode]
print('quick tests:', 'BAD: ' + ', '.join(bad) if bad else 'all good')
real = [d for d in glob.glob(os.path.expanduser('~/.claude/**/bundled/real-sfx'), recursive=True) if os.path.exists(f'{d}/scripts/mix.py')]
print(f'\ncd {E}\nB={B}')
print(f'export REAL_SFX={real[0]}' if real else '# Real SFX is not here. It comes with the motion-master skill. Films keep their finished sound in sfx/, so only new sound needs it.')
sys.exit(bool(bad))
