import sys; sys.path.insert(0,"/home/user/balagan/tools/vehicles"); import build_vehicle
import bpy, numpy as np, inspect, collections
import panels, boxy, carparts, trains
C=collections.Counter(); K=collections.Counter(); Z=collections.Counter(); B=collections.Counter()
o=panels.panel
def pn(me,f,chart,loop,holes=(),**k):
    a=me.tris; r=o(me,f,chart,loop,holes,**k); 
    fr=inspect.stack()[1]; key=(fr.function,k.get('mat',0)); C[key]+=me.tris-a; K[key]+=1; Z[key]+=len(r[2]); B[key]+=len(loop.P)+sum(len(h.P) for h in holes); return r
boxy.panel=pn
which=sys.argv[1]
if which=='car': r=trains.train_car(False)
else: r=trains.train_loco(False)
for k,v in C.most_common(): print(k,v,'calls',K[k],'face tris',Z[k],'boundary verts',B[k])
print({k:m.tris for k,m in r[0].items()})
