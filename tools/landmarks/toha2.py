"""ToHa 2, the tallest tower one sees from Kaplan Street: a pack of its own, because its near version must follow its own place.
  python3 tools/landmarks/toha2.py     -> game/assets/landmarks/toha2.pack.json (then: node tools/landmarks/far.mjs, where that exists)"""
import kaplan_towers as K
from kaplan_towers import *
OX, OY = 888., 35.; OZ = round(float(T(OX, OY)), 2); M = K.M = Model('toha2', (OX, OY, OZ)); LOD = 0
# ------------------------------------------------------------------ ToHa 2 (Yigal Alon / Totzeret HaAretz): foot and top of its ten edges, clockwise from the west; map metres, read from the lean of the 2026 aerial photo
TOHA = [((829, 31), (855, 33)), ((868, 60), (876, 59)), ((890, 64), (892, 61.5)), ((910, 62), (908, 60)), ((923, 57), (921, 52)), ((918, 45), (922.5, 29)), ((909, 37), (918, 26)), ((890, 22), (896, 10)), ((872.5, 9), (877, 8)), ((837, 21.5), (855.4, 32.4))]
def toha2():
    """298 m, 77 floors, a leaning body: wide foot in the west, the top stands out over the foot in the south-east. Bright metal bands on every floor"""
    Y0 = -5.75; Y1 = Y0+298; gl = 11.; fh = 3.85; n = round((Y1-2.4-Y0-gl)/fh); fh = (Y1-2.4-Y0-gl)/n; SIL = lin('#cfd2d1'); step = 1 if not LOD else 6; r = random.Random(77)
    plan = lambda y: [(a[0]+(b[0]-a[0])*(y-Y0)/298-888, 35-a[1]-(b[1]-a[1])*(y-Y0)/298) for a, b in TOHA]; E = range(len(TOHA)); D = lambda q, i: math.dist(q[i], q[(i+1) % len(q)])
    with M.push(0, -OZ, 0):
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
if __name__ == '__main__':
    for LOD in (0, 1): M.group('tower_far' if LOD else 'tower'); toha2()
    for g, k in list(M.parts): M.opt.setdefault(g, {}); M.opt[g].update(dict(near=900.) if g.endswith('_far') else dict(far=900.))
    M.replaces = [9650]; M.write(); index_add('toha2')
