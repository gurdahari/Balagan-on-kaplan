"""draw the JSON as a clean street plan (no photo) to see holes and nonsense"""
import json,sys,math
from PIL import Image,ImageDraw,ImageFont
f,x0,y0,x1,y1,out=sys.argv[1],*map(float,sys.argv[2:6]),sys.argv[6]; W=int(sys.argv[7]) if len(sys.argv)>7 else 1600
J=json.load(open(f)); k=W/(x1-x0); H=int((y1-y0)*k); S=2; k*=S
im=Image.new('RGB',(W*S,H*S),(236,232,222)); d=ImageDraw.Draw(im)
T=lambda P:[((p[0]-x0)*k,(y1-p[1])*k) for p in P]
def poly(r,h,c):
    d.polygon(T(r),fill=c)
C=dict(grass=(150,200,110),planted=(90,160,80),paved=(205,200,190),stone=(222,208,178),concrete=(190,190,190),cycle=(96,170,130),metal=(130,120,150),soil=(190,150,110),gravel=(214,200,150),cobble=(170,150,140),water=(120,170,220),wood=(180,140,90),rubber=(200,110,90))
d.polygon(T(J['region']),fill=(214,210,204))
# holes: draw the road, then what lies on the islands on top of it
from shapely.geometry import Polygon
for o in J['road']:
    m=Image.new('L',im.size,0); md=ImageDraw.Draw(m); md.polygon(T(o['r']),fill=255)
    for h in o.get('h',[]): md.polygon(T(h),fill=0)
    im.paste((92,96,104),mask=m)
for o in J['area']:
    m=Image.new('L',im.size,0); md=ImageDraw.Draw(m); md.polygon(T(o['r']),fill=255)
    for h in o.get('h',[]): md.polygon(T(h),fill=0)
    im.paste(C.get(o['k'],(255,0,255)),mask=m)
d=ImageDraw.Draw(im)
for o in J['low']:
    d.polygon(T(o['r']),fill={'open':(60,60,90),'ramp':(80,70,110)}.get(o['k']),outline=(255,120,0)) if o['k']!='covered' else d.line(T(o['r']+o['r'][:1]),fill=(255,120,0),width=2)
for o in J['lowroad']: 
    if any(Polygon(l['r']).intersects(Polygon(o['r'])) and l['k']!='covered' for l in J['low']): pass
for o in J['bay']: d.line(T(o['r']+o['r'][:1]),fill=(240,180,240),width=3)
for o in J['paint']: d.polygon(T(o['r']),fill={'cycle':(70,150,110),'hatch':(150,150,150),'white':(245,245,245)}[o['k']])
sk={o['i'] for o in J['xwr']}
def zebra(P,bar,a,b):
    pass
for i,(x,y,t,L,w) in enumerate(J['xw']):
    if i in sk: continue
    c,s=math.cos(math.radians(t)),math.sin(math.radians(t)); n=max(1,int(L/1.0))
    for j in range(n):
        u=-L/2+(j+.25)*L/n; q=[(u,-w/2),(u+.5*L/n,-w/2),(u+.5*L/n,w/2),(u,w/2)]; d.polygon(T([(x+a*c-b*s,y+a*s+b*c) for a,b in q]),fill=(245,245,245))
from shapely.geometry import box
from shapely import affinity
for o in J['xwr']:
    p=Polygon(o['r']).buffer(0); cx,cy=p.centroid.coords[0]; 
    for j in range(-30,31):
        b=affinity.rotate(box(-30,j*1.0-.25,30,j*1.0+.25),o['bar'],origin=(0,0)); b=affinity.translate(b,cx,cy).intersection(p)
        for g in getattr(b,'geoms',[b]):
            if g.geom_type=='Polygon' and g.area>.05: d.polygon(T(g.exterior.coords),fill=(245,245,245))
for l in J['line']:
    c=(250,210,60) if l['k']=='yellow' else (255,255,255); P=T(l['p']); w={'stop':.4}.get(l['k'],.14)*k
    if l['k']=='dash' or l.get('dash'):
        on=True; acc=0
        for a,b in zip(P[:-1],P[1:]):
            n=max(1,int(math.dist(a,b)/3))
            for i in range(n):
                if int(acc/(2.0*k))%2==0: d.line([(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n),(a[0]+(b[0]-a[0])*(i+1)/n,a[1]+(b[1]-a[1])*(i+1)/n)],fill=c,width=max(2,int(w)))
                acc+=math.dist(a,b)/n
    else: d.line(P,fill=c,width=max(2,int(w)))
for l in J['lane']:
    P=T(l['p']); d.line(P,fill=(255,150,40) if l['bus'] else (90,170,255),width=2)
for a in J['arrow']:
    x,y=T([a])[0]; t=math.radians(a[2]); L=1.6*k/1; d.line([(x-L*math.cos(t),y+L*math.sin(t)),(x+L*math.cos(t),y-L*math.sin(t))],fill=(255,255,255),width=3); d.text((x+4,y),a[3],fill=(255,255,0))
WC=dict(parapet=(200,60,30),barrier=(255,120,0),fence=(160,60,160),hoarding=(120,60,30),security=(255,0,0),retaining=(200,100,60),wall=(100,0,0),low=(120,120,60),railing=(60,60,200))
for w in J['wall']: d.line(T(w['p']),fill=WC.get(w['k'],(0,0,0)),width=4)
for r in J['roof']: d.line(T(r['r']+r['r'][:1]),fill=(200,0,200),width=2)
for o in J['obj']:
    x,y=T([o])[0]; c={'palm':(0,120,0),'tree':(0,150,0),'bush':(60,140,60)}.get(o[3],(200,0,80)); d.ellipse([x-5,y-5,x+5,y+5],fill=c); 
    if o[3] not in('tree','bush','palm','bollard'): d.text((x+6,y-5),o[3],fill=(120,0,60))
im=im.resize((W,H),Image.LANCZOS); im.save(out,quality=88); print(im.size)
