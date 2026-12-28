"""Stage 5, the fighting system, part 3: grown-up voices without words, built from nothing: vocal folds -> throat, mouth and nose.

    python sfx_voice.py [names]

folds : one pressure pulse per cycle, each a little different (jitter, shimmer, every second one weaker, or plain chaos)
throat: eight moving resonances; men 17 cm, women 14.6 cm long, so nobody sounds like a child
"""
import sys

import numpy as np
from numba import njit
from scipy import signal as sg

import crowd
import dsp
from bank import loop_len, write_index
from dsp import SR, TAU, cconv, conv, cyc, eq, fade, hp, lp, norm, place, reson, rlfo, rng, sat, secs, shaped, svf, tt, unit, wrap
from fx import noise_hit, thump
from sfx_guns import P, R, air, registry

MAKE, SOUNDS, sound = registry()
OS = 4
#            F1   F2    F3    how much of the sound goes through the nose
VOWEL = {'a': (760, 1220, 2520, 0), 'A': (880, 1330, 2620, 0), 'V': (640, 1180, 2420, 0), 'e': (500, 1400, 2440, 0), 'o': (560, 880, 2430, 0),
         'u': (360, 900, 2280, 0), 'E': (570, 1750, 2520, 0), 'I': (330, 2150, 2900, 0), 'n': (290, 1080, 2250, 1), 'm': (260, 1000, 2150, 1)}


@njit(cache=True)
def _folds(f0, oq, jit, shim, sub, chaos, rnd, sr):
    n = len(f0)
    y, op = np.zeros(n), np.zeros(n)
    p, k = 0.0, 0
    while p < n - 4:
        i = int(p)
        f = f0[i]
        odd = k % 2
        q = rnd[k % len(rnd)]
        T = sr / f * (1 + jit[i] * q[0] + sub[i] * .05 * (1 if odd else -1) + chaos[i] * .30 * q[1])
        T = min(max(T, sr / f * .45), sr / f * 1.9)
        a = max(0.0, (1 + shim[i] * q[2]) * (1 - .75 * sub[i] * odd) * (1 + chaos[i] * .7 * q[3]))
        Te = oq[i] * T
        i0 = int(np.ceil(p))
        for j in range(int(Te) + 2):
            t = (i0 + j - p) / Te
            if t >= 1 or i0 + j >= n:
                break
            y[i0 + j] += a * (2 * t - 3 * t * t)
            op[i0 + j] = 6.75 * a * (t * t - t * t * t)
        p += T
        k += 1
    return y, op


def line(pts, n):
    t, v = np.array(pts, float).T if np.ndim(pts) == 2 else (np.array([0.0]), np.array([float(pts)]))
    return np.interp(np.arange(n) / SR, t, v)


def shout(x, drive=2.0, g=.16, rev=.045):
    """mouth close to the microphone"""
    y = hp(x, 80, 2)
    y = dsp.compress(norm(y), -16, 2.6, .002, .09)
    y = sat(norm(y) * 1.2, drive)
    return fade(air(y, 'mouth', t=.0052, g=g, tail=rev, spread=.03)[:len(y)], .002, len(y) / SR * .2)


# common factors per group of sounds, tuned with an audio classifier
STYLE = dict(pitch=1.0, size=1.0, bright=1.0, jit=1.0, rough=1.0, chaos=1.0, sub=1.0, breath=1.0, hiss=1.0, bw=1.0, f1=1.0, drive=2.2)
for _k in ('effort_m', 'effort_f', 'pain_m', 'pain_f', 'scream_m', 'scream_f', 'gasp_m', 'gasp_f'):
    P[_k] = dict(STYLE)


def voice(key, r, d, f0, vowels, amp, breath, size=1.0, oq=.48, tilt=6500, bright=8, jit=.018, shim=.09, sub=0, chaos=0, rough=0, rate=70, wob=.02, bw=1.0, f1=1.0):
    """one wordless sound. f0, amp (folds), breath (noise), sub, chaos and rough are numbers or [(seconds, value), ...]"""
    st = {**STYLE, **P[key]}
    sex, size, bw, f1 = key[-1], size * st['size'], bw * st['bw'], f1 * st['f1']
    n = secs(d)
    N = n * OS
    up = lambda pts: np.interp(np.arange(N) / OS, np.arange(n), line(pts, n))
    drift = 1 + wob * (.6 * rlfo(n, r, 5) + .4 * rlfo(n, r, 13))
    f = np.interp(np.arange(N) / OS, np.arange(n), line(f0, n) * drift * st['pitch'])
    y, op = _folds(f, np.full(N, float(oq)), up(jit) * st['jit'], up(shim), up(sub) * st['sub'], up(chaos) * st['chaos'], np.clip(r.standard_normal((6000, 4)), -2.2, 2.2), SR * OS)
    y = sg.resample_poly(np.pad(y, (0, 64)), 1, OS)[:n]
    op = sg.resample_poly(np.pad(op, (0, 64)), 1, OS)[:n]
    y = svf(y, np.minimum(line(tilt, n), 18000), .6, 'lp')
    a = line(amp, n)
    ro = np.minimum(line(rough, n) * st['rough'], .9)
    if ro.max() > 0:                               # false folds and mucus beat along, never quite regularly
        g = np.cumsum(rate * np.exp(.28 * rlfo(n, r, 22))) / SR
        y = y * (1 - ro * (.5 + .5 * np.cos(TAU * g)) ** 1.5 * (.75 + .25 * rlfo(n, r, 9)))
    b = line(breath, n) * st['breath']
    noise = shaped(n, r, [(250, -9), (900, -2), (2500, 0), (6000, 0), (14000, -7)])
    voiced = np.minimum(a / .15, 1)
    asp = noise * b * (1 - voiced * (.65 - .65 * np.clip(op, 0, 1)))
    src = y / np.std(y) * .9 * a + asp
    k = (1.0 if sex == 'm' else 1.17) / size
    ts = np.array([v[0] for v in vowels], float)
    F = np.array([VOWEL[v[1]] for v in vowels], float)
    t = np.arange(n) / SR
    tr = lambda j: np.convolve(np.pad(np.interp(t, ts, F[:, j]), 220, 'edge'), np.hanning(441) / np.hanning(441).sum(), 'valid')[:n]
    x = src
    for j, q in ((0, 5.5), (1, 8), (2, 10)):
        x = svf(x, tr(j) * k * (f1 if j == 0 else 1), q / bw, 'lp')
    for fj, q in ((3550, 10), (4500, 10), (5500, 9), (6700, 8), (8000, 7), (9500, 6)):
        x = svf(x, np.full(n, fj * k), q / bw, 'lp')
    nose = tr(3)
    if nose.max() > 0:
        m = svf(src, np.full(n, 270.0 * k), 3.0, 'lp') + .10 * reson(src, 1050 * k, 5) + .05 * reson(src, 2300 * k, 6)
        x = x * (1 - .85 * nose) + unit(m) * np.std(x) * nose * .8
    x = eq(x, ('high', 1500, bright * st['bright'] * .6, .7), ('peak', 3000 * k, bright * st['bright'] * .55, 1.1))      # a loud voice is a bright voice
    x = x / np.std(x)
    return shout(x + st['hiss'] * .10 * hp(asp, 4200, 1), st['drive'])       # with the turbulence at the lips


# ---------------------------------------------------------------- effort: short, from the belly
def H(on, off, peak=.5, mid=.12, tail=.35, end=.0, d=1.0):
    """breath envelope: h before the folds close (on), a little air while they work, the rest let go after them (off)"""
    return [(0, 0), (on * .35, peak), (on, peak * .8), (on + .03, mid), (off - .03, mid), (off + .03, tail), (d, end)]


@sound('effort_m', 'voice', -21, 4, br=64)
def effort_m(i):
    r = R('effort_m', i)
    if i == 1:                                     # hah!
        return voice('effort_m', r, .40, [(0, 150), (.08, 212), (.27, 118)], [(0, 'V'), (.09, 'a'), (.40, 'V')], [(0, 0), (.030, 0), (.045, 1), (.12, .8), (.20, .3), (.27, 0)],
                           H(.035, .22, .55, .14, .40, d=.40), size=1.01, rough=.25, rate=62)
    if i == 2:                                     # hngh!
        return voice('effort_m', r, .46, [(0, 118), (.10, 165), (.34, 100)], [(0, 'n'), (.09, 'n'), (.13, 'e'), (.20, 'V'), (.46, 'e')], [(0, 0), (.012, .45), (.10, .7), (.14, 1), (.23, .5), (.32, 0)],
                           H(.004, .27, .1, .12, .42, d=.46), size=.98, sub=.25, rough=.3, rate=48)
    if i == 3:                                     # uh!
        return voice('effort_m', r, .32, [(0, 178), (.03, 192), (.20, 104)], [(0, 'V'), (.32, 'e')], [(0, 0), (.006, 1), (.07, .75), (.13, .25), (.19, 0)],
                           H(.002, .14, .2, .16, .45, d=.32), size=1.03, sub=.2, rough=.3, rate=75, tilt=5200)
    return voice('effort_m', r, .46, [(0, 170), (.09, 268), (.20, 240), (.34, 145)], [(0, 'I'), (.05, 'E'), (.11, 'A'), (.46, 'a')], [(0, 0), (.022, 0), (.035, .7), (.10, 1), (.21, .7), (.34, 0)],
                       H(.028, .29, .5, .14, .34, d=.46), rough=.2, rate=66, tilt=8000)     # hyah!


@sound('effort_f', 'voice', -21, 4, br=64)
def effort_f(i):
    r = R('effort_f', i)
    if i == 1:
        return voice('effort_f', r, .38, [(0, 250), (.08, 352), (.25, 210)], [(0, 'V'), (.08, 'a'), (.38, 'V')], [(0, 0), (.030, 0), (.045, 1), (.12, .75), (.19, .25), (.25, 0)],
                           H(.035, .20, .6, .2, .45, d=.38), rough=.1, rate=80, oq=.55)
    if i == 2:
        return voice('effort_f', r, .42, [(0, 205), (.10, 280), (.30, 178)], [(0, 'n'), (.08, 'n'), (.12, 'e'), (.18, 'V'), (.42, 'e')], [(0, 0), (.012, .45), (.09, .7), (.13, 1), (.21, .45), (.29, 0)],
                           H(.004, .24, .1, .16, .45, d=.42), rough=.2, rate=58, oq=.52)
    if i == 3:
        return voice('effort_f', r, .30, [(0, 300), (.03, 328), (.18, 196)], [(0, 'V'), (.30, 'e')], [(0, 0), (.006, 1), (.06, .7), (.12, .22), (.17, 0)],
                           H(.002, .12, .25, .22, .5, d=.30), size=1.02, rough=.15, rate=85, tilt=5600, oq=.55)
    return voice('effort_f', r, .43, [(0, 300), (.09, 465), (.19, 425), (.32, 262)], [(0, 'I'), (.05, 'E'), (.11, 'A'), (.43, 'a')], [(0, 0), (.022, 0), (.035, .7), (.10, 1), (.20, .65), (.32, 0)],
                       H(.028, .27, .5, .16, .36, d=.43), rough=.1, rate=90, tilt=8000, oq=.5)


# ---------------------------------------------------------------- pain
@sound('pain_m', 'voice', -19, 5, br=64)
def pain_m(i):
    r = R('pain_m', i)
    if i == 1:                                     # aah!
        return voice('pain_m', r, .72, [(0, 215), (.05, 325), (.20, 290), (.55, 155)], [(0, 'V'), (.05, 'A'), (.35, 'a'), (.72, 'V')], [(0, 0), (.02, 1), (.25, .85), (.42, .35), (.54, 0)],
                           H(.004, .47, .2, .16, .36, d=.72), rough=[(0, .1), (.2, .3), (.55, .2)], rate=71, tilt=9000, jit=.022)
    if i == 2:                                     # ugh, the wind is knocked out
        return voice('pain_m', r, .48, [(0, 172), (.03, 184), (.24, 92)], [(0, 'V'), (.12, 'e'), (.30, 'V'), (.48, 'V')], [(0, 0), (.008, 1), (.08, .7), (.15, .3), (.23, 0)],
                           H(.002, .13, .3, .25, .7, d=.48), size=.97, sub=.35, rough=.3, rate=52, tilt=4600)
    if i == 3:                                     # aargh, through the teeth
        return voice('pain_m', r, .90, [(0, 175), (.12, 255), (.40, 238), (.72, 122)], [(0, 'e'), (.10, 'E'), (.30, 'a'), (.90, 'V')], [(0, 0), (.02, .6), (.13, 1), (.45, .75), (.60, .3), (.72, 0)],
                           H(.004, .64, .1, .16, .34, d=.90), size=.98, sub=[(0, .1), (.4, .3), (.72, .6)], rough=[(0, .2), (.3, .45), (.72, .3)], rate=57, tilt=7000, jit=.03)
    if i == 4:                                     # ow
        return voice('pain_m', r, .62, [(0, 230), (.06, 342), (.22, 276), (.50, 165)], [(0, 'a'), (.08, 'A'), (.25, 'o'), (.48, 'u'), (.62, 'e')], [(0, 0), (.02, 1), (.22, .8), (.38, .35), (.50, 0)],
                           H(.004, .46, .2, .14, .10, d=.62), size=1.03, rough=.18, rate=77, tilt=8000)
    return voice('pain_m', r, .84, [(0, 142), (.15, 212), (.34, 194), (.62, 116)], [(0, 'm'), (.30, 'n'), (.40, 'n'), (.50, 'e'), (.84, 'e')], [(0, 0), (.03, .6), (.14, 1), (.30, .95), (.48, .8), (.62, 0)],
                       H(.004, .55, .05, .10, .42, d=.84), size=.99, sub=.2, rough=.35, rate=45, tilt=5200)      # mmngh, teeth clenched


@sound('pain_f', 'voice', -19, 5, br=64)
def pain_f(i):
    r = R('pain_f', i)
    if i == 1:
        return voice('pain_f', r, .68, [(0, 380), (.05, 570), (.18, 515), (.52, 280)], [(0, 'V'), (.05, 'A'), (.32, 'a'), (.68, 'V')], [(0, 0), (.02, 1), (.24, .85), (.40, .35), (.51, 0)],
                           H(.004, .44, .2, .18, .4, d=.68), rough=[(0, 0), (.2, .2), (.52, .1)], rate=88, tilt=9000)
    if i == 2:
        return voice('pain_f', r, .44, [(0, 288), (.03, 312), (.22, 172)], [(0, 'V'), (.11, 'e'), (.28, 'V'), (.44, 'V')], [(0, 0), (.008, 1), (.07, .7), (.14, .3), (.21, 0)],
                           H(.002, .12, .3, .3, .75, d=.44), rough=.2, rate=62, tilt=5000, oq=.55)
    if i == 3:
        return voice('pain_f', r, .84, [(0, 262), (.12, 385), (.38, 352), (.66, 188)], [(0, 'e'), (.10, 'E'), (.30, 'a'), (.84, 'V')], [(0, 0), (.02, .6), (.13, 1), (.42, .75), (.55, .3), (.66, 0)],
                           H(.004, .58, .1, .2, .4, d=.84), size=1.05, sub=[(0, 0), (.4, .15), (.66, .4)], rough=[(0, .1), (.3, .3), (.66, .2)], rate=70, tilt=7000)
    if i == 4:
        return voice('pain_f', r, .58, [(0, 400), (.06, 600), (.20, 480), (.46, 290)], [(0, 'a'), (.08, 'A'), (.24, 'o'), (.44, 'u'), (.58, 'e')], [(0, 0), (.02, 1), (.20, .8), (.35, .35), (.46, 0)],
                           H(.004, .42, .2, .18, .12, d=.58), rough=.1, rate=90, tilt=8000)
    return voice('pain_f', r, .78, [(0, 245), (.15, 360), (.32, 332), (.58, 200)], [(0, 'm'), (.28, 'n'), (.38, 'n'), (.47, 'e'), (.78, 'e')], [(0, 0), (.03, .6), (.13, 1), (.28, .95), (.44, .8), (.58, 0)],
                       H(.004, .51, .05, .14, .45, d=.78), rough=.25, rate=55, tilt=5600)


# ---------------------------------------------------------------- screams
@sound('scream_m', 'voice', -16, 2, br=64)
def scream_m(i):
    """a grown man in terror: high chest voice on the edge of breaking"""
    r = R('scream_m', i)
    if i == 1:
        return voice('scream_m', r, 1.30, [(0, 290), (.09, 455), (.45, 480), (.80, 425), (1.15, 215)], [(0, 'V'), (.08, 'A'), (.8, 'A'), (1.30, 'a')], [(0, 0), (.03, 1), (.75, .95), (.95, .45), (1.14, 0)],
                           H(.004, 1.04, .1, .25, .32, d=1.30), rough=[(0, .1), (.2, .25), (.6, .4), (1.1, .2)], rate=74, chaos=[(0, 0), (.35, .05), (.55, .45), (.75, .2), (.9, .45), (1.1, .1)],
                           tilt=14000, bright=12, wob=.035, bw=1.25, f1=1.05)
    return voice('scream_m', r, 1.05, [(0, 260), (.06, 395), (.30, 425), (.52, 372), (.90, 190)], [(0, 'a'), (.05, 'A'), (.6, 'A'), (1.05, 'V')], [(0, 0), (.02, 1), (.55, .9), (.74, .4), (.89, 0)],
                       H(.004, .80, .1, .27, .32, d=1.05), size=1.03, rough=[(0, .1), (.3, .35), (.90, .2)], rate=92, chaos=[(0, .1), (.25, .4), (.4, .05), (.6, .5), (.9, .1)],
                       tilt=14000, bright=12, wob=.04, bw=1.25, f1=1.05)


@sound('scream_f', 'voice', -16, 2, br=64)
def scream_f(i):
    """a grown woman screams: folds stretched to the limit, the mouth wide open"""
    r = R('scream_f', i)
    if i == 1:
        return voice('scream_f', r, 1.40, [(0, 620), (.08, 1010), (.40, 1130), (.85, 985), (1.25, 480)], [(0, 'a'), (.08, 'A'), (.9, 'A'), (1.40, 'a')], [(0, 0), (.03, 1), (.85, .9), (1.05, .4), (1.24, 0)],
                           H(.004, 1.14, .1, .28, .3, d=1.40), rough=[(0, 0), (.25, .2), (.7, .4), (1.2, .2)], rate=68, chaos=[(0, 0), (.45, .02), (.6, .30), (.8, .1), (1.0, .35), (1.2, 0)],
                           tilt=16000, bright=13, jit=.012, wob=.03, bw=1.5, f1=1.08, oq=.5)
    return voice('scream_f', r, 1.10, [(0, 780), (.05, 1210), (.28, 1290), (.55, 1090), (.95, 560)], [(0, 'a'), (.05, 'A'), (.65, 'A'), (1.10, 'V')], [(0, 0), (.02, 1), (.58, .9), (.78, .4), (.94, 0)],
                       H(.004, .85, .1, .30, .3, d=1.10), size=1.02, rough=[(0, .1), (.3, .3), (.95, .2)], rate=104, chaos=[(0, 0), (.2, .25), (.35, .02), (.6, .35), (.9, 0)],
                       tilt=16000, bright=13, jit=.012, wob=.035, bw=1.5, f1=1.12, oq=.5)


# ---------------------------------------------------------------- the crowd
def anyone(r, kind='scream', sex=None):
    """one more person, never the same twice"""
    f = (r.random() < .55) if sex is None else sex == 'f'
    if kind == 'gasp':                             # air rushes in
        d = r.uniform(.26, .46)
        v = r.choice(['a', 'E', 'V', 'e'])
        return voice('gasp_f' if f else 'gasp_m', r, d, 100, [(0, 'e'), (d * .4, v), (d, v)], 0, [(0, 0), (d * .25, .35), (d * .72, 1), (d * .88, .7), (d, 0)], size=r.uniform(.94, 1.05), bright=6)
    if kind == 'oh':
        d = r.uniform(.22, .42)
        q = r.uniform(300, 430) if f else r.uniform(165, 250)
        v = r.choice(['o', 'V', 'a', 'E'])
        return voice('pain_f' if f else 'pain_m', r, d, [(0, q * .9), (.05, q * 1.12), (d, q * .72)], [(0, 'e'), (.05, v), (d, v)], [(0, 0), (.015, 1), (d * .5, .7), (d * .9, 0)], H(.004, d * .8, .3, .2, .3, d=d), size=r.uniform(.95, 1.05), tilt=5200, bright=5)
    d = r.uniform(.45, 1.25)
    q = r.uniform(720, 1180) if f else r.uniform(300, 470)
    v = r.choice(['A', 'a', 'E', 'A'])
    e = d - .14
    return voice('scream_f' if f else 'scream_m', r, d, [(0, q * r.uniform(.6, .9)), (.07, q), (e * .5, q * r.uniform(.95, 1.12)), (e, q * r.uniform(.5, .75))], [(0, 'a'), (.07, v), (d, 'a')],
                 [(0, 0), (.025, 1), (e * .65, .9), (e * .85, .4), (e, 0)], H(.004, e - .06, .1, .26, .3, d=d), size=r.uniform(.95, 1.05), rough=r.uniform(0, .35), rate=r.uniform(55, 105),
                 chaos=[(0, 0), (d * .3, r.uniform(0, .3)), (d * .5, 0), (d * .7, r.uniform(0, .45)), (d, 0)], tilt=14000, bright=r.uniform(8, 13), jit=.013, wob=.035, bw=1.4, f1=1.06, oq=.5)


def spot(y, r, near):
    """distance: level, dulled top, the plaza around"""
    y = unit(y) * near * (.4 + .6 * r.random())
    return lp(y, 2200 + 9000 * near ** 2, 1)


@sound('gasp_crowd', 'crowd', -20, 2, br=64)
def gasp_crowd(i):
    """thirty people see it at the same moment"""
    r = R('gasp_crowd', i)
    d = (1.35, 1.6)[i - 1]
    y = np.zeros(secs(d))
    for k in range((24, 30)[i - 1]):
        place(y, spot(anyone(r, 'gasp'), r, r.uniform(.45, 1)), secs(float(np.clip(r.normal(.12, .06), 0, .35))), .8)
    for k in range((7, 11)[i - 1]):
        place(y, spot(anyone(r, 'oh'), r, r.uniform(.3, .8)), secs(float(np.clip(r.normal(.34, .09), .1, .7))), (.75, .95)[i - 1])
    y = y + .45 * unit(conv(y, crowd.plaza_ir(key=f'gasp{i}', rt=1.1))[:len(y)]) * np.std(y)
    return fade(sat(dsp.compress(norm(y), -16, 2, .004, .15) * 1.1, 1.6), .002, .5)


@sound('crowd_panic_loop', 'crowd', -18, loop=True, br=64)
def crowd_panic_loop():
    """people run for their lives: screams near and far, shouts, soles on stone"""
    r = rng('panic')
    L = loop_len(7.8)
    near, far = np.zeros(L), np.zeros(L)
    pool = [anyone(r) for _ in range(26)]
    for k in range(58):
        x = pool[k % 26]
        if k >= 26:                                # the same throat again, a little higher or lower
            x = sg.resample_poly(x, 50, int(r.integers(46, 55)))
        a = r.uniform(.12, 1) ** 1.5
        wrap(near if a > .5 else far, spot(x, r, max(a, .15)), r.integers(0, L), 1)
    for k in range(46):
        wrap(far, spot(anyone(r, 'oh'), r, r.uniform(.15, .5)), r.integers(0, L), 1.1)
    steps = np.zeros(L)
    for k in range(13):                            # runners
        q, rate, g = r.uniform(0, 1), r.uniform(4.3, 6.2), r.uniform(.2, 1)
        while q < L / SR:
            m = secs(.09)
            z = .8 * thump(m, 190, 78, .045, .008) + .55 * noise_hit(m, r, [(300, -4), (900, 0), (2600, -2), (7000, -10)], .03, .001)
            wrap(steps, z, secs(q), g * r.uniform(.6, 1.1))
            q += r.normal(1, .06) / rate
    hub = crowd.murmur_ring('panic', L, 60)
    dry = unit(near) + .8 * unit(far) + .32 * unit(steps) + .30 * unit(hp(hub, 300, 1))
    y = dry + .55 * unit(cconv(.6 * near + far + .25 * unit(steps) * np.std(far), crowd.plaza_ir(key='panic', rt=1.6))) * np.std(dry)
    return cyc(lambda s: sat(dsp.compress(unit(s) * .22, -18, 2.2, .01, .2) * 1.4, 1.8), y)


if __name__ == '__main__':
    for nm_ in (sys.argv[1:] or SOUNDS):
        SOUNDS[nm_]()
    write_index()
