import numpy as np, glob, os
np.set_printoptions(precision=3,suppress=True,linewidth=200)
for p in sorted(glob.glob('rawclips/*.npz')):
    z=np.load(p); M=z['M']; F=len(M); n=os.path.basename(p)[:-4]
    pel=M[:,0,:3,3]; ft=M[:,[16,20],:3,3]; toe=M[:,[17,21],:3,3]
    # pose vector relative to pelvis position
    X=M[:,:,:3,3]-pel[:,None]*np.array([1,0,1])
    d=np.linalg.norm(X[0]-X[-1],axis=-1).max()
    ang=lambda A,B: np.degrees(np.arccos(np.clip((np.einsum('...ij,...ij->...',A,B)-1)/2,-1,1)))
    a=ang(M[0,:,:3,:3],M[-1,:,:3,:3]).max()
    yaw=np.degrees(np.arctan2(M[:,0,0,2]*0+M[:,0,2,1]*0,1))
    print(f"{n:32s} {str(z['folder'])[-6:]:7s} F{F:5d} disp {pel[-1]-pel[0]} pelY {pel[:,1].min():.3f}-{pel[:,1].max():.3f} pelXZrange {np.ptp(pel[:,0]):.2f},{np.ptp(pel[:,2]):.2f} end-start pos {d:.3f} ang {a:.1f}  ankleminY {ft[...,1].min():.3f} toeMinY {toe[...,1].min():.3f}")
