"""Building blocks for sound effects: grain clouds, engines, metal, glass, pass-bys, birds, insects."""
import numpy as np
from numba import njit

import dsp
from bank import loop_len
from dsp import (SR, TAU, bp, cconv, cyc, dec, eq, fade, hp, lp, modal, norm, pan, place, reson, rlfo, rng, sat,
                 secs, seg, shaped, svf, tt, undb, unit, white, wrap)


# ---------------------------------------------------------------- grains
@njit(cache=True, fastmath=True)
def _grains(n, st, f, t60, a, ph, att, ring, sr):
    y = np.zeros(n)
    for g in range(len(st)):
        if f[g] > .47 * sr:
            continue
        w = 2 * np.pi * f[g] / sr
        r = 10 ** (-3.0 / (t60[g] * sr))
        c, s = r * np.cos(w), r * np.sin(w)
        i0 = int(np.ceil(st[g]))
        re, im = a[g] * np.cos(ph[g]), a[g] * np.sin(ph[g])
        k = int(t60[g] * sr * 1.2) + 2
        na = att[g] * sr
        for i in range(k):
            j = i0 + i
            if j >= n:
                if not ring:
                    break
                j %= n
            if j >= 0:
                y[j] += im if i >= na else im * i / na
            re, im = re * c - im * s, re * s + im * c
    return y


def grains(n, st, f, t60, a, r, att=.0002, ring=False):
    """many decaying sinusoids; st in seconds, all arguments per grain. Short t60 = clicks, long = pings"""
    st = np.asarray(st, float) * SR
    m = len(st)
    b = lambda v: np.broadcast_to(np.asarray(v, float), m).copy()
    return _grains(int(n), st, b(f), b(t60), b(a), r.uniform(0, TAU, m), b(att), ring, SR)


def pareto(r, m, k=1.6, cap=12):
    """heavy-tailed grain sizes: many tiny, few big"""
    return np.minimum(r.pareto(k, m) + .15, cap)


def noise_hit(n, r, pts, t60, att=.001):
    x = shaped(n, r, pts) * dec(n, t60)
    k = max(1, secs(att))
    x[:k] *= np.linspace(0, 1, k)
    return x


def thump(n, f0, f1, t60, sweep=.03, drive=1.0, ph=0.0):
    """pitch-dropping sine, the body of kicks, doors and collisions"""
    t = tt(n)
    f = f1 + (f0 - f1) * np.exp(-t / sweep)
    y = np.sin(dsp.phase(f) + ph) * dec(n, t60)
    k = 40
    y[:k] *= np.linspace(0, 1, k)
    return np.tanh(y * drive) / np.tanh(drive) if drive > 1 else y


def plate_modes(r, m, lo, hi, skew=1.0):
    """random plate-like modes (constant modal density, optionally biased to the low end)"""
    return lo + (hi - lo) * np.sort(r.random(m)) ** skew


def metal(n, r, lo, hi, m, t_lo, t_hi, tilt=-.6, ph=True):
    """one struck piece of metal"""
    f = plate_modes(r, m, lo, hi, 1.4)
    t60 = t_hi * (t_lo / t_hi) ** ((f - lo) / (hi - lo)) * r.uniform(.6, 1.3, m)
    a = (f / lo) ** tilt * r.exponential(1, m)
    return modal(n, f, t60, a, r.uniform(0, TAU, m) if ph else None)


def crunch(n, r, times, amps, lo=120, hi=6500, per=7, t60=(.02, .16), tilt=-.5):
    """sheet metal being crushed: every micro-impact excites a few random modes"""
    m = len(times)
    st = np.repeat(times, per) + r.uniform(0, .0015, m * per)
    f = lo * (hi / lo) ** r.random(m * per)
    t = t60[1] * (t60[0] / t60[1]) ** (np.log(f / lo) / np.log(hi / lo)) * r.uniform(.5, 1.5, m * per)
    a = np.repeat(amps, per) * (f / lo) ** tilt * r.exponential(1, m * per)
    return grains(n, st, f, t, a, r)


def shards(n, r, times, amps, lo=2200, hi=12500, per=5, t60=(.03, .35)):
    """glass pieces: a few high, long, inharmonic modes each"""
    m = len(times)
    base = lo * (hi / lo) ** r.random(m)
    st = np.repeat(times, per)
    f = (base[:, None] * np.concatenate([np.ones((m, 1)), r.uniform(1.1, 3.2, (m, per - 1))], 1)).ravel()
    t = r.uniform(*t60, m * per) * np.clip(4000 / f, .25, 1.3)
    a = np.repeat(amps, per) * r.exponential(1, m * per) * np.clip(5000 / f, .2, 1.2)
    return grains(n, st, f, t, a, r, att=.0001)


# ---------------------------------------------------------------- engines
@njit(cache=True, fastmath=True)
def _firings(L, T, pos, amp, a, b, span):
    y = np.zeros(L)
    m = int(span / 720 * T)
    for k in range(len(pos)):
        p = pos[k]
        i0 = int(np.ceil(p))
        for i in range(m):
            u = (i0 + i - p) / T * 720
            y[(i0 + i) % L] += amp[k] * (1 - np.exp(-(u / a) ** 2)) * np.exp(-u / b)
    return y


@njit(cache=True, fastmath=True)
def _pipe(x, D, refl, lpc):
    n = len(x)
    y = np.zeros(n)
    k = int(D)
    f = D - k
    l = 0.0
    for i in range(n):
        v = 0.0
        if i - k - 1 >= 0:
            v = (1 - f) * y[i - k] + f * y[i - k - 1]
        l += lpc * (v - l)
        y[i] = x[i] + refl * l
    return y


def pipe(x, length, c=460, refl=-.5, tone=2000):
    """open-ended exhaust pipe as a delay line with an inverted, damped reflection (periodic signals)"""
    D = 2 * length / c * SR
    return cyc(lambda s: _pipe(s, D, refl, 1 - np.exp(-TAU * tone / SR)), x)


def engine(key, rpm, angles, dur=3.2, spread=.1, jit_a=.05, jit_t=1.0, off=2.5, rise=7, fall=45,
           pipes=((3.1, 480, -.5, 1600), (1.0, 420, -.5, 2600)), muff=480, direct=.25, turb=.35, turb_band=(250, 3500),
           intake=(300, 2.0, .35), intake_noise=.4, ticks=.05, tick_f=(2100, 3700, 5600), knock=0.0, knock_f=(700, 3200),
           whines=(), hiss=.03, wob=6.0, drive=1.3, radiate=140, runner=(.42, .13), target=None):
    """Four-stroke engine at constant speed, exactly one loop long. Works in crank degrees (720 per cycle).

    exhaust pulses (unequal cylinders, cycle-to-cycle jitter, turbulence noise) -> pipes -> muffler -> radiation,
    + intake resonance + valve-train ticks + diesel knock + accessory whine + ground reflections."""
    r = rng('engine', key)
    K = max(2, round(dur * rpm / 120))
    L = loop_len(K * 120 / rpm)
    T = L / K
    nc = len(angles)
    ca = 1 + spread * unit(r.standard_normal(nc)) if nc > 1 else np.ones(1)
    co = r.normal(0, off, nc) if nc > 1 else np.zeros(1)
    w = rlfo(L, r, 2.2) * wob
    ev = (np.arange(K)[:, None] * 720.0 + np.asarray(angles)[None] + co[None] + r.normal(0, jit_t, (K, nc))).ravel()
    am = (ca[None] * (1 + r.normal(0, jit_a, (K, nc)))).ravel()
    pos = ev / 720 * T
    pos = pos + w[(pos.astype(int)) % L] / 720 * T
    x = np.zeros(L)
    for c in range(nc):              # every cylinder has its own primary pipe: uneven pulses, half-order growl
        z = _firings(L, T, pos[c::nc], am[c::nc], rise, fall, min(700, fall * 9))
        x += pipe(z - z.mean(), runner[0] + runner[1] * ((c * 2) % nc if nc > 2 else c), 520, -.45, 5200)
    env = _firings(L, T, pos, am, rise * 1.5, fall * 1.4, min(700, fall * 10))
    x -= x.mean()
    tn = unit(cyc(lambda s: bp(s, *turb_band, 1), white(L, r))) * env / env.max()
    e = x / dsp.rms(x) + turb * tn / dsp.rms(tn)
    for ln, c, rf, tn_ in pipes:
        e = pipe(e, ln, c, rf, tn_)
    e = cyc(lambda s: lp(s, muff, 2) + direct * s, e)
    e = unit(cyc(lambda s: hp(s, radiate, 1), e))
    y = e
    if intake:
        f, q, g = intake
        z = np.roll(x, int(T / 2)) / dsp.rms(x)
        zn = white(L, r) * np.roll(env, int(T / 2)) / env.max()
        z = cyc(lambda s: reson(s, f, q) + .5 * reson(s, f * 2.3, q), z + intake_noise * zn / dsp.rms(zn))
        y = y + g * unit(z)
    if ticks:
        p = np.concatenate([pos + T * d / 720 + r.normal(0, T * .002, len(pos)) for d in (150, 372)])
        q = np.repeat(p, 4) / SR
        f = (np.array(tick_f + (tick_f[-1] * 1.4,))[None] * r.uniform(.9, 1.1, (len(p), 4))).ravel()
        z = grains(L, q, f, r.uniform(.004, .012, len(q)), np.repeat(r.uniform(.3, 1, len(p)), 4) * r.uniform(.4, 1, len(q)), r, ring=True)
        y = y + ticks * unit(z)
    if knock:
        q = np.repeat(pos, 9) / SR + r.uniform(0, .0012, len(pos) * 9)
        f = knock_f[0] * (knock_f[1] / knock_f[0]) ** r.random(len(q))
        base = np.tile(knock_f[0] * (knock_f[1] / knock_f[0]) ** np.linspace(0, 1, 9), len(pos))
        f = .75 * base + .25 * f
        a = np.repeat(am * r.uniform(.55, 1.3, len(am)), 9) * r.uniform(.3, 1, len(q))
        z = grains(L, q, f, r.uniform(.006, .02, len(q)), a, r, ring=True)
        y = y + knock * unit(z)
    t = np.arange(L) / L
    for order, g, *fm in whines:       # order relative to crank revolutions
        m = max(1, round(order * 2 * K))
        d = (fm[0] if fm else .3)
        z = np.sin(TAU * m * t + d * rlfo(L, r, 5)) * (1 + .25 * rlfo(L, r, 8))
        y = y + g * unit(z)
    if hiss:
        y = y + hiss * unit(cyc(lambda s: bp(s, 1500, 9000, 1), white(L, r))) * (.7 + .3 * env / env.max())
    # ground and body reflections
    y = y + .32 * cyc(lambda s: lp(s, 2500, 1), np.roll(y, secs(.0031))) - .2 * cyc(lambda s: lp(s, 1600, 1), np.roll(y, secs(.0077)))
    y *= 1 + .02 * rlfo(L, r, 3)
    if drive > 1:
        y = unit(y)
        y = cyc(lambda s: sat(s * .5, drive, .12), y)
    if target:
        y = dsp.tone_match(y, target, 12, loop=True)
    return unit(y - y.mean())


def ring_read(src, rate, n, start=0.0):
    """play a loop with a time-varying speed (linear-phase-free cubic interpolation)"""
    p = start + np.concatenate([[0], np.cumsum(rate)[:-1]])
    L = len(src)
    k = np.floor(p).astype(np.int64)
    f = p - k
    a, b, c, d = src[(k - 1) % L], src[k % L], src[(k + 1) % L], src[(k + 2) % L]
    return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))


def passby(r, dur, speed=13.0, dist=10.0, src=None, tone=.5, tyre=1.0, side=1, bright=0.0, rate=1.0):
    """a vehicle driving past, stereo: 1/r level, pan, doppler, ground-reflection comb, air absorption"""
    n = secs(dur)
    t = tt(n) - dur / 2
    x = speed * t
    d = np.sqrt(x ** 2 + dist ** 2)
    vr = speed * x / d
    dop = 1 / (1 + vr / 343)
    g = (dist / d) ** 1.15
    z = tyre * shaped(n, r, [(30, -26), (120, -12), (300, -6), (700, 0), (1100, 0), (2200, -8), (5000, -20), (12000, -34)])
    if src is not None:
        z = z + tone * ring_read(src, dop * rate, n, r.integers(0, len(src)))
    tau = np.clip(.0018 * dist / d, .0001, .002) * SR + 1
    z = z + .55 * dsp.vdelay(z, tau)
    z = svf(z, np.clip(9000 * (dist / d) ** .55 * 2 ** bright, 300, 16000), .6, 'lp')
    p = side * np.clip(x / d, -1, 1) * .85
    w = np.sin(np.linspace(0, np.pi, n)) ** .6
    return pan(z * g * w, p)


# ---------------------------------------------------------------- creatures
def chirp(dur, fpts, apts=None, h=(1, .12, .03), r=None, rough=0.0):
    """whistled note: fpts/apts = [(0..1, value)...]"""
    n = secs(dur)
    u = np.linspace(0, 1, n)
    f = np.interp(u, [p[0] for p in fpts], [p[1] for p in fpts])
    k = max(3, n // 60)
    f = np.convolve(np.pad(f, k, 'edge'), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), 'valid')[:n]
    a = np.sin(np.pi * u) ** .6 if apts is None else np.interp(u, [p[0] for p in apts], [p[1] for p in apts])
    if r is not None and rough:
        f = f * (1 + rough * lp(r.standard_normal(n), 180, 1) * 4)
    ph = dsp.phase(f)
    y = sum(g * np.sin(k_ * ph) for k_, g in enumerate(h, 1) if k_ * f.max() < 19000)
    return fade(y * a, .003, .006)


def bird(kind, r):
    """one phrase of an individual bird, mono"""
    if kind == 'sparrow':
        out = np.zeros(secs(2.6))
        t = 0.0
        b = r.uniform(3200, 3900)
        for _ in range(r.integers(4, 8)):
            k = r.uniform(.94, 1.06)
            up = r.uniform(1.25, 1.5)
            y = chirp(r.uniform(.07, .12), [(0, b * k), (.3, b * up * k), (.65, b * 1.12 * k), (1, b * .85 * k)],
                      [(0, 0), (.15, 1), (.5, .55), (.7, .9), (1, 0)], (1, .2, .06))
            place(out, y, secs(t), r.uniform(.6, 1))
            t += r.uniform(.2, .42)
        return out
    if kind == 'bulbul':
        out = np.zeros(secs(1.5))
        b = r.uniform(1750, 2150)
        t = 0.0
        shape = [(1.0, 1.18, .10), (1.32, 1.12, .12), (.95, 1.05, .08), (1.22, .92, .17), (1.05, 1.3, .12)]
        for lo, hi, d in shape[:r.integers(4, 6)]:
            y = chirp(d, [(0, b * lo), (.4, b * hi), (1, b * (lo + hi) / 2.1)], None, (1, .16, .05))
            place(out, y, secs(t), r.uniform(.75, 1))
            t += d + r.uniform(.035, .08)
        return out
    if kind == 'dove':
        out = np.zeros(secs(2.2))
        t = 0.0
        b = r.uniform(540, 620)
        for k, d, g in ((.95, .11, .5), (1.0, .13, .8), (1.12, .22, 1), (1.05, .2, .9), (.94, .24, .6)):
            y = chirp(d, [(0, b * k * .93), (.3, b * k), (1, b * k * .95)], None, (1, .1, .03))
            y *= 1 + .25 * np.sin(TAU * 27 * tt(len(y)))
            place(out, y, secs(t), g)
            t += d + .07
        return out
    if kind == 'crow':
        out = np.zeros(secs(2.4))
        t = 0.0
        for _ in range(r.integers(2, 4)):
            d = r.uniform(.28, .4)
            n = secs(d)
            f = np.interp(np.linspace(0, 1, n), [0, .25, 1], [430, 520, 400]) * (1 + .05 * lp(r.standard_normal(n), 90, 1) * 5)
            y = dsp.saw(f) + .5 * r.standard_normal(n)
            y = reson(y, 1250, 3) + .8 * reson(y, 1750, 4) + .4 * reson(y, 2900, 4)
            place(out, fade(y * np.sin(np.linspace(0, np.pi, n)) ** .5, .02, .06), secs(t), r.uniform(.8, 1))
            t += d + r.uniform(.22, .4)
        return norm(out)
    raise ValueError(kind)


def crickets(L, r, f=4700, chirps=2.6, pulses=4, prate=34, jitter=.01):
    """field cricket: groups of short pure pulses, circular buffer"""
    out = np.zeros(L)
    m = max(1, round(chirps * L / SR))
    for i in range(m):
        t0 = (i + r.normal(0, jitter * 3)) / m * L
        g = r.uniform(.8, 1)
        for p in range(pulses):
            d = .016
            y = chirp(d, [(0, f * 1.012), (1, f * .985)], [(0, 0), (.25, 1), (.7, .8), (1, 0)], (1, .05))
            wrap(out, y, t0 + p / prate * SR, g * (.5 + .5 * min(1, (p + 1) / 2)))
    return out


def trill(L, r, f=2900, rate=43):
    """tree cricket: continuous soft trill"""
    m = round(rate * L / SR)
    t = np.arange(L) / L
    c = round(f * L / SR)
    a = np.maximum(0, np.sin(TAU * m * t)) ** 1.5
    return np.sin(TAU * c * t + .8 * rlfo(L, r, 3)) * a * (1 + .15 * rlfo(L, r, 2))
