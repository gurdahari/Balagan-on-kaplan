"""l2.py <dir>/ <id> <lod> <y> [angles] [fov]: textured view and the same with connected pieces coloured (and part ids listed)"""
from pv_common import *
from avs import pose
import pack, avatar_lod as L, colorsys
d,a,l=sys.argv[1:4]; y=float(sys.argv[4]) if len(sys.argv)>4 else 1.0; angs=[float(x) for x in (sys.argv[5] if len(sys.argv)>5 else '0,40').split(',')]; fov=float(sys.argv[6]) if len(sys.argv)>6 else 26; clip=sys.argv[7] if len(sys.argv)>7 else 'walk_neutral_1'
b=P.body_from_pack(W+d+f'av_{a}.pack.json',W+d+f'av_{a}.webp',int(l)); m,bf=pack.read_pack(W+d+f'av_{a}.pack.json'); pt=bf['pt'+l]; ims=[]
_,w=np.unique(np.round(b.v*2000).astype(int),axis=0,return_inverse=True); c=L.parts(b.ix,w.reshape(-1)); nms=['skin','top','bottom','headw','hair','shoes','acc']
u=list(np.unique(c)); cols={}
for i,q in enumerate(sorted(u,key=lambda q:-(c==q).sum())):
    cols[q]=tuple(int(255*x) for x in colorsys.hsv_to_rgb((i*.381)%1,.55+.4*(i%2),1-.25*(i%3))); s=c==q; p=b.v[b.ix[s]].reshape(-1,3); print(i,'tris',s.sum(),'part',[nms[k] for k in np.unique(pt[b.ix[s]])],'c',np.round(p.mean(0),2),'size',np.round(np.ptp(p,axis=0),2),'rgb',cols[q])
r,p=pose(clip,b.rig.sex,.25,b.rig.scale); P0,N0=b.posed(r[None],p[None]); P0,N0=P0[0],N0[0]
for an in angs:
    t=np.radians(an); at=np.array([0,y,0]); e=at+np.array([np.sin(t),.06,np.cos(t)])*2.4; cam=P.Cam(e,at,fov); im=P.Img(700,700); b.draw(im,cam,r,p,mode=6); ims.append(im.pil(f'{a} L{l} {an}'))
    im=P.Img(700,700)
    for q in u:
        t_=np.full((2,2,4),255,np.uint8); t_[...,:3]=cols[q]; im.mesh(cam,P0,N0,b.ix[c==q],np.zeros((len(P0),2))+.5,t_,mode=6)
    ims.append(im.pil())
P.sheet(ims,len(ims),W+'sheets/l2.png')
