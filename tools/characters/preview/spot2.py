"""spot2.py <dir>/ <out> id:x,y,z:azimuth:elevation:fov:lod[:clip:f] …: close-ups with free elevation"""
from pv_common import *
from avs import pose
d,out=sys.argv[1:3]; ims=[]
for s in sys.argv[3:]:
    q=s.split(':'); a,at,az,el,fov,l=q[:6]; clip,f=(q[6],float(q[7])) if len(q)>7 else ('idle_neutral_1',0); at=np.array([float(x) for x in at.split(',')]); b=P.body_from_pack(W+d+f'av_{a}.pack.json',W+d+f'av_{a}.webp',int(l)); t,e=np.radians(float(az)),np.radians(float(el)); eye=at+np.array([np.sin(t)*np.cos(e),np.sin(e),np.cos(t)*np.cos(e)])*2.2; cam=P.Cam(eye,at,float(fov)); im=P.Img(480,480); r,p=pose(clip,b.rig.sex,f,b.rig.scale); b.draw(im,cam,r,p,mode=6); ims.append(im.pil(f'{a} {az} {el} L{l}'))
P.sheet(ims,int(os.environ.get('COLS',4)),W+f'sheets/{out}.png')
