"""my own viewer: like aerial.py but with 1 m ticks, 5 m grid, gamma, vertex numbers.
 python3 v.py x0 y0 x1 y1 out.jpg [--z 21] [--year 2026] [--trace f.json] [--gis] [--gamma 1.0] [--verts] [--size 1600] [--only road,area,...]"""
import sys, math, subprocess, os, json, argparse
from PIL import Image, ImageDraw, ImageFont
import numpy as np
LAT0, LON0 = 32.0728, 34.7862; KX = math.cos(math.radians(LAT0))*111319.49; KY = 110902.0
G = '/tmp/claude-0/s/565722510795/scratchpad/gis/'
a = argparse.ArgumentParser(); a.add_argument('box', type=float, nargs=4); a.add_argument('out'); a.add_argument('--z', type=int, default=21); a.add_argument('--year', default='2026')
a.add_argument('--trace', default=None); a.add_argument('--gis', action='store_true'); a.add_argument('--can', action='store_true'); a.add_argument('--gamma', type=float, default=1.0); a.add_argument('--verts', action='store_true'); a.add_argument('--size', type=int, default=1600)
a.add_argument('--only', default=''); a.add_argument('--nogrid', action='store_true'); a.add_argument('--clahe', type=float, default=0)
argv = sys.argv[1:]; n = a.parse_args([' '+v if v.startswith('-') and v[1:2].isdigit() else v for v in argv]); x0, y0, x1, y1 = n.box
def tile(x, y):
    lo, la = x/KX+LON0, y/KY+LAT0; k = 2**n.z; return (lo+180)/360*k, (1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*k
def fetch(x0,y0,x1,y1,z,year):
    tx0, ty1 = tile(x0, y0); tx1, ty0 = tile(x1, y1); X0, X1, Y0, Y1 = int(tx0), int(tx1), int(ty0), int(ty1); d = f'{G}tiles/{year}/{z}'; os.makedirs(d, exist_ok=True)
    T = [(x, q) for x in range(X0, X1+1) for q in range(Y0, Y1+1)]
    if len(T) > 500: sys.exit(f'{len(T)} tiles: too many')
    need = [(x, q) for x, q in T if not (os.path.exists(f'{d}/{x}_{q}') and os.path.getsize(f'{d}/{x}_{q}'))]
    if need:
        cfg = '\n'.join(f'url="https://gisn.tel-aviv.gov.il/arcgis/rest/services/WM/IView2Ortho{year}WM/MapServer/tile/{z}/{q}/{x}"\noutput="{d}/{x}_{q}"' for x, q in need)
        subprocess.run(['curl', '-sS', '--parallel', '--parallel-max', '6', '-m', '100', '--retry', '2', '-K', '-'], input=cfg, text=True)
    im = Image.new('RGB', ((X1-X0+1)*256, (Y1-Y0+1)*256)); bad = 0
    for x, q in T:
        try: im.paste(Image.open(f'{d}/{x}_{q}').convert('RGB'), ((x-X0)*256, (q-Y0)*256))
        except Exception: bad += 1
    im = im.crop((round((tx0-X0)*256), round((ty0-Y0)*256), round((tx1-X0)*256), round((ty1-Y0)*256)))
    return im, bad
im, bad = fetch(x0,y0,x1,y1,n.z,n.year)
s = n.size/max(im.size); im = im.resize((round(im.size[0]*s), round(im.size[1]*s)), Image.LANCZOS); W, H = im.size
if n.gamma != 1.0:
    A = np.asarray(im).astype(np.float32)/255; A = A**(1/n.gamma); im = Image.fromarray((A*255).astype(np.uint8))
if n.clahe:
    from PIL import ImageFilter
    A = np.asarray(im).astype(np.float32); L = A.mean(2)
    def bl(a, r): return np.asarray(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
    R = n.clahe*W/(x1-x0); m = bl(L, R); sd = np.sqrt(np.maximum(bl((L-m)**2/64, R)*64, 9)); g = np.clip((L-m)/sd*48+128, 0, 255); k = (g/np.maximum(L, 6))[..., None]; im = Image.fromarray(np.clip(A*k, 0, 255).astype(np.uint8))
P = lambda p: ((p[0]-x0)/(x1-x0)*W, (y1-p[1])/(y1-y0)*H); D = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.load_default(15); f2 = ImageFont.load_default(11); ppm = W/(x1-x0)
if not n.nogrid:
    g = math.ceil(x0/5)*5
    while g < x1:
        X = P((g, 0))[0]; big = g % 10 == 0
        D.line([(X, 0), (X, H)], fill=(255, 255, 255, 90 if big else 45))
        yy = math.ceil(y0)
        while yy < y1:
            Y = P((0, yy))[1]; r = 4 if yy % 5 else 7
            if big: D.line([(X-r, Y), (X+r, Y)], fill=(255, 255, 255, 170))
            yy += 1
        g += 5
    g = math.ceil(y0/5)*5
    while g < y1:
        Y = P((0, g))[1]; big = g % 10 == 0
        D.line([(0, Y), (W, Y)], fill=(255, 255, 255, 90 if big else 45))
        xx = math.ceil(x0)
        while xx < x1:
            X = P((xx, 0))[0]; r = 4 if xx % 5 else 7
            if big: D.line([(X, Y-r), (X, Y+r)], fill=(255, 255, 255, 170))
            xx += 1
        g += 5
if n.gis:
    for b in json.load(open(G+'l513.json')):
        for r in (b.get('geometry') or {}).get('rings', []):
            q = [P(((x-LON0)*KX, (y-LAT0)*KY)) for x, y, *_ in r]; D.line(q, fill=(255, 0, 255, 230), width=2)
    for i, c, rr in ((628, (60, 255, 60, 255), 1.6), (543, (255, 230, 0, 255), .35)):
        for t in json.load(open(f'{G}l{i}.json')):
            g = t.get('geometry') or {}
            if 'x' in g and isinstance(g['x'], (int, float)):
                q = P(((g['x']-LON0)*KX, (g['y']-LAT0)*KY)); r = max(3, rr*ppm); D.ellipse((q[0]-r, q[1]-r, q[0]+r, q[1]+r), outline=c, width=2)
if n.can:
    for b in json.load(open(G+'l574.json')):
        for r in (b.get('geometry') or {}).get('rings', []):
            q = [((x-LON0)*KX, (y-LAT0)*KY) for x, y, *_ in r]
            if min(p[0] for p in q) < x1 and max(p[0] for p in q) > x0 and min(p[1] for p in q) < y1 and max(p[1] for p in q) > y0: D.line([P(p) for p in q], fill=(120, 255, 60, 255), width=2)
COL = dict(dash=(255,255,255), solid=(255,255,0), double=(255,160,0), stop=(255,0,0), yellow=(255,200,0)); AC = dict(grass=(0,255,0,60), planted=(0,160,0,80), paved=(180,180,180,70), stone=(255,220,150,70), concrete=(150,150,150,90), cycle=(0,255,160,70), water=(0,120,255,90), gravel=(200,120,60,80), soil=(160,90,40,80), wood=(200,140,60,90), rubber=(255,80,80,60))
if n.trace:
    on = set(n.only.split(',')) if n.only else None; ok = lambda k: on is None or k in on
    j = json.load(open(n.trace)); D.line([P(p) for p in j['region']+j['region'][:1]], fill=(255, 255, 255, 255), width=3)
    if ok('area'):
        for i,o in enumerate(j.get('area', [])): 
            D.polygon([P(p) for p in o['r']], fill=AC.get(o['k'], (255, 0, 255, 60)), outline=(0, 255, 255, 255))
            for h in o.get('h',[]): D.line([P(p) for p in h+h[:1]], fill=(0,160,255,255))
    if ok('road'):
        for i,o in enumerate(j.get('road', [])):
            for ri,r in enumerate([o['r']]+o.get('h', [])):
                D.line([P(p) for p in r+r[:1]], fill=(255, 40, 40, 255), width=2)
                if n.verts:
                    for vi,p in enumerate(r):
                        q=P(p)
                        if 0<=q[0]<W and 0<=q[1]<H: D.ellipse((q[0]-2,q[1]-2,q[0]+2,q[1]+2),fill=(255,255,255,255)); D.text((q[0]+3,q[1]-6),f'{ri}.{vi}',fill=(255,160,160,255),font=f2)
    if ok('low'):
        for o in j.get('low', []): D.polygon([P(p) for p in o['r']], fill=(80,0,200,50), outline=(200,80,255,255)); q=P(o['r'][0]); D.text(q, f"{o['k']} {o['z0']}>{o['z1']} @{o['dir']}", fill=(220,160,255,255), font=f)
    if ok('lowx'):
        for o in j.get('lowroad', []):
            for r in [o['r']]+o.get('h', []): D.line([P(p) for p in r+r[:1]], fill=(255, 120, 40, 255), width=2)
        for o in j.get('lowarea', []): D.line([P(p) for p in o['r']+o['r'][:1]], fill=(0, 200, 160, 255), width=1)
        for o in j.get('lowline', []): D.line([P(p) for p in o['p']], fill=(255, 255, 120, 255), width=1)
        for o in j.get('mouth', []): D.line([P(p) for p in o['p']], fill=(255, 0, 0, 255), width=6); D.text(P(o['p'][0]), 'mouth '+o['k'], fill=(255, 90, 90, 255), font=f)
        for o in j.get('step', []): D.line([P(p) for p in o['p']], fill=(255, 0, 200, 255), width=3)
        for x, y, th, k in j.get('lowarrow', []):
            c,s_=math.cos(math.radians(th)),math.sin(math.radians(th)); D.line([P((x-c*1.5,y-s_*1.5)),P((x+c*1.5,y+s_*1.5))],fill=(255,120,255,255),width=2); D.text(P((x,y)), k, fill=(255, 120, 255, 255), font=f)
    if ok('bay'):
        for o in j.get('bay', []): D.polygon([P(p) for p in o['r']], fill=(255,120,200,50), outline=(255,120,200,255))
    if ok('paint'):
        for o in j.get('paint', []): D.polygon([P(p) for p in o['r']], fill=(0,255,120,40) if o['k']=='cycle' else (255,255,255,40), outline=(180,255,120,255))
    if ok('roof'):
        for o in j.get('roof', []): D.line([P(p) for p in o['r']+o['r'][:1]], fill=(255,0,255,255), width=2)
    if ok('dia'):
        for x, y, th in j.get('dia', []): q = P((x, y)); D.polygon([(q[0]-1.5*ppm,q[1]),(q[0],q[1]-.6*ppm),(q[0]+1.5*ppm,q[1]),(q[0],q[1]+.6*ppm)], outline=(255,220,0,255))
    if ok('xw'):
        for x, y, th, L, w in j.get('xw', []):
            c, s_ = math.cos(math.radians(th)), math.sin(math.radians(th)); D.polygon([P((x+c*u*L/2-s_*v*w/2, y+s_*u*L/2+c*v*w/2)) for u, v in ((1, 1), (1, -1), (-1, -1), (-1, 1))], outline=(0, 255, 255, 255), fill=(0, 255, 255, 50))
    if ok('line'):
        for o in j.get('line', []): D.line([P(p) for p in o['p']], fill=COL.get(o['k'], (255, 0, 255))+(255,), width=2)
    for key,col in (('lane',(80,160,255,255)),('lowlane',(200,120,255,255))):
        if ok(key):
            for o in j.get(key, []):
                q = [P(p) for p in o['p']]; cc=(255,150,0,255) if o.get('bus') else col; D.line(q, fill=cc, width=1); e, g_ = q[-1], q[-2]; L = math.dist(e, g_) or 1; u = ((e[0]-g_[0])/L, (e[1]-g_[1])/L); D.polygon([e, (e[0]-u[0]*9-u[1]*5, e[1]-u[1]*9+u[0]*5), (e[0]-u[0]*9+u[1]*5, e[1]-u[1]*9-u[0]*5)], fill=cc); D.ellipse((q[0][0]-3,q[0][1]-3,q[0][0]+3,q[0][1]+3),outline=cc)
    if ok('arrow'):
        for x, y, th, k in j.get('arrow', []):
            q = P((x, y)); c,s_=math.cos(math.radians(th)),math.sin(math.radians(th)); D.line([P((x-c*1.5,y-s_*1.5)),P((x+c*1.5,y+s_*1.5))],fill=(255,120,255,255),width=2); D.ellipse((*(v-3 for v in P((x+c*1.5,y+s_*1.5))),*(v+3 for v in P((x+c*1.5,y+s_*1.5)))),fill=(255,120,255,255)); D.text((q[0]+4, q[1]-8), k, fill=(255, 120, 255, 255), font=f)
    if ok('wall'):
        for o in j.get('wall', []): D.line([P(p) for p in o['p']], fill=(255, 120, 0, 255), width=3); D.text(P(o['p'][0]), o['k'][:6], fill=(255,170,60,255), font=f2)
    if ok('obj'):
        for x, y, th, k, *_ in j.get('obj', []): q = P((x, y)); D.ellipse((q[0]-4, q[1]-4, q[0]+4, q[1]+4), fill=(255, 0, 120, 255)); D.text((q[0]+5, q[1]-7), k[:9], fill=(255, 180, 220, 255), font=f)
if not n.nogrid:
    g = math.ceil(x0/5)*5
    while g < x1:
        X = P((g, 0))[0]
        for Y in (1, H-17): D.text((X+2, Y), str(int(g)), fill=(255, 255, 0, 255) if g%10==0 else (255,200,0,255), font=f, stroke_width=1, stroke_fill=(0,0,0,255))
        g += 5
    g = math.ceil(y0/5)*5
    while g < y1:
        Y = P((0, g))[1]
        for X in (2, W-34): D.text((X, Y+1), str(int(g)), fill=(255, 255, 0, 255) if g%10==0 else (255,200,0,255), font=f, stroke_width=1, stroke_fill=(0,0,0,255))
        g += 5
im.save(n.out, quality=90); print(im.size, 'ppm', round(ppm, 2), 'missing', bad)
