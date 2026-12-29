"""All tests, side by side: python tests/run_all.py          about four minutes with the films
python tests/run_all.py quick                                     without walking through every film: about one minute
Nothing is filmed. Ends with ALL GOOD or with the names of what is wrong."""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import spare

QUICK = ['test_pixel', 'test_body', 'test_sound', 'test_crew', 'test_spare', 'test_port']
NOISE = 'render  ', 'HIP', 'CUEW', 'use_nodes', 'color_management'


def one(name):
    T = time.time()
    p = subprocess.run([sys.executable, f'{HERE}/tests/{name}.py'], cwd=HERE, capture_output=True, text=True, encoding='utf-8', errors='replace', env={**os.environ, 'PYTHONUTF8': '1'})
    say = [r for r in (p.stdout + p.stderr).splitlines() if not any(n in r for n in NOISE)]
    print(f'{"ok  " if not p.returncode else "BAD "} {name}  {time.time() - T:.0f} s', flush=True)
    if p.returncode:
        print('     ' + '\n     '.join([r for r in say if 'BAD' in r or 'rror' in r or 'FAIL' in r][:20] or say[-15:]), flush=True)
    return p.returncode and name


if __name__ == '__main__':
    with ThreadPoolExecutor(spare.programs(3, 1.5)) as pool:   # they are small
        bad = [q for q in pool.map(one, QUICK) if q]
    if 'quick' not in sys.argv[1:]:                            # these two take all the memory there is
        bad += [q for q in map(one, ['test_films', 'test_moments']) if q]
    print('ALL GOOD' if not bad else 'WRONG: ' + ', '.join(bad))
    sys.exit(bool(bad))
