"""pks.py <pack dir> <avatar dir> <avatar id> <out> <first> <count> [n] [angle]: every authored clip from the finished pack on a finished avatar"""
from pv_common import *
from check_clips import Pack
import types, au
pd,ad,aid,out,i0,cnt=sys.argv[1:7]; n=int(sys.argv[7]) if len(sys.argv)>7 else 5; ang=float(sys.argv[8]) if len(sys.argv)>8 else 35
pk=Pack(pd+'/clips.pack.json'); b=P.body_from_pack(W+ad+f'/av_{aid}.pack.json',W+ad+f'/av_{aid}.webp',int(os.environ.get('LOD',0))); sex=b.rig.sex
names=[]
for c in pk.clips:
    if c['name'] not in names and any(x['name']==c['name'] and x['sex']=='a' for x in pk.clips): names.append(c['name'])
if os.environ.get('NAMES'): names=os.environ['NAMES'].split(',')
s=types.SimpleNamespace(rig=b.rig,body=b); ims=[]
for nm in names[int(i0):int(i0)+int(cnt)]:
    c=pk.get(nm,sex); r,p=pk.data(c,K.HEIGHT[sex]); r=K.qnorm(r); F=len(r); mv=np.array(c.get('move',(0,0,0)),float); o=dict(meta=c)
    for k in range(n):
        f=(F-1)*k/(n-1) if not c['loop'] else (F-1)*k/n; q,t=K.sample(r,p,np.array([f])); off=mv*f/(F-1); t2=t[0]; a=np.radians(ang); at=np.array([0,.9,0])+off*[1,0,1]; cam=P.Cam(at+[5*np.sin(a),.5,5*np.cos(a)],at,25); im=P.Img(150,196,ss=2); im.ground(cam,2.4,.5)
        if c.get('prop'):
            s2=types.SimpleNamespace(rig=types.SimpleNamespace(T=b.rig.T,R=b.rig.R)); g=im.rod; mo=off; im.rod=lambda cm,x,y,rad,col,g=g,mo=mo: g(cm,np.asarray(x)+mo,np.asarray(y)+mo,rad,col); au.draw_prop_meta(im,cam,s2,o,q[0],t2); im.rod=g
        b.draw(im,cam,q[0],t2,off); ims.append(im.pil(f"{c['sex']} {nm}" if k==0 else f"{f/c['fps']:.2f}"))
P.sheet(ims,int(os.environ.get('COLS',n*2)),W+f'sheets/{out}.png'); print(len(names),names[int(i0):int(i0)+int(cnt)])
