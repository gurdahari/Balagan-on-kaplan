"""straightened view along a centre line: columns = offset to the right of the line (m), rows = distance along it (m, growing downwards)
 venv/python strip.py NAME s0 s1 o0 o1 out.jpg [--year 2026] [--gamma 1.3] [--trace f.json] [--clahe 3] [--size 1600]"""
import sys, math, os, json, argparse
sys.path.insert(0, '/home/user/balagan/tools/map/trace/kaplan_src')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from lines import CL, SV
LAT0, LON0 = 32.0728, 34.7862; KX = math.cos(math.radians(LAT0))*111319.49; KY = 110902.0
G = '/tmp/claude-0/s/565722510795/scratchpad/gis/'
a = argparse.ArgumentParser(); a.add_argument('name'); a.add_argument('box', type=float, nargs=4); a.add_argument('out'); a.add_argument('--year', default='2026'); a.add_argument('--gamma', type=float, default=1.3); a.add_argument('--trace'); a.add_argument('--clahe', type=float, default=0); a.add_argument('--size', type=int, default=1600); a.add_argument('--gis', action='store_true')
argv = [' '+v if v.startswith('-') and v[1:2].isdigit() else v for v in sys.argv[1:]]; n = a.parse_args(argv); s0, s1, o0, o1 = n.box
v = SV(n.name, s0, o0, o1, n.size, s1); W = n.size; H = round(((o1-o0) if v.h else (s1-s0))*v.k)
# map coordinates of every pixel (computed on a coarse grid, then interpolated)
gx = np.linspace(0, W, W//16+1); gy = np.linspace(0, H, H//16+1)
P = np.array([[v.p(x, y) for x in gx] for y in gy])          # rows, cols, 2
def up(Z): return np.asarray(Image.fromarray(Z.astype(np.float32), 'F').resize((W, H), Image.BILINEAR, box=(0.5, 0.5, Z.shape[1]-.5, Z.shape[0]-.5)))
X, Y = up(P[..., 0]), up(P[..., 1])
z = 21; k = 2**z; lo, la = X/KX+LON0, Y/KY+LAT0; TX = (lo+180)/360*k*256; TY = (1-np.arcsinh(np.tan(np.radians(la.astype(np.float64))))/math.pi)/2*k*256; TX = TX.astype(np.float64)
lo = P[..., 0]/KX+LON0; la = P[..., 1]/KY+LAT0; tx = (lo+180)/360*k*256; ty = (1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*k*256      # precise on the coarse grid
bx, by = math.floor(tx.min()/256), math.floor(ty.min()/256); TX = up(tx-bx*256); TY = up(ty-by*256); NX, NY = int(TX.max()//256)+1, int(TY.max()//256)+1
im = np.zeros((NY*256, NX*256, 3), np.uint8); miss = 0
for i in range(NX):
    for j in range(NY):
        f = f'{G}tiles/{n.year}/{z}/{bx+i}_{by+j}'
        try: im[j*256:j*256+256, i*256:i*256+256] = np.asarray(Image.open(f).convert('RGB'))
        except Exception: miss += 1
u = np.clip(TX-.5, 0, NX*256-2); w = np.clip(TY-.5, 0, NY*256-2); i = u.astype(int); j = w.astype(int); fu = (u-i)[..., None]; fw = (w-j)[..., None]
A = (im[j, i]*(1-fu)+im[j, i+1]*fu)*(1-fw)+(im[j+1, i]*(1-fu)+im[j+1, i+1]*fu)*fw
A = 255*(A/255)**(1/n.gamma); img = Image.fromarray(A.astype(np.uint8))
if n.clahe:
    A = np.asarray(img).astype(np.float32); L = A.mean(2); bl = lambda q, r: np.asarray(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
    R = n.clahe*v.k; m = bl(L, R); sd = np.sqrt(np.maximum(bl((L-m)**2/64, R)*64, 9)); g = np.clip((L-m)/sd*48+128, 0, 255); img = Image.fromarray(np.clip(A*(g/np.maximum(L, 6))[..., None], 0, 255).astype(np.uint8))
D = ImageDraw.Draw(img, 'RGBA'); f = ImageFont.load_default(15)
for o in range(math.ceil(o0), math.floor(o1)+1):
    c = (255, 255, 255, 70 if o % 5 == 0 else 14)
    if v.h: y = (o1-o)*v.k; D.line([(0, y), (W, y)], fill=c)
    else: x = (o-o0)*v.k; D.line([(x, 0), (x, H)], fill=c)
for s in range(math.ceil(s0/5)*5, math.floor(s1)+1, 5):
    y = (s-s0)*v.k; c = (255, 255, 255, 90 if s % 10 == 0 else 40); D.line([(y, 0), (y, H)] if v.h else [(0, y), (W, y)], fill=c)
if n.gis or n.trace:
    q = lambda p: v.inv(*p)
    if n.gis:
        for b in json.load(open(G+'l513.json')):
            for r in (b.get('geometry') or {}).get('rings', []):
                e = [((x-LON0)*KX, (y-LAT0)*KY) for x, y, *_ in r]
                if any(v.near(p) for p in e): D.line([q(p) for p in e], fill=(255, 0, 255, 230), width=2)
    if n.trace:
        J = json.load(open(n.trace)); dr = lambda P, c, w=2: D.line([q(p) for p in P], fill=c, width=w) if any(v.near(p) for p in P) else None
        dn = lambda P: [p for a, b in zip(P, P[1:]) for p in [tuple(np.array(a)+(np.array(b)-np.array(a))*t) for t in np.arange(0, 1, min(1, 3/max(.01, math.dist(a, b))))]]+[P[-1]]
        for o in J.get('area', []): dr(dn(o['r']+o['r'][:1]), (0, 255, 255, 200), 1)
        for o in J.get('road', []):
            for r in [o['r']]+o.get('h', []): dr(dn(r+r[:1]), (255, 40, 40, 255))
        for o in J.get('line', []): dr(dn(o['p']), (255, 255, 0, 255) if o['k'] == 'yellow' else (255, 255, 255, 255), 1)
        for o in J.get('lane', [])+J.get('lowlane', []): dr(dn(o['p']), (80, 160, 255, 255), 1)
        for o in J.get('wall', []): dr(dn(o['p']), (255, 130, 0, 255))
        for o in J.get('low', []): dr(dn(o['r']+o['r'][:1]), (200, 80, 255, 255))
        for o in J.get('lowroad', []):
            for r in [o['r']]+o.get('h', []): dr(dn(r+r[:1]), (255, 120, 40, 255))
        for o in J.get('lowarea', []): dr(dn(o['r']+o['r'][:1]), (0, 200, 160, 255), 1)
        for o in J.get('lowline', []): dr(dn(o['p']), (255, 255, 120, 255), 1)
        for o in J.get('mouth', []): dr(dn(o['p']), (255, 0, 0, 255), 6)
        for o in J.get('paint', []): dr(dn(o['r']+o['r'][:1]), (180, 255, 120, 255), 1)
        for x, y, th, kk in J.get('arrow', []):
            if v.near((x, y)): e = q((x, y)); D.ellipse((e[0]-3, e[1]-3, e[0]+3, e[1]+3), fill=(255, 0, 255, 255)); D.text((e[0]+4, e[1]-8), kk, fill=(255, 120, 255, 255), font=f)
        for x, y, th, kk in J.get('obj', []):
            if v.near((x, y)): e = q((x, y)); D.ellipse((e[0]-3, e[1]-3, e[0]+3, e[1]+3), fill=(255, 0, 120, 255)); D.text((e[0]+4, e[1]-8), kk[:7], fill=(255, 180, 220, 255), font=f)
T = lambda x, y, t, c: D.text((x, y), t, fill=c, font=f, stroke_width=1, stroke_fill=(0, 0, 0, 255))
for o in range(math.ceil(o0/5)*5, math.floor(o1)+1, 5):
    if v.h:
        for xx in (2, W-30, W//2): T(xx, (o1-o)*v.k+1, str(o), (255, 255, 0, 255))
    else:
        for yy in (1, H-17, H//2): T((o-o0)*v.k+2, yy, str(o), (255, 255, 0, 255))
for s in range(math.ceil(s0/5)*5, math.floor(s1)+1, 5):
    x, y = v.line_at(s); t = f's{s} ({x:.0f},{y:.0f})'
    if v.h: T((s-s0)*v.k+2, 18, f's{s}', (0, 255, 255, 255)); T((s-s0)*v.k+2, H-34, f'{x:.0f},{y:.0f}', (0, 255, 255, 255))
    else: T(2, (s-s0)*v.k+1, t, (0, 255, 255, 255))
img.save(n.out, quality=90); print(img.size, 'px/m', round(v.k, 2), 'missing tiles', miss)
