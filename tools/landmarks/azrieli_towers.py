"""The three towers: white grid of deep square windows (two rows per floor), open screen crowns, plant on the roofs. Near and far versions."""
from azrieli_plan import *
PW = (250, 250, 250)                                          # painted grid
W = plain(1, (236, 238, 241)); DK = plain(1, (44, 50, 58)); SLOT = plain(1, (30, 36, 44)); FLOODN = (96, 104, 128)
FARF = glow((196, 200, 208)); DEEP = .32                                                    # the windows lie this far behind the white grid
CLIT = glow((112, 120, 138)); SOFF = glow((46, 48, 58))                                     # undersides of the bands: grey by day, a cool shimmer of floodlight at night
def tiles(g, m, a, b, z0, z1, nb, seed=0, step=(2, 3)):
    """window plane of a straight stretch of nb bays: patches of a few bays and floors take one of the two tiles, so that no pattern repeats"""
    F = 2*ROW; z = z0; rnd = random.Random(seed); v = max(1, round(z0/F)+1)
    while z < z1-1e-6:
        h = min(rnd.choice(step)*F, z1-z); u = 0.
        while u < nb-1e-6: w = min(rnd.choice((1, 2)), nb-u); g.facade(33+rnd.randrange(2), lerp(a, b, u/nb), lerp(a, b, (u+w)/nb), z, z+h, u, v, hypot(b[0]-a[0], b[1]-a[1])/nb, F, PW); u += w
        v += round(h/F); z += h
def grid(g, a, b, z0, z1, cols, e, bar=(.64, .56), tops=60., lines=True):
    """white bars in front of the window plane, outer face on a -> b; cols windows between two corner piers e wide"""
    L = hypot(b[0]-a[0], b[1]-a[1]); t = ((b[0]-a[0])/L, (b[1]-a[1])/L); r = (t[1], -t[0]); P = lambda u, d, z: (a[0]+t[0]*u-r[0]*d, a[1]+t[1]*u-r[1]*d, z); w = (L-2*e)/cols; k = .02; D = DEEP+.02
    for i in range(cols+1):
        u0, u1 = (0., e+bar[0]/2) if i == 0 else (L-e-bar[0]/2, L) if i == cols else (e+w*i-bar[0]/2, e+w*i+bar[0]/2); g.quad(W, P(u0, k, z0), P(u1, k, z0), P(u1, k, z1), P(u0, k, z1))
        if i < cols: g.quad(W, P(u1, k, z0), P(u1, D, z0), P(u1, D, z1), P(u1, k, z1))
        if i: g.quad(W, P(u0, D, z0), P(u0, k, z0), P(u0, k, z1), P(u0, D, z1))
    n = round((z1-z0)/ROW)
    for j in range(n+1):
        z = z0+(z1-z0)*j/n; e0, e1 = (z, z+bar[1]/2) if j == 0 else (z-bar[1]/2, z) if j == n else (z-bar[1]/2, z+bar[1]/2); g.quad(W, P(0, 0, e0), P(L, 0, e0), P(L, 0, e1), P(0, 0, e1))
        if j: g.quad(SOFF, P(0, D, e0), P(L, D, e0), P(L, 0, e0), P(0, 0, e0))
        if j < n and e1 < tops: g.quad(W, P(0, 0, e1), P(L, 0, e1), P(L, D, e1), P(0, D, e1))
def ring_grid(g, r, i0, i1, z0, z1, bar=(.64, .56), tops=60., skip=1):
    """the same grid around the circular tower, columns i0..i1 of 64"""
    n = 64; K = pi*2/n; C = lambda a, R, z: (RC[0]+R*cos(a), RC[1]+R*sin(a), z); N = lambda a: (cos(a), sin(a), 0.); h = bar[0]/2/r; D = DEEP+.02; k = .03
    for i in range(i0, i1+1):
        a = K*i; g.quad(W, C(a-h, r-k, z0), C(a+h, r-k, z0), C(a+h, r-k, z1), C(a-h, r-k, z1)); g.quad(W, C(a+h, r-k, z0), C(a+h, r-D, z0), C(a+h, r-D, z1), C(a+h, r-k, z1)); g.quad(W, C(a-h, r-D, z0), C(a-h, r-k, z0), C(a-h, r-k, z1), C(a-h, r-D, z1))
    m = round((z1-z0)/ROW); s = range(i0, i1+1, skip)
    for j in range(m+1):
        z = z0+(z1-z0)*j/m; e0, e1 = (z, z+bar[1]/2) if j == 0 else (z-bar[1]/2, z) if j == m else (z-bar[1]/2, z+bar[1]/2); c = len(s); I = [t for q in range(c-1) for t in ((q, q+1, c+q+1), (q, c+q+1, c+q))]
        g.mesh(W, [C(K*i, r, e0) for i in s]+[C(K*i, r, e1) for i in s], [N(K*i) for i in s]*2, I)
        if j: g.mesh(SOFF, [C(K*i, r-D, e0) for i in s]+[C(K*i, r, e0) for i in s], (0, 0, -1), I)
        if j < m and e1 < tops: g.mesh(W, [C(K*i, r, e1) for i in s]+[C(K*i, r-D, e1) for i in s], (0, 0, 1), I)
def lit_rows(g, a, b, z0, u0, w, n0, n1, seed):
    """the mall floors inside the round tower: two window rows of lit shops, one dark row"""
    F = 2*ROW; rnd = random.Random(seed)
    for k, z in enumerate((L1, L2, L3)):
        for (e0, e1, v0, v1, t) in ((z, z+F, 0., .999, 34 if k else 33), (z+F, z+F+ROW, 40+k, 40.5+k, 33)):
            g.mesh(facade(t, PW), [(a[0], a[1], e0), (b[0], b[1], e0), (b[0], b[1], e1), (a[0], a[1], e1)], [n0, n1, n1, n0], ((0, 1, 2), (0, 2, 3)), [(u0, v0), (u0+w, v0), (u0+w, v1), (u0, v1)])
def ac_unit(g, x, y, z, ang, fans=2):
    """roof cooling unit with fans"""
    c = plain(1, (206, 206, 200)); g.box(c, x, y, z+.25, 1.05*fans, 1.05, 1.15, ang, 'nsewt')
    for i in range(fans): u = (i-(fans-1)/2)*1.05; X, Y = x+cos(ang)*u, y+sin(ang)*u; g.cyl(DK, X, Y, z+1.41, .43, .03, 8, top=True)
def crown_screen(g, gl, ring_, z0, z1, mod, closed=True, inner=.6):
    """open screen of tall white fins on top of a tower, with a light trough behind them"""
    P = ring_+[ring_[0]] if closed else ring_; top = z1
    g.sweep(W, ring_, [(-inner, top-.55), (-inner, top), (.12, top), (.12, top-.55), (-.10, top-.55), (-inner, top-.55)], closed)
    g.sweep(W, ring_, [(-.10, z0-.25), (.12, z0-.25), (.12, z0+.18), (-inner, z0+.18)], closed)
    gl.sweep(glow((255, 250, 238)), ring_, [(-inner+.02, z0+.20), (-inner+.36, z0+.20)], closed); gl.sweep(CLIT, ring_, [(-inner, top-.57), (.12, top-.57)][::-1], closed)
    for a, b in zip(P[:-1], P[1:]):
        L = hypot(b[0]-a[0], b[1]-a[1]); n = max(1, round(L/mod)); ang = math.atan2(b[1]-a[1], b[0]-a[0]); t = (cos(ang), sin(ang)); r = (t[1], -t[0])
        for i in range(n):
            u = L*(i+.5)/n if L < mod*1.5 else L*i/n; x, y = a[0]+t[0]*u-r[0]*.10, a[1]+t[1]*u-r[1]*.10; gl.box(FARF, x, y, z0+.18, .34, .44, top-.55-z0-.18, ang, 's'); gl.box(CLIT, x, y, z0+.18, .34, .44, top-.55-z0-.18, ang, 'new')     # floodlit from inside at night
def tower_top(g, gl, poly, z, core, corez, seed, cool=()):
    """deck behind the screen, walkway ring, core block with plant, cooling units"""
    g.flat(world(8, (196, 188, 172)), poly, z); g.prism(world(8, (206, 204, 198)), core, z, corez, top=world(10, (198, 200, 202)))
    for x, y, a, n in cool: ac_unit(g, x, y, z, a, n)
def towers(m):
    N = m.group('round', far=150); F = m.group('round_mid', near=150); GL = CR = m.group('round_crown', far=300); FC = m.group('round_far', near=300)
    # ---------------- round tower: 64 windows around, 98 rows
    nb = 32; seg = 64; base = -1.2; TOPR = ROUND_TOP; crown = 5.7; zt = TOPR-crown; P = [(RC[0]+RR*cos(2*pi*i/seg), RC[1]+RR*sin(2*pi*i/seg)) for i in range(seg)]; PI = [(RC[0]+(RR-DEEP)*cos(2*pi*i/seg), RC[1]+(RR-DEEP)*sin(2*pi*i/seg)) for i in range(seg)]; nr = lambda i: (cos(2*pi*i/seg), sin(2*pi*i/seg), 0.)
    out = lambda a: A_N-.04 < a % (2*pi) < A_S+.04
    rows = []; z = L4
    while z < zt-1e-6: rows.append(z); z += 2*ROW
    for i in range(0, seg, 2):
        a, b, c = PI[i], PI[(i+1) % seg], PI[(i+2) % seg]; mid = 2*pi*(i+1)/seg; u = i/2
        if out(mid):
            for (p, q, w, n0, n1, du) in ((a, b, .5, nr(i), nr(i+1), 0.), (b, c, .5, nr(i+1), nr(i+2), .5)):
                lit_rows(N, p, q, 0, u+du, w, n0, n1, i); None
        rnd = random.Random(i*7+3); k = 0
        while k < len(rows):
            n = min(rnd.choice((2, 3, 4)), len(rows)-k); z0 = rows[k]; z1 = rows[k+n] if k+n < len(rows) else zt; t = 33+rnd.randrange(2); v = 5+k
            for (p, q, w, n0, n1, du) in ((a, b, .5, nr(i), nr(i+1), 0.), (b, c, .5, nr(i+1), nr(i+2), .5)):
                N.mesh(facade(t, PW), [(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], [n0, n1, n1, n0], ((0, 1, 2), (0, 2, 3)), [(u+du, v), (u+du+w, v), (u+du+w, v+(z1-z0)/(2*ROW)), (u+du, v+(z1-z0)/(2*ROW))])
            k += n
    I = [i for i in range(seg) if out(2*pi*(i+.5)/seg)]; i0, i1 = min(I), max(I)+1; Q = m.group('round_up', far=150, cast=False); ring_grid(N, RR, i0, i1, 0., L4); ring_grid(N, RR, 0, 64, L4, L4+ROW*8); ring_grid(Q, RR, 0, 64, L4+ROW*8, zt, skip=2)
    N.sweep(world(27, (190, 190, 194)), [(RC[0]+(RR+.03)*cos(2*pi*i/seg), RC[1]+(RR+.03)*sin(2*pi*i/seg)) for i in range(i0, i1+1)], [(0, base-.6), (0, -.02), (-.4, .02)])
    m.cprism(circle(*RC, RR, 32), base-.6, L4+20)
    crown_screen(CR, GL, P[::1], zt, TOPR, 2.2)
    core = circle(*RC, 13.6, 40); units = [(RC[0]+17.2*cos(a), RC[1]+17.2*sin(a), a+pi/2, 2) for a in [2*pi*i/22 for i in range(22)] if .35 < (a % pi)]
    tower_top(CR, GL, circle(*RC, RR-.62, 64), zt+.1, core, TOPR-1.2, 1, units); CR.sweep(world(8, (214, 206, 190)), ring(circle(*RC, RR-.7, 48)), [(0, zt+3.6), (0, zt+3.9), (-3.0, zt+3.9), (-3.0, zt+3.6), (0, zt+3.6)], True)
    for i in range(24): a = 2*pi*i/24; CR.beam(W, (RC[0]+13.6*cos(a), RC[1]+13.6*sin(a), zt+3.75), (RC[0]+(RR-3.6)*cos(a), RC[1]+(RR-3.6)*sin(a), zt+3.75), .22, .3)
    CR.cyl(plain(0, (226, 226, 222)), *RC, TOPR-1.2, 5.2, .05, 32); CR.cyl(plain(0, (190, 152, 60)), *RC, TOPR-1.15, 3.4, .04, 32); CR.cyl(plain(0, (226, 226, 222)), *RC, TOPR-1.11, 2.8, .04, 32)
    CR.tube(STEEL, (RC[0]+6, RC[1]-3, TOPR-1.2), (RC[0]+6, RC[1]-3, TOPR+9), .09, 6); GL.ball(glow((255, 40, 30)), RC[0]+6, RC[1]-3, TOPR+9, .25, 8)
    # observation floor just under the crown and lit cornice lines
    for zz in (zt-.05,): GL.sweep(glow((210, 226, 255)), P, [(.13, zz-.10), (.13, zz+.02)], True)
    n = 32
    for i in range(n):
        a0, a1 = 2*pi*i/n, 2*pi*(i+1)/n; p, q = (RC[0]+RR*cos(a0), RC[1]+RR*sin(a0)), (RC[0]+RR*cos(a1), RC[1]+RR*sin(a1)); n0, n1 = (cos(a0), sin(a0), 0), (cos(a1), sin(a1), 0)
        for z0, z1, v0, v1, t in ((base, L2, .1, .999, 33), (L2, L2+3.8, 0., .999, 34), (L2+3.8, L3, 3., 3.5, 33), (L3, L3+3.8, 0., .999, 33), (L3+3.8, L4, 4., 4.5, 33), (L4, zt, 5., 5+(zt-L4)/3.8, 33+(i % 3 == 1))): F.mesh(facade(t, PW), [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [n0, n1, n1, n0], ((0, 1, 2), (0, 2, 3)), [(i, v0), (i+1, v0), (i+1, v1), (i, v1)])
    FP = [(RC[0]+RR*cos(2*pi*i/n), RC[1]+RR*sin(2*pi*i/n)) for i in range(n)]; far_top(FC, FP, zt, TOPR, circle(*RC, 13.6, 16), TOPR-1.2)
    # ---------------- square tower
    N = m.group('square', far=150); F = m.group('square_mid', near=150); CR = m.group('square_crown', far=300); FC = m.group('square_far', near=300); T0, T1, T2, T3 = SQ; flat_tower(m, N, F, CR, FC, SQ, SQ_TOP, 9, 7.6, [(-1.2, 0), (-1.6, 1), (-1.7, 2), (L4, 3)], 11, notch=(2, 0))
    c = ((T0[0]+T2[0])/2, (T0[1]+T2[1])/2); a = math.atan2(T1[1]-T0[1], T1[0]-T0[0]); core = rect(*c, 21, 21, a); zt = SQ_TOP-7.6+1.6
    U = [(c[0]+cos(a)*u-sin(a)*v, c[1]+sin(a)*u+cos(a)*v, a if abs(v) > 11 else a+pi/2, 3) for u in (-9, -5, -1, 3, 7) for v in (-13.6, 13.6)]+[(c[0]+cos(a)*u-sin(a)*v, c[1]+sin(a)*u+cos(a)*v, a+pi/2, 3) for v in (-8, -4, 0, 4, 8) for u in (-13.6, 13.6)]
    tower_top(CR, CR, Polygon(inset(SQ, .62)), zt, core, SQ_TOP-.6, 3, U); CR.sweep(world(8, (214, 206, 190)), inset(SQ, .7), [(0, SQ_TOP-1.6), (0, SQ_TOP-1.3), (-2.6, SQ_TOP-1.3), (-2.6, SQ_TOP-1.6), (0, SQ_TOP-1.6)], True)
    # ---------------- triangular tower
    N = m.group('triangle', far=150); F = m.group('triangle_mid', near=150); CR = m.group('triangle_crown', far=300); FC = m.group('triangle_far', near=300); flat_tower(m, N, F, CR, FC, TR, TR_TOP, 14, 5.7, [(-1.2, 0), (-1.2, 1), (L4, 2)], 23)
    c = (sum(p[0] for p in TR)/3, sum(p[1] for p in TR)/3); core = Polygon([lerp(c, p, .52) for p in TR]).buffer(0); zt = TR_TOP-5.7+.1; U = []
    for k in range(3):
        p, q = lerp(c, TR[k], .72), lerp(c, TR[(k+1) % 3], .72); a = math.atan2(q[1]-p[1], q[0]-p[0])
        for t in (.2, .3, .4, .5, .6, .7, .8): x, y = lerp(p, q, t); U.append((x, y, a, 2))
    tower_top(CR, CR, Polygon(inset(TR, .62)), zt, core, TR_TOP-.8, 5, U); CR.sweep(world(8, (214, 206, 190)), inset(TR, .7), [(0, TR_TOP-1.7), (0, TR_TOP-1.4), (-2.4, TR_TOP-1.4), (-2.4, TR_TOP-1.7), (0, TR_TOP-1.7)], True)
    CR.cyl(plain(0, (226, 226, 222)), *c, TR_TOP-.8, 3.6, .05, 32); CR.cyl(plain(0, (190, 152, 60)), *c, TR_TOP-.75, 2.4, .04, 32); CR.cyl(plain(0, (226, 226, 222)), *c, TR_TOP-.71, 1.9, .04, 32)
def inset(P, d): return ring(Polygon(P).buffer(-d, join_style='mitre', mitre_limit=6))
def far_top(F, P, zt, top, core, cz):
    """crown of the far version: dark slots with white fins, a light band, the roof"""
    m = len(P)
    for i in range(m):
        a, b = P[i], P[(i+1) % m]; L = hypot(b[0]-a[0], b[1]-a[1]); r = ((b[1]-a[1])/L, -(b[0]-a[0])/L, 0); F.quad(SLOT, (*a, zt), (*b, zt), (*b, top), (*a, top), r); k = max(1, round(L/4.3)); x = lambda u, z, o=.12: (a[0]+(b[0]-a[0])*u/L+r[0]*o, a[1]+(b[1]-a[1])*u/L+r[1]*o, z)
        F.quad(W, x(0, top-.8), x(L, top-.8), x(L, top), x(0, top), r); F.quad(W, x(0, zt-.3), x(L, zt-.3), x(L, zt+.5), x(0, zt+.5), r); F.quad(glow((150, 146, 138)), x(0, zt+.6), x(L, zt+.6), x(L, zt+1.5), x(0, zt+1.5), r)
        for j in range(k): u = L*(j+.5)/k; F.quad(FARF, x(u-.4, zt+.5, .16), x(u+.4, zt+.5, .16), x(u+.4, top-.8, .16), x(u-.4, top-.8, .16), r)
    F.flat(world(8, (200, 192, 176)), Polygon(P), top-.02); F.prism(world(8, (206, 204, 198)), core, top-.02, top+1.2, bottom=False)
def flat_tower(m, N, F, CR, FC, P, top, nb, crown, bases, seed, notch=None):
    zt = top-crown; k = len(P)
    for z0, i in bases:
        a, b = P[i], P[(i+1) % k]; L = hypot(b[0]-a[0], b[1]-a[1]); t = ((b[0]-a[0])/L, (b[1]-a[1])/L); r = (t[1], -t[0], 0); e = .55; a_, b_ = (a[0]+t[0]*e, a[1]+t[1]*e), (b[0]-t[0]*e, b[1]-t[1]*e); zb = max(z0, 0.) if z0 < 1 else z0; n = nb
        if z0 < 0: N.sweep(world(27, (190, 190, 194)), [a, b], [(.03, z0-.6), (.03, -.02), (-.4, .02)])
        full = zb+math.floor((zt-zb)/(2*ROW)+1e-6)*2*ROW; cols = 2*nb; w = (L-2*e)/cols; I = lambda p, d=DEEP: (p[0]-r[0]*d, p[1]-r[1]*d)
        if notch and i == notch[0]:                           # recessed strip of balconies beside the north corner: two windows wide, two windows from the corner
            u0, u1 = e+w*2, e+w*4; p0, p1 = lerp(a, b, u0/L), lerp(a, b, u1/L); D = 2.5; q0, q1 = I(p0, D), I(p1, D)
            tiles(N, m, I(a_), I(p0), zb, full, 1, seed=seed+90); tiles(N, m, I(p1), I(b_), zb, full, nb-2, seed=seed+91)
            grid(N, a, p0, zb, full, 2, e/2); grid(N, p1, b, zb, full, cols-4, e/2)
            N.quad(W, (*p0, zb), (*q0, zb), (*q0, full), (*p0, full)); N.quad(W, (*q1, zb), (*p1, zb), (*p1, full), (*q1, full)); N.facade(28, q0, q1, zb, full, 0, 30, u1-u0, 2*ROW); z = zb
            while z < full-1:
                N.quad(W, (*p0, z), (*p1, z), (*p1, z+.28), (*p0, z+.28)); N.quad(W, (*p0, z+.28), (*p1, z+.28), (*q1, z+.28), (*q0, z+.28)); N.quad(SOFF, (*q0, z), (*q1, z), (*p1, z), (*p0, z)); N.quad(glass((150, 176, 190)), (*p0, z+.3), (*p1, z+.3), (*p1, z+1.35), (*p0, z+1.35))
                pm = lerp(q0, q1, .5); N.quad(glow((255, 214, 130)), *[(pm[0]+t[0]*s*.6+r[0]*.06, pm[1]+t[1]*s*.6+r[1]*.06, z+h) for s, h in ((-1, 3.2), (1, 3.2), (1, 3.4), (-1, 3.4))]); z += 2*ROW
        else: tiles(N, m, I(a_), I(b_), zb, full, nb, seed=seed+i*17); grid(N, a, b, zb, full, cols, e)
        if zt-full > .05: N.quad(W, (*a, full), (*b, full), (*b, zt), (*a, zt), r)
        F.mesh(facade(33, PW), [(*a, zb), (*b, zb), (*b, zt), (*a, zt)], r, ((0, 1, 2), (0, 2, 3)), [(0, 1+zb/3.8), (nb, 1+zb/3.8), (nb, 1+zt/3.8), (0, 1+zt/3.8)])
        if z0 < 0: F.quad(W, (*a, z0), (*b, z0), (*b, 0), (*a, 0), r)
    # crown: two rows of tall slots under the open screen
    if crown > 7:
        zz = zt+2.0; Q = inset(P, .45); CR.sweep(SLOT, Q, [(0, zt), (0, zz)], True); CR.sweep(W, P, [(-.45, zz-.02), (0, zz-.02), (0, zz+.0)], True)
        for a, b in zip(P, P[1:]+P[:1]):
            L = hypot(b[0]-a[0], b[1]-a[1]); n = round(L/2.09); an = math.atan2(b[1]-a[1], b[0]-a[0])
            for i in range(n+1): p = lerp(a, b, min(max(i/n, .006), .994)); CR.box(W, p[0]+sin(an)*-.0-(-sin(an))*0, p[1], zt, .36, .5, 2., an, 'nsew')
        crown_screen(CR, CR, P, zz, top, 2.09)
    else: crown_screen(CR, CR, P, zt, top, 2.09)
    CR.sweep(glow((210, 226, 255)), P, [(.13, zt-.10), (.13, zt+.02)], True); far_top(FC, P, zt, top, Polygon([lerp((sum(p[0] for p in P)/k, sum(p[1] for p in P)/k), p, .55) for p in P]), top)
