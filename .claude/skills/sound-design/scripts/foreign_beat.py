#!/usr/bin/env python3
"""Is there a beat in a layer that should have none (engines, crowd, room tone)?

  foreign_beat.py LAYER.wav [--png out.png] [--music MUSIC.wav] [--windows 17.8-21,34.5-42 | --every 8]

Per window: strength (0-1) and period of the best repeating pulse between 0.3 and 0.75 s. For scale: audible foreign
drums under a loud song measured 0.35-0.60, the song itself 0.5-0.7, clean engines under 0.25. Under about 4 s the
number is unreliable (an audible case read 0.22), so read the spectrogram too: drums are evenly spaced vertical lines."""
import argparse
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, spectrogram

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('layer')
ap.add_argument('--music')
ap.add_argument('--png')
ap.add_argument('--windows')
ap.add_argument('--every', type=float, default=8)
o = ap.parse_args()


def load(f):
    x, sr = sf.read(f, dtype='float32')
    return (x if x.ndim == 1 else x.mean(1)), sr


def onsets(x, sr):
    y, h = sosfilt(butter(4, [50, 3000], 'band', fs=sr, output='sos'), x), sr // 100
    e = np.log(np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-4)
    return np.maximum(0, np.diff(np.convolve(e, np.ones(3) / 3, 'same'), prepend=e[0]))


def pulse(c, a, b):
    q = c[int(a * 100) + 10:int(b * 100) - 10]
    q = q - q.mean() if len(q) else q
    if len(q) < 160 or not (q * q).mean():
        return 0., 0.
    return max((float((q[:-L] * q[L:]).mean() / (q * q).mean()), L / 100) for L in range(30, 76))


x, sr = load(o.layer)
D = len(x) / sr
W = [tuple(map(float, w.split('-'))) for w in o.windows.split(',')] if o.windows else [(t, min(D, t + o.every)) for t in np.arange(0, D, o.every)]
c, m = onsets(x, sr), onsets(*load(o.music)) if o.music else None
for a, b in W:
    s, p = pulse(c, a, b)
    print(f'{a:7.1f}-{b:6.1f} s  {s:.2f} at {p:.2f} s' + (f'   music {pulse(m, a, b)[0]:.2f}' if m is not None else '') + ('   <- listen here' if s > .3 else ''))
if o.png:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(len(W), 1, figsize=(20, 3.2 * len(W)), squeeze=False)
    for (a, b), z in zip(W, ax[:, 0]):
        f, t, S = spectrogram(x[int(a * sr):int(b * sr)], sr, nperseg=2048, noverlap=1536)
        z.pcolormesh(t + a, f, 10 * np.log10(S + 1e-12), vmin=-95, vmax=-45, shading='auto')
        z.set_yscale('symlog', linthresh=300)
        z.set_ylim(60, 10000)
    plt.tight_layout()
    plt.savefig(o.png, dpi=60)
