"""street fronts of a building: which footprint sides face which street, outward compass bearing (0 = north, 90 = east), length"""
import sys, pickle, math, os, json
sys.path.insert(0,'/home/user/balagan/tools/map')
from shapely.geometry import LineString, Point, Polygon
from shapely import STRtree
W='/tmp/claude-0/s/565722510795/scratchpad/survey/data/'
B,A=pickle.load(open(W+'index.pkl','rb')); BY={}
for b in B:
    if b['id'] not in BY or b['g'].area>BY[b['id']]['g'].area: BY[b['id']]=b
if not os.path.exists(W+'roads.pkl'):
    import gis; pickle.dump([(r['t_rechov'].strip(),(r['shem_angli'] or '').strip(),r['g']) for r in gis.layer(507) if r['t_rechov']],open(W+'roads.pkl','wb'))
R=pickle.load(open(W+'roads.pkl','rb')); RT=STRtree([r[2] for r in R]); BT=STRtree([b['g'] for b in B])
def fronts(b,maxd=34,minlen=4.):
    g=b['g'].simplify(.35); c=list(g.exterior.coords); ccw=g.exterior.is_ccw; S={}
    for p,q in zip(c,c[1:]):
        L=math.dist(p,q)
        if L<1.2: continue
        n=((q[1]-p[1])/L,-(q[0]-p[0])/L) if ccw else (-(q[1]-p[1])/L,(q[0]-p[0])/L); m=((p[0]+q[0])/2,(p[1]+q[1])/2); ray=LineString([(m[0]+n[0]*.3,m[1]+n[1]*.3),(m[0]+n[0]*maxd,m[1]+n[1]*maxd)]); best=None
        for j in RT.query(ray):
            x=ray.intersection(R[int(j)][2])
            if x.is_empty: continue
            d=Point(m).distance(x)
            if best is None or d<best[0]: best=(d,R[int(j)])
        if not best: continue
        seg=LineString([(m[0]+n[0]*.3,m[1]+n[1]*.3),(m[0]+n[0]*best[0],m[1]+n[1]*best[0])]); blocked=any(B[int(k)]['g'].intersection(seg).length>1.5 and B[int(k)]['g'].area>60 for k in BT.query(seg))
        if blocked: continue
        br=round(math.degrees(math.atan2(n[0],n[1])))%360; key=(best[1][0],round(br/20)%18); e=S.setdefault(key,dict(street=best[1][0],en=best[1][1],b=[],L=0.,d=best[0])); e['b'].append((br,L)); e['L']+=L; e['d']=min(e['d'],best[0])
    out=[]
    for e in S.values():
        if e['L']<minlen: continue
        x=sum(math.sin(math.radians(b_))*l for b_,l in e['b']); y=sum(math.cos(math.radians(b_))*l for b_,l in e['b']); out.append(dict(street=e['street'],en=e['en'].title(),bearing=round(math.degrees(math.atan2(x,y)))%360,length=round(e['L'],1),setback=round(e['d'],1)))
    return sorted(out,key=lambda e:-e['length'])
if __name__=='__main__':
    for i in sys.argv[1:]:
        b=BY[int(i)]; print(i,[f'{a[0]} {a[1]}' for a in b['addr']][:3],'area',round(b['g'].area)); 
        for f in fronts(b): print('   ',f)
