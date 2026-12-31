"""Puts the driving lanes where the asphalt really is. The street lines (Overture) are drawn a few metres beside the carriageway here and there, two-way streets are not symmetric to them, and
parked cars take a strip on one side: every street is cut across every two metres, the lanes move into the free asphalt of the cut, the line of the street follows them smoothly and the junction
points follow the streets that meet there. Inside the traced regions the painted lanes say how many lanes there are and where they run."""
import math, collections
import numpy as np, shapely, shapely.ops
from scipy.linalg import solveh_banded
from shapely import STRtree
from shapely.geometry import LineString, Point
STEP, REACH, PARK = 2., 17., 2.05                      # sample distance, half length of a cut, width of a row of parked cars
def flat(g): return [g] if g.geom_type == 'Polygon' else [p for q in getattr(g, 'geoms', []) for p in flat(q)]
def heading(g, s): a = g.interpolate(max(0, s-1.5)); b = g.interpolate(min(g.length, s+1.5)); return math.atan2(b.y-a.y, b.x-a.x)
def sample(p, n=None):
    """points and directions along a polyline"""
    p = np.array(shapely.simplify(LineString([v[:2] for v in p]), 1.1).coords, float); q = np.hypot(*np.diff(p, axis=0).T); S = np.concatenate([[0], np.cumsum(q)]); L = S[-1]; n = n or max(3, int(round(L/STEP))+1); s = np.linspace(0, L, n)
    at = lambda t: np.stack([np.interp(t, S, p[:, 0]), np.interp(t, S, p[:, 1])], 1); d = at(np.minimum(L, s+3.))-at(np.maximum(0, s-3.)); return s, at(s), d/np.maximum(np.hypot(*d.T), 1e-6)[:, None]
def cuts(P, D, tree, R=REACH):
    """intervals of asphalt on a line across the street through every point, metres to the right of the driving direction"""
    N = np.stack([D[:, 1], -D[:, 0]], 1); ln = shapely.linestrings(np.stack([P-N*R, P+N*R], 1)); i, j = tree.query(ln, predicate='intersects'); g = shapely.intersection(ln[i], tree.geometries[j]); parts, k = shapely.get_parts(g, return_index=True); out = [[] for _ in P]
    ok = shapely.get_type_id(parts) == 1; parts, k = parts[ok], i[k[ok]]; a = shapely.get_coordinates(shapely.get_point(parts, 0)); b = shapely.get_coordinates(shapely.get_point(parts, -1)); u = ((a-P[k])*N[k]).sum(1); v = ((b-P[k])*N[k]).sum(1)
    for q, x, y in zip(k, np.minimum(u, v), np.maximum(u, v)): out[q].append((x, y))
    for q, L in enumerate(out):
        L.sort(); m = []
        for x, y in L:
            if m and x < m[-1][1]+.12: m[-1][1] = max(m[-1][1], y)
            else: m.append([x, y])
        out[q] = [t for t in m if t[1]-t[0] > 1.6]
    return out
def choose(I, c0, need):
    """one interval per cut: near the wished place, wide enough, without jumps"""
    n = len(I); cost, back = [], []
    for q in range(n):
        e = []; b = []
        for x, y in I[q]:
            h = min(need, y-x)/2; c = min(max(c0[q], x+h), y-h); v = abs(c-c0[q])+3*max(0, need-(y-x)); w = 0; k = -1
            if q and cost[q-1]: z = [cost[q-1][j]+.9*max(0, max(x, I[q-1][j][0])-min(y, I[q-1][j][1])+need*.8) for j in range(len(cost[q-1]))]; k = int(np.argmin(z)); w = z[k]
            elif q: w = min(cost[q-2]) if q > 1 and cost[q-2] else 0
            e.append(v+w); b.append(k)
        cost.append(e); back.append(b)
    out = [None]*n; j = None
    for q in range(n-1, -1, -1):
        if not cost[q]: j = None; continue
        if j is None or j < 0: j = int(np.argmin(cost[q]))
        out[q] = I[q][j]; j = back[q][j]
    return out
def smooth(t, w, lo, hi, lam=9.):
    n = len(t)
    if w.sum() <= 0: return None
    A = np.zeros((2, n)); A[0] = w+1e-4; A[0, 1:] += lam; A[0, :-1] += lam; A[1, :-1] = -lam; m = np.average(t, weights=w); c = solveh_banded(A, w*t+1e-4*m, lower=True)
    for _ in range(12): c = np.clip(c, lo, hi); c[1:-1] = c[1:-1]*.5+(c[:-2]+c[2:])*.25
    return np.clip(c, lo, hi)
def traced(links, TR):
    """painted lanes per link: {link: [(s, [offsets], ...)]} in cuts of 4 m"""
    LL = [LineString([p[:2] for p in l['p']]) for l in links]; lt = STRtree(LL); got = collections.defaultdict(lambda: collections.defaultdict(list))
    for la in TR['lane']:
        g = la['g']
        for s in np.arange(1.5, max(1.6, g.length-1), 2.):
            p = g.interpolate(s); th = heading(g, s); best = None
            for j in lt.query(p.buffer(17)):
                l = links[j]; q = LL[j].project(p)
                if q < .5 or q > LL[j].length-.5 or min(z[2] for z in l['p']) < -.3 or l['k'] == 'motorway': continue
                h = heading(LL[j], q); d = abs((math.degrees(h-th)+180) % 360-180)
                if d > 28: continue
                c = LL[j].interpolate(q); o = (p.x-c.x)*math.sin(h)-(p.y-c.y)*math.cos(h); e = abs(o)+d*.08
                if best is None or e < best[0]: best = (e, j, q, o)
            if best: got[best[1]][int(best[2]//4)].append(best[3])
    out = {}
    for j, v in got.items():
        r = []
        for k, o in sorted(v.items()):
            u = []
            for x in sorted(o):
                if not u or x-np.mean(u[-1]) > 1.7: u.append([x])
                else: u[-1].append(x)
            r.append((k*4+2., [float(np.mean(x)) for x in u]))
        if len(r)*4 >= max(8., LL[j].length*.6)-6: out[j] = r
    return out
def recut(links, NX, S, TR):
    """a street whose number of lanes changes on the way is cut there: a turning lane opens, works close a lane, the carriageway gets narrow"""
    tree = STRtree([p for k in ('road', 'yard_asphalt') for p in flat(S[k])]); T = traced(links, TR) if TR['lane'] else {}; out = []; more = 0
    for k, l in enumerate(links):
        if l['tw'] or len(l['o']) < 2 and k not in T or l['len'] < 48 or max(abs(p[2]) for p in l['p']) > .3 or l['k'] == 'motorway': out.append(l); continue
        s, P, D = sample(l['p']); tr = dict((round(x/4), v) for x, v in T.get(k, [])); n0 = len(l['o']); have = sorted(tr); c0 = np.full(len(s), l['mid'])
        if have: c0 = np.interp(s, [h*4 for h in have], [np.mean(tr[h]) for h in have]); n0 = max(len(v) for v in tr.values())
        iv = choose(cuts(P, D, tree), c0, n0*2.8); m = []
        for i, v in enumerate(iv):
            q = [tr[h] for h in have if abs(h*4-s[i]) <= 6]; a = float(np.median([len(x) for x in q])) if q else n0 if not have else np.nan; b = int((v[1]-v[0]-1.9)/2.6)+1 if v else np.nan; m.append(np.nanmin([a, b]) if not (math.isnan(a) and math.isnan(b)) else np.nan)
        m = np.array(m, float); ok = np.flatnonzero(~np.isnan(m))
        if not len(ok): out.append(l); continue
        m = np.round(np.interp(np.arange(len(m)), ok, m[ok])); m = np.array([np.median(m[max(0, i-3):i+4]) for i in range(len(m))]).round().astype(int).clip(1, 8); R = []
        for i, v in enumerate(m):
            if R and R[-1][0] == v: R[-1][2] = i
            else: R.append([v, i, i])
        while len(R) > 1:
            z = [s[min(r[2]+1, len(s)-1)]-s[r[1]] for r in R]; i = int(np.argmin(z))
            if z[i] >= 24: break
            nb = [j for j in (i-1, i+1) if 0 <= j < len(R)]; j = min(nb, key=lambda j: (abs(R[j][0]-R[i][0]), -z[j])); R[j][1] = min(R[j][1], R[i][1]); R[j][2] = max(R[j][2], R[i][2]); R.pop(i); q = []
            for r in R:
                if q and q[-1][0] == r[0]: q[-1][2] = r[2]
                else: q.append(r)
            R = q
        if len(R) == 1: l['n1'] = int(R[0][0]); out.append(l); continue
        g = LineString([p[:2] for p in l['p']]); a = l['a']; L = g.length
        for i, r in enumerate(R):
            s0 = 0. if i == 0 else (s[r[1]]+s[r[1]-1])/2; s1 = L if i == len(R)-1 else (s[r[2]]+s[r[2]+1])/2; q = shapely.ops.substring(g, s0, s1)
            if i < len(R)-1: b = len(NX); e = q.coords[-1]; NX.append([e[0], e[1], 0., -1])
            else: b = l['b']
            out.append(dict(l, a=a, b=b, p=[[round(x, 2), round(y, 2), 0.] for x, y in q.coords], len=round(q.length, 2), o=[0.]*int(r[0]), n1=int(r[0]))); a = b; more += i > 0
    print('streets cut where the number of lanes changes', more); return out
def fit(links, NX, S, TR):
    """moves lines, lanes and junction points in place; returns the places for parked cars: [x, y, direction] along the kerbs, clear of every lane"""
    slots = []; REG = TR['REG']
    tree = STRtree([p for k in ('road', 'yard_asphalt') for p in flat(S[k])]); T = traced(links, TR) if TR['lane'] else {}; key = {(l['a'], l['b'], round(l['len'], 1)): k for k, l in enumerate(links)}; seen = set(); st = []; fixed = set()
    for k, l in enumerate(links):
        if min(abs(p[2]) for p in l['p']) > .3 or max(abs(p[2]) for p in l['p']) > .3 or l['k'] == 'motorway': fixed.update((l['a'], l['b'])); continue
        if k in seen: continue
        t = key.get((l['b'], l['a'], round(l['len'], 1))) if l['tw'] else None; t = t if t not in seen and t != k else None; seen.update((k, t)); st.append((k, t))
    smp = [sample(links[k]['p']) for k, _ in st]; at = np.cumsum([0]+[len(s[0]) for s in smp]); I = cuts(np.concatenate([s[1] for s in smp]), np.concatenate([s[2] for s in smp]), tree); deg = collections.Counter(n for l in links for n in (l['a'], l['b'])); res = []; stat = collections.Counter()
    for q, (k, t) in enumerate(st):
        l = links[k]; s, P, D = smp[q]; L = s[-1]; J = I[at[q]:at[q+1]]; two = l['tw']; n = len(l['o']); lw = 3.; c0 = np.full(len(s), l['mid']); tr = None
        a, b = T.get(k), T.get(t) if t is not None else None
        if a and (not two or b):                              # painted lanes: the usual number of lanes and the line in their middle
            if two: b = [(L-x, [-o for o in v]) for x, v in b][::-1]
            cnt = collections.Counter(len(v) for _, v in a); m = max(cnt.items(), key=lambda x: (x[1], x[0]))[0]; m = max([z for z, c in cnt.items() if c >= .55*len(a)], default=m)
            if two:
                B = dict((round(x/4), v) for x, v in b); X = [(x, (min(v)+max(B[round(x/4)]))/2, (min(v)-max(B[round(x/4)]))) for x, v in a if round(x/4) in B]
                if X: tr = (np.array([x[0] for x in X]), np.array([x[1] for x in X])); lw = float(np.median([x[2] for x in X])); n = 1
            else:
                X = [(x, v) for x, v in a if len(v) == m]
                if X: tr = (np.array([x for x, _ in X]), np.array([np.mean(v) for _, v in X])); n = m; lw = float(np.median([(v[-1]-v[0])/(m-1) for _, v in X])) if m > 1 else 3.
            if tr: n = min(n, l.get('n1', n)); lw = min(3.7, max(2.6, lw)); c0 = np.interp(s, *tr); stat['traced'] += 1
        elif 'n1' in l and not two: n = l['n1']
        need = (2 if two else n)*(2.8 if n > 1 or two else 2.9); iv = choose(J, c0, need); end0 = 7. if deg[l['a']] > (4 if two else 2) else 0.; end1 = 7. if deg[l['b']] > (4 if two else 2) else 0.
        ok = np.array([v is not None for v in iv]); inner = (s >= min(end0, L*.3)) & (s <= L-min(end1, L*.3)); w = np.array([v[1]-v[0] if v else 0 for v in iv])
        if not (ok & inner).any(): stat['no asphalt'] += 1; res.append(None); continue
        W = float(np.quantile(w[ok & inner], .35)); pr = pl = 0.
        if tr and not two and n > 1 and (n-1)*lw+1.9 > W: lw = max(2.6, (W-1.9)/(n-1)); n = min(n, max(1, int((W-1.9)/lw+1.02)))
        if not tr:
            free = W-need-.2; road = l['k'] in ('residential', 'tertiary', 'unclassified', 'living_street'); pr = PARK if road and free >= 1.9 else 0.; pl = PARK if road and free >= 3.9 else 0.
            if not two and n > 1 and (W-pr-pl)/n < 2.6: n = max(1, int((W-pr-pl)/2.6)); stat['fewer lanes'] += 1
            use = W-pr-pl; lw = min(3.4, max(2.5, use/n)) if not two else min(3.3, max(1.9, use/2))
        half = (lw/2+.95) if two else (n-1)/2*lw+.95; lo = np.full(len(s), -60.); hi = np.full(len(s), 60.); tg = c0.copy(); we = np.zeros(len(s))
        for i, v in enumerate(iv):
            if v is None: continue
            x, y = v; h = min(half, (y-x)/2); lo[i], hi[i] = x+h, y-h; wide = y-x > 1.7*W+2
            if tr: tg[i] = c0[i]; we[i] = 1. if tr[0].min()-3 < s[i] < tr[0].max()+3 else .1
            else: tg[i] = min(max((x+pl+y-pr)/2, lo[i]), hi[i]); we[i] = 0 if wide else 1. if inner[i] else .05
        if we.sum() < .5: tg = np.clip(c0, lo, hi); we = np.where(ok, .3, 0)
        c = smooth(tg, we, lo, hi); side = lw/2 if two else (n-1)/2*lw
        if l['k'] in ('residential', 'tertiary', 'unclassified', 'living_street') and not tr:
            for sg in (1, -1):
                for u in np.arange(9., L-9, 5.7):
                    i = int(round(u/L*(len(s)-1))); v = iv[i]
                    if v is None or not inner[i] or v[1]-v[0] > 1.7*W+2: continue
                    e = v[1]-1.05 if sg > 0 else v[0]+1.05
                    if (e-c[i])*sg-side < 1.98: continue
                    x, y = P[i]+np.array([D[i][1], -D[i][0]])*e
                    if not REG.contains(Point(x, y)): slots.append((float(x), float(y), math.atan2(D[i][1], D[i][0])+(math.pi if two and sg < 0 else 0)))
        mid = np.array([(v[0]+v[1])/2 if v else np.nan for v in iv])-c; g = ok & inner; m = float(np.nanmedian(mid[g])); res.append(dict(c=c, lw=lw, n=n, W=W, mid=m, inner=inner, s=s, P=P, D=D)); stat['streets'] += 1
    # junction points: every street wants its end moved across its own direction
    M = collections.defaultdict(lambda: [np.eye(2)*.25, np.zeros(2)]); inside = lambda k: links[k]['len'] < 24 and min(deg[links[k]['a']], deg[links[k]['b']]) > 2
    for (k, t), r in zip(st, res):
        if not r or inside(k): continue
        i = np.flatnonzero(r['inner'])
        for nd, q in ((links[k]['a'], i[0]), (links[k]['b'], i[-1])): N = np.array([r['D'][q][1], -r['D'][q][0]]); w = min(1., len(r['s'])/14); M[nd][0] += w*np.outer(N, N); M[nd][1] += w*N*r['c'][q]
    mv = {n: (np.zeros(2) if n in fixed else np.linalg.solve(*v)) for n, v in M.items()}; mv = {n: d*min(1, 5/max(5, np.hypot(*d))) for n, d in mv.items()}; old = {n: tuple(NX[n][:2]) for n in mv}
    for n, d in mv.items(): NX[n][0] = float(NX[n][0]+d[0]); NX[n][1] = float(NX[n][1]+d[1])
    for (k, t), r in zip(st, res):
        l = links[k]; A, B = NX[l['a']][:2], NX[l['b']][:2]
        if not r or inside(k): l['p'][0][:2] = [round(v, 2) for v in A]; l['p'][-1][:2] = [round(v, 2) for v in B]; p = l['p']
        else:
            N = np.stack([r['D'][:, 1], -r['D'][:, 0]], 1); Q = r['P']+N*r['c'][:, None]; i = np.flatnonzero(r['inner']); Q = [A]+[tuple(q) for q in Q[i[0]:i[-1]+1] if math.dist(q, A) > 2.5 and math.dist(q, B) > 2.5]+[B]; q = shapely.simplify(LineString(Q), .07); p = [[round(x, 2), round(y, 2), 0.] for x, y in q.coords]
            l['o'] = [round(r['lw']/2, 2)] if l['tw'] else [round((i_-(r['n']-1)/2)*r['lw'], 2) for i_ in range(r['n'])]; l['mid'] = round(r['mid'], 2); l['w'] = round(r['W'], 2)
        l['p'] = p; l['len'] = round(sum(math.dist(x[:2], y[:2]) for x, y in zip(p[:-1], p[1:])), 2)
        if t is not None: o = links[t]; o['p'] = [list(x) for x in p[::-1]]; o['len'] = l['len']; o['w'] = l['w']; o['mid'] = round(-l['mid'], 2); o['o'] = list(l['o'])
    done = {k for (k, t), r in zip(st, res) if r and not inside(k)}; done |= {t for (k, t), r in zip(st, res) if r and not inside(k) and t is not None}
    for k, l in enumerate(links):                            # short pieces inside a junction: the measured middle belongs to the open space, cars would swerve up to 20 m aside
        if k in done or l['tw'] or l['k'] == 'motorway' or max(abs(p[2]) for p in l['p']) > .3 or abs(l['mid']) <= (1.2 if l['len'] < 30 else 5.): continue
        l['o'] = [round(float(o)-l['mid'], 2) for o in l['o']]; l['mid'] = 0.; stat['pieces of junctions brought back to their line'] += 1
    d = [np.hypot(*v) for v in mv.values()]; print('lanes laid on the asphalt', dict(stat), 'junction points moved', sum(x > .3 for x in d), 'most', round(max(d), 1), 'm', 'places along the kerbs', len(slots)); return slots
def shut(links, S, play, share=.72):
    """lanes the game would keep empty (same rule as cars.js lanes(), on exact polygons)"""
    tree = STRtree([p for k in ('road', 'yard_asphalt') for p in flat(S[k])]); P = []; K = []
    for k, l in enumerate(links):
        if max(abs(p[2]) for p in l['p']) > .3 or l['k'] == 'motorway' or l['len'] < 9: continue
        p = np.array(l['p'])[:, :2]; q = np.hypot(*np.diff(p, axis=0).T); sl = np.concatenate([[0], np.cumsum(q)]); s = np.arange(4, l['len']-3, 3); i = np.clip(np.searchsorted(sl, s, 'right')-1, 0, len(q)-1); d = (p[i+1]-p[i])/np.maximum(q[i], 1e-6)[:, None]; at = p[i]+d*(s-sl[i])[:, None]; N = np.stack([d[:, 1], -d[:, 0]], 1)
        for j, o in enumerate(l['o']):
            for e in (-.75, 0, .75): P.append(at+N*(o+e)); K += [(k, j, int(x)) for x in s]
    P = np.concatenate(P); hit = np.zeros(len(P), bool); hit[np.unique(tree.query(shapely.points(P), predicate='within')[0])] = True; ok = {}
    for k, h in zip(K, hit): ok[k] = ok.get(k, True) and h
    c = collections.defaultdict(list)
    for (k, j, _), h in ok.items(): c[k, j].append(h)
    return [(k, j, round(float(np.mean(v)), 2)) for (k, j), v in c.items() if np.mean(v) <= share]
def centre(links, S):
    """a lane that runs with one side over the kerb moves up to 60 cm towards the asphalt, never nearer than 2.5 m to its neighbour: returns the number of moved lanes"""
    tree = STRtree([p for k in ('road', 'yard_asphalt') for p in flat(S[k])]); m = 0
    for l in links:
        if max(abs(p[2]) for p in l['p']) > .3 or l['k'] == 'motorway' or l['len'] < 9: continue
        p = np.array(l['p'])[:, :2]; q = np.hypot(*np.diff(p, axis=0).T); sl = np.concatenate([[0], np.cumsum(q)]); s = np.arange(4, l['len']-3, 3); i = np.clip(np.searchsorted(sl, s, 'right')-1, 0, len(q)-1); d = (p[i+1]-p[i])/np.maximum(q[i], 1e-6)[:, None]; at = p[i]+d*(s-sl[i])[:, None]; N = np.stack([d[:, 1], -d[:, 0]], 1); O = [float(o) for o in l['o']]
        if not len(s): continue
        def share(o):
            hit = np.zeros(3*len(s), bool); hit[np.unique(tree.query(shapely.points(np.concatenate([at+N*(o+e) for e in (-.95, 0, .95)])), predicate='within')[0])] = True; return float(hit.reshape(3, -1).all(0).mean())
        for j, o in enumerate(O):
            b = share(o), 0.
            if b[0] > .9: continue
            for e in (.15, -.15, .3, -.3, .45, -.45, .6, -.6):
                if any(abs(o+e-v) < 2.5 for k, v in enumerate(O) if k != j): continue
                r = share(o+e)
                if r > b[0]+.04: b = r, e
            if b[1]: O[j] = o+b[1]; m += 1
        l['o'] = type(l['o'])(O) if isinstance(l['o'], (list, tuple)) else np.array(O)
    return m
def patch(links, S, REG, houses, deep):
    """where a lane crosses the nose of a median or a corner of the pavement, the asphalt goes on: returns the changed surfaces"""
    road = STRtree(flat(S['road'])); deg = collections.Counter(n for l in links for n in (l['a'], l['b'])); add = []; ht = STRtree(houses)
    for l in links:
        if max(abs(p[2]) for p in l['p']) > .3 or l['k'] == 'motorway' or l['len'] < 3: continue
        g = LineString([p[:2] for p in l['p']]); short = l['len'] < 32 and min(deg[l['a']], deg[l['b']]) > 2; traced = REG.intersects(g)
        for o in l['o']:
            c = g if abs(o) < .05 else g.offset_curve(-o)
            if c.is_empty: continue
            b = c.buffer(1.2, cap_style='flat'); q = road.query(b, predicate='intersects'); m = b.difference(shapely.union_all(road.geometries[q])) if len(q) else b; m = shapely.MultiPolygon([p for p in flat(m) if p.area > 1. and not p.buffer(-.25).is_empty])
            if .3 < m.area < (.75 if short else .4)*b.area and not (traced and m.area > (22 if short else 5)): add.append(m)
    X = shapely.union_all(add).buffer(.12, join_style='mitre').difference(deep.buffer(.5)); q = ht.query(X, predicate='intersects'); X = X.difference(shapely.union_all([houses[j].buffer(.4) for j in q])) if len(q) else X; X = shapely.MultiPolygon([p for p in flat(X) if p.area > .2]); out = {}
    for k, g in S.items():
        if k == 'road': u = shapely.union_all([g, X]).buffer(.03, join_style='mitre').buffer(-.03, join_style='mitre'); out[k] = shapely.MultiPolygon([p for p in flat(u) if p.area > .5])
        elif g.intersects(X): out[k] = shapely.MultiPolygon([p for t in flat(g) for p in (flat(shapely.make_valid(t).difference(X)) if t.intersects(X) else [t]) if p.area > .02])
    print('asphalt added under the lanes', len(add), 'places', round(X.area), 'm2'); return out
