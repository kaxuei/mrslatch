"""The programs that film together: one place each, and nobody's pictures get lost when one of them is killed. Takes 5 seconds, draws nothing."""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import film

FAKE = '''
import os, sys, time, signal
sys.path.insert(0, engine_here)
import spare
d, mode = sys.argv[1:3]
jobs = [("A", 0), ("A", 1), ("B", 2), ("B", 3), ("A", 4)]
place = None
while True:
    left = [j for j in jobs if not os.path.exists(f"{d}/{j[1]:04d}.png") and not os.path.exists(f"{d}/{j[1]:04d}.taken")]
    left.sort(key=lambda j: place is None or j[0] != place)
    if not left:
        break
    p, i = left[0]
    if place and p != place:
        sys.exit(film_other)
    try:
        f = os.open(f"{d}/{i:04d}.taken", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        continue
    os.write(f, spare.who().encode()); os.close(f)
    place = p
    open(f"{d}/log", "a").write(f"{os.getpid()} {p}\\n")
    time.sleep(.1)
    if mode == "killed" and i == 1 and not os.path.exists(f"{d}/was"):
        open(f"{d}/was", "w"); os.kill(os.getpid(), getattr(signal, "SIGKILL", signal.SIGTERM))
    if mode == "wrong" and i == 2:
        raise SystemExit(1)
    open(f"{d}/{i:04d}.png", "w")
'''.replace('film_other', str(film.OTHER)).replace('engine_here', repr(HERE))
STARTER = 'import subprocess, sys; sys.exit(subprocess.run([sys.executable, "-c", *sys.argv[1:]]).returncode)'      # what v/Scripts/python.exe is on Windows


def crew(mode, n, first=()):
    d = tempfile.mkdtemp()
    ok = film.crew(lambda: subprocess.Popen([sys.executable, '-c', *first, FAKE, d, mode]), n, d)
    who = {}
    for q in open(f'{d}/log'):
        pid, place = q.split()
        who.setdefault(pid, set()).add(place)
    return ok, {f for f in os.listdir(d) if f.endswith('.png')}, who


def test_one_place_each():
    for n in (1, 3):
        ok, done, who = crew('fine', n)
        assert ok and len(done) == 5, done
        assert all(len(p) == 1 for p in who.values()), who


def test_killed_program_is_replaced():
    for n in (1, 3):
        ok, done, _ = crew('killed', n)
        assert ok and len(done) == 5, done


def test_killed_behind_a_starter():
    ok, done, _ = crew('killed', 2, [STARTER])
    assert ok and len(done) == 5, done


def test_a_mistake_in_the_film_is_told():
    ok, done, _ = crew('wrong', 2)
    assert not ok and '0002.png' not in done


if __name__ == '__main__':
    wrong = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'):
            try:
                f()
                print('ok  ', k)
            except AssertionError as e:
                wrong += 1
                print('BAD ', k, e)
    sys.exit(bool(wrong))
