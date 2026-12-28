"""One command from story to finished video.

  python make.py check                     which graphics card it found, and how long a video will take
  python make.py sheet vending             the whole story as one picture of 40 small moments, in under a minute
  python make.py look vending 3.8 12.5     full-size pictures of those seconds
  python make.py preview vending           the whole thing small and rough, to judge the movement
  python make.py final vending             full size, ready to post

It picks up where it stopped. Add --cpu to leave the graphics card alone, or --from 3 --to 6 for a piece."""
import argparse
import ast
import glob
import hashlib
import importlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path[:0] = [HERE]


def ffmpeg():
    f = shutil.which('ffmpeg')
    if not f:
        import imageio_ffmpeg
        f = imageio_ffmpeg.get_ffmpeg_exe()
    return f


def stamp(name, mode):
    """Changes when the picture can change, so old frames are never mixed with new ones.
    The words, the title, the sounds and the comments don't count: change those as often as you like."""
    h = hashlib.sha1(mode.encode())
    for f in ('core.py', 'parts.py', f'episodes/{name}.py'):
        code = ast.parse(open(f, encoding='utf-8').read())
        code.body = [x for x in code.body if not (isinstance(x, ast.FunctionDef) and x.name == 'sounds')
                     and not (isinstance(x, ast.Assign) and getattr(x.targets[0], 'id', '') in ('WORDS', 'TITLE', 'ANSWER', 'BEEPS')
                     and not (isinstance(x, ast.FunctionDef) and x.name == 'eye'))]
        h.update(ast.dump(code).encode())
    return h.hexdigest()[:10]


def frames_folder(name, mode):
    d = f'work/{name}/{mode}_{stamp(name, mode)}'
    for old in glob.glob(f'work/{name}/{mode}_*'):       # only folders this program made
        if os.path.abspath(old) != os.path.abspath(d) and os.path.isdir(old):
            shutil.rmtree(old)
    os.makedirs(d, exist_ok=True)
    return d


def set_up(name, mode, a):
    import core
    e = importlib.import_module('episodes.' + name)
    if hasattr(e, 'prepare'):                   # pictures and other things made once and kept
        e.prepare(f'work/{name}')
    s = core.start(mode, a.cpu, a.scale, a.samples)
    n = round(e.LENGTH * core.FPS)
    W = e.build(f'work/{name}')
    s.frame_start, s.frame_end = 0, n - 1
    core.bake(W['moving'], lambda t: e.pose(t, W), n)
    return s, e, n, W


def draw(s, frame, path):
    import bpy
    s.frame_set(frame)
    s.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


def brightest(picture, at, w=54, h=96):
    """Is the thing you should look at also the brightest thing? 1.0: yes. 0.5: something else is twice as bright.
    at: where it is, from the left and from the top, 0 to 1. Returns that number and where the brightest place is."""
    import numpy as np
    from PIL import ImageFilter
    v = np.asarray(picture.convert('L').resize((w, h)).filter(ImageFilter.GaussianBlur(3)), float)
    y, x = np.mgrid[0:h, 0:w]
    near = np.hypot((x + .5) / w - at[0], ((y + .5) / h - at[1]) * h / w) < .24
    j = v.argmax()
    return (v[near].max() if near.any() else 0) / max(1, v.max()), ((j % w + .5) / w, (j // w + .5) / h)


def film(s, todo, d):
    """Draws the frames that are missing and says how long it will still take."""
    todo = [f for f in todo if not os.path.exists(f'{d}/{f:05d}.png')]
    t0, half = time.time(), f'{d}/half{os.getpid()}.png'       # two programs can share one film
    for i, f in enumerate(todo):
        draw(s, f, half)
        os.replace(half, f'{d}/{f:05d}.png')             # a frame counts only when it is complete
        if i in (0, 4) or i % 24 == 23 or i == len(todo) - 1:
            each = (time.time() - t0) / (i + 1)
            print(f'{i + 1} of {len(todo)} frames, {each:.1f} s each, about {each * (len(todo) - i - 1) / 60:.0f} minutes left', flush=True)


def words(e, size, d):
    """Big, plain words on their own see-through picture, one for each entry in WORDS."""
    from PIL import Image, ImageDraw, ImageFont
    out = []
    for i, (a, b, text) in enumerate(getattr(e, 'WORDS', [])):
        w, h = size
        font, im = ImageFont.truetype('fonts/texgyreadventor-bold.otf', round(w * .088)), Image.new('RGBA', size, (0, 0, 0, 0))
        ImageDraw.Draw(im).multiline_text((w / 2, h * .235), text, 'white', font, 'mm', align='center', spacing=w * .02, stroke_width=round(w * .011), stroke_fill='#10141c')
        im.save(f'{d}/words{i}.png')
        out.append((f'{d}/words{i}.png', a, b))
    return out


def encode(d, n, wav, out, fps, say=()):
    """H.264 on the graphics card when it can, otherwise on the processor."""
    look, last = '[0:v]eq=saturation=1.22:contrast=1.03[v0]', 'v0'
    for i, (_, a, b) in enumerate(say):
        look += f";[{last}][{i + 2}:v]overlay=enable='between(t,{a},{b})'[v{i + 1}]"
        last = f'v{i + 1}'
    base = [ffmpeg(), '-v', 'error', '-y', '-framerate', str(fps), '-i', f'{d}/%05d.png', '-i', wav, *sum((['-i', f] for f, _, _ in say), []), '-frames:v', str(n),
            '-filter_complex', look + f';[{last}]format=yuv420p[v]', '-map', '[v]', '-map', '1:a', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k',
            '-movflags', '+faststart', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-shortest']
    for codec in (['-c:v', 'h264_nvenc', '-preset', 'p7', '-cq', '17'], ['-c:v', 'libx264', '-crf', '16', '-preset', 'medium']):
        if subprocess.run(base + codec + [out], capture_output=True).returncode == 0:
            return codec[1]
    subprocess.run(base + codec + [out], check=True)


def test(film_file, seconds, size):
    """Looks for the mistakes a person would only notice after posting."""
    import re
    r = subprocess.run([ffmpeg(), '-hide_banner', '-i', film_file, '-vf', 'blackdetect=d=0.12:pix_th=0.06,freezedetect=n=0.0005:d=1.2', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', r)
    long = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    loud = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
    mb = os.path.getsize(film_file) / 1e6
    checks = [('length', abs(long - seconds) < .15, f'{long:.1f} s'), ('size', f'{size[0]}x{size[1]}' in r, f'{size[0]} x {size[1]}'),
              ('no black moments', 'black_start' not in r, ''), ('never stands still', 'freeze_start' not in r, ''),
              ('loudness', -18 <= loud <= -12, f'{loud:.0f} LUFS'), ('file under 100 MB', mb < 100, f'{mb:.1f} MB')]
    for what, ok, note in checks:
        print('ok  ' if ok else 'FAIL', what, note)
    return all(c[1] for c in checks)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('do', choices=('check', 'sheet', 'look', 'sound', 'preview', 'final'))
    p.add_argument('name', nargs='?', default='vending')
    p.add_argument('seconds', nargs='*', type=float)
    p.add_argument('--cpu', action='store_true')
    p.add_argument('--scale', type=float, default=1.)
    p.add_argument('--samples', type=int)
    p.add_argument('--from', dest='a', type=float)
    p.add_argument('--to', dest='b', type=float)
    a = p.parse_args()
    a.name = a.name.removesuffix('.py')
    if os.path.exists(f'episodes/{a.name}.py') and 'SHOTS = ' in open(f'episodes/{a.name}.py').read():
        import film
        if a.do not in ('preview', 'final'):
            sys.exit('For this film use preview or final.')
        return film.main(a.name, a.do)
    if not os.path.exists(f'episodes/{a.name}.py'):
        sys.exit('No such episode. There are: ' + ', '.join(sorted(os.path.basename(f)[:-3] for f in glob.glob('episodes/*.py'))))
    os.makedirs('out', exist_ok=True)
    os.makedirs(f'work/{a.name}', exist_ok=True)
    e = importlib.import_module('episodes.' + a.name)
    import core
    n = round(e.LENGTH * core.FPS)

    if a.do == 'check':
        s, e, n, W = set_up(a.name, 'final', a)
        print('using', s['device'])
        t = []
        for f in (n // 5, n // 5 + 1, n // 2, n // 2 + 1):          # the first one also loads the scene
            t0 = time.time()
            draw(s, f, f'work/{a.name}/check.png')
            t.append(time.time() - t0)
        each = (t[1] + t[3]) / 2
        print(f'{each:.1f} s for a full-size frame. This {e.LENGTH:.0f} s video: about {each * n / 60:.0f} minutes. A 45 s video: about {each * 45 * core.FPS / 60:.0f} minutes.')
        return
    if a.do == 'look':
        s, e, n, W = set_up(a.name, 'look', a)
        for t in a.seconds or [0, e.LENGTH / 2]:
            t0, f = time.time(), f'out/{a.name}_{t:05.2f}.png'
            draw(s, min(n - 1, round(t * core.FPS)), f)
            print(f, f'{time.time() - t0:.1f} s', flush=True)
        return
    if a.do == 'sheet':
        from PIL import Image
        a.scale, a.samples = a.scale * .4, a.samples or 4
        s, e, n, W = set_up(a.name, 'preview', a)
        w, h = s.render.resolution_x, s.render.resolution_y
        x, y = a.seconds[:2] if len(a.seconds) > 1 else (0, e.LENGTH)
        page, lost = Image.new('RGB', (w * 10, h * 4)), []
        from bpy_extras.object_utils import world_to_camera_view
        for i in range(40):
            draw(s, min(n - 1, round((x + (y - x) * i / 40) * core.FPS)), f'work/{a.name}/sheet.png')
            shot, t = Image.open(f'work/{a.name}/sheet.png').convert('RGB'), x + (y - x) * i / 40
            page.paste(shot, (w * (i % 10), h * (i // 10)))
            spot = e.eye(t, W) if hasattr(e, 'eye') else None
            c = world_to_camera_view(s, s.camera, spot) if spot else (.5, .5)
            share, top = brightest(shot, (c[0], 1 - c[1]))
            if share < .8:
                lost.append(f'  {t:5.2f} s: what matters is at {c[0]:.0%} across, {1 - c[1]:.0%} down, with {share:.0%} of the brightness at {top[0]:.0%}, {top[1]:.0%}')
        page.save(f'out/{a.name}_sheet.png')
        print(f'out/{a.name}_sheet.png  one picture every {(y - x) / 40:.2f} s, read it like a page')
        print('LIGHT: ' + ('what matters is the brightest thing in every picture' if not lost else f'something else is brighter in {len(lost)} of 40 pictures'))
        print('\n'.join(lost))
        return
    wav = f'work/{a.name}/sound.wav'
    from sound import Sound
    q = Sound(e.LENGTH)
    e.sounds(q)
    q.save(wav)
    if a.do == 'sound':
        print(wav)
        return
    d = frames_folder(a.name, f'{a.do}{a.scale:g}x{a.samples or 0}')
    s, e, n, W = set_up(a.name, a.do, a)
    print('using', s['device'], flush=True)
    piece = range(max(0, round((a.a or 0) * core.FPS)), min(n, round((a.b or e.LENGTH) * core.FPS)))
    film(s, piece, d)
    if len(glob.glob(f'{d}/[0-9]*.png')) < n:
        print('A piece is done. Run it again without --from and --to for the rest.')
        return
    out = f'out/{e.TITLE}{"" if a.do == "final" else " (preview)"}.mp4'
    size = (s.render.resolution_x, s.render.resolution_y)
    how = encode(d, n, wav, out, core.FPS, words(e, size, f'work/{a.name}'))
    print(out, 'made with', how)
    ok = test(out, e.LENGTH, size)
    json.dump({'episode': a.name, 'device': s['device'], 'passed': ok}, open(f'work/{a.name}/last.json', 'w'))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
