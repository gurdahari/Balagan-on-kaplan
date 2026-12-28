import sys; sys.path.insert(0,'/home/user/balagan/tools/characters'); sys.path.insert(0,'/home/user/balagan/tools')
import numpy as np, avatar_prep as AP, os
from collections import Counter
W='/tmp/claude-0/s/565722510795/scratchpad/chars/'
ids=sys.argv[1:] or sorted(f[:-4] for f in os.listdir(W+'rawav'))
for a in ids:
    m=AP.prepare(a,W+'rawav'); k=np.array(m['kinds'])[m['lab']]; t=np.where(k!='D')[0]
    _,w=np.unique(np.round(m['v']*20000).astype(int),axis=0,return_inverse=True); w=w.reshape(-1); T=w[m['tri'][t]]
    # canonical rotation
    r=np.argmin(T,1); C=np.stack([np.take_along_axis(T,((r+i)%3)[:,None],1)[:,0] for i in range(3)],1); d={}
    for i,c in enumerate(map(tuple,C)): d.setdefault(tuple(sorted(c)),[]).append((c,i))
    rev=Counter(); same=Counter(); 
    for key,l in d.items():
        if len(l)>1:
            cs=set(c for c,_ in l)
            for c,i in l: (rev if len(cs)>1 else same)[k[t[i]]]+=1
    # open edges
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); se=np.sort(E,1); _,n=np.unique(se,axis=0,return_counts=True)
    print(f'{a:22s} tris {len(t):5d} reversed copies {dict(rev)} same-side copies {dict(same)} open edges {(n==1).sum()} nonmanifold {(n>2).sum()}')
