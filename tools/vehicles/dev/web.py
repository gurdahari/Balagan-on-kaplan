"""fast preview in headless Chrome / three.js:  web.py NAME views env [out=x open=1 col=r,g,b col2=.. hide=a,b lod cmp pack w= h= wire]"""
import sys, os, json, base64, time, subprocess, shutil, tempfile
sys.path.insert(0, '/home/user/balagan/tools/vehicles'); sys.path.insert(0, '/home/user/balagan/tools')
import numpy as np; from math import sin, cos, pi
from build_vehicle import load
from PIL import Image
SCR = os.environ.get('BALAGAN_VEH_WORK', '/tmp/claude-0/s/565722510795/scratchpad/veh'); t0 = time.time()
a = sys.argv[1:]; name = a[0]; views = a[1] if len(a) > 1 else 'std'; env = a[2] if len(a) > 2 else 'street'; o = {x.split('=')[0]: (x.split('=') + ['1'])[1] for x in a[3:]}
_o = SCR + '/' + o.get('out', 'web') + '.png'
if os.path.exists(_o): os.remove(_o)                                        # never leave an old picture behind when something fails
def rot(ax, t): ax = np.array(ax, float); ax /= np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + sin(t) * K + (1 - cos(t)) * K @ K
def getv(name):
    if 'pack' in o:
        from pack import read_pack
        mt, B = read_pack('/home/user/balagan/game/assets/vehicles/vehicles.pack.json'); e = mt['types'][name]; g = {}; e['meshes'] = {**e['meshes'], **e.get('extras', {})}
        for k, q in e['meshes'].items(): v = slice(q['v0'], q['v0'] + q['v']); g[k] = (B['p'][v] / 1000., B['n'][v] / 127., B['uv'][v] / 65535., B['m'][v], B['ix'][q['i0']:q['i0'] + q['i']].astype(int).reshape(-1, 3))
        return g, e['meshes'], e
    d = load(name); return d['meshes'], d['parts'], d['meta']
objs = []; f3 = lambda q: [float(v) for v in q.split(',')]; col = {0: f3(o['col']) if 'col' in o else [.10, .14, .20]}
if 'col2' in o: col[1] = f3(o['col2'])
def put(arr, M, glass, col):
    P, N, U, m, T = arr
    if len(T) == 0: return
    e = lambda x, t: base64.b64encode(np.ascontiguousarray(x, t).tobytes()).decode()
    objs.append(dict(p=e(P, '<f4'), n=e(N, '<f4'), uv=e(U, '<f4'), m=e(m, 'u1'), ix=e(T, '<u4'), M=np.asarray(M).T.ravel().tolist(), glass=glass, col=col))
hide = o.get('hide', '').split(','); only = o['only'].split(',') if 'only' in o else None
def putall(name, off=(0, 0, 0), lod=False, ry=0.0, col=col):
    g, parts, meta = getv(name); B0 = np.eye(4); B0[:3, 3] = off; B0[:3, :3] = rot((0, 1, 0), ry)
    if lod: put(g['lod'], B0, False, col); return meta
    for w in meta.get('wheels', []):
        n = w.get('mesh', 'wheel')
        if n in g and n not in hide and not only: M = np.eye(4); M[:3, 3] = (w['x'], w['y'], w['z']); M[:3, :3] = np.eye(3) if w['x'] >= 0 else np.diag([-1., 1, -1]); put(g[n], B0 @ M, False, col)
    for k in g:
        if k.startswith('lod') or (k.startswith('wheel') and k not in (only or [])) or k in hide or (only and k not in only): continue
        M = np.eye(4); q = parts.get(k, {}); want = o.get('open', '')
        if 'open' in o and q.get('open') and (want == '1' or k.split('_')[0] in want.split('+')): R = rot(q['axis'], q['open']); pv = np.array(q['pivot'], float); M[:3, :3] = R; M[:3, 3] = pv - R @ pv
        put(g[k], B0 @ M, 'glass' in k, col)
    return meta
if 'cmp' in o: meta = putall(name, (-1.4, 0, 0)); putall(name, (1.4, 0, 0), True)
elif '+' in name: 
    ns = name.split('+'); cs = [[.35, .03, .02], [.55, .56, .57], [.03, .06, .14], [.6, .42, .03], [.05, .11, .07], [.6, .6, .58]]; metas = [getv(n)[2] for n in ns]; x = 0
    for i, n in enumerate(ns): x -= metas[i]['wid'] / 2 + .35; meta = putall(n, (x, 0, 0), col={0: cs[i % 6], 1: [.02, .05, .3]}); x -= metas[i]['wid'] / 2 + .35
else: meta = putall(name, lod='lod' in o)
L, H = meta['len'], meta['hei']; zc = (meta['z0'] + meta['z1']) / 2; k = max(L / 4.7, H / 2.6, .35); s0 = meta['seats'][0] if meta.get('seats') else dict(x=0, y=.5, z=0)
V = dict(std=[(38, 9, 7.2 * k, 34, (0, .47 * H, zc)), (142, 12, 7.2 * k, 34, (0, .47 * H, zc)), (90, 3, 11 * k, 25, (0, .5 * H, zc)), (12, 14, 5.5 * k, 32, (0, .42 * H, zc + L * .2))],
         four=[(38, 9, 7.2 * k, 34, (0, .47 * H, zc)), (142, 12, 7.2 * k, 34, (0, .47 * H, zc)), (90, 3, 11 * k, 25, (0, .5 * H, zc)), (90, 88, 11 * k, 25, (0, .5 * H, zc))],
         right=[(-38, 9, 7.2 * k, 34, (0, .47 * H, zc)), (-142, 12, 7.2 * k, 34, (0, .47 * H, zc)), (-90, 3, 11 * k, 25, (0, .5 * H, zc)), (180, 6, 7 * k, 28, (0, .5 * H, zc))],
         side=[(90, 3, 11 * k, 25, (0, .5 * H, zc))], q=[(38, 9, 7.2 * k, 34, (0, .47 * H, zc))], qr=[(142, 12, 7.2 * k, 34, (0, .47 * H, zc))],
         front=[(28, 8, 5.4, 30, (0, .43 * H, meta['z1'] - 1.0)), (0, 5, 8, 18, (0, .46 * H, 1))], rear=[(152, 10, 5.4, 30, (0, .5 * H, meta['z0'] + 1.1)), (180, 5, 8, 18, (0, .5 * H, -1))],
         close=[(35, 14, 2.6, 30, (.55, .45 * H, meta['z1'] - .35)), (60, 28, 2.6, 30, (.7, .66 * H, .85)), (140, 16, 2.6, 30, (.7, .72 * H, -1.3)), (155, 14, 2.8, 30, (.45, .56 * H, meta['z0'] + .2))],
         opened=[(62, 16, 6.6 * k, 36, (.2, .5 * H, zc)), (150, 24, 6.9 * k, 36, (0, .5 * H, zc)), (30, 26, 6.6 * k, 36, (0, .5 * H, zc)), (95, 8, 2.6, 40, (.5, .55 * H, .2))],
         cab=[(180, 8, .5, 85, (s0['x'], s0['y'] + .64, s0['z'] + .5)), (180, 25, 1.6, 60, (0, s0['y'] + .4, s0['z'] + .7))], top=[(90, 88, 11 * k, 25, (0, .5 * H, zc))],
         group=[(25, 12, 9 + 2.2 * name.count('+'), 40, (-1.1 * name.count('+') - 1, .6, .4)), (155, 14, 9 + 2.2 * name.count('+'), 40, (-1.1 * name.count('+') - 1, .6, -.4))])
if views in V: V = V[views]
else: V = [tuple(float(x) for x in v.split(',')) for v in views.split(';')]; V = [(v[0], v[1], v[2], v[3], v[4:7]) for v in V]
w, h = int(o.get('w', 760)), int(o.get('h', 460)); w, h = (1200, 720) if len(V) == 1 and 'w' not in o else (w, h); cols = 1 if len(V) == 1 else 2
d = tempfile.mkdtemp(prefix='web_', dir=SCR)
for f in ('view.html', 'three.module.js', 'three.core.js'): os.symlink(SCR + '/web/' + f, d + '/' + f)
shutil.copy('/home/user/balagan/game/assets/vehicles/veh_decals.webp' if 'pack' in o else SCR + '/veh_decals.webp', d + '/atlas.webp')
json.dump(dict(w=w, h=h, cols=cols, views=V, env=env, objs=objs, ext=max(6, L * .62 + (4 * name.count('+'))), noao='noao' in o), open(d + '/scene.json', 'w'))
out = SCR + '/' + o.get('out', 'web') + '.png'; rows = (len(V) + cols - 1) // cols
cmd = ['google-chrome', '--headless=new', '--no-sandbox', '--allow-file-access-from-files', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--hide-scrollbars', '--no-first-run', '--disable-extensions', '--disable-component-update', '--disable-background-networking', '--disable-sync', '--disable-default-apps', '--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND', f'--user-data-dir={d}/prof', f'--window-size={w * cols},{h * rows}', '--virtual-time-budget=20000', f'--screenshot={out}.tmp.png', f'file://{d}/view.html']
r = subprocess.run(['nice', '-n', '5', 'taskset', '-c', '2,3'] + cmd, capture_output=True, text=True, timeout=150)
im = Image.open(out + '.tmp.png').convert('RGB').crop((0, 0, w * cols, h * rows)); im.save(out); os.remove(out + '.tmp.png'); shutil.rmtree(d, ignore_errors=True)
err = [l for l in r.stderr.splitlines() if 'CONSOLE' in l]; print('web done', round(time.time() - t0, 1), err[:4])
