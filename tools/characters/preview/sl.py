import io,contextlib,itertools
from au import *
src=open('/home/user/balagan/tools/characters/clips_more.py').read(); i=src.index('def sleep_side():'); j=src.find('# ======',i); f=src[i:j]
S={s:solver(s) for s in 'mf'}; res=[]; J=K.BI
def low(s,o):
    b=S[s].body; r,p=o['rot'][::25],o['pos'][::25]; y=K.skin(b.v,None,b.wi,b.wv,b.rig,r,p)[...,1]; dom=b.wi[np.arange(len(b.v)),b.wv.argmax(1)]; return {n:round(float(y[:,dom==J[n]].min()*1000)) for n in ('pelvis','thighL','spine2','clavL','armL','foreL','handL','head','footL')}
for pr,cr,sh,le,hr in itertools.product((-84,-87),(-3,-6),((-6,25),(0,32)),('(-.2, .25, .95)','(-.2, .1, .95)','(-.5, .15, .9)'),(-26,-34)):
    g=f.replace('(0, -4, -89)',f'(0, -4, {pr})').replace("c.k('chest', (22, -8, -3))",f"c.k('chest', (22, -8, {cr})); c.k('shl', {sh})").replace("c.k('lhe', (-.35, -.25, .9))",f"c.k('lhe', {le})").replace("[B['pelvis'], B['thighL'], B['spine'], B['spine1']]","[B['pelvis'], B['thighL'], B['spine'], B['spine1'], B['spine2'], B['clavL'], B['armL'], B['foreL']]")
    g=g.replace("(14, -6, -15)",f"(14, -6, {hr})"); d=dict(clips_more.__dict__); exec(g,d); w=[]
    with contextlib.redirect_stdout(io.StringIO()): w=[low(s,S[s].solve(d['sleep_side']())) for s in 'mf']
    res.append((sum(abs(x[k]+12)*m for x in w for k,m in dict(pelvis=1,armL=1,foreL=.7).items())+sum(abs(x['head']-45)*.6+max(0,-x['handL'])*3 for x in w),pr,cr,sh,le,hr,w))
for r in sorted(res,key=lambda r:r[0])[:8]: print(r)
