"""Checks how places answer and what a phone can play: python tests/test_sound.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np

import voice

SR, bad = voice.SR, []


def check(what, ok, more=''):
    print('ok   ' if ok else 'FAIL ', what, f'({more})' if more else '')
    if not ok:
        bad.append(what)


click = np.zeros((SR * 3, 2))
click[100] = 1
back, late, long = {}, {}, {}
for k in voice.ROOMS:
    y = voice.echo(click, k)
    e = (y ** 2).sum(1)
    left = np.cumsum(e[::-1])[::-1] / e.sum()
    back[k], late[k], long[k] = e.sum(), (np.argmax(np.abs(y).max(1) > .2 * np.abs(y).max()) - 100) / SR, np.argmax(left < 1e-3) / SR
check('nothing answers before the sound is there', min(late.values()) >= 0, ', '.join(f'{k} {v * 1000:.0f} ms' for k, v in late.items()))
check('a church rings longer than a hall, a hall longer than a room, a room longer than a car', long['church'] > long['hall'] > long['room'] > long['car'])
check('the echo is always softer than the sound', max(back.values()) < .1)
t = np.arange(SR) / SR
thump = np.stack([np.sin(2 * np.pi * 55 * t) * np.exp(-t * 9)] * 2, 1) * .7
f = np.fft.rfftfreq(SR, 1 / SR)
power = lambda x, a, b: 10 * np.log10((np.abs(np.fft.rfft(x[:, 0]))[(f >= a) & (f < b)] ** 2).sum())
loud = voice.small_speaker(thump)
check('a low blow gets tones a phone can play', power(loud, 150, 450) - power(thump, 150, 450) > 10, f'{power(loud, 150, 450) - power(thump, 150, 450):.0f} dB more')
check('and is not louder or lower than before', np.abs(loud).max() <= np.abs(thump).max() * 1.05 and abs(power(loud, 30, 115) - power(thump, 30, 115)) < 1)
hiss = np.random.default_rng(1).normal(0, .05, (SR, 2))
hiss -= hiss.mean(0)
F = np.fft.rfft(hiss, axis=0)
F[f < 400] = 0
high = np.fft.irfft(F, SR, axis=0)
check('sounds without a low part stay exactly as they were', np.abs(voice.small_speaker(high) - high).max() < .002)
print('ALL GOOD' if not bad else f'{len(bad)} FAILED: {", ".join(bad)}')
sys.exit(bool(bad))
