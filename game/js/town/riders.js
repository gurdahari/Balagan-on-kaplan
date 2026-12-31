// Everybody on light wheels: couriers of Wolt and 10bis, people on hired kick scooters, sometimes two on one, people on bicycles. They ride on the cycle path where there is one and at the edge of the road elsewhere. A courier stops at a real restaurant, waits with his phone, fetches the bag, rides on, runs up to the door of a house and comes back.
// They are vehicles of actors/cars.js with ai:true and c.rider; away from the player they glide along their line without a body (move), close to him they are bodies like all others, so one can run into them. Numbers and colours: data/riders.js, how many now: data/rhythm.js.
import { THREE } from '../render/shared.js';
import { RIDERS, MOTOR, PAINT, HIRE, STOP } from '../../data/riders.js';
import { Car } from '../actors/cars.js';
import { twoWheels } from '../vehicles/bikes.js';
import { goTo } from '../combat/brains.js';
import { clamp, wrap, damp, dampAngle, dist2, lerp } from '../core/util.js';
const R = Math.random, STEP = 4, any = L => L[Math.floor(R()*L.length)], of = ([a, b]) => a+R()*(b-a), A = {}, B = {}, P = {}, Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), FW = new THREE.Vector3(0, 0, 1), { sin, cos, hypot, abs, min, max, atan2 } = Math;
const BAN = /motorway|trunk/, BODY = 13, FAR = 210, ATM = 5, pickW = L => { let s = 0; for (const q of L) s += q[1]; s *= R(); for (const q of L) if ((s -= q[1]) <= 0) return q[0]; return L[0][0]; }, KINDS = Object.keys(RIDERS);
export class Riders {
  constructor(g) { this.g = g; this.L = []; this.C = new Map(); this.st = this.nt = 0; this.want = 0; this.foot = []; this.first = true; this.S = Object.fromEntries(KINDS.map(k => [k, { n:0, w:0, L:[] }])); this.sum = 0; }
  // ------------------------------------------------------------------ the line they ride on
  /** metres to the right of the middle of the street l at s */
  side(l, s) { const E = l.ride || this.edge(l), u = clamp(s/STEP, 0, E.length-1.001), i = u|0; return E[i]+(E[i+1]-E[i])*(u-i); }
  /** worked out once per street from the ground itself: the cycle path beside it or in the middle of the boulevard, else the edge of the road clear of parked cars and posts */
  edge(l) {
    const g = this.g, G = g.graph, S = g.ground, eyes = g.cars.eyes, n = max(2, Math.ceil(l.len/STEP)+1), E = new Float32Array(n), road = l.mid+l.w/2-.6, m = { ...G.at(l, l.len/2, 0, A) }, e = l.P[0], f = l.P[l.P.length-1]; E.fill(road); if (!eyes.there(m.x, m.z) || !eyes.there(e[0], e[2]) || !eyes.there(f[0], f[2])) return E;
    for (const [d, from, to] of l.two ? [[1, l.mid+l.w/2-2.4, l.mid+l.w/2+9]] : [[1, l.mid+l.w/2-2.4, l.mid+l.w/2+9], [-1, l.mid-l.w/2+1, l.mid-l.w/2-13]]) {
      const H = new Float32Array(n).fill(NaN); let k = 0, W = 0; for (let i = 0; i < n; i++) { const a = G.at(l, min(l.len, i*STEP), 0, A); let w = 0, o0 = 0; for (let o = from; (to-o)*d >= 0; o += .4*d) if (S.surface(a.x-a.dz*o, a.z+a.dx*o) === 32) { if (!w) o0 = o; w += .4; } else if (w > .9) break; else w = 0; if (w > .9 && w < 5) { H[i] = o0+d*(w-.4)/2+(w > 2.1 ? .5 : 0); k++; W += w; } }
      if (k < n*.55 || k*STEP < 18) continue; let q = -1; for (let i = 0; i < n; i++) if (H[i] === H[i]) { for (let j = q+1; j < i; j++) H[j] = q < 0 ? H[i] : lerp(H[q], H[i], (j-q)/(i-q)); q = i; } for (let j = q+1; j < n; j++) H[j] = H[q]; E.set(H); l.cyc = d; break;
    }
    if (!l.cyc) { const Z = eyes.posts(m.x, m.z, l.len/2+4, m.y); for (let j = 0; j < Z.length; j += 3) { const q = G.project(l, Z[j], Z[j+1]), r = Z[j+2], o = q.o-r-.45; if (q.d > 14 || o >= road || q.o < road-2.4) continue; for (let i = max(0, Math.floor((q.s-r-3)/STEP)), b = min(n-1, Math.ceil((q.s+r+3)/STEP)); i <= b; i++) E[i] = min(E[i], o); } }
    if (l.cyc) { const Z = eyes.posts(m.x, m.z, l.len/2+4); for (let j = 0; j < Z.length; j += 3) { const q = G.project(l, Z[j], Z[j+1]), w = Z[j+2]+.75; if (q.d > 14) continue; for (let i = max(0, Math.floor((q.s-w-1.5)/STEP)), b = min(n-1, Math.ceil((q.s+w+1.5)/STEP)); i <= b; i++) { const e = E[i]-q.o; if (abs(e) < w) E[i] = q.o+(e < 0 ? -w : w); } } }
    for (let k = 0; k < 2; k++) for (let i = 1; i < n-1; i++) E[i] = l.cyc ? (E[i-1]+E[i]*2+E[i+1])/4 : min(E[i], (E[i-1]+E[i]*2+E[i+1])/4); return l.ride = E;
  }
  /** the way over a crossing from street l into n, as a curve like those of actors/drivers.js */
  curve(l, n) {
    const k = l.id*8192+n.id; let T = this.C.get(k); if (T) return T; const G = this.g.graph, e = { ...G.at(l, l.len, 0, A) }, f = { ...G.at(n, 0, 0, A) }, t = wrap(f.yaw-e.yaw), oA = this.side(l, l.len-5), oB = this.side(n, 5), S = sin(t), K = cos(t); let a = 4, b = 4; if (abs(S) > .25) { a = max(3, 3.5-(oB-oA*K)/S); b = max(3, 3.5+(oB*K-oA)/S); } a = min(a, l.len*.48); b = min(b, n.len*.48);
    const p = { ...G.at(l, l.len-a, this.side(l, l.len-a), A) }, q = { ...G.at(n, b, this.side(n, b), A) }, ch = hypot(q.x-p.x, q.z-p.z) || 1, D = p.dx*q.dz-p.dz*q.dx; let u = abs(D) > .2 ? ((q.x-p.x)*q.dz-(q.z-p.z)*q.dx)/D : -1, w = abs(D) > .2 ? ((q.x-p.x)*p.dz-(q.z-p.z)*p.dx)/D : 1; if (u < .5 || w > -.5 || u > ch*1.6 || -w > ch*1.6) { u = ch*.5; w = -u; }
    const O = []; let px = p.x, pz = p.z, over = 0; O.push(px, pz); for (let j = 1; j <= 60; j++) { const v = j/60, c = 1-v, c0 = c*c*c, c1 = 3*c*c*v, c2 = 3*c*v*v, c3 = v*v*v, x = c0*p.x+c1*(p.x+p.dx*u*.6)+c2*(q.x+q.dx*w*.6)+c3*q.x, z = c0*p.z+c1*(p.z+p.dz*u*.6)+c2*(q.z+q.dz*w*.6)+c3*q.z, d = hypot(x-px, z-pz); let s = .5-over; while (s <= d) { O.push(px+(x-px)*s/d, pz+(z-pz)*s/d); s += .5; } over = (over+d)%.5; px = x; pz = z; }
    if (O.length < 6) O.push(q.x, q.z, q.x+q.dx*.5, q.z+q.dz*.5); const r = abs(t), eyes = this.g.cars.eyes, cx = (p.x+q.x)/2, cz = (p.z+q.z)/2;
    if (eyes.there(cx, cz)) { const Z = eyes.posts(cx, cz, ch/2+9); if (Z.length) for (let i = 0; i < 9; i++) for (let j = 2; j < O.length-2; j += 2) { let x = O[j], z = O[j+1]; for (let e = 0; e < Z.length; e += 3) { const dx = x-Z[e], dz = z-Z[e+1], w = Z[e+2]+.95, d = hypot(dx, dz) || .01; if (d < w) { x = Z[e]+dx/d*w; z = Z[e+1]+dz/d*w; } } O[j] = (O[j-2]+x*4+O[j+2])/6; O[j+1] = (O[j-1]+z*4+O[j+3])/6; } } /* round the posts */ T = { l, n, i:l.off.length-1, m:n.off.length-1, a, b, P:new Float32Array(O), len:O.length/4-.5, big:false, c:0, v:r > 1.1 ? 3.4 : r > .6 ? 4.4 : r > .3 ? 6 : 12, y0:p.y, y1:q.y }; T.len = O.length/2*.5-.5; if (l.ride && n.ride) this.C.set(k, T); return T;
  }
  /** next street: straight on more often than not, never up to a motorway; a courier with an empty bag goes where the restaurants are */
  plan(c) { const l = c.link, G = this.g.graph, y = G.at(l, l.len, 0, A).yaw, job = c.rider.k === 'courier' && !c.rider.has; let b = null, bw = -1; for (const n of l.next) { if (BAN.test(n.cls)) continue; const t = wrap(G.at(n, 0, 0, B).yaw-y), w = (R()+.2)*(abs(t) < .5 ? 2 : 1)*(abs(t) > 2.7 ? .02 : 1)*(n.cls === 'service' ? .05 : 1)*(this.g.cars.eyes.dead(n) ? .03 : 1)*(job ? 1+.5*min(5, this.doors(n)?.food.length || 0) : 1); if (w > bw) { bw = w; b = n; c.turn = t; } } c.nextLink = b; c.nextLane = b ? b.off.length-1 : 0; this.look(c); }
  put(c, l) { const O = c.on2; if (O) { const i = O.indexOf(c); if (i >= 0) O.splice(i, 1); } c.on2 = l ? l.riders ||= [] : null; if (l) l.riders.push(c); }
  hop(c) { const n = c.nextLink; if (!n) return false; const l = c.link; c.s = max(0, c.s-l.len); c.link = n; c.lane = n.off.length-1; this.put(c, n); this.plan(c); c.blink = 0; return true; }
  // ------------------------------------------------------------------ how he rides
  wish(c, dt) {
    const l = c.link, G = this.g.graph, r = c.rider, left = l.len-c.s, lt = G.light(l); let v = r.v, gap = 1e9, ov = 0, why = '', by = null; const near = (d, w = 0, k = '', o = null) => { if (d < gap) { gap = max(.05, d); ov = w; why = k; by = o; } };
    for (const o of l.riders || []) if (o !== c && (o.s > c.s || o.s === c.s && o.id > c.id)) near(o.s-c.s-2.1, o.speed, 'row', o); if (left < 14 && c.nextLink) for (const o of c.nextLink.riders || []) if (o !== c) near(o.s+left-2.1, o.speed, 'row', o);
    if (lt > 0 && c.tu < 0) { const d = (l.stop || l.len-3)-c.s-1.1; if (d > -1 && (lt === 2 || d > c.speed*c.speed/6)) { if (r.red === undefined && d < 9) r.red = lt === 2 && R() < RIDERS[r.k].red && !this.busy(l); if (!r.red) near(d, 0, 'light'); else v = min(v, 3.6); } } else r.red = undefined;
    for (const cw of l.cw || []) { const d = cw-c.s-2.4; if (d > -.4 && d < 22 && this.g.cars.eyes.walker(c, l, cw, this.side(l, cw)+(r.out || 0))) near(d, 0, 'walk'); } if (r.at && r.at.l === l) { near(r.at.s-c.s+1, 0, 'stop'); v = min(v, 1.6+max(0, r.at.s-c.s)*.42); }
    if (c.tw && c.tu >= 0) v = min(v, c.tw.v); else if (c.nextLink && abs(c.turn) > .5 && left < 26) v = min(v, 3.4+max(0, left-7)*.3); const T = this.g.time, o = r.past > T ? 1e9 : this.front(c); if (r.past > T) v = min(v, 2.2); if (o < gap) { near(o, 0, 'front', this.by); if (o < 3 && c.speed > 1.5) this.ring(c); if (c.speed > .3) r.st = 0; else if (o < 2 && (r.st = (r.st || 0)+.05) > 2.4) { r.st = 0; r.past = T+3.2; r.rt = 0; this.ring(c); } }
    if (c.v) { const e = this.g.cars.eyes.ahead(c); if (e && e.d < gap) { gap = max(.05, e.d); ov = e.v; why = 'way'; by = e.o; } } c.why = gap < 6 ? why : ''; c.by = by; if (c.speed > 2.5) c.cwT = 0; else if (c.why === 'walk') c.cwT = (c.cwT || 0)+.05; const ss = 1+max(0, c.speed*.75+c.speed*(c.speed-ov)/(2*Math.sqrt(1.9*3))); let a = clamp(1.9*(1-(c.speed/max(.8, v))**4-(ss/gap)**2), -6.5, 1.9); if (c.v) { const d = this.g.cars.eyes.guard(c), q = c.speed*c.speed/(2*max(.25, d-.3)); if (d < 1e9 && q > 1.8) { a = max(-6.5, min(a, -q)); c.why = 'guard'; c.by = this.g.cars.eyes.hit.g; } } return a;
  }
  /** does anybody drive towards this junction, or across it? */
  busy(l) { const e = this.g.graph.at(l, l.len, 0, B); for (const o of this.g.cars.traffic) if (!o.rider && (o.x-e.x)**2+(o.z-e.z)**2 < 30*30 && o.speed > 1.2) return true; return false; }
  /** metres to whoever stands or walks on his line: the player and people near him */
  front(c) { if (c.pd > 45*45) return 1e9; let b = 1e9; const s = sin(c.yaw), k = cos(c.yaw), f = (x, z, w, q) => { const dx = x-c.x, dz = z-c.z, a = dx*s+dz*k; if (a > .3 && a < 9 && abs(dx*k-dz*s) < w && a-1.2 < b) { b = a-1.2; this.by = q; } }, p = this.g.player; if (p && !p.car) f(p.pos.x, p.pos.z, .75, p); for (const q of this.g.people?.near || []) if (q.alive && q.d2 < 45*45) f(q.x, q.z, .55, q); return b; }
  ring(c) { const T = this.g.time; if ((c.bellT || 0) > T || c.type === 'scooter') return; c.bellT = T+3+R()*4; for (let i = 0; i < 2; i++) this.g.after(i*.16, () => this.g.sound.play('wheel_tick', { x:c.x, y:c.y+1, z:c.z, vol:.5, rate:3.1+c.id%5*.16, ref:4, roll:1.3 })); }
  /** one step without a body */
  move(c, dt) {
    const g = this.g, G = g.graph, E = g.cars.eyes, a = this.wish(c, dt); c.speed = max(0, c.speed+a*dt); c.brake = a < -1 ? 1 : 0; const d = c.speed*dt; let y; if (c.tw && c.tw.l !== c.link && c.tw.n !== c.link) { c.tw = null; c.tu = -1; }
    if (c.tw && c.tu >= 0) { const T = c.tw; c.tu += d; if (c.link === T.l && c.tu > T.len*.55 && !this.hop(c)) return false; if (c.tu >= T.len) { c.s = T.b+c.tu-T.len; c.tw = null; c.tu = -1; } else c.s = c.link === T.l ? T.l.len-T.a*(1-c.tu/(T.len*.55)) : T.b*(c.tu/T.len-.55)/.45; }
    else { c.s += d; const l = c.link; if (!c.tw && c.nextLink && l.len-c.s < 26) c.tw = this.curve(l, c.nextLink); if (c.tw && c.s >= l.len-c.tw.a) c.tu = c.s-l.len+c.tw.a; else if (c.s > l.len && !this.hop(c)) return false; }
    if (c.tw && c.tu >= 0) { E.on(c.tw, c.tu, P); y = lerp(c.tw.y0, c.tw.y1, clamp(c.tu/c.tw.len)); } else { const r = c.rider; G.at(c.link, c.s, this.side(c.link, c.s)+(r.out || 0), P); y = P.y; }
    if (c.fresh) { c.ex = c.x-P.x; c.ez = c.z-P.z; if (hypot(c.ex, c.ez) > 6) c.ex = c.ez = 0; c.fresh = false; } if (c.ex || c.ez) { const k = Math.exp(-1.6*dt); c.ex *= k; c.ez *= k; P.x += c.ex; P.z += c.ez; if (abs(c.ex)+abs(c.ez) < .02) c.ex = c.ez = 0; }
    if ((c.ft = (c.ft || 0)-dt) <= 0) { c.ft = c.pd < 60*60 ? .07 : .5; c.fy = c.pd < 60*60 ? g.phys.floor(P.x, P.z, y+1.3, 2.4) ?? y : g.ground.surface(P.x, P.z) >= 2 ? y+.12 : y; } c.y = abs(c.fy-c.y) > 1.5 ? c.fy : damp(c.y, c.fy ?? y, 13, dt);
    const dx = P.x-c.x, dz = P.z-c.z, m = hypot(dx, dz); let w = 0; if (m > .004) { const y0 = c.yaw; c.yaw = dampAngle(c.yaw, atan2(dx, dz), 10, dt); w = wrap(c.yaw-y0)/dt; } c.lean = damp(c.lean || 0, clamp(w*c.speed/9.8, -.42, .42), 6, dt); c.x = P.x; c.z = P.z; c.spin = (c.spin || 0)+d/.32; this.pose(c); return true;
  }
  /** how he sits there while he has no body: upright, leaning into the bend */
  pose(c) { c.q = (c.rq ||= new THREE.Quaternion()).setFromAxisAngle(UP, c.yaw).multiply(Q.setFromAxisAngle(FW, -(c.lean || 0))); }
  /** once per frame for each of them, from Cars.update; d = square of the distance to the player */
  step(c, d, dt, night) {
    const K = this.g.cars, r = c.rider; c.pd = d; c.lights = night ? 1 : 0; if (d > FAR*FAR || c.gone2 || c.lost > 4) { K.remove(c); return; }
    if (r.at && r.at.l === c.link && c.speed < .5 && abs(r.at.s-c.s) < 2.4 && !(r.hold > 0)) { this.arrive(c, d); if (!c.ai) return; } if (r.hold > 0) { c.speed = 0; if ((r.hold -= dt) <= 0) this.done(c); else return; }
    r.out = damp(r.out || 0, c.esc?.t > this.g.time ? c.esc.lat : r.at && r.at.l === c.link && r.at.s-c.s < 9 ? c.link.cyc ? 1.25*c.link.cyc : 1.5 : this.round(c, dt), 1.6, dt);
    if (c.v) { if (d > (BODY+5)**2) { K.sleep(c); c.fresh = true; c.lean = 0; this.pose(c); } return; } if (d < BODY*BODY && K.active.length < 44 && !K.active.some(o => K.overlap(c, o, .35)) && !(this.g.player?.car && K.overlap(c, this.g.player.car, .35))) { const q = c.q; c.q = null; if (K.wake(c)) { c.v.setSpeed(c.speed); return; } if (c.gone) return; c.q = q; } if (!this.move(c, dt)) K.remove(c);
  }
  /** a machine stands on his line, or somebody who only gets going: a little to the left */
  round(c, dt) { const r = c.rider; if ((r.rt = (r.rt || 0)-dt) > 0) return r.to || 0; r.rt = .25+R()*.1; r.to = 0; if (c.pd > 60*60 || c.tu >= 0) return 0; const s = sin(c.yaw), k = cos(c.yaw), f = (x, z) => { const dx = x-c.x, dz = z-c.z, a = dx*s+dz*k; if (a > -1 && a < 11 && abs(dx*k-dz*s) < 1.05) r.to = -1.15; }; for (const p of this.foot) if (p.job) f(p.job.c.x, p.job.c.z); for (const o of this.g.cars.loose) if (!o.gone && twoWheels(o)) f(o.x, o.z); for (const o of c.link.riders || []) if (o !== c && o.s > c.s && o.rider.hold > 0) f(o.x, o.z); if (!c.link.cyc) for (const o of c.link.cars[c.link.off.length-1]) { if (o.rider || !(o.stopAt?.on || o.knot > 3 || o.piled)) continue; const dx = o.x-c.x, dz = o.z-c.z, a = dx*s+dz*k, e = dx*k-dz*s, E = this.g.cars.eyes, w = E.wide(o)+.75, h = E.half(o); if (a > -1.5-h && a < 13+h && abs(e) < w+.3) r.to = max(-3.4, min(r.to, (r.out || 0)-e-w)); } if (r.past > this.g.time) { const p = this.g.player; if (!p.car) f(p.pos.x, p.pos.z); for (const q of this.g.people?.near || []) if (q.alive && q.d2 < 45*45) f(q.x, q.z); } return r.to; }
  /** cars that come up from behind or cross see those without a body, too; called by Drivers.ahead */
  see(c, E) { for (const o of this.L) if (!o.v && o.ai && (o.x-c.x)**2+(o.z-c.z)**2 < 34*34) { E.who = o; E.see(c, o.x, o.z, sin(o.yaw)*o.speed, cos(o.yaw)*o.speed, .34); } }
  /** how far a car moves to the left to overtake somebody on light wheels in front of it */
  pass(c, l) { let m = 0; const o0 = l.off[c.lane]; for (const o of l.riders || []) { const d = o.s-c.s; if (d < -5 || d > 24) continue; m = max(m, .34+this.g.cars.eyes.wide(c)+.36-(this.side(l, o.s)+(o.rider?.out || 0)-o0)); } return min(m, c.lane || l.two ? 1 : .6); }
  // ------------------------------------------------------------------ what a courier does
  doors(l) {
    if (l.doors) return l.doors; const g = this.g, C = g.town.city; if (!C) return null; if (!this.H) { const H = this.H = new Map(), add = (x, z, k) => { const i = Math.floor(x/64)*4096+Math.floor(z/64); let L = H.get(i); if (!L) H.set(i, L = []); L.push([x, z, k]); }, F = new Set(STOP.food.split(' ')), W = new Set(STOP.house.split(' ')); for (const s of C.shops) if (F.has(s.kind)) add(s.x, s.z, 'food'); for (const h of C.houses) if (W.has(h[3])) add(h[0], h[1], 'house'); }
    const G = g.graph, m = G.at(l, l.len/2, 0, A), r = l.len/2+16, D = l.doors = { food:[], house:[] }; for (let i = Math.floor((m.x-r)/64); i <= Math.floor((m.x+r)/64); i++) for (let j = Math.floor((m.z-r)/64); j <= Math.floor((m.z+r)/64); j++) for (const [x, z, k] of this.H.get(i*4096+j) || []) { const q = G.project(l, x, z); if (q.o > l.mid+l.w/2+.6 && q.o < l.mid+l.w/2+13 && q.d < q.o+1 && q.s > 12 && q.s < (l.stop || l.len)-9) D[k].push([q.s, x, z]); } return D;
  }
  /** a door on this street behind s where he can stop: { l, s, x, z, k }, not where three are waiting already */
  door(l, s, k) { const L = (this.doors(l)?.[k] || []).filter(q => q[0] > s+14 && (k !== 'food' || this.L.filter(o => o.rider.at && dist2(o.rider.at.x, o.rider.at.z, q[1], q[2]) < 9).length < STOP.most)); if (!L.length) return null; const q = any(L), full = s => this.foot.some(p => p.job && p.job.l === l && abs(p.job.s-s) < 1.9) || this.L.some(o => o.rider.at?.l === l && abs(o.rider.at.s-s) < 1.9); let S = q[0]-1.5-R()*2.5; for (let i = 0; i < 5 && full(S) && S > s+6; i++) S -= 2; return { l, s:S, x:q[1], z:q[2], k }; }
  /** is there something for him on this street? */
  look(c) { const r = c.rider; if (r.k !== 'courier' || r.at) return; if (r.has && r.way > 0) { r.way -= c.link.len; return; } r.at = this.door(c.link, c.s, r.has ? 'house' : 'food'); }
  /** done here: with the food to a house, or back to the restaurants */
  done(c) { const r = c.rider; r.has = r.at?.k === 'food'; r.way = of(STOP.way); r.at = null; r.hold = 0; }
  arrive(c, d) { const r = c.rider; if (d > 60*60 || !this.g.combat || this.foot.length > 5) { r.hold = of(STOP.far); return; } this.off(c); }
  /** he gets off, the machine stands there like any other, and could be taken by somebody */
  off(c) {
    const g = this.g, K = g.cars, w = c.drv || g.people.newDriver(c), r = c.rider; if (!w) { r.hold = of(STOP.far); return; } const X = -cos(c.yaw), Z = sin(c.yaw), p = g.people.add(w.av, { state:'watch' }), l = c.link, s = c.s; p.k = w.k; p.wear = (w.wear || []).filter(q => q); p.x = c.x+X*.62; p.z = c.z+Z*.62; p.y = g.phys.floor(p.x, p.z, c.y+1.4, 3) ?? c.y; p.yaw = c.yaw-.6; p.keep = true; p.own = 'scene'; p.state = 'scene'; p.onRoad = true; p.brain = this.brain;
    this.put(c, null); const i = this.L.indexOf(c); if (i >= 0) this.L.splice(i, 1); c.link = null; c.speed = 0; K.release(c, true); if (c.v) { c.v.parked = true; c.v.input.hand = 1; } c.rider = r; p.job = { c, drv:w, r, l, s, st:0, t:0, x0:c.x, z0:c.z, far:hypot(r.at.x-p.x, r.at.z-p.z) }; this.foot.push(p);
  }
  /** the way to the door and back; food: waits outside with the phone, goes in, comes out with the bag. House: runs, rings, runs back */
  brain = (p, dt) => {
    const J = p.job, g = this.g, a = J.r.at, food = a.k === 'food', C = g.combat, go = (x, z, v, near) => { J.t += dt; return goTo(C, p, x, z, v, dt, near) || J.t > 7+J.far*1.6; }, next = s => { J.st = s; J.t = 0; }; if (!C) { this.on(p); return; }
    switch (J.st) {
      case 0: { const u = J.x0-a.x, w = J.z0-a.z, m = hypot(u, w) || 1, n = p.id%2 ? 1 : -1; if (J.wx === undefined) for (let i = 0; i < 6; i++) { const e = n*(i%2 ? -1 : 1)*(1.5+(i>>1)*1.1); J.wx = a.x+(food ? u/m*1.1-w/m*e : u/m*.5); J.wz = a.z+(food ? w/m*1.1+u/m*e : w/m*.5); if (!food || !this.foot.some(q => q !== p && q.job && hypot(q.job.wx-J.wx, q.job.wz-J.wz) < 1)) break; } if (go(J.wx, J.wz, food ? 1.7 : 3, .5)) { next(1); J.w = of(food ? STOP.wait : STOP.ring); if (food) p.act('phone_text'); } break; }
      case 1: p.v = damp(p.v, 0, 10, dt); p.yaw = dampAngle(p.yaw, food ? atan2(J.x0-p.x, J.z0-p.z) : atan2(a.x-p.x, a.z-p.z), 5, dt); if ((J.t += dt) > J.w) { p.act(null, { fade:.3 }); next(food ? 2 : 4); } break;
      case 2: if (go(a.x, a.z, 1.4, .45)) { next(3); p.inside = true; J.w = of(STOP.in); } break;
      case 3: p.v = 0; if ((J.t += dt) > J.w) { p.inside = false; p.wear.push(['shopping_bag','handR']); next(4); } break;
      case 4: if (J.c.gone || J.c === g.player.car || hypot(J.c.x-J.x0, J.c.z-J.z0) > 4 || J.c.fell) { this.gone(p); break; } if (go(J.x0-cos(J.c.yaw)*.62, J.z0+sin(J.c.yaw)*.62, food ? 1.8 : 2.8, .6)) this.on(p); break;
      case 5: { const P = g.player, q = P.car === J.c; p.lookAt?.(J.c.x, J.c.y+1, J.c.z, 1); if ((J.t += dt) < 7 && q && hypot(P.car.x-p.x, P.car.z-p.z) < 60) { goTo(C, p, P.car.x, P.car.z, 5.2, dt, 1.4); break; } this.free(p); break; }
    }
  };
  /** back in the saddle and into the street */
  on(p) {
    const J = p.job, c = J.c, g = this.g, K = g.cars; this.leave(p); g.people.remove(p); if (c.gone || c === g.player.car) return; const i = K.loose.indexOf(c); if (i >= 0) K.loose.splice(i, 1); if (c.v) K.sleep(c); this.pose(c); Object.assign(c, { ai:true, link:J.l, lane:J.l.off.length-1, s:J.s, speed:0, held:0, blink:0, lost:0, gone2:false, whim:null, tw:null, tu:-1, drv:J.drv, fresh:true, slot:undefined }); if (!K.traffic.includes(c)) K.traffic.push(c); this.L.push(c); this.put(c, J.l); this.done(c); this.plan(c);
  }
  leave(p) { const i = this.foot.indexOf(p); if (i >= 0) this.foot.splice(i, 1); }
  /** somebody took it. He runs after it, shouts, and then he is one of the people in the street with a bad day */
  gone(p) { const J = p.job, me = J.c === this.g.player.car; J.st = 5; J.t = 0; p.mood = 1; p.bark('ride_gone', 1); if (me) this.g.emit('crime', { kind:'theft', x:p.x, z:p.z, by:'player', p }); this.g.emit('event', { kind:'theft', x:p.x, z:p.z, who:me ? 'player' : null, to:p, k:.6, r:25, tags:['work','trouble'] }); }
  free(p) { this.leave(p); p.job = null; p.brain = null; p.own = null; p.keep = false; p.onRoad = false; p.state = 'walk'; p.edge = null; p.until = 0; }
  // ------------------------------------------------------------------ how many
  /** how many of each kind belong on the streets round the player now (n), and on which: couriers where the restaurants are, near streets first when there cannot be enough */
  shares(W, T) {
    const V = T.rhythm.v, S = this.S; let s = 0; for (const k of KINDS) { const q = S[k]; q.n = q.w = q.L.length = 0; if (W) for (const { l, a } of W.L) if (!BAN.test(l.cls)) q.n += l.len/1000*V[RIDERS[k].curve][a]*(l.two ? .5 : 1); s += q.n; }
    this.sum = s; this.want = min(T.L.wheels, Math.round(s*(this.g.sky.rain > .4 ? .7 : 1))); if (!W || !s) return; const o = clamp(this.want/s); for (const k of KINDS) { const q = S[k]; for (const { l, a, d } of W.L) { if (BAN.test(l.cls) || d > 190) continue; const w = l.len*V[RIDERS[k].curve][a]*(l.two ? .5 : 1)*(k === 'courier' ? .5+.5*min(6, this.doors(l)?.food.length || 0) : 1)*(o+(1-o)*Math.exp(-((d/110)**2))); if (w > 0) { q.L.push([l, w]); q.w += w; } } }
  }
  update(dt) {
    const g = this.g, K = g.cars, T = g.town, P = g.player?.pos || g.R.cam.position; if (!K || !T.L || !T.city || !g.graph) return; for (let i = this.L.length-1; i >= 0; i--) { const c = this.L[i]; if (c.gone || !c.ai) { this.put(c, null); this.L.splice(i, 1); if (!c.gone && !this.foot.some(p => p.job.c === c)) c.rider = null; } } K.nr = this.L.length;
    for (const p of [...this.foot]) { if (p.gone || !p.alive || p.rag || p.state !== 'scene') { this.leave(p); if (!p.gone && p.brain === this.brain) { p.brain = null; p.job = null; p.keep = false; if (p.own === 'scene') p.own = null; } continue; } if (dist2(p.x, p.z, P.x, P.z) > 85*85) this.on(p); }
    if ((this.nt -= dt) <= 0) { this.nt = 1; this.shares(T.lanes(P), T); }
    if (this.L.length > this.want+2 && (this.ot = (this.ot || 0)-dt) <= 0) { this.ot = .5; const c = this.L.find(c => !c.v && c.pd > 90*90 && !T.seen(c.x, c.y, c.z, 2, 240)); if (c) K.remove(c); } if ((this.st -= dt) > 0 || this.L.length >= this.want) return; this.st = this.first ? 0 : .3; for (let i = 0; i < (this.first ? 14 : 2) && this.L.length < this.want; i++) this.add(P); if (this.L.length >= this.want*.8) this.first = false;
  }
  add(P) {
    let t = R()*this.sum, k = null, l = null; for (const q of KINDS) if ((t -= this.S[q].n) <= 0) { k = q; break; } if (!k) return null; t = R()*this.S[k].w; for (const [q, w] of this.S[k].L) if ((t -= w) <= 0) { l = q; break; } if (!l) return null;
    const g = this.g, G = g.graph, at = this.first && k === 'courier' && R() < .5 ? this.door(l, 0, 'food') : null, s = at ? at.s : 6+R()*(l.len-12), a = { ...G.at(l, s, this.side(l, s), A) }, d = hypot(a.x-P.x, a.z-P.z); if (d > 185 || !this.first && (d < 45 || d < 170 && g.town.seen(a.x, a.y, a.z, 2, 170)) || (l.riders || []).some(o => abs(o.s-s) < 5) || !g.quarters.at(a.x, a.z)) return null;
    const D = RIDERS[k], motor = pickW(D.on) === 'scooter' && k === 'courier', type = motor ? 'scooter' : pickW(D.on.filter(q => q[0] !== 'scooter')), ten = R() < .28, firm = k === 'rent' ? pickW(HIRE[type]) : motor ? ten ? '10bis' : 'wolt' : null, p = PAINT[firm] || any(PAINT[k]); // without the pictures of the companies (js/vehicles/livery.js) at least their colours
    const c = new Car(type, { x:a.x, y:a.y, z:a.z, yaw:a.yaw, c1:p[0], c2:p[1], firm, dirt:.05+R()*.3, ai:true, link:l, lane:l.off.length-1, s, speed:at ? 0 : motor ? 6 : 4, mood:.9, blink:0 }), r = c.rider = { k, v:motor ? of(MOTOR) : of(D.v), ten, way:0, has:k === 'courier' && !at && R() < .5, at }; c.tu = -1; if (r.has) r.way = R()*200;
    const N = g.people; if (N?.ok) { const w = c.drv = N.newDriver(c); if (k === 'courier' && w && !w.wear && g.dress?.courier) { const o = g.dress.courier(w.av, ten); w.k = o.k; w.wear = o.wear; } if (R() < D.two) c.mate = N.newDriver(c); }
    g.cars.traffic.push(c); this.L.push(c); this.put(c, l); this.plan(c); this.pose(c); c.pd = d*d; return c;
  }
}
