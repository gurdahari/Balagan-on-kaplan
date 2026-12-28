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
def panel_wall(g, path, z0=ZP, z1=PAR, bands=BANDS, joint=.17, pw=3.3, seed=1, col=PANEL):
    """horizontal bands of flat panels in front of a dark wall"""
    rnd = random.Random(seed); H = (z1-z0)/bands; g.sweep(GAP, path, [(-.12, z0), (-.12, z1)], smooth=False)
    for a, b in zip(path[:-1], path[1:]):
        L = hypot(b[0]-a[0], b[1]-a[1]); n = max(1, round(L/pw)); t = ((b[0]-a[0])/L, (b[1]-a[1])/L); r = (t[1], -t[0])
        P = lambda u, z, d=0.: (a[0]+t[0]*u+r[0]*d, a[1]+t[1]*u+r[1]*d, z)
        for k in range(bands):
            e0, e1 = z0+k*H+(joint/2 if k else 0), z0+(k+1)*H-(joint/2 if k < bands-1 else 0)
            for i in range(n):
                u0, u1 = L*i/n+(.012 if i else 0), L*(i+1)/n-(.012 if i < n-1 else 0); f = .965+.05*rnd.random(); c = col.k(f); d = tuple(int(v*.94) for v in c.c)
                g.mesh(c, [P(u0, e0), P(u1, e0), P(u1, e1), P(u0, e1)], (r[0], r[1], 0), ((0, 1, 2), (0, 2, 3)), C=[d, d, c.c, c.c])
            if k: g.quad(col.k(.8), P(0, e0, -.12), P(L, e0, -.12), P(L, e0), P(0, e0), (0, 0, -1))
            if k < bands-1: g.quad(col, P(0, e1), P(L, e1), P(L, e1, -.12), P(0, e1, -.12), (0, 0, 1))
    g.m.cprism(Polygon(path+off(path, .4)[::-1]).buffer(0), z0, z1)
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
        g.quad(glass((186, 214, 216)), (0, -depth-.12, zo+.13), (L, -depth-.12, zo+.13), (L, 0, .13), (0, 0, .13)); gl.quad(LED, (.2, -depth+.02, zo-.10), (.2, -depth+.10, zo-.10), (L-.2, -depth+.10, zo-.10), (L-.2, -depth+.02, zo-.10))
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
    for i, w in enumerate(walls): panel_wall(g, w, seed=i+1); coping(g, w); f.sweep(PANEL, w, [(0, ZP), (0, PAR), (-.5, PAR)], smooth=False); f.sweep(GAP, w, [(-2.5, -2.), (-2.5, ZP), (0, ZP)], smooth=False)
    # ------------ west arcade under the bridge, with the entrance from Begin Road
    inn = arcade(g, gl, W_WALL, 4.2); A = inn; street_front(g, part(A, 0, 32.2), [(59, 4), (None, 1), (42, 7), (43, 3.4), (42, 7), (None, 1.4), (54, 8)]); street_front(g, part(A, 45.0, length(A)-.1), [(44, 7), (43, 3.4), (None, 1.5), (42, 10), (43, 3.4), (None, 1.5), (53, 14), (None, 1), (52, 4), (59, 6)])
    inn = arcade(g, gl, NW_WALL, 5.6); street_front(g, inn, [(59, 6), (49, 8), (None, 1.2), (52, 4), (None, 1.2), (42, 7), (43, 3.4), (42, 7)])
    street_front(g, CONCAVE, [(42, 13.6), (52, 3.4)]); street_front(g, SW_ARC, [(42, 7), (43, 3.4), (42, 14)])
    inn = arcade(g, gl, S_WALL, 2.6); street_front(g, inn, [(42, 7), (43, 3.4), (42, 7), (None, 1.2), (54, 8), (52, 3.4)])
    street_front(g, SE_WALL[:2], [(59, 8)]); inn = arcade(g, gl, SE_WALL[1:], 3.6, col=False); street_front(g, part(inn, 14.6, 19.6), [(52, 5)]); street_front(g, part(inn, 32.4, length(inn)), [(42, 5.4)])
    street_front(g, SE_ARC, [(42, 14), (43, 3.4), (42, 14), (53, 12), (42, 10)]); street_front(g, E2_WALL, [(59, 10), (52, 4), (59, 10)])
    street_front(g, [E_WALL[0], E_WALL[1]], [(59, 6), (49, 12), (None, 1.5), (49, 12), (52, 4), (59, 4)]); street_front(g, [E_WALL[3], E_WALL[4]], [(52, 4), (59, 8), (49, 12), (None, 2), (59, 12), (None, 2), (59, 8)]); street_front(g, N_ARC, [(59, 20), (None, 3), (52, 4), (59, 20)])
    c, a = glass_cube(m, g, gl)
