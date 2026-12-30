#!/usr/bin/env python3
"""Police horse for js/crowd/horses.js, sculpted like the cats and dogs (tools/life/animals.py): softly joined shapes, surface nets, reduced in Blender, weights and shade from the same shapes.
   bvenv/bin/python -I tools/event/horse.py build               -> game/assets/event/horse.pack.json
   bvenv/bin/python -I tools/event/horse.py view out.png [0|1]  (quick picture without a browser)
Metres, x = left, y = up, z = where it looks; 1.63 m at the withers. Leg shapes are given once for the left side."""
import base64, importlib.util, json, os, sys, zlib
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
q = importlib.util.spec_from_file_location('animals', os.path.join(ROOT, 'tools/life/animals.py')); A = importlib.util.module_from_spec(q); q.loader.exec_module(A)
# ellipsoids may be turned around the x axis: (bone, 'E', centre, radii, pitch in degrees, softness), + = nose down
plain = A.dist
def dist(S, P):
  out = np.empty((len(S), len(P)), np.float32); tilt = lambda s: s[1] == 'E' and len(s) == 6; idx = [i for i, s in enumerate(S) if not tilt(s)]; out[idx] = plain([S[i] for i in idx], P)
  for i, s in enumerate(S):
    if not tilt(s): continue
    c, r, a = np.array(s[2]), np.array(s[3]), np.radians(s[4]); q = P-c; y = q[:, 1]*np.cos(a)+q[:, 2]*np.sin(a); z = q[:, 2]*np.cos(a)-q[:, 1]*np.sin(a); q = np.stack([q[:, 0], y, z], 1); k0 = np.sqrt(((q/r)**2).sum(1)); k1 = np.sqrt(((q/r**2)**2).sum(1)); out[i] = np.where(k1 > 1e-9, k0*(k0-1)/np.maximum(k1, 1e-9), -r.min())
  return out
A.dist = dist
HORSE = dict(
  h=.0165, kw=.05, tris=(5200, 1500),
  bones=dict(hip=(None, (0, 1.36, -.46)), chest=('hip', (0, 1.36, -.12)), neck=('chest', (0, 1.42, .50)), neck2=('neck', (0, 1.76, .82)), head=('neck2', (0, 2.00, 1.03)),
    tail1=('hip', (0, 1.50, -.80)), tail2=('tail1', (0, 1.20, -.95)), tail3=('tail2', (0, .88, -.98)), ear=('head', (.055, 2.12, 1.05)),
    arm=('chest', (.16, 1.12, .44)), fore=('arm', (.165, .94, .36)), hand=('fore', (.150, .505, .405)), paw=('hand', (.148, .165, .385)),
    thigh=('hip', (.15, 1.30, -.50)), shin=('thigh', (.205, .98, -.34)), foot=('shin', (.165, .575, -.66)), toes=('foot', (.158, .170, -.60))),
  shapes=[
    # barrel, belly, croup, withers, breast
    ('hip', 'E', (0, 1.325, -.50), (.255, .285, .335), -6, .12), ('hip', 'E', (.0, 1.42, -.60), (.20, .20, .22), .12), ('chest', 'E', (0, 1.265, -.12), (.285, .300, .46), 4, .14), ('chest', 'E', (0, 1.255, .22), (.262, .345, .33), .14), ('chest', 'C', (0, 1.475, -.42), (0, 1.505, .22), .125, .120, .14), ('chest', 'C', (0, 1.52, .30), (0, 1.55, .36), .085, .075, .14), ('chest', 'E', (0, 1.17, .50), (.215, .235, .185), .11),
    # neck: crest, middle and throat, deep and narrow
    ('neck', 'C', (0, 1.42, .40), (0, 1.80, .80), .185, .130, .12), ('neck', 'C', (0, 1.27, .55), (0, 1.64, .85), .165, .100, .12), ('neck2', 'C', (0, 1.80, .80), (0, 2.03, 1.01), .120, .088, .07), ('neck2', 'C', (0, 1.66, .86), (0, 1.86, 1.03), .098, .082, .07), ('neck', 'C', (0, 1.56, .38), (0, 1.93, .80), .060, .050, .08), ('neck2', 'C', (0, 1.93, .80), (0, 2.09, .99), .050, .040, .06),
    # head: skull, long nose, jaw, nostrils, lips
    ('head', 'E', (0, 2.035, 1.085), (.088, .085, .105), .05), ('head', 'C', (0, 1.985, 1.150), (0, 1.745, 1.400), .084, .056, .04), ('head', 'E', (0, 1.690, 1.440), (.058, .062, .066), .04), ('head', 'C', (0, 1.900, 1.115), (0, 1.690, 1.345), .070, .036, .045), ('head', 'E', (0, 1.645, 1.405), (.040, .032, .046), .025),
    ('headL', 'E', (.042, 1.905, 1.115), (.052, .105, .098), .05), ('headL', 'E', (.062, 2.020, 1.165), (.024, .024, .034), .02), ('headL', 'E', (.034, 1.690, 1.478), (.020, .026, .022), .018),
    ('earL', 'C', (.052, 2.110, 1.055), (.066, 2.262, 1.075), .036, .007, .022),
    # fore leg: shoulder, upper arm, forearm, knee, cannon, fetlock, pastern, hoof
    ('chest', 'E', (.150, 1.30, .36), (.105, .27, .165), 26, .10), ('chest', 'E', (-.150, 1.30, .36), (.105, .27, .165), 26, .10), ('armL', 'C', (.165, 1.13, .47), (.165, .95, .36), .115, .092, .08), ('foreL', 'C', (.165, .93, .365), (.152, .56, .402), .083, .048, .05), ('foreL', 'E', (.160, .84, .395), (.062, .125, .080), .05),
    ('handL', 'E', (.150, .515, .410), (.047, .062, .050), .025), ('handL', 'C', (.149, .47, .398), (.148, .20, .384), .0335, .0305, .02), ('handL', 'C', (.149, .45, .368), (.148, .20, .352), .0180, .0200, .02), ('handL', 'E', (.148, .172, .380), (.0400, .0410, .0440), .02), ('pawL', 'C', (.148, .150, .390), (.148, .085, .440), .0330, .0390, .015), ('pawL', 'C', (.148, .078, .446), (.148, .040, .456), .0500, .0600, .012),
    # hind leg: thigh, stifle, gaskin, hock, cannon, fetlock, pastern, hoof
    ('thighL', 'E', (.135, 1.18, -.48), (.115, .310, .230), 14, .10), ('thighL', 'C', (.150, 1.12, -.42), (.190, .985, -.345), .135, .095, .08), ('shinL', 'C', (.188, .965, -.365), (.168, .620, -.630), .098, .050, .06), ('shinL', 'C', (.165, .88, -.555), (.165, .650, -.695), .060, .028, .06),
    ('footL', 'E', (.165, .585, -.660), (.046, .068, .058), .025), ('footL', 'C', (.165, .53, -.655), (.158, .205, -.612), .0385, .0325, .02), ('footL', 'C', (.165, .54, -.692), (.158, .205, -.645), .0200, .0200, .02), ('footL', 'E', (.158, .178, -.612), (.0410, .0420, .0450), .02), ('toesL', 'C', (.158, .155, -.600), (.158, .088, -.552), .0340, .0390, .015), ('toesL', 'C', (.158, .078, -.546), (.158, .040, -.536), .0490, .0580, .012),
    # tail
    ('tail1', 'C', (0, 1.505, -.79), (0, 1.40, -.90), .050, .052, .05), ('tail1', 'C', (0, 1.40, -.90), (0, 1.20, -.955), .052, .070, .04), ('tail2', 'C', (0, 1.20, -.955), (0, .88, -.980), .070, .078, .04), ('tail3', 'C', (0, .88, -.980), (0, .52, -.975), .078, .030, .04)],
  eyes=[((.0735, 2.018, 1.172), .0205)])
A.KIND['horse'] = HORSE

def build():
  D = HORSE; B, ix, S = A.expand(D); V0, T0 = A.nets(S, D['h']); L = []; print('surface', len(V0), len(T0), V0.min(0).round(2), V0.max(0).round(2))
  for lv, n in enumerate(D['tris']):
    v, t = A.reduce(V0, T0, n); f = A.field(S, v); g = A.grad(S, v, D['h']*.5); v = v-g*f[:, None]*.9; N = A.grad(S, v, D['h']*.6); d = A.dist(S, v); w = np.exp(-(d-d.min(0))/D['kw']); W = np.zeros((len(v), len(B)), np.float32)
    for i, s in enumerate(S): W[:, s[0]] += w[i]
    ao = np.ones(len(v))
    for q in (1, 2.5, 5, 9): e = D['h']*q*1.6; ao -= np.clip(e-A.field(S, v+N*e), 0, e)/e*(.34/q**.35)
    P, NN, WW, AO, M, TT = [v], [N], [W], [np.clip(ao, .15, 1)], [np.zeros(len(v))], [t]; o = len(v)
    def add(a, b, q, ww, m, shade=1.):
      nonlocal o; P.append(np.array(a, float)); NN.append(np.array(b, float)); WW.append(ww); AO.append(np.full(len(a), shade)); M.append(np.full(len(a), float(m))); TT.append(np.array(q)+o); o += len(a)
    def on(n, *bones):
      ww = np.zeros((n, len(B)), np.float32)
      for b in bones: ww[:, ix[b]] = 1/len(bones)
      return ww
    if lv == 0:
      for c, r in D['eyes']:
        for s in (1, -1): a, b, q = A.ball(np.array(c)*[s, 1, 1], (r,)*3, 10, 6); add(a, b, q, on(len(a), 'head'), 1)
    for part in tack(lv): add(*part[:3], part[3](len(part[0]), ix, len(B)), part[4], part[5])
    P, NN, WW, AO, M, TT = map(np.concatenate, (P, NN, WW, AO, M, TT)); top = np.argsort(-WW, 1)[:, :4]; tw = np.take_along_axis(WW, top, 1); tw /= tw.sum(1, keepdims=True); tw[tw < .04] = 0; tw /= tw.sum(1, keepdims=True); L.append(dict(p=P, n=NN, i=top, w=tw, a=AO, m=M, t=TT)); print('level', lv, len(P), 'points', len(TT), 'triangles')
  return B, L

def tube(pts, r, sides=5, flat=1.):
  """a strap or a rope along points; flat < 1 = a band that lies on the skin"""
  Q = np.array(pts, float); r = np.broadcast_to(np.array(r, float), (len(Q),)); V, N, T = [], [], []; T0 = np.gradient(Q, axis=0); T0 /= np.linalg.norm(T0, axis=1, keepdims=True); u = np.cross(T0[0], [0, 1, 0] if abs(T0[0][1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u)
  for k in range(len(Q)):
    u = u-T0[k]*(u@T0[k]); u /= np.linalg.norm(u); w = np.cross(T0[k], u)
    for i in range(sides): a = i/sides*2*np.pi; n = u*np.cos(a)+w*np.sin(a)*flat; V.append(Q[k]+n*r[k]); N.append(n/np.linalg.norm(n))
  for k in range(len(Q)-1):
    for i in range(sides): a, b, c, d = k*sides+i, k*sides+(i+1) % sides, (k+1)*sides+i, (k+1)*sides+(i+1) % sides; T += [(a, c, b), (b, c, d)]
  return np.array(V), np.array(N), np.array(T)

def curve(pts, n):
  Q = np.array(pts, float); t = np.linspace(0, len(Q)-1, n); out = []
  for x in t: i = min(int(x), len(Q)-2); f = x-i; p = [Q[max(i-1, 0)], Q[i], Q[i+1], Q[min(i+2, len(Q)-1)]]; out.append(.5*((2*p[1])+(-p[0]+p[2])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f*f+(-p[0]+3*p[1]-3*p[2]+p[3])*f**3))
  return np.array(out)

def skin(p, S, out=.006):
  """moves points along the slope of the shape until they lie on the skin (or `out` metres above it)"""
  p = np.array(p, float); one = p.ndim == 1; p = p[None] if one else p
  for _ in range(5): p -= A.grad(S, p, .01)*(A.field(S, p)-out)[:, None]
  return p[0] if one else p

def tack(lv):
  """saddle, girth, stirrups, bridle and reins, mane and forelock: material 2 = leather, 3 = metal, 4 = hair"""
  _, _, S = A.expand(HORSE); G = []; n = 1 if lv else 2; w1 = lambda *b: (lambda k, ix, m: np.array([[1/len(b) if j in [ix[x] for x in b] else 0 for j in range(m)]]*k, np.float32)); body = w1('chest')
  # saddle: a seat between two bows, flaps down the sides
  U, W = (9, 7) if lv else (15, 11); V, T, O = [], [], []
  for j in range(W):
    for i in range(U):
      a = (i/(U-1)-.5)*2; z = -.33+j/(W-1)*.56; e = abs(a); hgt = .055+.085*(abs((z+.05)/.28)**2.6)*(1-e**2) if e < .5 else .03; ang = a*1.32; r = .5; c = np.array([np.sin(ang)*r, 1.36+np.cos(ang)*r, z+(.07*e if z > -.05 else -.02*e)]); V.append(c); O.append(max(.012, hgt*(1-smooth(.35, .62, e))+.016))
  for j in range(W-1):
    for i in range(U-1): a = j*U+i; T += [(a, a+U, a+1), (a+1, a+U, a+U+1)]
  V, T = skin(V, S, np.array(O)), np.array(T); N = np.zeros_like(V); f = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); [np.add.at(N, T[:, k], f) for k in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
  if N[(W//2)*U+U//2][1] < 0: N, T = -N, T[:, ::-1]
  G.append((V, N, T, body, 2, .9))
  if lv: return G
  for s in (1, -1): # stirrup leather and iron
    top = skin((.30*s, 1.42, .03), S, .03); foot = np.array([.385*s, .80, .05]); G.append((*tube(curve([top, (.375*s, 1.18, .035), foot+[0, .13, 0]], 5), .011, 4, .4), body, 2, .8)); a = np.linspace(0, 2*np.pi, 9); G.append((*tube(np.stack([foot[0]+np.sin(a)*.062, foot[1]+.065+np.cos(a)*.072, np.full(9, foot[2])], 1), .009, 4), body, 3, 1.))
  ring = skin([(np.sin(a)*.40, 1.24+np.cos(a)*.42, .10) for a in np.linspace(0, 2*np.pi, 17)], S, .008); G.append((*tube(ring, .022, 4, .35), body, 2, .8)) # girth
  bre = skin([(.27, 1.34, .16), (.235, 1.26, .40), (.14, 1.20, .60), (0, 1.17, .70), (-.14, 1.20, .60), (-.235, 1.26, .40), (-.27, 1.34, .16)], S, .008); G.append((*tube(curve(bre, 13), .018, 4, .35), body, 2, .85))
  head = w1('head')
  def band(c, d, r, k=11): # a strap around the head: centre, direction of its axis
    d = np.array(d, float); d /= np.linalg.norm(d); x = np.array([1., 0, 0]); y = np.cross(d, x); pts = skin([np.array(c)+x*np.cos(a)*.14+y*np.sin(a)*.16 for a in np.linspace(0, 2*np.pi, k)], S, .005)
    G.append((*tube(pts, r, 4, .4), head, 2, .9))
  ax = np.array([0, -.70, .72]); band((0, 1.755, 1.33), ax, .013); band((0, 1.985, 1.10), (0, .35, .94), .013)
  for s in (1, -1): # cheek pieces, bit, reins to the hands of the rider
    ch = skin([(.085*s, 2.06, 1.06), (.09*s, 1.93, 1.14), (.07*s, 1.79, 1.27), (.05*s, 1.70, 1.385)], S, .005); G.append((*tube(ch, .011, 4, .4), head, 2, .9)); bit = ch[-1]; a = np.linspace(0, 2*np.pi, 8); G.append((*tube(np.stack([np.full(8, bit[0]+.004*s), bit[1]+np.sin(a)*.030, bit[2]+np.cos(a)*.030], 1), .006, 4), head, 3, 1.))
    pts = curve([bit, (.13*s, 1.60, 1.02), (.10*s, 1.72, .55), (.055*s, 1.88, .22)], 9); V, N, T = tube(pts, .0075, 4); k = np.repeat(np.linspace(0, 1, 9), 4); G.append((V, N, T, (lambda k: lambda n, ix, m: np.array([[(1-x if j == ix['head'] else x if j == ix['chest'] else 0) for j in range(m)] for x in k], np.float32))(k), 2, .9))
  # mane: overlapping locks that fall to the right side of the neck, forelock
  cr = curve([(0, 1.60, .36), (0, 1.80, .58), (0, 1.99, .80), (0, 2.13, .99), (0, 2.135, 1.09)], 15); rng = np.random.default_rng(4)
  K = [(i, c, s, l*(.8+rng.random()*.45), rng.random()) for i, c in enumerate(cr) for s, l in ((-1, .27), (1, .10))]; B1 = skin([c+[s*.09, -l*.45, .02] for i, c, s, l, z in K], S, .022); B2 = skin([c+[s*.13, -l, .05+z*.04] for i, c, s, l, z in K], S, .020)
  for (i, c, s, l, z), b, e in zip(K, B1, B2):
      a = c+[0, .012, 0]; V, N, T = tube(curve([a, b, e], 4), [.034, .040, .032, .006], 5, .42); x = min(1., i/(len(cr)-1)*1.25); G.append((V, N, T, (lambda x: lambda n, ix, m: np.array([[max(0, 1-2*x) if j == ix['neck'] else max(0, 1-abs(2*x-1)) if j == ix['neck2'] else max(0, 2*x-1) if j == ix['head'] else 0 for j in range(m)]]*n, np.float32))(x), 4, .75))
  G.append((*tube(curve([(0, 2.13, 1.08), (.01, 2.09, 1.19), (.0, 2.00, 1.25)], 4), [.030, .036, .028, .006], 5, .5), head, 4, .85))
  return G
def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def pack(out):
  bufs, raw = {}, b''
  def add(n, a):
    nonlocal raw; bufs[n] = dict(o=len(raw), n=a.nbytes, t={'int16':'i16', 'uint16':'u16', 'uint8':'u8', 'int8':'i8'}[a.dtype.name], s=list(a.shape), d=0); w = a.itemsize; u = np.frombuffer(a.tobytes(), np.uint8); raw += (np.concatenate([u[k::w] for k in range(w)]) if w > 1 else u).tobytes()
  B, L = build(); meta = dict(bones=[[n, next((i for i, b in enumerate(B) if b[0] == p), -1), [round(x, 4) for x in v]] for n, p, v in B], eye=[*HORSE['eyes'][0][0], HORSE['eyes'][0][1]])
  for i, l in enumerate(L):
    add(f'{i}p', np.round(np.c_[l['p']*12000, np.zeros(len(l['p']))]).astype(np.int16)); add(f'{i}n', np.round(np.c_[l['n']*127, np.zeros(len(l['n']))]).astype(np.int8)); add(f'{i}b', l['i'].astype(np.uint8)); w = np.round(l['w']*255).astype(int); w[:, 0] += 255-w.sum(1); add(f'{i}w', w.astype(np.uint8)); add(f'{i}c', np.round(np.c_[l['a']*255, l['m']]).astype(np.uint8)); add(f'{i}t', l['t'].astype(np.uint16).reshape(-1))
  z = zlib.compressobj(9, zlib.DEFLATED, -15); s = z.compress(raw)+z.flush(); json.dump(dict(meta=meta, z=base64.b64encode(s).decode(), bufs=bufs), open(out, 'w'), separators=(',', ':')); print(out, os.path.getsize(out)//1024, 'KB')

def view(out, lv=0):
  """painter's picture from the side, three quarters and the front"""
  from PIL import Image, ImageDraw
  B, L = build(); l = L[lv]; P, T, N = l['p'], l['t'], l['n']; W, H = 1100, 460; im = Image.new('RGB', (W, H), (196, 200, 204)); dr = ImageDraw.Draw(im); sc = 168; mid = np.array([0, 1.13, .2]); sun = np.array([.5, .75, .45]); sun = sun/np.linalg.norm(sun); COL = [[132, 84, 50], [20, 14, 12], [58, 36, 24], [190, 190, 195], [30, 24, 22]]
  for yaw, cx in ((90, 230), (40, 620), (0, 940)):
    a = np.radians(yaw); c, s = np.cos(a), np.sin(a); q = P-mid; x = q[:, 0]*c-q[:, 2]*s; z = q[:, 0]*s+q[:, 2]*c; y = q[:, 1]; t = T[np.argsort(z[T].mean(1))]; sh = .30+.70*np.clip(N@np.array([sun[0]*c+sun[2]*s, sun[1], sun[2]*c-sun[0]*s]), 0, 1); sh = sh*(.4+.6*l['a'])
    for tri in t:
      if (x[tri[1]]-x[tri[0]])*(y[tri[2]]-y[tri[0]])-(x[tri[2]]-x[tri[0]])*(y[tri[1]]-y[tri[0]]) < 0: continue
      v = sh[tri].mean(); dr.polygon([(cx+x[i]*sc, H*.53-y[i]*sc) for i in tri], fill=tuple(int(min(255, u*v*1.25)) for u in COL[int(l['m'][tri].max())]))
  im.save(out)

if __name__ == '__main__':
  if os.environ.get('COARSE'): HORSE['h'] = float(os.environ['COARSE']) # quick look
  if sys.argv[1] == 'view': view(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0)
  else: pack(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'game/assets/event/horse.pack.json'))
