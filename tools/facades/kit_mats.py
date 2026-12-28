"""kit_mats.py - the surfaces of the facade kit. Colours are what one sees in even daylight on dusty Tel Aviv streets: nothing is pure white, nothing is saturated."""
from kit import *
PAINT = M(9, MEAN[9], t=1, var=.0); PAINT_D = PAINT.k(.86); PAINT_DD = PAINT.k(.70); PAINT_L = PAINT.k(1.)
CONC = M(8, '#a8a398', var=.02); CONC_D = M(8, '#8f8a7f', var=.02); CONC_L = M(9, '#c2bcaf', var=.02); STONE = M(9, '#d2c6ab', var=.03, dust=.1); STONE_D = M(9, '#b9ab8e', var=.03); MARBLE = M(9, '#d6cfbf', var=.02)
TERRAZZO = M(13, MEAN[13]); TILE_FLOOR = M(13, '#aea89c'); CERAM = M(29, '#d8d6cf')
ALU_W = M(SATIN, '#dedbd1', var=.012); ALU_WD = M(SATIN, '#c9c5b9', var=.012); ALU_N = M(SATIN, '#b3b3ae', var=.02); ALU_G = M(SATIN, '#9c9c97', var=.015); ALU_D = M(SATIN, '#45474a', var=.02); ALU_BR = M(SATIN, '#5b4c3f', var=.02)
GALV = M(SATIN, '#a6a7a3', var=.05); GALV_D = M(SATIN, '#858682', var=.05); STEEL_K = M(SATIN, '#2f3032', var=.03); STEEL_G = M(SATIN, '#6f7274', var=.03); INOX = M(METAL, '#d9dad9', var=.02); INOX_S = M(SATIN, '#a9abab', var=.02); CHROM = M(CHROME, '#d4d5d6'); IRON = M(MATT, '#35332f', var=.05)
PVC_W = M(SATIN, '#ddd9cc', var=.02); PVC_C = M(SATIN, '#d6cdb4', var=.035); PVC_G = M(SATIN, '#aeaca3', var=.02); PVC_B = M(SATIN, '#8b7a65', var=.03)
TRIS = M(SATIN, '#d9d3c1', t=2, var=.035); TRIS_B = M(MATT, '#2b2925', dust=0); TRIS_G = M(SATIN, '#c8c3b3', t=2, var=.02)
RUBBER = M(MATT, '#232426', dust=.12); CABLE = M(MATT, '#2b2b2e', var=.05); CABLE_W = M(MATT, '#c6c2b5', var=.04); VOID = M(MATT, '#0f1011', dust=0, var=0); DARK = M(MATT, '#1e1f21', dust=.05)
GLASS_D = M(GLASS, '#30373a', var=.06); GLASS_C = M(GLASS, '#b4c6c2', var=.02); GLASS_E = M(SATIN, '#7fa294', var=.02); GLASS_F = M(GLASS, '#8d9896', var=.03)
WOOD = M(30, '#8e6b4c', var=.06); WOOD_D = M(30, '#6b4f39', var=.06); WOOD_G = M(MATT, '#94897a', var=.11, dust=.35); WOODP = M(SATIN, '#dad7cc', t=1, var=.03)
TERRA = M(MATT, '#96705c', var=.06, dust=.35); TERRA_D = M(MATT, '#7d5f50', var=.06, dust=.35); SOIL = M(7, '#5b4a38'); PLASTIC_K = M(SATIN, '#33363a', var=.03)
LEAF = [M(MATT, c, var=.1, dust=.08, occ=.55) for c in ('#5d7539', '#6f8446', '#4b6331', '#7d8f55', '#3f5630')]; LEAF_OLIVE = M(MATT, '#7c8763', var=.1, occ=.55); BOUG = [M(MATT, c, var=.08, dust=.04, occ=.4) for c in ('#a63f6c', '#b5577f', '#8f3a62')]; TWIG = M(MATT, '#6b5a47', var=.1)
RED_GER = M(MATT, '#b5433f', var=.1, occ=.4); PINK = M(MATT, '#cf8a9d', var=.1, occ=.4); WHITE_F = M(MATT, '#e2ded2', var=.06, occ=.4)
def cl(c, **o): return M(MATT, c, var=.03, dust=.05, **o)
CLOTH = [cl(c) for c in ('#d8d5cb', '#7f93a8', '#b08a7c', '#c9b98f', '#5f6b78', '#a9b3ad', '#c7c9cc', '#8d6f73', '#4d565e', '#d9cdbd')]
LAMP_W = M(LAMP, '#efe9da', var=0, dust=.05); RUST = M(MATT, '#7a5239', var=.1); COPPER = M(METAL, '#a87452'); BRASS = M(METAL, '#b09455')
def disc(x, y, r, n, e=.5): return [(x+r*cos(2*pi*(i+e)/n), y+r*sin(2*pi*(i+e)/n)) for i in range(n)]
def hoop(g, m, x, y, z, r, w=.0045, n=14, e=.5, tone=None):
    """flat ring facing out: wire of a guard"""
    A, B = disc(x, y, r-w/2, n, e), disc(x, y, r+w/2, n, e); g.mesh(m, [(*p, z) for p in A+B], (0, 0, 1), [t for i in range(n) for t in ((i, n+i, n+(i+1) % n), (i, n+(i+1) % n, (i+1) % n))], tone)
def spoke(g, m, x, y, z, a, r0, r1, w=.0045, tone=None): c, s = cos(a), sin(a); g.quad(m, *[(x+q*c-e*s, y+q*s+e*c, z) for q, e in ((r0, -w/2), (r1, -w/2), (r1, w/2), (r0, w/2))], n=(0, 0, 1), tone=tone)
HEDGE = M(21, '#38462a', var=.05, dust=0, occ=.7); HEDGE_D = M(21, '#303d25', var=.05, dust=0, occ=.7); HEDGE_G = M(21, '#38452b', var=.05, dust=0, occ=.7)
CORE = M(21, '#2f3a24', var=.04, dust=0, occ=.8); GOLD = pi*(3-sqrt(5))
def foliage(g, x, y, z, rx, ry, rz, mats=None, size=.08, cov=.9, half=False, low=0., up=.30, droop=.5, core=CORE, wide=.62, rough=.18, bottom=-.72, cr=.78):
    """bush: a dark lumpy inside under a shell of single leaves, evenly spread; cov = how densely they cover it. Far away: one lump with the texture of small leaves"""
    mats = mats or [LEAF[0], LEAF[1], LEAF[2]]; p = 1.6; A = 4*pi*(((rx*ry)**p+(rx*rz)**p+(ry*rz)**p)/3)**(1/p)*(.5 if half else 1)*(1-bottom)/2; n = int(cov*A/(size*size*.30))
    if g.lo: g.blob(HEDGE, x, y, z, rx*.98, ry*.98, rz*.98, 5, rough, half=half, low=low); n = max(6, n//5); size *= 1.75
    else: core and g.blob(core, x, y, z, rx*cr, ry*cr, rz*cr, 7, rough, half=half, low=low)
    P = []; a0 = g.r.uniform(0, 6)
    for i in range(n):
        u = 1-(1-bottom)*(i+.5+g.j(.4))/n; v = a0+i*GOLD+g.j(.25); q = sqrt(max(0, 1-u*u)); v = abs((v+pi) % (2*pi)-pi) if half else v; d = np.array([q*cos(v), u, q*sin(v)]); k = g.r.uniform(.80, 1.06); P.append((x+d[0]*rx*k, max(low+.01 if low is not None else -9, y+d[1]*ry*k), z+d[2]*rz*k, *unit(d/np.array([rx, ry, rz]))))
    for i, m in enumerate(mats): g.leaves(m, P[i::len(mats)], size, .75, up, wide=wide, droop=droop)
def climber(g, E, mats=None, size=.10, cov=.9, up=.15, droop=.6, core=CORE, z0=.02, wide=.62):
    """plant that lies on a wall or trellis: E = [(x, y, rx, ry, depth)..] masses that grow into each other"""
    mats = mats or [LEAF[0], LEAF[2], LEAF[1]]; P = []; S = size if g.hi else size*2.0
    def top(e, x, y): q = 1-((x-e[0])/e[2])**2-((y-e[1])/e[3])**2; return z0+e[4]*sqrt(q) if q > 0 else -1
    for a, e in enumerate(E):
        x, y, rx, ry, rz = e
        if g.hi: core and g.blob(core, x, y, z0*.5, rx*.70, ry*.70, rz*.60, 7, .22, half=True, low=None)
        else: g.blob(HEDGE, x, y, z0*.5, rx*.82, ry*.82, rz*.8, 5, .3, half=True, low=None)
        n = int(cov*(1 if g.hi else 1.15)*pi*rx*ry/(S*S*.30)); f0 = g.r.uniform(0, 6)
        for i in range(n):
            q = sqrt((i+.5)/n)*(1+g.j(.10)) if i%4 or g.lo else g.r.uniform(.72, 1.06); f = f0+i*GOLD+g.j(.2); dx, dy = q*cos(f), q*sin(f); px, py = x+rx*dx, y+ry*dy; pz = z0+rz*sqrt(max(.02, 1-q*q))*g.r.uniform(.72, 1.1)
            if any(top(o, px, py) > pz+.02 for b, o in enumerate(E) if b != a): continue
            P.append((px, py, max(.015, pz), dx*.8, dy*.8+.1, 1.))
    for i, m in enumerate(mats): g.leaves(m, P[i::len(mats)], S, .7, up, wide=wide, droop=droop)
    return P
def paddle(g, m, x, y, z, az, lean, H, L, W, stem=None, sq=.7):
    """stalk with one broad leaf that bends over (strelitzia, banana)"""
    dx, dz = cos(az), sin(az)*sq; q = sin(lean); b = np.array([x+dx*H*q, y+H*cos(lean), z+dz*H*q]); a = np.array([x+dx*.02, y, z+dz*.02]); mid = (a+b)/2-np.array([dx, 0, dz])*H*q*.14
    g.tube(stem or m, [a, mid, b] if g.hi else [a, b], [.011, .009, .006] if g.hi else .012, 3 if g.hi else 3); t0 = unit(b-mid); F = np.array([dx, 0, dz])/(hypot(dx, dz) or 1); s = np.array([-F[2], 0, F[0]]); P, V, N, C = [b], [], [], []; bend = g.r.uniform(.75, 1.25); K = (0, .22, .55, .82, 1.) if g.hi else (0, .45, 1.)
    ang = math.acos(max(-1, min(1, t0[1]))); T = []
    for j in range(1, len(K)): e = ang+bend*(K[j]+K[j-1])/2; P.append(P[-1]+(F*sin(e)+np.array([0, cos(e), 0]))*L*(K[j]-K[j-1]))
    for j, p in enumerate(P):
        w = W*((.10, .86, 1., .62, .03) if g.hi else (.2, 1.1, .05))[j]; e = ang+bend*K[j]; nn = np.array([0, sin(e), 0])-F*cos(e); lift = nn*w*.30; V += [p-s*w+lift, p, p+s*w+lift]; N += [unit(nn+s*.35), nn, unit(nn-s*.35)]; C += [.94, 1.14, 1.0]
    I = [t for j in range(len(P)-1) for i in (0, 1) for t in ((3*j+i, 3*j+i+1, 3*j+i+4), (3*j+i, 3*j+i+4, 3*j+i+3))]; k = 1+g.j(m.var); A = np.cross(V[4]-V[1], V[5]-V[1]) @ N[4]; Q = I if A < 0 else [t[::-1] for t in I]
    g.mesh(m, V, N, Q, k, C); g.hi and g.mesh(m.k(.80), np.array(V)-np.array(N)*.002, -np.array(N), [t[::-1] for t in Q], k, C)
