"""lxv.py <level> ids… : builds one level into avx/ and prints counts"""
import sys, pickle, copy, os; sys.path.insert(0,'/home/user/balagan/tools/characters'); W='/tmp/claude-0/s/565722510795/scratchpad/chars/'
import build_avatars as BA, time
for a in sys.argv[2:]:
    S=pickle.load(open(W+f'surf/{a}.pkl','rb')); t=time.time(); r=BA.level(S,W+'mo',**BA.LEVELS['crowd'][int(sys.argv[1])]); BA.write(S['m'],[r],S['c8'],S['a8'],W+'avx',False); print(a,len(r['ix']),len(r['v']),round(time.time()-t,1),flush=True)
