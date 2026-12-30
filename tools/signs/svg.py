"""Draws the paths of a simple SVG file (one-colour icons, word marks) without a browser.
from svg import draw;  im = draw('mcdonalds.svg', 1400, {'': '#ffc72c'})      RGBA, 1400 wide, cut to the drawing. Colours: {n: colour} by number of the path, '' = all others, None = colours of the file.
Knows path, rect, circle, ellipse, polygon, transform on elements and groups (matrix, translate, scale, rotate), fill by attribute, style or class. No strokes, no gradients (their first stop is taken)."""
import re, math, sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image, ImageDraw
NUM = re.compile(r'[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?')
def arc(p, rx, ry, phi, big, sweep, q):
    if rx == 0 or ry == 0 or p == q: return [q]
    f = math.radians(phi); c, s = math.cos(f), math.sin(f); dx, dy = (p[0]-q[0])/2, (p[1]-q[1])/2; x, y = c*dx+s*dy, -s*dx+c*dy; rx, ry = abs(rx), abs(ry); l = x*x/rx/rx+y*y/ry/ry
    if l > 1: rx *= math.sqrt(l); ry *= math.sqrt(l)
    k = max(0, (rx*rx*ry*ry-rx*rx*y*y-ry*ry*x*x)/(rx*rx*y*y+ry*ry*x*x)); k = math.sqrt(k)*(-1 if big == sweep else 1); cx, cy = k*rx*y/ry, -k*ry*x/rx
    a = math.atan2((y-cy)/ry, (x-cx)/rx); b = math.atan2((-y-cy)/ry, (-x-cx)/rx); d = b-a
    if sweep and d < 0: d += 2*math.pi
    if not sweep and d > 0: d -= 2*math.pi
    n = max(6, int(abs(d)*20)); X, Y = c*cx-s*cy+(p[0]+q[0])/2, s*cx+c*cy+(p[1]+q[1])/2
    return [(X+c*rx*math.cos(a+d*i/n)-s*ry*math.sin(a+d*i/n), Y+s*rx*math.cos(a+d*i/n)+c*ry*math.sin(a+d*i/n)) for i in range(1, n+1)]
def polys(d):
    """list of closed polygons of one path"""
    T = []; i = 0
    while i < len(d):                                                      # flags of an arc may stand without a space: they are read one sign at a time
        c = d[i]
        if c.isalpha() and c not in 'eE': T.append(c); i += 1; k = 0; cmd = c
        elif c in ' ,\n\t\r': i += 1
        else:
            if cmd in 'aA' and k % 7 in (3, 4): T.append(float(c)); i += 1
            else: m = NUM.match(d, i); T.append(float(m[0])); i = m.end()
            k += 1
    out, cur, p, s, c, lc, lq, j = [], [], (0, 0), (0, 0), None, None, None, 0
    def cub(a, b, c, e, n=18): return [tuple((1-t)**3*a[k]+3*(1-t)**2*t*b[k]+3*(1-t)*t*t*c[k]+t**3*e[k] for k in (0, 1)) for t in (i/n for i in range(1, n+1))]
    while j < len(T):
        if isinstance(T[j], str): c = T[j]; j += 1
        r = c.islower(); C = c.upper(); o = p if r else (0, 0); g = lambda n: T[j:j+n]
        if C == 'Z':
            if cur: out.append(cur)
            cur = []; p = s; lc = lq = None; continue
        if C == 'M':
            if cur: out.append(cur)
            x, y = g(2); j += 2; p = s = (o[0]+x, o[1]+y); cur = [p]; c = 'l' if r else 'L'; lc = lq = None; continue
        if not cur: cur = [p]
        if C == 'L': x, y = g(2); j += 2; p = (o[0]+x, o[1]+y); cur.append(p); lc = lq = None
        elif C == 'H': p = (o[0]+T[j], p[1]); j += 1; cur.append(p); lc = lq = None
        elif C == 'V': p = (p[0], o[1]+T[j]); j += 1; cur.append(p); lc = lq = None
        elif C in 'CS':
            if C == 'C': v = g(6); j += 6; b = (o[0]+v[0], o[1]+v[1]); v = v[2:]
            else: v = g(4); j += 4; b = (2*p[0]-lc[0], 2*p[1]-lc[1]) if lc else p
            e = (o[0]+v[0], o[1]+v[1]); q = (o[0]+v[2], o[1]+v[3]); cur += cub(p, b, e, q); p = q; lc = e; lq = None
        elif C in 'QT':
            if C == 'Q': v = g(4); j += 4; b = (o[0]+v[0], o[1]+v[1]); v = v[2:]
            else: v = g(2); j += 2; b = (2*p[0]-lq[0], 2*p[1]-lq[1]) if lq else p
            q = (o[0]+v[0], o[1]+v[1]); cur += cub(p, tuple(p[k]+2/3*(b[k]-p[k]) for k in (0, 1)), tuple(q[k]+2/3*(b[k]-q[k]) for k in (0, 1)), q); p = q; lq = b; lc = None
        elif C == 'A': v = g(7); j += 7; q = (o[0]+v[5], o[1]+v[6]); cur += arc(p, v[0], v[1], v[2], v[3] > .5, v[4] > .5, q); p = q; lc = lq = None
    if cur: out.append(cur)
    return [q for q in out if len(q) > 2]
def mat(s):
    M = np.eye(3)
    for n, a in re.findall(r'(\w+)\s*\(([^)]*)\)', s or ''):
        v = [float(x) for x in NUM.findall(a)]; m = np.eye(3)
        if n == 'matrix': m[:2] = np.array(v).reshape(3, 2).T
        elif n == 'translate': m[:2, 2] = v[0], v[1] if len(v) > 1 else 0
        elif n == 'scale': m[0, 0], m[1, 1] = v[0], v[-1]
        elif n == 'rotate':
            a = math.radians(v[0]); m[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
            if len(v) > 2: t = np.eye(3); t[:2, 2] = v[1:]; u = np.eye(3); u[:2, 2] = -t[:2, 2]; m = t @ m @ u
        M = M @ m
    return M
NAMES = { 'black':'#000000', 'white':'#ffffff', 'red':'#ff0000', 'none':None, 'transparent':None }
def draw(src, W, fill=None, ss=3, keep=False):
    """keep = the whole view box, not cut to the drawing"""
    root = ET.fromstring(open(src, encoding='utf8').read() if not src.lstrip().startswith('<') else src); css = {}; grad = {}; L = []; n = [0]
    for e in root.iter():
        t = e.tag.split('}')[-1]
        if t == 'style':
            for sel, body in re.findall(r'([^{}]+)\{([^}]*)\}', e.text or ''):
                m = re.search(r'fill:\s*([^;]+)', body)
                if m:
                    for q in sel.split(','): css[q.strip()] = m[1].strip()
        if t.endswith('Gradient'):
            for q in e.iter():
                if q.tag.endswith('stop'): grad[e.get('id')] = q.get('stop-color') or (re.search(r'stop-color:\s*([^;]+)', q.get('style') or '') or [0, '#888888'])[1]; break
    def walk(e, M, f, op):
        t = e.tag.split('}')[-1]
        if t in ('defs', 'clipPath', 'mask', 'style', 'symbol', 'metadata'): return
        M = M @ mat(e.get('transform')); st = e.get('style') or ''; f = e.get('fill') or f
        for c in (e.get('class') or '').split(): f = css.get('.'+c, f)
        m = re.search(r'(?:^|;)\s*fill:\s*([^;]+)', st); f = m[1].strip() if m else f; g = lambda k: float(NUM.match(e.get(k) or '0')[0]); P = None
        if t == 'path': P = polys(e.get('d') or '')
        elif t == 'rect':
            x, y, w, h = g('x'), g('y'), g('width'), g('height'); r = min(g('rx') or g('ry'), w/2, h/2); P = [[(x, y), (x+w, y), (x+w, y+h), (x, y+h)]] if r < 1e-6 else polys(f'M{x+r},{y}H{x+w-r}A{r},{r} 0 0 1 {x+w},{y+r}V{y+h-r}A{r},{r} 0 0 1 {x+w-r},{y+h}H{x+r}A{r},{r} 0 0 1 {x},{y+h-r}V{y+r}A{r},{r} 0 0 1 {x+r},{y}Z')
        elif t in ('circle', 'ellipse'): rx, ry = (g('r'),)*2 if t == 'circle' else (g('rx'), g('ry')); P = [[(g('cx')+rx*math.cos(a/64*2*math.pi), g('cy')+ry*math.sin(a/64*2*math.pi)) for a in range(64)]]
        elif t == 'polygon': v = [float(x) for x in NUM.findall(e.get('points') or '')]; P = [list(zip(v[::2], v[1::2]))]
        if P: L.append((n[0], [[tuple((M @ (x, y, 1))[:2]) for x, y in q] for q in P], f)); n[0] += 1
        for c in e: walk(c, M, f, op)
    walk(root, np.eye(3), '#000000', 1)
    if keep: vb = [float(x) for x in NUM.findall(root.get('viewBox'))]; x0, y0, x1, y1 = vb[0], vb[1], vb[0]+vb[2], vb[1]+vb[3]
    else: A = np.array([p for _, P, f in L for q in P for p in q]); (x0, y0), (x1, y1) = A.min(0), A.max(0)
    k = W*ss/(x1-x0); H = max(1, round((y1-y0)*k/ss)); out = np.zeros((H, W, 4), np.float32)
    for i, P, f in L:
        c = f if fill is None else fill.get(i, fill.get('', f)); c = NAMES.get(c, c)
        if c and c.startswith('url'): c = grad.get(re.search(r'#([^)"\']+)', c)[1], '#888888')
        if c == 'currentColor': c = '#000000'
        if not c or not c.startswith('#'): continue
        c = c[1:]; c = ''.join(a*2 for a in c) if len(c) == 3 else c; rgb = [int(c[j:j+2], 16)/255 for j in (0, 2, 4)]; w = np.zeros((H*ss, W*ss), np.int16)
        for q in P:                                                        # winding number: a hole runs the other way round
            z = [((x-x0)*k, (y-y0)*k) for x, y in q]; s = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(z, z[1:]+z[:1])); m = Image.new('1', (W*ss, H*ss)); ImageDraw.Draw(m).polygon(z, fill=1); w += np.asarray(m, np.int16)*(1 if s > 0 else -1)
        a = (w != 0).reshape(H, ss, W, ss).mean((1, 3)).astype(np.float32); o = out[..., 3]; t = a+o*(1-a); out[..., :3] = (np.array(rgb)*a[..., None]+out[..., :3]*(o*(1-a))[..., None])/np.maximum(t, 1e-4)[..., None]; out[..., 3] = t
    return Image.fromarray((out*255+.5).clip(0, 255).astype(np.uint8), 'RGBA')
if __name__ == '__main__': draw(sys.argv[1], int(sys.argv[3]), { '':sys.argv[4] } if len(sys.argv) > 4 else None).save(sys.argv[2])
