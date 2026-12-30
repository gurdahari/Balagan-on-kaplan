// The fight itself: turns the wishes of the player into blows, finds out whom they are meant for, measures whether they arrive and what they do.
import { THREE } from '../render/shared.js';
import { NB } from '../actors/anim.js';
import { clamp, damp, dampAngle, wrap, smooth } from '../core/util.js';
import { GR } from '../phys/world.js';
import { Fighter } from './fighter.js';
import { CAPS, gap, striker } from './body.js';
import { think, provoke } from './brains.js';
import { Rescue } from './rescue.js';
import { Status } from './status.js';
import { MOVES, COMBO, ZONE, HOLD, KO, PLAYER, SND } from '../../data/weapons.js';
const GT = new Float32Array(NB*7), S7 = new Float32Array(7), W0 = new Float32Array(6), W1 = new Float32Array(6), H1 = new Float32Array(6), H2 = new Float32Array(6), any = L => L[Math.random()*L.length|0];
/** pieces of the ragdoll by the capsule that was hit */
const PIECE = ['head','chest','pelvis','armL','foreL','armR','foreR','thighL','calfL','thighR','calfR'];
export class Combat {
  constructor(g) { this.g = g; this.me = g.player.f = new Fighter(this, g.player); this.act = new Set(); this.turns = []; this.hold = 0; this.kickT = 0; this.cand = []; this.mk = null; this.status = new Status(g); this.rescue = new Rescue(this); }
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
  /** what the buttons mean right now */
  read(dt, l, run, dir) {
    const g = this.g, I = g.input, f = this.me, hot = this.threat(4.2), gd = I.is('guard') && !run; f.guard = gd && !f.mv && f.stun <= 0; const want = (k, o) => { f.wish = { k, ...o }; f.wt = .34; };
    if (I.press('hit')) { this.hold = 1e-4; if (gd) { const T = this.coming(.36); want(T ? 'counter' : 'shove', { F:T }); } else want('light'); } else if (this.hold && I.is('hit')) { this.hold += dt; if (this.hold > .23) { this.hold = 0; want('heavy'); f.wt = .8; } } else this.hold = 0;
    if (I.press('kick')) { this.kickT = 1e-4; want('kick'); } else if (this.kickT && I.is('kick')) { this.kickT += dt; if (this.kickT > .26) { this.kickT = 0; want('round'); f.wt = .8; } } else this.kickT = 0;
    if (I.press('jump') && (gd || f.tense > 0 && hot && !run)) { const y = l > .05 ? dir : f.foe ? Math.atan2(g.player.x-f.foe.at.x, g.player.z-f.foe.at.z) : g.player.yaw+Math.PI; want('dodge', { x:Math.sin(y), z:Math.cos(y) }); this.jumped = g.time; }
  }
  /** somebody on the feet who means harm, within r metres */
  threat(r) { const P = this.g.player; for (const p of this.g.people.near) if (p.foe === this.me && !p.rag && !p.frozen && p.alive && (p.x-P.x)**2+(p.z-P.z)**2 < r*r) return p; return null; }
  /** the fighter whose blow reaches the player within s seconds */
  coming(s) { let b = null, t = s; for (const f of this.act) if (f.mv?.foe === this.me && f.due < t) { t = f.due; b = f; } return b; }
  /** whom a blow is meant for: somebody close in the direction of the stick, of the body or of the view; enemies first */
  choose(l, dir, o = {}) {
    const g = this.g, P = g.player, f = this.me, look = l > .05 ? dir : f.tense > 0 && f.foe ? P.yaw : g.rig.yaw; let b = null, bs = 1e9; for (const p of g.people.near) {
      if (!p.alive || p.inCar || Math.abs((p.y ?? p.y0 ?? 0)-P.y) > 1.5) continue; const low = !!(p.rag || p.frozen), dx = p.x-P.x, dz = p.z-P.z, d = Math.hypot(dx, dz), foe = p.foe === f, a = Math.abs(wrap(Math.atan2(dx, dz)-look)); if (low ? d > 1.3 || !o.low : d > (o.r || (foe ? 3.6 : f.tense > 0 || P.speed > 4 ? 2.9 : 2.2)) || a > (foe ? 2.3 : 1.05) && d > .7) continue;
      const s = d+a*1.1-(f.foe?.o === p ? .9 : 0)-(foe ? 1.2 : 0)+(low ? 2.5 : 0); if (s < bs) { bs = s; b = p; } }
    return b ? this.of(b) : null;
  }
  /** a wish becomes a blow */
  begin(w, l, dir) {
    const g = this.g, f = this.me, P = g.player, was = f.mv; f.wish = null; if (w.k === 'dodge') { f.dodge(w.x, w.z); return; }
    const F = w.F || this.choose(l, dir, { low:w.k !== 'shove' }); let n, o = {}; f.chain = was && !was.dodge || f.rest < .5 ? f.chain+1 : 0; const c = f.chain;
    if (F?.lying) n = 'stomp'; else if (w.k === 'counter') { n = 'counter_r'; F.slow = Math.max(F.slow, .22); F.open = .7; } else if (w.k === 'shove') n = 'shove'; else if (w.k === 'kick') n = l > .05 && F && Math.abs(wrap(dir-Math.atan2(F.at.x-P.x, F.at.z-P.z))) > 1 ? 'kick_low' : c%2 ? 'kick_low' : 'kick_front'; else if (w.k === 'round') n = 'kick_round'; else if (w.k === 'heavy') n = COMBO.heavy[c%3];
    else { const close = F && f.need('jab_l', F) < -.20; if (close) n = COMBO.near[c%3]; else { const L = l > .05 && c > 2 ? COMBO.quick : COMBO.light; n = L[c%L.length]; } if (P.speed > 4.4 && !was) { n = 'kick_front'; o.power = 1.15; } }
    if (F) f.foe = F; f.yawT = l > .05 ? dir : F ? undefined : g.rig.yaw; const need = F && !F.lying ? f.need(n, F) : 0; if (need > .85) { f.rush = { foe:F, n, t:.62, o, u:0 }; f.mv = null; f.tense = 3.5; f.an.stance(null); f.an.arms(false, false); if (f.an.mode !== 'loco') f.an.loco(.12); } else f.go(n, F, o);
  }
  /** on foot, once per frame before the physics; true = the fight decides about the way of the player this time */
  control(dt, l, run, dir) {
    const g = this.g, P = g.player, f = this.me; if (f.foe && l > .05 && (f.guard || f.tense > 0) && !run) { const e = wrap(Math.atan2(f.foe.at.x-P.x, f.foe.at.z-P.z)-g.rig.yaw); if (Math.abs(e) < 1) dir += e; } // forward means towards the other one
    if (g.missions?.busy) { f.guard = false; f.wish = null; } else this.read(dt, l, run, dir);
    if (f.foe && (!f.foe.alive || f.foe.lying && f.rest > .6 || Math.hypot(f.foe.at.x-P.x, f.foe.at.z-P.z) > 7)) f.foe = null; { const T = !run && this.threat(3.4); if (T) { f.tense = Math.max(f.tense, .8); if (!f.foe || !f.foe.up || f.foe.o.foe !== f) f.foe = this.of(T); } } if (f.guard && !f.foe && !f.mv) f.foe = this.choose(0, 0, { r:3 });
    if (f.wish && f.free(f.wish.k === 'dodge' || f.wish.k === 'counter')) this.begin(f.wish, l, dir); const own = f.step(dt); if (own) { P.vx = f.vx; P.vz = f.vz; f.legs(0, 0, !f.rush); return true; }
    // after a blow the fists stay up for a while: steps around the other one, always facing him
    if (run && l > .05 && !f.guard) { f.tense = 0; f.legs(0, 0, false); return false; } if (!f.guard && f.tense <= 0) { f.legs(0, 0, false); return false; }
    const v = f.guard ? 1.45 : 2.05, tx = l > .05 ? Math.sin(dir)*v*Math.min(1, l) : 0, tz = l > .05 ? Math.cos(dir)*v*Math.min(1, l) : 0; P.vx = damp(P.vx, tx+f.vx, 11, dt); P.vz = damp(P.vz, tz+f.vz, 11, dt); const F = f.foe; if (F) P.yaw = dampAngle(P.yaw, Math.atan2(F.at.x-P.x, F.at.z-P.z), 12, dt); else if (f.guard) P.yaw = dampAngle(P.yaw, g.rig.yaw, 10, dt); else if (l > .05) P.yaw = dampAngle(P.yaw, dir, 9, dt); f.legs(P.vx, P.vz, true); return true;
  }
  // ------------------------------------------------------------------ people
  /** somebody with a foe, or who is just being hit, for one step; moves the person */
  drive(p, dt) {
    const f = p.f, own = f.step(dt), T = p.P.time; dt *= f.k; if (!own && f.then) { const q = f.then; f.then = null; q(); } if (p.gone || p.rag) return; let vx = f.vx, vz = f.vz; if (p.foe) { const w = think(this, p, f, dt, own); if (w && !own) { vx += w[0]; vz += w[1]; } } else if (!own) { f.legs(0, 0, false); f.guard = false; }
    p.v = damp(p.v, Math.hypot(vx, vz), 12, dt); this.slide(p, vx, vz, dt); if (p.foe && !own) f.legs(vx, vz, !p.running); if (own) p.busy = Math.max(p.busy || 0, T+.05);
  }
  /** moves somebody and stops at walls */
  slide(p, vx, vz, dt) { const v = Math.hypot(vx, vz), d = v*dt; if (d < 1e-5) return; const x = vx/v, z = vz/v, r = this.g.phys.cast(p.x, (p.y || 0)+.8, p.z, x, 0, z, d+.3, GR.ray); const k = r < d+.3 ? Math.max(0, r-.3)/d : 1; p.x += vx*dt*k; p.z += vz*dt*k; }
  /** the right to attack somebody: at most two at a time */
  turn(p, T) { const L = this.turns; for (let i = L.length-1; i >= 0; i--) if (L[i].p.gone || !L[i].p.foe || L[i].p.rag || L[i].t < T) L.splice(i, 1); if (L.some(q => q.p === p)) return true; if (L.filter(q => q.p.foe === p.foe).length >= 2) return false; L.push({ p, t:T+3.2 }); return true; }
  yield(p) { const i = this.turns.findIndex(q => q.p === p); if (i >= 0) this.turns.splice(i, 1); }
  // ------------------------------------------------------------------ does the blow arrive?
  /** after everybody has been drawn: the fist (foot, elbow, bottle) is followed through the clip and tested against the bodies */
  after(dt) {
    for (const f of this.act) { const M = f.mv; if (!M || !f.up && !f.me) { this.act.delete(f); continue; } if (M.dodge || f.t < M.h0-.01 || f.t0 > M.h1+.01 || M.landed >= (M.m.wide || 1)) continue; this.sweep(f, M); } if (this.me.mv) this.act.add(this.me); this.marker(dt);
  }
  /** who could be hit by this blow */
  around(f, M) {
    const L = this.cand; L.length = 0; if (!f.me) { const F = M.foe; if (F && (F.up || F.lying) && !F.o.gone) L.push(F); return L; } const A = f.at, low = M.m.at === 'lying'; for (const p of this.g.people.near) { if (p.inCar || p.gone || (p.x-A.x)**2+(p.z-A.z)**2 > 2.4*2.4 || Math.abs((p.y ?? p.y0 ?? 0)-A.y) > 1.6) continue; if (!!(p.rag || p.frozen) !== low) continue; L.push(this.of(p)); }
    if (!L.length && !low && this.g.crowd?.strike && !M.asked) { M.asked = true; const s = Math.sin(A.yaw), c = Math.cos(A.yaw), p = this.g.crowd.strike(A.x, A.z, s, c, .5, M.geo.r+.35); if (p) L.push(this.of(p)); } return L;
  }
  sweep(f, M) {
    const a = f.an, A = f.at, s = f.s, c = M.c, t0 = Math.max(f.t0, M.h0-.01), t1 = Math.min(f.t, M.h1+.01); if (t1 <= t0) return; const L = this.around(f, M); if (!L.length) return; const n = Math.max(1, Math.ceil((t1-t0)*150)), cy = Math.cos(A.yaw), sy = Math.sin(A.yaw); for (const V of L) V.caps();
    for (let i = 0; i <= n; i++) {
      a.at(c, t0+(t1-t0)*i/n, GT); this.tool(f, c, GT); for (let e = 0; e < 6; e += 3) { const x = S7[e], z = S7[e+2]; W1[e] = A.x+(x*cy+z*sy)*s; W1[e+1] = A.y+S7[e+1]*s; W1[e+2] = A.z+(-x*sy+z*cy)*s; }
      const r = S7[6]*s; if (i) for (const V of L) { if (f.hits.has(V)) continue; const C = V.C7; let best = -1, bd = 0; for (let k = 0; k < CAPS.length; k++) { if (CAPS[k][0] === 'arm' || M.m.only && k || k > 6 && M.m.at === 'head') continue; const R = r+C[k*7+6], d2 = Math.min(gap(W1[0], W1[1], W1[2], W1[3], W1[4], W1[5], C, k*7, H1), gap(W0[3], W0[4], W0[5], W1[3], W1[4], W1[5], C, k*7, null)); if (d2 < R*R) { const p = (R-Math.sqrt(d2))*(k === 0 ? 1.5 : 1); if (p > bd) { bd = p; best = k; H2.set(H1); } } }
        if (best >= 0) { this.land(f, V, best, H2, W1[3]-W0[3], W1[5]-W0[5]); if (M.landed >= (M.m.wide || 1) || f.mv !== M) return; } } W0.set(W1);
    }
  }
  /** the striking part of the blow into S7 */
  tool(f, c, G) { striker(c.part, G, S7); }
  /** a blow has arrived. k = capsule, H = points of contact, tx tz = way of the fist */
  land(A, V, k, H, tx, tz) {
    const g = this.g, M = A.mv, m = M.m, a = A.at, v = V.at, o = V.o, low = V.lying; let z = CAPS[k][0], dx = v.x-a.x, dz = v.z-a.z; const d = Math.hypot(dx, dz) || 1, tl = Math.hypot(tx, tz) || 1; dx = dx/d*.62+tx/tl*.38; dz = dz/d*.62+tz/tl*.38; { const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; } A.hits.add(V); if (V.inv > 0) { M.landed = 9; A.open = .9; if (!A.me && A.o.fi) A.o.fi.L = null; this.play('swing.light', V, .4); return; } M.landed++;
    // the same push seen by the one who gets it: x to the left, z to the front
    const y = low ? 0 : v.yaw, c = Math.cos(y), s = Math.sin(y), lx = dx*c-dz*s, lz = dx*s+dz*c, side = Math.abs(lx) > Math.abs(lz)*(z === 'head' ? .62 : 1.2) ? (lx < 0 ? 'l' : 'r') : lz < 0 ? 'f' : 'b', X = (H[0]+H[3])/2, Y = (H[1]+H[4])/2, Z = (H[2]+H[5])/2; A.tense = 4; if (A.me) A.foe = V;
    if (V.guarding && Math.abs(wrap(Math.atan2(-dx, -dz)-v.yaw)) < 1.35) { // caught with the forearms
      V.stam -= .15+.17*(m.heavy || 0)+.05*M.k; const broke = m.heavy >= 2 || V.stam <= 0; A.slow = V.slow = .035; this.play('hit.block', V, .5+.25*(m.heavy || 0)); if (V.me || A.me) g.rig.hit(dx, dz, .25); if (!broke) { V.an.parry(); V.px = dx*1.1; V.pz = dz*1.1; V.blocked = g.time; if (m.d > 2) this.hurt(V, M.d*.12, A, z, 'fist'); return; } V.stam = .4; V.guard = false; V.react('chest', 'f', 2, dx*m.push*.7, dz*m.push*.7, lx, lz, 0); this.hurt(V, M.d*.3, A, z, 'fist'); if (!V.me) provoke(this, o, A, 'fist'); return; }
    const w = side === 'b' && z !== 'leg' && z !== 'head' ? ZONE.back : ZONE[z], dmg = M.d*w*(.92+Math.random()*.16)*(V.open > 0 ? 1.25 : 1), hp = V.me ? o.health : o.hp, left = hp-dmg*(V.me ? PLAYER.armour : 1);
    const seat = !V.me && o.state === 'sit', fall = !low && (M.k >= 3 || (V.me ? M.k === 2 && V.stam < .12 : left <= KO.hp && (M.k > 0 || left < 14) || seat && Math.random() < .5)), hard = fall ? 3 : M.k; A.slow = HOLD[hard]; V.slow = HOLD[hard]; V.stam = Math.max(0, V.stam-.12*(1+hard));
    this.play(m.soft ? 'grab' : /^(foot|knee)/.test(M.c.part) ? 'hit.kick.body' : hard > 1 ? 'hit.heavy.body' : 'hit.fist.body', { x:X, y:Y, z:Z }, .55+.15*hard); if (hard > 0 && Math.random() < .35+.2*hard) this.voice('pain', V, .4+.2*hard); if (V.me || A.me) g.rig.hit(dx, dz, V.me ? .5+hard*.25 : .28+hard*.2);
    if (z === 'head' && hard > 1 && !m.soft) g.particles.emit('blood', X, Y, Z, 3+hard, [dx*1.6, .5, dz*1.6], .9, { size:.55, w:.04 }); else if (hard > 0) g.particles.emit('dust', X, Y, Z, 1, [dx*.3, .1, dz*.3], .2, { size:.35, life:.4, o:.4 });
    if (low) { const r = V.me ? o.hero.rag : o.rag; r?.push(dx*14, 6, dz*14, PIECE[k]); this.hurt(V, dmg, A, z, 'fist'); if (!V.me) provoke(this, o, A, 'fist'); return; }
    if (fall) this.fell(V, dx, dz, m, k); else { const u = m.push*(1+.1*M.k), tw = z === 'head' || z === 'chest' ? lx*(side === 'l' || side === 'r' ? 1.1 : .4) : 0; if (seat) this.unseat(o); if (V.me && !M.k && V.mv && !V.mv.dodge) V.an.jolt(z, lx, lz, 3, tw); else V.react(z, side, M.k, dx*u, dz*u, lx, lz, tw); }
    this.hurt(V, dmg, A, z, 'fist', fall && left > 0); if (!V.me) provoke(this, o, A, 'fist');
  }
  /** off the feet: the body becomes a ragdoll that carries the push of the blow, most of it where it was hit */
  fell(V, dx, dz, m, k) { const o = V.o, p = .55+m.push*.30, up = m.up || 8; V.end(); if (V.me) o.fall([dx*p, .5+up*.02, dz*p], 0, [dz*1.2, 0, -dx*1.2]); else this.g.people.down(o, [dx*p, .5+up*.02, dz*p], [dz*1.2, 0, -dx*1.2]); const r = V.me ? o.hero.rag : o.rag; if (r) { const h = k === 0, J = h ? 15+m.d*.5 : 30+m.d*2; r.push(dx*J, h ? up*.35 : up*.6, dz*J, PIECE[k]); if (h) r.push(dx*24, up*.5, dz*24, 'chest'); } this.g.after(.42, () => this.play('hit.slam', V, .6)); this.yield(o); }
  /** gets up from a chair without a word */
  unseat(p) { if (p.spot) { p.spot.occ--; p.spot = null; } p.group = null; p.hold(null); p.arms = null; p.pose = null; p.state = 'walk'; p.edge = null; }
  /** the damage itself */
  hurt(V, d, A, z, how, ko) { if (V.me) V.o.hurt(d*PLAYER.armour, { by:A.o, how, fight:true }); else this.g.people.harm(V.o, d, A.me ? 'player' : A.o, how, { ko, zone:z }); }
  // ------------------------------------------------------------------ a mark under the one the player has in view
  marker(dt) {
    const g = this.g, f = this.me, F = f.foe, on = !!F && F.up && (f.guard || f.tense > 0) && !g.player.car; this.mv = damp(this.mv || 0, on ? 1 : 0, on ? 14 : 8, dt); if (this.mv < .02) { if (this.mk) this.mk.visible = false; return; }
    if (!this.mk) { const m = new THREE.MeshBasicMaterial({ color:0xffffff, transparent:true, opacity:.5, depthWrite:false, fog:false, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-4 }); this.mk = new THREE.Mesh(new THREE.RingGeometry(.40, .455, 40).rotateX(-Math.PI/2), m); this.mk.renderOrder = 4; g.R.scene.add(this.mk); }
    const M = this.mk; M.visible = true; if (F) { M.position.set(F.at.x, (F.at.y ?? 0)+.03, F.at.z); const w = F.mv && F.mv.foe === f && F.due < .5; this.red = damp(this.red || 0, w ? 1 : 0, 22, dt); } M.material.color.setRGB(1, 1-.86*(this.red || 0), 1-.9*(this.red || 0)); M.material.opacity = this.mv*(.32+.5*(this.red || 0)); M.scale.setScalar(1+.12*(this.red || 0));
  }
  /** once per frame with the other systems */
  update(dt) { if (dt <= 0) return; const f = this.me; this.pads = f.tense > 0 || f.guard || this.threat(5) ? ' fight' : ''; this.rescue.update(dt); this.status.update(dt); }
}
