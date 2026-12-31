"""Indoor food market in the shopping podium on the east side of the Sarona garden: hall with 34 stalls, wide open entrances, guard, podium facades.
  python3 tools/landmarks/sarona_market.py     -> game/assets/landmarks/sarona_market.pack.json"""
import time; _t0 = time.time()
from furn_sarona import *
from real_shops import stand as real_stand
OX, OY, OZ = 258., -62., .05
M = Model('sarona_market', (OX, OY, OZ), ['sarona_mall', 43128]); R = random.Random(5); pi = math.pi
P = lambda x, y: (x-OX, OY-y)
FP = Polygon([P(*q) for q in ((264.2, -25.4), (264.2, -31.4), (303.0, -32.7), (297.8, -46.1), (291.3, -45.5), (288.8, -59.8), (307.5, -60.0), (291.1, -105.8), (278.3, -105.1), (278.4, -99.8), (259.0, -100.3), (258.2, -116.3), (265.6, -115.9), (264.8, -129.5), (214.0, -127.4), (214.7, -115.3), (220.0, -115.4), (221.1, -76.1), (233.6, -76.4), (233.9, -26.6), (241.5, -26.8), (241.3, -25.2))])
HALL = Polygon([P(*q) for q in ((234.4, -27.2), (241.9, -27.2), (241.9, -25.8), (263.7, -25.8), (263.7, -32.2), (287.6, -32.9), (287.6, -76.0), (234.2, -76.0))]); CORE = sbox(*P(250, -61.2), *P(272, -76)); HC = 5.7
N_DOOR, W_DOOR = (248.0, 257.0), (-56.4, -47.8)                                        # x range in the north wall, y range in the west wall
DGREY, WARM, CLAD = lin('#33373a'), lin('#ffe0b4'), lin('#f1eee6'); STEELW = (1.15, 1.17, 1.2)
# ------------------------------------------------------------------ goods
def cone(x, y, z, r, h, c, n=8): M.lathe('plain', x, y, z, [(r, 0), (r*.55, h*.62), (.012, h)], n, c, 0, cap=False)
def heap(x0, x1, z0, z1, y, h, c, balls=5, br=.036, r=R):
    """mound of loose goods in a bin with a few whole pieces on top"""
    nx, nz = 4, 3; pts = []; w, d = x1-x0, z1-z0
    for j in range(nz+1):
        for i in range(nx+1): u, v = i/nx, j/nz; e = (4*u*(1-u))**.4*(4*v*(1-v))**.4; pts.append((x0+w*u, y+h*e*r.uniform(.8, 1.12), z0+d*v))
    idx = [t for j in range(nz) for i in range(nx) for a in (j*(nx+1)+i,) for t in ((a, a+nx+1, a+nx+2), (a, a+nx+2, a+1))]; M.mesh('plain', pts, idx, [sh(c, r.uniform(.72, 1.08)) for _ in pts], 0)
    for _ in range(balls): u, v = r.uniform(.15, .85), r.uniform(.15, .85); e = (4*u*(1-u))**.4*(4*v*(1-v))**.4; M.lathe('plain', x0+w*u, y+h*e-br*.4, z0+d*v, [(br*.95, br*.7), (br*.75, br*1.5), (0, br*1.9)], 5, sh(c, r.uniform(.85, 1.2)), 1, cap=False)
def bins(x0, x1, y0, y1, z0, z1, cols, rows=2, box_=True, balls=5, br=.036):
    """sloping greengrocer bank of wooden bins"""
    n = max(1, round((x1-x0)/.62)); k = 0
    for j in range(rows):
        a, b = j/rows, (j+1)/rows; ya, yb = y1+(y0-y1)*a, y1+(y0-y1)*b; za, zb = z0+(z1-z0)*a, z0+(z1-z0)*b
        M.box('world', x0, 0 if j == rows-1 else yb-.30, za, x1, yb+.02, zb, (1.1, 1.05, 1.), VN, 'xXzZ')
        for i in range(n):
            u, v = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n; heap(u+.03, v-.03, za+.03, zb-.03, yb-.04, .16, cols[k % len(cols)], balls, br); k += 1
            if i: M.box('world', u-.015, yb-.1, za, u+.015, yb+.05, zb, WOOD, VN, 'xXYZ')
        M.box('world', x0, yb-.06, zb-.02, x1, yb+.07, zb+.02, WOOD, VN)
def tray(x0, x1, z0, z1, y, c=None): M.box('plain', x0, y, z0, x1, y+.02, z1, c or STEEL, 2 if c is None else 0, 'xXYZz')
def rounds(x0, x1, z0, z1, y, r, h, cols, k=1.12):
    if r < .04: r, h, k = r*1.45, h*1.3, max(1.12, k*.95)
    """trays full of small round things: rolls, falafel, pralines, sushi"""
    nx, nz = max(1, int((x1-x0)/(2*r*k))), max(1, int((z1-z0)/(2*r*k)))
    for i in range(nx):
        for j in range(nz): c = cols[(i//2+j) % len(cols)]; M.lathe('plain', x0+(i+.5)*(x1-x0)/nx, y, z0+(j+.5)*(z1-z0)/nz, [(r, 0), (r*.62, h)], 5, sh(c, R.uniform(.88, 1.1)), 0)
def loaf(x, y, z, L, w, c, yaw=0., n=4):
    with M.push(x, y, z, yaw):
        prof = ((-1, .3), (-.55, .95), (.55, .95), (1, .3)); pts = []; idx = []
        for t, s in prof: pts += [(t*L/2, w*.42*s*(1+math.cos(a)), w*.5*s*math.sin(a)) for a in (pi*k*2/n-pi/2 for k in range(n))]
        for i in range(len(prof)-1):
            for k in range(n): a, b = i*n+k, i*n+(k+1) % n; idx += [(a, b, b+n), (a, b+n, a+n)]
        M.mesh('plain', pts, idx, c, 0)
def fish(x, y, z, L, c, yaw=0.):
    with M.push(x, y, z, yaw):
        prof = ((-.5, .02), (-.36, .13), (-.1, .17), (.18, .11), (.34, .04)); pts = []; idx = []; n = 6
        for t, s in prof: pts += [(t*L, .02+L*s*.45*(1+math.cos(a)), L*s*.62*math.sin(a)) for a in (2*pi*k/n for k in range(n))]
        for i in range(len(prof)-1):
            for k in range(n): a, b = i*n+k, i*n+(k+1) % n; idx += [(a, b, b+n), (a, b+n, a+n)]
        M.mesh('plain', pts, idx, [sh(c, 1.2 if i % 6 in (2, 3, 4) else .8) for i in range(len(pts))], 4); M.poly3('plain', [(.32*L, .03, 0), (.52*L, .035, -.10*L), (.46*L, .035, 0), (.52*L, .035, .10*L)], c, 4, (0, 1, 0))
def wheel(x, y, z, r, h, c, cut=False): M.lathe('plain', x, y, z, [(r, 0), (r*1.02, h*.5), (r, h)], 12, c, 1, a0=.5 if cut else 0., a1=5.6 if cut else math.tau, cap=not cut); cut and (M.poly3('plain', [(x, y+h, z)]+[(x+r*math.sin(a), y+h, z+r*math.cos(a)) for a in np.linspace(.5, 5.6, 11)], c, 1), [M.quad('plain', *q, lin('#f3e2ae'), 0) for q in ([(x, y, z), (x+r*math.sin(.5), y, z+r*math.cos(.5)), (x+r*math.sin(.5), y+h, z+r*math.cos(.5)), (x, y+h, z)], [(x+r*math.sin(5.6), y, z+r*math.cos(5.6)), (x, y, z), (x, y+h, z), (x+r*math.sin(5.6), y+h, z+r*math.cos(5.6))])])
def hang(x0, x1, y, z, n, kind, cols):
    """things on hooks under a rail"""
    M.tube('plain', (x0, y, z), (x1, y, z), .014, STEEL, 2, 5)
    for i in range(n):
        x = x0+(x1-x0)*(i+.5)/n; c = cols[i % len(cols)]
        if kind == 'sausage': L = R.uniform(.35, .6); [M.lathe('plain', x+dx, y-L-.05, z, [(0, 0), (.022, .03), (.024, L*.5), (.02, L-.03), (.004, L)], 5, sh(c, R.uniform(.85, 1.1)), 1, cap=False) for dx in (-.03, .03)]
        elif kind == 'ham': M.lathe('plain', x, y-.72, z, [(0, 0), (.10, .08), (.125, .22), (.08, .48), (.03, .62), (.02, .70)], 8, c, 1, cap=False)
        elif kind == 'pan': r = R.uniform(.10, .17); M.lathe('plain', x, y-.08-r*2, z, [(0, 0), (.004, 0)], 3, c, 1) if False else None; ring = [(x+r*math.sin(a), y-.10-r+r*math.cos(a), z+.02) for a in np.linspace(0, -2*pi, 11)[:-1]]; M.poly3('plain', ring, c, 2); M.tube('plain', (x, y-.10, z+.01), (x, y, z), .010, BLACK, 1, 4)
        elif kind == 'garlic': [M.lathe('plain', x+.03*math.sin(k*2), y-.10-k*.085, z+.03*math.cos(k*2), [(0, 0), (.035, .025), (.02, .06), (.004, .09)], 5, c, 0, cap=False) for k in range(4)]
def tubs(x0, x1, z0, z1, y, cols, rows=2):
    """round steel or clay tubs with olives, salads, ice cream"""
    n = max(1, int((x1-x0)/.36))
    for j in range(rows):
        for i in range(n): x, z = x0+(x1-x0)*(i+.5)/n, z0+(z1-z0)*(j+.5)/rows; r = min((x1-x0)/n, (z1-z0)/rows)*.45; M.lathe('plain', x, y, z, [(r*.86, 0), (r, .10), (r*.92, .10)], 8, lin('#d9dad6'), 2, cap=False); M.lathe('plain', x, y+.075, z, [(r*.93, 0), (0, .05)], 8, sh(cols[(i+j*n) % len(cols)], R.uniform(.85, 1.1)), 1)
def hood(x0, x1, z0, z1, y=2.15):
    q = [(x0, y, z1), (x1, y, z1), (x1-.2, y+.42, (z0+z1)/2), (x0+.2, y+.42, (z0+z1)/2)]; M.poly3('world', q, STEELW, 26); M.box('world', x0, y-.07, z0, x1, y, z1, STEELW, 26); M.poly3('world', [(x1, y, z1), (x1, y, z0), (x1-.2, y+.42, z0), (x1-.2, y+.42, (z0+z1)/2)], STEELW, 26); M.poly3('world', [(x0, y, z0), (x0, y, z1), (x0+.2, y+.42, (z0+z1)/2), (x0+.2, y+.42, z0)], STEELW, 26); M.box('world', x0+.2, y+.42, z0, x1-.2, 3.2, (z0+z1)/2, STEELW, 26, 'xXZ')
def cookline(x0, x1, z0=.05, d=.72, kind='grill'):
    """steel back line with hood"""
    M.box('world', x0, 0, z0, x1, .90, z0+d, STEELW, 26, 'xXYZ'); M.solid(x0, 0, 0, x1, .95, z0+d); n = max(1, int((x1-x0)/.8)); hood(x0, x1, z0, z0+d+.05)
    for i in range(n):
        x = x0+(i+.5)*(x1-x0)/n; M.box('plain', x-.36, .30, z0+d, x+.36, .78, z0+d+.015, DGREY, 1, 'xXyYZ'); M.tube('plain', (x-.26, .70, z0+d+.04), (x+.26, .70, z0+d+.04), .012, STEEL, 2, 5)
        k = kind if kind != 'mix' else ('grill', 'pots', 'fry')[i % 3]
        if k == 'grill': M.box('plain', x-.34, .90, z0+.10, x+.34, .95, z0+d-.08, BLACK, 1, 'xXYZ'); [M.lathe('plain', x-.22+.22*a, .95, z0+.24+.24*b, [(.075, 0), (.075, .025), (.05, .035)], 8, lin('#6b4030'), 1) for a in range(3) for b in range(2)]
        elif k == 'pots': [M.lathe('plain', x+dx, .90, z0+d*.5, [(.15, 0), (.155, .24), (.16, .245), (.13, .26), (.02, .29)], 10, c, 2) for dx, c in ((-.18, STEEL), (.18, COPPER))]
        elif k == 'fry': M.box('plain', x-.30, .90, z0+.12, x+.30, 1.02, z0+d-.10, STEEL, 2, 'xXZz'); M.quad('plain', (x-.28, .97, z0+d-.12), (x+.28, .97, z0+d-.12), (x+.28, .97, z0+.14), (x-.28, .97, z0+.14), lin('#c89a3a'), 4); rounds(x-.24, x+.24, z0+.20, z0+d-.18, .965, .045, .06, [lin('#a8682a')], 1.5)
        elif k == 'wok': M.lathe('plain', x, .92, z0+d*.5, [(.07, 0), (.20, .08), (.27, .16), (.255, .155)], 12, BLACK, 1, cap=False); M.lathe('plain', x, .98, z0+d*.5, [(.19, 0), (.10, .05), (0, .06)], 8, lin('#8a9a4a'), 0); M.tube('plain', (x, 1.06, z0+d*.5+.25), (x, 1.12, z0+d*.5+.55), .016, WOOD2, 0, 5)
        elif k == 'spit': M.tube('plain', (x, .92, z0+.3), (x, 1.85, z0+.3), .02, STEEL, 2, 6); M.lathe('plain', x, 1.0, z0+.3, [(.05, 0), (.13, .05), (.17, .25), (.19, .52), (.14, .62), (.03, .66)], 12, lin('#8a5230'), 1); M.box('plain', x-.28, .92, z0+.0, x+.28, 1.75, z0+.05, lin('#c9552a'), 1, 'xXYZ')
        else: M.lathe('plain', x, .90, z0+d*.5, [(.16, 0), (.17, .22), (.02, .24)], 10, STEEL, 2)
def menu(x, y, w, h, z=.10):
    """dark board with chalk lines (no lettering)"""
    M.box('world', x-w/2-.05, y-.05, z-.04, x+w/2+.05, y+h+.05, z, WOOD2, VN, 'xXyYZ'); M.quad('plain', (x-w/2, y, z+.012), (x+w/2, y, z+.012), (x+w/2, y+h, z+.012), (x-w/2, y+h, z+.012), lin('#23282a'), 0); n = max(2, int(h/.13))
    for i in range(n): L = w*R.uniform(.45, .8); q = y+h-.10-i*(h-.14)/n; M.quad('plain', (x-w/2+.08, q-.018, z+.02), (x-w/2+.08+L, q-.018, z+.02), (x-w/2+.08+L, q+.012, z+.02), (x-w/2+.08, q+.012, z+.02), lin('#d8d6cc') if i else lin('#e6b85a'), 0)
def case(x0, x1, z0, z1, y=.92, h=.40, front='steel', col=STEELW, doors=True):
    """long refrigerated glass case standing on the floor"""
    L = {'steel': 26, 'wood': VN, 'tile': 29, 'painted': 24, 'brick': BR, 'stone': LS, 'dark': None}[front]; K = 'plain' if L is None else 'world'; M.box(K, x0, .10, z0+.04, x1, y-.04, z1-.03, col if L is not None else DGREY, L or 0, 'xXzZ'); M.box('plain', x0+.05, 0, z0+.08, x1-.05, .10, z1-.10, BLACK, 0, 'xXZ'); M.box('plain', x0, y-.04, z0, x1, y, z1, STEEL, 2); g = lin('#e4f1f2')
    M.quad('glass', (x0+.02, y, z1-.02), (x1-.02, y, z1-.02), (x1-.02, y+h, z1-.14), (x0+.02, y+h, z1-.14), g); M.box('plain', x0, y+h, z0+.18, x1, y+h+.03, z1-.12, lin('#dfe6e6'), 4); [M.quad('glass', (X, y, z0+.2), (X, y, z1-.02), (X, y+h, z1-.14), (X, y+h, z0+.2), g) for X in (x0+.02, x1-.02)]; M.box('glow', x0+.05, y+h-.03, z1-.20, x1-.05, y+h-.008, z1-.17, lin('#fff0dc'), 0, 'yzZ'); M.solid(x0, 0, z0, x1, y+h, z1)
# ------------------------------------------------------------------ stalls
SHOPS = []
def stall_frame(k, he, en, kind, w, d, back, bcol, side, scol, bg, fg, island=False):
    """partitions, back wall, soffit with lights, sign band; registers the shop"""
    he, en, bg, fg, br = real_stand(k, he, en, bg, fg); H = 3.2; BK = 'plain' if back is None else 'world'; sd = 'plain' if side is None else 'world'
    gquad(BK, (-w/2, 0, .04), (w/2, 0, .04), (w/2, H, .04), (-w/2, H, .04), bcol, back or 0, .60)
    for s in (-1, 1): M.box(sd, s*w/2-.06, 0, 0, s*w/2+.06, H, d-.55, scol, side or 1, 'xXZ'); M.solid(s*w/2-.06, 0, 0, s*w/2+.06, H, d-.55); M.box('plain', s*w/2-.05, 0, d-.12, s*w/2+.05, H, d-.02, DGREY, 1, 'xXzZ'); M.solid(s*w/2-.05, 0, d-.12, s*w/2+.05, H, d-.02)
    M.box('plain', -w/2-.05, H, 0, w/2+.05, H+.05, d, DGREY, 0, 'y'); M.box('plain', -w/2-.05, H, d-.10, w/2+.05, H+.70, d, calm(bg), 1, 'xXyYzZ'); M.box('plain', -w/2-.06, H+.70, d-.12, w/2+.06, H+.74, d+.03, BRASS if k % 3 else DGREY, 2); M.box('plain', -w/2-.06, H-.04, d-.12, w/2+.06, H, d+.03, BRASS if k % 3 else DGREY, 2); M.solid(-w/2, 0, -.05, w/2, H, .06)
    n = max(2, round(w/1.5)); [M.box('glow', -w/2+w*(i+.5)/n-.30, H-.035, d*.42, -w/2+w*(i+.5)/n+.30, H-.012, d*.42+.05, lin('#fff0d8'), 0, 'yxXzZ') for i in range(n)]
    p = M.pt((0, H+.35, d+.012)); a = (M.yaw+pi) % math.tau-pi; M.meta.setdefault('signs', []).append(dict(shop=f'm{k:02d}', x=round(p[0], 3), y=round(p[1], 3), z=round(p[2], 3), yaw=round(a, 4), w=round(min(w-.5, 4.6), 2), h=.50, bg=bg, fg=fg, **br)); register_shop(k, he, en, kind, w, d)
def calm(c, k=.22): v = lin(c); g = sum(v)/3; return tuple(a+(g-a)*k for a in v)
def register_shop(k, he, en, kind, w, d, kz=1.45):
    p = M.pt((0, 0, kz)); a = (M.yaw+pi) % math.tau-pi; q = np.array([M.pt((x, y, z)) for x in (-w/2, w/2) for y in (0, 3.9) for z in (0, d)]); M.meta.setdefault('shops', []).append(dict(id=f'm{k:02d}', he=he, en=en, kind=kind, level=0, keeper=[round(p[0], 2), round(p[1], 2), round(p[2], 2), round(a, 3)], door=[round(v, 2) for v in M.pt((0, 0, d+.7))], box=[round(float(v), 2) for v in (*q.min(0), *q.max(0))])); s = f'm{k:02d}'; M.spot('keeper', 0, 0, kz, 0, shop=s); [M.spot('customer', x, 0, d+.55, pi, shop=s) for x in (-w*.24, w*.24)]; SHOPS.append(s)
def lamps(w, z, y=3.2, drop=.95, kind='dome', col=BLACK, n=None):
    n = n or max(2, round(w/1.7)); [lamp(M, -w/2+w*(i+.5)/n, z, y, drop, kind, col) for i in range(n)]
F = [lin(c) for c in ('#c8372c', '#d98a2b', '#e6c34a', '#7f9c3a', '#4f7a34', '#8a4a6a', '#d9b98a', '#a8442c', '#c9d08a', '#e0a07a')]
def t_cheese(w, d):
    case(-w/2+.25, w/2-1.3, d-1.05, d-.12, front='tile', col=(1, 1, 1)); r = R
    for i in range(int((w-1.6)/.42)): x = -w/2+.52+i*.42; c = r.choice([lin('#e8c76a'), lin('#f0e2b8'), lin('#d9a54a'), lin('#f4eee0')]); wheel(x, .93, d-.62, r.uniform(.12, .18), r.uniform(.07, .13), c, i % 3 == 1); i % 2 and wheel(x+.03, .93, d-.30, .07, .05, lin('#f3ecd9'))
    counter(M, w/2-1.25, w/2-.15, d-.95, d-.15, .95, 'wood'); register(M, w/2-.7, .95, d-.6); shelf(M, -w/2+.2, w/2-.2, .7, 2.9, .06, .36, 4, WOOD, True, lambda x0, x1, y, z, h: [wheel(x, y, z, .15, r.uniform(.09, .15), r.choice([lin('#d9a54a'), lin('#b8763a'), lin('#e8c76a'), lin('#7a4a34')])) for x in np.arange(x0+.2, x1-.1, .37)]); M.solid(-w/2, 0, 0, w/2, 2.9, .4); lamps(w, d-.6, kind='dome', col=lin('#e8e2d2'))
def t_olives(w, d):
    M.box('world', -w/2+.2, 0, d-1.15, w/2-.2, .80, d-.12, (1, 1, 1), 24, 'xXzZ'); M.quad('world', (-w/2+.2, .80, d-.12), (w/2-.2, .80, d-.12), (w/2-.2, .98, d-1.15), (-w/2+.2, .98, d-1.15), STEELW, 26); M.solid(-w/2+.2, 0, d-1.15, w/2-.2, .98, d-.12); tubs(-w/2+.3, w/2-1.2, d-1.05, d-.20, .84, [lin('#5c6b2f'), lin('#3c2a34'), lin('#8a8a3c'), lin('#a8442c'), lin('#c9b24a'), lin('#d9d2b8'), lin('#6e3040')], 2); register(M, w/2-.7, .92, d-.7); shelf(M, -w/2+.2, w/2-.2, .5, 2.9, .06, .34, 4, WOOD2, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, R, ('jar', 'jar', 'jar', 'bottle'))); hang(-w/2+.4, w/2-.4, 2.75, d-.45, 9, 'garlic', [lin('#efe6d6'), lin('#a8332a')]); lamps(w, d-.9, drop=.8, kind='bulb')
def t_spice(w, d):
    for j in range(2):
        for i in range(int((w-.5)/.46)): x, z = -w/2+.5+i*.46, d-.42-j*.52; h = .52+.24*j; c = [lin(q) for q in ('#b8372a', '#d98f2b', '#8a5a2a', '#e0b84a', '#6d7a34', '#5a3a2a', '#c9562f', '#c8b48a')][(i*3+j*5) % 8]; M.lathe('world', x, 0, z, [(.17, 0), (.20, h*.6), (.205, h), (.225, h+.03), (.19, h+.02)], 9, lin('#e8d8b8'), 23, cap=False); cone(x, h-.03, z, .195, .17+.05*((i+j) % 3), c, 9)
    M.solid(-w/2+.25, 0, d-1.2, w/2-.25, .8, d-.2); shelf(M, -w/2+.2, w/2-.2, .4, 2.95, .06, .34, 5, WOOD, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, R, ('jar', 'jar', 'box'))); M.box('world', w/2-1.4, 0, .9, w/2-.2, .95, 1.4, WOOD, VN, 'xXYZz'); hang(-w/2+.4, w/2-.4, 2.8, d-.6, 10, 'garlic', [lin('#a8332a'), lin('#7a8a4a'), lin('#efe6d6')]); lamps(w, d-.8, kind='basket', drop=1.0)
def t_fish(w, d):
    M.box('world', -w/2+.2, 0, d-1.25, w/2-.2, .72, d-.12, (1, 1, 1), 29, 'xXzZ'); a, b = (d-1.25, 1.02), (d-.12, .74); M.quad('plain', (-w/2+.2, b[1], b[0]), (w/2-.2, b[1], b[0]), (w/2-.2, a[1], a[0]), (-w/2+.2, a[1], a[0]), lin('#e6eef0'), 1); M.box('plain', -w/2+.2, .72, d-.14, w/2-.2, .84, d-.10, STEEL, 2); M.solid(-w/2+.2, 0, d-1.25, w/2-.2, 1.0, d-.12)
    for j in range(3):
        for i in range(int((w-.6)/.40)): x = -w/2+.45+i*.40+.1*(j % 2); t = (j+.5)/3; y = b[1]+(a[1]-b[1])*t+.005; z = b[0]+(a[0]-b[0])*t; x < w/2-.4 and fish(x, y, z, [.34, .42, .30][(i//3+j) % 3], [lin('#a8b4b8'), lin('#c98a7a'), lin('#8a9698'), lin('#d9cdb8')][(i//3+j) % 4], 1.35+R.uniform(-.15, .15))
    [M.lathe('plain', x, y, z, [(r_, 0), (r_*.7, r_*.6), (0, r_*.7)], 6, lin('#eef4f5'), 1, cap=False) for x, y, z, r_ in ((R.uniform(-w/2+.4, w/2-.4), .80+.0, d-.3+R.uniform(-.05, .05), R.uniform(.03, .05)) for _ in range(20))]; M.box('world', -w/2+.2, 0, .06, w/2-.2, .92, .65, STEELW, 26, 'xXYZ'); M.solid(-w/2, 0, 0, w/2, .92, .65); M.lathe('plain', .6, .92, .36, [(.14, 0), (.15, .02), (.02, .03), (.02, .22), (.12, .23), (.12, .25)], 9, STEEL, 2); menu(-w/4, 1.5, 1.6, 1.1); menu(w/4, 1.5, 1.2, 1.1); lamps(w, d-.7, kind='dome', col=lin('#6f98a8'))
def t_meat(w, d):
    case(-w/2+.25, w/2-1.2, d-1.1, d-.12, front='tile', col=(.95, .92, .9)); [tray(-w/2+.35+.62*i, -w/2+.90+.62*i, d-.98, d-.30, .93, LWHITE) or rounds(-w/2+.38+.62*i, -w/2+.87+.62*i, d-.94, d-.34, .95, [.075, .05, .09][i % 3], [.05, .045, .035][i % 3], [[lin('#a8443c'), lin('#b85a4c')], [lin('#8f3a34')], [lin('#c98a7a'), lin('#a8443c')]][i % 3]) for i in range(int((w-1.6)/.62))]; hang(-w/2+.4, w/2-.4, 2.7, .7, 8, 'ham', [lin('#8a4a3a'), lin('#a8604a'), lin('#6d3830')]); hang(-w/2+.4, w/2-1.3, 2.75, d-.5, 9, 'sausage', [lin('#8a3a30'), lin('#a8584a'), lin('#c98a6a')])
    counter(M, w/2-1.15, w/2-.15, d-1.0, d-.15, .95, 'wood'); register(M, w/2-.65, .95, d-.6); M.box('world', -w/2+.3, 0, .1, w/2-.3, .88, .75, WOOD, VN, 'xXYZ'); M.solid(-w/2, 0, 0, w/2, .9, .75); M.box('plain', -.5, .885, .3, -.2, .90, .42, STEEL, 2, 'xXYZz'); lamps(w, d-.6, kind='dome', col=lin('#8a3a30'))
def t_bread(w, d):
    r = R; counter(M, -w/2+.2, w/2-.2, d-.95, d-.15, .92, 'wood', WOOD2, (1.15, 1.1, 1.)); register(M, w/2-.7, .92, d-.55); M.solid(-w/2, 0, 0, w/2, 2.6, .55)
    for x in np.arange(-w/2+.5, w/2-1.2, .56): M.box('world', x-.24, .92, d-.88, x+.24, 1.02, d-.25, lin('#e8c890'), 31, 'xXzZ'); [loaf(x-.12+.24*(k % 2), .96+.05*(k//2 % 2), d-.76+.20*(k//2), .30, .17, sh(lin(['#b8783a', '#8a5228', '#d9a860'][int(x*7) % 3]), r.uniform(.9, 1.1)), .3*r.random()) for k in range(6)]
    shelf(M, -w/2+.2, w/2-.2, .35, 2.75, .06, .48, 5, (1.1, 1.05, 1.), True, lambda x0, x1, y, z, h: [loaf(x, y, z+.03, .40, .20, sh(r.choice([lin('#b8783a'), lin('#8a5228'), lin('#c98f4a'), lin('#d9a860')]), r.uniform(.88, 1.1)), pi/2+r.uniform(-.15, .15)) for x in np.arange(x0+.12, x1-.05, .235)])
    M.lathe('world', w/2-1.0, 0, d-1.6, [(.20, 0), (.26, .55), (.24, .55)], 10, lin('#e8c890'), 31, cap=False); [M.tube('plain', (w/2-1.0+.12*math.sin(k), .15, d-1.6+.12*math.cos(k)), (w/2-1.0+.2*math.sin(k), 1.0, d-1.6+.2*math.cos(k)), .032, lin('#c98f4a'), 0, 5, cap=True) for k in range(7)]; lamps(w, d-.55, kind='basket', drop=1.0)
def t_sweets(w, d):
    case(-w/2+.25, w/2-1.2, d-1.1, d-.12, front='painted', col=(1, 1, 1)); n = int((w-1.6)/.5)
    for i in range(n):
        x = -w/2+.5+.5*i; c = lin(['#e6d3a6', '#6a4632', '#c9a06a', '#b8c48a', '#e9c9b8'][i % 5])
        if i % 2: M.lathe('plain', x, .93, d-.62, [(.21, 0), (.21, .14), (.17, .16)], 12, c, 0); [cone(x+.12*math.sin(a), 1.09, d-.62+.12*math.cos(a), .03, .03, lin('#8a5a34'), 5) for a in np.arange(0, 6.2, 1.05)]
        else: tray(x-.21, x+.21, d-1.0, d-.3, .93, LWHITE); rounds(x-.19, x+.19, d-.96, d-.34, .95, .045, .05, [c, sh(c, .7)])
    counter(M, w/2-1.15, w/2-.15, d-1.0, d-.15, .95, 'painted'); register(M, w/2-.65, .95, d-.6); shelf(M, -w/2+.2, w/2-.2, .5, 2.9, .06, .34, 4, LWHITE, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, R, ('box', 'box', 'jar')), l=PL); M.solid(-w/2, 0, 0, w/2, 2.9, .4); lamps(w, d-.6, kind='globe')
def t_juice(w, d):
    bins(-w/2+.2, w/2-1.6, .62, .92, d-.95, d-.12, [F[1], F[0], F[2], F[3], lin('#c9562f'), F[5]], 2, balls=6, br=.048); M.solid(-w/2+.2, 0, d-.95, w/2-1.6, .95, d-.12); counter(M, w/2-1.55, w/2-.15, d-.95, d-.15, 1.0, 'painted'); register(M, w/2-.5, 1.0, d-.55)
    M.box('world', -w/2+.2, 0, .06, w/2-.2, .92, .62, STEELW, 26, 'xXYZ'); M.solid(-w/2, 0, 0, w/2, .92, .62)
    for i, c in enumerate((F[1], F[0], F[3], F[2])): x = -w/2+.7+.62*i; M.box('plain', x-.12, .92, .24, x+.12, 1.12, .48, BLACK, 1, 'xXYZ'); M.lathe('plain', x, 1.12, .36, [(.07, 0), (.10, .26), (.10, .30)], 8, c, 4); M.lathe('plain', x, 1.42, .36, [(.10, 0), (.08, .04)], 8, BLACK, 1)
    menu(-w/5, 1.75, 2.2, 1.0); menu(w/3.2, 1.75, 1.0, 1.0); hang(w/2-1.4, w/2-.3, 2.7, d-.4, 3, 'garlic', [F[2]]); lamps(w, d-.5, kind='dome', col=lin('#d98a2b'))
def t_hot(kind, front, lampc, col=(1, 1, 1), extra=None):
    """hot kitchen with an open counter and stools"""
    def f(w, d):
        cookline(-w/2+.15, w/2-.15, kind=kind); counter(M, -w/2+.15, w/2-.15, d-1.25, d-.75, 1.05, front, MARBLE if front != 'wood' else lin('#4a3226'), col); register(M, w/2-.6, 1.05, d-1.0); n = int((w-1.4)/.62); [stool(M, -w/2+.6+.62*i, d-.35, pi, h=.76, col=lampc) for i in range(n)]
        [M.lathe('plain', -w/2+.6+.62*i, 1.05, d-.95, [(.09, 0), (.13, .03), (.12, .03)], 9, LWHITE, 1) for i in range(n)]; extra and extra(w, d); lamps(w, d-1.0, kind='dome', col=lampc); menu(0, 2.62, min(w-1.4, 3.4), .48, .80)
    return f
def x_hummus(w, d): [M.lathe('plain', -w/2+.55+.5*i, 1.05, d-1.12, [(.12, 0), (.15, .10), (.14, .10)], 10, lin('#b9785c'), 0, cap=False) or M.lathe('plain', -w/2+.55+.5*i, 1.12, d-1.12, [(.14, 0), (.05, .02), (0, .015)], 10, [lin('#e6cf9a'), lin('#d9b36a'), lin('#efe6d6')][i % 3], 1) for i in range(int((w-1.6)/.5))]
def x_falafel(w, d): M.box('plain', -w/2+.4, 1.05, d-1.22, -w/2+1.3, 1.10, d-.85, STEEL, 2, 'xXYZz'); rounds(-w/2+.42, -w/2+1.28, d-1.2, d-.87, 1.10, .035, .06, [lin('#a8682a'), lin('#8f5622')]); tubs(-w/2+1.5, w/2-1.2, d-1.22, d-.85, 1.05, [F[0], F[4], lin('#efe6d6'), lin('#8a4a6a'), F[3]], 1)
def t_pasta(w, d):
    case(-w/2+.25, w/2-1.3, d-1.1, d-.12, front='wood', col=(1.1, 1.05, 1.)); n = int((w-1.7)/.46); [tray(-w/2+.32+.46*i, -w/2+.72+.46*i, d-1.0, d-.3, .93, (.8, .6, .4)) or [cone(-w/2+.42+.46*i+.20*a, .95, d-.88+.24*b, .085, .06, sh(lin('#e6cf8a') if i % 3 else lin('#8a9a5a'), R.uniform(.9, 1.1)), 6) for a in range(2) for b in range(3)] for i in range(n)]
    counter(M, w/2-1.25, w/2-.15, d-1.0, d-.15, .95, 'wood', MARBLE); register(M, w/2-.6, .95, d-.6); cookline(-w/2+.15, 0, kind='pots'); M.box('world', .1, 0, .06, w/2-.15, .92, .72, WOOD, VN, 'xXYZ'); M.solid(.1, 0, 0, w/2, .92, .72); M.box('plain', .4, .92, .15, 1.0, 1.25, .5, STEEL, 2)
    for y in (1.75, 2.35): M.tube('plain', (.3, y, .5), (w/2-.3, y, .5), .012, WOOD2, 0, 5); [M.quad('plain', (x, y-.42, .505), (x+.055, y-.42, .505), (x+.055, y+.01, .505), (x, y+.01, .505), sh(lin('#ecd894'), R.uniform(.85, 1.1)), 0) for x in np.arange(.35, w/2-.4, .085)]
    lamps(w, d-.6, kind='basket', drop=1.0)
def t_ice(w, d):
    case(-w/2+.25, w/2-1.2, d-1.1, d-.12, .95, .32, front='painted', col=(1, 1, 1)); tubs(-w/2+.35, w/2-1.3, d-1.0, d-.28, .96, [lin(c) for c in ('#f3e6cf', '#7a4a34', '#e8a0b0', '#c4d6a0', '#f0d48a', '#e9e2ea', '#b8584a', '#cfa86a')], 2); counter(M, w/2-1.15, w/2-.15, d-1.0, d-.15, .95, 'painted'); register(M, w/2-.65, .95, d-.6); [M.lathe('plain', w/2-1.0+.03*(k % 2), .95+.07*k, d-.35, [(.012, 0), (.035, .12)], 6, lin('#d9a860'), 0) for k in range(6)]; menu(0, 1.4, min(w-1.2, 3.0), 1.3); M.box('world', -w/2+.2, 0, .06, w/2-.2, .9, .55, LWHITE, PL, 'xXYZ'); M.solid(-w/2, 0, 0, w/2, .9, .55); lamps(w, d-.6, kind='globe')
def t_nuts(w, d):
    bins(-w/2+.2, w/2-1.3, .60, .98, d-1.2, d-.12, [lin(c) for c in ('#b98a52', '#8a5a34', '#d9b98a', '#c9a24a', '#6d3a2a', '#8f9a4a', '#c8683a', '#e6d9b8', '#4f2a2a')], 3, balls=4, br=.026); M.solid(-w/2+.2, 0, d-1.2, w/2-1.3, .95, d-.12); counter(M, w/2-1.25, w/2-.15, d-1.0, d-.15, .95, 'wood'); register(M, w/2-.6, .95, d-.6); shelf(M, -w/2+.2, w/2-.2, .5, 2.9, .06, .34, 4, WOOD, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, R, ('jar', 'jar', 'box'))); M.solid(-w/2, 0, 0, w/2, 2.9, .4); lamps(w, d-.6, kind='bulb', drop=.9)
def t_wine(w, d):
    counter(M, -w/2+.2, w/2-.2, d-1.2, d-.70, 1.06, 'brick', lin('#4a3226'), (.9, .85, .82)); [stool(M, -w/2+.7+.7*i, d-.32, pi, h=.76) for i in range(int((w-1.2)/.7))]; register(M, w/2-.6, 1.06, d-.95); [M.lathe('plain', -w/2+.6+.35*i, 1.06, d-.95, [(.034, 0), (.005, .012), (.006, .09), (.042, .14), (.030, .21)], 7, lin('#dfe8ea'), 3) for i in range(6)]; shelf(M, -w/2+.2, w/2-.2, .25, 3.0, .06, .32, 6, WOOD2, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, R, ('bottle',))); M.solid(-w/2, 0, 0, w/2, 3, .4); lamps(w, d-.95, kind='dome', col=COPPER)
def t_tea(w, d):
    counter(M, -w/2+.2, w/2-.2, d-.95, d-.15, .95, 'wood'); register(M, w/2-.6, .95, d-.55); [M.lathe('plain', -w/2+.6+.42*i, .95, d-.5, [(.10, 0), (.11, .10), (.04, .15), (.02, .18)], 9, [LWHITE, lin('#8fa8a8'), TERRA][i % 3], 1) for i in range(int((w-1.6)/.42))]; shelf(M, -w/2+.2, w/2-.2, .4, 2.95, .06, .34, 5, WOOD2, True, lambda x0, x1, y, z, h: [M.lathe('plain', x, y, z, [(.085, 0), (.085, .21)], 4, [lin('#3f5a48'), lin('#b8863a'), lin('#8a3a30'), lin('#2f4456')][int(x*9+y*5) % 4], 2, -1.6, 1.6, cap=False) or M.quad('plain', (x-.05, y+.05, z+.087), (x+.05, y+.05, z+.087), (x+.05, y+.15, z+.087), (x-.05, y+.15, z+.087), LWHITE, 0) for x in np.arange(x0+.1, x1-.05, .22)]); M.solid(-w/2, 0, 0, w/2, 2.95, .4); lamps(w, d-.55, kind='basket')
def t_flowers(w, d):
    r = R; C = [lin(c) for c in ('#d9486a', '#f0c84a', '#e9e4ea', '#8f6ab0', '#e0763a', '#f0a8b8')]
    for j in range(3):
        for i in range(int((w-.5)/.5)):
            x, z = -w/2+.5+i*.5, d-.35-j*.48; y = .0+.22*j; j and M.box('world', x-.25, 0, z-.24, x+.25, y, z+.24, WOOD, VN, 'xXYZ'); M.lathe('plain', x, y, z, [(.10, 0), (.14, .30), (.13, .30)], 8, [ZINC, BLACK, TERRA][(i+j) % 3], 1, cap=False); c = C[(i*2+j) % 6]
            for k in range(7): a, q = k*2.4, .05+.14*((k*5) % 7)/7; X, Z, Y = x+q*math.sin(a), z+q*math.cos(a), y+.52+r.uniform(-.06, .08); M.lathe('plain', X, Y-.01, Z, [(0, 0), (.062, .035), (.0, .065)], 5, sh(c, r.uniform(.85, 1.1)), 0, cap=False)
            blob(M, x, y+.38, z, .16, .12, 21, LWHITE, r, 5, 3)
    M.solid(-w/2+.2, 0, d-1.6, w/2-.2, .8, d-.15); M.box('world', -w/2+.4, 0, .1, w/2-.4, .92, .65, WOOD, VN, 'xXYZ'); M.solid(-w/2, 0, 0, w/2, .95, .65); register(M, w/2-1, .92, .4); [pot(M, x, .38, .92, .7, 'spiky') for x in (-1.4, -.6)]; menu(0, 1.7, 1.6, .9); lamps(w, d-.9, kind='bulb', drop=.8)
def t_greens(w, d):
    C = [lin(c) for c in ('#c8372c', '#4f7a34', '#e08a2b', '#7a9a3a', '#6a3a5a', '#e6c34a', '#a8442c', '#8fae4a', '#d9cdb0', '#3f6a34')]; bins(-w/2+.25, w/2-1.6, .55, 1.15, d-1.75, d-.12, C, 4, balls=5, br=.046); M.solid(-w/2+.25, 0, d-1.75, w/2-1.6, 1.0, d-.12); counter(M, w/2-1.5, w/2-.15, d-1.0, d-.15, .95, 'wood'); register(M, w/2-.7, .95, d-.6); shelf(M, -w/2+.2, w/2-.2, .5, 2.4, .06, .34, 4, WOOD, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, R, ('basket', 'basket', 'jar'))); M.solid(-w/2, 0, 0, w/2, 2.4, .4); hang(-w/2+.4, w/2-.4, 2.85, d-.5, 8, 'garlic', [lin('#efe6d6'), lin('#a8332a'), lin('#e6c34a')]); lamps(w, d-1.0, kind='dome', col=lin('#3f6a4a'))
def t_pizza(w, d):
    M.lathe('world', -w/4, .95, .95, [(.95, 0), (.92, .35), (.75, .68), (.45, .88), (0, .95)], 14, lin('#e6d9c4'), PL); M.box('world', -w/4-1, 0, .05, -w/4+1, .95, 1.75, (.9, .8, .75), BR, 'xXYZ'); q = [(-w/4+.32*math.cos(a), 1.10+.30*math.sin(a) if a else 1.10, 1.895) for a in np.linspace(0, pi, 7)]; M.poly3('plain', q, BLACK, 0); M.poly3('glow', [(x*.9-w/4*.1, 1.10+(y-1.10)*.55, 1.905) for x, y, z in q], lin('#ff9a4a'), 0); M.solid(-w/4-1, 0, 0, -w/4+1, 2, 1.8); counter(M, .2, w/2-.15, .06, .72, .92, 'wood', MARBLE); [M.lathe('plain', .7+.5*i, .92, .4, [(.05, 0), (.06, .05), (0, .07)], 7, lin('#f3e6cf'), 0) for i in range(3)]
    counter(M, -w/2+.15, w/2-.15, d-1.2, d-.70, 1.05, 'brick', lin('#e9e2d2'), (.95, .85, .8)); register(M, w/2-.6, 1.05, d-.95); [(M.lathe('plain', -w/2+.6+.55*i, 1.055, d-.95, [(.19, 0), (.19, .02), (.165, .018)], 12, lin('#c98f4a'), 0), M.lathe('plain', -w/2+.6+.55*i, 1.071, d-.95, [(.165, 0), (.0, .003)], 10, lin(['#c8542f', '#e0b45a'][i % 2]), 0)) for i in range(int((w-1.6)/.55))]; [stool(M, -w/2+.6+.7*i, d-.32, pi, h=.76, col=lin('#8a3a30')) for i in range(int((w-1.2)/.7))]; lamps(w, d-.95, kind='dome', col=lin('#8a3a30')); menu(w/4, 1.7, 1.5, 1.1)
def t_deli(w, d):
    case(-w/2+.25, w/2-1.2, d-1.1, d-.12, front='wood', col=(.8, .78, .76)); [fish(-w/2+.5+.36*i, .94, d-.62, .40, [lin('#c8743a'), lin('#a8602f'), lin('#d99a5a')][i % 3], 1.4) for i in range(int((w-1.7)/.36))]; hang(-w/2+.4, w/2-.4, 2.75, d-.5, 12, 'sausage', [lin('#7a3228'), lin('#a8584a'), lin('#5c2a24')]); hang(-w/2+.4, w/2-.4, 2.6, .7, 7, 'ham', [lin('#8a4a3a'), lin('#7a3f2c')]); counter(M, w/2-1.15, w/2-.15, d-1.0, d-.15, .95, 'wood', None, WOOD2); register(M, w/2-.65, .95, d-.6); M.box('world', -w/2+.3, 0, .1, w/2-.3, .9, .7, STEELW, 26, 'xXYZ'); M.solid(-w/2, 0, 0, w/2, .9, .7); lamps(w, d-.6, kind='bulb', drop=.9)
def t_burekas(w, d):
    case(-w/2+.25, w/2-1.2, d-1.1, d-.12, front='steel', col=STEELW); [tray(-w/2+.32+.56*i, -w/2+.84+.56*i, d-1.02, d-.3, .93, (.35, .33, .3)) or [M.poly3('plain', [(X-.07, .955, Z+.05), (X+.07, .955, Z+.05), (X, 1.0, Z-.01)], sh(lin('#c98a3a'), R.uniform(.85, 1.15)), 0) or M.poly3('plain', [(X+.07, .955, Z+.05), (X, .955, Z-.07), (X, 1.0, Z-.01)], lin('#b8782f'), 0) or M.poly3('plain', [(X, .955, Z-.07), (X-.07, .955, Z+.05), (X, 1.0, Z-.01)], lin('#d99a4a'), 0) for a in range(3) for b in range(4) for X, Z in ((-w/2+.41+.56*i+.17*a, d-.93+.17*b),)] for i in range(int((w-1.6)/.56))]
    counter(M, w/2-1.15, w/2-.15, d-1.0, d-.15, .95, 'steel', STEEL, STEELW); register(M, w/2-.65, .95, d-.6); M.box('world', -w/2+.3, 0, .1, -.1, 1.95, .85, STEELW, 26, 'xXYZ'); [(M.box('plain', -w/2+.4, y, .85, -.2, y+.46, .865, BLACK, 4, 'xXyYZ'), M.box('glow', -w/2+.5, y+.10, .866, -.3, y+.34, .872, lin('#ffb060'), 0, 'Z')) for y in (.35, .88, 1.41)]; M.solid(-w/2, 0, 0, 0, 1.95, .86); M.box('world', .1, 0, .1, w/2-.3, .92, .7, STEELW, 26, 'xXYZ'); M.solid(.1, 0, 0, w/2, .92, .7); menu(w/4, 1.6, 1.6, 1.0); lamps(w, d-.6, kind='dome', col=lin('#d9a54a'))
def t_kitchen(w, d):
    shelf(M, -w/2+.2, w/2-.2, .3, 2.3, .06, .36, 4, WOOD, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, R, ('ceramic', 'ceramic', 'box'))); M.solid(-w/2, 0, 0, w/2, 2.4, .42); hang(-w/2+.4, w/2-.4, 2.95, .5, 9, 'pan', [COPPER, STEEL, BLACK]); hang(-w/2+.4, w/2-.4, 2.85, d-.4, 8, 'pan', [COPPER, BLACK])
    for x in (-w/4, w/5): M.box('world', x-.75, 0, d-1.05, x+.75, .78, d-.2, WOOD, VN, 'xXYZz'); goods(M, x-.7, x+.7, .78, d-.45, .4, R, ('ceramic',), half=False); goods(M, x-.7, x+.7, .78, d-.82, .5, R, ('ceramic', 'box'), half=False); M.solid(x-.75, 0, d-1.05, x+.75, .9, d-.2)
    lamps(w, d-.6, kind='basket')
def t_honey(w, d): counter(M, -w/2+.2, w/2-.2, d-.95, d-.15, .95, 'wood', None, (1.1, 1., .9)); register(M, w/2-.6, .95, d-.55); goods(M, -w/2+.4, w/2-1.3, .95, d-.35, .5, R, ('jar', 'bottle'), half=False); goods(M, -w/2+.4, w/2-1.3, .95, d-.65, .5, R, ('jar', 'jar', 'bottle'), half=False); shelf(M, -w/2+.2, w/2-.2, .4, 2.95, .06, .34, 5, WOOD, True, lambda x0, x1, y, z, h: [M.lathe('plain', x, y, z, [(.062, 0), (.060, .13)], 3, [lin('#d9952b'), lin('#e6b84a'), lin('#a8642a')][int((x+y)*4) % 3], 4, -1.6, 1.6, cap=False) or M.box('plain', x-.05, y+.13, z-.05, x+.05, y+.15, z+.05, BRASS, 2, 'YZ') for x in np.arange(x0+.08, x1-.04, .165)]); M.solid(-w/2, 0, 0, w/2, 2.95, .4); lamps(w, d-.55, kind='bulb', drop=.9)
def t_choc(w, d):
    case(-w/2+.25, w/2-1.2, d-1.1, d-.12, front='dark', col=lin('#4a3226')); [tray(-w/2+.32+.5*i, -w/2+.76+.5*i, d-1.02, d-.3, .93, LWHITE) or rounds(-w/2+.34+.5*i, -w/2+.74+.5*i, d-1.0, d-.32, .95, .028, .035, [[lin('#4a2c20'), lin('#6a4632')], [lin('#efe0c4'), lin('#4a2c20')], [lin('#a8443c'), lin('#4a2c20')]][i % 3], 1.35) for i in range(int((w-1.6)/.5))]; counter(M, w/2-1.15, w/2-.15, d-1.0, d-.15, .95, 'wood', None, WOOD2); register(M, w/2-.65, .95, d-.6); shelf(M, -w/2+.2, w/2-.2, .5, 2.9, .06, .34, 4, WOOD2, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, R, ('box', 'box', 'jar'))); M.solid(-w/2, 0, 0, w/2, 2.9, .4); lamps(w, d-.6, kind='globe')
def t_salad(w, d): case(-w/2+.25, w/2-1.2, d-1.1, d-.12, front='wood', col=(1.15, 1.1, 1.)); tubs(-w/2+.35, w/2-1.3, d-1.02, d-.28, .93, [F[4], F[0], F[3], lin('#e6d9b8'), F[5], F[1], lin('#8fae4a'), F[2]], 3); counter(M, w/2-1.15, w/2-.15, d-1.0, d-.15, .95, 'wood', MARBLE); register(M, w/2-.65, .95, d-.6); bins(-w/2+.3, w/2-.3, .9, .95, .06, .62, [F[4], F[0], F[3], F[1], lin('#3f6a34')], 1, balls=6, br=.045); M.solid(-w/2, 0, 0, w/2, .95, .62); menu(0, 1.6, min(w-1.4, 3.), 1.1); lamps(w, d-.6, kind='basket')
def t_donuts(w, d):
    counter(M, -w/2+.2, w/2-.2, d-.95, d-.15, .95, 'painted', MARBLE); register(M, w/2-.6, .95, d-.55); C = [lin(c) for c in ('#e8a0b0', '#6a4632', '#f3e6cf', '#c4a0d0', '#d98a3a')]
    for i in range(int((w-1.6)/.36)):
        x = -w/2+.5+.36*i; M.lathe('plain', x, .95, d-.52, [(.03, 0), (.012, .02), (.012, .40), (.0, .42)], 6, BRASS, 2, cap=False)
        for q in range(3): y = 1.0+.13*q; [M.lathe('plain', x+(.13-.02*q)*math.sin(a), y, d-.52+(.13-.02*q)*math.cos(a), [(.02, 0), (.055, .02), (.018, .05)], 6, sh(C[(i+q) % 5], R.uniform(.9, 1.1)), 1, cap=False) for a in (.5, 2.6, 4.7)]
    menu(0, 1.5, min(w-1.4, 3.), 1.2); M.box('world', -w/2+.2, 0, .06, w/2-.2, .92, .62, STEELW, 26, 'xXYZ'); M.solid(-w/2, 0, 0, w/2, .92, .62); espresso(M, w/4, .92, .36) if w > 5 else None; lamps(w, d-.55, kind='globe')
# ---- islands: open on every side, counter ring with stools, steel canopy hanging from the ceiling
def island(k, he, en, kind, x, y, w, d, bg, fg, front, top, col, stools, inner, lampc=BLACK, lampk='dome', yaw=0.):
    he, en, bg, fg, br = real_stand(k, he, en, bg, fg); X, Z = P(x, y); M.group('stalls_'+('w' if x < 252 else 'e')+'i')
    with M.push(X, 0, Z, yaw):
        cw = .60; H = 3.25
        for z0, yw in ((d/2, 0.), (-d/2, pi)):
            with M.push(0, 0, z0, yw): counter(M, -w/2, w/2, -cw, 0, 1.05, front, top, col)
        for s in (-1, 1):
            with M.push(s*w/2, 0, 0, s*pi/2):
                L = d/2-cw; (counter(M, -L, L, -cw, 0, 1.05, front, top, col) if s < 0 else (counter(M, -L, -L+.55, -cw, 0, 1.05, front, top, col) if L > .8 else None))
        for sx in (-1, 1):
            for sz in (-1, 1): M.box('plain', sx*(w/2-.10)-.035, 1.05, sz*(d/2-.10)-.035, sx*(w/2-.10)+.035, H+.5, sz*(d/2-.10)+.035, DGREY, 1, 'xXzZ'); M.tube('plain', (sx*(w/2-.10), H+.5, sz*(d/2-.10)), (sx*(w/2-.10), HC, sz*(d/2-.10)), .018, DGREY, 1, 4)
        for sz in (-1, 1): M.box('plain', -w/2, H, sz*(d/2-.06)-.04, w/2, H+.56, sz*(d/2-.06)+.04, calm(bg), 1); M.box('plain', -w/2-.02, H+.56, sz*(d/2-.06)-.05, w/2+.02, H+.60, sz*(d/2-.06)+.05, BRASS, 2)
        for sx in (-1, 1): M.box('plain', sx*(w/2-.06)-.04, H, -d/2, sx*(w/2-.06)+.04, H+.56, d/2, calm(bg), 1)
        for i in range(5): u = -w/2+w*(i+.5)/5; M.box('plain', u-.02, H+.02, -d/2, u+.02, H+.07, d/2, DGREY, 1, 'xXy')
        for yw, D in ((0., d/2), (pi, d/2)):
            with M.push(0, 0, 0, yw): p = M.pt((0, H+.28, D-.06+.052)); a = (M.yaw+pi) % math.tau-pi; M.meta.setdefault('signs', []).append(dict(shop=f'm{k:02d}', x=round(p[0], 3), y=round(p[1], 3), z=round(p[2], 3), yaw=round(a, 4), w=round(min(w-.6, 4.2), 2), h=.42, bg=bg, fg=fg, **br)); lamps(w-.6, D-.32, H, .85, lampk, lampc)
        register_shop(k, he, en, kind, w, d/2, kz=.3); inner(w, d)
        for yw in stools:
            with M.push(0, 0, 0, yw): hw, D = (w/2, d/2) if abs(math.sin(yw)) < .5 else (d/2, w/2); n = int((2*hw-.6)/.66); [stool(M, -hw+.3+(2*hw-.6)*(i+.5)/n, D+.34, pi, h=.76, col=lin('#7b5638') if lampk != 'globe' else lin('#8a3a30')) for i in range(n)]
def i_beer(w, d):
    M.box('world', -1.1, 0, -.28, 1.1, 1.0, .28, WOOD2, VN, 'xXYzZ'); M.solid(-1.1, 0, -.28, 1.1, 1.5, .28); shelf(M, -1.05, 1.05, 1.0, 2.5, -.02, .24, 4, WOOD2, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, R, ('bottle', 'bottle', 'jar')))
    for z, s in ((d/2-.30, 1), (-d/2+.30, -1)):
        M.tube('plain', (-.75, 1.05, z), (-.75, 1.42, z), .035, BRASS, 2, 7); M.tube('plain', (.75, 1.05, z), (.75, 1.42, z), .035, BRASS, 2, 7); M.tube('plain', (-.85, 1.42, z), (.85, 1.42, z), .045, BRASS, 2, 8, cap=True)
        for i in range(8): x = -.70+.2*i; M.tube('plain', (x, 1.40, z), (x, 1.36, z-s*.10), .012, BRASS, 2, 5); M.lathe('plain', x, 1.46, z, [(.012, 0), (.022, .10), (.014, .16)], 6, [lin('#8a3a30'), lin('#3f5a48'), lin('#d9a54a'), BLACK][i % 4], 1)
        [M.lathe('plain', x, 1.055, z+s*.12, [(.034, 0), (.042, .14)], 7, lin('#d99a2f'), 4) or M.lathe('plain', x, 1.195, z+s*.12, [(.042, 0), (.036, .022)], 7, lin('#f4ecd9'), 0) for x in (-1.6, -1.35, 1.5)]
def i_sushi(w, d):
    g = lin('#e4f1f2')
    for s in (1, -1):
        with M.push(0, 0, 0, 0 if s > 0 else pi): z = d/2-.32; M.quad('glass', (-w/2+.9, 1.05, z+.16), (w/2-.9, 1.05, z+.16), (w/2-.9, 1.35, z+.06), (-w/2+.9, 1.35, z+.06), g); M.box('plain', -w/2+.9, 1.35, z-.16, w/2-.9, 1.37, z+.07, lin('#dfe6e6'), 4); rounds(-w/2+1., w/2-1., z-.14, z+.12, 1.06, .032, .04, [lin('#e8835a'), LWHITE, lin('#2f3a34'), lin('#d9574a')], 1.3)
    counter(M, -1.3, 1.3, -.3, .3, .92, 'steel', STEEL, STEELW); [M.lathe('plain', x, .92, 0, [(.16, 0), (.17, .20), (.02, .23)], 10, BLACK, 1) for x in (-.8, 0)]; M.box('plain', .4, .925, -.18, .9, .95, .18, lin('#d9b98a'), 0, 'xXYZz')
def i_coffee(w, d):
    espresso(M, -.9, 1.05, d/2-.30); espresso(M, .9, 1.05, -d/2+.30); register(M, w/2-1.0, 1.05, d/2-.3); cakes(M, .1, w/2-1.4, 1.055, d/2-.3, R); cakes(M, -w/2+.6, -.2, 1.055, -d/2+.3, R)
    M.lathe('plain', -w/2+1.5, 0, 0, [(.42, 0), (.42, .5), (.30, .55), (.46, .72), (.48, 1.2), (.40, 1.45), (.10, 1.6)], 14, lin('#8a3a30'), 1); M.lathe('plain', -w/2+1.5, 1.6, 0, [(.10, 0), (.24, .30), (.24, .34)], 10, BRASS, 2); M.tube('plain', (-w/2+1.5, 1.4, .2), (-w/2+1.5, HC-.3, .2), .09, STEEL, 2, 8); M.solid(-w/2+1.0, 0, -.5, -w/2+2.0, 2, .5); [M.lathe('world', x, 0, z, [(.24, 0), (.27, .3), (.22, .55), (.14, .62)], 8, lin('#e6d3ac'), 23) for x, z in ((.6, .1), (1.2, -.2))]; M.solid(.3, 0, -.5, 1.5, .6, .4)
def i_oyster(w, d):
    for s in (1, -1):
        with M.push(0, 0, 0, 0 if s > 0 else pi): z = d/2-.3; M.box('plain', -w/2+.9, 1.05, z-.24, w/2-.9, 1.16, z+.20, STEEL, 2, 'xXzZ'); heap(-w/2+.95, w/2-.95, z-.22, z+.18, 1.08, .10, lin('#e9f1f2'), 0); [M.lathe('plain', x, 1.15+R.uniform(0, .02), z+R.uniform(-.12, .12), [(.02, 0), (.055, .012), (.045, .018)], 6, [lin('#a8a498'), lin('#e0825a')][i % 4 == 0], 1) for i, x in enumerate(np.arange(-w/2+1.1, w/2-1., .13))]
    counter(M, -1.2, 1.2, -.3, .3, .92, 'steel', STEEL, STEELW); M.lathe('plain', 0, .92, 0, [(.12, 0), (.16, .25), (.14, .25)], 10, STEEL, 2, cap=False); [bottle(M, .05*math.sin(k*2), 1.0, .05*math.cos(k*2), k) for k in range(3)]
def i_fruit(w, d): counter(M, -1.2, 1.2, -.3, .3, .92, 'steel', STEEL, STEELW); [(M.lathe('plain', x, .92, 0, [(.10, 0), (.11, .25), (.10, .27)], 9, c, 4), M.lathe('plain', x, 1.19, 0, [(.11, 0), (.05, .05)], 9, BLACK, 1)) for x, c in ((-.8, F[1]), (-.4, F[0]), (0, F[3]))]; [heap(x-.35, x+.35, s*(d/2-.30)-.22, s*(d/2-.30)+.22, 1.055, .13, c, 9, .042) for s in (1, -1) for x, c in ((-2.2, F[1]), (-1.4, F[2]), (1.4, F[0]), (2.2, F[3]))]; register(M, 0, 1.05, d/2-.3)
def i_tapas(w, d): cookline(-1.6, 1.6, -.36, .72, 'mix') if False else counter(M, -1.6, 1.6, -.34, .34, .92, 'steel', STEEL, STEELW); [M.lathe('plain', -1.2+.6*i, .92, 0, [(.17, 0), (.20, .05), (.19, .05)], 11, BLACK, 1) or M.lathe('plain', -1.2+.6*i, .94, 0, [(.18, 0), (.08, .035), (0, .04)], 9, [F[1], F[7], F[3], F[2]][i % 4], 0) for i in range(5)]; [cakes(M, -w/2+.6, w/2-.6, 1.055, s*(d/2-.3), R, 7) for s in (1, -1)]
# ------------------------------------------------------------------ list of stalls: map x, y of the middle of the back, direction, width, depth
W_, N_, E_, S_ = pi/2, 0., -pi/2, pi                                                  # facing east, south, west, north
D = 3.5; T1, T2 = (1, 1, 1), (.95, .9, .88)
def st(k, he, en, kind, x, y, yaw, w, fn, back, bcol, side, scol, bg, fg, d=D):
    X, Z = P(x, y); M.group('stalls_'+('w' if x < 252 else 'e')+('n' if y > -48 else 's'))
    with M.push(X, 0, Z, yaw): stall_frame(k, he, en, kind, w, d, back, bcol, side, scol, bg, fg); fn(w, d)
def stalls():
    x0 = 234.55; xe = 287.45
    st(1, 'ירקות הבוקר', 'Morning Greens', 'greens', 234.55, -31.3, W_, 7.0, t_greens, VN, T1, VN, T1, '#2f4a34', '#f3ead2'); st(2, 'גבינות הרועה', "The Shepherd's Cheese", 'cheese', x0, -37.9, W_, 6.0, t_cheese, 29, T1, BR, (.95, .88, .84), '#efe6d0', '#3a2c20'); st(3, 'זית ומלח', 'Olive & Brine', 'olives', x0, -44.0, W_, 6.0, t_olives, 24, T1, PL, lin('#dfe3d2'), '#4d5a2e', '#f0ead0')
    st(4, 'דגי השחר', 'Dawn Catch', 'fish', x0, -60.0, W_, 6.2, t_fish, 29, (.86, .94, .98), 29, (.86, .94, .98), '#24485a', '#eef4f4'); st(5, 'קצביית האלון', 'Oak Butchers', 'meat', x0, -66.3, W_, 6.2, t_meat, 29, T1, BR, T2, '#5a1f1c', '#f2e2cc'); st(6, 'מעושנים', 'Smoke & Salt', 'deli', x0, -72.4, W_, 5.8, t_deli, BR, T2, VN, WOOD2, '#2a2522', '#e2c08a')
    st(7, 'זר וגבעול', 'Stem & Bunch', 'flowers', 244.0, -26.0, N_, 6.6, t_flowers, PL, lin('#dfe6d6'), VN, T1, '#e9e2d6', '#3f5a42'); st(8, 'סופגניה', 'Ring & Sugar', 'donuts', 260.5, -26.0, N_, 6.0, t_donuts, 29, (1, .92, .92), PL, lin('#efd6d2'), '#c9737f', '#fff6ee')
    st(9, 'לחם השכונה', 'Neighbourhood Loaf', 'bread', 267.4, -32.6, N_, 6.6, t_bread, BR, (1, .95, .9), VN, T1, '#e8dcc2', '#5a3a22'); st(10, 'קקאו', 'Cacao Room', 'chocolate', 274.1, -32.7, N_, 6.4, t_choc, VN, WOOD2, VN, WOOD2, '#3a241a', '#e6c896'); st(11, 'בית החלבה', 'Halva House', 'sweets', 280.5, -32.8, N_, 6.0, t_sweets, 24, T1, PL, lin('#efe0c4'), '#a8732e', '#fff4dc')
    st(12, 'תבליני המדבר', 'Desert Spice House', 'spices', xe, -39.7, E_, 6.2, t_spice, PL, lin('#e6c8a0'), VN, T1, '#7a3a22', '#f3dca8'); st(13, 'אגוז ושקד', 'Nut & Almond', 'nuts', xe, -46.0, E_, 6.2, t_nuts, VN, T1, BR, T2, '#5a4028', '#f0dcb4'); st(14, 'דבש ושמן', 'Honey & Oil', 'honey', xe, -52.2, E_, 6.0, t_honey, PL, lin('#f0dca8'), VN, T1, '#d9a23a', '#3a2a18'); st(15, 'עלה ירוק', 'Green Leaf Tea', 'tea', xe, -58.3, E_, 6.0, t_tea, VN, WOOD2, VN, WOOD2, '#34503c', '#f0e8d0'); st(16, 'סיר וכף', 'Pot & Spoon', 'kitchenware', xe, -64.4, E_, 6.0, t_kitchen, BR, T1, PL, lin('#d9d6cc'), '#33454f', '#f3ede0'); st(17, 'בקבוק פתוח', 'Open Bottle', 'wine', xe, -70.6, E_, 6.2, t_wine, BR, T2, VN, WOOD2, '#4a1f2a', '#ecd6a8')
    st(18, 'בצק ביתי', 'Homemade Dough', 'pasta', 241.4, -75.8, S_, 5.8, t_pasta, PL, lin('#f0e4c8'), VN, T1, '#2f5a48', '#f6ecd2'); st(19, 'הווק האדום', 'The Red Wok', 'noodles', 247.0, -75.8, S_, 5.2, t_hot('wok', 'tile', lin('#a8332a'), (.95, .5, .45)), 29, (.95, .55, .5), PL, lin('#8a3a30'), '#8f2a22', '#fbeed2')
    st(20, 'גרגר', 'Gargir Hummus', 'hummus', 275.0, -75.8, S_, 5.2, t_hot('pots', 'painted', lin('#5f7f7a'), extra=x_hummus), 24, T1, PL, lin('#e6dcc4'), '#3f6a68', '#f6efd8'); st(21, 'כדור הזהב', 'Golden Ball Falafel', 'falafel', 280.6, -75.8, S_, 5.8, t_hot('fry', 'painted', lin('#d9a23a'), extra=x_falafel), 29, T1, PL, lin('#e9d9a8'), '#d9a02a', '#2f2a22')
    st(22, 'קציצה ולחמנייה', 'Patty & Bun', 'burger', 253.8, -61.05, S_, 7.2, t_hot('grill', 'brick', lin('#c8542f'), (.95, .85, .8)), 29, (.3, .3, .32), None, DGREY, '#26282a', '#f0b04a'); st(23, 'אבן חמה', 'Hot Stone Pizza', 'pizza', 261.0, -61.05, S_, 7.0, t_pizza, BR, T1, BR, T2, '#8a2f24', '#f6e6c4'); st(24, 'שיפוד מסתובב', 'The Turning Spit', 'shawarma', 268.3, -61.05, S_, 7.2, t_hot('spit', 'tile', lin('#d98a2b')), 29, T1, None, DGREY, '#c8662a', '#fff2d8')
    st(25, 'בורקס הצומת', 'Junction Burekas', 'burekas', 249.85, -64.6, E_, 6.4, t_burekas, 29, T1, PL, lin('#e6dcc4'), '#b8842f', '#fff6e2'); st(26, 'כדור ראשון', 'First Scoop', 'icecream', 249.85, -71.0, E_, 6.0, t_ice, PL, lin('#f3dcd6'), PL, lin('#d6e6e2'), '#6fa3a0', '#fffaf0')
    st(27, 'סחוט טרי', 'Freshly Squeezed', 'juice', 272.15, -64.6, W_, 6.4, t_juice, 29, (1, .95, .8), PL, lin('#f0dca8'), '#e08a2a', '#fff8e6'); st(28, 'ירוק בקערה', 'Green Bowl', 'salad', 272.15, -71.0, W_, 6.0, t_salad, PL, lin('#dfe6cc'), VN, T1, '#5c7a3a', '#f8f4e0')
    island(29, 'הברז השמיני', 'The Eighth Tap', 'beer', 243.6, -51.9, 6.6, 3.8, '#2a2a28', '#e6b85a', 'wood', lin('#4a3226'), WOOD2, (0, pi, -pi/2), i_beer, COPPER); island(30, 'קלוי', 'Klui Roastery', 'coffee', 244.6, -40.2, 6.4, 3.6, '#4a2c20', '#f0dcb8', 'brick', WOOD2, T2, (0, pi), i_coffee, lin('#8a3a30')); island(31, 'אורז ואצה', 'Rice & Nori', 'sushi', 262.6, -41.0, 6.6, 3.6, '#1f2a30', '#f2efe6', 'wood', lin('#e9e2d2'), (1.2, 1.15, 1.), (0, pi, pi/2), i_sushi, LWHITE, 'globe'); island(32, 'בר הים', 'Sea Bar', 'seafood', 262.6, -51.6, 6.6, 3.6, '#2c5566', '#f4f0e2', 'tile', MARBLE, (.8, .92, .96), (0, pi, pi/2), i_oyster, lin('#6f98a8')); island(33, 'צלחת קטנה', 'Small Plates', 'tapas', 275.6, -42.0, 6.2, 3.6, '#7a2f3a', '#f6e4c8', 'painted', WOOD2, T1, (0, pi), i_tapas, COPPER); island(34, 'פרי וקרח', 'Fruit & Ice', 'smoothies', 275.6, -52.4, 6.2, 3.6, '#d9743a', '#fff6e4', 'painted', MARBLE, T1, (0, pi), i_fruit, lin('#e6c34a'), 'globe')
# ------------------------------------------------------------------ hall
COLS = [(238.6, -47.55), (248.6, -34.6), (257.2, -34.6), (248.6, -57.6), (257.2, -57.4), (269.2, -37.6), (269.2, -56.4), (281.6, -47.2), (281.6, -57.0), (241.6, -58.6)]
LAMPS = []                                                                              # x, z, strength, radius of the lamps that light the floor
def lit(x, z, base=.40):
    v = base
    for a, b, k, q in LAMPS:
        d = (x-a)**2+(z-b)**2
        if d < 9*q*q: v += k*math.exp(-d/(q*q))
    return min(1.22, v)
def floor():
    """grey terrazzo in panels with dark mosaic bands; the lamps are baked in as pools of light"""
    x0, z0, x1, z1 = HALL.bounds; c = 1.22; nx, nz = int((x1-x0)/c)+1, int((z1-z0)/c)+1; H = HALL.buffer(.2); inner = HALL.buffer(-.02); pts, col, idx = [], [], []; ok = {}; T0 = (.80, .82, .87)
    for j in range(nz+1):
        for i in range(nx+1): pts.append((x0+i*c, 0., z0+j*c)); col.append(sh(T0, lit(x0+i*c, z0+j*c)))
    for j in range(nz):
        for i in range(nx):
            q = sbox(x0+i*c, z0+j*c, x0+i*c+c, z0+j*c+c); a = j*(nx+1)+i
            if inner.contains(q): idx += [(a, a+nx+1, a+nx+2), (a, a+nx+2, a+1)]
            else: [M.flat('world', p, 0, sh(T0, lit(x0+i*c+c/2, z0+j*c+c/2)), 13) for p in polys(q.intersection(H))]
    M.mesh('world', pts, idx, col, 13); bands = [LineString([P(*a), P(*b)]).buffer(.13, cap_style=2) for a, b in (((250.2, -26.2), (250.2, -57.4)), ((254.8, -26.2), (254.8, -57.4)), ((234.6, -49.4), (249.9, -49.4)), ((234.6, -54.4), (249.9, -54.4)), ((255.1, -44.6), (283.8, -44.6)), ((255.1, -48.6), (283.8, -48.6)), ((238.4, -28.5), (238.4, -49.1)), ((238.4, -54.7), (238.4, -72.0)), ((283.8, -36.4), (283.8, -72.0)))]
    for q in bands:
        a, b, c_, d = q.bounds; n = max(1, round(max(c_-a, d-b)/1.3))
        for k in range(n): p = (a+(c_-a)*k/n, b, a+(c_-a)*(k+1)/n, d) if c_-a > d-b else (a, b+(d-b)*k/n, c_, b+(d-b)*(k+1)/n); M.quad('world', (p[0], .011, p[3]), (p[2], .011, p[3]), (p[2], .011, p[1]), (p[0], .011, p[1]), sh((3.6, 3.7, 3.9), lit((p[0]+p[2])/2, (p[1]+p[3])/2)), 27)
def gquad(kind, a, b, c, d, col, l, lo=.62, hi=1.):
    """wall quad darker at the foot (a, b below, d, c above)"""
    M.poly3(kind, (a, b, c, d), [sh(col, lo), sh(col, lo), sh(col, hi), sh(col, hi)], l)
def leaves(x, y, z, rx, ry, rz, n, size, cols, r, hang=.5):
    """loose leaves in an ellipsoid; every leaf is a small folded blade"""
    for _ in range(n):
        a, t = r.uniform(0, math.tau), math.acos(r.uniform(-1, 1)); q = r.uniform(.45, 1.)**.6; cx, cy, cz = x+rx*q*math.sin(t)*math.sin(a), y+ry*q*math.cos(t), z+rz*q*math.sin(t)*math.cos(a); w = r.uniform(0, math.tau); e = r.uniform(-.2, .6)*(-1 if r.random() < hang else 1); L = size*r.uniform(.7, 1.3); d = (math.sin(w)*math.cos(e), math.sin(e), math.cos(w)*math.cos(e)); s_ = (math.cos(w), 0, -math.sin(w)); c = sh(r.choice(cols), r.uniform(.7, 1.25)*(.75+.35*(cy-y+ry)/(2*ry)))
        A = (cx, cy, cz); B = tuple(A[i]+d[i]*L for i in range(3)); m = tuple(A[i]+d[i]*L*.45 for i in range(3)); W = L*.26; p, q_ = (m[0]+s_[0]*W, m[1]+W*.25, m[2]+s_[2]*W), (m[0]-s_[0]*W, m[1]+W*.25, m[2]-s_[2]*W); M.poly3('plain', [A, p, B, q_], c, 1, (d[1]*-math.sin(w)*.6, .8, d[1]*-math.cos(w)*.6))
VINE = [lin(c) for c in ('#5f8f3c', '#4a7a34', '#78a44a', '#3f6a30', '#8fb35a')]; OLIVE = [lin(c) for c in ('#8c9a6a', '#74855a', '#a3ad82', '#667a50')]
def garden_roof():
    """steel trellis with hanging plants and lamps over the main aisle"""
    r = random.Random(12); X0, X1 = P(250.5, 0)[0], P(254.5, 0)[0]; Z0, Z1 = P(0, -30.6)[1], P(0, -56.6)[1]; Z0, Z1 = min(Z0, Z1), max(Z0, Z1); y = 3.95; tz = P(0, -46.2)[1]
    for x in (X0, (X0+X1)/2, X1): [M.box('plain', x-.045, y, a, x+.045, y+.12, b, BLACK, 1) for a, b in ((Z0, tz-3.0), (tz+3.0, Z1))]
    zs = [z for z in np.arange(Z0+.3, Z1, 1.45) if abs(z-tz) > 3.1]
    for k, z in enumerate(zs):
        M.box('plain', X0-.25, y+.12, z-.03, X1+.25, y+.18, z+.03, BLACK, 1); (k % 3 == 0) and [M.tube('plain', (x, y+.18, z), (x, HC-.4, z), .014, BLACK, 1, 4) for x in (X0, X1)]
        for q in range(3):
            if r.random() < .82: x = r.uniform(X0-.1, X1+.1); w = r.uniform(.35, .7); leaves(x, y+.20, z+r.uniform(-.4, .4), w*1.3, .26, w, 34, .17, VINE, r, .7)
        for q in range(4):
            x = r.uniform(X0-.15, X1+.15); L = r.uniform(.35, 1.0); leaves(x, y+.12-L/2, z+r.uniform(-.6, .6), .10, L/2, .10, int(10+16*L), .12, VINE, r, .95)
        if k % 2 == 0: x = X0+1.05+1.95*(k//2 % 2); lamp(M, x, z, y, .95, 'dome', BLACK if k % 4 else COPPER)
def stand(x, y, yaw, kind, k=0):
    """things standing in the aisles"""
    X, Z = P(x, y); r = random.Random(k*7+int(x))
    with M.push(X, 0, Z, yaw):
        if kind == 'board':                                                                  # folding menu board
            for s in (1, -1): a, b = (-.30, .30) if s > 0 else (.30, -.30); M.quad('world', (a, 0, s*.28), (b, 0, s*.28), (b, 1.05, s*.03), (a, 1.05, s*.03), WOOD, VN); u = .82; M.quad('plain', (a*u, .16, s*.262), (b*u, .16, s*.262), (b*u, .98, s*.066), (a*u, .98, s*.066), lin('#23282a'), 0); [M.quad('plain', (a*.7, y0, s*(.262-.24*(y0-.16)/.82+.006)), (a*.7+(b-a)*w_, y0, s*(.262-.24*(y0-.16)/.82+.006)), (a*.7+(b-a)*w_, y0+.03, s*(.262-.24*(y0+.03-.16)/.82+.006)), (a*.7, y0+.03, s*(.262-.24*(y0+.03-.16)/.82+.006)), lin('#e2dfd2') if y0 < .8 else lin('#e6b85a'), 0) for y0, w_ in ((.28, .5), (.40, .62), (.52, .45), (.64, .66), (.82, .55))]
            M.solid(-.3, 0, -.28, .3, 1.05, .28)
        elif kind == 'crates':
            for j, (u, v) in enumerate(((-.42, 0), (.42, 0))):
                h = .30*(2+(j+k) % 2); [M.box('world', u-.38, .30*q+.01, v-.27, u+.38, .30*q+.28, v+.27, sh(WOOD, 1.1), VN, 'xXzZ') for q in range(int(h/.3+.1))]; heap(u-.36, u+.36, v-.25, v+.25, h-.05, .16, F[(k*3+j*2) % 10], 7, .045, r)
            M.solid(-.8, 0, -.27, .8, .9, .27)
        elif kind == 'barrels':
            for j, (u, v) in enumerate(((-.45, 0), (.30, .1), (-.05, -.55))): M.lathe('world', u, 0, v, [(.26, 0), (.325, .30), (.33, .45), (.27, .80)], 10, WOOD, VN, cap=False); [M.lathe('plain', u, y0, v, [(rr, 0), (rr, .04)], 10, ZINC, 2, cap=False) for y0, rr in ((.12, .30), (.58, .322))]; M.lathe('plain', u, .74, v, [(.268, 0), (.12, .05), (0, .06)], 10, [lin('#5c6b2f'), lin('#3c2a34'), lin('#a8442c')][(j+k) % 3], 1)
            M.solid(-.75, 0, -.85, .62, .82, .42)
        elif kind == 'plant': pot(M, 0, 0, 0, 1.5, 'bush' if k % 2 else 'spiky', [lin('#4a4e50'), TERRA, lin('#c9c4b8')][k % 3]); M.solid(-.35, 0, -.35, .35, 1.2, .35)
        elif kind == 'bin': M.box('plain', -.26, 0, -.24, .26, .98, .24, lin('#33383a'), 1, 'xXYzZ'); M.box('plain', -.17, .70, .241, .17, .84, .246, BLACK, 0, 'Z'); M.solid(-.26, 0, -.24, .26, .98, .24)
        elif kind == 'rack':                                                                  # bottles and baskets on a steel rack
            [M.box('plain', sx*.62-.02, 0, sz*.2-.02, sx*.62+.02, 1.75, sz*.2+.02, BLACK, 1, 'xXzZ') for sx in (-1, 1) for sz in (-1, 1)]
            for q in range(4): yy = .22+.42*q; M.box('world', -.64, yy, -.22, .64, yy+.03, .22, WOOD, VN); goods(M, -.6, .6, yy+.03, .10, .36, r, (('basket', 'ceramic'), ('jar', 'bottle'), ('box', 'jar'), ('ceramic', 'box'))[(q+k) % 4])
            M.solid(-.64, 0, -.22, .64, 1.75, .22)
def hall():
    M.group('hall', indoor=.88, far=330., cast=False); room = HALL.difference(CORE); r = R
    a0 = P(252.5, -46.2); LAMPS.extend([(P(250.5+1.05+1.95*(k % 2), 0)[0], P(0, -30.6-2.9*k)[1], .42, 1.9) for k in range(9)]); LAMPS.append((*a0, .35, 3.4)); LAMPS.extend([(*P(x, -46.6), .42, 2.0) for x in np.arange(257.4, 285, 3.4)])
    LAMPS.extend([(*P(238.6, y), .34, 2.1) for y in np.arange(-30.5, -73, -2.6)]); LAMPS.extend([(*P(283.6, y), .34, 2.1) for y in np.arange(-38, -73, -2.6)]); LAMPS.extend([(*P(x, -57.2), .30, 2.0) for x in np.arange(251, 273, 2.6)]); LAMPS.extend([(*P(x, -30.4), .30, 2.0) for x in (241.5, 244, 246.5, 258.5, 261)]); LAMPS.extend([(*P(x, -37.0), .30, 2.0) for x in np.arange(265, 284, 2.7)])
    LAMPS.extend([(*P(x, y), .22, 3.2) for x, y in ((243.6, -51.9), (244.6, -40.2), (262.6, -41.0), (262.6, -51.6), (275.6, -42.0), (275.6, -52.4), (244, -64), (244, -70), (278, -64), (278, -70))]); floor(); garden_roof()
    for x in np.arange(257.4, 285, 3.4): X, Z = P(x, -46.6); lamp(M, X, Z, HC-.05, 2.35, 'dome', COPPER); M.lathe('plain', X, HC-2.4, Z, [(.34, 0), (.30, .14), (.17, .28), (.18, .30)], 12, COPPER, 1, cap=False)
    for q in ((249.4, -44.9, pi/2, 'board', 1), (255.8, -36.0, -pi/2, 'board', 2), (239.6, -40.9, pi/2, 'crates', 1), (239.7, -34.3, pi/2, 'barrels', 2), (283.0, -44.6, -pi/2, 'crates', 3), (282.9, -50.8, -pi/2, 'rack', 1), (282.9, -61.4, -pi/2, 'barrels', 1), (239.3, -63.2, pi/2, 'rack', 2), (239.3, -69.4, pi/2, 'board', 3), (257.6, -28.2, 0, 'plant', 1), (246.6, -30.2-.3, 0, 'bin', 1), (263.2, -33.6, 0, 'plant', 2), (264.6, -57.0, 0, 'board', 4), (274.0, -61.8, pi/2, 'bin', 2), (247.6, -61.9, -pi/2, 'plant', 4), (256.2, -48.9, 0, 'plant', 5), (283.2, -69.0, -pi/2, 'plant', 3), (267.2, -37.0, pi/2, 'crates', 5)): stand(*q)
    X, Z = P(252.5, -39.4)                                                                 # station clock over the aisle
    with M.push(X, 0, Z): [M.lathe('plain', 0, 0, 0, [(0, 0)], 3, BLACK, 0) for _ in ()]; M.tube('plain', (0, 3.95, 0), (0, 3.6, 0), .02, BLACK, 1, 5); [M.poly3('plain', [(s*.27*math.cos(a), 3.32+.27*math.sin(a), s*.06) for a in np.linspace(0, math.tau, 17)[:-1]], LWHITE, 1) for s in (1, -1)]; ring = [(.30*math.cos(a), 3.32+.30*math.sin(a)) for a in np.linspace(0, math.tau, 17)]; [M.quad('plain', (a[0], a[1], .075), (a[0], a[1], -.075), (b[0], b[1], -.075), (b[0], b[1], .075), BLACK, 1) for a, b in zip(ring, ring[1:])]; [(M.box('plain', -.012, 3.32, s*.066, .012, 3.52, s*.07, BLACK, 0), M.box('plain', 0, 3.31, s*.066, s*.14, 3.33, s*.07, BLACK, 0)) for s in (1, -1)]
    M.flat('plain', room, HC, lin('#2b2d2f'), 0, up=False); M.cflat(HALL.buffer(.5), 0.)
    # walls with the two entrances
    for a, b in edges(HALL):
        L = math.dist(a, b); cx, cz = (a[0]+b[0])/2, (a[1]+b[1])/2; ux, uz = (b[0]-a[0])/L, (b[1]-a[1])/L; yaw = math.atan2(-uz, ux)
        with M.push(cx, 0, cz, yaw):                                                        # wall frame seen from inside: +z looks into the hall
            p = sbox(-L/2, 0, L/2, HC); q = p; op = None
            if abs(cz-P(0, -25.8)[1]) < .1 and L > 15: u0, u1 = N_DOOR[0]-OX-cx, N_DOOR[1]-OX-cx; op = sorted((u0*ux, u1*ux)); 
            if abs(cx-P(234.3, 0)[0]) < .3 and L > 30: v0, v1 = OY-W_DOOR[1]-cz, OY-W_DOOR[0]-cz; op = sorted((v0*uz, v1*uz))
            if op: q = p.difference(sbox(op[0], -.1, op[1], 4.3)); M.solid(-L/2, 0, -.45, op[0], HC, 0); M.solid(op[1], 0, -.45, L/2, HC, 0); M.solid(op[0], 4.3, -.45, op[1], HC, 0)
            else: M.solid(-L/2, 0, -.45, L/2, HC, 0)
            M.wallpoly('world', q, (.98, .93, .9), BR, 0)
    for a, b in edges(CORE.buffer(.0)):
        L = math.dist(a, b); cx, cz = (a[0]+b[0])/2, (a[1]+b[1])/2; yaw = math.atan2(-(b[1]-a[1])/L, (b[0]-a[0])/L)+pi
        with M.push(cx, 0, cz, yaw): M.quad('plain', (-L/2, 0, 0), (L/2, 0, 0), (L/2, HC, 0), (-L/2, HC, 0), DGREY, 0)
    c = CORE.bounds; M.solid(c[0], 0, c[1], c[2], HC, c[3])
    # ceiling: ducts, beams, light strips
    z0, z1 = HALL.bounds[1], HALL.bounds[3]
    for y, x0, x1 in ((-36.4, 235, 287), (-46.4, 235, 287), (-57.6, 235, 287)):
        X0, Z = P(x0, y); X1, _ = P(x1, y); M.tube('plain', (X0, 4.95, Z), (X1, 4.95, Z), .36, lin('#8d9192'), 1, 12); n = int((X1-X0)/2.4)
        for i in range(n+1): x = X0+(X1-X0)*i/n; M.lathe('plain', 0, 0, 0, [(0, 0)], 3, STEEL, 2) if False else None; M.tube('plain', (x-.03, 4.95, Z), (x+.03, 4.95, Z), .385, lin('#7c8082'), 1, 12) if i % 2 == 0 else None
        for i in range(4): x = X0+5+(X1-X0-10)*i/3; M.box('plain', x-.45, 4.50, Z-.22, x+.45, 4.62, Z+.22, lin('#c3c6c6'), 1, 'xXyzZ')
    for x in np.arange(238, 287, 4.9): X = P(x, 0)[0]; M.box('plain', X-.12, HC-.42, z0, X+.12, HC, z1, lin('#3b3e40'), 0, 'xXy')
    for x in np.arange(236.5, 287, 4.9):
        for y in np.arange(-34, -75, -5.4):
            X, Z = P(x, y)
            if room.buffer(-1.0).contains(Point(X, Z)): M.box('plain', X-.05, HC-.62, Z-1.25, X+.05, HC-.55, Z+1.25, BLACK, 0, 'xXYzZ'); M.box('glow', X-.042, HC-.632, Z-1.22, X+.042, HC-.618, Z+1.22, lin('#fff1dc'), 0, 'yxXzZ')
    for x, y in COLS:
        X, Z = P(x, y); M.lathe('plain', X, 0, Z, [(.46, 0), (.46, .28), (.38, .30), (.38, .9)], 14, lin('#3a3d3f'), 1, cap=False); M.lathe('plain', X, .9, Z, [(.375, 0), (.375, HC-1.55), (.50, HC-1.35), (.50, HC-1.25)], 16, lin('#7a5444'), 1, cap=False); M.lathe('plain', X, .88, Z, [(.40, 0), (.40, .06)], 14, lin('#a8806a'), 1, cap=False); M.lathe('plain', X, 2.55, Z, [(.40, 0), (.42, .01), (.42, .09), (.40, .10)], 14, BRASS, 2, cap=False); M.lathe('glow', X, 2.66, Z, [(.395, 0), (.395, .03)], 14, lin('#ffe6c0'), 0, cap=False); M.solid(X-.34, 0, Z-.34, X+.34, HC, Z+.34)
    # centre: olive tree in a round planter with a bench, long shared tables
    X, Z = P(252.5, -46.2); M.push(X, 0, Z); M.lathe('world', 0, 0, 0, [(1.15, 0), (1.15, .62), (1.05, .66), (.95, .62)], 18, lin('#dcd6c8'), CO, cap=False); M.lathe('world', 0, .56, 0, [(.98, 0), (0, .06)], 12, lin('#e8dccb'), 7); M.lathe('world', 0, .42, 0, [(1.15, 0), (1.62, 0), (1.62, .07), (1.15, .07)], 18, WOOD, VN, cap=False); [M.tube('plain', (1.5*math.sin(a), 0, 1.5*math.cos(a)), (1.5*math.sin(a), .42, 1.5*math.cos(a)), .025, IRON, 1, 5) for a in np.arange(0, 6.2, .785)]
    M.path('world', [(0, .5, 0), (.08, 1.3, .05), (-.05, 2.0, .10), (.05, 2.7, 0)], .13, lin('#cfc4b4'), 22, 7); [M.tube('world', (0, 1.9+.2*k, .05), (.9*math.sin(k*2.2), 2.9+.15*k, .9*math.cos(k*2.2)), .06, lin('#cfc4b4'), 22, 5, r1=.02) for k in range(5)]
    for k in range(9): a = k*2.4; q = .55+.45*((k*3) % 4)/3; leaves(q*math.sin(a), 3.0+.25*((k*2) % 3), q*math.cos(a), .62, .42, .62, 62, .15, OLIVE, r, .4)
    M.solid(-1.1, 0, -1.1, 1.1, .7, 1.1); [M.spot('seat', 1.38*math.sin(a), 0, 1.38*math.cos(a), a) for a in (.4, 1.4, 2.5, 3.6, 4.7, 5.7)]; [string(M, (.2*math.sin(a), 3.6, .2*math.cos(a)), (4.5*math.sin(a), HC-.7, 4.5*math.cos(a)), .35, 5) for a in (.8, 2.3, 3.9, 5.5)]; M.pop()
    for k, (x, y) in enumerate(((254.9, -37.9), (250.2, -37.9), (254.9, -53.2), (250.2, -53.2))):
        with M.push(*(lambda q: (q[0], 0, q[1]))(P(x, y)), pi/2):
            M.box('world', -1.5, 1.02, -.34, 1.5, 1.08, .34, WOOD, VN); [M.box('plain', sx*1.2-.03, 0, sz*.24-.03, sx*1.2+.03, 1.02, sz*.24+.03, BLACK, 1, 'xXzZ') for sx in (-1, 1) for sz in (-1, 1)]; M.solid(-1.5, .0, -.34, 1.5, 1.08, .34); [stool(M, u, sg*.62, pi if sg > 0 else 0, h=.76, col=lin('#7b5638')) for u in (-1., -.33, .33, 1.) for sg in (-1, 1)]; tabletop(M, 1.08, 1.6, .5, k)
    for x, y, a in ((259.6, -29.8+0, 0), ): pass
    # way out signs and service door
    for x, y, yaw in ((252.5, -26.1, N_), (234.8, -52.1, W_)):
        X, Z = P(x, y)
        with M.push(X, 0, Z, yaw): M.box('plain', -.42, 4.55, .02, .42, 4.80, .08, lin('#2f6a4a'), 1); M.box('glow', -.38, 4.58, .081, .38, 4.77, .09, lin('#8fe0b0'), 0, 'Z')
def edges(p):
    """edges of a polygon in x, z with the inside of the polygon at +z of the wall frame"""
    c = list(shapely.geometry.polygon.orient(p, 1.).exterior.coords)[:-1]; return [(b, a) for a, b in zip(c, c[1:]+c[:1])]
def entrance(x, y, yaw, w, main):
    """wide portal: dark steel frame, glass leaves slid aside, sign board, guard with a gate and a table. Frame: +z is outside"""
    X, Z = P(x, y); g = M.g; M.group('portal', far=420.)
    with M.push(X, 0, Z, yaw):
        H = 4.3; t = .45
        for s in (-1, 1): M.box('plain', s*(w/2+.0)-(.0 if s > 0 else .30), -.6, -t-.10, s*(w/2)+(.30 if s > 0 else 0.), H+.3, .32, DGREY, 1, 'xXzZ')
        M.box('plain', -w/2-.30, H, -t-.10, w/2+.30, H+.3, .32, DGREY, 1, 'xXyYzZ'); M.box('plain', -w/2-.5, H+.3, .02, w/2+.5, H+.38, 2.6, DGREY, 1); [M.tube('plain', (s*(w/2+.1), H+.38, 2.4), (s*(w/2+.1), H+2.0, .06), .022, STEEL, 2, 6) for s in (-1, 1)]; n = 9; [M.box('glow', -w/2+w*(i+.5)/n-.06, H+.285, 1.2, -w/2+w*(i+.5)/n+.06, H+.298, 1.32, lin('#fff0d8'), 0, 'yxXzZ') for i in range(n)]
        for s in (-1, 1):                                                                     # sliding leaves stand open
            for k in range(2): a = s*(w/2-.05-.12*k); x0, x1 = sorted((a, a-s*1.25)); z = -.12-.10*k; M.box('glass', x0+.05, .06, z-.012, x1-.05, H-.08, z+.012, lin('#dfeef0'), 0, 'zZ'); [M.box('plain', *q, DGREY, 1) for q in ((x0, .02, z-.025, x1, .08, z+.025), (x0, H-.10, z-.025, x1, H-.02, z+.025), (x0, .08, z-.025, x0+.05, H-.10, z+.025), (x1-.05, .08, z-.025, x1, H-.10, z+.025))]
            M.solid(s*(w/2)-.02, 0, -.3, s*(w/2-1.35), H, .0)
        gz = M.gy(*[M.pt((0, 0, 2.4))[i] for i in (0, 2)])                                          # ramp between pavement and floor
        for k in range(1): M.quad('world', (-w/2, gz+.012, 2.4), (w/2, gz+.012, 2.4), (w/2, 0, 0), (-w/2, 0, 0), (.88, .93, 1.), 2); M.quad('world', (-w/2, 0, .01), (w/2, 0, .01), (w/2, 0, -t-.12), (-w/2, 0, -t-.12), (9, 9, 9), 27); M.cface([(-w/2-.3, gz, 2.4), (w/2+.3, gz, 2.4), (w/2+.3, 0, 0), (-w/2-.3, 0, 0)]); M.cface([(-w/2-.3, gz-.02, 3.4), (w/2+.3, gz-.02, 3.4), (w/2+.3, gz, 2.4), (-w/2-.3, gz, 2.4)])
        # sign board with cut corners and a bronze pomegranate
        bw, y0, y1 = (7.4, 5.35, 7.35) if main else (6.0, 5.2, 6.8); e = .28; o = [(-bw/2+e, y0), (bw/2-e, y0), (bw/2, y0+e), (bw/2, y1-e), (bw/2-e, y1), (-bw/2+e, y1), (-bw/2, y1-e), (-bw/2, y0+e)]; q = Polygon(o); M.wallpoly('plain', q, lin('#1d2022'), 1, .30); M.wallpoly('plain', q.buffer(-.10, join_style=2).difference(q.buffer(-.13, join_style=2)), BRASS, 2, .312); [M.quad('plain', (a[0], a[1], .10), (b[0], b[1], .10), (b[0], b[1], .30), (a[0], a[1], .30), lin('#1d2022'), 1) for a, b in zip(o, o[1:]+o[:1])]
        if main: M.lathe('plain', 0, y1-.42, .34, [(0, 0), (.22, .05), (.36, .22), (.40, .42), (.34, .62), (.18, .76), (.10, .80), (.13, .92), (.19, 1.0), (.10, .97)], 14, lin('#a87f4f'), 2)
        p = M.pt((0, (y0+y1)/2-(.1 if main else 0), .325)); a = (M.yaw+pi) % math.tau-pi; M.meta.setdefault('signs', []).append(dict(shop='market', x=round(p[0], 3), y=round(p[1], 3), z=round(p[2], 3), yaw=round(a, 4), w=bw-.7, h=round((y1-y0)*.62, 2), bg='#1d2022', fg='#f4efe2')); [M.box('glow', x_-.22, y1+.12, .52, x_+.22, y1+.15, .60, lin('#fff0d8'), 0, 'xXyzZ') or M.tube('plain', (x_, y1+.16, .1), (x_, y1+.16, .55), .012, BLACK, 1, 4) for x_ in (-2.2, 2.2)]
        # guard: gate and table stand inside, on the right hand
        gx = w/2-.95; M.group('hall')
        for s in (-1, 1): M.bbox('plain', gx+s*.47-.05, 0, -1.55, gx+s*.47+.05, 2.15, -1.05, lin('#d9dcdc'), 1, .015); M.solid(gx+s*.47-.05, 0, -1.55, gx+s*.47+.05, 2.1, -1.05)
        M.box('plain', gx-.52, 2.05, -1.55, gx+.52, 2.25, -1.05, lin('#d9dcdc'), 1); M.box('glow', gx-.08, 2.12, -1.045, gx+.08, 2.16, -1.04, lin('#60d080'), 0, 'Z')
        with M.push(gx-1.15, 0, -1.5, pi/2): M.box('plain', -.45, .74, -.3, .45, .77, .3, lin('#8b8f90'), 0); [M.box('plain', sx*.4-.02, 0, sz*.25-.02, sx*.4+.02, .74, sz*.25+.02, BLACK, 1, 'xXzZ') for sx in (-1, 1) for sz in (-1, 1)]; M.solid(-.45, 0, -.3, .45, .8, .3); M.box('plain', -.12, .77, -.15, .22, .85, .15, lin('#3a5a7a'), 0)
        M.spot('guard', gx-.72, 0, -.72, 0, shop='market'); M.spot('door', 0, 0, .1, 0, shop='market'); M.tube('plain', (-w/2+1.8, 0, -1.3), (-w/2+1.8, .95, -1.3), .025, BRASS, 2, 6); M.tube('plain', (-w/2+3.4, 0, -1.3), (-w/2+3.4, .95, -1.3), .025, BRASS, 2, 6)
    M.group(g)
    return X, Z
# ------------------------------------------------------------------ outside: podium with white stone frames, glass and dark metal
def podium():
    M.group('podium'); H1, H2 = 17.0, 22.0; r = R; frames = []
    for a, b in edges(FP):                                                                      # frame seen from outside: turn the inside frame round
        L = math.dist(a, b); cx, cz = (a[0]+b[0])/2, (a[1]+b[1])/2; yaw = math.atan2(-(b[1]-a[1])/L, (b[0]-a[0])/L)+pi; o = r.randrange(40); g = min(M.gy(*p) for p in (a, b))-.4
        with M.push(cx, 0, cz, yaw):
            top = H1; n = max(1, round(L/3.2)); op = None
            if L > 20 and cz < P(0, -26)[1] and abs(a[1]-b[1]) < .6: op = (N_DOOR[0]-OX-cx-.3, N_DOOR[1]-OX-cx+.3)
            if L > 45 and abs(a[0]-b[0]) < .6: s = 1; op = tuple(sorted(((-1)*(OY-y_-cz)*(-1 if False else 1) for y_ in W_DOOR))); op = (min(op)-.3, max(op)+.3)
            lob = L > 15 and abs(a[1]-38) < .6 and abs(b[1]-38) < .6                                    # wall behind the lobby front of the tower
            if lob: k = -(b[0]-a[0])/L; op = tuple(sorted((x-cx)*k for x in LOBX))
            base = sbox(-L/2, g, L/2, .02); M.wallpoly('world', base.difference(sbox(op[0], -9, op[1], 1)) if lob else base, lin('#b9b2a6'), CO, .04)
            low = sbox(-L/2, .02, L/2, 5.6); low = low.difference(sbox(op[0], -.5, op[1], F0+LH if lob else 4.6)) if op else low
            for u0, u1 in (((-L/2, op[0]), (op[1], L/2)) if op else ((-L/2, L/2),)): u1-u0 > .1 and M.solid(u0, g-1, -.42, u1, H1, -.02)
            if L < 7: M.wallpoly('world', low, CLAD, PL, 0)
            else:
                m = max(1, round(L/6.4)); W = []                                                     # shop windows between stone piers
                for i in range(m):
                    u0, u1 = -L/2+L*i/m+.55, -L/2+L*(i+1)/m-.55
                    if op and u0 < op[1]+.9 and u1 > op[0]-.9: continue
                    W.append(sbox(u0, .55, u1, 4.6)); k = (o+i*5) % 60; nb = max(1, round((u1-u0)/2.6)); M.quad('facade', (u0, .55, -.35), (u1, .55, -.35), (u1, 4.6, -.35), (u0, 4.6, -.35), (1, 1, 1), 42+(i+o) % 3, None, [(k, .08), (k+nb, .08), (k+nb, .98), (k, .98)]); reveal(M, W[-1], .35, DGREY, PL); [M.box('plain', x-.03, .55, -.34, x+.03, 4.6, -.25, DGREY, 1, 'xXZ') for x in np.linspace(u0, u1, nb+1)[1:-1]]
                    M.quad('world', (u0-.1, 4.5, 1.15), (u1+.1, 4.5, 1.15), (u1+.1, 5.0, .02), (u0-.1, 5.0, .02), lin(['#5a4a42', '#4f5a56', '#6a4a44'][(i+o) % 3]), 23) if (i+o) % 2 else M.box('plain', u0, 4.62, 0, u1, 4.72, .9, DGREY, 1)
                M.wallpoly('world', low.difference(unary_union(W)) if W else low, CLAD, PL, 0)
            for y in (1.4, 2.8, 4.2): pass
            M.box('plain', -L/2, 5.6, -.1, L/2, 5.85, .12, DGREY, 1, 'xXyYZ')
            if L < 7: M.quad('world', (-L/2, 5.85, 0), (L/2, 5.85, 0), (L/2, top, 0), (-L/2, top, 0), CLAD, PL); continue
            f0 = 5.85; tile = 28 if (o % 3) else 29; M.quad('facade', (-L/2, f0, -.25), (L/2, f0, -.25), (L/2, top, -.25), (-L/2, top, -.25), (1, 1, 1), tile, None, [(o, 2), (o+n, 2), (o+n, 5), (o, 5)])
            e = .85                                                                                 # white frame round the glass, floors behind it as thin slabs
            for q in ((-L/2, f0, -.25, L/2, f0+e, .30), (-L/2, top-e, -.25, L/2, top+.5, .30), (-L/2, f0+e, -.25, -L/2+e, top-e, .30), (L/2-e, f0+e, -.25, L/2, top-e, .30)): M.box('world', *q, CLAD, PL)
            for y in (f0+3.75, f0+7.45): M.box('plain', -L/2+e, y, -.25, L/2-e, y+.28, .02, lin('#d9d6cc'), 0, 'yYZ')
            for i in range(1, n*2): x = -L/2+L*i/(n*2); (abs(x) < L/2-e) and M.box('plain', x-.03, f0+e, -.25, x+.03, top-e, -.05, DGREY, 1, 'xXZ')
    M.flat('world', FP, H1+.02, (1, 1, 1), DK); M.cflat(FP, H1); M.cflat(FP, HC+.3)
    for q in polys(FP): c = list(q.exterior.coords); M.cface([(x, y, z) for (x, z), y in ((c[0], 0),)]*3) if False else None
    # two boxes one floor higher with white rims, as on the real roof
    for box_ in (FP.intersection(sbox(*P(233.0, -25), *P(251.0, -46))), FP.intersection(sbox(*P(251.0, -25), *P(303.5, -46.5))), FP.intersection(sbox(*P(288.6, -59.5), *P(308, -106.2)))):
        for p in polys(box_):
            p = p.buffer(-.35, join_style=2)
            for a, b in edges(p):
                L = math.dist(a, b); cx, cz = (a[0]+b[0])/2, (a[1]+b[1])/2; yaw = math.atan2(-(b[1]-a[1])/L, (b[0]-a[0])/L)+pi; n = max(1, round(L/3.2)); o = r.randrange(40)
                with M.push(cx, 0, cz, yaw): M.quad('facade', (-L/2, H1, 0), (L/2, H1, 0), (L/2, H2-.7, 0), (-L/2, H2-.7, 0), (1, 1, 1), 27, None, [(o, 2), (o+n, 2), (o+n, 3), (o, 3)]) if L > 3 else M.quad('world', (-L/2, H1, 0), (L/2, H1, 0), (L/2, H2-.7, 0), (-L/2, H2-.7, 0), CLAD, PL); M.box('world', -L/2-.3, H2-.7, -.5, L/2+.3, H2+.5, .32, CLAD, PL)
            M.flat('world', p, H2, (1., .95, .9), DK); M.cflat(p, H2); x0, z0, x1, z1 = p.bounds
            for k in range(int(p.area/26)):                                                              # planters and coolers
                x, z = r.uniform(x0+2, x1-2), r.uniform(z0+2, z1-2); w, d = r.choice(((3.2, .7), (.8, 2.8), (1.6, 1.1)))
                if not p.buffer(-1).contains(sbox(x-w/2, z-d/2, x+w/2, z+d/2)): continue
                if w == 1.6: M.box('plain', x-.8, H2, z-.55, x+.8, H2+1.15, z+.55, lin('#c3c7c6'), 1, 'xXYzZ')
                else: M.box('world', x-w/2, H2, z-d/2, x+w/2, H2+.5, z+d/2, lin('#d9d4c8'), CO, 'xXzZ'); M.box('world', x-w/2+.06, H2+.4, z-d/2+.06, x+w/2-.06, H2+.8, z+d/2-.06, lin('#e6ecd8'), 21, 'xXYzZ')
    sk = [P(277.2, -47.5), P(284.5, -47.5), P(281.5, -92), P(278.6, -92)]; q = Polygon(sk)                 # long skylight over the inner street, white strip beside it
    M.flat('plain', q, H1+.9, lin('#1f3a44'), 4); M.prism('world', q.buffer(.35, join_style=2).difference(q), H1, H1+1.0, CLAD, PL); n = 18
    for k in range(1, n): t = k/n; a, b = [tuple(sk[i][j]+(sk[m][j]-sk[i][j])*t for j in (0, 1)) for i, m in ((0, 3), (1, 2))]; M.box('plain', a[0], H1+.9, a[1]-.05, b[0], H1+1.0, a[1]+.05, lin('#e4e8e8'), 1, 'YzZ')
    for t in (.33, .67): a, b = [tuple(sk[i][j]+(sk[m][j]-sk[i][j])*t for j in (0, 1)) for i, m in ((0, 1), (3, 2))]; M.quad('plain', (b[0]-.05, H1+1.0, b[1]), (b[0]+.05, H1+1.0, b[1]), (a[0]+.05, H1+1.0, a[1]), (a[0]-.05, H1+1.0, a[1]), lin('#e4e8e8'), 1)
    M.flat('world', Polygon([P(285.2, -47), P(288.2, -47), P(288.2, -92), P(282.2, -92)]), H1+.05, lin('#d9d5ca'), CO)
def walkgraph():
    """aisles: points that see each other are linked"""
    pts = [(252.5, -21.6), (252.5, -24.6), (252.5, -28.6), (252.5, -32.2), (245.0, -32.4), (240.2, -36.4), (240.0, -43.6), (240.6, -46.4), (237.0, -49.6), (233.0, -52.1), (230.6, -52.1), (238.8, -55.4), (239.4, -58.4), (244.0, -56.0), (248.6, -55.6), (242.6, -62.0), (242.4, -68.0), (243.6, -71.0), (249.0, -46.2), (244.6, -46.0), (252.5, -43.2), (252.5, -49.4), (252.6, -40.2), (252.5, -52.2), (252.5, -55.6), (257.4, -46.4), (257.2, -55.4), (262.6, -46.4), (262.6, -55.2), (269.4, -46.6), (270.4, -52.6), (273.4, -59.2), (269.6, -41.0), (268.0, -38.6), (262.0, -36.6), (258.0, -31.8), (260.6, -31.6), (258.0, -37.0), (275.6, -37.8), (281.4, -38.0), (281.6, -42.6), (275.6, -47.2), (281.8, -51.6), (275.8, -56.6), (281.4, -60.4), (278.6, -62.0), (279.6, -68.0), (278.2, -71.0), (270.0, -55.2)]; ids = []
    for x, y in pts:
        X, Z = P(x, y); Y = 0. if HALL.buffer(.5).contains(Point(X, Z)) else M.gy(X, Z); ids.append(M.node(X, Y, Z))
    for i in range(len(pts)):
        for j in range(i):
            if math.dist(pts[i], pts[j]) < 8.6 and M.free((P(*pts[i])), (P(*pts[j]))): M.links.append([j, i])
    seen = {0}; todo = [0]
    while todo:
        k = todo.pop()
        for a, b in M.links:
            for p, q in ((a, b), (b, a)):
                if p == k and q not in seen: seen.add(q); todo.append(q)
    print('walk nodes', len(pts), 'links', len(M.links), 'not reached', [pts[i] for i in range(len(pts)) if i not in seen]); M.meta['entries'] = [dict(shop='market', node=0), dict(shop='market', node=10)]
# ------------------------------------------------------------------ lobby of the tower above: glass corner towards the plaza by Begin Road
LOBX, LOBZ = (4.5, 16.75), (38.75, 45.84)                                                 # entrance hall (model x, z); the lobby hall lies north of it under the podium
F0, DF = -.71, -.38; LH = 6.2                                                            # floor of the hall (just above the ground under the podium), entrance hall below it, ceiling height
def pool(room, lamps, T0, l, c=1.5, base=.5, y=0.):
    """floor with the light of the lamps baked in"""
    x0, z0, x1, z1 = room.bounds; nx, nz = int((x1-x0)/c)+1, int((z1-z0)/c)+1; f = lambda x, z: min(1.2, base+sum(k*math.exp(-((x-a)**2+(z-b)**2)/(q*q)) for a, b, k, q in lamps)); pts, col, idx = [], [], []
    for j in range(nz+1):
        for i in range(nx+1): pts.append((x0+i*c, y, z0+j*c)); col.append(sh(T0, f(x0+i*c, z0+j*c)))
    for j in range(nz):
        for i in range(nx):
            q = sbox(x0+i*c, z0+j*c, x0+i*c+c, z0+j*c+c); a = j*(nx+1)+i
            if room.buffer(1e-4).contains(q): idx += [(a, a+nx+1, a+nx+2), (a, a+nx+2, a+1)]
            else: [M.flat('world', p, y, sh(T0, f(x0+i*c+c/2, z0+j*c+c/2)), l) for p in polys(q.intersection(room), .02)]
    M.mesh('world', pts, idx, col, l)
def sofa(x, z, yaw, w, col, seats=2):
    with M.push(x, 0, z, yaw):
        M.bbox('plain', -w/2, .12, -.42, w/2, .42, .42, col, 0, .05); M.bbox('plain', -w/2, .42, -.46, w/2, .80, -.22, sh(col, .95), 0, .06); [M.bbox('plain', s_*(w/2-.1)-.1, .3, -.44, s_*(w/2-.1)+.1, .60, .42, sh(col, .9), 0, .05) for s_ in (-1, 1)]; M.box('plain', -w/2+.1, 0, -.34, w/2-.1, .12, .34, BLACK, 0, 'xXzZ')
        q = (w-.4)/seats; [M.bbox('plain', -w/2+.22+q*i, .42, -.22, -w/2+.18+q*(i+1), .50, .40, sh(col, 1.08), 0, .03) for i in range(seats)]; [M.spot('seat', -w/2+.2+q*(i+.5), 0, .04, 0) for i in range(seats)]; M.solid(-w/2, 0, -.46, w/2, .78, .42)
def indoor_tree(x, z, h, r, s=1.):
    with M.push(x, 0, z):
        M.lathe('world', 0, 0, 0, [(.42*s, 0), (.50*s, .62), (.46*s, .66), (.42*s, .60)], 14, lin('#e9e5dc'), CO, cap=False); M.lathe('world', 0, .54, 0, [(.45*s, 0), (0, .04)], 10, lin('#5a4a3a'), 7); [M.path('world', [(0, .5, 0), (.05*math.sin(a), h*.45, .05*math.cos(a)), (.22*math.sin(a), h*.8, .22*math.cos(a))], .035, lin('#b9a88c'), 22, 5) for a in (0, 2.1, 4.2)]
        for k in range(8): a = k*2.4; q = (.25+.35*((k*3) % 4)/3)*s; leaves(q*math.sin(a), h*(.72+.09*(k % 4)), q*math.cos(a), .5*s, .42*s, .5*s, 46, .17, VINE, r, .55)
        M.solid(-.45*s, 0, -.45*s, .45*s, .7, .45*s)
def lobby():
    M.group('lobby', indoor=.82, far=190., cast=False); r = random.Random(21); hall = sbox(-12, 16.2, 19.2, 37.2); front = Polygon([(LOBX[0], 37.2), (LOBX[1], 37.2), (LOBX[1], 45.55), (LOBX[0], 45.95)]); room = unary_union([hall, front]); BRZ, STO = lin('#5b4a3c'), (.80, .82, .86); WHT = lin('#f3f1ec')
    M.push(0, F0, 0)
    lines = [(-8.6, 24, 35.6), (-2.6, 24, 35.6), (3.4, 24, 35.6), (9.4, 24, 35.6), (15.4, 24, 35.6)]; lamps = [(x, z, .30, 2.3) for x, a, b in lines for z in np.arange(a+1, b, 3.)]+[(10.6, 41.8, .62, 4.2), (10.6, 45.2, .4, 3.4)]+[(x, 18.4, .42, 1.8) for x in np.arange(-4, 12, 3.)]
    pool(hall, lamps, (.86, .90, .97), 14); pool(Polygon([(LOBX[0], 38.75), (LOBX[1], 38.75), (LOBX[1], 45.55), (LOBX[0], 45.95)]), lamps, (.86, .90, .97), 14, y=DF); M.cflat(hall, 0.); M.cflat(sbox(LOBX[0], 38.75, LOBX[1], 46), DF); M.cface([(LOBX[0], DF, 38.75), (LOBX[1], DF, 38.75), (LOBX[1], 0, 37.2), (LOBX[0], 0, 37.2)])
    for k in range(3): z = 37.2+.516*k; h_ = DF/3; M.quad('world', (LOBX[0], h_*(k+1), z+.516), (LOBX[1], h_*(k+1), z+.516), (LOBX[1], h_*(k+1), z), (LOBX[0], h_*(k+1), z), (.72, .75, .80), 14) if k < 2 else M.quad('world', (LOBX[0], DF, 38.75), (LOBX[1], DF, 38.75), (LOBX[1], DF, z), (LOBX[0], DF, z), (.72, .75, .80), 14); M.quad('world', (LOBX[0], h_*(k+1), z), (LOBX[1], h_*(k+1), z), (LOBX[1], h_*k, z), (LOBX[0], h_*k, z), (.46, .47, .50), 14); M.quad('world', (LOBX[0], h_*k+.004, z), (LOBX[1], h_*k+.004, z), (LOBX[1], h_*k+.004, z-.05), (LOBX[0], h_*k+.004, z-.05), (3.4, 3.2, 3.), 27)
    for x in (LOBX[0]+.35, LOBX[1]-.35): M.path('plain', [(x, DF, 38.95), (x, DF+.92, 38.95), (x, .92, 37.05), (x, 0, 37.05)], .022, STEEL, 2, 6); M.solid(x-.03, DF, 37.0, x+.03, .95, 39.0)
    for a, b in (((4.62, 23.4), (4.62, 37.0)), ((16.6, 23.4), (16.6, 37.0)), ((-11.8, 23.4), (19.0, 23.4)), ((-11.8, 37.0), (4.5, 37.0)), ((-2.0, 23.4), (-2.0, 37.0))): q = LineString([a, b]).buffer(.07, cap_style=2).bounds; M.quad('world', (q[0], .012, q[3]), (q[2], .012, q[3]), (q[2], .012, q[1]), (q[0], .012, q[1]), (3.2, 3.0, 2.8), 27)
    # ceilings with light lines, timber fins over the way to the lifts
    M.flat('plain', hall, LH, WHT, 0, up=False); M.flat('plain', front.intersection(sbox(0, 38.75, 20, 50)), 8.5, WHT, 0, up=False); M.flat('plain', sbox(LOBX[0], 37.2, LOBX[1], 38.75), LH, WHT, 0, up=False)
    for x, a, b in lines: M.box('plain', x-.16, LH-.07, a, x+.16, LH, b, lin('#cfcac0'), 0, 'xXzZ'); M.box('glow', x-.10, LH-.075, a+.05, x+.10, LH-.06, b-.05, lin('#fff3e0'), 0, 'y')
    for k in range(17): z = 24.6+k*.68; M.box('world', 4.3, LH-.62, z, 8.6, LH-.34, z+.07, sh(WOOD, 1.15), VN, 'xXyzZ')
    for k in (0, 1): M.box('plain', 4.6+3.6*k, LH-.34, 24.4, 4.66+3.6*k, LH, 35.8, BLACK, 0, 'xXzZ')
    W = lambda x, z, yaw: M.push(x, 0, z, yaw)
    # north wall: six lifts in dark stone frames, timber slats at the sides
    with W(3.6, 16.2, 0):
        M.quad('world', (-9.6, 0, 0), (9.6, 0, 0), (9.6, LH, 0), (-9.6, LH, 0), STO, 4); M.solid(-15.6, 0, -.4, 15.6, LH, 0); M.box('glow', -9.4, LH-.16, .02, 9.4, LH-.10, .10, lin('#fff0d8'), 0, 'yZ')
        for i in range(6):
            x = -7.5+3*i; [M.box('world', *q, (9, 9, 9), 27, f) for q, f in (((x-.98, 0, 0, x-.68, 2.95, .10), 'xXZ'), ((x+.68, 0, 0, x+.98, 2.95, .10), 'xXZ'), ((x-.68, 2.38, 0, x+.68, 2.95, .10), 'yZ'), ((x-.98, 2.95, 0, x+.98, 3.0, .10), 'YZ'))]
            M.quad('world', (x-.68, 0, .015), (x-.01, 0, .015), (x-.01, 2.38, .015), (x-.68, 2.38, .015), STEELW, 26); M.quad('world', (x+.01, 0, .015), (x+.68, 0, .015), (x+.68, 2.38, .015), (x+.01, 2.38, .015), STEELW, 26); M.quad('plain', (x-.01, 0, .012), (x+.01, 0, .012), (x+.01, 2.38, .012), (x-.01, 2.38, .012), BLACK, 0)
            M.box('plain', x-.26, 2.58, .10, x+.26, 2.76, .112, BLACK, 1, 'xXyYZ'); M.quad('glow', (x-.10, 2.62, .114), (x+.10, 2.62, .114), (x+.10, 2.72, .114), (x-.10, 2.72, .114), lin('#ffc46a'), 0); i < 5 and (M.box('plain', x+1.44, 1.0, 0, x+1.56, 1.32, .02, STEEL, 1, 'xXyYZ'), M.lathe('glow', x+1.5, 1.2, .021, [(0, 0), (0, 0)], 3, lin('#ffffff'), 0) if False else None); M.spot('lift', x, 0, .75, pi)
        for sg in (-1, 1):
            x0, x1 = sorted((sg*9.6, sg*15.6)); M.quad('plain', (x0, 0, .0), (x1, 0, .0), (x1, LH, .0), (x0, LH, .0), lin('#2b2420'), 0)
            for k in range(21): x = x0+.14+k*.286; M.box('world', x-.055, .12, 0, x+.055, LH-.1, .07, sh(WOOD, r.uniform(.95, 1.2)), VN, 'xXZ')
    # speed gates and glass rail in front of the lifts
    xs = [0.0, 1.15, 2.3, 3.45, 4.6, 5.75, 7.1]
    for i, x in enumerate(xs):
        with W(x, 21.8, 0): M.bbox('plain', -.10, 0, -.75, .10, .98, .75, lin('#c9cdcd'), 1, .02); M.box('plain', -.11, .98, -.76, .11, 1.01, .76, BLACK, 1); M.box('glow', -.03, 1.012, .45, .03, 1.016, .62, lin('#6fd48c' if i else '#e05a4a'), 0, 'Y'); M.solid(-.11, 0, -.76, .11, 1.0, .76)
        if i < 6:
            w = xs[i+1]-x-.2
            for sg in (-1, 1):
                a = x+.10 if sg > 0 else xs[i+1]-.10; b = a+sg*(w/2-.02)
                if i < 5: M.box('glass', min(a, b), .25, 21.79, max(a, b), 1.45, 21.81, lin('#d9ecec'), 0, 'zZ')
                else: M.box('glass', a-.005, .25, 21.3, a+.005, 1.45, 21.78, lin('#d9ecec'), 0, 'xX')
            if i < 5: M.solid(x+.1, 0, 21.7, xs[i+1]-.1, 1.4, 21.9)
    for a, b in ((-12, -.1), (7.2, 19.2)):
        n = round((b-a)/1.6); M.box('glass', a, .08, 21.79, b, 1.08, 21.81, lin('#d9ecec'), 0, 'zZ'); M.box('plain', a, 1.08, 21.77, b, 1.12, 21.83, STEEL, 1); [M.box('plain', x-.02, 0, 21.77, x+.02, 1.08, 21.83, STEEL, 1, 'xXzZ') for x in np.linspace(a+.02, b-.02, n+1)]; M.solid(a, 0, 21.72, b, 1.12, 21.88)
    # west wall: bronze fins in a wave, reception desk in front of it
    with W(-12, 26.7, pi/2):
        M.quad('plain', (-10.5, 0, 0), (10.5, 0, 0), (10.5, LH, 0), (-10.5, LH, 0), lin('#3a3029'), 1); M.solid(-10.5, 0, -.4, 10.5, LH, 0)
        for k in range(46): x = -10.2+k*.452; d = .06+.26*(.5+.5*math.sin(k*.33))*(.6+.4*math.sin(k*.11+1)); M.box('plain', x-.05, .35, 0, x+.05, LH-.3, d, mix(BRZ, lin('#b08a5a'), .5+.5*math.sin(k*.33)), 2 if False else 1, 'xXyYZ')
        M.box('glow', -10.3, .10, .02, 10.3, .16, .06, lin('#ffdca8'), 0, 'YZ'); M.box('plain', -2.7, 3.15, .30, 2.7, 4.35, .40, lin('#241d19'), 1); p = M.pt((0, 3.75, .41)); M.meta.setdefault('signs', []).append(dict(shop='lobby', x=round(p[0], 3), y=round(p[1], 3), z=round(p[2], 3), yaw=round(M.yaw, 4), w=4.9, h=.86, bg='#241d19', fg='#ead9b4'))
    with W(-6.6, 28.4, pi/2):
        M.box('plain', -3.9, .10, -.36, 3.9, 1.04, .30, lin('#efece6'), 1, 'xXzZ'); M.box('plain', -3.86, 0, -.32, 3.86, .10, .24, BLACK, 0, 'xXzZ'); M.box('glow', -3.8, .055, .245, 3.8, .085, .25, lin('#ffe2b4'), 0, 'Z'); M.box('plain', -4.0, 1.04, -.42, 4.0, 1.10, .42, lin('#f7f5f0'), 4); M.box('world', -2.3, .18, .30, 2.3, .96, .34, sh(WOOD, 1.2), VN, 'xXyYZ'); M.box('plain', -3.7, .70, -.95, 3.7, .74, -.36, lin('#d9d4c8'), 1)
        for x in (-2.4, 0., 2.4): M.box('plain', x-.30, .86, -.60, x+.30, 1.22, -.57, BLACK, 1); M.quad('glow', (x+.27, .89, -.605), (x-.27, .89, -.605), (x-.27, 1.19, -.605), (x+.27, 1.19, -.605), lin('#7fa6bc'), 0); M.box('plain', x-.03, .74, -.60, x+.03, .88, -.57, BLACK, 1, 'xXzZ'); M.box('plain', x-.22, .74, -.86, x+.22, .755, -.72, lin('#e9e7e2'), 0, 'xXYzZ')
        for x in (-2.4, 2.4): M.bbox('plain', x-.25, .44, -1.55, x+.25, .52, -1.05, BLACK, 0, .02); M.bbox('plain', x-.23, .58, -1.60, x+.23, 1.08, -1.54, BLACK, 0, .02); M.lathe('plain', x, 0, -1.3, [(.28, 0), (.05, .06), (.03, .44)], 8, STEEL, 1, cap=False)
        [M.spot('keeper', x, 0, -1.02, 0, shop='lobby') for x in (-2.4, 2.4)]; [M.spot('counter', x, 0, .85, pi, shop='lobby') for x in (-2.4, 0, 2.4)]; M.solid(-4., 0, -.95, 4., 1.1, .42); M.lathe('plain', 3.5, 1.10, 0, [(.07, 0), (.11, .16), (.05, .30), (.07, .34)], 10, lin('#35505a'), 4); leaves(3.5, 1.62, 0, .24, .26, .24, 40, .11, VINE, r, .3)
    # south wall of the hall and the reveals of the passage
    with W(-3.75, 37.2, pi): M.quad('world', (-8.25, 0, 0), (8.25, 0, 0), (8.25, LH, 0), (-8.25, LH, 0), STO, 4); M.solid(-8.25, 0, -.4, 8.25, LH, 0); [picture(M, x, 2.3, 2.2, 1.6, .03, 'art', r, BLACK) for x in (-4.6, 0, 4.6)]; bench(M, -2.3, .55, 0, 2.2, back=False); bench(M, 2.3, .55, 0, 2.2, back=False)
    with W(17.98, 37.2, pi): M.quad('world', (-1.22, 0, 0), (1.23, 0, 0), (1.23, LH, 0), (-1.22, LH, 0), STO, 4); M.solid(-1.22, 0, -1.4, 1.23, LH, 0)
    M.quad('world', (LOBX[0], DF, 45.95), (LOBX[0], DF, 37.2), (LOBX[0], 8.6, 37.2), (LOBX[0], 8.6, 45.95), STO, 4); M.quad('world', (LOBX[1], DF, 37.2), (LOBX[1], DF, 38.75), (LOBX[1], LH, 38.75), (LOBX[1], LH, 37.2), STO, 4); M.quad('world', (LOBX[0], LH, 38.75), (LOBX[1], LH, 38.75), (LOBX[1], 8.6, 38.75), (LOBX[0], 8.6, 38.75), WHT, PL); M.solid(LOBX[0]-.4, DF, 37.2, LOBX[0], 8.6, 46)
    # east wall: planted wall with a long stone bench
    with W(19.2, 26.7, -pi/2):
        M.quad('world', (-10.5, 0, 0), (10.5, 0, 0), (10.5, LH, 0), (-10.5, LH, 0), STO, 4); M.solid(-10.5, 0, -.4, 10.5, LH, 0); x0, x1 = -9.6, 4.2; M.quad('plain', (x0, .9, .02), (x1, .9, .02), (x1, 5.5, .02), (x0, 5.5, .02), lin('#26331f'), 0); [M.box('world', *q, sh(WOOD, 1.1), VN) for q in ((x0-.12, .78, 0, x1+.12, .9, .22), (x0-.12, 5.5, 0, x1+.12, 5.62, .22), (x0-.12, .9, 0, x0, 5.5, .22), (x1, .9, 0, x1+.12, 5.5, .22))]
        n = 1050; G = [lin(c) for c in ('#3f6e2e', '#5a8f3a', '#2f5a34', '#7aa84c', '#4a7f48', '#8fae5a')]
        for i in range(n):
            x, y = r.uniform(x0+.1, x1-.1), r.uniform(1.0, 5.45); k = int(3+2.2*math.sin(x*.8+y*.7)+1.6*math.sin(y*1.9-x*.5)) % 6; q = r.uniform(.12, .24); a = r.uniform(-.7, .7); z = .05+r.random()*.14; tx, ty = math.sin(a), -math.cos(a); nx, ny = -ty*q*.38, tx*q*.38; c = sh(G[k], r.uniform(.75, 1.2)); M.poly3('plain', [(x, y, z), (x+tx*q*.5+nx, y+ty*q*.5+ny, z+.07), (x+tx*q, y+ty*q, z+.02), (x+tx*q*.5-nx, y+ty*q*.5-ny, z+.07)][::-1], c, 0)
        M.box('world', x0, .0, .1, x1, .42, .62, lin('#e9e5dc'), CO, 'xXYZ'); M.solid(x0, 0, 0, x1, .44, .62); [M.spot('seat', x, 0, .42, 0) for x in (-8, -5.6, -3.2, -.8, 1.6)]
    # seating
    for cx, cz, c1, c2 in ((14.4, 27.0, lin('#8c8f8c'), lin('#c08a4e')), (14.6, 33.2, lin('#5f7480'), lin('#d9d2c4'))):
        with W(cx, cz, 0): M.box('plain', -2.5, 0, -1.9, 2.5, .014, 1.9, lin('#b7ada0'), 0, 'xXYzZ'); [M.quad('plain', (-2.4, .018, z_), (2.4, .018, z_), (2.4, .018, z_-.05), (-2.4, .018, z_-.05), lin('#8f8478'), 0) for z_ in np.arange(-1.75, 1.85, .25)]; sofa(0, -1.45, 0, 2.6, c1, 3); sofa(0, 1.45, pi, 2.6, c1, 3); chair(M, -2.05, 0, pi/2, 'arm', c2); M.lathe('plain', -.4, 0, 0, [(.42, 0), (.42, .34), (.40, .36)], 18, lin('#ece8df'), 4); M.lathe('plain', .45, 0, .1, [(.30, 0), (.30, .26), (.28, .28)], 16, BRZ, 1); M.solid(-.8, 0, -.4, .75, .36, .42); M.box('plain', -.5, .36, -.1, -.25, .375, .1, lin('#c8694a'), 0, 'xXYzZ')
    indoor_tree(17.9, 36.0, 3.4, r, 1.1); indoor_tree(-10.7, 35.7, 3.2, r, 1.); indoor_tree(5.6, 36.1, 3.0, r, .9)
    # ring lamps in the high entrance
    for R_, y, dx, dz in ((2.3, 6.9, 0, 0), (1.65, 6.05, .5, -.2), (1.05, 5.3, -.3, .25)):
        with W(10.6+dx, 42.0+dz, 0): M.lathe('plain', 0, y, 0, [(R_-.02, 0), (R_+.05, 0), (R_+.05, .12), (R_-.02, .12)], 40, BRASS, 1, cap=False); M.lathe('glow', 0, y-.004, 0, [(R_-.02, 0), (R_+.045, 0)][::-1], 40, lin('#ffedd0'), 0, cap=False); M.lathe('glow', 0, y+.01, 0, [(R_-.024, .1), (R_-.024, 0)], 40, lin('#ffedd0'), 0, cap=False); [M.tube('plain', (R_*math.sin(a), y+.12, R_*math.cos(a)), (R_*.3*math.sin(a), 8.5, R_*.3*math.cos(a)), .008, BLACK, 0, 3) for a in (0, 2.1, 4.2)]
    # guard next to the entrance, screens
    M.spot('guard', 6.0, DF, 42.6, pi/2, shop='lobby')
    with M.push(5.0, DF, 40.9, pi/2): M.box('plain', -.42, .0, -.12, .42, .06, .12, BLACK, 0); M.box('plain', -.38, .06, -.04, .38, 2.0, .04, BLACK, 1); M.quad('glow', (-.34, .5, .041), (.34, .5, .041), (.34, 1.92, .041), (-.34, 1.92, .041), lin('#53707f'), 0); [M.quad('glow', (-.28, 1.70-.16*k, .043), (.28-.12*(k % 3), 1.70-.16*k, .043), (.28-.12*(k % 3), 1.76-.16*k, .043), (-.28, 1.76-.16*k, .043), lin('#dfe9ec'), 0) for k in range(7)]; M.solid(-.42, 0, -.12, .42, 2, .12)
    M.group('lobby_front', far=420.)
    # glass front: mullions, panes, parked sliding leaves, canopy
    def glazed(L, open_, hs, xs_):
        for x in xs_: M.box('plain', x-.045, 0, -.16, x+.045, 8.95, .02, DGREY, 1, 'xXzZ')
        for i, (a, b) in enumerate(zip(xs_, xs_[1:])):
            dr_ = open_ and a > -1.6 and b < 1.6
            for y0, y1 in zip(hs, hs[1:]):
                if dr_ and y0 < 3: continue
                M.box('glass', a+.045, y0+.03, -.08, b-.045, y1-.03, -.06, lin('#dcebee'), 0, 'zZ')
            for y in hs[0 if not dr_ else 1:]: M.box('plain', a+.045, y-.05, -.14, b-.045, y+.05, 0, DGREY, 1, 'yYzZ')
            if not dr_: M.box('world', a, -1.1, -.14, b, hs[0]-.05, .02, lin('#b9b2a6'), CO, 'YzZ'); M.solid(a, -1.1, -.2, b, 9, .05)
    with M.push(10.64, DF, 45.84, .0317):
        glazed(12.6, True, [.36, 3.05, 6.1, 8.90], [-6.0, -3.75, -1.5, 1.5, 3.75, 6.0])
        for s_ in (-1, 1): x0, x1 = sorted((s_*1.42, s_*2.62)); M.box('glass', x0+.04, .05, -.24, x1-.04, 2.96, -.22, lin('#dcebee'), 0, 'zZ'); [M.box('plain', *q, DGREY, 1) for q in ((x0, .02, -.25, x1, .07, -.21), (x0, 2.94, -.25, x1, 3.0, -.21), (x0, .07, -.25, x0+.05, 2.94, -.21), (x1-.05, .07, -.25, x1, 2.94, -.21))]
        M.box('plain', -2.6, 3.22, .02, 2.6, 3.36, 2.3, lin('#e9e7e1'), 1); [M.box('glow', x-.07, 3.212, 1.1, x+.07, 3.218, 1.24, lin('#fff0d8'), 0, 'y') for x in (-1.8, -.6, .6, 1.8)]; [M.tube('plain', (x, 3.36, 2.1), (x, 5.0, .02), .018, STEEL, 2, 5) for x in (-2.4, 2.4)]
        M.box('plain', -2.3, 3.62, .03, 2.3, 4.42, .12, lin('#241d19'), 1); p = M.pt((0, 4.02, .13)); M.meta['signs'].append(dict(shop='lobby', x=round(p[0], 3), y=round(p[1], 3), z=round(p[2], 3), yaw=round(M.yaw, 4), w=4.2, h=.62, bg='#241d19', fg='#ead9b4'))
        # ramp between planted troughs, broad enough for a crowd
        RL = 3.9; q = [M.pt((x, 0, RL)) for x in (-1.7, 1.7)]; g = [M.gy(a[0], a[2])-F0-DF+.012 for a in q]; M.quad('world', (-1.7, g[0], RL), (1.7, g[1], RL), (1.7, 0, 0), (-1.7, 0, 0), (.88, .93, 1.), 2); M.quad('world', (-1.5, 0, .0), (1.5, 0, .0), (1.5, 0, -.5), (-1.5, 0, -.5), (9, 9, 9), 27)
        M.cface([(-1.8, g[0], RL), (1.8, g[1], RL), (1.8, 0, 0), (-1.8, 0, 0)]); M.cface([(-1.8, 0, 0), (1.8, 0, 0), (1.8, 0, -.6), (-1.8, 0, -.6)]); M.cface([(-1.8, g[0]-.012, RL+1.2), (1.8, g[1]-.012, RL+1.2), (1.8, g[1], RL), (-1.8, g[0], RL)])
        for s_ in (-1, 1):
            x0, x1 = sorted((s_*1.7, s_*2.9)); M.box('world', x0, -1.2, .04, x1, .34, RL-.2, lin('#d8d2c6'), CO, 'xXYZ'); M.box('world', x0+.1, .30, .14, x1-.1, .36, RL-.3, lin('#5a4a3a'), 7, 'Y'); M.solid(x0, -1.2, 0, x1, .5, RL-.2); [leaves((x0+x1)/2+r.uniform(-.25, .25), .62, .45+.52*k, .48, .34, .40, 44, .15, VINE, r, .25) for k in range(7)]; M.tube('plain', (s_*1.62, .90, .1), (s_*1.62, g[0 if s_ < 0 else 1]+.9, RL-.2), .022, STEEL, 2, 6); [M.tube('plain', (s_*1.62, (g[0 if s_ < 0 else 1])*t, .1+(RL-.3)*t), (s_*1.62, .9+(g[0 if s_ < 0 else 1])*t, .1+(RL-.3)*t), .018, STEEL, 2, 5) for t in (0, .33, .66, 1)]
        M.spot('door', 0, 0, .2, 0, shop='lobby')
    with M.push(16.9, DF, 42.2, pi/2): glazed(6.9, False, [.36, 3.05, 6.1, 8.90], [-3.4, -1.15, 1.1, 3.4])
    # walk graph
    pts = [(10.9, 52.4), (10.8, 48.6), (10.64, 45.6), (10.62, 42.0), (10.4, 38.95), (10.2, 36.8), (8.6, 33.0), (3.0, 30.0), (-4.6, 28.4), (9.6, 29.4), (6.42, 24.4), (6.42, 19.9), (2.4, 18.6), (-1.6, 18.6), (10.6, 18.6), (11.4, 30.2), (-3.4, 34.6)]; ids = []
    for x, z in pts: ids.append(M.node(x, 0 if z < 37.3 else DF if z < 46 else M.gy(x, z)-F0+(.18 if z < 49 else 0), z))
    for i in range(len(pts)):
        for j in range(i):
            if math.dist(pts[i], pts[j]) < 9 and M.free(pts[i], pts[j]): M.links.append([ids[j], ids[i]])
    seen = {ids[0]}; more = True
    while more: more = [q for a, b in M.links for p, q in ((a, b), (b, a)) if p in seen and q not in seen]; seen.update(more)
    print('lobby nodes', len(ids), 'not reached', [pts[i-ids[0]] for i in ids if i not in seen]); M.meta['entries'].append(dict(shop='lobby', node=ids[0]))
    b = hall.bounds; M.zone('tower_lobby', b[0], -.3, b[1], b[2], LH, b[3], True, sound='lobby'); M.zone('tower_lobby_front', LOBX[0], DF-.3, 37.2, LOBX[1], 9.2, 45.7, True, sound='lobby'); k = [s_ for s_ in M.spots if s_['kind'] == 'keeper' and s_.get('shop') == 'lobby'][0]
    M.meta['shops'].append(dict(id='lobby', he='מגדלי שרונה', en='Sarona Towers', kind='lobby', level=0, keeper=[k['x'], k['y'], k['z'], k['yaw']], door=[10.64, round(F0+DF, 2), 45.84], box=[-12, round(F0, 2), 16.2, 19.2, round(F0+LH, 2), 45.9])); M.pop()
if __name__ == '__main__':
    for g in ('wn', 'ws', 'en', 'es', 'wi', 'ei'): M.group('stalls_'+g, indoor=.98, far=300., cast=False)
    hall(); stalls(); M.meta.setdefault('shops', []).insert(0, dict(id='market', he='שרונה מרקט', en='Sarona Market', kind='market', level=0, keeper=None, door=[round(v, 2) for v in (*P(252.5, -25.2)[:1], 0, P(0, -25.2)[1])], box=[round(v, 2) for v in (HALL.bounds[0], 0, HALL.bounds[1], HALL.bounds[2], HC, HALL.bounds[3])]))
    b = HALL.bounds; M.zone('sarona_market', b[0], -.3, b[1], b[2], HC, b[3], True, sound='market'); entrance(252.5, -25.25, pi, 9.0, True); entrance(233.75, -52.1, -pi/2, 8.6, False); podium(); walkgraph(); lobby(); c = {}
    for (g, k), q in M.parts.items(): c[g] = c.get(g, 0)+len(q.I)//3
    print(c); M.write(); index_add('sarona_market'); print('%.1f s' % (time.time()-_t0))
