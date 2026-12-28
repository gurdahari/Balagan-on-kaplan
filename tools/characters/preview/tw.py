"""wrist twist / bend per frame and foot slip along the path: tw.py <sex> names"""
import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]
from au import *
s=solver(sys.argv[1]); np.set_printoptions(linewidth=230,precision=0,suppress=True)
for q in sys.argv[2:]:
    c=AU.REG[q](); o=s.solve(c); W,Q=s.last['W'],s.last['Q']; t=s.last['t']
    for S in 'LR':
        a=K.qrot(Q[:,K.BI['fore'+S]],np.array([1.,0,0])); b=K.qrot(Q[:,K.BI['hand'+S]],np.array([1.,0,0])); w=np.degrees(np.arccos(np.clip((a*b).sum(-1),-1,1)))
        print(S,'twist',pose.twist_x(o['rot'][:,K.BI['hand'+S]],s.rig.R[K.BI['hand'+S]])); print(S,'bend ',w)
