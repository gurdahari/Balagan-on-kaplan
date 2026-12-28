"""Step 2: ground surfaces, levels (Ayalon trench, Begin underpass, bridges), curbs -> ground.pkl
Input: roads.pkl (city1.py) + Overture parquet files."""
import sys, os, pickle, math, collections, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *
import shapely
from shapely.geometry import *
from shapely.ops import unary_union, substring, linemerge
from shapely import STRtree
W='/tmp/claude-0/s/565722510795/scratchpad/work/'
DATA=box(-1440,-960,1260,1310)          # everything that gets geometry
PLAY=(-1190,-610,1040,1070)
D=pickle.load(open(W+'roads.pkl','rb')); roads=D['roads']; rails=D['rails']
B=load('building'); U=load('land_use')
def polys(g,mina=0.):
    if g.is_empty: return []
    if g.geom_type=='Polygon': return [g] if g.area>mina else []
    return [p for p in getattr(g,'geoms',[]) for p in polys(p,mina)] if hasattr(g,'geoms') else []
def clean(g): return shapely.make_valid(g) if not g.is_valid else g
def pj(g): return unary_union([p for p in polys(clean(g))])
# ---------------------------------------------------------------- buildings (valid ones that stand on the ground)
bl=[]
for r in B:
    if r.get('is_underground') or (r.get('level') or 0)<0: continue
    for p in polys(clean(r['g']),18):
        if p.intersects(DATA): bl.append((p,r))
btree=STRtree([b[0] for b in bl]); BU=unary_union([b[0] for b in bl])
# ---------------------------------------------------------------- road widths and lanes
OV={'אליעזר קפלן':(3,10.4),'קפלן':(3,10.4),'גבעת התחמושת':(3,10.8),'השלום':(3,10.8),'שאול המלך':(3,10.2),'אבן גבירול':(2,7.6),
    'דיזנגוף':(2,8.6),'שדרות רוטשילד':(1,5.6),'רוטשילד':(1,5.6),'בן ציון':(1,5.8),'שדרות בן ציון':(1,5.8),'מוזס':(2,7.6),'יצחק נבון':(1,4)}
def isbegin(r): return r['name']=='מנחם בגין'
under=[]; ramps=[]; hw=[]; surf=[]; paths=[]
Zc=-6.0; Zt=-7.0
def zbegin(y):
    def s(t): t=min(max(t,0),1); return t*t*(3-2*t)*.35+t*.65
    if y>=185 or y<=-60: return 0.
    if 31<=y<=97: return Zc
    return Zc*(1-s((y-97)/88.)) if y>97 else Zc*(1-s((31-y)/91.))
for r in roads:
    if r['bw'] and not r['fw'] and r['lanes']>0:
        r['g']=r['g'].reverse(); r['fw'],r['bw']=True,False
        fl=lambda L:[(1-b,1-a) for a,b in L]
        r['tun'],r['bri'],r['cov']=fl(r['tun']),fl(r['bri']),fl(r['cov']); r['con']=[(c,1-a) for c,a in r['con']][::-1]
for r in roads:
    g=r['g']; k=r['k']; c=g.interpolate(.5,normalized=True)
    if isbegin(r): r['lanes'],r['w']=(2,7.6) if r['link'] else (3,10.8)
    elif r['name'] in OV and k!='pedestrian': r['lanes'],r['w']=OV[r['name']]
    if k=='motorway':
        if g.length>200:
            if r['link']:
                ramps.append(r)
            else: hw.append(r)
            continue
        r['lanes'],r['w']=1,6.0
    if isbegin(r) and not r['link'] and g.length>30 and c.y<250 and c.y>-215 and 300<c.x<470:
        r['under']=True; r['lanes'],r['w']=2,7.8
        under.append(r); continue
    t=sum(b-a for a,b in r['tun'])
    if t>.25 or r['noacc'] and k=='service': 
        if k in('service','residential','unclassified'): continue
        if t>.6: continue
    if r['lanes']>0: surf.append(r)
    else: paths.append(r)
print('surface',len(surf),'paths',len(paths),'ramps',len(ramps),'hw',len(hw),'under',len(under))
# the outer ends of the underpass roads are ordinary surface road
ulines=[]
for r in under:
    cs=np.array(r['g'].coords); ulines.append(r)
stree=STRtree([r['g'] for r in surf])
def side_limits(r):
    g=r['g']; n=max(2,int(g.length/6)); L=[];R=[];LO=[]
    for i in range(n):
        s=g.length*(i+.5)/n; p=g.interpolate(s); a=g.interpolate(max(0,s-1)); b=g.interpolate(min(g.length,s+1))
        dx,dy=b.x-a.x,b.y-a.y; m=math.hypot(dx,dy) or 1; dx/=m;dy/=m
        for sg,out in((1,L),(-1,R)):
            ray=LineString([(p.x,p.y),(p.x-dy*sg*26,p.y+dx*sg*26)]); d=26.
            for j in btree.query(ray,predicate='intersects'):
                d=min(d,Point(p).distance(ray.intersection(bl[j][0])))
            out.append(d)
        # opposite carriageway on the left
        ray=LineString([(p.x-dy*1.5,p.y+dx*1.5),(p.x-dy*30,p.y+dx*30)]); d=99.
        if r['fw']!=r['bw']:
            for j in stree.query(ray,predicate='intersects'):
                o=surf[j]
                if o is r or (o['name']!=r['name'] and not (o['name'] and r['name'] and 'קפלן' in o['name'] and 'קפלן' in r['name'])): continue
                q=ray.intersection(o['g']); d=min(d,Point(p).distance(q))
        LO.append(d)
    q=lambda a,f: float(np.quantile(a,f))
    return q(L,.12),q(R,.12),q(LO,.3)
for r in surf:
    l,rr,lo=side_limits(r); h=r['w']/2; mins=2.0 if r['k']!='service' else .3
    wl=min(h,max(1.7,l-mins)); wr=min(h,max(1.7,rr-mins)); r['med']=False
    if lo<90:
        if lo<2*h+1.4: wl=min(wl,lo/2)
        else: r['med']=True
    r['wl'],r['wr']=wl,wr; tot=wl+wr
    r['lanes']=max(1,min(r['lanes'],int(tot/2.75))) if r['fw']!=r['bw'] else 1
def strip(g,wl,wr,cap='flat'):
    off=(wr-wl)/2; c=g if abs(off)<.05 else g.offset_curve(-off)
    if c.is_empty: c=g
    return c.buffer((wl+wr)/2,cap_style=cap,join_style='round',quad_segs=4)
R=[]
for r in surf: r['poly']=strip(r['g'],r['wl'],r['wr'],'round'); R.append(r['poly'])
# ---------------------------------------------------------------- Ayalon trench
Tparts=[strip(r['g'],9.6,9.6) for r in hw]+[strip(r['g'],4.4,4.4) for r in ramps]+[g.buffer(5,cap_style='flat') for g in rails]
T=unary_union(Tparts).buffer(21).buffer(-21)
T=T.intersection(DATA.buffer(40)); T=max(polys(T),key=lambda p:p.area); T=Polygon(T.exterior)
near_bridge=[r for r in surf if r['bri'] and T.intersects(r['g'])]
cutters=[r['poly'].buffer(3.2) for r in surf if not r['bri'] and r['k']!='motorway' and not (r['name'] in('גבעת התחמושת','השלום','מוזס')) and T.intersects(r['poly'])]
T=T.difference(unary_union(cutters)) if cutters else T
T=T.difference(unary_union([p.buffer(2.5) for p,r in bl if p.intersects(T) and r.get('class')!='train_station' and p.intersection(T).area<p.area*.8]))
T=max(polys(T.buffer(-3).buffer(3)),key=lambda p:p.area); T=Polygon(T.exterior).simplify(.6)
print('trench area',round(T.area),'bounds',[round(v) for v in T.bounds])
# ---------------------------------------------------------------- bridge decks over the trench
def deck(sel,close,extra=0.):
    g=unary_union([r['poly'].buffer(extra) if 'poly' in r else r['g'].buffer(max(r['w'],3.4)/2+extra,cap_style='flat') for r in sel])
    return g.buffer(close,join_style='mitre').buffer(-close,join_style='mitre')
hash_=[r for r in surf+paths if r['g'].intersects(T) and (r['name'] in('גבעת התחמושת','השלום') or (r['k'] in('motorway','path','footway','cycleway') and box(560,-60,800,70).contains(r['g'].centroid)) )]
moz=[r for r in surf+paths if r['g'].intersects(T) and r['g'].centroid.y>270 and r['g'].centroid.y<400 and (r['name']=='מוזס' or r['bri'])]
nav=[r for r in surf+paths if r['g'].intersects(T) and r['name'] and 'נבון' in r['name']]
yeh=[r for r in paths if r['g'].intersects(T) and r['name'] and 'יהודית' in r['name']]
stairs=[r for r in paths if r['bri'] and box(590,60,665,145).contains(r['g'].centroid)]
decks=[]
for nm,sel,cl,ex in(('hashalom',hash_,14,1.8),('moses',moz,9,1.2),('navon',nav,3,.6),('yehudit',yeh,1.5,.4),('station',stairs,1,.6)):
    if not sel: print('no deck',nm); continue
    g=deck(sel,cl,ex).intersection(T.buffer(1.0)); g=unary_union(polys(g,25))
    decks.append((nm,g)); print('deck',nm,len(sel),round(g.area),[round(v) for v in g.bounds])
DK=unary_union([g for _,g in decks])
# ---------------------------------------------------------------- Begin underpass
Uline=[]
for r in under: Uline.append(strip(r['g'],3.9,3.9,'flat'))
Uall=unary_union(Uline).buffer(2.4).buffer(-2.4)
Ucut=pj(Uall.intersection(unary_union([box(200,-60,600,31),box(200,97,600,185)])))
Ucov=pj(Uall.intersection(box(200,31,600,97)))
Usurf=pj(Uall.difference(box(200,-60,600,185)))
R.append(Usurf)
# ---------------------------------------------------------------- level 0
R0=unary_union(R)
nodes=collections.defaultdict(list)
for r in surf:
    cs=list(r['g'].coords); nodes[(round(cs[0][0],1),round(cs[0][1],1))].append(r); nodes[(round(cs[-1][0],1),round(cs[-1][1],1))].append(r)
con=collections.Counter()
for r in surf:
    for cid,at in r['con']: con[(cid)]+=1
jn=[]
cp={}
for r in surf:
    for cid,at in r['con']:
        if con[cid]>=2 and cid not in cp: 
            a=at if not r.get('rev') else 1-at; cp[cid]=r
pts=[k for k,v in nodes.items() if len(v)>=3]
fill=[]
for x,y in pts:
    d=Point(x,y).buffer(24); loc=R0.intersection(d); f=loc.buffer(4.6,quad_segs=5).buffer(-4.6,quad_segs=5).intersection(Point(x,y).buffer(17)); fill.append(f)
R0=unary_union([R0]+fill).difference(BU.buffer(.9))
G0=DATA.difference(T).union(DK.intersection(DATA)).difference(Ucut)
R0=pj(R0.intersection(G0).buffer(.05).buffer(-.05)).simplify(.08)
# ---------------------------------------------------------------- other surfaces
def lu(*cl): return [(p,r) for r in U if r['class'] in cl for p in polys(clean(r['g']),30) if p.intersects(DATA)]
park=unary_union([p for p,_ in lu('park','garden','grass','village_green','flowerbed','dog_park','playground','grassland','meadow')])
plaza=unary_union([p for p,_ in lu('plaza','pedestrian')])
play=unary_union([p for p,_ in lu('playground')]); pitch=unary_union([p for p,_ in lu('pitch')])
constr=unary_union([p for p,_ in lu('construction','brownfield')]); mil=max((p for p,_ in lu('military')),key=lambda p:p.area)
pedw=unary_union([r['g'].buffer(r['w']/2+.6) for r in paths if r['k']=='pedestrian'])
foot=unary_union([r['g'].buffer(max(1.1,r['w']/2)) for r in paths if r['k'] in('footway','path','steps') and not r['tun'] and not r['bri']])
cyc=unary_union([r['g'].buffer(1.05) for r in paths if r['k']=='cycleway' and not r['tun']])
band=R0.buffer(4.6,quad_segs=3).difference(R0)
NR=G0.difference(R0)
# medians: non-road slivers between carriageways
med=[]
for p in polys(NR,6):
    ins=p.buffer(-9)
    if ins.is_empty and p.area<9000 and p.intersection(BU).area<p.area*.02: med.append(p)
MED=unary_union(med)
blv=[]
BN=('רוטשילד','בן ציון','ח"ן','חן','דוד המלך','בן גוריון','נורדאו','מסריק')
bl_lines=unary_union([r['g'] for r in surf if r['name'] and any(n in r['name'] for n in BN)])
for p in polys(NR,60):
    if p.area<30000 and p.intersection(BU).area<p.area*.04 and p.boundary.length>0:
        near=p.boundary.intersection(bl_lines.buffer(7)).length/p.boundary.length
        if near>.6: blv.append(p)
BLV=unary_union(blv)
print('medians',len(med),'boulevards',len(blv),round(BLV.area))
hab=[p for p,r in lu('plaza') if name(r)=='כיכר הבימה'][0]
surfaces=collections.OrderedDict()
rem=NR.difference(BU.buffer(-.4))
def take(nm,g):
    global rem
    q=pj(rem.intersection(g)); surfaces[nm]=q; rem=pj(rem.difference(g)); print(' ',nm,round(q.area))
take('plaza',unary_union([plaza,pedw]).difference(park.difference(hab)).union(hab))
take('boulevard',BLV)
take('cycle',cyc.difference(plaza))
take('path',foot.intersection(unary_union([park,mil])))
take('playground',play); take('pitch',pitch)
take('median',MED.difference(BLV))
take('grass',park)
take('sidewalk',band)
take('construction',constr)
take('yard',rem.buffer(1))
surfaces['road']=R0
pickle.dump(dict(surfaces=surfaces,T=T,decks=decks,Ucut=Ucut,Ucov=Ucov,Uall=Uall,surf=surf,paths=paths,ramps=ramps,hw=hw,under=under,rails=rails,G0=G0,mil=mil,hab=hab,
  buildings=[(p,{k:v for k,v in r.items() if k!='g'}) for p,r in bl],park=park,constr=constr,PLAY=PLAY,DATA=DATA,BLV=BLV),open(W+'ground.pkl','wb'))
