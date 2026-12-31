"""The restored Templer colony on Kaplan Street (Sarona): every historic house on its real footprint, plus the garden round the houses.
  python3 tools/landmarks/sarona.py     -> game/assets/landmarks/sarona.pack.json"""
import time; _t0 = time.time()
from furn_sarona import *
import sarona_house as sh_, sarona_rooms as rooms
import sources, gis, sarona_garden
from real_shops import TENANTS, look
from shapely import affinity
OX, OY = 104., -48.; OZ = round(T(OX, OY), 2)
M = Model('sarona', (OX, OY, OZ))
# ------------------------------------------------------------------ footprints of the municipality
RAW = {b['id_binyan']: b for b in gis.layer(513) if -80 < b['g'].centroid.x < 240 and -190 < b['g'].centroid.y < 60}
def fp(i):
    p = RAW[i]['g']; c = p.centroid; P = list(p.exterior.coords); e = max(zip(P, P[1:]), key=lambda e: math.dist(*e)); a = (math.degrees(math.atan2(e[1][1]-e[0][1], e[1][0]-e[0][0]))+45) % 90-45
    return p, c.x, c.y, math.radians(a)
W = Wing
# id: wings [x0, v0, x1, v1, wall height ...] in the frame of the footprint, v = north. The roofs follow the 2026 aerial photo.
H = {
 1715: dict(w=[W(-7.4,-3.6,5.3,4.0,3.7,1,'gable','x',.74,'half','half')], tint=HONEY, sc=GREEN, quo=1, sur='block', F=.55, chim=[(-2.2,1.2),(3.2,-1.0)], doors=[(0,'E',.3,1.3,2.75),(0,'N',-1.4,1.3,2.75)], attic=2),
 1764: dict(w=[W(-4.3,-4.8,4.8,5.3,5.6,2,'gable','z',.46,'gable','gable'), W(-6.8,-4.7,-4.3,1.6,2.5,1,'shed',D='W',p=.28)], tint=WHITE, sc=GREEN2, sur='band', F=.45, chim=[(2.8,-3.4)], doors=[(0,'E',.2,1.2,2.6)], bal=[(0,'E',-2.3,1.8,2.5)]),
 63435: dict(w=[W(-5.5,-4.1,5.8,4.6,6.1,2,'gable','x',.66), W(-4.8,-6.4,3.1,-4.1,4.45,1,'shed',D='S',p=.66)], tint=CREAM, sc=GREEN, quo=1, sur='block', F=.5, chim=[(3.6,-1.4),(-2.6,-1.6)], sky=[(0,-1.7,1.9)], doors=[(0,'N',0,1.3,2.7),(1,'S',.6,1.5,2.7)], portico=[(0,'N',-2.35,2.35,2.7)]),
 5544: dict(w=[W(-5.4,-6.4,4.1,9.0,3.7,1,'gable','z',.62), W(-5.4,-10.3,4.1,-6.4,2.55,1,'shed',D='S',p=.27), W(4.1,1.5,6.8,9.4,2.3,1,'shed',D='E',p=.42)], tint=KURKAR, wl=ST, sc=BROWN, sur='block', F=.18, chim=[], vent=[(0,-1.7,5.2),(0,-1.7,-2.2)], doors=[(0,'N',0,2.0,2.9),(1,'S',2.2,1.2,2.3)], attic=1, tall=1),
 43671: dict(w=[W(-6.2,-3.7,6.7,6.2,6.4,2,'gable','x',.70), W(-6.2,-6.6,3.1,-3.7,3.1,1,'flat',bal='stone')], tint=OCHRE, sc=BROWN, quo=1, sur='block', F=.7, chim=[(-5.0,2.0),(5.3,2.0),(-4.0,-2.2),(3.6,-2.2)], doors=[(0,'N',0,1.3,2.8),(1,'S',-1.5,1.4,2.6)], stairs=1),
 1741: dict(w=[W(-5.4,-5.0,5.3,5.1,6.0,2,'hip','x',.58), W(4.3,-5.1,6.6,-3.1,2.5,1,'flat')], tint=ROSE, sc=GREEN, sur='band', F=.4, chim=[(-1.6,4.4)], doors=[(0,'E',-1.0,1.3,2.7),(0,'S',0,1.3,2.7)], sky=[(0,.4,-2.6)]),
 43674: dict(w=[W(-4.6,-5.8,4.6,5.8,3.6,1,'gable','z',.74), W(4.6,-5.6,6.7,2.0,2.3,1,'shed',D='E',p=.36)], tint=CREAM, sc=BLUEG, quo=1, sur='block', F=.5, sky=[(0,.7,2.4)], doors=[(0,'N',0,1.4,2.8),(0,'S',1.6,1.3,2.7)], attic=2, perg=[(0,'S',-1.6,3.9,3.0)]),
 43676: dict(w=[W(-4.6,-6.4,4.6,6.4,6.3,2,'gable','z',.66,'half','half'), W(-4.9,-2.3,4.9,2.3,7.1,2,'gable','x',.86)], tint=KURKAR, wl=ST, sc=GREEN2, sur='block', F=.55, chim=[(-1.6,3.9),(3.4,-3.0)], sky=[(0,2.4,-3.2)], doors=[(0,'N',0,1.3,2.8),(0,'S',1.8,1.2,2.6)]),
 5623: dict(w=[W(2.4,-4.0,8.1,9.0,5.9,2,'gable','z',.66), W(-3.4,3.5,2.4,9.0,5.9,2,'gable','x',.68,'gable','open',ext=(0,2.8)), W(-12.6,-7.5,-5.4,-2.5,2.9,1,'gable','z',.55), W(-5.4,-7.5,3.5,-4.0,2.8,1,'flat')], tint=SAND, sc=BROWN, quo=1, sur='lintel', F=.45, chim=[(-9.6,-4.0)], sky=[(1,-1.5,1.6)], doors=[(1,'N',1.4,1.3,2.7),(2,'N',0,1.2,2.4),(0,'E',2.0,1.2,2.6)], court=1),
 43677: dict(w=[W(-5.3,-10.1,5.3,10.1,5.9,1,'gable','z',.76,'par','par')], tint=OCHRE, sc=None, sur='lintel', F=.35, hall=1, doors=[(0,'N',0,1.9,3.2),(0,'S',0,1.5,2.8)]),
 # second row
 1749: dict(w=[W(-3.5,-7.4,4.1,7.0,5.7,2,'gable','z',.62,'half','half'), W(-5.5,.8,-3.5,4.6,2.5,1,'shed',D='W',p=.3)], tint=WHITE, sc=GREEN, sur='band', F=.4, chim=[(.4,3.0)], doors=[(0,'E',-1.2,1.2,2.6),(0,'N',0,1.2,2.6)], perg=[(0,'W',-7.2,-1.2,4.2)]),
 1750: dict(w=[W(-6.2,-7.1,5.5,6.9,7.0,2,'flat'), W(-9.2,-6.0,-6.2,6.7,2.6,1,'shed',D='W',p=.22), W(5.5,-2.5,7.4,2.3,3.0,1,'flat',bal='iron')], tint=WHITE, sc=None, sur='none', F=.35, doors=[(0,'S',-1.6,1.6,2.5),(2,'E',0,1.3,2.4)], ac=1, plain=1),
 1732: dict(w=[W(-6.9,-4.0,1.55,5.7,5.3,2,'gable','z',.62), W(1.55,-4.2,9.9,.4,2.9,1,'flat')], tint=SAND, sc=GREEN2, sur='band', F=.5, chim=[(-1.8,-2.9)], doors=[(0,'S',0,1.2,2.6),(1,'S',1.4,1.4,2.3)]),
 1739: dict(w=[W(-4.0,-7.5,4.1,7.6,3.5,1,'gable','z',.64,'hip','hip'), W(-4.3,-2.4,4.6,2.4,3.5,1,'gable','x',.95)], tint=CREAM, sc=GREEN, quo=1, sur='block', F=.8, chim=[(1.4,-4.4)], doors=[(0,'E',4.6,1.2,2.6),(0,'E',-4.6,1.2,2.6)]),
 1731: dict(w=[W(-4.2,-8.3,5.0,7.2,5.7,2,'gable','z',.62), W(-8.8,0.,-4.2,5.7,3.4,1,'gable','x',.6,'gable','open',ext=(0,1.5))], tint=OCHRE, sc=GREEN, sur='block', F=.7, chim=[(-1.4,.8),(3.0,-5.4)], doors=[(0,'E',.4,1.2,2.6),(1,'S',0,1.2,2.4)], portico=[(0,'E',-2.8,3.2,2.8)]),
 5608: dict(w=[W(-6.7,-6.3,6.1,5.2,4.9,1,'gable','z',.46,'gable','par'), W(1.2,5.2,6.1,7.7,4.3,1,'flat'), W(-9.0,-6.1,-6.7,5.0,2.5,1,'shed',D='W',p=.3)], tint=HONEY, sc=BROWN, sur='band', F=.45, chim=[(2.6,1.4)], doors=[(0,'S',-2.2,1.3,2.7),(0,'S',2.6,1.2,2.6)]),
 # third row and south
 1746: dict(w=[W(-4.9,-5.0,5.1,5.0,6.0,2,'gable','z',.62)], tint=CREAM, sc=BROWN, quo=1, sur='block', F=.55, chim=[(2.4,2.6),(-3.6,-4.0),(2.4,-4.0)], doors=[(0,'W',0,1.2,2.6),(0,'S',1.4,1.2,2.6)], bal=[(0,'W',-1.3,1.3,1.4)]),
 5606: dict(w=[W(-3.7,-3.2,6.9,7.2,6.2,2,'gable','x',.60,'hip','gable'), W(-6.9,-7.2,-3.7,7.2,3.4,1,'flat',bal='stone'), W(-3.7,-7.2,6.9,-3.2,3.4,1,'flat',bal='stone')], tint=WHITE, sc=OLIVE, quo=1, sur='block', F=.45, chim=[(5.2,2.6)], doors=[(2,'S',0,1.6,2.6),(0,'N',0,1.2,2.6)], ac=1),
 1729: dict(w=[W(-2.9,-5.2,5.7,3.65,4.4,1,'gable','z',.68), W(-2.8,3.65,4.1,6.0,3.6,1,'gable','z',.62,'open','gable',ext=(1.0,0)), W(-5.9,-5.2,-2.9,3.6,2.7,1,'shed',D='W',p=.32)], tint=ROSE, sc=GREEN2, sur='band', F=.75, chim=[(-.6,-4.2)], sky=[(0,2.6,-.4)], doors=[(0,'S',-1.6,1.2,2.6),(0,'E',2.2,1.2,2.6)]),
 1730: dict(w=[W(-4.1,-5.4,3.2,5.4,4.3,1,'gable','z',.66,'half','half')], tint=KURKAR, wl=ST, sc=BLUEG, sur='block', F=.85, chim=[(-.4,-1.0)], doors=[(0,'E',-1.0,1.2,2.6),(0,'E',3.6,1.0,2.3)], attic=1),
 65694: dict(w=[W(-6.1,-2.1,6.1,2.1,3.4,1,'gable','x',.38)], pav=1, tint=GREY, F=.15, doors=[(0,'N',0,1.6,2.5)]),
 5600: dict(w=[W(-4.1,-6.3,4.6,6.2,5.5,2,'gable','z',.62), W(-7.4,2.8,-4.1,5.2,2.8,1,'flat'), W(-5.3,-2.4,-4.1,0.,2.6,1,'flat')], tint=SAND, sc=GREEN, sur='block', quo=1, F=.45, chim=[(-1.6,2.0)], doors=[(0,'E',-3.0,1.2,2.6),(0,'N',.8,1.2,2.6)], bal=[(0,'E',-5.2,-.8,1.4)]),
 1724: dict(w=[W(-12.2,-6.4,13.1,5.7,6.9,2,'gable','x',.58,'hip','hip'), W(-12.2,4.0,-4.6,8.0,6.9,2,'gable','z',.58,'open','hip',ext=(2.2,0))], tint=CREAM, sc=GREEN, quo=1, sur='block', F=.5, chim=[(-6.6,.2)], doors=[(0,'S',0,1.6,2.9),(0,'S',-8.4,1.2,2.6),(0,'E',0,1.2,2.6)], sky=[(0,1.6,1.9),(0,4.4,1.9)], big=1),
 1725: dict(w=[W(-3.6,-4.6,3.5,4.6,5.3,2,'gable','z',.66,'par','gable')], tint=OCHRE, sc=BROWN, sur='band', F=.4, doors=[(0,'W',0,1.2,2.6)], chim=[(1.7,1.0)]),
 5626: dict(w=[W(-5.3,-8.2,3.6,1.1,5.5,2,'gable','z',.60,'par','par'), W(-5.0,1.1,4.8,8.9,5.6,2,'gable','z',.60,'gable','par'), W(3.6,-8.2,6.2,-1.9,2.7,1,'shed',D='E',p=.3)], tint=ROSE, sc=GREEN, quo=1, sur='block', F=.4, sky=[(0,2.0,-2.0),(0,2.0,-5.0),(0,-2.0,-2.0),(0,-2.0,-5.0)], chim=[(2.6,-4.0)], doors=[(1,'E',1.0,1.4,2.7),(0,'W',0,1.2,2.6)]),
 43850: dict(w=[W(-4.5,-6.1,4.2,-1.3,3.5,1,'flat'), W(-4.0,1.6,4.5,6.3,3.5,1,'flat'), W(-3.0,-1.3,2.4,1.6,2.9,1,'flat')], tint=GREY, sc=None, sur='none', F=.15, doors=[(0,'W',0,1.0,2.2),(1,'W',0,1.0,2.2)], plain=1),
 5614: dict(w=[W(-4.0,-6.8,5.4,6.0,4.4,1,'gable','z',.64), W(-6.3,-2.1,-4.0,6.0,3.0,1,'shed',D='W',p=.58), W(5.4,2.3,6.6,6.0,3.4,1,'shed',D='E',p=.6)], tint=HONEY, sc=BROWN, quo=1, sur='block', F=.4, chim=[(.2,2.0)], doors=[(0,'S',0,1.2,2.6),(0,'E',2.4,1.2,2.6)], attic=2),
 1736: dict(w=[W(-7.9,-4.7,7.6,4.4,6.3,2,'gable','x',.70,'par','par'), W(-10.5,-4.7,-7.9,4.4,3.2,1,'flat',bal='wood'), W(7.6,-4.6,10.5,4.4,3.2,1,'flat',bal='stone'), W(-2.0,4.4,2.5,5.8,2.9,1,'flat')], tint=OCHRE, sc=GREEN2, quo=1, sur='block', F=.65, chim=[(-1.0,2.7),(4.2,3.1),(5.8,3.1),(3.4,-4.0)], sky=[(0,-2.0,1.4),(0,-1.8,-1.4),(0,1.4,-1.4)], doors=[(0,'S',0,1.4,2.8),(3,'N',0,1.2,2.4)]),
 1742: dict(w=[W(-5.9,-5.4,3.5,6.0,6.1,2,'gable','z',.64), W(3.5,-5.4,6.5,3.0,4.1,1,'shed',D='E',p=.56)], tint=CREAM, sc=BLUEG, sur='block', quo=1, F=.5, chim=[(-1.2,4.6),(1.2,-4.6)], doors=[(0,'W',1.0,1.2,2.6),(0,'N',1.6,1.2,2.6)]),
 1735: dict(w=[W(-4.2,-5.2,4.6,4.7,5.5,2,'gable','z',.62), W(-6.9,-5.1,-4.2,4.7,3.1,1,'flat',bal='stone'), W(4.6,-5.2,7.3,4.7,3.1,1,'flat',bal='stone'), W(-6.8,4.7,-5.0,7.6,2.4,1,'flat')], tint=WHITE, sc=GREEN, sur='band', F=.4, chim=[(-.6,4.0),(.8,-4.6)], doors=[(0,'N',0,1.2,2.6),(2,'E',1.0,1.4,2.5)]),
 5615: dict(w=[W(-5.0,-6.1,5.0,6.1,6.2,2,'gable','x',.60)], tint=HONEY, sc=GREEN, quo=1, sur='block', F=.45, chim=[(-3.7,4.6)], doors=[(0,'E',-1.2,1.3,2.7),(0,'N',1.5,1.2,2.6)], bal=[(0,'E',-2.9,.5,1.5)]),
 1734: dict(w=[W(-4.7,-5.2,4.7,5.2,5.5,2,'gable','z',.60,'par','par')], tint=KURKAR, wl=ST, sc=BROWN, sur='block', F=.6, chim=[(-3.2,3.0),(3.6,3.6)], doors=[(0,'W',.6,1.2,2.6),(0,'E',-1.6,1.2,2.6)]),
 5633: dict(w=[W(-5.7,-11.4,6.3,8.6,8.6,3,'gable','z',.24,'hip','hip'), W(-7.0,8.6,1.9,12.2,6.4,2,'flat')], office=1, tint=GREY, sc=None, sur='none', F=.4, doors=[(1,'N',0,1.8,2.4)], plain=1),
 1733: dict(w=[W(-6.3,-8.1,4.4,7.9,7.0,2,'gable','z',.66,'hip','hip'), W(4.4,-3.0,7.1,6.9,3.4,1,'flat',bal='stone')], tint=CREAM, sc=GREEN2, quo=1, sur='block', F=.6, chim=[(-2.0,1.0)], doors=[(0,'S',0,1.4,2.8),(1,'E',0,1.3,2.5)]),
}
for i_, k_, d_, hc in ((1715, 'cafe', (0, 1), 3.4), (63435, 'restaurant', (0,), 2.93), (5544, 'visitors', (0,), 3.42), (43674, 'museum', (0, 1), 3.35), (43677, 'wine', (0,), 5.2), (1741, 'design', (0, 1), 2.88)): H[i_].update(open=k_, od=d_, hc=hc)
FRONT = {1715, 1764, 63435, 5544, 43671, 1741, 43674, 43676, 5623, 43677}
M.replaces += list(H)+[5632, 'at:36,0']
LIMIT = dict(n=420., s=300., t=300.)                                               # up to here the full houses are drawn, further away the simple ones
def cell(x, y): return ('w' if x < 45 else 'm' if x < 125 else 'e')+('n' if y > -10 else 's' if y > -62 else 't')
def ground(x, z): return M.gy(*[M.pt((x, 0, z))[i] for i in (0, 2)])-M.st[-1][3]          # ground height in the current frame
def side_floor(w, d):
    """lowest ground along one side"""
    cx, cz, yaw, hl = w.wall(d); return min(ground(cx+math.cos(yaw)*u, cz-math.sin(yaw)*u) for u in (-hl, 0, hl))
def gable_poly(w, d, hl):
    g, k = w.gable(d); p = sbox(-hl, 0, hl, w.h)
    if w.roof == 'shed':
        D = w.k['D']; dep = 2*(w.b if D in 'NS' else w.a); hi = w.h+dep*w.p
        if d == {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}[D]: return sbox(-hl, 0, hl, hi)
        if d != D: r = {'S': 'E', 'E': 'N', 'N': 'W', 'W': 'S'}[d]; return Polygon([(-hl, 0), (hl, 0), (hl, w.h if r == D else hi), (-hl, hi if r == D else w.h)])
        return p
    if g:
        if k == 'half': f = .52; B = hl+.5; ye = w.h-.5*w.p; zh = B*(1-f); p = p.union(Polygon([(-hl, w.h-.01), (hl, w.h-.01), (zh, ye+(g+.5*w.p)*f-.10), (-zh, ye+(g+.5*w.p)*f-.10)]))
        elif k == 'gable': p = p.union(Polygon([(-hl, w.h-.01), (hl, w.h-.01), (0, w.h+g-.04)]))
        elif k == 'par': q = .34; p = p.union(Polygon([(-hl, w.h-.01), (hl, w.h-.01), (hl, w.h+q-.1), (.35, w.h+g+q), (-.35, w.h+g+q), (-hl, w.h+q-.1)]))
    return p
def pieces(p):
    """x intervals of a flat strip after hiding"""
    return [(q.bounds[0], q.bounds[2]) for q in polys(p, 1e-3) if q.bounds[2]-q.bounds[0] > .12]
def house(i, s):
    p, cx, cy, a = fp(i); tier = 0 if i in FRONT else 1; q = list(p.exterior.coords)[:-1]; top = max(T(*c) for c in q)+M.lift; y0 = top+s['F']; M.group('near_'+cell(cx, cy), far=LIMIT[cell(cx, cy)[1]])
    M.drape('world', affinity.translate(affinity.scale(p, 1, -1, origin=(0, 0)), -OX, OY).buffer(.06), -.012, lin('#cfc4ae'), 2)
    WS = s['w']; tint = s['tint']; wl = s.get('wl', PL); info = dict(id=i, frame=None, W=WS); stone = STONE if wl == PL else lin('#efe3c8'); F0 = s.get('fh', 3.05)
    with M.push(cx-OX, y0-OZ, -(cy-OY), a):
        info['frame'] = M.st[-1]; inner = {}; ent = s.get('open'); gl = lambda p_, z_: M.wallpoly('glass', p_.buffer(-.04, join_style=2), lin('#cfe0e2'), 0, z_)
        for k, w in enumerate(WS):
            for d in 'SENW':
                wx, wz, yaw, hl = w.wall(d); low = side_floor(w, d)-.35
                with M.push(wx, 0, wz, yaw):
                    cov = covers(WS, w, d); full = gable_poly(w, d, hl); vis = full.difference(cov) if cov else full; vis = shapely.make_valid(vis); doors = [D for D in s.get('doors', []) if D[0] == k and D[1] == d]; holes = []
                    if vis.is_empty: inner[d] = []; continue
                    st = dict(k='flat' if s.get('plain') or s.get('pav') else 'seg', sur=s.get('sur', 'block'), stone=stone, sc=s.get('sc') or GREEN, rv=sh(tint, .92), so='none' if not s.get('sc') else 'open', fr=LWHITE if s.get('sc') != BROWN else lin('#e9dfcb'), dc=[WOOD, GREEN, WOOD2, lin('#8a4a38')][i % 4]); en = ent and k == 0
                    if en: st.update(deep=.30, glass=gl)
                    for D in doors:
                        holes.append(sh_.door(M, D[2], D[3], D[4], st, tier));
                        if tier == 0: lantern(M, D[2]+D[3]/2+.55, 2.25, .22)
                    if s.get('hall'): hall_side(M, w, d, hl, vis, holes, st, tier)
                    elif s.get('pav'): holes += pavilion_side(M, w, d, hl, vis, doors, st)
                    elif s.get('office') or s.get('plain'):
                        for f in range(w.fl):
                            n = max(1, int((2*hl-.8)/2.3))
                            for b in range(n):
                                u = -hl+2*hl*(b+.5)/n; y = f*w.h/w.fl+1.0
                                if any(f == 0 and abs(u-D[2]) < D[3]/2+1.1 for D in doors) or not vis.contains(sbox(u-.95, y-.1, u+.95, y+1.5)): continue
                                holes.append(sh_.window(M, u, y, 1.5, 1.3, dict(st, k='flat', sur='none', fr=lin('#54595b'), div=(2, 1), so='none'), 1))
                    else:
                        sp = s.get('sp', 2.75); n = max(1, int((2*hl-1.0)/sp)) if 2*hl > 1.9 else 0
                        for f in range(w.fl):
                            wh = (1.75 if f == 0 else 1.6) if w.h/w.fl > 2.8 else 1.05; ww = 1.0 if wh > 1.2 else .8; y = f*w.h/w.fl+(.92 if wh > 1.2 else 1.05)
                            if en: st['deep'] = .30 if f == 0 else None; st['glass'] = gl if f == 0 else None; st = {a_: b_ for a_, b_ in st.items() if b_ is not None}
                            if w.fl == 1 and w.h > 3.3 and not s.get('tall'): wh = 1.85
                            for b in range(n):
                                u = -hl+2*hl*(b+.5)/n
                                if f == 0:
                                    for D in doors:
                                        if abs(u-D[2]) < D[3]/2+ww/2+.62: u = None; break
                                if u is None or not vis.contains(sbox(u-ww/2-.25, y-.15, u+ww/2+.25, y+wh+.3)): continue
                                z_ = st; r = M.r.random(); room = vis.contains(sbox(u-ww-.1, y, u+ww+.1, y+wh)) and 2*hl/n > 2*ww+.25 and not any(f == 0 and abs(u-D[2]) < D[3]/2+ww+.5 for D in doors)
                                z_ = dict(st, so='none' if st['so'] == 'none' else ('open' if r < .62 or en else 'half' if r < .78 else 'closed') if room else ('closed' if r < .5 and not en else 'none'), div=(2, 3) if wh > 1.2 else (2, 1))
                                holes.append(sh_.window(M, u, y, ww, wh, z_, tier))
                        g, gk = w.gable(d); st.pop('deep', 0); st.pop('glass', 0)
                        if g > 1.9 and gk != 'open':                                                 # attic windows
                            two = s.get('attic', 1) == 2 and g > 2.6
                            for u in ((-.85, .85) if two else (0,)):
                                y = w.h+.42; hh = min(1.35, g*.52)
                                if vis.contains(sbox(u-.55, y-.1, u+.55, y+hh+.1)): holes.append(sh_.window(M, u, y, .8, hh, dict(st, k='seg' if two or i % 2 else 'round', so='closed' if i % 3 == 0 else 'none', div=(2, 2)), tier))
                            if g > 3.0 and gk != 'half': c = Point(0, w.h+g*.80).buffer(.20, 4); holes.append(c); M.wallpoly('plain', c, DARK, 0, -.12); sh_.reveal(M, c, .12, stone)
                    face = vis.difference(unary_union([h.buffer(.001, join_style=2) for h in holes])) if holes else vis; M.wallpoly('world', face, tint, wl)
                    c = unary_union([h for h in holes]).buffer(0) if False else None
                    if en:                                                                       # thick walls with real door openings
                        inner[d] = [(h, abs(h.bounds[1]) < .01) for h in holes if h.bounds[1] < s['hc']-.6]; ds = sorted((D[2]-D[3]/2, D[2]+D[3]/2, D[4]) for D in doors if s['doors'].index(D) in s['od']); u = -hl
                        for q0, q1, qh in ds: M.solid(u, low, -.30, q0, w.h, 0); M.solid(q0, min(2.15, qh-.42), -.30, q1, w.h, 0); u = q1
                        M.solid(u, low, -.30, hl, w.h, 0)
                    else: M.cface([(vis.bounds[0], low, 0), (vis.bounds[2], low, 0), (vis.bounds[2], w.h, 0), (vis.bounds[0], w.h, 0)])
                    if gable_poly(w, d, hl).bounds[3] > w.h+.5: t = full.bounds[3]; M.cface([(-hl, w.h, 0), (hl, w.h, 0), (0, t, 0)])
                    strip = sbox(-hl, -.6, hl, -.5); strip = strip.difference(cov) if cov else strip
                    for u0, u1 in pieces(strip):                                                     # plinth with a sloping top edge
                        e0 = .06 if abs(u0+hl) < .01 else 0; e1 = .06 if abs(u1-hl) < .01 else 0; c = sh(stone, .92); cells = []
                        if tier == 0 and -low-.35 > .55 and not s.get('plain'):
                            pass
                        M.quad('world', (u0-e0, low, .06), (u1+e1, low, .06), (u1+e1, .03, .06), (u0-e0, .03, .06), c, ST if s['F'] > .3 else PL); M.quad('world', (u0-e0, .03, .06), (u1+e1, .03, .06), (u1, .10, 0), (u0, .10, 0), sh(stone, 1.03), PL)
                    if w.fl > 1 and not s.get('plain') and not s.get('hall') and wl == PL:                               # string course
                        y = w.h/w.fl; sc = sbox(-hl, y-.02, hl, y+.02); sc = sc.difference(cov) if cov else sc
                        for u0, u1 in pieces(sc): M.box('world', u0-(.045 if abs(u0+hl) < .01 else 0), y-.08, 0, u1+(.045 if abs(u1-hl) < .01 else 0), y+.07, .045, sh(stone, 1.0), PL, 'yYZ')
                    g, gk = w.gable(d)
                    if gk == 'par': parapet(M, w, hl, g, stone, tier)
            if s.get('quo'):
                for c in ('SE', 'SW', 'NE', 'NW'): sh_.quoins(M, WS, w, c, w.h, stone, tier, .1) if w.roof != 'shed' else None
            wing_roof(M, w, s, tint, stone, tier)
        extras(i, s, WS, tier, tint, stone)
        if ent: enter(i, s, WS, inner)
        for n, t in TENANTS.get(i, ()): board(i, s, WS, n, t)
    return info
def board(i, s, WS, n, t):
    """name board of a real business over the door of a house that stays shut; under a veranda, a porch or a small roof it hangs at the front edge"""
    k, d, u, wd, hd = s['doors'][n]; w = WS[k]; wx, wz, yaw, hl = w.wall(d); he, en, bg, fg, br = look(t); H = w.h/w.fl if w.fl > 1 else w.h; P = [q for q in s.get('portico', []) if q[0] == k and q[1] == d and q[2] < u < q[3]]; B = [q for q in s.get('bal', []) if q[0] == k and q[1] == d and q[2] < u < q[3]]
    y, z = (H-.2, P[0][4]+.12) if P else (H-.10, B[0][4]+.03) if B else (hd+.12, 1.25) if i % 2 == 0 and hd < 2.75 else (hd+.62 if hd < 2.8 else hd+.72, 0.); w_ = 2.3 if P or B else 2.
    with M.push(wx, 0, wz, yaw): p = M.pt((u, y, z+.075)); a = (M.yaw+math.pi) % math.tau-math.pi; M.box('plain', u-w_/2-.03, y-.26, z, u+w_/2+.03, y+.26, z+.06, lin(bg), 1, 'xXyYzZ'); M.meta.setdefault('signs', []).append(dict(shop=f't{i}', x=round(p[0], 3), y=round(p[1], 3), z=round(p[2], 3), yaw=round(a, 4), w=w_, h=.46, bg=bg, fg=fg, text_he=he, text_en=en, **br))
def enter(i, s, WS, inner):
    """furnishes the ground floor of an open house and connects it with the garden"""
    k = s['open']; w = WS[0]; Hc = s['hc']; a, b = w.a-.30, w.b-.30; g = M.g; col = dict(cafe=lin('#f2e6cd'), restaurant=lin('#ead8b8'), wine=lin('#e9dcc0'), museum=lin('#e4e0d0'), visitors=lin('#f4efe2'), design=lin('#f7f5f0'))[k]
    M.group('room_'+k, indoor=.86 if k in ('restaurant', 'wine') else .98, far=235., cast=False); rooms.shell(M, w, 0, Hc, inner, col, dict(cafe=24, restaurant=15, wine=4, museum=15, visitors=13, design=8)[k], lin('#ffffff') if k != 'design' else (1.4, 1.35, 1.3), dado=(.9, .88, .86) if k in ('restaurant', 'museum') else None)
    with M.push(w.cx, 0, w.cz):
        M.zone(k, -a, -.2, -b, a, Hc, b, True, sound='cafe' if k in ('cafe', 'restaurant', 'wine') else 'museum'); M.cflat(sbox(-a-.35, -b-.35, a+.35, b+.35), 0.); M.solid(-a, Hc, -b, a, Hc+.2, b)
        P = rooms.visitors(M, a, b, Hc, [(cx-OX, -(cy-OY), an, H[j]['w']) for j in H for _, cx, cy, an in (fp(j),)], (-6, -8)) if k == 'visitors' else getattr(rooms, k)(M, a, b, Hc); ids = [M.node(x, 0, z) for x, z in P]
        for n in range(len(P)):                                                                 # link neighbours that see each other without furniture between
            for m in range(n):
                p, q = P[n], P[m]
                if math.dist(p, q) < 6.2 and M.free(p, q): M.links.append([ids[m], ids[n]])
    M.group(g)
    for n in s['od']:
        _, d, u, wd, hd = s['doors'][n]; wx, wz, yaw, hl = w.wall(d)
        with M.push(wx, 0, wz, yaw):
            M.spot('door', u, 0, .1, 0, shop=k); q = [M.pt((u, 0, z)) for z in (-.9, .5)]; far = 3.2 if not s.get('portico') else 4.6; e = M.pt((u, 0, far)); gy = M.gy(e[0], e[2]); a0 = len(M.nodes); M.nodes += [[round(v, 2) for v in q[0]], [round(v, 2) for v in q[1]], [round(e[0], 2), round(gy, 2), round(e[2], 2)]]; M.links += [[a0, a0+1], [a0+1, a0+2]]; j = min(ids, key=lambda j: math.dist(M.nodes[j], q[0])); M.links.append([j, a0]); M.meta.setdefault('entries', []).append(dict(shop=k, node=a0+2)); y, z = (hd+.12, 1.25) if i == 1715 else (hd+.62 if hd < 2.8 else hd+.72, 0.); rooms.sign(M, k, u, y, z+.075, 2.0, .46); M.box('plain', u-1.03, y-.26, z, u+1.03, y+.26, z+.06, lin(rooms.SHOPS[k][3]), 1, 'xXyYzZ')      # at the front edge of the small roof, otherwise on the wall
def parapet(M, w, hl, g, stone, tier):
    """gable wall that rises above the tiles, with coping and kneelers"""
    q = .34; y0 = w.h; pts = [(-hl-.10, y0+q-.10), (-.35, y0+g+q), (.35, y0+g+q), (hl+.10, y0+q-.10)]; c = sh(stone, 1.02)
    for (a, b), (u, v) in zip(pts, pts[1:]):
        M.quad('world', (a, b+.09, .07), (u, v+.09, .07), (u, v+.09, -.32), (a, b+.09, -.32), c, PL); M.quad('world', (a, b, .07), (u, v, .07), (u, v+.09, .07), (a, b+.09, .07), sh(c, .95), PL); M.quad('world', (a, b, 0), (u, v, 0), (u, v, .07), (a, b, .07), sh(c, .7), PL); M.quad('world', (u, v+.09, -.32), (a, b+.09, -.32), (a, b-.55, -.30), (u, v-.55, -.30), sh(c, .85), PL)
    for s in (-1, 1): M.box('world', s*hl-.26 if s > 0 else -hl-.14, y0-.30, -.30, s*hl+.14 if s > 0 else -hl+.26, y0+q+.02, .09, c, PL); M.box('world', s*hl-.32 if s > 0 else -hl-.20, y0+q+.02, -.36, s*hl+.20 if s > 0 else -hl+.32, y0+q+.12, .15, sh(c, 1.03), PL)
def wing_roof(M, w, s, tint, stone, tier):
    col = lin('#8f9698') if s.get('pav') or s.get('office') else TILE; low = min(side_floor(w, d) for d in 'SENW')
    if w.roof in ('gable', 'hip'):
        L, R = ('hip', 'hip') if w.roof == 'hip' else (w.L, w.R); zrot = w.ax == 'z'
        with M.push(w.cx, 0, w.cz, math.pi/2 if zrot else 0):
            a, b = (w.b, w.a) if zrot else (w.a, w.b); hall = s.get('hall'); kw = dict(ov=.34 if hall else .5, down=((-1, 1), (-1, 1)) if tier == 0 else ((1,), (1,)))
            if s.get('pav') or s.get('office'): metal_roof(M, a, b, w.h, w.p, L, R)
            else: roof(M, a, b, w.h, w.p, L, R, ext=w.k.get('ext', (0, 0)), tier=tier, yg=low, **kw)
    elif w.roof == 'shed':
        D = w.k['D']; yaw = SIDE[D]; a, b = (w.a, w.b) if D in 'NS' else (w.b, w.a)
        with M.push(w.cx, 0, w.cz, yaw): shed(M, a, b, w.h, w.h+2*b*w.p, tier=tier, yg=low, down=(1,) if tier else (-1, 1))
    else: flat_roof(M, w, s, tint, stone, tier)
def flat_roof(M, w, s, tint, stone, tier):
    y = w.h; k = w.k.get('bal'); M.flat('world', sbox(w.x0, w.z0, w.x1, w.z1), y+.02, lin('#e9e2d2'), 13 if k else 10); M.cflat(sbox(w.x0, w.z0, w.x1, w.z1), y+.02)
    for d in 'SENW':
        wx, wz, yaw, hl = w.wall(d)
        with M.push(wx, 0, wz, yaw):
            cov = covers(s['w'], w, d); st = sbox(-hl, y-.05, hl, y+.05); st = st.difference(cov) if cov else st
            for u0, u1 in pieces(st):
                a = .10 if abs(u0+hl) < .01 else 0; b = .10 if abs(u1-hl) < .01 else 0; M.box('world', u0-a, y-.16, -.02, u1+b, y+.03, .10, sh(stone, 1.0), PL, 'xXyYZ')
                if k: sh_.rail(M, u0+.0, u1-.0, -.14, y+.03, .92, k, stone if k == 'stone' else IRON if k == 'iron' else WOOD, tier); [M.box('world', u-.16, y+.03, -.30, u+.16, y+1.02, .02, stone, PL) for u in (u0+.15, u1-.15)] if k == 'stone' else [M.box('world', u-.06, y+.03, -.20, u+.06, y+1.02, -.08, WOOD, VN) for u in (u0+.06, u1-.06)] if k == 'wood' else None; M.solid(u0, y, -.3, u1, y+1.0, 0)
                else: M.box('world', u0, y+.03, -.20, u1, y+.42, 0, tint, PL, 'xXzZ'); M.box('world', u0-a*.5, y+.42, -.24, u1+b*.5, y+.50, .05, sh(stone, 1.03), PL)
    if s.get('ac') and not k or s.get('ac') == 2:
        for j in range(3): x = w.x0+(w.x1-w.x0)*(.25+.25*j); z = w.cz+(-1)**j*w.b*.4; M.box('world', x-.6, y+.12, z-.45, x+.6, y+1.1, z+.45, lin('#cfd2d0'), CO, 'xXYzZ'); M.cyl('plain', x, y+1.1, z, .36, .06, 10, IRON, 1)
def metal_roof(M, a, b, y, p, L, R):
    """standing seam zinc roof"""
    ov = .35; B = b+ov; ye = y-ov*p; yr = y+b*p; c = lin('#8e9799'); xe = a+ov; xr = xe-B if L == 'hip' else xe
    for f in (0, 1):
        with M.push(yaw=math.pi*f):
            M.quad('plain', (-xe, ye, B), (xe, ye, B), (xr, yr, 0), (-xr, yr, 0), c, 1); M.quad('plain', (-xe, ye-.12, B), (xe, ye-.12, B), (xe, ye, B), (-xe, ye, B), sh(c, .8), 1); M.quad('world', (-xr, yr-.12, 0), (xr, yr-.12, 0), (xe, ye-.12, B), (-xe, ye-.12, B), LWHITE, PL); n = int(2*xe/.6)
            for i in range(1, n):
                x = -xe+2*xe*i/n; t = 1 if abs(x) <= xr else max(0, (xe-abs(x))/max(1e-6, xe-xr)); z1 = B*(1-t); y1 = ye+(yr-ye)*t; M.quad('plain', (x-.015, ye+.045, B), (x+.015, ye+.045, B), (x+.015, y1+.045, z1), (x-.015, y1+.045, z1), sh(c, 1.1), 1); M.quad('plain', (x+.015, ye, B), (x+.015, y1, z1), (x+.015, y1+.045, z1), (x+.015, ye+.045, B), sh(c, .7), 1); M.quad('plain', (x-.015, ye+.045, B), (x-.015, y1+.045, z1), (x-.015, y1, z1), (x-.015, ye, B), sh(c, .7), 1)
            if L == 'hip': M.poly3('plain', [(xe, ye, B), (xe, ye, -B), (xr, yr, 0)], c, 1); M.quad('plain', (xe, ye-.12, B), (xe, ye-.12, -B), (xe, ye, -B), (xe, ye, B), sh(c, .8), 1)
            M.cface([(-xe, ye, B), (xe, ye, B), (xr, yr, 0), (-xr, yr, 0)])
def hall_side(M, w, d, hl, vis, holes, st, tier):
    """community hall: buttresses and tall round-headed windows"""
    if d in 'EW':
        n = 5; t = 2*hl/n
        for i in range(n+1):
            u = -hl+i*t; u = min(max(u, -hl+.25), hl-.25); M.box('world', u-.25, -.9, 0, u+.25, 4.2, .28, sh(st['stone'], .98), PL, 'xXZ'); M.quad('world', (u-.25, 4.2, .28), (u+.25, 4.2, .28), (u+.25, 4.75, .0), (u-.25, 4.75, .0), sh(st['stone'], 1.05), PL); [M.poly3('world', q if s > 0 else q[::-1], sh(st['stone'], .9), PL) for s in (1, -1) for q in ([(u+s*.25, 4.2, .28), (u+s*.25, 4.2, 0), (u+s*.25, 4.75, 0)],)]
        for i in range(n): holes.append(sh_.window(M, -hl+(i+.5)*t, 1.15, 1.35, 3.3, dict(st, k='round', so='none', sur='band', div=(2, 5), fr=LWHITE), tier))
    else:
        for u in (-3.1, 3.1): holes.append(sh_.window(M, u, 1.15, 1.1, 2.9, dict(st, k='round', so='none', sur='band', div=(2, 4)), tier))
        c = Point(0, 5.9).buffer(.85, 6 if tier else 8); holes.append(c); sh_.reveal(M, c, .22, st['stone']); b = c.bounds; sh_.pane(M, *b, -.2); M.wallpoly('world', c.buffer(.22, 6).difference(c), st['stone'], PL, .03)
        for k in range(4): a = math.pi*k/4; M.tube('plain', (-.85*math.cos(a), 5.9-.85*math.sin(a), -.15), (.85*math.cos(a), 5.9+.85*math.sin(a), -.15), .022, LWHITE, 0, 4)
        c = Point(0, 5.9).buffer(.30, 4); M.wallpoly('plain', c.difference(c.buffer(-.05)), LWHITE, 0, -.12)
def pavilion_side(M, w, d, hl, vis, doors, st):
    """glass garden pavilion"""
    n = max(1, round(2*hl/1.5)); out = []; c = lin('#3a3f40')
    for i in range(n):
        u0, u1 = -hl+2*hl*i/n+.05, -hl+2*hl*(i+1)/n-.05
        if any(u0 < D[2]+D[3]/2+.1 and u1 > D[2]-D[3]/2-.1 for D in doors): continue
        p = sbox(u0, .25, u1, 2.9); out.append(p); sh_.pane(M, u0, .25, u1, 2.9, -.10); sh_.reveal(M, p, .10, c); M.wallpoly('plain', p.difference(p.buffer(-.05, join_style=2)), c, 1, -.03)
    return out
def extras(i, s, WS, tier, tint, stone):
    w0 = WS[0]
    def plane(w, x, z):                                                              # height of the roof surface over a point of a wing
        return w.h+(w.b-abs(z-w.cz) if w.ax == 'x' else w.a-abs(x-w.cx))*w.p
    for n, (x, v) in enumerate(s.get('chim', [])):
        z = -v; w = min((w for w in WS if w.roof in ('gable', 'hip')), key=lambda w: max(abs(x-w.cx)-w.a, 0)+max(abs(z-w.cz)-w.b, 0)); y = plane(w, x, z); r = max(plane(w, w.cx, w.cz), y); chimney(M, x, z, y-.7, max(y+1.0, r+.35 if abs(y-r) < 1.6 else y+1.15), kind='brick' if (i+n) % 3 == 0 else 'plaster', col=sh(tint, 1.0), pots=1+(i+n) % 2, tier=tier)
    for k, x, v in s.get('sky', []):
        w = WS[k]; z = -v; ax = w.ax; sg = (1 if z > w.cz else -1) if ax == 'x' else (1 if x > w.cx else -1); yaw = {('x', 1): 0, ('x', -1): math.pi, ('z', 1): math.pi/2, ('z', -1): -math.pi/2}[(ax, sg)]
        with M.push(x, plane(w, x, z)+.07, z, yaw): p = w.p; f = lambda u, t, h=0: (u, -t*p+h, t); M.quad('plain', f(-.42, .5), f(.42, .5), f(.42, -.5), f(-.42, -.5), IRON, 1); M.quad('plain', f(-.34, .42, .03), f(.34, .42, .03), f(.34, -.42, .03), f(-.34, -.42, .03), lin('#5d7080'), 4)
    for k, x, v in s.get('vent', []):                                                   # small ridge ventilators of the old winery
        w = WS[k]; z = -v; y = plane(w, w.cx, 0); M.box('world', w.cx-.32, y-.45, z-.9, w.cx+.32, y+.28, z+.9, LWHITE, PL, 'xXzZ'); [M.quad('plain', (w.cx+sg*.33, y-.12+j*.1, z+.8*sg), (w.cx+sg*.33, y-.12+j*.1, z-.8*sg), (w.cx+sg*.28, y-.03+j*.1, z-.8*sg), (w.cx+sg*.28, y-.03+j*.1, z+.8*sg), WOOD2, 0) for sg in (1, -1) for j in range(4)]
        with M.push(w.cx, y+.28, z, math.pi/2): a, b, e = .9, .32, .14; [M.quad('world', *[(sx*u, v_, sx*q_) for u, v_, q_ in ((-a-e, -.08, b+e), (a+e, -.08, b+e), (a+e, .22, 0), (-a-e, .22, 0))], TILE, PL) for sx in (1, -1)]; [M.poly3('world', [(sx*(a), 0, sx*b), (sx*a, 0, -sx*b), (sx*a, .2, 0)], LWHITE, PL) for sx in (1, -1)]
    for D in s.get('doors', []):                                                         # steps down to the real ground
        k, d, u, wd, hd = D; w = WS[k]; wx, wz, yaw, hl = w.wall(d); has = [q for q in s.get('portico', [])+s.get('bal', []) if q[0] == k and q[1] == d and q[2] < u < q[3]]
        with M.push(wx, 0, wz, yaw):
            if has: continue
            g = ground(u, 1.2); H = -g; pl = .95 if H > .5 else .5
            if H < .05: continue
            n = max(1, math.ceil(H/.175)); M.box('world', u-wd/2-.35, g-.4, 0, u+wd/2+.35, 0, pl, STONE2, LS, 'xXYZ'); M.cface([(u-wd/2-.35, 0, -.3), (u-wd/2-.35, 0, pl), (u+wd/2+.35, 0, pl), (u+wd/2+.35, 0, -.3)]); g2 = ground(u, pl+n*.3); H = -g2; n = max(1, math.ceil(H/.175)-1); steps(M, u, wd+.5, n, H/(n+1), .30, STONE2, cheeks=n > 2, rail=(-1, 1) if n > 4 else None, tier=0 if tier == 0 else 1, z0=pl); M.cface([(u-wd/2-.3, -n*H/(n+1), pl+n*.3), (u-wd/2-.3, -H-.05, pl+n*.3+.5), (u+wd/2+.3, -H-.05, pl+n*.3+.5), (u+wd/2+.3, -n*H/(n+1), pl+n*.3)])
            if i % 2 == 0 and not s.get('plain') and not s.get('pav') and not s.get('hall') and hd < 2.75 or i in (1715,): canopy(M, u, hd+.35, wd+.9, 1.1, tier)
    for q in s.get('bal', []): balcony(M, WS[q[0]], q, tint, stone, tier, i)
    for q in s.get('portico', []): portico(M, WS[q[0]], q, tint, stone, tier)
    for q in s.get('perg', []): pergola_on(M, WS[q[0]], q, tier)
def canopy(M, x, y, w, d, tier):
    """little tiled roof on timber brackets over a door"""
    with M.push(x, y, d/2, 0): sh_.shed(M, w/2, d/2, .0, .0+d*.45, ov=.12, tier=max(tier, 0), gut=None, oe=.08, raft=False)
    for s in (-1, 1): u = x+s*(w/2-.12); M.box('world', u-.045, y-.75, .0, u+.045, y+.2, .09, WOOD2, VN, 'xXyZ'); M.tube('world', (u, y-.62, .06), (u, y-.05, d-.12), .045, WOOD2, VN, 4); M.box('world', u-.04, y-.09, .0, u+.04, y+.0, d-.03, WOOD2, VN, 'xXyZ')
def balcony(M, w, q, tint, stone, tier, i):
    """two-storey timber veranda in front of a door"""
    k, d, u0, u1, dep = q; wx, wz, yaw, hl = w.wall(d); H = w.h/w.fl if w.fl > 1 else w.h; c = [WOOD, (2.6, 2.7, 3.2), WOOD2][i % 3]
    with M.push(wx, 0, wz, yaw):
        g = min(ground(u, dep) for u in (u0, u1))-.35; M.box('world', u0, g, 0, u1, -.0, dep, STONE2, ST, 'xXZ'); M.quad('world', (u0, 0, dep), (u1, 0, dep), (u1, 0, 0), (u0, 0, 0), STONE2, 24); n = max(2, round((u1-u0)/2.1)+1); X = [u0+.1+(u1-u0-.2)*j/(n-1) for j in range(n)]; z = dep-.12
        for j, x in enumerate(X): post(M, x, z, 0, H-.1, .15, c, (j > 0, j < n-1), tier); post(M, x, z, H+.12, 2*H-.35, .13, c, (j > 0, j < n-1), tier) if w.fl > 1 else None
        M.box('world', u0, H-.16, 0, u1, H+.02, dep, sh(c, .9), VN); M.quad('world', (u0, H+.04, dep), (u1, H+.04, dep), (u1, H+.04, 0), (u0, H+.04, 0), lin('#b39a7a'), DK)
        m = n//2; gap = (X[m-1], X[m]) if n > 2 else None
        if w.fl > 1:
            sh_.rail(M, u0+.1, u1-.1, z, H+.04, .98, 'wood', c, tier); [(M.push(x, 0, dep/2, s*math.pi/2), sh_.rail(M, -dep/2+.1, dep/2-.05, 0, H+.04, .98, 'wood', c, tier), M.pop()) for x, s in ((u0+.1, -1), (u1-.1, 1))]
            with M.push((u0+u1)/2, 2*H-.3, dep/2): sh_.shed(M, (u1-u0)/2, dep/2, 0, dep*.22, ov=.3, tier=tier, gut=None, raft=False)
        else:
            with M.push((u0+u1)/2, H-.0, dep/2): sh_.shed(M, (u1-u0)/2, dep/2, 0, dep*.3, ov=.3, tier=tier, gut=None, raft=False)
        for a, b in zip(X, X[1:]):
            if n > 2 and (a, b) == gap or n == 2: continue
            sh_.rail(M, a+.08, b-.08, z, 0, .9, 'wood', c, tier)
        x = (X[m-1]+X[m])/2 if n > 2 else (u0+u1)/2; wd = min(1.5, X[m]-X[m-1]-.2) if n > 2 else 1.4; gg = ground(x, dep+.8); nn = max(1, math.ceil(-gg/.175)-1); steps(M, x, wd, nn, -gg/(nn+1), .30, STONE2, cheeks=nn > 2, tier=1, z0=dep); M.cface([(u0, 0, -.3), (u0, 0, dep), (u1, 0, dep), (u1, 0, -.3)]); M.cface([(u0, g, dep), (u1, g, dep), (u1, 0, dep), (u0, 0, dep)]); [M.solid(x-.09, 0, z-.09, x+.09, 2.6, z+.09) for x in X]; [M.cface([(x, g, 0), (x, g, dep), (x, 0, dep), (x, 0, 0)]) for x in (u0, u1)]
def portico(M, w, q, tint, stone, tier):
    """stone porch with columns, flat roof and balustrade"""
    k, d, u0, u1, dep = q; wx, wz, yaw, hl = w.wall(d); H = w.h/w.fl if w.fl > 1 else w.h-.4
    with M.push(wx, 0, wz, yaw):
        g = min(ground(u, dep) for u in (u0, u1))-.35; M.box('world', u0, g, 0, u1, 0, dep, STONE2, ST, 'xXZ'); M.quad('world', (u0, 0, dep), (u1, 0, dep), (u1, 0, 0), (u0, 0, 0), lin('#f4ead8'), 24); M.box('world', u0-.1, H-.34, 0, u1+.1, H-.05, dep+.1, stone, PL, 'xXyZ'); M.box('world', u0-.2, H-.05, 0, u1+.2, H+.06, dep+.2, sh(stone, 1.04), PL); n = 3 if u1-u0 < 5 else 4; X = [u0+.24+(u1-u0-.48)*j/(n-1) for j in range(n)]; z = dep-.24
        for x in X: M.box('world', x-.24, 0, z-.24, x+.24, .16, z+.24, stone, PL, 'xXYzZ'); M.lathe('world', x, .16, z, [(.21, 0), (.20, .06), (.165, .10), (.175, (H-.7)*.35), (.145, H-.76), (.18, H-.72), (.19, H-.64)], 10 if tier == 0 else 7, stone, PL, cap=False); M.box('world', x-.22, H-.5, z-.22, x+.22, H-.34, z+.22, stone, PL, 'xXyzZ'); M.solid(x-.18, 0, z-.18, x+.18, H-.3, z+.18)
        sh_.rail(M, u0+.05, u1-.05, dep-.02, H+.06, .85, 'stone', stone, tier); [(M.push(x, 0, dep/2, s*math.pi/2), sh_.rail(M, -dep/2+.1, dep/2-.05, 0, H+.06, .85, 'stone', stone, tier), M.pop()) for x, s in ((u0+.05, -1), (u1-.05, 1))]
        for x in (u0+.05, u1-.05): M.box('world', x-.17, H+.06, dep-.19, x+.17, H+1.0, dep+.15, stone, PL); M.lathe('world', x, H+1.0, dep-.02, [(.10, 0), (.16, .10), (.15, .20), (.04, .30)], 8, stone, PL, cap=False)
        m = n//2-(1 if n == 4 else 0); x = (X[m]+X[m+1])/2 if n == 4 else X[1]; full = n == 3; x = (u0+u1)/2; gg = ground(x, dep+.9); nn = max(1, math.ceil(-gg/.175)-1); wd = 1.9 if n == 4 else u1-u0-.6; steps(M, x, wd, nn, -gg/(nn+1), .30, STONE2, cheeks=nn > 1, tier=1, z0=dep); M.cface([(u0, 0, -.3), (u0, 0, dep), (u1, 0, dep), (u1, 0, -.3)]); M.cface([(u0, g, dep), (x-wd/2, g, dep), (x-wd/2, 0, dep), (u0, 0, dep)]); M.cface([(x+wd/2, g, dep), (u1, g, dep), (u1, 0, dep), (x+wd/2, 0, dep)])
def pergola_on(M, w, q, tier):
    """timber pergola standing against a wall, with climbing leaves"""
    k, d, u0, u1, dep = q; wx, wz, yaw, hl = w.wall(d)
    with M.push(wx, 0, wz, yaw):
        n = max(2, round((u1-u0)/2.4)+1); H = 2.55
        for j in range(n): x = u0+(u1-u0)*j/(n-1); g = ground(x, dep); post(M, x, dep, g-.1, H, .12, WOOD, (0, 0), 1, cap=False); M.box('world', x-.05, H, 0, x+.05, H+.16, dep+.35, WOOD, VN); M.solid(x-.07, g, dep-.07, x+.07, H, dep+.07)
        M.box('world', u0-.3, H-.02, dep-.06, u1+.3, H+.14, dep+.06, WOOD, VN); m = round(dep/.42)
        for j in range(m): z = .2+(dep-.1)*j/(m-1); M.box('world', u0-.3, H+.16, z-.03, u1+.3, H+.24, z+.03, sh(WOOD, 1.1), VN, 'xXyYZz' if tier == 0 else 'yYZ')
def far_house(i, s):
    """the same house for the skyline and for people far away: painted walls, plain roofs"""
    p, cx, cy, a = fp(i); q = list(p.exterior.coords)[:-1]; y0 = max(T(*c) for c in q)+M.lift+s['F']; c_ = cell(cx, cy); M.group('far_'+c_, near=LIMIT[c_[1]]); tint = s['tint']; tile = 37 if s.get('sc') in (GREEN, GREEN2, OLIVE) else 36; tc = sh(TILE, .74)
    with M.push(cx-OX, y0-OZ, -(cy-OY), a):
        for k, w in enumerate(s['w']):
            for d in 'SENW':
                wx, wz, yaw, hl = w.wall(d); low = side_floor(w, d)-.35; g, gk = w.gable(d); h = w.h+(2*(w.b if w.k.get('D') in ('N', 'S') else w.a)*w.p if w.roof == 'shed' and d == {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}[w.k['D']] else 0)
                with M.push(wx, 0, wz, yaw):
                    M.quad('world', (-hl, low, 0), (hl, low, 0), (hl, .06, 0), (-hl, .06, 0), sh(STONE, .8), PL)
                    if s.get('wl') == ST or 2*hl < 2.6 or w.h < 2.6: M.quad('world', (-hl, .06, 0), (hl, .06, 0), (hl, h, 0), (-hl, h, 0), sh(tint, .92), s.get('wl', PL))
                    else: n = max(1, round(2*hl/3.2)); o = (i*7+k*3) % 50; M.quad('facade', (-hl, .06, 0), (hl, .06, 0), (hl, h, 0), (-hl, h, 0), sh(tint, .95), tile if s.get('sc') else 24, None, [(o, 1), (o+n, 1), (o+n, 1+w.fl), (o, 1+w.fl)])
                    if s.get('wl') == ST and 2*hl > 2.6: n = max(1, int((2*hl-1)/2.75)); [M.quad('plain', (u-.5, y+.9, .02), (u+.5, y+.9, .02), (u+.5, y+2.5, .02), (u-.5, y+2.5, .02), lin('#3f4446'), 1) for f in range(w.fl) for y in (f*w.h/w.fl,) for u in (-hl+2*hl*(b+.5)/n for b in range(n))]
                    if g: M.poly3('world', [(-hl, w.h, 0), (hl, w.h, 0), (0, w.h+g, 0)] if gk != 'half' else [(-hl, w.h, 0), (hl, w.h, 0), (hl*.48, w.h+g*.52, 0), (-hl*.48, w.h+g*.52, 0)], sh(tint, .92), s.get('wl', PL))
            if w.roof in ('gable', 'hip'):
                zr = w.ax == 'z'; aa, bb = (w.b, w.a) if zr else (w.a, w.b); L, R = ('hip', 'hip') if w.roof == 'hip' else (w.L, w.R); e = .45; B = bb+e; ye = w.h-e*w.p; yr = w.h+bb*w.p; X = [aa+.4-(B*.96 if k_ == 'hip' else 0) for k_ in (L, R)]; X = [max(x, .1-min(X)) for x in X]; col = tc if not (s.get('pav') or s.get('office')) else lin('#8f9698')
                with M.push(w.cx, 0, w.cz, math.pi/2 if zr else 0):
                    for s_ in (1, -1): l, r = (X[0], X[1]) if s_ > 0 else (X[1], X[0]); M.quad('world', *[(s_*u, v, s_*t) for u, v, t in ((-aa-.4, ye, B), (aa+.4, ye, B), (r, yr, 0), (-l, yr, 0))], col, PL); (R if s_ > 0 else L) == 'hip' and M.poly3('world', [(s_*(aa+.4), ye, s_*B), (s_*(aa+.4), ye, -s_*B), (s_*r, yr, 0)], sh(col, .95), PL)
            elif w.roof == 'shed':
                D = w.k['D']; aa, bb = (w.a, w.b) if D in 'NS' else (w.b, w.a)
                with M.push(w.cx, 0, w.cz, SIDE[D]): M.quad('world', (-aa-.2, w.h-.3*w.p, bb+.3), (aa+.2, w.h-.3*w.p, bb+.3), (aa+.2, w.h+2*bb*w.p, -bb), (-aa-.2, w.h+2*bb*w.p, -bb), tc, PL)
            else: M.flat('world', sbox(w.x0, w.z0, w.x1, w.z1), w.h+.4, lin('#e9e2d2'), PL)
        for x, v in s.get('chim', []): M.box('world', x-.3, w.h+.2, -v-.3, x+.3, max(w_.h+(min(w_.a, w_.b))*w_.p for w_ in s['w'] if w_.roof in ('gable', 'hip'))+.5, -v+.3, sh(tint, .9), PL, 'xXYzZ')
def ruin():
    """roofless concrete shell in the garden, kept as a monument"""
    if 66442 not in RAW: return
    p, cx, cy, a = fp(66442); M.replaces.append(66442); q = affinity.rotate(affinity.translate(p, -cx, -cy), -math.degrees(a), origin=(0, 0)); x0, y0, x1, y1 = q.bounds; g = max(T(*c) for c in p.exterior.coords)+M.lift; M.group('near_es'); c = lin('#cfcac0'); t = .22; h = 2.7
    with M.push(cx-OX, g-OZ, -(cy-OY), a):
        r = sbox(x0, -y1, x1, -y0); xm = x0+(x1-x0)*.56; zm = -y1+(y1-y0)*.55; W = r.difference(r.buffer(-t, join_style=2)).union(sbox(xm, -y1, xm+t, -y0)).union(sbox(x0, zm, xm, zm+t)); W = W.difference(unary_union([sbox(x0+1.6, -y0-.5, x0+2.7, -y0+.1), sbox(xm-1.4, zm-.1, xm-.4, zm+t+.1), sbox(xm-.1, -y1+1.1, xm+t+.1, -y1+2.1)])); M.prism('world', W, -.4, h, c, CO, ctop=sh(c, 1.1)); M.flat('world', r.buffer(-.05), .03, lin('#b9b2a4'), CO); M.poly3('world', [(x1-.3, h, -y1+.3), (xm+.4, h, -y1+.3), (x1-.3, h, -y0-.6)], sh(c, .9), CO); M.poly3('world', [(x1-.3, h-.14, -y0-.6), (xm+.4, h-.14, -y1+.3), (x1-.3, h-.14, -y1+.3)], sh(c, .5), CO)
        for b in polys(W.buffer(0)): [M.solid(u0, -.4, v0, u1, h, v1) for u0, v0, u1, v1 in ((x0, -y1, x1, -y1+t), (x0, -y1, x0+t, -y0), (x1-t, -y1, x1, -y0), (x0+2.7, -y0-t, x1, -y0), (x0, -y0-t, x0+1.6, -y0), (xm, -y1+2.1, xm+t, -y0), (x0, zm, xm-1.4, zm+t))]; 
INFO = {}
def build(ids=None):
    for i, s in H.items():
        if ids and i not in ids: continue
        INFO[i] = house(i, s); far_house(i, s)
    if ids: return
    ruin()
    trees = [(x, y, .25+.16*k) for x, y, _, k in json.load(open(os.path.join(HERE, 'sarona_trees.json')))]
    sarona_garden.garden(M, OX, OY, unary_union([RAW[i]['g'] for i in [*H, 66442, 5632] if i in RAW]), trees)
if __name__ == '__main__':
    only = [int(a) for a in sys.argv[1:] if a.isdigit()]; build(only or None); c = {}
    for (g, k), b in M.parts.items(): c[g] = c.get(g, 0)+len(b.I)//3
    print(c); print({k: v for k, v in c.items()}); M.write(); index_add('sarona'); print('%.1f s' % (time.time()-_t0))
