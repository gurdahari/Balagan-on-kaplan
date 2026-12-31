#!/usr/bin/env python3
"""Where the trees stand: moves trunks that grew through a kerb back onto the pavement and notes the ground under every tree and shrub.
usage: feet.py [look]        after quarters.py; reads and writes game/assets/city/base.pack.json (look: only counts)
  tp  moved positions (1/20 m from the corner of the quarter): a trunk keeps its own foot + the width of the stone behind the front of the kerb, at least 62 cm, so that a pit of one metre lies right behind the stone
  tu  kind of ground (world/ground.js), 255 = a hand-made place or none        th  its height over the terrain in cm
  ta  direction of the nearest kerb, a quarter turn = 256 steps: the pit in the paving lies along the street        td  distance to the front of that kerb in cm, 255 = further
A second run changes nothing."""
import json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(D, '../..'); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools/publish')]
from pack import read_pack, write_pack
import squeeze
C = os.path.join(ROOT, 'game/assets/city/'); Q = 256
TRUNK = np.array([.42, .25, .31, .25, .42, .36, .22, 0, 0, .18, .22, .25])  # half width of a trunk of size 1 by kind (plants.js, MIX); 7 and 8 are shrubs
WALK = [2, 3, 4, 5, 6, 7, 8, 12, 13, 25, 32, 33, 34, 35]                    # ground a trunk may be moved to
def unpack(d):
    """like read_pack, for a pack inside a larger file"""
    p = '/dev/shm/feet_%d.json' % os.getpid(); json.dump(d, open(p, 'w')); r = read_pack(p); os.remove(p); return r
def ground(P, T):
    """kind and height of the highest triangle under each point"""
    out = np.full(len(P), 255, np.uint8); top = np.full(len(P), -1e9); A, B, G, K, H = (T[k] for k in 'ABGKH')
    for s in range(0, len(P), 64):
        p = P[s:s+64, None]; d = lambda a, b: (b[None, :, 0]-a[None, :, 0])*(p[..., 1]-a[None, :, 1])-(b[None, :, 1]-a[None, :, 1])*(p[..., 0]-a[None, :, 0]); u, v, w = d(A, B), d(B, G), d(G, A); m = (u >= 0) & (v >= 0) & (w >= 0) | (u <= 0) & (v <= 0) & (w <= 0)
        for i, t in zip(*np.nonzero(m)):
            if H[t] > top[s+i]: top[s+i] = H[t]; out[s+i] = K[t]
    return out, np.where(top < -9, .14, top)
class Kerbs:
    def __init__(self, S, N):
        self.S, self.N = np.array(S), np.array(N); L = np.hypot(*(self.S[:, 2:]-self.S[:, :2]).T); n = np.maximum(1, np.ceil(L/.5)).astype(int)+1; i = np.repeat(np.arange(len(n)), n); t = np.concatenate([np.linspace(0, 1, k) for k in n]); self.i = i; self.tree = cKDTree(self.S[i, :2]+(self.S[i, 2:]-self.S[i, :2])*t[:, None])
    def near(self, P):
        """distance to the front of the nearest kerb (negative in front of it, on the road), its normal towards the pavement, its number"""
        _, k = self.tree.query(P, 12); c = self.i[k]; a = self.S[c, :2]; d = self.S[c, 2:]-a; r = P[:, None]-a; t = np.clip((r*d).sum(-1)/np.maximum((d**2).sum(-1), 1e-9), 0, 1); v = r-t[..., None]*d; e = np.hypot(v[..., 0], v[..., 1]); j = e.argmin(1); m = np.arange(len(P)); c = c[m, j]; return np.where((v[m, j]*self.N[c]).sum(1) < 0, -e[m, j], e[m, j]), self.N[c], c
def main(look):
    meta, B = read_pack(C+'base.pack.json'); B = {k:np.array(v) for k, v in B.items()}; tp = B['tp'].reshape(-1, 2).astype(float)/20; tk, ts, tn = B['tk'], B['ts']/1000., B['tn'].astype(int); n = len(tp); at = np.concatenate([[0], np.cumsum(tn)]); tri = {}; S, N, files = [], [], {}
    for z, (qi, qj, *_) in enumerate(meta['quarters']):
        f = 'q/b%d_%d.pack.json' % (qi >> 1, qj >> 1)
        if f not in files: files.clear(); files[f] = json.load(open(C+f))
        d = files[f].get('%d_%d' % (qi, qj)); s = slice(at[z], at[z+1]); tp[s] += [qi*Q, qj*Q]
        if not d: continue
        _, b = unpack(d); T = {k:[] for k in 'ABGKH'}
        for i, j, v0, nv, i0, ni in b['gt'].reshape(-1, 6).astype(int).tolist() if 'gt' in b else []:
            V = (b['gv'].reshape(-1, 2)[v0:v0+nv]-400.)/200+[i*128, j*128]; I = b['gi'][i0:i0+ni].reshape(-1, 3).astype(int); T['A'].append(V[I[:, 0]]); T['B'].append(V[I[:, 1]]); T['G'].append(V[I[:, 2]]); T['K'].append(b['gl'][v0:v0+nv][I[:, 0]]); T['H'].append(b['gh'][v0:v0+nv][I].mean(1)/1000)
        if T['A']: tri[z] = {k:np.concatenate(v) for k, v in T.items()}
        if 'cv' not in b: continue
        V = b['cv'].reshape(-1, 2)/20.; V = V+[qi*Q, qj*Q] if b['cv'].dtype == np.int16 else V; a = g = 0
        for m in b['cn'].tolist():
            for e in range(a, a+m-1):
                p, q, how = V[e], V[e+1], int(b['ck'][g]); g += 1; L = math.hypot(*(q-p))
                if L >= .02: f_ = -1 if how & 1 else 1; S.append([*p, *q]); N.append([f_*(q[1]-p[1])/L, -f_*(q[0]-p[0])/L])       # points to the pavement, as in Ground.kerbs
            a += m
    K = Kerbs(S, N); old = tp.copy(); tall = ~np.isin(tk, (7, 8)); half = TRUNK[np.minimum(tk, 11)]*np.clip(ts, .55, 1.45); want = np.maximum(.62, half*1.5+.18); kind = lambda P: tuple(np.concatenate(v) for v in zip(*[ground(P[at[z]:at[z+1]], tri[z]) if z in tri else (np.full(tn[z], 255, np.uint8), np.full(tn[z], .14)) for z in range(len(tn))]))
    sd, nv, _ = K.near(tp); go = tall & (sd < want-.01) & (sd > -.5); hist = np.histogram(sd[tall], [-9, -.5, 0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1, 1e9])[0]
    for _ in range(8):
        sd, nv, _ = K.near(tp); m = go & (sd < want-.01)
        if not m.any(): break
        tp[m] += nv[m]*np.minimum(.25, want[m]-sd[m])[:, None]
    lo = np.repeat([[q[0]*Q, q[1]*Q] for q in meta['quarters']], tn, axis=0); tp = np.clip(tp, lo+.05, lo+Q-.05); u, h = kind(tp); u0, h0 = kind(old)
    for f in (.5, 0.):                                             # no ground for it there (a wall, a house, another road): half the way or none
        bad = go & ~np.isin(u, WALK) & np.isin(u0, WALK); tp[bad] = old[bad]+(tp[bad]-old[bad])*f; u, h = kind(tp)
    sd, nv, c = K.near(tp); d = K.S[c, 2:]-K.S[c, :2]; ta = (np.arctan2(d[:, 1], d[:, 0]) % (math.pi/2))/(math.pi/2)*256; far = np.hypot(*(tp-old).T); print(n, 'trees and shrubs, trees on ground of kind', dict(zip(*(v.tolist() for v in np.unique(u[tall], return_counts=True)))), 'shrubs', dict(zip(*(v.tolist() for v in np.unique(u[~tall], return_counts=True)))))
    print('trunks in front of the kerb, 0, 10, 20 .. cm behind it, over 1 m: before', hist.tolist(), 'after', np.histogram(sd[tall], [-9, -.5, 0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1, 1e9])[0].tolist()); print('moved %d by %.2f m in the middle, %.2f at most' % ((far > .03).sum(), np.median(far[far > .03]) if (far > .03).any() else 0, far.max())); k, m = np.unique(np.round(h*100), return_counts=True); print('heights', {int(a):int(b) for a, b in zip(k, m) if b > 40})
    if look: return
    B['tp'] = np.round((tp-lo)*20).astype(np.int16); B['tu'] = u; B['th'] = np.clip(np.round(h*100), 0, 255).astype(np.uint8); B['ta'] = np.floor(ta).astype(np.uint8); B['td'] = np.where((sd > 0) & (sd < 2.54), np.round(sd*100), 255).astype(np.uint8); f = C+'base.pack.json'; write_pack(f, meta, B); print('base.pack.json', squeeze.one(f)[2]//1000, 'kB')
if __name__ == '__main__': main('look' in sys.argv[1:])
