"""tow.py out.jpg [half] id ... : contact sheet of aerial crops round buildings, 3 per row"""
import sys, os, subprocess
from PIL import Image, ImageDraw
from q import B
D={b['id']:b for b in B}; S='../sheets/'
a=sys.argv[2:]; half=60
if a[0].startswith('h'): half=float(a[0][1:]); a=a[1:]
z='21' if half<=45 else '20'; T=[]
for i in a:
    b=D[int(i)]; c=b['g'].centroid; f=f'{S}t_{i}_{int(half)}.jpg'
    if not os.path.exists(f): subprocess.run([sys.executable,'air.py',f,*(f'{v:.0f}' for v in (c.x-half,c.y-half,c.x+half,c.y+half)),'640',z],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    im=Image.open(f).convert('RGB').resize((640,640)); d=ImageDraw.Draw(im); d.rectangle((0,0,250,16),fill=(0,0,0)); d.text((4,2),f"{i} h{(b['dsm'] or 0):.0f} y{b['year']}",fill=(255,255,0)); T.append(im)
n=3 if len(T)>2 else len(T); r=(len(T)+n-1)//n; W=Image.new('RGB',(n*644,r*644))
for k,t in enumerate(T): W.paste(t,((k%n)*644,(k//n)*644))
W.save(S+sys.argv[1],quality=86); print(W.size)
