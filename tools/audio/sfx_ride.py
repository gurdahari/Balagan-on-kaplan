"""Stage 8, two-wheelers and locks: bell, freewheel, skid and scrape of a bicycle, falls, side stand, padlocks, bolt cutter, angle grinder,
scooter alarm, tones of the shared e-scooters. Models with numbers, see tuned.py.

    python sfx_ride.py [names or beginnings]
    python sfx_ride.py --tune seconds [names]
"""
import numpy as np

import dsp
import fx
from dsp import SR, TAU, bp, fade, hp, lp, modal, norm, place, secs, seg, shaped, tt, unit, white, wrap
from fx import grains, noise_hit, pareto, thump
from sfx_tuned import circ_noise, cloud
from tuned import Kit

K = Kit()
made, SOUNDS = K.made, K.SOUNDS


def ring(m, r, f0, ratios, t60, tilt=-.3):
    f = f0 * np.array(ratios) * r.uniform(.985, 1.015, len(ratios))
    return norm(modal(m, f, t60 * (f / f[0]) ** -.7, (f / f[0]) ** tilt * r.uniform(.5, 1.1, len(f)), r.uniform(0, TAU, len(f))))


def hits(n, r, times, gains, make):
    y = np.zeros(n)
    for i, (t, g) in enumerate(zip(times, gains)):
        if secs(t) < n - 200:
            place(y, make(n - secs(t), i), secs(t), g)
    return y


# ================================================================ bicycle
@made('bike_bell', 'foley', -20, 'Bicycle bell=1', 'Telephone,Alarm,Doorbell,Music,Church bell,Ringtone',
      dict(f0=(2150, 1500, 3400), n=(9, 5, 16), rate=(24, 14, 38), t=(.9, .3, 1.8), hit=(.35, .05, 1), dt=(1.06, 1.01, 1.2)), br=64)
def bike_bell(p, r):
    """the thumb turns a little wheel that beats against the inside of the dome"""
    n = secs(1.5)
    t = np.cumsum(np.concatenate([[0], 1 / (p['rate'] * np.linspace(1.15, .8, int(p['n']) - 1))]))
    y = hits(n, r, t, np.linspace(1, .7, len(t)) * r.uniform(.8, 1, len(t)), lambda m, i: ring(m, dsp.rng('bell', i % 2), p['f0'] * (p['dt'] if i % 2 else 1), (1, 2.32, 3.86, 5.4), p['t']) + p['hit'] * noise_hit(m, r, [(2000, -6), (6000, 0), (14000, -4)], .004, .0002))
    return norm(y)


@made('bike_wheel_loop', 'foley', -30, 'Bicycle=1,Ratchet=1,Clicking=.6,Mechanisms=.3', 'Clock,Tick-tock,Music,Typing,Machine gun,Insect,Fart,Cricket,Zipper,Synthesizer',
      dict(n=(13, 9, 22), f=(4200, 2200, 8000), t=(.006, .002, .02), g2=(.6, .2, 1), dt=(.35, .15, .5), f2=(1900, 1100, 4000), b=(.35, .05, 1), tyre=(.15, .02, .6), jit=(.05, 0, .16), air=(.2, 0, .7)), loop=True, br=56)
def bike_wheel_loop(p, r):
    """freewheel: two pawls click over the teeth, the tyre runs over the asphalt"""
    T = 2.0
    L = secs(T)
    k = int(p['n']) * 2
    y = np.zeros(L)
    for i in range(k):
        for d, g in ((0, 1), (p['dt'], p['g2'])):
            m = secs(.05)
            z = cloud(m, r, np.array([0, .0004, .0011]), p['f'], .3, p['t'], r.uniform(.5, 1, 3), 1500) + p['b'] * norm(modal(m, p['f2'] * np.array([1, 1.63, 2.71]) * r.uniform(.97, 1.03, 3), p['t'] * 1.5, np.array([1, .7, .5]), r.uniform(0, TAU, 3)))
            z += .3 * noise_hit(m, r, [(2500, -8), (7000, 0), (14000, -3)], .002, .0001)
            wrap(y, hp(z, 900, 2), secs(((i + d + r.normal(0, p['jit'])) / k * T) % T), g * r.uniform(.6, 1))
    return norm(y) + p['tyre'] * .10 * unit(circ_noise(L, r, 250, 1500)) + p['air'] * .06 * unit(circ_noise(L, r, 1500, 6000)) * (.6 + .5 * np.sin(TAU * 2.5 * tt(L)))


@made('bike_skid_loop', 'vehicle', -24, 'Skidding=1,Tire squeal=.6,Scrape=.4', 'Rain,Static,Music,Vacuum,Water,Spray',
      dict(f=(980, 500, 1900), sq=(.8, .1, 2), lo=(420, 200, 900), hi=(3600, 1800, 7000), ch=(27, 12, 60), cd=(.5, 0, 1), fm=(.05, .01, .15), h2=(.5, .1, 1)), loop=True, br=64)
def bike_skid_loop(p, r):
    """a thin locked tyre: hiss of rubber on asphalt, a hoarse whistle, chatter of the frame"""
    L = secs(2.0)
    t = tt(L)
    w = unit(circ_noise(L, r, .5, 22))
    ph = TAU * np.cumsum(p['f'] * (1 + p['fm'] * w)) / SR
    ph += (np.round(ph[-1] / TAU) * TAU - ph[-1]) * t / t[-1]
    y = unit(circ_noise(L, r, p['lo'], p['hi'])) * .5 + p['sq'] * .5 * (np.sin(ph) + p['h2'] * np.sin(2 * ph + 1) + p['h2'] ** 2 * np.sin(3 * ph + 2)) * (.5 + .5 * unit(circ_noise(L, r, 2, 60)).clip(-1, 1))
    c = np.round(p['ch'] * 2) / 2
    return norm(y * (1 - p['cd'] * .5 + p['cd'] * .5 * np.sin(TAU * c * t + 2 * w)))


@made('bike_scrape_loop', 'vehicle', -22, 'Scrape=1,Skidding=.4,Rub=.3', 'Static,Rain,Vacuum,Music,Water,Applause,Fire',
      dict(rate=(900, 250, 2600), f=(2400, 1100, 5200), s=(.6, .25, .9), t=(.012, .003, .04), nz=(.5, .1, 1.5), lo=(500, 200, 1400), hi=(6500, 3000, 12000), gr=(9, 4, 24), gd=(.45, .1, .9), md=(.5, .1, 1.4)), loop=True, br=72)
def bike_scrape_loop(p, r):
    """pedal and handlebar drag over the road: thousands of tiny blows on ringing tubes"""
    L = secs(2.4)
    c = int(p['rate'] * 2.4)
    at = np.sort(r.uniform(0, 2.4, c))
    y = np.zeros(L + secs(.2))
    y += norm(grains(len(y), at, np.exp(r.normal(np.log(p['f']), p['s'], c)).clip(300, 14000), p['t'] * r.uniform(.4, 1.6, c), pareto(r, c, 1.5, 6), r))
    f = np.array([410, 730, 1180, 1790, 2650, 3900]) * r.uniform(.94, 1.06, 6)
    y += p['md'] * .5 * norm(dsp.reson_bank(np.pad(white(L, r), (0, secs(.2))) * dsp.bumps(len(y), r, 60, 1.2), f, np.full(6, .05), np.array([1, .9, .8, .6, .45, .3])))
    z = y[:L]
    z[:secs(.2)] += y[L:]
    e = unit(circ_noise(L, r, .5, p['gr']))
    return norm((z + p['nz'] * .3 * unit(circ_noise(L, r, p['lo'], p['hi']))) * (1 + p['gd'] * e).clip(.1))


@made('bike_fall', 'impact', -22, 'Clatter=1,Smash=.6,Clang=.6,Rattle=.5', 'Music,Percussion,Bell,Gunshot,Typing,Telephone,Wind chime,Glass,Coin,Cutlery',
      dict(n=(9, 4, 16), sp=(.06, .025, .13), lo=(300, 150, 700), hi=(6500, 3000, 11000), t0=(.02, .008, .06), t1=(.14, .05, .4), ck=(.6, .1, 1.4), th=(.7, .1, 1.5), ch=(.4, .05, 1), dc=(.3, .12, .6)), count=2, br=64)
def bike_fall(p, r):
    """handlebar, pedal, frame; the chain rattles after"""
    n = secs(1.3)
    t = np.concatenate([[0], np.cumsum(r.exponential(p['sp'], int(p['n'])) + .015)])
    t = t[t < 1]
    sets = [fx.plate_modes(r, 16, p['lo'] * q, p['hi'], 1.4) for q in (1, 1.6, 2.7)]

    def one(m, i):
        f = sets[r.integers(3)]
        z = norm(modal(m, f, p['t1'] * (p['t0'] / p['t1']) ** ((f - p['lo']) / (p['hi'] - p['lo'])).clip(0, 1) * r.uniform(.6, 1.3, 16), (f / p['lo']) ** -.4 * r.exponential(1, 16), r.uniform(0, TAU, 16)))
        z += p['ck'] * noise_hit(m, r, [(400, -6), (1500, 0), (6000, -2), (13000, -10)], .012, .0003)
        return z + (p['th'] * thump(m, 180, 95, .05, .008) if i < 3 else 0)
    y = hits(n, r, t, np.exp(-t / p['dc']) * r.uniform(.6, 1, len(t)), one)
    c = 60
    at = .05 + r.exponential(.16, c)
    return np.tanh(1.3 * norm(y + p['ch'] * norm(cloud(n, r, at, 4800, .3, .012, pareto(r, c, 1.6, 5) * np.exp(-at / .3)))))


@made('moto_fall', 'impact', -17, 'Smash=1,Crushing=.4,Breaking=.4,Thump=.4,Clatter=.4', 'Gunshot,Music,Explosion,Telephone,Drum',
      dict(pl=(1, .3, 2), pd=(.09, .03, .2), low=(1, .3, 2), met=(.5, .1, 1.2), t1=(.16, .05, .4), sc=(.4, .1, 1), b2=(.22, .12, .4), g2=(.5, .2, .8), cr=(.5, .1, 1.2)), count=1, br=72)
def moto_fall(p, r):
    """two hundred kilos tip over: fairing cracks, mirror and lever hit the road"""
    n = secs(1.5)

    def one(m, i):
        c = 260
        at = r.exponential(p['pd'], c)
        z = p['pl'] * norm(fx.crunch(m, r, at, pareto(r, c, 1.6, 6) * np.exp(-at / p['pd'] / 2), 260, 5200, 5, (.004, .03), -.2))
        z += p['low'] * thump(m, 135, 62, .16, .018, 1.6) + p['met'] * norm(fx.metal(m, r, 320, 5200, 40, .015, p['t1'], -.45)) + .5 * noise_hit(m, r, [(80, -3), (400, 0), (2000, -3), (9000, -12)], .05, .0008)
        return z
    y = hits(n, r, (0, p['b2']), (1, p['g2']), one)
    c = 40
    at = .1 + r.exponential(.22, c)
    y += p['cr'] * norm(fx.shards(n, r, at[at < 1.3], pareto(r, int((at < 1.3).sum()), 1.6, 5), 1800, 7000, 4, (.006, .03)))
    e = seg([(0, 0), (.15, 1), (.5, .5), (.8, 0), (1.5, 0)], n)
    return np.tanh(1.5 * norm(y + p['sc'] * .3 * unit(bp(white(n, r), 700, 5000, 1)) * e))


@made('bike_stand', 'foley', -27, 'Thunk=.7,Clicking=.5,Clang=.4,Clatter=.3', 'Music,Gunshot,Door,Bell',
      dict(t2=(.09, .05, .18), f=(640, 300, 1300), t=(.05, .015, .15), ck=(.7, .2, 1.5), sp=(.4, .05, 1), th=(.5, .1, 1)), br=56)
def bike_stand(p, r):
    """spring stretches, the stand snaps out"""
    n = secs(.55)
    y = hits(n, r, (0, p['t2'], p['t2'] + .04), (.45, 1, .35), lambda m, i: norm(fx.metal(m, r, p['f'], 7000, 18, .01, p['t'], -.5)) + p['ck'] * noise_hit(m, r, [(600, -6), (2500, 0), (9000, -4)], .006, .0002) + (p['th'] * thump(m, 260, 150, .03, .006) if i == 1 else 0))
    m = secs(p['t2'])
    f = np.linspace(900, 1500, m)
    place(y, p['sp'] * .15 * np.sin(TAU * np.cumsum(f) / SR) * np.linspace(0, 1, m) ** 2, 0)
    return np.tanh(1.2 * norm(y))


@made('bike_kerb', 'foley', -27, 'Clatter=.8,Rattle=.7,Bicycle=.5,Thump=.2', 'Music,Gunshot,Typing,Drum,Bell',
      dict(n=(10, 5, 18), sp=(.018, .008, .04), f=(1500, 700, 3200), t=(.02, .006, .06), th=(.8, .2, 1.6), ck=(.4, .1, 1)), count=2, br=56)
def bike_kerb(p, r):
    """tyre over the edge, everything loose on the bicycle jumps"""
    n = secs(.6)
    t = np.concatenate([[0], .01 + np.cumsum(r.exponential(p['sp'], int(p['n'])))])
    y = hits(n, r, t, np.concatenate([[.8], np.exp(-t[1:] / .12) * r.uniform(.4, 1, len(t) - 1)]), lambda m, i: (p['th'] * thump(m, 130, 78, .05, .01) if i == 0 else 0) + norm(fx.metal(m, r, p['f'] * r.uniform(.7, 1.4), 8000, 10, .006, p['t'], -.4)) * (.4 if i == 0 else 1) + p['ck'] * noise_hit(m, r, [(800, -6), (3000, 0), (9000, -4)], .005, .0002))
    return np.tanh(1.2 * norm(y))


# ================================================================ locks
def jingle(m, r, f, t60, k=5):
    return norm(modal(m, f * np.sort(r.uniform(1, 4.5, k)), t60 * r.uniform(.4, 1.3, k), r.uniform(.4, 1, k), r.uniform(0, TAU, k)))


@made('lock_rattle', 'foley', -26, 'Rattle=1,Keys=.5,Clatter=.5,Chink=.3', 'Music,Bell,Wind chime,Tambourine,Jingle bell',
      dict(n=(16, 8, 30), sp=(.045, .02, .09), f=(1900, 900, 3800), t=(.03, .01, .09), ck=(.5, .1, 1.2), lo=(.5, .1, 1.2)), count=2, br=56)
def lock_rattle(p, r):
    """somebody pulls at a padlock on a chain"""
    n = secs(1.1)
    t = np.cumsum(r.gamma(2, p['sp'] / 2, int(p['n'])))
    t = t[t < .95]
    return np.tanh(1.2 * norm(hits(n, r, t, r.uniform(.3, 1, len(t)) * (.55 + .45 * np.sin(TAU * 3.1 * t)), lambda m, i: jingle(m, r, p['f'] * r.uniform(.7, 1.4), p['t']) + p['ck'] * noise_hit(m, r, [(900, -6), (3500, 0), (11000, -5)], .004, .0002) + p['lo'] * .5 * norm(fx.metal(m, r, 380, 2200, 8, .01, .05, -.3)))))


@made('lock_close', 'foley', -27, 'Clicking=1,Mechanisms=.3,Thunk=.3', 'Music,Gunshot,Typing,Bell,Door',
      dict(dt=(.035, .015, .08), f=(2100, 1000, 4200), t=(.018, .006, .05), ck=(.9, .3, 2), th=(.4, .05, 1)), br=56)
def lock_close(p, r):
    """the shackle goes in, the bolt snaps"""
    n = secs(.35)
    return np.tanh(1.2 * norm(hits(n, r, (0, p['dt'], p['dt'] + .012), (.5, 1, .45), lambda m, i: jingle(m, r, p['f'], p['t'], 7) + p['ck'] * noise_hit(m, r, [(700, -5), (3000, 0), (10000, -3)], .004, .0002) + p['th'] * thump(m, 420, 260, .015, .004))))


@made('lock_pick', 'foley', -34, 'Clicking=1,Tick=.3,Keys=.4', 'Music,Typing,Clock,Tick-tock,Bell,Computer keyboard',
      dict(n=(7, 3, 14), sp=(.09, .04, .2), f=(3600, 1800, 7000), t=(.008, .003, .025), sc=(.4, .05, 1)), count=3, br=48)
def lock_pick(p, r):
    """a pick feels its way over the pins"""
    n = secs(.95)
    t = np.cumsum(r.gamma(1.6, p['sp'] / 1.6, int(p['n'])))
    t = t[t < .85]
    y = hits(n, r, t, r.uniform(.25, 1, len(t)), lambda m, i: jingle(m, r, p['f'] * r.uniform(.7, 1.3), p['t'], 4) + .8 * noise_hit(m, r, [(1500, -6), (5000, 0), (12000, -3)], .003, .0002))
    e = np.zeros(n)
    for q in t[::2]:
        k = secs(.05)
        place(e, np.sin(np.linspace(0, np.pi, k)), secs(q))
    return norm(y + p['sc'] * .1 * unit(bp(white(n, r), 3000, 9000, 1)) * e)


@made('lock_snip', 'foley', -21, 'Crack=.6,Clang=.6,Chop=.4,Smash=.3', 'Music,Gunshot,Whip,Bell,Typing',
      dict(cr=(.4, .05, 1), t0=(.28, .15, .4), f=(700, 300, 1600), t=(.07, .02, .2), ck=(1.2, .4, 2.5), th=(.8, .2, 1.6)), br=64)
def lock_snip(p, r):
    """bolt cutter: the jaws creak under load, then the steel gives way"""
    n = secs(.95)
    y = np.zeros(n)
    m = secs(p['t0'])
    c = 26
    at = np.sort(p['t0'] * r.power(2.5, c))
    place(y, p['cr'] * .4 * norm(cloud(m, r, at.clip(0, p['t0'] - .01), 1700, .35, .01, np.linspace(.3, 1, c))), 0)
    k = n - m
    z = norm(fx.metal(k, r, p['f'], 7500, 34, .012, p['t'], -.4)) + p['ck'] * noise_hit(k, r, [(300, -4), (1500, 0), (7000, 0), (14000, -6)], .010, .0002) + p['th'] * thump(k, 260, 120, .05, .008, 1.4)
    place(y, z, m)
    place(y, .4 * norm(fx.metal(k - secs(.06), r, p['f'] * 1.4, 7500, 18, .01, p['t'], -.4)), m + secs(.06))
    return np.tanh(1.4 * norm(y))


@made('lock_cable', 'foley', -25, 'Crack=.6,Chink=.5,Breaking=.3,Whip=.2', 'Music,Guitar,Bell,Typing,Gunshot',
      dict(n=(9, 4, 18), sp=(.055, .02, .12), f=(1300, 600, 3000), t=(.05, .015, .16), ck=(.9, .2, 2), dn=(.88, .7, 1)), count=2, br=64)
def lock_cable(p, r):
    """the strands of a steel cable tear one by one, each with a short twang"""
    n = secs(1.0)
    t = np.cumsum(r.gamma(1.5, p['sp'] / 1.5, int(p['n'])))
    t = t[t < .8]

    def one(m, i):
        f = p['f'] * r.uniform(.7, 1.7)
        q = tt(m)
        return np.sin(TAU * f * (p['dn'] * q + (1 - p['dn']) * .02 * (1 - np.exp(-q / .02)))) * 10 ** (-3 * q / p['t']) * .6 + p['ck'] * noise_hit(m, r, [(900, -5), (3500, 0), (12000, -3)], .005, .0001) + .3 * jingle(m, r, f * 1.9, p['t'] * .6, 4)
    return np.tanh(1.3 * norm(hits(n, r, t, r.uniform(.4, 1, len(t)), one)))


@made('lock_hit', 'foley', -19, 'Hammer=1,Clang=.7,Bang=.2', 'Music,Gunshot,Bell,Church bell,Cowbell,Telephone',
      dict(lo=(620, 300, 1300), hi=(7200, 3500, 11000), t0=(.02, .008, .06), t1=(.15, .05, .45), ck=(.9, .2, 2), th=(.7, .1, 1.5), sh=(.4, .05, 1)), count=2, br=64)
def lock_hit(p, r):
    """hammer on a padlock, the shackle and the chain answer"""
    n = secs(.8)
    y = hits(n, r, (0, .045 + r.uniform(0, .02)), (1, .3), lambda m, i: norm(fx.metal(m, r, p['lo'], p['hi'], 36, p['t0'], p['t1'], -.35)) + p['ck'] * noise_hit(m, r, [(400, -5), (2000, 0), (8000, -1), (14000, -7)], .008, .0002) + p['th'] * thump(m, 240, 130, .045, .008, 1.4))
    c = 12
    at = .04 + r.exponential(.09, c)
    return np.tanh(1.4 * norm(y + p['sh'] * norm(cloud(n, r, at, 2600, .35, .02, pareto(r, c, 1.6, 4) * np.exp(-at / .15)))))


@made('lock_open', 'foley', -23, 'Clatter=1,Clang=.6,Coin=.3,Chink=.3', 'Music,Bell,Gunshot,Typing,Wind chime',
      dict(n=(6, 3, 10), lo=(700, 300, 1500), t1=(.10, .03, .3), ck=(.7, .2, 1.6), th=(.6, .1, 1.3), t2=(.24, .15, .4)), br=64)
def lock_open(p, r):
    """the lock jumps open and falls on the ground"""
    n = secs(1.2)
    t = [0]
    g = [.7]
    q, d, h = p['t2'], .13, 1.0
    for _ in range(int(p['n'])):
        t.append(q)
        g.append(h)
        q += d * r.uniform(.7, 1.1)
        d *= .72
        h *= .62
    return np.tanh(1.3 * norm(hits(n, r, t, g, lambda m, i: norm(fx.metal(m, r, p['lo'] * (1.5 if i == 0 else 1), 8000, 22, .01, p['t1'], -.4)) + p['ck'] * noise_hit(m, r, [(500, -5), (2500, 0), (9000, -3)], .007, .0002) + p['th'] * (i > 0) * thump(m, 300, 170, .025, .006))))


def grinder(p, r, load):
    """universal motor with gears, a disc in the air or in steel"""
    L = secs(2.0)
    t = tt(L)
    f0 = np.round(p['f'] * (1 - .22 * load) * 2) / 2
    w = unit(circ_noise(L, r, .5, 9))
    ph = TAU * f0 * t + p['fm'] * 6 * w
    y = sum(a * np.sin(h * ph + q) for h, a, q in zip((1, 2, 3, 4, 6, 8, 11, 14), (1, .7, .55, .4, .35, .25, .2, .12), r.uniform(0, 6, 8)))
    y = np.tanh(p['dr'] * y / 2) * (1 + .15 * np.sin(TAU * 100 * t)) + p['air'] * .5 * unit(circ_noise(L, r, 1500, 8000))
    if load:
        c = 2600
        z = norm(grains(L + secs(.1), np.sort(r.uniform(0, 2, c)), np.exp(r.normal(np.log(p['sf']), .35, c)).clip(1200, 15000), r.uniform(.003, .015, c), pareto(r, c, 1.5, 6), r))
        q = z[:L]
        q[:secs(.1)] += z[L:]
        y = .7 * y + p['st'] * (2.2 * q + .9 * unit(circ_noise(L, r, p['sf'] * .6, p['sf'] * 1.9)) * (1 + .5 * unit(circ_noise(L, r, 3, 45))).clip(.1))
    return norm(y)


GR = dict(f=(238, 150, 420), fm=(.05, .01, .2), dr=(1.6, .8, 4), air=(.5, .1, 1.4))


@made('lock_spin_loop', 'foley', -21, 'Power tool=1,Drill=.6,Sanding=.3', 'Music,Vehicle,Aircraft,Vacuum,Mosquito,Bee', dict(GR), loop=True, br=72)
def lock_spin_loop(p, r):
    return grinder(p, r, 0)


@made('lock_grind_loop', 'foley', -17, 'Power tool=1,Sanding=.5,Drill=.4,Sawing=.4', 'Music,Vehicle,Aircraft,Vacuum,Static', dict(GR, sf=(4600, 2200, 8000), st=(1, .3, 2.5)), loop=True, br=80)
def lock_grind_loop(p, r):
    return grinder(p, r, 1)


# ================================================================ alarm and tones
@made('moto_alarm_loop', 'vehicle', -20, 'Alarm=1,Car alarm=.8,Siren=.3,Beep=.2', 'Music,Telephone,Bird,Ringtone,Video game',
      dict(f1=(2350, 1700, 3000), f2=(3100, 2500, 3900), sw=(7, 4, 14), dr=(2.2, 1, 5), mix=(.5, .1, 1)), loop=True, br=64)
def moto_alarm_loop(p, r):
    """small piezo siren of a scooter: a fast wail, short yelps, two pitches"""
    L = secs(3.2)
    t = tt(L)
    a = np.where(t < 1.2, .5 - .5 * np.cos(TAU * np.round(p['sw'] * 1.2) / 1.2 * t), np.where(t < 2.2, (t * 9) % 1, np.where((t * 6.25) % 1 < .5, 0, 1)))
    f = p['f1'] + (p['f2'] - p['f1']) * lp(a, 240, 1).clip(0, 1)
    ph = TAU * np.cumsum(f) / SR
    y = np.tanh(p['dr'] * np.sin(ph)) + p['mix'] * .4 * np.sin(2 * ph) + p['mix'] * .3 * np.sin(.5 * ph)
    g = np.where((t > 1.2) & (t < 1.28) | (t > 2.2) & (t < 2.26) | (t > 3.14), 0, 1)
    return norm(dsp.spec_filter(y * lp(g.astype(float), 120, 1), [(500, -24), (1500, -6), (2800, 0), (6000, -6), (12000, -20)]))


def tones(L, notes, r):
    n = secs(L)
    y = np.zeros(n)
    for t0, f, g in notes:
        m = n - secs(t0)
        u = tt(m)
        y[secs(t0):] += g * (np.sin(TAU * f * u) + .28 * np.sin(TAU * 2 * f * u) + .10 * np.sin(TAU * 3.01 * f * u)) * np.minimum(1, u / .004) * np.exp(-u / .16)
    return fade(norm(dsp.spec_filter(y, [(200, -20), (700, 0), (3000, 0), (9000, -14)])), 0, .1)


@made('scoot_unlock', 'ui', -24, 'Beep=1,Ding=.4', 'Speech', {}, br=48)
def scoot_unlock(p, r):
    return tones(.75, ((0, 880, 1), (.13, 1318.5, 1)), r)


@made('scoot_end', 'ui', -24, 'Beep=1,Ding=.4', 'Speech', {}, br=48)
def scoot_end(p, r):
    return tones(.8, ((0, 1174.7, 1), (.15, 784, 1)), r)


K.found(
    bike_bell=dict(f0=2280.0, n=5.0, rate=35.7, t=1.8, hit=0.214, dt=1.01),
    bike_skid_loop=dict(f=1900.0, sq=0.133, lo=261.0, hi=4610.0, ch=25.3, cd=0.866, fm=0.0389, h2=0.128),
    bike_fall=dict(n=8.37, sp=0.032, lo=422.0, hi=7330.0, t0=0.0088, t1=0.196, ck=1.4, th=0.213, ch=0.203, dc=0.441),
    moto_fall=dict(pl=0.62, pd=0.03, low=1.16, met=0.168, t1=0.194, sc=0.1, b2=0.135, g2=0.286, cr=0.642),
)

if __name__ == '__main__':
    K.main()
