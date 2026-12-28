"""near.py x y r : buildings of the game map round a point with id, era, colour (read only)"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/balagan/tools'); import numpy as np; from pack import read_pack
m,b=read_pack('/home/user/balagan/game/assets/city/dna.pack.json'); x,y,r=map(float,sys.argv[1:4]); at=b['at']/10.; d=np.hypot(at[:,0]-x,at[:,1]-y)
for k in np.argsort(d):
    if d[k]>r: break
    print(int(b['id'][k]),at[k],m['eras'][b['era'][k]],'c1',b['c1'][k].tolist(),'yr',int(b['yr'][k]),'fl',[f for j,f in enumerate(m['flags']) if int(b['fl'][k])>>j&1],f'd{d[k]:.0f}')
