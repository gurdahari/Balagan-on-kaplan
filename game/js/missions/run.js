// One mission being played: its people and vehicles, the current step, limits, checkpoints. The steps themselves are described in data/missions, their rules in steps.js.
import { t } from '../core/i18n.js';
import { clamp, dist2 } from '../core/util.js';
import { Actor, Ride } from './actors.js';
import { KIND } from './steps.js';
import { make } from './props.js';
import { walk, show } from './nav.js';
import { COL } from './marks.js';
import { clock } from './panel.js';
import { PLACES } from '../../data/missions/places.js';
/** a thing that stands in the world */
class Thing {
  constructor(ms, o) { const g = ms.g; this.ms = ms; this.d = o; this.x = o.x; this.z = o.z; this.yaw = o.yaw || 0; this.kind = o.thing; this.o = make(g, o.thing); this.o.rotation.y = this.yaw; if (o.s) this.o.scale.setScalar(o.s); g.R.scene.add(this.o); this.set(); }
  /** on the ground that is there; far away the street comes later (tick calls again when its quarter has loaded) */
  set() { const g = this.ms.g, o = this.d, T = g.city.T(this.x, this.z), f = o.y ?? g.phys.floor(this.x, this.z, T+2, 5); this.y = f ?? T+.14; this.air = f === null || g.quarters.blind(this.x, this.z); this.o.position.set(this.x, this.y+(o.up || 0), this.z); if (o.solid && !this.air && !this.box) this.box = g.phys.prop('box', [this.x, this.y+o.solid[1], this.z, ...o.solid], this.yaw); }
  get head() { return this.y+1; } gone() { this.o.removeFromParent(); if (this.box) this.ms.g.phys.drop(this.box); this.box = null; }
}
export { Thing };
export class Run {
  constructor(ms, M) { this.ms = ms; this.g = ms.g; this.M = M; this.A = {}; this.F = {}; this.X = new Map(); this.guards = []; this.i = -1; this.cp = 0; this.T = 0; this.dents = 0; this.shots = 0; this.tries = 0; this.rows = []; this.bonus = M.pay || 0; this.sys = new Map(); }
  /** something of the mission that lives by itself: { update(dt), gone() }; disappears with the mission or when a checkpoint is restored */
  with(k, o) { this.without(k); this.sys.set(k, o); return o; }
  without(k) { this.sys.get(k)?.gone?.(); this.sys.delete(k); }
  get(k) { return this.sys.get(k); }
  loop(k, name, o) { const h = this.g.sound.loop(name, o); return this.with(k, { h, gone() { h.stop(.6); } }); }
  // ------------------------------------------------------------------ where things are
  /** name of a person, vehicle or place, coordinates or a function -> { x, z, yaw } */
  at(r) { if (typeof r === 'function') r = r(this); if (r === 'me') return this.g.player.pos; if (typeof r === 'string') { const a = this.A[r]; if (a) return a; const p = PLACES[r]; if (!p) throw new Error('place '+r); return { x:p[0], z:p[1], yaw:p[2] || 0, y:p[3] }; } if (Array.isArray(r)) return { x:r[0], z:r[1], yaw:r[2] || 0, y:r[3] }; return r; }
  /** places on the way of a computer driver: one name or a list */
  path(p) { return (typeof p === 'string' || typeof p[0] === 'number' ? [p] : p).map(q => { const a = this.at(q); return [a.x, a.z]; }); }
  /** text in the language of the player */
  txt(o, v) { return t(o, v); }
  dist(r) { const a = this.at(r), p = this.g.player.pos; return Math.hypot(a.x-p.x, a.z-p.z); }
  level(r) { const a = this.at(r); return a.y === undefined ? 0 : Math.abs(a.y-this.g.player.pos.y); }
  // ------------------------------------------------------------------ people and vehicles
  spawn(S) { for (const k in S) { this.drop(k); const o = S[k], p = this.at(o.at || 'me'), q = { ...o, x:p.x, z:p.z, yaw:o.yaw ?? p.yaw ?? 0, y:o.y ?? (o.at && (Array.isArray(o.at) || typeof o.at === 'string' && !this.A[o.at]) ? p.y : undefined) }; const a = this.A[k] = o.car ? new Ride(this.ms, k, q) : o.thing ? new Thing(this.ms, q) : new Actor(this.ms, k, q); if (o.load) for (const l of o.load) a.put(...l); if (o.in) a.board(this.A[o.in[0]], o.in[1]); } }
  drop(k) { const a = this.A[k]; if (!a) return; a.gone(); delete this.A[k]; this.ms.marks.clear('a:'+k); }
  /** the mission is done with it, but the player may still see it (step: free:[names]) */
  free(k, quiet) { const a = this.A[k]; if (!a) return; if (quiet) return this.drop(k); this.ms.part(a); delete this.A[k]; this.ms.marks.clear('a:'+k); }
  clear() { for (const k of [...this.sys.keys()]) this.without(k); for (const k of Object.keys(this.A)) if (!(this.A[k] instanceof Ride)) this.drop(k); for (const k of Object.keys(this.A)) this.drop(k); this.guards.length = 0; for (const k of this.X.keys()) this.ms.panel.unstat(k); this.X.clear(); this.ms.panel.wipe(); this.ms.panel.beat(null); this.ms.marks.wipe('r:'); this.ms.marks.wipe('a:'); this.carry(null); this.g.route = null; }
  /** the player carries something with both hands: no running, no fighting */
  carry(kind) { const H = this.g.player.hero; H.wear = H.wear.filter(w => !w.mi); this.load = kind; if (kind) { const w = [kind, 'chest', [0, kind === 'mi_speaker' ? -.12 : -.10, .34]]; w.mi = 1; H.wear.push(w); H.an.layer('arms', 'carry', { mask:'arms', fade:.25 }); } else H.an.layer('arms', null, { mask:'arms', fade:.25 }); }
  // ------------------------------------------------------------------ meters: bars that rise or fall while playing
  /** o: { label, v, rate per second, col, low: text of the failure at zero, full, show } */
  meter(k, o) { this.X.set(k, { v:1, rate:0, ...this.X.get(k), ...o }); return this.X.get(k); }
  add(k, d) { const q = this.X.get(k); if (q) q.v = clamp(q.v+d); }
  unmeter(k) { this.X.delete(k); this.ms.panel.unstat(k); }
  // ------------------------------------------------------------------ steps
  /** what a step changes in the world; done again without a sound when a checkpoint is restored */
  fx(s, quiet) { const g = this.g; if (s.hours !== undefined || s.weather) g.sky.set(s.hours, s.weather); if (s.free) for (const k of s.free) this.free(k, quiet); if (s.drop) for (const k of s.drop) this.drop(k); if (s.spawn) this.spawn(typeof s.spawn === 'function' ? s.spawn(this) : s.spawn); if (s.set) Object.assign(this.F, s.set); if (s.meter) for (const k in s.meter) s.meter[k] ? this.meter(k, s.meter[k]) : this.unmeter(k); if (s.fx) s.fx(this, quiet); if (s.music !== undefined) this.ms.music(s.music); if (s.cars !== undefined) g.cars.density = s.cars; if (s.unload) this.carry(null); }
  /** 1 at the first attempt, less after every failure: eyes get slower, clocks longer, pursuers a little lazier */
  get ease() { return Math.max(.52, 1-.16*this.tries); }
  start(from = 0) { const p = this.g.player.pos; this.g.scenes?.alarm?.(p.x, p.z, 45, 'mission'); this.i = from-1; this.spares = 2; this.next(true); }
  /** a step with `dark` begins behind a short black-out: time passes, people have taken their places */
  next(now) { const L = this.M.steps; if (this.s) { const s = this.s; KIND[s.k].stop?.(this, s); s.after?.(this); this.s = null; this.mem = null; this.sign(null); this.ms.panel.unstat('time'); if (this.over) return; } this.i++; while (L[this.i]?.if && !L[this.i].if(this)) this.i++; const s = L[this.i]; if (!s) { this.ms.win(); return; } if (s.dark && !now) { this.t = 0; this.ms.cover(() => { if (this.ms.run === this && !this.over) this.begin(s); }); return; } this.begin(s); }
  begin(s) { this.s = s; this.t = 0; this.eyes = 0; this.left = (typeof s.time === 'function' ? s.time(this) : s.time || 0)*(2-this.ease); this.home = null; this.goalT = undefined; if (s.cp) this.cp = this.i; this.fx(s); if (s.say) this.ms.talk.say(typeof s.say === 'function' ? s.say(this) : s.say); this.goal(s.goal); const B = this.mem?.i === this.i ? this.mem : null; if (B) { B.t = 0; if (this.left) this.left = Math.max(B.left, this.left*.2)+20; for (const [k, v] of B.X) { const q = this.X.get(k); if (q) q.v = Math.max(v, .6); } } KIND[s.k].start?.(this, s); if (s.cp) { for (const k in this.A) { const c = this.A[k]; if (c instanceof Ride && c.o.need && c.c.v) { c.c.v.health = c.last = Math.max(.85, c.c.v.health); c.c.v.power = 1; } } this.ms.saved(); } }
  goal(g, v) { const x = typeof g === 'function' ? g(this) : g; const text = x ? t(x, v) : ''; if (text !== this.goalT) { this.goalT = text; this.g.hud.objective(text); } }
  /** put the world back to the last checkpoint */
  /** where an attempt from step i begins */
  spot(i = this.again) { const s = this.M.steps[i], B = this.mem?.i === i ? this.mem : null, C = B ? { in:s.in, put:B.put } : s.cp === true ? {} : s.cp || {}, r = C.in ? C.put?.[C.in] : C.at || this.M.at; return r ? this.at(r) : null; }
  restore(i = this.again) { const R = this.g.rally; if (R?.on && !this.M.rally) R.stop(); this.J = null; this.offer = false; const L = this.M.steps, s = L[i], B = this.mem?.i === i ? this.mem : null, C = B ? { in:s.in, put:B.put } : s.cp === true ? {} : s.cp || {}, P = this.g.player; this.over = false; this.s = null; this.guards.length = 0; this.i = -1; this.zone = null; if (P.car) P.leaveNow(); this.ms.alive(); this.clear(); this.F = {}; this.ms.start0(this.M); for (let k = 0; k < i; k++) { const q = L[k]; if (q.if && !q.if(this)) continue; this.fx(q, true); q.after?.(this, true); } for (const k in C.put || {}) { const a = this.A[k], p = this.at(C.put[k]); if (a instanceof Ride) a.place(p.x, p.z, p.yaw || 0); else if (a) { a.p.x = p.x; a.p.z = p.z; a.p.yaw = p.yaw || 0; a.p.y = undefined; } } let at = this.at(C.at || this.M.at); for (const k in this.A) { const a = this.A[k]; if (a instanceof Actor && a.p && !a.car && dist2(a.x, a.z, at.x, at.z) < 1.4) { at = { x:a.x+Math.sin(a.yaw)*1.8, z:a.z+Math.cos(a.yaw)*1.8, yaw:a.yaw+Math.PI }; break; } } if (C.in) { const c = this.A[C.in]; this.ms.road(c.x, c.z); P.enter(c.c, true); } else this.ms.stand(at.x, at.z, at.yaw || 0, at.y); this.g.rig.yaw = C.in ? this.A[C.in].yaw : at.yaw || 0; this.g.rig.pitch = .12; this.g.rig.cut(); }
  use() { return this.ms.g.input.press('use'); }
  /** average worth of the photographs, 0..100; stays when a checkpoint is restored */
  get points() { const L = Object.values(this.pics || {}); return L.length ? Math.round(L.reduce((a, b) => a+b, 0)/L.length) : 0; }
  /** where the next attempt begins: the checkpoint, or the last good place of a chase */
  get again() { return this.mem && this.mem.i >= this.cp ? this.mem.i : this.cp; }
  /** how often the player has failed from the present checkpoint: some missions send help after the third time */
  get flops() { return this.flopI === this.cp ? this.flopN : 0; }
  fail(why) { if (this.over) return; this.flopN = this.flops+1; this.flopI = this.cp; this.over = true; this.ms.lost(why); }
  // ------------------------------------------------------------------ signs for the player
  ring(r, o = {}) { const a = this.at(r); this.ms.marks.set('r:goal', { shape:'ring', x:a.x, z:a.z, y:a.y !== undefined && !(a instanceof Actor || a instanceof Ride) ? a.y : undefined, r:o.r || 1.5, h:o.h || 1.6, col:o.col || COL.goal }); this.to = a; this.tc = o.col || COL.goal; }
  arrow(k, col = COL.friend) { const a = this.A[k]; if (a) this.ms.marks.set('a:'+k, { shape:'arrow', x:a.x, y:a.head+.12, z:a.z, col }); }
  sign(k) { this.ms.marks.clear('r:goal'); this.ms.marks.wipe('a:'); this.to = null; if (k) this.arrow(k); }
  /** way on the small map; only calculated anew when it matters */
  way(r, o = {}) { const g = this.g, a = r && this.at(r), p = g.player.pos, T = g.time; if (!a) { g.route = null; this.wy = null; return; } const w = this.wy; if (w && T < w.t && Math.hypot(w.x-a.x, w.z-a.z) < 12 && w.car === !!g.player.car) { if (Math.hypot(a.x-p.x, a.z-p.z) < 12) g.route = null; return; } const v = g.player.car?.v, pts = v ? show(g, v, a.x, a.z) : walk(g, p.x, p.z, a.x, a.z); this.wy = { t:T+(o.live ? .9 : 1.7), x:a.x, z:a.z, car:!!v }; g.route = pts ? { pts:v ? pts : [...pts, [a.x, 0, a.z]], col:o.col || '#ffb52e' } : null; }
  // ------------------------------------------------------------------ frame
  tick(dt) {
    for (const o of this.sys.values()) o.update?.(dt); if (this.over || !this.s) return; const g = this.g, ms = this.ms, P = g.player, s = this.s; const live = !ms.scene; const away = live && s.in && !this.A[s.in]?.mine; this.homeT = away ? (this.homeT || 0)+dt : 0; const rest = away && this.homeT < 45 || P.hero.rag || P.up > 0; this.t += dt; if (live) this.T += dt; for (const [k, q] of this.X) { if (live && !this.hush && !rest) q.v = clamp(q.v+q.rate*(q.rate < 0 ? this.ease : 1)*dt); if (live && q.tick && !rest) q.tick(this, q, dt); if (q.label) ms.panel.stat(k, { label:q.label, text:q.text?.(q), v:q.v, col:q.col ? typeof q.col === 'function' ? q.col(q.v) : q.col : q.v < .3 ? '#ff6a4d' : '#ffb52e', warn:q.low ? q.v < .18 : false }); if (q.v <= 0 && q.low) { this.fail(q.low); return; } }
    if (this.left > 0 && live) { if (!rest) this.left -= dt; ms.panel.stat('time', { label:'m_time', text:clock(this.left), warn:this.left < 12 }); if (this.left <= 0) { if (s.out) { s.out(this); this.left = 0; } else { this.fail(s.late || 'm_late'); return; } } }
    for (const k in this.A) { const a = this.A[k]; if (a.air && !g.quarters.blind(a.x, a.z)) a.set(); if (a instanceof Ride) a.forgive(); if (a instanceof Ride && a.o.need && a.c.gone) { this.lostCar = k; this.fail('m_wreck'); return; } if (a instanceof Ride && a.o.need && a.health < .12) { if (this.spares-- > 0) { a.mend(.42); ms.cough(a); } else { this.fail('m_wreck'); return; } } if (a instanceof Actor && a.o.need && a.out && !a.car) { this.fail(a.o.lost || 'm_hurt'); return; } } if (live) for (const q of this.guards) this.watch(q, dt); if (this.over) return; s.bg?.(this, dt); if (this.over || this.s !== s) return;
    // sitting in the right vehicle?
    if (KIND[s.k].away?.(this, s) && s.in && !this.A[s.in]?.mine) { this.next(); return; }
    if (s.in && !this.A[s.in]?.mine) { const r = this.A[s.in]; if (r) { this.home = s.in; this.ms.marks.clear('r:goal'); this.arrow(s.in, COL.friend); this.goal('m_backin', { car:t(r.name || 'm_car') }); this.way(s.in); if (live) this.lookout(s, dt); return; } } else if (this.home) { this.ms.marks.clear('a:'+this.home); this.home = null; this.goalT = undefined; this.goal(s.goal); this.wy = null; }
    if (live) { this.lookout(s, dt); if (this.over || this.s !== s || ms.dark) return; } this.remember(s, dt); if (KIND[s.k].tick(this, s, dt) && !this.over && this.s === s) this.next();
  }
  /** people and things that a step cannot do without */
  needs(s) { return [s.who, s.car, s.with, s.on, s.to, s.from, ...(s.of || []).map(q => q.on)].filter(k => typeof k === 'string' && this.A[k]); }
  /** notices within seconds that the goal is out of reach: somebody is dead or gone, a rally stands in the way, the car lies on its roof or is wedged in, no way leads there, nothing gets nearer. Offers the last good place (E) */
  lookout(s, dt) {
    const J = this.J ||= { t:0 }; if ((J.t -= dt) > 0) return; J.t = .5; const g = this.g, ms = this.ms, P = g.player, p = P.pos; if (J.s !== s) { Object.assign(J, { s, must:this.needs(s), roof:0, jam:0, way:0, idle:0, rally:0, box:null, best:1e9 }); this.offer = false; }
    for (const k of J.must) { const a = this.A[k]; if (a instanceof Actor ? a.out && !a.car : a instanceof Ride && a.c.gone) { const w = t('m_gone', { who:t(a.C || a.name || 'm_car') }); this.fail({ he:w, en:w }); return; } }
    if (g.rally?.on && !this.M.rally && !/evening|rally|scene/.test(s.k)) { if ((J.rally += .5) > 2) this.fail('m_rally'); return; } if (P.hero.rag || !P.alive || P.seq) return;
    const v = P.car?.v, a = this.to; if (v && !v.bike && v.up < .35 && v.speed < 2) { if ((J.roof += .5) >= 3) { J.roof = 0; ms.cover(() => { P.recover(); g.hud.toast(t('m_helped', { car:t(this.A[s.in]?.name || 'm_car') }), 3200); }); } return; } J.roof = 0;
    J.jam = v && v.input.throttle > .3 && v.speed < .8 ? J.jam+.5 : Math.max(0, J.jam-1); const d = a ? Math.hypot(a.x-p.x, a.z-p.z) : 0; J.way = d > 40 && this.wy && !g.route ? J.way+.5 : 0; if (d > 25 && /^(go|enter|collect|carry|talk|race|tow|photo)$/.test(s.k)) { if (d < J.best-8) { J.best = d; J.idle = 0; } else J.idle += .5; } else J.idle = 0;
    const q = s.car && this.A[s.car] || a, far = q && Math.hypot(q.x-p.x, q.z-p.z) > 15; /* shunting back and forth in one place */ if (!v || !far || !J.box || Math.hypot(p.x-J.box[0], p.z-J.box[1]) > 8) J.box = [p.x, p.z, 0]; else if (v.speed < 4 && (v.input.throttle > .3 || v.input.brake > .3)) J.box[2] += .5;
    this.offer = J.jam > 5 || J.box[2] > 9 || J.way > 4 || J.idle > (s.in ? 60 : 120);
  }
  /** is there room for the vehicle here and ten metres ahead: no lamp, tree or planter beside the lane */
  room(p, yaw, c) { const F = this.g.phys, R = F.R, M = this.g.look.model(c.type), a = Math.sin(yaw), b = Math.cos(yaw), q = { x:0, y:Math.sin(yaw/2), z:0, w:Math.cos(yaw/2) }; return !F.w.intersectionWithShape({ x:p.x+a*4, y:(p.y ?? this.g.city.T(p.x, p.z))+1.15, z:p.z+b*4 }, q, new R.Cuboid((M.wid || 1.9)/2+.3, .45, 8), R.QueryFilterFlags.ONLY_FIXED); }
  /** the middle of the lane nearest to a vehicle that has room for it: a good place to begin again, clear of walls and kerbs */
  lane(n, r) { const G = this.g.graph, l = n.l, s = clamp(n.s, Math.min(4, l.len/2), Math.max(l.len-4, l.len/2)); let b = null, bd = 1e9; for (const o of l.off || [0]) { const p = G.at(l, s, o), yaw = Math.atan2(p.dx, p.dz), d = Math.hypot(p.x-r.x, p.z-r.z)+(this.room(p, yaw, r.c) ? 0 : 50); if (d < bd) { bd = d; b = { x:p.x, z:p.z, yaw }; } } return b; }
  /** driving: remembers a good place on the road every few seconds, the next attempt starts there */
  remember(s, dt) {
    if (!s.in || s.k !== 'go' && s.k !== 'chase' || (this.memT = (this.memT ?? 1)-dt) > 0) return; this.memT = 1; const r = this.A[s.in], v = r?.c.v; if (!v || this.t < 6 || this.mem && this.mem.i === this.i && this.t-this.mem.t < 8 || v.up < .85 || v.fallen || v.speed < 2) return;
    const n = this.g.graph.nearest(r.x, r.z, r.y, 5); if (!n) return; const B = { i:this.i, t:this.t, left:this.left, X:[...this.X].map(([k, q]) => [k, q.v]), put:{ [s.in]:this.lane(n, r) } }; if (KIND[s.k].keep?.(this, s, B) !== false) this.mem = B;
  }
  /** somebody on guard: { who, r, wide, seen } - being in front of the eyes fills his attention */
  watch(q, dt) { const a = this.A[q.who], P = this.g.player; if (!a || !a.p) return; const p = P.pos, dx = p.x-a.x, dz = p.z-a.z, d = Math.hypot(dx, dz), f = d ? (dx*Math.sin(a.p.yaw)+dz*Math.cos(a.p.yaw))/d : 1, r = q.r*(P.crouch ? .6 : 1); let see = d < r && f > (q.wide ?? .55) || d < (P.crouch ? 1 : 1.7); if (see && this.g.phys.cast(a.x, a.y+1.6, a.z, dx/d, (p.y+(P.crouch ? .62 : 1.3)-a.y-1.6)/d, dz/d, d-.5) !== Infinity) see = false; q.v = clamp((q.v || 0)+(see ? dt*(1.5-d/r)*(q.k || 1.1)*.8*this.ease : -dt*.35)); if (q.v > .5 && !q.hi) { q.hi = true; q.alert?.(this, q); } else if (q.hi && q.v < .06) { q.hi = false; q.calm?.(this, q); } this.arrow(q.who, q.v > .55 ? COL.foe : q.v > .05 ? COL.goal : COL.next); const top = Math.max(...this.guards.map(e => e.v || 0)); this.ms.panel.stat('eye', { label:'m_eye', v:top, col:top > .55 ? '#ff6a4d' : '#ffb52e', warn:top > .75 }); if (q.v >= 1) { if (this.t < 2) { q.v = .5; return; } if (q.look && this.eyes++ < (q.chances ?? 2)+Math.min(3, this.flops)) { q.v = .5; q.look(this, q, p); return; } a.face(p); if (q.seen) q.seen(this, q); else this.fail(q.lost || 'm_seen'); } }
}
