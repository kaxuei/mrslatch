"""Everything that enters or leaves a hand: inside a shot, and from one shot to the next one with the same person. A thing that is simply there, or simply gone, looks like a mistake.
Not every line is one: somebody may pick it up from a table or let go of it. Look at each moment (look.py) and see where the thing comes from.
python tests/held.py [film ...]"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, f'{HERE}/episodes']


def acts(q, name=''):
    """Every person of one shot, by name."""
    from acting import Act
    if isinstance(q, Act):
        yield name, q
    elif isinstance(q, dict):
        for k, v in q.items():
            yield from acts(v, f'{name}.{k}'.strip('.'))
    elif isinstance(q, (list, tuple)):
        for i, v in enumerate(q):
            yield from acts(v, f'{name}[{i}]')


def held(act, t):
    pose = act.at(t)
    return pose, {k: v[0] for k, v in (act.poses[pose][0].get('held') or {}).items()}


def lines(film):
    out, last = [], {}
    clock = getattr(film, 'PACE', None)
    for a, b, _, what in film.SHOTS:
        now, end = {}, (clock.picture(b - 1e-3) - clock.picture(a)) if clock else b - a
        for who, act in acts(film.DO.get(what, {})):
            n, old = int(end * 12), None
            for k in range(n + 1):
                pose, has = held(act, k / 12)
                before = old if k else last.get(who)
                if before is not None and set(before[1]) != set(has):
                    more, less = sorted(set(has) - set(before[1])), sorted(set(before[1]) - set(has))
                    out.append((a + k / 12, what, k / 12, who, 'CUT ' if not k else '    ', ' '.join([f'+{x}' for x in more] + [f'-{x}' for x in less]), f'{before[0]} > {pose}'))
                old = pose, has
            now[who] = old
        last = now
    return sorted(out)


if __name__ == '__main__':
    for f in sys.argv[1:] or sorted(os.path.basename(q)[:-3] for q in glob.glob(f'{HERE}/episodes/*.py') if '\nDO = ' in open(q, encoding='utf-8').read()):
        got = lines(__import__(f))
        print(f'{f}: {len(got)} times something enters or leaves a hand')
        for t, what, u, who, cut, change, poses in got:
            print(f'  {t:5.1f} s  {what}:{u:.2f}  {cut}{who}: {change}   ({poses})')
