"""The short answers everybody needs all the time: hello and hello back in passing, yes, no, sorry, "one moment", calls after somebody who walks off, the "mhm" of whoever listens.
Every voice has every kind, because whoever has spoken keeps his voice. All short words of one voice and one mood are one order, cut at the line breaks (sounds.pieces); equal words of two kinds are recorded once.
  short.py [--plan] [--max credits] [--voices m1 f3] [--rows plain cross] [--seed 2]     records what is missing into state.json; afterwards make.py pack"""
import argparse, collections, concurrent.futures as cf, difflib, re, sys
import make, tape, sounds

PASS, FAST = .8, 1.22   # an answer in passing may not last longer than .8 s (js/life/present.js); whoever takes longer is made faster at the same pitch, by 22 % at most
# row: stage direction, loudness in LUFS, { kind: lines per voice }. 1.5 = one, every second voice two
ROWS = dict(
  plain=('', -18, dict(pr_hi_back=2, pr_hi=1, ps_yes=1.5, ps_what=1.5, pr_hib_evening=1.3, pr_hi_evening=1, ps_sorry=1.5, ps_no=1.5, ps_thanks=1, ps_ok=1, pr_hib_morning=1.3, pr_hi_morning=1, ps_wait=1, pr_bye_back=1, ps_welcome=1, pr_wait=1)),
  cross=('[annoyed] ', -18, dict(pr_busy=1.5, ps_off=1)),
  loud=('[shouting] ', -15.5, dict(pr_late=1, pr_left=1, ps_warn=1)),
  aside=('', -20.5, dict(pr_left_low=1)),
  low=('[quietly] ', -20.5, dict(mm_yes=2, mm_no_way=1, mm_go_on=1, mm_laugh=1, mm_sad=1)))
LONG = {'pr_wait_2', 'pr_wait_3', 'pr_wait_4', 'mm_laugh_3', 'mm_go_5'}     # too long for this list, they are dealt like any other line
MEN, WOMEN = 'm1 m3 m5 m9 m2 m10 m6 m4 m11 m12 m14 m15 m16 m13 m7 m25 ar_m ru_m'.split(), 'f1 f3 f4 f2 f6 f10 f5 f12 f9 f7 ar_f'.split()
FEW = dict(hero=dict(pr_hi=9, pr_hi_morning=9, pr_hi_evening=9), **{v:dict(pr_hi_back=1, pr_hib_morning=1, pr_hib_evening=1, ps_yes=1, ps_no=1, ps_wait=1, pr_wait=1, pr_busy=1, ps_off=1, ps_warn=1) for v in ('cop_m', 'cop_f')})   # who needs only some
KINDS = {k:(r, n) for r, (_, _, K) in ROWS.items() for k, n in K.items()}
same = lambda t: re.sub(r'[^\u05D0-\u05EA?]', '', t)                        # "hey." and "hey!" are one recording, "yes?" is another one than "yes."
word = lambda u: u.get('say') or u['he']

def deal(U):
    """{ voice: { row: [unit, ...] } }: every voice starts at another line of the kind; a word it already has for another kind counts and costs nothing"""
    L = collections.defaultdict(list); [L[u['kind']].append(u) for u in U if u['kind'] in KINDS and u['to'] == 'any' and u['id'] not in LONG]; D = {}
    for v in MEN+WOMEN+list(FEW):
        sex = make.cast.P[v]['sex']; i = (MEN if v in MEN else WOMEN if v in WOMEN else ['cop_f', 'cop_m', 'hero']).index(v); has = {}; D[v] = {r:[] for r in ROWS}
        for k, (r, n) in KINDS.items():
            n = FEW[v].get(k, 0) if v in FEW else n; C = [u for u in L[k] if u['sex'] in (sex, 'any')]; n = min(len(C), int(n)+(i%round(1/(n%1)) == 0 if n%1 else 0)); C = C[i%len(C):]+C[:i%len(C)] if C else []; C.sort(key=lambda u: same(u['he']) not in has); D[v][r] += C[:n]; has.update((same(u['he']), u) for u in C[:n])
    return D
def units(U, done=()):
    """the list of all texts with the short ones dealt to their fixed voices. What is already recorded stays, whatever happens to the table"""
    W = collections.defaultdict(list); have = collections.defaultdict(list); [have[n.split('|')[0]].append(n.split('|')[1]) for n in done]
    for v, R in deal(U).items():
        for r, L in R.items(): [W[u['id'], u['sex']].append(v) for u in L]
    out = []
    for u in U:
        V = W.get((u['id'], u['sex']), []); V = V+[v for v in have.get(u['id'], []) if v not in V and u['kind'] in KINDS and u['to'] == 'any' and u['sex'] in (make.cast.P[v]['sex'], 'any')]
        out.append({**u, 'type':'sound', 'file':'short', 'voices':V, 'lufs':ROWS[KINDS[u['kind']][0]][1], 'shout':KINDS[u['kind']][0] == 'loud'} if V and u['kind'] in KINDS else u)
    K = list(KINDS); return sorted((u for u in out if u['file'] == 'short'), key=lambda u: K.index(u['kind']))+[u for u in out if u['file'] != 'short']
def order(L):
    """the sequence of an order: no two of a kind and no two with the same ending in a row, else the voice reads a list"""
    L, out = list(L), []
    while L: u = min(L, key=lambda u: (bool(out) and u['kind'] == out[-1]['kind'], bool(out) and u['he'][-1] == out[-1]['he'][-1], L.index(u))); L.remove(u); out.append(u)
    return out
def heard(whole, L):
    """share of wrong letters of every line, taken from what a recogniser wrote for the whole order: a single short word alone is hard to understand"""
    n = [asr_norm(u['he']) for u in L]; a = ''.join(n); hit = [0]*len(a)
    for i, _, k in difflib.SequenceMatcher(None, a, asr_norm(whole), False).get_matching_blocks(): hit[i:i+k] = [1]*k
    out, p = [], 0
    for w in n: out.append(1-sum(hit[p:p+len(w)])/max(1, len(w))); p += len(w)
    return out
def asr_norm(t): import asr, ear; return re.sub(r'[^\u05D0-\u05EA]', '', asr.norm(t)).translate(ear.LIKE)

def main():
    p = argparse.ArgumentParser(); p.add_argument('--max', type=float, default=100); p.add_argument('--voices', nargs='*'); p.add_argument('--rows', nargs='*'); p.add_argument('--plan', action='store_true'); p.add_argument('--anew', action='store_true', help='judge the orders that are paid once more'); p.add_argument('--seed', type=int, default=1); p.add_argument('--engine', default='eleven'); p.add_argument('--texts')
    a = p.parse_args(); U = make.units(a)[0]; M, E, conf = make.engine(a); P = make.Purse(conf['limit'], a.max); F = f'{make.WORK}/state.json'; S = make.load(F, {}); ship = make.load(make.SHIPPED, {}); J = collections.OrderedDict()
    for u in U:
        if u.get('file') == 'short':
            for v in u['voices']:
                n = f"{u['id']}|{v}|"; r = KINDS[u['kind']][0]
                if a.anew and n in S or not (S.get(n, {}).get('ok') and S[n]['text'] == word(u) or ship.get(n, {}).get('text') == word(u)) and not (S.get(n, {}).get('seed', 0) >= a.seed and S[n]['text'] == word(u)): J.setdefault((r, v), []).append(u)
    J = sorted(((k, L) for k, L in J.items() if (not a.voices or k[1] in a.voices) and (not a.rows or k[0] in a.rows)), key=lambda q: list(ROWS).index(q[0][0])); cost = collections.Counter(); T = collections.Counter(); bad = 0
    def ordered(r, v, L):
        Q = order({same(u['he']):u for u in reversed(L)}.values()); tag = ', '.join(w for w in (conf['people'][v].get('tag'), ROWS[r][0].strip('[] ')) if w); t = (f'[{tag}] ' if tag else '')+'\n'.join(word(u) for u in Q); return Q, t, E.order(v, t, 'v4', a.seed), ('again ' if a.seed > 1 else '')+f'short {r} {v}'
    def fetch(q):
        try: make.ask(E, P, *ordered(*q[0], q[1])[2:])
        except Exception: pass                                   # told below, when the order is read
    if not a.plan:
        with cf.ThreadPoolExecutor(3) as X: list(X.map(fetch, J))
    for (r, v), L in J:
        Q, t, o, what = ordered(r, v, L); cost[r] += E.price(o); T[r] += len(L)
        if a.plan: a.voices and print(v, r, repr(t)); continue
        import asr, ear, numpy as np
        try: x, sr, key, info = make.ask(E, P, o, what)
        except make.Empty as e: print('stopped:', e); break
        except Exception as e: print('!', v, r, type(e).__name__, str(e)[:200], flush=True); bad += 1; continue
        C = sounds.pieces(x, sr, info['marks'])
        if len(C) != len(Q): print('!', v, r, 'cut into', len(C), 'instead of', len(Q)); bad += 1; continue
        x16 = asr.r16(x, sr); W = heard(asr.zip_(x16), Q); R = {}; far = lambda u, w: w > max(.12, 1.6/max(1, len(re.sub(r'[^\u05D0-\u05EA]', '', re.sub(r'ח{3,}', '', u['he'])))))
        if any(far(u, w) for u, w in zip(Q, W)): W = [min(p) for p in zip(W, heard(' '.join(q.text for q in asr.whisper(x16)), Q))]          # the slow recogniser once for all, not for every word
        for u, c, w in zip(Q, C, W):
            y = tape.trim(tape.declip(x[int(c[0]*sr):int(c[1]*sr)]), sr); k = min(FAST, len(y)/sr/PASS*1.02) if r in ('plain', 'cross') and v != 'hero' else 1; y = tape.tempo(y, sr, k) if len(y) else y; he = re.sub(r'ח{3,}[, ]*', '', u['he']); j = ear.judge(np.concatenate([np.zeros(int(.25*sr), 'f4'), y, np.zeros(int(.25*sr), 'f4')]), sr, he, make.cast.P[v]['sex'], r == 'loud', second=far(u, w)) if len(y) > .1*sr else dict(why=['silent'], wrong=1., heard='', pace=0, floor=0, hz=0)
            why = [q for q in j['why'] if q not in ('noise', 'words') and not (q == 'slow' and he != u['he'])]; secs = len(y)/sr
            if far(u, min(w, j['wrong'])): why.append('words')
            if r in ('plain', 'cross') and secs > 1.9: why.append('long')
            R[same(u['he'])] = dict(ok=not why, why=why, key=key, cut=[round(q, 3) for q in c], secs=round(secs, 3), model='v4', wrong=round(min(w, j['wrong']), 3), heard=j['heard'], hz=j['hz'], pace=j['pace'], floor=j['floor'], seed=a.seed, **(dict(tempo=round(k, 3)) if k > 1.01 else {}))
        with make.alone(F):
            S = make.load(F, {}); S.update({f"{u['id']}|{v}|":{**R[same(u['he'])], 'text':word(u)} for u in L}); make.save(F, S)
        print(v, r, info.get('cost'), ' '.join(f"{'' if q['ok'] else '!'+'+'.join(q['why'])+':'}{q['secs']:.2f}" for q in R.values()), flush=True)
    print('lines', dict(T), sum(T.values()), '| credits', {k:round(c) for k, c in cost.items()}, round(sum(cost.values())), '| used', round(P.used, 1), 'ledger', P.spent(), 'refused', bad)
if __name__ == '__main__': main()
