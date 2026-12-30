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
        s.b = b; A = s.A = b == 'A'; s.L = C.LA if A else C.LB; s.W = C.WA if A else C.WB; o = (-1066., 272.) if A else (-1004., 296.); s.LOW = C.LOW_A if A else C.LOW_B; s.c = C.CA if A else C.CB
        m = s.m = Model('center_'+b.lower(), *o, H0, seed=51 if A else 52); s.fl = m.group('floor', far=FAR, indoor=1., cell=2.6); s.wa = m.group('wall', far=FAR, indoor=1., cell=2.6); s.pa = m.group('parapet', far=FAR, indoor=1., cell=2.6); s.rl = m.group('rail', far=84, indoor=1.05); s.th = m.group('things', far=84, indoor=1.05); s.li = m.group('light', far=FAR, indoor=1.); s.badges = []
        s.cut = {k: [] for k in (-1, 0, 1, 2)}; s.gap = {k: [] for k in (-1, 0, 1, 2)}      # holes in the floors, places where the railing is open: (side, from, to)
        s.nodes = {}
    # -------------------------------------------------------------- heights
    def border(s, k):
        """lines whose height a corridor takes over where it begins"""
        e = C.edges(s.b, k); N = ('ne', 'se', 'sw', 'sq.w', 'sq.e', 'ring.e', 'ring.w') if s.A else ('o', 'se', 'i', 'nw'); return [e[n] for n in N]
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
        f = z if callable(z) else (lambda x, y: z); H = unary_union([Polygon(h) for h in s.cut[k]]) if s.cut[k] else None; q = g.difference(H) if H else g; s.fl.flat(fl or TILE, q, 0., True, cell, solid, f if callable(z) else (lambda x, y: z))
        if ceil:
            up = s.cut.get(k+1) or []; r = g.difference(unary_union([Polygon(h) for h in up])) if up else g; s.fl.flat(ce or CEIL_, r, 0., False, cell*1.2, False, lambda x, y: f(x, y)+CEIL)
    def strip(s, k, i0, i1, fl=None, ceil=True):
        """gallery between two stations of the loop"""
        L = s.L; m = s.m; n = L.n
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
            p = lerp(P[j], P[j+1], u/L[j]); z = (p[2] if len(p) > 2 else zf)+CEIL; s.li.lamps([p[:2]], z, r, seg=7); s.m.light(p[0], p[1], z-.25, (255, 236, 206), 1.)
    # -------------------------------------------------------------- walls and shop fronts along an edge
    def edge(s, k, name, E, pub):
        E = [tuple(map(float, p)) for p in E]; L = C.length(E); I = C.free(E, pub.difference(LineString([p[:2] for p in E]).buffer(.02))); U = [u for u in UN if u.b == s.b and u.k == k and u.edge == name]; ln = LineString([p[:2] for p in E]); X = sorted((ln.project(Point(u.a)), ln.project(Point(u.c)), u) for u in U) if U else []; at = lambda q: C.along(E, max(0., min(L, q)))
        def wall(a, b):
            if b-a < .02: return
            S = [a]+[t for t in np.cumsum([hypot(q[0]-p[0], q[1]-p[1]) for p, q in zip(E[:-1], E[1:])]) if a+.05 < t < b-.05]+[b]
            for u, v in zip(S[:-1], S[1:]):
                p, q = at(u), at(v); n = max(1, round((v-u)/2.6))
                for j in range(n):
                    c, d = lerp(p, q, j/n), lerp(p, q, (j+1)/n)
                    for z0, z1, mt in ((-.05, .14, STEEL), (.14, 1.9, WHT), (1.9, CEIL+.05, WHT)): s.wa.quad(mt, (c[0], c[1], c[2]+z0), (d[0], d[1], d[2]+z0), (d[0], d[1], d[2]+z1), (c[0], c[1], c[2]+z1))
                r = ((q[1]-p[1]), -(q[0]-p[0])); l = hypot(*r) or 1; s.m.cwall((p[0]+q[0])/2-r[0]/l*.1, (p[1]+q[1])/2-r[1]/l*.1, min(p[2], q[2])-.2, v-u, .2, CEIL+abs(p[2]-q[2])+.2, math.atan2(q[1]-p[1], q[0]-p[0]))
        done = []
        for i0, i1 in I:
            t = i0
            for a, b, u in X:
                if b < i0+.3 or a > i1-.3 or u in done: continue
                done.append(u); a = max(a, i0-.3); wall(t, a); t = b; s.front(u, at(a), at(b), [at(a)]+[p for p, q in zip(E, np.cumsum([0]+[hypot(q[0]-p[0], q[1]-p[1]) for p, q in zip(E[:-1], E[1:])])) if a+.05 < q < b-.05]+[at(b)])
            wall(t, i1)
    def front(s, u, p, q, arc_):
        """what the house gives to a shop: sill, sign band in the colour of the shop, little pieces of wall, floor and ceiling between the corridor and the straight front"""
        a, c, z = u.a, u.c, u.z; col = plain(1, srgb(u.s['bg'])); g = s.wa; za, zc = p[2]+CEIL+.04, q[2]+CEIL+.04; lo = min(p[2], q[2])-.1
        g.quad(DARK, (*a, lo), (*c, lo), (*c, z), (*a, z)); g.quad(col, (*a, z+SHOPH), (*c, z+SHOPH), (*c, max(zc, z+SHOPH+.05)), (*a, max(za, z+SHOPH+.05)))
        for (e, f) in ((p, a), (c, q)):
            if hypot(e[0]-f[0], e[1]-f[1]) > .03: zz = p[2] if f is a else q[2]; g.quad(WHT, (*e[:2], zz-.05), (*f[:2], zz-.05), (*f[:2], zz+CEIL+.04), (*e[:2], zz+CEIL+.04))
        R = [v[:2] for v in arc_]; ar = Polygon([a]+[tuple(v) for v in R[1:-1]]+[c]) if len(R) > 2 else None
        if ar is not None and ar.area > .05:
            left = sum((x1-x0)*(y1+y0) for (x0, y0), (x1, y1) in zip(R, R[1:]+[R[0]])) > 0          # the front lies behind the line of the corridor
            if (u.t[0]*(R[len(R)//2][1]-a[1])-u.t[1]*(R[len(R)//2][0]-a[0])) < 0: s.fl.flat(TILE, ar.buffer(.02), z-.004, True, None, True); s.fl.flat(CEIL_, ar.buffer(.02), z+CEIL, False)
    # -------------------------------------------------------------- parapet on the side of the hall
    def parapet(s, P, open_=(), low=-.78, cap=.26, badge=None, face=None):
        """white band from the ceiling below up to a hand over the floor, glass and steel above it. P = [(x, y, z)] with the hall on the right"""
        L = np.cumsum([0]+[hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(P[:-1], P[1:])]); T = L[-1]; O = [(a, b) for a, b in open_]; g = s.pa; cuts_ = sorted({0., T, *[v for v in L], *[max(0., min(T, a)) for o in O for a in o]}); run = []
        for u, v in zip(cuts_[:-1], cuts_[1:]):
            if v-u < .01: continue
            p, q = C.along(P, u), C.along(P, v); r = (q[1]-p[1], -(q[0]-p[0])); l = hypot(*r); r = (r[0]/l, r[1]/l); is_ = any(a-.01 <= u and v <= b+.01 for a, b in O); c = 0. if is_ else cap; e = lambda w, d, z: (w[0]-r[0]*d, w[1]-r[1]*d, w[2]+z); fm = face or BAND
            g.quad(fm, e(p, 0, low), e(q, 0, low), e(q, 0, c), e(p, 0, c)); g.quad(fm, e(p, .0, low), e(p, .16, low), e(q, .16, low), e(q, .0, low), (0, 0, -1)) if low < -.9 else None
            if is_: s.pa.quad(STEEL, e(p, 0, .004), e(q, 0, .004), e(q, .2, .004), e(p, .2, .004), (0, 0, 1)); continue
            g.quad(fm, e(p, 0, c), e(q, 0, c), e(q, .16, c), e(p, .16, c), (0, 0, 1)); g.quad(fm, e(q, .16, -.02), e(p, .16, -.02), e(p, .16, c), e(q, .16, c)); m = s.m; m.cquad(e(p, .05, -.1), e(q, .05, -.1), e(q, .05, 1.14), e(p, .05, 1.14)); run.append((e(p, .08, c), e(q, .08, c)))
            g.quad(PANEB, e(p, .08, c+.06), e(q, .08, c+.06), e(q, .08, c+.78), e(p, .08, c+.78)); s.rl.tube(POST, e(p, .08, c+.86), e(q, .08, c+.86), .026, 6); n = max(1, round((v-u)/1.5))
            for i in range(n): w = lerp(p, q, i/n); s.rl.box(POST, *e(w, .08, c-.02), .05, .02, .88, math.atan2(q[1]-p[1], q[0]-p[0]), 'nsew')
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
                yi = sg*(gap/2+.02); s.rl.tube(POST, (0, yi, za+1.02), (Lr, yi, zb+1.0), .024, 6); m.cquad((0, yi, za-.2), (Lr, yi, zb-.2), (Lr, yi, zb+1.1), (0, yi, za+1.1)); [s.rl.box(POST, Lr*(i+.5)/5, yi, za+(zb-za)*(i+.5)/5+.05, .03, .03, .95, 0, 'nsew') for i in range(5)]
            a, b, c, d = m.pt((-.6, first*W, 0)), m.pt((Lr+.5, first*W, 0)), m.pt((Lr+.5, -first*W, 0)), m.pt((-.6, -first*W, 0))
        N = [m.node(a[0], a[1], z0), m.node(b[0], b[1], zl), m.node(c[0], c[1], zl), m.node(d[0], d[1], z1)]; [m.link(p, q) for p, q in zip(N[:-1], N[1:])]; return N
    # -------------------------------------------------------------- all together
    def build(s):
        A, L, m = s.A, s.L, s.m; n = L.n; at = L.at
        if A:
            i0, i1 = at['nw']; p, q = L.I[i0], L.I[i1 % n]; l = hypot(q[0]-p[0], q[1]-p[1]); t = ((q[0]-p[0])/l, (q[1]-p[1])/l); inn = (t[1], -t[0]); s.st = (lerp(p, q, .60), math.atan2(inn[1], inn[0])); sq = C.square(0); cx, cy = sq.representative_point().coords[0]; mid = lerp(L.O[i0], L.O[i1 % n], .5); oc = (mid[0]-inn[0]*4.6, mid[1]-inn[1]*4.6); s.esc = (oc, math.atan2(t[1], t[0]))
            hole = lambda x0, x1, y: [(oc[0]+t[0]*a-inn[0]*b, oc[1]+t[1]*a-inn[1]*b) for a, b in ((x0, -y), (x1, -y), (x1, y), (x0, y))]
            for k in (0, 1, 2): s.cut[k].append(hole(-5.2, 2.7, 1.62))
        else: s.st = None
        for k in (-1, 0, 1, 2): s.floor(k)
        s.hall(); s.ways(); s.extra(); m.extra = {'badges': s.badges}
        return m
    def floor(s, k):
        A, L, m = s.A, s.L, s.m; n = L.n; at = L.at; z = s.LOW if k < 0 else k*F; low = GREYT2 if k < 0 else TILE; pub = C.public(s.b, k)
        if A:
            rg = Polygon(ring(circle(*C.CA, C.RING[1], 48))).difference(Polygon(ring(circle(*C.CA, C.RING[0]-.02, 48)))); sq = C.square(k).difference(Point(*C.CA).buffer(C.RING[1]-.02, 24)); s.slab(rg, z, k); s.slab(sq, z, k); i0, i1 = at['nw']; nw = Polygon([L.I[i % n] for i in range(i0, i1+1)]+[L.O[i % n] for i in range(i1, i0-1, -1)]).buffer(.0)
            if k >= 0: s.strip(k-1 if k else -1, i0, i1); base = [rg, sq, L.P]
            else: base = [rg, sq, L.P]
            s.lamps(C.ring(0, 360, 17., z), z)
            if k < 0:                                             # floor of the hall in bands of red and black; ramp up to floor 1 along the straight side, its beginning along the end of the hall
                r0, r1 = at['sw']; s0, s1 = at['se']; E = C.edges('A', -1); hl = L.P; rmp = Polygon([L.I[i % n] for i in range(s0, r1+1)]+[L.O[i % n] for i in range(r1, s0-1, -1)]).buffer(.0); s.bands(hl.difference(rmp), z, rad(20)); LI = L.I
                len_ = lambda P: np.cumsum([0]+[hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(P[:-1], P[1:])]); S = len_([L.I[i % n] for i in range(s0, r1+1)]); se = S[s1-s0]; zz = lambda q: s.LOW+(-3.4-s.LOW)*q/se if q < se else -3.4*(1-(q-se)/(S[-1]-se)); s.rampz = [(L.I[(s0+i) % n], L.O[(s0+i) % n], zz(S[i])) for i in range(len(S))]
                for (a, b, za), (c, d, zc) in zip(s.rampz[:-1], s.rampz[1:]):
                    for j in (0, 1): q = [(*lerp(a, b, j/2), za), (*lerp(a, b, j/2+.5), za), (*lerp(c, d, j/2+.5), zc), (*lerp(c, d, j/2), zc)]; q = q if (q[1][0]-q[0][0])*(q[3][1]-q[0][1])-(q[1][1]-q[0][1])*(q[3][0]-q[0][0]) > 0 else q[::-1]; s.fl.quad(TILE, *q, (0, 0, 1))
                    m.cquad((*a, za), (*b, za), (*d, zc), (*c, zc))
                s.parapet([(*a, za) for a, b, za in s.rampz], low=-4.2 if False else -.8, open_=[(0, 1.2)], badge=None); zr = s.rampz; [s.pa.quad(BAND, (*p[0], s.LOW-.1), (*q[0], s.LOW-.1), (*q[0], q[2]-.7), (*p[0], p[2]-.7)) for p, q in zip(zr[:-1], zr[1:])]
                for p, q in zip(zr[:-1], zr[1:]): m.cquad((*p[0], s.LOW-.1), (*q[0], s.LOW-.1), (*q[0], q[2]), (*p[0], p[2])) if max(p[2], q[2])-s.LOW > .35 else None
            else:
                for nm in ('ne', 'se', 'sw'): s.strip(k, *at[nm])
        else:
            base = [L.P]
            if k >= 0:
                for nm in ('o', 'se', 'i'): s.strip(k, *at[nm])
                if k == 0: s.flatnw()
                else: s.strip(k-1, *at['nw'])
            else: s.bands(L.P, z, None)
        for w in s.W[k]:
            g = w.poly.difference(unary_union(base).buffer(.01)); f = s.way(w, k); s.slab(g, f, k, fl=TILE if k >= 0 else GREYT2); P = [(*p[:2], f(p[0], p[1])) for p in dens3(w.P, 2.6)]; s.lamps([p for p in P if g.buffer(.1).contains(Point(p[:2]))] or P[-2:], 0)
        if k >= 0 or True:
            for i in range(0, n, 1):
                nm = L.N[i]
                if k < 0 and (A and nm in ('se', 'sw', 'nw') or not A): continue
            sides = (('ne', 'se', 'sw') if k >= 0 else ('ne',)) if A else (('o', 'se', 'i') if k >= 0 else ('o', 'i'))
            for nm in sides:
                a, b = at[nm]; P = [(*lerp(L.I[i % n], L.O[i % n], .55), s.LOW if k < 0 else L.z(i, k)) for i in range(a, b+1)]; s.lamps(P, 0)
            if k >= 0: a, b = at['nw']; s.lamps([(*lerp(L.I[i % n], L.O[i % n], .5), k*F) for i in range(a, b+1)], 0)
        for name, e in C.edges(s.b, k).items():
            if name.split('.')[0] not in {w.name for w in s.W[k]} | {'ring', 'sq', 'ne', 'se', 'sw', 'o', 'i', 'nw'}: continue
            if name == 'nw' and not A and k == 0: e = [(p[0], p[1], 0.) for p in e]
            elif name == 'nw' and not A and k > 0: a, b = at['nw']; e = [(*L.O[i % n], L.z(i, k-1)) for i in range(a, b+1)]
            s.edge(k, name, e, pub)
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
        L = s.L; a, b = L.at['nw']; n = L.n
        for i in range(a, b): p, q, r, t = L.I[i % n], L.I[(i+1) % n], L.O[(i+1) % n], L.O[i % n]; v = [(*x, 0.) for x in (p, t, r, q)]; v = v if (v[1][0]-v[0][0])*(v[3][1]-v[0][1])-(v[1][1]-v[0][1])*(v[3][0]-v[0][0]) > 0 else v[::-1]; s.fl.quad(TILE, *v, (0, 0, 1)); s.fl.quad(CEIL_, *[(x[0], x[1], CEIL-.72) for x in v[::-1]], (0, 0, -1)); s.m.cquad(*v)
    def side(s, nm, k, zf=None): a, b = s.L.at[nm]; n = s.L.n; return [(*s.L.I[i % n], zf if zf is not None else s.L.z(i, k)) for i in range(a, b+1)]
    def hall(s):
        """parapets of all galleries, stair, wall up to the roof light"""
        A, L, m = s.A, s.L, s.m; b = s.b
        if A:
            (x, y), an = s.st; nwL = C.length(s.side('nw', 0)); u0 = LineString([p[:2] for p in s.side('nw', 0)]).project(Point(x, y)); W = 2.3; low = s.LOW
            for k in (0, 1, 2):
                sw = s.side('sw', k); s.parapet(s.side('ne', k)+s.side('se', k)[1:]+sw[1:], badge=f'A{k+1}'); s.parapet(s.side('nw', 0, k*F), [(u0-W, u0+W)], badge=f'A{k+1}')
            s.dogleg(x, y, an, 0., F, first=-1); s.dogleg(x, y, an, F, 2*F, first=-1)
            # from floor -1: a flight of its own under the same landings
            s.dogleg(x+cos(an)*0., y+sin(an)*0., an, low, 0., first=-1); c, q = cos(an), sin(an)
            for sg in (-1, 1): px, py = x+c*4.0-q*sg*2.95, y+q*4.0+c*sg*2.95; s.column(px, py, low, ROOFZ[b]+.8, 1.15, 1.15, an)
            s.li.lamps([(x+c*4.6, y+q*4.6)], ROOFZ[b]+.4, .3); (ox, oy), ea = s.esc; c, q = cos(ea), sin(ea)
            for k in (-1, 0, 1):
                z0, z1 = (low if k < 0 else k*F), (k+1)*F
                for sg, up in ((-.78, True), (.78, False)): p = (ox-c*5.3-q*sg, oy-q*5.3+c*sg, z0); r = (ox+c*5.3-q*sg, oy+q*5.3+c*sg, z1); s.wa.escalator(p, r, 1.0, up, panel=WHT)
                for yy in (-1.62, 1.62): P = [(ox-c*5.2-q*yy, oy-q*5.2+c*yy, z1), (ox+c*2.7-q*yy, oy+q*2.7+c*yy, z1)]; s.parapet(P if yy > 0 else P[::-1], low=-.74)
                e = [(ox-c*5.2-q*yy, oy-q*5.2+c*yy, z1) for yy in (-1.62, 1.62)]; s.parapet(e, low=-.74)
            up_ = [(*p, ROOFZ[b]-1.45) for p in L.I]; up_.append(up_[0]); [s.wa.quad(WHT, (*p[:2], 2*F+CEIL-.02), (*q[:2], 2*F+CEIL-.02), (*q[:2], ROOFZ[b]+.9), (*p[:2], ROOFZ[b]+.9)) for p, q in zip(up_[:-1], up_[1:])]
            sd = s.side('sw', 1)
            for i in range(3, len(sd)-2, 4): p = sd[i]; q = sd[i+1]; a = math.atan2(q[1]-p[1], q[0]-p[0]); x, y = p[0]-sin(a)*.55, p[1]+cos(a)*.55; s.column(x, y, s.LOW, ROOFZ[b]-.5, .55, .55, a)
        else:
            low = s.LOW; up_ = [(*p, 0.) for p in L.I]; up_.append(up_[0]); se = s.side('se', 0); x, y = lerp(se[0], se[-1], .5)[:2]; d = (se[-1][0]-se[0][0], se[-1][1]-se[0][1]); l = hypot(*d); d = (d[0]/l, d[1]/l); inn = (d[1], -d[0]); an = math.atan2(inn[1], inn[0]); s.st = ((x, y), an); W = 2.35; hz = -2.75
            for k in (0, 1, 2):
                o = s.side('o', k); s.parapet(o, badge=f'B{k+1}'); s.parapet(s.side('i', k), badge=f'B{k+1}'); s.parapet(s.side('nw', k-1) if k else s.side('nw', 0, 0.), badge=None, open_=[(2.2, 4.8)] if k == 0 else ())
                z = se[0][2]+k*F, se[-1][2]+k*F; s.parapet([(p[0], p[1], p[2]+k*F) for p in se], [(l/2-W, l/2+W)])
            z0 = se[0][2]*.5+se[-1][2]*.5
            s.dogleg(x, y, an, hz, z0, first=-1, core=1); s.dogleg(x, y, an, z0, z0+F, first=-1); s.dogleg(x, y, an, z0+F, z0+2*F, first=-1); c, q = cos(an), sin(an); R = lambda u, v: (x+c*u-q*v, y+q*u+c*v)
            pl = [R(-.1, -4.2), R(8.2, -4.2), R(8.2, 4.2), R(-.1, 4.2)]; s.fl.flat(TILE, Polygon(pl), hz, True, 2.4, True); nst = 11; r_ = (hz-low)/nst; s.wa.stairs(*R(8.2+nst*.32, 0.), low, an+pi, 8.4, nst, r_, .32, STEPT, GREYT, under=False)
            for sg in (-1, 1): a, b_ = R(-.1, 4.2*sg), R(8.2, 4.2*sg); a, b_ = (a, b_) if sg < 0 else (b_, a); s.wa.quad(WHT, (*a, low), (*b_, low), (*b_, hz), (*a, hz)); m.cquad((*a, low), (*b_, low), (*b_, hz), (*a, hz)); P = [(*a, hz), (*b_, hz)]; s.parapet(P, low=-.3)
            bx, by = R(1.95, 0.); s.wa.box(BRICKC, bx, by, hz, 3.3, .46, ROOFZ[b]+1.2-hz, an, 'nsew'); m.cbox(bx, by, hz, 3.3, .46, ROOFZ[b]+1.2-hz, an); tx, ty = R(3.62, 0.); s.wa.lathe(WHT, tx, ty, [(.10, 0), (.9, 3.2)], 4, ROOFZ[b]-1.6)
            for p, q_ in zip(up_[:-1], up_[1:]): s.wa.quad(WHT, (*p[:2], 2*F+CEIL-.02), (*q_[:2], 2*F+CEIL-.02), (*q_[:2], ROOFZ[b]+.9), (*p[:2], ROOFZ[b]+.9))
            # glass lifts in white towers beside the inner gallery, moving stairs from floor -1 to the end by the bridge
            i0, i1 = L.at['i']; k_ = i1-3; p, r = L.I[k_ % L.n], L.I[(k_+1) % L.n]; a = math.atan2(r[1]-p[1], r[0]-p[0]); 
            for j, dd in enumerate((0., 2.7)): lx, ly = p[0]+cos(a)*dd+sin(a)*1.05, p[1]+sin(a)*dd-cos(a)*1.05; zz = [low]+[L.z(k_, k)+(L.z(k_+1, k)-L.z(k_, k))*dd/3. for k in (0, 1, 2)]; s.th.lift(lx, ly, a+pi/2, zz, cabin=j+1); s.column(lx+sin(a)*1.35, ly-cos(a)*1.35, low, ROOFZ[b]+.6, 2.2, .5, a)
            nw = s.side('nw', 0, 0.); u = C.along(nw, 3.5); d2 = (nw[-1][0]-nw[0][0], nw[-1][1]-nw[0][1]); l2 = hypot(*d2); d2 = (d2[0]/l2, d2[1]/l2); i2 = (d2[1], -d2[0])
            for sg, up in ((-.75, True), (.75, False)): q0 = (u[0]+d2[0]*sg, u[1]+d2[1]*sg, 0.); p0 = (q0[0]+i2[0]*10.9, q0[1]+i2[1]*10.9, low); s.wa.escalator(p0, q0, 1., up, panel=WHT)
    def ways(s):
        """where people walk"""
        A, L, m = s.A, s.L, s.m; n = L.n; at = L.at; G = {}
        def line(P, step=3.2): P = dens3(P, step); N = [m.node(*p, join=1.1) for p in P]; [m.link(a, b) for a, b in zip(N[:-1], N[1:]) if a != b]; return N
        for k in (-1, 0, 1, 2):
            z = s.LOW if k < 0 else k*F; Mid = lambda nm, kk, zf=None: [(*lerp(L.I[i % n], L.O[i % n], .5), zf if zf is not None else L.z(i, kk)) for i in range(at[nm][0], at[nm][1]+1)]
            if A:
                R = C.ring(0, 360, 17., z); line(R); a = C.pol(C.CA, 17., -56); nw = Mid('nw', 0, z); (ox, oy), ea = s.esc; q1, q2 = (ox-cos(ea)*7., oy-sin(ea)*7., z), (ox+cos(ea)*7., oy+sin(ea)*7., z); line([(*C.pol(C.CA, 17., -78), z), q1, nw[1]]); line([(*C.pol(C.CA, 17., -36), z), q2, nw[-2]]); line([(*C.pol(C.CA, 17., -56), z), q2])
                if k >= 0: line(nw); line([nw[-1]]+Mid('ne', k)+Mid('se', k)[1:]+Mid('sw', k)[1:]+([nw[0]] if k == 2 else [])); 
                else: line([(*lerp(a_, b_, .5), z_) for a_, b_, z_ in s.rampz]+[(*nw[0][:2], 0.)]); c = L.V.centroid; line(Mid('ne', 0, z)+[(*lerp(L.I[at['se'][0]], L.O[at['se'][0]], .5), z)]); line([nw[-1], (*C.along([(*p, 0.) for p in C.A_NE], 6.)[:2], z)]); line([Mid('ne', 0, z)[0], nw[-1]])
            else:
                if k >= 0: line(Mid('o', k)+Mid('se', k)[1:]+Mid('i', k)[1:]); line(Mid('nw', k-1) if k else Mid('nw', 0, 0.))
                else: line(Mid('o', 0, z)); line([(*C.pol(C.CB, 21., a_), z) for a_ in range(38, 112, 8)]); line([(*C.pol(C.CB, 27., a_), z) for a_ in range(66, 106, 8)]); line([(*C.pol(C.CB, 21., 108), z), (*C.pol(C.CB, 27., 106), z), (*C.pol(C.CB, 33.6, 108), z)])
            for w in s.W[k]: f = s.way(w, k); line([(*p[:2], f(p[0], p[1])) for p in dens3(w.P, 3.)])
    def extra(s):
        m, A, L = s.m, s.A, s.L; b = 'A' if A else 'B'
        for k, g in (('1', C.G1), ('3', C.G3), ('5', C.G5), ('7', C.G7)) if A else (('2', C.G2), ('4', C.G4), ('6', C.G6)): pass
        P = C.PA if A else C.PB; x0, y0, x1, y1 = P.bounds; m.zone('mall', x0, y0, s.LOW-.5, x1, y1, ROOFZ[b]+.6, True, 'mall')
        if A:                                                     # passages under the street belong to A
            for p, q, w, nm in ((C.NBA, C.NBB, 5., 'n'), (C.SBA, C.SBB, 5., 's')):
                a, c = (*p, C.LOW_A), (*q, C.LOW_B); W = C.Way(nm, [a, lerp(a, c, .5), c], w); f = lambda x, y, a=a, c=c: a[2]+(c[2]-a[2])*max(0, min(1, ((x-a[0])*(c[0]-a[0])+(y-a[1])*(c[1]-a[1]))/((c[0]-a[0])**2+(c[1]-a[1])**2))); s.slab(W.poly, f, -1, fl=GREYT2)
                for side_ in (W.L, W.R[::-1]):
                    l = C.length(side_); nn = round(l/2.6)
                    for i in range(nn): u, v = C.along(side_, l*i/nn), C.along(side_, l*(i+1)/nn); s.wa.quad(STEEL, (*u[:2], u[2]-.05), (*v[:2], v[2]-.05), (*v[:2], v[2]+.14), (*u[:2], u[2]+.14)); s.wa.quad(WHT, (*u[:2], u[2]+.14), (*v[:2], v[2]+.14), (*v[:2], v[2]+CEIL+.05), (*u[:2], u[2]+CEIL+.05))
                    u, v = side_[0], side_[-1]; r = (v[1]-u[1], -(v[0]-u[0])); m.cwall((u[0]+v[0])/2-r[0]/l*.1, (u[1]+v[1])/2-r[1]/l*.1, -4.9, l, .2, 4.4, math.atan2(v[1]-u[1], v[0]-u[0]))
                s.lamps([a, c], 0, 2.4); N = [m.node(*lerp(a, c, i/8), join=1.1) for i in range(9)]; [m.link(i, j) for i, j in zip(N[:-1], N[1:])]
            m.zone('mall', -1068, 236, -5.2, -985, 325, -.9, True, 'mall')
def dens3(P, step):
    o = []
    for a, b in zip(P[:-1], P[1:]): n = max(1, round(hypot(b[0]-a[0], b[1]-a[1])/step)); o += [lerp(a, b, i/n) for i in range(n)]
    return o+[P[-1]]
if __name__ == '__main__':
    o = next((a[5:] for a in sys.argv if a.startswith('-out=')), ''); W = [b for b in 'AB' if b in sys.argv] or ['A', 'B']
    for b in W:
        m = House(b).build()
        if '-dark' not in sys.argv: import bake; bake.light(m, sky=(1.5, 1.6, 1.8))
        m.save(os.path.join(OUT, f'center_{b.lower()}{o}.pack.json'))
        if not o: register('center_'+b.lower())
