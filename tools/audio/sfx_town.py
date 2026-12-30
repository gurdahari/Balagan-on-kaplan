"""Stage 6, the street: steps on gravel, steel, wood and wet ground, clothes, kerbs, air brakes, birds, building sites, rain, crickets,
motorway, air conditioners, leaves, applause and roar of thousands, laughter, mumbling people, music from passing cars, radio static.

    python sfx_town.py [names]
"""
import os
import sys

import numpy as np

import bank
import crowd
import drums as D
import dsp
import fx
import sfx_drive
import voice as vc
from bank import loop_len, write_index
from dsp import SR, TAU, bp, cconv, cyc, fade, haas, hp, lp, modal, norm, pan, place, reson, rlfo, rng, seg, shaped, svf, tt, undb, unit, white, wrap
from fx import chirp, grains, metal, noise_hit, pareto, thump
from sfx_guns import P, blow, registry
from sfx_world import bubbles, cloth as rustle, wet
from voice import FS

MAKE, SOUNDS, sound = registry()


# ================================================================ steps
def gait(r, heel, toe, d=.36):
    """one step: the heel comes down, the foot rolls, the ball follows and pushes off"""
    y = np.zeros(secs(d))
    place(y, heel, 0)
    place(y, toe, secs(r.uniform(.075, .11)))
    return np.tanh(1.2 * y)


def secs(t):
    return dsp.secs(t)


@sound('step_wet', 'foot', -33, 3, br=48)
def step_wet(i):
    """the film of water on the ground: laid over the dry step"""
    r = rng('step-wet', i)
    m = secs(.30)

    def part(g):
        e = seg([(0, 0), (.004, 1), (.03, .55), (.09, .16), (.2, 0)], m)
        c = 46
        t = .006 + r.exponential(.045, c)
        return g * (.55 * unit(shaped(m, r, [(400, -16), (1500, -4), (3500, 0), (7000, -2), (12000, -8)])) * .3 * e + .16 * norm(grains(m, t, np.exp(r.normal(np.log(3800), .45, c)), r.uniform(.001, .004, c), pareto(r, c, 1.6, 6), r))
                    + .22 * bubbles(m, r, .012 + r.exponential(.05, 6), 500, 1900, 1.8, (.006, .018)))
    y = np.zeros(secs(.40))
    place(y, part(1), 0)
    place(y, part(.7), secs(r.uniform(.08, .12)))
    return hp(y, 260, 1)


@sound('cloth', 'foot', -36, 3, br=48)
def cloth(i):
    r = rng('cloth-run', i)
    n = secs(.30)
    e = np.interp(tt(n), [0, .05, .11, .17, .30], [0, 1, .45, .75, 0]) if i % 2 else np.interp(tt(n), [0, .09, .30], [0, 1, 0])
    z = rustle(n, r, e)
    z += .5 * hp(white(n, r), 2600, 1) * e * (unit(lp(white(n, r), 60, 1)) > .5)
    if i == 3:
        z += 1.4 * norm(grains(n, r.uniform(.03, .2, 5), r.uniform(2500, 5200, 5), r.uniform(.01, .03, 5), r.uniform(.4, 1, 5), r))   # keys in a pocket
    return z


# ================================================================ vehicles
@sound('kerb', 'impact', -20, 2, br=64)
def kerb(i):
    """a tyre jumps up a kerbstone: slap of rubber, the wheel house booms, the suspension answers"""
    r = rng('kerb', i)
    n = secs(.55)
    k = (1, .86)[i - 1]
    y = 1.0 * thump(n, 172 * k, 54 * k, .15, .016, 1.8) + .55 * noise_hit(n, r, [(90, -4), (250, 0), (620, -1), (1400, -7), (4000, -18)], .06, .0012)
    f = np.array([64, 97, 163, 241, 355]) * k
    y += .45 * norm(modal(n, f, [.22, .2, .13, .10, .07], [1, .8, .7, .5, .35]))
    b = np.zeros(n)
    place(b, .5 * thump(secs(.3), 120 * k, 60 * k, .10, .02) + .22 * noise_hit(secs(.3), r, [(150, -2), (500, 0), (1500, -8), (4000, -20)], .05, .002), secs(.105))
    c = 12
    rat = grains(n, .02 + r.exponential(.05, c), r.uniform(900, 3400, c), r.uniform(.01, .03, c), pareto(r, c, 1.5, 5), r)
    return wet(np.tanh(1.3 * (y + b)) + .10 * norm(rat), 'small', .05, .1)


@sound('air_brake', 'car', -23, 2, br=64)
def air_brake(i):
    """compressed air leaves the brake of a bus: a hard edge, a hiss that sinks, a last cough"""
    r = rng('air-brake', i)
    d = (1.15, .8)[i - 1]
    n = secs(d)
    t = tt(n)
    a = np.interp(t, [0, .004, .05, .30 * d, .75 * d, d], [0, 1, .72, .42, .09, 0])
    z = svf(white(n, r), np.interp(t, [0, .05, d], [6400, 4700, 2500]), 1.1, 'bp') + .55 * svf(white(n, r), np.interp(t, [0, d], [2300, 1300]), 1.4, 'bp') + .25 * hp(white(n, r), 6500, 1)
    y = unit(z) * .25 * a * (1 + .10 * unit(lp(white(n, r), 45, 1)))
    y += .5 * noise_hit(n, r, [(200, -6), (900, 0), (3000, -2), (9000, -10)], .018, .0005) + .25 * thump(n, 210, 120, .04, .006)
    if i == 1:
        m = secs(.18)
        place(y, unit(svf(white(m, r), 3600, 1, 'bp')) * .13 * seg([(0, 0), (.004, 1), (.05, .5), (.18, 0)], m), secs(.92))
    return wet(y, 'street', .10, .35)


@sound('reverse_beep_loop', 'car', -25, loop=True, br=48)
def reverse_beep_loop():
    """a bus moves backwards"""
    L = loop_len(1.0)
    n = secs(.46)
    y = .6 * dsp.pulse(np.full(n, 1246.), pw=.5) + .5 * np.sin(TAU * 1246 * tt(n))
    y = reson(y, 1246, 2) + .5 * reson(y, 2600, 3) + .2 * hp(y, 3000, 1)
    out = np.zeros(L)
    wrap(out, fade(norm(y), .004, .012), secs(.02))
    return cconv(out, np.ravel(crowd.plaza_ir(1, .5, 'beep', .05))) * .3 + out


# ================================================================ nature and weather
@sound('bird', 'ambience', -30, 6, br=64)
def bird(i):
    kind = ('sparrow', 'bulbul', 'sparrow', 'bulbul', 'dove', 'crow')[i - 1]
    r = rng('town-bird', i)
    y = norm(fx.bird(kind, r))
    if kind == 'sparrow':                          # a second one answers
        z = norm(fx.bird(kind, r))
        y = np.pad(y, (0, secs(.9)))
        place(y, .45 * z, secs(.7))
    return fade(wet(hp(y, 260 if kind == 'dove' else 600, 2), 'street', .16, .5), .004, .3)


@sound('crickets_loop', 'ambience', -33, loop=True, br=64)
def crickets_loop():
    """a warm evening in the bushes of the boulevard"""
    r = rng('crickets-loop')
    L = loop_len(9.0)
    y = np.zeros((2, L))
    for f, c, q, g, p in ((4650, 2.3, 4, .9, -.6), (4890, 1.9, 3, .55, .5), (4380, 2.7, 4, .45, .9), (5120, 2.1, 3, .30, -.95), (4720, 1.6, 4, .25, .1)):
        y += haas(fx.crickets(L, r, f, c, q, r.uniform(29, 37)), p) * g
    y += .10 * haas(fx.trill(L, r, 3050, 46), .35) + .07 * haas(fx.trill(L, r, 3410, 51), -.5)
    y = y + .5 * cconv(y, crowd.plaza_ir(2, .7, 'bush', .06))
    return y + .030 * np.std(y) * shaped(L, r, [(200, 0), (1000, -4), (5000, -10), (9000, -20)], 2)


def drops(n, r, rate, f0, spread, t60, g=1.5):
    """single drops hitting something"""
    c = int(rate * n / SR)
    return grains(n, r.uniform(0, n / SR, c), np.exp(r.normal(np.log(f0), spread, c)), r.uniform(*t60, c), pareto(r, c, g, 14), r, ring=True)


@sound('rain_loop', 'ambience', -26, loop=True, br=112)
def rain_loop():
    """rain on asphalt, leaves and car roofs around the listener"""
    r = rng('rain-loop')
    L = loop_len(10.0)
    y = np.stack([.75 * unit(drops(L, r, 2600, 4300, .5, (.0008, .0035))) + .45 * unit(drops(L, r, 240, 1700, .45, (.002, .007), 1.2)) for _ in range(2)])
    y += .60 * shaped(L, r, [(120, -26), (400, -16), (1200, -7), (3000, -2), (6500, 0), (11000, -4), (16000, -12)], 2)
    y += .25 * np.stack([unit(bubbles(L, r, r.uniform(0, L / SR - .1, 160), 500, 2100, 1.7, (.004, .014))) for _ in range(2)])
    return y * (1 + .05 * rlfo(L, r, .4))


@sound('rain_roof_loop', 'ambience', -25, loop=True, br=96)
def rain_roof_loop():
    """the same rain on the sheet metal above one's own head"""
    r = rng('rain-roof')
    L = loop_len(8.0)
    y = np.zeros((2, L))
    for ch in range(2):
        a = unit(drops(L, r, 420, 1150, .42, (.006, .022), 1.35)) + .8 * unit(drops(L, r, 900, 2300, .4, (.003, .010), 1.5))
        y[ch] = a + .9 * unit(cyc(lambda s: reson(s, 310, 3) + .7 * reson(s, 520, 4) + .4 * reson(s, 910, 4), drops(L, r, 300, 700, .5, (.01, .03), 1.3)))
    y += .55 * shaped(L, r, [(100, -12), (300, -4), (900, 0), (2200, -5), (6000, -16), (12000, -30)], 2)
    return y


@sound('leaves_loop', 'ambience', -34, loop=True, br=80)
def leaves_loop():
    """a light wind in ficus crowns"""
    r = rng('leaves-loop')
    L = loop_len(11.0)
    y = np.zeros((2, L))
    for ch in range(2):
        for k in range(3):
            g = np.clip(.35 + .75 * rlfo(L, r, .28, .02) * .6 + .25 * rlfo(L, r, 1.4), .04, 2) ** 1.6
            y[ch] += g * cyc(lambda s, k=k: bp(s, (1400, 2600, 4200)[k], (3600, 6200, 10500)[k], 1), white(L, r)) * (1, .9, .55)[k]
        c = 1500
        y[ch] += .30 * np.std(y[ch]) * unit(drops(L, r, c / 11, 5200, .35, (.001, .004), 1.5))
    return dsp.width(y, .8)


# ================================================================ the constant machines of the town
@sound('motorway_loop', 'ambience', -26, loop=True, br=80)
def motorway_loop():
    """ten lanes in a trench, heard from the edge: a broad roar with single trucks in it"""
    r = rng('motorway')
    L = loop_len(16.0)
    y = .9 * shaped(L, r, [(30, -20), (60, -9), (120, -5), (260, -3), (600, 0), (1000, -1), (1700, -7), (3500, -19), (8000, -36)], 2)
    y *= 1 + .16 * rlfo(L, r, .5) + .10 * rlfo(L, r, 1.6)
    p = np.zeros((2, L))
    for k in range(30):
        d = r.uniform(3.0, 5.5)
        big = r.random() < .22
        z = fx.passby(r, d, r.uniform(20, 29), r.uniform(22, 55), None, 0, 1, r.choice([-1, 1]), -.7)
        if big:
            z = z * .8 + pan(lp(unit(np.sin(TAU * r.uniform(68, 92) * tt(z.shape[1]) + 1.5 * np.sin(TAU * 23 * tt(z.shape[1])))), 400, 1) * np.sin(np.linspace(0, np.pi, z.shape[1])) ** 2, 0) * np.std(z)
        t0, g = r.integers(0, L), r.uniform(.4, 1) * (1.25 if big else 1)
        for ch in range(2):
            wrap(p[ch], z[ch] / (np.std(z) + 1e-9), t0, g)
    y = unit(y) + .42 * unit(p)
    return dsp.tone_match(y, (None, -12, -6, -3.5, -2.5, -4, -11, -22, -36, -50), 7, loop=True)


@sound('aircon_loop', 'ambience', -32, loop=True, br=64)
def aircon_loop():
    """outdoor unit on a wall: compressor, fan, a loose grille"""
    r = rng('aircon')
    L = loop_len(6.0)
    t = np.arange(L) / L
    w = lambda f: TAU * round(f * L / SR) * t
    y = sum(a * np.sin(w(49.7 * k) + r.uniform(0, 6)) for k, a in ((1, .55), (2, 1), (3, .3), (4, .42), (6, .16), (8, .10)))
    y = y * (1 + .10 * np.sin(w(1.33))) + .20 * np.sin(w(1188) + .3 * np.sin(w(24.8)))
    fan = shaped(L, r, [(60, -14), (200, -3), (500, 0), (1200, -3), (3000, -10), (8000, -24)]) * (1 + .22 * np.sin(w(24.8)) + .08 * rlfo(L, r, 3))
    c = 60
    rat = grains(L, (np.arange(c) + r.uniform(-.2, .2, c)).clip(0) / c * L / SR, r.uniform(1300, 2600, c), r.uniform(.006, .014, c), r.uniform(.2, 1, c), r, ring=True)
    return unit(y) * .55 + unit(fan) * .8 + .05 * norm(rat) * (1 + rlfo(L, r, .6))


# ================================================================ building sites
@sound('site', 'ambience', -26, 4, br=64)
def site(i):
    r = rng('site', i)
    if i == 1:                                     # hammer on a steel prop
        y = np.zeros(secs(2.6))
        for k in range(5):
            m = secs(.5)
            z = .8 * metal(m, r, 420, 6200, 16, .22, .05) + .35 * noise_hit(m, r, [(300, -4), (1200, 0), (4000, -4)], .02, .0005) + .4 * thump(m, 240, 130, .05, .006)
            place(y, z * r.uniform(.7, 1), secs(.05 + k * .43 + r.normal(0, .02)))
    elif i == 2:                                   # angle grinder
        n = secs(1.9)
        t = tt(n)
        load = np.interp(t, [0, .25, .4, 1.4, 1.55, 1.9], [0, 0, 1, 1, 0, 0])
        f = 148 * np.interp(t, [0, .25, .45, 1.4, 1.9], [.55, 1.08, .93, .93, 1.0]) * (1 + .012 * unit(lp(white(n, r), 9, 1)))
        y = dsp.saw(f * 2) * .30 + dsp.saw(f * 7.1) * .22 + .5 * bp(white(n, r), 2400, 9000, 1) * (.2 + load) + .5 * load * reson(white(n, r), 3150, 9) * .6
        y = y * np.interp(t, [0, .12, 1.7, 1.9], [0, 1, .8, 0])
    elif i == 3:                                   # hammer drill in concrete
        n = secs(1.7)
        t = tt(n)
        m = int(1.7 * 46)
        st = np.arange(m) / 46 + r.normal(0, .0012, m)
        y = np.zeros(n)
        for q in st:
            z = secs(.03)
            place(y, .9 * noise_hit(z, r, [(300, -3), (900, 0), (2500, -2), (7000, -9)], .010, .0004) + .5 * thump(z, 210, 120, .018, .004), secs(max(q, 0)), r.uniform(.7, 1))
        y = y * np.interp(t, [0, .06, 1.6, 1.7], [0, 1, 1, 0]) + .16 * dsp.saw(np.full(n, 236.)) * np.interp(t, [0, .1, 1.5, 1.7], [0, 1, 1, 0])
    else:                                          # scaffold tubes fall on each other
        y = np.zeros(secs(1.9))
        for k, q in enumerate((.02, .16, .24, .43, .52, .71, .98)):
            m = secs(.9)
            f = r.uniform(310, 520)
            z = norm(modal(m, f * np.array([1, 2.76, 5.4, 8.93]), np.array([.55, .4, .24, .12]), np.array([1, .8, .5, .3]) * r.uniform(.6, 1.2, 4)))
            place(y, .7 * z + .4 * noise_hit(m, r, [(300, -3), (1500, 0), (5000, -4)], .012, .0004), secs(q), .95 * .84 ** k)
    ir = np.ravel(crowd.plaza_ir(1, 1.5, 'site', .14))
    n = len(y)
    y = np.pad(norm(y), (0, secs(.9)))
    y = lp(y, 5200, 1) + .8 * dsp.conv(lp(y, 3200, 1), ir)[:len(y)]
    return fade(y, 0, .8)


# ================================================================ people in numbers
@sound('clap_group', 'crowd', -21, 2, br=64)
def clap_group(i):
    """twenty people applaud for a moment"""
    r = rng('clap-group', i)
    d = (2.3, 3.1)[i - 1]
    N = secs(d)
    st, am = [], []
    for k in range(24):
        a, b, rate = r.gamma(2, .10), d * r.uniform(.55, .95), r.normal(4.6, .5)
        t = np.arange(a, b, 1 / rate)
        t = t + r.normal(0, .010, len(t))
        st.append(t)
        am.append(r.lognormal(0, .35) * r.uniform(.6, 1.15, len(t)) * np.interp(t, [a, b - .5, b], [1, .9, .35]))
    y = crowd.clap_grains(r, np.concatenate(st).clip(0), np.concatenate(am), N, False)
    y = np.pad(unit(y), (0, secs(.6)))
    y = y + .5 * dsp.conv(y, np.ravel(crowd.plaza_ir(1, 1.0, 'clapg', .08)))[:len(y)]
    return fade(hp(lp(y, 9000, 1), 350, 1), .002, .5)


@sound('crowd_applause_loop', 'crowd', -21, loop=True, br=80)
def crowd_applause_loop():
    """hundreds clapping, nobody together"""
    r = rng('applause')
    L = loop_len(7.68)
    dur = L / SR
    out = np.zeros((2, L))
    for people, g, fc, w in ((14, 1.0, 11000, .8), (70, .62, 6500, .95), (330, .55, 3600, 1.0)):
        for side in range(4):
            st, am = [], []
            for k in range(max(2, people // 4)):
                m = max(8, round(r.normal(4.7, .55) * dur))
                st.append(((np.arange(m) + r.random()) * dur / m + r.normal(0, .014, m)) % dur)
                am.append(r.lognormal(0, .4) * r.uniform(.55, 1.15, m))
            y = crowd.clap_grains(r, np.concatenate(st), np.concatenate(am), L)
            y = cyc(lambda s: lp(s, fc, 1), y)
            out += haas(unit(y), w * (-1 + 2 * side / 3)) * g * .5
    out = out + .40 * cconv(out, crowd.plaza_ir(2, 1.1, 'applause', .10))
    return dsp.tone_match(out, (None, -38, -28, -17, -9.5, -4.8, -4.0, -7.5, -14, -24), 8, loop=True)


@sound('crowd_roar_loop', 'crowd', -24, loop=True, br=80)
def crowd_roar_loop():
    """a square full of people calling out, without an edge: open vowels of a few hundred voices over boiling noise"""
    r = rng('roar-loop')
    L = loop_len(12.0)
    out = np.zeros((2, L))
    for side in range(5):
        near, far = crowd.exclaim(f'roar{side}', 14.0, 64, [("'a:", 3), ("h'ej", 2), ("j'e:", 2), ("w'u:", 1.6, 1.25), ("w'o:", 2)], lambda q: float(q.uniform(0, 12.6)), (.6, 1.5), (250, 45), (410, 70), (-1.5, 3), .95, fall=5)
        z = np.zeros(L)
        wrap(z, unit(near) * .5 + unit(far), 0)
        out += haas(z, -1 + side / 2) * .45
    b = np.stack([sum(g * cyc(lambda s, f=f, q=q: reson(s, f, q), white(L, r)) for f, q, g in ((620, 1.3, 1), (1100, 1.5, .8), (1900, 1.8, .4))) for _ in range(2)])
    out = unit(out) + .45 * unit(b) * (1 + .16 * rlfo(L, r, 2.5))
    out = out + .8 * cconv(out, crowd.plaza_ir(2, 1.9, 'roar'))
    out *= 1 + .12 * rlfo(L, r, .6)
    return dsp.tone_match(out, (None, -30, -19, -9, -4.2, -4.4, -8.5, -15, -25, -38), 8, loop=True)


@sound('crowd_laugh', 'crowd', -22, 2, br=64)
def crowd_laugh(i):
    """a few people laugh about something"""
    r = rng('laugh', i)
    dur = (2.2, 2.8)[i - 1]
    N = int(dur * FS)
    near = np.zeros(N)
    for k in range((7, 11)[i - 1]):
        p = vc.person(r)
        f = r.normal(215, 32) if p['sex'] == 'm' else r.normal(345, 48)
        d = vc.analyse(r.choice(["h'a", "h'a", "h'e", "'a"]), p['variant'], 150, p['pitch'])
        t, rate, m = r.gamma(2, .14), r.uniform(4.3, 5.8), r.integers(4, 10)
        g = r.lognormal(0, .4)
        for q in range(m):
            y, on = vc.syllable(d, r.uniform(.10, .16), float(np.clip(f * (1.06 - .028 * q) * r.uniform(.96, 1.05), 90, 600)), r, p['formant'], .75, p['breath'] + .22, scoop=2, fall=3, glide=-1.5)
            place(near, y / (np.std(y) * 6 + 1e-9), int((t + q / rate) * FS) - on, g * .93 ** q * (1 if q else .8))
    y = vc.up2(near)
    y = np.pad(unit(y), (0, secs(.5)))
    return fade(dsp.compress(norm(y + .35 * dsp.conv(y, np.ravel(crowd.plaza_ir(1, .8, 'laugh', .06)))[:len(y)]), -18, 2, .01, .2, 6), .004, .5)


def mumble(i, sex):
    """a phrase of a language that does not exist, for people too far away to be understood"""
    r = rng('mumble-' + sex, i)
    var = (vc.MEN if sex == 'm' else vc.WOMEN)[i * 3 % 10]
    x = vc.say(crowd.gibberish(r, (8, 6, 9, 7)[i - 1]), 'he', var, int(r.integers(150, 185)), int(r.integers(38, 62)))
    x = vc.natural(x, r, (.98 if sex == 'm' else 1.12) * r.uniform(.94, 1.06), r.uniform(.96, 1.04), 1.35, .10)
    x = vc.up2(x)
    x = x[:secs(3.6)]
    x = dsp.eq(x, ('peak', 320, 2, .8), ('peak', 2700, 3.5, .9), ('high', 6000, -4))
    return fade(dsp.compress(norm(hp(x, 95, 2)), -20, 2.6, .006, .12, 6), .01, .12)


@sound('mumble_m', 'voice', -23, 4, br=48)
def mumble_m(i):
    return mumble(i, 'm')


@sound('mumble_f', 'voice', -23, 4, br=48)
def mumble_f(i):
    return mumble(i, 'f')


# ================================================================ music from other cars, the space between stations
BOOM = (('radio_hiphop_1', 8), ('radio_med_1', 8), ('radio_techno_1', 8), ('radio_hiphop_2', 8))


def _boom(k):
    """eight bars of a radio song as a car plays them: too much bass, a rattling boot lid"""
    name, bars = BOOM[k]
    p = os.path.join(bank.SRC, name + '.wav')
    if os.path.exists(p):
        import soundfile as sf
        x = sf.read(p)[0].T
    else:
        x = bank.load(name)
    x = dsp.to_mono(x)
    # tempo from the bass, bars counted from the loudest stretch
    hop = 256
    b = np.maximum(np.diff(np.log(np.convolve(lp(np.abs(lp(x, 160, 2)), 30, 1), np.ones(hop) / hop, 'same')[::hop] + 1e-5), prepend=0), 0)
    fr = SR / hop
    ac = np.correlate(b - b.mean(), b - b.mean(), 'full')[len(b) - 1:]
    lag = np.arange(int(fr * 60 / 150), int(fr * 60 / 78))
    q = lag[np.argmax(ac[lag] + .6 * ac[(lag * 2)] + .5 * ac[lag * 4])]
    fine = np.linspace(q - .8, q + .8, 161)
    q = fine[np.argmax([np.interp(f * 16, np.arange(len(ac)), ac) + np.interp(f * 32, np.arange(len(ac)), ac) for f in fine])]
    beat = q * hop
    L = int(round(beat * 4 * bars / bank.Q)) * bank.Q
    e = np.convolve(lp(np.abs(x), 5, 1), np.ones(8) / 8, 'same')
    starts = np.arange(int(beat * 4 * 8), len(x) - L - SR * 2, int(beat * 4))
    a = max(starts, key=lambda s: e[s:s + L:2000].mean())
    ph = [b[((a + j * beat / 16 + np.arange(4 * bars) * beat) / hop).astype(int) % len(b)].sum() for j in range(16)]
    a = int(a + np.argmax(ph) * beat / 16) - secs(.01)
    y = dsp.sg.resample(x[a:a + int(round(beat * 4 * bars))], L)
    m = secs(.03)
    y[-m:] = y[-m:] * np.linspace(1, 0, m) + x[a - m:a] * np.linspace(0, 1, m)
    y = cyc(lambda s: dsp.eq(s, ('low', 95, 7), ('peak', 62, 4, 1.2), ('peak', 420, -3, .8), ('high', 5000, -3)), y)
    env = cyc(lambda s: dsp.follow(lp(np.abs(s), 90, 1), .003, .05), lp(y, 110, 2))
    r = rng('boom', k)
    rat = cyc(lambda s: bp(s, 900, 2600, 1), white(L, r)) * np.clip(env / np.percentile(env, 92) - .75, 0, 1)
    print(f'   {name}: {60 / (beat / SR):.1f} bpm, from {a / SR:.1f} s, {L / SR:.2f} s')
    return np.tanh(1.4 * norm(y) + .07 * unit(rat) * .3)


for _k in range(len(BOOM)):
    sound(f'boom_{_k + 1}_loop', 'music', -20, loop=True, br=64)(lambda k=_k: _boom(k))


@sound('radio_static', 'ui', -24, br=64)
def radio_static():
    """turning the knob: hiss, a whistle that slides through, crackle, a splinter of a station"""
    r = rng('radio-static')
    n = secs(.55)
    t = tt(n)
    f = np.interp(t, [0, .16, .30, .55], [2900, 700, 1500, 380])
    y = .30 * bp(white(n, r), 500, 5200, 1) * (1 + .5 * unit(lp(white(n, r), 25, 1))).clip(.1) + .16 * dsp.sine(f) * np.interp(t, [0, .1, .3, .5, .55], [0, 1, .4, .8, 0])
    c = 40
    y += .20 * norm(grains(n, r.uniform(0, .5, c), r.uniform(1200, 4800, c), r.uniform(.0006, .003, c), pareto(r, c, 1.4, 9), r))
    m = secs(.10)
    place(y, .22 * bp(dsp.saw(np.full(m, 330.)) + dsp.saw(np.full(m, 415.)), 500, 3000, 1) * np.hanning(m), secs(.22))
    return fade(y, .004, .05)


if __name__ == '__main__':
    for nm_ in (sys.argv[1:] or SOUNDS):
        SOUNDS[nm_]()
    write_index()
