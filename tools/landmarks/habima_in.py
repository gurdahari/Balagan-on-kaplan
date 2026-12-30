"""Habima, the inside: foyer in the glass drum with two curved stairs, gallery, upper foyer, hall with raked stalls and balcony, stage with a set, long foyer with
box office and cafe towards the square.  Used by habima.py.  Everything here is our own design inside the real outline: posters, set and furniture are invented."""
from habima_kit import *
import shapely.prepared
CX, CY, RG, W = 21.1, 10.0, 18.3, 42.6; ZG, ZU, ZC = 5.0, 10.6, 9.5            # gallery, upper foyer, ceiling of the foyer
A0, A1 = rad(-168.5), rad(-19.0); SC, SR = (21.3, 22.8), 11.52                  # round timber wall behind the foyer
UC = 21.3; VC = 80.0; HW = 10.6; V0H, V1H = 17.6, 42.9                           # hall: middle, centre of the curved rows, half width, back wall, proscenium
OAK = world(30, (188, 172, 158)); WAL = world(30, (142, 122, 112)); WALD = world(30, (92, 78, 72)); MAR = world(14, (226, 222, 214)); REDC = world(16, (150, 128, 130)); PARQ = world(15, (188, 188, 196)); BRASS = plain(1, srgb('#a9854a')); VELV = [plain(0, srgb(c)) for c in ('#7c2226', '#86272b', '#741f23')]; BLK = plain(0, (13, 13, 15)); STB = world(12, (70, 64, 60)); PLA = plain(0, (216, 212, 204)); BRONZE = plain(1, srgb('#4b4038')); WARMS = glow((255, 190, 110)); EXITG = glow((40, 190, 90))
def on(r, a): return CX+r*cos(a), CY+r*sin(a)
def pol(R, t): return UC+R*sin(t), VC-R*cos(t)
def rot_zones(m, name, p, z0, z1, sound, step=2.4):
    """boxes along the axes of the world that fill a turned outline from inside"""
    q = Polygon([m.pt((x, y, 0))[:2] for x, y in ring(p)]); x0, y0, x1, y1 = q.bounds; y = y0; zz = m.pt((0, 0, 0))[2]
    while y < y1-.05:
        e = min(y+step, y1); a = [q.intersection(LineString([(x0-1, h), (x1+1, h)])) for h in (y+.02, (y+e)/2, e-.02)]; b = [g.bounds for g in a if not g.is_empty]
        if len(b) == 3:
            lo, hi = max(g[0] for g in b), min(g[2] for g in b)
            if hi-lo > .8: m.zone(name, lo, y, z0+zz, hi, e, z1+zz, sound=sound)
        y = e
def leaf_doors(g, m, u, v, z, w=1.9, h=2.4, side=-1, mat=None, open_=1.35, lamp=True, frame=True):
    """double doors in a wall along u: timber leaves with round windows, standing open towards `side` (-1 = south); frame, number lamp"""
    mat = mat or WAL
    if frame:
        for s in (-1, 1): g.box(BRONZE, u+s*(w/2+.06), v, z, .12, .34, h+.12)
        g.box(BRONZE, u, v, z+h, w, .34, .12)
    for s in (-1, 1):
        with g.m.at(u+s*w/2, v+side*.17, z, (pi if s > 0 else 0)+s*open_*(-side)): x = w/4*1. ; g.box(mat, x, 0, .01, w/2-.02, .055, h-.02); g.cyl(plain(4, (24, 26, 28)), 0, 0, 0, .01, .01) if False else None; [g.quad(plain(4, (30, 34, 36)), *q) for q in (((x-.13, -.030, 1.45), (x+.13, -.030, 1.45), (x+.13, -.030, 1.75), (x-.13, -.030, 1.75)), ((x+.13, .030, 1.45), (x-.13, .030, 1.45), (x-.13, .030, 1.75), (x+.13, .030, 1.75)))]; [g.box(BRASS, w/2-.16, d, .95, .04, .03, .5) for d in (-.045, .045)]
    if lamp: g.box(BLACK, u, v+side*.19, z+h+.16, .62, .06, .22); q = v+side*.222; a, b = (u-.24, u+.24) if side < 0 else (u+.24, u-.24); g.quad(EXITG, (a, q, z+h+.20), (b, q, z+h+.20), (b, q, z+h+.34), (a, q, z+h+.34))
def single_door(g, u, v, z, ang, mat, w=.95, h=2.15):
    with g.m.at(u, v, z, ang): g.box(mat, 0, .02, 0, w, .04, h); g.box(BRONZE, 0, 0, h, w+.16, .08, .08); [g.box(BRONZE, s*(w/2+.04), 0, 0, .08, .08, h, faces='nsew') for s in (-1, 1)]; g.tube(CHROME, (w*.36, -.05, 1.0), (w*.22, -.05, 1.0), .012, 5)
def helix(g, m, r0, r1, a0, a1, z0, z1, n, mat, side, rail=True):
    """curved stair around the middle of the drum, climbing from angle a0 to a1; closed white stringers, glass balustrades"""
    da = (a1-a0)/n; dz = (z1-z0)/n; P = lambda r, a, z: (*on(r, a), z); f = da > 0; q4 = lambda M, a, b, c, d: g.quad(M, *((a, b, c, d) if f else (d, c, b, a)))
    for i in range(n):
        a, b, z = a0+da*i, a0+da*(i+1), z0+dz*(i+1); q4(mat, P(r0, a, z-dz), P(r1, a, z-dz), P(r1, a, z), P(r0, a, z)); q4(mat, P(r0, a, z), P(r1, a, z), P(r1, b, z), P(r0, b, z)); q4(plain(0, srgb('#5a554e')), P(r0+.1, a+da*.04, z+.004), P(r1-.1, a+da*.04, z+.004), P(r1-.1, a+da*.16, z+.004), P(r0+.1, a+da*.16, z+.004))
        lo0, lo1 = max(z0, z-dz-.30), max(z0, z-.30); q4(side, P(r1, a, lo0), P(r1, b, lo1), P(r1, b, z+.10), P(r1, a, z-dz+.10)); q4(side, P(r0, b, lo1), P(r0, a, lo0), P(r0, a, z-dz+.10), P(r0, b, z+.10)); q4(side, P(r0, a, lo0), P(r0, b, lo1), P(r1, b, lo1), P(r1, a, lo0))
        for rr, s in ((r0, 1), (r1, -1)): q4(side, P(rr+s*.07, a, z-dz+.10), P(rr+s*.07, b, z+.10), P(rr, b, z+.10), P(rr, a, z-dz+.10)) if s < 0 else q4(side, P(rr, a, z-dz+.10), P(rr, b, z+.10), P(rr+.07, b, z+.10), P(rr+.07, a, z-dz+.10)); q4(side, P(rr+s*.07, a, z-dz), P(rr+s*.07, b, z), P(rr+s*.07, b, z+.10), P(rr+s*.07, a, z-dz+.10))
        m.cquad(*((P(r0, a, z-dz), P(r1, a, z-dz), P(r1, b, z), P(r0, b, z)) if f else (P(r0, b, z), P(r1, b, z), P(r1, a, z-dz), P(r0, a, z-dz)))); [m.cquad(P(rr, a, max(z0, z-dz-.3)), P(rr, b, max(z0, z-.3)), P(rr, b, z+1.05), P(rr, a, z-dz+1.05)) for rr in (r0, r1)]
    k = n//2; S = [(a0+(a1-a0)*i/k, z0+(z1-z0)*i/k) for i in range(k+1)]
    for r in (r0+.035, r1-.035):
        for (a, za), (b, zb) in zip(S[:-1], S[1:]): g.quad(GT, P(r, a, za+.14), P(r, b, zb+.14), P(r, b, zb+.98), P(r, a, za+.98))
        g.pipe(plain(1, srgb('#b9bcbd')), [P(r, a, z+1.02) for a, z in S], .028, 6)
        for a, z in S[::2]: p = on(r, a); g.box(STEEL, p[0], p[1], z, .05, .02, 1.0, a+pi/2, 'nsew')
WR_ = plain(1, (226, 224, 218))
def soft(p, r): return p.buffer(-r).buffer(2*r).buffer(-r)
# ===================================================================================================================== foyers
def plans():
    rec = Polygon([(42.4, 2.45), (W, 5.4), (W, 12.8), (31.0, 14.9), (30.1, 8.57)]); arcg = [on(RG-.08, A0+(A1-A0)*i/58) for i in range(59)]
    drum = Polygon(arcg+[(41.9, 2.7), (42.1, 9.9), (.5, 9.9), (.5, 8.7), (3.05, 6.45)]).buffer(0); fin = Polygon([(30.2, 8.6), (36.2, 5.45), (42.3, 2.45), (60, -2), (60, -30), (40, -30), (38.5, 4.0)])
    shell = Point(*SC).buffer(SR, quad_segs=48); g0 = drum.union(sbox(.5, 9.5, 42.1, 19.4)).difference(shell.union(sbox(10.1, 19.0, 32.5, 24)))
    ga = soft(Point(CX, CY).buffer(13.2, quad_segs=60).union(sbox(.5, 8.9, 41.9, 17.4)).intersection(sbox(.5, -10, 42.1, 17.4)), .5).union(sbox(.5, 10, 3, 17.4)).union(sbox(39, 14.5, 42.1, 17.4)).intersection(sbox(.5, -10, 42.1, 17.4))
    lower = Polygon([(30.1, 8.57), (31.0, 14.9), (28.55, 15.25), (27.65, 8.9)])           # four steps down to the terrace towards the square
    south = Polygon([(30.1, 8.57), (36.2, 5.45), (42.3, 2.45), (60, -2), (60, 60), (31, 60), (31, 14.9)]); ga = ga.difference(Polygon([(30.1, 8.57), (31.0, 14.9), (W, 12.65), (W, 2.3), (42.3, 2.45), (36.2, 5.45)])).difference(lower); ga = max(polys(ga), key=lambda p: p.area)
    return dict(rec=rec, drum=drum, g0=g0, ga=ga, lower=lower, shell=shell, arcg=arcg)
def foyer(m, Hm):
    Q = plans(); g = m.group('foyer', far=170, indoor=1.1); gd = m.group('foyer_d', far=95, indoor=1.1); gl = m.group('foyer_g', far=170, indoor=1.1); C = 2.1; n = 58; dome = Polygon(Q['arcg']+[(41.9, 2.7), (42.1, 9.9), (.5, 9.9), (.5, 8.7), (3.05, 6.45)]).buffer(0)
    corr = [sbox(7.7, 19.4, 10.1, 41.2), sbox(32.5, 19.4, 34.9, 41.2)]; g.flat(MAR, Q['g0'], .0, cell=C); [g.flat(MAR, c, .0, cell=C) for c in corr]; m.cflat(Q['g0'].union(unary_union(corr)), 0.)
    # dark stone rings in the floor, they follow the glass
    for r in (17.3, 13.2, 9.4):
        k = 60; P = [on(r, A0+(A1-A0)*i/k) for i in range(k+1)]; S = Q['g0'].buffer(-.2)
        for a, b in zip(P[:-1], P[1:]):
            if S.contains(Point(a)) and S.contains(Point(b)): a1, b1 = lerp(a, (CX, CY), .10/r), lerp(b, (CX, CY), .10/r); g.quad(plain(4, srgb('#6e675d')), (*a1, .006), (*a, .006), (*b, .006), (*b1, .006), (0, 0, 1))
    # gallery: slab with a rounded white edge, carpet, soffit
    ga = Q['ga']; g.flat(PARQ, ga, ZG, cell=C); m.cflat(ga, ZG); g.flat(SOFF, ga.union(Q['lower']), 4.58, up=False, cell=C); m.cflat(ga, 4.6)
    R_ = ring(ga); E = [p for p in R_ if hypot(p[0]-CX, p[1]-CY) > 13.0 and p[1] < 8.95 and p[0] < 34.5 or (p[0] < 8.6 and p[1] < 9.3 and p[0] > .6)]; E = sorted(E, key=lambda p: math.atan2(p[1]-12, p[0]-CX)) ; E = [(.5, 8.9)]+[p for p in E if p[0] > .7]
    g.sweep(WPS, E, [(-.02, 4.58), (.10, 4.62), (.14, 4.72), (.14, 5.02), (.10, 5.12), (-.06, 5.12), (-.06, 5.0)], smooth=True); gl.sweep(WARM, E, [(-.10, 4.572), (-.20, 4.572)], smooth=True)
    ew = [on(13.12, rad(a)) for a in range(-150, -29, 4)]; el = [p for p in E if p[0] < on(13.2, rad(-158.5))[0]]; er = [on(13.12, rad(a)) for a in (-21.5, -18, -15.2)]
    for P in (el[::1], ew, er): gd.railing([p for i, p in enumerate(P) if i % 2 == 0 or i == len(P)-1], ZG+.10, 'glass', .98, pane=GT, rail=plain(1, srgb('#b9bcbd')), post=1.5)
    # ceiling of the drum with two rings of light, columns of the inner ring
    ceil = dome.union(sbox(.5, 9.5, 42.1, 17.4)).difference(Q['rec']).difference(sbox(.7, 8.9, 3.3, 17.4)); g.flat(SOFF, ceil, ZC, up=False, cell=C)
    for r in (15.9, 10.6, 5.4):
        k = 64; P = [on(r, A0+(A1-A0)*i/k) if r > 13 else on(r, 2*pi*i/k) for i in range(k+1)]; pp = shapely.prepared.prep(ceil.buffer(-.15))
        for a, b in zip(P[:-1], P[1:]):
            if pp.contains(Point(a)) and pp.contains(Point(b)): a1, b1 = lerp(a, (CX, CY), .16/r), lerp(b, (CX, CY), .16/r); gl.quad(LED, (*b1, ZC-.012), (*b, ZC-.012), (*a, ZC-.012), (*a1, ZC-.012), (0, 0, -1))
    for a in (-160, -140, -120, -100, -80, -60, -40, -22): p = on(11.6, rad(a)); g.cyl(WPS, p[0], p[1], 0, .22, ZC, 20, top=False, cell=2.); gd.cyl(BRONZE, p[0], p[1], 0, .245, .10, 20); gd.cyl(BRONZE, p[0], p[1], ZG, .245, .10, 20); m.cprism(circle(p[0], p[1], .24, 10), 0, ZC)
    # the two curved stairs and their landings
    for s in (-1, 1):
        b0, b1 = (rad(-116), rad(-150)) if s < 0 else (rad(-64), rad(-30)); helix(g, m, 13.5, 15.7, b0, b1, 0., ZG, 30, MAR, WPS); e = b1+s*rad(8.5); k = 4; A = [b1+(e-b1)*i/k for i in range(k+1)]
        L = Polygon([on(13.0, a) for a in A]+[on(15.7, a) for a in A[::-1]]); g.flat(MAR, L, ZG+.002); g.flat(WPS, L, 4.7, up=False); m.cflat(L, ZG); O = [on(15.7, a) for a in A]+[on(13.2, e)]; O = O if s > 0 else O; g.sweep(WPS, O if s > 0 else O[::-1], [(0, 4.7), (0, ZG+.1), (-.07, ZG+.1), (-.07, ZG)], smooth=False); gd.railing([on(15.66, a) for a in A[::2]]+[on(13.25, e)], ZG+.1, 'glass', .95, pane=GT, rail=plain(1, srgb('#b9bcbd')))
        g.flat(plain(0, srgb('#cfcac0')), Polygon([on(13.5, b0+(b1-b0)*i/6) for i in range(7)]+[on(15.7, b0+(b1-b0)*i/6) for i in range(7)][::-1]).buffer(0), .004) if False else None
    # round timber wall: warm boards with battens, posters and an information desk in front
    k = 48; t0, t1 = rad(-163), rad(-17); P = [(SC[0]+SR*cos(t0+(t1-t0)*i/k), SC[1]+SR*sin(t0+(t1-t0)*i/k)) for i in range(k+1)]; g.strip(OAK, P, 0, 4.58, cell=1.5); [m.cquad((*a, 0), (*b, 0), (*b, 4.6), (*a, 4.6)) for a, b in zip(P[:-1], P[1:])]; gd.sweep(BRONZE, P, [(.03, 0), (.03, .12), (0, .12)], smooth=False); PT = []
    slots = [rad(a) for a in (-146, -128, -110, -70, -52, -34)]
    for i in range(int((t1-t0)*SR/.20)):
        a = t0+.20/SR*(i+.5); near = min(abs(a-q) for q in slots)*SR
        if near < .92 or abs(a+pi/2)*SR < 1.9: continue
        gd.box(WAL, SC[0]+(SR+.035)*cos(a), SC[1]+(SR+.035)*sin(a), .12, .07, .045, 4.44, a, 'nse')
    for i, a in enumerate(slots): f = Frame((SC[0]+(SR+.03)*cos(a), SC[1]+(SR+.03)*sin(a), 1.0), a); poster(m, gd, f, 1.5, 2.25, 60+i); q = (SC[0]+(SR+.5)*cos(a), SC[1]+(SR+.5)*sin(a)); gd.lamps([q], 4.58, .10, rim=WR_); PT.append((*q, 4.3))
    f = Frame((SC[0], SC[1]-SR-.05, 2.75), -pi/2); gd.text(plain(1, srgb('#efe7da')), f, 'הבימה', .74, .06, center=True) if 'center' in gd.text.__code__.co_varnames else wide(gd, plain(1, srgb('#efe7da')), f, 'הבימה', .74, 2.9, 0, .06, .05, .2, .12, BRONZE)
    desk = [(SC[0]+2.6*cos(a), 8.1+2.6*sin(a)+1.2) for a in [rad(-160+14*i) for i in range(11)]]; g.sweep(OAK, desk, [(0, 0), (0, 1.02)], smooth=False, cell=1.); gd.sweep(WPS, desk, [(.06, 1.02), (.06, 1.08), (-.5, 1.08), (-.5, 1.02)], smooth=True); gl.sweep(WARM, desk, [(.012, .10), (.012, .14)], smooth=True); [m.cquad((*a, 0), (*b, 0), (*b, 1.1), (*a, 1.1)) for a, b in zip(desk[:-1], desk[1:])]
    for a in (-120, -60): p = (SC[0]+2.2*cos(rad(a)), 9.3+2.2*sin(rad(a))); gd.box(BLACK, p[0], p[1], 1.08, .42, .03, .30, rad(a)+pi/2); gd.box(BLACK, p[0], p[1], 1.08, .2, .16, .015)
    m.spot('keeper', SC[0], 8.6, 0, -pi/2, shop='info'); m.spot('customer', SC[0]-.9, 5.6, 0, pi/2, shop='info')
    # walls of the west and east ends, doors to the wash rooms, cloak room
    g.wall(PLA, (.5, 19.4), (.5, 8.7), 0, ZC, .1, inner=False, cell=C); g.wall(PLA, (.5, 8.7), (3.05, 6.45), 0, ZC, .1, inner=False, cell=C); g.wall(PLA, (7.7, 19.4), (.5, 19.4), 0, 4.58, .1, inner=False, cell=C); g.wall(PLA, (42.1, 19.4), (34.9, 19.4), 0, 4.0, .1, inner=False, cell=C); g.quad(PLA, (32.5, 19.4, 3.2), (34.9, 19.4, 3.2), (34.9, 19.4, 4.58), (32.5, 19.4, 4.58), (0, -1, 0)); g.quad(PLA, (7.7, 19.4, 3.2), (10.3, 19.4, 3.2), (10.3, 19.4, 4.58), (7.7, 19.4, 4.58), (0, -1, 0))
    m.cwall(4.1, 19.5, 0, 7.2, .2, 4.6); m.cwall(38.5, 19.5, 0, 7.2, .2, 4.6); m.cwall(.4, 14, 0, .2, 11, ZU-1); m.cwall(1.75, 7.5, 0, 3.6, .2, ZU-1, -.72)
    for u in (1.8, 4.2, 6.4): single_door(gd, u, 19.38, 0, 0, OAK)
    for u in (37.2, 39.0, 40.8): single_door(gd, u, 19.38, 0, 0, OAK)
    cl = 3.6; g.box(OAK, cl, 14.6, 0, .55, 6.4, 1.0, cell=1.2); gd.box(WPS, cl, 14.6, 1.0, .72, 6.5, .05); m.cbox(cl, 14.6, 0, .7, 6.5, 1.05); r = random.Random(3); gd.box(BRONZE, cl, 11.4, 2.7, .12, .12, 1.88, faces='nsew'); gd.box(BRONZE, cl, 17.8, 1.0, .12, .12, 3.58, faces='nsew'); gd.box(OAK, cl, 14.6, 3.0, .16, 6.5, .62); fr = Frame((cl+.085, 14.6, 3.08), 0.); wide(gd, WPS, fr, 'מלתחה', .44, 2.0, 0, .01, .03, .2, .12, BRONZE)
    for u in (1.15, 2.05):
        for h in (1.72,): gd.tube(STEEL, (u, 11.3, h), (u, 18.4, h), .02, 6)
        for v in (11.4, 14.8, 18.3): gd.tube(STEEL, (u, v, 0), (u, v, 1.72), .02, 6)
        v = 11.6
        while v < 18.2:
            if r.random() < .72: gd.box(plain(0, srgb(r.choice(['#2b2d33', '#3a3f4a', '#5b4a3a', '#6e2f2f', '#32443a', '#8a7d68', '#1f2024', '#454a52', '#7c6a4e']))), u, v, 1.68-(h_ := r.uniform(.75, 1.1)), .46, .07, h_, r.uniform(-.15, .15))
            v += r.uniform(.11, .22)
    m.spot('keeper', 2.75, 14.0, 0, 0., shop='cloakroom'); m.spot('customer', 4.4, 13.2, 0, pi, shop='cloakroom')
    # under the terrace: way to the long foyer
    east = sbox(30.2, 1.6, 42.1, 19.4).intersection(Polygon([(30.1, 8.4), (33.0, 6.6), (36.2, 4.95), (39.2, 3.2), (42.3, 1.7), (42.3, 19.4), (30.1, 19.4)])); g.flat(SOFF, east, 4.0, up=False, cell=C); g.quad(WPS, (30.15, 8.5, 4.0), (31.9, 19.4, 4.0), (31.9, 19.4, 4.58), (30.15, 8.5, 4.58), (-1, 0, 0)); gd.lamps([(33+2.6*i, 10.2+3.3*j) for i in range(4) for j in range(3)], 4.0, .10, rim=WR_)
    A_ = [p for p in spline([(28.4, 9.4), (36.2, 5.45), (42.3, 2.45), (46.3, 1.62), (49.4, .75), (51.86, .0)], 7) if p[0] < 42.4]; fw = [p for p in offset_path(A_, -.36) if p[0] < 42.12]+[(42.1, 2.95)]; g.strip(PLA, fw[::-1], 0, 4.0, cell=C); g.strip(PLA, [fw[0], (28.30, 9.62), (28.12, 9.40), (28.3, 9.18)][::-1], 0, 4.0)
    g.wall(PLA, (42.1, 2.9), (42.1, 19.4), 0, 4.0, .5, [(3.6, 10.4, 0, 3.25)], inner=False, reveal=WPS, cell=C); m.cwall(42.35, 4.4, 0, .5, 3.2, 4.); m.cwall(42.35, 16.4, 0, .5, 6.2, 4.)
    N = gd.lift(36.6, 16.6, -pi/2, [0., ZG, ZU], 1.9, 1.8, .8, 0, BRONZE, plain(1, srgb('#8c8f90'))); N2 = gd.lift(39.0, 16.6, -pi/2, [0., ZG, ZU], 1.9, 1.8, .8, 1, BRONZE, plain(1, srgb('#8c8f90')))
    # corridors to the front rows
    for s, c in ((-1, corr[0]), (1, corr[1])):
        x0, y0, x1, y1 = c.bounds; g.flat(SOFF, c, 3.2, up=False, cell=C); hx = x1 if s < 0 else x0; ox = x0 if s < 0 else x1; dv = (38.3, 40.1); D0 = dv[0]-y0, dv[1]-y0
        g.wall(OAK, (hx, y1) if s < 0 else (hx, y0), (hx, y0) if s < 0 else (hx, y1), 0, 3.2, .3, [((y1-dv[1], y1-dv[0], 0, 2.4) if s < 0 else (D0[0], D0[1], 0, 2.4))], inner=False, reveal=BRONZE, cell=C) if False else None
        a, b = ((hx, y0), (hx, y1)) if s > 0 else ((hx, y1), (hx, y0)); g.wall(WAL, b if s < 0 else b, a if s < 0 else a, 0, 3.2, .3, [((dv[0]-y0, dv[1]-y0, 0, 2.4) if s < 0 else (y1-dv[1], y1-dv[0], 0, 2.4))], inner=False, reveal=BRONZE, cell=C) if False else None
        # wall towards the hall (with the doorway) and outer wall
        for v0, v1, z0 in ((y0, dv[0], 0), (dv[1], y1, 0), (dv[0], dv[1], 2.4)): q = [(hx, v0, z0), (hx, v1, z0), (hx, v1, 3.2), (hx, v0, 3.2)]; g.quad(OAK, *(q[::-1] if s < 0 else q), (s, 0, 0), C)
        q = [(ox, y0, 0), (ox, y1, 0), (ox, y1, 3.2), (ox, y0, 3.2)]; g.quad(PLA, *(q if s < 0 else q[::-1]), (-s, 0, 0), C); g.quad(PLA, (x0, y1, 0), (x1, y1, 0), (x1, y1, 3.2), (x0, y1, 3.2), (0, -1, 0)); m.cwall(ox+s*.1, (y0+y1)/2, 0, .2, y1-y0, 3.2); m.cwall((x0+x1)/2, y1+.1, 0, x1-x0, .2, 3.2)
        for v0, v1 in ((y0, dv[0]), (dv[1], y1)): m.cwall(hx-s*.3 if False else hx-s*.15, (v0+v1)/2, 0, .3, v1-v0, 3.2)
        gd.lamps([((x0+x1)/2, 20.5+2.4*i) for i in range(9)], 3.2, .09, rim=WR_)
        for i in range(4): f = Frame((ox-s*.03, 22.5+4.6*i, .95), pi if s > 0 else 0); poster(m, gd, f, 1.05, 1.55, 80+i+4*(s > 0))
    # flying pages: a cloud of folded white sheets hangs in the high part of the foyer
    r = random.Random(12); PG = plain(1, (226, 224, 216))
    for i in range(150):
        t = i/150; a = rad(-128+76*t)+r.uniform(-.05, .05); rr = 16.3+1.0*sin(t*9)+r.uniform(-.5, .5); z = 5.4+2.7*sin(pi*t)+r.uniform(-.5, .5); c = np.array([*on(rr, a), z]); u = np.array([cos(r.uniform(0, 6.3)), sin(r.uniform(0, 6.3)), r.uniform(-.6, .6)]); u /= np.linalg.norm(u); w = np.cross(u, [r.uniform(-.5, .5), r.uniform(-.5, .5), 1]); w /= np.linalg.norm(w); k = np.cross(u, w)*.05
        A = [c-u*.15, c+u*.15]; gd.quad(PG, tuple(A[0]-w*.11+k), tuple(A[1]-w*.11+k), tuple(A[1]), tuple(A[0])); gd.quad(PG, tuple(A[0]), tuple(A[1]), tuple(A[1]+w*.11+k), tuple(A[0]+w*.11+k))
        if i % 3 == 0: gd.tube(plain(0, (120, 120, 120)), tuple(c), (c[0], c[1], ZC), .003, 3)
    # benches along the glass
    for a in (-160, -132, -90, -48, -31):
        p = on(16.9, rad(a)); gd.box(OAK, p[0], p[1], .06, .52, 2.4, .36, rad(a)); gd.box(VELV[0], p[0], p[1], .42, .50, 2.38, .06, rad(a)); m.cbox(p[0], p[1], 0, .52, 2.4, .46, rad(a)); [m.spot('seat', p[0]+k*sin(rad(a))*-1, p[1]+k*cos(rad(a)), 0, rad(a)+pi, h=.46) for k in (-.7, .7)] if abs(a+90) > 3 else None
    m.spot('guard', *on(16.6, rad(-117.5)), 0, rad(60)); m.spot('usher', *on(14.6, rad(-74)), 0, rad(-100)); m.spot('door', *on(18.9, rad(-106.6)), 0, rad(73), what='main'); m.spot('door', *on(18.9, rad(-78.3)), 0, rad(102), what='main'); m.spot('view', CX, -3.5, 0, pi/2)
    return Q, PT
def gallery(m, Q):
    """gallery floor and upper foyer: doors to the hall, bar, posters, stair between them"""
    g = m.group('foyer', far=170, indoor=1.1); gd = m.group('foyer_d', far=95, indoor=1.1); gl = m.group('foyer_g', far=170, indoor=1.1); C = 2.1; D1 = [13.2, 18.6, 24.0, 29.4]; D2 = [15.6, 27.0]
    # wall between foyers and hall
    g.wall(WAL, (10.2, 17.4), (32.4, 17.4), ZG, ZC, .2, [(d-.95-10.2, d+.95-10.2, ZG, ZG+2.4) for d in D1], inner=False, reveal=BRONZE, cell=C); g.wall(PLA, (.5, 17.4), (10.2, 17.4), ZG, ZC, .2, inner=False, cell=C); g.wall(PLA, (32.4, 17.4), (42.1, 17.4), ZG, ZC, .2, inner=False, cell=C)
    g.wall(WAL, (10.2, 17.4), (32.4, 17.4), ZU, 17.9, .2, [(d-.95-10.2, d+.95-10.2, ZU, ZU+2.4) for d in D2], inner=False, reveal=BRONZE, cell=C); g.wall(PLA, (.5, 17.4), (10.2, 17.4), ZU, 17.9, .2, inner=False, cell=C); g.wall(PLA, (32.4, 17.4), (42.1, 17.4), ZU, 17.9, .2, inner=False, cell=C)
    for z, D in ((ZG, D1), (ZU, D2)):
        e = [.5]+[q for d in D for q in (d-.95, d+.95)]+[42.1]
        for a, b in zip(e[::2], e[1::2]): m.cwall((a+b)/2, 17.5, z, b-a, .2, 4.4)
        for d in D: m.cwall(d, 17.5, z+2.42, 1.9, .2, 2.); leaf_doors(gd, m, d, 17.5, z, 1.86, 2.38, -1); [gd.quad(WARM, (d+s*1.35-.05, 17.375, z+1.3), (d+s*1.35+.05, 17.375, z+1.3), (d+s*1.35+.05, 17.375, z+2.1), (d+s*1.35-.05, 17.375, z+2.1), (0, -1, 0)) for s in (-1, 1)]
    for i, u in enumerate((15.9, 21.3, 26.7)): poster(m, gd, Frame((u, 17.36, ZG+.55), -pi/2), 1.5, 2.25, 100+i)
    for i, u in enumerate((5.2, 8.0, 34.4)): poster(m, gd, Frame((u, 17.36, (ZG if u < 30 else ZU)+.55), -pi/2), 1.5, 2.25, 104+i)
    # steps down to the terrace beside the square
    lo = Q['lower']; a, b, c, d = [(30.1, 8.57), (31.0, 14.9), (28.55, 15.25), (27.65, 8.9)]; F = lambda t, s, z: (*lerp(lerp(a, b, s), lerp(d, c, s), t), z); g.quad(PARQ, F(0, 0, 4.42), F(0, 1, 4.42), F(.45, 1, 4.42), F(.45, 0, 4.42)); m.cquad(F(0, 0, 4.42), F(0, 1, 4.42), F(.45, 1, 4.42), F(.45, 0, 4.42)); k = 4
    for i in range(k): t0, t1 = .45+.55*i/k, .45+.55*(i+1)/k; z = 4.42+.58*(i+1)/k; g.quad(WPS, F(t0, 0, z-.145), F(t0, 1, z-.145), F(t0, 1, z), F(t0, 0, z)); g.quad(PARQ, F(t0, 0, z), F(t0, 1, z), F(t1, 1, z), F(t1, 0, z))
    m.cquad(F(.42, 0, 4.42), F(.42, 1, 4.42), F(1, 1, ZG), F(1, 0, ZG)); g.quad(PLA, F(0, 1, 4.4), F(1, 1, 4.4), F(1, 1, ZC), F(0, 1, ZC), None, C); m.cquad(F(0, 1, 4.4), F(1, 1, 4.4), F(1, 1, ZC), F(0, 1, ZC)); g.quad(PLA, F(1, 0, 4.4), F(0, 0, 4.4), F(0, 0, ZC), F(1, 0, ZC), None, C); m.cquad(F(0, 0, 4.4), F(.55, 0, 4.4), F(.55, 0, ZC), F(0, 0, ZC))
    # inner face of the fin and the wall between gallery and terrace
    A_ = [p for p in spline([(28.4, 9.4), (36.2, 5.45), (42.3, 2.45), (46.3, 1.62), (49.4, .75), (51.86, .0)], 7) if p[0] < 39.4]; fw = [(28.3, 9.18)]+offset_path(A_, .05)[1:]; g.strip(PLA, fw, 0, ZC, cell=C); g.strip(PLA, [offset_path(A_, -.36)[0], (28.30, 9.62), (28.12, 9.40), (28.3, 9.18)][::-1], ZG, ZC); [m.cquad((*p, 0), (*q, 0), (*q, ZC), (*p, ZC)) for p, q in zip(fw[:-1], fw[1:])]; g.wall(PLA, (31.0, 14.95), (42.1, 12.95), ZG, ZC, .1, inner=False, cell=C) if False else None; q = [(42.1, 12.98), (31.0, 15.02)]; g.strip(PLA, q, ZG, ZC, cell=C); m.cquad((*q[0], ZG), (*q[1], ZG), (*q[1], ZC), (*q[0], ZC)); g.quad(PLA, (42.1, 12.9, ZG), (42.1, 17.4, ZG), (42.1, 17.4, ZC), (42.1, 12.9, ZC), (-1, 0, 0), C)
    for (u, v, a), sd in zip(((9.6, 12.6, .3), (15.0, 9.6, -.1), (21.1, 11.0, 0.), (26.4, 9.2, .15), (17.4, 2.0, -.2), (25.0, 2.2, .2)), range(6)): showcase(gd, gl, m, u, v, ZG, a, sd)
    for u, v in ((12.4, 6.6), (21.1, 6.0), (18.0, 12.9), (24.6, 12.9)): gd.box(WAL, u, v, ZG+.06, 2.2, .55, .34); gd.box(plain(0, srgb('#5f6468')), u, v, ZG+.40, 2.18, .53, .06); m.cbox(u, v, ZG, 2.2, .55, .46); [m.spot('seat', u+q, v, ZG, -pi/2, h=.46) for q in (-.6, .5)]
    # ---- stair to the upper foyer along the street wall
    u, w, ns = 1.95, 2.2, 32; g.stairs(u, 17.2, ZG, -pi/2, w, ns, (ZU-ZG)/ns, .262, MAR, side=WPS, nose=plain(0, srgb('#5a554e')), rails=None); g.quad(WPS, (u+w/2+.02, 17.2, ZG), (u+w/2+.02, 8.9, ZG), (u+w/2+.02, 8.9, ZU-.3), (u+w/2+.02, 17.2, ZG), (1, 0, 0)) if False else None; g.quad(WPS, (u+w/2, 9.0, ZG), (u+w/2, 14.0, ZG), (u+w/2, 14.0, ZG+1.75), (u+w/2, 9.0, ZG+4.9), (1, 0, 0)); g.quad(WPS, (u-w/2, 9.0, ZG), (u+w/2, 9.0, ZG), (u+w/2, 9.0, ZC), (u-w/2, 9.0, ZC), (0, -1, 0)); m.cwall(u, 11.4, ZG, w, 4.8, 2.0)
    gd.railing([(u+w/2-.04, 17.2), (u+w/2-.04, 8.85)], [ZG+.1, ZU+.05], 'glass', 1.0, pane=GT, rail=plain(1, srgb('#b9bcbd')))
    # ---- upper foyer
    lens = Polygon([(CX+.05+12.2*sin(t), 8.83-12.2*cos(t)) for t in [math.asin(8.6/12.2)*(-1+2*i/24) for i in range(25)]]); op = sbox(.75, 8.75, 3.15, 17.35); lf = unary_union([sbox(q-.95, 15.65, q+.95, 17.45) for q in (36.6, 39.0)]); up = sbox(.5, 3.26, 42.1, 17.4).union(lens).difference(op).difference(lf)
    g.flat(REDC, up, ZU+.014, cell=C); m.cflat(up, ZU+.01); cu = sbox(.5, 3.26, 42.1, 17.4); g.flat(SOFF, cu, 17.88, up=False, cell=C); g.flat(SOFF, lens.difference(sbox(0, 3.26, 50, 20)), 16.6, up=False); g.quad(PLA, (.5, 17.4, ZU), (.5, 14.6, ZU), (.5, 14.6, 17.9), (.5, 17.4, 17.9), (1, 0, 0), C); g.quad(PLA, (.5, 14.6, ZU), (.5, 3.9, ZU), (.5, 3.9, 14.75), (.5, 14.6, 14.75), (1, 0, 0), C); g.quad(PLA, (42.1, 3.3, ZU), (42.1, 17.4, ZU), (42.1, 17.4, 17.9), (42.1, 3.3, 17.9), (-1, 0, 0), C); m.cwall(.4, 10, ZU, .2, 15, 5); m.cwall(42.2, 10, ZU, .2, 15, 5)
    g.strip(WPS, [(.75, 8.75), (3.15, 8.75), (3.15, 17.35)][::-1], ZC, ZU+.014, cell=C); gd.railing([(3.2, 17.3), (3.2, 8.7)], ZU, 'glass', 1.05, pane=GT, rail=plain(1, srgb('#b9bcbd')))
    # bar: island with a lit back shelf
    bx, by = 21.3, 13.2; B = [(bx+4.6*cos(a)*(1 if abs(cos(a)) > .35 else 1), by+1.5*sin(a)) for a in [2*pi*i/36 for i in range(36)]]; g.sweep(WAL, B, [(0, ZU), (0, ZU+1.04)], True, False, 1.); gd.sweep(plain(4, srgb('#2f2b28')), B, [(.10, ZU+1.04), (.10, ZU+1.09), (-.42, ZU+1.09), (-.42, ZU+1.04)], True, True); gl.sweep(WARM, B, [(.012, ZU+.10), (.012, ZU+.14)], True, True); m.cprism(Polygon(B), ZU, ZU+1.1); r = random.Random(6)
    gd.box(WALD, bx, by, ZU, 5.2, .5, 1.0); [gd.box(WALD, bx, by, ZU+1.35+.38*i, 5.0, .34, .03) for i in range(3)]; [gd.tube(BRASS, (bx+q, by, ZU+1.0), (bx+q, by, ZC+4.6), .018, 6) for q in (-2.5, 0, 2.5)]; gl.quad(WARM, (bx-2.4, by-.18, ZU+2.52), (bx+2.4, by-.18, ZU+2.52), (bx+2.4, by-.18, ZU+2.55), (bx-2.4, by-.18, ZU+2.55), (0, -1, 0))
    for lv in range(3):
        for i in range(30): h = r.uniform(.20, .31); gd.cyl(plain(4, srgb(r.choice(['#7a3b1f', '#2f4f33', '#c9a24b', '#8c2f2a', '#d8d6cf', '#34495e', '#a86b2d']))), bx-2.35+.162*i, by+r.uniform(-.08, .08), ZU+1.38+.38*lv, .034, h*.72, 7, top=False); gd.cyl(plain(4, srgb('#3a3632')), bx-2.35+.162*i, by, ZU+1.38+.38*lv+h*.72, .014, h*.28, 5) if i % 2 else None
    for i in range(9): a = rad(-165+18.75*i); p = (bx+5.2*cos(a), by+2.15*sin(a)); stool(gd, p[0], p[1], ZU+.014); m.spot('seat', p[0], p[1], ZU+.01, math.atan2(by-p[1], bx-p[0]), h=.74) if i % 2 else None
    for i in range(7): gd.tube(BLACK, (bx-3.6+1.2*i, by-1.35, ZU+2.55), (bx-3.6+1.2*i, by-1.35, 17.88), .006, 4); gd.cyl(BRASS, bx-3.6+1.2*i, by-1.35, ZU+2.3, .13, .25, 14, r2=.05); gl.poly(WARM, [(bx-3.6+1.2*i+.11*cos(-t), by-1.35+.11*sin(-t), ZU+2.298) for t in [2*pi*q/10 for q in range(10)]], (0, 0, -1))
    m.spot('keeper', bx-1.2, by-.85, ZU+.01, -pi/2, shop='bar'); m.spot('customer', bx-1.0, by-2.2, ZU+.01, pi/2, shop='bar'); m.spot('customer', bx+1.6, by-2.2, ZU+.01, pi/2, shop='bar')
    for u, v in ((7.5, 6.2), (11.2, 9.0), (31.0, 9.0), (34.8, 6.2), (38.6, 9.4), (7.0, 12.6)): sofa_set(gd, m, u, v, ZU+.014, r)
    gl.lamps([(4.5+2.6*i, 5.2+3.9*j) for i in range(15) for j in range(3)], 17.88, .12, rim=WR_); gl.lamps([(5+2.9*i, 15.6) for i in range(12)]+[(12+2.6*i, 12.6) for i in range(7)], ZC, .10, rim=WR_); gl.lamps([on(12.4, rad(a)) for a in range(-164, -20, 12)], 4.58, .10, rim=WR_); gl.lamps([on(8.6, rad(a)) for a in range(-160, -30, 16)]+[(4.8, 10.8), (4.8, 14.6), (4.8, 18.2)], 4.58, .10, rim=WR_)
    m.spot('usher', 13.2+1.5, 16.6, ZG, -pi/2); m.spot('usher', 24.0+1.5, 16.6, ZG, -pi/2); m.spot('usher', 15.6+1.6, 16.5, ZU+.01, -pi/2); m.spot('view', 21.3, -1.0, ZU+.01, -pi/2)
def showcase(g, gl, m, x, y, z, a, sd):
    """glass case with a stage costume of our own on a tailor's dummy"""
    c, d, e = [('#7a2430', '#c9a45a', '#e7ddc8'), ('#24405e', '#d8d2c0', '#a63b32'), ('#3f5a44', '#e0b65a', '#2a2624'), ('#5b3a66', '#d9c9a4', '#c65b3e'), ('#b98a3a', '#2f2b36', '#e9e2d2'), ('#2d2f3b', '#a93f3a', '#dcd3c0')][sd % 6]; A, B, C_ = (plain(0, srgb(k)) for k in (c, d, e))
    with m.at(x, y, z, a):
        g.box(WAL, 0, 0, 0, 1.0, 1.0, .32); m.cwall(0, 0, 0, 1.0, 1.0, 2.4); g.box(BRONZE, 0, 0, 2.28, 1.0, 1.0, .10); gl.quad(WARM, (-.3, .3, 2.278), (.3, .3, 2.278), (.3, -.3, 2.278), (-.3, -.3, 2.278), (0, 0, -1))
        for p, q in (((-.49, -.49), (.49, -.49)), ((.49, -.49), (.49, .49)), ((.49, .49), (-.49, .49)), ((-.49, .49), (-.49, -.49))): g.quad(GT, (*p, .32), (*q, .32), (*q, 2.28), (*p, 2.28)); g.box(BRONZE, p[0], p[1], .32, .025, .025, 1.96, faces='nsew')
        skirt = sd % 2 == 0; g.lathe(A, 0, 0, [(.34, .40), (.33, .42), (.24, .85), (.155, 1.18)] if skirt else [(.20, .62), (.21, .64), (.19, .95), (.155, 1.18)], 18); g.lathe(B, 0, 0, [(.155, 1.18), (.165, 1.20), (.15, 1.24)], 18); g.lathe(A.k(.94), 0, 0, [(.15, 1.24), (.18, 1.38), (.19, 1.50), (.13, 1.60), (.055, 1.65), (.055, 1.72)], 18); g.cyl(B, 0, 0, 1.655, .066, .05, 12); g.lathe(OAK, 0, 0, [(.05, 1.72), (.085, 1.78), (.10, 1.87), (.08, 1.95), (.0, 1.985)], 14)
        for s in (-1, 1): g.pipe(A.k(.9), [(s*.17, 0, 1.55), (s*.27, -.02, 1.30), (s*.25, -.13, 1.06)], .055, 8, True); g.cyl(C_, s*.25, -.13, 1.04, .062, .05, 8)
        if skirt: g.lathe(C_, 0, 0, [(.345, .40), (.345, .47), (.325, .47)], 18)
        else: [g.cyl(BLACK, s*.09, 0, .32, .07, .34, 10) for s in (-1, 1)]
        if sd % 3 == 0: g.cyl(C_, 0, 0, 1.90, .19, .015, 18); g.cyl(C_, 0, 0, 1.91, .11, .12, 14)
        elif sd % 3 == 1: g.lathe(B, 0, 0, [(.115, 1.90), (.125, 1.94), (.06, 2.12), (.0, 2.14)], 14)
        g.box(BRONZE, .0, -.505, .10, .22, .012, .12)
def stool(g, x, y, z): g.cyl(VELV[0], x, y, z+.70, .19, .07, 14); g.tube(STEEL, (x, y, z), (x, y, z+.70), .022, 6); g.cyl(STEEL, x, y, z, .20, .02, 14); g.pipe(STEEL, [(x+.15*cos(t), y+.15*sin(t), z+.26) for t in [2*pi*i/8 for i in range(8)]], .010, 4, closed=True)
def sofa_set(g, m, x, y, z, r):
    a = r.uniform(0, 6.28); c = plain(0, srgb(r.choice(['#7b7f86', '#8a2a2e', '#5f6a5a', '#a08f78']))); g.cyl(plain(4, srgb('#3a332d')), x, y, z+.40, .42, .03, 22); g.tube(STEEL, (x, y, z), (x, y, z+.4), .03, 6); g.cyl(STEEL, x, y, z, .26, .015, 16); m.cbox(x, y, z, .6, .6, .42)
    for i in range(3):
        t = a+2*pi*i/3; p, q = x+1.0*cos(t), y+1.0*sin(t)
        with m.at(p, q, z, t+pi): g.bevel(c, .02, 0, .16, .62, .68, .26, .05); g.bevel(c.k(.94), -.30, 0, .16, .16, .68, .60, .05); [g.bevel(c.k(.97), .0, s*.34, .16, .56, .12, .42, .04) for s in (-1, 1)]; [g.box(BRONZE, u, v, 0, .04, .04, .16) for u in (-.28, .26) for v in (-.3, .3)]; m.cbox(-.05, 0, 0, .7, .75, .6); m.spot('seat', .04, 0, 0, 0., h=.42)
# ===================================================================================================================== long foyer along the square
def longfoyer(m):
    g = m.group('wing', far=170, indoor=1.1); gd = m.group('wing_d', far=95, indoor=1.1); gl = m.group('wing_g', far=170, indoor=1.1); C = 2.1; u0, u1, v0, v1, zc = 42.62, 48.55, 5.5, 65.3, 3.58; r = random.Random(17)
    g.flat(MAR, sbox(u0, v0, u1, v1), .001, cell=C); g.flat(SOFF, sbox(u0, v0, u1, v1), zc, up=False, cell=C); m.cflat(sbox(u0-.6, v0, u1+.3, v1), 0.); g.quad(PLA, (u1, v1, 0), (u0, v1, 0), (u0, v1, zc), (u1, v1, zc), (0, -1, 0), C); g.quad(PLA, (u0, v0, 0), (u1, v0, 0), (u1, v0, zc), (u0, v0, zc), (0, 1, 0), C)
    g.wall(PLA, (u0, v0), (u0, v1), 0, zc, .1, [(1.0, 7.8, 0, 3.25)], inner=False, reveal=WPS, cell=C); m.cwall(u0-.1, (13.3+v1)/2, 0, .2, v1-13.3, zc); gl.lamps([(44.1+2.4*a, 7+2.45*b) for a in range(2) for b in range(24)], zc, .10, rim=WR_); gl.strip_light((42.95, 14), (42.95, 46), zc-.006, .10, WARM)
    # box office: timber recess with four desks behind glass
    b0, b1 = 19.0, 27.4; g.box(OAK, u0+.02, (b0+b1)/2, 0, .04, b1-b0+.6, 3.2, faces='e', cell=C); g.box(WAL, 44.35, (b0+b1)/2, 0, .12, b1-b0, .98, cell=1.2); gd.box(WPS, 44.35, (b0+b1)/2, .98, .62, b1-b0+.1, .05); gd.quad(GG, (44.42, b0, 1.12), (44.42, b1, 1.12), (44.42, b1, 2.25), (44.42, b0, 2.25)); gd.box(BRONZE, 44.42, (b0+b1)/2, 2.25, .06, b1-b0, .05); g.box(WAL, 44.0, (b0+b1)/2, 2.62, .9, b1-b0, .5, cell=1.2); wide(gd, WPS, Frame((44.47, (b0+b1)/2, 2.70), 0.), 'קופות', .34, 1.5, 0, .01, .03, .2, .12, BRONZE); m.cwall(44.3, (b0+b1)/2, 0, .7, b1-b0, 2.4)
    for i in range(5): gd.box(BRONZE, 44.42, b0+(b1-b0)*i/4, 1.03, .05, .05, 1.24, faces='nsew')
    for i in range(4): v = b0+(b1-b0)*(i+.5)/4; gd.box(BLACK, 44.05, v+.35, 1.03, .03, .46, .32, .2); gl.quad(COOL, (44.03, v+.55, 1.07), (44.03, v+.15, 1.07), (44.03, v+.15, 1.31), (44.03, v+.55, 1.31), (-1, 0, 0)); chair2(gd, 43.35, v, 0, 0., r); (m.spot('keeper', 43.5, v, 0, 0., shop='tickets'), m.spot('customer', 45.1, v, 0, pi, shop='tickets')) if i in (0, 2, 3) else None; gl.quad(glow((255, 224, 170)), (44.478, v-.5, 2.66), (44.478, v+.5, 2.66), (44.478, v+.5, 2.64), (44.478, v-.5, 2.64), (1, 0, 0)) if False else None
    for i, v in enumerate((31.0, 34.2, 37.4, 40.6)): poster(m, gd, Frame((u0+.03, v, .7), 0.), 1.5, 2.25, 120+i); gd.lamps([(u0+.7, v)], zc, .08, rim=WR_)
    # queue posts with red ropes
    for v in (20.2, 22.4, 24.6, 26.8): gd.tube(BRASS, (46.3, v, 0), (46.3, v, .95), .022, 8); gd.cyl(BRASS, 46.3, v, 0, .15, .02, 16); gd.cyl(BRASS, 46.3, v, .95, .035, .05, 10)
    for v in (20.2, 22.4, 24.6): gd.pipe(VELV[0], [(46.3, v+2.2*t, .90-.9*(t-t*t)) for t in [i/8 for i in range(9)]], .018, 6)
    # cafe
    c0, c1 = 50.6, 59.4; g.box(OAK, 44.6, (c0+c1)/2, 0, .62, c1-c0, 1.0, cell=1.2); gd.box(plain(4, srgb('#d9d5ca')), 44.62, (c0+c1)/2, 1.0, .78, c1-c0+.1, .05); m.cbox(44.6, (c0+c1)/2, 0, .7, c1-c0, 1.1); g.box(WALD, u0+.25, (c0+c1)/2, 0, .45, c1-c0, .95); g.box(world(29, (232, 234, 230)), u0+.03, (c0+c1)/2, .95, .04, c1-c0, 2.55, faces='e')
    for z in (1.5, 1.95): gd.box(OAK, u0+.2, (c0+c1)/2, z, .3, c1-c0-.4, .035)
    for lv, z in enumerate((1.535, 1.985)):
        v = c0+.35
        while v < c1-.3: h = r.uniform(.10, .26); gd.cyl(plain(4, srgb(r.choice(['#efece4', '#efece4', '#7a3b1f', '#33543c', '#c9a24b', '#8c2f2a', '#c8ccd0']))), u0+.2, v, z, r.uniform(.035, .055), h, 9); v += r.uniform(.12, .24)
    gd.bevel(plain(2, (200, 202, 204)), u0+.35, 57.6, .97, .55, .95, .50, .04); gd.box(BLACK, u0+.62, 57.6, 1.15, .02, .7, .12); gd.box(plain(1, srgb('#b9b2a6')), u0+.35, 56.4, .97, .35, .35, .55)          # coffee machine, grinder
    gd.box(ALU, 44.62, 52.6, 1.05, .6, 1.7, .04); gd.box(ALU, 44.62, 52.6, 1.46, .5, 1.7, .03); [gd.quad(GG, (x, 51.75, 1.09), (x, 53.45, 1.09), (x, 53.45, 1.46), (x, 51.75, 1.46)) for x in (44.90, 44.36)]
    for i in range(9): gd.cyl(plain(0, srgb(r.choice(['#c98a4a', '#e2c9a2', '#7b4a2b', '#d97a6a', '#f0e6d2']))), 44.5+.2*(i % 2), 51.9+.175*i, 1.09, .07, r.uniform(.04, .10), 12)
    wide(gd, WPS, Frame((44.95, (c0+c1)/2, 2.72), 0.), 'קפה הבימה', .30, 2.4, 0, .01, .03, .2, .12, BRONZE); g.box(WAL, 44.6, (c0+c1)/2, 2.6, .66, c1-c0, .5, cell=1.2)
    for i in range(6): v = c0+.9+1.42*i; gd.tube(BLACK, (45.2, v, 2.05), (45.2, v, zc), .006, 4); gd.cyl(plain(1, srgb('#e9e2d2')), 45.2, v, 1.86, .15, .20, 14, r2=.06); gl.poly(WARM, [(45.2+.12*cos(-t), v+.12*sin(-t), 1.858) for t in [2*pi*q/10 for q in range(10)]], (0, 0, -1))
    m.spot('keeper', 43.7, 55.0, 0, 0., shop='cafe'); m.spot('keeper', 43.7, 52.4, 0, 0., shop='cafe'); m.spot('customer', 45.6, 54.6, 0, pi, shop='cafe'); m.spot('customer', 45.6, 56.4, 0, pi, shop='cafe')
    for i, v in enumerate((45.4, 48.5, 52.3, 55.3, 58.4, 61.5)): tableset(gd, m, 47.3, v, .001, r, 3 if i % 2 else 4)       # the door at v 50.4 keeps a lane of 1.6 m on both sides
    for i in range(3): tableset(gd, m, 44.6, 61.0+1.75*i, .001, r, 2)
    for v in (15.6, 34.6, 43.0): gd.box(OAK, 47.4, v, .05, .6, 2.6, .37); gd.box(VELV[1], 47.4, v, .42, .58, 2.58, .06); m.cbox(47.4, v, 0, .6, 2.6, .46); [m.spot('seat', 47.4, v+k, 0, 0., h=.46) for k in (-.8, .1, .9)]
    m.spot('guard', 47.4, 11.0, 0, 0.); m.spot('guard', 47.6, 32.0, 0, -.4); m.spot('door', 49.2, 12.9, 0, pi, what='foyer'); m.spot('door', 49.2, 50.4, 0, pi, what='cafe'); m.spot('view', 45.6, 40., 0, -pi/2)
    # outdoors under the canopy: high white tables, chairs, menu stands
    go = m.group('canopy', far=120); WH = plain(1, srgb('#e6e4dd'))
    for v in (47.4, 53.1, 55.7, 58.3, 60.9):
        go.cyl(WH, 51.0, v, .73, .36, .025, 20); go.tube(WH, (51.0, v, 0), (51.0, v, .73), .03, 6); go.cyl(WH, 51.0, v, 0, .24, .015, 16); m.cbox(51.0, v, 0, .5, .5, .75)
        for t in (pi/2, -pi/2, pi): x, y = 51.0+.75*cos(t), v+.75*sin(t); chair_o(go, x, y, t+pi, WH); m.spot('seat', x, y, 0, t+pi, h=.45)
    for v in (21.0, 24.6): go.cyl(WH, 51.1, v, 1.05, .34, .03, 20); go.tube(WH, (51.1, v, 0), (51.1, v, 1.05), .03, 6); go.cyl(WH, 51.1, v, 0, .26, .015, 16); m.cbox(51.1, v, 0, .4, .4, 1.08); m.spot('stand', 51.1, v+.6, 0, -pi/2); m.spot('stand', 51.1, v-.6, 0, pi/2)
def chair_o(g, x, y, a, mat):
    with g.m.at(x, y, 0, a): g.box(mat, 0, 0, .43, .42, .42, .028); g.box(mat, -.205, 0, .56, .022, .40, .30); [g.box(mat, u, v, 0, .024, .024, .43 if u > 0 else .84, 0, 'nsew') for u, v in ((-.18, -.18), (.18, -.18), (.18, .18), (-.18, .18))]
def chair2(g, x, y, z, a, r, seat=None):
    with g.m.at(x, y, z, a): g.bevel(seat or plain(0, srgb('#3b3f45')), 0, 0, .43, .44, .44, .06, .02); g.box(seat or plain(0, srgb('#3b3f45')), -.21, 0, .58, .04, .40, .36); g.tube(STEEL, (0, 0, 0), (0, 0, .43), .03, 6); [g.box(BLACK, .16*cos(t), .16*sin(t), 0, .34, .04, .04, t) for t in (.4, 1.66, 2.92)]
def tableset(g, m, x, y, z, r, n):
    g.cyl(plain(1, srgb('#e6e1d6')), x, y, z+.72, .35, .03, 20); g.tube(BRONZE, (x, y, z), (x, y, z+.72), .03, 6); g.cyl(BRONZE, x, y, z, .22, .015, 16); m.cbox(x, y, z, .5, .5, .75); a0 = r.uniform(0, 1.5)
    for i in range(n):
        a = a0+2*pi*i/n; X, Y = x+.70*cos(a), y+.70*sin(a)
        with m.at(X, Y, z, a+pi): g.box(OAK, 0, 0, .44, .40, .40, .03); g.box(OAK, -.19, 0, .62, .025, .40, .22); [g.box(BRONZE, u, v, 0, .025, .025, .44 if u > 0 else .84, 0, 'nsew') for u, v in ((-.18, -.18), (.17, -.18), (.17, .18), (-.18, .18))]; m.spot('seat', 0, 0, 0, 0., h=.45)
    if r.random() < .7: g.cyl(plain(1, srgb('#f2efe8')), x+.12, y-.08, z+.75, .035, .07, 10); g.cyl(plain(1, srgb('#f2efe8')), x-.14, y+.1, z+.75, .07, .012, 12)
# ===================================================================================================================== hall
RISE = [0.]+[.10]*5+[.20]*8+[.322]*8; RZ = list(np.cumsum(RISE)); RF = lambda i: 40.0+.92*i                       # stalls: 22 rows
BF = lambda j: 51.9+.95*j; BZ = lambda j: ZU-.30*(8-j)                                                            # balcony: 8 rows
def half(R): return math.asin(HW/R)
def hall(m):
    g = m.group('hall', far=62, indoor=.92); gs = m.group('seats', far=52, indoor=.92); gd = m.group('hall_d', far=56, indoor=.92); gl = m.group('hall_g', far=60, indoor=.92); n = 16; r = random.Random(33); C = 1.9
    def band(mat, R0, R1, z, k0=-1., k1=1., n=n):                     # floor between two arcs
        for i in range(n): a, b = k0+(k1-k0)*i/n, k0+(k1-k0)*(i+1)/n; g.quad(mat, (*pol(R1, half(R1)*a), z), (*pol(R1, half(R1)*b), z), (*pol(R0, half(R0)*b), z), (*pol(R0, half(R0)*a), z), (0, 0, 1))
    def face(mat, R, z0, z1, gg=None, n=n, inward=True):               # curved front, seen from the stage
        for i in range(n): a, b = -1+2*i/n, -1+2*(i+1)/n; P = pol(R, half(R)*a), pol(R, half(R)*b); q = ((*P[1], z0), (*P[0], z0), (*P[0], z1), (*P[1], z1)); (gg or g).quad(mat, *(q if inward else q[::-1]))
    CARP = world(16, (120, 78, 80)); band(CARP, 37.9, RF(0), 0.); fl = [(37.9, 0.)]
    for i in range(22):
        band(CARP, RF(i), RF(i+1), RZ[i]); m_ = RZ[i]-(RZ[i-1] if i else 0)
        if i and m_ > 0: face(CARP.k(.8), RF(i), RZ[i-1], RZ[i])
    zt = ZG; face(CARP.k(.8), RF(22), RZ[21], zt); rear = Polygon([pol(RF(22), half(RF(22))*(-1+2*i/n)) for i in range(n+1)][::1]+[(UC+HW, V0H), (UC-HW, V0H)]).buffer(0); g.flat(CARP, rear, zt, cell=C)
    # collision: one slope per part of the rake
    def slope(R0, z0, R1, z1):
        for i in range(8): a, b = -1+2*i/8, -1+2*(i+1)/8; m.cquad((*pol(R1, half(R1)*a), z1), (*pol(R1, half(R1)*b), z1), (*pol(R0, half(R0)*b), z0), (*pol(R0, half(R0)*a), z0))
    slope(37.9, 0, RF(0), 0); slope(RF(0), 0., RF(5), RZ[5]); slope(RF(5), RZ[5], RF(13), RZ[13]); slope(RF(13), RZ[13], RF(22), zt); m.cflat(rear, zt)
    # steps in the aisles with small lights
    for i in range(1, 23):
        z1 = RZ[i] if i < 22 else zt; z0 = RZ[i-1]; h = z1-z0
        for sg in (-1, 1):
            for s0, s1 in ((3.62, 4.62), (9.15, 10.45)):
                a, b = sorted((sg*s0/RF(i), sg*s1/RF(i))); R1 = RF(i); R0 = R1-.42
                if h > .25: q = z0+h/2; g.quad(CARP.k(1.05), (*pol(R1, a), q), (*pol(R1, b), q), (*pol(R0, b), q), (*pol(R0, a), q), (0, 0, 1)); g.quad(CARP.k(.8), (*pol(R0, b), z0), (*pol(R0, a), z0), (*pol(R0, a), q), (*pol(R0, b), q)); gl.quad(WARM.k(.8), (*pol(R0-.004, b), q-.035), (*pol(R0-.004, a), q-.035), (*pol(R0-.004, a), q-.015), (*pol(R0-.004, b), q-.015))
                if h > .15: gl.quad(WARM.k(.8), (*pol(R1-.004, b), z1-.035), (*pol(R1-.004, a), z1-.035), (*pol(R1-.004, a), z1-.015), (*pol(R1-.004, b), z1-.015))
    # seats
    def seat(R, s, z):
        t = s/R; x, y = pol(R, t); a = pi/2+t; c = VELV[r.randrange(3)].k(r.uniform(.9, 1.08)); cn, sn = cos(a), sin(a); P = lambda u, v, h: (x+u*cn-v*sn, y+u*sn+v*cn, z+h); Q = gs.quad
        Q(c, P(-.06, -.24, .44), P(.42, -.24, .47), P(.42, .24, .47), P(-.06, .24, .44)); Q(c.k(.85), P(.42, -.24, .33), P(.42, .24, .33), P(.42, .24, .47), P(.42, -.24, .47)); Q(c.k(.95), P(-.05, -.245, .40), P(-.05, .245, .40), P(-.17, .245, 1.0), P(-.17, -.245, 1.0)); Q(WALD, P(-.13, .245, .30), P(-.13, -.245, .30), P(-.24, -.245, 1.0), P(-.24, .245, 1.0)); Q(c, P(-.17, -.245, 1.0), P(-.17, .245, 1.0), P(-.24, .245, 1.0), P(-.24, -.245, 1.0), (0, 0, 1))
        for v in (-.245, .245): Q(c.k(.8), P(-.24, v, .98), P(-.13, v, .40), P(-.05, v, .40), P(-.17, v, .98)) if v < 0 else Q(c.k(.8), P(-.17, v, .98), P(-.05, v, .40), P(-.13, v, .40), P(-.24, v, .98))
        v0, v1 = -.30, -.25; Q(WAL, P(-.22, v0, 0), P(.32, v0, 0), P(.32, v0, .62), P(-.22, v0, .62)); Q(WAL, P(.32, v1, 0), P(-.22, v1, 0), P(-.22, v1, .62), P(.32, v1, .62)); Q(WAL, P(-.22, v0, .62), P(.32, v0, .62), P(.32, v1, .62), P(-.22, v1, .62)); Q(WAL, P(.32, v0, 0), P(.32, v1, 0), P(.32, v1, .62), P(.32, v0, .62)); return x, y, a
    ns = 0; S = [(k-6)*.55 for k in range(13)]+[sg*(4.95+.55*k) for sg in (-1, 1) for k in range(8)]
    for i in range(22):
        for s in S:
            x, y, a = seat(RF(i)+.66, s, RZ[i]); ns += 1
            if (ns*7) % 3 == 0: m.spot('seat', x, y, RZ[i], a, h=.46)
    for i in range(0, 22):                                             # seats stop people: one low wall per block and row
        for s0, s1 in ((-3.6, 3.6), (4.65, 9.1), (-9.1, -4.65)):
            if i % 2: continue
            R = RF(i)+.55; a, b = pol(R, s0/R), pol(R, s1/R); m.cwall((a[0]+b[0])/2, (a[1]+b[1])/2, RZ[i], hypot(b[0]-a[0], b[1]-a[1]), .25, .8, math.atan2(b[1]-a[1], b[0]-a[0]))
    # ---- balcony
    for j in range(8):
        band(CARP, BF(j), BF(j+1), BZ(j), n=n)
        if j: face(CARP.k(.8), BF(j), BZ(j-1), BZ(j))
        for s in S: seat(BF(j)+.68, s, BZ(j)); ns += 1; (m.spot('seat', *pol(BF(j)+.68, s/(BF(j)+.68)), BZ(j), pi/2+s/(BF(j)+.68), h=.46) if (ns*5) % 4 == 0 else None)
    face(CARP.k(.8), BF(8), BZ(7), ZU+.01); rb = Polygon([pol(BF(8), half(BF(8))*(-1+2*i/n)) for i in range(n+1)]+[(UC+HW, V0H), (UC-HW, V0H)]).buffer(0); g.flat(CARP, rb, ZU+.01, cell=C); m.cflat(rb, ZU+.01); slope(BF(0)-.2, BZ(0), BF(8), ZU)
    for j in range(1, 9):                                              # aisle half steps
        z1 = BZ(j) if j < 8 else ZU; z0 = BZ(j-1)
        for sg in (-1, 1):
            for s0, s1 in ((3.62, 4.62), (9.15, 10.45)): a, b = sorted((sg*s0/BF(j), sg*s1/BF(j))); R1 = BF(j); R0 = R1-.42; q = (z0+z1)/2; g.quad(CARP.k(1.05), (*pol(R1, a), q), (*pol(R1, b), q), (*pol(R0, b), q), (*pol(R0, a), q), (0, 0, 1)); g.quad(CARP.k(.8), (*pol(R0, b), z0), (*pol(R0, a), z0), (*pol(R0, a), q), (*pol(R0, b), q)); gl.quad(WARM.k(.8), (*pol(R0-.004, b), q-.035), (*pol(R0-.004, a), q-.035), (*pol(R0-.004, a), q-.015), (*pol(R0-.004, b), q-.015))
    Rp = 51.55; zb = 7.72; zp_ = 8.98; face(WAL, Rp, zb, zp_); face(PLA.k(.6), Rp+.18, BZ(0), zp_, inward=False); band(WALD, Rp, Rp+.18, zp_); band(CARP, Rp+.18, BF(0), BZ(0)); face(BRONZE, Rp-.02, zb, zb+.10); face(WARM, Rp-.03, zb+.16, zb+.20, gl); face(WALD, Rp-.012, zp_-.15, zp_); gd.pipe(BRASS, [(*pol(Rp+.09, half(Rp)*(-1+2*i/24)), zp_+.17) for i in range(25)], .028, 6); [gd.tube(BRASS, (*pol(Rp+.09, half(Rp)*(-1+2*(i+.5)/16)), zp_), (*pol(Rp+.09, half(Rp)*(-1+2*(i+.5)/16)), zp_+.17), .014, 5) for i in range(16)]
    for i in range(24): a, b = half(Rp)*(-1+2*i/24), half(Rp)*(-1+2*(i+1)/24); m.cquad((*pol(Rp, a), zb), (*pol(Rp, b), zb), (*pol(Rp, b), zp_+.2), (*pol(Rp, a), zp_+.2))
    for i in range(n):                                                 # soffit of the balcony: sloping, then level
        a, b = -1+2*i/n, -1+2*(i+1)/n; Pq = lambda R, k, z: (*pol(R, half(R)*k), z)
        for R0, z0, R1, z1 in ((Rp, zb, 54.6, 8.45), (54.6, 8.45, 57.6, 9.1), (57.6, 9.1, 60.6, 9.6)): g.quad(plain(0, srgb('#cbb9a2')), Pq(R0, a, z0), Pq(R0, b, z0), Pq(R1, b, z1), Pq(R1, a, z1)); m.cquad(Pq(R0, a, z0), Pq(R0, b, z0), Pq(R1, b, z1), Pq(R1, a, z1)) if i % 2 == 0 and False else None
    g.flat(plain(0, srgb('#cbb9a2')), Polygon([pol(60.6, half(60.6)*(-1+2*i/n)) for i in range(n+1)]+[(UC+HW, V0H), (UC-HW, V0H)]).buffer(0), 9.6, up=False); gl.lamps([(UC-9+2.25*i, 18.4) for i in range(9)], 9.6, .09, rim=WR_); gl.lamps([pol(55.9, (i-4)*.041) for i in range(9)], 7.96, .08, rim=WR_) if False else None
    # ---- walls
    for sg in (-1, 1):                                                 # folded timber panels with light in every second fold
        u = UC+sg*HW; P = []; v = V0H; k = 0
        while v < V1H-.3: e = min(v+2.32, V1H); P += [(u, v), (u-sg*.42, e-.24)]; k += 1; v = e
        P.append((u, V1H)); dv = (38.3, 40.1); segs = list(zip(P[:-1], P[1:]))
        for i, (a, b) in enumerate(segs):
            q0, q1 = (a, b) if sg < 0 else (b, a); door = a[1] < dv[1] and b[1] > dv[0]; z0 = 2.5 if door else -.02; q0, q1 = q1, q0; g.wall(WAL if i % 2 == 0 else WALD, q0, q1, z0, 17.2, .05, inner=False, cell=C)
            if i % 2 and i % 4 == 1 and not door: c = lerp(a, b, .45); w_ = .10; gl.quad(WARMS, *[(c[0]-sg*.012+(b[0]-a[0])*q*.35, c[1]+(b[1]-a[1])*q*.35, z) for q, z in ((-.5, 5.2 if a[1] < 28 else 2.6), (.5, 5.2 if a[1] < 28 else 2.6), (.5, 14.6), (-.5, 14.6))])
        for v0, v1, z0 in ((V0H, dv[0], -.02), (dv[1], V1H, -.02), (dv[0], dv[1], 2.45)): m.cwall(u+sg*.1, (v0+v1)/2, z0, .2, v1-v0, 17-z0)
        g.box(BRONZE, u-sg*.10, dv[0]-.06, 0, .9, .10, 2.5); g.box(BRONZE, u-sg*.10, dv[1]+.06, 0, .9, .10, 2.5); g.box(BRONZE, u-sg*.10, (dv[0]+dv[1])/2, 2.42, .9, dv[1]-dv[0]+.2, .10); x0, x1 = sorted((u+sg*.62, u-sg*.5)); g.flat(CARP, sbox(x0, dv[0], x1, dv[1]), .004); m.cflat(sbox(x0-.2, dv[0], x1+.2, dv[1]), 0.); f = -sg; gd.box(BLACK, u-sg*.56, 39.2, 2.60, .06, .66, .24); q = u-sg*.595; Z = ((38.93, 39.47) if f > 0 else (39.47, 38.93)); gl.quad(EXITG, (q, Z[0], 2.65), (q, Z[1], 2.65), (q, Z[1], 2.79), (q, Z[0], 2.79), (f, 0, 0))
        for kx, (vv, zz) in enumerate(((30.6, 7.1), (33.5, 6.3), (36.4, 5.5))):          # three small boxes on each side
            o = .95; B = [(u, vv-1.25), (u-sg*o, vv-1.05), (u-sg*o, vv+1.05), (u, vv+1.25)]; B = B if sg > 0 else B[::-1]; B = B[::-1]; pb = Polygon(B); g.prism(WAL, pb, zz-.28, zz, top=CARP); g.sweep(WAL, B, [(.0, zz-.28), (.0, zz+.82), (-.10, zz+.82), (-.10, zz)], smooth=False); gl.sweep(WARM, B, [(.01, zz-.20), (.01, zz-.17)], smooth=False); m.cprism(pb, zz-.3, zz+.85)
            for q in (-.55, .1, .7): x, y, a = 0, 0, 0; gd.box(VELV[1], u-sg*.42, vv+q, zz, .42, .46, .46); gd.box(VELV[1], u-sg*.18, vv+q, zz+.4, .10, .46, .55)
    D1 = [13.2, 18.6, 24.0, 29.4]; D2 = [15.6, 27.0]; h1 = [(UC+HW-d-.95, UC+HW-d+.95, ZG, ZG+2.4) for d in D1]; h2 = [(UC+HW-d-.95, UC+HW-d+.95, ZU, ZU+2.4) for d in D2]
    g.wall(WAL, (UC+HW, V0H), (UC-HW, V0H), ZG-.1, 9.62, .05, h1+[(7.0, 14.2, 7.85, 9.1)], inner=False, reveal=BRONZE, cell=C); g.wall(WAL, (UC+HW, V0H), (UC-HW, V0H), ZU-.05, 17.2, .05, h2+[(6.6, 14.6, 14.2, 15.4)], inner=False, reveal=BRONZE, cell=C)
    for z0, z1, a, b in ((7.85, 9.1, 7.0, 14.2), (14.2, 15.4, 6.6, 14.6)): gd.quad(plain(4, (16, 18, 20)), (UC+HW-a, V0H-.04, z0), (UC+HW-b, V0H-.04, z0), (UC+HW-b, V0H-.04, z1), (UC+HW-a, V0H-.04, z1), (0, 1, 0)); gl.quad(COOL.k(.35), (UC+1.2, V0H-.03, z0+.25), (UC+.4, V0H-.03, z0+.25), (UC+.4, V0H-.03, z0+.5), (UC+1.2, V0H-.03, z0+.5), (0, 1, 0)); gd.box(BRONZE, UC+HW-(a+b)/2, V0H+.02, z0-.08, b-a+.1, .10, .08)
    for z, D in ((ZG, D1), (ZU, D2)):
        for d in D: gd.box(BLACK, d, V0H+.05, z+2.56, .62, .06, .22); gl.quad(EXITG, (d+.24, V0H+.085, z+2.60), (d-.24, V0H+.085, z+2.60), (d-.24, V0H+.085, z+2.74), (d+.24, V0H+.085, z+2.74), (0, 1, 0)); g.flat(CARP, sbox(d-.95, 17.36, d+.95, V0H+.02), z+.008); m.cflat(sbox(d-.95, 17.2, d+.95, V0H+.2), z+.005)
    # ---- ceiling: dark void, pale curved sails, two bridges with lamps
    g.flat(BLK, sbox(UC-HW-.1, V0H, UC+HW+.1, V1H), 17.2, up=False); SAIL = plain(0, srgb('#d8c9b2'))
    for k, (v, z, tl) in enumerate(((20.4, 15.6, -.02), (24.1, 15.3, .04), (27.8, 14.8, .10), (31.5, 14.1, .16), (35.2, 13.2, .22), (38.9, 12.1, .28))):
        d = 1.45; pr = [(-9.9, .0), (-8.6, -.34), (-5.5, -.10), (-2.6, .16), (0, .24), (2.6, .16), (5.5, -.10), (8.6, -.34), (9.9, .0)]
        for (a, za), (b, zb_) in zip(pr[:-1], pr[1:]):
            for q0, q1 in ((-d, 0), (0, d)): f = lambda q: -sin(tl)*q-.10*(1-(q/d)**2); g.quad(SAIL, (UC+a, v+q1, z+za+f(q1)), (UC+b, v+q1, z+zb_+f(q1)), (UC+b, v+q0, z+zb_+f(q0)), (UC+a, v+q0, z+za+f(q0)))
            e = d; ff = lambda q: -sin(tl)*q; g.quad(WALD, (UC+a, v+e, z+za+ff(e)), (UC+b, v+e, z+zb_+ff(e)), (UC+b, v+e, z+zb_+ff(e)+.10), (UC+a, v+e, z+za+ff(e)+.10)); g.quad(WALD, (UC+b, v-e, z+zb_+ff(-e)), (UC+a, v-e, z+za+ff(-e)), (UC+a, v-e, z+za+ff(-e)+.10), (UC+b, v-e, z+zb_+ff(-e)+.10)); gl.quad(WARM.k(.9), (UC+b, v-e+.02, z+zb_+ff(-e)+.12), (UC+a, v-e+.02, z+za+ff(-e)+.12), (UC+a, v-e+.10, z+za+ff(-e)+.12), (UC+b, v-e+.10, z+zb_+ff(-e)+.12), (0, 0, -1))
    for v, z in ((33.35, 13.25), (37.05, 12.1)):
        for s in (-.32, .32): gd.tube(BLACK, (UC-9.6, v+s, z), (UC+9.6, v+s, z), .035, 6)
        for i in range(12): x = UC-8.8+1.6*i; spotl(gd, gl, x, v, z-.05, pi/2+(UC-x)*.02, -.62)
    # ---- opening of the stage
    p0, p1, zp = 14.3, 28.3, 9.3; g.wall(plain(0, srgb('#2a2320')), (UC+HW, V1H), (UC-HW, V1H), -.02, 17.2, .3, [(UC+HW-p1, UC+HW-p0, -.02, zp)], inner=BLK, reveal=BRONZE, cell=C) if False else None
    for a, b, z0, z1 in ((UC-HW-.1, p0-.28, -.02, 17.2), (p1+.28, UC+HW+.1, -.02, 17.2), (p0-.28, p1+.28, zp+.28, 17.2)): g.quad(world(30, (66, 56, 52)), (a, V1H, z0), (b, V1H, z0), (b, V1H, z1), (a, V1H, z1), (0, -1, 0), C)
    for a in (p0-.14, p1+.14): g.box(BRASS.k(.55), a, V1H+.02, 0, .28, .34, zp); m.cwall(a+(-1.9 if a < UC else 1.9), V1H+.2, 0, 3.8, .4, 9.)
    g.box(BRASS.k(.55), UC, V1H+.02, zp, p1-p0+.56, .34, .28); [gd.box(BRASS.k(.8), a, V1H-.17, 0, .05, .04, zp) for a in (p0-.24, p1+.24)]
    stage(m, g, gd, gl, r, p0, p1, zp); print('seats', ns); return ns
def spotl(g, gl, x, y, z, a, tilt, col=None):
    """theatre lamp on a bar: can with a lens, looking along a and down by tilt"""
    d = (cos(a)*cos(tilt), sin(a)*cos(tilt), sin(tilt)); p = (x, y, z-.22); q = tuple(p[i]+d[i]*.34 for i in range(3)); g.pipe(BLACK, [tuple(p[i]-d[i]*.1 for i in range(3)), q], .105, 8, True); g.box(BLACK, x, y, z-.24, .03, .26, .26, a); e = tuple(q[i]+d[i]*.006 for i in range(3)); s = (-sin(a), cos(a), 0); u = (d[1]*s[2]-d[2]*s[1], d[2]*s[0]-d[0]*s[2], d[0]*s[1]-d[1]*s[0])
    gl.poly(col or glow((255, 236, 200)), [tuple(e[i]+.085*(s[i]*cos(-t)+u[i]*sin(-t)) for i in range(3)) for t in [2*pi*k/8 for k in range(8)]], d)
def stage(m, g, gd, gl, r, p0, p1, zp):
    """stage with open red curtain and a set of our own: a roof terrace over the city at dusk"""
    zs = .95; C = 1.5; S0, S1 = 12.9, 31.0; vb = 57.6; fr = [pol(38.0, half(38.0)*.78*(-1+2*i/14)) for i in range(15)]; ap = Polygon(fr+[(S1, 43.4), (S1, vb), (S0, vb), (S0, 43.4)]).buffer(0); g.flat(STB, ap, zs, cell=C); m.cflat(ap, zs); g.strip(WALD, fr, 0, zs); gd.sweep(BRASS.k(.8), fr, [(.02, zs-.06), (.02, zs), (-.05, zs)], smooth=False); [m.cquad((*a, 0), (*b, 0), (*b, zs), (*a, zs)) for a, b in zip(fr[:-1], fr[1:])]
    for sg, u in ((-1, fr[0][0]-.75), (1, fr[-1][0]+.75)): g.stairs(u, 41.0, 0, pi/2, 1.3, 6, zs/6, .30, STB, side=WALD, under=False); g.quad(STB, (u-.65, 42.8, zs), (u+.65, 42.8, zs), (u+.65, 43.5, zs), (u-.65, 43.5, zs)); m.cflat(sbox(u-.75, 42.7, u+.75, 43.5), zs)
    for a, b in (((S0, 43.2), (S0, vb)), ((S0, vb), (S1, vb)), ((S1, vb), (S1, 43.2))): g.quad(BLK, (*b, 0), (*a, 0), (*a, 17.), (*b, 17.)); m.cquad((*a, zs), (*b, zs), (*b, 9.), (*a, 9.))
    g.quad(BLK, (S0, 43.25, zp), (S1, 43.25, zp), (S1, 43.25, 17), (S0, 43.25, 17)); g.flat(BLK, sbox(S0, 43, S1, vb), 17., up=False)
    def drape(mat, u0, u1, v, z0, z1, wave, dep, zl=None, gg=None):    # hanging cloth in folds
        k = max(4, int((u1-u0)/wave*6)); P = [(u0+(u1-u0)*i/k, v+dep*sin(2*pi*i/6)) for i in range(k+1)]; V, N, T, CC = [], [], [], []; c = mat.c
        for i, (x, y) in enumerate(P): s = cos(2*pi*i/6)*dep*2*pi/wave; q = 1/hypot(1, s); f = .74+.30*(.5-.5*sin(2*pi*i/6)); z_ = z0 if zl is None else zl(x); V += [(x, y, z_), (x, y, z1)]; N += [(s*q, -q, 0)]*2; CC += [tuple(e*f for e in c)]*2
        for i in range(k): o = 2*i; T += [(o, o+2, o+3), (o, o+3, o+1)]
        (gg or g).mesh(mat, V, N, T, C=CC)
    RED = plain(0, srgb('#a01d26')); drape(RED, p0-.1, p0+2.0, 43.55, zs+.03, zp+.2, .42, .11); drape(RED, p1-2.0, p1+.1, 43.55, zs+.03, zp+.2, .42, .11); drape(RED.k(.92), p0-.1, p1+.1, 43.38, 0, zp+.25, .46, .08, lambda x: zp-1.05+.22*abs(sin((x-p0)/(p1-p0)*pi*7))); [gd.box(BRASS, x, 43.42, 3.0, .55, .30, .10) for x in (p0+.95, p1-.95)]
    for v in (46.8, 50.4, 54.0): drape(plain(0, (20, 20, 23)), S0+.05, p0+.9, v, zs, 12, .6, .10); drape(plain(0, (20, 20, 23)), p1-.9, S1-.05, v, zs, 12, .6, .10); drape(plain(0, (18, 18, 21)), p0, p1, v-.4, 8.7, 12.5, .8, .08)
    # sky cloth at the back: dusk, with a pale moon and the outline of the city
    top = [(1.0, srgb('#f0a45e')), (2.2, srgb('#e58a62')), (3.6, srgb('#b56a7c')), (5.4, srgb('#5d548c')), (7.6, srgb('#2d3a72')), (11.5, srgb('#141c44'))]; k = 20; ar = [(UC+9.0*sin(rad(-68+136*i/k)), 48.2+8.6*cos(rad(-68+136*i/k))) for i in range(k+1)]
    for (z0, c0), (z1, c1) in zip(top[:-1], top[1:]):
        for a, b in zip(ar[:-1], ar[1:]): gl.mesh(glow(c0), [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (0, -1, 0), [(0, 1, 2), (0, 2, 3)], C=[tuple(e*.62 for e in c) for c in (c0, c0, c1, c1)])
    gl.poly(glow((210, 200, 176)), [(25.4+.62*cos(t), 55.35, 7.0+.62*sin(t)) for t in [2*pi*q/28 for q in range(28)]], (0, -1, 0))
    for q in range(46): x, z = r.uniform(14.5, 28), r.uniform(5.6, 11); s = r.uniform(.012, .03); y = 48.2+8.5*math.sqrt(max(.1, 1-((x-UC)/9.0)**2))-.1; gl.quad(glow((190, 200, 220)), (x-s, y, z-s), (x+s, y, z-s), (x+s, y, z+s), (x-s, y, z+s), (0, -1, 0))
    for v, c, hh, sd in ((54.6, '#3a3458', 2.9, 1), (53.4, '#231f3a', 2.1, 2)):
        q = random.Random(sd); x = 14.2
        while x < 28.4:
            w = q.uniform(.7, 1.7); h = hh*q.uniform(.55, 1.15); g.quad(plain(0, srgb(c)), (x, v, zs), (x+w, v, zs), (x+w, v, zs+h), (x, v, zs+h), (0, -1, 0)); [g.quad(plain(0, srgb(c)), (x+w*.6, v, zs+h), (x+w*.6+.3, v, zs+h), (x+w*.6+.3, v, zs+h+.3), (x+w*.6, v, zs+h+.3), (0, -1, 0)) for _ in (0,) if q.random() < .7]
            for e in range(int(h/.42)):
                for f in range(int(w/.30)):
                    if q.random() < .34: a, b = x+.12+.3*f, zs+.2+.42*e; gl.quad(glow((255, 196, 110)).k(.8), (a, v-.01, b), (a+.11, v-.01, b), (a+.11, v-.01, b+.17), (a, v-.01, b+.17), (0, -1, 0))
            x += w*q.uniform(.96, 1.15)
    # the roof: tiled floor on a low platform, parapets, hut with a lit door, water heater, washing line, table
    a0, a1, b0, b1, zr = 16.1, 26.5, 46.0, 52.2, zs+.30; WHI = world(9, (226, 218, 200)); g.box(WHI, (a0+a1)/2, (b0+b1)/2, zs, a1-a0, b1-b0, .30, cell=C, top=world(13, (198, 176, 158))); m.cprism(sbox(a0, b0, a1, b1), zs, zr); m.cramp((UC, b0-.7, zs), (UC, b0+.05, zr), 5.); [g.box(WHI, UC, b0-.18-.30*i, zs, 3.0-.0*i, .30, .20-.10*i) for i in range(2)]
    for x, y, w, d in ((a0+.1, 49.6, .2, 5.2), ((a0+a1)/2, b1-.1, a1-a0, .2), (a1-.1, 49.6, .2, 5.2)): g.box(WHI, x, y, zr, w, d, .82, cell=C); g.box(WPS.k(.9), x, y, zr+.82, w+.08, d+.08, .06); m.cwall(x, y, zr, w, d, .9)
    hx, hy = 18.0, 50.6; g.wall(WHI, (hx-1.3, hy-1.0), (hx+1.3, hy-1.0), zr, zr+2.55, .15, [(.75, 1.65, 0, zr+2.05)], cell=C); g.box(WHI, hx+1.22, hy, zr, .15, 2., 2.55, faces='ew', cell=C); g.box(WHI, hx-1.22, hy, zr, .15, 2., 2.55, faces='ew'); g.box(WPS.k(.86), hx, hy-.05, zr+2.55, 3.0, 2.5, .14); gl.quad(glow((255, 190, 104)), (hx-.55, hy-.72, zr), (hx+.35, hy-.72, zr), (hx+.35, hy-.72, zr+2.05), (hx-.55, hy-.72, zr+2.05), (0, -1, 0)); m.cwall(hx, hy, zr, 2.6, 2.0, 2.6)
    with m.at(hx-.55, hy-1.03, zr, -2.0): gd.box(plain(1, srgb('#3e6d8a')), .43, 0, .02, .86, .04, 2.0)
    gd.cyl(plain(1, srgb('#c9b48a')), hx+.9, hy-1.06, zr+2.0, .09, .16, 10); gl.poly(WARM, [(hx+.9+.08*cos(-t), hy-1.06+.08*sin(-t), zr+1.995) for t in [2*pi*q/8 for q in range(8)]], (0, 0, -1))
    with m.at(23.9, 51.0, zr, 0): gd.pipe(plain(1, srgb('#e6e6e2')), [(-.85, .25, 1.55), (.85, .25, 1.55)], .30, 16, True); gd.quad(plain(4, (18, 24, 34)), (-.85, -.95, .35), (.85, -.95, .35), (.85, .05, 1.25), (-.85, .05, 1.25)); gd.quad(ALU, (-.85, .06, 1.22), (.85, .06, 1.22), (.85, -.94, .32), (-.85, -.94, .32)); [gd.tube(STEEL, (x, y, 0), (x, y, z), .02, 5) for x in (-.8, .8) for y, z in ((-.9, .36), (.25, 1.3))]
    for x in (19.9, 25.9): gd.tube(plain(1, srgb('#8f9698')), (x, 48.4, zr), (x, 48.4, zr+2.0), .025, 6); gd.box(plain(1, srgb('#8f9698')), x, 48.4, zr+1.96, .04, .9, .04)
    for y in (48.0, 48.4, 48.8): gd.pipe(plain(0, (190, 190, 186)), [(19.9+6.0*t, y, zr+1.98-.32*(t-t*t)) for t in [i/8 for i in range(9)]], .006, 4)
    for x, w, h, c, y in ((20.5, 1.1, 1.15, '#e9e6dc', 48.0), (21.9, .55, .75, '#c8493d', 48.0), (22.7, .60, .80, '#e0b23c', 48.0), (23.7, 1.3, 1.05, '#7fa7b8', 48.0), (25.2, .42, .6, '#efece2', 48.0), (21.2, 1.2, .9, '#d9d2bf', 48.8), (24.4, .7, .8, '#49705c', 48.8)): drape(plain(0, srgb(c)), x, x+w, y, zr+1.86-h, zr+1.90, .5, .035, None, gd)
    for x, y in ((22.6, 46.9),): gd.cyl(plain(1, srgb('#e6e3da')), x, y, zr+.70, .42, .03, 20); gd.tube(plain(1, srgb('#e6e3da')), (x, y, zr), (x, y, zr+.7), .03, 6); gd.cyl(plain(4, srgb('#3b6f86')), x+.1, y+.05, zr+.73, .05, .2, 10); gd.cyl(plain(4, srgb('#d8d6cf')), x-.14, y-.1, zr+.73, .04, .09, 10); m.cbox(x, y, zr, .6, .6, .75)
    for x, y, a in ((21.7, 46.9, 0.), (23.5, 46.95, pi)): chair_z(gd, x, y, zr, a, plain(1, srgb('#dcd9cf')))
    for x, y, h in ((16.7, 46.6, 1.1), (26.0, 46.6, .8), (20.2, 51.7, .9)):
        gd.cyl(plain(0, srgb('#a8583a')), x, y, zr, .17, .34, 12, r2=.22); q = random.Random(int(h*10))
        for e in range(16): t = q.uniform(0, 6.28); l = q.uniform(.4, 1.)*h; o = q.uniform(.10, .34); b = (x, y, zr+.30); c = (x+cos(t)*o, y+sin(t)*o, zr+.3+l); s = (-sin(t)*.05, cos(t)*.05, 0); gd.quad(plain(0, srgb(q.choice(['#4c6b35', '#5b7d3f', '#3f5a2d']))), b, tuple((b[i]+c[i])/2+s[i] for i in range(3)), c, tuple((b[i]+c[i])/2-s[i] for i in range(3)))
    gd.pipe(BLACK, [(16.4+9.8*t, 46.2+.3*sin(5*t), zr+2.65-1.1*(t-t*t)) for t in [i/14 for i in range(15)]], .008, 4); [gl.cyl(WARM, 16.4+9.8*t, 46.2+.3*sin(5*t), zr+2.55-1.1*(t-t*t), .035, .07, 7) for t in [(i+.5)/14 for i in range(14)]]; [gd.tube(plain(1, srgb('#8f9698')), (x, 46.2, zr), (x, 46.2, zr+2.7), .025, 6) for x in (16.4, 26.2)]
    for v, z in ((45.2, 8.9), (48.6, 9.4), (52.4, 9.6)):
        gd.tube(BLACK, (S0+.4, v, z+.1), (S1-.4, v, z+.1), .03, 6)
        for i in range(9): x = 14.6+1.66*i; spotl(gd, gl, x, v, z+.08, pi/2+(UC-x)*.05 if i % 2 else pi/2+pi-(UC-x)*.05 if v > 50 else pi/2, -1.1, glow(((255, 214, 160), (255, 236, 204), (150, 180, 255))[i % 3]))
    m.spot('stage', UC, 44.6, zs, -pi/2, w=11., d=3.); m.spot('stand', 20.4, 47.2, zr, -pi/2, what='actor'); m.spot('stand', 24.6, 46.7, zr, -2.2, what='actor'); m.spot('seat', 21.7, 46.9, zr, 0., h=.45, what='actor'); m.spot('view', UC, 45.2, zs, -pi/2)
def chair_z(g, x, y, z, a, mat):
    with g.m.at(x, y, z, a): g.box(mat, 0, 0, .43, .42, .42, .03); g.box(mat, -.205, 0, .46, .03, .40, .42); [g.box(mat, u, v, 0, .035, .035, .43, 0, 'nsew') for u, v in ((-.18, -.18), (.18, -.18), (.18, .18), (-.18, .18))]
# ===================================================================================================================== light, zones, ways
def light(m, Q, PT):
    L = Light(.84); C = m
    for a in range(-164, -20, 9): L.add(m, *on(15.9, rad(a)), 8.7, .55, 5.)
    for a in range(-160, -30, 14): L.add(m, *on(10.4, rad(a)), 4.0, .5, 3.); L.add(m, *on(9.6, rad(a)), 8.9, .5, 4.)
    for p in PT: L.add(m, *p, .45, 2.)
    for u in range(3, 42, 4): [L.add(m, u, v, 17.2, .55, 5.) for v in (5, 10, 15)]
    for u in range(4, 42, 4): L.add(m, u, 15.6, 8.9, .45, 3.5)
    for v in range(8, 19, 4): L.add(m, 4.6, v, 4.0, .5, 3.); [L.add(m, u, v, 3.6, .5, 3.) for u in (33, 37, 41)]
    for i in range(9): [L.add(m, u, 20.5+2.4*i, 2.9, .4, 2.) for u in (8.9, 33.7)]
    L.occ(m, .8, 9.0, ZG-.1, 3.0, 14.4, ZG+1.9, .7); L.bake([m.groups[k] for k in ('foyer', 'foyer_d')], hi=1.30)
    L = Light(.84)
    for v in range(7, 65, 3): L.add(m, 45.4, v, 3.1, .5, 3.)
    for v in (52, 54, 56, 58): L.add(m, 45.2, v, 1.8, .35, 1.6)
    L.bake([m.groups[k] for k in ('wing', 'wing_d')], hi=1.30)
    L = Light(.40)
    for v, z in ((20.4, 15.2), (24.1, 14.8), (27.8, 14.2), (31.5, 13.4), (35.2, 12.6)): [L.add(m, UC+q, v, z, .62, 7.) for q in (-7, -2.4, 2.4, 7)]
    for i in range(9): L.add(m, UC-9+2.25*i, 18.6, 9.2, .40, 3.)
    for sg in (-1, 1): [L.add(m, UC+sg*9.6, v, z, .42, 3.2) for v in (20, 24.6, 29.2, 33.8) for z in (7.5, 11.5)]
    for x, y, z, k, rr in ((21.3, 45.5, 7.5, 1.3, 5.), (18, 47.5, 7.0, 1.1, 4.5), (24.6, 47.5, 7.0, 1.1, 4.5), (18.0, 48.8, 2.4, .8, 1.6), (22.6, 47.0, 4.2, .7, 3.)): L.add(m, x, y, z, k, rr)
    L.bake([m.groups[k] for k in ('hall', 'seats', 'hall_d')], hi=1.22, lo=.26)
def ways(m):
    p = m.path; o = lambda r, a: (*on(r, rad(a)), 0.); G_ = lambda r, a, z=ZG: (*on(r, rad(a)), z); sc = lambda s, k: (*on(14.6, rad(-90+s*(26+34*k))), ZG*k)
    p([o(21.5, -106.6), o(18.9, -106.6), o(17.2, -106.6), o(16.6, -92), (21.3, 4.6, 0), (14.5, 7.4, 0), (9.0, 11.5, 0), (5.4, 13.2, 0)]); p([o(21.5, -78.3), o(18.9, -78.3), o(17.2, -78.3), o(16.6, -92)]); p([(21.3, 4.6, 0), (27.2, 8.2, 0), (29.6, 11.6, 0), (36.0, 11.6, 0), (43.6, 9.8, 0), (46.6, 12.4, 0), (50.0, 12.9, 0), (53.5, 12.9, -.1)]); p([(46.6, 12.4, 0), (46.9, 18.5, 0), (47.2, 30.0, 0), (46.6, 38.5, 0), (46.0, 44.0, 0), (46.1, 49.4, 0), (50.0, 50.4, 0), (53.5, 50.4, -.1)]); p([(47.2, 30.0, 0), (50.0, 29.4, 0), (53.5, 29.4, -.1)]); p([(46.1, 49.4, 0), (45.9, 60.4, 0)]); p([(36.0, 11.6, 0), (36.6, 14.8, 0)])
    for s in (-1, 1): p([o(17.2, -106.6) if s < 0 else o(17.2, -78.3), sc(s, -.10)[:2]+(0.,), sc(s, 0), sc(s, .25), sc(s, .5), sc(s, .75), sc(s, 1.), G_(14.6, -90+s*64), G_(12.0, -90+s*64)])
    p([G_(12.0, -154), (13.2, 9.5, ZG), (13.2, 14.6, ZG), (18.6, 14.6, ZG), (24.0, 14.6, ZG), (27.6, 14.2, ZG)]); p([G_(12.0, -26), (26.6, 6.2, ZG), (24.0, 14.6, ZG)]); p([(13.2, 14.6, ZG), (4.4, 15.0, ZG), (4.4, 17.0, ZG) if False else (4.2, 16.9, ZG), (1.95, 17.3, ZG) if False else (3.4, 17.25, ZG)])
    p([(3.4, 17.25, ZG), (1.95, 17.25, ZG), (1.95, 13.0, ZG+2.8), (1.95, 8.6, ZU), (5.0, 8.0, ZU), (15.6, 10.4, ZU), (15.6, 16.4, ZU), (15.6, 18.6, ZU)]); p([(15.6, 10.4, ZU), (21.3, 6.5, ZU), (27.0, 10.4, ZU), (27.0, 16.4, ZU), (27.0, 18.6, ZU), (15.6, 18.6, ZU)])
    for d in (13.2, 18.6, 24.0, 29.4): p([(d, 14.6, ZG) if d < 27 else (27.6, 14.2, ZG), (d, 16.6, ZG), (d, 18.6, ZG)])
    p([(13.2, 18.6, ZG), (18.6, 18.6, ZG), (24.0, 18.6, ZG), (29.4, 18.6, ZG)])
    for s in (-1, 1):
        q = lambda i, k: (*pol(RF(i)-.2, s*k/(RF(i)-.2)), RZ[i-1] if i else 0.); p([(13.2 if s < 0 else 29.4, 18.6, ZG), (*pol(RF(22)+.2, s*4.12/60.4), ZG), q(18, 4.12), q(13, 4.12), q(8, 4.12), q(3, 4.12), (*pol(39.0, s*4.12/39), 0.), (*pol(39.0, 0), 0.)]); p([(*pol(39.0, s*4.12/39), 0.), (UC+s*9.7, 39.2, 0.), (UC+s*12.3, 39.2, 0.), (UC+s*12.3, 30.0, 0.), (UC+s*12.3, 20.2, 0.), (UC+s*12.3, 18.6, 0.) if s < 0 else (UC+s*12.3, 17.6, 0.), (9.0, 11.5, 0.) if s < 0 else (36.6, 14.8, 0.)])
    out = sbox(.5, 9.4, 42.1, 17.4).union(Polygon([on(RG, A0+(A1-A0)*i/24) for i in range(25)]+[(41.9, 9.6), (.6, 9.6)]).buffer(0)); rot_zones(m, 'habima_foyer', out.simplify(.1), -.3, 9.5, 'foyer'); rot_zones(m, 'habima_foyer', sbox(.5, 3.3, 42.1, 17.4), 10.4, 17.9, 'foyer'); rot_zones(m, 'habima_wing', sbox(42.6, 5.5, 48.6, 65.3), -.3, 3.6, 'cafe', 3.2); rot_zones(m, 'habima_hall', sbox(10.7, 17.4, 31.9, 57.6), -.3, 17.2, 'theatre', 3.2)
    for a in ((7.7, 17.5, 10.1, 41.2), (32.5, 17.5, 34.9, 41.2)): rot_zones(m, 'habima_corridor', sbox(*a), -.3, 3.3, 'foyer', 3.)
def inside(m, Hm=None):
    Q, PT = foyer(m, Hm); gallery(m, Q); longfoyer(m); hall(m); light(m, Q, PT); ways(m)
