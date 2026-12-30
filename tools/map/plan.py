"""Quick coloured plan of the generated city: python3 plan.py x0 y0 x1 y1 out.png [px per metre]"""
import sys, os, pickle, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
W = os.environ.get('WORK', '/tmp/claude-0/s/565722510795/scratchpad/work/')
x0, y0, x1, y1 = map(float, sys.argv[1:5]); k = float(sys.argv[6]) if len(sys.argv) > 6 else 2.
G = pickle.load(open(W+'ground.pkl', 'rb')); A = pickle.load(open(W+'city_a.pkl', 'rb')); C = pickle.load(open(W+'city_b.pkl', 'rb'))
im = Image.new('RGB', (int((x1-x0)*k), int((y1-y0)*k)), (30, 30, 34)); d = ImageDraw.Draw(im); P = lambda c: [((x-x0)*k, (y1-y)*k) for x, y, *_ in c]
def polys(g): return [g] if g.geom_type == 'Polygon' else [q for p in getattr(g, 'geoms', []) for q in polys(p)]
def fill(g, c):
    for p in polys(g):
        a = p.bounds
        if p.is_empty or a[2] < x0 or a[0] > x1 or a[3] < y0 or a[1] > y1: continue
        if not p.interiors: d.polygon(P(p.exterior.coords), fill=c); continue
        m = Image.new('1', im.size); q = ImageDraw.Draw(m); q.polygon(P(p.exterior.coords), fill=1)
        for h in p.interiors: q.polygon(P(h.coords), fill=0)
        im.paste(c, (0, 0), m)
CO = dict(road=(70, 72, 78), sidewalk=(186, 182, 176), plaza=(222, 210, 188), boulevard=(206, 184, 140), cycle=(196, 100, 74), path=(200, 190, 170), playground=(230, 140, 90), pitch=(90, 150, 90), median=(96, 150, 70), grass=(110, 168, 84), construction=(190, 150, 100), yard_green=(140, 172, 110), yard_soil=(180, 156, 116), yard_asphalt=(120, 120, 124), yard_paved=(168, 160, 150))
fill(G['T'], (44, 50, 66))
for n, g in G['surfaces'].items(): fill(g, CO.get(n, (255, 0, 255)))
for _, g in G['decks']: fill(g.intersection(G['surfaces']['road'].buffer(0)) if False else g, (150, 150, 160)) if False else None
for b in C['B']:
    c = (230, 120, 100) if b['lm'] else (214, 206, 236) if b['on'] else (150, 110, 60) if b['site'] else (235, 230, 220) if not b['roof'] else (206, 120, 84); fill(b['q'], c); d.line(P(b['q'].exterior.coords), fill=(90, 80, 90))
    if b.get('open'): x, y = b['p'].centroid.coords[0]; d.ellipse([(x-x0)*k-3, (y1-y)*k-3, (x-x0)*k+3, (y1-y)*k+3], fill=(255, 0, 180))
for m in A['marks']: d.line(P([m[:2], m[2:4]]), fill=(255, 255, 255) if m[5] != 5 else (250, 220, 0), width=1 if m[5] != 4 else 3)
for x, y, s, q in C['props']['tree']: r = 2.2*q if s < 7 or s > 8 else .6; d.ellipse([(x-r-x0)*k, (y1-y-r)*k, (x+r-x0)*k, (y1-y+r)*k], outline=(30, 110, 40))
for n, c in (('lamp', (255, 240, 0)), ('lamp2', (255, 170, 0)), ('pole', (120, 70, 20)), ('busstop', (0, 90, 255)), ('escooters', (0, 255, 90))):
    for x, y, *_ in C['props'].get(n, []): d.ellipse([(x-x0)*k-2, (y1-y)*k-2, (x-x0)*k+2, (y1-y)*k+2], fill=c)
for x, y, a, f in C['park']:
    if f: u, v = math.cos(a)*2.1, math.sin(a)*2.1; d.line(P([(x-u, y-v), (x+u, y+v)]), fill=(70, 90, 160) if f == 1 else (60, 130, 160), width=max(2, int(1.7*k)))
for l in A['links']: d.line(P(l['p']), fill=(255, 80, 80))
im.save(sys.argv[5])
