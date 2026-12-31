// After something broke: the keeper comes out of the shop, somebody of the house comes down, people have a word about it; tape on the same day, boards or a rough patch after some days, then it is whole again.
// One short list per house (this.D, saved in the browser) says what is broken; it is put back when the house is near again. Nothing here runs while nothing is broken: `update` looks once a second.
import { store, t as tr } from '../core/i18n.js';
import { Buildings } from '../world/buildings.js';
import { clamp, dist2, hash } from '../core/util.js';
import { SAY, DAYS } from '../../data/materials.js';
import { MK } from './marks.js';
const on = Buildings.on, R = Math.random, pick = a => a[Math.floor(R()*a.length)], r2 = v => Math.round(v*100)/100, MAXH = 60, MAXR = 40;
export class Aftermath {
  constructor(d) {
    const g = this.g = d.g; this.d = d; this.busy = new Map(); this.scenes = []; this.t = 1; const s = store.get('damage', null); this.D = new Map(s?.v === 1 ? s.h : []); this.day = s?.day || 0; this.h = null; this.dirty = false; this.back = new Set(); this.boards = new Map(); g.on('damage', L => this.seen(L)); addEventListener('pagehide', () => this.save(true));
  }
  // ------------------------------------------------------------------------------------------ people
  /** what belongs to people: the coroutines of combat/crash.js lead them (walk, line, wear, free) */
  get X() { return this.g.combat?.crash; }
  seen(L) {
    const g = this.g, B = L.B, P = g.player; if (!g.started || !this.X || L.k < .2 || !P || dist2(L.x, L.z, P.x, P.z) > 70*70) return; const key = L.shop ? 's'+L.shop.u.id : B ? 'h'+B.id : 'x'+Math.round(L.x/9)+'_'+Math.round(L.z/9), T = g.time; if (this.busy.get(key) > T || this.scenes.length > 3) return; this.busy.set(key, T+75); const Q = { folk:[], units:[], L, t:0 }, it = L.shop && this.open(L.shop) ? this.keeper(Q, L) : L.shop || !B || L.k < .3 ? null : this.resident(Q, L); if (it) this.run(Q, it); if (L.k > .3) this.run({ folk:[], units:[], L, t:0 }, this.word(L));
  }
  run(Q, it) { Q.it = it; Q.w = null; this.scenes.push(Q); }
  room(u) { return this.g.rooms?.list.find(R => R.up && R.unit === u.u) || null; }
  open(u) { const R = this.room(u); return R ? R.open && !!R.keeper?.alive : false; }
  tell(p, L) { const t = tr(pick(L)); this.g.combat.tell(p, t, true); return Math.min(4.5, 1.6+t.length*.05); }
  /** the keeper of a shop with a real room: out through the door, hands on the head, a word to whoever did it, telephone, back to work */
  *keeper(Q, L) {
    const g = this.g, X = this.X, Rm = this.room(L.shop), k = Rm?.keeper, H = Rm?.home; if (!k || !H) return; yield .7+R()*.9; if (!k.alive || k.rag || k.gone || k.own || k.foe) return; const mind = k.brain, post = k.post, way = Rm.walk([k.x, k.z], 'door'); if (!way) return; H.leave(k); X.cast(Q, k, 'keeper'); for (const q of way) { yield* X.walk(k, q[0], q[1], 2.3, .35); if (!X.ok(k)) return; }
    const s = ((k.x-L.x)*L.nz-(k.z-L.z)*L.nx) > 0 ? 1 : -1, x = L.x+L.nx*1.7+L.nz*s*.8, z = L.z+L.nz*1.7-L.nx*s*.8; yield* X.walk(k, x, z, 1.8, .4); if (!X.ok(k)) return; k.do.face = { x:L.x, z:L.z }; k.act('hands_up', { fade:.25 }); const car = L.kind === 'front' && L.by; yield this.tell(k, car ? SAY.car : SAY.shop); if (!X.ok(k)) return; k.act(null, { fade:.3 });
    const P = g.player, me = L.by === 'player' && Math.hypot(P.x-k.x, P.z-k.z) < 9; if (me) { k.do.face = P; k.gesture('argue', { mask:'upper' }); yield this.tell(k, SAY.shop); if (!X.ok(k)) return; } k.do.face = { x:L.x, z:L.z }; k.hold(R() < .5 ? 'film' : 'phone_talk', 'upper'); yield 6+R()*5; if (!X.ok(k)) return; k.hold(null); k.arms = null; this.d.clean(x, z, 1.6);
    const home = Rm.up ? Rm.walk('door', post ? [Rm.at(post.x, -post.z)[0], Rm.at(post.x, -post.z)[2]] : 'till') : null; if (home) for (const q of home) { yield* X.walk(k, q[0], q[1], 1.3, .35); if (!X.ok(k)) return; } X.free(k); if (!k.gone && Rm.up) { k.brain = mind; k.own = null; k.state = 'watch'; k.until = 0; H.post?.(k); }
  }
  /** somebody who lives there comes down to look at the wall */
  *resident(Q, L) {
    const g = this.g, X = this.X, B = L.B, W = B.quarter?.built?.ways; if (!W || !B.house && !B.home && B.com) return; yield 3+R()*4; let b = null, d = 30*30; for (let i = 0; i < W.length; i += 4) { const e = dist2(W[i], W[i+1], L.x, L.z); if (e < d && g.buildings.at(W[i]-W[i+2]*.6, W[i+1]-W[i+3]*.6) === B) { d = e; b = [W[i], W[i+1], W[i+2], W[i+3]]; } } if (!b) return; const av = g.people.pick(); if (!av) return;
    const p = g.people.add(av, { state:'watch' }); p.keep = true; p.x = b[0]+b[2]*.7; p.z = b[1]+b[3]*.7; p.yaw = Math.atan2(b[2], b[3]); p.y = g.phys.floor(p.x, p.z, g.city.T(p.x, p.z)+1.4, 4) ?? g.city.T(p.x, p.z); X.cast(Q, p, 'resident'); yield .4; yield* X.walk(p, L.x+L.nx*2, L.z+L.nz*2, 1.7, .5); if (!X.ok(p)) return; p.do.face = { x:L.x, z:L.z }; yield this.tell(p, SAY.home); if (!X.ok(p)) return; p.hold('film', 'upper'); yield 5+R()*4; if (!X.ok(p)) return; p.hold(null); p.arms = null; yield* X.walk(p, b[0]+b[2]*.6, b[1]+b[3]*.6, 1.4, .5); if (X.ok(p)) { X.free(p); p.keep = false; if (p.d2 > 60) g.people.remove(p); }
  }
  /** one or two of those who stopped to look say something */
  *word(L) { yield 1.6+R()*1.2; for (let i = 0; i < 2; i++) { const c = this.g.people.near.filter(p => p.alive && !p.rag && !p.own && !p.foe && !p.inCar && (p.state === 'watch' || p.state === 'stop' || p.state === 'walk') && dist2(p.x, p.z, L.x, L.z) < 11*11 && dist2(p.x, p.z, L.x, L.z) > 2); if (!c.length) return; const p = c.find(p => p.curious > .5) || pick(c); p.lookAt?.(L.x, L.y, L.z, 3); yield this.tell(p, SAY.see)+.8+R(); if (R() < .4) return; } }
  // ------------------------------------------------------------------------------------------ every frame, every second
  update(dt) {
    for (let i = 0; i < this.scenes.length; i++) { const Q = this.scenes[i], w = Q.w; Q.t += dt; if (typeof w === 'number' ? (Q.w = w-dt) > 0 : typeof w === 'function' && !w()) continue; let q; try { q = Q.it.next(); } catch (e) { console.warn('aftermath', e); q = { done:true }; } if (q.done || Q.t > 150) { this.scenes.splice(i--, 1); for (const p of [...Q.folk]) if (this.X.ok(p)) this.X.free(p); } else Q.w = q.value; }
    if ((this.t -= dt) > 0) return; this.t = 1; for (const [k, t] of this.busy) if (t < this.g.time) this.busy.delete(k);
  }
  dress() {}
  save() {}
}
