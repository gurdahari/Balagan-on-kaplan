"""Beds of people without the voice of a machine: everything human in here comes out of recorded lines and noises, the rest (cups, shoes, a grinder, air) is made here.
  human.py [name ...]      amb_cafe amb_mall crowd_panic_loop crowd_laugh_1 crowd_laugh_2 gasp_crowd_1 gasp_crowd_2 pain_* effort_* scream_*
Written like the crowd of chants.py beds: the new file lies in game/assets/voice, crowd.json leads the old name to it, as loud in the game as the one it replaces. Costs no credits."""
import json, sys, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
import chants as C, chants_mix as M, tape
from chants_mix import SR, babble, echo, fade, lay, lowpass, one, put, ringed, rng
secs = lambda t: int(t*SR)
high = lambda x, f, o=1: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
unit = lambda x: x/(np.sqrt(np.mean(x**2))+1e-9)

# ---------------------------------------------------------------- things
def ring_of(f, parts, sec):
    """a struck thing: parts = [(times the note, seconds it rings, how loud)]"""
    t = np.arange(secs(sec))/SR; y = sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*4.6/d) for k, d, a in parts); y[:24] *= np.linspace(0, 1, 24); return y
def clink(r, f=None):
    f = f or r.uniform(2100, 4300); return ring_of(f, [(1, .18, r.uniform(.4, 1)), (1.71, .12, r.uniform(.4, 1)), (2.63, .08, r.uniform(.3, .8)), (3.9, .04, r.uniform(.2, .6))], .3)
def step(r):
    """a hard sole on stone"""
    n = secs(.09); t = np.arange(n)/SR; y = lowpass(high(r.normal(0, 1, n), 700), 4200)*np.exp(-t*90)+.7*np.sin(2*np.pi*r.uniform(150, 210)*t)*np.exp(-t*70); return y*r.uniform(.6, 1.2)
def air(r, L, f=380):
    """ventilation: a soft even noise, round and round"""
    return unit(ringed(lambda s: lowpass(lowpass(s, f), f*2.2), r.normal(0, 1, L)))
def shoes(r, L, ways, rate=(1.7, 2.1), run=False):
    y = np.zeros(L)
    for _ in range(ways):
        a, v, g, n = r.uniform(0, L/SR), r.uniform(*rate), r.uniform(.2, 1), r.integers(4, 12)
        for k in range(n): put(y, step(r)*(1.5 if run else 1), secs(a+k/v+r.normal(0, .012)), g*np.sin(np.pi*(k+1)/(n+1)))
    return y

# ---------------------------------------------------------------- people
def noises(B, *names):
    """recorded human noises (laughter, gasps, ...) of every voice that has them: [(voice, samples)]"""
    make = B[0]; S = make.load(make.WORK+'/state.json', {}); return [(n.split('|')[1], unit(make.clip(q))) for n, q in sorted(S.items()) if q.get('ok') and n.split('|')[0] in names]
def talkers(B, r, n):
    """n calm lines, no more than three of a voice"""
    make = B[0]; S = make.load(make.WORK+'/state.json', {}); L = [(k, q) for k, q in sorted(S.items()) if q.get('ok') and 1.8 < (q.get('secs') or 0) < 6.5 and k.split('|')[1] not in ('hero', 'cop_m', 'cop_f', 'stage_m', 'stage_f', 'dj') and not any(c in q['text'] for c in '![')]
    out, by = [], {}
    for i in r.permutation(len(L)):
        v = L[i][0].split('|')[1]
        if by.get(v, 0) > 2: continue
        by[v] = by.get(v, 0)+1; out.append((v, unit(make.clip(L[i][1]))))
        if len(out) >= n: break
    return out
def cafe(B, r):
    """fourteen people at the tables around, cups, a spoon, the grinder, a chair"""
    sec, L = 18., secs(18.); y = unit(babble(talkers(B, r, 70), r, sec, 14)); y = ringed(lambda s: lowpass(s, 3400), y); t = np.zeros(L)
    for _ in range(30): put(t, clink(r), r.integers(0, L), r.uniform(.1, .5))
    for a in (2.2, 2.42, 2.61, 2.8, 9.7, 9.95, 10.2): put(t, clink(r, 3300), secs(a), .3)
    n = secs(1.7); q = np.arange(n)/SR; f = np.interp(q, [0, .15, 1.5, 1.7], [90, 205, 198, 110]); g = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.5+r.normal(0, 1, n); g = lowpass(high(g, 500), 1700)*np.interp(q, [0, .1, 1.5, 1.7], [0, 1, .9, 0]); put(t, unit(g), secs(6.3), .22)
    n = secs(.5); put(t, unit(lowpass(high(r.normal(0, 1, n), 300), 1300))*np.sin(np.linspace(0, np.pi, n)), secs(12.6), .16)
    return echo(y+.8*t, .5, .5, 'cafe', pre=.006, lo=200, hi=4200)+.07*air(r, L), sec, True
def mall(B, r):
    """a high hall: many people far away, shoes, three notes of the loudspeaker, a cup"""
    sec, L = 20., secs(20.); y = unit(babble(talkers(B, r, 90), r, sec, 26)); y = ringed(lambda s: lowpass(s, 2300), y); t = .30*shoes(r, L, 26)
    for a, f in ((5., 783.99), (5.42, 659.26), (5.84, 987.77)): put(t, ring_of(f, [(1, 1.3, 1), (2, .6, .18), (3.01, .3, .08)], 1.5), secs(a), .16)
    for _ in range(5): put(t, clink(r), r.integers(0, L), .14)
    return .4*(y+t)+echo(y+t, 1., 2.2, 'mall', pre=.03, lo=180, hi=2600)+.10*air(r, L, 260), sec, True
def panic(B, r):
    """they run: screams near and far, calls, soles on stone"""
    sec, L = 12., secs(12.); S, G = noises(B, 'n_scream'), noises(B, 'n_gasp', 'n_oy'); yay = M.shouts(B, 'yay'); y = [np.zeros(L) for _ in range(4)]
    for _ in range(44): k = r.integers(0, 4); put(y[k], one(S, r, .82, 1.2), r.integers(0, L), r.lognormal(0, .35)*(.9, .7, .5, .35)[k])
    for _ in range(30): k = r.integers(0, 4); put(y[k], one(G, r, .86, 1.15), r.integers(0, L), r.lognormal(0, .3)*(.8, .6, .45, .3)[k])
    for _ in range(36): put(y[3], one(yay, r, .85, 1.15), r.integers(0, L), r.lognormal(0, .4)*.3)
    x = sum(ringed(lambda s, f=f: lowpass(lowpass(s, f), f*1.6), b) for b, f in zip(y, (9000, 5200, 3000, 1900)))
    return echo(unit(x)+.5*unit(shoes(r, L, 60, (3.6, 4.8), True)), .5, 1.6, 'panic'), sec, True
def laugh(i):
    def f(B, r):
        """a few people laugh about something"""
        sec = (2.6, 3.4)[i-1]; L = secs(sec+2.5); P = noises(B, 'n_laugh', 'n_giggle'); y = np.zeros(L); who = r.permutation(len(P))[:(6, 10)[i-1]]
        for j, k in enumerate(who): x = P[k][1]; q = int(round(100*r.uniform(.94, 1.07))); put(y, fade(resample_poly(x, 100, q)[:secs(sec-.3)], .01, .2), secs(min(.9, r.gamma(2, .13))), r.lognormal(0, .3)*(1 if j < 3 else .6))
        return echo(y, .25, .7, f'laugh{i}'), sec, False
    return f
def gasp(i):
    def f(B, r):
        """thirty people see it at the same moment"""
        sec = (1.7, 2.)[i-1]; L = secs(sec+2.5); G, O = noises(B, 'n_gasp'), noises(B, 'n_oy', 'n_wow'); y = [np.zeros(L) for _ in range(3)]
        for _ in range((24, 30)[i-1]): k = r.integers(0, 3); put(y[k], fade(one(G, r, .86, 1.16)[:secs(.9)], .004, .2), secs(float(np.clip(r.normal(.12, .06), 0, .35))), r.uniform(.4, 1)*(1, .7, .5)[k])
        for _ in range((5, 8)[i-1]): k = r.integers(1, 3); put(y[k], one(O, r, .9, 1.1), secs(float(np.clip(r.normal(.45, .12), .2, .9))), r.uniform(.25, .6))
        return echo(sum(lowpass(b, c) for b, c in zip(y, (9000, 4200, 2400))), .35, 1.1, f'gasp{i}'), sec, False
    return f

# ---------------------------------------------------------------- one body: pain, effort, fear
OWN = {'pain_m':['b_hitme_0|m9|m', 'n_oy|m3|', 'tk_hold.4|m4|', 'n_oy|m8|', 'n_oy|iq_m|'], 'pain_f':['b_hitme_0|f4|m', 'n_oy|f3|', 'b_hitme_0|f2|m', 'n_oy|f8|', 'n_oy|f4|'],
       'effort_m':['psr_3|m5|', 'psr_3|m6|', 'psr_3|m14|', 'psr_3|m7|'], 'effort_f':['psr_3|f4|', 'psr_3|f5|', 'psr_3|ar_f|', 'psr_3|f4|'], 'scream_m':['n_scream|m1|', 'n_scream|ar_m|'], 'scream_f':['n_scream|f2|', 'n_scream|f4|']}
LONG = dict(pain=.62, effort=.24, scream=1.4)
def first(x, most):
    """the first cry of a recording: from where the voice begins to where it falls silent, `most` seconds at the longest"""
    n = 240; e = np.array([np.sqrt(np.mean(x[k:k+n]**2)) for k in range(0, len(x)-n, n)]); top = e[:int(.8*SR/n)].max(); a = int(np.argmax(e > .25*top)); z = next((k for k in range(a+12, len(e)) if e[k] < .22*top), len(e)); a = max(0, a*n-240); return x[a:min(z*n+240, a+secs(most))]
def cry(k, s, i):
    """effort = only the first vowel of "opa!", pain = "ay!" or "oy!", as people here say it"""
    def f(B, r):
        make = B[0]; S = make.load(make.WORK+'/state.json', {}); q = S[OWN[f'{k}_{s}'][i-1]]; x = unit(first(unit(make.clip(q)), LONG[k])); p = {4:.94}.get(i, 1.) if k == 'effort' and s == 'f' else 1.; x = resample_poly(x, 100, int(100*p)) if p != 1 else x
        x = fade(x, .003, .05 if k == 'effort' else .09); y = np.zeros(len(x)+secs(.7)); y[:len(x)] = x; return y, len(x)/SR+.14, False
    return f
TODO = {'amb_cafe':cafe, 'amb_mall':mall, 'crowd_panic_loop':panic, **{f'crowd_laugh_{i}':laugh(i) for i in (1, 2)}, **{f'gasp_crowd_{i}':gasp(i) for i in (1, 2)}}
BODY = {**{f'{k}_{s}_{i}':cry(k, s, i) for k, n in (('pain', 5), ('effort', 4), ('scream', 2)) for s in 'mf' for i in range(1, n+1)}}

if __name__ == '__main__':
    B = C.bank(); out = B[0].OUT; J = B[0].load(out+'/crowd.json', {}); OLD = B[0].load(C.HERE+'/../../../game/assets/audio/audio.json', {}); names = sys.argv[1:] or list(TODO)+list(BODY)
    for k, f in {**TODO, **BODY}.items():
        if k not in names: continue
        x, sec, loop = f(B, rng('human', k)); J[k] = {**lay(k, x, sec, loop, out, kbit=64 if loop else 56), 'kind':OLD[k]['kind']}; print(k, round(sec, 2), J[k], flush=True)
    M.save_index(out, J)
