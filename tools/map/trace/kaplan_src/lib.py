"""helpers for the kaplan trace: everything is written in pixel positions of a view (box in map metres, 1600 px wide) or in metres"""
import math, json, os, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box, MultiLineString
from shapely.ops import unary_union, linemerge
from shapely.validation import make_valid
from shapely import affinity
ROAD, ISL, AREA, XW, LINE, LANE, ARROW, BAY, WALL, OBJ, LOW, LOWLANE, PAINT, DIA, XWR, ROOF = [], [], [], [], [], [], [], [], [], [], [], [], [], [], [], []
LOWROAD, LOWAREA, LOWLINE, LOWARROW, MOUTH, STEP, LOWPAINT = [], [], [], [], [], [], []
class V:
    """view: v = V(x0,y0,x1,y1); v('px,py px,py ...') -> [(x,y)...] in metres"""
    def __init__(s, x0, y0, x1, y1, W=1600): s.b = (x0, y0, x1, y1); s.k = W/(x1-x0)
    def __call__(s, t):
        if isinstance(t, str): t = [tuple(map(float, a.split(','))) for a in t.split()]
        return [(s.b[0]+x/s.k, s.b[3]-y/s.k) for x, y in t]
    def p(s, x, y): return (s.b[0]+x/s.k, s.b[3]-y/s.k)
def M(t):
    """points written in metres 'x,y x,y'"""
    return [tuple(map(float, a.split(','))) for a in t.split()] if isinstance(t, str) else list(t)
def sm(P, step=1.5, closed=False):
    """smooth curve through points (centripetal Catmull-Rom), sampled about every step metres"""
    P = [np.array(p, float) for p in P]
    if len(P) < 3: return [tuple(p) for p in P]
    Q = [P[-1]]+P+[P[0], P[1]] if closed else [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]
    out = []; n = len(P) if closed else len(P)-1
    for i in range(n):
        p0, p1, p2, p3 = Q[i], Q[i+1], Q[i+2], Q[i+3]
        t0 = 0; t1 = t0+max(1e-6, np.hypot(*(p1-p0)))**.5; t2 = t1+max(1e-6, np.hypot(*(p2-p1)))**.5; t3 = t2+max(1e-6, np.hypot(*(p3-p2)))**.5
        m = max(1, int(math.ceil(np.hypot(*(p2-p1))/step)))
        for k in range(m):
            t = t1+(t2-t1)*k/m
            A1 = (t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1; A2 = (t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2; A3 = (t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3
            B1 = (t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2; B2 = (t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3
            out.append(tuple((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2))
    if not closed: out.append(tuple(P[-1]))
    return out
def off(P, d):
    """parallel line, d metres to the left of the direction of travel"""
    P = np.asarray(P, float); n = len(P); out = []
    for i in range(n):
        a = P[max(0, i-1)]; b = P[min(n-1, i+1)]
        if 0 < i < n-1:
            u = (P[i]-P[i-1])/max(1e-9, np.hypot(*(P[i]-P[i-1]))); v = (P[i+1]-P[i])/max(1e-9, np.hypot(*(P[i+1]-P[i]))); t = u+v; t /= max(1e-9, np.hypot(*t)); c = max(.5, float(t@u)); out.append(tuple(P[i]+np.array([-t[1], t[0]])*d/c))
        else: t = (b-a)/max(1e-9, np.hypot(*(b-a))); out.append(tuple(P[i]+np.array([-t[1], t[0]])*d))
    return out
def mid(A, B, f=.5, step=4):
    """line between two lines (same direction), f = 0 on A, 1 on B"""
    a, b = LineString(A), LineString(B); n = max(2, int(max(a.length, b.length)/step)+1)
    return [tuple(np.array(a.interpolate(k/(n-1), normalized=True).coords[0])*(1-f)+np.array(b.interpolate(k/(n-1), normalized=True).coords[0])*f) for k in range(n)]
def road(P): ROAD.append(Polygon(P).buffer(0) if not Polygon(P).is_valid else Polygon(P)); return P
def isl(P, k=None, **kw):
    """raised island cut out of the asphalt; k = surface"""
    ISL.append(Polygon(P).buffer(0)); 
    if k: AREA.append(dict(k=k, g=Polygon(P).buffer(0), isl=True, **kw))
    return P
def area(k, P, over=False, **kw): AREA.append(dict(k=k, g=Polygon(P).buffer(0) if not isinstance(P, (Polygon, MultiPolygon)) else P, over=over, **kw)); return P
def xw(x, y, d, L, w): XW.append([x, y, d, L, w])
def xw2(a, b, w, sh=0):
    """zebra from kerb point a to kerb point b, w wide"""
    a, b = np.array(a, float), np.array(b, float); c = (a+b)/2; d = b-a; XW.append([c[0], c[1], math.degrees(math.atan2(d[1], d[0])), float(np.hypot(*d)), w])
def mono(P, gap=1.5, force=False):
    """remove the zigzag where two views overlap: sort along the overall direction, thin out points that are too close"""
    P = [tuple(map(float, p[:2])) for p in P]
    if len(P) < 3: return P
    a, b = np.array(P[0]), np.array(P[-1]); L = float(np.hypot(*(b-a)))
    if L < 1: return P
    u = (b-a)/L; s = [float((np.array(p)-a)@u) for p in P]; t = [float((np.array(p)-a)@np.array([-u[1], u[0]])) for p in P]
    if all(s[i+1]-s[i] > .05 for i in range(len(s)-1)): return P
    if not force and max(map(abs, t)) > .3*L: return P
    o = sorted(range(len(P)), key=lambda i: s[i]); out = [P[o[0]]]; last = s[o[0]]
    for i in o[1:]:
        if s[i]-last >= gap or i == len(P)-1:
            if i == len(P)-1 and s[i]-last < gap and len(out) > 1: out.pop()
            out.append(P[i]); last = s[i]
    return out
def line(k, P, **kw): P = mono(P); LINE.append(dict(k=k, p=list(P), **kw)); return P
def lane(P, bus=False, turn=None, **kw): P = mono(P); LANE.append(dict(p=list(P), bus=bus, **({'turn': turn} if turn else {}), **kw)); return P
def arrow(p, d, k): ARROW.append([p[0], p[1], d, k])
def bay(k, P): BAY.append(dict(k=k, r=list(P))); return P
def wall(k, P, h, **kw): WALL.append(dict(k=k, p=list(P), h=h, **kw)); return P
def obj(k, pts, d=0):
    for p in pts: OBJ.append([p[0], p[1], p[2] if len(p) > 2 else d, k])
def low(k, P, z0, z1, d): LOW.append(dict(k=k, r=list(P), z0=z0, z1=z1, dir=d)); return P
def lowlane(P, **kw): P = mono(P); LOWLANE.append(dict(p=list(P), **kw)); return P
def paint(k, P): PAINT.append(dict(k=k, r=list(P))); return P
def dia(P, d=0):
    """painted yellow bus lane diamonds"""
    for x, y in P: DIA.append([x, y, d])
def rev(P): return list(P)[::-1]
def arrows(P, d, k):
    for p in P: arrow(p, d, k)
def xwr(P, bar):
    """skewed zebra: P = kerb A left, kerb A right, kerb B right, kerb B left; bar = direction of the bars. Adds the nearest rectangle to xw and the true shape to xwr"""
    P = [np.array(p, float) for p in P]; a = (P[0]+P[1])/2; b = (P[2]+P[3])/2; d = b-a; L = float(np.hypot(*d)); u = d/L; c = (a+b)/2; cr = lambda p, q: float(p[0]*q[1]-p[1]*q[0]); w = abs(cr(u, P[1]-P[0])+cr(u, P[2]-P[3]))/2
    XWR.append(dict(i=len(XW), r=[tuple(p) for p in P], bar=bar)); XW.append([c[0], c[1], math.degrees(math.atan2(d[1], d[0])), L, w])
def strip(P, w): P = mono(P); return list(P)+rev(off(P, w))
def roof(k, P, h):
    """something overhead: canopy, bridge, station roof; h = height of its underside above the street"""
    ROOF.append(dict(k=k, r=list(P), h=h)); return P
def lowroad(P): LOWROAD.append(list(P)); return P
def lowarea(k, P): LOWAREA.append(dict(k=k, r=list(P))); return P
def lowline(k, P, **kw): LOWLINE.append(dict(k=k, p=list(P), **kw)); return P
def lowarrow(P, d, k):
    for p in P: LOWARROW.append([p[0], p[1], d, k])
def mouth(P, z, h, d, k):
    """opening in a retaining wall where a lane of the sunken road runs into a tunnel: wall line, depth of the floor, clear height, direction of driving, way out of / into the road"""
    MOUTH.append(dict(p=list(P), z=z, h=h, dir=d, k=k))
def steps(P, w, n, h):
    """outdoor steps: top edge, width (positive = to the left of the line), number of risers, total height"""
    STEP.append(dict(p=list(P), w=w, n=n, h=h))
