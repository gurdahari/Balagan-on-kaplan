"""Recorded voices for the game: from the texts in game/data/dialogue to game/assets/voice/<group>.mp3 and voice.json. Every step can be stopped and taken up again.

  make.py plan   [what]            what would be recorded: lines, characters, credits, minutes, megabytes
  make.py speak  [what] --n 200    records the next 200 that are missing, most heard first; listens to every take
  make.py list   [what]            what failed, and why
  make.py pack                     cuts, levels and joins the new good takes into mp3 files and writes voice.json (--all: everything again)
  make.py check  [--n 40]          listens to lines cut out of the finished files, as the game does it
  make.py todo                     still_to_record.tsv: what is missing, most heard first, with characters and price
  make.py budget                   what was paid for
  make.py say <person> "text"      one sentence, for trying out (--model turbo)
what: --files road fight (or kinds, or line ids)   --levels 1 2 (1 = every line once, 2 3 4 = more voices, 9 = said to a woman)   --voices m4 f3
      --texts <folder with game/ and tools/dialogue/>   --max <credits for this run>   --model v4 | turbo (else by kind)

Nothing is paid for twice: every answer lies in the work folder (SPEECH_WORK) under a key made of the whole order, and takes.json remembers what is shipped.
The purse (ledger.tsv) is charged before a request goes out; above the limit in voices_eleven.json nothing is sent. Second takes may use a tenth of what was spent."""
import argparse, collections, concurrent.futures as cf, contextlib, fcntl, hashlib, importlib, json, os, random, re, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.normpath(HERE+'/../../..')
import cast, tape
WORK = os.environ.get('SPEECH_WORK', ROOT+'/.voice'); OUT = os.environ.get('SPEECH_OUT', ROOT+'/game/assets/voice'); LEDGER, SHIPPED = os.environ.get('SPEECH_LEDGER', HERE+'/ledger.tsv'), os.environ.get('SPEECH_TAKES', HERE+'/takes.json')
CPS, GROUP = 10.5, .8e6     # letters spoken in a second, for estimates; biggest file
load = lambda p, d: json.load(open(p)) if os.path.exists(p) else d
def save(p, d, **k):
    os.makedirs(os.path.dirname(p), exist_ok=True); t = p+'.new'
    with open(t, 'w') as f: json.dump(d, f, ensure_ascii=False, **k)
    os.replace(t, p)
sha = lambda *a: hashlib.sha1(json.dumps(a, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]

@contextlib.contextmanager
def alone(p):
    """one program at a time at this file"""
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p+'.lock', 'w') as f: fcntl.flock(f, fcntl.LOCK_EX); yield
class Empty(Exception): pass
class Purse:
    """credits paid so far, for all runs ever; a line is written before the request goes out, a later line with the same number replaces it"""
    lock = threading.RLock()
    def __init__(self, limit, run=None): self.limit, self.run, self.used = limit, run, 0
    @staticmethod
    def book():
        n = {}
        if os.path.exists(LEDGER):
            for l in open(LEDGER):
                c = l.rstrip('\n').split('\t')
                if len(c) >= 6 and c[0] != 'time': n[c[2]] = (float(c[4]), int(c[3]), c[1], c[5])
        return n
    def spent(self, again=False): return sum(v[0] for v in self.book().values() if not again or v[3].startswith('again '))
    def _row(self, no, model, letters, credits, what):
        new = not os.path.exists(LEDGER)
        with open(LEDGER, 'a') as f: f.write('time\tmodel\trequest\tcharacters\tcredits\twhat\n' if new else ''); f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())}\t{model}\t{no}\t{letters}\t{credits:g}\t{what}\n"); f.flush(); os.fsync(f.fileno())
    def pay(self, credits, letters, model, what):
        with self.lock, alone(WORK+'/ledger'):
            s = self.spent()
            if s+credits > self.limit: raise Empty(f'{s:g} credits used, {credits:g} more would pass the limit of {self.limit}')
            if self.run is not None and self.used+credits > self.run: raise Empty(f'{self.used:g} credits used in this run, its limit is {self.run}')
            if what.startswith('again ') and self.spent(True)+credits > max(300, .1*s): raise Empty('a tenth of the money is gone on second takes')
            self.used += credits; no = f'{time.time_ns():x}'; self._row(no, model, letters, credits, what); return no
    def settle(self, no, model, letters, before, real, what):
        with self.lock, alone(WORK+'/ledger'): self.used += real-before; self._row(no, model, letters, real, what)

def ask(E, P, o, what):
    """-> samples, rate, key, info. From the work folder if this very order was ever answered, else from the engine, which is paid first"""
    import soundfile as sf; d = f'{WORK}/raw'; k = sha(o); f = f'{d}/{k}.flac'
    if os.path.exists(f): return (*tape.read(f), k, json.load(open(f'{d}/{k}.json')))
    c, n = E.price(o), E.letters(o); no = P.pay(c, n, o['model'], what) if E.paid else None
    try: x, sr, info = E.speak(o)
    except Exception as e:
        if no and type(e).__name__ in ('Refused', 'Stop'): P.settle(no, o['model'], n, c, 0, what+' (refused)')     # an error is not charged; after a broken line the credits stay counted
        raise
    os.makedirs(d, exist_ok=True); info = dict(order=o, **info); json.dump(info, open(f'{d}/{k}.json', 'w'), ensure_ascii=False); sf.write(f+'.new', x, sr, format='FLAC', subtype='PCM_16'); os.replace(f+'.new', f)
    if no: P.settle(no, o['model'], n, c, info.get('cost', c), what)
    return x, sr, k, info

def units(a):
    """all texts; the exporter of the dialogue folder resolves brackets and adds vowel signs; cast.js describes the roles"""
    root = os.path.abspath(a.texts or ROOT); run = lambda *c: json.loads(subprocess.run(['node', *c], capture_output=True, text=True, check=True).stdout)
    X = run(HERE+'/more.mjs') if root == ROOT else dict(units=[], rates={}, scenes=None)
    U = run(root+'/tools/dialogue/spoken.mjs')+X['units']
    if root == ROOT: U = __import__('sounds').units()+__import__('short').units(U, {*load(SHIPPED, {}), *(n for n, r in load(f'{WORK}/state.json', {}).items() if r.get('ok'))})
    return U, (X['rates'], X['scenes']), run('--input-type=module', '-e', f"import {{ CAST }} from {json.dumps('file://'+root+'/game/data/dialogue/cast.js')}; console.log(JSON.stringify(CAST))")
name = lambda t: '|'.join([t['id'], t['voice'], t['to'] or ''])
text = lambda t: t['u'].get('say') or t['u']['he']
def chosen(a, all=False):
    U, (R, Q), C = units(a); T = cast.takes(U, C, {*load(SHIPPED, {}), *(n for n, r in load(f'{WORK}/state.json', {}).items() if r.get('ok'))}, R, Q)
    if all: return T
    f = set(a.files or []); return [t for t in T if (not f or f & {t['u']['file'], t['u']['kind'], t['id']}) and t['level'] in a.levels and (not a.voices or t['voice'] in a.voices)]
def engine(a): m = importlib.import_module('engine_'+a.engine); conf = load(f'{HERE}/voices_{a.engine}.json', {}); return m, m.Engine(conf), conf
def model(t, a=None): return a.model if a and a.model else t['model']
def spoken(t, conf): return cast.direct(t['u'], conf['people'][t['voice']])
def mood(s): m = re.match(r'\[([^\]]*)\] (.*)', s, re.S); return (m[1], m[2]) if m else ('', s)       # "[angry] text" -> direction, text
def scenes(T):
    """whole conversations (everything one after the other in one request: the answers fit the question) and single lines"""
    S = collections.OrderedDict()
    for t in T: S.setdefault(('scene', t['u']['kind']) if t.get('scene') or t['u']['type'] in ('talk', 'ad') and t['u'].get('people', 2) > 1 else ('line', name(t)), []).append(t)
    return S

def cuts(x, sr, parts, n):
    """a recorded scene -> [from, to] in seconds for each of its n lines; the border goes to the quietest moment near the time stamp"""
    import numpy as np; f = tape.frames(x, sr); P = {}
    for i, s, e in parts or []:
        if i is not None: a, b = P.get(i, (1e9, 0)); P[i] = (min(a, s), max(b, e))
    if len(P) != n: return None
    B = [0.]+[(P[i][1]+P[i+1][0])/2 for i in range(n-1)]+[len(x)/sr]
    for i in range(1, n):
        lo, hi = max(int((P[i-1][1]-.12)*100), int(B[i-1]*100)+5), min(int((P[i][0]+.12)*100), int((P[i][1])*100)-5); hi = max(hi, lo+2); w = f[lo:hi]
        if len(w): g = np.convolve(w, np.ones(5)/5, 'same') if len(w) > 9 else w; B[i] = (lo+int(np.argmin(g))+.5)/100
    return [[B[i], B[i+1]] for i in range(n)]

def speak(a):
    import ear; T = chosen(a); M, E, conf = engine(a); P = Purse(conf.get('limit', 0), a.max); sp = f'{WORK}/state.json'; S = load(sp, {}); N = {}; shipped = load(SHIPPED, {}); lock = threading.Lock(); halt = []; t0 = time.time(); n = collections.Counter()
    done = lambda t: shipped.get(name(t), {}).get('text') == text(t) or S.get(name(t), {}).get('text') == text(t) and (S[name(t)]['ok'] or not a.again)
    nobody = sorted({t['voice'] for t in T if t['voice'] not in conf.get('people', {})}); nobody and print('no voice in the table for', nobody); J, m = [], 0
    for k, L in sorted(scenes([t for t in T if t['voice'] in conf['people']]).items(), key=lambda q: -max(t['heard'] for t in q[1])):
        if a.single and k[0] == 'scene': J += [(('line', name(t)), [t]) for t in L if not done(t)]; m += len(L)
        elif not all(done(t) for t in L): J.append((k, L)); m += len(L)
        if m >= a.n: break
    if a.batch:                                                                          # lines of one voice in one mood are one order of up to a.batch letters, so that the direction is paid once
        G = collections.OrderedDict(); [G.setdefault((L[0]['voice'], mood(spoken(L[0], conf))[0], model(L[0], a)), []).append(L[0]) for k, L in J if k[0] == 'line']; J = [q for q in J if q[0][0] != 'line']
        for g, L in G.items():
            Q = [[]]
            for t in L: Q[-1] and sum(len(text(q)) for q in Q[-1])+len(text(t)) > a.batch and Q.append([]); Q[-1].append(t)
            J += [((('batch', ' '.join(g[:2])) if len(q) > 1 else ('line', name(q[0]))), q) for q in Q]
    def keep(t, x, sr, k, cut, md, tries):
        u = t['u']; y = x if cut is None else x[int(cut[0]*sr):int(cut[1]*sr)]; j = ear.judge(y, sr, u['he'], cast.P[t['voice']]['sex'], bool(u.get('shout'))); r = dict(ok=j['ok'], key=k, cut=cut, text=text(t), model=md, tries=tries, **{q:conf['people'][t['voice']][q] for q in ('rate',) if q in conf['people'][t['voice']]}, **{k:j[k] for k in ('why', 'wrong', 'heard', 'secs', 'pace', 'floor', 'hz')})
        with lock:
            old = S.get(name(t)); bad = lambda r: r['wrong']+.25*len(r['why'])
            if not old or old['text'] != r['text'] or r['ok'] and not old['ok'] or bad(r) < bad(old): S[name(t)] = N[name(t)] = r
        return r
    def store():
        with lock, alone(sp): save(sp, {**load(sp, {}), **N})
    def tell(t, r): n['good' if r['ok'] else 'bad'] += 1; n['secs'] += r['secs']; print(('  ' if r['ok'] else 'X ')+name(t), r['model'], r['tries'], r['secs'], '' if r['ok'] else f"{r['why']} | {t['u']['he']} | {r['heard']}", flush=True)
    def line(t, first=1):
        md = model(t, a); r = S.get(name(t)) if first > 1 else None
        for step in range(first, a.tries+1):
            q = ask(E, P, E.order(t['voice'], spoken(t, conf), md, step+a.seed, *([.75] if step > 2 else [])), ('again ' if step > 1 else '')+name(t)); r = keep(t, q[0], q[1], q[2], None, md, step)
            if r['ok']: break
        return r
    def scene(L):
        """one request for all of it; only the lines that came out badly are spoken again, alone"""
        md = model(L[0], a); L = sorted(L, key=lambda t: t['n'] if t.get('scene') else int(t['id'].rsplit('.', 1)[1])); o = E.scene([(t['voice'], spoken(t, conf)) for t in L], md, 1+a.seed); x, sr, k, info = ask(E, P, o, 'scene '+L[0]['u']['kind']); C = cuts(x, sr, info.get('parts'), len(L))
        for i, t in enumerate(L):
            r = keep(t, x, sr, k, C[i], md, 1) if C else None
            if not r or not r['ok'] and a.tries > 1: r = line(t, 2)
            tell(t, r)
    def batch(L):
        import sounds; md = model(L[0], a); H = [mood(spoken(t, conf)) for t in L]; x, sr, k, info = ask(E, P, E.order(L[0]['voice'], (f'[{H[0][0]}] ' if H[0][0] else '')+'\n'.join(h[1] for h in H), md, 1+a.seed), f"{len(L)} lines of {L[0]['voice']}"); C = sounds.pieces(x, sr, info['marks'])
        for i, t in enumerate(L):
            r = keep(t, x, sr, k, C[i], md, 1) if len(C) == len(L) else None
            if not r or not r['ok'] and a.tries > 1: r = line(t, 2)
            tell(t, r)
    def job(q):
        if halt: return
        try: scene(q[1]) if q[0][0] == 'scene' else batch(q[1]) if q[0][0] == 'batch' else tell(q[1][0], line(q[1][0]))
        except Empty as e: halt.append(str(e)) if 'second takes' not in str(e) else [tell(t, S[name(t)]) for t in q[1] if name(t) in S and not S[name(t)]['ok']]
        except Exception as e:
            print('!', q[0][1], type(e).__name__, str(e)[:300], flush=True); n['refused'] += 1
            if type(e).__name__ != 'Refused' or n['refused'] > 12: halt.append(f'{type(e).__name__}: {str(e)[:300]}')
        store()
    with cf.ThreadPoolExecutor(E.lanes) as X: list(X.map(job, J))
    store(); print(f"{n['good']} good, {n['bad']} bad, {n['refused']} refused; {n['secs']:.0f} s of speech in {time.time()-t0:.0f} s; {P.used:.0f} credits in this run, {P.spent():.0f} in all of {conf.get('limit', 0)}, {P.spent(True):.0f} on second takes")
    if halt: print('stopped:', halt[0])

def judge(a):
    """hears the rejected takes once more, after a change of the rules in ear.py; costs nothing"""
    import ear; sp = f'{WORK}/state.json'; S, T, N = load(sp, {}), {name(t):t for t in chosen(a, True)}, {}
    for n, r in S.items():
        t = T.get(n)
        if r['ok'] and not a.again or not t or r['text'] != text(t): continue
        x, sr = tape.read(f"{WORK}/raw/{r['key']}.flac"); c = r.get('cut'); j = ear.judge(x if not c else x[int(c[0]*sr):int(c[1]*sr)], sr, t['u']['he'], cast.P[t['voice']]['sex'], bool(t['u'].get('shout')))
        if j['ok'] != r['ok']: N[n] = {**r, **{k:j[k] for k in ('ok', 'why', 'wrong', 'heard', 'secs', 'pace', 'floor', 'hz')}}; print('good now' if j['ok'] else f"bad now {j['why']}", n, t['u']['he'][:60])
    with alone(sp): save(sp, {**load(sp, {}), **N})
    print(len(N), 'changed')
def clip(r):
    """the finished line of a recording. rate = the pace of this person: 0.93 = slower and deeper, as if the tape ran slower; nothing is computed into the voice, so nothing sounds like a machine"""
    x, sr = tape.read(f"{WORK}/raw/{r['key']}.flac"); c = r.get('cut'); x = tape.rate(tape.declip(x if not c else x[int(c[0]*sr):int(c[1]*sr)]), sr); return tape.tempo(tape.trim(tape.rate(x, round(tape.RATE*r['rate']/100)*100, tape.RATE) if r.get('rate') else x, tape.RATE), tape.RATE, r.get('tempo') or 1)
def alike(S, names):
    """which voices sound alike: height and colour of up to 14 calm lines each -> { voice: [others of the same sex, the most similar first] }"""
    import ear, numpy as np; by, F = collections.defaultdict(list), {}
    for n in sorted(names, key=lambda n: (sha(n))): by[n.split('|')[1]].append(n)
    for v, L in by.items():
        C, H = [], []
        for n in sorted(L, key=lambda n: '!' in S[n]['text'])[:14]:
            x = clip(S[n]); c = tape.colour(x, tape.RATE)
            if c is not None and S[n].get('hz'): C.append(c); H.append(np.log2(S[n]['hz'])*12)
        if C: F[v] = (np.mean(C, 0), float(np.median(H)))
    d = lambda a, b: float(np.sqrt(((F[a][0]-F[b][0])**2).mean())/3+abs(F[a][1]-F[b][1])/3+(cast.P[a]['age'] != cast.P[b]['age'])*1.2+3*('_' in a+b))          # an accent is never like another voice
    return {v:sorted((w for w in F if w != v and w not in ('hero', 'cop_m', 'cop_f') and cast.P[w]['sex'] == cast.P[v]['sex'] and d(v, w) < 2.6), key=lambda w: d(v, w)) for v in F}
# in which order the game fetches the packs while it runs; what is not in the list comes last
FIRST = 'sounds short people hero missions road life talk scenes menu fight police protest'.split()
def pack(a):
    """finished files are not touched again, so that the repository does not grow with every run: new lines go into new files, only the last small file of a kind is filled up"""
    S = load(f'{WORK}/state.json', {}); old = {} if a.all else load(SHIPPED, {}); T = {name(t):t for t in chosen(a, True)}; good = lambda n: S.get(n, {}).get('ok') and S[n]['text'] == text(T[n]) and os.path.exists(f"{WORK}/raw/{S[n]['key']}.flac")
    new = {n:q for n, q in old.items() if n in T and q['text'] == text(T[n])}; groups = collections.defaultdict(list)
    for n, q in new.items(): groups[q['group']].append(n)
    for f in dict.fromkeys(t['u']['file'] for t in T.values()):
        L = [n for n in T if n not in new and T[n]['u']['file'] == f and good(n)]
        if not L: continue
        own = sorted((g for g in {q['group'] for q in old.values()} if re.fullmatch(re.escape(f)+r'_\d+', g)), key=lambda g: int(g.rsplit('_', 1)[1])); k = int(own[-1].rsplit('_', 1)[1])+1 if own else 1
        if own and os.path.exists(f'{OUT}/{own[-1]}.mp3') and os.path.getsize(f'{OUT}/{own[-1]}.mp3') < .6*GROUP and all(good(n) and S[n]['key'] == new[n]['key'] for n in groups[own[-1]]): L = groups[own[-1]]+L; k -= 1
        order = {n:i for i, n in enumerate(T)}; L.sort(key=order.get); G, size = [[]], 0
        for n in L:
            s = S[n]['secs']*a.kbit*125
            if size+s > GROUP and G[-1]: G.append([]); size = 0
            G[-1].append(n); size += s
        for i, g in enumerate(G):
            one = {}; [one.setdefault((S[n]['key'], str(S[n].get('cut'))), n) for n in g]       # equal words of two kinds are one recording
            nm = f'{f}_{k+i}'; os.makedirs(OUT, exist_ok=True); at, d = tape.join([tape.level(clip(S[n]), tape.RATE, T[n]['u'].get('lufs') or (-15.5 if T[n]['u'].get('shout') else -18)) for n in one.values()], f'{OUT}/{nm}.mp3', kbit=a.kbit); at = dict(zip(one, at))
            for n in g:
                s, l = at[S[n]['key'], str(S[n].get('cut'))]; new[n] = dict(group=nm, start=round(s, 3), secs=round(l, 3), text=text(T[n]), key=S[n]['key'], cut=S[n].get('cut'), model=S[n]['model'])
            print(nm, len(g), 'lines', f"{len(d)/tape.RATE:.0f} s, {os.path.getsize(f'{OUT}/{nm}.mp3')/1e6:.2f} MB, peak {tape.db(abs(d).max()):.1f} dBFS", flush=True)
    near = alike(S, [n for n in new if n in S and os.path.exists(f"{WORK}/raw/{S[n]['key']}.flac")]); used = sorted({q['group'] for q in new.values()}, key=lambda g: (next((i for i, f in enumerate(FIRST) if g.startswith(f)), 99), g.rsplit('_', 1)[0], int(g.rsplit('_', 1)[1])))
    J = collections.OrderedDict(voices={v:dict(sex=p['sex'], age=p['age'], near=near.get(v, [])[:6]) for v, p in cast.P.items() if any(n.split('|')[1] == v for n in new)}, packs={g:round(os.path.getsize(f'{OUT}/{g}.mp3')/1e6, 2) for g in used})
    for n in T:
        if n in new: id, v, to = n.split('|'); q = new[n]; [J.setdefault(k, []).append([q['group'], q['start'], q['secs'], v]+([to] if to else [])) for k in (id, *(T[n]['u'].get('keys', ()) if T[n]['u']['file'] == 'menu' else ()))]
    used = {q['group'] for q in new.values()}
    for g in {q['group'] for q in load(SHIPPED, {}).values()}-used: os.path.exists(f'{OUT}/{g}.mp3') and os.remove(f'{OUT}/{g}.mp3')
    with open(OUT+'/voice.json', 'w') as f: f.write('{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(v, separators=(',', ':')) for k, v in J.items())+'\n}\n')
    os.makedirs(os.path.dirname(SHIPPED), exist_ok=True)
    with open(SHIPPED, 'w') as f: f.write('{\n'+',\n'.join(json.dumps(n, ensure_ascii=False)+':'+json.dumps(new[n], ensure_ascii=False, separators=(',', ':')) for n in T if n in new)+'\n}\n')
    print(len(new), 'recordings of', len(J)-2, 'lines,', f"{sum(q['secs'] for q in new.values())/60:.1f} minutes, {sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))/1e6:.1f} MB in the voice folder")

def check(a):
    """cuts lines out of the finished files by voice.json alone and listens"""
    import ear, numpy as np; J = load(OUT+'/voice.json', {}); T = {name(t):t for t in chosen(a, True)}; K = {k for t in T.values() if t['u']['file'] == 'menu' for k in t['u'].get('keys', ())}; L = [(id, q) for id, r in J.items() if id not in ('voices', 'packs') and id not in K for q in r]; random.Random(a.seed).shuffle(L); files, bad, W = {}, 0, []; R = tape.RATE
    for id, q in L:
        d = files[q[0]] if q[0] in files else files.setdefault(q[0], tape.play(f'{OUT}/{q[0]}.mp3')); s, e = int(q[1]*R), int((q[1]+q[2])*R); x = d[s:e]; quiet = max(tape.db(np.abs(d[max(0, s-int(.09*R)):max(1, s-60)]).max()), tape.db(np.abs(d[e+400:e+int(.09*R)]).max(initial=0))); lo, pk = tape.lufs(x), tape.db(np.abs(x).max())
        t = T.get('|'.join([id, q[3], q[4] if len(q) > 4 else ''])); aim = t and t['u'].get('lufs') or (-15.5 if t and t['u'].get('shout') else -18); w = [n for n, c in (('not silent around it', quiet > -46), ('too loud a peak', pk > -1.5), (f'loudness {lo:.1f}', q[2] > .5 and not aim-2.2 < lo < aim+1.1), ('unknown line', t is None)) if c]; W.append((lo, pk))
        if w: bad += 1; print(id, q, w)
    n = 0
    for id, q in L[:a.n]:
        t = T.get('|'.join([id, q[3], q[4] if len(q) > 4 else ''])); d = files[q[0]]; j = ear.judge(d[int(q[1]*R):int((q[1]+q[2])*R)], R, t['u']['he']) if t else dict(why=['words'], wrong=1, heard='')
        if 'words' in j['why']: n += 1; print(' ', id, q[3], j['wrong'], '|', t and t['u']['he'], '|', j['heard'])
    if W: lo, pk = zip(*W); print(f'{len(L)} recordings measured: loudness {min(lo):.1f} to {max(lo):.1f} LUFS, highest peak {max(pk):.1f} dBFS, {bad} with faults; {min(a.n, len(L))} listened to, {n} not understood')

def missing(a, T):
    S = load(f'{WORK}/state.json', {}); shipped = load(SHIPPED, {}); return [t for t in T if not (shipped.get(name(t), {}).get('text') == text(t) or S.get(name(t), {}).get('ok') and S[name(t)]['text'] == text(t))]
def plan(a):
    T = chosen(a); M, E, conf = engine(a); left = {name(t) for t in missing(a, T)}; tot = collections.OrderedDict()
    for t in T: s = spoken(t, conf) if t['voice'] in conf.get('people', {}) else text(t); q = tot.setdefault((t['u']['file'], t['level']), [0, 0, 0, 0, 0]); q[0] += 1; q[1] += len(s); q[2] += len(s)*E.price_of[model(t, a)]; q[3] += len(t['u']['he'])/CPS; q[4] += name(t) not in left
    f = lambda q: f'{q[0]:6} {q[1]:11,} {q[2]:8,.0f} {q[3]/60:8.1f} {q[3]*a.kbit/8000:5.1f} {q[4]:9}'; print('file       level  takes  characters  credits  minutes    MB  recorded')
    for (n, l), q in sorted(tot.items()): print(f'{n:10} {l:5}', f(q))
    print(f"{'all':16}", f([sum(q[i] for q in tot.values()) for i in range(5)])); print('lines per voice:', dict(collections.Counter(t['voice'] for t in T).most_common()))
def todo(a):
    M, E, conf = engine(a); T = [t for t in missing(a, chosen(a)) if t['voice'] in conf['people']]; T.sort(key=lambda t: -t['heard']); s = 0
    with open(HERE+'/still_to_record.tsv', 'w') as f:
        f.write('heard\tid\tvoice\tsaid to\tmodel\tcharacters\tcredits\tcredits so far\ttext\n')
        for t in T: d = spoken(t, conf); c = len(d)*E.price_of[model(t, a)]; s += c; f.write(f"{t['heard']:.2f}\t{t['id']}\t{t['voice']}\t{t['to'] or ''}\t{model(t, a)}\t{len(d)}\t{c:.1f}\t{s:.0f}\t{d}\n")
    print(len(T), 'recordings still to make,', round(s), 'credits, in still_to_record.tsv; the most heard come first')
    A, F = collections.Counter(t['u']['file'] for t in chosen(a)), collections.OrderedDict()
    for t in sorted(T, key=lambda t: t['u']['file']): q = F.setdefault(t['u']['file'], collections.Counter()); q[model(t, a)] += len(spoken(t, conf)); q['n'] += 1
    for f in A: q = F.get(f, {}); print(f"| {f} | {A[f]-q.get('n', 0)} | {q.get('n', 0)} | {q.get('v4', 0):,} | {q.get('turbo', 0):,} | {sum(q.get(m, 0)*E.price_of[m] for m in ('v4', 'turbo')):,.0f} |")
    print('| all |', sum(A.values())-len(T), '|', len(T), '|', ' | '.join(f"{sum(q[m] for q in F.values()):,}" for m in ('v4', 'turbo')), '|', f'{s:,.0f} |')
def fails(a):
    S = load(f'{WORK}/state.json', {}); T = {name(t):t for t in chosen(a)}
    for n, r in S.items():
        if n in T and not r['ok']: print(n, r['why'], r['model'], '| wanted:', T[n]['u']['he'], '| heard:', r.get('heard'))
def budget(a):
    c = load(f'{HERE}/voices_{a.engine}.json', {}); B = Purse.book(); by = collections.defaultdict(lambda: [0, 0, 0])
    for v in B.values(): q = by[v[2]]; q[0] += 1; q[1] += v[1]; q[2] += v[0]
    for m, q in by.items(): print(f'{m:6} {q[0]:5} requests {q[1]:8,} characters {q[2]:8,.0f} credits = {q[2]/max(1, q[1]):.3f} a character')
    p = Purse(0); print(f"spent {p.spent():,.0f} of {c.get('limit', 0):,} credits, {p.spent(True):,.0f} of it on second takes")
def say(a):
    import ear; M, E, conf = engine(a); P = Purse(conf.get('limit', 0), a.max); o = E.order(a.rest[0], a.rest[1], a.model or 'v4', 1+a.seed); x, sr, k, info = ask(E, P, o, 'say '+a.rest[0]); f = f'{WORK}/say_{a.rest[0]}_{k}.mp3'; tape.mp3(tape.level(tape.trim(tape.rate(x, sr), tape.RATE), tape.RATE), tape.RATE, f, 96); print(f, info.get('cost'), 'credits', ear.judge(x, sr, a.rest[1], cast.P.get(a.rest[0], {}).get('sex'), True))
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('do', choices='plan speak list judge pack check todo budget say'.split()); p.add_argument('rest', nargs='*'); p.add_argument('--engine', default='eleven'); p.add_argument('--model'); p.add_argument('--texts'); p.add_argument('--files', nargs='*'); p.add_argument('--voices', nargs='*'); p.add_argument('--levels', nargs='*', type=int, default=[1, 2, 3, 4])
    p.add_argument('--n', type=int, default=200); p.add_argument('--batch', type=int, default=0, help='letters of one voice in one order'); p.add_argument('--tries', type=int, default=2); p.add_argument('--seed', type=int, default=0); p.add_argument('--max', type=float); p.add_argument('--again', action='store_true', help='also what failed before'); p.add_argument('--single', action='store_true', help='conversations line by line'); p.add_argument('--all', action='store_true'); p.add_argument('--kbit', type=int, default=48)
    a = p.parse_args(); dict(plan=plan, speak=speak, list=fails, judge=judge, pack=pack, check=check, todo=todo, budget=budget, say=say)[a.do](a)
