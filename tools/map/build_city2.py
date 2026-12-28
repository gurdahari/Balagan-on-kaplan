"""Step 4: buildings, shops, props, pedestrian paths, parking, ambient light map -> game/assets/city/"""
import sys, os, pickle, math, random, collections, json, re, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..'))
from geo import *
from pack import write_pack
import shapely
from shapely.geometry import *
from shapely.ops import unary_union, substring, polylabel
from shapely import STRtree, prepare
from PIL import Image, ImageDraw
W='/tmp/claude-0/s/565722510795/scratchpad/work/'; OUT=os.path.join(HERE,'../../game/assets/city/'); os.makedirs(OUT,exist_ok=True)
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
LM={ # name fragment -> (id,height,floors,style)
 'מגדל הספירלה':('spiral',350,91,'glass_blue'),'עזריאלי עגול':('az_round',187,49,'grid'),'עזריאלי משולש':('az_tri',169,46,'grid'),'עזריאלי מרובע':('az_square',154,42,'grid'),
 'עזריאלי שרונה':('az_sarona',238,61,'glass_blue'),'מגדל מרגנית':('marganit',138,22,'concrete'),'מגדל המטכ"ל':('tower_k1',107,18,'office'),'מגדל היובל':('tower_k2',158,42,'glass_grey'),
 'תיאטרון הבימה':('habima',26,3,'public'),'היכל התרבות':('heichal',25,3,'public'),'ביתן הלנה':('helena',11,2,'public')}
STY=['bauhaus','block','modern','office','glass_blue','glass_grey','glass_dark','fins','resi','grid','stone','public','shed','concrete','bronze']; SI={s:i for i,s in enumerate(STY)}
fl=[(p,r) for p,r in G['buildings'] if (r.get('num_floors') or r.get('height'))]; ft=STRtree([p.centroid for p,_ in fl]); ff=[r.get('num_floors') or max(1,(r['height']-1)/3.5) for _,r in fl]
sarona=box(-20,-160,330,52)
B=[]; seen=set()
cand=sorted(G['buildings'],key=lambda t:-t[0].area); ctree=STRtree([p for p,_ in cand])
for idx,(p,r) in enumerate(cand):
    if p.is_empty or p.area<6: continue
    n=name(r) or ''; c=p.centroid; key=(round(c.x),round(c.y),round(p.area))
    if key in seen: continue
    seen.add(key); lm=None
    for k,v in LM.items():
        if k in n: lm=v
    f=r.get('num_floors'); h=r.get('height'); inplay=PB.contains(c); cls=r.get('class') or ''; sub=r.get('subtype') or ''
    known=bool(f or h)
    if not f:
        if h: f=max(1,round((h-1)/3.4))
        else:
            j=ft.query(c.buffer(130)); v=sorted((fl[k][0].centroid.distance(c),ff[k]) for k in j)[:7]; v=[x for _,x in v if x<11]
            m=sorted(v)[len(v)//2] if v else (4 if c.x<150 else 5)
            f=max(1,round(m+rnd.choice([-1,0,0,0,0,1])))
            if p.area<45: f=1
            elif p.area<110: f=min(f,2)
            if cls in('roof','parking') : f=1
    if sarona.contains(c) and p.area<700 and not lm and f<6: f=min(f,2) if known else rnd.choice([1,2,2])
    st=None
    if lm: h,f,st=lm[1],lm[2],lm[3]
    elif sarona.contains(c) and p.area<900 and f<=3: st='stone'
    elif p.area<45: st='shed'
    elif f>=22: st=rnd.choice(['resi','glass_blue','glass_grey','fins','grid','resi']) if sub!='commercial' else rnd.choice(['glass_blue','glass_dark','fins','glass_grey'])
    elif f>=11: st=rnd.choice(['resi','office','glass_grey','bronze','modern']) if sub!='commercial' else rnd.choice(['office','glass_dark','bronze','glass_grey'])
    elif sub in('civic','entertainment','religious') or cls in('theatre','museum'): st='public'
    elif sub in('education','medical') or cls in('school','kindergarten','hospital'): st='concrete'
    elif sub in('industrial',) or cls in('warehouse','industrial'): st='shed' if f<2 else 'block'
    elif sub=='commercial' or cls in('office','commercial','retail'): st=rnd.choice(['office','office','modern','bronze','glass_grey'])
    elif c.x<-380: st=rnd.choices(['bauhaus','block','modern'],[.62,.24,.14])[0]
    elif c.x<520: st=rnd.choices(['bauhaus','block','modern','office'],[.28,.44,.18,.10])[0]
    else: st=rnd.choices(['block','office','modern','shed'],[.45,.28,.17,.10])[0]
    if not h: h=f*3.2+(.7 if f<8 else 1.2)+(.7 if f>1 else 0)
    B.append(dict(p=p,h=float(h),f=int(f),st=st,lm=lm[0] if lm else None,n=n,inplay=inplay,mh=float(r.get('min_height') or 0),roof=1 if (st=='stone' or r.get('roof_material')=='roof_tiles') and p.area<900 else 0,parts=bool(r.get('has_parts')),cls=cls,sub=sub))
# buildings that lie on top of others (towers on podiums): keep both, podium keeps its own low height
bt=STRtree([b['p'] for b in B])
for i,b in enumerate(B):
    b['on']=0
    for j in bt.query(b['p'].representative_point()):
        o=B[j]
        if j!=i and o['p'].area>b['p'].area*1.25 and o['p'].contains(b['p'].representative_point()):
            b['on']=max(b['on'],1); b['host']=j
print('buildings',len(B),'on podium',sum(b['on'] for b in B),collections.Counter(b['st'] for b in B).most_common())
pod=max((b for b in B if b['p'].contains(Point(540,200)) and not b['lm']),key=lambda b:b['p'].area); pod['lm']='az_podium'; pod['h']=17.5; pod['f']=4; pod['st']='grid'; print('podium',round(pod['p'].area))
# ------------------------------------------------------------------ street edges
walk=unary_union([S['sidewalk'],S['plaza'],S['boulevard'],S['path'],S['cycle']]).buffer(0); prepare(walk); roadp=S['road']; prepare(roadp)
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
    if q.intersects(walk) or q.intersects(roadp):
        for j in solid.query(q):
            if B[j] is not b and not B[j]['on'] and B[j]['p'].intersects(q): 
                d=B[j]['p'].distance(Point(mx,my)); w=walk.distance(Point(mx,my))
                if d<w: return 0
        d=walk.distance(Point(mx+nx*.3,my+ny*.3)); return 2 if d<5.5 else 3   # 2 on the street line, 3 set back
    return 0
places=[(r['g'],r.get('basic_category')) for r in PL if r.get('basic_category')]; ptree=STRtree([g for g,_ in places])
RETAIL={'restaurant':'rest','casual_eatery':'rest','fast_food_restaurant':'falafel','coffee_shop':'cafe','cafe':'cafe','bar':'bar','dance_club':'bar','fashion_and_apparel_store':'clothes','shopping':'clothes','food_and_beverage_store':'market','electronics_store':'electro','pharmacy_and_drug_store':'pharm','personal_or_beauty_service':'barber','flowers_and_gifts_store':'flowers','art_gallery':'gallery','bank_or_credit_union':'bank','gym':'gym','fitness_studio':'gym','books_music_and_video_store':'books','hardware_home_and_garden_store':'home','sporting_goods_store':'sport','second_hand_store':'clothes','smoothie_juice_bar':'juice','real_estate_service':'office','animal_and_pet_store':'pets','arts_crafts_and_hobby_store':'home','toys_and_games_store':'home','specialty_store':'market'}
KINDS=['rest','falafel','cafe','bar','clothes','market','electro','pharm','barber','flowers','gallery','bank','gym','books','home','sport','juice','office','pets']; KI={k:i for i,k in enumerate(KINDS)}
nedge=0
for b in B:
    p=shapely.geometry.polygon.orient(b['p'].simplify(.12),1.0)
    if p.geom_type!='Polygon' or p.is_empty: p=shapely.geometry.polygon.orient(b['p'],1.0)
    b['rings']=[list(p.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in p.interiors if Polygon(h).area>4]; b['q']=p; b['e']=[]
    near=[places[j][1] for j in ptree.query(p.buffer(6)) if places[j][0].distance(p)<6]; b['retail']=[RETAIL[k] for k in near if k in RETAIL]
    for k,ring in enumerate(b['rings']):
        for i in range(len(ring)):
            a,c=ring[i],ring[(i+1)%len(ring)]; b['e'].append(edge_info(b,*a,*c) if (k==0 and b['inplay']) else 0); nedge+=1
    # shops: enough retail POIs, or on a main street
    st2=[i for i,e in enumerate(b['e'][:len(b['rings'][0])]) if e in(2,)]
    b['shops']=0
    if st2 and b['inplay'] and b['st'] not in('stone','shed','public') and b['f']>1:
        i=max(st2,key=lambda i:math.dist(b['rings'][0][i],b['rings'][0][(i+1)%len(b['rings'][0])])); a,c=b['rings'][0][i],b['rings'][0][(i+1)%len(b['rings'][0])]; m=Point((a[0]+c[0])/2,(a[1]+c[1])/2)
        kk=[surf[j]['k'] for j in RT.query(m.buffer(24)) if surf[j]['g'].distance(m)<24]
        main=any(k in MAIN for k in kk); b['shops']=1 if (len(b['retail'])>=2 or (main and rnd.random()<.8) or (b['retail'] and rnd.random()<.7)) else 0
print('edges',nedge,'street',sum(e==2 for b in B for e in b['e']),'shops',sum(b['shops'] for b in B))
# ------------------------------------------------------------------ enterable rooms
KIRYA=G['mil'] if G['mil'] is not None else Polygon(); doors=[]; used=[]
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
for r in I:
    g=r['g']; c=r['class']
    if g.geom_type!='Point' or not PB.contains(g): continue
    if c=='bus_stop': 
        # face the nearest road
        k=[(surf[j]['g'].distance(g),surf[j]) for j in RT.query(g.buffer(25))]
        if not k: continue
        d,q=min(k,key=lambda t:t[0]); s=q['g'].project(g); o=q['g'].interpolate(s); a=math.atan2(o.y-g.y,o.x-g.x); hw=(q['wl']+q['wr'])/2
        e=q['g'].interpolate(min(q['g'].length,s+1)); f_=q['g'].interpolate(max(0,s-1)); th=math.atan2(e.y-f_.y,e.x-f_.x); side=1 if math.cos(th)*(g.y-o.y)-math.sin(th)*(g.x-o.x)>0 else -1
        w=(q['wl'] if side>0 else q['wr'])+2.6; x,y=o.x-math.sin(th)*side*w,o.y+math.cos(th)*side*w
        if not blds.contains(Point(x,y)) and not bad.contains(Point(x,y)): put('busstop',x,y,math.atan2(o.y-y,o.x-x),1,r=4)
    elif c in('bench','waste_basket','bicycle_parking','bicycle_rental','drinking_water','recycling','fire_hydrant','bollard','vending_machine','atm','motorcycle_parking','artwork'):
        if blds.contains(g) or roadp.contains(g): continue
        if c=='artwork' and g.distance(Point(-614,-34))<60: continue
        put({'waste_basket':'bin','bicycle_parking':'bikerack','bicycle_rental':'bikeshare','drinking_water':'fountain','fire_hydrant':'hydrant','vending_machine':'vending','motorcycle_parking':'motopark'}.get(c,c),g.x,g.y,rnd.random()*6.28,1,r=1.2)
# along kerbs: trees, lamps, bins, bollards, poles, cabinets
SW=unary_union([S['sidewalk'],S['plaza'],S['boulevard']]).buffer(0); prepare(SW); med=S['median']; prepare(med); BLV=S['boulevard']; 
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
def roadclass(x,y):
    k=[(surf[j]['g'].distance(Point(x,y))-(surf[j]['wl']+surf[j]['wr'])/2,surf[j]) for j in RT.query(Point(x,y).buffer(20))]
    return min(k,key=lambda t:t[0])[1]['k'] if k else 'none'
n=0
for x,y,a,s in kerb_iter(29,.7):
    if PB.contains(Point(x,y)) and not near_xw(x,y,1) and not near_door(x,y) and not bad.contains(Point(x,y)):
        k=roadclass(x,y); put('lamp' if k in MAIN else 'lamp2',x,y,a,1,r=5 if k in MAIN else 13)
for x,y,a,s in kerb_iter(9.5,.95):
    P_=Point(x,y)
    if not PB.buffer(20).contains(P_) or near_xw(x,y,2.4) or near_door(x,y,3.4) or bad.contains(P_) or decks.contains(P_): continue
    d=blds.distance(P_)
    if d<1.6: continue
    k=roadclass(x,y); z=rnd.random(); kind=0
    if k in MAIN: kind=rnd.choices([0,1,4,2,6],[.42,.16,.2,.1,.12])[0]
    else: kind=rnd.choices([0,1,6,2,4,9],[.46,.2,.16,.06,.06,.06])[0]
    if z<.72: put('tree',x,y,kind,.62+.5*rnd.random()*(min(d,6)/6) if d<4 else .8+.45*rnd.random(),r=4.6)
for x,y,a,s in kerb_iter(46,1.3):
    if PB.contains(Point(x,y)) and not near_xw(x,y,1) and not near_door(x,y): put(rnd.choices(['bin','cabinet','bench','sign','recycling','planter','news','escooters','moto'],[.2,.12,.12,.12,.06,.12,.06,.1,.1])[0],x,y,a,1,r=1.5)
# corner bollards
for c in XW:
    for sg in(1,-1):
        for t in(-1.9,1.9):
            v=(c['w']/2+.55)*sg; x=c['x']+math.cos(c['th'])*t*1.15-math.sin(c['th'])*v; y=c['y']+math.sin(c['th'])*t*1.15+math.cos(c['th'])*v
            if SW.contains(Point(x,y)): put('bollard',x,y,0,1,r=.7)
# boulevards: double rows of trees, benches, kiosks
for p in polys(BLV,120):
    inn=p.buffer(-2.6)
    for q in polys(inn,10):
        ring=q.exterior; s=0
        while s<ring.length:
            pt=ring.interpolate(s)
            if not near_xw(pt.x,pt.y,1.5): put('tree',pt.x,pt.y,rnd.choices([0,1],[.7,.3])[0],.95+.35*rnd.random(),r=5.5)
            s+=8.2+rnd.random()*1.6
    for q in polys(p.buffer(-4.2),10):
        ring=q.exterior; s=5
        while s<ring.length:
            pt=ring.interpolate(s); q1=ring.interpolate(min(ring.length,s+.3)); th=math.atan2(q1.y-pt.y,q1.x-pt.x); put('bench' if rnd.random()<.75 else 'lamp2',pt.x,pt.y,th+math.pi/2,1,r=1.8); s+=13+rnd.random()*9
# parks / grass / medians
gp=G['park']
def scatter(poly,dens,kinds,wts,smin,smax,r,cap=400,margin=1.2):
    for p in polys(poly,14):
        q=p.buffer(-margin)
        if q.is_empty: continue
        x0,y0,x1,y1=q.bounds; prepare(q); n=min(cap,int(q.area*dens+rnd.random()))
        for _ in range(n*2):
            if n<=0: break
            x,y=rnd.uniform(x0,x1),rnd.uniform(y0,y1)
            if q.contains(Point(x,y)) and put('tree',x,y,rnd.choices(kinds,wts)[0],rnd.uniform(smin,smax),r=r): n-=1
scatter(S['grass'].intersection(PB.buffer(60)),1/95.,[0,1,2,3,4,5,6,9],[.24,.14,.18,.08,.08,.08,.12,.08],.8,1.35,4.4)
for p in polys(med.intersection(PB),6):
    q=p.buffer(-.7)
    for c in polys(q,2):
        x0,y0,x1,y1=c.minimum_rotated_rectangle.bounds; mr=list(c.minimum_rotated_rectangle.exterior.coords); a,b_,c_=mr[0],mr[1],mr[2]; l1,l2=math.dist(a,b_),math.dist(b_,c_)
        u=((b_[0]-a[0])/l1,(b_[1]-a[1])/l1) if l1>l2 else ((c_[0]-b_[0])/l2,(c_[1]-b_[1])/l2); m=c.centroid; n=int(max(l1,l2)/9)+1
        for i in range(-n,n+1):
            x,y=m.x+u[0]*i*9,m.y+u[1]*i*9; near=c.exterior if not c.contains(Point(x,y)) else None
            if c.contains(Point(x,y)) and not near_xw(x,y,3) and not bad.contains(Point(x,y)): put('tree',x,y,rnd.choice([4,4,5,1]),.9+.3*rnd.random(),r=6)
    scatter(p,1/14.,[7,8,7,9],[.6,.15,.15,.1],.7,1.2,2.0,cap=60,margin=.7)
# yards: small trees and shrubs between the houses (very Tel Aviv)
scatter(S['yard'].intersection(box(PLAY[0],PLAY[1],560,PLAY[3])).difference(KIRYA.buffer(1)),1/170.,[0,6,2,3,7,8,4,9],[.2,.2,.07,.07,.2,.12,.07,.07],.55,1.0,3.6,cap=30,margin=1.5)
for l in L:
    g=l['g']
    if l['class']=='tree' and PB.contains(g): put('tree',g.x,g.y,rnd.choice([0,2,5]),1.1,r=3)
print({k:len(v) for k,v in props.items()},collections.Counter(int(t[2]) for t in props['tree']).most_common())
# ------------------------------------------------------------------ parking
park=[]; ptr=[]
xn=STRtree([Point(n[0],n[1]) for n in A['NX']]); bsp=[Point(p[0],p[1]) for p in props['busstop']]; bst=STRtree(bsp) if bsp else None
for r in surf:
    if r['k'] not in('residential','tertiary','unclassified','living_street') or r['constr']: continue
    g=r['g'].intersection(PB); 
    for ls in lines(g):
        tot=r['wl']+r['wr']; free_=tot-r['lanes']*(3.0 if r['k']!='tertiary' else 3.1)
        for side in(1,-1):
            if free_<(2.0 if side==1 else 4.0): continue
            s=9.; hw=(r['wr'] if side==1 else r['wl'])-1.08
            while s<ls.length-9:
                p=ls.interpolate(s); q=ls.interpolate(min(ls.length,s+1)); q0=ls.interpolate(max(0,s-1)); th=math.atan2(q.y-q0.y,q.x-q0.x); x,y=p.x+math.sin(th)*hw*side,p.y-math.cos(th)*hw*side; P_=Point(x,y)
                ok=roadp.contains(P_.buffer(.7)) and not near_xw(x,y,5.5) and not bad.contains(P_) and all(A['NX'][j][0:2]==[p.x,p.y] or P_.distance(Point(A['NX'][j][0],A['NX'][j][1]))>10.5 or sum(1 for l in A['links'] if l['a']==j or l['b']==j)<3 for j in xn.query(P_.buffer(11)))
                if ok and bst is not None and len(bst.query(P_.buffer(13))): ok=False
                if ok: park.append((x,y,th if (r['fw'] and not r['bw']) or side==1 else th+math.pi,1 if rnd.random()<.72 else 0))
                s+=5.7
print('parking slots',len(park),'filled',sum(p[3] for p in park))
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
pickle.dump(dict(B=B,doors=doors,props=dict(props),park=park,pn=pn,pe=pe,KINDS=KINDS,STY=STY),open(W+'city_b.pkl','wb'))
