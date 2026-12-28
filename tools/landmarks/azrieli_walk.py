"""Paths for people and room zones, made from the collision floors and obstacles: nodes on free floor, links along free lines of sight."""
from azrieli_mall import *
from collections import defaultdict
import shapely
def connect(m, seed=4):
    rnd = random.Random(seed); R = .40
    LV = [(L1, 'l1'), (L2, 'l2'), (L3, 'l3'), (L4, 'l4'), (-1.44, 'east'), (L3+.0, None)]
    K = {e['id']: e['kind'] for e in m.shops}
    for q in m.rooms:                                        # through the door of every shop
        if K.get(q['id']) == 'stall': continue
        ob = [g for g, a, b in m.obst if a < q['z']+1.7 and b > q['z']+.22 and g.distance(q['poly']) < .1]; ok = [p for p in q['inner'] if all(g.distance(Point(p)) > .33 for g in ob)]
        ok = ok[:2] if K.get(q['id']) == 'lobby' else ok
        if len(ok) > 1: m.path([(*p, q['z']) for p in ok])
    man = list(range(len(m.nodes)))                          # nodes made by hand: doors, moving stairs, lifts, ramps
    for z, _ in LV[:5]:
        F = unary_union([g.buffer(.02) for g, e in m.floors if abs(e-z) < .03 and not g.is_empty])
        if F.is_empty: continue
        ob = [g for g, a, b in m.obst if a < z+1.7 and b > z+.22 and not g.is_empty and g.intersects(F)]; O = unary_union([g.buffer(R, quad_segs=2) for g in ob]); free = F.buffer(-.32).difference(O); rooms = [q for q in m.rooms if abs(q['z']-z) < .1]; RU = unary_union([q['poly'] for q in rooms]) if rooms else Polygon()
        pf = shapely.prepared.prep(free); near = defaultdict(list); N = []; cell = 3.
        def add(x, y, d):
            k = (int(x//cell), int(y//cell))
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for i in near[(k[0]+a, k[1]+b)]:
                        if hypot(m.nodes[i][0]-x, m.nodes[i][1]-y) < d: return None
            i = len(m.nodes); m.nodes.append((x, y, z)); near[k].append(i); N.append(i); return i
        fixed = [i for i in man if abs(m.nodes[i][2]-z) < .06]
        for i in fixed: x, y = m.nodes[i][:2]; near[(int(x//cell), int(y//cell))].append(i)
        # one node in every room behind its door and where customers stand
        for s in m.spots:
            if s['kind'] in ('customer', 'atm') and abs(s['p'][2]-z) < .1 and pf.contains(Point(s['p'][:2])): add(s['p'][0], s['p'][1], .8)
        for poly, step, d in ((free.difference(RU.buffer(.3)), 3.4 if z != L4 else 5., 2.3 if z != L4 else 3.4), (free.intersection(RU), 1.7, 1.3)):
            if poly.is_empty: continue
            pp = shapely.prepared.prep(poly.buffer(1e-3)); x0, y0, x1, y1 = poly.bounds
            for i in range(int((x1-x0)/step)+2):
                for j in range(int((y1-y0)/step)+2):
                    for t in range(3):
                        x, y = x0+step*(i+rnd.uniform(-.3, .3)*t), y0+step*(j+.5*(i % 2)+rnd.uniform(-.3, .3)*t)
                        if pp.contains(Point(x, y)): add(x, y, d); break
        # links
        A = N+fixed; wide = F.buffer(-.18).union(unary_union([Point(m.nodes[i][:2]).buffer(.9, quad_segs=3).intersection(F.buffer(.02)) for i in fixed]) if fixed else Polygon()).difference(unary_union([g.buffer(.31, quad_segs=2) for g in ob])); pw = shapely.prepared.prep(wide.buffer(.01)); P2 = {i: m.nodes[i][:2] for i in A}; mx = 5.2 if z != L4 else 7.6; grid = defaultdict(list)
        for i in A: grid[(int(P2[i][0]//mx), int(P2[i][1]//mx))].append(i)
        L = []
        for i in A:
            k = (int(P2[i][0]//mx), int(P2[i][1]//mx))
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for j in grid[(k[0]+a, k[1]+b)]:
                        if j > i: d = hypot(P2[i][0]-P2[j][0], P2[i][1]-P2[j][1]); (L.append((d, i, j)) if d < mx else None)
        have = defaultdict(list)
        for d, i, j in sorted(L):
            if (len(have[i]) >= 6 or len(have[j]) >= 6): continue
            u = math.atan2(P2[j][1]-P2[i][1], P2[j][0]-P2[i][0]); dif = lambda a, b: abs((a-b+pi) % (2*pi)-pi)
            if any(dif(u, q) < .52 for q in have[i]) or any(dif(u+pi, q) < .52 for q in have[j]): continue
            if not pw.contains(LineString([P2[i], P2[j]])): continue
            have[i].append(u); have[j].append((u+pi) % (2*pi)); m.link(i, j)
    # keep only what is connected with the largest net
    adj = defaultdict(set); [(adj[a].add(b), adj[b].add(a)) for a, b, _ in m.links]; seen = {}; best = None
    for s in range(len(m.nodes)):
        if s in seen: continue
        q = [s]; seen[s] = s; n = 0
        while q:
            a = q.pop(); n += 1
            for b in adj[a]:
                if b not in seen: seen[b] = s; q.append(b)
        if best is None or n > best[0]: best = (n, s)
    comp = defaultdict(int); [comp.__setitem__(v, comp[v]+1) for v in seen.values()]; lost = [i for i in range(len(m.nodes)) if seen[i] != best[1]]
    m.lost = [(m.nodes[i], comp[seen[i]]) for i in lost if i in man or comp[seen[i]] > 3]; keep = [i for i in range(len(m.nodes)) if seen[i] == best[1]]; ren = {o: n for n, o in enumerate(keep)}
    m.links = [(ren[a], ren[b], k) for a, b, k in m.links if a in ren and b in ren]; m.nodes = [m.nodes[i] for i in keep]; m.extra.pop('ports', None)
    print('walk:', len(m.nodes), 'nodes,', len(m.links), 'links,', len(lost), 'dropped;', 'islands', sorted(comp.values(), reverse=True)[:12])
def zones(m):
    """boxes on a 2 m grid that cover the rooms and the public floors, big ones first"""
    def cover(poly, z0, z1, name, sound='mall', st=2.):
        x0, y0, x1, y1 = poly.bounds; nx, ny = int(math.ceil((x1-x0)/st)), int(math.ceil((y1-y0)/st)); pp = shapely.prepared.prep(poly); G = np.array([[pp.contains(Point(x0+(i+.5)*st, y0+(j+.5)*st)) for j in range(ny)] for i in range(nx)])
        while G.sum() > 6:
            H = np.zeros(ny, int); best = (0, None)
            for i in range(nx):
                H = np.where(G[i], H+1, 0); S = []
                for j in range(ny+1):
                    h = H[j] if j < ny else 0; s = j
                    while S and S[-1][1] >= h: s, hh = S.pop(); a = hh*(j-s); best = max(best, (a, (i-hh+1, i+1, s, j)), key=lambda t: t[0])
                    S.append((s, h))
            a, r = best
            if a < 4: break
            i0, i1, j0, j1 = r; m.zone(name, round(x0+i0*st, 2), round(y0+j0*st, 2), z0, round(x0+i1*st, 2), round(y0+j1*st, 2), z1, True, sound); G[i0:i1, j0:j1] = False
    U = {l: unary_union([PUB[l]]+[u['room'].buffer(.3) for u in UNITS[l] if u['kind'] not in ('art', 'closed', 'display', 'soon')]) for l in (1, 2, 3)}
    food = circle(*HALL, 19.5, 24)
    cover(U[1], -.6, 5.2, 'mall'); cover(U[2], 5.2, 10.9, 'mall'); cover(food.intersection(U[3].buffer(.5)), 10.9, 17., 'foodcourt', 'cafe'); cover(U[3].difference(food), 10.9, 17., 'mall'); cover(circle(cx, cy, 17.2, 24), 17.0, 27., 'mall'); m.zone('mall', 566.8, 250.2, -1.7, 573.3, 258.6, 4.6, True, 'mall')
def walk(m): connect(m); zones(m)
