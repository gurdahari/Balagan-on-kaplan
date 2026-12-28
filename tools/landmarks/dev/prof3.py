import sys; sys.path.insert(0,'/home/user/balagan/tools/landmarks')
import kit
from collections import defaultdict
TT=defaultdict(int); NN=defaultdict(int); st=[]; cnt=[0]
_mesh=kit.Group.mesh
def mesh(s,mat,V,N_,F,*a,**k): cnt[0]+=len(F); return _mesh(s,mat,V,N_,F,*a,**k)
kit.Group.mesh=mesh
def wrap(f,n):
    def w(*a,**k):
        c0=cnt[0]; st.append(0); r=f(*a,**k); d=cnt[0]-c0; inner=st.pop(); TT[n]+=d-inner; NN[n]+=1
        if st: st[-1]+=d
        return r
    return w
for n in ('escalator','lift','railing','column','sweep','flat','glazing','doors','stairs','bevel','loft','pipe','cyl','lathe','ball'): setattr(kit.Group,n,wrap(getattr(kit.Group,n),n))
import furniture as F, types
names=[n for n in dir(F) if isinstance(getattr(F,n),types.FunctionType) and getattr(F,n).__module__=='furniture']
for n in names:
    if n in ('C','P','rng'): continue
    setattr(F,n,wrap(getattr(F,n),'f.'+n))
import shops
for n in names:
    if n in ('C','P','rng'): continue
    if hasattr(shops,n): setattr(shops,n,getattr(F,n))
import azrieli
m=azrieli.build(['towers','shell','bridges','roof','mall'],False)
G=defaultdict(int)
for (g,k),v in m.triangles().items(): G[g]+=v
print({k:v for k,v in sorted(G.items(),key=lambda t:-t[1])})
for k,v in sorted(TT.items(),key=lambda t:-t[1])[:46]: print(f'{k:18s}{v:7d} x{NN[k]}')
print(cnt[0])
