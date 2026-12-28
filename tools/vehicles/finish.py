"""Finishing: baked ambient occlusion, low-poly LOD, mesh table with pivots."""
import bpy  # noqa: F401  (mathutils ships with bpy)
from carparts import *


def _bvh(meshes, wheels, ground=False, skip=()):
    from mathutils.bvhtree import BVHTree
    V, F, o = [], [], 0
    def occ(P, T):
        nonlocal o
        V.append(P); F.append(T + o); o += len(P)
    for k, m in meshes.items():
        if 'glass' in k or k.startswith(('lod', 'wheel')) or k in skip: continue
        P, N, U, M, T = m.arrays()
        if len(T): occ(P, T)
        if k == 'doorL' and 'doorR' not in meshes: occ(P * [-1, 1, 1], T)
    for w in wheels:
        n = w.get('mesh', 'wheel')
        if n not in meshes: continue
        P, N, U, M, T = meshes[n].arrays(); occ(P @ roty(0 if w['x'] >= 0 else pi).T + [w['x'], w['y'], w['z']], T)
    if ground: occ(np.array([[-9, 0, -14], [9, 0, -14], [9, 0, 14], [-9, 0, 14.]]), np.array([[0, 2, 1], [0, 3, 2]]))
    V, F = np.concatenate(V), np.concatenate(F)
    return BVHTree.FromPolygons([tuple(v) for v in V.tolist()], [tuple(t) for t in F.tolist()], all_triangles=True)


def orient(meshes, wheels=(), n=9, dist=.7, verbose=False):
    """back faces are culled in the game: turn every connected piece so that its front looks at the more open side"""
    rnd = np.random.default_rng(5); d = rnd.normal(size=(64, 3)); d = unit(d); flipped = {}
    MOVE = ('wheel', 'door', 'hood', 'trunk', 'steer', 'turret', 'rotor', 'tailrotor', 'basket', 'box', 'gate', 'flap', 'load')      # judged on their own; the rest with all of these removed
    mv = lambda k: k.startswith(MOVE); allb = _bvh(meshes, (), skip=[k for k in meshes if mv(k)]) if any(not mv(k) and 'glass' not in k for k in meshes) else None
    for k, m in meshes.items():
        if 'glass' in k or k == 'lod': continue
        P, N, U, M, T = m.arrays(); nt = len(T)
        if nt == 0: continue
        bv = _bvh({'x': m}, ()) if mv(k) else allb
        T = T.copy(); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ar = np.linalg.norm(g, axis=1); gn = g / np.maximum(ar, 1e-12)[:, None]
        # winding must agree with the shading normals first
        bad = (gn * N[T].mean(1)).sum(1) < -.05; T[bad] = T[bad][:, ::-1]; gn[bad] *= -1
        # connected pieces over consistently wound edges
        _, ids = np.unique(np.round(P * 4e3).astype(np.int64), axis=0, return_inverse=True); ids = ids.ravel(); I = ids[T]
        E = {}; par = np.arange(nt)
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for t, (a, b, c) in enumerate(I.tolist()):
            for e in ((a, b), (b, c), (c, a)): E.setdefault(e, []).append(t)
        for (a, b), ts in E.items():
            o = E.get((b, a))
            if o and a < b and len(ts) == 1 and len(o) == 1: par[find(ts[0])] = find(o[0])
        root = np.array([find(t) for t in range(nt)]); C = P[T].mean(1); vote = np.zeros(nt)
        big = np.zeros(nt); np.add.at(big, root, ar); sel = np.arange(nt)
        for t in sel.tolist():
            nn = gn[t]; v = 0.0; q = C[t]; i0 = (t * 7) % 40; W = d[i0:i0 + n]; W = np.where((W @ nn)[:, None] < 0, -W, W); W = unit(W + nn * .35)
            a_, b_ = tuple(q + nn * .0012), tuple(q - nn * .0012)
            for w in W.tolist():
                h = bv.ray_cast(a_, w, dist)[3]; v += dist if h is None else h
                h = bv.ray_cast(b_, (-w[0], -w[1], -w[2]), dist)[3]; v -= dist if h is None else h
            vote[t] = v / n / dist
        sm = np.zeros(nt); np.add.at(sm, root, vote * ar); fl = (sm[root] < -.02 * big[root]) & (M[T[:, 0]] != DECAL) & (M[T[:, 0]] < LOCK)
        if fl.any():
            T[fl] = T[fl][:, ::-1]; fv = np.unique(T[fl]); kv = np.unique(T[~fl]); both = np.intersect1d(fv, kv)
            if len(both):                                                         # split vertices used by both kinds
                mp = np.arange(len(P)); mp[both] = len(P) + np.arange(len(both)); T[fl] = mp[T[fl]]; P = np.vstack([P, P[both]]); N = np.vstack([N, N[both]]); U = np.vstack([U, U[both]]); M = np.concatenate([M, M[both]]); fv = np.unique(T[fl])
            N = N.copy(); N[fv] *= -1
        M = np.where(M >= LOCK, M - LOCK, M).astype(np.uint8); flipped[k] = int(fl.sum()); m.P, m.N, m.U, m.M, m.T, m.n = [P], [N], [U], [M], [T], len(P)
    if verbose: print('turned', {a: b for a, b in flipped.items() if b})
    return meshes


def unlock(meshes):
    for m in meshes.values(): P, N, U, M, T = m.arrays(); m.M = [np.where(M >= LOCK, M - LOCK, M).astype(np.uint8)]
    return meshes


def overlay(src, poly, mat, axis='side', uv=None, off=.0025, side=1, keep=(PAINT, PAINT2, WHITE), mesh=None, nmin=.35, box=None, read='front'):
    """livery that cannot z-fight or poke through: the triangles of src are clipped with a convex polygon in a projection plane and lifted by off.
    axis: 'side' (z, y) seen from +x (side=1) or -x (side=-1), 'top' (x, z), 'front' / 'rear' (x, y).
    uv: decal rectangle (u0, v0, u1, v1) mapped on the polygon's bounding box so that it reads correctly from outside"""
    P, N, U, M, T = src.arrays(); M = M % LOCK; me = mesh if mesh is not None else Mesh(); poly = np.array(poly, float)
    if poly_area(poly) < 0: poly = poly[::-1]
    a, b, n, sg = {'side': (2, 1, 0, side), 'top': (0, 2, 1, 1), 'front': (0, 1, 2, 1), 'rear': (0, 1, 2, -1)}[axis]
    q = P[:, [a, b]]; lo, hi = poly.min(0), poly.max(0); tq = q[T]; k = np.isin(M[T[:, 0]], keep) & (N[T].mean(1)[:, n] * sg > nmin) & (tq.max(1) > lo).all(1) & (tq.min(1) < hi).all(1)
    if box is not None: k &= ((P[T].mean(1) > np.array(box[0])) & (P[T].mean(1) < np.array(box[1]))).all(1)
    flipu = {'side': side > 0, 'top': read == 'rear', 'front': False, 'rear': True}[axis]; flipv = axis == 'top' and read == 'front'      # from +x forward (+z) is on the left
    for t in T[k]:
        V = np.c_[q[t], P[t], N[t]]
        for i in range(len(poly)):
            p0, d = poly[i], poly[(i + 1) % len(poly)] - poly[i]; s = d[0] * (V[:, 1] - p0[1]) - d[1] * (V[:, 0] - p0[0]); W = []
            for j in range(len(V)):
                e = (j + 1) % len(V)
                if s[j] >= 0: W.append(V[j])
                if (s[j] >= 0) != (s[e] >= 0): f = s[j] / (s[j] - s[e]); W.append(V[j] + (V[e] - V[j]) * f)
            V = np.array(W)
            if len(V) < 3: break
        if len(V) < 3: continue
        nn = unit(V[:, 5:8]); X = V[:, 2:5] + nn * off
        if uv is None: UV = None
        else:
            f = (V[:, :2] - lo) / (hi - lo); fu = 1 - f[:, 0] if flipu else f[:, 0]; fv = 1 - f[:, 1] if flipv else f[:, 1]; UV = np.stack([uv[0] + (uv[2] - uv[0]) * fu, uv[1] + (uv[3] - uv[1]) * fv], 1)
        me.add(X, nn, [[0, i, i + 1] for i in range(1, len(V) - 1)], mat + LOCK, UV)
    return me


def rect(c, w, h, slant=0.0):
    """rectangle / parallelogram around c in a projection plane"""
    x, y = c; return [(x - w / 2 - slant, y - h / 2), (x + w / 2 - slant, y - h / 2), (x + w / 2 + slant, y + h / 2), (x - w / 2 + slant, y + h / 2)]


def bake_ao(meshes, wheels=(), n=40, dist=.9, ground=True, strength=1.0, skip=(), only=None):
    """write ambient occlusion (0..1) into uv.x of every non-decal vertex. meshes: {name: Mesh}; glass does not occlude"""
    import bpy  # noqa
    bvh = _bvh(meshes, wheels, ground, skip)
    i = np.arange(n) + .5; ph = i * pi * (3 - sqrt(5)); r = np.sqrt(i / n); D = np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - i / n)], 1)      # cosine weighted
    for k, m in meshes.items():
        if only is not None and k not in only: continue
        if not m.tris: continue
        bv = _bvh({'x': m}, (), ground) if k == 'lod' else bvh; nr = 24 if k == 'lod' else n
        P, N, U, M, T = m.arrays()                                               # last: every call of arrays() replaces the mesh's own arrays, U must be the live one
        if 'glass' in k: U[M != DECAL] = (1, 0); continue
        if k.startswith('wheel'):
            U[M != DECAL] = (1, 0); rad = np.hypot(P[:, 1], P[:, 2]); R = rad.max(); xx = P[:, 0] / max(P[:, 0].max(), 1e-3)
            U[M != DECAL, 0] = np.clip(.25 + .75 * smooth(xx, -.2, .75), 0, 1)[M != DECAL]; continue
        key = np.concatenate([np.round(P / 2e-3), np.round(N * 8)], 1).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
        A = np.empty(len(idx))
        for j, q in enumerate(idx):
            nn = N[q]; p = P[q] + nn * .006; X = np.cross(nn, [0, 0, 1.] if abs(nn[2]) < .8 else [1., 0, 0]); X /= max(np.linalg.norm(X), 1e-9); Y = np.cross(nn, X); W = D[:, :1] * X + D[:, 1:2] * Y + D[:, 2:] * nn
            s = 0.0; pt_ = tuple(p)
            for d in W[::max(1, len(W) // nr)].tolist():
                h = bv.ray_cast(pt_, d, dist)[3]
                if h is not None: s += (1 - h / dist) ** .6
            A[j] = 1 - strength * s / len(W[::max(1, len(W) // nr)])
        A = np.clip(A[inv], 0, 1); dc = M == DECAL; U[~dc, 0] = A[~dc]; U[~dc, 1] = 0
        if dc.any(): U[dc, 0] = (np.floor(np.clip(np.round(U[dc, 0] * 65535), 0, 65535) / 8) * 8 + np.round(A[dc] * 7)) / 65535          # decals: AO in the 3 lowest bits of u (0.1 texel)
    return meshes


def lodwheel(me, w, n=10, face=METAL):
    r, h, rr = w['r'], w['w'] / 2, w['r'] * .70; o = Mesh()
    a = np.arange(n) / n * 2 * pi; c = np.stack([0 * a, np.cos(a), np.sin(a)], 1)
    T = c * r + [h * .82, 0, 0]; B = c * r - [h * .82, 0, 0]; S = c * rr + [h * .96, 0, 0]
    grid(np.stack([B, T], 0), RUBBER, np.stack([c, unit(c + [.5, 0, 0])], 0), closev=True, flip=True, mesh=o); grid(np.stack([T, S], 0), RUBBER, np.stack([unit(c + [.5, 0, 0]), np.broadcast_to([1., 0, 0], c.shape)], 0), closev=True, flip=True, mesh=o)
    o.add(S - [h * .12, 0, 0], unit(c * .35 + [1, 0, 0]), [[0, i, i + 1] for i in range(1, n - 1)], face)
    me.addm(o.moved((w['x'], w['y'], w['z']), roty(0 if w['x'] >= 0 else pi)))


def car_lod(c, extra=None):
    """one merged low-poly mesh from the same skin"""
    p, S, f, C = c.p, c.S, c.f, c.C; H = Mesh(); M = Mesh(); kw = dict(gap=0, prof=0, tol=.013, maxlen=.6, corner=30)
    dlo = c.side_poly(c.dlo.buffer(.012)); parts = [p[k] for k in ('wing', 'uni', 'doorF', 'doorR', 'bumperF', 'bumperR') if not p[k].is_empty]
    seal = c.side_poly(c.dlo.buffer(.03))
    U = biggest(unary_union([q.buffer(.006) for q in parts] + [seal]).buffer(-.006)); U = U.difference(unary_union([dlo] + [q for q in p['openF'].values()] + [q for q in p['openR'].values()]))
    dark = []
    if c.k.get('lodlip'):                                                        # large unpainted bumper areas
        for w, tag, sp in (('F', 'w', c.k['front']), ('R', 'v', c.k['rear'])):
            yl = Sp(sp['lip'], kind='pchip', hold=True); q = C.to2(c.L.curve([(tag, t, min(float(yl(t)), .72)) for t in np.linspace(0, 80, 24)])); q = q[np.argsort(q[:, 0])]; low = Polygon(np.vstack([q, [[q[-1, 0], -1.4], [q[0, 0], -1.4]]])).buffer(0)
            dark.append((biggest(p['bumper' + w].buffer(.004).intersection(low)), sp.get('lip_mat', DARK)))
        U = biggest(U.difference(unary_union([g for g, _ in dark])))
    ys = S.creases[0]['y']; us = np.concatenate([np.linspace(C.u0 + .12, -c.zf - .1, 5), np.linspace(-c.zf + .1, -c.zr - .1, 7), np.linspace(-c.zr + .1, C.u1 - .1, 5)]); z = np.clip(-us, c.zr - .8, c.zf + .7)
    rows = [(C.level(us, np.minimum(ys(z), 5)), .05), (C.level(us, ys(z) * .72), .07), (C.level(us, ys(z) * .45), .09)]
    top = C.to2(c.c['trunk']); i = int(len(top) * .30); q = np.stack([np.linspace(-c.zr + .15, -c.zr + .55, 3), np.interp(np.linspace(-c.zr + .15, -c.zr + .55, 3), top[:i, 0], top[:i, 1]) * .7 + .3 * C.to2(C.level(np.linspace(-c.zr + .15, -c.zr + .55, 3), 0 * np.ones(3) + float(ys(c.zr - .3))))[:, 1]], 1)
    rows.append((C.to3(q), .05))
    holes = [c.loop(Polygon(r.coords), **kw) for r in biggest(U).interiors]
    panel(H, f, C, c.loop(Polygon(biggest(U).exterior), **kw), holes, rows=rows, tol=0)
    panel(H, f, C, c.loop(dlo.buffer(.002), **kw), mat=GLASS, off=-.002, tol=0)
    for q, m in [(p['lampF'], HEAD), (p['lampR'], TAIL), (p['lampT'], TAIL)] + [(v, c.k[e]['open'][n].get('back', DARK)) for e, w in (('front', 'openF'), ('rear', 'openR')) for n, v in p[w].items()]:
        if q.is_empty: continue
        for g in (q.geoms if hasattr(q, 'geoms') else [q]):
            if g.area > .002: panel(H, c.lo, c.CL, c.loop(g.buffer(.004), chart=c.CL, **dict(kw, tol=.012)), mat=m, off=.0 if m == DARK else .002, tol=0)
    for g, m in dark: panel(H, f, C, c.loop(Polygon(biggest(g.buffer(.004)).exterior), **dict(kw, tol=.016)), [c.loop(Polygon(r.coords), **kw) for r in biggest(g.buffer(.004)).interiors], mat=m, tol=0)
    M.addm(H.both())
    # hood, boot, roof, screens
    T, TG = Top(c.lo), Top(c.gh, yin=.75); hf, hs_, hr = c.c['hood']; ringh = np.vstack([hf, hs_[1:], hr[1:]]); ringh = np.vstack([ringh, (ringh * [-1, 1, 1])[::-1][1:-1]])
    zt = np.linspace(hr[-1, 2] + .25, hf[0, 2] - .12, 3); rows = [(c.L.cast('t', np.stack([0 * zt + x, zt], 1)), .08) for x in (0, .45, -.45)]
    panel(M, c.lo, T, Loop(ringh, **kw), rows=rows, tol=0)
    for pg, m in ((c.rf, c.k.get('roof_mat', PAINT)), (c.ws, GLASS), (c.bl, GLASS)):
        if pg is None: continue
        b = pg.bounds; xm = .32; zz = -np.linspace(b[1], b[3], 4)[1:-1]; rows = [(TG.to3(np.stack([0 * zz + x, -zz], 1)), .08) for x in (0, xm, -xm)]
        panel(M, c.gh, TG, Loop(TG.to3(densify(ring(pg.buffer(.004)), .01)), **kw), rows=rows, mat=m, tol=0)
    c.lod_rear(M, kw)
    x = .60; y0, y1 = c.k.get('under', .185), .62; za, zb = min(c.zf + .62, float(S.zf(np.array([y0 + .03]))[0]) - .30), max(c.zr - .72, float(S.zr(np.array([y0 + .03]))[0]) + .30)                       # dark core visible through the arches
    box((0, (y0 + y1) / 2, (za + zb) / 2), (2 * x, y1 - y0, za - zb), DARK, 0, mesh=M, faces='xXyzZ')
    k = c.k['fit']; m = k['mirror']; q = np.array(m['c'], float); sz = m.get('size', (.205, .135, .115))
    for sx in (1, -1): M.addm(pt.superbox(q * [sx, 1, 1], sz, m.get('m', PAINT), 6, 2, (.6, .6)))
    if extra: extra(M)
    for w in c.meta['wheels']: lodwheel(M, w)
    return M


def table(c):
    """pivots, axes and opening angles (radians, positive = right-handed about the axis) of the moving parts"""
    k = c.k; d = k['doors']['front']; zf = max(q[0] for q in d); y = .62; x = c.lo_x(zf - .06, y)
    q = {'doorL': dict(pivot=[x - .055, y, zf - .065], axis=[0, 1, 0], open=-1.15), 'doorR': dict(pivot=[-(x - .055), y, zf - .065], axis=[0, 1, 0], open=1.15)}
    hr = c.c['hood'][2]; q['hood'] = dict(pivot=[0, float(hr[0, 1]) - .03, float(hr[0, 2]) + .02], axis=[1, 0, 0], open=-.95)
    t = k['rear'].get('hinge')
    if t is None: tk = c.c['trunk'][0]; t = [0, float(tk[1]) - .03, float(tk[2]) + .01]
    q['trunk'] = dict(pivot=t, axis=k['rear'].get('hinge_axis', [1, 0, 0]), open=k['rear'].get('open_angle', 1.15))
    for n, sg in (('bumperF', 1), ('bumperR', -1)):
        P = c.g[n].arrays()[0]; e = P[np.argmin(P[:, 2] * sg)]; q[n] = dict(pivot=[0, .55, float((P[:, 2] * sg).max() * sg - sg * .12)], axis=[0, 0, 1], mounts=[[abs(float(e[0])) - .02, .60, float(e[2])], [-abs(float(e[0])) + .02, .60, float(e[2])]])
    for a, b in (('doorL_glass', 'doorL'), ('doorR_glass', 'doorR'), ('trunk_glass', 'trunk')): q[a] = dict(q[b], parent=b)
    s = c.meta.get('steering')
    if s: q['steer'] = dict(pivot=[s['x'], s['y'], s['z']], axis=[0, round(sin(radians(s['tilt'])), 4), round(-cos(radians(s['tilt'])), 4)], open=0)
    return q
