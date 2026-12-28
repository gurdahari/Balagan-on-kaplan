"""Look at the municipality's aerial photo of a map rectangle (reference for tracing only: photos are never stored in the repo or the game).
  python3 aerial.py x0 y0 x1 y1 out.jpg [--z 20] [--year 2026] [--grid 10] [--trace trace/kaplan.json ...] [--gis]
Coordinates are map metres (x east, y north). z 20 = 13 cm per pixel, z 21 = 6 cm. --trace draws your JSON on top, --gis draws the municipal
building outlines (magenta), trees (green rings) and lamp posts (yellow dots)."""
import sys, math, subprocess, os, json, argparse
from PIL import Image, ImageDraw, ImageFont
LAT0, LON0 = 32.0728, 34.7862; KX = math.cos(math.radians(LAT0))*111319.49; KY = 110902.0
G = os.environ.get('GISDATA', '/tmp/claude-0/s/565722510795/scratchpad/gis/')
a = argparse.ArgumentParser(); a.add_argument('box', type=float, nargs=4); a.add_argument('out'); a.add_argument('--z', type=int, default=20); a.add_argument('--year', default='2026'); a.add_argument('--grid', type=float, default=10); a.add_argument('--trace', nargs='*', default=[]); a.add_argument('--gis', action='store_true'); a.add_argument('--size', type=int, default=1600)
# allow negative numbers as positionals
argv = sys.argv[1:]; n = a.parse_args([' '+v if v.startswith('-') and v[1:2].isdigit() else v for v in argv]); x0, y0, x1, y1 = n.box
def tile(x, y):
    lo, la = x/KX+LON0, y/KY+LAT0; k = 2**n.z; return (lo+180)/360*k, (1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*k
tx0, ty1 = tile(x0, y0); tx1, ty0 = tile(x1, y1); X0, X1, Y0, Y1 = int(tx0), int(tx1), int(ty0), int(ty1); d = f'{G}tiles/{n.year}/{n.z}'; os.makedirs(d, exist_ok=True)
T = [(x, q) for x in range(X0, X1+1) for q in range(Y0, Y1+1)]
if len(T) > 400: sys.exit(f'{len(T)} tiles: ask for a smaller rectangle or a lower --z')
need = [(x, q) for x, q in T if not (os.path.exists(f'{d}/{x}_{q}') and os.path.getsize(f'{d}/{x}_{q}'))]
if need:
    cfg = '\n'.join(f'url="https://gisn.tel-aviv.gov.il/arcgis/rest/services/WM/IView2Ortho{n.year}WM/MapServer/tile/{n.z}/{q}/{x}"\noutput="{d}/{x}_{q}"' for x, q in need)
    subprocess.run(['curl', '-sS', '--parallel', '--parallel-max', '6', '-m', '100', '--retry', '2', '-K', '-'], input=cfg, text=True)
im = Image.new('RGB', ((X1-X0+1)*256, (Y1-Y0+1)*256)); bad = 0
for x, q in T:
    try: im.paste(Image.open(f'{d}/{x}_{q}').convert('RGB'), ((x-X0)*256, (q-Y0)*256))
    except Exception: bad += 1
im = im.crop((int((tx0-X0)*256), int((ty0-Y0)*256), int((tx1-X0)*256), int((ty1-Y0)*256))); s = n.size/max(im.size); im = im.resize((round(im.size[0]*s), round(im.size[1]*s)), Image.LANCZOS); W, H = im.size
P = lambda p: ((p[0]-x0)/(x1-x0)*W, (y1-p[1])/(y1-y0)*H); D = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.load_default(15); ppm = W/(x1-x0)
if n.gis:
    for b in json.load(open(G+'l513.json')):
        for r in (b.get('geometry') or {}).get('rings', []):
            q = [P(((x-LON0)*KX, (y-LAT0)*KY)) for x, y, *_ in r]; D.line(q, fill=(255, 0, 255, 230), width=2)
    for i, c, rr in ((628, (60, 255, 60, 255), 1.6), (543, (255, 230, 0, 255), .35)):
        for t in json.load(open(f'{G}l{i}.json')):
            g = t.get('geometry') or {}
            if 'x' in g and isinstance(g['x'], (int, float)):
                q = P(((g['x']-LON0)*KX, (g['y']-LAT0)*KY)); r = max(3, rr*ppm); D.ellipse((q[0]-r, q[1]-r, q[0]+r, q[1]+r), outline=c, width=2)
COL = dict(dash=(255,255,255), solid=(255,255,0), double=(255,160,0), stop=(255,0,0), yellow=(255,200,0)); AC = dict(grass=(0,255,0,70), planted=(0,160,0,80), paved=(180,180,180,70), stone=(255,220,150,70), concrete=(150,150,150,90), cycle=(0,255,160,90), water=(0,120,255,90))
for t in n.trace:
    j = json.load(open(t)); D.line([P(p) for p in j['region']+j['region'][:1]], fill=(255, 255, 255, 255), width=3)
    for o in j.get('road', []):
        for r in [o['r']]+o.get('h', []): D.line([P(p) for p in r+r[:1]], fill=(255, 40, 40, 255), width=2)
    for o in j.get('area', []): D.polygon([P(p) for p in o['r']], fill=AC.get(o['k'], (255, 0, 255, 60)), outline=(0, 255, 255, 255))
    for x, y, th, L, w in j.get('xw', []):
        c, s_ = math.cos(math.radians(th)), math.sin(math.radians(th)); D.polygon([P((x+c*u*L/2-s_*v*w/2, y+s_*u*L/2+c*v*w/2)) for u, v in ((1, 1), (1, -1), (-1, -1), (-1, 1))], outline=(0, 255, 255, 255), fill=(0, 255, 255, 50))
    for o in j.get('line', []): D.line([P(p) for p in o['p']], fill=COL.get(o['k'], (255, 0, 255))+(255,), width=2)
    for o in j.get('lane', []):
        q = [P(p) for p in o['p']]; D.line(q, fill=(80, 160, 255, 255), width=1); e, g_ = q[-1], q[-2]; L = math.dist(e, g_) or 1; u = ((e[0]-g_[0])/L, (e[1]-g_[1])/L); D.polygon([e, (e[0]-u[0]*9-u[1]*5, e[1]-u[1]*9+u[0]*5), (e[0]-u[0]*9+u[1]*5, e[1]-u[1]*9-u[0]*5)], fill=(80, 160, 255, 255))
    for x, y, th, k in j.get('arrow', []): q = P((x, y)); D.text((q[0]-6, q[1]-8), k, fill=(255, 120, 255, 255), font=f)
    for o in j.get('wall', []): D.line([P(p) for p in o['p']], fill=(255, 120, 0, 255), width=3)
    for x, y, th, k in j.get('obj', []): q = P((x, y)); D.ellipse((q[0]-4, q[1]-4, q[0]+4, q[1]+4), fill=(255, 0, 120, 255)); D.text((q[0]+5, q[1]-7), k[:9], fill=(255, 180, 220, 255), font=f)
if n.grid > 0:
    g = math.ceil(x0/n.grid)*n.grid
    while g < x1: X = P((g, 0))[0]; D.line([(X, 0), (X, H)], fill=(255, 255, 255, 60 if round(g/n.grid) % 5 else 150)); D.text((X+2, 1), str(int(g)), fill=(255, 255, 0, 255), font=f); g += n.grid
    g = math.ceil(y0/n.grid)*n.grid
    while g < y1: Y = P((0, g))[1]; D.line([(0, Y), (W, Y)], fill=(255, 255, 255, 60 if round(g/n.grid) % 5 else 150)); D.text((2, Y+1), str(int(g)), fill=(255, 255, 0, 255), font=f); g += n.grid
im.save(n.out, quality=88); print(im.size, 'pixels per metre', round(ppm, 2), 'missing tiles', bad)
