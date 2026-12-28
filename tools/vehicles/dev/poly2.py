"""polygons of the net in side view: poly2.py EV z0,z1,y0,y1 out"""
import sys
sys.path.insert(0, '/home/user/balagan/tools/vehicles'); sys.path.append('/tmp/claude-0/s/565722510795/scratchpad/work/venv/lib/python3.13/site-packages')
from carnet import *; import cars
from PIL import Image, ImageDraw
n = Net(getattr(cars, sys.argv[1])); x0, x1, y0, y1 = [float(v) for v in sys.argv[2].split(',')]
k = 1100 / (x1 - x0); im = Image.new('RGB', (1100, int((y1 - y0) * k)), 'white'); d = ImageDraw.Draw(im)
w = lambda P: [((x1 - z) * k, (y1 - y) * k) for z, y in P]
seal = n.dlo.buffer(.016, 12)
for p, c in ((n.doorF, 'red'), (n.doorR, 'blue'), (n.dlo, 'green'), (seal, 'gray')):
    if p is None: continue
    q = np.array(p.exterior.coords); d.line(w(q), fill=c, width=2)
    for a, b in w(q): d.ellipse([a - 2, b - 2, a + 2, b + 2], fill=c)
q = np.array(n.k['doors']['rear_top'] + n.k['doors']['rear_top'][:1]) if n.k['doors'].get('rear_top') else None
if q is not None: d.line(w(q), fill='orange', width=1)
P = n.c['pillar']; d.line(w(P[:, [2, 1]]), fill='black', width=2)
P = n.c['trunk']; d.line(w(P[:, [2, 1]]), fill='magenta', width=2)
P = n.C.to3(densify(ring(n.p['uni']), .01)); d.line(w(P[:, [2, 1]]), fill='brown', width=3)
zt = np.linspace(-2.0, .9, 100); T = n.ridge_side(zt, 0 * zt); d.line(w(T[:, [2, 1]]), fill='cyan', width=1)
im.save(sys.argv[3] if len(sys.argv) > 3 else 'poly.png')
