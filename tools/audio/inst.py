"""Instruments for the soundtrack. Two families:

* line instruments play a whole phrase as one performance (slides, legato, tremolo, damping):  f(notes, n, r, ...) -> (n,)
  notes = [N(t, dur, midi, vel, flags)], seconds
* note instruments return a single note:  f(midi, dur, vel, r, ...) -> mono (n,) or stereo (2, n)
"""
from collections import namedtuple
from functools import lru_cache

import numpy as np
from numba import njit

import dsp
from dsp import (SR, TAU, bp, conv, dec, eq, fade, hp, lp, modal, mtof, norm, place, pulse, reson, rng, sat, saw, secs,
                 seg, shaped, sine, string, svf, tt, unit, white)

N = namedtuple('N', 't dur m v f')


# ---------------------------------------------------------------- bodies and speakers
def fir(points, taps=1024):
    """minimum-phase filter from a drawn curve [(Hz, dB)]"""
    m = 4096
    f = np.maximum(np.fft.rfftfreq(m, 1 / SR), 1)
    ir = dsp.minphase(dsp.undb(np.interp(np.log(f), np.log([p[0] for p in points]), [p[1] for p in points])))
    w = np.ones(taps)
    w[taps // 2:] = np.hanning(taps)[taps // 2:]
    return ir[:taps] * w


BODIES = {   # broad response [(Hz, dB)], main air / plate resonances [(Hz, dB, bandwidth)]
    'oud': ([(50, -22), (80, -5), (120, 0), (300, 1), (700, 0), (1500, 0), (2600, 1), (4000, -3), (6500, -9), (10000, -17), (18000, -32)],
            [(98, 7, 16), (176, 4, 20), (262, 3, 26), (355, 4, 34), (470, 3, 44)]),
    'bouzouki': ([(70, -22), (140, -5), (240, 0), (700, 0), (1800, 0), (3200, -2), (5000, -3), (8000, -7), (12000, -12), (18000, -25)],
                 [(212, 5, 20), (330, 3, 30), (455, 3, 36), (610, 2, 50), (840, 2, 70)]),
    'guitar': ([(50, -18), (90, -1), (200, 1), (500, 0), (1500, -1), (3000, -1), (5000, -5), (8000, -10), (12000, -18), (18000, -32)],
               [(101, 7, 14), (205, 4, 18), (410, 2, 30)]),
    'bass': ([(32, -14), (52, -1), (110, 2), (300, 0), (700, 0), (1500, -5), (3000, -9), (6000, -18), (12000, -34), (20000, -50)],
             [(62, 3, 10), (104, 4, 14), (176, 3, 20), (225, 2, 24)])}


@lru_cache(None)
def body(kind):
    """minimum-phase body: drawn response, a few ringing main modes, dense small ripple above 500 Hz"""
    r = rng('body', kind)
    base, modes = BODIES[kind]
    m = 8192
    f = np.maximum(np.fft.rfftfreq(m, 1 / SR), 1)
    d = np.interp(np.log(f), np.log([p[0] for p in base]), [p[1] for p in base])
    for fc, g, bw in modes:
        d = d + g / (1 + ((f - fc) / (bw / 2)) ** 2)
    fc = 500.0
    while fc < 9000:
        d = d + np.clip(r.normal(0, 2.2), -4, 4) / (1 + ((f - fc) / (fc * .035)) ** 2)
        fc *= 1 + r.uniform(.05, .13)
    ir = dsp.minphase(dsp.undb(d))
    n = secs(.09)
    ir = ir[:n] * np.interp(np.arange(n), [0, n * .6, n], [1, 1, 0])
    return ir


CAB = fir([(40, -30), (70, -12), (100, -2), (140, 1), (300, 0), (600, -2), (1200, 0), (2200, 3), (3200, 4), (4200, 0), (5200, -10), (7000, -26), (12000, -50), (20000, -70)])
CAB_BRIGHT = fir([(40, -30), (80, -10), (120, -1), (300, 0), (700, -1), (1500, 1), (2800, 4), (4200, 4), (5600, -2), (7500, -14), (11000, -34), (20000, -60)])


# ---------------------------------------------------------------- plucked strings
def pick(n, v, r, f, pos=.14, bright=1.0, noise=.5, hard=1.0, warm=.75):
    """excitation for one stroke: rounded pulse + noise burst, comb from the picking position"""
    m = min(n, secs(.012))
    P = SR / f
    w = max(3, int(P * .10 / hard))
    e = np.zeros(m + int(P) + 2)
    e[:w] += np.hanning(w + 2)[1:-1] * 1.4 / np.sqrt(w / 6)
    q = white(m, r) * np.exp(-np.arange(m) / (SR * .0016))
    e[:m] += noise * q
    d = max(1, int(round(P * pos)))
    c = e.copy()
    c[d:] -= .9 * e[:-d]
    c = warm * 2.6 * lp(c, 2.2 * f, 1) + (1 - warm) * c                  # a plucked string falls about 6 dB per octave
    return lp(c, np.clip((900 + 9500 * v ** 1.5) * bright, 300, 16000), 1)


def plucked(notes, n, r, voices=1, courses=((0, 1.0), (3.5, .8)), t60=2.0, a=.3, pos=.14, bright=1.0, noise=.5, hard=1.0,
            stroke=.004, glide=.055, trem=12.5, vib=(5.4, .10), release=.09, damp_ratio=1.0, warm=.75):
    """monophonic (voices=1) or let-ring (voices>1) plucked line.
    flags: '~' slide / hammer from the previous note, 'T' tremolo picking, 'g'/'G' grace from below / above, 'v' vibrato, 's' staccato, 'm' mordent"""
    out = np.zeros(n)
    lanes = [[] for _ in range(voices)]
    k = -1
    for q in sorted(notes, key=lambda q: q.t):
        if '~' not in q.f or k < 0:
            k = (k + 1) % voices
        lanes[k].append(q)
    for lane in lanes:
        if not lane:
            continue
        for ci, (cents, lvl) in enumerate(courses):
            exc = np.zeros(n)
            freq = np.zeros(n)
            t6 = np.full(n, .25)
            last = None
            for i, q in enumerate(lane):
                s = max(secs(q.t), 0)
                nx = secs(lane[i + 1].t) if i + 1 < len(lane) else n
                nx = min(nx, n)
                if s >= n or nx <= s:
                    continue
                f = float(mtof(q.m)) * 2 ** (cents / 1200)
                off = min(nx, s + secs(q.dur * (.45 if 's' in q.f else 1.0)))
                seg_n = nx - s
                fc = np.full(seg_n, f)
                tq = tt(seg_n)
                if '~' in q.f and last:
                    fc *= 2 ** (np.log2(last / f) * np.exp(-tq / (glide / 2.5)))
                if 'g' in q.f or 'G' in q.f:                  # quick grace note
                    fc[:secs(.055)] *= 2 ** ((-1 if 'g' in q.f else 1) * (1 if 'h' in q.f else 2) / 12)
                if 'm' in q.f:
                    fc[secs(.07):secs(.13)] *= 2 ** (1 / 12)
                if 'v' in q.f:
                    fc *= 2 ** (vib[1] * np.sin(TAU * vib[0] * tq) * np.clip((tq - .18) / .25, 0, 1) / 12 * 2)
                fc *= 1 + .0035 * q.v * np.exp(-tq / .035)      # tension: attack slightly sharp
                freq[s:nx] = fc
                t6[s:off] = t60 * (220 / f) ** .35 * damp_ratio
                t6[off:nx] = release
                last = f
                hits = []
                if '~' in q.f and i:
                    hits = [(0.0, q.v * .30)]
                elif 'T' in q.f:
                    m = max(2, int(round(q.dur * trem)))
                    for j in range(m):
                        hits.append((j * q.dur / m + (r.normal(0, .003) if j else 0), q.v * (.95 if j % 2 == 0 else .72) * r.uniform(.88, 1.08) * (.75 + .25 * np.sin(np.pi * (j + 1) / (m + 1)))))
                else:
                    hits = [(0.0, q.v)]
                for ht, hv in hits:
                    p = s + secs(max(ht, 0) + ci * stroke * r.uniform(.6, 1.3))
                    e = pick(n, np.clip(hv, .05, 1), r, f, pos * r.uniform(.92, 1.08), bright, noise, hard, warm)
                    if p < n:
                        g = hv ** 1.15 * lvl
                        place(exc, e, p, g)
                        if p > 260:                         # the pick touches the string first
                            t6[p - 220:p] = np.minimum(t6[p - 220:p], .035)
            z = np.nonzero(freq > 0)[0]
            if not len(z):
                continue
            freq[:z[0]] = freq[z[0]]
            out += string(exc, freq, t6, np.full(n, a))
    return out


def oud(notes, n, r):
    y = plucked(notes, n, r, 1, ((0, 1.0), (4.0, .85)), t60=1.9, a=.42, pos=.17, bright=.62, noise=.55, hard=.8, stroke=.006)
    y = conv(y, body('oud'))[:n]
    return eq(hp(y, 70, 2), ('peak', 330, 1.5, .9), ('peak', 2300, 2.0, .8))


def bouzouki(notes, n, r, voices=1):
    y = plucked(notes, n, r, voices, ((0, 1.0), (5.0, .85)), t60=3.0, a=.12, pos=.12, bright=1.3, noise=.45, hard=1.7, stroke=.004, trem=13.0, warm=.72)
    y = conv(y, body('bouzouki'))[:n]
    return eq(hp(y, 130, 2), ('peak', 420, -1, .9))


def nylon(notes, n, r, voices=4):
    y = plucked(notes, n, r, voices, ((0, 1.0),), t60=2.2, a=.36, pos=.2, bright=.6, noise=.4, hard=.8)
    return hp(conv(y, body('guitar'))[:n], 80, 2)


def bass_fingered(notes, n, r, tone=1.0):
    """electric bass: soft pluck, pickup comb, a little drive"""
    y = plucked(notes, n, r, 1, ((0, 1.0),), t60=3.2, a=.50, pos=.22, bright=.42 * tone, noise=.20, hard=.55, release=.05, glide=.07, warm=.4)
    y = y + .5 * dsp.lp(y, 180, 1)
    y = sat(unit(y) * .25, 1.7, .08)
    return lp(hp(y, 32, 2), 3800 * tone, 2)


def upright(notes, n, r):
    y = plucked(notes, n, r, 1, ((0, 1.0),), t60=1.25, a=.60, pos=.24, bright=.30, noise=.45, hard=.45, release=.07, glide=.09, warm=.5)
    y = conv(y, body('bass'))[:n]
    return eq(hp(y, 36, 2), ('peak', 800, 2.5, .8))


# ---------------------------------------------------------------- electric guitar
def eguitar(notes, n, r, voices=3, pickup=.23, t60=4.5, a=.13, pos=.13, mute=False, trem=11.5, courses=((0, 1.0),), bright=1.0, glide=.055):
    """steel strings into a magnetic pickup (dry signal, feed to amp())"""
    y = plucked(notes, n, r, voices, courses, t60=.16 if mute else t60, a=.30 if mute else a, pos=pos, bright=bright, noise=.45, hard=1.2, trem=trem, release=.06, glide=glide)
    f = np.median([mtof(q.m) for q in notes]) if notes else 200
    d = max(1, int(SR / f * pickup))
    c = y.copy()
    c[d:] -= .75 * y[:-d]
    return hp(dsp.rlp(c, 4300, 1.4), 70, 2)


def amp(x, drive=1.0, tone=0.0, bright=False, gain=1.0):
    """pre-gain, two soft stages, tone, speaker"""
    x = unit(x) * .18 * gain
    x = hp(x, 110, 1)
    if drive > 1.5:
        x = eq(x, ('peak', 800, 4, .7))
        x = sat(x, drive, .15)
        x = hp(x, 90, 1)
        x = sat(x * 1.3, max(1.2, drive * .55), -.1)
    else:
        x = sat(x, 1.0 + drive, .2)
    if tone:
        x = eq(x, ('high', 2000, tone))
    return conv(x, CAB_BRIGHT if bright else CAB)[:len(x)]


# ---------------------------------------------------------------- bowed and blown lines
def smooth_pitch(notes, n, r, glide=.07, vib=(5.6, .16, .22), drift=.05, scoop=0.0):
    """continuous pitch curve in midi and amplitude gate for legato lines"""
    p = np.zeros(n)
    g = np.zeros(n)
    v = np.zeros(n)
    prev = None
    notes = sorted(notes, key=lambda q: q.t)
    for i, q in enumerate(notes):
        s = max(secs(q.t), 0)
        nx = secs(notes[i + 1].t) if i + 1 < len(notes) else n
        e = min(n, max(s + 1, min(nx, s + secs(q.dur * (.5 if 's' in q.f else 1)))))
        nx = min(nx, n)
        if s >= n:
            break
        tq = tt(nx - s)
        c = np.full(nx - s, float(q.m))
        if prev is not None and ('~' in q.f or notes[i - 1].t + notes[i - 1].dur > q.t - .06):
            gl = glide * (1.7 if '~' in q.f else 1)
            c += (prev - q.m) * np.exp(-tq / (gl / 2.5))
        elif scoop:
            c -= scoop * np.exp(-tq / .05)
        if 'g' in q.f or 'G' in q.f:
            k = secs(.07)
            c[:k] += (-1 if 'g' in q.f else 1) * (1 if 'h' in q.f else 2)
        if 'm' in q.f:
            c[secs(.08):secs(.15)] += 1
        if 't' in q.f:                                   # trill
            c += (np.sin(TAU * 7.5 * tq) > 0) * (1 if 'h' in q.f else 2) * (tq < q.dur * .8)
        dep = vib[1] * (1.6 if 'v' in q.f else 1)
        c += dep * np.sin(TAU * (vib[0] * tq + r.random())) * np.clip((tq - vib[2]) / .3, 0, 1)
        p[s:nx] = c
        g[s:e] = 1
        v[s:nx] = q.v
        prev = q.m
    if not notes:
        return p, g, v
    s0 = secs(max(notes[0].t, 0))
    p[:s0] = p[min(s0, n - 1)]
    k = secs(.018)
    w = np.hanning(2 * k + 1)
    p = dsp.sg.oaconvolve(np.pad(p, k, 'edge'), w / w.sum(), 'valid')
    p += drift * lp(white(n, r), 2, 1) * np.sqrt(SR / 2 / 2)* .15
    return p, g, v


def env_gate(g, v, att, rel):
    """smooth note gate with separate attack / release (seconds) and velocity"""
    return dsp._follow(np.ascontiguousarray(g * v), np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR)))


STR_BODY = fir([(60, -20), (150, -4), (220, 1), (300, 3), (450, 2), (700, -1), (1100, 1), (1700, 0), (2600, 3), (3600, 1), (5200, -6), (8000, -15), (14000, -28), (20000, -40)])


def strings_line(notes, n, r, players=6, octave=(0,), att=.07, rel=.11, glide=.085, detune=.07, dark=0.0, vib=(5.7, .17, .20)):
    """unison string section playing one melody, stereo"""
    out = np.zeros((2, n))
    for o in octave:
        for k in range(players):
            q = [N(max(0, a.t + r.normal(0, .010)), a.dur, a.m + o, a.v, a.f) for a in notes]
            p, g, v = smooth_pitch(q, n, r, glide * r.uniform(.8, 1.3), (vib[0] * r.uniform(.92, 1.08), vib[1] * r.uniform(.6, 1.3), vib[2] * r.uniform(.8, 1.4)))
            f = 440 * 2 ** ((p + r.normal(0, detune) - 69) / 12)
            e = env_gate(g, v, att * r.uniform(.8, 1.3), rel)
            y = saw(f, ph=r.random())
            y = y + .10 * bp(white(n, r), 1200, 6000, 1) * (.5 + .5 * np.abs(y))
            x = (k + .5) / players * 2 - 1
            out += dsp.pan(y * e, .75 * x)
    out = np.stack([conv(c, STR_BODY)[:n] for c in out]) / np.sqrt(players * len(octave))
    return lp(out, 7500 * 2 ** -dark, 1)


def strings_note(m, dur, v, r, players=5, att=.12, rel=.25, dark=0.0):
    """section chord tone, stereo"""
    n = secs(dur + rel * 2)
    e = dsp.adsr(n, att, .4, .85, rel, dur)
    out = np.zeros((2, n))
    for k in range(players):
        f = mtof(m + r.normal(0, .06)) * 2 ** (.13 * np.sin(TAU * (r.uniform(5.2, 6.1) * tt(n) + r.random())) * np.clip(tt(n) / .5, 0, 1) / 12)
        out += dsp.pan(saw(f, ph=r.random()), (k + .5) / players * 1.6 - .8)
    y = np.stack([conv(c, STR_BODY)[:n] for c in out]) / np.sqrt(players)
    return lp(y, 6500 * 2 ** -dark, 1) * e * v


def ney(notes, n, r, breath=.16, vib=(5.0, .20, .28), scoop=.7):
    """end-blown reed flute: strong first two partials, breath noise that follows the pitch, scoops"""
    p, g, v = smooth_pitch(notes, n, r, .10, vib, .06, scoop)
    f = 440 * 2 ** ((p - 69) / 12)
    e = env_gate(g, v, .045, .07)
    fl = 1 + .16 * lp(white(n, r), 7, 1) * np.sqrt(SR / 14) * .12
    ph = dsp.phase(f)
    b = np.clip(e, 0, 1)
    y = np.sin(ph) + (.22 + .25 * b) * np.sin(2 * ph + .5) + (.06 + .22 * b ** 2) * np.sin(3 * ph + 1) + .10 * b ** 2 * np.sin(4 * ph) + .05 * b ** 2 * np.sin(5 * ph)
    nz = svf(white(n, r), f, 7, 'bp') * 1.3 + .7 * svf(white(n, r), 2 * f, 6, 'bp') + .16 * bp(white(n, r), 2500, 8000, 1)
    puff = np.clip(np.gradient(e) * SR / 20, 0, 1.5)
    return (y * fl * .5 + nz * breath * 6 * (.5 + .8 * puff)) * e


def reed(notes, n, r, kind='accordion'):
    """accordion (two detuned free reeds) or zurna-like double reed"""
    p, g, v = smooth_pitch(notes, n, r, .035 if kind == 'accordion' else .08, (5.5, .06 if kind == 'accordion' else .22, .3), .02)
    f = 440 * 2 ** ((p - 69) / 12)
    if kind == 'accordion':
        e = env_gate(g, v, .022, .045)
        y = pulse(f * 2 ** (-5 / 1200), pw=.32) + pulse(f * 2 ** (6.5 / 1200), pw=.36, ph=.3) + .4 * pulse(f * 2 ** (1201 / 1200), pw=.4)
        y = svf(y, 900 + 4200 * np.clip(e, 0, 1), .8, 'lp')
        y = eq(hp(y, 160, 2), ('peak', 650, 2.5, 1), ('peak', 1900, 3, 1), ('high', 5000, -4))
    else:
        e = env_gate(g, v, .03, .05)
        y = pulse(f, pw=.12 + .05 * np.clip(e, 0, 1))
        y = .5 * lp(y, 3500, 1) + reson(y, 1050, 2.2) + .8 * reson(y, 2300, 3)
    return y * e * .5


# ---------------------------------------------------------------- keys and mallets
@lru_cache(4096)
def _piano(m, vq, key):
    r = rng('piano', m, vq, key)
    v = vq / 8
    f0 = float(mtof(m))
    B = 2.2e-4 * (1 + np.exp((m - 66) / 8.5))
    k = np.arange(1, 64)
    f = f0 * k * np.sqrt(1 + B * k * k)
    f = f[f < 11500][:46]
    k = k[:len(f)]
    fc = (900 + 6200 * v ** 1.7) * (f0 / 261) ** .30
    a = np.abs(np.sin(np.pi * k / 8.3)) ** .8 * k ** -.85 * np.exp(-f / fc) * np.exp(r.normal(0, .16, len(f)))
    if m < 50:
        a[0] *= .55
    n = secs(min(5.0, 4.6 * (261 / f0) ** .35 + .6))
    t1 = 4.6 * (261 / f0) ** .55 / (1 + .10 * k ** 1.15 * (f0 / 261) ** .2)
    y = np.zeros((2, n))
    for ch in (0, 1):
        for d, g in ((0, .62), (r.uniform(.25, .6), .5)):
            ff = f * 2 ** (d / 1200)
            ph = r.uniform(-.5, .5, len(f)) + (ch * r.uniform(-.7, .7, len(f)))
            y[ch] += modal(n, ff, t1, a * g * .84, ph) + modal(n, ff * 1.00012, t1 * 3.0, a * g * .16, ph)
    att = .0012 + .003 * (1 - v) + (.002 if m < 50 else 0)
    y *= np.minimum(1, tt(n) / att)
    kn = lp(white(n, r), 420 + 500 * v, 2) * dec(n, .07) * .35 * v + .05 * v * bp(white(n, r), 900, 3500, 1) * dec(n, .018)
    y += kn * .35
    return y / (np.abs(a).sum() ** .5 * 1.6) * (.25 + .75 * v)


def piano(m, dur, v, r, pedal=False):
    y = _piano(int(m), int(np.clip(round(v * 8), 1, 8)), int(r.integers(2)))
    n = min(y.shape[1], secs(dur + (1.2 if pedal else .25)))
    y = y[:, :n].copy()
    k = secs(dur)
    if k < n:
        y[:, k:] *= np.exp(-tt(n - k) / (.30 if pedal else .045))
    p = np.clip((m - 60) / 40, -.6, .6)
    return dsp.width(np.stack([y[0] * (1 - .35 * p), y[1] * (1 + .35 * p)]), .8)


def rhodes(m, dur, v, r, bark=1.0):
    """tine + pickup nonlinearity"""
    f = float(mtof(m))
    n = secs(dur + .35)
    t = tt(n)
    x = np.exp(-t / (1.35 * (261 / f) ** .5)) * np.sin(TAU * f * t) + .045 * v * np.exp(-t / .09) * np.sin(TAU * f * 6.27 * t) + .02 * v * np.exp(-t / .03) * np.sin(TAU * f * 17.5 * t)
    A = (.18 + .95 * v ** 1.4) * bark * (261 / f) ** .15
    u = A * x + .38
    y = 1 / (1 + 2.2 * u * u) ** 1.5
    y = np.gradient(y) * SR / (TAU * f)
    y = hp(y, 45, 1) / (A + .12) * (.35 + .75 * v)
    e = np.minimum(1, t / .0015) * np.where(t < dur, 1, np.exp(-(t - dur) / .055))
    y = y * e + .012 * v * dsp.lp(white(n, r), 1800, 1) * dec(n, .02)
    return lp(y, 5200, 1) * .8


def vibes(m, dur, v, r, rotor=5.2):
    f = float(mtof(m))
    n = secs(min(dur + .9, 4.5))
    y = modal(n, [f, f * 3.98, f * 9.9], [3.2 * (440 / f) ** .4, .9, .25], [1, .20 * v, .07 * v])
    y += .10 * v * lp(white(n, r), 1500, 1) * dec(n, .012)
    t = tt(n)
    y *= (1 + .30 * np.sin(TAU * rotor * t + r.uniform(0, 6))) * np.minimum(1, t / .0015)
    k = secs(dur)
    if k < n:
        y[k:] *= np.exp(-tt(n - k) / .22)
    return y * v * .6


def organ(m, dur, v, r, bars=(1, .7, .25, .5, .12, .2), vibr=6.4):
    """transistor combo organ"""
    n = secs(dur + .05)
    t = tt(n)
    f = mtof(m) * 2 ** (.14 * np.sin(TAU * vibr * t) / 12)
    y = np.zeros(n)
    for k, g in zip((.5, 1, 1.5, 2, 3, 4), bars):
        y += g * lp(pulse(f * k, pw=.5, ph=r.random()), 5200, 1)
    return fade(y, .004, .03) * v * .22


def bell(m, dur, v, r, ratio=3.51, index=2.0):
    """FM glass bell / music-box pluck"""
    f = float(mtof(m))
    n = secs(dur)
    t = tt(n)
    e = dec(n, dur)
    y = np.sin(TAU * f * t + index * v * np.exp(-t / .12) * np.sin(TAU * f * ratio * t)) * e + .25 * np.sin(TAU * 2.003 * f * t) * dec(n, dur * .5)
    return y * v * np.minimum(1, t / .001)


# ---------------------------------------------------------------- synths
def supersaw(m, dur, v, r, voices=7, det=.14, cutoff=4000, env=0.0, att=.01, rel=.15, q=.8, wide=.9, sub=0.0):
    n = secs(dur + rel)
    t = tt(n)
    y = np.zeros((2, n))
    for k in range(voices):
        d = det * (2 * k / max(voices - 1, 1) - 1) * r.uniform(.85, 1.15)
        s = saw(np.full(n, mtof(m + d)), ph=r.random())
        y += dsp.pan(s, wide * ((-1) ** k) * (k / voices))
    y /= np.sqrt(voices)
    if sub:
        y += sub * np.sin(TAU * mtof(m - 12) * t)
    e = dsp.adsr(n, att, .5, .8, rel, dur)
    fc = cutoff * 2 ** (env * np.exp(-t / .18))
    return svf(y, fc, q, 'lp') * e * v * .5


def pad(ms, dur, v, r, cutoff=1400, att=.8, rel=1.2, move=.8, voices=5):
    """slow evolving chord, stereo"""
    n = secs(dur + rel)
    y = np.zeros((2, n))
    for m in ms:
        for k in range(voices):
            f = np.full(n, mtof(m + r.normal(0, .07))) * 2 ** (.05 * np.sin(TAU * (r.uniform(.1, .4) * tt(n) + r.random())) / 12)
            w = saw(f, ph=r.random()) if k % 2 else pulse(f, pw=.35 + .1 * np.sin(TAU * r.uniform(.1, .3) * tt(n)), ph=r.random())
            y += dsp.pan(w, r.uniform(-.9, .9))
    y /= np.sqrt(len(ms) * voices)
    fc = cutoff * 2 ** (move * np.sin(TAU * tt(n) / max(dur, 4) - 1.2))
    return svf(y, fc, .7, 'lp') * dsp.adsr(n, att, 1, .9, rel, dur) * v * .5


def sub_bass(m, dur, v, r, drive=1.4, att=.006, rel=.04, harm=.18):
    n = secs(dur + rel)
    t = tt(n)
    f = float(mtof(m))
    y = np.sin(TAU * f * t) + harm * np.sin(TAU * 2 * f * t + .3) + harm * .4 * np.sin(TAU * 3 * f * t)
    y = np.tanh(drive * y) / np.tanh(drive)
    return y * np.minimum(1, t / att) * np.where(t < dur, 1, np.exp(-(t - dur) / (rel / 3))) * v


def bass_808(notes, n, r, decay=1.3, drive=2.2):
    """gliding 808: notes with '~' slide from the previous pitch"""
    out = np.zeros(n)
    notes = sorted(notes, key=lambda q: q.t)
    for i, q in enumerate(notes):
        s = secs(q.t)
        e = secs(min(q.dur, decay * 1.6))
        if i + 1 < len(notes):
            e = min(e, secs(notes[i + 1].t) - s)
        e = min(e, n - s)
        if e < 50:
            continue
        t = tt(e)
        f = np.full(e, mtof(q.m))
        if '~' in q.f and i:
            f = f * 2 ** ((notes[i - 1].m - q.m) / 12 * np.exp(-t / .035))
        f = f * 2 ** (1.6 * np.exp(-t / .012) * (0 if '~' in q.f else 1))
        y = np.sin(dsp.phase(f)) * 10 ** (-3 * t / (decay * 2.2)) * np.minimum(1, t / .0015)
        y = np.tanh(drive * y * (.6 + .5 * q.v))
        place(out, fade(y, 0, .012), s, q.v)
    out = out + .10 * hp(np.tanh(3 * out), 200, 1)
    return lp(out, 3200, 1)


def acid(steps, step, n, r, cutoff, res=.86, env=2.4, decay=.16, drive=2.6, wave=.3):
    """303-style line. steps = [(index, midi, accent, slide)], cutoff = Hz curve over n samples"""
    f = np.zeros(n)
    amp_ = np.zeros(n)
    fe = np.zeros(n)
    prev = None
    for i, (k, m, acc, sl) in enumerate(steps):
        s = secs(k * step)
        nx = secs(steps[i + 1][0] * step) if i + 1 < len(steps) else min(n, s + secs(step))
        nx = min(nx, n)
        if s >= n or nx <= s:
            continue
        t = tt(nx - s)
        c = np.full(nx - s, mtof(m))
        if sl and prev:
            c = c * 2 ** (np.log2(mtof(prev) / mtof(m)) * np.exp(-t / .022))
        f[s:nx] = c
        L = min(nx - s, secs(step * (1.02 if sl else .62)))
        amp_[s:s + L] = (1.0 if acc else .72)
        d = decay * (.55 if acc else 1)
        fe[s:nx] = (1.35 if acc else .8) * np.exp(-t / d) if not sl else np.maximum(fe[s - 1] * np.exp(-t / d), .15) if s else 0
        prev = m
    f[f == 0] = f[f > 0][0] if (f > 0).any() else 55
    y = (1 - wave) * saw(f) + wave * pulse(f, pw=.5)
    e = env_gate((amp_ > 0) * 1.0, amp_, .002, .006)
    fc = np.clip(cutoff * 2 ** (env * fe - .4), 60, 11000)
    y = dsp.ladder(y * .5, fc, res, drive)
    return y * e
