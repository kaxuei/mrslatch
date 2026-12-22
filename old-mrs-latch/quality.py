"""Does this film hold up next to episode 1? Measures the things that slipped in episodes 2 to 5.
python3 quality.py "out/My film.mp4"      prints each number next to the target and says PASS or FAIL
It can't judge drawing or acting. Always look at the frames as well."""
import sys, cv2, numpy as np

# name: (target, 'max' or 'min', what it means)
TARGET = {
    'flat band': (30, 'max', '% of the time a dark strip runs edge to edge, so figures stand on a bar instead of growing from the object'),
    'figure size': (42, 'min', 'height of the tallest shadow above that strip (or above the table), % of the frame, middle value'),
    'small figures': (15, 'max', '% of the time the tallest shadow is under a quarter of the frame'),
    'longest set': (30, 'max', 'longest stretch in seconds with the same objects on the table'),
}


def measure(path, step=.5):
    c = cv2.VideoCapture(path)
    fps = c.get(5) or 24
    band, size, sets, ref, start = [], [], [], None, 0.
    i = 0
    while True:
        ok = c.grab()
        if not ok:
            break
        if i % int(fps * step) == 0:
            f = cv2.resize(c.retrieve()[1], (270, 480), interpolation=cv2.INTER_AREA)
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
            wall = g[8:300]
            mid = wall[wall < 175]
            lit = np.percentile(mid, 92)
            # shadow, plus the words and keyholes cut out of it
            dark = ((wall < lit * .62) | (wall > lit * 1.45)).astype(np.uint8)
            dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((5, 9), np.uint8))
            full = dark.mean(1) > .965
            run, best, end = 0, 0, 0
            for y in range(60, len(full)):
                run = run + 1 if full[y] else 0
                if run > best:
                    best, end = run, y
            has = best >= 14
            foot = end - best + 1 if has else 268
            cols = dark[:foot].mean(1) > .06
            top = int(np.argmax(cols)) if cols.any() else foot
            band.append(has)
            size.append((foot - top) / 480 * 100)
            # the objects: colours in the middle of the table, ignoring the slow push-in
            o = cv2.resize(f[268:392, 40:230], (19, 12), interpolation=cv2.INTER_AREA).astype(np.float32)
            t = i / fps
            if ref is None or np.abs(o - ref).mean() > 9:
                if ref is not None and t - start > .9:
                    sets.append(t - start)
                start = t
            ref = o if ref is None else ref * .5 + o * .5
        i += 1
    sets.append(i / fps - start)
    size = np.array(size)
    return {'flat band': np.mean(band) * 100, 'figure size': np.median(size), 'small figures': (size < 25).mean() * 100, 'longest set': max(sets)}


if __name__ == '__main__':
    bad = 0
    for path in sys.argv[1:]:
        print(path)
        for k, v in measure(path).items():
            goal, way, why = TARGET[k]
            ok = v <= goal if way == 'max' else v >= goal
            bad += not ok
            print(f"  {'PASS' if ok else 'FAIL'}  {k:14s}{v:6.1f}   target {'at most' if way == 'max' else 'at least'} {goal}   ({why})")
    sys.exit(1 if bad else 0)
