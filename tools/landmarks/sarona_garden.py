"""The garden round the Sarona houses: paved courts, lily pond, formal beds, terraces with furniture and parasols, sails and tents, pergola, stage, string lights, low walls.
All positions are map coordinates (x east, y north) read from the 2026 aerial photo."""
from furn_sarona import *
import json
HEDGE, SOIL = lin('#ffffff'), lin('#e8dccb'); PAVE = (.80, .85, .97); PAVE2 = (.88, .93, 1.); SAILW = lin('#f4f1e8')
class Garden:
    def __init__(s, M, ox, oy, avoid): s.M, s.ox, s.oy, s.avoid = M, ox, oy, avoid; s.r = random.Random(17); s.paved = []
    def xz(s, x, y): return x-s.ox, -(y-s.oy)
    def g(s, x, y): return s.M.gy(*s.xz(x, y))
    def at(s, x, y, yaw=0., h=0.): X, Z = s.xz(x, y); return s.M.push(X, s.M.gy(X, Z)+h, Z, yaw)
    def poly(s, pts): return Polygon([s.xz(*p) for p in pts])
    def free(s, x, y, r=.7): return all(math.hypot(x-a, y-b) > r+c for a, b, c in s.avoid)
    def pave(s, pts, col=PAVE, l=4, h=.04, cut=None, edge=False):
        p = s.poly(pts) if isinstance(pts, list) else pts; p = p.difference(cut) if cut is not None else p; s.paved.append(p) if h >= .04 and l in (2, 3, 4) else None; s.M.drape('world', p, h, col, l, skirt=.10)
        if edge:
            for q in polys(p): s.kerb(list(q.exterior.coords), .12, .10, model=True)
    def kerb(s, pts, w=.14, h=.12, col=STONE2, model=False, l=PL):
        P = pts if model else [s.xz(*p) for p in pts]
        for a, b in zip(P, P[1:]):
            d = math.dist(a, b)
            if d < .3: continue
            n = max(1, round(d/6)); ux, uz = (b[0]-a[0])/d, (b[1]-a[1])/d; nx, nz = -uz*w/2, ux*w/2
            for i in range(n):
                p = (a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n); q = (a[0]+(b[0]-a[0])*(i+1)/n, a[1]+(b[1]-a[1])*(i+1)/n); yp, yq = s.M.gy(*p)+h, s.M.gy(*q)+h; e = .25+h
                A, B, C, D = (p[0]+nx, p[1]+nz), (q[0]+nx, q[1]+nz), (q[0]-nx, q[1]-nz), (p[0]-nx, p[1]-nz); Q = s.M.quad
                Q('world', (A[0], yp, A[1]), (B[0], yq, B[1]), (C[0], yq, C[1]), (D[0], yp, D[1]), col, l); Q('world', (A[0], yp-e, A[1]), (B[0], yq-e, B[1]), (B[0], yq, B[1]), (A[0], yp, A[1]), sh(col, .94), l); Q('world', (C[0], yq-e, C[1]), (D[0], yp-e, D[1]), (D[0], yp, D[1]), (C[0], yq, C[1]), sh(col, .94), l)
    def wall(s, pts, h=.55, w=.30, col=STONE, piers=4.2, stone=ST):
        """low garden wall with coping and piers, follows the ground"""
        s.kerb(pts, w, h, sh(col, .95), l=stone); s.kerb_top(pts, w+.10, h, col)
        for a, b in zip(pts, pts[1:]):
            d = math.dist(a, b); n = max(1, round(d/piers)); yaw = math.atan2(b[1]-a[1], b[0]-a[0])
            for i in range(n+1):
                x, y = a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n
                with s.at(x, y, yaw): s.M.box('world', -.21, -.3, -.21, .21, h+.22, .21, col, PL, 'xXzZ'); s.M.box('world', -.26, h+.22, -.26, .26, h+.30, .26, sh(col, 1.04), PL)
            m = max(1, round(d/8))
            for i in range(m):
                p, q = [(a[0]+(b[0]-a[0])*t/m, a[1]+(b[1]-a[1])*t/m) for t in (i, i+1)]
                with s.at((p[0]+q[0])/2, (p[1]+q[1])/2, yaw): L = math.dist(p, q)/2; s.M.solid(-L, -.3, -w/2, L, h+.05, w/2)
    def kerb_top(s, pts, w, h, col):
        P = [s.xz(*p) for p in pts]
        for a, b in zip(P, P[1:]):
            d = math.dist(a, b); n = max(1, round(d/6)); ux, uz = (b[0]-a[0])/d, (b[1]-a[1])/d; nx, nz = -uz*w/2, ux*w/2; t = .07
            for i in range(n):
                p = (a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n); q = (a[0]+(b[0]-a[0])*(i+1)/n, a[1]+(b[1]-a[1])*(i+1)/n); yp, yq = s.M.gy(*p)+h, s.M.gy(*q)+h; A, B, C, D = (p[0]+nx, p[1]+nz), (q[0]+nx, q[1]+nz), (q[0]-nx, q[1]-nz), (p[0]-nx, p[1]-nz); Q = s.M.quad
                Q('world', (A[0], yp+t, A[1]), (B[0], yq+t, B[1]), (C[0], yq+t, C[1]), (D[0], yp+t, D[1]), sh(col, 1.05), PL); Q('world', (A[0], yp, A[1]), (B[0], yq, B[1]), (B[0], yq+t, B[1]), (A[0], yp+t, A[1]), col, PL); Q('world', (C[0], yq, C[1]), (D[0], yp, D[1]), (D[0], yp+t, D[1]), (C[0], yq+t, C[1]), col, PL); Q('world', (B[0], yq, B[1]), (A[0], yp, A[1]), (D[0], yp, D[1]), (C[0], yq, C[1]), sh(col, .6), PL)
    def hedge(s, a, b, h=.45, w=.34):
        """clipped hedge between two points"""
        d = math.dist(a, b); yaw = math.atan2(b[1]-a[1], b[0]-a[0]); n = max(1, round(d/4)); r = s.r
        for i in range(n):
            t = (i+.5)/n; x, y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; L = d/n/2+.02
            with s.at(x, y, yaw):
                e = .05; k = h*r.uniform(.94, 1.06); M = s.M; c = sh(HEDGE, r.uniform(.85, 1.)); M.box('world', -L, -.2, -w/2, L, k-e, w/2, c, 21, 'xXzZ'); q = [(-L, k-e, w/2), (L, k-e, w/2), (L, k, w/2-e), (-L, k, w/2-e)]; M.quad('world', *q, c, 21); M.quad('world', *[(-u, v, -t_) for u, v, t_ in q], c, 21); M.quad('world', (-L, k, w/2-e), (L, k, w/2-e), (L, k, -w/2+e), (-L, k, -w/2+e), c, 21)
        with s.at((a[0]+b[0])/2, (a[1]+b[1])/2, yaw): s.M.solid(-d/2, -.2, -w/2, d/2, h, w/2)
    def bed(s, x0, y0, x1, y1, n=26, cols=('#c8506a', '#e6c65a', '#e9e4ea', '#c96a48'), hedge=False, green=True):
        """planted bed: soil, leaves, blossoms"""
        M = s.M; r = s.r; s.pave([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], SOIL, 7, .05); c = [lin(q) for q in cols]
        for i in range(n):
            x, y = r.uniform(x0+.2, x1-.2), r.uniform(y0+.2, y1-.2); X, Z = s.xz(x, y); Y = M.gy(X, Z)+.04; h = r.uniform(.18, .42); w = r.uniform(.14, .24); a = r.uniform(0, 1.5)
            if green:
                for k in (0, 1): u = a+k*1.57; M.poly3('world', [(X-w*math.cos(u), Y, Z-w*math.sin(u)), (X+w*math.cos(u), Y, Z+w*math.sin(u)), (X+w*.8*math.cos(u), Y+h, Z+w*.8*math.sin(u)), (X-w*.8*math.cos(u), Y+h, Z-w*.8*math.sin(u))], lin('#f0ffd8'), 21, (0, 1, 0))
            if r.random() < .75: b = r.choice(c); t = .055; M.poly3('plain', [(X-t, Y+h, Z+t), (X+t, Y+h, Z+t), (X, Y+h+.07, Z)], b, 0, (0, 1, 0)); M.poly3('plain', [(X+t, Y+h, Z+t), (X, Y+h, Z-t*1.4), (X, Y+h+.07, Z)], sh(b, .85), 0, (0, 1, 0)); M.poly3('plain', [(X, Y+h, Z-t*1.4), (X-t, Y+h, Z+t), (X, Y+h+.07, Z)], b, 0, (0, 1, 0))
        if hedge: e = .15; [s.hedge(a, b, .34, .28) for a, b in (((x0+e, y0), (x0+e, y1)), ((x1-e, y0), (x1-e, y1)), ((x0+.3, y0+e), (x1-.3, y0+e)), ((x0+.3, y1-e), (x1-.3, y1-e)))]
    def ringbench(s, x, y, r0=.62, r1=1.12, n=10):
        """round bench about a tree"""
        with s.at(x, y):
            M = s.M; h = .45
            for i in range(n):
                a, b = math.tau*(i+.03)/n, math.tau*(i+.97)/n; p = lambda R, t: (R*math.sin(t), h, R*math.cos(t)); m = lambda q: (q[0], h-.05, q[2]); A, B, C, D = p(r1, a), p(r1, b), p(r0, b), p(r0, a); M.poly3('world', [A, B, C, D], sh(WOOD, 1-.1*(i % 2)), VN); M.quad('world', m(A), m(B), B, A, sh(WOOD, .85), VN); M.quad('world', m(C), m(D), D, C, sh(WOOD, .7), VN)
                if i % 2 == 0: t = (a+b)/2; M.tube('plain', ((r1-.1)*math.sin(t), -.1, (r1-.1)*math.cos(t)), ((r1-.1)*math.sin(t), h-.05, (r1-.1)*math.cos(t)), .022, IRON, 1, 4); M.tube('plain', ((r0+.08)*math.sin(t), -.1, (r0+.08)*math.cos(t)), ((r0+.08)*math.sin(t), h-.05, (r0+.08)*math.cos(t)), .022, IRON, 1, 4)
            M.lathe('world', 0, -.03, 0, [(r0-.1, .0), (0, .05)], 10, SOIL, 7); [M.spot('seat', .9*math.sin(t), 0, .9*math.cos(t), t) for t in (.4, 1.6, 2.9, 4.2, 5.4)]; [M.solid(-.75, 0, -.75, .75, h, .75)]
    def pond(s, x0, y0, x1, y1):
        """rectangular lily pond with a wide stone edge"""
        M = s.M; hi = max(s.g(x, y) for x in (x0, x1) for y in (y0, y1))+.42; w = .55; X0, Z1 = s.xz(x0, y0); X1, Z0 = s.xz(x1, y1); lo = hi-1.6; c = lin('#f1e8d4'); r = s.r
        M.push(0, 0, 0); ring = sbox(X0, Z0, X1, Z1).difference(sbox(X0+w, Z0+w, X1-w, Z1-w)); M.flat('world', ring, hi, c, LS); M.box('world', X0+.05, lo, Z0+.05, X1-.05, hi-.09, Z1-.05, sh(STONE, .95), ST, 'xXzZ'); M.box('world', X0, hi-.09, Z0, X1, hi, Z1, c, PL, 'xXzZ')
        for a, b in (((X0+w, Z0+w), (X0+w, Z1-w)), ((X0+w, Z1-w), (X1-w, Z1-w)), ((X1-w, Z1-w), (X1-w, Z0+w)), ((X1-w, Z0+w), (X0+w, Z0+w))): M.quad('world', (b[0], hi-.6, b[1]), (a[0], hi-.6, a[1]), (a[0], hi, a[1]), (b[0], hi, b[1]), sh(c, .8), PL)
        yw = hi-.17; M.quad('plain', (X0+w, yw, Z1-w), (X1-w, yw, Z1-w), (X1-w, yw, Z0+w), (X0+w, yw, Z0+w), lin('#22443d'), 4); cx, cz = (X0+X1)/2, (Z0+Z1)/2; n = 0; P = []
        while n < 105:                                                              # leaves crowd in the middle, as in the photo
            x, z = r.gauss(cx, (X1-X0)*.19), r.gauss(cz, (Z1-Z0)*.17); q = r.uniform(.13, .30)
            if not (X0+w+q < x < X1-w-q and Z0+w+q < z < Z1-w-q) or any(math.hypot(x-a, z-b) < (q+c_)*.86 for a, b, c_ in P): n += .2; continue
            P.append((x, z, q)); n += 1; a0 = r.uniform(0, 6.28); g = mix(lin('#4f7a3c'), lin('#8aa04c'), r.random()); y = yw+.012+.004*(len(P) % 4); M.poly3('plain', [(x+q*math.sin(a0+t), y, z+q*math.cos(a0+t)) for t in (.18, 1.1, 2.05, 3.0, 3.95, 4.9, 5.95)]+[(x, y, z)], sh(g, r.uniform(.8, 1.1)), 1, (0, 1, 0), [(7, i, i+1) for i in range(6)])
            if n % 7 < 1.0 and q > .17:
                f = r.choice([lin('#f3d6df'), lin('#f7f3ea'), lin('#e79ab4')]); [M.poly3('plain', [(x+.03*math.sin(t-.6), y+.02, z+.03*math.cos(t-.6)), (x+.03*math.sin(t+.6), y+.02, z+.03*math.cos(t+.6)), (x+R*math.sin(t), y+H, z+R*math.cos(t))], sh(f, .85+.15*(j % 2)), 0) for j in range(6) for t in (j*1.047,) for R, H in ((.11, .09),)]; M.lathe('plain', x, y+.02, z, [(.03, 0), (.0, .07)], 5, lin('#e8c04a'), 0)
        for k in range(16):                                                              # reeds in two corners
            a = r.choice([(X0+w+.5, Z0+w+.5), (X1-w-.6, Z1-w-.5)]); x, z = a[0]+r.gauss(0, .25), a[1]+r.gauss(0, .22); h = r.uniform(.7, 1.25); t = r.uniform(0, 6.28); dx, dz = .16*math.sin(t), .16*math.cos(t); M.poly3('plain', [(x-.018, yw, z), (x+.018, yw, z), (x+dx, yw+h, z+dz)], sh(LEAF, r.uniform(.7, 1.1)), 0)
        for a, b, c_, d in ((X0, Z0, X1, Z0+w), (X0, Z1-w, X1, Z1), (X0, Z0, X0+w, Z1), (X1-w, Z0, X1, Z1)): M.solid(a, lo, b, c_, hi, d)
        M.solid(X0+w, lo, Z0+w, X1-w, yw-.45, Z1-w); [M.spot('seat', x, hi-.45, z, y) for x, z, y in ((X0+4, Z1-.1, 0), (X0+9.5, Z1-.1, 0), (X0+6, Z0+.1, math.pi), (X1-.1, cz, math.pi/2))]; M.pop()
    def tableset(s, x, y, yaw=0., kind='round', n=2, chairs='bistro', col=None, sun=None, seed=0, **k):
        M = s.M
        if not s.free(x, y, .55): return
        with s.at(x, y, yaw, .04):
            table(M, 0, 0, 0, kind, w=k.get('w', .7), d=k.get('d', .7), top=k.get('top'), set_=False, seed=seed)
            if seed % 3 == 0: M.lathe('plain', .12, .745, -.05, [(.035, 0), (.03, .10), (.036, .12)], 6, [TERRA, STEEL][seed % 2], 1); M.lathe('plain', -.14, .747, .10, [(.075, 0), (.095, .012)], 7, LWHITE, 1)
            R = k.get('w', .7)/2+.30
            for i in range(n): a = math.tau*i/n+math.pi/2; chair(M, R*math.sin(a), R*math.cos(a), a+math.pi+s.r.uniform(-.18, .18), chairs, col)
            if sun: parasol(M, 0, 0, 0, sun[0], 2.45, sun[1], square=len(sun) > 2)
    def longtable(s, x, y, yaw=0., L=1.9, col=WOOD):
        """beer garden table with two benches"""
        if not s.free(x, y, .9): return
        M = s.M
        with s.at(x, y, yaw, .04):
            M.box('world', -L/2, .72, -.38, L/2, .77, .38, col, VN); [(M.box('world', -L/2, .42, sg*.68-.14, L/2, .46, sg*.68+.14, col, VN), M.solid(-L/2, 0, sg*.68-.14, L/2, .46, sg*.68+.14)) for sg in (-1, 1)]
            for X in (-L/2+.25, L/2-.25):
                for sg in (-1, 1): M.tube('plain', (X, 0, sg*.30), (X, .72, -sg*.22), .022, IRON, 1, 4); M.box('plain', X-.025, 0, sg*.68-.10, X+.025, .42, sg*.68+.10, IRON, 1, 'xXzZ')
            M.solid(-L/2, .3, -.38, L/2, .77, .38); [M.spot('seat', u, 0, sg*.68, math.pi if sg > 0 else 0) for u in (-.45, .45) for sg in (-1, 1)]
    def membrane(s, ring, peak=None, col=SAILW, n=4, rows=4, bow=.10, sag=.5, stripes=None, anchor=True, mast=True):
        """stretched cloth between corner points (x, y, height above ground); peak = (x, y, h) of a mast"""
        M = s.M; C = [(*s.xz(x, y), s.g(x, y)+h) for x, y, h in ring]; cx, cz = (sum(c[0] for c in C)/len(C), sum(c[1] for c in C)/len(C)); m = len(C); E = []
        if peak: px, pz = s.xz(*peak[:2]); py = s.g(*peak[:2])+peak[2]
        else: px, pz, py = cx, cz, sum(c[2] for c in C)/m-sag
        for i in range(m):
            a, b = C[i], C[(i+1) % m]
            for j in range(n): t = j/n; k = bow*4*t*(1-t); x, z = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; E.append((x+(cx-x)*k, z+(cz-z)*k, a[2]+(b[2]-a[2])*t-(.25*4*t*(1-t) if peak else 0)))
        N = len(E); P = []; Q = []; cc = []
        for q in range(rows+1):
            f = q/rows
            for i, (x, z, y) in enumerate(E): f0 = .035+.965*f; h = f0**.52 if peak else f0**1.6; P.append((px+(x-px)*f0, py+(y-py)*h, pz+(z-pz)*f0)); cc.append(stripes if stripes and (i//n) % 2 and 0 < i % n else col)
        for q in range(rows):
            for i in range(N): a, b, c, d = q*N+i, q*N+(i+1) % N, (q+1)*N+i, (q+1)*N+(i+1) % N; Q += [(a, c, d), (a, d, b)]
        M.mesh('world', P, Q, cc, 23)
        if peak and mast: M.tube('plain', (px, s.g(*peak[:2]), pz), (px, py+.25, pz), .085, lin('#d9dcdc'), 1, 8); M.lathe('plain', px, py-.02, pz, [(.34, -.1), (.12, .12), (.0, .3)], 10, lin('#d9dcdc'), 1, cap=False); M.solid(px-.1, s.g(*peak[:2]), pz-.1, px+.1, py, pz+.1)
        if anchor:
            for (x, z, y), (mx, my, h) in zip(C, ring): d = math.hypot(x-cx, z-cz); ux, uz = (x-cx)/d, (z-cz)/d; g = M.gy(x, z); M.tube('plain', (x+ux*.25, g, z+uz*.25), (x+ux*.06, y+.12, z+uz*.06), .055, lin('#d9dcdc'), 1, 6); M.tube('plain', (x+ux*.05, y+.08, z+uz*.05), (x+ux*1.5, g, z+uz*1.5), .010, IRON, 1, 3); M.solid(x+ux*.2-.08, g, z+uz*.2-.08, x+ux*.2+.08, g+2.4, z+uz*.2+.08)
    def lights(s, pts, h=4.1, sag=.45, poles=True, gap=1.1):
        """bulbs on wires between timber poles"""
        M = s.M; Q = []
        for x, y in pts:
            X, Z = s.xz(x, y); Y = M.gy(X, Z); Q.append((X, Y+h, Z))
            if poles: M.tube('world', (X, Y-.1, Z), (X, Y+h+.12, Z), .055, WOOD2, VN, 6); M.solid(X-.07, Y, Z-.07, X+.07, Y+2.5, Z+.07)
        for a, b in zip(Q, Q[1:]): string(M, a, b, sag, n=max(4, round(math.dist(a, b)/gap)))
    def stage(s, x, y, yaw, w=6.4, d=4.2, h=.5):
        """small open-air stage with a timber frame, cloth back and two loudspeakers"""
        M = s.M
        with s.at(x, y, yaw):
            M.box('world', -w/2, -.4, -d/2, w/2, h-.04, d/2, WOOD2, VN, 'xXzZ'); M.box('world', -w/2-.06, h-.04, -d/2-.06, w/2+.06, h, d/2+.06, (1, 1, 1), DK, 'xXYzZ'); H = h+3.3; M.cflat(sbox(-w/2, -d/2, w/2, d/2), h); M.solid(-w/2, -.4, -d/2, w/2, h-.02, d/2)
            for sx in (-1, 1):
                for z in (-d/2+.1, d/2-.1): X = sx*(w/2-.1); M.box('world', X-.07, h, z-.07, X+.07, H, z+.07, WOOD2, VN, 'xXzZ'); M.solid(X-.07, h, z-.07, X+.07, H, z+.07)
                M.box('world', sx*(w/2-.1)-.06, H-.16, -d/2, sx*(w/2-.1)+.06, H, d/2, WOOD2, VN); M.bbox('plain', sx*(w/2-.65)-.28, h, d/2-.85, sx*(w/2-.65)+.28, h+.95, d/2-.35, BLACK, 0, .03); M.lathe('plain', 0, 0, 0, [(0, 0)], 3, BLACK, 0) if False else None
                with M.push(sx*(w/2-.65), h+.32, d/2-.35, 0): M.wallpoly('plain', Point(0, 0).buffer(.18, 4), lin('#4a4e50'), 1, .012); M.wallpoly('plain', Point(0, .38).buffer(.10, 3), lin('#4a4e50'), 1, .012)
            for z in (-d/2+.1, 0, d/2-.1): M.box('world', -w/2-.15, H, z-.06, w/2+.15, H+.16, z+.06, WOOD2, VN)
            pts = []; n = 12; [pts.extend([(-w/2+.2+(w-.4)*i/n, h+.05, -d/2+.16+.05*(i % 2)), (-w/2+.2+(w-.4)*i/n, H-.05, -d/2+.14+.03*(i % 2))]) for i in range(n+1)]; M.mesh('world', pts, [t for i in range(n) for t in ((2*i, 2*i+2, 2*i+3), (2*i, 2*i+3, 2*i+1))], lin('#8a4a46'), 23)
            M.box('world', w/2, -.4, -.7, w/2+.9, h/2, .7, WOOD2, VN, 'XYzZ'); M.solid(w/2, -.4, -.7, w/2+.45, h/2+.1, .7); [string(M, (-w/2+.1, H-.1, z), (w/2-.1, H-.1, z), .28, 7) for z in (d/2-.1, 0)]; M.spot('stage', 0, h, 0, 0); M.lathe('plain', .7, h, .9, [(.16, 0), (.15, .02), (.012, .03), (.010, 1.45)], 8, BLACK, 1, cap=False); M.lathe('plain', .7, h+1.45, .9, [(.02, 0), (.035, .08), (.0, .13)], 6, IRON, 2); chair(M, -.6, .4, .3, 'wood', y=h, spot=False)
    def pergola(s, x0, y0, x1, y1, h=2.7, vines=True):
        M = s.M; cx, cy = (x0+x1)/2, (y0+y1)/2; a, b = abs(x1-x0)/2, abs(y1-y0)/2; r = s.r
        with s.at(cx, cy):
            n = max(2, round(2*a/2.6)+1)
            for i in range(n):
                X = -a+2*a*i/(n-1)
                for sz in (-1, 1): g = M.gy(*[M.pt((X, 0, sz*b))[k] for k in (0, 2)])-M.st[-1][3]; M.box('world', X-.20, g-.2, sz*b-.20, X+.20, .75, sz*b+.20, STONE, ST, 'xXYzZ'); M.box('world', X-.07, .75, sz*b-.07, X+.07, h, sz*b+.07, WOOD2, VN, 'xXzZ'); M.solid(X-.2, g, sz*b-.2, X+.2, h, sz*b+.2)
            for sz in (-1, 1): M.box('world', -a-.4, h, sz*b-.06, a+.4, h+.18, sz*b+.06, WOOD2, VN)
            m = round(2*a/.55)
            for i in range(m+1): X = -a+2*a*i/m; M.box('world', X-.035, h+.18, -b-.45, X+.035, h+.30, b+.45, WOOD, VN)
            if vines:
                for k in range(26): X, Z = r.uniform(-a, a), r.uniform(-b, b); w = r.uniform(.5, .95); t = r.uniform(0, 3); M.poly3('world', [(X+w*math.sin(t+q), h+.33+.08*math.sin(5*q+k), Z+w*math.cos(t+q)) for q in (0, 1.05, 2.1, 3.14, 4.2, 5.2)], sh(HEDGE, r.uniform(.75, 1.)), 21, (0, 1, 0))
                for k in range(14): X, sz = r.uniform(-a, a), r.choice((-1, 1)); w = r.uniform(.2, .4); L = r.uniform(.25, .7); Z = sz*(b+.1+r.uniform(-.1, .2)); M.poly3('world', [(X-w, h+.2-L*.6, Z), (X+w*.2, h+.2-L, Z), (X+w, h+.2-L*.4, Z), (X+w*.8, h+.32, Z), (X-w*.8, h+.32, Z)], sh(HEDGE, .9), 21, (0, .5, sz))
            [bench(M, X, 0, 0, 1.8) for X in (-a/2, a/2)]
    def kiosk(s, x, y, yaw=.78):
        """little wooden garden kiosk"""
        M = s.M
        with s.at(x, y, yaw):
            a = 1.45; M.box('world', -a, -.3, -a, a, .10, a, STONE2, PL, 'xXYzZ'); M.box('world', -a+.1, .1, -a+.1, a-.1, 1.05, a-.1, WOOD2, VN, 'xXzZ'); M.box('world', -a, 1.05, -a, a, 1.12, a, WOOD, VN)
            for sx in (-1, 1):
                for sz in (-1, 1): M.box('world', sx*(a-.12)-.07, 1.12, sz*(a-.12)-.07, sx*(a-.12)+.07, 2.45, sz*(a-.12)+.07, WOOD2, VN, 'xXzZ')
            M.box('world', -a+.1, 1.12, -a+.12, a-.1, 2.45, -a+.16, WOOD2, VN, 'zZ'); e = a+.45
            for k in range(4):
                with M.push(yaw=k*math.pi/2): sh_tiles(M, [(-e, 2.42, e), (e, 2.42, e), (.0, 3.55, 0)]); M.quad('world', (-e, 2.30, e), (e, 2.30, e), (e, 2.42, e), (-e, 2.42, e), WOOD2, VN)
            M.quad('world', (-e, 2.30, -e), (e, 2.30, -e), (e, 2.30, e), (-e, 2.30, e), WOOD2, DK); M.lathe('plain', 0, 3.5, 0, [(.08, 0), (.10, .10), (0, .28)], 8, TERRA, 0); goods(M, -1.1, 1.1, 1.12, .9, .4, s.r, ('jar', 'bottle', 'box'), half=False); lamp(M, 0, 0, 2.3, .55, 'bulb'); M.solid(-a, 0, -a, a, 2.4, a); M.spot('keeper', 0, .1, -.3, 0, shop='kiosk'); M.spot('customer', 0, 0, a+.8, math.pi, shop='kiosk'); p = M.pt((0, 0, 0)); M.meta.setdefault('shops', []).append(dict(id='kiosk', he='קיוסק הגן', en='Garden Kiosk', kind='kiosk', level=0, keeper=[round(p[0], 2), round(p[1]+.1, 2), round(p[2], 2), round(yaw, 3)], door=[round(v, 2) for v in M.pt((0, 0, a+.8))], box=[round(v, 2) for v in (p[0]-2, p[1], p[2]-2, p[0]+2, p[1]+3, p[2]+2)])); q = M.pt((0, 2.62, e+.02)); M.meta.setdefault('signs', []).append(dict(shop='kiosk', x=round(q[0], 3), y=round(q[1]-.26, 3), z=round(q[2], 3), yaw=round(yaw, 4), w=1.6, h=.24, bg='#5a3a26', fg='#f3e6c8'))
def sh_tiles(M, P): tiles(M, P, tier=1)
def garden(M, ox, oy, foot, trees):
    """foot: union of the house footprints in map coordinates, trees: [(x, y, radius)]"""
    G = Garden(M, ox, oy, trees); r = G.r; cut = shapely.transform(foot, lambda a: np.stack([a[:, 0]-ox, -(a[:, 1]-oy)], 1)).buffer(.05, join_style=2); P = lambda *p: list(p); near = lambda x, y, n=1: sorted(trees, key=lambda t: math.hypot(t[0]-x, t[1]-y))[:n]
    # ---- paved courts
    M.group('garden_ground', far=300., cast=False)
    G.pave(P((150.3, 14.8), (150.3, -19.6), (106, -19.6), (106, -26), (94, -26), (94, -9), (117.5, 12.5), (121.6, 17.2), (119.2, 24), (119.2, 42.2), (124.2, 42.2), (124.2, 14.8)), PAVE, 4, cut=cut.union(G.poly([(125.45, 3.25), (139.75, 3.25), (139.75, 12.15), (125.45, 12.15)])))
    G.pave(P((97.2, 13.8), (104, 13.8), (112, 17.5), (113.6, 17.5), (113.6, 23.2), (119.2, 24), (119.2, 28.4), (119.2, 42.2), (104.6, 42.2), (104.6, 33.8), (99.6, 33.8), (99.6, 26), (97.2, 26)), PAVE2, 3, cut=cut)
    G.pave(P((124.2, 14.8), (147.5, 14.8), (147.5, 27), (157, 27), (157, 41.6), (135.0, 41.6), (135, 40.6), (124.2, 40.6)), PAVE, 4, cut=cut.union(unary_union([G.poly([(x, y), (x+3.4, y), (x+3.4, y+4.0), (x, y+4.0)]) for x in (126.0, 130.0) for y in (20.4, 25.4, 30.6, 35.6)])))
    G.pave(P((143.6, -67), (158.4, -67), (158.4, -55.6), (143.6, -55.6)), PAVE2, 2, cut=cut); G.pave(P((61, -33.4), (69.8, -33.4), (69.8, -17.2), (61, -17.2)), PAVE, 4, cut=cut); G.pave(P((1.2, 12), (19.5, 12), (19.5, 23), (1.2, 23)), PAVE, 4, cut=cut); G.pave(P((-51.5, 27.2), (-33.5, 27.2), (-33.5, 35.6), (-51.5, 35.6)), PAVE2, 2, cut=cut); G.pave(P((-34.5, 16.2), (-23.6, 16.2), (-23.6, 35.8), (-30.6, 35.8), (-33.4, 27.2), (-34.5, 25)), PAVE, 4, cut=cut)
    G.pave(P((198.6, 19), (207.6, 19), (207.6, 39), (198.6, 39)), PAVE2, 3, cut=cut); G.pave(P((180.4, -72.5), (206.5, -72.5), (206.5, -66.2), (180.4, -66.2)), PAVE, 4, cut=cut); G.pave(P((180.6, -46), (200, -46), (200, -66.2), (180.6, -66.2)), SAND, 5, h=.035, cut=cut); G.pave(P((8, -110.8), (20.5, -110.8), (20.5, -88.5), (8, -88.5)), PAVE2, 2, cut=cut); G.pave(P((157.6, -115), (164.5, -115), (164.5, -101), (157.6, -101)), PAVE, 4, cut=cut)
    for x in (121.9, 126.7): G.pave(P((x, -34.2), (x+1.7, -34.2), (x+1.7, -19.6), (x, -19.6)), PAVE, 4)
    M.group('garden', far=260.)
    G.pond(125.4, 3.2, 139.8, 12.2)
    for x, y in ((126.5, 17), (132, 16), (138.5, 15), (127.5, 1), (132.5, 1), (139, .5)):
        t = near(x, y)[0]
        if math.hypot(t[0]-x, t[1]-y) < 2.2: G.ringbench(t[0], t[1], max(.62, t[2]+.28), max(1.12, t[2]+.78))
    for x in (126.0, 130.0):                                                     # formal garden: eight beds with paths between
        for k, y in enumerate((20.4, 25.4, 30.6, 35.6)): G.bed(x+.1, y+.1, x+3.3, y+3.9, 22, [('#c8506a', '#e9e4ea'), ('#e6c65a', '#c96a48'), ('#8f78b0', '#e9e4ea'), ('#d8808c', '#f0e0a8')][k])
        G.kerb([(x, 20.4), (x+3.4, 20.4), (x+3.4, 24.4), (x, 24.4), (x, 20.4)]); [G.kerb([(x, y), (x+3.4, y), (x+3.4, y+4.0), (x, y+4.0), (x, y)]) for y in (25.4, 30.6, 35.6)]
    G.hedge((124.8, 20.4), (124.8, 39.6), .75, .5); G.hedge((134.3, 25), (134.3, 39.6), .75, .5)
    for a, b in (((114.4, 18.4), (122, 18.4)), ((122, 18.4), (122, 22.6)), ((122, 22.6), (114.4, 22.6)), ((114.4, 22.6), (114.4, 18.4))): G.kerb([a, b], .38, .40, STONE); 
    M.drape('world', G.poly([(114.55, 18.55), (121.85, 18.55), (121.85, 22.45), (114.55, 22.45)]), .34, (1, 1, 1), 6); X, Z = G.xz(118.2, 20.5); M.push(X, M.gy(X, Z), Z); M.solid(-3.95, -.2, -2.2, 3.95, .38, 2.2); M.pop()
    tri = [(113.9, 17.4), (121.4, 16.6), (116.6, 11.9)]; M.drape('world', G.poly(tri), .06, SOIL, 7); G.kerb(tri+tri[:1]); [M.push(*(lambda q: (q[0], M.gy(*q), q[1]))(G.xz(x, y))) and (blob(M, 0, .28, 0, .42, .36, 21, HEDGE, r, 6, 3), M.pop()) for x, y in ((115.2, 16.6), (117.0, 16.3), (118.8, 16.1), (116.6, 14.4), (117.9, 14.9))]
    # ---- beer garden with string lights
    for x, y, a in ((100.8, 32.6, 0), (100.6, 30.4, 0), (100.9, 28.2, .05), (103.4, 25.6, 1.57), (103.3, 22.8, 1.57), (106.2, 24.2, 1.57), (108.8, 21.6, 1.57), (106.0, 19.6, 1.57), (111.4, 22.2, 0), (111.6, 20.0, 0), (104.4, 16.6, 1.45), (102.6, 19.8, 1.5)): G.longtable(x, y, a, 2.2 if x < 102 else 1.9)
    G.lights([(99.9, 33.4), (105.6, 25.4), (110.2, 18.2), (101.6, 15.0), (99.4, 26.2), (105.6, 25.4)], 4.2)
    for x, y in ((149.2, 38.6), (151.3, 38.6), (149.2, 34.2), (151.3, 34.2)): G.longtable(x, y, 1.57, 1.8)
    n = 0
    for x, y in ((149.0, 30.6), (152.4, 30.4), (155.2, 31.6)): n += 1; G.tableset(x, y, n*.7, 'round', 3, sun=(1.55, CANVAS), seed=n)
    G.lights([(148.0, 40.8), (155.6, 40.6), (155.4, 29.2), (148.2, 29.2)], 4.0)
    # ---- terraces of the open houses
    for k, (x, y) in enumerate(((-48.6, 33.6), (-45.6, 33.4), (-42.6, 33.7), (-39.4, 33.6), (-48.4, 30.6), (-45.2, 30.8), (-42.0, 30.6), (-38.8, 30.8), (-36.0, 32.4))): G.tableset(x, y, .3*k, 'round' if k % 2 else 'wood', 2+(k % 2), ['bistro', 'wood'][k % 2], [GREEN2, PWOOD][k % 2], seed=k)
    G.membrane([(-50.6, 28.6, 3.0), (-43.2, 28.0, 3.4), (-42.6, 35.4, 2.9), (-50.0, 35.2, 3.5)]); G.membrane([(-42.0, 28.0, 3.3), (-34.6, 28.8, 2.9), (-35.4, 35.2, 3.4), (-41.6, 35.4, 2.9)])
    for k, (x, y) in enumerate(((3.6, 20.6), (6.8, 20.4), (10.2, 20.6), (13.6, 20.4), (16.9, 20.6), (3.4, 16.4), (6.9, 16.6), (10.2, 16.4), (13.7, 16.6), (17.0, 16.4))): G.tableset(x, y, .2*k, 'wood', 4 if k % 3 == 0 else 2, 'wood', None, sun=(1.6, lin('#e9dcc0')) if k in (1, 3, 5, 9) else None, seed=k, w=.8, d=.8)
    G.wall([(1.0, 11.6), (19.6, 11.6)], .5); G.lights([(1.6, 22.4), (1.6, 12.6), (10.3, 12.6), (19.0, 12.6), (19.0, 22.0)], 3.9)
    for k, (x, y) in enumerate(((201.6, 35.6), (204.9, 35.2), (201.6, 31.4), (204.9, 31.0), (201.8, 26.2), (205.0, 25.8), (201.8, 22.2), (205.0, 22.0))): G.tableset(x, y, .25*k, 'round', 2, sun=(1.9, SAILW, 1) if k in (1, 5) else None, seed=k+2)
    for k, (x, y) in enumerate([(184.5+2.6*(i % 8), -68.0-2.4*(i//8)) for i in range(16)]): G.tableset(x, y, .3*k, 'round' if k % 2 else 'wood', 2, ['bistro', 'shell'][k % 2], LWHITE, seed=k)
    for k, (x, y) in enumerate(((147.4, -60.6), (152.6, -60.6), (146.0, -64.6), (150.0, -65.0), (154.6, -64.8), (156.4, -57.6))): G.tableset(x, y, .4*k, 'round', 3, 'shell', LWHITE, sun=(1.9, SAILW, 1) if k < 2 else None, seed=k)
    for k, (x, y) in enumerate([(10.2+3.0*(i % 3), -91.6-3.2*(i//3)) for i in range(15)]): G.tableset(x, y, .2*k, 'plain', 2 if k % 3 else 4, 'shell', LWHITE, sun=(1.5, SAILW) if k % 4 == 1 else None, seed=k, top=LWHITE, w=.75, d=.75)
    for k, y in enumerate((-103.4, -106.2, -109.0, -111.8)): G.longtable(159.4, y, 0, 1.8); G.longtable(162.4, y, 0, 1.8)
    G.lights([(158.2, -101.6), (158.2, -113.8), (164.0, -113.8), (164.0, -101.6)], 3.8)
    # ---- stage and lights over the plaza
    G.stage(100.6, -14.4, math.pi/2-.12); G.lights([(104.8, -8.4), (113.6, -8.0), (122.4, -8.2), (122.4, -16.6), (113.6, -16.8), (105.2, -18.2)], 4.6, .55); G.lights([(113.6, -8.0), (113.6, -16.8)], 4.6, .4, poles=False)
    for x, y, a in ((108.6, -11.2, -1.45), (108.4, -14.0, -1.45), (108.2, -16.6, -1.45), (111.2, -11.4, -1.45), (111.0, -14.2, -1.45), (118.0, -18.8, math.pi), (128.0, -18.8, math.pi), (136.0, -18.8, math.pi), (148.6, 4.0, -math.pi/2), (148.6, 8.0, -math.pi/2), (120.6, 26.8, -math.pi/2), (123.0, 32.0, -math.pi/2), (61.0, -8.0, 0), (75.0, -76.0, 0), (182.2, -50.0, math.pi/2), (182.2, -57.0, math.pi/2), (24.8, -20.0, math.pi/2), (24.8, 2.0, math.pi/2), (45.0, -12.6, 0), (90.0, -52.0, 0)):
        if G.free(x, y, .8) and not foot.buffer(.6).contains(Point(x, y)):
            with G.at(x, y, a, .04): bench(M, 0, 0, 0, 1.8)
    # ---- every tree that stands in a paved court gets its planting hole with a stone edge
    A = unary_union(G.paved)
    for x, y, t in trees:
        q = Point(*G.xz(x, y)); w = max(.62, t+.35)
        if A.contains(q) and min(math.hypot(x-a, y-b) for a, b in ((126.5, 17), (132, 16), (138.5, 15), (127.5, 1), (132.5, 1), (139, .5))) > 2.2:
            ring = [(x-w, y-w), (x+w, y-w), (x+w, y+w), (x-w, y+w), (x-w, y-w)]; M.drape('world', G.poly(ring), .07, SOIL, 7); G.kerb(ring, .12, .12)
    # ---- beds in the sandy garden near the government plaza
    for x, y in ((187.2, -48.8), (187.2, -52.8), (187.2, -57.2), (187.2, -61.6), (191.6, -57.2), (191.6, -65.0)): G.bed(x, y, x+2.9, y+2.6, 14); G.kerb([(x, y), (x+2.9, y), (x+2.9, y+2.6), (x, y+2.6), (x, y)])
    # ---- cloth roofs
    M.group('garden_sails', far=340.)
    G.membrane([(-33.6, 7.7, 3.2), (-20.6, 7.9, 3.2), (-20.8, 13.8, 3.8), (-33.2, 14.0, 3.8)], sag=.45, bow=.12); G.membrane([(-33.4, 2.4, 3.7), (-20.4, 2.6, 3.7), (-20.6, 7.7, 3.1), (-33.6, 7.5, 3.1)], sag=.45, bow=.12)
    G.membrane([(-.8, -14.6, 3.2), (8.6, -14.0, 3.6), (18.4, -15.4, 3.2), (19.2, -27.6, 3.1), (14.0, -32.2, 3.0), (3.6, -31.0, 3.3), (-1.2, -29.0, 3.1)], (7.7, -23.7, 6.6), n=4, rows=5)
    G.membrane([(31.2, 7.6, 3.0), (39.0, 7.9, 3.3), (46.4, 7.6, 3.0), (46.6, 0.2, 3.2), (46.2, -6.8, 3.0), (38.2, -7.2, 3.3), (31.0, -6.6, 3.0), (30.8, .4, 3.2)], (38.6, .4, 6.4), stripes=lin('#cdb488'), n=3, rows=5)
    for cx, cy, q in ((100, -118, .2), (108.6, -125.0, 1.0), (118, -119.0, .5), (127.5, -124.5, .1)): G.membrane([(cx+5.4*math.cos(q+k*math.tau/6), cy+5.4*math.sin(q+k*math.tau/6), 2.9+.5*(k % 2)) for k in range(6)], (cx, cy, 5.4), n=3, rows=4, col=SAILW if q > .15 else lin('#e8d9b4'))
    for t in ([(35.5, -71.5, 4.2), (43.5, -72.0, 3.4), (36.0, -80.5, 3.2)], [(53.5, -73.0, 4.0), (53.0, -83.0, 3.2), (45.0, -75.5, 3.0)], [(37.0, -90.0, 3.2), (47.5, -100.0, 4.0), (36.5, -100.5, 3.2)]): G.membrane(t, sag=.3, bow=.12, n=4, rows=3, col=lin('#ecd9a0'))
    # ---- play corner under the big sail
    M.group('garden_ground'); G.pave(P((-.4, -30.5), (18.6, -30.5), (18.6, -15.4), (-.4, -15.4)), lin('#f4d9a4'), 5); M.group('garden')
    with G.at(5.0, -19.0, .5, .04):
        for sx in (-.7, .7):
            for sz in (-.7, .7): M.box('world', sx-.05, 0, sz-.05, sx+.05, 2.6, sz+.05, WOOD, VN, 'xXzZ')
        M.box('world', -.8, 1.25, -.8, .8, 1.33, .8, WOOD, VN); [M.quad('world', *[(s_*u, v, s_*w) for u, v, w in ((-1., 2.5, 1.), (1., 2.5, 1.), (1., 3.2, 0), (-1., 3.2, 0))], lin('#c96a48'), 23) for s_ in (1, -1)]; M.quad('plain', (-.35, 1.33, .8), (.35, 1.33, .8), (.35, 1.33, .72), (-.35, 1.33, .72), STEEL, 2); M.poly3('plain', [(-.32, .22, 3.0), (.32, .22, 3.0), (.32, 1.33, .8), (-.32, 1.33, .8)], lin('#5a93a8'), 4); [M.quad('plain', *(q if s_ > 0 else q[::-1]), lin('#e0a93f'), 1) for s_ in (-1, 1) for q in ([(s_*.33, .20, 3.0), (s_*.33, 1.31, .8), (s_*.33, 1.55, .8), (s_*.33, .42, 3.0)],)]; [M.tube('plain', (x_, .0, -.95), (x_, 1.33, -.85), .025, STEEL, 2, 5) for x_ in (-.3, .3)]; [M.tube('plain', (-.3, .3*k, -.95+.02*k), (.3, .3*k, -.95+.02*k), .02, STEEL, 2, 5) for k in range(1, 5)]; M.solid(-.8, 0, -1, .8, 1.3, .8); M.solid(-.35, 0, .8, .35, .6, 3.0)
    with G.at(13.0, -26.0, -.3, .04):
        for sx in (-1.9, 1.9): M.tube('plain', (sx, 0, -.9), (sx*.96, 2.3, 0), .045, lin('#5a93a8'), 1, 6); M.tube('plain', (sx, 0, .9), (sx*.96, 2.3, 0), .045, lin('#5a93a8'), 1, 6); M.solid(sx-.1, 0, -.9, sx+.1, 1.8, .9)
        M.tube('plain', (-1.85, 2.3, 0), (1.85, 2.3, 0), .05, lin('#5a93a8'), 1, 6)
        for c in (-.8, .8): [M.tube('plain', (c+q, 2.3, 0), (c+q, .5, .05), .008, IRON, 2, 3) for q in (-.22, .22)]; M.box('plain', c-.24, .46, -.06, c+.24, .50, .16, lin('#c96a48'), 0)
    # ---- small buildings
    G.pergola(62.5, -71.5, 70.5, -68.0); G.kiosk(96.3, 1.2)
    # ---- low walls and hedges along Kaplan and round the plots (gaps where the paths and doors are)
    M.group('garden_walls', far=380.)
    for a, b in (((-51, 43.3), (-37.2, 43.3)), ((-34.2, 43.3), (-20, 43.3)), ((1.0, 41.4), (4.6, 41.4)), ((11.2, 41.4), (17.0, 41.4)), ((27.6, 41.3), (36.2, 41.3)), ((41.0, 41.3), (50.0, 41.3)), ((60.8, 41.2), (67.0, 41.2)), ((73.6, 41.2), (80.6, 41.2)), ((88.6, 41.8), (104.2, 41.8)), ((123.8, 41.9), (133.0, 41.9)), ((146.6, 41.9), (158.4, 41.9)), ((181.2, 39.9), (185.8, 39.9)), ((198.4, 39.9), (214.2, 39.9)), ((214.2, 39.9), (214.2, 27.0))): G.wall([a, b])
    for a, b in (((-36.6, 42.6), (-36.6, 36.4)), ((-28.4, 41.8), (-21.6, 41.8)), ((28.4, 40.2), (35.8, 40.2)), ((41.4, 40.2), (49.6, 40.2)), ((89.4, 40.8), (103.4, 40.8)), ((147.4, 40.9), (156.6, 40.9))): G.hedge(a, b, .8, .5)
    return G
