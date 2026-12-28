"""Double-cab pickup: the car pipeline up to the cab, then an open load bed with a drop-down tailgate."""
from carparts import *


class Pickup(Full):
    """spec['bed']: seam (z of the gap behind the cab), gap, floor, x (inner half width), tail (z of the tailgate inside), xt (half width of the tailgate)"""

    def split(s, uni):
        b = s.k['bed']; z, h = -b['seam'], b['gap'] / 2; st = sbox(z - h, -9, z + h, 9); sb = Sp(s.k['sillbot']); zz = np.linspace(s.zr + .2, -2.72, 24); q = s.C.to2(s.K.cast('s', np.stack([zz, sb(zz)], 1))); low = Polygon(np.vstack([q, [[q[-1, 0], -1.4], [q[0, 0], -1.4]]])).buffer(0)
        ps = [q for q in uni.difference(unary_union([st, low])).geoms if q.area > .01]
        return [(q, [(s.near(st, .004), .001, 1), (lambda P: P[1] < sb(P[2]) + .014, 0, 6)], None if q.centroid.x < -b['seam'] else s.r_bed) for q in ps]

    def rowsets(s):
        """the load bed gets rows that follow its rail right around the tail corner"""
        super().rowsets(); C, k = s.C, s.k; tk = s.c['trunk']; i = int(np.argmin(np.where(tk[:, 1] > 1.08, tk[:, 2], 9))); q = C.to2(tk[:i + 1]); q = q[q[:, 0] > -k['bed']['seam'] - .02]; o = np.argsort(q[:, 0])
        us = acols(C, -k['bed']['seam'] + .045, q[:, 0].max() + .075, lambda u: C.to2(C.level(u, 0 * u + .92))[:, 1], 17, L0=.13, a0=9); top = np.interp(us, q[o, 0], q[o, 1])
        yc = Sp(k['shape']['creases'][0]['y']); zz = np.clip(-us, s.zr - 1.1, 0); s.r_bed = [(C.level(us, yc(zz) + d), .012) for d in (0, -.030, .030)]
        P = [C.to3(np.stack([0 * (v := np.linspace(C.to2(C.level(np.array([u]), np.array([1.06])))[0, 1], t + .004, 150)) + u, v], 1)) for u, t in zip(us, top)]; E = [np.degrees(np.arcsin(np.clip(normals(s.f, p)[:, 1], -1, 1))) for p in P]
        for a in (18, 42, 66, 84): s.r_bed.append((np.array([p[int(np.argmax(e >= a)) if (e >= a).any() else -1] for p, e in zip(P, E)]), .008))
        s.r_bed += [(C.level(us, 0 * us + y), .040) for y in (.95, .86, .76, .66, .56, .46)]

    # ---------------------------------------------------------------- rear wall of the cab
    def backwall(s, wall, ch):
        g, k = s.g, s.k; q = k['glass']; gh = s.gh; s.wallchart, s.wall = ch, wall; lp = lambda pg, **k_: Loop(ch.to3(densify(ring(pg), .01)), **k_)
        w = s.G.curve(q['window']); w = np.vstack([w, (w * [-1, 1, 1])[::-1]]); W = soften(Polygon(ch.to2(w)).buffer(0), .035); s.window = W; inn = soften(W.buffer(-.030), .025); kw = dict(gap=0, prof=0, tol=.004, maxlen=.24)
        us = np.linspace(-.6, .6, 7); b = wall.bounds; rows = [(ch.to3(np.stack([us, 0 * us + b[1] + (b[3] - b[1]) * t], 1)), .05) for t in (.05, .10, .5, .93)]
        panel(g['body'], gh, ch, lp(wall, gap=.002, prof=1), [lp(W, gap=0, prof=4)], rows=rows, dmin=.05)
        panel(g['body'], gh, ch, lp(W, **kw), [lp(inn, **kw)], mat=DARK, off=-.004, tol=0); panel(g['glass'], gh, ch, lp(inn, **kw), mat=GLASS, off=-.004, fill=(.3, .2), dfill=.11, tol=0)
        kw = dict(gap=0, prof=0, tol=.012, maxlen=.5); panel(g['body'], gh, ch, lp(wall.buffer(-.03), **kw), [lp(W.buffer(-.02), **kw)], mat=INTER, off=-.045, flip=True, tol=0)

    def bridge(s, M, n):
        """closes the space between the cab and the bed"""
        b = s.k['bed']; x = b['x']; yb = s.wallfoot = float(s.G.one(s.k['glass']['back_bot'][0])[1]); z = float(s.G.one(('b', 0, yb))[2])
        xs = np.linspace(-.84, .84, 5); grid(np.array([[(u, yb + .01, z + .02), (u, yb - .03, -0 + b['seam'] + .03), (u, .60, b['seam'] + .03)] for u in xs]), DARK + LOCK, flip=False, mesh=M)

    # ---------------------------------------------------------------- load bed
    def bootlid(s):
        g, k = s.g, s.k; b = k['bed']; f = s.lo; tk = s.c['trunk']; fl, x, zs, zt, xt = b['floor'], b['x'], b['seam'] - b['gap'] / 2, b['tail'], b['xt']; m = b.get('m', INTER); M = Mesh(); H = Mesh()
        # side rails: skin edge -> inner wall
        i = tk[:, 2] < zs - .002; A = tk[i]; e = A[A[:, 2] > zt + .001]; A0 = resample(e, 7); n = len(A0)
        xw = np.minimum(x, A0[:, 0] - .022); W = np.stack([A0, A0 + [-.010, -.012, 0], np.stack([xw, A0[:, 1] - .07, A0[:, 2]], 1), np.stack([xw - .012, 0 * A0[:, 0] + fl + .05, A0[:, 2]], 1), np.stack([xw - .040, 0 * A0[:, 0] + fl, A0[:, 2]], 1)], 1)
        me = Mesh(); grid(W, m, mesh=me, hard=False); H.addm(facing(me, (0, 1.6, -1.8)))
        # end post beside the tailgate
        e = tk[(tk[:, 2] < zt + .02) & (tk[:, 1] > .70) & (tk[:, 0] > xt - .02)]; e = e[simplify(e, .004, .3)]; me = Mesh(); grid(np.stack([e, e * [1, 1, 0] + [-.002, 0, zt + .012]], 1), PAINT, mesh=me); H.addm(facing(me, (0, .9, -3.2)))
        # caps on the rails
        z = np.linspace(zs - .015, zt + .01, 8); a, c = [s.L.cast('t', np.stack([0 * z + q, z], 1)) for q in (float(A0[2, 0]) + .004, float(A0[2, 0]) + b.get('cap', .062))]; me = Mesh(); mid_ = (a + c) / 2; mid_ = s.L.cast('t', mid_[:, [0, 2]]) + [0, .007, 0]
        grid(np.stack([a + [0, -.004, 0], a + [.006, .005, 0], mid_, c + [-.006, .005, 0], c + [0, -.004, 0]], 1), DARK, mesh=me); H.addm(facing(me, (.5, 5, -1.8))); M.addm(H.both())
        # head board
        yt = float(A0[0, 1]); xx = np.linspace(-float(A0[0, 0]), float(A0[0, 0]), 5); hb = np.array([[(u, .55, zs), (u, yt - .012, zs), (u, yt, zs - .010), (u, yt, zs - .035), (u, yt - .012, zs - .045), (u, fl, zs - .045)] for u in xx]); me = Mesh(); grid(hb[:, :5], PAINT, mesh=me, hard=True); M.addm(me)
        me = Mesh(); grid(hb[:, 4:], m, mesh=me); M.addm(facing(me, (0, 1.2, -2)))
        # ribbed floor
        xs, ys = [], []; w = x - .045; nr = 8; p = 2 * w / nr
        for j in range(nr): u = -w + j * p; xs += [u, u + .10 * p, u + .18 * p, u + .60 * p, u + .68 * p]; ys += [0, 0, .013, .013, 0]
        xs.append(w); ys.append(0); G = np.array([[(u, fl + v, q) for u, v in zip(xs, ys)] for q in (zs - .04, zt - .005)]); me = Mesh(); grid(G, m, mesh=me, hard=True); M.addm(facing(me, (0, 4, -1.8)))
        for sx in (1, -1): box((sx * (x - .11), fl + .115, s.zr), (.21, .25, 1.02), m, .03, mesh=M, faces='xXYzZ')
        me = Mesh(); grid(np.array([[(-xt, fl, zt - .004), (xt, fl, zt - .004)], [(-xt, .55, zt - .004), (xt, .55, zt - .004)]]), DARK, mesh=me); M.addm(facing(me, (0, .6, -4)))
        for j in range(4): z = zs - .12 - j * (zs - zt - .2) / 3; [box((sx * (x - .02), fl + .20 if abs(z - s.zr) > .55 else 1.0, z), (.02, .012, .05), METAL, 0, mesh=M, faces='xXYyzZ') for sx in (1, -1)]
        # dark band behind the gap between cab and bed
        yy = np.linspace(.37, yt - .02, 8); xo = np.array([s.lo_x(zs, y) for y in yy]) - .028; me = Mesh(); grid(np.stack([np.stack([xo, yy, 0 * yy + zs + b['gap'] / 2 + q], 1) for q in (.035, -.035)], 1), DARK, mesh=me); H = Mesh(); H.addm(facing(me, (4, .8, zs))); M.addm(H.both())
        g['body'].addm(M); s.meta.setdefault('more', {})['bed'] = dict(y=round(fl + .013, 3), z0=round(zt + .005, 3), z1=round(zs - .045, 3), w=round(2 * (x - .05), 3))
        # tailgate
        ch = s.tchart = RollX(f, .92, -2.30, sgn=-1); yb = b['foot']; P = np.array([s.L.one(('r', xt - .004, yb)), s.L.one(('t', xt - .004, zt))]); v = ch.to2(P)[:, 1]; pg = soften(sbox(-xt + .004, v[0], xt - .004, v[1]), .010); s.tpoly = pg
        us = np.linspace(0, xt - .04, 7); R = arows(ch, us, 0 * us + v[0], 0 * us + v[1], b.get('nrow', 9), a0=12, smooth_=2); rows = [(np.vstack([(r[1:] * [-1, 1, 1])[::-1], r]), .025) for r in R]
        panel(g['trunk'], f, ch, Loop(ch.to3(densify(ring(pg), .01)), gap=s.GAP, prof=2), rows=rows)
        T = Mesh(); y1 = float(P[1, 1]) - .004; xi = xt - .012; tb = lambda y, z: [(u, y, z) for u in (-xi, xi)]
        me = Mesh(); grid(np.array([tb(y1, zt), tb(yb + .02, zt), tb(yb + .02, zt - .03)]), PAINT, mesh=me, hard=True); T.addm(facing(me, (0, .8, -1))); box((0, (y1 + yb) / 2 + .02, zt + .002), (2 * xi - .20, (y1 - yb) * .62, .008), m, .003, mesh=T, faces='xXyYZ')
        for sx in (1, -1): a = P[1] * [sx, 1, 1]; me = Mesh(); L = np.array([(sx * xi, y1, zt), (sx * xi, yb + .02, zt)]); q = s.L.cast('r', np.array([[sx * (xt - .006), y1 - .03], [sx * (xt - .006), yb + .01]])); grid(np.stack([L, q], 1), PAINT, mesh=me); T.addm(facing(me, (sx * 3, .9, zt)))
        q = s.L.one(('r', 0, b['handle'])); n_ = normals(f, q[None])[0]; R_ = frame(n_) @ np.eye(3); box(q + n_ * .004, (.235, .074, .020), DARK, .007, mesh=T, faces='xXyYz'); box(q + n_ * .013 + [0, .004, 0], (.155, .026, .014), PAINT, .006, mesh=T, faces='xXyYz')
        g['trunk'].addm(T)

    def lod_rear(s, M, kw):
        s.cowlstrip(M, 5); s.bridge(M, 3); k = s.k; b = k['bed']; ch = s.wallchart; lp = lambda pg: Loop(ch.to3(densify(ring(pg), .01)), **dict(kw, tol=.02))
        panel(M, ch.f, ch, lp(s.wall.buffer(.004)), [lp(s.window)], tol=0); panel(M, ch.f, ch, lp(s.window.buffer(.004)), mat=GLASS, tol=0)
        fl, x, zs, zt, xt = b['floor'], b['x'], b['seam'], b['tail'], b['xt']; tk = s.c['trunk']; y = float(np.interp(-1.8, tk[::-1][:, 2], tk[::-1][:, 1])) if False else float(s.L.one(('t', x + .02, -1.8))[1]); xe = x + .03
        me = Mesh(); m = b.get('m', INTER); grid(np.array([[(-xe, y, z), (-x, fl, z), (x, fl, z), (xe, y, z)] for z in (zs, zt)]), m, mesh=me, hard=True); grid(np.array([[(-xe, y, z), (xe, y, z)] for z in (zs + .02, zs - .04)]), PAINT, mesh=me); grid(np.array([[(-xe, y, zs - .04), (xe, y, zs - .04)], [(-xe, fl, zs - .04), (xe, fl, zs - .04)]]), m, mesh=me); grid(np.array([[(-xe, y, zt), (xe, y, zt)], [(-xe, fl, zt), (xe, fl, zt)]]), PAINT, mesh=me)
        M.addm(facing(me, (0, 2.0, -1.8))); ch = s.tchart; us = np.array([-.4, .4]); bb = s.tpoly.bounds
        panel(M, ch.f, ch, Loop(ch.to3(densify(ring(s.tpoly.buffer(.004)), .01)), **kw), rows=[(ch.to3(np.stack([us, 0 * us + bb[1] + (bb[3] - bb[1]) * t], 1)), .06) for t in (.4, .72)], tol=0)
        P = s.RK.one(('r', 0, k['fit']['plateR'])); pt.quad(M, P + [0, 0, -.03], (-.26, 0, 0), (0, .057, 0), DECAL + LOCK, k['fit']['uvR']); P = s.L.one(('f', 0, k['fit']['plateF'])); pt.quad(M, P + [0, 0, .035], (.26, 0, 0), (0, .057, 0), DECAL + LOCK, k['fit']['uvF'])
