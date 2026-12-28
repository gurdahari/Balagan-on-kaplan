"""DSP core for the Balagan soundtrack. Everything in game/assets/audio is synthesised with these blocks.

Conventions: float64 arrays, mono = (n,), stereo = (2, n), 44.1 kHz, full scale = 1.0.
Every random choice comes from rng(<key>), so a rebuild gives the same audio.
"""
import os
import zlib

os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('NUMBA_NUM_THREADS', '1')

import numpy as np
from numba import njit
from scipy import signal as sg
from scipy.fft import irfft, next_fast_len, rfft
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = 44100
TAU = 2 * np.pi


def rng(*key):
    return np.random.default_rng(zlib.crc32(repr(key).encode()))


def db(g):
    return 20 * np.log10(np.maximum(np.abs(g), 1e-12))


def undb(d):
    return 10 ** (np.asarray(d) / 20)


def secs(t):
    return int(round(t * SR))


def tt(n):
    return np.arange(n) / SR


def mtof(m):
    return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)


def norm(x, peak=1.0):
    p = np.max(np.abs(x))
    return x * (peak / p) if p > 0 else x


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def unit(x):
    s = np.std(x)
    return x / s if s > 0 else x


# ---------------------------------------------------------------- mixing helpers
def place(buf, sig, start, gain=1.0):
    """add sig into buf (1-D or 2-D) at sample `start`, clipped to the buffer"""
    start = int(start)
    n = buf.shape[-1]
    a, b = max(start, 0), min(start + sig.shape[-1], n)
    if b > a:
        buf[..., a:b] += gain * sig[..., a - start:b - start]
    return buf


def wrap(buf, sig, start, gain=1.0):
    """add sig into a circular buffer (what runs over the end continues at the start)"""
    n = buf.shape[-1]
    start = int(start) % n
    pos, i = start, 0
    m = sig.shape[-1]
    while i < m:
        k = min(n - pos, m - i)
        buf[..., pos:pos + k] += gain * sig[..., i:i + k]
        i += k
        pos = 0
    return buf


def pan(x, p):
    """equal-power pan, p in -1..1"""
    a = (np.asarray(p) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)])


def haas(x, p, ms=0.35):
    """pan with a small interaural delay, sounds wider than level panning alone"""
    s = pan(x, p * 0.8)
    d = abs(p) * ms * 1e-3
    s[0 if p > 0 else 1] = fdelay(s[0 if p > 0 else 1], d * SR)
    return s


def to_stereo(x):
    return x if x.ndim == 2 else np.stack([x, x])


def to_mono(x):
    return x if x.ndim == 1 else x.mean(0)


def width(x, w, mono_below=0):
    m, s = (x[0] + x[1]) / 2, (x[0] - x[1]) / 2
    if mono_below:
        s = hp(s, mono_below, 2)
    return np.stack([m + w * s, m - w * s])


def fdelay(x, d):
    """constant fractional delay in samples (FFT-free, windowed sinc)"""
    i = int(np.floor(d))
    f = d - i
    k = np.arange(-15, 17)
    h = np.sinc(k - f) * np.kaiser(32, 8)
    h /= h.sum()
    y = np.convolve(x, h)[15:15 + len(x)]
    if i:
        y = np.concatenate([np.zeros(i), y[:-i] if i < len(y) else y[:0]])[:len(x)]
    return y


def cyc(fn, x, reps=2):
    """run a causal process on a periodic signal and return one period of its steady state"""
    n = x.shape[-1]
    t = np.concatenate([x] * (reps + 1), axis=-1)
    return fn(t)[..., reps * n:(reps + 1) * n]


def fade(x, a=0.002, b=0.005):
    x = x.copy()
    n = x.shape[-1]
    na, nb = min(secs(a), n), min(secs(b), n)
    if na:
        x[..., :na] *= np.sin(np.linspace(0, np.pi / 2, na)) ** 2
    if nb:
        x[..., n - nb:] *= np.cos(np.linspace(0, np.pi / 2, nb)) ** 2
    return x


# ---------------------------------------------------------------- envelopes
def seg(points, n, curve=0.0):
    """piecewise envelope from [(time, value), ...]; curve>0 bends towards exponential"""
    t = tt(n)
    ts = np.array([p[0] for p in points], float)
    vs = np.array([p[1] for p in points], float)
    if not curve:
        return np.interp(t, ts, vs)
    k = np.clip(np.searchsorted(ts, t, side='right') - 1, 0, len(ts) - 2)
    u = np.clip((t - ts[k]) / np.maximum(ts[k + 1] - ts[k], 1e-9), 0, 1)
    u = (1 - np.exp(-curve * u)) / (1 - np.exp(-curve))
    y = vs[k] + (vs[k + 1] - vs[k]) * u
    y[t >= ts[-1]] = vs[-1]
    return y


def dec(n, t60, delay=0.0):
    """exponential decay reaching -60 dB after t60 seconds"""
    t = tt(n) - delay
    e = 10 ** (-3 * np.maximum(t, 0) / t60)
    return np.where(t < 0, 0.0, e)


def adsr(n, a, d, s, r, hold):
    """hold = seconds from start to note-off; exponential-ish segments"""
    t = tt(n)
    e = np.where(t < a, np.sin(np.clip(t / max(a, 1e-5), 0, 1) * np.pi / 2),
                 s + (1 - s) * np.exp(-(t - a) / max(d / 3, 1e-5)))
    k = min(secs(hold), n - 1)
    lvl = e[k]
    rel = lvl * np.exp(-(t - hold) / max(r / 4, 1e-5))
    return np.where(t < hold, e, rel)


def rlfo(n, r, rate, lo=0.0):
    """smooth random signal, unit variance, periodic over n, band-limited to `rate` Hz"""
    k = max(int(rate * n / SR), 1)
    k0 = max(int(lo * n / SR), 1)
    X = np.zeros(n // 2 + 1, complex)
    m = max(k - k0 + 1, 1)
    X[k0:k0 + m] = (r.standard_normal(m) + 1j * r.standard_normal(m)) * np.linspace(1, .3, m)
    x = irfft(X, n)
    return x / np.std(x)


def bumps(n, r, rate, sharp=1.0):
    """positive random envelope around 1, periodic, log-normal like"""
    return np.exp(rlfo(n, r, rate) * sharp)


# ---------------------------------------------------------------- noise
def white(n, r):
    return r.standard_normal(n)


def shaped(n, r, pts, ch=1):
    """noise with a drawn spectrum: pts=[(Hz, dB), ...], periodic over n, unit rms"""
    f = np.fft.rfftfreq(n, 1 / SR)
    lf = np.log(np.maximum(f, 1.0))
    g = undb(np.interp(lf, np.log([p[0] for p in pts]), [p[1] for p in pts]))
    g[0] = 0
    out = [unit(irfft(rfft(r.standard_normal(n)) * g, n)) for _ in range(ch)]
    return out[0] if ch == 1 else np.stack(out)


def pink(n, r, lo=20):
    f = np.fft.rfftfreq(n, 1 / SR)
    g = 1 / np.sqrt(np.maximum(f, lo))
    g[0] = 0
    return unit(irfft(rfft(r.standard_normal(n)) * g, n))


def spec_filter(x, pts):
    """zero-phase circular EQ: pts=[(Hz, dB)...]"""
    n = x.shape[-1]
    f = np.fft.rfftfreq(n, 1 / SR)
    g = undb(np.interp(np.log(np.maximum(f, 1.0)), np.log([p[0] for p in pts]), [p[1] for p in pts]))
    return irfft(rfft(x, axis=-1) * g, n, axis=-1)


OCT = np.array([31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 14000])


def octave_levels(x):
    """energy per octave band in dB relative to the total"""
    x = to_mono(x)
    n = len(x)
    P = np.abs(rfft(x)) ** 2
    f = np.fft.rfftfreq(n, 1 / SR)
    tot = P[f > 22].sum() + 1e-20
    return np.array([10 * np.log10(P[(f >= c / 2 ** .5) & (f < c * 2 ** .5)].sum() / tot + 1e-12) for c in OCT])


def minphase(mag):
    """minimum-phase impulse response from an rfft magnitude"""
    n = 2 * (len(mag) - 1)
    c = irfft(np.log(np.maximum(mag, 1e-6)), n)
    w = np.zeros(n)
    w[0] = 1
    w[1:n // 2] = 2
    w[n // 2] = 1
    return irfft(np.exp(rfft(c * w)), n)


def tone_match(x, target, lim=9, loop=False, amount=1.0, iters=2):
    """bend the octave balance of x towards `target` (dB per octave band, None = leave) with a smooth, bounded EQ"""
    tg = np.array([np.nan if v is None else v for v in target], float)
    g = np.zeros(len(OCT))
    y = x
    m = 4096
    f = np.maximum(np.fft.rfftfreq(m, 1 / SR), 1)
    for _ in range(iters):
        d = tg - octave_levels(y)
        d = np.where(np.isnan(d), 0, d)
        w = undb(tg)
        d = d - np.nansum(np.where(np.isnan(tg), 0, d * w)) / np.nansum(w)
        g = np.clip(g + amount * d, -lim, lim)
        ir = minphase(undb(np.interp(np.log(f), np.log(OCT), g)))
        ir = ir[:2048] * np.hanning(4096)[2048:]
        if loop:
            y = cconv(x, ir) if x.ndim == 1 else np.stack([cconv(c, ir) for c in x])
        else:
            y = sg.oaconvolve(x, ir if x.ndim == 1 else ir[None], axes=-1)[..., :x.shape[-1]]
    return y


# ---------------------------------------------------------------- filters
def lp(x, f, order=2):
    return sg.sosfilt(sg.butter(order, min(f, SR * .49), 'low', fs=SR, output='sos'), x, axis=-1)


def hp(x, f, order=2):
    return sg.sosfilt(sg.butter(order, f, 'high', fs=SR, output='sos'), x, axis=-1)


def bp(x, lo, hi, order=2):
    return sg.sosfilt(sg.butter(order, [lo, min(hi, SR * .49)], 'band', fs=SR, output='sos'), x, axis=-1)


def _rbj(kind, f, q, g):
    A = 10 ** (g / 40)
    w = TAU * min(f, SR * .49) / SR
    c, s = np.cos(w), np.sin(w)
    al = s / (2 * q)
    if kind == 'peak':
        b = [1 + al * A, -2 * c, 1 - al * A]
        a = [1 + al / A, -2 * c, 1 - al / A]
    elif kind == 'low':
        k = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) - (A - 1) * c + k), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - k)]
        a = [(A + 1) + (A - 1) * c + k, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - k]
    elif kind == 'high':
        k = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) + (A - 1) * c + k), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - k)]
        a = [(A + 1) - (A - 1) * c + k, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - k]
    elif kind == 'band':
        b = [al, 0, -al]
        a = [1 + al, -2 * c, 1 - al]
    elif kind == 'lp':
        b = [(1 - c) / 2, 1 - c, (1 - c) / 2]
        a = [1 + al, -2 * c, 1 - al]
    elif kind == 'hp':
        b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
        a = [1 + al, -2 * c, 1 - al]
    elif kind == 'ap':
        b = [1 - al, -2 * c, 1 + al]
        a = [1 + al, -2 * c, 1 - al]
    else:
        raise ValueError(kind)
    return np.array(b) / a[0], np.array(a) / a[0]


def eq(x, *bands):
    """bands: (kind, f, gain_db, q)"""
    for kind, f, g, *q in bands:
        b, a = _rbj(kind, f, q[0] if q else .707, g)
        x = sg.lfilter(b, a, x, axis=-1)
    return x


def reson(x, f, q):
    """constant-peak band-pass"""
    b, a = _rbj('band', f, q, 0)
    return sg.lfilter(b, a, x, axis=-1)


def rlp(x, f, q=.707):
    b, a = _rbj('lp', f, q, 0)
    return sg.lfilter(b, a, x, axis=-1)


@njit(cache=True, fastmath=True)
def _svf(x, fc, q, mode, sr):
    n = len(x)
    y = np.empty(n)
    a = b = 0.0
    for i in range(n):
        g = np.tan(np.pi * min(max(fc[i], 5.0), .48 * sr) / sr)
        k = 1.0 / q[i]
        a1 = 1.0 / (1.0 + g * (g + k))
        a2 = g * a1
        a3 = g * a2
        v3 = x[i] - b
        v1 = a1 * a + a2 * v3
        v2 = b + a2 * a + a3 * v3
        a = 2 * v1 - a
        b = 2 * v2 - b
        if mode == 0:
            y[i] = v2
        elif mode == 1:
            y[i] = k * v1
        elif mode == 2:
            y[i] = x[i] - k * v1 - v2
        else:
            y[i] = x[i] - k * v1
    return y


def svf(x, fc, q=.707, mode='lp'):
    """state-variable filter with per-sample cutoff"""
    n = x.shape[-1]
    fc = np.broadcast_to(np.asarray(fc, float), n).copy()
    q = np.broadcast_to(np.asarray(q, float), n).copy()
    m = {'lp': 0, 'bp': 1, 'hp': 2, 'notch': 3}[mode]
    if x.ndim == 2:
        return np.stack([_svf(c, fc, q, m, SR) for c in x])
    return _svf(np.ascontiguousarray(x, dtype=float), fc, q, m, SR)


@njit(cache=True, fastmath=True)
def _ladder(x, fc, res, drive, sr):
    n = len(x)
    y = np.empty(n)
    s0 = s1 = s2 = s3 = 0.0
    last = 0.0
    for i in range(n):
        out = 0.0
        g = 1.0 - np.exp(-2 * np.pi * min(fc[i], .45 * sr) / (2 * sr))
        for k in range(2):
            u = last + (x[i] - last) * (0.5 if k == 0 else 1.0)
            inp = np.tanh(drive * u - 4.0 * res[i] * (s3 - 0.35 * u))
            s0 += g * (inp - s0)
            s1 += g * (s0 - s1)
            s2 += g * (s1 - s2)
            s3 += g * (np.tanh(s2) - s3)
            out = s3
        last = x[i]
        y[i] = out
    return y


def ladder(x, fc, res=.3, drive=1.0):
    n = x.shape[-1]
    fc = np.broadcast_to(np.asarray(fc, float), n).copy()
    res = np.broadcast_to(np.asarray(res, float), n).copy()
    if x.ndim == 2:
        return np.stack([_ladder(np.ascontiguousarray(c), fc, res, drive, SR) for c in x])
    return _ladder(np.ascontiguousarray(x, dtype=float), fc, res, drive, SR)


# ---------------------------------------------------------------- oscillators
@njit(cache=True)
def _blep(t, dt):
    if t < dt:
        t /= dt
        return t + t - t * t - 1.0
    if t > 1.0 - dt:
        t = (t - 1.0) / dt
        return t * t + t + t + 1.0
    return 0.0


@njit(cache=True)
def _saw(f, ph, sr):
    n = len(f)
    y = np.empty(n)
    for i in range(n):
        dt = f[i] / sr
        y[i] = 2 * ph - 1 - _blep(ph, dt)
        ph += dt
        ph -= np.floor(ph)
    return y


@njit(cache=True)
def _pulse(f, pw, ph, sr):
    n = len(f)
    y = np.empty(n)
    for i in range(n):
        dt = f[i] / sr
        v = 1.0 if ph < pw[i] else -1.0
        v += _blep(ph, dt)
        q = ph - pw[i]
        q -= np.floor(q)
        v -= _blep(q, dt)
        y[i] = v - (2 * pw[i] - 1)
        ph += dt
        ph -= np.floor(ph)
    return y


def _arr(f, n):
    f = np.asarray(f, float)
    return np.full(n, float(f)) if f.ndim == 0 else np.ascontiguousarray(f)


_HB = sg.firwin(63, .46, window=('kaiser', 8.0))


def _os2(fn, *ctl):
    """run an oscillator at 88.2 kHz and decimate (keeps polyBLEP aliasing under about -60 dB)"""
    up = [np.repeat(c, 2) for c in ctl]
    y = np.convolve(fn(*up), _HB, 'same')
    return y[::2]


def saw(f, n=None, ph=0.0):
    n = n or len(f)
    f = _arr(f, n)
    if f.max() < 250:
        return _saw(f, ph % 1.0, SR)
    return _os2(lambda g: _saw(g, ph % 1.0, 2 * SR), f)


def pulse(f, n=None, pw=.5, ph=0.0):
    n = n or len(f)
    f, pw = _arr(f, n), _arr(pw, n)
    if f.max() < 250:
        return _pulse(f, pw, ph % 1.0, SR)
    return _os2(lambda g, w: _pulse(g, w, ph % 1.0, 2 * SR), f, pw)


def phase(f, n=None, ph=0.0):
    f = _arr(f, n or len(f))
    return TAU * (np.concatenate([[0.0], np.cumsum(f)[:-1]]) / SR + ph)


def sine(f, n=None, ph=0.0):
    return np.sin(phase(f, n, ph))


def tri(f, n=None, ph=0.0):
    """band-limited enough triangle (odd harmonics to 15)"""
    p = phase(f, n, ph)
    y = np.zeros(len(p))
    for k in range(1, 16, 2):
        y += (-1) ** ((k - 1) // 2) * np.sin(k * p) / k ** 2
    return y * 8 / np.pi ** 2


def harmonics(f, amps, n=None, ph=None):
    """additive tone with per-harmonic static amplitude, silent above 20 kHz"""
    p = phase(f, n)
    fm = np.max(f)
    y = np.zeros(len(p))
    for k, a in enumerate(amps, 1):
        if a and k * fm < 20000:
            y += a * np.sin(k * p + (ph[k - 1] if ph is not None else 0.0))
    return y


# ---------------------------------------------------------------- modal / strings
@njit(cache=True, fastmath=True)
def _modal(n, f, t60, a, ph, sr):
    y = np.zeros(n)
    for m in range(len(f)):
        if f[m] <= 0 or f[m] > .48 * sr or a[m] == 0:
            continue
        w = 2 * np.pi * f[m] / sr
        r = 10 ** (-3.0 / (t60[m] * sr))
        c, s = r * np.cos(w), r * np.sin(w)
        re, im = a[m] * np.cos(ph[m]), a[m] * np.sin(ph[m])
        k = min(n, int(t60[m] * sr * 1.7) + 1)
        for i in range(k):
            y[i] += im
            re, im = re * c - im * s, re * s + im * c
    return y


def modal(n, f, t60, a, ph=None):
    f = np.atleast_1d(np.asarray(f, float))
    t60 = np.broadcast_to(np.asarray(t60, float), f.shape).copy()
    a = np.broadcast_to(np.asarray(a, float), f.shape).copy()
    ph = np.zeros(len(f)) if ph is None else np.broadcast_to(np.asarray(ph, float), f.shape).copy()
    return _modal(int(n), f, t60, a, ph, SR)


@njit(cache=True, fastmath=True)
def _reson_bank(x, f, t60, a, sr):
    """excite a bank of decaying modes with a signal"""
    n = len(x)
    y = np.zeros(n)
    for m in range(len(f)):
        if f[m] <= 0 or f[m] > .48 * sr:
            continue
        w = 2 * np.pi * f[m] / sr
        r = 10 ** (-3.0 / (t60[m] * sr))
        a1, a2 = 2 * r * np.cos(w), -r * r
        g = a[m] * (1 - r) * 2.0
        y1 = y2 = x1 = x2 = 0.0
        for i in range(n):
            v = g * (x[i] - x2) + a1 * y1 + a2 * y2
            x2 = x1
            x1 = x[i]
            y2 = y1
            y1 = v
            y[i] += v
    return y


def reson_bank(x, f, t60, a):
    f = np.atleast_1d(np.asarray(f, float))
    t60 = np.broadcast_to(np.asarray(t60, float), f.shape).copy()
    a = np.broadcast_to(np.asarray(a, float), f.shape).copy()
    return _reson_bank(np.ascontiguousarray(x, dtype=float), f, t60, a, SR)


@njit(cache=True, fastmath=True)
def _string(exc, freq, t60, a, sr):
    """plucked/struck string loop: one-pole loss filter, 4-point Lagrange fractional delay.
    freq, t60 (s) and a (0 bright .. 0.9 dull) are per-sample, so slides, damping and hammer-ons work."""
    n = len(exc)
    N = 1
    while N < sr / 18.0:
        N *= 2
    buf = np.zeros(N)
    mask = N - 1
    w = 0
    lp = 0.0
    y = np.empty(n)
    for i in range(n):
        f = freq[i]
        om = 2 * np.pi * f / sr
        ai = a[i]
        c = np.cos(om)
        s = np.sin(om)
        pd = np.arctan2(ai * s, 1 - ai * c) / om
        mag = (1 - ai) / np.sqrt(1 - 2 * ai * c + ai * ai)
        g = 10 ** (-3.0 / (t60[i] * f)) / mag
        if g > .99995:
            g = .99995
        D = sr / f - pd
        k = int(np.floor(D)) - 1
        d = D - k
        x0 = buf[(w - k) & mask]
        x1 = buf[(w - k - 1) & mask]
        x2 = buf[(w - k - 2) & mask]
        x3 = buf[(w - k - 3) & mask]
        h0 = -(d - 1) * (d - 2) * (d - 3) / 6
        h1 = d * (d - 2) * (d - 3) / 2
        h2 = -d * (d - 1) * (d - 3) / 2
        h3 = d * (d - 1) * (d - 2) / 6
        v = h0 * x0 + h1 * x1 + h2 * x2 + h3 * x3
        lp = (1 - ai) * v + ai * lp
        out = g * lp + exc[i]
        buf[w] = out
        w = (w + 1) & mask
        y[i] = out
    return y


def string(exc, freq, t60, a):
    n = len(exc)
    exc = hp(exc, 25, 1)        # no DC into the loop: its DC mode hardly decays
    # index base: buf[w-k] is the sample written k steps ago, w itself is still empty
    return _string(np.ascontiguousarray(exc, dtype=float), _arr(freq, n), _arr(t60, n), _arr(a, n), SR)


# ---------------------------------------------------------------- space
def reverb_ir(rt, r, pre=.012, build=.012, er=8, er_len=.05, er_gain=.5, hi=9000, lo=120, ch=2, tail=1.0):
    """synthetic room: rt = {Hz: seconds} per octave, diffuse build-up, a few early reflections, unit energy"""
    fs = np.array(sorted(rt))
    ts = np.array([rt[f] for f in fs])
    n = secs(max(ts) * 1.15 + pre + build)
    t = tt(n)
    f = np.fft.rfftfreq(n, 1 / SR)
    lf = np.log2(np.maximum(f, 10))
    out = []
    for c in range(ch):
        y = np.zeros(n)
        for i, fc in enumerate(fs):
            # power-complementary crossfade between neighbouring control frequencies (bands are independent noise)
            c0 = np.log2(fc)
            up = np.clip((lf - c0) / (np.log2(fs[i + 1]) - c0), 0, 1) if i + 1 < len(fs) else np.zeros_like(lf)
            dn = np.clip((c0 - lf) / (c0 - np.log2(fs[i - 1])), 0, 1) if i else np.zeros_like(lf)
            w = np.cos(np.pi / 2 * np.maximum(up, dn))
            b = irfft(rfft(r.standard_normal(n)) * w, n)
            y += b * 10 ** (-3 * t / ts[i])
        ramp = 1 - np.exp(-np.maximum(t - pre, 0) / max(build, 1e-4))
        y *= ramp * (t >= pre) * tail
        y = lp(hp(y, lo, 1), hi, 1)
        y /= np.sqrt(np.sum(y ** 2)) + 1e-12
        for k in range(er):
            tk = pre * .6 + er_len * ((k + r.uniform(.2, .8)) / er) ** 1.3
            g = er_gain * (1 - .75 * k / er) * r.choice([-1, 1]) * r.uniform(.6, 1) / np.sqrt(er)
            j = secs(tk)
            m = 24
            b = lp(np.concatenate([[1.0], np.zeros(m - 1)]), r.uniform(2500, 8000), 1)
            if j + m < n:
                y[j:j + m] += g * b
        y /= np.sqrt(np.sum(y ** 2)) + 1e-12
        out.append(y)
    return out[0] if ch == 1 else np.stack(out)


def cconv(x, ir, wet=1.0, dry=0.0):
    """circular convolution: reverb for loops, the tail wraps to the start"""
    n = x.shape[-1]
    ir = np.atleast_2d(ir)
    w = np.zeros((ir.shape[0], n))
    for i in range(0, ir.shape[1], n):
        c = ir[:, i:i + n]
        w[:, :c.shape[1]] += c
    X = rfft(x, axis=-1)
    y = irfft(X * rfft(w, axis=-1), n, axis=-1)
    if y.shape[0] == 1 and x.ndim == 1:
        y = y[0]
    return wet * y + dry * (to_stereo(x) if y.ndim == 2 else x)


def conv(x, ir):
    """convolve mono/stereo with mono/stereo impulse response, keep the tail"""
    if ir.ndim == 1 and x.ndim == 1:
        return sg.oaconvolve(x, ir)
    x2, i2 = to_stereo(x), to_stereo(ir)
    return np.stack([sg.oaconvolve(x2[c], i2[c]) for c in (0, 1)])


def verb(x, ir, wet, dry=1.0, tail=True):
    y = conv(x, ir) * wet
    n = x.shape[-1]
    d = to_stereo(x) if y.ndim == 2 else x
    y[..., :n] += dry * d
    return y if tail else y[..., :n]


@njit(cache=True, fastmath=True)
def _delay2(xl, xr, dl, dr, fb, cross, lpc, hpc):
    n = len(xl)
    bl, br = np.zeros(dl + 1), np.zeros(dr + 1)
    yl, yr = np.zeros(n), np.zeros(n)
    il = ir = 0
    l1 = r1 = l2 = r2 = 0.0
    for i in range(n):
        a, b = bl[il], br[ir]
        l1 += lpc * (a - l1)
        r1 += lpc * (b - r1)
        l2 += hpc * (l1 - l2)
        r2 += hpc * (r1 - r2)
        a, b = l1 - l2, r1 - r2
        yl[i], yr[i] = a, b
        bl[il] = xl[i] + fb * ((1 - cross) * a + cross * b)
        br[ir] = xr[i] + fb * ((1 - cross) * b + cross * a)
        il += 1
        ir += 1
        if il >= dl:
            il = 0
        if ir >= dr:
            ir = 0
    return yl, yr


def echo(x, tl, tr, fb=.4, cross=1.0, lpf=4500, hpf=200):
    """stereo/ping-pong delay, returns the wet signal only"""
    x = to_stereo(x)
    a = 1 - np.exp(-TAU * lpf / SR)
    b = 1 - np.exp(-TAU * hpf / SR)
    return np.stack(_delay2(np.ascontiguousarray(x[0]), np.ascontiguousarray(x[1]),
                            secs(tl), secs(tr), fb, cross, a, b))


@njit(cache=True, fastmath=True)
def _vdelay(x, d):
    n = len(x)
    y = np.zeros(n)
    for i in range(n):
        p = i - d[i]
        k = int(np.floor(p))
        f = p - k
        if k - 1 >= 0 and k + 2 < n:
            a, b, c, e = x[k - 1], x[k], x[k + 1], x[k + 2]
            y[i] = b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - e + f * (3 * (b - c) + e - a)))
        elif 0 <= k < n:
            y[i] = x[k]
    return y


def vdelay(x, d_samples):
    """time-varying delay (cubic); also used for doppler and tape wobble"""
    return _vdelay(np.ascontiguousarray(x, dtype=float), _arr(d_samples, len(x)))


def chorus(x, rate=.6, depth=2.5, base=9, mix=.5, voices=2, r=None, periodic=0):
    """returns stereo; periodic = loop length in samples makes the LFO close"""
    x = to_stereo(x)
    n = x.shape[-1]
    t = tt(n)
    if periodic:
        rate = max(1, round(rate * periodic / SR)) * SR / periodic
    out = x * (1 - mix * .5)
    for v in range(voices):
        for c in (0, 1):
            ph = (v / voices + c * .25) * TAU
            d = (base + v * 2.7 + depth * np.sin(TAU * rate * (1 + (0 if periodic else .13 * v)) * t + ph)) * 1e-3 * SR
            out[c] += vdelay(x[c], d) * mix / np.sqrt(voices)
    return out


@njit(cache=True, fastmath=True)
def _phaser(x, fc, fb, stages, sr):
    n = len(x)
    y = np.empty(n)
    z = np.zeros(stages)
    last = 0.0
    for i in range(n):
        t = np.tan(np.pi * fc[i] / sr)
        c = (t - 1) / (t + 1)
        v = x[i] + fb * last
        for s in range(stages):
            o = c * v + z[s]
            z[s] = v - c * o
            v = o
        last = v
        y[i] = v
    return y


def phaser(x, f_lo=300, f_hi=1800, rate=.2, fb=.4, stages=6, mix=.5, ph=0.0):
    x = to_stereo(x)
    t = tt(x.shape[-1])
    o = []
    for c in (0, 1):
        m = .5 + .5 * np.sin(TAU * rate * t + ph + c * 1.2)
        o.append(x[c] * (1 - mix * .5) + mix * _phaser(np.ascontiguousarray(x[c]), f_lo * (f_hi / f_lo) ** m, fb, stages, SR))
    return np.stack(o)


@njit(cache=True, fastmath=True)
def _spring(x, delays, ap, stages, fb, lpc, sr):
    """dispersive spring: allpass-stretched feedback delay lines (gives the 'boing' chirps)"""
    n = len(x)
    y = np.zeros(n)
    for s in range(len(delays)):
        D = delays[s]
        buf = np.zeros(D)
        z1 = np.zeros((stages, 2))
        z2 = np.zeros((stages, 2))
        k = 0
        l = 0.0
        a = ap[s]
        for i in range(n):
            v = x[i] + fb * buf[k]
            # stretched first-order allpasses, unit delay replaced by z^-2
            for m in range(stages):
                o = a * v + z1[m, 1]
                nz = v - a * o
                z1[m, 1] = z1[m, 0]
                z1[m, 0] = nz
                v = o
            l += lpc * (v - l)
            y[i] += buf[k]
            buf[k] = -l
            k += 1
            if k >= D:
                k = 0
    return y / len(delays)


def spring(x, r=None, fb=.62, tone=3800, stages=70, delays=(.0335, .0391, .0437)):
    """mono spring-tank send, wet only"""
    d = np.array([secs(q) for q in delays], np.int64)
    ap = np.array([.62, .60, .64][:len(d)])
    y = _spring(np.ascontiguousarray(hp(x, 180, 2), dtype=float), d, ap, stages, fb,
                1 - np.exp(-TAU * tone / SR), SR)
    return hp(y, 150, 2)


# ---------------------------------------------------------------- dynamics and colour
@njit(cache=True, fastmath=True)
def _follow(x, att, rel):
    n = len(x)
    y = np.empty(n)
    e = x[0]
    for i in range(n):
        c = att if x[i] > e else rel
        e = x[i] + c * (e - x[i])
        y[i] = e
    return y


def follow(x, att=.005, rel=.1):
    """peak envelope follower on |x|"""
    v = np.max(np.abs(to_stereo(x)), axis=0) if x.ndim == 2 else np.abs(x)
    return _follow(np.ascontiguousarray(v), np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR)))


def compress(x, thr=-18, ratio=3, att=.01, rel=.12, knee=6, makeup=0.0, sc=None, mix=1.0, ret_gr=False):
    k = sc if sc is not None else x
    v = np.sqrt(np.mean(k ** 2, axis=0)) if k.ndim == 2 else np.abs(k)
    e = db(_follow(np.ascontiguousarray(v), np.exp(-1 / (.0015 * SR)), np.exp(-1 / (.02 * SR))) + 1e-9)
    o = e - thr
    gr = np.where(o <= -knee / 2, 0, np.where(o >= knee / 2, o * (1 - 1 / ratio),
                                              (o + knee / 2) ** 2 / (2 * knee) * (1 - 1 / ratio)))
    gr = _follow(np.ascontiguousarray(gr), np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR)))
    y = x * undb(makeup - gr)
    y = mix * y + (1 - mix) * x
    return (y, gr) if ret_gr else y


def duck(n, times, depth=.75, att=.004, hold=.03, rel=.22):
    """side-chain gain curve: dips at every time in `times` (seconds)"""
    m = secs(att + hold + rel * 3)
    t = tt(m)
    shape = np.where(t < att, t / att, np.where(t < att + hold, 1.0, np.exp(-(t - att - hold) / (rel / 2.2))))
    g = np.zeros(n)
    for q in times:
        a = secs(q - att)
        b0, b1 = max(a, 0), min(a + m, n)
        if b1 > b0:
            g[b0:b1] = np.maximum(g[b0:b1], shape[b0 - a:b1 - a])
    return 1 - depth * g


def sat(x, drive=1.5, bias=0.0, mix=1.0, os=4):
    """oversampled tanh with optional asymmetry; unity small-signal gain"""
    n = x.shape[-1]
    u = sg.resample_poly(x, os, 1, axis=-1) * drive
    y = (np.tanh(u + bias) - np.tanh(bias)) / drive / (1 - np.tanh(bias) ** 2)
    y = sg.resample_poly(y, 1, os, axis=-1)[..., :n]
    if bias:
        y = y - np.mean(y, axis=-1, keepdims=True)
    return mix * y + (1 - mix) * x


def crush(x, bits=8, rate=11025):
    k = SR / rate
    i = (np.floor(np.arange(x.shape[-1]) / k) * k).astype(int)
    q = 2 ** (bits - 1)
    return np.round(x[..., i] * q) / q


def true_peak(x, os=4):
    u = sg.resample_poly(x, os, 1, axis=-1)
    return float(np.max(np.abs(u)))


def limiter(x, ceil=-1.3, look=.004, rel=.09):
    """look-ahead limiter working on the 4x oversampled peak"""
    c = undb(ceil)
    n = x.shape[-1]
    u = np.abs(sg.resample_poly(x, 4, 1, axis=-1))
    if u.ndim == 2:
        u = u.max(0)
    u = u[:4 * n].reshape(n, 4).max(1) if len(u) >= 4 * n else np.abs(x).reshape(-1, n).max(0)
    if u.max() <= c:
        return x
    g = np.minimum(1, c / np.maximum(u, 1e-9))
    m = secs(look)
    h = minimum_filter1d(g, 2 * m + 1)
    h = 1 - _follow(np.ascontiguousarray(1 - h), 0.0, np.exp(-1 / (rel * SR)))
    h = uniform_filter1d(h, m | 1)
    h = np.minimum(h, 1)
    return x * h


def transient(x, punch=1.0, sustain=0.0):
    """simple transient designer (dB of extra attack / sustain)"""
    f, s = follow(x, .001, .03), follow(x, .02, .15)
    d = np.clip(db(f + 1e-6) - db(s + 1e-6), -12, 12)
    return x * undb(np.where(d > 0, d / 12 * punch * 6, d / 12 * -sustain * 6))


# ---------------------------------------------------------------- loudness (ITU-R BS.1770-4)
def _kweight(x):
    # high shelf + RLB high pass, coefficients derived for 44.1 kHz from the analogue prototypes
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = np.tan(np.pi * f0 / SR)
    Vh = 10 ** (G / 20)
    Vb = Vh ** 0.4996667741545416
    a0 = 1 + K / Q + K * K
    b = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0]
    a = [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    y = sg.lfilter(b, a, x, axis=-1)
    f0, Q = 38.13547087602444, 0.5003270373238773
    K = np.tan(np.pi * f0 / SR)
    a0 = 1 + K / Q + K * K
    return sg.lfilter([1, -2, 1], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0], y, axis=-1)


def loud_blocks(x, win=.4, hop=.1):
    """block energies (summed over channels; mono counts as one channel)"""
    y = _kweight(x if x.ndim == 2 else x[None])
    w, h = secs(win), secs(hop)
    if y.shape[1] < w:
        y = np.pad(y, ((0, 0), (0, w - y.shape[1])))
    c = np.cumsum(np.pad(np.sum(y ** 2, 0), (1, 0)))
    s = np.arange(0, y.shape[1] - w + 1, h)
    return (c[s + w] - c[s]) / w


def lufs(x):
    p = loud_blocks(x)
    l = -.691 + 10 * np.log10(np.maximum(p, 1e-12))
    p1 = p[l > -70]
    if not len(p1):
        return -99.0
    th = -.691 + 10 * np.log10(p1.mean()) - 10
    p2 = p[(l > -70) & (l > th)]
    return float(-.691 + 10 * np.log10(p2.mean()))


def lufs_m(x):
    """loudest 400 ms"""
    return float(-.691 + 10 * np.log10(max(loud_blocks(x, .4, .05).max(), 1e-12)))
