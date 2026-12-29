"""How many programs still fit into the memory. A film that is running comes first: each of its programs grows to about 3.8 GB, and when the memory is gone the computer kills them."""
import glob
import sys

GROWS, KEEP = 3.8, 1.0                                         # GB one film program takes in the end, and what always stays free


def fit(free, film, most, each):
    """free: GB that are free now. film: GB each program of a running film has now. most: how many you want. each: GB one of yours takes."""
    left = free - KEEP - sum(max(0, GROWS - q) for q in film)
    return max(0, min(most, int(left // each)))


def now():
    """What is free, and what the running film has. Only Linux tells us; elsewhere nothing is held back."""
    try:
        q = dict(r.split(':') for r in open('/proc/meminfo'))
        free = int(q['MemAvailable'].split()[0]) / 2 ** 20
    except (OSError, KeyError):
        return None
    film = []
    for f in glob.glob('/proc/[0-9]*/cmdline'):
        try:
            a = open(f).read().split('\0')
            if any(x.endswith('stage.py') for x in a) and '0' in a and 'end' in a:
                film.append(int(next(r for r in open(f.replace('cmdline', 'status')) if r.startswith('VmRSS')).split()[1]) / 2 ** 20)
        except (OSError, StopIteration):
            pass
    return free, film


def programs(most=4, each=2.8):
    """How many programs to start. Stops with a plain sentence when not even one fits."""
    q = now()
    k = most if q is None else fit(*q, most, each)
    if not k:
        sys.exit(f'Not enough memory for this now ({q[0]:.1f} GB free{", and a film is running" if q[1] else ""}). Try again when the film is done.')
    if k < most:
        print(f'{k} programs in place of {most}: that is what fits into the memory now.', flush=True)
    return k
