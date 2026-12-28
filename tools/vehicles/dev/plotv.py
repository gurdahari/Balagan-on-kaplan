import sys; sys.path.insert(0,'/home/user/balagan/tools/vehicles')
from build_vehicle import load
import numpy as np
from PIL import Image, ImageDraw
name,mesh,z0,z1,y0,y1,out=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7]),sys.argv[7]
P,N,U,M,T=load(name)['meshes'][mesh]; k=(P[T][:,:,0].min(1)>.1)&(N[T].mean(1)[:,0]>.12)&(np.abs(P[T][:,:,2].mean(1)-(z0+z1)/2)<(z1-z0)/2+.3)&(P[T][:,:,1].mean(1)>y0-.2)&(P[T][:,:,1].mean(1)<y1+.2)&(M[T[:,0]]<2)
W=1500; s=W/(z1-z0); H=int((y1-y0)*s); im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
f=lambda p:((z1-p[2])*s,(y1-p[1])*s)
for t in T[k]:
    ny=N[t].mean(0)[1]; c=(200,230,210) if M[t[0]]==1 else (235,235,230); d.polygon([f(P[i]) for i in t],fill=c,outline=(120,120,120))
for i in np.unique(T[k]): x,y=f(P[i]); d.ellipse((x-3,y-3,x+3,y+3),fill=(255,0,0) if N[i][1]>.5 else (0,0,200) if N[i][1]<.12 else (0,150,0))
im.save(out)
