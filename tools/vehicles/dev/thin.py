"""triangles near a line: thin.py NAME z0 z1 y0 y1 xmin"""
import sys; sys.path.insert(0,'/home/user/balagan/tools/vehicles')
from build_vehicle import load; import numpy as np
n=sys.argv[1]; z0,z1,y0,y1,xm=map(float,sys.argv[2:7])
for k,(P,N,U,M,T) in load(n)['meshes'].items():
    if k.startswith(('lod','wheel')): continue
    A=P[T]; lo,hi=A.min(1),A.max(1); i=np.flatnonzero((lo[:,2]>=z0)&(hi[:,2]<=z1)&(lo[:,1]>=y0)&(hi[:,1]<=y1)&(hi[:,0]>xm))
    for j in i[:20]: e=np.linalg.norm(A[j]-np.roll(A[j],1,0),axis=1); print(k,'mat',M[T[j,0]],A[j].round(3).tolist(),'edges',e.round(3))
