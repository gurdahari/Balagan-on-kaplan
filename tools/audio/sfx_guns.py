"""Stage 5, the fighting system, part 1: guns and their mechanics, bullet hits, explosions, fire and smoke.

    python sfx_guns.py [names]

Every sound is close and nearly dry: the first milliseconds are the event itself, the ground adds one early reflection
and a short tail glues the layers. Distance, walls and panning belong to the game.
"""
import sys

import numpy as np

import drums as D
import dsp
import fx
from bank import loop_len, put, write_index
from dsp import (SR, TAU, cconv, conv, cyc, dec, fade, hp, lp, modal, norm, place, reson, rlfo, rng, sat, secs, seg, shaped, svf, tt,
                 undb, unit, white, wrap)
from fx import grains, metal, noise_hit, pareto, thump


def registry():
    """-> (makers, renderers, decorator); @sound(name, kind, level, count) registers fn() or fn(i) for name_1 ... name_count"""
    make_, sounds = {}, {}

    def sound(name, kind, level, count=0, **kw):   # kw goes to bank.put
        def reg(fn):
            for i in range(1, count + 1) if count else (0,):
                nm = f'{name}_{i}' if i else name
                make = (lambda i=i: fn(i)) if i else fn
                make_[nm] = make
                sounds[nm] = lambda nm=nm, make=make: put(nm, make(), kind, level, **kw)
            return fn
        return reg
    return make_, sounds, sound


MAKE, SOUNDS, sound = registry()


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


# one blow = click + pressure thump + noise that dies faster at the top + modes of the thing + crumbs that follow
BLOW = dict(d=.4, click=.8, c_lo=1500, c_hi=12000, c_t=.006, th=.5, f0=260, f1=110, tt=.05, sw=.008,
            ns=.7, fc=900, lo=5, hi=4, nt=.04, nx=.45, att=.0004, md=0, m_lo=300, m_hi=4000, m_n=20, mt=.05, mx=.5, m_tilt=-.2,
            db=0, db_n=60, db_s=.03, db_lo=700, db_hi=6000, db_t=.005, e=0, e_t=.013, g=.18, rev=.04, drive=2.2)
P = {}                       # recipes: name -> parameters, tuned against measurements and an audio classifier
CAST = {}                    # name -> seed, where another throw of the dice sounded better than the first


def R(name, i=0):
    return rng(name, CAST.get(f'{name}_{i}' if i else name, i))


def blow(p, r, k=1.0):
    """k scales all frequencies: a bigger or smaller thing"""
    p = {**BLOW, **p}
    n = secs(p['d'])
    f = np.array([62, 125, 250, 500, 1000, 2000, 4000, 8000, 15000], float)
    o = np.log2(f / (p['fc'] * k))
    bands = {int(a): (-(p['hi'] if q > 0 else -p['lo']) * q, float(np.clip(p['nt'] * 2 ** (-q * p['nx']), .004, 1.5))) for a, q in zip(f, o)}
    x = burst(n, r, bands)
    a = max(2, secs(p['att']))
    x[:a] *= np.linspace(0, 1, a)
    y = p['ns'] * x + p['click'] * D.click(n, r, p['c_lo'], p['c_hi'], p['c_t']) + p['th'] * thump(n, p['f0'] * k, p['f1'] * k, p['tt'], p['sw'], 1.7)
    if p['md']:
        m = int(p['m_n'])
        q = np.sort(p['m_lo'] * k * (p['m_hi'] / p['m_lo']) ** r.random(m))
        y += p['md'] * norm(modal(n, q, p['mt'] * (q / (p['m_lo'] * k)) ** -p['mx'] * r.uniform(.7, 1.3, m), (q / p['m_lo']) ** p['m_tilt'] * r.uniform(.4, 1.2, m), r.uniform(0, TAU, m)))
    if p['db']:
        m = int(p['db_n'])
        q = r.gamma(1.4, p['db_s'], m) + .003
        y += p['db'] * norm(grains(n, q, p['db_lo'] * (p['db_hi'] / p['db_lo']) ** r.random(m), p['db_t'] * r.uniform(.5, 1.6, m), pareto(r, m, 1.45, 7) * np.exp(-q / (p['db_s'] * 2.5)), r))
    if p['e']:                                     # it touches twice
        y += p['e'] * lp(np.concatenate([np.zeros(secs(p['e_t'])), y])[:n], 3500, 1)
    y = conv(y, ground(('blow', p['e_t']), g=p['g'], tail=p['rev']))[:n]
    return fade(sat(norm(y) * 1.3, p['drive']), 0, p['d'] * .35)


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


def noise_bands(tilt, t, hf, pts):
    """drawn octave levels and decays, then tilted (dB per octave around 400 Hz) and stretched"""
    return {f: (g + tilt * np.log2(f / 400), d * t * (hf if f > 1500 else 1)) for f, (g, d) in pts.items()}


SMALL = {90: (-7, .13), 180: (-1, .14), 400: (0, .12), 900: (0, .095), 2000: (-2, .075), 4500: (-5, .055), 10000: (-10, .035)}
BIG = {60: (-4, .24), 140: (0, .25), 320: (0, .20), 800: (-1, .155), 1900: (-2, .12), 4500: (-5, .085), 10000: (-9, .055)}
P['shot_pistol'] = dict(d=0.8, ms=0.288, bl=2.14, th=0.356, f0=334, f1=92.8, tt=0.145, pts=SMALL, tilt=2.09, t=1.96, hf=0.879, tail=-11.2, tm=7.49, drive=9.65,
                        slap=0, mech=0.193)
P['shot_smg'] = dict(d=0.34, ms=0.214, bl=0.7, th=0.358, f0=473, f1=162, tt=0.115, pts=SMALL, tilt=1.74, t=2.24, hf=1.15, tail=-22.2, tm=1.38, drive=10.3, slap=0,
                     mech=0.0886)
P['shot_rifle'] = dict(d=1.05, ms=0.404, bl=1.75, th=0.743, f0=215, f1=85, tt=0.286, pts=SMALL, tilt=1.06, t=3.6, hf=0.956, tail=-8.9, tm=3.75, drive=11.1,
                       slap=0.234, mech=0.0346)
P['shot_shotgun'] = dict(d=1.15, ms=1.12, bl=1.4, th=1.28, f0=156, f1=44.8, tt=0.494, pts=BIG, tilt=1.48, t=0.871, hf=0.654, tail=-6.55, tm=7.8, drive=8.06,
                         slap=0.0373, mech=0)
P['shot_marksman'] = dict(d=1.55, ms=0.577, bl=0.476, th=0.556, f0=178, f1=65.5, tt=0.442, pts=BIG, tilt=3.42, t=1.83, hf=0.75, tail=-5.56, tm=3.8, drive=11.5,
                          slap=0.0738, mech=0)


def shot(kind, key):
    p, r = P['shot_' + kind], rng('shot', kind, CAST.get(f'shot_{kind}_{key}', key))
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


def far_shots(key, taps, d, rt, low):
    """a shot some streets away: a blunt pop, then the sound rolls between the houses"""
    r = rng('far', key)
    n = secs(d)
    m = secs(.4)
    dry = burst(m, r, {90: (low - 6, .16), 200: (low, .15), 420: (1, .12), 900: (0, .085), 1900: (-5, .05), 4200: (-15, .022)})
    dry += .55 * thump(m, 210, 92, .10, .015, 1.6) + .5 * blast(m, 2.6)
    dry[:secs(.003)] *= np.linspace(0, 1, secs(.003))
    ir = np.zeros(n)
    for i, (tq, g) in enumerate(taps):             # house fronts: every bounce is duller and more smeared
        k = secs(.012 + .035 * i ** .8)
        h = lp(white(k, r) * np.hanning(k), 3600 * .80 ** i, 1)
        place(ir, h / np.sqrt(np.sum(h ** 2)), secs(tq), g)
    diffuse = dsp.reverb_ir({125: rt, 250: rt, 500: rt * .92, 1000: rt * .72, 2000: rt * .45, 4000: rt * .22}, rng('farroom', key),
                            pre=.02, build=.09, er=0, hi=4200, lo=90, ch=1)[:n]
    place(ir, np.ravel(diffuse)[:n], 0, .95)
    y = conv(dry, ir)[:n]
    y = sat(dsp.compress(norm(y), -18, 2.2, .003, .15) * 1.5, 2.0)
    return fade(y, 0, d * .3)


@sound('shot_far', 'gun', -20, 2, br=64)
def shot_far(i):
    return far_shots(i, *(([(0, .9), (.085, .42), (.16, .40), (.29, .30), (.47, .24), (.74, .15)], 2.2, 1.9, -1),
                          ([(0, .7), (.055, .55), (.21, .38), (.36, .30), (.60, .20), (.95, .12)], 2.5, 2.3, 1))[i - 1])


@sound('shot_muffled', 'gun', -20, 1, br=64)
def shot_muffled(i):
    """silenced pistol: a hard puff of gas and the slide, louder than in films"""
    r = rng('muffled')
    n = secs(.42)
    y = .55 * burst(n, r, {150: (-7, .06), 350: (0, .075), 800: (1, .07), 1800: (0, .055), 4000: (-4, .045), 9000: (-9, .05)})
    y += .45 * thump(n, 260, 110, .05, .010, 1.6) + .25 * blast(n, 1.2)
    y += .10 * burst(n, r, {900: (-6, .25), 2500: (0, .30), 6000: (0, .28), 12000: (-6, .2)}) * (1 - np.exp(-tt(n) / .008))
    y = slam(air(y, 'muffled', g=.28, tail=.08), 2.6, -12, 3)[:n]
    place(y, clack(.12, r, 1500, .022, 420, .6, .9), secs(.026), .42)
    place(y, clack(.14, r, 1240, .030, 350, .8, .9), secs(.062), .50)
    return fade(y, 0, .1)


@sound('taser_zap_loop', 'gun', -21, loop=True, br=64, file_lufs=-15)
def taser():
    """electric arc: 25 discharges a second, each one a snap with a sizzle, and the hum of the coil"""
    r = rng('taser')
    L = loop_len(1.2)
    m = 30
    y = np.zeros(L)
    for k in range(m):
        q = secs(.036)
        z = 1.0 * D.click(q, r, 2500, 14000, .006) + .7 * noise_hit(q, r, [(1200, -8), (3500, 0), (8000, 0), (14000, -5)], .022, .0002)
        z += .5 * norm(modal(q, r.uniform(1500, 5200, 6), r.uniform(.004, .014, 6), r.uniform(.4, 1, 6)))
        z += .10 * thump(q, 900, 420, .010, .003)
        t0 = (k + r.normal(0, .035)) / m * L
        wrap(y, z, t0, r.uniform(.65, 1.15))
        for _ in range(r.integers(0, 3)):          # re-strikes
            wrap(y, z[:secs(.012)], t0 + secs(r.uniform(.004, .022)), r.uniform(.12, .4))
    p = np.arange(L) / L
    hum = sum(g * np.sin(TAU * 120 * h * p + r.uniform(0, 6)) for h, g in ((1, .6), (2, 1), (3, .5), (4, .7), (6, .4), (8, .3), (11, .2)))
    y += .010 * hum * (1 + .3 * rlfo(L, r, 12))
    y += .09 * shaped(L, r, [(1500, -14), (4000, -2), (8000, 0), (14000, -4)]) * dsp.bumps(L, r, 60, .9)
    y = cyc(lambda s: sat(unit(s) * .35, 1.8), y)
    return .7 * y + .22 * cconv(y, ground('taser', n=3, tail=.25))


@sound('gas_launch', 'gun', -16, 1, br=64)
def gas_launch(i):
    """40 mm launcher: a hollow tube coughs"""
    r = rng('gaslaunch')
    n = secs(.75)
    t = tt(n)
    y = .55 * burst(n, r, {80: (-5, .16), 170: (0, .16), 360: (0, .12), 800: (-3, .08), 2000: (-7, .06), 5000: (-13, .05)})
    y += .5 * blast(n, 2.6) + .9 * thump(n, 260, 105, .12, .022, 1.6)
    f = 168 * np.array([1, 2.02, 3.05, 4.1])        # the barrel
    y += .75 * norm(modal(n, f, [.17, .12, .09, .07], [1, .6, .4, .25]) * (1 - np.exp(-t / .002)))
    y += .10 * unit(svf(white(n, r), 500 + 2600 * np.exp(-t / .07), .8, 'bp')) * seg([(0, 0), (.02, 1), (.18, .5), (.5, .08), (.75, 0)], n)
    y = slam(air(y, 'launch', g=.35, tail=.12), 3.4, -14, 3)[:n]
    place(y, clack(.1, r, 1300, .025, 380, .8, .6), secs(.055), .10)
    return fade(y, 0, .2)


# ---------------------------------------------------------------- handling
def spots(d, *parts):
    """parts: (time, signal, gain) on a short timeline"""
    y = np.zeros(secs(d))
    for t, z, g in parts:
        place(y, z, secs(t), g)
    return fade(air(y, 'hands', g=.22, tail=.05)[:len(y)], .0005, .03)


@sound('dry_click', 'gun', -32, br=64)
def dry_click():
    r = rng('dryclick')
    return spots(.14, (0, clack(.09, r, 2100, .016, 620, .35, 1.0, 1), .5), (.016, clack(.1, r, 1650, .020, 480, .5, 1.0, 2), 1.0))


@sound('mag_out', 'gun', -29, br=64)
def mag_out():
    r = rng('magout')
    return spots(.40, (0, clack(.08, r, 2300, .014, 700, .3, .9, 1), .55), (.022, scrape(.15, r, 1900, 3300, 130), .55),
                 (.03, spring(.10, r, 1900), .3), (.165, clack(.10, r, 1350, .022, 430, .7, .7, 2), .55), (.19, scrape(.12, r, 900, 500, 40), .22))


@sound('mag_in', 'gun', -28, br=64)
def mag_in():
    r = rng('magin')
    return spots(.40, (0, clack(.08, r, 1700, .014, 520, .5, .6, 2), .30), (.012, scrape(.11, r, 2600, 1700, 120), .50),
                 (.118, clack(.18, r, 1050, .030, 300, 1.0, .9, 3), 1.0), (.121, thump(secs(.1), 230, 120, .05, .008), .5))


@sound('slide_rack', 'gun', -27, br=64)
def slide_rack():
    r = rng('sliderack')
    return spots(.46, (0, scrape(.10, r, 1500, 3600, 160), .60), (.088, clack(.12, r, 1500, .024, 420, .6, .8, 2), .75), (.09, spring(.10, r, 1500), .35),
                 (.205, scrape(.045, r, 3800, 1700, 180), .6), (.243, clack(.2, r, 1180, .036, 330, .9, 1.0, 3), 1.0))


@sound('bolt_rack', 'gun', -27, br=64)
def bolt_rack():
    """rifle bolt: lift, back, forward, down"""
    r = rng('boltrack')
    return spots(.80, (0, clack(.10, r, 1250, .026, 360, .7, .8, 2), .65), (.075, scrape(.13, r, 1100, 2700, 120), .60),
                 (.195, clack(.14, r, 1000, .034, 300, .9, .8, 2), .80), (.355, scrape(.12, r, 2500, 1200, 120), .60),
                 (.468, clack(.14, r, 1080, .036, 310, .9, .9, 3), .95), (.565, clack(.16, r, 1500, .026, 400, .7, 1.0, 2), .75))


@sound('shell_in', 'gun', -29, br=64)
def shell_in():
    """a cartridge is thumbed into the tube against the spring"""
    r = rng('shellin')
    q = secs(.2)
    husk = norm(modal(q, np.array([310, 560, 940, 1500]) * r.uniform(.95, 1.05, 4), [.035, .03, .02, .014], [1, .8, .6, .3])) + .4 * noise_hit(q, r, [(300, -4), (900, 0), (3000, -10)], .02)
    return spots(.40, (0, husk, .40), (.03, scrape(.13, r, 1200, 1900, 70, q=.8), .45), (.06, spring(.12, r, 1300), .35),
                 (.155, clack(.16, r, 1700, .020, 520, .6, 1.0, 2), 1.0), (.158, husk, .35))


@sound('pump', 'gun', -23, br=64)
def pump():
    r = rng('pump')
    return spots(.62, (0, scrape(.10, r, 900, 2200, 110), .60), (.085, clack(.2, r, 780, .045, 240, 1.2, .9, 3), 1.0), (.09, thump(secs(.12), 210, 105, .06, .01), .55),
                 (.235, scrape(.09, r, 2300, 950, 110), .60), (.318, clack(.24, r, 860, .050, 260, 1.2, 1.0, 3), 1.0), (.322, thump(secs(.12), 230, 115, .06, .01), .60))


@sound('casing', 'gun', -31, 3, br=64)
def casing(i):
    """an empty brass case tumbles on paving stone"""
    r = rng('casing', i)
    f0 = (3350, 3900, 2650)[i - 1]
    k = np.array([1, 1.47, 2.12, 2.76, 3.49, 4.4])
    y = np.zeros(secs((.62, .55, .80)[i - 1]))
    t, gap, g = 0.0, (.155, .125, .19)[i - 1], 1.0
    while t < len(y) / SR - .05 and g > .03:
        q = secs(.26)
        z = norm(modal(q, f0 * k * (1 + r.normal(0, .006, 6)), np.array([.16, .13, .10, .07, .05, .035]) * r.uniform(.7, 1.2), [.7, 1, .8, .7, .5, .35] * r.uniform(.4, 1.3, 6), r.uniform(0, TAU, 6)))
        z += .45 * D.click(q, r, 2500, 13000, .0035) + .10 * noise_hit(q, r, [(400, -4), (1200, 0), (4000, -6)], .012)
        place(y, z, secs(t), g)
        t += gap * r.uniform(.85, 1.12)
        gap *= r.uniform(.60, .72)
        g *= r.uniform(.52, .68)
        if gap < .018:                             # it rolls to rest
            for u in range(6):
                place(y, z[:secs(.03)], secs(t + u * r.uniform(.016, .026)), g * .8 ** u)
            break
    return fade(air(y, 'casing', g=.2, tail=.08)[:len(y)], 0, .06)


@sound('whiz', 'gun', -24, 3, br=64)
def whiz(i):
    """a bullet passes the ear: torn air that drops in pitch, with the small snap of the shock wave"""
    r = rng('whiz', i)
    d, f0, f1, tp, sn = ((.38, 5200, 1150, .085, .5), (.30, 6800, 1700, .060, .8), (.50, 4200, 800, .120, .25))[i - 1]
    n = secs(d)
    t = tt(n)
    v = 1 / (1 + np.exp((t - tp) / (.016 + .007 * i)))     # doppler s-curve
    f = f1 + (f0 - f1) * v
    e = np.where(t < tp, (t / tp) ** 2.2, np.exp(-(t - tp) / (d * .17)))
    y = sum(g * unit(svf(white(n, r), np.minimum(f * k, 16500), q, 'bp')) for k, g, q in ((1, 1, 2.6), (1.9, .55, 3), (.45, .5, 1.4), (3.1, .22, 3)))
    y *= e * (1 + .25 * np.sin(TAU * np.cumsum(170 + 120 * v) / SR))
    place(y, hp(np.concatenate([[1.0, .4, -1.1, -.4], np.zeros(120)]), 1200, 1), secs(tp - .002), sn)
    return fade(air(y, 'whiz', g=.18, tail=.06)[:n], .002, d * .35)


@sound('ricochet', 'gun', -23, 2, br=64)
def ricochet(i):
    """it hits stone and leaves as a tumbling, howling splinter"""
    r = rng('ricochet', i)
    d, f0, f1, fl, bend = ((.80, 4300, 820, 74, .30), (.62, 5600, 1500, 108, .24))[i - 1]
    n = secs(d)
    t = tt(n)
    wob = np.cumsum(fl * np.interp(t, [0, d], [1.35, .6]) * (1 + .12 * rlfo(n, r, 14))) / SR      # tumbling
    f = (f1 + (f0 - f1) * np.exp(-t / (d * bend))) * (1 + .035 * np.sin(TAU * wob) + .012 * rlfo(n, r, 90))
    ph = dsp.phase(f)
    a = (1 - np.exp(-t / .006)) * np.exp(-t / (d * .22))
    trem = np.abs(np.sin(np.pi * wob)) ** 1.6
    y = a * (.15 + .85 * trem) * sum(g * np.sin(k * ph + 1.7 * k) for k, g in ((1, 1), (2.01, .55), (3.02, .34), (4.05, .2)))
    y = .30 * y + .30 * a * (.3 + .7 * trem) * unit(svf(white(n, r), np.minimum(f * 1.4, 15000), 2.2, 'bp'))
    place(y, stone_hit(r, .18), 0, 1.0)
    return fade(air(y, 'rico', g=.3, tail=.10)[:n], 0, d * .3)


# ================================================================ bullet hits
def stone_hit(r, d, low=1.0):
    n = secs(d)
    y = 1.1 * D.click(n, r, 1800, 13000, .010) + .75 * noise_hit(n, r, [(250, -8), (900, -2), (2600, 0), (6500, -1), (13000, -6)], .055, .0002)
    y += .5 * low * thump(n, 420, 170, .035, .005) + .4 * norm(modal(n, r.uniform(700, 4200, 9), r.uniform(.008, .03, 9), r.uniform(.4, 1, 9)))
    return y


def debris(n, r, m, t0, scale, lo, hi, t60=(.002, .008), k=1.6):
    t = t0 + r.gamma(1.5, scale, m)
    return norm(grains(n, t, lo * (hi / lo) ** r.random(m), r.uniform(*t60, m), pareto(r, m, k, 7) * np.exp(-(t - t0) / (scale * 3)), r))


@sound('hit_concrete', 'impact', -21, 2, br=64)
def hit_concrete(i):
    """a crater in a wall: hard crack, plaster dust, chips that fall"""
    r = rng('hitconcrete', i)
    n = secs(.60)
    y = 1.2 * stone_hit(r, .60) + .75 * debris(n, r, 70, .012, (.045, .060)[i - 1], 900, 6500, (.002, .009), 1.35)
    y += .055 * shaped(n, r, [(400, -10), (1500, 0), (5000, -2), (12000, -8)]) * seg([(0, 0), (.02, 1), (.10, .5), (.3, .05), (.60, 0)], n)
    return fade(sat(air(y, 'hits', g=.25, tail=.05)[:n] * 1.4, 2.0), 0, .15)


@sound('hit_metal', 'impact', -20, 3, br=64)
def hit_metal(i):
    """car door, lamp post, steel shutter"""
    r = rng('hitmetal', i)
    n = secs((.70, .85, .75)[i - 1])
    crack = 1.0 * D.click(n, r, 1800, 13000, .006) + .35 * noise_hit(n, r, [(700, -6), (2500, 0), (7000, 0), (14000, -5)], .03, .0002)
    if i == 1:                                     # thin sheet: a dense cloud of modes, the high ones ring too
        y = norm(metal(n, r, 330, 7600, 90, .16, .34, -.10)) + .5 * norm(metal(n, r, 180, 700, 7, .10, .16, -.2)) + crack + .35 * thump(n, 260, 130, .04)
        y *= 1 + .25 * np.sin(TAU * 31 * tt(n) + 1)
    elif i == 2:                                   # tube: rings
        f = 660 * np.array([1, 2.72, 5.25, 8.4, 1.51, 3.9])
        y = norm(modal(n, f, [.60, .55, .42, .28, .35, .3], [.55, 1, .85, .5, .3, .4]) + modal(n, f * 1.0045, [.55, .5, .40, .26, .3, .28], [.35, .6, .5, .3, .15, .25], 1.2))
        y += 1.1 * crack + .5 * norm(metal(n, r, 900, 9000, 40, .03, .12, 0))
    else:                                          # slats rattle against each other
        y = norm(metal(n, r, 520, 8200, 60, .07, .22, -.05)) + crack
        for q, g in ((.027, .6), (.050, .45), (.083, .36), (.118, .26), (.171, .20), (.23, .11)):
            z = norm(metal(secs(.22), r, 640, 7600, 34, .04, .15, 0)) + .5 * D.click(secs(.22), r, 2000, 11000, .004)
            place(y, z, secs(q + r.uniform(-.005, .005)), g)
    return fade(sat(air(y, 'hits', g=.22, tail=.05)[:n] * 1.2, 1.9), 0, .2)


@sound('hit_glass', 'impact', -22, 2, br=64)
def hit_glass(i):
    """a small hole and a few cracks, the pane stays"""
    r = rng('hitglass', i)
    n = secs(.6)
    y = .9 * D.click(n, r, 2500, 15000, .008) + .5 * noise_hit(n, r, [(900, -10), (3000, -1), (7000, 0), (14000, -4)], .04, .0002)
    y += .45 * norm(modal(n, np.array([690, 1180, 1730, 2520]) * (1, 1.12)[i - 1], [.05, .06, .05, .04], [1, .8, .7, .5]))
    t = np.sort(np.concatenate([[.0], r.exponential(.045, 16)]))
    y += .60 * norm(fx.shards(n, r, t, pareto(r, 17, 1.5, 4) * np.exp(-t / .12), 2600, 11000, 5, (.03, .16)))
    return fade(air(y, 'hits', g=.2, tail=.06)[:n], 0, .15)


@sound('glass_shatter', 'impact', -16, 2, br=80)
def glass_shatter(i):
    """a shop window comes down: crack, the sheet drops, a rain of pieces"""
    r = rng('shatter', i)
    d = (2.1, 1.8)[i - 1]
    n = secs(d)
    y = 1.0 * D.click(n, r, 1500, 14000, .012) + .8 * noise_hit(n, r, [(250, -8), (1200, -3), (3500, 0), (8000, 0), (14000, -4)], .16, .0004)
    y += .55 * thump(n, 210, 95, .10, .02) + .5 * norm(modal(n, r.uniform(420, 2600, 18), r.uniform(.05, .16, 18), r.uniform(.4, 1, 18)))
    for t0, sc, m, g, lo in ((.0, .07, 170, 1.0, 2000), ((.24, .17)[i - 1], .10, 260, 1.15, 1900), ((.42, .33)[i - 1], .30, 260, .62, 2300)):
        t = t0 + r.gamma(1.4, sc, m)
        t = t[t < d - .1]
        y += g * norm(fx.shards(n, r, t, pareto(r, len(t), 1.45, 9) * np.exp(-(t - t0) / (sc * 3.2)), lo, 12000, 5, (.03, .28)))
    place(y, noise_hit(n, r, [(300, -8), (1500, -1), (4500, 0), (12000, -3)], .28, .012), secs((.24, .17)[i - 1]), .5)
    y = dsp.compress(norm(air(y, 'hits', g=.25, tail=.09)[:n]), -20, 2.4, .003, .12)
    return fade(sat(norm(y) * 1.3, 1.8), 0, .3)


P['hit_wood'] = dict(d=.4, click=1.59, c_lo=1540, c_hi=8150, c_t=.00231, th=.177, f0=372, f1=111, tt=.0175, sw=.00759, ns=1, fc=1920, lo=6.21, hi=3.55, nt=.0162, nx=1.15,
                     att=.0004, md=1.44, m_lo=459, m_hi=5030, m_n=7, mt=.0988, mx=.638, m_tilt=0, db=1.28, db_n=105, db_s=.00515, db_lo=519, db_hi=4670, db_t=.00452,
                     e_t=.00535, g=.0896, rev=.0163, drive=1.58)
P['hit_dirt'] = dict(d=.50, click=.2, th=.9, f0=190, f1=78, tt=.055, sw=.010, ns=.9, fc=300, hi=3.5, nt=.055, nx=.3, att=.001,
                     db=.5, db_n=120, db_s=.045, db_lo=450, db_hi=3600, db_t=.004, drive=2.0)
P['hit_body'] = dict(d=.26, click=.35, c_lo=900, c_hi=8000, th=1.0, f0=250, f1=96, tt=.045, ns=.9, fc=700, lo=3, hi=4, nt=.03, e=.25, e_t=.014, drive=2.4)


@sound('hit_wood', 'impact', -22, 2, br=64)
def hit_wood(i):
    """a door or a kiosk plank: knock, torn fibres, a few splinters"""
    return blow(P['hit_wood'], R('hit_wood', i), (1, 1.18)[i - 1])


@sound('hit_dirt', 'impact', -23, 1, br=64)
def hit_dirt(i):
    """lawn or flower bed: a dull thud, crumbs of earth rain back"""
    return blow(P['hit_dirt'], R('hit_dirt', i))


@sound('hit_body', 'impact', -21, 3, br=64)
def hit_body(i):
    """cloth and flesh: short, dull, no ring"""
    return blow(P['hit_body'], R('hit_body', i), (1, .86, 1.15)[i - 1])


# ================================================================ blasts, fire, smoke
@sound('tyre_burst', 'impact', -14, br=80)
def tyre_burst():
    """bang, the air rushes out, the rubber slaps the rim"""
    r = rng('tyre')
    n = secs(1.05)
    t = tt(n)
    y = .45 * burst(n, r, {80: (-6, .16), 180: (0, .19), 420: (1, .17), 1000: (0, .14), 2300: (-1, .11), 5200: (-3, .09), 11000: (-7, .06)})
    y += 1.0 * blast(n, 2.4) + .55 * thump(n, 250, 88, .10, .014, 1.7)
    hiss = shaped(n, r, [(500, -12), (1500, -3), (4000, 0), (9000, -2), (15000, -8)]) * seg([(0, 0), (.02, 1), (.12, .7), (.45, .16), (.8, .02), (1.05, 0)], n)
    y += .16 * hiss * (1 + .5 * np.sin(TAU * np.cumsum(np.interp(t, [0, .8], [46, 17])) / SR))
    for q, g in ((.105, .5), (.175, .38), (.262, .26), (.37, .15)):
        z = noise_hit(secs(.12), r, [(150, -3), (450, 0), (1400, -3), (4000, -12)], .05, .001) + .7 * thump(secs(.12), 190, 100, .05, .01)
        place(y, z, secs(q + r.uniform(-.008, .008)), g)
    return fade(slam(air(y, 'tyre', g=.35, tail=.10)[:n], 4.0), 0, .3)


def explosion(key, d, boom, size, junk):
    r = rng('explosion', key)
    n = secs(d)
    t = tt(n)
    # shock: a crack for the first 60 ms, then the fireball: noise whose top end closes while the bottom keeps rolling
    y = .55 * burst(n, r, {45: (-8, 1.1), 90: (0, 1.25), 180: (1, 1.1), 400: (0, .85), 900: (-1, .60), 2000: (-2, .42), 4500: (-4, .28), 10000: (-8, .16)})
    y *= 1 + .45 * np.clip(rlfo(n, r, 13), -1.8, 2.5) * np.minimum(t / .15, 1)
    y += 1.1 * blast(n, 5.5 * size, 1.3) + 1.2 * thump(n, boom * 3.4, boom, .55 * size, .045, 2.0)
    for q, g in ((.0, 1.0), (.0009, -.8), (.021, .45), (.034, .4)):
        place(y, D.click(secs(.05), r, 700, 12000, .012), secs(q), 1.4 * g)
    second = burst(n, r, {70: (0, 1.2), 150: (1, 1.0), 350: (-1, .7), 800: (-5, .45), 2000: (-11, .3)}) * seg([(0, 0), (.09, 0), (.16, 1), (d, 1)], n)
    y += .45 * second
    y = conv(y, ground(('boom', key), t=.006, g=.45, tail=.35, n=6, spread=.16, fc=2600))[:n]
    y = slam(y, 6.0, -20, 5, .22)
    # what comes down again: stones, sheet metal, glass
    m = int(150 * junk)
    q = .22 + r.gamma(2.2, .26, m)
    q = np.sort(q[q < d - .15])
    a = pareto(r, len(q), 1.35, 9) * np.exp(-np.maximum(q - .7, 0) / .75)
    rain = norm(grains(n, q, 500 * 11 ** r.random(len(q)), r.uniform(.003, .012, len(q)), a, r))
    k = max(4, len(q) // 9)
    rain += .5 * norm(fx.shards(n, r, r.choice(q, k), pareto(r, k, 1.6, 4), 1900, 8000, 4, (.03, .14)))
    rain += .5 * norm(fx.crunch(n, r, r.choice(q, k), pareto(r, k, 1.5, 5), 380, 5200, 6, (.02, .13)))
    y += .30 * air(rain, 'rain', g=.3, tail=.2)[:n]
    return fade(dsp.limiter(y, -1.3), 0, d * .4)


@sound('explosion', 'impact', -9, 2, br=80)
def explosions(i):
    return explosion(i, *((2.8, 52, 1.0, 1.0), (3.2, 44, 1.35, 1.5))[i - 1])


@sound('explosion_far', 'impact', -18, br=64)
def explosion_far():
    """a kilometre away: pressure first, then a long roll"""
    r = rng('explosionfar')
    d = 3.4
    n = secs(d)
    t = tt(n)
    m = secs(1.1)
    dry = burst(m, r, {45: (-4, .7), 90: (0, .75), 190: (1, .6), 420: (-1, .42), 950: (-7, .25), 2100: (-16, .12)}) + .8 * thump(m, 120, 47, .45, .04, 1.6)
    dry[:secs(.010)] *= np.linspace(0, 1, secs(.010))
    ir = np.zeros(n)
    for i, (q, g) in enumerate(((0, 1), (.19, .5), (.42, .42), (.78, .33), (1.25, .2), (1.8, .12))):
        k = secs(.03 + .06 * i)
        h = lp(white(k, r) * np.hanning(k), 2200 * .78 ** i, 1)
        place(ir, h / np.sqrt(np.sum(h ** 2)), secs(q), g)
    room = np.ravel(dsp.reverb_ir({63: 2.6, 125: 2.6, 250: 2.4, 500: 1.9, 1000: 1.2, 2000: .6}, r, pre=.03, build=.15, er=0, hi=2600, lo=45, ch=1))[:n]
    place(ir, room, 0, .8)
    y = conv(dry, ir)[:n] * (1 + .25 * np.clip(rlfo(n, r, 7), -2, 2) * np.minimum(t / .4, 1))
    y = sat(dsp.compress(norm(y), -18, 2.5, .006, .25) * 1.5, 2.2)
    return fade(y, .002, 1.1)


@sound('fire_loop', 'ambience', -25, loop=True, br=64)
def fire_loop():
    """a burning car or barrel: flames flap, wood and plastic crackle"""
    r = rng('fire')
    L = loop_len(5.6)
    flap = dsp.bumps(L, r, 7, .55) * (1 + .3 * rlfo(L, r, 19))
    y = .55 * shaped(L, r, [(40, -10), (80, 0), (180, 0), (420, -6), (900, -13), (2500, -20), (7000, -28), (14000, -38)]) * flap
    y += .16 * shaped(L, r, [(300, -8), (700, 0), (1800, -2), (4500, -6), (10000, -14)]) * dsp.bumps(L, r, 11, .8)
    m = 330                                        # crackle: many ticks, few loud pops, in small volleys
    c = r.uniform(0, L / SR, 40)
    q = (np.concatenate([r.uniform(0, L / SR, m // 3), r.choice(c, m - m // 3) + r.exponential(.045, m - m // 3)])) % (L / SR)
    a = pareto(r, m, 1.25, 16)
    f = np.where(a > 4, 420 * 6 ** r.random(m), 900 * 9 ** r.random(m))
    y += .23 * grains(L, q, f, r.uniform(.0025, .012, m), a, r, att=.0001, ring=True)
    y += .10 * grains(L, q, f * r.uniform(1.6, 2.7, m), r.uniform(.002, .006, m), a, r, att=.0001, ring=True)
    return cyc(lambda s: sat(norm(s) * 1.6, 1.8), y)


@sound('smoke_hiss_loop', 'ambience', -27, loop=True, br=64)
def smoke_hiss_loop():
    """a smoke canister: gas pushes through a small hole, sputters, the can hums along"""
    r = rng('smokehiss')
    L = loop_len(3.2)
    y = 1.0 * shaped(L, r, [(250, -26), (700, -14), (1600, -4), (3000, 0), (5500, -1), (9000, -5), (15000, -12)]) * (1 + .16 * rlfo(L, r, 9) + .12 * rlfo(L, r, 45))
    y += .25 * unit(reson(shaped(L, r, [(300, -6), (1000, 0), (4000, -6)]), 1180, 5)) * (1 + .4 * rlfo(L, r, 14))
    y += .16 * shaped(L, r, [(50, -8), (110, 0), (260, -4), (600, -16)]) * dsp.bumps(L, r, 13, .7)
    m = 26
    y += .8 * grains(L, r.uniform(0, L / SR, m), 700 * 5 ** r.random(m), r.uniform(.004, .014, m), pareto(r, m, 1.6, 4) * .5, r, ring=True)
    return y


@sound('extinguisher_loop', 'ambience', -22, loop=True, br=64)
def extinguisher_loop():
    """powder extinguisher: a hard, wide, roaring jet out of a horn"""
    r = rng('extinguisher')
    L = loop_len(3.0)
    n0 = shaped(L, r, [(80, -10), (200, -5), (500, -1), (1200, 0), (3000, -1), (7000, -3), (14000, -9)])
    y = 1.0 * n0 * (1 + .10 * rlfo(L, r, 11) + .20 * rlfo(L, r, 70))
    for f, q, g in ((420, 3, .30), (980, 3.5, .38), (1750, 4, .25)):
        y += g * unit(reson(n0, f, q)) * (1 + .3 * rlfo(L, r, 25))
    y += .30 * shaped(L, r, [(40, -6), (90, 0), (220, -5), (500, -18)]) * dsp.bumps(L, r, 16, .6)
    return cyc(lambda s: sat(unit(s) * .45, 1.6), y)


if __name__ == '__main__':
    for nm_ in (sys.argv[1:] or SOUNDS):
        SOUNDS[nm_]()
    write_index()
