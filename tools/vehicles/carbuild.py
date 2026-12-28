"""Turns a panel network (carnet.Net) into the game meshes of a passenger car."""
from collections import defaultdict
from carnet import *
import parts


class Car(Net):
    GAP = .0026

    def __init__(s, spec):
        super().__init__(spec); s.g = defaultdict(Mesh); s.meta = {}
        s.wr = Wrap(s.lo, (0, s.yc, s.zf), 1); s.wb = Wrap(s.lo, (0, s.yc, s.zr), -1)
        s.rowsets()

    # ------------------------------------------------------------ interior point rows
    def rowsets(s):
        """adaptive rows of the body side: wing, doors and quarter each get their own set"""
        C, S, k = s.C, s.S, s.k; n = k.get('nrows', (10, 9, 13)); du = k.get('du', .125)
        lev = lambda us, y: C.to2(C.level(us, y))[:, 1]
        zc = lambda us: np.clip(-us, s.zr - .55, s.zf + .55); rk = s.p['rockline']
        # wing
        us = np.arange(-s.zf - .52, -.62, du); hq = C.to2(s.c['hood'][1]); o = np.argsort(hq[:, 0])
        s.r_wing = arows(C, us, lev(us, rk(zc(us)) - .01), np.interp(us, hq[o, 0], hq[o, 1]) + .008, n[0])
        # doors
        us = np.arange(-.98, -s.zr - .10, du); s.r_door = arows(C, us, lev(us, rk(zc(us)) - .005), lev(us, S.belt(zc(us)) + .0), n[1])
        # quarter: up to the C pillar edge, then the boot line
        pq, tq = C.to2(s.c['pillar']), C.to2(s.c['trunk']); tq = tq[tq[:, 0] < tq[:, 0].max() - 1e-6]
        i = np.argmax(tq[:, 0] > tq[0, 0] + .75) or len(tq); top = np.vstack([pq, tq[:i]]); o = np.argsort(top[:, 0])
        us = acols(C, k['doors'].get('qu0', .95), tq[:, 0].max() - .01, lambda u: lev(u, 0 * u + k['doors'].get('qy', .94)), k['doors'].get('nq', 16), L0=.13, a0=12)
        s.r_quarter = arows(C, us, lev(us, 0 * us + .30), np.interp(us, top[o, 0], top[o, 1]) + .008, n[2], a0=13)
        # cant rail and A pillar: one line in the middle of the strip
        z = np.linspace(k['glass']['z_a'] - .08, k['doors'].get('rail_z', -1.0), 16); up = biggest(s.doorF if s.doorR is None else unary_union([s.doorF, s.doorR]).buffer(.01))
        y = []
        for q in z:
            L = up.intersection(LineString([(q, .5), (q, 2.5)])); y.append(L.bounds[3] if not L.is_empty else np.nan)
        y = np.array(y); ok = np.isfinite(y); z, y = z[ok], y[ok]; A = s.K.cast('s', np.stack([z, y], 1)); B = s.ridge_top(z, Sp(k['glass']['da'], kind='pchip')(z))
        s.r_rail = [newton(s.f, A * (1 - t) + B * t, 6) for t in k.get('rail_t', (.40, .75))]

    # ------------------------------------------------------------ helpers
    def near(s, geom, tol=.002):
        g = geom.boundary if geom.geom_type in ('Polygon', 'MultiPolygon') else geom
        return lambda P: g.distance(Point(*s.C.to2(P[None])[0])) < tol

    def loop(s, poly, rules=(), gap=None, prof=1, step=.01, chart=None, **k):
        """chart polygon -> Loop on the skin; rules: [(test(P), gap, prof)]"""
        C = chart or s.C; q = densify(ring(poly), step); P = C.to3(q)
        def info(m, a, b):
            for t, g, p in rules:
                if t(m): return g, p
        return Loop(P, info, gap=s.GAP if gap is None else gap, prof=prof, **k)

    @staticmethod
    def mid(P): return abs(P[0]) < 2e-3

    def full(s, poly, W, chart=None):
        """half polygon in the capsule chart -> mirrored, merged polygon in chart W"""
        C = chart or s.CL
        def conv(r):
            P = C.to3(densify(np.array(r.coords)[:-1], .012)); q = W.to2(P); q[np.abs(P[:, 0]) < 2e-3, 0] = 0; return Polygon(q).buffer(0)
        pg = biggest(poly); a = conv(pg.exterior)
        for r in pg.interiors: a = a.difference(conv(r))
        from shapely.affinity import scale
        b = scale(a, -1, 1, origin=(0, 0))
        return biggest(unary_union([a.buffer(2e-4), b.buffer(2e-4)]).buffer(-2e-4))

    def wloop(s, r, W, rules=(), gap=None, prof=1, **k):
        P = W.to3(densify(np.array(r.coords)[:-1], .01))
        def info(m, a, b):
            for t, g, p in rules:
                if t(m): return g, p
        return Loop(P, info, gap=s.GAP if gap is None else gap, prof=prof, **k)

    def cladding(s):
        """unpainted plastic around the arches and along the sill: constraint rows + classifier"""
        c = s.k.get('clad')
        if not c: return [], None
        rows = []; polys = []
        if c.get('arch'):
            for w in 'FR':
                A = s.arch(w, c['arch'], 26)[1:-1]; A = np.vstack([[A[0] - [0, .12]], A, [A[-1] - [0, .12]]]); rows.append((s.K.cast('s', A), .010)); polys.append(Polygon(np.vstack([A, [[A[-1, 0], -1], [A[0, 0], -1]]])))
        U = unary_union(polys) if polys else Polygon(); yl = Sp(c['y'], hold=True) if c.get('y') else None; m = c.get('mat', DARK)
        if yl is not None:
            z = np.linspace(s.zf, s.zr, 20); rows.append((s.K.cast('s', np.stack([z, yl(z)], 1)), .010))
        import shapely
        def cl(P):
            r = np.full(len(P), PAINT); q = shapely.points(P[:, [2, 1]]); r[shapely.contains(U, q)] = m
            if yl is not None: r[(P[:, 1] < yl(P[:, 2])) & (P[:, 2] < s.zf) & (P[:, 2] > s.zr)] = m
            return r
        return rows, cl

    # ------------------------------------------------------------ outer skin
    def skin(s):
        g, p, S, C = s.g, s.p, s.S, s.C; f, lo, gh = s.f, s.lo, s.gh; k = s.k
        seal = s.dlo.buffer(k['glass'].get('trim', .016), 12); trimm = k['glass'].get('trim_mat', DARK)
        archF, archR = s.near(p['archF']), s.near(p['archR'])
        sidey = lambda y: (lambda P: P[1] < y)
        arch_rules = [(archF, 0, 3), (archR, 0, 3)]
        fv = lambda P: C.to2(P)
        # ---- wing
        W = Mesh(); cr, ccl = s.cladding(); rows = cr + [(r, .035) for r in s.r_wing]
        panel(W, f, C, s.loop(p['wing'], arch_rules), rows=rows, fill=(.13, .11), classify=ccl)
        # ---- uniside (pillars, rail, quarter, sill)
        doors = unary_union([p['doorF'], p['doorR']]) if s.doorR is not None else p['doorF']; dall = unary_union([d for d in (s.doorF, s.doorR) if d is not None])
        glassQ = s.dlo.difference(unary_union([d for d in (s.doorF, s.doorR) if d is not None]).buffer(.004))
        uni = p['uni']; holes = []
        s.quarter = None
        if not glassQ.is_empty and biggest(glassQ).area > .004:
            q = biggest(biggest(glassQ).buffer(-.022).buffer(.022, 12)); dd = dall
            if k['doors'].get('rear_top'): dd = unary_union([dd, Polygon(k['doors']['rear_top'])]).buffer(.0005)
            trq = biggest(seal.difference(dd.buffer(-.001))); trq = biggest(trq.buffer(-.004).buffer(.004)); hole = s.side_poly(trq)
            uni = biggest(uni.difference(hole)); s.quarter = soften(q.buffer(-.012), .012)
        rows = cr + [(r, .022) for r in s.r_rail] + [(r, .032) for r in s.r_quarter]
        dn = s.near(doors, .004); pil = LineString(C.to2(s.c['pillar']))
        df = s.near(p['doorF'], .004); rules = arch_rules + [(df, .0026, 5), (dn, .0026, 1), (s.near(pil, .004), .001, 8), (lambda P: P[1] < k['sillbot'][0][1] + .012, 0, 6)]
        if s.quarter is not None: rules.insert(0, (s.near(s.side_poly(s.quarter.buffer(.03))), 0, 4))
        for part, more, own in s.split(uni): panel(W, f, C, s.loop(part, more + rules), [s.loop(Polygon(q.coords), gap=0, prof=7) for q in part.interiors], rows=rows if own is None else cr + own, fill=(.13, .11), classify=ccl)
        # ---- doors
        s.doorskin(g['doorL'], s.doorF, True, seal, trimm)
        if s.doorR is not None: s.doorskin(W, s.doorR, False, seal, trimm)
        if s.quarter is not None:
            tr = s.side_poly(biggest(trq.difference(dd.buffer(.003))))
            hole = s.loop(s.side_poly(s.quarter), prof=4, gap=0)
            panel(W, f, C, s.loop(tr, [(dn, 0, 1)], prof=0, gap=0), [hole], mat=trimm, off=-.002)
            Q = Mesh(); panel(Q, f, C, s.loop(s.side_poly(s.quarter.buffer(.004)), prof=0, gap=0), mat=GLASS, off=-.006, fill=(.2, .16)); g['glass'].addm(Q.both())
        g['body'].addm(W.both())
        # ---- roof, screens
        s.canopy()
        # ---- bonnet
        hf, hs_, hr = s.c['hood']; half = np.vstack([hf, hs_[1:], hr[1:]]); ringh = np.vstack([half, (half * [-1, 1, 1])[::-1][1:-1]])
        T = Top(lo); rows = []; hz = hf[0, 2]
        xx = np.linspace(-.66, .66, 13)
        for dz in k.get('hood_dz', (.022, .060)): rows.append((s.L.cast('t', np.stack([xx, np.interp(np.abs(xx), hf[:, 0], hf[:, 2]) - dz], 1)), .014))
        zt = np.linspace(hr[-1, 2] - .02, hz - .02, k.get('hood_nz', 11)); o = np.argsort(hs_[:, 2]); xs = np.interp(zt, hs_[o, 2], hs_[o, 0])
        R = arows(T, -zt, 0 * zt, xs, k.get('hood_nx', 6), swap=True, a0=9)
        rows.append((s.L.cast('t', np.stack([0 * zt, zt], 1)), .035))
        for r in R: rows += [(r, .035), (r * [-1, 1, 1], .035)]
        panel(g['hood'], lo, T, Loop(ringh, gap=s.GAP, prof=2), rows=rows, fill=(.14, .14))
        pgh = Polygon(T.to2(ringh)).buffer(0).buffer(-.03); panel(g['hood'], lo, T, Loop(T.to3(densify(ring(pgh), .02)), gap=0, prof=0, tol=.012, maxlen=.4), mat=DARK, off=-.035, flip=True, tol=0, fill=(.4, .4), dfill=.16)
        # ---- front bumper
        s.bumper('F'); s.bumper('R')
        # ---- boot lid
        s.bootlid()

    def split(s, uni): return [(uni, [], None)]                                # hook: pieces of the body side: (polygon, extra edge rules, own rows)

    def hoodline(s):
        q = s.C.to2(s.c['hood'][1]); o = np.argsort(q[:, 0]); return q[o, 0], q[o, 1]

    def doorskin(s, W, door, front, seal, trimm):
        C, f = s.C, s.f; g = s.g; k = s.k
        zB = s.zB; big = 3.0; yy = np.linspace(.2, 2.6, 60); w = k['doors'].get('bw', .040)
        off = (lambda o: Polygon(np.vstack([np.stack([zB(yy) + o, yy], 1), [[big if front else -big, 2.6], [big if front else -big, .2]]])))
        glass = biggest(soften(s.dlo.intersection(off(w if front else -w)).intersection(door.buffer(-.02)), .012))
        paint = door.difference(seal)
        if paint.geom_type != 'Polygon': paint = MultiPolygon([q for q in paint.geoms if q.area > .0015])
        dn = s.near(s.side_poly(door), .003)
        lowest = biggest(paint)
        prof = 2 if front else 1
        for q in (paint.geoms if hasattr(paint, 'geoms') else [paint]):
            cr, ccl = s.cladding(); rows = cr + [(r, .035) for r in s.r_door]
            panel(W, f, C, s.loop(s.side_poly(q), [(dn, s.GAP, prof)], gap=0, prof=4), rows=rows, fill=(.13, .11), classify=ccl if q is lowest or q.equals(lowest) else None)
        tr = biggest(door.intersection(seal))
        hole = s.loop(s.side_poly(glass), gap=0, prof=4, tol=.003)
        panel(W, f, C, s.loop(s.side_poly(tr), [(dn, s.GAP, prof)], gap=0, prof=0, tol=.003), [hole], mat=trimm, off=-.0015, tol=0)
        G = g['doorL_glass'] if front else Mesh()
        panel(G, f, C, s.loop(s.side_poly(glass.buffer(.004)), gap=0, prof=0, tol=.003), mat=GLASS, off=-.0055, fill=(.22, .17), tol=0)
        if not front: g['glass'].addm(G.both())
        s.winF = glass if front else s.winF

    def canopy(s):
        """roof, windscreen and backlight with their black borders"""
        g, S, k = s.g, s.S, s.k; gh = s.gh; T = Top(gh, yin=.75); G = s.G; q = k['glass']; pl = s.c['pillar']
        head = G.curve(q['header']); btop = G.curve(s.sub(q['back_top'])); cowl = G.curve(q['cowl']); bbot = None if s.gate else G.curve(q['back_bot'])      # centre -> side
        def between(a, b):                                                     # pillar line between two cross lines
            i, j = nearest(pl, a[-1]), nearest(pl, b[-1]); return pl[min(i, j):max(i, j) + 1]
        def sym(h): return np.vstack([h, (h * [-1, 1, 1])[::-1][1:-1]])
        def closeloop(a, b, r, T=T):
            """a: centre->side line, pillar, b: side->centre; rounded corners"""
            P = between(a, b); P = P if P[0, 2] > P[-1, 2] else P[::-1]
            i, j = nearest(a, P[0]), nearest(b, P[-1])
            L = sym(np.vstack([a[:i], P, b[:j][::-1]]))
            pg = soften(Polygon(T.to2(L)).buffer(0), r); return pg
        TB = RollX(gh, *q['back_chart']) if q.get('back_chart') else None              # steep rear wall of a pickup cab
        ws = closeloop(cowl, head, .022); rf = closeloop(head, btop, .012); bl = None if s.gate or TB else closeloop(btop, bbot, .045); s.rf = rf
        if TB: s.backwall(closeloop(btop, bbot, .012, TB), TB)
        s.ws, s.bl = ws, bl
        lp = lambda pg, **k_: Loop(T.to3(densify(ring(pg), .01)), **k_)
        # roof
        def rr(P): return None
        xs = np.linspace(-.6, .6, 9); z0, z1 = head[0, 2] - .02, btop[0, 2] + .02
        rows = [T.to3(np.stack([0 * (zz := np.linspace(z1, z0, 10)) + x, -zz], 1)) for x in xs]
        rm = k.get('roof_mat', PAINT)
        panel(g['body'], gh, T, lp(rf, gap=.002, prof=1), rows=rows, mat=rm, dmin=.05)
        # windscreen + backlight : frit ring and glass
        for pg, b, dst, nm in ((ws, q.get('frit', .040), g['glass'], 'ws'), (bl, q.get('fritb', .035), g['glass'], 'bl')):
            if pg is None: continue
            inn = soften(pg.buffer(-b), .03)
            il = dict(gap=0, prof=0, tol=.004, maxlen=.24)
            panel(g['body'], gh, T, lp(pg, gap=.002, prof=0, tol=.003, maxlen=.24), [lp(inn, **il)], mat=DARK, off=-.0025, fill=None, tol=0)
            panel(dst, gh, T, lp(inn, **il), mat=GLASS, off=-.0025, fill=(.24, .20), dfill=.11, tol=0)

    def bumper(s, w):
        g, p, k = s.g, s.p, s.k; f = s.lo; Wc = s.wr if w == 'F' else s.wb; sgn = 1 if w == 'F' else -1
        pg = s.full(p['bumper' + w], Wc)
        arch = p['arch' + w]; ab = arch.boundary
        def isarch(P): return ab.distance(Point(*s.CL.to2(np.abs(P[None]) * [1, 1, 0] + P[None] * [0, 0, 1])[0])) < .002
        ylow = k['front' if w == 'F' else 'rear']['bottom'][0][2] + .012
        rules = [(isarch, 0, 3), (lambda P: P[1] < ylow, 0, 6)]
        out = s.wloop(pg.exterior, Wc, rules); holes = [s.wloop(r, Wc, gap=0, prof=7) for r in pg.interiors]
        sp = k['front' if w == 'F' else 'rear']; q = np.array(pg.exterior.coords); amax = q[:, 0].max()
        zc_ = s.zf if w == 'F' else s.zr
        mid = lambda u: Wc.to2(raycast(f, np.stack([0 * u, 0 * u + sp.get('ymid', .5), 0 * u + zc_], 1), np.stack([np.sin(u / Wc.R * sgn), 0 * u, sgn * np.cos(u / Wc.R)], 1), 0, 3))[:, 1]
        us = acols(Wc, 0, amax - .04, mid, sp.get('ncol', 9)); half = np.array(pg.exterior.coords); lo_, hi_ = [], []
        for u in us:
            L = LineString([(u, -3), (u, 3)]).intersection(pg); lo_.append(L.bounds[1]); hi_.append(L.bounds[3])
        R = arows(Wc, us, np.array(lo_), np.array(hi_), sp.get('nrow', 8), a0=13); rows = []
        for r in R: rows.append((np.vstack([(r[1:] * [-1, 1, 1])[::-1], r]), .03))
        lip = sp.get('lip'); clb = s.k.get('clad') or {}; yl = Sp(lip, kind='pchip', hold=True) if lip else None
        if lip:
            u = np.unique(np.concatenate([np.linspace(-amax / Wc.R, amax / Wc.R, 25)] + [[t * radians(a[0]) for a in lip for t in (-1, 1)]])) * sgn; u = u[np.abs(u) <= amax / Wc.R]; O = np.stack([0 * u, yl(np.abs(np.degrees(u))), 0 * u + zc_], 1); rows.insert(0, (raycast(f, O, np.stack([np.sin(u), 0 * u, sgn * np.cos(u)], 1), 0, 3), .012))
        if clb.get('arch'):
            A = s.arch(w, clb['arch'], 26)[1:-1]; A = np.vstack([[A[0] - [0, .12]], A, [A[-1] - [0, .12]]]); R3 = s.L.cast('s', A); rows.insert(0, (R3, .010)); rows.insert(0, (R3 * [-1, 1, 1], .010)); AP = Polygon(np.vstack([A, [[A[-1, 0], -1], [A[0, 0], -1]]]))
        import shapely
        def cl(P):
            r = np.full(len(P), PAINT)
            if lip: r[P[:, 1] < yl(np.degrees(np.arctan2(np.abs(P[:, 0]), sgn * (P[:, 2] - zc_))))] = sp.get('lip_mat', DARK)
            if clb.get('arch'): r[shapely.contains(AP, shapely.points(P[:, [2, 1]]))] = clb.get('mat', DARK)
            return r
        if not lip and not clb.get('arch'): cl = None
        panel(g['bumper' + w], f, Wc, out, holes, rows=rows, classify=cl)

    def bootlid(s):
        """boot lid or tail gate (with window, frit and spoiler); includes the inner panel"""
        g, k = s.g, s.k; q = k['rear']; f = s.f if s.gate else s.lo; RK = s.RK
        tk = s.c['trunk']; fr = RK.curve(s.sub(q['trunk_front']))                        # centre -> corner
        half = np.vstack([fr[:-1], tk]); ringt = np.vstack([half, (half * [-1, 1, 1])[::-1][1:-1]])
        ch = s.tchart = RollX(f, *q['trunk_c0'], sgn=-1); full_ = Polygon(ch.to2(ringt)).buffer(0); pg = full_; s.tpoly = full_
        lt = s.p['lampT']
        if not lt.is_empty and lt.area > .002:
            P = s.C.to3(densify(ring(lt), .01)) if s.gate else s.CL.to3(densify(ring(lt), .01)); h = Polygon(ch.to2(P)).buffer(0); hm = Polygon(ch.to2(P * [-1, 1, 1])).buffer(0)
            pg = pg.difference(unary_union([h.buffer(2e-4), hm.buffer(2e-4)]))
        us = np.linspace(0, ringt[:, 0].max() - .035, q.get('trunk_nx', 9)); lo_, hi_ = [], []
        for u in us:
            L = LineString([(u, -5), (u, 5)]).intersection(full_); lo_.append(L.bounds[1]); hi_.append(L.bounds[3])
        lo_, hi_ = np.array(lo_), np.array(hi_); cv = None
        if not s.gate and q.get('crest', True):                                  # rows anchored on the crest of the lip (normal at 45 deg)
            cv = []
            for u, a, b in zip(us, lo_, hi_):
                v = np.linspace(a, b, 260); P = ch.to3(np.stack([0 * v + u, v], 1)); nn = normals(f, P); up = np.degrees(np.arctan2(nn[:, 1], -nn[:, 2])); i = np.flatnonzero((up[1:] >= 45) & (up[:-1] < 45)); cv.append(v[i[np.argmax(P[i, 1])]] if len(i) else np.nan)
            cv = np.array(cv); ok = np.isfinite(cv); cv = np.interp(us, us[ok], cv[ok]) if ok.sum() > 3 else None
        if cv is not None:
            nn = q.get('trunk_n', 13); na = max(3, int(round(nn * .55))); R = arows(ch, us, lo_, cv, na, a0=9, smooth_=1) + [ch.to3(np.stack([us, cv], 1))] + arows(ch, us, cv, hi_, max(3, nn - na), a0=9, smooth_=1)
        else: R = arows(ch, us, lo_, hi_, q.get('trunk_n', 13), a0=q.get('trunk_a0', 9), smooth_=2)
        rows = [(np.vstack([(r[1:] * [-1, 1, 1])[::-1], r]), .020 if cv is not None else .028) for r in R]
        s.window = None
        if s.gate:
            wp = q['window']; w = RK.curve([*wp], corners=q.get('window_c', ())); w = np.vstack([w, (w * [-1, 1, 1])[::-1]]); W = soften(Polygon(ch.to2(w)).buffer(0), .03); s.window = W; pg = pg.difference(W)
            inn = soften(W.buffer(-q.get('fritb', .035)), .025); kw = dict(gap=0, prof=0, tol=.004, maxlen=.24); rr = lambda x: Loop(ch.to3(densify(ring(x), .01)), **kw)
            panel(g['trunk'], f, ch, rr(W), [rr(inn)], mat=DARK, off=-.002, tol=0); panel(g['trunk_glass'], f, ch, rr(inn), mat=GLASS, off=-.002, fill=(.24, .2), dfill=.11, tol=0)
        outer = LineString(ch.to2(np.vstack([ringt, ringt[:1]])))
        on = lambda P: outer.distance(Point(*ch.to2(P[None])[0])) < .004
        lipT = Sp(q['gate_lip'], hold=True) if q.get('gate_lip') else None; cl = None
        if lipT is not None:
            xx = np.linspace(-.7, .7, 15); rows.insert(0, (RK.cast('r', np.stack([xx, lipT(np.abs(xx))], 1)), .012)); cl = lambda P: np.where(P[:, 1] < lipT(np.abs(P[:, 0])), DARK, PAINT)
        for part in (pg.geoms if hasattr(pg, 'geoms') else [pg]):
            if part.area < .003: continue
            hs = [s.wloop(r, ch, gap=0, prof=4) for r in part.interiors]
            panel(g['trunk'], f, ch, s.wloop(part.exterior, ch, [(on, s.GAP, 2)], gap=0, prof=7), hs, rows=rows, classify=cl)
        # inner side
        ip = full_.buffer(-.035); kw = dict(gap=0, prof=0, tol=.012, maxlen=.4); hs = [Loop(ch.to3(densify(ring(s.window.buffer(-.02)), .02)), **kw)] if s.window is not None else []
        ir = [(np.vstack([(r[2::2] * [-1, 1, 1])[::-1], r[::2]]), .05) for r in R[1::3]]
        panel(g['trunk'], f, ch, Loop(ch.to3(densify(ring(ip), .02)), **kw), hs, rows=ir, mat=INTER, off=-.050, flip=True, tol=0)
        if q.get('spoiler'): s.spoiler(q['spoiler'])

    def spoiler(s, q):
        """roof spoiler continuing the roof line over the rear window"""
        T = Top(s.gh, yin=.75); xs = np.linspace(-1, 1, 11) * q['w']; bt = Sp([(a[1], a[2]) for a in s.k['rear']['trunk_front'] if a[0] == 't']); S = []; L = q['len']
        for x in xs:
            z0 = float(bt(abs(x))) - .012; e = 1 - (abs(x) / q['w']) ** 6; l = L * (.72 + .28 * e) - q.get('bow', .10) * x * x
            P = T.to3(np.array([[x, -z0], [x, -(z0 + .05)]])); d = unit(P[0] - P[1]); d = unit(d + np.array([0, q.get('lift', .06), 0])); a = P[0] + [0, .002, 0]; t = q.get('t', .026) * (.35 + .65 * e)
            S.append([a, a + d * l * .55 + [0, .004 * e, 0], a + d * l, a + d * l - [0, .010, -.004], a + d * l * .6 - [0, t, 0], a + d * .02 - [0, t * 1.25, 0]])
        S = np.array(S); m = Mesh(); I = np.arange(66).reshape(11, 6); a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
        facet(S.reshape(-1, 3), np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]), q.get('m', PAINT), 40, m)
        for i, fl in ((0, True), (10, False)): fan(S[i], q.get('m', PAINT), m, flip=fl)
        A = m.arrays(); up = A[1][np.argmax(A[0][:, 1])]
        if up[1] < 0: m = Mesh().add(A[0], -A[1], A[4][:, ::-1], A[3], A[2])
        s.g['trunk'].addm(m)
        if q.get('stop'): P = S[5, 2] - [0, .012, -.012]; box(P + [0, -.001, -.006], (.30, .010, .012), TAIL, 0, mesh=s.g['trunk'], faces='zyY')

    # ------------------------------------------------------------ everything
    def build(s_):
        super().build()

    def make(s):
        s.skin()
        return s.g
