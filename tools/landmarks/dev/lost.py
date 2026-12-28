import sys; sys.path.insert(0,'/home/user/balagan/tools/landmarks')
import azrieli
from collections import Counter
m=azrieli.build(['towers','shell','bridges','roof','mall'],False)
for p,n in sorted(m.lost,key=lambda t:(-t[1],t[0][2],t[0][0])): print([round(v,1) for v in p],n)
