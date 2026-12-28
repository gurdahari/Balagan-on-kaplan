"""Stage 1, the driving set: engines, tyres, crashes, horns, sirens, doors, street day / night."""
import sys

import numpy as np

import dsp
import fx
from bank import loop_len, put, write_index
from dsp import (SR, TAU, bp, cconv, conv, cyc, dec, eq, fade, haas, hp, lp, norm, pan, place, reson, reson_bank,
                 reverb_ir, rlfo, rng, sat, saw, secs, seg, shaped, svf, tt, undb, unit, vdelay, white, wrap)

I4 = (0, 180, 360, 540)
I6 = (0, 120, 240, 360, 480, 600)
SOUNDS = {}


def sound(fn):
    SOUNDS[fn.__name__] = fn
    return fn


def street_ir(key='street', rt=1.1, ch=1, **k):
    return reverb_ir({125: rt * .9, 500: rt, 2000: rt * .75, 6000: rt * .4}, rng('ir', key), pre=.018, build=.03,
                     er=9, er_len=.09, er_gain=.9, hi=7000, ch=ch, **k)


# ================================================================ engines
T_LOW = (-13, -6, -5, -6, -8, -10.5, -13.5, -18.5, -26, -36)
T_MID = (-26, -9, -6, -4.5, -7, -9.5, -13.5, -19, -27, -37)
T_HIGH = (-36, -20, -8, -5, -5.5, -8, -12, -17.5, -25, -35)


def petrol(band):
    if band == 'low':
        return 1000, fx.engine('petrol-low', 1000, I4, 3.6, spread=.16, jit_a=.10, jit_t=2.4, off=4, rise=6, fall=50, muff=430,
                               direct=.34, turb=.42, turb_band=(250, 5000), intake=(240, 1.8, .28), ticks=.10,
                               whines=((6.2, .012), (18, .008)), hiss=.03, wob=9, drive=1.3, target=T_LOW)
    if band == 'mid':
        return 2600, fx.engine('petrol-mid', 2600, I4, 3.4, spread=.16, jit_a=.07, jit_t=1.6, off=4, rise=3.6, fall=46, muff=650,
                               direct=.45, turb=.5, turb_band=(300, 5500), intake=(290, 1.8, .45), ticks=.06,
                               whines=((6.2, .012), (18, .01)), hiss=.035, wob=5, drive=1.7, target=T_MID)
    return 5200, fx.engine('petrol-high', 5200, I4, 3.2, spread=.15, jit_a=.06, jit_t=1.3, off=4, rise=3.2, fall=42, muff=900,
                           direct=.55, turb=.6, turb_band=(400, 6000), intake=(360, 1.6, .6), ticks=.045,
                           whines=((6.2, .014), (12, .008)), hiss=.04, wob=4, drive=2.2, target=T_HIGH)


for _b, _lv in (('low', -26), ('mid', -22.5), ('high', -20)):
    def _f(b=_b, lv=_lv):
        rpm, y = petrol(b)
        put(f'engine_car_{b}', y, 'engine', lv, loop=True, br=64, file_lufs=-16, extra={'rpm': rpm})
    SOUNDS[f'engine_car_{_b}'] = _f


@sound
def engine_diesel():
    y = fx.engine('diesel', 1100, I6, 3.8, spread=.12, jit_a=.08, jit_t=1.3, off=3, rise=4, fall=56,
                  pipes=((4.6, 470, -.55, 900), (1.6, 420, -.45, 1500)), muff=330, direct=.16, turb=.3,
                  turb_band=(120, 1800), intake=(150, 1.6, .4), intake_noise=.6, ticks=.03, tick_f=(1500, 2600, 4200),
                  knock=.5, knock_f=(620, 3600), whines=((158, .018, .6), (209, .01, .6), (11.3, .03)), hiss=.05, wob=5,
                  drive=1.45, radiate=70, target=(-11, -4, -6, -8, -9, -9, -11.5, -18.5, -28, -40))
    put('engine_diesel', y, 'engine', -21, loop=True, br=64, file_lufs=-16, extra={'rpm': 1100})


@sound
def engine_scooter():
    y = fx.engine('scooter', 5400, (0,), 3.2, jit_a=.07, jit_t=3.0, rise=5, fall=60,
                  pipes=((.95, 440, -.6, 2300), (.42, 400, -.5, 3500)), muff=780, direct=.34, turb=.55,
                  turb_band=(500, 4500), intake=(520, 1.8, .55), intake_noise=.7, ticks=.06, tick_f=(2900, 4600, 6700),
                  whines=((9.7, .05, .5), (19.4, .022, .8)), hiss=.05, wob=9, drive=1.9, radiate=190,
                  target=(-38, -18, -8, -5, -5, -7, -10.5, -15.5, -23, -33))
    put('engine_scooter', y, 'engine', -23, loop=True, br=64, file_lufs=-16, extra={'rpm': 5400})


@sound
def engine_moto():
    y = fx.engine('moto', 4000, (0, 270), 3.4, spread=.08, jit_a=.05, jit_t=1.6, off=0, rise=3.4, fall=48,
                  pipes=((1.7, 470, -.55, 2200), (.55, 420, -.5, 3600)), muff=760, direct=.42, turb=.5,
                  turb_band=(300, 4200), intake=(330, 1.7, .5), intake_noise=.5, ticks=.05, tick_f=(2500, 4100, 6100),
                  whines=((14.2, .02, .5),), hiss=.04, wob=5, drive=2.4, radiate=110,
                  target=(-22, -7, -6, -5, -6, -8.5, -12.5, -17.5, -25, -35))
    put('engine_moto', y, 'engine', -20.5, loop=True, br=64, file_lufs=-16, extra={'rpm': 4000})


@sound
def engine_electric():
    """traction motor: slot harmonics, gear mesh, inverter side bands, a little road noise"""
    r = rng('electric')
    L = loop_len(3.0)
    t = np.arange(L) / L
    f0 = 118.0                                    # motor revolutions per second (7080 rpm)
    y = np.zeros(L)
    for o, g in ((1, .10), (2, .06), (4, .5), (8, .75), (12, .22), (16, .30), (24, .20), (9.33, .28), (18.67, .10), (48, .05)):
        m = round(o * f0 * L / SR)
        y += g * np.sin(TAU * m * t + .35 * rlfo(L, r, 6) + r.uniform(0, TAU)) * (1 + .12 * rlfo(L, r, 9))
    fc = 8000
    for k in (-3, -1, 1, 3):
        m = round((fc + k * 4 * f0) * L / SR)
        y += .035 * np.sin(TAU * m * t + .3 * rlfo(L, r, 7))
    y = y + .16 * shaped(L, r, [(40, -8), (150, 0), (500, -3), (1500, -8), (5000, -18), (12000, -30)])
    y = cyc(lambda s: sat(s * .6, 1.4), y)
    put('engine_electric', y, 'engine', -28, loop=True, br=56, file_lufs=-18, extra={'rpm': 7080})


@sound
def engine_start():
    """starter motor, two misfires, catch, settle (extra, not in the brief: used when entering a car)"""
    r = rng('starter')
    n = secs(1.75)
    t = tt(n)
    y = np.zeros(n)
    crank = np.where(t < .62, 1, np.exp(-(t - .62) / .03))
    comp = .5 + .5 * np.sin(TAU * np.cumsum(np.interp(t, [0, .1, .62], [6, 9.5, 11])) / SR) ** 3
    f = 415 * (1 - .16 * comp) * np.interp(t, [0, .06, .6], [.6, 1, 1.08])
    st = dsp.saw(f) * .5 + .5 * dsp.saw(f * 2.03) + .5 * white(n, r)
    y += .5 * bp(st, 350, 3800, 1) * crank * (.45 + .55 * comp) * np.interp(t, [0, .015], [0, 1])
    place(y, fx.metal(secs(.12), r, 500, 5200, 30, .01, .06) * .05, 0)
    _, idle = petrol('low')
    _, mid = petrol('mid')
    m = n - secs(.56)
    tq = tt(m)
    rv = np.interp(tq, [0, .16, .45, 1.2], [.55, 2.1, 1.75, 1.18])
    e = fx.ring_read(idle, rv, m) * np.interp(tq, [0, .06, .2, .6, 1.2], [0, .5, 1, .75, .5])
    e += .35 * fx.ring_read(mid, rv * .4, m) * np.interp(tq, [0, .1, .25, .6], [0, 1, .5, 0])
    place(y, e * .55, secs(.56))
    put('engine_start', fade(y, .002, .25), 'vehicle', -22, br=64)


# ================================================================ rotor, train, road
@sound
def heli_loop():
    r = rng('heli')
    bpf = 13.0
    L = loop_len(52 / bpf)
    N = 52
    t = np.arange(L) / SR
    y = np.zeros(L)
    m = secs(.09)
    u = tt(m)
    for i in range(N):
        a = (1.0, .86)[i % 2] * r.uniform(.93, 1.07)
        slap = np.exp(-((u - .012) / .0022) ** 2) - .75 * np.exp(-((u - .0175) / .0032) ** 2) + .25 * np.exp(-((u - .028) / .006) ** 2)
        wrap(y, slap * a * 2.6, i / N * L + r.normal(0, 25))
        wrap(y, fx.thump(m, 70, 38, .12, .02) * a * 1.0, i / N * L + 300)
    ph = np.arange(L) / L * N * TAU
    swoosh = (.5 + .5 * np.cos(ph - 1.1)) ** 4
    n1 = cyc(lambda s: bp(s, 140, 900, 1), white(L, r))
    n2 = cyc(lambda s: bp(s, 900, 4200, 1), white(L, r))
    y += 1.25 * unit(n1) * (.07 + swoosh) + .62 * unit(n2) * (.05 + np.roll(swoosh, secs(.008)))
    tr = 86.0
    for k in range(1, 11):
        c = round(tr * k * L / SR)
        y += .30 / k ** .8 * np.sin(TAU * c * np.arange(L) / L + r.uniform(0, TAU) + .2 * rlfo(L, r, 4)) * (1 + .3 * swoosh)
    for f, g in ((3150, .035), (5400, .045), (8100, .018)):
        c = round(f * L / SR)
        y += g * np.sin(TAU * c * np.arange(L) / L + 1.2 * rlfo(L, r, 5)) * (1 + .3 * rlfo(L, r, 9))
    y = cconv(y, reverb_ir({125: .5, 1000: .5, 5000: .25}, rng('heli-ir'), pre=.02, er=6, er_len=.05, ch=1), .16, 1)
    y = cyc(lambda s: sat(unit(s) * .32, 1.5, .1), y)
    y = dsp.tone_match(y, (-12, -6, -6, -6.5, -8, -9.5, -13, -18, -26, -37), 9, loop=True)
    put('heli_loop', y, 'vehicle', -19, loop=True, br=64, file_lufs=-17)


@sound
def train_loop():
    """seven commuter-train cars rolling past, bogie rhythm over rail joints, faint flange squeal"""
    r = rng('train')
    cars, car_t = 6, 1.32
    L = loop_len(cars * car_t)
    t = np.arange(L) / SR
    per = L / SR / cars
    y = np.zeros(L)
    bog = np.zeros(L)
    axles = (0.0, .125, .80, .925)
    for c in range(cars):
        g = r.uniform(.85, 1.1)
        for a in axles:
            p = (c * per + a + r.normal(0, .002)) * SR
            q = g * r.uniform(.85, 1.1)
            wrap(y, fx.thump(secs(.22), 120, 68, .16, .012) * 2.6 * q, p)
            wrap(y, fx.metal(secs(.2), r, 320, 3600, 40, .015, .10, -.7) * .20 * q, p)
            wrap(y, fx.noise_hit(secs(.1), r, [(100, -3), (500, 0), (2000, -8), (8000, -20)], .06) * 1.7 * q, p)
            k = np.exp(-((tt(secs(.6)) - .3) / .1) ** 2)
            wrap(bog, k, p - secs(.3))
    bog = bog / bog.max()
    roll = shaped(L, r, [(30, -4), (60, 0), (120, -3), (300, -8), (700, -5), (1300, -6), (2500, -13), (6000, -25), (14000, -42)])
    y += roll * (.42 + .75 * bog)
    sing = sum(g * np.sin(TAU * round(f * L / SR) * np.arange(L) / L + 2.2 * rlfo(L, r, 6)) for f, g in ((980, .5), (1460, .3), (2230, .16)))
    y += .10 * sing * (.4 + bog)
    sq = np.zeros(L)
    for f in (3350, 3420, 5080):
        sq += np.sin(TAU * round(f * L / SR) * np.arange(L) / L + 3 * rlfo(L, r, 9))
    gate = np.clip(rlfo(L, r, .9) - .55, 0, 1.5)
    y += .06 * sq * gate
    hum = sum(np.sin(TAU * round(f * L / SR) * np.arange(L) / L) / k for k, f in ((2, 100), (3, 200), (4, 300), (7, 700)))
    y += .16 * hum
    y = cconv(y, street_ir('train', .5), .16, 1)
    y = cyc(lambda s: sat(unit(s) * .3, 1.4), y)
    y = dsp.tone_match(y, (-13, -8, -6.5, -7, -7, -8, -10.5, -16, -25, -36), 9, loop=True)
    put('train_loop', y, 'vehicle', -17, loop=True, br=64, file_lufs=-16.5)


@sound
def road_loop():
    """tyre roll and wind rush on dry asphalt (extra, fades in with speed)"""
    r = rng('road')
    L = loop_len(3.2)
    y = shaped(L, r, [(30, -14), (80, -4), (160, -2), (400, -4), (800, 0), (1200, -1), (2400, -9), (5000, -18), (12000, -32)])
    p = np.arange(L) / L
    trd = sum(np.sin(TAU * round(f * L / SR) * p + 1.5 * rlfo(L, r, 7)) * g for f, g in ((410, .22), (437, .16), (820, .10)))
    y = y * (1 + .10 * rlfo(L, r, 7)) + trd
    st = np.sort(r.random(260)) * L / SR
    y += .5 * unit(fx.grains(L, st, r.uniform(900, 4200, 260), r.uniform(.002, .006, 260), fx.pareto(r, 260), r, ring=True)) * .35
    put('road_loop', y, 'vehicle', -27, loop=True, br=48, file_lufs=-19)


# ================================================================ tyres and brakes
@sound
def tyre_screech_loop():
    """stick-slip: four tyres, each a jittering saw through rubber/carcass resonances, over scrubbing noise"""
    r = rng('screech')
    L = loop_len(2.8)
    y = np.zeros(L)
    for f0, g in ((742, .8), (828, 1.0), (905, .75), (1068, .45)):
        fm = 1 + .035 * rlfo(L, r, 3.5) + .012 * rlfo(L, r, 24) + .006 * rlfo(L, r, 90)
        f = f0 * fm
        cyc_n = round(f.sum() / SR)
        f *= cyc_n * SR / f.sum()
        v = saw(f) * .8 + .5 * np.sin(dsp.phase(f) + .5)
        a = np.clip(.75 + .28 * rlfo(L, r, 7) + .16 * rlfo(L, r, 45), .05, 2)
        y += g * v * a
    y = cyc(lambda s: 1.1 * reson(s, 880, 1.5) + .75 * reson(s, 1750, 2.2) + .5 * reson(s, 2700, 2.5) + .14 * reson(s, 4300, 2), y)
    nz = cyc(lambda s: bp(s, 650, 5200, 1), white(L, r))
    y = unit(y) + .34 * unit(nz) * (1 + .3 * rlfo(L, r, 12))
    y = y + .12 * shaped(L, r, [(40, -3), (120, 0), (400, -8), (1200, -30)])
    y = cyc(lambda s: sat(unit(s) * .5, 1.7), y)
    y = cconv(y, street_ir('scr', .5), .14, 1)
    put('tyre_screech_loop', y, 'vehicle', -17.5, loop=True, br=64, file_lufs=-14.5)


@sound
def skid_gravel_loop():
    r = rng('gravel')
    L = loop_len(2.8)
    dur = L / SR
    y = np.zeros(L)
    m = 5200
    st = r.random(m) * dur
    y += .9 * unit(fx.grains(L, st, 900 * (7500 / 900) ** r.random(m), r.uniform(.0025, .010, m), fx.pareto(r, m, 1.7, 9), r, ring=True))
    m = 420
    st = r.random(m) * dur
    y += .55 * unit(fx.grains(L, st, r.uniform(280, 1300, m), r.uniform(.008, .03, m), fx.pareto(r, m, 1.5, 7), r, ring=True))
    for p in r.random(16) * L:                   # stones hitting the wheel arch
        wrap(y, fx.metal(secs(.08), r, 260, 2400, 14, .01, .05) * r.uniform(.05, .16), p)
    y += .55 * shaped(L, r, [(40, -8), (90, 0), (260, -4), (600, -9), (1800, -12), (5000, -18), (11000, -26)]) * (1 + .22 * rlfo(L, r, 6))
    y *= 1 + .12 * rlfo(L, r, 5)
    y = cyc(lambda s: sat(unit(s) * .35, 1.6), y)
    put('skid_gravel_loop', y, 'vehicle', -21, loop=True, br=64, file_lufs=-17)


@sound
def brake_squeal():
    r = rng('brake')
    n = secs(1.55)
    t = tt(n)
    f = np.interp(t, [0, .15, .9, 1.35, 1.55], [2280, 2440, 2380, 2210, 2050]) * (1 + .004 * lp(white(n, r), 30, 1) * 12)
    ph = dsp.phase(f)
    rot = np.cumsum(np.interp(t, [0, 1.45], [11, 1.5])) / SR
    a = seg([(0, 0), (.12, .55), (.5, 1), (1.05, .9), (1.38, .5), (1.47, 0), (1.55, 0)], n) * (1 + .3 * np.sin(TAU * rot))
    y = a * (np.sin(ph) + .34 * np.sin(2 * ph + .4) + .22 * np.sin(3 * ph + 1) + .1 * np.sin(4.02 * ph))
    f2 = f * .487
    y += .16 * a * np.sin(dsp.phase(f2))
    h = shaped(n, r, [(200, -12), (900, -4), (2500, 0), (6000, -6), (14000, -20)])
    y += .16 * h * seg([(0, .3), (.1, 1), (1.2, .55), (1.45, 0), (1.55, 0)], n)
    place(y, fx.thump(secs(.12), 130, 85, .09) * .35, secs(1.40))
    y = conv(y, street_ir('brk', .45)) * .16 + np.pad(y, (0, len(street_ir('brk', .45)) - 1))
    put('brake_squeal', y, 'vehicle', -21, br=64)


# ================================================================ horns and sirens
def horn(freqs, peaks, dur=.95, key='h', tilt=-.35, air=0.0, att=.014, glide=.03, drive=1.6):
    """electromagnetic / air horn; steady between .30 and .60 s, all partials are periodic over .30 s"""
    r = rng('horn', key)
    n = secs(dur)
    t = tt(n)
    H = loop_len(.30) / SR
    y = np.zeros(n)
    b = np.where(t < .2, 1 - glide * np.exp(-t / .018), 1.0)
    for f0, g in freqs:
        f0 = round(f0 * H) / H
        ph = TAU * f0 * (np.cumsum(b) / SR)
        ph += TAU * f0 * (.45 - ph[secs(.45)] / TAU / f0)
        for k in range(1, int(14000 / f0)):
            f = k * f0
            res = sum(pg / (1 + (pq * (f / pf - pf / f)) ** 2) for pf, pq, pg in peaks)
            a = g * k ** tilt * (.10 + res)
            y += a * np.sin(k * ph + r.uniform(0, TAU)) * (1 - np.exp(-t / (att * (.6 + .14 * min(k, 12)))))
    if air:
        w = secs(.30)
        nz = shaped(w, r, [(300, -14), (1200, 0), (4000, -4), (10000, -16)])
        y += air * np.std(y) * nz[np.arange(n) % w]
    y = sat(y / np.max(np.abs(y)) * .9, drive, .15)
    e = np.where(t < dur - .06, 1.0, np.exp(-(t - dur + .06) / .012))
    y = y * e
    d = y.copy()
    for dl, gg in ((.0067, .22), (.0115, -.15), (.0190, .12), (.031, .07)):
        d[secs(dl):] += gg * lp(y, 3500, 1)[:-secs(dl)]
    return d


@sound
def horn_1():
    put('horn_1', horn(((437, 1), (550, .8)), ((2150, 3, 1.0), (3400, 4, .7), (950, 2, .5)), key=1), 'vehicle', -15, br=64, hold=(.32, .62), cap_m=-10)


@sound
def horn_2():
    put('horn_2', horn(((347, 1), (437, .9)), ((1500, 2.5, 1.0), (2700, 3, .7), (700, 2, .7)), key=2, tilt=-.45), 'vehicle', -14.5, br=64, hold=(.32, .62), cap_m=-10)


@sound
def horn_3():
    """truck / bus air horn"""
    put('horn_3', horn(((150, 1), (187, .9), (224, .8)), ((620, 1.6, 1.0), (1250, 2.2, .8), (2300, 2.5, .45)), dur=1.25, key=3,
                       tilt=-.5, air=.10, att=.045, glide=.05, drive=2.0), 'vehicle', -13, br=64, hold=(.5, .8), cap_m=-9.5)


@sound
def horn_4():
    """scooter: one small tinny disc"""
    put('horn_4', horn(((587, 1),), ((3100, 3.5, 1.2), (4600, 4, .7), (1500, 2.5, .4)), dur=.6, key=4, tilt=-.2, glide=.05), 'vehicle', -18, br=64, hold=(.22, .52), cap_m=-11)


def siren(f, key, wet=.2):
    r = rng('siren', key)
    L = len(f)
    f = f * round(f.sum() / SR) * SR / f.sum()
    ph = dsp.phase(f)
    y = dsp.pulse(f, pw=.44) * .7 + .5 * np.sin(ph) + .25 * np.sin(2 * ph + 1)
    y = cyc(lambda s: hp(s, 420, 2), y)
    y = cyc(lambda s: .55 * s + 1.1 * reson(s, 1150, 1.4) + .8 * reson(s, 2350, 2.2) + .4 * reson(s, 3500, 3), y)
    y = cyc(lambda s: eq(lp(sat(unit(s) * .55, 1.9, .12), 7600, 3), ('peak', 2900, 4, .8)), y)
    ir = reverb_ir({250: 1.4, 1000: 1.5, 3000: 1.0}, rng('siren-ir'), pre=.035, build=.05, er=8, er_len=.22, er_gain=1.1, hi=5000, ch=1)
    return cconv(y, ir, wet, 1)


@sound
def siren_wail_loop():
    L = loop_len(4.8)
    u = np.arange(L) / L
    s = np.where(u < .42, 1 - np.exp(-u / .13), 0)
    top = 1 - np.exp(-.42 / .13)
    s = np.where(u >= .42, top * np.exp(-(np.maximum(u - .42, 0) / .30) ** 1.35), s)
    s = s / s.max()
    s = cyc(lambda q: lp(q, 6, 1), s)
    f = 610 * (1480 / 610) ** (s / s.max())
    put('siren_wail_loop', siren(f, 'wail'), 'vehicle', -15, loop=True, br=64, file_lufs=-14)


@sound
def siren_yelp_loop():
    L = loop_len(2.4)
    k = 8
    u = (np.arange(L) / L * k) % 1
    s = np.where(u < .38, (u / .38) ** .7, ((1 - u) / .62) ** 1.25)
    s = cyc(lambda q: lp(q, 40, 1), s)
    f = 660 * (1520 / 660) ** (s / s.max())
    put('siren_yelp_loop', siren(f, 'yelp', .16), 'vehicle', -15, loop=True, br=64, file_lufs=-14)


# ================================================================ crashes
def spread(r, m, t0, scale, dur):
    t = t0 + r.exponential(scale, m)
    return np.sort(t[t < dur])


def crash(key, dur, stages, glass, debris, target, wet=.2, squash=-8.0, groan=0.0):
    """stages: [(time, strength, crush seconds, low Hz, (f0, f1, t60, gain) thump)]
    each stage = panel hit + micro-impacts following an irregular crush envelope + tearing noise + body thump"""
    r = rng('crash', key)
    n = secs(dur)
    y = np.zeros(n)
    lows = np.zeros(n)
    for t0, g, sc, lo, th in stages:
        k0 = secs(t0)
        m = n - k0
        t = tt(m)
        env = np.exp(-t / sc)
        for _ in range(5):                          # the structure folds in steps
            c = r.uniform(.15, 2.2) * sc
            env += r.uniform(.25, .8) * np.exp(-((t - c) / (sc * r.uniform(.08, .25))) ** 2) * np.exp(-c / sc / 1.5)
        env *= np.exp(-np.maximum(t - 3.2 * sc, 0) / (.35 * sc))
        cdf = np.cumsum(env)
        cnt = int(820 * cdf[-1] / SR)
        ts = np.interp(np.sort(r.random(cnt)) * cdf[-1], cdf, t)
        am = fx.pareto(r, cnt, 1.6, 7) * np.interp(ts, t, env) ** .6
        z = fx.crunch(m, r, ts, am, lo, 7800, 7, (.007, .11), -.25)
        z = z / (np.percentile(np.abs(z), 99) + 1e-9)
        tear = shaped(m, r, [(80, -6), (250, -2), (800, 0), (2500, -4), (6000, -11), (14000, -24)])
        tear *= env * dsp.bumps(m, r, 70, .7)
        hit = norm(fx.metal(min(m, secs(1.1)), r, lo, 4600, 70, .04, .42, -.45))
        slam = fx.noise_hit(m, r, [(60, -3), (200, 0), (900, -1), (2500, -4), (7000, -10), (14000, -20)], .075, .0008)
        place(y, 1.0 * z + .30 * tear, k0, g)
        place(y, hit * .55 + 0, k0, g)
        place(y, slam * .55, k0, g)
        if groan:
            q = secs(sc * 4)
            f = 190 * 2 ** (1.1 * dsp.lp(np.interp(np.arange(q), np.linspace(0, q, 9), r.uniform(0, 1.6, 9)), 25, 1))
            gr = dsp.saw(f * (1 + .03 * dsp.lp(white(q, r), 90, 1) * 5))
            gr = reson_bank(gr, r.uniform(420, 3100, 9), r.uniform(.02, .08, 9), r.uniform(.4, 1, 9))
            place(y, unit(gr) * np.sin(np.linspace(0, np.pi, q)) ** .7 * .16 * groan, k0 + secs(sc * .5), g)
        f0, f1, t60, tg = th
        place(lows, fx.thump(m, f0, f1, t60, .026, 1.6) * tg, k0, g)
    for t0, m, sc, g in glass:
        ts = spread(r, m, t0, sc, dur - .05)
        am = fx.pareto(r, len(ts), 1.7, 5) * np.exp(-(ts - t0) / (sc * 2.5))
        y += g * norm(fx.shards(n, r, ts, am, 2300, 11000, 4, (.03, .28)))
        place(y, fx.noise_hit(n - secs(t0), r, [(1500, -20), (3500, -3), (7000, 0), (14000, -8)], .18) * .22 * g, secs(t0))
    y = dsp.tone_match(sat(y * .8, 2.0, .1) + 2.6 * lows, target, 10)
    # dense like a recording that hit the tape: loudest 60 ms driven to `squash` dBFS rms, soft clipped
    y = dsp.compress(norm(y), -22, 2.2, .004, .12, 6)
    w = secs(.06)
    e = np.sqrt(np.convolve(y ** 2, np.ones(w) / w, 'same').max())
    y = np.tanh(dsp.sg.resample_poly(y * undb(squash) / e, 4, 1))
    y = dsp.sg.resample_poly(y, 1, 4)[:n]
    y = fade(dsp.limiter(dsp.tone_match(y, target, 6), -1.5, .0015, .05), 0, .12)
    tail = np.zeros(n)
    for t0, m, sc, g in debris:
        for q in spread(r, m, t0, sc, dur - .1):
            z = fx.metal(secs(.18), r, r.uniform(280, 1300), r.uniform(3500, 8000), 12, .012, .12, -.4)
            for b_ in range(r.integers(1, 4)):       # it bounces
                place(tail, norm(z) * g * r.uniform(.25, 1) * .45 ** b_ * np.exp(-(q - t0) / (sc * 2)), secs(q + b_ * r.uniform(.03, .07)))
    y = y + tail
    ir = street_ir('crash', .9)
    z = conv(y, ir)[:n + secs(.35)] * wet
    z[:n] += y
    return fade(z, 0, .3)


@sound
def crash_light():
    y = crash('light', .8, [(0, 1.0, .035, 260, (170, 95, .11, .45))], [], [(.12, 5, .12, .10)],
              (None, -20, -9.5, -6, -5.5, -7, -9, -13, -19, -28), .12, -8)
    put('crash_light', y, 'vehicle', -19, br=72)


@sound
def crash_medium():
    y = crash('medium', 1.5, [(0, 1.0, .085, 170, (130, 60, .22, 1.2)), (.21, .5, .05, 230, (120, 75, .14, .4))], [(.04, 50, .16, .32)],
              [(.32, 14, .28, .13)], (None, -12, -8, -6.5, -6, -7, -8.5, -11.5, -17, -26), .15, -5, .6)
    y = fade(y[:secs(1.35)], 0, .35)
    put('crash_medium', y, 'vehicle', -14.5, br=72)


@sound
def crash_heavy():
    y = crash('heavy', 2.7, [(0, 1.0, .15, 105, (115, 42, .45, 1.9)), (.30, .8, .11, 140, (105, 52, .28, 1.2)), (.68, .4, .06, 200, (95, 62, .18, .4))],
              [(.04, 150, .32, .34), (.33, 60, .22, .2)], [(.55, 30, .5, .15)],
              (None, -8.5, -7, -6.5, -6.5, -7, -8.5, -11.5, -16.5, -25), .16, -3.0, 1.0)
    # a hub cap spinning to rest
    r = rng('hubcap')
    n = secs(1.35)
    t = tt(n)
    wob = np.cumsum(np.interp(t, [0, 1.15, 1.35], [6, 24, 36])) / SR
    ring = sum(g * np.sin(TAU * f * t + r.uniform(0, TAU)) for f, g in ((610, .4), (1240, 1), (1905, .7), (2980, .5), (4160, .3)))
    cap = ring * (.12 + .88 * np.abs(np.sin(np.pi * wob)) ** 7) * seg([(0, 0), (.05, 1), (.9, .5), (1.25, 0), (1.35, 0)], n)
    place(y, cap * .045, secs(1.35))
    put('crash_heavy', y, 'vehicle', -10.5, br=80)


# ================================================================ doors
@sound
def car_door_open():
    r = rng('dooropen')
    n = secs(.62)
    y = np.zeros(n)
    place(y, norm(fx.grains(secs(.03), np.zeros(6), r.uniform(1500, 5200, 6), r.uniform(.004, .012, 6), 1, r)) * .22, secs(.005))
    c = norm(fx.metal(secs(.12), r, 210, 3400, 26, .012, .06, -.6)) * .7 + fx.thump(secs(.12), 190, 118, .07) * .7
    place(y, c, secs(.075))
    place(y, norm(fx.metal(secs(.08), r, 700, 5200, 16, .008, .03, -.4)) * .3, secs(.098))
    m = secs(.34)
    seal = shaped(m, r, [(80, -10), (250, 0), (900, -4), (3000, -12), (9000, -24)]) * seg([(0, 0), (.04, 1), (.14, .4), (.34, 0)], m)
    place(y, seal * .09, secs(.10))
    f = np.interp(tt(m), [0, .34], [310, 395]) * (1 + .03 * lp(white(m, r), 40, 1) * 6)
    cr = reson(dsp.pulse(f / 5, pw=.08), 1450, 5) + reson(dsp.pulse(f / 5, pw=.08), 820, 5)
    place(y, unit(cr) * .022 * np.sin(np.linspace(0, np.pi, m)), secs(.17))
    put('car_door_open', y, 'vehicle', -26, br=64)


@sound
def car_door_close():
    r = rng('doorclose')
    n = secs(.55)
    y = np.zeros(n)
    m = secs(.075)
    place(y, shaped(m, r, [(80, 0), (300, -4), (1000, -14)]) * np.linspace(0, 1, m) ** 2 * .10, 0)
    t0 = secs(.072)
    place(y, fx.thump(secs(.4), 150, 74, .17, .016, 1.6) * .8, t0)
    place(y, norm(fx.metal(secs(.3), r, 130, 1500, 26, .03, .12, -.9)) * .55, t0)
    place(y, fx.noise_hit(secs(.2), r, [(80, 0), (300, -1), (900, -8), (3000, -20), (9000, -36)], .10) * .26, t0)
    place(y, norm(fx.metal(secs(.07), r, 900, 5200, 20, .006, .028, -.4)) * .32, t0 + secs(.006))
    place(y, norm(fx.metal(secs(.07), r, 700, 4200, 16, .006, .03, -.4)) * .20, t0 + secs(.031))
    for k, q in enumerate((.055, .083, .118)):    # window rattle
        place(y, norm(fx.metal(secs(.05), r, 380, 2600, 12, .008, .03)) * .07 * .6 ** k, t0 + secs(q))
    y = dsp.tone_match(y, (None, -7, -4, -6.5, -8.5, -11.5, -14, -18, -25, -33), 10)
    ir = reverb_ir({250: .25, 1000: .22, 4000: .12}, rng('door-ir'), pre=.004, er=6, er_len=.02, ch=1)
    y = np.pad(y, (0, len(ir) - 1)) + conv(y, ir) * .16
    y = np.tanh(2.6 * y / np.abs(y).max())
    put('car_door_close', fade(y, 0, .1), 'vehicle', -22, br=64)


# ================================================================ street beds
def bed(L, r, pts, wob=.12):
    """wide stereo noise bed with slow swells"""
    a, b, c = (shaped(L, r, pts) for _ in range(3))
    g = lambda: 1 + wob * rlfo(L, r, .35)
    return np.stack([a * g() * .85 + b * .5, c * g() * .85 + b * .5])


def leaves(L, r, g=1.0):
    e = np.clip(.5 + .5 * rlfo(L, r, .4), .05, 2) ** 1.5
    x = shaped(L, r, [(400, -26), (1500, -8), (3500, 0), (7000, -4), (14000, -16)], 2)
    return x * e * (1 + .3 * rlfo(L, r, 9)) * g


@sound
def amb_street_day():
    """Kaplan at noon: traffic bed, cars, a bus, a scooter, bulbuls, sparrows, a dove, crows, distant horns"""
    r = rng('street-day')
    L = loop_len(20.0)
    y = bed(L, r, [(25, -9), (50, -2), (80, 0), (160, -4), (315, -10), (630, -16), (1250, -19), (2500, -29), (5000, -41), (10000, -54)]) * .30
    _, car = petrol('mid')
    cars = [(2.0, 3.8, 12, 13, 1), (6.4, 4.2, 11, 11, -1), (8.1, 3.6, 13, 15, 1), (12.6, 4.4, 10, 12, -1), (16.9, 3.8, 13, 14, 1)]
    for t0, d, v, ds, sd in cars:
        wrap(y, fx.passby(r, d, v, ds, car, .5, .62, sd, -1.3, r.uniform(.6, .8)) * r.uniform(.22, .32), secs(t0 - d / 2))
    sc = fx.engine('amb-scooter', 5400, (0,), 1.6, jit_a=.07, jit_t=3, rise=5, fall=60, pipes=((.95, 440, -.6, 2300),), muff=800,
                   direct=.3, target=(-38, -18, -8, -5, -5, -7, -10.5, -15.5, -23, -33))
    wrap(y, fx.passby(r, 4.4, 12, 12, sc, 1.0, .12, 1, -.6, .95) * .26, secs(9.9 - 2.2))
    bus = fx.engine('amb-bus', 1100, I6, 2.2, knock=.5, muff=320, direct=.15, radiate=70, fall=56, rise=4, pipes=((4.6, 470, -.5, 900),),
                    target=(-11, -4, -6, -8, -9, -9, -11.5, -18.5, -28, -40))
    wrap(y, fx.passby(r, 6.5, 8, 11, bus, 1.0, .3, -1, -1.0, 1.15) * .34, secs(14.6 - 3.2))
    m = secs(.7)                                  # bus door air release
    air = shaped(m, r, [(500, -14), (2500, 0), (6000, -2), (12000, -10)]) * seg([(0, 0), (.02, 1), (.18, .5), (.7, 0)], m, 2)
    wrap(y, haas(air * .045, -.5), secs(17.6))
    dry = np.zeros((2, L))
    far = np.zeros((2, L))
    for t0, k, p, g in ((.6, 'sparrow', -.7, .17), (5.2, 'sparrow', .55, .11), (11.3, 'sparrow', -.45, .15), (17.8, 'sparrow', .75, .12),
                        (3.7, 'bulbul', .35, .21), (7.6, 'bulbul', .4, .18), (15.6, 'bulbul', .3, .20), (13.2, 'dove', -.6, .19)):
        s = haas(fx.bird(k, r) * g, p)
        wrap(dry, s, secs(t0))
        wrap(far, s, secs(t0), .7)
    wrap(far, haas(fx.bird('crow', r) * .36, -.8), secs(9.0))
    h1, h2 = horn(((437, 1), (550, .8)), ((2150, 3, 1), (950, 2, .5)), .5, key='a1'), horn(((347, 1), (437, .9)), ((1500, 2.5, 1), (700, 2, .7)), .62, key='a2')
    for t0, h, p, g in ((4.55, h1, .8, .14), (4.95, h1, .8, .16), (12.1, h2, -.7, .17), (18.9, h1, .1, .08)):
        wrap(far, haas(lp(h, 1500, 2) * g, p), secs(t0))
    y += dry + leaves(L, r, .010) + cconv(far, street_ir('day', 1.6, 2), 1.0)
    put('amb_street_day', y, 'ambience', -29, loop=True, br=96, file_lufs=-19)


@sound
def amb_night():
    """after midnight: soft distant traffic, two lone cars, crickets, air conditioners, a dog far away"""
    r = rng('street-night')
    L = loop_len(18.0)
    y = bed(L, r, [(25, -8), (45, 0), (80, -1), (160, -7), (315, -15), (630, -23), (1250, -29), (2500, -42), (5000, -56), (10000, -68)], .18) * .25
    _, car = petrol('mid')
    wrap(y, fx.passby(r, 6.0, 15, 26, car, .45, .55, 1, -2.0, .8) * .17, secs(4.0 - 3))
    wrap(y, fx.passby(r, 6.5, 14, 32, car, .45, .55, -1, -2.2, .7) * .14, secs(12.7 - 3.2))
    for f, ch, p, g in ((4720, 2.6, -.65, .062), (5060, 2.15, .7, .044), (4480, 3.0, .15, .018)):
        y += haas(fx.crickets(L, r, f, ch), p) * g
    y += haas(fx.trill(L, r, 2870, 41), .45) * .014 + haas(fx.trill(L, r, 3080, 46), -.35) * .009
    p = np.arange(L) / L
    ac = sum(g * np.sin(TAU * round(f * L / SR) * p + .5 * rlfo(L, r, 1)) for f, g in ((50, .5), (100, 1), (149, .3), (200, .45), (300, .2), (400, .1)))
    y += pan(ac * (1 + .1 * rlfo(L, r, 1)) * .012 + .010 * shaped(L, r, [(80, -6), (300, 0), (900, -8), (3000, -22)]), -.3)
    y += leaves(L, r, .004)
    far = np.zeros((2, L))
    for t0, g in ((8.3, 1), (8.72, .85), (9.7, .95)):
        n = secs(.17)
        f = np.interp(tt(n), [0, .03, .17], [420, 610, 330])
        b = dsp.saw(f) + .5 * white(n, r)
        b = (reson(b, 720, 2.5) + .7 * reson(b, 1500, 3)) * np.sin(np.linspace(0, np.pi, n)) ** .5
        wrap(far, haas(lp(b, 1600, 1) * .22 * g, .6), secs(t0))
    y += cconv(far, street_ir('night', 2.2, 2), 1.0)
    put('amb_night', y, 'ambience', -34, loop=True, br=80, file_lufs=-22)


if __name__ == '__main__':
    want = sys.argv[1:] or list(SOUNDS)
    for w in want:
        SOUNDS[w]()
    write_index()
