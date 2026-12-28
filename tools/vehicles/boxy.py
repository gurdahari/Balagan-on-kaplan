"""Vans, buses, truck cabs, trains: one smooth implicit skin per vehicle, divided by a tree of features.

node = dict(name, kind, outline..., mesh=..., mat=..., kids=[...]).  Outlines: view='s' (z, y) | 'f' (x, y) | 'r' (x, y) polygons with
rounded corners (r), or curve=[tagged points] (see panels.Skin), or band=(z0, z1, y0, y1) following the skin.
kinds: shell, shut (panel with shut line), door (separate mesh with inner side), part (separate mesh), trim (flush area of another material),
press (field pressed inwards by depth), window, lamp, open (grille), hole.   mesh names ending with * get L / R appended;  split=True keeps a shut line on the centre plane
Everything is modelled on the left half; side='L' / 'R' limits a feature to one half."""
from carparts import *
import decals


class BoxShape:
    def __init__(s, **k):
        g = k.get; S = lambda n, d=None, **a: Sp(k.get(n, d), **a)
        s.zf, s.zr = S('zf'), S('zr'); s.bf, s.br = S('bowf', [(0, 0), (1, 0.)]), S('bowr', [(0, 0), (1, 0.)]); s.wm = S('wm', hold=True); s.si = S('side'); s.roof = S('roof'); s.fl = S('floor', hold=True)
        s.crown = g('crown', .03); s.rf, s.rr, s.rt, s.rb = S('rf', hold=True), S('rr', hold=True), S('rt', hold=True), g('rb', .04); s.p = g('p', 2.3)
        s.creases = [dict(c, y=Sp(c['y'], hold=True), a=Sp(c['a'], kind='pchip', hold=True)) for c in g('creases', [])]; s.archs = g('archs', []); s.pads = g('pads', []); s.wy = S('wtaper', [(0, 1.0)]) if 'wtaper' in k else None

    def W(s, y, z):
        w = s.wm(z) - s.si(y)
        for c in s.creases:
            t = y - c['y'](z); w = w + c['a'](z) * np.exp(-sabs(t, c.get('e', .006)) / np.where(t > 0, c['up'], c['dn']))
        for q in s.archs:
            d = np.hypot(z - q['z'], y - q['y']); w = w + q['a'] * (1 - smooth(d, q['r0'], q['r1']))
        for q in s.pads:                                                        # pressed fields: rounded rectangle, a < 0 = recessed
            w = w + q['a'] * (1 - smooth(np.abs(z - q['z']) - q['w'], 0, q.get('s', .03))) * (1 - smooth(np.abs(y - q['y']) - q['h'], 0, q.get('s', .03)))
        return w

    def f(s, P):
        P = np.asarray(P, float); x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; e = 1e-3
        fr = (z - s.zf(y) + s.bf(x)) / np.sqrt(1 + ((s.zf(y + e) - s.zf(y - e)) / (2 * e)) ** 2); re = (-z + s.zr(y) + s.br(x)) / np.sqrt(1 + ((s.zr(y + e) - s.zr(y - e)) / (2 * e)) ** 2)
        g = comb(x - s.W(y, z), fr, s.rf(y), s.p); g = comb(g, re, s.rr(y), s.p); g = comb(g, y - s.roof(z) + s.crown * x * x, s.rt(z), s.p); return comb(g, s.fl(z) - y, s.rb, 2.)


PRESS = .018                                                                # width of the slope around a pressed field
OUT = {'press': (0, 'press'), 'shut': (.0026, 1), 'door': (.0026, 5), 'part': (.0024, 1), 'window': (0, 4), 'lamp': (.0016, 4), 'open': (0, 7), 'hole': (0, 3)}      # edge of the parent around a kid
OWN = {'shut': (.0026, 1), 'door': (.0026, 2), 'part': (.0024, 2)}


class Boxy:
    def __init__(s, spec, only=None):
        s.k = k = spec; s.S = k['shape'] if hasattr(k['shape'], 'f') else BoxShape(**k['shape']); s.f = s.lo = s.gh = s.S.f; s.zf, s.zr = k['axis']; s.yc = k.get('yc', 1.0); s.g = defaultdict(Mesh); s.meta = {}; s.log = []
        s.K = s.L = Skin(s.f, s.zf, s.zr, s.yc); s.C = s.CL = Cap(s.f, s.yc, s.zf, s.zr, k.get('R', 1.0), 8.0); s.T = Top(s.f, yin=k.get('ytop', 1.5), yout=6.0); s.gate = False; s.lite = False
        s.half = sbox(s.C.u0, -9, s.C.u1, 9); s.frame(); s.rows()

    # ------------------------------------------------ outline of the shell: hem below, roof line above
    def crest(s, us, elev, n=240):
        """highest chart line where the skin normal still points less than elev degrees upwards"""
        v0, v1 = .0, s.C.R * 1.545; V = np.linspace(v0, v1, n); q = np.stack([np.repeat(us, n), np.tile(V, len(us))], 1); N = normals(s.f, s.C.to3(q))[:, 1].reshape(len(us), n); t = sin(radians(elev)); r = []
        for i in range(len(us)): j = np.flatnonzero(N[i] < t); r.append(V[j[-1]] if len(j) else v0)
        r = np.array(r); v1 = max(v1, r.max())
        for _ in range(3): r[1:-1] = .25 * r[:-2] + .5 * r[1:-1] + .25 * r[2:]
        return s.C.to3(np.stack([us, r], 1))

    def frame(s):
        C, k = s.C, s.k; us = np.linspace(C.u0, C.u1, 260); s.hem = Sp(k['hem'], kind='pchip', hold=True)
        s.RL = s.crest(us, k.get('roof_elev', 55)); zc = np.clip(-us, s.zr - .5, s.zf + .5); s.BL = C.level(us, s.hem(zc)); s.RL[0, 0] = s.RL[-1, 0] = 0; s.BL[0, 0] = s.BL[-1, 0] = 0
        a, b = C.to2(s.BL), C.to2(s.RL); a[0, 0] = b[0, 0] = C.u0; a[-1, 0] = b[-1, 0] = C.u1; s.band = Polygon(np.vstack([a, b[::-1]])).buffer(0); s.bandin = Polygon(np.vstack([a + [0, 1e-4], b[::-1] - [0, 1e-4]])).buffer(0)      # inset only below and above
        s.archp = {w: s.chart2(Polygon(densify(s.arch(w)))) for w in 'FR' if 'arch' + w in k}

    def rows(s):
        k, C = s.k, s.C; n = k.get('ncol', 30); ym = k.get('ymid', 1.0); us = acols(C, C.u0 + .06, C.u1 - .06, lambda u: C.to2(C.level(u, 0 * u + ym))[:, 1], n, L0=k.get('L0', .45), a0=13)
        bl, rl = C.to2(s.BL), C.to2(s.RL); s.us = us; s.R = [(r, .045) for r in arows(C, us, np.interp(us, bl[:, 0], bl[:, 1]), np.interp(us, rl[:, 0], rl[:, 1]), k.get('nrow', 9), L0=k.get('LV', .40), a0=13)]
        ue = np.linspace(C.u0 + .05, C.u1 - .05, k.get('nedge', 26)); s.R = [(s.crest(ue, a, 140), .02) for a in k.get('edges', (18, 38))] + s.R
        zz = np.linspace(s.zr - .6, s.zf + .6, 44); cr = []
        for c in s.S.creases:
            for o, d in ((0, .010), (c['up'] * .9, .014), (-c['dn'] * .35, .03)):
                q = np.stack([zz, c['y'](zz) + o], 1); u = [s.uz(z, y) for z, y in q]; cr.append((C.level(np.array(u), q[:, 1]), d))
        for w in 'FR':
            if 'arch' + w in k:
                for gr in k.get('arch_rows', (.035, .085, .15)): a = s.arch(w, gr, 17)[1:-1]; a = a[a[:, 1] > .12]; cr.append((s.K.cast('s', a), .022))
        s.ul = lu = acols(C, C.u0 + .10, C.u1 - .10, lambda u: C.to2(C.level(u, 0 * u + ym))[:, 1], k.get('lodcols', 13), L0=1.1, a0=24); s.Rl = [(C.level(lu, 0 * lu + y), .07) for y in k.get('lodrows', (.95, 1.75))]
        co = s.corners(); s.R = co + [(s.clear(q), d) for q, d in cr] + [(s.clear(q), d) if d == .045 else (q, d) for q, d in s.R]
        for L in k.get('lines', ()):                                             # colour borders [(z, y)..]: exact constraint rows
            q = np.array(L, float); mid = resample(q, step=k.get('line_step', .16)); u = np.array([s.uz(z, y) for z, y in mid]); u = np.concatenate([np.arange(C.u0 + (.0005 if not k.get('line_ext') else -.004), u[0] - .02, .12), u, np.arange(u[-1] + .08, C.u1, .12) if mid[-1, 0] < s.zr + .2 and len(q) <= 3 else [C.u1 + .004] if k.get('line_ext') else []]); n0 = len(u); y = np.interp(np.arange(n0), np.arange(n0), 0 * u)
            z = np.array([-a if -s.zf < a < -s.zr else 0 for a in u]); y = np.concatenate([np.full(int((u < s.uz(*mid[0]) - 1e-6).sum()), mid[0, 1]), mid[:, 1]]); y = np.concatenate([y, np.full(n0 - len(y), mid[-1, 1])]); s.R.insert(0, (C.level(u, y), 0, 'exact')); s.Rl.insert(0, (C.level(u[::2], y[::2]), 0, 'exact'))
        for q in k.get('xlines', ()): q = s.K.curve(q, step=.2, proj=True); s.R.insert(0, (q, 0, 'exact')); s.Rl.insert(0, (q[::2], 0, 'exact'))      # further colour borders: tagged points on the skin
        for zc in k.get('cuts', ()):                                             # joints across the whole section (used to divide long vehicles into meshes)
            v = np.linspace(np.interp(-zc, bl[:, 0], bl[:, 1]) - .06, np.interp(-zc, rl[:, 0], rl[:, 1]) + .06, 16); q = C.to3(np.stack([0 * v - zc, v], 1)); s.R.insert(0, (q, 0, 'exact')); s.Rl.insert(0, (q[::5], 0, 'exact'))
        for y in k.get('levels', ()): s.R.insert(0, (C.level(np.linspace(C.u0 + .03, C.u1 - .03, 40), 0 * np.linspace(0, 1, 40) + y), .012))

    def corners(s):
        """body corners: vertical polylines where the skin has turned by a given angle; other rows keep out of the corner (clear), so that the shading interpolates cleanly"""
        C, k = s.C, s.k; o = []; s.cz = []; y0, y1 = float(s.BL[:, 1].min()) + .03, float(s.RL[:, 1].max()); ys = np.arange(y0, y1, k.get('corner_step', .16)); ym = k.get('ymid', 1.0)
        for a, b, zc, rev in ((C.u0 + .01, -s.zf + .45, s.zf, True), (-s.zr - .45, C.u1 - .01, s.zr, False)):
            U = np.linspace(a, b, 220); V = U[::-1] if rev else U
            def turn(y): P = C.level(V, 0 * V + y); N = normals(s.f, P); return P, np.maximum.accumulate(np.degrees(np.arctan2(np.abs(N[:, 2]), N[:, 0])))
            P, g = turn(ym); L = cumlen(P); at = lambda q: np.interp(q, g, L); n = int(np.clip(round((at(74) - at(12)) / .07) + 1, 3, 6)); az = np.linspace(12, 76, n); pol = {q: [] for q in az}
            yy = ys if not s.S.creases else np.unique(np.round(np.concatenate([[y for y in ys if min(abs(y - float(c['y'](zc)) - d) for c in s.S.creases for d in (0, c['up'] * .9, -c['dn'] * .35)) > .035], [float(c['y'](zc)) + d for c in s.S.creases for d in (0, c['up'] * .9, -c['dn'] * .35)]]), 4)); R_ = []
            for y in yy:
                P, g = turn(y); row = []
                for q in az:
                    j = int(np.searchsorted(g, q)); X = None
                    if 0 < j < len(g): t = (q - g[j - 1]) / max(g[j] - g[j - 1], 1e-9); u = V[j - 1] + (V[j] - V[j - 1]) * t; X = C.level(np.array([u]), np.array([y])); row.append(u)
                    else: row.append(np.nan)
                    pol[q].append(X[0] if X is not None and abs(normals(s.f, X)[0, 1]) < .75 else [np.nan] * 3)
                R_.append((row[0], row[-1]))
            R_ = np.array(R_); ok = ~np.isnan(R_).any(1); s.cz.append((yy[ok], R_[ok].min(1), R_[ok].max(1))) if ok.sum() > 2 else None
            o += [(np.array(v), .012) for v in pol.values()]
        return o

    def clear(s, P):
        """remove the points of a row that lie inside a corner"""
        P = np.array(P, float); q = s.C.to2(P); r = 99 * np.ones(len(P)); w = ~np.isnan(P[:, 0]); n = np.zeros((len(P), 3)); n[w] = normals(s.f, P[w])
        for y, a, b in s.cz: i = w & (P[:, 1] > y[0] - .05) & (P[:, 1] < y[-1] + .05) & (q[:, 0] > np.interp(P[:, 1], y, a) - .015) & (q[:, 0] < np.interp(P[:, 1], y, b) + .015) & (np.abs(n[:, 1]) < .7); P[i] = np.nan
        return P

    def uz(s, z, y=.8):
        """chart abscissa of the point of the side at length z, height y"""
        if s.zr <= z <= s.zf: return -z
        P = raycast(s.f, [[0, y, z]], [[1., 0, 0]], 0, 3); return float(s.C.to2(P)[0, 0]) if P[0, 0] > .02 else (s.C.u0 + .02 if z > 0 else s.C.u1 - .02)

    def arch(s, w, grow=0.0, n=44):
        q = s.k['arch' + w]; zc = q['z']; yc = q['y']; p = q.get('p', 2.0); t = np.linspace(0, pi, n); c, sn = np.cos(t), np.sin(t)
        A = np.stack([zc + (q['a'] + grow) * np.sign(c) * np.abs(c) ** (2 / p), yc + (q['b'] + grow) * sn ** (2 / p)], 1); return np.vstack([[[A[0, 0], -.1]], A, [[A[-1, 0], -.1]]])

    def chart2(s, poly, tag='s'):
        q = densify(ring(poly), .02); q[:, 1] = np.maximum(q[:, 1], .05); return Polygon(s.C.to2(s.K.cast(tag, q))).buffer(0)

    def outline(s, n):
        if 'P' in n: return n['P']
        if 'curve' in n: P = Polygon(s.C.to2(s.K.curve(n['curve'], closed=True, corners=n.get('c', ())))).buffer(0)
        elif 'band' in n:                                                        # between two heights, from u0 to u1 (abscissa given as z or ('w'|'v', azimuth))
            a, b, y0, y1 = n['band']; ua = lambda q: {'F': s.C.u0, 'R': s.C.u1}[q] if isinstance(q, str) else s.uz(q, n.get('yb', .7)) if not isinstance(q, tuple) else (-s.zf - radians(90 - q[1]) * s.C.R if q[0] == 'w' else -s.zr + radians(90 - q[1]) * s.C.R)
            u = np.linspace(ua(a), ua(b), 70); z = np.clip(-u, s.zr - .5, s.zf + .5); y0, y1 = [Sp(y, hold=True)(z) if isinstance(y, list) else 0 * z + y for y in (y0, y1)]
            P = Polygon(np.vstack([s.C.to2(s.C.level(u, y0)), s.C.to2(s.C.level(u, y1))[::-1]])).buffer(0)
        else:
            q = soften(Polygon(n['pts']).buffer(0), n.get('r', .04)) if n.get('r', .04) else Polygon(n['pts']); P = s.chart2(biggest(q), n['view'])
        return biggest(P.intersection(s.half).intersection(s.bandin if n['kind'] not in ('part',) else s.band))

    # ------------------------------------------------ panels
    def near(s, geom, tol=.004):
        g = geom.boundary; return lambda P: g.distance(Point(*s.C.to2(P[None])[0])) < tol

    def rl(s, coords, rules, gap=0, prof=0, **kw):
        P = s.C.to3(densify(np.array(coords)[:-1] if np.allclose(coords[0], coords[-1]) else np.array(coords), .012))
        if s.k.get('line_ext'):                                                  # a vertex exactly where a colour border meets the edge of the panel
            rg = LineString(coords); X = [rg.intersection(LineString(s.C.to2(r[0]))) for r in (s.Rl if s.lite else s.R) if len(r) == 3]; X = [q.coords[0] for x in X for q in getattr(x, 'geoms', [x]) if q.geom_type == 'Point' and not q.is_empty]
            if X:
                X = s.C.to3(np.array(X)); kw['must'] = X
                for x in X: P[np.argmin(((P - x) ** 2).sum(1))] = x
        def info(m, a, b):
            for t, g, p in rules:
                if t(m): return g, (9 if p == 'press' else p)
        if s.lite: kw = dict(tol=s.k.get('lodtol', .014), maxlen=1.2 * max(1, s.k.get('lodtol', .014) / .014), corner=30); return Loop(P, None, gap=0, prof=0, **kw)
        return Loop(P, info, gap=gap, prof=prof, **{**dict(tol=s.k.get('tol', .0022), maxlen=s.k.get('maxlen', .30)), **kw})

    def node(s, n, sd, mir):
        """build one node and its kids; sd = 'L' / 'R', mir: mirror the result to the right side"""
        k = s.k; pg = n['P']; kids = [c for c in n.get('kids', []) if c.get('side', 'B') in ('B', sd)]
        if s.lite:
            def flat(cs, m):
                for c in cs:
                    if c.get('side', 'B') not in ('B', sd) or c.get('lod') is False: continue
                    if c['kind'] in ('shut', 'door', 'press', 'part', 'trim') and c.get('mat', PAINT) == m: yield from flat(c.get('kids', []), m)
                    else: yield c
            kids = list(flat(n.get('kids', []), n.get('mat', PAINT)))
        for c in kids: c['P'] = s.outline(c)
        if s.lite: kids = [c for c in kids if c['P'].area > k.get('lodmin', .012)]
        cut = unary_union([c['P'].buffer(2e-5) for c in kids if c['kind'] != 'flush'] + list(s.archp.values())); reg = pg.difference(cut); W = Mesh(); arch = [s.near(a, .003) for a in s.archp.values()]
        rules = ([] if n.get('split') else [(lambda P: abs(P[0]) < .0015, 0, 0)]) + [(a, 0, 3) for a in arch] + [(s.near(c['P']), *OUT[c['kind']]) for c in kids if c['kind'] in OUT] + ([(s.near(pg), *OWN[n['kind']])] if n['kind'] in OWN else [])
        hem = LineString(s.C.to2(s.BL)); rfl = LineString(s.C.to2(s.RL)); rules += [(lambda P: hem.distance(Point(*s.C.to2(P[None])[0])) < .004, 0, 6), (lambda P: rfl.distance(Point(*s.C.to2(P[None])[0])) < .004, .0012, 1)]
        cl = n.get('classify') or k.get('classify'); cl2 = (lambda P: cl(P, sd)) if cl else None; mat = n.get('mat', PAINT)
        for q in (reg.geoms if hasattr(reg, 'geoms') else [reg]):
            if q.area < (.0012 if not s.lite else .01): continue
            rows = s.R if not s.lite else s.Rl
            panel(W, s.f, s.C, s.rl(q.exterior.coords, rules), [s.rl(r.coords, rules) for r in q.interiors if Polygon(r).area > (0 if not s.lite else .004)], rows=rows, mat=mat, classify=cl2 if mat == PAINT else None, fill=n.get('fill', k.get('fill', (.26, .24))) if not s.lite else None, dfill=.13, tol=8 if not s.lite else 0, dmin=.05 if not s.lite else .16)
        dst = n.get('mesh', 'body'); dst = dst[:-1] + sd if dst.endswith('*') else dst
        if s.lite: dst = 'lod'
        s.put(dst, W, sd, mir)
        for c in kids: getattr(s, 'k_' + c['kind'])(c, sd, mir, dst)
        if n['kind'] == 'door' and not s.lite: s.doorinner(n, sd, mir, dst, kids)

    def put(s, dst, W, sd, mir):
        s.g[dst].addm(W if sd == 'L' else W.mirrored())

    def k_shut(s, c, sd, mir, dst): c.setdefault('mesh', dst); s.node(c, sd, mir)
    k_door = k_part = k_trim = k_shut
    def k_hole(s, c, sd, mir, dst): pass

    def k_press(s, c, sd, mir, dst):
        d = c.get('depth', .010); W = Mesh(); cl = s.k.get('classify')
        if s.lite: panel(W, s.f, s.C, s.rl(c['P'].buffer(.003).exterior.coords, []), mat=c.get('mat', PAINT), tol=0); s.put('lod', W, sd, mir); return
        P = biggest(c['P'].buffer(-PRESS)); kids = [k for k in c.get('kids', []) if k.get('side', 'B') in ('B', sd)]
        for k in kids: k['P'] = s.outline(k).intersection(P)
        reg = biggest(P.difference(unary_union([k['P'].buffer(2e-5) for k in kids]))) if kids else P; rules = [(s.near(k['P']), *OUT[k['kind']]) for k in kids if k['kind'] in OUT]
        panel(W, s.f, s.C, s.rl(reg.exterior.coords, []), [s.rl(r.coords, rules) for r in reg.interiors], rows=s.R, mat=c.get('mat', PAINT), off=-d, fill=s.k.get('fill', (.26, .24)), dfill=.13); s.put(dst, W, sd, mir)
        for k in kids: k.setdefault('off', -d - .003); getattr(s, 'k_' + k['kind'])(k, sd, mir, dst)

    def k_window(s, c, sd, mir, dst):
        P = c['P']; b = c.get('frit', .030); M, G = Mesh(), Mesh(); kw = dict(tol=s.k.get('wtol', .004), maxlen=s.k.get('wlen', .5))
        if s.lite: panel(M, s.f, s.C, s.rl(P.buffer(.004).exterior.coords, []), mat=GLASS, tol=0); s.put('lod', M, sd, mir); return
        from shapely.affinity import scale as _sc
        ctr = c.get('centre', False); full = P.union(_sc(P, -1, 1, origin=(s.C.u0 if P.centroid.x < 0 or s.zf > 0 and P.bounds[0] < s.C.u0 + .1 else s.C.u1, 0))).buffer(1e-5) if ctr else P
        inn = full.buffer(-b); parts = [q for q in (inn.geoms if hasattr(inn, 'geoms') else [inn]) if q.area > .002]
        strips = [s.chart2(sbox(x[0] - x[1], .05, x[0] + x[1], 5)).intersection(inn.buffer(.004)) for x in c.get('posts', ())] if c.get('strip') else []      # one long pane, posts painted on it
        for q in strips: panel(M, s.f, s.C, s.rl(biggest(q).exterior.coords, [], **kw), mat=c.get('fritm', DARK), off=c.get('off', -.003) + .001, tol=0)
        for x in c.get('posts', ()) if not strips else ():                        # dark posts between panes (z of the centre, half width)
            a = s.chart2(sbox(x[0] - x[1], .05, x[0] + x[1], 5)); parts = [g for q in parts for g in ((lambda d: d.geoms if hasattr(d, 'geoms') else [d])(q.difference(a)))]
        parts = [soften(q, c.get('ri', .025)) for q in parts if q.area > .002]; parts = [biggest(q.intersection(s.half)) for q in parts] if ctr else [biggest(q) for q in parts]
        ho = [s.rl(q.exterior.coords, [], **kw) for q in parts]; off = c.get('off', -.003)
        ringp = P.difference(unary_union(parts)); 
        for q in (ringp.geoms if hasattr(ringp, 'geoms') else [ringp]):
            if q.area > 1e-4: panel(M, s.f, s.C, s.rl(q.exterior.coords, [], **kw), [s.rl(r.coords, [], **kw) for r in q.interiors], mat=c.get('fritm', DARK), off=off, tol=0)
        for q in parts: panel(G, s.f, s.C, s.rl(q.buffer(.001).exterior.coords, [], **kw), mat=c.get('gm', GLASS), off=off - .001, fill=c.get('gfill', (.45, .45)), dfill=c.get('gd', .2), tol=0)
        s.put(dst, M, sd, mir); s.put((dst + '_glass') if dst != 'body' else 'glass', G, sd, mir) if c.get('gm', GLASS) == GLASS else s.put(dst, G, sd, mir)

    def k_lamp(s, c, sd, mir, dst):
        P = c['P']; lens = c.get('lens', HEAD); M, G = Mesh(), Mesh()
        if s.lite:
            if P.area > .006: panel(M, s.f, s.C, s.rl(P.buffer(.003).exterior.coords, []), mat=lens, off=.002, tol=0); s.put('lod', M, sd, mir)
            return
        pk = bowl(M, s, P, c.get('depth', .045), c.get('shrink', .86), chart=s.C); c['pk'] = pk
        panel(G, s.f, s.C, s.rl(P.exterior.coords, [], gap=.0016), mat=lens, off=-.001, fill=(.12, .08), dfill=.05)
        for r in c.get('drl', []): pk.ribbon(M, r['path'], r['w'], r.get('d', .014), r.get('m', lens), n=r.get('n', 8), vert=r.get('vert', False), side=r.get('side'))
        hl = [pk.at(.5, .5, .0)]
        for m in c.get('mods', []): q = pk.at(m['s'], m['t'], m.get('d', .022)); hl = [q]; module(M, q, np.array([m.get('yaw', .1), 0, 1.0]) * [1, 1, 1 if c.get('front', lens == HEAD) else -1], m.get('w', .05), m.get('h', .045), m.get('dep', .03), m.get('m', HEAD))
        if c.get('meta'): s.meta.setdefault(c['meta'], []).append(hl[0] * [1 if sd == 'L' else -1, 1, 1])
        s.put(dst, M, sd, mir); s.put((dst + '_glass') if dst != 'body' else 'glass', G, sd, mir)

    def k_open(s, c, sd, mir, dst):
        P = c['P']; M = Mesh(); ctr = P.bounds[0] < s.C.u0 + .004
        if s.lite: panel(M, s.f, s.C, s.rl(P.buffer(.003).exterior.coords, []), mat=DARK, off=.0, tol=0); s.put('lod', M, sd, mir); return
        pk = Pocket(s.C, P); bp = biggest(biggest(P.buffer(.022)).intersection(s.half.buffer(1e-3)))
        panel(M, s.f, s.C, s.rl(bp.exterior.coords, [], tol=.006, maxlen=.5), mat=c.get('back', DARK), off=-c.get('depth', .042), tol=0)
        for b in c.get('bars', []): pk.slat(M, b['t'], 0 if ctr else b.get('s0', .02), b.get('s1', .985), b.get('m', DARK), b.get('d', .012), b.get('h', .012), b.get('dep', .026), b.get('n', 6))
        for b in c.get('vbars', []): tube(pk.at(np.array([b['s']] * 2), np.array([.02, .98]), b.get('d', .014)), b.get('r', .004), b.get('m', DARK), 4, caps=False, mesh=M)
        for m in c.get('mods', []): q = pk.at(m['s'], m['t'], m.get('d', .02)); module(M, q, np.array([m.get('yaw', .1), 0, 1.0]) * [1, 1, 1 if c.get('front', True) else -1], m.get('w', .05), m.get('h', .045), .03, m.get('m', HEAD))
        s.put(dst, M, sd, mir)

    # ------------------------------------------------ inner sides
    def doorinner(s, n, sd, mir, dst, kids):
        """card + edge of a hinged door (n['pts'] in the side view)"""
        th = n.get('thick', .055); m = Mesh(); C = s.C; pg = n['P']; w = [c['P'].buffer(-.012) for c in kids if c['kind'] == 'window']; inn = biggest(pg.buffer(-.018)); card = inn.difference(unary_union(w)) if w else inn; kw = dict(tol=.008, maxlen=s.k.get('wlen', .5))
        for q in (card.geoms if hasattr(card, 'geoms') else [card]):
            if q.area > .002: panel(m, s.f, C, s.rl(q.exterior.coords, [], **kw), [s.rl(r.coords, [], **kw) for r in q.interiors], mat=n.get('cardm', INTER), off=-th, flip=True, tol=0, fill=(.4, .4))
        for ww in w:                                                             # reveal between the glass and the card
            for q in (ww.geoms if hasattr(ww, 'geoms') else [ww]): L = s.rl(q.exterior.coords, [], **kw).P; N = normals(s.f, L); grid(np.stack([np.vstack([L, L[:1]]) - np.vstack([N, N[:1]]) * .006, np.vstack([L, L[:1]]) - np.vstack([N, N[:1]]) * th], 1), INTER, mesh=m)
        A = s.rl(biggest(pg.buffer(-.003)).exterior.coords, [], tol=.006, maxlen=max(.6, s.k.get('wlen', .5))).P; r2 = inn.exterior; q2 = C.to2(A); B = C.to3(np.array([r2.interpolate(r2.project(Point(*a))).coords[0] for a in q2])); nA, nB = normals(s.f, A), normals(s.f, B); A = A - nA * .016; B = B - nB * th
        grid(np.stack([np.vstack([A, A[:1]]), np.vstack([B, B[:1]])], 1), n.get('mat', PAINT), mesh=m); s.put(dst, m, sd, mir)

    def lining(s, z0, z1, y0, y1, windows, sd, th=.06, mat=INTER, mesh='body'):
        """inner side wall between z0 and z1 with holes for the windows (chart polygons)"""
        R = s.chart2(sbox(z0, y0, z1, y1)).difference(unary_union([w.buffer(-.012) for w in windows]) if windows else Polygon()); m = Mesh(); kw = dict(tol=.010, maxlen=max(1.0, s.k.get('wlen', .5)))
        for q in (R.geoms if hasattr(R, 'geoms') else [R]):
            if q.area > .004: panel(m, s.f, s.C, s.rl(q.exterior.coords, [], **kw), [s.rl(r.coords, [], **kw) for r in q.interiors], mat=mat, off=-th, flip=True, tol=0)
        s.put(mesh, m, sd, False)

    def roofpanel(s, mat=PAINT, holes=()):
        T, RL = s.T, s.RL; L = np.vstack([RL, (RL * [-1, 1, 1])[::-1][1:-1]]); ends = [RL[-1, 2] + .12, *[z + d for z in s.k.get('cuts', ()) for d in (-.10, .10)], RL[0, 2] - .12]; nn = s.k.get('roof_n', 12) if not s.lite else 3
        rows = [(T.to3(np.stack([0 * z + x, -z], 1)), .08) for a, b in zip(ends[::2], ends[1::2]) for z in [np.linspace(a, b, max(2, int(round(nn * (b - a) / (ends[-1] - ends[0])))) if len(ends) > 2 else nn)] for x in (s.k.get('roof_x', (0, .35, -.35, .7, -.7)) if not s.lite else (0,))]
        for zc in (*s.k.get('cuts', ()), *s.k.get('roof_cuts', ())): x = np.array([-1.3, *sorted({*s.k.get('roof_x', (0, .35, -.35, .7, -.7)), 1.0, -1.0}), 1.3]) if not s.lite else np.linspace(-1.3, 1.3, 5); rows.insert(0, (T.to3(np.stack([x, 0 * x - zc], 1)), 0, 'exact'))
        lp = Loop(L, None, tol=s.k.get('roof_tol', .0022) if not s.lite else .014, maxlen=s.k.get('roof_len', .35) if not s.lite else max(1.5, s.k.get('roof_len', .35)), gap=.0012 if not s.lite else 0, prof=1 if not s.lite else 0)
        panel(s.g['body' if not s.lite else 'lod'], s.f, T, lp, rows=rows, mat=mat, tol=0, classify=s.k.get('roof_classify'))

    def underbody(s, y0, xs=.90, xi=.52, m=DARK):
        """closed floor: follows the lower edge of the skin all around, wheel boxes left out"""
        g = s.g['body'] if not s.lite else s.g['lod']; k = s.k; B = s.BL[simplify(s.BL, .012 if not s.lite else .05, 2.5)]; xi = k.get('wheel_xi', xi)
        F = Polygon(np.vstack([B[:, [0, 2]], (B[:, [0, 2]] * [-1, 1])[::-1][1:-1]])).buffer(0).buffer(-.006); bx = [sbox(sg * xi if sg > 0 else -3, k['arch' + w]['z'] - k['arch' + w]['a'] - .012, 3 if sg > 0 else sg * xi, k['arch' + w]['z'] + k['arch' + w]['a'] + .012) for w in 'FR' if 'arch' + w in k for sg in (1, -1)]
        R = biggest(F.difference(unary_union(bx))); I = biggest(R.buffer(-.07, join_style=2)); q = ring(I); T = tri2(q); P = np.stack([q[:, 0], 0 * q[:, 0] + y0, q[:, 1]], 1); nn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T[nn[:, 1] > 0] = T[nn[:, 1] > 0][:, ::-1]; g.add(P, [0, -1, 0], T, m + LOCK)
        o = ring(R); ib = I.exterior; c = np.array([ib.interpolate(ib.project(Point(*a))).coords[0] for a in o]); edge = F.exterior; hy = np.array([float(s.hem(z)) + .012 if edge.distance(Point(x, z)) < .01 else y0 + .10 for x, z in o])
        A = np.stack([o[:, 0], hy, o[:, 1]], 1); C_ = np.stack([c[:, 0], 0 * hy + y0, c[:, 1]], 1); G = grid(np.stack([np.vstack([A, A[:1]]), np.vstack([C_, C_[:1]])], 1), m); g.addm(facing(G, (0, -200, 0)))

    def housings(s, xi=.52):
        M = Mesh()
        for w in 'FR':
            if 'arch' + w not in s.k: continue
            A = s.arch(w, .010, 13)[1:-1]; A = np.vstack([[A[0] - [0, .14]], A, [A[-1] - [0, .14]]]); xo = np.array([s.lo_x(z, max(y, float(s.hem(z)) + .02)) for z, y in A]) - .022
            O = np.stack([xo, A[:, 1], A[:, 0]], 1); I = np.stack([0 * xo + xi, A[:, 1], A[:, 0]], 1); grid(np.stack([O, I], 1), DARK, flip=False, mesh=M); q = I.copy(); T = tri2(np.stack([-q[:, 2], q[:, 1]], 1)); M.add(q, [1, 0, 0], T, DARK + LOCK)
        s.g['body' if not s.lite else 'lod'].addm(M.both())

    def lo_x(s, z, y): return raycast(s.f, [[0, y, z]], [[1., 0, 0]], 0, 3)[0, 0]

    # ------------------------------------------------ run
    def skin(s, tree):
        sided = any(c.get('side', 'B') != 'B' for c in walk(tree)) or s.k.get('sided', False)
        for sd in 'LR':
            root = dict(name='shell', kind='shell', P=s.band, kids=copytree(tree)); s.node(root, sd, False); s.tree = getattr(s, 'tree', {}); s.tree[sd] = root

    def lod(s, tree, extra=None):
        g0 = s.g; s.g = defaultdict(Mesh); s.lite = True; m0 = dict(s.meta)
        C = s.C; b = C.to2(s.BL); b[0, 0], b[-1, 0] = C.u0, C.u1; vt = C.R * (pi / 2 - .002); band = Polygon(np.vstack([b, [[C.u1, vt], [C.u0, vt]]])).buffer(0); r0 = s.Rl
        ue = s.ul; s.Rl = [(s.crest(ue, a, 140), .05) for a in s.k.get('lodcrest', (24, 66))] + r0
        for sd in 'LR': s.node(dict(name='shell', kind='shell', P=band, kids=copytree(tree)), sd, False)
        s.Rl = r0; s.underbody(s.k['under'])
        import finish
        M = s.g['lod']
        if extra: extra(M)
        for w in s.meta['wheels'] if s.k.get('lodwheels', True) else (): finish.lodwheel(M, w, face=s.k.get('lodface', METAL))
        s.g = g0; s.lite = False; s.meta = m0; s.g['lod'] = M; return M


def walk(t):
    for c in t: yield c; yield from walk(c.get('kids', []))


def copytree(t): return [dict(c, kids=copytree(c.get('kids', []))) for c in t]


# ================================================================ interior and fittings shared by vans, trucks and buses
def cabin(M, hip, floor, x1, zd, dash_h=.86, seats=((1, .50),), wall=None, screen=True, mats=(SEAT, INTER), wheel=True, tilt=32, cluster=None, scr=None):
    """dashboard, floor, seats.  hip = driver's hip point, zd = front end of the dashboard (z), x1 = half width inside.  returns (steer mesh, steering meta, seat list)"""
    x, y, z = hip; hw = x1; zf = z + .52; top = y + dash_h - .50
    prof = np.array([(zd, top - .02), (zd - .16, top + .020), (zf + .10, top + .035), (zf + .015, top + .010), (zf, top - .05), (zf + .03, top - .20), (zf + .14, top - .30), (zf + .20, floor + .22), (zd - .02, floor + .10)]); xs = np.array([-hw, -hw * .93, -.12, x - .24, x - .19, x + .19, x + .24, hw * .97, hw])
    P = np.array([[(a, b[1] + (.050 if j in (1, 2, 3) and x - .20 < a < x + .20 else 0) - (.02 if i in (0, len(xs) - 1) and j < 5 else 0), b[0] - (.02 if j in (3, 4) and x - .20 < a < x + .20 else 0)) for i, a in enumerate(xs)] for j, b in enumerate(prof)])
    T = grid(P, INTER, flip=True); pp, nn, uu, mm, tt = T.arrays(); facet(pp, tt, INTER, 38, M)
    zc = zf - .022; st = Mesh(); sm = None
    if wheel:
        c = np.array([x, y + .38, z + .375]) if tilt < 35 else np.array([x, y + .33, z + .40]); st = pt.steering(.195 if tilt < 35 else .225, tilt).moved(c); sm = dict(x=float(c[0]), y=float(c[1]), z=float(c[2]), tilt=tilt); tube([c + [0, -.02, .03], [x, top - .10, zf + .10]], .035, INTER, 6, mesh=M)
        n = unit(np.array([0, .30, -1.])); b = np.array([0, 1, .30]); pt.quad(M, (x, top + .038, zf - .012), (-.150, 0, 0), unit(b) * .046, DECAL + LOCK, decals.uv('cluster') if cluster is None else cluster)
        for dx in (-.10, .03): box((x + dx, floor + .16, zf + .10), (.07, .09, .025), RUBBER, 0, R=rotx(-.5), mesh=M, faces='zyYxX')
    if screen: pt.quad(M, (0.0, top - .055, zf - .012), (-.125, 0, 0), (0, .075, .012), DECAL + LOCK, decals.uv('screen') if scr is None else scr); box((0, top - .055, zf + .006), (.27, .17, .03), DARK, .006, mesh=M, faces='xXyYz')
    for a in (-hw + .12, -.24, .24, hw - .12): box((a, top - .015, zf - .008), (.13, .048, .02), DARK, 0, mesh=M, faces='zxXyY')
    r = []
    for sx, w in seats: h = (sx * x if abs(sx) == 1 else sx, y, z); M.addm(pt.seat(w=w, cush=.48, back=.62, recline=14, hip=h, mats=mats)); r.append(h); box((h[0], (floor + y - .22) / 2, z - .02), (w * .72, y - .22 - floor, .40), DARK, 0, mesh=M, faces='xXzZ')
    F = np.array([[(-hw, floor, a), (hw, floor, a)] for a in (z - .55, zd - .05)]); grid(F, INTER + LOCK, flip=False, mesh=M)
    if wall is not None: box((0, (floor + wall[1]) / 2, wall[0]), (2 * hw, wall[1] - floor, .03), wall[2] if len(wall) > 2 else INTER, 0, mesh=M, faces='zZ')
    return st, sm, r


def bigmirror(foot, c, size=(.20, .32, .12), m=DARK, arms=((0, .10), (0, -.12))):
    """truck / van mirror on tubes for the left side"""
    M = Mesh(); f, c = np.array(foot, float), np.array(c, float); M.addm(pt.superbox((0, 0, 0), size, m, 10, 6, (.45, .35), cutz=-size[2] * .22)); P = [(-.40, -.44), (.40, -.44), (.40, .44), (-.40, .44)]
    M.add([(a * size[0], b * size[1], -size[2] * .222) for a, b in P], [0, 0, -1], [[0, 2, 1], [0, 3, 2]], CHROME + LOCK); o = M.moved(c, roty(.08))
    for a, b in arms: tube([f + [0, b * .6, a], (f + c) / 2 + [0, b, .03], c + [-size[0] * .30, b, .01]], .012, DARK, 5, mesh=o)
    return o


def truckwheel(R=.50, w=.30, rr=.286, n=28, face=METAL, dual=False, deep=False):
    """steel disc wheel with ten nuts; deep = concave rear wheel, dual adds the inner tyre"""
    me = Mesh(); h = w / 2; pt.tyre(me, R, w, rr, n); pt.rim(me, w, rr, n, lipm=face); xf = h * .80; r1 = rr - .016
    if deep: pr = [(xf - .09, r1 + .008), (xf - .17, r1 - .02), (xf - .18, .12), (xf - .10, .115), (xf - .04, .085), (xf - .03, 0)]
    else: pr = [(xf - .10, r1 + .008), (xf - .055, r1 - .03), (xf - .012, r1 * .66), (xf - .012, .13), (xf + .030, .110), (xf + .045, .070), (xf + .048, 0)]
    revolve(pr, [face + LOCK] * (len(pr) - 1), n, crease=35, mesh=me); nx = xf - (.18 if deep else .012)
    for i in range(10): a = 2 * pi * (i + .5) / 10; revolve([(nx - .002, .017), (nx + .026, .015), (nx + .028, 0)], CHROME, 5, c=(0, .152 * cos(a), .152 * sin(a)), mesh=me)
    for i in range(8): a = 2 * pi * i / 8; q = np.arange(8) / 8 * 2 * pi; xh = nx + (.004 if deep else -.020); me.add(np.stack([0 * q + xh, (r1 * .82) * cos(a) + .020 * np.cos(q), (r1 * .82) * sin(a) + .020 * np.sin(q)], 1), [1, 0, 0], [[0, k, k + 1] for k in range(1, 7)], DARK + LOCK)
    if dual:
        D = Mesh(); pt.tyre(D, R, w, rr, 20, True); me.addm(D.moved((-w * 1.12, 0, 0)))
    return me


def finishbox(c, tree, inf, parts=None, lod_extra=None, mirror_door=True, ao=True, extra_meta=None):
    """orientation, LOD, metadata, occlusion"""
    import finish, registry
    g = c.g; finish.orient(g, c.meta['wheels'], verbose=True); g['lod'] = c.lod(tree, lod_extra); finish.unlock(g)
    for m in g.values(): m.weld()
    meta = registry.base_meta(c.meta, g, inf, [k for k, q in (parts or {}).items() if q.get('optional')]); meta['wheelbase'] = c.k['wb']
    if extra_meta: meta.update(extra_meta)
    if ao:
        opt = [k for k, q in (parts or {}).items() if q.get('optional') or q.pop('alone', False)]; finish.bake_ao(g, c.meta['wheels'], n=32, skip=opt, only=[k for k in g if k not in opt])
        for k in opt: finish.bake_ao(g, c.meta['wheels'], n=32, skip=[j for j in opt if j != k], only=[k])
    return dict(g), parts or {}, meta
