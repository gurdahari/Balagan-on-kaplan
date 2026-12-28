import sys; sys.path.insert(0,'/home/user/balagan/tools/characters'); sys.path.insert(0,'/home/user/balagan/tools')
import numpy as np, avatar_prep as AP
W='/tmp/claude-0/s/565722510795/scratchpad/chars/'
m=AP.prepare('police_female_01',W+'rawav'); print('face',m['face'],'eyes',m['eyes'],'sewn',m['sewn'])
for i,k in zip(m['isl'],m['kinds']):
    if m['mats'][i['mat']].endswith(('_head','_helmet')) and i['tris']>15: print(i['id'],k,m['mats'][i['mat']],i['tris'],'uvarea %.4f'%i['uvarea'],'c',np.round(i['c'],3),'size',np.round(np.array(i['hi3'])-i['lo3'],3))
