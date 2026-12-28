"""stride phase of the locomotion clips: heel strike / toe off of both feet as a fraction of the loop, step width, pelvis height, foot z range"""
import sys, numpy as np; sys.path.insert(0,'/home/user/balagan/tools/characters'); sys.path.insert(0,'/home/user/balagan/tools')
import rig as K, check_clips as CC
from build_clips import light_body
P=CC.Pack('/home/user/balagan/game/assets/chars/clips.pack.json'); body={x:light_body('rawav',x,6) for x in 'mf'}
for n in sys.argv[1:]:
  for sex in 'mf':
    c=P.get(n,sex)
    if c['sex'] not in (sex,'a'): continue
    r,p=P.data(c,K.HEIGHT[sex]); g=body[sex].rig; wp,wq=K.fk(g.T,K.qnorm(r),p); F=c['frames']-1; out=[]
    for S in 'LR':
        an,to=wp[:-1,K.BI['foot'+S]],wp[:-1,K.BI['toe'+S]]; h=np.minimum(an[:,1]-g.wp[K.BI['foot'+S]][1],to[:,1]-g.wp[K.BI['toe'+S]][1]); vz=np.gradient(np.r_[to[-1:,2],to[:,2],to[:1,2]])[1:-1]*c['fps']
        dn=(vz<-.35*max(c['speed'],.3)); i=np.flatnonzero(dn&~np.roll(dn,1)); j=np.flatnonzero(~dn&np.roll(dn,1)); zmax=an[:,2].argmax()/F; zmin=an[:,2].argmin()/F
        out.append(f"{S}: down {[round(k/F,2) for k in i]} up {[round(k/F,2) for k in j]} ankle z max@{zmax:.2f}={an[:,2].max():+.2f} min@{zmin:.2f}={an[:,2].min():+.2f} x {an[:,0].mean():+.3f} lift {an[:,1].max()-an[:,1].min():.2f}")
    py=wp[:-1,1]; print(f"{sex} {n:16s} T {F/c['fps']:.3f} v {c['speed']:.2f} | "+' | '.join(out)+f" | pelvis y {py[:,1].min():.3f}..{py[:,1].max():.3f} low@{py[:,1].argmin()/F:.2f} x {py[:,0].min():+.3f}@{py[:,0].argmin()/F:.2f} {py[:,0].max():+.3f}@{py[:,0].argmax()/F:.2f}")
