"""Pieces for Dizengoff Center: walls along a bent plan line with openings in running metres, ribbon windows, shop recesses, round boards, the pattern of the two towers."""
from kit import *
import center_plan as C
st = C.st
STONE_T = (247, 232, 205); STONE = world(9, srgb('#efe0c4')); JOINT = plain(0, srgb('#b9ab92')); COPE = world(8, srgb('#efe6d4')); DARK = plain(1, srgb('#17181a')); BRONZE = plain(2, srgb('#4a3a2c')); SMOKE = glass((40, 40, 42)); PIER = world(8, srgb('#e6d9c0'))
RED = plain(1, srgb('#6d1a1d')); PURPLE = plain(1, srgb('#6a1b4a')); INNER = plain(0, srgb('#ece7dc')); GRANITE = world(27, (150, 146, 142)); SOFFIT = plain(0, srgb('#cfc4b0')); LAMP = glow((255, 226, 178))
def fillet(p, c, q, r, n=8):
    """points of a round corner at c between the lines from p and to q"""
    a = np.array(p)-np.array(c); b = np.array(q)-np.array(c); la, lb = hypot(*a), hypot(*b); a, b = a/la, b/lb; h = math.acos(max(-1, min(1, float(a@b))))/2; t = min(r/math.tan(h), la*.98, lb*.98); r = t*math.tan(h); m = (a+b)/hypot(*(a+b)); o = np.array(c)+m*(r/sin(h))
    p0, p1 = np.array(c)+a*t-o, np.array(c)+b*t-o; a0 = math.atan2(p0[1], p0[0]); d = (math.atan2(p1[1], p1[0])-a0+pi) % (2*pi)-pi; return [(float(o[0]+r*cos(a0+d*i/n)), float(o[1]+r*sin(a0+d*i/n))) for i in range(n+1)]
class Front:
    """outer wall along the plan line P, outside on the right; every measure along it in running metres u"""
    def __init__(s, P, turn=.7):
        s.P = [tuple(map(float, p[:2])) for p in P]; s.S = [0.]
        for a, b in zip(s.P[:-1], s.P[1:]): s.S.append(s.S[-1]+hypot(b[0]-a[0], b[1]-a[1]))
        s.L = s.S[-1]; s.R = []
        for a, b in zip(s.P[:-1], s.P[1:]): l = hypot(b[0]-a[0], b[1]-a[1]); s.R.append(((b[1]-a[1])/l, -(b[0]-a[0])/l))
        s.M = []                                                  # mitre of every corner and whether it is a soft one
        for i in range(len(s.P)):
            p, q = s.R[max(0, i-1)], s.R[min(len(s.R)-1, i)]; d = p[0]*q[0]+p[1]*q[1]; k = 1/max(.2, 1+d); s.M.append(((p[0]+q[0])*k, (p[1]+q[1])*k, d > turn))
    def i(s, u): return max(0, min(len(s.R)-1, next((k for k in range(len(s.R)) if u <= s.S[k+1]+1e-6), len(s.R)-1)))
    def at(s, u, out=0.):
        """point at u, out metres in front of the wall (negative = behind)"""
        k = s.i(u); a, b = s.P[k], s.P[k+1]; t = (u-s.S[k])/max(1e-6, s.S[k+1]-s.S[k]); m, n = s.M[k], s.M[k+1]; o = (m[0]+(n[0]-m[0])*t, m[1]+(n[1]-m[1])*t); return (a[0]+(b[0]-a[0])*t+o[0]*out, a[1]+(b[1]-a[1])*t+o[1]*out)
    def n(s, u, k=None):
        k = s.i(u) if k is None else k; r = s.R[k]; t = (u-s.S[k])/max(1e-6, s.S[k+1]-s.S[k]); m, n = s.M[k], s.M[k+1]; a = m if m[2] else r; b = n if n[2] else r; x, y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; l = hypot(x, y); return (x/l, y/l, 0.)
    def ang(s, u): r = s.R[s.i(u)]; return math.atan2(r[1], r[0])
    def u(s, p):
        """running metre next to a point"""
        best = (1e9, 0.)
        for k, (a, b) in enumerate(zip(s.P[:-1], s.P[1:])):
            l = s.S[k+1]-s.S[k]; t = max(0., min(1., ((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/l/l)); d = hypot(a[0]+(b[0]-a[0])*t-p[0], a[1]+(b[1]-a[1])*t-p[1]); best = min(best, (d, s.S[k]+l*t))
        return best[1]
    def cut(s, u0, u1, *more): return sorted({u0, u1, *[q for q in s.S if u0+.01 < q < u1-.01], *[q for q in more if u0+.01 < q < u1-.01]})
    def quad(s, g, mat, u0, u1, z0, z1, out=0., back=False):
        """bent strip between two heights (numbers or functions of the point)"""
        f = lambda z, p: z(*p) if callable(z) else z
        for a, b in zip(s.cut(u0, u1)[:-1], s.cut(u0, u1)[1:]):
            k = s.i((a+b)/2); p, q = s.at(a, out), s.at(b, out); n0, n1 = s.n(a, k), s.n(b, k); V = [(*p, f(z0, p)), (*q, f(z0, q)), (*q, f(z1, q)), (*p, f(z1, p))]
            if back: V = [V[1], V[0], V[3], V[2]]; n0, n1 = tuple(-v for v in n1), tuple(-v for v in n0)
            g.mesh(mat, V, [n0, n1, n1, n0], ((0, 1, 2), (0, 2, 3)), [(a/mat.bay, V[0][2]/mat.fl), (b/mat.bay, V[1][2]/mat.fl), (b/mat.bay, V[2][2]/mat.fl), (a/mat.bay, V[3][2]/mat.fl)] if isinstance(mat, Tile) else None)
    def ledge(s, g, mat, u0, u1, o0, o1, z, up=True):
        """level strip between two distances from the wall line"""
        f = z if callable(z) else lambda x, y: z; lo, hi = min(o0, o1), max(o0, o1); U = s.cut(u0, u1)
        for a, b in zip(U[:-1], U[1:]):
            p, q, r, t = s.at(a, hi), s.at(b, hi), s.at(b, lo), s.at(a, lo); V = [(*v, f(*v)) for v in (p, q, r, t)]; g.mesh(mat, V, (0, 0, 1 if up else -1), ((0, 1, 2), (0, 2, 3)) if up else ((2, 1, 0), (3, 2, 0)))
    def end(s, g, mat, u, o0, o1, z0, z1, right=True):
        """upright face across the wall at u; right = seen from the side of growing u"""
        a, b = s.at(u, o0), s.at(u, o1); f = lambda z, p: z(*p) if callable(z) else z; V = [(*a, f(z0, a)), (*b, f(z0, b)), (*b, f(z1, b)), (*a, f(z1, a))]; g.quad(mat, *(V if right else [V[1], V[0], V[3], V[2]]))
    def wall(s, g, mat, z0, z1, holes=(), t=.35, u0=0., u1=None, reveal=None, solid=True):
        """wall with openings [(u0, u1, z0, z1)]; the reveals are t deep"""
        u1 = s.L if u1 is None else u1; H = [h for h in holes if h[1] > u0 and h[0] < u1]; U = s.cut(u0, u1, *[h[0] for h in H], *[h[1] for h in H]); f = lambda z, u: z(*s.at(u)) if callable(z) else z; reveal = reveal or STONE
        for a, b in zip(U[:-1], U[1:]):
            m = (a+b)/2; cs = sorted((h[2], h[3]) for h in H if h[0] < m < h[1]); lo = z0
            for e0, e1 in cs+[(z1, None)]:
                if callable(lo) or e0-lo > .005: s.quad(g, mat, a, b, lo, e0)
                lo = e1
        for h in H:
            a, b, e0, e1 = max(h[0], u0), min(h[1], u1), h[2], h[3]
            if not callable(e1): s.ledge(g, reveal, a, b, -t, 0, e1, False)
            if not callable(e0): s.ledge(g, reveal, a, b, -t, 0, e0, True)
            s.end(g, reveal, a, -t, 0, e0, e1, True); s.end(g, reveal, b, -t, 0, e0, e1, False)
        if solid: s.solid(g.m, u0, u1, z0, z1, H)
    def solid(s, m, u0, u1, z0, z1, holes=()):
        U = s.cut(u0, u1, *[h[0] for h in holes], *[h[1] for h in holes])
        for a, b in zip(U[:-1], U[1:]):
            p, q = s.at(a, -.2), s.at(b, -.2); ang = math.atan2(q[1]-p[1], q[0]-p[0]); lo = min(z0(*p), z0(*q)) if callable(z0) else z0; w = hypot(q[0]-p[0], q[1]-p[1])
            if any(h[0] < (a+b)/2 < h[1] and (not callable(h[2]) and h[2] < lo+1.5 or callable(h[2])) for h in holes): continue
            if w > .05: m.cwall((p[0]+q[0])/2, (p[1]+q[1])/2, lo-.3, w, .4, min(z1-lo, 30)+.3, ang)
    def ribbon(s, g, gd, u0, u1, z0, z1, d=.3, bay=1.6, tile=29, frame=BRONZE, tint=(255, 255, 255), mid=None, bars=True):
        """band of windows in an opening: panes with rooms behind (facade tile), posts and rails"""
        n = max(1, round((u1-u0)/bay)); T = Tile(tile, tint, bay*2, z1-z0); T.v0 = z0; U = s.cut(u0, u1)
        for a, b in zip(U[:-1], U[1:]):
            k = s.i((a+b)/2); p, q = s.at(a, -d), s.at(b, -d); n0, n1 = s.n(a, k), s.n(b, k); g.mesh(facade(tile, tint), [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [n0, n1, n1, n0], ((0, 1, 2), (0, 2, 3)), [((a-u0)/bay/2, .001), ((b-u0)/bay/2, .001), ((b-u0)/bay/2, .999), ((a-u0)/bay/2, .999)])
        if not bars: return
        for i in range(n+1): u = min(max(u0+(u1-u0)*i/n, u0+.03), u1-.03); p = s.at(u, -d+.05); gd.box(frame, p[0], p[1], z0, .06, .10, z1-z0, s.ang(u)+pi/2, 'nsew')
        for z in (z0, z1-.06) if mid is None else (z0, mid, z1-.06): s.quad(gd, frame, u0, u1, z, z+.06, -d+.06)
class Tile(Mat):
    """facade tile laid along a wall in running metres"""
    def __init__(s, tile, tint, bay, fl): Mat.__init__(s, 'facade', tile, tint); s.bay, s.fl = bay, fl
CLAD = Tile(63, STONE_T, 4.8, 4.8)                                # smooth cream stone; the thin joints are lines of their own, seen only from near
GLS = Tile(29, (255, 255, 255), 3.2, 3.4)                        # dark shop glass
def disc(g, x, y, z, ang, r, mat, rim=None, d=.08, seg=20):
    """round board on a wall, ang = direction it looks"""
    c, s_ = cos(ang), sin(ang); P = lambda a, q, o: (x+c*o-s_*cos(a)*q, y+s_*o+c*cos(a)*q, z+sin(a)*q); g.poly(mat, [P(2*pi*i/seg, r, d) for i in range(seg)], (c, s_, 0))
    for i in range(seg): a, b = 2*pi*i/seg, 2*pi*(i+1)/seg; g.quad(rim or mat, P(a, r, 0), P(b, r, 0), P(b, r, d), P(a, r, d))
