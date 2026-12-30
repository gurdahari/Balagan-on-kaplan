"""The net for people on foot: lines along every kerb and along the paths of parks and squares, kept clear of posts, trees, walls and doorsteps; a crossing at every zebra, quiet crossings where a block
would otherwise be an island, everything joined to one net. Output for the pack: nodes [x, y], edges [a, b, type, signal] (type 0 pavement, 1/2 crossing with the phase of the signal, signal -1 none)."""
import math, collections
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import Point, LineString
from clear import SIZE, flat
GOOD, FAIR = ('sidewalk', 'plaza', 'boulevard', 'path', 'wood', 'slab'), ('cycle', 'yard_paved', 'playground', 'median', 'grass', 'yard_green', 'yard_asphalt', 'soil')
OFF = np.arange(-1.3, 2.61, .3)                              # sideways shifts that are tried
class Net:
    def __init__(s, S, B, props, holes, deep, play):
        s.play = play; g = [(p, 0.) for k in GOOD if k in S for p in flat(S[k])]+[(p, 3. if k in ('cycle', 'yard_paved', 'playground') else 7.) for k in FAIR if k in S for p in flat(S[k])]; s.gt = STRtree([p for p, _ in g]); s.gc = np.array([c for _, c in g]); s.road = flat(S['road']); s.rt = STRtree(s.road)
        s.H = [b['p'] for b in B if not b.get('gone')]; s.ht = STRtree(s.H); O = [(p[0], p[1], SIZE.get(k, .3)) for k, v in props.items() if k not in ('atm', 'playground') for p in v]; s.O = np.array(O); s.ot = STRtree(shapely.points(s.O[:, :2])); s.holes, s.deep = holes, deep; s.K = [LineString(r.coords) for p in s.road for r in [p.exterior]+list(p.interiors)]; s.kt = STRtree(s.K); s.P = []; s.E = []; s.deg = collections.Counter()
    def cost(s, Q):
        """how badly people would walk at these points: 0 good .. 60 impossible"""
        pt = shapely.points(Q); n = len(Q); c = np.full(n, 60.); i, j = s.gt.query(pt, predicate='within'); np.minimum.at(c, i, s.gc[j]); i, _ = s.rt.query(pt, predicate='within'); c[i] = 60.
        i, d = s.ht.query_nearest(pt, max_distance=.55, return_distance=True, all_matches=False); c[i[0]] += np.where(d < .3, 60., 12*(.55-d)/.25)
        i, d = s.kt.query_nearest(pt, max_distance=.5, return_distance=True, all_matches=False); c[i[0]] += (d < .5)*6.
        i, j = s.ot.query(pt, predicate='dwithin', distance=1.9); d = np.hypot(*(Q[i]-s.O[j, :2]).T)-s.O[j, 2]; e = np.where(d < .32, 30., np.where(d < .75, 8*(.75-d)/.43, 0.)); m = np.zeros(n); np.maximum.at(m, i, e); c += m
        for g in (s.holes, s.deep): c[shapely.contains_xy(g, Q)] = 60.
        return np.minimum(c, 60.)
    def line(s, g, closed, want=0., step=2.4):
        """one walking line near g: the sideways shift with the least trouble (dynamic programming), cut where nobody can walk"""
        n = max(3, int(g.length/step)); t = np.linspace(0, g.length, n+1); t = t[:-1] if closed else t; at = lambda u: shapely.get_coordinates(shapely.line_interpolate_point(g, u % g.length if closed else np.clip(u, 0, g.length))); p = at(t); d = at(t+1.2)-at(t-1.2); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; N = np.stack([-d[:, 1], d[:, 0]], 1); m = len(t); k = len(OFF)
        Q = p[:, None]+N[:, None]*OFF[None, :, None]; c = s.cost(Q.reshape(-1, 2)).reshape(m, k)+abs(OFF-want)[None]*.35; mid = s.cost((Q[:-1]*.5+Q[1:]*.5).reshape(-1, 2)).reshape(m-1, k); c[:-1] += mid*.5; c[1:] += mid*.5; T = (OFF[:, None]-OFF[None])**2*2.2; idx = np.concatenate([np.arange(m)]*2) if closed else np.arange(m); V = c[idx[0]].copy(); back = []
        for i in idx[1:]: z = V[None]+T; b = z.argmin(1); back.append(b); V = z[np.arange(k), b]+c[i]
        j = int(V.argmin()); J = [j]
        for b in back[::-1]: j = int(b[j]); J.append(j)
        J = J[::-1]; J = J[m//2:m//2+m] if closed else J; order = idx[m//2:m//2+m] if closed else idx; runs = [[]]
        for i, j in zip(order, J):
            if c[i, j] < 24.: runs[-1].append(tuple(Q[i, j]))
            elif runs[-1]: runs.append([])
        runs = [r for r in runs if len(r) > 1]; ring = closed and len(runs) == 1 and len(runs[0]) == m; return [(r+r[:1] if ring else r, ring) for r in runs]
    def chain(s, pts, ring):
        """adds a polyline; a node at every bend and at least every 8 m"""
        g = shapely.simplify(LineString(pts), .16); c = list(g.coords); q = [c[0]]
        for a, b in zip(c[:-1], c[1:]):
            L = math.dist(a, b); k = max(1, int(math.ceil(L/8.2))); q += [(a[0]+(b[0]-a[0])*i/k, a[1]+(b[1]-a[1])*i/k) for i in range(1, k+1)]
        o = [q[0]]
        for p in q[1:-1]:
            if math.dist(p, o[-1]) > 2.2: o.append(p)
        if math.dist(q[-1], o[-1]) < 1.6 and len(o) > 1: o.pop()
        if not ring or len(o) < 3: o.append(q[-1]); ring = False
        b = len(s.P); s.P += o
        for i in range(len(o)-1): s.join(b+i, b+i+1)
        if ring: s.join(b+len(o)-1, b)
    def join(s, a, b, t=0, sig=-1):
        if a != b: s.E.append((a, b, t, sig)); s.deg[a] += 1; s.deg[b] += 1
    def tree(s): s.et = STRtree(shapely.linestrings([[s.P[a], s.P[b]] for a, b, _, _ in s.E])); return s.et
    def onto(s, p, far, no=(), kind=(0,)):
        """nearest point of the net: returns a node there (a new one if the edge is hit in the middle) and its distance; `no` = nodes of the own part"""
        P = Point(p); q = s.et.query(P, predicate='dwithin', distance=far); L = sorted((shapely.distance(s.et.geometries[j], P), int(j)) for j in q); out = []
        for d, j in L:
            if s.E[j] is None or s.E[j][2] not in kind or s.E[j][0] in no: continue
            out.append((d, j))
        return out
    def split(s, j, p):
        a, b, t, sig = s.E[j]; A, B = s.P[a], s.P[b]; L = math.dist(A, B) or 1; u = ((p[0]-A[0])*(B[0]-A[0])+(p[1]-A[1])*(B[1]-A[1]))/L/L
        if u*L < 1.6: return a
        if (1-u)*L < 1.6: return b
        c = len(s.P); s.P.append((A[0]+(B[0]-A[0])*u, A[1]+(B[1]-A[1])*u)); s.E[j] = (a, c, t, sig); s.E.append((c, b, t, sig)); s.deg[c] += 2; s.late.append((len(s.E)-1, j)); return c
    def parts(s):
        par = list(range(len(s.P)))
        def f(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for e in s.E: par[f(e[0])] = f(e[1])
        return [f(a) for a in range(len(s.P))]
    def dry(s, A, B, road):
        """for many pairs at once: can one walk straight from A to B? road: may the way lead over the asphalt"""
        A, B, road = np.array(A, float).reshape(-1, 2), np.array(B, float).reshape(-1, 2), np.array(road, bool); n = len(A)
        if not n: return np.zeros(0, bool)
        L = np.hypot(*(B-A).T); k = np.maximum(3, (L/.6).astype(int)); own = np.repeat(np.arange(n), k); u = np.concatenate([np.arange(1, m+1)/(m+1) for m in k]); Q = A[own]+(B-A)[own]*u[:, None]; c = s.cost(Q); r = np.zeros(len(Q), bool); r[s.rt.query(shapely.points(Q), predicate='within')[0]] = True
        no = np.zeros(n, bool); no[own[(c >= 24) & ~r]] = True; no[own[r & ~road[own]]] = True; no[own[r & (shapely.contains_xy(s.deep, Q) | shapely.contains_xy(s.holes, Q))]] = True; no[s.ht.query(shapely.linestrings(np.stack([A, B], 1)), predicate='intersects')[0]] = True; return ~no
def build(S, B, props, curbs, paths, XW, links, NX, holes, deep, play):
    s = Net(S, B, props, holes, deep, play); s.late = []; walk = STRtree([p for k in ('sidewalk', 'plaza', 'boulevard') for p in flat(S[k])]); bx = play.buffer(-.5); near = STRtree([LineString(c) for c, _ in curbs])
    L = []
    for c, _ in curbs:                                       # along the kerbs
        g = LineString(c)
        if g.length < 14 or not g.intersects(bx): continue
        for sg in (1, -1):
            for q in ([g.offset_curve(1.7*sg)] if g.offset_curve(1.7*sg).geom_type == 'LineString' else list(getattr(g.offset_curve(1.7*sg), 'geoms', []))):
                if q.is_empty or q.length < 10: continue
                on = shapely.line_interpolate_point(q, np.linspace(.05, .95, 9), normalized=True)
                if len(set(walk.query(on, predicate='dwithin', distance=.4)[0])) < 5: continue
                L.append((q if sg > 0 else q.reverse(), Point(q.coords[0]).distance(Point(q.coords[-1])) < .6))
    n0 = len(L)
    for r in paths:                                          # paths of parks and squares
        if r['k'] not in ('footway', 'path', 'pedestrian') or r['tun'] or r['bri'] or not r['g'].intersects(bx): continue
        q = shapely.get_coordinates(shapely.line_interpolate_point(r['g'], np.arange(0, r['g'].length+2.9, 3.))); far = np.ones(len(q), bool); far[near.query(shapely.points(q), predicate='dwithin', distance=4.2)[0]] = False; run = []
        for p, ok in list(zip(q, far))+[(None, False)]:
            if ok: run.append(tuple(p))
            else:
                if len(run) > 3: L.append((LineString(run), False))
                run = []
    for g, closed in L:
        for pts, ring in s.line(g, closed):
            pts = [p for p in pts if bx.contains(Point(p))] if not ring or not bx.contains(LineString(pts)) else pts
            ring = ring and math.dist(pts[0], pts[-1]) < .01 if len(pts) > 2 else False; keep = [[]]
            for p in pts:
                if keep[-1] and math.dist(p, keep[-1][-1]) > 6: keep.append([])
                keep[-1].append(p)
            for q in keep:
                if len(q) > 1 and LineString(q).length > 6: s.chain(q, ring and len(keep) == 1)
    n1 = len(s.P); s.tree()
    # zebras: a node on each side just behind the kerb, tied to the pavement line
    sg_ = [(i, n) for i, n in enumerate(NX) if n[3] >= 0]; st = STRtree([Point(n[0], n[1]) for _, n in sg_]); z = 0
    def tie(p, far):
        for d, j in s.onto(p, far):
            c = s.split(j, p); q = s.P[c]
            if math.dist(q, p) < 1.: return c
            if s.dry([p], [q], [False])[0]: s.P.append(tuple(p)); s.join(len(s.P)-1, c); return len(s.P)-1
        return None
    for c in XW:
        e = []
        for sg in (1, -1):
            v = (c['w']/2+.8)*sg; p = (c['x']-math.sin(c['th'])*v, c['y']+math.cos(c['th'])*v)
            for k in range(8):                               # up to 2.4 m further if the kerb is not reached yet
                if not len(s.rt.query(Point(p), predicate='within')): break
                v += .35*sg; p = (c['x']-math.sin(c['th'])*v, c['y']+math.cos(c['th'])*v)
            e.append(tie(p, 7.5))
        if None in e or e[0] == e[1]: continue
        j = st.query(Point(c['x'], c['y']), predicate='dwithin', distance=26); sc = sg_[min(j, key=lambda j: math.dist((c['x'], c['y']), sg_[j][1][:2]))][1][3] if len(j) else -1; ph = 0
        if sc >= 0: b = min(((abs((l['h']-math.degrees(c['th'])+90) % 180-90), l.get('ph', 0)) for l in links if l['sig'] == sc), default=(0, 0)); ph = b[1]
        s.join(e[0], e[1], 1+ph, sc); z += 1
    s.tree(); quiet = tied = 0
    # loose ends and islands: on foot over a yard or square where that is possible, else across the street
    for rnd in range(6):
        lab = s.parts(); size = collections.Counter()
        for a, b, _, _ in s.E: size[lab[a]] += math.dist(s.P[a], s.P[b])
        big = max(size, key=size.get); lab = np.array(lab); P = np.array(s.P); EA = np.array([(e[0], e[1]) for e in s.E]); walkable = np.array([e[2] == 0 for e in s.E]); dg = np.array([s.deg[a] for a in range(len(P))]); ends = np.flatnonzero((dg == 1) | (lab != big)); cand = []
        i, j = s.et.query(shapely.points(P[ends]), predicate='dwithin', distance=24.); a = ends[i]; ok = walkable[j] & (EA[j, 0] != a) & (EA[j, 1] != a); a, j = a[ok], j[ok]; g = s.et.geometries[j]; q = shapely.get_coordinates(shapely.line_interpolate_point(g, shapely.line_locate_point(g, shapely.points(P[a])))); d = np.hypot(*(q-P[a]).T); same = lab[EA[j, 0]] == lab[a]
        for road, m in ((False, np.where(same, (d < 4) & (dg[a] == 1) & (d > .05), d < 13.)), (True, ~same & (d < 24.))):
            k = np.flatnonzero(m); k = k[np.lexsort((d[k], a[k]))]; first = np.concatenate([[0], np.flatnonzero(np.diff(a[k]))+1]) if len(k) else np.zeros(0, int); rank = np.arange(len(k))-np.repeat(first, np.diff(np.concatenate([first, [len(k)]]))) if len(k) else first; k = k[rank < 5]; fine = s.dry(P[a[k]], q[k], np.full(len(k), road)); had = {c[1] for c in cand}
            for z in k[fine]:
                if a[z] not in had: had.add(a[z]); cand.append((float(d[z])+(18 if road else 0), int(a[z]), int(j[z]), tuple(q[z]), road))
        cand.sort(key=lambda c: c[0]); done = set(); m = 0; used = set()
        for d, a, j, q, road in cand:
            la, lb = lab[a], lab[s.E[j][0]]; key = (min(la, lb), max(la, lb)); near_ = any(math.dist(s.P[a], u) < (45 if road else 8) for u in used)
            if j in done or la != lb and key in used and near_: continue
            c = s.split(j, q); done.add(j); s.join(a, c, 1 if road else 0, -1); used.add(s.P[a]); used.add(key) if False else None; m += 1; quiet += road; tied += not road
        s.tree()
        if not m: break
    lab = s.parts(); size = collections.Counter()
    for a, b, _, _ in s.E: size[lab[a]] += math.dist(s.P[a], s.P[b])
    big = max(size, key=size.get); keep = [a for a in range(len(s.P)) if lab[a] == big or size[lab[a]] > 60]; ix = {a: i for i, a in enumerate(keep)}; seen = set(); E = []
    for a, b, t, g in s.E:
        if a in ix and b in ix and (min(a, b), max(a, b)) not in seen: seen.add((min(a, b), max(a, b))); E.append((ix[a], ix[b], t, g))
    pn = [s.P[a] for a in keep]; print('walking net: lines along kerbs', n0, 'paths', len(L)-n0, 'nodes', len(pn), 'edges', len(E), 'zebras', z, 'quiet crossings', quiet, 'short ties', tied, 'km', round(sum(size.values())/1000, 1), 'in one piece', round(size[big]/sum(size.values()), 3), 'other parts', len(size)-1); return pn, E
