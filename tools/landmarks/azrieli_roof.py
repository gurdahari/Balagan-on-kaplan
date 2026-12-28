"""The roof garden above the mall: lawns, paths, planting beds, star-shaped skylights, the round pavilion with the glass dome, marquee, ball court, open-air theatre, plant ring. Trees are given in meta.trees for the game's own tree system."""
from azrieli_fit import *
import azrieli_plan
from azrieli_shell import off, part, length, at, PANEL
from azrieli_doors import portal, board, STEP, FRAME, PLATE
Z4 = L4; LAWN = world(6, (150, 190, 160)); HERR = world(3, (255, 226, 200)); SAND = world(2, (236, 218, 190)); GREYP = world(2, (170, 172, 176)); KERB = plain(0, srgb('#d9d4c8')); BED = world(21, (96, 116, 78)); LEAF = [world(21, c) for c in ((150, 176, 120), (190, 200, 140), (120, 160, 110), (176, 190, 160))]
FABRIC = plain(0, srgb('#f1f0ec')); GRAVELG = world(8, (150, 150, 152)); DARKT = plain(0, srgb('#4b4f58')); RIB = plain(1, (226, 228, 230)); SKYG = glass((120, 160, 176)); RP = 17.3; RO = 19.4; RD = 13.2; ZS = 21.0
def wob(p, r, k): return (p[0]+r.uniform(-k, k), p[1]+r.uniform(-k, k))
def hedge(g, path, w, h, r, z=Z4, step=1.25, mat=None):
    """irregular clipped greenery along a line (a -> b, it lies to the left)"""
    P = LineString(path); n = max(2, round(P.length/step)); pts = [P.interpolate(i/n, normalized=True).coords[0] for i in range(n+1)]; V = []; T = []; N = []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i-1)], pts[min(n, i+1)]; L = hypot(b[0]-a[0], b[1]-a[1]) or 1; nx, ny = -(b[1]-a[1])/L, (b[0]-a[0])/L; H = h*r.uniform(.72, 1.18); W = w*r.uniform(.82, 1.12); j = r.uniform(-.08, .08)
        for d, e, q in ((.02, 0., (-1, 0)), (-.05+j, H*.55, (-.9, .3)), (W*.28, H, (-.35, .93)), (W*.72, H*.94, (.35, .93)), (W+.05, H*.5, (.9, .3)), (W, 0., (1, 0))): V.append((p[0]+nx*d, p[1]+ny*d, z+e)); N.append((nx*q[0], ny*q[0], q[1]))
    for i in range(n):
        for k in range(5): a = i*6+k; T += [(a, a+1, a+7), (a, a+7, a+6)]
    mt = mat or r.choice(LEAF); C = [tuple(int(c*q) for c in mt.c) for i in range(n+1) for q in (.45, .8, 1.05, 1., .75, .45)]; g.mesh(mt, V, N, [(a, c, b) for a, b, c in T] if False else T, C=C)
def bed(m, g, pts, r, trees=(), shrubs=.18, kerb=.42, col=True):
    """raised planting bed with shrubs; trees = [(x, y, species, scale)]"""
    p = Polygon(pts).buffer(0).buffer(.7).buffer(-.7).simplify(.05) if len(pts) > 4 else Polygon(pts); R = ring(p); g.sweep(KERB, R, [(0, Z4), (0, Z4+kerb), (-.22, Z4+kerb), (-.22, Z4+kerb-.10)], True, False); g.flat(BED, p.buffer(-.2, join_style='mitre'), Z4+kerb-.10)
    if col: m.cprism(p, Z4-.05, Z4+kerb)
    x0, y0, x1, y1 = p.bounds; q = p.buffer(-.55); n = int(p.area*shrubs)
    for i in range(n*4):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if n <= 0: break
        if not q.contains(Point(x, y)): continue
        n -= 1; s = r.uniform(.45, .95); mt = r.choice(LEAF).k(r.uniform(.75, 1.1)); g.loft(mt, [(x, y, Z4+kerb-.14, s*.85, s*.8), (x+r.uniform(-.1, .1), y+r.uniform(-.1, .1), Z4+kerb+s*.42, s*1.06, s), (x, y, Z4+kerb+s*.95, s*.55, s*.5)], 7)
    for x, y, k, s in trees: tree(m, x, y, Z4+kerb-.12, k, s, r)
    return p
def tree(m, x, y, z, k, s, r=None): m.extra.setdefault('trees', []).append([round(x-m.ox, 2), round(z, 2), round(-(y-m.oy), 2), k, round(s, 2), round((r or rng('t')).uniform(0, 6.28), 2)])
def skylight(m, g, gi, p, r, col=True):
    """star-shaped glass pyramid over an opening of the ceiling, white shaft below, ring of plants around it"""
    x, y = p; O = star(x, y, STARR); R = ring(O); zc = L3+4.5; zk = Z4+.55; ap = (x, y, Z4+3.9); gi.sweep(CEIL, R[::-1], [(0, zc), (0, zk)], True, False); gi.sweep(LED, R[::-1], [(.02, zc+.10), (.02, zc+.16)], True, False)
    W = ring(star(x, y, STARR+.26)); g.sweep(WHITEM, W, [(0, Z4-.02), (0, zk)], True, False); n = len(R)
    for i in range(n):
        a, b = W[i], W[(i+1) % n]; g.quad(WHITEM, (*a, zk), (*b, zk), (*R[(i+1) % n], zk), (*R[i], zk)); q = lerp((*a, zk+.02), ap, .985); q2 = lerp((*b, zk+.02), ap, .985); g.tri(SKYG, (*lerp(a, R[i], .4), zk+.03), (*lerp(b, R[(i+1) % n], .4), zk+.03), ap); g.beam(RIB, (*lerp(a, R[i], .4), zk+.04), ap, .09 if i % 2 == 0 else .06, .10, caps=False)
        for t in (.36, .68): g.beam(RIB, lerp((*lerp(a, R[i], .4), zk+.05), ap, t), lerp((*lerp(b, R[(i+1) % n], .4), zk+.05), ap, t), .045, .05, caps=False)
    g.poly(RIB, [(x+(.95 if j % 2 == 0 else .5)*cos(pi/8+pi*j/8), y+(.95 if j % 2 == 0 else .5)*sin(pi/8+pi*j/8), Z4+3.72+(.0 if j % 2 == 0 else .1)) for j in range(16)], (0, 0, 1)) if False else g.cyl(RIB, x, y, Z4+3.62, .62, .32, 8, r2=.12)
    c = circle(x, y, 6.15, 28); hole = star(x, y, STARR+.27); g.sweep(KERB, ring(c), [(0, Z4), (0, Z4+.42), (-.24, Z4+.42), (-.24, Z4+.30)], True, True); g.flat(BED, c.buffer(-.22).difference(hole), Z4+.30)
    for i in range(8): a = pi/8+pi/4*(i+.5); X, Y = x+5.0*cos(a), y+5.0*sin(a); s = r.uniform(.55, .85); g.loft(r.choice(LEAF).k(r.uniform(.8, 1.1)), [(X, Y, Z4+.22, s, s), (X, Y, Z4+.36+s*.45, s*1.1, s*1.05), (X, Y, Z4+.36+s*.95, s*.5, s*.5)], 7)
    if col: m.cprism(circle(x, y, 6.15, 16), Z4-.05, Z4+2.2)
def pavilion(m, g):
    """round garden hall: floor ring around the opening, glass wall, disc-shaped roof with the dome"""
    gi = grp(m, 'r', 3); F = circle(cx, cy, RP, 48).difference(VOID[4]); inn = circle(cx, cy, RP-.35, 48).difference(VOID[4].buffer(.45, join_style='mitre')); gi.flat(FIELD, inn, Z4, True, 2.2); gi.flat(TRIM, F.difference(inn), Z4, True, 2.6); m.cflat(circle(cx, cy, RP+.6, 48).difference(VOID[4]), Z4); r = rng('pav')
    # roof disc: white edge, gravel with a crown of dark triangles, ceiling with lamps, drum with louvres under the dome
    E = ring(circle(cx, cy, RO, 56)); g.sweep(WHITEM, E, [(-.5, ZS-.06), (0, ZS+.10), (0, ZS+.86), (-.35, ZS+.86), (-.35, ZS+.62)], True, True); g.flat(GRAVELG, circle(cx, cy, RO-.34, 56).difference(circle(cx, cy, RD+.3, 48)), ZS+.62); K = 24
    for k in range(K): a = 2*pi*(k+.5)/K; w = pi/K*.86; P_ = lambda R, t: (cx+R*cos(t), cy+R*sin(t), ZS+.645); g.poly(DARKT, [P_(RO-.8, a-w), P_(RO-.8, a+w), P_(RD+1.5, a)], (0, 0, 1))
    g.flat(CEIL, circle(cx, cy, RO-.48, 56).difference(circle(cx, cy, RP, 48)), ZS-.06, False); gi.flat(CEIL, circle(cx, cy, RP, 48).difference(circle(cx, cy, RD, 48)), ZS, False, 2.6)
    D = ring(circle(cx, cy, RD, 48)); gi.sweep(FASC, D[::-1], [(0, ZS), (0, ZS+.95)], True, True, 2.6); g.sweep(WHITEM, D, [(.30, ZS+.6), (.30, ZS+1.02), (-.04, ZS+1.02)], True, True); gi.sweep(LED, D[::-1], [(.03, ZS+.10), (.03, ZS+.17)], True, True)
    for i in range(24): a = 2*pi*(i+.5)/24; x, y = cx+15.2*cos(a), cy+15.2*sin(a); gi.quad(glow(srgb('#fff2dc')), (x-.14, y+.14, ZS-.02), (x+.14, y+.14, ZS-.02), (x+.14, y-.14, ZS-.02), (x-.14, y-.14, ZS-.02), (0, 0, -1)); m.light(x, y, ZS-.05, C_WHITE, 1.3)
    # dome: a shallow cap, 24 meridians, 5 rings
    H = 6.1; Rs = (RD**2+H**2)/(2*H); zc = ZS+1.0+H-Rs; th0 = math.asin(min(1., RD/Rs)); M = 24; Q = 6; Pn = lambda i, k: (cx+Rs*sin(th0*(1-i/Q))*cos(2*pi*k/M), cy+Rs*sin(th0*(1-i/Q))*sin(2*pi*k/M), zc+Rs*cos(th0*(1-i/Q)))
    V = [Pn(i, k) for i in range(Q) for k in range(M+1)]; T = [t for i in range(Q-1) for k in range(M) for t in ((i*(M+1)+k, i*(M+1)+k+1, (i+1)*(M+1)+k+1), (i*(M+1)+k, (i+1)*(M+1)+k+1, (i+1)*(M+1)+k))]; N = [((v[0]-cx)/Rs, (v[1]-cy)/Rs, (v[2]-zc)/Rs) for v in V]; g.mesh(glass((92, 128, 150)), V, N, T)
    for k in range(M):
        for i in range(Q-1): g.beam(RIB, Pn(i, k), Pn(i+1, k), .10 if k % 2 == 0 else .06, .16 if k % 2 == 0 else .09, caps=False)
    for i in range(1, Q): [g.beam(RIB, Pn(i, k), Pn(i, k+1), .06, .09, caps=False) for k in range(M)]
    top = Pn(Q-1, 0)[2]; g.cyl(RIB, cx, cy, top-.02, Rs*sin(th0/Q)*1.02, .55, 24, r2=.5)
    # glass wall with four garden doors
    n = 40; step = 2*pi/n; doorsat = {10: 'garden_n', 38: 'garden_e', 33: 'garden_s', 22: 'garden_w'}; zt = ZS-.05
    for k in range(n):
        a0, a1 = step*(k-.5), step*(k+.5); p, q = (cx+RP*cos(a0), cy+RP*sin(a0)), (cx+RP*cos(a1), cy+RP*sin(a1))
        if k in doorsat:
            L = hypot(q[0]-p[0], q[1]-p[1]); portal(m, g, p, q, Z4, zt-Z4, 1, {0: 'lr'}, dh=2.6, name=doorsat[k]); a = step*k; way(m, *[(cx+R*cos(a), cy+R*sin(a), Z4) for R in (20.6, 18.2, 16.2)])
        else:
            g.quad(GLASS, (*p, Z4+.1), (*q, Z4+.1), (*q, zt), (*p, zt)); mx, my = (p[0]+q[0])/2, (p[1]+q[1])/2; g.box(FRAME, *p, Z4, .09, .16, zt-Z4, a0, 'nsew'); g.box(FRAME, mx, my, Z4, .06, 2.72, .12, step*k, 'ewt'); g.box(FRAME, mx, my, Z4+2.6, .08, 2.72, .10, step*k, 'ewtb'); m.cwall(mx, my, Z4, .12, 2.72, zt-Z4, step*k)
    from azrieli_doors import way as _w
    for i in range(12): a = 2*pi*(i+.5)/12; g.cyl(plain(2, (150, 158, 170)), cx+18.55*cos(a), cy+18.55*sin(a), Z4, .16, ZS-Z4, 8, top=False); m.cprism(circle(cx+18.55*cos(a), cy+18.55*sin(a), .17, 6), Z4, ZS)
    # cafe inside, looking over the opening
    kiosk(m, cx+13.9*cos(rad(205)), cy+13.9*sin(rad(205)), rad(115), 'gag', 'קפה גג העולם', 'Rooftop Cafe', 'cafe', 4, '#2f5a3f', '#f7e3c8', WOODM, 'pastry', 3.6, 2.2)
    for a in (150, 165, 180, 236, 252): x, y = cx+13.9*cos(rad(a)), cy+13.9*sin(rad(a)); seat4(m, gi, r, x, y, rad(a), Z4, '#f1f1ee' if a % 2 else '#e8743b')
    for a in (30, 62, 118, 285, 320):
        with m.at(cx+14.6*cos(rad(a)), cy+14.6*sin(rad(a)), Z4, rad(a+90)): planter(gi, r, 0, 0, 0, 2.4, .7, .5, P('#dcd6ca'), .5, 10); bench(gi, 0, -.75, -pi/2, 2.2)
    m.floors.append((circle(cx, cy, RP, 32).difference(VOID[4]), Z4))
from azrieli_doors import way
def marquee(m, g):
    """long white event tent on the lawn"""
    x0, x1, y0, y1, n = 532.4, 541.0, 203.0, 266.0, 12; hw, hr = 2.9, 4.4; xm = (x0+x1)/2
    for i in range(n):
        a, b = y0+(y1-y0)*i/n+.02, y0+(y1-y0)*(i+1)/n-.02; g.quad(FABRIC, (xm, a, Z4+hr), (xm, b, Z4+hr), (x0, b, Z4+hw), (x0, a, Z4+hw)); g.quad(FABRIC, (x1, a, Z4+hw), (x1, b, Z4+hw), (xm, b, Z4+hr), (xm, a, Z4+hr)); g.quad(FABRIC, (x0, a, Z4+hw-.35), (x0, a, Z4+hw), (x0, b, Z4+hw), (x0, b, Z4+hw-.35)); g.quad(FABRIC, (x1, b, Z4+hw-.35), (x1, b, Z4+hw), (x1, a, Z4+hw), (x1, a, Z4+hw-.35))
        if i % 3 != 1: g.quad(glass((190, 205, 208)), (x1-.05, a+.1, Z4+.1), (x1-.05, b-.1, Z4+.1), (x1-.05, b-.1, Z4+hw-.35), (x1-.05, a+.1, Z4+hw-.35)); m.cwall(x1-.05, (a+b)/2, Z4, .1, b-a, 2.6)
        g.quad(FABRIC.k(.93), (x0+.05, b-.05, Z4+.05), (x0+.05, a+.05, Z4+.05), (x0+.05, a+.05, Z4+hw-.35), (x0+.05, b-.05, Z4+hw-.35)); m.cwall(x0+.05, (a+b)/2, Z4, .1, b-a, 2.6)
    for i in range(n+1):
        y = min(max(y0+(y1-y0)*i/n, y0+.06), y1-.06)
        for x in (x0, x1): g.box(INOX, x, y, Z4, .11, .11, hw, faces='nsew')
        for a, b in (((x0, y, Z4+hw-.05), (xm, y, Z4+hr-.06)), ((xm, y, Z4+hr-.06), (x1, y, Z4+hw-.05))): g.beam(INOX, a, b, .08, .12, caps=False)
    for y, s in ((y0, 1), (y1, -1)): V = [(x0, y, Z4+hw), (x1, y, Z4+hw), (xm, y, Z4+hr)]; g.tri(FABRIC, *(V if s > 0 else (V[1], V[0], V[2]))); g.quad(FABRIC.k(.95), (x0, y, Z4+hw-.4), (x1, y, Z4+hw-.4), (x1, y, Z4+hw), (x0, y, Z4+hw))
    g.flat(world(12, (190, 180, 170)), sbox(x0, y0, x1, y1), Z4+.03); r = rng('marq'); [g.quad(LED, (xm-.5, y+.06, Z4+hr-.2), (xm+.5, y+.06, Z4+hr-.2), (xm+.5, y-.06, Z4+hr-.2), (xm-.5, y-.06, Z4+hr-.2), (0, 0, -1)) for y in np.arange(y0+2.6, y1, 5.25)]
    for i in range(9):
        y = y0+6+6.4*i
        for x in (534.6, 538.4): g.cyl(P('#f4f2ee', 0), x, y, Z4+.72, .85, .04, 12); g.lathe(P('#f4f2ee', 0), x, y, [(.80, .12), (.86, .74)], 12, Z4); m.cprism(circle(x, y, .85, 8), Z4, Z4+.76)
def plantring(m, g):
    """white curved ring that hides the cooling plant above the round hall"""
    x, y = 547.0, 281.8; g.lathe(plain(1, (226, 230, 236)), x, y, [(16.0, 0), (16.05, 1.6), (15.75, 2.5), (15.0, 3.1), (13.9, 3.3), (12.9, 3.1), (12.2, 2.6), (11.95, 1.9), (11.9, 0)], 48, Z4); c = circle(x, y, 16.05, 28); m.cprism(c, Z4-.05, Z4+3.2); g.flat(GRAVELG, circle(x, y, 11.95, 32), Z4+.03); PIPE = plain(2, (206, 208, 206)); r = rng('plant')
    for i in range(16): a = 2*pi*i/16; g.box(GAPR, x+16.06*cos(a), y+16.06*sin(a), Z4+.1, .04, .05, 1.5, a, 'e') if False else None
    g.box(world(9, (222, 206, 180)), x-1.4, y, Z4, 6.4, 11.4, 3.6, faces='nsewt', top=world(10, (214, 200, 180))); g.box(world(9, (222, 206, 180)), x-.4, y+8., Z4, 3.6, 4.4, 2.6, faces='nsewt')
    for u, v in ((4.6, 3.6), (4.6, -1.), (4.6, -5.6), (-7., -3.), (-7., 2.)):
        g.box(plain(1, (196, 198, 194)), x+u, y+v, Z4+.3, 2.2, 3.8, 1.9, faces='nsewt'); [g.cyl(DARKT, x+u+a, y+v+b, Z4+2.2, .44, .05, 10) for a in (-.5, .5) for b in (-1.2, 0, 1.2)]
    for k in range(5): a = .45+.18*k; R = 11.2-.32*k; g.pipe(PIPE, [(x+R*cos(t), y+R*sin(t), Z4+.75+.3*(k % 2)) for t in np.linspace(a, a+4.6, 26)], .11, 6)
    for k in range(6): X = x-3.+1.*k; g.pipe(PIPE, [(X, y-5.9, Z4+.9), (X, y-9.6+.2*k, Z4+.9), (X, y-9.6+.2*k, Z4+.2)], .10, 6)
def court(m, g):
    """small ball court: blue field, red key and centre circle, white lines, mesh fence"""
    B, Rd, Wh = P('#2f66b8', 0), P('#c2452d', 0), P('#f4f4f0', 0)
    with m.at(490.1, 144.7, Z4, rad(14.8)):
        W, D = 14.2, 12.2; g.flat(P('#2a3a52', 0), sbox(-W/2-1.2, -D/2-1.2, W/2+1.2, D/2+1.2).difference(sbox(-W/2, -D/2, W/2, D/2)), .03); key = sbox(-2.4, -D/2, 2.4, -D/2+5.6); arc_ = Point(0, D/2).buffer(1.8, 12).intersection(sbox(-W/2, -D/2, W/2, D/2)); g.flat(B, sbox(-W/2, -D/2, W/2, D/2).difference(key).difference(arc_), .03); g.flat(Rd, key.union(arc_), .03)
        ln = lambda a, b, w=.07: g.flat(Wh, LineString([a, b]).buffer(w/2, cap_style='square'), .052); e = .25
        for a, b in (((-W/2+e, -D/2+e), (W/2-e, -D/2+e)), ((W/2-e, -D/2+e), (W/2-e, D/2-e)), ((W/2-e, D/2-e), (-W/2+e, D/2-e)), ((-W/2+e, D/2-e), (-W/2+e, -D/2+e)), ((-2.4, -D/2+5.6), (2.4, -D/2+5.6)), ((-2.4, -D/2+.3), (-2.4, -D/2+5.55)), ((2.4, -D/2+.3), (2.4, -D/2+5.55))): ln(a, b)
        for c, R, a0, a1 in (((0, -D/2+5.6), 1.8, 0, pi), ((0, -D/2+1.6), 6.0, .06, pi-.06), ((0, D/2-.25), 1.8, pi, 2*pi)): g.flat(Wh, LineString([(c[0]+R*cos(t), c[1]+R*sin(t)) for t in np.linspace(a0, a1, 22)]).buffer(.035, cap_style='flat').intersection(sbox(-W/2+.2, -D/2+.2, W/2-.2, D/2-.2)), .054)
        F = [(-W/2-1.1, -D/2-1.1), (W/2+1.1, -D/2-1.1), (W/2+1.1, D/2+1.1), (-W/2-1.1, D/2+1.1)]
        for i in range(4):
            a, b = F[i], F[(i+1) % 4]; gap = i == 0
            for p, q in ((a, lerp(a, b, .42)), (lerp(a, b, .52), b)) if gap else ((a, b),): g.railing([p, q], 0, 'mesh', 3.2, post=2.7, metal=plain(2, (60, 84, 74)))
        g.box(DARKT, 0, -D/2-.75, 0, .16, .16, 3.0, faces='nsew'); g.beam(DARKT, (0, -D/2-.75, 2.9), (0, -D/2+.35, 3.2), .12, .12); g.box(WHITEM, 0, -D/2+.42, 2.75, 1.8, .05, 1.05); g.box(P('#c2452d'), 0, -D/2+.455, 2.9, .6, .02, .45, faces='n'); g.pipe(P('#e8743b', 1), [(.23*cos(2*pi*k/12), -D/2+.72+.23*sin(2*pi*k/12), 3.0) for k in range(12)], .018, 5, closed=True); m.cbox(0, -D/2-.75, 0, .3, .3, 3.); [m.spot('stand', x, y, 0, a) for x, y, a in ((-3., 1., -1.), (2.6, 2.2, -2.), (0.5, -1.5, -pi/2))]
        for sx in (-1, 1): g.box(DARKT, sx*(W/2+.6), D/2+.3, 0, .12, .12, 5.2, faces='nsew'); g.box(DARKT, sx*(W/2+.45), D/2+.2, 5.2, .5, .3, .12); g.quad(glow((230, 240, 255)), (sx*(W/2+.45)-.2, D/2+.32, 5.19), (sx*(W/2+.45)+.2, D/2+.32, 5.19), (sx*(W/2+.45)+.2, D/2+.08, 5.19), (sx*(W/2+.45)-.2, D/2+.08, 5.19), (0, 0, -1))
def theatre(m, g):
    """open-air theatre: rising rows of seats, curved back wall, stage with two pointed sails"""
    a = math.atan2(149.6-143.2, 571.6-583.4); r = rng('amph'); SEAT = P('#31404d', 1)
    with m.at(581.9, 143.7, Z4, a-pi/2):                      # y looks to the stage, rows along x
        n = 12; w = 19.5
        for i in range(n):
            y = 4.3-.86*i; h = .17*i; ww = w-(.16*max(0, i-7)**2); g.box(world(8, (226, 214, 190)), 0, y-.43, -.02, ww, .86, h+.02, faces='nsewt' if i else 't') if h else None
            for s in (-1, 1):
                q = ww/2-.6; c = s*(q/2+.35); L = q-.7; g.box(SEAT, c, y-.50, h+.38, L, .42, .06, faces='nsewt'); g.box(SEAT, c, y-.72, h+.44, L, .05, .36, faces='nset'); g.box(DINOX, c, y-.5, h, L-.3, .10, .38, faces='ns'); m.cbox(c, y-.55, h, L, .46, .5); [m.spot('seat', c+u, y-.45, h+.45, pi/2) for u in ((-3., 2.) if i % 3 == 1 else ())]
        m.cramp((0, 4.8, 0), (0, 4.3-.86*n, .17*n), w); H_ = .17*n; g.box(world(8, (226, 214, 190)), 0, -.86*n+4.3-.65, -.02, w-3, 1.3, H_, faces='nsewt'); m.cprism(sbox(-w/2+1.5, 4.3-.86*n-1.3, w/2-1.5, 4.3-.86*n), 0, H_)
        W_ = [(w/2*1.06*sin(t), 4.3-.86*n*.55-(.86*n*.55+2.0)*cos(t)) for t in np.linspace(-1.62, 1.62, 25)]; g.sweep(PLASTW, W_[::-1], [(0, 0), (0, H_+1.5)], smooth=True); g.sweep(PLASTW, W_, [(.25, 0), (.25, H_+1.5), (0, H_+1.5)], smooth=True); [m.cquad((*p, 0), (*q, 0), (*q, H_+1.5), (*p, H_+1.5)) for p, q in zip(W_[:-1], W_[1:])]
        st = Polygon([(-8, 6.4), (8, 6.4), (5.5, 11.6), (0, 13.), (-5.5, 11.6)]); g.prism(world(12, (110, 100, 92)), st, -.02, .55, bottom=False); m.cprism(st, 0, .55); m.spot('stage', 0, 9., .55, -pi/2); m.spot('stage', 2.2, 8.6, .55, -pi/2)
        for s in (-1, 1):                                      # sails
            P0, P1, P2, P3 = (s*3.4, 12.6, 4.6), (s*9.6, 9.4, 3.1), (s*8.6, 14.6, 5.6), (s*4.6, 15.4, 3.4); C = (s*6.6, 12.8, 3.7); [g.tri(FABRIC if k % 2 else P('#3a4658', 0), *(t if s < 0 else (t[0], t[2], t[1]))) for k, t in enumerate(((C, P0, P1), (C, P1, P2), (C, P2, P3), (C, P3, P0)))]
            for p in (P0, P1, P2, P3): g.tube(INOX, (p[0]*1.02, p[1]+(.3 if p[1] > 12 else -.2), 0), p, .06, 6); m.cprism(circle(p[0]*1.02, p[1]+(.3 if p[1] > 12 else -.2), .08, 6), 0, 2.5)
        for x in (-6, -2, 2, 6): g.box(BLK, x, 6.8, .56, .34, .22, .2); g.quad(glow((255, 226, 180)), (x+.13, 6.92, .60), (x-.13, 6.92, .60), (x-.13, 6.92, .74), (x+.13, 6.92, .74), (0, 1, 0))
PLASTW = world(9, (240, 226, 200)); GAPR = plain(0, (40, 42, 46))
def picnic(m, g, r, x, y):
    """round white table with four stools"""
    with m.at(x, y, Z4, r.uniform(0, 1.5)):
        g.cyl(WHITEM, 0, 0, .70, .55, .05, 12, bottom=True); g.cyl(WHITEM, 0, 0, 0, .07, .70, 6, top=False); m.cprism(circle(0, 0, .5, 8), 0, .75)
        for k in range(4): a = pi/2*k; X, Y = 1.02*cos(a), 1.02*sin(a); g.cyl(WHITEM, X, Y, .40, .21, .05, 8, bottom=True); g.beam(WHITEM, (0, 0, .30), (X, Y, .38), .06, .05, caps=False); m.spot('seat', X, Y, .45, a+pi); m.cbox(X, Y, 0, .34, .34, .45)
def lamp(m, g, x, y, h=3.6):
    g.cyl(DARKT, x, y, Z4, .05, h, 6, top=False); g.cyl(DARKT, x, y, Z4+h, .24, .06, 10); g.poly(glow((255, 226, 176)), [(x+.19*cos(-2*pi*j/10), y+.19*sin(-2*pi*j/10), Z4+h-.012) for j in range(10)], (0, 0, -1)); m.cprism(circle(x, y, .07, 5), Z4, Z4+2.4)
def garden(m, g):
    r = rng('garden'); W_in = lambda P_, d: off(P_, d); tr = lambda *L: [(x, y, k, s) for x, y, k, s in L]
    beds = [bed(m, g, [(524.4, 206.), (528., 206.5), (529.6, 212), (528., 219), (530.2, 227), (528.8, 235), (530.6, 245), (531., 255), (529., 262), (524.4, 263)], r, tr((526.6, 210, 6, .9), (527.2, 217, 0, .52), (527., 226, 6, 1.), (527.4, 233.5, 0, .55), (527.6, 242, 11, .62), (528., 250, 0, .6), (527.2, 258, 6, 1.05))),
            bed(m, g, [(524.4, 267), (529.8, 267.5), (528.2, 274), (528.4, 281), (524.4, 282)], r, tr((526.6, 270, 6, .95), (526.4, 278, 0, .5))),
            bed(m, g, [(524.4, 285), (530.6, 286), (530.8, 292), (534.6, 298.4), (540.4, 301.4), (539.6, 305.6), (533, 304.4), (526, 301.8), (524.4, 301)], r, tr((527, 289, 0, .62), (527.6, 295.5, 4, .72), (531.6, 299.6, 0, .55), (536.6, 302.4, 6, 1.05))),
            bed(m, g, [(553., 301.2), (559., 298.2), (563.4, 292.6), (565., 286.), (570.2, 286), (570.2, 299), (565, 302), (554.4, 305.4)], r, tr((557.4, 301.6, 6, 1.), (563.2, 298.4, 0, .6), (567.4, 293, 11, .6), (567.6, 288.4, 6, .9))),
            bed(m, g, [(564.6, 266), (567.6, 264.2), (570.2, 264.), (570.2, 282.6), (566.6, 282.6), (563.6, 274)], r, tr((567.2, 269, 0, .5), (567., 278, 6, 1.0))),
            bed(m, g, [(561.6, 254.5), (562.2, 244.), (566.2, 238.4), (567.4, 246.), (567.2, 258.), (564., 260.)], r, tr((564.6, 243.6, 6, .9), (564.6, 253., 0, .55))),
            bed(m, g, [(495.5, 158.6), (505., 158.8), (516., 160.4), (524.6, 162.6), (521.6, 158.), (510., 152.6), (500., 151.6)], r, tr((500.5, 155.2, 0, .6), (508.4, 156.8, 6, 1.1), (516.4, 158.6, 0, .52))),
            bed(m, g, [(592.6, 163.4), (603.4, 163.4), (603.4, 150.), (601.6, 143.), (599.2, 146.5), (600.6, 155.), (598.6, 160.4)], r, tr((601.4, 160.6, 6, 1.), (602., 152., 0, .5), (600.8, 147., 6, .85))),
            bed(m, g, [(566.4, 163.6), (577., 161.8), (584.6, 157.8), (584., 156.4), (575.6, 159.6), (566.6, 160.4)], r, tr((571.4, 161.6, 6, .8), (580.4, 158.8, 6, .75)))]
    for P_, w, h in ((W_WALL[::-1][:], .0, 0),): pass
    # greenery along the walls, visible from the street
    for path, a, b, w, h in ((N_ARC, 2., length(N_ARC)-2, 1.2, 1.9), (NW_WALL, 1., 37.5, 1.3, 2.0), (CONCAVE, .4, 13.6, 1.2, 1.9), (SW_ARC, 1., length(SW_ARC), 1.5, 2.2), (S_WALL, 0., 28.6, 1.4, 2.1), (SE_WALL[1:], 1., 37., .9, 1.6), (SE_ARC, 6., length(SE_ARC)-1, 1.2, 1.9), (E2_WALL, 1., 24.5, 1.3, 2.0)):
        q = off(part(path, a, b), .62); hedge(g, q, w, h, r); inner = off(part(path, a, b), .62+w+.1); g.sweep(KERB, inner, [(0, Z4+.34), (-.2, Z4+.34), (-.2, Z4)], smooth=False) if False else None
        m.cprism(Polygon(off(part(path, a, b), .4)+off(part(path, a, b), .62+w)[::-1]).buffer(0), Z4, Z4+h*.8)
    c = [((CUBE[(i)][0]), CUBE[i][1]) for i in (3, 2)]
    for a, b, k in ((CUBE[2], CUBE[3], (1.5, 15.5)), (CUBE[3], CUBE[0], (1.5, 15.5))): p, q = lerp(a, b, k[0]/17), lerp(a, b, k[1]/17); n = ((b[1]-a[1])/17., -(b[0]-a[0])/17.); p, q = (p[0]+n[0]*.45, p[1]+n[1]*.45), (q[0]+n[0]*.45, q[1]+n[1]*.45); hedge(g, [q, p], 1.6, 1.9, r); m.cprism(Polygon([p, q, (q[0]+n[0]*1.6, q[1]+n[1]*1.6), (p[0]+n[0]*1.6, p[1]+n[1]*1.6)]), Z4, Z4+1.6)
    # south-west terrace: big umbrella, rubber play circle, yellow kiosk
    x, y = 474.6, 142.9; g.cyl(GREYP, x, y, Z4, 3.7, .12, 24); [g.tri(FABRIC if k % 2 else FABRIC.k(.94), (x, y, Z4+4.6), (x+3.6*cos(rad(35+90*k)), y+3.6*sin(rad(35+90*k)), Z4+2.7), (x+3.6*cos(rad(125+90*k)), y+3.6*sin(rad(125+90*k)), Z4+2.7)) for k in range(4)]; [(g.cyl(INOX, x+3.4*cos(rad(35+90*k)), y+3.4*sin(rad(35+90*k)), Z4, .05, 2.75, 6, top=False), m.cprism(circle(x+3.4*cos(rad(35+90*k)), y+3.4*sin(rad(35+90*k)), .07, 5), Z4, Z4+2.5)) for k in range(4)]; m.cprism(circle(x, y, 3.7, 16), Z4, Z4+.12); picnic(m, g, r, x-1.2, y); picnic(m, g, r, x+1.3, y+.4)
    g.cyl(P('#7a3f33', 0), 473.6, 103.2, Z4, 3.2, .03, 28); [g.loft(P(c), [(473.6+a, 103.2+b, Z4+.02, .5, .5), (473.6+a, 103.2+b, Z4+.45, .42, .42), (473.6+a, 103.2+b, Z4+.62, .1, .1)], 10) for a, b, c in ((-1.4, .8, '#f2b632'), (.9, 1.3, '#5bb0d8'), (.6, -1.4, '#7cc27a'))]
    with m.at(484.1, 101.6, Z4, rad(22)):
        Y = P('#e9bd35', 0); g.box(Y, 0, 0, 0, 6.4, 2.6, 2.7, faces='nsewt', top=world(10, (230, 214, 170)), solid=True); g.box(Y.k(1.05), 0, .2, 2.72, 7.0, 3.6, .14); g.quad(BLK, (2.4, 1.312, 1.0), (-2.4, 1.312, 1.0), (-2.4, 1.312, 2.2), (2.4, 1.312, 2.2)); g.box(WHITEM, 0, 1.5, .98, 5., .4, .05); board(m, g, 0, 1.42, 2.44, pi/2, 3.6, .42, 'קיוסק הגג', 'Roof Kiosk', (122, 63, 51), (255, 236, 190), 'roofkiosk'); m.spot('stand', -1., 2.3, 0, -pi/2)
    for x, y in ((478.6, 118.), (483., 112.), (480.8, 106.6), (477.4, 134.5)): picnic(m, g, r, x, y)
    # south-east lawn
    for x, y in ((545.2, 141.), (556.4, 141.6), (561.3, 137.4), (564.3, 130.7), (571.5, 126.6), (583., 121.4), (549., 192.+9), (556.8, 232.), (556.2, 254.), (552., 268.), (533., 188.), (536.6, 178.4+4)): picnic(m, g, r, x, y)
    for x, y, a in ((546.1, 134., .5), (556.3, 130.8, -.4), (570.6, 124., -.5), (589., 124.4, .6), (558.6, 224., 1.5), (558., 240., 1.6), (531.8, 172.6-1, .3)): 
        with m.at(x, y, Z4, 0.): bench(g, 0, 0, a, 2.0)
    with m.at(551.7, 138.3, Z4, rad(65)): [g.box(DARKT, a*2.8, b*1.4, 0, .14, .14, 2.6, faces='nsew') for a in (-1, 1) for b in (-1, 1)]; [m.cprism(rect(a*2.8, b*1.4, .16, .16), 0, 2.6) for a in (-1, 1) for b in (-1, 1)]; [g.box(DARKT, a*2.8, 0, 2.6, .14, 3.1, .16) for a in (-1, 1)]; [g.box(DARKT, 0, -1.5+.3*k, 2.77, 6.2, .06, .14, faces='nstb') for k in range(11)]; bench(g, 0, -1.0, pi/2, 2.4); bench(g, 0, 1.0, -pi/2, 2.4)
    # white canopies towards the square tower
    for q in ([(552.8, 187.6), (558.7, 190.4), (565.1, 180.2), (559.4, 177.0)], [(563.4, 176.6), (566.6, 178.2), (570., 172.9), (566.4, 170.6)]):
        n = 6; a, b, c, d = q; f = lambda u, v: (*lerp(lerp(a, b, u), lerp(d, c, u), v), Z4+3.0+.85*sin(pi*u)); [g.quad(FABRIC, f(i/n, 0), f(i/n, 1), f((i+1)/n, 1), f((i+1)/n, 0)) for i in range(n)]; [(g.cyl(INOX, *p, Z4, .07, 3.0, 6, top=False), m.cprism(circle(*p, .08, 5), Z4, Z4+2.6)) for p in q]; g.poly(FABRIC, [f(i/n, 0) for i in range(n+1)]); g.poly(FABRIC, [f(i/n, 1) for i in range(n, -1, -1)])
    # three-sided tower over the east entrance
    A, B, C = (568.2, 247.05), E_WALL[2], (568.2, 261.65); vol = Polygon([A, B, C]).buffer(-.07, join_style='mitre'); g.prism(plain(1, (214, 217, 222)), vol, Z4, 20.9, top=world(10, (214, 210, 202)), bottom=False); m.cprism(vol, Z4, 20.9); g.sweep(WHITEM, ring(vol), [(.10, 20.75), (.10, 21.1), (-.4, 21.1), (-.4, 20.9)], True, False); g.box(P('#cfd3d6'), 571., 254.4, 20.9, 1.6, 1.6, 1.1, faces='nsewt')
    for x, y in ((526.3, 265.2), (531.4, 270.), (531.6, 200.), (543.6, 198.6), (561., 262.4), (556., 217.), (553.6, 236.5), (541.8, 174.8+5), (566.6, 146.4), (575.6, 129.6), (560.4, 127.4), (546.4, 133.), (587.4, 160.2), (489., 111.6), (478.4, 126.4), (471.4, 136.4), (483.6, 137.2), (497., 149.6), (513.4, 163.6), (596.4, 141.)): lamp(m, g, x, y)
def roof(m):
    g = m.group('roof', far=320); f = m.group('roof_far', near=320); r = rng('roof'); PAV = circle(cx, cy, RP, 48); base = azrieli_plan.ROOF.difference(TRI)
    stars = [(547., q.centroid.y) for q in NV]+[q.centroid.coords[0] for q in SV]; hole = unary_union([circle(x, y, 6.14, 28) for x, y in stars]+[PAV])
    pathW = Polygon(part(W_WALL, 0, length(W_WALL))+off(W_WALL, 2.9)[::-1]).buffer(0); pathE = Polygon([E_WALL[0], (570.4, 210.), (570.4, 303.4), E_WALL[4]]).buffer(0); plaza = circle(cx, cy, 24.5, 40); sw_ = Polygon([(462, 128), (470, 152), (482.6, 153.), (483.4, 133.5), (492., 128.8), (491.05, 114.55), (506, 106.), (478, 88), (456, 96)])
    path = unary_union([pathW, pathE, plaza]).intersection(base).difference(hole); sand = sw_.intersection(base).difference(hole).difference(path); se_ = Polygon([(566., 171.), (610., 171.), (610., 140.), (598., 132.), (592.4, 137.4), (590., 131.5), (572., 137.), (564.6, 152.)]).intersection(base).difference(hole).difference(path)
    lawn = base.difference(hole).difference(unary_union([path, sand, se_])); g.flat(HERR, path, Z4); g.flat(SAND, sand, Z4); g.flat(GREYP, se_, Z4); g.flat(LAWN, lawn, Z4)
    m.cflat(base.difference(unary_union([PAV]+[circle(x, y, 6.1, 12) for x, y in stars])), Z4); gi = lambda x, y: gat(m, x, y, 3)
    for p in stars: skylight(m, g, gi(*p), p, r)
    pavilion(m, g); garden(m, g); marquee(m, g); plantring(m, g); court(m, g); theatre(m, g); m.zone('roof', 455, 85, Z4-.1, 608, 310, Z4+12, False, 'garden')
    # seen from far away
    f.flat(plain(0, (120, 116, 104)), path.union(sand).union(se_), Z4); f.flat(plain(0, (34, 58, 40)), lawn, Z4); f.lathe(plain(1, (226, 230, 236)), 547., 281.8, [(16., 0), (16., 2.2), (14., 3.3), (11.9, 2.2), (11.9, 0)], 20, Z4); f.prism(FABRIC, sbox(532.4, 203., 541., 266.), Z4, Z4+3.4, bottom=False); f.prism(WHITEM, circle(cx, cy, RO, 24), ZS, ZS+.8); f.lathe(plain(4, (60, 84, 100)), cx, cy, [(RD, 0), (RD*.8, 3.), (RD*.45, 5.2), (0.01, 6.1)], 24, ZS+.8); f.cyl(plain(4, (50, 60, 66)), cx, cy, Z4, RP, ZS-Z4, 20, top=False); [f.cyl(plain(4, (60, 84, 100)), x, y, Z4, 5.2, 3.6, 8, r2=.1) for x, y in stars]
    for path, a, b in ((NW_WALL, 1., 37.5), (SW_ARC, 1., length(SW_ARC)), (S_WALL, 0., 28.6), (SE_ARC, 6., length(SE_ARC)-1)): q = off(part(path, a, b), .62); f.prism(LEAF[0], Polygon(q+off(q, 1.4)[::-1]).buffer(0), Z4, Z4+1.8, bottom=False)
