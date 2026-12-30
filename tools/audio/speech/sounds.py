"""Sounds of people without words: a laugh, a sigh, "nu", "oy", a cough. They are heard more often than any sentence, because everybody around reacts with them.
All sounds of one voice are one order (short orders sound worse and cost the same); it is cut at the line breaks between them.
  sounds.py [--max credits] [--voices m1 f3] [--redo n_laugh|m1 ...] [--seed 2]     records what is missing and writes it into state.json; afterwards make.py pack"""
import argparse, collections, sys
import numpy as np
import make, tape

# what stands in the order, loudness in LUFS, shortest and longest length in seconds. The model wants at least one syllable beside a direction in brackets
KINDS = dict(
  laugh=('[laughs hard] חה חה חה חה!', -18, .6, 4), giggle=('[giggles] חי חי חי.', -20, .4, 3), sigh=('[sighs] אוף.', -21, .4, 3), cough=('[coughs] אהם.', -20, .3, 3), yawn=('[yawns] אההה.', -22, .6, 4), sneeze=('[sneezes] אפצ׳י!', -18, .4, 3),
  whistle=('[whistles] פיו!', -20, .2, 3), gasp=('[gasps] הא!', -19, .2, 2), scream=('[screams] אההה!', -15.5, .3, 2.5),
  nu=('נו!', -18, .12, 1.3), wow=('וואלה?', -18, .2, 1.5), aha=('אההה!', -19, .2, 2), tss=('[scoffs] טסס.', -21, .15, 1.8), yo=('יו!', -18, .12, 1.4), oy=('אוי!', -18, .15, 1.5), shh=('שששש!', -21, .2, 2.2), mhm=('אה־הא.', -21, .2, 1.4))
# who makes which sound: men, women, old men, old women
WHO = dict(
  m1='sigh cough yawn gasp sneeze laugh nu wow yo mhm scream', m3='laugh cough nu tss oy mhm', m5='laugh sneeze nu aha oy mhm', m9='sigh yawn nu wow aha mhm', m14='laugh whistle nu wow yo', m15='giggle gasp nu yo oy mhm', m16='yawn sigh aha yo mhm', m18='cough whistle nu tss oy shh', m21='laugh sneeze wow aha', ar_m='laugh gasp scream wow oy mhm',
  f1='laugh gasp nu wow yo mhm', f2='giggle scream wow yo tss', f3='sigh cough yawn gasp sneeze laugh nu wow tss oy shh', f4='laugh scream nu tss oy shh', f6='giggle gasp aha yo mhm', f11='laugh sigh wow tss oy mhm', f12='laugh gasp aha yo mhm', f13='sigh yawn nu tss oy', f15='whistle nu aha shh', ar_f='laugh cough nu wow aha oy',
  ye_m='laugh cough nu aha oy mhm', iq_m='laugh sigh nu wow oy', m8='cough sigh sneeze nu tss oy shh', po_m='yawn gasp aha oy', mo_f='laugh sigh nu wow oy shh cough aha mhm', f8='cough sigh nu aha tss oy mhm', po_f='gasp sneeze wow oy shh', bb_f='laugh yawn nu tss oy')
GAP = '\n'

def units():
    """for the list of all texts: every sound is a "line" with its own fixed voices"""
    return [dict(id='n_'+k, file='sounds', kind='n_'+k, type='sound', who=['neutral'], he=t, sex='any', to='any', age='adult', voices=[v for v, s in WHO.items() if k in s.split()]) for k, (t, *_) in KINDS.items()]
def pieces(x, sr, marks):
    """one order with several sounds -> [from, to] in seconds. The border is the quietest moment around the line break: a loud word often starts a little before its time mark"""
    c, a, b = marks; C, k = [0.], 0; f = tape.frames(x, sr); g = np.convolve(f, np.ones(5)/5, 'same')
    while k < len(c):
        j = k
        while c[k] == '\n' and j+1 < len(c) and c[j+1] == '\n': j += 1
        if c[k] == '\n': lo, hi = max(int((a[k]-.12)*100), int(C[-1]*100)+12), min(int((b[j]+.06)*100), len(g)-1); C.append((lo+int(np.argmin(g[lo:hi]))+.5)/100 if hi > lo+1 else (a[k]+b[j])/2)
        k = j+1
    C.append(len(x)/sr); return [[p, q] for p, q in zip(C, C[1:])]
def main():
    p = argparse.ArgumentParser(); p.add_argument('--max', type=float, default=60); p.add_argument('--voices', nargs='*'); p.add_argument('--redo', nargs='*', default=[]); p.add_argument('--seed', type=int, default=1); p.add_argument('--engine', default='eleven'); a = p.parse_args()
    M, E, conf = make.engine(a); P = make.Purse(conf['limit'], a.max); F = f'{make.WORK}/state.json'; bad = 0
    for v, s in WHO.items():
        S = make.load(F, {}); L = [k for k in s.split() if f'n_{k}|{v}' in a.redo or not a.redo and f'n_{k}|{v}|' not in S]
        if not L or a.voices and v not in a.voices: continue
        try: x, sr, key, info = make.ask(E, P, E.order(v, GAP.join(KINDS[k][0] for k in L), 'turbo', a.seed), f'sounds of {v}')
        except Exception as e: print(v, repr(e)[:200]); bad += 1; continue
        C = pieces(x, sr, info['marks'])
        if len(C) != len(L): print(v, 'cut into', len(C), 'instead of', len(L)); bad += 1; continue
        with make.alone(F):
            S = make.load(F, {})
            for k, c in zip(L, C):
                t, _, lo, hi = KINDS[k]; n = len(tape.trim(tape.rate(x[int(c[0]*sr):int(c[1]*sr)], sr), tape.RATE))/tape.RATE; why = [] if lo <= n <= hi else [f'{n:.2f} s']; S[f'n_{k}|{v}|'] = dict(ok=not why, why=why, text=t, key=key, cut=c, secs=round(n, 3), model='turbo', wrong=0)
            make.save(F, S)
        print(v, 'cost', info.get('cost'), ' '.join(f"{k}:{S[f'n_{k}|{v}|']['secs']:.2f}{'' if S[f'n_{k}|{v}|']['ok'] else '!'}" for k in L), flush=True)
    print('used', P.used, 'ledger', P.spent(), 'refused', bad)
if __name__ == '__main__': main()
