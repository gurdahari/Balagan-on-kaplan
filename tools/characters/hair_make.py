"""Hair that no figure of the source has: long waves, curls, knots, the way it is worn here. python hair_make.py <game/assets/chars> [preview folder]
Writes hair.pack.json (strips that hang from the scalp, three levels of detail each, bones like the figures) and hair_0.webp (locks drawn strand by strand; alpha = where hair is).
A strip starts on the scalp, follows it down away from the parting and then falls; it keeps a distance from head, neck and shoulders and leaves the face free."""
import sys, os, numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import pack, rig as K
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'; W, H = 1024, 512
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); nrm = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
# ------------------------------------------------------------------ the picture: columns of 128 x 512 (0-3 waves, 4-5 curls), 6 and 7 below: wound hair of a knot, short curls
SS = 3
def locks(w, h, n, lam, R, fine, seed, spread=1., taper=.86, thick=1.1, dens=9, swirl=0.):
    """n locks from top to bottom; each is a flat band of fine hairs that swings by R pixels every lam pixels, its turned away side is darker"""
    r = np.random.default_rng(seed); im = Image.new('LA', (w * SS, h * SS), (0, 0)); L = []
    for i in range(n):
        x0 = w * (.5 + (((i + .5) / n) - .5) * .86 * spread) + r.normal(0, w * .02); ph = r.uniform(0, 6.283) if swirl else r.normal(0, .55); la = lam * r.uniform(.86, 1.16); Ri = R * r.uniform(.75, 1.2); end = h * (taper + (1 - taper) * r.uniform(-1.1, 1)); end = min(end, h - 3); br = r.uniform(.72, 1.12); drift = r.normal(0, w * .05); ww = w / n * r.uniform(.75, 1.25) * .62
        for j in range(dens):
            u = (j + .5) / dens * 2 - 1; L.append((r.uniform(0, 1) + (.35 if abs(u) < .5 else 0), x0, ph + r.normal(0, .10) + u * (.5 if swirl else .16), la, Ri, end * r.uniform(.93, 1.), br * r.uniform(.70, 1.22) * (1 - .22 * abs(u)), drift, ww * u, r.uniform(-.03, .03)))
    d = ImageDraw.Draw(im); L.sort(key=lambda e: e[0])
    for _, x0, ph, la, Ri, end, br, drift, off, tw in L:
        y = np.arange(0, end, 3.); t = y / h; g = np.minimum(1, y / (la * .6)); a = 6.283 * y / la + ph; k = 1 - .55 * step(y, end * .72, end); x = x0 + off * k * (1 - .15 * np.cos(a)) + g * Ri * np.sin(a) + drift * t * t + tw * y; z = np.cos(a)
        for i in range(len(y) - 1):
            s = br * (1. + (.42 if swirl else .20) * z[i]) * (.60 + .40 * min(1, t[i] * 4)); d.line([(x[i] * SS, y[i] * SS), (x[i + 1] * SS, y[i + 1] * SS)], fill=(int(np.clip(s * 128, 8, 255)), 255), width=max(1, int(thick * SS * (1 - .45 * step(y[i], end * .8, end)))))
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
def knot(w, h, seed):
    """wound hair without holes"""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w] / float(h); a = np.zeros((h, w), np.float32)
    for k in range(5): a += np.sin((x * (7 + 9 * k) + np.sin(y * 6.283 * 2 + k) * .16 + y * 1.6) * 6.283 * 2.2 + r.uniform(0, 6)) / (1 + k * .55)
    b = np.abs(np.sin((x * 1.5 + y * 1. + .1 * np.sin(y * 12.)) * 3.1416 * 2)); v = np.clip(118 + 26 * a, 20, 235) * (.42 + .58 * b ** .5); return np.stack([v, np.full_like(v, 255)], -1)
def picture():
    A = np.zeros((H, W, 2), np.float32); c = 128
    for i, q in enumerate([dict(n=9, lam=118, R=5.5, fine=1, seed=3, dens=13), dict(n=7, lam=96, R=7.5, fine=1, seed=8, dens=14), dict(n=8, lam=150, R=5, fine=1, seed=14, taper=.78, dens=13), dict(n=5, lam=104, R=9, fine=1, seed=21, spread=.75, taper=.70, dens=11), dict(n=6, lam=46, R=9.5, fine=1, seed=33, swirl=1, dens=10, taper=.80, thick=1.25), dict(n=5, lam=54, R=11.5, fine=1, seed=41, swirl=1, dens=11, taper=.74, thick=1.25)]): A[:, i * c:(i + 1) * c] = locks(c, H, **q)
    A[:256, 768:1024] = knot(256, 256, 5); A[256:, 768:896] = locks(c, 256, n=6, lam=42, R=9.5, fine=1, seed=52, swirl=1, dens=10, taper=.72, thick=1.3); A[256:, 896:1024] = locks(c, 256, n=5, lam=60, R=9, fine=1, seed=61, dens=12, taper=.72)
    v, a = A[..., 0], A[..., 1]; m = a > 100; q = Image.fromarray(v.astype(np.uint8)); far = v.copy(); w = m.astype(np.float32)
    for s in (2, 6, 18): b = lambda z: cv2.GaussianBlur(z.astype(np.float32), (0, 0), s); f = b(v * m) / np.maximum(b(w), 1e-3); far = np.where(m | (b(w) < .02), far, f); 
    v = np.where(m, v, far); rgb = np.clip(np.stack([v * 1.0, v * .93, v * .86], -1), 0, 255); im = Image.fromarray(np.concatenate([rgb, a[..., None]], -1).astype(np.uint8), 'RGBA'); im.save(f'{OUT}/hair_0.webp', quality=82, method=6, exact=True, alpha_quality=70); return im
TILE = {'w0': (0, 0, 128, 512), 'w1': (128, 0, 128, 512), 'w2': (256, 0, 128, 512), 'w3': (384, 0, 128, 512), 'c0': (512, 0, 128, 512), 'c1': (640, 0, 128, 512), 'knot': (768, 0, 256, 256), 's0': (768, 256, 128, 256), 's1': (896, 256, 128, 256)}
# ------------------------------------------------------------------ the head under it
class Head:
    def __init__(s, sex):
        s.sex = sex; m, b = pack.read_pack(f"{OUT}/av_{'female_adult_17' if sex == 'f' else 'male_adult_16'}.pack.json"); p = b['p0'].reshape(-1, 3) / 1000.; ix = b['ix0'].reshape(-1, 3).astype(int); pt = b['pt0']; s.fem = sex == 'f'; s.hy, s.hz = (1.522, -.046) if s.fem else (1.587, .022); s.C = np.array([0, s.hy + .10, s.hz]); s.E = np.array([.088, .120, .110]) if s.fem else np.array([.086, .116, .106])
        T = p[ix]; k = pt[ix[:, 0]]; r = np.random.default_rng(2); ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); keep = np.isin(k, [0, 1, 7]) & (T[:, :, 1].min(1) > s.hy - .62); i = r.choice(len(T), 60000, p=ar * keep / (ar * keep).sum()); w = r.dirichlet([1, 1, 1], len(i)); s.P = np.einsum('ij,ijk->ik', w, T[i]); n = nrm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); s.N = n[i]; s.k = k[i]; s.t = cKDTree(s.P); s.rig = m
        c = nrm((s.P - s.C)); flip = (s.N * c).sum(1) < 0; s.N[flip & (s.k == 7)] *= -1
        q = (s.P - s.C) / s.E; q = nrm(q); az = np.arctan2(q[:, 0], q[:, 2]); a = np.abs(az); line = np.interp(a, [0, .45, .85, 1.25, 1.55, 1.9, 2.4, 3.15], [.66, .62, .50, .22, .16, -.18, -.52, -.60]); s.sc = np.flatnonzero((s.k == 7) & (q[:, 1] > line)); s.q = q; s.line = line
    def near(s, p, k=12): d, i = s.t.query(p, k); w = 1 / (d + .004); n = nrm((s.N[i] * w[..., None]).sum(-2)); q = (s.P[i] * w[..., None]).sum(-2) / w.sum(-1, keepdims=True); return q, n
    def roots(s, n, seed, keep=None):
        """points of the scalp that lie far apart, the crown first"""
        r = np.random.default_rng(seed); L = s.sc if keep is None else s.sc[keep(s.q[s.sc], s.P[s.sc])]; c = r.permutation(L)[:6000]; P = s.P[c]; o = [int(np.argmax(P[:, 1] - np.abs(P[:, 0])))]; d = np.linalg.norm(P - P[o[0]], axis=1)
        while len(o) < n: j = int(np.argmax(d)); o.append(j); d = np.minimum(d, np.linalg.norm(P - P[j], axis=1))
        return P[o], s.N[c][o], s.q[c][o]
def strands(h, S, seed=1):
    """middle lines of the strips: [strip, point, 3], outward normals, and how far along"""
    r = np.random.default_rng(seed); P, N, q = h.roots(S['n'], seed, S.get('keep')); n = len(P); M = S['steps']; Ls = S['len'] * r.uniform(1 - S.get('var', .14), 1 + S.get('var', .14), n); front = step(q[:, 2], .25, .85); back = step(-q[:, 2], .1, .8); Ls *= 1 - S.get('fr', .12) * front
    side = np.where(np.abs(P[:, 0] - S.get('part', .0)) < .004, r.choice([-1, 1], n), np.sign(P[:, 0] - S.get('part', .0))); out = nrm(P - h.C); d = nrm(np.stack([side * (1.0 - .75 * back), .30 + 0 * side - .9 * back, -.25 - .55 * front - .2 * back], -1) + r.normal(0, S.get('mess', .10), (n, 3))); layer = r.uniform(0, 1, n); p = P + N * (.003 + .006 * layer[:, None]); X = [p.copy()]; NN = [out.copy()]; ds = Ls / M; v = d
    for i in range(M):
        t = (i + 1) / M; g = np.array([0, -1., 0]); a = S.get('stiff', .55) * (1 - t) ** 1.2; v = nrm(v * a + g * (1 - a) * 1.0 + r.normal(0, S.get('mess', .10) * .35, (n, 3))); cn, nn = h.near(p); v = nrm(v - nn * np.minimum(0, (v * nn).sum(1, keepdims=True))); p = p + v * ds[:, None]
        cn, nn = h.near(p); low = step(h.hy - .02 - p[:, 1], 0, .12); off = (S['vol'] * (.30 + .70 * layer) * step(np.full(n, t), 0, .35) * (1 - .55 * low * (1 - S.get('wide', 0))) + .004); dist = ((p - cn) * nn).sum(1); p = p + nn * np.maximum(0, off - dist)[:, None]
        face = step(p[:, 2] - h.hz, .045, .075) * step(h.hy + .165 - p[:, 1], 0, .03) * step(p[:, 1], h.hy - .16, h.hy - .10); lim = .070 + .010 * layer; ax = np.abs(p[:, 0]); push = np.maximum(0, lim - ax) * face; p[:, 0] += np.where(p[:, 0] >= 0, 1, -1) * push; p[:, 2] -= push * .5
        X.append(p.copy()); o = p - np.array([0, 0, h.hz - .01]); o[:, 1] = 0; NN.append(nrm(nn * .6 + nrm(o) * .6))
    X = np.stack(X, 1); NN = nrm(np.stack(NN, 1))
    if S.get('curl'): t = np.linspace(0, 1, M + 1); ph = r.uniform(0, 6.283, n); T = nrm(np.gradient(X, axis=1)); B = nrm(np.cross(T, NN)); a = 6.283 * (Ls[:, None] * t[None]) / S['wave'] + ph[:, None]; X = X + (B * np.sin(a)[..., None] + NN * (.5 + .5 * np.cos(a))[..., None]) * (S['curl'] * step(t, .0, .25))[None, :, None]
    return X, NN, layer, Ls
def strips(h, S, X, NN, layer, take, wide, segs, seed=5):
    r = np.random.default_rng(seed); V, N, U, I = [], [], [], []; M = X.shape[1] - 1; js = np.round(np.linspace(0, M, segs + 1)).astype(int)
    for c in take:
        x, n = X[c][js], NN[c][js]; t = nrm(np.gradient(x, axis=0)); b = nrm(np.cross(t, n)); tl = S['tiles'][r.integers(len(S['tiles']))]; u0, v0, w, hh = TILE[tl]; fl = r.random() < .5; o = len(V); wd = S['w'] * wide * r.uniform(.85, 1.15)
        for i, j in enumerate(js):
            s = j / M; k = (.55 + .45 * step(s, 0, .22)) * (1 - S.get('thin', .25) * step(s, .7, 1)); nn = nrm(n[i] * .82 + np.array([0, .30, 0])); a = (u0 + 3) / W, (u0 + w - 3) / W; v_ = (v0 + 2 + (hh - 4) * s) / H
            for e, uu in ((-1, a[1 if fl else 0]), (1, a[0 if fl else 1])): V.append(x[i] + b[i] * wd / 2 * k * e - n[i] * .004 * 0); N.append(nrm(nn + b[i] * e * .35)); U.append((uu, v_))
        for i in range(segs): a = o + i * 2; I += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    return V, N, U, I
def ball(h, at, rad, seed, nu=11, nv=7, bump=.16):
    """a wound knot"""
    V, N, U, I = [], [], [], []; r = np.random.default_rng(seed); f = r.uniform(0, 6.28, 4); u0, v0, w, hh = TILE['knot']
    for j in range(nv + 1):
        for i in range(nu + 1):
            a, b = i / nu * 2 * np.pi, j / nv * np.pi; d = np.array([np.cos(a) * np.sin(b), np.cos(b), np.sin(a) * np.sin(b)]); k = 1 + bump * (np.sin(a * 2 + f[0] + b * 3) * .5 + np.sin(a * 3 - b * 4 + f[1]) * .4) * np.sin(b); V.append(np.array(at) + d * np.array(rad) * k); N.append(d); U.append(((u0 + 3 + (w - 6) * i / nu) / W, (v0 + 3 + (hh - 6) * j / nv) / H))
    for j in range(nv):
        for i in range(nu): a = j * (nu + 1) + i; b = a + nu + 1; I += [(a, a + 1, b + 1), (a, b + 1, b)]
    return V, N, U, I
def weights(h, V):
    BI = K.BI; y = V[:, 1]; k = np.clip((h.hy - .03 - y) / .20, 0, 1); k = k * k * (3 - 2 * k) * .72; j = np.zeros((len(y), 4), np.uint8); w = np.zeros((len(y), 4), np.float32); j[:, 0] = BI['head']; j[:, 1] = BI['spine2']; w[:, 0] = 1 - k; w[:, 1] = k; q = np.round(w * 255).astype(np.uint8); q[:, 0] = 255 - q[:, 1]; return j, q
WAVY, CURLY = ['w0', 'w1', 'w2', 'w3'], ['c0', 'c1']
# n strips, steps, len metres, w width, vol distance from the head; lods: (every how many strips, how much wider, segments)
STYLE = {
    'f_waves': dict(sex='f', n=96, steps=16, len=.40, w=.050, vol=.026, tiles=WAVY, part=.012, curl=.007, wave=.115, stiff=.62, lods=((1, 1, 8), (2, 1.5, 5), (5, 2.5, 3))),
    'f_long': dict(sex='f', n=92, steps=16, len=.54, w=.050, vol=.018, tiles=['w0', 'w2', 'w2'], part=-.010, curl=.004, wave=.16, stiff=.6, lods=((1, 1, 8), (2, 1.5, 5), (5, 2.5, 3))),
    'f_curls': dict(sex='f', n=112, steps=14, len=.29, w=.052, vol=.052, tiles=CURLY, part=.008, curl=.010, wave=.075, stiff=.86, wide=.8, mess=.22, thin=.1, lods=((1, 1, 7), (2, 1.5, 4), (5, 2.4, 3))),
    'f_bob': dict(sex='f', n=84, steps=12, len=.235, w=.050, vol=.028, tiles=['w1', 'w3', 'w0'], part=.016, curl=.006, wave=.10, stiff=.66, lods=((1, 1, 6), (2, 1.5, 4), (5, 2.4, 2))),
    'f_bun': dict(sex='f', n=16, steps=8, len=.13, w=.026, vol=.010, tiles=['w3'], stiff=.2, mess=.3, keep=lambda q, p: (np.abs(q[:, 0]) > .55) & (q[:, 1] < .45), ball=(((0, .222, -.060), (.052, .043, .050)),), lods=((1, 1, 4), (2, 1.4, 3), (99, 2, 2))),
    'f_low': dict(sex='f', n=16, steps=8, len=.12, w=.026, vol=.010, tiles=['w3'], stiff=.2, mess=.3, keep=lambda q, p: (np.abs(q[:, 0]) > .55) & (q[:, 1] < .45), ball=(((0, .055, -.150), (.050, .046, .040)),), lods=((1, 1, 4), (2, 1.4, 3), (99, 2, 2))),
    'm_curls': dict(sex='m', n=74, steps=6, len=.085, w=.044, vol=.034, tiles=['s0', 's0', 's1'], part=.0, curl=.006, wave=.05, stiff=1.05, wide=1, mess=.45, keep=lambda q, p: q[:, 1] > .34, lods=((1, 1, 3), (2, 1.5, 2), (4, 2.2, 2))),
    'm_locks': dict(sex='m', n=92, steps=12, len=.22, w=.048, vol=.036, tiles=CURLY + ['w1'], part=.014, curl=.008, wave=.08, stiff=.8, wide=.6, mess=.2, lods=((1, 1, 6), (2, 1.5, 4), (5, 2.4, 2))),
    'm_knot': dict(sex='m', n=8, steps=6, len=.09, w=.022, vol=.008, tiles=['w3'], stiff=.3, mess=.4, keep=lambda q, p: (np.abs(q[:, 0]) > .6) & (q[:, 1] < .4), ball=(((0, .205, -.062), (.036, .032, .036)),), lods=((1, 1, 3), (3, 1.3, 2), (99, 2, 2))),
    'm_side': dict(sex='m', n=2, steps=8, len=.15, w=.020, vol=.004, tiles=['c0'], stiff=0, mess=.02, curl=.004, wave=.05, keep=lambda q, p: (np.abs(q[:, 0]) > .93) & (q[:, 1] < .22) & (q[:, 2] > .02), lods=((1, 1, 6), (1, 1, 3), (99, 1, 1))),
}
def make(name, S, heads):
    h = heads[S['sex']]; seed = 11 + sum(map(ord, name)); X, NN, layer, Ls = strands(h, S, seed); o = {}
    if name == 'm_side': X[1] = X[0] * [-1, 1, 1]; NN[1] = NN[0] * [-1, 1, 1]
    order = np.arange(len(X))
    for l, (ev, wide, segs) in enumerate(S['lods']):
        take = order[::ev] if ev < 99 else order[:0]; V, N, U, I = strips(h, S, X, NN, layer, take, wide, segs)
        for at, rad in S.get('ball', ()): v, n, u, i = ball(h, np.array([0, h.hy, h.hz]) + at, rad, seed, *((13, 8), (9, 6), (6, 4))[l]); I += [tuple(a + len(V) for a in t) for t in i]; V += v; N += n; U += u
        V, N, U = np.array(V, float).reshape(-1, 3), np.array(N, float).reshape(-1, 3), np.array(U, float).reshape(-1, 2); j, w = weights(h, V); o[f'p{l}'] = np.round(V * 1000).astype(np.int16).ravel(); o[f'n{l}'] = np.round(nrm(N) * 127).astype(np.int8).ravel(); o[f'uv{l}'] = np.round(np.clip(U, 0, 1) * 65535).astype(np.uint16).ravel(); o[f'ji{l}'] = j.ravel(); o[f'jw{l}'] = w.ravel(); o[f'pt{l}'] = np.full(len(V), 4, np.uint8); o[f'ix{l}'] = np.array(I, np.uint16).ravel()
    return o
def main():
    im = picture(); heads = {s: Head(s) for s in 'fm'}; buf, meta = {}, {'styles': {}}
    for n, S in STYLE.items():
        o = make(n, S, heads); meta['styles'][n] = dict(sex=S['sex'], tris=[len(o[f'ix{l}']) // 3 for l in range(3)])
        for k, v in o.items(): buf[f'{n}.{k}'] = v
        print(n.ljust(9), meta['styles'][n]['tris'])
    a = np.asarray(im).astype(np.float32); m = a[..., 3] > 128; lin = np.where(a[..., :3] / 255 <= .04045, a[..., :3] / 255 / 12.92, ((a[..., :3] / 255 + .055) / 1.055) ** 2.4); meta['lum'] = round(float((lin[m] @ [.2126, .7152, .0722]).mean()), 4); print('lum', meta['lum']); return buf, meta
if __name__ == '__main__':
    buf, meta = main(); pack.write_pack(f'{OUT}/hair.pack.json', meta, buf); print(os.path.getsize(f'{OUT}/hair.pack.json') // 1024, 'KB', os.path.getsize(f'{OUT}/hair_0.webp') // 1024, 'KB')
