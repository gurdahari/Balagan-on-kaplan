"""Habima Square: paving, sunken garden, pool, stairs to the car park, pergolas, planters, lights, sculpture, kiosk.   python3 habima_square.py [out]
Everything stands where our own trace of the 2026 aerial photo has it (tools/map/trace/habima.json); the sculpture is an original design for this game.
Heights follow the game's ground (terrain + 0.14). Map metres; the grid of the paving is that of the concert hall (a east along its front, b north)."""
from habima_kit import *
from terrain import T
import shapely.prepared, shapely.ops
H0 = 1.30; OG = (-630.2, 33.3); AG = rad(-13.308); CA, SA = cos(AG), sin(AG)
TR = json.load(open(os.path.join(HERE, '..', 'map', 'trace', 'habima.json')))
def gnd(x, y): return T(x, y)+.14-H0
def ab(x, y): dx, dy = x-OG[0], y-OG[1]; return dx*CA+dy*SA, -dx*SA+dy*CA
def xy(a, b): return OG[0]+a*CA-b*SA, OG[1]+a*SA+b*CA
def P_(r): p = Polygon([q[:2] for q in r]); return p if p.is_valid else p.buffer(0)
LOW = {k: [o for o in TR['low'] if o['k'] == k] for k in ('garden', 'pool', 'ramp')}
GO = P_(LOW['garden'][0]['r']); POOL = P_(LOW['pool'][0]['r']); STAIRS = [P_(o['r']) for o in LOW['ramp'] if o.get('stairs')]; RAMPS = [o for o in LOW['ramp'] if not o.get('stairs') and -600 < o['r'][0][0] < -550]
SOL = lambda k: [P_(o['r']) for o in TR['solid'] if o['k'] == k]
BOARD = [srgb(c) for c in ('#a69b86', '#9b907b', '#b0a48f', '#a09786', '#938b7c', '#aa9c81')]; EDGE = plain(0, srgb('#6d6053')); WSTEEL = plain(1, srgb('#e6e5e0')); CONCP = world(9, (178, 176, 168)); CORTEN = [plain(0, srgb(c)) for c in ('#6e3a22', '#7a4227', '#64351f', '#83492b')]; DSTEEL = plain(1, srgb('#33383b')); GREENG = glass((150, 196, 184))
def vary(c, k): return tuple(v*k for v in c)
RAILM = plain(1, srgb('#aeb2b4')); LINEW = glow((255, 206, 140)); SOFTW = glow((190, 140, 84)); LIGHTS = []
def pool_of_light(x, y, h, r, c=(196, 168, 122)):
    """entry for the light map of the streets: middle in map metres, height of the lamp, reach, colour 0..255"""
    LIGHTS.append((x, y, h, r, c))
def slab_mat(r, k=1.):
    c = srgb('#d2c7b1') if r.random() < .5 else srgb('#cbc0a9') if r.random() < .6 else srgb('#d9d0bd') if r.random() < .7 else srgb('#c6b99f'); t = r.uniform(.95, 1.04)*k; return world(9, tuple(min(255, v*t*1.36) for v in c))
def paved():
    st = max((P_(o['r']) for o in TR['area'] if o['k'] == 'stone' and P_(o['r']).contains(Point(-600, 0))), key=lambda p: p.area); i0 = [i for i, o in enumerate(TR['area']) if o['k'] == 'stone' and P_(o['r']).equals(st)][0]
    zst = TR['area'][i0].get('z', 0); no = unary_union([P_(o['r']).buffer(.02) for i, o in enumerate(TR['area']) if o['k'] not in ('stone', 'wood') and P_(o['r']).intersects(st)]+[GO, POOL.buffer(.42)]+STAIRS+[P_(o['r']).buffer(.25) for o in LOW['ramp']]); win = Polygon([(-706, -31), (-706, -66), (-655, -95), (-590, -125), (-548, -100), (-548, 40), (-640, 60), (-641, 24), (-655, -38), (-664, -45), (-690, -46)])
    hall = Polygon([xy(1.3, 0), xy(73.7, -2.2), xy(73.7, 22), xy(80, 90), xy(0, 90)]); theatre = Polygon([(-705.5, -28.3), (-693, -41.5), (-684, -44), (-672, -42), (-664, -39.5), (-655.2, -40.6), (-639.3, 24), (-642, 30), (-689, 40)])
    return st.intersection(win).difference(no).difference(hall).difference(theatre.buffer(.25))
def terrain_cells(b):
    """triangles of the terrain grid that touch a box: inside one of them the ground is a plane"""
    C = 32.; i0, j0 = int((b[0]+1440)//C), int((b[1]+960)//C); i1, j1 = int((b[2]+1440)//C), int((b[3]+960)//C)
    for i in range(i0, i1+1):
        for j in range(j0, j1+1): x, y = -1440+C*i, -960+C*j; yield Polygon([(x, y), (x+C, y), (x, y+C)]); yield Polygon([(x+C, y), (x+C, y+C), (x, y+C)])
def paving(m):
    """large limestone slabs in rows, joints, pale lines every 9.17 m that continue the columns of the concert hall"""
    g = m.group('paving', far=230, cast=False); P = paved(); pp = shapely.prepared.prep(P); pin = shapely.prepared.prep(P.buffer(-.02)); r = random.Random(4); LW, SW_, L0 = .30, .765, 9.17; zo = .030; LINEM = world(9, tuple(min(255, v*1.32) for v in srgb('#ece4d2')))
    def cell(gr, a0, b0, a1, b1, mat, z):
        q = [xy(a0, b0), xy(a1, b0), xy(a1, b1), xy(a0, b1)]; p = Polygon(q)
        if pp.contains(p): gr.quad(mat, *[(*c, gnd(*c)+z) for c in q], (0, 0, 1)); return True
        if pp.intersects(p):
            for c in polys(P.intersection(p), .02): v, t = triangulate(c); gr.mesh(mat, [(a[0], a[1], gnd(a[0], a[1])+z) for a in v], (0, 0, 1), [tuple(int(i) for i in k) for k in t])
        return False
    for t in terrain_cells(P.bounds):                         # the bed under the slabs shows as the joints between them
        for c in polys(P.intersection(t), .02): v, k = triangulate(c); g.mesh(plain(0, srgb('#9b8f7a')), [(a[0], a[1], gnd(a[0], a[1])+zo-.014) for a in v], (0, 0, 1), [tuple(int(i) for i in q) for q in k])
    J = .009
    for ia in range(-9, 10):
        A0 = 4.5+L0*ia; cell_a = (A0+LW/2, A0+L0-LW/2)
        for jb in range(-16, 5):
            B0 = -1.0+L0*jb; q = Polygon([xy(A0, B0), xy(A0+L0, B0), xy(A0+L0, B0+L0), xy(A0, B0+L0)])
            if not pp.intersects(q): continue
            n = 4                                             # pale lines in both directions
            for k in range(n): cell(g, A0-LW/2, B0+LW/2+(L0-LW)*k/n, A0+LW/2, B0+LW/2+(L0-LW)*(k+1)/n, LINEM.k(r.uniform(.95, 1.02)), zo)
            for k in range(n): cell(g, A0+LW/2+(L0-LW)*k/n, B0-LW/2, A0+LW/2+(L0-LW)*(k+1)/n, B0+LW/2, LINEM.k(r.uniform(.95, 1.02)), zo)
            cell(g, A0-LW/2, B0-LW/2, A0+LW/2, B0+LW/2, LINEM.k(.97), zo)
            rows = 11; hb = (L0-LW)/rows
            for i in range(rows):
                b0 = B0+LW/2+hb*i; x = cell_a[0]; off = [0, .62, .31][i % 3]; w = [1.72, 1.48, 1.60][(i+ia+jb) % 3]; cuts_ = [cell_a[0]]; c = cell_a[0]+w-off
                while c < cell_a[1]-.35: cuts_.append(c); c += w*(1 if r.random() < .8 else .72)
                cuts_.append(cell_a[1])
                for a0, a1 in zip(cuts_[:-1], cuts_[1:]):
                    cell(g, a0+J, b0+J, a1-J, b0+hb-J, slab_mat(r), zo)
    m.cflat(P.simplify(.05), 0, skew=lambda x, y: gnd(x, y)+zo)
def boards(g, m, p, q, w, z, n, r, thick=.05, face=None, solid=False):
    """timber deck strip along p -> q, w wide to the left, n boards; z = height above the ground"""
    L = hypot(q[0]-p[0], q[1]-p[1]); t = ((q[0]-p[0])/L, (q[1]-p[1])/L); nn = (-t[1], t[0]); X = lambda s, d: (p[0]+t[0]*s+nn[0]*d, p[1]+t[1]*s+nn[1]*d); h = w/n
    N = max(1, round(L/3.))
    for j in range(N): Q = [X(L*j/N, 0), X(L*(j+1)/N, 0), X(L*(j+1)/N, w), X(L*j/N, w)]; g.quad(EDGE.k(.8), *[(*a, gnd(*a)+z-.022) for a in Q], (0, 0, 1))
    for i in range(n):
        s = 0.; step = r.uniform(1.6, 3.)
        while s < L-.01:
            e = min(L, s+step); e = L if L-e < .5 else e; c = plain(0, vary(r.choice(BOARD), r.uniform(.86, 1.1))); Q = [X(s+.003, h*i+.004), X(e-.003, h*i+.004), X(e-.003, h*(i+1)-.004), X(s+.003, h*(i+1)-.004)]; g.quad(c, *[(*a, gnd(*a)+z) for a in Q], (0, 0, 1)); s = e; step = r.uniform(2., 3.4)
    for d, sg in ((0, 1), (w, -1)):
        for j in range(N): a, b = X(L*j/N, d), X(L*(j+1)/N, d); Q = [(*a, gnd(*a)+z-thick), (*b, gnd(*b)+z-thick), (*b, gnd(*b)+z-.004), (*a, gnd(*a)+z-.004)]; g.quad(EDGE.k(1.6), *(Q if sg > 0 else Q[::-1]))
def riser(g, r, a, b, top):
    """three boards on edge under the front of a seat"""
    L = hypot(b[0]-a[0], b[1]-a[1]); n = max(1, round(L/2.9)); nx, ny = (b[1]-a[1])/L*.02, -(b[0]-a[0])/L*.02
    for q in range(3):
        o = .5*(q % 2)
        for j in range(n+q % 2):
            p, e = lerp(a, b, max(0, (j-o)/n)), lerp(a, b, min(1, (j+1-o)/n)); g.quad(plain(0, vary(r.choice(BOARD), r.uniform(.70, .86))), (*e, top(e)-.36+.12*q), (*p, top(p)-.36+.12*q), (*p, top(p)-.36+.12*q+.113), (*e, top(e)-.36+.12*q+.113))
    for j in range(n): p, e = lerp(a, b, j/n), lerp(a, b, (j+1)/n); g.quad(EDGE.k(.7), (e[0]+nx, e[1]+ny, top(e)-.38), (p[0]+nx, p[1]+ny, top(p)-.38), (p[0]+nx, p[1]+ny, top(p)), (e[0]+nx, e[1]+ny, top(e)))
TREES = []
def small_tree(m, g, x, y, z, s, r):
    """young round evergreen, 4.5 to 5 m: bent stem, a few branches, crown of leaf tufts around dark cores; every tuft is lit like the round crown it belongs to"""
    bark = world(22, (196, 184, 168)); h0 = 1.95*s; dx, dy = r.uniform(-.14, .14), r.uniform(-.14, .14); top = (x+dx, y+dy, z+h0+.35); g.pipe(bark, [(x, y, z-.05), (x+dx*.3, y+dy*.3, z+h0*.5), top], .085*s, 8, r2=.05*s); g.cyl(bark, x, y, z-.02, .13*s, .12, 9, r2=.09*s, top=False); m.cprism(circle(x, y, .12, 6), z, z+2.)
    B = [(x+dx, y+dy, z+h0+1.35*s, 1.12*s, 1.05*s)]
    for i in range(5): a = 2*pi*i/5+r.uniform(-.4, .4); q = r.uniform(.52, .78)*s; e = r.uniform(.75, 1.75)*s; B.append((x+dx+q*cos(a), y+dy+q*sin(a), z+h0+e, r.uniform(.66, .86)*s, r.uniform(.60, .80)*s)); g.pipe(bark, [(x+dx*.8, y+dy*.8, z+h0*.86), (x+dx+q*.45*cos(a), y+dy+q*.45*sin(a), z+h0+e*.45), (x+dx+q*cos(a), y+dy+q*sin(a), z+h0+e*.9)], .034*s, 5, r2=.016)
    base = r.choice(['#43582a', '#3c5327', '#4b6130', '#465a2f']); col = np.array(srgb(base), float); lo, hi = z+h0, z+h0+2.6*s
    for bx, by, bz, R, H_ in B: g.ball(plain(0, tuple(col*.42)), bx, by, bz, R*.74, 9, H_*.74)
    n = 460
    for i in range(n):
        bx, by, bz, R, H_ = B[0] if r.random() < .34 else r.choice(B[1:]); u, t = r.uniform(-.85, 1), r.uniform(0, 2*pi); c = math.sqrt(1-u*u); d = (c*cos(t), c*sin(t), u); f = r.uniform(.80, 1.06); p = (bx+d[0]*R*f, by+d[1]*R*f, bz+d[2]*H_*f)
        if any(((p[0]-a)/k)**2+((p[1]-b)/k)**2+((p[2]-e)/w)**2 < .52 for a, b, e, k, w in B): continue
        q = Frame(p, math.atan2(d[1], d[0])+r.uniform(-.7, .7), max(-1.2, min(1.35, math.asin(max(-1, min(1, u)))+r.uniform(-.6, .6)))); w = r.uniform(.085, .15)*s; a = r.uniform(0, pi); ca, sa = cos(a)*w, sin(a)*w; k = (.62+.55*max(0, min(1, (p[2]-lo)/(hi-lo))))*r.uniform(.80, 1.18)*(.72+.28*(f-.8)/.26)
        g.mesh(plain(0, tuple(np.array([1.04, 1., .92])**(r.random()*2-1)*col*k)), [q.p(-ca*1.5, -sa*1.5), q.p(sa, -ca), q.p(ca*1.5, sa*1.5), q.p(-sa, ca)], (d[0]*.8, d[1]*.8, d[2]*.8+.35), [(0, 1, 2), (0, 2, 3)])
def garden(m):
    """sunken garden: three rows of timber seats all round, flower beds between timber paths, lawn squares, everything 1.2 m below the square"""
    g = m.group('garden', far=230); gl = m.group('glow_lines', far=330, cast=False); r = random.Random(9); [pool_of_light(*lerp(lerp(R4[0], R4[3], t), lerp(R4[1], R4[2], t), q), -.8, 11, (190, 140, 82)) for R4 in [LOW['garden'][0]['inner']] for t in (.06, .28, .5, .72, .94) for q in (.15, .85)]; gf = m.group('flowers', far=190, cast=False); ringo = ring(GO)
    for k in range(3):
        o = offset_path(ringo, -.80*k, True); i_ = offset_path(ringo, -.80*(k+1), True); n = len(o); z = .02-.40*k
        for a in range(n):
            p, q = o[a], o[(a+1) % n]; L = hypot(q[0]-p[0], q[1]-p[1]); boards(g, m, p, q, .80, z, 5, r, .06)
            a_, b_ = i_[a], i_[(a+1) % n]; d = 1.2; top = lambda c: gnd(*c)+z-.06; riser(g, r, a_, b_, top); LL = hypot(b_[0]-a_[0], b_[1]-a_[1]); nl = max(1, round(LL/3.)); ox, oy = (a_[1]-b_[1])/LL*.035, (b_[0]-a_[0])/LL*.035
            for j in range(nl): u, w = lerp(a_, b_, (j+.02)/nl), lerp(a_, b_, (j+.98)/nl); gl.quad(LINEW, (w[0]+ox, w[1]+oy, top(w)-.045), (u[0]+ox, u[1]+oy, top(u)-.045), (u[0]+ox, u[1]+oy, top(u)-.018), (w[0]+ox, w[1]+oy, top(w)-.018), (ox, oy, 0), two=True)
            m.cquad((*p, gnd(*p)+z), (*q, gnd(*q)+z), (*b_, gnd(*b_)+z), (*a_, gnd(*a_)+z)); m.cquad((*b_, gnd(*b_)+z-.42), (*a_, gnd(*a_)+z-.42), (*a_, gnd(*a_)+z), (*b_, gnd(*b_)+z))
            if k == 0: g.quad(EDGE, (*p, gnd(*p)-.5), (*q, gnd(*q)-.5), (*q, gnd(*q)+z), (*p, gnd(*p)+z))
    fl = Polygon(offset_path(ringo, -2.4, True)); z0 = -1.2; sk = lambda d: (lambda x, y: gnd(x, y)+z0+d); g.flat(world(7, (180, 170, 160)), fl, 0, skew=sk(0.), cell=8.); m.cflat(fl, 0, skew=sk(.06))
    # beds and lawns from the trace; the strips between them are timber paths
    beds = [P_(o['r']) for o in TR['area'] if o['k'] in ('planted', 'soil') and GO.contains(P_(o['r']).centroid)]; lawn = [P_(o['r']) for o in TR['area'] if o['k'] == 'grass' and GO.contains(P_(o['r']).centroid)]; front = [p for p in lawn if p.centroid.y > -30]; lawn = [p for p in lawn if p.centroid.y <= -30]; beds = front+beds
    col = {0: ['#c62f2a', '#d2392f', '#b52623'], 1: ['#d9b72c', '#e5c53a', '#caa524'], 2: ['#4a2f7c', '#5a3a8e', '#3f286c'], 3: ['#4e2d74', '#5e3486', '#432468'], 4: ['#5a3d94', '#6a4ca4', '#4c3280'], 5: ['#a81e66', '#b92a74', '#96185a'], 6: ['#d9b72c', '#e5c53a', '#caa524'], 7: ['#dd7a22', '#e78a30', '#cf6a18'], 8: ['#c9cf8e', '#d8d3a0', '#a9b56a'], 9: ['#b9c07a', '#9fae5c', '#d2caa0'], 10: ['#8fa24e', '#a8b468', '#c3bb84'], 11: ['#6f8a3e', '#7f984a', '#9aa560']}
    for i, b in enumerate(beds):
        q = b.buffer(-.10); g.flat(world(21, (142, 156, 112)), q, 0, skew=sk(.20), cell=2.); g.prism(EDGE, q, 0, .001, top=False, bottom=False) if False else None
        for c in polys(q):
            R_ = ring(c)
            for u, v in zip(R_, R_[1:]+R_[:1]): g.quad(world(21, (112, 124, 88)), (*u, gnd(*u)+z0), (*v, gnd(*v)+z0), (*v, gnd(*v)+z0+.20), (*u, gnd(*u)+z0+.20))
        x0, y0, x1, y1 = q.bounds; pr = shapely.prepared.prep(q); N = int(q.area*(62 if i < 8 else 24)); C = [srgb(c) for c in col[min(i, 11)]]; lf = [srgb('#3f5a26'), srgb('#4d6a2e'), srgb('#5b7836')]; k = 0
        while k < N:
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if not pr.contains(Point(x, y)): continue
            k += 1; h = gnd(x, y)+z0+.20+r.uniform(.04, .17); s = r.uniform(.034, .062); a = r.uniform(0, 6.28); tx, ty = r.uniform(-.5, .5), r.uniform(-.5, .5); c = plain(0, vary(r.choice(C), r.uniform(.75, 1.15))); ca, sa = cos(a)*s, sin(a)*s
            gf.mesh(c, [(x-ca, y-sa, h-(ca*tx+sa*ty)), (x+sa, y-ca, h+(sa*tx-ca*ty)), (x+ca, y+sa, h+(ca*tx+sa*ty)), (x-sa, y+ca, h-(sa*tx-ca*ty))], (tx*.5, ty*.5, .85), [(0, 1, 2), (0, 2, 3)])
            if k % 3 == 0: s2 = s*1.8; ca, sa = cos(a+1)*s2, sin(a+1)*s2; h -= .05; gf.mesh(plain(0, vary(r.choice(lf), r.uniform(.8, 1.2))), [(x-ca, y-sa, h-.03), (x+sa, y-ca, h+.02), (x+ca, y+sa, h+.05), (x-sa, y+ca, h)], (0, 0, 1), [(0, 1, 2), (0, 2, 3)])
    for p in lawn: g.flat(world(6, (255, 255, 255)), p.buffer(.06), 0, skew=sk(.10), cell=2.5)
    path = fl.buffer(-.02).difference(unary_union([b.buffer(-.10) for b in beds]+[p.buffer(.05) for p in lawn])); strips(g, path, r, sk(.135), fl)
    rt = random.Random(41); gt = m.group('trees', far=230)          # one small tree on every lawn square; they stand 1.2 m below the ground of the game's own trees
    for i, p in enumerate(q for q in lawn if q.area < 20): x, y = p.centroid.x+rt.uniform(-.3, .3), p.centroid.y+rt.uniform(-.3, .3); small_tree(m, gt, x, y, gnd(x, y)+z0+.10, rt.uniform(.92, 1.1), rt); TREES.append((x, y))
    c = GO.centroid
    for t in range(5): a = 3.2+t*7.; p = lerp(ringo[0], ringo[1], .5)
    for (x, y), a in (((-609.5, -30), pi), ((-612.6, -43.5), pi), ((-616., -57), pi), ((-624.3, -27), 0), ((-627.4, -40), 0), ((-630.5, -53), 0), ((-615.5, -19.3), -pi/2), ((-626., -64.3), pi/2)): m.spot('seat', x, y, gnd(x, y)-.40+.02, a+AG if a in (0, pi) else a+AG, h=.40)
def strips(g, path, r, sk, fl):
    """timber paths: laid as boards across the strip in the direction of the garden"""
    for p in polys(path, .05):
        x0, y0, x1, y1 = p.bounds; A = [ab(x, y) for x, y in p.exterior.coords]; b0, b1 = min(q[1] for q in A), max(q[1] for q in A); a0, a1 = min(q[0] for q in A), max(q[0] for q in A); b = b0; h = .152
        while b < b1:
            s = Polygon([xy(a0-1, b+.004), xy(a1+1, b+.004), xy(a1+1, b+h-.004), xy(a0-1, b+h-.004)]).intersection(p)
            for c in polys(s, .004):
                v, t = triangulate(c); g.mesh(plain(0, vary(r.choice(BOARD), r.uniform(.84, 1.08))), [(a[0], a[1], sk(a[0], a[1])) for a in v], (0, 0, 1), [tuple(int(i) for i in k) for k in t])
            b += h
        for rg in [p.exterior]+list(p.interiors):
            c = list(rg.coords)
            for u, v in zip(c[:-1], c[1:]):
                if hypot(v[0]-u[0], v[1]-u[1]) > .02: g.quad(EDGE.k(1.5), (*u, sk(*u)-.13), (*v, sk(*v)-.13), (*v, sk(*v)-.002), (*u, sk(*u)-.002)) if p.exterior.is_ccw else g.quad(EDGE.k(1.5), (*v, sk(*v)-.13), (*u, sk(*u)-.13), (*u, sk(*u)-.002), (*v, sk(*v)-.002))
def pool(m):
    g = m.group('pool', far=230, cast=False); R_ = ring(POOL); zc = min(gnd(*p) for p in R_)-.05
    g.flat(plain(4, (7, 13, 17)), POOL, zc); o = [(.40, .0), (.40, .035), (.0, .035), (0, -.45)]; n = len(R_); O_ = offset_path(R_, .40, True); LM = world(9, tuple(min(255, v*1.32) for v in srgb('#ece4d2')))
    for i in range(n):
        a, b, c, d = O_[i], O_[(i+1) % n], R_[(i+1) % n], R_[i]; L = hypot(b[0]-a[0], b[1]-a[1]); k = max(1, round(L/1.5)); z = lambda p: gnd(*p)+.036
        for j in range(k): p = [lerp(a, b, j/k), lerp(a, b, (j+1)/k), lerp(d, c, (j+1)/k), lerp(d, c, j/k)]; g.quad(LM.k(.96+.04*((j*7) % 3)/2), *[(*q, z(q)) for q in p], (0, 0, 1)); m.cquad(*[(*q, z(q)) for q in p])
        g.quad(plain(4, (20, 26, 29)), (*c, zc-.4), (*d, zc-.4), (*d, z(d)), (*c, z(c)))
        gl = m.group('glow_lines', far=330, cast=False); nx, ny = (c[1]-d[1])/L, -(c[0]-d[0])/L; nx, ny = (-nx, -ny) if POOL.contains(Point((c[0]+d[0])/2-nx*.2, (c[1]+d[1])/2-ny*.2)) else (nx, ny)
        for j in range(k): p, q = lerp(d, c, (j+.03)/k), lerp(d, c, (j+.97)/k); p, q = (p[0]+nx*.03, p[1]+ny*.03), (q[0]+nx*.03, q[1]+ny*.03); gl.quad(LINEW, (*p, zc+.045), (*q, zc+.045), (*q, zc+.075), (*p, zc+.075), (nx, ny, 0), two=True); gl.quad(glow((62, 46, 28)), (p[0], p[1], zc+.012), (q[0], q[1], zc+.012), (q[0]+nx*.16, q[1]+ny*.16, zc+.012), (p[0]+nx*.16, p[1]+ny*.16, zc+.012), (0, 0, 1), two=True)
        [pool_of_light(*lerp(a, b, (j+.5)/3), .1, 9, (178, 140, 90)) for j in range(3)] if L > 8 else None
    m.cflat(POOL, zc-.02); r = random.Random(2)
def frames(m):
    """white steel portals: sixteen along Huberman Street, seven over the stairs to the car park"""
    g = m.group('frames', far=260); gd = m.group('frames_d', far=170)
    for o in TR['frame']:
        if abs(o['h']-2.6) > .01: continue
        a, b = o['p']; L = hypot(b[0]-a[0], b[1]-a[1]); an = math.atan2(b[1]-a[1], b[0]-a[0]); h = 3.9 if a[0] > -600 else 3.4; w = .30; d = .16; z = min(gnd(*a), gnd(*b))-.1
        for p in (a, b): g.box(WSTEEL, p[0], p[1], z, w, d, h-.30-z+gnd(*p), an, 'nsew'); m.cwall(p[0], p[1], z, w, d, h, an); gd.box(DSTEEL, p[0], p[1], gnd(*p)+.03, w+.10, d+.12, .012, an, 'nsewt')
        c = lerp(a, b, .5); zt = max(gnd(*a), gnd(*b))+h-.30; g.box(WSTEEL, c[0], c[1], zt, L+w, d, .30, an)
        ip = getattr(frames, 'n', 0); frames.n = ip+1
        if ip % 2 == 0: pool_of_light(c[0], c[1], 3.4, 9, (124, 112, 92))
        if True: gd.quad(LED, *[(c[0]+cos(an)*x-sin(an)*y, c[1]+sin(an)*x+cos(an)*y, zt-.004) for x, y in ((-L*.42, .03), (L*.42, .03), (L*.42, -.03), (-L*.42, -.03))], (0, 0, -1))
    # low benches in zigzag between the portals: concrete seats
    for p in SOL('bench'):
        if p.centroid.x > -600:
            R_ = ring(p); z = min(gnd(*q) for q in R_); g.prism(CONCP, p, z-.05, z+.43, bottom=False); g.flat(WPS.k(.93), p.buffer(-.02), z+.434); m.cprism(p, z-.05, z+.45); q = p.centroid; e = max(zip(R_, R_[1:]+R_[:1]), key=lambda s: hypot(s[1][0]-s[0][0], s[1][1]-s[0][1])); an = math.atan2(e[1][1]-e[0][1], e[1][0]-e[0][0]); L = hypot(e[1][0]-e[0][0], e[1][1]-e[0][1])
            for t in (-.3, .3): m.spot('seat', q.x+cos(an)*L*t, q.y+sin(an)*L*t, z, an-pi/2, h=.45)
def benches(m):
    """sixteen long timber platforms in two rows of eight beside the theatre, dark stone seats in front of the concert hall"""
    g = m.group('benches', far=230); r = random.Random(21)
    for p in SOL('bench'):
        if p.centroid.x > -600: continue
        R_ = ring(p); c = p.centroid; e = max(zip(R_, R_[1:]+R_[:1]), key=lambda s: hypot(s[1][0]-s[0][0], s[1][1]-s[0][1])); an = math.atan2(e[1][1]-e[0][1], e[1][0]-e[0][0]); L, w = 5.9, .95; z = min(gnd(*q) for q in R_)+.03
        with m.at(c.x, c.y, z, an):
            for i in range(6):
                y = -w/2+w/6*(i+.5); s = -L/2
                while s < L/2-.01: q = min(L/2, s+r.uniform(2.2, 3.6)); q = L/2 if L/2-q < .6 else q; g.box(plain(0, vary(r.choice(BOARD), r.uniform(.88, 1.12))), (s+q)/2, y, .355, q-s-.006, w/6-.010, .045); s = q
            for x in (-2.6, -1.3, 0, 1.3, 2.6): g.box(DSTEEL, x, 0, 0, .06, w-.16, .355, faces='nsew')
            g.box(EDGE, 0, 0, .30, L-.2, .05, .055, faces='ns'); m.cbox(0, 0, 0, L, w, .40); gl = m.group('glow_lines', far=330, cast=False); [gl.quad(LINEW, (-L/2+.15, sg*(w/2-.05), .322), (L/2-.15, sg*(w/2-.05), .322), (L/2-.15, sg*(w/2-.05), .345), (-L/2+.15, sg*(w/2-.05), .345), (0, sg, 0), two=True) for sg in (-1, 1)]; pool_of_light(c.x, c.y, .3, 7, (176, 126, 70))
            for x in (-2., 0, 2.): m.spot('seat', x, 0, 0, -pi/2 if x else pi/2, h=.4)
    for x, y in ((-618.5, 28.4), (-609.5, 26.1), (-600.2, 24.1), (-591, 21.9), (-581.7, 19.6)):
        with m.at(x, y, gnd(x, y)+.03, AG):
            for s in (-.7, .7): g.bevel(world(27, (200, 200, 206)), s, 0, .06, 1.16, .74, .36, .02); g.box(DARK, s, 0, 0, 1.0, .58, .07, faces='nsew'); m.cbox(s, 0, 0, 1.16, .74, .42); m.spot('seat', s, 0, 0, -pi/2, h=.42)
def planters(m):
    g = m.group('planters', far=230); r = random.Random(3); gf = m.group('flowers', far=190, cast=False)
    for i, p in enumerate(SOL('planter')):
        round_ = len(p.exterior.coords) > 12; R_ = ring(p); z = min(gnd(*q) for q in R_); h = .46; inn = p.buffer(-.34, join_style='mitre'); g.strip(plain(0, srgb('#c9c5ba')) if round_ else CONCP, R_, z-.1, z+h-.03, True, round_); g.sweep(plain(0, srgb('#d6d2c7')), R_, [(0, z+h-.03), (-.03, z+h), (-.31, z+h), (-.34, z+h-.03), (-.34, z+h-.10)], True, round_); m.cprism(p, z-.1, z+h)
        g.flat(world(21, (142, 156, 112)), inn, z+h-.07, cell=1.5); x0, y0, x1, y1 = inn.bounds; pr = shapely.prepared.prep(inn); k = 0; N = int(inn.area*46); C = [[srgb('#d9822a'), srgb('#e39a3c')], [srgb('#d8d2c2'), srgb('#b9c48a')], [srgb('#b3376c'), srgb('#c9508a')]][i % 3]
        while k < N:
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if not pr.contains(Point(x, y)): continue
            k += 1; a = r.uniform(0, 6.28); s = r.uniform(.032, .07); ca, sa = cos(a)*s, sin(a)*s; hh = z+h-.05+r.uniform(.02, .20); c = r.choice(C) if k % 3 else r.choice([srgb('#4a6630'), srgb('#5d7c3a')]); gf.mesh(plain(0, vary(c, r.uniform(.8, 1.15))), [(x-ca, y-sa, hh), (x+sa, y-ca, hh+.03), (x+ca, y+sa, hh+.01), (x-sa, y+ca, hh-.02)], (0, 0, 1), [(0, 1, 2), (0, 2, 3)])
def glasshouses(m):
    """two green glass houses over the lifts and stairs of the car park"""
    g = m.group('glasshouse', far=260); gd = m.group('glasshouse_d', far=170)
    for idx, p in enumerate(SOL('glasshouse')):
        R_ = ring(p); c = p.centroid; e = max(zip(R_, R_[1:]+R_[:1]), key=lambda s: hypot(s[1][0]-s[0][0], s[1][1]-s[0][1])); an = math.atan2(e[1][1]-e[0][1], e[1][0]-e[0][0]); L = hypot(e[1][0]-e[0][0], e[1][1]-e[0][1])-.1; w = p.area/L; z = gnd(c.x, c.y)+.03; h = 3.9; W2 = w/2
        with m.at(c.x, c.y, z, an):
            g.box(CONCP, 0, 0, -.6, L+.24, w+.24, .72, solid=False); fl = .0
            n = max(3, round(L/1.5)); fr = plain(1, srgb('#7f9a92')); g.flat(PAVE, sbox(-L/2, -W2, L/2, W2), .125)
            for (a, b, k) in (((-L/2, -W2), (L/2, -W2), n), ((L/2, W2), (-L/2, W2), n), ((-L/2, W2), (-L/2, -W2), 3)): gd.glazing(a, b, .12, h, k, 1, fr, GREENG, .05, .07, trans=[.15, 1.35, 2.62, h-.03])
            gd.glazing((L/2, -W2), (L/2, -1.0), .12, h, 1, 1, fr, GREENG, .05, .07, trans=[.15, 1.35, 2.62, h-.03]); gd.glazing((L/2, 1.0), (L/2, W2), .12, h, 1, 1, fr, GREENG, .05, .07, trans=[.15, 1.35, 2.62, h-.03]); gd.glazing((L/2, -1.0), (L/2, 1.0), 2.4, h, 1, 1, fr, GREENG, .05, .07, solid=True, trans=[2.43, h-.03]); gd.doors((L/2, -1.0), (L/2, 1.0), .12, 2.28, fr, GREENG, 2, .0)
            g.box(fr, 0, 0, h, L+.10, w+.10, .16); g.flat(glass((170, 206, 198)), sbox(-L/2+.1, -W2+.1, L/2-.1, W2-.1), h+.17); m.cwall(0, 0, h, L, w, .16)
            for i in range(n+1): gd.box(fr, -L/2+L*i/n, 0, h-.14, .06, w, .14, faces='ewb')
            N = gd.lift(-L*.22, 0, 0, [.13], 1.9, 1.9, .55, 0, fr, plain(1, srgb('#5c7a74'))); m.spots.pop(); m.spot('lift', -L*.22+1.7, 0, .13, pi, what='car park', level=-1)
            gd.box(plain(1, srgb('#d8d8d2')), L*.18, -W2+.55, .13, 2.0, .5, 1.9, solid=True); gd.quad(COOL, (L*.18-.7, -W2+.805, 1.3), (L*.18-.1, -W2+.805, 1.3), (L*.18-.1, -W2+.805, 1.75), (L*.18-.7, -W2+.805, 1.75), (0, 1, 0)) if False else gd.quad(COOL, (L*.18-.1, -W2+.805, 1.3), (L*.18-.7, -W2+.805, 1.3), (L*.18-.7, -W2+.805, 1.75), (L*.18-.1, -W2+.805, 1.75), (0, 1, 0)); gd.lamps([(L*(i-1.5)/4, 0) for i in range(4)], h-.02, .09)
            m.cflat(sbox(-L/2, -W2, L/2+.5, W2), .125); m.cquad((L/2+.1, -W2, .125), (L/2+1.2, -W2, -.02), (L/2+1.2, W2, -.02), (L/2+.1, W2, .125)); g.quad(CONCP, (L/2+.12, -1.1, .12), (L/2+1.0, -1.1, -.03), (L/2+1.0, 1.1, -.03), (L/2+.12, 1.1, .12))
def stairs_down(m):
    """open stairs into the car park: stone steps between concrete walls, glass balustrades, dark opening at the foot"""
    g = m.group('stairs', far=230)
    for idx, o in enumerate([q for q in LOW['ramp'] if q.get('stairs')]):
        r = o['r']; a, b, c, d = r[0], r[1], r[2], r[3]; tp = lerp(a, b, .5); bt = lerp(d, c, .5); L = hypot(bt[0]-tp[0], bt[1]-tp[1]); an = math.atan2(bt[1]-tp[1], bt[0]-tp[0]); w = hypot(b[0]-a[0], b[1]-a[1])-.1; zt = gnd(*tp)+.03; dp = 3.6 if idx == 0 else 3.2
        with m.at(tp[0], tp[1], zt, an):
            W2 = w/2; n = 22; rise = dp/n; two = L > 9; x = .5; g.flat(PAVE, sbox(-.24, -W2-.04, x, W2+.04), 0); m.cflat(sbox(-.24, -W2, x, W2), 0); z = 0
            for f in range(2 if two else 1):
                k = n//2 if two else n; run = .31 if two else min(.30, (L-.9)/n)
                for i in range(k):
                    X = x+i*run; Z = z-i*rise; g.quad(PAVE.k(.97), (X, W2, Z-rise), (X, -W2, Z-rise), (X, -W2, Z), (X, W2, Z)) if False else g.quad(PAVE.k(.9), (X, -W2, Z-rise), (X, W2, Z-rise), (X, W2, Z), (X, -W2, Z), (1, 0, 0)); g.quad(PAVE, (X, -W2, Z-rise), (X+run, -W2, Z-rise), (X+run, W2, Z-rise), (X, W2, Z-rise)); g.quad(plain(0, srgb('#4a463e')), (X+run-.07, -W2, Z-rise+.004), (X+run-.03, -W2, Z-rise+.004), (X+run-.03, W2, Z-rise+.004), (X+run-.07, W2, Z-rise+.004))
                m.cramp((x-.05, 0, z), (x+k*run, 0, z-k*rise), w); x += k*run; z -= k*rise
                if f == 0 and two: g.flat(PAVE, sbox(x, -W2, x+1.4, W2), z); m.cflat(sbox(x, -W2, x+1.4, W2), z); x += 1.4
            g.flat(PAVE.k(.8), sbox(x, -W2, L+3.5, W2), -dp); m.cflat(sbox(x, -W2, L+3.5, W2), -dp)
            for s in (-1, 1): g.quad(CONCP, *([(0, s*W2, -dp-.1), (L, s*W2, -dp-.1), (L, s*W2, .10), (0, s*W2, .10)][::1 if s < 0 else -1]), None, 2.) if False else None
            for s in (-1, 1):
                q = [(0, s*W2, -dp-.1), (L+3.5, s*W2, -dp-.1), (L+3.5, s*W2, -.35), (L, s*W2, -.35), (L, s*W2, .06), (0, s*W2, .06)]; g.poly(CONCP, q if s > 0 else q[::-1], (0, -s, 0)); m.cwall(L/2+1.7, s*(W2+.1), -dp, L+3.5, .2, dp+.05)
                g.box(CONCP, L/2, s*(W2+.13), -.3, L+.3, .26, .38); gd = m.group('frames_d', far=170); gd.railing([(0, s*(W2+.13)), (L+.1, s*(W2+.13))], .08, 'glass', 1.05, pane=GT, rail=RAILM); gd.pipe(RAILM, [(.2, s*(W2-.09), .95), (x-.2, s*(W2-.09), z+.95)], .022, 6)
            g.box(CONCP, L+.13, 0, -.35, .26, w+.5, .43); m.group('frames_d').railing([(L+.13, -W2-.13), (L+.13, W2+.13)], .08, 'glass', 1.05, pane=GT, rail=RAILM); g.quad(CONCP, (L, W2, -1.15), (L, -W2, -1.15), (L, -W2, .06), (L, W2, .06), (-1, 0, 0)); g.flat(SOFF, sbox(L, -W2, L+3.5, W2), -1.15, up=False); g.quad(DARK, (L+3.5, W2, -dp-.1), (L+3.5, -W2, -dp-.1), (L+3.5, -W2, -1.15), (L+3.5, W2, -1.15), (-1, 0, 0)); m.cwall(L+3.6, 0, -dp, .2, w, 2.5); gd.lamps([(L+1.2, -1), (L+1.2, 1)], -1.15, .10); gd.quad(glow((70, 200, 120)), (L-.01, .5, -1.05), (L-.01, -.5, -1.05), (L-.01, -.5, -.75), (L-.01, .5, -.75), (-1, 0, 0))
            m.spot('door', L+2.8, 0, -dp, 0., what='car park')
def ramps(m):
    """car ramps down to the garage under the square, between low concrete walls"""
    g = m.group('ramps', far=230); gd = m.group('frames_d', far=170)
    for o in RAMPS:
        r = o['r']; P = [tuple(q[:2]) for q in r]; up_first = o['z0'] >= o['z1']; A, B = (lerp(P[0], P[1], .5), lerp(P[3], P[2], .5)); ends = sorted([(A, o['z0'], P[0], P[1]), (B, o['z1'], P[3], P[2])], key=lambda e: -e[1]) if False else None
        # which end is up: the street side is higher; z0 belongs to the end where `dir` starts
        d = rad(o['dir']); s = sorted([(p[0]*cos(d)+p[1]*sin(d), p) for p in (A, B)]); lo_, hi_ = (s[0][1], s[1][1]); top, bot = (lo_, hi_) if o['z0'] > o['z1'] else (hi_, lo_); L = hypot(bot[0]-top[0], bot[1]-top[1]); an = math.atan2(bot[1]-top[1], bot[0]-top[0]); w = P_(r).area/L-.06; dp = 3.2 if abs(o['z0']+o['z1']) < 3.4 else 3.6
        with m.at(top[0], top[1], gnd(*top)+.02, an):
            W2 = w/2; n = 10; f = lambda x: -dp*(3*(x/L)**2-2*(x/L)**3)*.92-.0
            g.quad(world(8, (150, 150, 150)), (-.24, -W2, .004), (0, -W2, 0), (0, W2, 0), (-.24, W2, .004)); m.cquad((-.24, -W2, 0), (0, -W2, 0), (0, W2, 0), (-.24, W2, 0))
            for i in range(n):
                x0, x1 = L*i/n, L*(i+1)/n; g.quad(world(8, (150, 150, 150)), (x0, -W2, f(x0)), (x1, -W2, f(x1)), (x1, W2, f(x1)), (x0, W2, f(x0))); m.cquad((x0, -W2, f(x0)), (x1, -W2, f(x1)), (x1, W2, f(x1)), (x0, W2, f(x0)))
                for k in range(4): xx = x0+(k+.5)*(x1-x0)/4; g.quad(plain(0, srgb('#6a6a66')), (xx-.03, -W2+.2, f(xx-.03)+.006), (xx+.03, -W2+.2, f(xx+.03)+.006), (xx+.03, W2-.2, f(xx+.03)+.006), (xx-.03, W2-.2, f(xx-.03)+.006), (0, 0, 1))
            for s in (-1, 1): q = [(0, s*W2, -dp-.3), (L, s*W2, -dp-.3), (L, s*W2, .05), (0, s*W2, .05)]; g.quad(CONCP, *(q if s > 0 else q[::-1])); g.box(CONCP, L/2, s*(W2+.12), -.4, L+.2, .24, 1.45); g.box(WPS.k(.95), L/2, s*(W2+.12), 1.05, L+.26, .30, .05); m.cwall(L/2, s*(W2+.12), -dp, L, .24, dp+1.1)
            g.box(CONCP, L+.12, 0, -.9, .24, w+.48, 1.95); m.cwall(L+.12, 0, -.9, .24, w, 2.); g.quad(DARK, (L-.02, W2, -dp-.2), (L-.02, -W2, -dp-.2), (L-.02, -W2, -.9), (L-.02, W2, -.9), (-1, 0, 0)); m.cwall(L+.05, 0, -dp, .2, w, 3.); gd.box(plain(1, srgb('#d8b02c')), L-.06, 0, -1.02, .05, w-.1, .12)
            gd.box(BLACK, L-.10, 0, -.55, .06, 1.5, .34); gd.quad(glow((90, 220, 120)), (L-.135, .5, -.48), (L-.135, -.1, -.48), (L-.135, -.1, -.28), (L-.135, .5, -.28), (-1, 0, 0)); gd.quad(glow((250, 250, 250)), (L-.135, -.2, -.48), (L-.135, -.6, -.48), (L-.135, -.6, -.28), (L-.135, -.2, -.28), (-1, 0, 0))
def sculpture(m):
    """original work for the game: 'Tide', a band of weathered steel that turns one and a half times round itself while it climbs to 13.6 m, with a second, shorter band answering it"""
    g = m.group('sculpture', far=600); x0, y0 = -647.3, -66.2; z0 = gnd(x0, y0); r = random.Random(8)
    with m.at(x0, y0, z0, rad(-18)):
        g.cyl(CONCP, 0, 0, -.3, 2.9, .42, 40); g.cyl(plain(0, srgb('#5a4a3c')), 0, 0, .12, 2.35, .03, 40); m.cprism(circle(0, 0, 2.9, 16), -.3, .12)
        def band(H_, turns, a0, rad_, w0, w1, th, n, lean):
            V = []
            for i in range(n+1):
                t = i/n; a = a0+turns*2*pi*t; R_ = rad_*(1-.55*t)*(1+.18*sin(pi*t)); c = np.array([R_*cos(a)+lean*t*t, R_*sin(a), .12+H_*t]); da = turns*2*pi; tang = np.array([-R_*sin(a)*da, R_*cos(a)*da, H_]); tang /= np.linalg.norm(tang); out = np.array([cos(a+.55*sin(pi*t)), sin(a+.55*sin(pi*t)), .10]); out -= tang*np.dot(out, tang); out /= np.linalg.norm(out); side = np.cross(tang, out); w = (w0+(w1-w0)*t)*(1-.25*sin(pi*t)); V.append((c, side*w/2, out*th/2))
            for i in range(n):
                mt = CORTEN[(i*5+i//3) % 4]; (c, s, o), (d, u, p) = V[i], V[i+1]; q = lambda C, S, O_, e, f: tuple(C+S*e+O_*f)
                for (e0, f0), (e1, f1) in (((-1, 1), (1, 1)), ((1, -1), (-1, -1)), ((1, 1), (1, -1)), ((-1, -1), (-1, 1))): g.quad(mt, q(c, s, o, e0, f0), q(c, s, o, e1, f1), q(d, u, p, e1, f1), q(d, u, p, e0, f0))
                if i % 2 == 0 and c[2] < 3.2: m.cquad(q(c, s, o, -1, 1), q(c, s, o, 1, 1), q(d, u, p, 1, 1), q(d, u, p, -1, 1))
            c, s, o = V[-1]; g.quad(CORTEN[1], *[tuple(c+s*e+o*f) for e, f in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
        band(13.5, 1.45, 0., 1.75, 2.1, .55, .16, 72, 1.3); band(8.2, -1.05, pi, 1.55, 1.5, .4, .14, 48, -1.0)
        for i in range(5): a = 2*pi*i/5+.3; g.cyl(DSTEEL, 2.6*cos(a), 2.6*sin(a), .12, .10, .05, 12); g.poly(WARM, [(2.6*cos(a)+.075*cos(t), 2.6*sin(a)+.075*sin(t), .172) for t in [2*pi*k/10 for k in range(10)]], (0, 0, 1))
    m.spot('view', x0+9, y0+3.5, gnd(x0+9, y0+3.5), pi+rad(20))
def lights(m):
    """tall masts with a cross arm of floodlights, low round bollards of white concrete, bins"""
    g = m.group('masts', far=330); gd = m.group('small', far=170)
    for x, y, a in ((-665, -49.7, .4), (-634.2, 13.5, -.8), (-604.6, 19.2, -1.8), (-569.2, 10.5, -2.4), (-566.8, -44., 3.), (-583.6, -95.5, 2.2)):
        z = gnd(x, y)
        with m.at(x, y, z, a):
            g.cyl(WSTEEL, 0, 0, 0, .13, 12.2, 10, r2=.075); g.cyl(DSTEEL, 0, 0, 0, .21, .10, 14); g.box(WSTEEL, 0, 0, 11.7, .10, 2.6, .10)
            for k in range(4): yy = -1.05+.7*k; g.box(DSTEEL, .16, yy, 11.55, .30, .44, .34); g.quad(LED, (.312, yy-.18, 11.6), (.312, yy+.18, 11.6), (.312, yy+.18, 11.84), (.312, yy-.18, 11.84), (1, 0, 0))
            for k in range(4): yy = -1.05+.7*k; g.quad(LED, (.03, yy+.18, 11.545), (.29, yy+.18, 11.545), (.29, yy-.18, 11.545), (.03, yy-.18, 11.545), (0, 0, -1))
            m.cprism(circle(0, 0, .15, 8), 0, 4)
        pool_of_light(x+7*cos(a), y+7*sin(a), 11.6, 34, (222, 206, 172))
    r = random.Random(1)
    for x, y in ((-636.8, -62.3), (-637.6, -10.6), (-604.3, -21.5), (-615.2, -70.3), (-593.0, -36.5), (-590.6, -71.), (-600.9, 17.6), (-573.8, 13.0), (-652.6, -42.0), (-659., -52.5)): z = gnd(x, y); gd.cyl(plain(0, srgb('#e4e1d8')), x, y, z, .28, .92, 20); gd.cyl(DARK, x, y, z+.921, .19, .004, 16); gd.cyl(plain(0, srgb('#cfccc2')), x, y, z+.90, .285, .03, 20, top=False); m.cprism(circle(x, y, .29, 8), z, z+.92)
    for x, y in ((-624.9, -14.2), (-606.2, -18.4), (-617.8, -70.0), (-636.6, -66.2), (-598., -10), (-598., 0), (-604., -28), (-609.4, -42.), (-613.2, -57.5), (-627.4, -29.), (-631., -44.), (-634.4, -58.), (-622.4, -2.5), (-619.4, 10.5), (-626., 20.5), (-611.5, 20.), (-603., 17.8), (-586.6, -2.), (-588.6, -56.), (-603.6, -79.), (-618., -80.5), (-633., -80.), (-645., -52.), (-641.6, -38.)): z = gnd(x, y); pool_of_light(x, y, .55, 8, (188, 150, 98)); gd.cyl(plain(1, srgb('#d9d7cf')), x, y, z, .10, .62, 14, top=False); gd.cyl(WARM, x, y, z+.50, .102, .07, 14, top=False); gd.cyl(plain(1, srgb('#d9d7cf')), x, y, z+.62, .10, .02, 14)
    for (x, y) in ((-637.2, 23), (-639.6, 15.1), (-641.25, 12)): umbrella(m, gd, x, y, 3.)
def umbrella(m, g, x, y, s, chairs=True, col='#efece4'):
    """square parasol with a table and four white chairs"""
    z = gnd(x, y)+.03; c = plain(0, srgb(col)); r = random.Random(int(x*10))
    with m.at(x, y, z, AG+r.uniform(-.1, .1)):
        g.tube(WSTEEL, (0, 0, 0), (0, 0, 2.75), .03, 8); g.cyl(DSTEEL, 0, 0, 0, .34, .06, 16); h = s/2; E = [(-h, -h, 2.36), (h, -h, 2.36), (h, h, 2.36), (-h, h, 2.36)]
        for i in range(4): a, b = E[i], E[(i+1) % 4]; g.tri(c.k(1-.03*i), a, b, (0, 0, 2.82)); g.quad(c.k(.94), (a[0], a[1], 2.20), (b[0], b[1], 2.20), b, a); g.tube(WSTEEL, (0, 0, 2.74), (a[0]*.97, a[1]*.97, 2.35), .012, 4)
        if chairs: table(m, g, .9, 0)
def table(m, g, x, y, n=4, a0=.4, spots=True):
    W_ = plain(1, srgb('#e9e7e0')); g.cyl(W_, x, y, .72, .36, .025, 20); g.tube(W_, (x, y, 0), (x, y, .72), .028, 6); g.cyl(W_, x, y, 0, .22, .015, 14); m.cbox(x, y, 0, .5, .5, .74)
    for i in range(n): a = a0+2*pi*i/n; chair(g, x+.72*cos(a), y+.72*sin(a), a+pi, W_); m.spot('seat', x+.72*cos(a), y+.72*sin(a), 0, a+pi, h=.45) if spots else None
def chair(g, x, y, a, mat, seat=None, z=0.):
    """light chair looking along a"""
    with g.m.at(x, y, z, a):
        g.box(seat or mat, 0, 0, .43, .42, .42, .028); g.box(seat or mat, -.205, 0, .56, .022, .40, .30)
        for u, v in ((-.18, -.18), (.18, -.18), (.18, .18), (-.18, .18)): g.box(mat, u, v, 0, .024, .024, .43 if u > 0 else .84, 0, 'nsew')
def kiosk(m):
    """small boulevard cafe at the Rothschild end: white steel and timber pavilion with a serving hatch all along its front"""
    g = m.group('kiosk', far=230); gd = m.group('small', far=170); x, y = -643., -119.; z = gnd(x, y)+.02; W_, D_, h = 5.2, 3.0, 2.75; TB = world(30, (236, 220, 196))
    with m.at(x, y, z, rad(104)):
        g.box(CONCP, 0, 0, -.4, W_+.3, D_+.3, .46); g.wall(TB, (W_/2, D_/2), (-W_/2, D_/2), .06, h, .12, inner=WP); g.wall(TB, (-W_/2, D_/2), (-W_/2, -D_/2), .06, h, .12, inner=WP); g.wall(TB, (W_/2, -D_/2), (W_/2, D_/2), .06, h, .12, [(1.0, 1.9, .06, 2.2)], inner=WP); g.wall(TB, (-W_/2, -D_/2), (W_/2, -D_/2), .06, h, .12, [(.35, W_-.35, 1.06, 2.42)], inner=WP); g.box(plain(1, srgb('#e8e6df')), 0, -D_/2-.16, 1.02, W_-.5, .50, .045)
        g.box(WSTEEL, 0, -.35, h, W_+1.3, D_+1.9, .14); g.box(plain(1, srgb('#2f5148')), 0, -.35, h+.14, W_+1.1, D_+1.7, .05); gd.strip_light((-2.2, -1.9), (2.2, -1.9), h-.01, .05); gd.lamps([(-1.6, 0), (0, 0), (1.6, 0)], h-.02, .10)
        gd.box(STEEL, -1.4, -.7, 1.0, .75, .5, .48); gd.box(BLACK, -.2, -.75, 1.06, .34, .38, .36); gd.box(plain(1, srgb('#d8d2c2')), 0, .9, .06, 4.2, .6, .95); gd.box(plain(1, srgb('#d8d2c2')), 0, -.85, .06, 4.4, .55, .96); r = random.Random(4)
        for i in range(26): gd.cyl(plain(4, srgb(r.choice(['#c94a35', '#e0a93a', '#3c7a4e', '#d9d5c8', '#3e5f8c']))), -2.1+.17*i, 1.12, 1.62+.42*(i % 2), .045, r.uniform(.16, .28), 8)
        for zz in (1.6, 2.02): gd.box(TB, 0, 1.2, zz, 4.6, .3, .025)
        for i in range(4): xx = -1.9+1.25*i; gd.cyl(plain(1, srgb('#e9e7e0')), xx, -2.35, .72-.02, .17, .04, 14); gd.tube(STEEL, (xx, -2.35, -.05), (xx, -2.35, .72), .02, 6); gd.cyl(STEEL, xx, -2.35, -.05, .17, .02, 14); m.spot('seat', xx, -2.35, 0, pi/2, h=.74)
        m.cwall(0, 0, 0, W_, D_, 2.8); m.spot('keeper', 0, -.35, .06, -pi/2, shop='cafe'); m.spot('customer', .8, -2.1, 0, pi/2, shop='cafe')
    for (dx, dy) in ((-3.6, 5.4), (0.6, 6.6), (-5.2, 1.2)): umbrella(m, gd, x+dx, y+dy, 2.7, True, '#d8d3c4')
ST = (48., -10.5)                                            # middle of the stage in the axes of the concert hall
def free_paving(clear=1.3):
    """open limestone without furniture, trees, garden, stairs, pool, ramps and masts"""
    no = [GO.buffer(.9), POOL.buffer(1.)]+[p.buffer(1.8) for p in STAIRS]+[P_(o['r']).buffer(1.6) for o in LOW['ramp']]+[p.buffer(clear) for k in ('bench', 'planter', 'glasshouse') for p in SOL(k)]
    for o in TR['obj']:
        k = [v for v in o if isinstance(v, str)]; rr = dict(tree=1.2, palm=1.2, bush=1.6, column_tree=1., table=1.6, umbrella=2.4, sculpture=3.6, shelter=3.4, pergola=0, bench=1.6).get(k[0] if k else '', 0)
        if rr: no.append(Point(o[0], o[1]).buffer(rr))
    no += [LineString(o['p']).buffer(.7) for o in TR['frame']]+[Point(q).buffer(.9) for q in ((-665, -49.7), (-634.2, 13.5), (-604.6, 19.2), (-569.2, 10.5), (-566.8, -44.), (-583.6, -95.5))]
    return paved().buffer(-1.).difference(unary_union(no))
def protest(m):
    """places for a rally: stage in front of the concert hall, loudspeakers, crowd facing it; first aid and exits stay free"""
    x, y = xy(*ST); face = AG-pi/2; Z = lambda q: gnd(*q)+.03; m.spot('stage', x, y, Z((x, y)), face, w=8., d=5., h=1.1); q = xy(ST[0], ST[1]-1.2); m.spot('speaker', *q, Z(q), face, w=8., d=5., h=1.1)
    for a in (-6.2, 6.2): q = xy(ST[0]+a, ST[1]-1.6); m.spot('pa', *q, Z(q), face)
    for a in (-8.5, 9.): q = xy(ST[0]+a, ST[1]-31.); m.spot('pa', *q, Z(q), face, delay=True)
    F = free_paving(); stage = Polygon([xy(ST[0]+a, ST[1]+b) for a, b in ((-6.5, 3.5), (6.5, 3.5), (6.5, -5.5), (-6.5, -5.5))]); pr = shapely.prepared.prep(F.difference(stage)); r = random.Random(77); n = 0; toward = lambda q: math.atan2(y-q[1], x-q[0])
    for a, b in ((ST[0]+11.2, ST[1]-1.), (37.8, -58.)): q = xy(a, b); m.spot('screen', *q, Z(q), face if b > -20 else face+.25, w=5., h=2.8, up=2.4); assert F.contains(Point(q)), ('screen', q)
    open_ = F.buffer(-.9)
    for q, a in (((-633.5, -76.5), 1.0), ((-585.6, -70.5), 2.6), ((-644.4, -8.2), -.3)): p = shapely.ops.nearest_points(open_, Point(q))[0]; q = (p.x, p.y); m.spot('vendor', *q, Z(q), a, what='stand')
    for i in range(60):
        for j in range(60):
            a = 18.+1.15*i+r.uniform(-.3, .3); b = -19.-1.15*j+r.uniform(-.3, .3); q = xy(a, b)
            if a > 60 or b < -72 or (i+j) % 2 or not pr.contains(Point(q)): continue
            n += 1; m.spot('crowd', *q, Z(q), toward(q)+r.uniform(-.2, .2))
    # where groups form before the march: points far from each other, more of them near the stage
    C = []; big = max(polys(F.difference(stage.buffer(3.)).buffer(-2.)), key=lambda p: p.area); pb = shapely.prepared.prep(big); x0, y0, x1, y1 = big.bounds
    while len(C) < 4000:
        q = (r.uniform(x0, x1), r.uniform(y0, y1))
        if pb.contains(Point(q)): C.append(q)
    G = [min(C, key=lambda q: abs(hypot(q[0]-x, q[1]-y)-13.))]
    while len(G) < 28: G.append(max(C, key=lambda q: min(hypot(q[0]-g[0], q[1]-g[1]) for g in G)/(1+.022*hypot(q[0]-x, q[1]-y))))
    for q in G: m.spot('gather', *q, Z(q), toward(q)+r.uniform(-.25, .25), r=round(min(4., big.exterior.distance(Point(q)) if hasattr(big, 'exterior') else 3.)+1., 1))
    print('nearest gather points', round(min(hypot(a[0]-b[0], a[1]-b[1]) for i, a in enumerate(G) for b in G[:i]), 1)); return n
def walkways(m):
    """main walking lines over the square"""
    W_ = lambda L: m.path([(x, y, gnd(x, y)+.03) for x, y in L])
    W_([(-655, -58), (-641, -70), (-628, -76), (-610, -74), (-600, -76), (-589, -92)]); W_([(-628, -76), (-601.5, -60), (-601, -30), (-594, 0), (-590, 14)]); W_([(-655, -58), (-649, -30), (-642, -4), (-638, 18)]); W_([(-637.4, -4.5), (-623.5, -8), (-622, 10), (-619, 24), (-604, 20.5), (-590, 17), (-575, 13.5)]); W_([(-601, -30), (-580, -12), (-566, 4), (-575, 13.5)]); W_([(-641, -70), (-650, -74)]); W_([(-638, 18), (-630, 28), (-619, 24)])
    for x, y, a in ((-628, -76, 1.2), (-640, 0, -1.2), (-596, 8, -1.8), (-560, 10, 2.8)): m.spot('view', x, y, gnd(x, y)+.03, a)
def far(m):
    g = m.group('lod', near=230, far=900, cast=False)
    for o in TR['frame']:
        if abs(o['h']-2.6) < .01: a, b = o['p']; c = lerp(a, b, .5); L = hypot(b[0]-a[0], b[1]-a[1]); an = math.atan2(b[1]-a[1], b[0]-a[0]); z = gnd(*c); h = 3.9 if a[0] > -600 else 3.4; g.box(WSTEEL, c[0], c[1], z+h-.3, L+.3, .16, .3, an, 'nst'); [g.box(WSTEEL, p[0], p[1], z, .3, .16, h-.3, an, 'nsew') for p in (a, b)]
    for x, y in TREES: z = gnd(x, y)-1.1; g.ball(plain(0, srgb('#43582a')), x, y, z+3.35, 1.45, 8, 1.3); g.box(plain(0, srgb('#54483a')), x, y, z, .14, .14, 2.2, 0, 'nsew')
    for p in SOL('glasshouse'): z = gnd(p.centroid.x, p.centroid.y); g.prism(plain(1, srgb('#9dbdb4')), p, z, z+4, bottom=False)
    for p in SOL('planter'): z = gnd(p.centroid.x, p.centroid.y); g.prism(plain(0, srgb('#c9c5ba')), p, z, z+.45, top=plain(0, srgb('#5d7438')), bottom=False)
    for p in SOL('bench'): z = gnd(p.centroid.x, p.centroid.y); g.prism(plain(0, srgb('#85735f')), p, z, z+.42, bottom=False)
    zg = gnd(GO.centroid.x, GO.centroid.y); g.flat(plain(0, srgb('#5f7440')), Polygon(offset_path(ring(GO), -2.4, True)), zg-1.05); g.sweep(plain(0, srgb('#85735f')), ring(GO), [(-2.4, zg-1.2), (-1.6, zg-.8), (-.8, zg-.4), (0, zg+.02)][::-1] if False else [(0, zg+.02), (-.8, zg-.38), (-1.6, zg-.78), (-2.4, zg-1.2)], True, False)
def build(path=None, quiet=False):
    m = Model('habima_square', -603., -34., H0, replaces=['habima_park', 43569]); m.extra['cut'] = [dict(k=k, r=[[round(a, 2), round(b, 2)] for a, b in ring(p)], z=z) for k, p, z in [('garden', GO, -1.2), ('pool', POOL, -.05)]+[('stairs', s, -3.6) for s in STAIRS]+[('ramp', P_(o['r']), -3.4) for o in RAMPS]]
    paving(m); garden(m); pool(m); frames(m); benches(m); planters(m); glasshouses(m); stairs_down(m); ramps(m); sculpture(m); lights(m); kiosk(m); n = protest(m); walkways(m); far(m); print('crowd spots', n)
    m.extra['lights'] = [dict(x=round(x-m.ox, 1), y=round(gnd(x, y)+h, 1), z=round(-(y-m.oy), 1), r=r, c=list(c)) for x, y, h, r, c in LIGHTS]; print(len(LIGHTS), 'lights')
    m.zone('habima_square', -662, -112, H0-2, -552, 34, H0+20, indoor=False, sound='square'); save_pack(m, quiet, path); return m
if __name__ == '__main__': build(sys.argv[1] if len(sys.argv) > 1 else None)
