"""which files of build/web differ from the live version of the page, in parts for publish_files: first the new ones (nobody refers to them yet), the changed ones last in one go.  split.py <live version>"""
import json,re,os,sys,hashlib
S='/tmp/claude-0/s/565722510795/scratchpad/gis/'; T='/root/.claude/projects/-home-user/255ca440-c896-558e-aed6-bb981aaa97ff.jsonl'; V=sys.argv[1]; root='/home/user/balagan/build/web'; best={}
L=S+'live.json'  # written after every update: version and hash of every file that is live
if os.path.exists(L) and json.load(open(L))['version']==V: best=json.load(open(L))['files']
else:
  for l in open(T, errors='replace'):
    if V in l and 'sha256' in l:
        q=dict(re.findall(r'"path":"([^"]+)","size":\d+,"content_type":"[^"]+","sha256":"([0-9a-f]{64})"', l.replace('\\','')))
        if len(q)>len(best): best=q
assert best, 'no list of the live version: call list_files first'
new={}
for d,_,F in os.walk(root):
    for f in F:
        p=os.path.join(d,f); r=os.path.relpath(p,root)
        if r!='.stage': new[r]=(hashlib.sha256(open(p,'rb').read()).hexdigest(), os.path.getsize(p))
bad=[r for r in new if r.split('/')[0] in ('dev','backup') or '/.' in r or r.startswith('.')]; assert not bad, bad
SKIP=tuple(sys.argv[2:]); fresh=sorted(r for r in new if r not in best and not (SKIP and r.startswith(SKIP))); ch=sorted(r for r in new if r in best and best[r]!=new[r][0]); gone=[r for r in best if r not in new]
mb=lambda A: round(sum(new[r][1] for r in A)/1e6,1); print('live',len(best),'| stage',len(new),mb(new),'MB | new',len(fresh),mb(fresh),'| changed',len(ch),mb(ch),'| gone',gone[:20])
parts=[]; cur=[]; m=0
for r in fresh:
    s=new[r][1]
    if len(cur)>=250 or m+s>55e6: parts.append(cur); cur=[]; m=0
    cur.append(r); m+=s
if cur: parts.append(cur)
parts.append(ch)
for i,p in enumerate([q for q in parts if q]):
    assert len(p)<=256 and sum(new[r][1] for r in p)<64*1024*1024 and max(new[r][1] for r in p)<32*1024*1024
    json.dump([{'as':r,'path':root+'/'+r} for r in p], open(S+f'pub{i+1}.json','w'), separators=(',',':')); print('part',i+1,len(p),'files',mb(p),'MB')
