from pv_common import *
ids=sys.argv[2:]; ims=[]
rot=np.zeros((23,4));
for a in ids:
    b=raw_body(a,size=2048); r=b.rig; rot=r.R; pos=np.zeros(3); hd=r.wp[6]
    for (ex,ey) in ((0,1),(.8,.75),(-1,.1)):
        im=P.Img(420,480); e=np.array([ex,0,ey],float); e/=np.linalg.norm(e); cam=P.Cam(hd+[0,.08,.03]+e*1.0,hd+[0,.07,.03],18); b.draw(im,cam,rot,pos); ims.append(im.pil(a))
P.sheet(ims,6,W+'sheets/'+sys.argv[1]+'.png')
