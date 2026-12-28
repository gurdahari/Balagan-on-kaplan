import sys, os, glob, numpy as np
sys.path.insert(0,'/home/user/balagan/tools/characters'); sys.path.insert(0,'/home/user/balagan/tools')
import rig as K, preview as P, avatar_mesh as A
from PIL import Image
W='/tmp/claude-0/s/565722510795/scratchpad/chars/'
def raw_body(aid, style='relaxed', size=1024, force=False):
    cache=W+f'cache_{aid}_{style}_{size}.npz'
    if os.path.exists(cache) and not force:
        z=np.load(cache, allow_pickle=True); r=K.Rig(z['T'],z['R'],str(z['sex'])); b=P.Body(z['v'],z['n'],z['uv'],z['ix'],z['wi'],z['wv'],r,z['tex']); b.grip=z['grip'].item(); return b
    m=A.load(W+f'rawav/{aid}.npz',style); s=A.split(m)
    mats=m['mats']; n=len(mats); tex=np.zeros((size,size*n,4),np.uint8)
    for i,mn in enumerate(mats):
        base=mn.split('_',1); f=glob.glob(m['folder']+f'/Textures/{base[0]}_{base[1]}*color*.tga'.replace('opacity*','opacity_'))
        if not f: f=glob.glob(m['folder']+f'/Textures/{base[0]}_{base[1]}*.tga')
        f=[x for x in f if 'normal' not in x]
        if f: tex[:,i*size:(i+1)*size]=np.array(Image.open(f[0]).convert('RGBA').resize((size,size),Image.LANCZOS))
        else: print('no texture for',mn)
    uv=s['uv'].copy(); uv[:,1]=1-uv[:,1]; uv=np.clip(uv,0.0005,0.9995); uv[:,0]=(uv[:,0]+s['mat'])/n
    i,w=A.top_weights(m['G'][s['vid']]); w=w/255.
    b=P.Body(s['v'],s['n'],uv,s['ix'],i.astype(int),w,m['rig'],tex); b.grip=m['grip']
    np.savez(cache,v=b.v,n=b.n,uv=b.uv,ix=b.ix,wi=b.wi,wv=b.wv,T=b.rig.T,R=b.rig.R,sex=b.rig.sex,tex=tex,grip=np.array(m['grip'],dtype=object))
    return b
