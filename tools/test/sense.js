// Watches the running street and counts who breaks the eight sentences of docs/SENSE.md. Runs inside the page (sent there by sense.mjs) and only looks: positions, words, motions; it knows nothing of the engines.
(() => {
  const D = (a, b) => Math.hypot(a.x-b.x, a.z-b.z), LEVEL = c => !c ? null : /laugh|dance|hug|kiss|five/.test(c) ? 0 : /angry|argue/.test(c) ? 3 : /shout|shove|jab|hook|kick|punch/.test(c) ? 4 : /excited|what|stressed/.test(c) ? 2 : /talk|listen|g_nod/.test(c) ? 1 : null, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), key = (a, b) => a.id < b.id ? a.id+'_'+b.id : b.id+'_'+a.id;
  class Watch {
    constructor(g) {
      this.g = g; this.R = new Map(); this.P = new Map(); this.n = { parted:0, forced:0, bye:0, cut:0, whole:0, turns:0, still:0, stuck:0, again:0, echo:0, jump:0, vanish:0 }; this.eg = {}; this.lines = 0; this.talk = new Map(); this.heard = new Map(); this.t = 0; this.pairs = 0; this.walkers = 0; this.inco = 0; this.un = []; const W = this, Q = g.people, wrapFn = (o, k, f) => { const own = Object.prototype.hasOwnProperty.call(o, k), b = o[k]; o[k] = function (...a) { return f.call(this, b, a); }; this.un.push(() => { if (own) o[k] = b; else delete o[k]; }); };
      wrapFn(Q, 'remove', function (b, [p]) { W.gone(p); return b.call(this, p); }); const T = g.scape?.talk; if (T) wrapFn(T, 'close', function (b, [S]) { if (S.L.length && !S.phone) { if (S.i < S.L.length) W.bad('cut', S.m[0], `${S.i} of ${S.L.length} lines, ${S.m.map(p => p.state).join('+')}`); else W.n.whole++; } return b.call(this, S); });
      const X = Object.getPrototypeOf(Q.list[0] || {}); if (X.speak) { wrapFn(X, 'speak', function (b, a) { W.said(this, a[0]); return b.apply(this, a); }); wrapFn(X, 'gesture', function (b, a) { W.moved(this, a[0]); return b.apply(this, a); }); wrapFn(X, 'act', function (b, a) { W.moved(this, a[0]); return b.apply(this, a); }); }
    }
    stop() { for (const f of this.un.reverse()) f(); }
    get T() { return this.g.people.time; }
    who(p) { return `${p.sex}${p.id} ${p.state}`; }
    bad(k, p, s) { this.n[k]++; const L = this.eg[k] ||= []; if (L.length < 7) L.push(`${this.T.toFixed(0)}s ${p ? this.who(p) : ''} ${s || ''}`); }
    rec(p) { let r = this.R.get(p); if (!r) this.R.set(p, r = { h:[], hd:null, hs:[], turns:[], still:0, stuck:0, said:new Map(), lv:null, lt:-99, cause:-99, x:p.x, z:p.z }); return r; }
    said(p, text) { if (!text || p.d2 > 45*45) return; this.lines++; const r = this.rec(p), T = this.T; if (r.said.has(text) && text.length > 12) this.bad('again', p, text.slice(0, 40)); r.said.set(text, T); if (p.d2 < 16*16 && text.length > 16) { if (this.heard.has(text) && T-this.heard.get(text) < 600) { this.n.echo++; } this.heard.set(text, T); } }
    moved(p, c) { const l = LEVEL(c); if (l === null) return; const r = this.rec(p), T = this.T; if (r.lv !== null && l-r.lv >= 3 && T-r.lt < 5 && T-r.cause > 6 && !(p.angry > T) && !(p.push > T) && !(p.dodge > T)) this.bad('jump', p, `${r.lv} -> ${c} in ${(T-r.lt).toFixed(1)} s`); r.lv = l; r.lt = T; }
    gone(p) { const c = this.g.R.cam.position, d = Math.hypot(p.x-c.x, p.z-c.z), r = this.R.get(p); if (r && p.shown && d < 88 && !p.inCar && !p.inside && !p.home && p.crowd === undefined && !(p.wentIn > this.T-3)) this.bad('vanish', p, `${d.toFixed(0)} m away, in view`); }
    /** dt seconds have passed */
    look(dt) {
      const g = this.g, T = this.T, N = g.people.near; this.t += dt; let w = 0, c = 0; for (const p of N) {
        if (!p.alive || p.gone || p.crowd !== undefined) continue; const r = this.rec(p), dx = p.x-r.x, dz = p.z-r.z, d = Math.hypot(dx, dz), v = d/dt; r.x = p.x; r.z = p.z; if (p.hp < (r.hp ?? 100) || p.leap || p.rag) r.cause = T; r.hp = p.hp; if (p.state === 'walk' && p.v > .3) { w++; if (p.co?.m?.length > 1 || p.brain && p.mindOf?.follow) c++; }
        // turning round
        if (v > .45 && p.state === 'walk') { const h = Math.atan2(dx, dz); r.hs.push([T, h]); while (r.hs.length > 1 && T-r.hs[0][0] > 4) r.hs.shift(); if (Math.abs(wrap(h-r.hs[0][1])) > 2.45 && T-(r.tt ?? -9) > 4) { r.tt = T; r.hs.length = 0; r.turns.push(T); while (T-r.turns[0] > 60) r.turns.shift(); if (r.turns.length > 2) { this.bad('turns', p, '3 times in a minute'); r.turns.length = 0; } } }
        // standing about
        const why = /sit|post|crowd|down|up|fight|flee/.test(p.state) || p.home || p.keep || p.spot || p.brain || p.co?.m?.length > 1 || p.group || p.arms || p.foe || p.scene || p.own || p.edge && p.nxE?.t && !p.go || p.f?.tense > 0; if (v < .12 && !why) { r.still += dt; if (r.still > 60) { this.bad('still', p, `pose ${p.pose}`); r.still = -120; } } else if (r.still > 0) r.still = 0;
        // walking against something
        if ((p.state === 'walk' || p.state === 'flee') && p.v > .55 && !(p.busy > T)) { if (d < p.v*dt*.3) { r.stuck += dt; if (r.stuck > 1.5) { this.bad('stuck', p, `wants ${p.v.toFixed(1)} m/s`); r.stuck = -8; } } else if (r.stuck > 0) r.stuck = 0; }
      } this.walkers += w; this.inco += c;
      // who is together
      for (let i = 0; i < N.length; i++) { const p = N[i]; if (!p.alive || p.gone || p.crowd !== undefined || p.home) continue; for (let j = i+1; j < N.length; j++) { const q = N[j]; if (!q.alive || q.gone || q.crowd !== undefined || q.home) continue; const d = D(p, q); if (d > 4) continue; const known = p.co && p.co === q.co || p.group && p.group === q.group; let on = known; if (!on && d < 1.35 && p.v > .5 && q.v > .5 && Math.cos(p.yaw-q.yaw) > .9 && Math.abs(p.v-q.v) < .15) { const f = (q.x-p.x)*Math.sin(p.yaw)+(q.z-p.z)*Math.cos(p.yaw); on = Math.abs(f) < .45; } if (!on) continue; const k = key(p, q); let o = this.P.get(k); if (!o) this.P.set(k, o = { p, q, s:0, last:T, known }); if (T-o.last > 3 && !known) o.s = 0; o.s += dt; o.last = T; o.known ||= known; } }
      for (const [k, o] of this.P) { const { p, q } = o; if (p.gone || q.gone || !p.alive || !q.alive) { if (o.s > 6 && p.gone !== q.gone && (p.gone ? q : p).d2 < 60*60 && !((p.gone ? p : q).wentIn)) { const s = p.gone ? q : p; if (s.alive && !s.gone) this.bad('parted', s, 'the other one is gone'); } this.P.delete(k); continue; } const d = D(p, q); if (d < 6.5) { if (T-o.last > 25 && !(p.co && p.co === q.co)) this.P.delete(k); continue; } if (o.s < 8) { this.P.delete(k); continue; } this.pairs++; this.P.delete(k); if (p.bye > T-60 || q.bye > T-60) this.n.bye++; else if (/flee|down|fight/.test(p.state+q.state) || p.rag || q.rag) this.n.forced++; else if (p.co && p.co === q.co) { this.P.set(k, o); if (!o.far) { o.far = T; } else if (T-o.far > 40) { this.bad('parted', p, `lost each other, ${d.toFixed(0)} m, ${p.state}+${q.state}`); this.P.delete(k); } } else this.bad('parted', p, `${d.toFixed(0)} m apart after ${o.s.toFixed(0)} s, other ${q.state}${p.brain || q.brain ? ' brain' : ''}`); }
    }
    report() { const K = this.g.converse?.stats; return { seconds:Math.round(this.t), ...this.n, lines:this.lines, walkersInCompany:this.walkers ? +(this.inco/this.walkers).toFixed(2) : 0, talks:K ? { ...K } : null, eg:this.eg }; }
  }
  /** the busiest pavement of a street */
  const spot = (g, name) => { const G = g.graph, U = g.buildings.units || []; let b = null, bs = -1; for (const l of G.links) { if (!G.names[l.name]?.[0]?.includes(name)) continue; const p = l.P[l.P.length>>1]; let n = 0; for (const u of U) if (Math.hypot(u.x-p[0], u.z-p[2]) < 60) n++; if (n > bs) { bs = n; b = p; } } if (!b) return null; let q = null, bd = 1e9; for (const n of G.pn) { const d = Math.hypot(n.x-b[0], n.z-b[2]); if (n.e.length && d < bd) { bd = d; q = n; } } return q && [q.x, q.z, bs]; };
  window.SENSE = {
    Watch, spot,
    go(name, hours) { const g = window.game, s = spot(g, name); if (!s) return null; g.begin?.(); g.sky.set(hours, 'clear'); g.player.leaveNow?.(); g.player.place(s[0], s[1], 0); g.rig.yaw = 0; g.rig.cut?.(); for (const p of [...g.people.list]) if (!p.keep) g.people.remove(p); g.people.filled = false; g.run(60, 1/30); this.w?.stop(); this.w = new Watch(g); return s; },
    step(sec, dt = 1/30) { const g = window.game, n = 8, t = performance.now(); for (let k = 0; k < sec/(n*dt); k++) { g.rig.yaw += .02; g.run(n, dt); if (g.rig.yaw > Math.PI) g.rig.yaw -= Math.PI*2; this.w.look(n*dt); } return ((performance.now()-t)/1000).toFixed(1); },
  };
  return 'ok';
})()
