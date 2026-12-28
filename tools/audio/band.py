"""A small studio: note text -> humanised performances -> buses -> mix by loudness -> master.

Note text:  "D4:1 Eb4:.5 F#4 | r:.5 A4:1.5~v"   pitch[:beats][flags], length is remembered, '|' is only for reading.
  accidentals # b, d = quarter-tone flat (Ed4 = E half-flat);  chords "D4+F4+A4:2"
  flags: ~ slide/legato  ! accent  o soft  s staccato  T tremolo  t trill  g G grace below/above  h half-step grace/trill  v vibrato  m mordent
"""
import re
from collections import namedtuple

import numpy as np

import dsp
from dsp import SR, lufs, place, rng, secs, to_stereo, undb
from inst import N

Ev = namedtuple('Ev', 'b d m v f')          # beat, beats, midi, velocity, flags
PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
TOK = re.compile(r'^([A-G](?:##|bb|#|b|d)?-?\d(?:\+[A-G](?:#|b|d)?-?\d)*|r)(?::([\d./]+))?([~!osTtgGhvm]*)$')


def midi(s):
    m = re.match(r'([A-G])(##|bb|#|b|d)?(-?\d)', s)
    return PC[m[1]] + {'#': 1, 'b': -1, '##': 2, 'bb': -2, 'd': -.5, None: 0}[m[2]] + 12 * (int(m[3]) + 1)


def parse(s, start=0.0, vel=.78, up=0):
    out, t, d = [], start, 1.0
    for tok in s.split():
        if tok == '|':
            continue
        m = TOK.match(tok)
        if not m:
            raise ValueError(f'bad note {tok!r}')
        if m[2]:
            a = m[2].split('/')
            d = float(a[0]) / (float(a[1]) if len(a) > 1 else 1)
        if m[1] != 'r':
            v = vel * (1.18 if '!' in m[3] else .72 if 'o' in m[3] else 1)
            for p in m[1].split('+'):
                out.append(Ev(t, d, midi(p) + up, min(v, 1.0), m[3]))
        t += d
    return out


def beats(s):
    """total length of a note text in beats"""
    t, d = 0.0, 1.0
    for tok in s.split():
        if tok != '|':
            m = TOK.match(tok)
            if m[2]:
                a = m[2].split('/')
                d = float(a[0]) / (float(a[1]) if len(a) > 1 else 1)
            t += d
    return t


def shift(ev, beats_=0.0, semis=0, vel=1.0):
    return [e._replace(b=e.b + beats_, m=e.m + semis, v=min(1, e.v * vel)) for e in ev]


CH = {'': (0, 4, 7), 'm': (0, 3, 7), '5': (0, 7), 'sus4': (0, 5, 7), 'sus2': (0, 2, 7), '7': (0, 4, 7, 10), 'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10),
      'm9': (0, 3, 7, 10, 14), 'maj9': (0, 4, 7, 11, 14), '9': (0, 4, 7, 10, 14), '13': (0, 4, 10, 14, 21), '6': (0, 4, 7, 9), '69': (0, 4, 7, 9, 14), 'm6': (0, 3, 7, 9),
      '7b9': (0, 4, 7, 10, 13), '7#9': (0, 4, 7, 10, 15), '7#5': (0, 4, 8, 10), 'm7b5': (0, 3, 6, 10), 'dim7': (0, 3, 6, 9), 'add9': (0, 4, 7, 14), 'madd9': (0, 3, 7, 14)}


def chord(name):
    m = re.match(r'([A-G][#b]?)(.*)$', name)
    root = PC[m[1][0]] + (1 if '#' in m[1] else -1 if 'b' in m[1][1:] else 0)
    return root % 12, CH[m[2]]


def voicing(name, lo=52, hi=72, prev=None, drop_root=False, n=None):
    """closest-position voicing: chord tones placed in lo..hi, minimal movement from `prev`"""
    root, iv = chord(name)
    pcs = [(root + i) % 12 for i in iv]
    if drop_root and len(pcs) > 3:
        pcs = pcs[1:]
    if n:
        pcs = pcs[-n:] if len(pcs) > n else pcs
    best, bs = None, 1e9
    for base in range(lo, lo + 12):
        v, last = [], base - 1
        # stack chord tones upwards starting from each inversion
        order = sorted(pcs, key=lambda p: (p - base) % 12)
        for p in order:
            x = last + 1 + (p - last - 1) % 12
            v.append(x)
            last = x
        if v[-1] > hi:
            continue
        c = abs(np.mean(v) - (np.mean(prev) if prev else (lo + hi) / 2)) + (sum(min(abs(a - b) for b in prev) for a in v) * .4 if prev else 0)
        gaps = np.diff(v)
        c += 3.0 * np.sum(gaps == 1) + (2 if len(v) > 1 and v[0] < 50 and gaps[0] < 5 else 0)
        if c < bs:
            best, bs = v, c
    return best or [lo + (p - lo) % 12 for p in pcs]


class Song:
    def __init__(self, key, bpm, bars, sig=4, tail=2.5, swing=0.0, unit=.5, loop=False):
        self.key, self.beat, self.bars, self.sig = key, 60.0 / bpm, bars, sig
        self.len = bars * sig * self.beat
        self.loop = loop
        self.n = secs(self.len + tail)
        self.swing, self.unit = swing, unit
        self.bus, self.log, self.cache = {}, [], {}

    def rng(self, *k):
        return rng(self.key, *k)

    def b(self, bar, beat=0.0):
        """bar number (from 0) -> beat position"""
        return bar * self.sig + beat

    def t(self, beat):
        """beat -> seconds with swing"""
        if self.swing:
            u = 2 * self.unit
            k = np.floor(beat / u + 1e-9)
            x = beat - k * u
            h = self.unit * (1 + self.swing)
            x = x / self.unit * h if x < self.unit else h + (x - self.unit) / self.unit * (u - h)
            beat = k * u + x
        return beat * self.beat

    def add(self, part, sig, gain=1.0):
        s = to_stereo(sig)
        if part not in self.bus:
            self.bus[part] = np.zeros((2, self.n))
        m = min(s.shape[1], self.n)
        self.bus[part][:, :m] += gain * s[:, :m]

    def clip(self, part, sig, beat, gain=1.0):
        """drop a finished sound at a beat"""
        if part not in self.bus:
            self.bus[part] = np.zeros((2, self.n))
        place(self.bus[part], to_stereo(sig), secs(max(0, self.t(beat))), gain)

    def _log(self, part, ev):
        self.log += [(part, e.b, e.d, e.m, e.v) for e in ev]

    # ---- one continuous performance
    def line(self, part, fn, ev, gain=1.0, pan=0.0, ht=.006, hv=.06, ahead=0.0, log=True, take=0, **kw):
        r = self.rng(part, 'line', len(ev), take)
        ev = sorted(ev, key=lambda e: e.b)
        q = []
        for e in ev:
            t = self.t(e.b) + r.normal(0, ht) - ahead
            q.append(N(max(0, t), self.t(e.b + e.d) - self.t(e.b), e.m, float(np.clip(e.v * r.normal(1, hv), .08, 1)), e.f))
        y = fn(q, self.n, r, **kw)
        if y.ndim == 1:
            y = dsp.pan(y, pan) * 1.0
        self.add(part, y, gain)
        if log:
            self._log(part, ev)
        return y

    def double(self, part, fn, ev, spread=.65, **kw):
        """the same line played twice, left and right"""
        self.line(part, fn, ev, pan=-spread, take=1, **kw)
        return self.line(part, fn, ev, pan=spread, take=2, **{**kw, 'log': False})

    # ---- independent notes
    def poly(self, part, fn, ev, gain=1.0, pan=0.0, ht=.006, hv=.07, strum=0.0, spread=0.0, ahead=0.0, log=True, **kw):
        r = self.rng(part, 'poly', len(ev))
        if part not in self.bus:
            self.bus[part] = np.zeros((2, self.n))
        groups = {}
        for e in ev:
            groups.setdefault(round(e.b, 4), []).append(e)
        for b in sorted(groups):
            g = sorted(groups[b], key=lambda e: e.m)
            t0 = self.t(b) + r.normal(0, ht) - ahead
            for i, e in enumerate(g):
                d = self.t(e.b + e.d) - self.t(e.b)
                if 's' in e.f:
                    d *= .45
                v = float(np.clip(e.v * r.normal(1, hv), .08, 1))
                y = fn(e.m, d, v, r, **kw)
                if y.ndim == 1:
                    y = dsp.pan(y, np.clip(pan + spread * (2 * i / max(len(g) - 1, 1) - 1), -1, 1))
                place(self.bus[part], y, secs(max(0, t0 + i * strum * (1 if int(b * 2) % 2 == 0 or strum < 0 else 1))), gain)
        if log:
            self._log(part, ev)

    # ---- drums: rows of characters, one per step
    def drum(self, part, fn, rows, bars, step=.25, gain=1.0, pan=0.0, ht=.004, hv=.06, levels=None, push=0.0, every=None):
        """rows: list of strings (one bar each, cycled); bars: iterable of bar numbers"""
        lv = levels or {'X': 1.0, 'x': .76, 'o': .52, 'g': .28, '.': 0, '-': 0}
        r = self.rng(part, 'drum', str(rows), str(list(bars)))
        named = fn.__code__.co_argcount - len(fn.__defaults__ or ()) == 3        # fn(char, velocity, rng) or fn(velocity, rng)
        if part not in self.bus:
            self.bus[part] = np.zeros((2, self.n))
        times = []
        if isinstance(rows, str):
            rows = [rows]
        for i, bar in enumerate(bars):
            row = rows[i % len(rows)].replace(' ', '').replace('|', '')
            for s, c in enumerate(row):
                if c in ('.', '-'):
                    continue
                v = lv.get(c, .76)
                v = float(np.clip(v * r.normal(1, hv), .08, 1))
                t = self.t(self.b(bar, s * step)) + r.normal(0, ht) + push
                y = fn(c, v, r) if named else fn(v, r)
                off = 0
                if isinstance(y, tuple):
                    y, off = y
                times.append(t)
                place(self.bus[part], dsp.pan(y, pan) if y.ndim == 1 else y, secs(max(0, t)) - off, gain)
        return times

    # ---- processing
    def fx(self, part, f):
        self.bus[part] = f(self.bus[part])[..., :self.n]

    def level(self, **parts):
        """set buses to a loudness (LUFS, gated so that silent bars do not count)"""
        for p, l in parts.items():
            x = self.bus[p]
            self.bus[p] = x * undb(l - lufs(x))

    def send(self, ir, parts, wet=1.0, name='verb', pre=None):
        s = np.zeros((2, self.n))
        for p, a in parts.items():
            s += a * self.bus[p]
        if pre:
            s = pre(s)
        w = dsp.conv(s, ir)
        out = np.zeros((2, self.n))
        m = min(self.n, w.shape[1])
        out[:, :m] = w[:, :m]
        self.bus[name] = self.bus.get(name, 0) + wet * out

    def echo(self, parts, tl, tr, fb=.4, wet=1.0, name='echo', **k):
        """tl, tr in beats"""
        s = np.zeros((2, self.n))
        for p, a in parts.items():
            s += a * self.bus[p]
        self.bus[name] = self.bus.get(name, 0) + wet * dsp.echo(s, tl * self.beat, tr * self.beat, fb, **k)

    def mix(self, mute=()):
        return sum(v for k, v in self.bus.items() if k not in mute)


# ---------------------------------------------------------------- master
CURVES = {  # energy per octave relative to the total (31 63 125 250 500 1k 2k 4k 8k 14k)
    'pop': (-19, -8, -6.5, -8, -9, -10.5, -13, -16, -20, -28),
    'club': (-13, -5, -6.5, -9.5, -11, -12, -14, -16, -19, -26),
    'hiphop': (-12, -4.8, -6.5, -9.5, -11, -12.5, -15, -17.5, -21, -29),
    'jazz': (-26, -10.5, -6.5, -6, -7, -9.5, -13.5, -18, -23, -31),
    'lofi': (-22, -7.5, -5.5, -6.5, -8, -11, -15.5, -20.5, -27, -38),
    'rock': (-24, -9, -7, -7.5, -8, -9.5, -11.5, -14.5, -20, -29),
    'cinema': (-15, -6, -6, -8, -9.5, -11.5, -14, -17, -21, -29)}


def master(x, curve='pop', target=-14.0, ceil=-1.5, glue=2.0, drive=1.25, eq_amount=.75, eq_lim=5.0, mono_below=110, loop=0, verbose=True):
    """EQ towards a genre curve, bus compression, saturation, low-end mono, limiter, exact loudness.
    loop = samples of one period (the signal then holds whole periods and gets periodic treatment)"""
    x = dsp.hp(x, 26, 2)
    x = x * undb(-20 - lufs(x))
    cv = CURVES[curve] if isinstance(curve, str) else curve
    before = dsp.octave_levels(x)
    x = dsp.tone_match(x, cv, eq_lim, amount=eq_amount)
    x = dsp.width(x, 1.0, mono_below)
    x = dsp.compress(x, -20, glue, .025, .16, 8, mix=.85)
    x = dsp.sat(x * undb(20 - 9), drive, .04, mix=.6, os=2) * undb(-20 + 9)
    g = target - lufs(x)
    for _ in range(5):
        y = dsp.limiter(x * undb(g), ceil, .004, .08)
        e = target - lufs(y)
        g += e * 1.1
        if abs(e) < .08:
            break
    if verbose:
        print('   master: LUFS %.2f  octaves before %s after %s' % (lufs(y), np.round(before, 0).astype(int).tolist(), np.round(dsp.octave_levels(y), 0).astype(int).tolist()))
    return y


# ---------------------------------------------------------------- symbolic checks
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']


def nm(m):
    return NAMES[int(np.floor(m + .25)) % 12] + ('d' if abs(m % 1 - .5) < .3 else '') + str(int(np.floor(m + .25)) // 12 - 1)


def clashes(song, min_beats=.4, skip=(), allow=()):
    """list long overlapping minor seconds / major sevenths-as-minor-ninths between different parts"""
    L = [e for e in song.log if e[0] not in skip]
    out = {}
    for i, a in enumerate(L):
        for c in L[i + 1:]:
            if a[0] == c[0]:
                continue
            ov = min(a[1] + a[2], c[1] + c[2]) - max(a[1], c[1])
            if ov < min_beats:
                continue
            iv = abs(a[3] - c[3])
            pc = iv % 12
            if .4 <= pc <= 1.1 and iv < 26 or (10.9 < iv < 11.1 and False):
                key = (int(max(a[1], c[1]) // song.sig), a[0], nm(a[3]), c[0], nm(c[3]))
                if (a[0], c[0]) in allow or (c[0], a[0]) in allow:
                    continue
                out[key] = max(out.get(key, 0), round(float(ov), 2))
    return out


def report(song, scale=None, skip=(), allow=(), limit=14):
    """print clashes and notes outside the scale"""
    c = clashes(song, skip=skip, allow=allow)
    print(f'   {song.key}: {song.len:.1f}s, {len(song.log)} notes, {len(c)} semitone clashes', '; '.join(f'bar{k[0]} {k[1]}:{k[2]}/{k[3]}:{k[4]}({v})' for k, v in list(c.items())[:limit]))
    if scale is not None:
        o = {}
        for p, b, d, m, v in song.log:
            if min(abs((m - s + 6) % 12 - 6) for s in scale) > .2:
                o.setdefault((p, nm(m)[:-1]), []).append(round(b / song.sig, 1))
        print('   outside scale:', {f'{k[0]}:{k[1]}': v[:6] for k, v in list(o.items())[:10]} or 'none')
