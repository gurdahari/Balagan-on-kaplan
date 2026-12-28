"""lxm.py <out> <level> ids… : one level with the current settings, one row per avatar; env VAR = extra settings; env ROWS"""
import sys, pickle, copy, os; sys.path.insert(0,'/home/user/balagan/tools/characters')
from pv_common import *
import build_avatars as BA
from avs import full, face
out,lv=sys.argv[1:3]; ims=[]; os.makedirs(W+'avx',exist_ok=True)
for a in sys.argv[3:]:
    S=pickle.load(open(W+f'surf/{a}.pkl','rb')); q=copy.deepcopy(BA.LEVELS['crowd'][int(lv)]); exec(os.environ.get('VAR','0')); r=BA.level(S,W+'mo',**q); BA.write(S['m'],[r],S['c8'],S['a8'],W+'avx',False); b=P.body_from_pack(W+f'avx/av_{a}.pack.json',W+f'avx/av_{a}.webp',0)
    ims+=[full(b,f'{a} {len(r["ix"])}',20,'walk_neutral_1',.25,w=200,h=400),full(b,'',200,'cheer_1',.4,w=200,h=400)]+[face(b,'',x,w=230,h=400,fov=26) for x in (0,45,90,180)]; print(a,len(r['ix']),flush=True)
P.sheet(ims,int(os.environ.get('COLS',12)),W+f'sheets/{out}.png')
