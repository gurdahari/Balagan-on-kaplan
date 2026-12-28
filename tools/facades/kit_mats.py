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
WOOD = M(30, '#8e6b4c', var=.06); WOOD_D = M(30, '#6b4f39', var=.06); WOOD_G = M(30, '#8a7f70', var=.06); WOODP = M(SATIN, '#dad7cc', t=1, var=.03)
TERRA = M(MATT, '#a9704f', var=.06); TERRA_D = M(MATT, '#8a5a41', var=.06); SOIL = M(7, '#5b4a38'); PLASTIC_K = M(SATIN, '#33363a', var=.03)
LEAF = [M(MATT, c, var=.1, dust=.08, occ=.55) for c in ('#5d7539', '#6f8446', '#4b6331', '#7d8f55', '#3f5630')]; LEAF_OLIVE = M(MATT, '#7c8763', var=.1, occ=.55); BOUG = [M(MATT, c, var=.08, dust=.04, occ=.4) for c in ('#b0386f', '#c24c84', '#9c2f63')]; TWIG = M(MATT, '#6b5a47', var=.1)
RED_GER = M(MATT, '#b5433f', var=.1, occ=.4); PINK = M(MATT, '#cf8a9d', var=.1, occ=.4); WHITE_F = M(MATT, '#e2ded2', var=.06, occ=.4)
def cl(c, **o): return M(MATT, c, var=.03, dust=.05, **o)
CLOTH = [cl(c) for c in ('#d8d5cb', '#7f93a8', '#b08a7c', '#c9b98f', '#5f6b78', '#a9b3ad', '#c7c9cc', '#8d6f73', '#4d565e', '#d9cdbd')]
LAMP_W = M(LAMP, '#efe9da', var=0, dust=.05); RUST = M(MATT, '#7a5239', var=.1); COPPER = M(METAL, '#a87452'); BRASS = M(METAL, '#b09455')
HEDGE = M(21, '#5c7340', var=.05, dust=0, occ=.8); HEDGE_D = M(21, '#475b33', var=.05, dust=0, occ=.8); HEDGE_G = M(21, '#6b7452', var=.05, dust=0, occ=.8)
def foliage(g, x, y, z, rx, ry, rz, n, core=HEDGE, mats=None, size=.07, rough=.18, half=False, low=0., up=.35):
    """bush: a lumpy dark volume with the texture of small leaves, and single leaves standing off it so that the outline is never smooth"""
    g.blob(core, x, y, z, rx*.86, ry*.88, rz*.86, 9, rough, half=half, low=low); mats = mats or [LEAF[0], LEAF[1]]; n = n if g.hi else max(4, n//7); size = size if g.hi else size*2.2; P = []
    for i in range(n):
        u, v = g.r.uniform(-.75, 1), g.r.uniform(0, pi if half else 2*pi); q = sqrt(max(0, 1-u*u)); d = np.array([q*cos(v), u, q*sin(v)]); k = g.r.uniform(.86, 1.06); P.append((x+d[0]*rx*k, max(low+.01 if low is not None else -9, y+d[1]*ry*k), z+d[2]*rz*k, *d))
    for i, m in enumerate(mats): g.leaves(m, P[i::len(mats)], size, .7, up)
