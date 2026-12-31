// The fight itself: turns the wishes of the player into blows, finds out whom they are meant for, measures whether they arrive and what they do.
import { THREE } from '../render/shared.js';
import { NB } from '../actors/anim.js';
import { clamp, damp, dampAngle, dist2, wrap, smooth } from '../core/util.js';
import { GR, G, groups } from '../phys/world.js';
import { Fighter } from './fighter.js';
import { CAPS, gap, striker } from './body.js';
import { think, provoke } from './brains.js';
import { Rescue } from './rescue.js';
import { Status, tr } from './status.js';
import { Arms } from './arms.js';
import { Guns } from './guns.js';
import { Deals } from './deal.js';
import { Holdup } from './holdup.js';
import { Alarm } from './alarm.js';
import { Aim } from './aim.js';
import { Cover } from './cover.js';
import { Focus } from './focus.js';
import { Heat } from './heat.js';
import { Police } from './police.js';
import { Injuries } from './injury.js';
import { Help } from './help.js';
import { Crash } from './crash.js';
import { Crew } from './crew.js';
import { Sides } from './sides.js';
import { Grips } from './grip.js';
import { BRK } from '../fx/breakables.js';
import { MOVES, COMBO, ARMED, ZONE, HOLD, KO, PLAYER, SND, LEVEL, KEYS } from '../../data/weapons.js';
import { store } from '../core/i18n.js';
const GT = new Float32Array(NB*7), S7 = new Float32Array(7), W0 = new Float32Array(6), W1 = new Float32Array(6), V1 = new THREE.Vector3(), Q1 = new THREE.Quaternion(), H1 = new Float32Array(6), H2 = new Float32Array(6), any = L => L[Math.random()*L.length|0], SOLID = groups(0xffff, G.STATIC|G.THIN|G.CAR|G.PROP), STUFF = { metal_clang:'metal', bin_hit:'metal', crash_light:'wood', crash_medium:'metal' };
/** pieces of the ragdoll by the capsule that was hit */
const hash2 = o => ((o.id || 7)*0.6180339887)%1, PIECE = ['head','chest','pelvis','armL','foreL','armR','foreR','thighL','calfL','thighR','calfR'];
export class Combat {
  constructor(g) { this.g = g; this.me = g.player.f = new Fighter(this, g.player); this.act = new Set(); this.hands = new Set(); this.turns = []; this.hold = 0; this.kickT = 0; this.cand = []; this.mk = null; this.status = new Status(g); this.rescue = new Rescue(this); this.aim = new Aim(this); this.arms = new Arms(this); this.guns = new Guns(this); this.cover = new Cover(this); this.focus = new Focus(this); this.deals = new Deals(this); this.holdup = new Holdup(this); this.alarm = new Alarm(this); this.heat = new Heat(this); this.police = new Police(this); this.injury = new Injuries(this); this.help = new Help(this); this.crash = new Crash(this); this.crew = new Crew(this); this.grips = new Grips(this); this.panting = new Set(); this.sides = new Sides(this); this.B = {}; this.level(); }
  /** easy, normal or hard, from the settings */
  level(k = store.get('fight', 'easy')) { this.lv = LEVEL[k] || LEVEL.easy; Object.assign(PLAYER, this.lv.me); this.me.power = this.lv.power; return k; }
  /** weight of a body in kilograms */
  mass(f) { const o = f.o; return 74*f.s*f.s*f.s*(f.me ? 1.05 : (o.sex === 'f' ? .84 : 1)*(1+(o.k?.girth || 0)*.4)); }
  rand() { return Math.random(); }
  /** the fighter that belongs to a person */
  of(o) { return o === 'player' ? this.me : o.f ||= new Fighter(this, o); }
  // ------------------------------------------------------------------ sound
  /** one word for a sound (list in docs/handover/audio.md), at a fighter or a point, k = strength 0..1 */
  play(name, at, k = 1, o) {
    const S = this.g.sound, p = at && (at.at || at); if (!S.ready) return; if (S.event) { S.event(name, { k, ...(p && { x:p.x, y:(p.y ?? p.y0 ?? 0)+(at.at ? 1.2 : 0), z:p.z }), ...o }); return; }
    const L = (SND[name] || []).filter(n => S.idx[n]); if (L.length) S.play(any(L), { vol:.2+.6*k, ...(p && !at.me && { x:p.x, y:p.y ?? 0, z:p.z, ref:6 }) });
  }
  voice(kind, f, k = 1) { this.play('voice.'+kind, f, k, { sex:f.me ? 'm' : f.o.sex, id:f.me ? 0 : f.o.id }); }
  // ------------------------------------------------------------------ the player
  /** which way the player means when no movement key is down: the view if a hand steers it, else the way the body faces */
  face() { const g = this.g, I = g.input; return I.glass || I.device === 'pad' || this.eyes > g.time || performance.now()-(I.lastMove || -9e9) < 1600 ? g.rig.yaw : g.player.yaw; }
  /** what the buttons mean right now */
  read(dt, l, run, dir) {
    const g = this.g, I = g.input, f = this.me, P0 = g.player, hot = this.threat(4.2), gd = I.is('guard') && !run; f.guard = gd && !f.mv && f.stun <= 0; const want = (k, o) => { f.wish = { k, ...o }; f.wt = .34; }; if (I.mbHit[0] || I.mbHit[2]) this.eyes = g.time+1.5; if (I.press('grab') || I.press('use') && (gd || f.tense > 0 && hot && !this.arms.near) && this.choose(l, dir, { r:P0.speed > 3.4 ? 4 : 2 })) { want('grab'); if (g.life?.reach_) g.life.reach_.k = null; }
    if (I.press('hit')) { this.hold = 1e-4; if (gd) { const T = this.coming(.36); want(T ? 'counter' : 'shove', { F:T }); } else want('light'); } else if (this.hold && I.is('hit')) { this.hold += dt; if (this.hold > .23) { this.hold = 0; want('heavy'); f.wt = .8; } } else this.hold = 0;
    if (I.press('kick')) { this.kickT = 1e-4; want('kick'); } else if (this.kickT && I.is('kick')) { this.kickT += dt; if (this.kickT > .26) { this.kickT = 0; want('round'); f.wt = .8; } } else this.kickT = 0;
    if (I.press('dodge') || I.press('jump') && (gd || f.tense > 0 && hot && !run)) { const y = l > .05 ? dir : f.foe ? Math.atan2(g.player.x-f.foe.at.x, g.player.z-f.foe.at.z) : g.player.yaw+Math.PI; want('dodge', { x:Math.sin(y), z:Math.cos(y) }); this.jumped = g.time; }
  }
  /** the keys that count right now, as a line of hints: in a hold always, in a fight until the player has been through some */
  tips() {
    const f = this.me, G = f.grip, I = this.g.input, K = KEYS[I.device === 'pad' ? 'pad' : I.arrows ? 'arrows' : 'letters'], q = L => L.map(([k, w]) => [K[k], tr(KEYS[w])]); if (G) return G.over || G.k === 'throw' ? null : G.V === f ? q([['hit','free']]) : G.k === 'lock' ? q([['kick','floor'],['grab','let']]) : q([['hit','knee'],['kick','fling'],['guard','lock'],['grab','let']]);
    const cv = this.cover, n0 = store.get('cv', 0); if (cv.now && !I.glass) { if (cv.now.k === 'in' && !cv.told) { cv.told = true; if (n0 < 9) store.set('cv', n0+1); } if (n0 < 9 || cv.now.t < 2.5) return cv.now.t%14 < 7 ? q([['guard','peep'],['hit','blindly'],['cover','leave']]) : q([...(cv.now.low ? [['jump','over']] : []),['run','dash'],['cover','leave']]); return null; } cv.told = false; if (cv.near && !I.glass && n0 < 9 && !this.g.player.aiming && !(this.guns.told > this.g.time+5)) return q([['cover','hide'],['guard','aim']]);
    if (f.item?.D.gun && !I.glass && (P => P.aiming || this.guns.told > this.g.time)(this.g.player)) return this.guns.sure && this.g.time%16 > 8 ? q(this.g.time%32 > 16 ? [['jump','roll'],['crouch','slide'],['focus','slow']] : [['aimnext','next'],['shoulder','side'],['cover','hide']]) : q([['hit',/spray|water/.test(f.item.D.kind) ? 'spray' : 'shoot'],['guard','aim'],['reload','load'],['holster','away'],['drop',this.police.near ? 'hands' : 'drop']]); if (this.police.near && !I.glass && !f.grip && !this.police.force.up) return q([['drop','hands']]);
    if (!this.lesson || I.glass || !(f.tense > 0) || !(this.fightT > this.g.time+17)) return null; return f.item ? q([['hit','hit'],['kick','kick'],['guard','guard'],['dodge','dodge']]) : q([['hit','hit'],['kick','kick'],['guard','guard'],['dodge','dodge'],['grab','grab']]);
  }
  /** somebody on the feet who means harm, within r metres */
  threat(r) { const P = this.g.player; for (const p of this.g.people.near) if (p.foe === this.me && !p.rag && !p.frozen && p.alive && (p.x-P.x)**2+(p.z-P.z)**2 < r*r) return p; return null; }
  /** the fighter whose blow reaches the player within s seconds */
  coming(s) { let b = null, t = s; for (const f of this.act) if (f.mv?.foe === this.me && f.due < t) { t = f.due; b = f; } return b; }
  /** whom a blow is meant for: somebody close in the direction of the stick, of the body or of the view; enemies first */
  choose(l, dir, o = {}) {
    const g = this.g, P = g.player, f = this.me, look = l > .05 ? dir : f.tense > 0 && f.foe ? P.yaw : this.face(), ext = f.item ? this.arms.seg(f.item)?.ext || 0 : 0; let b = null, bs = 1e9; for (const p of g.people.near) {
      if (!p.alive || p.inCar || Math.abs((p.y ?? p.y0 ?? 0)-P.y) > 1.5) continue; const low = !!(p.rag || p.frozen), dx = p.x-P.x, dz = p.z-P.z, d = Math.hypot(dx, dz), foe = p.foe === f, a = Math.abs(wrap(Math.atan2(dx, dz)-look)); if (low ? d > 1.3 || !o.low : d > (o.r || (foe ? 3.6 : f.tense > 0 || P.speed > 4 ? 2.9 : 2.2)+ext) || a > (foe ? 2.3 : 1.05) && d > .7) continue;
      const s = d+a*1.1-(f.foe?.o === p ? .9 : 0)-(foe ? 1.2 : 0)+(low ? 2.5 : 0); if (s < bs) { bs = s; b = p; } }
    return b ? this.of(b) : null;
  }
  /** nobody there: a wall, a car, a chair or a bin in front takes the blow. Returns the point to strike (and .low) */
  stuff(y, r) {
    const P = this.g.player, s = Math.sin(y), c = Math.cos(y), T = this.to ||= [0,0,0]; let b = null, bt = r; for (const h of [1.15,.7,.32]) { const q = this.g.phys.castN(P.x, P.y+h, P.z, s, 0, c, bt, SOLID); if (q && q.timeOfImpact < bt-.12) { bt = q.timeOfImpact; b = q.collider; } } if (!b) return null; const e = b.item, car = b.parent()?.userData?.car, top = e?.o?.brk ? e.a[1]+e.a[4]-.10 : P.y+(car ? .95 : 1.25); T[0] = P.x+s*bt; T[1] = clamp(top, P.y+.30, P.y+1.35); T[2] = P.z+c*bt; T.low = T[1]-P.y < .85; return T;
  }
  /** a wish becomes a blow */
  begin(w, l, dir) {
    const g = this.g, f = this.me, P = g.player, was = f.mv; f.wish = null; if (w.k === 'dodge') { f.dodge(w.x, w.z); return; }
    if (w.k === 'grab') { const go = P.speed > 3.4, F = this.choose(l, dir, { r:go ? 4.4 : 2.7 }); if (!F) { if (go && f.tense > 0) this.grips.tackle(f, null); return; } if (F.o.state === 'sit') this.unseat(F.o); f.foe = F; const d = Math.hypot(F.at.x-P.x, F.at.z-P.z); if (go) f.rush = { foe:F, n:'tackle', t:.8, u:.8 }; else if (d < 1.1) this.grips.take(f, F); else f.rush = { foe:F, n:'grab', t:.7, u:0 }; f.tense = 3.5; return; }
    const F = w.F || this.choose(l, dir, { low:w.k !== 'shove' }); let n, o = {}; if (!F) o.to = this.stuff(l > .05 ? dir : this.face(), w.k === 'kick' || w.k === 'round' ? 1.25 : f.item ? 1.3+(this.arms.seg(f.item)?.ext || 0) : 1.05); f.chain = was && !was.dodge || f.rest < .5 ? f.chain+1 : 0; const c = f.chain;
    if (F?.lying) n = 'stomp'; else if (w.k === 'counter') { n = 'counter_r'; F.slow = Math.max(F.slow, .22); F.open = .7; } else if (w.k === 'shove') n = 'shove'; else if (w.k === 'kick') n = l > .05 && F && Math.abs(wrap(dir-Math.atan2(F.at.x-P.x, F.at.z-P.z))) > 1 ? 'kick_low' : c%2 ? 'kick_low' : 'kick_front'; else if (w.k === 'round') n = 'kick_round'; else if (w.k === 'heavy' && !f.item) n = COMBO.heavy[c%3];
    else if (f.item && w.k !== 'dodge') { const I = f.item, L = I.D.blade ? ARMED.blade : ARMED[I.D.hand] || ARMED[1]; if (I.D.hand === 'b' || I.D.slot === 'throw' && !I.D.snd) { this.arms.throwAt(P, I, F); return; } n = o.to?.low && !I.D.blade ? I.D.hand === 2 ? 'swing2_down' : 'swing_down' : w.k === 'heavy' ? L.heavy : L.light[c%L.light.length]; if (w.k === 'heavy' && I.D.blade) o.power = 1.4; }
    else if (o.to?.low) n = 'kick_front'; else { const close = F && f.need('jab_l', F) < -.20; if (close) n = COMBO.near[c%3]; else { const L = l > .05 && c > 2 ? COMBO.quick : COMBO.light; n = L[c%L.length]; } if (P.speed > 4.4 && !was) { n = 'kick_front'; o.power = 1.15; } }
    if (F) f.foe = F; f.yawT = l > .05 ? dir : F ? undefined : this.face(); const need = F && !F.lying ? f.need(n, F) : 0; if (need > .85) { f.rush = { foe:F, n, t:.62, o, u:0 }; f.mv = null; f.tense = 3.5; f.an.stance(null); f.an.arms(false, false); if (f.an.mode !== 'loco') f.an.loco(.12); } else f.go(n, F, o);
  }
  /** on foot, once per frame before the physics; true = the fight decides about the way of the player this time */
  control(dt, l, run, dir) {
    const g = this.g, P = g.player, f = this.me; if (f.foe && l > .05 && (f.guard || f.tense > 0) && !run) { const e = wrap(Math.atan2(f.foe.at.x-P.x, f.foe.at.z-P.z)-g.rig.yaw); if (Math.abs(e) < 1) dir += e; } // forward means towards the other one
    if (f.grip) { const G = f.grip, held = G.V === f; this.eyes = 0; if (!g.missions?.busy) this.grips.control(dt, l, dir); const own = f.step(dt), on = f.grip === G; if (held || own) { P.vx = f.vx; P.vz = f.vz; } else { P.vx = damp(P.vx, G.wx, 11, dt); P.vz = damp(P.vz, G.wz, 11, dt); } if (on && held && G.k === 'lock') { P.vx = G.lx || 0; P.vz = G.lz || 0; } if (on && !f.mv && f.stun <= 0 && G.k === 'hold') f.legs(P.vx, P.vz, true); return true; }
    this.cover.keys(dt, l, run, dir); this.guns.control(dt, l, dir); this.arms.control(dt, l, dir); if (this.cover.now && this.cover.step(dt, l, run, dir)) return true; if (P.aiming) return this.stroll(dt, l, dir); if (g.missions?.busy || this.arms.wheel.open) { f.guard = false; f.wish = null; } else this.read(dt, l, run, dir);
    if (f.foe && (!f.foe.alive || f.foe.lying && f.rest > .6 || Math.hypot(f.foe.at.x-P.x, f.foe.at.z-P.z) > 7)) f.foe = null; { const T = !run && this.threat(3.4); if (T) { if (!(this.fightT > g.time)) { const n = store.get('fk', 0); this.lesson = n < 6; if (n < 6) store.set('fk', n+1); } this.fightT = g.time+20; f.tense = Math.max(f.tense, .8); if (!f.foe || !f.foe.up || f.foe.o.foe !== f) f.foe = this.of(T); } } if (f.guard && !f.foe && !f.mv) f.foe = this.choose(0, 0, { r:3 });
    if (f.bal.on && f.stun <= 0 && f.bal.age > .15+.45*this.lv.stun && l > .3) f.bal.stop(); if (f.wish && f.free(f.wish.k === 'dodge' || f.wish.k === 'counter')) this.begin(f.wish, l, dir); const own = f.step(dt); if (own) { P.vx = f.vx; P.vz = f.vz; f.legs(0, 0, !f.rush); return true; }
    // after a blow the fists stay up for a while: steps around the other one, always facing him
    if (run && l > .05 && !f.guard) { f.tense = 0; f.legs(0, 0, false); return false; } if (!f.guard && f.tense <= 0) { f.legs(0, 0, false); return false; }
    const v = f.guard ? 1.45 : 2.05, tx = l > .05 ? Math.sin(dir)*v*Math.min(1, l) : 0, tz = l > .05 ? Math.cos(dir)*v*Math.min(1, l) : 0; P.vx = damp(P.vx, tx+f.vx, 11, dt); P.vz = damp(P.vz, tz+f.vz, 11, dt); const F = f.foe; if (F) P.yaw = dampAngle(P.yaw, Math.atan2(F.at.x-P.x, F.at.z-P.z), 12, dt); else if (f.guard) P.yaw = dampAngle(P.yaw, this.face(), 10, dt); else if (l > .05) P.yaw = dampAngle(P.yaw, dir, 9, dt); f.legs(P.vx, P.vz, true); return true;
  }
  /** steps while something is aimed. The feet go where he goes: hips and legs turn into the direction of the steps (at most 60 degrees, beyond that he walks sideways or backwards), the chest stays on the target.
   *  With a gun: space rolls in the direction of the keys, sideways it is a dive; running and the crouch key = a slide on the knees */
  stroll(dt, l, dir) {
    const g = this.g, P = g.player, f = this.me, I = g.input, G = this.guns; f.guard = false; const gun = !!this.arms.cur?.D.gun, run = I.is('run'); if ((I.press('jump') || I.press('dodge')) && f.free(true)) { const y = l > .05 ? dir : g.rig.yaw+Math.PI, x = Math.sin(y), z = Math.cos(y); P.crouch = false; if (!gun || !(I.press('jump') && l > .05 && Math.abs(Math.sin(y-g.rig.yaw)) > .8 && f.quick('dive', x, z) || f.quick('roll', x, z))) f.dodge(x, z); } if (I.press('crouch') && run && l > .3 && P.speed > 2.6 && f.free(true) && f.quick('slide', Math.sin(dir), Math.cos(dir))) I.eat('crouch'); if (f.step(dt)) { P.vx = f.vx; P.vz = f.vz; return true; }
    if (I.press('crouch')) P.crouch = !P.crouch; if (G.turns) { const m = I.move()[1]; l = Math.abs(m); dir = g.rig.yaw+(m < 0 ? Math.PI : 0); } const hip = G.on && !G.sure, A = P.ail, v = (P.crouch ? run ? 2 : 1.4 : hip ? run ? 4.6 : 3 : run && gun ? 3.1 : 1.8)*Math.min(1, l)*(A ? Math.max(.5, A.w) : 1); P.vx = damp(P.vx, l > .05 ? Math.sin(dir)*v : 0, 12, dt); P.vz = damp(P.vz, l > .05 ? Math.cos(dir)*v : 0, 12, dt); if (P.crouch) P.climb.size(1); { const m = Math.hypot(P.vx, P.vz), e = m > .35 ? wrap(Math.atan2(P.vx, P.vz)-g.rig.yaw) : 0, a = Math.abs(e), w = this.way, k = a < (w === 'f' ? 1.2 : 1) ? 'f' : a > (w === 'b' ? 1.95 : 2.14) ? 'b' : 's'; if (m > .35) this.way = k; this.off = m > .35 ? dampAngle(this.off || 0, k === 'f' ? e : k === 'b' ? wrap(e+Math.PI) : e-Math.sign(e)*Math.PI/2, 13, dt) : damp(this.off || 0, 0, 9, dt); P.yaw = dampAngle(P.yaw, g.rig.yaw+this.off, 22, dt); } f.tense = Math.max(f.tense, .3); f.legs(P.vx, P.vz, true); return true;
  }
  // ------------------------------------------------------------------ people
  /** somebody with a foe, or who is just being hit, for one step; moves the person */
  drive(p, dt) {
    const f = p.f, own = f.step(dt), T = p.P.time; dt *= f.k; if (!own && f.then) { const q = f.then; f.then = null; q(); } if (p.gone || p.rag) return; let vx = f.vx, vz = f.vz; const G = f.grip; if (G) { if (G.A === f && !own) { vx = G.wx; vz = G.wz; } else if (G.k === 'lock' && G.V === f) { vx = G.lx || 0; vz = G.lz || 0; } if (!f.mv && f.stun <= 0 && G.k === 'hold') f.legs(vx, vz, true); } else if (p.foe) { const w = think(this, p, f, dt, own); if (w && !own) { if (f.bal.on && Math.abs(w[0])+Math.abs(w[1]) > .3) { f.bal.stop(); vx = vz = 0; } if (!f.bal.on) { vx += w[0]; vz += w[1]; } } } else if (!own) { f.legs(0, 0, false); f.guard = false; }
    p.v = damp(p.v, Math.hypot(vx, vz), 12, dt); this.slide(p, vx, vz, dt); if (p.foe && !own && !G) f.legs(vx, vz, !p.running); if (own) p.busy = Math.max(p.busy || 0, T+.05);
  }
  /** moves somebody and stops at walls */
  slide(p, vx, vz, dt) { const v = Math.hypot(vx, vz), d = v*dt; if (d < 1e-5) return; const x = vx/v, z = vz/v, r = this.g.phys.cast(p.x, (p.y || 0)+.8, p.z, x, 0, z, d+.3, GR.ray); const k = r < d+.3 ? Math.max(0, r-.3)/d : 1; p.x += vx*dt*k; p.z += vz*dt*k; }
  /** the right to attack somebody: at most two at a time */
  turn(p, T) { if (this.sides.F.length && this.sides.parted(p)) return false; const L = this.turns; for (let i = L.length-1; i >= 0; i--) if (L[i].p.gone || !L[i].p.foe || L[i].p.rag || L[i].t < T && !L[i].p.f?.mv) L.splice(i, 1); if (L.some(q => q.p === p)) return true; if (L.filter(q => q.p.foe === p.foe).length >= (p.foe === this.me ? this.lv.turns : 2)) return false; L.push({ p, t:T+3.2 }); return true; }
  yield(p) { const i = this.turns.findIndex(q => q.p === p); if (i >= 0) this.turns.splice(i, 1); }
  // ------------------------------------------------------------------ does the blow arrive?
  /** after everybody has been drawn: the fist (foot, elbow, bottle) is followed through the clip and tested against the bodies */
  after(dt) {
    for (const f of this.act) { const M = f.mv; if (!M || !f.up && !f.me) { this.act.delete(f); continue; } if (!M.m || f.t < M.h0-.01 || f.t0 > M.h1+.01 || M.landed >= (M.m.wide || 1)) continue; this.sweep(f, M); } if (this.me.mv) this.act.add(this.me); this.marker(dt); this.injury.fig.swim(this.g.R.cam, dt);
  }
  /** who could be hit by this blow */
  around(f, M) {
    const L = this.cand; L.length = 0; if (!f.me) { const F = M.foe; if (F && (F.up || F.lying) && !F.o.gone) L.push(F); return L; } const A = f.at, low = M.m.at === 'lying', R = M.geo.r+1.1; for (const p of this.g.people.near) { if (p.inCar || p.gone || (p.x-A.x)**2+(p.z-A.z)**2 > R*R || Math.abs((p.y ?? p.y0 ?? 0)-A.y) > 1.6) continue; if (!!(p.rag || p.frozen) !== low) continue; L.push(this.of(p)); }
    if (!L.length && !low && this.g.crowd?.strike && !M.asked) { M.asked = true; const s = Math.sin(A.yaw), c = Math.cos(A.yaw), p = this.g.crowd.strike(A.x, A.z, s, c, M.item ? 1 : .5, M.geo.r+.35); if (p) L.push(this.of(p)); } return L;
  }
  sweep(f, M) {
    const a = f.an, A = f.at, s = f.s, c = M.c, t0 = Math.max(f.t0, M.h0-.01), t1 = Math.min(f.t, M.h1+.01); if (t1 <= t0) return; const L = this.around(f, M), free = !L.length; const n = Math.max(1, Math.ceil((t1-t0)*150)), cy = Math.cos(A.yaw), sy = Math.sin(A.yaw); for (const V of L) V.caps();
    for (let i = 0; i <= n; i++) {
      if (free && i < n) continue; a.at(c, t0+(t1-t0)*i/n, GT); this.tool(a, c.part, GT, M.item, S7); for (let e = 0; e < 6; e += 3) { const x = S7[e], z = S7[e+2]; W1[e] = A.x+(x*cy+z*sy)*s; W1[e+1] = A.y+S7[e+1]*s; W1[e+2] = A.z+(-x*sy+z*cy)*s; }
      const r = S7[6]*s; if (i) for (const V of L) { if (f.hits.has(V)) continue; const C = V.C7; let best = -1, bd = 0; for (let k = 0; k < CAPS.length; k++) { if (CAPS[k][0] === 'arm' || M.m.only && k || k > 6 && M.m.at === 'head') continue; const R = r+C[k*7+6], d2 = Math.min(gap(W1[0], W1[1], W1[2], W1[3], W1[4], W1[5], C, k*7, H1), gap(W0[3], W0[4], W0[5], W1[3], W1[4], W1[5], C, k*7, null)); if (d2 < R*R) { const p = (R-Math.sqrt(d2))*(k === 0 ? 1.5 : 1); if (p > bd) { bd = p; best = k; H2.set(H1); } } }
        if (best >= 0) { this.land(f, V, best, H2, W1[3]-W0[3], W1[5]-W0[5]); if (M.landed >= (M.m.wide || 1) || f.mv !== M) return; } } W0.set(W1);
    }
    if (!M.landed && !M.wall && f.t > (M.h0+M.h1)/2) { M.wall = true; if (f.me || M.item) this.solid(f, M, c); }
  }
  /** the striking part into out: fist, foot, elbow, or the thing in the hand */
  tool(a, part, G, w, out) {
    const s = w && this.arms.seg(w); if (!s) return striker(part, G, out); const M = this.arms.mount(a.sk, a.sex), b = M.b; for (let e = 0; e < 6; e += 3) { const p = e ? s.b : s.a; V1.set(p[0], p[1], p[2]).applyQuaternion(M.q); V1.add(M.t); V1.applyQuaternion(Q1.set(G[b], G[b+1], G[b+2], G[b+3])); out[e] = V1.x+G[b+4]; out[e+1] = V1.y+G[b+5]; out[e+2] = V1.z+G[b+6]; } out[6] = s.r; return out;
  }
  /** nobody was in the way: a wall, a car or a chair may be */
  solid(f, M, c) {
    const A = f.at, w = M.item, T = M.to, foot = /foot|knee/.test(c.part), y0 = A.y+(foot ? .85 : 1.15), dx = (T ? T[0] : W1[3])-A.x, dy = (T ? T[1] : W1[4])-y0, dz = (T ? T[2] : W1[5])-A.z, l = Math.hypot(dx, dy, dz) || 1, R = l+(T ? .3 : .10), h = this.g.phys.castN(A.x, y0, A.z, dx/l, dy/l, dz/l, R, SOLID); if (!h || h.timeOfImpact < .2) return; const K = h.collider, car = K.parent()?.userData?.car, it = K.item, s = h.timeOfImpact, x = A.x+dx/l*s, y = y0+dy/l*s, z = A.z+dz/l*s, n = h.normal, e = w ? 160*w.D.d*(M.m.heavy ? 1.3 : 1) : foot ? 150 : 90;
    const r = this.g.damage?.hit({ x, y, z, nx:n.x, ny:n.y, nz:n.z, dx:dx/l, dy:dy/l, dz:dz/l, e, kind:w ? 'bat' : 'blow', by:f.me ? 'player' : f.o, thing:w ? w.n : foot ? 'foot' : 'fist', col:K }); let m = r?.mat || (car ? 'car' : it ? STUFF[BRK[it.o.brk]?.[2]] || 'wood' : 'stone'); m = { plaster:'stone', concrete:'stone', shutter:'metal' }[m] || m; M.landed = 9; f.slow = .05;
    if (w) this.play(`hit.${w.D.snd}.${m}`, { x, y, z }, .7); else { this.play(foot ? 'hit.kick.body' : 'hit.fist.body', { x, y, z }, .35); if (m === 'stone' || m === 'metal') this.injury.hit(f.me ? this.g.player : f.o, foot ? 'foot' : 'hand', /L$/.test(c.part) ? 'l' : 'r', 'blunt', foot ? 7 : M.d*1.05); } if (f.me) this.g.rig.hit(dx/l, dz/l, w ? .5 : .3); if (!r) this.g.particles.emit(w && w.D.mat === 'metal' && m !== 'wood' ? 'spark' : 'dust', x+n.x*.03, y, z+n.z*.03, w ? 7 : 2, [n.x*1.6, .7, n.z*1.6], 1, { size:.5, life:.6 });
    if (car) { const v = car.v, dv = Math.min(1.2, e/420); (this.g.cars.ev ||= []).push({ c:car, dv, x, y, z, px:x, py:y, pz:z, l:[clamp((x-v.x)*v.rx+(z-v.z)*v.rz, -v.model.wid/2, v.model.wid/2), y-v.y, clamp((x-v.x)*v.fx+(z-v.z)*v.fz, -v.model.len/2, v.model.len/2)] }); car.hurt = (car.hurt || 0)+dv; this.g.people.stim('crash', x, z, 24, null, 1); this.g.emit('carhit', car, f.me ? 'player' : f.o, e); }
    if (it?.o.brk) this.knock(it, dx/l, dz/l, w ? 3.4 : foot ? 3 : 1.7, w ? 26 : foot ? 30 : 12); if (w) this.arms.wear(f, w, m === 'stone' || m === 'metal' ? 1.4 : 1);
  }
  /** street furniture gives way to a kick, a blow or something thrown; v = speed, m = mass behind it */
  knock(e, dx, dz, v, m) { const k = BRK[e.o.brk]; if (!k || e.off || v*Math.min(1, m*3/k[1]) < k[0]) return false; const f = this.fake ||= { body:{ applyImpulse() {} }, car:null, mass:60, model:{ len:.1, wid:.1 }, fx:0, fz:1, rx:1, rz:0 }; f.speed = v; f.vx = dx*v; f.vz = dz*v; f.x = e.a[0]-dx; f.y = e.a[1]; f.z = e.a[2]-dz; f.mass = m; this.g.breakables.smash(e, f, k); return true; }
  /** a blow has arrived. k = capsule, H = points of contact, tx tz = way of the fist */
  land(A, V, k, H, tx, tz) {
    const M = A.mv, m = M.m, a = A.at, v = V.at, w = M.item; let dx = v.x-a.x, dz = v.z-a.z; const d = Math.hypot(dx, dz) || 1, tl = Math.hypot(tx, tz) || 1; dx = dx/d*.62+tx/tl*.38; dz = dz/d*.62+tz/tl*.38; A.hits.add(V); if (V.inv > 0) { M.landed = 9; A.open = .9; if (!A.me && A.o.fi) A.o.fi.L = null; this.play('swing.light', V, .4); return; } M.landed++; A.tense = 4; if (A.me) A.foe = V;
    const B = this.B, foot = /^(foot|knee)/.test(M.c.part); B.dx = dx; B.dz = dz; B.d = M.d; B.k = M.k; B.m = m; B.w = w; B.touch = true; B.foot = foot; B.point = m === MOVES.stab; B.how = w ? w.D.blade ? 'blade' : 'bat' : 'fist'; B.snd = w ? `hit.${w.D.snd}.body` : m.soft ? 'grab' : foot ? 'hit.kick.body' : M.k > 1 ? 'hit.heavy.body' : 'hit.fist.body'; this.blow(A, V, k, H, B); if (w) this.arms.wear(A, w);
  }
  /** something thrown has met somebody; sp = its speed */
  thrown(e, V, k, H, sp) {
    const w = e.w, F = e.fly, A = F.by === 'player' ? this.me : this.of(F.by), m = Math.min(12, this.arms.loose.item(w.n)?.mass || .4), D = w.D, E = .5*m*sp*sp, B = this.B; e.fly = null; const d = clamp(4+E*.15*(D.blade ? 1.5 : 1), 2, 34); B.dx = e.vx/sp; B.dz = e.vz/sp; B.d = d; B.k = d > 24 ? 3 : d > 13 ? 2 : d > 6 ? 1 : 0; B.m = this.flung ||= { push:1.4, up:10, heavy:1 }; B.m.push = clamp(E*.018, .5, 3.4); B.w = w; B.touch = false; B.foot = false; B.point = !!D.blade; B.how = D.blade ? 'blade' : 'throw'; B.snd = `hit.${D.snd || 'stick'}.body`; this.blow(A, V, k, H, B);
    if (D.wet) this.g.particles.emit('water', H[0], H[1], H[2], 9, [B.dx, 1, B.dz], 1.5, { size:.5 }); if (D.mat === 'glass' || D.wet && sp > 8) this.arms.loose.shatter(e); else { e.b?.setLinvel({ x:-e.vx*.18, y:1.1, z:-e.vz*.18 }, true); e.vx *= -.18; e.vy = 1.1; e.vz *= -.18; }
  }
  /** what a hit does. B: dx dz = its direction, d damage, k force, m = push, up, heavy, soft; w = thing, touch = hand to hand, how, snd */
  blow(A, V, k, H, B) {
    this.sides.blow(A, V); const g = this.g, m = B.m, v = V.at, o = V.o, low = V.lying, z = CAPS[k][0], how = B.how; let dx = B.dx, dz = B.dz; { const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; }
    // the same push seen by the one who gets it: x to the left, z to the front
    const y = low ? 0 : v.yaw, c = Math.cos(y), s = Math.sin(y), lx = dx*c-dz*s, lz = dx*s+dz*c, side = Math.abs(lx) > Math.abs(lz)*(z === 'head' ? .62 : 1.2) ? (lx < 0 ? 'l' : 'r') : lz < 0 ? 'f' : 'b', X = (H[0]+H[3])/2, Y = (H[1]+H[4])/2, Z = (H[2]+H[5])/2;
    if (V.guarding && Math.abs(wrap(Math.atan2(-dx, -dz)-v.yaw)) < 1.35) { // caught with the forearms
      V.stam -= .15+.17*(m.heavy || 0)+.05*B.k; const broke = (m.heavy >= 2 && !V.item) || V.stam <= 0, w = V.item || B.w; if (B.touch) A.slow = V.slow = .035; this.play(w ? `hit.${w.D.snd}.wood` : 'hit.block', V, .5+.25*(m.heavy || 0)); if (V.me || A.me) g.rig.hit(dx, dz, .25); if (!broke) { V.an.parry(); V.px = dx*1.1; V.pz = dz*1.1; V.blocked = g.time; if (B.d > 2) this.hurt(V, B.d*(B.w && !V.item ? .3 : .12), A, z, how); if (!V.item && B.d > 9) this.injury.hit(o, B.w && hash2(o) < .3 ? 'hand' : 'fore', lx > 0 ? 'l' : 'r', how === 'blade' ? 'edge' : 'blunt', B.d*(B.w ? 1.5 : .8), { by:A.o }); return; } V.stam = .4; V.guard = false; V.react('chest', 'f', 2, dx*m.push*.7, dz*m.push*.7, lx, lz, 0); this.hurt(V, B.d*.35, A, z, how); if (!V.me) provoke(this, o, A, how); return; }
    const w = side === 'b' && z !== 'leg' && z !== 'head' ? ZONE.back : ZONE[z], dmg = B.d*w*(.92+Math.random()*.16)*(V.open > 0 ? 1.25 : 1), hp = V.me ? o.health : o.hp, left = hp-dmg*(V.me ? PLAYER.armour : 1);
    const seat = !V.me && o.state === 'sit', fall = !low && (B.k >= 3 || (V.me ? B.k === 2 && V.stam < .12 : left <= KO.hp && (B.k > 0 || left < 14) || seat && Math.random() < .5)), hard = fall ? 3 : B.k; if (B.touch) A.slow = HOLD[hard]; V.slow = HOLD[hard]; V.stam = Math.max(0, V.stam-.12*(1+hard));
    this.play(B.snd, { x:X, y:Y, z:Z }, .55+.15*hard); if (hard > 0 && Math.random() < .35+.2*hard) this.voice('pain', V, .4+.2*hard); if (V.me || A.me && B.touch) g.rig.hit(dx, dz, V.me ? .5+hard*.25 : .28+hard*.2);
    if (how === 'blade' || z === 'head' && hard > 1 && !m.soft && how !== 'gun') g.particles.emit('blood', X, Y, Z, 5+hard*2+(how === 'blade' ? 3 : 0), [dx*2.3, .7, dz*2.3], 1.3, { size:.2, life:.42, w:.03 }); else if (hard > 0) g.particles.emit('dust', X, Y, Z, 1, [dx*.3, .1, dz*.3], .2, { size:.35, life:.4, o:.4 });
    if (low) { const r = V.me ? o.hero.rag : o.rag; r?.push(dx*14, 6, dz*14, PIECE[k]); this.hurt(V, dmg, A, z, how); if (B.d > 4 && !m.soft) { V.by = A.o; this.injury.blow(V, k, H, lx, lz, B.d*.9, how, B.foot, B.point); } if (!V.me) provoke(this, o, A, how); return; }
    V.sore = PIECE[k]; if (fall) this.fell(V, dx, dz, m, k, B.d, left); else { const u = m.push*.42*(1+.1*B.k)*this.weight(A, V, m, B, dx, dz), tw = z === 'head' || z === 'chest' ? lx*(side === 'l' || side === 'r' ? 1.1 : .4) : 0; if (seat) this.unseat(o); if (V.me && !B.k && V.mv?.m) V.an.jolt(z, lx, lz, 3, tw); else V.react(z, side, B.k, dx*u, dz*u, lx, lz, tw); if (z === 'leg' && V.bal.on) V.bal.swept(k > 8 ? 1 : 0, dx, dz, .12+.12*B.k); }
    this.hurt(V, dmg, A, z, how, fall && left > 0); if (B.d > 4 && !m.soft) { V.by = A.o; this.injury.blow(V, k, H, lx, lz, B.d*(.94+Math.random()*.12), how, B.foot, B.point); } if (!V.me) provoke(this, o, A, how);
  }
  /** what stands behind a blow: the weight of the one who strikes, his speed, and how tired he is */
  weight(A, V, m, B, dx, dz) { const q = clamp(this.mass(A)/this.mass(V), .55, 1.8), run = B.touch ? A.M.run || 0 : 0; return Math.sqrt(q)*(.72+.28*A.stam)+(run > 2.4 && B.touch ? (B.foot || m.soft ? .14 : .10)*(run-1.6)*q : 0); }
  /** the balance is lost: falls with the speed he has, turning about his own feet */
  tumble(V, vx, vz, o = {}) {
    const p = V.o, t = o.trip ? 1.25 : .85, vel = [vx*.95, -.15, vz*.95], spin = [vz*t, 0, -vx*t]; V.end(); if (V.me) p.fall(vel, 0, spin); else this.g.people.down(p, vel, spin); const r = V.me ? p.hero.rag : p.rag; if (r) { r.mild = .55; r.tone = p.alive ? clamp(.35+.65*(o.tone ?? 1)) : 0; r.sore = V.sore || null; } this.g.after(.45, () => this.play('hit.slam', V, .45+.12*Math.hypot(vx, vz))); if (!V.me) this.yield(p); this.g.emit('fell', V.me ? 'player' : p, o.trip ? 'trip' : 'push');
  }
  /** a staggering body meets something hard with v metres per second (balance.js). Returns true when he goes down */
  slammed(V, H, v) {
    const g = this.g, o = V.o, e = .5*this.mass(V)*v*v, by = V.by && V.by !== o ? V.by : null, at = { x:H.x, y:H.y, z:H.z }; if (H.it?.o.brk && this.knock(H.it, -H.nx, -H.nz, v*1.5, 42)) { V.bal.vx *= .7; V.bal.vz *= .7; if (v > 1.3 && H.low) { this.tumble(V, V.bal.vx, V.bal.vz, { trip:true, tone:V.bal.tone }); return true; } }
    const r = g.damage?.hit?.({ x:H.x, y:H.y, z:H.z, nx:H.nx, ny:0, nz:H.nz, dx:-H.nx, dy:0, dz:-H.nz, e:e*.6, kind:'body', by:by === g.player ? 'player' : by, col:H.col }); this.play('hit.slam', V, clamp(.25+.22*v)); if (H.car) { this.play('hit.fist.car', at, clamp(.3+.2*v)); this.dent(H.car, at.x, at.y, at.z, e, V.me || by === g.player ? 'player' : by || o, by === g.player || V.me); } else if (!r) g.particles.emit('dust', H.x+H.nx*.05, H.y, H.z+H.nz*.05, 2+v*2|0, [H.nx*.5, .3, H.nz*.5], .8, { size:.5, life:.7, o:.5 });
    const c = Math.cos(o.yaw), s = Math.sin(o.yaw), lx = -H.nx*c+H.nz*s, lz = -H.nx*s-H.nz*c; V.an.jolt(H.low ? 'belly' : 'chest', lx, lz, 3.2+2*v, 0); if (v > 1.7 && !H.low) V.an.jolt('head', lx, lz, 1.5*v, 0); V.stun = Math.max(V.stun, (.22+.16*v)*(V.me ? this.lv.stun : 1)); V.bal.tone = Math.max(.15, V.bal.tone-.10*v); if (V.me) g.rig.hit(-H.nx, -H.nz, .3+.2*v);
    if (v > 1.25) { const d = (v-.9)*6.5, side = H.side > 0 ? 'l' : 'r', head = !H.low && v > 2.1 && this.rand() < .45; this.hurt(V, d, by ? this.of(by === g.player ? 'player' : by) : V, head ? 'head' : 'back', 'fall'); this.injury.hit(o, head ? H.back ? 'head' : 'brow' : H.low ? H.back ? 'tail' : 'thigh' : H.back ? 'back' : 'shoulder', side, 'blunt', d*(head ? 1.5 : 1.7), { by }); if (d > 6 && this.rand() < .7) this.voice('pain', V, .7); }
    if (!o.alive) return true; if (H.low && v > 1.45) { this.tumble(V, -H.nx*v*.95, -H.nz*v*.95, { trip:true, tone:V.bal.tone }); return true; } if (!V.me && o.hp <= KO.hp || V.bal.tone < .22) { this.tumble(V, H.nx*.25, H.nz*.25, { tone:.1 }); return true; } return false;
  }
  /** a dent and what follows from it */
  dent(c, x, y, z, e, by, mine) { const v = c.v; if (!v) return; const dv = Math.min(1.2, e/420); (this.g.cars.ev ||= []).push({ c, dv, x, y, z, px:x, py:y, pz:z, l:[clamp((x-v.x)*v.rx+(z-v.z)*v.rz, -v.model.wid/2, v.model.wid/2), y-v.y, clamp((x-v.x)*v.fx+(z-v.z)*v.fz, -v.model.len/2, v.model.len/2)] }); c.hurt = (c.hurt || 0)+dv; if (mine) { this.g.people.stim('crash', x, z, 24, null, 1); this.g.emit('carhit', c, by, e); } }
  /** off the feet: the body becomes a ragdoll that carries the push of the blow, most of it where it was hit */
  fell(V, dx, dz, m, k, d = 10, left = 99) { const o = V.o, p = .55+m.push*.30, up = m.up || 8; V.end(); if (V.me) o.fall([dx*p, .5+up*.02, dz*p], 0, [dz*1.2, 0, -dx*1.2]); else this.g.people.down(o, [dx*p, .5+up*.02, dz*p], [dz*1.2, 0, -dx*1.2]); const r = V.me ? o.hero.rag : o.rag; if (r) { r.mild = .55; r.sore = PIECE[k]; r.tone = !o.alive || left <= 0 ? 0 : V.me ? .9 : left <= KO.hp ? k ? .12 : .04 : .75; if (k === 0 && !V.me) r.shock = .25; const h = k === 0, J = h ? 15+Math.min(30, d)*.5 : 30+Math.min(30, d)*2; r.push(dx*J, h ? up*.35 : up*.6, dz*J, PIECE[k]); if (h) r.push(dx*24, up*.5, dz*24, 'chest'); } this.g.after(.42, () => this.play('hit.slam', V, .6)); this.yield(o); }
  /** gets up from a chair without a word */
  unseat(p) { if (p.spot) { p.spot.occ--; p.spot = null; } p.group = null; p.hold(null); p.arms = null; p.pose = null; p.state = 'walk'; p.edge = null; }
  /** somebody has been grabbed, thrown or tackled: what he makes of it */
  held(p, A) { provoke(this, p, A, 'fist'); if (this.rand() < .6) p.bark(p.courage > .5 ? 'hitme' : 'beg', 1); }
  provoked(p, A) { provoke(this, p, A, 'fist'); }
  /** the damage itself */
  hurt(V, d, A, z, how, ko) { if (V.me) { d *= PLAYER.armour; const P = V.o, c = A.o?.squad; if (c && (how !== 'gun' || this.police.force.k < 4) && P.health-d < 4) { d = Math.max(0, P.health-4); if (!P.hero.rag) P.fall([P.vx*.5, .3, P.vz*.5]); this.police.bust = 9; } else if (c && how === 'gun' && this.police.force.k === 3) this.police.force.down(); P.hurt(d, { by:A.o, how, fight:true }); } else this.g.people.harm(V.o, d, A.me ? 'player' : A.o, how, { ko, zone:z }); }
  // ------------------------------------------------------------------ a mark under the one the player has in view
  marker(dt) {
    const g = this.g, f = this.me, F = f.foe, on = !!F && F.up && (f.guard || f.tense > 0 || g.player.aiming) && !g.player.car; this.mv = damp(this.mv || 0, on ? 1 : 0, on ? 14 : 8, dt); if (this.mv < .02) { if (this.mk) this.mk.visible = this.mk0.visible = false; return; }
    if (!this.mk) { const m = new THREE.MeshBasicMaterial({ color:0xffffff, transparent:true, opacity:.5, depthWrite:false, fog:false, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-4 }); const geo = () => new THREE.RingGeometry(.40, .455, 60).rotateX(-Math.PI/2); this.mk = new THREE.Mesh(geo(), m); this.mk0 = new THREE.Mesh(geo(), m.clone()); for (const o of [this.mk, this.mk0]) { o.renderOrder = 4; g.R.scene.add(o); } }
    const M = this.mk; M.visible = true; if (F) { M.position.set(F.at.x, (F.at.y ?? 0)+.03, F.at.z); const w = F.mv && F.mv.foe === f && F.due < .5; this.red = damp(this.red || 0, w ? 1 : 0, 22, dt); } M.material.color.setRGB(1, 1-.86*(this.red || 0), 1-.9*(this.red || 0)); /* the bright part of the ring is what he can still take; it turns red and grows when his blow is on the way */ const r = this.red || 0, W = this.mk0; if (F) { const h = F.me ? 1 : clamp((F.o.hp-KO.hp)/(100-KO.hp)); this.arc = damp(this.arc ?? h, h, 9, dt); M.geometry.setDrawRange(0, 6*Math.max(1, Math.round(60*this.arc))); } M.rotation.y = g.rig.yaw+Math.PI/2; M.material.opacity = this.mv*(.55+.4*r); M.scale.setScalar(1+.16*r*this.lv.warn); W.visible = true; W.position.copy(M.position); W.scale.copy(M.scale); W.material.color.copy(M.material.color); W.material.opacity = this.mv*(.12+.35*r);
  }
  /** what the hands do beside the legs: throwing, putting on handcuffs */
  handle(dt) { for (const f of this.hands) { const h = f.hand; if (!h || !f.alive || f.lying) { f.hand = null; this.hands.delete(f); continue; } h.t += dt; if (h.fn && h.t >= h.at) { const q = h.fn; h.fn = null; q(); } if (h.t >= h.end) { if (f.hand === h) f.hand = null; if (!f.hand) this.hands.delete(f); } } }
  /** once per frame with the other systems */
  /** words that must be said to somebody: he turns to him first (life/present.js) */
  tell(p, text, loud) { const G = this.g.present; if (!p || p.gone) return; if (G?.text) G.text(p, text, loud ? { must:true, loud:'loud' } : { must:true }); else p.speak(text); }
  /** a line of the dialogue data by kind: he turns to him first, nobody talks after somebody who has gone. o.must = has to be said, o.loud = 'loud' across the street */
  line(p, kind, to = 'player', o) { const K = this.g.scape?.talk, l = K && p && !p.gone && p.alive ? K.L.pick(kind.split(' '), p, K.ctx(p), K.V) : null; return l ? K.line(p, l, to?.sex || 'm', to, o) : 0; }
  /** somebody who stands near says something about it, once in a while */
  remark(kind, x, z, r = 8, to = null, gap = 16) {
    const g = this.g, T = g.time, M = this.said ||= {}; if (M[kind] > T || g.missions?.quiet) return null; let b = null, bd = r*r; for (const p of g.people.near) { if (!p.alive || p.gone || p.rag || p.frozen || p.foe || p.duty || p.mission || p.inCar || p.crowd !== undefined || /flee|down|up/.test(p.state) || p.say > g.people.time) continue; const d = dist2(p.x, p.z, x, z); if (d < bd && d > .6) { bd = d; b = p; } } if (!b || !this.line(b, kind, to || { x, y:g.city.T(x, z), z })) return null; M[kind] = T+gap; return b;
  }
  /** hands on the knees after a long fight, as long as nothing else is to be done */
  pant(dt) { for (const f of this.panting) { const o = f.o, a = f.an, q = f.puff, v = f.me ? o.speed : o.v || 0; f.idle = v < .15 && f.up && !f.busy && f.tense <= 0 && !f.guard && a.mode === 'loco' && !a.layers.length ? (f.idle || 0)+dt : 0; a.puff = damp(a.puff || 0, f.idle > (f.me ? 1.4 : .15) ? clamp((q-.32)*2.6) : 0, f.idle ? 3 : 9, dt); a.pt = (a.pt || 0)+dt; if (q < .3 && a.puff < .02 || o.gone) { a.puff = 0; this.panting.delete(f); } } }
  /** a fight is over: out of breath, and still something to say */
  cooled(p, F) { const q = p.f?.puff || 0; if (q > .4 && F && !p.rag && p.state !== 'sit') this.g.people.stop(p, 2+4*q, F.at.x, F.at.z); this.g.after(1+Math.random(), () => { if (p.gone || !p.alive || p.rag || p.frozen || p.foe || /flee|down|fight/.test(p.state) || F && !F.alive) return; this.line(p, 'fight_after', F ? F.me ? 'player' : F.o : 'player'); }); }
  update(dt) { const f = this.me; if (dt > 0) { this.handle(dt); this.grips.step(dt); this.sides.step(dt); this.pant(dt); } this.arms.update(dt); this.guns.update(dt); this.deals.update(dt); this.holdup.update(dt); this.alarm.update(dt); this.injury.update(dt); this.help.update(dt); this.crash.update(dt); this.crew.update(dt); if (dt > 0) this.pads = (f.tense > 0 || f.guard || f.item || this.threat(5) ? ' fight' : '')+(this.arms.any ? ' armed' : '')+(this.arms.cur?.D.gun ? ' gun' : '')+((g => g.focus.on || g.guns.on && g.focus.ready)(this) ? ' slowmo' : '')+(this.police.near ? ' cops' : ''); this.rescue.update(dt); this.heat.update(dt); this.police.update(dt); this.status.update(dt); }
}
