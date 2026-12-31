// What the law knows: deeds, witnesses who call, five levels, the search and how it ends. Who comes is decided in police.js, the numbers are in data/law.js.
import { clamp, dist2 } from '../core/util.js';
import { lang } from '../core/i18n.js';
import { GR } from '../phys/world.js';
import { tr } from './status.js';
import { LEVELS, DEED, COOL, AREA, CALLS, NOTE } from '../../data/law.js';
import { LOOK } from '../../data/alarm.js';
const any = L => L[Math.random()*L.length|0], KIND = { fist:'fight', throw:'fight', bat:'fight', cophit:'fight', blade:'weapon', gun:'weapon', shot:'weapon', gunout:'weapon', weapon:'weapon', blast:'weapon', car:'car', carjack:'theft', theft:'theft' };
export class Heat {
  constructor(C) {
    this.C = C; const g = this.g = C.g; g.heat = this; this.calls = []; this.due = new Map(); this.last = { x:0, z:0 }; this.t = 0; this.zero(); this.drawn = -99;
    g.on('harm', e => this.harm(e)); g.on('weapon', e => { if (e.p === null && e.kind) this.arm(e); if (e.kind === 'melee' && !/bottle|can|cup|mug/.test(e.item || '')) g.after(.7, () => this.C.remark('fight_weapon', e.x, e.z, 9, e.p || 'player', 30)); }); g.on('shot', e => { if (!e.p) this.deed('shot', DEED.shot, e.x, e.z); });
    g.on('crime', e => { if (e.by && e.by !== 'player' || e.p === g.player) return; const k = e.kind; this.deed(k, k === 'vandal' ? clamp((e.value || 100)/160, 1, 8) : DEED[k] ?? 5, e.x, e.z, e.p); });
  }
  zero() { this.wanted = 0; this.level = 0; this.seen = false; this.unseen = 0; this.search = null; this.cool = 0; this.why = ''; this.gunT = -99; }
  // ------------------------------------------------------------------ deeds
  /** somebody was hurt; by = 'player' or a person */
  harm(e) {
    const g = this.g, p = e.p, by = e.by; if (by === 'player') { const P = g.player; let n = DEED[e.how] ?? DEED.fist; if (e.how === 'car') n = 4+Math.min(14, e.d*.25); if (e.dead) n += DEED.dead; else { const was = this.due.get(p) || 0; n = Math.min(n, Math.max(1, DEED.max-was)); this.due.set(p, was+n); } if (p.began && !e.dead) n *= DEED.head; if (p.squad) { n += e.dead ? 20 : DEED.cophit; this.gunT = e.how === 'gun' ? g.time : this.gunT; g.police.angry(p); this.add(n, 'cophit', P.x, P.z); return; } this.deed(e.dead ? 'dead' : e.how, n, p.x, p.z, p); }
    else if (by && typeof by === 'object' && !by.v && !by.squad && !p.squad) this.other(by, p, e);
  }
  /** two others: whoever saw it may call, and a patrol car comes for the one who hit */
  other(by, p, e) { if (this.g.crowd?.near2?.(p.x, p.z, 12) || this.level) return; if (e.dead || (by.deeds = (by.deeds || 0)+1) > 2) this.deed(e.dead ? 'dead' : 'fight', 1, p.x, p.z, p, by); }
  /** a weapon in the hand is a deed only where somebody sees it */
  arm(e) { const T = this.g.time; if (e.kind === 'gun') { this.gunT = T; if (this.g.police.watch(e.x, e.z)) this.glimpse(); return; } if (T < this.drawn+25) return; if (/knife|broken/.test(e.item || '')) { this.drawn = T; this.deed('weapon', DEED.weapon, e.x, e.z); } }
  /** somebody has noticed the gun in the player's hand (alarm.js) */
  glimpse() { const T = this.g.time, P = this.g.player; this.gunT = T; if (T < this.drawn+25) return; this.drawn = T; this.deed('gunout', DEED.gunout, P.x, P.z); }
  /** something happened: police who see it know at once, others have to be called. who = a person instead of the player */
  deed(kind, n, x, z, victim, who) {
    const g = this.g, T = g.time; if (g.missions?.quiet) return; if (!who && g.police.watch(x, z)) { this.add(n, kind, x, z); return; }
    const gun = !who && /^(shot|gunout)$/.test(kind); let m = 0; for (const c of this.calls) if (c.who === who && dist2(c.x, c.z, x, z) < 45*45 && T-c.t0 < 40) { m++; if (gun && m < 3 && T-c.t0 > .6) continue; c.n = Math.min(c.n+n*(m > 1 ? .2 : 1), 80); if (n > 14) c.kind = kind; return; } if (m) n = 4; // with a gun up to three of them call at the same time
    const w = this.witness(x, z, victim, who); if (!w) { if (this.level && !who) this.add(n*.5, kind, x, z); return; } this.calls.push({ p:w, who, kind, n, x, z, t:0, t0:T, k:0, wait:1.2+Math.random()*2.6 });
  }
  /** somebody who saw it and is the type to call */
  witness(x, z, victim, who) {
    const g = this.g; let b = null, bs = 1e9; for (const p of g.people.near) { if (!p.alive || p.rag || p.frozen || p.foe || p.duty || p.inCar || p === who || p === victim && Math.random() < .5 || p.mission || p.own === 'mission' || p.armsEnd > g.people.time || this.calls.some(c => c.p === p)) continue; const d = Math.hypot(p.x-x, p.z-z); if (d > 38 || d < 2.2 && p !== victim) continue; const s = d*(.6+Math.random()*.8)-p.curious*14-p.courage*8; if (s >= bs) continue; const y = (p.y ?? 0)+1.5, dy = g.city.T(x, z)+1-y, l = Math.hypot(d, dy) || 1; if (g.phys.cast(p.x, y, p.z, (x-p.x)/l, dy/l, (z-p.z)/l, l-.4, GR.ray) < l-.4) continue; bs = s; b = p; } return b;
  }
  /** the calls go on: dialling, talking, and then the control room knows */
  phone(c, dt) {
    const g = this.g, p = c.p, T = g.people.time; c.t += dt; if (p.gone || !p.alive || p.rag || p.frozen || p.foe) { if (c.k && p.by === 'player') { g.hud.toast(tr(NOTE.cut), 3500); g.emit('event', { kind:'call_cut', x:p.x, z:p.z, who:'player', to:p, tags:['police'] }); } return true; }
    if (c.k === 0) { if (c.t < c.wait) return false; if (p.own === 'scene') { c.k = 1; c.t = 0; return false; }   /* a shopkeeper before his broken window phones by himself, fx/aftermath.js */ const d = c.who ? 9 : Math.hypot(p.x-g.player.x, p.z-g.player.z); if (d < 7 && p.courage < .8 && c.t < 7) { if (p.state !== 'flee') g.people.flee(p, { x:c.x, z:c.z }, 4); return false; } c.k = 1; c.t = 0; g.people.stop(p, 9, c.x, c.z); p.state = 'watch'; p.until = T+9; p.hold('phone_talk', 'upper'); p.armsEnd = T+8; const L = CALLS[c.kind === 'dead' ? 'dead' : c.who ? KIND[c.kind] || 'fight' : c.kind === 'shot' || c.kind === 'gun' ? 'shot' : c.kind === 'gunout' ? 'gun' : KIND[c.kind] || 'fight']; this.C.tell(p, tr(any(L), this.where(c)), true); g.emit('event', { kind:'call', x:p.x, z:p.z, who:p, to:c.who || 'player', tags:['police'] }); return false; }
    if (c.t < 5.2) return false; if (c.who) g.police.fetch(c.who, c.x, c.z); else { this.add(c.n, c.kind, c.x, c.z); if (this.level) g.hud.toast(tr(NOTE.called), 3500); } return true;
  }
  /** the place and the clothes, for the control room */
  where(c) { const g = this.g, en = lang() === 'en' ? 1 : 0, n = g.graph.streetAt(c.x, c.z), W = LOOK[g.home?.at?.d?.fit || 0] || LOOK[0]; return { st:n ? n[en] : en ? 'here' : 'פה', look:en ? W.en : W.he }; }
  // ------------------------------------------------------------------ the five lights
  /** n points; the place is where they look first */
  add(n, why = '', x = this.g.player.x, z = this.g.player.z) { this.wanted = clamp(this.wanted+n, 0, 100); this.why = why; if (!this.seen) { this.last.x = x; this.last.z = z; if (this.search) { this.search.x = x; this.search.z = z; } this.unseen = Math.min(this.unseen, 3); } this.cool = 0; this.set(); }
  set() { let l = 0; while (l < 5 && this.wanted >= LEVELS[l+1]) l++; if (l === this.level) return; const up = l > this.level; this.level = l; if (up) this.C.play('ui.heat', null, .6); this.g.emit('heat', l); }
  clear(why) { const was = this.level; this.calls.length = 0; this.due.clear(); this.zero(); if (was) this.g.emit('heat', 0, why); }
  /** the player shoots or has just shot */
  get armed() { const g = this.g; return !!g.combat.arms.cur?.D.gun || g.time-this.gunT < 14; }
  update(dt) {
    const g = this.g, P = g.player; for (let i = this.calls.length-1; i >= 0; i--) if (this.phone(this.calls[i], dt)) this.calls.splice(i, 1); if (!this.level) return; if ((this.t -= dt) <= 0) { this.t = .2; this.seen = g.police.sees(P); if (this.seen) { this.unseen = 0; this.cool = 0; this.search = null; this.last.x = P.car ? P.car.x : P.x; this.last.z = P.car ? P.car.z : P.z; } }
    if (this.seen || g.police.scene) return; this.unseen += dt; if (this.unseen < 3.5) return; const L = this.level, S = this.search ||= { x:this.last.x, z:this.last.z, r:AREA[L] }; S.r = AREA[L]; const x = P.car ? P.car.x : P.x, z = P.car ? P.car.z : P.z; this.cool += dt*(dist2(x, z, S.x, S.z) > S.r*S.r ? 1.7 : .8); if (this.cool > COOL[L]) { this.clear('cool'); g.hud.toast(tr(NOTE.cool), 3500); }
  }
}
