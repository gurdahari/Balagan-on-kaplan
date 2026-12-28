import sys,pickle; from geo import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
x0,y0,x1,y1=map(float,sys.argv[1:5]); out=sys.argv[5]
D=pickle.load(open('roads.pkl','rb')); B=load('building'); I=load('infrastructure')
fig,ax=plt.subplots(figsize=(15,15*(y1-y0)/(x1-x0)),dpi=95)
for r in B:
    g=r['g']; 
    for p in ([g] if g.geom_type=='Polygon' else g.geoms): ax.fill(*p.exterior.xy,color='#d8d8d8',ec='#999',lw=.5)
CC={'motorway':'#e33','primary':'#f80','secondary':'#e90','tertiary':'#06c','residential':'#555','footway':'#d9b','pedestrian':'#c4c','cycleway':'#4a4','steps':'#a0a'}
from shapely.ops import substring
for r in D['roads']:
    c=r['g'].interpolate(.5,normalized=True)
    if not(x0-200<c.x<x1+200 and y0-200<c.y<y1+200): continue
    ax.plot(*r['g'].xy,color=CC.get(r['k'],'#999'),lw=1.2 if r['lanes'] else .7)
    for a,b in r['tun']:
        s=substring(r['g'],a,b,normalized=True); ax.plot(*s.xy,color='k',lw=4,alpha=.35)
    for a,b in r['bri']:
        s=substring(r['g'],a,b,normalized=True); ax.plot(*s.xy,color='#0c0',lw=4,alpha=.35)
    if r['lanes'] and r['g'].length>25:
        g=r['g']; m=g.length/2; a=g.interpolate(m-4); b=g.interpolate(m+4)
        if r['fw'] and not r['bw']: ax.annotate('',xy=(b.x,b.y),xytext=(a.x,a.y),arrowprops=dict(arrowstyle='->',color=CC.get(r['k'],'#999')))
for g in D['rails']: ax.plot(*g.xy,color='k',lw=.8,ls='--')
for r in I:
    if r['g'].geom_type=='Point' and r['class'] in('traffic_signals','crossing','bus_stop'):
        p=r['g']; ax.plot(p.x,p.y,{'traffic_signals':'r^','crossing':'b.','bus_stop':'gs'}[r['class']],ms=4)
ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.grid(alpha=.3); plt.tight_layout(); plt.savefig(out)
