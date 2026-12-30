"""Stage 3: impacts, footsteps, combat toys, shops, phone and UI, animals, interiors."""
import sys

import numpy as np

import drums as D
import dsp
import fx
from bank import loop_len, put, write_index
from dsp import (SR, TAU, bp, cconv, conv, cyc, dec, fade, haas, hp, lp, modal, norm, pan, place, reson, reverb_ir, rlfo,
                 rng, sat, saw, secs, seg, shaped, svf, tt, unit, white, wrap)
from fx import chirp, grains, metal, noise_hit, thump

SOUNDS = {}


def sound(fn):
    SOUNDS[fn.__name__] = fn
    return fn


def room(kind, ch=1):
    p = {'small': ({250: .30, 1000: .26, 4000: .16}, .004, .012), 'shop': ({125: .5, 500: .55, 2000: .45, 6000: .28}, .008, .03),
         'mall': ({125: 1.9, 500: 2.2, 2000: 1.7, 6000: .8}, .03, .09), 'hall': ({125: 2.0, 500: 1.8, 2000: 1.4, 6000: .7}, .025, .08),
         'street': ({125: 1.0, 500: 1.1, 2000: .8, 6000: .4}, .018, .09), 'city': ({63: 3.0, 250: 2.6, 1000: 1.9, 4000: .8}, .06, .35)}[kind]
    return reverb_ir(p[0], rng('room', kind), pre=p[1], build=p[1] * 1.5, er=9, er_len=p[2], er_gain=.8, hi=8000, ch=ch)


def wet(x, kind, g, tail=None):
    ir = room(kind)
    y = conv(x, ir) * g
    y[:len(x)] += x
    if tail is not None:
        y = fade(y[:len(x) + secs(tail)], 0, tail * .8)
    return y


# ================================================================ impacts
@sound
def glass_break():
    r = rng('glass')
    n = secs(1.7)
    y = 1.0 * noise_hit(n, r, [(300, -14), (1200, -5), (3000, 0), (7000, -1), (13000, -6)], .07, .0004)
    y += .5 * thump(n, 260, 150, .05)
    y += .55 * norm(modal(n, r.uniform(700, 3400, 14), r.uniform(.03, .10, 14), r.uniform(.4, 1, 14)))
    t1 = np.sort(r.exponential(.05, 90))
    y += .75 * norm(fx.shards(n, r, t1, fx.pareto(r, 90, 1.7, 5) * np.exp(-t1 / .1), 2100, 10500, 4, (.02, .12)))
    t2 = np.sort(.16 + r.exponential(.24, 85))
    t2 = t2[t2 < 1.6]
    y += .42 * norm(fx.shards(n, r, t2, fx.pareto(r, len(t2), 1.6, 6) * np.exp(-(t2 - .16) / .35), 2300, 9800, 5, (.05, .32)))
    y = wet(np.tanh(1.6 * y) / 1.6, 'street', .10, .3)
    put('glass_break', y, 'impact', -18, br=80)


@sound
def metal_clang():
    r = rng('clang')
    n = secs(1.5)
    f = 296 * np.array([1, 2.74, 5.31, 8.65, 12.7, 1.94, 4.12, 6.9, 10.4, 15.1])
    y = modal(n, f * (1 + r.normal(0, .004, 10)), np.array([.9, 1.1, .8, .5, .3, .5, .45, .4, .25, .15]), [.7, 1, .8, .55, .3, .4, .4, .3, .2, .12])
    y += modal(n, f * 1.0062, np.array([.9, 1.1, .8, .5, .3, .5, .45, .4, .25, .15]), [.4, .6, .5, .3, .2, .2, .2, .2, .1, .1], 1.3)
    y = norm(y) + .5 * norm(metal(n, r, 180, 6000, 40, .01, .09, -.3)) + .5 * thump(n, 170, 95, .06)
    for t, g in ((.21, .22), (.36, .10)):
        place(y, norm(modal(secs(.6), f[:7] * 1.01, .35, r.uniform(.3, 1, 7))) * g, secs(t))
    put('metal_clang', wet(np.tanh(1.3 * y), 'street', .10, .3), 'impact', -19, br=64)


@sound
def bin_hit():
    """big wheelie bin: hollow plastic, lid slaps back, wheels rattle"""
    r = rng('bin')
    n = secs(1.0)
    y = np.zeros(n)

    def body(g, k=1.0, m=secs(.4)):
        f = k * np.array([92, 148, 213, 287, 365, 470, 610, 840, 1150, 1500])
        q = modal(m, f * r.uniform(.97, 1.03, 10), np.array([.16, .15, .13, .11, .09, .07, .05, .04, .03, .025]), np.array([1, .9, .9, .7, .6, .5, .4, .35, .25, .2]) * r.uniform(.7, 1.2, 10))
        return (norm(q) + .45 * noise_hit(m, r, [(150, -4), (500, 0), (1500, -7), (5000, -18)], .035)) * g
    place(y, body(1.0), 0)
    place(y, body(.5, 1.5, secs(.25)), secs(.165))
    place(y, body(.28, 1.42, secs(.2)), secs(.262))
    for k in range(9):
        place(y, norm(fx.metal(secs(.05), r, 420, 2600, 10, .008, .03)) * .12 * .82 ** k * r.uniform(.6, 1.2), secs(.10 + .062 * k + r.uniform(0, .015)))
    put('bin_hit', wet(np.tanh(1.3 * y), 'street', .10, .25), 'impact', -21, br=64)


@sound
def barrier_hit():
    """wooden police-style barrier knocked over"""
    r = rng('barrier')
    n = secs(1.25)
    y = np.zeros(n)

    def wood(g, k=1.0, bright=1.0):
        m = secs(.22)
        f = k * np.array([176, 398, 655, 910, 1290, 1810, 2540, 3300])
        q = modal(m, f * r.uniform(.96, 1.04, 8), np.array([.09, .08, .065, .05, .04, .03, .02, .015]), np.array([.8, 1, .85, .7, .55 * bright, .4 * bright, .3 * bright, .2 * bright]) * r.uniform(.6, 1.2, 8))
        return (norm(q) + .4 * bright * D.click(m, r, 900, 6000, .008) + .3 * thump(m, 130, 80, .05)) * g
    place(y, wood(1.0), 0)
    place(y, D.click(secs(.05), r, 1200, 7000, .02) * .35, secs(.004))      # splinter
    for t, g, k in ((.30, .75, .82), (.352, .5, 1.15), (.47, .55, .9), (.535, .28, 1.25), (.60, .2, 1.0), (.70, .12, 1.1)):
        place(y, wood(g, k, .8), secs(t + r.uniform(-.006, .006)))
    put('barrier_hit', wet(np.tanh(1.2 * y), 'street', .10, .25), 'impact', -21, br=64)


# ================================================================ feet and bodies
# numbers found by walking on them: tests/walk.py puts the steps into a walk and a run and asks the classifier for "Walk, footsteps"
STEP = {
    'asphalt': dict(hg=1.13, hf=66, ht=.0223, at=.00057, nz=.386, nlo=106, nw=3.5, nt=.024, mg=.05, mf=458, mt=.0174, gg=.116, gn=30, gd=.0961, gf=1810, gs=.613, gt=.0008, td=.109, tg=.25, ro=.103),
    'tile': dict(hg=.905, hf=63.9, ht=.025, at=.0004, nz=.463, nlo=120, nw=3.9, nt=.0173, mg=.213, mf=438, mt=.021, gg=.105, gn=13, gd=.08, gf=1580, gs=.687, gt=.00124, td=.103, tg=.3, ro=.182),
    'grass': dict(hg=.982, hf=59.1, ht=.041, at=.018, nz=.355, nlo=250, nw=3.94, nt=.05, mg=0, mf=301, mt=.0261, gg=.355, gn=92, gd=.0972, gf=4050, gs=.201, gt=.00407, td=.138, tg=.458, ro=.4),
    'gravel': dict(hg=.626, hf=98.2, ht=.0506, at=.00393, nz=.2, nlo=125, nw=5.09, nt=.0914, mg=0, mf=247, mt=.0404, gg=1.29, gn=127, gd=.11, gf=3700, gs=.297, gt=.004, td=.115, tg=.503, ro=.617),
    'metal': dict(hg=.752, hf=64.6, ht=.0231, at=.000945, nz=.246, nlo=104, nw=3.46, nt=.0244, mg=.25, mf=152, mt=.0863, gg=.106, gn=7, gd=.1, gf=3400, gs=.777, gt=.00181, td=.075, tg=.291, ro=.176),
    'wood': dict(hg=1.3, hf=50.7, ht=.0287, at=.000544, nz=.572, nlo=90.7, nw=4.29, nt=.01, mg=.305, mf=185, mt=.0315, gg=.113, gn=12, gd=.0892, gf=1810, gs=.779, gt=.00512, td=.137, tg=.258, ro=.137),
}


def step(surface, r):
    """heel, roll, ball of the foot; each of them pressure, noise of the sole, grains of dirt and the body of the ground"""
    p = STEP[surface]

    def part(g, k, soft):
        m = secs(.30)
        t = tt(m)
        z = p['hg'] * thump(m, p['hf'] * 1.9 * k, p['hf'] * k, p['ht'], .010, 1.5)
        z += p['nz'] * unit(bp(white(m, r), p['nlo'], min(p['nlo'] * p['nw'], 16000), 1)) * .25 * np.minimum(1, t / (p['at'] * soft)) * 10 ** (-3 * t / (p['nt'] * soft))
        if p['mg']:
            f = p['mf'] * k * np.array([1, 1.62, 2.41, 3.77, 5.3]) * r.uniform(.96, 1.04, 5)
            z += p['mg'] * norm(modal(m, f, p['mt'] * (f / f[0]) ** -.6, np.array([1, .8, .6, .4, .25]) * r.uniform(.6, 1.2, 5), r.uniform(0, TAU, 5)))
        c = p['gn']
        at = .002 + np.abs(r.normal(p['gd'] * .3, p['gd'], c))
        z += p['gg'] * norm(grains(m, at, np.exp(r.normal(np.log(p['gf']), p['gs'], c)).clip(200, 15000), r.uniform(.3, 1.4, c) * p['gt'], fx.pareto(r, c, 1.6, 8) * np.exp(-at / (p['gd'] * 1.6)), r))
        return g * z
    y = np.zeros(secs(.50))
    td = p['td'] * r.uniform(.9, 1.12)
    place(y, part(1, r.uniform(.95, 1.06), 1), 0)
    m = secs(td + .05)                             # the sole rolls over the ground
    roll = unit(bp(white(m, r), p['nlo'] * 1.3, min(p['nlo'] * p['nw'] * 1.6, 15000), 1)) * .12 * np.sin(np.linspace(0, np.pi, m)) ** 1.5 * (1 + .8 * unit(lp(white(m, r), 90, 1))).clip(0)
    place(y, p['ro'] * roll, secs(.012))
    place(y, part(p['tg'], r.uniform(1.02, 1.16), 1.35), secs(td))
    return wet(np.tanh(1.2 * y), 'shop' if surface == 'tile' else 'small', .08 if surface == 'tile' else .04, .15)


for _s, _c, _lv in (('asphalt', 4, -31), ('tile', 4, -30), ('grass', 3, -33), ('gravel', 4, -31), ('wood', 3, -30), ('metal', 3, -30)):
    for _i in range(1, _c + 1):
        def _f(s=_s, i=_i, lv=_lv):
            put(f'step_{s}_{i}', step(s, rng('stp', s, i - 1)), 'foot', lv, br=48)
        SOUNDS[f'step_{_s}_{_i}'] = _f


def cloth(n, r, env):
    x = shaped(n, r, [(150, -14), (500, -4), (1500, 0), (3500, -4), (8000, -14)])
    return x * env * (1 + .5 * np.clip(unit(lp(white(n, r), 28, 1)), -1.5, 2))


@sound
def jump():
    r = rng('jump')
    n = secs(.42)
    y = np.zeros(n)
    place(y, step('asphalt', r)[:secs(.12)] * .8, 0)
    e = seg([(0, 0), (.05, .5), (.13, 1), (.24, .35), (.42, 0)], n)
    a = svf(white(n, r), np.interp(tt(n), [0, .16, .42], [450, 1700, 700]), 1.1, 'bp')
    y += .10 * cloth(n, r, e) + .20 * unit(a) * e * .5
    put('jump', y, 'foot', -30, br=48)


@sound
def land():
    r = rng('land')
    n = secs(.5)
    y = np.zeros(n)
    place(y, thump(secs(.25), 135, 58, .10, .015, 1.4) * .9, 0)
    place(y, step('asphalt', r) * 1.0, 0)
    place(y, step('asphalt', r) * .8, secs(.028))
    y += .13 * cloth(n, r, seg([(0, 1), (.05, .6), (.2, .25), (.5, 0)], n))
    put('land', np.tanh(1.3 * y), 'foot', -25, br=48)


def punch(i):
    r = rng('punch', i)
    n = secs(.32)
    k = (1.0, .86, 1.14)[i - 1]
    y = .80 * thump(n, 240 * k, 84 * k, .055, .014, 1.8)
    y += 1.05 * noise_hit(n, r, [(150, -6), (420, -1), (1100, 0), (2600, -3), (6000, -12)], (.045, .06, .035)[i - 1], .0008)
    y += .60 * norm(modal(n, k * np.array([310, 520, 880, 1420]), [.05, .04, .03, .02], [1, .8, .6, .4]))
    y += (.25, .12, .40)[i - 1] * D.click(n, r, 1300, 6500, .012)
    y += .035 * cloth(n, r, seg([(0, .6), (.05, 1), (.2, .2), (.32, 0)], n))
    return wet(np.tanh(3.2 * y), 'small', .06, .1)


for _i in (1, 2, 3):
    SOUNDS[f'punch_{_i}'] = lambda i=_i: put(f'punch_{i}', punch(i), 'impact', -19, br=64)


def whoosh(key, d, f0, f1, q):
    r = rng('whoosh', key)
    n = secs(d)
    u = np.linspace(0, 1, n)
    f = np.interp(u, [0, .55, 1], [f0, f1, f0 * .8])
    e = np.sin(np.pi * u ** 1.25) ** 2.2
    y = unit(svf(white(n, r), f, q, 'bp')) + .4 * unit(svf(white(n, r), f * 2.3, q, 'bp')) + .35 * unit(svf(white(n, r), f * .45, 1, 'bp'))
    return y * e


@sound
def whoosh_1():
    put('whoosh_1', whoosh(1, .26, 420, 1900, 1.4), 'impact', -27, br=48)


@sound
def whoosh_2():
    put('whoosh_2', whoosh(2, .42, 220, 1050, 1.2), 'impact', -26, br=48)


@sound
def body_fall():
    r = rng('fall')
    n = secs(.85)
    y = np.zeros(n)
    for t, g, f in ((0, 1.0, 120), (.085, .7, 150), (.17, .8, 105), (.262, .35, 160), (.37, .2, 170)):
        m = secs(.25)
        q = thump(m, f, f * .48, .10, .014, 1.5) + .4 * noise_hit(m, r, [(100, 0), (400, -1), (1300, -7), (5000, -18)], .05, .002)
        place(y, q * g, secs(t + r.uniform(0, .008)))
    y += .07 * cloth(n, r, seg([(0, .8), (.1, 1), (.35, .6), (.6, .15), (.85, 0)], n))
    c = 60
    t = r.gamma(2, .1, c)
    y += .10 * norm(grains(n, t, r.uniform(1500, 6500, c), r.uniform(.002, .006, c), fx.pareto(r, c), r))
    put('body_fall', wet(np.tanh(1.3 * y), 'small', .06, .1), 'impact', -22, br=48)


# ================================================================ paint, water, smoke, bangs
def bubbles(n, r, times, lo=350, hi=1700, up=1.7, d=(.008, .03)):
    """wet blobs: short sine glides"""
    y = np.zeros(n)
    for t in times:
        f = lo * (hi / lo) ** r.random()
        q = chirp(r.uniform(*d) * 1.4, [(0, f), (1, f * r.uniform(1.15, up))], [(0, 0), (.12, 1), (1, 0)], (1, .15))
        place(y, q * r.uniform(.3, 1), secs(t))
    return y


def paintgun(i):
    r = rng('paintgun', i)
    n = secs(.30)
    k = (1.0, 1.12)[i - 1]
    y = .8 * thump(n, 330 * k, 120 * k, .045, .010, 1.5)
    air = svf(white(n, r), 1300 + 7500 * np.exp(-tt(n) / .022), .8, 'lp')
    y += .55 * unit(hp(air, 350, 1)) * dec(n, .10) * seg([(0, 0), (.0015, 1), (.3, 1)], n) * .6
    y += .5 * norm(modal(n, k * np.array([740, 1230, 2140, 3350, 5100]), [.035, .03, .02, .014, .010], [1, .9, .8, .6, .4]))
    place(y, norm(modal(secs(.05), k * np.array([1650, 2900, 4300]), [.014, .011, .008], [1, .8, .5])) * .22, secs(.052))
    return wet(np.tanh(1.5 * y), 'street', .09, .2)


def splat(i):
    r = rng('splat', i)
    n = secs(.55)
    y = 1.0 * noise_hit(n, r, [(150, -6), (450, 0), (1300, -1), (3200, -5), (8000, -15)], (.055, .075)[i - 1], .0012)
    y += .5 * thump(n, 240, 105, .05)
    y += .34 * bubbles(n, r, np.abs(r.normal(.02, .03, 16)), 420, 2100)
    y += .13 * bubbles(n, r, .06 + r.gamma(1.6, .07, 13), 600, 2600, 1.9, (.005, .014))
    c = 70
    t = r.exponential(.05, c)
    y += .25 * norm(grains(n, t, r.uniform(1200, 6500, c), r.uniform(.003, .009, c), fx.pareto(r, c), r))
    return wet(np.tanh(1.3 * y), 'small', .06, .1)


for _i in (1, 2):
    SOUNDS[f'paintgun_{_i}'] = lambda i=_i: put(f'paintgun_{i}', paintgun(i), 'impact', -19, br=64)
    SOUNDS[f'splat_{_i}'] = lambda i=_i: put(f'splat_{i}', splat(i), 'impact', -22, br=64)


@sound
def balloon_burst():
    r = rng('balloon')
    n = secs(.95)
    y = .9 * D.click(n, r, 900, 8000, .014) + .6 * thump(n, 310, 140, .04)
    m = n - secs(.008)
    e = seg([(0, .2), (.012, 1), (.07, .7), (.25, .22), (.6, .05), (.95, 0)], m)
    s = shaped(m, r, [(200, -10), (600, -2), (1800, 0), (4500, -4), (10000, -12)])
    place(y, .42 * s * e * (1 + .35 * np.clip(unit(lp(white(m, r), 55, 1)), -1.6, 2)), secs(.008))
    c = 260
    t = .01 + r.gamma(1.5, .10, c)
    y += .45 * norm(grains(n, t, 900 * (7000 / 900) ** r.random(c), r.uniform(.004, .012, c), fx.pareto(r, c, 1.7, 6), r))
    y += .30 * bubbles(n, r, .02 + r.gamma(1.5, .11, 34), 450, 2600, 1.8, (.006, .02))
    put('balloon_burst', wet(np.tanh(1.3 * y), 'street', .10, .25), 'impact', -20, br=64)


@sound
def water_cannon_loop():
    r = rng('cannon')
    L = loop_len(3.6)
    y = shaped(L, r, [(40, -10), (90, -4), (250, -3), (600, 0), (1400, -1), (3000, -5), (7000, -11), (14000, -22)])
    y *= 1 + .13 * rlfo(L, r, 14) + .08 * rlfo(L, r, 45)
    c = 1500
    y += .55 * unit(grains(L, r.random(c) * L / SR, 700 * (6500 / 700) ** r.random(c), r.uniform(.003, .010, c), fx.pareto(r, c, 1.7, 7), r, ring=True))
    p = np.arange(L) / L
    y += .16 * sum(np.sin(TAU * round(f * L / SR) * p + .8 * rlfo(L, r, 5)) * g for f, g in ((98, 1), (196, .5), (294, .35), (415, .2)))
    y = cyc(lambda s: sat(unit(s) * .3, 1.4), y)
    put('water_cannon_loop', y, 'impact', -20, loop=True, br=64, file_lufs=-16)


@sound
def flare_loop():
    r = rng('flare')
    L = loop_len(3.6)
    y = shaped(L, r, [(150, -16), (500, -9), (1500, -6), (4000, 0), (8000, -1), (14000, -8)]) * (1 + .10 * rlfo(L, r, 18) + .06 * rlfo(L, r, 70))
    y += .30 * shaped(L, r, [(80, -4), (200, 0), (500, -5), (1200, -20)]) * (1 + .25 * rlfo(L, r, 7))
    c = 130
    y += .75 * unit(grains(L, r.random(c) * L / SR, r.uniform(1300, 6500, c), r.uniform(.002, .007, c), fx.pareto(r, c, 1.3, 9), r, ring=True)) * .5
    put('flare_loop', y, 'impact', -28, loop=True, br=64, file_lufs=-19)


def far_boom(n, r, f0, f1, t60, crack, fc, rumble):
    y = thump(n, f0, f1, t60, .05, 2.0)
    y += crack * noise_hit(n, r, [(60, -2), (180, 0), (500, -3), (1500, -9), (5000, -22)], .09, .0008)
    y += rumble * noise_hit(n, r, [(30, -2), (70, 0), (160, -5), (500, -16)], .9, .02)
    return lp(y, fc, 1)


@sound
def firework_1():
    """shell with a rising whistle, burst, falling crackle; echoes between towers"""
    r = rng('firework1')
    n = secs(3.0)
    y = np.zeros(n)
    m = secs(.78)
    f = np.interp(tt(m), [0, .2, .78], [1500, 2350, 2050]) * (1 + .010 * np.sin(TAU * 17 * tt(m)))
    y[:m] += (np.sin(dsp.phase(f)) + .3 * np.sin(2 * dsp.phase(f)) + .22 * white(m, r)) * seg([(0, 0), (.06, .7), (.5, .5), (.78, .1)], m) * .10
    place(y, thump(secs(.2), 190, 80, .08) * .3, 0)
    b = secs(.86)
    place(y, far_boom(n - b, r, 150, 52, .36, 1.6, 3400, .18) * .62, b)
    c = 210
    t = .86 + .10 + r.gamma(2.2, .28, c)
    k = t < 2.85
    y += .55 * norm(grains(n, t[k], r.uniform(1400, 7000, k.sum()), r.uniform(.003, .012, k.sum()), fx.pareto(r, k.sum(), 1.5, 6) * np.exp(-(t[k] - .9) / 1.0), r))
    y = np.tanh(dsp.compress(wet(y, 'city', .36, .9), -24, 2.2, .003, .2) * 3.2)
    put('firework_1', y, 'impact', -17, br=64)


@sound
def firework_2():
    """double report followed by a wide sizzling willow"""
    r = rng('firework2')
    n = secs(2.9)
    y = np.zeros(n)
    place(y, far_boom(n, r, 170, 58, .32, 1.7, 4000, .18) * .6, 0)
    place(y, far_boom(n - secs(.29), r, 185, 64, .28, 1.6, 4200, .14) * .46, secs(.29))
    e = seg([(0, 0), (.32, 0), (.55, 1), (1.3, .6), (2.4, .1), (2.9, 0)], n)
    y += .055 * shaped(n, r, [(1500, -10), (4000, 0), (9000, -2), (14000, -10)]) * e
    c = 900
    t = .33 + r.gamma(2.4, .32, c)
    k = t < 2.8
    y += .60 * norm(grains(n, t[k], r.uniform(2200, 9000, k.sum()), r.uniform(.002, .008, k.sum()), fx.pareto(r, k.sum(), 1.6, 5) * np.exp(-(t[k] - .33) / .9), r))
    y = np.tanh(dsp.compress(wet(y, 'city', .34, .9), -24, 2.2, .003, .2) * 3.2)
    put('firework_2', y, 'impact', -17, br=64)


@sound
def stun_boom():
    """somewhere behind the next block"""
    r = rng('stun')
    n = secs(1.6)
    y = far_boom(n, r, 125, 43, .55, 1.2, 1500, .35)
    d = np.zeros(n)
    for t, g, fc in ((0, 1, 6000), (.11, .35, 1200), (.23, .28, 900), (.41, .2, 700)):
        place(d, lp(y, fc, 1), secs(t), g)
    y = wet(np.tanh(1.8 * d), 'city', .62, 1.4)
    put('stun_boom', y, 'impact', -15, br=64)


# ================================================================ shops, street furniture
@sound
def sliding_door():
    r = rng('slide')
    n = secs(1.5)
    e = seg([(0, 0), (.10, .8), (.7, 1), (1.05, .6), (1.18, 0), (1.5, 0)], n)
    y = .075 * shaped(n, r, [(80, -6), (250, 0), (900, -5), (3000, -12), (9000, -26)]) * e
    f = np.interp(tt(n), [0, .2, .9, 1.18], [120, 265, 240, 110])
    y += .055 * (saw(f) * .5 + np.sin(dsp.phase(f * 3))) * e
    c = 46
    t = np.sort(r.uniform(.08, 1.12, c))
    y += .10 * norm(grains(n, t, r.uniform(500, 2600, c), r.uniform(.006, .016, c), 1, r))
    place(y, D.click(secs(.05), r, 700, 4000, .012) * .3 + thump(secs(.05), 200, 120, .03) * .3, secs(.02))
    place(y, thump(secs(.25), 150, 82, .10) * .55 + .3 * norm(metal(secs(.25), r, 220, 1800, 14, .02, .08)), secs(1.17))
    put('sliding_door', wet(y, 'shop', .16, .3), 'shop', -27, br=48)


def small_bell(f, t60, r, n=None, v=1.0):
    n = n or secs(t60 * 1.1)
    k = np.array([1, 2.0, 2.41, 3.02, 4.17, 5.43, 6.8])
    y = modal(n, f * k * (1 + r.normal(0, .002, 7)), t60 * np.array([1, .7, .6, .55, .4, .3, .2]), v * np.array([1, .30, .5, .35, .25, .15, .1]) * r.uniform(.8, 1.2, 7))
    y += modal(n, [f * 1.003], [t60 * .9], [.5 * v], 1.0)
    return y + .15 * v * D.click(n, r, 3000, 11000, .004)


@sound
def shop_bell():
    """two little brass bells on a coil spring"""
    r = rng('shopbell')
    n = secs(1.9)
    y = np.zeros(n)
    t, g = 0.0, 1.0
    for k in range(9):
        f = (2093, 2637)[k % 2] * (1 + r.normal(0, .001))
        place(y, small_bell(f, .9, r, secs(.95), g * r.uniform(.6, 1)), secs(t))
        t += (.085 + .012 * k) * r.uniform(.85, 1.15)
        g *= .80
    put('shop_bell', wet(norm(y), 'shop', .10, .35), 'shop', -26, br=64)


@sound
def elevator_ding():
    r = rng('ding')
    n = secs(1.8)
    f = 1318.5
    y = modal(n, f * np.array([1, 2.0, 2.997, 4.1, 5.35]), [1.4, .7, .5, .3, .2], [1, .22, .20, .10, .05]) + modal(n, [f * 1.0006], [1.3], [.3], .5)
    y += .10 * D.click(n, r, 1500, 6000, .006)
    y *= seg([(0, 1), (1.3, 1), (1.8, 0)], n)
    put('elevator_ding', wet(norm(y), 'shop', .12, .4), 'shop', -26, br=64)


@sound
def escalator_loop():
    r = rng('escalator')
    N = 12
    L = loop_len(N * .40)
    p = np.arange(L) / L
    y = sum(g * np.sin(TAU * round(f * L / SR) * p + .25 * rlfo(L, r, 3)) for f, g in ((50, .5), (100, 1), (150, .35), (200, .5), (300, .28), (412, .22), (618, .10), (824, .07)))
    y = .5 * unit(y) + .50 * shaped(L, r, [(40, -4), (100, 0), (300, -6), (900, -12), (2500, -20), (8000, -34)])
    for i in range(N * 2):
        g = (1, .55)[i % 2] * r.uniform(.8, 1.15)
        q = norm(modal(secs(.12), np.array([190, 430, 760, 1290, 2100]) * r.uniform(.98, 1.02, 5), [.06, .04, .03, .02, .015], [1, .8, .6, .5, .3])) * 2.1
        wrap(y, q * g, (i + (0, .08)[i % 2]) / (2 * N) * L)
    y *= 1 + .06 * np.sin(TAU * 4 * p)
    y = cconv(y, room('shop'), .20, 1)
    put('escalator_loop', y, 'ambience', -33, loop=True, br=48, file_lufs=-20)


@sound
def camera_shutter():
    r = rng('camera')
    n = secs(.26)
    y = np.zeros(n)

    def clack(g, k):
        m = secs(.05)
        return g * (norm(modal(m, k * np.array([880, 1620, 2750, 4200, 6100]), [.014, .011, .009, .006, .005], r.uniform(.5, 1, 5))) + .7 * D.click(m, r, 2000, 10000, .005) + .3 * thump(m, 300, 180, .012))
    place(y, clack(.8, 1.0), 0)
    place(y, clack(.35, 1.4), secs(.021))
    place(y, clack(1.0, .9), secs(.082))
    place(y, clack(.4, 1.25), secs(.101))
    m = secs(.12)
    place(y, .05 * saw(np.linspace(520, 760, m)) * np.sin(np.linspace(0, np.pi, m)) + .04 * bp(white(m, r), 2000, 8000, 1) * np.sin(np.linspace(0, np.pi, m)), secs(.115))
    put('camera_shutter', wet(np.tanh(3.0 * norm(y)), 'small', .05, .1), 'ui', -27, br=64)


def coin(f, t60, v, r):
    n = secs(t60 * 1.2)
    k = np.array([1, 1.62, 2.24, 2.9, 3.4])
    return v * (modal(n, f * k * (1 + r.normal(0, .01, 5)), t60 * np.array([1, .8, .6, .4, .3]), np.array([1, .8, .6, .35, .2]) * r.uniform(.6, 1.2, 5)) + .3 * D.click(n, r, 3000, 14000, .003))


@sound
def coins():
    r = rng('coins')
    n = secs(.95)
    y = np.zeros(n)
    for c in range(6):
        t, g, f = r.uniform(0, .16), r.uniform(.6, 1), r.uniform(3300, 5200)
        gap = r.uniform(.09, .15)
        for _ in range(6):
            place(y, coin(f, r.uniform(.12, .28), g, r), secs(t))
            t += gap
            gap *= .66
            g *= .62
    put('coins', wet(norm(y), 'small', .06, .1), 'shop', -27, br=64)


@sound
def cash_register():
    r = rng('till')
    n = secs(1.35)
    y = np.zeros(n)
    for t, g, k in ((0, .5, 1.1), (.055, .6, .95), (.115, .75, .85)):
        place(y, g * (norm(metal(secs(.07), r, 500 * k, 4200, 14, .008, .03)) + .4 * D.click(secs(.07), r, 1500, 8000, .006)), secs(t))
    place(y, small_bell(2349, .95, r, secs(1.0), .80), secs(.175))
    place(y, small_bell(2960, .75, r, secs(.8), .45), secs(.180))
    m = secs(.30)
    place(y, .085 * shaped(m, r, [(200, -4), (600, 0), (2000, -5), (6000, -14)]) * seg([(0, 0), (.05, 1), (.24, .8), (.3, 0)], m), secs(.21))
    place(y, thump(secs(.2), 165, 90, .08) * .7 + .4 * norm(metal(secs(.2), r, 300, 2600, 18, .02, .09)), secs(.50))
    for k in range(5):
        place(y, coin(r.uniform(3600, 5200), .10, .16 * .8 ** k, r), secs(.52 + .035 * k + r.uniform(0, .02)))
    put('cash_register', wet(y, 'small', .08, .15), 'shop', -25, br=64)


@sound
def coffee_machine():
    """knock out the old puck, pump, then the milk steamer"""
    r = rng('coffee')
    n = secs(4.4)
    t = tt(n)
    y = np.zeros(n)
    for a, g in ((0.03, 1.3), (.24, 1.5)):
        place(y, g * (thump(secs(.18), 210, 120, .06) * .6 + norm(modal(secs(.18), np.array([340, 610, 1150, 1900, 3100]), [.05, .045, .03, .02, .015], [1, .8, .6, .4, .3])) * .6), secs(a))
    pe = seg([(0, 0), (.55, 0), (.62, 1), (1.75, .9), (1.85, 0), (4.4, 0)], n)
    f = 100 * (1 + .01 * np.sin(TAU * 2.2 * t))
    pump = saw(f) * .5 + dsp.pulse(f, pw=.2) * .6
    pump = reson(pump, 200, 2) + .6 * reson(pump, 700, 2) + .3 * reson(pump, 1700, 2.5)
    y += .22 * unit(pump) * pe + .03 * shaped(n, r, [(500, -6), (2000, 0), (6000, -8)]) * pe
    se = seg([(0, 0), (2.0, 0), (2.06, 1), (2.3, .75), (3.6, .85), (3.95, .35), (4.1, 0), (4.4, 0)], n)
    st = svf(white(n, r), np.interp(t, [0, 2.0, 2.4, 3.9, 4.4], [6500, 6500, 5200, 3400, 3000]), .9, 'bp')
    gur = np.clip(unit(lp(white(n, r), 32, 1)), -1.4, 2.4)
    y += .20 * unit(st) * se * (1 + .28 * gur) + .13 * unit(bp(white(n, r), 250, 900, 1)) * se * (1 + .6 * gur) * np.interp(t, [2.0, 2.5, 3.9], [.2, 1, 1])
    whine = np.sin(dsp.phase(np.interp(t, [2.0, 2.5, 3.9], [2700, 2350, 1500]) * (1 + .01 * lp(white(n, r), 12, 1) * 15)))
    y += .035 * whine * se
    place(y, D.click(secs(.05), r, 900, 5000, .010) * .3, secs(4.02))
    put('coffee_machine', wet(y, 'shop', .10, .3), 'shop', -28, br=64)


@sound
def vending_machine():
    r = rng('vending')
    n = secs(2.7)
    y = np.zeros(n)
    place(y, coin(3900, .10, .5, r), secs(.0))
    for t, g in ((.07, .5), (.12, .35), (.19, .3), (.27, .22)):
        place(y, coin(r.uniform(2600, 3600), .05, g, r), secs(t))
    place(y, chirp(.075, [(0, 1046), (1, 1046)], [(0, 0), (.1, 1), (.85, 1), (1, 0)], (1, .25, .12)) * .16, secs(.62))
    e = seg([(0, 0), (.85, 0), (.93, 1), (1.62, 1), (1.70, 0), (2.7, 0)], n)
    f = np.interp(tt(n), [.85, 1.0, 1.6, 1.7], [60, 132, 128, 70])
    y += e * (.16 * reson(saw(f), 420, 1.5) + .12 * reson(saw(f * 6.02), 1500, 3) + .05 * shaped(n, r, [(300, 0), (1500, -6), (6000, -20)]))
    for t, g, k in ((1.78, .7, 1.2), (1.95, 1.0, 1.0), (2.09, .5, 1.05), (2.17, .25, 1.1)):
        q = thump(secs(.25), 165 * k, 88, .09) * .7 + .55 * norm(modal(secs(.25), k * np.array([236, 455, 790, 1310, 2280, 3600]), [.09, .08, .06, .05, .04, .03], [1, .9, .7, .6, .4, .3]))
        place(y, q * g, secs(t))
    put('vending_machine', wet(y, 'shop', .10, .3), 'shop', -26, br=64)


@sound
def grill_loop():
    r = rng('grill')
    L = loop_len(4.2)
    dur = L / SR
    y = .55 * shaped(L, r, [(300, -20), (1000, -10), (3000, -2), (6500, 0), (12000, -5)]) * (1 + .18 * rlfo(L, r, 5) + .12 * rlfo(L, r, 30))
    c = 5200
    y += .85 * unit(grains(L, r.random(c) * dur, r.uniform(1800, 9500, c), r.uniform(.0012, .004, c), fx.pareto(r, c, 1.5, 9), r, ring=True))
    c = 70
    y += .5 * unit(grains(L, r.random(c) * dur, r.uniform(500, 2300, c), r.uniform(.004, .014, c), fx.pareto(r, c, 1.4, 6), r, ring=True))
    y += .14 * shaped(L, r, [(80, 0), (250, -3), (700, -14)])
    put('grill_loop', y, 'ambience', -31, loop=True, br=64, file_lufs=-20)


# ================================================================ phone and interface
def pluck(f, d, r, v=1.0, bright=1.0):
    """soft kalimba-like interface tone"""
    n = secs(d)
    y = modal(n, f * np.array([1, 2.0, 3.01, 5.42]), [d * .8, d * .45, d * .25, d * .09], np.array([1, .22 * bright, .12 * bright, .16 * bright]) * v)
    y *= np.minimum(1, tt(n) / .002)
    return y + .05 * v * bright * D.click(n, r, 1500, 6000, .004)


def ui(name, notes, level, br=64, bright=1.0, d=.45, rv=.10):
    r = rng('ui', name)
    n = secs(max(t for t, _, _ in notes) + d)
    y = np.zeros(n)
    for t, f, v in notes:
        place(y, pluck(f, d, r, v, bright), secs(t))
    put(name, fade(wet(norm(y), 'small', rv, .1), 0, .08), 'ui', level, br=br)


@sound
def ui_click():
    r = rng('uiclick')
    n = secs(.06)
    y = norm(modal(n, [1480, 2960, 4700], [.022, .014, .008], [1, .4, .3])) * .8 + .35 * D.click(n, r, 2500, 9000, .003)
    put('ui_click', y, 'ui', -31, br=64)


@sound
def ui_confirm():
    ui('ui_confirm', [(0, 659.3, .8), (.075, 987.8, 1.0)], -26)


@sound
def ui_back():
    ui('ui_back', [(0, 784.0, .8), (.075, 523.3, .9)], -27, bright=.7)


@sound
def ui_notify():
    ui('ui_notify', [(0, 880.0, .8), (.09, 932.3, .7), (.18, 1174.7, 1.0)], -25, d=.7, rv=.16)


@sound
def message_pop():
    n = secs(.16)
    r = rng('pop')
    y = chirp(.085, [(0, 420), (.5, 760), (1, 1180)], [(0, 0), (.08, 1), (.6, .8), (1, 0)], (1, .18, .05))
    z = np.zeros(n)
    place(z, y, 0)
    z += .12 * D.click(n, r, 1200, 5000, .005)
    put('message_pop', wet(z, 'small', .10, .1), 'ui', -26, br=64)


@sound
def phone_ring_loop():
    """original ringtone: kalimba and tiny drum in D hijaz, two calls then a breath"""
    r = rng('ringtone')
    st = .13
    L = loop_len(st * 24)
    y = np.zeros(L)
    D4 = 587.33
    sc = {'1': 1, 'b2': 2 ** (1 / 12), '3': 2 ** (4 / 12), '4': 2 ** (5 / 12), '5': 2 ** (7 / 12), 'b6': 2 ** (8 / 12)}
    seq = [(0, '5', 1), (1, 'b6', .7), (2, '5', .9), (3, '3', .8), (5, '4', .8), (6, '3', .9), (7, 'b2', .7), (8, '1', 1), (11, '3', .8), (12, '4', .9), (13, '5', 1), (15, '1', .9)]
    for s, d, v in seq:
        wrap(y, pluck(D4 * sc[d], .5, r, v, 1.4), secs(s * st))
    for s in (0, 3, 6, 8, 11, 14):
        wrap(y, D.darbuka('tek', .5, r, tone=1.5) * .22, secs(s * st))
    y = cyc(lambda s: hp(np.tanh(s * 1.2), 380, 2), y)
    y = cconv(y, room('small'), .10, 1)
    put('phone_ring_loop', y, 'ui', -25, loop=True, br=64, file_lufs=-17)


@sound
def phone_vibrate():
    r = rng('vibrate')
    n = secs(1.15)
    t = tt(n)
    e = seg([(0, 0), (.04, 1), (.38, 1), (.45, 0), (.62, 0), (.66, 1), (1.02, 1), (1.12, 0)], n)
    f = 168 * (.75 + .25 * np.minimum(1, e * 1.1))
    ph = dsp.phase(f)
    y = np.sin(ph) + .5 * np.sin(2 * ph + .3) + .35 * np.sin(3 * ph) + .2 * np.sin(5 * ph)
    rat = np.maximum(0, np.sin(ph)) ** 6 * bp(white(n, r), 700, 4500, 1) * 1.6       # rattling on a table
    y = (np.tanh(1.2 * y) + rat) * e
    y = reson(y, 330, 1.2) * .8 + .5 * y
    put('phone_vibrate', y, 'ui', -30, br=48)


@sound
def megaphone_squeal():
    r = rng('squeal')
    n = secs(1.15)
    t = tt(n)
    f = np.interp(t, [0, .10, .35, .75, 1.15], [1750, 2480, 2620, 2590, 2540]) * (1 + .003 * np.sin(TAU * 7 * t))
    a = seg([(0, 0), (.05, .15), (.30, 1), (.70, .9), (.86, 0), (1.15, 0)], n, 1.5)
    y = np.sin(dsp.phase(f)) * a + .35 * np.sin(dsp.phase(f * .463)) * a ** 2
    y = np.tanh(3.2 * y)
    y = bp(y, 500, 4200, 2) + .03 * bp(white(n, r), 600, 3800, 2) * seg([(0, 1), (.95, 1), (1.0, 0), (1.15, 0)], n)
    place(y, bp(D.click(secs(.06), r, 500, 4000, .02), 500, 4000, 1) * .8, 0)
    place(y, bp(D.click(secs(.05), r, 500, 4000, .02), 500, 4000, 1) * .6, secs(.97))
    put('megaphone_squeal', wet(y, 'street', .14, .4), 'crowd', -20, br=64, cap_m=-11)


@sound
def whistle_1():
    from crowd import pea_whistle
    r = rng('whistle1')
    put('whistle_1', wet(pea_whistle(.62, 3050, r, 44), 'street', .10, .35), 'crowd', -19, br=64)


@sound
def whistle_2():
    from crowd import pea_whistle
    r = rng('whistle2')
    y = np.concatenate([pea_whistle(.15, 3180, r, 48), np.zeros(secs(.07)), pea_whistle(.15, 3180, r, 48), np.zeros(secs(.07)), pea_whistle(.55, 3150, r, 47)])
    put('whistle_2', wet(y, 'street', .10, .35), 'crowd', -19, br=64)


@sound
def air_horn():
    r = rng('airhorn')
    n = secs(1.15)
    t = tt(n)
    f = 466 * np.interp(t, [0, .03, .95, 1.15], [.88, 1.0, .985, .80]) * (1 + .004 * lp(white(n, r), 30, 1) * 10)
    y = dsp.pulse(f, pw=.16) + .6 * dsp.pulse(f * 1.497, pw=.18) + .10 * white(n, r)
    y = .4 * y + 1.0 * reson(y, 1400, 1.6) + .8 * reson(y, 2700, 2) + .35 * reson(y, 4300, 2)
    e = seg([(0, 0), (.012, 1), (.95, .9), (1.06, .25), (1.15, 0)], n)
    y = sat(unit(y) * .5, 2.2, .1) * e
    put('air_horn', wet(y, 'street', .10, .35), 'crowd', -14.5, br=64, cap_m=-9.5)


# ================================================================ animals
def meow(key, d, f_pts, open_pts, level_pts, rough=.012, breath=.05, f1=(430, 1420), f2=(1700, 2900)):
    """source-filter cat: open_pts moves the mouth from 'm' to 'ia' to 'u'"""
    r = rng('meow', key)
    n = secs(d)
    u = np.linspace(0, 1, n)
    g = lambda p: np.interp(u, [q[0] for q in p], [q[1] for q in p])
    sm = lambda v: np.convolve(np.pad(v, 600, 'edge'), np.hanning(1201) / np.hanning(1201).sum(), 'valid')[:n]
    f = sm(g(f_pts)) * (1 + rough * lp(white(n, r), 70, 1) * 6) * (1 + .010 * np.sin(TAU * 6.5 * tt(n)))
    o = sm(g(open_pts))
    x = .6 * saw(f) + .5 * dsp.pulse(f, pw=.25) + breath * white(n, r) * 2
    F1 = f1[0] + (f1[1] - f1[0]) * o
    F2 = f2[0] + (f2[1] - f2[0]) * np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** .8
    y = 1.0 * svf(x, F1, 3.6, 'bp') + (.25 + 1.0 * o) * svf(x, F2, 5, 'bp') + (.10 + .7 * o) * svf(x, np.full(n, 4300.), 5, 'bp') + .05 * lp(x, 700, 2)
    y = hp(y, 420, 1)
    y = svf(y, 900 + 8500 * o ** 1.3, .7, 'lp')
    return fade(y * sm(g(level_pts)), .015, .05)


@sound
def cat_meow_1():
    y = meow(1, .78, [(0, 470), (.25, 690), (.55, 640), (1, 430)], [(0, 0), (.18, .35), (.38, 1), (.7, .75), (1, .05)], [(0, .1), (.15, .7), (.4, 1), (.75, .7), (1, 0)])
    put('cat_meow_1', wet(y, 'small', .06, .1), 'animal', -25, br=64)


@sound
def cat_meow_2():
    """short, asking"""
    y = meow(2, .42, [(0, 610), (.4, 830), (1, 900)], [(0, .1), (.3, .8), (.8, 1), (1, .5)], [(0, .2), (.3, 1), (.8, .8), (1, 0)], breath=.08)
    put('cat_meow_2', wet(y, 'small', .06, .1), 'animal', -26, br=64)


@sound
def cat_meow_3():
    """long complaint about closed restaurant doors"""
    y = meow(3, 1.15, [(0, 390), (.18, 560), (.4, 610), (.55, 540), (.7, 590), (1, 330)], [(0, 0), (.15, .5), (.35, 1), (.8, .7), (1, 0)],
             [(0, .1), (.12, .8), (.45, 1), (.8, .75), (1, 0)], rough=.022, breath=.07, f1=(400, 1250), f2=(1500, 2600))
    put('cat_meow_3', wet(y, 'small', .06, .1), 'animal', -25, br=64)


@sound
def cat_purr_loop():
    r = rng('purr')
    L = loop_len(3.3)
    N = 86                                        # about 26 pulses per second
    y = np.zeros(L)
    m = secs(.05)
    for i in range(N):
        ph = i / N * 2 % 1                        # two breaths per loop, in / out alternate
        inhale = ph < .46
        g = (.55 + .45 * np.sin(np.pi * (ph / .46 if inhale else (ph - .46) / .54)) ** .7) * (1.0 if inhale else .82)
        k = 1.0 if inhale else .86
        q = noise_hit(m, r, [(50, -2), (110, 0), (260, -3), (600, -9), (1600, -20), (5000, -36)], .035, .003) * .6
        q += modal(m, k * np.array([86, 172, 255, 410]), [.04, .035, .03, .02], [1, .7, .45, .25], r.uniform(0, 6, 4)) * .5
        wrap(y, q * g * r.uniform(.85, 1.1), (i + r.normal(0, .03)) / N * L)
    p = np.arange(L) / L
    y += .10 * unit(cyc(lambda s: bp(s, 900, 4000, 1), white(L, r))) * (.2 + .8 * np.maximum(0, np.sin(TAU * 2 * p))) * .5
    put('cat_purr_loop', y, 'animal', -35, loop=True, br=48, file_lufs=-21)


@sound
def pigeons():
    r = rng('pigeons')
    n = secs(2.3)
    y = np.zeros(n)
    for b in range(7):
        t = r.uniform(0, .28)
        per = r.uniform(.092, .108)
        far = r.uniform(.7, 1.3)
        g = r.uniform(.5, 1)
        k = 0
        while t < 2.0:
            m = secs(.085)
            fl = noise_hit(m, r, [(180, -4), (500, 0), (1400, -3), (3500, -8), (9000, -20)], .055, .010)
            fl += .8 * D.click(m, r, 700, 4200, .012) * (1 if k < 8 else .5)
            place(y, fl * g * np.exp(-t * 1.25 * far) * r.uniform(.75, 1.1), secs(t))
            if k % 2 == 0:
                w = chirp(.05, [(0, 1500 * far), (.5, 2050 * far), (1, 1750 * far)], None, (1, .2))
                place(y, w * .10 * g * np.exp(-t * 1.1), secs(t + .02))
            t += per * r.uniform(.95, 1.05)
            per *= 1.012
            k += 1
    c = 60
    y += .10 * norm(grains(n, r.exponential(.12, c), r.uniform(1500, 6000, c), r.uniform(.002, .006, c), 1, r))
    put('pigeons', wet(np.tanh(.8 * y), 'street', .16, .4), 'animal', -25, br=64)


def bark(key, d, f, k, level=1.0, rough=.05):
    r = rng('bark', key)
    n = secs(d)
    u = np.linspace(0, 1, n)
    fc = np.interp(u, [0, .16, .45, 1], [f * .72, f * 1.25, f, f * .58]) * (1 + rough * lp(white(n, r), 160, 1) * 5)
    x = saw(fc) + .5 * dsp.pulse(fc * .5, pw=.4) * .4 + .55 * white(n, r) * np.interp(u, [0, .1, 1], [1, .5, .35])
    o = np.interp(u, [0, .2, .6, 1], [.3, 1, .7, .1])
    y = svf(x, k * (430 + 420 * o), 2.6, 'bp') + .8 * svf(x, k * (1150 + 450 * o), 3, 'bp') + .5 * svf(x, k * 2650, 3.5, 'bp') + .2 * svf(x, k * 4100, 3, 'bp')
    e = np.interp(u, [0, .05, .3, .65, 1], [0, 1, .85, .3, 0])
    y = np.tanh(2.2 * y / np.abs(y).max()) * e
    y[:secs(.1)] += .25 * thump(secs(.1), f * .6, f * .35, .06)[:len(y[:secs(.1)])]
    return y * level


@sound
def dog_bark_1():
    """medium street dog, two barks"""
    y = np.zeros(secs(.72))
    place(y, bark('a', .20, 330, 1.0), 0)
    place(y, bark('b', .23, 352, 1.0, .9), secs(.36))
    put('dog_bark_1', wet(y, 'street', .12, .35), 'animal', -20, br=64)


@sound
def dog_bark_2():
    """small loud apartment dog"""
    y = np.zeros(secs(.86))
    for t, f, g in ((0, 610, .9), (.21, 640, 1), (.44, 590, .8), (.62, 655, .95)):
        place(y, bark(('s', t), .13, f, 1.42, g), secs(t))
    put('dog_bark_2', wet(y, 'street', .10, .35), 'animal', -21, br=64)


# ================================================================ interiors and heights
def clink(r, f=None):
    f = f or r.uniform(2100, 4300)
    n = secs(.35)
    return modal(n, f * np.array([1, 1.71, 2.63, 3.9]) * (1 + r.normal(0, .01, 4)), [.18, .12, .08, .04], r.uniform(.4, 1, 4)) + .3 * D.click(n, r, 2500, 9000, .004)


@sound
def amb_mall():
    from crowd import murmur_ring
    r = rng('mall')
    L = loop_len(16.0)
    ir = room('mall', 2)
    far = np.zeros((2, L))
    for i in range(4):
        far += pan(unit(murmur_ring(f'mall{i}', L, 22)), -1 + 2 * i / 3) * .24
    k = 0
    for t in np.sort(r.random(34)) * 16:           # hard shoes crossing the hall
        for j in range(r.integers(1, 6)):
            s = step('tile', r)[:secs(.2)]
            wrap(far, haas(hp(s, 300, 1) * r.uniform(.6, 1.7), np.clip(r.normal(0, .5) + .1 * j, -1, 1)), secs(t + j * .53 + r.normal(0, .012)))
            k += 1
    for t, f in ((5.0, 783.99), (5.42, 659.26), (5.84, 987.77)):   # original three-note announcement chime
        q = modal(secs(1.6), f * np.array([1, 2, 3.01]), [1.3, .6, .3], [1, .18, .08])
        wrap(far, pan(lp(q, 2600, 1) * .50, .1), secs(t))
    for t in r.random(5) * 16:
        wrap(far, haas(clink(r) * .30, r.uniform(-1, 1)), secs(t))
    p = np.arange(L) / L
    hum = sum(g * np.sin(TAU * round(f * L / SR) * p + .3 * rlfo(L, r, 1)) for f, g in ((50, .6), (100, 1), (200, .4), (238, .2)))
    y = .35 * far + 1.0 * cconv(far, ir) + to2(.035 * unit(hum)) + .16 * shaped(L, r, [(40, 0), (120, -2), (300, -8), (900, -16), (3000, -28)], 2)
    put('amb_mall', y, 'ambience', -32, loop=True, br=80, file_lufs=-21)


def to2(x):
    return np.stack([x, x])


@sound
def amb_cafe():
    from crowd import murmur_ring, gibberish
    import voice as vc
    r = rng('cafe')
    L = loop_len(14.0)
    near = np.zeros((2, L))
    for i in range(3):
        near += pan(unit(murmur_ring(f'cafe{i}', L, 9)), (-.8, 0, .8)[i]) * .20
    for i in range(6):
        x = vc.say(gibberish(r, r.integers(4, 9)), 'he', (vc.MEN if i % 2 else vc.WOMEN)[r.integers(10)], r.integers(160, 200), r.integers(35, 70))
        x = vc.up2(vc.natural(x, r, r.uniform(.95, 1.25), 1.0, 1.2))
        wrap(near, haas(lp(x / np.std(x), 1900, 2) * r.uniform(.14, .26), r.uniform(-.9, .9)), r.integers(0, L))
    for _ in range(26):
        wrap(near, haas(clink(r) * r.uniform(.25, 1.1), r.uniform(-1, 1)), r.integers(0, L))
    for t in (2.2, 2.42, 2.61, 9.7, 9.95):           # stirring
        wrap(near, haas(clink(r, 3300) * .55, .6), secs(t))
    m = secs(1.6)
    grind = reson(saw(np.interp(tt(m), [0, .15, 1.4, 1.6], [90, 205, 198, 120])) + white(m, r), 1100, 1.2)
    wrap(near, haas(unit(grind) * seg([(0, 0), (.1, 1), (1.4, .9), (1.6, 0)], m) * .10, -.7), secs(6.3))
    m = secs(.5)
    wrap(near, haas(unit(bp(white(m, r), 300, 1400, 1)) * np.sin(np.linspace(0, np.pi, m)) * .12, -.3), secs(11.6))   # chair
    y = .8 * near + .55 * cconv(near, room('shop', 2)) + .06 * shaped(L, r, [(50, 0), (120, -1), (400, -9), (1500, -20), (5000, -30)], 2)
    put('amb_cafe', y, 'ambience', -32, loop=True, br=80, file_lufs=-21)


@sound
def amb_theatre():
    """empty hall: ventilation, building hum, a seat creaks, a far door"""
    r = rng('theatre')
    L = loop_len(12.0)
    y = shaped(L, r, [(25, -6), (45, 0), (90, -3), (180, -9), (400, -17), (1000, -26), (3000, -36), (8000, -46)], 2)
    y *= 1 + .06 * rlfo(L, r, .5)
    p = np.arange(L) / L
    y += to2(.05 * sum(g * np.sin(TAU * round(f * L / SR) * p) for f, g in ((50, 1), (100, .8), (150, .3), (300, .12))))
    ev = np.zeros((2, L))
    m = secs(.5)
    f = np.interp(tt(m), [0, .3, .5], [38, 60, 45])
    cr = reson(dsp.pulse(f, pw=.06), 640, 6) + reson(dsp.pulse(f, pw=.06), 1180, 6)
    wrap(ev, haas(unit(cr) * np.sin(np.linspace(0, np.pi, m)) ** 2 * .10, .5), secs(3.4))
    wrap(ev, haas(thump(secs(.4), 110, 60, .16) * .5 + .1 * norm(metal(secs(.4), r, 200, 1500, 12, .02, .1)), -.7), secs(8.1))
    for t in (9.9, 10.12):
        wrap(ev, haas(step('tile', r)[:secs(.2)] * .12, -.4), secs(t))
    y += .25 * ev + 1.1 * cconv(ev, room('hall', 2))
    put('amb_theatre', y, 'ambience', -43, loop=True, br=64, file_lufs=-26)


@sound
def amb_wind_high():
    r = rng('wind')
    L = loop_len(14.0)
    out = np.zeros((2, L))
    gust = np.clip(1 + .26 * rlfo(L, r, .55) + .12 * rlfo(L, r, 2.5), .45, 2.0)
    for c in (0, 1):
        g = gust * (1 + .14 * rlfo(L, r, 1.2))
        a = shaped(L, r, [(20, -4), (50, 0), (120, -3), (300, -9), (800, -17), (2000, -26), (6000, -38)])
        b = cyc(lambda s: svf(s, np.tile(260 + 300 * gust, len(s) // L), .9, 'bp'), white(L, r))
        out[c] += .55 * a * g + .42 * unit(b) * g ** 1.4
    for f0, q, k, pn in ((410, 26, .10, -.4), (655, 34, .065, .5), (980, 40, .03, .1)):          # railings and cables singing
        w = cyc(lambda s: svf(s, np.tile(f0 * (.86 + .16 * gust), len(s) // L), q, 'bp'), white(L, r))
        out += pan(unit(w) * np.clip(gust - .75, 0, 2) ** 1.5 * k * 2.4, pn)
    c = 26
    st = r.random(c) * 14
    fl = np.zeros(L)                                 # a loose banner
    for t in st:
        wrap(fl, noise_hit(secs(.12), r, [(120, -3), (400, 0), (1200, -6), (4000, -18)], .06, .006) * r.uniform(.2, 1), secs(t))
    out += pan(fl * .10 * gust, .6)
    put('amb_wind_high', out, 'ambience', -28, loop=True, br=80, file_lufs=-20)


if __name__ == '__main__':
    for w in sys.argv[1:] or list(SOUNDS):
        SOUNDS[w]()
    write_index()
