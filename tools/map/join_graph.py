"""One street graph and one walking net for all regions: tools/map/regions/graph.pack.json, read by quarters.py ("graph" in regions.json). Run it after the regions are built, before quarters.py.
   python join_graph.py
The centre keeps its link and node numbers, they seed kerb paint and traffic. Its links that end at its edge are replaced by the whole links of the neighbour (same number), the other links of the neighbour
follow behind: first region 2 (the bands north and south of the centre), then the strip along the sea. Nodes are the same when they come from the same junction of the source (connector id, `nodes` in
city_a.pkl). Walking lines are cut at the line between two regions and joined where both have a crossing point close to each other."""
import os, sys, math, json, pickle, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import numpy as np
from shapely.geometry import LineString, Point, box
from shapely import STRtree
import region
from pack import read_pack, write_pack
KL = ['motorway', 'primary', 'secondary', 'tertiary', 'residential', 'living_street', 'unclassified', 'service']; OUT = os.path.join(HERE, 'regions/graph.pack.json')
def load(i): R = region.ALL[i]; return pickle.load(open(R['work']+'city_a.pkl', 'rb')), pickle.load(open(R['work']+'city_b.pkl', 'rb')), read_pack(R['out']+'city.pack.json')[0], R
def edge_nodes(A): return {i for c, i in A['nodes'].items() if isinstance(c, tuple) and c and c[0] == 'edge'}
line = lambda l: LineString([p[:2] for p in l['p']])
class Graph:
    """the links of the centre, to which the other regions are added one after the other"""
    def __init__(s, A, M):
        s.links = [dict(l) for l in A['links']]; s.NX = [list(n) for n in A['NX']]; s.nodes = dict(A['nodes']); s.edges = edge_nodes(A); s.ns = A['ncl']; s.names = list(M['names']); s.ni = {n[0]: i for i, n in enumerate(s.names)}; s.stat = collections.Counter(); s.cl = {0: None}
    def add(s, i, B, M, have, x1=None):
        """have = where the graph is complete already: a link inside it is known, and so is one that is cut at x1, the eastern end of the strip's own lanes, inside of it"""
        NX = s.NX; old = len(NX); EB = edge_nodes(B); full = have.buffer(.3); new = []; half = []; stat = s.stat
        def name(k):
            n = M['names'][k]
            if n[0] not in s.ni: s.ni[n[0]] = len(s.names); s.names.append(n)
            return s.ni[n[0]]
        whole = [(l['p'][0], l['p'][-1], l['len']) for l in s.links if l['k'] == 'motorway' and not {l['a'], l['b']} & s.edges]        # the motorway is cut nowhere: both regions have the same links of it
        for l in B['links']:
            g = line(l); east = [n for n in (l['a'], l['b']) if x1 is not None and n in EB and abs(B['NX'][n][0]-x1) < 1.5]
            if full.covers(g) or l['k'] == 'motorway' and any(math.dist(l['p'][0], a) < 4 and math.dist(l['p'][-1], b) < 4 and abs(l['len']-n) < 9 for a, b, n in whole): stat['there already'] += 1; continue
            if any(have.contains(Point(B['NX'][n][0]-1, B['NX'][n][1])) for n in east): half.append((l, g)); continue
            new.append((l, g))
        # a link that ends at the edge gives way to the whole one of the neighbour: beside its middle, in the same direction; where the two lie further apart the street must be the same
        tree = STRtree([g for _, g in new]); ht = STRtree([g for _, g in half]); gone = []; back = {i: c for c, i in B['nodes'].items()}; num = {}
        def along(g, m, h): u = g.project(m); a, b = g.interpolate(max(0, u-1)), g.interpolate(min(g.length, u+1)); return ((b.x-a.x)*h[0]+(b.y-a.y)*h[1])/((math.hypot(b.x-a.x, b.y-a.y)*math.hypot(*h)) or 1)
        def twin(L, tr, l, m, h): return min((q for q in ((L[j][1].distance(m), j) for j in tr.query(m, predicate='dwithin', distance=8)) if along(L[q[1]][1], m, h) > .7 and (q[0] < 2.5 or M['names'][L[q[1]][0]['n']][0] == s.names[l['n']][0])), default=None)
        sew = []
        for k, l in enumerate(s.links):
            if not ({l['a'], l['b']} & s.edges): continue
            g = line(l); m = g.interpolate(.5, normalized=True); d = g.interpolate(min(g.length, g.length/2+1)); h = (d.x-m.x, d.y-m.y)
            if twin(new, tree, l, m, h): gone.append(k); continue
            if x1 is None or not half: continue
            w = LineString([(x1-46, -1e4), (x1-46, 1e4)]).intersection(g)             # both are cut, there is no junction in the 92 m that both regions know: the two halves are sewn together in the middle of them
            if w.is_empty: continue
            w = w if w.geom_type == 'Point' else w.geoms[0]; e = g.interpolate(min(g.length, g.project(w)+1)); q = twin(half, ht, l, w, (e.x-w.x, e.y-w.y))
            if q: sew.append((k, q[1], w))
        pos = collections.defaultdict(list); [pos[int(NX[n][0]//4), int(NX[n][1]//4)].append(n) for n in {n for l in s.links for n in (l['a'], l['b'])} if n not in s.edges]
        def known(i):
            """the node of the graph so far at the same junction: by the id of the source, or, where a street was cut in two by the build and there is no id, by its place"""
            if i in EB: return None
            c = back.get(i); j = s.nodes.get(c) if c is not None else None; x, y, z = B['NX'][i][:3]
            if j is not None and math.dist(NX[j][:2], (x, y)) < 9: return j
            return min((q for a in (-1, 0, 1) for b in (-1, 0, 1) for n in pos.get((int(x//4)+a, int(y//4)+b), ()) for q in [(math.dist(NX[n][:2], (x, y)), n)] if q[0] < 1.6 and abs(NX[n][2]-z) < 1), default=(0, None))[1]
        def node(i):
            if i in num: return num[i]
            j = known(i)
            if j is not None: num[i] = j; stat['shared junctions'] += 1
            else:
                num[i] = j = len(NX); NX.append([*B['NX'][i][:3], -1])
                if i in EB: s.edges.add(j)
                elif back.get(i) is not None: s.nodes[back[i]] = j
            return j
        add = []
        for l, g in new:
            q = dict(l, a=node(l['a']), b=node(l['b']), n=name(l['n']), p=[list(p) for p in l['p']])
            for e, n in ((0, q['a']), (-1, q['b'])):
                if n < old and math.dist(q['p'][e][:2], NX[n][:2]) > .01: q['p'][e][:2] = [round(v, 2) for v in NX[n][:2]]
            q['len'] = round(line(q).length, 2); q['cw'] = [c for c in q['cw'] if c < q['len']-.5]; q['stop'] = min(q['stop'], max(.5, q['len']-1)); q['new'] = 1; add.append(q)
        # signals: clusters of the region get new numbers, unless they stand at a junction that has some
        cl = s.cl[i] = {}
        for i_, n in enumerate(B['NX']):
            j = num.get(i_); j = known(i_) if j is None else j
            if n[3] >= 0 and j is not None and NX[j][3] >= 0: cl.setdefault(int(n[3]), int(NX[j][3]))
        for i_, n in enumerate(B['NX']):
            if n[3] < 0 or i_ not in num: continue
            if int(n[3]) not in cl: cl[int(n[3])] = s.ns; s.ns += 1
            if NX[num[i_]][3] < 0: NX[num[i_]][3] = cl[int(n[3])]
        for k, q in zip(gone, add): s.links[k] = q
        for k, j, w in sew:
            l, (o, g), f = s.links[k], half[j], line(s.links[k]); a, b = f.project(w), g.project(w); first = l['a'] in s.edges and NX[l['a']][0] < x1-46      # first: the neighbour's half comes first, then ours
            P, Q, u, v = (o, l, b, a) if first else (l, o, a, b); G1, G2 = (g, f) if first else (f, g); cut = lambda p, G, s0, s1: [q for q in p for r in [G.project(Point(q[:2]))] if s0 <= r <= s1]
            p = [list(q) for q in cut(P['p'], G1, 0, u-.5)]+[[round(w.x, 2), round(w.y, 2), 0.]]+[list(q) for q in cut(Q['p'], G2, v+.5, 1e9)]
            r = dict(l, p=p, v=Q['v'], stop=0, h=Q['h'], new=1); r['len'] = round(line(r).length, 2); r['cw'] = [c for c in P['cw'] if c < u-1]+[round(u+c-v, 2) for c in Q['cw'] if c > v+1]; r['stop'] = round(min(r['len']-1, u+Q['stop']-v), 2) if Q['stop'] else r['len']-1
            if first: r['a'] = node(o['a'])
            else: r['b'] = node(o['b'])
            for e, n in ((0, r['a']), (-1, r['b'])): r['p'][e][:2] = [round(c, 2) for c in NX[n][:2]]
            s.links[k] = r; stat['sewn together'] += 1
        dead = set(gone[len(add):]); s.links += add[len(gone):]
        if dead: s.links = [l for k, l in enumerate(s.links) if k not in dead]
        print('region', i, 'links', len(add), 'in place of cut ones', min(len(gone), len(add)), 'removed', len(dead))
def main():
    D = {i: load(i) for i, _ in region.PARTS}; G = Graph(D[0][0], D[0][2]); stat = G.stat; n0 = len(G.links); zone = region.lane_zone().intersection(box(*region.ALL[2]['play']).buffer(16, join_style='mitre'))
    G.add(2, D[2][0], D[2][2], box(*region.ALL[0]['play']).buffer(16, join_style='mitre')); G.add(1, D[1][0], D[1][2], zone, region.ALL[1]['play'][2]+16); links, NX, names, ns = G.links, G.NX, G.names, G.ns
    # streets of the strip that run on where no region has asphalt: the lanes end 9 m before its edge. Where there is no ground either stands a hoarding (rim in quarters.py). Both ways of a street keep a common last node
    strip = region.ALL[1]['pack']; land = box(*strip[:2], strip[2]-9, strip[3]).union(zone).buffer(.05); last = {}; k = 0
    def cut(l, g):
        q = [t for t in getattr(g.intersection(land), 'geoms', [g.intersection(land)]) if t.geom_type == 'LineString' and t.length > 12]
        if not q: return False
        q = max(q, key=lambda t: t.length); s0, s1 = sorted((g.project(Point(q.coords[0])), g.project(Point(q.coords[-1])))); S = [0.]
        for p, r in zip(l['p'], l['p'][1:]): S.append(S[-1]+math.dist(p[:2], r[:2]))
        def at(s): i = max(0, min(len(S)-2, int(np.searchsorted(S, s, 'right'))-1)); f = (s-S[i])/max(S[i+1]-S[i], 1e-6); return [round(a+(b-a)*f, 2) for a, b in zip(l['p'][i], l['p'][i+1])]
        def end(p):
            c = next((c for c in last if math.dist(c, p[:2]) < .3), None)
            if c is None: c = tuple(p[:2]); last[c] = len(NX); NX.append([*p[:3], -1])
            return last[c]
        P = [at(s0)]+[p for p, s in zip(l['p'], S) if s0+.3 < s < s1-.3]+[at(s1)]
        if s0 > .05: l['a'] = end(P[0])
        if s1 < S[-1]-.05: l['b'] = end(P[-1])
        l['p'] = P; l['len'] = round(s1-s0, 2); l['cw'] = [round(c-s0, 2) for c in l['cw'] if s0+.5 < c < s1-.5]; l['stop'] = min(l['stop'], max(.5, l['len']-1)); stat['cut where the ground ends'] += 1; return True
    while k < len(links):
        l = links[k]; g = line(l)
        if l.get('new') and not land.covers(g) and not cut(l, g):
            stat['beyond the ground'] += 1; q = links.pop()                     # the centre keeps its numbers: the last one takes the place
            if k < len(links): links[k] = q
            continue
        k += 1
    assert len(links) >= n0
    touched = set()
    for l in links:
        s = NX[l['b']][3]; s = s if s >= 0 and NX[l['a']][3] != s else -1
        if s != l['sig'] or l.get('new'): touched.add(s)
        l['sig'] = int(s)
    for c in touched-{-1}:
        inc = [l for l in links if l['sig'] == c]
        if not inc: continue
        h = max(inc, key=lambda l: (l['v'], l['w'], l['len']))['h']
        for l in inc: l['ph'] = 0 if abs((l['h']-h+90) % 180-90) < 45 else 1
    deg = collections.Counter(l['a'] for l in links); end = [n for n in {l['b'] for l in links} if not deg[n]]; stat['ends'] = len(end); play = box(*region.ALL[2]['own']).intersection(region.ground(2)).union(box(*region.ALL[1]['own'])).buffer(-24); inner = [tuple(round(v) for v in NX[n][:2]) for n in end if play.contains(Point(NX[n][:2]))]; stat['dead ends inside'] = len(inner)
    # crossings: each region its own
    xw = []
    for i, _ in region.PARTS: xw += [c for c in D[i][0]['xw'] if region.owner(c['x'], c['y']) == i and all(math.dist((c['x'], c['y']), (d['x'], d['y'])) > 3 for d in xw)]
    # walking net
    P, E, rim = [], [], []; a0 = box(*region.PARTS[0][1]); far = box(region.SEAM, -1e4, 1e4, 1e4); area = {0: a0, 2: far.difference(a0), 1: box(-1e4, -1e4, region.SEAM, 1e4)}
    for i, _ in region.PARTS:
        C = D[i][1]; ix = {}; ring = area[i].boundary; keep = lambda p: region.owner(*p) == i; cl = G.cl[i]
        def pt(k):
            if k not in ix: ix[k] = len(P); P.append(tuple(C['pn'][k]))
            return ix[k]
        for a, b, t, s in C['pe']:
            ka, kb = keep(C['pn'][a]), keep(C['pn'][b])
            if not (ka or kb): continue
            s = cl.get(int(s), -1) if cl is not None and s >= 0 else s
            if ka and kb: E.append((pt(a), pt(b), t, s)); continue
            u, o = (a, b) if ka else (b, a); q = LineString([C['pn'][u], C['pn'][o]]).intersection(ring)
            if q.is_empty: continue
            q = q if q.geom_type == 'Point' else min(getattr(q, 'geoms', [Point(q.coords[0])]), key=lambda g: g.distance(Point(C['pn'][u]))); q = q if q.geom_type == 'Point' else Point(q.coords[0]); r = len(P); P.append((q.x, q.y)); rim.append((r, t, i)); E.append((pt(u), r, t, s))
    pairs = sorted((math.dist(P[a], P[b]), a, b) for n, (a, t, i) in enumerate(rim) for b, u, j in rim[n+1:] if i != j and abs(P[a][0]-P[b][0]) < 3 and math.dist(P[a], P[b]) < 3 and (t > 0) == (u > 0)); used = {}; to = {}
    for d, a, b in pairs:
        if a in used or b in to or a in to or b in used: continue
        used[a] = b; to[b] = a
    E = [(to.get(a, a), to.get(b, b), t, s) for a, b, t, s in E]; live = sorted({v for e in E for v in e[:2]}); ix = {v: i for i, v in enumerate(live)}; P = [P[v] for v in live]; E = [(ix[a], ix[b], t, s) for a, b, t, s in E if a != b]
    par = list(range(len(P)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, _, _ in E: par[f(a)] = f(b)
    size = collections.Counter()
    for a, b, _, _ in E: size[f(a)] += math.dist(P[a], P[b])
    lm, lp, lo, lc = [], [], [], []
    for l in links: lm.append([l['a'], l['b'], len(l['p']), len(l['o']), l['tw'], KL.index(l['k']) if l['k'] in KL else 4, l['n'], l['v'], l['w'], l['mid'], l['len'], l['sig'], l.get('ph', 0), l['stop'], len(l['cw'])]); lp += l['p']; lo += l['o']; lc += l['cw']
    f4 = lambda a: np.array(a, np.float32); write_pack(OUT, dict(names=names, classes=KL, nsig=ns), dict(lm=f4(lm), lp=f4(lp), lo=f4(lo), lc=f4(lc), nx=f4(NX), xw=f4([[c['x'], c['y'], c['th'], c['w'], c['d']] for c in xw]), pn=np.round(np.array(P)*20).astype(np.float32), pe=np.array(E, np.int32).astype(np.float32)))
    sys.path.append(os.path.join(HERE, '../publish')); import squeeze; squeeze.one(OUT)
    print('links', len(links), dict(stat), 'at', inner[:12], '| signal junctions', ns, '| crossings', len(xw), '| walking lines cut at the borders', len(rim), 'joined', len(used), 'km', round(sum(size.values())/1000, 1), 'in one piece', round(max(size.values())/sum(size.values()), 3), '|', os.path.getsize(OUT)//1000, 'kB')
if __name__ == '__main__': main()
