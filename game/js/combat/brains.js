// What the people of the street do in a fight: come closer, wait for their turn, strike, cover themselves, have enough.
import { damp, dampAngle } from '../core/util.js';
import { GR } from '../phys/world.js';
import { STREET, KO } from '../../data/weapons.js';
const W = [0,0], pick = (p, near) => { let s = 0; for (const q of STREET) if ((q.brave || 0) <= p.courage && (!q.near || near)) s += q.w; let t = Math.random()*s; for (const q of STREET) if ((q.brave || 0) <= p.courage && (!q.near || near) && (t -= q.w) <= 0) return q.L; return STREET[0].L; };
/** what somebody needs to know about the own fight */
export const start = (p, T) => ({ t0:T, until:T+22, next:T+.7+Math.random()*.8, side:Math.random() < .5 ? -1 : 1, turn:T+2+Math.random()*2, block:0, seen:null, L:null, i:0, skill:.2+p.courage*.35+p.r*.25, ring:1.9+Math.random()*.7 });
/** one step of somebody who fights; returns the speed he wants to move with, or null */
export function think(C, p, f, dt, own) {
  const S = p.P, T = S.time, F = p.foe, q = p.fi, A = F.at, o = F.o, dx = A.x-p.x, dz = A.z-p.z, d = Math.hypot(dx, dz) || 1, ux = dx/d, uz = dz/d;
  if (T > q.until || p.hp <= KO.hp+2 || !F.alive || F.me && o.car || d > 16 || Math.abs((A.y ?? p.y)-p.y) > 2.2) { const tired = p.hp < 50 || p.courage < .45; S.calm(p); if (tired) { if (d < 2.6 && F.alive && !F.lying && Math.random() < .5) { C.sides.give(p, F); return null; } S.flee(p, A, 9); if (d < 6) p.bark('beg', .8); } else if (d < 7) C.cooled(p, F); return null; }
  if (f.stun > 0 || q.by) return null; const M = F.mv; if (!F.me && T > q.t0+13+p.r*15 && d > .9 && !M && !F.lying) { S.calm(p); C.cooled(p, F); if (o.foe === f) { S.calm(o); C.cooled(o, f); } return null; } // two of the street have had enough some time
  // a blow is coming: cover, step back or not see it
  if (M?.m && M.foe === f && q.seen !== F.no && F.t < M.h0) { q.seen = F.no; const r = Math.random()/(F.me ? C.lv.skill : .7); if (r < q.skill*.6) q.block = T+.5+Math.random()*.3; else if (r < q.skill*.6+.09 && f.free(true)) { f.dodge(-ux+uz*q.side*.8, -uz-ux*q.side*.8); C.yield(p); return null; } }
  // one attack goes on
  if (f.mv) { if (q.L && q.i < q.L.length-1 && !f.mv.dodge && f.free() && d < 1.75 && !F.lying) { q.i++; f.go(q.L[q.i], F, { wind:F.me ? .45+C.lv.slow*.6 : .8, power:F.me ? .85 : 1.15 }); } else if (q.L && q.i >= q.L.length-1 && f.t > f.mv.cancel) { q.L = null; C.yield(p); q.next = T+(.8+Math.random()*1.5-p.courage*.4)*(F.me ? C.lv.pause : .6); } return null; } if (own) return null;
  q.L = null; f.guard = T < q.block && d < 2.4; p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 9, dt); if (T > q.turn) { q.turn = T+1.6+Math.random()*2.4; if (Math.random() < .6) q.side = -q.side; }
  const down = F.lying || !F.up; if (down && !q.won && F.alive && d < 4) { q.won = 1; p.bark('won', .7); } const mine = !down && T > q.next-.6 && C.turn(p, T), want = down ? 1.9 : mine ? 1.12 : q.ring; let v = d > want+.2 ? (d > 4.5 ? 4.2 : d > 2.9 ? 2.7 : 1.7) : d < want-.35 ? -1.3 : 0, s = !mine && d < 3.4 ? q.side*.75 : 0; if (v > 0 && d-want < .5) v *= .75; p.running = v > 2;
  // not all in one place: away from others who fight the same one
  for (const n of S.near) if (n !== p && n.foe === F && !n.rag) { const nx = n.x-p.x, nz = n.z-p.z, e = Math.hypot(nx, nz); if (e < 1.3 && e > .01) { const k = (nx*uz-nz*ux > 0 ? -1 : 1)*(1.3-e)*1.6; s += k; } }
  if (mine && T > q.next && d < 1.95 && !f.guard) { q.L = pick(p, d < .85); q.i = 0; const n = q.L[0]; if (n === 'grab' || n === 'tackle') { q.L = null; q.next = T+2+Math.random()*2; if (F.grip) return null; f.rush = { foe:F, n, t:.8, u:.2 }; p.bark('swing', .3); return null; } f.go(n, F, { wind:F.me ? C.lv.slow : .42, power:(F.me ? .8 : 1.1)+p.temper*.3 }); q.until = Math.max(q.until, T+10); p.bark('swing', .16); return null; }
  W[0] = ux*v+uz*s; W[1] = uz*v-ux*s; return W;
}
/** somebody has been attacked: strikes back or runs away */
export function provoke(C, p, A, how) {
  const S = p.P, T = S.time; p.mood = 1; if (p.gives) C.sides.up(p); if (!p.alive) return; if (p.rag) { p.grudge = A; return; } if (p.foe) { if (p.foe !== A && Math.random() < .5) p.foe = A; p.fi.until = T+18; p.fi.row = T-(p.fi.hitT || 0) < 1.1 ? (p.fi.row || 0)+1 : 0; p.fi.hitT = T; if (Math.random() < p.fi.skill*.5+p.fi.row*.16) p.fi.block = T+p.f.stun+.55; return; } const f = C.of(p); if (f.then) return; const x = A.at.x, z = A.at.z;
  f.then = () => { if (p.gone || !p.alive || p.rag || p.foe) return; if (p.courage > .5 && p.hp > KO.hp+8) S.fight(p, A.o); else { S.flee(p, { x, z }, 12); if (Math.random() < .8) p.bark(p.hp < 55 ? 'beg' : 'hitme', 1); } };
}
/** straight to a point, round walls and cars; true = arrived */
/** a car would hit him if he stepped off the kerb now */
const traffic = (C, p, a) => { const g = C.g, S = g.ground, s = Math.sin(a), c = Math.cos(a); if (S.surface(p.x, p.z) < 2 || S.surface(p.x+s*1.3, p.z+c*1.3) > 1) return false; for (const o of g.cars.active) { const w = o.v; if (!w || w.speed < 2.2) continue; const dx = p.x+s*2-w.x, dz = p.z+c*2-w.z, f = dx*w.fx+dz*w.fz, q = Math.abs(dx*w.fz-dz*w.fx); if (f > -1 && f < w.speed*2+5 && q < 3) return true; } return false; };
export function goTo(C, p, x, z, v, dt, near = .4) {
  const dx = x-p.x, dz = z-p.z, d = Math.hypot(dx, dz); p.running = v > 2.3; if (d < near) { p.v = damp(p.v, 0, 14, dt); return true; } let a = Math.atan2(dx, dz); if ((p.fe = (p.fe || 0)-dt) <= 0) {
    p.fe = .15+Math.random()*.05; const P = C.g.phys, y = (p.y ?? 0)+.65, R = Math.min(2.6, d), test = q => P.cast(p.x, y, p.z, Math.sin(q), 0, Math.cos(q), R, GR.rag); if (test(a) >= R) p.bend = 0; else { p.bs ||= Math.random() < .5 ? -1 : 1; let b = 2.6*p.bs, m = 0; for (const k of [.5, 1, 1.5, 2.1]) { let e = test(a+k*p.bs); if (e > 1.5) { b = k*p.bs; break; } if (e > m) { m = e; b = k*p.bs; } e = test(a-k*p.bs); if (e > 2) { b = -k*p.bs; p.bs = -p.bs; break; } } p.bend = b; p.fe = .45; } if (!p.foe && traffic(C, p, a+(p.bend || 0)) && (p.kerbs = (p.kerbs || 0)+1) < 26) p.kerb = C.g.time+.25; else if (p.kerbs) p.kerbs--; }
  if (p.kerb > C.g.time) { p.v = damp(p.v, 0, 12, dt); p.yaw = dampAngle(p.yaw, a, 10, dt); if (p.do?.t) p.do.t -= dt; return false; }
  a += p.bend || 0; p.yaw = dampAngle(p.yaw, a, 10, dt); p.v = damp(p.v, Math.min(v, .7+d*2), 7, dt); C.slide(p, Math.sin(a)*p.v, Math.cos(a)*p.v, dt); return false;
}
