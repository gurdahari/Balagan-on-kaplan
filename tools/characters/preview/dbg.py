"""per-frame diagnostics of an authored clip: dbg.py name [sex]"""
from au import *
np.set_printoptions(precision=2,suppress=True,linewidth=220)
def dbg(name,sex='m',step=1):
    s=solver(sex); c=AU.REG[name](); o=s.solve(c); L=s.last; W,Q,t=L['W'],L['Q'],L['t']; B=K.BI
    print(' t    | wristL twistL elbL reachL | wristR twistR elbR reachR | kneeL reachL kneeR reachR | pelvis')
    tw={S:pose.twist_x(o['rot'][:,B['hand'+S]],s.rig.R[B['hand'+S]]) for S in 'LR'}
    for f in range(0,len(t),step):
        r=[]
        for S in 'LR':
            a=K.qrot(Q[f,B['fore'+S]],np.array([1.,0,0])); b=K.qrot(Q[f,B['hand'+S]],np.array([1.,0,0])); u=K.qrot(Q[f,B['arm'+S]],np.array([1.,0,0]))
            l=np.linalg.norm(W[f,B['hand'+S]]-W[f,B['arm'+S]])/sum(s.arm[S]); r+=[np.degrees(np.arccos(np.clip((a*b).sum(),-1,1))),tw[S][f],np.degrees(np.arccos(np.clip((a*u).sum(),-1,1))),l]
        k=[]
        for S in 'LR':
            a=K.qrot(Q[f,B['thigh'+S]],np.array([1.,0,0])); b=K.qrot(Q[f,B['calf'+S]],np.array([1.,0,0])); k+=[np.degrees(np.arccos(np.clip((a*b).sum(),-1,1))),np.linalg.norm(W[f,B['foot'+S]]-W[f,B['thigh'+S]])/sum(s.leg[S])]
        print('%5.2f | %5.0f %6.0f %5.0f %5.2f | %5.0f %6.0f %5.0f %5.2f | %4.0f %4.2f %4.0f %4.2f |'%(t[f],*r[:4],*r[4:],*k),W[f,1])
if __name__=='__main__': dbg(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'm')
