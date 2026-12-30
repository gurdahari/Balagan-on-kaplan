// Pieces that several missions use: driving softly, goods that fall off a car, two loudspeakers with a point in the middle, a power cut at the rally, small groups of people.
import { THREE } from '../render/shared.js';
import { clamp, damp } from '../core/util.js';
import { make } from './props.js';
/** a bar that falls when the player brakes hard, takes bends too fast or drives over kerbs; o: label, low, k = how sensitive, lim = m/s2 that nobody minds, back = recovery per second. The lower the bar, the slower it falls: the last third forgives most */
export const soft = o => ({ v:1, rate:o.back ?? .012, ...o, tick(m, q, dt) {
  const v = m.g.player.car?.v; if (!v || dt <= 0) { q.lx = undefined; return; } const S = q.S ||= { a:0, x:v.vx, y:v.vy || 0, z:v.vz }; if (Math.hypot(v.vx-S.x, v.vz-S.z) > 14) { S.x = v.vx; S.z = v.vz; return; } const a = Math.hypot((v.vx-S.x)/dt, (v.vz-S.z)/dt, ((v.vy || 0)-S.y)/dt*.4); S.x = v.vx; S.y = v.vy || 0; S.z = v.vz; S.a = damp(S.a, Math.min(a, 40), 7, dt); const over = S.a-(o.lim || 4.6); if (over > 0) { q.v = clamp(q.v-over*(o.k || .05)*dt*m.ease*(.4+.6*q.v)); q.shock = Math.max(q.shock || 0, over); if (over > 5 && m.g.time > (q.cry || 0)) { q.cry = m.g.time+4; o.cry?.(m, q); } } } });
/** goods in the air and on the road: they bounce, roll and slow down the player's car a little when it hits them */
export class Goods {
  constructor(m) { this.m = m; this.g = m.g; this.L = []; this.hits = 0; }
  /** throws one from a vehicle: back = metres per second against the direction of travel */
  throw(kind, r, o = {}) { const g = this.g, y = r.yaw, s = Math.sin(y), c = Math.cos(y), v = r.c.v, e = o.side ?? (Math.random()-.5)*2.6, b = o.back ?? 2.5, k = make(g, kind); g.R.scene.add(k); const q = { o:k, kind, x:r.x-s*(o.from ?? 2.6), y:r.y+(o.h ?? 1.5), z:r.z-c*(o.from ?? 2.6), vx:(v?.vx || 0)*.55-s*b+c*e, vy:o.up ?? 3.2, vz:(v?.vz || 0)*.55-c*b-s*e, a:Math.random()*6, w:(Math.random()-.5)*7, tilt:0, t:0, R:{ melon:.2, mattress:.22, chair:.3, cone:.2, tyre:.25, boxes:.3, box:.25 }[kind] || .25, M:{ melon:9, mattress:26, chair:5, cone:3, tyre:14, box:12 }[kind] || 8, hit:0 }; this.L.push(q); return q; }
  update(dt) {
    const g = this.g, c = g.player.car, v = c?.v, W = v?.model; for (let i = this.L.length-1; i >= 0; i--) { const q = this.L[i]; q.t += dt; q.vy -= 9.81*dt; q.x += q.vx*dt; q.y += q.vy*dt; q.z += q.vz*dt; const f = g.city.T(q.x, q.z); if (q.y < f) { q.y = f; const hard = -q.vy; q.vy = hard > 1.2 ? hard*(q.kind === 'mattress' ? .12 : .34) : 0; const d = q.kind === 'melon' || q.kind === 'tyre' ? .92 : .68; if (hard > .6) { q.vx *= d; q.vz *= d; q.w *= .7; if (hard > 2) g.sound.play(q.kind === 'melon' ? 'body_fall' : q.kind === 'cone' ? 'bin_hit' : 'crash_light', { x:q.x, y:q.y, z:q.z, vol:.35, ref:6 }); if (hard > 3.4 && q.kind === 'melon' && !q.burst) this.burst(q, i); } else { const s = Math.exp(-(q.kind === 'melon' || q.kind === 'tyre' ? .5 : 3.2)*dt); q.vx *= s; q.vz *= s; q.w *= Math.exp(-3*dt); } }
      if (q.gone) { this.L.splice(i, 1); continue; } q.a += q.w*dt; q.tilt = q.y > f+.05 ? q.tilt+dt*(q.kind === 'mattress' ? 1.2 : 4) : q.kind === 'chair' ? 1.5 : 0; q.o.position.set(q.x, q.y, q.z); q.o.rotation.set(q.kind === 'melon' || q.kind === 'tyre' ? q.tilt : Math.sin(q.tilt)*.9, q.a, 0); if (q.t > 26) { q.o.removeFromParent(); this.L.splice(i, 1); continue; }
      if (v && q.t-q.hit > 1.2 && q.t > .25) { const dx = q.x-v.x, dz = q.z-v.z, a = dx*v.fx+dz*v.fz, b = dx*v.rx+dz*v.rz; if (Math.abs(a) < W.len/2+q.R && Math.abs(b) < W.wid/2+q.R && q.y < v.y+1.4 && v.speed > 2.5) { q.hit = q.t; const s = v.speed, M = v.mass, k = q.M/(q.M+M*.06), e = v.body.linvel(); v.body.setLinvel({ x:e.x*(1-k*.42), y:e.y, z:e.z*(1-k*.42) }, true); q.vx = v.vx*1.05+v.rx*b*1.6; q.vz = v.vz*1.05+v.rz*b*1.6; q.vy = 2.6+s*.10; q.w = (Math.random()-.5)*12; g.rig.kick(clamp(k*s*.05, .1, .6)); g.sound.play('crash_light', { vol:.6, x:q.x, y:q.y+.4, z:q.z }); this.hits++; this.on?.(q, this.hits); if (q.kind === 'melon' && !q.burst) this.burst(q, i); } } }
  }
  burst(q) { q.burst = true; q.gone = true; q.o.removeFromParent(); const P = this.g.particles; P.emit('water', q.x, q.y+.15, q.z, 34, [q.vx*.3, 2.4, q.vz*.3], 2.2, { w:.4, size:.6, c:[.85,.10,.10], o:2 }); P.emit('leaf', q.x, q.y+.2, q.z, 8, [q.vx*.3, 2, q.vz*.3], 2, { w:.3, c:[.2,.5,.15] }); this.g.sound.play('body_fall', { x:q.x, y:q.y, z:q.z, vol:.7, rate:1.3 }); }
  gone() { for (const q of this.L) q.o.removeFromParent(); this.L.length = 0; }
}
/** one song played by two loudspeakers that stand apart: each has only half of it. a, b: { at:[x,z], play }, knobs: how loud each is */
export class Duo {
  constructor(m, a, b, o = {}) { this.m = m; const g = m.g; this.S = [a, b].map(q => ({ x:q.at[0], z:q.at[1], y:g.city.T(q.at[0], q.at[1])+1.2, k:1, v:1, h:g.sound.loop(q.play, { x:q.at[0], y:g.city.T(q.at[0], q.at[1])+1.2, z:q.at[1], vol:o.vol || .9, ref:q.ref || 9, bus:'music' }) })); this.vol = o.vol || .9; }
  /** the man at the desk turns the knobs */
  knobs(a, b) { this.S[0].k = a; this.S[1].k = b; }
  /** -1 only the first is heard, 0 both alike, 1 only the second */
  get lean() { const p = this.m.g.player.pos, L = this.S.map(q => q.v/(1+((p.x-q.x)**2+(p.z-q.z)**2)/400)); return (L[1]-L[0])/(L[0]+L[1]); }
  update(dt) { for (const q of this.S) { q.v = damp(q.v, q.k, 2.2, dt); q.h?.vol?.(this.vol*q.v); } }
  gone() { for (const q of this.S) q.h?.stop?.(.8); }
}
/** power cut at the rally: stage, screens, loudspeakers and lamps go dark; only the telephones of the people are left */
export function power(g, on) { const R = g.rally; if (!R?.on) return; const N = g.nights, S = R.stage; if (!on && !R.dead) { R.dead = { led:R.led.m.color.clone(), beam:S.power?.value ?? 1, pa:g.event?.pa }; R.led.m.color.setScalar(.004); if (S.power) S.power.value = 0; N.event([]); if (g.event) { g.event.speech = null; g.event.pa = []; } g.sound.play('metal_clang', { vol:.6, rate:.5 }); g.sound.play('crowd_boo', { vol:.5, delay:.5 }); } else if (on && R.dead) { R.led.m.color.copy(R.dead.led); if (S.power) S.power.value = R.dead.beam; R.light(R.mastL || R.masts()); if (g.event) g.event.pa = R.dead.pa; R.dead = null; } }
/** the evening waits at the stage as long as the mission lasts; afterwards light and programme go on by themselves */
export function stay(m) { const R = m.g.rally; if (!R?.on || m.get('stay')) return; m.with('stay', { update() { if (R.on && R.phase === 'stage' && R.act === 'gap' && R.seg >= R.R.program.length-1) R.wait = Math.max(R.wait, 2); }, gone() { if (!R.on) return; power(m.g, true); if (R.act === 'mine' && R.wait > 30) R.wait = 1; } }); }
/** the programme of the rally jumps to a part: kind = 'light' | 'sing' | 'chant' | number of the speaker */
export function jump(g, to) { const R = g.rally; if (!R?.on) return; const P = R.R.program; if (to === 'light') { R.seg = P.length-2; R.act = 'gap'; R.wait = .2; } else if (typeof to === 'number') { R.seg = to-1; R.act = 'gap'; R.wait = .2; } }
/** n extras in a loose crescent around a point, looking at it: { name0:{...}, ... } for spawn */
export function group(name, n, at, o = {}) { const S = {}, AV = o.av || ['male_adult_11','female_adult_04','male_adult_20','female_adult_17','sports_male_04','female_adult_05','male_adult_09','female_adult_13'], PO = o.pose || ['clap_1','cheer_1','idle_neutral_1','clap_2','chant_fist','idle_look_around','cheer_3','wave_1']; for (let i = 0; i < n; i++) { const r = (o.r || 3)+(i%2)*(o.gap || 1.15)+(i*7%5)*.12, a = (o.a || 0)+((i+.5)/n-.5)*(o.arc || 2.6)+(i*5%3-1)*.05, x = at[0]+Math.sin(a)*r, z = at[1]+Math.cos(a)*r, col = o.tint && o.tint[i%o.tint.length]; S[name+i] = { who:'extra', at:[x, z, o.yaw ?? Math.atan2(at[0]-x, at[1]-z)], av:AV[(i+(o.k || 0))%AV.length], pose:PO[(i*3+(o.k || 0))%PO.length], tint:col, fixed:1, wear:o.wear?.[i%o.wear.length], hold:o.hold?.[i%o.hold.length] }; } return S; }
export const BLUE = [[.10,.26,.62,1],[.16,.36,.72,1],[.06,.18,.44,1],[.85,.88,.92,1]], CREAM = [[.92,.90,.84,1],[.86,.80,.62,1],[.94,.94,.92,1],[.60,.46,.22,1]];
/** a short line of text that anybody can say */
export const say = (m, ...L) => { if (!m.ms.talk.busy) m.ms.talk.say(L); };
export { THREE };
/** a guard walks from point to point and looks around at each; o: { v, wait } */
/** somebody walks to a vehicle, round it if need be, and gets in; if the vehicle leaves or he takes too long he is inside at once. o as for Actor.board (at = a place outside the seats: the back of a pickup), o.v = pace */
export function getin(m, k, car, seat = 1, o = {}) {
  const a = m.A[k], r = m.A[car]; if (!a || !r || a.car) return; const M = m.g.look.model(r.c.type), y = r.yaw, c = Math.cos(y), s = Math.sin(y), W = M.wid/2+.6, B = -(M.len/2+.55), dx = a.x-r.x, dz = a.z-r.z, sd = dx*c-dz*s < 0 ? -1 : 1, q = M.seats?.[seat], to = o.at ? [o.at.x, B] : [q?.x < 0 ? -W : W, q?.z ?? .2], at = (u, w) => [r.x+c*u+s*w, 0, r.z-s*u+c*w];
  a.go(...at(...to).filter((v, i) => i !== 1), { direct:true, v:o.v || 2, then:() => { if (m.A[k] === a && !a.car) a.board(r, seat, o); } }); if (o.at || Math.sign(to[0]) !== sd) a.path.unshift(at(sd*W, B), ...(o.at ? [] : [at(Math.sign(to[0])*W, B)]));
  let t = 0; m.with('in:'+k, { update:dt => { t += dt; if (a.car || m.A[k] !== a) return m.without('in:'+k); if (r.speed > 1.6 || t > (o.max || 12)) { a.board(r, seat, o); m.without('in:'+k); } } });
}
/** a guard is sure that somebody was there: he walks up to the place, looks round and goes back to where he belongs. Time to hide */
export function search(m, k, p, line) {
  const a = m.A[k]; if (!a || a.hunts) return; const home = [a.x, a.z, a.p.yaw], go = (x, z, o) => a.go(x, z, { direct:true, v:1.7, ...o }), d = Math.hypot(p.x-a.x, p.z-a.z) || 1, r = Math.max(0, d-1.8)/d; a.hunts = true; if (line) say(m, line);
  go(a.x+(p.x-a.x)*r, a.z+(p.z-a.z)*r, { then:() => { a.act('idle_look_around'); m.g.after(2.6, () => { if (m.A[k] !== a || m.over) return; go(home[0], home[1], { v:1.35, yaw:home[2], then:() => { a.hunts = false; a.resume?.(); } }); }); } });
}
export function patrol(m, k, P, o = {}) { const a = m.A[k]; let i = 0, tk = 0; const step = n => { if (m.A[k] !== a || m.over || n !== tk || a.hunts) return; const p = P[i = (i+1)%P.length]; a.go(p[0], p[1], { direct:true, v:o.v || 1.35, yaw:p[2], then:() => m.g.after((o.wait ?? 1.8)+(i%2)*.7, () => step(n)) }); }; a.resume = () => step(++tk); m.g.after(o.first ?? .5, () => step(0)); }
/** a guard who stands still and looks from side to side: yaws, seconds each */
export function sweep(m, k, Y, s = 3.2) { const a = m.A[k]; let i = 0, tk = 0; const turn = n => { if (m.A[k] !== a || m.over || n !== tk || a.hunts || a.mode !== 'stand') return; a.turn = Y[i++%Y.length]; m.g.after(s, () => turn(n)); }; a.resume = () => turn(++tk); turn(0); }
/** ushers of the rally */
export const USHER = [.93, .82, .10, 1];
