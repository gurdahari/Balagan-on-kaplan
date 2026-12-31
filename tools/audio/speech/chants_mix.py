"""Second half of chants.py: from single shouts to a street full of people."""
import json, os, pickle, sys, zlib, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly, fftconvolve
import align, chants as C, ear, tape
SR, BEAT = C.SR, C.BEAT; N = int(round(C.ROUND*BEAT*SR)); PRE, POST = int(.1*SR), int(.187*SR); SPREAD = .7
rng = lambda *k: np.random.default_rng(zlib.crc32('|'.join(map(str, k)).encode()))
q_of = lambda c, part: (C.STREET if part == 'street' else C.CALL)[c]

def cut(B, c, part, v):
    """[(samples, [(from, to, sounds)])] for every time the phrase was shouted; barked syllables are their own little phrases"""
    r = C.take(B, c, part, v, pay=False); q = q_of(c, part)
    if not r: return []
    x, sr, (_, A, Z), k = r; S = C.starts(q['he']); n = len(C.plain(q['he']))+1; L = len(x)/sr; at = lambda i: A[i] if i < len(A) else L; T0 = len(C.TAG); edge = [0.]
    for j in range(1, q['n']): p = T0+j*n; edge.append(C.quiet(x, sr, at(p-2)-.1, at(p)+.1))
    edge.append(L); out = []
    for j in range(q['n']):
        p = T0+j*n; e = [edge[j]]+([C.quiet(x, sr, at(p+S[i]-2)-.03, at(p+S[i])+.1) for i in range(1, len(S))] if q.get('bark') else [])+[edge[j+1]]; ph = q['ph'].split() if q.get('bark') else [q['ph']]; a0 = int(e[0]*sr); y = x[a0:int(e[-1]*sr)]
        out.append((y, [(int(a*sr)-a0, int(z*sr)-a0, align.sounds(f)) for a, z, f in zip(e, e[1:], ph)]))
    return out
def aligned(B, tell=None):
    """{(chant, part, voice): [(samples, [(first consonant, vowel, end) of every syllable in s], how well it fits)]}, kept in the work folder until a recording changes"""
    O = [o for o in C.orders() if C.take(B, *o, pay=False)]; key = zlib.crc32(repr([(o, C.line(q_of(*o[:2])), q_of(*o[:2])['ph']) for o in O]).encode()+open(align.__file__, 'rb').read()); f = f'{B[0].WORK}/aligned_{key:08x}.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    D, W = [], []
    for o in O:
        for j, (y, parts) in enumerate(cut(B, *o)):
            for a, z, S in parts: D.append((align.features(resample_poly(y[a:z], 2, 3)), S)); W.append((o, j, a, y))
    M, P, score = align.train(D, tell=tell); R = {}
    for (o, j, a, y), (F, S), b, s in zip(W, D, P, score): r = R.setdefault(o, {}).setdefault(j, [y, [], []]); r[1] += [[t+a/SR for t in q] for q in align.syllables(b, S)]; r[2].append(s)
    R = {o:[(y, np.array(v), float(np.min(s))) for y, v, s in r.values()] for o, r in R.items()}; pickle.dump(R, open(f, 'wb')); return R
def table(a):
    B = C.bank(); R = aligned(B, lambda r, s: print('training', r, round(s, 3), flush=True) if r % 4 == 0 else None)
    for (c, part, v), L in R.items():
        if a.ids and c not in a.ids: continue
        G = np.array(C.grid(q_of(c, part)['beat']))*BEAT; print(f'{c[6:]:10} {part:6} {v:7} wanted', *(f'{d:.2f}' for d in np.diff(G)), '| really', '  '.join(' '.join(f'{d:.2f}' for d in np.diff(V[:, 1]))+f' ({s:.1f})' for y, V, s in L))

def warp(x, src, dst, n, win=.024, reach=.009):
    """changes the speed inside a recording: what was at src[i] comes to dst[i] (seconds), n samples out. Pieces of the wave are laid over each other where they fit best, so voice and pitch stay as they are"""
    w = int(win*SR)//2*2; h = w//2; r = int(reach*SR); H = np.hanning(w+1)[:w]; pad = w+r+h; X = np.concatenate([np.zeros(pad), x, np.zeros(pad+w)]); y = np.zeros(n+2*w); g = np.zeros(n+2*w); t = np.arange(0, n+w, h); s = np.interp(t/SR, dst, src); lo, hi = t/SR < dst[0], t/SR > dst[-1]; s[lo] = src[0]+(t[lo]/SR-dst[0]); s[hi] = src[-1]+(t[hi]/SR-dst[-1]); p = np.round(s*SR).astype(int)+pad; last = None
    for k, q in zip(t, p):
        if q-r < 0 or q+r+w > len(X): last = None; continue
        if last is not None:
            want = X[last+h:last+h+w]
            if len(want) == w and np.abs(want).max() > 1e-4: Y = np.lib.stride_tricks.sliding_window_view(X[q-r:q+r+w], w); c = Y @ want/np.sqrt((Y**2).sum(1)+1e-6); q = q-r+int((c-np.abs(np.arange(-r, r+1))/r*.08*np.abs(c).max()).argmax())
        y[k:k+w] += X[q:q+w]*H; g[k:k+w] += H; last = q
    return (y/np.maximum(g, .3))[:n]
def fade(z, a, e):
    a, e = min(len(z), int(a*SR)), min(len(z), int(e*SR)); z = z.copy()
    if a: z[:a] *= np.sin(np.linspace(0, np.pi/2, a))
    if e: z[-e:] *= np.cos(np.linspace(0, np.pi/2, e))
    return z
def on_beat(y, S, G, lead=.22, r=None, pitch=1., loose=0., hold=0., most=1.5):
    """one shout with every vowel on its beat -> (clip, place of beat 0 in it). S = syllables from align; pitch > 1 = a smaller, higher person; loose = s of disorder of every syllable; hold = the last vowel so much longer.
    What has to be longer becomes longer in the vowel. Where that would leave more than a sixth of a second, the vowel grows by `most` and then there is a rest, as in the throat of a real crowd."""
    if pitch != 1: k = int(round(100*pitch)); y = resample_poly(y, 100, k); S = S*100/k
    A, V, E = S.T; K = len(V); L = len(y)/SR; dst = G+(r.normal(0, loose, K) if r is not None and loose else 0); dst = np.maximum.accumulate(dst+np.arange(K)*1e-3); n = int((lead+dst[-1]+.66)*SR); out = np.zeros(n); i = 0
    con = np.clip(V-A, .02, .2); rest = [dst[j+1]-dst[j]-most*(V[j+1]-V[j]) > .16 or A[j+1]-E[j] > .07 for j in range(K-1)]+[True]
    while i < K:
        j = i
        while not rest[j]: j += 1
        free = lambda q: q in (-1, K-1) or A[q+1]-E[q] > .04                           # silence after syllable q: there may be a little air at the cut
        a = max(0., V[i]-con[i]-(.025 if free(i-1) else 0)); a = max(a, E[i-1]) if i else a; c0 = V[i]-a; real = min(L, E[j]+(.05 if j == K-1 else .03 if free(j) else -.004))-V[j]; room = dst[j+1]-min(con[j+1]+.02, .16)-dst[j] if j+1 < K else .6; want = min(real*(most if j+1 < K else 1)+(hold if j == K-1 else 0), room)
        src, d = [a, V[i]+.012], [dst[i]-c0, dst[i]+.012]
        for q in range(i+1, j+1): c = min(max(.03, con[q]), .1, .5*(V[q]-V[q-1]), .5*(dst[q]-dst[q-1])); src += [V[q]-c, V[q]+.012]; d += [dst[q]-c, dst[q]+.012]
        end = V[j]+real; coda = min(.1, real*.3)
        if want > .13 and real > .13: src += [V[j]+.03, end-coda, end]; d += [dst[j]+.03, dst[j]+want-coda, dst[j]+want]     # the middle of the vowel gives or takes
        else: src.append(V[j]+min(real, want)); d.append(dst[j]+min(real, want))
        src, d = np.array(src), np.array(d); keep = np.concatenate([[True], (np.diff(src) > .001) & (np.diff(d) > .001)]); src, d = src[keep], d[keep]; z = fade(warp(y, src, d-d[0], int((d[-1]-d[0])*SR)), .008 if free(i-1) else .016, .07 if j == K-1 else .03)
        o = int(round((d[0]+lead)*SR)); q = max(0, -o); w = min(len(z)-q, n-max(o, 0)); out[max(o, 0):max(o, 0)+w] += z[q:q+w]; i = j+1
    return out, int(lead*SR)

def lowpass(x, f, order=1): return sosfilt(butter(order, min(f, SR*.47), fs=SR, output='sos'), x)
def ringed(f, x):
    """a filter over a loop: two rounds, the second is kept"""
    return f(np.concatenate([x, x]))[len(x):]
def echo(x, wet, rt, key, pre=.02, lo=250, hi=3600):
    """a street between tall houses: a few clear answers, then a soft tail; round and round"""
    r = rng('echo', key); n = int(rt*1.2*SR); t = np.arange(n)/SR; h = r.normal(0, 1, n)*10**(-3*t/rt); h[:int(pre*SR)] = 0; h = lowpass(sosfilt(butter(1, lo, 'high', fs=SR, output='sos'), h), hi); h /= np.sqrt((h**2).sum()); e = np.zeros(n)
    for d, l in ((.031, .5), (.047, .42), (.083, .36), (.131, .28), (.21, .2)): e[int(d*r.uniform(.93, 1.07)*SR)] = l*r.choice([-1, 1])
    k = h*.8+e; k /= np.sqrt((k**2).sum()); m = np.zeros(max(len(x), n)); m[:n] = k; m = m[:len(x)] if n <= len(x) else np.add.reduceat(np.pad(m, (0, -len(m) % len(x))).reshape(-1, len(x)), [0])[0]; return x+wet*np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(m), len(x))
def put(ring, z, at, g=1.):
    i = np.arange(len(z))+at; np.add.at(ring, i % len(ring), z*g)
def rounds(c, q, bars):
    """beats at which the street (or the caller) begins in one round of 16 beats"""
    ca, an = bars; per = (ca+an)*4; own = q.get('bars', 1)*4; return [k*per+ca*4+j*own for k in range(int(round(C.ROUND/per))) for j in range(max(1, int(round(an*4/own))))]

def note(y, S):
    """how high somebody shouts, in Hz"""
    return ear.pitch(resample_poly(y[int(max(0, S[0, 0]-.02)*SR):int((S[-1, 2]+.05)*SR)], 2, 3))[0]
def people(R, c, G, r, n, spread, loose):
    """n different people from the recorded ones: every voice and every take in turn. Whoever chants with many others slides to their pitch: men around one note, women around another, spread in semitones"""
    import cast
    V = [(v, y, s, note(y, s)) for (k, part, v), L in R.items() if k == c and part == 'street' and v in C.CROWD for y, s, q in L if len(s) == len(G)]; mid = {x:np.median([h for v, _, _, h in V if h and cast.P[v]['sex'] == x]) for x in 'mf'}; order = r.permutation(len(V)); out = []
    for i in range(n):
        v, y, s, h = V[order[i % len(V)]]; h = h or mid[cast.P[v]['sex']]; f = np.clip(mid[cast.P[v]['sex']]*2**(np.clip(r.normal(0, spread), -2*spread, 2*spread)/12)/h, .85, 1.17); z, o = on_beat(y, s, G, r=r, pitch=f, loose=loose, hold=max(0, r.normal(.0, .05))); out.append((v, z/(np.sqrt(np.mean(z**2))+1e-9), o))
    return out
MANY, FAR, WET, SHAKE, DULL, SMEAR, ROAR = 55, 60, (.3, .4), (.024, .012, .03), 3600, .012, -10.   # people in the street layer and far away, echo of both, disorder in s; far: cut-off in Hz, spread of the arrivals in s, cheers under it in dB.
# Measured with a sound classifier: more than about 80 people become a hiss, and so does much echo; the size of the crowd comes from the layers around the player
def layers(R, c, bars, P=None, yay=None):
    """near = 12 people around you, body = the street, far = thousands down the street"""
    src = C.SAME.get(c, c); q = C.STREET[src]; G = np.array(C.grid(q['beat']))*BEAT; T = rounds(c, q, bars); r = rng(c); P = P or people(R, src, G, rng('people', src), 120, SPREAD, .011); ring = {k:np.zeros(N) for k in ('near', 'body', 'far')}
    by = {}
    for i, p in enumerate(P): by.setdefault(p[0], []).append(i)
    names = list(by); near = [names[i % len(names)] for i in range(12)]
    for i, v in enumerate(near):
        bias, g, f = r.normal(0, .018), 10**(r.normal(0, 2)/20), r.uniform(6500, 11000); own = by[v]; m = np.zeros(N)
        for j, t in enumerate(T):
            if r.random() < .07 and len(T) > 2: continue
            _, z, o = P[own[(j+i*3) % len(own)] if i < 10 else own[-1-(j % 3)]]; put(m, z, int((t*BEAT+bias+r.normal(0, .009))*SR)-o, g*r.uniform(.85, 1.1))
        ring['near'] += ringed(lambda s: lowpass(s, f), m)
    B = [np.zeros(N) for _ in range(5)]                 # five depths: farther ones later, softer, duller
    for i in range(MANY):
        k = i % 5; bias = r.normal(0, SHAKE[0])+.004+k*.007-.018; g = r.lognormal(0, .3)*(1-.1*k)
        for t in T:
            if r.random() < .06: continue
            _, z, o = P[r.integers(len(P))]; put(B[k], z, int((t*BEAT+bias+r.normal(0, SHAKE[1]))*SR)-o, g)
    ring['body'] = sum(ringed(lambda s, f=f: lowpass(s, f), b) for b, f in zip(B, (6500, 5200, 4300, 3600, 3000)))
    F = np.zeros(N)
    for i in range(FAR):
        bias = r.normal(0, SHAKE[2])+r.uniform(-.03, .05); g = r.lognormal(0, .3)
        for t in T: _, z, o = P[r.integers(len(P))]; put(F, z, int((t*BEAT+bias)*SR)-o, g)
    h = np.zeros(N); p = np.abs(r.normal(0, SMEAR, 46)); np.add.at(h, (p*SR).astype(int), r.choice([-1, 1], 46)*r.uniform(.4, 1, 46)*np.exp(-p*9)); h /= np.sqrt((h**2).sum()); F = np.fft.irfft(np.fft.rfft(F)*np.fft.rfft(h), N); ring['far'] = ringed(lambda s: lowpass(lowpass(s, DULL, 2), DULL*1.8), F)
    unit = lambda x: x/(np.sqrt((x**2).mean())+1e-9); ring = {k:unit(x) for k, x in ring.items()}
    if yay and ROAR > -60: ring['far'] = ring['far']+tape.un(ROAR)*unit(mass(yay, rng('roar', c), 220, Even(N/SR), tone=DULL*1.6)); ring['body'] = ring['body']+tape.un(ROAR-3)*unit(mass(yay, rng('roar2', c), 90, Even(N/SR), tone=7000))
    return dict(near=echo(ring['near'], .22, .7, c), body=echo(ring['body'], WET[0], 1.2, c), far=echo(ring['far'], WET[1], 1.8, c))
def caller(R, c, bars):
    """one voice, dry: the loudspeakers of the game add the megaphone"""
    if bars[0] == 0: return None
    k = C.CALL_AS.get(c, c); own = k in C.CALL; q = C.CALL[k] if own else C.STREET[C.SAME.get(c, c)]; v = (C.CALL[k]['by'][0 if c not in C.CALL_AS else 1]) if own else C.CALLER[c]; L = [t for t in R.get((k if own else c, 'call' if own else 'street', v), []) if len(t[1]) == len(C.starts(q['he']))]
    if not L: return None
    G = np.array(C.grid(q['beat']))*BEAT; per = sum(bars)*4; x = np.zeros(N); n = int(round(bars[0]/q.get('bars', 1))) if not own else 1; j = 0
    for t in np.arange(0, C.ROUND, per):
        for i in range(max(1, n)): y, s, _ = L[j % len(L)]; j += 1; z, o = on_beat(y, s, G); put(x, z/(np.sqrt(np.mean(z**2))+1e-9), int((t+i*q.get('bars', 1)*4)*BEAT*SR)-o)
    return x

def momentary(x):
    """loudest 0.4 s in LUFS"""
    y = tape.weight(np.concatenate([x, x]), SR)[len(x):]**2; n = int(.4*SR); c = np.concatenate([[0], np.cumsum(np.concatenate([y, y[:n]]))]); return float(-.691+10*np.log10((c[n:]-c[:-n]).max()/n+1e-12))
def level_loop(x, target=-14., top=-2.6):
    """as loud as the file may be; the limiter runs around the loop"""
    for _ in range(3): x = tape.limit(np.concatenate([x, x])*tape.un(target-momentary(x)), SR, top)[len(x):]
    return x
def write(name, x, want, kbit, out):
    x = level_loop(x); f = np.concatenate([x[-PRE:], x, x[:POST]]).astype('f4'); os.makedirs(out, exist_ok=True); tape.mp3(f, SR, f'{out}/{name}.mp3', kbit); d = tape.play(f'{out}/{name}.mp3', SR); m = momentary(d[PRE:PRE+N]); return dict(file=f'../voice/{name}.mp3', loop=True, gain=round(tape.un(want-m), 3), kind='chant', loopStart=.1, loopEnd=round(.1+N/SR, 3)), d
def shout_table():
    p = os.environ.get('SHOUTS_JSON')
    if p: return json.load(open(p))
    import subprocess; return json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import {{ SHOUTS }} from {json.dumps('file://'+os.path.normpath(C.HERE+'/../../../game/data/rally.js'))}; console.log(JSON.stringify(SHOUTS))"], capture_output=True, text=True, check=True).stdout)
def build(a):
    B = C.bank(); out = B[0].OUT; R = aligned(B); yay = shouts(B, 'yay'); T = shout_table(); J = B[0].load(out+'/crowd.json', {})
    for c, s in T.items():
        if s.get('sung') or a.ids and c not in a.ids: continue
        src = C.SAME.get(c, c)
        if src not in C.STREET or not any(k[0] == src and k[1] == 'street' for k in R): print(c, 'is not recorded'); continue
        L = layers(R, c, s['bars'], yay=yay)
        for k, (want, kbit) in dict(near=(-23, 64), body=(-20, 64), far=(-24, 40)).items(): n = c if k == 'body' else f'{c}_{k}'; J[n], _ = write(n, L[k], want, kbit, out)
        x = caller(R, c, s['bars'])
        if x is not None: J[c+'_call'], _ = write(c+'_call', x, -20, 48, out)
        print(c, 'done', flush=True)
        save_index(out, J)

# ---------------------------------------------------------------- what is heard between the chants
def shouts(B, kind):
    """single shouts of one kind: [(voice, samples)]"""
    out = []
    for v in C.RAW_BY:
        x = C.raw(B, kind, v)
        if x is None: continue
        for a, z in tape.spans(x, SR)[0]:
            if z-a > .16*SR: y = fade(x[max(0, a-240):min(len(x), z+960)], .008, .06); out.append((v, y/(np.sqrt(np.mean(y**2))+1e-9)))
    return out
def one(P, r, lo=.88, hi=1.13):
    """somebody of these, a little higher or lower"""
    y = P[r.integers(len(P))][1]; k = int(round(100*r.uniform(lo, hi))); return resample_poly(y, 100, k) if k != 100 else y
def mass(P, r, n, when, depth=(1., 9.), spread=.45, tone=9000.):
    """n shouts, laid around a ring of length L by when(r) -> second; the farther away the softer, duller and later"""
    L, B = when.L, [np.zeros(when.L) for _ in range(5)]
    for i in range(n): d = r.uniform(0, 1); k = min(4, int(d*5)); put(B[k], one(P, r), int(when(r)*SR), r.lognormal(0, spread)*(1-.6*d))
    return sum(ringed(lambda s, f=f: lowpass(lowpass(s, f), f*1.6), b) for b, f in zip(B, tone*np.array([1, .7, .5, .38, .28])))
class Even:
    """at any time"""
    def __init__(self, sec): self.L = int(sec*SR); self.sec = sec
    def __call__(self, r): return r.uniform(0, self.sec)
class Swell(Even):
    """a wave: it starts with a few, then everybody, then it dies away"""
    def __init__(self, sec, room, start=.35, last=.5): super().__init__(room); self.at, self.end, self.last = start, sec, last
    def __call__(self, r): return .03+r.gamma(2., self.at/2) if r.random() < .55 else r.uniform(.15, self.end*(self.last+(1-self.last)*r.random()**2))
def babble(P, r, sec, n):
    """n people talk at the same time, each in his own place: near ones clear, far ones soft and dull. No sentence stands out, nobody says the same thing twice at once"""
    L = int(sec*SR); B = [np.zeros(L) for _ in range(5)]; order = list(r.permutation(len(P))); i = 0
    for w in range(n):
        k = w % 5; g = (1, .8, .62, .5, .4)[k]*r.lognormal(0, .18); at = r.uniform(0, sec); end = at+sec
        while at < end-.8:
            x = P[order[i % len(P)]][1]; i += 1; q = int(round(100*r.uniform(.93, 1.07))); x = resample_poly(x, 100, q)
            if at+len(x)/SR > end+.4: x = fade(x[:int((end-at)*SR)], .01, .15)
            put(B[k], x, int(at*SR), g); at += len(x)/SR+r.exponential(.35)
    return sum(ringed(lambda s, f=f: lowpass(s, f, 2), b) for b, f in zip(B, (7500, 5200, 3800, 2900, 2200)))
def old_level(name):
    """how loud the sound of this name has been so far (LUFS momentary after gain)"""
    A = C.HERE+'/../../../game/assets/audio/'; e = json.load(open(A+'audio.json'))[name]; x = tape.play(A+e.get('file', name+'.mp3'), SR); return momentary(x)+20*np.log10(e['gain'])
def lay(name, x, sec, loop, out, kbit=48, want=None, pre=.13):
    """writes a bed: a loop with a little run-up and run-out, or a single sound; as loud in the game as the one it replaces"""
    n = int(sec*SR); x = level_loop(x, -16.) if loop else x; p = int(pre*SR)
    if loop: f = np.concatenate([x[-p:], x, x[:POST]])
    else: f = x[:n]*np.minimum(1, (n-np.arange(n))/(SR*.9))**1.3; f[:120] *= np.linspace(0, 1, 120); f = tape.limit(f*tape.un(-16.-momentary(f)), SR, -2.6)
    tape.mp3(f.astype('f4'), SR, f'{out}/{name}.mp3', kbit); d = tape.play(f'{out}/{name}.mp3', SR); m = momentary(d[p:p+n] if loop else d); want = old_level(name) if want is None else want
    e = dict(file=f'../voice/{name}.mp3', loop=loop, gain=round(tape.un(want-m), 3), kind='crowd'); return {**e, 'loopStart':pre, 'loopEnd':round(pre+sec, 3)} if loop else e
def speakers(B):
    """calm recorded lines of everybody but the hero and the police: [(voice, samples)]"""
    make = B[0]; S = make.load(make.WORK+'/state.json', {}); out = []
    for n, q in sorted(S.items()):
        v = n.split('|')[1]
        if q['ok'] and v not in ('hero', 'cop_m', 'cop_f', 'stage_m', 'stage_f', 'dj') and 1.4 < q['secs'] < 7 and '!' not in q['text'][:60] and '[' not in q['text']: out.append((v, make.clip(q)))
    return [(v, x/(np.sqrt(np.mean(x**2))+1e-9)) for v, x in out]
def beds(a):
    B = C.bank(); out = B[0].OUT; J = B[0].load(out+'/crowd.json', {}); yay, boo = shouts(B, 'yay'), shouts(B, 'boo'); r = rng('beds'); print(len(yay), 'cheers,', len(boo), 'boos')
    todo = {'crowd_cheer_1':lambda: (echo(mass(yay, r, 85, Swell(2.8, 7.), tone=14000.), .25, 1.3, 'c1'), 4.4, False), 'crowd_cheer_2':lambda: (echo(mass(yay, r, 130, Swell(4.4, 9.), tone=14000.), .25, 1.5, 'c2'), 6.2, False),
            'crowd_boo':lambda: (echo(mass(boo, r, 90, Swell(3.2, 8.), tone=9000.), .25, 1.3, 'bo'), 5., False), 'crowd_roar_loop':lambda: (echo(mass(yay, r, 260, Even(12.), tone=7000.), .4, 1.7, 'ro'), 12., True),
            'crowd_murmur_loop':lambda: (echo(babble(speakers(B), r, 14., 34), .3, 1.1, 'mu', lo=300, hi=3000), 14., True)}
    for k, f in todo.items():
        if a.ids and k not in a.ids: continue
        x, sec, loop = f(); J[k] = lay(k, x, sec, loop, out); print(k, J[k])
    save_index(out, J)
def save_index(out, J):
    with open(out+'/crowd.json', 'w') as f: f.write('{\n'+',\n'.join(json.dumps(k)+': '+json.dumps(J[k]) for k in sorted(J))+'\n}\n')
