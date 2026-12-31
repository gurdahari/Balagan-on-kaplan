"""Two repeating pictures for the sea and the sand -> game/assets/sea/water.webp, sand.webp (512 px, own work, nothing photographed).
water: r g = slope of small waves on 8 x 8 m, b = foam: brightness order of a net of bubbles, so that "b > 1 - amount" covers just that share of the surface
sand:  r g = slope of trodden dry sand on 4 x 4 m (footprints, ridges), b = shade (.5 = mean)"""
import os, sys, numpy as np
from scipy import ndimage as nd
from PIL import Image
N = 512; R = np.random.default_rng(7); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/sea/')
fx = np.fft.fftfreq(N)*N; KX, KY = np.meshgrid(fx, fx); KK = np.hypot(KX, KY)
def field(amp):                                              # random periodic field with the given amplitude per wave number
    p = np.fft.fft2(R.normal(size=(N, N))); return np.real(np.fft.ifft2(p*amp))
def rank(a): o = np.empty(a.size); o[np.argsort(a, axis=None)] = np.linspace(0, 1, a.size); return o.reshape(a.shape)
def slope(h, m): dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*m/N); dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*m/N); return dx, dy
def save(name, r, g, b): Image.fromarray(np.stack([np.clip(np.round(c*255), 0, 255) for c in (r, g, b)], -1).astype(np.uint8)).save(OUT+name, quality=92, method=6); print(name, os.path.getsize(OUT+name)//1024, 'kB')
def water():
    M = 8.; k = KK*2*np.pi/M; an = np.arctan2(KY, KX); spread = .35+.65*np.cos(an-.35)**2
    a = np.where((KK > 1.5) & (KK < 120), k**-2.35, 0)*np.sqrt(spread); h = field(a); h = h-.18*nd.gaussian_filter(np.abs(h), 2, mode='wrap')*0; h = np.sign(h)*np.abs(h)**1.0
    dx, dy = slope(h, M); s = np.sqrt((dx*dx+dy*dy).mean()/2); dx, dy = dx/s*.18, dy/s*.18                      # r.m.s. slope .18 per axis; stored as slope/1.6 + .5
    # foam: cells between bubbles, three sizes, bent by a slow field
    wx, wy = field(np.where((KK > 0) & (KK < 7), KK**-1.2, 0)), field(np.where((KK > 0) & (KK < 7), KK**-1.2, 0)); wx, wy = wx/wx.std()*13, wy/wy.std()*13; Y, X = np.mgrid[0:N, 0:N].astype(float); F = np.zeros((N, N))
    for n, w in ((70, 1.0), (260, .8), (1100, .55)):
        P = R.random((n, 2))*N; Q = np.concatenate([P+[i*N, j*N] for i in (-1, 0, 1) for j in (-1, 0, 1)])
        from scipy.spatial import cKDTree
        d, _ = cKDTree(Q).query(np.stack([(X+wx) % N, (Y+wy) % N], -1).reshape(-1, 2), k=2); e = (d[:, 1]-d[:, 0]).reshape(N, N); L = N/np.sqrt(n); F = np.maximum(F, w*np.exp(-(e/(L*.13))**1.3)*(1-.25*(d[:, 0].reshape(N, N)/L)))
    soft = field(np.where((KK > 0) & (KK < 24), KK**-1.0, 0)); soft /= soft.std(); fine = field(np.where((KK > 40) & (KK < 200), 1, 0)); fine /= fine.std(); F = rank(nd.gaussian_filter(F, .7, mode='wrap')+.24*soft+.05*fine)
    save('water.webp', dx/1.6+.5, dy/1.6+.5, F)
def sand():
    M = 4.; h = np.zeros((N, N)); px = N/M; Y, X = np.mgrid[0:N, 0:N].astype(float)
    n = field(np.where(KK > 1, KK**-1.7, 0)*np.exp(-(KK/60)**2)); h += n/n.std()*.010
    steps = []
    for w in range(9):                                       # nine walkers cross the tile
        x, y, a = R.random()*N, R.random()*N, R.random()*6.283; k = .66+.12*R.random(); q = .5+.5*R.random()
        for s in range(9):
            x += np.cos(a)*k*px; y += np.sin(a)*k*px; a += R.normal()*.09; o = (1 if s % 2 else -1)*.09*px; steps.append((x-np.sin(a)*o, y+np.cos(a)*o, a+R.normal()*.12+(s % 2-.5)*.25, q*(.7+.5*R.random())))
    for x, y, a, q in steps:
        dx = (X-x+N/2) % N-N/2; dy = (Y-y+N/2) % N-N/2; u = (dx*np.cos(a)+dy*np.sin(a))/px; v = (-dx*np.sin(a)+dy*np.cos(a))/px
        heel = np.exp(-(((u+.085)/.055)**2+(v/.040)**2)**1.4); ball = np.exp(-(((u-.065)/.075)**2+((v+.006)/.052)**2)**1.4); r = np.hypot(u/.175, v/.088); rim = np.exp(-((r-1.12)/.22)**2); h += q*(-.030*np.maximum(heel, ball)+.010*rim)
    h = nd.gaussian_filter(h, .8, mode='wrap'); g = field(np.where((KK > 70), 1, 0)); g /= g.std(); dx, dy = slope(h, M); c = nd.gaussian_filter(h, 1.2, mode='wrap')-nd.gaussian_filter(h, 16, mode='wrap')
    save('sand.webp', np.clip(dx/1.6+.5+g*.012, 0, 1), np.clip(dy/1.6+.5+np.roll(g, 37, 0)*.012, 0, 1), np.clip(.5+c*9+g*.045+.035*n/n.std(), 0, 1)); print('slope', dx.std().round(3), 'max', np.abs(dx).max().round(2))
water(); sand()
