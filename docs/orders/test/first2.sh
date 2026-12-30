#!/bin/bash
# plays a mission by script in the joined game from a fresh start: first2.sh [id] [rounds]; result in first.log
W=/tmp/claude-0/s/565722510795/scratchpad/agents/main; : > $W/first.log
curl -s --max-time 90 localhost:8790/reload | tail -1 | cut -c1-120 >> $W/first.log
curl -s --max-time 40 localhost:8790/js -d 'game.started || game.begin(); game.run(5); JSON.stringify({started:game.started, state:game.state})' | tail -1 >> $W/first.log
curl -s --max-time 40 localhost:8790/js --data-binary @/home/user/balagan/tools/test/play.js | tail -1 >> $W/first.log; echo >> $W/first.log
curl -s --max-time 40 localhost:8790/js -d "__bot.go(\"${1:-first}\")" | tail -1 >> $W/first.log; echo >> $W/first.log
for i in $(seq 1 ${2:-16}); do r=$(curl -s --max-time 100 localhost:8790/js -d '__bot.on(500)' | grep -v "^error: Failed" | tail -1); echo "$(date -u +%H:%M:%S) $r" | cut -c1-600 >> $W/first.log; case "$r" in \"end*|*FAILED*) break;; esac; done
curl -s --max-time 20 localhost:8790/js -d 'JSON.stringify({errs:window.__errs||null, err:game.err ? String(game.err.stack).slice(0,300) : null, scenes:game.scenes.log?.length, stories:game.minds.stories.length})' | tail -1 >> $W/first.log
