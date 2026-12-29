"""Real-sounding effects: what is there, and how to get one that is missing.
python3 sfx.py list [word]                                              the box of the skill and the sounds of this project
python3 sfx.py make cork "a cork pulled out of a bottle"                made by earshot, saved in the project's sfx/ folder
      --sound ID   a design from: python3 -m earshot sounds --search cork        --events 3   three of them        --dur 6   seconds
      --takes 3    cork1, cork2, cork3                          --recipe FILE.json   built from several sounds
python3 sfx.py add owl_real owl.ogg --what "an owl at night" --source https://... --license cc0 [--credit "..."]
Install earshot once: python3 setup.py sounds. If a sound is missing there too: openverse.py finds real recordings."""
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

SR = 48000
BOX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sounds')


def load(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode:
        sys.exit(r.stderr.decode()[-300:])
    return np.frombuffer(r.stdout, '<f4').astype(float)


def measure(x):
    """where it is loudest, and whether it starts suddenly enough to be placed on a frame"""
    n = int(.005 * SR)
    e = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-12)
    k = int(e.argmax())
    db = 20 * np.log10(e + 1e-6)
    before = db[max(0, k - 24):max(1, k - 4)]
    return round(k * .005, 3), bool(k < 12 or db[k] - before.mean() > 9)


def trim(x):
    """cut the silence at both ends"""
    p = np.abs(x) > np.abs(x).max() * .004
    a, b = p.argmax(), len(x) - p[::-1].argmax()
    x = x[max(0, a - 48):min(len(x), b + 480)].copy()
    n = min(len(x), 480)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def save(folder, name, x, **about):
    """one mono ogg and one entry in sounds.json"""
    if not re.fullmatch(r'[a-z0-9_]+', name):
        sys.exit('Names: small letters, numbers and _')
    os.makedirs(folder, exist_ok=True)
    x = trim(x)
    x = x / np.abs(x).max() * .8
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '5', f'{folder}/{name}.ogg'], input=x.astype('<f4').tobytes(), check=True)
    x = load(f'{folder}/{name}.ogg')
    peak, sharp = measure(x)
    B = book(folder)
    B[name] = dict(file=name + '.ogg', seconds=round(len(x) / SR, 2), peak=peak, sharp=sharp, **{k: v for k, v in about.items() if v})
    json.dump(dict(sorted(B.items())), open(f'{folder}/sounds.json', 'w'), indent=1, ensure_ascii=False)
    return B[name]


def book(folder):
    f = f'{folder}/sounds.json'
    return json.load(open(f)) if os.path.exists(f) else {}


def learned():
    """the designs earshot learned from recordings. The others are invented, and that is what the person did not like"""
    r = subprocess.run([sys.executable, '-m', 'earshot', 'sounds', '--json'], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        return {a['id'] for a in (j if isinstance(j, list) else next(v for v in j.values() if isinstance(v, list))) if 'real' in a.get('tags', [])}
    except (ValueError, StopIteration):
        return None


def make(folder, name, want, sound=None, events=None, dur=None, takes=1, recipe=None):
    real = learned()
    for k in range(int(takes)):
        with tempfile.TemporaryDirectory() as d:
            w = os.path.join(d, 'x.wav')
            c = [sys.executable, '-m', 'earshot', 'make', want, '-o', w, '--seed', str(k)]
            for flag, v in (('--sound', sound), ('--events', events), ('--dur', dur), ('--recipe', recipe)):
                c += [flag, str(v)] if v else []
            r = subprocess.run(c, capture_output=True, text=True)
            said = (r.stdout + r.stderr).strip()
            if r.returncode or not os.path.exists(w):
                sys.exit('earshot is missing: python3 setup.py sounds' if 'No module named' in said and 'earshot' in said else said[-600:])
            design = re.search(r': (\S+) \(', said)
            n = name if int(takes) == 1 else f'{name}{k + 1}'
            e = save(folder, n, load(w), what=want, learned=bool(design and real and design.group(1) in real), source='earshot ' + (design.group(1) if design else sound or ''), license='free to use, no credit needed')
            warn = ['\n   CAREFUL, ' + l[:200] for l in said.splitlines() if 'makes no' in l or 'guess' in l or 'not understood' in l and not (sound or recipe)]
            if design and real is not None and design.group(1) not in real and not recipe:
                warn.append(f'\n   CAREFUL, {design.group(1)} is an invented design, not learned from a recording. Name another one with --sound, or use openverse.py')
            print(f"{n}: {e['seconds']} s, loudest at {e['peak']}, {e['source']}", '' if 'clean' in said else '<-- not clean, try --takes 3 and pick another', *warn, flush=True)


def flags(argv):
    o, rest = {}, []
    while argv:
        a = argv.pop(0)
        if a.startswith('--'):
            o[a[2:]] = argv.pop(0)
        else:
            rest.append(a)
    return o, rest


def main(argv):
    if not argv or argv[0] not in ('list', 'make', 'add'):
        sys.exit(__doc__)
    import project
    start = os.getcwd()
    if argv[0] == 'list' and len(argv) < 3:
        try:
            project.enter()
        except SystemExit:
            pass
        for where, B in (('project', book('sfx')), ('box', book(BOX))):
            for n, d in B.items():
                if len(argv) == 1 or argv[1].lower() in (n + ' ' + d['what']).lower():
                    print(f"{where:8s}{n:16s}{d['seconds']:6.2f} s  {d['what']}")
        return
    P = project.enter()
    o, rest = flags(argv[1:])
    if argv[0] == 'make' and len(rest) == 2:
        if o.get('recipe'):
            o['recipe'] = os.path.join(start, o['recipe'])
        make('sfx', *rest, **o)
    elif argv[0] == 'add' and len(rest) == 2 and all(k in o for k in ('what', 'source', 'license')):
        if o['license'].lower() not in ('cc0', 'pdm', 'by'):
            sys.exit('Only cc0, pdm (public domain) or by (with a credit). Anything else can get the video blocked')
        if o['license'].lower() == 'by' and not o.get('credit'):
            sys.exit('by needs --credit "the exact line from the page"')
        print(save('sfx', rest[0], load(os.path.join(start, rest[1])), **o))
    else:
        sys.exit(__doc__)
    print('in', os.path.join(P, 'sfx'))


if __name__ == '__main__':
    main(sys.argv[1:])
