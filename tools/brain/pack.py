# From the vectors of the sentence model to the small file of the game: python -I pack.py <texts.json> <en.npz> <he.npz or -> <out.bin> [--test]
# 1024 numbers become 64: the directions in which lines of one kind differ least and all lines differ most (discriminant analysis with shrinkage), facts are turned the same way; then 8 bits each.
import sys, json, hashlib, struct, base64
import numpy as np
src, en, he, out = sys.argv[1:5]; TEST = '--test' in sys.argv; D = 64
TASK = 'Given a moment in the street, retrieve what somebody there would say about it'; T = json.load(open(src)); key = lambda s: hashlib.md5(s.encode()).hexdigest()
def text(t, lang): return f'Instruct: {TASK}\nQuery: {t[lang]}' if t['kind'] == 'atom' else t[lang]
def table(path): z = np.load(path); return dict(zip(z['k'].tolist(), z['v']))
M = table(en); n = len(T); T = [t for t in T if key(text(t, 'en')) in M]; print(len(T), 'of', n, 'texts have their numbers')
def vecs(path, lang): N = M if lang == 'en' else table(path); return np.stack([N[key(text(t, lang))] for t in T]).astype(np.float64)
E = vecs(en, 'en'); norm = lambda x: x/np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9)
if he != '-': E = E+.5*vecs(he, 'he')
isA = np.array([t['kind'] == 'atom' for t in T]); L = norm(E[~isA]); A = norm(E[isA]); TL = [t for t in T if t['kind'] != 'atom']; TA = [t for t in T if t['kind'] == 'atom']; ix = {t['id']: i for i, t in enumerate(TA)}
mL, mA = L.mean(0), A.mean(0); L0, A0 = L-mL, A-mA; kinds = {}
for i, t in enumerate(TL): kinds.setdefault(t['kind'], []).append(i)
pairs = [(i, ix[a]) for i, t in enumerate(TL) for a in t['need'] if a in ix]
def pca(X, p):
    U, S, V = np.linalg.svd(X, full_matrices=False); return V[:D].T/(S[:D]**p)
def lda(X, groups, shrink, train=None):
    # within: how lines of one kind scatter around their middle; between: the rest
    W = np.zeros((X.shape[1],)*2); n = 0
    for g in groups:
        if len(g) < 3: continue
        Y = X[g]-X[g].mean(0); W += Y.T@Y; n += len(g)
    W /= n; W = (1-shrink)*W+shrink*np.trace(W)/len(W)*np.eye(len(W)); w, V = np.linalg.eigh(W); H = V/np.sqrt(w); C = np.cov((X@H).T); c, Q = np.linalg.eigh(C); return H@Q[:, ::-1][:, :D]
def score(P, say, only=None):
    l, a = norm(L0@P), norm(A0@P); S = l@l.T; np.fill_diagonal(S, -9); g = [i for k, v in kinds.items() if len(v) >= 4 and k != 'talk' for i in (v if only is None else [j for j in v if j in only])]; kd = np.array([t['kind'] for t in TL]); r1 = np.mean([kd[S[i].argmax()] == kd[i] for i in g]); r5 = np.mean([kd[i] in kd[np.argpartition(-S[i], 5)[:5]] for i in g])
    Q = a@l.T; au = []
    for ai in {p[1] for p in pairs}:
        pos = [i for i, b in pairs if b == ai and (only is None or i in only)]
        if len(pos) < 2: continue
        r = Q[ai].argsort().argsort(); au.append((r[pos].mean()-(len(pos)-1)/2)/(len(TL)-len(pos)))
    hit = np.mean([(Q[:, i] > Q[b, i]).sum() < 10 for i, b in pairs if only is None or i in only]); print(f'{say:34s} same kind first {r1:.3f} in five {r5:.3f} | fact finds its lines {np.mean(au):.3f} | right fact in ten {hit:.3f}', flush=True); return P
if TEST:
    print(len(TL), 'lines', len(TA), 'facts', len(pairs), 'pairs'); full = np.eye(1024); score(full, 'all 1024'); 
    for p in (0, .5, 1): score(pca(np.vstack([L0, A0]), p), f'pca, power {p}')
    rng = np.random.default_rng(1); names = sorted(kinds); rng.shuffle(names); half = set(names[::2]); held = {i for k in kinds if k not in half for i in kinds[k]}
    for s in (.02, .1, .3, .6): score(lda(L0, [v for k, v in kinds.items() if k in half and k != 'talk'], s), f'lda on half the kinds, shrink {s}', held)
    score(pca(np.vstack([L0, A0]), .5), 'pca .5, the other half', held); sys.exit()
P = lda(L0, [v for k, v in kinds.items() if k != 'talk'], .3); score(P, 'chosen'); l, a = norm(L0@P), norm(A0@P); q = lambda x: np.clip(np.round(x*127), -127, 127).astype(np.int8)
odd = np.full(len(TL), 128, np.uint8)
for v in kinds.values():
    if len(v) >= 4: c = l[v].mean(0); o = (l[v]@(c/np.linalg.norm(c))).argsort().argsort(); odd[v] = np.round(255*(1-o/(len(v)-1)))
W = np.array([t['w'] for t in TA]); rng = np.random.default_rng(3); Z = []
for _ in range(400): u = np.zeros(D); [u.__iadd__(W[i]*a[i]*rng.random()) for i in rng.choice(np.flatnonzero(W > 0), 14)]; Z.append(l@(u/np.linalg.norm(u)))
sd = float(np.std(np.concatenate(Z))); H = json.dumps({'dims': D, 'scale': 1/sd/127, 'ids': ' '.join(t['id'] for t in TL), 'facts': [t['id'] for t in TA], 'w': W.tolist()}, separators=(',', ':')).encode(); H += b' '*(-len(H) % 8)
raw = b'BRN1'+struct.pack('>I', len(H))+H+q(l).tobytes()+q(a).tobytes()+odd.tobytes(); json.dump({ 'format':'brain-lines-1', 'b64':base64.b64encode(raw).decode() }, open(out, 'w'), separators=(',', ':')); print(len(TL), 'lines,', len(TA), 'facts,', len(raw), 'bytes, one step of chance', round(sd, 3))
