import sys; sys.path.insert(0,'/home/user/balagan/tools/characters')
import numpy as np, avatar_paint as AP, avatar_prep as PR
fix=dict(AP.FIX); AP.FIX.clear(); m=PR.prepare('construction_male_07','rawav'); im=m['maps']['m107_body'][...,:3].astype(int); print(im.shape)
for nm,x in (('left',(.449,.455,.460,.470,.480)),('right',(.540,.548,.556))):
    for xx in x:
        c=im[int(.570*2048):int(.612*2048):4, int(xx*2048)]; print(nm,xx,[tuple(int(v) for v in a) for a in c])
for y in (.590,):
    print([ (round(x/2048,4),tuple(int(v) for v in im[int(y*2048),x])) for x in range(int(.440*2048),int(.495*2048),5)]); print([ (round(x/2048,4),tuple(int(v) for v in im[int(y*2048),x])) for x in range(int(.525*2048),int(.575*2048),5)])
