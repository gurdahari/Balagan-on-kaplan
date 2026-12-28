import re,io,contextlib,itertools
from au import *
src=open('/home/user/balagan/tools/characters/clips_more.py').read(); i=src.index('def sweep():'); j=src.index('@clip',i); f=src[i:j]
S={s:solver(s) for s in 'mf'}; res=[]
for y,z,u,e,p in itertools.product((1.235,1.28,1.32),(.285,.33),(-.29,-.24,-.20),('(.95, -.30, -.15)','(.95, .0, -.05)','(1., -.6, .1)'),('(-.80, .10, .55)','(-.60, .10, .80)','(-.95, .10, .2)')):
    g=f.replace('1.235 +',f'{y} +').replace('.285 + 0',f'{z} + 0').replace('-.29))',f'{u}))').replace("'lhe', (.95, -.30, -.15)",f"'lhe', {e}").replace("'lhp', (-.80, .10, .55)",f"'lhp', {p}")
    d=dict(clips_more.__dict__); exec(g,d); w=[]
    for s in 'mf':
        b=io.StringIO()
        with contextlib.redirect_stdout(b): S[s].solve(d['sweep']())
        w.append(b.getvalue().split('fps')[1].strip())
    n=[int(re.search(r"'wristL': (\d+)",x).group(1)) if 'wristL' in x else 0 for x in w]; r=[float(re.search(r"'lh reach': ([\d.]+)",x).group(1)) if 'lh reach' in x else 1 for x in w]; res.append((max(n)+300*(max(r)-1),y,z,u,e,p,w))
for r in sorted(res,key=lambda r:r[0])[:10]: print(r)
