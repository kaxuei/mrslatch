"""Real recordings that are free to use, from Openverse (Freesound and others). No key. For what earshot does not have.
python3 openverse.py "enamel bowl"                 a short list. Only public domain (CC0, PDM), so no credit is needed
python3 openverse.py "enamel bowl" --credit        also CC BY. Its credit line then has to be in the pinned comment
python3 openverse.py get 3 bowl_down               saves number 3 of the last list as sfx/bowl_down.ogg
About 200 searches a day. Search once for each kind of sound. Needs the internet: api.openverse.org and cdn.freesound.org.
Search and licence rules follow openverse-sfx by farizanjum (Varnan-Tech, MIT)."""
import json
import os
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

import sfx

LAST = os.path.join(tempfile.gettempdir(), 'openverse_last.json')
UA = {'User-Agent': 'old-mrs-latch/1.0'}


def ask(url):
    try:
        return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        sys.exit(f'Openverse cannot be reached: {e}. In a Claude cloud computer the person may have to allow api.openverse.org and cdn.freesound.org under Settings, Capabilities. Use earshot or the box until then.')


def main(argv):
    if not argv:
        sys.exit(__doc__)
    if argv[0] == 'get':
        import project
        r = json.load(open(LAST))[int(argv[1]) - 1]
        project.enter()
        with tempfile.NamedTemporaryFile(suffix='.' + (r.get('filetype') or 'mp3')) as f:
            f.write(ask(r['url']))
            f.flush()
            print(sfx.save('sfx', argv[2], sfx.load(f.name), what=r['title'], source=r['foreign_landing_url'], license=r['license'], credit=r['attribution'] if r['license'] == 'by' else None))
        if r['license'] == 'by':
            print('CREDIT, word for word in the pinned comment:', r['attribution'])
        return
    lic = 'cc0,pdm,by' if '--credit' in argv else 'cc0,pdm'
    q = ' '.join(a for a in argv if a != '--credit')
    R = json.loads(ask('https://api.openverse.org/v1/audio/?' + urllib.parse.urlencode(dict(q=q, license=lic, source='freesound', page_size=20))))['results']
    R = [r for r in R if (r.get('duration') or 0) <= 30000][:10]
    json.dump(R, open(LAST, 'w'))
    for i, r in enumerate(R):
        print(f"{i + 1:2d}  {(r.get('duration') or 0) / 1000:5.1f} s  {r['license']:4s} {r['title'][:60]}  by {r.get('creator')}")
    print('Nothing found. Try one plain word.' if not R else 'The titles are what people typed. Nobody has listened: let the person hear the one you pick.')


if __name__ == '__main__':
    main(sys.argv[1:])
