"""The street: chants of both camps, shouted by real voices, on the common beat (125 bpm, 0.48 s a beat, one round = 16 beats = 7.68 s).

  chants.py record [ids]   every voice of the crowd shouts every chant a few times (paid for once, see make.py), the callers call
  chants.py table  [ids]   when every syllable really came, and how far it has to move to sit on the beat
  chants.py build  [ids]   puts the shouts on the beat, multiplies the people and writes game/assets/voice/<id>_near (12), <id> (200), <id>_far (thousands), <id>_call and crowd.json
  chants.py beds           cheers, boos, roar and murmur of the square, made from single shouts and from ordinary recorded lines, under the names the game already uses

Which chant belongs to which rally, its words and the length of call and answer stand in SHOUTS, game/data/rally.js. Here: how it is shouted.
A syllable sits on its beat with the start of its vowel. What has to be longer becomes longer in the vowel, consonants keep their length."""
import argparse, json, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/..']
import tape
from scipy.signal import butter, sosfiltfilt, fftconvolve
BEAT, ROUND, SR = .48, 16, 24000
CROWD = 'm1 m3 m5 m9 m10 f1 f2 f3 f4 f10'.split()
# words with "·" between the syllables; beat = which syllable falls on which beat, counted from the start of call or answer ("|" next beat, "-" rest); n = times in one request; bark = every syllable shouted alone
STREET = {
  'chant_demokratya': dict(ph='d\'e m\'o kQ"\'at j\'a', he='דֶה! מוֹ! קְרַט! יָה!', beat='de|mo|krat|ya', n=2, bark=True),
  'chant_busha': dict(ph="buS'a", he='בּוּ·שָׁה!', beat='- bu|SHA', n=4, bars=.5),
  'chant_kaplan': dict(ph="k'ap l'an", he='קַפּ! לָן!', beat='KAP|lan', n=3, bars=.5, bark=True),
  'chant_dor': dict(ph="hal'onaX'on", he='ה·לא נ·כון!', beat='- ha|LO na|CHON|-', n=3),
  'chant_mefachadim': dict(ph="an'aXnul'omefaXad'im", he='א·נח·נו לא מ·פ·ח·דים!', beat='a NACH|nu LO|me fa cha|DIM', n=3),
  'chant_yehudit': dict(ph="medin'ajehud'it", he='מ·די·נה י·הו·דית!', beat='me di|NA|ye hu|DIT', n=3),
  'chant_bchirot': dict(ph="aXS'av", he='עכ·שיו!', beat='ach|SHAV', n=4),
  'chant_rov': dict(ph="Xosm'imetajal'on", he='חוס·מים את אַ·יָּ·לוֹן!', beat='chos MIM|et|a ya|LON', n=3),
  'chant_eifo': dict(ph="bek'aplan", he='ב·קפ·לן?!', beat='- be|KAP lan|-|-', n=4),
  'chant_reforma': dict(ph='Q"ef\'oQ"mamiSpat\'it', he='ר·פור·מה מש·פ·טית!', beat='re FOR|- ma|mish pa|TIT', n=3),
  'chant_pshara': dict(ph='l\'oQ"ots\'impSaQ"\'a', he='לא רו·צים פש·רה!', beat='LO|ro TSIM|- psha|RA', n=3),
  'chant_ayalon': dict(ph="baajal'on", he='בָּ·אַ·יָּ·לוֹן?!', beat='- ba|a ya|LON|-', n=4),
  'chant_nilachem': dict(ph='\'alhademokQ"\'atja', he='על ה·ד·מו·קרט·יה!', beat='al ha|de mo|KRAT|ya', n=3),
  'chant_lonevater': dict(ph='l\'onevat\'eQ"', he='לא נְ·וַ·תֵּר!', beat='LO|ne va|TER|-', n=3),
  'chant_shutafut': dict(ph="maXlif'imethaSilt'on", he='מח·לי·פים את ה·של·טון!', beat='mach li|FIM et|ha shil|TON', n=3),
}
CALL = {   # only where the call is not what the street shouts; the callers of the two eras are different people
  'chant_tshuva': dict(ph='m\'ahatSuv\'alediktat\'uQ"a', he='מה הת·שו·בה ל·דיק·ט·טו·רה?!', beat='MA hat|shu VA|le dik ta|TU ra', n=2, by=['stage_f', 'm5']),
  'chant_dor': dict(ph='nefalt\'emalhad\'oQ"', he='נ·פל·תם על ה·דור!', beat='ne fal|TEM|al ha|DOR', n=2, by=['f6', 'm1']),
  'chant_bchirot': dict(ph='bXiQ"\'ot', he='בחי·רות!', beat='bchi|ROT', n=3, by=['f4', 'm10']),
  'chant_rov': dict(ph='an\'aXnuhaQ"\'ov', he='א·נח·נו ה·רוב!', beat='a NACH|nu ha|ROV|-', n=2, by=['m10', 'f4']),
  'chant_eifo': dict(ph="'efohajit'em", he='אי·פה ה·יי·תם?!', beat='EI fo|ha yi|TEM|-', n=2, by=['f4', 'm10']),
  'chant_reforma': dict(ph='ha\'amdoQ"\'eS', he='ה·עם דו·רש!', beat='ha AM|-|do RESH|-', n=2, by=['m5', 'f3']),
  'chant_nilachem': dict(ph="nilaX'emnilaX'em", he='ני·ל·חם! ני·ל·חם!', beat='ni la|CHEM|ni la|CHEM', n=2, by=['f2', 'm9']),
  'chant_shutafut': dict(ph="beSutaf'utbeSivj'on", he='ב·שו·ת·פות! ב·שוו·יון!', beat='be shu ta|FUT|be shiv|YON', n=2, by=['f1', 'm3']),
}
CALLER = {'chant_demokratya':'stage_f', 'chant_kaplan':'m9', 'chant_mefachadim':'m5', 'chant_yehudit':'m10', 'chant_pshara':'f3', 'chant_lonevater':'f2'}   # calls that are what the street shouts
SAME = dict(chant_tshuva='chant_demokratya')      # the same answer
CALL_AS = dict(chant_ayalon='chant_eifo')         # the same call

# single shouts for everything between the chants: cheers and boos, later also fear; cut apart and multiplied by chants_mix.py
RAW = {'yay': '[cheering wildly] וווווווּ! [shouting] יֵש! יֵייייי! [cheering] ווּהוּ! כל הכבוד!', 'boo': '[booing loudly] בּוּוּוּז! בּוּוּוּ! [shouting angrily] הֵי! הֵיייי! בּוּז!'}
RAW_BY = 'm1 m3 m6 m9 f1 f2 f4 f10'.split()

def grid(beat):
    """'a NACH|nu' -> [0, .5, 1]"""
    return [b+i/len(w) for b, w in enumerate(q.split(' ') for q in beat.split('|')) for i, s in enumerate(w) if s != '-']
plain = lambda he: he.replace('·', '')
TAG = '[shouting] '
def line(q): return TAG+' '.join([plain(q['he'])]*q['n'])
def starts(he):
    """places of the first letters of all syllables in the plain phrase"""
    out, k, new = [], 0, True
    for c in he:
        if c == '·': new = True; continue
        if c in ' !?.,': new = True; k += 1; continue
        if new: out.append(k); new = False
        k += 1
    return out

def orders():
    """[(chant, 'street' | 'call', person)] in the order of need"""
    from collections import OrderedDict
    out = [(c, 'street', v) for c in ['chant_demokratya', 'chant_busha', 'chant_bchirot', 'chant_yehudit', 'chant_kaplan', 'chant_dor', 'chant_rov', 'chant_mefachadim', 'chant_eifo', 'chant_reforma', 'chant_pshara', 'chant_ayalon', 'chant_nilachem', 'chant_lonevater', 'chant_shutafut'] for v in CROWD+([CALLER[c]] if c in CALLER and CALLER[c] not in CROWD else [])]
    return out+[(c, 'call', v) for c in CALL for v in CALL[c]['by']]
def bank():
    import make, engine_eleven; conf = make.load(HERE+'/voices_eleven.json', {}); return make, engine_eleven.Engine(conf), make.Purse(conf['limit'])
def take(B, c, part, v, pay=True):
    """one request -> (samples, rate, marks) or None"""
    make, E, P = B; q = (STREET if part == 'street' else CALL)[c]; o = E.order(v, line(q), 'v4', 1, .35); f = f'{make.WORK}/raw/{make.sha(o)}.flac'
    if not pay and not os.path.exists(f): return None
    x, sr, k, info = make.ask(E, P, o, f'{c} {part} {v}'); return x, sr, info['marks'], k
def raw(B, kind, v, pay=False):
    """-> samples of the shouts of one kind or None"""
    make, E, P = B; o = E.order(v, RAW[kind], 'v4', 1, .35)
    return make.ask(E, P, o, f'raw {kind} {v}')[0] if pay or os.path.exists(f'{make.WORK}/raw/{make.sha(o)}.flac') else None
def record(a):
    from concurrent.futures import ThreadPoolExecutor; B = bank(); O = [o for o in orders() if not a.ids or o[0] in a.ids]
    if not a.ids or 'raw' in a.ids: [raw(B, k, v, True) for k in RAW for v in RAW_BY]; s0 = B[2].spent(); bad = []
    def one(o):
        try: return o, take(B, *o)
        except Exception as e: bad.append((o, str(e)[:200])); return o, None
    with ThreadPoolExecutor(3) as X: R = list(X.map(one, O))
    print(len([1 for _, r in R if r]), 'of', len(O), 'recordings there,', f'{B[2].spent()-s0:.0f} credits'); [print('!', *b) for b in bad[:9]]

# ---------------------------------------------------------------- when does a syllable begin
def quiet(x, sr, a, z):
    """the quietest moment between a and z, in seconds"""
    a, z = max(0., a), min(len(x)/sr, max(z, a+.02)); f = tape.frames(x[int(a*sr):int(z*sr)], sr, 5); f = np.convolve(f, np.ones(3)/3, 'same') if len(f) > 6 else f; return a+(int(np.argmin(f))+.5)*.005 if len(f) else (a+z)/2
def shouts(B, c, part, v, pay=False):
    """every time the phrase was shouted: [(samples, [start of each vowel in s], how sure in s)]"""
    import align; r = take(B, c, part, v, pay); q = (STREET if part == 'street' else CALL)[c]
    if not r: return []
    x, sr, (C, A, Z), k = r; S = starts(q['he']); n = len(plain(q['he']))+1; out = []; L = len(x)/sr; at = lambda i: A[i] if i < len(A) else L; edge = [0.]
    for j in range(1, q['n']): p = len(TAG)+j*n; edge.append(quiet(x, sr, at(p-2)-.12, at(p)+.12))
    edge.append(L)
    for j in range(q['n']):
        p = len(TAG)+j*n; cut = [edge[j]]+([quiet(x, sr, at(p+S[i]-2)-.05, at(p+S[i])+.12) for i in range(1, len(S))] if q.get('bark') else [])+[edge[j+1]]; ph = q['ph'].split() if q.get('bark') else [q['ph']]; V, sure, a0 = [], 0., cut[0]
        for a, z, f in zip(cut, cut[1:], ph): y = x[int(a*sr):int(z*sr)]; t, e = align.onsets(y, sr, f); V += list(t+a-a0); sure = max(sure, e)
        if len(V) == len(S): out.append((x[int(edge[j]*sr):int(edge[j+1]*sr)], np.maximum.accumulate(np.array(V)+np.arange(len(V))*1e-4), sure))
    return out

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('do', choices='record table build beds'.split()); p.add_argument('ids', nargs='*'); a = p.parse_args()
    if a.do == 'record': record(a)
    else: import chants_mix; getattr(chants_mix, a.do)(a)
