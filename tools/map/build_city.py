"""Step 3: everything the game loads -> game/assets/city/city.pack.json, ao.png, map.webp
three.js space: X = east, Z = -north, Y = up."""
import sys, os, pickle, math, random, collections, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from geo import *
from pack import write_pack
import shapely, mapbox_earcut as earcut
from shapely.geometry import *
from shapely.ops import unary_union, substring
from shapely import STRtree
W='/tmp/claude-0/s/565722510795/scratchpad/work/'; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../game/assets/city/')
G=pickle.load(open(W+'ground.pkl','rb')); surf,paths,ramps,hw,under,rails=[G[k] for k in('surf','paths','ramps','hw','under','rails')]
S=G['surfaces']; T=G['T']; decks=G['decks']; Ucut,Ucov,Uall=G['Ucut'],G['Ucov'],G['Uall']; G0=G['G0']; PLAY=G['PLAY']; DATA=G['DATA']
DK=unary_union([g for _,g in decks]); PB=box(*PLAY)
I=load('infrastructure'); L=load('land'); rnd=random.Random(7)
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
LAY=dict(road=0,sidewalk=2,plaza=4,boulevard=5,cycle=32,path=3,playground=25,pitch=33,median=6,grass=6,construction=7,yard=34,hwy=1,ballast=19,trench=8)
HT=dict(road=0.,plaza=.14,boulevard=.14,sidewalk=.14)
TS=128.; gv=[];gh=[];gl=[];gi=[];tiles={}; nv=0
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
    if g.is_empty: return
    x0,y0,x1,y1=g.bounds
    for i in range(int(math.floor(x0/TS)),int(math.floor(x1/TS))+1):
        for j in range(int(math.floor(y0/TS)),int(math.floor(y1/TS))+1):
            q=g.intersection(box(i*TS,j*TS,(i+1)*TS,(j+1)*TS))
            if strips:
                q=unary_union([]) if q.is_empty else [q.intersection(box(x0-1,y,x1+1,y+strips)) for y in np.arange(math.floor(max(y0,j*TS)/strips)*strips,min(y1,(j+1)*TS),strips)]
            else: q=[q]
            for qq in (q if isinstance(q,list) else []):
                for p in polys(qq):
                    v,ix=tri(p)
                    if len(ix): add((i,j),v,[hf(x,y) for x,y in v],ix[:,::-1] if flip else ix,layer)
for k in('road','sidewalk','plaza','boulevard','cycle','path','playground','pitch','median','grass','construction','yard'):
    h=HT.get(k,.14 if k!='yard' else .12); tiled(S[k],LAY[k],lambda x,y,h=h:h)
def strip(g,wl,wr):
    off=(wr-wl)/2; c=g if abs(off)<.05 else g.offset_curve(-off); return c.buffer((wl+wr)/2,cap_style='flat',join_style='round',quad_segs=4)
HWP=unary_union([strip(r['g'],8.4,8.4) for r in hw]+[strip(r['g'],3.3,3.3) for r in ramps]).intersection(T)
BAL=unary_union([g.buffer(3.3) for g in rails]).intersection(T).difference(HWP)
tiled(HWP,LAY['hwy'],lambda x,y:ZT); tiled(BAL,LAY['ballast'],lambda x,y:ZT+.12); tiled(T.difference(HWP).difference(BAL),LAY['trench'],lambda x,y:ZT)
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
walls=[]   # x0,y0,x1,y1, bottom0,top0,bottom1,top1, kind (0 retaining 1 deck fascia 2 parapet 3 tunnel wall 4 fence)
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
cross=[r['g'] for r in I if r['g'].geom_type=='Point' and r['class']=='crossing']; sigp=[r['g'] for r in I if r['g'].geom_type=='Point' and r['class']=='traffic_signals']
ctree=STRtree(cross)
for p in polys(R0):
    for ring in [p.exterior]+list(p.interiors):
        for ln in lines(ring.difference(edge_ban)):
            ln=ln.simplify(.05); 
            if ln.length<.6: continue
            c=ln.coords; ccw=shapely.is_ccw(LinearRing(ring.coords)); isext=ring is p.exterior
            curbs.append(([(round(x,2),round(y,2)) for x,y in c],rnd.random()))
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
TR=PB.buffer(45,join_style='mitre'); SPD=dict(motorway=25,primary=15,secondary=14,tertiary=12.5,residential=8.5,living_street=6,unclassified=8.5)
hwid=set(id(r) for r in hw); rid=set(id(r) for r in ramps); uid=set(id(r) for r in under)
for r in drv:
    g=r['g']
    if not g.intersects(TR): continue
    zf=(lambda s:0.)
    if id(r) in hwid: zf=lambda s:ZT; r['wl']=r['wr']=7.6; r['lanes']=4
    elif id(r) in rid: zf=ramp_z(r); r['wl']=r['wr']=2.6; r['lanes']=1
    elif id(r) in uid: zf=lambda s,g=g:zbegin(g.interpolate(s).y); r['wl']=r['wr']=3.6; r['lanes']=2
    con=sorted(r['con'],key=lambda c:c[1]); cut=[c for i,c in enumerate(con) if cnt[c[0]]>1 or i in(0,len(con)-1)]
    for (c0,a0),(c1,a1) in zip(cut[:-1],cut[1:]):
        if (a1-a0)*g.length<.5: 
            continue
        sg=substring(g,a0,a1,normalized=True); n=max(1,int(math.ceil(sg.length/12))); 
        base=sorted(set([0.,sg.length]+[sg.project(Point(c)) for c in sg.coords]+([sg.length*i/n for i in range(n+1)] if (id(r) in rid or id(r) in uid) else [])))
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
    for j in ntree.query(p.buffer(20)):
        n=used[j]
        if abs(NX[n][2])<.5 and deg[n]>=3 and p.distance(Point(NX[n][0],NX[n][1]))<20: sign.add(n)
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
xt=STRtree([Point(c['x'],c['y']) for c in xw])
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
print('marks',len(marks),'crosswalks',len(xw))
pickle.dump(dict(gv=gv,gh=gh,gl=gl,tiles=tiles,walls=walls,curbs=curbs,links=links,NX=NX,names=names,xw=xw,marks=marks,ncl=len(cl)),open(W+'city_a.pkl','wb'))
