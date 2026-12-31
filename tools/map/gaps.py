"""check of the strip's ground: does the height jump where two pieces of one kind meet (borders of cells and leaves, multiples of 4 m)? REGION and CITYOUT as for the build; prints the worst places"""
import os, sys, math, collections, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(D, '..')]; os.chdir(D)
from pack import read_pack
import coast_mesh
M = coast_mesh.Mesh(None, None, [], []); b = read_pack(os.environ['CITYOUT']+'city.pack.json')[1]; gv, gh, gl, gi = b['gv'].astype(float), b['gh'].astype(float)/500, b['gl'], b['gi'].astype(int); H = collections.defaultdict(list); tri = []
for i, j, v0, nv, i0, ni in b['gt'].reshape(-1, 6).astype(int).tolist():
    P = (gv[v0:v0+nv]-400)/200+[i*128, j*128]; I = gi[i0:i0+ni].reshape(-1, 3); l = gl[v0:v0+nv][I[:, 0]]; I = I[l == 38]
    if not len(I): continue
    U = np.unique(I); z = dict(zip(U.tolist(), [M.T(*P[u])+gh[v0+u] for u in U]))
    for t in I.tolist():
        q = P[t]; n = len(tri); tri.append((q, [z[k] for k in t]))
        for a in range(int(q[:, 0].min()//8), int(q[:, 0].max()//8)+1):
            for c in range(int(q[:, 1].min()//8), int(q[:, 1].max()//8)+1): H[a, c].append(n)
def at(x, y):
    for n in H.get((int(x//8), int(y//8)), ()):
        (ax, ay), (bx, by), (cx, cy) = tri[n][0]; w = (bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
        if abs(w) < 1e-6: continue
        p, q = ((bx-x)*(cy-y)-(by-y)*(cx-x))/w, ((cx-x)*(ay-y)-(cy-y)*(ax-x))/w
        if p >= 0 and q >= 0 and p+q <= 1: h = tri[n][1]; return p*h[0]+q*h[1]+(1-p-q)*h[2]
R = np.random.default_rng(1); bad = []; n = 0
for a, c in list(H):
    for _ in range(12):
        u = R.integers(0, 2)*4+0.; v = R.random()*8
        for x, y, dx, dy in ((a*8+u, c*8+v, .03, 0), (a*8+v, c*8+u, 0, .03)):
            p, q = at(x-dx, y-dy), at(x+dx, y+dy)
            if p is None or q is None: continue
            n += 1; d = abs(p-q)
            if d > .03: bad.append((round(d, 3), round(x, 1), round(y, 1)))
bad.sort(reverse=True); print('sand: %d places on borders, %d with a jump of more than 3 cm' % (n, len(bad)), bad[:6])
