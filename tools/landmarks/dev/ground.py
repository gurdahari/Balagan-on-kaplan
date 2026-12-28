"""street height around the place as a grid in local coordinates, for the walking test: ground.py id_origin_x id_origin_y h0 out.json x0 y0 x1 y1"""
import sys, json; sys.path.insert(0,'/home/user/balagan/tools/map'); from terrain import T
ox,oy,h0=map(float,sys.argv[1:4]); x0,y0,x1,y1=map(float,sys.argv[5:9]); st=4.; nx=int((x1-x0)/st)+1; ny=int((y1-y0)/st)+1
json.dump(dict(nx=nx,ny=ny,st=st,x0=x0-ox,z0=-(y0-oy),h=[[round(T(x0+i*st,y0+j*st)+.14-h0,3) for j in range(ny)] for i in range(nx)]),open(sys.argv[4],'w'))
