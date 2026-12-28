import sys; sys.path.insert(0,'/home/user/balagan/tools/vehicles')
import build_vehicle, bikes, geom, traceback
from collections import Counter
import inspect
for fn in sys.argv[1:]:
    C=Counter(); o_add=geom.Mesh.add
    def add(s,P,N,T,m,uv=None):
        fr=inspect.currentframe().f_back; names=[]
        while fr and len(names)<8:
            if fr.f_code.co_filename.endswith('bikes.py') and fr.f_code.co_name in ('_moto','_scoot','_escoot','_bici'): names.append(fr.f_lineno); break
            fr=fr.f_back
        C[names[0] if names else 0]+=len(T); return o_add(s,P,N,T,m,uv)
    geom.Mesh.add=add
    g=getattr(bikes,fn)(True); geom.Mesh.add=o_add
    print(fn,{k:v.tris for k,v in g.items()}); L=open(bikes.__file__).read().splitlines()
    for l,n in C.most_common(14): print('  ',n,l,L[l-1].strip()[:110])
