"""espeak-ng text/phonemes -> WORLD vocoder -> singing / shouting people of any size, pitch and mood.

Only used for original words written here; Hebrew is given as espeak phonemes because unpointed text has no vowels.
"""
import hashlib
import os
import subprocess
import warnings

import numpy as np
import soundfile as sf

warnings.filterwarnings('ignore', category=UserWarning)
import pyworld as pw

import dsp
from bank import WORK
from dsp import rng, sg

FS = 22050          # espeak's own rate, crowd voices are built at this rate
TTS = os.path.join(WORK, 'tts')
os.makedirs(TTS, exist_ok=True)
MEN = ['m1', 'm2', 'm3', 'm4', 'm5', 'm6', 'm7', 'victor', 'm3', 'm1', 'john', 'norbert', 'iven', 'quincy', 'michel']
WOMEN = ['f1', 'f2', 'f3', 'f4', 'f5', 'belinda', 'linda', 'steph', 'aunty', 'anika']


def say(text, lang='he', variant='m3', speed=150, pitch=50, gap=0, amp=100, ssml=False):
    """raw espeak render, float at 22.05 kHz, cached on disk"""
    a = ['espeak-ng', '-v', f'{lang}+{variant}' if variant else lang, '-s', str(int(speed)), '-p', str(int(pitch)),
         '-g', str(int(gap)), '-a', str(int(amp)), '--stdout'] + (['-m'] if ssml else [])
    h = hashlib.md5(repr((text, a)).encode()).hexdigest()[:16]
    p = os.path.join(TTS, h + '.wav')
    if not os.path.exists(p):
        raw = subprocess.run(a + [text], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
        fs = int.from_bytes(raw[24:28], 'little')
        q = p[:-4] + f'.{os.getpid()}.wav'
        sf.write(q, np.frombuffer(raw[44:44 + (len(raw) - 44) // 2 * 2], '<i2'), fs, subtype='PCM_16')
        os.replace(q, p)
    x, fs = sf.read(p)
    assert fs == FS, fs
    return x


def trim(x, thr=.01, pad=60):
    k = np.nonzero(np.abs(x) > thr * np.abs(x).max())[0]
    return x[max(k[0] - pad, 0):k[-1] + pad]


_mem = {}


def analyse(ph, variant, speed=140, pitch=50, lang='he'):
    """WORLD analysis of one syllable: dict(f0, sp, ap, c0, c1) with vowel start / end frames (5 ms)"""
    key = (ph, variant, speed, pitch, lang)
    if key in _mem:
        return _mem[key]
    x = trim(say(f'[[{ph}]]', lang, variant, speed, pitch)).astype(np.float64)
    x = np.pad(x, (int(.02 * FS), int(.05 * FS)))
    f0, t = pw.harvest(x, FS, f0_floor=125 if variant in WOMEN else 60, f0_ceil=420, frame_period=5.0)
    f0 = pw.stonemask(x, f0, t, FS)
    sp = pw.cheaptrick(x, f0, t, FS)
    ap = pw.d4c(x, f0, t, FS)
    f = np.linspace(0, FS / 2, sp.shape[1])
    low = np.sqrt(sp[:, (f > 200) & (f < 3500)].sum(1))
    v = (f0 > 0) & (low > .33 * low.max())
    if not v.any():
        v = low > .33 * low.max()
        f0 = np.where(v, 180.0, 0.0)
    k = np.nonzero(v)[0]
    # longest voiced strong run = the vowel
    runs = np.split(k, np.nonzero(np.diff(k) > 2)[0] + 1)
    r = max(runs, key=len)
    d = dict(f0=f0, sp=sp, ap=ap, c0=int(r[0]), c1=int(r[-1]) + 1)
    _mem[key] = d
    return d


def warp_env(sp, a, f1=1.0):
    """move formants by factor a; f1 = extra factor for the region under ~1 kHz (open mouth of a shout)"""
    n = sp.shape[1]
    f = np.arange(n) / (n - 1) * FS / 2
    k = a * (1 + (f1 - 1) * np.exp(-(f / 1100.0) ** 2))
    src = np.clip(f / k, 0, FS / 2) / (FS / 2) * (n - 1)
    i = np.minimum(src.astype(int), n - 2)
    w = src - i
    l = np.log(sp + 1e-16)
    return np.exp(l[:, i] * (1 - w) + l[:, i + 1] * w)


def syllable(d, dur, f0, r, formant=1.0, effort=1.0, breath=.08, scoop=3.0, fall=3.0, glide=0.0, coda=1.0, vib=0.0):
    """perform one analysed syllable: vowel stretched to `dur` seconds, new pitch contour (semitones around f0 Hz).
    returns (audio at FS, vowel onset in samples)"""
    c0, c1 = d['c0'], d['c1']
    c1 = max(c1 - 3, c0 + 2)
    n_src = len(d['f0'])
    v = max(4, int(dur / .005))
    tail = int(min(n_src - c1, 24) * coda)
    a0 = min(c0, 30)
    idx = np.concatenate([np.arange(c0 - a0, c0), np.linspace(c0, c1 - 1, v), c1 + np.arange(tail)])
    n = len(idx)
    i = np.minimum(idx.astype(int), n_src - 2)
    w = (idx - i)[:, None]
    sp = d['sp'][i] ** (1 - w) * d['sp'][i + 1] ** w
    ap = d['ap'][i] * (1 - w) + d['ap'][i + 1] * w
    voiced = d['f0'][i] > 0
    t = (np.arange(n) - a0) * .005
    st = -scoop * np.exp(-np.maximum(t + .02, 0) / .045)
    st += glide * np.clip(t / max(dur, .05), 0, 1)
    st -= fall * np.clip((t - (dur - .10)) / .12, 0, 1.3) ** 1.5
    if vib:
        st += vib * np.sin(2 * np.pi * (5.3 * t + r.random())) * np.clip((t - .15) / .2, 0, 1)
    ji = np.convolve(r.standard_normal(n + 8), np.hanning(9) / 2.4, 'valid')[:n]
    fc = f0 * 2 ** (st / 12) * (1 + .013 * ji)
    fc = np.where(voiced, np.clip(fc, 60, 900), 0.0)
    sp = warp_env(sp, formant, 1 + .16 * effort)
    fr = np.arange(sp.shape[1]) / (sp.shape[1] - 1) * FS / 2
    lift = effort * (9 * np.exp(-(np.log2(np.maximum(fr, 40) / 2300) / 1.0) ** 2) - 5 * np.exp(-(fr / 260) ** 2)) + effort * 2.0 * np.clip(fr / 8000, 0, 1)
    sp = sp * 10 ** (lift / 10)
    e = np.clip((np.arange(n) + 1) / 3, 0, 1) * np.clip((n - np.arange(n)) / 6, 0, 1)
    # sustained part keeps the level of a shout, then lets go
    lv = np.interp(t, [-.1, 0, .05, max(dur * .7, .06), dur + .02, dur + .12], [.8, .9, 1.05, .95, .6, .25])
    sp = sp * ((e * lv) ** 2)[:, None]
    b = np.clip(breath * (.4 + 1.6 * fr / 6000), 0, .85)[None]
    ap = np.clip(ap + (1 - ap) * b, 0, 1)
    y = pw.synthesize(np.ascontiguousarray(fc), np.ascontiguousarray(sp), np.ascontiguousarray(ap), FS, 5.0)
    return y, int(a0 * .005 * FS)


def natural(x, r, f0=1.0, formant=1.0, lively=1.0, breath=.08):
    """re-speak a whole espeak line with human intonation: phrase declination, accents, slow drift, jitter"""
    f, t = pw.harvest(x, FS, f0_floor=60, f0_ceil=420, frame_period=5.0)
    sp = pw.cheaptrick(x, f, t, FS)
    ap = pw.d4c(x, f, t, FS)
    n = len(f)
    v = f > 0
    base = np.median(f[v]) * f0
    loud = np.convolve(np.sqrt(sp.sum(1)), np.ones(9) / 9, 'same')
    quiet = loud < .06 * np.percentile(loud, 90)
    st = np.zeros(n)
    k0 = 0
    edges = [0] + [i for i in range(1, n) if quiet[i] and not quiet[i - 1]] + [n]
    for a, b in zip(edges[:-1], edges[1:]):
        m = b - a
        st[a:b] += lively * np.linspace(r.uniform(1, 4), r.uniform(-4, -1), m)
    m = n // 28 + 3
    st += lively * np.interp(np.arange(n), np.linspace(0, n, m), r.normal(0, 2.3, m))
    st = np.convolve(np.pad(st, 8, 'edge'), np.hanning(17) / np.hanning(17).sum(), 'valid')[:n]
    j = np.convolve(r.standard_normal(n + 8), np.hanning(9) / 2.4, 'valid')[:n]
    fc = np.where(v, np.clip(base * 2 ** (st / 12) * (1 + .012 * j), 60, 700), 0.0)
    if formant != 1:
        sp = warp_env(sp, formant)
    fr = np.linspace(0, 1, sp.shape[1])[None]
    ap = np.clip(ap + (1 - ap) * np.clip(breath * (.4 + 3 * fr), 0, .8), 0, 1)
    return pw.synthesize(np.ascontiguousarray(fc), np.ascontiguousarray(sp), np.ascontiguousarray(ap), FS, 5.0)


def person(r, sex=None):
    """a random member of the crowd"""
    sex = sex or ('m' if r.random() < .58 else 'f')
    if sex == 'm':
        return dict(sex='m', variant=MEN[r.integers(len(MEN))], f0=float(np.clip(r.normal(212, 34), 140, 300)), formant=r.uniform(.94, 1.08),
                    breath=r.uniform(.05, .28), pitch=r.integers(30, 60), rough=r.random() < .4)
    return dict(sex='f', variant=WOMEN[r.integers(len(WOMEN))], f0=float(np.clip(r.normal(335, 46), 240, 470)), formant=r.uniform(1.0, 1.14),
                breath=r.uniform(.06, .3), pitch=r.integers(40, 70), rough=r.random() < .25)


def up2(x):
    """22.05 -> 44.1 kHz"""
    return sg.resample_poly(x, 2, 1)
