from au import *
def region(s,o,f):
    b=s.view; p=K.skin(b.v,None,b.wi,b.wv,b.rig,o['rot'][f:f+1],o['pos'][f:f+1])[0]; dom=b.wi[np.arange(len(b.v)),b.wv.argmax(1)]
    return {K.BONES[j]:round(float(p[dom==j,1].min()),3) for j in range(23) if (dom==j).any()}
if __name__=='__main__':
    s=solver('m')
    for n,f in (('lie_back',0),('fall_back',-1),('get_up',0),('get_up',23)):
        o=s.solve(AU.REG[n](),False); print(n,f,region(s,o,f if f>=0 else len(o['rot'])-1),'pelvis',(o['pos'][f]+s.rig.wp[1]).round(3))
