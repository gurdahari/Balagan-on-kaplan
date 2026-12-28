"""driver fit from the packed data: 1.78 m person, hip point given by seats[0]"""
import sys, numpy as np; sys.path.insert(0,'/home/user/balagan/tools'); from pack import read_pack
meta,b=read_pack('/home/user/balagan/game/assets/vehicles/vehicles.pack.json')
for t,T in meta['types'].items():
    if not T.get('steering'): continue
    s=T['seats'][0]; w=T['steering']; H=np.array([s['x'],s['y'],s['z']]); W=np.array([w['x'],w['y'],w['z']])
    V=[]
    for k,r in T['meshes'].items():
        if k.startswith(('wheel','lod')): continue
        P=b['p'][r['v0']:r['v0']+r['v']]/1000.; I=b['ix'][r['i0']:r['i0']+r['i']].reshape(-1,3); V.append(P[I])
    V=np.concatenate(V); c=np.radians(14); head=H+[0,.80*np.cos(c)+.0,-.80*np.sin(c)]             # crown of the head above the hip, back reclined 14 deg
    def up(o):                                                              # first surface above point o
        a,e1,e2=V[:,0],V[:,1]-V[:,0],V[:,2]-V[:,0]; d=np.array([0,1.,0]); h=np.cross(d,e2); q=(e1*h).sum(1); ok=np.abs(q)>1e-12; f=np.where(ok,1/np.where(ok,q,1),0); s_=o-a; u=f*(s_*h).sum(1); r=np.cross(s_,e1); v=f*(r@d); tt=f*(e2*r).sum(1); m=ok&(u>=0)&(v>=0)&(u+v<=1)&(tt>1e-4); return tt[m].min() if m.any() else np.inf
    sh=H+[0,.52*np.cos(c),-.52*np.sin(c)]; eye=H+[0,.69*np.cos(c),-.69*np.sin(c)+.07]
    print(f"{t:8s} hip {H.round(3)} wheel {W.round(3)} dz {W[2]-H[2]:.3f} dy {W[1]-H[1]:.3f} hand reach from shoulder {np.linalg.norm(W-[0,0,.0]-sh):.3f} (arm .60) head room above crown {up(head):.3f}")
