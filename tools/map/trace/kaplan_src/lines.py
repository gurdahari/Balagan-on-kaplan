"""centre lines for the straightened views"""
import math, numpy as np
from lib import sm, M
CL = dict(
 bx='383.0,36 377.4,20 373.9,10 360.0,-28.6 344.0,-72.7',
 bs='377.4,20 373.9,10 360.0,-28.6 344.0,-72.7 328.9,-112.5 311.3,-152.5 301.5,-168 290.6,-183.2 279.0,-197.2 267.9,-210.4 255.6,-224.6 248,-233.4 238,-245',
 hs='440,64.5 470,62.8 500,60 530,56.5 560,52 590,45.5 610,39 640,25 670,11 700,-3 730,-17 760,-31 790,-45')
class SV:
    """v = SV(name, s0, o0, o1): v('px,py ...') -> metres; also v.so('offset,station ...') -> metres"""
    def __init__(s, name, s0=0, o0=-45, o1=45, W=1600, s1=None):
        s.h = name in ('hs',)      # hs: distance along the line to the right, offset (north) upwards; others: offset to the right (left of the direction of the line), distance downwards
        P = np.array(sm(M(CL[name]), .5)); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = int(d[-1]/.5)+1; t = np.linspace(0, d[-1], n); Q = np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]
        T = np.gradient(Q, axis=0); w = 12; K = np.hanning(2*w+1); K /= K.sum(); T = np.c_[[np.convolve(np.r_[[T[0, c]]*w, T[:, c], [T[-1, c]]*w], K, 'valid') for c in (0, 1)]].T; T /= np.hypot(*T.T)[:, None]
        s.t, s.Q, s.T, s.s0, s.o0, s.o1, s.k, s.W = t, Q, T, s0, o0, o1, W/((s1-s0) if s.h and s1 is not None else (o1-o0)), W
    def line_at(s, q): return float(np.interp(q, s.t, s.Q[:, 0])), float(np.interp(q, s.t, s.Q[:, 1]))
    def at(s, o, q):
        x, y = s.line_at(q); tx, ty = float(np.interp(q, s.t, s.T[:, 0])), float(np.interp(q, s.t, s.T[:, 1])); return (x-ty*o, y+tx*o)
    def p(s, x, y): return s.at(s.o0+x/s.k, s.s0+y/s.k) if not s.h else s.at(s.o1-y/s.k, s.s0+x/s.k)
    def __call__(s, t):
        if isinstance(t, str): t = [tuple(map(float, a.split(','))) for a in t.split()]
        return [s.p(x, y) for x, y in t]
    def so(s, t):
        if isinstance(t, str): t = [tuple(map(float, a.split(','))) for a in t.split()]
        return [s.at(o, q) for o, q in t]
    def inv(s, x, y):
        d = np.hypot(s.Q[:, 0]-x, s.Q[:, 1]-y); q = s.t[int(d.argmin())]
        for _ in range(4):
            cx, cy = s.line_at(q); tx, ty = float(np.interp(q, s.t, s.T[:, 0])), float(np.interp(q, s.t, s.T[:, 1])); q = min(max(q+(x-cx)*tx+(y-cy)*ty, 0), s.t[-1])
        o = -(x-cx)*ty+(y-cy)*tx; return ((o-s.o0)*s.k, (q-s.s0)*s.k) if not s.h else ((q-s.s0)*s.k, (s.o1-o)*s.k)
    def near(s, p): x, y = s.inv(*p); return -400 < x < s.W+400 and -400 < y < 2000
