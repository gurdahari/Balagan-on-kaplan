"""Traces of use on streets and pavements -> game/assets/tex/road.webp (2048 px on 40 x 40 m, repeats; own work, nothing photographed).
r = asphalt, brightness (.5 = as it is): repairs, trenches of pipes, sealed and open cracks, oil, tyre marks
g = asphalt, .5 = as it is, brighter = smoother (tar, oil, iron lids)
b = pavement, brightness (.5 = as it is): exchanged stones, chewing gum, drops, dust along the joints of slabs"""
import os, sys, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
N, M = 2048, 40.; K = N/M; R = np.random.default_rng(23); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/tex/road.webp')
fx = np.fft.fftfreq(N)*N; KX, KY = np.meshgrid(fx, fx); KK = np.hypot(KX, KY)
def field(lo, hi, p):                                        # random periodic field, wave numbers lo..hi per tile, falling with p
    a = np.where((KK > lo) & (KK < hi), np.maximum(KK, 1.)**-p, 0); f = np.real(np.fft.ifft2(np.fft.fft2(R.normal(size=(N, N)))*a)); return f/f.std()
def mask(draw, blur=.6):                                     # draws nine times so that the picture repeats without a seam
    im = Image.new('L', (N, N)); d = ImageDraw.Draw(im)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): draw(d, i*N, j*N)
    return nd.gaussian_filter(np.asarray(im).astype(float)/255, blur, mode='wrap')
def box(cx, cy, w, h, a, jag=0.):                            # corners of a turned rectangle in pixels, edges a little uneven
    P = []
    for (x0, y0), (x1, y1) in zip([(-w, -h), (w, -h), (w, h), (-w, h)], [(w, -h), (w, h), (-w, h), (-w, -h)]):
        n = max(2, int(np.hypot(x1-x0, y1-y0)/18))
        for k in range(n): t = k/n; P.append((x0+(x1-x0)*t+R.normal()*jag, y0+(y1-y0)*t+R.normal()*jag))
    c, s = np.cos(a), np.sin(a); return [(cx+x*c-y*s, cy+x*s+y*c) for x, y in P]
poly = lambda P, v=255: lambda d, ox, oy: d.polygon([(x+ox, y+oy) for x, y in P], fill=v)
def walk(x, y, a, n, step, turn, pull=.12):                  # a crack: a walk that keeps its direction
    P = [(x, y)]; b = a
    for _ in range(n): b += R.normal()*turn-(b-a)*pull; x += np.cos(b)*step; y += np.sin(b)*step; P.append((x, y))
    return P
line = lambda P, w, v=255: lambda d, ox, oy: d.line([(x+ox, y+oy) for x, y in P], fill=v, width=w, joint='curve')
A0 = 0.                                                      # the shader turns the picture into the direction of the streets
big, mid, fine, grit = field(0, 9, 1.0), field(4, 60, 1.1), field(60, 420, .6), field(300, 1024, 0)
road = np.zeros((N, N)); gloss = np.zeros((N, N))
road += .035*big+.018*mid                                    # slowly changing shade
# repairs: older ones greyer than the road, newer ones almost black, each with a seam of tar
for k in range(26):
    along = k % 3 == 0; w, h = (R.uniform(.35, .55), R.uniform(2.5, 9.)) if along else (R.uniform(.5, 1.7), R.uniform(.45, 1.5)); a = A0+(R.random() < .5)*np.pi/2+R.normal()*.03
    P = box(R.random()*N, R.random()*N, w*K, h*K, a, 1.1); m = mask(poly(P), .8); new = R.random(); e = np.clip(m-nd.gaussian_filter(nd.grey_erosion(m, size=(5, 5), mode='wrap'), .8, mode='wrap'), 0, 1)
    tone = -.17+.20*new if new < .8 else .055; road = road*(1-m*.85)+m*(tone+.022*mid+.02*fine)-e*.20*R.uniform(.35, 1.); gloss += m*(.06-.10*new)+e*.22
# sealed cracks: bands of tar
for k in range(20):
    P = walk(R.random()*N, R.random()*N, A0+(R.random() < .4)*np.pi/2+R.normal()*.22, int(R.uniform(9, 34)), 13, .30); m = mask(line(P, int(R.integers(3, 6))), .8); m *= .55+.45*(fine > -.8); road -= .23*m; gloss += .30*m
# open cracks: thin, forked
for k in range(46):
    P = walk(R.random()*N, R.random()*N, R.random()*6.28, int(R.uniform(12, 50)), 6, .42, .08); draws = [line(P, 1, 210)]
    for q in range(R.integers(1, 4)): i = R.integers(len(P)); draws.append(line(walk(*P[i], R.random()*6.28, int(R.uniform(5, 18)), 5, .45), 1, 170))
    road -= .20*mask(lambda d, ox, oy: [f(d, ox, oy) for f in draws], .55)
# crazed asphalt: a net of small cracks in a few spots
from scipy.spatial import cKDTree
Y, X = np.mgrid[0:N, 0:N].astype(float); pts = R.random((5200, 2))*N; T = cKDTree(np.concatenate([pts+[i*N, j*N] for i in (-1, 0, 1) for j in (-1, 0, 1)])); d, _ = T.query(np.stack([(X+2.2*field(8, 90, .8)) % N, (Y+2.2*field(8, 90, .8)) % N], -1).reshape(-1, 2), k=2, workers=-1); net = np.exp(-((d[:, 1]-d[:, 0]).reshape(N, N)/1.15)**2)
spot = np.clip((field(2, 14, .7)-1.25)*1.6, 0, 1); road -= .17*net*spot+.03*spot
# oil and water stains, dripped where cars stand
def blobs(n, r0, r1, soft):
    o = np.zeros((N, N))
    for _ in range(n):
        r = R.uniform(r0, r1)*K; cx, cy = R.random(2)*N; s = int(r*2.2); yy, xx = np.mgrid[-s:s+1, -s:s+1]; an = np.arctan2(yy, xx); q = np.hypot(xx, yy)/(r*(1+.22*np.sin(an*3+R.random()*6)+.12*np.sin(an*7+R.random()*6))); v = np.clip((1-q)/soft, 0, 1)*R.uniform(.35, 1.)
        iy, ix = (np.arange(-s, s+1)+int(cy)) % N, (np.arange(-s, s+1)+int(cx)) % N; o[np.ix_(iy, ix)] = np.maximum(o[np.ix_(iy, ix)], v)
    return o
oil = blobs(34, .10, .34, .8); road -= .16*oil; gloss += .22*oil; drops = blobs(420, .015, .05, .5); road -= .11*drops; gloss += .10*drops
# tyre marks of hard braking: pairs of fading lines
for k in range(5):
    x, y = R.random(2)*N; a = A0+R.normal()*.10+(k % 2)*np.pi/2; L = R.uniform(4, 11)*K; b = R.normal()*.10; t = np.linspace(0, 1, 26); cx, cy = x+np.cos(a+b*t)*L*t, y+np.sin(a+b*t)*L*t
    for s in (-.72, .72): m = mask(line([(p-np.sin(a)*s*K, q+np.cos(a)*s*K) for p, q in zip(cx, cy)], int(.19*K)), 1.6); road -= .085*m*(.6+.4*(fine > -.3)); gloss += .03*m
# lids: iron in a ring of concrete
for k in range(5):
    cx, cy = R.random(2)*N; r = .33*K; dx = (X-cx+N/2) % N-N/2; dy = (Y-cy+N/2) % N-N/2; q = np.hypot(dx, dy); lid = np.clip(r-q, 0, 1); ring = np.clip(r*1.42-q, 0, 1)*(1-lid); gap = np.exp(-((q-r)/1.1)**2)+np.exp(-((q-r*1.42)/1.2)**2)*.6
    pat = ((np.floor(dx/3.1)+np.floor(dy/3.1)) % 2)*.075*(q < r*.88)+.05*(np.abs(q-r*.90) < 1.2); road = road*(1-lid-ring)+lid*(-.20+pat)+ring*(.075+.03*fine)-.26*gap; gloss = gloss*(1-lid-ring)+lid*(.34+pat)
# square lids of cables and a drain
for k in range(4):
    a = A0+(k % 2)*np.pi/2; w, h = ((.30, .30), (.55, .30), (.30, .30), (.24, .42))[k]; cx, cy = R.random(2)*N; m = mask(poly(box(cx, cy, w*K, h*K, a)), .5); e = np.clip(nd.grey_dilation(m, size=(5, 5), mode='wrap')-m, 0, 1); bars = (np.floor(((X-cx)*np.cos(a)+(Y-cy)*np.sin(a))/2.6) % 2)*(.16 if k == 3 else .05); road = road*(1-m)+m*(-.17-bars)-.20*e; gloss = gloss*(1-m)+m*.30
road += .020*fine+.012*grit
# pavement: shade of trodden ways, stones of another delivery, chewing gum, drops, leaves rubbed into the ground
pave = .030*big[::-1]+.030*mid[:, ::-1]; cell = .20*K
for k in range(15):
    w, h = R.uniform(.3, 1.6), R.uniform(.2, 1.1); m = mask(poly(box(round(R.random()*N/cell)*cell, round(R.random()*N/cell)*cell, round(w*K/cell)*cell, round(h*K/cell)*cell, 0)), .6); pave = pave*(1-m*.6)+m*R.choice([-.09, .075, .10, -.05])
gum = np.zeros((N, N))
for k in range(1500):
    cx, cy = int(R.random()*N), int(R.random()*N); r = R.uniform(.9, 1.9); yy, xx = np.mgrid[-3:4, -3:4]; v = np.clip(r+.5-np.hypot(xx, yy*R.uniform(.8, 1.3)), 0, 1)*(-1 if R.random() < .72 else .55); iy, ix = (np.arange(-3, 4)+cy) % N, (np.arange(-3, 4)+cx) % N; gum[np.ix_(iy, ix)] = np.where(np.abs(v) > np.abs(gum[np.ix_(iy, ix)]), v, gum[np.ix_(iy, ix)])
pave += .15*gum; st = blobs(46, .12, .7, .9); pave -= .085*st*(.7+.3*(mid > 0)); pave -= .10*blobs(260, .02, .07, .6); pave += .012*fine
rgb = np.stack([np.clip(.5+road*1.35, 0, 1), np.clip(.5+gloss, 0, 1), np.clip(.5+pave*1.35, 0, 1)], -1)
out = sys.argv[1] if len(sys.argv) > 1 else OUT; Image.fromarray((rgb*255+.5).astype(np.uint8)).save(out, quality=80, method=6); print(out, os.path.getsize(out)//1024, 'kB', 'mean', rgb.reshape(-1, 3).mean(0).round(3), 'low', np.percentile(rgb[..., 0], [1, 5, 50, 95, 99]).round(2))
