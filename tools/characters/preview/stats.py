from pv_common import *
import avatar_islands as I
for f in sorted(glob.glob('rawav/*.npz')):
    a=os.path.basename(f)[:-4]; m=A.load(f); lab,L=I.islands(m); mats=m['mats']; o=[]
    for k,mn in enumerate(mats):
        Lk=[i for i in L if i['mat']==k]
        if 'body' in mn: o.append(f"body {sum(i['uvarea'] for i in Lk):.2f}"); continue
        if 'head' in mn:
            face=Lk[0]; eyes=[i for i in Lk if i['tris']>60 and abs(abs(i['c'][0])-.032)<.012 and (i['hi3']-i['lo3']).max()<.05]
            mouth=[i for i in Lk if i not in eyes and i is not face and i['hi'][0]<.21 and 1-i['hi'][1]>.59]; rest=[i for i in Lk if i not in eyes and i not in mouth and i is not face]
            o.append(f"face {face['uvarea']:.2f} box {face['lo'][0]:.2f},{1-face['hi'][1]:.2f}..{face['hi'][0]:.2f},{1-face['lo'][1]:.2f} eyes {len(eyes)} {[i['id'] for i in eyes]} mouth {len(mouth)} rest {len(rest)} {sum(i['uvarea'] for i in rest):.2f}")
        else: o.append(f"{mn} n{len(Lk)} {sum(i['uvarea'] for i in Lk):.2f}")
    print(a,'|',' | '.join(o))
