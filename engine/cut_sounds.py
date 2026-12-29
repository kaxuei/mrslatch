"""Cuts the engine's sound library out of real recordings: python cut_sounds.py [folder with the recordings]
All of them are from FSD50K (Freesound Dataset 50K, zenodo.org/records/4060432) and in the public domain (CC0 1.0).
The number is the Freesound id, so freesound.org/s/<number>/ shows the original. You only need this to change the library."""
import csv
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
# name: (recording, from second, to second, lowest Hz to keep)
HITS = dict(
    window_1=(371786, .02, 2.4, 40), bulb_1=(378289, 1.35, 2.3, 200), bulb_2=(356312, .05, 1.3, 200), shards_1=(378321, 1.55, 2.6, 300), shards_2=(203379, 0, .8, 300),
    body_1=(235929, .35, 1.1, 30), body_2=(346694, .45, 1.0, 30), body_3=(346695, .55, 1.0, 30),
    slam_1=(406197, .25, 1.7, 30), slam_2=(232761, .15, 1.4, 30), slam_3=(315935, .05, 1.8, 30), slam_4=(406628, 1.42, 2.1, 30),
    creak_1=(390124, .05, 2.4, 120), creak_2=(398749, .7, 3.2, 120), hinge_1=(235620, 5.5, 7.3, 100),
    sigh_1=(429321, .5, 3.1, 120), sigh_2=(403936, .2, 1.4, 120), gasp_1=(414213, .42, 1.0, 150), gasp_2=(188209, 14.45, 15.2, 150), gasps_1=(324895, 2.95, 4.6, 200), gasps_2=(324895, .7, 2.0, 120), gasps_3=(324895, 5.7, 6.8, 120),
    flap_1=(382654, 15.0, 16.3, 150), flap_2=(382654, 6.7, 7.6, 150), flap_3=(382654, 13.1, 13.8, 150), crumple_1=(426256, 1.25, 3.0, 200), crumple_2=(405320, .05, 1.7, 200), crumple_3=(426429, .7, 2.4, 200), card_1=(215473, 9.3, 10.0, 80),
    tear_1=(406399, .05, .6, 200), tear_2=(390864, 1.15, 2.3, 200),
    whoosh_1=(393943, 3.9, 4.45, 60), whoosh_2=(59995, 0, .4, 60), whoosh_3=(389458, .05, .7, 60), whoosh_4=(393943, 1.35, 1.9, 60),
    cloth_1=(280205, 7.1, 7.8, 100), latch_1=(386402, .7, 1.2, 100), latch_2=(125343, 7.6, 8.1, 100), zip_1=(393455, 0, 1.6, 200), zip_2=(419117, 1.55, 2.6, 200),
    buzz_1=(71234, 16.0, 17.6, 60), buzz_2=(69585, 8.35, 9.05, 60), ding_1=(413691, .05, 1.0, 200), bin_1=(340496, 6.4, 7.6, 60), bin_2=(78484, 1.85, 3.5, 60), clang_1=(369088, .05, 1.3, 60), clang_2=(369135, .05, 1.2, 60),
    breaker_1=(378680, 0, 30, 40), wheel_1=(155390, 14.7, 16.7, 100), wheel_2=(395042, 1.7, 2.4, 100),
    growl_1=(319392, .1, 1.8, 40), growl_2=(395921, 4.3, 6.8, 60), pant_1=(321127, 0, 2.0, 200), bell_1=(221515, .2, 2.4, 200), coin_1=(407144, 8.4, 10.4, 200), coin_2=(391942, 2.4, 3.0, 200),
    rubber_1=(369108, .35, 1.6, 200), rubber_2=(369118, .15, 1.4, 200), leaves_1=(368453, 5.4, 7.0, 200), keys_1=(235466, 4.75, 5.3, 300), keys_2=(182713, 13.9, 14.6, 300), scrape_1=(188204, 24.3, 26.0, 80))
BEDS = dict(
    rain=(392980, .1, 9.6, 200), rain_dull=(243774, 3.8, 15.8, 200), room=(413566, 4.5, 14.5, 40), belt=(243654, 5.5, 15.5, 50), suck=(378308, .8, 5.8, 80), wind=(425044, 0, 5.5, 60), thunder=(414064, .5, 7.5, 25), jet=(251967, .2, 10.2, 40),
    purr=(155651, 1.2, 7.2, 30), clock=(417593, 8.2, 16.2, 200), siren=(159743, .3, 3.8, 250), wheels=(406883, 2.2, 10.2, 60), car=(332641, 1.0, 6.0, 40), breath=(202271, 0, 8, 150), scared=(386573, 0, 7.5, 150))
LATER = dict(                                                  # films 8 to 12: python cut_sounds.py <folder> later   adds only these
    splash_1=(212143, 0, 1.8, 60), splash_2=(391943, .15, 1.7, 60), plop_1=(174796, .10, 1.0, 100), winch_1=(108849, .9, 1.9, 150), winch_2=(108849, 3.4, 4.5, 150),
    squeak_1=(148949, 1.0, 3.3, 150), squeak_2=(148948, .3, 1.9, 150), nails_1=(431535, .5, 1.5, 200), knock_1=(265003, .33, .8, 80), giggle_1=(203230, .2, 1.1, 150), till_1=(233286, 0, 2.6, 200), accordion_1=(255223, .3, 7.9, 120))
LATER_BEDS = dict(lake=(55041, 0, 12, 80), night=(248103, 0, 12, 200), lava=(139769, 0, 7.6, 60), crackle=(394754, 0, 12, 150))
STEPS = dict(wet=(215990, 0, 10, 220), tile=(138060, .8, 10.8, 60), run=(420441, 0, 8, 60))


def main(raw, later=False):
    info = {}
    for k in ('dev', 'eval'):
        p = f'{raw}/../fsd/{k}_clips_info_FSD50K.json'
        info.update({i: (k, v) for i, v in json.load(open(p)).items()})

    def load(i, lo):
        p = f'{raw}/{i}.wav'
        if not os.path.exists(p):
            subprocess.run(['curl', '-sL', '-A', 'asset-fetch/1.0', '-o', p, f'https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{info[str(i)][0]}/{i}.wav'], check=True)
        x, sr = sf.read(p, always_2d=True)
        x = x.mean(1)
        if sr != SR:
            n = int(len(x) * SR / sr)
            x = np.interp(np.arange(n) * sr / SR, np.arange(len(x)), x)
        f = np.fft.rfft(x)
        q = np.fft.rfftfreq(len(x), 1 / SR)
        return np.fft.irfft(f * (1 - 1 / (1 + (q / lo) ** 6)), len(x))

    def env(x, n=480):
        k = len(x) // n
        return np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12)

    rows = []

    def save(name, x, i, a, b, bed=False):
        n, m = (int(.02 * SR),) * 2 if bed else (int(.004 * SR), int(min(.12, len(x) / SR * .25) * SR))
        x = x.copy()
        x[:n] *= np.linspace(0, 1, n)
        x[-m:] *= np.linspace(1, 0, m)
        e = env(x)
        loud = np.sqrt((e ** 2).mean()) if bed else np.sqrt(np.convolve(e ** 2, np.ones(5) / 5, 'same').max())
        x *= min((.10 if bed else .30) / (loud + 1e-9), .97 / np.abs(x).max())
        sf.write(f'{HERE}/sounds/{name}.ogg', x.astype(np.float32), SR, format='OGG', subtype='VORBIS')
        v = info[str(i)][1]
        assert 'publicdomain/zero' in v['license'], i
        rows.append((name, f'{a:.2f}-{b:.2f}', v['title'], v['uploader'], f'https://freesound.org/s/{i}/', 'CC0 1.0'))
        f = np.abs(np.fft.rfft(x)) ** 2
        c = (f * np.fft.rfftfreq(len(x), 1 / SR)).sum() / f.sum()
        print(f"{name:10} {len(x) / SR:4.1f} s  loudest at {env(x).argmax() / 100:4.2f}  bright {c:5.0f} Hz  over the hiss {20 * np.log10(env(x).max() / np.percentile(env(x), 10)):3.0f} dB  {v['title'][:40]}")

    if later:
        for name, (i, a, b, lo) in {**LATER, **LATER_BEDS}.items():
            save(name, load(i, lo)[int(a * SR):int(b * SR)], i, a, b, name in LATER_BEDS)
        with open(f'{HERE}/sounds/CREDITS.csv', newline='', encoding='utf-8') as f:
            old = [r for r in csv.reader(f) if r and r[0] not in {q[0] for q in rows}]
        with open(f'{HERE}/sounds/CREDITS.csv', 'w', newline='', encoding='utf-8') as f:
            csv.writer(f).writerows(old + rows)
        return
    for name, (i, a, b, lo) in {**HITS, **BEDS}.items():
        x = load(i, lo)
        if name == 'breaker_1':                                    # the loudest second of a longer recording
            p = env(x).argmax() / 100
            a, b = max(0, p - .12), p + .9
        save(name, x[int(a * SR):int(b * SR)], i, a, min(b, len(x) / SR), name in BEDS)
    for name, (i, a, b, lo) in STEPS.items():                      # one walk becomes single steps
        x = load(i, lo)[int(a * SR):int(b * SR)]
        e = np.convolve(env(x), np.ones(3) / 3, 'same')
        got = []
        for p in np.argsort(-e):
            if all(abs(p - q) > 18 for q in got) and 6 < p < len(e) - 25 and e[p] > .25 * e.max():
                got.append(int(p))
            if len(got) == 8:
                break
        for k, p in enumerate(sorted(got)):
            save(f'{name}_{k + 1}', x[(p - 5) * 480:(p + 22) * 480], i, a + p / 100 - .05, a + p / 100 + .22)
    with open(f'{HERE}/sounds/CREDITS.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(('file', 'seconds used', 'title', 'by', 'original', 'licence'))
        w.writerows(rows)


if __name__ == '__main__':
    main(sys.argv[1], 'later' in sys.argv[2:])
