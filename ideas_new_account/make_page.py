"""Makes next_nine.html from posts.md (films 1 to 3) and next_nine.md (films 4 to 12). Run it again after a change: python3 make_page.py"""
import html
import re

old = open('next_nine.html', encoding='utf-8').read()
head = re.sub(r'<title>[^<]*', '<title>Bad Coat Day: all twelve films', old[:old.index('<div class="top">')])
tail = old[old.index('</main>'):]
E = lambda s: html.escape(re.sub(r'\s*\*\s*$', '', s.strip()).replace('**', ''))
TAGS = 'short film, pixel art, animation, 3d animation, blender, weird stories, animated story, storytime, plot twist, bad coat day'
MORE = {1: 'horror story, doppelganger, scary short film', 2: 'airport, suitcase, horror story, mystery', 3: 'bank robbery, heist, comedy short', 4: 'getaway driver, driving test, police chase, comedy short', 5: 'funeral, chase, dark comedy', 6: 'airplane, pilot, comedy short',
        7: 'dentist, tiny people, surreal', 8: 'fishing, giant, surreal adventure', 9: 'police chase, time loop, clock tower', 10: 'the floor is lava, in this town, kids', 11: 'time, love story, sad story, in this town', 12: 'fourth wall, dont scroll, in this town'}
UP = {1, 2, 3}                                                 # uploaded and scheduled


def film(n, title, body, day=None):
    get = lambda k: (re.search(rf'^- {k}: (.*)$', body, re.M) or [None, ''])[1]
    first = next((q for q in body.split('\n') if q.strip() and not q.startswith(('-', '|', '#'))), '')
    m = re.match(r'(\w+, \w+ \d+, 11 PM)\. (.*)', first)
    day, kind = day or (m and m[1]) or '', m[2].replace('**', '').split(' New version of')[0] if m else ''
    out = [f'<article id="s{n}"><header><p class="day">{E(day)}{" (uploaded)" if n in UP else ""}</p><h2>{n}. {E(title)}</h2>']
    out += [f'<p class="kind">{E(kind)}</p>'] * bool(kind)
    rule = [q for q in re.findall(r'^\*\*Rule of the (?:town|picture):\*\* (.*)$', body, re.M)]
    out += [f'<p class="rule">{E(q)}</p>' for q in rule[:1]] + ['</header>']
    for k, i in (('YouTube title', 't'), ('Caption', 'c'), ('Pinned comment', 'p')):
        assert get(k), (n, k)
        out.append(f'<div class="post"><p class="k">{k}</p><p class="t" id="{i}{n}">{E(get(k))}</p><button data-c="{i}{n}">Copy</button></div>')
    out.append(f'<div class="post"><p class="k">Tags for YouTube</p><p class="t" id="g{n}">{MORE[n]}, {TAGS}</p><button data-c="g{n}">Copy</button></div>')
    rows = [[c.strip() for c in q.strip().strip('|').split('|')] for q in body.split('\n') if q.startswith('|')]
    rows = [r for r in rows if len(r) == 3 and r[0] != 'Who' and not set(''.join(r)) <= set('-: ')]
    if rows:
        li = []
        for who, line, see in rows:
            a, _, b = who.partition(',')
            li.append(f'<li{" class=" + chr(34) + "me" + chr(34) if a == "You" else ""}>' + (f'<p class="who">{E(a)}<span>{"," + html.escape(b) if b else ""}</span></p>' if a else '') + (f'<p class="line">{E(line)}</p>' if line else '') + (f'<p class="see">{E(see)}</p>' if see else '') + '</li>')
        out.append(f'<details><summary>The story, line by line</summary><ol>{"".join(li)}</ol></details>')
    return ''.join(out) + '</article>'


one, nine = open('posts.md', encoding='utf-8').read(), open('next_nine.md', encoding='utf-8').read()
when = {int(a): b for a, b in re.findall(r'^\| (\d) \| [^|]+\| ([^|]+?) \|', one, re.M)}
parts = [(int(a), t, b, when.get(int(a))) for a, t, b in re.findall(r'^## (\d)\. (.+?)\n(.*?)(?=^## |\Z)', one, re.M | re.S) if int(a) < 4]
parts += [(int(a), t, b, None) for a, t, b in re.findall(r'^## (\d+)\. (.+?)\n(.*?)(?=^## |\Z)', nine, re.M | re.S)]
assert [p[0] for p in parts] == list(range(1, 13)), [p[0] for p in parts]
nav = ''.join(f'<a href="#s{n}">{n}. {E(t)}</a>' for n, t, *_ in parts)
top = f'<div class="top"><h1>Bad Coat Day, all twelve films</h1><p>One a day, 11 PM Manila, the same time on TikTok, Instagram and YouTube. Turn the AI label on in every app. YouTube: not made for kids. Films 4 to 12 have music inside, so add no second song in the app.</p><nav>{nav}</nav></div><main>'
page = head + top + ''.join(film(*p) for p in parts) + tail     # first the whole page, then the file: a mistake must not empty it
with open('next_nine.html', 'w', encoding='utf-8') as f:
    f.write(page)
print(len(parts), 'films on the page')
