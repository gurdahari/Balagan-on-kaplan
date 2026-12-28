from pv_common import *
import pack
from avs import pose
d=sys.argv[1]; out=sys.argv[2]
m,b=pack.read_pack(d+'hero.pack.json'); H=[]
for l in range(len(m['lods'])):
    B=P.body_from_pack(d+'hero.pack.json',d+'hero_c.webp',l); t=b[f'tg{l}'].astype(np.float32); t[:,:3]/=np.linalg.norm(t[:,:3],axis=1,keepdims=True)+1e-9; t[:,3]=np.sign(t[:,3]); B.tan0=t; H.append(B)
nm=np.ascontiguousarray(np.array(Image.open(d+'hero_n.webp').convert('RGB')))
def draw(im,cam,B,r,p,nmap=True):
    pp,n=K.skin(B.v,B.n,B.wi,B.wv,B.rig,r[None],p[None]); t=K.skin(B.v,B.tan0[:,:3],B.wi,B.wv,B.rig,r[None],p[None])[1][0]; tan=np.c_[t,B.tan0[:,3]].astype(np.float32)
    im.mesh(cam,pp[0],n[0],B.ix,B.uv,B.tex,nmap=nm if nmap else None,tan=tan if nmap else None,light=LIGHT)
LIGHT=(0.7,0.55,0.35)
def shot(B,clip,f,ang,at,dist,fov,w,h,label,nmap=True,up=.1,head=False):
    r,p=pose(clip,'m',f,B.rig.scale); t=np.radians(ang); 
    if head: wp,_=K.fk(B.rig.T,r[None],p[None]); at=wp[0,6]+np.array(head)
    e=np.array([np.sin(t),up,np.cos(t)])*dist; cam=P.Cam(np.array(at)+e,at,fov); im=P.Img(w,h); im.ground(cam,1.5,.5); draw(im,cam,B,r,p,nmap); return im.pil(label)
if __name__=='__main__':
    ims=[shot(H[0],'idle_neutral_1',0,25,(0,.92,0),4.4,25,400,800,'LOD0 normal map'),shot(H[0],'idle_neutral_1',0,25,(0,.92,0),4.4,25,400,800,'LOD0 without',False),shot(H[0],'walk_neutral_1',.3,205,(0,.92,0),4.4,25,400,800,'LOD0 back'),shot(H[1],'walk_neutral_1',.3,25,(0,.92,0),4.4,25,400,800,'LOD1')]
    P.sheet(ims,4,W+f'sheets/{out}_body.png')
    ims=[shot(H[0],'idle_neutral_1',0,a,None,.95,20,560,640,f'{a}',nm_,.03,[0,.075,.02]) for a,nm_ in ((5,True),(5,False),(50,True))]+[shot(H[1],'idle_neutral_1',0,30,None,.95,20,560,640,'LOD1',True,.03,[0,.075,.02])]
    P.sheet(ims,4,W+f'sheets/{out}_face.png')
