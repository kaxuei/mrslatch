"""The sound of the street test: python tests/looks/street_sound.py out.wav"""
import os
import sys
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import numpy as np
from sound import Sound

WALK, EYES, BANG, END = 2.75, 4.05, 7.05, 9.6
real = lambda T: float(np.interp(T, (.015, .05, .0501, .24, .33, .46, 2.26), (0, .04, .125, .34, .84, 1.0, 2.8)))


def tale(s):
    s.rain(0, EYES, .10)
    s.rain(EYES, BANG, .10, muffled=True)                         # inside your head: the rain goes dull
    s.rain(BANG, END, .11)
    s.hum(0, EYES, .012)
    for i in range(6):
        s.step(.12 + i * .4167, .30 + .03 * (i % 2), -.25 + .08 * i)
    s.creak(3.42, .16)
    s.breath(EYES - .7, BANG + .4, .05, 1.9)
    s.heart(EYES, EYES + 1.5, 1.3, .34)
    s.heart(EYES + 1.5, EYES + 2.3, 2.0, .46)
    s.thud(EYES + 2.26, .42)                                       # the light blinks
    s.quiet(EYES + 2.46, BANG, .04, .004)                          # they look at you, and nothing makes a sound
    s.thud(BANG, 1.0)
    s.glass(BANG + .01, .62)
    s.clang(BANG, .5)
    s.roar(BANG + .10, BANG + .90, .34)
    s.wub(BANG + .20, .9, .30)
    for T in np.arange(.56, 2.2, .285):
        s.step(BANG + real(float(T)), .44, -.1)
        s.step(BANG + real(float(T) + .02), .16, .5)
    s.wub(BANG + 1.15, 1.35, .30)
    s.heart(BANG + 1.0, END, 3.0, .26)
    pop = BANG + real(1.34)
    s.glass(pop, .34)
    s.clang(pop, .30)
    s.whoosh(BANG + .92, .5, .40)


if __name__ == '__main__':
    s = Sound(END)
    tale(s)
    x = s.save(sys.argv[1])
    db = lambda a, b: round(float(20 * np.log10(np.sqrt((x[int(a * 48000):int(b * 48000)] ** 2).mean()) + 1e-9)), 1)
    print('walk', db(.1, 2.6), 'eyes', db(4.2, 6.2), 'silence', db(6.6, 7.0), 'burst', db(7.05, 7.5), 'chase', db(8.2, 9.5), 'peak', round(float(np.abs(x).max()), 2))
