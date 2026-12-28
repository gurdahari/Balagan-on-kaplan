import re,os,hashlib,json,sys
T='/root/.claude/projects/-home-user/255ca440-c896-558e-aed6-bb981aaa97ff.jsonl'; V=sys.argv[1]; best={}
for l in open(T, errors='replace'):
    if V in l and 'sha256' in l:
        q=dict(re.findall(r'"path":"([^"]+)","size":\d+,"content_type":"[^"]+","sha256":"([0-9a-f]{64})"', l.replace('\\','')))
        if len(q)>len(best): best=q
old=best; print('live files', len(old)); root='/home/user/balagan/build/web'; new={}
for d,_,F in os.walk(root):
    for f in F:
        p=os.path.join(d,f); r=os.path.relpath(p,root)
        if r!='.stage': new[r]=(hashlib.sha256(open(p,'rb').read()).hexdigest(), os.path.getsize(p))
ch=[r for r in sorted(new) if old.get(r)!=new[r][0]]; print('changed', len(ch), round(sum(new[r][1] for r in ch)/1e6,1), 'MB; gone', [r for r in old if r not in new])
print(' '.join(r+':'+str(new[r][1]) for r in ch)); json.dump([{'as':r,'path':root+'/'+r} for r in ch], open('/tmp/claude-0/s/565722510795/scratchpad/gis/pub.json','w'))
