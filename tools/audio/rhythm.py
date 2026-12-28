"""onset timing against a grid: python rhythm.py <step seconds> name ...   (offset = first grid line, loops use loopStart)"""
import json
import os
import sys

import numpy as np

import bands
import bank
import dsp
from dsp import SR


def onsets(x, lo=30, hi=14000, thr=.18, hop=64, win=512):
    """spectral-flux peaks, times in seconds"""
    x = np.pad(x, (win, win))
    w = np.hanning(win)
    k = (len(x) - win) // hop
    f = np.fft.rfftfreq(win, 1 / SR)
    s = (f >= lo) & (f <= hi)
    M = np.array([np.log1p(200 * np.abs(np.fft.rfft(x[i * hop:i * hop + win] * w))[s]) for i in range(k)])
    fl = np.maximum(M[4:] - M[:-4], 0).mean(1)
    fl = np.convolve(fl, np.hanning(7) / 3, 'same')
    fl /= np.percentile(fl, 99.5)
    p = [i for i in range(3, len(fl) - 3) if fl[i] == fl[i - 3:i + 4].max() and fl[i] > thr + .5 * np.median(fl[max(0, i - 120):i + 120])]
    return (np.array(p) + 4) * hop / SR - win / SR + win / 2 / SR - .0015, fl[p]


def grid_stats(t, step, t0=0.0):
    d = (t - t0) / step
    e = (d - np.round(d)) * step * 1000
    return e


if __name__ == '__main__':
    step = float(sys.argv[1])
    for nm in sys.argv[2:]:
        e = json.load(open(os.path.join(bank.META, nm + '.json')))['entry']
        t, s = onsets(bands.load(nm))
        t0 = e.get('loopStart', 0)
        d = grid_stats(t, step, t0)
        on = np.abs(d) < step * 250
        print(f'{nm:22s} onsets {len(t):4d}  on grid(+-25% step) {on.mean() * 100:5.1f}%  mean {np.average(d[on]):+5.1f} ms  sd {np.std(d[on]):4.1f} ms  '
              f'strongest20 sd {np.std(d[np.argsort(-s)[:20]]):4.1f}')
