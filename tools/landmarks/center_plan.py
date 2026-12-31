"""Plan of Dizengoff Center in map metres (city data 31607, towers 36119 and 36122): outlines, the two spirals, corridors, gates, bridges, passages under the street and where every shop is.
z 0 = floor 1 at the north end of building A, a few centimetres above Dizengoff Street there. Both houses are spirals: the gallery round the hall climbs one storey per turn, so nothing is quite level.
python center_plan.py [plan.png]  prints the table of shops; center_plan.py -write  puts the table into docs/CENTER.md and tools/map/malls.tsv"""
import math, sys, os
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "map")]
from terrain import T
from center_shops import shops
pi, sin, cos, rad, hyp = math.pi, math.sin, math.cos, math.radians, math.hypot
H0 = -9.95; F = 4.45                                              # game height of z 0, one storey
OX, OY = -1062., 282.                                             # origin of the outside: over Dizengoff Street in the middle of both houses
def st(x, y): return T(x, y)-H0                                   # street in model heights
A_OUT = [(-1168.8,276.2),(-1150.0,271.3),(-1131.7,267.9),(-1128.0,266.7),(-1105.6,254.6),(-1106.8,252.9),(-1102.5,252.7),(-1093.1,247.6),(-1085.9,242.7),(-1072.7,233.4),(-1021.4,194.7),(-1006.1,185.2),(-991.7,212.3),(-990.8,216.6),(-991.0,218.3),(-1013.8,238.9),(-1023.3,247.7),(-1031.4,256.7),(-1042.9,270.9),(-1053.6,285.6),(-1058.6,293.1),(-1061.5,298.5),(-1067.4,308.0),(-1077.6,327.5),(-1085.5,344.1),(-1086.9,346.1),(-1088.6,347.1),(-1092.4,347.6),(-1108.3,341.9),(-1120.9,336.0),(-1125.4,333.4),(-1121.9,325.5),(-1136.8,318.9),(-1161.9,288.8)]
B_OUT = [(-1047.7,323.6),(-1040.9,313.0),(-1022.8,288.1),(-1002.2,263.6),(-987.7,257.8),(-976.2,245.0),(-974.7,245.1),(-940.9,309.7),(-965.2,320.2),(-1004.3,332.1),(-1019.7,335.6),(-1039.6,339.0),(-1044.4,339.3),(-1048.5,345.2),(-1051.0,346.8),(-1055.4,350.3),(-1058.2,350.9),(-1060.5,349.6),(-1061.0,348.4),(-1060.9,346.6),(-1057.7,340.2),(-1051.3,327.6)]
RAMP = [(-1177.6,278.5),(-1172.4,287.8),(-1167.9,294.2),(-1160.3,303.9),(-1154.3,310.7),(-1147.9,316.7),(-1140.1,323.3),(-1125.4,333.4)]       # outer edge of the car ramp to the roof, along Tchernichovsky Street
PA, PB = Polygon(A_OUT), Polygon(B_OUT); CA, CB = (-1098., 303.), (-1007., 289.)          # centres of the towers
def pol(c, r, a): return (c[0]+r*cos(rad(a)), c[1]+r*sin(rad(a)))
def arc(c, r, a0, a1, n): return [pol(c, r, a0+(a1-a0)*i/n) for i in range(n+1)]
# ------------------------------------------------------------------ the halls (openings through all floors), walked so that the gallery lies on the right
def dens(P, step):
    o = []
    for a, b in zip(P[:-1], P[1:]): n = max(1, round(hyp(b[0]-a[0], b[1]-a[1])/step)); o += [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    return o+[P[-1]]
A_NE = [(-1069.3,282.5),(-1067.9,274.6),(-1066.6,267.0),(-1064.3,259.9),(-1060.1,254.1),(-1055.2,249.9),(-1051.1,247.2),(-1044.2,243.9),(-1037.6,242.4)]       # the belly of the galleries on the side of Dizengoff Street
A_SE = [(-1037.6,242.4),(-1042.5,225.0)]; A_SW = [(-1042.5,225.0),(-1089.9,267.6)]; A_NW = [(-1089.9,267.6),(-1069.3,282.5)]
B0, B1 = 33., 112.; RI, RO = 23., 31.5
B_O = arc(CB, RO, B1, B0, 16); B_SE = [pol(CB, RO, B0), pol(CB, RI, B0)]; B_I = arc(CB, RI, B0, B1, 12); B_NW = [pol(CB, RI, B1), pol(CB, RO, B1)]
class Loop:
    """gallery round a hall: sides = [(name, points, width, z at the start, z at the end)], clockwise round the hall; one turn climbs one storey"""
    def __init__(s, sides, step=3.):
        s.I, s.N, s.dz, s.w = [], [], [], []; s.at = {}
        for name, P, w, z0, z1 in sides:
            Q = dens(P, step); L = np.cumsum([0]+[hyp(b[0]-a[0], b[1]-a[1]) for a, b in zip(Q[:-1], Q[1:])]); i0 = len(s.I)
            for q, l in list(zip(Q, L))[:-1]: s.I.append(q); s.dz.append(z0+(z1-z0)*l/L[-1]); s.w.append(w); s.N.append(name)
            s.at[name] = (i0, len(s.I))
        n = len(s.I); s.n = n; s.O = []
        off = []
        for i in range(n):                                        # outer edge of every piece, then mitred corners
            a, b = s.I[i], s.I[(i+1) % n]; d = hyp(b[0]-a[0], b[1]-a[1]); r = (-(b[1]-a[1])/d, (b[0]-a[0])/d); off.append(((a[0]+r[0]*s.w[i], a[1]+r[1]*s.w[i]), (b[0]+r[0]*s.w[i], b[1]+r[1]*s.w[i])))
        for i in range(n):
            p, q = off[i-1], off[i]; x = meet(p[0], p[1], q[0], q[1]); s.O.append(x if x and hyp(x[0]-s.I[i][0], x[1]-s.I[i][1]) < 11 else q[0])
        s.V = Polygon(s.I); s.P = Polygon(s.O).buffer(0)
    def top(s, end, **T):
        """the highest turn lies almost level under the roof and ends (end = side, number of steps) where the turn below comes up to it: other heights for some sides"""
        s.dt = list(s.dz); s.end = s.at[end[0]][0]+end[1]
        for name, (z0, z1) in T.items(): i0, i1 = s.at[name]; Q = s.I[i0:i1]+[s.I[i1 % s.n]]; L = np.cumsum([0]+[hyp(b[0]-a[0], b[1]-a[1]) for a, b in zip(Q[:-1], Q[1:])]); s.dt[i0:i1] = [z0+(z1-z0)*l/L[-1] for l in L[:-1]]
        return s
    def z(s, i, k): return s.dt[i % s.n]+F*k if k == 2 else s.dz[i % s.n]+F*(k+(i // s.n))          # station i, turn k (0 = starts on floor 1)
    def run(s, name, k):
        """first and last station of a side on turn k; the last turn is shorter"""
        i0, i1 = s.at[name]; return (i0, max(i0, min(i1, s.end))) if k == 2 else (i0, i1)
    def rest(s):
        """plan of the part that the last turn does not have"""
        i = range(s.end, s.at['nw'][0]+1); return Polygon([s.I[j % s.n] for j in i]+[s.O[j % s.n] for j in i][::-1]).buffer(0)
    def near(s, x, y, k):
        """height of the gallery at the station next to a place"""
        i = min(range(s.end if k == 2 else s.n), key=lambda i: hyp((s.I[i][0]+s.O[i][0])/2-x, (s.I[i][1]+s.O[i][1])/2-y)); return s.z(i, k)
    def edge(s, name, k, out=True):
        i0, i1 = s.run(name, k); E = s.O if out else s.I; return [(*E[i % s.n], s.z(i, k)) for i in range(i0, i1+1)]
def meet(a, b, c, d):
    x1, y1, x2, y2, x3, y3, x4, y4 = *a, *b, *c, *d; q = (x1-x2)*(y3-y4)-(y1-y2)*(x3-x4)
    if abs(q) < 1e-6: return None
    t = ((x1-x3)*(y3-y4)-(y1-y3)*(x3-x4))/q; return (x1+t*(x2-x1), y1+t*(y2-y1))
LA = Loop([('ne', A_NE, 4.8, 0., .4), ('se', A_SE, 5.6, .4, .7), ('sw', A_SW, 4.8, .7, F), ('nw', A_NW, 5.0, F, F)]).top(('sw', 4), ne=(0., .15), se=(.15, .2), sw=(.2, .2), nw=(0., 0.))
LB = Loop([('o', B_O, 4.5, 0., .75), ('se', B_SE, 5.2, .75, .9), ('i', B_I, 4.5, .9, 3.8), ('nw', B_NW, 5.0, 3.8, F)], 2.6).top(('i', 1), o=(0., .4), se=(.4, .45), i=(.45, .45), nw=(.45, .45))
LOW_A, LOW_B = -4.1, -4.6                                         # floor -1 of both houses; the passages under the street slope a little
# ------------------------------------------------------------------ corridors off the galleries
class Way:
    """corridor along a middle line: P = [(x, y, z)..], w = width"""
    def __init__(s, name, P, w=4.6):
        s.name, s.P, s.w = name, P, w; n = len(P); s.L, s.R = [], []
        for i in range(n):
            a, b = P[max(0, i-1)], P[min(n-1, i+1)]; d = hyp(b[0]-a[0], b[1]-a[1]) or 1; t = ((b[0]-a[0])/d, (b[1]-a[1])/d); k = w/2
            if 0 < i < n-1: u = (P[i][0]-a[0], P[i][1]-a[1]); q = hyp(*u) or 1; k /= max(.6, abs(u[0]/q*t[0]+u[1]/q*t[1]))
            s.L.append((P[i][0]-t[1]*k, P[i][1]+t[0]*k, P[i][2])); s.R.append((P[i][0]+t[1]*k, P[i][1]-t[0]*k, P[i][2]))
        s.poly = Polygon([p[:2] for p in s.R]+[p[:2] for p in s.L[::-1]]).buffer(0)
RING = (14.5, 19.5)                                               # corridor round the foot of the office tower
NG = 1.2                                                          # how far a corridor reaches into the gallery it starts from
G1, G3, G5, G7 = (-1110.6, 341.0), (-1049.6, 280.1), (-1021.2, 245.7), (-999.6, 197.5)
G2, G4, G6 = (-1046.25, 322.22), (-994.6, 260.6), (-957.6, 277.9)
def ring(a0, a1, r, z, n=0): n = n or max(2, round(abs(a1-a0)*r*pi/180/2.4)); return [(*pol(CA, r, a0+(a1-a0)*i/n), z) for i in range(n+1)]
NBA, NBB = (-1064.5, 303.2), (-1044.3, 318.2); SBA, SBB = (-1018.6, 243.3), (-995.0, 260.7)     # middle of the ends of the bridges
NB, SB = (5.3, 5.3+F), (5.8, 5.8+F)                               # floors of the bridges, two galleries each
def zA(a, k): return k*F
WA, WB = {}, {}
for k in (0, 1, 2):
    z = k*F; W = WA[k] = []; V = WB[k] = []
    if k == 0:
        W += [Way('g1', [(*pol(CA, 18.9, 107.5), z), (*pol(CA, 30, 107.5), z+.02), (*G1, st(*G1)+.03)], 5.0), Way('g3', [(-1061.6, 271.3, LA.near(-1061.6, 271.3, 0)), (*G3, st(*G3)+.03)], 4.4), Way('g5', [(-1034.2, 234.54, .42), (*G5, st(*G5)+.03)], 5.0)]
        V += [Way('g2', [(*pol(CB, 33.2, 124), z+.0), (-1038.2, 321.4, 0.), (*G2, st(*G2)+.03)], 5.0), Way('g6', [(*pol(CB, 30.2, 13), .78), (-972.5, 288.2, .95), (*G6, st(*G6)+.03)], 5.0), Way('g4', [(*pol(CB, 25., 14), .85), (-983.4, 279.5, .8), (-986.4, 270., .7), (*G4, st(*G4)+.03)], 5.0)]
    else:
        W += [Way('nb', [(*pol(CA, 18.9, 3), z), (*NBA, NB[k-1])], 5.0), Way('sb', [(-1034.2, 235.02, LA.near(-1037., 236.5, k)), (*SBA, SB[k-1])], 5.0)]
        zs = LB.near(*pol(CB, 27., 14), k)
        V += [Way('nb', [(*pol(CB, 33.2, 124), z), (*NBB, NB[k-1])], 5.0), Way('e', [(*q, zs) for q in (pol(CB, 30.2, 13), (-972.5, 288.2), (-962.3, 283.4))], 5.0), Way('sb', [(*pol(CB, 25., 14), zs), (-983.4, 279.5, zs), (-987.0, 268.8, zs+.04), (*SBB, SB[k-1])], 5.0)]
    W += [Way('s', [(-1034.6, 229.4, LA.near(-1040., 233., k)), (-1019.0, 214.5, .8 if k == 0 else LA.near(-1040., 233., k)), (G7[0], G7[1], st(*G7)+.03) if k == 0 else (-1006.2, 202.6, LA.near(-1040., 233., k))], 5.0)]
WA[-1] = [Way('nb', [(*pol(CA, 18.9, 3), LOW_A), (*NBA, LOW_A)], 5.0), Way('sb', [(-1034.2, 235.02, LOW_A), (*SBA, LOW_A)], 5.0), Way('s', [(-1034.6, 229.4, LOW_A), (-1019., 214.5, LOW_A), (-1008., 203.8, LOW_A)], 5.0)]
WB[-1] = [Way('nb', [(*pol(CB, 33.2, 124), LOW_B), (*NBB, LOW_B)], 5.0), Way('sb', [(*SBB, LOW_B), (-987.0, 268.8, LOW_B), (-980.8, 279.5, LOW_B), (-970.0, 288.6, LOW_B), (-969.0, 301.0, LOW_B), (*pol(CB, 33.6, 40), LOW_B)], 5.0)]
def under(n):
    """passage under the street as one bent way with the corridors at both ends: its middle piece, and the line of its corners"""
    a, b = (NBA, NBB) if n == 'n' else (SBA, SBB); p = next(w for w in WA[-1] if w.name == n+'b').P[-2]; V = WB[-1]; w = next(w for w in V if w.name == n+'b').P; q = w[-2] if n == 'n' else w[1]
    M = Way(n, [p, (*a, LOW_A), (*b, LOW_B), q], 5.0); u = next(w for w in WA[-1] if w.name == n+'b'); i = -1 if n == 'n' else 0; hull = lambda *P: unary_union([Point(p[:2]) for p in P]).convex_hull        # with the wedges on the outer side of its bends
    return unary_union([Polygon([M.R[1][:2], M.R[2][:2], M.L[2][:2], M.L[1][:2]]), hull(M.L[1], M.R[1], u.L[-1], u.R[-1]), hull(M.L[2], M.R[2], next(w for w in V if w.name == n+'b').L[i], next(w for w in V if w.name == n+'b').R[i])]).buffer(.01), M
WALL = {('A', 'nb'): (A_OUT[21], A_OUT[22]), ('A', 'sb'): (A_OUT[15], A_OUT[16]), ('B', 'nb'): (B_OUT[0], B_OUT[1]), ('B', 'sb'): (B_OUT[3], B_OUT[4])}      # walls of the houses where the bridges begin
def reach(b, w):
    """a corridor to a bridge goes on as far as the wall of the house (and a hand farther)"""
    i, j = (0, 1) if b == 'B' and w.name == 'sb' and hyp(w.P[0][0]-SBB[0], w.P[0][1]-SBB[1]) < 1 else (-1, -2); p, q = w.P[j], w.P[i]; l = hyp(q[0]-p[0], q[1]-p[1]); e = ((q[0]-p[0])/l, (q[1]-p[1])/l); u, v = w.L[i], w.R[i]; r = 5.5
    return Polygon([u[:2], (u[0]+e[0]*r, u[1]+e[1]*r), (v[0]+e[0]*r, v[1]+e[1]*r), v[:2]]).buffer(.01).intersection((PA if b == 'A' else PB).buffer(.45, join_style=2))
def square(k):
    """the open space between the ring and the hall of A"""
    a = [pol(CA, RING[1]-.4, x) for x in [*range(-86, -25, 5), -25]]; i0, i1 = LA.at['nw']; o = [LA.O[i % LA.n] for i in range(i0, i1+1)]; return Polygon(a+o[::-1]).buffer(0)
SQ = square(0)
def dock(b, k, w):
    """a corridor begins so far back that its whole width lies on the gallery"""
    L = LA if b == 'A' else LB; base = (unary_union([L.P, SQ, Point(*CA).buffer(RING[1], 48)]) if b == 'A' else L.P).buffer(-.25)
    if all(base.contains(Point(p[:2])) for p in (w.L[0], w.R[0])) or min(Point(p[:2]).distance(base) for p in (w.L[0], w.P[0], w.R[0])) > 6.5: return w
    (x0, y0, z0), (x1, y1, _) = w.P[:2]; l = hyp(x1-x0, y1-y0); e = ((x0-x1)/l, (y0-y1)/l)
    for i in range(1, 60):
        v = Way(w.name, [(x0+e[0]*i*.15, y0+e[1]*i*.15, z0)]+list(w.P[1:]), w.w)
        if all(base.contains(Point(p[:2])) for p in (v.L[0], v.R[0])): break
    v.poly = v.poly.difference(L.V) if k >= 0 else v.poly; return v
for b, W in (('A', WA), ('B', WB)):
    for k in W: W[k] = [dock(b, k, w) for w in W[k]]
def public(b, k):
    """everything one can walk on, as a plan"""
    X = [reach(b, w).buffer(.01) for w in (WA if b == 'A' else WB)[k] if w.name in ('nb', 'sb')] if k > 0 else [under(n)[0].buffer(.03) for n in 'ns'] if b == 'A' and k < 0 else []
    if b == 'A': return unary_union(X+[Polygon([p[:2] for p in ring(0, 360, RING[1], 0, 60)]).difference(Polygon([p[:2] for p in ring(0, 360, RING[0], 0, 60)])), SQ, LA.P if k < 0 else LA.P.difference(LA.V) if k < 2 else LA.P.difference(LA.V).difference(LA.rest())]+[w.poly for w in WA[k]]).buffer(.01)
    return unary_union(X+[LB.P if k < 0 else LB.P.difference(LB.V) if k < 2 else LB.P.difference(LB.V).difference(LB.rest())]+[w.poly for w in WB[k]]).buffer(.01)
# ------------------------------------------------------------------ shops: which stand along which edge, in walking order (corridor on the right hand, shop on the left)
def edges(b, k):
    """name -> 3-d line; the corridor lies on its right"""
    E = {}
    if b == 'A':
        z = LOW_A if k < 0 else k*F
        if k: E['ring.n'] = ring(114.5, 100.5, RING[1], z)          # no corridor to gate 1 up here
        E['ring.e'] = ring(101, -25, RING[1], z); E['ring.w'] = ring(-86, -246, RING[1], z); E['ring.i'] = ring(-52, 308, RING[0], z)
        i0, i1 = LA.at['nw']; a, c = LA.O[i0], LA.O[i1 % LA.n]; E['sq.w'] = [(*a, z), (*pol(CA, RING[1], -86), z)]; E['sq.e'] = [(*pol(CA, RING[1], -25), z), (*c, z)]
        L, W = LA, WA[k]; N = ('ne', 'se', 'sw')
    else: L, W = LB, WB[k]; N = ('o', 'se', 'i', 'nw')
    for n in N:
        e = L.edge(n, max(k, 0)); E[n] = [(p[0], p[1], (LOW_A if b == 'A' else LOW_B) if k < 0 else p[2]) for p in e]
    if b == 'B' and k >= 0: E['nw'] = [(p[0], p[1], 0.) for p in L.edge('nw', 0)] if k == 0 else L.edge('nw', k-1)      # this side is the end of the turn below
    if k < 0 and b == 'A': E['sw'] = [(p[0], p[1], -3.4*(1-t)) for p, t in zip(E['sw'], np.linspace(0, 1, len(E['sw'])))]      # the ramp from floor 1 down to floor -1
    if k < 0 and b == 'B': E['i'] = [(p[0], p[1], LOW_B) for p in E['i']]
    for w in W: E[w.name+'.l'] = w.L; E[w.name+'.r'] = w.R[::-1]
    return E
ORDER = {
 ('A', 0): {'ring.e': 'tailordavid hafif zara brownies', 'sq.e': 'aroma', 'ne': 'softcookies hoodies tiger vans footlocker aerie laline kiehls', 's.l': 'erroca grass triumph castrow -2.5', 's.r': '-2 xiaomi chase dickies quiksilver newera cookandbake bathbody', 'se': '',
            'sw': 'halperin lemke halperiny fox adidas americaneagle topten celio beverly billabong boarderline', 'sq.w': 'carters', 'ring.w': 'traffic femina nike fix intima swear afrodita candyworld', 'g1.l': 'ruthie tailorexpress adis', 'g1.r': '-6 bfresh',
            'ring.i': 'sunglasshut ilmakiage opatra joya yifrat sgi assaftomer rubybay alice eyeconic gentleman tikhatikim xray werubel grassshoes franco itay'},
 ('A', 1): {'ring.e': 'pullbear lagalleria', 'sq.e': 'lego', 'ne': 'yves dimsum weshoes idigital ahava alto temi uniqa', 's.l': 'castrom daisy', 's.r': 'ninetofive mizrahi discount', 'sw': 'camera purplebeard agvania lemkeopt brurya laryna tonyvespa discenter bigsize bentime',
            'sq.w': '', 'ring.w': 'mashbir foxhome', 'ring.i': 'nimrod sweettime michaels mishkafashim newlab tomer fixmobile fetish freakshow nailscollege thai vet'},
 ('A', 2): {'ring.e': 'nintendo kitan drgav', 'sq.e': 'crocs', 'ne': 'speedo shilav kayamut change parcelhome soho', 's.l': 'levcinema', 's.r': 'opticana', 'sw': 'mcdonalds', 'sq.w': 'trekmarket', 'ring.w': 'lametayel yakyak decada booknet gali', 'ring.i': 'outline georges amlaser icc'},
 ('A', -1): {'ring.e': 'hummuseliyahu yummy oshioshi miniso', 'sq.e': 'tamnoon', 'ne': 'rebar buydigital samsung bug shakoof mac leia', 's.l': 'ing outsiders', 's.r': 'magnolia', 'sw': 'delta renuar urbanica vardinon daniel kravitz', 'sq.w': 'bloom', 'ring.w': 'carrefour megasport holmes'},
 ('B', 0): {'g2.l': 'onlywang chao', 'g2.r': 'shiraz', 'o': 'lyra kumatoys robotika freaktlv aniplay ivory petbuy yaarfeyot', 'i': 'loccitane sothys missunshine tlvpiercing zipipaf ayelet', 'g6.l': 'ksp', 'g6.r': '-6 triangleo', 'g4.l': '-5 dmo lumiere', 'g4.r': '-6 tevanaot'},
 ('B', 1): {'nb.l': 'ronphone mooz circus -4', 'nb.r': 'petcenter fashion21 hsn', 'o': 'comicaza coolioo anime geekshelter arcadia retrogame sidequest shut1 myst', 'i': 'caligo psycho planet tribal ats pizzacards', 'e.l': 'greg artcenter', 'e.r': 'topdeck -7', 'se': '',
            'sb.l': '-7 nataly booknetlib stereo romano dani mdc', 'sb.r': 'dryclean tipatshemen seasun dental perfect dtb holyfoot', 'nw': ''},
 ('B', 2): {'nb.l': 'memez', 'nb.r': 'clalit opticjunior', 'e.l': 'roshem dollar', 'e.r': 'hamezion', 'sb.l': '-7 chi wclinic', 'sb.r': '-11 escaperoom'},
 ('B', -1): {'nb.l': 'romeo kerenor', 'nb.r': 'usbeva zamsh', 'o': 'golf golfco naaman frid sancenter puzzleland minigood', 'i': 'avivit bose beautycare', 'sb.l': 'pangea goldi bostondeli lohesh naturapil', 'sb.r': 'homecenter superpharm golfkids oshri'},
}
STALLS = {'A': {0: 'mobicell pais noxou partner kaktus shaniyaakobi allmobile havaya', 1: 'yogo', 2: 'fixmobiles', -1: ''}, 'B': {0: '', 1: '', 2: '', -1: 'kirsh'}}
STREET = {'A': [('dizengoff', (-1005.6, 231.5), (-1012.8, 238.0), 'twentyfour', 8.), ('dizengoff', (-1023.8, 248.3), (-1048.0, 277.8), 'goodpharm roladin april', 5.8), ('dizengoff', (-1051.2, 282.4), (-1060.6, 296.9), 'golbary dynamica', 5.), ('dizengoff', (-1077.4, 327.2), (-1084.9, 342.8), 'photocenter sacara', 9.),
                ('kinggeorge', (-1005.7, 185.9), (-1001.1, 194.5), 'nursery newdeli', 5.), ('tchernichovsky', (-1100.5, 344.9), (-1106.7, 342.5), 'chihuahua', 5.5)],
          'B': [('dizengoff', (-1057.6, 340.6), (-1048.6, 325.4), 'kleyzemer', 10.), ('dizengoff', (-1039.9, 311.7), (-1034.6, 304.4), 'hapoalim', 5.), ('dizengoff', (-1034.4, 304.1), (-1003.0, 264.6), 'israelbody campy ricochet mesudarot steimatzky leumi', 9.), ('dizengoff', (-1000.8, 263.1), (-996.8, 261.5), 'gomobile', 4.), ('dizengoff', (-986.6, 256.6), (-977.4, 246.3), 'be', 8.),
                ('kinggeorge', (-969.8, 254.6), (-959.1, 274.9), 'happyhour luzz pingpong', 6.), ('kinggeorge', (-956.2, 280.4), (-941.6, 308.4), 'tabac triangle aminach', 9.)]}
WID = {'k': 2.4, 's': 4.2, 'm': 6.2, 'l': 9.5, 'x': 14.}; DEP = {'k': 2.4, 's': 7.6, 'm': 9.5, 'l': 12., 'x': 15.}
SHOPS = {d['key']: d for d in shops()}
def length(E): return sum(hyp(b[0]-a[0], b[1]-a[1]) for a, b in zip(E[:-1], E[1:]))
def along(E, s):
    for a, b in zip(E[:-1], E[1:]):
        l = hyp(b[0]-a[0], b[1]-a[1])
        if s <= l+1e-6 or b is E[-1]: t = min(1., max(0., s/l)) if l else 0.; return tuple(u+(v-u)*t for u, v in zip(a, b))
        s -= l
def free(E, pub, step=.25):
    """pieces of an edge that do not open into another corridor"""
    n = max(2, round(length(E)/step)); L = length(E); S = []; on = None
    for i in range(n+1):
        s = L*i/n; a, b = along(E, max(0, s-.05)), along(E, min(L, s+.05)); d = hyp(b[0]-a[0], b[1]-a[1]) or 1; p = along(E, s); q = Point(p[0]-(b[1]-a[1])/d*.45, p[1]+(b[0]-a[0])/d*.45); ok = not pub.contains(q)
        if ok and on is None: on = s
        if (not ok or i == n) and on is not None:
            e = s if ok else s-step
            if e-on > 1.2: S.append((on, e))
            on = None
    return S
class Unit: pass
def rect(a, b, d, w0=0., w1=1.):
    """room behind the front a -> b (corridor on the right), d deep; w0, w1 = share of the front it takes at the back"""
    L = hyp(b[0]-a[0], b[1]-a[1]); t = ((b[0]-a[0])/L, (b[1]-a[1])/L); n = (-t[1], t[0]); p, q = (a[0]+t[0]*L*w0, a[1]+t[1]*L*w0), (a[0]+t[0]*L*w1, a[1]+t[1]*L*w1); return Polygon([p, q, (q[0]+n[0]*d, q[1]+n[1]*d), (p[0]+n[0]*d, p[1]+n[1]*d)])
def place():
    """all shops with their rooms"""
    U = []; blank = []; taken = {}
    def deepest(a, c, dmax, solid, taper, sag):
        for d in [x*.5 for x in range(int(dmax*2), 4, -1)]:
            m = taper*d/2; r = rect(a, c, d, m, 1-m); q = list(r.exterior.coords); l = min(.8, (.4+sag)/d); v = (q[3][0]-q[0][0], q[3][1]-q[0][1])
            if solid.contains(Polygon([(q[0][0]+v[0]*l, q[0][1]+v[1]*l), (q[1][0]+v[0]*l, q[1][1]+v[1]*l), q[2], q[3]])): return d
        return 2.
    def put(key, b, k, a, c, z, dmax, solid, edge, taper=0., sag=0.):
        dmax = min(dmax, {'zara': 8.4}.get(key, 99)); s = SHOPS[key]; W0 = hyp(c[0]-a[0], c[1]-a[1]);          # a gate of the outer house cuts off the corner
        want = min(dmax, max(4.5, .72*DEP[s['size']])); best = None
        for cut in (0, .08, .16, .24, .32, .4, .48):              # narrower rather than too shallow
            for t in ((0,) if not cut else (0., .5, 1.)):
                p, q = lerp(a, c, cut*t), lerp(a, c, 1-cut*(1-t))
                if hyp(q[0]-p[0], q[1]-p[1]) < 3.: continue
                d = deepest(p, q, dmax, solid, taper, sag); v = min(d, want)-cut*4.5
                if best is None or v > best[0]+1e-6: best = (v, d, p, q)
            if best and best[1] >= want: break
        _, d, a, c = best; W = hyp(c[0]-a[0], c[1]-a[1]); m = taper*d/2
        u = Unit(); u.key, u.s, u.b, u.k, u.a, u.c, u.z, u.W, u.d, u.edge = key, s, b, k, a, c, z, W, d, edge; u.m = m*W; u.w = W-2*u.m; u.poly = rect(a, c, d, m, 1-m); u.t = ((c[0]-a[0])/W, (c[1]-a[1])/W); u.n = (u.t[1], -u.t[0]); u.street = edge.startswith('street'); U.append(u); return u
    for b, P in (('A', PA), ('B', PB)):
        core = Point(*(CA if b == 'A' else CB)).buffer(7.4)
        busy = {k: [] for k in (-1, 0, 1, 2)}
        for name, a, c, keys, deep in STREET[b]:
            K = keys.split(); L = hyp(c[0]-a[0], c[1]-a[1]); tot = sum(WID[SHOPS[q]['size']] for q in K); f = L/tot; s = 0.; ring_ = list(P.exterior.coords)
            for q in K:
                w = WID[SHOPS[q]['size']]*f; l0, l1 = s+.12, s+w-.12; s += w; p0 = snap(P, (a[0]+(c[0]-a[0])*l0/L, a[1]+(c[1]-a[1])*l0/L)); p1 = snap(P, (a[0]+(c[0]-a[0])*l1/L, a[1]+(c[1]-a[1])*l1/L))
                t = ((p1[0]-p0[0])/hyp(p1[0]-p0[0], p1[1]-p0[1]), (p1[1]-p0[1])/hyp(p1[0]-p0[0], p1[1]-p0[1])); n = (-t[1], t[0]); g = SET; p0, p1 = (p0[0]+n[0]*g, p0[1]+n[1]*g), (p1[0]+n[0]*g, p1[1]+n[1]*g)      # the windows stand back under the upper floors
                sol = P.buffer(-.3).difference(unary_union([public(b, 0).buffer(.3), core]+busy[0])); m = ((p0[0]+p1[0])/2, (p0[1]+p1[1])/2); z = max(st(m[0]-n[0]*2, m[1]-n[1]*2), st(m[0]-n[0]*1.2, m[1]-n[1]*1.2))+.06; u = put(q, b, 0, p0, p1, z, deep, sol, 'street '+name, 1/36. if q != 'be' else 1/20.); busy[0].append(u.poly.buffer(.12))
        for k in (0, 1, 2, -1):
            pub = public(b, k); E = edges(b, k); todo = []
            for name, keys in ORDER[(b, k)].items():
                if name == 'x': continue
                K = keys.split(); e = E[name]; I = free(e, pub.difference(LineString([p[:2] for p in e]).buffer(.02)))
                if not K: blank += [(b, k, name, e, i) for i in I]; continue
                todo.append((name, e, I, K))
            for name, e, I, K in sorted(todo, key=lambda t: -max(DEP[SHOPS[q]['size']] for q in t[3] if q[0] != '-')):
                need = sum(WID[SHOPS[q]['size']] if q[0] != '-' else float(q[1:]) for q in K); have = sum(j-i for i, j in I); f = min(1.45, have/need*.985); j = 0; s = I[0][0]; sol = P.buffer(-.35).difference(unary_union([pub.buffer(.2), core]+busy[k]))
                for q in K:
                    if q[0] == '-': blank.append((b, k, name, e, (s, min(I[j][1], s+float(q[1:]))))); s += float(q[1:]); continue
                    w = WID[SHOPS[q]['size']]*min(f, 1.12 if SHOPS[q]['size'] in 'lx' else 9)
                    while j < len(I)-1 and I[j][1]-s < w*.72: blank.append((b, k, name, e, (s, I[j][1]))); j += 1; s = I[j][0]
                    w = min(w, I[j][1]-s)
                    if w < 2.2: print('no room for', q, b, k, name, round(w, 1)); continue
                    p0, p1 = along(e, s+.10), along(e, s+w-.10); mid = along(e, s+w/2); s += w; tap = {'ring.i': 1/14.5, 'i': 1/18.5, 'ne': 1/40.}.get(name, 0.); sag = max(0., (mid[0]-p0[0])*-(p1[1]-p0[1])/hyp(p1[0]-p0[0], p1[1]-p0[1])+(mid[1]-p0[1])*(p1[0]-p0[0])/hyp(p1[0]-p0[0], p1[1]-p0[1]))
                    u = put(q, b, k, p0[:2], p1[:2], mid[2], min(DEP[SHOPS[q]['size']], 6. if name == 'ring.i' else 8. if name == 'i' else 99), sol, name, tap, sag); busy[k].append(u.poly.buffer(.10)); sol = sol.difference(u.poly.buffer(.10))
                if I[j][1]-s > .6: blank.append((b, k, name, e, (s, I[j][1])))
                blank += [(b, k, name, e, i) for i in I[j+1:]]
    return U, blank
SET = 1.5                                                         # how far the shop windows stand back from the wall line above
def lerp(a, b, t): return tuple(u+(v-u)*t for u, v in zip(a, b))
def snap(P, p):
    e = P.exterior; q = e.interpolate(e.project(Point(p))); return (q.x, q.y)
def draw(path, U, blank, s=9.):
    from PIL import Image, ImageDraw, ImageFont
    X0, Y0, X1, Y1 = -1182, 180, -936, 356; W, H = int((X1-X0)*s), int((Y1-Y0)*s); f = ImageFont.load_default(size=13); ims = []
    for k in (-1, 0, 1, 2):
        im = Image.new('RGB', (W, H), '#20242a'); d = ImageDraw.Draw(im); q = lambda P: [((p[0]-X0)*s, (Y1-p[1])*s) for p in P]
        for P in (A_OUT, B_OUT): d.polygon(q(P), fill='#555b63')
        for b in 'AB':
            g = public(b, k)
            for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g]):
                d.polygon(q(p.exterior.coords), fill='#e8dcc4')
                for h in p.interiors: d.polygon(q(h.coords), fill='#9fc4d8' if k >= 0 else '#555b63')
        for u in U:
            if u.k == k: d.polygon(q(u.poly.exterior.coords), fill='#7fae6a' if u.s['open'] else '#a88a5a', outline='#1d2b16'); c = u.poly.centroid; d.text(((c.x-X0)*s-22, (Y1-c.y)*s-7), u.key[:9], fill='#000', font=f); d.line(q([u.a, u.c]), fill='#d22', width=3)
        for b, kk, n, e, (i, j) in blank:
            if kk == k: d.line(q([along(e, i+(j-i)*t/6)[:2] for t in range(7)]), fill='#23f', width=4)
        d.text((10, 10), f'floor {k+1 if k >= 0 else -1}', fill='#fff', font=ImageFont.load_default(size=30)); ims.append(im); im.save(path.replace('.png', f'_{k}.png'))
    out = Image.new('RGB', (W*2, H*2)); [out.paste(im, ((i % 2)*W, (i//2)*H)) for i, im in enumerate(ims)]; out.save(path)
WHERE = {'ring.e': ('by the office tower, side of Dizengoff', 'ליד המגדל, צד דיזנגוף'), 'ring.w': ('by the office tower, west side', 'ליד המגדל, צד מערב'), 'ring.i': ('round the foot of the office tower', 'סביב המגדל'), 'sq.e': ('square by the big stair', 'ברחבה'), 'sq.w': ('square by the big stair', 'ברחבה'), 'ne': ('curved gallery, side of Dizengoff', 'הגלריה המעוגלת'), 'sw': ('straight gallery, back side', 'הגלריה הישרה'),
         'g1': ('corridor of gate 1', 'מסדרון שער 1'), 'g2': ('corridor of gate 2', 'מסדרון שער 2'), 'g4': ('corridor of gate 4', 'מסדרון שער 4'), 'g6': ('corridor of gate 6', 'מסדרון שער 6'), 's': ('corridor of gate 7', 'מסדרון שער 7'), 'o': ('outer gallery round the hall', 'הגלריה החיצונית'), 'i': ('inner gallery, foot of the flats tower', 'הגלריה הפנימית'), 'nb': ('towards the north bridge', 'לכיוון הגשר הצפוני'), 'sb': ('towards the south bridge', 'לכיוון הגשר הדרומי'), 'e': ('east corridor', 'המסדרון המזרחי')}
def where(u): e = u.edge; return ('door to '+{'dizengoff': 'Dizengoff Street', 'kinggeorge': 'King George Street', 'tchernichovsky': 'Tchernichovsky Street'}[e[7:]]) if u.street else WHERE.get(e, WHERE.get(e.split('.')[0]))[0]
def fl(k): return '-1' if k < 0 else str(k+1)
def write(U):
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); st_ = [(b, k, q) for b, v in STALLS.items() for k, w in v.items() for q in w.split()]; R = []
    for u in U:
        if SHOPS[u.key]['en']: R.append((u.b, u.k, u.edge, SHOPS[u.key], where(u), 'yes' if u.s['open'] and u.d >= 3.4 else 'counter' if u.s['open'] else 'window'))
    for b, k, q in st_: R.append((b, k, 'zz', SHOPS[q], 'stall in the open', 'stall'))
    R.sort(key=lambda r: (r[0], r[1])); f = os.path.join(root, 'tools', 'map', 'malls.tsv'); L = open(f, encoding='utf8').read().rstrip('\n').split('\n'); H = L[0].split('\t')
    for c in ('building', 'place', 'open'):
        if c not in H: H.append(c)
    keep = [l for l in L[1:] if not l.startswith('center\t')]; n = lambda r: dict(mall='center', floor=fl(r[1]), name=r[3]['en'], kind=r[3]['kind'], note=r[3]['he']+('; '+r[3]['near'] if r[3]['near'] else ''), source='dizengof-center.co.il', checked='2026-12-30', building=r[0], place=r[4], open=r[5])
    open(f, 'w', encoding='utf8').write('\n'.join(['\t'.join(H)]+keep+['\t'.join(n(r).get(h, '') for h in H) for r in R])+'\n')
    f = os.path.join(root, 'docs', 'CENTER.md'); D = open(f, encoding='utf8').read(); i = D.index('<!-- shops -->'); T = ['<!-- shops -->']
    for b, k in sorted({(r[0], r[1]) for r in R}):
        T.append(f'\n**Building {b}, floor {fl(k)}**\n\n| Shop | Name | Kind | Where | Hint of the Center | In the game |\n|---|---|---|---|---|---|')
        T += [f"| {r[3]['en']} | {r[3]['he']} | {r[3]['kind']} | {r[4]} | {r[3]['near']} | {dict(yes='open', counter='counter at the front', window='lit window', stall='stall')[r[5]]} |" for r in R if (r[0], r[1]) == (b, k)]
    open(f, 'w', encoding='utf8').write(D[:i]+'\n'.join(T)+'\n'); import collections; print(collections.Counter(r[5] for r in R))
if __name__ == '__main__':
    U, blank = place(); have = {u.key for u in U}; st_ = {q for b in STALLS.values() for v in b.values() for q in v.split()}
    print(len(U), 'rooms', len(st_), 'stalls; missing:', [k for k in SHOPS if k not in have | st_], 'twice:', [k for k in have if sum(u.key == k for u in U) > 1])
    small = [(u.key, round(u.w, 1), u.d) for u in U if u.w < 2.8 or u.d < 4 or u.W < 3]; print('small', len(small), small)
    for a in sys.argv[1:]:
        if a.endswith('.png'): draw(a, U, blank)
        if a == '-write': write(U)
