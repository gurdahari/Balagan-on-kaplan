// Over, under and along things. The jump key does the obvious one: vault a barrier, slide over a bonnet, climb a wall up to 2.4 m, jump to an edge up to 3.1 m, hang, shuffle along it and pull up. Hold the crouch key: hands and knees, then flat on the ground; under something low it happens by itself.
// The clips are drawn on the spot and the root goes `move` evenly from start to end (obstacle: height, near and far side of the thing, seen from where one starts). The root is put at the right distance before the hands arrive; what the real thing is higher or longer than the one of the clip is added in the same time, and the legs bend so that the feet stay on the ground until he leaves it.
import { GR } from '../phys/world.js';
import { B, NQ, PN } from '../actors/anim.js';
import { bend } from '../combat/body.js';
import { clamp, damp, dampAngle, smooth, wrap } from '../core/util.js';
import { lang } from '../core/i18n.js';
export const SIZE = [[.60, .28], [.34, .28], [.07, .27], [.03, .19]];                  // capsule: standing, crouching, hands and knees, flat
const HIGH = [.3, .55, .8, 1.05, 1.35, 1.65, 1.95, 2.25], SIDE = { x:0, z:0 }, SAY = { arm:['היד לא מחזיקה', 'That arm will not hold'], leg:['עם הרגל הזאת לא מטפסים', 'No climbing with that leg'], tired:['הידיים נגמרו', 'Arms are done'], room:['אין שם מקום לעמוד', 'No room to stand up there'] };
const X0 = new Float32Array(PN);
/** when hands or hips meet the thing, when the feet leave the ground, when they are down again: measured once in the clip itself */
function facts(lib, c) {
  if (c.over) return c.over; const m = c.move, q = c.obstacle, F = c.over = { on:0, off:0, down:c.dur }, foot = (g, b) => g[b*7+5]; let up = false; const base = []; for (let i = 0; i <= 60; i++) { const t = c.dur*i/60, u = i/60; lib.sample(c, t, X0); const g = c.sk.fk(X0, [X0[NQ], X0[NQ+1], X0[NQ+2]]), l = foot(g, B.footL)+m[1]*u, r = foot(g, B.footR)+m[1]*u; if (!i) base.push(Math.min(l, r)); if (!F.on && t > .05) for (const b of [B.handL, B.handR]) if (g[b*7+6]+m[2]*u > q.near-.02 && Math.abs(g[b*7+5]+m[1]*u-q.height) < .10) F.on = t; const h = Math.min(l, r)-base[0]; if (!F.off && h > .10) { F.off = t; up = true; } if (up && m[1] < .1 && h > .10) F.down = t; }
  F.on ||= c.dur*.25; F.off ||= F.on; if (m[1] < .1) F.down = Math.min(c.dur*.96, F.down+.03); return F;
}
export class Climb {
  constructor(P) { this.P = P; this.g = P.g; this.now = null; this.hold = 0; this.did = false; this.t = 0; this.thin = 0; }
  cast(x, y, z, dx, dy, dz, max) { return this.g.phys.cast(x, y, z, dx, dy, dz, max, GR.rag, this.P.body); }
  /** height of the ground or of whatever stands there, looking down from y; -Infinity = nothing within 6 m, null = the start lies inside something */
  top(x, z, y, max = 6) { const h = this.cast(x, y, z, 0, -1, 0, max); return h < .015 ? null : h === Infinity ? -Infinity : y-h; }
  // ------------------------------------------------------------------ what is in front
  /** { d distance, h height, w depth of the thing, y1 height of the ground behind it, car, room above, under = free space below, dir = straight at its face } */
  probe(dir, reach, again) {
    const P = this.P, s = Math.sin(dir), c = Math.cos(dir), x = P.x, y = P.y, z = P.z; let d = Infinity, low = -1, hi = 0, at = 0, car = null; for (let i = 0; i < HIGH.length; i++) { const t = this.cast(x, y+HIGH[i], z, s, 0, c, reach+(low < 0 ? 0 : .5)); if (t === Infinity) { if (low >= 0) break; continue; } if (low < 0) low = i; if (t < d) { d = t; at = i; car = this.g.phys.last?.collider?.parent()?.userData?.car || null; } hi = i; } if (low < 0) return null;
    if (!again) { const n = this.g.phys.castN(x, y+HIGH[at], z, s, 0, c, reach+.5, GR.rag, P.body)?.normal, l = n ? Math.hypot(n.x, n.z) : 0; if (l > .35) { const k = n.x*s+n.z*c > 0 ? 1 : -1, F = Math.atan2(n.x*k, n.z*k), turn = Math.abs(wrap(F-dir)); if (turn > 1.05) return null; if (turn > .05) return this.probe(F, d*Math.cos(turn)+.1, true) || this.probe(dir, reach, true); } }
    let h = -9; for (const e of [.03, .10, .22, .38]) { const t = this.top(x+s*(d+e), z+c*(d+e), y+3.45); if (t === null) return null; if (t > y+.2 && t-y > h) h = t-y; } let sheet = false; if (h < 0 && hi < HIGH.length-1) { let a = HIGH[hi], b = HIGH[hi+1]; for (let i = 0; i < 5; i++) { const m = (a+b)/2; if (this.cast(x, y+m, z, s, 0, c, d+.3) < Infinity) a = m; else b = m; } h = (a+b)/2; sheet = true; } if (h < .30 || h > 3.2) return null; /* a sill, a cornice or a floor behind a front is no edge: above it the wall goes on */ for (const k of [.16, .40, .62]) if (this.cast(x, y+h+k, z, s, 0, c, d+.46) < d+.44) return null;
    const S = this.S ||= {}; S.d = d; S.h = h; S.car = car; S.dir = dir; S.w = 9; S.y1 = null; S.sheet = sheet; S.under = HIGH[low] > .7 ? HIGH[low]-.1 : 0; for (const e of [.12, .2, .3, .42, .55, .75, .95, 1.2, 1.45, 1.6, 1.75, 1.9, 2.1, 2.3]) { const t = this.top(x+s*(d+e), z+c*(d+e), y+h+.55); if (t === null) { S.w = 9; break; } if (t < y+h-.34) { S.w = e; S.y1 = this.top(x+s*(d+e+.45), z+c*(d+e+.45), y+h+.5); break; } }
    const ax = x+s*(d+.42), az = z+c*(d+.42), u = this.cast(ax, y+h+.08, az, 0, 1, 0, 2); S.room = u; S.free = S.w < 9 && this.cast(x, y+h+.42, z, s, 0, c, d+S.w+.8) === Infinity; S.head = this.cast(x, y+1, z, 0, 1, 0, h+1.2)+1; return S;
  }
  /** the jump key: true = something else than an ordinary jump */
  jump(dir, l, run) {
    const P = this.P, A = P.ail, v = P.speed; if (this.now || P.flat && !this.rise()) return true; const S = this.probe(dir, 1.25+Math.min(.75, v*.13)); if (!S || S.d > .95+Math.min(.75, v*.13)) return false; const { h, w, d } = S, arm = A ? Math.max(A.armL || 0, A.armR || 0) : 0, leg = A ? Math.abs(A.limp || 0) : 0; if (h > 1.05 && arm > .55) { this.say('arm'); return false; } if (h > 1.3 && leg > .55) { this.say('leg'); return false; }
    if (S.under && S.under > .8 && h < 1.75 && w < .7 && v < 3) return this.go('duck_under', S, { dy:0, v:v*.5 });
    if (S.free && S.y1 !== null && S.y1 > P.y-2.2 && h < 1.32) { if (h < .72 && v > 2.4) return false; if (h < .72 && w < .3) return this.go('step_over', S, { v:v > 1 ? 1 : 0, rate:1.25 }); if (S.car && w > .9 && w < 2.35 && h < 1.2 && v > 2.4) return this.go('slide_bonnet', S, { v:3 }); if (w <= 1.2) return this.go(v > 2.6 && arm < .3 ? 'vault' : 'vault_both', S, { v:v > 2.6 ? Math.min(v, 4.6) : .6, rate:v > 3.6 ? 1.14 : 1 }); }
    if (S.free && S.y1 !== null && S.y1 > P.y-3 && h > 1.32 && h < 2.32 && w < .45 && S.head > h+.8 && this.go(h <= 1.66 ? 'climb_over' : 'climb_over_2', S, { v:.4 })) return true; if (h < .72 && w > .29 && S.room > 1.72 && v < 2.4 && this.go('step_up', S, { v:v*.6, rate:1.1 })) return true;
    if (S.head < h+.9) return false; if (S.room < .72) { if (h < 1) return false; this.say('room'); return true; } const o = { low:S.room < 1.72, v:0 }; if (h <= 1.32) return this.go('climb_low', S, o); if (h <= 1.82) return this.go('climb_mid', S, o); if (h <= 2.42) return this.go('climb_up', S, o); if (d < 1.15 && arm < .4) { this.reachUp(S, o); return true; } return false;
  }
  /** the jump key is held in the air: an edge in front of the chest is caught */
  air(dt, dir) {
    const P = this.P, A = P.ail; if (this.now || P.flat || P.air < .1 || P.vy > 3.2 || (this.at_ = (this.at_ || 0)-dt) > 0 || A && Math.max(A.armL || 0, A.armR || 0) > .4) return false; this.at_ = .05; const S = this.probe(dir, .72); if (!S || S.w < .2 || S.room < .72 || S.head < S.h+.6) return false; const o = { low:S.room < 1.72, v:0 };
    if (S.h < .55) return false; if (S.h <= 1.32) return this.go('climb_low', S, { ...o, rate:1.15 }); if (S.h > 2.36) return false; this.reachUp(S, { ...o, quick:true }); return true;
  }
  say(k) { this.g.hud?.toast?.(SAY[k][lang() === 'en' ? 1 : 0], 2600); }
  // ------------------------------------------------------------------ one motion from start to end
  go(name, S, o = {}) {
    const P = this.P, an = P.hero.an, lib = this.g.bodies.lib, c = lib.get(name, 'm'), q = c?.obstacle, m = c?.move; if (!q || !m) return false; const F = facts(lib, c), A = P.ail, slow = A ? 1-.3*Math.max(A.armL || 0, A.armR || 0, Math.abs(A.limp || 0)) : 1, over = m[1] < .1, thick = (q.far ?? q.near)-q.near, N = this.now = { k:'act', name, c, F, t:0, rate:(o.rate || 1)*slow, dir:S.dir, s:Math.sin(S.dir), co:Math.cos(S.dir), x0:P.x, y0:P.y, z0:P.z, X:P.x, Y:P.y, Z:P.z, lead:S.d-q.near, up:o.dy ?? S.h-q.height, ex:!over || S.w > 8 ? 0 : name === 'slide_bonnet' ? clamp(S.w-thick, -.4, .9) : Math.max(0, S.w-thick-.05), down:over ? clamp((S.y1 ?? P.y)-P.y, -2.2, 1) : 0, over, m, v:o.v || 0, low:o.low, car:S.car };
    P.vx = P.vz = P.vy = 0; P.col.setEnabled(false); an.play(name, { fade:.12, rate:N.rate, restart:true }); an.fix = G => this.feet(G); P.crouch = false; this.g.sound?.event?.('cloth', { x:P.x, y:P.y+1, z:P.z, k:.5 }); this.g.emit('climb', { what:name, x:P.x, z:P.z, h:S.h, car:S.car }); return true;
  }
  /** once per frame while the feet do not carry him */
  step(dt) {
    const N = this.now, P = this.P; if (!N) return; P.speed = 0; P.ground = true; P.air = 0; P.vy = 0; if (N.k === 'hang') { this.hanging(N, dt); return; } if (N.k === 'reach') { this.reaching(N, dt); return; } if (N.k === 'roll') { this.rolling(N, dt); return; }
    N.t += dt*N.rate; const t = N.t, F = N.F, D = N.c.dur, u = Math.min(1, t/D), a = smooth(0, F.on, t), b = smooth(F.on, F.down, t), e = N.over ? smooth(F.on+.12, F.down, t) : 0, f = N.lead*a+N.ex*b+N.m[2]*u; N.X = N.x0+N.s*f; N.Z = N.z0+N.co*f; N.Y = N.y0+N.m[1]*u+N.up*a*(1-e)+N.down*e; N.sh = N.up*a; P.yaw = dampAngle(P.yaw, N.dir, 16, dt); this.at(N); if (!N.hit && t > F.on) { N.hit = true; this.g.sound?.event?.(N.car ? 'impact.car' : 'body.hand', { x:P.x, y:P.y+1, z:P.z, k:.35 }); } if (t >= D-.02) this.end(N);
  }
  at(N) { const P = this.P; P.x = N.X; P.y = N.Y; P.z = N.Z; P.px = [N.X, N.Y, N.Z]; }
  /** the body goes down to a low edge or up to a high one before the feet have left the ground: the legs give way */
  feet(G) { const N = this.now; if (N?.k !== 'act' || !N.sh || N.sh > 0 || N.t > N.F.off+.12) return; bend(G, -N.sh*(1-smooth(N.F.off-.06, N.F.off+.12, N.t))); }
  end(N) {
    const P = this.P, an = P.hero.an, want = N.over ? N.y0+N.down : N.y0+N.up+N.m[1], y = this.top(N.X, N.Z, want+.7, 1.6), Y = y === null || y === -Infinity ? want : y; this.now = null; an.fix = null; P.place(N.X, N.Z, N.dir, Y); P.vx = N.s*N.v; P.vz = N.co*N.v; P.speed = N.v; if (N.low) { P.crouch = true; this.size(1); } an.loco(N.v > 2 ? .16 : .24);
  }
  /** thrown out of it: a blow, a car, an arrest */
  stop() { const P = this.P; P.flat = 0; this.size(0); if (!this.now) return; this.now = null; P.jumpT = 0; P.hero.an.fix = null; }
  /** on the feet at once: a fight, a car */
  up() { const P = this.P; if (!P.flat) return; P.flat = 0; P.crouch = false; this.size(0); P.hero.an.loco(.3); }
  /** rolls off a hard landing instead of standing like a post; true = he does */
  roll(v) { const P = this.P, A = P.ail; if (this.now || v < 6.2 || P.speed < 1.7 || P.flat || A && (A.limp || A.armL > .3 || A.armR > .3)) return false; const c = this.g.bodies.lib.get('land_roll', 'm'), s = Math.sin(P.yaw), co = Math.cos(P.yaw), q = c.path, len = q.at(-1)[2], free = Math.min(this.cast(P.x, P.y+.35, P.z, s, 0, co, len+.5)-.35, len); if (free < .9) return false; this.now = { k:'roll', t:0, c, s, co, x0:P.x, z0:P.z, X:P.x, Y:P.y, Z:P.z, f:free/len, v:Math.min(P.speed, 3.4) }; P.col.setEnabled(false); P.hero.an.play('land_roll', { fade:.05 }); return true; }
  rolling(N, dt) { const P = this.P, q = N.c.path; N.t += dt; let i = 1; while (i < q.length-1 && q[i][0] < N.t) i++; const a = q[i-1], b = q[i], d = (a[2]+(b[2]-a[2])*clamp((N.t-a[0])/(b[0]-a[0])))*N.f; N.X = N.x0+N.s*d; N.Z = N.z0+N.co*d; const y = this.top(N.X, N.Z, N.Y+.6, 2.4); if (y !== null && y > -1e5) N.Y = damp(N.Y, y, 18, dt); this.at(N); P.speed = 2; if (N.t >= N.c.dur-.03) { this.now = null; P.place(N.X, N.Z, P.yaw, N.Y); P.vx = N.s*N.v; P.vz = N.co*N.v; P.speed = N.v; P.hero.an.loco(.2); } }
  // ------------------------------------------------------------------ hanging
  reachUp(S, o) { const P = this.P, c = this.g.bodies.lib.get('hang', 'm'), e = c.edge || [2, .38]; this.now = { k:'reach', t:0, dir:S.dir, s:Math.sin(S.dir), co:Math.cos(S.dir), x0:P.x, y0:P.y, z0:P.z, X:P.x, Y:P.y, Z:P.z, lead:S.d-e[1], up:S.h-e[0], low:o.low, room:S.room, top:P.y+S.h, e, quick:!!o.quick }; if (o.quick) { this.now.t = .24; this.now.g = true; } P.col.setEnabled(false); P.vx = P.vz = P.vy = 0; P.crouch = false; P.jumpT = 9; P.hero.an.play(o.quick ? 'hang' : 'jump_start', { fade:o.quick ? .14 : .08, hold:true }); this.g.sound?.play?.('jump', { vol:.4 }); }
  reaching(N, dt) { const P = this.P; N.t += dt; const a = smooth(N.quick ? .24 : .10, .46, N.t); N.X = N.x0+N.s*N.lead*a; N.Z = N.z0+N.co*N.lead*a; N.Y = N.y0+N.up*a; P.yaw = dampAngle(P.yaw, N.dir, 16, dt); this.at(N); if (N.t > .30 && !N.g) { N.g = true; P.hero.an.play('hang', { fade:.16 }); } if (N.t >= .48) { P.jumpT = 0; N.k = 'hang'; N.t = 0; N.side = 0; N.push = 0; this.g.sound?.event?.('body.hand', { x:P.x, y:P.y+2, z:P.z, k:.5 }); } }
  hanging(N, dt) {
    const P = this.P, I = this.g.input, m = I.move(), l = Math.hypot(m[0], m[1]), dir = Math.atan2(-m[0], m[1])+this.g.rig.yaw, a = wrap(dir-N.dir), fwd = l > .3 ? Math.cos(a) : 0, sd = l > .3 ? Math.sin(a) : 0; N.t += dt; P.yaw = dampAngle(P.yaw, N.dir, 16, dt); N.push = fwd > .7 ? N.push+dt : 0;
    if (I.press('crouch') || N.t > .3 && fwd < -.7 || N.t > 22) { if (N.t > 22) this.say('tired'); this.drop(N); return; } if (I.press('jump') || N.push > .22) { this.pull(N); return; }
    let go = 0; if (Math.abs(sd) > .6) { const k = Math.sign(sd), x = N.X+N.co*k*(.34+.55*dt), z = N.Z-N.s*k*(.34+.55*dt), t = this.top(x+N.s*(N.e[1]+.12), z+N.co*(N.e[1]+.12), N.top+.5, 1); if (t !== null && Math.abs(t-N.top) < .13 && this.cast(N.X, N.Y+1.2, N.Z, N.co*k, 0, -N.s*k, .5) === Infinity) { go = k; N.X += N.co*k*.52*dt; N.Z -= N.s*k*.52*dt; } } if (go !== N.side) { N.side = go; P.hero.an.play(go > 0 ? 'hang_l' : go < 0 ? 'hang_r' : 'hang', { fade:.2, rate:1.25 }); } this.at(N);
  }
  drop(N) { const P = this.P; this.now = null; P.place(N.X-N.s*.06, N.Z-N.co*.06, N.dir, N.Y); P.ground = false; P.air = .3; P.hero.an.play('fall_loop', { fade:.16 }); }
  pull(N) { const ax = N.X+N.s*(N.e[1]+.42), az = N.Z+N.co*(N.e[1]+.42), u = this.cast(ax, N.top+.08, az, 0, 1, 0, 2); if (u < .72) { this.say('room'); N.push = -1; return; } this.now = null; this.go('pull_up', { d:N.e[1], h:N.top-N.Y, w:9, y1:null, dir:N.dir }, { low:u < 1.72 }); }
  // ------------------------------------------------------------------ low: crouching, hands and knees, flat
  size(k) { const P = this.P, [hh, r] = SIZE[k]; if (P.hh === hh) return; const t = P.body.translation(), y = t.y-P.hh-P.cr; P.hh = hh; P.cr = r; P.col.setHalfHeight(hh); P.col.setRadius(r); if (P.col.isEnabled()) { P.body.setTranslation({ x:t.x, y:y+hh+r+.03, z:t.z }, true); P.body.setNextKinematicTranslation({ x:t.x, y:y+hh+r+.03, z:t.z }); } }
  /** free height above the player, or in front of him */
  above(f = 0, dir = this.P.yaw) { const P = this.P, s = Math.sin(dir), c = Math.cos(dir); let u = 3; for (const o of [-.15, .15]) u = Math.min(u, this.cast(P.x+s*f+c*o, P.y+.22, P.z+c*f-s*o, 0, 1, 0, 2.4)+.22); return u; }
  /** one level up again, if there is room */
  rise() { const P = this.P, u = Math.min(this.above(), this.above(.3)); if (u < 1.30) { if (P.flat === 2 && u > .74) this.lie(1); return false; } const was = P.flat; P.flat = 0; P.crouch = u < 1.8; this.size(P.crouch ? 1 : 0); const an = P.hero.an; if (was === 2) { an.play('get_up_belly', { fade:.25, rate:1.35, at:.5, next:'loco' }); this.busy = this.g.time+1; } else an.loco(.4); return true; }
  lie(k) { const P = this.P; if (P.flat === k) return; P.flat = k; P.crouch = true; this.size(k+1); P.hero.an.play(k === 2 ? 'crawl_flat' : 'crawl_knees', { fade:.4 }); }
  /** every step on foot before he moves: returns the speed limit, or 0 for none. l = stick, dir = where to */
  ground(dt, l, dir) {
    const P = this.P, I = this.g.input, an = P.hero.an; if (this.busy > this.g.time) return .01; if (I.is('crouch') && !I.press('crouch')) { this.hold += dt; if (this.hold > .36 && !this.did) { this.did = true; this.lie(P.flat ? 2 : 1); } } else { this.hold = 0; this.did = false; }
    if (P.flat) { if (I.press('crouch') || I.is('run') && l > .3) { this.rise(); return .01; } if (an.mode !== 'clip' || !/^crawl_/.test(an.clip.name)) an.play(P.flat === 2 ? 'crawl_flat' : 'crawl_knees', { fade:.3 }); const c = an.clip, u = l > .05 ? this.above(.75, dir) : 9; if (P.flat === 1 && u < .76) this.lie(2); an.rate = P.speed < .04 ? 0 : clamp(P.speed/(c.speed || .6), .25, 2); return P.flat === 2 ? .62 : 1.05; }
    if (P.crouch) { this.size(1); if (l > .05 && P.ground && (this.t -= dt) <= 0) { this.t = .12; const u = this.above(.62, dir); if (u < 1.22) { this.lie(u < .76 ? 2 : 1); return .6; } } } else if (P.hh !== SIZE[0][0]) { if (this.above() < 1.8) P.crouch = true; else this.size(0); } return 0;
  }
  // ------------------------------------------------------------------ on a wall
  /** a narrow top under the feet, air on both sides: arms out and slowly. Returns the speed limit or 0 */
  narrow(dt, dir) { const P = this.P; if ((this.nt = (this.nt || 0)-dt) <= 0) { this.nt = .2; const c = Math.cos(dir), s = Math.sin(dir), e = o => { const t = this.top(P.x+c*o, P.z-s*o, P.y+.4, 1.2); return t === null || t > P.y-.38; }; const was = this.thin; this.thin = P.ground && !P.flat && !P.crouch && !e(.36) && !e(-.36) ? 1 : 0; if (was !== this.thin) P.hero.an.setLoco(this.thin ? { walk:'walk_balance', run:'walk_balance' } : P.hero.an.base); } return this.thin ? 1.5 : 0; }
}
