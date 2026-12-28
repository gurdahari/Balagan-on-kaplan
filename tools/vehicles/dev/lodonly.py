"""rebuild only the LOD of a car type and show it: lodonly.py pickup"""
import sys, pickle, os, copy; sys.path.insert(0,'/home/user/balagan/tools/vehicles')
from build_vehicle import load, BLD
import cars, decals, finish
from geom import *
n=sys.argv[1]; spec=copy.deepcopy(getattr(cars,n.upper())); spec['decal']={k:decals.uv(k) for k in ('cluster','screen')}; inf=spec['info']; spec['fit']['uvF']=spec['fit']['uvR']=decals.uv(inf.get('plate','plate0'))
from carparts import Full
if spec.get('bed'): from pickup import Pickup as Full
c=Full(spec); g=c.make(); m=finish.car_lod(c); finish.unlock({'lod':m}); m.weld(); finish.bake_ao({'lod':m}); d=load(n); d['meshes']['lod']=m.arrays(); pickle.dump(d,open(os.path.join(BLD,n+'.pkl'),'wb')); print(n,'lod',m.tris)
