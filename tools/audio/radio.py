"""Stage 4a: radio music. Ten original instrumental tracks, five stations with two tracks each.

    python radio.py [names]

Every track is written as note text (see band.py), played by the instruments in inst.py / drums.py with small timing
and velocity deviations, mixed by measured loudness and mastered to about -14 LUFS.
"""
import sys

import numpy as np

import drums as D
import dsp
import fx
import inst as I
from band import CURVES, Ev, PC, Song, beats, chord, master, parse, report, shift, voicing
from bank import put, write_index
from dsp import SR, TAU, conv, eq, fade, hp, lp, reverb_ir, rng, sat, secs, seg, shaped, svf, tt, undb, white

SOUNDS = {}
STATIONS = {'med': ('Radio Balagan Levant', 'רדיו בלגן לבנט'), 'techno': ('Marpeset FM', 'מרפסת אף־אם'),
            'jazz': ('Boulevard 57', 'שדרה 57'), 'hiphop': ('Double Parking FM', 'חניה כפולה אף־אם'),
            'surf': ('Salt Hair Radio', 'רדיו שיער מלוח')}


def track(fn):
    SOUNDS[fn.__name__] = fn
    return fn


# ================================================================ writing helpers
def prog(s, sig=4):
    """'Dm7 G7/C7 F' -> [(beat, beats, name)], one word per bar, '/' splits a bar evenly, '%' repeats"""
    out, last = [], None
    for i, w in enumerate(s.replace('|', ' ').split()):
        p = w.split('/')
        for k, c in enumerate(p):
            c = last if c == '%' else c
            out.append((i * sig + k * sig / len(p), sig / len(p), c))
            last = c
    return out


def at(pr, beat):
    """chord name sounding at a beat"""
    for b, d, c in pr:
        if b - 1e-6 <= beat < b + d - 1e-6:
            return c
    return pr[-1][2]


def rubs(v, m):
    """chord tone v a minor second or minor ninth away from melody note m"""
    return (m > v and (m - v) % 12 == 1) or (v > m and (v - m) % 12 == 1)


def comp(pr, start, rhythm, lo=52, hi=70, vel=.7, drop_root=False, push=True, n=None, sig=4, flags='', bars=None, mel=None):
    """chord hits. rhythm: per bar a list of (beat, beats, velocity[, flags]); a hit in the last half beat anticipates the next chord.
    mel: melody events; chord tones that would rub against a held melody note are left out"""
    out, prev = [], None
    total = pr[-1][0] + pr[-1][1]
    nb = int(round(total / sig))
    rh = rhythm if isinstance(rhythm[0], list) else [rhythm]
    for bar in (bars or range(nb)):
        for h in rh[bar % len(rh)]:
            b = bar * sig + h[0]
            look = b + (.5 if push and h[0] >= sig - .5 else 0)
            c = at(pr, look % total)
            v = voicing(c, lo, hi, prev, drop_root, n)
            prev = v
            f = (h[3] if len(h) > 3 else '') + flags
            if mel:
                t0, t1 = start + b, start + b + h[1]
                held = [e.m for e in mel if min(e.b + e.d, t1) - max(e.b, t0) >= .38]
                v = [q for q in v if not any(rubs(q, m) for m in held)] or v[:2]
            out += [Ev(start + b, h[1], m, min(1, vel * h[2]), f) for m in v]
    return out


def bassline(pr, start, pats, lo=33, vel=.85, scale=None, sig=4, bars=None):
    """pats: per bar a list of (beat, beats, what, velocity[, flags]); what = semitones above the root, 'a' = approach the next root"""
    out = []
    total = pr[-1][0] + pr[-1][1]
    nb = int(round(total / sig))
    pats = pats if isinstance(pats[0], list) else [pats]

    def root(c):
        return lo + (chord(c)[0] - lo) % 12
    for bar in (bars or range(nb)):
        for h in pats[bar % len(pats)]:
            b = bar * sig + h[0]
            r0 = root(at(pr, b % total))
            if h[2] == 'a':
                nx = root(at(pr, (b + h[1] + .01) % total))
                if abs(nx - r0) > 7:
                    nx += 12 if nx < r0 else -12
                opts = [nx + d for d in (-2, -1, 1, 2) if scale is None or any(abs((nx + d - q + 6) % 12 - 6) < .1 for q in scale)] or [nx]
                m = min(opts, key=lambda q: abs(q - r0) + (3 if q == r0 else 0))
            else:
                m = r0 + h[2]
            out.append(Ev(start + b, h[1], m, min(1, vel * h[3]), h[4] if len(h) > 4 else ''))
    return out


def scale(root, steps):
    return [(PC[root[0]] + (1 if '#' in root else -1 if 'b' in root[1:] else 0) + s) % 12 for s in steps]


HIJAZ = (0, 1, 4, 5, 7, 8, 10)
BAYATI = (0, 1.5, 3, 5, 7, 8, 10)
MINOR = (0, 2, 3, 5, 7, 8, 10)
MAJOR = (0, 2, 4, 5, 7, 9, 11)
PHRYGIAN = (0, 1, 3, 5, 7, 8, 10)
CHROMA = tuple(range(12))


# ================================================================ mixing helpers
_IR = {}


def space(kind):
    """shared reverbs"""
    if kind not in _IR:
        p = {'room': ({125: .35, 500: .42, 2000: .38, 6000: .25}, .006, .008, .03, 9500), 'plate': ({150: 1.3, 600: 1.6, 2500: 1.5, 7000: .9}, .018, .010, .05, 11000),
             'hall': ({125: 2.4, 500: 2.4, 2000: 1.9, 6000: 1.0}, .030, .05, .09, 8000), 'big': ({125: 4.2, 500: 4.6, 2000: 3.4, 6000: 1.6}, .035, .09, .12, 7000),
             'club': ({80: 1.1, 400: 1.0, 2000: .8, 6000: .4}, .012, .02, .05, 6500)}[kind]
        ir = reverb_ir(p[0], rng('space', kind), pre=p[1], build=p[2], er=10, er_len=p[3], er_gain=.6, hi=p[4], lo=180 if kind != 'club' else 40)
        f = np.fft.rfftfreq(ir.shape[1], 1 / SR)
        P = np.mean(np.abs(np.fft.rfft(ir)) ** 2, 0)
        k = (f > 250) & (f < 4000)
        _IR[kind] = ir / np.sqrt(np.sum(P[k] / f[k]) / np.sum(1 / f[k]))        # unity gain in the middle of the spectrum
    return _IR[kind]


DARB = {'D': ('doum', 1.0), 'd': ('doum', .62), 'T': ('tek', .92), 't': ('tek', .52), 'k': ('ka', .42), 'K': ('ka', .7), 'S': ('sak', .95), 's': ('sak', .55), 'p': ('pop', .62), 'P': ('pop', .9)}


def darb(s, part, rows, bars, tone=1.0, f0=94.0, **k):
    return s.drum(part, lambda c, v, r: D.darbuka(DARB[c][0], v, r, f0, tone), rows, bars, levels={c: q[1] for c, q in DARB.items()}, **k)


def riq(s, part, rows, bars, **k):
    m = {'X': 'tek', 'x': 'shake', 'o': 'shake', 'g': 'shake', 'D': 'doum'}
    return s.drum(part, lambda c, v, r: D.riq(m[c], v, r), rows, bars, levels={'X': .9, 'x': .6, 'o': .42, 'g': .25, 'D': .85}, **k)


def auto(s, part, pts):
    """volume automation in dB over bars: [(bar, dB), ...]"""
    t = np.arange(s.n) / SR / (s.beat * s.sig)
    s.bus[part] = s.bus[part] * undb(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))


def bars_curve(s, pts, log=False):
    """automation curve over the whole song from [(bar, value)]"""
    t = np.arange(s.n) / SR / (s.beat * s.sig)
    v = [p[1] for p in pts]
    if log:
        return np.exp(np.interp(t, [p[0] for p in pts], np.log(v)))
    return np.interp(t, [p[0] for p in pts], v)


def finish(s, name, title, he, curve='pop', br=96, end=None, out=1.6, stats=True, target=-14.0, **k):
    if stats:
        tot = s.mix()
        L = dsp.lufs(tot)
        print('   levels:', ' '.join(f'{p}{dsp.lufs(b) - L:+.0f}' for p, b in s.bus.items()))
    y = master(s.mix(), curve, target, **k)
    n = secs(s.len + (out if end is None else end))
    y = fade(y[:, :n], .001, out * .9)
    st = name.split('_')[1]
    return put(name, y, 'radio', br=br, abr=True, file_lufs=target, peak=-1.2, title=title, titleHe=he, station=st, gain=.5)


# ================================================================ (a) Mediterranean pop
@track
def radio_med_1():
    """Shesh-Besh at Noon: D hijaz, maqsum, bouzouki against strings"""
    s = Song('med1', 104, 32, tail=2.8)
    b = s.b
    sc = scale('D', HIJAZ)
    A1 = """A4:.5! Bb4:.5 A4:.25 G4:.25 F#4:.5 G4:.5 A4:1v r:.5 | A4:.25! A4:.25o Bb4:.5 A4:.25 G4:.25 F#4:.5 Eb4:.5 F#4:1.5T |
            G4:.5! Bb4:.5 A4:.25 G4:.25 F#4:.5 G4:.5 Eb4:1v r:.5 | F#4:.5! Eb4:.5 F#4:.25 Eb4:.25 D4:.5 D4:1.5T r:.5"""
    A2 = """D5:.5! C5:.5 Bb4:.25 A4:.25 G4:.5 Bb4:.5 D5:1T r:.5 | C5:.5! Bb4:.25 A4:.25 G4:.5 Eb4:.5 G4:.5 C5:1T r:.5 |
            Bb4:.25! A4:.25o G4:.5 Bb4:.25 A4:.25o G4:.5 F#4:.5 G4:.5 Eb4:1v | F#4:.25! G4:.25 A4:.5 F#4:.25 Eb4:.25 D4:.5 D4:1.5T r:.5"""
    A2b = """D5:.5! Eb5:.25 D5:.25 C5:.25 Bb4:.25 A4:.5 Bb4:.5 D5:1T r:.5 | C5:.25! D5:.25 C5:.25 Bb4:.25 G4:.5 Eb4:.5 G4:.5 C5:1T r:.5 |
            Bb4:.25! C5:.25 Bb4:.25 A4:.25 G4:.25 A4:.25 Bb4:.25 G4:.25 F#4:.5 G4:.5 Eb4:1v | F#4:.5! Eb4:.5 D4:.5! r:.5 D4:.5! r:1.5"""
    chA, chA2 = 'D % Eb D Gm Cm Eb D', 'D % Eb D Gm Cm Eb D'
    chB = 'Gm % D % Cm Eb D %'
    # intro: oud alone, then the drum arrives
    s.line('oud', I.oud, parse("""D3:.5! A3:.5 D4:.75 Eb4:.25 F#4:.5g Eb4:.25 D4:.25 Eb4:1v | F#4:.25! G4:.25 A4:1v G4:.25 F#4:.25 Eb4:.5 D4:1.5v |
            D3:.5! A3:.5 F#4:.25 Eb4:.25 D4:.5 Eb4:.25 D4:.25 C4:.5 Bb3:.5 A3:.5 | Bb3:.25! C4:.25 D4:.25 Eb4:.25 F#4:.5T Eb4:.25 D4:.25 D4:1T r:1""", b(0), .85))
    s.line('bz', I.bouzouki, parse(A1, b(4)) + parse(A2, b(8)) + parse(A1, b(24), up=0) + parse(A2b, b(28)))
    s.double('bz8', I.bouzouki, parse(A1, b(24), .62, 12) + parse(A2b, b(28), .62, 12), .8)
    s.line('oud', I.oud, parse(A1, b(4), .55, -12) + parse(A2, b(8), .55, -12) + parse(A1, b(24), .6, -12) + parse(A2b, b(28), .6, -12), log=False)
    # B: strings sing, bouzouki answers
    B = """D5:1.5 C5:.5~ Bb4:1 A4:.5 G4:.5 | Bb4:2.5v r:1.5 | A4:1.5 Bb4:.5~ A4:1 G4:.5 F#4:.5 | A4:2.5v r:1.5 |
           C5:1.5 D5:.5~ Eb5:1 D5:.5 C5:.5 | Bb4:1.5 C5:.5~ Bb4:1 A4:.5 G4:.5 | F#4:1 G4:.5 A4:.5 Bb4:.5 A4:.5 G4:.5 F#4:.5 | A4:3v r:1"""
    s.line('str', I.strings_line, parse(B, b(12), .85), octave=(0, 12), ahead=.045)
    s.line('str', I.strings_line, parse(A1, b(24), .62) + parse(A2b, b(28), .62), octave=(0,), att=.03, rel=.05, ahead=.02, gain=.7, log=False)
    s.line('bz', I.bouzouki, parse("""r:2.5 D5:.25 C5:.25 Bb4:.25 A4:.25 G4:.5""", b(13)) + parse('r:2.5 Bb4:.25 A4:.25 G4:.25 F#4:.25 Eb4:.5', b(15)) + parse('r:3 D4:.25 Eb4:.25 F#4:.25 G4:.25', b(19)))
    # break: everyone on one riff with holes for the drum
    R = """D4:.5! D4:.25 Eb4:.25 F#4:.5 Eb4:.25 D4:.25 r:2 | D4:.5! D4:.25 Eb4:.25 F#4:.25 G4:.25 F#4:.25 Eb4:.25 r:2 |
           G4:.5! G4:.25 A4:.25 Bb4:.5 A4:.25 G4:.25 r:2 | F#4:.25! G4:.25 F#4:.25 Eb4:.25 D4:.5! r:.5 A3:.5! C4:.5! D4:.5! r:.5"""
    s.line('bz', I.bouzouki, parse(R, b(20), .9))
    s.line('oud', I.oud, parse(R, b(20), .85, -12), log=False)
    # rhythm section
    pA, pB = prog(chA), prog(chB)
    chick = [(.5, .28, .8, 's'), (1.5, .28, 1, 's'), (2.5, .28, .8, 's'), (3.5, .28, .95, 's')]
    for p, st in ((pA, 4), (pB, 12), (pA, 24)):
        s.double('gtr', I.nylon, comp(p, b(st), chick, 55, 70, .62, n=3)[:-3 if st == 24 else None], .7, voices=3)
    bp1 = [[(0, .9, 0, 1), (1.5, .45, 0, .75), (2, .9, 7, .9), (3, .4, 0, .7), (3.5, .45, 'a', .75)], [(0, .9, 0, 1), (1.5, .45, 0, .75), (2, .7, 0, .9), (2.75, .25, 7, .6), (3, .5, 12, .75), (3.5, .45, 'a', .7)]]
    bs = bassline(pA, b(4), bp1, 33, .85, sc) + bassline(pB, b(12), bp1, 33, .85, sc) + [e for e in bassline(pA, b(24), bp1, 33, .85, sc) if e.b < b(31, .9)]
    bs += parse(R, b(20), .85, -24) + parse('D2:4 | D2:4 | r:4 | r:2 A1:1 C2:1', b(0), .55) + parse('D2:.5! r:.5 D2:.5! r:2.5', b(31, 1) - 0, .9)[:2]
    s.line('bass', I.bass_fingered, bs)
    s.poly('pad', I.strings_note, comp(pB, b(12), [(0, 4, 1)], 55, 72, .7, n=3) + comp(pA, b(24), [(0, 3.9, 1)], 55, 72, .6, n=3, bars=range(7)), att=.10, dark=.6, ahead=.05)
    M = ['D.T.k.T.D.k.T.tk', 'D.TkT.TkD.tkT.S.', 'D.T.k.T.D.k.T.tk', 'D.TktkT.D.DkT.Tk']
    darb(s, 'darb', ['......tkT.......', 'D.T...T.D...T.tk'], [2, 3], gain=1.0)
    darb(s, 'darb', M, range(4, 20))
    darb(s, 'darb', M, range(24, 31))
    darb(s, 'darb', ['D..tT.T.DkTkTkTk', 'D..tT.T.D.TkS.Tk', 'D..tT.T.TkTkDkTk', 'D.T.D.T.D.S.D.TT'], range(20, 24), gain=1.1)
    darb(s, 'darb', ['D.T.D...D.......'], [31], gain=1.1)
    riq(s, 'riq', ['x.oxX.oxx.oxX.ox', 'x.oxX.oxx.oxX.xx'], list(range(8, 20)) + list(range(24, 31)))
    s.drum('clap', lambda v, r: dsp.haas(D.clap(v, r, 7), r.uniform(-.4, .4)), ['....X.......X...', '....X.......X.x.'], list(range(12, 20)) + list(range(24, 31)))
    s.drum('clap', lambda v, r: dsp.haas(D.clap(v, r, 7), r.uniform(-.4, .4)), ['....X...X..X..X.', '....X...X..X..X.', '....X...X..X..X.', '................'], range(20, 24))
    s.drum('kick', lambda v, r: D.kick(v, r, 54, 120, .24, .35), ['X.......X.o.....', 'X.....o.X.......'], list(range(4, 20)) + list(range(24, 31)), hv=.03)
    s.drum('kick', lambda v, r: D.kick(v, r, 54, 120, .24, .35), ['X...........X...'], [20, 21, 22])
    s.drum('kick', lambda v, r: D.kick(v, r, 54, 120, .24, .35), ['X...X...X.......'], [31])
    s.drum('shk', lambda v, r: D.shaker(v, r), ['g.x.g.x.g.x.g.x.'], range(8, 20), pan=.35)
    s.drum('shk', lambda v, r: D.shaker(v, r), ['gox.gox.gox.goxo'], range(24, 31), pan=.35)
    # colour and place
    s.fx('bz', lambda x: hp(x, 180, 2))
    s.fx('gtr', lambda x: hp(x, 200, 2))
    s.fx('pad', lambda x: hp(x, 180, 1))
    s.level(bz=-23.5, bz8=-30, oud=-27, str=-24.5, gtr=-31, bass=-26.5, pad=-31, darb=-24, riq=-37, clap=-32, kick=-28.5, shk=-41)
    auto(s, 'darb', [(0, 0), (11.9, 0), (12, .8), (20, .8), (20.05, 0), (23.9, 0), (24, 1), (32, 1)])
    auto(s, 'oud', [(0, 3), (3.9, 3), (4, 0), (32, 0)])
    s.bus['oud'] = np.stack([s.bus['oud'][0] * 1.12, s.bus['oud'][1] * .85])
    s.echo({'bz': .30, 'oud': .12}, .75, .5, .32, 1.0, lpf=3200)
    s.send(space('plate'), {'bz': .30, 'bz8': .5, 'oud': .30, 'clap': .40, 'gtr': .25, 'echo': .4, 'riq': .2}, 1.0)
    s.send(space('hall'), {'str': .42, 'pad': .6}, 1.0, 'hall')
    s.send(space('room'), {'darb': .34, 'kick': .08, 'riq': .3, 'clap': .3}, 1.0, 'room')
    report(s, sc)
    finish(s, 'radio_med_1', 'Shesh-Besh at Noon', 'שש־בש בצהריים', 'pop', out=1.8)


@track
def radio_med_2():
    """Last Bus to the Sea: D bayati (E half flat), malfuf, oud, accordion, strings"""
    s = Song('med2', 92, 28, tail=3.2)
    b = s.b
    sc = scale('D', BAYATI)
    A = """D4:.75! Ed4:.25~ F4:.5 G4:1v F4:.25~ Ed4:.25~ D4:1v | r:.5 F4:.5 G4:.5~ A4:1.5v G4:.5 F4:.5 |
           G4:.75! A4:.25~ Bb4:.5 A4:.5 G4:.5 F4:.5 G4:1v | F4:.25 G4:.25 F4:.25~ Ed4:.25~ D4:2v r:1 |
           D5:1! C5:.5~ Bb4:.5 A4:.5 Bb4:.5 G4:1v | A4:.75! Bb4:.25~ A4:.5 G4:.5 F4:1v A4:1 |
           G4:.5! Bb4:.5 A4:.25 G4:.25~ F4:.5 G4:.5 F4:.5 Ed4:1v | D4:2.5v r:1.5"""
    A_ = """D4:.5! F4:.25 Ed4:.25~ F4:.5 G4:1T F4:.25 Ed4:.25~ D4:1v | D4:.25 Ed4:.25 F4:.5 G4:.5~ A4:1.5T G4:.5 F4:.5 |
           G4:.25! A4:.25 G4:.25 A4:.25~ Bb4:.5 A4:.5 G4:.5 F4:.5 G4:1v | F4:.25 G4:.25 F4:.25~ Ed4:.25~ D4:1.5v A3:.5 C4:.5 D4:.5 |
           D5:1T C5:.5~ Bb4:.5 A4:.25 Bb4:.25 A4:.25 G4:.25 G4:1v | A4:.5! C5:.25 Bb4:.25~ A4:.5 G4:.5 F4:1v A4:1 |
           G4:.5! Bb4:.5 A4:.25 G4:.25~ F4:.5 G4:.25 F4:.25 Ed4:.5 F4:.5 Ed4:.5~ | D4:3v r:1"""
    B = """Bb4:1.5 A4:.5~ G4:1 A4:.5 Bb4:.5 | C5:2v G4:1 r:1 | A4:1.5 G4:.5~ F4:1 G4:.5 A4:.5 | Bb4:2v F4:1 r:1 |
           G4:.5 A4:.5 Bb4:1 D5:1 C5:.5~ Bb4:.5 | C5:1.5 Bb4:.5~ A4:1 G4:1 | F4:.5 G4:.5 F4:.5 Ed4:.5~ D4:2v | r:4"""
    chA = 'Dm % Gm Dm Bb F Gm Dm'
    chB = 'Gm C5 F Bb Gm C5 Dm %'
    s.line('oud', I.oud, parse(A, b(2), .82) + parse(A_, b(18), .85) + parse('D4:.5 A3:.5 G3:.5 F3:.5 D3:2v', b(26), .7))
    s.line('oud', I.oud, parse('r:3 D5:.25 C5:.25 Bb4:.25 A4:.25 | G4:.5 r:3.5', b(11), .62) + parse('r:3 F4:.25 G4:.25 A4:.25 Bb4:.25', b(13), .62)
           + parse('r:2 A3:.25 C4:.25 D4:.25 F4:.25 Ed4:.25~ D4:.25 C4:.25 A3:.25', b(16, 0), .6)[:0] + parse('D4:.5 F4:.25 Ed4:.25 D4:.25 C4:.25 A3:.5 C4:.5 D4:1.5v', b(17), .7))
    acc = parse(B, b(10), .8)
    s.line('acc', I.reed, acc)
    s.line('acc3', I.reed, parse("""D4:4 | E4:0.001o""", b(10), .3)[:0] + parse("""D4:2 G4:2 | G4:2 C4:2 | F4:2 A3:2 | D4:2 D4:2 | D4:2 G4:2 | G4:2 D4:2 | A3:4 | A3:3 r:1""", b(10), .55))
    s.line('acc3', I.reed, parse('D4:8 | A3:4', b(0), .45)[:2] + parse('A3:4 | A3:2 r:2', b(26), .4))
    s.line('str', I.strings_line, parse("""D5:4 | C5:4 | C5:4 | Bb4:4 | Bb4:4 | C5:2 Bb4:2 | A4:4 | F4:2 A4:2""", b(10), .6) , octave=(0,), att=.18, rel=.25, ahead=.08)
    s.line('str', I.strings_line, parse("""A4:4 | F4:2 A4:2 | Bb4:2 D5:2 | A4:4 | F5:3 D5:1 | C5:4 | Bb4:2 D5:2 | A4:4""", b(18), .8), octave=(0, -12), att=.14, rel=.22, ahead=.07)
    # nylon arpeggios
    ev = []
    pA, pB = prog(chA), prog(chB)
    for p, st, vel in ((prog('Dm %'), 0, .62), (pA, 2, .55), (pB, 10, .5), (pA, 18, .55), (prog('Dm Dm'), 26, .5)):
        prev = None
        for k, d, c in p:
            v = voicing(c, 50, 69, prev, n=4 if len(chord(c)[1]) > 3 else None)
            prev = v
            up = v + [v[0] + 12]
            for j, i in enumerate((0, 2, 1, 2, 3, 2, 1, 2)):
                if j * .5 < d and not (st == 26 and k + j * .5 > 5):
                    ev.append(Ev(b(st) + k + j * .5, 1.2, up[min(i, len(up) - 1)], vel * (1.0 if j % 4 == 0 else .8), ''))
    s.line('gtr', I.nylon, ev, voices=4)
    s.poly('gtr', lambda m, d, v, r: I.nylon([I.N(0, d, m, v, '')], secs(d + .3), r, voices=1), [Ev(b(27), 4, m, .6, '') for m in (38, 45, 50, 53, 57)], strum=.035)
    bp1 = [[(0, 1.4, 0, 1), (1.5, .5, 7, .7), (2, 1.3, 0, .9), (3.5, .5, 'a', .7)], [(0, 1.4, 0, 1, '~'), (1.5, .5, 0, .7), (2, .7, 7, .85), (2.75, .7, 12, .7, '~'), (3.5, .5, 'a', .7)]]
    s.line('bass', I.bass_fingered, bassline(pA, b(2), bp1, 33, .8, sc) + bassline(pB, b(10), bp1, 33, .8, sc) + bassline(pA, b(18), bp1, 33, .85, sc) + parse('D2:4 | D2:3', b(26), .7), tone=.75)
    M = ['D..T..T.D.kT.kT.', 'D.kT.kT.D..T.kTk']
    darb(s, 'darb', M, range(4, 10), f0=88, tone=.95)
    darb(s, 'darb', M + ['D.kT.kT.D.kTtkTk'], range(10, 26), f0=88, tone=.95)
    darb(s, 'darb', ['D.......D.......', 'D...............'], [26, 27], f0=88, tone=.95)
    riq(s, 'riq', ['x..X..X.x..X..X.'], range(10, 26))
    s.drum('shk', lambda v, r: D.shaker(v, r, 4800, 12000, .03, .07), ['o.g.x.g.o.g.x.g.'], range(6, 26), pan=-.3)
    s.drum('frame', lambda v, r: D.frame_drum('doum', v, r, 58), ['x...............', 'x.......o.......'], list(range(2, 26)))
    s.fx('acc', lambda x: hp(x, 200, 1))
    s.fx('acc3', lambda x: hp(lp(x, 2600, 1), 180, 1))
    s.fx('gtr', lambda x: hp(x, 130, 1))
    s.level(oud=-23, acc=-24.5, acc3=-33, str=-28, gtr=-30, bass=-26.5, darb=-27, riq=-40, shk=-42, frame=-33)
    s.bus['gtr'] = np.stack([s.bus['gtr'][0] * 1.2, s.bus['gtr'][1] * .75])
    s.bus['acc3'] = dsp.haas(dsp.to_mono(s.bus['acc3']), .5)
    s.echo({'oud': .25, 'acc': .18}, .75, 1.0, .36, 1.0, lpf=2600)
    s.send(space('plate'), {'oud': .26, 'acc': .26, 'gtr': .2, 'echo': .3, 'darb': .10, 'acc3': .2}, 1.0)
    s.send(space('hall'), {'str': .45, 'riq': .3}, 1.0, 'hall')
    s.send(space('room'), {'darb': .25, 'frame': .1, 'shk': .2}, 1.0, 'room')
    report(s, sc)
    finish(s, 'radio_med_2', 'Last Bus to the Sea', 'האוטובוס האחרון לים', 'pop', out=2.8)


# ================================================================ (b) techno and house
@track
def radio_techno_1():
    """Basement, No Sign: 128 bpm, A phrygian, rolling low end, acid line, a reed flute lost in the smoke"""
    s = Song('techno1', 128, 40, tail=4.0)
    b, r = s.b, s.rng('fx')
    sc = scale('A', PHRYGIAN)
    brk = range(16, 22)
    on = [q for q in range(40) if q not in brk]
    k = s.drum('kick', lambda v, r: D.kick_909(v, r, 55, 245, .33, .026, 2.6, .30), 'XXXX', on, step=1, ht=0, hv=.01)
    m = dsp.to_mono(s.bus['kick'])
    rb = dsp.to_mono(conv(np.stack([m, m]), space('club')))[:s.n]
    rb = sat(dsp.unit(lp(hp(rb, 36, 2), 105, 3)) * .4, 2.4)
    s.add('rumble', rb * dsp.duck(s.n, k, 1.0, .004, .085, .12))
    # acid
    P1 = [(0, 45, 1, 0), (2, 45, 0, 0), (3, 57, 0, 1), (5, 46, 0, 0), (6, 45, 0, 1), (8, 48, 1, 0), (10, 45, 0, 0), (11, 57, 1, 1), (13, 43, 0, 0), (14, 45, 0, 0), (15, 46, 0, 1)]
    P2 = [(0, 45, 1, 0), (2, 57, 0, 0), (3, 45, 0, 0), (4, 48, 0, 1), (6, 45, 1, 0), (7, 46, 0, 1), (9, 45, 0, 0), (10, 55, 1, 0), (11, 57, 0, 1), (13, 45, 0, 0), (14, 48, 1, 1)]
    steps = [(bar * 16 + a, n_, ac, sl) for bar in range(2, 40) for a, n_, ac, sl in (P1 if bar % 4 < 3 else P2)]
    cut = bars_curve(s, [(0, 170), (4, 230), (8, 420), (16, 1150), (16.2, 380), (20, 700), (21.9, 2900), (22, 620), (30, 2300), (34, 1500), (40, 200)], True)
    ac = I.acid(steps, s.beat / 4, s.n, s.rng('acid'), cut, .84, 2.3, .17, 2.8, .35)
    s.add('acid', dsp.chorus(eq(hp(ac, 90, 2), ('peak', 1100, 3, .8)), .25, 1.5, 6, .25))
    # hats, claps, hand drum through a delay
    s.drum('hat', lambda v, r: D.hat_e(v, r, k=1.05), ['g.o.g.o.g.o.g.og'], [q for q in range(2, 40) if q not in brk], pan=.2, ht=.002)
    s.drum('ohat', lambda v, r: D.hat_e(v, r, True), ['..x...x...x...x.'], [q for q in range(4, 38) if q not in brk], ht=.001, pan=-.12)
    s.drum('ride', lambda v, r: D.ride(v, r), ['x.x.x.x.x.x.x.x.'], range(26, 36), pan=.3, ht=.002)
    s.drum('clap', D.clap_e, ['....X.......X...', '....X.......X..o'], [q for q in range(8, 38) if q not in brk], ht=.002)
    darb(s, 'perc', ['..t..tk...t..T.k', '..t..tk..kt..Tk.'], [q for q in range(6, 40) if q not in (20, 21)], tone=1.45, ht=.003)
    # stab
    st = []
    for bar in list(range(8, 16)) + list(range(22, 36)):
        c = (46, 58, 62, 65) if bar % 4 == 3 else (45, 60, 64, 67)
        for q in ((.75, 1.5, 2.75) if bar % 2 == 0 else (.75, 1.5)):
            st += [Ev(b(bar, q), .22, n_ if n_ > 50 else n_ + 12, .8, '') for n_ in c]
    s.poly('stab', lambda m, d, v, r: I.supersaw(m, .10, v, r, 3, .07, 750, 2.4, .003, .14, 1.4, .8), st, ht=.001)
    # break
    for bar, ch in ((16, (45, 52, 57, 60, 67)), (18, (46, 53, 58, 62, 65)), (20, (45, 52, 57, 60, 64))):
        if 'pad' not in s.bus:
            s.bus['pad'] = np.zeros((2, s.n))
        s.clip('pad', I.pad(ch, 2 * 4 * s.beat, .8, r, 900, .5, 1.0, 1.0), b(bar))
        s.log += [('pad', b(bar), 8, n_, .5) for n_ in ch]
    s.line('ney', I.ney, parse("E5:2.5v F5:.5 E5:1 | D5:.5 C5:.5 Bb4:1 A4:2v | F4:.5 G4:.5 Bb4:1 D5:1v C5:.5 Bb4:.5 | C5:.25 Bb4:.25 A4:1.5v r:2", b(16), .85), breath=.2)
    s.line('ney', I.ney, parse("r:2 E5:.5 F5:.5 E5:1v | r:4 | r:2 G5:.5 F5:.25 E5:.25 D5:.5 E5:.5v | r:4", b(30), .7), breath=.2)
    s.drum('roll', lambda v, r: D.snare_e(v, r, 210), ['g...g...g...g...', 'g.g.g.g.o.o.o.o.', 'ooooxxxxXXXX....'], [19, 20, 21], ht=.001)
    s.clip('fx', D.riser(7.5 * s.beat, r, 260, 7500) * .5, b(20))
    s.clip('fx', D.crash(1.0, r, 1.15) * .5, b(22))
    s.clip('fx', D.crash(.8, r) * .35, b(8))
    boom = np.sin(dsp.phase(np.geomspace(90, 38, secs(1.8)))) * dsp.dec(secs(1.8), 1.7)
    s.clip('fx', boom * .5, b(16))
    rev = D.crash(.9, r)[::-1]
    s.clip('fx', rev * .4, b(8) - len(rev) / SR / s.beat)
    # a drop melody on glassy fm
    L = "E5:.75 F5:.75 E5:.5 D5:.75 C5:.75 Bb4:.5 | A4:.75 Bb4:.75 C5:.5 Bb4:.75 A4:1.25"
    s.poly('lead', lambda m, d, v, r: I.bell(m, .55, v, r, 2.01, 2.6) + .5 * dsp.to_mono(I.supersaw(m, .2, v, r, 3, .1, 1600, 1.6, .003, .35))[:secs(.55)],
           sum((parse(L, b(q), .8) for q in (24, 28, 32)), []), ht=.002)
    tx = shaped(s.n, r, [(60, -10), (200, -4), (900, 0), (3000, -6), (9000, -10)], 2)
    s.add('tex', tx * bars_curve(s, [(0, 1), (16, .7), (21, 2), (22, .6), (40, 1)]))
    dk = dsp.duck(s.n, k, .8, .003, .03, .17)
    for p, a in (('acid', .55), ('stab', .8), ('lead', .5), ('tex', .9), ('ohat', .25)):
        s.fx(p, lambda x, a=a: x * (1 - a + a * dk))
    s.level(kick=-23.5, rumble=-31, acid=-26, hat=-39, ohat=-35, ride=-37, clap=-31, perc=-32, stab=-30, pad=-28, ney=-28, roll=-33, lead=-29, tex=-46, fx=-33)
    auto(s, 'acid', [(0, -7), (4, -4), (8, 0), (16, 1), (16.1, -5), (21.9, 0), (22, 0), (35, 0), (40, -6)])
    s.echo({'stab': .5, 'perc': .35, 'acid': .10, 'lead': .4, 'ney': .3}, .75, 1.0, .45, 1.0, lpf=3000, hpf=350)
    s.fx('echo', lambda x: x * (.35 + .65 * dk))
    s.send(space('plate'), {'clap': .35, 'perc': .3, 'stab': .25, 'roll': .4, 'lead': .3}, 1.0)
    s.send(space('big'), {'ney': .7, 'pad': .5, 'fx': .35, 'echo': .25}, 1.0, 'big')
    s.fx('big', lambda x: x * (.5 + .5 * dk))
    report(s, sc)
    finish(s, 'radio_techno_1', 'Basement, No Sign', 'מרתף בלי שלט', 'club', drive=1.5, out=3.2)


@track
def radio_techno_2():
    """Rooftop Sunrise: 122 bpm deep house in C minor"""
    s = Song('techno2', 122, 40, tail=4.0, swing=.10, unit=.25)
    b, r = s.b, s.rng('fx')
    sc = scale('C', MINOR)
    brk = range(16, 20)
    k = s.drum('kick', lambda v, r: D.kick_909(v, r, 50, 190, .28, .022, 1.9, .16), 'XXXX', [q for q in range(38) if q not in brk], step=1, ht=0, hv=.01)
    P = prog('Cm9 % Abmaj9 Gm7')
    rh = [[(0, .4, .8), (.75, .3, 1), (2.5, .35, .9), (3.25, .25, .7)], [(.5, .3, .9), (1.25, .3, .7), (2.5, .5, 1)]]
    N1 = """G4:1.5 Bb4:.5 C5:2v | r:.5 D5:.5 Eb5:.5 D5:.5~ C5:1 Bb4:1 | C5:1.5 Eb5:.5~ G5:1.5v F5:.5 | D5:2.5v r:1.5 |
            G5:1.5 F5:.5~ Eb5:1 D5:1 | C5:1 D5:.5 Eb5:.5~ C5:2v | Ab4:.5 C5:.5 Eb5:1 D5:.5 C5:.5 Bb4:1 | G4:3v r:1"""
    ney = parse(N1, b(8), .8) + parse(N1, b(28), .8)
    ch = []
    for q in list(range(0, 40, 4)):
        if q != 16:
            ch += comp(P, b(q), rh, 55, 74, .75, True, mel=ney)
    s.poly('stab', lambda m, d, v, r: I.rhodes(m, d, v, r, 1.4), ch, strum=.004)
    s.poly('stab2', lambda m, d, v, r: I.supersaw(m, .12, v, r, 4, .09, 900, 1.6, .004, .16, .9, .9), ch, log=False)
    lpf = bars_curve(s, [(0, 420), (4, 1200), (8, 3500), (16, 3500), (20, 5000), (34, 5000), (40, 500)], True)
    s.fx('stab', lambda x: dsp.phaser(svf(x, lpf * 1.6, .7, 'lp'), 350, 1500, .13, .25, 4, .35))
    s.fx('stab2', lambda x: svf(hp(x, 220, 2), lpf, .7, 'lp'))
    bp_ = [[(.5, .35, 0, .95), (.75, .18, 0, .6), (1.5, .4, 0, 1), (2.25, .2, 7, .6), (2.5, .4, 0, .9), (3.5, .4, 'a', .8)],
           [(.5, .35, 0, .95), (1.25, .2, 12, .6), (1.5, .4, 0, 1), (2.5, .3, 0, .9), (2.75, .2, 7, .65), (3.25, .2, 10, .6), (3.5, .4, 'a', .85)]]
    bl = []
    for q in range(4, 36, 4):
        if q != 16:
            bl += bassline(P, b(q), bp_, 31, .9, sc)
    s.poly('bass', lambda m, d, v, r: I.sub_bass(m, d, v, r, 1.9, .004, .05, .30) + .22 * lp(I.pulse(np.full(secs(d + .05), float(dsp.mtof(m + 12))), pw=.3), 700, 2) * fade(np.ones(secs(d + .05)), .004, .05) * v, bl, ht=.002)
    # percussion
    full = [q for q in range(8, 38) if q not in brk]
    s.drum('shk', lambda v, r: D.shaker(v, r, 5000, 13000, .02, .05), ['gogxgogxgogxgogx'], [q for q in range(0, 40) if q not in (18, 19)], pan=.3, ht=.003)
    s.drum('ohat', lambda v, r: D.hat_e(v, r, True, .95, .22), ['..x...x...x...x.'], [q for q in range(4, 36) if q not in brk], pan=-.15, ht=.002)
    s.drum('clap', lambda v, r: D.clap_e(v, r) + np.pad(.5 * D.clap(v, r, 5), (0, secs(.42) - secs(.35))), ['....X.......X...'], full, ht=.002)
    darb(s, 'perc', ['..p..p....p.t.k.', '..p..P..k.p.t.tk'], [q for q in range(6, 38) if q not in brk], tone=1.1, pan=.25)
    s.drum('rim', D.rim_e, ['...x..x....x....'], range(20, 36), pan=-.35)
    riq(s, 'riq', ['..g.o..g..g.o.g.'], range(20, 36))
    # leads
    s.line('ney', I.ney, ney, breath=.13)
    s.poly('rhodes', lambda m, d, v, r: I.rhodes(m, d, v, r, 1.1), parse("""r:.5 G5:.25 F5:.25 Eb5:.5 C5:.5 D5:.5 Eb5:.25 D5:.25 C5:1 | Bb4:.5 C5:.25 D5:.25 Eb5:1 r:.5 D5:.25 C5:.25 G4:1 |
           Ab4:.5 C5:.5 Eb5:.5 G5:.5 F5:.5 Eb5:.5 C5:1 | D5:.5 F5:.25 D5:.25 Bb4:.5 G4:.5 r:2""", b(16), .75))
    ar, prev = [], None
    for bar in range(20, 36):
        c = voicing(at(P, (bar % 4) * 4), 60, 77, prev, True)
        prev = c
        o = c + [q + 12 for q in c]
        for i, x in enumerate('x.xx.x.xx.x.xx.x' if bar % 2 == 0 else 'x.x.xx.x.xx.x.x.'):
            if x == 'x':
                ar.append(Ev(b(bar, i / 4), .3, o[(i * 3 + bar) % len(o)], (.8 if i % 4 == 0 else .5) + .12 * np.sin(bar * .9 + i * .4), ''))
    s.poly('bell', lambda m, d, v, r: I.bell(m, .5, v, r, 3.01, 1.5), ar, ht=.003)
    auto(s, 'bell', [(0, 0), (20, -8), (24, 0), (28, 0), (28.2, -5), (36, -5), (40, -9)])
    s.bus['pad'] = np.zeros((2, s.n))
    for bar in (8, 12, 16, 20, 24, 28, 32, 36):
        for q, (o, c) in enumerate((((0, 8), (48, 55, 58, 67)), ((8, 4), (44, 51, 55, 60, 67)), ((12, 4), (43, 50, 58, 62, 65)))):
            s.clip('pad', I.pad(c, o[1] * s.beat, .8, r, 1100, .5, 1.1, .6, 4), b(bar) + o[0])
            s.log += [('pad', b(bar) + o[0], o[1], n_, .4) for n_ in c]
    s.line('str', I.strings_line, parse("G5:8 | Eb5:4 | F5:4 | G5:8 | Eb5:4 | G5:2 F5:2", b(28), .6), octave=(0, -12), att=.4, rel=.4, ahead=.15)
    s.clip('fx', D.riser(3.9 * s.beat * 2, r, 300, 8000, False) * .4, b(18))
    s.clip('fx', D.crash(.9, r) * .4, b(20))
    s.clip('fx', D.crash(.8, r) * .3, b(8))
    s.clip('fx', D.crash(.8, r) * .3, b(28))
    s.drum('clap', D.clap_e, ['............x.xx'], [19])
    s.add('tex', shaped(s.n, r, [(100, -8), (400, -3), (2000, 0), (7000, -5), (13000, -14)], 2))
    dk = dsp.duck(s.n, k, .85, .003, .03, .20)
    for p, a in (('stab', .55), ('stab2', .75), ('bass', .55), ('pad', .95), ('str', .6), ('bell', .35), ('tex', .8), ('ney', .15)):
        s.fx(p, lambda x, a=a: x * (1 - a + a * dk))
    s.level(kick=-24.5, bass=-26, stab=-27.5, stab2=-32, shk=-39, ohat=-36, clap=-31, perc=-33, rim=-40, riq=-41, ney=-26, rhodes=-26, bell=-31, pad=-32, str=-33, fx=-35, tex=-48)
    s.echo({'stab': .22, 'bell': .5, 'ney': .30, 'rhodes': .3, 'perc': .2}, .75, 1.0, .45, 1.0, lpf=3200, hpf=300)
    s.fx('echo', lambda x: x * (.5 + .5 * dk))
    s.send(space('plate'), {'clap': .4, 'stab': .3, 'bell': .35, 'rhodes': .4, 'perc': .3, 'rim': .4}, 1.0)
    s.send(space('big'), {'ney': .5, 'str': .6, 'pad': .4, 'fx': .4, 'echo': .2}, 1.0, 'big')
    s.fx('big', lambda x: x * (.45 + .55 * dk))
    report(s, sc)
    finish(s, 'radio_techno_2', 'Rooftop Sunrise', 'זריחה על הגג', 'club', drive=1.3, out=3.4)


# ================================================================ (c) boulevard jazz
def walk(pr, start, r, lo=28, hi=48, home=36):
    """quarter-note walking bass: root on the change, chord tones in the middle, a half or whole step into the next root"""
    out, prev = [], home
    for i, (b0, d, c) in enumerate(pr):
        root, iv = chord(c)
        nroot = chord(pr[(i + 1) % len(pr)][2])[0]
        near = lambda pc, p: min((q for q in range(lo, hi + 1) if q % 12 == pc), key=lambda q: abs(q - p) + .15 * abs(q - home))
        seq = [near(root, prev)]
        target = near(nroot, seq[0] + r.choice([-3, 3]))
        tones = [q for q in range(lo, hi + 1) if (q - root) % 12 in {t % 12 for t in iv}]
        nb = int(round(d))
        for k in range(1, nb):
            p = seq[-1]
            if k == nb - 1:
                o = [q for q in (target - 1, target + 1, target - 2, target + 2) if lo <= q <= hi and q != p]
                seq.append(min(o, key=lambda q: abs(q - p) + r.uniform(0, 2.5)))
            else:
                goal = p + (target - p) / (nb - k) * 1.4 + r.normal(0, 2.5)
                o = [q for q in tones if q not in seq[-2:]]
                seq.append(min(o, key=lambda q: abs(q - goal)))
        prev = seq[-1]
        for k, p in enumerate(seq):
            out.append(Ev(start + b0 + k, .92, p, (.80 if (b0 + k) % 2 == 0 else .88) * r.uniform(.94, 1.05), ''))
            if r.random() < .10:
                out.append(Ev(start + b0 + k + .5, .3, p, .42, 's'))
    return out


@track
def radio_jazz_1():
    """Boulevard Ficus: piano trio, medium swing in F, AABA"""
    s = Song('jazz1', 132, 40, tail=3.6, swing=.30, unit=.5)
    b, r = s.b, s.rng('perf')
    A = 'Fmaj7 D7b9 Gm9 C13 Am7 D7b9 Gm9/C13 F69'
    A_ = 'Fmaj7 D7b9 Gm9 C13 Am7 D7b9 Gm9/C13 F69/C13'
    B = 'Bbmaj7 Eb9 Fmaj7 % Bm7b5 E7b9 Am7/D7b9 Gm9/C13'
    intro, coda = 'Gm9 C13 Am7/D7b9 Gm9/C13', 'Am7/D7b9 Gm9/C13 F69 F69'
    form = [(intro, 0), (A_, 4), (A_, 12), (B, 20), (A, 28), (coda, 36)]
    M1 = """r:.5 A4:1 C5:.5 E5:1 D5:.5 C5:.5 | Eb5:1! D5:.5 C5:.5 A4:1 F#4:1 | G4:1.5 Bb4:.5 D5:1 C5:.5 Bb4:.5 | A4:2 r:1 G4:.5 A4:.5 |
            C5:1.5! A4:.5 E4:1 G4:1 | F#4:.5 A4:.5 C5:.5 Eb5:.5 D5:1! C5:1 | Bb4:.5 A4:.5 G4:.5 F4:.5 E4:1 D4:.5 E4:.5 | F4:2 r:2"""
    M2 = """r:.5 A4:.5 C5:.5 E5:.5 G5:1! E5:.5 C5:.5 | Eb5:.5 F#5:.5 A5:.5 F#5:.5 Eb5:1 D5:.5 C5:.5 | D5:1! Bb4:.5 A4:.5 G4:.5 A4:.5 Bb4:.5 D5:.5 | E5:1.5! D5:.5 Bb4:.5 A4:.5 r:1 |
            r:.5 G4:.5 A4:.5 C5:.5 E5:1! D5:.5 C5:.5 | A4:.5 F#4:.5 A4:.5 C5:.5 Eb5:.5 D5:.5 C5:1 | Bb4:.5 D5:.5 F5:.5 D5:.5 E5:.5 C5:.5 A4:.5 G4:.5 | A4:1.5! F4:.5 r:2"""
    MB = """D5:1! F5:1.5 D5:.5 A4:1 | G4:.5 Bb4:.5 Db5:1 F5:1! Eb5:1 | C5:2.5 A4:.5 C5:.5 D5:.5 | G4:2 r:2 |
            A4:1! B4:.5 D5:.5 F5:1 D5:1 | E5:.5! D5:.5 B4:.5 G#4:.5 F4:1 E4:1 | G4:1 C5:1 F#4:.5 A4:.5 C5:1! | Bb4:1 D5:.5 Bb4:.5 A4:1 E4:1"""
    MI = "r:4 | r:2.5 G4:.5 A4:.5 C5:.5 | E5:1! C5:.5 A4:.5 F#4:1 A4:.5 C5:.5 | Bb4:1 A4:.5 G4:.5 E4:1! r:1"
    MC = "C5:1.5! A4:.5 F#4:1 A4:1 | Bb4:.5 A4:.5 G4:.5 F4:.5 E4:1 G4:1 | F4:.5! G4:.5 A4:.5 C5:.5 D5:.5 F5:.5 G5:1 | A5+E5+C5:3.5! r:.5"
    mel = parse(MI, b(0), .72) + parse(M1, b(4), .78) + parse(M2, b(12), .80) + parse(MB, b(20), .80) + parse(M1, b(28), .8) + parse(MC, b(36), .78)
    s.poly('piano', I.piano, mel, ahead=-.012, ht=.008, hv=.09)
    # last A in octaves with a third inside, block-chord style
    s.poly('piano', I.piano, [e._replace(m=e.m + 12, v=e.v * .8) for e in parse(M1, b(28), .8)], ahead=-.014, ht=.006, log=False)
    pats = [[(0, 1.3, .8), (1.5, .4, .95)], [(1.5, .4, .9), (3.5, .45, .8)], [(.5, .5, .8), (2, 1.2, .9)], [(0, .5, .75), (2.5, .5, .95)], [(1, 1.2, .8), (3.5, .45, .9)]]
    for cs, st in form:
        p = prog(cs)
        nb = len(cs.split())
        rh = [pats[r.integers(len(pats))] for _ in range(nb)]
        if st == 36:
            rh[2], rh[3] = [(0, 1.5, .8), (2.5, .5, .9)], [(0, 3.8, .75)]
        s.poly('comp', I.piano, comp(p, b(st), rh, 50, 66, .50, True, n=4, mel=mel), ahead=-.006, ht=.008, strum=.004)
    bl = []
    for cs, st in form:
        bl += walk(prog(cs), b(st), r)
    bl = [e for e in bl if e.b < b(38)] + parse('F2:1 A2:1 C3:1 E2:1 | F2:3.5', b(38), .85)
    s.line('bass', I.upright, bl, ahead=.004, ht=.007)
    # drums: brushes, ride in the bridge and the last A
    br = [q for q in range(0, 38) if not (20 <= q < 36)]
    s.bus['brush'] = np.zeros((2, s.n))
    for bar in range(0, 39):
        for h in (0, 2):
            y = D.brush_swirl(2.15 * s.beat, .8 if h else .7, r)
            s.clip('brush', dsp.haas(y, .3 if h else -.1), b(bar, h) - .06, .8 if bar in br else .45)
    s.drum('tap', D.brush_tap, ['x...X.o.x...X.o.', 'x...X.o.x.o.X.o.'], br, pan=.12, ht=.006)
    s.drum('ride', D.ride, ['x...X.o.x...X.o.', 'x...X.o.x.o.X.o.', 'x...X.o.x...X.oo'], range(20, 38), pan=.32, ht=.006)
    s.drum('ride', D.ride, ['X...............'], [39], pan=.32)
    s.drum('snare', D.brush_tap, ['..........g.....', '......g.......o.', '..g.......o.....', '......o...g...o.'], range(20, 36), pan=.1, ht=.008)
    s.drum('snare', D.brush_tap, ['........x.oxX.xx'], [3, 11, 19, 35], pan=.1)
    s.drum('foot', lambda v, r: D.hat(v, r, .05, True), ['....x.......x...'], range(0, 38), pan=-.2, ht=.005)
    s.drum('kick', lambda v, r: D.kick(v, r, 58, 105, .24, .2), ['g...g...g...g...', 'g...g...g...g.o.'], range(0, 38), ht=.006)
    s.drum('kick', lambda v, r: D.kick(v, r, 58, 105, .24, .2), ['o...............'], [39])
    s.level(piano=-23.5, comp=-29, bass=-25.5, brush=-39, tap=-34, ride=-35, snare=-37, foot=-41, kick=-35)
    s.fx('comp', lambda x: eq(dsp.width(x, 1.2), ('peak', 300, -2, .8)))
    s.fx('piano', lambda x: eq(x, ('peak', 2600, 2, .7)))
    s.send(space('room'), {'piano': .30, 'comp': .30, 'bass': .10, 'tap': .5, 'ride': .4, 'snare': .5, 'brush': .4, 'foot': .4, 'kick': .3}, 1.0, 'room')
    s.send(space('plate'), {'piano': .16, 'comp': .12, 'tap': .10}, 1.0)
    report(s, None, skip=('bass',))
    finish(s, 'radio_jazz_1', 'Boulevard Ficus', 'פיקוס בשדרה', 'jazz', glue=1.6, drive=1.1, eq_amount=.7, out=3.0)


@track
def radio_jazz_2():
    """Cold Brew, No Rush: dusty 78 bpm, Rhodes ninths and a vibraphone"""
    s = Song('jazz2', 78, 24, tail=4.0, swing=.18, unit=.25)
    b, r = s.b, s.rng('perf')
    A, B = 'Fm9 Bb13 Ebmaj9 Cm9', 'Abmaj9 Gm7 Fm9 G7#5'
    rh = [[(0, 1.6, .8), (1.75, .5, .55), (2.5, 1.3, .75)], [(0, 1.4, .8), (2, .4, .5), (2.75, 1.1, .75)]]
    form = [(A, 0), (A, 4), (A, 8), (B, 12), (A, 16), (B, 20)]
    V1 = """Ab4:.5 C5:.5 Eb5:1.5 C5:.5 r:1 | D5:.5 C5:.5 G4:1 r:.5 F4:.5 G4:1 | Bb4:1.5! G4:.5 F4:.5 G4:1.5 | r:1 Eb5:.5 D5:.5 Bb4:.5 C5:1.5 |
            r:.5 C5:.25 Eb5:.25 G5:1! F5:.5 Eb5:.5 C5:1 | D5:.75 C5:.25 D5:.5 F5:.5 G4:1 r:1 | Bb4:.5 D5:.5 F5:1 D5:.5 Bb4:.5 G4:1 | r:.5 G4:.5 Bb4:.5 C5:1.5 r:1"""
    V2 = """C5:1! Eb5:.5 G5:1.5 F5:.5 Eb5:.5 | D5:1.5 Bb4:.5 G4:1 r:1 | Ab4:.5 Bb4:.5 C5:1 Eb5:1 C5:1 | B4:2.5! r:1.5"""
    V3 = """r:1 C5:.5 Eb5:.5 G5:1 Ab5:.5 G5:.5 | F5:1! D5:.5 C5:.5 D5:1 G4:1 | Bb4:.75 C5:.25 D5:.5 F5:.5 G5:1! D5:1 | Eb5:1.5 D5:.5 Bb4:.5 C5:1 r:.5"""
    V4 = """C5:1! Eb5:.5 G5:1.5 F5:.5 Eb5:.5 | D5:1.5 Bb4:.5 G4:1 r:1 | Ab4:.5 G4:.5 F4:1 G4:.5 Ab4:.5 C5:1 | Bb4:3.5 r:.5"""
    mel = parse(V1, b(4), .75) + parse(V2, b(12), .78) + parse(V3, b(16), .75) + parse(V4, b(20), .72)
    s.poly('vibes', I.vibes, mel, ahead=-.02, ht=.012)
    ch = []
    for cs, st in form:
        ch += comp(prog(cs), b(st), rh, 53, 71, .62, True, n=4, mel=mel)
    ch = [e for e in ch if e.b < b(23)] + [Ev(b(23), 3.6, m, .6, '') for m in (55, 58, 62, 65)]
    s.poly('rhodes', lambda m, d, v, r: I.rhodes(m, d, v, r, 1.0), ch, strum=.012, ht=.010)
    bp1 = [[(0, 1.2, 0, 1), (1.75, .4, 0, .6), (2.5, .9, 7, .8), (3.5, .45, 'a', .65)], [(0, 1.2, 0, 1), (1.5, .4, 7, .65), (2.5, .7, 12, .75), (3.25, .5, 'a', .65)]]
    bl = []
    for cs, st in form[1:]:
        bl += bassline(prog(cs), b(st), bp1, 31, .85, scale('Eb', MAJOR))
    bl = [e for e in bl if e.b < b(23)] + [Ev(b(23), 3.4, 39, .8, '')]
    s.line('bass', I.bass_fingered, bl, tone=.6, ahead=-.012, ht=.008)
    on = list(range(4, 11)) + list(range(12, 23))
    s.drum('kick', lambda v, r: D.kick(v, r, 52, 105, .26, .3), ['X......oX.x.....', 'X.....x...X.....', 'X......oX.x.....', 'X.....x..oX...o.'], on, ht=.006)
    s.drum('snare', lambda v, r: D.snare(v, r, 178, .9, .8, .5) + np.pad(.5 * D.rimshot(v, r), (0, secs(.48) - secs(.25))), ['....X.......X..g', '....X..g....X...'], on, push=.012, ht=.005)
    s.drum('hat', lambda v, r: D.hat(v, r), ['x.o.x.og x.o.xgo.', 'x.o.x.o. x.ogx.o.'], on + [11], pan=.22, ht=.006)
    s.drum('snare', lambda v, r: D.snare(v, r, 178, .9, .8, .5), ['............g.ox'], [11])
    s.drum('shk', lambda v, r: D.shaker(v, r, 4000, 10000, .03, .07), ['..g...g...g...g.'], range(12, 23), pan=-.3)
    s.add('dust', D.crackle(s.n, r, 9))
    s.level(rhodes=-25, vibes=-26, bass=-25.5, kick=-27.5, snare=-28.5, hat=-40, shk=-44, dust=-43)
    s.fx('rhodes', lambda x: dsp.chorus(x, .5, 1.6, 7, .35))
    s.echo({'vibes': .3}, .75, 1.0, .35, 1.0, lpf=2200)
    s.send(space('plate'), {'vibes': .35, 'rhodes': .15, 'snare': .2, 'echo': .3}, 1.0)
    s.send(space('room'), {'kick': .1, 'snare': .3, 'hat': .3, 'rhodes': .2}, 1.0, 'room')
    k = s.drum('_', lambda v, r: np.zeros(8), ['X.......X.......'], on)
    dk = dsp.duck(s.n, k, .35, .004, .04, .25)
    s.bus.pop('_')
    # tape: wow, flutter, soft top, saturation; the crackle stays outside
    dust = s.bus.pop('dust')
    y = s.mix() * (.6 + .4 * dk)
    t = tt(s.n)
    d = 60 + 26 * np.sin(TAU * .55 * t) + 9 * np.sin(TAU * 1.31 * t + 1) + 1.6 * np.sin(TAU * 7.3 * t)
    y = np.stack([dsp.vdelay(c, d) for c in y])
    y = lp(sat(y * undb(8), 1.5, .08) * undb(-8), 7800, 1)
    s.bus = {'tape': y, 'dust': dust}
    report(s, scale('Eb', MAJOR))
    finish(s, 'radio_jazz_2', 'Cold Brew, No Rush', 'קולד ברו בלי לחץ', 'lofi', drive=1.3, out=3.4, br=88)



# ================================================================ (d) hip-hop
def scratch(d, r, wobble=2.0, f=620):
    """a hand on a record: noise and buzz whose pitch follows the hand, cut by the fader"""
    n = secs(d)
    u = np.linspace(0, 1, n)
    pos = np.sin(TAU * wobble * u + r.uniform(-.3, .3))
    v = np.abs(np.gradient(pos)) * n / (TAU * wobble)
    fr = f * (.35 + 1.5 * v)
    y = svf(white(n, r), fr * 1.6, 2.5, 'bp') + .5 * svf(dsp.saw(fr * .5), fr * 2, 2, 'bp')
    gate = np.clip((v - .25) * 6, 0, 1)
    return fade(y * gate, .003, .01)


@track
def radio_hiphop_1():
    """Double Parked: 90 bpm boom-bap, C minor, a dusty piano loop that was never a record"""
    s = Song('hiphop1', 90, 28, tail=3.4, swing=.17, unit=.25)
    b, r = s.b, s.rng('perf')
    sc = scale('C', MINOR) + [11]
    A = "C4+Eb4+G4+D5:.75! r:.25 C4+Eb4+G4+C5:.5 r:.25 Bb3+D4+F4+Bb4:.25 r:1 C4+Eb4+G4:.9 r:.1"
    B = "C4+Eb4+Ab4+C5:.75! r:.25 C4+Eb4+Ab4+C5:.5 r:.5 B3+F4+G4+D5:.75! r:.25 B3+D4+F4:.5 r:.5"
    bars = [q for q in range(0, 27) if q not in (18, 19)]
    ev = []
    for q in bars:
        ev += parse(A if q % 2 == 0 else B, b(q), .72)
    s.poly('piano', I.piano, ev, strum=.006, ht=.008)
    s.poly('piano', I.piano, parse("C4+Eb4+G4+D5:3.6", b(27), .7), strum=.02)
    lo = []
    for q in bars:
        lo += parse("C3+G3:2o r:2" if q % 2 == 0 else "Ab2+Eb3:2o G2+D3:2o", b(q), .5)
    s.poly('piano', I.piano, lo)
    s.line('smp', I.strings_line, sum((parse("G4:2 F4:1 Eb4:1 | Eb4:2 D4:2" if q % 4 == 0 else "G5:2 F5:1 Eb5:1 | Eb5:2 D5:2", b(q), .6) for q in range(0, 26, 2) if q != 18), []), octave=(0,), att=.05, rel=.08, ahead=.03)
    # the loop goes through an old sampler
    x, st_ = s.bus.pop('piano'), s.bus.pop('smp')
    x = x * undb(-22 - dsp.lufs(x)) + st_ * undb(-30 - dsp.lufs(st_))
    t = tt(s.n)
    d = 40 + 16 * np.sin(TAU * .75 * t) + 1.2 * np.sin(TAU * 9 * t)
    x = np.stack([dsp.vdelay(c, d) for c in x])
    x = .5 * x + .5 * dsp.crush(np.clip(x * 2.2, -1, 1), 11, 22050) / 2.2
    flt = bars_curve(s, [(0, 750), (1.6, 900), (2, 4200), (17.9, 4200), (20, 700), (21.9, 5200), (28, 5200)], True)
    s.add('loop', svf(hp(x, 170, 2), flt, .8, 'lp'))
    # bass
    ba = "C2:.75! r:.5 C2:.25 Eb2:.5 r:.5 G1:.5 Bb1:.5 r:.5"
    bb = "Ab1:.75! r:.5 Ab1:.25 C2:.5 G1:.75! r:.25 F1:.5 G1:.5"
    bv = "C2:.75! r:.5 C2:.25 Eb2:.5 r:.25 F2:.25 Eb2:.5~ C2:.5 Bb1:.5"
    bl = []
    for q in range(2, 27):
        bl += parse((bv if q % 4 == 2 else ba) if q % 2 == 0 else bb, b(q), .85)
    s.line('bass', I.bass_fingered, bl + parse("C2:3.4", b(27), .85), tone=.8, ahead=-.008)
    # drums
    on = [q for q in range(2, 27)]
    s.drum('kick', lambda v, r: D.kick(v, r, 56, 140, .25, .55), ['X......o..X.....', 'X..x......X..o..', 'X......o..X.x...', 'X..x...o..X.....'], on, ht=.004)
    s.drum('kick', lambda v, r: D.kick(v, r, 56, 140, .25, .55), ['X...............'], [27])
    s.drum('snare', lambda v, r: D.snare(v, r, 205, 1.15, .7) + np.pad(.45 * D.clap(v, r, 4), (0, secs(.48) - secs(.35))), ['....X.......X...'], on, push=.006, ht=.003)
    s.drum('ghost', lambda v, r: D.snare(v, r, 205, .9, .6, .5), ['.......g.g.....g', '.......g......g.'], on, ht=.006)
    s.drum('hat', lambda v, r: D.hat(v, r), ['x.o.x.ogx.o.xgo.', 'x.o.x.o.x.ogx.o.'], [q for q in on if q not in (18,)], pan=.18, ht=.005)
    s.drum('hat', lambda v, r: D.hat(v, r, .8), ['..............x.'], [5, 9, 13, 17, 21, 25], pan=.18)
    s.drum('snare', lambda v, r: D.snare(v, r, 205, 1.0, .7), ['............o.xx'], [1, 9, 21])
    darb(s, 'perc', ['..t...t.k.t...tk'], list(range(10, 18)) + list(range(22, 27)), pan=-.35, tone=1.1)
    # hook
    H = """r:.5 G4:.5 C5:.75 D5:.25 Eb5:1.5! D5:.5 | C5:.75! Bb4:.25 Ab4:1 B4:1 D5:1 | r:.5 G4:.5 C5:.75 D5:.25 Eb5:1! F5:.5 G5:.5 | F5:.5 Eb5:.5 C5:1 D5:.5! B4:.5 G4:1"""
    s.poly('vibes', I.vibes, parse(H, b(10), .78) + parse(H, b(14), .8) + parse(H, b(22), .8) + parse("C5+Eb5+G5:3", b(26, 0) + 4, .6), ahead=-.012, ht=.010)
    s.line('str', I.strings_line, parse("G5:4 | Ab5:2 G5:2 | G5:4 | Ab5:2 F5:2", b(14), .6) + parse("G5:4 | Ab5:2 G5:2 | G5:4 | Ab5:2 F5:2", b(22), .65), octave=(0, -12), att=.10, rel=.15, ahead=.05)
    for bt, d, w in ((b(18, 0), .5, 1), (b(18, .75), .3, .5), (b(18, 1.5), .7, 2), (b(19, 0), .4, 1), (b(19, 1), .25, .5), (b(19, 1.5), .25, .5), (b(19, 2.5), .8, 2.5), (b(9, 3), .55, 1.5), (b(21, 2.5), .8, 2.5), (b(13, 3.25), .4, 1)):
        s.clip('scr', scratch(d * s.beat, r, w, r.uniform(520, 760)), bt)
    s.add('dust', D.crackle(s.n, r, 12))
    k = s.drum('_', lambda v, r: np.zeros(8), ['X......X..X.....'], on)
    dk = dsp.duck(s.n, k, .4, .004, .03, .16)
    s.bus.pop('_')
    s.fx('loop', lambda x: dsp.width(x, 1.5, 180) * dk)
    s.level(loop=-25.5, bass=-25, kick=-26, snare=-26.5, ghost=-38, hat=-37.5, perc=-38, vibes=-27, str=-32, scr=-32, dust=-44)
    # drum bus: glue and grit
    dr = sum(s.bus.pop(p) for p in ('kick', 'snare', 'ghost', 'hat'))
    c = dsp.compress(dr, -30, 6, .004, .09, 6, makeup=9)
    dr = .75 * dr + .32 * sat(c * 2.0, 2.5) / 2.0
    s.add('drums', dr)
    s.echo({'vibes': .22, 'scr': .3}, .75, .5, .35, 1.0, lpf=2600)
    s.send(space('room'), {'drums': .16, 'perc': .3, 'scr': .2}, 1.0, 'room')
    s.send(space('plate'), {'vibes': .28, 'str': .4, 'loop': .08, 'echo': .3}, 1.0)
    report(s, sc)
    finish(s, 'radio_hiphop_1', 'Double Parked', 'חניה כפולה', 'hiphop', drive=1.5, out=2.8)


@track
def radio_hiphop_2():
    """Ayalon Midnight: 140 bpm half-time trap, E phrygian dominant, bell and ney over an 808"""
    s = Song('hiphop2', 140, 44, tail=4.0)
    b, r = s.b, s.rng('perf')
    sc = scale('E', HIJAZ)
    P = prog('E F E Am/E')
    bell = """B4:1! C5:.5 B4:.5 G#4:1 A4:.5 G#4:.5 | A4:1! C5:.5 A4:.5 F4:2 | B4:1! C5:.5 B4:.5 E5:1 D5:.5 C5:.5 | C5:.5! B4:.5 A4:1 G#4:2"""
    ev = []
    for q in range(0, 44, 4):
        ev += parse(bell, b(q), .72 if q < 32 or q > 35 else .55)
    s.poly('bell', lambda m, d, v, r: I.bell(m, 1.1, v, r, 3.51, 1.4) + .35 * np.pad(I.bell(m + 12, .5, v, r, 2.0, .8), (0, secs(1.1) - secs(.5))), ev, ht=.005)
    s.poly('bell2', lambda m, d, v, r: I.bell(m, .7, v, r, 2.76, 1.0), [e._replace(b=e.b + .5, v=e.v * .5, m=e.m + 12) for e in ev if e.d >= 1 and e.b >= b(8)], ht=.006, log=False)
    s.bus['pad'] = np.zeros((2, s.n))
    for q in range(0, 44, 4):
        for (o, d), c in zip(((0, 4), (4, 4), (8, 4), (12, 2), (14, 2)), ((52, 59, 64), (53, 60, 65, 69), (52, 59, 64), (57, 60, 64, 69), (52, 59, 64))):     # the bell owns the G#
            s.clip('pad', I.pad(c, d * s.beat, .8, r, 800, .4, .35, .4, 4), b(q) + o)
            s.log += [('pad', b(q) + o, d, m, .4) for m in c]
    # 808
    L1 = "E1:1.5! E1:.5 r:1 B1:.5 E2:.5~ | F1:1.5! F1:1 r:.5 F1:.5 F2:.5~ | E1:1.5! E1:.5 r:1 G#1:.5 B1:.5~ | A1:1.5! A1:.5 E1:1.5~ r:.5"
    L2 = "E1:.75! E1:.75 E1:.5 r:1 B1:.5 E2:.5~ | F1:1.5! C2:.5 F1:1~ r:.5 F1:.5 | E1:.75! E1:.75 E1:.5 r:.5 E2:.5 E1:1~ | A1:1.5! A1:.5 E1:1~ B1:.5 E2:.5~"
    n8 = []
    for q, l in ((8, L1), (12, L1), (16, L2), (20, L1), (24, L2), (28, L2), (36, L2), (40, L1)):
        n8 += parse(l, b(q), .9)
    n8 = [e for e in n8 if e.b < b(43)] + parse('E1:4', b(43), .9)
    s.line('b808', I.bass_808, n8, ht=.001, decay=1.1, drive=2.4)
    K1, K2 = ['X.....x.....x...', 'X.....x.......x.', 'X.....x.....x...', 'X.....x...x.....'], ['X..x..x.....x...', 'X.....x.x.......', 'X..x..x...x.....', 'X.....x.x...x...']
    for q, l in ((8, K1), (12, K1), (16, K2), (20, K1), (24, K2), (28, K2), (36, K2), (40, K1[:3])):
        s.drum('kick', lambda v, r: D.kick_909(v, r, 52, 260, .16, .018, 2.6, .45), l, range(q, q + len(l)), ht=.001)
    on = [q for q in range(8, 43) if not 32 <= q < 36]
    s.drum('clap', lambda v, r: D.clap_e(v, r) + .5 * np.pad(D.snare_e(v, r, 200), (0, secs(.42) - secs(.35))), ['........X.......'], on, ht=.001)
    s.drum('clap', lambda v, r: D.clap_e(v, r), ['..............o.', '................', '..............oo', '................'], range(24, 32), ht=.001)
    hatf = lambda v, r: D.hat_e(v, r, k=1.12)
    s.drum('hat', hatf, ['x.x.x.x.x.x.x.x.', 'x.x.x.xxx.x.x.x.', 'x.x.x.x.x.x.x.xx', 'x.x.xxx.x.x.x.x.'], [q for q in range(4, 43) if not 32 <= q < 35], pan=.15, ht=.001)
    s.drum('hat', hatf, ['..................g.o.xx', '........................'], [q for q in on if q % 4 in (1, 2)], step=1 / 6, ht=0, pan=.15)
    s.drum('hat', hatf, ['........................ggooxxxx'], [q for q in on if q % 4 == 3], step=.125, ht=0, pan=.15)
    s.drum('ohat', lambda v, r: D.hat_e(v, r, True, 1.05, .28), ['..........x.....', '................'], on, ht=.001, pan=-.15)
    s.drum('rim', D.rim_e, ['...x......x..x..', '..x...x......x..'], range(16, 43), pan=-.4)
    darb(s, 'perc', ['......t.k.....tk', '..t.....D...t.k.'], [q for q in range(4, 43)], pan=.35, tone=1.05)
    # hook
    N1 = "E5:2v D5:.5 C5:.5~ B4:1 | C5:1.5 A4:.5~ F4:2v | G#4:1 A4:.5 B4:.5~ E5:2v | D5:.5 C5:.5~ B4:1 A4:.5 G#4:1.5v"
    N2 = "E5:1.5 F5:.5~ E5:1 D5:.5 C5:.5 | C5:1 A4:1 C5:2v | B4:.5 C5:.5 D5:.5 E5:.5~ G#5:2v | F5:.5 E5:.5~ C5:1 B4:2v"
    s.line('ney', I.ney, parse(N1, b(24), .85) + parse(N2, b(28), .88) + parse("r:4 | r:2 A4:.5 C5:.5 F5:1v | E5:3v r:1 | r:4", b(32), .7) + parse(N1, b(36), .85) + parse(N2, b(40), .88)[:-2] + parse("B4:.5 A4:.5~ G#4:2.5v", b(43, .5), .8), breath=.17)
    s.line('str', I.strings_line, parse("B4:4 | C5:4 | B4:4 | C5:2 B4:2", b(28), .7) + parse("G#5:4 | A5:4 | B5:4 | A5:2 G#5:2", b(36), .6) + parse("B4:4 | C5:4 | B4:4 | C5:1 B4:3", b(40), .7), octave=(0,), att=.12, rel=.2, ahead=.06)
    for q in (8, 24, 36):
        s.clip('fx', D.crash(.9, r) * .5, b(q))
        w = D.riser(4 * s.beat, r, 300, 9000, False)
        s.clip('fx', w * .35, b(q) - 4)
    s.clip('fx', np.sin(dsp.phase(np.geomspace(120, 34, secs(2.2)))) * dsp.dec(secs(2.2), 2.1) * .7, b(32))
    dk = dsp.duck(s.n, [s.t(e.b) for e in n8 if e.d >= .75], .45, .004, .05, .25)
    for p in ('pad', 'str', 'bell', 'fx'):
        s.fx(p, lambda x, p=p: x * (dk if p == 'pad' else .5 + .5 * dk))
    s.fx('pad', lambda x: hp(x, 160, 1))
    s.level(b808=-22.5, kick=-29, clap=-26.5, hat=-36, ohat=-38, rim=-41, perc=-35, bell=-26.5, bell2=-36, pad=-32, ney=-26, str=-33, fx=-34)
    auto(s, 'bell', [(0, 2), (7.9, 2), (8, 0), (23.9, 0), (24, -4), (31.9, -4), (32, 1), (35.9, 1), (36, -4), (44, -4)])
    s.echo({'bell': .4, 'ney': .32, 'perc': .3, 'rim': .3, 'bell2': .3}, .75, .5, .42, 1.0, lpf=3000, hpf=300)
    s.send(space('big'), {'bell': .30, 'ney': .40, 'str': .5, 'pad': .3, 'fx': .3, 'echo': .2}, 1.0, 'big')
    s.send(space('plate'), {'clap': .28, 'perc': .25, 'rim': .3}, 1.0)
    report(s, sc)
    finish(s, 'radio_hiphop_2', 'Ayalon Midnight', 'איילון בחצות', 'hiphop', drive=1.6, out=3.4)


# ================================================================ (e) surf and indie guitars
def surf_lead(notes, n, r, **k):
    """single coil, bright small amp, spring tank"""
    k = {'t60': 3.6, 'a': .10, 'pos': .10, 'trem': 16.0, 'bright': 1.15, 'voices': 1, **k}
    return I.amp(I.eguitar(notes, n, r, **k), 1.3, bright=True)


@track
def radio_surf_1():
    """Sandals Against the Wind: 160 bpm, E minor, dripping springs"""
    s = Song('surf1', 160, 48, tail=3.2)
    b, r = s.b, s.rng('perf')
    sc = scale('E', MINOR) + [3]
    A = """E3:.5! E3:.5 G3:.5 A3:.5 B3:1! A3:.5 G3:.5 | E3:.5 G3:.5 E3:.5 D3:.5 E3:1.5v r:.5 | A3:.5! A3:.5 C4:.5 D4:.5 E4:1! D4:.5 C4:.5 | A3:.5 C4:.5 A3:.5 G3:.5 A3:1.5v r:.5 |
           G4:1.5! E4:.5 C4:1 E4:1 | F#4:1.5! D4:.5 A3:1 D4:1 | D#4:.5! F#4:.5 A4:.5 F#4:.5 D#4:.5 B3:.5 A3:.5 F#3:.5 | E3:.5! G3:.5 B3:.5 E4:.5 E3:1.5v r:.5"""
    A2 = """E4:2T! G4:1T B4:1T | A4:.5 G4:.5 F#4:.5 G4:.5 E4:1.5T r:.5 | A4:2T! C5:1T E5:1T | D5:.5 C5:.5 B4:.5 C5:.5 A4:1.5T r:.5 |
            G4:1.5! E4:.5 C5:1 G4:1 | F#4:1.5! D4:.5 A4:1 F#4:1 | D#4:.5! F#4:.5 A4:.5 B4:.5 D#5:1T! B4:.5 A4:.5 | E5:2T! E4:1.5v r:.5"""
    B = """B4:2T! D5:1 B4:1 | A4:2.5T! F#4:.5 D4:1 | G4:2T! B4:1 G4:1 | E4:3T r:1 | D4:1! G4:1 B4:1 D5:1 | F#5:2T! E5:1 D5:1 | C5:1.5! E5:.5 C5:1 A4:1 | B4:2T! D#5:1T F#5:1T"""
    chA, chB = 'Em % Am % C D B7 Em', 'G D Em C G D Am B7'
    s.line('lead', surf_lead, parse("E3:3T! r:1 | r:4 | E3:.5! G3:.5 A3:.5 B3:1! r:1.5 | B3:.5! D4:.5 E4:1T! r:2", b(0), .85) + parse(A, b(4)) + parse(A2, b(12)) + parse(B, b(20)) + parse(A, b(28)) + parse(A2, b(40)), ht=.004)
    s.line('lead2', surf_lead, parse(A, b(28), .6, 12), ht=.007)                       # second guitar an octave up
    s.line('dive', lambda q, n, r: surf_lead(q, n, r, glide=1.1), parse("E5:.25! E3:2.5~ r:1.25 | r:4 | B4:.25! B2:2.5~ r:1.25 | B3:.5! D#4:.5 F#4:.5 A4:.5 B4:2T!", b(36), .9))
    # rhythm guitars: chops on 2, 2-and, 4
    chop = [[(1, .22, .9, 's'), (1.5, .22, .75, 's'), (3, .22, 1, 's')], [(0, .3, .7, 's'), (1, .22, .9, 's'), (1.5, .22, .75, 's'), (3, .22, 1, 's'), (3.5, .2, .55, 's')]]
    rg = []
    for cs, st in ((chA, 4), (chA, 12), (chB, 20), (chA, 28), (chA, 40)):
        rg += comp(prog(cs), b(st), chop, 52, 71, .75, n=3)
    rg = [e for e in rg if e.b < b(47)] + [Ev(b(47), 3.5, m, .8, '') for m in (52, 59, 64)]
    s.double('rhy', lambda q, n, r: I.amp(I.eguitar(q, n, r, 3, .3, 2.5, .16, bright=.9), .9), rg, .7, ht=.005)
    bp1 = [[(0, .5, 0, 1), (.5, .5, 0, .7), (1, .5, 7, .85), (1.5, .5, 0, .7), (2, .5, 12, .95), (2.5, .5, 7, .7), (3, .5, 0, .85), (3.5, .5, 'a', .75)],
           [(0, .5, 0, 1), (.5, .5, 0, .7), (1, .5, 0, .85), (1.5, .5, 7, .7), (2, .5, 0, .95), (2.5, .5, 0, .7), (3, .5, 7, .85), (3.5, .5, 'a', .75)]]
    bl = []
    for cs, st in ((chA, 4), (chA, 12), (chB, 20), (chA, 28), (chA, 40)):
        bl += bassline(prog(cs), b(st), bp1, 28, .85, sc)
    br = "E2:.5! E2:.5 G2:.5 A2:.5 B2:.5! A2:.5 G2:.5 E2:.5 | E2:.5! E2:.5 G2:.5 A2:.5 B2:.5! D3:.5 B2:.5 A2:.5"
    bl = [e for e in bl if e.b < b(47)] + parse(br, b(36), .85) + parse(br, b(38), .85) + parse("E2:3.5!", b(47)) + parse("r:4 | r:4 | E2:.5! G2:.5 A2:.5 B2:1! r:1.5 | B1:.5! D2:.5 E2:1! r:2", b(0), .85)
    s.line('bass', I.bass_fingered, bl, tone=1.5, ht=.004)
    s.poly('org', I.organ, comp(prog(chB), b(20), [(0, 3.9, 1)], 60, 76, .6, n=3) + comp(prog(chA), b(40), [(0, 3.9, 1)], 60, 76, .55, n=3, bars=range(7)), ht=.003)
    # drums
    play = [q for q in range(4, 47) if not 36 <= q < 40]
    s.drum('kick', lambda v, r: D.kick(v, r, 60, 130, .22, .5), ['X.......X.x.....', 'X.....x.X.......'], play)
    s.drum('kick', lambda v, r: D.kick(v, r, 60, 130, .22, .5), ['X...X...X...X...'], range(36, 40))
    s.drum('kick', lambda v, r: D.kick(v, r, 60, 130, .22, .5), ['X...............'], [0, 47])
    s.drum('snare', lambda v, r: D.snare(v, r, 192, 1.0, 1.0), ['....X.x.....X...', '....X.x.....X...', '....X.x.....X...', '....X.x...o.X.xx'], play)
    s.drum('snare', lambda v, r: D.snare(v, r, 192, 1.0, 1.0), ['................', '........oooox.x.', '......X.........', '....X...X.X.XXXX'], range(0, 4))
    s.drum('tom', lambda c, v, r: D.tom(v, r, {'1': 165, '2': 125, '3': 92}[c]), ['1.1.3.1.1.3.1.3.', '1.1.3.1.2.2.3.3.', '1.1.3.1.1.3.1.3.', '1.1.1.2.2.2.3.3.'], range(36, 40), levels={'1': .8, '2': .85, '3': .95})
    s.drum('tom', lambda c, v, r: D.tom(v, r, {'1': 165, '2': 125, '3': 92}[c]), ['........1.1.2.3.'], [11, 19, 27, 35], levels={'1': .8, '2': .85, '3': .95})
    s.drum('ride', lambda v, r: D.ride(v, r), ['X.o.x.o.X.o.x.o.'], list(range(20, 28)) + list(range(40, 47)), pan=.35)
    s.drum('hat', lambda v, r: D.hat(v, r, .10), ['X.o.x.o.X.o.x.o.'], [q for q in play if q < 20 or 28 <= q < 36], pan=.3)
    s.drum('crash', lambda v, r: D.crash(v, r), ['X...............'], [0, 4, 12, 20, 28, 36, 40, 47], pan=-.3, hv=.1)
    s.fx('org', lambda x: hp(x, 200, 1))
    s.level(lead=-23, lead2=-31, dive=-27, rhy=-28.5, bass=-26, org=-32, kick=-27.5, snare=-27, tom=-28, ride=-37, hat=-38, crash=-38)
    # springs
    for p, a, pn in (('lead', .75, 0), ('dive', .8, 0), ('rhy', .3, .5), ('lead2', .8, -.4)):
        w = dsp.spring(dsp.to_mono(s.bus[p]))[:s.n]
        w2 = dsp.spring(dsp.to_mono(s.bus[p]), delays=(.0302, .0411, .0467), stages=62)[:s.n]
        w = np.stack([w, w2])
        w = w * undb(dsp.lufs(s.bus[p]) - dsp.lufs(w))
        s.add('spring', w, a * .55)
    s.fx('lead', lambda x: x * (1 + .10 * np.sin(TAU * 6.2 * tt(s.n))))                 # amp tremolo, gentle
    s.send(space('room'), {'kick': .15, 'snare': .5, 'tom': .5, 'hat': .3, 'ride': .3, 'crash': .3, 'rhy': .2, 'bass': .06, 'org': .3}, 1.0, 'room')
    report(s, sc)
    finish(s, 'radio_surf_1', 'Sandals Against the Wind', 'כפכפים נגד הרוח', 'rock', drive=1.4, out=2.8)


def whistle(notes, n, r):
    """somebody whistling on a balcony"""
    p, g, v = I.smooth_pitch(notes, n, r, .09, (5.6, .20, .2), .05, .8)
    f = 440 * 2 ** ((p - 69) / 12)
    e = I.env_gate(g, v, .03, .05)
    ph = dsp.phase(f)
    return (np.sin(ph) + .05 * np.sin(2 * ph) + .02 * np.sin(3 * ph) + .9 * svf(white(n, r), f, 9, 'bp') * .5 + .05 * dsp.bp(white(n, r), 2500, 9000, 1)) * e


@track
def radio_surf_2():
    """Balcony Season: 148 bpm indie pop in D, jangle, fuzz and a whistle"""
    s = Song('surf2', 148, 44, tail=3.4)
    b, r = s.b, s.rng('perf')
    sc = scale('D', MAJOR)
    V, V2, C, BR, OUT = 'D % Bm % G % A %', 'D % Bm %', 'G A D Bm G A D %', 'Em G Bm A', 'G A Bm G G A D D'
    form = [('D % G A', 0), (V, 4), (C, 12), (V2, 20), (BR, 24), (C, 28), (OUT, 36)]
    # twelve-string style arpeggios
    ar, prev = [], None
    pat = (0, 2, 1, 3, 2, 1, 3, 2)
    for cs, st in form:
        for k, d, c in prog(cs):
            v = voicing(c, 57, 74, prev, n=3)
            prev = v
            o = v + [v[0] + 12]
            for j, i in enumerate(pat):
                if j * .5 < d and b(st) + k + j * .5 < b(43):
                    ar.append(Ev(b(st) + k + j * .5, 1.1, o[i], (.78 if j % 4 == 0 else .6), ''))
    clean = lambda q, n, r: I.amp(I.eguitar(q, n, r, 4, .28, 3.2, .12, courses=((0, 1.0), (1203, .38)), bright=1.0), .7, bright=True)
    s.line('jang', clean, ar + [Ev(b(43), 3.8, m, .7, '') for m in (62, 66, 69, 74)], ht=.005)
    s.fx('jang', lambda x: dsp.chorus(x, .7, 2.2, 8, .5))
    # fuzz chords, two takes
    fz, prev = [], None
    pw = {'G': (43, 50, 55), 'A': (45, 52, 57), 'D': (50, 57, 62), 'Bm': (47, 54, 59), 'Em': (40, 47, 52)}
    rh = ((0, 1.4), (1.5, .45), (2, .95), (3, .45), (3.5, .45))
    for cs, st in ((C, 12), (C, 28), (OUT, 36)):
        for k, d, c in prog(cs):
            if b(st) + k < b(43):
                for q, l in rh:
                    fz += [Ev(b(st) + k + q, l, m, .9 if q in (0, 2) else .72, '') for m in pw[c]]
    fz += [Ev(b(43), 3.8, m, .9, '') for m in pw['D']]
    fz += [Ev(b(24) + k, 3.9, m, .8, '') for k, d, c in prog(BR) for m in pw[c]]
    s.double('fuzz', lambda q, n, r: I.amp(I.eguitar(q, n, r, 3, .25, 3.0, .15, bright=.9), 5.5), fz, .85, ht=.005, log=False)
    # tunes
    W = """A4:1 D5:.5 E5:.5 F#5:1.5v E5:.5 | D5:1 A4:2.5v r:.5 | B4:1 D5:.5 E5:.5 F#5:1 A5:1 | F#5:1.5 E5:.5~ D5:2v |
           G5:1.5 F#5:.5~ E5:1 D5:1 | B4:1 D5:2.5v r:.5 | C#5:1 E5:1 A5:1.5v G5:.5 | E5:3v r:1"""
    s.line('whis', whistle, parse(W, b(4), .8, 12) + parse(W, b(20), .8, 12)[:14], ht=.010)
    L = """D5:1.5! B4:.5 D5:1 E5:1 | C#5:1.5! A4:.5 C#5:1 E5:1 | F#5:2.5!v E5:.5 D5:1 | D5:1 C#5:.5 B4:.5~ B4:2v |
           B4:1.5! D5:.5 G5:1 F#5:1 | E5:1.5! C#5:.5 E5:1 A5:1 | F#5:3!v E5:.5 D5:.5~ | D5:3v r:1"""
    Lo = """D5:1.5! B4:.5 G4:1 B4:1 | C#5:1.5! E5:.5 A4:2v | D5:1 F#5:1 B5:2v | D5:1 G5:1 B5:2v | G5:1.5! F#5:.5 D5:1 B4:1 | E5:1.5! C#5:.5 A4:1 C#5:1 | D5:4v"""
    lead = lambda q, n, r: I.amp(I.eguitar(q, n, r, 1, .2, 5.0, .12, bright=1.1), 3.4)
    s.line('lead', lead, parse(L, b(12), .85) + parse(L, b(28), .88) + parse(Lo, b(36), .88) + parse("E4:1! G4:1 B4:2v | D5:1! B4:1 G4:2v | F#4:1! B4:1 D5:2v | E5:2T! C#5:1T E5:1T", b(24), .8))
    s.poly('glock', lambda m, d, v, r: I.bell(m, .9, v, r, 2.756, .9), parse(L, b(28), .6, 12) + [e for e in parse(Lo, b(36), .6, 12)] + parse("F#5:.5 A5:.5 D6:1 A5:1 F#5:1 | r:4 | G5:.5 B5:.5 D6:1 B5:1 G5:1 | E5:.5 A5:.5 C#6:1 E6:2", b(0), .5), log=False)
    bp1 = [[(k * .5, .48, 0 if k != 7 else 'a', 1 if k % 4 == 0 else .75) for k in range(8)], [(k * .5, .48, (0, 0, 0, 7, 12, 12, 7, 'a')[k], 1 if k % 4 == 0 else .75) for k in range(8)]]
    bl = []
    for cs, st in form[1:]:
        bl += bassline(prog(cs), b(st), bp1, 28, .85, sc)
    s.line('bass', I.bass_fingered, [e for e in bl if e.b < b(43)] + parse('D2:3.8!', b(43)), tone=1.5, ht=.004)
    # drums
    vs, cho = list(range(4, 12)) + list(range(20, 24)), list(range(12, 20)) + list(range(28, 43))
    kf, sf = lambda v, r: D.kick(v, r, 57, 135, .24, .5), lambda v, r: D.snare(v, r, 188, 1.05, 1.0)
    s.drum('kick', kf, ['X.....x.X.......', 'X.....x.X.x.....'], vs)
    s.drum('kick', kf, ['X...x...X..xx...', 'X...x..xX...x...'], cho)
    s.drum('kick', kf, ['X...X...X...X...'], range(24, 28))
    s.drum('kick', kf, ['X...............'], [43])
    s.drum('snare', sf, ['....X.......X...', '....X.......X..g'], vs + cho)
    s.drum('snare', sf, ['................', 'g.g.g.g.g.g.g.g.', 'o.o.o.o.o.o.o.o.', 'xxxxxxxxXXXXXXXX'], range(24, 28))
    s.drum('snare', sf, ['............x.xx'], [3])
    s.drum('tom', lambda c, v, r: D.tom(v, r, {'1': 172, '2': 128, '3': 95}[c]), ['........1.1.2.33'], [11, 19, 35], levels={'1': .8, '2': .85, '3': .95})
    s.drum('hat', lambda v, r: D.hat(v, r, .06), ['X.o.x.o.X.o.x.o.'], vs, pan=.3)
    s.drum('hat', lambda v, r: D.hat(v, r, .7), ['..X...X...X...X.'], cho, pan=.3)
    s.drum('crash', lambda v, r: D.crash(v, r), ['X...............'], [12, 16, 28, 32, 36, 40, 43], pan=-.3, hv=.1)
    riq(s, 'tamb', ['x.o.X.o.x.o.X.o.'], cho, pan=-.35)
    s.level(jang=-26.5, fuzz=-25.5, whis=-26.5, lead=-24, glock=-34, bass=-24.5, kick=-25, snare=-26.5, tom=-31, hat=-37, crash=-37, tamb=-40)
    auto(s, 'jang', [(0, 3), (3.9, 3), (4, 0), (11.9, 0), (12, -4), (19.9, -4), (20, 0), (24, 0), (28, -4), (43, -4), (43.1, 0)])
    s.echo({'whis': .3, 'lead': .22, 'glock': .3}, 1.0, .75, .33, 1.0, lpf=2800)
    s.send(space('plate'), {'whis': .35, 'lead': .22, 'jang': .22, 'glock': .4, 'snare': .22, 'echo': .3}, 1.0)
    s.send(space('room'), {'kick': .15, 'snare': .5, 'tom': .5, 'hat': .3, 'crash': .3, 'tamb': .4, 'fuzz': .2, 'bass': .05}, 1.0, 'room')
    report(s, sc)
    finish(s, 'radio_surf_2', 'Balcony Season', 'עונת המרפסות', 'rock', drive=1.4, out=3.0)



if __name__ == '__main__':
    for nm_ in (sys.argv[1:] or SOUNDS):
        SOUNDS[nm_]()
    write_index()
