"""How has this topic really done? Reads saved search answers from treg and says STRONG, OPEN, CROWDED or THIN.
python3 scout.py --must radium,glow answer1.json answer2.json     (--must: a caption needs one of these words)
python3 scout.py --must radium answers/*.json
How to get the answers for free: references/viral.md, "Check a topic"."""
import datetime
import glob
import json
import statistics
import sys

DAY = 86400


def pick(d, *names):
    for n in names:
        if d.get(n) is not None:
            return d[n]


def stamp(x):
    if x is None:
        return 0
    if isinstance(x, str) and not x.isdigit():
        return int(datetime.datetime.fromisoformat(x.replace('Z', '+00:00')).timestamp())
    return int(x)


def one(v):
    """one video, whichever of treg's suppliers it came from"""
    a = v.get('aweme_info') or v
    if 'statistics' in a:
        s, u = a['statistics'], a.get('author') or {}
        return dict(id=str(a['aweme_id']), app='tiktok', user=u.get('unique_id'), followers=u.get('follower_count'), views=s.get('play_count') or 0, likes=s.get('digg_count') or 0,
                    comments=s.get('comment_count') or 0, shares=s.get('share_count') or 0, saves=s.get('collect_count') or 0, time=stamp(a.get('create_time')),
                    seconds=round(((a.get('video') or {}).get('duration') or 0) / 1000), caption=a.get('desc') or '')
    if isinstance(a.get('stats'), dict):
        s, u = a['stats'], a.get('author') or {}
        return dict(id=str(a['post_id']), app='tiktok', user=u.get('username'), followers=u.get('followers'), views=s.get('plays') or 0, likes=s.get('likes') or 0, comments=s.get('comments') or 0,
                    shares=s.get('shares') or 0, saves=s.get('saves') or 0, time=stamp(a.get('created_at')), seconds=round(a.get('duration_s') or 0), caption=a.get('description') or '')
    u = a.get('owner') or {}
    n = lambda x: x if isinstance(x, (int, float)) else 0
    reel = 'reshares' in a or 'code' in a or 'shortcode' in a or bool(u)
    return dict(id=str(pick(a, 'id', 'pk')), app='instagram' if reel else 'tiktok', user=pick(a, 'username') or u.get('username') or (a.get('author') if isinstance(a.get('author'), str) else None),
                followers=a.get('authorFollowers'), views=n(pick(a, 'views', 'plays', 'playCount', 'video_play_count', 'video_view_count')), likes=n(pick(a, 'likes', 'like_count')),
                comments=n(pick(a, 'comment_count') if isinstance(a.get('comments'), list) else a.get('comments')), shares=n(pick(a, 'reshares', 'shares')), saves=n(a.get('saves')),
                time=stamp(pick(a, 'createdUtc', 'taken_at', 'timestamp')), seconds=round(n(pick(a, 'durationSeconds', 'video_duration'))), caption=a.get('caption') or '')


def rows(answers, must=()):
    out = {}
    for j in answers:
        o = (j.get('body') or j).get('output') or {}
        for v in (o.get('videos') or []) + (o.get('reels') or []):
            r = one(v)
            if not must or any(m.lower() in r['caption'].lower() for m in must):
                out[r['app'], r['id']] = r
    return sorted(out.values(), key=lambda r: -r['views'])


def verdict(r, now):
    """STRONG: at least two small accounts got 100,000 views, so the story did it and not the fame. CROWDED: five or more hits in the last two weeks"""
    big = [x for x in r if x['views'] >= 1e5]
    small = [x for x in big if x['followers'] is not None and x['followers'] < 5e4]
    fresh = [x for x in big if now - x['time'] < 14 * DAY]
    top = r[0]['views'] if r else 0
    word = 'THIN' if top < 1e5 else 'CROWDED' if len(fresh) >= 5 else 'STRONG' if top >= 1e6 and len(small) >= 2 else 'OPEN'
    return dict(word=word, videos=len(r), top=top, middle=statistics.median([x['views'] for x in r]) if r else 0, hits=len(big), small=len(small), fresh=len(fresh))


MEANS = {
    'STRONG': 'people want this story, and small accounts won with it. Make it, with an object or a turn nobody else has',
    'OPEN': 'some interest, no clear proof. Good if the object and the danger are strong',
    'CROWDED': 'many hits in the last two weeks. Only make it if your angle is new, or keep it for later',
    'THIN': 'nobody did well with it. Pick another, unless the first line alone makes a stranger stop',
}


def main(argv):
    must = []
    if '--must' in argv:
        i = argv.index('--must')
        must = [w for w in argv[i + 1].split(',') if w]
        argv = argv[:i] + argv[i + 2:]
    files = [f for a in argv for f in (glob.glob(a) or [a])]
    if not files:
        sys.exit(__doc__)
    r = rows([json.load(open(f)) for f in files], must)
    now = datetime.datetime.now().timestamp()
    v = verdict(r, now)
    print(f"{v['word']}: {MEANS[v['word']]}")
    print(f"videos {v['videos']} | best {v['top']:,} | middle {v['middle']:,.0f} | over 100,000 views: {v['hits']}, by accounts under 50,000 followers: {v['small']}, in the last 14 days: {v['fresh']}")
    for x in r[:8]:
        p = lambda k: f"{100 * x[k] / x['views']:.1f}%" if x['views'] else '-'
        print(f"  {x['views']:>11,} {x['app'][:2]} @{x['user']} | likes {p('likes')} shares {p('shares')} | {x['seconds']} s | {x['caption'][:90]!r}")
    print('Search shows hits first, so this is a clue and not a promise.')


if __name__ == '__main__':
    main(sys.argv[1:])
