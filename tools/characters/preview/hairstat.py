import sys; sys.path.insert(0,'/home/user/balagan/tools/characters'); sys.path.insert(0,'/home/user/balagan/tools')
import numpy as np, avatar_prep as AP, os
W='/tmp/claude-0/s/565722510795/scratchpad/chars/'
for a in sys.argv[1:] or sorted(f[:-4] for f in os.listdir(W+'rawav')):
    m=AP.prepare(a,W+'rawav'); k=np.array(m['kinds'])[m['lab']]; op=np.array([n.endswith('_opacity') for n in m['mats']])[m['mat']]
    print(f"{a:22s} sewn {m['sewn']:3d} two-sided R {(m['two']&(k=='R')).sum():4d} X {(m['two']&(k=='X')).sum():4d} dropped {m['drop'].sum():4d} | opacity single {(op&~m['two']&~m['drop']&(k!='D')).sum():4d} opaque hair {(~op&(k=='R')).sum()} mats {[ (n,m['maps'][n].shape) for n in m['maps']]}")
