"""The net for people on foot: lines along every kerb and along the paths of parks and squares, kept clear of posts, trees, walls and doorsteps; a crossing at every zebra, quiet crossings where a block
would otherwise be an island, everything joined to one net. Output for the pack: nodes [x, y], edges [a, b, type, signal] (type 0 pavement, 1/2 crossing with the phase of the signal, signal -1 none)."""
import math, collections
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import Point, LineString
from clear import SIZE, flat
GOOD, FAIR = ('sidewalk', 'plaza', 'boulevard', 'path', 'wood', 'slab'), ('cycle', 'yard_paved', 'playground', 'median', 'grass', 'yard_green', 'yard_asphalt', 'soil')
OFF = np.arange(-1.3, 2.61, .3)                              # sideways shifts that are tried
PX = .25                                                     # raster of the ground: 1 pavement, 2 paved yard, 3 green or car park, 4 asphalt, 5 house, 6 hole
RING = [(math.cos(i*math.pi/4), math.sin(i*math.pi/4)) for i in range(8)]
class Net:
    def __init__(s, S, B, props, holes, deep, play):
        from PIL import Image, ImageDraw
        x0, y0, x1, y1 = play.bounds; s.x0, s.y0 = x0-4, y0-4; im = Image.new('L', (int((x1-x0+8)/PX), int((y1-y0+8)/PX)), 0); d = ImageDraw.Draw(im); put = lambda p, c: d.polygon([((x-s.x0)/PX-.5, (y-s.y0)/PX-.5) for x, y in p.exterior.coords], fill=c)
        g = [(p, 1) for k in GOOD if k in S for p in flat(S[k])]+[(p, 2 if k in ('cycle', 'yard_paved', 'playground') else 3) for k in FAIR if k in S for p in flat(S[k])]+[(p, 4) for p in flat(S['road'])]; g.sort(key=lambda t: -shapely.area(shapely.Polygon(t[0].exterior)))
        for p, c in g: put(p, c)                             # what lies in a gap of a larger surface comes later
        for b in B: b.get('gone') or put(b['p'], 5)
        for q in (holes, deep): [put(p, 6) for p in flat(q)]
        s.R = np.asarray(im); O = [(p[0], p[1], SIZE.get(k, .3)) for k, v in props.items() if k not in ('atm', 'playground') for p in v]; s.O = np.array(O); s.ot = STRtree(shapely.points(s.O[:, :2])); s.P = []; s.E = []; s.deg = collections.Counter()
    def kind(s, Q): i = ((Q[:, 0]-s.x0)/PX).astype(int); j = ((Q[:, 1]-s.y0)/PX).astype(int); ok = (i >= 0) & (j >= 0) & (i < s.R.shape[1]) & (j < s.R.shape[0]); return np.where(ok, s.R[np.clip(j, 0, s.R.shape[0]-1), np.clip(i, 0, s.R.shape[1]-1)], 0)
    def cost(s, Q):
        """how badly people would walk at these points: 0 good .. 60 impossible"""
        k = s.kind(Q); c = np.array([60., 0., 3., 7., 60., 60., 60.])[k]; wall = np.zeros(len(Q)); kerb = np.zeros(len(Q))
        for a, b in RING:
            n = s.kind(Q+[a*.33, b*.33]); wall = np.maximum(wall, np.where(n == 5, 40., np.where(n == 6, 20., 0.))); m = s.kind(Q+[a*.55, b*.55]); wall = np.maximum(wall, np.where(m == 5, 8., 0.)); kerb = np.maximum(kerb, np.where(m == 4, 6., 0.))
        i, j = s.ot.query(shapely.points(Q), predicate='dwithin', distance=1.9); d = np.hypot(*(Q[i]-s.O[j, :2]).T)-s.O[j, 2]; e = np.where(d < .32, 30., np.where(d < .75, 8*(.75-d)/.43, 0.)); m = np.zeros(len(Q)); np.maximum.at(m, i, e); return np.minimum(c+wall+kerb+m, 60.)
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
        """adds a polyline with as few nodes as possible: at most 14 m apart, every piece free of posts and walls and close to the line"""
        P = np.array(pts); n = len(P); H = 6; I = np.repeat(np.arange(n), H); J = I+np.tile(np.arange(1, H+1), n); u = (np.arange(16)+.5)/16; ok = J < n; I_, J_ = I[ok], J[ok]; Q = P[I_][:, None]+(P[J_]-P[I_])[:, None]*u[None, :, None]; c = s.cost(Q.reshape(-1, 2)).reshape(-1, 16).max(1); D = P[J_]-P[I_]; L = np.maximum(np.hypot(*D.T), 1e-6); dev = np.zeros(len(I_))
        for h in range(1, H): m = np.minimum(I_+h, n-1); inside = I_+h < J_; V = P[m]-P[I_]; dev = np.maximum(dev, np.where(inside, abs(V[:, 0]*D[:, 1]-V[:, 1]*D[:, 0])/L, 0))
        good = np.zeros((n, H+1), bool); good[I_, J_-I_] = (c < 9) & (dev < .45) & (L < 14); o = [0]
        while o[-1] < n-1: i = o[-1]; o.append(i+next((h for h in range(H, 1, -1) if i+h < n and good[i, h]), 1))
        if ring and len(o) > 3: o.pop()
        else: ring = False
        b = len(s.P); s.P += [tuple(P[i]) for i in o]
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
        L = np.hypot(*(B-A).T); k = np.maximum(3, (L/.45).astype(int)); own = np.repeat(np.arange(n), k); u = np.concatenate([np.arange(1, m+1)/(m+1) for m in k]); Q = A[own]+(B-A)[own]*u[:, None]; c = s.cost(Q); r = s.kind(Q) == 4
        no = np.zeros(n, bool); no[own[(c >= 24) & ~r]] = True; no[own[r & ~road[own]]] = True; return ~no
def build(S, B, props, curbs, paths, XW, links, NX, holes, deep, play):
    s = Net(S, B, props, holes, deep, play); s.late = []; walk = STRtree([p for k in ('sidewalk', 'plaza', 'boulevard') for p in flat(S[k])]); bx = play.buffer(-.5); near = STRtree([LineString(c) for c, _ in curbs])
    L = []
    for c, _ in curbs:                                       # along the kerbs
        g = LineString(c)
        if g.length < 34 or not g.intersects(bx): continue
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
    def reach(p, u):                                         # the zebra ends on asphalt (an island that is not drawn, a wide mouth of a street): straight on to the pavement behind it
        for d, j in s.onto(p, 13):
            A, B = s.P[s.E[j][0]], s.P[s.E[j][1]]; w = max(0, min(1, ((p[0]-A[0])*(B[0]-A[0])+(p[1]-A[1])*(B[1]-A[1]))/max(1e-6, (B[0]-A[0])**2+(B[1]-A[1])**2))); q = (A[0]+(B[0]-A[0])*w, A[1]+(B[1]-A[1])*w)
            if (q[0]-p[0])*u[0]+(q[1]-p[1])*u[1] > .35*d and s.dry([p], [q], [True])[0]: return s.split(j, p)
        return None
    for c in XW:
        e = []
        for sg in (1, -1):
            v = (c['w']/2+.8)*sg; p = (c['x']-math.sin(c['th'])*v, c['y']+math.cos(c['th'])*v)
            for k in range(8):                               # up to 2.4 m further if the kerb is not reached yet
                if s.kind(np.array([p]))[0] != 4: break
                v += .35*sg; p = (c['x']-math.sin(c['th'])*v, c['y']+math.cos(c['th'])*v)
            q = tie(p, 7.5); e.append(reach(p, (-math.sin(c['th'])*sg, math.cos(c['th'])*sg)) if q is None else q)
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
            for u in k[fine]:
                if a[u] not in had: had.add(a[u]); cand.append((float(d[u])+(18 if road else 0), int(a[u]), int(j[u]), tuple(q[u]), road))
        cand.sort(key=lambda c: c[0]); done = set(); m = 0; used = collections.defaultdict(list)
        for d, a, j, q, road in cand:
            la, lb = lab[a], lab[s.E[j][0]]; at = used[min(la, lb), max(la, lb), road]
            if j in done or la != lb and any(math.dist(s.P[a], u) < (110 if road else 14) for u in at): continue
            c = s.split(j, q); done.add(j); road = road and (s.kind(np.linspace(s.P[a], q, 40)) == 4).any(); s.join(a, c, 1 if road else 0, -1); at.append(s.P[a]); m += 1; quiet += road; tied += not road
        s.tree()
        if not m: break
    lab = s.parts(); size = collections.Counter()
    for a, b, _, _ in s.E: size[lab[a]] += math.dist(s.P[a], s.P[b])
    big = max(size, key=size.get); keep = [a for a in range(len(s.P)) if lab[a] == big or size[lab[a]] > 60]; ix = {a: i for i, a in enumerate(keep)}; seen = set(); E = []
    for a, b, t, g in s.E:
        if a in ix and b in ix and (min(a, b), max(a, b)) not in seen: seen.add((min(a, b), max(a, b))); E.append((ix[a], ix[b], t, g))
    pn = [s.P[a] for a in keep]; print('walking net: lines along kerbs', n0, 'paths', len(L)-n0, 'nodes', len(pn), 'edges', len(E), 'zebras', z, 'quiet crossings', quiet, 'short ties', tied, 'km', round(sum(size.values())/1000, 1), 'in one piece', round(size[big]/sum(size.values()), 3), 'other parts', len(size)-1); return pn, E
