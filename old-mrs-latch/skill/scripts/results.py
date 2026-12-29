"""The memory of what worked. Keeps every video's numbers, and gives advice once there are enough of them.
python3 results.py add answer.json ...                    read fresh numbers (how to get them for free: references/viral.md, "Read our own numbers")
python3 results.py tag tiktok:7722301061259660596 ep=6 kind=secret opening=still
python3 results.py report
Everything is kept in post/results.json in the project."""
import datetime
import json
import os
import statistics
import sys

import scout

DAY = 86400
FILE = 'post/results.json'
HITS = dict(likes=10.6, shares=.8, saves=1.1)       # middle values of 30 animated story TikToks over 1 million views, October to December 2026. Refresh them with scout.py
ENOUGH, OLD = 10, 2                                 # videos before any advice, and days before a number counts
SLOTS = {7: '7 AM', 20: '8 PM', 23: '11 PM'}


def slot(t):
    """the posting time in Manila, to the nearest hour we test"""
    h = (t / 3600 + 8) % 24
    for k, n in SLOTS.items():
        if min(abs(h - k), 24 - abs(h - k)) <= 1.5:
            return n
    return 'other'


def merge(L, rows, now):
    for r in rows:
        k = f"{r['app']}:{r['id']}"
        v = L.setdefault(k, {'history': []})
        v.update({a: b for a, b in r.items() if b is not None and not (a in ('time', 'caption') and not b)})
        if not v.get('time'):
            v['time'] = int(now)                    # some answers leave out the day. Then the day we first saw it has to do
        v['history'] = [h for h in v['history'] if h[0] != int(now // DAY)] + [[int(now // DAY), r['views']]]
    return L


def middle(V):
    return statistics.median([v['views'] for v in V])


def report(L, now):
    V = sorted(L.values(), key=lambda v: -v['time'])
    out = [f"{'when':12s}{'app':10s}{'slot':7s}{'views':>9s}{'likes':>8s}{'shares':>8s}{'saves':>8s}  what"]
    for v in V:
        p = lambda k: '-' if not v['views'] or v.get(k) is None else f"{100 * v[k] / v['views']:.1f}%"
        when = datetime.datetime.fromtimestamp(v['time'], datetime.timezone(datetime.timedelta(hours=8))).strftime('%b %d') if v['time'] else '?'
        out.append(f"{when:12s}{v['app']:10s}{slot(v['time']) if v['time'] else '?':7s}{v['views']:>9,}{p('likes'):>8s}{p('shares'):>8s}{p('saves'):>8s}  {v.get('ep', '')} {v.get('kind', '')} {v.get('caption', '')[:50]!r}")
    out.append(f"The hits have about {HITS['likes']}% likes, {HITS['shares']}% shares, {HITS['saves']}% saves.")
    ripe = [v for v in V if v['time'] and now - v['time'] >= OLD * DAY]
    if len(ripe) < ENOUGH:
        out.append(f'Too early for advice: {len(ripe)} videos are at least {OLD} days old, and it takes {ENOUGH}. Do not change the plan because of one good or bad day.')
        return '\n'.join(out)
    for name, key in (('Kind', lambda v: v.get('kind')), ('Posting time', lambda v: slot(v['time'])), ('Opening', lambda v: v.get('opening')), ('App', lambda v: v['app'])):
        G = {}
        for v in ripe:
            if key(v):
                G.setdefault(key(v), []).append(v)
        full = sorted(((k, g) for k, g in G.items() if len(g) >= 3), key=lambda x: -middle(x[1]))
        if len(full) > 1:
            out.append(name + ': ' + ' | '.join(f'{k}: middle {middle(g):,.0f} ({len(g)} videos)' for k, g in full))
            if middle(full[0][1]) >= 2 * middle(full[-1][1]):
                out.append(f'  -> make more of "{full[0][0]}". Keep one in four of the others, or you will never notice when it changes.')
    best = ripe and max(ripe, key=lambda v: v['views'])
    low = [k for k in HITS if sum(v.get(k, 0) for v in ripe) / max(1, sum(v['views'] for v in ripe)) * 100 < HITS[k] / 2]
    TELL = {'likes': 'the ending does not pay off. Look at the last line first', 'shares': 'nobody has a reason to send it. Write the "someone will argue" line before the script', 'saves': 'nothing to keep. A rule or a list people may want again helps'}
    out += [f'Weak spot, {k}: {TELL[k]}.' for k in low]
    out.append(f"Best so far: {best['views']:,} views, {best.get('caption', '')[:70]!r}. Ask what it had that the others lack.")
    return '\n'.join(out)


def main(argv):
    if not argv or argv[0] not in ('add', 'tag', 'report'):
        sys.exit(__doc__)
    import project
    here = os.getcwd()
    project.enter()
    L = json.load(open(FILE)) if os.path.exists(FILE) else {}
    now = datetime.datetime.now().timestamp()
    if argv[0] == 'add':
        n = len(L)
        L = merge(L, scout.rows([json.load(open(os.path.join(here, f))) for f in argv[1:]]), now)
        print('videos known', len(L), 'new', len(L) - n)
    if argv[0] == 'tag':
        if argv[1] not in L:
            sys.exit('Not in the list. Known: ' + ', '.join(L))
        L[argv[1]].update(a.split('=', 1) for a in argv[2:])
    if argv[0] != 'report':
        os.makedirs('post', exist_ok=True)
        json.dump(L, open(FILE, 'w'), indent=1, ensure_ascii=False)
    print(report(L, now))


if __name__ == '__main__':
    main(sys.argv[1:])
