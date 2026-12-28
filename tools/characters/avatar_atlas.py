"""Texture atlas of one avatar: left half = body map, right half = head map with a magnified face, plus tightly packed hair / hat / gear islands."""
import numpy as np, cv2
from scipy import ndimage

def lin(c): return np.power(np.clip(c, 0, 1), 2.2).astype(np.float32)
def gam(c): return np.power(np.clip(c, 0, 1), 1 / 2.2)

class Affine:
    """source image coordinates (0..1, y down) -> atlas pixels: box at lo scaled by s (px per unit), optionally turned by 90 degrees"""
    def __init__(s, lo, size, sc, pos, rot=0): s.lo, s.size, s.sc, s.pos, s.rot = np.array(lo, float), np.array(size, float), np.array(sc, float), np.array(pos, float), rot
    def fwd(s, p):
        d = (p - s.lo) * s.sc
        if s.rot: d = np.stack([s.size[1] * s.sc[1] - d[..., 1], d[..., 0]], -1)
        return d + s.pos
    def inv(s, q):
        d = q - s.pos
        if s.rot: d = np.stack([d[..., 1], s.size[1] * s.sc[1] - d[..., 0]], -1)
        return d / s.sc + s.lo
    def extent(s): e = s.size * s.sc; return e[::-1] if s.rot else e
class Warp:
    """axis-aligned smooth magnification: density 1+a*gauss around a centre, used for the face; the neck (below y = neck) is squeezed"""
    def __init__(s, lo, size, px, pos, cen, wid, amp, neck=9., squeeze=.5):
        s.lo, s.size, s.px, s.pos = np.array(lo, float), np.array(size, float), np.array(px, float), np.array(pos, float); s.t = np.linspace(0, 1, 2049); s.f = []
        for k in range(2):
            x = s.lo[k] + s.t * s.size[k]; d = 1 + amp[k] * np.exp(-((x - cen[k]) / wid[k]) ** 2)
            if k: t = np.clip((x - neck + .04) / .08, 0, 1); d = d * (1 - squeeze * t * t * (3 - 2 * t))
            c = np.r_[0, np.cumsum((d[1:] + d[:-1]) / 2)]; s.f.append(c / c[-1])
    def fwd(s, p):
        u = (p - s.lo) / s.size; o = np.empty(u.shape)
        for k in range(2):
            y = np.interp(u[..., k], s.t, s.f[k]); y = np.where(u[..., k] < 0, u[..., k] * s.f[k][1] * 2048, np.where(u[..., k] > 1, 1 + (u[..., k] - 1) * (1 - s.f[k][-2]) * 2048, y)); o[..., k] = y * s.px[k]
        return o + s.pos
    def inv(s, q):
        d = (q - s.pos) / s.px; o = np.empty(d.shape)
        for k in range(2):
            y = np.interp(d[..., k], s.f[k], s.t); y = np.where(d[..., k] < 0, d[..., k] / (s.f[k][1] * 2048), np.where(d[..., k] > 1, 1 + (d[..., k] - 1) / ((1 - s.f[k][-2]) * 2048), y)); o[..., k] = y
        return o * s.size + s.lo
    def extent(s): return s.px
    rot = 0

def poly_mask(tris, H, W, ss=1):
    """tris [N,3,2] in pixels -> coverage mask at ss times the resolution"""
    m = np.zeros((H * ss, W * ss), np.uint8); q = np.round(tris * ss * 16 - 8).astype(np.int32)
    for t in q: cv2.fillConvexPoly(m, t, 1, cv2.LINE_8, 4)
    return m

def pack(items, W, H, occ=None, cell=2, gap=1):
    """bitmap packing.  items: list of (tris in px at scale 1 around 0, w, h).  -> list of (x, y, rot) or None when it does not fit"""
    gw, gh = W // cell, H // cell; O = np.zeros((gh, gw), np.float32) if occ is None else occ.copy(); out = [None] * len(items)
    for i in sorted(range(len(items)), key=lambda k: -items[k][1] * items[k][2]):
        tr, w, h = items[i]; best = None
        for rot in (0, 1):
            t = tr if not rot else np.stack([h - tr[..., 1], tr[..., 0]], -1); ww, hh = (w, h) if not rot else (h, w)
            cw, ch = int(np.ceil(ww / cell)) + 2 * gap, int(np.ceil(hh / cell)) + 2 * gap
            if cw > gw or ch > gh: continue
            m = np.zeros((ch, cw), np.uint8); q = np.round((t / cell + gap) * 16 - 8).astype(np.int32)
            for a in q: cv2.fillConvexPoly(m, a, 1, cv2.LINE_8, 4); cv2.polylines(m, [a], True, 1, 1, cv2.LINE_8, 4)
            m = cv2.dilate(m, np.ones((2 * gap + 1, 2 * gap + 1), np.uint8)).astype(np.float32)
            r = cv2.matchTemplate(O, m, cv2.TM_CCORR); ys, xs = np.where(r < .5)
            if len(ys):
                k = np.argmin(ys * 1.0 + xs * .35); c = ys[k] * 1.0 + xs[k] * .35 + (ch if ch < cw else ch) * .5
                if best is None or c < best[0]: best = (c, xs[k], ys[k], rot, m)
        if best is None: return None, None
        _, x, y, rot, m = best; O[y:y + m.shape[0], x:x + m.shape[1]] = np.maximum(O[y:y + m.shape[0], x:x + m.shape[1]], m); out[i] = ((x + gap) * cell, (y + gap) * cell, rot)
    return out, O

def render(places, W, H, ss=4, margin=4, normals=False):
    """places: dicts(map, tris [N,3,2] image coords, img float RGB(A) linear, hair) -> colour [H,W,3], alpha (hair cut-out, 1 elsewhere), weight, owner"""
    acc = np.zeros((H, W, 3), np.float64); wsum = np.zeros((H, W)); hal = np.zeros((H, W)); hcov = np.zeros((H, W)); own = np.full((H, W), -1, int); cov = np.zeros((H, W)); core = np.zeros((H, W))
    for pi, p in enumerate(places):
        q = p['map'].fwd(p['tris']); lo = np.maximum(np.floor(q.min((0, 1)) - margin - 1), 0).astype(int); hi = np.minimum(np.ceil(q.max((0, 1)) + margin + 1), [W, H]).astype(int); w, h = hi - lo
        if w < 1 or h < 1: continue
        m = poly_mask(q - lo, h, w, ss); inner = m.copy(); k = 2 * margin * ss + 1; m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        gx, gy = np.meshgrid((np.arange(w * ss) + .5) / ss + lo[0], (np.arange(h * ss) + .5) / ss + lo[1]); s = p['map'].inv(np.stack([gx, gy], -1)); im = p['img']; sh, sw = im.shape[:2]
        c = cv2.remap(im, (s[..., 0] * sw - .5).astype(np.float32), (s[..., 1] * sh - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if normals and p['map'].rot: c = np.stack([c[..., 1], -c[..., 0], c[..., 2]], -1)                       # x right, y up, turned with the piece
        rd = lambda a: a.reshape(h, ss, w, ss, -1).mean((1, 3))
        S = np.s_[lo[1]:hi[1], lo[0]:hi[0]]
        if p.get('hair'):
            a = c[..., 3] * inner; wt = a + 1e-6 * m; al = rd(a)[..., 0]; hal[S] = np.maximum(hal[S], al); ci = rd(inner.astype(np.float32))[..., 0]; hcov[S] = np.maximum(hcov[S], ci)
        else: wt = inner.astype(np.float32); ci = rd(wt)[..., 0]                                       # outside the island the source can be black: the free space is filled from the edges below
        rw = rd(wt)[..., 0]; new = rd(c[..., :3] * wt[..., None])
        # texels claimed by two islands: the one that really covers the texel wins, margins never overwrite
        cur = cov[S]; take = ci > cur + 1e-6; free = (wsum[S] <= 1e-9) & (rw > 0); t = take | free
        acc[S][t] = new[t]; wsum[S][t] = rw[t]; own[S][t] = pi; cov[S][t] = np.maximum(cur, ci)[t]
    ok = wsum > 1e-9; col = np.zeros((H, W, 3)); col[ok] = acc[ok] / wsum[ok][:, None]
    strong = ok & ((wsum > .02) | (hcov == 0)); ind = ndimage.distance_transform_edt(~strong, return_distances=False, return_indices=True); col = col[ind[0], ind[1]]
    o2 = own.copy(); ind = ndimage.distance_transform_edt(own < 0, return_distances=False, return_indices=True); o2 = own[ind[0], ind[1]]
    return col, hal, hcov, o2

def binarise(a, zone):
    """soft hair coverage -> 1.0 where kept, below the 0.35 cut-out threshold elsewhere, keeping the total hair area"""
    v = np.sort(a[zone])[::-1]; n = int(round(v.sum() * 1.06)); t = np.clip(v[min(n, len(v) - 1)] if len(v) else .5, .28, .62); on = a >= t
    return np.where(on, 1.0, np.clip(a / t, 0, 1) * .27), t
