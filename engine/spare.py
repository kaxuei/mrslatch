"""How many programs this computer can run at once. Memory is the limit: when it is gone, the computer kills them or gets very slow. A film that is running comes first."""
import json
import os
import sys

import psutil

HERE = os.path.dirname(os.path.abspath(__file__))
GROWS, KEEP = 3.4, 2.0 if os.name == 'nt' else 1.0             # GB one film program takes in the end, and what always stays free
CHOICE = f'{HERE}/work/computer.json'                          # what tune.py found out about this computer


def fit(free, film, most, each):
    """free: GB that are free now. film: GB each program of a running film has now. most: how many you want. each: GB one of yours takes."""
    left = free - KEEP - sum(max(0, GROWS - q) for q in film)
    return max(0, min(most, int(left // each)))


def now():
    """GB that are free, and what each program of a running film has."""
    film = []
    for p in psutil.process_iter(['cmdline', 'memory_info']):
        a, m = p.info['cmdline'] or [], p.info['memory_info']
        if m and 'end' in a and any(x.endswith('stage.py') for x in a):
            film.append(m.rss / 2 ** 30)
    return psutil.virtual_memory().available / 2 ** 30, film


def programs(most=4, each=2.4):
    """How many programs to start. Stops with a plain sentence when not even one fits."""
    free, film = now()
    k = fit(free, film, most, each)
    if not k and most and not film:                            # nothing else is running: one is always worth a try
        k = 1
    if not k:
        sys.exit(f'Not enough memory for this now ({free:.1f} GB free, and a film is running). Try again when the film is done.')
    if k < most:
        print(f'{k} programs in place of {most}: that is what fits into the memory now.', flush=True)
    return k


def plan(most=None):
    """For a film: how many programs, how many threads each, and whether the graphics card draws the light. From tune.py if it has run, otherwise a good guess."""
    cores, q = os.cpu_count() or 4, {}
    if os.path.exists(CHOICE):
        with open(CHOICE, encoding='utf-8') as f:
            q = json.load(f)
        if q.get('cores') != cores:                            # another computer
            q = {}
    n = most or q.get('programs') or min(8, max(1, psutil.cpu_count(logical=False) or cores))
    n = programs(n, GROWS)
    return n, -(-cores // n), q.get('card')                    # card: True, False, or None when nobody has measured


def who():
    """Who works on a piece: this program, and the one that started it. On Windows v/Scripts/python.exe is a starter with a number of its own, and that is the one film.py knows."""
    return f'{os.getpid()} {os.getppid()}'
