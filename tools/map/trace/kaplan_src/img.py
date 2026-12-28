"""image sampling + edge snapping on the aerial tiles"""
import math, os, subprocess, functools
import numpy as np
from PIL import Image
LAT0, LON0 = 32.0728, 34.7862; KX = math.cos(math.radians(LAT0))*111319.49; KY = 110902.0
G = '/tmp/claude-0/s/565722510795/scratchpad/gis/'
def tilef(x, y, z=21):
    x = np.asarray(x, float); y = np.asarray(y, float)
    lo, la = x/KX+LON0, y/KY+LAT0; k = 2**z
    return (lo+180)/360*k, (1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*k
@functools.lru_cache(maxsize=600)
def tile(z, year, X, Y):
    p = f'{G}tiles/{year}/{z}/{X}_{Y}'
    if not (os.path.exists(p) and os.path.getsize(p)):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        subprocess.run(['curl', '-sS', '-m', '60', '--retry', '2', '-o', p, f'https://gisn.tel-aviv.gov.il/arcgis/rest/services/WM/IView2Ortho{year}WM/MapServer/tile/{z}/{Y}/{X}'])
    try: return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
    except Exception: return np.zeros((256, 256, 3), np.float32)
def prefetch(x0, y0, x1, y1, z=21, year='2026'):
    a, d = tilef(x0, y0, z); b, c = tilef(x1, y1, z); d_ = f'{G}tiles/{year}/{z}'; os.makedirs(d_, exist_ok=True)
    T = [(x, q) for x in range(int(a), int(b)+1) for q in range(int(c), int(d)+1)]
    need = [(x, q) for x, q in T if not (os.path.exists(f'{d_}/{x}_{q}') and os.path.getsize(f'{d_}/{x}_{q}'))]
    if need:
        cfg = '\n'.join(f'url="https://gisn.tel-aviv.gov.il/arcgis/rest/services/WM/IView2Ortho{year}WM/MapServer/tile/{z}/{q}/{x}"\noutput="{d_}/{x}_{q}"' for x, q in need)
        subprocess.run(['curl', '-sS', '--parallel', '--parallel-max', '6', '-m', '100', '--retry', '2', '-K', '-'], input=cfg, text=True)
    return len(T), len(need)
def sample(x, y, z=21, year='2026'):
    """bilinear RGB at map points"""
    tx, ty = tilef(x, y, z); px = tx*256-.5; py = ty*256-.5
    x0 = np.floor(px).astype(int); y0 = np.floor(py).astype(int); fx = (px-x0)[..., None]; fy = (py-y0)[..., None]
    def g(ix, iy):
        out = np.zeros(ix.shape+(3,), np.float32); X = ix >> 8; Y = iy >> 8
        for a, b in set(zip(X.ravel().tolist(), Y.ravel().tolist())):
            m = (X == a) & (Y == b); out[m] = tile(z, year, a, b)[iy[m] & 255, ix[m] & 255]
        return out
    return (g(x0, y0)*(1-fx)+g(x0+1, y0)*fx)*(1-fy)+(g(x0, y0+1)*(1-fx)+g(x0+1, y0+1)*fx)*fy
def resample(P, step):
    P = np.asarray(P, float); d = np.hypot(*np.diff(P, axis=0).T); s = np.r_[0, np.cumsum(d)]; n = max(2, int(round(s[-1]/step))+1); t = np.linspace(0, s[-1], n)
    return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]
def rdp(P, eps):
    P = np.asarray(P, float)
    if len(P) < 3: return P
    a, b = P[0], P[-1]; d = b-a; L = np.hypot(*d)
    D = np.hypot(*(P-a).T) if L < 1e-9 else np.abs(d[0]*(P[:, 1]-a[1])-d[1]*(P[:, 0]-a[0]))/L
    i = int(np.argmax(D))
    if D[i] <= eps: return np.array([a, b])
    return np.vstack([rdp(P[:i+1], eps)[:-1], rdp(P[i:], eps)])
def snap(P, w=.6, sign=0, step=.4, eps=.05, smooth=6.0, chan=None, year='2026', bias=.15, tang=.5, sm=5, corners=True, z=21, ends=True, info=False):
    """move an open polyline sideways (max w metres) onto the strongest edge. sign +1: brighter on the left of the direction of travel, -1: brighter on the right, 0: any
    corner points (turn > 25 deg) split the line into parts; each part is fitted alone and the parts are intersected again"""
    P = np.asarray(P, float)
    if len(P) < 2: return P
    seg = np.diff(P, axis=0); a = np.degrees(np.arctan2(seg[:, 1], seg[:, 0])); turn = np.abs((np.diff(a)+180) % 360-180)
    cut = [0]+[i+1 for i, t in enumerate(turn) if corners and t > 28]+[len(P)-1]; parts = []
    for i, j in zip(cut, cut[1:]): parts.append(_snap1(P[i:j+1], w, sign, step, eps, smooth, chan, year, bias, tang, sm, z))
    out = parts[0]
    for q in parts[1:]:
        # join: intersect the last segment of out with the first of q
        x = _isec(out[-2], out[-1], q[0], q[1])
        if x is not None and np.hypot(*(x-out[-1])) < 2*w+.3 and np.hypot(*(x-q[0])) < 2*w+.3: out = np.vstack([out[:-1], [x], q[1:]])
        else: out = np.vstack([out, q])
    return out
def _isec(a, b, c, d):
    r = b-a; s = d-c; den = r[0]*s[1]-r[1]*s[0]
    if abs(den) < 1e-6*np.hypot(*r)*np.hypot(*s)+1e-12: return None
    t = ((c[0]-a[0])*s[1]-(c[1]-a[1])*s[0])/den; return a+r*t
def _snap1(P, w, sign, step, eps, smooth, chan, year, bias, tang, sm, z):
    Q = resample(P, step); n = len(Q)
    T = np.gradient(Q, axis=0); 
    if n > 6:
        k = np.ones(5)/5; T = np.c_[np.convolve(np.pad(T[:, 0], 2, 'edge'), k, 'valid'), np.convolve(np.pad(T[:, 1], 2, 'edge'), k, 'valid')]
    T /= np.hypot(*T.T)[:, None]+1e-12; N = np.c_[-T[:, 1], T[:, 0]]
    ds = .05; off = np.arange(-w-.3, w+.3+ds/2, ds); m = len(off)
    acc = 0
    for t in (np.linspace(-tang, tang, 5) if tang > 0 else [0]):
        C = Q+T*t; X = C[:, None, 0]+N[:, None, 0]*off[None]; Y = C[:, None, 1]+N[:, None, 1]*off[None]; acc = acc+sample(X, Y, z, year)
    acc = acc/(5 if tang > 0 else 1)
    I = acc @ np.array([.3, .59, .11], np.float32) if chan is None else acc @ np.asarray(chan, np.float32)
    # derivative of gaussian sigma ~ 2.5 samples (0.12 m)
    k = np.arange(-6, 7); g = -k*np.exp(-k**2/(2*2.4**2)); g = g/np.abs(g).sum()*2
    Gd = np.apply_along_axis(lambda r: np.convolve(r, -g, 'same'), 1, I)      # + where brightness rises with offset (left)
    Gd = -Gd if False else Gd
    ii = np.where(np.abs(off) <= w+1e-9)[0]; E = Gd[:, ii]; o = off[ii]
    E = np.abs(E) if sign == 0 else E*sign; E = np.clip(E, 0, 60)/60.; E = E-bias*(np.abs(o)/w)[None]
    # DP
    K = 3; S = np.full(E.shape, -1e9); B = np.zeros(E.shape, int); S[0] = E[0]
    for i in range(1, n):
        best = np.full(E.shape[1], -1e9); arg = np.zeros(E.shape[1], int)
        for d in range(-K, K+1):
            s = np.full(E.shape[1], -1e9)
            if d >= 0: s[d:] = S[i-1][:len(o)-d] if d else S[i-1]
            else: s[:d] = S[i-1][-d:]
            s = s-smooth*(d*ds)**2/step*2
            u = s > best; best[u] = s[u]; arg[u] = (np.arange(len(o))-d)[u]
        S[i] = best+E[i]; B[i] = arg
    j = int(np.argmax(S[-1])); path = np.zeros(n, int); path[-1] = j
    for i in range(n-1, 0, -1): j = B[i][j]; path[i-1] = j
    d = o[path]
    if sm > 1 and n > sm:
        h = sm//2; d = np.convolve(np.pad(d, h, 'edge'), np.ones(sm)/sm, 'valid')
    R = Q+N*d[:, None]
    return rdp(R, eps)
