"""What the 2026 aerial photo says about roofs and yards (numbers only, no picture is kept): median roof colour, red tiles, solar panels, green or bare yards."""
import os, sys, math, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gis, region
from geo import KX, KY, LAT0, LON0
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
LO0, LA0, LO1, LA1 = region.R['photo']
def stitch(z=18):
    """puts the tiles of the 2026 photo that are on disk together, exactly to the limits of the region -> all26.png beside them"""
    n = 2**z; fx = lambda lo: (lo+180)/360*n*256; fy = lambda la: (1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n*256; x0, x1, y0, y1 = round(fx(LO0)), round(fx(LO1)), round(fy(LA1)), round(fy(LA0)); im = Image.new('RGB', (x1-x0, y1-y0)); k = miss = 0
    for x in range(x0//256, x1//256+1):
        for y in range(y0//256, y1//256+1):
            f = next((f for d in [gis.G]+([region.NEXT['gis']] if region.NEXT else []) for f in [d+'tiles/2026/%d/%d_%d' % (z, x, y)] if os.path.exists(f) and os.path.getsize(f)), None)
            if f: im.paste(Image.open(f).convert('RGB'), (x*256-x0, y*256-y0)); k += 1
            else: miss += 1
    im.save(gis.G+'all26.png'); print('photo', im.size, 'tiles', k, 'missing', miss)
class Photo:
    def __init__(s, f=None):
        s.im = Image.open(f or gis.G+'all26.png').convert('RGB'); s.a = np.asarray(s.im).astype(np.float32); s.h, s.w = s.a.shape[:2]; s.ppm = s.w/((LO1-LO0)*KX)
        m = lambda la: math.asinh(math.tan(math.radians(la))); s.m0, s.m1 = m(LA0), m(LA1); s.m = m
    def px(s, x, y): return ((x/KX+LON0-LO0)/(LO1-LO0)*s.w, (s.m1-s.m(y/KY+LAT0))/(s.m1-s.m0)*s.h)
    def sample(s, poly, shrink=0., shift=(0, 0)):
        q = poly.buffer(-shrink) if shrink else poly
        if q.is_empty: q = poly
        if q.geom_type != 'Polygon': q = max(q.geoms, key=lambda g: g.area)
        P = [s.px(x+shift[0], y+shift[1]) for x, y in q.exterior.coords]; x0 = max(0, int(min(p[0] for p in P))); y0 = max(0, int(min(p[1] for p in P))); x1 = min(s.w, int(max(p[0] for p in P))+2); y1 = min(s.h, int(max(p[1] for p in P))+2)
        if x1-x0 < 2 or y1-y0 < 2: return np.zeros((0, 3))
        M = Image.new('1', (x1-x0, y1-y0)); d = ImageDraw.Draw(M); d.polygon([(a-x0, b-y0) for a, b in P], fill=1)
        for h in q.interiors: d.polygon([(a-x0, b-y0) for a, b in (s.px(*c[:2]) for c in h.coords)], fill=0)
        return s.a[y0:y1, x0:x1][np.asarray(M)]
    def roof(s, poly):
        v = s.sample(poly, 1.2)
        if len(v) < 6: return None
        r, g, b = v.T; lum = v.mean(1); red = np.mean((r > g*1.22) & (r > b*1.28) & (lum > 45)); dark = np.mean(lum < 60); lit = v[lum > np.percentile(lum, 35)]; m = np.median(lit, 0)
        return dict(red=float(red), dark=float(dark), rgb=[float(x) for x in m])
    def world(s, i, j):
        """map metres of a pixel"""
        la = np.degrees(np.arctan(np.sinh(s.m0+(s.m1-s.m0)*(1-np.asarray(j)/s.h)))); return ((np.asarray(i)/s.w*(LO1-LO0)+LO0)-LON0)*KX, (la-LAT0)*KY
    def ground(s, area, mina=14.):
        """open ground as it looks from above: {'green', 'path' (sand and gravel), 'dark' (asphalt, dark paving), 'paved'} -> polygons with soft edges; shadows take what lies around them"""
        import cv2; from scipy import ndimage as nd; from shapely import make_valid; from shapely.geometry import Polygon; from shapely.ops import unary_union
        x0, y0, x1, y1 = area.bounds; (a, d), (c, b) = s.px(x0-8, y0-8), s.px(x1+8, y1+8); a, b, c, d = max(0, int(a)), max(0, int(b)), min(s.w, int(c)), min(s.h, int(d)); A = cv2.GaussianBlur(s.a[b:d, a:c], (5, 5), 0); r, g, bl = A[..., 0], A[..., 1], A[..., 2]; lum = A.mean(2)
        K = np.where((g > r*1.015) & (g > bl*1.09), 0, np.where((r > bl*1.2) & (lum > 78), 1, np.where(lum < 100, 2, 3))); K[(lum < 46) & (K != 0)] = 9; j = nd.distance_transform_edt(K == 9, return_distances=False, return_indices=True); K = K[tuple(j)]
        V = np.stack([cv2.GaussianBlur((K == k).astype(np.float32), (0, 0), 2.6) for k in range(4)], 2); K = V.argmax(2); out = {}
        for k, n in enumerate(('green', 'path', 'dark', 'paved')):
            C, H = cv2.findContours((K == k).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); P = []
            for q, h in zip(C, H[0] if H is not None else []):
                if h[3] >= 0 or len(q) < 8: continue
                R = [q]; m = h[2]
                while m >= 0: R += [C[m]] if len(C[m]) > 12 else []; m = H[0][m][0]
                w = [np.stack(s.world(t[:, 0, 0]+a+.5, t[:, 0, 1]+b+.5), 1) for t in R]; g_ = make_valid(Polygon(w[0], [t for t in w[1:] if len(t) > 3]))
                if g_.area > mina: P.append(g_.buffer(.3).simplify(.35))
            out[n] = unary_union(P).intersection(area) if P else Polygon()
        return out
    def green(s, poly):
        v = s.sample(poly)
        if len(v) < 6: return 0., 0.
        r, g, b = v.T; lum = v.mean(1); gr = (g > r*1.03) & (g > b*1.12); lawn = gr & (lum > 62); return float(gr.mean()), float(lawn.mean())
if __name__ == '__main__':
    import sources, collections; from shapely.geometry import box
    P = Photo(); B, _ = sources.buildings(box(*region.PLAY)); R = [P.roof(p) for p, r in B]; ok = [r for r in R if r]
    print('roofs', len(ok), 'red>.35', sum(r['red'] > .35 for r in ok), 'median rgb', np.median([r['rgb'] for r in ok], 0)); print('sarona red', sum(r['red'] > .35 for (p, q), r in zip(B, R) if r and -20 < p.centroid.x < 330 and -160 < p.centroid.y < 52), 'of', sum(1 for (p, q) in B if -20 < p.centroid.x < 330 and -160 < p.centroid.y < 52))
