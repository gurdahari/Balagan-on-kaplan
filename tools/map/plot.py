import sys; from geo import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
from bidi.algorithm import get_display
x0,y0,x1,y1=map(float,sys.argv[1:5]); out=sys.argv[5]; lab=len(sys.argv)>6
B=load('building'); S=load('segment'); L=load('land_use')
fig,ax=plt.subplots(figsize=(16,16*(y1-y0)/(x1-x0)),dpi=100)
def polys(g):
    return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
c={'park':'#bfe3b0','garden':'#bfe3b0','grass':'#c9e8bd','pedestrian':'#e9dcc7','plaza':'#e9d0a7','military':'#f3d6d6','construction':'#f5e3b5'}
for r in L:
    for p in polys(r['g']): ax.fill(*p.exterior.xy,color=c.get(r['class'],'#eeeeee'),zorder=0)
for r in B:
    h=r.get('height') or (r.get('num_floors') or 0)*3.3
    col=plt.cm.viridis(min(h/120,1)) if h else '#bbbbbb'
    for p in polys(r['g']): ax.fill(*p.exterior.xy,color=col,zorder=2,lw=0)
W={'motorway':5,'primary':3.5,'secondary':3,'tertiary':2,'residential':1.3,'footway':.4,'path':.4,'pedestrian':1,'steps':.4,'cycleway':.5,'service':.7}
CC={'motorway':'#e33','primary':'#f80','secondary':'#fb0','tertiary':'#06c','residential':'#555','footway':'#c8c','pedestrian':'#c4c','cycleway':'#4a4'}
for r in S:
    if r['g'].geom_type!='LineString': continue
    k=r.get('class'); ax.plot(*r['g'].xy,color='k' if r['subtype']=='rail' else CC.get(k,'#999'),lw=W.get(k,.6),zorder=3)
if lab:
    seen=set()
    for r in S:
        n=name(r)
        if n and n not in seen and r['g'].length>60:
            p=r['g'].interpolate(.5,normalized=True)
            if x0<p.x<x1 and y0<p.y<y1: seen.add(n); ax.text(p.x,p.y,get_display(n),fontsize=7,color='#003',zorder=5)
    for r in B:
        n=name(r)
        if n:
            p=r['g'].centroid
            if x0<p.x<x1 and y0<p.y<y1: ax.text(p.x,p.y,get_display(n)[:28],fontsize=5.5,color='#900',zorder=6)
ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.grid(alpha=.3); plt.tight_layout(); plt.savefig(out)
