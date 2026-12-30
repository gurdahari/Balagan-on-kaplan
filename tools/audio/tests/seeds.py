# seeds.py module "expr with i" "class,class" n : score many seeds of one maker
import os, sys; _d=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.dirname(_d),_d]
import importlib, numpy as np, dsp, tag, re
m=importlib.import_module(sys.argv[1]); want=[[k for k,n in enumerate(tag.NAMES) if n.lower().startswith(w.lower())][0] for w in sys.argv[3].split(',')]
for i in range(1,int(sys.argv[4])+1):
    x=eval(sys.argv[2],{**vars(m),'i':i}); s,_=tag.scores(x); o=np.argsort(-s)[:4]
    print(i,'loud %.1f'%dsp.lufs_m(dsp.norm(x)*.84),' '.join('%s %.2f'%(tag.NAMES[k][:12],s[k]) for k in want),'| top:',' '.join('%s %.2f'%(tag.NAMES[k][:16],s[k]) for k in o))
