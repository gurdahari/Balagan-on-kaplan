"""kit_check.py - looks for things that would flicker or look broken in the game: parallel faces closer than 1.5 mm that overlap, faces on the wall plane.
Usage: python kit_check.py [-b] [-v] [prefix ..]     reads the written pack; -b builds the parts afresh instead; -v lists the largest places"""
import sys, numpy as np
from kit import *
import kit, kit_build
from pack import read_pack
from shapely.geometry import Polygon as P2
def check(p, ix, l, wall, gap=1.5):
    T = p[ix].astype(float); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); a = np.linalg.norm(n, axis=1)/2; n = n/np.maximum(2*a[:, None], 1e-9); d = (n*T.mean(1)).sum(1); out = []; ok = a > 60     # mm2
    if wall:
        w = ok & (n[:, 2] > .99) & (np.abs(T[:, :, 2]).max(1) < 1.5)
        if w.any(): out.append(('on the wall plane', int(w.sum()), 0, [(0, T[np.argmax(w)].mean(0).round().tolist(), '', '')]))
    k = np.nonzero(ok)[0]; key = {}
    for i in k: key.setdefault(tuple(np.round(n[i]*12).astype(int)), []).append(i)
    L = []
    for g in key.values():
        g = np.array(g); o = np.argsort(d[g]); g = g[o]; dg = d[g]; u = np.cross(n[g[0]], [0, 1, 0] if abs(n[g[0]][1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(n[g[0]], u); Q = np.stack([T[g] @ u, T[g] @ v], 2); lo, hi = Q.min(1), Q.max(1)
        for i in range(len(g)):
            j = i+1
            while j < len(g) and dg[j]-dg[i] < 14:
                if n[g[i]] @ n[g[j]] > .9995 and (lo[i] < hi[j]-.5).all() and (lo[j] < hi[i]-.5).all() and abs(n[g[i]] @ (T[g[j]].mean(0)-T[g[i]][0])) < 6:
                    A, B = P2(Q[i]), P2(Q[j]); s = A.intersection(B)
                    if s.area > 40 and s.buffer(-.6).area > 5: 
                        c = s.centroid; q = u*c.x+v*c.y; w = n[g[0]]; h = [((T[k][0]-q) @ n[k])/(w @ n[k]) for k in (g[i], g[j])]; e = abs(h[1]-h[0])      # height of both planes over the middle of the common area
                        if e < gap: q = q+w*h[0]; L.append((s.area/100, q.round().astype(int).tolist(), n[g[i]].round(2).tolist(), f'{e:.1f} mm layers {l[ix[g[i]][0]]} {l[ix[g[j]][0]]}'))
                j += 1
    if L: L.sort(key=lambda q: -q[0]); out.append(('overlap', len(L), sum(q[0] for q in L), L))
    return out
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if q[0] != '-']; tot = 0; new = '-b' in sys.argv; W = ('wall', 'balcony')
    if not new: m, b = read_pack(kit_build.OUT)
    for name in (MODS if new else m['modules']):
        if a and not any(name.startswith(q) for q in a): continue
        if new: D = [(L['p'], L['ix'], L['l']) for L in kit.build(name)]
        else: D = [(b['p'][L['v0']:L['v0']+L['v']], b['ix'][L['i0']:L['i0']+L['i']].reshape(-1, 3), b['l'][L['v0']:]) for L in m['modules'][name]['lods']]
        for q, (p, ix, l) in enumerate(D):
            for what, k, s, L in check(p, ix, l, MODS[name]['kind'] in W):
                tot += 1; print(f'{name:20s} LOD{q} {what} {k}  {s:.0f} cm2'); 
                if '-v' in sys.argv: [print('      ', f'{x[0]:.1f} cm2', *x[1:]) for x in L[:4]]
    print('problems:', tot)
