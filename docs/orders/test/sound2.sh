#!/bin/bash
# mission two with the aid for the balance step: sound2.sh [rounds]
W=/tmp/claude-0/s/565722510795/scratchpad/agents/main; L=$W/m2.log; : > $L; J() { curl -s --max-time ${2:-60} localhost:8790/js -d "$1" | grep -v "^error: Failed" | tail -1; }
curl -s --max-time 95 localhost:8790/reload | tail -1 | cut -c1-120 >> $L; J 'game.started || game.begin(); game.run(5); 1' >> $L
curl -s --max-time 40 localhost:8790/js --data-binary @/home/user/balagan/tools/test/play.js | tail -1 >> $L
J '(()=>{ const B = __bot, act = B.act.bind(B); B.act = function(dt) { const m = game.missions.run; act(dt); if (!m || game.missions.dark || !m.s || m.s.k !== "wait") return; const D = m.get("duo"), p = game.player.pos; if (!D) return; if (m.dist([49,-64.4]) > 6) { this.walk(48.6, -64.6, .5); return; } const q = D.lean, c = (v, a, e) => Math.max(a, Math.min(e, v)); if (Math.abs(q) > .045) { const k = Math.min(1.4, .3+Math.abs(q)*8)*Math.sign(q); this.walk(c(p.x-k, 44.6, 52.6), c(p.z+k, -66.6, -62), .05); } }; return 1; })()' >> $L
J '__bot.go("sound")' >> $L; for i in $(seq 1 ${1:-24}); do r=$(J '__bot.on(500)' 100); echo "$(date -u +%H:%M:%S) $r" | cut -c1-700 >> $L; case "$r" in \"end*|*FAILED*) break;; esac; done; tail -1 $L
