"""Stage 2b: three samba-style protest drum loops, original patterns, 125 bpm, 4 bars (7.68 s), same grid as the chants."""
import sys

import numpy as np

import drums as D
import dsp
from bank import put, write_index
from crowd import BEAT, L4, clap_grains, murmur_ring, pea_whistle, plaza_ir
from dsp import SR, cconv, cyc, lp, rng, secs, unit, wrap

STEP = BEAT / 4
SWING = (0, -.003, -.008, -.011)       # samba push: 3rd and 4th sixteenth a little early
SOUNDS = {}


def sound(fn):
    SOUNDS[fn.__name__] = fn
    return fn


def lane(buf, pattern, hit, r, players=1, spread=.007, gain=1.0, bars=4):
    """pattern: list of 4 strings of 16 chars; X accent, x normal, o soft, g ghost, . rest"""
    lv = {'X': 1.0, 'x': .74, 'o': .5, 'g': .27}
    for b in range(bars):
        for s, c in enumerate(pattern[b % len(pattern)]):
            if c not in lv:
                continue
            for p in range(players):
                v = np.clip(lv[c] * r.normal(1, .07), .12, 1)
                y = hit(v, r)
                off = 0
                if isinstance(y, tuple):
                    y, off = y
                t = (b * 16 + s) * STEP + SWING[s % 4] + r.normal(0, spread)
                wrap(buf, y, t * SR - off, gain / np.sqrt(players) * (1 if p == 0 else .8))


def finish(name, y, r, level, room=.34, whistle=None):
    if whistle is not None:
        y = y + whistle
    y = unit(y)
    y = y + room * cconv(y, plaza_ir(key='drums', rt=1.1, wide=.09))
    y = unit(y) + .05 * unit(murmur_ring('drumbed', L4, 40))
    y = cyc(lambda s: dsp.compress(s / 5, -20, 2.4, .012, .11, 6), y)
    y = dsp.tone_match(y, (-22, -9, -5.5, -8.5, -8.5, -9, -9.5, -11, -14, -21), 6, loop=True, amount=.7)
    y = unit(y) * .30
    y = cyc(lambda s: np.tanh(s * 1.25) / 1.25, y)
    put(name, y, 'crowd', level, loop=True, br=80, file_lufs=-15)


@sound
def drums_protest_1():
    """steady street march: heavy one and three, rolling caixas, a talking agogo"""
    r = rng('protest1')
    y = np.zeros(L4)
    lane(y, ['X.....o.X.......', 'X.....o.X.....o.', 'X.....o.X.......', 'X.....o.X..o..o.'], lambda v, q: D.surdo(63, v, q), r, 2, .008, 1.15)
    lane(y, ['....x.......x...', '....x.......x..o', '....x.......x...', '....x..o....x.oo'], lambda v, q: D.surdo(84, v, q, v > .6), r, 2, .008, .9)
    lane(y, ['XggXggXggXggXgXg', 'XggXggXggXggXgXX', 'XggXggXggXggXgXg', 'XggXggXgXgXgXXXX'], lambda v, q: D.caixa(v, q, q.uniform(215, 245)), r, 4, .006, .52)
    lane(y, ['................', '..xg..xg..xg..xg', '................', '..xg..xgxxgxXxXX'], lambda v, q: D.repinique(v, q, 'open' if v > .5 else 'slap'), r, 2, .006, .5)
    for st, hi in (('x.....x..x....x.', 1), ('...x.......x....', 0)):
        lane(y, [st], lambda v, q, h=hi: D.agogo(v, q, h), r, 1, .004, .42)
    lane(y, ['xgogxgogxgogxgog'], lambda v, q: D.shaker(v, q), r, 2, .005, .50)
    finish('drums_protest_1', y, r, -17.5)


@sound
def drums_protest_2():
    """slower-feeling, syncopated: three surdos in conversation, backbeat rimshots"""
    r = rng('protest2')
    y = np.zeros(L4)
    lane(y, ['X..x....x.......', 'X..x....x.x.....', 'X..x....x.......', 'X..x....x.x...x.'], lambda v, q: D.surdo(60, v, q), r, 2, .008, 1.2)
    lane(y, ['......x.....X...', '......x.....X.x.', '......x.....X...', '......x..x..X...'], lambda v, q: D.surdo(82, v, q), r, 2, .008, .95)
    lane(y, ['.........o...ooo', '.........o...o.o', '.........o...ooo', '....ooo..oo.oooo'], lambda v, q: D.surdo(118, v, q, False), r, 2, .007, .8)
    lane(y, ['g.g.X.g.g.ggX.gg', 'g.g.X.ggg.g.X.gx', 'g.g.X.g.g.ggX.gg', 'g.g.X.ggxgxgXxXx'], lambda v, q: D.caixa(v, q, q.uniform(205, 235)), r, 4, .006, .62)
    lane(y, ['....x..x....x...', '....x..x....x..x', '....x..x....x...', 'x..x..x.x.x.xxxx'], lambda v, q: D.repinique(v, q, 'rim'), r, 2, .006, .48)
    lane(y, ['x.x.xx.x.x.xx.x.', 'x.x.xx.x.xx.x.xx'], lambda v, q: D.tamborim(v, q, q.uniform(740, 800)), r, 3, .005, .26)
    lane(y, ['x.o.x.o.x.o.x.o.'], lambda v, q: D.shaker(v, q, 4300, 12000), r, 2, .005, .55)
    finish('drums_protest_2', y, r, -17.5)


@sound
def drums_protest_3():
    """everybody hits something: low drums in unison, pots and pans, hands, referee whistle calls"""
    r = rng('protest3')
    y = np.zeros(L4)
    tutti = ['X..X..X...X.X...', 'X..X..X...X.X...', 'X..X..X...X.X...', 'X..X..X.X.X.X.X.']
    lane(y, tutti, lambda v, q: D.surdo(66, v, q), r, 3, .010, 1.1)
    lane(y, tutti, lambda v, q: D.surdo(97, v, q, False), r, 2, .010, .6)
    lane(y, ['..x...x...x...x.', '..x...x...x...xx'], lambda v, q: D.pan_hit(v, q, q.uniform(.7, 1.5)), r, 5, .012, .55)
    lane(y, ['x.x.x.x.x.x.x.x.', 'x.x.x.x.x.x.xxxx'], lambda v, q: D.pan_hit(v * .6, q, q.uniform(.5, .9)), r, 2, .009, .42)
    lane(y, ['gggggggggggggggg', 'gggggggggggggggg', 'gggggggggggggggg', 'ggggggggxxxxXXXX'], lambda v, q: D.caixa(v, q, 240), r, 3, .007, .62)
    st, am = [], []
    for b in range(4):
        for k in (4, 12):
            m = 30
            st.append((b * 16 + k) * STEP + r.normal(.004, .013, m))
            am.append(r.lognormal(0, .4, m))
    y += 1.5 * unit(clap_grains(r, np.concatenate(st) % (L4 / SR), np.concatenate(am), L4)) * .22 * unit(y).std()
    w = np.zeros(L4)
    for bar, steps in ((1, (12, 14)), (3, (8, 11, 14))):
        for s_ in steps:
            wrap(w, lp(pea_whistle(.17, 3080, r, 46), 6000, 1), ((bar * 16 + s_) * STEP) * SR, .16)
    finish('drums_protest_3', y, r, -17, whistle=w)


if __name__ == '__main__':
    for w in sys.argv[1:] or list(SOUNDS):
        SOUNDS[w]()
    write_index()
