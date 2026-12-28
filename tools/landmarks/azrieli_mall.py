"""The inside of the shopping centre: floors, ceilings, openings, railings, columns, moving stairs, lifts, walls, entrances with security, furniture, food court, cinema; the shops come from shops.py, the plan from azrieli_rooms.py."""
from azrieli_rooms import *
from azrieli_rooms import _r
import furniture, shops
from shops import *
furniture.DET[0] = 1.45
IND = 1.7; FAR = {'c': 215}                                      # the hall at the crossing is seen from across the street
CUT = [('c', bx(sw, 430., -210., 501.2, -80.)), ('sw', bx(sw, 501.2, -210., 539.7, -80.)), ('h', sbox(515., 258.05, 600., 320.)), ('n', sbox(515., 182.2, 600., 258.05)), ('se', bx(se, 410.2, 380., 480., 460.))]
_rest = sbox(430, 60, 620, 330)
for _n, _p in CUT: _rest = _rest.difference(_p)
CUT.append(('r', _rest))
def wing(x, y): p = Point(x, y); return next((n for n, q in CUT if q.contains(p)), 'r')
def grp(m, w, l): return m.group(f'in_{w}{l}', indoor=IND, far=FAR.get(w, 135))
def gat(m, x, y, l): return grp(m, wing(x, y), l)
def flat(m, l, mat, poly, z, up=True, cell=2.4):
    for n, q in CUT:
        p = poly.intersection(q)
        if p.area > .02: grp(m, n, l).flat(mat, p, z, up, cell)
FIELD, TRIM, EDGE, DARKF, LIGHTF = [world(14, srgb(c)) for c in ('#f0e8dc', '#9c6248', '#cdb9a0', '#c8a888', '#fffaf0')]
CEIL = P('#f3f1ec', 0); FASC = P('#f1efe9', 1); WALLC = P('#ebe6dc', 0); COLM = plain(2, srgb('#8e9db0')); HPL = {1: HP, 2: HP, 3: 4.5}
ann = lambda r0, r1, n=48: circle(cx, cy, r1, n).difference(circle(cx, cy, r0, n) if r0 else Polygon())
STARR = 5.0
def star(x, y, r, k=8, inner=.72, a0=pi/8): return Polygon([(x+(r if i % 2 == 0 else r*inner)*cos(a0+pi*i/k), y+(r if i % 2 == 0 else r*inner)*sin(a0+pi*i/k)) for i in range(2*k)])
SKY = [star(x, y, STARR) for x, y in [(547., q.centroid.y) for q in NV]+[q.centroid.coords[0] for q in SV]]
# ---------------------------------------------------------------- floors, ceilings, openings
def surfaces(m):
    for l in (1, 2, 3):
        z, F, V = Z[l], FLOOR[l], VOID.get(l, Polygon()); inn = PUB[l].buffer(-.42, join_style='mitre'); inn2 = PUB[l].buffer(-.66, join_style='mitre'); rim0, rim1 = V.buffer(.30, join_style='mitre'), V.buffer(.54, join_style='mitre'); trims = inn.difference(inn2).union(rim1.difference(rim0).intersection(inn2)); left = F.difference(trims)
        pat = []
        if l == 1:                                           # patterns under the openings above
            pat += [(TRIM, ann(9.9, 10.25)), (TRIM, ann(3.3, 3.55, 40)), (LIGHTF, ann(0, 3.3, 40))]+[((DARKF, LIGHTF)[k % 2], Polygon([(cx+r*cos(rad(a)), cy+r*sin(rad(a))) for r, A in ((3.55, (k*22.5, k*22.5+11.25, k*22.5+22.5)), (9.9, (k*22.5+22.5, k*22.5+15, k*22.5+7.5, k*22.5))) for a in A])) for k in range(16)]
            for v in NV+SV: pat += [(TRIM, v.buffer(.0).difference(v.buffer(-.25, join_style='mitre'))), (DARKF, v.buffer(-.25, join_style='mitre'))]
            pat += [(TRIM, circle(*HALL, 11.2, 48).difference(circle(*HALL, 10.9, 48))), (DARKF, circle(*HALL, 5.4, 40).difference(circle(*HALL, 2.2, 24)))]
        elif l == 3: pat += [(DARKF, circle(*HALL, 11.8, 48)), (CARPET, bx(se, 425.1, 402.4, 446.2, 430.6))]
        else: pat += [(TRIM, circle(*HALL, 11.2, 48).difference(circle(*HALL, 10.9, 48)))]
        for mat, p in pat: p = p.intersection(left); flat(m, l, mat, p, z); left = left.difference(p)
        edge = left.difference(inn); flat(m, l, EDGE, edge, z); flat(m, l, TRIM, trims, z); flat(m, l, FIELD, left.difference(edge), z); m.cflat(F, z)
        up = VOID.get(l+1, Polygon()); zc = z+HPL[l]; C = PUB[l].difference(up).difference(CUBEP.buffer(.02) if l == 1 else Polygon())
        if l == 3: C = C.difference(unary_union(SKY))
        flat(m, l, CEIL, C, zc, False, 3.2)
    for l in (2, 3, 4):                                      # edges of the openings
        z = Z[l]; zb = z-1.3 if l < 4 else L3+4.5
        for v in polys(VOID[l]):
            c = v.centroid; g = gat(m, c.x, c.y, min(l, 3)); R = ring(v)[::-1]; g.sweep(FASC, R, [(-.02, zb-.02), (.12, zb-.02), (.12, zb+.16), (.03, zb+.22), (.03, z-.16), (.09, z-.10), (.09, z+.03), (-.30, z+.03)], True, True, 3.); g.sweep(LED, R, [(.121, zb+.02), (.145, zb+.08)], True, True)
            n = max(3, round(v.length/3.2)); [m.light(p.x, p.y, zb-.05, C_WARM, .55) for p in (v.exterior.interpolate(i/n, normalized=True) for i in range(n))]
C_WARM, C_WHITE = srgb('#ffe9cc'), srgb('#fff4e6')
GAP = {2: [_r(EX[0], EX[1], 5.9, 6.6), _r(-EX[1], -EX[0], 5.9, 6.6), _r(-3.3, 3.3, -10.2, -9.6), sbox(547.-1.75, 232., 547.+1.75, 232.5), sbox(547.-1.75, 219.2, 547.+1.75, 219.7), bx(sw, 486.2, -132.3-1.75, 486.8, -132.3+1.75)],
       3: [_r(EX[0], EX[1], -6.6, -5.9), _r(-EX[1], -EX[0], -6.6, -5.9), _r(-3.3, 3.3, -10.2, -9.6), sbox(547.-1.75, 232., 547.+1.75, 232.5), bx(sw, 499., -132.3-1.75, 499.6, -132.3+1.75)], 4: [_r(EX[0], EX[1], 5.9, 6.6), _r(-3.3, 3.3, -10.2, -9.6)]}
RAILM = plain(2, srgb('#c9ccd0')); RAILG = glass((58, 72, 74))
def rails(m):
    for l in (2, 3, 4):
        for v in polys(VOID[l]):
            c = v.centroid; g = gat(m, c.x, c.y, min(l, 3)); L = LineString(list(v.buffer(.10, join_style='mitre').exterior.coords)).difference(unary_union(GAP[l]))
            for q in ([L] if L.geom_type == 'LineString' else shapely.line_merge(L).geoms if shapely.line_merge(L).geom_type == 'MultiLineString' else [shapely.line_merge(L)]):
                p = [(a[0], a[1]) for a in q.simplify(.02).coords]; g.railing(p, Z[l], 'glass', post=2.4, metal=RAILM, pane=RAILG, twin=False)
    e = [lerp(sw(469.45, -121.0), CUBE[3], .0), CUBE[3], CUBE[2]]      # towards the glass hall
    n0 = lerp(CUBE[0], CUBE[3], .56); d = (cos(-S30), sin(-S30)); mid = lerp(CUBE[2], CUBE[3], .5); t = (cos(rad(60)), sin(rad(60)))
    for l in (2, 3):
        z = Z[l]; g = grp(m, 'c', l); A = [n0, (CUBE[3][0]+d[0]*0, CUBE[3][1]+d[1]*0)]; w = 1.75 if l == 2 else 0.
        for a, b in ([(n0, CUBE[3]), (CUBE[3], (mid[0]+t[0]*w, mid[1]+t[1]*w)), ((mid[0]-t[0]*w, mid[1]-t[1]*w), CUBE[2])] if w else [(n0, CUBE[3]), (CUBE[3], CUBE[2])]):
            L = hypot(b[0]-a[0], b[1]-a[1]); r = ((b[1]-a[1])/L, -(b[0]-a[0])/L); s_ = 1 if LINK.buffer(.1).contains(Point(lerp(a, b, .5)[0]+r[0]*.3, lerp(a, b, .5)[1]+r[1]*.3)) else -1; o = lambda p, q: (p[0]+r[0]*s_*q, p[1]+r[1]*s_*q); g.railing([o(a, .12), o(b, .12)], z, 'glass', post=2.2, metal=RAILM, pane=RAILG, twin=False)
            P0, P1 = (o(a, .02), o(b, .02)); P0, P1 = (P0, P1) if s_ < 0 else (P1, P0); g.sweep(FASC, [P1, P0] if s_ < 0 else [P0, P1][::1], [(0., z-1.32), (.10, z-1.32), (.10, z-1.1), (.03, z-1.05), (.03, z-.12), (.08, z-.08), (.08, z+.03), (-.28, z+.03)], False, False, 2.2)
# ---------------------------------------------------------------- moving stairs, lifts, columns
def vertical(m):
    g1, g2, g3 = (grp(m, 'r', l) for l in (1, 2, 3))
    for x, up in ((6.6, True), (8.3, False)): g1.escalator((cx+x, cy-6.2, L1), (cx+x, cy+6.2, L2), 1., up); g3.escalator((cx+x, cy-6.2, L3), (cx+x, cy+6.2, L4), 1., up); g2.escalator((cx-x, cy+6.2, L2), (cx-x, cy-6.2, L3), 1., up)
    for x, up in ((547.85, True), (546.15, False)): grp(m, 'n', 1).escalator((x, 219.6, L1), (x, 232.05, L2), 1., up); grp(m, 'n', 2).escalator((x, 219.6, L2), (x, 232.05, L3), 1., up)
    for n, up in ((-133.15, True), (-131.45, False)): p, q = sw(486.65, n), sw(499.15, n); grp(m, 'c', 2).escalator((*p, L2), (*q, L3), 1., up)
    d = (cos(-S30), sin(-S30)); mid = lerp(CUBE[2], CUBE[3], .5); t = (cos(rad(60)), sin(rad(60)))
    for k, up in ((-.85, True), (.85, False)): q = (mid[0]+t[0]*k-d[0]*.06, mid[1]+t[1]*k-d[1]*.06); grp(m, 'c', 1).escalator((q[0]-d[0]*12.45, q[1]-d[1]*12.45, L1), (*q, L2), 1., up)
    N = []
    for x in (-2.3, 0., 2.3): N.append(g2.lift(cx+x, cy-8.9, -pi/2, [L1, L2, L3, L4], cabin=int(x/2.3)+1)); (g2.box(DARKSTEEL, cx+x+1.15, cy-9.75, L1, .32, .06, L4+2.6, faces='nsew') if x < 2 else None)
    for row in N:
        for a, b in zip(row[:-1], row[1:]): m.link(a, b, 'lift')
    cols = [(cx+11.75*cos(rad(a)), cy+11.75*sin(rad(a)), 21.) for a in (0, 25, 76, 104, 155, 180, 205, 335)]+[(547.+x, y, L3+4.5) for y in (198.95, 216.85, 234.75, 252.6) for x in (-4.9, 4.9)]+[(*sw(s, -132.3+n), L3+4.5) for s in (519.1, 502.0, 484.6) for n in (-4.9, 4.9)]+[(HALL[0]+12.6*cos(rad(a)), HALL[1]+12.6*sin(rad(a)), L3+4.5) for a in range(0, 360, 45)]
    for x, y, top in cols:
        for l in (1, 2, 3): z1 = Z[l]+HPL[l] if l < 3 else top; gat(m, x, y, l).column(x, y, Z[l], z1, .40, COLM, 14, base=BLACK, joints=(), cell=None)
    return cols
# ---------------------------------------------------------------- walls between the shops
OPEN = {1: [CUBEP.buffer(.45, join_style='mitre'), sbox(525.7, 259.5, 526.3, 270.7), bx(se, 427.9, 393.8, 438.3, 394.6), sbox(566.3, 250.2, 567.2, 258.6)], 2: [CUBEP.buffer(.12, join_style='mitre'), sbox(521.4, 243., 522.1, 248.8), bx(se, 450.4, 412.8, 451.3, 419.4)], 3: [CUBEP.buffer(.12, join_style='mitre')]}
def walls(m):
    for l in (1, 2, 3):
        z, h = Z[l], HPL[l]; E = LineString(list(PUB[l].exterior.coords)); E = E.difference(unary_union([LineString([a, b]).buffer(.07, cap_style='flat') for a, b in FRONT[l]]+OPEN[l])); K = 0
        for L in (E.geoms if hasattr(E, 'geoms') else [E]):
            c = list(L.simplify(.01).coords)
            for a, b in zip(c[:-1], c[1:]):
                w = hypot(b[0]-a[0], b[1]-a[1])
                if w < .06: continue
                r = ((b[1]-a[1])/w, -(b[0]-a[0])/w); mid = lerp(a, b, .5)
                if not PUB[l].contains(Point(mid[0]+r[0]*.1, mid[1]+r[1]*.1)): a, b = b, a
                g = gat(m, *mid, l); K += 1
                if w > 5.5: unit(m, g, a, b, z, .3, f'wall{l}_{K}', None, None, 'art', l, h=h, style=('posters', 'green', 'slats', 'posters', 'mural')[K % 5] if w < 16 else 'posters')
                else:
                    g.quad(WALLC, (*a, z), (*b, z), (*b, z+h), (*a, z+h), None, 1.6)
                    with m.at(a[0], a[1], z, math.atan2(b[1]-a[1], b[0]-a[0])): m.cwall(w/2, .07, 0, w, .14, h); g.box(P('#5a5650'), w/2, 0, 0, w, .03, .12, faces='st')
def fronts(m):
    for l in (1, 2, 3):
        for u in UNITS[l]:
            c = lerp(u['a'], u['b'], .5); g = gat(m, *u['room'].centroid.coords[0], l) if u['kind'] not in ('art', 'closed', 'display', 'soon') else gat(m, *c, l); o = dict(u['o'])
            if u['kind'] == 'art': o.setdefault('h', HPL[l])
            unit(m, g, u['a'], u['b'], Z[l], u['d'], u['id'], u['he'], u['en'], u['kind'], l, **o)
# ---------------------------------------------------------------- lamps in the public ceilings
def lamps(m, cols):
    keep = unary_union([Point(x, y).buffer(.9) for x, y, _ in cols])
    for l in (1, 2, 3):
        z = Z[l]+HPL[l]; up = VOID.get(l+1, Polygon()); C = PUB[l].difference(up).difference(CUBEP.buffer(.3)); C = C.difference(unary_union(SKY)) if l == 3 else C; R = C.buffer(-.75).difference(keep); pts = []
        pts += [(547.+x, 184.5+3.3*i) for i in range(25) for x in (-6.5, -2.2, 2.2, 6.5)]+[(XW-3.6-4*i, y) for i in range(5) for y in (244.3, 247.5, 262.5, 267.5)]+[(XE+2.2+3.6*i, y) for i in range(4) for y in (252.4, 256.4)]
        pts += [sw(484.5+3.3*i, -132.3+n) for i in range(17) for n in (-6.2, -2.2, 2.2, 6.2)]+[sw(464+3.2*i, n) for i in range(6) for n in (-138.5, -135., -127., -123.5)]
        pts += [(cx+14.6*cos(rad(a)), cy+14.6*sin(rad(a))) for a in range(9, 369, 18)]+[(cx+5*cos(rad(a)), cy+5*sin(rad(a))) for a in range(0, 360, 60)]+[(562+4*i, 164+4*j) for i in range(4) for j in range(8) if hypot(562+4*i-cx, 164+4*j-cy) > 19]+[(556+3.5*i, 184+3.6*j) for i in range(2) for j in range(3)]
        pts += [(HALL[0]+r*cos(rad(a+r)), HALL[1]+r*sin(rad(a+r))) for r, n in ((3., 6), (7.2, 12), (11., 18), (14.4, 22)) for a in np.arange(n)*360./n]+[se(412.5+3.3*i, n) for i in range(12) for n in (412., 415.8, 419.5)]+[se(429.5+3.4*i, 396+3.4*j) for i in range(5) for j in range(11)]
        done = []
        for x, y in pts:
            if not R.contains(Point(x, y)) or any(hypot(x-a, y-b) < 2.2 for a, b in done): continue
            done.append((x, y)); g = gat(m, x, y, l); q = .13; g.quad(WHT, (x-q-.05, y+q+.05, z-.012), (x+q+.05, y+q+.05, z-.012), (x+q+.05, y-q-.05, z-.012), (x-q-.05, y-q-.05, z-.012), (0, 0, -1)); g.quad(glow(srgb('#fff2dc')), (x-q, y+q, z-.024), (x+q, y+q, z-.024), (x+q, y-q, z-.024), (x-q, y-q, z-.024), (0, 0, -1)); m.light(x, y, z-.06, C_WHITE, 1.05)
def mall(m, furnish=True):
    m.spots_from = len(m.spots); surfaces(m); rails(m); cols = vertical(m); walls(m); fronts(m); lamps(m, cols)
    return cols
