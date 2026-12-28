"""Stage 4b: game music. Main menu theme (60 s loop), mission tension loop, police chase in two layers, two stings.

    python score.py [names]

The chase layers have the same tempo and length: start both at the same time, fade music_chase_2 in for more heat.
"""
import sys

import numpy as np

import drums as D
import dsp
import inst as I
import voice as vc
from band import Ev, Song, master, parse, report
from bank import loop_len, put, write_index
from dsp import SR, TAU, conv, cyc, eq, fade, hp, lp, pan, rlfo, sat, secs, seg, shaped, svf, undb, white
from radio import HIJAZ, MINOR, auto, bars_curve, comp, darb, prog, riq, scale, space

SOUNDS = {}


def cue(fn):
    SOUNDS[fn.__name__] = fn
    return fn


def fold(s, x=None):
    """what still rings after the last bar is added to the start: an exact loop"""
    y = s.mix() if x is None else x
    L = loop_len(s.len)
    assert abs(L - s.len * SR) < 1.0, (L, s.len * SR)
    out = y[:, :L].copy()
    t = y[:, L:]
    out[:, :min(t.shape[1], L)] += t[:, :L]
    return out


def levels(s):
    L = dsp.lufs(s.mix())
    print('   levels:', ' '.join(f'{p}{dsp.lufs(b) - L:+.0f}' for p, b in s.bus.items()))


_VOW = {}


def choir(ms, dur, r, vowel='o:', per=5, effort=.35, att=.35, rel=.5):
    """wordless men and women, one syllable per chord; returns stereo"""
    n = secs(dur + rel + .1)
    out = np.zeros((2, n))
    for m in ms:
        for k in range(per):
            woman = m >= 60
            var = (vc.WOMEN if woman else vc.MEN)[r.integers(5)]
            d = vc.analyse(vowel, var, 110, 50)
            f = dsp.mtof(m + r.normal(0, .09))
            y, on = vc.syllable(d, dur + r.uniform(0, .2), f, r, r.uniform(.94, 1.06), effort, .16, scoop=r.uniform(.3, 1), fall=.4, vib=.35)
            y = vc.up2(y)[:n]
            e = np.ones(len(y))
            a = secs(att * r.uniform(.7, 1.3))
            e[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
            b = secs(rel)
            e[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
            dsp.place(out, pan(y / (np.std(y) + 1e-9) * e, r.uniform(-.85, .85)), r.integers(0, secs(.04)))
    return out / np.sqrt(len(ms) * per)


OST = {'D': 'D3 D3 A3 D3 Bb3 D3 A3 F#3', 'Eb': 'Eb3 Eb3 Bb3 Eb3 G3 Eb3 Bb3 G3', 'Gm': 'G3 G3 D4 G3 Bb3 G3 D4 Bb3', 'Cm': 'C3 C3 G3 C3 Eb3 C3 G3 Eb3'}


def ostinato(c, start, vel=.7, half=False):
    """spiccato eighths (or sixteenths) on one chord for a bar"""
    w = OST[c].split()
    if half:
        w = w + w
    d = 4 / len(w)
    return parse(' '.join(f"{x}:{d}{'!' if i % 4 == 0 else ''}s" for i, x in enumerate(w)), start, vel)


@cue
def music_menu():
    """Balagan Overture: a square before sunrise, then everybody shows up at once"""
    s = Song('menu', 96, 24, tail=7.0)
    b, r = s.b, s.rng('fx')
    sc = scale('D', HIJAZ)
    L = loop_len(s.len)
    p = np.arange(L) / L
    dr = sum(g * np.sin(TAU * round(f * L / SR) * p + .6 * rlfo(L, r, .3)) for f, g in ((36.71, .5), (73.42, 1), (110.0, .42), (146.83, .30), (220.0, .10)))
    ws = np.stack([shaped(L, r, [(40, -8), (90, 0), (200, -4), (600, -14), (2000, -26), (8000, -40)]) for _ in (0, 1)])
    s.add('drone', np.stack([dr, dr]) * (1 + .25 * rlfo(L, r, .25)) + .35 * ws * (1 + .5 * rlfo(L, r, .3)))
    # lead voices
    s.line('ney', I.ney, parse("""r:1 A4:1.5 Bb4:.5~ A4:1v | G4:.5 F#4:.5~ G4:.5 A4:2.5v | r:1 D5:1.5 C5:.25~ Bb4:.25 A4:1v | Bb4:.25 A4:.25 G4:.5 F#4:.5~ Eb4:.5~ D4:2v""", b(0), .72), breath=.2)
    s.line('oud', I.oud, parse("""A3:.5! D4:.5 Eb4:.5 F#4:.5T G4:.5 F#4:.25 Eb4:.25 D4:1v | r:2 F#4:.5 G4:.5 A4:1T | Bb4:.5! A4:.25 G4:.25 F#4:.5 G4:.5 Eb4:1T r:1 | D4:.5 Eb4:.25 D4:.25 C4:.5 A3:.5 D4:1.5T r:.5""", b(4), .8)
           + parse("""r:2 D5:.25 C5:.25 Bb4:.25 A4:.25 G4:.5 F#4:.5 | A4:1T r:3 | r:1 Bb3:.25 C4:.25 D4:.25 Eb4:.25 D4:1.5v r:.5 | r:1 A3:.25 Bb3:.25 A3:.25 G3:.25 A3:2v""", b(20), .75))
    T = """A4:1.5! Bb4:.5~ A4:.5 G4:.5 F#4:1 | G4:.5 A4:.5 D5:3v | Eb5:1.5! D5:.5~ C5:.5 Bb4:.5 G4:1 | A4:3v r:1 |
           Bb4:1.5! C5:.5~ D5:1 Eb5:.5 D5:.5 | C5:1 Eb5:1 G5:2v | F#5:.5! G5:.5 F#5:.5 Eb5:.5~ D5:1 C5:.5 Bb4:.5 | D5:3.5v r:.5"""
    C = "D5:1! Eb5:.5 F#5:.5 G5:2v | Bb5:1.5! A5:.5~ G5:1 F#5:.5 Eb5:.5 | G5:1! F#5:.5 Eb5:.5~ D5:1 C5:.5 Bb4:.5 | A4:2!v Bb4:.25 A4:.25 G4:.25 F#4:.25 Eb4:.5 F#4:.5"
    s.line('ney', I.ney, parse(T, b(8), .85) + parse("D5:3v r:1 | r:4 | r:2 G4:.5 F#4:.5~ Eb4:1v | D4:3v r:1", b(20), .6), breath=.16)
    s.line('str', I.strings_line, parse(T, b(12) - 16, .72)[14:] + parse(C, b(16), .95), octave=(0, -12), att=.09, rel=.16, ahead=.05)
    s.line('zur', lambda q, n, r: I.reed(q, n, r, 'zurna'), parse(C, b(16), .8))
    ev = []
    for q, c in enumerate('D D Eb D D D Eb D Gm Cm Eb D Gm Eb Cm D'.split()):
        ev += ostinato(c, b(4 + q), .5 + .03 * q, q >= 12)
    s.line('spic', I.strings_line, ev, octave=(0, -12), players=5, att=.010, rel=.035, glide=.004, vib=(5, .02, 1), ahead=.010, ht=.004)
    for q, c in ((8, (50, 57)), (10, (51, 58)), (11, (50, 57)), (12, (55, 62)), (13, (48, 55, 63)), (14, (51, 58, 67)), (15, (50, 57, 66)), (16, (50, 55, 62, 67)), (17, (51, 58, 63, 67)), (18, (48, 55, 63, 67)), (19, (50, 57, 62, 66))):
        d = (8 if q == 8 else 4) * s.beat
        s.clip('choir', choir(c, d - .1, r, effort=.3 if q < 16 else .7), b(q) - .12)
        s.log += [('choir', b(q), d / s.beat, m, .5) for m in c]
    for q, m in ((8, 38), (9, 38), (10, 39), (11, 38), (12, 43), (13, 36), (14, 39), (15, 38), (16, 43), (17, 39), (18, 36), (19, 38)):
        v = .55 if q < 12 else .7 if q < 16 else .95
        s.clip('low', I.supersaw(m, 3.4 * s.beat, v, r, 6, .09, 300 + 500 * v, 1.0, .03, .5, .7, .6, .5), b(q))
        s.log.append(('low', b(q), 3.4, m, v))
    # drums
    bd = lambda v, r: pan(D.big_drum(v, r, 50 * r.uniform(.98, 1.02)), r.uniform(-.25, .25))
    s.drum('big', bd, ['X...............', '................', 'X.......o.......', '........o...x...'], range(0, 4))
    s.drum('big', bd, ['X.....x.....x...', 'X.....x.....o...', 'X.....x.....x...', 'X.....x...x.xoxx'], range(4, 8))
    s.drum('big', bd, ['X.....x...X.x...', 'X.....x...X.....', 'X.....x...X.x...', 'X.....x.X.x.xoxx'], range(8, 16))
    s.drum('big', bd, ['X..xX..xX.x.X.xx', 'X..xX..xX.x.X...', 'X..xX..xX.x.X.xx', 'X.xxX.xxX.X.XXXX'], range(16, 20))
    s.drum('big', bd, ['X...............', '........o.......', 'x...............', '..........o.o.oo'], range(20, 24))
    fr = lambda c, v, r: D.frame_drum('doum' if c == 'D' else 'tek', v, r, 72)
    lv = {'D': .8, 't': .42, 'k': .26, 'T': .7}
    s.drum('frame', fr, ['................', '......t.........', '................', '......t...t.t.tk'], range(0, 4), levels=lv, pan=.2)
    s.drum('frame', fr, ['D.tkt.tkD.tkt.tk', 'D.tkt.tkD.tkT.tk'], range(4, 20), levels=lv, pan=.2)
    s.drum('frame', fr, ['D.....t.........', '......t...t.....', 'D.....t.........', '......t...t.t.tk'], range(20, 24), levels=lv, pan=.2)
    darb(s, 'darb', ['......tkT.....tk', '..t.T.tk....T.tk'], range(8, 16), pan=-.3)
    darb(s, 'darb', ['D.tkT.tkD.DkT.tk', 'D.tkT.tkD.tkS.Tk'], range(16, 20), pan=-.3)
    riq(s, 'riq', ['x.oxX.oxx.oxX.ox'], range(12, 20), pan=.4)
    for q, g in ((8, .5), (16, .9), (20, .5)):
        s.clip('cym', D.crash(.9, r, 1.2) * g, b(q))
        w = D.crash(1.0, r, 1.1)
        w = w[:secs(1.9)][::-1] * np.linspace(0, 1, secs(1.9)) ** 2
        s.clip('cym', w * g * .8, b(q) - 1.9 / s.beat)
        s.clip('sub', np.sin(dsp.phase(np.geomspace(82, 34, secs(2.6)))) * dsp.dec(secs(2.6), 2.4) * g, b(q))
    s.fx('low', lambda x: hp(x, 45, 1))
    s.level(drone=-33, ney=-24, oud=-26, str=-24, zur=-31, spic=-29.5, choir=-28.5, low=-28, big=-22.5, frame=-31, darb=-30, riq=-40, cym=-34, sub=-31)
    s.echo({'ney': .3, 'oud': .3}, .75, 1.0, .4, 1.0, lpf=2600)
    s.send(space('big'), {'ney': .42, 'oud': .26, 'str': .40, 'choir': .5, 'zur': .5, 'spic': .16, 'big': .16, 'frame': .22, 'cym': .3, 'echo': .3, 'darb': .15}, 1.0, 'verb')
    s.send(space('room'), {'big': .22, 'frame': .3, 'darb': .3, 'riq': .3, 'spic': .2}, 1.0, 'room')
    levels(s)
    report(s, sc, skip=('low',))
    y = cyc(lambda x: master(x, 'cinema', -15.0, -1.6, glue=1.8, drive=1.3, eq_amount=.7), fold(s), 1)
    put('music_menu', y, 'music', loop=True, br=104, abr=True, file_lufs=-15, peak=-1.3, title='Balagan Overture', titleHe='פתיחה לבלגן', gain=.6)


@cue
def music_tension():
    """something is about to happen: heartbeat, ticking, a cluster that will not resolve"""
    s = Song('tension', 90, 12, tail=6.0)
    b, r = s.b, s.rng('fx')
    L = loop_len(s.len)
    p = np.arange(L) / L
    dr = sum(g * np.sin(TAU * round(f * L / SR) * p + .8 * rlfo(L, r, .3)) for f, g in ((73.42, 1), (74.3, .5), (110.0, .3), (146.83, .22)))
    ws = np.stack([shaped(L, r, [(60, -6), (150, 0), (400, -6), (1200, -16), (4000, -30)]) for _ in (0, 1)])
    s.add('drone', np.stack([dr, dr]) + .4 * ws * (1 + .5 * rlfo(L, r, .4)))
    hb = lambda v, r: np.tanh(1.6 * dsp.modal(secs(.5), [55, 82], [.30, .16], [1, .5])) * v + .25 * v * lp(D.click(secs(.5), r, 120, 900, .02), 900, 1)
    s.drum('heart', hb, ['X.x.....X.x.....', 'X.x.....X.x.....', 'X.x.....X.x.....', 'X.x.....X.x..o..'], range(12), ht=.004)
    s.drum('tick', lambda v, r: D.rim_e(v, r) * .6 + np.pad(D.hat_e(v, r, k=1.2, t60=.03), (0, 6000))[:secs(.08)], ['o.g.o.gg.go.o.g.', 'o.g.o.g.g.o.o.gg'], range(12), pan=.35, ht=.001)
    # low strings creep between D and E flat, high cluster swells every four bars
    s.line('low', I.strings_line, parse("D3:8 | Eb3:4 | D3:4 | D3:4 | F3:4 | Eb3:4 | D3:4", b(0), .7), octave=(0, -12), att=.5, rel=.5, glide=.4, ahead=.2)
    n = s.n
    t = np.arange(n) / SR
    cl = I.strings_line([I.N(s.t(b(q)), 4 * 3.6 * s.beat, m, .6, '') for q in (0, 4, 8) for m in (81,)], n, s.rng('c1'), players=6, att=1.6, rel=1.5, detune=.12)
    cl = cl + I.strings_line([I.N(s.t(b(q)), 4 * 3.6 * s.beat, m, .6, '') for q in (0, 4, 8) for m in (82,)], n, s.rng('c2'), players=6, att=2.6, rel=1.2, detune=.12)
    tr = .55 + .45 * np.sin(TAU * 11.0 * t + .8 * np.sin(TAU * .31 * t))
    sw = np.interp(t / s.beat % 16, [0, 10, 13, 15, 16], [.25, .8, 1.0, .4, .25])
    s.add('clus', cl * tr * sw)
    s.line('oud', I.oud, parse("r:2 D4:1 Eb4:1 | r:4 | r:3 A3:.5 Bb3:.5 | A3:1 r:3 | r:2.5 F#4:.5 Eb4:1 | r:4 | r:3 D4:.25 Eb4:.25 D4:.5 | C4:1 r:3 | r:2 Eb4:1 F#4:1 | r:4 | r:3 Bb3:.5 A3:.5 | G3:1 r:3", b(0), .7), ht=.012)
    s.drum('boom', lambda v, r: D.big_drum(v, r, 46, 1.9), ['X...............', '................', '............o...', '................'], range(12))
    s.drum('frame', lambda c, v, r: D.frame_drum('doum' if c == 'D' else 'tek', v, r, 70), ['................', '........t...t.tk', '................', '....t.......t.tk'], range(12), levels={'D': .8, 't': .5, 'k': .3}, pan=-.35)
    for q in (4, 8, 12):
        w = D.crash(1.0, r, 1.2)[:secs(2.4)][::-1] * np.linspace(0, 1, secs(2.4)) ** 2.5
        s.clip('rev', w, b(q) - 2.4 / s.beat)
    s.level(drone=-29, heart=-24.5, tick=-34, low=-27, clus=-33, oud=-28, boom=-29, frame=-35, rev=-36)
    s.echo({'oud': .5, 'tick': .35, 'frame': .4}, .75, 1.0, .5, 1.0, lpf=2200, hpf=250)
    s.send(space('big'), {'oud': .4, 'clus': .5, 'low': .35, 'boom': .25, 'frame': .4, 'rev': .4, 'echo': .3, 'tick': .15}, 1.0)
    levels(s)
    report(s, scale('D', HIJAZ) + [5], skip=('clus',))
    y = cyc(lambda x: master(x, 'cinema', -18.0, -2.0, glue=1.6, drive=1.2, eq_amount=.6), fold(s), 1)
    put('music_tension', y, 'music', loop=True, br=80, abr=True, file_lufs=-18, peak=-1.5, title='Something Is Off', titleHe='משהו לא בסדר', gain=.5)


CHASE = 'E5 % % % F % E5 % Am G F E F % E5 %'


def chase_song(key):
    return Song(key, 150, 16, tail=3.2)


@cue
def music_chase_1():
    """layer 1: engine-room bass, hand drums, spiccato strings"""
    s = chase_song('chase1')
    b, r = s.b, s.rng('fx')
    sc = scale('E', HIJAZ) + [7]
    P = prog(CHASE)
    root = {'E5': 40, 'F': 41, 'Am': 45, 'G': 43, 'E': 40}
    steps = []
    for k, d, c in P:
        q = int(k // 4)
        R = root[c]
        for a, o, ac, sl in ((0, 0, 1, 0), (2, 0, 0, 0), (3, 0, 0, 0), (5, 0, 1, 0), (6, 12, 0, 1), (8, 0, 1, 0), (10, 0, 0, 0), (11, 0, 0, 0), (13, 10, 1, 0), (14, 12, 0, 1), (15, 0, 0, 0)):
            steps.append((q * 16 + a, R + o, ac, sl))
    cut = bars_curve(s, [(0, 420), (4, 620), (8, 520), (12, 900), (15.8, 1300), (16, 420)], True)
    bs = I.acid(steps, s.beat / 4, s.n, s.rng('bass'), cut, .55, 1.6, .12, 2.2, .45)
    s.add('bass', hp(bs, 60, 2))
    s.poly('sub', lambda m, d, v, r: I.sub_bass(m, d, v, r, 1.8, .004, .03, .25), [Ev(b(int(k // 4)) + q, l, root[c] - 12, v, '') for k, d, c in P for q, l, v in ((0, .7, 1), (1.25, .6, .9), (2, .7, .95), (3.25, .6, .9))], ht=0, log=False)
    k = s.drum('kick', lambda v, r: D.kick_909(v, r, 52, 240, .22, .02, 2.4, .45), ['X.....X...X.....', 'X.....X...X...o.'], range(16), ht=0)
    darb(s, 'darb', ['D.tkT.tkD.DkT.tk', 'D.tkT.tkD.tkS.Tk', 'D.tkT.tkD.DkT.tk', 'D.TkT.tkDkTkTkTk'], range(16), ht=.004)
    s.drum('hat', lambda v, r: D.hat_e(v, r, k=1.1), ['x.gox.gox.gox.go'], range(16), pan=.25, ht=.002)
    s.drum('shk', lambda v, r: D.shaker(v, r), ['goxogoxogoxogoxo'], range(16), pan=-.3, ht=.003)
    w = {'E5': 'E4 E4 F4 E4 G#4 E4 F4 E4', 'F': 'F4 F4 A4 F4 C5 F4 A4 F4', 'Am': 'A4 A4 C5 A4 E5 A4 C5 A4', 'G': 'G4 G4 B4 G4 D5 G4 B4 G4', 'E': 'E4 E4 G#4 E4 B4 E4 G#4 E4'}
    ev = []
    for k_, d, c in P:
        for h in (0, 2):
            ev += parse(' '.join(f"{x}:.25{'!' if i % 4 == 0 else ''}s" for i, x in enumerate(w[c].split())), b(int(k_ // 4)) + h, .62)
    s.line('spic', I.strings_line, ev, octave=(0, -12), players=5, att=.008, rel=.028, glide=.003, vib=(5, .02, 1), ahead=.008, ht=.003)
    dk = dsp.duck(s.n, k, .45, .003, .03, .11)
    for p in ('bass', 'sub', 'spic'):
        s.fx(p, lambda x: x * dk)
    s.level(bass=-25, sub=-28, kick=-24.5, darb=-26.5, hat=-38, shk=-41, spic=-28)
    s.send(space('room'), {'darb': .25, 'hat': .2, 'spic': .3, 'kick': .05}, 1.0, 'room')
    s.send(space('plate'), {'spic': .15, 'darb': .08}, 1.0)
    levels(s)
    report(s, sc)
    y = cyc(lambda x: master(x, 'club', -18.0, -7.5, glue=2, drive=1.4, eq_amount=.7), fold(s), 1)
    put('music_chase_1', y, 'music', loop=True, br=96, abr=True, file_lufs=-18, peak=-7.2, title='Blue Lights on Begin (base)', titleHe='אורות כחולים בבגין (בסיס)', gain=.8, extra={'bpm': 150})


def brass(m, dur, v, r):
    """section stab: filtered saws with a fast swell"""
    n = secs(dur + .12)
    y = np.zeros((2, n))
    for k in range(4):
        f = dsp.mtof(m + r.normal(0, .06)) * 2 ** (-.35 * np.exp(-dsp.tt(n) / .02) / 12)
        y += pan(dsp.saw(f, ph=r.random()), (k + .5) / 2 - 1)
    t = dsp.tt(n)
    fc = 500 + 4200 * v * np.minimum(1, t / .035) * np.exp(-t / .5)
    return svf(y / 2, fc, .9, 'lp') * dsp.adsr(n, .012, .15, .75, .10, dur) * v


@cue
def music_chase_2():
    """layer 2, on top of layer 1: snare, big drums, brass, lead"""
    s = chase_song('chase2')
    b, r = s.b, s.rng('fx')
    sc = scale('E', HIJAZ) + [7]
    s.drum('snare', lambda v, r: D.snare(v, r, 200, 1.1, .8), ['....X..g.g..X...', '....X..g.g..X.g.', '....X..g.g..X...', '....X..g.gxxX.XX'], range(16), ht=.003)
    s.drum('big', lambda v, r: pan(D.big_drum(v, r, 58, .9), r.uniform(-.3, .3)), ['X..x..x...x...x.', 'X..x..x...x.....', 'X..x..x...x...x.', 'X..x..x.x.x.xxxx'], range(16), ht=.004)
    st = []
    vo = {'E5': (52, 59, 64, 71), 'F': (53, 60, 65, 69), 'Am': (52, 57, 64, 69), 'G': (55, 59, 62, 67), 'E': (52, 59, 64, 68)}
    for k, d, c in prog(CHASE):
        q = int(k // 4)
        for bt, l, v in (((0, .3, 1), (1.5, .3, .8), (2.75, .25, .85)) if q % 2 == 0 else ((.5, .3, .8), (2, .3, .95), (3.25, .5, .9))):
            st += [Ev(b(q, bt), l, m, v, '') for m in vo[c]]
    s.poly('brass', brass, st, ht=.004, log=False)
    M = """r:4 | r:4 | B4:.5! C5:.5 B4:.5 G#4:.5 A4:.5 G#4:.5 F4:.5 E4:.5 | E4:1T! G#4:1T B4:1T r:1 |
           C5:1.5! A4:.5 C5:1 F5:1 | E5:.5 D5:.5 C5:.5 D5:.5 C5:1.5v r:.5 | B4:1.5! G#4:.5 B4:1 E5:1 | D5:.5 C5:.5 B4:.5 A4:.5 G#4:1.5v r:.5 |
           E5:1! C5:.5 E5:.5 A5:1.5v r:.5 | D5:1! B4:.5 D5:.5 G5:1.5v r:.5 | C5:1! A4:.5 C5:.5 F5:1 E5:.5 D5:.5 | E5:.5! D5:.5 C5:.5 B4:.5 A4:.5 G#4:.5 F4:.5 E4:.5 |
           F4:.5! A4:.5 C5:.5 F5:.5 E5:1v C5:1 | D5:.5! C5:.5 A4:.5 C5:.5 F5:1.5v r:.5 | E5:.5! F5:.5 E5:.5 D5:.5 C5:.5 B4:.5 A4:.5 G#4:.5 | E5:1.5!v r:2.5"""
    mel = parse(M, b(0), .85)
    s.line('zur', lambda q, n, r: I.reed(q, n, r, 'zurna'), mel)
    s.line('str', I.strings_line, mel, octave=(0, 12), att=.02, rel=.05, glide=.05, ahead=.015, log=False)
    s.drum('crash', lambda v, r: D.crash(v, r), ['X...............'], [0, 4, 8, 12], pan=-.2)
    s.drum('ride', lambda v, r: D.ride(v, r, True), ['x...x...x...x...'], range(8, 16), pan=.35)
    for q in (3, 7, 15):                                  # a synthetic siren leans in at phrase ends
        n = secs(4 * s.beat)
        u = np.linspace(0, 1, n)
        f = np.interp(u, [0, .5, 1], [520, 980, 760]) * (1 + .01 * np.sin(TAU * 5 * u))
        s.clip('sir', dsp.haas(lp(dsp.pulse(f, pw=.4), 2600, 2) * np.sin(np.pi * u) ** .7, .5 if q % 2 else -.5), b(q))
    s.level(snare=-25.5, big=-25.5, brass=-26, zur=-27.5, str=-27, crash=-35, ride=-39, sir=-37)
    s.fx('zur', lambda x: eq(x, ('high', 3500, -4)))
    s.send(space('room'), {'snare': .3, 'big': .2, 'brass': .3, 'crash': .3, 'ride': .3}, 1.0, 'room')
    s.send(space('plate'), {'snare': .12, 'brass': .22, 'zur': .3, 'str': .3, 'sir': .5}, 1.0)
    levels(s)
    report(s, sc)
    y = cyc(lambda x: master(x, (-26, -13, -9, -7.5, -7, -8.5, -11, -14, -19, -27), -17.0, -7.5, glue=2, drive=1.4, eq_amount=.6), fold(s), 1)
    put('music_chase_2', y, 'music', loop=True, br=96, abr=True, file_lufs=-17, peak=-7.2, title='Blue Lights on Begin (heat)', titleHe='אורות כחולים בבגין (לחץ)', gain=.8, extra={'bpm': 150})


@cue
def music_success():
    """run up the neck, three hits, applause from nobody in particular"""
    s = Song('success', 132, 2, tail=2.6)
    b, r = s.b, s.rng('fx')
    s.line('bz', I.bouzouki, parse("D4:.25! E4:.25 F#4:.25 G4:.25 A4:.25! B4:.25 C#5:.25 D5:.25 E5:.5! F#5:.25 E5:.25 F#5:.5! A5:2.5T", 0, .9))
    s.line('bz', I.bouzouki, parse("r:3 D5:.5! F#5:2.5T", 0, .7))
    s.poly('glock', lambda m, d, v, r: I.bell(m, 1.4, v, r, 2.756, 1.0), parse("r:2 E6:.5 r:.5 F#6:.5! A6:.25 D7:2o", 0, .8))
    hit = ((2.0, .4, (55, 62, 67, 71)), (2.75, .25, (57, 64, 69, 73)), (3.5, 3.0, (50, 57, 62, 66, 74)))
    s.poly('str', I.strings_note, [Ev(t, d, m, .85, '') for t, d, c in hit for m in c], att=.015, rel=.35)
    s.poly('gtr', lambda m, d, v, r: I.nylon([I.N(0, d, m, v, '')], secs(d + .3), r, voices=1), [Ev(t, d, m, .85, '') for t, d, c in hit for m in c[:4]], strum=.008)
    s.line('bass', I.bass_fingered, parse("r:2 G2:.5! r:.25 A2:.5! r:.25 D2:2.8!", 0, .9))
    darb(s, 'darb', ['TkTkTkTkD..D..DkTkTk', ], [0], step=.25)
    darb(s, 'darb', ['....D...S.......'], [1], step=.25)
    s.drum('kick', lambda v, r: D.kick(v, r, 55, 130, .26, .4), ['........X..X..X.'], [0])
    s.drum('clap', lambda v, r: dsp.haas(D.clap(v, r, 14), r.uniform(-.5, .5)), ['........X..X..X.', 'x.x.x...........'], [0, 1])
    s.clip('cym', D.crash(.9, r), 3.5)
    s.level(bz=-23, glock=-31, str=-27, gtr=-30, bass=-27, darb=-27, kick=-28, clap=-30, cym=-36)
    s.send(space('plate'), {'bz': .3, 'glock': .4, 'str': .3, 'gtr': .2, 'clap': .3, 'cym': .3, 'darb': .15}, 1.0)
    s.send(space('room'), {'darb': .3, 'clap': .3, 'kick': .1}, 1.0, 'room')
    levels(s)
    report(s, scale('D', (0, 2, 4, 5, 7, 9, 11)))
    y = master(s.mix(), 'pop', -14.0, -1.5, drive=1.3)
    put('music_success', fade(y[:, :secs(4.9)], .001, 1.6), 'music', br=96, abr=True, file_lufs=-14, peak=-1.2, title='Found Parking', titleHe='מצאתי חניה', gain=.65)


@cue
def music_fail():
    """accordion runs out of air, the bass trips over the drum"""
    s = Song('fail', 100, 2, tail=2.4)
    b, r = s.b, s.rng('fx')
    n = s.n
    t = dsp.tt(n)
    q = [I.N(0, .30, 65, .85, ''), I.N(.36, .30, 63, .8, ''), I.N(.72, .30, 62, .8, ''), I.N(1.12, 1.9, 61, .9, '')]
    y = I.reed(q, n, s.rng('a')) + .8 * I.reed([I.N(a.t, a.dur, a.m - (3 if i < 3 else 4), a.v, '') for i, a in enumerate(q)], n, s.rng('b'))
    d = 200 + 900 * np.clip((t - 1.5) / 1.7, 0, 1) ** 2 * 1.6                  # the last chord sags flat
    y = dsp.vdelay(y, d)
    s.add('acc', y * np.interp(t, [0, 1.6, 3.1, 3.3], [1, 1, .35, 0]))
    s.line('oud', I.oud, [Ev(0, .5, 50, .8, ''), Ev(.6, .5, 48, .8, ''), Ev(1.2, .5, 46, .8, ''), Ev(1.87, 2.6, 45, 1.0, 'v')], ht=.004)
    s.line('bass', I.bass_fingered, [Ev(0, .4, 38, .8, ''), Ev(.6, .4, 36, .8, ''), Ev(1.2, .4, 34, .8, ''), Ev(1.87, 1.4, 33, 1.0, ''), Ev(3.3, 2.0, 28, .7, '~')], ht=.004)
    for bt, k, v in ((0, 'tek', .6), (.6, 'tek', .55), (1.2, 'tek', .5), (1.87, 'doum', 1.0), (4.4, 'ka', .35), (4.62, 'ka', .28), (4.78, 'ka', .22), (4.9, 'ka', .16)):
        s.clip('darb', D.darbuka(k, v, r), bt)
    s.clip('big', D.big_drum(.9, r, 48, 1.4), 1.87)
    s.poly('tink', lambda m, d, v, r: I.bell(m, 1.0, v, r, 2.756, 1.2), [Ev(5.6, 1, 87, .5, '')])
    s.level(acc=-23.5, oud=-27, bass=-27, darb=-28, big=-28, tink=-38)
    s.send(space('plate'), {'acc': .25, 'oud': .25, 'darb': .2, 'big': .15, 'tink': .5}, 1.0)
    levels(s)
    y = master(s.mix(), 'pop', -15.0, -1.5, drive=1.2, eq_amount=.5)
    put('music_fail', fade(y[:, :secs(4.6)], .001, 1.2), 'music', br=96, abr=True, file_lufs=-15, peak=-1.2, title='Towed Again', titleHe='שוב גררו אותי', gain=.65)


if __name__ == '__main__':
    for nm_ in (sys.argv[1:] or SOUNDS):
        SOUNDS[nm_]()
    write_index()
