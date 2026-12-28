"""Interior of the passenger cars: tub, dashboard, seats, door cards, head lining."""
from carparts import *


def build(c):
    k = c.k['cabin']; S = c.S; g = c.g; M = Mesh(); f, gh = c.f, c.gh
    hx, hy, hz = k['hip']; fl = k['floor']; rx, ry, rz = k['rear']
    side = lambda z, y: float(raycast(c.f, [[0, y, z]], [[1., 0, 0]], 0, 2)[0, 0])
    xi = side(hz, .55) - .125                                                   # inner half width at the seats
    # ---- tub: floor, tunnel, sills, fire wall, seat risers
    zf, tn = k.get('zfire', c.zf - .46), k.get('tunnel', .15)
    sec = np.array([(-xi, fl + .13), (-xi, fl), (-.17, fl), (-.13, fl + tn), (.13, fl + tn), (.17, fl), (xi, fl), (xi, fl + .13)])
    P = np.array([[(x, y, z) for x, y in sec] for z in (zf, rz + .42)]); grid(P, INTER, flip=True, mesh=M, hard=True)
    P = np.array([[(x, y, z) for x in (-xi, xi)] for y, z in ((fl, rz + .42), (ry - .12, rz + .40), (ry - .14, rz - .16))]); grid(P, INTER, flip=False, mesh=M, hard=True)      # rear seat base
    P = np.array([[(x, y, z) for x in (-xi, 0, xi)] for y, z in ((fl, zf), (fl + .10, zf + .10), (k['dash'][1] - .1, zf + .06))]); grid(P, INTER, flip=False, mesh=M)
    # ---- dashboard: section (z, y) lofted over x with an instrument hood
    dz, dy = k['dash']; xs = np.array([-1, -.86, -.55, -.28, -.10, .10, .28, .42, .60, .72, 1.0]); xd = side(dz - .02, dy - .10) - .085; X = xs * xd; bx = np.exp(-((X - hx) / .19) ** 4)
    zc = Sp([(a[1], a[2]) for a in c.k['glass']['cowl']]); rows = []
    for x, b in zip(X, bx):
        z1 = float(zc(abs(x))) - .035; y1 = min(c.ws_y(x), dy + .03)
        rows.append([(x, y1 - .012, z1), (x, dy + .004 + b * .012, dz + .17), (x, dy + b * .038, dz + .045 - b * .02), (x, dy - .012 + b * .034, dz + .012 - b * .035), (x, dy - .045 - b * .012, dz + .012 + b * .045), (x, dy - .115, dz + .030), (x, dy - .135, dz - .002), (x, dy - .20, dz + .004), (x, dy - .33, dz + .10), (x, dy - .36, dz + .24)])
    G0 = Mesh(); grid(np.array(rows), 0, flip=False, mesh=G0); PP, NN, UU, MM, TT = G0.arrays(); facet(PP, TT, INTER, 40, M)
    # instrument cluster, centre screen, vents
    dc = c.k.get('decal', {})
    def scr(cx, cy, cz, w, h, rx_, uv, ry_=0.0, fr=.008):
        R = roty(pi + ry_) @ rotx(-rx_); o = Mesh(); box((0, 0, -.006), (w + 2 * fr, h + 2 * fr, .016), DARK, 0, mesh=o, faces='xXyYZ'); pt.quad(o, (0, 0, .0035), (w / 2, 0, 0), (0, h / 2, 0), DECAL, uv); M.addm(o.moved((cx, cy, cz), R))
    scr(hx, dy - .022, dz - .012, .235, .085, radians(18), dc.get('cluster', (0, 0, 1, 1)))
    scr(-.03, dy + .012, dz - .022, .275, .155, radians(8), dc.get('screen', (0, 0, 1, 1)), radians(6))
    for x in (-xd * .86, -.215, .155, xd * .90): box((x, dy - .078, dz + .012), (.105, .045, .02), DARK, 0, mesh=M, faces='zyY')
    box((0, dy - .125, dz + .004), (xd * 1.8, .008, .012), CHROME, 0, mesh=M, faces='zyY')
    # ---- console
    ty = fl + tn
    S_ = [[(-w, y0, z), (-w, y1 - .015, z), (-w + .018, y1, z), (w - .018, y1, z), (w, y1 - .015, z), (w, y0, z)] for z, w, y0, y1 in ((dz + .03, .115, ty - .05, dy - .20), (dz - .06, .11, ty - .05, dy - .30), (dz - .16, .105, ty - .05, hy + .055), (hz + .02, .10, ty - .05, hy + .045), (hz + .0, .095, ty - .05, hy + .115), (hz - .24, .09, ty - .05, hy + .115), (hz - .28, .085, ty - .05, hy + .07))]
    grid(np.array(S_), INTER, flip=False, mesh=M, hard=True); fan(np.array(S_)[-1], INTER, M, flip=False)
    box((0, hy + .085, dz - .26), (.045, .075, .055), DARK, .012, mesh=M, R=rotx(-.25)); box((0, hy + .062, hz + .09), (.10, .012, .12), DARK, 0, mesh=M, faces='Y')
    # ---- steering
    w0 = np.array(k['wheel'], float); g['steer'].addm(pt.steering(k['wr'], k['tilt']).moved(w0))
    d = np.array([0, -sin(radians(k['tilt'])), cos(radians(k['tilt']))]); tube([w0 + d * .02, w0 + d * .16], .034, INTER, 8, caps=False, mesh=M)
    for sx in (-1, 1): tube([w0 + d * .055, w0 + [sx * .11, .012, 0] + d * .050], .007, DARK, 4, mesh=M)
    c.meta['steering'] = dict(x=w0[0], y=w0[1], z=w0[2], r=k['wr'], tilt=k['tilt'])
    for x, w, y in ((hx + .10, .045, .10), (hx - .02, .07, .12)): box((x, fl + y, dz + .20), (w, .075, .012), DARK, 0, R=rotx(.5), mesh=M, faces='zxXY')
    # ---- seats
    se = pt.seat(hip=(0, 0, 0), **k['seat']); M.addm(se.moved((hx, hy, hz))); M.addm(se.moved((-hx, hy, hz)))
    ben = k.get('bench', True)
    if ben: M.addm(pt.bench(2 * xi - .06, (0, ry, rz), k.get('rback', .56), heads=k.get('rheads', 3)))
    c.meta['seats'] = [(hx, hy, hz), (-hx, hy, hz)] + ([(.36, ry, rz), (-.36, ry, rz)] if ben else [])
    if k.get('shelf', True):                                                    # parcel shelf up to the backlight
        z0 = rz - .33; bb = c.k['shelf_z'] if c.gate else c.k['glass']['back_bot'][0][2]; ysh = k.get('shelf_y', float(S.belt(rz)) - .02)
        P = np.array([[(x, y, z) for x in (-xi + .04, 0, xi - .04)] for y, z in ((ysh - .30, z0 + .02), (ysh, z0), (ysh + .03, bb - .04))]); grid(P, INTER, flip=False, mesh=M)
    tuck(c, M); lining(c, M); g['body'].addm(M); doorcards(c, xi); c.xi = xi


def tuck(c, M, margin=.022):
    """push everything that would stick out through the skin back inside"""
    P, N, U, Mt, T = M.arrays(); d = Mt == DECAL
    for _ in range(4):
        v = c.f(P); i = np.flatnonzero((v > -margin) & ~d)
        if len(i) == 0: break
        g = grad(c.f, P[i]); P[i] -= ((v[i] + margin) / np.maximum((g * g).sum(1), .05))[:, None] * g


def lining(c, M):
    """offset copy of roof + pillars, seen from inside"""
    f, gh = c.f, c.gh; T = Top(gh, yin=.75); q = c.k['glass']; off = q.get('lining', .032)
    pl = c.c['pillar']; hd, bt = Sp([(a[1], a[2]) for a in q['header']]), Sp([(a[1], a[2]) for a in q['back_top'] if a[0] == 't'])
    o = np.argsort(pl[:, 2]); xe = lambda z: np.interp(z, pl[o, 2], pl[o, 0]) + .01
    P = np.zeros((6, 7, 2))
    for i, t in enumerate(np.linspace(0, 1, 6)):
        for j, x in enumerate(np.linspace(-1, 1, 7)):
            X = x * xe(float(hd(0)) * (1 - t) + float(bt(0)) * t); P[i, j] = (X, -((float(hd(abs(X))) - .01) * (1 - t) + (float(bt(abs(X))) + .01) * t))
    R = T.to3(P.reshape(-1, 2)); N = normals(gh, R); G = (R - N * off).reshape(6, 7, 3); m = Mesh(); grid(G, INTER, -N, flip=False, mesh=m)
    A = m.arrays(); t0 = A[4][0]; nn = np.cross(A[0][t0[1]] - A[0][t0[0]], A[0][t0[2]] - A[0][t0[0]])
    if nn[1] > 0: m = Mesh(); grid(G, INTER, -N, flip=True, mesh=m)
    M.addm(m)
    # pillars and rails: greenhouse side minus the glass, from the belt to the roof edge
    seal = c.dlo.buffer(-.004); z = np.linspace(q['z_c'] + .12, q['z_a'] - .05, 40); top = np.interp(z, pl[o, 2], pl[o, 1]) - .006; bot = c.S.belt(z) - .03
    pan = biggest(Polygon(np.vstack([np.stack([z, bot], 1), np.stack([z, np.maximum(top, bot + .001)], 1)[::-1]])).buffer(0)).difference(seal)
    for part, W in ((pan.difference(c.doorF.buffer(.004)), 'body'), (pan.intersection(c.doorF.buffer(-.006)), 'doorL')):
        for p in (part.geoms if hasattr(part, 'geoms') else [part]):
            if p.is_empty or p.geom_type != 'Polygon' or p.area < .0012: continue
            m = Mesh(); kw = dict(gap=0, prof=0, tol=.005, maxlen=.3); hs = [Loop(c.K.cast('s', densify(np.array(r.coords)[:-1], .02)), **kw) for r in p.interiors]
            panel(m, f, Side(f), Loop(c.K.cast('s', densify(ring(p), .02)), **kw), hs, mat=INTER, off=-off, flip=True, tol=0)
            if W == 'body': M.addm(m.both())
            else: c.g['doorL'].addm(m)


def doorcards(c, xi):
    """inner side of the doors: trim panel, arm rest, pull, and the edge that closes the shell"""
    k = c.k['cabin']; S = c.S; z = np.linspace(-3, 3, 60); low = Polygon(np.vstack([np.stack([z, S.belt(z) + .012], 1), [[3, -1], [-3, -1]]]))
    for poly, front in ((c.doorF, True), (c.doorR, False)):
        if poly is None: continue
        m = Mesh(); p = biggest(poly.intersection(low)); inn = biggest(p.buffer(-.016)); th = .070; kw = dict(gap=0, prof=0, tol=.006, maxlen=.35)
        panel(m, c.f, Side(c.f), Loop(c.K.cast('s', densify(ring(inn), .02)), **kw), mat=INTER, flip=True, off=-th, tol=0, fill=(.25, .2), dfill=.12)
        if front:                                                                # painted edge between skin hem and card
            q = c.K.cast('s', densify(ring(biggest(p.buffer(-.003))), .02)); A = q[simplify(np.vstack([q, q[:1]]), .006, .35)[:-1]]
            B = c.K.cast('s', np.array([inn.exterior.interpolate(inn.exterior.project(Point(a[2], a[1]))).coords[0] for a in A])); nA, nB = normals(c.f, A), normals(c.f, B); A = A - nA * .016; B = B - nB * th
            grid(np.stack([np.vstack([A, A[:1]]), np.vstack([B, B[:1]])], 1), PAINT, flip=poly_area(A[:, [2, 1]]) < 0, mesh=m)
        zc = p.centroid.x; y = min(float(S.belt(zc)) - .235, (k['hip'] if front else k['rear'])[1] + .20); x = c.lo_x(zc, y) - th
        box((x - .022, y, zc - .02), (.055, .05, .40 if front else .30), INTER, .008 if front else 0, mesh=m, faces='xXyYzZ' if front else 'xYzZ'); box((x - .012, y + .075, zc + .16), (.028, .028, .11), CHROME, 0, mesh=m, faces='xyYzZ'); box((x - .026, y + .0265, zc + .10), (.03, .004, .10), DARK, 0, mesh=m, faces='Y')
        c.g['doorL' if front else 'body'].addm(m if front else m.both())
