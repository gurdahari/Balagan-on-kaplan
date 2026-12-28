import sys; sys.path.insert(0,'/home/user/balagan/tools/vehicles')
import numpy as np; from build_vehicle import load
N=['paint','paint2','dark','chrome','rubber','head','tail','ind','sred','sblue','inter','decal','metal','seat','white','glass']
for t in sys.argv[1:]:
    for k,(P,_,U,M,T) in load(t)['meshes'].items():
        if len(T)>600: c=np.bincount(M[T[:,0]],minlength=16); print(t,k,len(T),{N[i]:int(v) for i,v in enumerate(c) if v})
