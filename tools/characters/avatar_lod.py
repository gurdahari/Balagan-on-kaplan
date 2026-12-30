"""Hidden-surface removal and the three levels of detail."""
import numpy as np, ctypes, json, os, subprocess, base64, tempfile
import rig as K, preview as P

def deform(v, G, rig, rot, pos):
    R, t = K.skin_mats(rig, rot[None], pos[None]); R, t = R[0], t[0]
    return np.einsum('vj,jab,vb->va', G, R, v) + G @ t

def _ids(p, tri, c, d, half, W, H, seen, poss, card):
    """orthographic view of points p from direction d (unit, towards the camera), window half height in metres around c"""
    u = np.cross([0, 1, 0], d) if abs(d[1]) < .95 else np.array([1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); s = H / 2 / half; q = p - c; flag, uv, al, cov = card
    scr = np.stack([W / 2 + q @ u * s, H / 2 - q @ w * s, -(q @ d), np.ones(len(p))], 1).astype(np.float32)
    z = np.full((H, W), 1e9, np.float32); ib = np.full((H, W), -1, np.int32); ix = np.ascontiguousarray(tri, np.int32)
    P._L.raster_ida(W, H, len(ix), P._p(ix, P.I32), P._p(scr, P.F32), P._p(z, P.F32), P._p(ib, P.I32), P._p(flag, P.U8), P._p(uv, P.F32), al.shape[1], al.shape[0], P._p(al, P.U8))
    k = ib[ib >= 0]
    if len(k): seen += np.bincount(k, minlength=len(tri))
    a, b, e = scr[tri[:, 0], :2], scr[tri[:, 1], :2], scr[tri[:, 2], :2]; ar = -((b[:, 0] - a[:, 0]) * (e[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (e[:, 0] - a[:, 0])) / 2; ar = np.where(flag & 2, np.abs(ar), ar) * cov
    m = (a + b + e) / 3; ins = (m[:, 0] > 0) & (m[:, 0] < W) & (m[:, 1] > 0) & (m[:, 1] < H); poss += np.maximum(ar, 0) * ins

def sphere(n, ph=0.0):
    i = np.arange(n) + .5; y = 1 - 2 * i / n; r = np.sqrt(1 - y * y); a = np.pi * (1 + 5 ** .5) * i + ph; return np.stack([r * np.cos(a), y, r * np.sin(a)], 1)

POSES = [('idle_neutral_1', 0), ('walk_neutral_1', .25), ('walk_neutral_1', .75), ('cheer_1', .5), ('hands_up', 1), ('sit_ground', .5), ('drive', .5), ('punch_r', .4), ('phone_talk', .5), ('fall_back', .5), ('pickup', .5)]
def visible(v, tri, G, rig, clips, card):
    """share of the views facing a triangle in which it is really seen from outside, over a set of poses, and its mean seen area (relative).
    card = (flags per triangle: 1 alpha tested, 2 two-sided; uv [T,6]; alpha map; opaque share per triangle).  Skin inside sleeves, collars
    and boots gets 0: leaving it out saves triangles and nothing pokes through the cloth."""
    meta, buf = clips; seen = np.zeros(len(tri), np.int64); poss = np.zeros(len(tri))
    for k, (name, f) in enumerate(POSES):
        c = [c for c in meta['clips'] if c['name'] == name and c['sex'] in (rig.sex, 'a')]; c = sorted(c, key=lambda c: c['sex'] != rig.sex)[0]; i = c['start'] + int(round(f * (c['frames'] - 1)))
        p = deform(v, G, rig, buf['rot'][i] / 32767., buf['pos'][i] / 1000. * rig.scale); lo, hi = p.min(0), p.max(0); mid = (lo + hi) / 2; half = np.linalg.norm(hi - lo) / 2 * 1.02
        low = -1 if name in ('fall_back', 'cheer_1') else -.3
        for d in sphere(48, k):
            if d[1] > low: _ids(p, tri, mid, d, half, 700, 700, seen, poss, card)
        if k in (0, 3, 6):
            wp, _ = K.fk(rig.T, (buf['rot'][i] / 32767.)[None], (buf['pos'][i] / 1000. * rig.scale)[None]); wp = wp[0]
            for b, off, r in (('head', [0, .08, .02], .2), ('neck', [0, 0, .03], .2), ('handL', [0, -.05, 0], .14), ('handR', [0, -.05, 0], .14), ('footL', [0, -.03, .06], .2), ('footR', [0, -.03, .06], .2)):
                for d in sphere(48, k + r):
                    if d[1] > -.45: _ids(p, tri, wp[K.BI[b]] + off, d, r, 640, 640, seen, poss, card)
    return np.where(poss > 1, (seen - 1) / np.maximum(poss, 1), 0), seen / max(1, seen.sum())

def bare(v, tri, rig, card):
    """share of the views from around the head in which a triangle is seen when there are no hair cards in front of it"""
    seen, poss = np.zeros(len(tri), np.int64), np.zeros(len(tri)); flag, uv, al, cov = card; t = np.where(~(flag & 2 > 0))[0]; s, q = seen[t], poss[t]; c = (flag[t], np.ascontiguousarray(uv[t]), al, cov[t])
    for d in sphere(60, .3):
        if d[1] > -.5: _ids(v, tri[t], rig.wp[K.BI['head']] + [0, .08, .02], d, .2, 640, 640, s, q, c)
    seen[t], poss[t] = s, q; return np.where(poss > 1, (seen - 1) / np.maximum(poss, 1), 0)

AXIS = dict(pelvis='spine', spine='spine1', spine1='spine2', spine2='neck', neck='head', clavL='armL', armL='foreL', foreL='handL', clavR='armR', armR='foreR', foreR='handR', thighL='calfL', calfL='footL', thighR='calfR', calfR='footR')
def towards_bone(v, G, rig):
    """unit vector from a vertex to the axis of its main bone (0 for hands and feet); for the head to a short line inside the skull"""
    o = np.zeros_like(v); b = G.argmax(1); hd = rig.wp[K.BI['head']]
    for i, j in [*AXIS.items(), ('head', None)]:
        k = b == K.BI[i]; a, e = (rig.wp[K.BI[i]], rig.wp[K.BI[j]]) if j else (hd + [0, .02, 0], hd + [0, .115, .01]); d = e - a; t = np.clip((v[k] - a) @ d / (d @ d), 0, 1)[:, None]; q = a + t * d - v[k]; o[k] = q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9)
    return o

def covered(v, tri, piece, out, reach=.075, tol=.003):
    """what lies just outside each vertex (direction `out`, unit): 0 nothing, 1 a fold of the same piece, 2 another garment.  Brute-force rays in chunks"""
    a, e1, e2 = v[tri[:, 0]], v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]; nf = np.cross(e1, e2); r = np.zeros(len(v), int); own = np.full(len(v), -1); own[tri.reshape(-1)] = np.repeat(piece, 3)
    lo, hi = v[tri].min(1) - tol, v[tri].max(1) + tol; ids = np.where((own >= 0) & (np.abs(out).sum(1) > .5))[0]
    for i0 in range(0, len(ids), 256):
        k = ids[i0:i0 + 256]; p, d = v[k], out[k]; q = p + d * reach; box = ((np.minimum(p, q)[:, None] <= hi[None]) & (np.maximum(p, q)[:, None] >= lo[None])).all(-1); I, T = np.nonzero(box)
        if not len(I): continue
        P, D, A, E, F = p[I], d[I], a[T], e1[T], e2[T]; h = np.cross(D, F); det = (E * h).sum(1); ok = (np.abs(det) > 1e-12) & ((nf[T] * D).sum(1) > 0); f = 1 / np.where(ok, det, 1); s = P - A; u = f * (s * h).sum(1); g = np.cross(s, E); w = f * (D * g).sum(1); t = f * (F * g).sum(1)
        hit = ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > tol) & (t < reach); np.maximum.at(r, k[I[hit]], np.where(piece[T[hit]] == own[k[I[hit]]], 1, 2))
    return r

def tidy(r, area=6e-4, most=4):
    """strong reduction can tear off specks (a finger tip): leave them out"""
    if len(r['ix']) < 24: return r
    v, ix = r['v'], r['ix']; _, w = np.unique(np.round(v * 5000).astype(int), axis=0, return_inverse=True); c = parts(ix, w.reshape(-1)); n = np.bincount(c); a = np.bincount(c, np.linalg.norm(np.cross(v[ix[:, 1]] - v[ix[:, 0]], v[ix[:, 2]] - v[ix[:, 0]]), axis=1) / 2)
    ok = ((n > most) | (a > area))[c]
    if ok.all(): return r
    return subset(r, ok)

def closest(p, a, b, c):
    """closest points on triangles: p [N,3] against a,b,c [T,3] -> triangle number, barycentric weights (Ericson, vectorised)"""
    tri = np.zeros(len(p), int); bar = np.zeros((len(p), 3)); ab, ac = b - a, c - a
    for i0 in range(0, len(p), 512):
        q = p[i0:i0 + 512, None]; ap = q - a; d1, d2 = (ab * ap).sum(-1), (ac * ap).sum(-1); bp = q - b; d3, d4 = (ab * bp).sum(-1), (ac * bp).sum(-1); cp = q - c; d5, d6 = (ab * cp).sum(-1), (ac * cp).sum(-1); vc, vb, va = d1 * d4 - d3 * d2, d5 * d2 - d1 * d6, d3 * d6 - d5 * d4; e = 1e-18
        s = np.where(np.abs(va + vb + vc) > e, va + vb + vc, 1); v, w = vb / s, vc / s
        ed = lambda n, m: np.clip(n / np.where(np.abs(m) > e, m, 1), 0, 1)
        t1, t2, t3 = ed(d1, d1 - d3), ed(d2, d2 - d6), ed(d4 - d3, (d4 - d3) + (d5 - d6)); C = [(1 - v - w, v, w, (v >= 0) & (w >= 0) & (v + w <= 1)), (1 - t1, t1, 0 * t1, True), (1 - t2, 0 * t2, t2, True), (0 * t3, 1 - t3, t3, True)]; best = np.full(d1.shape, 1e9); B = np.zeros(d1.shape + (3,))
        for x, y, z, ok in C:
            r = a + ab * y[..., None] + ac * z[..., None] - q; d = np.where(ok, (r * r).sum(-1), 1e9); k = d < best; best = np.where(k, d, best); B[k] = np.stack([x, y, z], -1)[k]
        j = best.argmin(1); tri[i0:i0 + 512] = j; bar[i0:i0 + 512] = B[np.arange(len(j)), j]
    return tri, bar

def refit(r, src, limit, n=3000, rounds=3, keep=.03, seed=5, skull=.003):
    """moves the vertices of a reduced piece so that its surface runs through the middle of the original one (least squares over surface samples):
    flat faces no longer cut into the body.  skull: smaller limit on the head, where a lone vertex on the crown would be pushed up to a point"""
    v, ix = r['v'].copy(), r['ix']
    if len(ix) < 8 or len(src['ix']) <= len(ix): return r
    rng = np.random.default_rng(seed); A, B, C = (src['v'][src['ix'][:, k]] for k in range(3)); nf = np.cross(B - A, C - A); ar = np.linalg.norm(nf, axis=1); pr = ar * (1 + 6 * src['G'][src['ix'][:, 0], K.BI['head']]); t = rng.choice(len(ar), n, p=pr / pr.sum()); u = rng.random((n, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); P = A[t] + (B - A)[t] * u[:, :1] + (C - A)[t] * u[:, 1:]; N = nf[t] / ar[t][:, None]
    _, w = np.unique(np.round(v * 20000).astype(int), axis=0, return_inverse=True); w = w.reshape(-1); m = w.max() + 1; x0 = np.zeros((m, 3)); x0[w] = v; hw = np.zeros(m); hw[w] = r['G'][:, K.BI['head']]; limit = limit + (min(skull, limit) - limit) * hw; x = x0.copy(); f = w[ix]
    a, b, c = x[f[:, 0]], x[f[:, 1]], x[f[:, 2]]; fn = np.cross(b - a, c - a); vn = np.zeros((m, 3)); [np.add.at(vn, f[:, i], fn) for i in range(3)]; vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
    for _ in range(rounds):                                                                                   # vertices only move along their normal: the texture stays where it is
        a, b, c = x[f[:, 0]], x[f[:, 1]], x[f[:, 2]]; g = np.cross(b - a, c - a); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-12; k, bar = closest(P, a, b, c); q0 = (x0[f[k]] * bar[..., None]).sum(1); q = (x[f[k]] * bar[..., None]).sum(1); ok = ((g[k] * N).sum(1) > .3) & (np.linalg.norm(q - P, axis=1) < .06)
        F, W, D = f[k[ok]], bar[ok], (P - q0)[ok]; J = W[..., None] * vn[F]; M = np.zeros((m, m)); y = np.zeros(m); [np.add.at(M, (F[:, i], F[:, j]), (J[:, i] * J[:, j]).sum(1)) for i in range(3) for j in range(3)]; [np.add.at(y, F[:, i], (J[:, i] * D).sum(1)) for i in range(3)]
        x = x0 + vn * np.clip(np.linalg.solve(M + np.diag(keep * np.diag(M) + .02), y), -limit, limit)[:, None]
    return dict(r, v=x[w])

def no_needles(r, limit=.11):
    """hair cards at the coarse levels: long thin leftovers stick out like thorns"""
    v, ix = r['v'], r['ix']; e = np.stack([v[ix[:, (k + 1) % 3]] - v[ix[:, k]] for k in range(3)], 1); l = np.linalg.norm(e, axis=-1).max(1); a = np.linalg.norm(np.cross(e[:, 0], e[:, 1]), axis=1); ok = a > limit * l * l
    return r if ok.sum() < 2 else subset(r, ok)

def ring(mask, tri, weld):
    """mask plus every triangle that touches it"""
    near = np.zeros(weld.max() + 1, bool); near[weld[tri[mask]].reshape(-1)] = True; return near[weld[tri]].any(1)

def parts(tri, weld):
    """connected pieces -> piece number per triangle"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    t = weld[tri]; n = weld.max() + 1; g = coo_matrix((np.ones(2 * len(t)), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (n, n)); return connected_components(g, False)[1][t[:, 0]]

def mend_normals(r, limit=50):
    """strong reduction averages normals that do not belong together: where one leaves the faces around it by more than `limit` degrees, take the faces' own"""
    v, ix, n = r['v'], r['ix'], r['n']; f = np.cross(v[ix[:, 1]] - v[ix[:, 0]], v[ix[:, 2]] - v[ix[:, 0]]); g = np.zeros_like(v)
    for k in range(3): np.add.at(g, ix[:, k], f)
    l = np.linalg.norm(g, axis=1); g /= l[:, None] + 1e-12; d = (g * n).sum(1); bad = (d < np.cos(np.radians(limit))) & (l > 1e-9); soft = np.clip((np.cos(np.radians(limit * .6)) - d) / .35, 0, 1)[:, None] * (l > 1e-9)[:, None]
    m = np.where(bad[:, None], g, n * (1 - .7 * soft) + g * .7 * soft); r['n'] = m / (np.linalg.norm(m, axis=1, keepdims=True) + 1e-9); return r

def soft_normals(r, src, sigma=.02, n=9000, seed=3):
    """normals of a coarse level = average of the original surface normals around each vertex (Gaussian, only where the surface faces the same way), the
    same for all vertices at one place: no light and dark wedges across big triangles"""
    if len(r['ix']) < 8: return r
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed); ix = src['ix']; A, B, C = (src['v'][ix[:, k]] for k in range(3)); ar = np.linalg.norm(np.cross(B - A, C - A), axis=1); n = min(n, 60 * len(ix)); t = rng.choice(len(ar), n, p=ar / ar.sum()); u = rng.random((n, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); b = np.c_[1 - u.sum(1), u]
    P = np.einsum('sk,skc->sc', b, src['v'][ix[t]]); N = np.einsum('sk,skc->sc', b, src['n'][ix[t]]); _, w = np.unique(np.round(r['v'] * 20000).astype(int), axis=0, return_inverse=True); w = w.reshape(-1); m = w.max() + 1; X = np.zeros((m, 3)); X[w] = r['v']; M = np.zeros((m, 3)); np.add.at(M, w, r['n']); M /= np.linalg.norm(M, axis=1, keepdims=True) + 1e-9
    d, k = cKDTree(P).query(X, min(160, n)); d = np.maximum(d - d[:, :1], 0); g = np.exp(-d ** 2 / (2 * sigma ** 2)) * np.clip((N[k] * M[:, None]).sum(-1), 0, 1); o = (N[k] * g[..., None]).sum(1); l = np.linalg.norm(o, axis=1, keepdims=True); o = np.where(l > 1e-6, o / np.maximum(l, 1e-9), M); return dict(r, n=o[w])

GRID = np.array([[i, j, 7 - i - j] for i in range(8) for j in range(8 - i)]) / 7.; GRID = GRID * .94 + .02
def mend_uv(r, src, labmap, most=.06):
    """a coarse triangle that crosses the seam between two islands of the texture shows whatever lies between them in the atlas.  Such triangles get their own vertices with
    texture coordinates from the island under their middle, drawn together until (nearly) all of the triangle lies on that island"""
    ix = r['ix']; tri = src['ix']; own = src['isl'][tri[:, 0]]; H, W = labmap.shape
    def off(uv, want): q = np.einsum('sk,tkc->tsc', GRID, uv); return (labmap[np.clip(((1 - q[..., 1]) * H).astype(int), 0, H - 1), np.clip((q[..., 0] * W).astype(int), 0, W - 1)] != want[:, None]).mean(1)
    a, b, c = (src['v'][tri[:, k]] for k in range(3)); mid = r['v'][ix].mean(1); k, bar = closest(mid, a, b, c); want = own[k]; t3 = r['uv'][ix]; bad = np.where((off(t3, want) > most) & (np.ptp(t3, axis=1).max(1) > 1e-4))[0]
    if not len(bad): return r
    n = len(r['v']); new = []; ix = ix.copy(); add = {x: [] for x in ('v', 'n', 'uv', 'G', 'src', 'part') if x in r}
    for l in np.unique(want[bad]):
        s = np.where(own == l)[0]; t = bad[want[bad] == l]; p = r['v'][ix[t]].reshape(-1, 3); j, w = closest(p, a[s], b[s], c[s]); uv = (src['uv'][tri[s[j]]] * w[..., None]).sum(1).reshape(-1, 3, 2); j, w = closest(mid[t], a[s], b[s], c[s]); m = (src['uv'][tri[s[j]]] * w[..., None]).sum(1)[:, None]; done = np.zeros(len(t), bool); best = uv.copy()
        for f in (1, .85, .7, .55, .4, .25, .1): q = m + (uv - m) * f; ok = ~done & ((off(q, np.full(len(t), l)) <= most) | (f == .1)); best[ok] = q[ok]; done |= ok
        for x in add: v = r[x][ix[t].reshape(-1)] if x != 'uv' else best.reshape(-1, 2); add[x].append(v)
        ix[t] = n + np.arange(3 * len(t)).reshape(-1, 3); n += 3 * len(t)
    o = dict(r, ix=ix, **{x: np.concatenate([r[x], *add[x]]) for x in add}); u = np.unique(ix); re = np.full(n, -1); re[u] = np.arange(len(u)); o['ix'] = re[ix]; [o.__setitem__(x, o[x][u]) for x in add]; return o

def big_only(r, share=.05):
    """hair cards at the last level: single small flakes are left out"""
    v, ix = r['v'], r['ix']; _, w = np.unique(np.round(v * 5000).astype(int), axis=0, return_inverse=True); c = parts(ix, w.reshape(-1)); a = np.bincount(c, np.linalg.norm(np.cross(v[ix[:, 1]] - v[ix[:, 0]], v[ix[:, 2]] - v[ix[:, 0]]), axis=1)); return subset(r, (a > share * a.max())[c])

def subset(r, ok):
    if ok.all() or not ok.any(): return r
    ix = r['ix'][ok]; u = np.unique(ix); re = np.full(len(r['v']), -1); re[u] = np.arange(len(u)); o = dict(r, ix=re[ix]); [o.__setitem__(k, r[k][u]) for k in ('v', 'n', 'uv', 'G', 'src', 'part') if k in r]; return o

def budgets(n, share, total, least, floor=None):
    """triangles for connected pieces with n triangles each and their share of the visible area; pieces that would get fewer than `least` are left out (0), except
    those with a guaranteed number (floor)"""
    w = np.maximum(share, 1e-9) ** .75; b = np.zeros(len(n)); on = np.ones(len(n), bool); full = np.zeros(len(n), bool); n = n.copy()
    for _ in range(80):
        free = on & ~full; b[:] = 0; b[full] = n[full]; b[free] = max(0, total - n[full].sum()) * w[free] / max(w[free].sum(), 1e-12); new = free & (b >= n)
        if new.any(): full |= new; continue
        if floor is not None:
            low = free & (b < floor)
            if low.any(): n[low] = np.minimum(n, floor)[low]; full |= low; continue
        low = np.where(free & (b < least))[0]
        if not len(low): break
        on[low[np.argmin(w[low])]] = False
    return np.floor(b).astype(int)

b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def reduce(work, rig, meshopt):
    """work: list of (mesh, job), mesh = dict(v,n,uv,G,ix,seam,face), job = target triangles and metric weights -> reduced meshes.  Positions are stretched around head and hands
    so that those get more triangles; the true position travels along as an attribute.  face: 1 on the face island, whose uv counts job['face'] times"""
    out = []; todo = []
    for mesh, j in work:
        v, n, uv, G = mesh['v'], mesh['n'], mesh['uv'], mesh['G']
        s = j.get('stretch', {}); q = v.copy()
        for b, k in s.items(): q += (G[:, K.BI[b]] * (k - 1))[:, None] * (v - rig.wp[K.BI[b]])
        us = 1 + (j.get('face', 1) - 1) * mesh['face'][:, None]; at = np.concatenate([n, uv * us, v, G], 1).astype(np.float32); w = [j.get('wn', .5)] * 3 + [j.get('wuv', 1.0)] * 2 + [.01] * 3 + [j.get('ww', .3)] * K.NB
        todo.append(dict(ix=b64(mesh['ix'].astype(np.uint32)), pos=b64(q.astype(np.float32)), attr=b64(at), na=at.shape[1], weights=w, lock=b64(mesh['seam'].astype(np.uint8)), target=j['target'], error=j.get('error', 1.0), flags=j.get('flags', [])))
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a.json'), os.path.join(d, 'b.json'); json.dump(todo, open(a, 'w'))
        subprocess.check_call(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'simplify.mjs'), a, b], env=dict(os.environ, MESHOPT=meshopt)); res = json.load(open(b))
    for r, (mesh, j) in zip(res, work):
        v = mesh['v']
        ix = np.frombuffer(base64.b64decode(r['ix']), np.uint32).astype(int); at = np.frombuffer(base64.b64decode(r['attr']), np.float32).reshape(len(v), -1).copy()
        # the two sides of a uv seam share one metric position; give them one true position and the same bones too (no cracks)
        used = np.unique(ix); _, w = np.unique(np.frombuffer(base64.b64decode(r['pos']), np.float32).reshape(-1, 3)[used], axis=0, return_inverse=True); w = w.reshape(-1); c = np.bincount(w)[:, None]
        for sl in (np.s_[5:8], np.s_[8:8 + K.NB]): m = np.stack([np.bincount(w, at[used, k]) for k in range(*sl.indices(at.shape[1]))], 1) / c; at[used, sl] = m[w]
        # compact: first-use order
        u, first = np.unique(ix, return_index=True); o = u[np.argsort(first)]; re = np.full(len(v), -1); re[o] = np.arange(len(o)); a = at[o]
        g = np.maximum(a[:, 8:8 + K.NB], 0); g[g < .02] = 0; g /= g.sum(1, keepdims=True) + 1e-9; nn = a[:, :3] / (np.linalg.norm(a[:, :3], axis=1, keepdims=True) + 1e-9)
        out.append(dict(v=a[:, 5:8].astype(float), n=nn.astype(float), uv=np.clip(a[:, 3:5] / (1 + (j.get('face', 1) - 1) * mesh['face'][o][:, None]), 0, 1).astype(float), G=g.astype(float), ix=re[ix].reshape(-1, 3), src=o, err=r['err']))
    return out

def areas(v, tri): return np.linalg.norm(np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]), axis=1) / 2
