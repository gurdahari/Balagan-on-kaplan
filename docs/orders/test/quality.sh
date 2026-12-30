#!/bin/bash
# the joined game at a higher quality: does it start, do shaders compile, what does it cost: quality.sh <medium|high|ultra>
W=/tmp/claude-0/s/565722510795/scratchpad/agents/main; q=$1; L=$W/q_$q.log; : > $L
curl -s --max-time 5 localhost:8790/quit > /dev/null; sleep 2
(W=960 H=540 timeout 2400 /tmp/claude-0/s/565722510795/scratchpad/bin/slot main node /home/user/balagan/tools/test/live.mjs 8790 "manual&q=$q" > $W/live.log 2>&1 &)
for i in $(seq 1 60); do sleep 2; grep -qiE "ready|error" $W/live.log && break; done; tail -2 $W/live.log | cut -c1-200 >> $L
curl -s --max-time 60 localhost:8790/js -d 'game.started || game.begin(); game.run(20); JSON.stringify({q:game.R.q, state:game.state, people:game.people.list.length, errs:window.__errs||null})' | tail -1 >> $L; echo >> $L
curl -s --max-time 170 "localhost:8790/shot?out=$W/q_${q}_day.png&cam=-560,1.8,-60,-600,3,-20,62,16.5,clear" | tail -1 >> $L
curl -s --max-time 170 localhost:8790/js -d '(async()=>{ const t = performance.now(), n = await game.evening(2026); game.run(30); return JSON.stringify({ n, s:Math.round((performance.now()-t)/1000), errs:window.__errs||null, gl:game.R.r.getContext().getError() }) })()' | tail -1 >> $L; echo >> $L
curl -sS --max-time 170 "localhost:8790/shot?out=$W/q_${q}_rally.jpg&cam=150,2.2,-50,190,1.7,-66,64,20.1,clear" 2>&1 | tail -1 | cut -c1-300 >> $L; echo " curl ${PIPESTATUS[0]}" >> $L; curl -sS --max-time 20 localhost:8790/js -d "1+1" 2>&1 | tail -1 | cut -c1-200 >> $L; tail -3 $W/live.log | cut -c1-300 >> $L; echo done >> $L
