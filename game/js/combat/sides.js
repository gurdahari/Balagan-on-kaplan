// Who takes sides when two fight: a friend holds his own one back, steps between them or joins in; after a while a stranger comes between. Whoever strikes on although somebody stands there loses the good will; when nobody strikes any more, it is over.
import { goTo } from './brains.js';
import { BONE, reach } from './body.js';
import { clamp, dampAngle } from '../core/util.js';
const R = Math.random, far = (a, b) => Math.hypot(a.x-b.x, a.z-b.z);
export class Sides {
  constructor(C) { this.C = C; this.g = C.g; this.F = []; this.t = 0; this.stats = { hold:0, between:0, join:0, shout:0, calm:0, loose:0 }; }
  /** a blow of fighter A has reached fighter V */
  blow(A, V) {
    const T = this.g.time; let f = this.F.find(q => q.a === A && q.v === V || q.a === V && q.v === A); if (!f) { f = { a:A, v:V, n:0, who:[], next:T+.6+R()*.9, all:T+2.4+R()*3 }; this.F.push(f); } f.last = T; f.hit = A; f.n++; for (const w of f.who) if (w.on) w.ignored = (w.ignored || 0)+1;
  }
  free(q) { return q && !q.gone && q.alive && !q.rag && !q.foe && !q.brain && !q.own && !q.inCar && !(q.busy > this.g.people.time) && /^(walk|watch|chat|sit)$/.test(q.state) && !(q.ail?.lie || q.ail?.out) && !(q.d2 > 2500); }
  /** does somebody stand between these two? then nobody of them strikes past him */
  parted(p) { for (const f of this.F) if (f.a.o === p || f.v.o === p) for (const w of f.who) if (w.k === 'between' && w.on) return true; return false; }
  /** what somebody does who belongs to X (null = a stranger) in the fight f */
  choose(f, q, X) {
    const armed = f.a.item || f.v.item, c = q.courage ?? .5, h = q.temper ?? .5; if (!X) return armed && c < .85 ? 'shout' : 'between'; const his = X.foe && !X.rag && !f.who.some(w => w.k === 'hold' && w.X === X), at = far(X, X === f.v.o ? f.a.at : f.v.at);
    if (his && (X.temper ?? .5) > .35 && c < .75 && (h < .6 || R() < .4) && !(q.old > 1)) return 'hold'; if (c > .6 && h > .5 && !(q.old > 1) && R() < .75) return 'join'; return c > .3 && !(armed && c < .8) && at < 8 ? 'between' : 'shout';
  }
  send(f, q, k, X) {
    const S = this.g.people; this.stats[k]++; if (k === 'join') { q.bark('hitme', .6); S.fight(q, X === f.v.o ? f.a.o : f.v.o); return; } const w = { q, k, X, f, on:false, t:0, say:0 }; f.who.push(w); if (q.spot) { if (q.spot.tb) q.spot.tb.shut = this.g.time+120; q.spot.occ--; q.spot = null; } if (q.pose) q.act(null); q.hold(null); q.own = 'scene'; q.state = 'watch'; q.until = 1e9; q.mood = .8; q.brain = (p, dt) => this.act(w, dt); return w;
  }
  /** one of them goes back to what he did before */
  release(w, why) {
    const q = w.q, X = w.X; if (w.over) return; w.over = true; if (w.k === 'hold' && w.on && X) { if (X.fi) X.fi.by = null; if (!X.gone && X.alive && !X.rag && X.an?.clip?.name === 'held_back') X.act(null); } if (q.gone) return; if (q.an) q.an.fix = null; q.brain = null; if (q.own === 'scene') q.own = null; if (!q.alive || q.rag || q.foe) return; q.act(null); if (q.state === 'watch') { q.until = this.g.people.time+(why === 'over' ? 2+R()*3 : .3); q.face = X ? [X.x, X.z] : null; if (!(why === 'over')) { q.state = 'walk'; q.edge = null; q.co?.again(q); } }
  }
  act(w, dt) {
    const q = w.q, f = w.f, T = this.g.time, A = f.a.at, V = f.v.at; w.t += dt; q.running = false; if (w.t > 26 || q.rag || q.foe || !q.alive) { this.release(w); return; } const say = (k, to, a, b) => { if (T > w.say) { w.say = T+a+R()*b; this.C.line(q, k, to?.me ? 'player' : to?.o || to || 'player'); } };
    if (w.k === 'hold') {
      const X = w.X, s = Math.sin(X.yaw), c = Math.cos(X.yaw), hx = X.x-s*.31, hz = X.z-c*.31; if (X.gone || !X.alive || X.rag || !X.foe) { this.release(w); return; }
      if (!w.on) { if (X.f.mv || X.f.stun > 0 || X.f.grip || X.f.bal.on) { goTo(this.C, q, X.x-s*1.1, X.z-c*1.1, 3.6, dt, .3); return; } if (goTo(this.C, q, hx, hz, 3.8, dt, .42)) { w.on = true; w.t0 = T; w.dur = 2.4+R()*2.2; X.fi.by = w; X.f.guard = false; q.v = 0; q.act('hold_back', { fade:.22 }); X.act('held_back', { fade:.22 }); say('fight_calm', X, 9, 9); if (R() < .5) this.g.after(.9, () => { if (X.fi?.by === w) this.C.line(X, 'fight_before', X.foe?.me ? 'player' : X.foe?.o); }); } return; }
      const F = X.foe.at, u = T-w.t0, k = .16*Math.sin(u*2.1)*Math.min(1, u), a = Math.atan2(F.x-X.x, F.z-X.z); X.yaw = dampAngle(X.yaw, a, 5, dt); this.C.slide(X, Math.sin(X.yaw)*k, Math.cos(X.yaw)*k, dt); q.x += (X.x-Math.sin(X.yaw)*.31-q.x)*Math.min(1, dt*14); q.z += (X.z-Math.cos(X.yaw)*.31-q.z)*Math.min(1, dt*14); q.y = X.y; q.yaw = X.yaw; q.v = X.v = 0;
      if (X.f.stun > 0 || X.f.mv || u > w.dur) { const hurt = X.f.stun > 0 || f.last > w.t0+.3 && f.hit !== X.f, tear = hurt || R() < (X.temper-.45)*.7; if (tear) { this.stats.loose++; X.fi.by = null; X.fi.until = Math.max(X.fi.until, this.g.people.time+12); X.fi.next = this.g.people.time+.4; X.temper = Math.min(1, X.temper+.15); X.bark('hitme', .8); this.release(w); f.next = T+2+R()*2; } else { this.stats.calm++; const O = X.foe; this.g.people.calm(X); this.release(w, 'over'); this.C.cooled(X, O); } } return;
    }
    if (w.k === 'shout') { const X = f.hit === f.a ? V : A, d = far(q, X), a = Math.atan2(X.x-q.x, X.z-q.z); if (d > 5.5) goTo(this.C, q, X.x-Math.sin(a)*4.4, X.z-Math.cos(a)*4.4, 2.6, dt); else { q.v = 0; q.yaw = dampAngle(q.yaw, a, 6, dt); } if (d < 8) { if (T > w.say) q.gesture(R() < .5 ? 'talk_angry' : 'point'); say('fight_calm', f.hit, 3.2, 3); } return; }
    // between the two, one hand towards each of them
    const dx = V.x-A.x, dz = V.z-A.z, d = Math.hypot(dx, dz) || 1, mx = (A.x+V.x)/2, mz = (A.z+V.z)/2, e = Math.hypot(mx-q.x, mz-q.z); if (d > 9 || f.v.lying && !w.on) { if (w.t > 3 || d > 9) this.release(w); else goTo(this.C, q, V.x, V.z, 3, dt, 1.1); return; }
    if (!w.on) { if (d < .62) { goTo(this.C, q, mx-dz/d*.7*(w.s ||= R() < .5 ? -1 : 1), mz+dx/d*.7*w.s, 3.4, dt, .3); if (w.t > 1.6 && e < 1) { for (const [o, k] of [[f.a, -1], [f.v, 1]]) if (!o.me && !o.mv && !o.rag) o.bal.push(dx/d*k*.9, dz/d*k*.9, {}); } return; } if (goTo(this.C, q, mx, mz, 3.6, dt, .4)) { w.on = true; w.t0 = T; w.ignored = 0; q.anim().fix = G => this.part(G, w); } return; }
    q.v = 0; const l = Math.min(1, e*3)*Math.min(3, e*5); if (e > .03) this.C.slide(q, (mx-q.x)/e*l, (mz-q.z)/e*l, dt); q.v = l; const n = Math.atan2(dz, -dx), n2 = n+Math.PI, da = x => Math.abs(Math.atan2(Math.sin(x-q.yaw), Math.cos(x-q.yaw))); q.yaw = dampAngle(q.yaw, da(n) < da(n2) ? n : n2, 7, dt); w.k0 = Math.min(1, (w.k0 || 0)+dt*4);
    say('fight_calm', f.hit, 2.4, 2.2); for (const o of [f.a, f.v]) if (!o.me && !o.mv && !o.o.rag && far(o.at, q) < .62 && !o.bal.on) { const a = far(o.at, q) || 1; o.bal.push((o.at.x-q.x)/a*.55, (o.at.z-q.z)/a*.55, {}); }
    if (w.ignored > 1) { this.release(w); f.next = T+3; if ((q.courage ?? .5) > .68 && (q.temper ?? .5) > .4) { this.stats.join++; this.g.people.fight(q, f.hit.o); } else q.bark('beg', .5); return; }
    if (T-Math.max(f.last, w.t0) > 2.3) { this.stats.calm++; for (const o of [f.a, f.v]) if (!o.me && o.o.foe) { const O = o.o.foe; this.g.people.calm(o.o); this.C.cooled(o.o, O); } f.over = true; }
  }
  /** the flat hands of the one who stands between: towards whoever is on that side */
  part(G, w) {
    const q = w.q, c = Math.cos(q.yaw), s = Math.sin(q.yaw), k = w.k0 || 0; for (const F of [w.f.a, w.f.v]) { const X = F.at.x-q.x, Z = F.at.z-q.z, x = X*c-Z*s, z = X*s+Z*c, d = Math.hypot(x, z) || 1, i = x > 0 ? 0 : 1, Q = i ? BONE.R : BONE.L, r = clamp(d-.30, .34, .66)/q.s; reach(G, Q.arm, Q.fore, Q.hand, x/d*r, G[Q.arm*7+5]-.06, z/d*r+.10, (i ? -1 : 1)*.1, -.8, -.2, k); }
  }
  /** enough: he makes himself small or goes on his knees and asks for an end; he leaves when the other one has gone some steps or has had enough of it */
  give(p, F) {
    const S = this.g.people, T0 = this.g.time, knee = !(p.old > 0) && R() < .35, end = T0+3.5+R()*4; let said = T0+.3; S.calm(p); p.f.tense = 0; p.f.guard = false; p.gives = true; p.own = 'scene'; p.state = 'watch'; p.until = 1e9; p.mood = 1; p.act(knee ? 'kneel_down' : 'cower', knee ? { fade:.25, next:'kneel_surrender' } : { fade:.25 });
    p.brain = (q, dt) => { const T = this.g.time, A = F.at, d = far(q, A); q.v = 0; q.yaw = dampAngle(q.yaw, Math.atan2(A.x-q.x, A.z-q.z), 4, dt); if (T > said) { said = T+2.4+R()*2.4; this.C.line(q, 'fight_beg', F.me ? 'player' : F.o); } if (d > 5.5 || T > end || !F.alive) { this.up(q); S.flee(q, A, 8); } };
  }
  up(p) { if (!p.gives) return; p.gives = false; p.brain = null; if (p.own === 'scene') p.own = null; p.act(null); }
  step(dt) {
    const T = this.g.time, S = this.g.people; for (let i = this.F.length-1; i >= 0; i--) {
      const f = this.F[i], a = f.a, v = f.v, gone = o => !o.me && o.o.gone, quiet = T-f.last > 9 || !(a.alive && v.alive) && T-f.last > 1.5; if (f.over || quiet || gone(a) || gone(v)) { for (const w of f.who) this.release(w, 'over'); this.F.splice(i, 1); continue; } for (let k = f.who.length-1; k >= 0; k--) if (f.who[k].over) f.who.splice(k, 1); if (T < f.next) continue; f.next = T+1+R()*1.4;
      if (f.who.length < 3 && T-f.last < 5) { let best = null, X = null; for (const o of [v, a]) if (!o.me && o.o.co) for (const q of o.o.co.m) if (q !== o.o && this.free(q) && far(q, o.at) < 14 && !f.who.some(w => w.q === q)) { best = q; X = o.o; } if (best) { const k = this.choose(f, best, X); this.send(f, best, k, X); continue; } }
      if (T > f.all && !f.who.some(w => w.k === 'between') && T-f.last < 4 && !f.v.lying) { f.all = T+5+R()*4; const L = S.near.filter(q => this.free(q) && !q.co && (q.courage ?? 0) > .5 && (q.temper ?? 1) < .62 && !(q.old > 1) && far(q, v.at) < 13); if (L.length) this.send(f, L[R()*L.length|0], this.choose(f, L[0], null), null); }
    }
  }
}
