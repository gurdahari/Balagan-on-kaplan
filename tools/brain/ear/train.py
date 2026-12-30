# The ear learns: python -I train.py <folder of samples.mjs> <out.json or -> [n=16384] [d=96] [epochs=6]
# A table (letters in groups -> d numbers), then three straight lines out of the middle of the numbers: question, subject, tone; the first 64 numbers are pulled to where the big sentence model puts the same thought.
import sys, json, base64, time
import numpy as np, scipy.sparse as sp
D, out = sys.argv[1:3]; o = dict(a.split('=') for a in sys.argv[3:]); n, d, EP = int(o.get('n', 16384)), int(o.get('d', 96)), int(o.get('epochs', 6)); dev_only = o.get('show', 'dev'); rng = np.random.default_rng(5)
rd = lambda f, t: np.fromfile(f'{D}/{f}', t); M = json.load(open(f'{D}/meta.json')); nw, na = len(M['what']), len(M['about'])
def mat(f, off): f = (rd(f, np.uint32) % n).astype(np.int32); off = rd(off, np.int32); return sp.csr_matrix((np.ones(len(f), np.float32), f, off), shape=(len(off)-1, n))
X = mat('feat.u32', 'off.i32'); what = rd('what.i16', np.int16).astype(int); tone = rd('tone.f32', np.float32); vec = rd('vec.i32', np.int32); A = rd('about.u8', np.uint8).reshape(-1, na).astype(np.float32)
unit = lambda x: x/np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-6); Lv = unit(rd('lines.i8', np.int8).reshape(-1, 64).astype(np.float32)); Fv = unit(rd('facts.i8', np.int8).reshape(-1, 64).astype(np.float32)); has = M['facts']
XT, tw, dev = mat('tfeat.u32', 'toff.i32'), rd('twhat.i16', np.int16).astype(int), rd('tdev.u8', np.uint8) == 1
isq = what >= 0; V = np.zeros((X.shape[0], 64), np.float32); V[~isq] = Lv[vec[~isq]]
if has: V[isq] = Fv[what[isq]]*.5+A[isq]@Fv[nw:]; V = unit(V)
m = nw+na+1; W = (rng.normal(0, .05, (n, d))).astype(np.float32); H = rng.normal(0, .1, (m, d)).astype(np.float32); b = np.zeros(m, np.float32); P = [W, H, b]; S1 = [np.zeros_like(p) for p in P]; S2 = [np.zeros_like(p) for p in P]; step = 0; B = 512
def fwd(Xb, W): c = np.maximum(np.diff(Xb.indptr), 1); s = (1/np.sqrt(c)).astype(np.float32); return (Xb@W)*s[:, None], s
def ev(W, H, b, idx): e, _ = fwd(XT, W); o = e@H.T+b; p = o[:, :nw].argmax(1); return p, (p == tw)[idx].mean()
t0 = time.time(); N = X.shape[0]; total = EP*(N//B)
for ep in range(EP):
    order = rng.permutation(N); loss = 0
    for i in range(0, N-B+1, B):
        q = np.sort(order[i:i+B]); Xb = X[q]; keep = rng.random(Xb.nnz) > .22; Xb = sp.csr_matrix((keep.astype(np.float32), Xb.indices, Xb.indptr), shape=Xb.shape); e, s = fwd(Xb, W); o_ = e@H.T+b; G = np.zeros_like(o_); w = what[q]; y = w >= 0; z = o_[:, :nw]; p = np.exp(z-z.max(1, keepdims=True)); p /= p.sum(1, keepdims=True); T = np.full_like(p, .06/nw); T[np.arange(B)[y], w[y]] += .94; G[:, :nw] = (p-T)*y[:, None]; loss -= np.log(p[np.arange(B)[y], w[y]]+1e-9).mean()
        a = 1/(1+np.exp(-o_[:, nw:nw+na])); G[:, nw:nw+na] = (a-A[q])*np.where(A[q] > 0, 1.2, .5)*np.where(y, 1, .5)[:, None]; tn = np.tanh(o_[:, -1]); ok = tone[q] < 2; G[:, -1] = (tn-tone[q])*(1-tn*tn)*ok*.6
        ge = G@H; v = e[:, :64]; l = np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6); u = v/l; c = (u*V[q]).sum(1, keepdims=True); wv = np.where(y, .5 if has else 0, 1.6)[:, None]; ge[:, :64] -= wv*(V[q]-c*u)/l; gs = [np.asarray(Xb.T@(ge*s[:, None]))/B+1e-6*W, G.T@e/B+1e-5*H, G.mean(0)]
        step += 1; lr = .012*min(1, step/200)*(.5+.5*np.cos(np.pi*step/total))+1e-4
        for k, g in enumerate(gs): S1[k] += .1*(g-S1[k]); S2[k] += .004*(g*g-S2[k]); P[k] -= lr*(S1[k]/(1-.9**step))/(np.sqrt(S2[k]/(1-.996**step))+1e-7)
    print(f'{ep+1}: loss {loss/(N//B):.3f}, dev {ev(W, H, b, dev)[1]:.3f}, {time.time()-t0:.0f} s', flush=True)
# 8 bits; the widest thousandth is cut off
sw = np.quantile(np.abs(W), .9995)/127; Wq = np.clip(np.round(W/sw), -127, 127).astype(np.int8); hs = [np.abs(H[:nw]).max()/127, np.abs(H[nw:]).max()/127]; Hq = H.copy(); Hq[:nw] /= hs[0]; Hq[nw:] /= hs[1]; Hq = np.clip(np.round(Hq), -127, 127).astype(np.int8); back = Hq.astype(np.float32); back[:nw] *= hs[0]; back[nw:] *= hs[1]
p, r = ev(Wq*np.float32(sw), back, b, dev); print(f'in 8 bits: dev {r:.3f}' + (f', the other half {(p == tw)[~dev].mean():.3f}, all {(p == tw).mean():.3f}' if dev_only == 'all' else ''))
bad = [(M['test'][i], M['what'][tw[i]], M['what'][p[i]]) for i in range(len(tw)) if p[i] != tw[i] and (dev[i] or dev_only == 'all')]; print('; '.join(f'{s} [{a}>{c}]' for s, a, c in bad))
if out != '-':
    raw = Wq.tobytes()+Hq.tobytes(); J = { 'format':'brain-ear-1', 'n':n, 'd':d, 'what':M['what'], 'about':M['about'], 'places':M['places'], 'sw':float(sw), 'sh':[float(x) for x in hs], 'bias':[round(float(x), 4) for x in b], 'b64':base64.b64encode(raw).decode() }; json.dump(J, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); print(len(raw), 'bytes, as a file', len(open(out, 'rb').read()))
