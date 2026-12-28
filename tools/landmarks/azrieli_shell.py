"""The mall seen from the street: floating bands of white panels, arcades below, glass cube at the Kaplan / Begin corner, entrances with stairs, ramps and canopies, car park, service side."""
from azrieli_plan import *
PANEL = plain(1, (168, 172, 180)); GAP = plain(0, (26, 28, 32)); SOFFIT = plain(0, (150, 150, 148)); STONEW = plain(0, (150, 148, 144)); PLINTH = world(27, (210, 210, 214)); PIER = plain(1, (160, 162, 164)); CUBEG = glass((150, 188, 200)); MULL = plain(2, (112, 120, 128))
ZP = 5.0; BANDS = 6                                          # lower edge of the panel walls
def off(path, d):
    """plan path moved by d to the left (into the building)"""
    n = len(path); R = []
    for a, b in zip(path[:-1], path[1:]): L = hypot(b[0]-a[0], b[1]-a[1]); R.append(((b[1]-a[1])/L, -(b[0]-a[0])/L))
    out = []
    for i in range(n): p, q = R[max(0, i-1)], R[min(n-2, i)]; k = 1/(1+p[0]*q[0]+p[1]*q[1]); out.append((path[i][0]-(p[0]+q[0])*k*d, path[i][1]-(p[1]+q[1])*k*d))
    return out
def length(path): return sum(hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(path[:-1], path[1:]))
def at(path, s):
    """point and direction at distance s"""
    for a, b in zip(path[:-1], path[1:]):
        L = hypot(b[0]-a[0], b[1]-a[1])
        if s <= L or b is path[-1]: return lerp(a, b, s/L), math.atan2(b[1]-a[1], b[0]-a[0])
        s -= L
def part(path, s0, s1):
    out = [at(path, s0)[0]]; c = 0.
    for a, b in zip(path[:-1], path[1:]):
        c += hypot(b[0]-a[0], b[1]-a[1])
        if s0+.01 < c < s1-.01: out.append(b)
    return out+[at(path, s1)[0]]
def rects(u0, u1, z0, z1, holes):
    """rectangle minus rectangular holes -> rectangles"""
    R = [(u0, u1, z0, z1)]
    for h in holes:
        N = []
        for a, b, c, d in R:
            x0, x1, y0, y1 = max(a, h[0]), min(b, h[1]), max(c, h[2]), min(d, h[3])
            if x1-x0 < 1e-3 or y1-y0 < 1e-3: N.append((a, b, c, d)); continue
            N += [(a, x0, c, d), (x1, b, c, d), (x0, x1, c, y0), (x0, x1, y1, d)]
        R = [r for r in N if r[1]-r[0] > .015 and r[3]-r[2] > .015]
    return R
def panel_wall(g, path, z0=ZP, z1=PAR, bands=BANDS, joint=.17, pw=3.3, seed=1, col=PANEL, holes=()):
    """horizontal bands of flat panels in front of a dark wall; holes = [(s0, s1, z0, z1)] with s = metres along the path"""
    rnd = random.Random(seed); H = (z1-z0)/bands; S = 0.; back = off(path, .12); deep = off(path, .4)
    if not holes: g.sweep(GAP, path, [(-.12, z0), (-.12, z1)], smooth=False); g.m.cprism(Polygon(path+deep[::-1]).buffer(0), z0, z1)
    for q_, (a, b) in enumerate(zip(path[:-1], path[1:])):
        L = hypot(b[0]-a[0], b[1]-a[1]); n = max(1, round(L/pw)); t = ((b[0]-a[0])/L, (b[1]-a[1])/L); r = (t[1], -t[0]); HO = [(h[0]-S, h[1]-S, h[2], h[3]) for h in holes if h[1]-S > .02 and h[0]-S < L-.02]; S += L
        P = lambda u, z, d=0.: (a[0]+t[0]*u+r[0]*d, a[1]+t[1]*u+r[1]*d, z)
        if holes:
            for u0, u1, e0, e1 in rects(0, L, z0, z1, HO): B = lambda u: lerp(back[q_], back[q_+1], u/L); D = lambda u: lerp(deep[q_], deep[q_+1], u/L); g.quad(GAP, (*B(u0), e0), (*B(u1), e0), (*B(u1), e1), (*B(u0), e1)); g.m.cprism(Polygon([P(u0, 0)[:2], P(u1, 0)[:2], D(u1), D(u0)]), e0, e1)
        for k in range(bands):
            e0, e1 = z0+k*H+(joint/2 if k else 0), z0+(k+1)*H-(joint/2 if k < bands-1 else 0)
            for i in range(n):
                u0, u1 = L*i/n+(.012 if i else 0), L*(i+1)/n-(.012 if i < n-1 else 0); f = .965+.05*rnd.random(); c = col.k(f); d = tuple(int(v*.94) for v in c.c)
                for x0, x1, y0, y1 in (rects(u0, u1, e0, e1, HO) if HO else ((u0, u1, e0, e1),)): g.mesh(c, [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], (r[0], r[1], 0), ((0, 1, 2), (0, 2, 3)), C=[d, d, c.c, c.c])
            for x0, x1, _, _ in (rects(0, L, e0-.01, e0+.01, HO) if k and HO else ((0, L, 0, 0),) if k else ()): g.quad(col.k(.8), P(x0, e0, -.12), P(x1, e0, -.12), P(x1, e0), P(x0, e0), (0, 0, -1))
            for x0, x1, _, _ in (rects(0, L, e1-.01, e1+.01, HO) if k < bands-1 and HO else ((0, L, 0, 0),) if k < bands-1 else ()): g.quad(col, P(x0, e1), P(x1, e1), P(x1, e1, -.12), P(x0, e1, -.12), (0, 0, 1))
def light_line(g, path, z, d=.02, c=(255, 238, 214)):
    """slim line of light in a joint of the panel wall"""
    g.sweep(glow(c), path, [(-.10+d, z-.085), (-.10+d, z+.085)], smooth=False)
def screen(m, g, path, s, w, z, h, art, tilt=0.):
    """big video wall in front of the panels: dark frame, picture built from flat shapes (own designs), service walkway below"""
    (x, y), a = at(path, s); r = random.Random(art); q = lambda c, X0, X1, Z0, Z1, d: g.quad(glow(srgb(c)).k(.6), (X0, -.42-d, Z0), (X1, -.42-d, Z0), (X1, -.42-d, Z1), (X0, -.42-d, Z1), (0, -1, 0))
    with m.at(x, y, z, a):
        W, D = w/2, .02; F = plain(1, (26, 28, 32)); g.box(F, 0, -.21, -.18, w+.36, .40, h+.36); g.box(F, 0, -.62, -.42, w, .55, .07); [g.beam(F, (u, -.02, -.95), (u, -.85, -.42), .06, .06) for u in (-W+.6, 0, W-.6)]
        g.railing([(-W, -.87), (W, -.87)], -.36, 'tube', .8, metal=F, post=2.4, solid=False); poly = lambda c, P, d: g.poly(glow(srgb(c)).k(.6), [(u, -.42-d, v) for u, v in P], (0, -1, 0)); disc = lambda c, X, Z, R, d, n=28, f=0., t=2*pi: poly(c, [(X+R*cos(f+t*i/n), Z+R*sin(f+t*i/n)) for i in range(n+(t < 6.2))], d)
        if art == 1:                                          # evening by the sea
            for i, c in enumerate(('#1c1440', '#3a1f63', '#7a2a72', '#c2405f', '#ea6a45', '#f6a53a')): q(c, -W, W, h*(1-(i+1)*.125), h*(1-i*.125), D)
            q('#123a5c', -W, W, 0, h*.25, D); disc('#ffe08a', W*.30, h*.25, h*.24, 2*D, 24, 0, pi); [q('#f6c66a', W*.30-h*.2*(1-.16*i), W*.30+h*.2*(1-.16*i), h*(.215-.045*i), h*(.23-.045*i), 2*D) for i in range(5)]
            poly('#0b1024', [(-W*.70, 0), (-W*.655, 0), (-W*.60, h*.62), (-W*.625, h*.62)], 3*D)
            for k in range(7): f = pi*(.05+.15*k); u, v = -W*.612, h*.62; e = (u+cos(f)*h*.30, v+sin(f)*h*.17); t = (u+cos(f)*h*.17, v+sin(f)*h*.20); poly('#0b1024', [(u, v), (t[0]+.10, t[1]-.16), e, (t[0]-.10, t[1]+.10)] if f < pi/2 else [(u, v), (t[0]+.10, t[1]+.10), e, (t[0]-.10, t[1]-.16)], (4+k % 2)*D)
        elif art == 2:                                        # paper birds
            q('#f4ecd8', -W, W, 0, h, D); [poly(c, [(-W, 0), (W, 0)]+[(W-2*W*i/16, h*(b+.06*sin(i*.8+k*2))) for i in range(17)], (2+k)*D) for k, (c, b) in enumerate((('#7fc4d8', .34), ('#2f8a78', .22), ('#1c3350', .12)))]
            for i, c in enumerate(('#ef4a3a', '#f2b632', '#2f6bb0', '#ef4a3a', '#1c3350')): u = W*(-.72+.34*i); v = h*(.55+.12*sin(i*2.1)); s_ = h*(.11+.03*(i % 2)); poly(c, [(u-s_, v), (u+s_*1.1, v+.05*s_), (u+.1*s_, v+s_*1.15)], 5*D); poly('#ffffff' if i % 2 else '#ffd9a0', [(u-s_*.9, v-.02), (u+s_*.2, v-s_*.62), (u+s_*1.1, v+.05*s_)], 6*D)
        else:                                                 # big sale: rays and circles
            q('#d81e4a', -W, W, 0, h, D); C = (-W*.35, h*.5)
            for i in range(9): f = 2*pi*i/9; e = [(C[0]+cos(f+u)*3*W, C[1]+sin(f+u)*3*W) for u in (-.17, .17)]; p = Polygon([C]+e).intersection(sbox(-W, 0, W, h)); [poly('#ef4a5e', ring(z_), 2*D) for z_ in polys(p)]
            disc('#ffd23a', *C, h*.33, 3*D); disc('#ffffff', *C, h*.27, 4*D); disc('#1c1440', W*.62, h*.70, h*.13, 3*D); disc('#ffd23a', W*.62, h*.70, h*.085, 4*D)
def coping(g, path, z=PAR, w=.5): g.sweep(WHITE, path, [(.07, z-.10), (.07, z+.06), (-w, z+.06), (-w, z-1.3)], smooth=False)
def arcade(g, gl, path, d, colstep=8.3, soff=ZP, floor=PAVERS, col=True, lamps=True, phase=.5):
    """recessed ground floor: soffit with lamps, paving at street level, round columns"""
    inn = off(path, d); poly = Polygon(path+inn[::-1]).buffer(0); g.flat(SOFFIT, poly, soff, up=False); g.sweep(PANEL, path, [(0, soff-.02), (0, soff+.02)], smooth=False)
    g.flat(floor, poly, 0, cell=4., skew=lambda x, y: ground(x, y)+.03); g.m.cflat(poly.buffer(.25, join_style='mitre'), 0, lambda x, y: ground(x, y)+.03); L = length(path); n = max(1, round(L/colstep)); mid = off(path, .75)
    if col:
        for i in range(n+1):
            s = min(max(L*(i+phase-.5)/n if phase != .5 else L*i/n, .8), L-.8); (x, y), a = at(mid, s*length(mid)/L); z = ground(x, y); g.column(x, y, z-.3, soff, .36, plain(1, (176, 178, 180)), 16, base=PLINTH, cell=None)
    if lamps: g_ = off(path, d*.55); K = length(g_); g.lamps([at(g_, K*(i+.5)/max(1, round(K/4.2)))[0] for i in range(max(1, round(K/4.2)))], soff, .13, mat=glow((255, 232, 196)))
    return inn
def street_front(g, path, spec, top=ZP, tile_h=3.7, seed=3):
    """ground floor wall towards the street; spec = [(tile or None for stone, metres)...] stretched to the length of the path"""
    L = length(path); K = sum(w for _, w in spec); s = 0.; q = 0
    for t, w in spec:
        w = w*L/K
        for a, b in zip(*(lambda p: (p[:-1], p[1:]))(part(path, s, s+w))):
            l = hypot(b[0]-a[0], b[1]-a[1])
            if l < .05: continue
            z = min(ground(*a), ground(*b))-.25; zg = max(ground(*a), ground(*b))+.04; ang = math.atan2(b[1]-a[1], b[0]-a[0]); c = lerp(a, b, .5)
            if t is None: g.quad(STONEW, (*a, z), (*b, z), (*b, top), (*a, top))
            else:
                g.quad(PLINTH, (*a, z), (*b, z), (*b, zg+.12), (*a, zg+.12)); n = max(1, round(l/3.4)); g.facade(t, a, b, zg+.12, zg+.12+tile_h, q, .0, l/n, tile_h*1.001); q += n
                g.quad(PLINTH, (*a, zg+.12+tile_h), (*b, zg+.12+tile_h), (*b, top), (*a, top)); g.box(PIER, a[0], a[1], z, .5, .5, top-z, ang, 'nsew'); g.box(PIER, b[0], b[1], z, .5, .5, top-z, ang, 'nsew')
                r = (sin(ang), -cos(ang))
                if top-(zg+.12+tile_h) > .5: g.box(plain(1, (32, 34, 38)), c[0]+r[0]*.10, c[1]+r[1]*.10, zg+.22+tile_h, l-.7, .14, min(.72, top-zg-tile_h-.3), ang)
        s += w
    g.m.cprism(Polygon(path+off(path, .4)[::-1]).buffer(0), -2.5, top)
def canopy(g, gl, a, b, z, depth, slope=.05, glassy=True, ties=True):
    """steel and glass canopy in front of a wall line a -> b (outside on the right)"""
    L = hypot(b[0]-a[0], b[1]-a[1]); ang = math.atan2(b[1]-a[1], b[0]-a[0]); n = max(2, round(L/2.4))
    with g.m.at(a[0], a[1], z, ang):
        zo = depth*slope
        for i in range(n+1):
            u = L*i/n; u = min(max(u, .06), L-.06); g.beam(MULL, (u, 0, 0), (u, -depth, zo), .09, .20)
            if ties: g.tube(STEEL, (u, .02, 1.7), (u, -depth*.8, zo*.8+.08), .022, 6); g.cyl(STEEL, u, -depth*.8, zo*.8+.02, .05, .12, 6)
        for v in (.06, depth/2, depth-.04): g.beam(MULL, (0, -v, v*slope+.02), (L, -v, v*slope+.02), .08, .14)
        g.quad(glass((186, 214, 216)), (0, -depth-.12, zo+.13), (L, -depth-.12, zo+.13), (L, 0, .13), (0, 0, .13)); gl.quad(LED, (.2, -depth+.02, zo-.10), (.2, -depth+.10, zo-.10), (L-.2, -depth+.10, zo-.10), (L-.2, -depth+.02, zo-.10)); gl.quad(LED, (.05, -depth-.025, zo-.02), (L-.05, -depth-.025, zo-.02), (L-.05, -depth-.025, zo+.02), (.05, -depth-.025, zo+.02))
        gl.lamps([(L*(i+.5)/n, -depth*v) for i in range(n) for v in (.27, .73)], -.12, .07, mat=glow((255, 236, 204)))
def glass_cube(m, g, gl):
    """glazed corner hall: 17 x 17 m, steel frame, stands 4 m over the roof garden"""
    K = CUBE; ZT = 21.7; n = 9; R = [(-.35, 0.)]+[(z, 0) for z in ()]; tr = [ROW*k for k in range(1, 12)]
    for i in range(4):
        a, b = K[i], K[(i+1) % 4]; L = hypot(b[0]-a[0], b[1]-a[1]); ang = math.atan2(b[1]-a[1], b[0]-a[0]); t = (cos(ang), sin(ang)); r = (t[1], -t[0]); z0 = -.35 if i < 2 else L4+.2
        lo = 2*ROW if i < 2 else z0; g.quad(CUBEG, (*a, lo), (*b, lo), (*b, ZT), (*a, ZT))
        for k in range(n+1): p = lerp(a, b, k/n); g.box(MULL, p[0]-r[0]*.05, p[1]-r[1]*.05, lo, .07, .20, ZT-lo, ang, 'nsew')
        for z in tr:
            if z > lo+.2 or abs(z-lo) < .01: c = lerp(a, b, .5); g.box(MULL, c[0]-r[0]*.04, c[1]-r[1]*.04, z-.035, L, .16, .07, ang, 'nstb')
        if i < 2: m.cprism(Polygon([a, b, (b[0]-r[0]*.2, b[1]-r[1]*.2), (a[0]-r[0]*.2, a[1]-r[1]*.2)]), 2*ROW, ZT)
        else: m.cprism(Polygon([a, b, (b[0]-r[0]*.2, b[1]-r[1]*.2), (a[0]-r[0]*.2, a[1]-r[1]*.2)]), L4, ZT)
    c = ((K[0][0]+K[2][0])/2, (K[0][1]+K[2][1])/2); a = math.atan2(K[1][1]-K[0][1], K[1][0]-K[0][0]); S = 17.0
    # white steel structure inside the glass: corner masts, middle masts, horizontal trusses
    ins = lambda u, v: (c[0]+cos(a)*u-sin(a)*v, c[1]+sin(a)*u+cos(a)*v)
    for u, v in ((-7.9, -7.9), (7.9, -7.9), (7.9, 7.9), (-7.9, 7.9), (0, -7.9), (7.9, 0), (0, 7.9), (-7.9, 0)): x, y = ins(u, v); g.cyl(plain(2, (176, 182, 188)), x, y, -.3, .17, ZT+.2, 12, top=False); m.cprism(circle(x, y, .19, 8), -.3, L4)
    for z in (5.0, 10.7, 16.4, 20.9):
        for (u0, v0), (u1, v1) in (((-7.9, -7.9), (7.9, -7.9)), ((7.9, -7.9), (7.9, 7.9)), ((7.9, 7.9), (-7.9, 7.9)), ((-7.9, 7.9), (-7.9, -7.9))): p, q = ins(u0, v0), ins(u1, v1); g.tube(plain(2, (176, 182, 188)), (*p, z), (*q, z), .09, 8)
    r_ = rect(*c, S+1.1, S+1.1, a); g.prism(world(8, (222, 218, 210)), r_, ZT, ZT+.62, top=world(10, (206, 204, 198)), bottom=plain(0, (214, 212, 206))); g.sweep(plain(1, (90, 74, 60)), ring(r_), [(.02, ZT+.04), (.02, ZT+.2)], True)
    for u, v in ((-3.5, 2), (2.5, 3.4), (3, -3), (-2.6, -3.5)): x, y = ins(u, v); g.cyl(plain(1, (200, 200, 196)), x, y, ZT+.62, .55, .7, 12); g.cyl(plain(1, (170, 170, 168)), x, y, ZT+1.32, .72, .08, 12)
    g.lamps([ins(u, v) for u in (-5, 0, 5) for v in (-5, 0, 5)], ZT, .2, mat=glow((206, 226, 255)))
    # advertising screen (dark frame, invented picture is drawn by the game)
    return c, a
def shell(m):
    g = m.group('shell', far=420); gl = g; f = m.group('shell_far', near=420)
    # ------------ upper panel walls
    walls = [N_ARC, W_WALL, NW_WALL, CONCAVE, SW_ARC, S_WALL, SE_WALL[1:], SE_ARC, E2_WALL, [E_WALL[0], E_WALL[1]], [E_WALL[1], E_WALL[2], E_WALL[3]], [E_WALL[3], E_WALL[4]]]
    LS = LineString(SE_ARC); HOLES = {1: [(303.34-249.3, 303.34-242.5, L2-.06, L2+3.55)], 7: [(LS.project(Point(597.33, 131.44)), LS.project(Point(600.85, 137.32)), L2-.10, L2+3.34)]}       # mouths of the bridges
    for i, w in enumerate(walls): panel_wall(g, w, seed=i+1, holes=HOLES.get(i, ())); coping(g, w); f.sweep(PANEL, w, [(0, ZP), (0, PAR), (-.5, PAR)], smooth=False); f.sweep(GAP, w, [(-2.5, -2.), (-2.5, ZP), (0, ZP)], smooth=False)
    H = (PAR-ZP)/BANDS
    for i in (0, 1, 2, 3, 4, 5, 6, 7): w = walls[i]; [light_line(q, w, ZP+H*k) for q in (g, f) for k in (1, 5)] if i not in HOLES else [light_line(q, w, ZP+H*5) for q in (g, f)]
    for q in (g, f): screen(m, q, S_WALL, 11.6, 15.2, 8.4, 8.2, 1) if q is g else (lambda p, a: q.quad(glow((190, 74, 66)), *[(p[0]+cos(a)*u+sin(a)*.45, p[1]+sin(a)*u-cos(a)*.45, v) for u, v in ((-7.6, 8.4), (7.6, 8.4), (7.6, 16.6), (-7.6, 16.6))]))(*at(S_WALL, 11.6))
    screen(m, g, NW_WALL, 25.0, 10.4, 8.4, 7.4, 2); screen(m, g, SE_WALL[1:], 25.0, 11.4, 8.4, 7.4, 3)
    # ------------ west arcade under the bridge, with the entrance from Begin Road
    inn = arcade(g, gl, W_WALL, 4.2); A = inn; street_front(g, part(A, 0, 32.2), [(59, 4), (None, 1), (42, 5.4), (43, 3.4), (42, 3.6), (None, 14.8)]); street_front(g, part(A, 45.0, length(A)-.1), [(44, 7), (43, 3.4), (None, 1.5), (42, 10), (43, 3.4), (None, 1.5), (53, 14), (None, 1), (52, 4), (59, 6)])
    inn = arcade(g, gl, NW_WALL, 5.6); street_front(g, inn, [(59, 6), (49, 8), (None, 1.2), (52, 4), (None, 1.2), (42, 7), (43, 3.4), (42, 7)])
    street_front(g, CONCAVE, [(42, 13.6), (52, 3.4)]); street_front(g, SW_ARC, [(42, 7), (43, 3.4), (42, 14)])
    inn = arcade(g, gl, S_WALL, 2.6); street_front(g, inn, [(42, 7), (43, 3.4), (42, 7), (None, 1.2), (54, 8), (52, 3.4)])
    street_front(g, SE_WALL[:2], [(59, 8)]); inn = arcade(g, gl, SE_WALL[1:], 3.6, col=False); street_front(g, part(inn, 14.6, 19.6), [(52, 5)]); street_front(g, part(inn, 32.4, length(inn)), [(None, 5.4)])
    street_front(g, SE_ARC, [(42, 14), (43, 3.4), (42, 14), (53, 12), (42, 10)]); street_front(g, E2_WALL, [(59, 10), (52, 4), (59, 10)])
    street_front(g, [E_WALL[0], E_WALL[1]], [(59, 6), (49, 12), (None, 1.5), (49, 12), (52, 4), (59, 4)]); street_front(g, [E_WALL[3], E_WALL[4]], [(52, 4), (59, 8), (49, 12), (None, 2), (59, 12), (None, 2), (59, 8)]); street_front(g, N_ARC, [(59, 20), (None, 3), (52, 4), (59, 20)])
    c, a = glass_cube(m, g, gl)
