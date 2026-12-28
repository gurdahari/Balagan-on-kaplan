"""draws the walk graph: walkplan.py pack.json out.png"""
import sys, json, base64, struct; sys.path.insert(0,'/home/user/balagan/tools'); sys.path.insert(0,'/home/user/balagan/tools/landmarks')
from PIL import Image, ImageDraw
from azrieli_rooms import *
raw=open(sys.argv[1],'rb').read()
i=raw.index(b'"walk"'); d=json.JSONDecoder(); w,_=d.raw_decode(raw[i+7:].decode('utf8','ignore').lstrip(': '))
k=8; W,H=int(170*k),int(235*k); im=Image.new('RGB',(W*4,H),'white'); D=ImageDraw.Draw(im)
Z_={0:L1,1:L2,2:L3,3:L4}
def X(p,q): return (q*W+(p[0]+90)*k,(-(-p[2])+130)*k) if False else (q*W+(p[0]+90)*k,(p[2]+130)*k)
dp=lambda g,q,**o:[D.polygon([(q*W+(c[0]-540+90)*k,(-(c[1]-185)+130)*k) for c in p.exterior.coords],**o) for p in polys(g)]
for q in range(4):
    dp(PODIUM,q,fill='#eee'); 
    if q<3: dp(PUB[q+1],q,fill='#ffe9c0'); [dp(u['room'],q,fill='#d8f0d0') for u in UNITS[q+1] if u['kind'] not in ('art','closed','display','soon')]
    if q+1 in VOID: dp(VOID[q+1],q,fill='white')
N=w['nodes']; mv={tuple(a) for a in w.get('moving',[])}
for a,b in w['links']:
    p,r=N[a],N[b]; 
    for q in range(4):
        if min(abs(p[1]-Z_[q]),abs(r[1]-Z_[q]))<2.4: D.line([X(p,q),X(r,q)],fill='#c00' if (a,b) in mv or abs(p[1]-r[1])>1 else '#36c',width=2)
for p in N:
    for q in range(4):
        if abs(p[1]-Z_[q])<2.4: x,y=X(p,q); D.ellipse((x-3,y-3,x+3,y+3),fill='#000')
im.save(sys.argv[2]); print(len(N),len(w['links']))
