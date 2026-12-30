# tag.py [-w "word,word"] name ... : what an AudioSet classifier (Google YAMNet, QA only) hears in finished sounds or wav files
import sys, csv, os, numpy as np
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ai_edge_litert.interpreter import Interpreter
from scipy.signal import resample_poly
import os; M=os.environ.get('YAMNET_DIR','.')+'/'   # folder with the YAMNet tflite model
NAMES=[r['display_name'] for r in csv.DictReader(open(M+'yamnet_class_map.csv'))]
_i=None
def scores(x,sr=44100,hop=.24):
    """max over windows of the class scores; the sound is placed at several offsets in a silent 0.975 s frame"""
    global _i
    if _i is None:
        _i=Interpreter(model_path=M+'yamnet.tflite',num_threads=1); _i.allocate_tensors()
    a,b=_i.get_input_details()[0],_i.get_output_details()[0]
    y=resample_poly(x,160,441) if sr==44100 else x
    y=y/max(np.abs(y).max(),1e-9)*.5
    W=15600; y=np.pad(y,(int(.25*16000),W)); out=[]
    r=np.random.default_rng(0)
    for s in range(0,max(1,len(y)-W),int(hop*16000)):
        f=y[s:s+W]
        if np.sqrt(np.mean(f**2))<1e-3: continue
        f=(f+r.normal(0,3e-4,W)).astype('f4')          # a trace of room noise, digital silence confuses it
        _i.set_tensor(a['index'],f.reshape(a['shape'])); _i.invoke(); out.append(_i.get_tensor(b['index'])[0].astype(float))
    return np.max(out,0), np.mean(out,0)
if __name__=='__main__':
    import bank, dsp
    args=sys.argv[1:]; want=[]
    if args and args[0]=='-w': want=args[1].split(','); args=args[2:]
    for n in args:
        if n.endswith('.wav'):
            import soundfile as sf; x,sr=sf.read(n); x=x if x.ndim==1 else x.mean(1)
        else: x,sr=dsp.to_mono(bank.load(n)),44100
        s,m=scores(x,sr); o=np.argsort(-s)[:6]
        print('%-22s'%os.path.basename(n),' '.join('%s %.2f |'%(NAMES[i][:26],s[i]) for i in o),' '.join('[%s %.2f]'%(w,max(s[i] for i,q in enumerate(NAMES) if w.lower() in q.lower())) for w in want))
