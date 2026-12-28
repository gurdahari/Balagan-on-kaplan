# es.py module name seconds "Class=weight,..." "Bad,..." [free param names or -] : evolve the numbers of one recipe; prints the best P entry, writes nothing into the project
import os, sys; _d=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.dirname(_d),_d]
import importlib, numpy as np, dsp, tag, ctx, time, json, copy
from scipy.signal import resample_poly
mod=importlib.import_module(sys.argv[1]); name=sys.argv[2]; T=float(sys.argv[3])
idx=lambda w: [k for k,n in enumerate(tag.NAMES) if n.lower()==w.lower() or n.lower().split(',')[0]==w.lower()][0]
W0=sys.argv[4]
W={idx(q.split('=')[0]):float(q.split('=')[1]) for q in sys.argv[4].split(',')}; BAD=[idx(q) for q in sys.argv[5].split(',')] if len(sys.argv)>5 and sys.argv[5] not in '-' else []
free=sys.argv[6].split(',') if len(sys.argv)>6 and sys.argv[6]!='-' else None
PP=mod.P; base={**getattr(mod,'BLOW',{}),**PP[name]} if 'pts' not in PP[name] else dict(PP[name])
keys=[k for k,v in base.items() if isinstance(v,(int,float)) and v!=0 and k not in ('d','mech_') and (free is None or k in free)]
SP={'d':.0,'f0':.25,'f1':.25,'m_tilt':0,'tail':0}
reps=[n for n in mod.MAKE if n==name or n.rsplit('_',1)[0]==name]
tag.scores(np.random.randn(44100)) if False else tag.scores(np.random.default_rng(0).normal(0,1,44100)); I=tag._i; ai,bi=I.get_input_details()[0],I.get_output_details()[0]
town=dsp.rng('town'); bed=dsp.undb(-52)*dsp.shaped(16000*2,town,[(50,0),(200,-3),(1000,-12),(4000,-22),(7900,-36)])
def look(x):
    x=np.asarray(x,float); x=x-x.mean(); x=x/np.abs(x).max(); e=np.sqrt((x**2).sum()); w=dsp.conv(x,ctx.A); w=w/np.sqrt((w**2).sum())*e*.35; w[:len(x)]+=x; out=[]
    for y,o in ((x,.12),(w,.30)):
        y=resample_poly(y,160,441); y=y/np.abs(y).max()*.5; f=bed[:15600].copy(); k=int(o*16000); m=min(len(y),15600-k); f[k:k+m]+=y[:m]
        I.set_tensor(ai['index'],f.astype('f4').reshape(ai['shape'])); I.invoke(); out.append(I.get_tensor(bi['index'])[0].astype(float))
    return np.mean(out,0)
def value(p):
    PP[name]=p; tot=[]; s=0
    if name=='shot_smg':
        a,b=(mod.MAKE[q]() for q in reps); y=np.zeros(int(44100*.62)+len(a)); [dsp.place(y,(a,b)[k%2],int(k*44100/13)) for k in range(8)]; sets=[y]
    else: sets=[mod.MAKE[q]() for q in reps]
    for x_ in sets:
        z=look(x_); s=s+z; tot.append(sum(w*z[k] for k,w in W.items())-.6*max([z[k] for k in BAD]+[0]))
    return .5*np.mean(tot)+.5*np.min(tot), s/len(sets)
r=np.random.default_rng(int(time.time())%1000 if '-r' in sys.argv else 7); best=dict(base); vb,sb=value(best); v0=vb; t0=time.time(); step=.35; tries=0; good=0
while time.time()-t0<T:
    c=dict(best); sel=[k for k in keys if r.random()<.35] or [keys[r.integers(len(keys))]]
    for k in sel:
        v=c[k]; lim=(1.35 if k in ('f0','f1','fc','m_lo','m_hi','c_lo','c_hi','db_lo','db_hi','th','drive') else 2.6)
        if k in ('tilt','tail','lo','hi','m_tilt') : v=v+r.normal(0,1.2*step*(1 if k!='m_tilt' else .3)); v=float(np.clip(v,base[k]-4,base[k]+4)) if k!='m_tilt' else float(np.clip(v,-1,.6))
        else: v=float(np.clip(v*np.exp(r.normal(0,step)),base[k]/lim,base[k]*lim))
        if k in ('lo','hi'): v=max(v,.5)
        c[k]=v
    try: v,z=value(c)
    except Exception as e: continue
    tries+=1
    if v>vb: best,vb,sb=c,v,z; good+=1; step=min(step*1.15,.6)
    else: step=max(step*.992,.10)
o=np.argsort(-sb)[:6]
rd=lambda v: float('%.3g'%v) if isinstance(v,float) else v
print(f"## {name}: {v0:.2f} -> {vb:.2f} ({tries} tries, {good} steps) hears:",' | '.join('%s %.2f'%(tag.NAMES[k][:16],sb[k]) for k in o)); print(f"P['{name}'] = dict("+', '.join(f'{k}={rd(v)}' for k,v in best.items() if k in PP[name] or v!=base[k])+")",flush=True)
