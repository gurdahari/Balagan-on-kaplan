"""Stage 2a, the protest crowd: murmur, cheers, boo, applause, whistles + horns, and rhythmic chants.

All rhythmic material (chants here, drum loops in protest_drums.py) shares one grid: 125 bpm, 4 bars = 7.68 s,
so any chant can be started together with any drum loop and stays locked.
"""
import sys

import numpy as np

import dsp
import fx
import voice as vc
from bank import loop_len, put, write_index
from dsp import SR, TAU, bp, cconv, cyc, dec, eq, fade, haas, hp, lp, norm, pan, place, reson, rlfo, rng, seg, shaped, tt, unit, wrap
from voice import FS

BEAT = .48
L4 = loop_len(16 * BEAT)            # 4 bars
SOUNDS = {}
CHANT_EQ = (None, -34, -20, -8.5, -3.6, -4.8, -9.5, -18, -30, -44)


def sound(fn):
    SOUNDS[fn.__name__] = fn
    return fn


def plaza_ir(ch=1, rt=1.7, key='plaza', wide=.16):
    """open square between glass towers"""
    return dsp.reverb_ir({125: rt, 500: rt, 1000: rt * .95, 2000: rt * .75, 5000: rt * .4}, rng('ir', key), pre=.02, build=.06, er=10,
                         er_len=wide, er_gain=.8, hi=5200, lo=160, ch=ch)


def up_ring(x):
    """periodic 22.05 -> 44.1 kHz"""
    n = x.shape[-1]
    X = np.fft.rfft(x, axis=-1)
    Y = np.zeros(X.shape[:-1] + (n + 1,), complex)
    Y[..., :X.shape[-1]] = X
    return np.fft.irfft(Y, 2 * n, axis=-1) * 2


def smear(x, r, taps, sigma):
    """turn every voice into `taps` people standing around it: sparse random echoes, circular"""
    n = x.shape[-1]
    h = np.zeros(n)
    p = (np.abs(r.normal(0, sigma, taps)) * FS).astype(int)
    np.add.at(h, p % n, r.choice([-1, 1], taps) * r.uniform(.5, 1, taps))
    h /= np.sqrt(np.sum(h ** 2))
    return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(h), n)


RINGS = (  # share of people, delay range s, low-pass Hz, level, reverb send, smear taps
    ('near', .27, (.000, .018), 6500, .95, .22, 1, .02),
    ('mid', .38, (.010, .048), 3700, .85, .50, 4, .016),
    ('far', .35, (.028, .090), 2200, .70, 1.00, 12, .030))
LAG = .030                          # mean arrival delay, taken off so that the chant sits on the drum grid


def chant(key, events, n=66, spread=.018, sing=None, breathers=.12, extra=None, effort=1.0, target=CHANT_EQ, bed_db=-18, wet=.55):
    """events: [(phonemes, beat, vowel seconds, semitones, fall)] over 16 beats, performed by n people"""
    r = rng('chant', key)
    N = L4 // 2
    ring = {k[0]: np.zeros(N) for k in RINGS}
    shares = np.cumsum([k[1] for k in RINGS])
    for i in range(n):
        p = vc.person(r)
        g = RINGS[int(np.searchsorted(shares, (i + .5) / n))]
        bias = r.normal(0, .015) + r.uniform(*g[2]) - LAG
        lvl = r.lognormal(0, .35)
        sp = r.integers(125, 165)
        if sing:                                   # sung: everybody aims at the same notes, in their own octave
            base = sing * (1 if p['sex'] == 'm' else 2) * (.5 if p['sex'] == 'm' and r.random() < .18 else 1)
            f0 = base * 2 ** (r.normal(0, .32) / 12)
        else:
            f0 = p['f0']
        skip = -1
        for ph, beat, dur, st, fall in events:
            bar = int(beat // 4)
            if skip == bar or (r.random() < breathers / 4 and beat > 0):
                skip = bar
                continue
            d = vc.analyse(ph, p['variant'], sp, p['pitch'])
            y, on = vc.syllable(d, dur * r.uniform(.88, 1.15), f0 * 2 ** ((st + r.normal(0, .35)) / 12), r, p['formant'], effort * r.uniform(.8, 1.15),
                                p['breath'], scoop=r.uniform(1.0, 4.0), fall=fall * r.uniform(.6, 1.3), vib=(.25 if sing else 0) * r.random())
            if p['rough']:
                y = y * (1 - .35 * (.5 + .5 * np.sin(TAU * r.uniform(28, 70) * np.arange(len(y)) / FS + r.uniform(0, 6))))
            t = beat * BEAT + bias + r.normal(0, spread)
            wrap(ring[g[0]], y / (np.std(y) * 6 + 1e-9), int(t * FS) - on, lvl * r.uniform(.8, 1.1))
    out = np.zeros(L4)
    ir = plaza_ir(key='chant', rt=1.25, wide=.11)
    for name, _, _, fc, lv, send, taps, sg_ in RINGS:
        x = ring[name] / np.sqrt(max(n * RINGS[0][1], 1))
        if taps > 1:
            x = smear(x, r, taps, sg_)
        x = up_ring(x)
        x = cyc(lambda s: lp(s, fc, 1), x)
        out += lv * (x * (1 - .35 * send) + send * wet * cconv(x, ir))
    out = unit(out)
    if extra is not None:
        out = out + extra(r)
    out = out + dsp.undb(bed_db) * unit(murmur_ring(key, L4, 40))
    env = follow_ring(out)
    out = out * (np.maximum(env, 1e-3) ** -.22)     # gentle levelling, like a phone recording of a rally
    return dsp.tone_match(out, target, 8, loop=True)


def follow_ring(x):
    return cyc(lambda s: dsp.follow(s, .01, .25), x)


# ---------------------------------------------------------------- babble
CONS = ['b', 'g', 'd', 'v', 'z', 'X', 't', 'j', 'k', 'l', 'm', 'n', 's', 'p', 'f', 'ts', 'Q"', 'S', 'h', '']
VOW = ['a', 'e', 'i', 'o', 'u']


def gibberish(r, words):
    """meaningless Hebrew-sounding words, never real sentences"""
    out = []
    for w in range(words):
        k = r.choice([1, 2, 2, 3, 3, 4])
        s = ''
        for i in range(k):
            c = CONS[r.integers(len(CONS))]
            v = VOW[r.choice(5, p=[.34, .24, .16, .16, .10])]
            s += c + ("'" if i == k - 1 else '') + v
        if r.random() < .4:
            s += CONS[r.integers(3, 12)]
        out.append(s)
        if r.random() < .14:
            out.append('_:')
    return '[[' + ' '.join(out) + ']]'


_mr = {}
_ln = []


def babble_lines(n=26):
    """long gibberish monologues with human intonation, shared by every murmur bed (cached between runs)"""
    if _ln:
        return _ln
    import os
    path = os.path.join(vc.TTS, f'lines_v2_{n}.npz')
    if not os.path.exists(path):
        out = {}
        for i in range(n):
            r = rng('line', i)
            var = (vc.MEN if i % 2 == 0 else vc.WOMEN)[i // 2 % 10]
            x = vc.say(gibberish(r, 13), 'he', var, r.integers(140, 205), r.integers(25, 80))
            out[f'l{i:02d}'] = vc.natural(x, r, r.uniform(.95, 1.35), r.uniform(.94, 1.06), r.uniform(.8, 1.4)).astype('f4')
        np.savez(path, **out)
    z = np.load(path)
    _ln.extend(z[k].astype(float) for k in sorted(z.files))
    return _ln


def murmur_ring(key, L, people=80):
    """mono babble of `people` voices, one circular period"""
    k = (key, L, people)
    if k in _mr:
        return _mr[k]
    r = rng('murmur', key)
    out = np.zeros(L)
    lines = babble_lines()
    for i in range(people):
        x = lines[r.integers(len(lines))]
        x = dsp.sg.resample_poly(x, 2 * r.integers(88, 116), 100)      # 44.1 kHz, individual size and pitch
        x = np.roll(x, r.integers(0, len(x)))
        x = lp(x, r.uniform(900, 3600), 1)
        t0, g, sd = r.integers(0, L), r.lognormal(0, .45), np.std(x) + 1e-9
        while True:                                # keep talking until the loop is full
            y = fade(x[:L], .02, .05)
            wrap(out, y / sd, t0, g)
            t0 += len(y) + r.integers(4000, 40000)
            if r.random() < len(y) / L:
                break
    _mr[k] = out
    return out


# ---------------------------------------------------------------- claps, whistles, fan horns
def clap_grains(r, st, amp, L, ring=True):
    """hand claps: cupped to flat palms, 4 short modes and a noise tick each"""
    m = len(st)
    base = r.choice([780, 1050, 1400, 1900, 2400], m, p=[.2, .27, .25, .18, .10]) * r.uniform(.85, 1.18, m)
    k = np.array([1, 1.37, 1.93, 2.9, 4.3])
    f = (base[:, None] * k * r.uniform(.93, 1.07, (m, 5))).ravel()
    a = (amp[:, None] * np.array([1, .8, .6, .4, .22]) * r.uniform(.6, 1.2, (m, 5))).ravel()
    t = np.repeat(st, 5) + r.uniform(0, .0009, m * 5)
    return fx.grains(L, t, f, r.uniform(.010, .024, m * 5), a, r, att=.0003, ring=ring)


def pea_whistle(dur, f, r, trill=42, depth=.55):
    n = secs_(dur)
    t = tt(n)
    tr = np.sin(TAU * np.cumsum(trill * (1 + .06 * lp(r.standard_normal(n), 8, 1) * 20)) / SR)
    blow = seg([(0, 0), (.025, 1), (max(dur - .06, .03), .92), (dur, 0)], n)
    fm = f * (1 + .020 * tr + .004 * lp(r.standard_normal(n), 30, 1) * 12) * (.955 + .045 * blow)
    ph = dsp.phase(fm)
    a = blow * (1 - depth * (.5 - .5 * tr) ** 1.5)
    y = a * (np.sin(ph) + .55 * np.sin(1.043 * ph + .4) + .06 * np.sin(2 * ph))
    nz = reson(r.standard_normal(n), f, 5) + .25 * bp(r.standard_normal(n), 2000, 9000, 1)
    return y + .55 * nz * a


def finger_whistle(r, f=1900, kind=None):
    kind = kind if kind is not None else r.integers(3)
    if kind == 0:
        d, p = r.uniform(.45, .7), [(0, 1), (.35, 1.55), (.6, 1.45), (1, .95)]
    elif kind == 1:
        d, p = r.uniform(.3, .45), [(0, .9), (.2, 1.3), (1, 1.36)]
    else:
        d, p = r.uniform(.5, .9), [(0, 1.2), (.15, 1.5), (.45, 1.05), (.6, 1.08), (.85, 1.7), (1, 1.5)]
    y = fx.chirp(d, [(a, f * b) for a, b in p], [(0, 0), (.08, 1), (.8, .9), (1, 0)], (1, .10, .03), r, .004)
    return y + .06 * reson(r.standard_normal(len(y)), f * 1.3, 2) * np.sin(np.linspace(0, np.pi, len(y)))


def fan_horn(dur, f, r, reed=.32):
    """plastic stadium horn: buzzing lips, slow pitch drift"""
    n = secs_(dur)
    u = f * (1 + .012 * lp(r.standard_normal(n), 3, 1) * 40) * np.interp(tt(n), [0, .06, dur - .08, dur], [.90, 1, 1, .94])
    y = dsp.pulse(u, pw=reed)
    y = 1.0 * reson(y, f * 2, 2) + .9 * reson(y, 640, 1.8) + .7 * reson(y, 1150, 2) + .3 * reson(y, 2300, 2) + .25 * lp(y, 900, 2)
    e = seg([(0, 0), (.05, .9), (.2, 1), (dur - .07, .9), (dur, 0)], n) * (1 + .06 * np.sin(TAU * 23 * tt(n)))
    return unit(y) * .3 * e


def secs_(t):
    return dsp.secs(t)


# ================================================================ the loops
@sound
def crowd_murmur_loop():
    """a few hundred people waiting: stereo babble in three distances, a couple of nearer voices, plaza reverb"""
    r = rng('crowd-murmur')
    L = loop_len(14.0)
    y = np.zeros((2, L))
    for i in range(6):
        y += pan(unit(murmur_ring(f'm{i}', L, 34)), -1 + 2 * i / 5) * .55
    near = np.zeros((2, L))
    for i in range(9):                             # recognisable as people, not as words
        x = vc.say(gibberish(r, r.integers(3, 8)), 'he', (vc.MEN if i % 2 else vc.WOMEN)[r.integers(10)], r.integers(150, 200), r.integers(30, 75))
        x = vc.up2(vc.natural(x, r, r.uniform(1.0, 1.5), 1.0, 1.5))
        wrap(near, haas(lp(x / np.std(x), 2600, 2), r.uniform(-.9, .9)), r.integers(0, L), r.uniform(.20, .38))
    ir = plaza_ir(2, 1.8, 'murmur')
    y = .6 * y + near * .7 + .8 * cconv(y + near, ir)
    y *= 1 + .10 * rlfo(L, r, .5)
    y = y + .05 * np.std(y) * shaped(L, r, [(60, 0), (200, -4), (900, -12), (4000, -30)], 2)
    y = dsp.tone_match(y, (None, -22, -14, -7.5, -3.8, -5.5, -10.5, -19, -31, -45), 8, loop=True)
    put('crowd_murmur_loop', y, 'crowd', -27, loop=True, br=96, file_lufs=-18)


@sound
def crowd_clap_loop():
    r = rng('clapping')
    L = loop_len(7.68)
    dur = L / SR
    st, am = [], []
    for i in range(95):
        rate = r.normal(4.1, .45)
        m = max(8, round(rate * dur))
        per = dur / m
        t = (np.arange(m) + r.random()) * per + r.normal(0, .012, m)
        on = 1 if r.random() < .75 else (np.sin(TAU * (np.arange(m) / m + r.random())) > -.3)
        st.append(t % dur)
        am.append(np.full(m, r.lognormal(0, .4) * (2.3 if i < 9 else .9 if i < 30 else .34)) * r.uniform(.6, 1.15, m) * on)
    y = clap_grains(r, np.concatenate(st), np.concatenate(am), L)
    far = clap_grains(r, r.random(3600) * dur, r.lognormal(-1.6, .5, 3600), L)
    y = unit(y) + .34 * unit(cyc(lambda s: lp(s, 2600, 1), far))
    y = 1.0 * y + .42 * cconv(y, plaza_ir(key='clap', rt=1.2))
    y = unit(y) + .12 * unit(murmur_ring('clapbed', L, 40))
    y = dsp.tone_match(y, (None, -34, -25, -15, -8.5, -4.5, -4.5, -9, -17, -27), 9, loop=True)
    put('crowd_clap_loop', y, 'crowd', -23, loop=True, br=64, file_lufs=-16.5)


@sound
def crowd_horns_loop():
    """layer: whistles and plastic horns scattered over a square, no beat"""
    r = rng('horns-layer')
    L = loop_len(12.0)
    dry, far = np.zeros(L), np.zeros(L)
    t = .3
    while t < L / SR - .1:
        k = r.choice(4, p=[.40, .32, .18, .10])
        if k == 0:
            y = pea_whistle(r.choice([.16, .30, .5, .8]), r.uniform(2700, 3500), r, r.uniform(34, 52)) * .60
            if r.random() < .55:
                y = np.concatenate([y, np.zeros(2200), y])
        elif k == 1:
            y = finger_whistle(r, r.uniform(1500, 2200)) * .62
        elif k == 2:
            y = fan_horn(r.uniform(.3, .9), r.choice([233, 262, 311, 349]) * r.uniform(.97, 1.03), r) * .75
        else:
            f = r.uniform(.96, 1.04)
            y = np.tile(np.concatenate([fan_horn(.16, 415 * f, r, .22), np.zeros(1600)]), r.integers(2, 5)) * .6
        near = r.random() < .3
        d = r.uniform(.3, 1)
        wrap(dry, lp(y, 7000 if near else 3400, 1), dsp.secs(t), (.60 if near else .32) * d)
        wrap(far, y, dsp.secs(t), .5 * d)
        t += r.exponential(.27) + .04
    y = dry + 1.0 * cconv(far, plaza_ir(key='horns', rt=2.0))
    y = unit(y) + .10 * unit(murmur_ring('hornbed', L, 40))
    y *= follow_ring(y) ** -.45
    put('crowd_horns_loop', y, 'crowd', -23, loop=True, br=64, file_lufs=-17)


def exclaim(key, dur, n, menu, onset, length, f0m, f0f, glide, effort, formant=1.0, fall=3.0, breath=.1):
    """many people calling out at slightly different moments -> (near, far) one-shots at 44.1 kHz"""
    r = rng('exclaim', key)
    N = int(dur * FS)
    near, far = np.zeros(N), np.zeros(N)
    for i in range(n):
        p = vc.person(r)
        for _ in range(r.integers(1, 3)):
            ph = menu[r.choice(len(menu), p=np.array([m[1] for m in menu]) / sum(m[1] for m in menu))]
            f = r.normal(*f0m) if p['sex'] == 'm' else r.normal(*f0f)
            if len(ph) > 2:
                f *= ph[2]
            d = vc.analyse(ph[0], p['variant'], r.integers(110, 150), p['pitch'])
            y, on = vc.syllable(d, r.uniform(*length), float(np.clip(f, 95, 820)), r, p['formant'] * formant, effort * r.uniform(.7, 1.2), p['breath'] + breath,
                                scoop=r.uniform(1, 6), fall=fall * r.uniform(.4, 1.6), glide=r.uniform(*glide), vib=.5 * r.random())
            if p['rough']:
                y = y * (1 - .4 * (.5 + .5 * np.sin(TAU * r.uniform(30, 75) * np.arange(len(y)) / FS)))
            t = onset(r)
            place(near if i < n * .25 else far, y / (np.std(y) * 6 + 1e-9), int(t * FS) - on, r.lognormal(0, .4))
    return vc.up2(near), vc.up2(far)


def roar(n, r, formants, env):
    """thousands far away: noise shaped by an average open vowel, slowly boiling"""
    x = sum(g * reson(dsp.white(n, r), f, q) for f, q, g in formants)
    m = 1 + .25 * unit(lp(dsp.white(n, r), 6, 2)) + .12 * unit(lp(dsp.white(n, r), 25, 2))
    return unit(x) * m * env


def swell(key, near, far, roar_, extra, target, tail=1.2, wet=.85, taps=14):
    r = rng('swell', key)
    n = len(near)
    h = np.zeros(secs_(.22))
    p = (np.abs(r.normal(0, .06, taps)) * SR).astype(int) % len(h)
    np.add.at(h, p, r.choice([-1, 1], taps) * r.uniform(.5, 1, taps))
    h /= np.sqrt(np.sum(h ** 2))
    fr = dsp.sg.oaconvolve(lp(far, 2600, 1), h)[:n]
    dry = .75 * near / (np.std(near) + 1e-9) + .85 * fr / (np.std(fr) + 1e-9) + .45 * roar_ + extra
    ir = plaza_ir(key='swell' + key, rt=1.7)
    y = np.pad(.7 * dry, (0, secs_(tail)))
    y += wet * dsp.conv(dry, ir)[:len(y)]
    y = dsp.tone_match(y, target, 8)
    y = dsp.compress(norm(y), -16, 2.0, .02, .25, 8)
    return fade(y, .01, tail * .9)


def cheer(key, dur, peak, n, target):
    r = rng('cheer', key)
    N = int(dur * FS) * 2
    t = tt(N)
    env = np.interp(t, [0, peak * .45, peak, dur * .6, dur], [.03, .45, 1, .62, .05]) ** 1.1
    menu = [("h'ej", 3), ("j'e:", 3), ("w'u:", 3, 1.35), ("'a:", 2), ("w'o:", 2), ("w'u:", .8, 1.9)]
    near, far = exclaim(key, dur, n, menu, lambda q: float(np.clip(q.gamma(3.2, peak / 3.2), 0, dur * .72)), (.35, 1.25), (262, 48), (430, 75), (-1.5, 4.0), 1.0, fall=5)
    rr = roar(N, r, ((520, 1.6, 1), (950, 1.8, .9), (1500, 2, .5), (2700, 2.5, .3)), env)
    ex = np.zeros(N)
    m = int(dur * 190)
    st = r.beta(1.6, 1.5, m) * dur * .95
    ex += .30 * unit(clap_grains(r, st, r.lognormal(0, .6, m) * np.interp(st, t[::500], env[::500]), N, False)) * (.3 + .7 * env)
    for _ in range(int(dur * 2.2)):
        a = float(np.clip(r.gamma(3.5, peak / 3), .15, dur * .75))
        w = finger_whistle(r, r.uniform(1500, 2300)) if r.random() < .65 else pea_whistle(r.uniform(.25, .7), r.uniform(2800, 3500), r)
        place(ex, lp(w, 5000, 1), secs_(a), r.uniform(.25, .75))
    return swell(key, near * 1.0, far, rr, ex, target)


@sound
def crowd_cheer_1():
    y = cheer('cheer1', 3.6, .75, 92, (None, -30, -19, -9.5, -4.6, -4.2, -7.5, -14, -24, -36))
    put('crowd_cheer_1', y, 'crowd', -17, br=64, cap_m=-11)


@sound
def crowd_cheer_2():
    """longer, slower build: somebody just stepped on the stage"""
    y = cheer('cheer2', 5.2, 1.9, 110, (None, -30, -18, -9, -4.4, -4.4, -8, -14.5, -25, -37))
    put('crowd_cheer_2', y, 'crowd', -17, br=64, cap_m=-11)


@sound
def crowd_boo():
    dur = 4.0
    r = rng('boo')
    N = int(dur * FS) * 2
    t = tt(N)
    env = np.interp(t, [0, .5, 1.1, 2.8, dur], [.04, .7, 1, .75, .04])
    near, far = exclaim('boo', dur, 88, [("b'u:", 5), ("'u:", 2), ("b'o:", .5)], lambda q: float(np.clip(q.gamma(2.2, .33), 0, 2.2)), (.9, 2.1),
                        (158, 24), (246, 32), (-4.5, -.5), .45, .97, fall=4)
    rr = roar(N, r, ((330, 2.2, 1), (720, 2.2, .7), (1500, 2, .12)), env)
    ex = np.zeros(N)
    for _ in range(4):
        place(ex, lp(finger_whistle(r, r.uniform(1400, 1900), 0), 4200, 1), secs_(r.uniform(.5, 2.6)), .28)
    y = swell('boo', near, far, rr, ex, (None, -26, -12, -4.6, -3.6, -8, -15, -23, -34, -46))
    put('crowd_boo', y, 'crowd', -18, br=64, cap_m=-11.5)


# ================================================================ chants (4 bars at 125 bpm)
@sound
def chant_demokratya():
    ev = [(ph, 4 * b + k, d, st + (1.0 if b == 3 else 0), fl) for b in range(4)
          for ph, k, d, st, fl in (("d'e", 0, .27, 0, 1.5), ("m'o", 1, .27, .7, 1.5), ("kQ\"'at", 2, .27, 2.8, 1.5), ("j'a", 3, .33, 1.2, 5))]
    put('chant_demokratya', chant('demokratya', ev, 70), 'chant', -18, loop=True, br=64, file_lufs=-15.5)


@sound
def chant_busha():
    ev = [e for b in range(8) for e in (("b'u", 2 * b + 1.5, .13, -1.5, .5), ("S'a", (2 * b + 2) % 16, .42, 2.2, 4.5))]
    put('chant_busha', chant('busha', ev, 70, effort=1.1), 'chant', -18, loop=True, br=64, file_lufs=-15.5)


@sound
def chant_bchirot():
    ev = [e for b in range(4) for e in (("bX'i", 4 * b + 3.5, .13, -1, .5), ("Q\"'ot", (4 * b + 4) % 16, .40, 1.8, 3), ("'aX", 4 * b + 1.5, .14, 0, .5), ("S'av", 4 * b + 2, .44, 2.8, 5))]
    put('chant_bchirot', chant('bchirot', ev, 70), 'chant', -18, loop=True, br=64, file_lufs=-15.5)


@sound
def chant_kaplan():
    """KAP-LAN, clap, clap-clap"""
    def claps(r):
        st, am = [], []
        for b in range(4):
            for k in (2, 3, 3.5):
                m = 46
                st.append((4 * b + k) * BEAT + r.normal(.03, .024, m) + r.uniform(0, .06, m) * (r.random(m) < .6))
                am.append(r.lognormal(0, .5, m))
        x = clap_grains(r, np.concatenate(st), np.concatenate(am), L4)
        x = cyc(lambda s: lp(s, 4500, 1), x)
        return 1.15 * unit(x + .8 * cconv(x, plaza_ir(key='kapclap', rt=1.2)))
    ev = [e for b in range(4) for e in (("k'ap", 4 * b, .24, 2.6, 1.5), ("l'an", 4 * b + 1, .40, .2, 5))]
    put('chant_kaplan', chant('kaplan', ev, 70, extra=claps, target=(None, -34, -20, -9, -4.2, -4.4, -8, -15.5, -27, -41)), 'chant', -18, loop=True, br=64, file_lufs=-15.5)


@sound
def chant_oh():
    """wordless singing, original four-bar line on A G E G D / A C A G"""
    notes = [(0, 2, 0), (2, 1, -2), (3, 1, -5), (4, 2, -2), (6, 2, -7), (8, 2, 0), (10, 1, 3), (11, 1, 0), (12, 3.2, -2)]
    ev = [("'o:", b, d * BEAT * .84, st, 1.2) for b, d, st in notes]
    y = chant('oh', ev, 74, spread=.034, sing=220.0, breathers=.16, effort=.8, bed_db=-19,
              target=(None, -30, -15, -5.6, -3.4, -7.5, -14, -22, -33, -46))
    put('chant_oh', y, 'chant', -18.5, loop=True, br=64, file_lufs=-15.5)


if __name__ == '__main__':
    for w in sys.argv[1:] or list(SOUNDS):
        SOUNDS[w]()
    write_index()
