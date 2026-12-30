// Runs accidents in the page of live.mjs in fast motion and only watches: who was hurt where, who came and when, when the street was free again, what left the ground. Sent there by crash.mjs.
(() => {
  const g = window.game, R = Math.random, D = (ax, az, bx, bz) => Math.hypot(ax-bx, az-bz), X = () => g.combat.crash, r1 = v => Math.round(v*10)/10;
  const C = window.CRASH = {
    out:null, job:null,
    /** streets with enough lanes to stand beside, the longest first */
    streets() { const G = g.graph, m = new Map(); for (const l of G.links) { if (!this.fit(l)) continue; const n = G.names[l.name]?.[0]; if (n) m.set(n, (m.get(n) || 0)+l.len); } return [...m].sort((a, b) => b[1]-a[1]).slice(0, 24).map(q => q[0]); },
    fit(l) { return l.go && !l.low && l.len > 55 && /primary|secondary|tertiary/.test(l.cls); },
    road(name, i) { const G = g.graph, L = G.links.filter(l => this.fit(l) && G.names[l.name]?.[0] === name).sort((a, b) => b.len-a.len); return L[i%Math.max(1, L.length)]; },
    /** the player stands at the side of the street, everything is new around him */
    *stand(l, hours, wx) {
      const P = g.player, q = g.graph.at(l, l.len*(l.sig >= 0 ? .62 : .5), l.w/2+2.4, {}); if (g.state !== 'play') g.begin(); g.sky.set(hours, wx || 'clear'); P.leaveNow?.(); if (!P.alive || P.hero.rag) P.revive(); P.place(q.x, q.z, q.yaw-Math.PI/2); P.health = 100; g.combat.injury.heal(P); g.rig.yaw = q.yaw-Math.PI/2; g.rig.cut?.(); if (g.quarters) { yield g.quarters.need(q.x, q.z, 260); P.place(q.x, q.z, q.yaw-Math.PI/2); } g.heat && (g.combat.heat.v = 0); g.cars.density = 2.4; g.people.density = 1;
      for (const p of [...g.people.list]) if (!p.keep) g.people.remove(p); for (const c of [...g.cars.traffic]) g.cars.remove(c); g.cars.filled = false; g.people.filled = false; g.run(90, 1/30); this.l = l; return [Math.round(q.x), Math.round(q.z)];
    },
    /** the asked accident: o = { street, i, hours, wx, kind, mode:'own'|'drive'|'victim' } */
    start(o) { this.job = this.play(o); this.out = null; this.last = null; return 'started'; },
    /** works for ms milliseconds; null = goes on */
    async step(ms = 7000) { const t = performance.now(); let k = 0; while (performance.now()-t < ms) { const n = this.job.next(); if (n.done) return this.out = n.value; if (n.value) await n.value; else if (++k%3 === 0) await new Promise(r => setTimeout(r, 0)); } return null; }, // the pauses let the quarters of the city load
    *play(o) {
      const K = X(), P = g.player, e0 = (window.__errs || []).length; let at = null, Q = null, tries = 0, T0 = g.time, nat = []; K.whims.only = o.kind || null; let res0 = '';
      for (; tries < 5 && !Q; tries++) {
        const l = this.road(o.street, (o.i || 0)+tries); if (!l) return { ...o, none:'no such street' }; if (o.mode !== 'rally' || tries) at = yield* this.stand(l, o.hours, o.wx); if (o.mode === 'drive') yield* this.wheel(l); const t0 = g.time; K.next = 0; K.wait = 0; let far = 0;
        while (g.time-t0 < 55 && !K.L.length) { if (o.mode === 'drive' || o.mode === 'victim') { K.next = 99; if (g.time > far) { far = g.time+4; this[o.mode](l); } } else { g.rig.yaw += .025; if (tries > 2 && g.time > far && !K.whims.now) { far = g.time+1; K.whims.wide = true; K.whims.start(); res0 = 'wide'; } } g.run(4, 1/30); this.watchAir(); yield; if (o.kind && K.L.length && K.L[0].cause !== o.kind) { const q = K.L[0]; g.run(30, 1/30); nat.push(`${q.cause} ${q.cars.map(A => A.c.type+' '+A.dv.toFixed(1)).join('+')} at ${q.x.toFixed(0)},${q.z.toFixed(0)}`); q.end = true; g.run(3, 1/30); } } Q = K.L[0] || null; if (!Q) { K.whims.now && K.whims.stop(); }
      }
      K.whims.only = null; if (!Q) return { ...o, at, nat, none:'no accident in '+Math.round(g.time-T0)+' s' };
      const l = Q.link, open = l ? l.open.slice() : null, res = { ...o, at, tries, wait:Math.round(g.time-T0), wide:res0, cause:Q.cause, cars:[], dv:0, over:0, nat }; g.cars.density = 1; this.Q = Q; this.air = 0; this.airOf = ''; const seen = new Map(), who = new Set(); let through = 0, jam = 0; const hit = g.people.hit; g.people.hit = function (p, c) { if (Q.t > 6) { res.over++; (res.overBy ||= []).push(`${p.role || p.state}/${p.own || ''} by ${c.duty ? 'service' : c === P.car ? 'player' : c.whim?.k || 'traffic'} ${Math.round(Q.t)}s`); } return hit.call(this, p, c); };
      try {
        while (K.L.includes(Q) && Q.t < 640) { g.run(6, 1/30); this.watchAir(); if (l) { let n = 0; for (const c of g.cars.active) { if (!c.ai || c.link !== l) continue; const s = c.s; if (s < Q.s && c.speed < .5) n++; const b = seen.get(c); if (b !== undefined && b < Q.s && s >= Q.s) through++; seen.set(c, s); } jam = Math.max(jam, n); } for (const v of Q.hurt) who.add(v); this.last = Q; yield; }
        res.cause = Q.cause; res.t = Math.round(Q.t); res.dv = r1(Q.dv); res.cars = Q.cars.map(A => A.c.type+(A.wreck ? '*' : '')); res.hurt = Q.rec.hurt; res.came = Q.rec.came.map(u => u.slice(0, 3)); res.free = Q.rec.free; res.air = r1(this.air); res.airOf = this.airOf; res.jam = jam; res.through = through;
        const t1 = g.time, busy = () => g.combat.crew.L.length || g.combat.rescue.job; while (busy() && g.time-t1 < 12) { g.run(8, 1/30); yield; } res.after = g.combat.crew.L.map(u => u.k+' '+u.mode); if (g.combat.rescue.job) res.after.push('ambulance '+g.combat.rescue.job.k); const M = []; for (const p of g.people.list) if (!p.gone && !p.home && D(p.x, p.z, Q.x, Q.z) < 70 && (p.wound && p.alive || p.rag || p.sore || !p.alive)) M.push(`${p.role || p.av?.name} ${p.state}${p.alive ? '' : ' dead'} ${(p.inj || []).map(e => e.r.id).join('+')}`); res.lying = M; if (g.combat.crew.L.some(u => !u.done)) res.stuck = g.combat.crew.L.filter(u => !u.done).map(u => u.k+' '+u.mode); for (const u of [...g.combat.crew.L]) u.finish(); g.combat.crew.L.length = 0; const J = g.combat.rescue.job; if (J) { if (J.v && !J.v.gone) (res.stuck ||= []).push('ambulance '+J.k); for (const p of J.m) g.people.remove(p); if (J.van && !J.van.lost) J.van.remove(); g.combat.rescue.job = null; }
        if (l && l.open.some((v, i) => v !== open[i]) && !g.rally?.on) res.closed = l.open.map(v => v ? 1 : 0).join(''); const props = Q.props.length; if (props) res.props = Q.props.map(q => q.name).join(' ');
      } finally { g.people.hit = hit; } res.err = (window.__errs || []).slice(e0).map(e => String(e).slice(0, 300)); res.me = Math.round(P.health); return res;
    },
    /** highest car above the ground under it */
    watchAir() { for (const c of g.cars.active) { const v = c.v; if (!v || c.towed || c.away) continue; const y = g.phys.floor(v.x, v.z, v.y+.6, 9) ?? g.city.T(v.x, v.z), h = v.y-y; if (h > this.air && h < 60) { this.air = h; this.airOf = `${c.type} ${c.ai ? 'ai' : c.slot !== undefined ? 'parked' : 'loose'}${c.piled ? ' piled' : ''}`; } } },
    // ---------------------------------------------------------------- the player at the wheel
    *wheel(l) { const P = g.player, K = g.cars, q = g.graph.at(l, 14, l.off[0], {}), c = K.traffic.find(c => c.v && !c.v.bike && !/bus|truck|sherut/.test(c.type)); if (!c) return; const h = g.look.model(c.type), a = Math.atan2(c.v.fx, c.v.fz); c.held = g.time+9; g.run(20, 1/30); P.place(c.v.x+c.v.rx*(h.wid/2+.8), c.v.z+c.v.rz*(h.wid/2+.8), a); P.startEnter(c); for (let i = 0; i < 40 && P.car !== c; i++) { g.run(6, 1/30); yield; } this.mine = P.car; },
    /** behind the next moving car, faster than it, no brake */
    drive(l) { const P = g.player, c = P.car, K = g.cars; if (!c) return; const o = K.active.find(o => o.ai && o.v && !o.v.bike && o !== c && o.speed > 4 && o.s > 24 && o.link.len-o.s > 25 && !/bus|truck/.test(o.type)); if (!o) return; const d = g.look.model(o.type).len/2+g.look.model(c.type).len/2+7, x = o.v.x-o.v.fx*d, z = o.v.z-o.v.fz*d; c.v.setPose(x, g.city.T(x, z)+.3, z, Math.atan2(o.v.fx, o.v.fz)); c.v.setSpeed(o.speed+6.5); o.held = g.time+3; },
    /** suddenly in front of a car */
    victim(l) { const P = g.player; if (P.hero.rag || !P.alive) return; const o = g.cars.active.find(o => o.ai && o.v && !o.v.bike && o.speed > 5.5 && !/bus|truck/.test(o.type)); if (!o) return; const d = g.look.model(o.type).len/2+2.2+o.speed*.12; P.place(o.v.x+o.v.fx*d, o.v.z+o.v.fz*d, Math.atan2(o.v.fx, o.v.fz)+1.57); },
    /** camera for a picture of the scene: distance, height, angle */
    cam(d = 9, h = 3, a = .6, fov = 52) { const Q = this.last || this.Q; if (!Q) return null; const y = Math.atan2(g.player.pos.x-Q.x, g.player.pos.z-Q.z)+a; return [Q.x+Math.sin(y)*d, h, Q.z+Math.cos(y)*d, Q.x, .9, Q.z, fov].map(v => +v.toFixed(2)); },
    state() { const Q = this.last; return Q && { t:Math.round(Q.t), cause:Q.cause, cars:Q.cars.map(A => [A.c.type, A.wreck ? 'wreck' : '', A.left ? 'left' : '', A.towed ? 'towed' : '']), units:Q.units.map(u => [u.k, u.mode, u.rec?.slice?.(1)]), hurt:Q.hurt.length }; },
  };
  return 'ok';
})()
