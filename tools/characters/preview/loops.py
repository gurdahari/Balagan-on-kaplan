import sys; sys.path.insert(0,'/home/user/balagan/tools/characters'); sys.path.insert(0,'/home/user/balagan/tools')
import numpy as np, avatar_prep as AP, os
W='/tmp/claude-0/s/565722510795/scratchpad/chars/'
for a in sys.argv[1:]:
    m=AP.prepare(a,W+'rawav'); k=np.array(m['kinds'])[m['lab']]; t=np.where(k!='D')[0]
    _,w=np.unique(np.round(m['v']*20000).astype(int),axis=0,return_inverse=True); w=w.reshape(-1); T=w[m['tri'][t]]; pos=np.zeros((w.max()+1,3)); pos[w]=m['v']
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); own=np.tile(t,3); se=np.sort(E,1); _,inv,n=np.unique(se,axis=0,return_inverse=True,return_counts=True); o=n[inv.reshape(-1)]==1
    nx={}
    for (p,q),tt in zip(E[o],own[o]): nx.setdefault(p,[]).append((q,tt))
    done=set(); print(a, 'open', o.sum())
    for s in list(nx):
        if s in done: continue
        loop=[s]; done.add(s); c=s
        while True:
            c=[q for q,_ in nx.get(c,[])]; c=[q for q in c if q not in done]
            if not c: break
            c=c[0]; loop.append(c); done.add(c)
        P=pos[loop]; tt=nx[s][0][1]; print('   loop',len(loop),'centre',np.round(P.mean(0),3),'size',np.round(np.ptp(P,axis=0),3),'kind',k[tt],'mat',m['mats'][m['mat'][tt]], 'max z gap', round(float(np.ptp(P[:,1])),4))
