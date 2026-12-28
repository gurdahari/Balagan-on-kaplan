"""lx.py <out> <level> id variant… : variants of one level side by side; variant = python expression updating q (dict of level settings) e.g. "q['job']['stretch']['head']=3" """
import sys, pickle, copy, numpy as np, os; sys.path.insert(0,'/home/user/balagan/tools/characters')
from pv_common import *
import build_avatars as BA, avatar_mesh as A
from avs import full, face
from PIL import Image as I
out,lv,a=sys.argv[1:4]; S=pickle.load(open(W+f'surf/{a}.pkl','rb')); ims=[]
def body(r,S):
    m=S['m']; BA.write(m,[r],S['c8'],S['a8'],W+'avx',False); return P.body_from_pack(W+f'avx/av_{a}.pack.json',W+f'avx/av_{a}.webp',0)
os.makedirs(W+'avx',exist_ok=True)
for v in sys.argv[4:] or ['0']:
    q=copy.deepcopy(BA.LEVELS['crowd'][int(lv)]); exec(v); r=BA.level(S,W+'mo',**q); b=body(r,S); hd=b.rig.wp[6][1]; hv=b.v[:,1]>hd; print(v,len(r['ix']),'verts on head',hv.sum(),flush=True)
    ims+=[full(b,f'{v[:40]} {len(r["ix"])}',20,'walk_neutral_1',.25,w=200,h=400),full(b,'',200,'cheer_1',.4,w=200,h=400)]+[face(b,'',x,w=230,h=400,fov=26) for x in (0,45,90,180)]
P.sheet(ims,12,W+f'sheets/{out}.png')
