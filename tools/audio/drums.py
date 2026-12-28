"""Drum synthesis: membranes, bells, shakers, protest percussion, Middle-Eastern hand drums, acoustic and electronic kits.

Every function returns one mono hit; `v` = velocity 0..1 also changes the tone, `r` adds stroke-to-stroke variation.
"""
import numpy as np
from numba import njit

import dsp
import fx
from dsp import SR, TAU, bp, dec, eq, fade, hp, lp, modal, norm, place, reson, sat, secs, seg, shaped, tt, white

J = np.array([1, 1.594, 2.136, 2.296, 2.653, 2.918, 3.156, 3.501, 3.600, 3.652, 4.060, 4.154])   # ideal membrane


@njit(cache=True, fastmath=True)
def _bent(n, f, t60, a, ph, b, tau, sr):
    """decaying partials whose common pitch falls by factor b with time constant tau"""
    y = np.zeros(n)
    m = len(f)
    p = ph.copy()
    r = np.empty(m)
    g = a.copy()
    for k in range(m):
        r[k] = 10 ** (-3.0 / (t60[k] * sr))
    e = 1.0
    d = np.exp(-1.0 / (tau * sr))
    for i in range(n):
        s = 1.0 + b * e
        e *= d
        v = 0.0
        for k in range(m):
            v += g[k] * np.sin(p[k])
            p[k] += 2 * np.pi * f[k] * s / sr
            g[k] *= r[k]
        y[i] = v
    return y


def membrane(n, f0, t60, amps, r, ratios=J, bend=.06, tau=.03, damp=.8, var=.12):
    """struck head: amps per mode, higher modes decay faster (damp = exponent)"""
    m = min(len(amps), len(ratios))
    q = np.asarray(ratios[:m]) * (1 + r.normal(0, .004, m))
    a = np.asarray(amps[:m], float) * np.exp(r.normal(0, var, m))
    return _bent(int(n), f0 * q, t60 / q ** damp, a, np.zeros(m), bend, tau, SR)


def click(n, r, lo, hi, t60, att=.0002):
    x = bp(white(n, r), lo, hi, 1) * dec(n, t60)
    k = max(2, secs(att))
    x[:k] *= np.linspace(0, 1, k)
    return x


# ---------------------------------------------------------------- street samba
def surdo(f0, v, r, open_=True):
    n = secs(1.1 if open_ else .35)
    y = membrane(n, f0, .95 if open_ else .20, (1, .30 * v, .16 * v, .22 * v, .10 * v, .08 * v), r, (1, 1.52, 2.02, 2.24, 2.62, 3.0), .10 * v, .035, 1.0)
    y += .42 * v * lp(click(n, r, 90, 900, .035), 700, 1) + .10 * v * click(n, r, 700, 2600, .012)
    y += .10 * modal(n, [f0 * 3.7, f0 * 5.1], [.08, .06], [v, .6 * v])
    return np.tanh(1.3 * y) * v


def caixa(v, r, f0=228, buzz=False):
    n = secs(.30)
    y = .55 * membrane(n, f0, .13, (.9, .7, .4, .5, .3, .2), r, bend=.04)
    w = shaped(n, r, [(400, -20), (1400, -6), (3200, 0), (6500, -1), (11000, -5), (16000, -14)])
    y += w * .33 * dec(n, .10 + .09 * v) * (1 + .4 * np.sin(TAU * f0 * tt(n)))
    y += .7 * v * click(n, r, 1800, 9000, .010)
    if buzz:
        y = y + .6 * dsp.fdelay(y, secs(.022)) + .4 * dsp.fdelay(y, secs(.041))
    return y * v ** 1.2


def repinique(v, r, stroke='open', f0=292):
    n = secs(.42)
    if stroke == 'open':
        y = membrane(n, f0, .30, (1, .7, .45, .35, .25, .2, .15, .1), r, bend=.05) + .5 * click(n, r, 900, 5000, .010)
    elif stroke == 'rim':
        y = .6 * membrane(n, f0, .22, (.6, .9, .7, .6, .5, .4, .4, .3), r, bend=.03) + .8 * click(n, r, 1500, 8000, .010)
        y += .35 * modal(n, [1180, 1910, 2870, 4100], [.09, .07, .05, .03], [1, .8, .6, .4])
    else:                                      # hand slap
        y = .7 * membrane(n, f0 * 1.06, .10, (.5, .8, .8, .7, .6, .5, .5, .4), r, bend=.03) + .7 * click(n, r, 700, 4200, .022)
    return y * v


def tamborim(v, r, f0=770):
    n = secs(.16)
    y = membrane(n, f0, .075, (1, .75, .5, .4, .3, .2), r, bend=.05, damp=.5) + 1.0 * click(n, r, 1700, 9500, .012)
    return y * v


def agogo(v, r, hi=True):
    n = secs(.6)
    f = (958 if hi else 716) * (1 + r.normal(0, .001))
    y = modal(n, f * np.array([1, 1.49, 2.74, 3.96, 5.42, 7.1]), [.34, .20, .22, .15, .10, .07], np.array([1, .28, .62, .40, .26, .16]) * r.uniform(.85, 1.15, 6))
    return (y + .22 * click(n, r, 2500, 9000, .006)) * v * .5


def shaker(v, r, lo=5200, hi=13500, att=.018, t60=.055, grain=True):
    n = secs(att + .10)
    e = seg([(0, 0), (att * .6, .35), (att, 1)], n) * np.where(tt(n) < att, 1, 10 ** (-3 * (tt(n) - att) / t60))
    x = bp(white(n, r), lo, hi, 2)
    if grain:
        x = x * (.55 + .9 * np.abs(lp(white(n, r), 900, 1)) * 4)
    return x * e * v, secs(att)


def pan_hit(v, r, size=1.0):
    n = secs(.45)
    m = 16
    f = np.sort(r.uniform(380, 4600, m)) / size
    y = modal(n, f, .26 * (500 / f) ** .5, r.exponential(1, m) * (f / f[0]) ** -.3, r.uniform(0, TAU, m))
    return (norm(y) + .5 * click(n, r, 1200, 7000, .008)) * v * .6


# ---------------------------------------------------------------- Middle-Eastern hand drums
def darbuka(stroke, v, r, f0=94.0, tone=1.0):
    """goblet drum. doum = centre, tek / ka = rim fingers, sak = damped slap, pop = finger-tone in between"""
    if stroke == 'doum':
        n = secs(.62)
        y = membrane(n, f0 * tone, .42, (1, .10, .05, .16, .04, .03, .02, .07), r, (1, 2.55, 3.55, 4.15, 4.9, 5.6, 6.2, 7.0), .16 * v, .018, .9)
        y += .20 * v * modal(n, [f0 * 2.02 * tone], [.12], [1])
        y += .34 * v * lp(click(n, r, 180, 1500, .018), 1300, 1) + .05 * click(n, r, 2000, 7000, .008)
        return np.tanh(1.25 * y) * v
    if stroke in ('tek', 'ka'):
        n = secs(.36)
        k = 1.0 if stroke == 'tek' else .93
        f = 402 * tone * k * np.array([1, 1.50, 1.93, 2.43, 2.98, 3.62, 4.4, 5.3, 6.5, 8.0, 10.1, 12.7])
        a = np.array([.55, 1, .85, .62, .60, .50, .42, .36, .30, .22, .15, .09]) * np.exp(r.normal(0, .18, 12))
        if stroke == 'ka':
            a *= np.exp(-np.arange(12) * .10)
        t = np.array([.20, .16, .15, .12, .11, .09, .08, .065, .055, .045, .035, .03]) * (1.0 if stroke == 'tek' else .8)
        y = _bent(n, f, t, a, np.zeros(12), .02 * v, .01, SR) * .5
        y += .55 * v * click(n, r, 2400, 11000, .007) + .25 * v * click(n, r, 900, 3000, .012)
        return y * v * .75
    if stroke == 'sak':
        n = secs(.20)
        f = 430 * tone * np.array([1, 1.6, 2.2, 3.1, 4.2, 5.6])
        y = modal(n, f, np.array([.055, .05, .045, .035, .03, .02]), np.array([.7, 1, .9, .7, .5, .3]) * np.exp(r.normal(0, .2, 6)))
        y = .4 * y + .9 * click(n, r, 700, 5200, .028) + .5 * v * click(n, r, 2500, 9000, .008)
        return y * v * .8
    if stroke == 'pop':
        n = secs(.36)
        y = membrane(n, 188 * tone, .16, (1, .5, .3, .3, .2), r, bend=.05) + .3 * click(n, r, 800, 4000, .008)
        return y * v * .7
    raise ValueError(stroke)


def riq(stroke, v, r):
    """small tambourine: head tone plus cymbal pairs that keep rattling for a moment"""
    n = secs(.42)
    y = np.zeros(n)
    if stroke in ('doum', 'tek'):
        f = 205 if stroke == 'doum' else 520
        y += .55 * membrane(n, f, .18 if stroke == 'doum' else .08, (1, .6, .5, .4, .3, .2), r, bend=.05) * (1 if stroke == 'doum' else .7)
        y += .25 * click(n, r, 900, 5000, .008)
    base = np.array([4300, 5150, 6020, 6900, 7850, 9300, 10900, 12600.])
    k = 7 if stroke != 'shake' else 5
    st = np.sort(r.exponential(.012 if stroke != 'shake' else .016, k))
    f = np.tile(base, k) * r.uniform(.985, 1.015, 8 * k)
    a = np.repeat(np.exp(-st / .028) * r.uniform(.5, 1, k), 8) * r.uniform(.4, 1, 8 * k)
    y += .10 * fx.grains(n, np.repeat(st, 8), f, r.uniform(.05, .13, 8 * k), a, r)
    return y * v


def frame_drum(stroke, v, r, f0=66):
    """big daf / bendir with a light buzz, for the cinematic cues"""
    n = secs(1.3)
    if stroke == 'doum':
        y = membrane(n, f0, .85, (1, .42, .26, .30, .20, .16, .12, .1), r, bend=.09 * v, tau=.04, damp=1.0)
        y += .30 * v * lp(click(n, r, 150, 1800, .03), 1500, 1)
        bz = bp(np.tanh(6 * y) - 2 * y, 900, 4200, 1) * dec(n, .30)
        return np.tanh(1.2 * (y + .05 * bz)) * v
    y = .5 * membrane(n, f0 * 3.3, .16, (1, .9, .8, .6, .5, .4, .3), r, bend=.03) + .6 * click(n, r, 900, 6500, .016)
    return y * v * .7


def big_drum(v, r, f0=52, t=1.6):
    """taiko-like ensemble hit, three players"""
    n = secs(t + .3)
    y = np.zeros(n)
    for k in range(3):
        q = membrane(n - 900, f0 * (1 + .035 * (k - 1)), t * r.uniform(.8, 1), (1, .5, .34, .36, .24, .2, .16, .12), r, bend=.16 * v, tau=.045, damp=1.15)
        q += .55 * v * lp(click(n - 900, r, 120, 2400, .045), 1900, 1) + .18 * v * click(n - 900, r, 1500, 6000, .012)
        place(y, q, r.integers(0, 700), .5)
    return np.tanh(1.5 * y) * v


def clap(v, r, people=1, lo=900, hi=2600):
    n = secs(.35)
    y = np.zeros(n)
    for _ in range(people):
        f = r.uniform(lo, hi)
        t = r.uniform(0, .022 if people > 1 else .002)
        q = fx.grains(n, np.full(5, t) + r.uniform(0, .0008, 5), f * np.array([1, 1.4, 1.95, 2.9, 4.2]), r.uniform(.012, .03, 5), np.array([1, .8, .6, .4, .2]), r)
        y += q * r.uniform(.6, 1)
    return y / np.sqrt(people) * v


# ================================================================ acoustic kit
def cymbal(n, r, lo, hi, modes, t_lo, t_hi, build=.03, tilt=0.0, stick=.5, noise=.25):
    """dense inharmonic plate: highs bloom a little later than the stroke and die first"""
    f = lo * (hi / lo) ** (r.random(modes) ** .75)
    t60 = t_lo * (t_hi / t_lo) ** (np.log(f / lo) / np.log(hi / lo)) * r.uniform(.7, 1.3, modes)
    a = (f / 3000.0) ** tilt * r.exponential(1, modes)
    y = modal(n, f, t60, a, r.uniform(0, TAU, modes)) / np.sqrt(modes)
    b = 1 - .75 * np.exp(-tt(n) / build)
    y = lp(y, 2500, 1) + (y - lp(y, 2500, 1)) * b
    nz = shaped(n, r, [(lo, -20), (3000, -4), (7000, 0), (12000, -3), (17000, -12)]) * dec(n, t_hi * .9) * b * noise
    return y + nz + stick * click(n, r, 2500, 11000, .010)


def hat(v, r, open_=0.0, foot=False):
    """open_: 0 closed .. 1 fully open"""
    t = .045 + .035 * v + open_ * .55
    n = secs(min(1.1, t * 1.5 + .05))
    y = cymbal(n, r, 2600, 15000, 90, t * .9, t, .004, .25, .55 * v, .9)
    y = hp(y, 4200 if not foot else 2600, 2)
    return y * (.45 + .55 * v) * v * (.55 if foot else 1.0) * .42


def ride(v, r, bell_=False):
    n = secs(2.4)
    y = .55 * cymbal(n, r, 420, 13500, 170, 2.6, 1.0, .05, -.05, .9, .20)
    k = (712, 1123, 1784, 2530, 3380) if bell_ else (2480, 3120, 4210, 5480, 6930)
    y += (.40 if bell_ else .22) * modal(n, np.array(k) * r.uniform(.995, 1.005, 5), [1.1, .8, .6, .45, .35], [1, .8, .7, .5, .4], r.uniform(0, 6, 5))
    return hp(y, 320, 1) * v * .45


def crash(v, r, size=1.0):
    n = secs(2.8)
    return hp(cymbal(n, r, 330 / size, 14500, 240, 2.6, 1.15, .035, .10, .5, .55), 260, 1) * v * .60


def kick(v, r, f0=54, f1=125, t60=.28, beater=.5, dry=.6):
    """miked bass drum: pitch drop, shell, felt beater"""
    n = secs(.55)
    t = tt(n)
    y = np.sin(dsp.phase(f0 + (f1 - f0) * np.exp(-t / .020))) * dec(n, t60 + .06)
    y += .28 * membrane(n, f0 * 1.75, .13, (1, .6, .4, .3), r, bend=.08)
    y += beater * v * (1.3 * lp(click(n, r, 1200, 5200, .012), 5200, 1) + .5 * click(n, r, 250, 1200, .018))
    return np.tanh(1.5 * y) * (.35 + .65 * v) * v ** .5


def snare(v, r, f0=186, wires=1.0, ring=1.0, tone=1.0):
    n = secs(.48)
    y = .62 * membrane(n, f0, .17 * ring, (1, .75, .42, .5, .3, .24, .18, .12), r, bend=.07 * v, tau=.012, damp=.7)
    w = shaped(n, r, [(250, -20), (900, -7), (2200, -1), (4500, 0), (8000, -3), (12000, -9), (17000, -20)])
    e = .75 * dec(n, .17 + .07 * v) + .25 * dec(n, .33)
    y += wires * .34 * w * e * (.45 + .75 * v)
    y += .85 * v * tone * click(n, r, 1600, 9500, .0085) + .3 * v * click(n, r, 500, 1600, .012)
    return np.tanh(1.25 * y) * v ** 1.15


def rimshot(v, r):
    n = secs(.25)
    y = modal(n, np.array([412, 835, 1690, 2450, 3620]) * r.uniform(.99, 1.01, 5), [.06, .05, .04, .03, .02], [.5, 1, .9, .5, .3]) + .6 * click(n, r, 1500, 8000, .006)
    return y * v * .7


def tom(v, r, f0=110, t60=.42):
    n = secs(.85)
    y = membrane(n, f0, t60, (1, .48, .28, .32, .2, .15, .1), r, bend=.12 * v, tau=.03, damp=1.0)
    y += .55 * v * click(n, r, 500, 4200, .014) + .15 * lp(white(n, r), 700, 1) * dec(n, .12)
    return np.tanh(1.35 * y) * v


def brush_swirl(dur, v, r):
    """one stirring stroke on the snare"""
    n = secs(dur)
    x = shaped(n, r, [(300, -14), (1200, -4), (3000, 0), (6000, -3), (11000, -12)])
    u = np.linspace(0, 1, n)
    e = np.sin(np.pi * u ** .8) ** 1.3
    return x * e * (1 + .3 * lp(white(n, r), 60, 1) * 6) * v * .16


def brush_tap(v, r):
    n = secs(.22)
    y = .35 * membrane(n, 192, .10, (1, .6, .4, .3), r) + 1.0 * shaped(n, r, [(300, -10), (1300, -2), (3500, 0), (7000, -4), (12000, -14)]) * dec(n, .075) * .55
    y[:60] *= np.linspace(0, 1, 60)
    return y * v * .8


# ================================================================ electronic kit
def kick_909(v, r, f0=49, f1=235, t60=.38, sweep=.028, drive=2.4, click_=.35):
    n = secs(.6)
    t = tt(n)
    f = f0 + (f1 - f0) * np.exp(-t / sweep) + 420 * np.exp(-t / .003)
    y = np.sin(dsp.phase(f)) * np.where(t < .05, 1, 10 ** (-3 * (t - .05) / t60))
    y = np.tanh(drive * y) / np.tanh(drive) + click_ * click(n, r, 1800, 9000, .005)
    return fade(y, .0004, .05) * v


def _sq6(n, r, k=1.0):
    t = tt(n)
    f = np.array([205.3, 304.4, 369.6, 522.7, 540.0, 800.0]) * k * 1.72
    return sum(np.sign(np.sin(TAU * q * t + r.uniform(0, TAU))) for q in f) / 6


def hat_e(v, r, open_=False, k=1.0, t60=None):
    t60 = t60 or (.34 if open_ else .055)
    n = secs(t60 * 1.25 + .02)
    y = .6 * bp(_sq6(n, r, k), 6500, 15500, 2) + .5 * hp(white(n, r), 7500, 2) * .5
    return fade(y * dec(n, t60), .0005, .004) * v


def clap_e(v, r):
    n = secs(.42)
    y = np.zeros(n)
    for q, g in ((0, .7), (.0105, .8), (.0215, .9), (.031, 1.0)):
        place(y, white(n, r) * dec(n, .028 if q < .03 else .17) * g, secs(q))
    y = bp(y, 850, 4200, 1) + .7 * reson(y, 1250, 1.6)
    return y * v * .5


def snare_e(v, r, f0=188):
    n = secs(.35)
    y = fx.thump(n, f0 * 1.7, f0, .12, .012) * .7 + .45 * shaped(n, r, [(500, -14), (2500, -1), (6000, 0), (12000, -5)]) * dec(n, .19)
    return np.tanh(1.5 * y) * v


def rim_e(v, r):
    n = secs(.08)
    return (modal(n, [1667, 455, 820], [.03, .028, .025], [1, .6, .4]) + .3 * click(n, r, 2000, 8000, .003)) * v * .7


def snap(v, r):
    n = secs(.22)
    y = reson(white(n, r), 1650, 3.5) * dec(n, .05) + .6 * reson(white(n, r), 2700, 4) * dec(n, .035) + .5 * click(n, r, 1500, 7000, .004)
    return y * v


def riser(dur, r, f0=300, f1=9000, tone=True):
    n = secs(dur)
    u = np.linspace(0, 1, n)
    y = svf_noise(n, r, f0 * (f1 / f0) ** u, 1.4)
    if tone:
        y = y + .25 * dsp.saw(np.interp(u, [0, 1], [110, 660]))
    return y * u ** 1.8


def svf_noise(n, r, f, q):
    return dsp.svf(white(n, r), f, q, 'bp')


def crackle(n, r, dens=9.0, level=1.0):
    """vinyl surface: hiss, dust ticks, a few pops"""
    m = int(dens * n / SR)
    st = r.random(m) * n / SR
    y = .9 * fx.grains(n, st, r.uniform(900, 5200, m), r.uniform(.0008, .003, m), fx.pareto(r, m, 1.4, 8), r)
    m2 = max(1, int(.5 * n / SR))
    y += 1.6 * fx.grains(n, r.random(m2) * n / SR, r.uniform(300, 900, m2), r.uniform(.004, .009, m2), r.uniform(1, 3, m2), r)
    return level * (.05 * y + .010 * shaped(n, r, [(60, 0), (200, -4), (1000, -6), (5000, 0), (12000, -4)]))
