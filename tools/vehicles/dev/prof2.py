import sys; sys.path.insert(0,"/home/user/balagan/tools/vehicles"); import build_vehicle
import bpy, numpy as np, inspect
import panels, boxy, trains
o=panels.panel
def pn(me,f,chart,loop,holes=(),**k):
    a=me.tris; r=o(me,f,chart,loop,holes,**k); fr=inspect.stack()[1]
    if fr.function in ('node','k_window') and k.get('mat',0) in (0,2):
        P=loop.P; print(fr.function,k.get('mat',0),'ext',len(P),'z',P[:,2].min().round(2),P[:,2].max().round(2),'y',P[:,1].min().round(2),P[:,1].max().round(2),'holes',[len(h.P) for h in holes],'faces',len(r[2]),'total',me.tris-a)
        if '-v' in sys.argv and len(P)>60: print(P[:,[2,1]].round(2).tolist())
    return r
boxy.panel=pn
S=trains.spec(sys.argv[1]=='loco'); S['only']=1
c=trains.Coach(S); t=trains.mid_nodes()+trains.end_nodes(-1)+(trains.end_nodes(1) if sys.argv[1]!='loco' else trains.cab_nodes()); root=dict(name='shell',kind='shell',P=c.band,kids=boxy.copytree(t)); c.node(root,'L',False)
print('rows',[(len(r[0]),r[1]) for r in c.R])
