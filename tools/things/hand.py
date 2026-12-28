"""Cuts the hero's right hand out of the character pack and turns it into item space (previews only)."""
import sys, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/..'); sys.path.insert(0, H + '/../characters')
from pack import read_pack
import rig as K
m,b=read_pack(H + '/../../game/assets/chars/hero.pack.json')
r=K.Rig(m['restT'],m['restR'],'m'); B=K.BI; g=m['grip']['R']; q=r.wq[B['handR']]; p0=r.wp[B['handR']]
p=K.qrot(q,np.array(g['p']))+p0; y=K.qrot(q,np.array(g['axis'])); f=K.qrot(q,np.array([1.,0,0])); y/=np.linalg.norm(y); z=f-y*(f@y); z/=np.linalg.norm(z); x=np.cross(y,z); M=np.stack([x,y,z])
V=b['p0']/1000.; N=b['n0'].astype(float); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; J=b['ji0'].astype(int); W=b['jw0']/255.
w=((J==B['handR'])*W).sum(1); wf=((J==B['foreR'])*W).sum(1); T=b['ix0'].reshape(-1,3).astype(int)
X=(V-p)@M.T; Nn=N@M.T; keep=(w+wf)[T].min(1)>.5; T=T[keep]; u=np.unique(T); r2=np.full(len(V),-1); r2[u]=np.arange(len(u))
h=(w>.5); print('grip r ~', 'hand verts', h.sum()); H=X[h]; print('bounds hand', H.min(0).round(3), H.max(0).round(3))
# free radius around the Y axis at several heights
for yy in (-.03,-.015,0,.015,.03):
    s=H[np.abs(H[:,1]-yy)<.009]; d=np.hypot(s[:,0],s[:,2]); a=np.degrees(np.arctan2(s[:,0],s[:,2])); print('y',yy,'min radius per sector', {int(k*45-180): round(float(d[(a>=k*45-180)&(a<k*45-135)].min()),4) if ((a>=k*45-180)&(a<k*45-135)).any() else None for k in range(8)})
np.savez(os.environ.get('BALAGAN_THINGS_WORK', '/tmp/claude-0/s/565722510795/scratchpad/things') + '/handR.npz',P=X[u],N=Nn[u],T=r2[T]); print(len(u),len(T))
