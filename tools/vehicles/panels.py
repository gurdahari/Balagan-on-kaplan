"""Curves on the skin and trimmed panels (gap, flange, constrained triangulation, analytic normals)."""
from geom import *


class Skin:
    """helper bound to one implicit function"""
    def __init__(s, f, zf=1.36, zr=-1.36, yc=.55):
        s.f, s.zf, s.zr, s.yc = f, zf, zr, yc

    def pt(s, *q):
        """tagged points -> 3-D.  ('s',z,y) from the left, ('t',x,z) from above, ('f',x,y) from the front, ('r',x,y) from
        the rear, ('b',x,y) backwards from z=0 (rear wall of a cab), ('w',az,y) horizontal ray from the front axle, ('v',az,y) same from the rear axle, ('p',x,y,z) near point"""
        return np.array([s.one(a) for a in q])

    def one(s, a):
        k = a[0]
        if k == 's': return raycast(s.f, [[0, a[2], a[1]]], [[1., 0, 0]], 0, 2.2)[0]
        if k == 't': return raycast(s.f, [[a[1], .5, a[2]]], [[0, 1., 0]], 0, 4)[0]
        if k == 'f': return raycast(s.f, [[a[1], a[2], s.zf]], [[0, 0, 1.]], 0, 3)[0]
        if k == 'r': return raycast(s.f, [[a[1], a[2], s.zr]], [[0, 0, -1.]], 0, 3)[0]
        if k == 'b': return raycast(s.f, [[a[1], a[2], 0]], [[0, 0, -1.]], 0, 3)[0]
        if k in 'wv':
            t = radians(a[1]); g = 1 if k == 'w' else -1
            return raycast(s.f, [[0, a[2], s.zf if k == 'w' else s.zr]], [[sin(t), 0, g * cos(t)]], 0, 3)[0]
        if k == 'p': return newton(s.f, np.array([a[1:4]]))[0]
        if k == 'x': return np.array(a[1:4], float)
        raise KeyError(k)

    def curve(s, pts, step=.008, closed=False, corners=(), proj=True):
        P = np.array([q if isinstance(q, np.ndarray) else s.one(q) for q in pts])
        C = spline_pts(P, step, closed, corners)
        if closed: C = C[:-1]
        return newton(s.f, C, 5) if proj else C

    def flat(s, tag, pts, step=.008, closed=False, corners=()):
        """planar spline in one view, then cast onto the skin"""
        q = spline_pts(np.array(pts, float), step, closed, corners)
        if closed: q = q[:-1]
        return s.cast(tag, q)

    def cast(s, tag, q):
        q = np.asarray(q, float); o = 0 * q[:, 0]
        if tag == 's': return raycast(s.f, np.stack([o, q[:, 1], q[:, 0]], 1), [[1., 0, 0]], 0, 2.2)
        if tag == 't': return raycast(s.f, np.stack([q[:, 0], o + .5, q[:, 1]], 1), [[0, 1., 0]], 0, 4)
        if tag == 'f': return raycast(s.f, np.stack([q[:, 0], q[:, 1], o + s.zf], 1), [[0, 0, 1.]], 0, 3)
        if tag == 'r': return raycast(s.f, np.stack([q[:, 0], q[:, 1], o + s.zr], 1), [[0, 0, -1.]], 0, 3)
        raise KeyError(tag)


def nearest(C, p):
    return int(np.argmin(((C - np.asarray(p)) ** 2).sum(1)))


def cut(C, p, q):
    """part of polyline C from the point nearest p to the point nearest q (direction follows p->q)"""
    i, j = nearest(C, p), nearest(C, q)
    return C[i:j + 1] if i <= j else C[j:i + 1][::-1]


def cutloop(C, p, q, via=None):
    """same on a closed polyline; the arc is the one that contains 'via' (or the shorter one)"""
    n = len(C); i, j = nearest(C, p), nearest(C, q)
    A = np.vstack([C[i:], C[:j + 1]]) if j < i else C[i:j + 1]
    B = (np.vstack([C[j:], C[:i + 1]]) if i < j else C[j:i + 1])[::-1]
    if via is not None:
        v = np.asarray(via); return A if ((A - v) ** 2).sum(1).min() < ((B - v) ** 2).sum(1).min() else B
    return A if cumlen(A)[-1] < cumlen(B)[-1] else B


def isect2(A, B):
    """first crossing of two 2-D polylines -> (point, index on A, index on B)"""
    for i in range(len(A) - 1):
        a, d = A[i], A[i + 1] - A[i]; b, e = B[:-1], B[1:] - B[:-1]
        den = d[0] * e[:, 1] - d[1] * e[:, 0]; w = b - a
        with np.errstate(divide='ignore', invalid='ignore'):
            t = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / den; u = (w[:, 0] * d[1] - w[:, 1] * d[0]) / den
        k = np.flatnonzero((t >= -1e-9) & (t <= 1 + 1e-9) & (u >= -1e-9) & (u <= 1 + 1e-9))
        if len(k): return a + t[k[0]] * d, i, int(k[0])
    return None


FSTAT = []
STAT = []                                                                  # (triangles, repaired crossings) per panel, for tuning

# edge profiles: list of (depth below the skin, distance out of the panel, material or None = panel material)
PROF = {0: [], 1: [(.011, .0045, DARK)],                                  # V groove: both neighbours meet under the gap
        2: [(.020, .0030, DARK)],                                         # moving panel: a little deeper
        3: [(.026, -.002, None)],                                         # wheel arch lip
        4: [(.006, 0, None)],                                             # step down to a trim / glass
        5: [(.011, .0045, DARK), (.080, .010, None)],                     # door aperture
        6: [(.018, 0, None)], 7: [(.045, .004, DARK)], 8: [(.010, .0, DARK)], 9: [(.010, .018, None)]}


class Loop:
    """closed boundary: vertices P, per edge gap g and profile id fl (edge i runs from vertex i to i+1)"""
    def __init__(s, P, info=None, tol=.0019, maxlen=.16, corner=24, gap=.0024, prof=1, closed=True, must=()):
        P = np.asarray(P, float); n = len(P)
        # corners: turning angle measured over ~6 mm
        L = np.linalg.norm(P - np.roll(P, 1, 0), axis=1); P = P[L > 1e-5]; n = len(P)
        h = max(1, int(round(.006 / max(1e-4, cumlen(P)[-1] / n))))
        a = unit(P - np.roll(P, h, 0)); b = unit(np.roll(P, -h, 0) - P); ang = np.degrees(np.arccos(np.clip((a * b).sum(1), -1, 1)))
        pk = [i for i in range(n) if ang[i] > corner and ang[i] >= max(ang[(i + j) % n] for j in range(-h - 1, h + 2)) - 1e-9]
        cs = []
        for i in pk:
            if not cs or i - cs[-1] > h: cs.append(i)
        k0 = cs[0] if cs else 0
        P = np.roll(P, -k0, 0); cs = [(c - k0) % n for c in cs]; Pc = np.vstack([P, P[:1]])
        ix = simplify(Pc, tol, maxlen, keep=sorted(set(cs) | {int(np.argmin(((P - x) ** 2).sum(1))) for x in must}))
        s.dense, s.ix = Pc, ix; s.P = Pc[ix][:-1]; m = len(s.P)
        s.g = np.full(m, float(gap)); s.fl = np.full(m, int(prof))
        if info is not None:
            mid = (ix[:-1] + ix[1:]) // 2
            for i in range(m):
                r = info(Pc[mid[i]], Pc[ix[i]], Pc[ix[i + 1]])
                if r is not None: s.g[i], s.fl[i] = r

    def refine(s, f, tol=9.0, minlen=.018):
        """insert dense boundary points where the skin normal bends more than the vertex normals can follow"""
        if not hasattr(s, 'dense'): return s
        D, ix = s.dense, list(s.ix); g, fl = list(s.g), list(s.fl); N = normals(f, D); ct = cos(radians(tol))
        for _ in range(4):
            i2, g2, f2, ch = [], [], [], False
            for k in range(len(ix) - 1):
                a, b = ix[k], ix[k + 1]; i2.append(a); g2.append(g[k]); f2.append(fl[k])
                if b - a < 4 or np.linalg.norm(D[b] - D[a]) < 2 * minlen: continue
                m = (a + b) // 2; worst = min((unit(N[a] * (1 - t) + N[b] * t) @ N[int(round(a + (b - a) * t))], t) for t in (.25, .5, .75))
                if worst[0] < ct: i2.append(m); g2.append(g[k]); f2.append(fl[k]); ch = True
            i2.append(ix[-1]); ix, g, fl = i2, g2, f2
            if not ch: break
        s.ix = np.array(ix); s.P = D[s.ix][:-1]; s.g, s.fl = np.array(g, float), np.array(fl, int); return s

    def rev(s):
        s.P = s.P[::-1]; s.g = np.roll(s.g[::-1], -1); s.fl = np.roll(s.fl[::-1], -1); return s


def orient(L, f, chart):
    if poly_area(chart.to2(L.P)) < 0: L.rev()
    return L


def inset(L, f, ccw=True):
    """offset each boundary edge into the panel by its own gap (mitred), staying on the skin"""
    P = L.P; n = normals(f, P); e = unit(np.roll(P, -1, 0) - P); g = L.g
    m1 = unit(np.cross(n, np.roll(e, 1, 0))); m2 = unit(np.cross(n, e))
    if not ccw: m1, m2 = -m1, -m2
    d1, d2 = np.roll(g, 1), g
    c = np.clip((m1 * m2).sum(1), -.98, 1); det = 1 - c * c; par = det < .02
    a = (d1 - c * d2) / np.where(par, 1, det); b = (d2 - c * d1) / np.where(par, 1, det)
    o = a[:, None] * m1 + b[:, None] * m2
    o[par] = (m1 * d1[:, None] + m2 * d2[:, None])[par] / 2
    Q = P + o
    return (newton(f, Q, 3) if np.any(g > 0) else Q), n, m1, m2


def flange(me, Q, n, m1, m2, L, mat, sgn=1, prof=None, moff=0.0):
    """edge strips following PROF; normals are creased at corners"""
    k = len(Q); prof = prof or PROF; n0 = me.tris
    soft = (m1 * m2).sum(1) > .8; mm = unit(m1 + m2)
    for i in range(k):
        pr = prof[int(L.fl[i])]
        if not pr: continue
        j = (i + 1) % k
        wa = -(mm[i] if soft[i] else m2[i]); wb = -(mm[j] if soft[j] else m1[j])      # outwards (into the gap)
        ca = 1 / max(.5, -(wa @ m2[i])); cb = 1 / max(.5, -(wb @ m1[j]))
        a0, b0, da, oa = Q[i], Q[j], 0.0, 0.0
        for dp, out, mt in pr:
            a1 = Q[i] - n[i] * dp + wa * out * ca; b1 = Q[j] - n[j] * dp + wb * out * cb
            dd, do = dp - da, out - oa; l = sqrt(dd * dd + do * do)
            na, nb = unit(wa * dd + n[i] * do) if l else wa, unit(wb * dd + n[j] * do) if l else wb
            me.add([a0, b0, a1, b1], [na, nb, na, nb], [[0, 2, 1], [1, 2, 3]] if sgn > 0 else [[0, 1, 2], [1, 3, 2]], mat if mt is None else mt)
            a0, b0, da, oa = a1, b1, dp, out
    FSTAT.append(me.tris - n0)
    return me


def panel(me, f, chart, loop, holes=(), rows=(), mat=PAINT, fmat=None, dmin=.045, off=0.0, uvf=None, flip=False, classify=None, fill=None, dfill=.075, prof=None, on=None, tol=8.0, passes=0, minlen=.035):
    """triangulated trimmed patch.
    rows: 3-D polylines giving interior points (consecutive survivors become constrained edges)
    fill: (du, dv) grid of extra chart points where nothing else is near;  off: offset along the normal (+ outward)
    classify(P) -> material per triangle centre;  on: other implicit used for evaluating the surface"""
    fe = on or f
    if tol:
        for l in [loop] + list(holes): l.refine(fe, tol + 4)
    orient(loop, f, chart); H = [orient(h, f, chart) for h in holes]
    Q, n, m1, m2 = inset(loop, fe)
    B = [Q]; hs = []
    for h in H:
        q, hn, h1, h2 = inset(h, fe, ccw=False); hs.append((h, q, hn, h1, h2)); B.append(q)
    q2 = [chart.to2(b) for b in B]
    pts, lin = [], []; cnt = sum(len(b) for b in B)
    SA, SB = [np.vstack([q for q in q2])], [np.vstack([np.roll(q, -1, 0) for q in q2])]      # constraint segments so far
    def alive(r, r2, dm, seen):
        ok = inside(r2, q2[0])
        for h in q2[1:]: ok &= ~inside(r2, h)
        for b in B:
            if ok.any(): ok[ok] &= dist3(r[ok], b) > dm
        if seen and ok.any():
            t = np.vstack(seen); ok[ok] &= ((r[ok][:, None] - t[None]) ** 2).sum(2).min(1) > (dm if dm == dfill else .4 * dm) ** 2
        return ok
    seen = []
    ex = [r[0] for r in rows if isinstance(r, tuple) and len(r) == 3]            # (polyline, _, 'exact'): colour borders, cut off exactly at the panel edge
    if ex:
        from shapely.geometry import LineString as _LS, Polygon as _PG
        pg_ = _PG(q2[0], [h for h in q2[1:]]).buffer(0).buffer(-.003)
        for r in ex:
            w = _LS(chart.to2(np.asarray(r, float))).intersection(pg_)
            for pc in (w.geoms if hasattr(w, 'geoms') else [w]):
                if pc.is_empty or pc.geom_type != 'LineString' or pc.length < .012: continue
                c2 = np.array(pc.coords); c3 = chart.to3(c2); pts.extend(list(c3)); lin.append(list(range(cnt, cnt + len(c3)))); cnt += len(c3); seen.append(c3); SA.append(c2[:-1]); SB.append(c2[1:])
    for r in rows:
        if isinstance(r, tuple) and len(r) == 3: continue
        dm = dmin
        if isinstance(r, tuple): r, dm = r
        r = np.asarray(r, float)
        if len(r) == 0: continue
        bad = ~np.isfinite(r).all(1); r = np.where(bad[:, None], 0, r); r2 = chart.to2(r)
        ok = alive(r, r2, dm, seen) & ~bad; run = []; last = None; sa, sb = np.vstack(SA), np.vstack(SB); na, nb = [], []
        for i in range(len(r)):
            if ok[i]:
                if last is not None and crosses(r2[last], r2[i], sa, sb):
                    if len(run) > 1: lin.append(run)
                    run = []
                elif last is not None: na.append(r2[last]); nb.append(r2[i])
                pts.append(r[i]); run.append(cnt); cnt += 1; last = i
            else:
                if len(run) > 1: lin.append(run)
                run = []; last = None
        if len(run) > 1: lin.append(run)
        if na: SA.append(np.array(na)); SB.append(np.array(nb))
        if ok.any(): seen.append(r[ok])
    if fill is not None:
        lo, hi = q2[0].min(0), q2[0].max(0); nu, nv = [max(1, int(round((hi[i] - lo[i]) / fill[i]))) for i in (0, 1)]
        gu = lo[0] + (np.arange(nu) + .5) * (hi[0] - lo[0]) / nu; gv = lo[1] + (np.arange(nv) + .5) * (hi[1] - lo[1]) / nv
        for v in gv:
            q = np.stack([gu, 0 * gu + v], 1); ins = inside(q, q2[0])
            for h in q2[1:]: ins &= ~inside(q, h)
            q = q[ins]
            if len(q) == 0: continue
            r = chart.to3(q); ok = alive(r, chart.to2(r), dfill, seen)
            for x in r[ok]: pts.append(x); cnt += 1
            if ok.any(): seen.append(r[ok])
    X = np.array(pts).reshape(-1, 3); XQ = chart.to2(X) if len(X) else np.zeros((0, 2)); nb_ = sum(len(b) for b in B); n00 = 0
    ct = cos(radians(tol)) if tol else -1
    for it in range((passes if tol else 0) + 1):
        T, XX = tri2(q2[0], q2[1:], XQ if len(XQ) else None, lin, extra=True)
        V = np.vstack(B + [X] + ([chart.to3(XX)] if len(XX) else [])); V = newton(fe, V, 3); N = normals(fe, V)
        if it == 0: n00 = len(T)
        if not tol or it == passes: break
        Q2 = np.vstack(q2 + [XQ] + ([XX] if len(XX) else []))
        E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); E, cn = np.unique(E, axis=0, return_counts=True); E = E[cn == 2]
        L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); E = E[L > 2 * minlen]; L = L[L > 2 * minlen]
        if len(E) == 0: break
        mq = (Q2[E[:, 0]] + Q2[E[:, 1]]) / 2; mp = newton(fe, chart.to3(mq), 2); mn = normals(fe, mp)
        dv = (unit(N[E[:, 0]] + N[E[:, 1]]) * mn).sum(1); bad = np.flatnonzero(dv < ct); add = []
        for i in bad[np.argsort(dv[bad])]:
            if all(((mp[i] - mp[j]) ** 2).sum() > (.45 * max(L[i], .05)) ** 2 for j in add) and ((V - mp[i]) ** 2).sum(1).min() > (.8 * minlen) ** 2: add.append(i)
        if not add: break
        X = np.vstack([X, mp[add]]); XQ = np.vstack([XQ, mq[add]])
    STAT.append((n00, len(T)))
    if flip: T = T[:, ::-1]
    V = V + N * off; NN = -N if flip else N
    uv = uvf(V) if uvf else None
    if classify is None: me.add(V, NN, T, mat + LOCK, uv)                       # LOCK: the winding of a trimmed panel is known to be right
    else:
        c = np.asarray(classify(V[T].mean(1)))
        for k in np.unique(c): me.add(V, NN, T[c == k], int(k) + LOCK, uv)
    fm = mat if fmat is None else fmat
    if np.any(loop.fl > 0): flange(me, Q + n * off, n, m1, m2, loop, fm, 1, prof)
    for h, q, hn, h1, h2 in hs:
        if np.any(h.fl > 0): flange(me, q + hn * off, hn, h1, h2, h, fm, -1, prof)
    return V, NN, T


def dist3(P, B):
    """distance of points to closed 3-D polyline"""
    a = B; b = np.roll(B, -1, 0); d = b - a; L2 = np.maximum((d * d).sum(1), 1e-18)
    out = np.empty(len(P))
    for i in range(0, len(P), 400):
        p = P[i:i + 400]
        t = np.clip(((p[:, None] - a[None]) * d[None]).sum(2) / L2[None], 0, 1)
        out[i:i + 400] = np.sqrt(((p[:, None] - a[None] - t[..., None] * d[None]) ** 2).sum(2)).min(1)
    return out


def gapstrip(me, f, C, width=.016, depth=.011, mat=DARK, maxlen=.13, closed=False, tol=.0015):
    """dark bottom of a shut line"""
    C = np.asarray(C, float); i = simplify(C, tol, maxlen); P = C[i]
    n = normals(f, P); t = unit(np.gradient(P, axis=0)); m = unit(np.cross(n, t))
    A, B = P - n * depth + m * width / 2, P - n * depth - m * width / 2
    return grid(np.stack([A, B], 1), mat, np.stack([n, n], 1), flip=False, mesh=me)


def strip(me, A, B, mat, N=None, flip=False):
    """ruled surface between two polylines with equal counts"""
    return grid(np.stack([A, B], 1), mat, N, flip=flip, mesh=me)


def arows(chart, us, vlo, vhi, n, L0=.15, a0=14, swap=False, smooth_=1, nd=130, fr=None):
    """n rows between two chart curves, spaced so that every step covers the same amount of (length/L0 + bend/a0).
    Rows therefore follow creases, shoulders and lips.  swap: rows run along v instead of u.  -> list of 3-D polylines"""
    us = np.asarray(us, float); m = len(us); t = np.linspace(0, 1, nd)
    vlo, vhi = np.broadcast_to(vlo, us.shape), np.broadcast_to(vhi, us.shape)
    V = vlo[:, None] * (1 - t) + vhi[:, None] * t; U = np.repeat(us, nd)
    q = np.stack([V.ravel(), U], 1) if swap else np.stack([U, V.ravel()], 1)
    P = chart.to3(q); N = normals(chart.f, P); P = P.reshape(m, nd, 3); N = N.reshape(m, nd, 3)
    ds = np.linalg.norm(np.diff(P, axis=1), axis=2) / L0
    da = np.degrees(np.arccos(np.clip((N[:, 1:] * N[:, :-1]).sum(2), -1, 1))) / a0
    M = np.concatenate([np.zeros((m, 1)), np.cumsum(np.sqrt(ds ** 2 + da ** 2), 1)], 1); M /= M[:, -1:]
    tt = (np.arange(1, n + 1) / (n + 1)) if fr is None else np.asarray(fr)
    W = np.stack([np.interp(tt, M[i], t) for i in range(m)])                    # fraction per column, row
    for _ in range(smooth_):
        if m > 4: W[1:-1] = .25 * W[:-2] + .5 * W[1:-1] + .25 * W[2:]
    V = vlo[:, None] * (1 - W) + vhi[:, None] * W; k = W.shape[1]; U = np.repeat(us, k)
    P = chart.to3(np.stack([V.ravel(), U], 1) if swap else np.stack([U, V.ravel()], 1)).reshape(m, k, 3)
    return [P[:, j] for j in range(k)]


def acols(chart, u0, u1, v, n, L0=.14, a0=11, swap=False):
    """n abscissae between u0 and u1, denser where the skin bends along u (evaluated at height v)"""
    u = np.linspace(u0, u1, 240); w = np.broadcast_to(v(u) if callable(v) else v, u.shape)
    P = chart.to3(np.stack([w, u], 1) if swap else np.stack([u, w], 1)); N = normals(chart.f, P)
    M = np.concatenate([[0], np.cumsum(np.sqrt((seglen(P) / L0) ** 2 + (np.degrees(np.arccos(np.clip((N[1:] * N[:-1]).sum(1), -1, 1))) / a0) ** 2))])
    return np.interp(np.linspace(0, M[-1], n), M, u)
