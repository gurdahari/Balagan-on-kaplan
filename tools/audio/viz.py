"""QA pictures: python viz.py out.png name1 name2 ...   (log-frequency spectrogram + waveform + loop join of the decoded mp3)"""
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

import bank
import dsp
from dsp import SR


def logspec(x, nfft=2048, hop=None, fmin=30, fmax=18000, bins=220, tmax=None):
    hop = hop or max(64, len(x) // 900)
    x = np.pad(x, (nfft // 2, nfft // 2))
    w = np.hanning(nfft)
    k = 1 + (len(x) - nfft) // hop
    f = np.fft.rfftfreq(nfft, 1 / SR)
    S = np.empty((k, len(f)), 'f4')
    for i in range(k):
        S[i] = np.abs(np.fft.rfft(x[i * hop:i * hop + nfft] * w)) / (nfft / 4)
    g = np.geomspace(fmin, fmax, bins)
    P = np.empty((bins, k), 'f4')
    for b in range(bins):
        lo, hi = g[b] / 1.015, g[b] * 1.015
        a, c = np.searchsorted(f, lo), np.searchsorted(f, hi)
        P[b] = np.sqrt((S[:, a:c] ** 2).max(1)) if c > a else S[:, min(a, len(f) - 1)]
    return 20 * np.log10(P + 1e-7), g, hop


def draw(names, out, cols=3, nfft=2048, src=False):
    rows = -(-len(names) // cols)
    fig, ax = plt.subplots(rows * 2, cols, figsize=(6.2 * cols, 3.6 * rows), squeeze=False,
                           gridspec_kw={'height_ratios': [3, 1] * rows})
    for a in ax.flat:
        a.axis('off')
    for i, nm in enumerate(names):
        e, d = bank.entry(nm), bank.load(nm)
        x = dsp.to_mono(d)
        st = {'dur': len(x) / SR, 'lufs': dsp.lufs(d), 'lufs_m': dsp.lufs_m(d)}
        if 'loopStart' in e:
            st['seam'] = bank.seam(d, round(e['loopStart'] * SR), round(e['loopEnd'] * SR))
        r, c = (i // cols) * 2, i % cols
        P, g, hop = logspec(x, nfft)
        a = ax[r][c]
        a.axis('on')
        a.imshow(P, origin='lower', aspect='auto', cmap='magma', vmin=P.max() - 80, vmax=P.max(),
                 extent=[0, len(x) / SR, 0, len(g)])
        tk = [50, 100, 200, 500, 1000, 2000, 5000, 10000]
        a.set_yticks([np.interp(np.log(q), np.log(g), np.arange(len(g))) for q in tk], [str(q) if q < 1000 else f'{q // 1000}k' for q in tk], fontsize=7)
        a.set_title(f"{nm}  {st['dur']:.2f}s  LUFS {st['lufs']:.1f}  M {st['lufs_m']:.1f}" + (f"  seam {st['seam'][0]:.2f}/{st['seam'][1]:.2f}" if 'seam' in st else ''), fontsize=8)
        a.tick_params(labelsize=7)
        b = ax[r + 1][c]
        b.axis('on')
        k = max(1, len(x) // 2400)
        y = x[:len(x) // k * k].reshape(-1, k)
        t = np.arange(len(y)) * k / SR
        b.fill_between(t, y.min(1), y.max(1), color='#2a6fbb', lw=.3)
        b.set_xlim(0, len(x) / SR)
        b.set_ylim(-1, 1)
        b.tick_params(labelsize=6)
        if 'loopStart' in e:
            for q in (e['loopStart'], e['loopEnd']):
                a.axvline(q, color='cyan', lw=.8)
                b.axvline(q, color='red', lw=.8)
    fig.tight_layout(pad=.5)
    fig.savefig(out, dpi=62)
    plt.close(fig)


if __name__ == '__main__':
    draw(sys.argv[2:], sys.argv[1])
