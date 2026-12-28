# City pipeline step 1: roads, ground polygons, levels -> pickled intermediate
from geo import *
import numpy as np, pickle, collections, math
from shapely.geometry import *
from shapely.ops import unary_union, polygonize, linemerge
from shapely import prepared, STRtree
X0,Y0,X1,Y1=-1200,-620,1050,1080
AREA=box(X0,Y0,X1,Y1); BIG=box(X0-60,Y0-60,X1+60,Y1+60)
S=load('segment'); B=load('building'); BP=load('building_part'); U=load('land_use'); W=load('water'); L=load('land'); I=load('infrastructure')
def flagged(r,f):
    for x in (r.get('road_flags') or []):
        if f in (x.get('values') or []) : return True
    return False
def frac_flag(r,f):
    out=[]
    for x in (r.get('road_flags') or []):
        if f in (x.get('values') or []): out.append(tuple(x['between']) if x.get('between') else (0.,1.))
    return out
def oneway(r):
    fw=bw=True
    for a in (r.get('access_restrictions') or []):
        w=a.get('when') or {}
        if a['access_type']=='denied' and w.get('heading') and not w.get('mode') and not w.get('vehicle') and not w.get('using'):
            if w['heading']=='backward': bw=False
            if w['heading']=='forward': fw=False
    return fw,bw
def noaccess(r):
    for a in (r.get('access_restrictions') or []):
        w=a.get('when')
        if a['access_type']=='denied' and (not w or (not w.get('heading') and not w.get('mode') and not w.get('vehicle') and not w.get('using') and not w.get('recognized') and not w.get('during'))): return True
    return False
DRIVE={'motorway','primary','secondary','tertiary','residential','living_street','unclassified','service'}
roads=[]
for r in S:
    if r['subtype']!='road' or r['g'].geom_type!='LineString': continue
    if not r['g'].intersects(BIG): continue
    k=r['class']; fw,bw=oneway(r)
    if not fw and not bw: fw=True
    link=flagged(r,'is_link'); constr=flagged(r,'is_under_construction')
    lanes=1; w=3.
    tw=fw and bw
    if k=='motorway': lanes,w=(1,6.2) if (r['g'].length<120 or not name(r)) else (4,16.5)
    elif k=='primary': lanes,w=(2,8) if not tw else (2,12)
    elif k=='secondary': lanes,w=(1,5) if link else ((3,10.4) if not tw else (2,13))
    elif k=='tertiary': lanes,w=(1,4.8) if link else ((2,7.4) if not tw else (1,10))
    elif k in('residential','unclassified','living_street'): lanes,w=(1,7.4) if not tw else (1,8.4)
    elif k=='service': lanes,w=(1,4.0)
    elif k=='pedestrian': lanes,w=0,5.5
    elif k in('footway','path','steps'): lanes,w=0,2.2
    elif k=='cycleway': lanes,w=0,2.2
    else: continue
    wr=[x.get('value') for x in (r.get('width_rules') or []) if x.get('value')]
    if wr and k not in DRIVE: w=max(1.6,wr[0])
    roads.append(dict(id=r['id'],k=k,g=r['g'],fw=fw,bw=bw,lanes=lanes,w=w,name=name(r),link=link,constr=constr,noacc=noaccess(r),
        tun=frac_flag(r,'is_tunnel'),bri=frac_flag(r,'is_bridge'),cov=frac_flag(r,'is_covered'),con=[(c['connector_id'],c['at']) for c in r['connectors']],
        lv=[(l['value'],tuple(l['between']) if l.get('between') else (0.,1.)) for l in (r.get('level_rules') or [])]))
rails=[r for r in S if r['subtype']=='rail' and r['class']=='standard_gauge']
print(len(roads),collections.Counter(r['k'] for r in roads))
pickle.dump(dict(roads=roads,rails=[r['g'] for r in rails]),open('roads.pkl','wb'))
# corridor (trench)
mot=[r for r in roads if r['k']=='motorway' and r['g'].length>200]
for r in mot: print(r['name'],r['w'],round(r['g'].length),[(round(x),round(y)) for x,y in (r['g'].coords[0],r['g'].coords[-1])], r['lv'],r['link'])
