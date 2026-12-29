"""What MAKE.bat opens. Everything it does can also be typed: README.md."""
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
OLD = 'vending'                                                # a test from before the pixel films
FILMS = [n for n in sorted(os.path.basename(f)[:-3] for f in glob.glob('episodes/*.py')) if n != OLD]
WORK = [('Look: 24 moments of the film on one picture', lambda f: ['look.py', f, f'out/{f}_look.png', '0', 'end', '24']),
        ('Small moving version, quick and rough', lambda f: ['film.py', f, 'preview']),
        ('Small moving version, sharp (the one to say yes or no to)', lambda f: ['film.py', f, 'sharp']),
        ('Full size, ready to post', lambda f: ['film.py', f, 'best']),
        ('People: everybody in all their poses on one picture', lambda f: ['people.py', f, f'out/{f}_people.png']),
        ('Sound: make it again after a change', lambda f: ['soundtrack.py', f'episodes/{f}.py']),
        ('Test this film: does every moment work?', lambda f: ['tests/test_moments.py', f]),
        ('Test everything', lambda f: ['tests/run_all.py']),
        ('Measure this computer again and pick the fastest way', lambda f: ['tune.py'])]


def ask(title, rows):
    print(f'\n {title}')
    for i, r in enumerate(rows, 1):
        print(f'   {i}  {r}')
    while True:
        q = input(' Number (Enter = leave): ').strip()
        if not q:
            sys.exit()
        if q.isdigit() and 1 <= int(q) <= len(rows):
            return int(q) - 1


def main():
    os.makedirs('out', exist_ok=True)
    name = FILMS[ask('Which film?', FILMS)]
    while True:
        i = ask(f'{name}: what now?', [w for w, _ in WORK])
        cmd = WORK[i][1]
        bad = subprocess.run([sys.executable, *cmd(name)], env={**os.environ, 'PYTHONUTF8': '1'}).returncode
        print('\n Something went wrong. Copy the lines above, or take a picture of this window, and send it to whoever helps you.' if bad else f'\n Done. Pictures and videos are in {os.path.join(HERE, "out")}')
        if not bad and i < 5 and os.name == 'nt':                 # there is something new to look at
            os.startfile('out')


if __name__ == '__main__':
    main()
