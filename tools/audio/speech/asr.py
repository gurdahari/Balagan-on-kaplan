"""Hebrew speech recognisers used as ears (never shipped): zipformer (fast) and ivrit-ai whisper turbo int8 (second opinion).  asr.py [-w] file.wav ..."""
import re, sys, os, unicodedata, numpy as np, soundfile as sf
from scipy.signal import resample_poly
H=os.environ.get('SPEECH_MODELS','.')+'/'   # folder with zip/ (zipformer) and wt/ (whisper), see docs/handover/audio.md
_z=_w=None
def r16(x,sr):
    if x.ndim>1: x=x.mean(1)
    if sr==16000: return x.astype('f4')
    from math import gcd; g=gcd(16000,sr); return resample_poly(x,16000//g,sr//g).astype('f4')
def zip_(x16,pad=.35):
    global _z
    import sherpa_onnx
    if _z is None:
        d=H+'zip/sherpa-onnx/'; _z=sherpa_onnx.OnlineRecognizer.from_transducer(tokens=d+'tokens.txt',encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',joiner=d+'joiner.int8.onnx',model_type='zipformer2',num_threads=1,decoding_method='modified_beam_search',max_active_paths=6)
    s=_z.create_stream(); s.accept_waveform(16000,np.concatenate([np.zeros(int(pad*16000),'f4'),x16/max(np.abs(x16).max(),1e-6)*.7,np.zeros(int(1.6*16000),'f4')])); s.input_finished()
    while _z.is_ready(s): _z.decode_stream(s)
    r=_z.get_result(s); return r if isinstance(r,str) else r.text
def whisper(x16,lang='he',words=False,beam=2):
    global _w
    from faster_whisper import WhisperModel
    if _w is None: _w=WhisperModel(H+'wt',device='cpu',compute_type='int8',cpu_threads=2)
    seg,_=_w.transcribe(x16,language=lang,beam_size=beam,word_timestamps=words,condition_on_previous_text=False,vad_filter=False); return list(seg)
def norm(t):
    t=unicodedata.normalize('NFKD',t); t=''.join(c for c in t if not unicodedata.combining(c)); t=t.replace('־',' ').replace('-',' ')
    t=re.sub(r"[\"'׳״`]",'',t); t=re.sub(r'[^\w\s]',' ',t).lower(); return re.sub(r'\s+',' ',t).strip()
def edit(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1): q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]
VOW=str.maketrans('','','ויאה')
def cer(ref,hyp,loose=True):
    """share of wrong letters; loose = spelling variants (with or without vowel letters, silent letters) cost little"""
    a,b=norm(ref).replace(' ',''),norm(hyp).replace(' ',''); c=edit(a,b)/max(len(a),1)
    if loose:
        eq=str.maketrans('טקכךםןףץע','תכככמנפצא'); x,y=a.translate(eq).translate(VOW),b.translate(eq).translate(VOW); c=min(c,.5*c+.5*edit(x,y)/max(len(x),1))
    return c
def wer(ref,hyp): a,b=norm(ref).split(),norm(hyp).split(); return edit(a,b)/max(len(a),1)
if __name__=='__main__':
    W='-w' in sys.argv
    for f in sys.argv[1:]:
        if f=='-w': continue
        x,sr=sf.read(f); y=r16(x,sr); print(os.path.basename(f),'%.2fs'%(len(x)/sr),'| zip:',zip_(y),('| whisper: '+' '.join(s.text for s in whisper(y))) if W else '')
