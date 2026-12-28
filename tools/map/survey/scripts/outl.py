import sys; sys.path.insert(0,'/home/user/balagan/tools/map')
import gis,pickle
D={}
for b in gis.layer(513): D.setdefault(b['id_binyan'],[]).append(b)
for i in map(int,sys.argv[1:]):
    for b in D.get(i,[]):
        g=b['g']; x0,y0,x1,y1=g.bounds; n=lambda v:round(v,1) if v is not None else None; gr=(b['min_height'] or 0)
        print(i,'A',round(g.area),'box',[round(v) for v in (x0,y0,x1,y1)],'mean',n(b['dsm_mean']),'max',n(b['dsm_max']),'simplex',n(b['gova_simplex_2019']),'ground',n(gr),'top above ground',n((b['max_height'] or 0)-gr),'fl',b['ms_komot'],'y',b['year'],b['t_sug_mivne'],b['shem_mivne'],'\n    ',[(round(x,1),round(y,1)) for x,y in g.exterior.coords][:-1],'holes',len(g.interiors))
