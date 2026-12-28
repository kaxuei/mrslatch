"""Real places, surfaces and human shapes, all public domain (CC0): free to use, also for money, no credit needed.
`python assets.py` fetches the ones that are missing into assets/. From polyhaven.com, ambientcg.com and Blender Studio."""
import concurrent.futures as cf
import hashlib
import io
import json
import os
import sys
import time
import urllib.request
import zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
PLACES = {'dresden_station_night': '4k'}
SURFACES = {'knitted_fleece': '2k', 'wool_boucle': '2k', 'rubber_tiles': '1k', 'denim_fabric': '2k'}
MARKS = ['Fingerprints009', 'Smear002', 'Scratches005', 'SurfaceImperfections003']
HUMAN = 'https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip'


def get(url, md5=None):
    for i in range(4):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=120).read()
            if md5 and hashlib.md5(data).hexdigest() != md5:
                raise OSError('damaged download')
            return data
        except OSError:
            if i == 3:
                raise
            time.sleep(2 ** i)


def keep(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.part', 'wb') as f:
        f.write(data)
    os.replace(path + '.part', path)


def place(name):
    p = f'{ROOT}/places/{name}.hdr'
    if not os.path.exists(p):
        f = json.loads(get(f'https://api.polyhaven.com/files/{name}'))['hdri'][PLACES.get(name, '4k')]['hdr']
        keep(p, get(f['url'], f['md5']))
    return p


def surface(name):
    """{'color': file, 'normal': file, 'rough': file, 'height': file}"""
    size, out = SURFACES.get(name, '2k'), {}
    want = {'color': 'Diffuse', 'normal': 'nor_gl', 'rough': 'Rough', 'height': 'Displacement'}
    files = None
    for k, v in want.items():
        out[k] = f'{ROOT}/surfaces/{name}_{k}.jpg'
        if not os.path.exists(out[k]):
            files = files or json.loads(get(f'https://api.polyhaven.com/files/{name}'))
            f = files[v][size]['jpg']
            keep(out[k], get(f['url'], f['md5']))
    return out


def marks(name):
    """Fingerprints, smears and scratches: one grey picture."""
    p = f'{ROOT}/marks/{name}.jpg'
    if not os.path.exists(p):
        z = zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={name}_2K-JPG.zip')))
        pick = sorted((n for n in z.namelist() if n.lower().endswith('.jpg')), key=lambda n: ('Roughness' not in n, 'Opacity' not in n, 'Color' not in n, n))
        keep(p, z.read(pick[0]))
    return p


def human():
    p = f'{ROOT}/human/human_base_meshes_bundle.blend'
    if not os.path.exists(p):
        z = zipfile.ZipFile(io.BytesIO(get(HUMAN)))
        keep(p, z.read(next(n for n in z.namelist() if n.endswith('.blend'))))
    return p


def everything():
    jobs = [(place, n) for n in PLACES] + [(surface, n) for n in SURFACES] + [(marks, n) for n in MARKS] + [(human,)]
    with cf.ThreadPoolExecutor(6) as ex:
        for j, f in [(j, ex.submit(*j)) for j in jobs]:
            f.result()
            print('ok', *j[1:] or ['human'], flush=True)


if __name__ == '__main__':
    everything()
    mb = sum(os.path.getsize(os.path.join(a, f)) for a, _, b in os.walk(ROOT) for f in b) / 1e6
    print(f'{mb:.0f} MB in {ROOT}')
    sys.exit(0)
