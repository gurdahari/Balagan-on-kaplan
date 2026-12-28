"""gamecity.py : footprints exactly as the game reads them (read only), cached"""
import sys, os, pickle; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/balagan/tools')
C='/tmp/claude-0/s/565722510795/scratchpad/survey/data/gamecity.pkl'
def city():
    if os.path.exists(C): return pickle.load(open(C,'rb'))
    from pack import read_pack; from shapely.geometry import Polygon
    m,b=read_pack('/home/user/balagan/game/assets/city/city.pack.json'); bm,bn,bv=b['bm'],b['bn'],b['bv'].reshape(-1,2)/20.; ir=iv=0; out=[]
    for k in range(len(bm)):
        nr=int(bn[ir]); ir+=1; rs=[]
        for _ in range(nr): c=int(bn[ir]); ir+=1; rs.append(bv[iv:iv+c]); iv+=c
        p=Polygon(rs[0]); p=p if p.is_valid else p.buffer(0); out.append(dict(k=k,g=p,h=float(bm[k][0]),f=int(bm[k][1]),id=int(b['bid'][k])))
    pickle.dump(out,open(C,'wb')); return out
if __name__=='__main__':
    from shapely.geometry import Point; x,y,r=map(float,sys.argv[1:4]); q=Point(x,y)
    for b in sorted(city(),key=lambda b:b['g'].distance(q)):
        if b['g'].distance(q)>r: break
        print(b['id'],f"h{b['h']:.0f} f{b['f']} A{b['g'].area:.0f}",[(round(a),round(c)) for a,c in b['g'].exterior.coords][:12])
