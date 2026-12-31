"""The sea in numbers: height of the bed and the sand, arrival time of the waves, how open the water is, distance to the water line.
   python3 sea_field.py [picture.png]    sea_inputs.json (outlines in map metres) -> game/assets/sea/field.pack.json
The grid is turned with the coast: u = metres inland across the coast (e_u), v = metres north along it (e_v), origin O; worked out on 2.5 m, stored on 5 m. See docs/SEA.md."""
import sys, os, json, math, heapq, numpy as np, shapely, cv2
from scipy import ndimage as nd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
from pack import write_pack
I = json.load(open(os.path.join(H, 'sea_inputs.json')))
F = math.atan(.322); EV = (math.sin(F), math.cos(F)); EU = (math.cos(F), -math.sin(F)); O = (-2166., 0.); S = 2.5; U0, V0 = -430., -1850.; NU, NV = 229, 1633
to = lambda u, v: (O[0]+u*EU[0]+v*EV[0], O[1]+u*EU[1]+v*EV[1])
uv = lambda x, y: ((x-O[0])*EU[0]+(y-O[1])*EU[1], (x-O[0])*EV[0]+(y-O[1])*EV[1])
K = 4                                                       # finer raster for exact distances
def ras(polys):
    M = np.zeros((NV*K, NU*K), np.uint8)
    for p in polys:
        q = np.array([uv(x, y) for x, y in p]); q = np.stack([(q[:, 0]-U0)/S*K+K/2, (q[:, 1]-V0)/S*K+K/2], 1); cv2.fillPoly(M, [np.int32(np.round(q*16))], 1, shift=4)
    return M > 0
def dist(M): return (nd.distance_transform_edt(~M)-nd.distance_transform_edt(M))*S/K          # + outside, - inside
def thin(a): return a.reshape(NV, K, NU, K).mean((1, 3))
land, rock, wall, basin = (ras(I[k]) for k in ('land', 'rock', 'wall', 'basin')); land &= ~basin
dl, dr = dist(land | wall), dist(rock); any_ = land | wall | rock; da = dist(any_)
# ---- how open is a place to the waves: straight rays of a fan of directions, blocked by rocks and land
WAVE = math.radians(105.); wu, wv = math.sin(WAVE)*EU[0]+math.cos(WAVE)*EU[1], math.sin(WAVE)*EV[0]+math.cos(WAVE)*EV[1]          # where the waves run to, in the turned frame
opn = 1-thin(any_.astype(np.float32)); V = np.arange(NV); acc = np.zeros((NV, NU), np.float32); sw = 0
for k in range(-14, 15):
    a = k*math.radians(4.6); w = math.cos(a)**6; c, s = math.cos(a), math.sin(a); du, dv = wu*c-wv*s, wu*s+wv*c; t = dv/du; r = np.ones(NV, np.float32)
    for i in range(NU):
        if i: r = np.interp(V-t, V, r)
        r = r*np.where(opn[:, i] > .5, 1, 0); acc[:, i] += w*r
    sw += w
ex = np.sqrt(nd.gaussian_filter(acc/sw, 2.2)); ex = np.clip(ex*1.03, .10, 1)
# ---- heights
P = lambda d, t: np.interp(d, [a for a, _ in t], [b for _, b in t])
sand = P(np.maximum(-dl, 0), [(0, 0), (3, .24), (7, .58), (12, .98), (20, 1.45), (35, 1.95), (55, 2.35), (80, 2.7), (140, 3.1)])
bed = P(np.maximum(dl, 0), [(0, 0), (4, .30), (9, .66), (17, 1.12), (28, 1.30), (40, 1.22), (56, 1.75), (90, 2.7), (140, 3.7), (220, 5.0), (350, 7.0), (520, 9.0)])
E = nd.zoom(nd.gaussian_filter(ex, 6), K, order=1); bed = -bed*(.52+.48*np.clip(E*1.15, 0, 1))
b = np.where(dl > 0, bed, sand)
rk = np.where(dr > 0, .35-dr/1.7, .35+np.minimum(-dr*.42, 2.35)); b = np.where(dr < 18, np.maximum(b, rk), b)
b = np.where(basin, -3.4, b); b = np.where(wall & ~basin, np.maximum(b, 1.6), b)
b[np.logical_and(dl > 0, wall)] = 1.6
b = thin(b); d = thin(da); ex = np.where(thin(basin.astype(np.float32)) > .5, .07, ex)
# ---- arrival time: fast marching from the open sea, speed of a long wave of 7 s in the depth at hand
g = 9.81; T = 7.; w2 = (2*math.pi/T)**2
def speed(h):
    k = w2/g*np.ones_like(h)
    for _ in range(40): k = .5*k+.5*w2/(g*np.tanh(np.maximum(k*h, 1e-4)))
    return 2*math.pi/T/k
c = np.maximum(speed(np.maximum(-b, 0)+.32), 2.2); c0 = float(speed(np.array([9.]))[0]); solid = opn < .5; tau = np.full((NV, NU), 1e9); done = solid.copy(); q = []
for j in range(NV): tau[j, 0] = (j*S*wv)/c0; heapq.heappush(q, (tau[j, 0], j, 0))
inv = S/c
def solve(j, i):
    a = min(tau[j, i-1] if i else 1e9, tau[j, i+1] if i < NU-1 else 1e9); e = min(tau[j-1, i] if j else 1e9, tau[j+1, i] if j < NV-1 else 1e9); f = inv[j, i]
    if j == 0 or j == NV-1: return a+f*wu                              # the coast goes on: the front comes in as if the sea were endless
    if abs(a-e) >= f: return min(a, e)+f
    return .5*(a+e+math.sqrt(2*f*f-(a-e)**2))
while q:
    t, j, i = heapq.heappop(q)
    if done[j, i]: continue
    done[j, i] = True
    for y, x in ((j-1, i), (j+1, i), (j, i-1), (j, i+1)):
        if 0 <= y < NV and 0 <= x < NU and not done[y, x]:
            n = solve(y, x)
            if n < tau[y, x]: tau[y, x] = n; heapq.heappush(q, (n, y, x))
ok = (tau < 1e8) & ~solid; ix = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); tau = tau[ix[0], ix[1]]            # on the sand: the time at the nearest water
print('arrival', tau.min().round(1), tau.max().round(1), 's  open', ex.min().round(2), ex.max().round(2), ' heights', b.min().round(2), b.max().round(2), ' speed far', round(c0, 2))
R0 = 1/9.; res = tau-(np.arange(NU)*S)[None]*R0; q16 = lambda a, k, lo=-32767, hi=32767: np.clip(np.round(a*k), lo, hi).astype(np.int16)
half = lambda a: nd.gaussian_filter(a, .6)[::2, ::2]                      # stored every 5 m, the game draws a smooth curve through the values
meta = dict(o=O, eu=EU, ev=EV, u0=U0, v0=V0, s=S*2, nu=NU//2+1, nv=NV//2+1, kb=1000, kt=300, kd=100, r0=R0, wave=[wu, wv], c0=c0, level=-20.)
os.makedirs(os.path.join(H, '../../game/assets/sea'), exist_ok=True); out = os.path.join(H, '../../game/assets/sea/field.pack.json')
write_pack(out, meta, dict(b=q16(half(b), 1000), t=q16(res[::2, ::2], 300), d=q16(half(np.clip(d, -300, 300)), 100), a=np.clip(np.round(ex[::2, ::2]*255), 1, 255).astype(np.uint8))); print(out, os.path.getsize(out)//1024, 'kB')
if len(sys.argv) > 1:
    from PIL import Image
    ph = (tau/T) % 1; A = np.stack([ph*255, ex*255, np.clip(-b/8, 0, 1)*255], -1).astype(np.uint8); A[b > 0] = (230, 210, 160); B = np.stack([np.clip((b+8)/12, 0, 1)*255]*3, -1).astype(np.uint8); Image.fromarray(np.concatenate([A, B], 1)[::-1]).save(sys.argv[1])
