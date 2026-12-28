"""Lamps, grilles, cabin, wheel housings, underbody and small fittings of the passenger cars."""
from carbuild import *
import parts as pt


class Pocket:
    """opening in the skin with a local frame: s along the chart abscissa, t from the lower to the upper edge, d = depth"""
    def __init__(s, chart, poly, n=70, swap=False):
        s.C, s.poly, s.swap = chart, biggest(poly), swap; q = ring(s.poly)
        if swap: q = q[:, ::-1]
        a, b = q[:, 0].min(), q[:, 0].max(); s.a, s.b = a, b
        us = np.linspace(a + 1e-4, b - 1e-4, n); lo, hi = [], []
        p, r = q, np.roll(q, -1, 0)
        for u in us:
            k = (p[:, 0] > u) != (r[:, 0] > u); v = p[k, 1] + (u - p[k, 0]) * (r[k, 1] - p[k, 1]) / (r[k, 0] - p[k, 0]); lo.append(v.min()); hi.append(v.max())
        s.us, s.lo, s.hi = us, np.array(lo), np.array(hi)

    def at(s, ss, t, d=0.0):
        ss, t, d = np.broadcast_arrays(np.asarray(ss, float), np.asarray(t, float), np.asarray(d, float)); sh = ss.shape
        u = (s.a + (s.b - s.a) * ss).ravel(); lo, hi = np.interp(u, s.us, s.lo), np.interp(u, s.us, s.hi); v = lo + (hi - lo) * t.ravel()
        q = np.stack([v, u], 1) if s.swap else np.stack([u, v], 1); P = s.C.to3(q)
        if isinstance(s.C, Cap): zc, cx, cz = s.C.ray(q[:, 0]); th = q[:, 1] / s.C.R; D = np.stack([np.cos(th) * cx, np.sin(th), np.cos(th) * cz], 1)
        else: D = normals(s.C.f, P)
        return (P - D * d.ravel()[:, None]).reshape(*sh, 3)

    def ribbon(s, me, path, w, d, m, thick=.010, side=None, n=10, vert=False, straight=False):
        """light guide: path = [(s, t)] polyline, w = half width in t (or s when vert), raised by 'thick' above depth d"""
        q = resample(np.array(path, float), n); a = q.copy(); b = q.copy(); k = 0 if vert else 1
        a[:, k] -= w; b[:, k] += w
        A0, B0, A1, B1 = s.at(*a.T, d - thick), s.at(*b.T, d - thick), s.at(*a.T, d), s.at(*b.T, d)
        sm = m if side is None else side; f = vert ^ (q[-1, 0 if not vert else 1] < q[0, 0 if not vert else 1])
        grid(np.stack([A0, B0], 1), m, flip=f, mesh=me); grid(np.stack([A1, A0], 1), sm, flip=f, mesh=me); grid(np.stack([B0, B1], 1), sm, flip=f, mesh=me)
        return me

    def slat(s, me, t, s0, s1, m, d=.012, h=.010, dep=.026, n=6):
        """horizontal grille bar following the opening: rounded front, open back"""
        ss = np.linspace(s0, s1, n); c = s.at(ss, 0 * ss + t, d); up = np.array([0, 1., 0]); inn = s.at(ss, 0 * ss + t, d + dep)
        grid(np.stack([inn + up * h * .4, c + up * h * .5 + (inn - c) * .10, c - up * h * .5 + (inn - c) * .10, inn - up * h * .4], 1), m, flip=True, mesh=me); return me


def bowl(me, car, poly, depth, shrink=.80, m=DARK, bm=None, chart=None, floor=(8, 3)):
    """lamp housing: walls + floor"""
    pk = Pocket(chart or car.CL, poly); C = pk.C; q = ring(poly); P = C.to3(densify(q, .01)); i = simplify(np.vstack([P, P[:1]]), .0035, .16)[:-1]; P = P[i]
    q = C.to2(P); c = q.mean(0); qi = c + (q - c) * [1 - (1 - shrink) * .5, shrink]
    zc, cx, cz = C.ray(qi[:, 0]); th = qi[:, 1] / C.R; D = np.stack([np.cos(th) * cx, np.sin(th), np.cos(th) * cz], 1); B = C.to3(qi) - D * depth
    ccw = poly_area(q) > 0
    A = P - normals(C.f, P) * .004
    grid(np.stack([np.vstack([A, A[:1]]), np.vstack([B, B[:1]])], 1), m, flip=not ccw, mesh=me)
    T = tri2(qi if ccw else qi[::-1]); BB = B if ccw else B[::-1]; n = unit(np.cross(BB[T[:, 1]] - BB[T[:, 0]], BB[T[:, 2]] - BB[T[:, 0]]).sum(0))
    me.add(BB, n, T, m if bm is None else bm); return pk


def module(me, c, d, w=.042, h=.036, dep=.03, lens=HEAD, ring_=CHROME, up=(0, 1, 0)):
    """LED projector: chrome frame, dark throat, domed lens; faces direction d"""
    d = unit(np.array(d, float)); y = np.array(up, float); y = unit(y - d * (y @ d)); x = np.cross(y, d); R = np.stack([x, y, d], 1); o = Mesh()
    r = lambda w_, h_, z, k=.62: np.array([(-w_, -h_ * k, z), (-w_ * k, -h_, z), (w_ * k, -h_, z), (w_, -h_ * k, z), (w_, h_ * k, z), (w_ * k, h_, z), (-w_ * k, h_, z), (-w_, h_ * k, z)])
    a, b, e = r(w / 2, h / 2, -dep), r(w / 2, h / 2, .0), r(w * .40, h * .40, -.003)
    grid(np.stack([a, b], 0), DARK, closev=True, flip=True, mesh=o); grid(np.stack([b, e], 0), ring_, np.broadcast_to([0, 0, 1.], (2, 8, 3)), closev=True, flip=True, mesh=o)
    n = np.vstack([unit(e * [1, 1, 0]) * .45 + [0, 0, .9], [[0, 0, 1.]]]); o.add(np.vstack([e, [[0, 0, .003]]]), unit(n), [[i, (i + 1) % 8, 8] for i in range(8)], lens)
    me.addm(o.moved(c, R)); return me


def facing(m, c):
    """turn every triangle (and its normals) towards point c and lock the winding: walls of open bays"""
    P, N, U, M, T = m.arrays(); c = np.asarray(c, float); T = T.copy(); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); b = (g * (c - P[T].mean(1))).sum(1) < 0; T[b] = T[b][:, ::-1]
    N = np.where(((c - P) * N).sum(1)[:, None] < 0, -N, N); o = Mesh(); o.add(P, N, T, np.where(M < LOCK, M + LOCK, M), U); return o


class Full(Car):
    """complete car"""
    def lamps(s):
        g, p, k = s.g, s.p, s.k; B = Mesh(); L = Mesh()
        # ---- head lamp
        q = k['front']; pk = bowl(B, s, p['lampF'], q.get('lamp_depth', .055), q.get('lamp_shrink', .86))
        panel(L, s.lo, s.CL, s.loop(p['lampF'], gap=.0018, prof=0, chart=s.CL), mat=HEAD, off=-.0008, fill=(.09, .06), dfill=.04)
        s.pkF = pk
        for r in q['drl']: pk.ribbon(B, r['path'], r['w'], r.get('d', .014), r.get('m', HEAD), n=r.get('n', 10), vert=r.get('vert', False), side=r.get('side'))
        hl = []
        for m in q['mods']:
            c = pk.at(m['s'], m['t'], m.get('d', .022)); n = np.array([m.get('yaw', .15), .02, 1.0]); module(B, c, n, m.get('w', .044), m.get('h', .036)); hl.append(c)
        s.meta['headlights'] = [np.mean(hl, 0)]
        # ---- tail lamp
        q = k['rear']; Rf, RC = (s.f, s.C) if s.gate else (s.lo, s.CL); pk = s.pkR = bowl(B, s, p['lampR'], q.get('lamp_depth', .045), q.get('lamp_shrink', .86), chart=RC)
        panel(L, Rf, RC, s.loop(p['lampR'], gap=.0018, prof=0, chart=RC), mat=TAIL, off=-.0008, fill=(.09, .06), dfill=.04)
        for r in q['guides']: pk.ribbon(B, r['path'], r['w'], r.get('d', .014), r.get('m', TAIL), n=r.get('n', 9), vert=r.get('vert', False), side=r.get('side'))
        s.meta['taillights'] = [pk.at(.5, .5, 0)]
        g['body'].addm(B.both()); g['glass'].addm(L.both())
        # part of the lamp cluster on the boot lid
        T = Mesh(); LT = Mesh()
        if not p['lampT'].is_empty and biggest(p['lampT']).area > .002:
            lt = biggest(p['lampT']); pk = bowl(T, s, lt, .03, .9, chart=RC)
            panel(LT, Rf, RC, s.loop(lt, gap=.0018, prof=0, chart=RC), mat=TAIL, off=-.0008)
            for r in q.get('guidesT', []): pk.ribbon(T, r['path'], r['w'], r.get('d', .014), r.get('m', TAIL), n=r.get('n', 7), vert=r.get('vert', False), side=r.get('side'))
            g['trunk'].addm(T.both()); g['trunk_glass'].addm(LT.both())

    def openings(s):
        """grilles and intakes: back plate + bars"""
        for w in 'FR':
            sp = s.k['front' if w == 'F' else 'rear'].get('open', {}); M = Mesh()
            for n, poly in s.p['open' + w].items():
                v = sp[n]; pk = Pocket(s.CL, poly); ctr = v['pts'][0][1] < 0
                bp = biggest(poly.buffer(.022)); bp = biggest(bp.intersection(sbox(s.CL.u0 - 1e-3, -9, s.CL.u1 + 1e-3, 9)))
                panel(M, s.lo, s.CL, s.loop(bp, chart=s.CL, gap=0, prof=0, tol=.006, maxlen=.3), mat=v.get('back', DARK), off=-v.get('depth', .042), tol=0)
                for b in v.get('bars', []): pk.slat(M, b['t'], 0 if ctr else b.get('s0', .02), b.get('s1', .985), b.get('m', DARK), b.get('d', .012), b.get('h', .010), b.get('dep', .026), b.get('n', 6))
                for b in v.get('vbars', []):
                    c = pk.at(np.array([b['s'], b['s']]), np.array([.02, .98]), b.get('d', .014)); tube(c, b.get('r', .004), b.get('m', DARK), 4, caps=False, mesh=M)
                for m in v.get('mods', []):                                       # lamps living inside a bumper opening
                    c = pk.at(m['s'], m['t'], m.get('d', .02)); module(M, c, np.array([m.get('yaw', .15), .02, 1.0]) * [1, 1, 1 if w == 'F' else -1], m.get('w', .044), m.get('h', .036), m.get('dep', .03), m.get('m', HEAD), m.get('ring', CHROME))
                    if m.get('main'): s.meta['headlights'] = [c]
                for r in v.get('drl', []): pk.ribbon(M, r['path'], r['w'], r.get('d', .012), r.get('m', HEAD), n=r.get('n', 6), vert=r.get('vert', False), side=r.get('side'))
            s.g['bumper' + w].addm(M.both())

    def housings(s):
        g, S = s.g['body'], s.S; M = Mesh()
        for w in 'FR':
            A = s.arch(w, .012, 17)[1:-1]; zc = (s.zf if w == 'F' else s.zr) + s.k['arch' + w].get('dz', 0); A = np.vstack([[A[0] - [0, .14]], A, [A[-1] - [0, .14]]])
            xo = np.array([s.lo_x(z, max(y, .2)) for z, y in A]) - .022; xi = s.k.get('house_x', .50)
            O = np.stack([xo, A[:, 1], A[:, 0]], 1); I = np.stack([0 * xo + xi, A[:, 1], A[:, 0]], 1)
            grid(np.stack([O, I], 1), DARK, flip=False, mesh=M)
            q = I.copy(); T = tri2(np.stack([-q[:, 2], q[:, 1]], 1)); a = poly_area(np.stack([-q[:, 2], q[:, 1]], 1))
            M.add(q, [1, 0, 0], T, DARK)
        g.addm(M.both())
        # underbody
        y0 = s.k.get('under', .185); half = [(0, s.k['shape']['zf'][2][1] - .04)]
        zf, zr = s.zf, s.zr; af, ar = s.k['archF']['a'] + .012, s.k['archR']['a'] + .012; xi = s.k.get('house_x', .50); xs = .83
        nose, tail = s.S.zf(np.array([y0 + .02]))[0], s.S.zr(np.array([y0 + .02]))[0]
        L = [(0, nose - .03), (.55, nose - .12), (.74, max(nose - .30, zf + af + .03)), (.80, zf + af), (xi, zf + af), (xi, zf - af), (xs, zf - af), (xs, zr + ar), (xi, zr + ar), (xi, zr - ar), (.78, zr - ar), (.70, tail + .16), (.5, tail + .06), (0, tail + .04)]
        L = np.array(L); F = np.vstack([L, (L * [-1, 1])[::-1][1:-1]]); T = tri2(np.stack([F[:, 0], F[:, 1]], 1)); P = np.stack([F[:, 0], 0 * F[:, 0] + y0, F[:, 1]], 1)
        P[:, 1] += np.where((P[:, 2] < zr - ar + .01), s.k.get('under_rear', .05), 0)
        nn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T[nn[:, 1] > 0] = T[nn[:, 1] > 0][:, ::-1]
        g.add(P, [0, -1, 0], T, DARK)

    def lo_x(s, z, y):
        return raycast(s.lo, [[0, y, z]], [[1., 0, 0]], 0, 2)[0, 0]

    def fittings(s):
        g, k = s.g, s.k; q = k['fit']; K = s.K
        # mirrors on the doors
        m = q['mirror']; base = K.one(('s', *m['base'])); c = np.array(m['c'], float)
        g['doorL'].addm(pt.mirror(base, c, m.get('size', (.205, .135, .115)), m.get('m', PAINT), m.get('low', DARK)))
        # handles
        for i, (z, y) in enumerate(q['handles']):
            P = K.one(('s', z, y)); N = normals(s.f, P[None])[0]; a, b = K.one(('s', z + .06, y)), K.one(('s', z - .06, y)); H = pt.handle(P, N, a - b, q.get('handle_m', PAINT))
            if i == 0: g['doorL'].addm(H)
            else: g['body'].addm(H.both())
        # plates
        P = s.L.one(('f', 0, q['plateF'])); n = normals(s.lo, P[None])[0]; n = unit(n * [0, .5, 1]); g['bumperF'].addm(pt.plate(P + n * .010, n, q['uvF'], depth=.018))
        P = s.RK.one(('r', 0, q['plateR'])); n = normals(s.RK.f, P[None])[0]; n = unit(n * [0, 1, 1]); g[q.get('plateR_on', 'trunk')].addm(pt.plate(P + n * .004, n, q['uvR'], depth=.010))
        # wipers + cowl
        M = Mesh(); T = Top(s.gh, yin=.75); zc = Sp([(a[1], a[2]) for a in k['glass']['cowl']])
        for x0, x1, z1 in ((.42, -.12, .0), (-.10, -.62, .0)):
            xs = np.linspace(x0, x1, 6); z = zc(np.abs(xs)) - .055 - np.linspace(.0, .05, 6); P = T.to3(np.stack([xs, -z], 1)); N = normals(s.gh, P)
            tube(P + N * .010, .0065, DARK, 3, mesh=M); a = T.to3(np.array([[x0 + .10, -(float(zc(abs(x0 + .10))) + .004)]])); N1 = normals(s.gh, a)
            tube(np.vstack([a + N1 * .006, P[2:3] + N[2:3] * .020]), .008, DARK, 4, mesh=M)
        g['body'].addm(M)
        # cowl panel between bonnet and screen
        s.cowlstrip(g['body'], 13)
        # bridge between backlight and boot lid
        if not s.gate: s.bridge(g['body'], 11)
        else:                                                                    # rear wiper
            w = k['rear'].get('wiper')
            if w:
                M = Mesh(); P = np.array([s.RK.one(('r', *a)) for a in w]); P = P + normals(s.f, P) * .016; tube(resample(P, 4), .008, DARK, 4, mesh=M); revolve([(0, .022), (.018, .018), (.02, 0)], DARK, 8, c=P[0], R=frame(normals(s.f, P[:1])[0]) @ np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1.]]), mesh=M); g['trunk'].addm(M)
        s.fit_more()

    def cowlstrip(s, M, n):
        T = Top(s.gh, yin=.75); zc = Sp([(a[1], a[2]) for a in s.k['glass']['cowl']]); hr = s.c['hood'][2]; xs = np.linspace(-.72, .72, n); zb = np.interp(np.abs(xs), hr[::-1][:, 0], hr[::-1][:, 2]) + .03; A = s.L.cast('t', np.stack([xs, zb], 1)) - [0, .020, 0]
        zg = zc(np.abs(xs)); B = T.to3(np.stack([xs, -zg], 1)); B = B - normals(s.gh, B) * .006; zm = (zg + zb) / 2; Cm = s.K.cast('t', np.stack([xs, zm], 1)); Cm = Cm - normals(s.f, Cm) * .016
        grid(np.stack([A, Cm, B], 1), DARK, flip=False, mesh=M)

    def bridge(s, M, n):
        k = s.k; T = Top(s.gh, yin=.75)
        bb = Sp([(a[1], a[2]) for a in k['glass']['back_bot']]); tf = Sp([(a[1], a[2]) for a in k['rear']['trunk_front'] if a[0] == 't']); xe = s.c['pillar'][-1][0] - .006; xs = np.linspace(-xe, xe, n)
        A = T.to3(np.stack([xs, -(bb(np.abs(xs)) + .015)], 1)) - [0, .006, 0]; B = s.L.cast('t', np.stack([xs, tf(np.abs(xs)) - .02], 1)) - [0, .016, 0]
        grid(np.stack([A, B], 1), DARK, flip=False, mesh=M)

    def fit_more(s):
        g, k = s.g, s.k; q = k['fit']
        # antenna fin
        if q.get('fin'):
            P = s.G.one(('t', 0, q['fin'])); S = []
            for h, a, b, w in ((0, .075, -.075, .020), (.022, .040, -.070, .013), (.046, -.015, -.068, .006)):
                S.append([(0, h, a), (w, h, (a + b) / 2), (w * .6, h, b), (-w * .6, h, b), (-w, h, (a + b) / 2)])
            F = Mesh(); pt._sections(S, PAINT if k.get('roof_mat', PAINT) == PAINT else k['roof_mat'], mesh=F, crease=50); g['body'].addm(F.moved(P - [0, .004, 0]))
        # roof rails
        if q.get('rails'):
            r = q['rails']; z = np.linspace(r['z0'], r['z1'], 9); P = s.ridge_top(z, r.get('d', .085)); h = r.get('h', .045) * (1 - (np.abs(np.linspace(-1, 1, 9))) ** 8); P = P + np.stack([0 * z, h - .004, 0 * z], 1); M = Mesh()
            tube(P, r.get('r', .014), r.get('m', CHROME), 6, mesh=M, up=(0, 1, 0))
            for i in (2, 6): box(P[i] - [0, .02, 0], (.018, .04, .07), DARK, 0, mesh=M, faces='xXzZ')
            g['body'].addm(M.both())
        # skid plates, extra boxes
        for b in q.get('boxes', []):
            M = Mesh(); box(b['c'], b['s'], b.get('m', DARK), b.get('b', .006), mesh=M, R=rotx(b.get('rx', 0))); g[b.get('on', 'body')].addm(M.both() if b.get('both') else M)
        # exhaust
        for e in q.get('exhaust', []):
            M = Mesh(); revolve([(0, e['r']), (.10, e['r']), (.10, e['r'] * .86), (.02, e['r'] * .84), (.02, 0)], [CHROME, CHROME, DARK, DARK], 14, 'x', (0, 0, 0), roty(pi / 2), mesh=M); g['bumperR'].addm(M.moved(e['c'], S=(e.get('sx', 1), 1, 1)))
            s.meta['exhaust'] = [e['c'][0], e['c'][1], e['c'][2] - .10]
        # tail pipe finishers set into the valance
        for e in q.get('tips', []):
            P = s.L.one(('v', e['az'], e['y'])); n = unit(normals(s.lo, P[None])[0] * [.35, 0, 1]); M = Mesh(); module(M, P + n * .012, n, e['w'], e['h'], .07, DARK, CHROME); g['bumperR'].addm(M.both() if e.get('both', True) else M)
            s.meta['exhaust'] = [float(v) for v in P + n * .02]

    def wheels(s):
        k = s.k['wheel']; W = pt.alloy(k['r'], k['w'], k['rr'], k['style'], k.get('n', 28), k.get('face', METAL), k.get('side', DARK), k.get('lip', METAL)); s.g['wheel'] = W; zf, zr = s.zf, s.zr
        s.meta['wheels'] = [dict(x=sx * k['track'][i] / 2, y=k['r'], z=z, r=k['r'], w=k['w'], steer=i == 0, drive=k['drive'][i]) for i, z in ((0, zf), (1, zr)) for sx in (1, -1)]

    def underhood(s):
        """what shows when bonnet, boot lid or a bumper is open or gone: engine bay, luggage tub, crash beams"""
        g, k = s.g['body'], s.k; hf, hs_, hr = s.c['hood']; M = Mesh(); z0, z1 = float(hr[0, 2]) - .02, s.zf + .50; xw = .66
        yt = lambda z, x=xw: float(s.L.cast('t', np.array([[x, z]]))[0, 1])
        zz = np.linspace(z0, z1, 5); y = np.array([yt(z) - .05 for z in zz]); W = np.stack([np.stack([0 * zz + xw, y, zz], 1), np.stack([0 * zz + .56, y * 0 + .34, zz], 1)], 1)
        bay = grid(W, DARK, flip=True).both(); B = np.array([[(-.56, .34, z), (.56, .34, z)] for z in (z0, z1)]); grid(B, DARK, flip=True, mesh=bay)
        grid(np.array([[(-xw, y[0], z0), (xw, y[0], z0)], [(-.56, .34, z0), (.56, .34, z0)]]), DARK, flip=False, mesh=bay); grid(np.array([[(-xw, y[-1] - .03, z1), (xw, y[-1] - .03, z1)], [(-.56, .30, z1), (.56, .30, z1)]]), DARK, flip=True, mesh=bay); g.addm(facing(bay, (0, .52, (z0 + z1) / 2)))
        # gutter between the bonnet opening and the bay
        A = np.vstack([hf, hs_[1:], hr[1:]]); A = A[simplify(A, .02, .22)]; nA = normals(s.lo, A); q = A[:, 2]; B = np.stack([np.minimum(A[:, 0], xw), 0 * q, np.clip(q, z0, z1)], 1); B[:, 1] = np.interp(B[:, 2], [z0, z1], [y[0], y[-1] - .03])
        A = A - nA * .020; B[:, 1] = np.minimum(B[:, 1], A[:, 1] - .01); g.addm(facing(grid(np.stack([A, B], 1), DARK).both(), (0, 3.0, (z0 + z1) / 2)))
        h = yt((z0 + z1) / 2, 0) - .10; zc = (z0 + z1) / 2 + .02
        if k.get('engine', 'ice') == 'ice':
            box((0, h - .13, zc), (.62, .20, .44), DARK, .02, mesh=g, faces='xXYzZ'); box((0, h - .015, zc), (.50, .035, .30), INTER, .01, mesh=g, faces='xXYzZ')
            for x in (-.16, 0, .16): box((x, h + .008, zc), (.03, .014, .27), METAL, 0, mesh=g, faces='xXYzZ')
            tube([(.33, h - .05, zc + .05), (.45, h - .04, zc + .16), (.47, h - .10, zc + .34)], .035, DARK, 6, mesh=g)
        else: box((0, h - .10, zc), (1.0, .16, .62), INTER, .03, mesh=g, faces='xXYzZ')
        box((.48, h - .06, zc - .20), (.17, .16, .23), INTER, .006, mesh=g, faces='xXYzZ'); box((-.49, h - .05, zc - .14), (.12, .12, .16), WHITE, .01, mesh=g, faces='xXYzZ'); revolve([(0, .028), (.02, .026), (.021, 0)], DARK, 8, 'y', (-.49, h + .012, zc - .14), mesh=g)
        # beams behind the bumpers
        for sg, zb_, yb in ((1, s.zf + s.k.get('beamF', .66), .50), (-1, s.zr - s.k.get('beamR', .72), .52)):
            for x0, x1, dz in ((-.62, -.30, -.07), (-.30, .30, 0), (.30, .62, -.07)):
                P = np.array([[(x, yb + u, zb_ + sg * (dz if (x == x0 and x0 < -.4) or (x == x1 and x1 > .4) else 0)) for u in (-.05, .05)] for x in (x0, x1)]); grid(P, METAL, flip=sg < 0, mesh=g)
            box((0, .44, zb_ - sg * .10), (1.16, .36, .02), DARK, 0, mesh=g, faces='Z' if sg > 0 else 'z')
        if k.get('bed'): return
        # luggage tub
        tk = s.c['trunk']; zt0 = k.get('tub_z', min(float(tk[0, 2]) - .02, s.zr - .10)); zt1 = float(tk[-1, 2]) + .10; yy = float(tk[-1, 1]) - .02; f_ = k.get('tub_y', .52)
        if s.gate: zt0 = k['cabin']['rear'][2] - .30; f_ = yy; w0, w1, h1 = .53, .55, .36
        else: w0, w1, h1 = .52, .55, .10
        P = np.array([[(-w1, yy + h1, z), (-w0, f_, z), (w0, f_, z), (w1, yy + h1, z)] for z in (zt0, zt1)]); grid(P, INTER + LOCK, flip=True, mesh=g, hard=True)
        if not s.gate:                                                           # gutter around the boot opening
            A = np.vstack([s.L.curve(s.sub(k['rear']['trunk_front']))[:-1], tk]); A = A[simplify(A, .02, .22)]; nA = normals(s.lo, A); B = np.stack([np.minimum(A[:, 0], w1), np.minimum(A[:, 1] - .03, yy + h1), np.clip(A[:, 2], zt1, zt0)], 1); lowr = A[:, 1] < yy + h1; B[lowr, 1] = np.minimum(yy, A[lowr, 1])
            g.addm(facing(grid(np.stack([A - nA * .020, B], 1), DARK).both(), (0, 2.2, (zt0 + zt1) / 2 - .5)))
            grid(np.array([[(-w1, yy + h1, zt0), (w1, yy + h1, zt0)], [(-w0, f_, zt0), (w0, f_, zt0)]]), INTER + LOCK, flip=True, mesh=g)
        if not s.gate: grid(np.array([[(-w1, yy, zt1), (w1, yy, zt1)], [(-w0, f_, zt1), (w0, f_, zt1)]]), INTER, flip=False, mesh=g)

    def lod_rear(s, M, kw):
        """boot lid / tail gate of the low-poly version"""
        s.cowlstrip(M, 5)
        if not s.gate: s.bridge(M, 5)
        q = s.k['rear']; ch, pg = s.tchart, s.tpoly.buffer(.004); us = np.array([-.35, 0, .35]); b = pg.bounds; hs = []
        rows = [(ch.to3(np.stack([us, 0 * us + b[1] + (b[3] - b[1]) * t], 1)), .06) for t in ((.35, .62, .85) if s.gate else (.35, .52, .66))]
        if s.window is not None: hs = [Loop(ch.to3(densify(ring(s.window), .01)), **dict(kw, tol=.02))]; panel(M, ch.f, ch, Loop(ch.to3(densify(ring(s.window.buffer(.004)), .01)), **dict(kw, tol=.02)), mat=GLASS, off=.0, tol=0)
        panel(M, ch.f, ch, Loop(ch.to3(densify(ring(pg), .01)), **kw), hs, rows=rows, tol=0)
        P = s.RK.one(('r', 0, s.k['fit']['plateR'])); n = unit(normals(s.RK.f, P[None])[0] * [0, 1, 1]); yv = unit(np.array([0, 1, 0]) - n * n[1]); pt.quad(M, P + n * .045, np.cross(yv, n) * .26, yv * .057, DECAL + LOCK, s.k['fit']['uvR'])
        P = s.L.one(('f', 0, s.k['fit']['plateF'])); pt.quad(M, P + [0, 0, .035], (.26, 0, 0), (0, .057, 0), DECAL + LOCK, s.k['fit']['uvF'])

    def make(s):
        cnt = lambda: sum(m.tris * (2 if n.startswith('doorL') else 1) for n, m in s.g.items() if n != 'wheel'); s.log = []; c0 = 0
        T = Top(s.gh, yin=.75); zc = Sp([(a[1], a[2]) for a in s.k['glass']['cowl']]); s.ws_y = lambda x: float(T.to3(np.array([[x, -(float(zc(abs(x))) - .02)]]))[0, 1])
        steps = [s.skin, s.lamps, s.openings, s.housings, s.fittings, s.underhood, s.wheels]
        for st in steps: st(); s.log.append((st.__name__, cnt() - c0)); c0 = cnt()
        if s.k.get('cabin'):
            import cabin; cabin.build(s); s.log.append(('cabin', cnt() - c0))
        return s.g
