"""Builds game/assets/landmarks/spiral.pack.json: the spiral tower beside the shopping centre as a building site in December 2026.
50 of 88 floors stand: every floor plan is a snail curve that is turned by 8 degrees against the one below, so that a stair of terraces winds up around the tower.
Glass up to the 27th floor (uneven front), open floors with safety nets above, screens around the top, the concrete core six floors ahead with its climbing formwork, two luffing cranes, a hoist, yard, hoarding.
Usage: python spiral.py [-out=_try]      frame of the tower: C, turned by A0; u = long axis, v = towards the street in the north; heights: 0 = H0 (yard)"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from terrain import T
C = (585.5, 330.); A0 = rad(-19.8); H0 = -6.55
F0 = 16.8; FH = 3.92; NF = 50; CORE = (11.5, 8.5); FAR = 420
N = 90; DP = 2*pi/N; DA = 2*DP; PHI0 = 2*DP; STEP = 6.2; A, B, EX = 20.6, 17.4, 2.5             # snail curve: super-ellipse A x B plus up to STEP metres
OPEN0 = 24                                                     # from this floor on the inside can be seen
HG = (30, 31); HA_ = 31*DP                                     # window columns taken by the hoist
CRA = (-7.6, -3.4); CRB = (7.4, 2.6)                           # cranes, standing in the core
def P(c, l=1): return plain(l, srgb(c))
CONC = world(8, (206, 203, 197)); BAND = plain(1, (212, 209, 200)); FIN = plain(2, (176, 180, 182)); SOFT = world(8, (120, 118, 114)); GALV = plain(2, (150, 154, 158)); YEL = P('#e0ac22'); ORANGE = P('#cf6a34', 0); RED = P('#c8281e'); WHT = P('#eceae4'); PLY = world(30, (226, 190, 120)); RUST = P('#8a4a2c', 0); BLUE = P('#2a5c9c'); GREEN = P('#3c6a52', 0); LITC = glow((34, 27, 17)); LITP = glow((44, 38, 28)); DARK = plain(0, (18, 20, 22))
def G_(x, y): return T(x, y)+.14-H0
def se(t): return ((abs(cos(t))/A)**EX+(abs(sin(t))/B)**EX)**(-1/EX)
def fz(i): return F0+(i-3)*FH
def plan(i, d=0., n=N):
    """outline of floor i: n + 1 points counter-clockwise, from the outer end of the snail curve to its inner end"""
    k = 1-.05*fz(i)/340; p0 = PHI0+DA*i; return [(r*cos(t), r*sin(t)) for j in range(n+1) for t in (p0+2*pi*j/n,) for r in (k*(se(t)+STEP*(1-j/n))+d,)]
def col(i, j): return (PHI0/DP+2*i+j) % N                      # number of the window column (fixed in space) of panel j on floor i
def glazed(i, c): return i <= 27+(0, 0, 2, 2, 3, 1, 1, -1, -2, -2)[int(c)//9] and c not in HG
def runs(F):
    """consecutive equal flags -> (value, first, last+1)"""
    o = 0
    for k in range(1, len(F)+1):
        if k == len(F) or F[k] != F[o]: yield F[o], o, k; o = k
def grad(g, mat, a, b, za, zb, ca, cb, up):
    """strip between two curves with one brightness on each side"""
    n = len(a); V = [(*p, za) for p in a]+[(*p, zb) for p in b]; K = [tuple(int(v*ca) for v in mat.c)]*n+[tuple(int(v*cb) for v in mat.c)]*n; T_ = []
    for j in range(n-1): T_ += [(j, j+1, n+j+1), (j, n+j+1, n+j)] if not up else [(j, n+j+1, j+1), (j, n+j, n+j+1)]
    if (b[0][0]-a[0][0])*(a[1][1]-a[0][1])-(b[0][1]-a[0][1])*(a[1][0]-a[0][0]) > 0: T_ = [t[::-1] for t in T_]
    g.mesh(mat, V, (0, 0, 1 if up else -1), T_, C=K)
def lattice(g, p, q, w, h, step, cols, leg=.13, dia=.07, w1=None, h1=None, faces=4):
    """square lattice girder p -> q with alternating colours; w1, h1 = size at the far end"""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q-p); t = (q-p)/L; r = np.cross(t, (0, 0, 1.)); r = np.array((0, 1., 0)) if np.linalg.norm(r) < 1e-6 else r/np.linalg.norm(r); v = np.cross(r, t); n = max(1, round(L/step)); w1 = w if w1 is None else w1; h1 = h if h1 is None else h1
    def X(k, a, b): f = k/n; return tuple(p+(q-p)*f+r*a*(w+(w1-w)*f)/2+v*b*(h+(h1-h)*f)/2)
    K = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; per = max(1, round(6/step)); k = 0
    while k < n: e = min(n, k+per); [g.beam(cols[(k//per) % len(cols)], X(k, *c), X(e, *c), leg, leg, caps=e == n or k == 0) for c in K]; k = e
    for k in range(n):
        m = cols[(k//per) % len(cols)]
        for f in range(faces): a, b = K[f], K[(f+1) % 4]; a, b = (a, b) if (k+f) % 2 else (b, a); g.beam(m, X(k, *a), X(k+1, *b), dia, dia, caps=False)
        if k % 2 == 0: [g.beam(m, X(k, *K[f]), X(k, *K[(f+1) % 4]), dia, dia, caps=False) for f in (0, 2)]
def drum(g, mat, p, q, prof, seg=14, stripe=None):
    """body turned around the line p -> q; prof = [(0..1 along the line, radius)]"""
    p, q = np.array(p, float), np.array(q, float); t = q-p; L = np.linalg.norm(t); t /= L; u = np.cross(t, (0, 0, 1.)); u /= np.linalg.norm(u); w = np.cross(u, t); V, N_, T_, K = [], [], [], []; n = len(prof)
    for i, (f, r) in enumerate(prof):
        a, b = prof[max(0, i-1)], prof[min(n-1, i+1)]; sl = -(b[1]-a[1])/max(1e-6, (b[0]-a[0])*L)
        for j in range(seg+1): c, s = cos(2*pi*j/seg), sin(2*pi*j/seg); d = u*c+w*s; V.append(tuple(p+t*L*f+d*r)); e = d+t*sl; N_.append(tuple(e/np.linalg.norm(e))); K.append(stripe.c if stripe and (j+i) % 5 == 0 else mat.c)
    for i in range(n-1):
        for j in range(seg): a, b, c, d = i*(seg+1)+j, i*(seg+1)+j+1, (i+1)*(seg+1)+j+1, (i+1)*(seg+1)+j; T_ += [(a, c, b), (a, d, c)]
    g.mesh(mat, V, N_, T_, C=K)

# ------------------------------------------------------------------ tower
def floors(m, g, gl):
    r = random.Random(4)
    for i in range(3, NF+1):
        z0, z1 = fz(i), fz(i+1); Q = plan(i); lo = plan(i-1) if i > 3 else plan(i, .3); fl = [glazed(i, col(i, j)) for j in range(N)]
        # ---- glass: every panel a little different in tone and tilt, as real panes are
        for j in range(N):
            c = col(i, j); a, b = Q[j], Q[j+1]
            if not fl[j]:
                if c not in HG and glazed(i-2, c): g.beam(FIN, (*a, z0), (*a, z1-.3), .07, .16, caps=False)     # brackets wait for the glass
                continue
            t = ((b[0]-a[0]), (b[1]-a[1])); L = hypot(*t); n = np.array((t[1]/L, -t[0]/L, 0.))+np.array([r.gauss(0, .012) for _ in range(3)]); n /= np.linalg.norm(n); f = r.uniform(.86, 1.10); k = (74*f, 100*f, 122*f)
            q = r.random(); m_ = P('#9cc4dc', 0) if q < .014 else DARK if i > 21 and q < .035 else LITP if q > (.982 if i < 20 else .955) else plain(3, k); g.mesh(m_, [(*a, z0+.13), (*b, z0+.13), (*b, z1-.55), (*a, z1-.55)], tuple(n), ((0, 1, 2), (0, 2, 3)))
            u = (n[0], n[1]); g.mesh(FIN, [(*a, z0+.13), (a[0]+u[0]*.17, a[1]+u[1]*.17, z0+.13), (a[0]+u[0]*.17, a[1]+u[1]*.17, z1-.55), (*a, z1-.55)], (t[0]/L, t[1]/L, 0.), ((0, 1, 2), (0, 2, 3)))
        # ---- slab edge: metal band where the glass below is in, bare concrete elsewhere
        if i > 3:
            F = [glazed(i-1, col(i-1, j)) for j in range(N)]; F.append(F[0]); W = lo+[lo[0]]
            for v, a, b in runs(F): g.sweep(BAND if v else CONC, W[a:b+1], [(0, z0-.56), (.28, z0-.56), (.28, z0+.14), (-.35, z0+.14)] if v else [(-.02, z0-.30), (0, z0-.30), (0, z0)], smooth=True)
            if i < OPEN0:                                     # terrace on the step of the spiral
                for j in range(2): g.quad(world(2, (226, 220, 210)), (*lo[j], z0+.15), (*lo[j+1], z0+.15), (*Q[N-1+j], z0+.15), (*Q[N-2+j], z0+.15))
            if all(F[:3]) and i <= 29: g.railing([Q[N-2], lo[0], lo[1], lo[2]], z0+.14, 'glass', 1.05, post=3., rail=STEEL, solid=False, twin=False)
        a, b = Q[N], Q[0]                                    # the straight wall at the end of the snail curve
        if fl[0]: g.quad(plain(3, (80, 106, 128)), (*a, z0+.13), (*b, z0+.13), (*b, z1-.55), (*a, z1-.55)); c = lerp(a, b, .5); g.beam(FIN, (*c, z0+.13), (*c, z1-.55), .08, .2, caps=False)
        if i < OPEN0:                                        # dark room behind the hoist
            t0, t1 = 29.6*DP, 32.4*DP; w = [(R*cos(t), R*sin(t)) for t in (t0, t1) for R in (se(t)-3.4,)]; q = [p for j, p in enumerate(Q[:-1]) if col(i, j) in (30, 31, 32)]
            if len(q) == 3: q = sorted(q, key=lambda p: math.atan2(p[1], p[0])); g.quad(plain(0, (60, 60, 58)), (*w[0], z0), (*w[1], z0), (*w[1], z1-.3), (*w[0], z1-.3)); g.quad(CONC.k(.8), (*q[0], z0+.01), (*q[-1], z0+.01), (*w[1], z0+.01), (*w[0], z0+.01)); g.quad(CONC.k(.4), (*w[0], z1-.31), (*w[1], z1-.31), (*q[-1], z1-.31), (*q[0], z1-.31)); [g.quad(plain(0, (96, 94, 90)), (*a_, z0), (*b_, z0), (*b_, z1-.3), (*a_, z1-.3)) for a_, b_ in ((w[0], q[0]), (q[-1], w[1]))]
            continue
        # ---- open floor: concrete floor and ceiling with darker middle, columns, core, things that lie about
        inn = plan(i, -3.6); grad(g, CONC, Q, inn, z1-.30, z1-.30, .66, .20, False); g.poly(LITC if i % 3 != 1 else CONC.k(.18), [(*p, z1-.30) for p in inn[:-1][::-1]], (0, 0, -1)); lo_ = plan(i-1, -3.6); grad(g, CONC, lo, lo_, z0, z0, .92, .42, True); g.poly(CONC.k(.34), [(*p, z0) for p in lo_[:-1]], (0, 0, 1))
        k = 1-.05*z0/340
        for e in range(15): t = 2*pi*(e+.35)/15; R = k*se(t)-1.9; g.cyl(CONC.k(.80), R*cos(t), R*sin(t), z0, .46, z1-z0-.30, 8, top=False)
        core_storey(g, z0, z1-.3, r); clutter(g, gl, i, z0, z1, lo_, k, r)
def core_storey(g, z0, z1, r):
    U, V = CORE; X = [(-U, -V), (U, -V), (U, V), (-U, V)]
    for s in range(4):
        a, b = X[s], X[(s+1) % 4]; d = r.uniform(.3, .7); zd = z0+2.3; w = 1.1/hypot(b[0]-a[0], b[1]-a[1])
        for t0, t1, e0, e1 in ((0, d-w, z0, z1), (d+w, 1, z0, z1), (d-w, d+w, zd, z1)): p, q = lerp(a, b, t0), lerp(a, b, t1); zm = (e0+e1)/2; M = [CONC.k(f).c for f in (.40, .56, .26)]; g.mesh(CONC, [(*p, e0), (*q, e0), (*p, zm), (*q, zm), (*p, e1), (*q, e1)], ((b[1]-a[1])/hypot(b[0]-a[0], b[1]-a[1]), -(b[0]-a[0])/hypot(b[0]-a[0], b[1]-a[1]), 0.), [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)], C=[M[0], M[0], M[1], M[1], M[2], M[2]])
def clutter(g, gl, i, z0, z1, lo, k, r):
    """stacks, partitions, props, light strings, edge protection of one open floor"""
    for _ in range(4):
        t = r.uniform(0, 2*pi); R = k*se(t)-r.uniform(2.6, 5.4); x, y = R*cos(t), R*sin(t); w, d, h = r.uniform(1., 2.4), r.uniform(.8, 1.2), r.uniform(.5, 1.6); g.box(r.choice((plain(0, (120, 120, 116)), PLY.k(.6), P('#6c7f8c', 0), P('#b8a070', 0), P('#d8d6cc', 0))), x, y, z0, w, d, h, t+pi/2, 'nsewt')
    for _ in range(3 if i < 44 else 0): t = r.uniform(0, 2*pi); R = k*se(t)-r.uniform(4.4, 6.5); g.box(plain(0, (128, 126, 120)), R*cos(t), R*sin(t), z0, .12, r.uniform(3, 5), z1-z0-.32, t, 'nsew')
    for e in range(9): t = 2*pi*(e+.5*(i % 2))/9; R = k*se(t)-4.2; x, y = R*cos(t), R*sin(t); c, s = cos(t+pi/2), sin(t+pi/2); gl.box(glow((255, 226, 176)), x, y, z1-.52, 1.3, .16, .10, t+pi/2, 'nsewb')
    if i >= 48:                                              # props under the fresh slabs
        for e in range(46): t = 2*pi*e/46+r.uniform(-.03, .03); R = k*se(t)-(1.0, 2.9, 5.)[e % 3]; g.beam(YEL if e % 4 else GALV, (R*cos(t), R*sin(t), z0), (R*cos(t), R*sin(t), z1-.46), .09, .09, caps=False)
        for e in range(23): t = 2*pi*e/23; a = [(k*se(t)-q)*c for q in (.4, 6.) for c in (cos(t), sin(t))]; g.beam(P('#e2c23a', 0), (a[0], a[1], z1-.38), (a[2], a[3], z1-.38), .10, .16, caps=False)
def edges(m, g):
    """railings with orange mesh, green nets, catch nets, screens around the top"""
    r = random.Random(9)
    for i in range(24, 48):
        z = fz(i); Q = plan(i-1, -.12); mesh = i % 7 not in (3, 6)
        for j in range(N):
            c = col(i-1, j)
            if c in HG or glazed(i, c): continue
            a, b = Q[j], Q[j+1]; f = r.uniform(.75, 1.05)
            if mesh and r.random() > .06: g.quad(ORANGE.k(f), (*a, z+.10), (*b, z+.10), (*b, z+1.02+r.uniform(-.05, .03)), (*a, z+1.02))
            else: g.beam(YEL, (*a, z+.55), (*b, z+.55), .04, .10, caps=False)
            g.beam(YEL, (*a, z+1.08), (*b, z+1.08), .05, .10, caps=False)
            if j % 2 == 0: g.beam(GALV, (*a, z), (*a, z+1.2), .05, .05, caps=False)
    for i0, i1, c0, c1 in ((35, 38, 14, 22), (32, 34, 62, 72), (41, 44, 72, 81), (39, 41, 42, 49)):          # green nets over whole floors
        for i in range(i0, i1+1):
            Q = plan(i, .22)
            for j in range(N):
                if c0 <= col(i, j) <= c1: a, b = Q[j], Q[j+1]; w = [(q[0]*e, q[1]*e) for q in (a, b) for e in ((.994, 1.010) if (j+(q is b)) % 2 else (1.006, .998))]; z = fz(i)-.25+r.uniform(0, .25); [g.quad(GREEN.k(r.uniform(.62, 1.05)), (*p, e0), (*q, e0), (*q_, e1), (*p_, e1)) for p, q, p_, q_, e0, e1 in ((w[0], w[2], w[1], w[3], z, z+2.0), (w[1], w[3], w[0], w[2], z+2.0, fz(i+1)-.30))]
    for i in (33, 43):                                       # catch nets on outriggers
        Q = plan(i-1, 0.); O = plan(i-1, 3.1); z = fz(i)-.6
        for j in range(0, N, 2):
            if col(i-1, j) in (29, 30, 31, 32): continue
            a, b, c, d = Q[j], Q[j+2], O[j+2], O[j]; f = r.uniform(.8, 1.05); g.quad(plain(0, (70*f, 84*f, 78*f)), (*a, z), (*d, z+1.25), (*c, z+1.25), (*b, z)); g.beam(GALV, (*a, z-.05), (*d, z+1.2), .09, .09, caps=False); g.beam(GALV, (*a, z-1.9), (*lerp(a, d, .62), z+.66), .06, .06, caps=False); g.beam(ORANGE, (*d, z+1.27), (*c, z+1.27), .08, .08, caps=False)
    z0, z1 = fz(47)-1.2, fz(51)+1.5; Q = plan(49, .95); K = 4; H = (z1-z0)/K       # climbing screens
    for j in range(N):
        if col(49, j) in (29, 30, 31, 32): continue
        a, b = Q[j], Q[j+1]; w = r.random(); a_, b_ = lerp(a, b, .03), lerp(a, b, .97)
        for k in range(K):
            if (k, j % 11) in ((3, 4), (0, 8)): continue
            f = .92+.12*((j//6+k) % 2)+r.uniform(-.03, .03); g.quad(world(20, (150*f, 176*f, 196*f)) if (j//15) % 2 else world(20, (214*f, 212*f, 204*f)), (*a_, z0+H*k+.05), (*b_, z0+H*k+.05), (*b_, z0+H*(k+1)-.05), (*a_, z0+H*(k+1)-.05))
        if j % 3 == 0: g.beam(GALV, (*lerp((0, 0), a, .992), z0-.4), (*lerp((0, 0), a, .992), z1+.2), .14, .14)
    for k in range(K+1): q = [p for p in plan(49, .82)]; g.sweep(GALV, q, [(0, z0+H*k-.06), (0, z0+H*k+.06)])
def top(m, g, gl):
    """working deck, rebar, core with climbing formwork, concrete boom"""
    r = random.Random(12); z = fz(NF+1); D = plan(NF, -.2); half = Polygon(D).intersection(Polygon([(-40, -40), (6, -40), (-3, 40), (-40, 40)])).difference(sbox(-CORE[0]-.2, -CORE[1]-.2, CORE[0]+.2, CORE[1]+.2)); U, V = CORE
    g.prism(PLY, half, z-.30, z-.12, bottom=PLY.k(.5)); c = half.buffer(-1.2)
    for q in polys(c):                                       # reinforcement
        x0, y0, x1, y1 = q.bounds
        for a in np.arange(x0, x1, 1.1): [g.beam(RUST, (*l.coords[0], z-.05), (*l.coords[-1], z-.05), .05, .05, caps=False) for l in lines(LineString([(a, y0), (a, y1)]).intersection(q))]
        for a in np.arange(y0, y1, 1.1): [g.beam(RUST, (*l.coords[0], z), (*l.coords[-1], z), .05, .05, caps=False) for l in lines(LineString([(x0, a), (x1, a)]).intersection(q))]
    k = 1-.05*z/340
    for e in range(15):
        t = 2*pi*(e+.35)/15; R = k*se(t)-1.9; x, y = R*cos(t), R*sin(t)
        for a in range(6): g.beam(RUST, (x+.3*cos(a*pi/3), y+.3*sin(a*pi/3), z-.4), (x+.3*cos(a*pi/3), y+.3*sin(a*pi/3), z+1.3), .045, .045, caps=False)
    ct = z+5*FH; X = [(-U, -V), (U, -V), (U, V), (-U, V)]
    for q in range(7):                                       # pours of the core, each with its own shade
        e0 = z-.4+(ct-z+.4)*q/7; e1 = z-.4+(ct-z+.4)*(q+1)/7; f = r.uniform(.86, 1.); g.sweep(CONC.k(f), X, [(0, e0), (0, e1-.04)], True, smooth=False); g.sweep(CONC.k(.55), X, [(-.03, e1-.04), (-.03, e1)], True, smooth=False)
    for s, (a, b) in enumerate(zip(X, X[1:]+X[:1])):          # door openings
        for q in range(5): p = lerp(a, b, .5); ang = math.atan2(b[1]-a[1], b[0]-a[0]); w = 1.; e = z+.1+q*FH; g.quad(DARK, *[(p[0]+cos(ang)*u+sin(ang)*.03, p[1]+sin(ang)*u-cos(ang)*.03, h) for u, h in ((-w, e), (w, e), (w, e+2.3), (-w, e+2.3))])
    g.quad(CONC.k(.4), (-U, -V, ct-1.), (U, -V, ct-1.), (U, V, ct-1.), (-U, V, ct-1.))
    F = [(p[0]*1.022, p[1]*1.03) for p in X]
    for s, (a, b) in enumerate(zip(F, F[1:]+F[:1])):
        L = hypot(b[0]-a[0], b[1]-a[1]); ang = math.atan2(b[1]-a[1], b[0]-a[0]); n = round(L/1.9)
        with m.at(a[0], a[1], ct-3.9, ang):
            for j in range(n): u = L*(j+.5)/n; g.box(YEL if (j+s) % 5 else RED, u, -.12, 0, L/n-.08, .16, 4.5, faces='nsewt'); [g.box(P('#5a5e64', 2), u+e, -.32, .1, .12, .22, 4.2, faces='sew') for e in (-.45, .45)]; [g.box(RED, u, -.40, e, L/n-.05, .10, .14, faces='nstb') for e in (.6, 2., 3.4)]
    for e, w in ((ct+.7, 1.9), (ct-4.1, 2.9), (ct-7.9, 2.4)):
        O = [(p[0]+math.copysign(w, p[0]), p[1]+math.copysign(w, p[1])) for p in X]; g.prism(PLY.k(.8), Polygon(O, [[(p[0]*1.03, p[1]*1.04) for p in X]]), e-.12, e, bottom=PLY.k(.35)); g.sweep(YEL, O, [(0, e+1.1), (.05, e+1.1), (.05, e+1.18), (0, e+1.18)], True, smooth=False)
        for a, b in zip(O, O[1:]+O[:1]):
            n = round(hypot(b[0]-a[0], b[1]-a[1])/2.2)
            for j in range(n): p, q = lerp(a, b, j/n), lerp(a, b, (j+1)/n); g.quad((ORANGE if e > ct else BLUE).k(r.uniform(.8, 1.05)), (*p, e+.02), (*q, e+.02), (*q, e+(1.0 if e > ct or e < ct-5 else 2.3)), (*p, e+(1.0 if e > ct or e < ct-5 else 2.3))); g.beam(GALV, (*p, e-.1), (*p, e+1.15), .07, .07, caps=False); g.beam(P('#c8281e'), (p[0], p[1], e-.12), (p[0]*.88, p[1]*.86, e-1.6), .10, .10, caps=False)
    for s, (a, b) in enumerate(zip(X, X[1:]+X[:1])):
        n = 22 if s % 2 == 0 else 16
        for j in range(n): p = lerp(a, b, (j+.5)/n); g.beam(RUST, (p[0]*.985, p[1]*.98, ct-.2), (p[0]*.985, p[1]*.98, ct+1.5+.3*(j % 2)), .04, .04, caps=False)
    g.box(WHT, 1.5, -4.6, ct+.7, 3., 2.3, 2.4); g.box(DARK, 1.5, -5.77, ct+1.7, 1.6, .02, .9); [gl.box(glow((255, 240, 210)), x, y, ct+3.4, .5, .3, .35) for x, y in ((-U-1.6, -V-1.6), (U+1.6, V+1.6), (U+1.6, -V-1.6), (-U-1.6, V+1.6))]; [g.beam(GALV, (x, y, ct+.7), (x, y, ct+3.4), .09, .09, caps=False) for x, y in ((-U-1.6, -V-1.6), (U+1.6, V+1.6), (U+1.6, -V-1.6), (-U-1.6, V+1.6))]
    # concrete placing boom on the deck
    b = [(-15.5, 5.5, z-.2), (-15.5, 5.5, z+7.2), (-9.5, 12.0, z+12.6), (-14.8, 13.8, z+6.4), (-17.8, 6.8, z+2.9)]; lattice(g, b[0], b[1], .8, .8, 1.5, [RED], .1, .05)
    for p, q, w in ((b[1], b[2], .42), (b[2], b[3], .34), (b[3], b[4], .26)): g.beam(WHT, p, q, w, w*1.3); g.tube(GALV, (p[0], p[1]+.3, p[2]+.3), (q[0], q[1]+.3, q[2]+.3), .07, 6)
    g.tube(DARK, b[4], (b[4][0], b[4][1], z+.6), .09, 6)
def lines(g): return [g] if g.geom_type == 'LineString' and g.length > .3 else [q for p in getattr(g, 'geoms', []) for q in lines(p)]

# ------------------------------------------------------------------ cranes and hoist
def crane(m, g, gs, gl, x, y, z0, zs, jl, ja, yaw, hook, load):
    """luffing crane: mast (g) and everything that turns (gs, gl); ja = angle of the jib"""
    lattice(g, (x, y, z0), (x, y, zs), 2.1, 2.1, 2.1, [WHT, RED], .20, .09); [g.box(YEL, x, y, e, 2.9, 2.9, .5) for e in np.arange(z0+5, zs-3, 13.)]
    with m.at(x, y, zs, yaw):
        g_ = gs; g_.cyl(DARK, 0, 0, 0, 1.25, .5, 16); g_.cyl(WHT, 0, 0, .5, 1.5, .5, 16); g_.box(RED, -2.8, 0, 1., 11.4, 2.5, .45); g_.railing([(2.7, 1.25), (-8.4, 1.25), (-8.4, -1.25), (.4, -1.25)], 1.45, 'tube', 1.0, metal=YEL, post=2.2, solid=False)
        for k in range(4): g_.box(P(('#9a9a94', '#8c8c86')[k % 2], 0), -8.1+k*.78, 0, 1.46, .70, 2.3, 2.3)
        g_.box(WHT, -3.6, 0, 1.46, 2.1, 1.9, 1.9); g_.box(GALV, -1.6, 0, 1.46, 1.2, 1.3, 1.0); g_.bevel(WHT, 1.9, -2.05, .75, 1.9, 1.45, 2.15, .12); g_.box(plain(3, (50, 66, 78)), 2.55, -2.05, 1.25, .72, 1.49, 1.3, faces='nsew'); g_.box(BLACK, 1.9, -2.05, .55, 1.6, 1.2, .18)
        Tp = (-2.7, 0, 10.6)
        for s in (-1, 1): g_.beam(RED, (.7, s*1.0, 1.4), (Tp[0], s*.35, Tp[2]), .24, .24); g_.beam(RED, (-6.6, s*1.0, 1.4), (Tp[0], s*.35, Tp[2]), .16, .16)
        for e in (.35, .65): g_.beam(RED, (*lerp((.7, 1.), (Tp[0], .35), e), 1.4+9.2*e), (*lerp((.7, -1.), (Tp[0], -.35), e), 1.4+9.2*e), .14, .14)
        g_.box(WHT, Tp[0], 0, Tp[2]-.1, .9, 1.3, .5); d = (cos(ja), sin(ja)); J = lambda s, e=0.: (1.8+d[0]*s-d[1]*e, 0., 1.9+d[1]*s+d[0]*e); L1_, L2_ = 5., jl-6.
        lattice(g_, J(0), J(L1_), .5, .5, 2.4, [RED], .17, .08, 1.5, 1.7); lattice(g_, J(L1_), J(L2_), 1.5, 1.7, 2.4, [WHT, RED], .15, .075); lattice(g_, J(L2_), J(jl), 1.5, 1.7, 2.4, [RED], .15, .07, .5, .5)
        for s in (-1, 1): g_.tube(DARK, (Tp[0], s*.4, Tp[2]+.2), (*J(jl-3, .85)[:1], s*.5, J(jl-3, .85)[2]), .045, 4); g_.tube(DARK, (Tp[0], s*.4, Tp[2]+.2), (-4.2, s*.6, 3.2), .04, 4)
        for q in range(int(jl//4)): a, b = J(q*4+1.2, -.95), J(q*4+3.6, -.95); gl.quad(glow((255, 236, 196)), (a[0], .14, a[2]), (a[0], -.14, a[2]), (b[0], -.14, b[2]), (b[0], .14, b[2])); [gl.quad(glow((255, 236, 196)), *((a[0], s*.86, a[2]+1.9), (b[0], s*.86, b[2]+1.9), (b[0], s*.86, b[2]+2.05), (a[0], s*.86, a[2]+2.05))[::-s]) for s in (-1, 1)]       # light line under the jib
        e = J(jl); gl.ball(glow((255, 36, 24)), e[0], 0, e[2]+.8, .42, 8); gl.ball(glow((255, 36, 24)), Tp[0], 0, Tp[2]+.8, .42, 8); hz = hook-zs
        for s in (-.18, .18): g_.tube(DARK, (e[0], s, e[2]-.4), (e[0], s, hz+1.4), .03, 4)
        g_.bevel(YEL, e[0], 0, hz+.4, .7, .4, 1.0, .1); g_.tube(DARK, (e[0], 0, hz+.4), (e[0], 0, hz-.2), .06, 5)
        if load == 'bucket': g_.lathe(P('#c0c4c8', 2), e[0], 0, [(.25, hz-3.4), (.85, hz-2.4), (.85, hz-1.3)], 12); [g_.tube(DARK, (e[0]+.8*cos(a), .8*sin(a), hz-1.3), (e[0], 0, hz-.2), .025, 4) for a in (0, 2.1, 4.2)]
        else:
            for s in (-1, 1): g_.tube(DARK, (e[0], s*2.6, hz-3.3), (e[0], 0, hz-.2), .03, 4)
            for a in range(9): g_.beam(RUST, (e[0]-.3+.3*(a % 3), -5.2, hz-3.5+.12*(a//3)), (e[0]-.3+.3*(a % 3), 5.2+.15*(a % 2), hz-3.5+.12*(a//3)), .13, .10)
def hoist(m, g, gl):
    """mast with two cages, a landing with gates on every floor"""
    t = HA_; R = se(t)+STEP+2.6; zt = fz(48)+3.
    with m.at(R*cos(t), R*sin(t), 0, t):
        zg = -.6; lattice(g, (0, 0, zg), (0, 0, zt), .75, .75, 1.5, [plain(1, (212, 90, 30))], .09, .05, faces=3); g.prism(CONC, sbox(-1.9, -4.4, 1.6, 4.4), zg-.4, .25)
        for y0, zc in ((-2.35, .35), (2.35, fz(31)+.15)):
            g.box(plain(1, (206, 98, 30)), 0, y0, zc, 1.5, 3.5, .16); g.box(plain(1, (206, 98, 30)), 0, y0, zc+2.6, 1.6, 3.6, .14)
            for a in (-.72, .72):
                for b in (-1.7, 0, 1.7): g.box(plain(1, (206, 98, 30)), a, y0+b, zc+.16, .09, .09, 2.44, faces='nsew')
                g.quad(plain(0, (104, 108, 110)), (a, y0-1.7, zc+.2), (a, y0+1.7, zc+.2), (a, y0+1.7, zc+1.5), (a, y0-1.7, zc+1.5))
            for b in (-1.74, 1.74): g.quad(plain(0, (104, 108, 110)), (-.72, y0+b, zc+.2), (.72, y0+b, zc+.2), (.72, y0+b, zc+2.6), (-.72, y0+b, zc+2.6))
            gl.quad(LED, (-.3, y0+.6, zc+2.58), (.3, y0+.6, zc+2.58), (.3, y0-.6, zc+2.58), (-.3, y0-.6, zc+2.58))
        for i in range(3, 49):
            z = fz(i); Q = plan(i-1); j = [j for j in range(N) if col(i-1, j) == 31]; e = hypot(*Q[j[0]])-R if j else -2.; g.box(GALV, (e-.9)/2, 0, z-.16, -.9-e, 6.6, .14, faces='nsewtb')
            for y in (-2.35, 2.35):
                for b in (-.9, .9): g.box(YEL, -.98, y+b, z, .08, .08, 2.2, faces='nsew')
                g.box(YEL, -.98, y, z+2.1, .08, 1.9, .10); g.quad(YEL.k(.8), (-.96, y-.88, z+.1), (-.96, y+.88, z+.1), (-.96, y+.88, z+1.3), (-.96, y-.88, z+1.3))
            for y in (-3.28, 0, 3.28): g.quad(ORANGE, (e, y, z+.05), (-.98, y, z+.05), (-.98, y, z+1.1), (e, y, z+1.1))
            if i % 3 == 0: g.beam(GALV, (-.3, -.3, z-.3), (e, -.9, z-.2), .09, .09, caps=False); g.beam(GALV, (-.3, .3, z-.3), (e, .9, z-.2), .09, .09, caps=False)
        m.cprism(sbox(-1.9, -4.4, 1.6, 4.4), zg-.4, 3.2)

# ------------------------------------------------------------------ podium
def flare(t):
    w = 1-((t+rad(40.)) % (2*pi))/(2*pi); return 1.2+12*w**1.8
def podium(m, g, gl):
    """three high storeys: concrete frame, a glass lobby towards the west, steel ribs of the funnel that will become the entrance"""
    n = 96; t0 = -rad(40.); Q = [(R*cos(t), R*sin(t)) for i in range(n+1) for t in (t0+2*pi*i/n,) for R in (se(t)+(flare(t) if i < n else 1.2),)]; X = Q[:-1]+[Q[-1]]; pol = Polygon(X).buffer(0); r = random.Random(2)
    g.prism(CONC.k(.8), pol.buffer(.6), -1.6, .12, bottom=False); m.cprism(Polygon(X[::4]).buffer(.3), -1.6, F0, caps=True)
    for z in (6.0, 11.4, F0):
        g.strip(CONC, ring(pol), z-.42, z, True, True); d = pol.buffer(-3.6); e = ring(pol); g.flat(CONC.k(.24), pol, z-.42, False); g.flat(CONC.k(.55 if z < F0 else .85), pol, z)
        for q in range(0, len(e)):                          # edge protection
            a, b = e[q], e[(q+1) % len(e)]
            if hypot(b[0]-a[0], b[1]-a[1]) > .3 and not lobby(a): g.quad(ORANGE.k(r.uniform(.75, 1.05)), (*lerp((0, 0), a, .992), z+.1), (*lerp((0, 0), b, .992), z+.1), (*lerp((0, 0), b, .992), z+1.05), (*lerp((0, 0), a, .992), z+1.05)); g.beam(YEL, (*lerp((0, 0), a, .992), z+1.1), (*lerp((0, 0), b, .992), z+1.1), .05, .10, caps=False)
    for i in range(0, n, 4):
        t = t0+2*pi*(i+.5)/n; R = se(t)+flare(t)
        for q in (R-1.3, R-9.): z = [0., 6.-.42]; g.cyl(CONC.k(.86), q*cos(t), q*sin(t), 0, .62, F0-.42, 10, top=False)
    U, V = CORE; g.sweep(CONC.k(.45), [(-U, -V), (U, -V), (U, V), (-U, V)], [(0, 0), (0, F0-.4)], True, smooth=False)
    # lobby: tall glass between white mullions
    W = [p for p in X if lobby(p)]
    for a, b in zip(W[:-1], W[1:]):
        if hypot(b[0]-a[0], b[1]-a[1]) > 3: continue
        a, b = lerp((0, 0), a, 1.006), lerp((0, 0), b, 1.006); g.quad(plain(3, (70*r.uniform(.9, 1.1), 98, 116)), (*a, .15), (*b, .15), (*b, F0-.5), (*a, F0-.5)); g.beam(BAND, (*a, .1), (*a, F0), .12, .42)
        for z in (3.2, 6., 8.8, 11.4, 14.2): g.beam(BAND, (*a, z), (*b, z), .10, .12, caps=False)
    for z in (F0,): g.sweep(BAND, W, [(.0, z-.6), (.35, z-.6), (.35, z+.15), (-.3, z+.15)])
    # ribs of the funnel, some already covered
    K = 21; RB = []
    for k in range(K):
        t = -rad(34.)+rad(128.)*k/(K-1); R0 = se(t)+1.6; R1 = se(t)+flare(t)+2.2+5.*(1-k/(K-1)); a = [(R0+(R1-R0)*(1-cos(s*pi/2))**1.15, fz(7)+1.-(fz(7)-3.2)*sin(s*pi/2)**1.0) for s in [q/9 for q in range(10)]]; a[-1] = (a[-1][0], 4.4); RB.append([(q*cos(t), q*sin(t), z) for q, z in a]); g.pipe(P('#e6e4dc'), RB[-1], .20, 7); e = RB[-1][-1]; g.beam(CONC, (e[0], e[1], -1.2), (e[0], e[1], 4.5), .7, .5)
    for q in range(1, 10): g.pipe(P('#d8d6ce'), [b[q] for b in RB], .11, 6)
    for k in range(K-1):
        for q in range(9):
            if k > 12 and q < 7+(k % 2) or q < 2: a, b, c, d = RB[k][q], RB[k+1][q], RB[k+1][q+1], RB[k][q+1]; f = r.uniform(.9, 1.1); g.quad(plain(3, (84*f, 112*f, 130*f)), *[(p[0]*1.004, p[1]*1.004, p[2]+.22) for p in (d, c, b, a)])
    # ring wall of the future car ramp with its cross beams (north-east)
    ts = [-rad(30.)+rad(118.)*q/40 for q in range(41)]; O = lambda t, e: ((se(t)+flare(t)+e)*cos(t), (se(t)+flare(t)+e)*sin(t))
    for e in (8.6, 14.8): g.prism(CONC, LineString([O(t, e) for t in ts]).buffer(.28, cap_style='flat'), -1.8, 1.0, bottom=False); m.cprism(LineString([O(t, e) for t in ts[::3]]).buffer(.3, cap_style='flat'), -1.8, 1.0)
    for t in ts[1::3]: g.beam(CONC, (*O(t, 8.8), .72), (*O(t-.10, 14.6), .72), .42, .5, caps=False)
    for z in (3.0, 8.4, 13.8):
        for e in range(12): t = 2*pi*e/12; R = se(t)+flare(t)-4.; gl.box(glow((255, 224, 170)), R*cos(t), R*sin(t), z+1.9, 1.1, .12, .08, t+pi/2, 'nsewb')
def lobby(p): t = math.degrees(math.atan2(p[1], p[0])) % 360; return 128 < t < 262

# ------------------------------------------------------------------ yard
HL = [(658.7, 350.6), (602.7, 369.4), (582.8, 377.), (564.7, 383.2), (559.1, 376.9), (556., 370.9), (547.4, 348.4)]                      # street side of the site, outside on the right
def hoarding(m, g, gl):
    """printed fence along the street with a lorry gate, a wicket, lamps"""
    r = random.Random(31); path = []
    q = LineString(HL).offset_curve(-.45, join_style='mitre'); path = list(q.coords)
    if hypot(path[0][0]-HL[0][0], path[0][1]-HL[0][1]) > 5: path = path[::-1]
    gate = LineString(path).project(Point(573.6, 380.6)); s = 0.; H = 3.1; LG = LineString(path).length; big = [(gate-24., 1), (gate-52., 2), (LG-17., 3)]; tones = (P('#f0eee8', 0), P('#0f5f6e', 0), P('#f0eee8', 0), P('#f0eee8', 0), P('#e9b43a', 0))
    for a, b in zip(path[:-1], path[1:]):
        L = hypot(b[0]-a[0], b[1]-a[1]); ang = math.atan2(b[1]-a[1], b[0]-a[0]); n = max(1, round(L/2.44))
        for i in range(n):
            u0, u1 = L*i/n, L*(i+1)/n; c = s+(u0+u1)/2
            if abs(c-gate) < 4.6: continue
            p, q = lerp(a, b, u0/L), lerp(a, b, u1/L); z = min(G_(*p), G_(*q)); w = u1-u0; mx, my = lerp(p, q, .5)
            with m.at(mx, my, z, ang):
                g.box(tones[0] if any(abs(c-x) < 6.2 for x, _ in big) else tones[(int(c/2.44)*3) % 5], 0, 0, -.35, w-.015, .07, H+.35, faces='nsewt'); g.box(GALV, 0, 0, H, w, .13, .07); g.box(plain(0, (150, 148, 142)), 0, 0, -.4, w, .42, .62, faces='nsewt'); g.beam(GALV, (-w/2, .06, 0), (-w/2, .06, H), .08, .08, caps=False); m.cprism(sbox(-w/2, -.21, w/2, .21), -.4, H)
                if i % 5 == 2: g.beam(GALV, (0, .05, H), (0, -.75, H+.75), .06, .06); g.box(DARK, 0, -.85, H+.66, .36, .26, .16); gl.quad(glow((255, 240, 214)), (.15, -.96, H+.65), (.15, -.74, H+.65), (-.15, -.74, H+.65), (-.15, -.96, H+.65))
        s += L
    for c, k in big: picture(m, g, path, c, k)
    # ---- lorry gate
    o = LineString(path).interpolate(gate); a, b = LineString(path).interpolate(gate-.5), LineString(path).interpolate(gate+.5); ang = math.atan2(b.y-a.y, b.x-a.x)
    with m.at(o.x, o.y, G_(o.x, o.y), ang):
        for e in (-4.75, 4.75): g.box(P('#22272c'), e, 0, -.4, .34, .34, 5.0);
        for e in (-1, 1):
            g.box(P('#22272c'), e*2.32, 0, .16, 4.5, .10, .12); g.box(P('#22272c'), e*2.32, 0, 2.9, 4.5, .10, .12); [g.box(P('#22272c'), e*2.32+f, 0, .28, .10, .10, 2.62, faces='nsew') for f in (-2.2, 0, 2.2)]; g.box(world(20, (150, 160, 166)), e*2.32, .02, .3, 4.36, .04, 2.6, faces='ns')
        g.beam(P('#22272c'), (-4.75, 0, 4.4), (4.75, 0, 4.4), .24, .34); m.cprism(sbox(-4.9, -.15, 4.9, .15), -.4, 3.2)
        g.box(YEL, 0, -.13, 3.32, 8.6, .06, .84); m.sign('site', 0, -.165, 3.74, -pi/2, 8.3, .72, (232, 178, 30), (20, 20, 22), text_he='סכנה! כאן בונים · אין כניסה לזרים', text_en='Danger! Building site - no entry')
        for e in (-6.2, 6.2): g.box(RED, e, -1.1, 0, 1.9, .44, .36, .1); g.box(WHT, e, -1.1, .36, 1.8, .34, .44, .1); m.cbox(e, -1.1, 0, 1.9, .44, .8, .1)
        # wicket with turnstile and the guard's box behind the fence
        g.bevel(WHT, 7.4, 3.0, 0, 2.3, 2.3, 2.7, .05); g.box(plain(3, (60, 78, 88)), 7.4, 3.0, 1.0, 2.32, 2.32, 1.1, faces='nsew'); m.cbox(7.4, 3., 0, 2.3, 2.3, 2.7); g.box(P('#c9ced0'), 7.4, 3., 2.7, 2.7, 2.7, .12); m.spot('guard', 5.4, -1.0, 0., -pi/2, name='site')
def picture(m, g, path, s, k):
    """printed picture on the hoarding: own design, flat shapes"""
    L = LineString(path); p, a, b = L.interpolate(s), L.interpolate(s-.5), L.interpolate(s+.5); ang = math.atan2(b.y-a.y, b.x-a.x); W, H = 11.8, 2.75
    with m.at(p.x, p.y, G_(p.x, p.y), ang):
        q = lambda c, pts, d: g.poly(P(c, 0), [(x, -.05-.02*d, z) for x, z in pts], (0, -1, 0)); R = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        sky = ('#17324a', '#24506a', '#3f7f8c', '#8fbfae', '#f0cf8a') if k != 2 else ('#f6efe0', '#f3e4c4', '#f1d6a2', '#eebf7a', '#ea9f58')
        for i, c in enumerate(sky): q(c, R(-W/2, W/2, .28+H*(1-(i+1)/5)*1., .28+H*(1-i/5)), 1)
        r = random.Random(k); x = -W/2
        while x < W/2-.3: w = r.uniform(.35, .8); q('#0f2434' if k != 2 else '#5a4a52', R(x, min(W/2, x+w), .28, .28+r.uniform(.4, 1.15)), 2); x += w+.04
        X = W/2-1.9; n = 14                                   # the finished tower: bands that wind upwards
        for i in range(n): f = .62-.012*i; o = .13*sin(i*.55); q('#e8eef0' if i % 2 else '#7fb2c6', R(X-f+o, X+f+o, .32+i*.18, .32+(i+1)*.18-.02), 3)
        m.sign('site', -1.6, -.13, 1.9, -pi/2, 7.4, .95, (23, 50, 74) if k != 2 else (246, 239, 224), (255, 255, 255) if k != 2 else (60, 40, 50), text_he=('', 'מגדל הספירלה', 'עולים קומה אחרי קומה', 'סליחה על האבק · בונים לכם עיר')[k], text_en=('', 'Spiral Tower', '50 of 88 floors', 'Sorry about the dust')[k])
def cabins(m, g, gl, x, y, ang, n, seed, cols=('#e8e6df', '#3a6ea5', '#e8e6df', '#d9a62a')):
    """site offices: containers on two levels with a gallery and stairs"""
    r = random.Random(seed); L = 6.06; z = G_(x, y)
    with m.at(x, y, z, ang):
        for l in (0, 1):
            for i in range(n):
                u = (i-(n-1)/2)*(L+.08); c = P(cols[(i+l*2+seed) % len(cols)]); e = .15+l*2.72; g.box(c, u, 0, e, L, 2.44, 2.62); [g.box(c.k(.7), u+f*(L/2-.06), 0, e, .13, 2.50, 2.66, faces='nsew') for f in (-1, 1)]
                for f, w in ((-1.7, 1.2), (1.0, 1.2)): g.box(plain(3, (70, 88, 98)), u+f, -1.235, e+1.0, w, .03, 1.0, faces='s'); g.box(WHT, u+f, -1.25, e+.93, w+.14, .05, .07); g.box(plain(3, (70, 88, 98)), u+f, 1.235, e+1.0, w, .03, 1.0, faces='n')
                g.box(c.k(.55), u-.35, -1.235, e+.06, .85, .04, 2.05, faces='s'); g.box(P('#c8ccce'), u+2.35, -1.45, e+1.75, .75, .36, .5); gl.quad(glow((255, 236, 200)), (u-.7, -1.6, e+2.5), (u-.7, -1.4, e+2.5), (u, -1.4, e+2.5), (u, -1.6, e+2.5)) if r.random() < .8 else None
        W = n*(L+.08); g.box(GALV, 0, -1.85, 2.78, W, 1.15, .08); g.railing([(-W/2, -2.38), (W/2, -2.38)], 2.86, 'tube', 1.05, metal=YEL, post=2., solid=False); [g.beam(GALV, (W*(q/n-.5)*.98, -2.35, 0), (W*(q/n-.5)*.98, -2.35, 2.8), .08, .08, caps=False) for q in range(n+1)]
        g.stairs(-W/2-3.2, -1.85, 0, 0, 1.0, 14, 2.86/14, .23, GALV, solid=False); m.cbox(0, 0, 0, W, 2.5, 5.6); m.cbox(0, -1.9, 2.7, W, 1.2, 1.2)
def mixer(m, g, x, y, ang):
    """concrete mixer lorry"""
    with m.at(x, y, G_(x, y), ang):
        F = P('#2c3034'); g.box(F, -.6, 0, .75, 8.6, .9, .34)
        for a in (3.1, -1.4, -2.75):
            for s in (-1, 1): drum(g, plain(0, (22, 22, 24)), (a, s*.78, .52), (a, s*1.18, .52), [(0, .0), (0, .52), (1, .52), (1, .30), (.9, .30), (.9, 0)], 14)
        g.bevel(WHT, 3.2, 0, .85, 2.1, 2.4, 2.0, .18); g.box(plain(3, (46, 60, 70)), 4.2, 0, 1.75, .12, 2.1, .85, faces='ensw'); [g.box(plain(3, (46, 60, 70)), 3.5, s*1.2, 1.75, .95, .03, .75) for s in (-1, 1)]; g.box(F, 4.25, 0, .55, .22, 2.4, .42)
        for s in (-1, 1): g.box(glow((255, 240, 210)), 4.37, s*.95, .72, .03, .26, .16, faces='e'); g.box(glow((200, 20, 14)), -4.92, s*.95, .85, .03, .26, .14, faces='w')
        drum(g, P('#e7e4da'), (1.7, 0, 2.05), (-4.0, 0, 2.75), [(0, .0), (0, .55), (.12, 1.0), (.42, 1.22), (.62, 1.2), (.88, .82), (1, .55), (1, .0)], 16, P('#d8452a')); g.box(P('#d8452a'), 1.75, 0, 1.1, .34, 1.5, 1.6); g.box(P('#d8452a'), -3.7, 0, 1.1, .3, 1.6, 1.1); g.beam(GALV, (-4.2, 0, 2.5), (-5.2, 0, 1.0), .5, .12); g.beam(GALV, (-4.0, .6, 3.6), (-4.4, .6, 2.6), .7, .08); m.cbox(-.3, 0, 0, 9.4, 2.5, 3.4)
def digger(m, g, x, y, ang, arm):
    """tracked excavator"""
    with m.at(x, y, G_(x, y), ang):
        for s in (-1, 1): g.prism(P('#26282b', 0), LineString([(-1.45, s*1.05), (1.45, s*1.05)]).buffer(.30), 0, .78, bottom=False)
        with m.at(0, 0, .8, arm):
            Y = P('#e9ae1c'); g.cyl(DARK, 0, 0, 0, .8, .2, 12); g.bevel(Y, -.7, 0, .2, 2.9, 2.3, 1.1, .12); g.bevel(P('#2a2c2f'), .75, .65, .2, 1.5, .95, 1.85, .08); g.box(plain(3, (60, 78, 88)), .78, .65, .95, 1.48, .97, .9, faces='nsew'); g.box(P('#3a3c40'), -1.9, 0, .25, .5, 2.2, .95)
            b = [(1.1, -.35, .7), (3.3, -.35, 3.4), (5.6, -.35, 2.6), (5.9, -.35, .4)]
            for p, q, w in ((b[0], b[1], .42), (b[1], b[2], .38), (b[2], b[3], .30)): g.beam(Y, p, q, .34, w)
            g.tube(CHROME, (1.3, -.35, 1.2), (2.6, -.35, 2.4), .07, 6); g.tube(CHROME, (3.0, -.35, 3.6), (4.6, -.35, 3.3), .07, 6); g.box(P('#3a3c40', 2), 5.7, -.35, -.35, .8, 1.0, .75)
        m.cbox(0, 0, 0, 3.6, 2.8, 3.)
def yard(m, g, gl):
    r = random.Random(77); st = rad(-19.)
    cabins(m, g, gl, 624.5, 357.0, st, 4, 1); cabins(m, g, gl, 562.2, 369.6, rad(69.), 2, 2)
    mixer(m, g, 574.5, 370.5, rad(-104.)); mixer(m, g, 594.5, 364.8, st+pi); digger(m, g, 640., 318., rad(40.), rad(100.))
    def stack(x, y, a, mat, w, d, h, n=1, gap=.18):
        """pile of boards, beams or bars on battens"""
        z = G_(x, y)
        with m.at(x, y, z, a): [g.box(PLY.k(.5), u, 0, 0, .12, d, .12, faces='nsewt') for u in (-w*.35, w*.35)]; [g.box(mat.k(r.uniform(.8, 1.05)), r.uniform(-.06, .06), 0, .12+k*(h/n), w, d*r.uniform(.94, 1), h/n-.02*(n > 1)) for k in range(n)]; m.cbox(0, 0, 0, w, d, h+.12)
    for k in range(5): stack(648.+2.1*k*cos(st+pi/2)*-1, 322.-2.1*k, st, YEL.k(.9), 4.4, 1.3, r.uniform(.6, 1.3), 5)
    for k in range(4): stack(633.5+.6*k, 300.-0.+2.2*k, st, PLY, 2.5, 1.25, r.uniform(.5, 1.5), 8)
    for k in range(6):                                       # bundles of reinforcement steel
        x, y = 651.5+.42*k, 332.+1.05*k
        with m.at(x, y, G_(x, y), st+pi/2*0): [g.beam(RUST.k(r.uniform(.7, 1.2)), (-5.6+r.uniform(-.2, .2), .12*a-.3, .14+.11*b), (5.6+r.uniform(-.2, .2), .12*a-.3, .14+.11*b), .10, .10) for a in range(6) for b in range(3)]; m.cbox(0, 0, 0, 11.6, .9, .5)
    for x, y, c, a in ((641.5, 341.5, '#2f7a4a', st), (647.5, 339.5, '#d8702a', st), (612., 361.8, '#2f7a4a', st)):         # skips
        with m.at(x, y, G_(x, y), a):
            K = P(c); R0, R1 = ring(rect(0, 0, 3.4, 1.7)), ring(rect(0, 0, 4.4, 2.1)); [g.quad(K, (*R0[i], .12), (*R0[(i+1) % 4], .12), (*R1[(i+1) % 4], 1.45), (*R1[i], 1.45)) for i in range(4)]; g.box(plain(0, (112, 100, 86)), 0, 0, .9, 3.9, 1.8, .25, faces='t'); g.sweep(K.k(.8), R1, [(0, 1.38), (.06, 1.38), (.06, 1.5), (-.05, 1.5)], True, smooth=False); m.cbox(0, 0, 0, 4.4, 2.1, 1.5)
    for k in range(3):
        x, y = 640.4+1.25*k*cos(st), 351.9+1.25*k*sin(st)
        with m.at(x, y, G_(x, y), st): g.box(P(('#2a6db0', '#2f8a5a', '#2a6db0')[k]), 0, 0, 0, 1.1, 1.15, 2.2); g.box(WHT, 0, 0, 2.2, 1.14, 1.19, .12); g.box(P('#e6ecee'), 0, -.585, .1, .8, .02, 1.9, faces='s'); m.cbox(0, 0, 0, 1.1, 1.15, 2.3)
    x, y = 655., 343.                                        # cement silo
    with m.at(x, y, G_(x, y), 0): g.lathe(P('#dcdedb'), 0, 0, [(.25, 1.7), (1.35, 3.2), (1.35, 8.6), (.9, 9.1), (0, 9.2)], 16); [g.beam(P('#3a6ea5'), (1.1*cos(a), 1.1*sin(a), -.2), (1.1*cos(a), 1.1*sin(a), 3.6), .16, .16) for a in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4)]; g.tube(GALV, (1.45, 0, .3), (1.45, 0, 8.6), .05, 5); m.cprism(circle(0, 0, 1.4, 8), 0, 9)
    for x, y in ((569.5, 361.), (606., 361.5), (636., 344.), (650., 312.), (628., 301.5)):           # light towers
        with m.at(x, y, G_(x, y), rad(20.)):
            g.box(YEL, 0, 0, .35, 1.5, .9, .9); g.beam(GALV, (0, 0, 1.2), (0, 0, 7.6), .14, .14); g.box(GALV, 0, 0, 7.6, 1.8, .08, .08); m.cbox(0, 0, 0, 1.5, .9, 2.)
            for u in (-.66, -.22, .22, .66): g.box(DARK, u, 0, 7.72, .36, .22, .30); gl.quad(glow((255, 244, 222)), (u-.15, -.115, 7.75), (u+.15, -.115, 7.75), (u+.15, -.115, 7.99), (u-.15, -.115, 7.99))
    for x, y, a in ((571., 366., 0.), (590., 361., 1.2), (631., 330., 2.4), (644., 330., .4), (636., 352.5, 3.6)): m.spot('stand', x, y, G_(x, y), a, role='builder')

# ------------------------------------------------------------------ far version
def far(m, f, gl):
    n = 24
    for i in range(3, NF+1):
        z0, z1 = fz(i), fz(i+1); Q = plan(i, .1, n); X = Q+[Q[0]]; S_ = [glazed(i, col(i, int((j+.5)*N/n))) if j < n else glazed(i, col(i, 0)) for j in range(n+1)]
        for v, a, b in runs(S_): f.sweep(plain(3, (74, 100, 122)) if v else plain(0, (52, 50, 47)), X[a:b+1], [(0, z0+.1), (0, z1-.5)]); f.sweep(BAND if v else CONC if i < 47 else plain(0, (190, 194, 194)), X[a:b+1], [(.16, z1-.55), (.16, z1+.12)] if v else [(.05, z1-.42 if i < 47 else z0), (.05, z1)])
    f.poly(CONC.k(.8), [(*p, fz(NF+1)) for p in plan(NF, 0., n)[:-1]], (0, 0, 1)); U, V = CORE; zc = fz(NF+1)+5*FH
    f.box(CONC, 0, 0, fz(NF+1), 2*U, 2*V, zc-fz(NF+1)-4); f.box(YEL, 0, 0, zc-4, 2*U+.8, 2*V+.8, 4.5); f.box(BLUE, 0, 0, zc-4.2, 2*U+5.4, 2*V+5.4, 1.9); t0 = -rad(40.); Q = [((se(t)+flare(t))*cos(t), (se(t)+flare(t))*sin(t)) for i in range(20) for t in (t0+2*pi*i/20,)]; f.prism(CONC.k(.55), Polygon(Q).buffer(0), -1, F0, top=CONC)
    for i in (33, 43): q = plan(i-1, 0., n); o = plan(i-1, 3., n); [f.quad(plain(0, (66, 80, 74)), (*q[j], fz(i)-.6), (*o[j], fz(i)+.6), (*o[j+1], fz(i)+.6), (*q[j+1], fz(i)-.6)) for j in range(n)]
    t = HA_; R = se(t)+STEP+2.4; f.box(plain(1, (180, 110, 50)), R*cos(t), R*sin(t), 0, 1.6, 2.0, fz(48)+3, t, 'nsewt')
def crane_far(m, f, gs, gl, x, y, z0, zs, jl, ja, yaw):
    f.box(P('#d89a90'), x, y, z0, 1.7, 1.7, zs-z0, 0, 'nsew')
    with m.at(x, y, zs, yaw):
        g = gs; g.box(RED, -2.8, 0, .8, 11.4, 2.5, .9); g.box(P('#93938d', 0), -7., 0, 1.7, 2.9, 2.3, 2.2); g.beam(RED, (.7, 0, 1.4), (-2.7, 0, 10.6), .9, .3); g.beam(RED, (-6.6, 0, 1.4), (-2.7, 0, 10.6), .8, .2); J = lambda s: (1.8+cos(ja)*s, 0., 1.9+sin(ja)*s); k = 8
        for q in range(k): g.beam(P(('#e2dcd6', '#c8281e')[q % 2]), J(jl*q/k), J(jl*(q+1)/k), .95, .95, caps=q in (0, k-1))
        g.beam(DARK, (-2.7, 0, 10.6), J(jl-3), .12, .12, caps=False); e = J(jl); g.beam(DARK, e, (e[0], 0, e[2]-22), .10, .10, caps=False); gl.box(glow((255, 36, 24)), e[0], 0, e[2]+.6, .8, .8, .8); a, b = J(1), J(jl-1); gl.quad(glow((255, 236, 196)), (a[0], .12, a[2]-.6), (a[0], -.12, a[2]-.6), (b[0], -.12, b[2]-.6), (b[0], .12, b[2]-.6))
def build():
    o = (C[0]+CRB[0]*cos(A0)-CRB[1]*sin(A0), C[1]+CRB[0]*sin(A0)+CRB[1]*cos(A0)); m = Model('spiral', round(o[0], 2), round(o[1], 2), H0, replaces=['spiral'], seed=8)         # the higher crane stands at the origin: its upper part can turn
    a, b, s = m.group('tower', far=FAR), m.group('open', far=FAR), m.group('site', far=260); f = m.group('tower_far', near=FAR); up, upf = m.group('slew', far=FAR, spin=.012), m.group('slew_far', near=FAR, spin=.012)
    with m.at(C[0], C[1], 0, A0):
        floors(m, a, a); edges(m, b); top(m, b, b); hoist(m, b, b); podium(m, a, a); ct = fz(NF+1)+5*FH
        ga = dict(x=CRA[0], y=CRA[1], z0=ct-1, zs=ct+15., jl=46., ja=rad(27.), yaw=rad(200.)); gb = dict(x=CRB[0], y=CRB[1], z0=ct-1, zs=ct+29., jl=52., ja=rad(43.), yaw=rad(70.)); crane(m, b, b, b, hook=ct+17., load='bucket', **ga); crane(m, b, up, up, hook=ct+30., load='bars', **gb)
        far(m, f, f); crane_far(m, f, f, f, **ga); crane_far(m, f, upf, upf, **gb)
        t = rad(150.); R = se(t)+STEP+.6; m.sign('site', R*cos(t), R*sin(t), fz(49), t, 15., 4.6, (244, 242, 236), (15, 95, 110), text_he='הספירלה', text_en='THE SPIRAL', far=900)
    hoarding(m, s, s); yard(m, s, s); m.zone('site', 547, 284, -2., 668, 384, 30., False, 'site'); return m
if __name__ == '__main__':
    t = time.time(); out = [a[5:] for a in sys.argv[1:] if a.startswith('-out=')]; m = build(); m.save(os.path.join(OUT, (out[0] if out else 'spiral')+'.pack.json')); print(round(time.time()-t, 1), 's')
    if not out: register('spiral')
