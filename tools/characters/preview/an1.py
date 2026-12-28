import numpy as np, glob, os
B=['Pelvis','Spine','Spine1','Spine2','Neck','Head','L Clavicle','L UpperArm','L Forearm','L Hand','R Clavicle','R UpperArm','R Forearm','R Hand','L Thigh','L Calf','L Foot','L Toe0','R Thigh','R Calf','R Foot','R Toe0']
P=[-1,0,1,2,3,4,3,6,7,8,3,10,11,12,0,14,15,16,0,18,19,20]
np.set_printoptions(precision=3,suppress=True,linewidth=200)
def loc(M):
    out=[]
    for j,p in enumerate(P):
        if p<0: out.append(M[...,j,:3,3]); continue
        d=M[...,j,:3,3]-M[...,p,:3,3]
        out.append(np.einsum('...ij,...i->...j',M[...,p,:3,:3],d))
    return np.stack(out,-2)
for a in ('male_adult_17','police_female_01','female_adult_01','female_adult_06','male_adult_04'):
    z=np.load(f'rawav/{a}.npz'); bn=[b.replace('Bip01 ','') for b in z['bones']]
    M=np.array([z['B'][bn.index(b)] for b in B])
    print(a); print(np.c_[loc(M),np.linalg.norm(loc(M),axis=-1)][[1,2,3,4,5,6,7,8,9,14,15,16,17]].T)
    print('ortho err',max(abs(m[:3,:3].T@m[:3,:3]-np.eye(3)).max() for m in M), 'det',np.linalg.det(M[0,:3,:3]))
    print('feet',M[[16,17],:3,3], 'eye', [z['B'][bn.index(b)][:3,3] for b in ('LEye','REye')])
for c in ('m_walk_neutral_01','f_walk_neutral_01','m_idle_neutral_01','f_idle_neutral_01'):
    z=np.load(f'rawclips/{c}.npz'); M=z['M']; L=loc(M)
    print(c,M.shape, z['fps']); print(np.c_[L[0],np.linalg.norm(L[0],axis=-1)][[1,2,3,4,5,6,7,8,9,14,15,16,17]].T); print('max var over time',(L.max(0)-L.min(0)).max(-1)[1:])
