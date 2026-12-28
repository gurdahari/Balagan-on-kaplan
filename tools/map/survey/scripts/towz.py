"""towz.py out.jpg cell id:dx,dy,half ... : zoom 21 crops without labels (for reading facades that lean in the photo), 2 per row"""
import sys, os, subprocess
from PIL import Image, ImageDraw
from q import B
D={b['id']:b for b in B}; S='../sheets/'; cell=int(sys.argv[2]); T=[]
for a in sys.argv[3:]:
    i,r=a.split(':'); dx,dy,h=map(float,r.split(',')); c=D[int(i)]['g'].centroid; f=f'{S}z_{i}.jpg'
    subprocess.run([sys.executable,'/home/user/balagan/tools/map/aerial.py',*(f'{v:.0f}' for v in (c.x+dx-h,c.y+dy-h,c.x+dx+h,c.y+dy+h)),f,'--z','21','--size',str(cell),'--grid','0'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    im=Image.open(f).convert('RGB').resize((cell,cell)); d=ImageDraw.Draw(im); d.rectangle((0,0,70,14),fill=(0,0,0)); d.text((3,1),i,fill=(255,255,0)); T.append(im)
n=2 if len(T)<5 else 3; r=(len(T)+n-1)//n; W=Image.new('RGB',(n*(cell+4),r*(cell+4)))
for k,t in enumerate(T): W.paste(t,((k%n)*(cell+4),(k//n)*(cell+4)))
W.save(S+sys.argv[1],quality=86); print(W.size)
