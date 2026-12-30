"""Stage 5, the fighting system, part 2: fists, sticks, bottles, pans and chairs, things that fall, HUD, alarms, police radio.

    python sfx_melee.py [names]
"""
import sys

import numpy as np

import crowd
import drums as D
import dsp
import fx
import sfx_drive
import voice as vc
from bank import loop_len, write_index
from dsp import SR, TAU, bp, cconv, cyc, dec, fade, hp, lp, modal, norm, place, reson, rlfo, rng, sat, secs, seg, shaped, svf, tt, unit, white, wrap
from fx import grains, metal, noise_hit, pareto, thump
from sfx_guns import P, R, air, blow, clack, ground, registry
from sfx_world import cloth, pluck

MAKE, SOUNDS, sound = registry()


def layers(d, *parts, end=.35):
    """(seconds, signal, gain) on one short timeline"""
    y = np.zeros(secs(d))
    for t, z, g in parts:
        place(y, z, secs(t), g)
    return fade(y, 0, d * end)


# ================================================================ bodies
P['punch_heavy'] = dict(d=.42, click=.41, c_lo=825, c_hi=8670, c_t=.0095, th=1.1, f0=310, f1=62, tt=.09, sw=.0145, ns=.926, fc=933, lo=1.48, hi=2.2, nt=.1, nx=.631,
                        att=.000599, db=.555, db_n=55, db_s=.0241, db_lo=479, db_hi=5130, db_t=.00795, e=.547, e_t=.0198, drive=2.73)
P['kick'] = dict(d=.46, click=.479, c_lo=552, c_hi=4440, c_t=.026, th=1.11, f0=192, f1=58, tt=.1, sw=.00692, ns=1.6, fc=648, lo=.975, hi=3.4, nt=.13, nx=.91, att=.000457,
                 db=.0769, db_n=19, db_s=.00769, db_lo=370, db_hi=2220, db_t=.0032, e=.547, e_t=.0119, drive=2.31)
P['block'] = dict(d=.27, click=.737, c_lo=1190, c_hi=6670, c_t=.00544, th=.453, f0=283, f1=139, tt=.07, sw=.00329, ns=.712, fc=1690, lo=4.43, hi=2.37, nt=.05, nx=.768,
                  att=.00102, e=.803, e_t=.0149, drive=1.86)
P['body_slam'] = dict(d=.4, click=.128, c_lo=546, c_hi=8100, c_t=.00515, th=1.48, f0=111, f1=41.4, tt=.17, sw=.0532, ns=.7, fc=513, lo=2.4, hi=3.33, nt=.155, nx=.755,
                      att=.000577, db=.378, db_n=75, db_s=.13, db_lo=690, db_hi=6750, db_t=.00755, e=.146, e_t=.0174, drive=2.57)


@sound('punch_heavy', 'impact', -17, 2, br=64)
def punch_heavy(i):
    """a fist with the whole shoulder behind it"""
    r = R('punch_heavy', i)
    n = secs(.42)
    y = blow(P['punch_heavy'], r, (1, .86)[i - 1])
    return fade(y + .05 * cloth(n, r, seg([(0, .3), (.03, 1), (.16, .3), (.42, 0)], n)), 0, .15)


@sound('kick', 'impact', -18, 2, br=64)
def kick(i):
    """shoe into ribs: lower and longer than a fist"""
    r = R('kick', i)
    n = secs(.46)
    y = blow(P['kick'], r, (1, .88)[i - 1])
    return fade(y + .06 * cloth(n, r, seg([(0, .4), (.04, 1), (.2, .3), (.46, 0)], n)), 0, .16)


@sound('block', 'impact', -21, 2, br=64)
def block(i):
    """forearm against forearm"""
    r = R('block', i)
    n = secs(.27)
    y = blow(P['block'], r, (1, .88)[i - 1])
    return fade(y + .07 * cloth(n, r, seg([(0, .5), (.03, 1), (.14, .3), (.27, 0)], n)), 0, .1)


@sound('body_slam', 'impact', -17, 2, br=64)
def body_slam(i):
    """thrown on the pavement: back, elbow, heels, grit under the jacket"""
    r = R('body_slam', i)
    q = ((0, 1, 1), (.052, .42, 1.3), (.118, .55, .92), (.205, .30, 1.35)) if i == 1 else ((0, 1, .92), (.036, .35, 1.4), (.150, .48, 1.05), (.262, .24, 1.45), (.31, .16, 1.6))
    y = layers(.80, *[(t, blow(P['body_slam'], r, k), g) for t, g, k in q])
    n = len(y)
    c = r.gamma(1.6, .09, 70)
    y += .055 * cloth(n, r, seg([(0, .6), (.05, 1), (.3, .5), (.55, .12), (.8, 0)], n))
    y += .09 * norm(grains(n, c, r.uniform(1500, 7000, 70), r.uniform(.002, .006, 70), pareto(r, 70), r))
    return fade(y, 0, .25)


@sound('cloth_grab', 'impact', -29, 2, br=64)
def cloth_grab(i):
    """a fist closes on a jacket and pulls"""
    r = R('cloth_grab', i)
    d = (.34, .44)[i - 1]
    n = secs(d)
    t = tt(n)
    e = seg([(0, 0), (.012, 1), (.06, .35), (.11, .25), ((.17, .22)[i - 1], .85), (d * .75, .25), (d, 0)], n)
    x = shaped(n, r, [(150, -16), (500, -5), (1300, 0), (3200, -1), (6500, -5), (12000, -14)])
    y = x * e * (1 + .7 * np.clip(unit(lp(white(n, r), 55, 1)), -1.3, 2.5))
    m = 90                                         # threads and folds
    q = np.sort(r.random(m) * d * .85)
    y += .55 * grains(n, q, 900 * 7 ** r.random(m), r.uniform(.0015, .005, m), pareto(r, m, 1.7, 5) * np.interp(q, t, e), r)
    y += .8 * noise_hit(n, r, [(200, -4), (600, 0), (2000, -6), (6000, -16)], .035, .002)
    return fade(y, .001, .08)


@sound('whoosh_heavy', 'impact', -24, 2, br=64)
def whoosh_heavy(i):
    """a bat or a chair cuts the air: slow, deep, with the flutter of a thick object"""
    r = R('whoosh_heavy', i)
    d, f0, f1, tp, fl = ((.46, 170, 760, .56, 46), (.60, 130, 560, .54, 33))[i - 1]
    n = secs(d)
    u = np.linspace(0, 1, n)
    sp = np.where(u < tp, (u / tp) ** 1.6, ((1 - u) / (1 - tp)) ** 1.35)      # speed of the tip
    f = f0 + (f1 - f0) * sp
    y = sum(g * unit(svf(white(n, r), f * k, q, 'bp')) for k, g, q in ((1, 1.0, 1.7), (2.2, .55, 1.6), (4.6, .26, 1.4), (.5, .5, 1.2)))
    y *= sp ** 1.8 * (1 + .30 * np.sin(TAU * np.cumsum(fl * (.6 + .6 * sp)) / SR))
    return fade(y, .01, .05)


# ================================================================ things that hit
GLASS = np.array([1.0, 1.31, 1.92, 2.61, 3.44, 4.32])


def bottle_body(n, r, f, t60, cav=185):
    """an empty bottle that is struck: wall modes in slightly split pairs, and the air inside"""
    q = f * GLASS * r.uniform(.985, 1.015, 6)
    a = np.array([1, .8, .7, .5, .35, .25]) * r.uniform(.6, 1.2, 6)
    t = t60 * (q / f) ** -.7
    y = norm(modal(n, q, t, a, r.uniform(0, TAU, 6)) + .6 * modal(n, q * 1.006, t, a, r.uniform(0, TAU, 6)))
    return y + .35 * thump(n, cav * 1.25, cav, .06, .008) + .35 * D.click(n, r, 2200, 13000, .004)


@sound('bottle_break', 'impact', -18, 3, br=64)
def bottle_break(i):
    """thick glass bursts on something hard; 2 was full, 3 is a small bottle"""
    r = R('bottle_break', i)
    d = (.85, 1.05, .75)[i - 1]
    n = secs(d)
    k = (1, .88, 1.3)[i - 1]
    y = 1.0 * D.click(n, r, 1200, 14000, .010) + .75 * noise_hit(n, r, [(400, -9), (1500, -2), (4000, 0), (9000, -1), (15000, -6)], .075, .0003)
    y += .6 * norm(modal(n, k * r.uniform(850, 3600, 12), r.uniform(.02, .07, 12), r.uniform(.4, 1, 12))) + .45 * thump(n, 320 * k, 150 * k, .05, .010)
    for t0, sc, m, g in ((.0, .030, 90, 1.0), (.09, .11, 90, .55)):
        q = t0 + r.gamma(1.3, sc, m)
        q = q[q < d - .06]
        y += g * norm(fx.shards(n, r, q, pareto(r, len(q), 1.4, 9) * np.exp(-(q - t0) / (sc * 3)), 1900 * k, 10500, 5, (.02, .16)))
    if i == 2:                                     # and the beer
        e = seg([(0, 0), (.03, 1), (.12, .7), (.35, .25), (.7, .06), (1.05, 0)], n)
        y += .16 * shaped(n, r, [(250, -10), (700, -3), (2000, 0), (5000, -3), (11000, -10)]) * e * (1 + .5 * np.clip(rlfo(n, r, 40), -1.5, 2.5))
        c = .03 + r.gamma(1.8, .12, 60)
        y += .22 * norm(grains(n, c, r.uniform(500, 2300, 60), r.uniform(.006, .02, 60), pareto(r, 60, 1.6, 5), r))
    y = dsp.compress(norm(air(y, 'bottle', g=.25, tail=.06)[:n]), -18, 2.2, .002, .10)
    return fade(sat(norm(y) * 1.35, 1.9), 0, .2)


@sound('bottle_clonk', 'impact', -21, 2, br=64)
def bottle_clonk(i):
    """the bottle hits and stays whole"""
    r = R('bottle_clonk', i)
    n = secs(.45)
    y = bottle_body(n, r, (1120, 1480)[i - 1], (.17, .13)[i - 1], (205, 260)[i - 1])
    y += .55 * thump(n, 230, 105, .05, .008, 1.6) + .30 * noise_hit(n, r, [(300, -3), (900, 0), (3000, -6), (9000, -16)], .025, .0004)
    return fade(sat(air(y, 'hands', g=.18, tail=.04)[:n] * 1.2, 1.8), 0, .15)


P['bat_hit'] = dict(d=.4, click=.654, c_lo=1220, c_hi=12200, c_t=.00506, th=.741, f0=324, f1=74, tt=.06, sw=.00603, ns=.905, fc=1220, lo=6.79, hi=4.9, nt=.0618, nx=.449,
                    att=.000207, md=1.3, m_lo=567, m_hi=3010, m_n=11, mt=.115, mx=1.37, m_tilt=-0.522, e=.101, e_t=.0169, drive=3.78)
P['pipe_thud'] = dict(d=.30, click=.8, c_lo=1200, c_hi=11000, c_t=.005, th=.9, f0=220, f1=88, tt=.06, sw=.009, ns=.7, fc=800, lo=3, hi=3.6, nt=.03, nx=.4, att=.0003,
                      e=.2, e_t=.011, drive=2.6)
P['plastic_hit'] = dict(d=.48, click=.269, c_lo=1180, c_hi=9660, c_t=.00911, th=.558, f0=193, f1=91.5, tt=.103, sw=.00444, ns=.48, fc=916, lo=2.87, hi=4.87, nt=.069,
                        nx=.828, att=.000278, md=1.16, m_lo=183, m_hi=2220, m_n=13, mt=.111, mx=.531, m_tilt=.569, e=.268, e_t=.0119, drive=2.97)
P['cardboard'] = dict(d=.50, click=.35, c_lo=600, c_hi=6000, c_t=.008, th=.7, f0=210, f1=105, tt=.07, sw=.010, ns=.8, fc=600, lo=4, hi=4, nt=.045, nx=.3, att=.001,
                      md=.6, m_lo=120, m_hi=900, m_n=12, mt=.07, mx=.4, m_tilt=-.2, db=.9, db_n=120, db_s=.05, db_lo=600, db_hi=5200, db_t=.003, drive=2.0)


@sound('bat_hit', 'impact', -17, 2, br=64)
def bat_hit(i):
    """a wooden bat on a body: tock and thud"""
    return blow(P['bat_hit'], R('bat_hit', i), (1, .86)[i - 1])


def bar(n, r, f, t60, m=5, soft=.35):
    """a free steel tube: the partials of a bar in split pairs"""
    k = np.array([1, 2.756, 5.404, 8.933, 13.34, 18.6][:m])
    a = k ** -soft * r.uniform(.7, 1.2, m)
    t = t60 * k ** -.45
    return norm(modal(n, f * k, t, a, r.uniform(0, TAU, m)) + .7 * modal(n, f * k * 1.0035, t * .9, a, r.uniform(0, TAU, m)))


@sound('pipe_hit', 'impact', -17, 2, br=64)
def pipe_hit(i):
    """a steel pipe held in the hand meets a body, or a car"""
    r = R('pipe_hit', i)
    n = secs((.60, .75)[i - 1])
    y = np.zeros(n)
    place(y, blow(P['pipe_thud'], r, (1, .9)[i - 1]), 0, .9)
    ring = bar(n, r, (520, 610)[i - 1], (.42, .60)[i - 1]) * (1 + .25 * np.sin(TAU * (23, 19)[i - 1] * tt(n)))
    y += (.55, .75)[i - 1] * ring + .25 * norm(metal(n, r, 1200, 8500, 26, .03, .10, 0))
    return fade(sat(air(y, 'hands', g=.2, tail=.05)[:n] * 1.2, 2.0), 0, .22)


@sound('plastic_hit', 'impact', -20, 2, br=64)
def plastic_hit(i):
    """a garden chair"""
    r = R('plastic_hit', i)
    k = (1, 1.2)[i - 1]
    y = blow(P['plastic_hit'], r, k)
    for t, g in ((.052, .32), (.088, .22), (.13, .12)):       # the legs flap
        place(y, blow({**P['plastic_hit'], 'd': .2, 'th': .2, 'e': 0}, r, k * r.uniform(1.2, 1.7)), secs(t * r.uniform(.9, 1.1)), g)
    return fade(y, 0, .16)


@sound('pan_hit', 'impact', -17, 1, br=64)
def pan_hit(i):
    """a frying pan finds a head: bonggg, with the wobble of thin iron"""
    r = R('pan_hit', i)
    n = secs(1.15)
    t = tt(n)
    f = np.array([412, 655, 987, 1395, 1660, 2310, 2745, 3620, 4900])
    a = np.array([1, .35, .9, .4, .75, .4, .45, .3, .2])
    tt60 = np.array([.95, .6, .85, .45, .6, .35, .35, .22, .15])
    b = 1 + .020 * np.exp(-t / .05) + .004 * np.sin(TAU * 5.5 * t) * np.exp(-t / .5)       # hit hard, thin metal goes sharp and settles
    y = np.zeros(n)
    for fk, ak, tk in zip(f, a, tt60):
        for s, g in ((1, 1), (1.0065, .75)):
            y += ak * g * np.sin(dsp.phase(fk * s * b) + r.uniform(0, TAU)) * dec(n, tk)
    y = norm(y) * (1 - np.exp(-t / .0004))
    y += .9 * D.click(n, r, 1500, 12000, .005) + .30 * norm(metal(n, r, 1500, 9000, 30, .02, .09, 0))
    place(y, blow(P['pipe_thud'], r, .95), 0, .55)
    return fade(sat(air(y, 'hands', g=.2, tail=.05)[:n] * 1.15, 1.9), 0, .4)


@sound('wood_break', 'impact', -19, 1, br=64)
def wood_break(i):
    """a chair leg or a sign stick snaps, long fibres tear"""
    r = R('wood_break', i)
    n = secs(.80)
    y = 1.0 * D.click(n, r, 900, 12000, .010) + .75 * noise_hit(n, r, [(300, -6), (900, 0), (2600, 0), (7000, -4), (14000, -12)], .05, .0002)
    y += .55 * norm(modal(n, r.uniform(260, 2400, 14), r.uniform(.015, .05, 14), r.uniform(.4, 1, 14))) + .4 * thump(n, 240, 110, .06, .01)
    for t0, g in ((.034, .75), (.062, .5), (.115, .42), (.17, .25)):          # secondary cracks
        z = 1.0 * D.click(secs(.1), r, 1100, 12000, .007) + .6 * noise_hit(secs(.1), r, [(500, -5), (1600, 0), (5000, -2), (12000, -10)], .025, .0002)
        z += .4 * norm(modal(secs(.1), r.uniform(500, 3400, 8), r.uniform(.008, .025, 8), r.uniform(.4, 1, 8)))
        place(y, z, secs(t0 * r.uniform(.9, 1.1)), g)
    m = 210
    q = np.concatenate([r.gamma(1.4, .055, 150), .12 + r.gamma(1.8, .10, 60)])
    y += .60 * norm(grains(n, q, 800 * 9 ** r.random(m), r.uniform(.0015, .007, m), pareto(r, m, 1.35, 8) * np.exp(-q / .20), r))
    return fade(sat(air(y, 'wood', g=.22, tail=.05)[:n] * 1.3, 2.0), 0, .25)


# ================================================================ things that fall
def bounces(r, first, k, n_max=9, stop=.02):
    t, out, g, gap = 0.0, [], 1.0, first
    while g > stop and len(out) < n_max:
        out.append((t, g))
        t += gap * r.uniform(.92, 1.08)
        gap *= k * r.uniform(.92, 1.08)
        g *= k * r.uniform(.75, .95)
    return out


@sound('metal_drop', 'impact', -22, 2, br=64)
def metal_drop(i):
    """a pipe or a bat of aluminium falls on the pavement and rolls to rest"""
    r = R('metal_drop', i)
    d = (1.15, 1.35)[i - 1]
    n = secs(d)
    f = (690, 470)[i - 1]
    y = np.zeros(n)
    for t, g in bounces(r, (.21, .27)[i - 1], .66, 12, .03):
        m = min(secs(.7), n - secs(t))
        if m < 200:
            break
        z = bar(m, r, f, .55, 6, .10) * (1 if r.random() < .5 else .7) + .55 * norm(metal(m, r, 1500, 9500, 28, .03, .16, 0)) + .8 * D.click(m, r, 1800, 13000, .004)
        place(y, z + .25 * thump(m, 260, 130, .03, .006), secs(t), g)
    q = np.sort(r.uniform(d * .42, d * .85, 14))       # rolling rattle
    y += .10 * norm(grains(n, q, f * r.choice([2.756, 5.404, 8.93], 14) * r.uniform(.99, 1.01, 14), .08, np.exp(-(q - d * .42) / .22), r))
    return fade(sat(air(y, 'drop', g=.22, tail=.06)[:n] * 1.15, 1.8), 0, .35)


@sound('plastic_drop', 'impact', -25, 2, br=64)
def plastic_drop(i):
    """chair or beer crate tumbles"""
    r = R('plastic_drop', i)
    d = (.70, .85)[i - 1]
    y = np.zeros(secs(d))
    k = (1.0, .8)[i - 1]
    for t, g in bounces(r, (.12, .16)[i - 1], .72, 7, .05):
        place(y, blow({**P['plastic_hit'], 'd': .3, 'th': .4}, r, k * r.uniform(.85, 1.35)), secs(t), g)
    return fade(y, 0, d * .3)


@sound('glass_roll', 'impact', -27, 1, br=64)
def glass_roll(i):
    """an empty bottle rolls over the slabs and bumps to a stop"""
    r = R('glass_roll', i)
    d = 1.75
    n = secs(d)
    t = tt(n)
    turn = np.cumsum(np.interp(t, [0, d], [5.6, 2.2])) / SR              # rotations, slowing down
    v = np.interp(t, [0, .1, d * .8, d], [.2, 1, .45, 0])
    exc = shaped(n, r, [(150, -6), (500, 0), (1500, -3), (5000, -8), (12000, -18)]) * v * (.45 + .55 * np.clip(np.sin(TAU * turn), 0, 1) ** 1.5) * (1 + .6 * np.clip(rlfo(n, r, 60), -1.4, 2.4))
    m = 46
    q = np.sort(r.uniform(.02, d * .88, m))
    y = np.zeros(n)
    tick = grains(n, q, 1200 * 5 ** r.random(m), r.uniform(.001, .003, m), pareto(r, m, 1.6, 5) * np.interp(q, t, v), r)
    e = .45 * exc + 1.2 * tick
    for f, a, tk in ((1270, 1.0, .10), (1283, .8, .10), (2010, .7, .08), (3340, .55, .06), (4460, .4, .05), (212, .6, .05)):
        y += a * dsp.reson_bank(e, np.array([f]), np.array([tk]), np.array([1.0])) * (.55 + .45 * np.cos(TAU * turn * 2 + f))
    y = norm(y) + .10 * unit(exc)
    place(y, bottle_body(secs(.3), r, 1270, .12, 212), secs(d * .86), .55)
    return fade(air(y, 'drop', g=.2, tail=.05)[:n], .004, .2)


@sound('cardboard', 'impact', -25, 1, br=64)
def cardboard(i):
    """a box takes the blow: hollow flop and crumpling"""
    r = R('cardboard', i)
    d = .60
    n = secs(d)
    y = np.zeros(n)
    place(y, blow(P['cardboard'], r), 0, 1.0)
    e = seg([(0, 0), (.02, 1), (.10, .8), (.22, .35), (.30, .55), (.42, .15), (d, 0)], n)
    x = shaped(n, r, [(250, -12), (700, -3), (1600, 0), (4000, -2), (8000, -8), (14000, -18)])
    y += .16 * x * e * np.clip(1 + 1.3 * unit(lp(white(n, r), 90, 1)), 0, 4)
    m = 130
    q = np.sort(r.random(m) * d * .85)
    y += .30 * norm(grains(n, q, 700 * 8 ** r.random(m), r.uniform(.0015, .005, m), pareto(r, m, 1.5, 7) * np.interp(q, tt(n), e), r))
    return fade(y, 0, .2)


# ================================================================ HUD
@sound('heartbeat_loop', 'ui', -22, loop=True, br=64, file_lufs=-15)
def heartbeat_loop():
    """low health, 104 beats a minute; the overtones carry it on small speakers"""
    r = rng('heart')
    m = 4
    L = loop_len(m * 60 / 104)
    y = np.zeros(L)
    for k in range(m):
        for q, f, g, d in ((0, 58, 1.0, .15), (.205, 74, .72, .11)):
            n = secs(.30)
            z = thump(n, f * 1.9, f, d, .016, 2.2) + .30 * modal(n, np.array([2.1, 3.2, 4.6]) * f, np.array([.09, .065, .045]), np.array([1, .7, .45]))
            z += .20 * noise_hit(n, r, [(60, -4), (130, 0), (320, -6), (900, -22)], .06, .004)
            z[:secs(.006)] *= np.linspace(0, 1, secs(.006))
            wrap(y, z, secs(.03) + int(L * k / m) + secs(q + r.normal(0, .003)), g * r.uniform(.94, 1.04))
    y = cyc(lambda s: sat(lp(s, 950, 2) * 1.6, 2.6, .12), y)
    return y


@sound('ear_ring', 'ui', -24, br=64)
def ear_ring():
    """after the stun grenade: the world is gone, two high tones and a hiss slowly give it back (4 s)"""
    r = rng('earring')
    n = secs(4.0)
    t = tt(n)
    e = (1 - np.exp(-t / .012)) * np.interp(t, [0, .5, 1.6, 3.0, 4.0], [1, .92, .55, .17, 0])
    y = sum(g * np.sin(TAU * f * t + r.uniform(0, 6)) for f, g in ((6210, 1.0), (6243, .55), (8370, .32), (4150, .10)))
    y = y * (1 + .06 * rlfo(n, r, 5)) * e + .16 * reson(white(n, r), 6300, 6) * e ** 1.2 * 4
    dull = shaped(n, r, [(60, -4), (140, 0), (320, -5), (800, -20)]) * np.interp(t, [0, .05, .5, 2.4, 4], [0, 1, .6, .12, 0])
    return fade(y + .55 * dull, .002, .6)


@sound('wheel_open', 'ui', -28, br=64)
def wheel_open():
    r = rng('wheelopen')
    n = secs(.32)
    u = np.linspace(0, 1, n)
    y = unit(svf(white(n, r), 500 + 2300 * u ** .8, 1.5, 'bp')) * np.sin(np.pi * np.minimum(u * 1.25, 1)) ** 2 * .22
    place(y, pluck(392, .22, r, .6, .8), secs(.02), .55)
    place(y, pluck(587.3, .22, r, .6, .8), secs(.075), .5)
    return fade(y, .002, .08)


@sound('wheel_tick', 'ui', -33, br=64)
def wheel_tick():
    r = rng('wheeltick')
    n = secs(.055)
    return fade(norm(modal(n, [930, 1840, 3350], [.018, .012, .007], [1, .55, .4])) + .35 * D.click(n, r, 2200, 9000, .003), 0, .015)


@sound('pickup', 'ui', -26, 2, br=64)
def pickup(i):
    """grabbed: cloth, a small knock, two warm notes"""
    r = R('pickup', i)
    n = secs(.46)
    y = .10 * cloth(n, r, seg([(0, .2), (.02, 1), (.09, .3), (.2, 0)], n))
    y += .35 * norm(modal(n, np.array([410, 760, 1290]) * (1, 1.2)[i - 1], [.03, .02, .012], [1, .7, .4])) + .10 * D.click(n, r, 1800, 8000, .004)
    for k, f in enumerate(((523.3, 784.0), (587.3, 880.0))[i - 1]):
        place(y, pluck(f, .34, r, .7, .9), secs(.035 + .062 * k), (.40, .55)[k])
    return fade(y, 0, .16)


@sound('equip', 'ui', -26, 2, br=64)
def equip(i):
    """1: something of steel comes out of a holster; 2: a stick or bottle is taken in the hand"""
    r = R('equip', i)
    n = secs(.40)
    y = .20 * cloth(n, r, seg([(0, 0), (.03, 1), (.10, .55), (.16, .8), (.28, .1), (.40, 0)], n))
    y += .10 * unit(svf(white(n, r), np.interp(tt(n), [0, .14, .4], [500, 1500, 900]), 1.4, 'bp')) * seg([(0, 0), (.09, 1), (.2, .15), (.4, 0)], n)
    if i == 1:
        place(y, clack(.2, r, 1450, .024, 400, .6, .8, 2), secs(.115), .80)
        place(y, clack(.15, r, 2100, .016, 560, .4, .9, 1), secs(.19), .45)
    else:
        z = norm(modal(secs(.15), np.array([230, 420, 760, 1180]), [.05, .04, .025, .015], [1, .9, .6, .35])) + .5 * noise_hit(secs(.15), r, [(250, -2), (700, 0), (2200, -6), (7000, -18)], .03, .001)
        place(y, z, secs(.12), .75)
        place(y, z, secs(.185), .28)
    return fade(y, .002, .12)


# ================================================================ alarms and radio
def piezo(f, r):
    """small siren speaker: a square wave through a tinny horn"""
    ph = dsp.phase(f)
    y = dsp.pulse(f, pw=.46) * .8 + .3 * np.sin(ph)
    y = hp(y, 600, 2)
    return y + 1.3 * reson(y, 2750, 3.5) + .8 * reson(y, 3900, 5) + .5 * reson(y, 1500, 2.5)


@sound('car_alarm_loop', 'vehicle', -18, 2, loop=True, br=64)
def car_alarm(i):
    r = R('car_alarm', i)
    if i == 1:                                     # siren box with three made-up figures: rising yelps, a fast shake, a long fall
        parts = []
        for k in range(5):
            n = secs(.30)
            parts.append((np.geomspace(780, 1720, n), np.interp(np.arange(n) / n, [0, .04, .82, .90, 1], [0, 1, 1, 0, 0])))
        n = secs(1.5)
        parts.append((np.where((np.arange(n) / SR * 15) % 1 < .5, 1480.0, 1160.0), np.interp(np.arange(n) / n, [0, .01, .97, 1], [0, 1, 1, 0])))
        for k in range(2):
            n = secs(.72)
            parts.append((np.geomspace(1900, 690, n), np.interp(np.arange(n) / n, [0, .02, .88, .96, 1], [0, 1, 1, 0, 0])))
        f, a = (np.concatenate([q[k] for q in parts]) for k in (0, 1))
        L = loop_len(len(f) / SR)
        x = np.arange(L) * len(f) / L
        f, a = np.interp(x, np.arange(len(f)), f), np.interp(x, np.arange(len(a)), a)
        a = np.convolve(np.pad(a, 100, 'wrap'), np.hanning(201) / np.hanning(201).sum(), 'valid')[:L]
        y = piezo(f, r) * a
    else:                                          # the car honks for help, the relay clicks along
        m, T = 4, .62
        L = loop_len(m * T)
        y = np.zeros(L)
        h = fade(sfx_drive.horn(((415, 1), (523, .85)), ((1900, 3, 1.0), (3100, 4, .8), (880, 2, .5)), .70, key='alarm')[:secs(.39)], 0, .035)      # the relay lets go
        for k in range(m):
            wrap(y, h, secs(.02) + int(L * k / m), 1)
            for q, g in ((.008, .5), (.378, .35)):
                wrap(y, clack(.05, r, 2600, .010, 700, .3, 1, 1), int(L * k / m) + secs(q), .10 * g)
        y = y / np.max(np.abs(y))
    y = cyc(lambda s: sat(norm(s) * 1.2, 1.8), y)
    return cconv(y, ground('alarm', t=.006, g=.45, tail=.25, n=6, spread=.12, fc=3200))


@sound('police_radio', 'voice', -23, 3, br=64)
def police_radio(i):
    """a shoulder radio: squelch opens, someone says nothing understandable, squelch closes. The words do not exist"""
    r = R('police_radio', i)
    v = vc.say(crowd.gibberish(r, (4, 6, 3)[i - 1]), 'he', ('m3', 'f2', 'm7')[i - 1], (175, 185, 165)[i - 1], (38, 55, 30)[i - 1])
    v = vc.up2(vc.trim(vc.natural(v, r, 1.05, 1.0, 1.1)))
    lim = secs((1.35, 1.75, 1.0)[i - 1])
    v = fade(v[:lim], .01, .04)
    n = len(v)
    h = dsp.sg.hilbert(norm(v))
    v = np.real(h * np.exp(2j * np.pi * (74, -58, 92)[i - 1] * np.arange(n) / SR))        # a carrier that is slightly off
    v = sat(norm(bp(v, 480, 2500, 3)) * 2.2, 5.0)
    drop = np.clip(1.25 + .8 * rlfo(n, r, 6), 0, 1) ** 1.5                                 # reception comes and goes
    v = v * drop
    hiss = lambda m: shaped(m, r, [(300, -20), (700, -5), (1800, 0), (3000, -4), (4200, -22), (9000, -46)])
    pre, post = secs(.17), secs(.20)
    y = np.zeros(pre + n + post)
    y[:pre] += .42 * hiss(pre) * np.interp(np.arange(pre) / pre, [0, .05, .8, 1], [0, 1, .75, .3])
    y[pre:pre + n] += .80 * unit(v) + .16 * hiss(n) * (1.5 - drop)
    y[pre + n:] += .55 * hiss(post) * np.interp(np.arange(post) / post, [0, .06, .7, .8, 1], [0, 1, .85, 0, 0])
    f1, f2 = ((1180, 1560), (1640, 1320), (1410, 1410))[i - 1]                              # two short tones of our own
    a, b = secs(.055), secs(.05)
    beep = np.concatenate([np.sin(TAU * f1 * tt(a)), np.zeros(secs(.012)), np.sin(TAU * f2 * tt(b))])
    place(y, fade(beep, .003, .004), secs(.045), .55)
    place(y, clack(.04, r, 1900, .008, 600, .3, 1, 1), 0, .5)
    place(y, clack(.04, r, 1700, .008, 600, .3, 1, 1), pre + n + secs(.158), .4)
    y = dsp.crush(hp(lp(sat(y * .55, 2.0), 3300, 4), 380, 2), 9, 14700)
    return fade(lp(y, 4300, 3), .001, .03)


if __name__ == '__main__':
    for nm_ in (sys.argv[1:] or SOUNDS):
        SOUNDS[nm_]()
    write_index()
