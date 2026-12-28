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

AXIS = dict(pelvis='spine', spine='spine1', spine1='spine2', spine2='neck', neck='head', clavL='armL', armL='foreL', foreL='handL', clavR='armR', armR='foreR', foreR='handR', thighL='calfL', calfL='footL', thighR='calfR', calfR='footR')
def towards_bone(v, G, rig):
    """unit vector from a vertex to the axis of its main bone (0 for head, hands and feet)"""
    o = np.zeros_like(v); b = G.argmax(1)
    for i, j in AXIS.items():
        k = b == K.BI[i]; a, e = rig.wp[K.BI[i]], rig.wp[K.BI[j]]; d = e - a; t = np.clip((v[k] - a) @ d / (d @ d), 0, 1)[:, None]; q = a + t * d - v[k]; o[k] = q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9)
    return o

def ring(mask, tri, weld):
    """mask plus every triangle that touches it"""
    near = np.zeros(weld.max() + 1, bool); near[weld[tri[mask]].reshape(-1)] = True; return near[weld[tri]].any(1)

def parts(tri, weld):
    """connected pieces -> piece number per triangle"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    t = weld[tri]; n = weld.max() + 1; g = coo_matrix((np.ones(2 * len(t)), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (n, n)); return connected_components(g, False)[1][t[:, 0]]

def budgets(n, share, total, least):
    """triangles for connected pieces with n triangles each and their share of the visible area; pieces that would get fewer than `least` are left out (0)"""
    w = np.maximum(share, 1e-9) ** .75; b = np.zeros(len(n)); on = np.ones(len(n), bool); full = np.zeros(len(n), bool)
    for _ in range(50):
        free = on & ~full; b[:] = 0; b[full] = n[full]; b[free] = max(0, total - n[full].sum()) * w[free] / max(w[free].sum(), 1e-12); new = free & (b >= n)
        if new.any(): full |= new; continue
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
