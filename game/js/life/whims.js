// People take the hero for something: he stands about, so somebody queues up behind him or asks him for the bill; he looks up, so they look up; he runs, so somebody runs along;
// he gets out of a parked car, so they give marks. One such thing at a time, seldom, and only what hangs on this place, this hour, this weather: the words come from data/dialogue/whims.js, the choice from the light AI (no line that is true here = nothing happens).
import { dist2 } from '../core/util.js';
const R = Math.random, COOL = { queue:260, staff:170, up:150, run:200, lights:220, park:150, umbrella:200 };
/** which of them happen: the last four have not been seen in the running game yet */
export const DO = { staff:true, queue:true, up:true, run:false, lights:false, park:false, umbrella:false };
export class Whims {
  constructor(g, X) { this.g = g; this.X = X; g.whims = this; this.next = 35; this.cool = {}; this.on = null; this.still = 0; this.up = 0; this.ran = 0; this.car = null; this.drove = 0; this.k = 0; this.n = {}; }
  get L() { return this.g.life; }
  get T() { return this.g.people.time; }
  /** a passer-by who has time; whoever walks alone comes first */
  free(r, f) { const g = this.g, P = g.player.pos, M = g.minds; let b = null, bd = 1e9; for (const p of g.people.near) { if (!/^(walk|stand|watch)$/.test(p.state) || p.group || p.co && (p.co.m.length > 4 || M.deep?.(p)) || p.brain || p.keep || p.mission || p.duty || p.home || p.rag || !p.alive || p.gone || p.crowd !== undefined || p.say > this.T || Math.abs((p.y ?? P.y)-P.y) > 1.5) continue; const D = dist2(p.x, p.z, P.x, P.z), d = p.co ? D*2+20 : D; if (D > r*r || d > bd || D < 1.2 || f && !f(p)) continue; const m = p.act && M?.of(p); if (!m || !M.able(m) || m.act || (m.hurry ?? 0) > .75) continue; b = p; bd = d; } return b; }
  /** sends him to a spot that this.on moves about (minds.follow: he goes beside somebody, here beside a point) */
  send(p, s) { const o = { x:p.x, z:p.z, yaw:p.yaw, v:0, alive:true, gone:false, rag:null, state:'watch' }; this.g.minds.follow(this.g.minds.of(p), { p:o }, s, 0); return o; }
  /** the point walks at the pace of a person who is in no hurry, then stands and looks along yaw */
  lead(o, x, z, yaw, dt, v = 1.45) { const dx = x-o.x, dz = z-o.z, d = Math.hypot(dx, dz), s = Math.min(d, v*dt); if (d > .04) { o.x += dx/d*s; o.z += dz/d*s; } if (d > .5) { o.yaw = Math.atan2(dx, dz); o.v = v; } else { o.yaw = yaw; o.v = 0; } }
  let(p) { const m = this.g.minds?.of(p); if (m?.follow) this.g.minds.let(m); }
  ok(p) { return !p.gone && p.alive && !p.rag && !/down|flee|fight|arrest/.test(p.state); }
  say(p, kind, to = 'player') { return this.ok(p) ? this.L.say(p, kind, 0, to) : 0; }
  /** what he would say if he stood where the hero stands; null = nothing here is worth the way */
  row(p, kind) { const K = this.g.scape?.talk, P = this.g.player.pos, { x, y, z } = p; if (!K) return null; p.x = P.x; p.y = P.y; p.z = P.z; try { return K.L.pick([kind], p, K.ctx(p, 'player'), K.V); } finally { p.x = x; p.y = y; p.z = z; } }
  line(p, q) { return this.ok(p) ? this.g.scape.talk.line(p, q, this.g.player.sex || 'm', 'player') : 0; }
  start(id, o) { const p = o.who[0], P = this.g.player.pos; this.on = { id, t:0, go:p || null, d0:p ? dist2(p.x, p.z, P.x, P.z) : 0, ...o }; if (this.on.d0 < 9) this.on.go = null; this.cool[id] = this.T+COOL[id]; this.n[id] = (this.n[id] || 0)+1; return true; }
  end(pause = 45+R()*55) { const O = this.on; this.on = null; for (const p of O?.who || []) this.let(p); this.next = this.T+pause; }
  can(id) { return DO[id] && this.T > (this.cool[id] || 0); }
  update(dt) {
    const g = this.g, P = g.player; if (!g.minds?.me || !g.people?.list) return; if (this.on) { const O = this.on; O.t += dt; if (O.who.some(p => !this.ok(p)) || !P.alive || g.missions?.scene) this.end(); else { if (O.go && O.t > 6) { const d = dist2(O.go.x, O.go.z, P.pos.x, P.pos.z); if (d > O.d0*.7) return this.end(8); O.go = null; } O.step(O, dt); } }
    const c = P.car; if (c) { this.car = c; this.drove += dt; this.still = this.ran = this.up = 0; } if ((this.k -= dt) > 0) return; this.k = .25; const v = c ? 9 : Math.hypot(P.vx || 0, P.vz || 0), look = g.rig?.pitch ?? 0;
    this.still = v < .25 && !P.sit && !P.seq ? this.still+.25 : 0; this.ran = v > 3.4 && !c ? this.ran+.25 : 0; this.up = this.still && this.sky(look) ? this.up+.25 : 0; const left = !c && this.car; if (left) { this.car = null; const long = this.drove > 5; this.drove = 0; if (long && !this.on && this.can('park') && this.quiet()) this.park(left); return; }
    if (this.on || this.T < this.next || c || !this.quiet()) return; const rain = g.sky.rain > .3, inside = g.rooms?.at || g.landmarks?.zone?.(P.pos.x, P.pos.y+1, P.pos.z)?.indoor;
    if (this.up > 2.4 && !inside && this.can('up') && this.lookUp()) return; if (inside) return; if (this.ran > 4 && this.can('run') && R() < .3 && this.run()) return; if (rain && v < 2.6 && this.can('umbrella') && R() < .25 && this.umbrella()) return; if (this.still > 11 && R() < .16) { if (R() < .6 && this.can('staff') ? this.staff() : this.can('queue') && this.still > 15 && this.queue()) return; } if (this.still > 2 && this.can('lights') && R() < .2) this.lights();
  }
  /** nothing serious is going on */
  quiet() { const g = this.g, P = g.player; return P.alive && !P.f?.busy && !g.missions?.scene && !g.missions?.busy && !g.present?.b && !g.typed?.on && !g.phone?.on && !g.combat?.arms?.cur?.D?.gun && !((g.police?.level ?? g.police?.stars ?? 0) > 0) && P.health > 40; }
  sky(p) { return p < -.22; }
  // ------------------------------------------------------------------ he stands about
  staff() {
    const P = this.g.player, p = this.free(25), q = p && this.row(p, 'wh_staff'); if (!q) return false; const o = this.send(p, 40); return this.start('staff', { who:[p], s:0, step:(O, dt) => { this.lead(o, P.pos.x+Math.sin(P.yaw)*1.25, P.pos.z+Math.cos(P.yaw)*1.25, P.yaw+Math.PI, dt); const d = dist2(p.x, p.z, P.pos.x, P.pos.z);
      if (O.s === 0) { if (O.t > 20) return this.end(20); if (d < 3.2) { const s = this.line(p, q); if (!s) return this.end(15); O.s = 1; O.u = O.t+s+4.5; this.g.present.bind(p, s+4); O.n = this.g.typed?.stats.n; O.d = this.L.me.free; } }
      else if (O.s === 1 && O.t > O.u) { const spoke = this.g.typed?.stats.n !== O.n || this.L.me.free !== O.d; if (!spoke && d < 12) this.say(p, 'wh_staff_no'); O.s = 2; O.u = O.t+2; } else if (O.s === 2 && O.t > O.u) this.end(); } });
  }
  queue() {
    const P = this.g.player, X = P.pos.x, Z = P.pos.z, p = this.free(25), q0 = p && this.row(p, 'wh_queue'); if (!q0) return false; const o = this.send(p, 80); return this.start('queue', { who:[p], s:0, step:(O, dt) => {
      const sx = Math.sin(P.yaw), cz = Math.cos(P.yaw), gone = dist2(P.pos.x, P.pos.z, X, Z) > 2.2; if (!gone) { this.lead(o, P.pos.x-sx*1.2, P.pos.z-cz*1.2, P.yaw, dt); if (O.o2) this.lead(O.o2, P.pos.x-sx*2.2, P.pos.z-cz*2.2, P.yaw, dt); } const near = o.v === 0 && dist2(p.x, p.z, o.x, o.z) < .5;
      if (O.s === 0) { if (O.t > 24 || gone) return this.end(20); if (near) { const s = this.line(p, q0); if (!s) return this.end(15); O.s = 1; O.u = O.t+s+7+R()*6; } }
      else if (O.s < 9 && gone) { this.say(p, 'wh_queue_end'); p.gesture?.('talk_what', { mask:'upper', fade:.2 }); O.s = 9; O.u = O.t+3.2; }
      else if (O.s === 1 && O.t > O.u) { const q = this.free(25); if (q) { O.q = q; O.who.push(q); O.o2 = this.send(q, 50); O.s = 2; O.u = O.t+20; } else O.u = O.t+3; }
      else if (O.s === 2) { if (O.o2.v === 0 && dist2(O.q.x, O.q.z, O.o2.x, O.o2.z) < .5) { const s = this.say(O.q, 'wh_queue2', p); O.s = 3; O.u = O.t+s+.4; } else if (O.t > O.u) O.s = 4; } else if (O.s === 3 && O.t > O.u) { this.say(p, 'wh_queue3', O.q); O.s = 4; } else if (O.s === 9 && O.t > O.u || O.t > 75) this.end(); } });
  }
  // ------------------------------------------------------------------ he looks up
  lookUp() {
    const g = this.g, P = g.player.pos, L = g.people.near.filter(p => p.lookAt && this.ok(p) && !p.crowd && p.state !== 'sit' && dist2(p.x, p.z, P.x, P.z) < 100).slice(0, 4); if (!L.length) return false; const up = p => { p.P?.stop?.(p, 5, p.x+Math.sin(p.yaw), p.z+Math.cos(p.yaw)); p.lookAt(p.x+Math.sin(p.yaw)*9, (p.y ?? 0)+22, p.z+Math.cos(p.yaw)*9, 5); };
    return this.start('up', { who:[], s:0, step:O => { if (O.s === 0 && O.t > .4) { up(L[0]); O.s = 1; O.u = O.t+1.3; } else if (O.s === 1 && O.t > O.u) { const s = this.say(L[0], 'wh_up'); for (const p of L.slice(1)) if (this.ok(p)) up(p); O.s = 2; O.u = O.t+s+.6; if (!s) this.end(20); } else if (O.s === 2 && O.t > O.u) { if (L[1]) this.say(L[1], 'wh_up2', L[0]); this.end(); } } });
  }
  // ------------------------------------------------------------------ he runs
  run() {
    const P = this.g.player, p = this.free(14); if (!p) return false; const o = this.send(p, 16), side = R() < .5 ? .95 : -.95; return this.start('run', { who:[p], s:0, step:(O, dt) => { const v = Math.hypot(P.vx, P.vz); o.x = P.pos.x+Math.cos(P.yaw)*side; o.z = P.pos.z-Math.sin(P.yaw)*side; o.yaw = P.yaw; o.v = v; p.v = Math.max(p.v, Math.min(3.4, v*.8));
      if (O.s === 0 && O.t > .5) { this.say(p, 'wh_run'); O.s = 1; O.u = O.t+5+R()*2; O.w = 0; } else if (O.s === 1) { O.w = v < 1 ? O.w+dt : 0; if (O.t > O.u || O.w > .5 || dist2(p.x, p.z, P.pos.x, P.pos.z) > 120) { this.let(p); p.P?.stop?.(p, 5, P.pos.x, P.pos.z); this.say(p, 'wh_run_end'); O.s = 2; O.u = O.t+4; } } else if (O.s === 2 && O.t > O.u) this.end(); } });
  }
  // ------------------------------------------------------------------ red light
  lights() {
    const g = this.g, P = g.player.pos; let p = null; for (const q of g.people.near) if (q.state === 'walk' && q.wait > 1.2 && !q.go && !q.co && !q.brain && this.ok(q) && q.nxE?.src?.s >= 0 && dist2(q.x, q.z, P.x, P.z) < 170 && (g.minds.of(q)?.funny ?? 0) > .45) { p = q; break; } if (!p) return; const M = g.people.near.filter(q => q !== p && q.lookAt && this.ok(q) && dist2(q.x, q.z, p.x, p.z) < 30).slice(0, 3);
    return this.start('lights', { who:[], s:0, step:O => { if (O.s === 0) { if (!this.L.act(p, 'dancealone', p)) return this.end(20); O.s = 1; O.u = O.t+1.6; } else if (O.s === 1 && O.t > O.u) { this.say(p, 'wh_lights'); for (const q of M) q.lookAt(p.x, (p.y ?? 0)+1.4, p.z, 3); O.s = 2; O.u = O.t+3; } else if (O.s === 2 && O.t > O.u) { for (const q of M) if (R() < .5) q.gesture?.('clap_1', { mask:'upper', fade:.25, once:true }); this.end(); } } });
  }
  // ------------------------------------------------------------------ he has parked
  park(c) {
    if (Math.abs(c.v?.speed ?? 0) > 1 || c.gone || this.g.rally?.on && !this.g.rally.bare) return; const p = this.free(15) || this.g.people.near.find(q => q.speak && this.ok(q) && !q.brain && q.crowd === undefined && q.d2 < 200); if (!p || R() < .3) return; const hurt = (c.v?.damage ?? c.damage ?? 0) > .25 || (c.v?.hp ?? 100) < 70;
    this.start('park', { who:[], s:0, step:O => { if (O.s === 0 && O.t > 1.4) { this.g.present.turn(p, this.L.me, 4); p.P?.stop?.(p, 4, this.g.player.pos.x, this.g.player.pos.z); if (!hurt) p.gesture?.('clap_1', { mask:'upper', fade:.25, once:true }); O.s = 1; O.u = O.t+.7; } else if (O.s === 1 && O.t > O.u) { this.say(p, hurt ? 'wh_park_bad' : 'wh_park'); this.end(); } } });
  }
  // ------------------------------------------------------------------ it rains on him
  umbrella() {
    const g = this.g, P = g.player, wet = !(g.life.held?.get(P)?.id || '').includes('umbrella'), p = wet && this.free(18, q => q.wear?.some(w => /umbrella/.test(w[0]))); if (!p) return false; const o = this.send(p, 34); return this.start('umbrella', { who:[p], s:0, step:(O, dt) => { const v = Math.hypot(P.vx, P.vz); this.lead(o, P.pos.x+Math.cos(P.yaw)*.58, P.pos.z-Math.sin(P.yaw)*.58, P.yaw, dt, Math.max(1.6, v+.6)); if (o.v === 0) o.v = v; const d = dist2(p.x, p.z, P.pos.x, P.pos.z);
      if (O.s === 0) { if (O.t > 16) return this.end(20); if (d < 1.4) { if (!this.say(p, 'wh_umbrella')) return this.end(20); O.s = 1; O.u = O.t+13; } } else if (O.s === 1 && (O.t > O.u || v > 3.6 || d > 16)) { if (d < 30) this.say(p, 'wh_umbrella_end'); O.s = 2; O.u = O.t+2.5; } else if (O.s === 2 && O.t > O.u) this.end(); } });
  }
}
