"""Dizengoff Center from inside: the two spirals with their galleries, corridors, stairs, moving stairs, lifts, the passages under the street and the fronts of all shops. Plan: center_plan.py, outside: center.py
python center_in.py [A|B] [-dark] [-out=_try]   writes game/assets/landmarks/center_a.pack.json and center_b.pack.json (-dark = without the baked light, for quick looks)"""
from center_kit import *
F, H0 = C.F, C.H0; CEIL = 3.72; SHOPH = 3.0; ROOFZ = {'A': 14.0, 'B': 14.2}
FAR = 128
TILE = world(14, srgb('#f1e4cc')); CEIL_ = world(17, srgb('#f3efe6')); WHT = plain(1, srgb('#f4f2ee')); BAND = plain(1, srgb('#f6f4f0')); REDT = world(13, srgb('#8c3a33')); GREYT = world(27, (255, 250, 246)); GREYT2 = world(13, srgb('#5d5a5a')); BRONZEP = plain(2, srgb('#6a5a48')); STEPT = world(27, (225, 220, 214)); BADGE = plain(1, srgb('#6e1638')); BRICKC = world(28, srgb('#b99c82')); REDC = plain(1, srgb('#a81f22')); PANEB = glass((60, 74, 78)); POST = plain(2, srgb('#c4c8cc'))
UN, _ = C.place()
def poly(P): return Polygon([p[:2] for p in P]).buffer(0)
class House:
    def __init__(s, b):
        s.b = b; s.shut = []; s.rails = []; A = s.A = b == 'A'; s.L = C.LA if A else C.LB; s.W = C.WA if A else C.WB; o = (-1066., 272.) if A else (-1004., 296.); s.LOW = C.LOW_A if A else C.LOW_B; s.c = C.CA if A else C.CB; s.deck = 12.84 if A else 13.12         # no ceiling reaches the roof deck
        m = s.m = Model('center_'+b.lower(), *o, H0, seed=51 if A else 52); s.fl = m.group('floor', far=FAR, indoor=1., cell=2.6); s.wa = m.group('wall', far=FAR, indoor=1., cell=2.6); s.pa = m.group('parapet', far=FAR, indoor=1., cell=2.6); s.rl = m.group('rail', far=84, indoor=1.05); s.th = m.group('things', far=84, indoor=1.05); s.li = m.group('light', far=FAR, indoor=1.); s.badges = []
        # points of the plan that lie closer together than a finger make thousands of needle triangles: smooth every floor first
        clean = lambda g: (lambda q: g if q.is_empty else q)(g.simplify(.008).buffer(0)); m.cflat = (lambda f: lambda g, z, skew=None: f(clean(g), z, skew))(m.cflat)
        for g_ in (s.fl, s.wa): g_.flat = (lambda f: lambda mat, q, *a, **k: f(mat, clean(q), *a, **k))(g_.flat)
        s.cut = {k: [] for k in (-1, 0, 1, 2)}; s.gap = {k: [] for k in (-1, 0, 1, 2)}      # holes in the floors, places where the railing is open: (side, from, to)
        s.nodes = {}; s.lines = {k: [] for k in (-1, 0, 1, 2)}; s.done = {k: [] for k in (-1, 0, 1, 2)}         # walls and floors made so far, for closing()
    def up(s, z, d=.05): return min(z+CEIL+d, s.deck+.03)          # where a wall on a floor at height z ends
    # -------------------------------------------------------------- heights
    def border(s, k):
        """lines whose height a corridor takes over where it begins"""
        e = C.edges(s.b, k); N = ('ne', 'se', 'sw', 'sq.w', 'sq.e', 'ring.e', 'ring.w') if s.A else ('o', 'se', 'i', 'nw')
        if s.A and k < 0 and getattr(s, 'rampz', None): return [[(*o, z) for _, o, z in s.rampz]]+[e[n] for n in N if n not in ('se', 'sw')]          # the ramp to floor 1 passes before the corridors
        return [e[n] for n in N]
    def way(s, w, k):
        B = [(a, b) for L in s.border(k) for a, b in zip(L[:-1], L[1:])]; P = w.P; ws = [(a, b) for a, b in zip(P[:-1], P[1:])]
        def near(S, x, y):
            best = (1e9, 0.)
            for a, b in S:
                dx, dy = b[0]-a[0], b[1]-a[1]; l = dx*dx+dy*dy or 1.; t = max(0., min(1., ((x-a[0])*dx+(y-a[1])*dy)/l)); d = hypot(a[0]+dx*t-x, a[1]+dy*t-y)
                if d < best[0]: best = (d, a[2]+(b[2]-a[2])*t)
            return best
        def f(x, y):
            z = near(ws, x, y)[1]; d, zb = near(B, x, y); q = max(0., min(1., d/4.)); q = q*q*(3-2*q); return zb+(z-zb)*q
        return f
    # -------------------------------------------------------------- floors and ceilings
    def slab(s, g, z, k, fl=None, ce=None, holes=(), cell=2.6, ceil=True, solid=True):
        """floor of a plan shape and the ceiling over it; z = number or function"""
        s.done[k].append(g); f = z if callable(z) else (lambda x, y: z); H = unary_union([Polygon(h) for h in s.cut[k]]) if s.cut[k] else None; q = g.difference(H) if H else g; s.fl.flat(fl or TILE, q, 0., True, cell, solid, f if callable(z) else (lambda x, y: z))
        if ceil:
            up = s.cut.get(k+1) or []; r = g.difference(unary_union([Polygon(h) for h in up])) if up else g; s.fl.flat(ce or CEIL_, r, 0., False, cell*1.2, False, lambda x, y: min(f(x, y)+CEIL, s.deck))
    def strip(s, k, i0, i1, fl=None, ceil=True, on=None):
        """gallery between two stations of the loop; on = the floor it belongs to, when it is the end of the turn below"""
        L = s.L; m = s.m; n = L.n; s.done[k if on is None else on].append(Polygon([L.I[i % n] for i in range(i0, i1+1)]+[L.O[i % n] for i in range(i1, i0-1, -1)]).buffer(0))
        for i in range(i0, i1):
            a, b, c, d = L.I[i % n], L.I[(i+1) % n], L.O[(i+1) % n], L.O[i % n]; z0, z1 = L.z(i, k), L.z(i+1, k); q = [(*a, z0), (*d, z0), (*c, z1), (*b, z1)]; w = hypot(d[0]-a[0], d[1]-a[1]); nn = max(1, round(w/2.6))
            for j in range(nn):
                t0, t1 = j/nn, (j+1)/nn; p = [lerp(q[0], q[1], t0), lerp(q[0], q[1], t1), lerp(q[3], q[2], t1), lerp(q[3], q[2], t0)]
                if (p[1][0]-p[0][0])*(p[3][1]-p[0][1])-(p[1][1]-p[0][1])*(p[3][0]-p[0][0]) < 0: p = [p[3], p[2], p[1], p[0]]
                s.fl.quad(fl or TILE, *p, (0, 0, 1))
                if ceil: s.fl.quad(CEIL_, *[(v[0], v[1], v[2]+CEIL) for v in p[::-1]], (0, 0, -1))
            m.cquad(*q)
    def lamps(s, P, zf, step=2.6, r=.11):
        """round lamps under a ceiling along a plan line"""
        L = [hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(P[:-1], P[1:])]; T = sum(L); n = max(1, round(T/step))
        for i in range(n):
            u = T*(i+.5)/n; j = 0
            while j < len(L)-1 and u > L[j]: u -= L[j]; j += 1
            p = lerp(P[j], P[j+1], u/L[j]); z = min((p[2] if len(p) > 2 else zf)+CEIL, s.deck); s.li.lamps([p[:2]], z, r, seg=7); s.m.light(p[0], p[1], z-.25, (255, 236, 206), 1.)
    # -------------------------------------------------------------- walls and shop fronts along an edge
    def edge(s, k, name, E, pub):
        E = [tuple(map(float, p)) for p in E]; L = C.length(E); I = C.free(E, pub.difference(LineString([p[:2] for p in E]).buffer(.02))); U = [u for u in UN if u.b == s.b and u.k == k and u.edge == name]; ln = LineString([p[:2] for p in E]); X = sorted((ln.project(Point(u.a)), ln.project(Point(u.c)), u) for u in U) if U else []; at = lambda q: C.along(E, max(0., min(L, q)))
        def wall(a, b):
            if b-a < .02: return
            s.lines[k].append(LineString([at(a)[:2], at(b)[:2]]) if name not in ('ne', 'ring.e', 'ring.w', 'ring.i', 'ring.n', 'o', 'i') else LineString([at(a+(b-a)*i/8)[:2] for i in range(9)])); S = [a]+[t for t in np.cumsum([hypot(q[0]-p[0], q[1]-p[1]) for p, q in zip(E[:-1], E[1:])]) if a+.05 < t < b-.05]+[b]
            for u, v in zip(S[:-1], S[1:]):
                p, q = at(u), at(v); n = max(1, round((v-u)/2.6))
                for j in range(n):
                    c, d = lerp(p, q, j/n), lerp(p, q, (j+1)/n)
                    for z0, z1, mt in ((-.05, .14, STEEL), (.14, 1.9, WHT), (1.9, CEIL+.05, WHT)): s.wa.quad(mt, (c[0], c[1], c[2]+z0), (d[0], d[1], d[2]+z0), (d[0], d[1], min(d[2]+z1, s.deck+.03)), (c[0], c[1], min(c[2]+z1, s.deck+.03)))
                r = ((q[1]-p[1]), -(q[0]-p[0])); l = hypot(*r) or 1; s.m.cwall((p[0]+q[0])/2-r[0]/l*.1, (p[1]+q[1])/2-r[1]/l*.1, min(p[2], q[2])-.2, v-u, .2, s.up(max(p[2], q[2]), 0.)-min(p[2], q[2])+.2, math.atan2(q[1]-p[1], q[0]-p[0]))
        done = []
        for i0, i1 in I:
            t = i0
            for a, b, u in X:
                if b < i0+.3 or a > i1-.3 or u in done: continue
                done.append(u); a = max(a, i0-.3); wall(t, a); t = b; s.front(u, at(a), at(b), [at(a)]+[p for p, q in zip(E, np.cumsum([0]+[hypot(q[0]-p[0], q[1]-p[1]) for p, q in zip(E[:-1], E[1:])])) if a+.05 < q < b-.05]+[at(b)])
            wall(t, i1)
    def front(s, u, p, q, arc_):
        """what the house gives to a shop: sill, sign band in the colour of the shop, little pieces of wall, floor and ceiling between the corridor and the straight front"""
        a, c, z = u.a, u.c, u.z; col = plain(1, srgb(u.s['bg'])); g = s.wa; tp = (lambda w, z_: max(s.up(z_, .04), s.over(*w[:2]))) if u.k < 0 else (lambda w, z_: s.up(z_, .04)); za, zc = tp(a, p[2]), tp(c, q[2]); lo = min(p[2], q[2])-.1
        g.quad(DARK, (*a, lo), (*c, lo), (*c, z), (*a, z)); g.quad(col, (*a, z+SHOPH), (*c, z+SHOPH), (*c, max(zc, z+SHOPH+.05)), (*a, max(za, z+SHOPH+.05)))
        for (e, f) in ((p, a), (c, q)):
            if hypot(e[0]-f[0], e[1]-f[1]) > .03: s.lines[u.k].append(LineString([e[:2], f[:2]])); s.m.cquad((*e[:2], z-.2), (*f[:2], z-.2), (*f[:2], s.up(z, 0.)), (*e[:2], s.up(z, 0.))); zz = p[2] if f is a else q[2]; g.quad(WHT, (*e[:2], zz-.05), (*f[:2], zz-.05), (*f[:2], tp(f, zz)), (*e[:2], tp(e, zz)))
        R = [v[:2] for v in arc_]; ar = Polygon([a]+[tuple(v) for v in R]+[c]).buffer(0) if len(R) > 2 else None
        if ar is not None and ar.area > .05:
            left = sum((x1-x0)*(y1+y0) for (x0, y0), (x1, y1) in zip(R, R[1:]+[R[0]])) > 0          # the front lies behind the line of the corridor
            if (u.t[0]*(R[len(R)//2][1]-a[1])-u.t[1]*(R[len(R)//2][0]-a[0])) < 0: s.fl.flat(TILE, ar.buffer(.02), z-.004, True, None, True); s.fl.flat(CEIL_, ar.buffer(.02), s.up(z, 0.), False)
    # -------------------------------------------------------------- parapet on the side of the hall
    def parapet(s, P, open_=(), low=-.78, cap=.26, badge=None, face=None, down=None, lean=False):
        """white band from the ceiling below up to a hand over the floor, glass and steel above it. P = [(x, y, z)] with the hall on the right; down = height the band reaches at least (under a rising gallery the ceiling below stays level)"""
        P = [P[0]]+[q for p, q in zip(P[:-1], P[1:]) if hypot(q[0]-p[0], q[1]-p[1]) > .01]; nr = lambda p, q: (lambda l: ((q[1]-p[1])/l, -(q[0]-p[0])/l))(hypot(q[0]-p[0], q[1]-p[1])); S_ = [nr(p, q) for p, q in zip(P[:-1], P[1:])]; lw = lambda w: low if down is None else min(low, down-w[2])
        def off(u, i):
            """direction away from the hall at u on segment i; at a corner halfway between both neighbours, so that the bands meet"""
            for j, k in ((i-1, L[i]), (i+1, L[i+1])):
                if abs(u-k) < .01 and 0 <= j < len(S_):
                    c_ = S_[i][0]*S_[j][0]+S_[i][1]*S_[j][1]
                    if c_ > -.3: return ((S_[i][0]+S_[j][0])/(1+c_), (S_[i][1]+S_[j][1])/(1+c_))
            return S_[i]
        L = np.cumsum([0]+[hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(P[:-1], P[1:])]); T = L[-1]; O = [(a, b) for a, b in open_]; g = s.pa; cuts_ = sorted({0., T, *[v for v in L], *[max(0., min(T, a)) for o in O for a in o]}); run = []
        for u, v in zip(cuts_[:-1], cuts_[1:]):
            if v-u < .01: continue
            p, q = C.along(P, u), C.along(P, v); i_ = max(0, min(len(S_)-1, int(np.searchsorted(L, (u+v)/2))-1)); r, rp, rq = S_[i_], off(u, i_), off(v, i_); is_ = any(a-.01 <= u and v <= b+.01 for a, b in O); c = 0. if is_ else cap; e = lambda w, d, z: (lambda n_: (w[0]-n_[0]*d, w[1]-n_[1]*d, w[2]+z))(rp if w is p else rq if w is q else r); fm = face or BAND
            g.quad(fm, e(p, 0, lw(p)), e(q, 0, lw(q)), e(q, 0, c), e(p, 0, c)); g.quad(fm, e(p, .0, low), e(p, .16, low), e(q, .16, low), e(q, .0, low), (0, 0, -1)) if low < -.9 else None
            if not is_:                                            # the end of the band has a face, too
                for w, k in ((p, u), (q, v)):
                    if k < .01 or k > T-.01 or any(abs(k-t) < .01 for a in O for t in a): g.quad(fm, e(w, 0, -.02), e(w, .16, -.02), e(w, .16, c), e(w, 0, c))
                if v > T-.01: s.rl.box(POST, *e(q, .08, c-.02), .05, .02, .88, math.atan2(q[1]-p[1], q[0]-p[0]), 'nsew')
            if is_: s.pa.quad(STEEL, e(p, 0, .004), e(q, 0, .004), e(q, .2, .004), e(p, .2, .004), (0, 0, 1)); continue
            g.quad(fm, e(p, 0, c), e(q, 0, c), e(q, .16, c), e(p, .16, c), (0, 0, 1)); g.quad(fm, e(q, .16, -.02), e(p, .16, -.02), e(p, .16, c), e(q, .16, c)); m = s.m; m.cquad(e(p, .05, -.1), e(q, .05, -.1), e(q, .05, 1.14), e(p, .05, 1.14)); run.append((e(p, .08, c), e(q, .08, c)))
            g.quad(PANEB, e(p, .08, c+.06), e(q, .08, c+.06), e(q, .08, c+.78), e(p, .08, c+.78)); s.rl.tube(POST, e(p, .08, c+.86), e(q, .08, c+.86), .026, 6); n = max(1, round((v-u)/1.5))
            for i in range(n): w = lerp(p, q, i/n); s.rl.box(POST, *e(w, .08, c-.02), .05, .02, .88, math.atan2(q[1]-p[1], q[0]-p[0]), 'nsew')
        if lean:                                                    # places where somebody leans and looks down
            for u in np.arange(1.6, T-1., 2.3):
                if any(a-.9 < u < b+.9 for a, b in O): continue
                p, q = C.along(P, u-.05), C.along(P, u+.05); l_ = hypot(q[0]-p[0], q[1]-p[1]); r = ((q[1]-p[1])/l_, -(q[0]-p[0])/l_); s.rails.append([round(p[0]-r[0]*.52-s.m.ox, 2), round(p[2], 2), round(s.m.oy-(p[1]-r[1]*.52), 2), round(s.m.yaw(math.atan2(r[1], r[0])), 3)])
        if badge:
            for u in np.arange(4., T-2., 11.):
                if any(a-.6 < u < b+.6 for a, b in O): continue
                p, q = C.along(P, u-.05), C.along(P, u+.05); r = math.atan2(-(q[0]-p[0]), q[1]-p[1]); x, y = p[0]+cos(r)*-.05, p[1]+sin(r)*-.05; disc(s.th, x, y, p[2]+cap+.46, r, .155, BADGE, d=.012, seg=14); s.badges.append(dict(p=[round(x+cos(r)*.02-s.m.ox, 2), round(p[2]+cap+.46, 2), round(s.m.oy-y-sin(r)*.02, 2)], a=s.m.yaw(r), t=badge))
    def column(s, x, y, z0, z1, w=.7, d=.7, ang=0., mat=None): s.wa.box(mat or WHT, x, y, z0, w, d, z1-z0, ang, 'nsew'); s.m.cbox(x, y, z0, w, d, z1-z0, ang)
    # -------------------------------------------------------------- stairs in two flights with a round landing
    def dogleg(s, x, y, ang, z0, z1, w=2., gap=.5, core=None, first=1, soff=None):
        """starts at the edge (x, y middle, the flights go along ang and come back); first = side of the lower flight (1 = left)"""
        n = round((z1-z0)/.171); n1 = n//2; rise = (z1-z0)/n; run = .29; W = (w+gap)/2; Lr = n1*run; m = s.m
        with m.at(x, y, 0, ang):
            zl = z0+n1*rise; g = s.wa; s.wa.stairs(0, first*W, z0, 0., w, n1, rise, run, STEPT, WHT, nose=STEEL); n2 = n-n1; s.wa.stairs(Lr+.0, -first*W, zl, pi, w, n2, rise, Lr/n2, STEPT, WHT, nose=STEEL)
            R = w+gap/2; Q = [(Lr, -R)]+[(Lr+R*.92*cos(a), R*sin(a)) for a in np.linspace(-pi/2, pi/2, 13)]+[(Lr, R)]; pl = Polygon(Q).buffer(0); s.fl.flat(TILE, pl, zl, True, None, True); s.wa.flat(WHT, pl, zl-.34, False)
            P = [(Lr+R*.92*cos(a), R*sin(a), zl) for a in np.linspace(-pi/2, pi/2, 13)]; s.parapet([m.pt((*p[:2], 0))[:2]+(p[2],) for p in P][::1] if False else P, low=-.55, cap=.30)
            for sg, za, zb in ((first, z0, zl), (-first, z1, zl)):
                yy = sg*(W+w/2-.03); Pa = [(0, yy, za+.1), (Lr, yy, zb+.05)]; Pb = Pa if sg < 0 else Pa[::-1]
                a, b = Pb; s.wa.quad(WHT, (a[0], a[1], a[2]-.45), (b[0], b[1], b[2]-.45), (b[0], b[1], b[2]+.30), (a[0], a[1], a[2]+.30)); s.wa.quad(WHT, (b[0], b[1]*.985, b[2]-.1), (a[0], a[1]*.985, a[2]-.1), (a[0], a[1]*.985, a[2]+.30), (b[0], b[1]*.985, b[2]+.30)); s.pa.quad(PANEB, (a[0], a[1]*.99, a[2]+.36), (b[0], b[1]*.99, b[2]+.36), (b[0], b[1]*.99, b[2]+1.0), (a[0], a[1]*.99, a[2]+1.0)); s.rl.tube(POST, (a[0], a[1]*.99, a[2]+1.08), (b[0], b[1]*.99, b[2]+1.08), .026, 6); m.cquad((a[0], a[1], a[2]-.2), (b[0], b[1], b[2]-.2), (b[0], b[1], b[2]+1.2), (a[0], a[1], a[2]+1.2))
                yo = sg*(W+w/2-.02); m.cquad((-.05, yo, za-.4), (Lr+.05, yo, zb-.4), (Lr+.05, yo, zb+1.15), (-.05, yo, za+1.15)); yi = sg*(gap/2+.02); s.rl.tube(POST, (0, yi, za+1.02), (Lr, yi, zb+1.0), .024, 6); m.cquad((0, yi, za-.2), (Lr, yi, zb-.2), (Lr, yi, zb+1.1), (0, yi, za+1.1)); [s.rl.box(POST, Lr*(i+.5)/5, yi, za+(zb-za)*(i+.5)/5+.05, .03, .03, .95, 0, 'nsew') for i in range(5)]
            for x_, z_ in ((.02, z0), (.02, z1), (Lr-.02, zl)): s.wa.box(WHT, x_, 0, z_-.35, .10, gap+.06, .62, 0); s.rl.tube(POST, (x_, -gap/2, z_+1.0), (x_, gap/2, z_+1.0), .024, 6); m.cquad((x_, -gap/2-.02, z_-.4), (x_, gap/2+.02, z_-.4), (x_, gap/2+.02, z_+1.15), (x_, -gap/2-.02, z_+1.15))
            a, b, c, d = m.pt((-.6, first*W, 0)), m.pt((Lr+.5, first*W, 0)), m.pt((Lr+.5, -first*W, 0)), m.pt((-.6, -first*W, 0))
        N = [m.node(a[0], a[1], z0), m.node(b[0], b[1], zl), m.node(c[0], c[1], zl), m.node(d[0], d[1], z1)]; [m.link(p, q) for p, q in zip(N[:-1], N[1:])]; return N
    # -------------------------------------------------------------- all together
    def build(s):
        A, L, m = s.A, s.L, s.m; n = L.n; at = L.at
        if A:
            i0, i1 = at['nw']; p, q = L.I[i0], L.I[i1 % n]; l = hypot(q[0]-p[0], q[1]-p[1]); t = ((q[0]-p[0])/l, (q[1]-p[1])/l); inn = (t[1], -t[0]); s.st = (lerp(p, q, .60), math.atan2(inn[1], inn[0])); sq = C.square(0); cx, cy = sq.representative_point().coords[0]; mid = lerp(L.O[i0], L.O[i1 % n], .5); oc = (mid[0]-inn[0]*4.6, mid[1]-inn[1]*4.6); s.esc = (oc, math.atan2(t[1], t[0]))
            hole = lambda x0, x1, y: [(oc[0]+t[0]*a-inn[0]*b, oc[1]+t[1]*a-inn[1]*b) for a, b in ((x0, -y), (x1, -y), (x1, y), (x0, y))]
            for k in (0, 1, 2): s.cut[k].append(hole(-4.1, 4.1, 1.62))
        else: s.st = None
        for k in (-1, 0, 1, 2): s.floor(k)
        s.hall(); s.ways(); s.extra(); [s.closing(k, C.public(s.b, k)) for k in (-1, 0, 1, 2)]; s.gates(); s.furnish(); s.sweep(); m.extra = {'badges': s.badges, 'stalls': s.stalls, 'rails': s.rails}; (s.roofdoor(), s.directory(), s.steps()) if not A else None
        return m
    def floor(s, k):
        A, L, m = s.A, s.L, s.m; n = L.n; at = L.at; z = s.LOW if k < 0 else k*F; low = GREYT2 if k < 0 else TILE; pub = C.public(s.b, k)
        if A:
            rg = Polygon(ring(circle(*C.CA, C.RING[1], 48))).difference(Polygon(ring(circle(*C.CA, C.RING[0]-.02, 48)))); sq = C.square(k).difference(Point(*C.CA).buffer(C.RING[1]-.02, 24)); s.slab(rg, z, k); s.slab(sq, z, k); i0, i1 = at['nw']; nw = Polygon([L.I[i % n] for i in range(i0, i1+1)]+[L.O[i % n] for i in range(i1, i0-1, -1)]).buffer(.0)
            if k >= 0: s.strip(k-1 if k else -1, i0, i1, on=k); base = [rg, sq, L.P]
            else: base = [rg, sq, L.P]
            s.lamps(C.ring(0, 360, 17., z), z)
            if k < 0:                                             # floor of the hall in bands of red and black; ramp up to floor 1 along the straight side, its beginning along the end of the hall
                r0, r1 = at['sw']; s0, s1 = at['se']; E = C.edges('A', -1); hl = L.P; s.done[-1].append(hl); rmp = Polygon([L.I[i % n] for i in range(s0, r1+1)]+[L.O[i % n] for i in range(r1, s0-1, -1)]).buffer(.0); s.bands(hl.difference(rmp), z, rad(20)); LI = L.I
                len_ = lambda P: np.cumsum([0]+[hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(P[:-1], P[1:])]); S = len_([L.I[i % n] for i in range(s0, r1+1)]); se = S[s1-s0]; zz = lambda q: s.LOW+(-3.4-s.LOW)*q/se if q < se else -3.4*(1-(q-se)/(S[-1]-se)); s.rampz = [(L.I[(s0+i) % n], L.O[(s0+i) % n], zz(S[i])) for i in range(len(S))]
                for (a, b, za), (c, d, zc) in zip(s.rampz[:-1], s.rampz[1:]):
                    for j in (0, 1): q = [(*lerp(a, b, j/2), za), (*lerp(a, b, j/2+.5), za), (*lerp(c, d, j/2+.5), zc), (*lerp(c, d, j/2), zc)]; q = q if (q[1][0]-q[0][0])*(q[3][1]-q[0][1])-(q[1][1]-q[0][1])*(q[3][0]-q[0][0]) > 0 else q[::-1]; s.fl.quad(TILE, *q, (0, 0, 1))
                    m.cquad((*a, za), (*b, za), (*d, zc), (*c, zc))
                s.done[-1].append(rmp); s.parapet([(*a, za) for a, b, za in s.rampz], low=-.8, open_=[(0, 1.2)], badge=None); zr = s.rampz; [s.pa.quad(BAND, (*p[0], s.LOW-.1), (*q[0], s.LOW-.1), (*q[0], q[2]-.7), (*p[0], p[2]-.7)) for p, q in zip(zr[:-1], zr[1:])]
                for p, q in zip(zr[:-1], zr[1:]): m.cquad((*p[0], s.LOW-.1), (*q[0], s.LOW-.1), (*q[0], q[2]), (*p[0], p[2])) if max(p[2], q[2])-s.LOW > .35 else None
                p, q = zr[-1][0], zr[-1][1]; s.wa.quad(WHT, (*q, s.LOW-.05), (*p, s.LOW-.05), (*p, -.02), (*q, -.02)); s.wa.quad(WHT, (*p, s.LOW-.05), (*q, s.LOW-.05), (*q, -.02), (*p, -.02)); m.cquad((*p, s.LOW-.1), (*q, s.LOW-.1), (*q, -.02), (*p, -.02))      # under the upper end of the ramp
            else:
                for nm in ('ne', 'se', 'sw'): s.strip(k, *L.run(nm, k))
        else:
            base = [L.P]
            if k >= 0:
                for nm in ('o', 'se', 'i'): s.strip(k, *L.run(nm, k))
                if k == 0: s.flatnw()
                else: s.strip(k-1, *at['nw'], on=k)
            else: s.bands(L.P, z, None); s.done[-1].append(L.P)
        for w in s.W[k]:
            f = s.way(w, k); W_ = w.poly.union(C.reach(s.b, w)).buffer(.01) if k > 0 and w.name in ('nb', 'sb') else w.poly; f = (lambda x, y, f=f, h=(C.PA if s.A else C.PB): f(x, y)-(.012 if not h.contains(Point(x, y)) else 0.)) if k > 0 and w.name in ('nb', 'sb') else f
            g = W_.difference(unary_union(base).buffer(.01)); s.slab(g, f, k, fl=TILE if k >= 0 else GREYT2); P = [(*p[:2], f(p[0], p[1])) for p in dens3(w.P, 2.6)]; s.lamps([p for p in P if g.buffer(.1).contains(Point(p[:2]))] or P[-2:], 0)
        if k >= 0 or True:
            for i in range(0, n, 1):
                nm = L.N[i]
                if k < 0 and (A and nm in ('se', 'sw', 'nw') or not A): continue
            sides = (('ne', 'se', 'sw') if k >= 0 else ('ne',)) if A else (('o', 'se', 'i') if k >= 0 else ('o', 'i'))
            for nm in sides:
                a, b = L.run(nm, k); P = [(*lerp(L.I[i % n], L.O[i % n], .55), s.LOW if k < 0 else L.z(i, k)) for i in range(a, b+1)]; s.lamps(P, 0)
            if k >= 0: a, b = at['nw']; s.lamps([(*lerp(L.I[i % n], L.O[i % n], .5), k*F) for i in range(a, b+1)], 0)
        for name, e in C.edges(s.b, k).items():
            if name.split('.')[0] not in {w.name for w in s.W[k]} | {'ring', 'sq', 'ne', 'se', 'sw', 'o', 'i', 'nw'}: continue
            if name == 'nw' and not A and k == 0: e = [(p[0], p[1], 0.) for p in e]
            elif name == 'nw' and not A and k > 0: a, b = at['nw']; e = [(*L.O[i % n], L.z(i, k-1)) for i in range(a, b+1)]
            s.edge(k, name, e, pub)
    def over(s, x, y):
        """floor 1 over a place of floor -1: its gallery rises, so the walls below have to follow"""
        if getattr(s, 'pub0', None) is None: s.pub0 = C.public(s.b, 0)
        return s.zat(0, x, y)-.01 if s.pub0.distance(Point(x, y)) < 2.5 else -9.
    def zat(s, k, x, y):
        """height of the floor k at a place of the plan"""
        p = Point(x, y); L = s.L; n = L.n; best = (1e9, 0.); z = s.LOW if k < 0 else k*F
        for w in s.W[k]:
            d = w.poly.distance(p)
            if d < best[0]-.01: best = (d, s.way(w, k)(x, y))
        if s.A: d = min(C.square(k).distance(p), abs(hypot(x-C.CA[0], y-C.CA[1])-17.)-2.5 if abs(hypot(x-C.CA[0], y-C.CA[1])-17.) > 2.5 else 0.); best = (d, z) if d < best[0]-.01 else best
        if k < 0:
            if s.A:
                for (a, b, za), (c, d, zc) in zip(s.rampz[:-1], s.rampz[1:]):
                    if Polygon([a, b, d, c]).buffer(.12).contains(p): m0, m1 = lerp(a, b, .5), lerp(c, d, .5); l = (m1[0]-m0[0])**2+(m1[1]-m0[1])**2 or 1; t = max(0., min(1., ((x-m0[0])*(m1[0]-m0[0])+(y-m0[1])*(m1[1]-m0[1]))/l)); return za+(zc-za)*t
                for n in 'ns':
                    g, M = C.under(n)
                    if g.distance(p) < .1 and best[0] > .02: a, c = M.P[1], M.P[2]; t = max(0., min(1., ((x-a[0])*(c[0]-a[0])+(y-a[1])*(c[1]-a[1]))/((c[0]-a[0])**2+(c[1]-a[1])**2))); return a[2]+(c[2]-a[2])*t
            return best[1] if best[0] < L.P.distance(p) else z
        for i in range(n):
            a, b, c, e = L.I[i], L.I[(i+1) % n], L.O[(i+1) % n], L.O[i]; nw = L.N[i] == 'nw'
            if k == 2 and not nw and i >= L.end: continue
            kk = k-1 if nw and (k or s.A) else k; d = Polygon([a, b, c, e]).buffer(0).distance(p)
            if d < best[0]-.01:
                m0, m1 = lerp(a, e, .5), lerp(b, c, .5); l = (m1[0]-m0[0])**2+(m1[1]-m0[1])**2 or 1; t = max(0., min(1., ((x-m0[0])*(m1[0]-m0[0])+(y-m0[1])*(m1[1]-m0[1]))/l)); z0, z1 = (0., 0.) if nw and not s.A and k == 0 else (L.z(i, kk), L.z(i+1, kk)); best = (d, z0+(z1-z0)*t)
        return best[1]
    def closing(s, k, pub):
        """walls along everything of the border that has none yet, floor in the slits between the pieces: nobody can fall or look out of the house"""
        L = s.L; P = shapely.geometry.polygon.orient(max(pub.geoms, key=lambda q: q.area) if pub.geom_type != 'Polygon' else pub, 1.); EG = C.edges(s.b, k)
        def sag(u):                                              # how far the line of the corridor runs behind a straight front
            ln = LineString([p[:2] for p in EG[u.edge]]); t0, t1 = sorted((ln.project(Point(u.a)), ln.project(Point(u.c)))); f = LineString([u.a, u.c]); return max([f.distance(ln.interpolate(t0+(t1-t0)*i/12)) for i in range(13)])
        def parts(R_):
            """the border inside a region, in pieces of a hand"""
            for r in [P.exterior]+list(P.interiors):
                q = r.intersection(R_)
                for g_ in ([q] if q.geom_type == 'LineString' else [t for t in getattr(q, 'geoms', []) if t.geom_type == 'LineString']):
                    if g_.is_empty or g_.length < .01: continue
                    n_ = max(1, int(g_.length/.1)); V = [g_.interpolate(i/n_, normalized=True).coords[0] for i in range(n_+1)]
                    for (x0, y0), (x1, y1) in zip(V[:-1], V[1:]): l_ = hypot(x1-x0, y1-y0) or 1; yield (x0, y0), (x1, y1), ((x1-x0)/l_, (y1-y0)/l_)
        def along_(R_, t): return [LineString([p, q]).buffer(.012) for p, q, d in parts(R_) if abs(d[0]*t[0]+d[1]*t[1]) > .55]          # only what runs along the front or the little wall, not the wall that meets it at a corner
        skip = []
        for q in s.lines[k]: (x0, y0), (x1, y1) = q.coords[0], q.coords[-1]; l_ = hypot(x1-x0, y1-y0) or 1; skip += along_(q.buffer(.17, cap_style=2), ((x1-x0)/l_, (y1-y0)/l_))
        for u in UN:
            if u.b == s.b and u.k == k and not u.street: skip += along_(LineString([(u.a[0]-u.t[0]*.02, u.a[1]-u.t[1]*.02), (u.c[0]+u.t[0]*.02, u.c[1]+u.t[1]*.02)]).buffer(.45+sag(u), cap_style=2), u.t)
        for w in s.W[k]:
            if k == 0: skip.append(LineString([w.L[-1][:2], w.R[-1][:2]]).buffer(.5, cap_style=2))
            elif k > 0 and w.name in ('nb', 'sb'):               # the wall of the house at the end of a bridge: open only as wide as the corridor
                a, b = C.WALL[(s.b, w.name)]; r = C.reach(s.b, w); side = 1 if Polygon([a, b, (P.centroid.x, P.centroid.y)]).exterior.is_ccw else -1; l_ = hypot(b[0]-a[0], b[1]-a[1]); n_ = ((b[1]-a[1])/l_*side, -(b[0]-a[0])/l_*side); O_ = lambda p, d: (p[0]+n_[0]*d, p[1]+n_[1]*d); skip.append(Polygon([O_(a, .3), O_(b, .3), O_(b, .9), O_(a, .9)])); z = C.NB[k-1] if w.name == 'nb' else C.SB[k-1]; rest_ = LineString([a, b]).difference(r.buffer(.02))
                for q in (rest_.geoms if rest_.geom_type == 'MultiLineString' else [rest_]):
                    c = list(q.coords); (x0, y0), (x1, y1) = c[0], c[-1]
                    if hypot(x1-x0, y1-y0) > .05: s.wa.quad(INNER, (x0, y0, z-.1), (x1, y1, z-.1), (x1, y1, z+4.1), (x0, y0, z+4.1)); m_ = s.m; m_.cquad((x0, y0, z-.4), (x1, y1, z-.4), (x1, y1, z+4.2), (x0, y0, z+4.2))
            elif k < 0 and not s.A and w.name in ('nb', 'sb'): skip.append(LineString([w.L[-1][:2], w.R[-1][:2]] if w.name == 'nb' else [w.L[0][:2], w.R[0][:2]]).buffer(1.8, cap_style=2))
        if k >= 0: skip.append(LineString(L.I+[L.I[0]]).buffer(.35))
        else:                                                       # the mouth of a passage: only where the other house goes on behind the line, no slits beside it
            U = C.public('B' if s.A else 'A', -1); U2, P2 = U.buffer(.02), P.buffer(-.02)
            for (x0, y0), (x1, y1), d in parts(U.buffer(.3)):
                if any(U2.contains(q) and not P2.contains(q) for q in (Point((x0+x1)/2+d[1]*t, (y0+y1)/2-d[0]*t) for t in (.36, -.36))): skip.append(LineString([(x0, y0), (x1, y1)]).buffer(.03))
        sk = unary_union(skip); tot = 0.
        for r in [P.exterior]+list(P.interiors):
            left = r.difference(sk)
            for q in ([left] if left.geom_type == 'LineString' else [g for g in getattr(left, 'geoms', []) if g.geom_type == 'LineString']):
                if q.length < .02: continue
                tot += q.length; V = dens3([(*p, 0.) for p in q.coords], 2.6)
                for a, b in zip(V[:-1], V[1:]):
                    if hypot(b[0]-a[0], b[1]-a[1]) < .01: continue
                    za, zb = s.zat(k, *a[:2]), s.zat(k, *b[:2]); d = hypot(b[0]-a[0], b[1]-a[1]); e = ((b[0]-a[0])/d*.09, (b[1]-a[1])/d*.09); a, b = (a[0]-e[0], a[1]-e[1]), (b[0]+e[0], b[1]+e[1])
                    ta, tb = (max(CEIL+.05, s.over(*q[:2])-zq) if k < 0 else CEIL+.05 for q, zq in ((a, za), (b, zb)))
                    for z0, z1, z2, mt in ((-.05, .14, .14, STEEL), (.14, ta, tb, WHT)): s.wa.quad(mt, (*b, zb+z0), (*a, za+z0), (*a, min(za+z1, s.deck+.03)), (*b, min(zb+z2, s.deck+.03)))
                    s.m.cquad((*b, zb-.3), (*a, za-.3), (*a, s.up(za)), (*b, s.up(zb))); s.shut.append(((za+zb)/2, LineString([a[:2], b[:2]])))
        hall = unary_union(s.done[k]).buffer(.004); rest = P.buffer(-.01).difference(hall); area = 0.
        for q in (rest.geoms if rest.geom_type == 'MultiPolygon' else [rest]):
            if q.is_empty or q.area < .0015 or q.geom_type != 'Polygon': continue
            c = q.representative_point(); z = s.zat(k, c.x, c.y); area += q.area
            if k < 0 and s.A: h = lambda x, y: s.zat(-1, x, y); s.fl.flat(GREYT2, q.buffer(.04), 0., True, 2.6, True, lambda x, y: h(x, y)-.012); s.fl.flat(CEIL_, q.buffer(.04), 0., False, 2.6, False, lambda x, y: s.up(h(x, y), .01))          # the passages slope: a long gap beside one follows its floor
            else: s.fl.flat(TILE if k >= 0 else GREYT2, q.buffer(.04), z-.012, True, None, True); s.fl.flat(CEIL_, q.buffer(.04), s.up(z, .01), False)
        print(s.b, 'floor', k, 'closed', round(tot, 1), 'm of walls,', round(area, 2), 'm2 of floor')
    def bands(s, g, z, ang):
        """floor -1: stripes of dark red and black stone, straight in A, round in B"""
        if ang is None:
            for i in range(40):
                r0, r1 = 12+i*1.25, 13.25+i*1.25; q = Point(*C.CB).buffer(r1, 40).difference(Point(*C.CB).buffer(r0, 40)).intersection(g)
                if not q.is_empty: s.fl.flat(REDT if i % 3 == 1 else GREYT2 if i % 3 else GREYT, q, z, True, 3.)
        else:
            x0, y0 = g.centroid.coords[0]; d = (cos(ang), sin(ang)); e = (-d[1], d[0])
            for i in range(-45, 46): a, b = i*1.3, i*1.3+1.3; q = Polygon([(x0+d[0]*u+e[0]*v, y0+d[1]*u+e[1]*v) for u, v in ((a, -80), (b, -80), (b, 80), (a, 80))]).intersection(g); q.is_empty or s.fl.flat(REDT if i % 3 == 1 else GREYT2 if i % 3 else GREYT, q, z, True, 3.)
        s.m.cflat(g, z)
    def flatnw(s):
        L = s.L; a, b = L.at['nw']; n = L.n; s.done[0].append(Polygon([L.I[i % n] for i in range(a, b+1)]+[L.O[i % n] for i in range(b, a-1, -1)]).buffer(0))
        for i in range(a, b): p, q, r, t = L.I[i % n], L.I[(i+1) % n], L.O[(i+1) % n], L.O[i % n]; v = [(*x, 0.) for x in (p, t, r, q)]; v = v if (v[1][0]-v[0][0])*(v[3][1]-v[0][1])-(v[1][1]-v[0][1])*(v[3][0]-v[0][0]) > 0 else v[::-1]; s.fl.quad(TILE, *v, (0, 0, 1)); s.fl.quad(CEIL_, *[(x[0], x[1], CEIL-.72) for x in v[::-1]], (0, 0, -1)); s.m.cquad(*v)
    def side(s, nm, k, zf=None): a, b = s.L.run(nm, k) if nm != 'nw' else s.L.at[nm]; n = s.L.n; return [(*s.L.I[i % n], zf if zf is not None else s.L.z(i, k)) for i in range(a, b+1)]
    def hall(s):
        """parapets of all galleries, stair, wall up to the roof light"""
        A, L, m = s.A, s.L, s.m; b = s.b
        if A:
            (x, y), an = s.st; nwL = C.length(s.side('nw', 0)); u0 = LineString([p[:2] for p in s.side('nw', 0)]).project(Point(x, y)); W = 2.3; low = s.LOW
            for k in (0, 1, 2):
                sw = s.side('sw', k); s.parapet(s.side('ne', k)+s.side('se', k)[1:]+sw[1:], badge=f'A{k+1}', lean=True); s.parapet(s.side('nw', 0, k*F), [(u0-W, u0+W)], badge=f'A{k+1}', lean=True)
            s.dogleg(x, y, an, 0., F, first=-1); s.dogleg(x, y, an, F, 2*F, first=-1); e = (-sin(an), cos(an)); s.parapet([(x-e[0]*.25, y-e[1]*.25, 2*F), (x-e[0]*2.35, y-e[1]*2.35, 2*F)][::-1], low=-.78)
            # from floor -1: a flight of its own under the same landings
            s.dogleg(x+cos(an)*0., y+sin(an)*0., an, low, 0., first=-1); c, q = cos(an), sin(an)
            for sg in (-1, 1): px, py = x+c*4.0-q*sg*2.95, y+q*4.0+c*sg*2.95; s.column(px, py, low, ROOFZ[b]+.8, 1.15, 1.15, an)
            s.li.lamps([(x+c*4.6, y+q*4.6)], ROOFZ[b]+.4, .3); (ox, oy), ea = s.esc; c, q = cos(ea), sin(ea)
            for k in (-1, 0, 1):
                z0, z1 = (low if k < 0 else k*F), (k+1)*F
                X = lambda u, v, z=z1: (ox+c*u-q*v, oy+q*u+c*v, z); d_ = 1 if k % 2 else -1          # they cross: whoever arrives finds the next one beside the comb
                for sg, e_ in ((-.78, 1), (.78, -1)): s.wa.escalator(X(-5.3*e_, sg, z0), X(5.3*e_, sg), 1.0, e_ == d_, panel=WHT)
                s.parapet([X(4.1, -1.62), X(-4.1, -1.62)][::-1] if False else [X(-4.1, 1.62), X(4.1, 1.62)], low=-.74); s.parapet([X(4.1, -1.62), X(-4.1, -1.62)], low=-.74)
                for e_ in (-1, 1):                                # between the two, and across the lane where no further one begins
                    v0, v1 = (-.17, .17) if k < 1 else (-.17, 1.62) if e_ > 0 else (-1.62, .17); a_, b_ = X(4.12*e_, v0), X(4.12*e_, v1); s.wa.box(WHT, *X(4.12*e_, (v0+v1)/2)[:2], z1-.3, .10, v1-v0, .56, ea); m.cquad((*a_[:2], z1-.4), (*b_[:2], z1-.4), (*b_[:2], z1+1.15), (*a_[:2], z1+1.15)); s.rl.tube(POST, (*a_[:2], z1+1.), (*b_[:2], z1+1.), .026, 6)
                    if v1-v0 > 1: s.pa.quad(PANEB, (*a_[:2], z1+.3), (*b_[:2], z1+.3), (*b_[:2], z1+.94), (*a_[:2], z1+.94))
                v0, v1 = -.17, .17
                for e_ in (-1, 1):
                    if k < 0: a_, b_ = X(5.2*e_, v0, z0), X(5.2*e_, v1, z0); s.wa.box(WHT, *X(5.2*e_, 0.)[:2], z0, .10, .34, .96, ea); m.cquad(a_, b_, (*b_[:2], z0+1.15), (*a_[:2], z0+1.15))
            up_ = [(*p, ROOFZ[b]-1.45) for p in L.I]; up_.append(up_[0]); [s.wa.quad(WHT, (*p[:2], 2*F+CEIL-.02), (*q[:2], 2*F+CEIL-.02), (*q[:2], ROOFZ[b]+.9), (*p[:2], ROOFZ[b]+.9)) for p, q in zip(up_[:-1], up_[1:])]
            s.bulk(); sd = s.side('sw', 1)
            for i in range(3, len(sd)-2, 4): p = sd[i]; q = sd[i+1]; a = math.atan2(q[1]-p[1], q[0]-p[0]); x, y = p[0]-sin(a)*.55, p[1]+cos(a)*.55; s.column(x, y, s.LOW, ROOFZ[b]-.5, .55, .55, a)
        else:
            low = s.LOW; up_ = [(*p, 0.) for p in L.I]; up_.append(up_[0]); se = s.side('se', 0); x, y = lerp(se[0], se[-1], .5)[:2]; d = (se[-1][0]-se[0][0], se[-1][1]-se[0][1]); l = hypot(*d); d = (d[0]/l, d[1]/l); inn = (d[1], -d[0]); an = math.atan2(inn[1], inn[0]); s.st = ((x, y), an); W = 2.35; hz = -2.75
            for k in (0, 1, 2):
                o = s.side('o', k); dn = low+CEIL-.03 if k == 0 else None; s.parapet(o, badge=f'B{k+1}', down=dn, lean=True); s.parapet(s.side('i', k), badge=f'B{k+1}', down=dn, lean=True); s.parapet(s.side('nw', k-1) if k else s.side('nw', 0, 0.), badge=None, open_=[(2.2, 4.8)] if k == 0 else ())
                s.parapet(s.side('se', k), [(l/2-W, l/2+W)], down=dn)
            zs = [(s.side('se', k)[0][2]+s.side('se', k)[-1][2])/2 for k in (0, 1, 2)]; z0 = zs[0]
            s.dogleg(x, y, an, hz, z0, first=-1, core=1); s.dogleg(x, y, an, zs[0], zs[1], first=-1); s.dogleg(x, y, an, zs[1], zs[2], first=-1); c, q = cos(an), sin(an); s.parapet([(x+q*.25, y-c*.25, zs[2]), (x+q*2.35, y-c*2.35, zs[2])][::-1], low=-.78); i_ = L.at['nw'][0]; wa_, wb_ = L.O[i_ % L.n], L.I[i_ % L.n]; ze_ = L.z(i_, 0)-.02; [s.wa.quad(mt_, (*wa_, za_), (*wb_, za_), (*wb_, zb_), (*wa_, zb_)) for mt_, za_, zb_ in ((STEEL, -.9, .14), (WHT, .14, ze_))]; m.cquad((*wa_, -.9), (*wb_, -.9), (*wb_, ze_), (*wa_, ze_)); s.guide = (wa_, wb_); R = lambda u, v: (x+c*u-q*v, y+q*u+c*v)
            u0 = -2.7; pl = [R(u0, -4.2), R(8.2, -4.2), R(8.2, 4.2), R(u0, 4.2)]; a, b_ = R(u0, 4.2), R(u0, -4.2); s.wa.quad(WHT, (*a, low), (*b_, low), (*b_, hz), (*a, hz)); s.wa.quad(WHT, (*b_, low), (*a, low), (*a, hz), (*b_, hz)); m.cquad((*a, low), (*b_, low), (*b_, hz), (*a, hz)); s.parapet([(*b_, hz), (*a, hz)], low=-.3); s.fl.flat(TILE, Polygon(pl), hz, True, 2.4, True); nst = 11; r_ = (hz-low)/nst; s.wa.stairs(*R(8.2+nst*.32, 0.), low, an+pi, 8.4, nst, r_, .32, STEPT, GREYT, under=False)
            for sg in (-1, 1): a, b_ = R(u0, 4.2*sg), R(8.2, 4.2*sg); a, b_ = (a, b_) if sg < 0 else (b_, a); s.wa.quad(WHT, (*a, low), (*b_, low), (*b_, hz), (*a, hz)); m.cquad((*a, low), (*b_, low), (*b_, hz), (*a, hz)); P = [(*a, hz), (*b_, hz)]; s.parapet(P, low=-.3); a, b_ = R(8.2, 4.2*sg), R(8.2+nst*.32+.3, 4.2*sg); P = [(*a, hz), (*b_, low+.05)]; P = P if sg < 0 else P[::-1]; s.parapet(P, low=-.35); s.wa.quad(WHT, (*P[0][:2], low), (*P[1][:2], low), (*P[1][:2], P[1][2]), (*P[0][:2], P[0][2]))
            bx, by = R(1.55, 0.); s.wa.box(BRICKC, bx, by, hz, 2.5, .46, ROOFZ[b]+1.2-hz, an, 'nsew'); m.cbox(bx, by, hz, 2.5, .46, ROOFZ[b]+1.2-hz, an); tx, ty = R(3.62, 0.); s.wa.lathe(WHT, tx, ty, [(.10, 0), (.9, 3.2)], 4, ROOFZ[b]-1.6)
            for p, q_ in zip(up_[:-1], up_[1:]): s.wa.quad(WHT, (*p[:2], 2*F+CEIL-.02), (*q_[:2], 2*F+CEIL-.02), (*q_[:2], ROOFZ[b]+.9), (*p[:2], ROOFZ[b]+.9))
            s.bulk()
            # glass lifts in white towers beside the inner gallery, moving stairs from floor -1 to the end by the bridge
            i0, i1 = L.at['i']; k_ = i1-3; p, r = L.I[k_ % L.n], L.I[(k_+1) % L.n]; a = math.atan2(r[1]-p[1], r[0]-p[0]); 
            for j, dd in enumerate((0., 2.7)): lx, ly = p[0]+cos(a)*dd+sin(a)*1.05, p[1]+sin(a)*dd-cos(a)*1.05; zz = [low]+[L.z(k_, k)+(L.z(k_+1, k)-L.z(k_, k))*dd/3. for k in (0, 1)]; s.th.lift(lx, ly, a+pi/2, zz, cabin=j+1); s.column(lx+sin(a)*1.35, ly-cos(a)*1.35, low, ROOFZ[b]+.6, 2.2, .5, a)
            nw = s.side('nw', 0, 0.); u = C.along(nw, 3.5); d2 = (nw[-1][0]-nw[0][0], nw[-1][1]-nw[0][1]); l2 = hypot(*d2); d2 = (d2[0]/l2, d2[1]/l2); i2 = (d2[1], -d2[0])
            for sg, up in ((-.75, True), (.75, False)): q0 = (u[0]+d2[0]*sg, u[1]+d2[1]*sg, 0.); p0 = (q0[0]+i2[0]*10.9, q0[1]+i2[1]*10.9, low); s.wa.escalator(p0, q0, 1., up, panel=WHT)
    def bulk(s):
        """wall over the ceiling of the second turn where the last one has ended already"""
        L, b = s.L, s.b; n = L.n
        for i in range(L.end, L.at['nw'][0]): p, q = L.I[i % n], L.I[(i+1) % n]; s.wa.quad(WHT, (*p, L.z(i, 1)+CEIL-.03), (*q, L.z(i+1, 1)+CEIL-.03), (*q, 2*F+CEIL), (*p, 2*F+CEIL))
        i = L.end; p, q = L.I[i % n], L.O[i % n]; s.wa.quad(WHT, (*q, L.z(i, 1)+CEIL-.3), (*p, L.z(i, 1)+CEIL-.3), (*p, L.z(i, 2)), (*q, L.z(i, 2)))
    def ways(s):
        """where people walk"""
        A, L, m = s.A, s.L, s.m; n = L.n; at = L.at; G = {}
        def line(P, step=3.2): P = dens3(P, step); N = [m.node(*p, join=1.1) for p in P]; [m.link(a, b) for a, b in zip(N[:-1], N[1:]) if a != b]; return N
        for k in (-1, 0, 1, 2):
            z = s.LOW if k < 0 else k*F; Mid = lambda nm, kk, zf=None: [(*lerp(L.I[i % n], L.O[i % n], .5), zf if zf is not None else L.z(i, kk)) for i in (range(L.run(nm, kk)[0], L.run(nm, kk)[1]+1) if zf is None else range(at[nm][0], at[nm][1]+1))]
            if A:
                R = C.ring(0, 360, 17., z); line(R); a = C.pol(C.CA, 17., -56); nw = Mid('nw', 0, z); (ox, oy), ea = s.esc; q1, q2 = (ox-cos(ea)*7., oy-sin(ea)*7., z), (ox+cos(ea)*7., oy+sin(ea)*7., z); line([(*C.pol(C.CA, 17., -78), z), q1, nw[1]]); line([(*C.pol(C.CA, 17., -36), z), q2, nw[-2]]); line([(*C.pol(C.CA, 17., -56), z), q2])
                if k >= 0: line(nw); line([nw[-1]]+Mid('ne', k)+Mid('se', k)[1:]+Mid('sw', k)[1:]); 
                else: line([(*lerp(a_, b_, .5), z_) for a_, b_, z_ in s.rampz]+[(*nw[0][:2], 0.)]); c = L.V.centroid; line(Mid('ne', 0, z)+[(*lerp(L.I[at['se'][0]], L.O[at['se'][0]], .5), z)]); line([nw[-1], (*C.along([(*p, 0.) for p in C.A_NE], 6.)[:2], z)]); line([Mid('ne', 0, z)[0], nw[-1]])
            else:
                if k >= 0: line(Mid('o', k)+Mid('se', k)[1:]+Mid('i', k)[1:]); line(Mid('nw', k-1) if k else Mid('nw', 0, 0.))
                else: line(Mid('o', 0, z)); line([(*C.pol(C.CB, 21., a_), z) for a_ in range(38, 112, 8)]); line([(*C.pol(C.CB, 27., a_), z) for a_ in range(66, 106, 8)]); line([(*C.pol(C.CB, 21., 108), z), (*C.pol(C.CB, 27., 106), z), (*C.pol(C.CB, 33.6, 108), z)])
            for w in s.W[k]: f = s.way(w, k); line([(*p[:2], f(p[0], p[1])) for p in dens3(w.P, 3.)])
    def extra(s):
        m, A, L = s.m, s.A, s.L; b = 'A' if A else 'B'
        P = C.PA if A else C.PB; x0, y0, x1, y1 = P.bounds; m.zone('mall', x0, y0, s.LOW-.5, x1, y1, ROOFZ[b]+.6, True, 'mall')
        if A:                                                     # passages under the street belong to A
            for nm in 'ns':
                g, M = C.under(nm); a, c = M.P[1], M.P[2]; f = lambda x, y, a=a, c=c: a[2]+(c[2]-a[2])*max(0, min(1, ((x-a[0])*(c[0]-a[0])+(y-a[1])*(c[1]-a[1]))/((c[0]-a[0])**2+(c[1]-a[1])**2))); pa = unary_union(s.done[-1][:]); s.slab(g.difference(pa.buffer(-.01)), f, -1, fl=GREYT2)
                s.lamps([a, c], 0, 2.4); N = [m.node(*lerp(a, c, i/8), join=1.1) for i in range(9)]; [m.link(i, j) for i, j in zip(N[:-1], N[1:])]
            m.zone('mall', -1068, 236, -5.2, -985, 325, -.9, True, 'mall')
    # -------------------------------------------------------------- gates: arch, table for the bags, guard
    def gates(s):
        m = s.m
        for w in s.W[0]:
            n = {'g1': 1, 'g2': 2, 'g3': 3, 'g4': 4, 'g5': 5, 'g6': 6, 's': 7}[w.name]
            if n == 7 and not s.A: continue
            (x0, y0, _), (x1, y1, _) = w.P[-2], w.P[-1]; l = hypot(x1-x0, y1-y0); d = ((x0-x1)/l, (y0-y1)/l); a = math.atan2(d[1], d[0]); f = s.way(w, 0); at = lambda u, v: (x1+d[0]*u-d[1]*v, y1+d[1]*u+d[0]*v)          # u into the house, v to the left of somebody who comes in
            u0 = C.SET+2.1; z = f(*at(u0, 0)); m.spot('door', *at(C.SET+.4, 0), f(*at(C.SET+.4, 0)), a+pi, gate=n); g = s.th; W2 = w.w/2
            tx = at(u0+.1, -W2+.42)                                 # table along the right wall, guard behind the arch beside it
            zt = f(*tx); g.box(DARKSTEEL, *tx, zt+.80, 1.25, .52, .04, a, solid=False); g.box(STEEL, *tx, zt+.841, 1.17, .44, .006, a); [g.box(DARKSTEEL, *at(u0+.1+e*.56, -W2+.42+h*.2), zt, .04, .04, .80, a, 'nsew') for e in (-1, 1) for h in (-1, 1)]; m.cbox(*tx, zt, 1.25, .52, .86, a)
            for e in (-.32, .30): bx = at(u0+.1+e, -W2+.44); g.box(plain(1, srgb('#3b4a5a' if e < 0 else '#7a7f86')), *bx, zt+.85, .30, .36, .07, a+.1)       # trays
            if n in (3, 5, 2, 6):                                   # detector arch in the middle, lane to go out beside it
                for v in (-.62, .62): q = at(u0-.35, v); g.box(plain(1, srgb('#d6d8da')), *q, z, .52, .10, 2.16, a, 'nsew'); g.box(plain(1, srgb('#2c5fa8')), *at(u0-.62, v), z+.1, .012, .06, 1.9, a, 'w'); m.cbox(*q, z, .52, .10, 2.2, a)
                q = at(u0-.35, 0); g.box(plain(1, srgb('#d6d8da')), *q, z+2.14, .52, 1.34, .16, a); lamp = at(u0-.62, 0); g.box(glow((90, 235, 120)), *lamp, z+2.19, .012, .30, .05, a, 'w'); m.spot('arch', *q, z, a, gate=n)
            m.spot('guard', *at(u0+.95, -W2+.72), f(*at(u0+.95, -W2+.72)), a+pi, gate=n)
    # -------------------------------------------------------------- stalls, benches, plants: where nobody walks and nothing stands
    def furnish(s):
        import furniture as fu
        m, r = s.m, fu.rng('center'+s.b); s.stalls = []; names = C.STALLS[s.b]
        N = m.nodes; seg = [LineString([N[a][:2], N[b][:2]]) for a, b, *_ in m.links]; zz = [(N[a][2], N[b][2]) for a, b, *_ in m.links]
        for k in (0, 1, 2, -1):
            z = s.LOW if k < 0 else k*F; ways = unary_union([q for q, (a, b) in zip(seg, zz) if abs(a-z) < .8 and abs(b-z) < .8 and q.length > .05] or [Point(0, 0)])
            if s.A: a0 = unary_union([C.square(k), Polygon(ring(circle(*C.CA, C.RING[1], 40))).difference(Polygon(ring(circle(*C.CA, C.RING[0], 40))))]) if k >= 0 else unary_union([C.square(k), s.L.V.buffer(3.)])
            else: a0 = s.L.V if k < 0 else Point(0, 0).buffer(.1)
            no = [Polygon(h).buffer(1.5) for q in (k, k+1) for h in s.cut.get(q, [])]
            if s.st: (x, y), an = s.st; no.append(LineString([(x-cos(an)*1.5, y-sin(an)*1.5), (x+cos(an)*9.5, y+sin(an)*9.5)]).buffer(4.2))
            for q in m.stairs:                                      # room before and behind the moving stairs
                (xa, ya, za), (xb, yb, zb) = q['p'][:3], q['q'][:3]
                if min(abs(za-z), abs(zb-z)) < 1.: l_ = hypot(xb-xa, yb-ya); e_ = ((xb-xa)/l_*2.6, (yb-ya)/l_*2.6); no.append(LineString([(xa-e_[0], ya-e_[1]), (xb+e_[0], yb+e_[1])]).buffer(2.0))
            free = a0.buffer(-1.75).difference(unary_union(no+[ways.buffer(1.75)])); took = []
            def spot(gap, n, need=0.):
                "points as far from each other as can be"
                if free.is_empty: return []
                x0, y0, x1, y1 = free.bounds; P = [(x, y) for x in np.arange(x0, x1, .6) for y in np.arange(y0, y1, .6) if free.contains(Point(x, y))]; o = []
                while P and len(o) < n:
                    p = max(P, key=lambda p: min([hypot(p[0]-q[0], p[1]-q[1]) for q in took+o] or [free.boundary.distance(Point(p))]));
                    if min([hypot(p[0]-q[0], p[1]-q[1]) for q in took+o] or [99]) < gap: break
                    o.append(p)
                took.extend(o); return o
            K_ = names.get(k, '').split()
            for key, p in AT.items():                               # a stand whose place is known
                if key in K_: K_.remove(key); took.append(p); s.stall(key, p, z, ways, k, r)
            P_ = spot(2.9, len(K_)); print('stands without a place', K_[len(P_):]) if len(P_) < len(K_) else None
            for key, p in zip(K_, P_): s.stall(key, p, z, ways, k, r)
            for i, p in enumerate(spot(2.6, 3 if k < 0 and not s.A else 7 if k < 0 else 5)):
                q = ways.interpolate(ways.project(Point(p))); a = math.atan2(q.y-p[1], q.x-p[0])
                if i % 2: fu.plant(s.th, r, *p, z, h=1.9, pot='#4a4a48', rad=.30, kind='ficus', n=30)
                else: fu.bench(s.th, *p, a, L=1.9, z=z); e = (p[0]-sin(a)*1.35, p[1]+cos(a)*1.35); fu.bin_(s.th, *e, z) if free.contains(Point(e)) else None
            if k < 0 and not s.A: s.fairs = [(p, (lambda q: math.atan2(q.y-p[1], q.x-p[0]))(ways.interpolate(ways.project(Point(p))))) for p in spot(2.75, len(FAIR))]; print(len(s.fairs), 'stands of the food market')
            print(s.b, 'floor', k, 'free', round(free.area), 'm2', len(took), 'things')
    def stall(s, key, p, z, ways, k, r):
        """stand in the open: counter on four sides, goods on it, roof on thin posts, the name on both long sides"""
        import furniture as fu
        m, g = s.m, s.th; d = C.SHOPS[key]; col = plain(1, srgb(d['bg'])); q = ways.interpolate(ways.project(Point(p))); a = math.atan2(q.y-p[1], q.x-p[0]); L, D = 2.1, 1.5          # the long side looks to the people
        with m.at(p[0], p[1], 0, a+pi/2):
            for x, y, w, dd in ((0, -D/2+.22, L, .44), (0, D/2-.2, L, .40), (-L/2+.18, 0, .36, D-.8)): g.box(col, x, y, z, w, dd, .92, 0, 'nsew'); g.box(WHT, x, y, z+.92, w+.04, dd+.04, .04); m.cbox(x, y, z, w, dd, .96, 0)
            for x in (-L/2+.04, L/2-.04):
                for y in (-D/2+.04, D/2-.04): g.box(DARKSTEEL, x, y, z+.9, .05, .05, 1.42, 0, 'nsew')
            g.box(col, 0, 0, z+2.32, L+.1, D+.1, .40, 0); s.li.lamps([(-.5, -.3), (.5, -.3)], z+2.31, .07, seg=6); kind = d['kind']
            for i in range(7):                                      # what lies on it
                x = -L/2+.25+i*.27; y = -D/2+.2
                if kind == 'electro': fu.phone(g, r, x, y, z+.965, 0.)
                elif kind in ('sweet', 'gelato'): g.cyl(plain(1, srgb(r.choice(['#d8433a', '#f0b73a', '#6fae4a', '#7a4a9a', '#e88ab0']))), x, y, z+.96, .085, .20, 8)
                elif kind == 'flowers': fu.plant(g, r, x, y, z+.96, h=.30, pot='#b5673f', rad=.07, kind='ficus', n=6, solid=False)
                elif kind == 'jewels': g.box(plain(1, srgb('#1d1d22')), x, y, z+.96, .2, .26, .05, 0); g.box(plain(3, srgb('#e6c25a')), x, y, z+1.012, .06, .06, .012, .4)
                elif kind == 'toys': g.box(plain(1, srgb(r.choice(['#e0483a', '#3a7ad0', '#f2c230', '#5aae52']))), x, y, z+.96, .17, .2, r.choice([.14, .2, .26]), 0)
                else: g.box(plain(1, srgb(r.choice(['#f4f1e8', '#f0c040', '#d8433a', '#3a7ad0']))), x, y, z+.96, .16, .22, .012, 0)
            s.rails = [q for q in s.rails if abs(q[1]-z) > .8 or hypot(q[0]+m.ox-p[0], m.oy-q[2]-p[1]) > 1.9]; m.spot('keeper', 0, .12, z, -pi/2, shop=key); m.spot('customer', .1, -D/2-.55, z, pi/2, shop=key)
            for sg in (-1, 1): c = m.pt((0, sg*(D/2+.055), 0)); s.stalls.append(dict(key=key, p=[round(c[0]-m.ox, 2), round(z+2.36, 2), round(m.oy-c[1], 2)], a=m.yaw(a if sg < 0 else a+pi), w=L, h=.32))
    def sweep(s):
        """no way for people leads through a wall or under a moving stair"""
        m = s.m; N = m.nodes; bad = set(); keep = []
        for i, p in enumerate(N):
            for q in m.stairs:
                a, b = (q['p'], q['q']) if q['p'][2] < q['q'][2] else (q['q'], q['p']); l = hypot(b[0]-a[0], b[1]-a[1]); d = ((b[0]-a[0])/l, (b[1]-a[1])/l); u = (p[0]-a[0])*d[0]+(p[1]-a[1])*d[1]; v = abs((p[1]-a[1])*d[0]-(p[0]-a[0])*d[1])
                if .5 < u < l and v < 1.1 and .25 < a[2]+(b[2]-a[2])*u/l-p[2] < 2.2: bad.add(i)
        for l in m.links:
            a, b = N[l[0]], N[l[1]]
            if l[0] in bad or l[1] in bad: continue
            if l[2] != 'escalator' and abs(a[2]-b[2]) < 1.6 and hypot(a[0]-b[0], a[1]-b[1]) > .05:
                g = LineString([a[:2], b[:2]]); z = (a[2]+b[2])/2
                if any(abs(z-zw) < 1.4 and g.distance(w) < .12 for zw, w in s.shut): continue
            keep.append(l)
        used = sorted({i for l in keep for i in l[:2]}); to = {i: k for k, i in enumerate(used)}; print('ways:', len(N), 'nodes', len(m.links), 'links ->', len(used), len(keep)); m.nodes = [N[i] for i in used]; m.links = [(to[l[0]], to[l[1]], *l[2:]) for l in keep]
    def roofdoor(s):
        """building B, floor 3, bare outer wall of the gallery: door to the stairs up to the roof garden (gate 10); the hut on the roof stands right above it (center_garden.py)"""
        m = s.m; e = C.edges('B', 2)['o']; L = LineString([p[:2] for p in e]); u = L.project(Point(-1001.26, 324.19)); p, q = L.interpolate(u-.3), L.interpolate(u+.3); a = math.atan2(-(q.x-p.x), q.y-p.y); x, y = L.interpolate(u).coords[0]; z = s.zat(2, x+cos(a)*.8, y+sin(a)*.8); g = s.th; GA = rad(-17.5); up = (-996.5-1.5*cos(GA)+2.2*sin(GA), 325.-1.5*sin(GA)-2.2*cos(GA), 13.22)
        with m.at(x, y, z, a):
            g.box(DARKSTEEL, .03, 0, 0, .06, 1.75, 2.28); g.box(glow((90, 235, 120)), .08, 0, 2.34, .03, .55, .2, 0, 'nsewtb'); g.box(BADGE, .03, 0, 2.62, .05, 2.3, .55)
            for k in (-1, 1): g.box(POST, .065, k*.41, .03, .04, .79, 2.18); g.box(DARKSTEEL, .10, k*.12, .95, .03, .04, .30)
            c = m.pt((.062, 0, 2.62)); m.extra['labels'] = [dict(he='לגינה שעל הגג · שער 10', en='ROOF GARDEN · GATE 10', p=[round(c[0]-m.ox, 2), round(c[2], 2), round(m.oy-c[1], 2)], a=m.yaw(a), w=2.2, h=.55)]; m.spot('lift', .95, 0, 0, pi, to=up, he='לגינה שעל הגג', en='To the roof garden'); dn = m.pt((1.0, 0, .02))
        with m.at(up[0], up[1], 13.2, GA): m.spot('lift', 0, 0, 0, pi, to=dn, he='חזרה לסנטר, קומה 3', en='Back to the mall, floor 3')
        with m.at(-996.5, 325., 13.2, GA): [m.spot('seat', x+e, -5.75, .45, pi/2) for x in (11.2, 16.4) for e in (-.45, .45)]          # the benches of the garden
    def directory(s):
        """building B, floor 1: the wall under the rising gallery carries the directory of the house"""
        m = s.m; (ax, ay), (bx, by) = s.guide; l = hypot(bx-ax, by-ay); i_ = s.L.at['nw'][0]+1; q = lerp(s.L.I[i_ % s.L.n], s.L.O[i_ % s.L.n], .5); x, y = (ax+bx)/2, (ay+by)/2; n = (-(by-ay)/l, (bx-ax)/l); n = n if n[0]*(q[0]-x)+n[1]*(q[1]-y) > 0 else (-n[0], -n[1]); a = math.atan2(n[1], n[0])
        with m.at(x, y, 0, a): s.th.box(DARKSTEEL, .04, 0, .62, .06, 3.7, 2.34); s.th.box(plain(1, srgb('#17324d')), .05, 0, .68, .06, 3.58, 2.22)
        for z, h, w, he, en in ((2.62, .34, 3.2, 'מדריך לקומות · בניין ב׳', 'DIRECTORY · BUILDING B'), (2.19, .26, 3.3, '3   המציאון · הכל בדולר · מימז', ''), (1.88, .26, 3.3, '2   קומיקאזה · רטרו גיים · קעקועים · בולים', ''), (1.57, .26, 3.3, '1   כלי זמר · סטימצקי · פט ביי · פירסינג', ''), (1.26, .26, 3.3, '1-   הום סנטר · סופר־פארם · שוק האוכל', ''), (.88, .24, 2.6, 'אתם כאן. בערך.', '')):
            m.extra['labels'].append(dict(he=he, en=en, p=[round(x+n[0]*.095-m.ox, 2), round(z, 2), round(m.oy-y-n[1]*.095, 2)], a=round(m.yaw(a), 3), w=w, h=h))
    def steps(s):
        """places to sit on the big stair of the hall: x, height, z, yaw, row"""
        m = s.m; (x, y), an = s.st; c, q = cos(an), sin(an); r_ = (-2.75-s.LOW)/11; m.extra['steps'] = [[round(x+c*u-q*v-m.ox, 2), round(s.LOW+i*r_, 3), round(m.oy-(y+q*u+c*v), 2), round(m.yaw(an), 3), i] for i in (3, 5, 7) for v in np.arange(-3.5, 3.6, 1.0) for u in (8.2+(12-i)*.32-.14,)]
    def fair(s):
        """food market of Thursday and Friday: stands in the hall, a part of its own that world/centerin.js shows only in those hours. Made after the light is baked, so it leaves no shadow on the empty floor"""
        import furniture as fu
        m, r = s.m, fu.rng('fair'); g = m.group('market', far=60, indoor=1.05, spin=1e-9); out = dict(boards=[], boxes=[]); nb, no = len(m.boxes), len(m.obst); c_ = lambda h, l=0, k=1.: plain(l, tuple(v*k for v in srgb(h))); L, D = 2.3, 1.7; WOOD, INOX_, WHC = c_('#a87a4e', 0, .85), c_('#c4c8ca', 2), c_('#f1ede2', 0, .9)
        for (key, he, en, col, kind, food), (p, a) in zip(FAIR, s.fairs):
            with m.at(p[0], p[1], s.LOW, a+pi/2):                  # the front, -y, looks to the people
                fy = -D/2+.35; g.box(c_(col, 0, .8), 0, fy, .0, L, .70, .86, 0, 'nsew'); g.box(WHC, 0, fy, .86, L+.05, .75, .025); m.cbox(0, fy, 0, L, .70, .90); g.box(WOOD, 0, D/2-.22, .70, L-.3, .42, .04); m.cbox(0, D/2-.22, 0, L-.3, .42, .74)
                for x in (-L/2+.3, L/2-.3): g.box(DARKSTEEL, x, D/2-.22, 0, .04, .36, .70, 0, 'nsew')
                for i in range(3): g.box(c_(['#2b62a8', '#e9e6dc', '#c9862e'][i], 0, .8), -.7+i*.7, D/2-.22, .74, .50, .34, .28)          # boxes with what comes next
                for x in (-L/2-.02, L/2+.02):
                    for y in (-D/2-.05, D/2-.02): g.box(DARKSTEEL, x, y, 0, .04, .04, 2.42 if y > 0 else 2.24, 0, 'nsew')
                n = 9
                for i in range(n):                                  # striped cloth roof with a hanging edge
                    x0, x1 = -L/2-.12+(L+.24)*i/n, -L/2-.12+(L+.24)*(i+1)/n; mt = c_(col, 0, .95) if i % 2 == 0 else WHC; y0, y1 = -D/2-.35, D/2+.05; g.quad(mt, (x0, y0, 2.22), (x1, y0, 2.22), (x1, y1, 2.46), (x0, y1, 2.46), two=True); g.quad(mt, (x0, y0, 2.0), (x1, y0, 2.0), (x1, y0, 2.22), (x0, y0, 2.22), two=True)
                g.box(c_('#2a2320', 0), 0, -D/2-.10, 2.24, 1.96, .03, .36, 0); q = m.pt((0, -D/2-.118, 2.24)); out['boards'].append(dict(he=he, en=en, p=[round(q[0]-m.ox, 2), round(q[2], 2), round(m.oy-q[1], 2)], a=m.yaw(m.ang-pi/2), w=1.9, h=.36))
                pick = lambda: c_(r.choice(food), 0, .9)
                if kind == 'pots':
                    for i in range(5): x = -L/2+.28+i*.435; rad = .185; g.cyl(INOX_, x, fy, .885, rad, .20, 14, top=False); g.cyl(pick(), x, fy, .885, rad-.012, .165, 14); g.beam(DARKSTEEL, (x+.05, fy+.02, 1.05), (x+.16, fy+.17, 1.30), .014, .014)
                elif kind == 'steam':
                    for i in range(7):
                        x = -L/2+.24+i*.305; k = r.choice((2, 3, 4)); [g.cyl(c_('#c79c5a', 0, .75+.1*(j % 2)), x, fy-.02, .885+j*.075, .135, .068, 12) for j in range(k)]; g.cyl(c_('#e3c48c', 0, .9), x, fy-.02, .885+k*.075, .115, .02, 12)
                elif kind == 'cheese':
                    for i in range(9):
                        x = -L/2+.2+i*.24; y = fy+(.14 if i % 2 else -.12); rad = r.uniform(.09, .135); h = r.uniform(.05, .10); g.cyl(pick(), x, y, .885, rad, h, 14); (g.cyl(pick(), x, y, .885+h, rad*.85, h*.8, 12) if r.random() < .5 else None)
                else:                                              # flat trays, full
                    for i in range(5):
                        for y in (fy-.17, fy+.17):
                            x = -L/2+.27+i*.44; g.box(INOX_, x, y, .885, .41, .31, .035, 0); f = pick()
                            if kind == 'pastry': [g.cyl(c_('#d49a4a', 0, r.uniform(.7, 1.)), x-.14+.093*u, y-.09+.09*v, .92, .040, .035, 7) for u in range(4) for v in range(3)]
                            else: g.box(f, x, y, .92, .36, .26, .03, 0); [g.box(pick(), x+r.uniform(-.13, .13), y+r.uniform(-.08, .08), .945, .07, .05, .02, r.uniform(0, 3)) for _ in range(5)]
                g.cyl(WHC, L/2-.18, D/2-.3, .74, .11, .16, 12)
                if key == 'fair_druze':                            # the hot dome for the thin bread
                    g.cyl(DARKSTEEL, -L/2+.32, fy, .885, .20, .06, 14); g.lathe(c_('#1d1b1a', 1), -L/2+.32, fy, [(.20, .945), (.17, 1.01), (.09, 1.045), (0., 1.055)], 14)
                m.spot('keeper', .1, .12, 0, -pi/2, shop=key, fair=1); m.spot('customer', r.uniform(-.5, .5), -D/2-.62, 0, pi/2, shop=key, fair=1)
        for b in m.boxes[nb:]: out['boxes'].append([round(b[0]-m.ox, 3), round(b[2], 3), round(m.oy-b[1], 3), round(b[3], 3), round(b[5], 3), round(b[4], 3), round(b[6], 4)])
        del m.boxes[nb:]; del m.obst[no:]; m.extra['market'] = out; print('food market:', len(out['boards']), 'stands')
# food market: shop id, name, colour of the cloth, how it lies there, colours of the food. The cuisines are those the Center names, the place in the hall is ours
AT = {'shaniyaakobi':(-1090.2, 316.3)}                                  # its own page says: building A, floor 1, opposite Zara
FAIR = [('fair_persian', 'אוכל פרסי', 'PERSIAN HOME FOOD', '#1f6b57', 'pots', ('#5f7a2c', '#e8c25a', '#a8442a', '#c98a3a', '#7a5a2a')), ('fair_morocco', 'מהמטבח המרוקאי', 'MOROCCAN HOME FOOD', '#b23a2a', 'pots', ('#c4502a', '#d8862e', '#8a5a2a', '#b8a03a')), ('fair_druze', 'פיתה דרוזית', 'DRUZE PITA', '#2f5f9a', 'trays', ('#f2ead2', '#5f7a2c', '#e8d9a8', '#a8442a')), ('fair_dimsum', 'דים סאם', 'DIM SUM', '#a8232c', 'steam', ('#f2ead2',)), ('fair_empanadas', 'אמפנדס', 'EMPANADAS', '#d08a1e', 'pastry', ('#d49a4a',)),
        ('fair_bukhara', 'אוכל בוכרי', 'BUKHARAN FOOD', '#6a3a7a', 'pots', ('#d8a03a', '#c87a2a', '#7a4a22', '#e2c88a')), ('fair_cheese', 'גבינות מהמשק', 'FARM CHEESES', '#3f7a3a', 'cheese', ('#f0d890', '#f4efdc', '#e2b34a', '#e6dfca', '#c56a3a')), ('fair_vegan', 'סירים טבעוניים', 'VEGAN POTS', '#4f8f3a', 'pots', ('#5f7a2c', '#c4502a', '#e0b84a', '#7a3a5a')), ('fair_iraq', 'אוכל עיראקי', 'IRAQI FOOD', '#1f4f7a', 'trays', ('#b8482a', '#e0b84a', '#8a5a2a', '#5f7a2c')), ('fair_tripoli', 'אוכל טריפוליטאי', 'TRIPOLITANIAN FOOD', '#9a5a1f', 'trays', ('#c4502a', '#8a5a2a', '#d8a03a', '#7a8a2c')), ('fair_italian', 'פסטה ביתית', 'HOMEMADE PASTA', '#2f7a4a', 'trays', ('#e8d08a', '#c4402a', '#f0e6c8', '#5f8a2c'))]
def tidy(m, h=.0008):
    """throws away triangles without area, left over where floors were cut: a body gets caught on such a line, and they cost memory"""
    def keep(P, I):
        P, I = np.array(P, float), np.array(I, int); a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; ar = np.linalg.norm(np.cross(b-a, c-a), axis=1); l = np.maximum(np.maximum(np.linalg.norm(b-a, axis=1), np.linalg.norm(c-a, axis=1)), np.linalg.norm(c-b, axis=1)); return I, ar > np.maximum(l, 1e-6)*h
    I, k = keep(m.cp, m.ci); used = np.unique(I[k]); to = np.full(len(m.cp), -1); to[used] = np.arange(len(used)); m.cp = [m.cp[i] for i in used]; m.ci = [tuple(int(v) for v in t) for t in to[I[k]]]; n0, n1 = len(I), int(k.sum()); v0 = v1 = 0
    for g in m.groups.values():
        for kind, p in g.parts.items():
            if not p.I: continue
            I, k = keep(p.P, p.I); k |= np.array([kind in ('glow', 'facade')]*len(I)); v0 += len(I); v1 += int(k.sum())
            if k.all(): continue
            used = np.unique(I[k]); to = np.full(len(p.P), -1); to[used] = np.arange(len(used))
            for q in 'PNCLF':
                L = getattr(p, q, None)
                if L and len(L) == len(to): setattr(p, q, [L[i] for i in used])
            p.I = [tuple(int(v) for v in t) for t in to[I[k]]]
    print('tidy: collision', n0, '->', n1, 'triangles, picture', v0, '->', v1)
def dens3(P, step):
    o = []
    for a, b in zip(P[:-1], P[1:]): n = max(1, round(hypot(b[0]-a[0], b[1]-a[1])/step)); o += [lerp(a, b, i/n) for i in range(n)]
    return o+[P[-1]]
if __name__ == '__main__':
    o = next((a[5:] for a in sys.argv if a.startswith('-out=')), ''); W = [b for b in 'AB' if b in sys.argv] or ['A', 'B']
    for b in W:
        h = House(b); m = h.build(); tidy(m)
        if '-dark' not in sys.argv: import bake; bake.light(m, sky=(1.5, 1.6, 1.8))
        if b == 'B': h.fair()
        m.save(os.path.join(OUT, f'center_{b.lower()}{o}.pack.json'))
        if not o: register('center_'+b.lower())
    if not o: import subprocess; subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'center_flood.mjs'), '-join'], check=True)          # joins the ways of galleries, stairs, wings and gates
