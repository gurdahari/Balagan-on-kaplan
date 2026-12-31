// The police: patrol cars and motorbikes on the way, officers on foot, the taser, the arrest, the ticket. What they know is kept in heat.js, every number in data/law.js.
import { THREE } from '../render/shared.js';
import { clamp, damp, dampAngle, dist2, wrap } from '../core/util.js';
import { GR } from '../phys/world.js';
import { Driver, start, seen } from './drive.js';
import { goTo } from './brains.js';
import { Force } from './force.js';
import { tr } from './status.js';
import { SQUAD, KIT, MEN, BAIL, TICKETS, FINES, NOTE, PLACES, WORDS } from '../../data/law.js';
const any = L => L[Math.random()*L.length|0], BOYS = ['police_male_01','police_female_01','police_male_07'], at = {}, G0 = { x:0, z:0, car:null, live:false }, V1 = new THREE.Vector3();
export class Police {
  constructor(C) { this.C = C; const g = this.g = C.g; g.police = this; this.sq = []; this.men = []; this.next = 0; this.bust = 0; this.scene = null; this.sh = 0; this.zapT = 0; this.wild = -99; this.wire = null; this.beat = 30; this.no = 0; this.max = MEN[g.R.preset] || 8; this.force = new Force(this); g.on('respawn', () => { this.scene = null; g.player.held = null; for (const S of this.sq) if (S.who === 'player') this.home(S); }); }
  get law() { return SQUAD[this.g.heat.level]; }
  /** officers near enough to give up to (combat.js: help line, touch.js: button) */
  get near() { return this.force.near; }
  // ------------------------------------------------------------------ what they see
  free(x, y, z, X, Y, Z) { const dx = X-x, dy = Y-y, dz = Z-z, l = Math.hypot(dx, dy, dz); return l < .8 || this.g.phys.cast(x, y, z, dx/l, dy/l, dz/l, l-.5, GR.ray) >= l-.5; }
  fit(p) { return p.alive && !p.gone && !p.rag && !p.frozen; }
  /** does anybody in uniform see the player? */
  sees(P) {
    const c = P.car?.v, X = c ? c.x : P.x, Y = (c ? c.y : P.y)+1.2, Z = c ? c.z : P.z, far = (this.g.sky.night ?? 0) > .5 && !c ? .75 : 1; for (const p of this.men) if (this.fit(p) && p.squad.who === 'player' && dist2(p.x, p.z, X, Z) < (62*far)**2 && this.free(p.x, (p.y || 0)+1.6, p.z, X, Y, Z)) return true;
    for (const S of this.sq) if (S.who === 'player' && S.k === 'drive' && dist2(S.D.x, S.D.z, X, Z) < ((c ? 100 : 72)*far)**2 && this.free(S.D.x, S.D.c.y+1.4, S.D.z, X, Y, Z)) return true; return false;
  }
  /** somebody in uniform who sees this place, on duty for whatever reason */
  watch(x, z) {
    const g = this.g, y = g.city.T(x, z)+1.1; for (const p of g.people.near) if (/^police/.test(p.av.id) && this.fit(p) && dist2(p.x, p.z, x, z) < 40*40 && this.free(p.x, (p.y || 0)+1.6, p.z, x, y, z)) return true; for (const S of this.sq) if (S.k !== 'foot' && dist2(S.D.x, S.D.z, x, z) < 55*55 && this.free(S.D.x, S.D.c.y+1.4, S.D.z, x, y, z)) { this.turnTo(S); return true; } return false;
  }
  // ------------------------------------------------------------------ squads
  one(i = this.no++) { const B = this.g.bodies.av, L = BOYS.filter(n => B[n]?.slots), av = L.length ? B[L[i%L.length]] : this.g.people.pick(); return { av, t:Math.random()*4, k:{ tone:.94+Math.random()*.14, girth:0, tint:null, seed:Math.random() } }; }
  send(type, who, o = {}) {
    const g = this.g, T = who === 'player' ? g.heat.last : who || g.player.pos; if (!g.look.has(type)) type = 'police'; const q = start(g, T.x, T.z, o.r0 || 100, o.r1 || 190, type === 'police'); if (!q) return null; const crew = type === 'policebike' ? [this.one()] : [this.one(), this.one()], D = new Driver(g, type, q, { top:o.top || 15, drv:crew[0], mate:crew[1], siren:1 }), S = { who, type, crew, men:[], k:who ? 'drive' : 'patrol', t:0, re:0, bad:0, D, px:0, pz:0, pt:0, st:0, in:0 }; D.c.hush = !who; this.sq.push(S); return S;
  }
  /** a patrol that happens to be near is called to the player */
  turnTo(S) { if (S.who || S.k !== 'patrol' && S.k !== 'leave') return; S.who = 'player'; S.k = 'drive'; S.t = 0; S.D.c.hush = false; S.D.path = null; }
  home(S) { if (S.k === 'leave' || S.k === 'gone') return; S.who = S.who === 'player' ? null : S.who; if (S.k === 'foot') { S.k = 'in'; S.t = 0; S.in = 0; } else if (S.k !== 'in') this.leave(S); }
  leave(S) { const D = S.D, a = Math.random()*6.283; S.k = 'leave'; S.t = 0; S.who = null; D.c.hush = true; D.hunt = D.prey = null; D.top = 11; D.path = null; D.go(D.x+Math.cos(a)*420, D.z+Math.sin(a)*420, 14); }
  /** where the squad wants to go */
  goal(S, dt) {
    const g = this.g, G = G0, H = g.heat, w = S.who; G.car = null; if (w !== 'player') { G.x = w.x; G.z = w.z; G.live = true; return G; } const P = g.player, c = P.car?.v; if (H.seen || !H.search && H.unseen < 3) { G.car = c || null; G.x = c ? c.x : P.x; G.z = c ? c.z : P.z; G.live = H.seen; return G; } G.live = false; const Q = H.search || H.last, R = H.search ? H.search.r*.8 : 20; if ((S.pt -= dt) <= 0 || S.D.there || dist2(S.px, S.pz, Q.x, Q.z) > R*R*1.5) { S.pt = 14; const a = Math.random()*6.283, r = Math.sqrt(Math.random())*R; S.px = Q.x+Math.cos(a)*r; S.pz = Q.z+Math.sin(a)*r; const n = g.graph.nearest(S.px, S.pz, undefined, 60, l => l.go !== false && l.cls !== 'service'); if (n) { const q = g.graph.at(n.l, n.s, 0); S.px = q.x; S.pz = q.z; } } G.x = S.px; G.z = S.pz; return G;
  }
  squad(S, dt) {
    const g = this.g, H = g.heat, D = S.D, c = D.c, L = this.law; S.t += dt; if (D.lost && S.k !== 'gone') { if (c.duty === D) c.duty = null; S.k = 'gone'; if (c.mine && S.who !== 'player') this.stolen(S); }
    switch (S.k) {
      case 'patrol': if (H.level && g.heat.last && dist2(D.x, D.z, H.last.x, H.last.z) < 260*260) { this.turnTo(S); return; } if (!D.path || D.there || D.stuck) { D.stuck = false; D.tries = 0; const a = Math.random()*6.283, P = g.player.pos; D.top = 10.5; D.path = null; D.go(P.x+Math.cos(a)*170, P.z+Math.sin(a)*170, 16); } D.step(dt); if (dist2(D.x, D.z, g.player.pos.x, g.player.pos.z) > 330*330 || g.rally?.on) this.off(S); return;
      case 'drive': {
        if (S.who === 'player' ? !H.level : !S.who || S.who.gone || !S.who.alive) { this.leave(S); return; } const G = this.goal(S, dt), d = Math.sqrt(dist2(D.x, D.z, G.x, G.z)), v = c.v, sp = v ? v.speed : D.speed, run = G.car && G.car.speed > 2.2; D.top = L && S.who === 'player' ? L.top : 16; if ((S.re -= dt) <= 0) { S.re = G.car ? .8 : 1.3; D.go(G.x, G.z, run ? 3 : 10); }
        if (v && d < 58 && G.live) { const h = D.hunt ||= {}; h.x = G.x; h.z = G.z; h.vx = G.car ? G.car.vx : 0; h.vz = G.car ? G.car.vz : 0; h.car = !!run; D.prey = run && L && (S.ram ??= Math.random() < (L.ram || 0)) ? g.player.car : null; } else D.hunt = D.prey = null;
        D.step(dt); if (S.t < 1) return; /* the road ends far from him (a square, a garden): the rest is walked */ S.wt = sp < 1.7 && !run && (D.there || S.t > 40) ? (S.wt || 0)+dt : 0; if (S.wt > 2.5 && d < 170) { S.wt = 0; this.out(S); return; } if (sp < (this.force.out ? 6 : 1.7) && !run && (d < (this.force.out ? 34 : 18) && (!this.force.out || G.live) || D.there && d < 46 || D.stuck && d < 85) && (G.live || Math.random() < dt*.4)) { this.out(S); return; } if (D.stuck) { D.stuck = false; D.tries = 0; D.path = null; if (++S.bad > 3 && !seen(g, D.x, D.z)) this.off(S); } return;
      }
      case 'foot': {
        D.park(); S.men = S.men.filter(p => !p.gone); if (!S.men.length) { S.k = 'gone'; c.duty = null; c.siren = 0; return; } if (S.who !== 'player') { if (!S.who || S.t > 90) { S.k = 'in'; S.t = 0; S.in = 0; } return; } if (!H.level) { S.k = 'in'; S.t = 0; S.in = 0; return; } if (this.scene || S.t < 2) return;
        const G = this.goal(S, 0), d2 = dist2(D.x, D.z, G.x, G.z), here = S.men.some(p => this.fit(p) && dist2(p.x, p.z, D.x, D.z) < 42*42); if (H.seen && here && (G.car && G.car.speed > 3 && d2 > 24*24 || d2 > 105*105)) { S.k = 'in'; S.t = 0; S.in = 0; } return;
      }
      case 'in': { D.park(); S.men = S.men.filter(p => !p.gone && p.squad === S); if (!S.men.some(p => this.fit(p)) && S.in || S.t > 13) { for (const p of S.men) this.free1(p); S.men.length = 0; if (!S.in) { S.k = 'gone'; c.duty = null; c.siren = 0; return; } c.drv = S.crew[0]; c.mate = S.crew[1] || null; c.doorT[0] = c.doorT[1] = 0; if (c.v) { c.v.parked = false; c.v.engineOn = true; c.v.input.hand = 0; } D.path = null; D.there = D.stuck = false; D.tries = 0; if (S.who === 'player' && H.level) { S.k = 'drive'; S.t = 0; } else this.leave(S); } return; }
      case 'leave': D.step(dt); if (H.level && S.t > 2 && dist2(D.x, D.z, H.last.x, H.last.z) < 200*200) { S.D.path = null; this.turnTo(S); return; } if (S.t > 5 && !seen(g, D.x, D.z) && dist2(D.x, D.z, g.player.pos.x, g.player.pos.z) > 110*110) this.off(S); return;
    }
  }
  /** a car without a job disappears where nobody looks */
  off(S) { S.D.remove(); S.k = 'gone'; for (const p of S.men) this.free1(p); S.men.length = 0; }
  /** the player drives away with a patrol car */
  stolen(S) { const P = this.g.player; this.g.heat.add(22, 'carjack', P.x, P.z); }
  // ------------------------------------------------------------------ officers
  out(S) {
    const g = this.g, D = S.D, c = D.c; if (this.men.length+S.crew.length > this.max) { D.park(); return; } D.park(); if (c.v) { c.v.parked = true; c.v.engineOn = false; } S.k = 'foot'; S.t = 0; c.drv = c.mate = null; c.doorT[0] = c.doorT[1] = 1; g.after(1.4, () => { if (!c.mine) c.doorT[0] = c.doorT[1] = 0; }); this.C.play('door', c, .6); S.crew.forEach((q, i) => { const e = D.door(i, at); S.men.push(this.man(q, e.x, e.z, e.yaw+(i ? -1 : 1)*1.4, S)); });
  }
  man(q, x, z, yaw, S) {
    const g = this.g, P = g.people, L = this.law, p = P.add(q.av, { state:'duty', keep:true, duty:true }); p.x = x; p.z = z; p.yaw = yaw; p.y = g.phys.floor(x, z, g.city.T(x, z)+1.5, 4) ?? g.city.T(x, z); p.crew = q; if (q.k) p.k = q.k; p.hp = 110; p.wear = KIT[L?.kit || 'patrol'].map(w => [w[0], w[1], null, null, 0]); return this.dress(p, S);
  }
  /** from now on this person follows the orders of the squad S */
  dress(p, S) { p.squad = S; p.courage = 1; p.temper = .75; p.shout = this.g.people.time+Math.random()*2; p.brain = (o, dt) => this.brain(o, dt); p.slot = this.men.length; this.men.push(p); return p; }
  /** an officer of the rally joins in and goes back to his post afterwards */
  enlist(p) { if (!p || p.squad || p.gone) return; const H = this.g.heat; p.was = { brain:p.brain, state:p.state, duty:p.duty, keep:p.keep }; p.duty = p.keep = true; let S = this.sq.find(q => q.k === 'post'); if (!S) this.sq.push(S = { who:'player', type:'foot', crew:[], men:[], k:'post', t:0, D:null }); S.who = 'player'; S.men.push(p); this.dress(p, S); if (H.level < 2) H.add(26-H.wanted, 'crowd'); H.seen = true; }
  /** back to an ordinary life, or to the post */
  free1(p) { const i = this.men.indexOf(p); if (i >= 0) this.men.splice(i, 1); p.squad = null; if (p.gone) return; if (p.f?.item) this.C.arms.hold(p, null); p.zap = undefined; if (p.was) { Object.assign(p, p.was); p.was = null; return; } p.brain = null; p.keep = p.duty = false; if (this.fit(p)) { p.act(null); p.state = 'walk'; p.edge = null; } }
  board(p, S) { const i = this.men.indexOf(p); if (i >= 0) this.men.splice(i, 1); S.men.splice(S.men.indexOf(p), 1); p.squad = null; this.g.people.remove(p); S.in++; const c = S.D.c; c.doorT[S.in&1] = 1; if (!S.men.length) { S.t = 99; } }
  /** an officer was hit: the others come with the baton */
  angry(p) { const g = this.g, T = g.people.time; this.wild = T; if (this.force.k) return; for (const q of this.men) if (q !== p && this.fit(q) && !q.foe && dist2(q.x, q.z, g.player.x, g.player.z) < 90) g.after(.3+Math.random()*.7, () => { if (this.fit(q) && !this.scene && q.squad) g.people.fight(q); }); }
  /** every step of an officer who is not in a fight */
  brain(p, dt) {
    const g = this.g, C = this.C, S = p.squad, H = g.heat, P = g.player; if (!S || this.scene?.L.includes(p)) return; if (S.k === 'in') { const e = S.D.door(p.slot&1, at); if (goTo(C, p, e.x, e.z, 4.4, dt, .6)) this.board(p, S); return; } if (S.who !== 'player') { if (S.who) this.fetchStep(p, S, dt); else { p.v = damp(p.v, 0, 8, dt); } return; } if (p.zap !== undefined) { this.zapStep(p, dt); return; }
    if (!H.level) { p.v = damp(p.v, 0, 8, dt); return; } if (this.scene) { p.v = damp(p.v, 0, 8, dt); p.yaw = dampAngle(p.yaw, Math.atan2(P.x-p.x, P.z-p.z), 6, dt); return; } if (!H.seen) { this.look(p, dt); return; }
    const T = g.people.time, c = P.car?.v, X = c ? c.x : P.x, Z = c ? c.z : P.z, dx = X-p.x, dz = Z-p.z, d = Math.hypot(dx, dz) || 1, L = this.law; if (T > this.sh && T > p.shout && d < 24 && p.d2 < 40*40) { this.sh = T+3.2+Math.random()*2.5; p.shout = T+7; C.line(p, d < 3.2 ? 'pol_arrest' : g.rally?.on && d > 9 && g.crowd?.near2?.(p.x, p.z, 25) ? 'pol_mega' : L.kit === 'unit' && Math.random() < .6 ? 'pol_yasam' : 'pol_chase', 'player', { must:true, loud:d < 3.2 ? 'normal' : 'loud' }); }
    if (c) { if (c.speed > 2.4) { p.v = damp(p.v, 0, 8, dt); p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 8, dt); return; } const s = p.slot&1 ? -1 : 1, w = c.model.wid/2+.55; if (goTo(C, p, c.x+c.rx*w*s+c.fx*.3, c.z+c.rz*w*s+c.fz*.3, 5, dt, .5)) p.yaw = dampAngle(p.yaw, Math.atan2(-c.rx*s, -c.rz*s), 10, dt); return; }
    if (this.force.act(p, d, dx, dz, dt)) return;
    if (/t/.test(L.tools) && !this.force.up && d > 2.3 && d < 7.6 && T > this.zapT && !P.hero.rag && !P.up && (P.speed > 2.6 || T-this.wild < 9 || H.level > 2) && this.free(p.x, p.y+1.4, p.z, P.x, P.y+1.1, P.z)) { this.zapT = T+6+Math.random()*4; p.zap = 0; p.shot = false; C.arms.hold(p, C.arms.thing('taser')); p.anim().layer('gun', 'aim_pistol', { mask:'upper', fade:.12 }); return; }
    if (d < 1.7 && P.speed > 3.4 && H.level > 1 && T > (p.tack || 0) && !this.force.up) { p.tack = T+1.5; if (Math.random() < .5) { P.fall([P.vx*.7+dx/d*1.2, .7, P.vz*.7+dz/d*1.2], 2, [dz/d*2, 0, -dx/d*2]); p.act('stumble', { once:true, fade:.1, next:'loco' }); C.play('hit.heavy.body', P.f, .5); return; } }
    if (d > 6) goTo(C, p, P.x, P.z, 5.2, dt, 1.2); else { const a = p.slot*2.1, r = 1.15; if (goTo(C, p, P.x+Math.sin(a)*r, P.z+Math.cos(a)*r, P.speed > 2.5 ? 5.2 : 3, dt, .45) || d < 1.3) p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 9, dt); }
  }
  /** nobody knows where the player is: walk about in the area and look */
  look(p, dt) { const H = this.g.heat, Q = H.search || H.last, R = (H.search?.r || 20)*.6, T = this.g.people.time; if (T > (p.lt || 0) || p.lx === undefined) { p.lt = T+6+Math.random()*6; const a = Math.random()*6.283, r = Math.sqrt(Math.random())*Math.min(R, 32); p.lx = p.x*.4+(Q.x+Math.cos(a)*r)*.6; p.lz = p.z*.4+(Q.z+Math.sin(a)*r)*.6; if (Math.random() < .2 && p.d2 < 900) p.bark('pol_radio', 1); } if (goTo(this.C, p, p.lx, p.lz, H.unseen < 9 ? 4.4 : 2.1, dt, .8)) p.yaw += Math.sin(T*.7+p.id)*dt*.7; }
  // ------------------------------------------------------------------ taser
  zapStep(p, dt) {
    const g = this.g, C = this.C, P = g.player, dx = P.x-p.x, dz = P.z-p.z, d = Math.hypot(dx, dz) || 1; p.zap += dt; p.v = damp(p.v, 0, 14, dt); if (p.zap < .8) p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 12, dt);
    if (!p.shot && p.zap > .6) { p.shot = true; const e = Math.abs(wrap(Math.atan2(dx, dz)-p.yaw)), hit = d < 9 && e < .35 && P.f.inv <= 0 && !P.car && !P.hero.rag && P.alive && !this.scene && this.free(p.x, p.y+1.4, p.z, P.x, P.y+1.1, P.z) && Math.random() < .92-d*.035-(P.speed > 5 ? .12 : 0); C.play('gun.gas', p, .4); this.wire = { p, t:0, hit, x:p.x+Math.sin(p.yaw)*8, z:p.z+Math.cos(p.yaw)*8, y:p.y+.4 }; if (hit) { g.sound.event?.('taser', { key:'zap', on:true, x:P.x, y:P.y+1, z:P.z, k:.8 }); P.hurt(3, { by:p, how:'taser', fight:true }); C.voice('pain', P.f, .7); if (P.alive) P.fall([dx/d*.5+P.vx*.6, .15, dz/d*.5+P.vz*.6], 0, [dz/d*.6, 0, -dx/d*.6]); g.rig.kick(.5); } }
    if (p.zap > 1.7) { p.zap = undefined; C.arms.hold(p, null); p.anim().layer('gun', null); }
  }
  /** the two thin wires between the taser and the one it hit */
  wires(dt) {
    const W = this.wire; if (!W) return; const g = this.g, P = g.player, o = this.line ||= (() => { const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.BufferAttribute(new Float32Array(2*8*2*3), 3)); const l = new THREE.LineSegments(b, new THREE.LineBasicMaterial({ color:0xbfd4e6, transparent:true, opacity:.8 })); l.frustumCulled = false; g.R.scene.add(l); return l; })(); W.t += dt; if (W.t > 1.1 || W.p.gone || !W.p.f) { o.visible = false; this.wire = null; g.sound.event?.('taser', { key:'zap', on:false }); return; }
    const A = this.C.arms.inHand(W.p.f, V1), r = P.hero.rag, X = W.hit ? r ? r.x : P.x : W.x, Y = W.hit ? r ? r.y+.1 : P.y+1.15 : W.y, Z = W.hit ? r ? r.z : P.z : W.z, a = o.geometry.attributes.position, v = a.array, k = clamp(W.t/.07); let n = 0; for (let s = -1; s < 2; s += 2) for (let i = 0; i < 8; i++) for (let e = 0; e < 2; e++) { const u = (i+e)/8*k, w = Math.sin(u*Math.PI); v[n++] = A.x+(X-A.x)*u+s*.03*u; v[n++] = A.y+(Y-A.y)*u-w*.16+Math.sin(u*40+W.t*50)*.012*w; v[n++] = A.z+(Z-A.z)*u; } a.needsUpdate = true; o.visible = true; if (r && W.hit && W.t < .9 && dt > 0) r.push?.((Math.random()-.5)*9, 3, (Math.random()-.5)*9, any(['chest','armL','armR','thighL','thighR']));
  }
  // ------------------------------------------------------------------ the arrest
  hold(dt) {
    const g = this.g, P = g.player, H = g.heat, c = P.car?.v; if (this.scene || !H.level || !P.alive || g.missions?.quiet) { this.bust = 0; return; } const X = c ? c.x : P.x, Z = c ? c.z : P.z; let n = 0; for (const p of this.men) if (this.fit(p) && p.squad.who === 'player' && p.zap === undefined && dist2(p.x, p.z, X, Z) < (c ? c.model.wid/2+1.3 : 2.1)**2 && Math.abs((p.y || 0)-(c ? c.y : P.y)) < 1.6) n++;
    const low = !!P.hero.rag || P.up > 0, calm = c ? c.speed < 1.3 : low || P.speed < 1.8 && !P.f.mv?.m && !P.f.guard && !P.aiming && P.f.stun <= 0; if (!n || !calm) { this.bust = Math.max(0, this.bust-dt*2); return; } const was = this.bust; this.bust += dt*(low ? 1.3 : 1); if (was < .15 && this.bust >= .15 && !c && !low && !this.told) { this.told = true; g.hud.toast(tr(NOTE.freeze), 3500); }
    if (this.bust < (c ? 1.1 : low ? 1.5 : .95)) return; this.bust = 0; if (c) { P.car.doorT[0] = 1; P.exit(); P.outT = g.time; this.bust = .35; return; } this.arrest();
  }
  /** everything stops: hands up, handcuffs, the way to the car; the first level is only a ticket */
  arrest(why) {
    const g = this.g, P = g.player, H = g.heat, C = this.C; if (this.scene || !P.alive) return false; this.force.over(); this.force.lay(); const wheels = !!P.car || g.time-(P.outT ?? -99) < 9; if (P.car) P.leaveNow(); const L = this.men.filter(p => this.fit(p)).sort((a, b) => dist2(a.x, a.z, P.x, P.z)-dist2(b.x, b.z, P.x, P.z)).slice(0, 2); for (const p of [...g.people.list]) if (p.foe === P.f) g.people.calm(p); for (const p of L) { p.zap = undefined; if (p.f?.item) C.arms.hold(p, null); p.anim().layer('gun', null); p.v = 0; } P.f.end(); P.f.stun = 0; P.aiming = false; C.arms.wheel.shut(); if (C.arms.cur) C.arms.equip(null);
    this.scene = { k:'wait', t:0, all:0, lvl:Math.max(1, H.level), L, why, wheels, car:null }; P.held = dt => this.play(dt); return true;
  }
  /** a shot among thousands: before the second one there are five people on top of him, and it is dark */
  floor(why) { const P = this.g.player; if (!this.arrest(why)) return; const E = this.scene; E.k = 'floor'; E.lvl = 5; this.C.play('hit.heavy.body', P.f, .6); if (!P.hero.rag && !P.up) P.fall([P.vx*.4+Math.sin(P.yaw)*1.6, .5, P.vz*.4+Math.cos(P.yaw)*1.6], 2, [0, 0, 0]); }
  /** the scene, step by step; the keys do nothing but skip it */
  play(dt) {
    const g = this.g, E = this.scene, P = g.player, C = this.C, A = P.hero.an, I = g.input; if (!E) { P.held = null; return; } P.vx = P.vz = 0; E.t += dt; E.all += dt; const [a, b] = E.L, s = Math.sin(P.yaw), c = Math.cos(P.yaw), go = (p, l, f, v = 2.2, near = .12) => { if (!p || p.gone) return true; const ok = goTo(C, p, P.x+c*l+s*f, P.z-s*l+c*f, v, dt, near); return ok; }, look = p => { if (p) { p.v = damp(p.v, 0, 10, dt); p.yaw = dampAngle(p.yaw, Math.atan2(P.x-p.x, P.z-p.z), 9, dt); } }, step = k => { E.k = k; E.t = 0; };
    if (E.all > .8 && (I.press('use') || I.press('enter') || I.press('jump') || I.press('hit')) && E.k !== 'dark' && E.lvl > 1) step('dark');
    switch (E.k) {
      case 'floor': look(a); look(b); return;
      case 'wait': if (E.lvl === 1) { if (a) P.yaw = dampAngle(P.yaw, Math.atan2(a.x-P.x, a.z-P.z), 7, dt); go(a, 0, 1.05); look(b); if (E.t > 1.1) { C.line(a, E.wheels ? 'pol_stop' : 'pol_fine', 'player', { must:true }); a?.act('phone_text', { fade:.25 }); step('ticket'); } return; } A.play('hands_up', { fade:.25 }); C.line(a, 'pol_arrest', 'player', { must:true }); this.C.play('police.whistle', a?.f || P.f, .4); step(E.lvl > 2 ? 'kneel' : 'near'); return;
      case 'ticket': look(a); look(b); if (E.t > 2.6) { const B = BAIL[1], n = Math.min(B.min, P.money ?? 0); P.money = Math.max(0, (P.money ?? 0)-n); g.hud.toast(tr(any(TICKETS), { n:B.min.toLocaleString('en-US') }), 6500); a?.gesture?.('give'); a?.act(null, { fade:.3 }); C.play('ui.cash', null, .5); this.scene = null; P.held = null; g.emit('fined', { n, x:P.x, z:P.z, who:a }); g.emit('event', { kind:'fine', x:P.x, z:P.z, who:a, to:'player', k:.3, tags:['police'] }); g.heat.clear('ticket'); } return;
      case 'kneel': if (E.t < .5) return; if (!E.kn) { E.kn = true; A.play('kneel_down', { fade:.25, next:'kneel_surrender' }); } go(a, 0, -.62, 2.4); look(b); if (E.t > 2.2) step('cuff'); return;
      case 'near': { const ok = go(a, 0, -.58, 2.6); look(b); if (ok && E.t > .7 || E.t > 2.6) step('cuff'); return; }
      case 'cuff': if (a) { a.v = 0; a.yaw = dampAngle(a.yaw, P.yaw, 12, dt); if (!E.c1) { E.c1 = true; a.act('work_counter', { fade:.2 }); } } look(b); if (E.t > 1.1 && !E.c2) { E.c2 = true; C.play('drop.metal', P.f, .35); A.play('cuffed', { fade:.35 }); C.line(b && dist2(b.x, b.z, P.x, P.z) < 9 ? b : a, 'pol_search', 'player', { must:true }); } if (E.t > 1.9) { a?.act(null, { fade:.25 }); const Q = this.sq.filter(q => q.D && !q.D.c.gone && q.type === 'police' && q.k !== 'gone').map(q => q.D.door(1, {})).sort((p, q) => dist2(p.x, p.z, P.x, P.z)-dist2(q.x, q.z, P.x, P.z))[0]; E.to = Q && dist2(Q.x, Q.z, P.x, P.z) < 40*40 ? Q : { x:P.x+s*9, z:P.z+c*9 }; A.play('cuffed_walk', { fade:.35 }); a?.act('escort_l', { fade:.3 }); if (b && dist2(b.x, b.z, P.x, P.z) < 16) b.act('escort_r', { fade:.3 }); else E.L[1] = null; step('walk'); g.emit('busted', { why:E.why || g.heat.why }); g.emit('event', { kind:'arrest', x:P.x, z:P.z, who:a, to:'player', k:.7, tags:['police'] }); } return;
      case 'walk': { const dx = E.to.x-P.x, dz = E.to.z-P.z, d = Math.hypot(dx, dz) || 1, v = .84; P.yaw = dampAngle(P.yaw, Math.atan2(dx, dz), 3, dt); if (d > .7) { P.vx = Math.sin(P.yaw)*v; P.vz = Math.cos(P.yaw)*v; } E.L.forEach((p, i) => { if (!p || p.gone) return; const l = i ? -.52 : .52; p.x = damp(p.x, P.x+c*l+s*.12, 9, dt); p.z = damp(p.z, P.z-s*l+c*.12, 9, dt); p.y = P.y; p.v = v; p.yaw = dampAngle(p.yaw, P.yaw, 8, dt); }); g.rig.yaw += dt*.16; if (E.t > 3.4 || d < .8) step('dark'); return; }
      case 'dark': if (!E.out) { E.out = true; g.inside.fade(() => this.station(E)); } return;
    }
  }
  /** out on bail: money, tools and some hours are gone */
  station(E) {
    const g = this.g, P = g.player; if (g.rally?.fled) g.rally.to('home'); const B = BAIL[E.lvl], m = P.money ?? 0, n = Math.round(clamp(m*B.share, B.min, B.max)/50)*50; for (const p of E.L) p?.act?.(null); this.scene = null; P.held = null; P.hero.an.loco(0); const own = g.missions?.onDown?.('busted'); P.revive(Math.max(P.health, 60)); const armed = this.C.arms.any; this.C.arms.lose(); g.heat.clear('busted');
    if (!own) { const Q = PLACES.station; P.place(Q[0], Q[1], Q[2]); g.rig.yaw = Q[2]; g.rig.pitch = .06; g.rig.cut(); g.phys.focus([P.pos]); if (!g.rally?.on) g.sky.set((g.sky.hours+(E.lvl > 2 ? 5 : 2))%24, g.sky.weather); P.money = Math.max(0, m-n); g.hud.title(tr(WORDS.busted), tr(WORDS.station), 3400); g.after(1.8, () => { g.hud.toast(tr(any(FINES), { n:n.toLocaleString('en-US') }), 7000); if (armed) g.hud.toast(tr(NOTE.taken), 6000); }); } g.emit('respawn', { why:'busted' });
  }
  // ------------------------------------------------------------------ somebody else is taken in
  fetch(who) { if (!who || who.gone || !who.alive || who.duty || who.mission || who.own === 'mission' || this.sq.some(S => S.who === who) || this.sq.length > 4) return; const S = this.send('police', who, { top:16 }); if (S) { S.kept = who.keep; who.keep = true; } }
  fetchStep(p, S, dt) {
    const g = this.g, C = this.C, P = g.people, w = S.who, T = P.time, i = S.men.indexOf(p); if (!w || w.gone || !w.alive) { S.who = null; return; } if (w.frozen || w.rag) { goTo(C, p, w.x+Math.sin(i*2.4)*1.6, w.z+Math.cos(i*2.4)*1.6, 3, dt, .5); if (w.frozen && !w.out && S.t > 14) { w.keep = S.kept; S.who = null; } return; } const dx = w.x-p.x, dz = w.z-p.z, d = Math.hypot(dx, dz) || 1, s = Math.sin(w.yaw), c = Math.cos(w.yaw);
    if (!S.st) { goTo(C, p, w.x+(i ? .9 : 0), w.z+(i ? .5 : 0), d > 5 ? 5.3 : 3, dt, 1.0); if (T > p.shout && d < 22) { p.shout = T+6; C.line(p, 'pol_chase', w, { must:true, loud:'loud' }); } if (!i && d < 1.5) { S.st = 1; S.t1 = T; P.calm(w); w.f?.end(); w.duty = true; w.brain = (q, h) => { q.v = damp(q.v, 0, 9, h); }; w.state = 'duty'; w.hold(null); w.arms = null; w.act('hands_up', { fade:.25 }); C.line(p, 'pol_arrest', w, { must:true }); g.emit('event', { kind:'arrest', x:w.x, z:w.z, who:p, to:w, k:.6, tags:['police'] }); } return; } const t = T-S.t1;
    if (S.st === 1) { if (i) { if (goTo(C, p, w.x+s*1.5+c*.6, w.z+c*1.5-s*.6, 2, dt, .4)) p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 8, dt); return; } if (goTo(C, p, w.x-s*.58, w.z-c*.58, 2.2, dt, .14) || t > 3) { p.v = 0; p.yaw = dampAngle(p.yaw, w.yaw, 12, dt); if (!S.c1) { S.c1 = T; p.act('work_counter', { fade:.2 }); } } if (S.c1 && T-S.c1 > 1.3 && !S.c2) { S.c2 = true; w.act('cuffed', { fade:.35 }); C.play('drop.metal', w, .35); } if (S.c1 && T-S.c1 > 2.1) { S.st = 2; S.t1 = T; w.act('cuffed_walk', { fade:.35 }); p.act('escort_l', { fade:.3 }); S.men[1]?.act(null); } return; }
    if (S.st === 2) { const e = S.D.door(1, at); if (i) { goTo(C, p, e.x+Math.sin(e.yaw)*.8, e.z+Math.cos(e.yaw)*.8, 2, dt, .5); return; } const there = goTo(C, w, e.x, e.z, .84, dt, .7), S2 = Math.sin(w.yaw), C2 = Math.cos(w.yaw); w.running = false; p.x = damp(p.x, w.x+C2*.52+S2*.12, 10, dt); p.z = damp(p.z, w.z-S2*.52+C2*.12, 10, dt); p.v = w.v; p.yaw = dampAngle(p.yaw, w.yaw, 9, dt); if (there || t > 45) { S.D.c.doorT[1] = 1; P.remove(w); p.act(null); S.who = null; S.guest = w; } }
  }
  // ------------------------------------------------------------------ frame by frame
  update(dt) {
    const g = this.g, H = g.heat, P = g.player; if (dt <= 0) { this.wires(0); return; } const L = this.law; if (L && !g.missions?.quiet) { if ((this.next -= dt) <= 0) { this.next = 1.2; const n = this.sq.filter(S => S.who === 'player' && S.k !== 'gone' && S.k !== 'leave').length; if (n < L.n && !this.scene && g.people.ok) { const near = this.sq.find(S => !S.who && (S.k === 'patrol' || S.k === 'leave') && dist2(S.D.x, S.D.z, H.last.x, H.last.z) < 280*280); if (near) this.turnTo(near); else if (this.send(L.cars[n%L.cars.length], 'player', { top:L.top })) this.next = L.gap; } } }
    else if (!H.level && !g.rally?.on && !g.missions?.run && g.people.ok && (this.beat -= dt) <= 0) { this.beat = 25; if (!this.sq.length && g.cars.density > 0) this.send('police', null, { r0:130, r1:260, top:10 }); }
    for (let i = this.sq.length-1; i >= 0; i--) { const S = this.sq[i]; if (S.k === 'post') { S.men = S.men.filter(p => !p.gone && p.squad); if (!H.level || !S.men.length) { for (const p of [...S.men]) this.free1(p); this.sq.splice(i, 1); } continue; } this.squad(S, dt); if (S.k === 'gone') { if (!H.level || !S.men.length) { for (const p of [...S.men]) this.free1(p); this.sq.splice(i, 1); } } }
    for (let i = this.men.length-1; i >= 0; i--) { const p = this.men[i]; if (p.gone || !p.alive || p.wound) { this.men.splice(i, 1); p.keep = false; continue; } const w = p.f; if (p.foe && w && !w.item && p.zap === undefined) { this.C.arms.hold(p, this.C.arms.thing('baton')); if (p.fi) p.fi.skill = Math.max(p.fi.skill, .62); } else if (!p.foe && w?.item?.n === 'baton' && !w.busy) this.C.arms.hold(p, null); if (p.foe && (this.scene || !H.level)) g.people.calm(p); }
    if (this.scene?.k === 'floor' && (this.scene.w = (this.scene.w || 0)+dt) > 1.2) { this.scene.k = 'dark'; this.play(0); } this.force.step(dt); this.hold(dt); this.wires(dt); if (g.rally?.on && !H.level && !P.car && g.time > (this.gate || 0)) { this.gate = g.time+1.5; for (const p of g.people.near) if (/^police/.test(p.av?.id || '') && !p.squad && !p.foe && !p.rag && p.alive && dist2(p.x, p.z, P.x, P.z) < 16) { if (this.C.line(p, 'pol_barrier', 'player')) this.gate = g.time+40; break; } }
  }
  blips(B) { const H = this.g.heat; if (!H.level) return; const k = (this.g.time*2)%1 < .5; for (const S of this.sq) if (S.who === 'player' && S.D && S.k !== 'gone') B.push({ x:S.D.x, z:S.D.z, r:7, col:k ? '#2f7dff' : '#ff3a2a' }); for (const p of this.men) if (this.fit(p)) B.push({ x:p.x, z:p.z, r:4, col:'#2f7dff' }); }
}
