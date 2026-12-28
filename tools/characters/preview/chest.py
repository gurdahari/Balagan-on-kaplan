from pv_common import *
from avs import pose
a=sys.argv[1]; d=sys.argv[2]; at=np.array([float(x) for x in sys.argv[3].split(',')]); ims=[]
for l in (0,1):
    b=P.body_from_pack(W+d+f'av_{a}.pack.json',W+d+f'av_{a}.webp',l)
    for ang in [float(x) for x in sys.argv[4].split(',')]:
        t=np.radians(ang); e=at+np.array([np.sin(t),.05,np.cos(t)])*1.6; cam=P.Cam(e,at,float(sys.argv[5]) if len(sys.argv)>5 else 16); im=P.Img(640,640); r,p=pose('idle_neutral_1',b.rig.sex,0,b.rig.scale); b.draw(im,cam,r,p,mode=6); ims.append(im.pil(f'L{l} {ang}'))
P.sheet(ims,len(ims)//2,W+'sheets/chest.png')
