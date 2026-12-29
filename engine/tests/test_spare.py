"""Nobody pushes a running film out of the memory."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import spare


def test_alone():
    assert spare.fit(15, [], 4, 2.8) == 4
    assert spare.fit(8, [], 4, 2.8) == 2


def test_beside_a_film():
    assert spare.fit(3.3, [3.0] * 4, 4, 2.8) == 0              # December 29, 2026: this killed the film
    assert spare.fit(12, [.5] * 4, 4, 2.8) == 0                # it has only just started, and it will grow
    assert spare.fit(9, [3.8], 4, 2.8) == 2


def test_now():
    q = spare.now()
    assert q is None or 0 < q[0] < 4096


if __name__ == '__main__':
    bad = 0
    for n, f in [(n, f) for n, f in globals().items() if n.startswith('test_')]:
        try:
            f()
            print('ok  ', n)
        except AssertionError as e:
            bad = 1
            print('BAD ', n, e)
    sys.exit(bad)
