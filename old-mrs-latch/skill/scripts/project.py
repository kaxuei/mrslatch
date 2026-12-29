"""Finds the Old Mrs Latch project folder, goes there, and makes its files importable. Every tool here starts with this."""
import os
import sys


def find():
    here = os.path.dirname(os.path.abspath(__file__))
    starts = [os.environ.get('OLD_MRS_LATCH', ''), os.getcwd(), here]
    for start in filter(None, starts):
        d = os.path.abspath(start)
        while True:
            for c in (d, os.path.join(d, 'old-mrs-latch')):
                if os.path.exists(os.path.join(c, 'reel6.py')) and os.path.exists(os.path.join(c, 'draw.cpp')):
                    return c
            if os.path.dirname(d) == d:
                break
            d = os.path.dirname(d)
    sys.exit('Cannot find the project (the folder with reel6.py and draw.cpp). Open the repository first, '
             'or put its path in OLD_MRS_LATCH.')


def enter():
    p = find()
    os.chdir(p)
    for q in (os.path.join(p, 'voice'), p):
        if q not in sys.path:
            sys.path.insert(0, q)
    return p


def story(name):
    """Import a story file without letting it read our own command line."""
    import importlib
    keep, sys.argv = sys.argv, ['x']
    m = importlib.import_module(name.removesuffix('.py'))
    sys.argv = keep
    return m


def tag_of(name):
    """The short tag a story saves its files under, read from its Reel(globals(), 'b8', ...) line."""
    import re
    s = open(name.removesuffix('.py') + '.py').read()
    m = re.search(r"Reel\(globals\(\),\s*'([^']+)'", s)
    if not m:
        sys.exit(f'No Reel(globals(), ...) line in {name}')
    return m.group(1)


def drop_stale(folder, tag):
    """Saved drawings do not notice that draw.cpp changed. Throw away this story's drawings that are older than the program."""
    if not os.path.isdir(folder) or not os.path.exists('draw'):
        return
    built, n = os.path.getmtime('draw'), 0
    for f in os.listdir(folder):
        p = os.path.join(folder, f)
        if f.startswith(tag + '_') and os.path.lexists(p) and os.lstat(p).st_mtime < built:
            os.remove(p)
            n += 1
    if n:
        print('old drawings thrown away because draw was rebuilt:', n)
