"""Event kit (docs/EVENT_KIT.md): geometry helpers and writer for things that the game places many times.
Metres; origin of an item = its middle on the ground; front = +Z; +X = right hand as seen by the audience. Every item is drawn by one function f(K);
K.q = level of detail while it runs (0 near, 1 middle, 2 far): tubes and turned shapes lose corners by themselves, small things ask `if K.q == 0`."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'landmarks'))
import numpy as np
from kit_sarona import Model, Buf, polys, tri2, mix, sh, write_pack
from shapely.geometry import Polygon, box as sbox
OUT = os.path.join(HERE, '..', '..', 'game', 'assets', 'event', 'event.pack.json'); UNIT = .005; UV = 16384; pi = math.pi
def lin(h, calm=.92):
    """'#rrggbb' -> linear colour factor, a little calmer because the film look adds contrast"""
    c = [((v/12.92) if v <= .04045 else ((v+.055)/1.055)**2.4) for v in (int(h[i:i+2], 16)/255 for i in (1, 3, 5))]; y = .2126*c[0]+.7152*c[1]+.0722*c[2]; return tuple(max(0., y+(v-y)*calm) for v in c)
# finishes: colour, plain layer (0 matt, 1 satin, 2 metal, 3 chrome, 4 polished)
BLK, BLK2, DRK, MID = lin('#1c1c1f'), lin('#27272b'), lin('#35363a'), lin('#54565b'); CLOTH = lin('#161618'); RUB = lin('#1f1f20')
ALU, GAL, GAL2, STEEL = lin('#c3c7ca'), lin('#a4abaf'), lin('#8b9296'), lin('#7c8186'); WHITE, OFFW = lin('#f1f1ee'), lin('#dcdcd6'); WOODC = lin('#a9855a')
YEL, RED, ORA, BLU, GRN = lin('#e0ab1c'), lin('#b3201c'), lin('#d8691a'), lin('#23518f'), lin('#2e6b3f')
def mul(a, b): return tuple(a[i*3]*b[j]+a[i*3+1]*b[3+j]+a[i*3+2]*b[6+j] for i in range(3) for j in range(3))
def rot(yaw=0., pitch=0., roll=0.):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    return mul(mul((cy, 0, sy, 0, 1, 0, -sy, 0, cy), (1, 0, 0, 0, cp, -sp, 0, sp, cp)), (cr, -sr, 0, sr, cr, 0, 0, 0, 1))
def norm(v): k = math.sqrt(sum(x*x for x in v)) or 1.; return tuple(x/k for x in v)
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def add(a, b, k=1.): return tuple(a[i]+b[i]*k for i in range(3))
class Kit(Model):
    def __init__(s): Model.__init__(s, 'event', (0, 0, 0)); s.st = [((1., 0, 0, 0, 1., 0, 0, 0, 1.), (0., 0., 0.))]; s.items = {}; s.done = []; s.q = 0; s.lights = []; s.screens = []; s.asp = {}
    # ---- frames may lean here
    def push(s, x=0, y=0, z=0, yaw=0., pitch=0., roll=0.): s.st.append((mul(s.st[-1][0], rot(yaw, pitch, roll)), s.pt((x, y, z)))); return s
    def aim(s, p, d, up=(0, 0, 1)):
        """frame at p whose +Y axis points along d"""
        y = norm(d); x = cross(y, up); x = norm(x if sum(v*v for v in x) > 1e-4 else cross(y, (1, 0, 0))); z = cross(x, y); s.st.append((mul(s.st[-1][0], (x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2])), s.pt(p))); return s
    def pt(s, p): R, t = s.st[-1]; x, y, z = p; return (R[0]*x+R[1]*y+R[2]*z+t[0], R[3]*x+R[4]*y+R[5]*z+t[1], R[6]*x+R[7]*y+R[8]*z+t[2])
    def dr(s, p): R = s.st[-1][0]; x, y, z = p; return (R[0]*x+R[1]*y+R[2]*z, R[3]*x+R[4]*y+R[5]*z, R[6]*x+R[7]*y+R[8]*z)
    @property
    def yaw(s): R = s.st[-1][0]; return math.atan2(R[2], R[8])
    # ---- shapes that know the level of detail
    def L(s, *a): return a[min(s.q, len(a)-1)]
    def tube(s, kind, a, b, r, col, l=0, seg=6, r1=None, cap=False):
        if s.q: seg = min(seg, s.L(9, 4, 3)); cap = False
        Model.tube(s, kind, a, b, r, col, l, seg, r1, cap)
    def lathe(s, kind, x, y, z, prof, seg, col, l=0, a0=0., a1=math.tau, smooth=True, cap=True):
        if s.q: seg = max(3, min(seg, s.L(99, 8, 5)))
        Model.lathe(s, kind, x, y, z, prof, seg, col, l, a0, a1, smooth, cap)
    def bbox(s, kind, x0, y0, z0, x1, y1, z1, col, l=0, e=.02, f='xXYzZ'):
        if s.q: s.box(kind, x0, y0, z0, x1, y1, z1, col, l, f)
        else: Model.bbox(s, kind, x0, y0, z0, x1, y1, z1, col, l, e, f)
    def strip(s, kind, a, b, w, side, col, l=0):
        """flat band from a to b, width w along `side` (materials are double-sided)"""
        d = tuple(v*w/2 for v in norm(side)); s.quad(kind, add(a, d, -1), add(b, d, -1), add(b, d), add(a, d), col, l)
    def bar(s, kind, a, b, r, col, l=0, seg=4, side=None):
        """thin bar: round near, flat band further away"""
        if s.q == 0 and seg: Model.tube(s, kind, a, b, r, col, l, seg)
        else:
            t = norm(add(b, a, -1)); n = side or ((0, 0, 1) if abs(t[2]) < .7 else (1, 0, 0)); s.strip(kind, a, b, r*2.1, cross(t, n), col, l)
    def sheet(s, kind, fn, nx, ny, col, l=0, name=None, aspect=None, back=None):
        """surface fn(u, v) -> point, u to the right and v up as seen from the front. With a name it is a picture (screen/print) with uv"""
        if s.q: nx, ny = max(1, round(nx*s.L(1, .5, .2))), max(1, round(ny*s.L(1, .5, .2)))
        g = s.g
        if name: s.g = name; s.asp[name] = round(aspect, 4)
        U = [(i/nx, j/ny) for j in range(ny+1) for i in range(nx+1)]; I = []
        for j in range(ny):
            for i in range(nx): o = j*(nx+1)+i; I += [(o, o+1, o+nx+2), (o, o+nx+2, o+nx+1)]
        C = [col(u, v) for u, v in U] if callable(col) else col; s.mesh(kind, [fn(u, v) for u, v in U], I, C, l)
        if name: s.buf(kind).F[-len(U):] = U
        s.g = g
        if back is not None and s.q < 2:                                                          # the cloth seen from behind
            G = np.array([fn(u, v) for u, v in U]); a, b = G[nx]-G[0], G[-1]-G[nx]; n = np.cross(a, b); n /= np.linalg.norm(n); s.mesh('plain', [tuple(p-n*.03) for p in G], [(i, k, j) for i, j, k in I], back, 0)
    def picture(s, kind, name, x0, y0, x1, y1, z, wave=0., nx=None, ny=None, back=None, seed=1, col=(1., 1., 1.), slack=0.):
        """upright cloth, board or screen facing +Z; wave = depth of the folds"""
        w, h = x1-x0, y1-y0; r = random.Random(seed); K = [(r.uniform(1.5, 4.5), r.uniform(-1.2, 1.2), r.uniform(0, 6.3), r.uniform(.4, 1)) for _ in range(4)]
        def f(u, v): d = sum(a*math.sin(fx*u*w+fy*v*h+p) for fx, fy, p, a in K)/2.8*wave*(.35+.65*math.sin(pi*min(1, max(0, v)))); return (x0+u*w, y0+v*h-slack*math.sin(pi*u)*(1-.5*v), z+d)
        s.sheet(kind, f, nx or (max(2, round(w/.35)) if wave else 1), ny or (max(2, round(h/.35)) if wave else 1), col, 0, name, w/h, back)
        if s.q == 0 and kind == 'screen': c = s.pt(((x0+x1)/2, (y0+y1)/2, z)); s.screens.append(dict(name=name, c=[round(v, 3) for v in c], yaw=round(s.yaw, 4), w=round(w, 3), h=round(h, 3)))
    def disc(s, kind, p, d, r, col, l=0, seg=10):
        with s.aim(p, d): s.poly3(kind, [(r*math.sin(math.tau*i/seg), 0, r*math.cos(math.tau*i/seg)) for i in range(max(3, seg if s.q == 0 else min(seg, s.L(9, 6, 4))))] if s.q == 0 else [(r*math.sin(math.tau*i/m), 0, r*math.cos(math.tau*i/m)) for m in (min(seg, s.L(9, 6, 4)),) for i in range(m)], col, l)
    def extrude(s, kind, pts, d, col, l=0, caps=True):
        """profile pts [(z, y)] counter-clockwise seen from +X, drawn along x from -d/2 to d/2"""
        n = len(pts); a, b = -d/2, d/2
        for i in range(n): (z0, y0), (z1, y1) = pts[i], pts[(i+1) % n]; s.quad(kind, (b, y0, z0), (b, y1, z1), (a, y1, z1), (a, y0, z0), col, l)
        if caps:
            v, t = tri2(Polygon(pts)); ar = sum(pts[i][0]*pts[(i+1) % n][1]-pts[(i+1) % n][0]*pts[i][1] for i in range(n))
            s.poly3(kind, [(b, y, z) for z, y in v], col, l, (1, 0, 0), [(i, k, j) for i, j, k in t]); s.poly3(kind, [(a, y, z) for z, y in v], col, l, (-1, 0, 0), t)
    # ---- things the game asks for (only collected on the first level)
    def solid(s, x0, y0, z0, x1, y1, z1):
        if s.q: return
        R = s.st[-1][0]; c = s.pt(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); d = dict(c=[round(v, 3) for v in c], h=[round(max(.02, abs(b-a)/2), 3) for a, b in ((x0, x1), (y0, y1), (z0, z1))]); p = math.asin(max(-1, min(1, -R[5])))
        if abs(s.yaw) > 1e-4: d['yaw'] = round(s.yaw, 4)
        if abs(p) > 1e-3: d['pitch'] = round(p, 4)
        s.col.append(d)
    def spot(s, kind, x, y, z, yaw=0., **k): return None if s.q else Model.spot(s, kind, x, y, z, yaw, **k)
    def light(s, kind, p, d, col=(1., 1., 1.), cone=20.):
        if s.q == 0: s.lights.append(dict(kind=kind, p=[round(v, 3) for v in s.pt(p)], d=[round(v, 3) for v in norm(s.dr(d))], col=[round(v, 2) for v in col], cone=cone))
    # ---- output
    def build(s, name, fn, far, **meta):
        s.col = []; s.spots = []; s.lights = []; s.screens = []; n = []; box = None
        for q, d in enumerate(far):
            s.q = q; s.parts = {}; s.asp = {}; s.g = 'main'; s.r = random.Random(name); del s.st[1:]; fn(s); m = {}
            for (g, kind), b in s.parts.items():
                if not b.I: continue
                key = (kind, g if kind in ('screen', 'print') else ''); t = m.setdefault(key, Buf()); o = len(t.P); t.P += b.P; t.N += b.N; t.C += b.C; t.L += b.L; t.F += b.F; t.I += [o+i for i in b.I]
            tri = 0
            for (kind, g), b in sorted(m.items()):
                uv = kind in ('screen', 'print'); d0 = dict(kind=kind)
                if uv: d0.update(name=g, aspect=s.asp[g])
                for arr in s.arrays(b, uv):
                    s.done.append((name, q, d, d0, arr)); tri += len(arr[5])//3
                    if q == 0: a = arr[0]; lo, hi = a.min(0)*UNIT, a.max(0)*UNIT; box = [lo, hi] if box is None else [np.minimum(box[0], lo), np.maximum(box[1], hi)]
            n.append(tri)
        s.items[name] = dict(box=[round(float(v), 3) for v in (*box[0], *box[1])], lods=[dict(far=d, parts=[]) for d in far], col=s.col, spots=s.spots, lights=s.lights, **(dict(screens=s.screens) if s.screens else {}), **meta); s.items[name]['tris'] = n
        print('%-18s' % name, 'triangles', n, 'parts', [sum(1 for e in s.done if e[0] == name and e[1] == q) for q in range(len(far))], 'box', s.items[name]['box'], 'col', len(s.col), 'spots', len(s.spots), 'lights', len(s.lights), flush=True)
    def arrays(s, b, uv):
        P = np.round(np.array(b.P, float)/UNIT); N = np.round(np.array(b.N, float)*127); C = np.clip(np.round(np.array(b.C, float)*255), 0, 255); L = np.array(b.L, float); F = np.round(np.array(b.F, float)*(UV if uv else 0)); I = np.array(b.I, np.int64).reshape(-1, 3)
        a, c, d = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; I = I[np.linalg.norm(np.cross(c-a, d-a), axis=1) > .5]; K = np.concatenate([P, N, C, L[:, None], F], 1).astype(np.int32); used = np.unique(I); u, inv = np.unique(K[used], axis=0, return_inverse=True); m = np.zeros(len(K), np.int64); m[used] = inv.reshape(-1); I = m[I]
        while len(I):
            J, I = (I, I[:0]) if len(u) <= 65000 else s.fit(I); w, j = np.unique(J, return_inverse=True); q = u[w]
            yield q[:, :3].astype(np.int16), q[:, 3:6].astype(np.int8), q[:, 6:9].astype(np.uint8), q[:, 9].astype(np.uint8), q[:, 10:12].astype(np.int16), j.reshape(-1).astype(np.uint16)
    @staticmethod
    def fit(I):
        """first triangles that use at most 65000 corners, and the rest"""
        lo, hi = 1, len(I)
        while lo < hi:
            mid = (lo+hi+1)//2
            if len(np.unique(I[:mid])) <= 65000: lo = mid
            else: hi = mid-1
        return I[:lo], I[lo:]
    def write(s, path=OUT):
        v0 = i0 = 0; B = [[] for _ in range(6)]
        for name, q, far, d, a in sorted(s.done, key=lambda t: t[3]['kind'] not in ('screen', 'print')):       # pictures first: buffer f only covers them
            s.items[name]['lods'][q]['parts'].append(dict(d, v0=v0, v=len(a[0]), i0=i0, i=len(a[5]))); v0 += len(a[0]); i0 += len(a[5])
            for k in range(6):
                if k != 4 or d['kind'] in ('screen', 'print'): B[k].append(a[k])
        for it in s.items.values():
            for L in it['lods']: L['parts'].sort(key=lambda p: ('world', 'plain', 'print', 'screen', 'glow', 'glass').index(p['kind']))
        bufs = dict(p=np.concatenate(B[0]), n=np.concatenate(B[1]), c=np.concatenate(B[2]), l=np.concatenate(B[3]), f=np.concatenate(B[4]) if B[4] else np.zeros((1, 2), np.int16), ix=np.concatenate(B[5]))
        os.makedirs(os.path.dirname(path), exist_ok=True); write_pack(path+'.tmp', dict(id='event', unit=UNIT, items=s.items), bufs); os.replace(path+'.tmp', path); print('event kit:', len(s.items), 'items,', i0//3, 'triangles,', v0, 'vertices, %.2f MB' % (os.path.getsize(path)/1e6))
# ================================================================ structure
def truss(K, a, b, w=.30, col=BLK, l=1, side=None, r=.025, bay=None, h=None, fine=False):
    """box truss from a to b: four chords, zigzag braces on four sides (round ones only if fine = within reach), connectors every two metres"""
    trusspath(K, [a, b], w, col, l, side, r, bay, h, fine)
def trusspath(K, P, w=.30, col=BLK, l=1, side=None, r=.025, bay=None, h=None, fine=False):
    """box truss along a flat line of points; side = direction across it (constant)"""
    h = h or w; bay = bay or w*1.7; P = [np.array(p, float) for p in P]; Q = [P[0]]
    for p, q in zip(P, P[1:]):
        n = max(1, round(np.linalg.norm(q-p)/bay)); Q += [p+(q-p)*i/n for i in range(1, n+1)]
    n = len(Q); T = [(Q[min(i+1, n-1)]-Q[max(i-1, 0)]) for i in range(n)]; T = [t/np.linalg.norm(t) for t in T]
    if side is None: t = T[0]; side = (1., 0, 0) if abs(t[1]) > .9 else np.cross(t, (0, 1., 0))
    S = np.array(side, float); S /= np.linalg.norm(S); V = [np.cross(S, t) for t in T]; V = [v/np.linalg.norm(v) for v in V]
    c = lambda i, k: Q[i]+S*(w/2 if k in (0, 1) else -w/2)+V[i]*(h/2 if k in (0, 3) else -h/2); straight = len(P) == 2
    if K.q == 2:                                                                 # four chords and a few wide crosses
        for k in range(4): K.path('plain', [tuple(c(i, k)) for i in ((0, n-1) if straight else sorted({*range(0, n, max(1, n//7)), n-1}))], r*1.3, col, l, 3)
        st = max(1, n//max(1, round(n/5)))
        for i in range(0, n-st, st): K.strip('plain', tuple(c(i, 0)), tuple(c(i+st, 1)), r, tuple(T[i]), col, l); K.strip('plain', tuple(c(i, 0)), tuple(c(i+st, 3)), r, tuple(T[i]), col, l)
        return
    for k in range(4): K.path('plain', [tuple(c(i, k)) for i in ((0, n-1) if straight else sorted({*range(0, n, K.L(2, 3)), n-1}))], r, col, l, 6 if straight else 5)
    br = max(.006, r*.42)
    for i in range(n-1):
        for k in range(4):
            j = (k+1) % 4; a, b = (k, j) if (i+k) % 2 else (j, k); K.bar('plain', tuple(c(i, a)), tuple(c(i+1, b)), br, col, l, 3 if fine else 0, side=tuple(S if k in (0, 2) else V[i]))
    for i in (0, n-1):
        for k in range(4): K.bar('plain', tuple(c(i, k)), tuple(c(i, (k+1) % 4)), br, col, l, 3 if fine else 0, side=tuple(T[i]))
    if K.q == 0:
        for i in range(0, n, max(1, round(2/bay))):
            for k in range(4): p = c(i, k); K.tube('plain', tuple(p-T[i]*.055), tuple(p+T[i]*.055), r*1.32, MID if col == BLK else GAL2, 2 if col == BLK else l, 5)
def tower(K, x, z, h, w=.40, col=BLK, l=1, base=True, ballast=0):
    """upright truss with base plate, outriggers and a sleeve block"""
    y = .16 if base else 0; truss(K, (x, y, z), (x, h, z), w, col, l, fine=True)
    if not base: return
    K.box('plain', x-w/2-.12, .09, z-w/2-.12, x+w/2+.12, .115, z+w/2+.12, MID, 2)
    for sx in (1, -1):
        for sz in (1, -1):
            a = (x+sx*(w/2+.02), .30, z+sz*(w/2+.02)); b = (x+sx*(w/2+.36), .07, z+sz*(w/2+.36))
            if K.q < 2: K.tube('plain', a, b, .03, MID, 2, 6)
            if K.q == 0: K.cyl('plain', b[0], .012, b[2], .014, .14, 6, GAL, 2); K.cyl('plain', b[0], .0, b[2], .075, .014, 8, GAL, 2)
def block(K, x, y, z, w=1.2, h=.5, d=.6, yaw=0., seed=0):
    """concrete ballast block with two lifting loops and chipped edges"""
    with K.push(x, y, z, yaw):
        K.bbox('world', -w/2, 0, -d/2, w/2, h, d/2, (.74, .73, .70), 8, .03)
        if K.q == 0:
            for sx in (-1, 1): K.path('plain', [(sx*w*.27-.07, h-.02, 0), (sx*w*.27-.055, h+.07, 0), (sx*w*.27+.055, h+.07, 0), (sx*w*.27+.07, h-.02, 0)], .009, STEEL, 0, 5)
        K.solid(-w/2, 0, -d/2, w/2, h, d/2)
def scaffold(K, X, Z, H, col=GAL, l=1, levels=2., diag=('front', 'back', 'left', 'right'), jacks=True, r=.024, rail=False):
    """system scaffold: uprights at every (X, Z), ledgers every `levels` metres, diagonals, rosettes, base jacks"""
    n = max(1, round((H-.25)/levels)); Y = [.25+(H-.25)*i/n for i in range(n+1)]; xs, zs = sorted(X), sorted(Z)
    for x in xs:
        for z in zs:
            K.tube('plain', (x, .18 if jacks else 0, z), (x, H, z), r, col, l, 7, cap=True)
            if K.q == 0:
                if jacks: K.cyl('plain', x, .012, z, .017, .24, 6, STEEL, 2); K.box('plain', x-.075, 0, z-.075, x+.075, .012, z+.075, STEEL, 2, 'xXYzZ'); K.cyl('plain', x, .15, z, .04, .03, 6, STEEL, 2)
                y = .5
                while y < H: K.disc('plain', (x, y, z), (0, 1, 0), .062, col, l, 6); y += .5
    for y in Y+([H-.5] if rail else []):
        for z in zs:
            for a, b in zip(xs, xs[1:]): K.bar('plain', (a, y, z), (b, y, z), r, col, l, 6)
        for x in xs:
            for a, b in zip(zs, zs[1:]): K.bar('plain', (x, y, a), (x, y, b), r, col, l, 6)
    if K.q < 2:
        for i, (y0, y1) in enumerate(zip(Y, Y[1:])):
            for nm, z in (('back', zs[0]-r*2), ('front', zs[-1]+r*2)):
                if nm in diag:
                    for j, (a, b) in enumerate(zip(xs, xs[1:])): u, v = (a, b) if (i+j) % 2 else (b, a); K.bar('plain', (u, y0+.06, z), (v, y1-.06, z), r*.85, col, l, 5)
            for nm, x in (('left', xs[0]-r*2), ('right', xs[-1]+r*2)):
                if nm in diag:
                    for j, (a, b) in enumerate(zip(zs, zs[1:])): u, v = (a, b) if (i+j) % 2 else (b, a); K.bar('plain', (x, y0+.06, u), (x, y1-.06, v), r*.85, col, l, 5)
def deckplates(K, x0, z0, x1, z1, y, px=2., pz=1., col=(.105, .098, .095), l=0, edge=ALU, t=.09, f='xXzZ'):
    """stage floor of platforms: dark birch plywood in aluminium frames"""
    nx, nz = round((x1-x0)/px), round((z1-z0)/pz); w, d = (x1-x0)/nx, (z1-z0)/nz; r = random.Random(3)
    if K.q == 0:
        for i in range(nx):
            for j in range(nz):
                k = r.uniform(.8, 1.25); a, c = x0+i*w, z0+j*d; K.quad('world', (a+.004, y, c+d-.004), (a+w-.004, y, c+d-.004), (a+w-.004, y, c+.004), (a+.004, y, c+.004), sh(col, k), l)
        K.box('plain', x0+.01, y-.03, z0+.01, x1-.01, y-.02, z1-.01, BLK, 0, 'Y')
    else: K.box('world', x0, y-.03, z0, x1, y, z1, col, l, 'Y')
    K.box('plain', x0, y-t, z0, x1, y-.004, z1, edge, 1, f); K.box('plain', x0+.01, y-t, z0+.01, x1-.01, y-t+.01, z1-.01, DRK, 0, 'y')
def legs(K, xs, zs, y, brace=True, col=GAL2):
    for x in xs:
        for z in zs: K.tube('plain', (x, .02, z), (x, y, z), .024, col, 1, 6); K.q or K.box('plain', x-.05, 0, z-.05, x+.05, .02, z+.05, col, 1, 'xXYzZ')
    if brace and K.q == 0:
        for z in zs:
            for i, (a, b) in enumerate(zip(xs, xs[1:])):
                if i % 2 == 0: K.tube('plain', (a, .2, z+.03), (b, y-.2, z+.03), .017, col, 1, 5)
def stairs(K, x, y, z, w, yaw=0., rail=(1, 1), rise=.17, tread=.28, col=GAL, step=lin('#6d7276'), closed=False, land=0.):
    """steps going down along local +Z from the edge (x, y, z): treads, stringers, railings with a landing post, ramp for the feet"""
    n = max(2, round(y/rise)); rh = y/n; D = tread*(n-1)
    with K.push(x, 0, z, yaw):
        if K.q == 2: K.quad('plain', (-w/2, .05, D), (w/2, .05, D), (w/2, y-rh, 0), (-w/2, y-rh, 0), step, 1); return D
        for i in range(n-1):
            Y, Z = y-rh*(i+1), tread*i
            if closed: K.box('world', -w/2, 0 if K.q else Y-rh, Z, w/2, Y, Z+tread, step, 0, 'xXYZ')
            else: K.box('plain', -w/2, Y-.035, Z-.01, w/2, Y, Z+tread, step, 1, 'xXYyzZ' if K.q == 0 else 'YZ')
            if K.q == 0: K.box('plain', -w/2+.01, Y+.001, Z+tread-.045, w/2-.01, Y+.006, Z+tread-.012, YEL if not closed else ALU, 0, 'YZ')
        if closed and K.q == 0: K.box('world', -w/2, 0, 0, w/2, rh, D, step, 0, 'Xx')
        for sx in (-1, 1):
            X = sx*(w/2+.02)
            if not closed: K.quad('plain', *[(X, a, b) for a, b in (((y-.02, 0), (y-.24, -.0), (0, D-.02), (.16, D+.05)) if sx < 0 else ((y-.24, 0), (y-.02, 0), (.16, D+.05), (0, D-.02)))], col, 1)
            if rail[0 if sx < 0 else 1]:
                X = sx*(w/2+.045); sl = lambda t: y-rh+(y-rh)*-t                               # height of the nosing line
                for t in ((0, .5, 1) if D > 1.2 else (0, 1)): yy = y*(1-t); K.tube('plain', (X, max(.02, yy-.22), D*t), (X, yy+1.05 if t < 1 else 1.02, D*t), .021, col, 1, 7)
                for k in (1.05, .55): K.tube('plain', (X, y+k-.02, 0), (X, k-.03, D), .021, col, 1, 7)
                if K.q == 0: K.tube('plain', (X, 1.02, D), (X, .52, D+.02), .021, col, 1, 7)
                K.solid(X-.02, 0, 0, X+.02, .02, 0) if False else None
        if K.q == 0:
            L = math.hypot(D+tread, y); a = math.atan2(y, D+tread)
            with K.push(0, y, 0, 0, a): K.solid(-w/2, -.12, 0, w/2, 0, L)
            for sx in (-1, 1):
                if rail[0 if sx < 0 else 1]:
                    with K.push(0, y, 0, 0, a): K.solid(sx*(w/2+.045)-.025, 0, 0, sx*(w/2+.045)+.025, 1., L-.1)
    return D
def railing(K, a, b, h=1.1, col=GAL, gap=2., solid=True):
    """guard rail along the edge of a deck, points (x, y, z) at floor height"""
    if K.q == 2: return
    L = math.dist(a, b); n = max(1, math.ceil(L/gap)); P = [tuple(a[k]+(b[k]-a[k])*i/n for k in range(3)) for i in range(n+1)]
    for p in P: K.tube('plain', add(p, (0, -.12, 0)), add(p, (0, h, 0)), .021, col, 1, 7)
    for k in (h, h*.52): K.tube('plain', add(a, (0, k, 0)), add(b, (0, k, 0)), .021, col, 1, 7)
    if solid and K.q == 0:
        with K.push(*a, math.atan2(b[0]-a[0], b[2]-a[2])): K.solid(-.03, 0, 0, .03, h, L)
def drape(K, x0, y0, x1, y1, z, col=CLOTH, fold=.05, pitch=.34, back=False, slack=0.):
    """hanging stage cloth with folds, facing +Z"""
    w = x1-x0; n = max(2, round(w/pitch*4)) if K.q == 0 else max(1, round(w/1.2)); r = random.Random(round(x0*7+y0*3)); ph = [r.uniform(-.5, .5) for _ in range(n+2)]
    def f(u, v): i = u*n; return (x0+u*w, y0+v*(y1-y0), z+(fold*math.sin(i*pi/2+ph[int(i)])*(1-.45*v) if K.q == 0 else 0))
    K.sheet('plain', f, n if K.q == 0 else n*(2 if K.q == 1 else 5), 1 if K.q else 2, (lambda u, v: sh(col, .72+.5*v)) if K.q == 0 else col, 0)
def wire(K, pts, r=.011, col=RUB, seg=5, sag=0., n=6, kind='plain'):
    """cable through points, hanging a little between them"""
    if K.q == 2: return
    for a, b in zip(pts, pts[1:]):
        m = (n if sag else 1) if K.q == 0 else (2 if sag else 1); Q = [(a[0]+(b[0]-a[0])*i/m, a[1]+(b[1]-a[1])*i/m-sag*math.sin(pi*i/m), a[2]+(b[2]-a[2])*i/m) for i in range(m+1)]
        for p, q in zip(Q, Q[1:]): K.bar(kind, p, q, r, col, 0, seg)
def ledback(K, x0, y0, x1, y1, z, d=.09, c=.5):
    """back side of an LED wall at depth z: cabinets with frames, electronics box, handles and the cables from one to the next"""
    nx, ny = round((x1-x0)/c), round((y1-y0)/c); w, h = (x1-x0)/nx, (y1-y0)/ny
    K.box('plain', x0-.012, y0-.012, z-d, x1+.012, y1+.012, z-.004, BLK, 1, 'xXYyz' if K.q == 0 else 'xXYyz')
    if K.q == 1:
        for i in range(0, nx, 2):
            for j in range(0, ny, 2): K.box('plain', x0+(i+.25)*w, y0+(j+.25)*h, z-d-.03, x0+(i+1.75)*w, y0+(j+1.75)*h, z-d, DRK, 1, 'z')
    if K.q: return
    for i in range(nx+1): X = x0+i*w; K.box('plain', X-.018, y0, z-d-.022, X+.018, y1, z-d, DRK, 1, 'xXz')
    for j in range(ny+1): Y = y0+j*h; K.box('plain', x0, Y-.018, z-d-.02, x1, Y+.018, z-d, DRK, 1, 'Yyz')
    for i in range(nx):
        for j in range(ny):
            X, Y = x0+(i+.5)*w, y0+(j+.5)*h; K.box('plain', X-.11, Y-.13, z-d-.05, X+.11, Y+.13, z-d, MID, 1, 'xXYyz')
            if (i+j) % 2 == 0 and i < nx-1: K.tube('plain', (X+.08, Y-.10, z-d-.055), (X+w-.08, Y-.10, z-d-.075), .008, RUB, 0, 4)
            if j < ny-1: K.tube('plain', (X-.06, Y+.12, z-d-.055), (X-.06, Y+h-.12, z-d-.08), .009, RUB, 0, 4)
