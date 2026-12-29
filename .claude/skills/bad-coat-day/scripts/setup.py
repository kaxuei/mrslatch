"""Get a fresh computer ready for the film engine.
python3 setup.py [folder of the repository]
Makes engine/v with Blender and the other programs (about 1.6 GB), runs the quick tests, finds the fastest way to film here, and prints what to type. Safe to run again."""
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
B = f'{E}/v/Scripts/python.exe' if os.name == 'nt' else f'{E}/v/bin/python'
os.environ['PYTHONUTF8'] = '1'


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
bad = subprocess.run([B, 'tests/run_all.py', 'quick'], cwd=E).returncode
if not bad and not os.path.exists(f'{E}/work/computer.json'):
    subprocess.run([B, 'tune.py'], cwd=E)
print(f'\ncd {E}\nB={B}')
sys.exit(bool(bad))
