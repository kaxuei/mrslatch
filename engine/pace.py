"""How long each moment lasts. A film is drawn on its picture clock. PACE says at which second of the finished film each picture second is shown.
PACE = Pace([(picture second, film second), ...]). Far apart in the film: that moment is slow. Close together: it is fast.
Pictures, voices, words, footsteps and mouths all follow it, so one number changes everything together. Rain keeps its own speed."""
import numpy as np

NOW = [None]                                                   # the film second that is being drawn


def now(t):
    """The film second, for things that must not slow down with the picture: rain, flicker, talking mouths."""
    return t if NOW[0] is None else NOW[0]


class Pace:
    def __init__(self, knots):
        self.p, self.f = np.array(knots, float).T
        if (np.diff(self.p) <= 0).any() or (np.diff(self.f) <= 0).any():
            raise SystemExit('PACE: both clocks have to run forward')

    def film(self, p):
        return float(np.interp(p, self.p, self.f))

    def picture(self, f):
        return float(np.interp(f, self.f, self.p))

    def shots(self, rows):
        return [(self.film(a), self.film(b), *more) for a, b, *more in rows]

    def lines(self, rows):
        return [dict(q, t=self.film(q['t'])) for q in rows]

    def cues(self, rows):
        out = []
        for q in rows:
            a = self.film(q['t'])
            if q.get('bed'):
                long = round(self.film(q['t'] + q['loop_to']) - a, 3)
                q = dict(q, loop_to=long, max_dur=long)
            out.append(dict(q, t=round(a, 3)))
        return out
