"""The Ayalon motorway as it is (2026 aerial photo): two carriageways with a separate fast lane each, railway and stream between them, four ramps up to HaShalom, slopes and walls.
Everything is written as OFFSETS (metres, east positive) from one axis, the border between railway and stream; s = metres along it from the south. Used by build_ground.py (outline of the cutting,
decks), build_city.py (ground, walls, lanes, marks) and tools/landmarks/ayalon.py (barriers, gantries, rails, bridges). Heights here are game heights (0 = 20 m above the sea)."""
import math, numpy as np, shapely
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union
import terrain
# ------------------------------------------------------------------ the axis
_P = np.array([(552,-660),(565,-600),(595,-500),(622,-400),(642,-300),(652,-200),(660,-100),(666,0),(676,100),(684,200),(692,250),(708,300),(728,350),(752,400),(782,450),(818,500),(852,550),(886,600),(922,650),(962,700),(1000,750),(1034,800),(1062,850),(1084,900),(1098,950),(1110,1000),(1120,1050),(1128,1100)], float)
def _curve(P, g=18):
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); s = np.arange(0, d[-1], 1.); return gaussian_filter1d(np.stack([PchipInterpolator(d, P[:, k])(s) for k in (0, 1)], 1), g, axis=0, mode='nearest')
def _len(Q): return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
_Q = _curve(_P); _S = _len(_Q)
_a = _curve(np.array([(170,-1075),(223,-1022),(330,-925),(403,-855),(480,-757),(526,-694)]+[tuple(_Q[0])], float), 8); _b = _curve(np.array([tuple(_Q[-1]),(1131,1160),(1133,1224),(1138,1262),(1150,1320),(1168,1382),(1186,1440)], float), 8)
Q = np.concatenate([_a[:-1], _Q, _b[1:]]); S = _len(Q); S = S-S[len(_a)-1]; S0, S1 = float(S[0]), float(S[-1]); _i = np.arange(len(S))
_t = gaussian_filter1d(np.gradient(Q, axis=0), 3, axis=0, mode='nearest'); _t /= np.hypot(*_t.T)[:, None]; N = np.stack([_t[:, 1], -_t[:, 0]], 1); _tree = cKDTree(Q)
def at(s, o):
    """map point(s) at station s, offset o"""
    i = np.interp(s, S, _i); a = np.stack([np.interp(i, _i, Q[:, k]) for k in (0, 1)], -1); n = np.stack([np.interp(i, _i, N[:, k]) for k in (0, 1)], -1); return a+n*np.asarray(o, float)[..., None]
def so(x, y):
    """station and offset of map points"""
    p = np.stack([np.asarray(x, float), np.asarray(y, float)], -1); _, k = _tree.query(p); d = p-Q[k]; T = np.stack([-N[k][..., 1], N[k][..., 0]], -1); return S[k]+(d*T).sum(-1), (d*N[k]).sum(-1)
# ------------------------------------------------------------------ edges (station, offset) read from the straightened photo
E_ = dict(
    sbw=[(32,-51.3),(55,-47.6),(76,-45.2),(97,-43.6),(138,-42.3),(180,-41.5),(222,-41.5),(242,-41.7),(263,-42.5),(284,-44.4),(305,-46),(331,-47.2),(347,-47.6),(367,-48.4),(388,-49.2),(409,-50.5),(430,-52.7)],        # west edge of the southbound asphalt
    smw=[(331,-38.2),(388,-38.6),(432,-39.6),(497,-41),(538,-41.7),(580,-42.5),(622,-43.3),(663,-44.5),(709,-48.4),(747,-48.7),(788,-48.7),(832,-46.3),(855,-44.4),(876,-42.8),(899,-41.2)],                          # west edge of the main carriageway beside the ramps
    sbn=[(899,-54),(917,-49.6),(938,-45.8),(959,-43.9),(980,-42.7),(997,-41.5),(1026,-41.5),(1063,-40.4),(1105,-39.6),(1147,-39),(1188,-38.7),(1232,-37.3),(1255,-35.7),(1276,-34),(1297,-32.1),(1317,-30.3),(1338,-28.7),(1359,-27.6),(1380,-26.5),(1401,-26),(1422,-25.7),(1442,-26),(1463,-26.5),(1484,-27.6),(1505,-28.7),(1547,-31.3),(1580,-35.5),(1617,-41.6),(1700,-46)],   # ... north of the off-ramp
    sbb=[(32,-31),(55,-26),(76,-23),(97,-21.5),(138,-20),(180,-20.3),(222,-20.7),(263,-21),(305,-21.9),(347,-22.5),(388,-22.8),(430,-23.4),(455,-24.3),(497,-24.7),(538,-25.6),(580,-27.2),(622,-28.4),(663,-30),(709,-33),(747,-34),(788,-33.3),(830,-30.6),(855,-29.6),(876,-28.1),(897,-26.3),(917,-24.7),(938,-23.3),(980,-22.4),(1030,-22.4),(1063,-22),(1105,-21.5),(1147,-21.2),(1176,-21),(1200,-20),(1230,-18.5),(1255,-16.6),(1276,-15),(1317,-12),(1359,-9.2),(1380,-7.7),(1422,-5),(1442,-5),(1463,-5.5),(1505,-7.3),(1547,-10.3),(1588,-13.5),(1613,-15.6),(1700,-19)],   # barrier (south of 1176) or yellow line beside the fast lane
    sbr=[(32,-26.3),(55,-22.3),(76,-19.3),(97,-17.2),(114,-16.4),(138,-15.6),(180,-15.6),(222,-15.9),(263,-16.3),(305,-17),(347,-18.3),(430,-18.8),(455,-19.3),(497,-20.3),(538,-21.7),(580,-23),(622,-24.1),(663,-25.4),(709,-27.8),(747,-30),(780,-30),(809,-29),(832,-26.4),(855,-24),(876,-22.4),(897,-20.7),(917,-18.7),(938,-17.6),(980,-17.2),(1063,-16.7),(1105,-16.4),(1147,-16.3),(1188,-15.7),(1230,-14),(1255,-12.7),(1276,-10.7),(1297,-8.7),(1317,-6.3),(1338,-4.4),(1359,-2.7),(1380,-1.7),(1401,-.8),(1422,-.1),(1442,0),(1463,-.4),(1505,-1.7),(1547,-4.7),(1588,-8.7),(1613,-10.7),(1700,-14)],   # railway side of the southbound asphalt
    rle=[(32,-7.3),(55,-3.3),(76,-.9),(97,.7),(138,2.4),(180,3),(222,2.8),(263,1.6),(305,-.1),(347,-.4),(430,1.2),(497,3.5),(538,4),(580,3.7),(643,3.5),(709,.7),(747,-1.3),(788,-3.3),(830,-4.1),(855,-3.3),(897,-1.3),(938,-.1),(980,.3),(1021,.8),(1063,.9),(1105,1.5),(1147,1.3),(1188,2),(1230,3.2),(1255,6),(1276,8),(1297,9.7),(1317,12),(1338,14),(1359,15.3),(1380,16.4),(1401,17.3),(1422,18),(1442,18),(1463,17.7),(1505,16.9),(1547,15),(1588,11.6),(1609,9.6),(1700,6)],   # wall between railway and stream
    cbe=[(32,4.7),(55,8.7),(97,12.7),(138,14.4),(180,14.9),(222,14.8),(263,14.3),(305,13.3),(347,16.6),(400,17.4),(430,17.6)],   # south of 430 a path runs between the stream and the northbound side
    nbc=[(32,11.3),(55,15.3),(76,17.3),(97,18.7),(138,20),(180,20.3),(222,20),(263,19),(305,18.5),(347,18.3),(388,18.5),(430,19),(497,18),(538,16.7),(580,16),(622,15),(643,14.8),(701,12.9),(747,11.3),(788,11.3),(830,13.4),(855,16),(876,17.3),(897,19),(917,20.1),(938,20.7),(980,20.9),(1063,21),(1105,21.3),(1147,21.7),(1188,22.3),(1230,23.8),(1255,27),(1276,28.9),(1297,30.7),(1317,32.4),(1338,33.7),(1359,35),(1380,36),(1401,36.7),(1442,36.7),(1463,36.5),(1505,35.3),(1547,32.9),(1588,30),(1605,28.7),(1700,25)],   # stream side of the northbound asphalt
    nbb=[(32,16),(55,20.7),(76,22.9),(97,24.4),(138,25.6),(180,26),(222,25.9),(251,25.5),(305,24.9),(347,24.4),(388,24.5),(430,24.8),(497,22.9),(538,22),(580,21.2),(622,20.7),(639,20.4),(701,18),(747,16.7),(788,16.4),(830,18.2),(855,20.9),(876,22.9),(897,24.7),(917,25.6),(938,26.3),(980,26.8),(1030,27.1),(1063,27.3),(1105,27.9),(1147,28),(1188,28.1),(1230,29.6),(1255,32.4),(1297,36.4),(1338,39.6),(1380,41.7),(1422,43.2),(1463,43.3),(1505,42.3),(1547,39.6),(1588,36),(1605,34.4),(1700,30.5)],   # barrier (south of 240) or yellow lines beside the fast lane
    nbe=[(32,38.7),(55,41.7),(76,44),(97,45.7),(122,47.6),(138,48.7),(180,49.6),(222,49.6),(263,49.3),(305,48.7),(326,48.7),(347,49),(388,50.7),(409,52),(430,54),(455,54.7)],        # east edge of the northbound asphalt, south of the off-ramp
    nme=[(455,40.9),(497,40.9),(538,40.7),(580,41.8),(622,44.4),(640,44.9),(693,42.7),(747,40.9),(788,38.7),(830,37.2),(855,37.7),(876,39.1),(886,39.9)],                             # east edge of the main carriageway beside the ramps
    nbn=[(830,50.7),(855,49.7),(876,49),(897,48.7),(938,48.4),(980,49),(1001,49.3),(1030,50),(1063,50.3),(1147,50.4),(1176,50.4),(1205,51.6),(1230,52.4),(1255,54),(1276,55.3),(1297,57.3),(1317,59),(1338,61.3),(1359,63.3),(1380,64.4),(1422,64.9),(1463,65.7),(1505,66.3),(1547,66.3),(1588,65.3),(1700,63)],   # ... north of the on-ramp
    tw=[(32,-57.5),(55,-55),(97,-53.5),(138,-53),(180,-50.5),(222,-52.5),(263,-53),(305,-54.3),(326,-53),(347,-56.7),(388,-58.7),(430,-60.2),(497,-62.5),(538,-64.2),(580,-66),(622,-67.3)],      # upper edge of the western slope
    te=[(32,55.5),(76,57.3),(97,58),(122,54.9),(138,53.4),(180,52.8),(222,51.8),(263,50.9),(305,50.2),(330,50.6),(347,51.4),(388,53.4),(409,54.6),(430,57),(455,61),(497,66),(538,71),(580,76)],   # ... of the eastern slope
    ue=[(700,71),(724,69),(747,65),(772,63),(800,62),(830,62.5),(876,63),(905,60),(925,57),(942,50.2)],                                                                                    # ... beside the on-ramp
    ve=[(1300,58.6),(1338,63.5),(1359,68.5),(1422,69.3),(1505,69.5),(1700,67)])                                                                                                            # ... in the north
F = {k: PchipInterpolator(*np.array(v, float).T, extrapolate=False) for k, v in E_.items()}; R_ = {k: (v[0][0], v[-1][0]) for k, v in E_.items()}
def e(k, s): a, b = R_[k]; return F[k](np.clip(s, a, b))
# ramps: both edges, first point = where the traced street of the HaShalom junction ends (map metres), then (station, offset); z 0 at the top
CUT = dict(R3=((598.3, -32.), (608.9, -32.)), R1=((721.82, -55.), (736.26, -55.)), R2=((730.73, 28.), (739.3, 28.)), R4=((606.4, 122.4), (620.4, 107.9)))      # west and east corner
RW = dict(R3=[(601,-62),(563,-60),(522,-58),(476,-56),(432,-54),(400,-50.4),(331,-47.2)], R1=[(601,56.6),(576,53.3),(547,50.7),(509,47.3),(488,45.7),(455,43.3)],
          R2=[(705,61.3),(726,58),(747,52.7),(767,47.3),(792,43.3),(813,41.7),(830,40.9),(858,39.7),(886,39.9)], R4=[(784,-72.2),(801,-71.7),(818,-69.4),(837,-66.1),(857,-63.3),(879,-58.9),(899,-54)])
RE = dict(R3=[(622,-53.5),(580,-51.3),(538,-48.7),(497,-46),(455,-43.3),(432,-42.3),(331,-38.2)], R1=[(601,69.8),(588,68.2),(567,65.5),(542,62.6),(513,59.4),(484,56.6),(455,54.7)],
          R2=[(705,69),(717,66.7),(734,63.3),(755,58.7),(776,55.3),(797,53.3),(817,51.6),(830,50.7)], R4=[(779,-54.4),(801,-53.3),(818,-51.7),(834,-50.6),(848,-47.8),(870,-45),(899,-41.2)])
FOOT = dict(R3=440., R1=452., R2=880., R4=897.)               # station where the ramp has reached the level of the motorway
_H = PchipInterpolator([-500, 0, 240, 360, 520, 665, 860, 1010, 1200, 1400, 2400], [-10.9, -11.4, -12., -12.4, -12.75, -13., -13.5, -14., -14.1, -14.2, -14.])
def h(s): return _H(np.clip(s, S0, S1))
def T(p): return terrain.T(p[0], p[1])
WATER, BANK = -2.35, -1.95                                    # stream below the motorway
def ease(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)*.45+t*.55
class Ramp:
    def __init__(r, n):
        r.n = n; W, E_ = CUT[n]; r.W = r.line(W, RW[n]); r.E = r.line(E_, RE[n]); r.len = (r.W.length+r.E.length)/2; m = [((a[0]+b[0])/2, (a[1]+b[1])/2) for a, b in ((r.W.interpolate(t, True).coords[0], r.E.interpolate(t, True).coords[0]) for t in np.linspace(0, 1, 41))]; r.mid = LineString(m)
        sf = np.array([so(*p)[0] for p in m]); r.foot = float(np.interp(FOOT[n], sf if sf[-1] > sf[0] else sf[::-1], np.linspace(0, 1, 41) if sf[-1] > sf[0] else np.linspace(1, 0, 41))); r.poly = Polygon(list(r.W.coords)+list(r.E.coords)[::-1]).buffer(0)
    def line(r, top, L): s, o = zip(*L); s = np.array(s, float); q = np.unique(np.concatenate([np.arange(min(s), max(s), 4.), s])); q = q if s[-1] > s[0] else q[::-1]; k = np.argsort(s); f = PchipInterpolator(s[k], np.array(o)[k]); return LineString([top]+[tuple(p) for p in at(q, f(q))])
    def z(r, u, p):
        """height at the share u of the length (0 top), at the map point p"""
        a = T(p); b = float(h(so(*p)[0])); return a+(b-a)*float(ease(u/r.foot))
RAMPS = {}
def ramps():
    if not RAMPS: RAMPS.update({n: Ramp(n) for n in CUT})
    return RAMPS
# ------------------------------------------------------------------ ground of the cutting
STEP = 6.
class Build:
    """quads: list of (corner points, heights, layer); walls: (x0,y0,x1,y1, bottom0,top0,bottom1,top1, kind) with game heights; kind as in build_city.py, 9 = no parapet"""
    def __init__(b, reg, houses):
        b.Q, b.W = [], []; b.reg = reg; b.main(); b.ramps(); b.slopes(); b.outer(); b.cut(houses)
    def grid(b, s0, s1): n = max(1, int(round((s1-s0)/STEP))); return np.linspace(s0, s1, n+1)
    def strip(b, s0, s1, fa, fb, za, zb, layer, off=(0., 0.)):
        """between two offset lines; za, zb = heights above the motorway level or functions(s, point)"""
        q = b.grid(s0, s1); f = lambda k, s: e(k, s) if isinstance(k, str) else (k(s) if callable(k) else np.full(len(s), float(k))); A, B = at(q, f(fa, q)+off[0]), at(q, f(fb, q)+off[1]); H = h(q); z = lambda v, s, p, H: v(s, p) if callable(v) else H+v; ZA = [z(za, s, p, H_) for s, p, H_ in zip(q, A, H)]; ZB = [z(zb, s, p, H_) for s, p, H_ in zip(q, B, H)]
        for i in range(len(q)-1): b.Q.append(((tuple(A[i]), tuple(B[i]), tuple(B[i+1]), tuple(A[i+1])), (ZA[i], ZB[i], ZB[i+1], ZA[i+1]), layer))
    def wall(b, s0, s1, fo, zb, zt, kind=0, off=0., cap=True):
        q = b.grid(s0, s1); P = at(q, (e(fo, q) if isinstance(fo, str) else fo(q))+off); H = h(q); z = lambda v, s, p, H: v(s, p) if callable(v) else H+v; A = [z(zb, s, p, H_) for s, p, H_ in zip(q, P, H)]; B = [z(zt, s, p, H_) for s, p, H_ in zip(q, P, H)]
        for i in range(len(q)-1): b.W.append((*P[i], *P[i+1], A[i], B[i], A[i+1], B[i+1], kind if cap else 9))
    def main(b):
        up = lambda s, p: T(p)+.1
        for s0, s1, w in ((S0, 331, 'sbw'), (331, 899, 'smw'), (899, S1, 'sbn')): b.strip(s0, s1, w, 'sbr', 0, 0, 'hwy')
        b.strip(S0, S1, 'sbr', 'rle', .12, .12, 'ballast')
        b.strip(S0, 430, 'rle', 'cbe', BANK, BANK, 'soil'); b.strip(S0, 430, 'cbe', 'nbc', -.5, -.1, 'slab'); b.strip(430, S1, 'rle', 'nbc', BANK, BANK, 'soil')      # bed and banks; the water itself lies on top (landmark)
        for s0, s1, w in ((S0, 455, 'nbe'), (455, 830, 'nme'), (830, 886, 'nme'), (886, S1, 'nbn')): b.strip(s0, s1, 'nbc', w, 0, 0, 'hwy')
        b.wall(S0, S1, 'rle', BANK-.4, .55, 3); b.wall(430, S1, 'nbc', BANK-.4, .0, 3); b.wall(S0, 430, 'cbe', BANK-.4, -.5, 3)
    def ramps(b):
        for n, r in ramps().items():
            k = max(2, int(r.len/5)); U = np.linspace(0, 1, k+1); W = [r.W.interpolate(u, True).coords[0] for u in U]; E2 = [r.E.interpolate(u, True).coords[0] for u in U]; ZW = [r.z(u, p) for u, p in zip(U, W)]; ZE = [r.z(u, p) for u, p in zip(U, E2)]; r.U, r.pw, r.pe, r.zw, r.ze = U, W, E2, ZW, ZE
            for i in range(k):
                q = ((W[i], E2[i], E2[i+1], W[i+1]), (ZW[i], ZE[i], ZE[i+1], ZW[i+1])); b.Q.append((*(q if Polygon(q[0]).exterior.is_ccw else (q[0][::-1], q[1][::-1])), 'hwy'))
    def edge(b, r, side, s):
        """offset and height of a ramp's edge at stations s"""
        P, Z = (r.pw, r.zw) if side == 'w' else (r.pe, r.ze); q = np.array([so(*p) for p in P]); k = np.argsort(q[:, 0]); return np.interp(s, q[k, 0], q[k, 1]), np.interp(s, q[k, 0], np.array(Z)[k])
    def slopes(b):
        up = lambda s, p: T(p)+.1; R = ramps(); E3 = lambda n, w: (lambda s: b.edge(R[n], w, s)[0]); Z3 = lambda n, w: (lambda s, p: float(b.edge(R[n], w, s)[1]))
        b.strip(S0, 331, 'tw', 'sbw', up, 0, 'green'); b.strip(331, 640, 'tw', E3('R3', 'w'), up, Z3('R3', 'w'), 'green')                                     # west: slope with bushes, then beside the ramp
        b.strip(S0, 455, 'nbe', 'te', 0, up, 'green'); b.strip(455, 612, E3('R1', 'e'), lambda s: np.minimum(e('te', s), 74), Z3('R1', 'e'), up, 'green')              # east
        b.strip(692, 830, E3('R2', 'e'), 'ue', Z3('R2', 'e'), up, 'green'); b.strip(830, 942, 'nbn', 'ue', 0, up, 'green'); b.strip(1300, S1, 'nbn', 've', 0, up, 'green')
        # between ramp and carriageway: a flat strip and the ramp's wall in the west, slopes in the east
        b.strip(432, 640, E3('R3', 'e'), 'smw', 0, 0, 'soil'); b.strip(331, 432, E3('R3', 'e'), 'smw', 0, 0, 'hwy'); b.side('R3', 'e', 331, 640); b.strip(772, 899, E3('R4', 'e'), 'smw', 0, 0, 'slab'); b.side('R4', 'e', 772, 899)
        b.strip(455, 612, 'nme', lambda s: e('nme', s)+np.minimum(1.6, (b.edge(R['R1'], 'w', s)[0]-e('nme', s))*.4), 0, .1, 'slab'); b.strip(455, 612, lambda s: e('nme', s)+np.minimum(1.6, (b.edge(R['R1'], 'w', s)[0]-e('nme', s))*.4), E3('R1', 'w'), .1, Z3('R1', 'w'), 'green')
        b.strip(692, 886, 'nme', lambda s: e('nme', s)+np.minimum(1.6, np.maximum(0, b.edge(R['R2'], 'w', s)[0]-e('nme', s))*.4), 0, .1, 'slab'); b.strip(692, 886, lambda s: e('nme', s)+np.minimum(1.6, np.maximum(0, b.edge(R['R2'], 'w', s)[0]-e('nme', s))*.4), E3('R2', 'w'), .1, Z3('R2', 'w'), 'green')
    def side(b, n, w, s0, s1):
        r = ramps()[n]; P, Z = (r.pw, r.zw) if w == 'w' else (r.pe, r.ze)
        for p, q, z0, z1 in zip(P[:-1], P[1:], Z[:-1], Z[1:]):
            a, c = float(h(so(*p)[0])), float(h(so(*q)[0]))
            if max(z0-a, z1-c) > .05: b.W.append((*p, *q, a, z0, c, z1, 0))
    def outer(b):
        up = lambda s, p: T(p)+.1
        b.strip(640, 786, lambda s: e('smw', s)-.9, 'smw', .12, .12, 'slab'); b.wall(640, 786, lambda s: e('smw', s)-.9, 0, up)                              # west side at and north of the bridge
        b.strip(938, S1, lambda s: e('sbn', s)-.9, 'sbn', .12, .12, 'slab'); b.wall(938, S1, lambda s: e('sbn', s)-.9, 0, up)
        b.strip(612, 692, 'nme', lambda s: e('nme', s)+.9, .12, .12, 'slab'); b.wall(612, 692, lambda s: e('nme', s)+.9, 0, up)
        b.strip(942, 1300, 'nbn', lambda s: e('nbn', s)+.9, .12, .12, 'slab'); b.wall(942, 1300, lambda s: e('nbn', s)+.9, 0, up)
        r = ramps()['R4']; b.R4w = [(p, z) for p, z in zip(r.pw, r.zw)]                                                                                         # the plaza's wall above the off-ramp
        for (p, z0), (q, z1) in zip(b.R4w[:-1], b.R4w[1:]):
            if max(T(p)-z0, T(q)-z1) > .3: b.W.append((*p, *q, z0, T(p)+.1, z1, T(q)+.1, 0))
        b.wall(899, 938, 'sbn', 0, up)
    def cut(b, houses):
        """nothing of it where the traced junction has its own ground at street level; the ground under the bridge stays"""
        B = b.reg; out = []; shapely.prepare(B)
        for P, Z, L in b.Q:
            g = Polygon(P)
            if not g.is_valid or g.area < .01:
                g = g.buffer(0)
                if g.is_empty: continue
            street = min(T(p)-z for p, z in zip(P, Z)) < 3.2 and B.intersects(g)      # near street level: ramps and slopes end at the edge of the junction
            if not street: out.append((P, Z, L, None)); continue
            q = g.difference(B)
            for t in ([q] if q.geom_type == 'Polygon' else getattr(q, 'geoms', [])):
                if t.geom_type == 'Polygon' and t.area > .02: out.append((P, Z, L, t if t.area < g.area-.01 else None))
        b.Q = out; b.T = unary_union([(t if t is not None else Polygon(P).buffer(0)).buffer(.02, join_style='mitre') for P, Z, L, t in out]).buffer(-.02, join_style='mitre'); b.T = max(b.T.geoms, key=lambda g: g.area) if b.T.geom_type != 'Polygon' else b.T; b.T = Polygon(b.T.exterior, [r for r in b.T.interiors if Polygon(r).area > 6])
MOSES = [(688.8,364.2),(780.5,332.6),(806.,322.4),(799.,308.7),(771.9,316.2),(734.6,327.6),(685.9,341.8)]
def bed(reg, houses=()): return Build(reg, houses)
def decks(T_, reg):
    """what lies over the cutting at street level"""
    q = at(np.array([1601., 1625, 1745, 1745]), np.array([75., -50, -60, 80])); return [('hashalom', reg.intersection(T_)), ('moses', Polygon(MOSES).buffer(0).intersection(T_.buffer(.6))), ('arlozorov', Polygon(q).intersection(T_.buffer(.6)))]
# ------------------------------------------------------------------ lanes
LW = 3.55
def mline(s0, s1, k, off=0., step=6.): q = np.linspace(s0, s1, max(2, int(abs(s1-s0)/step)+1)); return [(*p, float(h(s))) for s, p in zip(q, at(q, (e(k, q) if isinstance(k, str) else k(q))+off))]
TOPN = dict(R3='8b8a4a4a-bc6e-4610-b96a-effc47c3de3f', R1='9335713a-07d7-4948-92fc-ce9e664ea304', R2='c54cd04a-78d0-4876-b0d9-bf2649439af5', R4='19045b04-440c-40d6-97f3-c29bbc143727'); TOPP = dict(R3=(605., -10.), R1=(729., -50.), R2=(740., 9.), R4=(612., 77.))
def links():
    """[start, end, points (x, y, game height), lane offsets (right of travel positive), name, speed, width, middle]"""
    N0, SB = 'איילון צפון', 'איילון דרום'; m = lambda n, a=1.95, w=LW: [a+w*i for i in range(n)]; L = []
    def add(a, b, P, o, name, v, w=None): L.append(dict(a=a, b=b, p=P, o=[round(x, 2) for x in o], n=name, v=v, w=round(w or max(o)-min(o)+LW, 2), mid=round((max(o)+min(o))/2, 2)))
    add(('ay','n0'), ('ay','n1'), mline(20, 240, 'nbb'), m(6), N0, 25); add(('ay','h0'), ('ay','n1'), mline(20, 240, 'nbb', -2.5), [0.], N0, 25, 3.6); add(('ay','n1'), ('ay','n2'), mline(240, 420, 'nbb'), [-2.55]+m(6), N0, 25)
    add(('ay','n2'), ('ay','n3'), mline(420, 820, 'nbb'), [-2.55]+m(4), N0, 25); cd = lambda s: np.interp(s, [420, 497, 560, 622, 693, 747, 820], [41.7, 39.3, 39.4, 42.2, 40.4, 38.6, 33.2]); add(('ay','n2'), ('ay','n3'), mline(420, 820, cd), [0.], N0, 18, 4.)
    add(('ay','n3'), ('ay','n4'), mline(820, 890, 'nbb'), [-2.55]+m(5), N0, 25); add(('ay','n4'), ('ay','n5'), mline(890, 1560, 'nbb'), [-2.55]+m(5), N0, 25)
    r = lambda n: ramps()[n]
    def ramp(n, u0, u1, k=12): return [(*r(n).mid.interpolate(u, True).coords[0], r(n).z(u, r(n).mid.interpolate(u, True).coords[0])) for u in np.linspace(u0, u1, max(2, int(abs(u1-u0)*r(n).len/6)+1))]
    top = lambda n: (*TOPP[n], T(TOPP[n]))
    q = ramp('R1', 1, 0); add(('ay','n2'), TOPN['R1'], mline(420, 452, lambda s: np.interp(s, [420, 452], [46.6, 48.6]))+q[1:]+[top('R1')], [-1.75, 1.75], N0, 14, 7.4)
    q = ramp('R2', 0, 1); s_ = so(*q[-1][:2])[0]; add(TOPN['R2'], ('ay','n4'), [top('R2')]+q[:-2]+mline(min(s_, 862), 890, lambda s: np.interp(s, [850, 890], [44.8, 44.])), [-1.75, 1.75], N0, 14, 7.4)
    n = lambda k, a=2.4, w=3.58: [a+w*i for i in range(k)]
    add(('ay','s0'), ('ay','s1'), mline(1700, 1185, 'sbb'), [-2.4]+n(5, 2.5, 3.5), SB, 25); add(('ay','s1'), ('ay','s2'), mline(1185, 925, 'sbb'), n(5), SB, 25); add(('ay','s1'), ('ay','h1'), mline(1185, 20, lambda s: (e('sbb', s)+e('sbr', s))/2), [0.], SB, 25, 3.8)
    add(('ay','s2'), ('ay','s3'), mline(925, 331, 'sbb'), n(4), SB, 25); add(('ay','s3'), ('ay','s4'), mline(331, 20, 'sbb'), n(5), SB, 25)
    q = ramp('R4', 1, 0); add(('ay','s2'), TOPN['R4'], mline(925, 903, lambda s: np.interp(s, [899, 925], [-47.4, -44.8]))+q[1:]+[top('R4')], [-1.75, 1.75], SB, 14, 7.4)
    q = ramp('R3', 0, 1); c = [i for i, p in enumerate(q) if so(*p[:2])[0] < 436][0]; add(TOPN['R3'], ('ay','r3'), [top('R3')]+q[:c+1], [-1.75, 1.75], SB, 14, 7.4); add(('ay','r3'), ('ay','s3'), q[c:-1]+mline(337, 331, lambda s: np.full(len(np.atleast_1d(s)), -41.2)), [0.], SB, 18, 4.)
    return L
# ------------------------------------------------------------------ paint: (points, kind) kind 0 solid 1 dashed 5 yellow
def marks():
    M = []; ln = lambda s0, s1, k, off, kind, w=.15: M.append(([(p[0], p[1], p[2]) for p in mline(s0, s1, k, off)], kind, w))
    for s0, s1, k in ((S0, 240, 5), (240, 420, 5), (420, 884, 3), (884, 1610, 4)): [ln(s0, s1, 'nbb', 1.95+LW*(i+.5), 1) for i in range(k)]
    for s0, s1 in ((240, 1610),): ln(s0, s1, 'nbb', .02, 5); ln(s0, s1, 'nbb', -.32, 5)
    ln(S0, 240, 'nbb', .55, 0); ln(420, 812, 'nbb', 1.95+LW*3.5+.2, 0); ln(S0, 455, 'nbe', -1.4, 5); ln(886, 1610, 'nbn', -2.6, 5); ln(S0, 1610, 'nbc', 1.9, 0)
    for s0, s1, a, w, k in ((1185, 1610, 2.5, 3.5, 4), (925, 1185, 2.4, 3.58, 4), (331, 925, 2.4, 3.58, 3), (S0, 331, 2.4, 3.58, 4)): [ln(s1, s0, 'sbb', -(a+w*(i+.5)), 1) for i in range(k)]
    ln(1610, 1185, 'sbb', .02, 5); ln(1610, 1185, 'sbb', .32, 5); ln(1185, S0, 'sbb', -.6, 0); ln(1160, S0, 'sbb', .6, 0); ln(1610, S0, 'sbr', -.7, 5); ln(1610, 938, 'sbn', 1.5, 5); ln(850, 440, 'smw', .7, 5); ln(300, S0, 'sbw', 1.6, 5)
    def hatch(s0, s1, a, b, d=3.2):
        for s in np.arange(s0+1, s1-1, d):
            t = [min(max(s+q, s0), s1) for q in (0, 1.8)]; p, r = at(np.array([t[0]]), np.atleast_1d(a(t[0])))[0], at(np.array([t[1]]), np.atleast_1d(b(t[1])))[0]
            if math.dist(p, r) > .7: M.append(([(*p, float(h(t[0]))), (*r, float(h(t[1])))], 0, .32))
        for f in (a, b): M.append((mline(s0, s1, lambda s: np.array([float(f(x)) for x in np.atleast_1d(s)])), 0, .15))
    R = ramps(); mr = lambda s: float(e('nbb', s))+1.95+LW*3.5+.2
    hatch(335, 430, lambda s: float(np.interp(s, [335, 430], [-39.6, -42.6])), lambda s: float(np.interp(s, [335, 430], [-39.2, -39.0])))
    hatch(520, 640, mr, lambda s: float(np.interp(s, [520, 580, 640], [mr(520)+.3, 39.2, 40.4]))); hatch(702, 806, mr, lambda s: float(np.interp(s, [702, 806], [36.4, mr(806)+.3])))
    hatch(842, 884, lambda s: float(e('nbb', s))+1.95+LW*4.4, lambda s: float(e('nme', s))-.2); hatch(901, 935, lambda s: float(np.interp(s, [901, 935], [-44.2, -40.9])), lambda s: float(np.interp(s, [901, 935], [-40.8, -40.6])))
    for n, r in R.items(): U = np.linspace(.02, .96, max(3, int(r.len/6))); Pm = [r.mid.interpolate(u, True).coords[0] for u in U]; M.append(([(*p, r.z(u, p)) for u, p in zip(U, Pm)][::1 if n in ('R2', 'R3') else -1], 1, .14))
    return M
def arrows():
    """painted arrows: (x, y, direction in degrees)"""
    A = []
    for s in (85, 183, 284, 485, 580, 729, 955, 1060, 1157, 1260, 1363, 1470):
        for i in range(6 if s < 420 else 4 if s < 884 else 5): p, q = at(np.array([s, s+1.]), np.array([float(e('nbb', s)), float(e('nbb', s+1))])+1.95+LW*i); A.append((*p, math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))))
    for s in (157, 262, 390, 489, 592, 788, 965, 1061, 1163, 1260, 1363, 1470):
        for i in range(5 if s < 331 or s > 925 else 4): p, q = at(np.array([s, s-1.]), np.array([float(e('sbb', s)), float(e('sbb', s-1))])-2.4-3.58*i); A.append((*p, math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))))
    return A
# ------------------------------------------------------------------ things (used by tools/landmarks/ayalon.py)
GANTRY = dict(NB=[(261, 14.7, 50.7), (631, 15., 37.7), (897, 19., 52.), (1387, 36.3, 64.4)], SB=[(141, -42.9, -14.), (506, -57.3, -44.7), (1430, -26.4, 1.5)]); CANTI = [(281, 17.4, 23.3, 1), (929, -17.4, -24.3, -1), (1056, -40.9, -33., -1), (1063, 20., 27., 1)]
PORTAL = [72, 117.5, 162, 208, 253, 297.5, 342, 395, 453, 491.7, 544.6, 850-7, 876, 906, 933, 963, 994, 1032, 1075, 1121, 1161, 1213, 1258, 1293, 1328, 1372, 1414, 1452, 1489, 1529, 1570, 1611]
if __name__ == '__main__':
    B = bed(Polygon()); print('stations', round(S0), round(S1), 'quads', len(B.Q), 'walls', len(B.W), 'cutting', round(B.T.area), [round(v) for v in B.T.bounds]); L = links(); print('links', len(L)); [print(l['a'], l['b'], len(l['p']), l['o'], round(LineString([p[:2] for p in l['p']]).length)) for l in L]
