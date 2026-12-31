"""Real terrain: ground levels of ~6000 buildings (municipal measurement) checked against the municipal 5 m relief map, smoothed, on a 32 m triangle grid.
Every ground triangle is later cut along this grid, so T(x,y) is exactly the height of the ground mesh. Game level 0 = 20 m above sea level."""
import os, sys, pickle, collections, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gis, region
from PIL import Image
W = os.environ.get('WORK', region.R['work']); CELL = 32.; H0 = 20.; X0, Y0, NX, NY = region.R['grid']        # nodes
_t = _c = None
def coast():
    """zones and fine heights along the sea (coast.py), None where there are none"""
    global _c
    if _c is None: p = W+'coast.pkl'; _c = pickle.load(open(p, 'rb')) if not region.CENTRE and os.path.exists(p) else {}
    return _c or None
def grid():
    global _t
    if _t is None: _t = pickle.load(open(W+'terrain.pkl', 'rb'))
    return _t
def T(x, y):
    g = grid(); fx = min(max((x-X0)/CELL, 0), NX-1.001); fy = min(max((y-Y0)/CELL, 0), NY-1.001); i, j = int(fx), int(fy); fx -= i; fy -= j; a, b, c, d = g[j, i], g[j, i+1], g[j+1, i], g[j+1, i+1]
    h = float(a+fx*(b-a)+fy*(c-a)) if fx+fy < 1 else float(d+(1-fx)*(c-d)+(1-fy)*(b-d)); K = coast()
    if K and K['tx'][j, i]:                              # the finer heights of the coast, as in City.fine
        q = K['tf'][K['tx'][j, i]-1]; u, v = fx*8, fy*8; i, j = int(u), int(v); u -= i; v -= j; a, b, c, d = int(q[j, i]), int(q[j, i+1]), int(q[j+1, i]), int(q[j+1, i+1]); h += (a+u*(b-a)+v*(c-a) if u+v < 1 else d+(1-u)*(c-d)+(1-v)*(b-d))/100
    return h
def build():
    im = np.array(Image.open(gis.G+'topo_all.png').convert('RGB')).astype(int); B = gis.layer(513); S = []; bands = collections.defaultdict(list)
    def col(x, y):
        i, j = int((x+1440)/2), int((1310-y)/2); return tuple(im[j, i]) if 0 <= i < 1350 and 0 <= j < 1135 else None
    for b in B:
        m = b['min_height']; c = b['g'].representative_point()
        if m and 2 < m < 40 and b['g'].area > 40: S.append((c.x, c.y, m, col(c.x, c.y))); bands[S[-1][3]].append(m)
    med = {k: float(np.median(v)) for k, v in bands.items() if k and len(v) > 25}; keys = np.array(list(med)); vals = np.array([med[tuple(k)] for k in keys])
    def band(c):
        d = ((keys-np.array(c))**2).sum(1); return vals[d.argmin()] if d.min() < 200 else None
    P = [(x, y, m) for x, y, m, c in S if c and (band(c) is None or abs(m-band(c)) < 3.2)]
    # the relief map itself, every 20 m, outside the motorway trench (colours below the 9 m bands there are the trench)
    R = []
    for x in range(-1430, 1260, 20):
        for y in range(-950, 1305, 20):
            v = band(col(x, y) or (0, 0, 0))
            if v is not None and not (470 < x < 900 and v < 9.6): R.append((x, y, v))
    try:                                             # nothing measured down in the Ayalon trench may pull the streets beside it down
        from shapely import prepare; from shapely.geometry import Point
        tr = pickle.load(open(W+'ground.pkl', 'rb'))['T'].buffer(14); prepare(tr); P = [p for p in P if not tr.contains(Point(p[0], p[1]))]; R = [p for p in R if not tr.contains(Point(p[0], p[1]))]
    except FileNotFoundError: print('no trench yet: run again after build_ground.py')
    P = np.array(P); R = np.array(R); print('levels', len(P), 'relief points', len(R), 'range', P[:, 2].min(), P[:, 2].max()); g = np.zeros((NY, NX))
    for j in range(NY):
        for i in range(NX):
            x, y = X0+i*CELL, Y0+j*CELL; w = np.exp(-((P[:, 0]-x)**2+(P[:, 1]-y)**2)/(2*38.**2)); r = np.exp(-((R[:, 0]-x)**2+(R[:, 1]-y)**2)/(2*34.**2))*.8; s = w.sum()+r.sum()
            if s < 1e-3:
                w = 1/((P[:, 0]-x)**2+(P[:, 1]-y)**2+1)**2; r = r*0; s = w.sum()
            g[j, i] = ((w*P[:, 2]).sum()+(r*R[:, 2]).sum())/s
    # light smoothing so that roads have no bumps
    for _ in range(2):
        q = np.pad(g, 1, mode='edge'); g = (q[1:-1, 1:-1]*4+q[:-2, 1:-1]+q[2:, 1:-1]+q[1:-1, :-2]+q[1:-1, 2:])/8
    pickle.dump((g-H0).astype(np.float32), open(W+'terrain.pkl', 'wb'))
if __name__ == '__main__':
    build(); 
    for n, x, y in (('Habima', -614, 0), ('Rothschild start', -640, -120), ('Kaplan/Ibn Gabirol', -430, 65), ('Kaplan/Da Vinci', -90, 65), ('Kaplan mid', 150, 65), ('Kaplan/Begin', 400, 65), ('Azrieli', 540, 150), ('Shalom bridge', 700, -10), ('Sarona', 100, -60), ('Rabin sq', -520, 640), ('Dizengoff sq', -1130, 560)): print(n, round(T(x, y)+H0, 1), 'm')
    g = grid(); sl = np.hypot(np.diff(g, axis=0)[:, :-1], np.diff(g, axis=1)[:-1, :])/CELL; print('slope median %.3f p95 %.3f max %.3f' % (np.median(sl), np.percentile(sl, 95), sl.max()))
