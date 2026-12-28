"""bake.py - light for rooms. light(m) computes direct light of all lamps (m.light), light panels, sky through skylights and two bounces for every vertex of the groups made with indoor=...
and multiplies the vertex colours with it (the game gives such parts only a flat ambient light). Everything runs on a voxel copy of the rooms, so thin gaps do not matter. Deterministic."""
import numpy as np, numba as nb, math, time
# mean linear colour of the 32 surface textures
TEX = np.array([(.11, .11, .11), (.13, .13, .12), (.30, .30, .27), (.36, .25, .20), (.62, .54, .40), (.55, .42, .27), (.08, .13, .03), (.13, .08, .05), (.41, .40, .34), (.76, .74, .68), (.66, .66, .65), (.36, .11, .07), (.27, .20, .14), (.43, .39, .35), (.66, .58, .46), (.44, .26, .12),
                (.14, .01, .02), (.72, .73, .72), (.45, .36, .23), (.24, .22, .19), (.38, .39, .40), (.03, .08, .02), (.23, .20, .17), (.60, .59, .54), (.42, .35, .26), (.36, .16, .10), (.52, .52, .52), (.02, .02, .03), (.32, .15, .11), (.72, .72, .68), (.27, .17, .10), (.42, .30, .18)])
V = .2; W = .4                                               # voxel sizes: walls, bounced light
@nb.njit(cache=True)
def fill(P, I, occ, lo):
    nx, ny, nz = occ.shape
    for t in range(len(I)):
        a, b, c = P[I[t, 0]], P[I[t, 1]], P[I[t, 2]]; e = 0.
        for k in range(3): e = max(e, abs(b[k]-a[k]), abs(c[k]-a[k]), abs(c[k]-b[k]))
        n = int(e/(V*.7))+1
        for i in range(n+1):
            for j in range(n+1-i):
                u, v = i/n, j/n; x = int((a[0]+(b[0]-a[0])*u+(c[0]-a[0])*v-lo[0])/V); y = int((a[1]+(b[1]-a[1])*u+(c[1]-a[1])*v-lo[1])/V); z = int((a[2]+(b[2]-a[2])*u+(c[2]-a[2])*v-lo[2])/V)
                if 0 <= x < nx and 0 <= y < ny and 0 <= z < nz: occ[x, y, z] = 1
@nb.njit(cache=True)
def splat(P, I, K, S, cnt, lo):
    nx, ny, nz = cnt.shape
    for t in range(len(I)):
        i0, i1, i2 = I[t, 0], I[t, 1], I[t, 2]; a, b, c = P[i0], P[i1], P[i2]; e = 0.
        for k in range(3): e = max(e, abs(b[k]-a[k]), abs(c[k]-a[k]), abs(c[k]-b[k]))
        ux, uy, uz = b[0]-a[0], b[1]-a[1], b[2]-a[2]; vx, vy, vz = c[0]-a[0], c[1]-a[1], c[2]-a[2]; ar = .5*math.sqrt((uy*vz-uz*vy)**2+(uz*vx-ux*vz)**2+(ux*vy-uy*vx)**2); n = int(e/(W*.6))+1; w = ar/((n+1)*(n+2)/2)
        for i in range(n+1):
            for j in range(n+1-i):
                u, v = i/n, j/n; q = 1-u-v; x = int((a[0]*q+b[0]*u+c[0]*v-lo[0])/W); y = int((a[1]*q+b[1]*u+c[1]*v-lo[1])/W); z = int((a[2]*q+b[2]*u+c[2]*v-lo[2])/W)
                if 0 <= x < nx and 0 <= y < ny and 0 <= z < nz:
                    cnt[x, y, z] += w
                    for k in range(3): S[x, y, z, k] += (K[i0, k]*q+K[i1, k]*u+K[i2, k]*v)*w
@nb.njit(cache=True)
def direct(P, N, L, occ, lo, cells, start, dims, clo, R, E):
    nx, ny, nz = occ.shape; cs = 5.
    for i in range(len(P)):
        px, py, pz = P[i, 0]+N[i, 0]*.12, P[i, 1]+N[i, 1]*.12, P[i, 2]+N[i, 2]*.12; cx, cy = int((px-clo[0])/cs), int((py-clo[1])/cs)
        for ax in range(max(0, cx-2), min(dims[0], cx+3)):
            for ay in range(max(0, cy-2), min(dims[1], cy+3)):
                c = ax*dims[1]+ay
                for q in range(start[c], start[c+1]):
                    l = L[cells[q]]; dx, dy, dz = l[0]-px, l[1]-py, l[2]-pz; d2 = dx*dx+dy*dy+dz*dz
                    if d2 > R*R: continue
                    d = math.sqrt(d2)+1e-6; ndl = (N[i, 0]*dx+N[i, 1]*dy+N[i, 2]*dz)/d
                    if ndl <= .01: continue
                    f = 1. if l[6] > .5 else (.3+.7*dz/d if dz > 0 else 0.)
                    if f <= .01: continue
                    f *= ndl/(d2+.25)*(1-(d/R)**4)
                    n = int((d-.45)/(V*.9)); hit = False
                    for s in range(1, n):
                        t = (.18+s*V*.9)/d
                        if t > 1: break
                        x, y, z = int((px+dx*t-lo[0])/V), int((py+dy*t-lo[1])/V), int((pz+dz*t-lo[2])/V)
                        if 0 <= x < nx and 0 <= y < ny and 0 <= z < nz and occ[x, y, z]: hit = True; break
                    if not hit: E[i, 0] += l[3]*f; E[i, 1] += l[4]*f; E[i, 2] += l[5]*f
@nb.njit(cache=True)
def gather(P, N, D, occ, lo, S, cnt, sky, amb, E, AO):
    nx, ny, nz = occ.shape; mx, my, mz = cnt.shape; m = len(D)
    for i in range(len(P)):
        n0, n1, n2 = N[i]; px, py, pz = P[i, 0]+n0*.10, P[i, 1]+n1*.10, P[i, 2]+n2*.10
        if abs(n2) < .9: k = math.hypot(n0, n1); t0, t1, t2 = -n1/k, n0/k, 0.
        else: t0, t1, t2 = 1., 0., 0.
        k = t0*n0+t1*n1+t2*n2; t0 -= k*n0; t1 -= k*n1; t2 -= k*n2; k = math.sqrt(t0*t0+t1*t1+t2*t2); t0 /= k; t1 /= k; t2 /= k; b0, b1, b2 = n1*t2-n2*t1, n2*t0-n0*t2, n0*t1-n1*t0; r = g = b = 0.; ao = 0.
        for j in range(m):
            u, v, w = D[j]; dx, dy, dz = t0*u+b0*v+n0*w, t1*u+b1*v+n1*w, t2*u+b2*v+n2*w; d = .16; hit = False
            while d < 16.:
                x, y, z = int((px+dx*d-lo[0])/V), int((py+dy*d-lo[1])/V), int((pz+dz*d-lo[2])/V)
                if z >= nz or not (0 <= x < nx and 0 <= y < ny and z >= 0): break
                if occ[x, y, z]: hit = True; break
                d += V*.95 if d < 3. else V*1.4 if d < 7. else V*2.
            if hit:
                x, y, z = int((px+dx*d-lo[0])/W), int((py+dy*d-lo[1])/W), int((pz+dz*d-lo[2])/W); c = cnt[x, y, z] if (x < mx and y < my and z < mz) else 0.
                if c > 0: r += S[x, y, z, 0]; g += S[x, y, z, 1]; b += S[x, y, z, 2]
                ao += min(1., d/1.4)
            elif dz > .12: r += sky[0]; g += sky[1]; b += sky[2]; ao += 1
            else: r += amb[0]; g += amb[1]; b += amb[2]; ao += 1
        E[i, 0] += r/m; E[i, 1] += g/m; E[i, 2] += b/m; AO[i] = ao/m
def light(m, rays=56, sky=(1.7, 1.9, 2.2), amb=(.5, .52, .56), gain=1.35, k=2.7, bounces=3, fill_=.22, white=.5, smooth=2, tex=TEX, groups=None, quiet=False):
    t0 = time.time(); parts = []; glow = []
    for g in m.groups.values():
        if not g.o.get('indoor') or (groups and g.name not in groups): continue
        for kind, p in g.parts.items():
            if kind in ('world', 'plain') and p.I: parts.append(p)
            elif kind == 'glow' and p.I: glow.append(p)
    if not parts: return
    P = np.concatenate([np.array(p.P, float) for p in parts]); N = np.concatenate([np.array(p.N, float) for p in parts]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); o = np.cumsum([0]+[len(p.P) for p in parts]); I = np.concatenate([np.array(p.I, np.int64)+o[i] for i, p in enumerate(parts)]); C = np.concatenate([np.array(p.C, float) for p in parts])/255
    A = np.concatenate([tex[np.array(p.L, int) % 32] if kind == 'world' else np.ones((len(p.P), 3)) for p, kind in [(p, next(k for g in m.groups.values() for k, q in g.parts.items() if q is p)) for p in parts]])*C
    lo = P.min(0)-1.; hi = P.max(0)+np.array([1., 1., .6]); occ = np.zeros(tuple(((hi-lo)/V).astype(int)+1), np.uint8); fill(P, I, occ, lo)
    # sample points: shared vertices, pulled a little towards the faces they belong to
    cen = P[I].mean(1); acc = np.zeros_like(P); num = np.zeros(len(P))
    for j in range(3): np.add.at(acc, I[:, j], cen); np.add.at(num, I[:, j], 1)
    key = np.concatenate([np.round(P*100), np.round(N*6)], 1).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); n = len(first); ca, cn = np.zeros((n, 3)), np.zeros(n); np.add.at(ca, inv, acc); np.add.at(cn, inv, num); c = ca/np.maximum(cn, 1)[:, None]; Q = P[first]; M = N[first]; d = c-Q; l = np.linalg.norm(d, axis=1, keepdims=True); Q = Q+d/np.maximum(l, 1e-9)*np.minimum(l*.35, .22)
    L = np.array(m.lights, float).reshape(-1, 7); L[:, 3:6] = k*(L[:, 3:6]*(1-white)+white*L[:, 3:6].mean(1, keepdims=True)); Ed = np.zeros((n, 3))
    if len(L):
        clo = np.minimum(L[:, :2].min(0), lo[:2])-1; dims = (((np.maximum(L[:, :2].max(0), hi[:2])-clo)/5.).astype(int)+2); cid = (((L[:, 0]-clo[0])/5.).astype(int)*dims[1]+((L[:, 1]-clo[1])/5.).astype(int)); order = np.argsort(cid, kind='stable'); start = np.searchsorted(cid[order], np.arange(dims[0]*dims[1]+1)); direct(Q, M, L, occ, lo, order, start, dims, clo, 9., Ed)
    i = np.arange(rays)+.5; r = np.sqrt(i/rays); f = i*2.399963; D = np.stack([r*np.cos(f), r*np.sin(f), np.sqrt(np.maximum(0, 1-i/rays))], 1); E = Ed; shape = tuple(((hi-lo)/W).astype(int)+2); AO = np.ones(n)
    for b in range(bounces):
        S = np.zeros((*shape, 3), np.float32); cnt = np.zeros(shape, np.float32); splat(P, I, A*E[inv], S, cnt, lo)
        for p in glow: splat(np.array(p.P, float), np.array(p.I, np.int64), np.array(p.C, float)/255*1.6, S, cnt, lo)
        S /= np.maximum(cnt, 1e-6)[..., None]; E = Ed.copy(); gather(Q, M, D, occ, lo, S, cnt, np.array(sky), np.array(amb), E, AO)
    ed = np.unique(np.sort(np.concatenate([inv[I[:, [0, 1]]], inv[I[:, [1, 2]]], inv[I[:, [2, 0]]]]), axis=1), axis=0); ed = ed[(M[ed[:, 0]]*M[ed[:, 1]]).sum(1) > .92]
    for _ in range(smooth): a, c = E.copy(), np.ones(n); [(np.add.at(a, ed[:, i], E[ed[:, 1-i]]*.5), np.add.at(c, ed[:, i], .5)) for i in (0, 1)]; E = a/c[:, None]
    F = 1-np.exp(-gain*(np.maximum(E, 0.)+fill_)*(.55+.45*AO)[:, None]); F /= (.81+.19*M[:, 2])[:, None]; F = np.minimum(F[inv], 1.)*C*255       # the game darkens faces that look down: made up for here
    for g in m.groups.values():                              # metals need something to reflect: in rooms they become glossy paint
        if g.o.get('indoor') and 'plain' in g.parts and (not groups or g.name in groups): q = g.parts['plain']; q.L = [1 if v == 2 else 4 if v == 3 else v for v in q.L]
    for i, p in enumerate(parts): p.C = [tuple(v) for v in F[o[i]:o[i+1]]]
    if not quiet: print(f'light: {n} points, {len(L)} lamps, voxels {occ.shape}, mean {E.mean():.2f}, {time.time()-t0:.1f} s')
