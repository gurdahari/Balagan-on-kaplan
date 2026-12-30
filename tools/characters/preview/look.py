"""look.py names out [n=8] [ang=35,..] [sex=m] [at=x,y,z] [fov=26] [dist=5] [cy=.45] [w=150] [h=190] [item=pistol] [item2=mag_pistol] [t=a:b] [on=walk_fast] [size=256] [cols=..]
solves authored clips and draws strips; the thing in the hand is the real mesh of things.pack.json, fastened exactly as the game does it; on=<clip in the pack> puts the clip as `upper` layer on it"""
from au import *
from pack import read_pack
OUT='/tmp/claude-0/s/565722510795/scratchpad/chars/sheets/'
_T={}
def thing(name, lod=0):
    if name in _T: return _T[name]
    if '_' not in _T: _T['_']=read_pack('/home/user/balagan/game/assets/things/things.pack.json')
    m,b=_T['_']; L=m['items'][name]['lod'][lod]; ix=b['ix'][L['i0']:L['i0']+L['ni']].reshape(-1,3).astype(int)+L['v0']; p=b['p'].astype(float)*m['unit']; n=b['n'].astype(float); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    T=len(ix); k=int(np.ceil(np.sqrt(T))); tex=np.full((k,k,4),255,np.uint8); c=b['c'][ix].mean(1); tex.reshape(-1,4)[:T,:3]=np.clip(c*1.3+18,0,255); uv=np.repeat(np.stack([(np.arange(T)%k+.5)/k,(np.arange(T)//k+.5)/k],1),3,0)
    _T[name]=(p[ix.ravel()],n[ix.ravel()],np.arange(3*T).reshape(-1,3),uv,tex); return _T[name]
def attach_frame(grip,S,Wp,Wq):
    """hand frame of bodies.js: position, matrix [x y z]"""
    y=np.array(grip[S]['axis'],float); y/=np.linalg.norm(y); z=np.array([1.,0,0]); z=z-(z@y)*y; z/=np.linalg.norm(z); x=np.cross(y,z); j=K.BI['hand'+S]; q=Wq[0,j]; p=Wp[0,j]+K.qrot(q,np.array(grip[S]['p'],float)); return p,np.stack([K.qrot(q,v) for v in (x,y,z)],-1)
def draw_thing(im,cam,name,p,R):
    v,n,ix,uv,tex=thing(name); im.mesh(cam,(v@R.T+p),n@R.T,ix,uv,tex,mode=0)
def layered(base,o,w=None):
    """the upper-body layer as anim.js mixes it"""
    M=dict(spine=.35,spine1=.7,spine2=1,neck=1,head=1,clavL=1,armL=1,foreL=1,handL=1,clavR=1,armR=1,foreR=1,handR=1); m=np.array([M.get(b,0) for b in K.BONES]); r=K.slerp(base[0],o[0],np.broadcast_to(m,base[0].shape[:2])); return r,base[1]
if __name__=='__main__':
    names=sys.argv[1].split(','); out=sys.argv[2]; A_=dict(a.split('=',1) for a in sys.argv[3:]); n=int(A_.get('n',8)); angs=[float(x) for x in A_.get('ang','35').split(',')]; sexes=A_.get('sex','m'); at=np.array([float(x) for x in A_.get('at','0,.9,0').split(',')]); fov=float(A_.get('fov',26)); dist=float(A_.get('dist',5)); cy=float(A_.get('cy',.45)); w=int(A_.get('w',150)); h=int(A_.get('h',190)); ims=[]
    for sex in sexes:
        s=solver(sex); b=raw_body({'m':'male_adult_17','f':'female_adult_01'}[sex],size=int(A_.get('size',256))); gm=np.load(W+'rawav/male_adult_17.npz',allow_pickle=True) if 0 else None
        for q in names:
            c=AU.REG[q](); o=s.solve(c); o['rot']=pose.share_twist(o['rot'],s.rig); F=len(o['rot']); T0,T1=[float(x) for x in A_['t'].split(':')] if 't' in A_ else (0,(F-1)/o['fps']); fr=np.linspace(T0,T1,n)*o['fps']; r,p=K.sample(o['rot'],o['pos'],fr); it=A_.get('item') or (c.prop or {}).get('item'); it2=A_.get('item2') or (c.prop or {}).get('item2')
            if 'turn' in o['meta']:
                q_=K.euler(0*fr,np.interp(fr/o['fps'],*np.array(o['meta']['turn'],float).T),0*fr); r=r.copy(); r[:,1]=K.qmul(q_,r[:,1]); p=K.qrot(q_,p+s.rig.wp[1])-s.rig.wp[1]
            mt=None
            if 'mate' in A_:
                m2=AU.REG[o['meta']['mate']](); s2=solver(A_['mate']); o2=s2.solve(m2); r2,p2=K.sample(pose.share_twist(o2['rot'],s2.rig),o2['pos'],np.minimum(fr/o['fps'],1e9)*o2['fps']%(len(o2['rot'])-.999)); x_,z_,d_=o['meta']['at']; q_=K.euler(0.,float(d_),0.); r2=r2.copy(); r2[:,1]=K.qmul(np.broadcast_to(q_,r2[:,1].shape),r2[:,1]); p2=K.qrot(np.broadcast_to(q_,r2[:,1].shape),p2+s2.rig.wp[1])-s2.rig.wp[1]+np.array([x_,0,z_]); b2=raw_body({'m':'male_adult_03','f':'female_adult_01'}[A_['mate']],size=256); mt=(b2,r2,p2)
            for a in angs:
                for k in range(n):
                    x=np.radians(a); cam=P.Cam(at+[dist*np.sin(x),cy,dist*np.cos(x)],at,fov); im=P.Img(w,h,ss=2); im.ground(cam,2.0,.5); Wp,Wq=K.fk(s.rig.T,r[k][None],p[k][None])
                    if it: q0,R0=attach_frame(b.grip,'R',Wp,Wq); t_=fr[k]/o['fps']; g=o['meta'].get('gun'); draw_thing(im,cam,it,q0,R0) if g is None or g[0]<=t_<=g[1] else 0
                    elif o['meta'].get('prop') or o['meta'].get('props'): draw_prop_meta(im,cam,s,o,r[k],p[k])
                    if it2:
                        t_=fr[k]/o['fps']; g=o['meta'].get('left'); q0,R0=attach_frame(b.grip,'L',Wp,Wq); draw_thing(im,cam,it2,q0,R0) if g is None or g[0]<=t_<=g[1] else 0
                    if hasattr(c,'props'): c.props(im,cam,s,b.rig,r[k],p[k],np.zeros(3),fr[k]/o['fps'])
                    mv=np.array(o['meta'].get('move',(0,0,0)),float)*fr[k]/(F-1); b.draw(im,cam,r[k],p[k],mv); (mt[0].draw(im,cam,mt[1][k],mt[2][k],np.zeros(3)) if mt else 0); ims.append(im.pil(f"{sex}_{q}" if k==0 else f"{fr[k]/o['fps']:.2f}"))
    P.sheet(ims,int(A_.get('cols',n)),OUT+out+'.png')
