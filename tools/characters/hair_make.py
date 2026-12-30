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
def locks(w, h, n, lam, R, fine, seed, spread=1., taper=.86, thick=1.1, dens=9, swirl=0., under=0., tip=.55, tb=.72):
    """n locks from top to bottom; each is a flat band of fine hairs that swings by R pixels every lam pixels, its turned away side is darker"""
    r = np.random.default_rng(seed); im = Image.new('LA', (w * SS, h * SS), (0, 0)); L = []
    for i in range(n):
        x0 = w * (.5 + (((i + .5) / n) - .5) * .86 * spread) + r.normal(0, w * .02); ph = r.uniform(0, 6.283) if swirl else r.normal(0, .55); la = lam * r.uniform(.86, 1.16); Ri = R * r.uniform(.75, 1.2); end = h * (taper + (1 - taper) * r.uniform(-1.1, 1)); end = min(end, h - 3); br = r.uniform(.72, 1.12); drift = r.normal(0, w * .05); ww = w / n * r.uniform(.75, 1.25) * .62
        for j in range(dens):
            u = (j + .5) / dens * 2 - 1; L.append((r.uniform(0, 1) + (.35 if abs(u) < .5 else 0), x0, ph + r.normal(0, .10) + u * (.5 if swirl else .16), la, Ri, end * r.uniform(.93, 1.), br * r.uniform(.70, 1.22) * (1 - .22 * abs(u)), drift, ww * u, r.uniform(-.03, .03)))
    d = ImageDraw.Draw(im); L.sort(key=lambda e: e[0])
    for i in range(int(under * 90)):  # darker hairs behind the locks: no holes near the head
        x0 = w * (.5 + r.uniform(-.47, .47) * spread); ph = r.uniform(0, 6.283); la = lam * r.uniform(.8, 1.3); end = h * taper * r.uniform(.45, .92); y = np.arange(0, end, 3.); k = 1 - .35 * step(y, end * .5, end); x = w / 2 + (x0 - w / 2) * k + R * .55 * np.sin(6.283 * y / la + ph) * np.minimum(1, y / 30); b = int(np.clip(r.uniform(.36, .62) * 128, 8, 255)); d.line([(a * SS, c * SS) for a, c in zip(x, y)], fill=(b, 255), width=int(2.2 * SS))
    for _, x0, ph, la, Ri, end, br, drift, off, tw in L:
        y = np.arange(0, end, 3.); t = y / h; g = np.minimum(1, y / (la * .6)); a = 6.283 * y / la + ph; k = 1 - tip * step(y, end * tb, end); x = x0 + off * k * (1 - .15 * np.cos(a)) + g * Ri * np.sin(a) + drift * t * t + tw * y; z = np.cos(a)
        for i in range(len(y) - 1):
            s = br * (1. + (.42 if swirl else .20) * z[i]) * (.60 + .40 * min(1, t[i] * 4)); d.line([(x[i] * SS, y[i] * SS), (x[i + 1] * SS, y[i + 1] * SS)], fill=(int(np.clip(s * 128, 8, 255)), 255), width=max(1, int(thick * SS * (1 - .45 * step(y[i], end * .8, end)))))
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
def knot(w, h, seed):
    """wound hair without holes"""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w] / float(h); a = np.zeros((h, w), np.float32)
    for k in range(5): a += np.sin((x * (7 + 9 * k) + np.sin(y * 6.283 * 2 + k) * .16 + y * 1.6) * 6.283 * 2.2 + r.uniform(0, 6)) / (1 + k * .55)
    b = np.abs(np.sin((x * 1.5 + y * 1. + .1 * np.sin(y * 12.)) * 3.1416 * 2)); v = np.clip(118 + 26 * a, 20, 235) * (.42 + .58 * b ** .5); return np.stack([v, np.full_like(v, 255)], -1)
def rings(w, h, seed, n, base):
    """short curls seen from outside: many C and S shaped locks one over the other; base: closed ground behind them"""
    r = np.random.default_rng(seed); im = Image.new('LA', (w * SS, h * SS), (40, 0)); d = ImageDraw.Draw(im)
    if base: d.polygon([(0, 0), (w * SS, 0)] + [(i / 16 * w * SS, h * SS * (.80 + .05 * np.sin(i * 2.4) + .04 * np.sin(i * 5.1 + 1))) for i in range(16, -1, -1)], fill=(40, 255))  # closed ground, open towards the hairline
    for i in range(n):
        x, y = r.uniform(0, w), r.uniform(-6, h + 6); R = r.uniform(8, 15)
        if r.uniform(0, 1) < step(y / h, .72, 1.0) * .8: continue
        a0 = r.uniform(0, 6.283); sw = r.choice([-1, 1]); ln = r.uniform(2.6, 5.4); br = r.uniform(.62, 1.05) * (.62 + .38 * i / n)
        for j in range(9):
            u = (j + .5) / 9 * 2 - 1; t = np.linspace(0, 1, 15); a = a0 + sw * ln * t; q = (R + u * 3.4) * (1 - .42 * t); px, py = x + np.cos(a) * q, y + np.sin(a) * q + 7 * t
            for k in range(14):
                b = br * (1 - .40 * abs(u)) * (.72 + .42 * np.sin(3.14 * t[k]) * max(.25, -np.sin(a[k]) * .6 + .6))
                for o in (-w, 0, w): d.line([((px[k] + o) * SS, py[k] * SS), ((px[k + 1] + o) * SS, py[k + 1] * SS)], fill=(int(np.clip(b * 150, 8, 255)), 255), width=int(1.2 * SS))
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
def picture():
    A = np.zeros((H, W, 2), np.float32); c = 128
    for i, q in enumerate([dict(n=9, lam=118, R=5.5, fine=1, seed=3, dens=15, thick=1.5, under=1.1, tip=.94, tb=.5), dict(n=7, lam=96, R=7.5, fine=1, seed=8, dens=17, thick=1.5, under=1.1, tip=.94, tb=.5), dict(n=8, lam=150, R=5, fine=1, seed=14, taper=.80, dens=15, thick=1.5, under=1.1, tip=.94, tb=.5), dict(n=5, lam=104, R=9, fine=1, seed=21, spread=.75, taper=.70, dens=11), dict(n=9, lam=44, R=9, fine=1, seed=33, swirl=1, dens=13, taper=.84, thick=1.7, under=.75), dict(n=8, lam=52, R=11, fine=1, seed=41, swirl=1, dens=14, taper=.80, thick=1.7, under=.6)]): A[:, i * c:(i + 1) * c] = locks(c, H, **q)
    A[:256, 768:896] = knot(128, 256, 5); q = locks(c, 256, n=8, lam=230, R=3, fine=1, seed=77, dens=16, spread=1.25, taper=1.4, thick=1.8, under=1.4); q[..., 0] = np.where(q[..., 1] > 100, q[..., 0], 46) * .74; q[..., 1] = 255; A[:256, 896:1024] = q; A[256:, 768:896] = rings(c, 256, 52, 210, True); A[256:, 896:1024] = rings(c, 256, 61, 105, False)
    v, a = A[..., 0], A[..., 1]; m = a > 100; q = Image.fromarray(v.astype(np.uint8)); far = v.copy(); w = m.astype(np.float32)
    for s in (2, 6, 18): b = lambda z: cv2.GaussianBlur(z.astype(np.float32), (0, 0), s); f = b(v * m) / np.maximum(b(w), 1e-3); far = np.where(m | (b(w) < .02), far, f); 
    v = np.where(m, v, far); rgb = np.clip(np.stack([v * 1.0, v * .93, v * .86], -1), 0, 255); im = Image.fromarray(np.concatenate([rgb, a[..., None]], -1).astype(np.uint8), 'RGBA'); im.save(f'{OUT}/hair_0.webp', quality=82, method=6, exact=True, alpha_quality=70); return im
TILE = {'w0': (0, 0, 128, 512), 'w1': (128, 0, 128, 512), 'w2': (256, 0, 128, 512), 'w3': (384, 0, 128, 512), 'c0': (512, 0, 128, 512), 'c1': (640, 0, 128, 512), 'knot': (768, 0, 128, 256), 'cap': (896, 0, 128, 256), 's0': (768, 256, 128, 256), 's1': (896, 256, 128, 256)}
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
    side = np.where(np.abs(P[:, 0] - S.get('part', .0)) < .004, r.choice([-1, 1], n), np.sign(P[:, 0] - S.get('part', .0))); out = nrm(P - h.C); d = nrm(np.stack([side * (1.0 - .75 * back), .10 + 0 * side - .9 * back, -.25 - .55 * front - .2 * back], -1) + r.normal(0, S.get('mess', .10), (n, 3))); layer = r.uniform(0, 1, n); fb = np.where(P[:, 2] - h.hz > .035, 1., -1.) * np.where(r.uniform(0, 1, n) < .18, -1, 1); rmax = S.get('rmax', .108); p = P + N * (.003 + .006 * layer[:, None]); X = [p.copy()]; NN = [out.copy()]; ds = Ls / M; v = d
    for i in range(M):
        t = (i + 1) / M; g = np.array([0, -1., 0]); a = S.get('stiff', .55) * (1 - t) ** 1.2; v = nrm(v * a + g * (1 - a) * 1.0 + r.normal(0, S.get('mess', .10) * .35, (n, 3))); cn, nn = h.near(p); v = nrm(v - nn * np.minimum(0, (v * nn).sum(1, keepdims=True))); p = p + v * ds[:, None]
        dn = step(h.hy + .01 - p[:, 1], 0, .06)[:, None]; v = nrm(v + np.array([0, 0, 1.]) * (fb * (.75 + 1.1 * step(np.abs(p[:, 0]), .055, .10)))[:, None] * dn * step(p[:, 1], h.hy - .24, h.hy - .10)[:, None]); cn, nn = h.near(p); low = step(h.hy - .02 - p[:, 1], 0, .12); ear = step(p[:, 1], h.hy + .03, h.hy + .14); off = (S['vol'] * (.30 + .70 * (layer * (1 - ear) + (.55 + .2 * (layer - .5)) * ear)) * step(np.full(n, t), 0, .35) * (1 - .55 * low * (1 - S.get('wide', 0))) + .004); dist = ((p - cn) * nn).sum(1); p = p + nn * np.maximum(0, off - dist)[:, None]
        face = step(p[:, 2] - h.hz, .045, .075) * step(h.hy + .165 - p[:, 1], 0, .03); lim = .066 + .010 * layer - .016 * step(h.hy - .06 - p[:, 1], 0, .12); ax = np.abs(p[:, 0]); push = np.maximum(0, lim - ax) * face; p[:, 0] += np.where(p[:, 0] >= 0, 1, -1) * push; p[:, 2] -= push * .5
        ax2 = p[:, [0, 2]] - np.array([0, h.hz - .01]); rr = np.linalg.norm(ax2 / np.array([1., 1.22]), axis=1); lim2 = rmax + .02 * layer * S.get('loose', .5) + step(p[:, 1], h.hy - .06, h.hy + .06) * .05; k = np.minimum(1, lim2 / np.maximum(rr, 1e-6)); p[:, [0, 2]] = np.array([0, h.hz - .01]) + ax2 * k[:, None]
        X.append(p.copy()); o = p - np.array([0, 0, h.hz - .01]); o[:, 1] = 0; NN.append(nrm(nn * .6 + nrm(o) * .6))
    X = np.stack(X, 1); NN = nrm(np.stack(NN, 1))
    if S.get('curl'): t = np.linspace(0, 1, M + 1); ph = r.uniform(0, 6.283, n); T = nrm(np.gradient(X, axis=1)); B = nrm(np.cross(T, NN)); a = 6.283 * (Ls[:, None] * t[None]) / S['wave'] + ph[:, None]; X = X + (B * np.sin(a)[..., None] + NN * (.5 + .5 * np.cos(a))[..., None]) * (S['curl'] * step(t, .0, .25))[None, :, None]
    return X, NN, layer, Ls
def strips(h, S, X, NN, layer, take, wide, segs, seed=5):
    r = np.random.default_rng(seed); V, N, U, I = [], [], [], []; M = X.shape[1] - 1; js = np.round(np.linspace(0, M, segs + 1)).astype(int)
    for c in take:
        x, n = X[c][js], NN[c][js]; t = nrm(np.gradient(x, axis=0)); b = nrm(np.cross(t, n)); tl = S['tiles'][r.integers(len(S['tiles']))]; u0, v0, w, hh = TILE[tl]; fl = r.random() < .5; o = len(V); wd = S['w'] * wide * r.uniform(.85, 1.15)
        for i, j in enumerate(js):
            s = j / M; k = (.80 + .20 * step(s, 0, .22)) * (1 - S.get('thin', .25) * step(s, .7, 1)); q = x[i] - h.C; q = q / h.E if q[1] > 0 else q * np.array([1, 0, 1]) / h.E; nn = nrm(nrm(q) * .9 + n[i] * .22 + np.array([0, .22, 0])); a = (u0 + 3) / W, (u0 + w - 3) / W; v_ = (v0 + 2 + (hh - 4) * s) / H
            for e, uu in ((-1, a[1 if fl else 0]), (1, a[0 if fl else 1])): V.append(x[i] + b[i] * wd / 2 * k * e - n[i] * .004 * 0); N.append(nrm(nn + b[i] * e * .16)); U.append((uu, v_))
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
def cap(h, lift, nu, nv, down=.06):
    """a thin layer of hair right on the skull: closes the places where the figure has a hole under its own hair"""
    V, N, U, I = [], [], [], []; u0, v0, w, hh = TILE['cap']; rad = np.linalg.norm((h.P[h.sc] - h.C) / h.E, axis=1); Q = h.q[h.sc]
    for j in range(nv + 1):
        for i in range(nu + 1):
            az = i / nu * 2 * np.pi - np.pi; ln = np.interp(abs(az), [0, .45, .85, 1.25, 1.55, 1.9, 2.4, 3.15], [.66, .62, .50, .22, .16, -.18, -.52, -.60]) + down; el0, el1 = np.pi / 2, np.arcsin(np.clip(ln, -1, 1)); el = el0 + (el1 - el0) * j / nv; d = np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)]); c = Q @ d; m = c > .965; R = np.percentile(rad[m], 85) if m.sum() > 12 else 1.0; R = max(R, .99); V.append(h.C + d * h.E * R + nrm(d / h.E) * lift * (1 - .75 * (j == nv))); N.append(nrm(d / h.E)); U.append(((u0 + 2 + (w - 4) * abs(((i * 3 / nu) % 2) - 1)) / W, (v0 + 2 + (hh - 4) * (j / nv) * .98) / H))
    for j in range(nv):
        for i in range(nu): a = j * (nu + 1) + i; b = a + nu + 1; I += [(a, b + 1, a + 1), (a, b, b + 1)] if j else [(a, b, b + 1)]
    return V, N, U, I
def fluff(h, S, l):
    """shells one above the other round the skull: thick short curls"""
    V, N, U, I = [], [], [], []; r = np.random.default_rng(9); f = r.uniform(0, 6.28, 9); T = S['fluff']; L = (T, (T[0], T[2]), T[:1])[l]; nu, nv = ((14, 6), (10, 4), (8, 3))[l]
    for si, (lift, tile) in enumerate(L):
        v, n, u, i = cap(h, 0, nu, nv, S.get('down', .06)); u0, v0, w, hh = TILE[tile]; c0, r0, cw, ch = TILE['cap']; o = len(V)
        for k, (p, m, t) in enumerate(zip(v, n, u)):
            row = k // (nu + 1); e = 1 - step(row / nv, .80, 1) * .7; g = 1 + .34 * (np.sin(p[0] * 95 + f[0] + si) * np.sin(p[1] * 88 + f[1]) + np.sin(p[2] * 104 + f[2]) * .7); V.append(p + m * lift * e * g + np.array([0, S.get('up', .25) * lift * e, 0])); N.append(m); U.append(((u0 + 1 + (t[0] * W - c0) / cw * (w - 2)) / W, (v0 + 1 + (t[1] * H - r0) / ch * (hh - 2)) / H))
        I += [tuple(a + o for a in t) for t in i]
    return V, N, U, I
def weights(h, V):
    BI = K.BI; y = V[:, 1]; k = np.clip((h.hy - .03 - y) / .20, 0, 1); k = k * k * (3 - 2 * k) * .72; j = np.zeros((len(y), 4), np.uint8); w = np.zeros((len(y), 4), np.float32); j[:, 0] = BI['head']; j[:, 1] = BI['spine2']; w[:, 0] = 1 - k; w[:, 1] = k; q = np.round(w * 255).astype(np.uint8); q[:, 0] = 255 - q[:, 1]; return j, q
WAVY, CURLY = ['w0', 'w1', 'w2', 'w3'], ['c0', 'c1']
# n strips, steps, len metres, w width, vol distance from the head; lods: (every how many strips, how much wider, segments)
STYLE = {
    'f_waves': dict(sex='f', n=96, steps=16, len=.40, w=.050, vol=.026, tiles=WAVY, part=.012, curl=.007, wave=.115, stiff=.62, lods=((1, 1, 8), (2, 1.5, 5), (5, 2.5, 3))),
    'f_long': dict(sex='f', n=92, steps=16, len=.54, w=.050, vol=.018, tiles=['w0', 'w2', 'w2'], part=-.010, curl=.004, wave=.16, stiff=.6, lods=((1, 1, 8), (2, 1.5, 5), (5, 2.5, 3))),
    'f_curls': dict(sex='f', rmax=.142, loose=.9, cap=0, down=.02, fluff=((.012, 's0'), (.022, 's1'), (.032, 's1')), n=118, steps=14, len=.29, w=.062, vol=.044, tiles=CURLY, part=.008, curl=.009, wave=.075, stiff=.8, wide=.6, mess=.16, thin=.1, lods=((1, 1, 7), (2, 1.5, 4), (5, 2.4, 3))),
    'f_bob': dict(sex='f', n=84, steps=12, len=.235, w=.050, vol=.028, tiles=['w1', 'w3', 'w0'], part=.016, curl=.006, wave=.10, stiff=.66, lods=((1, 1, 6), (2, 1.5, 4), (5, 2.4, 2))),
    'f_bun': dict(sex='f', cap=0, n=16, steps=8, len=.13, w=.026, vol=.010, tiles=['w3'], stiff=.2, mess=.3, keep=lambda q, p: (np.abs(q[:, 0]) > .55) & (q[:, 1] < .45), ball=(((0, .222, -.060), (.052, .043, .050)),), lods=((1, 1, 4), (2, 1.4, 3), (99, 2, 2))),
    'f_low': dict(sex='f', cap=0, n=16, steps=8, len=.12, w=.026, vol=.010, tiles=['w3'], stiff=.2, mess=.3, keep=lambda q, p: (np.abs(q[:, 0]) > .55) & (q[:, 1] < .45), ball=(((0, .055, -.150), (.050, .046, .040)),), lods=((1, 1, 4), (2, 1.4, 3), (99, 2, 2))),
    'm_curls': dict(sex='m', cap=0, down=.16, n=1, steps=6, len=.03, w=.004, vol=.004, tiles=['c0'], fluff=((.010, 's0'), (.018, 's1'), (.025, 's1'), (.032, 's1')), lods=((99, 1, 1), (99, 1, 1), (99, 1, 1))),
    'f_afro': dict(sex='f', cap=0, down=.0, n=1, steps=6, len=.03, w=.004, vol=.004, tiles=['c0'], fluff=((.018, 's0'), (.032, 's1'), (.044, 's1'), (.056, 's1')), lods=((99, 1, 1), (99, 1, 1), (99, 1, 1))),
    'm_locks': dict(sex='m', rmax=.14, cap=.008, n=96, steps=12, len=.22, w=.048, vol=.036, tiles=CURLY + ['w1'], part=.014, curl=.008, wave=.08, stiff=.8, wide=.6, mess=.2, lods=((1, 1, 6), (2, 1.5, 4), (5, 2.4, 2))),
    'm_knot': dict(sex='m', cap=0, n=8, steps=6, len=.09, w=.022, vol=.008, tiles=['w3'], stiff=.3, mess=.4, keep=lambda q, p: (np.abs(q[:, 0]) > .6) & (q[:, 1] < .4), ball=(((0, .205, -.062), (.036, .032, .036)),), lods=((1, 1, 3), (3, 1.3, 2), (99, 2, 2))),
    'm_side': dict(sex='m', cap=0, n=2, steps=8, len=.15, w=.020, vol=.004, tiles=['c0'], stiff=0, mess=.02, curl=.004, wave=.05, keep=lambda q, p: (np.abs(q[:, 0]) > .93) & (q[:, 1] < .22) & (q[:, 2] > .02), lods=((1, 1, 6), (1, 1, 3), (99, 1, 1))),
}
def make(name, S, heads):
    h = heads[S['sex']]; seed = 11 + sum(map(ord, name)); X, NN, layer, Ls = strands(h, S, seed); o = {}
    if name == 'm_side': X[1] = X[0] * [-1, 1, 1]; NN[1] = NN[0] * [-1, 1, 1]
    order = np.arange(len(X))
    for l, (ev, wide, segs) in enumerate(S['lods']):
        take = order[::ev] if ev < 99 else order[:0]; V, N, U, I = strips(h, S, X, NN, layer, take, wide, segs)
        if S.get('cap', .004) and l < 2: v, n, u, i = cap(h, S.get('cap', .004), *((12, 5), (9, 3))[l], S.get('down', .06)); I += [tuple(a + len(V) for a in t) for t in i]; V += v; N += n; U += u
        if S.get('fluff'): v, n, u, i = fluff(h, S, l); I += [tuple(a + len(V) for a in t) for t in i]; V += v; N += n; U += u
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
