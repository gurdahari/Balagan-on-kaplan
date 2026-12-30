"""Recorded voices for the game: from the texts in game/data/dialogue to game/assets/voice/<group>.mp3 and voice.json. Every step can be stopped and taken up again.

  make.py plan   [what]            what would be recorded: lines, characters, minutes, megabytes
  make.py speak  [what] --n 200    records the next 200 that are missing, listens to every take, tries again when it is bad
  make.py list   [what]            what failed, and why
  make.py pack                     cuts, levels and joins everything good into mp3 files and writes voice.json
  make.py check  [--n 40]          listens to lines cut out of the finished files, as the game does it
  make.py budget [characters]      what was paid for; with a number: sets the hard limit
  make.py say <person> "text"      one sentence, for trying out (--mood .8 --shout)
what: --files road fight (or kinds, or line ids)   --levels 1 2 (1 = every line once, 2 = the other sex, the other person addressed, 3 4 = more voices)   --voices m4 f3
      --engine eleven | zonos   --texts <folder with game/ and tools/dialogue/>   --max <characters for this run>

Nothing is paid for twice: every answer of an engine lies in the work folder (SPEECH_WORK) under a key made of the whole order, and takes.json remembers what is shipped.
The purse (ledger.tsv) counts characters before a request goes out; above the limit nothing is sent."""
import argparse, collections, concurrent.futures as cf, hashlib, importlib, json, os, random, re, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.normpath(HERE+'/../../..')
import cast, tape
WORK = os.environ.get('SPEECH_WORK', ROOT+'/.voice'); OUT = os.environ.get('SPEECH_OUT', ROOT+'/game/assets/voice'); LEDGER, SHIPPED = os.environ.get('SPEECH_LEDGER', HERE+'/ledger.tsv'), HERE+'/takes.json'
KBIT, CPS, GROUP = 48, 11.5, 1.5e6     # mp3 rate; characters spoken in a second, for estimates; biggest file
load = lambda p, d: json.load(open(p)) if os.path.exists(p) else d
def save(p, d, **k): os.makedirs(os.path.dirname(p), exist_ok=True); t = p+'.new'; f = open(t, 'w'); json.dump(d, f, ensure_ascii=False, **k); f.close(); os.replace(t, p)

class Purse:
    """characters paid so far, for all runs ever; one line per request, written before the request goes out"""
    def __init__(self, engine, limit, run=None): self.e, self.limit, self.run, self.lock, self.used = engine, limit, run, threading.Lock(), 0
    def spent(self):
        n = {}
        if os.path.exists(LEDGER):
            for l in open(LEDGER):
                c = l.rstrip('\n').split('\t')
                if len(c) >= 5 and c[1] == self.e: n[c[2]] = int(c[3])     # a later line with the same number replaces the first one
        return sum(n.values())
    def _row(self, no, chars, what):
        new = not os.path.exists(LEDGER)
        with open(LEDGER, 'a') as f: new and f.write('time\tengine\trequest\tcharacters\twhat\n'); f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())}\t{self.e}\t{no}\t{chars}\t{what}\n"); f.flush(); os.fsync(f.fileno())
    def pay(self, chars, what):
        with self.lock:
            if self.spent()+chars > self.limit: raise Empty(f'{self.e}: {self.spent()} characters used, {chars} more would pass the limit of {self.limit}')
            if self.run is not None and self.used+chars > self.run: raise Empty(f'{self.used} characters used in this run, its limit is {self.run}')
            self.used += chars; no = f'{time.time_ns():x}'; self._row(no, chars, what); return no
    def settle(self, no, before, real, what):
        with self.lock:
            if real != before: self.used += real-before; self._row(no, real, what)
class Empty(Exception): pass

def units(a):
    """all texts; the exporter of the dialogue folder resolves brackets and adds vowel signs"""
    root = os.path.abspath(a.texts or ROOT); r = subprocess.run(['node', root+'/tools/dialogue/spoken.mjs'], capture_output=True, text=True, check=True); U = json.loads(r.stdout); seen = {}
    for u in U:                                                        # an older exporter does not say who speaks in a conversation: told apart by role and sex
        if u['type'] in ('talk', 'ad') and 'person' not in u: L = seen.setdefault(u['kind'], []); k = (tuple(u['who']), u['sex']); L.append(k) if k not in L else 0; u['person'] = L.index(k); u['people'] = 2
    p = root+'/game/data/dialogue/cast.js'; C = json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import {{ CAST }} from {json.dumps('file://'+p)}; console.log(JSON.stringify(CAST))"], capture_output=True, text=True, check=True).stdout) if os.path.exists(p) else {}
    return U, C
name = lambda t: '|'.join([t['id'], t['voice'], t['to'] or ''])
text = lambda t: t['u'].get('say') or t['u']['he']
sha = lambda *a: hashlib.sha1(json.dumps(a, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
def chosen(a, all=False):
    U, C = units(a); T = cast.takes(U, C)
    if all: return T
    f = set(a.files or []); return [t for t in T if (not f or f & {t['u']['file'], t['u']['kind'], t['id']}) and t['level'] in a.levels and (not a.voices or t['voice'] in a.voices)]
def engine(a): m = importlib.import_module('engine_'+a.engine); conf = load(f'{HERE}/voices_{a.engine}.json', {}); return m, m.Engine(conf), conf

def ask(E, P, o, what):
    """from the work folder if this very order was ever answered, else from the engine, which is paid first"""
    d = f'{WORK}/{E.name}/raw'; k = sha(o); f = f'{d}/{k}.flac'; import soundfile as sf
    if os.path.exists(f): return (*tape.read(f), k, 0)
    c = E.price(o); no = P.pay(c, what) if E.paid else None
    try: x, sr, info = E.speak(o)
    except Exception as e:
        if no and type(e).__name__ in ('Refused', 'Stop'): P.settle(no, c, 0, what+' refused')     # an answer with an error is not charged; after a broken line the characters stay counted
        raise
    os.makedirs(d, exist_ok=True); sf.write(f+'.new', x, sr, format='FLAC', subtype='PCM_16'); os.replace(f+'.new', f); json.dump(dict(order=o, **info), open(f'{d}/{k}.json', 'w'), ensure_ascii=False)
    if no: P.settle(no, c, info.get('cost', c), what)
    return x, sr, k, info.get('cost', c)

def speak(a):
    import ear; T = chosen(a); M, E, conf = engine(a); P = Purse(E.name, conf.get('limit', 0), a.max); sp = f'{WORK}/{E.name}/state.json'; S = load(sp, {}); shipped = load(SHIPPED, {}); lock = threading.Lock(); halt = []
    todo = [t for t in sorted(T, key=lambda t: t['level']) if not (S.get(name(t), {}).get('text') == text(t) and (S[name(t)]['ok'] or not a.again)) and shipped.get(name(t), {}).get('text') != text(t)][:a.n]; t0 = time.time(); n = collections.Counter()
    U = [t for t in todo if t['voice'] not in conf.get('people', {})]
    if U: print('no voice in', f'voices_{E.name}.json for', sorted({t['voice'] for t in U})); todo = [t for t in todo if t['voice'] in conf['people']]
    def one(t):
        u, best, tried = t['u'], None, []; R = [t['voice']]*a.tries
        for step, v in enumerate(R):
            if halt: return
            o = E.order(v, text(t), u.get('mood') if u.get('mood') is not None else .3, bool(u.get('shout')), None, step, 1+step+a.seed)
            try: x, sr, k, c = ask(E, P, o, name(t))
            except Empty as e: halt.append(str(e)); break
            except Exception as e:
                if type(e).__name__ == 'Refused': tried.append(['refused', str(e)[:200]]); break
                halt.append(f'{type(e).__name__}: {e}'); break
            j = ear.judge(x, sr, u['he'], cast.P[v]['sex'], bool(u.get('shout'))); q = j['wrong']+.25*len(j['why'])+max(0, j['pace']-.13)*2; tried.append([j['why'], j['heard'], k])
            if best is None or q < best[0]: best = (q, k, j)
            if j['ok']: break
        if halt and not (best and best[2]['ok']): return
        r = dict(ok=bool(best and best[2]['ok']), key=best and best[1], text=text(t), tries=len(tried), **{k:best[2][k] for k in ('why', 'wrong', 'heard', 'secs', 'pace', 'floor', 'hz')}) if best else dict(ok=False, key=None, text=text(t), tries=len(tried), why=tried[0] if tried else ['?'])
        with lock: S[name(t)] = r; n['good' if r['ok'] else 'bad'] += 1; n['tries'] += r['tries']; n['secs'] += r.get('secs', 0); save(sp, S) if sum((n['good'], n['bad']))%10 == 0 else 0; print(('  ' if r['ok'] else 'X ')+name(t), r['tries'], r.get('secs'), '' if r['ok'] else f"{r['why']} | {u['he']} | {r.get('heard')}", flush=True)
    with cf.ThreadPoolExecutor(E.lanes) as X: list(X.map(one, todo))
    save(sp, S); print(f"{n['good']} good, {n['bad']} bad, {n['tries']} tries, {n['secs']:.0f} s of speech in {time.time()-t0:.0f} s; {P.used} characters paid in this run, {P.spent()} in all, limit {conf.get('limit', 0) if E.paid else 'none, free'}")
    if halt: print('stopped:', halt[0])

def pack(a):
    M, E, conf = engine(a); S = load(f'{WORK}/{E.name}/state.json', {}); V = load(OUT+'/voice.json', {}); old = load(SHIPPED, {}); T = {name(t):t for t in chosen(a, True)}; raw = f'{WORK}/{E.name}/raw/'
    have = lambda n: S.get(n, {}).get('ok') and S[n]['text'] == text(T[n]) and os.path.exists(raw+S[n]['key']+'.flac'); good = [n for n in T if have(n)]; new, lost = {}, [n for n in old if not have(n)]
    for f in dict.fromkeys(T[n]['u']['file'] for n in good):
        L = [n for n in good if T[n]['u']['file'] == f]; keep = [n for n in old if old[n]['file'] == f]
        if any(n in lost and n in T for n in keep): L = [n for n in L if n not in old or old[n]['text'] != text(T[n])]; done = {old[n]['group'] for n in keep}; new.update({n:old[n] for n in keep if n in T})  # finished files whose raw takes are gone stay as they are, new lines go into new files
        else: done = set()
        k, g, size = 1, [], 0; groups = []
        for n in L: s = S[n]['secs']*KBIT*125; g, size = (g, size) if size+s < GROUP else (groups.append(g) or [], 0); g.append(n); size += s
        if g: groups.append(g)
        for g in groups:
            while f'{f}_{k}' in done: k += 1
            G = f'{f}_{k}'; k += 1; clips = [tape.level(tape.trim(tape.rate(*tape.read(raw+S[n]['key']+'.flac'))), tape.RATE, -15.5 if T[n]['u'].get('shout') else -18) for n in g]; os.makedirs(OUT, exist_ok=True); at, d = tape.join(clips, f'{OUT}/{G}.mp3', kbit=KBIT) if KBIT != 48 else tape.join(clips, f'{OUT}/{G}.mp3')
            for n, (s, l) in zip(g, at): new[n] = dict(file=f, group=G, start=round(s, 3), secs=round(l, 3), text=text(T[n]), key=S[n]['key'], engine=E.name)
            print(G, len(g), 'lines', f"{len(d)/tape.RATE:.0f} s, {os.path.getsize(f'{OUT}/{G}.mp3')/1e6:.2f} MB, peak {tape.db(abs(d).max()):.1f} dBFS", flush=True)
    for n in old: new.setdefault(n, old[n]) if n in T and old[n]['file'] not in {x['file'] for x in new.values()} else 0
    J = collections.OrderedDict(voices={v:dict(sex=cast.P[v]['sex'], age=cast.P[v]['age']) for v in cast.P if any(n.split('|')[1] == v for n in new)})
    for n in T:
        if n in new: id, v, to = n.split('|'); q = new[n]; J.setdefault(id, []).append([q['group'], q['start'], q['secs'], v]+([to] if to else []))
    used = {q['group'] for q in new.values()}
    for f in os.listdir(OUT): os.remove(f'{OUT}/{f}') if f.endswith('.mp3') and f[:-4] not in used else 0
    with open(OUT+'/voice.json', 'w') as f: f.write('{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(v, separators=(',', ':')) for k, v in J.items())+'\n}\n')
    save(SHIPPED, new, indent=0); print(len(new), 'recordings of', len(J)-1, 'lines,', f"{sum(q['secs'] for q in new.values())/60:.1f} minutes, {sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))/1e6:.1f} MB")

def check(a):
    """cuts lines out of the finished files by voice.json alone and listens"""
    import ear, numpy as np; J = load(OUT+'/voice.json', {}); T = {name(t):t for t in chosen(a, True)}; L = [(id, q) for id, r in J.items() if id != 'voices' for q in r]; random.Random(a.seed).shuffle(L); files, bad, W = {}, 0, []
    for id, q in L:
        d = files[q[0]] if q[0] in files else files.setdefault(q[0], tape.play(f'{OUT}/{q[0]}.mp3')); s, e = int(q[1]*tape.RATE), int((q[1]+q[2])*tape.RATE); x = d[s:e]; quiet = max(tape.db(np.abs(d[max(0, s-int(.09*tape.RATE)):max(1, s-60)]).max()), tape.db(np.abs(d[e+400:e+int(.09*tape.RATE)]).max())); lo, pk = tape.lufs(x), tape.db(np.abs(x).max())
        t = T.get('|'.join([id, q[3], q[4] if len(q) > 4 else ''])); hot = bool(t and t['u'].get('shout')); w = [n for n, c in (('not silent around it', quiet > -48), ('too loud a peak', pk > -1.5), (f'loudness {lo:.1f}', not (-19.6 < lo < (-14.4 if hot else -17)) and q[2] > .5), ('unknown line', t is None)) if c]; W.append((lo, pk))
        if w: bad += 1; print(id, q, w)
    n = 0
    for id, q in L[:a.n]:
        t = T.get('|'.join([id, q[3], q[4] if len(q) > 4 else ''])); d = files[q[0]]; j = ear.judge(d[int(q[1]*tape.RATE):int((q[1]+q[2])*tape.RATE)], tape.RATE, t['u']['he']) if t else dict(ok=False, wrong=1, heard='')
        if 'words' in j.get('why', ['words']): n += 1; print(' ', id, q[3], j['wrong'], '|', t and t['u']['he'], '|', j['heard'])
    if W: lo, pk = zip(*W); print(f'{len(L)} recordings measured: loudness {min(lo):.1f} to {max(lo):.1f} LUFS, highest peak {max(pk):.1f} dBFS, {bad} with faults; {min(a.n, len(L))} listened to, {n} not understood')

def plan(a):
    T = chosen(a); M, E, conf = engine(a); S = load(f'{WORK}/{E.name}/state.json', {}); tot = collections.OrderedDict()
    for t in T: q = tot.setdefault((t['u']['file'], t['level']), [0, 0, 0, 0]); q[0] += 1; q[1] += len(text(t)); q[2] += len(t['u']['he'])/CPS; q[3] += bool(S.get(name(t), {}).get('ok'))
    print('file       level  takes  characters  minutes    MB  recorded')
    for (f, l), q in sorted(tot.items(), key=lambda k: (k[0][0], k[0][1])): print(f'{f:10} {l:5} {q[0]:6} {q[1]:11,} {q[2]/60:8.1f} {q[2]*KBIT/8000:5.1f} {q[3]:9}')
    c = [sum(q[i] for q in tot.values()) for i in range(4)]; print(f"{'all':16} {c[0]:6} {c[1]:11,} {c[2]/60:8.1f} {c[2]*KBIT/8000:5.1f} {c[3]:9}"); print('lines per voice:', dict(collections.Counter(t['voice'] for t in T).most_common()))
def fails(a):
    M, E, conf = engine(a); S = load(f'{WORK}/{E.name}/state.json', {}); T = {name(t):t for t in chosen(a)}
    for n, r in S.items():
        if n in T and not r['ok']: print(n, r['why'], '| wanted:', T[n]['u']['he'], '| heard:', r.get('heard'))
def budget(a):
    p = f'{HERE}/voices_{a.engine}.json'
    if a.rest: c = load(p, {}); c['limit'] = int(a.rest[0].replace(',', '')); save(p, c, indent=1)
    c = load(p, {}); s = Purse(a.engine, 0).spent(); print(f"{a.engine}: {s:,} characters paid, limit {c.get('limit', 0):,}, left {c.get('limit', 0)-s:,}")
def say(a):
    import ear; M, E, conf = engine(a); P = Purse(E.name, conf.get('limit', 0), a.max); o = E.order(a.rest[0], a.rest[1], a.mood, a.shout, None, 0, 1+a.seed); x, sr, k, c = ask(E, P, o, 'say '+a.rest[0]); f = f'{WORK}/say_{a.rest[0]}_{k}.mp3'; tape.mp3(tape.level(tape.trim(tape.rate(x, sr)), tape.RATE, -15.5 if a.shout else -18), tape.RATE, f); print(f, c, 'characters', ear.judge(x, sr, a.rest[1], cast.P[a.rest[0]]['sex'], a.shout))
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('do', choices='plan speak list pack check budget say'.split()); p.add_argument('rest', nargs='*'); p.add_argument('--engine', default='eleven'); p.add_argument('--texts'); p.add_argument('--files', nargs='*'); p.add_argument('--voices', nargs='*'); p.add_argument('--levels', nargs='*', type=int, default=[1, 2, 3, 4, 5])
    p.add_argument('--n', type=int, default=200); p.add_argument('--tries', type=int, default=3); p.add_argument('--seed', type=int, default=0); p.add_argument('--max', type=int); p.add_argument('--again', action='store_true', help='also what failed before'); p.add_argument('--mood', type=float, default=.3); p.add_argument('--shout', action='store_true')
    a = p.parse_args(); dict(plan=plan, speak=speak, list=fails, pack=pack, check=check, budget=budget, say=say)[a.do](a)
