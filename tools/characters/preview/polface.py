from pv_common import *
import avatar_prep as AP
m=AP.prepare('police_female_01',W+'rawav'); k=np.array(m['kinds'])[m['lab']]; col={}; rng=np.random.default_rng(3); ims=[]
def view(sel,ang,fov=16,label='',dist=1.0,texd=False):
    t=np.where(sel)[0]; im=P.Img(480,480); a=np.radians(ang); at=np.array([0,1.69,.06]); e=at+np.array([np.sin(a),.05,np.cos(a)])*dist; cam=P.Cam(e,at,fov)
    v=m['v'][m['tri'][t]].reshape(-1,3); n=m['nrm'][t].reshape(-1,3); ix=np.arange(len(v)).reshape(-1,3)
    if texd:
        for mt in set(m['mat'][t]):
            q=m['mat'][t]==mt; tx=m['maps'][m['mats'][mt]]; tx=np.dstack([tx[...,:3],np.full(tx.shape[:2],255,np.uint8)]); uv=m['uv'][t].reshape(-1,2).copy(); uv[:,1]=1-uv[:,1]; im.mesh(cam,v,n,ix[q],uv,np.ascontiguousarray(tx),mode=4)
    else:
        for l in set(m['lab'][t]):
            c=col.setdefault(l,(rng.integers(60,255,3))); q=m['lab'][t]==l; tx=np.full((2,2,4),255,np.uint8); tx[...,:3]=c; im.mesh(cam,v,n,ix[q],np.zeros((len(v),2))+.5,tx,mode=4)
    return im.pil(label)
hd=np.isin(m['lab'],range(58,65)); al=k!='D'
ims=[view(al,0,label='all textured',texd=True),view(hd,0,label='head material',texd=True),view(hd,0,label='islands'),view(np.isin(m['lab'],[59,60,61,62]),0,label='59-62'),view(np.isin(m['lab'],[63,64]),0,label='63,64'),view(m['lab']==58,0,label='58',texd=True)]
P.sheet(ims,3,W+'sheets/polface.png')
