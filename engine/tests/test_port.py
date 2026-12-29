"""The parts that must be the same on every computer: Windows or Linux, one thread or many. Takes a few seconds, draws nothing big."""
import os
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import numpy as np


def test_many_threads_same_picture():
    import light
    import surface
    r = np.random.default_rng(1)
    d, b, k = r.normal(size=(90, 160, 3)).astype(np.float32), (.2 + r.random((90, 160))).astype(np.float32), r.integers(0, 4, (90, 160)).astype(np.int32)
    a, flat, t = r.random((90, 160, 3)).astype(np.float32), np.zeros(5, bool), r.random((9, 9, 9, 3)).astype(np.float32)
    was, out = surface.THREADS, []
    for n in (1, 5):
        surface.THREADS = n
        out.append((light.touch(d, b, k, flat, 200.), light.develop(a, t)))
    surface.THREADS = was
    assert all((x == y).all() for x, y in zip(*out))


def test_a_pose_is_read_only_when_needed():
    import cutouts
    read, real = [], cutouts.skin_of
    cutouts.skin_of = lambda key: read.append(key) or real_skin()
    try:
        p = cutouts.Poses({'a': 'x/a.npz', 'b': 'x/b.npz'})
        assert len(p) == 2 and 'b' in p and not read
        p['b']
        assert read == ['b'], read
        assert set({**p}) == {'a', 'b'}
    finally:
        cutouts.skin_of = real


def real_skin():
    from pixel import Skin
    s = Skin(8, 8)
    s.n = np.zeros((8, 8, 3))
    return s


def test_every_thing_of_the_films_comes_along():
    assert len([f for f in os.listdir(f'{HERE}/ready') if f.endswith('.npz')]) > 100


def test_many_read_while_one_saves():
    """Two programs that want the same small file in the same moment stopped a film on Windows."""
    from pixel import patient, settle
    with tempfile.TemporaryDirectory() as d:
        np.savez(f'{d}/x.npz', a=np.ones(9))
        code = f"""import sys; sys.path.insert(0, {HERE!r})
import numpy as np, shutil, os, time
from pixel import patient, settle
end = time.time() + 1.5
while time.time() < end:
    if {{!r}} == 'save':
        p = {d!r} + '/' + str(os.getpid()) + '.npz'; np.savez(p, a=np.ones(9)); settle(p, {d!r} + '/x.npz')
    else:
        with patient(np.load, {d!r} + '/x.npz') as q: assert q['a'].sum() == 9"""
        run = [subprocess.Popen([sys.executable, '-c', code.format(w)], stderr=subprocess.PIPE, text=True) for w in ('save', 'read', 'read')]
        said = [p.communicate()[1] for p in run]
        assert not any(p.returncode for p in run), [q[-300:] for q in said]


def test_a_file_that_somebody_holds():
    from pixel import settle
    with tempfile.TemporaryDirectory() as d:
        for n in 'ab':
            with open(f'{d}/{n}', 'w') as f:
                f.write(n)
        f = open(f'{d}/b')
        threading.Timer(.15, f.close).start()
        settle(f'{d}/a', f'{d}/b')
        with open(f'{d}/b') as f:
            assert f.read() == 'a'


def test_the_plan_fits_this_computer():
    import spare
    real, spare.now = spare.now, lambda: (16., [])             # as if nothing else were running
    try:
        n, threads, card = spare.plan(1)
    finally:
        spare.now = real
    assert n == 1 and threads == os.cpu_count() and card in (True, False, None)


def test_the_cleaner_is_found():
    import light
    a = np.ones((32, 32, 3), np.float32) * .5
    assert abs(light.clean(a, a, a).mean() - .5) < .05


def test_ffmpeg_and_the_mixer_start():
    import soundtrack
    env = soundtrack.tools()
    assert subprocess.run(['ffmpeg', '-version'], env=env, capture_output=True, shell=os.name == 'nt').returncode == 0
    p = subprocess.run([sys.executable, f'{HERE}/real_sfx/scripts/mix.py', '--help'], env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    assert p.returncode == 0, p.stderr[-400:]


if __name__ == '__main__':
    wrong = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'):
            try:
                f()
                print('ok  ', k)
            except (Exception, SystemExit) as e:
                wrong += 1
                print('BAD ', k, type(e).__name__, str(e)[:500])
    sys.exit(bool(wrong))
