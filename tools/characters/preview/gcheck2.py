from au import *
def region(s,o,f):
    b=s.view; r=pose.share_twist(o['rot'],s.rig); p=K.skin(b.v,None,b.wi,b.wv,b.rig,r[f:f+1],o['pos'][f:f+1])[0]; dom=b.wi[np.arange(len(b.v)),b.wv.argmax(1)]
    d={K.BONES[j]:round(float(p[dom==j,1].min())*1000) for j in range(23) if (dom==j).any()}; return {k:v for k,v in d.items() if v<-8}
for x in 'mf':
    s=solver(x)
    for n in ('lie_road','dive_side','get_up','fall_back','sit_ground'):
        o=s.solve(AU.REG[n](),False); F=len(o['rot'])
        for f in range(0,F,max(1,F//10)): 
            r=region(s,o,f)
            if r: print(x,n,round(f/o['fps'],2),r)
            if n in('lie_road','sit_ground'): break
