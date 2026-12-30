"""Turns modelled items into game buffers: baked ambient occlusion, welding, quantising."""
import os, json
import numpy as np
from math import pi, sqrt
import numba as nb
from kit import *

UNIT = 1e-4                                                                       # metres per step of the Int16 positions
ITEMS, ALIAS = {}, {}


def item(name, mass, tags='', col='box', **meta):
    """decorator: registers f(o) that fills an Item. tags: words, col: collision shape, meta: more fields for the pack"""
    def deco(f): ITEMS[name] = dict(f=f, mass=mass, tags=tags.split(), col=col, meta=meta); return f
    return deco


def alias(name, of, turn=((1, 0, 0), 0), shift=(0, 0, 0), mass=None, tags=None, **meta):
    """the same model held in another way (costs no space in the pack): turned about an axis by degrees, then shifted. meta overrides fields of the first item"""
    a, d = turn; a = unit(a); q = np.r_[a * sin(radians(d) / 2), cos(radians(d) / 2)]; ALIAS[name] = dict(of=of, turn=q, shift=np.array(shift, float), meta={**({} if mass is None else dict(mass=mass)), **({} if tags is None else dict(tags=tags.split())), **meta})


CLIP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'clipfit.json')))   # how the motion clips hold their thing, seen from the fixed frame of the hand: turn q, shift d
def as_in(name, of, clip, pre=None, **k):
    """the same model the way a motion clip holds it (upright, front to +Z in the space of the clip). pre = (axis, degrees, middle): first turned about its middle, which comes to lie in the hand"""
    c = CLIP[clip]; q, d = np.array(c['q'], float), np.array(c['d'], float)
    if pre is not None:
        a, w, m = pre; a = unit(a); p = np.r_[a * sin(radians(w) / 2), cos(radians(w) / 2)]; d = d - qrot(q, qrot(p, np.array(m, float))); q = np.r_[q[3] * p[:3] + p[3] * q[:3] + np.cross(q[:3], p[:3]), q[3] * p[3] - q[:3] @ p[:3]]
    ALIAS[name] = dict(of=of, turn=q, shift=d, meta=dict(clip=clip, **k))


def qrot(q, v): v = np.asarray(v, float); t = 2 * np.cross(q[:3], v); return v + q[3] * t + np.cross(q[:3], t)


def lie(P):
    """how a thing comes to rest on the floor: quaternion that turns it there and the height of its origin above the floor"""
    from scipy.spatial import ConvexHull
    h = ConvexHull(P); c = P[h.simplices].mean(1); a = np.linalg.norm(np.cross(P[h.simplices[:, 1]] - P[h.simplices[:, 0]], P[h.simplices[:, 2]] - P[h.simplices[:, 0]]), axis=1); m = (c * a[:, None]).sum(0) / a.sum(); best = None
    for n, d in {tuple(np.round(e, 2)): (e[:3], e[3]) for e in h.equations}.values():
        on = P[h.vertices][np.abs(P[h.vertices] @ n + d) < max(.002, .01 * np.ptp(P, 0).max())]; x = unit(np.cross(n, [.31, .87, .39])); y = np.cross(n, x); q = np.stack([on @ x, on @ y], 1); g = np.array([m @ x, m @ y]); hgt = -(m @ n + d)
        if len(on) < 3: continue
        try: e = ConvexHull(q).equations
        except Exception: continue
        inside = -(e[:, :2] @ g + e[:, 2]).max()                                    # how far the centre is inside the area it stands on
        if inside > .02 * np.ptp(q, 0).max() and (best is None or hgt < best[0]): best = (hgt, n, d)
    if best is None: return [0, 0, 0, 1, float(-P[:, 1].min())]
    _, n, d = best; v = np.cross(n, [0, -1., 0]); w = 1 + n @ [0, -1., 0]; q = unit(np.r_[v, w]) if w > 1e-6 else np.array([1., 0, 0, 0]); return [*q, float(-d)]


class Item:
    def __init__(s, name, lo=False): s.name, s.lo, s.g, s.parts, s.meta, s.tip, s.grip2, s.ao, s.box, s.how = name, lo, [], {}, {}, None, None, .85, None, None
    def add(s, *g): s.g += list(g); return s
    def part(s, name, *g, pivot=(0, 0, 0), axis=(1, 0, 0), **k): s.parts[name] = (join(*g), dict(pivot=list(pivot), axis=list(axis), **k)); return s
    def hold(s, at, y=(0, 1, 0), z=(0, 0, 1)):
        """for things modelled as they stand on the floor (y = 0): the hand is at `at`, thumb along y, stretched fingers along z"""
        Y = unit(y); Z = np.array(z, float); Z = unit(Z - Y * (Z @ Y)); s.how = (np.stack([np.cross(Y, Z), Y, Z]), np.array(at, float)); return s
    def fit(s, clip):
        """modelled in the space of a motion clip (hand at the origin, +Y up the grip, +Z = forward of the person): turned so that it is right in the fixed frame of the hand"""
        c = CLIP[clip]; M = qrot(np.array(c['q']), np.eye(3)).T; s.how = (M, -M.T @ np.array(c['d'])); s.meta['clip'] = clip; s.lies = True; return s
    def finish(s):
        if s.how is None: return
        M, a = s.how; f = lambda p: (M @ (np.array(p, float) - a)).tolist(); s.g = [g.tf(M, -M @ a) for g in s.g if g is not None]
        for k, (g, m) in s.parts.items(): s.parts[k] = (g.tf(M, -M @ a), {**m, 'pivot': f(m['pivot']), 'axis': (M @ np.array(m['axis'], float)).tolist()})
        s.tip = f(s.tip) if s.tip is not None else None; s.grip2 = f(s.grip2) if s.grip2 is not None else None
        if s.box is not None: s.box = (f(s.box[0]), (np.abs(M) @ np.array(s.box[1], float)).tolist())
        if getattr(s, 'lies', False): return
        w = sqrt(max(0, 1 + np.trace(M))) / 2; R = M.T                             # rotation back to the standing pose
        if w > 1e-3: q = np.array([(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w])
        else: e, v = np.linalg.eigh((R + R.T) / 2); q = np.r_[v[:, -1], 0]
        s.meta.setdefault('stand', [*unit(q), float(a[1])])


@nb.njit(cache=True, fastmath=True, parallel=False)
def _ao(O, N, A, E1, E2, D, dmax):
    """fraction of the cosine weighted sky that is free, hits fade out with distance"""
    out = np.ones(len(O), np.float32); nt = len(A)
    for i in range(len(O)):
        n = N[i]
        if abs(n[2]) < .9: ux, uy, uz = -n[1], n[0], 0.
        else: ux, uy, uz = 0., -n[2], n[1]
        l = 1 / sqrt(ux * ux + uy * uy + uz * uz); ux *= l; uy *= l; uz *= l; vx = n[1] * uz - n[2] * uy; vy = n[2] * ux - n[0] * uz; vz = n[0] * uy - n[1] * ux; s = 0.
        ox, oy, oz = O[i, 0], O[i, 1], O[i, 2]
        for k in range(len(D)):
            dx = ux * D[k, 0] + vx * D[k, 1] + n[0] * D[k, 2]; dy = uy * D[k, 0] + vy * D[k, 1] + n[1] * D[k, 2]; dz = uz * D[k, 0] + vz * D[k, 1] + n[2] * D[k, 2]; best = dmax
            for t in range(nt):
                px = dy * E2[t, 2] - dz * E2[t, 1]; py = dz * E2[t, 0] - dx * E2[t, 2]; pz = dx * E2[t, 1] - dy * E2[t, 0]; det = E1[t, 0] * px + E1[t, 1] * py + E1[t, 2] * pz
                if det > -1e-15 and det < 1e-15: continue
                inv = 1 / det; tx = ox - A[t, 0]; ty = oy - A[t, 1]; tz = oz - A[t, 2]; u = (tx * px + ty * py + tz * pz) * inv
                if u < 0 or u > 1: continue
                qx = ty * E1[t, 2] - tz * E1[t, 1]; qy = tz * E1[t, 0] - tx * E1[t, 2]; qz = tx * E1[t, 1] - ty * E1[t, 0]; v = (dx * qx + dy * qy + dz * qz) * inv
                if v < 0 or u + v > 1: continue
                d = (E2[t, 0] * qx + E2[t, 1] * qy + E2[t, 2] * qz) * inv
                if d > 1e-5 and d < best: best = d
            s += 1 - best / dmax
        out[i] = 1 - s / len(D)
    return out


def rays(n):
    i = np.arange(n) + .5; ph = i * pi * (3 - sqrt(5)); r = np.sqrt(i / n); return np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - i / n)], 1)


def occlusion(g, N, k=56, dmax=None, occ=None):
    """ambient occlusion per corner of g; occ: other geometry that casts shade as well"""
    A = g.P[g.T]; ns = g.S.max() + 1; ctr = A.mean(1); ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) + 1e-12; w = np.zeros(ns); c = np.zeros((ns, 3)); p = np.zeros((ns, 3)); n = np.zeros((ns, 3))
    for j in range(3): np.add.at(w, g.S[:, j], ar); np.add.at(c, g.S[:, j], ctr * ar[:, None]); p[g.S[:, j]] = A[:, j]; n[g.S[:, j]] = N[:, j]
    use = w > 0; w[~use] = 1; c /= w[:, None]; lo, hi = g.bb; dg = np.linalg.norm(hi - lo); d = c - p; l = np.linalg.norm(d, axis=1); d *= np.minimum(.22, max(.012, .035 * dg) / np.maximum(l, 1e-9))[:, None]; d -= n * np.minimum((d * n).sum(1), 0)[:, None]; dmax = dmax or min(max(dg * .5, .03), .4)
    h = g if occ is None else join(g, occ); f = (h.M != GLASS) & (h.M != GLOW) & (h.A >= 0); B = h.P[h.T[f]]; o = p + d + n * max(2e-4, dg * 4e-4); out = np.ones(ns, np.float32); u = np.flatnonzero(use)
    out[u] = _ao(o[u], n[u], B[:, 0].copy(), (B[:, 1] - B[:, 0]).copy(), (B[:, 2] - B[:, 0]).copy(), rays(k), dmax); return out[g.S]


def block(g, N, ao, strength):
    """one contiguous range of vertices and triangles"""
    a = np.where((g.M == GLOW)[:, None] | (g.M == GLASS)[:, None], 1 - (1 - ao) * .25, ao); C = np.clip(g.C * (1 - strength * np.abs(g.A)[:, None] * (1 - a))[..., None], 0, 1); p = np.round(g.P[g.T] / UNIT).astype(np.int64); n = np.round(N * 127).astype(np.int64)
    u = np.clip(np.round(g.U * 65535), 0, 65535).astype(np.int64); u[~np.isin(g.M, (SHEET, LABEL, SCREEN))] = 0; K = np.concatenate([p, n, np.round(C * 255).astype(np.int64), np.repeat(g.M[:, None, None].astype(np.int64), 3, 1), u], 2).reshape(-1, 12)
    d = p.astype(float); ok = np.linalg.norm(np.cross(d[:, 1] - d[:, 0], d[:, 2] - d[:, 0]), axis=1) > .9; K = K.reshape(-1, 3, 12)[ok].reshape(-1, 12)
    if not len(K): return np.zeros((0, 12), np.int64), np.zeros(0, np.int64)
    V, inv = np.unique(K, axis=0, return_inverse=True); inv = inv.ravel(); first = np.full(len(V), len(inv)); np.minimum.at(first, inv, np.arange(len(inv))); o = np.argsort(first); r = np.empty(len(V), int); r[o] = np.arange(len(V)); return V[o], r[inv]


def compile_item(name, lo):
    """-> dict(p, n, c, m, uv, ix, g0, parts) of one level of detail"""
    d = ITEMS[name]; Q.lo = lo; o = Item(name, lo); d['f'](o); o.finish(); Q.lo = False; main = join(o.g); isg = main.M == GLASS; blocks = [(None, main.sel(~isg))] if (~isg).any() else []; gl = [(None, main.sel(isg))] if isg.any() else []
    pp = [(k, g) for k, (g, _) in o.parts.items()] if not lo else [(None, g) for g, _ in o.parts.values()]
    for k, g in pp:
        q = g.M == GLASS
        if q.all(): gl.insert(0, (k, g))
        elif q.any() and k is not None: raise ValueError(f'{name}.{k}: a part must be all glass or have none')
        else: blocks.append((k, g.sel(~q))); gl += [(None, g.sel(q))] if q.any() else []
    assert blocks or gl, name; al = blocks + gl; whole = join([g for _, g in al]); N = whole.normals(); ao = occlusion(whole, N, 40 if lo else 64); V, I, parts = [], [], {}; nv = ni = g0 = i = 0
    for q, (k, g) in enumerate(al):
        if q == len(blocks): g0 = ni
        t = len(g.T); v, ix = block(g, N[i:i + t], ao[i:i + t], o.ao); i += t; V.append(v); I.append(ix + nv)
        if k is not None: parts[k] = dict(v0=nv, nv=len(v), i0=ni, ni=len(ix), **o.parts[k][1])
        nv += len(v); ni += len(ix)
    g0 = g0 if gl else ni; V, I = np.concatenate(V), np.concatenate(I); assert nv < 65536 and np.abs(V[:, :3]).max() < 32768, name
    return dict(p=V[:, :3].astype(np.int16), n=V[:, 3:6].astype(np.int8), c=V[:, 6:9].astype(np.uint8), m=V[:, 9].astype(np.uint8), uv=V[:, 10:12].astype(np.uint16), ix=I.astype(np.uint16), g0=g0, parts=parts), o
