"""The sound of the street test: python tests/looks/street_sound.py out.wav"""
import os
import sys
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import numpy as np
from real_sound import Real

WALK, EYES, BANG, END = 2.75, 4.05, 7.05, 9.6
real = lambda T: float(np.interp(T, (.015, .05, .0501, .24, .33, .46, 2.26), (0, .04, .125, .34, .84, 1.0, 2.8)))


def tale(s):
    s.bed('rain', 0, EYES, .42, (.02, .1))
    s.bed('rain_dull', EYES, BANG, .55, (.02, .02))               # inside your head: the rain goes dull
    s.bed('rain', BANG, END, .50, (.01, .01))
    s.steps('wet', [.12 + i * .4167 for i in range(6)], .62, -.1)
    s.play('cloth', 2.95, .30)
    s.play('creak_1', 3.75, .16)
    s.bed('breath', EYES - .5, BANG - .1, .42)
    s.pulse(EYES + .1, EYES + 1.5, 1.3, .50)
    s.pulse(EYES + 1.5, EYES + 2.3, 2.0, .65)
    s.play('breaker', EYES + 2.26, .34)                            # the light blinks
    s.quiet(EYES + 2.46, BANG, .04, .004)                          # they look at you, and nothing makes a sound
    s.play('window_1', BANG + .02, 1.25)
    s.play('slam_3', BANG + .03, 1.0)
    s.play('body_1', BANG + .05, .9)
    s.play('shards', BANG + .62, .40, .2)
    s.play('shards', BANG + .95, .28, -.2)
    s.play('flap', BANG + .55, .55, .3)
    s.play('whoosh_3', BANG + .98, .50)
    s.steps('run', [BANG + real(float(T)) for T in np.arange(.56, 2.2, .285)], .50, -.1)
    for t in (1.25, 1.75, 2.2):
        s.play('flap', BANG + t, .45, .4)
    s.bed('scared', BANG + .9, END, .30)
    pop = BANG + real(1.34)
    s.play('bulb_1', pop, .85, .3)
    s.play('shards_2', pop + .25, .30, .3)


if __name__ == '__main__':
    s = Real(END)
    tale(s)
    x = s.save(sys.argv[1])
    db = lambda a, b: round(float(20 * np.log10(np.sqrt((x[int(a * 48000):int(b * 48000)] ** 2).mean()) + 1e-9)), 1)
    print('walk', db(.1, 2.6), 'eyes', db(4.2, 6.2), 'silence', db(6.6, 7.0), 'burst', db(7.05, 7.5), 'chase', db(8.2, 9.5), 'peak', round(float(np.abs(x).max()), 2))
