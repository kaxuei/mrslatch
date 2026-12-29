"""Everybody of a film on one sheet, in all their poses, before any scene is built.
python people.py late_funeral sheet.png              all of them
python people.py late_funeral sheet.png vicar girl   only these
Options: --big 2   --cols 14
A film needs CASTING = {who: (how to make them, their poses)}. The pictures go into work/cache, so the film finds them there later."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, f'{HERE}/episodes', f'{HERE}/tests/looks']
import spare


def sheet(name, out, who=(), big=2, cols=14):
    import cv2
    import numpy as np

    spare.programs(1, 1.6)
    import cutouts
    from stage import P
    film = __import__(name)
    tag, shown = getattr(film, 'TAG', f'{name}_'), []
    for k, (make, poses) in film.CASTING.items():
        if who and k not in who:
            continue
        q = cutouts.sprites(f'{tag}{k}', make, poses, P)
        seen = {}
        for n in poses:                                        # one picture of each talking mouth is enough, and no breathing
            if '@' not in n and not n.endswith(('_ee', '_oo', '_press')):
                seen[f'{k} {n}'] = q[n]
        shown += seen.items()
    H, W = shown[0][1].a.shape
    cut = np.s_[8:H, W // 2 - 56:W // 2 + 56]
    tiles = []
    for n, s in shown:
        a = np.where(s.a[..., None], s.c, (.34, .30, .36))[cut]
        a = cv2.resize((np.clip(a, 0, 1) * 255).astype(np.uint8)[..., ::-1], None, fx=big, fy=big, interpolation=cv2.INTER_NEAREST)
        a = np.vstack([np.full((18, a.shape[1], 3), 24, np.uint8), a])
        cv2.putText(a, n[:28], (4, 13), cv2.FONT_HERSHEY_SIMPLEX, .40, (235, 235, 235), 1, cv2.LINE_AA)
        tiles.append(np.pad(a, ((0, 2), (0, 2), (0, 0))))
    tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % cols)
    cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]))
    print(len(shown), 'poses of', len(who) or len(film.CASTING), 'people')


if __name__ == '__main__':
    a, o, q = [], dict(big=2, cols=14), iter(sys.argv[1:])
    for x in q:
        if x[:2] == '--' and x[2:] in o:
            o[x[2:]] = int(next(q))
        else:
            a.append(x)
    if len(a) < 2:
        sys.exit(__doc__)
    sheet(os.path.basename(a[0]).removesuffix('.py'), os.path.abspath(a[1]), a[2:], **o)
