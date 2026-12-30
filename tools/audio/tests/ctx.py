# ctx.py module name... : classifier verdict dry / in a street / in a room, always with a trace of town noise (that is how the player hears it)
import os, sys; _d=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.dirname(_d),_d]
import importlib, numpy as np, dsp, tag
SR=44100
def irs():
    r=dsp.rng('ctx'); a=np.ravel(dsp.reverb_ir({125:.9,250:.9,500:.8,1000:.7,2000:.55,4000:.4,8000:.25},r,pre=.012,build=.02,er=7,er_len=.06,er_gain=.6,ch=1))
    b=np.ravel(dsp.reverb_ir({125:.35,250:.35,500:.32,1000:.3,2000:.28,4000:.24,8000:.18},r,pre=.004,build=.004,er=8,er_len=.02,er_gain=.7,ch=1)); return a,b
A,B=irs()
def views(x,loop=False):
    x=np.asarray(x,float); x=x if x.ndim==1 else x.mean(0); x=x-x.mean(); x=x/np.abs(x).max()
    if loop: x=np.tile(x,int(np.ceil(2.2*SR/len(x)))) 
    n=len(x)+int(.5*SR); e=np.sqrt((x**2).sum()); r=dsp.rng('town'); out=[]
    for ir,g in ((None,0),(A,.35),(B,.5)):
        y=np.zeros(n); y[:len(x)]=x
        if ir is not None: w=dsp.conv(x,ir)[:n]; w=w/np.sqrt((w**2).sum())*e*g; y[:len(w)]+=w
        out.append(y/np.abs(y).max()+undb(-52)*dsp.shaped(n,r,[(50,0),(200,-3),(1000,-12),(4000,-22),(12000,-36)]))
    return out
undb=dsp.undb
def verdict(x,loop=False,k=5):
    S=[tag.scores(v)[0] for v in views(x,loop)]; m=np.mean(S,0); o=np.argsort(-m)[:k]
    return m,S,' | '.join('%s %.2f'%(tag.NAMES[i][:20],m[i]) for i in o)
if __name__=='__main__':
    mod=importlib.import_module(sys.argv[1]); names=[]
    for a in sys.argv[2:]: names+=[a] if a in mod.MAKE else [n for n in mod.MAKE if n.startswith(a)]
    for n in names:
        x=mod.MAKE[n](); m,S,t=verdict(x,'loop' in n,6); print('%-20s %.2fs %s'%(n,len(x)/SR,t))
