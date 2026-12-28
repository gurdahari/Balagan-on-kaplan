"""The panel network of the passenger-car family: shut lines, lamp outlines and openings as 2-D regions of one chart.

Everything on the left half of the car lives in the capsule chart (geom.Cap): u runs from the nose centre along the side to
the tail centre, v is the elevation angle.  Curves are designed in the natural view (side / front / top), cast on the skin and
converted into the chart; panels are then simple polygon booleans.
"""
from geom import *
from bodyshape import Shape
from panels import *
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box as sbox
from shapely.ops import unary_union


def biggest(p):
    return p if p.geom_type == 'Polygon' else max(p.geoms, key=lambda g: g.area)


def ring(poly):
    c = np.array(biggest(poly).exterior.coords)[:-1]
    return c


def soften(poly, r, r2=None):
    """round convex corners with r and concave corners with r2"""
    r2 = r if r2 is None else r2
    return poly.buffer(-r, 10).buffer(r + r2, 10).buffer(-r2, 10)


def densify(q, step=.012):
    """subdivide long edges of a closed 2-D ring"""
    out = []
    for a, b in zip(q, np.roll(q, -1, 0)):
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
        out.append(a + (b - a) * (np.arange(k) / k)[:, None])
    return np.vstack(out)


class Net:
    def __init__(s, spec):
        s.k = k = spec; s.S = S = Shape(**k['shape']); s.zf, s.zr = S.zfw, S.zrw
        s.f, s.lo, s.gh = S.f, S.lower, S.gh; s.yc = k.get('yc', .55)
        s.K, s.L, s.G = Skin(S.f, s.zf, s.zr), Skin(S.lower, s.zf, s.zr), Skin(S.gh, s.zf, s.zr)
        s.C = Cap(S.f, s.yc, s.zf, s.zr); s.CL = Cap(S.lower, s.yc, s.zf, s.zr)
        s.c = {}; s.p = {}; s.build()

    # ---- lines parallel to the greenhouse edge (A pillar / cant rail / C pillar)
    def ridge_top(s, z, d):
        """points on the greenhouse top face, d inboard of the side face"""
        S = s.S; z = np.asarray(z, float); d = np.broadcast_to(d, z.shape); y = S.gt(z) - .05; nf = sqrt(1 + S.t1 ** 2)
        for _ in range(14):
            x = S.GW(y, z) - d * nf
            y = raycast(s.gh, np.stack([x, np.maximum(S.belt(z) - .1, .3), z], 1), [[0, 1., 0]], 0, 1.6)[:, 1]
        return np.stack([x, y, z], 1)

    def ridge_side(s, z, d):
        """points on the greenhouse side face, d below the top face (measured along the normal)"""
        S = s.S; z = np.asarray(z, float); d = np.broadcast_to(d, z.shape); x = S.foot(z) - .1
        for _ in range(14):
            h, zz = S.GT(x, z); sl = (S.gt(zz + 1e-3) - S.gt(zz - 1e-3)) / 2e-3
            y = h - d * np.sqrt(1 + sl * sl)
            x = raycast(s.gh, np.stack([0 * z, y, z], 1), [[1., 0, 0]], 0, 2)[:, 0]
        return np.stack([x, y, z], 1)

    def arch(s, w, grow=0.0, n=60):
        """(z, y) polygon ring of a wheel arch"""
        q = s.k['arch' + w]; zc = (s.zf if w == 'F' else s.zr) + q.get('dz', 0); yc = q['y']; p = q.get('p', 2.0)
        t = np.linspace(0, pi, n); c, sn = np.cos(t), np.sin(t)
        A = np.stack([zc + (q['a'] + grow) * np.sign(c) * np.abs(c) ** (2 / p), yc + (q['b'] + grow) * sn ** (2 / p)], 1)
        f0, f1 = q.get('ff', 0.0), q.get('fr', 0.0)                    # feet splay
        return np.vstack([[[A[0, 0] + f0, -.1]], A, [[A[-1, 0] - f1, -.1]]])

    # ---- polygon helpers in chart space
    def p3(s, C): return Polygon(s.C.to2(C)).buffer(0)

    def side_poly(s, poly, f=None):
        """side view (z, y) polygon -> chart polygon"""
        q = densify(ring(poly)); q[:, 1] = np.maximum(q[:, 1], .02)
        return s.p3((s.K if f is None else Skin(f, s.zf, s.zr)).cast('s', q))

    def region(s, *cuts):
        """chart polygon from 3-D polylines and ('uv', u, v) corner points"""
        Q = []
        for c in cuts:
            if isinstance(c, tuple): Q.append(np.array([[c[1], c[2]]]))
            else: Q.append(s.C.to2(c))
        return Polygon(np.vstack(Q)).buffer(0)

    def build(s):
        k, S, K, L, G, c, p = s.k, s.S, s.K, s.L, s.G, s.c, s.p
        C = s.C; up_, dn_ = 1.2, -1.1; u0, u1 = C.u0, C.u1
        # ---- greenhouse outline
        g = k['glass']
        z = np.linspace(g['z_a'], g['z_c'], 240)
        c['pillar'] = s.ridge_top(z, Sp(g['da'], kind='pchip')(z))
        zt = np.linspace(g['dlo_f'], g['dlo_r'], 160); T = s.ridge_side(zt, Sp(g['db'], kind='pchip')(zt))[:, [2, 1]]
        bl = lambda z: S.belt(z) + g.get('belt_up', .012)
        T = T[T[:, 1] > bl(T[:, 0]) + .010]
        dr = [tuple(q) for q in g['dlo_rear']]; to = np.argsort(T[:, 0])
        if dr[0][1] is None: dr[0] = (dr[0][0], float(np.interp(dr[0][0], T[to, 0], T[to, 1])))
        rear = spline_pts(dr, .01) if len(dr) > 2 else np.array(dr, float)
        T = T[T[:, 0] > rear[0, 0] + .004]
        zz = np.linspace(rear[-1, 0], T[0, 0] + g.get('dlo_nose', .03), 60)[1:]
        D = Polygon(np.vstack([T, rear, np.stack([zz, bl(zz)], 1)])).buffer(0)
        s.dlo = soften(D, g.get('dlo_rad', .014))
        # ---- doors in side view
        d = k['doors']
        zB = s.zB = Sp([(y, z_) for z_, y in d['B']]); fr = d.get('frame', .040)
        up = s.dlo.buffer(fr, 12); r = d.get('r', .05); bot = Sp(d['bottom'])
        yy = np.linspace(.0, 2.6, 80); Bl = np.stack([zB(yy), yy], 1); big = 3.6
        halfF = Polygon(np.vstack([Bl, [[big, 2.6], [big, .0]]])); halfR = Polygon(np.vstack([Bl, [[-big, 2.6], [-big, .0]]]))
        zz = np.linspace(-big, big, 200); above = Polygon(np.vstack([np.stack([zz, bot(zz)], 1), [[big, 3], [-big, 3]]]))
        belt = Polygon(np.vstack([np.stack([zz, S.belt(zz) + .02], 1), [[big, -1], [-big, -1]]]))
        Fc = spline_pts(d['front'], .01)
        low = Polygon(np.vstack([Fc, [[-big, Fc[-1, 1]], [-big, Fc[0, 1]]]])).buffer(0)
        body = unary_union([low.intersection(belt), up]).buffer(.003).buffer(-.003)
        F = body.intersection(halfF).intersection(above)
        s.doorF = s.round_low(biggest(F), r)
        if d.get('rear'):
            Rc = spline_pts(d['rear'], .01)
            ext = Polygon(np.vstack([Rc, [[big, Rc[-1, 1]], [big, Rc[0, 1]]]])).buffer(0)
            rb = unary_union([ext.intersection(belt), up.intersection(Polygon(d['rear_top'])) if d.get('rear_top') else up]).buffer(.003).buffer(-.003)
            s.doorR = s.round_low(biggest(rb.intersection(halfR).intersection(above)), r)
        else: s.doorR = None
        pf = p['doorF'] = s.side_poly(s.doorF)
        pr = p['doorR'] = s.side_poly(s.doorR) if s.doorR is not None else Polygon()
        doors = unary_union([pf, pr])
        aF, aR = p['archF'], p['archR'] = [s.side_poly(Polygon(densify(s.arch(w))), S.lower) for w in 'FR']
        # ---- front end
        h = k['front']; q = k['rear']
        hf, hs_, hr = L.curve(h['hood_front']), L.curve(h['hood_side']), L.curve(h['hood_rear'])
        c['hood'] = (hf, hs_, hr)
        e = C.to2(hs_[-1:])[0]
        hood = p['hoodmask'] = s.region(hf, hs_, ('uv', e[0], up_), ('uv', u0, up_), ('uv', u0, C.to2(hf[:1])[0, 1])).buffer(0)
        half = sbox(u0, dn_, u1, up_)
        lampF = p['lampF'] = biggest(Polygon(C.to2(L.curve(h['lamp'], closed=True, corners=h['lamp_c']))).buffer(0).difference(hood).intersection(half))
        bw = L.curve(h['bw']); bq = C.to2(bw)                              # line lamp -> arch
        bf = C.to2(L.curve(h['bottom']))                                  # lower edge of the bumper (centre -> arch)
        area = Polygon(np.vstack([bf, [[bq[-1, 0], bf[-1, 1]]], bq[::-1], [[bq[0, 0], up_], [u0, up_]]])).buffer(0)
        ops = {n: biggest(Polygon(C.to2(L.curve(v['pts'], closed=True, corners=v.get('c', ())))).buffer(0).intersection(half)) for n, v in h.get('open', {}).items()}
        p['openF'] = ops
        p['bumperF'] = biggest(area.difference(unary_union([hood, lampF, aF] + list(ops.values()))))
        # wing: behind bw, in front of the door cut and of the A pillar foot
        Fd = K.cast('s', np.vstack([Fc, [[Fc[-1, 0], .05]]])); df = C.to2(Fd)
        foot = K.curve([hs_[-1], c['pillar'][0], K.one(('s', Fc[0, 0], Fc[0, 1]))], corners=[1])   # cowl corner -> pillar foot -> door cut
        c['foot'] = foot; ft = C.to2(foot)
        sl = Sp(k['rocker']); p['rockline'] = sl
        rf_ = C.to2(K.cast('s', np.stack([np.linspace(s.zf, Fc[-1, 0] - .1, 30), sl(np.linspace(s.zf, Fc[-1, 0] - .1, 30))], 1)))
        w = Polygon(np.vstack([bq, [[bq[-1, 0], dn_]], [[df[-1, 0], dn_]], df[::-1], ft[::-1], [[bq[0, 0], up_]]])).buffer(0)
        below = Polygon(np.vstack([rf_, [[rf_[-1, 0], dn_], [rf_[0, 0], dn_]]])).buffer(0)
        p['wing'] = biggest(w.difference(unary_union([hood, lampF, aF, doors, below])))
        # ---- rear end (gate: hatchback tail gate including the rear window, otherwise a boot lid)
        s.gate = bool(q.get('gate')); L = K if s.gate else L; s.RK = L
        lampR = biggest(Polygon(C.to2(L.curve(q['lamp'], closed=True, corners=q['lamp_c']))).buffer(0).intersection(half))
        pe = c['pillar'][-1]; s.sub = lambda pts: [(pe if s.gate else ('t', pe[0], pe[2])) if a[0] == 'P' else a for a in pts]      # 'P' = lower / rear end of the pillar line
        tk = L.curve(s.sub(q['trunk']), corners=q.get('trunk_c', ())); tq = C.to2(tk); c['trunk'] = tk   # backlight corner -> tail bottom centre
        trunk = p['trunkmask'] = Polygon(np.vstack([tq, [[u1, tq[-1, 1]], [u1, up_], [tq[0, 0], up_]]])).buffer(0)
        p['lampR'] = biggest(lampR.difference(trunk)) if q.get('lamp_split', True) else lampR
        p['lampT'] = biggest(lampR.intersection(trunk)) if q.get('lamp_split', True) else Polygon()
        bwr = C.to2(L.curve(q['bw'])); br = C.to2(L.curve(q['bottom']))    # arch -> lamp/trunk ;  arch -> centre
        area = Polygon(np.vstack([bwr, [[bwr[-1, 0], up_], [u1, up_]], br[::-1], [[bwr[0, 0], br[0, 1]]]])).buffer(0)
        ops = {n: biggest(Polygon(C.to2(L.curve(v['pts'], closed=True, corners=v.get('c', ())))).buffer(0).intersection(half)) for n, v in q.get('open', {}).items()}
        p['openR'] = ops; low_r = Polygon(np.vstack([bwr, [[u1, bwr[-1, 1]], [u1, dn_], [bwr[0, 0], dn_]]])).buffer(0)
        p['bumperR'] = biggest(area.intersection(low_r).difference(unary_union([lampR, trunk, aR] + list(ops.values()))))
        # ---- uniside: pillars, cant rail, quarter, sill
        pq = C.to2(c['pillar']); sb = Sp(k['sillbot']); zz = np.linspace(s.zf - .1, s.zr + .1, 60)
        sq = C.to2(K.cast('s', np.stack([zz, sb(zz)], 1)))
        U = Polygon(np.vstack([ft, pq, tq, [[tq[-1, 0], dn_ + .2]], [[sq[-1, 0], sq[-1, 1]]], sq[::-1], [[sq[0, 0], ft[0, 1]]]])).buffer(0)
        cutw = unary_union([p['wing'].buffer(1e-4), hood, lampF, Polygon(bq.tolist() + [[u0, bq[-1, 1]], [u0, bq[0, 1]]]).buffer(0)])
        U = U.difference(unary_union([cutw, doors, aF, aR, lampR, trunk, low_r.difference(sbox(-9, dn_, bwr[0, 0], up_))]))
        p['uni'] = biggest(U.buffer(-1e-4).buffer(1e-4))

    def round_low(s, poly, r):
        """bigger radius on the corners below mid height only"""
        poly = soften(poly, .012, .012); a = soften(poly, r); lo = sbox(-9, -1, 9, s.k['doors'].get('rlow', .62))
        return biggest(unary_union([a.intersection(lo), poly.difference(lo)]).buffer(.002).buffer(-.002))

    def debug(s, names=None):
        me = Mesh(); col = [CHROME, IND, HEAD, TAIL, SBLUE, SRED, PAINT2, WHITE]
        i = 0
        def draw(poly, m, f):
            for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
                if g.is_empty: continue
                for r in [g.exterior] + list(g.interiors):
                    q = densify(np.array(r.coords)[:-1], .02); q = q[(q[:, 1] > -1.0) & (q[:, 1] < 1.15)]
                    P = Cap(f, s.yc, s.zf, s.zr).to3(q); P = np.vstack([P, P[:1]]); tube(P[simplify(P, .002, .1)], .0045, m, 4, mesh=me)
        for n, poly in s.p.items():
            if n in ('hoodmask', 'trunkmask', 'rockline', 'archF', 'archR') or (names and n not in names): continue
            for q in (poly.values() if isinstance(poly, dict) else [poly]): draw(q, col[i % len(col)], s.f); i += 1
        return me
