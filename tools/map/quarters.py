#!/usr/bin/env python3
"""Cuts the finished region packs into quarters of 256 m, the pieces that the game loads and frees round the player. Last step of every map build.
usage: quarters.py [i_j ...]      reads tools/map/regions.json, writes into game/assets/city/: base.pack.json, biz.json, map.webp, far.webp, q/b*.pack.json (2 x 2 quarters in one file), q/m*.json (4 x 4 pieces of the large map)
Files, buffers and rules: docs/handover/quarters.md. Needs numpy, pillow, shapely."""
import base64, collections, glob, io, json, math, os, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
import shapely
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../..')); OUT = os.path.join(ROOT, 'game/assets/city/'); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools/publish')]
from pack import read_pack, write_pack
import region, squeeze
from yards import stays
Q = 256; RP = 4                                                     # side of a quarter; pixels per metre of the raster that answers "what lies here"
HOUSES, PROPS, PARK, FENCES = 20000, 1000000, 400000, 100000        # numbers per region: house = region*HOUSES+index and so on; they seed every random look, so they never change
ROAD, OFF = {0, 1}, {0, 1, 32, 255}
def key(x, y): return math.floor(x/Q), math.floor(y/Q)
def hash2(a, b=0):
    """hash() of core/util.js"""
    M = 0xffffffff; h = (int(a)*374761393+int(b)*668265263) & M; h = ((h ^ (h >> 13))*1274126177) & M; return (h ^ (h >> 16))/4294967296

class Links:
    """the street graph as far as the ground needs it: level of the nearest lane, paint of the kerbs (levelAt and kerbPaint of world/graph.js)"""
    def __init__(self, m, b):
        self.L = []; self.cell = {}; self.near = {}; ip = io = 0; lp = b['lp'].reshape(-1, 3).astype(float)
        for k, r in enumerate(b['lm'].reshape(-1, 15).astype(float).tolist()):
            a, bb, np_, no, tw, cls, nm, v, w, mid, ln, sig, ph, stop, nc = r; P = lp[ip:ip+int(np_)]; ip += int(np_); S = np.concatenate([[0], np.cumsum(np.hypot(P[1:, 0]-P[:-1, 0], P[1:, 1]-P[:-1, 1]))]); lanes = int(no); off = b['lo'][io:io+lanes].astype(float).tolist(); io += lanes
            self.L.append(dict(id=k, P=P, S=S, len=float(S[-1]), low=bool((P[:, 2] < -.3).any()), cls=m['classes'][int(cls)], w=w, mid=mid, sig=int(sig), stop=stop, lanes=lanes, off=off, two=bool(tw)))
            for i in range(len(P)-1):
                n = math.ceil((S[i+1]-S[i])/16)+1
                for q in range(n+1): x, y = P[i, :2]+(P[i+1, :2]-P[i, :2])*q/n; self.cell.setdefault((math.floor(x/32), math.floor(-y/32)), {})[k] = 1
    def cand(self, x, y):
        c = (math.floor(x/32), math.floor(-y/32))
        if c not in self.near:
            ids = list(dict.fromkeys(k for a in (-1, 0, 1) for d in (-1, 0, 1) for k in self.cell.get((c[0]+a, c[1]+d), ()))); A = [self.L[k] for k in ids]; cat = lambda f: np.concatenate([f(l) for l in A])
            self.near[c] = dict(ids=ids, p=cat(lambda l: l['P'][:-1, :2]), q=cat(lambda l: l['P'][1:, :2]), s=cat(lambda l: l['S'][:-1]), r=cat(lambda l: l['P'][:-1, 2]), r1=cat(lambda l: l['P'][1:, 2]), at=np.cumsum([0]+[len(l['P'])-1 for l in A]).tolist()) if ids else None
        return self.near[c]
    def project(self, x, y):
        """for every link near by: link, distance, place along it, offset to the right, level"""
        N = self.cand(x, y)
        if not N: return
        d = N['q']-N['p']; L = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6); u = d/L[:, None]; v = np.array([x, y])-N['p']; t = np.clip((v*u).sum(1), 0, L); e = v-u*t[:, None]; q = (e*e).sum(1)
        for j, k in enumerate(N['ids']):
            a, b = N['at'][j], N['at'][j+1]
            if a < b: i = a+int(np.argmin(q[a:b])); yield self.L[k], math.sqrt(q[i]), float(N['s'][i]+t[i]), float(e[i, 0]*u[i, 1]-e[i, 1]*u[i, 0]), float(N['r'][i]+(N['r1'][i]-N['r'][i])*t[i]/L[i]), u[i]
    def level(self, x, y, D=None):
        """height above the ground of the street at a point; D = direction of travel: a line of the motorway under a bridge does not climb on the bridge"""
        best, r = 1e9, 0.
        for l, d, s, o, rel, u in self.project(x, y):
            e = abs(o-l['mid'])-l['w']/2-(.3 if l['low'] else 0)+(12 if D is not None and abs(u[0]*D[0]+u[1]*D[1]) < .8 else 0)
            if e < best: best, r = e, rel
        return r
    def paint(self, x, y):
        k, bd = 0, 1e9
        for l, d, s, o, rel, _ in self.project(x, y):
            if d < bd and d < 22: bd = d; c = l['cls']; k = (2 if hash2(l['id'], 5) < .7 else 0) if c in ('primary', 'secondary') else (2 if hash2(l['id'], 7) < .6 else 0) if s < 18 or s > l['len']-18 else (1 if hash2(l['id'], 9) < .72 else 0) if c in ('residential', 'tertiary', 'unclassified') else 0
        return k
    @staticmethod
    def at(l, s, o):
        P, S = l['P'], l['S']; s = min(max(s, 0), l['len']); i = 0
        while i < len(S)-2 and s > S[i+1]: i += 1
        d = (S[i+1]-S[i]) or 1; t = (s-S[i])/d; dx, dy = (P[i+1, :2]-P[i, :2])/d; return P[i, 0]+(P[i+1, 0]-P[i, 0])*t+dy*o, P[i, 1]+(P[i+1, 1]-P[i, 1])*t-dx*o, math.atan2(dx, -dy)

class Region:
    def __init__(self, r):
        p = lambda n: os.path.join(ROOT, r[n]); self.id = r['id']; self.m, self.b = read_pack(p('city')); self.dm, self.d = read_pack(p('dna')); self.pl = json.load(open(p('places'))) if r.get('places') else {'kinds':[], 'list':[]}; self.ao = np.asarray(Image.open(p('ao')).convert('L')); b = self.b; org = self.org = self.m.get('org', [0, 0]); assert not (org[0] % Q or org[1] % Q), 'org must lie on a corner of a quarter'
        self.xy = lambda n: b[n].reshape(-1, 2).astype(np.float64)/20+org; self.gt = b['gt'].reshape(-1, 6).astype(int)+[org[0]//128, org[1]//128, 0, 0, 0, 0]; bn, be = b['bn'].tolist(), b['be'].tolist(); V = self.xy('bv'); self.H = []; ir = iv = 0
        for k, bm in enumerate(b['bm'].reshape(-1, 6)):
            nr = bn[ir]; ir += 1; R = []; E = []
            for _ in range(nr): c = bn[ir]; ir += 1; R.append(V[iv:iv+c]); E.append(be[iv:iv+c]); iv += c
            x0, y0 = R[0].min(0).tolist(); x1, y1 = R[0].max(0).tolist(); self.H.append(dict(k=k, R=R, E=E, bm=bm.copy(), bb=(x0, y0, x1, y1), x=(x0+x1)/2, y=(y0+y1)/2, mid=int(b['bid'][k]), no=int(b['bk'][k]) if 'bk' in b else self.id*HOUSES+k, reg=self))
        self.raster()
    def raster(self):
        """layer of the ground on a grid of 1/RP m; 255 = nothing; a street in the trench only where nothing is above it"""
        a, d = self.m['play'], self.m['data']; x0, y0, x1, y1 = self.box = [math.floor(min(a[0], d[0])/Q)*Q, math.floor(min(a[1], d[1])/Q)*Q, math.ceil(max(a[2], d[2])/Q)*Q, math.ceil(max(a[3], d[3])/Q)*Q]; S = ((x1-x0)*RP, (y1-y0)*RP); hi, lo = Image.new('L', S, 255), Image.new('L', S, 255); D = ImageDraw.Draw(hi), ImageDraw.Draw(lo); b = self.b; gv, gh, gl, gi = b['gv'].reshape(-1, 2), b['gh'], b['gl'], b['gi']
        for i, j, v0, nv, i0, ni in self.gt.tolist():
            P = (gv[v0:v0+nv].astype(float)-400)/200+[i*128-x0, j*128-y0]; P[:, 1] = (y1-y0)-P[:, 1]; P = (P*RP).round(2).tolist(); h = gh[v0:v0+nv].tolist(); l = gl[v0:v0+nv].tolist()
            for a, c, e in gi[i0:i0+ni].reshape(-1, 3).tolist():
                if l[a] != 37: D[(h[a]+h[c]+h[e])/3 < -300].polygon([*P[a], *P[c], *P[e]], fill=l[a])
        hi = np.array(hi); self.g = np.where(hi == 255, np.array(lo), hi)
    def inside(self, box, x, y): return box[0] <= x < box[2] and box[1] <= y < box[3]
def claim(RS):
    """every region forgets its ground, and the shade on it, where another one is responsible (region.owner): there the raster answers for the neighbour's streets"""
    for R in RS:
        for n, b, k in (('g', R.box, RP), ('ao', R.m['data'], .5)):
            g = getattr(R, n); X, Y = b[0]+(np.arange(g.shape[1])+.5)/k, b[3]-(np.arange(g.shape[0])+.5)/k; W = np.full(g.shape, 2 if any(O.id == 2 for O in RS) else 0, np.uint8); W[:, X < region.SEAM] = 1; c = region.PARTS[0][1]; W[np.ix_((Y > c[1]) & (Y < c[3]), X >= region.SEAM)] = 0; setattr(R, n, np.where(W == R.id, g, 255).astype(np.uint8))
class World:
    """all regions together: a thing belongs to the region that is responsible for its place"""
    def __init__(self, RS): self.RS = RS; self.by = {R.id:R for R in RS}; self.by.setdefault(2, self.by[0])
    def owner(self, x, y): return self.by[region.owner(x, y)]
    def mine(self, R, x, y): return self.owner(x, y) is R
    def surf(self, x, y):
        for R in self.RS:
            if R.inside(R.box, x, y):
                v = int(R.g[int((R.box[3]-y)*RP), int((x-R.box[0])*RP)])
                if v != 255: return v
        return 255

def kerbs(W, R, L, put):
    """each segment knows on which side the pavement lies (bit 0: turned) and its paint (bits 1-2: 1 blue-white, 2 red-white)"""
    V, o = R.xy('cv').tolist(), 0
    for n in R.b['cn'].tolist():
        P = V[o:o+n]; o += n; s = 0.; cur = None
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            ln = math.hypot(x1-x0, y1-y0); mx, my = (x0+x1)/2, (y0+y1)/2
            if ln < .02: continue
            if not W.mine(R, mx, my): cur = None; s += ln; continue
            nx, ny = (y1-y0)/ln, -(x1-x0)/ln; f = (W.surf(mx+nx*.9, my+ny*.9) not in ROAD) < (W.surf(mx-nx*.9, my-ny*.9) not in ROAD); q = key(mx, my)
            if cur is None or cur[0] != q: cur = (q, [(x0, y0)], [], s); put(q, cur)
            cur[1].append((x1, y1)); cur[2].append(int(f) | (0 if ln < 4 else L.paint(mx, my)) << 1); s += ln
def doorways():
    """nothing stands in the lane of 1.6 x 2.1 m before a door (inputs/doors*.json: house, x, y, direction to the street), as in world/dining.js"""
    C = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'inputs/doors*.json'))):
        for d in json.load(open(f)): C.setdefault((d[1]//4, d[2]//4), []).append(d[1:5])
    def free(x, y, r):
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for a, b, nx, ny in C.get((x//4+i, y//4+j), ()):
                    if -r < (x-a)*nx+(y-b)*ny < 2.1+r and abs((x-a)*ny-(y-b)*nx) < .8+r: return False
        return True
    return free
def signals(W, L):
    """traffic lights at the kerb beside the stop line: [x, y, level of the lane, yaw, 1 = on a mast over the street, link]"""
    out = []; way = doorways()
    for l in L.L:
        if l['sig'] < 0 or l['len'] < 12: continue
        wd = l['w']/2; s0 = l['stop'] or l['len']-3; free = lambda s, d: W.surf(*L.at(l, s, l['mid']+d)[:2]) not in OFF
        def kerb(side, a, b):
            for ds in (.6, -1.4, 2.6, -3.4, -5.4):
                s = s0+ds; d = a
                if s < 3 or s > l['len']: continue
                while d < b:
                    if free(s, side*d) and free(s, side*(d+.45)) and way(*L.at(l, s, l['mid']+side*(d+.4))[:2], .1): return s, l['mid']+side*(d+.4)
                    d += .3
        r = kerb(1, wd+.3, wd+8.5); multi = l['lanes'] >= 2 and l['cls'] not in ('residential', 'service'); e = kerb(-1, wd+.3, wd+3.2 if r else wd+9) if not r or multi and (not l['two'] or l['lanes'] > 2) else None
        for q, big in ((r, multi), (e, False)):
            if q: x, y, yaw = L.at(l, *q); out.append([x, y, l['P'][-1, 2], yaw+math.pi, int(big), l['id']])
    return out
LONG = dict(bikeshare=(.16, 2.3), bikerack=(.4, 1.3), shelter=(1.35, 1.85), busstop=(1.95, .7), greenbin=(1.4, .5), recycling=(1.3, .6), news=(1.08, .7), planter=(.95, .4), cage=(.95, .6), bench=(.9, .24))         # half sizes as in props.js (COL): beside and along the direction of the thing
def across(L):
    """does a long thing reach into a lane? clear.py knows only a circle round its middle: test(name, x, y, angle)"""
    P = [L.at(l, s, o)[:2] for l in L.L if l['cls'] != 'motorway' and not l['low'] for o in l['off'] for s in np.arange(.5, l['len'], 1.).tolist()]; tree = STRtree(shapely.points(np.array(P, float)))
    def test(k, x, y, a):
        if k not in LONG: return False
        v, u = LONG[k]; c, s = math.cos(a), math.sin(a); return len(tree.query(Polygon([(x+c*p-s*q, y+s*p+c*q) for p, q in ((-u, -v), (u, -v), (u, v), (-u, v))]), predicate='dwithin', distance=.95)) > 0
    return test
NOCAR = [(-1684, 1590.6), (-1494, 2031),                      # service lanes up the cliff by the marina and by the Hilton: the ground climbs 3.5 m in one go
         (-2153.6, -1300.2), (-2132.7, -1456.7), (-2130.2, -1092.7), (-1849.9, -1356.8), (-1909.4, -1150), (-1743.1, -1659.9), (-1699.3, -1578.6), (-1810.8, -275.2), (-1778.6, -363)]   # alleys of Neve Tzedek and Kerem HaTeimanim where the corner of a house stands in the lane
def lanes(W, L):
    """where the lane data does not fit the surface map the lane stays empty, nobody drives on a pavement: a bit per lane of every link"""
    out = []; road = lambda c: c < 2 or c == 35; nocar = lambda l: any(math.hypot(p[0]-x, p[1]-y) < 3.5 for x, y in NOCAR for p in (L.at(l, s, 0) for s in np.arange(0, l['len'], 2).tolist()))
    for l in L.L:
        k = 0
        if l['cls'] in ('living_street', 'service', 'residential') and nocar(l): out.append(0); continue
        for i, o in enumerate(l['off']):
            if l['low'] or l['cls'] == 'motorway' or l['len'] < 9: k |= 1 << i; continue
            S = np.arange(4, l['len']-3, 3).tolist(); a = sum(all(road(W.surf(*L.at(l, s, o+e)[:2])) for e in (-.75, 0, .75)) for s in S); k |= (not S or a/len(S) > .72) << i
        out.append(k)
    return out
def rim(W, inset=1.2, step=8.):
    """[(p, q)...] pieces of a hoarding along the edge of the ground of all regions together, so that nobody falls off the map; not in deep water, not through houses, but under those on columns (64) and where a house is only an outline (512)"""
    U = unary_union([region.ground(R.id).intersection(box(-1e5, -1e5, region.SEAM, 1e5) if R.id == 1 else box(region.SEAM, -1e5, 1e5, 1e5)) for R in W.RS]).buffer(.05).buffer(-.05-inset, join_style='mitre'); L = U.exterior; near = L.buffer(4); out = []
    H = unary_union([p for R in W.RS for h in R.H if W.mine(R, h['x'], h['y']) and not int(h['bm'][3]) & (64 | 512) for p in [Polygon(h['R'][0]).buffer(0)] if near.intersects(p)]); low = [Polygon(r) for r in W.by[0].m.get('trench') or []]; R = W.by.get(1); t = R and R.m['terrain']         # low: nothing hangs over the motorway
    def T(x, y):
        tg = R.b['tg'].reshape(t['ny'], t['nx'])/100.; tx, tf = R.b['tx'], R.b['tf']; u, v = (x-t['x0'])/t['cell'], (y-t['y0'])/t['cell']; i, j = int(u), int(v); u -= i; v -= j; k = int(tx[j*t['nx']+i]); return tg[j, i]*(1-u)*(1-v)+tg[j, i+1]*u*(1-v)+tg[j+1, i]*(1-u)*v+tg[j+1, i+1]*u*v+(tf[(k-1)*81+int(v*8)*9+int(u*8)]/100. if k else 0)
    for a, b in zip(L.coords, L.coords[1:]):
        m = int(math.dist(a, b)//step)+1
        for i in range(m):
            p, q = [tuple(a[c]+(b[c]-a[c])*f/m for c in (0, 1)) for f in (i, i+1)]; c = (p[0]+q[0])/2, (p[1]+q[1])/2
            if c[0] < region.SEAM and T(*c) < -21.6 or any(p_.contains(Point(c)) for p_ in low): continue
            g = LineString([p, q]).difference(H); out += [(s.coords[0], s.coords[-1]) for s in getattr(g, 'geoms', [g]) if s.geom_type == 'LineString' and s.length > .5]
    return out
def boxes(P, depth=0):
    """a house for the far view: upright boxes with the same area: [x, y, w, d, yaw]"""
    P = Polygon(P) if not isinstance(P, Polygon) else P; P = P if P.is_valid else P.buffer(0); P = max(P.geoms, key=lambda g: g.area) if hasattr(P, 'geoms') and len(P.geoms) else P
    if P.is_empty or P.area < 4: return []
    C = np.array(P.exterior.coords); d = C[1:]-C[:-1]; i = int(np.argmax(np.hypot(d[:, 0], d[:, 1]))); a = math.atan2(d[i, 1], d[i, 0]); c, s = math.cos(a), math.sin(a); U = C@np.array([[c, -s], [s, c]]); lo, hi = U.min(0), U.max(0); w, k = hi-lo; f = P.area/(w*k)
    if f < .74 and P.area > 120 and depth < 2:
        out = []; mid = (lo+hi)/2; cut = [[lo[0], lo[1], mid[0], hi[1]], [mid[0], lo[1], hi[0], hi[1]]] if w >= k else [[lo[0], lo[1], hi[0], mid[1]], [lo[0], mid[1], hi[0], hi[1]]]
        for q in cut: g = P.intersection(Polygon(np.array([[q[0], q[1]], [q[2], q[1]], [q[2], q[3]], [q[0], q[3]]])@np.array([[c, s], [-s, c]]))); out += [r for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 12 for r in boxes(p, depth+1)]
        if out: return out
    m = (lo+hi)/2; f = math.sqrt(f); return [[m[0]*c-m[1]*s, m[0]*s+m[1]*c, w*f, k*f, a]]
def packs():
    for f in sorted(glob.glob(OUT+'../landmarks/*.pack.json')):
        m = json.load(open(f)).get('meta') or {}
        if 'origin' in m and 'parts' in m: yield m
# ---------------------------------------------------------------- pictures: the map (its own colours) and the ground as seen from far above (colours of the materials, trees, less light in the yards)
COL = {0:(.36,.38,.41), 1:(.30,.33,.38), 2:(.80,.78,.73), 3:(.83,.80,.72), 4:(.88,.85,.77), 5:(.78,.73,.62), 6:(.50,.64,.40), 7:(.58,.62,.42), 8:(.72,.71,.68), 19:(.55,.52,.47), 25:(.74,.50,.40), 32:(.33,.52,.44), 33:(.42,.62,.42), 34:(.78,.76,.71), 36:(.50,.66,.74), 38:(.93,.86,.69), 39:(.52,.70,.79), 40:(.66,.63,.57)}
SKIN = {32:(0, 214, 108, 78), 33:(25, 255, 255, 255), 34:(8, 208, 202, 190), 7:(7, 235, 214, 186), 35:(1, 232, 228, 222), 36:(13, 60, 110, 120), 38:(5, 255, 238, 204), 39:(13, 58, 118, 132), 40:(18, 226, 216, 198)}      # as in world/ground.js: texture and tint
CROWN = {'tree':2.6}
LAMPS = dict(lamp=(23, 178), lamp2=(12, 119), lampH=(44, 201), busstop=(8, 187))     # radius and brightness on the street, as in world/nightlights.js
def lamp(A, x, y, r, c):
    r /= 2; i, j = max(0, int(x-r)), max(0, int(y-r)); W = A[j:int(y+r)+1, i:int(x+r)+1]; Y, X = np.mgrid[j:j+W.shape[0], i:i+W.shape[1]]; W += c*.5*np.clip(1-np.hypot(X+.5-x, Y+.5-y)/r, 0, 1)**1.6
def palettes():
    a = np.full((256, 3), 204, np.uint8); a[255] = (216, 211, 198); T = np.asarray(Image.open(os.path.join(ROOT, 'game/assets/tex/mat_c.webp')).convert('RGB'), np.float64)/255; w = T.shape[1]//8; b = np.full((256, 3), .5)
    for k, c in COL.items(): a[k] = [round(v*255) for v in c]
    for k in range(41): t, *c = SKIN.get(k, (k, 255, 255, 255)); b[k] = (T[t//8*w:(t//8+1)*w, t % 8*w:(t % 8+1)*w]**2.2).mean((0, 1))*np.array(c)/255*(1.4 if t < 2 else 1) if t < 32 else .4
    b[255] = b[34]; return a, b
def paste(D, S, x, y):
    """the part of S that starts at column x, row y"""
    h, w = D.shape; a, b, c, d = max(0, x), max(0, y), min(S.shape[1], x+w), min(S.shape[0], y+h)
    if a < c and b < d: s = S[b:d, a:c]; t = D[b-y:d-y, a-x:c-x]; m = s != 255; t[m] = s[m]
def mm(v): return (np.round(v.astype('f8')*1000)/1000).astype('f4') if v.dtype.kind == 'f' else v      # whole millimetres: half the size after squeezing
def one(a): p, meta, bufs = a; write_pack(p, meta, {k:mm(np.asarray(v)) for k, v in bufs.items()}); return squeeze.one(p)[2]
def shelf(n, things):
    """many small things in one file, n x n quarters each (the published page may hold 512 files): {(i, j): text of the JSON value} -> {(i, j) of the file: {"i_j": text}}"""
    S = collections.defaultdict(dict)
    for (i, j), t in sorted(things.items()): S[i//n, j//n]['%d_%d' % (i, j)] = t
    return S
def put_away(path, things): open(path, 'w').write('{'+',\n'.join('"%s":%s' % q for q in things.items())+'}')

def main(only):
    J = json.load(open(os.path.join(HERE, 'regions.json'))); RS = [Region(r) for r in J['regions']]; claim(RS); W = World(RS); gm, gb = read_pack(os.path.join(ROOT, J['graph'])) if J.get('graph') else (RS[0].m, RS[0].b); L = Links(gm, gb); over, way = across(L), doorways(); gone = {str(s) for m in packs() for s in m.get('replaces') or []}; G = collections.defaultdict(lambda: collections.defaultdict(list)); os.makedirs(OUT+'q', exist_ok=True)
    names = lambda f: list(dict.fromkeys(n for R in RS for n in f(R))); styles, eras, kinds = names(lambda R: R.m['styles']), names(lambda R: R.dm['eras']), names(lambda R: R.pl['kinds']); streets, biz, N, pics, tmp = [], [], collections.Counter(), {}, tempfile.mkdtemp()
    # bays of the shops, chosen so that every real one has a room behind it (tools/rooms/settle.mjs); houses by number
    NO = {}
    for R in RS:
        for h in R.H:
            h['biz'] = []; h['shut'] = []
            if W.mine(R, h['x'], h['y']): NO[h['no']] = h
    f = os.path.join(ROOT, J.get('fronts', 'none')); fr = json.load(open(f)) if os.path.exists(f) else None; js = lambda v: str(int(v)) if float(v).is_integer() else repr(float(v))
    if fr and fr['n'] != len(NO): print('  fronts.json was made for other houses: run node tools/rooms/settle.mjs, then this again'); fr = None
    fr = fr or {'at':{}, 'shut':[]}; aside = {a[0]:a[1:] for a in fr.get('aside', [])}     # lamps and trees that would stand in front of a door
    for no, k, a, w in fr['shut']: NO[no]['shut'].append([k, a, w])
    for no, r in fr.get('full', []): NO[no]['full'] = r             # a house that belongs to one institution, and its walls at the gate
    for no, e in fr.get('edges', []): h = NO[no]; h['E'][0] = h['E'][0].copy(); h.setdefault('gate', []).append([e, int(h['E'][0][e])]); h['E'][0][e] = 2     # gate: what they were, for settle.mjs
    kinds += [k for k in dict.fromkeys(i[3] for i in fr.get('inst', [])) if k not in kinds]
    def put(n, R, x, y, v):
        if W.mine(R, x, y): G[key(x, y)][n].append(v); N[n] += 1
        else: N['of another region'] += 1
    for p, q in rim(W): x, y = (p[0]+q[0])/2, (p[1]+q[1])/2; put('hf', W.owner(x, y), x, y, [*p, *q, 1]); N['hoarding at the edge'] += 1
    names_ = {}; line = lambda y: min(abs(y-region.PARTS[0][1][1]), abs(y-region.PARTS[0][1][3])) < 8; seam = {'park':[], 'props':[]}      # what stands beside the lines between the regions 0 and 2: cars and trees of both sides must not grow into each other
    for R in RS:
        b, d, F = R.b, R.d, R.id; st = []                          # one list of street names for all regions
        for s in R.dm['streets']: k = json.dumps(s, ensure_ascii=False); st.append(names_.setdefault(k, len(streets))); streets += [s] if st[-1] == len(streets) else []
        for t in R.gt.tolist(): G[t[0] >> 1, t[1] >> 1]['gt'].append((R, t))
        for i, w in enumerate(b['walls'].reshape(-1, 8)): put('walls', R, (w[0]+w[2])/2, (w[1]+w[3])/2, (w, b['wallk'][i]))
        kerbs(W, R, L, lambda q, c: G[q]['kerbs'].append(c))
        for w in b['marks'].reshape(-1, 7).astype(float).tolist():
            ln = math.hypot(w[2]-w[0], w[3]-w[1])
            if ln >= .05: t = (w[2]-w[0])/ln, (w[3]-w[1])/ln; t = (-t[1], t[0]) if w[5] in (3, 4) else t; la = L.level(w[0], w[1], t); put('marks', R, (w[0]+w[2])/2, (w[1]+w[3])/2, (w, la, la if abs(la) < .05 and ln < 14 else L.level(w[2], w[3], t)))
        for w in b['ar'].reshape(-1, 4).astype(float).tolist(): c, s = math.cos(w[2])*2.2, math.sin(w[2])*2.2; put('ar', R, w[0], w[1], (w, L.level(w[0]-c, w[1]-s, (c/2.2, s/2.2)), L.level(w[0]+c, w[1]+s, (c/2.2, s/2.2))))
        for i, w in enumerate(b['fn'].reshape(-1, 6).tolist()): put('fn', R, (w[0]+w[2])/2, (w[1]+w[3])/2, (w, F*FENCES+i))
        for ring in R.m.get('constr') or []:
            for p, q in zip(ring, ring[1:]): put('hf', R, (p[0]+q[0])/2, (p[1]+q[1])/2, [*p, *q, len(ring) % 4])
        # houses: their records, addresses, roofs, businesses
        ids = d['id'].tolist(); same = len(ids) == len(R.H); by = {v:i for i, v in enumerate(ids) if v and v != 4294967295} if not same else {}; ad = collections.defaultdict(list); lm = {v:k for k, v in R.m['landmarks'].items()}; at = [tuple(float(v) for v in s[3:].split(',')) for s in gone if s.startswith('at:')]; own = collections.defaultdict(list)
        for r in d['ad'].reshape(-1, 5).tolist(): ad[r[0]].append([st[r[1]], *r[2:]])
        for h in R.H:
            k, fl = h['k'], int(h['bm'][3]); h['d'] = k if same and ids[k] == h['mid'] else by.get(h['mid'], -1); h['ad'] = ad.get(h['d'], []); h['lm'] = lm.get(k); h['rooms'] = []; hit = h['lm'] in gone or h['mid'] and str(h['mid']) in gone or any(R.inside(h['bb'], x, y) and Polygon(h['R'][0]).buffer(0).contains(Point(x, y)) for x, y in at); N['without record'] += h['d'] < 0
            if hit: h['bm'][3] = fl | 512; N['replaced by hand-made places'] += 1
            if h['mid'] and fl & 1 and not (hit or fl & 512 or h['lm']): own[h['mid']].append(h)
            put('houses', R, h['x'], h['y'], h)
        for r in b['bo'].reshape(-1, 5).tolist(): R.H[int(r[0])]['rooms'].append(r[1:])
        times = collections.Counter()
        for m, x, y, k, he, en, c in R.pl['list']:                 # a business belongs to the body whose street front is nearest
            if not stays(m, R.pl['kinds'][k], c/100): N['in a house of an institution'] += 1; continue      # museum, school, court: no shop fronts, their name comes from world/yards.js
            best = None; biz.append([x, y, kinds.index(R.pl['kinds'][k]), he, en, c]); nk = f'{m} {js(x)} {js(y)}'; times[nk] += 1; at1 = fr['at'].get(nk+str(times[nk])); h = at1 and NO.get(at1[0])
            if h and not int(h['bm'][3]) & 512: h['biz'].append([*biz[-1], *at1[1:]]); N['businesses'] += 1; N['with a bay of their own'] += 1; continue
            for h in own.get(m, []):
                q = 60.; P = h['R'][0]
                for i, e in enumerate(h['E'][0]):
                    if e == 2: a, u = P[i], P[(i+1) % len(P)]-P[i]; t = min(max(((x-a[0])*u[0]+(y-a[1])*u[1])/(float(u@u) or 1), 0), 1); q = min(q, math.hypot(x-a[0]-u[0]*t, y-a[1]-u[1]*t))
                if best is None or q < best[0]: best = (q, h)
            if best: best[1]['biz'].append([x, y, kinds.index(R.pl['kinds'][k]), he, en, c]); N['businesses'] += 1
        P = R.xy('pp').tolist(); A = b['pa'].reshape(-1, 2).copy(); K = b['pk'].tolist() if 'pk' in b else range(F*PROPS, F*PROPS+len(P))
        for name, off, cnt in R.m['props']:
            for i in range(off, off+cnt):
                to = aside.get(K[i], P[i]); N['moved out of a doorway'] += to is not P[i]
                if W.mine(R, *P[i]):
                    if over(name, *to, A[i][0]/1000):          # a long thing across a lane: along the kerb instead of across it, if there is room, else it goes
                        a = A[i][0]/1000+math.pi/2; v, u = LONG[name]; c, s = math.cos(a), math.sin(a); foot = Polygon([(to[0]+c*p-s*q, to[1]+s*p+c*q) for p, q in ((-u, -v), (u, -v), (u, v), (-u, v))]).buffer(.35)
                        if over(name, *to, a) or any(n != i and math.dist(to, q) < 4 and foot.contains(Point(q)) for n, q in enumerate(P)) or any(W.surf(to[0]+c*p, to[1]+s*p) in OFF or not way(to[0]+c*p, to[1]+s*p, .3) for p in (-u, 0, u)): N['across a lane, gone'] += 1; continue
                        A[i] = [round(math.atan2(s, c)*1000), A[i][1]]; N['across a lane, turned'] += 1
                    if line(P[i][1]) and F != 1:
                        if F == 2 and any(math.dist(P[i], q) < 1.6 for q in seam['props']): N['too close at the line'] += 1; continue
                        if not F: seam['props'].append(P[i])
                    G[key(*to)]['props'].append((name, to, A[i], K[i])); N['props'] += 1
                else: N['of another region'] += 1
        for i, w in enumerate(b['park'].reshape(-1, 4)):
            x, y = float(w[0]), float(w[1])
            if line(y) and F == 2 and any(math.dist((x, y), q) < 5.4 for q in seam['park']): N['too close at the line'] += 1; continue
            if w[3]: put('park', R, x, y, (w, (F*PARK+i)*4)); seam['park'] += [(x, y)] if not F and line(y) and W.mine(R, x, y) else []
    for no, x, y, k, he, en, c, at, r in fr.get('inst', []): h = NO[at[0] if at else no]; h['biz'].append([x, y, kinds.index(k), he, en, c, *(at[1:] if at else []), r]); N['institutions'] += 1; N['with a bay of their own'] += bool(at)
    for s in signals(W, L): G[key(s[0], s[1])]['sig'].append(s); N['sig'] += 1
    cell = collections.defaultdict(list)                           # the houses round a quarter: no balcony may stick into them
    for q in list(G):
        for h in G[q]['houses']:
            h['q'] = q
            for i in range(int(h['bb'][0]//32), int(h['bb'][2]//32)+1):
                for j in range(int(h['bb'][1]//32), int(h['bb'][3]//32)+1): cell[i, j].append(h)
    order = {n:i for i, n in enumerate(names(lambda R: [p[0] for p in R.m['props']]))}; keys = sorted(k for k in G if any(G[k][n] for n in ('gt', 'houses', 'props'))); lost = [k for k in G if k not in keys]; jobs, Qs, SB, SC, TN, TP, TK, TS, WN, WP, WK, WI = ([] for _ in range(12)); f32 = lambda L, n: np.array(L, np.float32).reshape(-1, n); PA, PR = palettes()
    B0 = [min(k[0] for k in keys)*Q, min(k[1] for k in keys)*Q, (max(k[0] for k in keys)+1)*Q, (max(k[1] for k in keys)+1)*Q]; big = Image.new('RGB', ((B0[2]-B0[0])//2, (B0[3]-B0[1])//2), tuple(int(v) for v in PA[255])); far = np.zeros((big.size[1], big.size[0], 3))+PR[255]; glow = np.zeros(far.shape[:2])
    for q in keys:
        g = G[q]; X, Y = q[0]*Q, q[1]*Q; ic = lambda P: (np.asarray(P, float).reshape(-1, 2)*20-[X*20, Y*20]).round().astype(np.int16); o = {}; meta = dict(i=q[0], j=q[1]); T = collections.defaultdict(list); nv = ni = 0
        for R, (i, j, v0, n, i0, m) in g['gt']:
            b = R.b; I = b['gi'][i0:i0+m]
            if len(RS) > 1: V = (b['gv'].reshape(-1, 2)[v0:v0+n].astype(float)-400)/200+[i*128, j*128]; c = V[I.reshape(-1, 3)].mean(1); I = I.reshape(-1, 3)[[W.mine(R, *p) for p in c.tolist()]].reshape(-1); m = len(I)
            if m: T['gt'].append([i, j, nv, n, ni, m]); T['gv'].append(b['gv'].reshape(-1, 2)[v0:v0+n]); T['gh'].append(b['gh'][v0:v0+n]); T['gl'].append(b['gl'][v0:v0+n]); T['gi'].append(I); nv += n; ni += m
        if nv: o['gt'] = f32(T['gt'], 6); o.update({n:np.concatenate(T[n]) for n in ('gv', 'gh', 'gl', 'gi')}); N['triangles'] += ni//3
        if g['walls']: o['walls'] = f32([w for w, k in g['walls']], 8); o['wallk'] = np.array([k for w, k in g['walls']], np.uint8)
        if g['kerbs']: o['cv'] = ic([p for c in g['kerbs'] for p in c[1]]); o['cn'] = np.array([len(c[1]) for c in g['kerbs']], np.uint16); o['ck'] = np.array([k for c in g['kerbs'] for k in c[2]], np.uint8); o['cs'] = np.array([c[3] for c in g['kerbs']], np.float32); N['kerbs'] += len(o['ck'])
        if g['marks']: o['marks'] = f32([w for w, a, c in g['marks']], 7); o['ml'] = (np.array([[a, c] for w, a, c in g['marks']])*100).round().astype(np.int16)
        if g['ar']: o['ar'] = f32([w for w, a, c in g['ar']], 4); o['al'] = (np.array([[a, c] for w, a, c in g['ar']])*100).round().astype(np.int16)
        if g['fn']: o['fn'] = f32([w for w, k in g['fn']], 6); o['fk'] = np.array([k for w, k in g['fn']], np.uint32)
        if g['hf']: o['hf'] = f32(g['hf'], 5)
        H = g['houses']; box0 = len(SB)
        if H:
            o['bv'] = ic(np.concatenate([r for h in H for r in h['R']])); o['bn'] = np.array([v for h in H for v in [len(h['R'])]+[len(r) for r in h['R']]], np.uint16); o['be'] = np.array([e for h in H for E in h['E'] for e in E], np.uint8); o['bm'] = f32([h['bm'] for h in H], 6); o['bm'][:, 2] = [styles.index(h['reg'].m['styles'][int(h['bm'][2])]) for h in H]; o['bk'] = np.array([h['no'] for h in H], np.uint32)
            for n, s, t in (('br', 3, np.uint8), ('bid', 1, np.uint32), ('by', 1, np.uint16)): o[n] = np.array([h['reg'].b[n].reshape(-1, s)[h['k']] for h in H], t)
            rec = [h['reg'].d if h['d'] >= 0 else None for h in H]; o['dk'] = np.array([h['d'] >= 0 for h in H], np.uint8); o['era'] = np.array([eras.index(h['reg'].dm['eras'][int(D['era'][h['d']])]) if D else 0 for h, D in zip(H, rec)], np.uint8)
            for n, s, t in (('fl', 1, np.uint16), ('add', 1, np.uint8), ('wear', 1, np.uint8), ('fin', 1, np.uint8), ('bal', 1, np.uint8), ('c1', 3, np.uint8), ('c2', 3, np.uint8)): o[n] = np.array([D[n].reshape(-1, s)[h['d']] if D else [0]*s for h, D in zip(H, rec)], t)
            ri = [D['ri'].reshape(-1, 7)[D['ro'][h['d']]:D['ro'][h['d']+1]] if D else np.zeros((0, 7), np.int16) for h, D in zip(H, rec)]; o['ro'] = np.cumsum([0]+[len(r) for r in ri]).astype(np.uint32); lists = lambda n: [[i, *r] for i, h in enumerate(H) for r in h[n]]
            if o['ro'][-1]: o['ri'] = np.concatenate(ri)
            if lists('ad'): o['ad'] = np.array(lists('ad'), np.uint16); N['addresses'] += len(o['ad'])
            if lists('rooms'): o['bo'] = f32(lists('rooms'), 5)
            if lists('biz'): meta['biz'] = lists('biz')
            if lists('shut'): meta['shut'] = lists('shut')
            if any('full' in h for h in H): meta['full'] = [[i, h['full']] for i, h in enumerate(H) if 'full' in h]
            if any('gate' in h for h in H): meta['gate'] = [[i, e, o] for i, h in enumerate(H) for e, o in h.get('gate', [])]
            if any(h['lm'] for h in H): meta['lm'] = {h['lm']:i for i, h in enumerate(H) if h['lm']}
            nb = {}
            for h in H:
                x0, y0, x1, y1 = h['bb'][0]-2.5, h['bb'][1]-2.5, h['bb'][2]+2.5, h['bb'][3]+2.5
                for i in range(int(x0//32), int(x1//32)+1):
                    for j in range(int(y0//32), int(y1//32)+1):
                        for n in cell.get((i, j), ()):
                            if n['q'] != q and n['bb'][0] < x1 and n['bb'][2] > x0 and n['bb'][1] < y1 and n['bb'][3] > y0: nb[n['no']] = n
            if nb: nb = list(nb.values()); o['ov'] = ic(np.concatenate([n['R'][0] for n in nb])); o['on'] = np.array([len(n['R'][0]) for n in nb], np.uint16); o['oh'] = np.array([n['bm'][0] for n in nb], np.float32)
            for h, D in zip(H, rec):                               # the far view
                if int(h['bm'][3]) & 512: continue
                fl, st = int(h['bm'][3]), h['reg'].m['styles'][int(h['bm'][2])]
                if fl & 1 and not h['lm']: WP.append([round((h['x']-X)*20), round((h['y']-Y)*20)]); WI.append(h['no']); WK.append(3 if D and int(D['fl'].reshape(-1)[h['d']]) & 128 else 2 if h['bm'][1] >= 14 and st != 'resi' else 1 if fl & 32 or st == 'office' else 0)     # who lives and works where: 0 flats, 1 offices, 2 tower, 3 hotel
                for x, y, w, k, a in boxes(h['R'][0]): SB.append([round((x-X)*20), round((y-Y)*20), round(w*20), round(k*20), round(a*10000), round(float(h['bm'][4])*20), round(float(h['bm'][0])*20), styles.index(h['reg'].m['styles'][int(h['bm'][2])])]); SC.append([*(D['c1'].reshape(-1, 3)[h['d']] if D else (226, 212, 184)), min(255, int(h['bm'][1]))])
        WN.append(len(WK)-sum(WN)); TR = sorted((p for p in g['props'] if p[0] == 'tree'), key=lambda p: p[3]); TN.append(len(TR)); TP += [p[1] for p in TR] and ic([p[1] for p in TR]).reshape(-1, 2).tolist(); TK += [round(p[2][0]/1000) for p in TR]; TS += [p[2][1] for p in TR]   # trees are seen from far away: they stay whole
        if any(p[0] != 'tree' for p in g['props']):
            P = sorted((p for p in g['props'] if p[0] != 'tree'), key=lambda p: (order[p[0]], p[3])); o['pp'] = ic([p[1] for p in P]); o['pa'] = np.array([p[2] for p in P], np.int16); o['pk'] = np.array([p[3] for p in P], np.uint32); meta['props'] = []; i = 0
            for n, c in collections.Counter(p[0] for p in P).items(): meta['props'].append([n, i, c]); i += c
        if g['park']: o['park'] = f32([w for w, k in g['park']], 4); o['sk'] = np.array([k for w, k in g['park']], np.uint32)
        if g['sig']: o['sg'] = f32(g['sig'], 6)
        ao = np.full((Q//2, Q//2), 200, np.uint8); lay = np.full((Q*RP, Q*RP), 255, np.uint8)
        for R in reversed(RS): paste(ao, R.ao, round((X-R.m['data'][0])/2), round((R.m['data'][3]-Y-Q)/2)); paste(lay, R.g, (X-R.box[0])*RP, (R.box[3]-Y-Q)*RP)
        o['ao'] = (np.minimum(ao, 252)+2)//4*4; near = {h['no']:h for i in range(X//32, (X+Q)//32) for j in range(Y//32, (Y+Q)//32) for h in cell.get((i, j), ())}.values(); xy = lambda P: [((x-X)*RP, (Y+Q-y)*RP) for x, y in P]; im = Image.fromarray(PA[lay]); roof = Image.new('L', im.size, 0); dr = ImageDraw.Draw(roof)
        for h in sorted(near, key=lambda h: -(h['bb'][2]-h['bb'][0])*(h['bb'][3]-h['bb'][1])):
            for i, r in enumerate(h['R']): dr.polygon(xy(r), fill=0 if i else 255)
        im.paste((185, 174, 155), mask=roof); dr = ImageDraw.Draw(im)
        for h in near:
            for r in h['R']: dr.line(xy(r)+xy(r[:1]), fill=(157, 145, 124), width=2)
        im = im.resize((Q*2, Q*2), Image.BOX); f = io.BytesIO(); im.save(f, 'webp', quality=66, method=6); pics[q] = json.dumps(base64.b64encode(f.getvalue()).decode()); at = ((X-B0[0])//2, (B0[3]-Y-Q)//2); big.paste(im.resize((Q//2, Q//2), Image.BOX), at)
        for n, (x, y), a, k in g['props']:
            if n in LAMPS: lamp(glow, (x-B0[0])/2, (B0[3]-y)/2, *LAMPS[n])
        green = Image.new('L', (Q*2, Q*2), 0); dr = ImageDraw.Draw(green)
        for n, (x, y), a, k in g['props']:
            if n in CROWN: r = CROWN[n]*max(.5, a[1]/1000)*2; dr.ellipse([(x-X)*2-r, (Y+Q-y)*2-r, (x-X)*2+r, (Y+Q-y)*2+r], fill=255)
        half = lambda A, n: A.reshape(Q//2, n, Q//2, n, -1).mean((1, 3)); v = (o['ao']/255.)[..., None]; far[at[1]:at[1]+Q//2, at[0]:at[0]+Q//2] = (lambda c, t: c*(1-t)*(.35+.65*v)+np.array([.035, .062, .018])*(.5+.5*v)*t)(half(PR[lay], 2*RP), half(np.asarray(green, float)/255, 4))
        Qs.append([q[0], q[1], len(H), len(SB)-box0])
        if not only or '%d_%d' % q in only: jobs.append((tmp+'/%d_%d' % q, meta, o))
    # what stays whole: the terrain, the street graph, the boxes of all houses
    t0 = [{k:int(v) for k, v in R.m['terrain'].items()} for R in RS]; c = t0[0]['cell']; x0, y0 = min(t['x0'] for t in t0), min(t['y0'] for t in t0); assert all(t['cell'] == c and (t['x0']-x0) % c == 0 and (t['y0']-y0) % c == 0 for t in t0), 'terrain grids must share their raster'; nx, ny = max((t['x0']-x0)//c+t['nx'] for t in t0), max((t['y0']-y0)//c+t['ny'] for t in t0); tg = np.full((ny, nx), -32768, np.int32)
    for R, t in reversed(list(zip(RS, t0))): i, j = (t['x0']-x0)//c, (t['y0']-y0)//c; tg[j:j+t['ny'], i:i+t['nx']] = R.b['tg'].reshape(t['ny'], t['nx'])
    for R, t in reversed(list(zip(RS, t0))):                       # a node counts for the region that is responsible for its place
        i, j = (t['x0']-x0)//c, (t['y0']-y0)//c; g = R.b['tg'].reshape(t['ny'], t['nx']); m = np.array([[W.mine(R, t['x0']+a*c, t['y0']+b*c) for a in range(t['nx'])] for b in range(t['ny'])]); tg[j:j+t['ny'], i:i+t['nx']][m] = g[m]
    while (tg == -32768).any():                                    # corners that no region covers go on level
        P = np.pad(tg, 1, constant_values=-32768); e = tg.copy()
        for r in (P[1:-1, :-2], P[1:-1, 2:], P[:-2, 1:-1], P[2:, 1:-1]): m = (e == -32768) & (r != -32768); e[m] = r[m]
        tg = e
    un = lambda k: [f(R.m[k][i] for R in RS) for i, f in enumerate((min, min, max, max))]; base = dict(q=Q, play=un('play'), areas=[R.m['play'] for R in RS], data=un('data'), box=B0, terrain=dict(x0=x0, y0=y0, cell=c, nx=nx, ny=ny, h0=t0[0].get('h0', 0)), styles=styles, eras=eras, kinds=kinds, streets=streets, names=gm['names'], classes=gm['classes'], nsig=gm['nsig'], **{k:[r for R in RS if R.id != 2 for r in R.m.get(k) or []] for k in ('trench', 'constr', 'mil')}, quarters=Qs, attribution=' '.join(dict.fromkeys(v for R in RS for v in (R.m.get('attribution'), R.dm.get('attribution')) if v)))
    B = {n:gb[n] for n in ('lm', 'lp', 'lo', 'lc', 'nx', 'xw', 'pe')}; B['pn'] = np.asarray(gb['pn'], np.float32).reshape(-1, 2)+np.array(gm.get('org', [0, 0]), np.float32)*20; B['tg'] = tg.astype(np.int16).reshape(-1); B['lk'] = np.array(lanes(W, L), np.uint8); B['tn'] = np.array(TN, np.uint16); B['tp'] = np.array(TP, np.int16).reshape(-1, 2); B['tk'] = np.array(TK, np.uint8); B['ts'] = np.array(TS, np.uint16); B['sb'] = np.array(SB, np.int16).reshape(-1, 8); B['sc'] = np.array(SC, np.uint8).reshape(-1, 4); B['wn'] = np.array(WN, np.uint16); B['wp'] = np.array(WP, np.int16).reshape(-1, 2); B['wk'] = np.array(WK, np.uint8); B['wi'] = np.array(WI, np.uint32); jobs.append((OUT+'base.pack.json', base, B)); json.dump(dict(kinds=kinds, list=biz), open(OUT+'biz.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    big.save(OUT+'map.webp', quality=72, method=6); v = np.minimum(glow, 255)/127.5; Image.fromarray(np.dstack([np.clip(far, 0, 1)**(1/2.2)*255, np.minimum(255, 255*1.12*v/(v+.74))]).round().astype(np.uint8), 'RGBA').save(OUT+'far.webp', quality=66, alpha_quality=40, method=6, exact=True)
    TX, TF = np.zeros((ny, nx), np.uint16), []                     # finer heights near the sea: per cell the number of its block of 9 x 9 corrections in cm
    for R, t in zip(RS, t0):
        if 'tx' not in R.b: continue
        have = R.b['tx'].reshape(t['ny'], t['nx'])
        for j, i in zip(*np.nonzero(have)): TF.append(R.b['tf'].reshape(-1, 81)[have[j, i]-1]); TX[j+(t['y0']-y0)//c, i+(t['x0']-x0)//c] = len(TF)
    if TF: jobs[-1][2].update(tx=TX.reshape(-1), tf=np.array(TF, np.int16).reshape(-1))
    with ProcessPoolExecutor(3) as X: size = list(X.map(one, jobs))
    packs2 = shelf(2, {q:open(tmp+'/%d_%d' % q).read() if os.path.exists(tmp+'/%d_%d' % q) else None for q in keys}); want = set(); shutil.rmtree(tmp)
    for k, S in packs2.items():                                    # a run for single quarters keeps the others of the file
        f = OUT+'q/b%d_%d.pack.json' % k; want.add(f); old = json.load(open(f)) if None in S.values() else {}; put_away(f, {n:t or json.dumps(old[n], separators=(',', ':'), ensure_ascii=False) for n, t in S.items()})
    for k, S in shelf(4, pics).items(): f = OUT+'q/m%d_%d.json' % k; want.add(f); put_away(f, S)
    for f in glob.glob(OUT+'q/*'):
        if f not in want: os.remove(f)
    q = sorted(size[:-1]); kb = lambda p: sum(os.path.getsize(f) for f in glob.glob(OUT+p))/1e3; print('%d quarters in %d files: %.0f kB in the middle, %.0f at most, %.2f MB together; base %.0f kB, map %.0f + %.0f kB, far view %.0f kB, %d boxes' % (len(keys), len(want), (q or [0])[len(q)//2]/1e3, (q or [0])[-1]/1e3, sum(q)/1e6, size[-1]/1e3, kb('map.webp'), kb('q/m*.json'), kb('far.webp'), len(SB))); print(dict(N), 'left out, no ground there:', lost)
if __name__ == '__main__': main(set(sys.argv[1:]))
