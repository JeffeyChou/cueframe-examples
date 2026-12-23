#!/usr/bin/env python3
"""Take somebody else's drums out of a location recording that was lifted from an edited video.

  python -m demucs.separate -n htdemucs --float32 -o SEP clip.wav       # four stems: drums, bass, other, vocals
  strip_drums.py SEP/htdemucs/clip OUT.wav

A two-stem "no_vocals" track still holds the uploader's whole backing track. This keeps the `other` stem (engines,
crowd, wind, but also sustained synths) and levels whatever still moves in step with the kicks found in `drums`."""
import sys
import numpy as np, soundfile as sf
from scipy.signal import butter, find_peaks, sosfilt, sosfiltfilt

src, dst = sys.argv[1:3]
x, sr = sf.read(f'{src}/other.wav', dtype='float32')
drums = sf.read(f'{src}/drums.wav', dtype='float32')[0].mean(1)
hop, before, after = sr // 200, 10, 70  # 5 ms steps; 50 ms before a kick to 350 ms after it


def level(y):
    return 10 * np.log10((y[:len(y) // hop * hop].reshape(-1, hop) ** 2).mean(1) + 1e-9)


def soft(v, k):
    w = np.hanning(k + 2)[1:-1]
    return np.convolve(v, w / w.sum(), 'same')


e = soft(level(sosfilt(butter(4, [40, 6000], 'band', fs=sr, output='sos'), drums)), 3)
kicks = [p + 4 for p in find_peaks(e[8:] - e[:-8], height=8, distance=40)[0] if e[p + 8] > -42]
low = sosfiltfilt(butter(2, 400, fs=sr, output='sos'), x, axis=0).astype('f4')
mid = sosfiltfilt(butter(2, 2500, fs=sr, output='sos'), x - low, axis=0).astype('f4')
win = np.r_[np.linspace(0, 1, before), np.ones(after - 20), np.linspace(1, 0, 20)]
out = np.zeros_like(x)
for band in (low, mid, x - low - mid):
    q = soft(level(band.mean(1)), 5)
    at = [p for p in kicks if before <= p < len(q) - after]
    shape = np.array([q[p - before:p + after] - np.median(q[p - before:p + after]) for p in at])
    gain, weight = np.zeros(len(q)), np.zeros(len(q))
    for i, p in enumerate(at):
        near = [j for j in range(max(0, i - 6), min(len(at), i + 7)) if abs(at[j] - p) < 800]
        if len(near) >= 4:  # only what repeats at every kick, never one engine burst
            gain[p - before:p + after] += np.clip(np.median(shape[near], 0), -5, 9) * win
        weight[p - before:p + after] += win
    gain = soft(gain / np.maximum(weight, 1), 3)
    k = np.interp(np.arange(len(band)) / hop - .5, np.arange(len(gain)), gain)
    out += band * (10 ** (-k / 20))[:, None].astype('f4')
sf.write(dst, out, sr, subtype='FLOAT')
print(len(kicks), 'kicks levelled ->', dst)
