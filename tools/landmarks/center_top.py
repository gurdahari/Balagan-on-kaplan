# second half of center.py (run by it): bridges, street under them, towers, roofs, car ramp
# ------------------------------------------------------------------ bridges
br = m.group('bridge', far=1500); bi = m.group('bridges', far=300, indoor=.95)
LAMPB = glow((190, 206, 255)); FLOORB = world(14, (225, 214, 196))
def bridge(PN, PS, under, fl, bands, top, deck, name, blue=False, tops=None):
    """house over the street: PN = north side walked from B to A, PS = south side walked from A to B; bands = window rows [(z0, z1, bay, inset at the ends)]"""
    N, S = Front(PN), Front(PS); zs = [under]+[f for f in fl]+[deck]; quadp = Polygon([S.at(0), S.at(S.L), N.at(0), N.at(N.L)]); inn = Polygon([S.at(0, -.36), S.at(S.L, -.36), N.at(0, -.36), N.at(N.L, -.36)])
    for F, tp in ((N, (tops or (top, top))[0]), (S, (tops or (top, top))[1])):
        H = []; pier = 2.5
        for z0, z1, bay, e in bands: H += [(pier+e, F.L-pier-e, z0, z1)]+([(.35, 1.9, z0, z1), (F.L-1.9, F.L-.35, z0, z1)] if e == 0 else [])
        F.wall(br, CLAD, under, tp, H, .34, reveal=STONE); F.ledge(br, COPE, 0, F.L, -.36, .05, tp+.08); F.quad(de, COPE, 0, F.L, tp, tp+.08, .05); F.quad(br, STONE, 0, F.L, deck-.02, tp+.08, -.36, True); F.quad(br, STONE, 0, F.L, under, deck, -.35, True) if False else None
        for z0, z1, bay, e in bands:
            for a, b in [(pier+e, F.L-pier-e)]+([(.35, 1.9), (F.L-1.9, F.L-.35)] if e == 0 else []):
                n = max(1, round((b-a)/bay)); F.quad(br, glass((66, 78, 84)), a, b, z0, z1, -.20)
                for i in range(n+1): u = min(max(a+(b-a)*i/n, a+.04), b-.04); p = F.at(u, -.16); br.box(DARKSTEEL, p[0], p[1], z0, .08, .14, z1-z0, F.ang(u)+pi/2, 'nsew')
                for z in (z0, z1-.07): F.quad(de, DARKSTEEL, a, b, z, z+.07, -.10); F.ledge(de, DARKSTEEL, a, b, -.2, -.1, z+.07 if z == z0 else z, z == z0)
            m.cwall(*F.at(F.L/2, -.2), z0, F.L, .2, z1-z0, F.ang(1)+pi/2)
        # the inner side of the outer walls between the windows
        lo_ = under
        for z0, z1, bay, e in bands+[(deck, None, 0, 0)]: F.quad(bi, INNER, 0, F.L, lo_, z0, -.35, True); lo_ = z1
    br.flat(CONCRETE.tint(236, 226, 206), quadp, under, False); br.flat(ASPHALT.tint(210, 208, 204), inn, deck); m.cflat(inn, deck)
    for i, z in enumerate(fl):
        ce = (fl[i+1] if i+1 < len(fl) else deck)-.62; bi.flat(FLOORB, quadp, z); bi.flat(CEILING, inn, ce, False); m.cflat(quadp, z)
        n = 7
        for k in range(n):
            for j in (.25, .5, .75): a = S.at(S.L*(k+.5)/n, 0); b = N.at(N.L*(1-(k+.5)/n), 0); p = lerp(a, b, j); bi.box(LAMPB if blue and i else LED, p[0], p[1], ce-.05, 1.15, .16, .05, S.ang(1)+pi/2, 'nsewb')
    for k in range(8):                                            # beams and lamps under the bridge
        u = (k+.5)/8; a, b = S.at(S.L*u, -.4), N.at(N.L*(1-u), -.4); ang = math.atan2(b[1]-a[1], b[0]-a[0]); br.box(CONCRETE.tint(226, 214, 192), (a[0]+b[0])/2, (a[1]+b[1])/2, under-.34, hypot(b[0]-a[0], b[1]-a[1]), .42, .34, ang, 'nsb'); ni.lamps([lerp(a, b, t) for t in (.2, .5, .8)], under-.36, .16, mat=LAMP) if k % 2 else None
    for F, us in ((N, (2.9, N.L-2.9)), (S, (2.9, S.L-2.9))):
        for u in us: p = F.at(u, -.62); z = st(*p)-.3; br.box(PIER, p[0], p[1], z, 1.05, 1.1, under-z, F.ang(u)+pi/2, 'nsew', True); lo.box(GRANITE, p[0], p[1], z, 1.13, 1.18, 1.1, F.ang(u)+pi/2, 'nsewt')
    return N, S, quadp
NN, NS, NQ = bridge([B[0], A[22]], [A[21], B[1]], 4.75, C.NB, [(6.2, 8.2, 2.0, .0), (10.85, 13.55, 2.0, 0.)], 17., 14.35, 'n', True, (17., 15.4))
SN, SS, SQ = bridge([B[3], A[16]], [A[15], B[4]], 5.25, C.SB, [(6.95, 8.75, 2.3, 0.), (11.2, 14.05, 2.6, 0.)], 15.45, 14.75, 's')
# boards of the bridges as on the photographs
def onb(F, u, z, w, h, **k): board(F, u, z, w, h, .06, **k)
c_ = NN.L/2
onb(NN, c_+3.0, 4.98, 5.9, 1.02, key='castrow', he='', en='CASTRO', bg='#d2141c', fg='#ffffff', font='assistant', st=0); onb(NN, c_-3.0, 4.98, 5.8, 1.02, he='קסטרו תל אביב', en='TEL AVIV', bg='#141414', fg='#ffffff', font='heebo', st=0, row=1)
onb(NN, c_+.2, 8.85, 9.8, 1.35, key='superpharm', st=4, bg=None); onb(NN, c_+3.3, 14.55, 5.2, 1.4, key='zara', he='', en='ZARA', bg='#141414', fg='#ffffff', font='frank', st=4); onb(NN, c_-3.2, 14.6, 6.4, .8, key='pullbear', he='', en='PULL&BEAR', bg='#141414', fg='#ffffff', font='assistant', st=4)
for F in (NN, NS):
    for u in (1.15, F.L-1.15): onb(F, u, 14.35 if F is NN else 13.72, 1.9, 1.6 if F is NN else 1.2, he='', en='DC', bg=None, fg='#d9c7a4', font='heebo', st=2)
onb(SS, SS.L*.36, 5.75, 9.5, .95, key='levcinema', he='קולנוע לב', en='LEV CINEMA', bg='#4a2a8a', fg='#ffffff', font='heebo', st=0); onb(SS, SS.L*.70, 5.75, 8.5, .95, he='דיזנגוף סנטר', en='DIZENGOFF CENTER', bg='#b0202a', fg='#ffffff', font='heebo', st=0)
onb(SN, SN.L*.5, 5.75, 9., .95, he='דיזנגוף סנטר', en='DIZENGOFF CENTER', bg='#6a1b4a', fg='#ffffff', font='heebo', st=0); onb(SN, SN.L*.5, 9.2, 6.4, 1.2, key='mcdonalds', st=0); onb(NS, c_, 8.85, 7., 1.2, key='lego', st=0); onb(SS, SS.L*.32, 9.3, 5.6, 1.2, key='uniqa', st=4, bg=None); onb(SS, SS.L*.62, 9.3, 5.6, 1.2, key='foxhome', st=0)
# walls of the houses under the bridges
U1, U2, U3, U4 = Front([A[15], A[16]]), Front([A[21], A[22]]), Front([B[0], B[1]]), Front([B[3], B[4]])
recess(U1, 0, U1.L, 5.23, [], ['5'], [.5, U1.L-.5]); recess(U2, 0, U2.L, 4.73, [], (), [.5, U2.L-.5]); recess(U3, 0, U3.L, 4.73, [], ['2'], [U3.L-.5]); recess(U4, 0, U4.L, 5.23, ['gomobile'], ['4'], [U4.L-.5])
# ------------------------------------------------------------------ the street under the bridges: the city leaves the ground open there until its next build
gr = m.group('street', far=420)
def under(P0, P1, n, s, kinds, e=.62):
    """n, s = running metres of the borders on the north and the south side (from A to B)"""
    a0, a1 = P0; b0, b1 = P1; dl = lambda a, b: hypot(b[0]-a[0], b[1]-a[1]); on = lambda a, b, u: lerp(a, b, u/dl(a, b)); X = []
    for u, v in zip(n, s): p, q = on(a0, a1, u), on(b0, b1, v); d = dl(p, q); t = ((q[0]-p[0])/d, (q[1]-p[1])/d); X.append(((p[0]-t[0]*e, p[1]-t[1]*e), (q[0]+t[0]*e, q[1]+t[1]*e)))
    for i, k in enumerate(kinds):
        (p, q), (r, w) = X[i], X[i+1]; up = KERB if k != 'r' else 0.; f = lambda x, y, up=up: st(x, y)+up+.015; g = Polygon([p, r, w, q]); g = shapely.geometry.polygon.orient(g, 1.); gr.flat(ASPHALT if k == 'r' else PAVERS, g, 0., True, 3., skew=f); m.cflat(g, 0., f)
        if k == 'r': continue
        for (c, d), side in ((X[i], -1), (X[i+1], 1)):
            if (i == 0 and side < 0) or (i == len(kinds)-1 and side > 0): continue
            u = (d[0]-c[0], d[1]-c[1]); l = hypot(*u); u = (u[0]/l, u[1]/l); no = (u[1]*-side*-1, -u[0]*-side*-1); c2, d2 = c, d; K = 7
            for j in range(K):                                    # kerb stones red and white
                p0, p1 = lerp(c, d, j/K), lerp(c, d, (j+1)/K); V = [(*p0, f(*p0)-.16), (*p1, f(*p1)-.16), (*p1, f(*p1)+.004), (*p0, f(*p0)+.004)]; col = world(8, srgb('#c9201f' if j % 2 else '#e9e6df')); gr.quad(col, *V, two=True); gr.quad(col, (*p0, f(*p0)+.006), (*p1, f(*p1)+.006), (p1[0]-no[0]*.16*side*side, p1[1]-no[1]*.16, f(*p1)+.006), (p0[0]-no[0]*.16, p0[1]-no[1]*.16, f(*p0)+.006), (0, 0, 1), two=True)
KERB = .145
under((A[22], B[0]), (A[21], B[1]), [0, 3.75, 13.55, 15.95, 20.75, NN.L], [0, 5.65, 13.35, 15.85, 20.65, NS.L], 'prmrp'); under((A[16], B[3]), (A[15], B[4]), [0, 6.15, 13.95, 15.65, 20.35, SN.L], [0, 5.65, 13.55, 14.85, 19.75, SS.L], 'prmrp')
# pavement inside the recesses
for F, a, b in ((F1, 0, uc0), (F1, uc1, F1.L), (F2, 0, F2.L), (F3, 0, F3.L), (F7, 0, F7.L), (F9, F9.u((-1057.6, 340.6))-14., F9.L), (F10, 0, F10.L), (U1, 0, U1.L), (U2, 0, U2.L), (U3, 0, U3.L), (U4, 0, U4.L)):
    f = lambda x, y: st(x, y)+KERB+.02; F.ledge(gr, TERRAZZO.tint(226, 220, 210), a, b, -REC-.9, .35, f); U = F.cut(a, b)
    for u, v in zip(U[:-1], U[1:]): p, q, r, w = F.at(u, .35), F.at(v, .35), F.at(v, -REC-.9), F.at(u, -REC-.9); m.cquad(*[(*c, f(*c)) for c in (p, q, r, w)])
# ------------------------------------------------------------------ office tower
NT = 48; AZ = DECK_A+3.4; FT = 3.78; NF = 14; TA = AZ+NF*FT; RA = 17.; glassy = lambda a: -135 <= (a+180) % 360-180 < -30
P = lambda a, r, z, c=C.CA: (c[0]+r*cos(rad(a)), c[1]+r*sin(rad(a)), z); Nn = lambda a, z=0.: (cos(rad(a))*math.sqrt(1-z*z), sin(rad(a))*math.sqrt(1-z*z), z)
BEI = (252, 240, 220)
for i in range(NT):
    a, b = 360/NT*i-180, 360/NT*(i+1)-180; mid = (a+b)/2; w = 2*pi*RA/NT; gl = glassy(mid); t = 27 if gl else 33; bay = 3.4 if gl else 4.45; fl = FT if gl else FT*2; k = i*w/bay
    tw.mesh(facade(t, (215, 232, 246) if gl else BEI), [P(a, RA, AZ), P(b, RA, AZ), P(b, RA, TA), P(a, RA, TA)], [Nn(a), Nn(b), Nn(b), Nn(a)], ((0, 1, 2), (0, 2, 3)), [(k, 0), (k+w/bay, 0), (k+w/bay, (TA-AZ)/fl), (k, (TA-AZ)/fl)])
    for j in range(NF+1):
        z = AZ+j*FT
        if not gl: td.mesh(STONE, [P(a, RA+.10, z-.16), P(b, RA+.10, z-.16), P(b, RA+.10, z+.16), P(a, RA+.10, z+.16)], [Nn(a), Nn(b), Nn(b), Nn(a)], ((0, 1, 2), (0, 2, 3))); td.quad(STONE, P(a, RA+.10, z+.16), P(b, RA+.10, z+.16), P(b, RA, z+.16), P(a, RA, z+.16)); td.quad(STONE, P(a, RA, z-.16), P(b, RA, z-.16), P(b, RA+.10, z-.16), P(a, RA+.10, z-.16))
for a in (-135, -30): x, y, _ = P(a, RA+.05, 0); tw.box(STONE, x, y, AZ, .9, .9, TA-AZ+.4, rad(a), 'nsew')
K = [P(a, 1, 0)[:2] for a in range(-180, 180, 9)]; cir = lambda r, n=40, c=C.CA: [(c[0]+r*cos(2*pi*i/n), c[1]+r*sin(2*pi*i/n)) for i in range(n)]
tw.sweep(STONE, cir(RA, 48), [(-.6, TA), (.45, TA), (.45, TA+1.5), (-.6, TA+1.5), (-.6, TA)], True); tw.flat(world(10, (205, 205, 200)), circle(*C.CA, RA-.4, 40), TA+.05)
tw.sweep(STONE, [pol_ for pol_ in cir(19.4, 8)], [(-1.4, AZ-.9), (0, AZ-.9), (0, AZ), (-1.4, AZ), (-1.4, AZ-.9)], True, False); tw.flat(world(10, (214, 208, 196)), Polygon(cir(18., 8)), AZ-.02); tw.flat(SOFFIT, Polygon(cir(18.2, 8)), AZ-.88, False)
tw.cyl(plain(1, srgb('#22262b')), *C.CA, DECK_A, 14.6, AZ-DECK_A-.9, 40, top=False)
for i in range(16): a = 22.5*i+11.25; x, y, _ = P(a, 17.6, 0); tw.box(PIER, x, y, DECK_A, 1.5, .55, AZ-DECK_A-.88, rad(a), 'nsew')
tw.sweep(STONE, cir(10.2, 24), [(-.5, TA+.05), (.0, TA+.05), (.0, TA+2.8), (-.5, TA+2.8)], True); tw.cyl(plain(1, srgb('#8d9297')), *C.CA, TA+.05, 7.4, 3.6, 20)
for i in range(24): a = 15*i; td.beam(STONE, P(a, 10., TA+1.7), P(a, RA-.2, TA+1.35), .28, .5)
for x, y, h, r in ((2.5, 1.5, 2.6, 1.3), (-2.8, 2.2, 2.2, 1.3), (-1.5, -3.4, 2.4, 1.2), (3.2, -2.6, 2., 1.1)): td.cyl(STEEL, C.CA[0]+x, C.CA[1]+y, TA+3.6, r, h, 10)
# ------------------------------------------------------------------ the zigzag tower
CB = C.CB; Q = lambda a, r, z: P(a, r, z, CB); NB_ = 26; BZ = 18.6; FB = 3.24; TB = BZ+NB_*FB; TE = 48; FLAT = (-168., -74.); BRN = plain(0, srgb('#3b2c25')); WH = plain(0, srgb('#efeae0')); WHD = world(9, srgb('#e9e2d4'))
isflat = lambda a: FLAT[0] <= (a+180) % 360-180 < FLAT[1]
for j in range(NB_):
    z = BZ+j*FB; tip = lambda i: 19.7 if (i+j) % 2 else 17.35
    for i in range(TE):
        a, b = 7.5*i-180, 7.5*(i+1)-180
        if isflat((a+b)/2): continue
        r0, r1 = tip(i), tip(i+1); e = .34; h = 1.24
        tw.quad(WH, Q(a, r0, z), Q(b, r1, z), Q(b, r1, z+e), Q(a, r0, z+e)); tw.quad(BRN, Q(a, r0-.05, z+e), Q(b, r1-.05, z+e), Q(b, r1-.05, z+h), Q(a, r0-.05, z+h)); tw.quad(WHD.k(.62), Q(b, r1, z), Q(a, r0, z), Q(a, 16.2, z), Q(b, 16.2, z), (0, 0, -1))
        td.quad(BRN, Q(b, r1-.17, z+e), Q(a, r0-.17, z+e), Q(a, r0-.17, z+h), Q(b, r1-.17, z+h)); td.quad(BRN, Q(a, r0-.05, z+h), Q(b, r1-.05, z+h), Q(b, r1-.17, z+h), Q(a, r0-.17, z+h)); td.quad(TERRAZZO, Q(a, r0-.1, z+e), Q(b, r1-.1, z+e), Q(b, 16.2, z+e), Q(a, 16.2, z+e))
        if i % 4 == 0: td.quad(WHD, Q(a, 16.2, z+e), Q(a, r0-.2, z+e), Q(a, r0-.2, z+FB), Q(a, 16.2, z+FB), two=True)
    for i in range(0, TE, 2):
        a, b = 7.5*i-180, 7.5*(i+2)-180; w = 2*pi*16.2/24; v = j
        if not isflat((a+b)/2): tw.mesh(facade(31, (255, 250, 242)), [Q(a, 16.2, z), Q(b, 16.2, z), Q(b, 16.2, z+FB), Q(a, 16.2, z+FB)], [Nn(a), Nn(b), Nn(b), Nn(a)], ((0, 1, 2), (0, 2, 3)), [(i/2*1.3, v), (i/2*1.3+1.3, v), (i/2*1.3+1.3, v+1), (i/2*1.3, v+1)])
        else: tw.quad(BRN.k(1.4), Q(a, 17.6, z), Q(b, 17.6, z), Q(b, 17.6, z+1.2), Q(a, 17.6, z+1.2)); tw.mesh(facade(29), [Q(a, 17.6, z+1.2), Q(b, 17.6, z+1.2), Q(b, 17.6, z+2.75), Q(a, 17.6, z+2.75)], [Nn(a), Nn(b), Nn(b), Nn(a)], ((0, 1, 2), (0, 2, 3)), [(i, .1+v), (i+2, .1+v), (i+2, .6+v), (i, .6+v)]); tw.quad(WHD, Q(a, 17.75, z+2.75), Q(b, 17.75, z+2.75), Q(b, 17.75, z+FB+.02), Q(a, 17.75, z+FB+.02))
nr = 14
for i in range(nr+1): a = FLAT[0]+(FLAT[1]-FLAT[0])*i/nr; x, y, _ = Q(a, 17.8, 0); tw.box(WHD, x, y, BZ, .8, .42 if 0 < i < nr else 1.2, TB-BZ, rad(a), 'nsew')
tw.cyl(WHD, *CB, TB, 17.3, .5, 40); tw.cyl(WHD, *CB, TB+.5, 13.2, 4.6, 32, top=False); tw.flat(world(10, (208, 206, 198)), circle(*CB, 13.1, 32), TB+3.2); tw.cyl(plain(1, srgb('#5a5650')), *CB, TB+3.2, 6.4, 4., 8)
for i in range(40):                                               # crown: upright fins with slanted tops
    a = 9*i; tw.mesh(WHD, [Q(a, 13.2, TB+.5), Q(a, 19.2, TB+.2), Q(a, 19.5, TB+3.1), Q(a, 17.4, TB+5.6), Q(a, 13.2, TB+5.1)], (-sin(rad(a)), cos(rad(a)), 0), ((0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 2), (0, 2, 3), (0, 3, 4))); tw.quad(WHD, Q(a-.7, 19.3, TB+.2), Q(a+.7, 19.3, TB+.2), Q(a+.7, 19.6, TB+3.1), Q(a-.7, 19.6, TB+3.1)); tw.quad(WHD, Q(a-.7, 19.6, TB+3.1), Q(a+.7, 19.6, TB+3.1), Q(a+.7, 17.4, TB+5.6), Q(a-.7, 17.4, TB+5.6))
tw.lathe(WHD, *CB, [(18.2, BZ-2.1), (19.9, BZ-1.3), (19.9, BZ+.0), (16., BZ+.0)], 24); tw.lathe(WHD.k(.8), *CB, [(12.4, BZ-2.1), (18.2, BZ-2.1)][::-1], 24); tw.cyl(plain(0, srgb('#4b443d')), *CB, DECK_B, 11.6, BZ-2.1-DECK_B, 32, top=False)
for i in range(16):                                               # triangular supports under the ring
    a = 22.5*i; V = [Q(a, 11.4, DECK_B), Q(a, 14.0, DECK_B), Q(a, 19.0, BZ-1.95), Q(a, 11.4, BZ-1.95)]; k = .45
    for s_ in (-1, 1): o = (-sin(rad(a))*k*s_, cos(rad(a))*k*s_); tw.poly(WHD, [(p[0]+o[0], p[1]+o[1], p[2]) for p in (V[::s_*-1])], (-sin(rad(a))*s_, cos(rad(a))*s_, 0))
    o = (-sin(rad(a))*k, cos(rad(a))*k); g0, g1 = V[1], V[2]; tw.quad(WHD, (g0[0]-o[0], g0[1]-o[1], g0[2]), (g0[0]+o[0], g0[1]+o[1], g0[2]), (g1[0]+o[0], g1[1]+o[1], g1[2]), (g1[0]-o[0], g1[1]-o[1], g1[2]))
m.cprism(circle(*C.CA, 17.4, 16), DECK_A, TA); m.cprism(circle(*CB, 11.8, 12), DECK_B, BZ-2.); m.cprism(circle(*CB, 19., 16), BZ-2., TB+3.)
# ------------------------------------------------------------------ roofs
SAIL = [(-1090.7, 267.7), (-1038.9, 223.4)], C.A_NE; HA = C.LA.V; HB = C.LB.V
CIN = Polygon([(-1007.7, 223.4), (-992.9, 215.0), (-1003.8, 193.9), (-1018.8, 202.3)]); PLANT = Polygon([(-1040, 222), (-1024.6, 231), (-1012, 231), (-1012, 212), (-1020, 206), (-1036, 212)])
OUTA = Polygon(F1.P+F2.P+F3.P+F4.P[1:]+F5.P[1:]+F6.P[1:]).buffer(0); OUTB = Polygon(F7.P+F8.P[1:]+F9.P[1:]+F10.P).buffer(0)      # what the walls really enclose, with the round corners
pa = OUTA.buffer(-.42); pb = OUTB.buffer(-.42); STRIP = Polygon([(-1066, 300), (-1022, 243), (-1014, 252), (-1058, 309)])
dk = pa.difference(HA.buffer(.3)).difference(circle(*C.CA, 14.4, 24)); dark = dk.intersection(Polygon(C.A_NE+[(-1012, 238), (-1066, 312)])); ro.flat(world(8, srgb('#d9c9a8')), dk.difference(dark), DECK_A); ro.flat(ASPHALT.tint(200, 200, 200), dark, DECK_A); m.cflat(dk, DECK_A)
db = pb.difference(HB.buffer(.3)).difference(circle(*CB, 11.4, 24)); hi = db.intersection(Polygon([(-990, 262), (-960, 320), (-930, 312), (-972, 238), (-992, 252)])); lb = db.difference(hi); ro.flat(ASPHALT.tint(205, 205, 205), lb, DECK_B); ro.flat(world(10, srgb('#cfcabd')), hi, 14.6); m.cflat(lb, DECK_B); m.cflat(hi, 14.6)
q = list(hi.exterior.coords); ro.strip(STONE, [p for p in C.arc(CB, 27.4, 60, -40, 1)][:0] or [(-960, 320), (-990, 262)], DECK_B, 14.6)
def sails(lowP, upP, n, z0, z1, mat, beam, dz=.75, ln=1):
    """row of slanted cloth strips between two lines, white beams in the gaps"""
    L, H = Front(lowP), Front(upP)
    for i in range(n):
        a0, a1, b0, b1 = L.at(L.L*(i+.06)/n), L.at(L.L*(i+.94)/n), H.at(H.L*(i+.06)/n), H.at(H.L*(i+.94)/n); V = [(*a0, z0), (*b0, z1), (*b1, z1+dz), (*a1, z0+dz)]
        ro.quad(mat, *V, two=True); a, b = L.at(L.L*i/n), H.at(H.L*i/n); ro.beam(beam, (*a, z0-.35), (*b, z1-.35), .3, .8); ro.quad(WHITE, V[3], V[2], (*b1, z1-.1), (*a1, z0-.1), two=True)
sails([(-1090.7, 267.7), (-1038.9, 223.4)], C.A_NE, 13, 14.3, 14.9, plain(0, srgb('#2a5f9e')), WHITE)
sails(C.arc(CB, 22.6, 112, 33, 8), C.arc(CB, 32., 112, 33, 8), 9, 14.6, 15.4, plain(0, srgb('#8c9a92')), WHITE, .5)
for V, z in ((HA, DECK_A), (HB, DECK_B)):                         # low wall round the openings
    r = list(shapely.geometry.polygon.orient(V.buffer(.3, join_style='mitre'), 1.).exterior.coords)[:-1]; ro.sweep(WHITE, r, [(0, z-.05), (0, z+1.5), (-.25, z+1.5), (-.25, z-.6)], True, False); V_ = Front(r+[r[0]]); V_.solid(m, 0, V_.L, lambda x, y, z=z: z, z+1.5)
c0 = shapely.geometry.polygon.orient(CIN, 1.); r0 = list(c0.exterior.coords)[:-1]; r1 = list(shapely.affinity.scale(c0, .62, .62).exterior.coords)[:-1]; MET = world(20, srgb('#c9cbcb')); ro.strip(CLAD if False else STONE, r0, DECK_A, 17.2, True)
for i in range(4): a, b, c, d = r0[i], r0[(i+1) % 4], r1[(i+1) % 4], r1[i]; ro.quad(MET, (*a, 17.2), (*b, 17.2), (*c, 21.2), (*d, 21.2))
ro.poly(world(20, srgb('#d5d7d7')), [(*p, 21.2) for p in r1], (0, 0, 1)); m.cprism(CIN, DECK_A, 20.)
for x, y, w, d, h in ((-1019., 226.5, 9., 5.4, 2.6), (-1018.5, 219.5, 9., 6., 2.9), (-1030., 218., 8.4, 8., 2.4), (-1032., 228., 6., 5., 2.)):
    ro.box(plain(1, srgb('#6e7072')), x, y, DECK_A, w, d, h, rad(-4), 'nsewt', True); [rd.box(BLACK, x-w/2+w*(i+.5)/5, y, DECK_A+h+.01, w/5-.25, d-.6, .02, rad(-4), 't') for i in range(5)]; rd.box(STEEL, x, y, DECK_A+h+.03, w+.3, .16, .16, rad(-4), 'nsewt')
ro.cyl(WHITE, -1042., 249.6, DECK_A, 4.9, 3.1, 28, solid=True); rd.cyl(plain(1, srgb('#d8d6cf')), -1042., 249.6, DECK_A+3.1, 4.5, .12, 28)
PAV = Polygon([(-1149.6, 301.), (-1143.4, 293.4), (-1120.5, 314.5), (-1123.5, 322.)]); ro.prism(STONE, PAV, DECK_A, 16.1, top=world(20, srgb('#d3d5d4')), bottom=False, solid=True)
def vault(cx, cy, ang, w, l, z, h, mat, n=8):
    with m.at(cx, cy, z, ang):
        for i in range(n): a, b = pi*i/n, pi*(i+1)/n; p, q = (-cos(a)*w/2, sin(a)*h), (-cos(b)*w/2, sin(b)*h); ro.mesh(mat, [(p[0], -l/2, p[1]), (p[0], l/2, p[1]), (q[0], l/2, q[1]), (q[0], -l/2, q[1])], [(-cos(a), 0, sin(a)), (-cos(a), 0, sin(a)), (-cos(b), 0, sin(b)), (-cos(b), 0, sin(b))], ((0, 2, 1), (0, 3, 2), (0, 1, 2), (0, 2, 3)))
        for s_ in (-1, 1): ro.poly(STONE, [(-cos(pi*i/n)*w/2*s_, s_*l/2*-1, sin(pi*i/n)*h) for i in range(n+1)][::-1], (0, -s_, 0))
    m.cbox(cx, cy, z, w, l, h*.8, ang)
vault(-966., 300.5, rad(-28), 24., 30., 14.6, 3.2, world(20, srgb('#c5c9c9'))); vault(-984., 284., rad(-28), 9., 11., 14.6, 2.6, plain(0, srgb('#c8ae86'))); vault(-976., 278.5, rad(62), 6., 9., 14.6, 2., MET); vault(-985., 253., rad(47), 8.5, 17., 14.6, 2.2, MET)
rd.flat(world(6), Polygon([(-998, 312), (-979, 306), (-976, 313), (-996, 321)]), DECK_B+.5); rd.strip(DECK, ring(Polygon([(-998, 312), (-979, 306), (-976, 313), (-996, 321)])), DECK_B, DECK_B+.5, True); rd.flat(world(6), Polygon([(-983, 262), (-975, 256), (-971, 263), (-979, 268)]), 14.65)
# ------------------------------------------------------------------ car ramp to the roof along Tchernichovsky Street
OU = Front(C.RAMP); IN = Front([A[0], A[33], A[32], A[31], A[30]]); NR = 16; zr = lambda t: st(*C.RAMP[0])+.02+(DECK_A-st(*C.RAMP[0])-.02)*min(1., max(0., (t-.03)/.90)); XS = []
for i in range(NR+1): t = i/NR; XS.append((OU.at(OU.L*t, -.35), IN.at(IN.L*min(1., t*1.02), .02), zr(t)))
for i in range(NR):
    (o0, n0, z0), (o1, n1, z1) = XS[i], XS[i+1]; ro.quad(ASPHALT, (*o0, z0), (*o1, z1), (*n1, z1), (*n0, z0)) if (o1[0]-o0[0])*(n0[1]-o0[1])-(o1[1]-o0[1])*(n0[0]-o0[0]) > 0 else ro.quad(ASPHALT, (*n0, z0), (*n1, z1), (*o1, z1), (*o0, z0)); m.cquad((*o0, z0), (*o1, z1), (*n1, z1), (*n0, z0))
    a, b = OU.at(OU.L*i/NR), OU.at(OU.L*(i+1)/NR); ga, gb = st(*a)-.3, st(*b)-.3; V = [(*b, gb), (*a, ga), (*a, z0+.95), (*b, z1+.95)]; ro.quad(STONE, *V); ro.quad(STONE, (*o0, z0), (*o1, z1), (*o1, z1+.95), (*o0, z0+.95)); ro.quad(COPE, (*a, z0+.95), (*o0, z0+.95), (*o1, z1+.95), (*b, z1+.95), two=True); w = hypot(b[0]-a[0], b[1]-a[1]); m.cwall((a[0]+o1[0])/2, (a[1]+o1[1])/2, min(ga, gb), w, .36, (z0+z1)/2+.9-min(ga, gb), math.atan2(b[1]-a[1], b[0]-a[0]))
    if i % 2 == 0: c0, c1 = lerp(o0, n0, .5), lerp(o1, n1, .5); rd.beam(plain(0, (235, 235, 230)), (*c0, z0+.012), (*lerp(c0, c1, .7), z0+(z1-z0)*.7+.012), .12, .01)

# ------------------------------------------------------------------ parked cars on the roof, where the aerial picture shows them; yellow lines of the places
pk = m.group('parked', far=420); rng_ = random.Random(77); COL = ['#e9e9e6', '#e9e9e6', '#c3c6c8', '#8d9195', '#3a3d41', '#1d1f22', '#1d1f22', '#2d4a78', '#8c1f1f', '#d9d2c2', '#6e7a70']; PANE = plain(4, srgb('#14181c')); TYRE = plain(0, srgb('#131313'))
def car(x, y, z, ang, col):
    c = plain(4, srgb(col)); W = .88; S = [(-2.12, .24), (2.08, .24), (2.16, .62), (1.98, .80), (1.02, .98), (.38, 1.44), (-1.05, 1.47), (-1.72, 1.02), (-2.14, .95)]; I = [(-1.60, 1.02), (.94, 1.00), (.32, 1.38), (-1.02, 1.41)]
    with m.at(x, y, z, ang):
        for s_ in (-1, 1): pk.poly(c, [(p[0], s_*W, p[1]) for p in (S if s_ < 0 else S[::-1])], (0, s_, 0)); pk.poly(PANE, [(p[0], s_*(W+.006), p[1]) for p in (I if s_ < 0 else I[::-1])], (0, s_, 0)); [pk.poly(TYRE, [(e+.32*cos(2*pi*i/8*-s_), s_*(W+.012), .32+.32*sin(2*pi*i/8*-s_)) for i in range(8)], (0, s_, 0)) for e in (-1.32, 1.34)]
        for a, b in zip(S[2:], S[3:]+S[:0]): k = PANE if (a, b) in ((S[4], S[5]), (S[6], S[7])) else c; pk.quad(k, (a[0], -W, a[1]), (a[0], W, a[1]), (b[0], W, b[1]), (b[0], -W, b[1]))
        for a, b, r in ((S[1], S[2], 1), (S[8], S[0], 0)): pk.quad(c, (a[0], -W, a[1]), (a[0], W, a[1]), (b[0], W, b[1]), (b[0], -W, b[1]))
        pk.quad(plain(4, srgb('#a01818')), (-2.15, W-.05, .70), (-2.15, .50, .70), (-2.15, .50, .84), (-2.15, W-.05, .84)); pk.quad(plain(4, srgb('#a01818')), (-2.15, -.50, .70), (-2.15, -W+.05, .70), (-2.15, -W+.05, .84), (-2.15, -.50, .84)); m.cbox(0, 0, 0, 4.3, 1.76, 1.4)
YEL = plain(0, srgb('#d8b23c'))
def row(x0, y0, x1, y1, z, turn=90., fill=.82, step=2.55, dep=4.7):
    L = hypot(x1-x0, y1-y0); a = math.atan2(y1-y0, x1-x0); n = int(L/step); d = a+rad(turn)
    for i in range(n+1):
        p = lerp((x0, y0), (x1, y1), i*step/L); pk.beam(YEL, (p[0]-cos(d)*dep/2, p[1]-sin(d)*dep/2, z+.012), (p[0]+cos(d)*dep/2, p[1]+sin(d)*dep/2, z+.012), .10, .01)
        if i < n and rng_.random() < fill: q = lerp((x0, y0), (x1, y1), (i+.5)*step/L); car(q[0]+rng_.uniform(-.12, .12), q[1], z, d+(pi if rng_.random() < .4 else 0)+rng_.uniform(-.03, .03), rng_.choice(COL))
da = DECK_A+.01
for r in ((-1066.5, 296., -1028., 246.5, da), (-1059., 283., -1052.5, 274., da, 90., .7), (-1051., 256.5, -1042., 251.5, da, 90., .7), (-1155., 289.5, -1144., 295.5, da, 70.), (-1137., 281., -1114., 294.5, da, 80.), (-1140.5, 292.5, -1121., 306., da, 80.), (-1158., 277.5, -1141., 274.5, da, 80., .9), (-1126., 277.5, -1113., 287., da, 80., .5), (-1113., 268.5, -1105.5, 276.5, da, 80., .8), (-1101., 272., -1091., 281., da, 80., .5), (-1088., 338.5, -1082., 325., da, 90., .45, 2.6), (-1036.5, 325., -1031.5, 311.5, DECK_B+.01, 90., .5), (-1018.5, 327.5, -1008., 324., DECK_B+.01, 90., .4)): row(*r)
# ------------------------------------------------------------------ awnings of the music shop
AW = world(23, srgb('#7a2430'))
for i in range(4):
    u = u9+1.2+i*3.7; a, b, c, d = F9.at(u, .02), F9.at(u+3.3, .02), F9.at(u+3.3, 1.35), F9.at(u, 1.35); de.quad(AW, (*d, 3.05), (*c, 3.05), (*b, 3.95), (*a, 3.95), two=True); de.quad(AW, (*d, 2.8), (*c, 2.8), (*c, 3.05), (*d, 3.05), two=True)
# ------------------------------------------------------------------ from far: the same shapes with few triangles
for p, z1, a in ((OUTA, 15.2, 0), (OUTB, 15.4, 1)): q = p.simplify(.6); fa.strip(CLAD if False else STONE, ring(q), -.4, z1, True); fa.flat(world(10, srgb('#cbbfa6') if a == 0 else srgb('#a9a6a0')), q, z1)
for a, b, z0, z1 in ((A[22], B[0], 4.75, 15.4), (A[16], B[3], 5.25, 15.4)): fa.beam(STONE, (*a, (z0+z1)/2+(z1-z0)/2), (*b, (z0+z1)/2+(z1-z0)/2), 9., z1-z0)
for i in range(24):
    a, b = 15*i-180, 15*i-165; mid = (a+b)/2; gl = glassy(mid); t = 27 if gl else 33; bay = 3.4 if gl else 4.45; w = 2*pi*RA/24; k = i*w/bay
    fa.mesh(facade(t, (215, 232, 246) if gl else BEI), [P(a, RA, DECK_A), P(b, RA, DECK_A), P(b, RA, TA+1.5), P(a, RA, TA+1.5)], [Nn(a), Nn(b), Nn(b), Nn(a)], ((0, 1, 2), (0, 2, 3)), [(k, 0), (k+w/bay, 0), (k+w/bay, (TA-AZ)/(FT if gl else FT*2)+.9), (k, (TA-AZ)/(FT if gl else FT*2)+.9)])
    fl_ = isflat(mid); fa.quad(WHD if fl_ else WH.k(.86), Q(a, 17.6 if fl_ else 16.6, DECK_B), Q(b, 17.6 if fl_ else 16.6, DECK_B), Q(b, 17.6 if fl_ else 16.6, TB+.5), Q(a, 17.6 if fl_ else 16.6, TB+.5))
    if not fl_:
        for j in range(NB_): z = BZ+j*FB; r0, r1 = (19.2, 18.) if (i+j) % 2 else (18., 19.2); fa.quad(BRN, Q(a, r0, z+.1), Q(b, r1, z+.1), Q(b, r1, z+1.24), Q(a, r0, z+1.24)); fa.quad(WH, Q(a, r0+.02, z-.1), Q(b, r1+.02, z-.1), Q(b, r1+.02, z+.34), Q(a, r0+.02, z+.34))
    fa.quad(WHD, Q(a, 19.4, TB+.2), Q(b, 19.4, TB+.2), Q(b, 18.2, TB+5.2), Q(a, 18.2, TB+5.2), two=True)
fa.cyl(world(10, (205, 205, 200)), *C.CA, TA+1.4, RA, .1, 24); fa.cyl(plain(1, srgb('#8d9297')), *C.CA, TA+1.4, 7.4, 3., 12); fa.cyl(world(10, (208, 206, 198)), *CB, TB+.4, 18., 2., 24)
