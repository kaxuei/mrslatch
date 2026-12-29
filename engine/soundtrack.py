"""Makes the finished sound of one film: python soundtrack.py episodes/film.py
The film's cues() says which recording sits on which moment. Real SFX (real_sfx/, or the folder named in REAL_SFX) places the loudest point of
each sound on that moment and sets the levels by kind: a hit is loud, a step is soft, the room under it is nearly silent.
The result is kept in sfx/. finish.py only reads it."""
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000


def cue(t, name, role='foley', db=0., cut=None, **more):
    """One sound. t: the moment on the screen. name: a file in sounds/. role: hit, foley, whoosh, paper, vehicle ... db: louder or softer than usual."""
    c = dict(t=round(t, 3), label=more.pop('label', name), file=f'{HERE}/sounds/{name}.ogg', role=role, gain_db=db, **more)
    if cut:
        c['max_dur'] = cut
    if 'with_' in c:                                             # sounds that belong to the same moment
        c['layers'] = [dict(dt=q.pop('t'), **{k: v for k, v in q.items() if k != 'label'}) for q in c.pop('with_')]
    return c


def bed(a, b, name, level=-50, fade=(.05, .05), **more):
    """What you hear when nothing happens: very soft."""
    return dict(t=a, label=f'{name} (room)', file=f'{HERE}/sounds/{name}.ogg', role='ambience', anchor='start', loop_to=round(b - a, 3), max_dur=round(b - a, 3),
                fade_in=fade[0], fade_out=fade[1], bed=True, level_dbfs=level, **more)


def load(film):
    spec = importlib.util.spec_from_file_location('film', film)
    f = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(f)
    return f


def room(x, wet, seconds, seed=1):
    """A little echo, so that steps in a hall sound like a hall."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    size = 2 ** math.ceil(math.log2(len(x) + n))
    f = np.fft.rfftfreq(size, 1 / SR)
    band = 1 / (1 + (180 / np.maximum(f, 1)) ** 4) / (1 + (f / 3800) ** 4)
    dry, out = np.fft.rfft(x.mean(1), size), x.copy()
    for ch in (0, 1):
        ir = np.fft.irfft(np.fft.rfft(r.standard_normal(n) * 10 ** (-3 * t / seconds) * np.clip(t / .012, 0, 1), size) * band, size)
        out[:, ch] += np.fft.irfft(dry * np.fft.rfft(ir / np.sqrt((ir ** 2).sum())), size)[:len(x)] * 10 ** (wet / 20)
    return out


def tools():
    """Real SFX calls ffmpeg by its name, and ours has a longer one."""
    import imageio_ffmpeg
    d = f'{HERE}/work/bin'
    f = f'{d}/ffmpeg' + ('.exe' if os.name == 'nt' else '')
    if not os.path.exists(f):
        os.makedirs(d, exist_ok=True)
        shutil.copy(imageio_ffmpeg.get_ffmpeg_exe(), f)
    return {**os.environ, 'PATH': os.path.abspath(d) + os.pathsep + os.environ.get('PATH', ''), 'PYTHONUTF8': '1'}


def main(film):
    import soundfile as sf
    f, name = load(film), os.path.splitext(os.path.basename(film))[0]
    end, cues = f.SHOTS[-1][1], f.cues()
    tunes = f.music() if hasattr(f, 'music') else []
    if tunes:                                                    # films with music: the street and the room are really there, also on a phone
        cues = [dict(c, level_dbfs=max(c['level_dbfs'] + 9, -40)) if c.get('bed') else c for c in cues]
    lost = sorted({q['file'] for c in cues for q in (c, *c.get('layers', [])) if not os.path.exists(q['file'])})
    if lost:
        raise SystemExit(f'missing sounds: {lost}')
    w = os.path.join(os.environ.get('SFX_WORK', tempfile.gettempdir()), f'sfx_{name}')
    os.makedirs(w, exist_ok=True)
    json.dump(dict(duration=end, keep_audio='no', cues=sorted(cues, key=lambda c: c['t'])), open(f'{w}/cues.json', 'w', encoding='utf-8'), indent=1)
    subprocess.run([sys.executable, f"{os.environ.get('REAL_SFX', HERE + '/real_sfx')}/scripts/mix.py", f'{w}/cues.json', '--out', f'{w}/{name}.wav', '--target-lufs', '-15', '--no-tonal-fit'], check=True, env=tools())
    x, _ = sf.read(f'{w}/{name}_sfx_track_in_mix_level.wav')
    n = round(end * SR)
    x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    import voice
    rooms = getattr(f, 'ROOMS', None)                            # {place: how it answers}, by the name of the place. Without it: HALL
    where = lambda t: rooms.get(next((s[2].__name__ for s in f.SHOTS if s[0] <= t < s[1]), None)) if rooms else None
    if rooms:
        x = voice.small_speaker(x)
        dry, moments = x.copy(), np.arange(n) / SR
        for r in sorted(set(rooms.values())):                    # the echo of a place rings on over the cut
            on = np.any([(moments >= s[0]) & (moments < s[1]) for s in f.SHOTS if rooms.get(s[2].__name__) == r], 0)
            x += voice.echo(dry * on[:, None], r)
    elif getattr(f, 'HALL', None):
        x = room(x, *f.HALL)
    if getattr(f, 'LINES', None):
        x, v = voice.mix(name, f.LINES, x, where=where, **(dict(under=-13., ease=.26) if tunes else {}))      # louder rooms have to step back further
        sf.write(f'{w}/voice_only.wav', v, SR, subtype='PCM_16')
    if tunes:
        import music
        x = x + music.lay(tunes, n, v if getattr(f, 'LINES', None) else None)
    x[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))[:, None]
    k = min(1, .89 / np.abs(x).max())
    os.makedirs(f'{HERE}/sfx', exist_ok=True)
    sf.write(f'{w}/done.wav', x * k, SR, subtype='PCM_24')
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-i', f'{w}/done.wav', '-c:a', 'libvorbis', '-q:a', '8', f'{HERE}/sfx/{name}.ogg'], check=True)
    print(name, f'{end:.1f} s', len(cues), 'sounds', len(tunes), 'pieces of music', f'peak {np.abs(x * k).max():.2f}')


if __name__ == '__main__':
    main(sys.argv[1])
