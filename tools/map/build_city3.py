"""Step 5: ambient light map + names + write packs."""
import yards
import sys, os, pickle, math, random, collections, json, re, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..'))
from geo import *
import terrain, region
from pack import write_pack
import shapely
from shapely.geometry import *
from shapely.ops import unary_union
from shapely import STRtree
from PIL import Image, ImageDraw, ImageFilter
os.makedirs(OUT,exist_ok=True)
G=pickle.load(open(W+'ground.pkl','rb')); A=pickle.load(open(W+'city_a.pkl','rb')); C=pickle.load(open(W+'city_b.pkl','rb')); PLAY=G['PLAY']; DATA=G['DATA']; B=C['B']; STY=C['STY']; KINDS=C['KINDS']
rnd=random.Random(5)
def polys(g,mina=.02):
    if g is None or g.is_empty: return []
    if g.geom_type=='Polygon': return [g] if g.area>mina else []
    return [p for q in getattr(g,'geoms',[]) for p in polys(q,mina)]
# ---------------------------------------------------------------- ambient light (sky visibility) 2 m grid
if hasattr(DATA,"bounds"): DATA=DATA.bounds
if hasattr(PLAY,"bounds"): PLAY=PLAY.bounds
x0,y0,x1,y1=DATA; RES=2.0; w,h=int((x1-x0)/RES),int((y1-y0)/RES); im=Image.new('F',(w,h),0.); d=ImageDraw.Draw(im)
for b in sorted(B,key=lambda b:b['h']):
    if b.get('void'): continue
    d.polygon([((x-x0)/RES,(y1-y)/RES) for x,y in b['q'].exterior.coords],fill=float(b['h']))
H=np.array(im); trees=np.zeros_like(H)
hor=np.zeros((16,)+H.shape,np.float32)
for k in range(16):
    a=k*2*math.pi/16+.1; m=np.zeros_like(H)
    for dist in(2,4,7,11,16,23,32,45,64,90):
        dx,dy=int(round(math.cos(a)*dist/RES)),int(round(-math.sin(a)*dist/RES)); sh=np.zeros_like(H)
        sx=slice(max(0,dx),min(w,w+dx)); sy=slice(max(0,dy),min(h,h+dy)); tx=slice(max(0,-dx),min(w,w-dx)); ty=slice(max(0,-dy),min(h,h-dy)); sh[ty,tx]=H[sy,sx]
        m=np.maximum(m,sh/dist)
    hor[k]=1-(m/np.sqrt(1+m*m))**1.0*.98
vis=hor.mean(0); vis[H>0]=np.nan
# fill under buildings with neighbour values so facades sample clean light
v=vis.copy(); mask=np.isnan(v); v[mask]=0; wgt=(~mask).astype(np.float32)
for _ in range(7):
    def blur(z): return (np.roll(z,1,0)+np.roll(z,-1,0)+np.roll(z,1,1)+np.roll(z,-1,1)+z)
    nv=blur(v*wgt); nw=blur(wgt); f=(wgt<=0)&(nw>0); v[f]=nv[f]/nw[f]; wgt[f]=1
v[wgt<=0]=.6
PACK=region.R['pack']; Image.fromarray((np.clip(v,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)).crop([int(round(c)) for c in((PACK[0]-x0)/RES,(y1-PACK[3])/RES,(PACK[2]-x0)/RES,(y1-PACK[1])/RES)]).save(OUT+'ao.webp',quality=88,method=6)
near=lambda a: np.round(a).astype(np.float32 if region.ID else np.int16)      # places in 1/20 m; i16 ends at 1,638 m
print('ao',w,h,os.path.getsize(OUT+'ao.webp'),'mean',float(v.mean()))
# ---------------------------------------------------------------- street names he/en
SEG=load('segment'); en={}
for r in SEG:
    n=r.get('names') or {}; p=n.get('primary'); c=n.get('common')
    if p and c:
        c=dict(c) if not isinstance(c,dict) else c
        if c.get('en'): en[p]=c['en']
TR={'א':'a','ב':'b','ג':'g','ד':'d','ה':'h','ו':'o','ז':'z','ח':'h','ט':'t','י':'i','כ':'k','ך':'k','ל':'l','מ':'m','ם':'m','נ':'n','ן':'n','ס':'s','ע':'a','פ':'p','ף':'f','צ':'ts','ץ':'ts','ק':'k','ר':'r','ש':'sh','ת':'t'}
names=[]; miss=0; EN2=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'street_en.json'),encoding='utf8'))['names']
for n in A['names']:
    n={'بلفور':'בלפור','סםטת תחכמוני':'סמטת תחכמוני'}.get(n,n); e=EN2.get(n) or en.get(n)
    if n and not e: miss+=1; e=''.join(TR.get(c,c) for c in n).title()
    names.append([n,e or ''])
print('names',len(names),'without english',miss,names[:12])
# ---------------------------------------------------------------- ground pack (uint16 cm inside 128 m tiles)
TS=128.; V=np.concatenate(A['gv']); Hh=np.concatenate(A['gh']); L=np.concatenate(A['gl']); pv=[];ph=[];pl=[];ix=[];tl=[]; nv=ni=0
for (i,j),t in sorted(A['tiles'].items()):
    q=np.concatenate(t).reshape(-1); u,inv=np.unique(q,return_inverse=True); xy=V[u]-np.array([i*TS,j*TS]); R_=np.column_stack([np.round(xy*200),np.round(Hh[u]*1000),L[u]]); _,one,back=np.unique(R_,axis=0,return_index=True,return_inverse=True); inv=back.reshape(-1)[inv]; _,at=np.unique(inv,return_index=True); order=np.argsort(at); rank=np.argsort(order); u,xy,inv=u[one][order],xy[one][order],rank[inv]; assert len(u)<65536      # equal points once, in the order of their first use (packs best)
    pv.append(np.clip(np.round(xy*200+400),0,65535).astype(np.uint16)); ph.append(np.round(Hh[u]*1000).astype(np.int16)); pl.append(L[u]); ix.append(inv.astype(np.uint16)); tl.append([i,j,nv,len(u),ni,len(q)]); nv+=len(u); ni+=len(q)
bufs=dict(gv=np.concatenate(pv),gh=np.concatenate(ph),gl=np.concatenate(pl),gi=np.concatenate(ix),gt=np.array(tl,np.int32).astype(np.float32))
bufs['walls']=np.array([w_[:8] for w_ in A['walls']],np.float32); bufs['wallk']=np.array([w_[8] for w_ in A['walls']],np.uint8)
cv=[];cn=[];cr=[]
for c,r in A['curbs']: cv+=c; cn.append(len(c)); cr.append(int(r*255))
bufs['cv']=near(np.array(cv)*20); bufs['cn']=np.array(cn,np.uint16); bufs['cr']=np.array(cr,np.uint8)
bufs['marks']=np.array(A['marks'],np.float32)
# ---------------------------------------------------------------- buildings
bv=[];bn=[];bm=[];be=[];opens=[];lm={}
DECK_=G['shore']['deck'] if G.get('shore') else None                    # 2048: stands on the deck of Kikar Atarim, its walls must not reach down into the street under it
for k,b in enumerate(B):
    rs=b['rings']; bn+= [len(rs)]+[len(r) for r in rs]
    for r in rs: bv+=r
    be+=b['e']; fl=(1 if b['inplay'] else 0)|(2 if b['shops'] else 0)|(4 if b['roof'] else 0)|(8 if b['on'] else 0)|(16 if b['parts'] else 0)|(32 if b['sub'] in('commercial','civic') else 0)|(64 if b['pil'] else 0)|(128 if b['pv'] else 0)|(256 if b['site'] else 0)|(512 if b.get('gone') else 0)|(2048 if DECK_ and b['p'].intersection(DECK_).area>.9*b['p'].area else 0)
    bm.append([b['h'],b['f'],STY.index(b['st']),fl,b['mh'],B[b['host']]['h'] if b['on'] and 'host' in b else 0])
    b['k']=k
    if b['lm']: lm[b['lm']]=k
    for o in b.get('open',[]): opens.append([k,o[0],o[1],o[2],o[3]])
bufs['bv']=near(np.array(bv)*20); bufs['bn']=np.array(bn,np.uint16); bufs['be']=np.array(be,np.uint8); bufs['bm']=np.array(bm,np.float32); bufs['bo']=np.array(opens,np.float32); bufs['br']=np.array([b['tint'] for b in B],np.uint8)
num=lambda v: int(v) if str(v or '').lstrip('-').isdigit() else -1
bufs['bid']=np.array([num(b.get('id')) for b in B],np.int32).view(np.uint32); bufs['by']=np.array([int(b.get('year') or 0) for b in B],np.uint16)
bufs['tg']=np.round(terrain.grid()*100).astype(np.int16).reshape(-1); bufs['fn']=np.array(yards.gardens(A.get('fences') or G['fences']),np.float32); bufs['ar']=np.array(A['arrows'],np.float32).reshape(-1,4)
# ---------------------------------------------------------------- props, parking, pedestrians
pk=list(C['props'].keys()); off=[]; pa=[]
for k in pk: off.append([k,len(pa),len(C['props'][k])]); pa+=C['props'][k]
pa=np.array(pa); bufs['pp']=near(pa[:,:2]*20); bufs['pa']=np.stack([np.round(np.where(np.arange(len(pa))<0,0,pa[:,2])*1000),np.round(pa[:,3]*1000)],1).astype(np.int16)
bufs['park']=np.array(C['park'],np.float32); bufs['pn']=near(np.array(C['pn'])*20); bufs['pe']=np.array(C['pe'],np.int32).astype(np.float32)
# ---------------------------------------------------------------- lane graph
lp=[];lm_=[]; lo=[]; lc=[]; KL=['motorway','primary','secondary','tertiary','residential','living_street','unclassified','service']
for l in A['links']:
    lm_.append([l['a'],l['b'],len(l['p']),len(l['o']),l['tw'],KL.index(l['k']) if l['k'] in KL else 4,l['n'],l['v'],l['w'],l['mid'],l['len'],l['sig'],l.get('ph',0),l['stop'],len(l['cw'])]); lp+=l['p']; lo+=l['o']; lc+=l['cw']
bufs.update(lm=np.array(lm_,np.float32),lp=np.array(lp,np.float32),lo=np.array(lo,np.float32),lc=np.array(lc,np.float32),nx=np.array(A['NX'],np.float32),xw=np.array([[c['x'],c['y'],c['th'],c['w'],c['d']] for c in A['xw']],np.float32))
def poly_out(g,s=.3): return [[[round(x,1),round(y,1)] for x,y in p.simplify(s).exterior.coords] for p in polys(g,30)]
rooms=[dict(t=d['t'],x=round(d['x'],2),y=round(d['y'],2),a=round(d['a'],4),w=d['w'],d=d['d'],b=d['b']['k'],h=round(d['b']['h'],1),f=d['b']['f']) for d in C['doors']]
meta=dict(play=region.OWN,data=PACK,styles=STY,kinds=KINDS,names=names,props=off,classes=KL,nsig=A['ncl'],rooms=rooms,landmarks=lm,trench=poly_out(G['T'],.6),decks=[[k,poly_out(g)] for k,g in G['decks']],undercut=poly_out(G['Ucut']),undercov=poly_out(G['Ucov']),mil=poly_out(G['mil']) if G['mil'] is not None else [],boulevards=poly_out(G['BLV'],.6),plazas=poly_out(unary_union(polys(G['surfaces']['plaza'])),.6),constr=poly_out(unary_union(polys(G['surfaces']['construction'])),.8),
    rails=[[[round(x,1),round(y,1)] for x,y in g.simplify(.3).coords] for g in G['rails']],terrain=dict(x0=terrain.X0,y0=terrain.Y0,cell=terrain.CELL,nx=terrain.NX,ny=terrain.NY,h0=terrain.H0),attribution='(c) OpenStreetMap contributors (ODbL), Overture Maps Foundation, Tel Aviv-Yafo Municipality GIS')
if terrain.coast(): K=terrain.coast(); bufs['tx']=K['tx'].astype(np.uint16).reshape(-1); bufs['tf']=K['tf'].astype(np.int16).reshape(-1)       # finer heights near the sea
write_pack(OUT+'city.tmp',meta,bufs); os.replace(OUT+'city.tmp',OUT+'city.pack.json')
if region.ID: sys.path.append(os.path.join(HERE,'../publish')); import squeeze; squeeze.one(OUT+'city.pack.json')      # the packs of the added regions are stored small
print({k:(v.dtype.name,v.shape) for k,v in bufs.items()}); print('size',os.path.getsize(OUT+'city.pack.json')/1e6,'MB; meta',len(json.dumps(meta))/1e3,'kB')
