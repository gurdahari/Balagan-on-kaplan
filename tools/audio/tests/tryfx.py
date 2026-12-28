# tryfx.py module out.png name ... : synthesise without writing any file, print what the classifier hears, draw spectrogram + waveform
import os, sys; _d=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.dirname(_d),_d]
import importlib, numpy as np, dsp, viz, tag, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
mod=importlib.import_module(sys.argv[1]); out=sys.argv[2]; names=[]
for a in sys.argv[3:]: names+= [a] if a in mod.MAKE else [n for n in mod.MAKE if n.startswith(a)]
S={n:np.asarray(mod.MAKE[n](),float) for n in names}
for n,x in S.items():
    x=x-x.mean(); s,_=tag.scores(x); o=np.argsort(-s)[:7]; w=441
    e=np.array([np.sqrt(np.mean(x[i:i+w]**2)) for i in range(0,max(len(x)-w,1),w)]); e=dsp.db(e/e.max())
    d=[next((i*10 for i in range(int(np.argmax(e)),len(e)) if e[i]<-q),len(e)*10) for q in (10,20,40)]
    c=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1/44100); cg=np.exp((np.log(f[5:])*c[5:]).sum()/c[5:].sum())
    print('%-18s %.2fs M%6.1f crest %4.1f  -10/-20/-40 dB at %s ms  centre %5.0f Hz |'%(n,len(x)/44100,dsp.lufs_m(dsp.norm(x)*.84),dsp.db(np.abs(x).max()/dsp.rms(x)),'/'.join(map(str,d)),cg),' | '.join('%s %.2f'%(tag.NAMES[i][:22],s[i]) for i in o))
if out!='-':
    k=len(S); C=min(k,4); R=-(-k//C); fig,ax=plt.subplots(R*2,C,figsize=(5.2*C,3.9*R),squeeze=False,gridspec_kw={'height_ratios':[3,1]*R})
    for a in ax.flat: a.axis('off')
    for i,(n,x) in enumerate(S.items()):
        a,b=ax[i//C*2][i%C],ax[i//C*2+1][i%C]; a.axis('on'); b.axis('on'); P,g,h=viz.logspec(np.pad(x,(200,200)),1024,hop=max(16,len(x)//500),fmin=40,fmax=18000,bins=200)
        a.imshow(P,origin='lower',aspect='auto',cmap='magma',vmin=P.max()-70,vmax=P.max(),extent=[0,len(x)/44.1,0,200]); tk=[50,100,200,500,1000,2000,5000,10000]
        a.set_yticks([np.interp(np.log(q),np.log(g),np.arange(200)) for q in tk]); a.set_yticklabels(tk,fontsize=7); a.set_title(n,fontsize=9); b.plot(np.arange(len(x))/44.1,x/np.abs(x).max(),lw=.4); b.set_xlim(0,len(x)/44.1); b.set_ylim(-1,1)
    plt.tight_layout(pad=.4); plt.savefig(out,dpi=60)
