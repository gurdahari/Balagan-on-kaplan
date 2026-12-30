"""Stage 7, sounds whose numbers were found by listening tests (tuned.py). First sorts of these were taken for telephones, chimes or gunshots.

    python sfx_tuned.py [names or beginnings]            render
    python sfx_tuned.py --tune seconds [names]           look for better numbers
"""
import numpy as np

import dsp
import fx
from dsp import SR, TAU, bp, fade, hp, lp, modal, norm, place, secs, seg, shaped, tt, unit, white, wrap
from fx import grains, noise_hit, pareto, thump
from tuned import Kit

K = Kit()
made, SOUNDS = K.made, K.SOUNDS


def cloud(n, r, at, f, sig, t60, amp, lo=200, hi=15000):
    """grains around one pitch"""
    c = len(at)
    return grains(n, at, np.exp(r.normal(np.log(f), sig, c)).clip(lo, hi), t60 * r.uniform(.4, 1.5, c), amp, r)


# ================================================================ glass, metal, plastic
@made('glass_break', 'impact', -18, 'Shatter=1,Breaking=.7,Glass=.5,Smash=.6', 'Chime,Wind chime,Bell,Music,Gunshot,Coin',
      dict(ck=(.8, .3, 1.6), tp=(.5, .1, 1.2), n1=(500, 200, 1200), d1=(.09, .04, .22), f1=(5200, 3000, 8000), s1=(.42, .2, .7), q1=(.020, .006, .06), nz=(.35, .1, 1), nd=(.16, .06, .4),
           n2=(22, 10, 45), t2=(.42, .3, .6), q2=(.030, .01, .08), g2=(.5, .2, 1.1), f2=(4600, 2800, 7500)), br=80)
def glass_break(p, r):
    """the pane cracks, the pieces fly, and a moment later they land"""
    n = secs(1.45)
    y = p['ck'] * noise_hit(n, r, [(200, -10), (900, -3), (3000, 0), (8000, 0), (15000, -6)], .022, .0003)
    y[:secs(.2)] += p['tp'] * thump(secs(.2), 620, 260, .035, .008, 1.4)
    c = int(p['n1'])
    at = .001 + r.exponential(p['d1'], c)
    y += norm(cloud(n, r, at, p['f1'], p['s1'], p['q1'], pareto(r, c, 1.7, 7) * np.exp(-at / (p['d1'] * 2.2)), 1500))
    y += p['nz'] * unit(shaped(n, r, [(800, -24), (2500, -5), (5500, 0), (11000, -3), (16000, -10)])) * .3 * 10 ** (-3 * tt(n) / p['nd'])
    z = np.zeros(n)
    for _ in range(int(p['n2'])):
        t0 = float(np.clip(r.normal(p['t2'], .17), .18, 1.2))
        k = r.integers(4, 12)
        z += cloud(n, r, t0 + r.exponential(.012, k), p['f2'] * r.uniform(.6, 1.7), .28, p['q2'], pareto(r, k, 1.5, 5) * r.uniform(.3, 1), 1800)
    return np.tanh(1.3 * norm(y + p['g2'] * norm(z)))


def strike(m, r, lo, hi, k, t_lo, t_hi, tilt):
    return norm(fx.metal(m, r, lo, hi, int(k), t_lo, t_hi, tilt))


@made('metal_clang', 'impact', -19, 'Clang=1,Smash=.3,Clatter=.3', 'Telephone,Ringtone,Bell,Church bell,Doorbell,Music,Ding,Cowbell,Chime',
      dict(lo=(260, 140, 700), hi=(5200, 2500, 9000), k=(46, 20, 90), t0=(.05, .02, .12), t1=(.42, .12, .9), tilt=(-.5, -1, .1), ck=(.4, .1, 1.2), th=(.4, 0, 1), b=(3, 1, 6), bt=(.13, .06, .25), bg=(.5, .25, .75)))
def metal_clang(p, r):
    """a steel post is hit, falls back and knocks a few more times"""
    n = secs(1.25)
    y = np.zeros(n)
    f = fx.plate_modes(r, int(p['k']), p['lo'], p['hi'], 1.4)
    t60 = p['t1'] * (p['t0'] / p['t1']) ** ((f - p['lo']) / (p['hi'] - p['lo'])) * r.uniform(.6, 1.3, len(f))
    t, g = 0, 1
    for _ in range(int(p['b']) + 1):
        m = n - secs(t)
        a = (f / p['lo']) ** p['tilt'] * r.exponential(1, len(f))
        z = norm(modal(m, f, t60, a, r.uniform(0, TAU, len(f)))) + p['ck'] * noise_hit(m, r, [(300, -8), (1500, 0), (5000, -1), (12000, -9)], .014, .0003)
        z[:secs(.2)] += p['th'] * thump(m, 210, 120, .05, .008)[:secs(.2)]
        place(y, z, secs(t), g)
        t += p['bt'] * r.uniform(.5, 1.5)
        g *= p['bg'] * r.uniform(.7, 1.2)
        if t > .9:
            break
    return np.tanh(1.3 * norm(y))


@made('barrier_hit', 'impact', -21, 'Clatter=.8,Clang=.7,Rattle=.6,Smash=.6', 'Music,Drum machine,Percussion,Drum,Bell,Telephone,Cowbell,Gunshot',
      dict(lo=(210, 120, 480), hi=(4600, 2200, 8000), k=(40, 18, 80), t0=(.04, .015, .1), t1=(.26, .08, .6), tilt=(-.35, -.9, .2), ck=(.6, .1, 1.5), th=(.6, .1, 1.3), n=(8, 4, 16), sp=(.055, .025, .11), dc=(.24, .1, .5)))
def barrier_hit(p, r):
    """a crowd barrier: tubes, hooks and feet rattle against each other"""
    n = secs(1.3)
    y = np.zeros(n)
    sets = [fx.plate_modes(r, int(p['k'] / 2), p['lo'] * q, p['hi'], 1.4) for q in (1, 1.37, 2.1)]
    t = 0
    for i in range(int(p['n'])):
        f = sets[r.integers(3)] if i else np.concatenate(sets[:2])
        m = n - secs(t)
        t60 = p['t1'] * (p['t0'] / p['t1']) ** (((f - p['lo']) / (p['hi'] - p['lo'])).clip(0, 1)) * r.uniform(.6, 1.3, len(f))
        z = norm(modal(m, f, t60, (f / p['lo']) ** p['tilt'] * r.exponential(1, len(f)), r.uniform(0, TAU, len(f)))) + p['ck'] * noise_hit(m, r, [(300, -6), (1200, 0), (5000, -3), (12000, -14)], .018, .0004)
        if i < 2:
            z += p['th'] * np.pad(thump(secs(.2), 170, 90, .06, .01), (0, m - secs(.2)))
        place(y, z, secs(t), np.exp(-t / p['dc']) * r.uniform(.6, 1))
        t += r.exponential(p['sp']) + .012
        if t > 1:
            break
    return np.tanh(1.3 * norm(y))


@made('bin_hit', 'impact', -21, 'Thunk=.7,Thump=.5,Clatter=.7,Smash=.4,Bang=.3', 'Speech,Computer keyboard,Music,Typing,Gunshot,Drum',
      dict(f0=(150, 80, 260), t=(.09, .04, .2), g=(1, .5, 1.6), pl=(.7, .2, 1.4), pf=(420, 220, 900), pt=(.045, .015, .11), ck=(.5, .1, 1.2), n=(6, 2, 12), sp=(.07, .03, .14), gr=(.3, .05, .9), gn=(60, 15, 160)))
def bin_hit(p, r):
    """a hollow plastic bin with a loose lid: boom of the body, the lid claps, rubbish inside"""
    n = secs(1.2)
    y = np.zeros(n)
    t, g = 0, 1
    f = p['pf'] * np.array([1, 1.47, 2.09, 2.9, 4.1, 5.7])
    for i in range(int(p['n'])):
        m = n - secs(t)
        z = p['pl'] * norm(modal(m, f * r.uniform(.94, 1.06, 6) * (1 if i % 2 else .8), p['pt'] * (f / f[0]) ** -.5, np.array([1, .8, .65, .45, .3, .2]) * r.uniform(.5, 1.2, 6), r.uniform(0, TAU, 6)))
        z += p['ck'] * noise_hit(m, r, [(300, -4), (1200, 0), (4000, -6), (10000, -18)], .02, .0006)
        z += p['g'] * (1 if i < 1 else .35) * thump(m, p['f0'] * 1.6, p['f0'], p['t'], .012, 1.4)
        place(y, z, secs(t), g)
        t += r.exponential(p['sp']) + .03
        g *= r.uniform(.5, .85)
        if t > .9:
            break
    c = int(p['gn'])
    at = .01 + r.exponential(.13, c)
    y += p['gr'] * norm(cloud(n, r, at, 2300, .6, .009, pareto(r, c, 1.6, 6) * np.exp(-at / .25)))
    return np.tanh(1.4 * norm(y))


@made('body_fall', 'body', -24, 'Thump=1,Thunk=.3,Slam=.2', 'Gunshot,Explosion,Music,Machine gun,Heart',
      dict(f0=(74, 45, 120), t=(.10, .04, .22), g=(1, .5, 1.5), nz=(.5, .1, 1.4), nf=(240, 120, 700), nt=(.05, .02, .12), t2=(.13, .07, .24), g2=(.55, .2, .9), t3=(.27, .18, .42), g3=(.3, .05, .6), cl=(.25, .05, .8)))
def body_fall(p, r):
    """hip, shoulder and arm reach the ground one after the other, cloth in between"""
    n = secs(.95)
    y = np.zeros(n)
    for t, g, k in ((0, 1, 1), (p['t2'] * r.uniform(.8, 1.2), p['g2'], 1.25), (p['t3'] * r.uniform(.8, 1.2), p['g3'], 1.8)):
        m = secs(.45)
        z = p['g'] * thump(m, p['f0'] * 1.9 * k, p['f0'] * k, p['t'], .016, 1.5)
        z += p['nz'] * unit(bp(white(m, r), p['nf'], p['nf'] * 5, 1)) * .25 * np.minimum(1, tt(m) / .002) * 10 ** (-3 * tt(m) / p['nt'])
        place(y, z, secs(t), g)
    e = seg([(0, 0), (.03, 1), (.2, .6), (.5, .15), (.9, 0)], n) * (.4 + .6 * dsp.bumps(n, r, 22, 1.5))
    return np.tanh(1.3 * norm(y + p['cl'] * unit(bp(white(n, r), 900, 5500, 1)) * .12 * e))


# ================================================================ blasts
def blast(p, r, dur, size=1.0):
    """bands of noise that die the later the lower they are, the pressure wave, rubble that comes down"""
    n = secs(dur)
    t = tt(n)
    y = np.zeros(n)
    for f, g in ((45, p['a0']), (90, p['a0']), (180, p['a1']), (360, p['a1']), (720, p['a2']), (1440, p['a2']), (2900, p['a3']), (5800, p['a3'] * .6)):
        t60 = p['T'] * size * (f / 90) ** -p['fall']
        at = .0006 + p['at'] * (90 / f)
        y += g * unit(bp(white(n, r), f / 1.42, min(f * 1.42, 18000), 2)) * .2 * np.minimum(1, t / at) * 10 ** (-3 * t / t60) * (1 + p['ro'] * unit(lp(white(n, r), 14, 1))).clip(0)
    y[:secs(.9)] += p['th'] * thump(secs(.9), 82 / size, 34 / size, .55 * size, .05, 2.0)
    y += p['ck'] * noise_hit(n, r, [(200, -6), (1200, 0), (5000, 0), (14000, -8)], .02, .0002)
    c = int(p['dn'])
    at = .12 + r.exponential(.45 * size, c)
    k = at < dur - .1
    y += p['db'] * norm(cloud(n, r, at[k], 1500, .7, .012, (pareto(r, c, 1.5, 7) * np.exp(-at / (.6 * size)))[k]))
    return fade(np.tanh(p['sat'] * norm(y)), 0, dur * .25)


BL = dict(a0=(1, .3, 2), a1=(1, .3, 2), a2=(.8, .1, 2), a3=(.4, .05, 1.5), T=(1.5, .7, 3), fall=(.42, .15, .8), at=(.001, .0003, .006), ro=(.3, 0, .8), th=(1, .2, 2), ck=(.7, .1, 2), dn=(120, 20, 400), db=(.2, .03, .8), sat=(2.2, 1.1, 5))


@made('explosion', 'impact', -9, 'Explosion=1,Boom=.4,Artillery=.3', 'Music,Timpani,Drum,Drip,Gunshot,Thunder', dict(BL), count=2, br=80)
def explosion(p, r):
    return blast(p, r, 2.6, 1.15)


@made('explosion_far', 'impact', -20, 'Explosion=1,Boom=.6,Artillery=.4', 'Music,Timpani,Drum,Wind,Thunder', dict(BL, a2=(.25, .02, .8), a3=(.03, 0, .2), T=(2.4, 1.2, 4), at=(.012, .003, .05), ck=(0, 0, .1), db=(.02, 0, .1)), br=64)
def explosion_far(p, r):
    y = blast(p, r, 3.2, 1.4)
    for d, g in ((.21, .5), (.47, .35), (.83, .22)):             # the houses answer
        place(y, lp(y[:len(y) - secs(d)], 420, 1), secs(d), g)
    return fade(norm(y), 0, 1)


@made('stun_boom', 'impact', -11, 'Explosion=1,Boom=.3,Burst=.3,Gunshot=.2', 'Music,Timpani,Drum,Silence,Fireworks', dict(BL, a0=(.6, .1, 1.5), a2=(1.1, .3, 2), a3=(.9, .2, 2), T=(.9, .4, 2), ck=(1.4, .4, 3)), br=80)
def stun_boom(p, r):
    return blast(p, r, 2.0, .8)


# ================================================================ animals
@made('dog_bark', 'animal', -24, 'Bark=1,Dog=1', 'Speech,Music,Fart,Gunshot,Quack,Shout,Whack,Cough',
      dict(f0=(420, 200, 800), up=(1.35, 1, 1.9), dn=(.62, .35, .95), d=(.16, .09, .28), n=(.5, .1, 1.6), ro=(.25, 0, .8), F1=(820, 450, 1300), F2=(1650, 1000, 2600), F3=(3000, 2200, 4200), bw=(260, 120, 600), tilt=(-6, -14, 2), gap=(.34, .2, .6), br=(.25, 0, .9)), count=2, br=56)
def dog_bark(p, r):
    """two or three barks: a hard start, the pitch jumps up and falls, much breath"""
    n = secs(1.25)
    y = np.zeros(n)
    t = 0.0
    k = r.uniform(.8, 1.25)
    for i in range(3 if r.random() < .5 else 2):
        d = p['d'] * r.uniform(.85, 1.2)
        m = secs(d + .06)
        u = tt(m) / d
        f = p['f0'] * k * r.uniform(.94, 1.06) * np.interp(u, [0, .22, .5, 1, 2], [.8, p['up'], 1.1, p['dn'], p['dn'] * .9]) * (1 + p['ro'] * .35 * unit(lp(white(m, r), 120, 1)) * .3)
        s = dsp.saw(f) + p['ro'] * dsp.saw(f * .5)
        s = s * (1 + p['ro'] * np.sin(TAU * 74 * tt(m))) + p['n'] * unit(hp(white(m, r), 500, 1)) * .5
        z = sum(g * dsp.reson(s, fq * k ** .4 * np.interp(u, [0, .3, 1, 2], [.8, 1.12, .82, .8]).mean(), fq / p['bw']) for fq, g in ((p['F1'], 1), (p['F2'], .8), (p['F3'], .45)))
        z = dsp.spec_filter(z, [(150, -14), (500, 0), (1500, 0), (3000, p['tilt'] * .5), (7000, p['tilt'] * 1.6)])
        e = np.interp(u, [0, .05, .3, .8, 1.15, 1.4], [0, 1, .95, .45, .06, 0])
        place(y, norm(z) * e + p['br'] * .3 * unit(bp(white(m, r), 1200, 7000, 1)) * .3 * e ** 2, secs(t), r.uniform(.75, 1))
        t += p['gap'] * r.uniform(.8, 1.25) + d * .4
        if t > .9:
            break
    return np.tanh(1.5 * norm(y))


@made('pigeons', 'animal', -26, 'Bird flight=1,Flap=.6,Pigeon=.4', 'Explosion,Fireworks,Machine gun,Gunshot,Crackle,Music,Fire,Helicopter',
      dict(b=(7, 3, 12), rate=(8.5, 6, 13), lo=(450, 200, 1200), hi=(3200, 1500, 8000), at=(.014, .004, .035), dc=(.05, .02, .1), low=(.4, 0, 1), sw=(.35, 0, 1), sp=(.16, .04, .5), len=(1.4, .8, 2.0)))
def pigeons(p, r):
    """a small flock takes off: every wing beat is a soft gust, not a click"""
    n = secs(2.3)
    y = np.zeros(n)
    for _ in range(int(p['b'])):
        t0, rate, far = r.exponential(p['sp']), p['rate'] * r.uniform(.85, 1.2), r.uniform(.3, 1)
        t, k = min(t0, .7), 0
        end = t + p['len'] * r.uniform(.6, 1.1)
        while t < min(end, 2.15):
            m = secs(p['at'] + p['dc'] * 2.5)
            u = tt(m)
            e = np.where(u < p['at'], np.sin(np.pi / 2 * u / p['at']) ** 2, np.exp(-(u - p['at']) / p['dc'] * 1.6))
            q = np.exp(-(t - t0) / 1.1)
            z = unit(bp(white(m, r), p['lo'] * r.uniform(.8, 1.2), p['hi'] * (.35 + .65 * q) * r.uniform(.8, 1.2), 1)) * e
            z += p['low'] * unit(bp(white(m, r), 80, 260, 1)) * e
            place(y, z, secs(t), far * q * (1 if k % 2 == 0 else .55) * r.uniform(.8, 1.1))
            if p['sw'] and k % 2 == 0:
                place(y, p['sw'] * unit(bp(white(m, r), 2500, 7000, 1)) * e ** 2 * .4, secs(t + .02), far * q)
            t += .5 / rate * r.uniform(.92, 1.08)
            k += 1
    return np.tanh(1.1 * norm(y))


# ================================================================ railway
@made('train_loop', 'vehicle', -21, 'Train=1,Rail transport=1,Railroad car=.7,Clickety-clack=.5', 'Ocean,Waves,Wind,Water,Music,Rain,Aircraft',
      dict(a=(1, .4, 2), b=(.8, .2, 2), c=(.4, .05, 1.2), lo=(70, 40, 160), mid=(520, 250, 1100), wh=(.25, 0, .9), wf=(410, 220, 900), cl=(.8, .2, 2.2), cf=(230, 120, 520), ct=(.05, .02, .12), cn=(.5, .1, 1.4), gap=(.17, .11, .26), am=(.35, 0, .9)), loop=True, br=72)
def train_loop(p, r):
    """electric train passing at 80 km/h: hum of the motors, rolling noise, two axles over every joint"""
    L = secs(8.172)
    t = tt(L)
    y = p['a'] * unit(circ_noise(L, r, p['lo'] * .6, p['lo'] * 3)) * .3 + p['b'] * unit(circ_noise(L, r, p['mid'] * .5, p['mid'] * 2.4)) * .2 + p['c'] * unit(circ_noise(L, r, 1800, 6500)) * .1
    k = 13                                       # so many joints in one round
    env = np.zeros(L)
    for i in range(k):
        for car in (0, p['gap']):
            t0 = (i / k) * 8.172 + car
            m = secs(.35)
            f = p['cf'] * np.array([1, 1.7, 2.6, 4.2, 6.3]) * r.uniform(.96, 1.04, 5)
            z = norm(modal(m, f, p['ct'] * (f / f[0]) ** -.5, np.array([1, .8, .6, .4, .25]), r.uniform(0, TAU, 5))) + p['cn'] * noise_hit(m, r, [(150, -2), (700, 0), (3000, -5), (9000, -16)], .035, .0015) + .8 * thump(m, 110, 62, .08)
            wrap(y, z, secs(t0 % 8.172), p['cl'] * .35 * r.uniform(.8, 1.1))
            wrap(env, np.exp(-tt(secs(.4)) / .12), secs(t0 % 8.172), 1)
    y *= 1 - p['am'] * .5 + p['am'] * env / env.max()
    w = np.round(p['wf'] * 8.172) / 8.172
    return norm(y + p['wh'] * .08 * sum(g * np.sin(TAU * w * h * t + r.uniform(0, 6)) for h, g in ((1, 1), (2, .5), (3, .35), (5, .12))) * (1 + .3 * np.sin(TAU * t * 5 / 8.172)))


def circ_noise(L, r, lo, hi):
    """band of noise that closes on itself"""
    f = np.fft.rfftfreq(L, 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6)
    return np.fft.irfft(np.fft.rfft(r.normal(0, 1, L)) * np.sqrt(m), L)


# ================================================================ air, street
def slow(L, r, lo, hi):
    """slow movement that closes on itself, 0..1"""
    w = circ_noise(L, r, lo, hi)
    return (w - w.min()) / (np.ptp(w) + 1e-9)


@made('leaves_loop', 'amb', -36, 'Rustling leaves=1,Rustle=.5,Wind=.4', 'Rain,Water,Ocean,Waves,White noise,Static,Applause,Waterfall,Fire',
      dict(lo=(1500, 600, 3200), hi=(6500, 3500, 12000), gu=(.75, .3, 1), gs=(1.6, .7, 4), fl=(14, 5, 40), fd=(.5, .1, 1), gr=(.6, .05, 1.6), gf=(3600, 1800, 7000), gt=(.012, .003, .04), rate=(160, 40, 600), wi=(.5, 0, 1.6)), loop=True, br=64)
def leaves_loop(p, r):
    """gusts run through a crown: the noise swells and flutters, single leaves tick against each other, below it the wind"""
    T = 11.0
    L = secs(T)
    g = (1 - p['gu'] + p['gu'] * slow(L, r, .06, .45) ** p['gs'])
    y = np.zeros(L)
    for k in range(3):                       # three branches, each with its own flutter
        y += unit(circ_noise(L, r, p['lo'] * (.8 + .25 * k), p['hi'] * (.75 + .2 * k))) * (1 - p['fd'] + p['fd'] * 2 * slow(L, r, 2, p['fl'])) * (.4 + .6 * slow(L, r, .1, .9))
    c = int(p['rate'] * T)
    at = r.uniform(0, T, c * 3)
    at = np.sort(at[r.random(c * 3) < g[secs(1) * 0 + (at * SR).astype(int) % L] ** 1.2 * .6])
    q = norm(cloud(L + secs(.2), r, at, p['gf'], .4, p['gt'], pareto(r, len(at), 1.5, 6), 900))
    q[:secs(.2)] += q[L:]
    return norm(unit(y) * g * .3 + p['gr'] * unit(q[:L]) * .3 + p['wi'] * .3 * unit(circ_noise(L, r, 60, 330)) * g ** .7 * (.5 + slow(L, r, .3, 3)))


@made('motorway_loop', 'amb', -31, 'Traffic noise=1,Vehicle=.5,Car passing by=.6,Motor vehicle=.5', 'Ocean,Waves,Wind,Rain,Water,Waterfall,Aircraft,Train,Stream',
      dict(n=(16, 7, 34), w=(1.5, .6, 3), f=(850, 450, 1500), bw=(2.4, 1.6, 5), hi=(2600, 1200, 5000), low=(.6, .1, 1.6), bed=(.35, .1, 1), tr=(.7, 0, 1.6), en=(.35, 0, 1.2), ef=(95, 60, 170), sp=(2, 1, 5)), loop=True, br=72)
def motorway_loop(p, r):
    """ten lanes in a trench, a few hundred metres away: single cars rise out of the bed and sink back, a truck hums, tyres hiss"""
    T = 18.0
    L = secs(T)
    t = tt(L)
    y = p['bed'] * unit(circ_noise(L, r, 160, p['f'] * 1.6)) * .3 + p['low'] * unit(circ_noise(L, r, 45, 190)) * .3 * (.7 + .5 * slow(L, r, .1, 1))
    for i in range(int(p['n'])):
        t0, w, g = r.uniform(0, T), p['w'] * r.uniform(.6, 1.6), r.pareto(p['sp']) * .5 + .3
        d = (t - t0 + T / 2) % T - T / 2
        e = np.exp(-np.abs(d / w) ** 1.6)
        truck = i % 5 == 0
        f = p['f'] * r.uniform(.75, 1.3) * (.6 if truck else 1)
        z = unit(circ_noise(L, r, f / p['bw'], f * p['bw'])) * .3 * min(g, 2)
        if truck:
            fe = np.round(p['ef'] * r.uniform(.8, 1.2) * T) / T
            z += p['tr'] * sum(a * np.sin(TAU * fe * h * t + r.uniform(0, 6)) for h, a in ((1, .5), (2, .35), (3, .3), (4, .2), (6, .12))) * .5
        elif p['en']:
            fe = np.round(p['ef'] * r.uniform(1.4, 2.6) * T) / T
            z += p['en'] * .16 * sum(a * np.sin(TAU * fe * h * t + r.uniform(0, 6)) for h, a in ((1, 1), (2, .7), (4, .4)))
        y += z * e
    q = np.fft.rfft(y)
    fr = np.fft.rfftfreq(L, 1 / SR)
    return norm(np.fft.irfft(q / np.sqrt(1 + (fr / p['hi']) ** 4) * np.minimum(1, (fr / 40) ** 2), L))


@made('aircon_loop', 'amb', -36, 'Air conditioning=1,Mechanical fan=.8,Hum=.2', 'Helicopter,Aircraft,Vacuum,Ocean,Music,Vehicle,Engine,Boat,Hair dryer',
      dict(hum=(.5, .05, 1.4), h2=(.6, .1, 1.2), h3=(.4, .05, 1), fan=(1, .3, 2), lo=(180, 80, 500), hi=(1900, 800, 5000), bl=(.12, 0, .5), br=(19, 9, 34), air=(.3, 0, 1.2), rt=(.1, 0, .5)), loop=True, br=56)
def aircon_loop(p, r):
    """box on a bracket: hum of the compressor, the fan blows, sheet metal trembles a little"""
    T = 5.0
    L = secs(T)
    t = tt(L)
    y = p['fan'] * unit(circ_noise(L, r, p['lo'], p['hi'])) * .3 * (1 + p['bl'] * np.sin(TAU * np.round(p['br'] * T) / T * t)) * (1 + .12 * (slow(L, r, .2, 2) - .5))
    y += p['hum'] * .35 * (np.sin(TAU * 100 * t) + p['h2'] * np.sin(TAU * 200 * t + 1) + p['h3'] * np.sin(TAU * 300 * t + 2) + .3 * p['h3'] * np.sin(TAU * 500 * t + 3)) * (1 + .06 * np.sin(TAU * .4 * t))
    y += p['air'] * .3 * unit(circ_noise(L, r, 2500, 8000))
    c = int(100 * T)
    if p['rt'] > .01:
        q = norm(grains(L + secs(.1), np.arange(c) / 100 + r.uniform(0, .001, c), np.full(c, 1240.) * r.uniform(.97, 1.03, c), np.full(c, .006), r.uniform(.3, 1, c), r))
        q[:secs(.1)] += q[L:]
        y += p['rt'] * .5 * q[:L]
    return norm(y)


def clapper(r, p):
    """one pair of hands: hollow or flat"""
    f = p['f'] * r.uniform(.6, 1.7)
    return lambda m, q: unit(bp(white(m, q), f / p['bw'], min(f * p['bw'], 16000), 1)) * np.minimum(1, tt(m) / .0007) * 10 ** (-3 * tt(m) / (p['t'] * q.uniform(.7, 1.4)))


CL = dict(f=(1500, 800, 3000), bw=(1.9, 1.3, 4), t=(.028, .010, .07), rate=(3.9, 2.8, 5.5), jit=(.10, .02, .25))


@made('clap_group', 'crowd', -26, 'Clapping=1,Applause=.7', 'Gunshot,Typing,Fireworks,Machine gun,Cap gun,Rain,Frying,Fire', dict(CL, n=(12, 6, 26), far=(.4, .1, .9)), count=2, br=64)
def clap_group(p, r):
    """a dozen people clap, everybody at his own speed"""
    n = secs(2.6)
    y = np.zeros(n)
    for i in range(int(p['n'])):
        c, t, g = clapper(r, p), r.uniform(0, .5), 1 - p['far'] * r.random()
        end, rate = r.uniform(1.6, 2.4), p['rate'] * r.uniform(.8, 1.2)
        while t < end:
            m = secs(min(.12, p['t'] * 2))
            place(y, c(m, r), secs(t), g * r.uniform(.6, 1) * min(1, (end - t) / .5 + .2))
            t += 1 / rate * (1 + r.normal(0, p['jit']))
    return np.tanh(.9 * norm(y))


@made('crowd_applause_loop', 'crowd', -21, 'Applause=1,Clapping=.8,Crowd=.2', 'Jackhammer,Rain,Machine gun,Frying,Static,Fire,Waterfall,Helicopter', dict(CL, n1=(14, 5, 30), n2=(70, 25, 140), g2=(.6, .2, 1.4), g3=(.5, .1, 1.5), f3=(1700, 900, 3200), hub=(.3, 0, 1)), loop=True, br=88)
def crowd_applause_loop(p, r):
    """near hands one can count, a crowd behind them, and thousands as one surface"""
    T = 9.0
    L = secs(T)
    y = np.zeros((2, L))
    for ring, (k, g) in enumerate(((int(p['n1']), 1.0), (int(p['n2']), p['g2']))):
        for i in range(k):
            c, rate, a = clapper(r, p), p['rate'] * r.uniform(.8, 1.2), r.uniform(0, 1)
            m = secs(min(.12, p['t'] * 2))
            hit = [c(m, r) for _ in range(4)]
            if ring:
                hit = [lp(h, r.uniform(2500, 5500), 1) for h in hit]
            k2 = int(T * rate)
            for b in range(k2):
                q = hit[r.integers(4)] * g * r.uniform(.5, 1) * (1 if ring else r.uniform(.5, 1))
                at = secs(((b + r.normal(0, p['jit'])) / k2 * T + i * .37) % T)
                wrap(y[0], q * np.cos(a * np.pi / 2), at)
                wrap(y[1], q * np.sin(a * np.pi / 2), at)
    y = y / (np.sqrt((y ** 2).mean()) + 1e-9) * .2
    for ch in range(2):
        y[ch] += p['g3'] * .2 * unit(circ_noise(L, r, p['f3'] / 2.2, p['f3'] * 2.2)) * (1 + .5 * unit(circ_noise(L, r, 5, 40))).clip(.2) + p['hub'] * .15 * unit(circ_noise(L, r, 250, 900)) * (.6 + .6 * slow(L, r, .3, 4))
    return np.tanh(norm(y) * 1.4)


@made('rain_roof_loop', 'amb', -30, 'Rain on surface=1,Raindrop=.5,Rain=.8', 'Frog,Stream,Waterfall,Typing,Fire,Crackle,Water tap,Applause,Machine gun,Frying',
      dict(rate=(150, 50, 500), f=(420, 180, 1100), s=(.5, .2, .8), t=(.022, .008, .06), tk=(.6, .1, 1.6), tf=(3800, 2000, 7000), his=(.5, .1, 1.5), lo=(900, 400, 2500), hi=(7000, 4000, 12000), big=(.35, 0, 1)), loop=True, br=72)
def rain_roof_loop(p, r):
    """rain on the roof of a car, heard from inside: every drop is a small drum, the street hisses outside"""
    T = 7.0
    L = secs(T)
    c = int(p['rate'] * T)
    at = np.sort(r.uniform(0, T, c))
    am = pareto(r, c, 1.8, 6)
    y = norm(cloud(L + secs(.2), r, at, p['f'], p['s'], p['t'], am, 90)) + p['tk'] * norm(cloud(L + secs(.2), r, at + .0003, p['tf'], .4, .004, am * r.uniform(.3, 1, c), 1200))
    k = int(6 * T)
    y += p['big'] * norm(cloud(L + secs(.2), r, np.sort(r.uniform(0, T, k)), p['f'] * .55, .25, p['t'] * 1.8, pareto(r, k, 1.8, 3), 80))
    z = y[:L]
    z[:secs(.2)] += y[L:]
    return norm(unit(z) * .3 + p['his'] * .3 * unit(circ_noise(L, r, p['lo'], p['hi'])))


@made('air_brake', 'vehicle', -21, 'Air brake=1,Hiss=.4,Steam=.4', 'Whip,Gunshot,Spray,Whistle,Music,Arrow', dict(lo=(1300, 500, 3500), hi=(9000, 5000, 15000), at=(.006, .001, .04), d=(.42, .2, .9), t2=(.55, .3, .9), g2=(.35, 0, .9), fall=(.6, .3, 1), wh=(.15, 0, .7), wf=(2700, 1500, 5000), cl=(.4, 0, 1.2)), count=2, br=64)
def air_brake(p, r):
    """compressed air escapes from a bus, the valve closes with a second short puff"""
    n = secs(1.3)
    t = tt(n)

    def puff(d):
        e = np.minimum(1, t / p['at']) * np.exp(-(t / d) ** 1.4 * 2)
        z = unit(bp(white(n, r), p['lo'], p['hi'], 1)) * .3
        z = z * (.5 + .5 * p['fall']) + (1 - p['fall']) * lp(z, 2500, 1) * 1.5
        return (z + p['wh'] * .3 * np.sin(TAU * p['wf'] * (t - .12 * t ** 2) + 2 * unit(lp(white(n, r), 60, 1)))) * e
    y = puff(p['d'] * r.uniform(.85, 1.15))
    place(y, puff(p['d'] * .3)[:n - secs(p['t2'])], secs(p['t2']), p['g2'])
    y += p['cl'] * .3 * noise_hit(n, r, [(300, -3), (1200, 0), (5000, -8)], .012, .0004)
    return norm(y)


# ================================================================ birds of the boulevard
@made('bird_5', 'animal', -34, 'Coo=1,Pigeon=1,Bird=.4', 'Theremin,Music,Owl,Speech,Whistle,Flute,Synthesizer', dict(f=(560, 380, 760), br=(.35, .05, 1.2), h2=(.25, .02, .8), am=(.35, 0, .9), ar=(22, 12, 40), up=(1.12, 1, 1.35), gap=(.24, .12, .5)), br=56)
def bird_5(p, r):
    """laughing dove: a low rolling coo of five notes"""
    n = secs(2.2)
    y = np.zeros(n)
    q = 0
    for d, k, g in ((.17, .94, .6), (.15, 1, .8), (.30, p['up'], 1), (.17, 1.02, .8), (.24, .92, .6)):
        m = secs(d)
        u = np.linspace(0, 1, m)
        f = p['f'] * k * (1 + .10 * np.sin(np.pi * u) - .05 * u)
        ph = TAU * np.cumsum(f) / SR
        e = np.sin(np.pi * u) ** .6 * (1 - p['am'] * .5 + p['am'] * .5 * np.sin(TAU * p['ar'] * u * d))
        z = np.sin(ph) + p['h2'] * np.sin(2 * ph + .6) + p['h2'] ** 2 * np.sin(3 * ph) + p['br'] * .5 * unit(bp(white(m, r), p['f'] * .8, p['f'] * 2.6, 1))
        place(y, z * e, secs(q), g)
        q += d + p['gap'] * .35
    return norm(y)


@made('bird_6', 'animal', -33, 'Caw=1,Crow=1', 'Fart,Dog,Quack,Speech,Goose,Music,Duck,Frog,Toot', dict(f0=(480, 260, 760), F1=(1250, 800, 1900), F2=(2100, 1600, 3400), bw=(300, 120, 700), nz=(.7, .1, 2), ro=(.6, .1, 1.4), rf=(78, 40, 160), d=(.30, .18, .5), n=(3, 2, 4), gap=(.32, .18, .6), dn=(.86, .7, 1)), br=56)
def bird_6(p, r):
    """hooded crow: three hoarse calls"""
    n = secs(2.4)
    y = np.zeros(n)
    t0 = 0
    for i in range(int(p['n'])):
        d = p['d'] * r.uniform(.85, 1.15)
        m = secs(d)
        u = np.linspace(0, 1, m)
        f = p['f0'] * r.uniform(.96, 1.04) * np.interp(u, [0, .15, .6, 1], [.88, 1.06, 1, p['dn']]) * (1 + .02 * unit(lp(white(m, r), 90, 1)))
        s = dsp.saw(f) * (1 - p['ro'] * .4 + p['ro'] * .4 * np.sin(TAU * p['rf'] * tt(m) + 2 * unit(lp(white(m, r), 40, 1)))) + p['nz'] * unit(hp(white(m, r), 700, 1)) * .4
        z = sum(g * dsp.reson(s, fq, fq / p['bw']) for fq, g in ((p['F1'], 1), (p['F2'], .7), (p['F2'] * 1.7, .3)))
        place(y, norm(hp(z, 500, 2)) * np.interp(u, [0, .08, .6, 1], [0, 1, .8, 0]), secs(t0), r.uniform(.8, 1))
        t0 += d + p['gap'] * r.uniform(.8, 1.2)
        if t0 > 1.8:
            break
    return np.tanh(1.3 * norm(y))


# ================================================================ building site, heard over two streets
@made('site_1', 'amb', -31, 'Hammer=1,Clang=.3,Tools=.4', 'Music,Bell,Gunshot,Church bell,Cowbell,Telephone', dict(n=(6, 3, 9), gap=(.42, .28, .65), lo=(430, 200, 1000), hi=(5200, 2500, 8000), t1=(.12, .04, .35), ck=(.8, .2, 1.8), th=(.6, .1, 1.4)), br=56)
def site_1(p, r):
    """hammer on formwork"""
    n = secs(3.6)
    y = np.zeros(n)
    t = 0
    f = fx.plate_modes(r, 26, p['lo'], p['hi'], 1.4)
    for i in range(int(p['n'])):
        m = n - secs(t)
        if m < secs(.3):
            break
        a = (f / p['lo']) ** -.4 * r.exponential(1, 26)
        place(y, norm(modal(m, f, p['t1'] * (f / p['lo']) ** -.6, a, r.uniform(0, TAU, 26))) + p['ck'] * noise_hit(m, r, [(300, -4), (1500, 0), (6000, -4)], .012, .0004) + p['th'] * thump(m, 210, 110, .06, .01), secs(t), r.uniform(.6, 1))
        t += p['gap'] * r.uniform(.85, 1.15)
    return np.tanh(1.2 * norm(y))


@made('site_2', 'amb', -31, 'Power tool=1,Sawing=.7,Drill=.4,Tools=.3', 'Music,Steam whistle,Whistle,Siren,Aircraft,Vehicle,Mosquito', dict(f=(190, 110, 380), dr=(1.8, .8, 5), lo=(1800, 900, 3500), hi=(7000, 4000, 12000), nz=(1, .3, 2.5), dip=(.18, .05, .4), rg=(.35, 0, 1), rt=(31, 14, 60)), br=64)
def site_2(p, r):
    """circular saw goes through a board: free, under load, free"""
    n = secs(3.0)
    t = tt(n)
    load = np.interp(t, [0, .5, .75, 2.1, 2.3, 3], [0, 0, 1, 1, 0, 0])
    f = p['f'] * np.interp(t, [0, .35, 2.45, 3], [.35, 1, 1, .4]) * (1 - p['dip'] * load) * (1 + .01 * unit(lp(white(n, r), 12, 1)))
    ph = TAU * np.cumsum(f) / SR
    y = np.tanh(p['dr'] * .4 * sum(a * np.sin(h * ph + q) for h, a, q in zip((1, 2, 3, 5, 8, 13), (1, .8, .6, .4, .3, .2), r.uniform(0, 6, 6))))
    z = unit(bp(white(n, r), p['lo'], p['hi'], 1)) * .4 * (1 + p['rg'] * np.sin(TAU * p['rt'] * t + 3 * unit(lp(white(n, r), 9, 1))))
    return norm((y * .5 + p['nz'] * z * (.18 + .82 * load)) * np.interp(t, [0, .25, 2.5, 3], [0, 1, .8, 0]))


@made('site_4', 'amb', -31, 'Clatter=.8,Clang=.5,Wood=.5,Smash=.3,Thump=.3', 'Music,Marimba,Wood block,Drum,Percussion,Gunshot', dict(n=(7, 4, 14), sp=(.09, .04, .2), f=(330, 160, 700), t=(.05, .02, .12), nz=(.8, .2, 2), th=(.8, .2, 1.6), inh=(.4, .1, .9)), br=56)
def site_4(p, r):
    """planks and pipes are thrown on a heap"""
    n = secs(1.8)
    y = np.zeros(n)
    t = 0
    for i in range(int(p['n'])):
        m = n - secs(t)
        k = 14
        f = p['f'] * r.uniform(.7, 1.5) * np.cumprod(np.concatenate([[1], 1 + p['inh'] * r.uniform(.2, 1.4, k - 1)])).clip(0, 40)
        f = f[f < 9000]
        place(y, norm(modal(m, f, p['t'] * (f / f[0]) ** -.4 * r.uniform(.6, 1.3, len(f)), (f / f[0]) ** -.45 * r.exponential(1, len(f)), r.uniform(0, TAU, len(f)))) + p['nz'] * noise_hit(m, r, [(200, -3), (900, 0), (4000, -6), (10000, -16)], .03, .0008) + p['th'] * thump(m, 150, 80, .06, .012), secs(t), r.uniform(.4, 1))
        t += r.exponential(p['sp']) + .02
        if t > 1.3:
            break
    return np.tanh(1.3 * norm(y))


# ================================================================ fire, wood, tyre, far shot, camera
@made('fire_loop', 'impact', -26, 'Fire=1,Crackle=.5', 'Rain,Applause,Machine gun,Fireworks,Typing,Static,Water,Frying,Gunshot', dict(rate=(26, 8, 90), f=(2600, 1200, 6000), s=(.6, .3, .9), t=(.006, .002, .02), cr=(.6, .15, 1.6), ro=(1, .3, 2), rlo=(60, 35, 140), rhi=(520, 220, 1400), fl=(7, 3, 16), hs=(.25, .02, .9)), loop=True, br=72)
def fire_loop(p, r):
    """flames breathe low and flutter, wood snaps now and then"""
    T = 8.0
    L = secs(T)
    c = int(p['rate'] * T)
    at = np.sort((np.repeat(r.uniform(0, T, c // 3 + 1), 3)[:c] + r.exponential(.03, c)) % T)
    q = norm(cloud(L + secs(.1), r, at, p['f'], p['s'], p['t'], pareto(r, c, 1.2, 14), 300))
    z = q[:L]
    z[:secs(.1)] += q[L:]
    return norm(p['ro'] * .3 * unit(circ_noise(L, r, p['rlo'], p['rhi'])) * (.35 + 1.1 * slow(L, r, 1, p['fl'])) + p['cr'] * .8 * z + p['hs'] * .2 * unit(circ_noise(L, r, 1500, 7000)) * (.4 + .8 * slow(L, r, .6, 6)))


@made('wood_break', 'impact', -18, 'Crack=.8,Breaking=.6,Wood=.6,Smash=.4,Snap=.4', 'Music,Gunshot,Drum,Wood block,Typing,Cap gun', dict(n=(26, 8, 70), sp=(.05, .015, .14), f=(900, 400, 2200), t=(.014, .005, .04), th=(.8, .2, 1.8), ck=(1, .3, 2.2), nz=(.5, .1, 1.4), t2=(.16, .06, .35)), count=1, br=64)
def wood_break(p, r):
    """a slat gives way: one hard crack, fibres tear, the pieces drop"""
    n = secs(.95)
    c = int(p['n'])
    at = np.concatenate([[0], r.exponential(p['sp'], c - 1)])
    am = np.concatenate([[3], pareto(r, c - 1, 1.6, 5) * np.exp(-at[1:] / (p['sp'] * 3))])
    y = norm(fx.crunch(n, r, at, am, p['f'] * .35, p['f'] * 6, 7, (p['t'] * .4, p['t'] * 2), -.3)) + p['ck'] * noise_hit(n, r, [(250, -3), (1200, 0), (5000, -2), (12000, -9)], .016, .0002) + p['th'] * np.pad(thump(secs(.3), 240, 110, .06, .01, 1.4), (0, n - secs(.3)))
    y += p['nz'] * .4 * unit(bp(white(n, r), 900, 6000, 1)) * 10 ** (-3 * tt(n) / p['t2']) * dsp.bumps(n, r, 90, 1.5)
    for k in range(3):
        t0 = .28 + .11 * k + r.uniform(0, .04)
        place(y, .4 * norm(modal(n - secs(t0), p['f'] * np.array([.6, 1.1, 1.9, 3.1]) * r.uniform(.8, 1.2), .03, np.array([1, .7, .4, .2]))) + .2 * noise_hit(n - secs(t0), r, [(400, 0), (2500, -4)], .01), secs(t0), .7 ** k)
    return np.tanh(1.5 * norm(y))


@made('tyre_burst', 'impact', -13, 'Burst=1,Explosion=.4,Gunshot=.3,Hiss=.3,Bang=.4', 'Music,Drum,Fireworks,Whip,Drip', dict(BL, a0=(.7, .1, 2), a2=(1, .3, 2), a3=(.9, .2, 2), T=(.5, .2, 1.2), ck=(1.5, .5, 3), db=(.05, 0, .3), hs=(.5, .1, 1.4), hd=(.5, .2, 1), fp=(.5, 0, 1.2)), br=72)
def tyre_burst(p, r):
    """bang, the air rushes out, the rubber flaps"""
    y = blast(p, r, 1.5, .6)
    n = len(y)
    t = tt(n)
    y = norm(y) + p['hs'] * .3 * unit(bp(white(n, r), 1800, 9000, 1)) * np.minimum(1, t / .02) * np.exp(-t / p['hd'] * 2.5)
    for k in range(6):
        t0 = .12 + k * .085 * r.uniform(.9, 1.1)
        m = n - secs(t0)
        place(y, unit(bp(white(m, r), 180, 1400, 1)) * .3 * 10 ** (-3 * tt(m) / .035), secs(t0), p['fp'] * .8 ** k)
    return np.tanh(1.3 * norm(y))


@made('shot_far', 'gun', -24, 'Gunshot=1,Artillery=.3,Explosion=.3', 'Music,Arrow,Door,Wind,Drum,Whoosh,Sound effect', dict(BL, a0=(.5, .1, 1.5), a1=(1, .3, 2), a2=(1, .3, 2), a3=(.3, .05, 1), T=(.7, .3, 1.6), at=(.003, .0005, .012), ck=(.5, 0, 1.5), db=(0, 0, .02), e1=(.5, .1, .9), e2=(.17, .08, .4), lpf=(3200, 1200, 8000)), count=2, br=64)
def shot_far(p, r):
    """a shot some streets away: dull crack, then the fronts throw it back"""
    y = blast(p, r, 2.0, .7)
    d, g = p['e2'], p['e1']
    z = y.copy()
    for _ in range(5):
        place(y, lp(z[:len(y) - secs(d)], p['lpf'] * .6, 1), secs(d), g)
        d += p['e2'] * r.uniform(.6, 1.3)
        g *= p['e1']
        if d > 1.4:
            break
    return norm(lp(y, p['lpf'], 1))


@made('camera_shutter', 'foley', -28, 'Single-lens reflex=1,Camera=1', 'Gunshot,Music,Typing,Door,Cap gun', dict(gap=(.075, .04, .16), f=(2300, 1100, 4500), t=(.010, .004, .03), nz=(.9, .3, 2), wh=(.3, 0, 1), th=(.4, .05, 1)), br=56)
def camera_shutter(p, r):
    """mirror up, shutter, mirror down"""
    n = secs(.42)
    y = np.zeros(n)
    for t0, g, k in ((0, .8, 1), (.012, .5, 1.5), (p['gap'], 1, 1.15), (p['gap'] + .014, .6, .8)):
        m = n - secs(t0)
        place(y, norm(modal(m, p['f'] * k * np.array([1, 1.6, 2.4, 3.5]), p['t'], np.array([1, .8, .5, .3]), r.uniform(0, TAU, 4))) * .6 + p['nz'] * noise_hit(m, r, [(700, -5), (3000, 0), (9000, -2), (15000, -8)], .007, .0002) + p['th'] * thump(m, 330, 190, .018, .005), secs(t0), g)
    e = seg([(0, 0), (.01, 1), (p['gap'], 1), (p['gap'] + .05, 0), (.42, 0)], n)
    return np.tanh(1.3 * norm(y + p['wh'] * .15 * unit(bp(white(n, r), 2500, 9000, 1)) * e))


K.found(
    metal_clang=dict(lo=627.0, hi=6510.0, k=44.0, t0=0.12, t1=0.378, tilt=0.0374, ck=0.454, th=0.249, b=2.81, bt=0.0874, bg=0.414),
    barrier_hit=dict(lo=282.0, hi=4030.0, k=18.8, t0=0.0423, t1=0.291, tilt=-0.767, ck=1.32, th=0.144, n=7.02, sp=0.0549, dc=0.1),
    bin_hit=dict(f0=144.0, t=0.2, g=1.01, pl=0.777, pf=520.0, pt=0.0383, ck=0.586, n=8.8, sp=0.0689, gr=0.598, gn=22.7),
    explosion=dict(a0=2.0, a1=0.569, a2=0.179, a3=0.483, T=3.0, fall=0.15, at=0.000336, ro=0.527, th=0.865, ck=0.252, dn=254.0, db=0.03, sat=5.0),
    explosion_far=dict(a0=0.349, a1=0.567, a2=0.8, a3=0.0598, T=1.69, fall=0.159, at=0.0164, ro=0.492, th=2.0, ck=0.0735, dn=261.0, db=0.0685, sat=2.33),
    stun_boom=dict(a0=0.96, a1=0.3, a2=2.0, a3=1.15, T=2.0, fall=0.15, at=0.0003, ro=0.445, th=0.946, ck=1.2, dn=243.0, db=0.0673, sat=3.65),
    dog_bark=dict(f0=800.0, up=1.0, dn=0.412, d=0.164, n=0.876, ro=0.472, F1=1160.0, F2=1490.0, F3=2490.0, bw=170.0, tilt=-14.0, gap=0.501, br=0.68),
)

if __name__ == '__main__':
    K.main()
