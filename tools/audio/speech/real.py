"""From a recording of a real person who agrees to a voice of the game. Everything up to `add` stays on this computer.
  real.py new p01             makes the folder .voice/people/p01 with consent.json and the text to read
  real.py check p01           is the recording good enough? length, noise, echo, clipping, telephone sound, Hebrew understood
  real.py clean p01           writes clean.wav: one channel, no rumble, no long pauses, even loudness; nothing is computed into the voice
  real.py add p01 --sex f --age adult     sends clean.wav to ElevenLabs and enters the person into voices_eleven.json. Refuses without consent and while "real_people" there is not true
  real.py remove p01          the person has changed his mind: voice at ElevenLabs, entry, folder and all lines go
The folder holds personal data and is not in git. Nobody's name leaves this computer: at ElevenLabs the voice is called p01."""
import argparse, glob, json, os, re, shutil, subprocess, sys, tempfile
import numpy as np
import make, tape
HOME, CONF = os.environ.get('SPEECH_PEOPLE', make.ROOT+'/.voice/people'), make.HERE+'/voices_eleven.json'
MUST = dict(adult='is 18 or older', game='the voice may speak for invented characters in the game, also lines the person never said', service='the recording is sent to ElevenLabs, which makes the voice', public='the game may be public one day', stop='knows that the voice is taken out again at any time on request')
SAY = 'אני מעל גיל שמונה עשרה. זו ההסכמה שלי: הקול שלי ידבר בשם דמויות מומצאות במשחק, גם משפטים שלא אמרתי. ידוע לי שההקלטה נשלחת לשירות שיוצר ממנה קול, ושאפשר לבקש להוציא את הקול בכל רגע.'
READ = '''קודם משפט ההסכמה, בקובץ נפרד בשם consent:
{say}

ואז שתי דקות בקובץ בשם voice. לא להקריא, לספר. כמו לחבר בטלפון:
- מה עשית היום מהבוקר, ומה עצבן אותך.
- ויכוח על חניה: מה הוא אמר, מה אמרת, איך זה נגמר.
- איך מגיעים מהבית שלך לים, עם כל הפניות.
- משהו שהצחיק אותך השבוע.
לא לצעוק ולא ללחוש: המערכת לומדת את הקול הרגיל, את הכעס ואת הצחוק עושים אחר כך.

חדר קטן ושקט, בלי מזגן ובלי מוזיקה, טלפון במרחק של כף יד וחצי מהפה, לא לגעת בו. לשלוח כקובץ, לא כהודעה קולית בוואטסאפ.
'''
def folder(p):
    if not re.fullmatch(r'p\d\d', p): sys.exit('a number like p01, never a name')
    return f'{HOME}/{p}'
def find(d, name): return next((f for f in sorted(glob.glob(f'{d}/{name}.*')) if f.lower().endswith(('.wav', '.m4a', '.mp3', '.flac', '.ogg', '.opus', '.aac', '.webm', '.mp4'))), None)
def consent(d):
    """what is missing before anything may be sent"""
    c = make.load(d+'/consent.json', {}); W = [f'not agreed: {t}' for k, t in MUST.items() if c.get(k) is not True]
    return W+([] if re.fullmatch(r'20\d\d-\d\d-\d\d', str(c.get('date'))) else ['no date'])+([] if find(d, 'consent') else ['no recording of the sentence of consent'])
def sound(f, sr=44100):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True)
    if p.returncode: sys.exit('cannot read '+f+': '+p.stderr.decode()[:200])
    return np.frombuffer(p.stdout, 'f4').copy(), sr
def measure(x, sr):
    S, gap = tape.spans(x, sr); talk = sum(e-s for s, e in S)/sr; X = np.zeros(2049)
    for i in range(0, len(x)-4096, 4096*4): X += np.abs(np.fft.rfft(x[i:i+4096]*np.hanning(4096)))**2
    f = np.fft.rfftfreq(4096, 1/sr); L = 10*np.log10(X+1e-12); top = float(f[np.where(L > L[(f > 300) & (f < 3000)].max()-62)[0].max()]); F = tape.frames(x, sr); fall = []
    for (s, e), (s2, _) in zip(S, S[1:]):                                # echo: how long the sound takes to sink by 20 dB after a word
        i = int(e/sr*100)-8; w = F[i:min(i+60, int(s2/sr*100))]
        if len(w) > 30: low = np.where(w < w[:6].max()-20)[0]; fall.append((low[0] if len(low) else len(w))/100)
    return dict(minutes=len(x)/sr/60, talk=talk, noise=gap, clipped=int((np.abs(x) > .995).sum()), top=top, echo=float(np.median(fall)) if fall else 0.)
def check(d):
    f = find(d, 'voice') or sys.exit(f'no recording: put it into {d} as voice.wav or voice.m4a'); x, sr = sound(f); m = measure(x, sr); W = []
    if m['talk'] < 60: W.append(f"only {m['talk']:.0f} s of speech, two minutes are good, one is the least")
    if m['noise'] < 30: W.append(f"noise in the room, only {m['noise']:.0f} dB under the voice; 40 are good")
    if m['clipped'] > 20: W.append('too loud, the sound breaks: hold the telephone further away')
    if m['top'] < 9000: W.append(f"nothing above {m['top']/1000:.0f} kHz, as in a voice message: ask for the file itself")
    if m['echo'] > .32: W.append(f"echo ({m['echo']:.2f} s): a smaller room with curtains, or closer to the telephone")
    try:
        import asr; S, _ = tape.spans(x, sr); s = S[len(S)//2][0]; t = asr.zip_(asr.r16(x[s:s+12*sr], sr)); n = len(re.findall('[א-ת]+', t))
        if n < 10: W.append('the recogniser hardly understands any Hebrew')
    except Exception as e: W.append('understood or not: could not be tried here ('+type(e).__name__+')')
    print(f"{m['minutes']:.1f} minutes, {m['talk']:.0f} s of speech, noise {m['noise']:.0f} dB below, highest tone {m['top']/1000:.0f} kHz, echo {m['echo']:.2f} s"); print('\n'.join('- '+w for w in W) or 'good enough'); return not W
def clean(d):
    from scipy.signal import butter, sosfiltfilt; x, sr = sound(find(d, 'voice') or sys.exit('no recording')); x = sosfiltfilt(butter(4, 65, 'high', fs=sr, output='sos'), tape.declip(x)).astype('f4'); x = tape.level(tape.trim(x, sr, keep=.9, gap=.6), sr, -20)[:int(175*sr)]
    import soundfile as sf; sf.write(d+'/clean.wav', x, sr, subtype='PCM_16'); print(f'clean.wav, {len(x)/sr:.0f} s'); return d+'/clean.wav'
def curl(*a, form=()):
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run(['curl', '-sS', '-m', '170', '-o', t+'/b', '-w', '%{http_code}', *form, *a], capture_output=True, text=True); return r.stdout[-3:], open(t+'/b').read() if os.path.exists(t+'/b') else r.stderr
def add(p, d, a):
    import engine_eleven as M; W = consent(d); t = open(CONF).read(); c = json.loads(t)
    if c.get('real_people') is not True: W.append('"real_people": true is missing in voices_eleven.json: it is written there only after the owner has said yes')
    if p in c['people']: W.append('is already a voice of the game')
    if not os.path.exists(d+'/clean.wav'): W.append('no clean.wav yet')
    s = {} if W else M.call('v1/user/subscription')[0]
    if s and s.get('voice_slots_used', 0) >= s.get('voice_limit', 0): W.append('no place left in the plan')
    if W: sys.exit('nothing was sent:\n- '+'\n- '.join(W))
    code, b = curl(M.API+'v1/voices/add', form=['--form-string', 'name='+p, '--form-string', 'remove_background_noise=false', '-F', f'files=@{d}/clean.wav;type=audio/wav'])
    if code != '200': sys.exit(f'refused: {code} {b[:300]}')
    v = json.loads(b)['voice_id']; i = t.rindex('}', 0, t.rindex('}')); t = t[:i].rstrip()+f',\n  "{p}":  {{ "voice": "{v}", "name": "a real person, {p}" }}\n'+t[i:]; json.loads(t); open(CONF, 'w').write(t)
    print(f"{p} is a voice now. Line for cast.py:\n_p('{p}', '{a.sex}', '{a.age}', 'how this person sounds', 'roles from game/data/dialogue/cast.js')\nThen one sentence as a test: make.py say {p} 'משפט'")
def remove(p, d):
    import engine_eleven as M; t = open(CONF).read(); c = json.loads(t); v = c['people'].get(p, {}).get('voice')
    if v:
        code, b = curl('-X', 'DELETE', M.API+'v1/voices/'+v)
        if code != '200': sys.exit(f'the voice could not be deleted: {code} {b[:300]}')
        t = re.sub(rf',?\n  "{p}":[^\n]*', '', t); t = re.sub(r',(\s*\}\s*\})', r'\1', t); json.loads(t); open(CONF, 'w').write(t)
    F = make.WORK+'/state.json'
    with make.alone(F):
        S = make.load(F, {}); gone = [n for n in S if n.split('|')[1] == p]
        for n in gone: k = S.pop(n)['key']; [os.path.exists(q) and os.remove(q) for q in (f'{make.WORK}/raw/{k}.flac', f'{make.WORK}/raw/{k}.json')]
        make.save(F, S)
    shutil.rmtree(d, ignore_errors=True); print(f'{p}: voice, entry, folder and {len(gone)} lines are gone. Take his row out of cast.py and run make.py pack --all, so that no file of the game holds him any more')
def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('do', choices='new check clean add remove'.split()); q.add_argument('person'); q.add_argument('--sex', choices='mf', default='m'); q.add_argument('--age', choices=('young', 'adult', 'old'), default='adult'); a = q.parse_args(); d = folder(a.person)
    if a.do == 'new':
        os.makedirs(d, exist_ok=True); os.path.exists(d+'/consent.json') or make.save(d+'/consent.json', {**{k:False for k in MUST}, 'date':''}, indent=1); open(d+'/read.txt', 'w').write(READ.format(say=SAY)); print(d, '\nconsent.json: write true behind each point the person agrees to\n'+'\n'.join(f'  {k}: {t}' for k, t in MUST.items()))
    elif a.do == 'check': sys.exit(0 if check(d) else 1)
    elif a.do == 'clean': clean(d)
    elif a.do == 'add': add(a.person, d, a)
    else: remove(a.person, d)
if __name__ == '__main__': main()
