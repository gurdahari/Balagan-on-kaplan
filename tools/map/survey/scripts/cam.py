"""cam.py W cx,cy "x,y,px" "x,y,px" ... [fix] : where did the photo camera stand? W = picture width in px, cx,cy = first guess, then known points with their pixel column.
Solves position, heading and focal length, then casts rays and prints which building (front) every pixel range shows, with distance and wall bearing."""
import sys, math, pickle, os
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fronts import B, BT, BY
from shapely.geometry import LineString, Point
from scipy.optimize import least_squares
a=[v for v in sys.argv[1:] if v!='fix']; fix='fix' in sys.argv; W=float(a[0]); c0=[float(v) for v in a[1].split(',')]; P=[tuple(float(v) for v in s.split(',')) for s in a[2:]]
def proj(p,x,y):
    cx,cy,h,f=p; dx,dy=x-cx,y-cy; fw=dx*math.sin(h)+dy*math.cos(h); rt=dx*math.cos(h)-dy*math.sin(h); return W/2+f*rt/max(fw,.5)
mx=np.mean([p[0] for p in P]); my=np.mean([p[1] for p in P]); best=None
for f0 in (.6*W,.8*W,1.1*W):
    h0=math.atan2(mx-c0[0],my-c0[1])
    fun=(lambda q:[(proj((*c0,q[0],q[1]*W),x,y)-px)/8 for x,y,px in P]+[(q[1]-.8)*.3]) if fix else (lambda q:[(proj((q[0],q[1],q[2],q[3]*W),x,y)-px)/8 for x,y,px in P]+[(q[0]-c0[0])/25,(q[1]-c0[1])/25,(q[3]-.8)*.6])
    r=least_squares(fun,[h0,f0/W] if fix else [*c0,h0,f0/W],loss='soft_l1')
    if best is None or r.cost<best.cost: best=r
q=(*c0,best.x[0],best.x[1]*W) if fix else (best.x[0],best.x[1],best.x[2],best.x[3]*W)
print(f'camera {q[0]:.0f},{q[1]:.0f} heading {math.degrees(q[2])%360:.0f} focal {q[3]/W:.2f} W, field of view {2*math.degrees(math.atan(W/2/q[3])):.0f}; errors px',[round(proj(q,x,y)-px) for x,y,px in P])
last=None; o=Point(q[0],q[1])
def show(l):
    if l and l[0]:
        b=BY.get(l[0]) or {}; print(f"  px {l[1]:.0f}-{l[2]:.0f}: {l[0]} {'; '.join(f'{s} {n}' for s,n,d,*_ in b.get('addr',[])[:2])} dist {l[3]:.0f} wall bearing {l[4]}")
for px in np.arange(0,W+1,W/320):
    an=q[2]+math.atan((px-W/2)/q[3]); ray=LineString([(q[0],q[1]),(q[0]+math.sin(an)*420,q[1]+math.cos(an)*420)]); hit=None
    for k in BT.query(ray):
        b=B[int(k)]
        if b['g'].contains(o) or b['id'] in (43569,43568): continue
        x=b['g'].intersection(ray)
        if x.is_empty: continue
        d=o.distance(x)
        if hit is None or d<hit[0]: hit=(d,b)
    key=None
    if hit:
        d,b=hit; pt=(q[0]+math.sin(an)*d,q[1]+math.cos(an)*d); C=list(b['g'].exterior.coords); ccw=b['g'].exterior.is_ccw; e=min(zip(C,C[1:]),key=lambda s:LineString(s).distance(Point(pt)) if math.dist(*s)>.3 else 9); u=((e[1][0]-e[0][0]),(e[1][1]-e[0][1])); n=(u[1],-u[0]) if ccw else (-u[1],u[0]); br=round(math.degrees(math.atan2(n[0],n[1]))/5)*5%360; key=(b['id'],br)
    if last and key==(last[0],last[4]): last[2]=px; last[3]=min(last[3],hit[0]) if hit else 0
    else:
        if last and last[2]-last[1]>=W/200: show(last)
        last=[key[0],px,px,hit[0],key[1]] if key else None
show(last)
