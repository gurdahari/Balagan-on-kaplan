#!/usr/bin/env python3
"""Marks of the brands as SVG files (tools/map/logos/<id>.svg), the source of the atlas that brands.py makes; the drawings are in logos/marks.py.
Words are shaped with free fonts (Google Fonts, OFL) and simple forms are drawn by hand after the real mark; `si` = simple-icons (CC0); files of Wikimedia are only copied into the folder (see brands.tsv, source).
usage: logos.py <folder with the fonts> <simple-icons/icons> [id ...]      needs uharfbuzz, fonttools (pip install --target DIR, PYTHONPATH=DIR)"""
import os, re, sys, math
import uharfbuzz as hb
from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path
FD, SI = sys.argv[1:3]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logos')
FONT = dict(heebo='Heebo', rubik='Rubik', secular='SecularOne-Regular', suez='SuezOne-Regular', frank='FrankRuhlLibre', karantina='Karantina-Bold', assistant='Assistant', arimo='Arimo', varela='VarelaRound-Regular', fredoka='Fredoka', bellefair='Bellefair-Regular', bona='BonaNova-Bold', miriam='MiriamLibre', gveret='GveretLevin-Regular', solitreo='Solitreo-Regular', playpen='PlaypenSansHebrew', amatic='AmaticSC-Bold')
_f = {}
def font(n):
    if n not in _f: _f[n] = hb.Face(hb.Blob.from_file_path(f'{FD}/{FONT[n]}.ttf'))
    return hb.Font(_f[n])
class S:
    """a drawing: list of [ops, fill, stroke, width]; y goes down"""
    def __init__(s, items=()): s.i = [list(x) for x in items]
    def __add__(s, o): return S(s.i+o.i)
    def tf(s, a=1, b=0, c=0, d=1, e=0, f=0):
        k = math.sqrt(abs(a*d-b*c)); return S([[(o, tuple((a*x+c*y+e, b*x+d*y+f) for x, y in p)) for o, p in it[0]], it[1], it[2], it[3]*k] for it in s.i)
    def mv(s, x, y): return s.tf(e=x, f=y)
    def sc(s, k, ky=None): return s.tf(a=k, d=k if ky is None else ky)
    def skew(s, k): return s.tf(c=-k)
    def rot(s, g):
        x0, y0, x1, y1 = s.box(); x, y = (x0+x1)/2, (y0+y1)/2; r = math.radians(g); a, b = math.cos(r), math.sin(r); return s.mv(-x, -y).tf(a, b, -b, a, x, y)
    def box(s):
        P = [(x+q, y+r) for it in s.i for o, p in it[0] for x, y in p for q in (-it[3]/2, it[3]/2) for r in (-it[3]/2, it[3]/2)]; X, Y = zip(*P); return min(X), min(Y), max(X), max(Y)
    def wh(s): b = s.box(); return b[2]-b[0], b[3]-b[1]
    def at(s, x, y): b = s.box(); return s.mv(x-b[0], y-b[1])
    def fit(s, w=None, h=None): a, b = s.wh(); return s.sc(w/a if w else h/b)
    def fill(s, f): return S([it[0], f, it[2], it[3]] for it in s.i)
    def line(s, c, w): return S([it[0], it[1], c, w] for it in s.i)
    def svg(s, pad=0):
        x0, y0, x1, y1 = s.box(); n = lambda v: ('%.1f' % v).rstrip('0').rstrip('.'); out = []
        for ops, f, st, w in s.i:
            d = ''.join({'moveTo':'M', 'lineTo':'L', 'qCurveTo':'Q', 'curveTo':'C', 'closePath':'Z', 'endPath':''}[o]+' '.join(n(x-x0+pad)+' '+n(y-y0+pad) for x, y in p) for o, p in ops)
            out.append(f'<path d="{d}" fill="{f or "none"}"'+(f' stroke="{st}" stroke-width="{n(w)}" stroke-linejoin="round" stroke-linecap="round"' if st else '')+'/>')
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(x1-x0+2*pad)} {n(y1-y0+2*pad)}">'+''.join(out)+'</svg>'
def flat(v):   # TrueType curves with implied points -> single quadratic pieces
    out = []
    for o, p in v:
        if o == 'qCurveTo' and p[-1] is None: q = list(p[:-1]); a = ((q[-1][0]+q[0][0])/2, (q[-1][1]+q[0][1])/2); out.append(('moveTo', (a,))); p = tuple(q)+(a,)
        if o == 'qCurveTo' and len(p) > 2:
            for i in range(len(p)-2): out.append((o, (p[i], ((p[i][0]+p[i+1][0])/2, (p[i][1]+p[i+1][1])/2))))
            out.append((o, p[-2:]))
        else: out.append((o, tuple(p)))
    return out
def T(t, f='heebo', w=700, s=100, sp=0, sx=1, c='#000', sk=0, feat=None):
    F = font(f); F.scale = (1000, 1000)
    if F.face.axis_infos: F.set_variations({'wght':w} if not isinstance(w, dict) else w)
    B = hb.Buffer(); B.add_str(t); B.guess_segment_properties(); hb.shape(F, B, feat or {}); x = 0; ops = []; Q = B.glyph_positions; n = len(Q)
    for k, (g, p) in enumerate(zip(B.glyph_infos, Q)):
        pen = RecordingPen(); F.draw_glyph_with_pen(g.codepoint, pen)
        ops += [(o, tuple((a+x+p.x_offset, -(b+p.y_offset)) for a, b in q)) for o, q in flat(pen.value)]; x += p.x_advance+(sp*10 if k < n-1 else 0)
    r = S([[ops, c, None, 0]]).tf(a=s/1000*sx, d=s/1000); return r.skew(sk) if sk else r
def P(d, c='#000', st=None, w=0): pen = RecordingPen(); parse_path(d, pen); return S([[[(o, tuple(p)) for o, p in pen.value if o != 'endPath'], c, st, w]])
def L(d, c, w): return P(d, None, c, w)
def R(w, h, r=0, c='#000', x=0, y=0):
    if not r: return P(f'M{x} {y}h{w}v{h}h{-w}z', c)
    k = r*.4477; return P(f'M{x+r} {y}H{x+w-r}C{x+w-k} {y} {x+w} {y+k} {x+w} {y+r}V{y+h-r}C{x+w} {y+h-k} {x+w-k} {y+h} {x+w-r} {y+h}H{x+r}C{x+k} {y+h} {x} {y+h-k} {x} {y+h-r}V{y+r}C{x} {y+k} {x+k} {y} {x+r} {y}z', c)
def E(rx, ry=None, c='#000', x=0, y=0): ry = ry or rx; return R(2, 2, 1, c, -1, -1).tf(a=rx, d=ry, e=x, f=y)
def row(*a, g=10, al='m'):
    x = 0; o = S(); H = max(s.wh()[1] for s in a)
    for s in a: w, h = s.wh(); b = s.box(); o += s.mv(x-b[0], 0 if al == 'b' else -b[1]+(0 if al == 't' else H-h if al == 'd' else (H-h)/2)); x += w+g
    return o
def col(*a, g=10, al='m'):
    y = 0; o = S(); W = max(s.wh()[0] for s in a)
    for s in a: w, h = s.wh(); o += s.at(0 if al == 'l' else W-w if al == 'r' else (W-w)/2, y); y += h+g
    return o
def on(bg, fg, dx=0, dy=0): a, b = bg.box(), fg.box(); return bg+fg.mv((a[0]+a[2]-b[0]-b[2])/2+dx, (a[1]+a[3]-b[1]-b[3])/2+dy)
def si(n, c): d = re.search(r' d="([^"]+)"', open(f'{SI}/{n}.svg').read())[1]; return P(d, c).sc(10)
def raw(n, c=None):
    """paths of a flat SVG file of logos/src as a drawing"""
    x = open(f'{OUT}/src/{n}.svg', encoding='utf8').read(); f0 = re.search(r'<svg[^>]*? fill="(#\w+)"', x); r = S()
    for t in re.findall(r'<path[^>]*>', x): f = re.search(r'fill="(#\w+)"', t); r += P(re.search(r' d="([^"]+)"', t)[1], c or (f[1] if f else f0[1] if f0 else '#111111'))
    return r
def split(s):
    """every closed outline of a drawing for itself"""
    o = []
    for it in s.i:
        cur = []
        for op in it[0]:
            if op[0] == 'moveTo' and cur: o.append(S([[cur, *it[1:]]])); cur = []
            cur.append(op)
        if cur: o.append(S([[cur, *it[1:]]]))
    return o
def tint(s, f):
    """colour by outline: f(box) -> colour or None (left out); outlines of one colour stay one path, so that holes stay holes"""
    g = {}
    for q in split(s):
        c = f(q.box())
        if c: g.setdefault(c, []).extend(q.i[0][0])
    return S([[v, c, None, 0] for c, v in g.items()])
M = {}
exec(compile(open(os.path.join(OUT, 'marks.py'), encoding='utf8').read(), 'marks.py', 'exec'))
if __name__ == '__main__':
    for k, f in M.items():
        if sys.argv[3:] and k not in sys.argv[3:]: continue
        s = f(); open(f'{OUT}/{k}.svg', 'w').write((s if isinstance(s, str) else s.svg())+'\n')
    print(len(M), 'marks')
