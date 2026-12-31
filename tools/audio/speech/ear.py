"""Listens to one recorded line and says whether it may be used: words (two recognisers), pace, pauses, clipping, background, pitch.
ear.py file.wav "the text"   prints what is measured. Nobody's ear: tone, accent and acting are not judged here."""
import itertools, os, re, sys, threading, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asr, tape
LOCK = threading.Lock()
F1 = 'אפס אחת שתיים שלוש ארבע חמש שש שבע שמונה תשע עשר'.split(); M1 = 'אפס אחד שניים שלושה ארבעה חמישה שישה שבעה שמונה תשעה עשרה'.split()
TENS = '_ _ עשרים שלושים ארבעים חמישים שישים שבעים שמונים תשעים'.split()
def words(n, man=False):
    """a number as it is said"""
    U = M1 if man else F1
    if n <= 10: return U[n]
    if n < 20: return (('שנים' if man else 'שתים') if n == 12 else ('אחד' if man else 'אחת') if n == 11 else M1[n-10] if man else F1[n-10])+(' עשר' if man else ' עשרה')
    if n < 100: return TENS[n//10]+(' ו'+U[n%10] if n%10 else '')
    if n < 1000: a = {1:'מאה', 2:'מאתיים'}.get(n//100) or F1[n//100]+' מאות'; r = n%100; return a+(' ' + ('ו' if r <= 20 or r%10 == 0 else '')+words(r, man) if r else '')
    if n < 10000: a = {1:'אלף', 2:'אלפיים'}.get(n//1000) or {3:'שלושת', 4:'ארבעת', 5:'חמשת', 6:'ששת', 7:'שבעת', 8:'שמונת', 9:'תשעת'}[n//1000]+' אלפים'; r = n%1000; return a+(' ' + ('ו' if r <= 20 or r < 100 and r%10 == 0 or r%100 == 0 else '')+words(r, man) if r else '')
    return words(n//1000, True)+' אלף'+(' '+words(n%1000, man) if n%1000 else '') if n < 1000000 else str(n)
def spell(t, man): t = re.sub(r'(?<=\d)[,.](?=\d{3}\b)', '', t); return re.sub(r'\d+', lambda m: ' '+words(int(m[0]), man)+' ', t).replace('%', ' אחוז ').replace('₪', ' שקל ')
def refs(t):
    """ways to write down what was asked for: ת׳ is short for את ה"""
    t = re.sub(r'\([^)]*\)|\[[^\]]*\]', ' ', t); out = {t, re.sub('קמ[״"]ש', 'קילומטר לשעה', t)}
    out |= {re.sub(r'(?<![א-ת])(אמ+מ|אה+ה|המ+מ|אהמ)(?![א-ת])[ ,.!?]*', '', q) for q in out}          # hesitating is no word
    if 'ת׳' in t or "ת'" in t: out |= {re.sub(r"ת[׳']ה?", 'את ה', t), re.sub(r"ת[׳']", 'את ', t), re.sub(r"ת[׳']", 'ת', t)}
    return out
LIKE = str.maketrans('קטע', 'כתא')      # letters that sound the same today
def wrong(ref, hyp):
    """share of wrong letters between a text and what a recogniser wrote; spelling and digits do not count"""
    H = {spell(hyp, m) for m in (0, 1)} if re.search(r'\d', hyp) else {hyp}; return min(asr.cer(a.translate(LIKE), b.translate(LIKE)) for a, b in itertools.product(refs(ref), H))

def pitch(x16):
    """middle of the voice in Hz and how much of the sound is voiced"""
    n, hop = 1024, 160; w = np.hanning(n); m = (len(x16)-n)//hop
    if m < 4: return 0., 0.
    X = np.lib.stride_tricks.sliding_window_view(x16, n)[::hop][:m]*w; e = (X**2).sum(1); A = np.fft.irfft(np.abs(np.fft.rfft(X, 2*n))**2)[:, :n]; W = np.fft.irfft(np.abs(np.fft.rfft(w, 2*n))**2)[:n]; A = A/np.maximum(A[:, :1], 1e-9)/np.maximum(W/W[0], .05)
    B = A[:, 26:267]; k = B.argmax(1); v = (B.max(1) > .55) & (e > np.percentile(e, 92)*.02)
    for d in (2, 3): j = (k+26)//d-26; ok = (j >= 0); i = np.arange(m); up = ok & (B[i, np.maximum(j, 0)] > .88*B.max(1)); k = np.where(up, j, k)   # not an octave too low
    return (float(np.median(16000/(k[v]+26))) if v.any() else 0.), float(v.mean())

def judge(x, sr, text, sex=None, shout=False, strict=1., second=True):
    """-> { ok, why:[...], wrong, heard, secs, pace, pause, clip, floor, hz }. strict < 1 forgives more"""
    why = []; S, floor = tape.spans(x, sr); a16 = asr.r16(x, sr); letters = max(1, len(re.sub(r'[^\u05D0-\u05EAa-zA-Z0-9]', '', asr.norm(re.sub(r'\[[^\]]*\]', '', text)))))
    if not S: return dict(ok=False, why=['silent'], wrong=1., heard='', secs=len(x)/sr, pace=0, pause=0, clip=0, floor=0, hz=0)
    talk = sum(e-s for s, e in S)/sr; hole = max([b[0]-a[1] for a, b in zip(S, S[1:])] or [0])/sr; pace = talk/letters; p = np.abs(x); flat = float(((p[1:] == p[:-1]) & (p[1:] > .97*p.max()) & (p.max() > .5)).mean()); clip = float((p >= .9995).mean())+flat
    with LOCK: heard = asr.zip_(a16); w = wrong(text, heard); limit = max(.12, 1.6/letters)/strict
    two = ''
    if w > limit and second:
        with LOCK: two = ' '.join(s.text.strip() for s in asr.whisper(a16))
        v = wrong(text, two); heard, w = (two, v) if v < w else (heard, w)
    hz, voiced = pitch(a16)
    if w > limit: why.append('words')
    if talk > .45+.165*letters+.28*len(re.findall(r'[.,!?;:]+(?=\s*\S)', text)) and letters > 3: why.append('slow')
    if pace < .036: why.append('rushed')
    if hole > 1.6: why.append('hole')
    if clip > .009: why.append('clipped')                                              # single peaks are drawn anew by tape.declip
    if floor < 16: why.append('noise')
    return dict(ok=not why, why=why, wrong=round(w, 3), heard=heard, secs=round(len(x)/sr, 2), pace=round(pace, 3), pause=round(hole, 2), clip=round(clip, 5), floor=round(floor), hz=round(hz))
if __name__ == '__main__': x, sr = tape.read(sys.argv[1]); print(judge(x, sr, sys.argv[2]))
