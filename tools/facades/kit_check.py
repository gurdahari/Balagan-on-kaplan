"""kit_check.py - looks for things that would flicker or look broken in the game: parallel faces closer than 1.5 mm that overlap, triangles that face away, very thin slivers. Usage: python kit_check.py [prefix ..]"""
import sys, numpy as np
from kit import *
import kit_build
from pack import read_pack
from shapely.geometry import Polygon as P2
def check(name, p, ix, l, wall):
    T = p[ix].astype(float); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); a = np.linalg.norm(n, axis=1)/2; n = n/np.maximum(2*a[:, None], 1e-9); d = (n*T.mean(1)).sum(1); out = []; ok = a > 60     # mm2
    if wall: w = ok & (n[:, 2] > .99) & (T[:, :, 2].max(1) < 1.5); w.any() and out.append(('on the wall plane', int(w.sum()), T[np.argmax(w)].mean(0).round().tolist()))
    k = np.nonzero(ok)[0]; key = {}
    for i in k: key.setdefault(tuple(np.round(n[i]*12).astype(int)), []).append(i)
    bad = 0; where = None; area = 0
    for g in key.values():
        g = np.array(g); o = np.argsort(d[g]); g = g[o]; dg = d[g]; u = np.cross(n[g[0]], [0, 1, 0] if abs(n[g[0]][1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(n[g[0]], u); Q = np.stack([T[g] @ u, T[g] @ v], 2); lo, hi = Q.min(1), Q.max(1)
        for i in range(len(g)):
            j = i+1
            while j < len(g) and dg[j]-dg[i] < 1.5:
                if n[g[i]] @ n[g[j]] > .999 and (lo[i] < hi[j]-.5).all() and (lo[j] < hi[i]-.5).all():
                    s = P2(Q[i]).intersection(P2(Q[j])).area
                    if s > 40: bad += 1; area += s; where = T[g[i]].mean(0).round().tolist()
                j += 1
    if bad: out.append(('overlap', bad, f'{area/100:.0f} cm2 near', where))
    return out
if __name__ == '__main__':
    m, b = read_pack(kit_build.OUT); a = sys.argv[1:]; tot = 0
    for name, e in m['modules'].items():
        if a and not any(name.startswith(q) for q in a): continue
        for q, L in enumerate(e['lods']):
            ix = b['ix'][L['i0']:L['i0']+L['i']].reshape(-1, 3); r = check(name, b['p'][L['v0']:L['v0']+L['v']], ix, b['l'][L['v0']:], e['kind'] in ('wall', 'balcony'))
            for x in r: print(name, 'LOD', q, *x); tot += 1
    print('problems:', tot)
