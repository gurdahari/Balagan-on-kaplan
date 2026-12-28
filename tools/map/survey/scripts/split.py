"""split.py out.jpg x0 y0 x1 y1 [g=5] [p=x,y;x,y;...@H:lx,ly] ... : z21 aerial with a metre grid, municipal outlines (magenta = ground) and test polygons:
yellow = polygon on the ground, cyan = the same polygon lifted to height H with the lean lx,ly (metres of shift per metre of height)"""
import sys, subprocess, math
from PIL import Image, ImageDraw, ImageFont
from q import B
x0,y0,x1,y1=map(float,sys.argv[2:6]); g=5.; T=[]
for a in sys.argv[6:]:
    if a[:2]=='g=': g=float(a[2:])
    if a[:2]=='p=':
        b,_,l=a[2:].partition('@'); pts=[tuple(map(float,q.split(','))) for q in b.split(';')]; H=0; L=(0,0)
        if l: h,_,v=l.partition(':'); H=float(h); L=tuple(map(float,v.split(',')))
        T.append((pts,H,L))
raw='/tmp/claude-0/s/565722510795/scratchpad/survey/build/_raw.jpg'
subprocess.run([sys.executable,'/home/user/balagan/tools/map/aerial.py',*(str(v) for v in (x0,y0,x1,y1)),raw,'--z','21','--size','1500','--grid','0'],stdout=subprocess.DEVNULL)
im=Image.open(raw).convert('RGB'); k=im.size[0]/(x1-x0); d=ImageDraw.Draw(im); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
P=lambda x,y:((x-x0)*k,(y1-y)*k)
v=math.ceil(x0/g)*g
while v<x1: d.line([P(v,y0),P(v,y1)],fill=(255,255,255) if v%(g*2)==0 else (150,150,150),width=1); d.text((P(v,y1)[0]+2,2),f'{v:.0f}',fill=(255,255,0),font=f,stroke_width=2,stroke_fill=(0,0,0)); v+=g
v=math.ceil(y0/g)*g
while v<y1: d.line([P(x0,v),P(x1,v)],fill=(255,255,255) if v%(g*2)==0 else (150,150,150),width=1); d.text((2,P(x0,v)[1]+1),f'{v:.0f}',fill=(255,255,0),font=f,stroke_width=2,stroke_fill=(0,0,0)); v+=g
for b in B:
    bb=b['g'].bounds
    if bb[2]<x0 or bb[0]>x1 or bb[3]<y0 or bb[1]>y1: continue
    d.line([P(*c[:2]) for c in b['g'].exterior.coords],fill=(255,0,255),width=3); c=b['g'].representative_point(); d.text(P(c.x,c.y),f"{b['id']} f{b['f']} max{(b['dsm'] or 0):.0f}",fill=(255,120,255),font=f,stroke_width=2,stroke_fill=(0,0,0))
for pts,H,L in T:
    d.line([P(*p) for p in pts+pts[:1]],fill=(255,235,0),width=3)
    if H: d.line([P(p[0]+L[0]*H,p[1]+L[1]*H) for p in pts+pts[:1]],fill=(0,255,255),width=3)
im.save(sys.argv[1],quality=86); print(im.size,'px/m',round(k,2))
