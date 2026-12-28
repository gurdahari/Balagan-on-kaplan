"""Pedestrian bridge over Begin Road (two white steel arches that open like a wishbone, hung deck, oval stair well, round lifts, spiral stair) and the covered bridge to HaShalom station."""
from azrieli_plan import *
import numpy as np
TUBE = plain(1, (214, 219, 222)); DECKTOP = world(1, (150, 152, 158)); UNDER = plain(1, (92, 98, 104)); CONC = world(8, (222, 218, 210)); RAIL = plain(2, (168, 174, 180))
N_EDGE = [(521.3, 249.2), (517.6, 250.95), (510.3, 254.75), (508.0, 256.0), (499.7, 260.65), (493.8, 264.15), (487.4, 268.0), (470.2, 278.15), (450.0, 289.75), (446.5, 293.0), (443.0, 296.0), (440.5, 297.75), (436.0, 299.05), (431.0, 300.25), (426.0, 301.3)]
S_EDGE = [(521.3, 242.6), (518.4, 243.85), (504.8, 250.55), (497.5, 254.45), (490.0, 258.75), (470.0, 270.0), (450.0, 280.55), (441.0, 285.05), (436.0, 287.05), (431.5, 290.85), (428.8, 293.85), (425.2, 298.3)]
DECK_P = Polygon(N_EDGE+S_EDGE[::-1]); HOLE_C = (438.5, 291.9); HA = rad(147.)
WLIFT = (424.0, 300.0); ELIFT = (516.9, 265.4); SPIRAL = (512.6, 268.9); BRANCH = ((509.15, 255.3), (514.9, 264.6))
def well():
    c, s = cos(HA), sin(HA); return Polygon([(HOLE_C[0]+c*u-s*v, HOLE_C[1]+s*u+c*v) for u, v in [(-5.3, -3.35), (-5.3, 3.35), (-2, 3.75), (2, 3.7), (5, 3.0), (7.2, 1.7), (8.1, 0), (7.2, -1.7), (5, -3.0), (2, -3.7), (-2, -3.75)]]).buffer(0)
def spline(P, n):
    """smooth curve through points (Catmull-Rom)"""
    P = [np.array(p, float) for p in P]; P = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out = []
    for i in range(1, len(P)-2):
        for k in range(n): t = k/n; a, b, c, d = P[i-1], P[i], P[i+1], P[i+2]; out.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return out+[tuple(P[-2])]
def lift_tower(m, g, x, y, z0, z1, door0, door1, r=1.5):
    """round lift: concrete drum with a glass front and a white ring on top; doors look along door0 (below) and door1 (above)"""
    seg = 20; g.cyl(CONC, x, y, z0-.4, r, z1+3.0-z0+.4, seg, top=False, cell=2.6); g.cyl(WHITE, x, y, z1+3.0, r+.18, .42, seg); g.cyl(plain(1, (150, 146, 138)), x, y, z1+3.42, r-.25, .06, seg); m.cprism(circle(x, y, r, 12), z0-.4, z1+3.2)
    N = []
    for z, a in ((z0, door0), (z1, door1)):
        with m.at(x, y, z, a):
            d = r*.985; g.box(STEEL, d, 0, 0, .16, 1.5, 2.35, faces='ewntsb'); g.quad(plain(2, (130, 134, 140)), (d+.09, -.52, .02), (d+.09, -.01, .02), (d+.09, -.01, 2.1), (d+.09, -.52, 2.1)); g.quad(plain(2, (130, 134, 140)), (d+.09, .01, .02), (d+.09, .52, .02), (d+.09, .52, 2.1), (d+.09, .01, 2.1)); g.quad(glow((255, 190, 90)), (d+.09, -.12, 2.17), (d+.09, .12, 2.17), (d+.09, .12, 2.28), (d+.09, -.12, 2.28)); g.box(BLACK, d+.06, .64, 1.0, .06, .10, .2); N.append(m.node(d+.7, 0, 0))
    a, b = m.nodes[N[0]], m.nodes[N[1]]; m.spot('lift', *a, door0+pi, to=b); m.spot('lift', *b, door1+pi, to=a); return N
def west(m):
    g = m.group('bridge', far=420); hole = well(); D = L2; deck = DECK_P.difference(hole)
    g.flat(DECKTOP, deck, D, cell=9.); g.flat(UNDER, DECK_P.difference(hole).buffer(-.55), D-.92, up=False); m.cflat(deck, D); m.cflat(deck.buffer(-.55), D-.92)
    # edge beam: steel channel with a light gutter line, and the inclined fascia below
    rim = [N_EDGE[::-1], S_EDGE]                      # outside on the right
    for e in (N_EDGE, S_EDGE[::-1]):
        P = e; g.sweep(TUBE, P, [(-.55, D-.92), (.02, D-.36), (.10, D-.34), (.10, D+.12), (-.10, D+.12), (-.10, D)], smooth=True); g.sweep(glow((190, 214, 255)), P, [(.105, D-.10), (.105, D-.04)])
    for a, b in ((N_EDGE[-1], S_EDGE[-1]),): g.sweep(TUBE, [a, b], [(-.55, D-.92), (.02, D-.36), (.10, D-.34), (.10, D+.12), (-.10, D+.12), (-.10, D)])
    H = ring(hole); g.sweep(TUBE, H[::-1], [(0, D-.92), (0, D+.10), (-.22, D+.10), (-.22, D)], True, smooth=True)
    # cross beams under the deck
    for k in range(1, 33):
        t = k/33; p, q = _on(N_EDGE, t), _on(S_EDGE, t)
        if LineString([p, q]).intersects(hole): continue
        g.beam(UNDER, (*lerp(p, q, .03), D-1.02), (*lerp(p, q, .97), D-1.02), .16, .34)
    # railings: leave the branch walkway and the mall door open
    def cutrail(path, gaps):
        L = 0.; seg = []; cum = [0.]
        for a, b in zip(path[:-1], path[1:]): cum.append(cum[-1]+hypot(b[0]-a[0], b[1]-a[1]))
        lo = 0.
        for g0, g1 in gaps+[(cum[-1], cum[-1])]:
            if g0-lo > .3: seg.append((lo, g0))
            lo = g1
        for s0, s1 in seg: yield _part(path, cum, s0, s1)
    s_n = lambda p: LineString(N_EDGE).project(Point(p))
    for P in cutrail(N_EDGE, [(s_n((510.3, 254.75)), s_n((508.0, 256.0)))]): g.railing(P, D+.10, 'tube', 1.12, metal=RAIL, post=2.2)
    g.railing(S_EDGE, D+.10, 'tube', 1.12, metal=RAIL, post=2.2)
    h2 = [p for p in H]; i0 = [i for i in range(len(h2)) if _east(h2[i]) and _east(h2[(i+1) % len(h2)])][0]; open_ = h2[i0+1:]+h2[:i0+1]
    g.railing(open_, D+.10, 'tube', 1.12, metal=RAIL, post=2.)
    # ---- arches
    zN = [(434.0, 304.4, 1.0), (440.0, 298.6, 6.4), (446.0, 293.6, 10.3), (452.5, 288.2, 12.8), (460.0, 282.4, 13.9), (468.0, 276.8, 13.7), (476.0, 271.3, 12.2), (484.0, 266.2, 9.9), (490.0, 262.6, 7.8), (494.6, 260.3, 6.3)]
    zS = [(427.5, 292.2, .9), (434.0, 288.0, 6.0), (440.0, 284.2, 9.9), (448.0, 279.7, 12.9), (456.0, 275.8, 13.9), (464.0, 272.2, 13.8), (472.0, 268.6, 12.6), (480.0, 264.6, 10.7), (488.0, 261.0, 8.2), (494.3, 258.9, 6.2)]
    A, B = spline(zN, 5), spline(zS, 5)
    for C in (A, B):
        g.pipe(TUBE, C, .40, 12); 
        for i in range(3, len(C)-1, 3): p, q = np.array(C[i]), np.array(C[i+1]); t = (q-p)/np.linalg.norm(q-p); g.pipe(TUBE.k(.9), [tuple(p-t*.09), tuple(p+t*.09)], .47, 12, True)
        z = C[0]; gz = ground(z[0], z[1]); g.cyl(CONC, z[0], z[1], gz-.5, .95, 1.15, 14); m.cprism(circle(z[0], z[1], .9, 8), gz-.5, gz+.6)
        for p, q in zip(C[:6], C[1:7]):
            if p[2] < 4.: m.cprism(LineString([p[:2], q[:2]]).buffer(.4, quad_segs=2), min(p[2], q[2])-.4, max(p[2], q[2])+.4)
    n = len(A)
    for i in range(12, n-4, 2):                              # ribs between the arches, crossed by thin cables
        g.tube(TUBE, A[i], B[i], .115, 8)
        if i+2 < n-4: g.tube(STEEL, A[i], B[i+2], .022, 4); g.tube(STEEL, B[i], A[i+2], .022, 4)
    for C, E in ((A, N_EDGE), (B, S_EDGE)):                  # hangers to the edges of the deck
        for i in range(10, n-6, 2):
            p = C[i]; q = _near(E, p)
            if p[2] > D+1.6 and hypot(q[0]-p[0], q[1]-p[1]) < 6: g.tube(STEEL, p, (*q, D+.05), .022, 4)
    loop = spline([(446.6, 292.4, 10.6), (448.7, 289.6, 11.2), (450.0, 286.9, 11.5), (449.2, 284.2, 11.6), (446.4, 283.0, 11.4), (442.0, 283.7, 10.7), (438.2, 285.3, 9.2)], 5); g.pipe(TUBE, loop, .13, 8)
    for x, y, z, X, Y, Z in ((431.6, 301.1, D, 437.2, 301.4, 4.0), (434., 300.6, D, 438.4, 300.2, 5.0), (429.2, 294.4, D, 430.6, 290.2, 3.6), (430.6, 292.9, D, 432.1, 289.2, 4.6)): g.tube(TUBE, (x, y, z-.3), (X, Y, Z), .10, 8)
    # nose where both arches meet the deck, and the concrete fin below it
    nose = [(494.2, 258.5), (495.0, 257.95), (499.6, 256.0), (500.7, 256.15), (500.9, 256.9), (500.2, 257.6), (495.4, 260.75), (494.6, 261.0)]
    for z0, z1, k0, k1 in ((D, D+.55, 1., .96), (D+.55, D+1.05, .96, .62)):
        c = (496.6, 258.6); R0 = [lerp(c, p, k0) for p in nose]; R1 = [lerp(c, p, k1) for p in nose]
        for i in range(8): j = (i+1) % 8; g.quad(CONC, (*R0[i], z0), (*R0[j], z0), (*R1[j], z1), (*R1[i], z1))
    g.poly(CONC, [(*lerp((496.6, 258.6), p, .62), D+1.05) for p in nose], (0, 0, 1)); m.cprism(Polygon(nose), D, D+1.05)
    ax = rad(150.5); fin = [(-1.3, -.2), (-1.5, 1.6), (-2.3, 3.4), (-4.2, 5.0), (-6.4, D+1.7-.95)]; base = ground(500, 257)-.6
    with m.at(501.5, 256.6, base, ax):
        prof = [(1.4, 0.), (1.3, 1.6), (1.9, 3.2), (3.6, 4.9), (6.6, D-.95-base)]; W = .62
        for (a0, z0), (a1, z1) in zip(prof[:-1], prof[1:]):
            b0, b1 = -1.2-(z0/7)**2*1.4, -1.2-(z1/7)**2*1.4
            g.quad(CONC, (b0, -W, z0), (a0, -W, z0), (a1, -W, z1), (b1, -W, z1)); g.quad(CONC, (a0, W, z0), (b0, W, z0), (b1, W, z1), (a1, W, z1)); g.quad(CONC, (a0, -W, z0), (a0, W, z0), (a1, W, z1), (a1, -W, z1)); g.quad(CONC, (b0, W, z0), (b0, -W, z0), (b1, -W, z1), (b1, W, z1))
            m.cprism(sbox(b0, -W, a0, W), z0, z1)
    # ---- stair well: moving stairs up, stairs beside them
    c, s = cos(HA), sin(HA); Q = lambda u, v, z: (HOLE_C[0]+c*u-s*v, HOLE_C[1]+s*u+c*v, z); gz = ground(*HOLE_C)
    p, q = Q(5.7, 2.0, 0), Q(-5.35, 2.0, D); zb = ground(p[0], p[1])+.0; g.escalator((p[0], p[1], zb), q, 1.0, True, panel=TUBE)
    p = Q(4.2, -1.75, 0); zb = ground(p[0], p[1]); nst = 30; e = g.stairs(p[0], p[1], zb, HA+pi, 2.3, nst, (D-zb)/nst, .30, CONC, side=TUBE, nose=plain(1, (214, 178, 40)), rails='tube'); g.quad(DECKTOP, Q(-4.75, -.6, D), Q(-4.75, -2.9, D), Q(-5.4, -2.9, D), Q(-5.4, -.6, D)); m.cflat(Polygon([Q(-4.7, -.6, 0)[:2], Q(-5.4, -.6, 0)[:2], Q(-5.4, -2.9, 0)[:2], Q(-4.7, -2.9, 0)[:2]]).buffer(0), D)
    bot = m.node(*Q(5.4, -1.75, zb)); top = m.node(*Q(-6.3, -1.75, D)); m.link(bot, top); w0 = m.node(*Q(9.6, .6, ground(*Q(9.6, .6, 0)[:2]))); m.link(bot, w0); m.link(m.node(*Q(6.4, 2.0, ground(*Q(6.4, 2., 0)[:2]))), w0); t2 = m.node(*Q(-6.6, .3, D)); m.link(top, t2); m.link(m.node(*Q(-6.05, 2.0, D)), t2)
    # ---- lifts and the spiral stair at the mall end
    z = ground(*WLIFT); N = lift_tower(m, g, *WLIFT, z, D, rad(200), rad(-25)); w2 = m.node(428.2, 298.6, D); m.link(N[1], w2); m.link(w2, m.node(430.8, 293.6, D)); m.link(N[0], m.node(420.6, 297.5, ground(420.6, 297.5)))
    (bx, by), (ex, ey) = BRANCH; ang = math.atan2(ey-by, ex-bx); L = hypot(ex-bx, ey-by)
    with m.at(bx, by, 0, ang):
        w = 1.2; g.quad(DECKTOP, (-.7, -w, D), (L+1.2, -w, D), (L+1.2, w, D), (-.7, w, D)); g.quad(UNDER, (-.7, w, D-.5), (L+1.2, w, D-.5), (L+1.2, -w, D-.5), (-.7, -w, D-.5)); m.cflat(sbox(-.7, -w, L+1.2, w), D); m.cflat(sbox(-.7, -w, L+1.2, w), D-.5)
        for sg in (-1, 1): a, b = ((-.05, -w), (L-(.2), -w)) if sg < 0 else ((L-.9, w), (.3, w)); g.sweep(TUBE, [a, b], [(0, D-.5), (.06, D-.5), (.06, D+.12), (-.06, D+.12), (-.06, D)]); g.railing([a, b], D+.10, 'tube', 1.12, metal=RAIL, post=2.)
        g.quad(TUBE, (L+1.2, -w, D-.5), (L+1.2, w, D-.5), (L+1.2, w, D), (L+1.2, -w, D)); g.railing([(L+1.2, -.2), (L+1.2, w-.05)], D, 'tube', 1.2, metal=RAIL, post=1.4)
    z = ground(*ELIFT); aa = math.atan2(ey-ELIFT[1], ex-ELIFT[0]); N = lift_tower(m, g, *ELIFT, z, D, rad(95), aa); b1 = m.node(ex-.4, ey-.2, D); m.link(N[1], b1); b0 = m.node(bx, by-1.2, D); m.link(b1, b0)
    spiral(m, g, *SPIRAL, ground(*SPIRAL), D, (ex, ey), b1)
    # ---- walk line and the guard's shelter in front of the mall door
    m.spot('view', 480., 271.6, D, rad(60)); m.spot('view', 477., 264.6, D, rad(240)); m.spot('stand', 462, 276, D, rad(240))
    x, y = 515.3, 248.6
    for a in (-1, 1):
        for b in (-1, 1): X, Y = x+cos(rad(60))*a*1.6-sin(rad(60))*b*1.6, y+sin(rad(60))*a*1.6+cos(rad(60))*b*1.6; g.box(RAIL, X, Y, D, .07, .07, 2.5, rad(60), 'nsew'); m.cbox(X, Y, D, .1, .1, 2.5, rad(60))
    r = ring(rect(x, y, 3.7, 3.7, rad(60)))
    for i in range(4): g.tri(plain(0, (240, 240, 236)), (*r[i], D+2.5), (*r[(i+1) % 4], D+2.5), (x, y, D+3.35)); g.tri(plain(0, (206, 206, 202)), (*r[(i+1) % 4], D+2.5), (*r[i], D+2.5), (x, y, D+3.34))
    m.zone('bridge', 424, 243, D-.5, 521, 303, D+14, False, 'street')
def spiral(m, g, x, y, z0, z1, land, node):
    """spiral stair around a mast with a solid white balustrade"""
    r0, r1 = .32, 2.25; a1 = math.atan2(land[1]-y, land[0]-x)-.10; H = z1-z0; n = round(H/.178); turn = 2*pi*1.55; a0 = a1-turn; g.cyl(TUBE, x, y, z0-.3, .19, H+2.6, 12); m.cprism(circle(x, y, .25, 8), z0-.3, z1+2); P = lambda a, r, z: (x+r*cos(a), y+r*sin(a), z); step = plain(1, (196, 198, 200)); da = turn/n; out = []; nodes = []
    for i in range(n):
        a, b, z = a0+da*i, a0+da*(i+1), z0+H*(i+1)/n; zl = z-H/n
        g.poly(step, [P(a, r0, z), P(a, r1, z), P((a+b)/2, r1, z), P(b, r1, z), P(b, r0, z)], (0, 0, 1)); g.quad(step, P(a, r0, zl), P(a, r1, zl), P(a, r1, z), P(a, r0, z)); g.poly(step.k(.8), [P(b, r0, z-.05), P(b, r1, z-.05), P(a, r1, z-.05), P(a, r0, z-.05)], (0, 0, -1))
        o0, o1 = max(z0, zl-.18), max(z0, z-.18); f = lambda R, s: (P(a, R, o0), P(b, R, o1), P(b, R, z+1.02), P(a, R, zl+1.02)) if s > 0 else (P(b, R, o1), P(a, R, o0), P(a, R, zl+1.02), P(b, R, z+1.02))
        g.quad(TUBE, *f(r1+.05, 1)); g.quad(TUBE, *f(r1, -1)); g.quad(TUBE, P(a, r1, zl+1.02), P(a, r1+.05, zl+1.02), P(b, r1+.05, z+1.02), P(b, r1, z+1.02)); m.cquad(*f(r1+.02, 1)); m.cquad(P(a, .1, zl), P(a, r1, zl), P(b, r1, z), P(b, .1, z))
        out.append(P((a+b)/2, r1-.05, z+1.06))
        if i % 5 == 0: nodes.append(m.node(*P(a, 1.3, zl)))
    g.pipe(RAIL, out, .03, 6); s = m.node(*P(a0-.45, 1.5, z0)); m.link(s, nodes[0])
    for a, b in zip(nodes[:-1], nodes[1:]): m.link(a, b)
    e = m.node(*P(a1-da*.6, 1.3, z1)); p1 = m.node(*P(a1+.22, 1.75, z1)); m.link(nodes[-1], e); m.link(e, p1); m.link(p1, m.node(land[0]-.75, land[1]+.55, z1)); m.link(m.node(land[0]-.75, land[1]+.55, z1), node)
    # small platform between the last step and the branch walkway
    q = Polygon([P(a1-.02, .3, 0)[:2], P(a1-.02, 2.25, 0)[:2], (land[0]+.35, land[1]+.9), (land[0]-1.2, land[1]+1.0), P(a1+.9, 1.9, 0)[:2]]).convex_hull; g.prism(step, q, z1-.12, z1-.004); m.cflat(q, z1-.004)
def _on(path, t): L = LineString(path); p = L.interpolate(t, normalized=True); return (p.x, p.y)
def _near(path, p): L = LineString(path); q = L.interpolate(L.project(Point(p[0], p[1]))); return (q.x, q.y)
def _part(path, cum, s0, s1):
    L = LineString(path); return [tuple(L.interpolate(s).coords[0]) for s in [s0]+[c for c in cum if s0+.05 < c < s1-.05]+[s1]]
def _east(p): return (p[0]-HOLE_C[0])*cos(HA)+(p[1]-HOLE_C[1])*sin(HA) < -5.2
EB = ((599.6, 134.3), (645.4, 86.3)); EW = 7.2
def east(m):
    """glazed corridor from level 2 to the railway station, metal roof"""
    g = m.group('bridge_east', far=420); (ax, ay), (bx, by) = EB; L = hypot(bx-ax, by-ay); ang = math.atan2(by-ay, bx-ax); W = EW/2; D = L2; H = 3.3; fl = world(13, (226, 224, 220)); roof = world(20, (176, 190, 180)); fr = plain(2, (150, 158, 160)); wh = plain(1, (216, 218, 216))
    with m.at(ax, ay, D, ang):
        g.flat(fl, sbox(-.6, -W, L, W), 0, cell=8.); m.cflat(sbox(-.8, -W, L, W), 0.); g.quad(plain(0, (204, 206, 202)), (0, W, H), (L, W, H), (L, -W, H), (0, -W, H)); m.cflat(sbox(0, -W, L, W), H)
        k = round(L/2.75)
        for sg in (-1, 1):
            f = (lambda mat, a, b, c, d: g.quad(mat, a, b, c, d)) if sg < 0 else (lambda mat, a, b, c, d: g.quad(mat, d, c, b, a)); y = sg*W
            f(wh, (0, y, -1.15), (L, y, -1.15), (L, y, .92), (0, y, .92)); f(wh, (L, y-sg*.12, 0), (0, y-sg*.12, 0), (0, y-sg*.12, .92), (L, y-sg*.12, .92)); f(wh, (0, y, .92), (L, y, .92), (L, y-sg*.12, .92), (0, y-sg*.12, .92)); g.quad(GLASS, (0, y-sg*.05, .92), (L, y-sg*.05, .92), (L, y-sg*.05, H), (0, y-sg*.05, H)); m.cquad((0, y-sg*.12, -.1), (L, y-sg*.12, -.1), (L, y-sg*.12, H), (0, y-sg*.12, H)); m.cquad((0, y, -1.1), (L, y, -1.1), (L, y, H), (0, y, H))
            for i in range(k+1):
                u = min(max(L*i/k, .08), L-.08); g.box(fr, u, y-sg*.05, .92, .10, .22, H-.92, faces='nsew')
                if i < k: v = L*(i+1)/k; g.tube(fr, (u, y-sg*.30, .1 if i % 2 else H-.1), (v, y-sg*.30, H-.1 if i % 2 else .1), .05, 6)
            g.box(fr, L/2, y-sg*.05, 2.05, L, .12, .06, faces='nstb'); g.tube(WOODRAIL, (.4, y-sg*.42, .95), (L-.4, y-sg*.42, .95), .028, 6)
        seg = 8; R = [(W+.45-(2*W+.9)*i/seg, H+.12+.62*math.sin(pi*i/seg)) for i in range(seg+1)]     # curved roof
        for (y0, z0), (y1, z1) in zip(R[:-1], R[1:]): g.quad(roof, (L, y0, z0), (L, y1, z1), (0, y1, z1), (0, y0, z0))
        g.poly(wh, [(L, y, z) for y, z in R]); g.quad(wh, (0, W+.45, H+.10), (L, W+.45, H+.10), (L, -W-.45, H+.10), (0, -W-.45, H+.10), (0, 0, -1)); 
        for sg in (-1, 1): g.box(wh, L/2, sg*(W+.42), H+.0, L, .08, .2)
        g.quad(plain(1, (120, 126, 128)), (0, W, -1.15), (L, W, -1.15), (L, -W, -1.15), (0, -W, -1.15), (0, 0, -1)); m.cflat(sbox(0, -W, L, W), -1.15)
        for i in range(k): u = L*(i+.5)/k; g.quad(LED, (u-.6, .10, H-.02), (u+.6, .10, H-.02), (u+.6, -.10, H-.02), (u-.6, -.10, H-.02)) if i % 2 == 0 else None; g.beam(plain(1, (150, 156, 158)), (u, -W+.1, -1.05), (u, W-.1, -1.05), .22, .30)
        for u, zg in ((11.5, -1.6), (33.5, -13.2), (54., -13.6)):             # piers
            zz = zg-D; g.box(CONC, u, 0, zz, 1.1, 3.4, -1.9-zz, faces='nsew'); 
            for (w0, z0), (w1, z1) in (((1.7, -1.9), (W-.3, -1.15)),): g.quad(CONC, (u-.55, -w0, z0), (u+.55, -w0, z0), (u+.55, -w1, z1), (u-.55, -w1, z1)); g.quad(CONC, (u+.55, w0, z0), (u-.55, w0, z0), (u-.55, w1, z1), (u+.55, w1, z1)); g.quad(CONC, (u+.55, -w0, z0), (u+.55, w0, z0), (u+.55, w1, z1), (u+.55, -w1, z1)); g.quad(CONC, (u-.55, w0, z0), (u-.55, -w0, z0), (u-.55, -w1, z1), (u-.55, w1, z1))
            m.cprism(sbox(u-.55, -1.7, u+.55, 1.7), zz, -1.2)
        # gate at the station end
        E = L-.7; g.quad(plain(1, (70, 76, 82)), (E, W, 2.5), (E, -W, 2.5), (E, -W, H), (E, W, H)); m.cquad((E, W, 0), (E, -W, 0), (E, -W, H), (E, W, H)); m.sign('station', E-.02, 0, 2.9, pi, 5.2, .55, (24, 60, 130), (255, 255, 255), text_he='רכבת - תחנת השלום', text_en='Railway station'); g.box(plain(1, (24, 60, 130)), E-.01, 0, 2.6, .04, 5.4, .62)
        for i in range(4): y0 = -W+.12+i*(EW-.24)/4; g.doors((E, y0+(EW-.24)/4), (E, y0), 0, 2.48, leaves=2)
        for y in (-2.2, -1.1, 0, 1.1, 2.2): g.bevel(STEEL, E-3., y, 0, 1.3, .28, 1.0, .04); m.cbox(E-3., y, 0, 1.3, .28, 1.0)
        m.spot('door', E-1., 0, 0, 0, name='station', locked=True); m.path([(.8, 0, 0), (4., 0, 0)]); m.spot('stand', L*.4, 2.6, 0, pi/2); m.spot('view', L*.55, -2.7, 0, -pi/2)
    m.zone('bridge_e', 598, 84, D-.2, 648, 137, D+3.4, False, 'street')
def far(m):
    """what is left of both bridges from more than 420 m away"""
    f = m.group('bridges_far', near=420); D = L2; p = DECK_P.simplify(.8); f.flat(DECKTOP, p, D+.1); f.flat(UNDER, p, D-.9, up=False); f.strip(TUBE, ring(p), D-.9, D+.1, True)
    for C in (((434.0, 304.4, 1.0), (440.0, 298.6, 6.4), (446.0, 293.6, 10.3), (452.5, 288.2, 12.8), (460.0, 282.4, 13.9), (468.0, 276.8, 13.7), (476.0, 271.3, 12.2), (484.0, 266.2, 9.9), (494.6, 260.3, 6.3)), ((427.5, 292.2, .9), (434.0, 288.0, 6.0), (440.0, 284.2, 9.9), (448.0, 279.7, 12.9), (456.0, 275.8, 13.9), (464.0, 272.2, 13.8), (472.0, 268.6, 12.6), (480.0, 264.6, 10.7), (494.3, 258.9, 6.2))): f.pipe(TUBE, C, .45, 5)
    for x, y in (WLIFT, ELIFT): z = ground(x, y); f.cyl(CONC, x, y, z-.4, 1.5, D+3.4-z+.4, 8)
    z = ground(498, 257); f.box(CONC, 498.5, 257.6, z-.4, 6., 1.3, D-.9-z+.4, rad(150.5), 'nsew'); (ax, ay), (bx, by) = EB; L = hypot(bx-ax, by-ay); ang = math.atan2(by-ay, bx-ax)
    with m.at(ax, ay, D, ang):
        f.box(plain(1, (216, 218, 216)), L/2, 0, -1.15, L, EW, 2.07, faces='nsewb'); f.box(plain(4, (70, 84, 90)), L/2, 0, .92, L, EW-.1, 2.4, faces='nsew'); f.box(world(20, (176, 190, 180)), L/2, 0, 3.32, L, EW+.9, .5, faces='nsewt')
        for u, zg in ((11.5, -1.6), (33.5, -13.2), (54., -13.6)): f.box(CONC, u, 0, zg-D, 1.1, 4., -1.15-zg+D, faces='nsew')
def bridges(m): west(m); east(m); far(m)
