"""octave-band levels (dB relative to the total) and envelope modulation depth: python bands.py name ..."""
import json
import os
import sys

import numpy as np

import bank
import dsp
from dsp import SR

C = [31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 14000]


octaves = dsp.octave_levels


def moddepth(x, lo, hi, win=.01):
    """p95 - p10 of the short-time level in a band"""
    y = dsp.sg.sosfiltfilt(dsp.sg.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
    w = int(win * SR)
    e = np.array([np.mean(y[i:i + w] ** 2) for i in range(0, len(y) - w, w // 2)])
    e = 10 * np.log10(e + 1e-12)
    return np.percentile(e, 95) - np.percentile(e, 10)


def load(name):
    m = json.load(open(os.path.join(bank.META, name + '.json')))
    return dsp.to_mono(bank.decode(os.path.join(bank.OUT, m['entry']['file']), m['stat']['ch']))


if __name__ == '__main__':
    print(f"{'':20s}" + ''.join(f'{int(c):6d}' for c in C) + '   mod200-800 mod1-4k')
    for nm in sys.argv[1:]:
        x = load(nm)
        print(f'{nm:20s}' + ''.join(f'{v:6.1f}' for v in octaves(x)) + f'   {moddepth(x, 200, 800):6.1f} {moddepth(x, 1000, 4000):6.1f}')
