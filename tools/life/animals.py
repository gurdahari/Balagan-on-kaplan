#!/usr/bin/env python3
"""Cat and dog for js/life/animals.js: sculpted from softly joined ellipsoids and cones in a standing pose, meshed (surface nets), reduced in Blender to three levels, weights and shade worked out from the same shapes.
   bvenv/bin/python -I tools/life/animals.py build     -> game/assets/life/animals.pack.json
   bvenv/bin/python -I tools/life/animals.py view cat out.png   (quick picture without a browser)
Metres, x = left, y = up, z = where it looks. Leg shapes are given once for the left side and mirrored."""
import base64, json, os, sys, zlib
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
# shape: (bone, kind, points, radii, softness)   E = ellipsoid (centre, radii[, pitch]), C = cone with round ends (a, b, ra, rb)
CAT = dict(
  hs=1.13, h=.0036, kw=.011, tris=(3400, 1100, 320),
  bones=dict(hip=(None, (0, .205, -.125)), chest=('hip', (0, .212, -.035)), neck=('chest', (0, .222, .118)), head=('neck', (0, .262, .176)),
    tail1=('hip', (0, .222, -.180)), tail2=('tail1', (0, .212, -.255)), tail3=('tail2', (0, .200, -.330)), ear=('head', (.021, .306, .190)),
    arm=('chest', (.030, .190, .098)), fore=('arm', (.033, .122, .072)), hand=('fore', (.031, .040, .090)), paw=('hand', (.031, .013, .097)),
    thigh=('hip', (.030, .200, -.132)), shin=('thigh', (.036, .122, -.098)), foot=('shin', (.033, .072, -.166)), toes=('foot', (.032, .013, -.150))),
  shapes=[
    ('hip', 'E', (0, .199, -.128), (.043, .054, .064), .02), ('chest', 'E', (0, .184, -.030), (.043, .049, .090), .03), ('chest', 'E', (0, .186, .070), (.043, .060, .078), .03), ('chest', 'E', (0, .214, .096), (.034, .032, .050), .02),
    ('neck', 'C', (0, .212, .120), (0, .262, .176), .040, .031, .025),
    ('head', 'E', (0, .286, .200), (.0355, .0325, .0385), .014), ('head', 'E', (0, .2735, .2325), (.0185, .0140, .0175), .012), ('head', 'E', (0, .2655, .2260), (.0130, .0095, .0140), .008), ('head', 'E', (0, .2860, .2290), (.0085, .0100, .0170), .010),
    ('headL', 'E', (.0195, .2760, .2130), (.0165, .0165, .0180), .012), ('headL', 'E', (.0080, .2705, .2440), (.0090, .0075, .0080), .006),
    ('earL', 'C', (.0225, .3050, .1930), (.0315, .3440, .1890), .0165, .0030, .007),
    ('armL', 'C', (.030, .188, .096), (.034, .122, .074), .030, .0185, .018), ('foreL', 'C', (.034, .122, .074), (.031, .042, .091), .0175, .0110, .008), ('handL', 'C', (.031, .042, .091), (.031, .017, .099), .0110, .0120, .006), ('pawL', 'E', (.031, .0118, .108), (.0140, .0116, .0185), .006),
    ('thighL', 'E', (.030, .172, -.122), (.028, .062, .048), .022), ('thighL', 'C', (.033, .165, -.115), (.036, .120, -.102), .038, .0215, .018), ('shinL', 'C', (.036, .122, -.100), (.033, .072, -.164), .0215, .0110, .010), ('footL', 'C', (.033, .072, -.164), (.032, .018, -.151), .0115, .0110, .006), ('toesL', 'E', (.032, .0116, -.137), (.0140, .0114, .0195), .006),
    ('tail1', 'C', (0, .222, -.176), (0, .212, -.255), .0155, .0130, .018), ('tail2', 'C', (0, .212, -.255), (0, .200, -.330), .0130, .0125, .006), ('tail3', 'C', (0, .200, -.330), (0, .194, -.405), .0125, .0095, .006)],
  eyes=[((.0165, .2900, .2265), .0094)], nose=((0, .2815, .2495), (.0052, .0038, .0040)), ear_in=((.0245, .318, .2035), .013))
DOG = dict(
  hs=1.06, h=.0072, kw=.022, tris=(3400, 1100, 320),
  bones=dict(hip=(None, (0, .440, -.235)), chest=('hip', (0, .450, -.070)), neck=('chest', (0, .470, .205)), head=('neck', (0, .585, .310)),
    tail1=('hip', (0, .478, -.325)), tail2=('tail1', (0, .500, -.420)), tail3=('tail2', (0, .512, -.510)), ear=('head', (.040, .652, .318)),
    arm=('chest', (.055, .400, .172)), fore=('arm', (.062, .275, .128)), hand=('fore', (.058, .082, .156)), paw=('hand', (.058, .026, .170)),
    thigh=('hip', (.055, .430, -.248)), shin=('thigh', (.066, .275, -.188)), foot=('shin', (.060, .145, -.318)), toes=('foot', (.058, .026, -.292))),
  shapes=[
    ('hip', 'E', (0, .430, -.240), (.074, .084, .106), .04), ('chest', 'E', (0, .418, -.060), (.068, .076, .165), .05), ('chest', 'E', (0, .398, .118), (.079, .116, .148), .05), ('chest', 'E', (0, .455, .175), (.060, .062, .090), .04), ('chest', 'E', (0, .372, .212), (.056, .074, .058), .04),
    ('neck', 'C', (0, .452, .205), (0, .575, .302), .078, .056, .05),
    ('head', 'E', (0, .612, .346), (.0590, .0530, .0680), .025), ('head', 'C', (0, .600, .395), (0, .589, .474), .0400, .0255, .022), ('head', 'C', (0, .574, .385), (0, .567, .462), .0290, .0175, .014), ('head', 'E', (0, .620, .400), (.0260, .0220, .0380), .02),
    ('headL', 'E', (.034, .594, .356), (.030, .032, .040), .02), ('headL', 'E', (.013, .583, .470), (.0140, .0130, .0200), .010),
    ('earL', 'C', (.043, .650, .324), (.060, .730, .316), .0330, .0065, .012),
    ('armL', 'C', (.052, .395, .168), (.064, .275, .130), .056, .034, .035), ('foreL', 'C', (.064, .275, .130), (.058, .086, .156), .0315, .0190, .014), ('handL', 'C', (.058, .086, .156), (.058, .034, .172), .0190, .0210, .010), ('pawL', 'E', (.058, .0215, .190), (.0255, .0212, .0360), .011),
    ('thighL', 'E', (.052, .385, -.232), (.046, .108, .086), .04), ('thighL', 'C', (.058, .360, -.220), (.066, .275, -.194), .066, .0380, .03), ('shinL', 'C', (.066, .278, -.192), (.060, .145, -.316), .0375, .0185, .018), ('footL', 'C', (.060, .145, -.316), (.058, .036, -.294), .0190, .0195, .010), ('toesL', 'E', (.058, .0212, -.270), (.0245, .0208, .0355), .011),
    ('tail1', 'C', (0, .478, -.318), (0, .500, -.420), .0300, .0265, .035), ('tail2', 'C', (0, .500, -.420), (0, .512, -.510), .0265, .0250, .012), ('tail3', 'C', (0, .512, -.510), (0, .514, -.590), .0250, .0130, .012)],
  eyes=[((.0345, .6275, .3985), .0125)], nose=((0, .5985, .4985), (.0145, .0115, .0100)), ear_in=((.050, .680, .336), .024))
KIND = dict(cat=CAT, dog=DOG)

def grow(D):
  """makes the head bigger around the point where it sits on the neck"""
  o = np.array(D['bones']['head'][1]); k = D['hs']; P = lambda q: tuple((np.array(q)-o)*k+o); L = lambda q: tuple(np.array(q)*k)
  D['shapes'] = [q if q[0][:3] not in ('hea', 'ear') else (q[0], 'E', P(q[2]), L(q[3]), q[4]*k) if q[1] == 'E' else (q[0], 'C', P(q[2]), P(q[3]), q[4]*k, q[5]*k, q[6]*k) for q in D['shapes']]
  D['bones']['ear'] = ('head', P(D['bones']['ear'][1])); D['eyes'] = [(P(c), r*k) for c, r in D['eyes']]; D['nose'] = (P(D['nose'][0]), L(D['nose'][1])); D['ear_in'] = (P(D['ear_in'][0]), D['ear_in'][1]*k); D['hs'] = 1

def expand(D):
  """mirrors everything that belongs to the left side; returns bones [name, parent, pivot] and shapes [bone index, ...]"""
  B = [];
  for n, (par, piv) in D['bones'].items():
    side = piv[0] != 0
    for s in ((1, -1) if side else (0,)):
      nm = n+('L' if s > 0 else 'R' if s < 0 else ''); p = par
      if par and D['bones'][par][1][0] != 0: p = par+('L' if s > 0 else 'R')
      B.append([nm, p, [piv[0]*(s or 1), piv[1], piv[2]]])
  ix = {b[0]: i for i, b in enumerate(B)}; S = []
  for sh in D['shapes']:
    b, k, *q = sh
    if b.endswith('L'):
      for s in (1, -1):
        nm = b[:-1]+('L' if s > 0 else 'R'); nm = nm if nm in ix else b[:-1]; m = lambda v: (v[0]*s, v[1], v[2])
        S.append((ix[nm], k, m(q[0]), q[1] if k == 'E' else m(q[1]), *q[2:]))
    else: S.append((ix[b], k, *q))
  return B, ix, S

def dist(S, P):
  """distances of the points to every single shape"""
  out = np.empty((len(S), len(P)), np.float32)
  for i, s in enumerate(S):
    if s[1] == 'E':
      c, r = np.array(s[2]), np.array(s[3]); q = P-c; k0 = np.sqrt(((q/r)**2).sum(1)); k1 = np.sqrt(((q/r**2)**2).sum(1)); out[i] = np.where(k1 > 1e-9, k0*(k0-1)/np.maximum(k1, 1e-9), -r.min())
    else:
      a, b = np.array(s[2]), np.array(s[3]); ra, rb = s[4], s[5]; d = b-a; q = P-a; ear = ra/max(rb, 1e-6) > 4
      if ear: # flat triangle: thinner along z than across
        q = q*np.array([1, 1, 2.6]); d = d*np.array([1, 1, 2.6])
      t = np.clip((q@d)/(d@d), 0, 1); out[i] = np.sqrt(((q-t[:, None]*d)**2).sum(1))-(ra+(rb-ra)*t)
      if ear: out[i] *= .55
  return out

def field(S, P, D=None):
  D = dist(S, P) if D is None else D; f = D[0].copy()
  for i in range(1, len(S)):
    k = S[i][-1]; h = np.maximum(k-np.abs(f-D[i]), 0)/k; f = np.minimum(f, D[i])-h*h*k*.25
  return f

def grad(S, P, e):
  G = np.empty_like(P)
  for a in range(3): d = np.zeros(3); d[a] = e; G[:, a] = field(S, P+d)-field(S, P-d)
  return G/np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9)

def nets(S, h):
  """surface nets: one vertex per crossed cell, one quad per crossed edge"""
  lo = np.array([1e9]*3); hi = -lo
  for s in S:
    if s[1] == 'E': c, r = np.array(s[2]), np.array(s[3]); lo = np.minimum(lo, c-r); hi = np.maximum(hi, c+r)
    else:
      for p, r in ((s[2], s[4]), (s[3], s[5])): lo = np.minimum(lo, np.array(p)-r); hi = np.maximum(hi, np.array(p)+r)
  lo -= h*3; n = np.ceil((hi+h*3-lo)/h).astype(int); g = [lo[a]+np.arange(n[a])*h for a in range(3)]; X = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3); F = np.empty(len(X), np.float32)
  for i in range(0, len(X), 200000): F[i:i+200000] = field(S, X[i:i+200000])
  F = F.reshape(n); inn = F < 0; cells = np.zeros(n-1, int)
  for d in np.ndindex(2, 2, 2): cells += inn[d[0]:n[0]-1+d[0], d[1]:n[1]-1+d[1], d[2]:n[2]-1+d[2]]
  c = np.argwhere((cells > 0) & (cells < 8)); idx = -np.ones(n-1, int); idx[tuple(c.T)] = np.arange(len(c)); acc = np.zeros((len(c), 3)); cnt = np.zeros(len(c)); corner = [np.array(d) for d in np.ndindex(2, 2, 2)]
  for a in corner:
    for ax in range(3):
      if a[ax]: continue
      b = a.copy(); b[ax] = 1; fa, fb = F[tuple((c+a).T)], F[tuple((c+b).T)]; m = (fa < 0) != (fb < 0); t = np.where(m, fa/(fa-fb+1e-12), 0); p = c+a+t[:, None]*(b-a); acc[m] += p[m]; cnt[m] += 1
  V = lo+acc/cnt[:, None]*h; Q = []
  for ax in range(3):
    u, v = (ax+1) % 3, (ax+2) % 3; s0 = [slice(None)]*3; s1 = [slice(None)]*3; s0[ax] = slice(0, -1); s1[ax] = slice(1, None); m = inn[tuple(s0)] != inn[tuple(s1)]; e = np.argwhere(m); e = e[(e[:, u] > 0) & (e[:, v] > 0) & (e[:, u] < n[u]-1) & (e[:, v] < n[v]-1)]; f = inn[tuple(e.T)]; du = np.zeros(3, int); du[u] = 1; dv = np.zeros(3, int); dv[v] = 1; q = np.stack([idx[tuple((e-du-dv).T)], idx[tuple((e-dv).T)], idx[tuple(e.T)], idx[tuple((e-du).T)]], 1); q[~f] = q[~f][:, ::-1]; Q.append(q)
  Q = np.concatenate(Q); T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); return V, T

def reduce(V, T, n):
  """collapses edges in Blender until n triangles are left"""
  import bpy
  me = bpy.data.meshes.new('a'); me.from_pydata(V.tolist(), [], T.tolist()); o = bpy.data.objects.new('a', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, n/len(T)); m.use_symmetry = True; m.symmetry_axis = 'X'; g = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); g.calc_loop_triangles(); v = np.array([q.co[:] for q in g.vertices]); t = np.array([q.vertices[:] for q in g.loop_triangles]); bpy.data.objects.remove(o); return v, t

def ball(c, r, nu, nv):
  V, T = [], []
  for j in range(nv+1):
    for i in range(nu): a, b = j/nv*np.pi, i/nu*2*np.pi; V.append((np.sin(a)*np.cos(b), np.sin(a)*np.sin(b), np.cos(a)))
  for j in range(nv):
    for i in range(nu): a, b, d, e = j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+i, (j+1)*nu+(i+1) % nu; T += [(a, d, b), (b, d, e)]
  N = np.array(V); return N*np.array(r)+np.array(c), N, np.array(T)

def build(kind):
  D = KIND[kind]; grow(D); B, ix, S = expand(D); V0, T0 = nets(S, D['h']); L = []
  for lv, n in enumerate(D['tris']):
    v, t = reduce(V0, T0, n); f = field(S, v); g = grad(S, v, D['h']*.5); v = v-g*f[:, None]*.9; N = grad(S, v, D['h']*.6); d = dist(S, v); w = np.exp(-(d-d.min(0))/D['kw']); W = np.zeros((len(v), len(B)), np.float32)
    for i, s in enumerate(S): W[:, s[0]] += w[i]
    ao = np.ones(len(v))
    for q in (1, 2.5, 5, 9): e = D['h']*q*1.6; ao -= np.clip(e-field(S, v+N*e), 0, e)/e*(.34/q**.35)
    ao = np.clip(ao, .12, 1); mat = np.zeros(len(v)); (ec, er) = D['ear_in']
    for s in (1, -1): c = np.array(ec)*[s, 1, 1]; m = (np.linalg.norm((v-c)*[1, .55, 1], axis=1) < er) & (N[:, 2] > .55) & (v[:, 1] > ec[1]-er*1.1); mat[m] = 3
    P, NN, WW, A, M, TT = [v], [N], [W], [ao], [mat], [t]; o = len(v)
    if lv < 2:
      for c, r in D['eyes']:
        for s in (1, -1):
          a, b, q = ball(np.array(c)*[s, 1, 1], (r,)*3, 12-lv*4, 7-lv*3); ww = np.zeros((len(a), len(B)), np.float32); ww[:, ix['head']] = 1; P.append(a); NN.append(b); WW.append(ww); A.append(np.ones(len(a))); M.append(np.full(len(a), 1.)); TT.append(q+o); o += len(a)
      c, r = D['nose']; a, b, q = ball(c, r, 10-lv*3, 6-lv*2); ww = np.zeros((len(a), len(B)), np.float32); ww[:, ix['head']] = 1; P.append(a); NN.append(b); WW.append(ww); A.append(np.ones(len(a))); M.append(np.full(len(a), 2.)); TT.append(q+o); o += len(a)
    P, NN, WW, A, M, TT = map(np.concatenate, (P, NN, WW, A, M, TT)); top = np.argsort(-WW, 1)[:, :4]; tw = np.take_along_axis(WW, top, 1); tw /= tw.sum(1, keepdims=True); tw[tw < .04] = 0; tw /= tw.sum(1, keepdims=True); L.append(dict(p=P, n=NN, i=top, w=tw, a=A, m=M, t=TT)); print(kind, 'level', lv, len(P), 'points', len(TT), 'triangles')
  return B, L

def pack(out):
  bufs, raw, meta = {}, b'', {}
  def add(n, a):
    nonlocal raw; bufs[n] = dict(o=len(raw), n=a.nbytes, t={'int16':'i16', 'uint16':'u16', 'uint8':'u8', 'int8':'i8'}[a.dtype.name], s=list(a.shape), d=0); w = a.itemsize; u = np.frombuffer(a.tobytes(), np.uint8); raw += (np.concatenate([u[k::w] for k in range(w)]) if w > 1 else u).tobytes()
  for k in KIND:
    B, L = build(k); meta[k] = dict(bones=[[n, next((i for i, b in enumerate(B) if b[0] == p), -1), [round(x, 4) for x in v]] for n, p, v in B], eye=[*KIND[k]['eyes'][0][0], KIND[k]['eyes'][0][1]], nose=[*KIND[k]['nose'][0]])
    for i, l in enumerate(L):
      add(f'{k}{i}p', np.round(np.c_[l['p']*20000, np.zeros(len(l['p']))]).astype(np.int16)); add(f'{k}{i}n', np.round(np.c_[l['n']*127, np.zeros(len(l['n']))]).astype(np.int8)); add(f'{k}{i}b', l['i'].astype(np.uint8)); w = np.round(l['w']*255).astype(int); w[:, 0] += 255-w.sum(1); add(f'{k}{i}w', w.astype(np.uint8)); add(f'{k}{i}c', np.round(np.c_[l['a']*255, l['m']]).astype(np.uint8)); add(f'{k}{i}t', l['t'].astype(np.uint16).reshape(-1))
  z = zlib.compressobj(9, zlib.DEFLATED, -15); s = z.compress(raw)+z.flush(); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump(dict(meta=meta, z=base64.b64encode(s).decode(), bufs=bufs), open(out, 'w'), separators=(',', ':')); print(out, os.path.getsize(out)//1024, 'KB')

def view(kind, out, lv=0):
  """painter's picture from the side, three quarters and the front"""
  from PIL import Image, ImageDraw
  B, L = build(kind); l = L[lv]; P, T, N = l['p'], l['t'], l['n']; W, H = 1080, 420; im = Image.new('RGB', (W, H), (196, 200, 204)); dr = ImageDraw.Draw(im); size = np.ptp(P[:, 2]); sc = 330/size; mid = (P.min(0)+P.max(0))/2; sun = np.array([.5, .75, .45]); sun = sun/np.linalg.norm(sun)
  for k, (yaw, cx) in enumerate(((90, 200), (42, 560), (0, 900))):
    a = np.radians(yaw); c, s = np.cos(a), np.sin(a); q = P-mid; x = q[:, 0]*c-q[:, 2]*s; z = q[:, 0]*s+q[:, 2]*c; y = q[:, 1]; t = T[np.argsort(z[T].mean(1))]; sh = .28+.72*np.clip(N@sun, 0, 1); sh = sh*(.35+.65*l['a'])
    for tri in t:
      m = l['m'][tri].max(); col = np.array([[205, 150, 95], [40, 60, 30], [70, 40, 40], [220, 160, 150]][int(m)]); v = sh[tri].mean(); dr.polygon([(cx+x[i]*sc, H*.52-y[i]*sc) for i in tri], fill=tuple(int(min(255, u*v*1.15)) for u in col))
  im.save(out)

if __name__ == '__main__':
  if sys.argv[1] == 'view': view(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 0)
  else: pack(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'game/assets/life/animals.pack.json'))
