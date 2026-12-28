"""Parts of the Templer houses of the Sarona colony: tile roofs with real courses, rolls, ridges, eaves and gutters; stone and plaster walls,
tall windows with louvred shutters, doors with steps, verandas, chimneys. Everything is drawn in the frame of a wall or of a wing."""
from kit_sarona import *
CALM = .84                                                                      # the game's film look adds contrast and saturation
def lin(h):
    """'#rrggbb' -> linear colour factor"""
    c = [((v/12.92) if v <= .04045 else ((v+.055)/1.055)**2.4) for v in (int(h[i:i+2], 16)/255 for i in (1, 3, 5))]; y = .2126*c[0]+.7152*c[1]+.0722*c[2]
    return tuple(max(0., y+(v-y)*CALM) for v in c)
CREAM, OCHRE, WHITE, SAND, ROSE, GREY, HONEY = map(lin, ('#f6e9cf', '#ecd2a0', '#fbf6ea', '#e6cda6', '#edccb0', '#d9d6cb', '#f0dcb4'))
STONE, STONE2, KURKAR = lin('#e6dcc6'), lin('#d9ccb0'), lin('#f6efe0'); WOOD, WOOD2, DARKWOOD = (.98, .92, .84), (.62, .60, .58), (.36, .35, .34)                    # tints of the veneer and deck textures, which are brown themselves
PWOOD = lin('#7b5638')
GREEN, GREEN2, BROWN, BLUEG, OLIVE = map(lin, ('#4a6a55', '#5b7c66', '#7c5a43', '#7f939b', '#6d7857')); IRON = lin('#2a2f31'); ZINC = lin('#9aa0a2'); LWHITE = lin('#f3efe4'); TILE = lin('#b57a63'); DARK = lin('#1b1917')
PL, ST, CO, RT, DK, LS, BR, PQ, VN = 9, 18, 8, 11, 12, 4, 28, 15, 30          # layers: plaster stone concrete rooftiles deck limestone brick parquet veneer
HUES = [lin(h) for h in ('#ad6a52', '#c08066', '#b5705a', '#9f6450', '#c98d70', '#a97563', '#b67a60')]
# ------------------------------------------------------------------ roofs
def tiles(M, P, col=TILE, sp=.29, cr=.38, tier=0):
    """clay tile surface on a convex polygon, first edge = eave (counter-clockwise from outside)"""
    P = [np.array(p, float) for p in P]; e = P[1]-P[0]; L = np.linalg.norm(e); e /= L; n = np.cross(e, P[2]-P[0]); n /= np.linalg.norm(n); t = np.cross(n, e); q = [(float((p-P[0])@e), float((p-P[0])@t)) for p in P]; m = len(q); r = M.r
    W = lambda s, h, o: tuple(P[0]+e*s+t*h+n*o); H = max(v for _, v in q)
    def srange(h):
        a = []
        for i in range(m):
            (s0, h0), (s1, h1) = q[i], q[(i+1) % m]
            if (h0-h)*(h1-h) <= 0 and abs(h1-h0) > 1e-9: a.append(s0+(s1-s0)*(h-h0)/(h1-h0))
            elif abs(h0-h) < 1e-9: a.append(s0)
        return (min(a), max(a)) if a else None
    def hrange(s):
        a = []
        for i in range(m):
            (s0, h0), (s1, h1) = q[i], q[(i+1) % m]
            if (s0-s)*(s1-s) <= 0 and abs(s1-s0) > 1e-9: a.append(h0+(h1-h0)*(s-s0)/(s1-s0))
        return (min(a), max(a)) if a else None
    M.poly3('world', [tuple(p-n*.03) for p in P], sh(col, .30), PL)
    if tier > 1: M.poly3('world', [tuple(p) for p in P], sh(col, 1), PL); return
    k = 0; g = sh(col, 1); hue = lambda: r.choice(HUES); cr = cr if tier == 0 else .52; sp = sp if tier == 0 else .40
    while k*cr < H-.03:
        h0, h1 = k*cr, min(H, (k+1)*cr); a, b = srange(h0+1e-4), srange(h1-1e-4); k += 1
        if not a or not b or a[1]-a[0] < .12: continue
        c = mix(g, hue(), .6); f = r.uniform(.86, 1.04); nseg = max(1, round((a[1]-a[0])/(4.2 if tier == 0 else 9)))
        for j in range(nseg):
            u, v = j/nseg, (j+1)/nseg; f2 = f*r.uniform(.93, 1.07); s = lambda R, x: R[0]+(R[1]-R[0])*x; cc = sh(c, .80*f2); cu = sh(c, .66*f2)
            M.quad('world', W(s(a, u), h0, .034), W(s(a, v), h0, .034), W(s(b, v), h1, .002), W(s(b, u), h1, .002), [cc, cc, cu, cu], PL)
    nr = max(1, int(L/sp)); o = (L-nr*sp)/2; pr = ((-.075, .0, -.80, .60), (-.040, .056, -.38, .92), (.040, .056, .38, .92), (.075, .0, .80, .60)); B = M.buf('world')
    if tier: pr = ((-.10, .0, -.75, .66), (0, .062, 0, 1), (.10, .0, .75, .66))
    ns = [M.dr(tuple(e*a+n*b)) for _, _, a, b in pr]; w = len(pr)
    for i in range(nr):
        s = o+(i+.5)*sp; a, b = hrange(s-.07), hrange(s+.07); a = a or b; b = b or a
        if not a: continue
        h0, h1 = max(a[0], b[0]), min(a[1], b[1])
        if h1-h0 < .15: continue
        h0 -= .035; c0, c1 = sh(mix(g, hue(), .7), r.uniform(.86, 1.12)), sh(mix(g, hue(), .7), r.uniform(.82, 1.08)); ob = len(B.P)
        for h, c in ((h0, c0), (h1, c1)):
            for (ds, dn, *_), nn in zip(pr, ns): B.P.append(M.pt(W(s+ds, h, dn+.012))); B.N.append(nn); B.C.append(c); B.L.append(PL); B.F.append((0., 0.))
        for j in range(w-1): p = ob+j; B.I += [p, p+1, p+w+1, p, p+w+1, p+w]
        if h0 < .05 and tier == 0: M.poly3('world', [W(s+ds, h0, dn+.012) for ds, dn, *_ in pr], sh(c0, .42), PL)
def caps(M, a, b, r=.12, col=TILE, tier=0):
    """ridge or hip tiles between two points"""
    a, b = np.array(a, float), np.array(b, float); d = b-a; L = np.linalg.norm(d)
    if L < .2: return
    d /= L; u = np.cross(d, (0, 1., 0)); u /= np.linalg.norm(u); v = np.cross(u, d); n = max(1, round(L/(.48 if tier == 0 else 1.6))); pr = ((-1, -.35), (-.72, .52), (.0, .95), (.72, .52), (1, -.35)) if tier == 0 else ((-1, -.35), (-.55, .8), (.55, .8), (1, -.35))
    for i in range(n):
        p0, p1 = a+d*L*i/n, a+d*L*min(1, (i+1.1)/n); c = sh(mix(col, lin('#c98d70'), M.r.random()*.6), M.r.uniform(.88, 1.1)); r0, r1 = r, r*.84; q0 = [tuple(p0+u*x*r0+v*y*r0) for x, y in pr]; q1 = [tuple(p1+u*x*r1+v*y*r1) for x, y in pr]
        for j in range(len(pr)-1): M.quad('world', q0[j], q0[j+1], q1[j+1], q1[j], c, PL)
        if tier == 0: M.poly3('world', q0[::-1], sh(c, .5), PL)
def gutter(M, x0, x1, z, y, col, down=(), yg=-1., wall=0., tier=0):
    """half round gutter along x on the front eave, `down` = x positions of pipes, wall = z of the wall behind"""
    r = .075; pr = [(-r, .0), (-r*.75, -r*.8), (0, -r*1.1), (r*.75, -r*.8), (r, .0)] if tier == 0 else [(-r, 0), (-r*.4, -r), (r*.4, -r), (r, 0)]
    for (z0, y0), (z1, y1) in zip(pr, pr[1:]):
        M.quad('plain', (x0, y+y0, z+z0), (x1, y+y0, z+z0), (x1, y+y1, z+z1), (x0, y+y1, z+z1), col, 1, n=(0, -.5, .85) if z1 > 0 else (0, -1, -.1))
    for x in down:
        s = 5 if tier == 0 else 4; M.path('plain', [(x, y-.05, z), (x, y-.20, z), (x, y-.20-(z-wall-.09)*.8, wall+.09), (x, yg+.15, wall+.09), (x, yg+.02, wall+.24)], .042, col, 1, s)
def roof(M, a, b, y, p=.62, L='gable', R='gable', ov=.5, oe=.38, ext=(0, 0), tier=0, col=TILE, yg=-1., gut=ZINC, down=((-1, 1), (-1, 1)), wood=WOOD2, raft=True):
    """pitched roof with the ridge along x over a wing of half sizes a (x) and b (z), wall top y. ends: gable hip half par (parapet wall) open (runs into another roof)"""
    B = b+ov; ye = y-ov*p; yr = y+b*p; E = []
    for k, ex in ((L, ext[0]), (R, ext[1])):
        if k == 'gable': E.append(dict(xe=a+oe, xr=a+oe))
        elif k == 'par': E.append(dict(xe=a-.02, xr=a-.02))
        elif k == 'open': E.append(dict(xe=a+ex, xr=a+ex))
        elif k == 'hip': E.append(dict(xe=a+ov, xr=a+ov-B*.96))
        else: f = .52; zh = B*(1-f); E.append(dict(xe=a+oe, xr=a+oe-zh*.95, zh=zh, yh=ye+(yr-ye)*f))
        E[-1]['k'] = k
    l, rr = E
    if l['xr']+rr['xr'] < 0: m = (rr['xr']-l['xr'])/2; l['xr'], rr['xr'] = -m, m      # pyramid
    for fl in (0, 1):
        le, re = (l, rr) if not fl else (rr, l)
        with M.push(yaw=math.pi if fl else 0):
            P = [(-le['xe'], ye, B), (re['xe'], ye, B)]
            if 'zh' in re: P.append((re['xe'], re['yh'], re['zh']))
            P.append((re['xr'], yr, 0))
            if le['xr']+re['xr'] > .01: P.append((-le['xr'], yr, 0))
            if 'zh' in le: P.append((-le['xe'], le['yh'], le['zh']))
            tiles(M, P, col, tier=tier); M.poly3('world', [(x, h-.13, z) for x, h, z in reversed(P)], sh(wood, .9), DK); M.quad('world', (P[0][0], ye-.15, B-.02), (P[1][0], ye-.15, B-.02), (P[1][0], ye-.015, B-.02), (P[0][0], ye-.015, B-.02), sh(wood, 1.1), VN)
            if gut: gutter(M, P[0][0], P[1][0], B+.06, ye-.02, gut, [(-a+.25 if s < 0 else a-.25) for s in down[fl]], yg, b, tier)
            if raft and tier < 2:
                n = max(2, round(2*a/(.78 if tier == 0 else 1.3)))
                for i in range(n+1):
                    x = -a+2*a*i/n; z0, z1 = b-.02, B-.03; y0, y1 = ye+(B-z0)*p-.13, ye+(B-z1)*p-.13; w, h = .045, .11; c = sh(wood, .85)
                    if tier == 0:
                        for s in (-1, 1): q = [(x+s*w, y0-h, z0), (x+s*w, y1-h, z1), (x+s*w, y1, z1), (x+s*w, y0, z0)]; M.quad('world', *(q if s < 0 else q[::-1]), c, VN)
                    M.quad('world', (x-w, y0-h, z0), (x+w, y0-h, z0), (x+w, y1-h, z1), (x-w, y1-h, z1), c, VN); M.quad('world', (x-w, y1-h, z1), (x+w, y1-h, z1), (x+w, y1, z1), (x-w, y1, z1), c, VN)
            if re['k'] in ('hip', 'half'):
                x, h, z = (re['xe'], ye, B) if re['k'] == 'hip' else (re['xe'], re['yh'], re['zh']); Q = [(x, h, z), (x, h, -z), (re['xr'], yr, 0)]; tiles(M, Q, col, tier=tier); M.poly3('world', [(u, v-.13, w) for u, v, w in reversed(Q)], sh(wood, .9), DK)
                if re['k'] == 'hip': caps(M, (x, h, z), (re['xr'], yr, 0), tier=tier); caps(M, (x, h, -z), (re['xr'], yr, 0), tier=tier)
                else: caps(M, (x, h, z), (re['xr'], yr, 0), .10, tier=tier); caps(M, (x, h, -z), (re['xr'], yr, 0), .10, tier=tier)
                with M.push(0, 0, 0, math.pi/2):
                    M.quad('world', (-z, h-.15, x-.02), (z, h-.15, x-.02), (z, h-.015, x-.02), (-z, h-.015, x-.02), sh(wood, 1.1), VN)
                    if gut: gutter(M, -z, z, x+.06, h-.02, gut, tier=tier)
                    if raft and re['k'] == 'hip' and tier < 2:
                        n = max(2, round(2*b/(.8 if tier == 0 else 1.4)))
                        for i in range(1, n): X = -b+2*b*i/n; z0, z1 = a-.02, x-.03; y0, y1 = ye+(x-z0)*p-.13, ye+(x-z1)*p-.13; c = sh(wood, .85); M.quad('world', (X-.045, y0-.11, z0), (X+.045, y0-.11, z0), (X+.045, y1-.11, z1), (X-.045, y1-.11, z1), c, VN); M.quad('world', (X-.045, y1-.11, z1), (X+.045, y1-.11, z1), (X+.045, y1, z1), (X-.045, y1, z1), c, VN)
            if re['k'] in ('gable', 'half'):                                     # barge boards and the last row of tiles
                x = re['xe']; zt, yt = (0, yr) if re['k'] == 'gable' else (re['zh'], re['yh'])
                for s in (1, -1):
                    q = [(x, ye-.20, s*B), (x, yt-.20, s*zt), (x, yt+.03, s*zt), (x, ye+.03, s*B)]; M.quad('world', *(q if s > 0 else q[::-1]), sh(wood, 1.15), VN); q = [(x-.05, ye-.20, s*B), (x-.05, yt-.20, s*zt), (x, yt-.20, s*zt), (x, ye-.20, s*B)]; M.quad('world', *(q if s > 0 else q[::-1]), sh(wood, .8), VN)
                    caps(M, (x-.03, ye+.01, s*B), (x-.03, yt+.01, s*zt), .085, tier=max(tier, 1))
                if tier == 0:
                    for z in (0,) if re['k'] == 'gable' else (): M.box('world', a-.05, yr-.36, z-.06, x-.01, yr-.22, z+.06, sh(wood, .85), VN, 'xXyzZ')
                    for s in (1, -1): M.box('world', a-.05, y-.18, s*b-.06, x-.01, y-.05, s*b+.06, sh(wood, .85), VN, 'xXyzZ')
    caps(M, (-l['xr'], yr+.03, 0), (rr['xr'], yr+.03, 0), .13, tier=tier)
    for s in (0, 1):                                                              # what a falling body lands on
        with M.push(yaw=math.pi*s): c, d = (l, rr) if not s else (rr, l); M.cface([(-c['xe'], ye, B), (d['xe'], ye, B), (d['xr'], yr, 0), (-c['xr'], yr, 0)])
    return dict(ye=ye, yr=yr, l=l, r=rr)
def shed(M, a, b, y0, y1, ov=.35, tier=0, col=TILE, gut=ZINC, wood=WOOD2, yg=-1., down=(1,), oe=.2, raft=True):
    """lean-to roof falling towards +z: wall line z=-b height y1 (back), z=+b height y0 (front)"""
    p = (y1-y0)/(2*b); ye = y0-ov*p; P = [(-a-oe, ye, b+ov), (a+oe, ye, b+ov), (a+oe, y1, -b), (-a-oe, y1, -b)]; tiles(M, P, col, tier=tier); M.poly3('world', [(x, h-.12, z) for x, h, z in reversed(P)], sh(wood, .9), DK)
    M.quad('world', (-a-oe, ye-.14, b+ov-.02), (a+oe, ye-.14, b+ov-.02), (a+oe, ye-.015, b+ov-.02), (-a-oe, ye-.015, b+ov-.02), sh(wood, 1.1), VN)
    for s in (1, -1): q = [(s*(a+oe), ye-.17, b+ov), (s*(a+oe), y1-.17, -b), (s*(a+oe), y1+.02, -b), (s*(a+oe), ye+.02, b+ov)]; M.quad('world', *(q if s > 0 else q[::-1]), sh(wood, 1.1), VN)
    if gut: gutter(M, -a-oe, a+oe, b+ov+.06, ye-.02, gut, [d*(a-.12) for d in down], yg, b, tier)
    if raft and tier == 0:
        n = max(2, round(2*a/.9))
        for i in range(n+1): x = -a+2*a*i/n; c = sh(wood, .85); f = lambda z: ye+(b+ov-z)*p-.12; M.quad('world', (x-.045, f(-b)-.12, -b), (x+.045, f(-b)-.12, -b), (x+.045, f(b+ov)-.12, b+ov-.03), (x-.045, f(b+ov)-.12, b+ov-.03), c, VN); M.quad('world', (x-.045, f(b+ov)-.12, b+ov-.03), (x+.045, f(b+ov)-.12, b+ov-.03), (x+.045, f(b+ov), b+ov-.03), (x-.045, f(b+ov), b+ov-.03), c, VN)
    M.cface([(-a-oe, ye, b+ov), (a+oe, ye, b+ov), (a+oe, y1, -b), (-a-oe, y1, -b)])
def chimney(M, x, z, y0, y1, w=.52, d=.52, kind='plaster', col=CREAM, pots=2, tier=0):
    l = BR if kind == 'brick' else PL; c = lin('#d9a58c') if kind == 'brick' else col; M.box('world', x-w/2, y0, z-d/2, x+w/2, y1, z+d/2, c, l, 'xXzZ'); e = .07
    M.box('world', x-w/2-e, y1-.30, z-d/2-e, x+w/2+e, y1-.20, z+d/2+e, STONE2, PL); M.box('world', x-w/2-e, y1, z-d/2-e, x+w/2+e, y1+.09, z+d/2+e, STONE2, PL)
    for i in range(pots): M.lathe('world', x+(i-(pots-1)/2)*w*.5, y1+.09, z, [(.10, 0), (.085, .28), (.11, .30), (.11, .35)], 6 if tier else 8, sh(TILE, .8), PL)
    M.box('plain', x-w/2-.04, y0+.02, z-d/2-.04, x+w/2+.04, y0+.38, z+d/2+.04, sh(ZINC, .8), 1, 'xXzZ')
# ------------------------------------------------------------------ windows, doors
def arch(x, y, w, h, k='seg', n=5):
    """opening outline: k = flat | seg (slightly bent lintel) | round"""
    if k == 'flat': return sbox(x-w/2, y, x+w/2, y+h)
    r = w/2; s = {'seg': .14*w, 'round': r}[k]; R = (r*r+s*s)/(2*s); a = math.asin(min(1, r/R)); n = n if k == 'seg' else n+3
    return Polygon([(x-r, y), (x+r, y)]+[(x+R*math.sin(a-2*a*i/n), y+h-R+R*math.cos(a-2*a*i/n)) for i in range(n+1)])
def reveal(M, p, d, col, l=PL, z=0., skip_bottom=False):
    c = list(p.exterior.coords)[:-1]
    if Polygon(c).exterior.is_ccw is False: c = c[::-1]
    for i, (a, b) in enumerate(zip(c, c[1:]+c[:1])):
        if math.dist(a, b) < .01 or (skip_bottom and abs(a[1]-b[1]) < 1e-6 and i == 0): continue
        M.quad('world', (a[0], a[1], z), (a[0], a[1], z-d), (b[0], b[1], z-d), (b[0], b[1], z), col, l)       # looks into the opening
_cell = [0]
def pane(M, x0, y0, x1, y1, z, tile=29, dim=False):
    """glass of a closed house: one bay of the facade atlas gives reflection, a room behind it and light at night"""
    _cell[0] += 1; c = _cell[0]; u0 = c % 97+.03; v0 = 1+(c*7) % 23+.28; w, h = (x1-x0)/3.2, (y1-y0)/3.2; k = min(1, .45/max(w, 1e-6)); kh = min(1, .69/max(h, 1e-6)); w *= k; h *= kh
    M.quad('facade', (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (1, 1, 1), tile, None, [(u0, v0), (u0+w, v0), (u0+w, v0+h), (u0, v0+h)])
def leaf(M, w, h, col, tier=0, slats=True):
    """louvred shutter leaf: x 0..w, y 0..h, front at z=.04"""
    s, r = .065, .08; z = .042
    if tier >= 1:                                                               # further away: slats painted by the atlas (green or brown), real edges
        g = col[1] > col[0]; u0, u1, v0, v1 = (.338, .496, .275, .815) if g else (.10, .455, .08, .855); _cell[0] += 1; c = _cell[0] % 90
        M.quad('facade', (0, 0, z), (w, 0, z), (w, h, z), (0, h, z), (1, 1, 1), 37 if g else 18, None, [(c+u0, 2+v0), (c+u1, 2+v0), (c+u1, 2+v1), (c+u0, 2+v1)]); M.box('plain', 0, 0, 0, w, h, z, col, 0, 'xX'); return
    mid = h*.46; q = M.quad
    for x0, y0, x1, y1 in ((0, 0, s, h), (w-s, 0, w, h), (s, 0, w-s, r*1.3), (s, h-r, w-s, h), (s, mid, w-s, mid+r)): q('plain', (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), col, 0)
    M.box('plain', 0, 0, 0, w, h, z, col, 0, 'xXyY'); q('plain', (s, r, .003), (w-s, r, .003), (w-s, h-r, .003), (s, h-r, .003), sh(col, .10), 0)
    for a, b in ((r*1.3, mid), (mid+r, h-r)):
        n = max(2, round((b-a)/.112)); t = (b-a)/n; c0, c1 = sh(col, 1.08), sh(col, .74)
        for i in range(n): y = a+i*t; q('plain', (s, y+.004, z-.006), (w-s, y+.004, z-.006), (w-s, y+t*.74, .008), (s, y+t*.74, .008), [c0, c0, c1, c1], 0)
def frame(M, p, w, h, x, y, z, col, div=(2, 3), tier=0, t=.055, transom=.74):
    """window frame with glazing bars inside the opening polygon p"""
    q = p.buffer(-t, join_style=2); M.wallpoly('plain', p.difference(q), col, 0, z)
    if tier < 2:
        for (a, b) in zip(list(q.exterior.coords), list(q.exterior.coords)[1:]):
            if math.dist(a, b) > .3 and tier == 0: M.quad('plain', (a[0], a[1], z-.045), (a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], z-.045), col, 0)
    y0, y1 = y+t, y+h-t*1.2; X0, X1 = x-w/2+t, x+w/2-t; yt = y+h*transom if transom else None
    if div[0] > 1:
        for i in range(1, div[0]): X = X0+(X1-X0)*i/div[0]; M.box('plain', X-.04, y0, z-.04, X+.04, y1, z+.012, col, 0, 'Z' if tier else 'xXZ')
    if yt: M.box('plain', X0, yt-.035, z-.04, X1, yt+.035, z+.016, col, 0, 'Z' if tier else 'yYZ')
    top = yt or y1; m = div[1]
    for i in range(1, m): Y = y0+(top-y0)*i/m; M.box('plain', X0, Y-.014, z-.03, X1, Y+.014, z-.004, col, 0, 'Z' if tier else 'yYZ')
    if yt and w > .7 and tier == 0:
        for i in range(div[0]): X = X0+(X1-X0)*(i+.5)/div[0]; M.box('plain', X-.014, yt, z-.03, X+.014, y1, z-.004, col, 0, 'Z')
def surround(M, x, y, w, h, k, style, col, tier=0, sill=True, d=.035):
    """dressed stone round an opening: style band | block | lintel | none"""
    p = arch(x, y, w, h, k)
    if style == 'band':
        o = arch(x, y, w+.30, h+.16, k); ring = o.difference(p).difference(sbox(x-w, y-1, x+w, y)); M.wallpoly('world', ring, col, PL, d); c = [q for q in o.exterior.coords]
        for a, b in zip(c, c[1:]):
            if math.dist(a, b) > .02 and max(a[1], b[1]) > y+.01: M.quad('world', (a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], d), (a[0], a[1], d), sh(col, .92), PL)
    elif style in ('block', 'lintel'):
        n = 5 if tier else 7; top = y+h; r = w/2; s = {'flat': .0, 'seg': .14*w, 'round': r}[k]; H = .27
        for i in range(n):                                                          # voussoirs, the middle one is the keystone
            a0, a1 = -1+2*i/n, -1+2*(i+1)/n; f = lambda a: top-s+s*math.sqrt(max(0, 1-a*a)) if k == 'round' else top-s*a*a; g = 1.16; key = i == n//2; e = .10 if key else 0; hh = H+e; c = sh(col, 1+.10*((i*7) % 5-2)/2*.6); dz = d+(.02 if key else 0)
            q = [(x+a0*r*.985, f(a0)), (x+a1*r*.985, f(a1)), (x+a1*r*g, f(a1)+hh-(.12 if k == 'round' else .0)*abs(a1)), (x+a0*r*g, f(a0)+hh-(.12 if k == 'round' else .0)*abs(a0))]; M.quad('world', *[(u, v, dz) for u, v in q], c, PL)
            for a, b in ((q[2], q[3]), (q[1], q[2]), (q[3], q[0])) if key and tier == 0 else ((q[2], q[3]),) if tier == 0 or key else (): M.quad('world', (a[0], a[1], dz), (a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], dz), sh(c, .85), PL)
        if style == 'block':
            m = max(3, round(h/(.36 if tier == 0 else .45))); t = h/m
            for sg in (-1, 1):
                for i in range(m): L = .30 if i % 2 else .17; a, b = x+sg*r, x+sg*(r+L); c = sh(col, .94+.10*((i*3+1) % 4)/3); y0, y1 = y+i*t+.006, y+(i+1)*t-.006; M.box('world', a, y0, 0, b, y1, d, c, PL, (('X' if sg > 0 else 'x') if tier == 0 else '')+'Z'+('y' if tier == 0 and i % 2 else ''))
    if sill: M.box('world', x-w/2-.13, y-.13, -.06, x+w/2+.13, y, .10, sh(col, 1.03), PL, 'xXyYZ')
def window(M, x, y, w, h, st, tier=0, glass=None):
    """one window in the frame of the wall; returns the hole. st: k arch, sur surround, fr frame colour, sc shutter colour, so open|half|closed|none, div"""
    k = st.get('k', 'seg'); p = arch(x, y, w, h, k, 5 if tier == 0 else 3); d = st.get('deep', .20); z = -min(d, .20)+.03; glass = glass or st.get('glass'); so = st.get('so', 'open'); reveal(M, p, d if st.get('deep') else d+.03, st.get('rv', sh(CREAM, .9)))
    surround(M, x, y, w, h, k, st.get('sur', 'block'), st.get('stone', STONE), tier)
    if so != 'closed':
        frame(M, p, w, h, x, y, z, st.get('fr', LWHITE), st.get('div', (2, 3)), tier); b = p.buffer(-.03, join_style=2).bounds; h2 = b[3]-b[1]
        if glass is None: pane(M, b[0], b[1], b[2], b[3]+(0 if k == 'flat' else .0), z-.045)
        else: glass(p, z-.02)
    c = st.get('sc', GREEN); hs = h-(.14*w if k == 'seg' else 0); lw = w/2-.004; r = M.r
    if so in ('open', 'half') and k != 'round':
        a = (.06, .10) if so == 'open' else (.35+r.random()*.5, .06+r.random()*.3)
        with M.push(x-w/2-.03, y+.01, .045, 0):
            with M.push(0, 0, 0, a[0]): M.push(-lw, 0, 0, 0); leaf(M, lw, hs, c, tier); M.pop()
        with M.push(x+w/2+.03, y+.01, .045, -a[1]): leaf(M, lw, hs, c, tier)
    elif so == 'closed':
        for s in (0, 1):
            with M.push(x-w/2+.005+s*(lw+.004), y+.01, -.08): leaf(M, lw, hs if k != 'round' else h*.74, c, tier)
        if k == 'seg' or k == 'round': M.wallpoly('plain', p.difference(sbox(x-w, y-1, x+w, y+(hs if k == 'seg' else h*.74))), sh(c, .8), 0, -.05)
        M.wallpoly('plain', p, DARK, 0, -d)
    return p
def bars(M, x, y, w, h, z=.02, n=5, col=IRON):
    for i in range(n): X = x-w/2+w*(i+.5)/n; M.tube('plain', (X, y, z), (X, y+h, z), .011, col, 1, 4)
def cellar(M, x, y, w=.62, h=.34, tier=0, col=STONE):
    p = sbox(x-w/2, y, x+w/2, y+h); reveal(M, p, .16, sh(col, .7), PL); M.wallpoly('plain', p, DARK, 0, -.15)
    if tier == 0: bars(M, x, y, w, h, -.05, 4)
    M.box('world', x-w/2-.06, y+h, 0, x+w/2+.06, y+h+.10, .03, sh(col, 1.05), PL, 'xXyYZ'); return p
def door(M, x, w, h, st, tier=0, open_=False, glass=None):
    """wooden panelled double door with a glazed light above; sill at y=0. open_: leaves stand inwards"""
    k = st.get('dk', 'seg'); p = arch(x, 0, w, h, k); d = st.get('deep', .26); glass = glass or st.get('glass'); col = st.get('dc', WOOD); L_, K_ = (VN, 'world') if col in (WOOD, WOOD2, DARKWOOD) else (0, 'plain'); fc = PWOOD if L_ else col; reveal(M, p, d, st.get('rv', sh(CREAM, .9)), skip_bottom=True); surround(M, x, 0, w, h, k, st.get('sur', 'block'), st.get('stone', STONE), tier, sill=False); z = -min(d, .26)+.05; ht = min(2.15, h-.42); t = .06
    M.box('world', x-w/2, -.04, -d, x+w/2, .012, .06, STONE2, LS, 'YZ')
    M.wallpoly('plain', p.difference(p.buffer(-t, join_style=2).union(sbox(x-w/2+t, -.1, x+w/2-t, t+.1))), sh(fc, .8), 0, z); M.box('plain', x-w/2, ht, z-.05, x+w/2, ht+.08, z+.02, sh(fc, .8), 0, 'yYZ')
    g = p.intersection(sbox(x-w, ht+.08, x+w, h+1)).buffer(-t*.9, join_style=2)
    if not g.is_empty:
        b = g.bounds
        if glass: glass(g, z-.02)
        else: pane(M, *b, z-.03)
        for i in (1, 2): X = b[0]+(b[2]-b[0])*i/3; M.box('plain', X-.015, ht+.08, z-.03, X+.015, b[3], z+.005, sh(fc, .8), 0, 'Z')
    lw = w/2-t
    for s in (-1, 1):
        a = -s*(1.45 if open_ else 0)
        with M.push(x+s*lw, 0, z-.02, a):
            x0, x1 = (0, lw) if s < 0 else (-lw, 0); M.box(K_, x0+.003, .02, -.045, x1-.003, ht, 0, col, L_, 'xXYzZ')
            for y0, y1, inset in ((.16, .72, 1), (.86, ht-.14, 1)):
                for zz, sg in ((.004, 1), (-.049, -1)) if open_ else ((.004, 1),):
                    M.box(K_, x0+.10, y0, zz-.012 if sg > 0 else zz-.008, x1-.10, y1, zz+.016 if sg > 0 else zz+.012, sh(col, .72), L_, 'xXyY'+('Z' if sg > 0 else 'z'))
            M.box('plain', (x1 if s < 0 else x0)-.03, 1.0, .0, (x1 if s < 0 else x0)+.0 if s < 0 else x0+.03, 1.16, .02, lin('#b08b45'), 2, 'xXyYZ'); M.tube('plain', ((x1-.06) if s < 0 else x0+.06, 1.08, .05), ((x1-.17) if s < 0 else x0+.17, 1.08, .05), .012, lin('#b08b45'), 2, 5)
    if not open_: M.wallpoly('plain', sbox(x-w/2, 0, x+w/2, ht), DARK, 0, z-.08)
    return p
# ------------------------------------------------------------------ steps, railings, verandas
def steps(M, x, w, n, rise, run=.30, col=STONE, cheeks=True, rail=None, tier=0, z0=0., top=0.):
    """straight flight coming down along +z from the platform edge z0 at height top"""
    for i in range(n): y = top-(i+1)*rise; M.box('world', x-w/2, y-(.35 if i == n-1 else rise), z0+i*run, x+w/2, y+(0), z0+(i+1)*run+.02, col, PL if tier else LS, 'xXYZ')
    H = n*rise; Lz = n*run
    if cheeks:
        for s in (-1, 1): a, b = x+s*w/2, x+s*(w/2+.18); q = [(z0, top+.10), (z0, top-H-.35), (z0+Lz+.12, top-H-.35), (z0+Lz+.12, top-H+.12)]; pr = [(a if s < 0 else b), (b if s < 0 else a)]; lo, hi = min(a, b), max(a, b); M.poly3('world', [(hi, v, u) for u, v in q[::-1]][::-1] if False else [(hi, q[2][1], q[2][0]), (hi, q[1][1], q[1][0]), (hi, q[0][1], q[0][0]), (hi, q[3][1], q[3][0])], sh(col, .95), PL); M.poly3('world', [(lo, q[1][1], q[1][0]), (lo, q[2][1], q[2][0]), (lo, q[3][1], q[3][0]), (lo, q[0][1], q[0][0])], sh(col, .95), PL); M.quad('world', (lo, q[3][1], q[3][0]), (hi, q[3][1], q[3][0]), (hi, q[0][1], q[0][0]), (lo, q[0][1], q[0][0]), sh(col, 1.04), PL); M.quad('world', (lo, q[2][1], q[2][0]), (hi, q[2][1], q[2][0]), (hi, q[3][1], q[3][0]), (lo, q[3][1], q[3][0]), sh(col, .95), PL)
    if rail:
        for s in rail: X = x+s*(w/2+.09); M.tube('plain', (X, top+1.0, z0+.05), (X, top-H+1.0, z0+Lz), .022, IRON, 1, 5); [M.tube('plain', (X, top-H*t, z0+Lz*t+.05*(1-t)), (X, top-H*t+1.0, z0+Lz*t+.05*(1-t)), .014, IRON, 1, 4) for t in (0, .5, 1)]; M.tube('plain', (X, top+.5, z0+.05), (X, top-H+.5, z0+Lz), .012, IRON, 1, 4)
    a, b = x-w/2-.05, x+w/2+.05; M.cface([(a, top, z0-.03), (a, top-H, z0+Lz), (b, top-H, z0+Lz), (b, top, z0-.03)]); return z0+Lz
def rail(M, x0, x1, z, y, h=.95, kind='wood', col=WOOD, tier=0):
    """balustrade along x"""
    L = x1-x0
    if L < .2: return
    if kind == 'iron':
        M.box('plain', x0, y+h-.03, z-.022, x1, y+h, z+.022, col, 1); M.box('plain', x0, y+.10, z-.012, x1, y+.125, z+.012, col, 1, 'yYzZ'); n = max(2, round(L/(.13 if tier == 0 else .22)))
        for i in range(1, n): X = x0+L*i/n; M.quad('plain', (X-.008, y+.12, z), (X+.008, y+.12, z), (X+.008, y+h-.03, z), (X-.008, y+h-.03, z), col, 1); M.quad('plain', (X, y+.12, z+.008), (X, y+.12, z-.008), (X, y+h-.03, z-.008), (X, y+h-.03, z+.008), col, 1)
    elif kind == 'wood':
        M.box('world', x0, y+h-.07, z-.05, x1, y+h, z+.05, col, VN); M.box('world', x0, y+.12, z-.035, x1, y+.19, z+.035, col, VN, 'yYzZ'); n = max(2, round(L/(.16 if tier == 0 else .3)))
        for i in range(1, n): X = x0+L*i/n; M.box('world', X-.022, y+.19, z-.016, X+.022, y+h-.07, z+.016, col, VN, 'xXzZ')
    elif kind == 'stone':                                                         # turned balusters between piers
        M.box('world', x0, y+h-.12, z-.13, x1, y+h, z+.13, col, PL); M.box('world', x0, y, z-.11, x1, y+.12, z+.11, col, PL, 'YzZ'); n = max(2, round(L/(.26 if tier == 0 else .4)))
        for i in range(n): X = x0+L*(i+.5)/n; M.lathe('world', X, y+.12, z, [(.06, 0), (.085, .24), (.045, .50), (.07, h-.24)] if tier == 0 else [(.05, 0), (.08, .26), (.045, h-.24)], 5 if tier == 0 else 4, col, PL, cap=False)
    else:                                                                       # solid parapet with coping
        M.box('world', x0, y, z-.10, x1, y+h-.08, z+.10, col, PL, 'xXzZ'); M.box('world', x0-.03, y+h-.08, z-.15, x1+.03, y+h, z+.15, STONE, PL)
def post(M, x, z, y0, y1, s=.14, col=WOOD, brace=(1, 1), tier=0, cap=True):
    """square timber post with base, capital and curved braces along x"""
    M.box('world', x-s/2, y0, z-s/2, x+s/2, y1, z+s/2, col, VN, 'xXzZ'); e = .03
    if cap: M.box('world', x-s/2-e, y0, z-s/2-e, x+s/2+e, y0+.16, z+s/2+e, sh(col, .9), VN, 'xXYzZ'); M.box('world', x-s/2-e, y1-.62, z-s/2-e, x+s/2+e, y1-.54, z+s/2+e, sh(col, .9), VN)
    for sg, on in ((-1, brace[0]), (1, brace[1])):
        if on:
            pts = [(x+sg*(s/2+.50*(1-math.cos(t))), y1-.52+.50*math.sin(t)) for t in ((0, .52, 1.05, 1.5708) if tier == 0 else (0, 1.5708))]
            for a, b in zip(pts, pts[1:]):
                for zz, bk in ((z+.035, 0), (z-.035, 1)): q = [(a[0], a[1]-.045, zz), (b[0], b[1]-.075, zz), (b[0], b[1], zz), (a[0], a[1]+.045, zz)]; M.quad('world', *(q if (sg > 0) != bool(bk) else q[::-1]), sh(col, .95), VN)
def lantern(M, x, y, z, col=IRON):
    """wall lantern on an arm (glows at night)"""
    M.tube('plain', (x, y+.18, 0), (x, y+.24, z), .014, col, 1, 4); M.lathe('plain', x, y+.10, z, [(.10, 0), (.02, .10), (.012, .14)], 6, col, 1); M.lathe('glow', x, y-.12, z, [(.055, 0), (.085, .21)], 6, lin('#ffd9a0'), 0, smooth=False, cap=2); M.lathe('plain', x, y-.15, z, [(.04, 0), (.065, .03)], 6, col, 1, cap=2)
# ------------------------------------------------------------------ whole house
SIDE = {'S': 0., 'E': math.pi/2, 'N': math.pi, 'W': -math.pi/2}
class Wing:
    """rectangle x0,v0,x1,v1 in the frame of the footprint (x east, v north), h = wall height above the floor, fl = number of floors"""
    def __init__(s, x0, v0, x1, v1, h, fl=1, roof='gable', ax='x', p=.62, L='gable', R='gable', **k):
        s.x0, s.x1, s.z0, s.z1 = x0, x1, -v1, -v0; s.h = h; s.fl = fl; s.roof = roof; s.ax = ax; s.p = p; s.L = L; s.R = R; s.k = k; s.cx, s.cz = (x0+x1)/2, (s.z0+s.z1)/2; s.a, s.b = (x1-x0)/2, (s.z1-s.z0)/2
    def wall(s, d): return {'S': (s.cx, s.z1, 0., s.a), 'E': (s.x1, s.cz, math.pi/2, s.b), 'N': (s.cx, s.z0, math.pi, s.a), 'W': (s.x0, s.cz, -math.pi/2, s.b)}[d]
    def gable(s, d):
        """height of the gable triangle on this side (0 = none) and its kind"""
        if s.roof != 'gable': return 0, None
        if s.ax == 'x' and d in 'EW': k = s.R if d == 'E' else s.L; b = s.b
        elif s.ax == 'z' and d in 'NS': k = s.R if d == 'N' else s.L; b = s.a                          # ridge along z: frame turned by +90 deg, its right end points north
        else: return 0, None
        return (b*s.p if k in ('gable', 'par', 'half') else 0), k
def covers(W, w, d):
    """what other wings hide of this wall, as polygons in wall coordinates"""
    out = []; e = .04
    for o in W:
        if o is w or o.k.get('ghost'): continue
        if d == 'S': on = o.z0 < w.z1+e < o.z1; u = (o.x0-w.cx, o.x1-w.cx)
        elif d == 'N': on = o.z0 < w.z0-e < o.z1; u = (w.cx-o.x1, w.cx-o.x0)
        elif d == 'E': on = o.x0 < w.x1+e < o.x1; u = (w.cz-o.z1, w.cz-o.z0)
        else: on = o.x0 < w.x0-e < o.x1; u = (o.z0-w.cz, o.z1-w.cz)
        if on and u[1] > -99: out.append(sbox(u[0], o.k.get('y0', -9), u[1], o.h+(.35 if o.roof == 'flat' else 0)))
    return unary_union(out) if out else None
def quoins(M, W, w, corner, h, col, tier, y0=0.):
    """alternating corner stones; corner = SE SW NE NW"""
    x = w.x1 if 'E' in corner else w.x0; z = w.z1 if 'S' in corner else w.z0; t = .37 if tier == 0 else .5; n = round((h-y0)/t); t = (h-y0)/n; d = .028; sx = 1 if 'E' in corner else -1; sz = 1 if 'S' in corner else -1
    for o in W:
        if o is not w and o.x0-.05 < x+sx*.05 < o.x1+.05 and o.z0-.05 < z+sz*.05 < o.z1+.05: return
    for i in range(n):
        lx, lz = (.50, .30) if i % 2 else (.30, .50); a, b = y0+i*t+.008, y0+(i+1)*t-.008; c = sh(col, .92+.13*((i*5+2) % 7)/6); X0, X1 = sorted((x-sx*lx, x+sx*d)); Z0, Z1 = sorted((z-sz*lz, z+sz*d))
        # two faces and the edges that catch the light
        zf = Z1 if sz > 0 else Z0; xf = X1 if sx > 0 else X0
        q = [(X0, a, zf), (X1, a, zf), (X1, b, zf), (X0, b, zf)]; M.quad('world', *(q if sz > 0 else (q[1], q[0], q[3], q[2])), c, PL); q = [(xf, a, Z1), (xf, a, Z0), (xf, b, Z0), (xf, b, Z1)]; M.quad('world', *(q if sx > 0 else (q[1], q[0], q[3], q[2])), c, PL)
        if tier == 0:
            xe, ze = x-sx*lx, z-sz*lz; q = [(xe, a, z+sz*d), (xe, a, z), (xe, b, z), (xe, b, z+sz*d)]; M.quad('world', *(q if sx*sz < 0 else q[::-1]), sh(c, .8), PL); q = [(x+sx*d, a, ze), (x, a, ze), (x, b, ze), (x+sx*d, b, ze)]; M.quad('world', *(q if sx*sz > 0 else q[::-1]), sh(c, .8), PL)
            for yy, up in ((b, 1),): L = [(X0, yy, z), (X1, yy, z), (X1, yy, zf), (X0, yy, zf)] if sz > 0 else [(X0, yy, zf), (X1, yy, zf), (X1, yy, z), (X0, yy, z)]; M.quad('world', *(L[::-1] if up else L), sh(c, 1.05 if up else .7), PL)
