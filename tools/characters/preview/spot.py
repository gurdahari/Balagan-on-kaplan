"""spot.py <dir>/ <out> id:x,y,z:angle:fov …: close-ups at the first level in the idle pose"""
from pv_common import *
from avs import pose
d,out=sys.argv[1:3]; ims=[]
for s in sys.argv[3:]:
    a,at,ang,fov=s.split(':')[:4]; l=int(s.split(':')[4]) if s.count(':')>3 else 0; at=np.array([float(x) for x in at.split(',')]); b=P.body_from_pack(W+d+f'av_{a}.pack.json',W+d+f'av_{a}.webp',l); t=np.radians(float(ang)); e=at+np.array([np.sin(t),.05,np.cos(t)])*1.6; cam=P.Cam(e,at,float(fov)); im=P.Img(480,480); r,p=pose('idle_neutral_1',b.rig.sex,0,b.rig.scale); b.draw(im,cam,r,p,mode=6); ims.append(im.pil(f'{a} {ang}'))
P.sheet(ims,int(os.environ.get('COLS',4)),W+f'sheets/{out}.png')
