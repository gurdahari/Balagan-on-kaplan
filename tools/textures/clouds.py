#!/usr/bin/env python3
"""Clouds of the sky, computed once as volumes and seen from the ground: python -I tools/textures/clouds.py [out folder] [scale]

Writes game/assets/tex/clouds_fair.webp and clouds_grey.webp. Each picture is a whole sky: across = all directions (0..360 degrees, starts at +x and turns towards +z),
down = height over the horizon, row = sqrt(sin(height)), the horizon in the first row. Two halves side by side would cost a seam, so they lie one below the other:
  upper half: how much light arrives at the cloud from +x, -x, +z, -z      lower half: from above (r), from the whole sky (g), from the ground (b), alpha = how thick the cloud is
world/sky.js mixes them with the direction and the colour of the sun of the moment, so one picture serves noon, evening, night and the lights of the city.
Fair: heaps with flat feet and a few high veils. Grey: a broken cover for dull days and rain. Everything here is made from noise, no photograph is used."""
import sys, os, time
import numpy as np
from multiprocessing import Pool
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, uniform_filter1d, map_coordinates
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '../../game/assets/tex'); K = float(sys.argv[2]) if len(sys.argv) > 2 else 1.
W, H = int(2560*K), int(448*K)
VOX, N, NY, DY = 70., 768, 30, 55.                    # grid that holds the light: metres per cell, cells across, layers, metres per layer
SIZE = VOX*N


def tile(n, cells, seed):
    """a periodic cube of soft balls: 1 in the middle of a ball, 0 far from all (three sizes)"""
    r = np.random.default_rng(seed); g = (np.stack(np.meshgrid(*[np.arange(n)]*3, indexing='ij'), -1).reshape(-1, 3)+.5)/n; out = np.zeros(n**3, np.float32)
    for k, a in zip(range(3), (.625, .25, .125)):
        c = cells*2**k; i = np.stack(np.meshgrid(*[np.arange(c)]*3, indexing='ij'), -1).reshape(-1, 3); p = (i+r.random(i.shape))/c; d = cKDTree(p % 1., boxsize=1.).query(g)[0]*c; out += a*np.clip(1-d*1.05, 0, 1).astype(np.float32)
    return out.reshape(n, n, n)


def waves(n, f0, octaves, seed, gain=.5, long=1.):
    """a periodic sheet of noise with a mean of 0 and a spread of 1"""
    r = np.random.default_rng(seed); fx = np.fft.fftfreq(n)*n; q = np.meshgrid(fx, fx); f = np.hypot((q[0]*.94+q[1]*.34)*long, q[1]*.94-q[0]*.34); w = np.zeros((n, n))
    for o in range(octaves): c = f0*2**o; w += gain**o*np.exp(-((np.log2(np.maximum(f, .1)/c))**2)*2.2)/c
    a = np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n)))*w)); return ((a-a.mean())/a.std()).astype(np.float32)


KIND = dict(fair=dict(seed=11, base=1150., cover=1.02, tall=1250., f0=12, soft=.0052, veil=.5), grey=dict(seed=23, base=900., cover=-.30, tall=700., f0=17, soft=.0056, veil=.35, at=(.2, .3)))
T1 = T2 = T3 = MAP = LIGHT = None


def sheet(A, x, z, n=N):
    """reads a sheet at places in metres, smooth between the cells, endless"""
    u = (x/SIZE*n) % n; v = (z/SIZE*n) % n; i = u.astype(np.int32); j = v.astype(np.int32); f = (u-i).astype(np.float32); g = (v-j).astype(np.float32); i1 = (i+1) % n; j1 = (j+1) % n
    return (A[j, i]*(1-f)+A[j, i1]*f)*(1-g)+(A[j1, i]*(1-f)+A[j1, i1]*f)*g


def cube(A, x, y, z, period):
    n = A.shape[0]; s = n/period; q = [np.mod(v*s, n) for v in (x, y, z)]; i = [a.astype(np.int32) for a in q]; f = [(a-b).astype(np.float32) for a, b in zip(q, i)]; j = [(b+1) % n for b in i]
    c = lambda a, b: (A[a, b, i[2]]*(1-f[2])+A[a, b, j[2]]*f[2])
    return (c(i[0], i[1])*(1-f[0])+c(j[0], i[1])*f[0])*(1-f[1])+(c(i[0], j[1])*(1-f[0])+c(j[0], j[1])*f[0])*f[1]


def dens(P, x, y, z, fine=False):
    """how much water there is; y = metres over the foot of the clouds"""
    m = sheet(MAP, x, z); top = (1-(1-np.clip(m, 0, 1))**1.7)**.9*P['tall']; h = y/np.maximum(top, 1.); shape = np.clip(np.minimum(y/70., 1.), 0, 1)*np.clip((1-h)*2.4, 0, 1)*np.clip(m*3.2, 0, 1); hit = shape > .02
    out = np.zeros_like(shape); X, Y, Z = x[hit], y[hit], z[hit]; w = cube(T1, X, Y*1.15, Z, 2300.); e = np.clip(h[hit], 0, 1); d = shape[hit]-(1-w*1.6)*(.36+.95*e)
    if fine: q = cube(T2, X+w*90, Y, Z, 540.); d = d-((.62-q)*.52+(.60-cube(T3, X+q*50, Y, Z+w*30, 190.))*.30)*np.clip(1-d*1.25, 0, 1)
    out[hit] = np.clip(d*2.3, 0, 1); return out


def setup(name):
    global MAP, T1, T2, T3, LIGHT
    P = KIND[name]; T1 = tile(112, 4, P['seed']); T2 = tile(80, 5, P['seed']+1); T3 = tile(72, 5, P['seed']+5); a = waves(N, P['f0'], 4, P['seed']+2, .50); b = waves(N, 3, 2, P['seed']+3); MAP = np.clip((a+.55*b-P['cover'])*.62, 0, 1.25).astype(np.float32); MAP = gaussian_filter(MAP, 1.6, mode='wrap')
    if 'at' not in P: q = gaussian_filter(MAP, 2900/VOX, mode='wrap')+.6*gaussian_filter(MAP, 1100/VOX, mode='wrap'); j, i = np.unravel_index(np.argmin(q), q.shape); P['at'] = ((i+.5)/N, (j+.5)/N)       # whoever looks up stands below a gap
    g = (np.arange(N)+.5)*VOX; X, Z = np.meshgrid(g, g); D = np.stack([dens(P, X, np.full_like(X, (k+.5)*DY), Z) for k in range(NY)]).astype(np.float32)      # layer, z, x
    s = P['soft']*1.9; L = 18                                                                                                                               # light from the side: the next 1260 m count
    def ahead(ax, sign): c = np.cumsum(np.concatenate([D, np.take(D, range(L+1), axis=ax)], ax) if sign > 0 else np.concatenate([np.take(D, range(N-L-1, N), axis=ax), D], ax), axis=ax, dtype=np.float32); n = N; f = lambda i: np.take(c, i, axis=ax); return (f(range(L, n+L))-f(range(0, n))) if sign > 0 else (f(range(L, n+L))-f(range(0, n)))
    T = [ahead(2, 1)*VOX, ahead(2, -1)*VOX, ahead(1, 1)*VOX, ahead(1, -1)*VOX]; up = (np.cumsum(D[::-1], 0, dtype=np.float32)[::-1]-D*.5)*DY; down = (np.cumsum(D, 0, dtype=np.float32)-D*.5)*DY
    glow = lambda t: (np.exp(-s*t)+.55*np.exp(-s*t*.32)+.32*np.exp(-s*t*.09))/1.87                                                                          # light that has been thrown about many times reaches deeper
    wide = gaussian_filter(D, (1.2, 4, 4), mode=('nearest', 'wrap', 'wrap')); sky = np.exp(-s*up*.42)*np.clip(1.12-wide*.75, 0, 1); LIGHT = [glow(t).astype(np.float32) for t in T]+[glow(up*.9).astype(np.float32), sky.astype(np.float32), np.exp(-s*down*.8).astype(np.float32)]
    return P


def light(A, x, y, z):
    k = np.clip(y/DY-.5, 0, NY-1.001); a = k.astype(np.int32); f = (k-a).astype(np.float32); u = (x/VOX-.5) % N; v = (z/VOX-.5) % N; i = u.astype(np.int32); j = v.astype(np.int32); p = (u-i).astype(np.float32); q = (v-j).astype(np.float32); i1 = (i+1) % N; j1 = (j+1) % N
    g = lambda a: (A[a, j, i]*(1-p)+A[a, j, i1]*p)*(1-q)+(A[a, j1, i]*(1-p)+A[a, j1, i1]*p)*q
    return g(a)*(1-f)+g(a+1)*f


def rows(job):
    P, r0, r1 = job; rng = np.random.default_rng(r0); v = (np.arange(r0, r1)+.5)/H; sy = v*v; el = np.arcsin(np.clip(sy, 0, 1)); az = (np.arange(W)+.5)/W*2*np.pi; AZ, EL = np.meshgrid(az, el); dx, dy, dz = np.cos(EL)*np.cos(AZ), np.maximum(np.sin(EL), 2e-3), np.cos(EL)*np.sin(AZ)
    n = 84; far = 42000.; t0 = np.minimum(P['base']/dy, far); t1 = np.minimum((P['base']+P['tall'])/dy, far+3000); st = (t1-t0)/n; tr = np.ones(AZ.shape, np.float32); S = [np.zeros(AZ.shape, np.float32) for _ in range(7)]; t = t0+st*rng.random(AZ.shape)
    ox, oz = SIZE*P['at'][0], SIZE*P['at'][1]
    for k in range(n):
        x, y, z = ox+dx*t, dy*t-P['base'], oz+dz*t; live = (tr > .004) & (t < far);
        if live.any():
            a, b, c, s = x[live], y[live], z[live], st[live]; d = dens(P, a, b, c, True); on = d > .003
            if on.any():
                q = np.exp(-d[on]*np.minimum(s[on], 420.)*P['soft']*2.6); I = np.flatnonzero(live)[on]; T = tr.flat[I]; w = T*(1-q)
                for m, A in enumerate(LIGHT): S[m].flat[I] += w*light(A, a[on], b[on], c[on])
                tr.flat[I] = T*q
        t = t+st
    al = 1-tr; far_ = np.exp(-(P['base']/dy)/30000.); return r0, al*far_**.35, [s/np.maximum(al, 1e-4) for s in S], al


def veils(P):
    """thin ice clouds high above, in long soft strokes"""
    n = 1024; r = P['seed']; a = waves(n, 7, 6, r+40, .62, 3.2); b = waves(n, 3, 3, r+41); c = waves(n, 3, 2, r+43); y, x = np.mgrid[0:n, 0:n].astype(np.float32); a = map_coordinates(a, [(y+b*15) % n, (x+c*15) % n], order=1, mode='grid-wrap'); m = np.clip(waves(n, 3, 2, r+42)*.55+.12, 0, 1)
    v = (np.arange(H)+.5)/H; el = np.arcsin(v*v); az = (np.arange(W)+.5)/W*2*np.pi; AZ, EL = np.meshgrid(az, el); t = 7600./np.maximum(np.sin(EL), .035); X, Z = np.cos(EL)*np.cos(AZ)*t, np.cos(EL)*np.sin(AZ)*t; s = n/60000.; f = lambda A: map_coordinates(A, [(Z*s) % n, (X*s) % n], order=1, mode='grid-wrap'); return np.clip((f(a)*.5+.28)*f(m), 0, 1)*np.clip(np.sin(EL)*9, 0, 1)*P['veil']


if __name__ == '__main__':
    for name in KIND:
        t = time.time(); P = setup(name); step = max(4, H//64); jobs = [(P, r, min(H, r+step)) for r in range(0, H, step)]
        with Pool(int(os.environ.get('CPUS', 3))) as p: parts = sorted(p.map(rows, jobs, 1), key=lambda q: q[0])
        A = np.concatenate([q[1] for q in parts]); raw = np.concatenate([q[3] for q in parts]); L = [np.concatenate([q[2][m] for q in parts]) for m in range(7)]
        w = np.clip(raw, 0, 1)+1e-4; blur = lambda c: gaussian_filter(c, (5, 9), mode=('nearest', 'wrap')); L = [np.where(raw > .12, c, blur(c*w)/blur(w)) for c in L]                       # colour under thin edges
        if P['veil']: V = veils(P); k = V*(1-A); a = A+k; L = [(c*A+k*g)/np.maximum(a, 1e-4)*(a > 1e-3)+c*(a <= 1e-3) for c, g in zip(L, (.80, .80, .80, .80, .95, .95, .55))]; A = a
        u8 = lambda c: np.clip(c*255+.5, 0, 255).astype(np.uint8); top = np.dstack([u8(L[0]), u8(L[1]), u8(L[2]), u8(L[3])]); low = np.dstack([u8(L[4]), u8(L[5]), u8(L[6]), u8(A)])
        f = os.path.join(OUT, 'clouds_%s.webp' % name); Image.fromarray(np.vstack([top, low]), 'RGBA').save(f, quality=80, alpha_quality=88, method=6, exact=True); print('%s %dx%d, %.0f kB, covered %.2f, %.0f s' % (name, W, H*2, os.path.getsize(f)/1e3, float((A > .3).mean()), time.time()-t), flush=True)
