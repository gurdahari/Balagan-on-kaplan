"""what is near a point: findv.py NAME x y z r"""
import sys; sys.path.insert(0,'/home/user/balagan/tools/vehicles')
from build_vehicle import load; import numpy as np
n=sys.argv[1]; c=np.array(list(map(float,sys.argv[2:5]))); r=float(sys.argv[5])
for k,(P,N,U,M,T) in load(n)['meshes'].items():
    if k.startswith(('lod','wheel')): continue
    i=np.flatnonzero(np.linalg.norm(P-c,axis=1)<r)
    for m in np.unique(M[i]): j=i[M[i]==m]; print(k,'mat',m,'n',len(j),P[j].min(0).round(3),P[j].max(0).round(3))
