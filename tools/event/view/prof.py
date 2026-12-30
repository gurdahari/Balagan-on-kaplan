import sys, collections; sys.path.insert(0,''+__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..')+''); import kit_event, gear, stages
name=sys.argv[1]; q=int(sys.argv[2]) if len(sys.argv)>2 else 0; cnt=collections.Counter(); n=collections.Counter(); depth=[0]
def tot(K): return sum(len(b.I)//3 for b in K.parts.values())
def wrap(f):
    def g(K,*a,**k):
        if depth[0]: return f(K,*a,**k)
        depth[0]=1; t=tot(K)
        try: return f(K,*a,**k)
        finally: depth[0]=0; cnt[f.__name__]+=tot(K)-t; n[f.__name__]+=1
    return g
for m in (kit_event,gear,stages):
    for k,f in list(vars(m).items()):
        if callable(f) and getattr(f,'__module__','') in ('kit_event','gear','stages') and k not in ('lin','mul','rot','norm','cross','add','arcfn','Kit') and k!=name and not isinstance(f,type):
            w=wrap(f)
            for mm in (gear,stages): 
                if k in vars(mm): setattr(mm,k,w)
try: import street; src=getattr(stages,name,None) or getattr(street,name)
except Exception: src=getattr(stages,name)
K=kit_event.Kit(); K.q=q; K.g='main'; src(K); print('total',tot(K)); 
for k,v in cnt.most_common(24): print('%-14s %6d  x%d'%(k,v,n[k]))
