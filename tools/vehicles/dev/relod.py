"""re-bake only the occlusion of the LODs that are already built"""
import sys, pickle, os; sys.path.insert(0,'/home/user/balagan/tools/vehicles')
import bpy, numpy as np
from build_vehicle import load, BLD
from geom import *
import finish
for t in sys.argv[1:]:
    d=load(t); P,N,U,M,T=d['meshes']['lod']; m=Mesh(); m.add(P,N,T,M,U.copy()); finish.bake_ao({'lod':m}); d['meshes']['lod']=m.arrays()
    pickle.dump(d,open(os.path.join(BLD,t+'.pkl'),'wb')); U=m.arrays()[2]; M=m.arrays()[3]; print(t,'lod ao mean %.3f'%U[M!=DECAL,0].mean())
