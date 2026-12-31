"""Step 2: ground surfaces, levels (Ayalon trench, Begin underpass, bridges) -> ground.pkl
Input: roads.pkl (city1.py: street centre lines), municipal plots / buildings / parks / cycle paths (gis.py), hand-traced streets (trace/)."""
import sys, os, pickle, math, collections, numpy as np, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *
import gis, sources, trace_load, shapely, fixes, streets, region
from shapely.geometry import *
from shapely.ops import unary_union, substring, linemerge
from shapely import STRtree, prepare
t0=time.time()
DATA=region.DATA                        # everything that gets geometry
PLAY=region.PLAY; CITY=region.CENTRE       # what only the centre has: army base, Ayalon trench, Begin underpass, Habima square
import terrain; SHORE=None if CITY else terrain.coast()['Z']
D=pickle.load(open(W+'roads.pkl','rb')); roads=D['roads']; rails=D['rails']; U=load('land_use')
def polys(g,mina=0.):
    if g is None or g.is_empty: return []
    if g.geom_type=='Polygon': return [g] if g.area>mina else []
    return [p for p in getattr(g,'geoms',[]) for p in polys(p,mina)] if hasattr(g,'geoms') else []
def clean(g): return shapely.make_valid(g) if not g.is_valid else g
def pj(g): return unary_union([p for p in polys(clean(g))])
TR=trace_load.load(); REG=TR['REG']; print('traced regions',TR['files'],round(REG.area))
# ---------------------------------------------------------------- buildings that stand on the ground
bl,shelters=sources.buildings(DATA); btree=STRtree([b[0] for b in bl]); BU=unary_union([q for p,r in bl for q in fixes.holes(p,r)])
# ---------------------------------------------------------------- plots and street space (municipal land use)
LU=[a for a in gis.layer(514) if a['g'].intersects(DATA)]
ROADS=(set() if CITY else {'מדרכה','דרך משולבת מוצעת'})|{'דרך קיימת','דרך מאושרת','מפגש דרך-מסילה','שצפ כלול בדרך','שביל להולכי רגל','ככר הולכי רגל','כיכר עירונית','תחנת תחבורה ציבורית'}
ROW=unary_union([a['g'] for a in LU if a['t_yeud_karka'] in ROADS]).buffer(.15,join_style='mitre').buffer(-.15,join_style='mitre')
PROP=unary_union([a['g'] for a in LU if a['t_yeud_karka']=='דרך מוצעת'])
OPEN=[a['g'] for a in LU if a['t_yeud_rashi']=='שטחים פתוחים' and a['t_yeud_karka'] not in ROADS]
FREE=() if CITY else ('ללא סיווג','שטח לתכנון בעתיד')   # not planned yet: open ground with streets that no plot shows
if not CITY:                                              # there a street gets the usual width of its kind between the houses
    rest=unary_union([a['g'] for a in LU if a['t_yeud_rashi'] in FREE or a['t_yeud_karka']=='טיילת']+[DATA.difference(unary_union([a['g'] for a in LU]).buffer(.3))]); HALF=dict(primary=13.,secondary=9.,tertiary=7.2,residential=5.4,unclassified=5.4,living_street=4.6)
    more=unary_union([r['g'].buffer(HALF[r['k']] if not r['link'] else 4.5,cap_style='flat',join_style='mitre') for r in roads if r['k'] in HALF]).intersection(rest).difference(BU.buffer(1.2)); more=unary_union(polys(more.buffer(-1).buffer(1),30)); ROW=unary_union([ROW,more]).buffer(.3,join_style='mitre').buffer(-.3,join_style='mitre'); rest=rest.difference(more); OPEN+=polys(rest,20); print('streets on unplanned ground',round(more.area),'open there',round(rest.area))
OPENU=unary_union(OPEN)
PLOTS=[a for a in LU if a['t_yeud_rashi'] not in('תחבורה','שטחים פתוחים')+tuple(FREE)]
ROW=ROW.difference(OPENU.buffer(-.1)); ROWB=ROW.boundary; prepare(ROW); print('street space',round(ROW.area),'open',round(OPENU.area),'plots',len(PLOTS),round(time.time()-t0,1),'s')
# ---------------------------------------------------------------- road widths and lanes
OV={'אליעזר קפלן':3,'קפלן':3,'גבעת התחמושת':3,'השלום':3,'שאול המלך':3,'אבן גבירול':2,'דיזנגוף':2,'שדרות רוטשילד':1,'רוטשילד':1,'בן ציון':1,'שדרות בן ציון':1,'מוזס':2,'יצחק נבון':1,'ארלוזורוב':2,'המסגר':2,'יגאל אלון':2,'הרכבת':2,"המלך ג'ורג'":1,'קרליבך':2,'החשמונאים':2,'לינקולן':1,'ויצמן':2,'יהודה הלוי':1,'נמיר':3,'מרדכי נמיר':3}
mil=max((p for r in U if r['class']=='military' for p in polys(clean(r['g']),30) if p.intersects(DATA)),key=lambda p:p.area) if CITY else Polygon()
streets.fix(roads,TR,box(*PLAY)); roads=streets.close(roads,mil)
def isbegin(r): return CITY and r['name']=='מנחם בגין'
if not CITY: import coast; roads=coast.lower(roads)       # the street under Kikar Atarim, cut at both ends of the lower part
under=[]; ramps=[]; hw=[]; surf=[]; paths=[]; Zc=-6.0; Zt=-7.0
for r in roads:
    if r['bw'] and not r['fw'] and r['lanes']>0:
        r['g']=r['g'].reverse(); r['fw'],r['bw']=True,False; fl=lambda L:[(1-b,1-a) for a,b in L]
        r['tun'],r['bri'],r['cov']=fl(r['tun']),fl(r['bri']),fl(r['cov']); r['con']=[(c,1-a) for c,a in r['con']][::-1]
for r in roads:
    g=r['g']; k=r['k']; c=g.interpolate(.5,normalized=True)
    if isbegin(r): r['lanes'],r['w']=(2,7.6) if r['link'] else (3,10.8)
    elif r['name'] in OV and k!='pedestrian' and k!='service': r['lanes']=OV[r['name']]; r['w']=max(r['w'],r['lanes']*3.4+(2.2 if r['lanes']<2 else 0))
    if r.get('low'): r['under']=True; r['lanes'],r['w']=2,7.8; under.append(r); continue
    if k=='motorway':
        if g.length>200: (ramps if r['link'] else hw).append(r); continue
        r['lanes'],r['w']=1,6.0
    if isbegin(r) and not r['link'] and g.length>30 and -215<c.y<250 and 300<c.x<470: r['under']=True; r['lanes'],r['w']=2,7.8; under.append(r); continue
    t=sum(b-a for a,b in r['tun'])
    if t>.25 or r['noacc'] and k=='service':
        if k in('service','residential','unclassified'): continue
        if t>.6: continue
    (surf if r['lanes']>0 else paths).append(r)
drift=streets.Drift(surf,ROW,DATA.bounds if CITY else (-2720,-1720,-1080,2080),None if CITY else region.NEXT)
for r in surf+paths:
    if not r['bri'] and not r['tun']: r['g']=drift.line(r['g'])
stree=STRtree([r['g'] for r in surf]); OPB=STRtree(OPEN)
def limits(r):
    """distances from the centre line to the plot line on both sides, and to the opposite carriageway on the left"""
    g=r['g']; n=max(3,int(g.length/5)); off=0; out={1:[],-1:[]}; soft={1:0,-1:0}; LO=[]
    for i in range(n):
        s=g.length*(i+.5)/n; p=g.interpolate(s); a=g.interpolate(max(0,s-1)); b=g.interpolate(min(g.length,s+1)); dx,dy=b.x-a.x,b.y-a.y; m=math.hypot(dx,dy) or 1; dx/=m; dy/=m; off+=not ROW.contains(p)
        for sg in(1,-1):
            ray=LineString([(p.x,p.y),(p.x-dy*sg*32,p.y+dx*sg*32)]); d=32.
            if ROW.contains(p):
                q=ray.intersection(ROWB); d=min(d,p.distance(q)) if not q.is_empty else d
                if d<31 and len(OPB.query(Point(p.x-dy*sg*(d+1.5),p.y+dx*sg*(d+1.5)),predicate='within')): soft[sg]+=1
            else: d=None
            for j in btree.query(ray,predicate='intersects'):
                e=p.distance(ray.intersection(bl[j][0])); d=e-.6 if d is None else min(d,e-.1)
            if d is not None: out[sg].append(d)
        ray=LineString([(p.x-dy*1.5,p.y+dx*1.5),(p.x-dy*30,p.y+dx*30)]); d=99.
        if r['fw']!=r['bw']:
            for j in stree.query(ray,predicate='intersects'):
                o=surf[j]
                if o is r or o['fw']==o['bw'] or (o['name']!=r['name'] and not (o['name'] and r['name'] and 'קפלן' in o['name'] and 'קפלן' in r['name'])): continue
                d=min(d,p.distance(ray.intersection(o['g'])))
        LO.append(d)
    q=lambda a,f:float(np.quantile(a,f)) if a else 32.
    return q(out[1],.3),q(out[-1],.3),q(LO,.3),soft[1]>n*.5,soft[-1]>n*.5,off>n*.55
for r in surf:
    L_,R_,lo,sl,sr,plot=limits(r); srv=r['k']=='service'; r['med']=False
    if srv: h=r['w']/2; r['wl'],r['wr']=min(h,max(1.6,L_-.3)),min(h,max(1.6,R_-.3)); r['lanes']=1; continue
    r['wl'],r['wr']=streets.kerbs(r,L_,R_,lo,sl,sr,plot); w=r['wl']+r['wr']; r['lanes']=max(1,min(r['lanes'],int(w/2.8))) if r['fw']!=r['bw'] else 1; r['row']=(round(L_,1),round(R_,1)); r['plot']=plot
def strip(g,wl,wr,cap='flat'):
    off=(wr-wl)/2; c=g if abs(off)<.05 else g.offset_curve(-off)
    if c.is_empty: c=g
    return c.buffer((wl+wr)/2,cap_style=cap,join_style='round',quad_segs=4)
R=[]
for r in surf: r['poly']=strip(r['g'],r['wl'],r['wr'],'round'); R.append(r['poly'])
print('surface',len(surf),'paths',len(paths),'ramps',len(ramps),'hw',len(hw),'under',len(under),round(time.time()-t0,1),'s')
# ---------------------------------------------------------------- Ayalon trench
Tparts=[strip(r['g'],9.6,9.6) for r in hw]+[strip(r['g'],4.4,4.4) for r in ramps]+[g.buffer(5,cap_style='flat') for g in rails]
T=unary_union(Tparts).buffer(21).buffer(-21); T=T.intersection(DATA.buffer(40)); T=Polygon(max(polys(T),key=lambda p:p.area).exterior) if CITY else Polygon()
cutters=[r['poly'].buffer(3.2) for r in surf if not r['bri'] and r['k']!='motorway' and not (r['name'] in('גבעת התחמושת','השלום','מוזס')) and T.intersects(r['poly'])]
T=T.difference(unary_union(cutters)) if cutters else T
station=box(610,40,690,125)
T=T.difference(unary_union([p.buffer(2.5) for p,r in bl if p.intersects(T) and not station.contains(p.centroid) and p.intersection(T).area<p.area*.8]))
T=Polygon(max(polys(T.buffer(-3).buffer(3)),key=lambda p:p.area).exterior).simplify(.6) if CITY else T; CITY and print('trench area',round(T.area),'bounds',[round(v) for v in T.bounds])
def deck(sel,close,extra=0.):
    g=unary_union([r['poly'].buffer(extra) if 'poly' in r else r['g'].buffer(max(r['w'],3.4)/2+extra,cap_style='flat') for r in sel]); return g.buffer(close,join_style='mitre').buffer(-close,join_style='mitre')
hash_=[r for r in surf+paths if r['g'].intersects(T) and (r['name'] in('גבעת התחמושת','השלום') or (r['k'] in('motorway','path','footway','cycleway') and box(560,-60,800,70).contains(r['g'].centroid)))]
moz=[r for r in surf+paths if r['g'].intersects(T) and 270<r['g'].centroid.y<400 and (r['name']=='מוזס' or r['bri'])]
nav=[r for r in surf+paths if r['g'].intersects(T) and r['name'] and 'נבון' in r['name']]; yeh=[r for r in paths if r['g'].intersects(T) and r['name'] and 'יהודית' in r['name']]
stairs=[r for r in paths if r['bri'] and box(590,60,665,145).contains(r['g'].centroid)]; decks=[]
for nm,sel,cl,ex in(('hashalom',hash_,14,1.8),('moses',moz,9,1.2),('navon',nav,3,.6),('yehudit',yeh,1.5,.4),('station',stairs,1,.6)):
    if not sel: print('no deck',nm); continue
    g=deck(sel,cl,ex).intersection(T.buffer(1.0)); g=unary_union(polys(g,25)); decks.append((nm,g)); print('deck',nm,len(sel),round(g.area),[round(v) for v in g.bounds])
DK=unary_union([g for _,g in decks])
# ---------------------------------------------------------------- Begin underpass
HW=3.9 if CITY else 4.7                    # at Kikar Atarim the outer lane runs 3 m beside the axis: with 3.9 every car scraped along the wall
Uall=unary_union([strip(r['g'],HW,HW,'flat') for r in under]).buffer(2.4).buffer(-2.4)
if CITY: Ucut=pj(Uall.intersection(unary_union([box(200,-60,600,31),box(200,97,600,185)]))); Ucov=pj(Uall.intersection(box(200,31,600,97))); R.append(pj(Uall.difference(box(200,-60,600,185))))
else: Ucov=pj(Uall.intersection(SHORE['deck'])); Ucut=pj(Uall.difference(SHORE['deck'].buffer(.05)))
# ---------------------------------------------------------------- asphalt
nodes=collections.defaultdict(list)
for r in surf:
    cs=r['g'].coords; nodes[(round(cs[0][0],1),round(cs[0][1],1))].append(r); nodes[(round(cs[-1][0],1),round(cs[-1][1],1))].append(r)
R0=unary_union(R); fill=[]; plotu=DATA.buffer(50).difference(ROW).buffer(0); prepare(plotu)
for (x,y),v in nodes.items():
    if len(v)<3 or REG.contains(Point(x,y)): continue
    big=[r for r in v if r['k']!='service']
    if len(big)>=3:                                       # junction: the street space minus a pavement along the plots gives real corner radii
        rad=min(22.,max(r['wl']+r['wr'] for r in big)*.75+4); sw=min(max(1.4,min(r['row'][0]-r['wl'],r['row'][1]-r['wr'])) for r in big if 'row' in r); d=Point(x,y).buffer(rad); j=ROW.intersection(d).difference(plotu.intersection(d.buffer(9)).buffer(min(3.4,max(1.6,sw)),quad_segs=5))
        fill+=[p for p in polys(j,4) if p.intersects(Point(x,y).buffer(5))]
    else:
        d=Point(x,y).buffer(24); fill.append(R0.intersection(d).buffer(3.6,quad_segs=5).buffer(-3.6,quad_segs=5).intersection(Point(x,y).buffer(14)))
R0=unary_union([R0]+fill).difference(BU.buffer(.6))
srvp=unary_union([r['poly'] for r in surf if r['k']=='service' or r.get('alley') or r.get('plot')]+[r['poly'] for r in surf if r['bri']]+[Uall])
near=ROW.union(PROP).union(DATA.difference(unary_union([a['g'] for a in LU]).buffer(.6))).buffer(.7,join_style='mitre').buffer(-2.,join_style='mitre').union(srvp); R0=R0.intersection(near.buffer(.05))
if not REG.is_empty: R0=pj(R0.difference(REG)).union(pj(unary_union([o['g'] for o in TR['road']]).intersection(REG)))
G0=DATA.difference(T).union(DK.intersection(DATA)).difference(Ucut) if CITY else pj(DATA.intersection(SHORE['land']).difference(SHORE['deck']).difference(Ucut)); R0=pj(R0.intersection(G0).buffer(.06).buffer(-.12).buffer(.06)).simplify(.07); R0=unary_union(polys(R0,6)); print('asphalt',round(R0.area),round(time.time()-t0,1),'s')
# ---------------------------------------------------------------- everything else
def lu(*cl): return [(p,r) for r in U if r['class'] in cl for p in polys(clean(r['g']),30) if p.intersects(DATA)]
park=unary_union([p for p,_ in lu('park','garden','grass','village_green','flowerbed','dog_park','playground','grassland','meadow')]+[a['g'] for a in gis.layer(551)])
plaza=unary_union([p for p,_ in lu('plaza','pedestrian')]); play=unary_union([p for p,_ in lu('playground')]); pitch=unary_union([p for p,_ in lu('pitch')])
sites=[a['g'] for a in gis.layer(499) if a['matzav_bniya'] in('עבודות עפר וביסוס','גמר יסודות','תחילת עבודות') and a['g'].area>250 and a['g'].intersection(BU).area<.12*a['g'].area]; constr=unary_union(sites+[p for p,_ in lu('construction','brownfield')]).difference(ROW); print('open building sites',len(sites))
pedw=unary_union([r['g'].buffer(r['w']/2+.6) for r in paths if r['k']=='pedestrian']); foot=unary_union([r['g'].buffer(max(1.1,r['w']/2)) for r in paths if r['k'] in('footway','path','steps') and not r['tun'] and not r['bri']])
cyc=unary_union([a['g'].buffer(max(.75,min(1.6,(a['width'] or 1.8)/2)),cap_style='flat') for a in gis.layer(577) if a['miflas']!='כביש'])
hab=[p for p,r in lu('plaza') if name(r)=='כיכר הבימה'][0] if CITY else Polygon(); NR=G0.difference(R0)
med=[]; blv=[]; nb=plotu.difference(OPENU.buffer(.2)).buffer(.6); prepare(nb)
for p in polys(NR.intersection(ROW.union(OPENU).buffer(.3)),3):
    if p.intersects(REG) and p.intersection(REG).area>.5*p.area: continue
    if p.intersects(nb): continue
    w=2*p.area/p.length if p.length else 0
    (blv if (w>4.2 and p.area>140) else med).append(p)
MED=unary_union(med); BLV=unary_union(blv).union(unary_union([p for p in OPEN if p.length>90 and 2*p.area/p.length<13 and p.buffer(3).intersection(R0).area>.12*p.buffer(3).area and p.intersection(BU).area<.04*p.area])); print('medians',len(med),'boulevards',len(blv),round(BLV.area))
surfaces=collections.OrderedDict(); BUS=BU.buffer(-.4,join_style='mitre').simplify(.1); QT=256   # work in 256 m tiles: differences of small pieces are fast
x0,y0,x1,y1=DATA.bounds; tl=[(x,y) for x in range(math.floor(x0/QT)*QT,math.ceil(x1/QT)*QT,QT) for y in range(math.floor(y0/QT)*QT,math.ceil(y1/QT)*QT,QT)]
def clip(g,t): return pj(cut(g,t[0],t[1],t[0]+QT,t[1]+QT)) if not g.is_empty else g
REMT={t:pj(clip(G0,t).difference(clip(R0,t)).difference(clip(BUS,t))) for t in tl}
def take(nm,g,say=True):
    n=0; g=pj(g)
    for t in tl:
        r=REMT[t]
        if r.is_empty: continue
        c=clip(g,t)
        if c.is_empty: continue
        q=pj(r.intersection(c)); 
        if q.is_empty: continue
        REMT[t]=pj(r.difference(c)); surfaces.setdefault(nm,[]).extend(polys(q,.05)); n+=q.area
    surfaces.setdefault(nm,[]); say and print(' ',nm,round(n),round(time.time()-t0,1),'s')
if not REG.is_empty:                                      # inside the traced regions the tracing decides
    M=dict(grass='median',planted='median',lawn='median',lawn_synthetic='median',paved='sidewalk',stone='plaza',concrete='slab',cycle='cycle',water='water',wood='wood',gravel='path',soil='soil',rubber='playground'); 
    for o in sorted(TR['area'],key=lambda o:o['g'].area): take(M.get(o['k'],'sidewalk'),o['g'].intersection(REG),False)
    take('sidewalk',REG); print('traced areas',{k:round(sum(p.area for p in v)) for k,v in surfaces.items()})
take('plaza',unary_union([plaza,pedw]).difference(park.difference(hab)).union(hab)); take('cycle',cyc.difference(plaza)); take('boulevard',BLV)
take('path',foot.intersection(unary_union([park,mil]+OPEN))); take('playground',play); take('pitch',pitch); take('median',MED); take('construction',constr)
if CITY: take('grass',unary_union([park,OPENU]))
else:                                                     # parks, promenade and car parks as the photo shows them
    import coast as co_; HZ=terrain.coast()['z']['land']; gy,gx=np.gradient(HZ.astype(float),co_.F); SL=np.hypot(gx,gy)
    st_=lambda lim:unary_union([box(co_.X0+i*4-2,co_.Y0+j*4-2,co_.X0+i*4+2,co_.Y0+j*4+2) for j,i in zip(*np.nonzero(SL>lim))]).buffer(4).buffer(-4)
    A1,A2=st_(.26),st_(.48); open_=unary_union([park,OPENU]).difference(R0.buffer(2)); take('soil',A2.intersection(open_)); take('grass',A1.intersection(open_))        # nobody paves a cliff: earth, with grass on the gentler parts
    import photo; C_=photo.Photo().ground(unary_union([park,OPENU]).intersection(G0).buffer(0)); beach=SHORE['sand'].buffer(46); walkway=unary_union([a['g'] for a in LU if a['t_yeud_karka'] in('טיילת','חוף ים','חוף רחצה')]).union(beach)
    take('grass',C_['green']); take('path',C_['path'].difference(beach)); take('yard_asphalt',C_['dark'].difference(walkway).intersection(unary_union([r['g'].buffer(26) for r in surf if r['k']=='service'] or [Polygon()])))
    take('grass',park.difference(walkway))                 # what lies in the shade of the trees
take('sidewalk',ROW.union(PROP.intersection(R0.buffer(9))) if CITY else unary_union([ROW,PROP.intersection(R0.buffer(9)),OPENU,park])); inrow=DATA.difference(unary_union([a['g'] for a in LU]).buffer(.5)); take('sidewalk',R0.buffer(3.4,quad_segs=3).intersection(inrow))
# yards plot by plot, so that each one has its own ground (read from the photo: green, paved, parking, bare)
import photo; PH=photo.Photo(); yards=[]; cnt=collections.Counter()
cells=[]                                                  # cut the rest into 64 m cells first: plots then only meet small pieces
for t,g in REMT.items():
    for cx in range(t[0],t[0]+QT,64):
        for cy in range(t[1],t[1]+QT,64): cells+=polys(cut(g,cx,cy,cx+64,cy+64),.2)
ctree=STRtree(cells); print('yard cells',len(cells),round(time.time()-t0,1),'s')
left=[]
for a in PLOTS:
    if not a['g'].intersects(DATA): continue
    q=ctree.query(a['g'],predicate='intersects')
    if not len(q): continue
    for p in polys(unary_union([cells[j].intersection(a['g']) for j in q]).buffer(.01,join_style='mitre'),3):
        v=PH.sample(p); k='paved'
        if len(v)>8:
            r_,g_,b_=v.T; lum=v.mean(1); gr=float(np.mean((g_>r_*1.02)&(g_>b_*1.10))); m=np.median(v[lum>=np.percentile(lum,30)],0); sat=(m.max()-m.min())/max(m.max(),1)
            k='green' if gr>.42 else 'soil' if m[0]>m[2]*1.22 and m.mean()>85 else 'asphalt' if m.mean()<104 and sat<.13 else 'paved'
        yards.append((p,k)); cnt[k]+=1
print('yards sampled',len(yards),round(time.time()-t0,1),'s')
PU=unary_union([a['g'] for a in PLOTS]).buffer(.02)
for c in cells:
    for p in polys(c.difference(PU) if not PU.contains(c) else None,1): yards.append((p,'paved')); cnt['rest']+=1
print('yards',dict(cnt))
if not CITY:                                              # the same for steep yards
    n_=[]
    for p,k in yards:
        if k!='paved' or not p.intersects(A1): n_.append((p,k)); continue
        for g,q in((p.difference(A1),'paved'),(p.intersection(A1).difference(A2),'green'),(p.intersection(A2),'soil')): n_+=[(z,q) for z in polys(g,1)]
    print('steep yards',round(A1.area),round(A2.area),'m2, pieces',len(yards),'->',len(n_)); yards=n_
for k in('green','soil','asphalt','paved'): surfaces['yard_'+k]=polys(unary_union([p for p,q in yards if q==k]).simplify(.12))+(surfaces.get('yard_'+k) or [])
for k in list(surfaces):
    if not k.startswith('yard'): surfaces[k]=polys(MultiPolygon([p for p in surfaces[k] if p.area>.05]).simplify(.05))
surfaces['road']=polys(R0)
if not CITY:                                              # the strip along the sea: kind@zone, each zone with its own heights (coast.py)
    TR_=coast.treads(SHORE); POOL=pj(unary_union([r['g'] for r in load('water') if r['class'] in('swimming_pool','water','pond') and 'olygon' in r['g'].geom_type and r['g'].area<3000 and r['g'].within(SHORE['land'].buffer(1))]).difference(BUS.buffer(.3))); ST_=unary_union([g.buffer(.01) for g in TR_]+[POOL])
    for k in list(surfaces): surfaces[k]=[q for p in surfaces[k] for q in (polys(p.difference(ST_)) if p.intersects(ST_) else [p])]
    own=box(*region.OWN); sea=box(region.OWN[0],region.OWN[1],region.OWN[2],region.OWN[3]).intersection(SHORE['sea'])
    for k,g in dict([('slab@%d'%i,g) for i,g in enumerate(TR_)],**{'sand@sand':SHORE['sand'],'rock@rock':SHORE['rock'],'slab@quay':SHORE['quay'],'wood@pier':SHORE['pier'].intersection(SHORE['basin'].buffer(1)),'seabed@sea':sea,'seabed@basin':SHORE['basin'],'plaza@deck':SHORE['deck'].difference(BUS).difference(POOL),'water@pool':POOL}).items(): surfaces[k]=polys(clean(g.intersection(own)))
surfaces={k:MultiPolygon([q for p in v for q in polys(clean(p),.05)]) for k,v in surfaces.items()}; print('points',{k:shapely.get_num_coordinates(v) for k,v in surfaces.items()})
# low garden walls along the front of the plots
fences=[]; 
def segs(g):
    if g.is_empty: return []
    if g.geom_type=='LineString': return [g]
    return [q for x in getattr(g,'geoms',[]) for q in segs(x)]
import random; rnd=random.Random(3); RB=ROW.buffer(.25); rc=[]
for cx in range(math.floor(PLAY[0]/64)*64,math.ceil(PLAY[2]/64)*64,64):
    for cy in range(math.floor(PLAY[1]/64)*64,math.ceil(PLAY[3]/64)*64,64): rc+=polys(cut(RB,cx,cy,cx+64,cy+64))
rct=STRtree(rc); BUC=[p.buffer(1.1) for p,_ in bl]; but=STRtree(BUC)
for a in PLOTS:
    if a['t_yeud_rashi'] not in('מגורים','מגורים-תעסוקה מעורב') or not box(*PLAY).intersects(a['g']): continue
    e=a['g'].boundary; q=rct.query(e,predicate='intersects')
    if not len(q): continue
    f=e.intersection(unary_union([rc[j] for j in q])); q=but.query(f,predicate='intersects'); f=f.difference(unary_union([BUC[j] for j in q])) if len(q) else f; L=[l for l in segs(linemerge(f) if f.geom_type=='MultiLineString' else f) if l.length>2.5]
    if not L: continue
    z=rnd.random(); kind=0 if z<.42 else 1 if z<.72 else 2 if z<.82 else 3 if z<.90 else -1
    if kind<0: continue
    h=[.62,.62,1.1,1.25][kind]*(.8+.5*rnd.random())
    for l in L:
        gap=l.length*(.3+.4*rnd.random()); w=1.5 if rnd.random()<.7 or l.length<9 else 3.2
        for s0,s1 in((0,gap-w/2),(gap+w/2,l.length)):
            if s1-s0<.8: continue
            c=list(substring(l,s0,s1).simplify(.06).coords)
            for p,q in zip(c[:-1],c[1:]):
                if math.dist(p,q)>.25: fences.append((p[0],p[1],q[0],q[1],round(h,2),kind))
print('front walls',len(fences),round(sum(math.dist(f[:2],f[2:4]) for f in fences)),'m',round(time.time()-t0,1),'s')
pickle.dump(dict(surfaces=surfaces,T=T,decks=decks,Ucut=Ucut,Ucov=Ucov,Uall=Uall,surf=surf,paths=paths,ramps=ramps,hw=hw,under=under,rails=rails,G0=G0,mil=mil,hab=hab,buildings=bl,shelters=shelters,park=pj(unary_union([park,OPENU])),constr=constr,PLAY=PLAY,DATA=DATA,BLV=BLV,ROW=ROW,fences=fences,trace=TR,yards=yards,drift=(drift.X,drift.Y,drift.F),**({} if CITY else dict(shore=SHORE,flights=[(-1642.6,1338.2,-1629.9,1373.4,4.2),(-1586.6,1505.6,-1599.6,1466.0,4.2)]))),open(W+'ground.pkl','wb'))
