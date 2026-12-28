import sys, pickle, numpy as np; sys.path.insert(0,'/home/user/balagan/tools/characters')
import avatar_hair as H, time
for a in sys.argv[1:]:
    S=pickle.load(open(f'surf/{a}.pkl','rb')); t=time.time(); r=H.shell(S); print(a, None if r is None else (len(r[0]['v']),len(r[0]['ix']),'target',r[1],'patch',[np.round(x,1).tolist() for x in H.patch(S)]), round(time.time()-t,1),'s')
