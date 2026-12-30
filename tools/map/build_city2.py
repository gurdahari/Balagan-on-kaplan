"""Step 4: buildings, shops, props, pedestrian paths, parking, ambient light map -> game/assets/city/"""
import sys, os, pickle, math, random, collections, json, re, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..'))
from geo import *
import gis, photo, terrain, time
from pack import write_pack
import shapely
from shapely.geometry import *
from shapely.ops import unary_union, substring, polylabel
from shapely import STRtree, prepare
from PIL import Image, ImageDraw
os.makedirs(OUT,exist_ok=True)
G=pickle.load(open(W+'ground.pkl','rb')); A=pickle.load(open(W+'city_a.pkl','rb')); S=G['surfaces']; PLAY=G['PLAY']; DATA=G['DATA']; PB=box(*PLAY); surf=G['surf']
I=load('infrastructure'); L=load('land'); PL=load('place'); SEG=load('segment'); rnd=random.Random(11)
def polys(g,mina=.02):
    if g is None or g.is_empty: return []
    if g.geom_type=='Polygon': return [g] if g.area>mina else []
    return [p for q in getattr(g,'geoms',[]) for p in polys(q,mina)]
def lines(g):
    if g.is_empty: return []
    if g.geom_type in('LineString','LinearRing'): return [g]
    return [p for q in getattr(g,'geoms',[]) for p in lines(q)]
# ------------------------------------------------------------------ building list
t0=time.time()
STY=['bauhaus','block','modern','office','glass_blue','glass_grey','glass_dark','fins','resi','grid','stone','public','shed','concrete','bronze']; SI={s:i for i,s in enumerate(STY)}
PH=photo.Photo(); LU=[a for a in gis.layer(514) if a['t_yeud_rashi'] not in('תחבורה','שטחים פתוחים')]; lut=STRtree([a['g'] for a in LU]); PRES=[a['g'] for a in gis.layer(682)]; prt=STRtree(PRES)
def zone(c):
    q=lut.query(c,predicate='within'); return LU[int(q[0])]['t_yeud_rashi'] if len(q) else ''
fl=[(p,r) for p,r in G['buildings'] if r['num_floors']]; ft=STRtree([p.centroid for p,_ in fl]); ff=[r['num_floors'] for _,r in fl]
sarona=box(-20,-160,330,52)
def style(p,r,c,f,z):
    y=r['year']; use=r['use']; home='מגורים' in z and 'תעסוקה' not in z; w=lambda d:rnd.choices(list(d),list(d.values()))[0]
    if use=='temp' or p.area<45 and f<2: return 'shed'
    if sarona.contains(c) and p.area<900 and f<=3: return 'stone'
    if f>=22: return w(dict(resi=5,fins=2,modern=1)) if home or 'מגורים' in z and rnd.random()<.6 else w(dict(glass_blue=4,glass_grey=4,fins=2,glass_dark=2,grid=1))
    if f>=10: return w(dict(resi=4,modern=4,office=1)) if home else w(dict(office=3,glass_grey=3,bronze=2,glass_dark=2,modern=1))
    if use=='public' or z=='מבנים ומוסדות ציבור': return 'public' if p.area>900 else w(dict(concrete=3,public=1))
    old=len(prt.query(c,predicate='within'))>0
    if old and y<1956: return 'bauhaus'
    if y:
        if y<1949: return w(dict(bauhaus=9,block=1))
        if y<1975: return w(dict(block=8,bauhaus=1,office=1)) if home else w(dict(block=5,office=4,concrete=2))
        if y<1999: return w(dict(modern=5,block=4)) if home else w(dict(office=5,concrete=2,bronze=1))
        return w(dict(modern=1)) if home else w(dict(office=2,glass_grey=2,modern=2,bronze=1))
    if c.x<-380: return w(dict(bauhaus=62,block=24,modern=14))
    return w(dict(bauhaus=2,block=5,modern=2)) if home else w(dict(block=4,office=3,modern=1,shed=1))
B=[]; seen=set()
for idx,(p,r) in enumerate(sorted(G['buildings'],key=lambda t:-t[0].area)):
    if p.is_empty or p.area<7: continue
    c=p.centroid; key=(round(c.x),round(c.y),round(p.area))
    if key in seen: continue
    seen.add(key); inplay=PB.contains(c); f=r['num_floors']; h=r['height']; z=zone(c)
    if not f:
        v=sorted((fl[k][0].centroid.distance(c),ff[k]) for k in ft.query(c.buffer(130)))[:7]; v=sorted(x for _,x in v if x<11); f=max(1,(v[len(v)//2] if v else 4)+rnd.choice([-1,0,0,0,1]))
        if p.area<45: f=1
        elif p.area<110: f=min(f,2)
        h=None
    if not h: h=f*3.2+(.7 if f<8 else 1.2)+(.7 if f>1 else 0)
    st=r.get('st') or style(p,r,c,f,z); rf=PH.roof(p) if DATA.buffer(-150).contains(c) else None; tiles=bool(rf and rf['red']>.33 and p.area<1100 and f<=4)
    site=r['use']=='site' or r['lm']=='spiral'; tint=[255,255,255]
    if rf: m=np.array(rf['rgb']); tint=[int(v) for v in np.clip(m/max(150.,m.max()*.62+62)*235,70,255)]
    B.append(dict(p=p,h=float(h),f=int(f),st='stone' if tiles and f<=2 and sarona.contains(c) else st,lm=r['lm'],n=r['nm'],inplay=inplay,mh=0.,roof=1 if tiles else 0,parts=False,sub='civic' if r['use']=='public' else 'commercial' if z in('תעסוקה','מסחר') else '',pil=bool(r['pilotis']) and f>1,pv=bool(rf and rf['dark']>.30 and p.area>260 and f>1 and not tiles),site=site,tint=tint,year=r['year'],id=r['id'],zone=z))
bt=STRtree([b['p'] for b in B])
for i,b in enumerate(B):                                 # towers on podiums: keep both, the podium keeps its own low height
    b['on']=0; q=b['p'].representative_point()
    for j in bt.query(q,predicate='within'):
        o=B[int(j)]
        if j!=i and o['p'].area>b['p'].area*1.25 and o['h']<b['h']-2: b['on']=1; b['host']=int(j)
print('buildings',len(B),'on podium',sum(b['on'] for b in B),collections.Counter(b['st'] for b in B).most_common(),'tiles',sum(b['roof'] for b in B),'pv',sum(b['pv'] for b in B),'pilotis',sum(b['pil'] for b in B),'sites',sum(b['site'] for b in B),round(time.time()-t0,1),'s')
# ------------------------------------------------------------------ street edges
def union(*k): return unary_union([p for q in k for p in polys(S[q])])
roadp=union('road'); prepare(roadp); WP=[p for k in('sidewalk','plaza','boulevard','path','cycle') for p in polys(S[k])]; WT=STRtree(WP); RP=[p for t in range(0,1) for p in polys(roadp)]; 
def wdist(q): j,d=WT.query_nearest(q,return_distance=True); return float(d[0])
solid=STRtree([b['p'] for b in B]); RT=STRtree([r['g'] for r in surf])
MAIN=('primary','secondary','tertiary')
def edge_info(b,ax,ay,bx,by):
    L_=math.hypot(bx-ax,by-ay)
    if L_<1.2: return 0
    nx,ny=(by-ay)/L_,-(bx-ax)/L_   # outward for ccw ring
    mx,my=(ax+bx)/2,(ay+by)/2; p1=Point(mx+nx*1.0,my+ny*1.0)
    for j in solid.query(p1):
        if B[j] is not b and B[j]['p'].contains(p1) and B[j]['h']>=b['h']*.6: return 1       # party wall
    q=LineString([(mx+nx*.6,my+ny*.6),(mx+nx*13,my+ny*13)])
    if len(WT.query(q,predicate='intersects')) or roadp.intersects(q):
        for j in solid.query(q):
            if B[j] is not b and not B[j]['on'] and B[j]['p'].intersects(q): 
                d=B[j]['p'].distance(Point(mx,my)); w=wdist(Point(mx,my))
                if d<w: return 0
        d=wdist(Point(mx+nx*.3,my+ny*.3)); return 2 if d<5.5 else 3   # 2 on the street line, 3 set back
    return 0
BUS={'בתי קפה ומסעדות':'cafe|rest|rest','מזנונים':'falafel','קיוסקים':'juice','מסחר בביגוד וטקסטיל':'clothes','מסחר בנעליים':'clothes','מסחר בתיקים ומזוודות':'clothes','מסחר בתכשיטים':'clothes','שעונים וצורפים':'clothes','מסחר קמעוני כללי':'home|market','כל בו לבית':'home',
 'מסחר במזון':'market','סופר מרקט':'market','חנות מכולת':'market','מסחר בפירות וירקות':'market','מסחר במשקאות':'market','מספרה':'barber','מכוני יופי':'barber','מסחר במוצרי קוסמטיקה':'barber|pharm','בית מרקחת':'pharm','מסחר באופטיקה':'pharm','מסחר במחשבים וטלפונים':'electro','מסחר במוצרי וצרכי חשמל':'electro',
 'סניף בנק':'bank','"שרותי מט"ח"':'bank','מכוני כושר ואולמות ספורט':'gym','אולמות התעמלות':'gym','מסחר בספרים':'books','מסחר בצורכי משרד':'books','מסחר בפרחים':'flowers','מסחר בדברי אומנות':'gallery','מסחר בדברי מאפה':'juice','גלידריה':'juice','הכנה וממכר מיצים':'juice','מסחר בצרכי פנאי וספורט':'sport','מסחר בכלי תחבורה':'sport',
 'מסחר בצעצועים ומתנות':'home','מסחר וציוד לבעלי חיים':'pets','מרפאות לבעלי חיים':'pets','משרד תיווך':'office','סוכנויות נסיעות':'office','מקומות לבילוי ופנאי':'bar','אולם ארועים':'bar','מסחר בצרכי בניין וציוד טכני':'home'}
SHOPS=[(a['g'],rnd.choice(BUS[a['shimush']].split('|'))) for a in gis.layer(925) if a['shimush'] in BUS and PB.contains(a['g'])]; print('real shops in the area',len(SHOPS))
for g,k in SHOPS:
    j,d=bt.query_nearest(g,return_distance=True)
    if len(j) and d[0]<16: B[int(min(j,key=lambda i:B[int(i)]['p'].area))].setdefault('retail',[]).append(k)
KINDS=['rest','falafel','cafe','bar','clothes','market','electro','pharm','barber','flowers','gallery','bank','gym','books','home','sport','juice','office','pets']; KI={k:i for i,k in enumerate(KINDS)}
nedge=0
for b in B:
    p=shapely.geometry.polygon.orient(b['p'].simplify(.12),1.0)
    if p.geom_type!='Polygon' or p.is_empty: p=shapely.geometry.polygon.orient(b['p'],1.0)
    b['rings']=[list(p.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in p.interiors if Polygon(h).area>4]; b['q']=p; b['e']=[]
    b.setdefault('retail',[])
    for k,ring in enumerate(b['rings']):
        for i in range(len(ring)):
            a,c=ring[i],ring[(i+1)%len(ring)]; b['e'].append(edge_info(b,*a,*c) if (k==0 and b['inplay']) else 0); nedge+=1
    # shops: enough retail POIs, or on a main street
    st2=[i for i,e in enumerate(b['e'][:len(b['rings'][0])]) if e in(2,)]
    b['shops']=0
    if st2 and b['inplay'] and b['st'] not in('stone','shed','public') and b['f']>1:
        i=max(st2,key=lambda i:math.dist(b['rings'][0][i],b['rings'][0][(i+1)%len(b['rings'][0])])); a,c=b['rings'][0][i],b['rings'][0][(i+1)%len(b['rings'][0])]; m=Point((a[0]+c[0])/2,(a[1]+c[1])/2)
        kk=[surf[j]['k'] for j in RT.query(m.buffer(24)) if surf[j]['g'].distance(m)<24]
        main=any(k in MAIN for k in kk); b['shops']=1 if b['retail'] or (main and not b['pil'] and b['zone'] not in('מגורים','מבנים ומוסדות ציבור') and rnd.random()<.6) else 0
print('edges',nedge,'street',sum(e==2 for b in B for e in b['e']),'shops',sum(b['shops'] for b in B))
# ------------------------------------------------------------------ enterable rooms
print('edges done',round(time.time()-t0,1),'s'); KIRYA=G['mil'] if G['mil'] is not None else Polygon(); doors=[]; used=[]
TARGET=dict(cafe=11,market=9,clothes=9,falafel=6,rest=6,bar=6,pharm=4,electro=4,barber=4,gym=3,gallery=4,books=3,flowers=2,bank=3,juice=2,sport=2,home=2); have=collections.Counter()
def fit(b,i,w,d):
    ring=b['rings'][0]; a,c=ring[i],ring[(i+1)%len(ring)]; L_=math.dist(a,c)
    if L_<w+.8: return None
    ux,uy=(c[0]-a[0])/L_,(c[1]-a[1])/L_; nx,ny=uy,-ux; best=None
    for t in np.linspace((w/2+.4),(L_-w/2-.4),max(1,int((L_-w)/2)+1)):
        x,y=a[0]+ux*t,a[1]+uy*t; q=Polygon([(x-ux*w/2-nx*.05,y-uy*w/2-ny*.05),(x+ux*w/2-nx*.05,y+uy*w/2-ny*.05),(x+ux*w/2-nx*d,y+uy*w/2-ny*d),(x-ux*w/2-nx*d,y-uy*w/2-ny*d)])
        if b['q'].buffer(.12).contains(q):
            s=abs(t-L_/2)
            if best is None or s<best[0]: best=(s,x,y,t,q)
    return best and (best[1],best[2],math.atan2(ny,nx),best[3],best[4])
cen=Point(-120,20); order=sorted([b for b in B if b['shops'] and not b['lm'] and not b['on'] and not KIRYA.buffer(5).contains(b['p'])],key=lambda b:b['p'].centroid.distance(cen)+rnd.random()*420)
for b in order:
    st2=[i for i,e in enumerate(b['e'][:len(b['rings'][0])]) if e==2]; rs=[r for r in b['retail'] if have[r]<TARGET.get(r,0)] or [k for k in TARGET if have[k]<TARGET[k]]
    if not rs: break
    c=b['p'].centroid
    if any(math.dist((c.x,c.y),u)<52 for u in used): continue
    k=rnd.choice(rs); w,d={'market':(9.6,11.2),'gym':(9.6,12.8),'bar':(9.6,11.2),'rest':(9.6,11.2),'gallery':(9.6,9.6),'clothes':(9.6,9.6),'bank':(9.6,9.6)}.get(k,(6.4,8.0))
    for i in sorted(st2,key=lambda i:-math.dist(b['rings'][0][i],b['rings'][0][(i+1)%len(b['rings'][0])])):
        f=fit(b,i,w,d) or (fit(b,i,6.4,8.0) if k not in('market','gym') else None)
        if f:
            ww=w if fit(b,i,w,d) else 6.4; dd=d if ww==w else 8.0
            f=fit(b,i,ww,dd); have[k]+=1; used.append((c.x,c.y)); b.setdefault('open',[]).append((i,f[3],ww,dd)); doors.append(dict(t=k,x=f[0],y=f[1],a=f[2],w=ww,d=dd,b=b)); break
print('open shops',len(doors),dict(have))
# lobbies with a lift to the roof
lob=0
for b in sorted(B,key=lambda b:b['p'].centroid.distance(cen)+rnd.random()*500):
    if lob>=34: break
    if not b['inplay'] or b['lm'] or b['on'] or b.get('open') or b['st'] in('stone','shed','public') or b['f']<3 or KIRYA.buffer(5).contains(b['p']): continue
    c=b['p'].centroid
    if any(math.dist((c.x,c.y),u)<44 for u in used): continue
    for i,e in sorted(enumerate(b['e'][:len(b['rings'][0])]),key=lambda t:-math.dist(b['rings'][0][t[0]],b['rings'][0][(t[0]+1)%len(b['rings'][0])])):
        if e not in(2,3): continue
        f=fit(b,i,6.4,8.0)
        if f: b.setdefault('open',[]).append((i,f[3],6.4,8.0)); doors.append(dict(t='lobby',x=f[0],y=f[1],a=f[2],w=6.4,d=8.0,b=b)); used.append((c.x,c.y)); lob+=1; break
print('lobbies',lob)
# ------------------------------------------------------------------ street props
props=collections.defaultdict(list)   # kind -> [x,y,angle,scale/var]
blds=unary_union([b['p'] for b in B if b['inplay']]); prepare(blds); decks=unary_union([g for _,g in G['decks']]); T=G['T']; Ucut=G['Ucut']; bad=unary_union([T.buffer(1.5),Ucut.buffer(1.5)]); prepare(bad)
grid={}
def free(x,y,r):
    i,j=int(x//4),int(y//4); m=int(math.ceil(r/4))
    for a in range(i-m,i+m+1):
        for b in range(j-m,j+m+1):
            for (px,py,pr) in grid.get((a,b),()):
                if (px-x)**2+(py-y)**2<max(r,pr)**2: return False
    return True
def put(kind,x,y,a=0.,s=1.,r=1.6,chk=True):
    if chk and not free(x,y,r): return False
    grid.setdefault((int(x//4),int(y//4)),[]).append((x,y,r)); props[kind].append((x,y,a,s)); return True
xwp=[Point(c['x'],c['y']) for c in A['xw']]; xt=STRtree(xwp); XW=A['xw']
def near_xw(x,y,m=2.2):
    for j in xt.query(Point(x,y).buffer(14)):
        c=XW[j]; dx,dy=x-c['x'],y-c['y']; u=dx*math.cos(c['th'])+dy*math.sin(c['th']); v=-dx*math.sin(c['th'])+dy*math.cos(c['th'])
        if abs(u)<c['d']/2+m and abs(v)<c['w']/2+4: return True
    return False
doorp=[(d['x']+math.cos(d['a'])*2,d['y']+math.sin(d['a'])*2) for d in doors]
def near_door(x,y,r=2.6): return any((x-a)**2+(y-b)**2<r*r for a,b in doorp)
RT_=STRtree([r['g'] for r in surf]); EDGE=[ls for p in polys(roadp) for ls in [LineString(p.exterior.coords)]+[LineString(h.coords) for h in p.interiors]]; ET=STRtree(EDGE)
def kerb_out(x,y,m=.75):
    """a point that lies on the asphalt moves to just behind the nearest kerb; None if that is far away"""
    P_=Point(x,y)
    if not roadp.contains(P_): return x,y
    j,d=ET.query_nearest(P_,return_distance=True); d=float(d[0]); e=EDGE[int(j[0])]
    if d>3.6: return None
    q=e.interpolate(e.project(P_)); k=(d+m)/max(d,1e-3); return x+(q.x-x)*k,y+(q.y-y)*k
def to_road(x,y):
    P_=Point(x,y); j,d=RT_.query_nearest(P_,return_distance=True); g=surf[int(j[0])]['g']; q=g.interpolate(g.project(P_)); return math.atan2(q.y-y,q.x-x),float(d[0]),surf[int(j[0])]
def okp(x,y,m=.2): P_=Point(x,y); return not bad.contains(P_) and (not blds.contains(P_) if m<=0 else not bldt(P_,m))
BLP=[b['p'] for b in B if b['inplay']]; BLT=STRtree(BLP)
def bldt(P_,m): return len(BLT.query(P_.buffer(m),predicate='intersects'))>0
tm=time.time()
# bus stops: municipal shelters (real outline) and stop posts
for g in G['shelters']:
    c=g.centroid
    if not PB.contains(c) or bad.contains(c): continue
    mr=list(g.minimum_rotated_rectangle.exterior.coords); a_,b_,c_=mr[0],mr[1],mr[2]; u=max(((b_[0]-a_[0],b_[1]-a_[1]),(c_[0]-b_[0],c_[1]-b_[1])),key=lambda v:math.hypot(*v)); an=math.atan2(-u[0],u[1]); t,_,_=to_road(c.x,c.y)
    if math.cos(an-t)<0: an+=math.pi
    k=kerb_out(c.x,c.y,1.1)
    if k: put('busstop',k[0],k[1],an,max(.6,min(1.6,math.hypot(*u)/4.)),r=3,chk=False)
BSH=STRtree([Point(p[0],p[1]) for p in props['busstop']]) if props['busstop'] else None
for a in gis.layer(956):
    g=a['g']; k=kerb_out(g.x,g.y,.6)
    if not PB.contains(g) or not k or not okp(*k): continue
    put('busflag',k[0],k[1],to_road(*k)[0],1,r=.8)
# lamp posts, exactly where they stand
KL={'דקורטיבי':'lamp2','עץ':'lamp2','חח"י ברזל':'pole','חח"י עץ':'pole','חח"י בטון':'pole','גבוה':'lampH'}
for a in gis.layer(543):
    g=a['g']; t=a['t_sug'] or ''
    if not PB.buffer(20).contains(g) or t=='בתוך קיר': continue
    k=kerb_out(g.x,g.y,.5)
    if not k or not okp(*k,m=.1) or near_door(*k,1.2): continue
    an,d,_=to_road(*k); n=max(1,min(4,int(a['ms_panasim'] or 1))) if (a['ms_panasim'] or 1)<9 else 1; kd=KL.get(t,'lamp')
    if kd=='lamp' and d>16: kd='lamp2'                    # posts inside parks and squares are the low kind
    put(kd,k[0],k[1],an,n,r=1.0)
# trees: municipal survey with species, then every other crown seen in the 2024 canopy map
SP=(('וושינגט',5),('תמר',4),('קוקוס',4),('דקל',5),('ציי',6),('ברוש',9),('אראוקר',9),('אורן',3),('קוזהר',3),('אשל',3),('סיסם',1),('מכנף',2),('סיגל',10),('צאלון',10),('אלביצ',10),('לגרס',10),('לגוס',10),('בוהני',10),('פלתפ',2),('פאלת',2),('אלמוג',10),('פיקוס',0),('ברכי',11),('מייש',1),('זית',6),('הדר',6),('פלומר',6),('רימון',6),('הרדוף',8),('תות',11),('מגנול',11),('דולב',11))
def species(n):
    for k,v in SP:
        if n and k in n: return v
    return rnd.choice([1,11,11,0])
R0C={0:5.2,1:4.6,2:5.4,3:3.4,4:3.2,5:1.7,6:2.4,7:1.0,8:1.2,9:1.3,10:4.2,11:3.6}      # crown radius in metres at scale 1
CAN=[(a['g'],a['g'].area) for a in gis.layer(574) if a['g'].intersects(PB.buffer(60)) and a['g'].area>7]; CT=STRtree([g for g,_ in CAN]); taken=collections.defaultdict(list); nreal=ncan=0
for a in gis.layer(628):
    g=a['g']
    if not PB.buffer(50).contains(g): continue
    k=kerb_out(g.x,g.y,.7)
    if not k or not okp(*k,m=.35): continue
    sp=species(a['tree_name']); q=CT.query(g,predicate='intersects'); rr=None
    if len(q):
        j=int(q[0]); taken[j].append(k); A_=CAN[j][1]; rr=math.sqrt(A_/math.pi) if A_<170 else None
    sc=rr/R0C[sp] if rr else rnd.uniform(.8,1.12)
    if put('tree',k[0],k[1],sp,round(min(1.45,max(.5,sc)),2),r=2.0): nreal+=1
PK=G['park']; prepare(PK); BL_=G['BLV']; prepare(BL_)
def guess(x,y,A_):
    P_=Point(x,y)
    if BL_.contains(P_): return rnd.choices([0,1,11,10],[.62,.22,.1,.06])[0]
    if PK.contains(P_): return rnd.choices([0,1,2,3,4,6,10,11,9],[.24,.12,.13,.13,.06,.08,.08,.12,.04])[0] if A_>18 else rnd.choice([6,8,5,9])
    if to_road(x,y)[1]<11: return rnd.choices([0,1,2,10,11,6],[.30,.2,.13,.15,.18,.04])[0] if A_>18 else rnd.choice([6,11,10])
    return rnd.choices([0,1,2,3,4,5,6,11,9,10],[.14,.08,.08,.08,.05,.07,.26,.14,.04,.06])[0] if A_>14 else rnd.choice([6,6,8,7])
for j,(g,A_) in enumerate(CAN):
    if A_<95:
        if taken[j]: continue
        c=g.centroid if g.contains(g.centroid) else g.representative_point(); cand=[(c.x,c.y,math.sqrt(A_/math.pi))]
    else:
        q=g.buffer(-1.7); q=q if not q.is_empty else g; x0,y0,x1,y1=q.bounds; prepare(q); st_=7.4 if A_<900 else 7.9; cand=[]; oy=y0+1
        row=0
        while oy<y1+1:
            ox=x0+(st_/2 if row%2 else 0)
            while ox<x1+1:
                xx,yy=ox+rnd.uniform(-1.5,1.5),oy+rnd.uniform(-1.5,1.5)
                if q.contains(Point(xx,yy)): cand.append((xx,yy,rnd.uniform(3.4,5.2)))
                ox+=st_
            oy+=st_*.87; row+=1
        if not cand: c=g.representative_point(); cand=[(c.x,c.y,min(5,math.sqrt(A_/math.pi)))]
    for x,y,r_ in cand:
        k=kerb_out(x,y,.8)
        if not k or not okp(*k,m=.45) or near_door(*k,2.6) or near_xw(*k,.4): continue
        sp=guess(k[0],k[1],A_)
        if put('tree',k[0],k[1],sp,round(min(1.4,max(.45,r_/R0C[sp])),2),r=min(4.6,max(1.6,r_*.95))): ncan+=1
print('trees: surveyed',nreal,'from the canopy map',ncan,round(time.time()-tm,1),'s')
# the rest of the municipal street furniture
def lay(i,kind,r=1.,f=None,m=.6,wall=False):
    n=0
    for a in gis.layer(i):
        g=a['g']
        if not PB.contains(g) or f and not f(a): continue
        k=kerb_out(g.x,g.y,m)
        if not k: continue
        if wall or not okp(*k,m=.3):                       # recorded inside the house: put it against the front
            j,d=BLT.query_nearest(Point(k),return_distance=True); e=BLP[int(j[0])].exterior; q=e.interpolate(e.project(Point(k))); q1=e.interpolate((e.project(Point(k))+.3)%e.length); an=math.atan2(q1.y-q.y,q1.x-q.x)-math.pi/2
            if not BLP[int(j[0])].exterior.is_ccw: an+=math.pi
            k=(q.x+math.cos(an)*.5,q.y+math.sin(an)*.5)
            if roadp.contains(Point(k)) or near_door(*k,1.5): continue
        else: an=to_road(*k)[0]
        n+=put(kind,k[0],k[1],an,1,r=r)
    return n
got=dict(hydrant=lay(673,'hydrant',.8,lambda a:'תחתי' not in (a['t_sug'] or '')),glass=lay(787,'recycling',1.6,lambda a:'קרטון' not in (a['t_sug'] or '')),carton=lay(787,'cage',1.8,lambda a:'קרטון' in (a['t_sug'] or '')),dock=lay(835,'bikeshare',5,m=1.2),moto=lay(951,'motopark',3,m=1.3),board=lay(841,'board',1.4),atm=lay(690,'atm',1,wall=True),wc=lay(662,'wc',3,m=2),shelter=lay(592,'shelter',4,lambda a:(a['t_sug'] or '').startswith('מקלט ציבורי'),m=2.4),sculpt=lay(606,'artwork',2,lambda a:Point(-614,-34).distance(a['g'])>60,m=1.5),gym=lay(834,'gym',5,m=2),play=lay(696,'playground',5,m=2)); print('municipal furniture',got)
for r in I:
    g=r['g']; c=r['class']
    if g.geom_type!='Point' or not PB.contains(g): continue
    if c in('bench','waste_basket','bicycle_parking','drinking_water','bollard','vending_machine'):
        if blds.contains(g) or roadp.contains(g): continue
        put({'waste_basket':'bin','bicycle_parking':'bikerack','drinking_water':'fountain','vending_machine':'vending'}.get(c,c),g.x,g.y,to_road(g.x,g.y)[0],1,r=1.1)
SW=unary_union(polys(S['sidewalk'])+polys(S['plaza'])+polys(S['boulevard'])).buffer(0); prepare(SW); med=unary_union(polys(S['median'])); prepare(med); BLV=G['BLV']
def kerb_iter(step,off,ring_min=20):
    for c,_ in A['curbs']:
        ls=LineString(c)
        if ls.length<ring_min: continue
        s=step*rnd.random()
        while s<ls.length:
            p=ls.interpolate(s); q=ls.interpolate(min(ls.length,s+.4)); q0=ls.interpolate(max(0,s-.4)); th=math.atan2(q.y-q0.y,q.x-q0.x)
            for sg in(1,-1):
                x,y=p.x-math.sin(th)*off*sg,p.y+math.cos(th)*off*sg
                if SW.contains(Point(x,y)): yield x,y,th+(math.pi/2 if sg<0 else -math.pi/2),s; break      # angle points to the road
            s+=step*(.85+.3*rnd.random())
for x,y,a,s in kerb_iter(34,1.3):
    P_=Point(x,y)
    if PB.contains(P_) and okp(x,y,1.1) and not near_xw(x,y,1) and not near_door(x,y): put(rnd.choices(['bin','cabinet','bench','sign','cage','planter','news','escooters','moto','ebike','greenbin','cooler'],[.16,.10,.11,.12,.05,.10,.04,.13,.10,.06,.09,.02])[0],x,y,a,1,r=1.5)
# corner bollards
for c in XW:
    for sg in(1,-1):
        for t in(-1.9,1.9):
            v=(c['w']/2+.55)*sg; x=c['x']+math.cos(c['th'])*t*1.15-math.sin(c['th'])*v; y=c['y']+math.sin(c['th'])*t*1.15+math.cos(c['th'])*v
            if SW.contains(Point(x,y)): put('bollard',x,y,0,1,r=.7)
# boulevards: benches and low lamps along the inner edge
for p in polys(BLV,120):
    for q in polys(p.buffer(-4.2),10):
        ring=q.exterior; s=5
        while s<ring.length:
            pt=ring.interpolate(s); q1=ring.interpolate(min(ring.length,s+.3)); th=math.atan2(q1.y-pt.y,q1.x-pt.x)
            if okp(pt.x,pt.y,.8) and not near_xw(pt.x,pt.y,1): put('bench',pt.x,pt.y,th+math.pi/2,1,r=1.8)
            s+=15+rnd.random()*11
def scatter(poly,dens,kinds,wts,smin,smax,r,cap=400,margin=1.2):
    for p in polys(poly,8):
        q=p.buffer(-margin)
        if q.is_empty: continue
        x0,y0,x1,y1=q.bounds; prepare(q); n=min(cap,int(q.area*dens+rnd.random()))
        for _ in range(n*2):
            if n<=0: break
            x,y=rnd.uniform(x0,x1),rnd.uniform(y0,y1)
            if q.contains(Point(x,y)) and okp(x,y,.3) and put('tree',x,y,rnd.choices(kinds,wts)[0],round(rnd.uniform(smin,smax),2),r=r): n-=1
scatter(med.intersection(PB),1/16.,[7,8],[.6,.4],.6,1.1,1.5,cap=40,margin=.7)
scatter(unary_union([g for g in polys(S['yard_green']) if g.intersects(PB)]).difference(G['mil']),1/70.,[7,8,6],[.55,.3,.15],.6,1.1,1.7,cap=9,margin=.9)
scatter(unary_union([g for g in polys(S['grass']) if g.intersects(PB)]),1/160.,[7,8],[.6,.4],.7,1.2,1.8,cap=40,margin=.9)
print({k:len(v) for k,v in props.items()},collections.Counter(int(t[2]) for t in props['tree']).most_common(),round(time.time()-t0,1),'s')
# ------------------------------------------------------------------ parking
park=[]; ptr=[]
xn=STRtree([Point(n[0],n[1]) for n in A['NX']]); bsp=[Point(p[0],p[1]) for p in props['busstop']]; bst=STRtree(bsp) if bsp else None; deg=collections.Counter(n for l in A['links'] for n in(l['a'],l['b'])); REG=G['trace']['REG']
for r in surf:
    if r['k'] not in('residential','tertiary','unclassified','living_street') or r['constr']: continue
    g=r['g'].intersection(PB).difference(REG); 
    for ls in lines(g):
        tot=r['wl']+r['wr']; free_=tot-r['lanes']*(3.0 if r['k']!='tertiary' else 3.1)
        for side in(1,-1):
            if free_<(2.0 if side==1 else 4.0): continue
            s=9.; hw=(r['wr'] if side==1 else r['wl'])-1.08
            while s<ls.length-9:
                p=ls.interpolate(s); q=ls.interpolate(min(ls.length,s+1)); q0=ls.interpolate(max(0,s-1)); th=math.atan2(q.y-q0.y,q.x-q0.x); x,y=p.x+math.sin(th)*hw*side,p.y-math.cos(th)*hw*side; P_=Point(x,y)
                ok=roadp.contains(P_.buffer(.7)) and not near_xw(x,y,5.5) and not bad.contains(P_) and all(A['NX'][j][0:2]==[p.x,p.y] or P_.distance(Point(A['NX'][j][0],A['NX'][j][1]))>10.5 or deg[j]<3 for j in xn.query(P_.buffer(11)))
                if ok and bst is not None and len(bst.query(P_.buffer(13))): ok=False
                if ok: park.append((x,y,th if (r['fw'] and not r['bw']) or side==1 else th+math.pi,1 if rnd.random()<.72 else 0))
                s+=5.7
for o in G['trace']['bay']:                               # traced bays: cars stand along the long side
    if o['k'] not in('parking','loading','taxi'): continue
    mr=list(o['g'].minimum_rotated_rectangle.exterior.coords); a,b_,c_=mr[0],mr[1],mr[2]; l1,l2=math.dist(a,b_),math.dist(b_,c_); (u,L1,L2)=((b_[0]-a[0])/l1,(b_[1]-a[1])/l1),l1,l2
    if l2>l1: u,L1,L2=((c_[0]-b_[0])/l2,(c_[1]-b_[1])/l2),l2,l1
    m=o['g'].centroid; th=math.atan2(u[1],u[0]); j=RT.query_nearest(m)[0]; g=surf[int(j)]['g']; q=g.project(m); e=g.interpolate(min(g.length,q+1)); e0=g.interpolate(max(0,q-1)); h=math.atan2(e.y-e0.y,e.x-e0.x)
    if L2<3.6:
        if math.cos(th-h)<0: th+=math.pi
        n=int(L1/5.8)
        for i in range(n): t=(i-(n-1)/2)*L1/max(n,1); park.append((m.x+u[0]*t,m.y+u[1]*t,th,1 if rnd.random()<.8 else 0))
    else:
        n=int(L1/2.6); th+=math.pi/2
        for i in range(n): t=(i-(n-1)/2)*L1/max(n,1); park.append((m.x+u[0]*t,m.y+u[1]*t,th,1 if rnd.random()<.8 else 0))
nst=len(park)
for p in polys(unary_union([g for g in polys(S['yard_asphalt']) if g.intersects(PB)]),70):   # car parks and paved yards
    q=p.buffer(-.4)
    if q.is_empty: continue
    mr=list(p.minimum_rotated_rectangle.exterior.coords); a,b_,c_=mr[0],mr[1],mr[2]; l1,l2=math.dist(a,b_),math.dist(b_,c_); u=((b_[0]-a[0])/l1,(b_[1]-a[1])/l1) if l1>l2 else ((c_[0]-b_[0])/l2,(c_[1]-b_[1])/l2); w=(-u[1],u[0]); m=p.centroid; L1,L2=max(l1,l2),min(l1,l2); prepare(q); th=math.atan2(w[1],w[0]); pitch=11.4 if L2>15 else 8.; rows=max(1,int(L2/pitch))
    for r_ in range(rows):
        for sd in((1,-1) if L2>13 else (1,)):
            for i in range(int(L1/2.7)):
                t=(i+.5)*2.7-L1/2; v=(r_-(rows-1)/2)*pitch+sd*(2.7 if L2>13 else 0); x,y=m.x+u[0]*t+w[0]*v,m.y+u[1]*t+w[1]*v
                if not PB.contains(Point(x,y)) or not q.contains(box(-1,-2.2,1,2.2) if False else Polygon([(x+w[0]*2.3*k1+u[0]*1.0*k2,y+w[1]*2.3*k1+u[1]*1.0*k2) for k1,k2 in((1,1),(1,-1),(-1,-1),(-1,1))])) or not free(x,y,1.7): continue
                if rnd.random()<.74: park.append((x,y,th if rnd.random()<.5 else th+math.pi,2 if rnd.random()<.72 else 0))
print('street slots',nst,'yard slots',len(park)-nst,'filled',sum(p[3]>0 for p in park))
print('parking slots',len(park),round(time.time()-t0,1),'s')
# ------------------------------------------------------------------ pedestrian loops
loops=[]
for c,_ in A['curbs']:
    ls=LineString(c)
    if ls.length<24: continue
    for sg in(1,-1):
        o=ls.offset_curve(1.9*sg)
        for q in lines(o):
            if q.length<18: continue
            m=[q.interpolate(f,normalized=True) for f in(.2,.4,.6,.8)]
            if sum(SW.contains(k) for k in m)>=2: loops.append(q)
pn=[];pe=[]; ptn=[]
for q in loops:
    if not q.intersects(PB): continue
    n=max(2,int(q.length/7)); prev=None; first=None; closed=q.distance(Point(q.coords[0]))<.1 and Point(q.coords[0]).distance(Point(q.coords[-1]))<2.5
    for i in range(n+(0 if closed else 1)):
        p=q.interpolate(q.length*i/n)
        ok=PB.contains(p) and not blds.contains(p) and not roadp.contains(p) and not (T.contains(p) and not decks.contains(p)) and not Ucut.contains(p)
        if not ok: prev=None; continue
        pn.append((p.x,p.y)); j=len(pn)-1
        if first is None and i==0: first=j
        if prev is not None: pe.append((prev,j,0,-1))
        prev=j
    if closed and first is not None and prev is not None and prev!=first: pe.append((prev,first,0,-1))
pt=STRtree([Point(p) for p in pn]); nxw=0; sigj=[(i,n) for i,n in enumerate(A['NX']) if n[3]>=0]; st_=STRtree([Point(n[0],n[1]) for _,n in sigj])
for ci,c in enumerate(XW):
    e=[]
    for sg in(1,-1):
        v=(c['w']/2+1.7)*sg; P_=Point(c['x']-math.sin(c['th'])*v,c['y']+math.cos(c['th'])*v); k=sorted((Point(pn[j]).distance(P_),int(j)) for j in pt.query(P_.buffer(7.5)))
        e.append(k[0][1] if k else None)
    if None in e or e[0]==e[1]: continue
    j=st_.query(Point(c['x'],c['y']).buffer(26)); sc=-1
    if len(j): sc=sigj[min(j,key=lambda j:math.dist((c['x'],c['y']),sigj[j][1][:2]))][1][3]
    # phase: pedestrians cross while the road they cross is red
    ph=0
    if sc>=0:
        best=None
        for l in A['links']:
            if l['sig']==sc:
                d=abs((l['h']-math.degrees(c['th'])+90)%180-90)
                if best is None or d<best[0]: best=(d,l.get('ph',0))
        ph=best[1] if best else 0
    pe.append((e[0],e[1],1+ph,sc)); nxw+=1
print('ped nodes',len(pn),'edges',len(pe),'crossings',nxw)
# ------------------------------------------------------------------ corrections, after everything random (see fixes.py)
import fixes, landcut, keep
doors,props,park=keep.take(G,B,doors,dict(props),park); doors=fixes.apply(B,doors); solid=STRtree([b['p'] for b in B])
for b in B:
    if b.get('cut'): b['e']=[edge_info(b,*r[i],*r[(i+1)%len(r)]) if k==0 and b['inplay'] else 0 for k,r in enumerate(b['rings']) for i in range(len(r))]
LC=landcut.cuts(); LCb=LC.buffer(.35); prepare(LCb); nc=collections.Counter()
for k in list(props): q=[t for t in props[k] if not LCb.contains(Point(t[0],t[1]))]; nc[k]=len(props[k])-len(q); props[k]=q
park=[p for p in park if not LCb.contains(Point(p[0],p[1]))]
if any(LCb.contains(Point(p)) for p in pn):
    ix={}; q=[]
    for i,p in enumerate(pn):
        if not LCb.contains(Point(p)): ix[i]=len(q); q.append(p)
    nc['walk']=len(pn)-len(q); pn=q; pe=[(ix[a],ix[b],t,s_) for a,b,t,s_ in pe if a in ix and b in ix and not LineString([pn[ix[a]],pn[ix[b]]]).intersects(LC)]
print('taken out of the landmark holes',{k:v for k,v in nc.items() if v})
pickle.dump(dict(B=B,doors=doors,props=dict(props),park=park,pn=pn,pe=pe,KINDS=KINDS,STY=STY),open(W+'city_b.pkl','wb'))
