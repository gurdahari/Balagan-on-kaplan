"""Whole-map check of game/assets/city/city.pack.json: is every street usable, does nothing stand in the way, is the ground closed, can people walk everywhere?
  python check.py [pack] [--list 20] [--doors doors.json]      numbers per test, the worst places with coordinates (x east, y north)
Uses the same rules as the game: 1 m surface raster (ground.js), lane test and flow (cars.js), collision sizes (props.js)."""
import sys, os, math, json, collections, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import region
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..')); sys.path.insert(0, HERE)
from pack import read_pack
R = dict(tree=.28, lamp=.15, lamp2=.1, lampH=.35, pole=.14, hydrant=.14, bollard=.08, fountain=.17, busflag=.06, sign=.05, motopark=.05, wc=1.25, bin=.26, bench=.55, planter=.5, cabinet=.4, news=.9, shelter=1.3, recycling=.9, greenbin=.8, cage=.75, board=.5, artwork=.55, cooler=.35, busstop=.9, bikerack=.6, bikeshare=.9, escooters=.5, moto=.7, ebike=.5, playground=1.2, atm=0.)   # rough half sizes
ROAD = lambda c: (c < 2) | (c == 35)
class City:
    def __init__(s, f):
        s.m, s.b = read_pack(f); b, m = s.b, s.m; s.play = m['play']; gt = b['gt'].reshape(-1, 6).astype(int); gv = b['gv'].reshape(-1, 2).astype(float); P = np.zeros((len(gv), 2)); H = b['gh'].astype(float)/1000
        for i, j, v0, nv, _, _ in gt: P[v0:v0+nv] = gv[v0:v0+nv]/200-2+[i*128, j*128]
        s.P, s.H, s.L = P, H, b['gl'].astype(int); T = np.concatenate([b['gi'][i0:i0+ni].reshape(-1, 3).astype(int)+v0 for _, _, v0, _, i0, ni in gt]); s.T = T; s.raster(); s.links(); s.props = {}
        pp = np.concatenate([b['pp'].reshape(-1, 2)/20., b['pa'].reshape(-1, 2)/1000.], 1)
        for name, k, n in m['props']: s.props[name] = pp[k:k+n]
        s.park = b['park'].reshape(-1, 4); s.pn = b['pn'].reshape(-1, 2)/20.; s.pe = b['pe'].reshape(-1, 4).astype(int); s.houses()
    def raster(s, px=1.):
        """like ground.js raster()"""
        x0, y0, x1, y1 = s.play; s.gx, s.gz = x0-20, -y1-20; W = int(math.ceil(x1-x0))+40; H = int(math.ceil(y1-y0))+40; g = np.full((H, W), 255, np.uint8); T, P, L = s.T, s.P, s.L; low = s.H[T].mean(1) < -.3; ok = L[T[:, 0]] != 37
        for ps in (0, 1):
            for a, b, c in T[ok & (low == bool(ps))]:
                x = np.array([P[a, 0], P[b, 0], P[c, 0]])-s.gx; z = -np.array([P[a, 1], P[b, 1], P[c, 1]])-s.gz; mz = max(0, math.ceil(z.min()-.5)); Mz = min(H-1, math.floor(z.max()-.5))
                if x.max() < 0 or x.min() > W: continue
                for r in range(mz, Mz+1):
                    pz = r+.5; q = []
                    for u, v in ((0, 1), (1, 2), (2, 0)):
                        if (z[u] <= pz < z[v]) or (z[v] <= pz < z[u]): q.append(x[u]+(pz-z[u])/(z[v]-z[u])*(x[v]-x[u]))
                    if len(q) < 2: continue
                    a0 = max(0, math.ceil(min(q)-.5)); a1 = math.ceil(min(W, max(q)-.5)-1e-9)
                    if a1 > a0:
                        if ps: t = g[r, a0:a1]; t[t == 255] = L[a]
                        else: g[r, a0:a1] = L[a]
        s.grid = g
    def surf(s, x, y): i = np.floor(np.asarray(x)-s.gx).astype(int); j = np.floor(-np.asarray(y)-s.gz).astype(int); ok = (i >= 0) & (j >= 0) & (i < s.grid.shape[1]) & (j < s.grid.shape[0]); return np.where(ok, s.grid[np.clip(j, 0, s.grid.shape[0]-1), np.clip(i, 0, s.grid.shape[1]-1)], 255)
    def links(s):
        b, m = s.b, s.m; lm = b['lm'].reshape(-1, 15); lp = b['lp'].reshape(-1, 3); ip = io = 0; s.K = []; s.nx = b['nx'].reshape(-1, 4)
        for r in lm:
            n, no = int(r[2]), int(r[3]); p = lp[ip:ip+n]; o = b['lo'][io:io+no]; ip += n; io += no; q = np.hypot(*np.diff(p[:, :2], axis=0).T); S = np.concatenate([[0], np.cumsum(q)])
            s.K.append(dict(a=int(r[0]), b=int(r[1]), p=p.astype(float), S=S, len=float(r[10]), o=o.astype(float), two=int(r[4]), cls=m['classes'][int(r[5])], name=m['names'][int(r[6])][0], w=float(r[8]), mid=float(r[9]), low=bool((p[:, 2] < -.3).any())))
        s.out = collections.defaultdict(list); [s.out[l['a']].append(k) for k, l in enumerate(s.K)]
        for l in s.K: l['next'] = [k for k in s.out[l['b']] if not (s.K[k]['b'] == l['a'] and len(s.out[l['b']]) > 1)]
    def at(s, l, t, o): S = l['S']; i = np.clip(np.searchsorted(S, t, 'right')-1, 0, len(S)-2); d = (l['p'][i+1, :2]-l['p'][i, :2])/np.maximum(S[i+1]-S[i], 1e-6)[:, None]; return l['p'][i, :2]+d*(t-S[i])[:, None]+np.stack([d[:, 1], -d[:, 0]], 1)*np.asarray(o)[..., None], d
    def lanes(s):
        for l in s.K:
            l['open'] = []; l['share'] = []
            for o in l['o']:
                t = np.arange(4, l['len']-3, 3.)
                if l['low'] or l['cls'] == 'motorway' or l['len'] < 9 or not len(t): l['open'].append(True); l['share'].append(1.); continue
                a = np.ones(len(t), bool)
                for e in (-.75, 0, .75): p, _ = s.at(l, t, np.full(len(t), o+e)); a &= ROAD(s.surf(p[:, 0], p[:, 1]))
                l['share'].append(float(a.mean())); l['open'].append(a.mean() > .72)
        for l in s.K: l['go'] = any(l['open'])
        for _ in range(60):
            ch = False
            for l in s.K:
                n = s.nx[l['b']]
                if l['go'] and l['next'] and not any(s.K[k]['go'] for k in l['next']): l['go'] = False; ch = True
            if not ch: break
    def houses(s):
        b = s.b; ir = iv = 0; s.B = []; bv = b['bv'].reshape(-1, 2)/20.
        for k in range(len(b['bm'])):
            nr = int(b['bn'][ir]); ir += 1; rs = []
            for _ in range(nr): c = int(b['bn'][ir]); ir += 1; rs.append(bv[iv:iv+c]); iv += c
            s.B.append((rs, int(b['bm'][k][3]), int(b['bid'][k])))
def main():
    import shapely; from shapely import STRtree; from shapely.geometry import Polygon
    ap = argparse.ArgumentParser(); ap.add_argument('pack', nargs='?', default=os.path.join(os.environ.get('CITYOUT', region.R['out']), 'city.pack.json')); ap.add_argument('--list', type=int, default=6); ap.add_argument('--doors', default=os.path.join(HERE, 'inputs/doors%s.json' % (region.ID or ''))); a = ap.parse_args(); s = City(a.pack); s.lanes(); x0, y0, x1, y1 = s.play; ins = lambda p: (p[..., 0] > x0) & (p[..., 0] < x1) & (p[..., 1] > y0) & (p[..., 1] < y1)
    def say(t, n, of, L=()): print(f'{"ok  " if n == 0 else "    "}{t}: {n}'+(f' of {of}' if of is not None else '')); [print('        ', *q) for q in list(L)[:a.list]]
    # ---- lanes
    sh = [(round(l['len']), l['name'] or l['cls'], '%d,%d' % tuple(l['p'][len(l['p'])//2, :2]), 'share', l['share'][i]) for l in s.K for i, o in enumerate(l['open']) if not o]; say('lanes closed because they leave the asphalt', len(sh), sum(len(l['o']) for l in s.K), sorted(sh, reverse=True))
    ng = [(round(l['len']), l['name'] or l['cls'], '%d,%d' % tuple(l['p'][len(l['p'])//2, :2])) for l in s.K if any(l['open']) and not l['go']]; say('streets that only lead to closed ones', len(ng), len(s.K), sorted(ng, reverse=True))
    C, F, KL = [], [], []
    for k, l in enumerate(s.K):
        if l['low'] or l['cls'] == 'motorway': continue
        t = np.arange(.5, l['len'], 1.)
        for i, o in enumerate(l['o']):
            if l['open'][i] and len(t): p, d = s.at(l, t, np.full(len(t), o)); C.append(p); F.append(d); KL += [k]*len(t)
    C = np.concatenate(C); F = np.concatenate(F); KL = np.array(KL); lt = STRtree(shapely.points(C))
    # ---- things in lanes
    bad = []; allp = []
    for k, v in s.props.items():
        r = R.get(k, .3); P = np.array(v[:, :2]); allp += [(k, r, *p) for p in P]; q = lt.query(shapely.points(P), predicate='dwithin', distance=.95+r) if len(P) else [[]]
        for i in sorted(set(q[0])): bad.append((k, '%.1f,%.1f' % tuple(P[i])))
    say('things standing in a lane', len(bad), len(allp), [(dict(collections.Counter(b[0] for b in bad).most_common(8)),)]+bad)
    PK = s.park[s.park[:, 3] > 0]; rect = lambda p, L=2.2, W=.92: Polygon([(p[0]+math.cos(p[2])*u-math.sin(p[2])*v, p[1]+math.sin(p[2])*u+math.cos(p[2])*v) for u, v in ((-L, -W), (L, -W), (L, W), (-L, W))]); RC = [rect(p) for p in PK]; q = lt.query(RC, predicate='dwithin', distance=.9); n = np.bincount(q[0], minlength=len(RC)); ib = np.flatnonzero(n > 0); say('parked cars standing in a lane', len(ib), len(RC), ['%.1f,%.1f' % tuple(PK[i][:2]) for i in ib])
    ct = STRtree(RC); X = np.array([(p[2], p[3]) for p in allp]); hit = ct.query(shapely.points(X), predicate='dwithin', distance=.05); bad = [(allp[i][0], '%.1f,%.1f' % allp[i][2:4]) for i in sorted(set(hit[0]))]; say('things inside a parked car', len(bad), None, [(dict(collections.Counter(b[0] for b in bad).most_common(8)),)]+bad)
    H = [Polygon(r[0], r[1:]) for r, fl, _ in s.B if not fl & 512]; ht = STRtree(H); q = ht.query([c.buffer(-.15) for c in RC], predicate='intersects'); say('parked cars inside houses', len(set(q[0])), len(RC), ['%.1f,%.1f' % tuple(PK[i][:2]) for i in sorted(set(q[0]))])
    # ---- entrances
    if os.path.exists(a.doors):
        D = [d for d in json.load(open(a.doors)) if d[0] < len(s.B) and not s.B[d[0]][1] & 512]; Z = [Polygon([(d[1]+d[3]*u-d[4]*v, d[2]+d[4]*u+d[3]*v) for u, v in ((.1, -.7), (2., -.7), (2., .7), (.1, .7))]) for d in D]; dt = STRtree(Z); q = dt.query([shapely.Point(p[2:4]).buffer(max(.05, p[1]*.8)) for p in allp], predicate='intersects'); bad = [(allp[i][0], '%.1f,%.1f' % allp[i][2:4], 'house', s.B[D[j][0]][2]) for i, j in q.T]; say('things in front of an entrance', len(bad), len(D), [(dict(collections.Counter(b[0] for b in bad).most_common(8)),)]+bad)
        q = dt.query(RC, predicate='intersects'); say('parked cars in front of an entrance', len(set(q[0])), len(RC), ['%.1f,%.1f' % tuple(PK[i][:2]) for i in sorted(set(q[0]))])
    # ---- walking
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    pn, pe = s.pn, s.pe; n = len(pn); nc, lab = connected_components(coo_matrix((np.ones(len(pe)), (pe[:, 0], pe[:, 1])), shape=(n, n)), directed=False); L = np.hypot(*(pn[pe[:, 0]]-pn[pe[:, 1]]).T); w = np.bincount(lab[pe[:, 0]], weights=L, minlength=nc); say('walking net: separate parts', nc-1, None, [('length km', round(L.sum()/1000, 1), 'share of the largest part', round(w.max()/L.sum(), 3), 'nodes', n, 'edges', len(pe), 'crossings', int((pe[:, 2] > 0).sum()))]+[(round(w[k]), 'm', '%d,%d' % tuple(pn[np.flatnonzero(lab == k)[0]])) for k in np.argsort(-w)[1:a.list]])
    E = shapely.linestrings(np.stack([pn[pe[:, 0]], pn[pe[:, 1]]], 1)); side = pe[:, 2] == 0; et = STRtree(E); q = et.query(shapely.points(X), predicate='dwithin', distance=1.6); d = shapely.distance(E[q[1]], shapely.points(X[q[0]])); rr = np.array([p[1] for p in allp]); m = (d < rr[q[0]]+.32) & side[q[1]]; ids = sorted(set(q[0][m])); bad = [(allp[i][0], '%.1f,%.1f' % allp[i][2:4]) for i in ids]; say('things on a walking line', len(bad), len(allp), [(dict(collections.Counter(b[0] for b in bad).most_common(10)),)]+bad)
    q = ht.query(E, predicate='intersects'); say('walking lines through houses', len(set(q[0])), len(E), ['%d,%d' % tuple(pn[pe[i, 0]]) for i in sorted(set(q[0]))]); t = np.linspace(.1, .9, 5); M = pn[pe[:, 0]][:, None]*(1-t[None, :, None])+pn[pe[:, 1]][:, None]*t[None, :, None]; c = s.surf(M[..., 0], M[..., 1]); on = (c == 0).mean(1) > .5; say('pavement lines on the asphalt', int((on & side).sum()), int(side.sum()), ['%d,%d' % tuple(pn[pe[i, 0]]) for i in np.flatnonzero(on & side)])
    # ---- things in the middle of a pavement: free width beside them
    from scipy import ndimage as nd
    walk = np.isin(s.grid, (2, 3, 4, 5)); free = nd.distance_transform_edt(walk); mid = []
    for k, r, x, y in allp:
        if k in ('tree', 'lamp', 'lamp2', 'lampH', 'pole', 'sign', 'bin', 'cabinet', 'board', 'busflag', 'hydrant', 'planter', 'news', 'cage', 'greenbin', 'recycling') and x0 < x < x1 and y0 < y < y1:
            i, j = int(x-s.gx), int(-y-s.gz)
            if s.grid[j, i] == 2 and 1.4 < free[j, i] < 3.: mid.append((k, '%.1f,%.1f' % (x, y), round(float(free[j, i]), 1)))
    say('things in the middle of a pavement 3 to 6 m wide', len(mid), None, [(dict(collections.Counter(b[0] for b in mid).most_common(10)),)]+mid)
    # ---- closed ground
    cover = s.grid != 255; from PIL import Image, ImageDraw; im = Image.new('1', (cover.shape[1]*2, cover.shape[0]*2), 0); dr = ImageDraw.Draw(im)
    for r, fl, _ in s.B:
        for ring in r[:1]: dr.polygon([((x-s.gx)*2, (-y-s.gz)*2) for x, y in ring], fill=1)
    hb = np.asarray(im).reshape(cover.shape[0], 2, cover.shape[1], 2).any((1, 3)); gap = ~cover & ~hb; gap[:20] = gap[-20:] = 0; gap[:, :20] = gap[:, -20:] = 0; lab, k = nd.label(gap); sz = nd.sum(gap, lab, range(1, k+1)) if k else []; big = [i for i in np.argsort(-np.array(sz)) if sz[i] >= 3]; say('holes in the ground of 3 m2 and more', len(big), None, [('%d m2 at' % sz[i], '%d,%d' % (np.argwhere(lab == i+1)[0][1]+s.gx, -(np.argwhere(lab == i+1)[0][0]+s.gz))) for i in big])
    return s
if __name__ == '__main__': main()
