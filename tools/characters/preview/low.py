"""low.py <dir>/ <out> ids…: only the coarse level: walking front/side/back plus head from 3 sides"""
from pv_common import *
from avs import full, face
d,out=sys.argv[1:3]; ims=[]
for a in sys.argv[3:]:
    b=P.body_from_pack(W+d+f'av_{a}.pack.json',W+d+f'av_{a}.webp',2)
    ims+=[full(b,a,20,'walk_neutral_1',.25,w=200,h=400),full(b,'',110,'walk_neutral_1',.6,w=200,h=400),full(b,'',200,'cheer_1',.4,w=200,h=400)]+[face(b,'',x,w=200,h=400,fov=26) for x in (10,80,170)]
P.sheet(ims,12,W+f'sheets/{out}.png')
