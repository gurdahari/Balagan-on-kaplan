"""Stage 5a, the fighting system: guns and their mechanics, bullet hits, explosions, fists, sticks, bottles and pans, radio and HUD.

    python sfx_fight.py [names]

Every sound is close and nearly dry: the first milliseconds are the event itself, the ground adds one early reflection
and a short tail glues the layers. Distance, walls and panning belong to the game.
"""
import sys

import numpy as np

import drums as D
import dsp
import fx
from bank import loop_len, put, write_index
from dsp import (SR, TAU, bp, cconv, conv, cyc, dec, eq, fade, hp, lp, modal, norm, place, reson, reverb_ir, rlfo, rng, sat,
                 saw, secs, seg, shaped, svf, tt, undb, unit, white, wrap)
from fx import chirp, grains, metal, noise_hit, pareto, thump

MAKE, SOUNDS = {}, {}


def sound(name, kind, level, count=0, **kw):
    """register fn() or fn(i) for name_1 ... name_count; kw goes to bank.put"""
    def reg(fn):
        for i in range(1, count + 1) if count else (0,):
            nm = f'{name}_{i}' if i else name
            make = (lambda i=i: fn(i)) if i else fn
            MAKE[nm] = make
            SOUNDS[nm] = lambda nm=nm, make=make: put(nm, make(), kind, level, **kw)
        return fn
    return reg


# ================================================================ building blocks
def burst(n, r, bands):
    """noise whose octaves have their own level and decay: bands = {Hz: (dB, t60 seconds)}"""
    fs = np.array(sorted(bands), float)
    lf = np.log2(np.maximum(np.fft.rfftfreq(n, 1 / SR), 10))
    t = tt(n)
    y = np.zeros(n)
    for i, f in enumerate(fs):
        c = np.log2(f)
        up = np.clip((lf - c) / (np.log2(fs[i + 1]) - c), 0, 1) if i + 1 < len(fs) else np.clip((lf - c) / .7, 0, 1)
        dn = np.clip((c - lf) / (c - np.log2(fs[i - 1])), 0, 1) if i else np.clip((c - lf) / .7, 0, 1)
        g, t60 = bands[int(f)]
        b = np.fft.irfft(np.fft.rfft(white(n, r)) * np.cos(np.pi / 2 * np.maximum(up, dn)), n)
        y += unit(b) * undb(g) * 10 ** (-3 * t / t60)
    return y


def blast(n, ms, k=1.6):
    """pressure wave of an explosion (Friedlander): instant rise, `ms` of overpressure, then suction"""
    u = tt(n) / (ms * 1e-3)
    return (1 - u) * np.exp(-k * u)


def ground(key, t=.0042, g=.35, tail=.10, n=3, spread=.05, fc=3800):
    """one hard surface under the event, a few scattered ones around it, and a breath of diffuse sound"""
    r = rng('ground', key)
    ir = np.zeros(secs(spread + .22))
    ir[0] = 1
    for k in range(n):
        q = t if k == 0 else r.uniform(.3, 1) * spread * (k + 1) / n
        place(ir, lp(np.concatenate([[1.0], np.zeros(40)]), fc / (1 + .5 * k), 1), secs(q), g * (.62 ** k) * (1 if k % 2 == 0 else -1))
    m = len(ir) - secs(.004)
    d = lp(white(m, r), fc, 1) * dec(m, .20) * (1 - np.exp(-tt(m) / .012))
    place(ir, d / np.sqrt(np.sum(d ** 2)), secs(.004), tail)
    return ir


def air(y, key, **kw):
    out = conv(y, ground(key, **kw))
    return fade(out, 0, .05)


def slam(y, drive=3.0, thr=-14, ratio=4, rel=.07, ceil=-1.3):
    """microphone overload: fast compression, soft clipping, limiter"""
    y = dsp.compress(norm(y), thr, ratio, .0006, rel, 6)
    y = sat(norm(y), drive, .06)
    return dsp.limiter(norm(y) * 1.12, ceil, .0012, .03)


STEEL = np.array([1.0, 1.52, 2.21, 2.96, 3.87, 5.12, 6.9])


def clack(d, r, f=1150, t60=.03, low=330, g_low=.6, click=.7, chatter=2, tilt=-.25, hi=9000):
    """two machined steel parts meet: they bounce once or twice within a few ms, the frame gives a short thunk"""
    n = secs(d)
    y = np.zeros(n)
    q = 0.0
    for k in range(chatter):
        m = n - secs(q)
        fm = f * STEEL * r.uniform(.95, 1.05, 7)
        z = norm(modal(m, fm, t60 * r.uniform(.6, 1.3, 7) * (fm / f) ** -.55, (fm / f) ** tilt * r.uniform(.5, 1.2, 7), r.uniform(0, TAU, 7)))
        z += click * D.click(m, r, 1400, hi, .006)
        z += g_low * (thump(m, low * 1.5, low, .035, .006) + .5 * modal(m, [low * 2.3], [.02], [1]))
        place(y, z, secs(q), (1, .55, .3)[k] * r.uniform(.85, 1.1))
        q += r.uniform(.0022, .0065)
    return y


def scrape(d, r, f0, f1, rough=90, env=((0, 0), (.25, 1), (.8, .8), (1, 0)), q=1.1):
    """steel sliding in steel, stick-slip roughness"""
    n = secs(d)
    f = np.interp(np.linspace(0, 1, n), [0, 1], [f0, f1])
    y = unit(svf(white(n, r), f, q, 'bp')) + .5 * unit(svf(white(n, r), np.minimum(f * 2.1, 15000), 2.5, 'bp'))
    m = 1 + .8 * np.clip(unit(lp(white(n, r), rough, 1)), -1.2, 2.2)
    return y * m * np.interp(np.linspace(0, 1, n), *np.array(env).T) * .22


def spring(d, r, f=2300, g=1.0):
    n = secs(d)
    k = np.arange(1, 7)
    return g * .2 * norm(modal(n, f * k ** .92 * r.uniform(.98, 1.02, 6), d * .9 / k ** .5, 1 / k)) * (1 + .5 * np.sin(TAU * 61 * tt(n)))


# ================================================================ guns
P = {}          # recipes: numbers that were tuned against measurements and an audio classifier


def noise_bands(tilt, t, hf, pts):
    """drawn octave levels and decays, then tilted (dB per octave around 400 Hz) and stretched"""
    return {f: (g + tilt * np.log2(f / 400), d * t * (hf if f > 1500 else 1)) for f, (g, d) in pts.items()}


SMALL = {90: (-7, .13), 180: (-1, .14), 400: (0, .12), 900: (0, .095), 2000: (-2, .075), 4500: (-5, .055), 10000: (-10, .035)}
BIG = {60: (-4, .24), 140: (0, .25), 320: (0, .20), 800: (-1, .155), 1900: (-2, .12), 4500: (-5, .085), 10000: (-9, .055)}
P['pistol'] = dict(d=.80, ms=.75, bl=1.1, th=.45, f0=330, f1=92, tt=.085, pts=SMALL, tilt=1.8, t=1.95, hf=1.25, tail=-11, tm=3.6, drive=7.6, slap=.0, mech=.11)
P['smg'] = dict(d=.34, ms=.55, bl=1.0, th=.40, f0=360, f1=120, tt=.05, pts=SMALL, tilt=1.4, t=.86, hf=1.15, tail=-21, tm=3.6, drive=7.6, slap=.0, mech=.13)
P['rifle'] = dict(d=1.05, ms=1.05, bl=1.2, th=.55, f0=290, f1=78, tt=.11, pts=SMALL, tilt=1.8, t=2.35, hf=1.15, tail=-9, tm=3.6, drive=8.2, slap=.10, mech=.08)
P['shotgun'] = dict(d=1.15, ms=2.2, bl=.8, th=.95, f0=210, f1=52, tt=.19, pts=BIG, tilt=1.9, t=1.55, hf=1.7, tail=-8, tm=3.0, drive=7.6, slap=.09, mech=0)
P['marksman'] = dict(d=1.55, ms=1.5, bl=1.2, th=.75, f0=240, f1=58, tt=.17, pts=BIG, tilt=2.2, t=1.75, hf=1.35, tail=-7.5, tm=3.8, drive=8.5, slap=.16, mech=0)


def shot(kind, key):
    p, r = P[kind], rng('shot', kind, key)
    n = secs(p['d'])
    t = tt(n)
    k = r.uniform(.96, 1.05)
    bands = {f: (g + r.normal(0, .8), d) for f, (g, d) in noise_bands(p['tilt'], p['t'], p['hf'], p['pts']).items()}
    y = .42 * burst(n, r, bands) * (1 + .22 * np.clip(rlfo(n, r, 90), -2, 2) * np.minimum(t / .02, 1))
    b = blast(n, p['ms'] * k)
    y += p['bl'] * (b + .35 * np.concatenate([np.zeros(secs(.0011)), b[:-secs(.0011)]]))
    y += p['th'] * thump(n, p['f0'] * k, p['f1'] * k, p['tt'], .012, 2.0)
    if kind in ('rifle', 'marksman'):              # the bullet's own shock wave rides on top: two spikes
        for q, s in ((0, 1.0), (.00028 if kind == 'rifle' else .0004, -.9)):
            place(y, hp(np.concatenate([[1.0, .6, .25], np.zeros(200)]), 1500, 1), secs(q), 1.6 * s)
    late = burst(n, r, {f: (g - (3 if f > 3000 else 0), min(d * p['tm'], 1.1)) for f, (g, d) in bands.items()})
    y += .42 * undb(p['tail']) * late * (1 - np.exp(-t / .02)) * (1 + .3 * np.clip(rlfo(n, r, 25), -2, 2))
    if p['slap']:                                  # one wall across the street
        e = lp(y, 2600, 1) * .16
        place(y, conv(e, ground(('slap', kind), n=4, spread=.05, tail=.4))[:n], secs(p['slap'] * k))
    y = slam(air(y, ('shot', kind), t=.0031, g=.40, tail=.12, n=4, spread=.055), p['drive'])[:n]
    if p['mech']:
        a, c = (.021, .046) if kind == 'smg' else (.030, .060)
        place(y, clack(.12, r, 1500, .02, 420, .5, .8), secs(a), p['mech'])
        place(y, clack(.14, r, 1240, .028, 350, .7, .8), secs(c), p['mech'] * 1.1)
    return fade(y, 0, p['d'] * .25)


sound('shot_pistol', 'gun', -12.5, 2, br=80)(lambda i: shot('pistol', i))
sound('shot_smg', 'gun', -14, 2, br=80)(lambda i: shot('smg', i))
sound('shot_rifle', 'gun', -11, 2, br=80)(lambda i: shot('rifle', i))
sound('shot_shotgun', 'gun', -10.5, 1, br=80)(lambda i: shot('shotgun', i))
sound('shot_marksman', 'gun', -10, 1, br=80)(lambda i: shot('marksman', i))


if __name__ == '__main__':
    for nm_ in (sys.argv[1:] or SOUNDS):
        SOUNDS[nm_]()
    write_index()
