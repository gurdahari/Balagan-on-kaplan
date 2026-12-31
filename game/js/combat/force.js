// The police against somebody with a gun, as in Israel: they stop at a distance and call out, then one shot into the air, then at the legs, and only when he has shot at people at the body. Whoever drops the gun and lifts the hands (key G) is arrested instead. Numbers and words are in data/law.js (FORCE, SHOUT); police.js asks here first what an officer does.
import { clamp, damp, dampAngle } from '../core/util.js';
import { goTo } from './brains.js';
import { tr } from './status.js';
import { FORCE, SHOUT, NOTE } from '../../data/law.js';
import { KEYS } from '../../data/weapons.js';
const R = Math.random, any = L => L[R()*L.length|0];
export class Force {
  constructor(L) { this.L = L; this.C = L.C; const g = this.g = L.g; this.k = 0; this.t = 0; this.idle = 0; this.n = 0; this.ct = 0; this.lead = null; this.warn = null; this.aired = 0; this.nl = 0; this.gap = 0; this.shout = 0; this.hot = this.fired = -99; this.up = null; this.told = false; this.said = 0; this.stats = { call:0, air:0, legs:0, body:0 }; g.on('shot', e => { if (!e.p) this.fired = g.time; }); g.on('harm', e => { if (e.by === 'player' && e.how === 'gun') this.hot = g.time; }); g.on('respawn', () => { this.over(); this.lay(); this.hot = this.fired = -99; }); }
  /** the player holds a real gun in the open */
  get out() { const w = this.C.arms.cur, P = this.g.player; return !!w?.D.gun && !w.D.look && P.alive && !P.car; }
  /** officers so close that giving up makes sense (help line, button on the glass); only when there is a gun in the story, without one nothing changes */
  get near() { const g = this.g, P = g.player, L = this.L; if (!g.heat.level || L.scene || P.car || !P.alive || !(this.k || this.up || this.out || g.heat.armed)) return false; for (const p of L.men) if (L.fit(p) && Math.hypot(p.x-P.x, p.z-P.z) < 55) return true; for (const S of L.sq) if (S.who === 'player' && S.k === 'drive' && Math.hypot(S.D.x-P.x, S.D.z-P.z) < 55) return true; return false; }
  /** nothing of it goes on: guns away */
  over() { this.k = 0; this.t = 0; this.idle = 0; this.aired = 0; this.said = 0; this.nl = 0; this.n = 0; this.ct = 0; this.warn = this.lead = null; for (const p of this.L.men) this.lower(p, true); }
  lower(p, away) { const f = p.f; if (!f) return; if (f.gs?.clip) this.C.guns.lower(f); if (away && f.item?.n === 'pistol') this.C.arms.hold(p, null); if (/^crouch_idle/.test(p.pose || '')) p.act(null, { fade:.2 }); }
  // ------------------------------------------------------------------ giving up
  /** key G with the police near: the gun falls, the hands go up. Running takes them down again */
  surrender() { const g = this.g, P = g.player, C = this.C, f = P.f; if (this.up || P.hero.rag || P.car || f.lying) return false; const w = C.arms.cur; if (w) { if (w.D.gun && this.k > 0 && this.lead) C.tell(this.lead, tr(any(SHOUT.good)), true); C.arms.drop(); } f.end(); C.guns.off(f); P.crouch = false; P.hero.an.layer('arms', 'hands_up', { mask:'arms', once:false, fade:.18 }); this.up = { t:0 }; g.emit('event', { kind:'giveup', x:P.x, z:P.z, k:.3, r:14, who:'player', tags:['police'] }); return true; }
  /** a bullet of the police in the leg: he goes down, the gun slides away, the officers run to him */
  down() { const P = this.g.player; if (!P.alive || P.car || P.hero.rag) return; if (this.out) this.C.arms.drop(); this.nl = 0; P.fall([P.vx*.6, .2, P.vz*.6]); }
  lay() { if (!this.up) return; this.up = null; this.g.player.hero.an.layer('arms', null, { fade:.2 }); }
  hands(dt) { const U = this.up, g = this.g, P = g.player; if (!U) return; U.t += dt; if (P.speed > 2.6 || P.f.mv || this.C.arms.cur || P.car || P.hero.rag || !P.alive || !g.heat.level && U.t > 1.5 || U.t > 45) this.lay(); }
  // ------------------------------------------------------------------ the steps, one clock for all of them
  step(dt) {
    const g = this.g, H = g.heat, P = g.player, T = g.time, C = this.C, L = this.L; this.hands(dt); if (!H.level || !P.alive || L.scene) { if (this.k) this.over(); return; }
    if ((this.ct -= dt) <= 0) { this.ct = .2; this.n = 0; let bd = 1e9; this.lead = null; for (const p of L.men) { if (!L.fit(p) || p.foe || p.squad?.who !== 'player') continue; const d = Math.hypot(p.x-P.x, p.z-P.z); if (d > FORCE.far || !L.free(p.x, (p.y || 0)+1.6, p.z, P.x, P.y+(P.crouch ? 1 : 1.55), P.z)) continue; this.n++; if (d < bd) { bd = d; this.lead = p; } } }
    const out = this.out && !this.up; if (!this.k) { if (!out || !this.n) return; this.k = 1; this.t = 0; this.shout = 0; this.stats.call++; if (!this.told) { this.told = true; g.hud.toast(tr(NOTE.hands, { key:KEYS[g.input.device === 'pad' ? 'pad' : 'letters'].drop }), 6000); } }
    if (!out) { if (T-this.fired > 1) { this.idle += dt; if (this.idle > .8) { this.k = Math.min(this.k, 1); this.t = Math.min(this.t, FORCE.call*.6); } if (this.idle > 14) { this.over(); return; } if (this.n && this.idle > 1.5 && T > this.shout && !this.up) { this.shout = T+4+R()*2; C.tell(this.lead, tr(any(SHOUT.hands)), true); } } return; } this.idle = 0; if (!this.n) return; // nobody sees him: the clock stands still
    const at = C.guns.on, cop = at && C.guns.T?.V?.o?.squad, hot = T-this.hot < 4; this.t += dt*(hot ? 2.4 : cop ? FORCE.hurry : at ? 1.25 : 1); const a = FORCE.call, b = a+FORCE.air, c = b+FORCE.legs;
    if (this.k === 1 && this.t > a && this.said) { this.k = 2; this.warn = this.lead; this.aired = 0; C.tell(this.warn, tr(any(SHOUT.air)), true); this.shout = T+3; } else if (this.k === 2 && this.aired && this.t > b) { this.k = 3; if (this.lead) C.tell(this.lead, tr(any(SHOUT.legs)), true); this.shout = T+4; } else if (this.k === 3 && this.t > c && (T-this.hot < 14 || T-this.fired < 5)) this.k = 4; if (this.k === 2 && !this.aired && (!this.warn || !L.fit(this.warn) || this.warn.foe || T > this.shout)) { this.warn = this.lead; this.shout = T+2.5; }
    if (this.k === 1 && T > this.shout && this.lead) { this.shout = T+2.6+R()*1.6; this.said++; C.tell(this.lead, tr(any(SHOUT.drop)), true); C.play('police.whistle', this.lead.f, .3); }
  }
  // ------------------------------------------------------------------ one officer
  /** true = he knows what to do, false = police.js goes on as with everybody without a gun */
  act(p, d, dx, dz, dt) {
    const g = this.g, C = this.C, P = g.player, L = this.L, T = g.time; if (!this.k) { if (p.f?.item?.n === 'pistol') this.lower(p, true); return false; } const f = C.of(p), ux = dx/d, uz = dz/d, low = P.hero.rag || P.f.lying || P.up > 0, gave = !!this.up || low || !this.out && this.idle > 1.2;
    // the gun is on the ground: two go to him, the others keep an eye on him from where they stand
    if (gave && (p === this.lead || p.slot%3 === 0)) { this.lower(p, true); return false; } if (f.item?.n !== 'pistol') { if (f.busy || p.zap !== undefined) return false; if (!p.gun) { p.gun = C.arms.thing('pistol'); p.gun.cord = true; } C.arms.hold(p, p.gun); p.trig = .4+R()*.8; } const w = f.item, ring = FORCE.ring+(p.slot%4)*2.1, body = this.k > 3, Y = gave ? P.y+.7 : body ? P.y+1.08 : this.k === 3 ? P.y+.5 : P.y+1.1, line = h => L.free(p.x, (p.y || 0)+h, p.z, P.x, Y, P.z); let duck = p.pose === 'crouch_idle', see = line(duck ? .98 : 1.42); if (!see && duck) { duck = false; p.tall = T+8; p.act(null, { fade:.2 }); see = line(1.42); }
    // whoever cannot get nearer (a car, a fence) does it from where he stands; so does the one who fires into the air
    const mine = this.k === 2 && p === this.warn && !this.aired; if (!see || d > 34) p.halt = 0; if (!(mine && d < FORCE.far) && (!see || d > ring+2.5 && !(p.halt > 1.2))) { if (see) p.halt = p.v < .6 ? (p.halt || 0)+dt : 0; if (f.gs?.clip) this.lower(p); if (p.pose === 'crouch_idle') p.act(null, { fade:.2 }); goTo(C, p, P.x, P.z, d > ring+11 ? 5 : 2.8, dt, see ? ring : 5); return true; }
    if (d < 6.5 && !gave) { if (p.pose === 'crouch_idle') p.act(null, { fade:.15 }); p.v = 1.6; C.slide(p, -ux*1.7, -uz*1.7, dt); } else { p.v = damp(p.v, 0, 12, dt); if (p.slot&1 && d > 8 && !duck && p.v < .3 && T > (p.tall || 0)) p.act('crouch_idle', { fade:.3 }); } p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 9, dt);
    if (mine) { const X = p.x+ux*2.4, Y = (p.y || 0)+8, Z = p.z+uz*2.4; if (C.guns.level(f, w, X, Y, Z, dt) && (p.airT = (p.airT || 0)+dt) > .45) { p.airT = 0; w.mag = Math.max(2, w.mag); C.guns.shoot(f, w, { x:X, y:Y, z:Z }); this.aired = T; this.stats.air++; } return true; }
    const leg = body || gave ? 0 : p.slot&1 ? .09 : -.09, X = P.x+Math.cos(P.yaw)*leg, Z = P.z-Math.sin(P.yaw)*leg, there = C.guns.level(f, w, X, Y, Z, dt); if (f.gs.load) C.guns.loading(f, dt); if (this.k < 3 || gave || !there || f.gs.load || (p.trig -= dt) > 0 || !body && T < this.gap) return true; if (w.mag <= 0) { C.guns.reload(f, w); return true; }
    // nobody shoots when somebody else stands in the line
    const l = Math.hypot(d, Y-(p.y || 0)-1.4), B = C.aim.body(p.x+ux*.5, (p.y || 0)+1.4, p.z+uz*.5, ux*d/l, (Y-(p.y || 0)-1.4)/l, uz*d/l, d-1, f); if (B && B.V !== P.f) { p.trig = .5; return true; } p.trig = body ? .8+R()*.8 : 1.3+R()*1.3; if (!body) this.gap = T+.9+R()*.7; const e = FORCE.miss*(1+Math.min(1.2, P.speed*.25))*(body ? 1 : Math.max(.2, 1.25-.35*this.nl++))*d*Math.sqrt(R()), q = R()*6.283; C.guns.shoot(f, w, { x:X+uz*Math.cos(q)*e, y:Math.max(P.y+.12, Y+Math.sin(q)*e*.5), z:Z-ux*Math.cos(q)*e }); this.stats[body ? 'body' : 'legs']++; return true;
  }
}
