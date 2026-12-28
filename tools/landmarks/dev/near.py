import sys; sys.path.insert(0,'/home/user/balagan/tools/landmarks')
import azrieli
from shapely.geometry import Point
m=azrieli.build(['towers','shell','bridges','roof','mall'],False)
for a in sys.argv[1:]:
    x,y,z=map(float,a.split(',')); p=Point(x+540,185-y) if '-l' not in sys.argv else Point(x,y)
    for g,z0,z1 in m.obst:
        if g.distance(p)<.6 and z0<z+1.9 and z1>z: print(a,'obst',g.geom_type,[round(v,2) for v in g.bounds],round(z0,2),round(z1,2))
    for g,z0 in m.floors:
        if g.distance(p)<.1 and abs(z0-z)<.6: print(a,'floor',[round(v,1) for v in g.bounds],round(z0,2))
