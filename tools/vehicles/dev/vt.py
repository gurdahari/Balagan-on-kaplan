"""vertices, triangles and bytes per type from the build folder (sharing not counted)"""
import sys; sys.path.insert(0,'/home/user/balagan/tools/vehicles')
from build_vehicle import load; import numpy as np, glob, os
tot=0
for p in sorted(glob.glob('build/*')):
    n=os.path.basename(p).split('.')[0]
    try: d=load(n)
    except Exception as e: print(n,e); continue
    V=T=0; dup=0
    for k,(P,N,U,M,t) in d['meshes'].items():
        V+=len(P); T+=len(t)
        q=np.c_[np.round(P*1000),np.round(N*127),M]; dup+=len(q)-len(np.unique(q,axis=0))
    print(f'{n:12s} V {V:6d} T {T:6d} V/T {V/T:.2f} dup(pos,n,m) {dup:5d}  {(14*V+6*T)*1.333/1e6:.3f} MB')
