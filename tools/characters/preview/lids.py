"""lids.py <out> ids… : raw faces with source textures before / after relax_lids"""
from pv_common import *
import avatar_prep as AP, avatar_labels as AL, avatar_mesh as A
from avs import pose
ims=[]
def face(m,ang,w=420,h=260,fov=8.5):
    k=np.array(m['kinds'])[m['lab']]; keep=(k!='D')&~m['drop']; s=A.split(m,keep); mats=m['mats']; n=len(mats); tex=np.zeros((1024,1024*n,4),np.uint8)
    for i,mn in enumerate(mats):
        if mn in m['maps']: tex[:,i*1024:(i+1)*1024]=np.array(Image.fromarray(m['maps'][mn]).convert('RGBA').resize((1024,1024),Image.LANCZOS))
    uv=s['uv'].copy(); uv[:,1]=1-uv[:,1]; uv=np.clip(uv,0.0005,0.9995); uv[:,0]=(uv[:,0]+s['mat'])/n; i,wt=A.top_weights(m['G'][s['vid']]); b=P.Body(s['v'],s['n'],uv,s['ix'],i.astype(int),wt/255.,m['rig'],tex)
    r,p=pose('idle_neutral_1',b.rig.sex,0,b.rig.scale); wp,_=K.fk(b.rig.T,r[None],p[None]); e=np.array([m['isl'][q]['c'] for q in m['eyes']]).mean(0)-m['rig'].wp[6]; at=wp[0,6]+e+[0,-.005,0]; t=np.radians(ang); cam=P.Cam(at+np.array([np.sin(t),.03,np.cos(t)])*1.1,at,fov); im=P.Img(w,h); b.draw(im,cam,r,p,mode=6); return im
for a in sys.argv[2:]:
    AL.LIDS[a]=0.; m0=AP.prepare(a,W+'rawav'); del AL.LIDS[a]; m1=AP.prepare(a,W+'rawav'); ims+=[face(m0,8).pil(a+' source'),face(m1,8).pil('relaxed'),face(m0,40).pil(''),face(m1,40).pil('relaxed')]
P.sheet(ims,4,W+f'sheets/{sys.argv[1]}.png')
