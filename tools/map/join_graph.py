"""One street graph and one walking net for all regions: tools/map/regions/graph.pack.json, read by quarters.py ("graph" in regions.json). Run it after the regions are built, before quarters.py.
   python join_graph.py
The centre keeps its link and node numbers, they seed kerb paint and traffic. Its links that end at its western edge are replaced by the whole links of the strip along the sea (same number), the other
links of the strip follow behind. Nodes are the same when they come from the same junction of the source (connector id, `nodes` in city_a.pkl). Walking lines are cut at the line between the regions and
joined where both have a crossing point close to each other."""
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
def main():
    (A, CA, MA, RA), (B, CB, MB, RB) = load(0), load(1); NX = [list(n) for n in A['NX']]; EA, EB = edge_nodes(A), edge_nodes(B); own = box(*RA['own']); T0 = box(*RA['play']).buffer(16, join_style='mitre'); x1 = RB['play'][2]+16; stat = collections.Counter()
    names = list(MA['names']); ni = {n[0]: i for i, n in enumerate(names)}
    def name(i):
        n = MB['names'][i]
        if n[0] not in ni: ni[n[0]] = len(names); names.append(n)
        return ni[n[0]]
    line = lambda l: LineString([p[:2] for p in l['p']])
    # which links of the strip count: all that the centre does not have whole
    new = []
    for l in B['links']:
        g = line(l); east = [n for n in (l['a'], l['b']) if n in EB and abs(B['NX'][n][0]-x1) < 1.5]
        if T0.buffer(.3).covers(g) or any(RA['play'][1]-16 < B['NX'][n][1] < RA['play'][3]+16 for n in east): stat['in the centre already'] += 1; continue
        new.append((l, g))
    tree = STRtree([g for _, g in new]); gone = []
    for k, l in enumerate(A['links']):
        if not ({l['a'], l['b']} & EA): continue
        g = line(l); m = g.interpolate(.5, normalized=True); d = g.interpolate(min(g.length, g.length/2+1)); h = (d.x-m.x, d.y-m.y); q = [j for j in tree.query(m, predicate='dwithin', distance=2.5)]
        def same(j):
            t = new[j][1]; s = t.project(m); a, b = t.interpolate(max(0, s-1)), t.interpolate(min(t.length, s+1)); return (b.x-a.x)*h[0]+(b.y-a.y)*h[1] > 0
        if any(same(j) for j in q): gone.append(k)
    # nodes
    back = {i: c for c, i in B['nodes'].items()}; num = {}
    def node(i):
        if i in num: return num[i]
        c = back.get(i); j = A['nodes'].get(c) if c is not None and i not in EB else None
        if j is not None and math.dist(A['NX'][j][:2], B['NX'][i][:2]) < 9: num[i] = j; stat['shared junctions'] += 1
        else: num[i] = len(NX); NX.append([*B['NX'][i][:3], -1])
        return num[i]
    links = [dict(l) for l in A['links']]; add = []
    for l, g in new:
        q = dict(l, a=node(l['a']), b=node(l['b']), n=name(l['n']), p=[list(p) for p in l['p']])
        for e, n in ((0, q['a']), (-1, q['b'])):
            if n < len(A['NX']) and math.dist(q['p'][e][:2], NX[n][:2]) > .01: q['p'][e][:2] = [round(v, 2) for v in NX[n][:2]]
        q['len'] = round(LineString([p[:2] for p in q['p']]).length, 2); q['cw'] = [c for c in q['cw'] if c < q['len']-.5]; q['stop'] = min(q['stop'], max(.5, q['len']-1)); q['new'] = 1; add.append(q)
    # signals: clusters of the strip get new numbers, unless they stand at a junction of the centre that has some
    cl = {}; ns = A['ncl']
    for i, n in enumerate(B['NX']):
        if n[3] >= 0 and i in num and NX[num[i]][3] >= 0: cl.setdefault(int(n[3]), int(NX[num[i]][3]))
    for i, n in enumerate(B['NX']):
        if n[3] < 0 or i not in num: continue
        if int(n[3]) not in cl: cl[int(n[3])] = ns; ns += 1
        if NX[num[i]][3] < 0: NX[num[i]][3] = cl[int(n[3])]
    for i, k in enumerate(gone[:len(add)]): links[k] = add[i]
    dead = set(gone[len(add):]); links += add[len(gone):]
    if dead: links = [l for k, l in enumerate(links) if k not in dead]
    # streets of the strip that run on where no region has asphalt: the lanes end 9 m before its edge. Where there is no ground either stands a hoarding (rim in quarters.py). Both ways of a street keep a common last node
    e = RB['pack'][2]-9; land = box(*RB['pack']).intersection(box(-1e5, -1e5, e, 1e5)).union(box(*RA['roads'])); last, n0 = {}, len(A['links']); k = 0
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
    deg = collections.Counter(l['a'] for l in links); end = [n for n in {l['b'] for l in links} if not deg[n]]; stat['ends'] = len(end); play = box(*RA['own']).union(box(*RB['own'])); stat['dead ends inside'] = sum(play.buffer(-20).contains(Point(NX[n][:2])) for n in end)
    # crossings: each region its own
    xw = [c for c in A['xw'] if own.covers(Point(c['x'], c['y']))]; xw += [c for c in B['xw'] if not own.covers(Point(c['x'], c['y'])) and all(math.dist((c['x'], c['y']), (d['x'], d['y'])) > 3 for d in xw)]
    # walking net
    P, E, rim = [], [], [[], []]
    for side, (C, keep) in enumerate(((CA, lambda p: own.covers(Point(p))), (CB, lambda p: not own.covers(Point(p))))):
        ix = {}; ring = own.exterior
        def pt(i):
            if i not in ix: ix[i] = len(P); P.append(tuple(C['pn'][i]))
            return ix[i]
        for a, b, t, s in C['pe']:
            ka, kb = keep(C['pn'][a]), keep(C['pn'][b])
            if not (ka or kb): continue
            s = cl.get(int(s), -1) if side and s >= 0 else s
            if ka and kb: E.append((pt(a), pt(b), t, s)); continue
            i, o = (a, b) if ka else (b, a); q = LineString([C['pn'][i], C['pn'][o]]).intersection(ring)
            if q.is_empty: continue
            q = q if q.geom_type == 'Point' else min(getattr(q, 'geoms', [Point(q.coords[0])]), key=lambda g: g.distance(Point(C['pn'][i]))); q = q if q.geom_type == 'Point' else Point(q.coords[0]); r = len(P); P.append((q.x, q.y)); rim[side].append((r, t, len(E))); E.append((pt(i), r, t, s))
    pairs = sorted((math.dist(P[a], P[b]), a, b) for a, t, _ in rim[0] for b, u, _ in rim[1] if math.dist(P[a], P[b]) < 3 and (t > 0) == (u > 0)); used = {}; to = {}
    for d, a, b in pairs:
        if a in used or b in to: continue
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
    print('links', len(links), 'of them from the strip', len(add), 'in place of cut ones', min(len(gone), len(add)), 'removed', len(dead), dict(stat), '| signal junctions', ns, '| crossings', len(xw), '| walking lines cut at the border', [len(r) for r in rim], 'joined', len(used), 'km', round(sum(size.values())/1000, 1), 'in one piece', round(max(size.values())/sum(size.values()), 3), '|', os.path.getsize(OUT)//1000, 'kB')
if __name__ == '__main__': main()
