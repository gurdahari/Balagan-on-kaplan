import sys, os, pickle, numpy as np; sys.path.insert(0,'/home/user/balagan/tools/characters')
import avatar_hair as H, rig as K, avatar_lod as L, build_avatars as BA
for a in sys.argv[1:] or sorted(f[:-4] for f in os.listdir('surf') if f.endswith('.pkl')):
    S=pickle.load(open(f'surf/{a}.pkl','rb')); m=S['m']; kt=S['kt']; r=(S['keep'])&(kt=='R'); P=m['v'][m['tri']]; ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
    if r.sum()<5: print(f'{a:22s} no hair pieces'); continue
    f=m['lab']==m['face']; c=P.mean(1); hd=m['rig'].wp[K.BI['head']]; e=np.array([m['isl'][i]['c'] for i in m['eyes']]).mean(0); up=f&(c[:,1]>e[1]+.03)&~S['cap']; vis=up&S['keep']; W,Hh=S['a8'].shape[1],S['a8'].shape[0]; uv=S['uvn'].mean(1); col=S['c8'][np.clip(((1-uv[:,1])*Hh).astype(int),0,Hh-1),np.clip((uv[:,0]*W).astype(int),0,W-1)].astype(float)
    cols=m['cols']; hair=np.array(cols.get('hair',[0,0,0]),float); skin=np.array(cols['skin'],float); like=np.abs(col-hair).sum(1)<np.abs(col-skin).sum(1)
    pc=P[r].mean(1); y0=P[r][...,1].min()
    print(f"{a:22s} cards {(r&S['two']).sum():4d} {ar[r&S['two']].sum():.3f} m2  solid {(r&~S['two']).sum():4d} {ar[r&~S['two']].sum():.3f} m2  lowest {y0-hd[1]:+.2f}  scalp {ar[up].sum():.3f} visible {ar[vis].sum()/ar[up].sum():.2f} hairlike {ar[vis&like].sum()/max(ar[vis].sum(),1e-9):.2f}  hair {cols.get('hair')} skin {cols['skin']}")
