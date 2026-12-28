"""Picture + numbers for one music track, since nobody listens during the build.

    python musicqa.py out.png name bpm [zoom_bar] [key pcs, e.g. 2,3,6,7,9,10,0]

rows: whole spectrogram, short-term loudness, chroma over time, zoom of two bars with the beat grid, long-term spectrum
"""
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

import bank
import dsp
from dsp import SR
from viz import logspec

NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']


def chroma(x, hop=.25, lo=110, hi=1800):
    """24 quarter-tone bins, tonal peaks only"""
    n = 16384
    w = np.hanning(n)
    f = np.fft.rfftfreq(n, 1 / SR)
    st = np.arange(0, len(x) - n, int(hop * SR))
    C = np.zeros((24, len(st)))
    k = np.nonzero((f > lo) & (f < hi))[0]
    for j, s in enumerate(st):
        P = np.abs(np.fft.rfft(x[s:s + n] * w)) ** 2
        q = k[(P[k] > P[k - 1]) & (P[k] > P[k + 1])]
        m = np.median(P[k])
        for i in q[P[q] > 30 * m]:
            a, b, c = np.log(P[i - 1]), np.log(P[i]), np.log(P[i + 1])
            fi = (i + .5 * (a - c) / (a - 2 * b + c)) * SR / n
            C[int(round((69 + 12 * np.log2(fi / 440)) * 2)) % 24, j] += P[i] ** .5
    return C


def third_octaves(x):
    c = 1000 * 2 ** (np.arange(-15, 13) / 3)
    m = 32768
    st = range(0, max(1, len(x) - m), m // 2)
    P = np.mean([np.abs(np.fft.rfft(x[s:s + m] * np.hanning(m))) ** 2 for s in st], 0)
    f = np.fft.rfftfreq(m, 1 / SR)
    return c, np.array([10 * np.log10(P[(f >= q * 2 ** (-1 / 6)) & (f < q * 2 ** (1 / 6))].sum() + 1e-9) for q in c])


REF = np.interp(np.log(1000 * 2 ** (np.arange(-15, 13) / 3)), np.log([31, 50, 63, 100, 200, 400, 800, 1600, 3150, 6300, 10000, 16000]),
                [-9, -1, 0, 0, -3, -5, -8, -10, -12.5, -16, -20, -30])


def main():
    out, name, bpm = sys.argv[1], sys.argv[2], float(sys.argv[3])
    zb = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    key = [float(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
    m = json.load(open(os.path.join(bank.META, name + '.json')))
    y = bank.decode(os.path.join(bank.OUT, m['entry']['file']), m['stat']['ch'])
    x = dsp.to_mono(y)
    bar = 240 / bpm
    fig, ax = plt.subplots(5, 1, figsize=(17, 14), gridspec_kw={'height_ratios': [3, 1, 1.6, 3, 1.4]})
    tk = [50, 100, 200, 500, 1000, 2000, 5000, 10000]
    P, g, hop = logspec(x, 4096)
    yt = [np.interp(np.log(q), np.log(g), np.arange(len(g))) for q in tk]
    ax[0].imshow(P, origin='lower', aspect='auto', cmap='magma', vmin=P.max() - 75, vmax=P.max(), extent=[0, len(x) / SR, 0, len(g)])
    ax[0].set_yticks(yt, tk)
    ax[0].set_xticks(np.arange(0, len(x) / SR, 4 * bar), [str(int(4 * i)) for i in range(len(np.arange(0, len(x) / SR, 4 * bar)))])
    b = dsp.loud_blocks(y, 3.0, .25)
    L = -.691 + 10 * np.log10(np.maximum(b, 1e-9))
    bm = dsp.loud_blocks(y, .4, .1)
    ax[1].plot(np.arange(len(bm)) * .1 + .2, -.691 + 10 * np.log10(np.maximum(bm, 1e-9)), lw=.6, color='#999')
    ax[1].plot(np.arange(len(L)) * .25 + 1.5, L, color='#c33')
    ax[1].set_xlim(0, len(x) / SR)
    ax[1].set_ylim(-30, -6)
    ax[1].grid(alpha=.3)
    C = chroma(x)
    ax[2].imshow(C / (C.max(0) + 1e-9), origin='lower', aspect='auto', cmap='viridis', extent=[0, C.shape[1] * .25, -.5, 23.5])
    ax[2].set_yticks(range(0, 24, 2), NAMES)
    a, c = int(zb * bar * SR), int((zb + 2) * bar * SR)
    P, g, hop = logspec(x[a:c], 1024)
    ax[3].imshow(P, origin='lower', aspect='auto', cmap='magma', vmin=P.max() - 65, vmax=P.max(), extent=[0, 32, 0, len(g)])
    ax[3].set_yticks(yt, tk)
    ax[3].set_xticks(range(33))
    for k in range(0, 33, 4):
        ax[3].axvline(k, color='w', lw=.4)
    c3, T = third_octaves(x)
    T -= np.mean(T[4:22] - REF[4:22])
    ax[4].semilogx(c3, T, label='track')
    ax[4].semilogx(c3, REF, '--', label='typical mastered pop')
    ax[4].grid(alpha=.3)
    ax[4].legend()
    fig.suptitle(f"{name}  {m['stat']['dur']:.1f}s  LUFS {m['stat']['lufs']:.1f}")
    fig.tight_layout(pad=.5)
    fig.savefig(out, dpi=62)
    tot = C.sum(1)
    tot = tot / tot.sum() * 100
    o = np.argsort(-tot)
    print(name, 'chroma %', ' '.join(f"{NAMES[i // 2]}{'+' if i % 2 else ''}:{tot[i]:.0f}" for i in o[:11]))
    if key:
        ks = {int(round(2 * k)) % 24 for k in key}
        print('   outside key: %.1f %%' % sum(tot[i] for i in range(24) if i not in ks))
    s = np.sort(L[L > -40])
    lr = np.corrcoef(y[0], y[1])[0, 1] if y.ndim == 2 else 1
    low = np.corrcoef(dsp.lp(y[0], 120), dsp.lp(y[1], 120))[0, 1] if y.ndim == 2 else 1
    print('   short-term range %.1f LU, peak-to-loudness %.1f dB, L/R corr %.2f (below 120 Hz %.2f), side/mid %.1f dB, spectrum vs ref (dB) %s' % (
        s[int(.95 * len(s))] - s[int(.1 * len(s))], 20 * np.log10(np.abs(y).max()) - m['stat']['lufs'], lr, low,
        dsp.db(dsp.rms(y[0] - y[1]) / dsp.rms(y[0] + y[1])) if y.ndim == 2 else -99, ' '.join(f'{v:+.0f}' for v in (T - REF)[::2])))


if __name__ == '__main__':
    main()
