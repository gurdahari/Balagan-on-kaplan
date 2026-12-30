import sys,os,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
W=os.environ.get('WORK','/tmp/claude-0/s/565722510795/scratchpad/work/')
G=pickle.load(open(W+'ground.pkl','rb'))
x0,y0,x1,y1=map(float,sys.argv[1:5]); out=sys.argv[5]; px=float(sys.argv[6]) if len(sys.argv)>6 else 1400/(x1-x0)
S=2; Wd=int((x1-x0)*px*S); H=int((y1-y0)*px*S); im=Image.new('RGB',(Wd,H),'#39424e'); d=ImageDraw.Draw(im)
P=lambda c:[((x-x0)*px*S,(y1-y)*px*S) for x,y,*_ in c]
def polys(g): 
    return ([g] if g.geom_type=='Polygon' and not g.is_empty else [p for q in getattr(g,'geoms',[]) for p in polys(q)])
C=dict(yard='#b9ad97',construction='#d8c08a',sidewalk='#c9c9c9',grass='#8fbf6a',median='#a9c487',pitch='#6aa84f',playground='#e08a5a',path='#ddd3bd',cycle='#a05a4a',boulevard='#d9c79a',plaza='#efe6d2',road='#4a4a50')
bb=__import__('shapely').box(x0,y0,x1,y1)
for k in C:
    for p in polys(G['surfaces'][k].intersection(bb)):
        m=Image.new('1',im.size,0) if p.interiors else None
        if m is None: d.polygon(P(p.exterior.coords),fill=C[k])
        else:
            md=ImageDraw.Draw(m); md.polygon(P(p.exterior.coords),fill=1)
            for h in p.interiors: md.polygon(P(h.coords),fill=0)
            im.paste(Image.new('RGB',im.size,C[k]),(0,0),m)
for r in G['hw']: d.line(P(r['g'].coords),fill='#e55',width=3)
for r in G['ramps']: d.line(P(r['g'].coords),fill='#fa0',width=3)
for p in polys(G['Ucut']): d.polygon(P(p.exterior.coords),outline='#0ff')
for p in polys(G['Ucov']): d.polygon(P(p.exterior.coords),outline='#f0f')
for p,r in G['buildings']:
    if p.intersects(bb): d.polygon(P(p.exterior.coords),fill='#7d8894',outline='#333')
for r in G['surf']:
    if r['g'].intersects(bb): d.line(P(r['g'].coords),fill='#fff' if r['lanes']<2 else '#ff0',width=1)
im=im.resize((Wd//S,H//S),Image.LANCZOS); im.save(out); print(im.size)
