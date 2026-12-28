"""One closed low-poly shell around all hair pieces for the last level of detail (loose cards fall apart into thorns when they are reduced that far)."""
import numpy as np, cv2
from scipy import ndimage
from scipy.spatial import cKDTree
import rig as K, avatar_lod as L

def samples(m, t, step=.004, seed=1):
    """points on hair triangles t where their texture is opaque -> points [N,3], area each stands for, triangle number"""
    rng = np.random.default_rng(seed); P = m['v'][m['tri'][t]]; ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2; n = np.maximum(np.ceil(ar / step ** 2).astype(int), 3); k = np.repeat(np.arange(len(t)), n); u = rng.random((len(k), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); b = np.c_[1 - u.sum(1), u]
    p = np.einsum('sk,skc->sc', b, P[k]); q = np.einsum('sk,skc->sc', b, m['uv'][t[k]]); ok = np.ones(len(k), bool)
    for i, name in enumerate(m['mats']):
        s = m['mat'][t[k]] == i
        if s.any() and m['maps'][name].shape[2] == 4: a = m['maps'][name][..., 3]; h, w = a.shape; ok[s] = a[np.clip(((1 - q[s, 1]) * h).astype(int), 0, h - 1), np.clip((q[s, 0] * w).astype(int), 0, w - 1)] > 100
    return p[ok], (ar / n)[k][ok], t[k][ok]

def nets(f, lo, h):
    """surface f = 1 (inside > 1) on a grid as a triangle mesh (naive surface nets), triangles face outwards"""
    s = f > 1; C = np.stack(np.meshgrid([0, 1], [0, 1], [0, 1], indexing='ij'), -1).reshape(-1, 3); base = tuple(n - 1 for n in f.shape); val = np.stack([f[c[0]:c[0] + base[0], c[1]:c[1] + base[1], c[2]:c[2] + base[2]] for c in C]); sg = val > 1; mix = sg.any(0) & ~sg.all(0)
    acc, cnt = np.zeros(base + (3,)), np.zeros(base)
    for i in range(8):
        for j in range(i + 1, 8):
            if np.abs(C[i] - C[j]).sum() != 1: continue
            x = (sg[i] != sg[j]) & mix; a = np.where(x, (1 - val[i]) / np.where(x, val[j] - val[i], 1), 0); acc[x] += (C[i] + a[x][:, None] * (C[j] - C[i])); cnt[x] += 1
    idx = np.full(base, -1); idx[mix] = np.arange(mix.sum()); cell = np.argwhere(mix); v = lo + (cell + acc[mix] / cnt[mix][:, None]) * h; T = []
    for ax in range(3):
        o = [a for a in range(3) if a != ax]; a, b = np.roll(np.arange(3), -ax)[1:]; e = np.eye(3, dtype=int); d = s[tuple(slice(0, -1) if k == ax else slice(None) for k in range(3))]; u = s[tuple(slice(1, None) if k == ax else slice(None) for k in range(3))]; P = np.argwhere(d != u); P = P[(P[:, o] > 0).all(1) & (P[:, o] < np.array(base)[o]).all(1)]
        q = [idx[tuple((P - x * e[a] - y * e[b]).T)] for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]; out = d[tuple(P.T)]; q = np.stack(q, 1); q = np.where(out[:, None], q, q[:, ::-1]); T += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    return v, np.concatenate(T)

def atlas_colour(S, t):
    """mean colour of triangles t in the finished atlas, 0..255"""
    H, W = S['a8'].shape; b = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]]) / np.array([[3], [6], [6], [6]]); q = np.einsum('sk,tkc->tsc', b, S['uvn'][t]); return S['c8'][np.clip(((1 - q[..., 1]) * H).astype(int), 0, H - 1), np.clip((q[..., 0] * W).astype(int), 0, W - 1)].astype(float).mean(1)

def scalp(S):
    """triangles of the face island that are painted with hair (beard excluded)"""
    m = S['m']; t = np.where(S['keep'] & (m['lab'] == m['face']) & S['body'] & ~S['cap'])[0]; hair, skin = (np.array(m['cols'][k], float) for k in ('hair', 'skin')); c = m['v'][m['tri'][t]].mean(1); e = np.array([m['isl'][i]['c'] for i in m['eyes']]).mean(0); hd = m['rig'].wp[K.BI['head']]; col = atlas_colour(S, t); d = skin - hair; like = (skin - col) @ d / (d @ d) > .5
    zone = (c[:, 1] > e[1] + .035) | (c[:, 2] < hd[2] + .005) & (c[:, 1] > hd[1] + .015); return t[like & zone]

def patch(S, sc):
    """biggest opaque rectangle of hair in the atlas whose colour is that of the hair as it is seen: origin, across the strands, along the strands (pixels)"""
    m = S['m']; c = S['c8'].astype(np.float32); lab = m['labmap']; own = np.zeros(lab.shape, np.uint8); H, W = lab.shape; [cv2.fillConvexPoly(own, np.round(q * [W, H]).astype(np.int32), 1) for q in np.stack([S['uvn'][sc][..., 0], 1 - S['uvn'][sc][..., 1]], -1)]
    zone = (np.array(m['kinds'])[lab] == 'R') | (own > 0); ok = zone & (S['a8'] > 240); w = np.r_[S['share'][t := np.where(S['keep'] & (S['kt'] == 'R'))[0]], S['share'][sc]]; mean = (atlas_colour(S, np.r_[t, sc]) * w[:, None]).sum(0) / w.sum(); lum = c.mean(-1); best = None; I = cv2.integral(ok.astype(np.uint8)); gx, gy = np.abs(np.gradient(lum, axis=1)), np.abs(np.gradient(lum, axis=0)); J = [cv2.integral(a) for a in (gx, gy, *(c[..., k] for k in range(3)), lum.astype(np.float64) ** 2)]
    for w, h in [(a, b) for a in (12, 16, 24, 32, 44) for b in (12, 16, 24, 32, 44)]:
        box = lambda A: A[h:, w:] - A[:-h, w:] - A[h:, :-w] + A[:-h, :-w]; full = box(I) >= .985 * w * h
        if not full.any(): continue
        sx, sy = box(J[0]), box(J[1]); col = np.stack([box(j) for j in J[2:5]], -1) / w / h; std = np.sqrt(np.maximum(box(J[5]) / w / h - (box(J[2]) + box(J[3]) + box(J[4])) ** 2 / (3 * w * h) ** 2, 0)); off = np.abs(col - mean).sum(-1); along = np.where(sx > sy, h, w); cross = np.where(sx > sy, w, h); score = np.where(full, np.minimum(along, 14) ** .5 * np.minimum(cross, 32) * np.exp(-off / 60 - std / 12), 0); y, x = np.unravel_index(score.argmax(), score.shape)
        if best is None or score[y, x] > best[0]: best = (score[y, x], x, y, w, h, sx[y, x] > sy[y, x])
    if best is None: return None
    _, x, y, w, h, up = best; o = np.array([x + 1.5, y + 1.5]); q = np.array([w - 3., h - 3.]); a, b = np.diag(q) if up else np.diag(q)[::-1]; e = min(1, 9 / np.abs(b).max()); return o + b * (1 - e) / 2, a, b * e               # only a short stretch along the strands: no light and dark bands around the head

def shell(S, per=.0016, lo_hi=(56, 120), h=.008):
    """-> (mesh for avatar_lod.reduce, target triangles, scalp triangles it replaces) or None when the avatar has no separate hair"""
    m, kt, keep = S['m'], S['kt'], S['keep']; rg = m['rig']; hd = rg.wp[K.BI['head']]; t = np.where(keep & (kt == 'R'))[0]; eyes = np.array([m['isl'][i]['c'] for i in m['eyes']]); c = m['v'][m['tri'][t]].mean(1)
    t = t[~((c[:, 2] > eyes[:, 2].mean() - .012) & (c[:, 1] < eyes[:, 1].mean() + .028) & (np.abs(c[:, 0]) < .055))]                                    # eyebrows, moustache cards
    if len(t) < 40: return None
    p, ar, ti = samples(m, t); sc = scalp(S)
    if ar.sum() < .012: return None
    if len(sc): p, ar, ti = (np.concatenate(x) for x in zip((p, ar, ti), samples(m, sc)))
    lo, hi = np.minimum(p.min(0), hd - [.09, 0, .1]) - 5 * h, np.maximum(p.max(0), hd + [.09, .2, .12]) + 5 * h; n = np.ceil((hi - lo) / h).astype(int) + 1; f = np.zeros(n); g = np.round((p - lo) / h).astype(int); np.add.at(f, tuple(g.T), ar / h ** 2); f = ndimage.gaussian_filter(f, 1.25) / .11
    X = np.stack(np.meshgrid(*[lo[k] + h * np.arange(n[k]) for k in range(3)], indexing='ij'), -1); face = np.where(S['body'] & (m['lab'] == m['face']))[0]; fv = m['v'][m['tri'][face]].reshape(-1, 3); up = fv[fv[:, 1] > eyes[:, 1].mean() + .02]; top = up[:, 1].max(); r = np.array([np.percentile(np.abs(up[:, 0]), 97), (top - hd[1] - .03) / 2, np.ptp(np.percentile(up[:, 2], [2, 98])) / 2]) - .010; cen = np.array([0, top - r[1] - .008, np.percentile(up[:, 2], [2, 98]).mean()])
    e = 1 / np.maximum(np.sqrt((((X - cen) / r) ** 2).sum(-1)), .05); f = np.maximum(f, np.minimum(e, 3)); f = ndimage.gaussian_filter(f, .6); f[[0, -1]] = 0; f[:, [0, -1]] = 0; f[:, :, [0, -1]] = 0; lab, k = ndimage.label(f > 1)
    if k > 1: a = np.bincount(lab[lab > 0]); f[(lab > 0) & (lab != a.argmax())] = .5                                                                     # single flakes
    v, ix = nets(f, lo, h); g = np.zeros_like(v); fn = np.cross(v[ix[:, 1]] - v[ix[:, 0]], v[ix[:, 2]] - v[ix[:, 0]]); [np.add.at(g, ix[:, i], fn) for i in range(3)]; g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-12; v = v - g * .006
    # only what can be seen from outside, skin in front of it included
    bt = np.where(S['body'] & keep & (kt != 'R'))[0]; A = np.concatenate([v[ix], m['v'][m['tri'][bt]]]).reshape(-1, 3); T = np.arange(len(A)).reshape(-1, 3); seen, poss = np.zeros(len(T), np.int64), np.zeros(len(T)); card = (np.zeros(len(T), np.uint8), np.zeros((len(T), 6), np.float32), np.full((4, 4), 255, np.uint8), np.ones(len(T))); mid = (v.min(0) + v.max(0)) / 2; half = np.linalg.norm(np.ptp(v, axis=0)) / 2 * 1.02
    for d in L.sphere(90, .7): L._ids(A, T, mid, d, half, 700, 700, seen, poss, card)
    vis = seen / np.maximum(poss, 1); f0 = m['lab'][bt] == m['face']; gone = bt[f0][~L.ring(vis[len(ix):][f0] > .03, m['tri'][bt[f0]], S['weld']) & (m['v'][m['tri'][bt[f0]]][..., 1].mean(1) > hd[1])]; ok = vis[:len(ix)] > .02; w = np.arange(len(v)); ok = L.ring(ok, ix, w); ix = ix[ok]; q = L.parts(ix, w); a = np.bincount(q, np.linalg.norm(fn[ok], axis=1)); ix = ix[(a > .04 * a.max())[q]]; u = np.unique(ix); re = np.full(len(v), -1); re[u] = np.arange(len(u)); v, g, ix = v[u], g[u], re[ix]
    d, k = cKDTree(p).query(v, 12); w = 1 / (d + .004); w /= w.sum(1, keepdims=True); G = np.einsum('vk,vkj->vj', w, m['G'][m['tri'][ti[k]]].mean(2)); area = np.linalg.norm(np.cross(v[ix[:, 1]] - v[ix[:, 0]], v[ix[:, 2]] - v[ix[:, 0]]), axis=1).sum() / 2; z = np.zeros(len(v))
    return dict(v=v, n=g, uv=np.zeros((len(v), 2)), G=G, ix=ix, isl=np.full(len(v), m['lab'][t[0]]), seam=z.astype(np.uint8), face=z, cen=cen, patch=patch(S, sc)), int(np.clip(area / per, *lo_hi)), gone

def wrap(r, S, g):
    """texture of the finished shell: strands run down from the crown, both halves of the head use the same patch mirrored"""
    o, a, b = g['patch']; H, W = S['a8'].shape; q = r['v'] - g['cen']; ang = np.abs(np.arctan2(q[:, 0], q[:, 2])) / np.pi; top, low = r['v'][:, 1].max(), r['v'][:, 1].min(); s = np.clip((top - r['v'][:, 1]) / max(top - low, .05), 0, 1); p = o + ang[:, None] * a + s[:, None] * b; return dict(r, uv=np.stack([p[:, 0] / W, 1 - p[:, 1] / H], 1))
