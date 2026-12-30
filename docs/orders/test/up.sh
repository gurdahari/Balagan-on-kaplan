#!/bin/bash
# starts the joined game for my tests: up.sh [query]
W=/tmp/claude-0/s/565722510795/scratchpad/agents/main; curl -s --max-time 5 localhost:8790/quit > /dev/null; sleep 1
(W=960 H=540 timeout 2400 /tmp/claude-0/s/565722510795/scratchpad/bin/slot main node /home/user/balagan/tools/test/live.mjs 8790 "${1:-manual&q=low}" > $W/live.log 2>&1 &)
for i in $(seq 1 25); do sleep 2; grep -qiE "ready|error" $W/live.log && break; done; tail -3 $W/live.log | cut -c1-160
