"""When each word is said, and how high her voice is. Use it to fill the LN list and to check the recording against the script.
python3 words.py v9a v9b          (names in voice/, without .wav)
Needs: python3 -m pip install faster-whisper (it also downloads a small listening model once)"""
import sys

import project

project.enter()
if len(sys.argv) < 2:
    sys.exit(__doc__)
import numpy as np
from scipy.signal import resample_poly
from take import f0, read

try:
    from faster_whisper import WhisperModel
    M = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=4)
except Exception as e:
    M = None
    print('No word times, only the voice:', str(e)[:160])
for name in sys.argv[1:]:
    x, sr = read(f'voice/{name}.wav')
    p = float(np.median(f0(x, sr)))
    print(f'== {name}: {len(x) / sr:.1f} s, middle pitch {p:.0f} Hz', '' if 115 <= p <= 150 else '<-- outside 115 to 150, record this piece again')
    if M:
        g = np.gcd(sr, 16000)
        for s in M.transcribe(resample_poly(x, 16000 // g, sr // g).astype(np.float32), beam_size=5, word_timestamps=True)[0]:
            print('  %.2f-%.2f ' % (s.start, s.end), ' '.join(f'{w.word.strip()}[{w.start:.2f}]' for w in s.words))
