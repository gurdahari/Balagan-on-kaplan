"""Driving directions of the streets: Overture's one-way signs, corrected by the municipality's street layer (507: k_kivun 1 = along the line, 2 = against it, 0 = both ways
or two carriageways) and, inside the traced regions, by the painted lanes."""
import math, collections
import numpy as np
from shapely import STRtree
from shapely.geometry import LineString
import os, pickle
import gis, lanes
def heading(g, s): a = g.interpolate(max(0, s-1.5)); b = g.interpolate(min(g.length, s+1.5)); return math.atan2(b.y-a.y, b.x-a.x)
def turn(a, b): return abs((math.degrees(a-b)+180) % 360-180)
def alike(a, b): a, b = (''.join(c for c in n or '' if c.isalnum()) for n in (a, b)); return a in b or b in a
def fix(roads, TR, area):
    """sets fw / bw of every drivable street; prints what changed"""
    MS = [a for a in gis.layer(507) if a['g'].length > 6]; mt = STRtree([a['g'] for a in MS]); LN = TR['lane']; lt = STRtree([l['g'] for l in LN]) if LN else None; REG = TR['REG']
    S = [r for r in roads if r['lanes'] > 0 and r['k'] not in ('motorway', 'service') and r['g'].length >= 8 and r['g'].intersects(area)]; st = STRtree([r['g'] for r in S]); done = []
    def twin(r):                                             # the other carriageway of the same street runs beside it
        p = r['g'].interpolate(.5, normalized=True); h = heading(r['g'], r['g'].length/2)
        for j in st.query(p.buffer(26)):
            o = S[j]
            if o is not r and o['g'].distance(p) < 26 and turn(heading(o['g'], o['g'].project(p)), h) > 140: return True
        return False
    for r in S:
        g = r['g']; votes = collections.Counter(); same = opp = 0
        for f in (.2, .35, .5, .65, .8):
            s = g.length*f; p = g.interpolate(s); h = heading(g, s); best = None
            for j in mt.query(p.buffer(12)):
                m = MS[j]['g']; d = m.distance(p); a = turn(heading(m, m.project(p)), h)
                if g.length < 15 and not alike(MS[j]['t_rechov'], r['name']): continue          # the few metres between two carriageways are not the side street that begins there
                if d < 12 and min(a, 180-a) < 25 and (best is None or d < best[0]): best = (d, MS[j]['k_kivun'], a < 90)
            if best: votes[best[1:]] += 1
            if lt is not None and REG.contains(p):
                for j in lt.query(p.buffer(9)):
                    q = LN[j]['g']
                    if q.distance(p) < 9: a = turn(heading(q, q.project(p)), h); same += a < 30; opp += a > 150
        now = 'two' if r['fw'] and r['bw'] else 'fwd' if r['fw'] else 'bwd'; new = None
        if votes:
            k, along = votes.most_common(1)[0][0]
            if k in (1, 2): new = 'fwd' if (k == 1) == along else 'bwd'
        t = '' if not same+opp else 'fwd' if opp <= .2*same else 'bwd' if same <= .2*opp else 'two'
        if t in ('fwd', 'bwd'): new = t
        elif t == 'two': new = None
        if new and new != now and not twin(r): r['fw'], r['bw'] = new != 'bwd', new != 'fwd'; done.append((r['name'] or r['k'], now, new, round(g.centroid.x), round(g.centroid.y)))
    print('directions corrected', len(done), done)


# ------------------------------------------------------------------------------------------------ position and width
class Drift:
    """The street and path lines (OpenStreetMap) lie up to three metres beside the municipal plots, differently in every quarter. Narrow streets show it: their line should run in the middle
    between the plots. `Drift(x, y)` is that shift as a smooth field; everything drawn on the same photo (crossings, benches) moves with it."""
    def __init__(self, surf, ROW, box_, nb=None, cell=40., rad=110.):
        from scipy.interpolate import RegularGridInterpolator as RG
        tree = STRtree(lanes.flat(ROW)); A = []
        S = [r for r in surf if r['k'] != 'service' and not r['bri'] and r['g'].length > 32]; smp = [lanes.sample(r['g'].coords, max(4, int(r['g'].length/8))) for r in S]; at = np.cumsum([0]+[len(s[0]) for s in smp]); I = lanes.cuts(np.concatenate([s[1] for s in smp]), np.concatenate([s[2] for s in smp]), tree, 20.)
        for q, (s, P, D) in enumerate(smp):
            for i in range(len(s)):
                if s[i] < 12 or s[i] > s[-1]-12: continue
                v = [(max(0, x, -y), x, y) for x, y in I[at[q]+i]]
                if v: e, x, y = min(v)
                if v and e < 3.5 and 5.5 < y-x < 15.5 and x > -18 and y < 18: A.append((*P[i], D[i][1], -D[i][0], (x+y)/2))
        A = np.array(A); X = np.arange(box_[0], box_[2]+cell, cell); Y = np.arange(box_[1], box_[3]+cell, cell); F = np.zeros((len(X), len(Y), 2)); N = A[:, 2:4]
        for i, x in enumerate(X):
            for j, y in enumerate(Y):
                w = np.exp(-((A[:, 0]-x)**2+(A[:, 1]-y)**2)/(2*rad*rad)); d = np.zeros(2)
                for _ in range(8): e = A[:, 4]-N@d; u = w/(1+(e/1.1)**2); d = np.linalg.solve((N*u[:, None]).T@N+np.eye(2)*2., (N*u[:, None]).T@A[:, 4])
                F[i, j] = d
        if nb:                                               # beside another region its shift counts, faded out over 160 m
            U, V, G = pickle.load(open(os.path.join(nb['work'], 'ground.pkl'), 'rb'))['drift']; s = nb['own'][0]-16; k = int(np.argmin(abs(X-s))); I = lambda x: int(np.argmin(abs(U-x))); q = np.clip([int(round((y-V[0])/cell)) for y in Y], 0, len(V)-1); out = np.array([max(V[0]-y, y-V[-1], 0) for y in Y]); D = (G[I(X[k])][q]-F[k])*np.exp(-out/130.)[:, None]
            for i, x in enumerate(X): F[i] = F[i]+D*max(0, 1-(X[k]-x)/160) if x <= X[k] else np.where((out == 0)[:, None], G[I(x)][q], F[i])
        self.X, self.Y, self.F = X, Y, F; self.f = RG((X, Y), F, bounds_error=False, fill_value=0.); e = A[:, 4]-(N*self.f(A[:, :2])).sum(1)
        print('street lines shifted by', np.hypot(F[..., 0], F[..., 1]).max().round(1), 'm at most; beside the middle of narrow streets before', np.percentile(abs(A[:, 4]), [50, 80]).round(1), 'after', np.percentile(abs(e), [50, 80]).round(1))
    @staticmethod
    def at(g, x, y):                                         # for the later steps: from the stored grid
        X, Y, F = g; i = min(max((x-X[0])/(X[1]-X[0]), 0), len(X)-1.001); j = min(max((y-Y[0])/(Y[1]-Y[0]), 0), len(Y)-1.001); a, b = int(i), int(j); u, v = i-a, j-b
        d = F[a, b]*(1-u)*(1-v)+F[a+1, b]*u*(1-v)+F[a, b+1]*(1-u)*v+F[a+1, b+1]*u*v; return x+d[0], y+d[1]
    def __call__(self, x, y): d = self.f(((x, y),))[0]; return x+d[0], y+d[1]
    def line(self, g): c = np.array(g.coords)[:, :2]; return LineString(c+self.f(c))
def kerbs(r, L, R, lo, sl, sr, plot):
    """distance of the two kerbs from the street line (left, right; one may be negative: the line then runs beside the asphalt)
    L, R: to the plot line or the garden in the middle of a boulevard; lo: to the other carriageway; sl, sr: a park or garden begins there, so no pavement; plot: runs across private ground"""
    n = r['lanes']; need = n*2.9/2; cap = dict(primary=15., secondary=12.5, tertiary=9.5).get(r['k'], 5.4); two = r['fw'] == r['bw']
    if plot: a, b = min(L-.5, 3.7 if two else 3.2), min(R-.5, 3.7 if two else 3.2); return (a, b) if a+b > 3 else ((a-b)/2+1.6, (b-a)/2+1.6)
    T = L+R if lo > 90 else R*2+min(lo, 2*L); side = min(6., max(1.6, .18*T))
    if lo > 90 and L+R < 7.5: side = .3; r['alley'] = True   # no pavements in an alley
    a = L-(.35 if sl else side); b = R-(.35 if sr else side)
    if lo < 90:                                              # one half of a dual carriageway
        r['med'] = True
        if L > lo*.55 and not sl:
            if lo < 2*max(need, 3.)+1.6: a = lo/2; r['med'] = False
            else: a = min(a, max(need, min(lo/2-.9, need+1.2)))
            b = min(b, max(need, n*3.4-min(a, need)+2.3))
        else: b = min(b, max(n*3.4+(4.4 if n == 1 else 2.3), 4.)-a)
    if a >= 1.8 and b >= 1.8: a, b = min(cap, a), min(cap, b)
    else:
        w = min(a+b, 2*cap if cap > 6 else 9.6)
        if a < b: b = min(b, w-a)
        else: a = min(a, w-b)
    if a+b < 3.4: m = (b-a)/2; a, b = 1.7-m, 1.7+m
    return a, b
# drawn as streets by OpenStreetMap, but nobody can drive there (aerial photo 2026): name, a point on the line, what it is. The streets inside the army base are left out as a whole.
NO_CARS = [('יורם קניוק', -161, -485, 'pedestrian'), ('שדרות דוד בן גוריון', -515, 967, None), ('שדרות דוד בן גוריון', -526, 974, None), ('פועה', 417, 322, None), (None, 100, 374, None), (None, 88, 379, None)]
PRIVATE = [(636, 440, 706, 500)]                             # drives under buildings
def close(roads, base):
    """takes out what is not a street for cars; returns the streets that stay (pedestrian streets stay as paths)"""
    out = []; n = collections.Counter()
    for r in roads:
        c = r['g'].interpolate(.5, normalized=True)
        if r['lanes'] > 0 and r['k'] != 'motorway' and r['name'] != 'מנחם בגין':
            if r['k'] in ('unclassified', 'residential', 'service', 'living_street') and r['g'].intersection(base).length > .5*r['g'].length: n['base'] += 1; continue
            q = next((q for q in NO_CARS if (q[0] or '') == (r['name'] or '') and math.dist(q[1:3], (c.x, c.y)) < 16), None)
            if q and q[3]: r['k'], r['lanes'], r['w'] = q[3], 0, 7.; n['on foot'] += 1
            elif q or r['k'] != 'service' and any(a < c.x < d and b < c.y < e for a, b, d, e in PRIVATE): n['closed'] += 1; continue
        out.append(r)
    print('streets without cars', dict(n)); return out
