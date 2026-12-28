"""Every pose of a film on one sheet: python tests/looks/poses.py episodes/already_home.py out.png [street]"""
import importlib.util
import os
import sys
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [HERE, f'{HERE}/tests/looks']
import numpy as np
import cutouts
import folk


def main(film, out, which=''):
    spec = importlib.util.spec_from_file_location('film', film)
    f = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(f)
    if which == 'street':
        import street
        pics = cutouts.sprites('you2', street.caller, street.POSES, .012)
    else:
        pics = cutouts.sprites('home2', lambda: folk.Person('you'), f.POSES, .012)
    import cv2
    im = []
    for k, s in pics.items():
        a = np.full((*s.a.shape, 3), (.16, .20, .28))
        a[s.a] = s.c[s.a]
        a = np.kron(a, np.ones((2, 2, 1)))
        a = (a[..., ::-1].clip(0, 1) * 255).astype(np.uint8).copy()
        cv2.putText(a, k, (3, 14), 0, .5, (255, 255, 255), 1)
        im.append(a)
    n = 12
    while len(im) % n:
        im.append(np.zeros_like(im[0]))
    cv2.imwrite(out, np.vstack([np.hstack(im[i:i + n]) for i in range(0, len(im), n)]))


if __name__ == '__main__':
    main(*sys.argv[1:])
