import sys; sys.path.insert(0,'/home/user/balagan/tools/characters'); sys.path.insert(0,'/home/user/balagan/tools')
import build_avatars as BA, avatar_prep as AP, os
W='/tmp/claude-0/s/565722510795/scratchpad/chars/'
for a in sys.argv[1:] or sorted(f[:-4] for f in os.listdir(W+'rawav')):
    m=AP.prepare(a,W+'rawav'); print(a,end=' ')
    try: BA.eye_caps(m)
    except SystemExit as e: print('FAIL',e)
