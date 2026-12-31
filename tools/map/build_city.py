"""Step 3: everything the game loads -> game/assets/city/city.pack.json, ao.png, map.webp
three.js space: X = east, Z = -north, Y = up. Heights here are relative to the terrain (terrain.py); everything is cut along the 32 m terrain
triangles, so the game only has to add T(x,y) to each point."""
import sys, os, pickle, math, random, collections, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from geo import *
import gis, terrain, landcut, streets, lanes, region
from pack import write_pack
import shapely, mapbox_earcut as earcut
from shapely.geometry import *
from shapely.ops import unary_union, substring
from shapely import STRtree
G=pickle.load(open(W+'ground.pkl','rb')); surf,paths,ramps,hw,under,rails=[G[k] for k in('surf','paths','ramps','hw','under','rails')]
S=G['surfaces']; T=G['T']; decks=G['decks']; Ucut,Ucov,Uall=G['Ucut'],G['Ucov'],G['Uall']; G0=G['G0']; PLAY=G['PLAY']; DATA=G['DATA']
DK=unary_union([g for _,g in decks]); PB=box(*PLAY)
I=load('infrastructure'); L=load('land'); rnd=random.Random(7); TRC=G['trace']; REG=TRC['REG']; shapely.prepare(REG); print('traced',TRC['files'])
ZT=-7.0; ZC=-6.0
def polys(g,mina=.02):
    if g is None or g.is_empty: return []
    if g.geom_type=='Polygon': return [g] if g.area>mina else []
    return [p for q in getattr(g,'geoms',[]) for p in polys(q,mina)]
def lines(g):
    if g.is_empty: return []
    if g.geom_type in('LineString','LinearRing'): return [g]
    return [p for q in getattr(g,'geoms',[]) for p in lines(q)]
def zbegin(y):
    def s(t): t=min(max(t,0),1); return t*t*(3-2*t)*.35+t*.65
    if y>=185 or y<=-60: return 0.
    if 31<=y<=97: return ZC
    return ZC*(1-s((y-97)/88.)) if y>97 else ZC*(1-s((31-y)/91.))
TOPS=[(605,-10),(729,-50),(740,9),(612,77)]
def ramp_z(r):
    g=r['g']; a,b=Point(g.coords[0]),Point(g.coords[-1]); f=None
    for t in TOPS:
        if a.distance(Point(t))<6: f='a'
        if b.distance(Point(t))<6: f='b'
    LEN=min(140,g.length*.8)
    def z(s):
        if not f: return ZT
        d=s if f=='a' else g.length-s; t=min(1,max(0,d-3)/LEN); t=t*t*(3-2*t)*.4+t*.6; return ZT*t
    return z
# =============================================================== ground mesh
LAY=dict(sand=38,seabed=39,rock=40,road=0,sidewalk=2,plaza=4,boulevard=5,cycle=32,path=3,playground=25,pitch=33,median=6,grass=6,construction=7,yard_green=6,yard_soil=7,yard_asphalt=35,yard_paved=34,slab=8,water=36,wood=12,soil=7,hwy=1,ballast=19,trench=8)
TS=128.; CELL=terrain.CELL; gv=[];gh=[];gl=[];gi=[];tiles={}; nv=0; GRID=terrain.grid()
def flat(X,Y):
    i,j=int(round((X-terrain.X0)/CELL)),int(round((Y-terrain.Y0)/CELL))
    if not(0<=i<terrain.NX-1 and 0<=j<terrain.NY-1): return True
    return abs(GRID[j,i]+GRID[j+1,i+1]-GRID[j,i+1]-GRID[j+1,i])<.03
def crease(pts):
    """adds the points where a line crosses the terrain triangles"""
    out=[pts[0]]
    for a,b in zip(pts[:-1],pts[1:]):
        ts=[]
        for f0,f1 in((a[0],b[0]),(a[1],b[1]),(a[0]+a[1],b[0]+b[1])):
            if abs(f1-f0)<1e-6: continue
            lo,hi=min(f0,f1),max(f0,f1); k=math.floor(lo/CELL)+1
            while k*CELL<hi: ts.append((k*CELL-f0)/(f1-f0)); k+=1
        for t in sorted(ts):
            if .002<t<.998: out.append(tuple(a[n]+(b[n]-a[n])*t for n in range(len(a))))
        out.append(b)
    return out
def tri(p):
    p=shapely.geometry.polygon.orient(p,1.0); rings=[np.array(p.exterior.coords)[:-1,:2]]+[np.array(h.coords)[:-1,:2] for h in p.interiors]
    v=np.concatenate(rings); e=np.cumsum([len(r) for r in rings]).astype(np.uint32)
    ix=earcut.triangulate_float64(v,e).reshape(-1,3)
    a,b,c=v[ix[:,0]],v[ix[:,1]],v[ix[:,2]]; ar=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
    ix=ix[np.abs(ar)>1e-5]; ar=ar[np.abs(ar)>1e-5]; ix[ar<0]=ix[ar<0][:,::-1]
    return v,ix
def add(key,v,h,ix,layer):
    global nv
    t=tiles.setdefault(key,[]); gv.append(np.asarray(v,np.float32)); gh.append(np.asarray(h,np.float32)); gl.append(np.full(len(v),layer,np.uint8)); t.append(ix.astype(np.uint32)+nv); nv+=len(v)
def tiled(g,layer,hf,flip=False,strips=None):
    for p in polys(g):
        x0,y0,x1,y1=p.bounds
        for i in range(int(math.floor(x0/TS)),int(math.floor(x1/TS))+1):
            for j in range(int(math.floor(y0/TS)),int(math.floor(y1/TS))+1):
                q=p if x0>=i*TS and x1<=(i+1)*TS and y0>=j*TS and y1<=(j+1)*TS else cut(p,i*TS,j*TS,(i+1)*TS,(j+1)*TS)
                if q.is_empty: continue
                a0,b0,a1,b1=q.bounds
                for X in np.arange(math.floor(a0/CELL)*CELL,a1,CELL):
                    for Y in np.arange(math.floor(b0/CELL)*CELL,b1,CELL):
                        c=q if a0>=X and a1<=X+CELL and b0>=Y and b1<=Y+CELL else cut(q,X,Y,X+CELL,Y+CELL)
                        if c.is_empty: continue
                        parts=[c] if flat(X,Y) else [c.intersection(Polygon([(X,Y),(X+CELL,Y),(X,Y+CELL)])),c.intersection(Polygon([(X+CELL,Y+CELL),(X,Y+CELL),(X+CELL,Y)]))]
                        if strips: parts=[cut(c_,X,y,X+CELL,y+strips) for c_ in parts if not c_.is_empty for y in np.arange(Y,Y+CELL,strips)]
                        for c_ in parts:
                            for t in polys(c_,.004):
                                v,ix=tri(t)
                                if len(ix): add((i,j),v,[hf(x,y) for x,y in v],ix[:,::-1] if flip else ix,layer)
import time; t0=time.time(); walls=[]                       # x0,y0,x1,y1, bottom0,top0,bottom1,top1, kind (0 retaining 1 deck fascia 2 parapet 3 tunnel wall 4 fence)
if region.CENTRE: MESH=None
else: import coast, coast_mesh; MESH=coast_mesh.Mesh(add,tri,walls,under); crease=MESH.crease; OWNB=box(*region.OWN)
def minus(g,c):
    out=[]
    for p in polys(g):
        if not p.intersects(c): out.append(p); continue
        try: out+=polys(p.difference(c))
        except shapely.errors.GEOSException: out+=polys(shapely.make_valid(p).difference(c))
    return MultiPolygon(out)
shift=lambda p:Point(streets.Drift.at(G['drift'],p.x,p.y)); jn=[a['g'] for a in gis.layer(547) if a.get('sw_ramzor')==1]; cross=[shift(r['g']) for r in I if r['g'].geom_type=='Point' and r['class']=='crossing']; sigp=[shift(r['g']) for r in I if r['g'].geom_type=='Point' and r['class']=='traffic_signals']+jn
ctree=STRtree(cross)
# =============================================================== lane graph
drv=[r for r in surf if r['k']!='service']+hw+ramps+under
cnt=collections.Counter(c for r in drv for c,_ in r['con'])
nodes={}; links=[]; NX=[]
def node(cid,p,z):
    if cid not in nodes: nodes[cid]=len(NX); NX.append([p.x,p.y,z,-1])
    return nodes[cid]
names=[]; nid={}
def nameid(n):
    if n not in nid: nid[n]=len(names); names.append(n or '')
    return nid[n]
TR=PB.buffer(16,join_style='mitre') if region.ID!=2 else region.lane_zone().intersection(PB.buffer(16,join_style='mitre'))   # the lane graph ends just outside the map: cars leave and come there
SPD=dict(motorway=25,primary=15,secondary=14,tertiary=12.5,residential=8.5,living_street=6,unclassified=8.5)
hwid=set(id(r) for r in hw); rid=set(id(r) for r in ramps); uid=set(id(r) for r in under)
for r in drv:
    g=r['g']
    if not g.intersects(TR): continue
    zf=(lambda s:0.)
    if id(r) in hwid: zf=lambda s:ZT; r['wl']=r['wr']=7.6; r['lanes']=4
    elif id(r) in rid: zf=ramp_z(r); r['wl']=r['wr']=2.6; r['lanes']=1
    elif id(r) in uid:
        r['wl']=r['wr']=3.6; r['lanes']=2
        if MESH: zf=lambda s,g=g,z=coast.low_level(r,terrain.T):z(s)-terrain.T(*g.interpolate(s).coords[0])
        else: zf=lambda s,g=g:zbegin(g.interpolate(s).y)
    con=sorted(r['con'],key=lambda c:c[1]); cc=[c for i,c in enumerate(con) if cnt[c[0]]>1 or i in(0,len(con)-1)]
    for (c0,a0),(c1,a1) in zip(cc[:-1],cc[1:]):
        if (a1-a0)*g.length<.5: 
            continue
        sg=substring(g,a0,a1,normalized=True)
        if r['k']!='motorway' and not TR.contains(sg):
            q=sg.intersection(TR); q=[t for t in lines(q) if t.length>6]
            if not q: continue
            q=max(q,key=lambda t:t.length); e0,e1=Point(q.coords[0]),Point(q.coords[-1])
            if sg.project(e0)>sg.project(e1): q=q.reverse(); e0,e1=e1,e0
            if e0.distance(Point(sg.coords[0]))>.01: c0=('edge',round(e0.x,1),round(e0.y,1))
            if e1.distance(Point(sg.coords[-1]))>.01: c1=('edge',round(e1.x,1),round(e1.y,1))
            a0,sg=a0+(a1-a0)*sg.project(e0,normalized=True),q
        n=max(1,int(math.ceil(sg.length/12)))
        base=sorted(set([0.,sg.length]+[sg.project(Point(c)) for c in sg.coords]+([sg.length*i/n for i in range(n+1)] if (id(r) in rid or id(r) in uid) else [])+([sg.project(Point(c)) for c in crease(list(sg.coords))] if MESH and id(r) in uid else [])))
        pts=[(sg.interpolate(s),zf(a0*g.length+s)) for s in base]; A=node(c0,pts[0][0],pts[0][1]); Bn=node(c1,pts[-1][0],pts[-1][1])
        P=[[round(p.x,2),round(p.y,2),round(z,2)] for p,z in pts]; tot=r['wl']+r['wr']; two=r['fw'] and r['bw']
        n=r['lanes']; mid=(r['wr']-r['wl'])/2
        if two: off=[tot/4]
        else: lw=min(3.5,tot/n); off=[mid+(i-(n-1)/2)*lw for i in range(n)]
        base_=dict(k=r['k'],n=nameid(r['name']),v=SPD.get(r['k'],8),w=round(tot,2),mid=round(mid,2),len=round(sg.length,2))
        links.append(dict(a=A,b=Bn,p=P,o=[round(o,2) for o in off],tw=int(two),**base_))
        if two: links.append(dict(a=Bn,b=A,p=P[::-1],o=[round(tot/4,2)],tw=1,**base_))
inside=lambda n:PB.contains(Point(NX[n][0],NX[n][1]))
while True:
    out=collections.Counter(l['a'] for l in links); k=[l for l in links if out[l['b']]>0 or not inside(l['b'])]
    if len(k)==len(links): break
    links=k
print('links',len(links),'nodes',len(NX),'names',len(names))
# signals
used=sorted(set([l['a'] for l in links]+[l['b'] for l in links])); ntree=STRtree([Point(NX[n][0],NX[n][1]) for n in used]); sign=set()
deg=collections.Counter(); 
for l in links: deg[l['a']]+=1; deg[l['b']]+=1
for p in sigp:
    if not PB.contains(p): continue
    for j in ntree.query(p.buffer(24)):
        n=used[j]
        if abs(NX[n][2])<.5 and deg[n]>=3 and p.distance(Point(NX[n][0],NX[n][1]))<24: sign.add(n)
sl=sorted(sign); par={n:n for n in sl}
def find(a):
    while par[a]!=a: a=par[a]
    return a
for i,a in enumerate(sl):
    for b in sl[i+1:]:
        if math.hypot(NX[a][0]-NX[b][0],NX[a][1]-NX[b][1])<27: par[find(a)]=find(b)
cl={}; 
for n in sl: NX[n][3]=cl.setdefault(find(n),len(cl))
print('signal junctions',len(cl))
# crosswalks
rs=[r for r in surf if r['k'] not in('motorway',) ]; rtree=STRtree([r['g'] for r in rs]); xw=[]; seen=[]
for p in cross:
    if not PB.contains(p): continue
    best=None
    for j in rtree.query(p.buffer(3.5)):
        d=rs[j]['g'].distance(p)
        if best is None or d<best[0]: best=(d,rs[j])
    if not best or best[1]['k']=='service': continue
    r=best[1]; g=r['g']; s=g.project(p); q=g.interpolate(s); a=g.interpolate(max(0,s-1.5)); b=g.interpolate(min(g.length,s+1.5)); th=math.atan2(b.y-a.y,b.x-a.x)
    if any((q.x-x)**2+(q.y-y)**2<16 for x,y in seen): continue
    seen.append((q.x,q.y)); mid=(r['wr']-r['wl'])/2; cx,cy=q.x+math.sin(th)*mid,q.y-math.cos(th)*mid
    xw.append(dict(x=cx,y=cy,th=th,w=r['wl']+r['wr'],d=3.6 if r['k'] in('secondary','tertiary') else 3.0))
if not REG.is_empty:                                      # traced crossings replace the generated ones
    xw=[c for c in xw if not REG.contains(Point(c['x'],c['y']))]
    for x,y,th,L_,wd in TRC['xw']: xw.append(dict(x=x,y=y,th=math.radians(th)-math.pi/2,w=L_,d=wd))
xt=STRtree([Point(c['x'],c['y']) for c in xw])
# lanes lie on the asphalt (lanes.py)
links=lanes.recut(links,NX,S,TRC); SLOTS=lanes.fit(links,NX,S,TRC); sh=[k for k,_,_ in lanes.shut(links,S,PB) if PB.contains(LineString([p[:2] for p in links[k]['p']]).interpolate(.5,normalized=True))]; print('links',len(links),'nodes',len(NX),'lanes',sum(len(l['o']) for l in links),'closed inside the map',len(sh))
for k,g in lanes.patch(links,S,REG,[b[0] for b in G['buildings']],T.difference(DK)).items(): S[k]=g
print('lanes moved off the kerb',lanes.centre(links,S),'closed now',len(lanes.shut(links,S,PB)))
# zebras reach from kerb to kerb: the real asphalt under them counts, not the usual width of the street
RP_=polys(S['road']); RPT=STRtree(RP_); wide=0
for c in xw:
    if REG.contains(Point(c['x'],c['y'])): continue
    ux,uy=math.sin(c['th']),-math.cos(c['th']); r=c['w']/2+7; l=LineString([(c['x']-ux*r,c['y']-uy*r),(c['x']+ux*r,c['y']+uy*r)]); m=Point(c['x'],c['y'])
    q=[t for j in RPT.query(l,predicate='intersects') for t in lines(l.intersection(RP_[j]))]; q=min(q,key=lambda t:t.distance(m),default=None)
    if q is None or q.distance(m)>.6: continue
    u0,u1=sorted((x-c['x'])*ux+(y-c['y'])*uy for x,y in(q.coords[0],q.coords[-1])); u0=u0 if u0>-r+.05 else -c['w']/2; u1=u1 if u1<r-.05 else c['w']/2
    if u1-u0<2.4: continue
    wide+=abs(u1-u0-c['w'])>.5; c['x']+=ux*(u0+u1)/2; c['y']+=uy*(u0+u1)/2; c['w']=u1-u0
print('crossings fitted to the asphalt',wide,'of',len(xw))
# =============================================================== surfaces
LC=landcut.cuts(); print('cut out for landmarks',round(LC.area,1),'m2')
if MESH:
    MESH.inside=lambda x,y:region.OWN[0]+.6<x<region.OWN[2]-.3 and region.OWN[1]+.6<y<region.OWN[3]-.6; Z_={}; MESH.pools(S['water@pool'])
    for k,g in S.items():
        kind,_,zone=k.partition('@'); zone=int(zone) if zone.isdigit() else zone or 'land'; g=minus(MultiPolygon([q for p in polys(g) for q in polys(cut(p,*region.OWN))]),LC); MESH.lay(g,LAY[kind],zone,0. if kind=='road' else .14,.008 if kind=='road' else dict(sand=.05,seabed=.15,rock=.1).get(kind,.03))
        if zone!='land': Z_[zone]=g
        print('  ',k,nv,round(time.time()-t0,1),'s')
    SH=G['shore']; MESH.bottom(OWNB.intersection(unary_union([SH[k] for k in('land','sand','rock','quay')])).difference(Uall.buffer(.4)).difference(LC)); Z_['low']=Ucut
    DKI=SH['deck'].buffer(-.3); UA=unary_union([Ucut,Ucov]).buffer(.3); shapely.prepare(DKI); shapely.prepare(UA); MESH.lower(Ucut,Ucov,LAY['road'],LAY['slab'],LAY['trench']); MESH.flights(G['flights'],LAY['slab'])
    ORD=['pool','pier','deck','low',0,1,2,3,4,'sand','quay','rock','basin','sea']; OFF=MESH.off(Z_,ORD); MESH.edges(Z_,ORD,lambda hi,lo,d:{'deck':1.05 if d>.8 else 0,'land':.95 if d>1.2 and lo not in(0,1,2,3,4) else 0}.get(hi,0),lambda a,b,x,y:'low' in(a,b) or MESH.open(a,b,x,y) or 'deck' in(a,b) and (UA.contains(Point(x,y)) or a=='deck' and b=='land' and DKI.contains(Point(x,y))))      # DKI: a house on the deck has no ground of its own; without this the edge of the deck around it goes down as a wall into the street below and gets a railing in front of the house
    for k in[k for k in S if '@' in k]: g=S.pop(k); n=k.split('@')[0]; S[n]=unary_union([S[n],g]) if n in S else g      # the later steps know kinds only
else:
    for k,g in S.items(): h=0. if k=='road' else .14; tiled(minus(g,LC),LAY[k],lambda x,y,h=h:h)
if not MESH: UL=cut(DATA,*DATA.bounds).difference(T.buffer(.4)).difference(Ucut.buffer(.4)).difference(LC); tiled(UL,37,lambda x,y:-.22)      # under-layer: closes hairline gaps
print('surfaces',nv,round(time.time()-t0,1),'s')
def strip(g,wl,wr):
    off=(wr-wl)/2; c=g if abs(off)<.05 else g.offset_curve(-off); return c.buffer((wl+wr)/2,cap_style='flat',join_style='round',quad_segs=4)
HWP=unary_union([strip(r['g'],8.4,8.4) for r in hw]+[strip(r['g'],3.3,3.3) for r in ramps]).intersection(T)
BAL=unary_union([g.buffer(3.3) for g in rails]).intersection(T).difference(HWP)
tiled(HWP,LAY['hwy'],lambda x,y:ZT); tiled(BAL,LAY['ballast'],lambda x,y:ZT+.12); tiled(T.difference(HWP).difference(BAL),LAY['trench'],lambda x,y:ZT)
if MESH: Ucut=Ucov=MultiPolygon()
UB=Uall.intersection(box(200,-60,600,185)); tiled(UB,LAY['hwy'],lambda x,y:zbegin(y),strips=4.0)
tiled(Ucov,LAY['trench'],lambda x,y:-.75,flip=True)
for g in polys(DK): tiled(g.intersection(T),LAY['trench'],lambda x,y:-1.2,flip=True)
rampsurf=[]
def ribbon(g,w,zf,layer,step=5.):
    n=max(2,int(g.length/step)); P=[]
    for i in range(n+1):
        s=g.length*i/n; p=g.interpolate(s); a=g.interpolate(max(0,s-1)); b=g.interpolate(min(g.length,s+1)); dx,dy=b.x-a.x,b.y-a.y; m=math.hypot(dx,dy); P.append((p.x-dy/m*w,p.y+dx/m*w,p.x+dy/m*w,p.y-dx/m*w,zf(s)))
    for i in range(n):
        a,b=P[i],P[i+1]
        if max(a[4],b[4])<ZT+.02: continue
        add((int(math.floor(a[0]/TS)),int(math.floor(a[1]/TS))),[(a[0],a[1]),(a[2],a[3]),(b[2],b[3]),(b[0],b[1])],[a[4],a[4],b[4],b[4]],np.array([[0,1,2],[0,2,3]]),layer)
        for (x0,y0,x1,y1) in((a[0],a[1],b[0],b[1]),(a[2],a[3],b[2],b[3])): walls.append((x0,y0,x1,y1,ZT,a[4],ZT,b[4],0)); walls.append((x0,y0,x1,y1,a[4]-.05,a[4]+.85,b[4]-.05,b[4]+.85,2))
for r in ramps:
    if box(560,-520,800,360).contains(r['g'].centroid): ribbon(r['g'],3.4,ramp_z(r),LAY['hwy'])
def pieces(ring,step):
    c=list(ring.coords)
    for a,b in zip(c[:-1],c[1:]):
        d=math.hypot(b[0]-a[0],b[1]-a[1]); n=max(1,int(math.ceil(d/step)))
        for i in range(n):
            f,g=i/n,(i+1)/n; yield(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,a[0]+(b[0]-a[0])*g,a[1]+(b[1]-a[1])*g)
tops=[Point(t) for t in TOPS]; inner=T.buffer(-.4); DKb=DK.buffer(.05)
for x0,y0,x1,y1 in pieces(T.exterior,6):
    m=Point((x0+x1)/2,(y0+y1)/2)
    if not DATA.buffer(-1).contains(m): continue
    if min(m.distance(t) for t in tops)<5.2: continue
    walls.append((x0,y0,x1,y1,ZT,0.1,ZT,0.1,0))
    if not DKb.contains(m): walls.append((x0,y0,x1,y1,0,1.05,0,1.05,2))
for g in polys(DK):
    for x0,y0,x1,y1 in pieces(g.exterior,8):
        m=Point((x0+x1)/2,(y0+y1)/2)
        if inner.contains(m) and min(m.distance(t) for t in tops)>5: walls.append((x0,y0,x1,y1,-1.2,.14,-1.2,.14,1)); walls.append((x0,y0,x1,y1,.1,1.15,.1,1.15,2))
for g in polys(Ucut):
    for x0,y0,x1,y1 in pieces(g.exterior,4):
        a,b=zbegin(y0),zbegin(y1); ym=(y0+y1)/2
        if min(a,b)>-.25: continue
        if abs(y0-y1)<.3 and (abs(ym-31)<.6 or abs(ym-97)<.6): walls.append((x0,y0,x1,y1,-.75,.14,-.75,.14,1)); walls.append((x0,y0,x1,y1,.1,1.05,.1,1.05,2)); continue
        walls.append((x0,y0,x1,y1,a,.14,b,.14,0)); walls.append((x0,y0,x1,y1,.1,1.0,.1,1.0,2))
for g in polys(Ucov):
    for x0,y0,x1,y1 in pieces(g.exterior,8):
        if abs(y0-y1)<.3 and (abs(y0-31)<.6 or abs(y0-97)<.6): continue
        walls.append((x0,y0,x1,y1,ZC,-.75,ZC,-.75,3))
print('ground',nv,'verts',sum(len(i) for t in tiles.values() for i in t),'tris',len(tiles),'tiles; walls',len(walls))
# =============================================================== kerbs
R0=S['road']; curbs=[]; edge_ban=unary_union([T.exterior.buffer(.6),DATA.exterior.buffer(1.5)]+[g.exterior.buffer(.5) for g in polys(Ucut)])
R0U=unary_union(polys(R0)); print('municipal signal junctions',len(jn))
for p in polys(R0):
    for ring in [p.exterior]+list(p.interiors):
        for ln in lines(ring.difference(edge_ban)):
            ln=ln.simplify(.05); 
            if ln.length<.6: continue
            c=ln.coords; ccw=shapely.is_ccw(LinearRing(ring.coords)); isext=ring is p.exterior
            curbs.append(([(round(x,2),round(y,2)) for x,y in crease(list(c))],rnd.random()))
for l in links:
    ls=LineString([(p[0],p[1]) for p in l['p']]); cw=[]
    if abs(l['p'][0][2])<1 and abs(l['p'][-1][2])<1:
        for j in xt.query(ls.buffer(4)):
            c=xw[j]; s=ls.project(Point(c['x'],c['y']))
            if 1<s<ls.length-.5 and ls.distance(Point(c['x'],c['y']))<4: cw.append(round(s,1))
    l['cw']=sorted(cw); sc=NX[l['b']][3]; l['sig']=sc if sc>=0 and NX[l['a']][3]!=sc else -1
    near=[s for s in l['cw'] if s>ls.length-24]; l['stop']=round((near[0]-3.0) if near else ls.length-2.5,1) if l['len']>6 else round(l['len']*.5,1)
    a=np.array(l['p'][-2]); b=np.array(l['p'][-1]); l['h']=round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),1)
for c in range(len(cl)):
    inc=[l for l in links if l['sig']==c]
    if not inc: continue
    main=max(inc,key=lambda l:(l['v'],l['w'],l['len']))['h']
    for l in inc:
        d=abs((l['h']-main+90)%180-90); l['ph']=0 if d<45 else 1
# =============================================================== lane markings
marks=[]   # x0,y0,x1,y1,width,kind   0 solid 1 dashed 2 double solid 3 stop line 4 zebra 5 yellow edge
ntr=STRtree([Point(n[0],n[1]) for n in NX])
def markline(l,off,kind,w=.13,s0=0,s1=None):
    ls=LineString([(p[0],p[1]) for p in l['p']]); s1=ls.length if s1 is None else s1
    if s1-s0<2: return
    q=substring(ls,s0,s1); o=q if abs(off)<.02 else q.offset_curve(-off)
    for c in lines(o):
        cs=list(c.coords)
        if len(cs)<2: continue
        a=np.array(cs[0]); d=0
        for p0,p1 in zip(cs[:-1],cs[1:]): marks.append((p0[0],p0[1],p1[0],p1[1],w,kind,d)); d+=math.hypot(p1[0]-p0[0],p1[1]-p0[1])
done=set()
for l in links:
    z=max(abs(p[2]) for p in l['p']); L_=l['len']; j0=deg[l['a']]>3 or NX[l['a']][3]>=0; j1=deg[l['b']]>3 or NX[l['b']][3]>=0
    if l['k']=='motorway' and z>1 and len(l['o'])>1:
        for i in range(len(l['o'])-1): markline(l,(l['o'][i]+l['o'][i+1])/2,1,.15)
        markline(l,-7.3,5,.18); markline(l,7.3,5,.18); continue
    if z>1 and l['k']=='motorway': markline(l,-2.7,5,.15); markline(l,2.7,5,.15); continue
    s0=9 if j0 else 0; s1=L_-(9 if j1 else 0)
    if l['cw']: 
        s0=max([s0]+[s+2.6 for s in l['cw'] if s<L_*.5 and s<24]); s1=min([s1]+[s-2.9 for s in l['cw'] if s>L_*.5 and s>L_-26])
    if len(l['o'])>1:
        for i in range(len(l['o'])-1): markline(l,(l['o'][i]+l['o'][i+1])/2,0 if s1-s0<14 else 1,.12,s0,s1)
    elif l['tw'] and (l['a'],l['b']) not in done:
        done.add((l['b'],l['a'])); markline(l,0,0 if l['w']<9 else 2,.12,s0,s1)
    if l['sig']>=0 and L_>9:
        ls=LineString([(p[0],p[1]) for p in l['p']]); s=l['stop']; p=ls.interpolate(s); a=math.radians(l['h']); q=ls.interpolate(max(0,s-1)); a=math.atan2(p.y-q.y,p.x-q.x) if p.distance(q)>.1 else a
        m=l['mid'] if not l['tw'] else l['w']/4; hw_=(l['w'] if not l['tw'] else l['w']/2)/2-.3; nx,ny=math.sin(a),-math.cos(a)
        marks.append((p.x+nx*(m-hw_),p.y+ny*(m-hw_),p.x+nx*(m+hw_),p.y+ny*(m+hw_),.4,3,0))
for c in xw:
    nx,ny=math.sin(c['th']),-math.cos(c['th']); h=c['w']/2-.25; marks.append((c['x']-nx*h,c['y']-ny*h,c['x']+nx*h,c['y']+ny*h,c['d'],4,0))
if not REG.is_empty:
    marks=[m for m in marks if not REG.contains(Point((m[0]+m[2])/2,(m[1]+m[3])/2)) or abs(m[5])==4]
    KD=dict(solid=0,dash=1,double=2,stop=3,yellow=5)
    for l in TRC['line']:
        k=KD.get(l['k'],0); c=list(l['g'].coords); d=0
        for p0,p1 in zip(c[:-1],c[1:]): marks.append((p0[0],p0[1],p1[0],p1[1],{3:.4,5:.16}.get(k,.12),k,d)); d+=math.dist(p0,p1)
arrows=[(x,y,math.radians(d),'SLR'.index(t[0]) if len(t)==1 else {'SL':3,'LS':3,'SR':4,'RS':4,'LR':5,'RL':5}.get(t,0)) for x,y,d,t in TRC['arrow']]
m2=[]
for m in marks:                                           # thin lines follow the terrain exactly
    if m[5] in(3,4): m2.append(m); continue
    c=crease([(m[0],m[1],m[6]),(m[2],m[3],m[6]+math.dist(m[:2],m[2:4]))]); m2+=[(a[0],a[1],b[0],b[1],m[4],m[5],a[2]) for a,b in zip(c[:-1],c[1:])]
marks=m2; print('marks',len(marks),'crosswalks',len(xw),'arrows',len(arrows))
pickle.dump(dict(gv=gv,gh=gh,gl=gl,tiles=tiles,walls=walls,curbs=curbs,links=links,NX=NX,names=names,xw=xw,marks=marks,ncl=len(cl),arrows=arrows,S=S,slots=SLOTS,nodes=nodes,**(dict(off=OFF[0],steep=OFF[1],fences=[(*a[:2],*b[:2],*f[4:]) for f in G['fences'] for c in[crease([tuple(f[:2]),tuple(f[2:4])])] for a,b in zip(c[:-1],c[1:])]) if MESH else {})),open(W+'city_a.pkl','wb'))
