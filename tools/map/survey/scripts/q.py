"""q.py street-substring [n0 n1]  -> buildings of a street; q.py @x,y[,r] -> buildings round a point"""
import sys, pickle
from shapely.geometry import Point
W='/tmp/claude-0/s/565722510795/scratchpad/survey/data/'
B,A=pickle.load(open(W+'index.pkl','rb'))
def show(b,extra=''):
    c=b['g'].representative_point(); a={}
    for s,n,d,*_ in b['addr']: a.setdefault(s,[]).append(n)
    ad='; '.join(f"{s} {','.join(str(v) for v in sorted(set(x for x in n if x is not None)))}" for s,n in a.items())
    print(b['id'],f"@{c.x:.0f},{c.y:.0f}",f"A{b['g'].area:.0f} f{b['f']} y{b['year']} h{(b['dsm'] or 0):.0f}",'pil' if b['pil'] and b['pil']!='לא' else '',b['nm'],'|',ad,'| PRES '+b['pres'][0]+' '+b['pres'][1] if b['pres'] else '',extra)
if __name__=='__main__':
    q=sys.argv[1]
    if q.startswith('@'):
        v=[float(t) for t in q[1:].split(',')]; p=Point(v[0],v[1]); r=v[2] if len(v)>2 else 40
        for b in sorted((b for b in B if b['g'].distance(p)<r),key=lambda b:b['g'].distance(p)): show(b,f"d={b['g'].distance(p):.0f}")
    elif q=='streets':
        import collections
        c=collections.Counter(); en={}
        for b in B:
            for s in {a[0] for a in b['addr']}: c[s]+=1
        for a in A: en[a[2]]=a[5]
        for s,n in c.most_common(): print(n,s,en.get(s))
    else:
        n0=int(sys.argv[2]) if len(sys.argv)>2 else 0; n1=int(sys.argv[3]) if len(sys.argv)>3 else 9999
        L=[]
        for b in B:
            m=[a for a in b['addr'] if q in a[0] and n0<=(a[1] or 0)<=n1]
            if m: L.append((min(a[1] or 0 for a in m),b))
        for n,b in sorted(L,key=lambda t:t[0]): show(b)
