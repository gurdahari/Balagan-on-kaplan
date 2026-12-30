"""Towers that make the skyline of Kaplan Street: detailed versions up to 700 m, cheap ones beyond.
  python3 tools/landmarks/kaplan_towers.py [part ...]     -> game/assets/landmarks/kaplan_towers.pack.json"""
import time; _t0 = time.time()
from furn_sarona import *
OX, OY = 100., 60.; OZ = round(float(T(100., 60.)), 2); pi = math.pi; FAR = 700.
M = Model('kaplan_towers', (OX, OY, OZ)); R = random.Random(3)
P = lambda x, y: (x-OX, OY-y)
gz = lambda x, y: float(T(x, y))+.14-OZ                                                     # pavement height in the model
LST, LS2, WH, GREYM, DGREY = lin('#d8d3c8'), lin('#bdb8ae'), lin('#efece4'), lin('#8d9396'), lin('#33373a'); RAIL = lin('#d4e2e6'); CONC = lin('#b9b2a4')
LOD = 0                                                                                  # 0 detailed, 1 far version
def face(b, side, y=0.):
    """frame of one side of the block b = (x0, z0, x1, z1) (x east, z south in the tower frame); wall x runs to the right seen from outside. -> width"""
    x0, z0, x1, z1 = b; cx, cz = (x0+x1)/2, (z0+z1)/2; X, Z, a, w = dict(S=(cx, z1, 0., x1-x0), N=(cx, z0, pi, x1-x0), E=(x1, cz, pi/2, z1-z0), W=(x0, cz, -pi/2, z1-z0))[side]; M.push(X, y, Z, a); return w
def fq(x0, x1, y0, y1, z, tile, n=1, v0=2, bay=3.2, col=(1, 1, 1), v1=None, u=None, k=None):
    """facade quad: n floors, whole bays, own rooms behind the glass"""
    k = k or max(1, round((x1-x0)/bay)); u = R.randrange(60) if u is None else u; v1 = v0+n if v1 is None else v1; M.quad('facade', (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), col, tile, None, [(u, v0), (u+k, v0), (u+k, v1), (u, v1)])
def bands(x0, x1, ys, h, z0, z1, col, l=PL, kind='world', f='yYZ'):
    for y in ys: M.box(kind, x0, y, z0, x1, y+h, z1, col, l, f if not LOD else 'yZ')
def balconies(x0, x1, d, y0, n, fh, z=0., col=WH, lip=.42, slab=.30, sides='xX', top=False):
    """stack of balconies: white slab with a solid lip and a glass railing"""
    for k in range(n):
        y = y0+k*fh
        if LOD: M.box('world', x0, y-slab, z, x1, y+.55, z+d, col, PL, 'yZ'+sides); continue
        M.box('world', x0, y-slab, z, x1, y+lip, z+d, col, PL, 'yYZ'+sides); q = z+d-.06; M.quad('glass', (x0+.05, y+lip, q), (x1-.05, y+lip, q), (x1-.05, y+1.08, q), (x0+.05, y+1.08, q), RAIL); M.box('plain', x0+.03, y+1.08, q-.03, x1-.03, y+1.12, q+.03, GREYM, 1, 'yZ')
        for s, X in (('x', x0+.06), ('X', x1-.06)):
            if s in sides: M.quad('glass', (X, y+lip, z), (X, y+lip, q), (X, y+1.08, q), (X, y+1.08, z), RAIL)
    if top: M.box('world', x0, y0+n*fh-slab, z, x1, y0+n*fh, z+d, col, PL, 'yYZ'+sides)
def pier(x0, x1, y0, y1, z0, z1, col=LST, l=PL, f='xXZ'): M.box('world', x0, y0, z0, x1, y1, z1, col, l, f)
def block(b, y0, y1, roof=True, col=LS2, l=DK, under=False):
    """roof and collision of a block"""
    x0, z0, x1, z1 = b
    if roof: M.quad('world', (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), col, l)
    if under: M.quad('world', (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), col, PL)
    if not LOD: M.solid(x0, y0, z0, x1, y1, z1)
def rim(b, y0, y1, t=.35, col=WH, l=PL, out=.12):
    """parapet round a flat roof"""
    x0, z0, x1, z1 = b; x0 -= out; z0 -= out; x1 += out; z1 += out
    for q, f in (((x0, z0, x1, z0+t), 'xXyYzZ'), ((x0, z1-t, x1, z1), 'xXyYzZ'), ((x0, z0+t, x0+t, z1-t), 'xXyY'), ((x1-t, z0+t, x1, z1-t), 'xXyY')): M.box('world', q[0], y0, q[1], q[2], y1, q[3], col, l, f)
def machines(b, y, n, h=(1.2, 2.4), r=R):
    """coolers and ducts on a roof"""
    if LOD: return
    x0, z0, x1, z1 = b
    for _ in range(n):
        w, d, q = r.uniform(1.4, 3.), r.uniform(1.2, 2.4), r.uniform(*h); x, z = r.uniform(x0+w/2+.3, max(x0+w/2+.31, x1-w/2-.3)), r.uniform(z0+d/2+.3, max(z0+d/2+.31, z1-d/2-.3)); M.box('plain', x-w/2, y, z-d/2, x+w/2, y+q, z+d/2, r.choice([lin('#c6cacb'), lin('#aeb3b5'), lin('#d8d9d5')]), 1, 'xXYzZ')
        r.random() < .7 and M.lathe('plain', x, y+q, z, [(.5, 0), (.5, .12), (.42, .14)], 8, DGREY, 1)
def edges(p):
    """edges of a polygon in x, z as (a, b) with a -> b running to the right seen from outside"""
    c = list(shapely.geometry.polygon.orient(p, -1.).exterior.coords)[:-1]; return [(b, a) for a, b in zip(c, c[1:]+c[:1])]
def edge(a, b, y=0.):
    """wall frame on an edge of a polygon -> length"""
    L = math.dist(a, b); M.push((a[0]+b[0])/2, y, (a[1]+b[1])/2, math.atan2(-(b[1]-a[1])/L, (b[0]-a[0])/L)); return L
def podium(poly, y0, fl, fh, gh=4.6, bay=4.3, stone=LST, tile=28, shops=(42, 51, 43, 44), deck=True, arcade=False):
    """white stone frame building of a few floors on a real footprint (model x, z); y0 = lowest pavement"""
    H = gh+fl*fh; top = y0+H
    for i, (a, b) in enumerate(edges(poly)):
        L = edge(a, b, y0); n = max(1, round(L/bay)); w = L/n; t = .5
        if L < 2.2: M.quad('world', (-L/2, -1, 0), (L/2, -1, 0), (L/2, H, 0), (-L/2, H, 0), stone, PL); M.pop(); continue
        fq(-L/2, L/2, gh, H-.6, -t, tile, fl, k=n)
        if not LOD:
            for j in range(n): fq(-L/2+w*j, -L/2+w*j+w, 0, gh-.5, -t, shops[(i*3+j) % len(shops)], 1, v0=.02, v1=.98, k=max(1, round(w/3.2)))
            for j in range(n+1): x = -L/2+w*j; pier(max(-L/2, x-.45), min(L/2, x+.45), -1.2, H, -t, .0, stone)
            for k in range(fl): y = gh-.5+k*fh; M.box('world', -L/2, y, -t, L/2, y+.85, -.05 if k else .25, stone, PL, 'yYZ')
            M.box('world', -L/2, H-.7, -t, L/2, H+.9, .06, stone, PL, 'yYZz'); M.solid(-L/2, -1.2, -.6, L/2, H+.9, 0)
        else: M.box('world', -L/2, H-.7, -t, L/2, H+.9, .06, stone, PL, 'yYZ'); M.box('world', -L/2, gh-.5, -t, L/2, gh+.35, .1, stone, PL, 'yYZ'); fq(-L/2, L/2, -1.2, gh-.5, -t, 41, 1, k=n)
        M.pop()
    M.flat('world', poly, top, lin('#cfc4b4') if deck else CONC, DK if deck else CO); not LOD and M.cflat(poly, top); return top
# ------------------------------------------------------------------ three residential towers on the south edge of the park
def gindi(cx, cy, yaw, foot, mirror=False):
    y0 = min(gz(x, y) for x, y in foot); poly = Polygon([P(*q) for q in foot]); top = podium(poly, y0, 4, 3.35); X, Z = P(cx, cy); fh = 3.1; s = -1 if mirror else 1
    with M.push(X, y0, Z, yaw):
        base = top-y0; n = 26; T0 = base+n*fh; H = T0+3*fh                                    # n floors of the shaft, three terrace floors under the crown
        Nb, Sb, Rb = (-12.5, -6.7, 12.5, 6.3), (-16.3, 9.2, 16.3, 18.), (-13.4, 6.3, 13.4, 9.2); W = dict(E='E', W='W')
        # north part: park side with four window bays between two stacks of balconies
        w = face(Nb, 'N'); fq(-6.3, 6.3, base, T0, -.35, 28, n, k=4); [fq(s_*6.3 if s_ > 0 else -11.4, 11.4 if s_ > 0 else -6.3, base, T0, -.35, 31, n, k=2) for s_ in (-1, 1)]
        for i in range(5): x = -6.3+3.15*i; pier(x-.28, x+.28, base, T0+.5, -.35, .22)
        [pier(a, b, base, H+6.6, -.6, .3) for a, b in ((-12.5, -11.3), (11.3, 12.5))]; bands(-6.3, 6.3, [base+fh*k-.3 for k in range(0, n+1, 4)], .75, -.35, .14, LST)
        if not LOD: bands(-6.3, 6.3, [base+fh*k-.2 for k in range(1, n) if k % 4], .5, -.35, -.18, lin('#7f8b92'), 1, 'plain')
        balconies(-11.3, -6.6, 2.3, base+fh, n-2, fh, -.3); balconies(6.6, 11.3, 2.3, base+fh, n-2, fh, -.3); M.pop()
        # its long sides: stone with one low strip window per floor
        for sd in 'EW':
            w = face(Nb, sd); fq(-w/2, w/2, base, T0, 0, 32, n, k=4, col=LST); g = -1 if sd == 'E' else 1
            for k in range(n): y = base+k*fh+1.15; fq(-3.6, 3.4, y, y+1.05, .03, 28, 1, v0=k+2.42, v1=k+2.75, k=3)
            [pier(a, b, base, H+6.6, -.2, .3) for a, b in ((w/2-1.1, w/2),) if sd == 'E']; [pier(a, b, base, H+6.6, -.2, .3) for a, b in ((-w/2, -w/2+1.1),) if sd == 'W']; not LOD and bands(-w/2, w/2, [base+fh*k-.1 for k in range(0, n+1, 4)], .22, 0, .07, LS2); M.pop()
        # recess and south wing with balconies wrapping its ends
        for sd in 'EW': w = face(Rb, sd); fq(-w/2, w/2, base, T0+fh, 0, 29, n+1, k=1); M.pop()
        for sd in 'EW': w = face(Sb, sd); fq(-w/2, w/2, base, T0+fh, 0, 31, n+1, k=3); balconies(-w/2+.4, w/2-.8, 2.6, base+fh, n-1, fh); pier(-w/2, -w/2+.8 if sd == 'E' else -w/2+.4, base, T0+fh+1, 0, .35); M.pop()
        w = face(Sb, 'S')
        for a, b, t in ((-16.3, -13.2, 'v'), (-13.2, -9.9, 's'), (-9.9, -6.2, 'v'), (-6.2, -2.9, 's'), (2.9, 6.2, 's'), (6.2, 9.9, 'v'), (9.9, 13.2, 's'), (13.2, 16.3, 'v')):
            if t == 's': fq(a, b, base, T0+fh, 0, 32, n+1, k=1, col=LST); [fq(a+.9, b-.9, base+k*fh+1.0, base+k*fh+2.3, .03, 28, 1, v0=k+2.35, v1=k+2.78, k=1) for k in range(n+1) if not LOD]
            else: fq(a, b, base, T0+fh, -.12, 59, n+1, k=1); not LOD and [pier(x, x+.14, base, T0+fh, -.12, .16, LS2) for x in np.linspace(a, b-.14, 5)]
        fq(-2.9, 2.9, base, T0+fh, -3., 29, n+1, k=2); [M.quad('world', (q*2.9, base, -3 if q > 0 else 0), (q*2.9, base, 0 if q > 0 else -3), (q*2.9, T0+fh, 0 if q > 0 else -3), (q*2.9, T0+fh, -3 if q > 0 else 0), LS2, PL) for q in (-1, 1)]; bands(-2.9, 2.9, [base+fh*k for k in range(4, n+1, 4)], .8, -3., .1, LST); M.pop()
        w = face(Sb, 'N'); fq(-w/2, w/2, base, T0+fh, 0, 32, n+1, col=LST); M.pop()
        # roofs, crown frame, plant room behind stone screens
        block((-12.5, -6.7, 12.5, 9.2), base, T0); block(Sb, base, T0+fh); rim(Sb, T0+fh, T0+fh+1.2, col=LST); pent = (-10.2, -2.6, 10.2, 8.8); 
        for sd in 'NEW': w = face(pent, sd); fq(-w/2, w/2, T0, T0+2*fh, 0, 31, 2); M.pop()
        block(pent, T0, T0+2*fh); M.quad('glass', (12.3, T0, -6.5), (-12.3, T0, -6.5), (-12.3, T0+1.1, -6.5), (12.3, T0+1.1, -6.5), RAIL); core = (-4.6, -4.2, 5.4, 4.4)
        for sd in 'NESW': w = face(core, sd); fq(-w/2, w/2, T0, H+4.6, 0, 32, 5, col=lin('#d9cdb8')); M.pop()
        block(core, T0, H+4.6); t = 1.1; yb, yt = H+5.4, H+6.6; zs = 6.3
        for q in ((-12.5, -7., 12.5, -7.+t), (-12.5, zs-t, 12.5, zs), (-12.5, -7.+t, -12.5+t, zs-t), (12.5-t, -7.+t, 12.5, zs-t)): M.box('world', q[0], yb, q[1], q[2], yt, q[3], LST, PL)
        [M.box('world', x, T0, zs-t, x+t, yb, zs, LST, PL, 'xXzZ') for x in (-12.5, 12.5-t)]; machines((-14, 10, 14, 17), T0+fh, 9); [M.box('plain', x, T0+fh, 16.4-1.9, x+6, T0+fh+2.1, 17.3, lin('#c9ccca'), 1, 'xXYzZ') for x in (-14.8, -7., .8, 8.6) if not LOD]
        if not LOD:
            r = random.Random(int(cx)); [grown(M, r.uniform(-11, 11), T0+.1, -5.6+r.uniform(-.4, .4), 'pot_bush', r.uniform(1.3, 1.7)) for _ in range(9)]
GINDI = [(41.9, -162., math.radians(-1.8), [(61.4, -158.7), (60.6, -184.7), (22.7, -183.5), (24.1, -139.5), (57.1, -140.6), (56.6, -158.5)]), (89.6, -163.2, math.radians(-1.8), [(106.8, -142.1), (106.2, -160.1), (111.1, -160.2), (110.3, -186.2), (67.8, -184.9), (68.6, -158.9), (73.2, -159.1), (73.8, -141.1)]), (138.0, -164.6, math.radians(-1.8), [(156.5, -143.7), (155.1, -187.7), (117.2, -186.5), (118.1, -160.5), (122.9, -160.6), (123.4, -142.6)])]
# ------------------------------------------------------------------ three slender towers on the west edge of the park
def canarit(cx, cy, hx, hz, seed):
    global LOD
    r = random.Random(seed); y0 = gz(cx, cy)-.6; X, Z = P(cx, cy); fh = 3.12; n1, n2 = 44, 50; w1, w2 = n1*fh+3, n2*fh+3; GB = 27
    with M.push(X, y0, Z, math.radians(-1.)):
        A, B = (-hx, -hz, hx, -.4), (-hx+.5, -.4, hx-.5, hz)
        # north end: two white slabs with scattered square windows, glass and balconies between them
        w = face(A, 'N'); parts = ((-hx, -hx+8.2), (hx-7.8, hx))
        for a, b in parts:
            k = 2; c = (b-a)/k
            if LOD: fq(a, b, 0, w2, .55, 33, n2, k=2)
            else:
                for i in range(k):
                    y = 0
                    while y < n2: q = min(r.choice((1, 1, 2, 3)), n2-y); t = 32 if r.random() < .34 else r.choice((33, 34)); fq(a+c*i, a+c*i+c, 3+y*fh if y else 0, 3+(y+q)*fh, .55, t, q, k=1, col=WH, v0=y+2); y += q
            pier(a, b, 0, w2+1.2, -.0, .55, WH, f='xX'); M.box('world', a, w2, -.5, b, w2+1.2, .55, WH, PL, 'YzZ')
        fq(-hx+8.2, hx-7.8, 0, w2-4, -2.2, 28, n2, k=2); balconies(-hx+8.2, hx-7.8, 2.0, 3+2*fh, n2-4, fh, -2.2, sides=''); M.pop()
        # east and west fronts
        for sd in 'EW':
            m = 1 if sd == 'E' else -1; w = face((-hx, -hz, hx, hz), sd); e = lambda a, b: (min(a*m, b*m), max(a*m, b*m)); H = 2*hz
            u0, u1, u2, u3, u4, u5 = -hz, -hz+5.2, -2.8, -.4, 8.4, hz-.55
            a, b = e(u1, u2); fq(a, b, 0, w1+3, -.5, GB, n1+1, k=6); a, b = e(u3, u4); fq(a, b, 0, w1+3, 0, GB, n1+1, k=6); a, b = e(u4, u5); fq(a, b, 0, w1-14, -1.6, 31, n1-4, k=2); fq(a, b, w1-14, w2, -.05, GB, n2-n1+5, k=5); a, b = e(u3, u4); fq(a, b, w1+3, w2, -.6, GB, n2-n1-1, k=6)
            a, b = e(u4, u5); balconies(a, b, 1.75, 3+2*fh, n1-7, fh, -1.6, sides='', lip=.55); [M.quad('world', *((x, 0, -1.6), (x, 0, .0), (x, w1-14, .0), (x, w1-14, -1.6))[::q], WH, PL) for x, q in ((a+.02, 1), (b-.02, -1))]
            for k in range(3):                                                                         # slot between two white fins
                pass
            a, b = e(u2, u3); fq(a, b, 0, w1+6, -.9, 29, n1+2, k=1); [pier(x, x+.45, 0, w1+7, -.9, .55, WH) for x in (a, b-.45)]
            not LOD and bands(a+.45, b-.45, [3+fh*k for k in range(1, n1+1)], .35, -.9, -.25, lin('#9fc4e6'), 1, 'plain')
            if not LOD:
                for (a, b), z, top in ((e(u1, u2), -.5, n1), (e(u3, u4), 0, n1)): bands(a, b, [3+fh*k-.08 for k in range(1, top+1)], .16, z, z+.10, lin('#a8b4bb'), 1, 'plain'); [M.box('plain', x-.03, 0, z, x+.03, w1+3, z+.09, lin('#5d6c78'), 1, 'xXZ') for x in np.linspace(a, b, 7)]
                a, b = e(u4, u5); [M.box('plain', x-.04, w1-14, -.05, x+.04, w2, .12, lin('#7c8b97'), 1, 'xXZ') for x in np.linspace(a, b, 6)]; a, b = e(u3, u4); [M.box('plain', x-.04, w1+3, -.6, x+.04, w2, -.45, lin('#7c8b97'), 1, 'xXZ') for x in np.linspace(a, b, 7)]
            a, b = e(u3, u5); t = 1.0; M.box('world', a, w2-.2, -1.2, b, w2+1.2, .75, WH, PL); q = sorted((u3*m, (u3+t)*m)); M.box('world', q[0], w1+3, -1.2, q[1], w2, .75, WH, PL, 'xXyZ'); a, b = e(u1, u2); M.box('world', a, w1+2.6, -.9, b, w1+3.8, .35, WH, PL)
            a, b = e(u0, u1); fq(a, b, 0, w1-6, -1.2, 31, n1-2, k=2); balconies(a-(.0 if m > 0 else 0), b, 2.2, 3+fh, n1-4, fh, -1.2, sides='xX'); M.pop()
        w = face(B, 'S'); fq(-w/2, w/2, 0, w1-2, -.6, 31, n1, k=7); balconies(-w/2-.5, -2.2, 2.4, 3+fh, n1-4, fh, -.6, sides='X'); balconies(2.2, w/2+.5, 2.4, 3+fh, n1-4, fh, -.6, sides='x'); pier(-2.2, 2.2, 0, w1+1.5, -.6, .6, WH); M.pop()
        w = face(A, 'S'); fq(-w/2, w/2, w1-2, w2, 0, GB, n2-n1, k=7); M.pop(); block(A, 0, w2); block(B, 0, w1-2); rim((B[0], B[1]+.4, B[2], B[3]), w1-2, w1-.9, col=WH); machines((-7, -14, 7, -2), w2, 9); machines((-9, 3, 9, 14), w1-2, 6); core = (-5.5, 1., 5.5, 7.5)
        for sd in 'ESW': w = face(core, sd); fq(-w/2, w/2, w1-2, w1+6, 0, 32, 3, col=WH); M.pop()
        block(core, w1-2, w1+6)
CANARIT = [(-46.7, -29.3, 11.7, 16.6, 1), (-47.7, -81.2, 11.5, 16.2, 2), (-46.6, -123.7, 12.2, 15.2, 3)]
# ------------------------------------------------------------------ government tower: glass cylinder between two stone walls
PINK, PINK2, TEAL = lin('#d9c9b6'), lin('#c4b29d'), lin('#9fc3c4')
def arc(r, a0, a1, n): return [(r*math.sin(a), -r*math.cos(a)) for a in np.linspace(a0, a1, n+1)]           # angle 0 = north, clockwise seen from above; x, z
def drum(r, a0, a1, y0, y1, fl, tile, bay=3.2, v0=2, col=(1, 1, 1)):
    """round facade, one bay per facet"""
    n = max(3, round(r*abs(a1-a0)/bay/(3 if LOD else 1))); q = arc(r, a0, a1, n); u = R.randrange(40); k = 3 if LOD else 1
    for i, (a, b) in enumerate(zip(q, q[1:])): M.quad('facade', (b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), col, tile, None, [(u-i*k, v0), (u-i*k+k, v0), (u-i*k+k, v0+fl), (u-i*k, v0+fl)])
    return q
def ringband(r, a0, a1, y, h, col, kind='plain', l=1, n=24, out=0., f='bt'):
    """thin ring round a drum; b = underside, t = top"""
    q = arc(r, a0, a1, n); p = arc(r-out, a0, a1, n) if out else q
    for (a, b), (c, d) in zip(zip(q, q[1:]), zip(p, p[1:])):
        M.quad(kind, (b[0], y, b[1]), (a[0], y, a[1]), (a[0], y+h, a[1]), (b[0], y+h, b[1]), col, l)
        if out and 'b' in f: M.quad(kind, (d[0], y, d[1]), (c[0], y, c[1]), (a[0], y, a[1]), (b[0], y, b[1]), col, l)
        if out and 't' in f: M.quad(kind, (b[0], y+h, b[1]), (a[0], y+h, a[1]), (c[0], y+h, c[1]), (d[0], y+h, d[1]), col, l)
def punched(x0, x1, y0, n, fh, cols, w, h, tile=29, z=.0, col=PINK, sill=1.0, skip=lambda i, k: False):
    """stone wall with small single windows, slightly sunk"""
    fq(x0, x1, y0, y0+n*fh, z, 32, n, col=col); p = (x1-x0)/cols
    for k in range(n):
        if LOD:
            y = y0+k*fh+sill; k % 2 == 0 and fq(x0+p*.2, x1-p*.2, y, y+h, z+.05, tile, 1, v0=k+2.3, v1=k+2.8, k=cols); continue
        for i in range(cols):
            if skip(i, k): continue
            x = x0+p*(i+.5); y = y0+k*fh+sill; fq(x-w/2, x+w/2, y, y+h, z+.03, tile, 1, v0=k+2.3, v1=k+2.8, k=1); M.box('world', x-w/2-.08, y-.12, z, x+w/2+.08, y, z+.12, PINK2, PL, 'YZ')
def gov():
    cx, cy = 300.4, 8.5; y0 = min(gz(x, y) for x, y in ((274, -5), (274, 36), (329, 8), (318, -9)))-.1; X, Z = P(cx, cy); r = random.Random(8); A = lambda x, z: math.atan2(x, -z)
    with M.push(X, y0, Z):
        fh = 3.62; rg, rc, rb = 25.4, 26.5, 28.8; n = 38; H = n*fh; top = 156.; aS, aN = A(17.9, 17.7), A(8.6, -24.); f0 = 26.
        # glass: from the blade at the south-east corner round the east to the north wall, and the west side
        for a0, a1 in ((aN, aS), (A(-25.2, 3.2)-math.tau*0, A(-9.5, -23.6))): a0, a1 = min(a0, a1), max(a0, a1); drum(rg, a0, a1, 0, H, n, 27, col=(.8, .95, .98)); k = max(3, round(rg*(a1-a0)/6.4)); [ringband(rg+.14, a0, a1, fh*j-.12, .24, lin('#8fa3aa'), n=k, out=.16, f='b') for j in range(1, n) if not LOD or j % 4 == 0]; ringband(rg+.05, a0, a1, H-fh*.9, fh*.9, lin('#25343d'), l=4, n=k)
        a0, a1 = A(-25.2, 8.9), math.tau+A(17.9, 17.7)-math.tau                                   # crown: fine mullions, slight overhang, open steel ring on the roof
        a0 = A(-25.2, 8.9); a1 = aS; q = drum(rc, a0, a1, H, top, 5, 30, col=(.75, .9, 1.)); ringband(rc+.12, a0, a1, top-.1, .8, WH, n=40, out=.5); ringband(rc+.05, a0, a1, H-.35, .4, GREYM, n=40, out=1.2)
        if not LOD:
            for i in range(0, 41): a = a0+(a1-a0)*i/40; s_, c = math.sin(a), -math.cos(a); M.tube('plain', (s_*(rc-.4), top+.2, c*(rc-.4)), (s_*(rc-3.2), top+.2, c*(rc-3.2)), .07, lin('#c9bfa8'), 1, 4); (i < 40) and (M.tube('plain', (s_*(rc-.4), top+.2, c*(rc-.4)), (math.sin(a+.1)*(rc-3.2), top+.2, -math.cos(a+.1)*(rc-3.2)), .05, lin('#c9bfa8'), 1, 3))
            ringband(rc-3.2, a0, a1, top-.1, .4, lin('#c9bfa8'), n=30, out=.3)
        M.flat('world', Polygon(q+[(17.9, 13.6), (-26.2, 13.6)]).buffer(0), top-1.6, lin('#cfc4ae'), CO); M.lathe('world', -1.4, top-1.6, -7.2, [(15.5, 0), (15.5, 3.4), (15.2, 3.5)], 40 if not LOD else 14, lin('#e6d5b0'), CO)
        if not LOD:
            for k in range(8): x = -20+k*4.6; M.box('plain', x, top-1.6, 9.2, x+3.6, top+1.1, 12.4, lin('#c6cacb'), 1, 'xXYzZ'); M.lathe('plain', x+1.8, top+1.1, 10.8, [(1.2, 0), (1.2, .2), (1.05, .22)], 10, DGREY, 1)
        # south wall with twelve columns of windows, tall slots at the head, shop front height glazing at the foot
        with M.push(0, 0, 13.6):
            m = 36; h0 = 17.; q = (H+8-h0)/m; punched(-26.2, 12.4, h0, m, q, 12, 1.55, 1.75, skip=lambda i, k: k > 33); fq(-26.2, 12.4, h0+m*q, top-1.2, 0, 32, 2, col=PINK)
            for i in range(12): x = -26.2+38.6*(i+.5)/12; M.box('world', x-.85, h0+34*q+.5, 0, x-.75, h0+36*q+1.6, .18, PINK2, PL, 'xXZ') if not LOD else None; fq(x-.75, x+.75, h0+34*q+.6, h0+36*q+1.5, .04, 29, 2, k=1)
            fq(-26.2, 12.4, -1, h0, -.4, 41, 4, k=12); [pier(-26.2+38.6*i/9-.7, -26.2+38.6*i/9+.7, -1, h0+.4, -.4, .1, PINK) for i in range(10)]; not LOD and bands(-26.2, 12.4, [3.9, 8.2, 12.5], .5, -.4, -.1, lin('#e9e6dc'), 1, 'plain'); M.solid(-26.2, -1, -4, 12.4, top-1.2, 0)
            M.quad('plain', (12.4, -1, -2.2), (17.9, -1, -2.2), (17.9, top-1.2, -2.2), (12.4, top-1.2, -2.2), lin('#1f2a30'), 4); M.quad('world', (12.4, -1, 0), (12.4, -1, -2.2), (12.4, top-1.2, -2.2), (12.4, top-1.2, 0), PINK, PL)
        with M.push(-26.2, 0, 8.4, -pi/2): punched(-5.2, 5.2, 0, 41, (top-1.2)/41, 3, 1.55, 1.75); M.solid(-5.2, -1, -4, 5.2, 60, 0)
        # north wall towards Kaplan: a flat slab in front of the drum, broken by a gap with one white column
        for y1, y2 in ((0, 23*fh-9), (23*fh, H-19)):
            m = max(1, round((y2-y1)/fh)); q = (y2-y1)/m
            with M.push(-5.7, y1, -28.3, pi):
                lo = y1 == 0
                if lo: punched(-19.3, 19.3, 4.4*q, m-4.4, q, 12, 1.55, 1.75) if False else None
                g = 5 if lo else 0; punched(-19.3, 19.3, g*q, m-g, q, 12, 1.55, 1.75)
                if lo: fq(-19.3, 19.3, -1, g*q, -.5, 41, 5, k=12); [pier(-19.3+38.6*i/8-.8, -19.3+38.6*i/8+.8, -1, g*q+.3, -.5, .1, PINK) for i in range(9)]
            for sd in (1, -1):
                with M.push(13.6 if sd > 0 else -25., y1, -26.1, pi/2*sd): punched(-2.2, 2.2, 0, m, q, 1, 1.55, 1.75); M.solid(-2.2, -1, -3, 2.2, y2-y1, 0)
            M.quad('world', (-25, y2, -24), (13.6, y2, -24), (13.6, y2, -28.3), (-25, y2, -28.3), PINK2, PL); y1 and M.quad('world', (-25, y1, -28.3), (13.6, y1, -28.3), (13.6, y1, -24), (-25, y1, -24), PINK2, PL)
            with M.push(-5.7, 0, -24., 0): fq(-19.3, 19.3, y1, y2, .0, 32, m, col=PINK2)
            M.solid(-25, y1-1, -28.3, 13.6, y2, -23)
        [M.lathe('plain', x, 23*fh-9, -26.4, [(.9, 0), (.9, 9.1)], 12, WH, 1, cap=False) for x in (11.6, -23)]
        # stone ring at the foot with an arcade
        for a0, a1 in ((A(16.6, -23.5), A(26.9, 10.2)), (A(-28.6, 3.2), A(-24.2, -15.6))):
            k = max(4, round(rb*(a1-a0)/4.4)); q = arc(rb, a0, a1, k); h1 = 11.8
            for i, (a, b) in enumerate(zip(q, q[1:])):
                L = edge(b, a)
                punched(-L/2, L/2, h1+.6, 4, (f0-h1-.6)/4, 1, 1.9, 1.8); M.quad('world', (-L/2, h1, -.6), (L/2, h1, -.6), (L/2, h1, 0), (-L/2, h1, 0), PINK2, PL); fq(-L/2, L/2, -1, h1, -2.6, 41, 3, k=1); pier(-L/2-.05, -L/2+1.1, -1, h1+.6, -1.0, .0, PINK, f='xXZ'); M.quad('world', (-L/2, h1, 0), (L/2, h1, 0), (L/2, h1+.6, 0), (-L/2, h1+.6, 0), PINK, PL); M.quad('world', (-L/2, h1, -2.6), (L/2, h1, -2.6), (L/2, h1, -.6), (-L/2, h1, -.6), PINK2, PL); M.solid(-L/2, -1, -3, L/2, f0, -2.6); M.solid(-L/2-.05, -1, -1, -L/2+1.1, h1, 0); M.pop()
            ringband(rb, a0, a1, f0, 1.1, PINK, 'world', PL, n=k, out=.4); M.flat('world', Polygon(arc(rb-.1, a0, a1, k)+arc(rg, a0, a1, k)[::-1]), f0+.2, lin('#cfc4ae'), CO)
        # glass lift shaft at the south-west corner with a projecting box, low entrance pavilion
        b = (-34.2, 12.1, -26.3, 22.4)
        for sd in 'NESW': w = face(b, sd); fq(-w/2, w/2, 0, 113, 0, 27, 31, col=(.9, 1, 1)); not LOD and bands(-w/2, w/2, [3.65*j for j in range(1, 31)], .14, 0, .10, TEAL, 1, 'plain', 'yZ'); M.pop()
        block(b, -1, 113, col=GREYM, l=CO); c = (-27.5, 13.7, -19.8, 20.)
        for sd in 'NESW': w = face(c, sd); fq(-w/2, w/2, 79, 90.5, 0, 28, 3); M.pop()
        block(c, 79, 90.5, col=TEAL, l=CO, under=True); b = (-26., 17.2, -11., 21.6)
        for sd in 'ESW': w = face(b, sd); fq(-w/2, w/2, 0, 5.2, -.2, 41, 1, v0=.02, v1=.98); [pier(x-.35, x+.35, -.8, 6., -.2, .1, PINK) for x in np.linspace(-w/2+.35, w/2-.35, max(2, round(w/3.6)+1))]; M.box('world', -w/2, 5.2, -.2, w/2, 6.4, .15, PINK, PL, 'yYZ'); M.pop()
        block(b, -.8, 6.2, col=PINK2, l=CO)
# ------------------------------------------------------------------ slim concrete tower with staggered antenna trays (what one sees from the street)
BEIGE, BEIGE2 = lin('#cfc2a4'), lin('#a3937a')
def marganit():
    y0 = min(gz(127, 220), gz(161, 219), gz(167, 258))-.2; X, Z = P(145., 238.5); C = lin('#ddd5c2'); r = random.Random(4)
    with M.push(X, y0, Z, 0):
        # office blocks at the foot
        for b, h, sl in (((-17.4, 4.2, 16.4, 19.), 38., 1), ((-17.2, -20.4, 22.3, -8.), 33., 1), ((-24.6, -8., 20., 4.2), 35.5, 0)):
            m = round(h/3.4)
            for sd in 'NESW':
                w = face(b, sd); fq(-w/2, w/2, 0, h, -.3, 23, m, col=(.95, .93, .9)); k = max(1, round(w/3.2)); [pier(x-.22, x+.22, -.8, h, -.3, .12, BEIGE) for x in np.linspace(-w/2+.22, w/2-.22, k+1)]; not LOD and bands(-w/2, w/2, [3.4*j for j in range(1, m, 1)], .5, -.3, -.12, BEIGE)
                if sl:                                                                                 # heavy sloping concrete head
                    q = [(-w/2-1.1, h+.6, 1.1), (w/2+1.1, h+.6, 1.1), (w/2-.9, h+6.6, -.9), (-w/2+.9, h+6.6, -.9)]; M.poly3('world', q, BEIGE2, CO); M.quad('world', (-w/2-1.1, h-.9, 1.1), (w/2+1.1, h-.9, 1.1), (w/2+1.1, h+.6, 1.1), (-w/2-1.1, h+.6, 1.1), BEIGE, CO); M.quad('world', (-w/2-1.1, h-.9, -.3), (w/2+1.1, h-.9, -.3), (w/2+1.1, h-.9, 1.1), (-w/2-1.1, h-.9, 1.1), BEIGE2, CO)
                else: M.box('world', -w/2, h, -.4, w/2, h+1.2, .12, BEIGE, CO, 'xXYzZ')
                M.pop()
            t = h+6.6 if sl else h; e = .9 if sl else 0; M.quad('world', (b[0]+e, t, b[3]-e), (b[2]-e, t, b[3]-e), (b[2]-e, t, b[1]+e), (b[0]+e, t, b[1]+e), CONC, CO); M.solid(b[0], -1, b[1], b[2], h, b[3])
        with M.push(0, 0, 0, .42):
            def shaft(w0, w1, y1, y2, d0=None, d1=None, c=C):
                d0, d1 = d0 or w0, d1 or w1; a = [(-w0, y1, d0), (w0, y1, d0), (w0, y1, -d0), (-w0, y1, -d0)]; b = [(-w1, y2, d1), (w1, y2, d1), (w1, y2, -d1), (-w1, y2, -d1)]
                for i in range(4): j = (i+1) % 4; M.poly3('world', [a[i], a[j], b[j], b[i]], c, CO)
            shaft(3.5, 3.5, 30, 69); shaft(3.5, 2.7, 69, 81, 3.5, 3.2); shaft(2.7, 2.7, 81, 103, 3.2, 3.2)
            # pointed head: a slanting blade
            w, d, a, b = 2.3, 2.9, 103, 111.5; p = [(-w, a, d), (w, a, d), (w, a, -d), (-w, a, -d)]; q = [(-w, 119.5, d), (w, b, d), (w, b, -d), (-w, 119.5, -d)]; [M.poly3('world', [p[i], p[j], q[j], q[i]], C, CO) for i in range(4) for j in ((i+1) % 4,)]; M.poly3('world', q, sh(C, 1.05), CO); [M.box('plain', -w-.02, 109.2, s*d-(.03 if s < 0 else 0), w+.02, 110.2, s*d+(.03 if s > 0 else 0), lin('#4a5a60'), 4, 'Zz') for s in (-1, 1)]
            # slot with orange panels between dark openings
            for s in (1, -1):
                with M.push(0, 0, 0, 0 if s > 0 else pi):
                    M.quad('plain', (-.75, 56, 3.53), (.05, 56, 3.53), (.05, 80, 3.27), (-.75, 80, 3.27), lin('#3a2f2a'), 0)
                    for k in range(7): y = 57+3.2*k; z = lambda v: 3.57-(max(0, v-69))*.026; M.quad('plain', (-.70, y, z(y)), (0., y, z(y)), (0., y+1.9, z(y+1.9)), (-.70, y+1.9, z(y+1.9)), lin('#a5623e'), 1)
            if not LOD: M.box('world', 1.6, 30, 3.5, 2.2, 47, 3.8, sh(C, .9), CO, 'xXYZ')
            # four trays reaching out to alternate sides, each on an upturned foot
            for k, (y, s) in enumerate(((81.4, 1), (86.6, -1), (92.4, 1), (97.6, -1))):
                x0, x1, z0, z1 = (-4.0, 9.2, -5.4, 4.6) if s > 0 else (-9.2, 4.0, -4.6, 5.4); h = 1.25; top = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]; m_ = 2.8; bot = [(-m_, 3.2), (m_, 3.2), (m_, -3.2), (-m_, -3.2)]
                for i in range(4): j = (i+1) % 4; a, b_, c, d_ = top[i], top[j], bot[j], bot[i]; M.quad('world', (a[0], y, a[1]), (b_[0], y, b_[1]), (b_[0], y+h, b_[1]), (a[0], y+h, a[1]), LWHITE, CO); M.poly3('world', [(d_[0], y-2.0, d_[1]), (c[0], y-2.0, c[1]), (b_[0], y, b_[1]), (a[0], y, a[1])], sh(C, .8), CO)
                M.quad('world', (x0, y+.35, z1), (x1, y+.35, z1), (x1, y+.35, z0), (x0, y+.35, z0), CONC, CO)
                if not LOD:
                    for i in range(4):
                        a, b_ = top[i], top[(i+1) % 4]; L = math.dist(a, b_); nn = max(2, round(L/1.8)); g = lambda t, yy: (a[0]+(b_[0]-a[0])*t, yy, a[1]+(b_[1]-a[1])*t); M.tube('plain', g(0, y+h+.75), g(1, y+h+.75), .03, GREYM, 1, 3)
                        for q in range(nn): t = (q+.5)/nn; M.tube('plain', g(t, y+h), g(t, y+h+(.75 if r.random() < .6 else r.uniform(1.6, 3.4))), .03, GREYM, 1, 3)
                    for _ in range(2): x, z = r.uniform(x0+1, x1-1), (z1 if r.random() < .5 else z0); sg = 1 if z > 0 else -1; q = [(x+.9*math.cos(a), y+h+1.2+.9*math.sin(a), z+sg*.25) for a in np.linspace(0, math.tau, 13)[:-1]]; M.poly3('plain', q if sg > 0 else q[::-1], LWHITE, 1); M.poly3('plain', q[::-1] if sg > 0 else q, lin('#b9bdbd'), 1)
            # red and white mast
            h = 138.; y = 111.; k = 0
            while y < h: y2 = min(h, y+3.4); w = .42 if y < 128 else .2; col = lin('#b8463a') if k % 2 else LWHITE; [M.tube('plain', (sx*w+.4, y, sz*w), (sx*w+.4, y2, sz*w), .07, col, 1, 4) for sx, sz in ((-1, -1), (1, -1), (0, 1))] if not LOD else M.tube('plain', (.4, y, 0), (.4, y2, 0), w, col, 1, 4); [M.tube('plain', (sx*w+.4, y, sz*w), (ex*w+.4, y+1.7, ez*w), .035, col, 1, 3) for (sx, sz), (ex, ez) in (((-1, -1), (1, -1)), ((1, -1), (0, 1)), ((0, 1), (-1, -1)))] if not LOD else None; y = y2; k += 1
            if not LOD: [M.tube('plain', (.4-q, yy, 0), (.4+q, yy, 0), .03, GREYM, 1, 3) for yy, q in ((114, 1.4), (118, 1.2), (122, 1.5), (127, 1.), (132, .8), (136, .6))]
# ------------------------------------------------------------------ white grid block with the round landing disc
def matkal():
    y0 = min(gz(308, 302), gz(316, 233), gz(373, 239), gz(365, 308)); X, Z = P(340.8, 270.55); W = lin('#eceae4'); hx, hz = 28.4, 34.7; fl = 3.95; m = 3*fl; g0 = 4.6
    with M.push(X, y0, Z, math.radians(6.25)):
        rows = 6; H = g0+rows*m; top = H+8.6; hole = 15.5; hr = g0+4*m                                # the block is open from east to west below its upper third
        def grid(x0, x1, n, y1, k, row0=0, tile=28, open_top=True):
            if k: fq(x0, x1, y1, y1+k*m, -.9, tile, 3*k, v0=2+3*row0, k=max(1, round((x1-x0)/3.2)), col=(.9, .95, 1)); not LOD and bands(x0, x1, [y1+fl*j-.35 for j in range(1, 3*k) if j % 3], .5, -.9, -.72, lin('#c9ced0'), 1, 'plain')
            t = .62; ys = [y1+m*j for j in range(k+1)]+([top-.6] if open_top else []); [M.box('world', x0, y-t, -.9, x1, y+t, .0, W, PL, 'yYZz' if y > H-1 else 'yYZ') for y in ys]
            [M.box('world', x-t, y1, -.9, x+t, top if open_top else y1+k*m, .02, W, PL, 'xXZz' if open_top else 'xXZ') for x in np.linspace(x0+t, x1-t, n+1)]
        for sd in 'NS': w = face((-hx, -hz, hx, hz), sd); grid(-w/2, w/2, 5, g0, rows); M.pop()
        for sd in 'EW':
            w = face((-hx, -hz, hx, hz), sd); grid(-w/2, w/2, 9, hr, 2, 4); [grid(a, b, 2 if b-a < 22 else 3, g0, 4, 0, open_top=False) for a, b in ((-w/2, -hole), (hole, w/2))]; M.pop()
        # inside of the opening, its ceiling and the round shaft that carries the disc
        for z, yw in ((-hole, 0.), (hole, pi)):
            with M.push(0, 0, z, yw): fq(-hx+.9, hx-.9, 0, hr, 0, 28, 13, k=17); not LOD and bands(-hx+.9, hx-.9, [g0+fl*j for j in range(0, 12)], .4, 0, .12, lin('#c9ced0'), 1, 'plain')
        M.quad('world', (-hx, hr-.6, -hole), (hx, hr-.6, -hole), (hx, hr-.6, hole), (-hx, hr-.6, hole), lin('#d9d6cc'), PL); M.lathe('world', 0, -1, 0, [(8.6, 0), (8.6, hr+1)], 28 if not LOD else 10, lin('#d6d0c2'), CO, cap=False)
        M.quad('world', (-hx+1, H+.3, hz-1), (hx-1, H+.3, hz-1), (hx-1, H+.3, -hz+1), (-hx+1, H+.3, -hz+1), CONC, CO); M.box('world', -13, H+.3, -15, 13, top-1.5, 15, lin('#d2d4d2'), PL, 'xXYzZ')
        if not LOD:
            for sd in 'NESW':
                w = face((-hx, -hz, hx, hz), sd); k = 5 if sd in 'NS' else 9; [M.box('world', x-.4, top-1.1, -7, x+.4, top-.2, -.9, W, PL, 'xXyYz') for x in np.linspace(-w/2+.62, w/2-.62, k+1)[1:-1]]; M.quad('glass', (-w/2+1, H+.6, -1.2), (w/2-1, H+.6, -1.2), (w/2-1, H+1.8, -1.2), (-w/2+1, H+1.8, -1.2), RAIL); M.pop()
        seg = 48 if not LOD else 16; M.lathe('world', 0, top-1.6, 0, [(6.6, 0), (6.6, 6.4)], seg, W, PL, cap=False); M.lathe('world', 0, top+4.2, 0, [(9.6, 0), (21.6, 6.9), (22., 7.2), (22., 7.9)], seg, lin('#d9d8d2'), PL, cap=False); M.lathe('world', 0, top+4.2, 0, [(6.5, .02), (9.6, 0)], seg, lin('#8f9190'), PL, cap=False); M.lathe('world', 0, top+11.9, 0, [(22., 0), (21.4, .16), (0, .5)], seg, lin('#b9bab4'), CO, cap=False)
        [M.solid(*q) for q in ((-hx, -1, -hz, hx, top, -hole), (-hx, -1, hole, hx, top, hz), (-hx, hr-.6, -hole, hx, top, hole), (-8, -1, -8, 8, hr, 8))]
# ------------------------------------------------------------------ Azrieli Sarona: two wedge-shaped slabs that turn 25 degrees on their way up
AZ = (253.5, -79.5); AZ0, AZ1, TURN = 17.05, 238., math.radians(25.3)                        # centre on the map, height of the podium roof and of the top (absolute), total turn
def az_plan(y):
    """corners of both slabs at absolute height y, clockwise from above (model x, z round the tower centre)"""
    t = y/AZ1; hw = 20.5+.5*t; c, n = math.cos(TURN*t), math.sin(TURN*t); q = lambda x, z: (x*c+z*n, -x*n+z*c); m = lambda a, b: a+(b-a)*t
    A = [(hw, -m(28.5, 34.2)), (hw, m(29., 26.3)), (hw-12.6, m(29., 26.3)), (hw-26.7, -m(28.5, 34.2))]; B = [(-hw, m(25., 34.2)), (-hw, -m(29., 26.3)), (12.6-hw, -m(29., 26.3)), (26.7-hw, m(25., 34.2))]
    return [q(*p) for p in A], [q(*p) for p in B]
def az_sarona():
    X, Z = P(*AZ); fh = 3.877; n = 57; SIL = lin('#c3ccd2'); step = 1 if not LOD else 6; r = random.Random(12)
    with M.push(X, -OZ, Z):
        u = [[R.randrange(40) for _ in range(4)] for _ in range(2)]; ks = [12, 2.75, 12.25, 5.5]
        for k in list(range(0, n, step)):
            k2 = min(n, k+step); y0, y1 = AZ0+k*fh, AZ0+k2*fh; lo, hi = az_plan(y0), az_plan(y1); shut = k >= n-3
            for s_ in range(2):
                for i in range(4):
                    a0, b0, a1, b1 = lo[s_][(i+1) % 4], lo[s_][i], hi[s_][(i+1) % 4], hi[s_][i]; w = ks[i]; uu = u[s_][i]
                    M.quad('facade', (a0[0], y0, a0[1]), (b0[0], y0, b0[1]), (b1[0], y1, b1[1]), (a1[0], y1, a1[1]), (.86, .95, 1.) if shut else (1, 1, 1), 28 if shut else 30, None, [(uu, k+2), (uu+w, k+2), (uu+w, k2+2), (uu, k2+2)])
                    if not LOD and k:                                                                     # thin metal line at every floor
                        L = math.dist(a0, b0); d = ((b0[1]-a0[1])/L*-.13, (b0[0]-a0[0])/L*.13); e = lambda p, y, o: (p[0]+d[0]*o, y, p[1]+d[1]*o); M.quad('plain', e(a0, y0-.11, 1), e(b0, y0-.11, 1), e(b0, y0+.11, 1), e(a0, y0+.11, 1), SIL, 2); M.quad('plain', e(a0, y0-.11, 0), e(b0, y0-.11, 0), e(b0, y0-.11, 1), e(a0, y0-.11, 1), SIL, 1)
        if not LOD:
            for s_ in range(2):
                for i in range(4):
                    pts = [(az_plan(y)[s_][i][0], y, az_plan(y)[s_][i][1]) for y in np.linspace(AZ0, AZ1, 12)]; [M.tube('plain', a, b, .16, SIL, 2, 4) for a, b in zip(pts, pts[1:])]
        # the slot is closed ten metres in, dark
        for k in range(0, n, 3 if not LOD else 12):
            k2 = min(n, k+(3 if not LOD else 12)); y0, y1 = AZ0+k*fh, AZ0+k2*fh-(6 if k2 == n else 0); lo, hi = az_plan(y0), az_plan(y1); g = lambda pl, s_, f: tuple(pl[s_][2][j]+(pl[s_][3][j]-pl[s_][2][j])*f for j in (0, 1))
            for f, flip in ((.16, 0), (.84, 1)):
                a0, b0, a1, b1 = g(lo, 0, f), g(lo, 1, 1-f), g(hi, 0, f), g(hi, 1, 1-f)
                if not flip: a0, b0, a1, b1 = b0, a0, b1, a1
                M.quad('facade', (a0[0], y0, a0[1]), (b0[0], y0, b0[1]), (b1[0], y1, b1[1]), (a1[0], y1, a1[1]), (.8, .85, .9), 29, None, [(3, k+2), (4.5, k+2), (4.5, k2+2), (3, k2+2)])
        # white parapets, sunken roofs with plant
        top = az_plan(AZ1)
        for s_ in range(2):
            p = Polygon(top[s_]); q = p.buffer(-1.25, join_style=2); M.flat('world', p.difference(q), AZ1+.25, WH, PL); d = 5.2
            for a, b in edges(p): L = edge(a, b); M.box('world', -L/2, AZ1-.35, -.02, L/2, AZ1+.25, .16, WH, PL, 'yZ'); M.pop()
            for a, b in edges(q): L = edge(b, a); M.quad('world', (-L/2, AZ1-d, 0), (L/2, AZ1-d, 0), (L/2, AZ1+.25, 0), (-L/2, AZ1+.25, 0), LST, PL); M.pop()
            M.flat('world', q, AZ1-d, lin('#cdbb98'), CO)
            if LOD: continue
            with M.push(0, 0, 0, TURN+(pi if s_ else 0)):
                for z in (-26., 13.) if s_ == 0 else (4.,):                                                 # fan coolers and plant rooms
                    x0, x1 = (3, 17) if z < 0 else (11.2, 18); M.box('plain', x0, AZ1-d, z, x1, AZ1-d+3.6, z+10.5, lin('#aab4b8'), 1, 'xXYzZ')
                    for x in ((x0+3.4, x1-3.4) if x1-x0 > 9 else ((x0+x1)/2,)):
                        for zz in (z+2.8, z+7.8): M.lathe('plain', x, AZ1-d+3.6, zz, [(2.35, 0), (2.35, .35), (2.2, .35), (2.1, .06)], 16, lin('#8b9599'), 1, cap=False); M.lathe('plain', x, AZ1-d+3.62, zz, [(2.15, 0), (0, .02)], 12, lin('#23282b'), 0); [M.box('plain', x-(2.0 if h_ else .16), AZ1-d+3.7, zz-(.16 if h_ else 2.0), x+(2.0 if h_ else .16), AZ1-d+3.76, zz+(.16 if h_ else 2.0), lin('#cfd5d6'), 1, 'xXYzZ') for h_ in (0, 1)]
                M.box('world', 5, AZ1-d, -12, 13, AZ1-d+4.2, -3, lin('#c9c3b4'), CO, 'xXYzZ'); M.box('world', 9, AZ1-d, 0, 17, AZ1-d+3.2, 9, lin('#b9bcba'), CO, 'xXYzZ'); [M.tube('plain', (4+k, AZ1-d+.8, -14+k*2), (15, AZ1-d+.8, -14+k*2), .18, lin('#7f9a86'), 1, 5) for k in range(4)]
        # curved glass skirt on the podium roof: north, east and south
        A, B = az_plan(AZ0+6.4); lo_ = az_plan(AZ0); hh, dd = 6.4, 3.4; prof = [(math.sin(a)*1., math.cos(a)) for a in np.linspace(0, pi/2, 5 if not LOD else 3)]                        # (out, up) from the wall to the roof
        for a, b in ((A[1], A[0]), (A[0], A[3]), (B[2], B[1]), (B[0], B[3])):
            if (a, b) == (A[1], A[0]): a = (a[0]+(b[0]-a[0])*.2, a[1]+(b[1]-a[1])*.2)
            L = edge(a, b); k = max(2, round(L/3.2)); uu = R.randrange(20); o = lambda q: (AZ0+.03+hh*(1-q[0]), dd*(1-q[1])+.02)
            for q0, q1 in zip(prof, prof[1:]):
                (ya, za), (yb, zb) = o(q0), o(q1); M.quad('facade', (-L/2, yb, zb), (L/2, yb, zb), (L/2, ya, za), (-L/2, ya, za), (.85, 1., 1.), 27, None, [(uu, 2.3), (uu+k, 2.3), (uu+k, 2.95), (uu, 2.95)])
                if not LOD: [M.tube('plain', (x, ya, za+.05), (x, yb, zb+.05), .06, WH, 1, 3) for x in np.linspace(-L/2, L/2, k+1)]
            for x, fl in ((-L/2, 1), (L/2, 0)): q = [(x, AZ0+.03, .0)]+[(x, *o(p)) for p in prof[::-1]]; M.poly3('plain', q if fl else q[::-1], lin('#3a4a54'), 4)
            M.pop()
        # south-east corner comes down to the plaza: lobby front (its room is in sarona_market.pack.json)
        c0 = az_plan(AZ0)[0]; S0, S1, E1 = c0[2], c0[1], c0[0]; y0 = gz(268, -108)+OZ-.35; gl = 7.9                               # south-west, south-east corner of the slab
        L = edge(S0, S1); w = L/2; fq(-w, w, gl+.9, AZ0, 0, 30, 2, k=round(L/4.8)); M.box('world', -w-.1, gl, -.5, w+.1, gl+.9, .5, WH, PL, 'xXyYZ'); [M.box('plain', x-.2, y0-.6, -.22, x+.2, gl, .10, SIL, 1, 'xXzZ') for x in (-w+.2, w-.2)]
        not LOD and M.solid(-w, y0-.6, -.25, -w+.4, gl, .1); not LOD and M.solid(w-.4, y0-.6, -.25, w, gl, .1); M.pop()
        e = (S1[0]-.1, 20.6); L = edge(S1, e); fq(-L/2, L/2, gl+.9, AZ0, 0, 30, 2, k=2); M.box('world', -L/2, gl, -.5, L/2, gl+.9, .5, WH, PL, 'yYZ'); M.pop()
        e = (S0[0]-.1, 20.6); L = edge(e, S0); fq(-L/2, L/2, gl+.9, AZ0, 0, 30, 2, k=2); M.pop()
# ------------------------------------------------------------------ ToHa 2 (Yigal Alon / Totzeret HaAretz): foot and top of its ten edges, clockwise from the west; map metres, read from the lean of the 2026 aerial photo
TOHA = [((829, 31), (855, 33)), ((868, 60), (876, 59)), ((890, 64), (892, 61.5)), ((910, 62), (908, 60)), ((923, 57), (921, 52)), ((918, 45), (922.5, 29)), ((909, 37), (918, 26)), ((890, 22), (896, 10)), ((872.5, 9), (877, 8)), ((837, 21.5), (855.4, 32.4))]
def toha2():
    """298 m, 77 floors, a leaning body: wide foot in the west, the top stands out over the foot in the south-east. Bright metal bands on every floor"""
    X, Z = P(888, 35); Y0 = -5.75; Y1 = Y0+298; gl = 11.; fh = 3.85; n = round((Y1-2.4-Y0-gl)/fh); fh = (Y1-2.4-Y0-gl)/n; SIL = lin('#cfd2d1'); step = 1 if not LOD else 6; r = random.Random(77)
    plan = lambda y: [(a[0]+(b[0]-a[0])*(y-Y0)/298-888, 35-a[1]-(b[1]-a[1])*(y-Y0)/298) for a, b in TOHA]; E = range(len(TOHA)); D = lambda q, i: math.dist(q[i], q[(i+1) % len(q)])
    with M.push(X, -OZ, Z):
        m0, m1 = plan(Y0), plan(Y1); ks = [max(.5, round((D(m0, i)+D(m1, i))/2/3.1*2)/2) for i in E]; u = [r.randrange(40) for _ in E]
        def ring(ya, yb, col, tile, va, vb):
            lo, hi = plan(ya), plan(yb)
            for i in E: a0, b0, a1, b1 = lo[(i+1) % len(lo)], lo[i], hi[(i+1) % len(lo)], hi[i]; M.quad('facade', (a0[0], ya, a0[1]), (b0[0], ya, b0[1]), (b1[0], yb, b1[1]), (a1[0], yb, a1[1]), col, tile, None, [(u[i], va), (u[i]+ks[i], va), (u[i]+ks[i], vb), (u[i], vb)])
        def band(y, h, out, col, l=2, top=True):
            q = plan(y)
            for i in E:
                a, b = q[(i+1) % len(q)], q[i]; L = math.dist(a, b)
                if L < .8: continue
                d = (b[1]-a[1])/L*-out, (b[0]-a[0])/L*out; e = lambda p, yy, o: (p[0]+d[0]*o, yy, p[1]+d[1]*o); M.quad('plain', e(a, y-h/2, 1), e(b, y-h/2, 1), e(b, y+h/2, 1), e(a, y+h/2, 1), col, l); M.quad('plain', e(a, y-h/2, 0), e(b, y-h/2, 0), e(b, y-h/2, 1), e(a, y-h/2, 1), col, 1); top and M.quad('plain', e(a, y+h/2, 1), e(b, y+h/2, 1), e(b, y+h/2, 0), e(a, y+h/2, 0), col, 1)
        ring(Y0-1., Y0+gl, (1, 1, 1), 30, 2, 5)
        for k in range(0, n, step): k2 = min(n, k+step); ring(Y0+gl+k*fh, Y0+gl+k2*fh, (.86, .92, .96) if k >= n-4 else (1, 1, 1), 28 if k >= n-4 else 30, k+2, k2+2)
        ring(Y1-2.4, Y1, (.8, .86, .9), 28, 3, 3.6)
        if not LOD:
            band(Y0+gl, 1.1, .45, SIL); [band(Y0+gl+k*fh, .56, .26, SIL) for k in range(1, n+1)]; band(Y1, .5, .3, SIL)
            for i in E: a, b = m0[i], m1[i]; M.tube('plain', (a[0], Y0-1, a[1]), (b[0], Y1, b[1]), .2, SIL, 2, 5)
            for i in E:                                                                    # posts and doors of the lobby
                a, b = m0[(i+1) % len(m0)], m0[i]; L = math.dist(a, b); c = max(1, round(L/6.2)); [M.box('plain', a[0]+(b[0]-a[0])*j/c-.16, Y0-1, a[1]+(b[1]-a[1])*j/c-.16, a[0]+(b[0]-a[0])*j/c+.16, Y0+gl-.4, a[1]+(b[1]-a[1])*j/c+.16, SIL, 1, 'xXzZ') for j in range(1, c)]
        else: [band(Y0+gl+k*fh, 1.5, .1, SIL, 2, False) for k in range(0, n+1, 6)]
        p = Polygon(m1); q = p.buffer(-1.1, join_style=2); d = 4.4; M.flat('world', p.difference(q), Y1+.05, WH, PL); M.flat('world', q, Y1-d, lin('#b9b4a8'), CO)
        for a, b in edges(q): L = edge(b, a); M.quad('world', (-L/2, Y1-d, 0), (L/2, Y1-d, 0), (L/2, Y1+.05, 0), (-L/2, Y1+.05, 0), LST, PL); M.pop()
        if LOD: return
        for x, y in ((876, 21), (889, 18)): x, z = x-888, 35-y; M.lathe('plain', x, Y1-d, z, [(4.9, 0), (4.9, 3.2), (4.6, 3.2), (4.5, 1.)], 28, lin('#4e6470'), 1, cap=False); M.lathe('plain', x, Y1-d+1., z, [(4.5, 0), (0, .02)], 20, lin('#23282b'), 0); [M.box('plain', x+(.0 if j else -4.5), Y1-d+1.5, z+(-4.5 if j else 0)-.0, x+(.35 if j else 4.5), Y1-d+1.7, z+(4.5 if j else .35), lin('#e2e4e2'), 1) for j in (0, 1)]
        for x0, y0, x1, y1, h in ((868, 34, 880, 48, 3.6), (884, 30, 896, 46, 3.), (899, 34, 912, 50, 3.8), (880, 50, 902, 56, 2.6), (902, 22, 912, 30, 2.8)): M.box('world', x0-888, Y1-d, 35-y1, x1-888, Y1-d+h, 35-y0, r.choice([lin('#c9c3b4'), lin('#b9bcba'), lin('#aab4b8')]), CO, 'xXYzZ')
        def solid(y0, y1, w):
            g = Polygon(plan((y0+y1)/2)); x0, _, x1, _ = g.bounds; c = math.ceil((x1-x0)/w)
            for j in range(c):
                s_ = g.intersection(shapely.box(x0+(x1-x0)*j/c, -99, x0+(x1-x0)*(j+1)/c, 99)).bounds; M.solid(s_[0], y0, s_[1], s_[2], y1, s_[3])
        solid(Y0-1, Y0+6, 2.4); solid(Y0+6, Y0+31, 7.); [solid(Y0+31+j*44.5, Y0+31+(j+1)*44.5, 9.) for j in range(6)]
# ------------------------------------------------------------------ build
def everything():
    M.group('south' if not LOD else 'south_far'); [gindi(*q) for q in GINDI]
    M.group('west' if not LOD else 'west_far'); [canarit(*q) for q in CANARIT]
    M.group('east' if not LOD else 'east_far'); gov()
    M.group('north' if not LOD else 'north_far'); marganit(); matkal()
    M.group('sarona_tower' if not LOD else 'sarona_tower_far'); az_sarona()
    M.group('toha2' if not LOD else 'toha2_far'); toha2()
if __name__ == '__main__':
    for LOD in (0, 1):
        R.seed(3); everything()
    for (g, k) in list(M.parts): M.opt.setdefault(g, {}); M.opt[g].update(dict(near=FAR) if g.endswith('_far') else dict(far=FAR))
    M.replaces = ['az_sarona', 65447, 64710, 64709, 64264, 44258, 68762, 68764, 'gov_tower', 63992, 'marganit', 'matkal', 9650]
    c = {}
    for (g, k), q in M.parts.items(): c[g] = c.get(g, 0)+len(q.I)//3
    print(c); M.write(); index_add('kaplan_towers'); print('%.1f s' % (time.time()-_t0))
