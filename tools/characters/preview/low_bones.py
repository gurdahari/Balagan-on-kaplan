import sys; sys.path[:0]=['/home/user/balagan/tools/characters','/home/user/balagan/tools']
import numpy as np, rig as K
from check_clips import Pack
from build_clips import light_body
P=Pack(sys.argv[1]+'/clips.pack.json')
for nm in sys.argv[2:]:
    for sex in 'mf':
        b=light_body('rawav',sex); c=P.get(nm,sex); r,p=P.data(c,K.HEIGHT[sex]); y=K.skin(b.v,None,b.wi,b.wv,b.rig,K.qnorm(r),p)[...,1]; dom=b.wi[np.arange(len(b.v)),b.wv.argmax(1)]
        print(nm,sex,{K.BONES[j]:round(float(y[:,dom==j].min()*1000)) for j in sorted(set(dom)) if y[:,dom==j].min()<-.008})
