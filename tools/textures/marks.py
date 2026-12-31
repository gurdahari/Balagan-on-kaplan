"""Atlas of damage marks for game/js/fx/marks.js: 4 x 4 tiles of 256 px, made from noise, broken cells and random walks (no photos).
R = depth of the damage 0..1: its contours are the edges of paint, plaster and brick, so one tile gives a small chip or a deep hole
G = cracks as a soft ramp (1 on the line, 0 six pixels away), so they stay sharp when they are enlarged; long cracks of walls are lines of the shader
B = tone of the broken facets (fine grain comes from the noise texture of the houses)
python3 marks.py out.webp [preview.png]"""
import sys, numpy as np
from PIL import Image
sm = lambda e0, e1, v: (lambda t: t*t*(3-2*t))(np.clip((v-e0)/(e1-e0), 0, 1))
def grid(n): global S, X, Y, x, y, r, a, edge; S = n; Y, X = np.mgrid[0:S, 0:S]; x = (X+.5)/S*2-1; y = 1-(Y+.5)/S*2; r = np.hypot(x, y); a = np.arctan2(y, x); edge = sm(1., .86, np.maximum(np.abs(x), np.abs(y)))
def fine(f, *q, k=3, **o):
    """calculates a tile three times as fine and averages it, so that the borders of the cells have no steps"""
    grid(256*k); v = f(*q, **o); grid(256); return tuple(w.reshape(256, k, 256, k).mean((1, 3)) for w in v)
grid(256)

def noise(seed, beta, lo=1):
    g = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(S)[:, None]*S, np.fft.fftfreq(S)[None]*S); k = np.where(f < lo, 0, 1/np.maximum(f, 1)**beta)
    n = np.fft.ifft2(np.fft.fft2(g.standard_normal((S, S)))*k).real; return (n-n.mean())/n.std()

def cells(seed, n, stretch=1.):
    """nearest seed of every pixel: index, position of the seeds, distance to the border of the cell"""
    g = np.random.default_rng(seed); p = g.uniform(-1.05, 1.05, (n, 2)); d1 = np.full((S, S), 9.); d2 = d1.copy(); k = np.zeros((S, S), int)
    for i, (u, v) in enumerate(p):
        d = np.hypot((x-u)/stretch, y-v); near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); d1 = np.where(near, d, d1); k[near] = i
    return k, p, d2-d1

def lines(seed, starts, step=5., wild=.26, fork=.10, keep=.985):
    """cracks as random walks that fork; starts = [x, y, angle, length, width] in pixels"""
    g = np.random.default_rng(seed); P = []; todo = [tuple(s) for s in starts]
    while todo:
        u, v, t, L, w = todo.pop(); t0 = t; done = 0.
        while done < L:
            k = w*(1-done/L)**.55; P.append((u, v, k)); t += g.normal(0, wild)+(t0-t)*.22; u += np.cos(t)*step*.5; v += np.sin(t)*step*.5; done += step*.5
            if g.random() < fork*.5 and L-done > 14: todo.append((u, v, t+g.choice([-1, 1])*g.uniform(.45, 1.1), (L-done)*g.uniform(.3, .75), k*.72))
            if not (-6 < u < S+6 and -6 < v < S+6): break
    d = np.full((S, S), 99.)
    for u, v, k in P:
        i0, i1, j0, j1 = [int(np.clip(q, 0, S)) for q in (v-12, v+13, u-12, u+13)]
        if i1 > i0 and j1 > j0: d[i0:i1, j0:j1] = np.minimum(d[i0:i1, j0:j1], np.hypot(X[i0:i1, j0:j1]+.5-u, Y[i0:i1, j0:j1]+.5-v)-k*.25)
    return np.clip(1-np.maximum(d, 0)/6, 0, 1)

def ring(seed, amp, k0=2, k1=9):
    g = np.random.default_rng(seed); q = np.zeros((S, S))
    for k in range(k0, k1): q += g.normal()/k**.8*np.cos(k*a+g.uniform(0, 6.3))
    return q*amp

def spall(seed, n=150, square=0., amp=.16):
    """broken out area with angular flakes at its edge"""
    m = r if not square else (np.abs(x)**(2+square)+np.abs(y)**(2+square))**(1/(2+square)); R = .80*(1+ring(seed, amp)); f = 1-m/np.maximum(R, .3)+.05*noise(seed+1, 2.1, 2)
    k, p, b = cells(seed+3, n); j = np.clip(((p[:, 0]+1)/2*S).astype(int), 0, S-1); i = np.clip(((1-p[:, 1])/2*S).astype(int), 0, S-1); g = np.random.default_rng(seed+4)
    k2, p2, _ = cells(seed+5, n*4); j2 = np.clip(((p2[:, 0]+1)/2*S).astype(int), 0, S-1); i2 = np.clip(((1-p2[:, 1])/2*S).astype(int), 0, S-1)
    c = f[i, j]+g.normal(0, .035, n); c2 = f[i2, j2]+g.normal(0, .02, n*4); return np.clip((.46*f+.32*c[k]+.22*c2[k2])*1.08, 0, 1)*edge, .5*g.random(n)[k]+.5*g.random(n*4)[k2]

def around(seed, n, r0, L, w):
    g = np.random.default_rng(seed); o = []
    for i in range(n):
        t = (i+g.uniform(-.35, .35))/n*6.283; q = r0*S/2*g.uniform(.75, 1.1); o.append([S/2+np.cos(t)*q, S/2+np.sin(t)*q, t, L*g.uniform(.45, 1.), w*g.uniform(.6, 1.)])
    return o

def splash(seed, runs):
    g = np.random.default_rng(seed); f = 1-r/np.maximum(.42*(1+ring(seed, .42, 3, 14)), .06)
    for i in range(70):   # drops thrown outwards, long along their way
        t = g.uniform(0, 6.283); q = g.uniform(.3, .93); s = g.uniform(.008, .035)*(1.25-q); u = np.cos(t)*q; v = np.sin(t)*q; e = (x-u)*np.cos(t)+(y-v)*np.sin(t); h = -(x-u)*np.sin(t)+(y-v)*np.cos(t); f = np.maximum(f, .9-np.hypot(e/(s*g.uniform(1.4, 4)), h/s)*.45)
    for i in range(runs):   # runs down the wall: lower parts have smaller values, so they appear later
        u = g.normal(0, .20); v = -g.uniform(0, .22); L = g.uniform(.25, .72); w = g.uniform(.010, .022); c = u+.012*np.sin(y*9+i); t = np.clip((v-y)/L, 0, 1); k = np.where(y < v, 1, 0); f = np.maximum(f, k*(.92-.62*t-np.maximum(0, np.abs(x-c)/(w*(1+.8*(t > .9)))-1)*.7))
    return np.clip(f, 0, 1)*edge

def scratches(seed):
    g = np.random.default_rng(seed); f = np.zeros((S, S)); u = (X+.5)/S
    for i in range(46):
        v = np.clip(g.normal(0, .36), -.95, .95); w = g.uniform(.004, .022); c = g.random(); L = g.uniform(.12, .55); d = np.abs((u-c+.5)%1-.5)/L; k = g.uniform(.35, 1.); f = np.maximum(f, k*np.clip(1.25-np.abs(y-v-.02*np.sin(u*6.283+i))/w, 0, 1)*sm(1, .6, d))
    band = np.clip(.42*sm(.95, .25, np.abs(y))*(.6+.4*noise(seed+1, 1.4, 3)), 0, 1); return np.clip(np.maximum(f, band), 0, 1)*sm(1., .93, np.abs(y))

def wood(seed):
    g = np.random.default_rng(seed); n = 34; L = g.uniform(.25, 1., n); w = np.sort(g.uniform(-1, 1, n)); k = np.argmin(np.abs(y[..., None]*1.0-w), -1); s = L[k]*.95*(1-np.abs(y)**1.6); f = 1-np.abs(x+.02*noise(seed, 1.8, 2))/np.maximum(s, .02); return np.clip(f+.03*noise(seed+1, .8, 10), 0, 1)*edge

def dent(seed): f = np.clip(1-r**1.15*(1+ring(seed, .06, 2, 6)), 0, 1); return np.clip(f*f*(3-2*f)+.02*noise(seed, 2.2, 2)*f, 0, 1)*edge

star = lambda s, n, L: lines(s, around(s, n, .04, L, 2.1), wild=.20, fork=.09)
T = []; flat = np.full((S, S), .5)
for i in range(4): (d, tone) = fine(spall, 100+i*10, [150, 110, 190, 130][i]); T.append((d, lines(140+i, around(140+i, 5, .62, 44, 1.2), wild=.3), tone))                                    # 0-3 flakes of plaster
for i in range(2): (d, tone) = fine(spall, 200+i*10, 170, square=2.2, amp=.13); T.append((d, lines(240+i, around(240+i, 9, .72, 50, 1.5), wild=.3), tone))                                  # 4 5 large breach
T.append((np.clip(1-r*4, 0, 1), star(300, 9, 118)))                                                                                                              # 6 star of cracks
T.append((np.zeros((S, S)), lines(310, [[8, 40, .62, 330, 2.0], [120, 118, 1.5, 120, 1.3], [170, 150, -.7, 90, 1.2]], wild=.26, fork=.035)))                                               # 7 long crack
for i in range(2): T.append((np.clip((1-r/np.maximum(.62*(1+ring(400+i, .20, 3, 12)), .12))*1.25+.05*noise(410+i, 1.6, 4)*sm(1, .5, r), 0, 1)*edge, lines(420+i, around(420+i, 6, .30, 62, 1.1), wild=.25, fork=.05)))   # 8 9 bullet
for i in range(2): T.append((splash(500+i*7, 15+i*6), np.zeros((S, S))))                                                                                         # 10 11 splash
T.append((scratches(600), np.zeros((S, S))))                                                                                                                     # 12 scrape, repeats in x
T.append((np.clip((1-r)*1.25+.17*noise(700, 2.0, 1)*sm(1.05, .4, r), 0, 1)*edge, np.zeros((S, S))))                                                             # 13 soot
T.append((wood(800), lines(810, [[128, 60+i*30, i%2*3.14159, 100, 1.] for i in range(5)], wild=.05, fork=.02)))                                                  # 14 split wood
T.append((dent(900), scratches(910)*sm(.8, .2, r)))                                                                                                              # 15 dent in sheet metal
out = np.zeros((S*4, S*4, 3), np.uint8)
for i, (d, g, *b) in enumerate(T):
    q = np.stack([d, np.round(g*60)/60, np.round((b[0] if b else flat)*24)/24], -1); j, k = divmod(i, 4); out[j*S:(j+1)*S, k*S:(k+1)*S] = np.round(np.clip(q, 0, 1)*255)
Image.fromarray(out).save(sys.argv[1], lossless=True, method=6)
if len(sys.argv) > 2: Image.fromarray(out).save(sys.argv[2])
