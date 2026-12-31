"""The strip along the sea (region 1): water line, beach, breakwaters, marina, cliff and the deck of Kikar Atarim, and heights finer than the raster of 32 m.
   REGION=1 python coast.py [picture.png]      topo_all.png, houses, inputs/coast.json, roads.pkl -> terrain.pkl (nodes every 32 m), coast.pkl (zones, a height raster of 4 m for each)
Every zone has its own height raster that goes on beyond its edge: where two zones meet at different heights there is a wall or a flight of steps. T(x, y) of the game is one height per place: the raster
of 32 m plus, near the coast, blocks of 9 x 9 corrections every 4 m (tx, tf in the pack). Metres above the sea here; game level 0 = 20 m, so the water lies at -20."""
import os, sys, json, math, pickle, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, shapely, cv2
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from PIL import Image
import region, gis
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get('WORK', region.R['work']); CELL, N, F = 32., 8, 4.; X0, Y0, NX, NY = region.R['grid']; H0 = 20.
XF, YF = X0+np.arange((NX-1)*N+1)*F, Y0+np.arange((NY-1)*N+1)*F; GX, GY = np.meshgrid(XF, YF)
ATARIM = 12.7; ROADLOW = 7.4; PIER = .95; QUAY = 2.4; BASIN = -3.4; TREAD, STEPS = .8, 5                          # deck, street under it, piers, quays, bed of the marina; seat steps down to the sand
SAND = ((0, 3, 7, 12, 20, 35, 55, 80, 140), (0, .24, .58, .95, 1.3, 1.6, 1.85, 2.02, 2.25))                      # metres from the water line -> height
BED = ((0, 4, 9, 17, 28, 40, 56, 90, 140, 220, 350, 520), (0, .30, .62, 1.0, 1.2, 1.25, 1.6, 2.4, 3.3, 4.5, 6.4, 8.4))
BANDS = [((77,116,1),2.0),((104,145,25),2.9),((117,161,40),3.3),((135,176,58),3.67),((151,191,79),3.98),((160,199,92),4.3),((168,207,101),4.7),((187,222,128),5.1),((206,237,157),5.75),((213,238,154),6.38),((222,238,150),6.98),((229,240,148),7.54),((236,240,145),8.04),((239,234,142),8.4),((241,225,138),8.85),((243,216,137),9.6),((242,206,132),11.2),((231,190,111),12.9),((221,175,90),15.0),((210,160,73),17.7),((188,132,39),20.1)]   # colours of the relief map, height = median of the measured houses in the band
def polys(g, a=.5): return [] if g is None or g.is_empty else ([g] if g.area > a else []) if g.geom_type == 'Polygon' else [p for q in getattr(g, 'geoms', []) for p in polys(q, a)]
def lines(g): return [] if g.is_empty else [g] if g.geom_type in ('LineString', 'LinearRing') else [l for q in getattr(g, 'geoms', []) for l in lines(q)]
# ------------------------------------------------------------------ zones
def zones():
    J = json.load(open(os.path.join(HERE, 'inputs/coast.json'))); U = lambda k: unary_union([shapely.make_valid(Polygon(p)) for p in J[k]]); D = region.DATA; ALL = box(X0-50, Y0-50, X0+NX*CELL, Y0+NY*CELL); rock, basin = U('rock').intersection(D), U('basin').buffer(0)
    land = unary_union([U('land'), box(-1100, -2600, 0, 2900), rock.buffer(.05), basin.buffer(.05)]).buffer(7).buffer(-7).intersection(ALL); pier = unary_union([shapely.make_valid(p['g']) if p['g'].geom_type == 'Polygon' else p['g'].buffer(1.35, cap_style='square') for p in infra('pier')]).intersection(basin.buffer(2))
    mole = unary_union([p for p in polys(rock) if p.distance(basin) < 6]); quay = mole.intersection(basin.buffer(9.5)).difference(basin).buffer(-.4).buffer(.4); rock = rock.difference(quay.buffer(.02)); sand = unary_union([U('sand'), Polygon(J['hilton']).intersection(land)]).intersection(land).difference(rock.union(quay).union(basin).buffer(.02)); sand = unary_union(polys(sand, 60))
    deck = Polygon(J['deck']); dry = land.difference(unary_union([sand, rock, quay, basin])); dry = unary_union(polys(dry, 40)); rest = land.difference(unary_union([sand, rock, quay, basin, dry])); rock = unary_union([rock]+polys(rest, .5)); sea = ALL.difference(land)
    Z = dict(land=dry, sand=sand, rock=rock, quay=quay, basin=basin.difference(rock.union(dry)), sea=sea, pier=pier, deck=deck); print({k: round(g.area) for k, g in Z.items()}); return Z
def infra(k):
    from geo import load
    return [r for r in load('infrastructure') if r['class'] == k and r['g'].intersects(region.DATA)]
# ------------------------------------------------------------------ relief map -> smooth heights
def relief():
    """harmonic surface between the lines where two colour bands meet, on the raster of the picture; None-free (land goes on under the sea)"""
    im = np.array(Image.open(gis.G+'topo_all.png').convert('RGB')).astype(int); K, V = np.array([b[0] for b in BANDS]), np.array([b[1] for b in BANDS]); d = np.stack([((im-k)**2).sum(2) for k in K], 2); idx = np.where(d.min(2) < 260, d.argmin(2), -1); ok = idx >= 0
    thr = (V[:-1]+V[1:])/2; S = idx.shape; val, cnt = np.zeros(S, np.float32), np.zeros(S, np.float32)
    for a, b in ((np.s_[:, :-1], np.s_[:, 1:]), (np.s_[:-1, :], np.s_[1:, :])):
        p, q = idx[a], idx[b]; m = (p >= 0) & (q >= 0) & (p != q); up = lambda i: thr[np.clip(i, 0, len(thr)-1)]
        for s, x in ((a, np.where(p < q, up(p), up(p-1))), (b, np.where(q < p, up(q), up(q-1)))): v, c = val[s], cnt[s]; v[m] += x[m]; c[m] += 1
    f = cnt > 0; val[f] /= cnt[f]; E = np.where(ok, V[idx], 0).astype(np.float32); E[f] = val[f]; w = ok.astype(np.float32); i = np.clip(idx, 0, None); lo, hi = np.concatenate([[V[0]-.6], thr])[i], np.concatenate([thr, [V[-1]+2.5]])[i]
    for r, n in ((9, 60), (5, 120), (3, 200), (1, 500)):
        k = cv2.getGaussianKernel(2*r+1, r/1.6).astype(np.float32); B = np.maximum(cv2.sepFilter2D(w, -1, k, k, borderType=cv2.BORDER_REFLECT), 1e-6)
        for _ in range(n): G = cv2.sepFilter2D(E*w, -1, k, k, borderType=cv2.BORDER_REFLECT)/B; E = np.where(ok & ~f, np.clip(G, lo, hi), E).astype(np.float32)
    j = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); return E[tuple(j)], ok
def sample(A, x, y):
    x0, y0, x1, y1 = region.R['relief']; H, Wd = A.shape; u = np.clip((np.asarray(x)-x0)/(x1-x0)*Wd-.5, 0, Wd-1.001); v = np.clip((y1-np.asarray(y))/(y1-y0)*H-.5, 0, H-1.001); i, j = u.astype(int), v.astype(int); a, b = u-i, v-j
    return (A[j, i]*(1-a)+A[j, i+1]*a)*(1-b)+(A[j+1, i]*(1-a)+A[j+1, i+1]*a)*b
def tri(g, x, y, x0=X0, y0=Y0, c=CELL):
    """triangles split along the falling diagonal, as in terrain.T and city.js"""
    x, y = np.asarray(x, float), np.asarray(y, float); u = np.clip((x-x0)/c, 0, g.shape[1]-1.0001); v = np.clip((y-y0)/c, 0, g.shape[0]-1.0001); i, j = u.astype(int), v.astype(int); p, q = u-i, v-j; a, b, d, e = g[j, i], g[j, i+1], g[j+1, i], g[j+1, i+1]
    return np.where(p+q < 1, a+p*(b-a)+q*(d-a), e+(1-p)*(d-e)+(1-q)*(b-e))
def smooth(t, a, b): s = np.clip((t-a)/(b-a), 0, 1); return s*s*(3-2*s)
def within(g, pad=0.):
    q = g.buffer(pad) if pad else g; shapely.prepare(q); return shapely.contains_xy(q, GX, GY)
def far(M): return nd.distance_transform_edt(~M)*F                                      # metres to the nearest node of a mask
def dist(g):
    """metres from every node to a shape (0 inside): exact near it, from the raster farther away"""
    M = within(g); d = far(M).astype(float) if M.any() else np.full(GX.shape, 0.); m = (d < 45) & ~M; shapely.prepare(g); d[m] = shapely.distance(g, shapely.points(GX[m], GY[m])); return d
# ------------------------------------------------------------------ heights
def land_field(Z, E, ok):
    """the ground of the land: coarse nodes every 32 m, and the fine raster that follows slopes the coarse one cannot hold"""
    hs = [(b['g'].representative_point(), b['min_height']) for b in gis.layer(513) if b['min_height'] and 1.2 < b['min_height'] < 40 and b['g'].area > 40]; P = np.array([(p.x, p.y, m) for p, m in hs]); r = P[:, 2]-sample(E, P[:, 0], P[:, 1]); good = np.abs(r) < 2.6; P, r = P[good], r[good]; T = cKDTree(P[:, :2]); print('houses with a level', len(P), 'beside the relief', np.percentile(r, [10, 50, 90]).round(2))
    def bias(x, y):
        d, i = T.query(np.stack([np.ravel(x), np.ravel(y)], 1), k=24, distance_upper_bound=220.); w = np.where(np.isfinite(d), np.exp(-np.where(np.isfinite(d), d, 0)**2/(2*70.**2)), 0); v = np.where(np.isfinite(d), np.append(r, 0)[np.minimum(i, len(r))], 0); return ((w*v).sum(1)/(w.sum(1)+1.5)).reshape(np.shape(x))
    Ef = sample(E, GX, GY)+bias(GX, GY); land = within(Z['land'], -3.); m = land.astype(np.float32); s = 13./F; g = nd.gaussian_filter(np.where(land, Ef, 0), s); w = nd.gaussian_filter(m, s); j = nd.distance_transform_edt(w < .02, return_distances=False, return_indices=True); L = (g/np.maximum(w, 1e-6))[tuple(j)][::N, ::N].copy()
    # at the seam the neighbour's ground counts: copied where it is responsible, faded out over 160 m
    n = region.NEXT; T0 = pickle.load(open(n['work']+'terrain.pkl', 'rb')); x0, y0, nx, ny = n['grid']; ys = Y0+np.arange(NY)*CELL; xs = X0+np.arange(NX)*CELL; k = int(round((region.SEAM-X0)/CELL)); inside = (ys >= y0) & (ys <= y0+(ny-1)*CELL); jj = np.clip(((ys-y0)/CELL).round().astype(int), 0, ny-1); t0 = lambda x: T0[jj, int(round((x-x0)/CELL))]+H0
    D = t0(region.SEAM)-L[:, k]; e = np.where(ys < y0, y0-ys, np.where(ys > y0+(ny-1)*CELL, ys-y0-(ny-1)*CELL, 0)); D = D*np.exp(-e/130.); print('step to the neighbour at the seam before the blend', np.percentile(np.abs(D), [50, 90, 100]).round(2)); L += D[:, None]*(1-smooth(region.SEAM-xs, 0, 160))[None]
    for i in range(k, NX):
        if xs[i] <= x0+(nx-1)*CELL: L[inside, i] = t0(xs[i])[inside]
    C = tri(L, GX, GY); belt = smooth(260-dist(Z['sea'].buffer(3)), 0, 70); d = Ef-C; big = nd.gaussian_filter(np.abs(d)*land, 2.5)/np.maximum(nd.gaussian_filter(m, 2.5), .05); w = smooth(big, .22, .55)*belt; return L, C+w*d, C, w
def grade(Z, zl, w, C):
    """streets and the paths below the cliff are level across: their axis gives the height, the ground beside runs into it"""
    R = pickle.load(open(W+'roads.pkl', 'rb'))['roads']; Q = []; val = lambda x, y: tri(zl, x, y, c=F); near = Z['sand'].buffer(26); shapely.prepare(near)
    for r in R:
        g = r['g']; path = r['lanes'] == 0; low = path and r['k'] in ('footway', 'cycleway', 'path') and g.length > 30 and g.intersection(near).length > .4*g.length
        if path and not low or r['k'] == 'service' and r['tun'] or g.length < 6: continue
        s = np.arange(0, g.length+.1, 4.); p = shapely.get_coordinates(shapely.line_interpolate_point(g, s)); t = np.gradient(p, axis=0) if len(p) > 1 else np.zeros_like(p); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1)
        if low: h = np.min([val(p[:, 0]+n[:, 0]*o, p[:, 1]+n[:, 1]*o) for o in (-4, -2, 0, 2)], 0)
        else: h = np.mean([val(p[:, 0]+n[:, 0]*o, p[:, 1]+n[:, 1]*o) for o in (-5, -2.5, 0, 2.5, 5)], 0)
        h = nd.gaussian_filter1d(h, 14/4., mode='nearest'); keep = np.ones(len(s), bool)
        for a, b in r['tun']: keep &= ~((s > a*g.length+6) & (s < b*g.length-6))
        Q += [(x, y, z, 4.2 if low else r['w']/2+2.6) for (x, y), z, k in zip(p, h, keep) if k]
    Q = np.array(Q); T = cKDTree(Q[:, :2]); m = (w > .01) | (nd.maximum_filter(w, 9) > .01); x, y = GX[m], GY[m]; d, i = T.query(np.stack([x, y], 1), k=14, distance_upper_bound=20.); f = np.isfinite(d); q = Q[np.minimum(i, len(Q)-1)]; a = np.where(f, 1-smooth(np.where(f, d, 99)-q[..., 3], 0, 8.), 0); s = (a**2).sum(1); h = (a**2*q[..., 2]).sum(1)/np.maximum(s, 1e-6); k = a.max(1); out = zl.copy(); out[m] = zl[m]*(1-k)+np.where(k > 0, h, 0)*k; return out
def heights(Z):
    E, ok = relief(); L, zl, C, w = land_field(Z, E, ok); zl = grade(Z, zl, w, C); low = dist(Z['sand']); s0 = np.interp(dist(unary_union([Z['sea'], Z['basin']])), *SAND); zl = np.where(GY < -480, s0+(zl-s0)*smooth(low, -1, 11), np.maximum(zl, np.where(low < 14, s0+.5, -99)))     # in the south a bank instead of steps
    z = {}; sea = Z['sea']; rnd = np.random.RandomState(5).uniform(-1, 1, GX.shape)
    dw = dist(sea.union(Z['basin']))                                                     # inland of the water line
    dl = dist(unary_union([Z['land'], Z['sand'], Z['rock'], Z['quay']])); dr = dist(Z['rock']); z['sand'] = np.interp(dw, *SAND); bed = -np.interp(dl, *BED); z['sea'] = np.maximum(bed, np.where(dr < 12, -.35-.6*dr, -99)); z['basin'] = np.full(GX.shape, BASIN); z['land'] = zl
    out = dist(sea.union(Z['sand']).union(Z['basin'])); wide = out > 0; g = dist(Z['land'].union(Z['quay'])); t = out/np.maximum(out+g, .1); mound = -.35+np.minimum(out*.46, 3.0)+rnd*.2; edge = -.35+t*(np.where(dist(Z['quay']) < dist(Z['land']), QUAY, zl)+.35)+rnd*.12*(t < .9); z['rock'] = np.maximum(np.where(g < 14, edge, mound), np.where(Z_near(Z['sand']), z['sand']-.05, -9)); z['rock'] = np.maximum(z['rock'], z['sea'])
    z['quay'] = QUAY+(zl-QUAY)*np.exp(-dist(Z['land'])/9.); z['pier'] = np.full(GX.shape, PIER); z['deck'] = np.full(GX.shape, ATARIM)
    s, q = (GX+1501)*-.894+(GY-1407)*.447, np.abs((GX+1501)*.447+(GY-1407)*.894); k = (1-smooth(s, 1, 22))*(1-smooth(q, 14, 26)); z['deck'] += (np.clip(zl, ATARIM-1.6, ATARIM)-ATARIM)*k          # the tongue towards Ben Gurion boulevard comes down to the pavement of HaYarkon: everywhere else the edge is 1 to 1.5 m high and nobody gets up
    return L, z, w
def Z_near(g): return dist(g) < 5
def run():
    Z = zones(); L, z, w = heights(Z); T = z['sea'].copy()                               # one height per node: the zone in which it lies
    for k in ('sea', 'basin', 'land', 'sand', 'rock', 'quay', 'deck', 'pier'):
        m = within(Z[k], 2.6 if k == 'pier' else .01); T[m] = z[k][m]
    d = dist(Z['sand']); m = within(Z['land']) & (d < STEPS*TREAD) & (GY > -480); T[m] = (z['sand']+(z['land']-z['sand'])*np.minimum(1, (d/TREAD+.5)/STEPS))[m]      # the flight of steps
    g = T[::N, ::N].copy(); q = smooth(dist(unary_union([Z['land'], Z['sand'], Z['rock'], Z['quay'], Z['basin']])), 40, 64); T += q*(tri(g, GX, GY)-T)                     # the open bed needs no fine heights
    c = T-tri(g, GX, GY); S = np.lib.stride_tricks.sliding_window_view(c, (N+1, N+1))[::N, ::N]; fine = np.abs(S).max((2, 3)) > .03
    # no correction on the edge towards a cell without a block
    free = np.zeros(c.shape, bool)
    for j, i in zip(*np.nonzero(~fine)): free[j*N:j*N+N+1, i*N:i*N+N+1] = True
    c[free] = 0; m = free & within(Z['land']); z['land'][m] = tri(g, GX, GY)[m]; tx = np.zeros((NY, NX), np.uint16); tf = []
    for j, i in zip(*np.nonzero(fine)): tf.append(np.round(c[j*N:j*N+N+1, i*N:i*N+N+1]*100)); tx[j, i] = len(tf)
    tf = np.array(tf, np.int16); print('nodes', g.shape, 'cells with fine heights', len(tf), 'of', NX*NY, 'largest correction', np.abs(tf).max()/100, 'm'); pickle.dump((g-H0).astype(np.float32), open(W+'terrain.pkl', 'wb'))
    slope = np.abs(z['land']-tri(L, GX, GY)); S = np.lib.stride_tricks.sliding_window_view(slope, (N+1, N+1))[::N, ::N].max((2, 3)) > .03; pickle.dump(dict(Z=Z, z={k: (v-H0).astype(np.float32) for k, v in z.items()}, tx=tx, tf=tf, detail=S), open(W+'coast.pkl', 'wb')); return Z, z, T
# ------------------------------------------------------------------ for the later steps
class Shore:
    """heights of the zones in game levels, triangles as in terrain.T"""
    def __init__(self):
        K = pickle.load(open(W+'coast.pkl', 'rb')); self.Z, self.z, self.tx, self.detail = K['Z'], K['z'], K['tx'], K['detail']; self.T = tri(pickle.load(open(W+'terrain.pkl', 'rb')), GX, GY); c = np.zeros_like(self.T)
        for j, i in zip(*np.nonzero(self.tx)): c[j*N:j*N+N+1, i*N:i*N+N+1] = K['tf'][self.tx[j, i]-1]/100
        self.T += c                                          # T of the game on the raster of 4 m
    def at(self, k, x, y):
        g = self.z[k]; u = min(max((x-X0)/F, 0), g.shape[1]-1.001); v = min(max((y-Y0)/F, 0), g.shape[0]-1.001); i, j = int(u), int(v); u -= i; v -= j; a, b, c, d = g[j, i], g[j, i+1], g[j+1, i], g[j+1, i+1]; return float(a+u*(b-a)+v*(c-a) if u+v < 1 else d+(1-u)*(c-d)+(1-v)*(b-d))
    def cell(self, x, y): i, j = int((x-X0)//CELL), int((y-Y0)//CELL); return (bool(self.tx[j, i]), bool(self.detail[j, i])) if 0 <= j < NY-1 and 0 <= i < NX-1 else (False, False)
    def step(self, k, x, y): a, b = self.at('sand', x, y), self.at('land', x, y); return a+(b-a)*(k+1)/(STEPS+1)              # level of seat step k, 0 at the sand
def treads(Z):
    """the seat steps: [polygon of step k]"""
    S = Z['sand'].intersection(box(-9999, -480, 9999, 9999)); R = [S.buffer(k*TREAD, join_style='mitre', mitre_limit=2) for k in range(STEPS+1)]; free = Z['land'].difference(Z['deck']).intersection(box(-9999, -478, 9999, 9999)); return [R[k+1].difference(R[k]).intersection(free) for k in range(STEPS)]
def lower(roads):
    """the street under Kikar Atarim: cut where it goes under the deck and where its ramp in the south has come up again; the part between gets low = True"""
    out = []
    for r in roads:
        if r['name'] != 'אליעזר פרי' or not r['tun'] or not r['lanes']: out.append(r); continue
        L = r['g'].length; a, b = r['tun'][0]; south = r['g'].coords[0][1] > r['g'].coords[-1][1]; ramp = 95./L; a, b = (a, min(1., b+ramp)) if south else (max(0., a-ramp), b); C = sorted({0., a, b, 1.}); C = [c for i, c in enumerate(C) if not i or (c-C[i-1])*L > 2]; C[-1] = 1.
        for p, q in zip(C[:-1], C[1:]):
            from shapely.ops import substring
            n = dict(r, id=r['id']+'/%.2f' % p, g=substring(r['g'], p, q, normalized=True), tun=[], bri=[], cov=[], con=[(c, (t-p)/(q-p)) for c, t in r['con'] if p-1e-6 <= t <= q+1e-6]); n['con'] = ([] if p == 0 else [((r['id'], round(p, 3)), 0.)])+n['con']+([] if q == 1 else [((r['id'], round(q, 3)), 1.)]); n['low'] = abs(p-a) < 1e-6; out.append(n)
    print('streets with a lower part', sum(bool(r.get('low')) for r in out)); return out
def low_level(r, T):
    """game level of the lower street along its line: level under the deck, then up to the plateau in the south"""
    g = r['g']; L = g.length; south = g.coords[0][1] > g.coords[-1][1]; p = lambda s: g.interpolate(min(max(s, 0), L)); up = 95.; n, e = (p(-1), p(L)) if south else (p(L), p(0)); zn, ze = min(T(n.x+2, n.y+7), ROADLOW-H0+.5), T(e.x, e.y); s_ = [0, L-up, L] if south else [0, up, L]; z_ = [zn, ROADLOW-H0, ze] if south else [ze, ROADLOW-H0, zn]
    def z(s):
        d = (s-(L-up))/up if south else (up-s)/up
        if d > 0: t = min(d, 1); return ROADLOW-H0+(ze-ROADLOW+H0)*(t*t*(3-2*t)*.35+t*.65)
        t = min(1, (s if south else L-s)/(L-up)); return zn+(ROADLOW-H0-zn)*t
    return z
if __name__ == '__main__':
    Z, z, T = run()
    if len(sys.argv) > 1:
        k = nd.zoom(T, 2, order=1); gy, gx = np.gradient(k, F/2); s = np.clip(.72-.9*gx+.7*gy, 0, 1.3); c = np.zeros(k.shape+(3,)); stops = [(-9, (40, 80, 120)), (-.4, (110, 170, 190)), (0, (235, 222, 180)), (3, (225, 215, 170)), (6, (170, 195, 130)), (12, (200, 180, 120)), (20, (170, 120, 80)), (30, (150, 110, 90))]
        for n in range(3): c[..., n] = np.interp(k, [a for a, _ in stops], [b[n] for _, b in stops])
        im = Image.fromarray(np.uint8(np.clip(c*s[..., None], 0, 255))[::-1]); im.save(sys.argv[1]); print(im.size)
