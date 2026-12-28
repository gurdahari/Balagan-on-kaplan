import sys; sys.path.insert(0,'/home/user/balagan/tools/map'); sys.path.insert(0,'/home/user/balagan/tools')
import numpy as np
from pack import read_pack
m,b=read_pack('/home/user/balagan/game/assets/city/city.pack.json')
b={k:np.asarray(v).reshape(-1) for k,v in b.items()}
bn=b['bn']; F=6; n=len(b['bm'])//F; ir=iv=0; R=[]
for k in range(n):
    nr=int(bn[ir]); ir+=1; rings=[]
    for r in range(nr):
        c=int(bn[ir]); ir+=1; rings.append(b['bv'][iv*2:(iv+c)*2].reshape(-1,2)/20.); iv+=c
    R.append(rings)
if __name__=='__main__':
    for k in sys.argv[1:]:
        i=m['landmarks'].get(k) if not k.isdigit() else int(np.where(b['bid']==int(k))[0][0]); print(k,i,[(round(float(x),1),round(float(y),1)) for x,y in R[i][0]],'h',round(float(b['bm'][i*F]),1),'id',int(b['bid'][i]))
