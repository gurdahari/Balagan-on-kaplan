// One fighter: blows, guard, dodging, being hit. The same for the player and for everybody on the street; what somebody wants to do is decided in combat.js and brains.js.
import { NB, B } from '../actors/anim.js';
import { clamp, damp, dampAngle } from '../core/util.js';
import { CAPS, HINGE, capsules } from './body.js';
import { Balance } from './balance.js';
import { MOVES, STUN, REACT, LAND, QUICK } from '../../data/weapons.js';
import { HARD } from './aim.js';
const GT = new Float32Array(NB*7), SP = new Float32Array(7), P3 = [0,0,0], LIMB = { head:0, chest:1, belly:2 };
/** facts about a blow at the moment it lands: where the striking part (the thing in the hand w) is, how far out, how high, and the joint it swings from */
function facts(C, c, an, w) {
  const L = c.geo ||= {}, n = w?.n || '-'; if (L[n]) return L[n]; const was = an.aim, t = c.hit[0]+(c.hit[1]-c.hit[0])*(LAND[c.name] ?? .5), k = w ? .82 : 1; an.aim = null; an.at(c, t, GT); an.aim = was; C.tool(an, c.part, GT, w, SP); const h = HINGE[c.part]*7+4, x = SP[0]+(SP[3]-SP[0])*k, y = SP[1]+(SP[4]-SP[1])*k, z = SP[2]+(SP[5]-SP[2])*k, hr = Math.hypot(x-GT[h], z-GT[h+2]);
  return L[n] = { t, r:Math.hypot(x, z), a:Math.atan2(x, z), y, hy:GT[h+1], hr, l:Math.hypot(hr, y-GT[h+1]), up:Math.atan2(y-GT[h+1], hr) };
}
/** how far a blow is turned up or down from the shoulder or hip to reach a height, and how far it then reaches */
/** how much of a hit goes to the legs, by the place it lands */
const ZTONE = { head:1.15, chest:.65, belly:.85, back:.6, leg:.75, arm:.3 };
const PITCH = { footR:.24, kneeR:.24, head:.22 };
export class Fighter {
  constructor(C, o) {
    this.C = C; this.o = o; this.me = o === C.g.player; this.mv = null; this.M = { m:null, c:null, rate:1, wind:1, foe:null, d:0, k:0, geo:null, dodge:false, path:null, item:null, act:null, face:null, end:0, cancel:0, h0:0, h1:0, landed:0 }; this.t = this.t0 = 0; this.stun = 0; this.inv = 0; this.slow = 0; this.k = 1; this.tense = 0; this.guard = false; this.stam = 1; this.chain = 0; this.rest = 9; this.hits = new Set();
    this.vx = this.vz = this.px = this.pz = 0; this.foe = null; this.wish = null; this.wt = 0; this.rush = null; this.then = null; this.open = 0; this.no = 0; this.blocked = -9; this.C7 = new Float32Array(CAPS.length*7); this.GS = new Float32Array(NB*7); this.power = 1; this.item = null; this.held = null; this.hand = null; this.grip = null; this.b0 = this.bt = 0; this.bal = new Balance(this);
  }
  get an() { return this.me ? this.o.hero.an : this.o.anim(); }
  get s() { return this.me ? 1 : this.o.s; }
  /** the place where the body is drawn */
  get at() { return this.me ? this.o.hero : this.o; }
  get lying() { const o = this.o; return this.me ? !!o.hero.rag : !!(o.rag || o.frozen); }
  get alive() { return this.o.alive && !this.o.gone; }
  /** on the feet and free to act */
  get up() { const o = this.o; return this.me ? o.alive && !o.hero.rag && !o.car && !o.sit && !o.seq && !o.up : o.alive && !o.gone && !o.rag && !o.frozen && o.state !== 'down' && o.state !== 'up'; }
  /** out of breath, 0..1: every blow costs some, a minute of rest brings it back */
  get puff() { return this.b0 ? Math.max(0, this.b0-(this.C.g.time-this.bt)*.035) : 0; }
  tire(k) { this.b0 = Math.min(1.1, this.puff+k*(this.me ? .55 : 1+.3*(this.o.old || 0))); this.bt = this.C.g.time; if (this.b0 > .4) this.C.panting.add(this); }
  get busy() { return !!this.mv || this.stun > 0 || !!this.rush || this.bal.on || !!this.grip; }
  get guarding() { return this.guard && !this.mv && this.stun <= 0 && !this.grip; }
  /** seconds until a blow that is under way lands, 9 = none */
  get due() { const M = this.mv; return M?.m && this.t < M.h1 ? Math.max(0, (Math.max(0, M.h0*.6-this.t)/M.wind+Math.max(0, M.h0-Math.max(this.t, M.h0*.6)))/M.rate) : 9; }
  // ------------------------------------------------------------------ where things are
  /** capsules of the body as it is drawn now */
  caps() { const o = this.o, A = this.at; if (this.lying) { const r = this.me ? o.hero.rag : o.rag, G = this.me ? o.hero.G : o.G; return capsules(G, r ? r.x : o.x, r ? r.y : o.y0, r ? r.z : o.z, 0, this.s, this.C7); } const a = this.an; if (!a.G[B.head*7+5]) a.solve(); return capsules(a.G, A.x, A.y, A.z, A.yaw, this.s, this.C7); }
  /** a point of the body to aim at, in the world */
  spot(at, out) {
    const C = this.caps(); let i = LIMB[at] ?? (at === 'lying' ? 1 : 1); if (at === 'leg') { const a = this.C.g.player, A = this.foe?.at || a, d = k => (C[k]-A.x)**2+(C[k+2]-A.z)**2; i = d(7*7+3) < d(9*7+3) ? 8 : 10; }
    const k = i*7, u = at === 'head' ? .74 : .5; out[0] = C[k]+(C[k+3]-C[k])*u; out[1] = C[k+1]+(C[k+4]-C[k+1])*u; out[2] = C[k+2]+(C[k+5]-C[k+2])*u; return out;
  }
  /** how far the body still has to go so that a blow arrives */
  need(name, F) { const a = this.an, m = MOVES[name], c = a.lib.get(m.clip || name, a.sex); if (!c?.hit) return 9; F.spot(m.at, P3); const o = this.o, g = facts(this.C, c, a, m.w ? this.item : null); return Math.hypot(P3[0]-o.x, P3[2]-o.z)-(g.r-g.hr+g.l*Math.cos(this.pitch(g, c, m, P3[1])))*this.s-.03; }
  /** angle of the arm or leg above the level for a point at height y */
  pitch(g, c, m, y) { const top = PITCH[c.part] ?? .72; return m.at === 'lying' ? g.up : clamp(Math.atan2((y-this.o.y)/this.s-g.hy, g.hr), g.up-top, g.up+top); }
  // ------------------------------------------------------------------ doing something
  /** starts a blow. o: rate, wind = slower start that gives the other one a warning, power = share of the damage */
  go(name, foe, o = {}) {
    const a = this.an, m = MOVES[name], c = a.lib.get(m.clip || name, a.sex); if (!c?.hit || m.w && !this.item) return false; const M = this.mv = this.M, w = M.item = m.w ? this.item : null; M.name = name; M.m = m; M.c = c; M.rate = (m.rate || 1)*(o.rate || 1); M.wind = o.wind || 1; M.foe = foe; M.d = m.d*(o.power || 1)*this.power*(w ? w.D.d : 1); M.k = Math.min(3, m.k+(w && m.k ? w.D.k : 0)); M.geo = facts(this.C, c, a, w); M.dodge = false; M.path = M.act = M.face = M.turn = null; M.to = o.to || null; M.asked = M.wall = false; M.h0 = c.hit[0]; M.h1 = c.hit[1]; M.end = c.dur; M.cancel = c.cancel || c.dur*.7; M.landed = 0; M.q = null; M.gun = false; { const q = this.puff*(this.me ? .4 : 1); M.rate *= 1-.2*q; M.d *= 1-.25*q; this.tire(m.heavy ? .085 : .05); }
    M.run = this.me ? Math.hypot(this.o.vx, this.o.vz) : this.rush ? 4 : this.o.v || 0; this.bal.stop(); this.no++; this.C.act.add(this); this.t = this.t0 = 0; this.hits.clear(); this.stun = 0; this.rush = null; this.tense = 3.5; a.strike(c.name, { rate:M.rate*M.wind }); a.setAim(c.name, HINGE[c.part], 0, 0, M.h0, M.h1, M.cancel+.08); this.steer(0); M.said = false; return true;
  }
  /** something else than a blow that takes the whole body for a moment (picking up, putting on handcuffs); at = moment of fn in the clip, face = point to look at */
  act(clip, o = {}) { const a = this.an, c = a.lib.get(clip, a.sex); if (!c) { o.fn?.(); return false; } const M = this.mv = this.M; M.name = clip; M.m = null; M.c = c; M.rate = o.rate || 1; M.wind = 1; M.foe = null; M.dodge = false; M.item = null; M.act = o.fn || null; M.face = o.face || null; M.path = c.path || null; M.turn = c.turn || null; M.h0 = M.h1 = o.at ?? c.dur*.5; M.end = o.end || c.dur; M.cancel = o.cancel ?? M.h0+.12; M.landed = 0; M.q = null; M.gun = false; this.t = this.t0 = 0; this.stun = 0; this.rush = null; this.bal.stop(); a.strike(clip, { rate:M.rate, fade:.1 }); return true; }
  /** a step out of the way, invulnerable in the middle of it; x z = direction in the world */
  dodge(x, z) {
    const a = this.an, o = this.o, y = o.yaw, l = x*Math.cos(y)-z*Math.sin(y), f = x*Math.sin(y)+z*Math.cos(y), n = f > .75 ? 'roll' : f < -.6 ? 'dodge_back' : l > 0 ? 'dodge_l' : 'dodge_r', c = a.lib.get(n, a.sex); if (!c) return false; const M = this.mv = this.M; if (n === 'roll') o.yaw = Math.atan2(x, z);
    M.name = n; M.m = null; M.c = c; M.rate = n === 'roll' ? 1.15 : 1.1; M.wind = 1; M.foe = null; M.dodge = true; M.item = M.act = M.face = M.turn = null; M.path = c.path; M.h0 = M.h1 = 0; M.end = c.dur; M.cancel = c.dur*(n === 'roll' ? .86 : .74); M.q = null; M.gun = false; this.t = this.t0 = 0; this.stun = 0; this.rush = null; this.inv = c.dur*.72; this.tense = 3.5; this.bal.stop(); a.strike(n, { rate:M.rate, fade:.05 }); this.C.play('swing.light', this, .3); return true;
  }
  /** quick moves with a gun in the hand (data QUICK): 'roll' in any direction of the world, 'dive' to the side, 'slide' on the knees out of a run. In a dive and on a slide the gun goes on working. false = no room for it */
  quick(k, x, z) {
    const a = this.an, o = this.o, Q = QUICK[k], y = Math.atan2(x, z), left = k === 'dive' && x*Math.cos(o.yaw)-z*Math.sin(o.yaw) >= 0, n = k === 'dive' && !left ? 'dive_side_r' : Q.clip, c = a.lib.get(n, a.sex), free = this.C.g.phys.cast(o.x, o.y+.45, o.z, x, 0, z, Q.len+.45, HARD), len = Math.min(Q.len, free-.4); if (!c || len < 1) return false;
    const M = this.mv = this.M; M.name = n; M.m = null; M.c = c; M.rate = Q.rate; M.wind = 1; M.foe = null; M.dodge = true; M.item = M.act = M.face = M.turn = M.path = null; M.h0 = M.h1 = 0; M.end = Q.dur || c.dur; M.cancel = Q.cancel; M.q = k; M.wx = x; M.wz = z; M.len = len; M.gun = k !== 'roll'; M.held = 0; M.yaw = k === 'dive' ? y+(left ? -1 : 1)*Math.PI/2 : y; this.t = this.t0 = 0; this.stun = 0; this.rush = null; this.wish = null; this.inv = Q.inv; this.tense = 3.5; this.bal.stop(); this.tire(.03); a.strike(n, { rate:M.rate, fade:k === 'roll' ? .06 : .08, next:k === 'slide' ? null : 'loco' }); this.C.play(k === 'dive' ? 'swing.light' : 'body.roll', this, .4); return true;
  }
  /** metres on the way of a quick move at second t of its clip */
  gone(M, t) { if (M.q === 'slide') return M.len*(1-(1-clamp(t/M.end))**1.55); if (M.q === 'dive') { const e = 1.7, u = clamp(t/.46); return (e*clamp(t/M.c.dur)+(M.len-e)*u*(2-u)); } const p = M.c.path, L = p[p.length-1][2]; let i = 0; while (i < p.length-2 && p[i+1][0] < t) i++; const a = p[i], b = p[i+1]; return M.len*(a[2]+(b[2]-a[2])*clamp((t-a[0])/(b[0]-a[0] || 1)))/L; }
  glide(M, dt) {
    const o = this.o, a = this.an, v = (this.gone(M, this.t)-this.gone(M, this.t0))/dt; this.vx = M.wx*v; this.vz = M.wz*v; o.yaw = dampAngle(o.yaw, M.yaw, M.q === 'roll' ? 26 : 22, dt); if (M.q === 'dive' && !M.said && this.t > .44) { M.said = true; this.C.play('body.fall', this, .5); if (this.me) this.C.g.rig.shake = Math.min(.5, this.C.g.rig.shake+.22); } const H = QUICK.dive.hold, m = this.me ? this.C.g.input.move() : null, go = m && Math.hypot(m[0], m[1]) > .3; if (M.q === 'dive' && m && this.t >= H && this.t < M.cancel && this.C.guns.sure && !go && (M.held += dt) < 6) { this.t = H; a.t = H; a.rate = 1e-4; return; } if (a.rate < .01) a.rate = M.rate;
    if (this.t >= M.cancel && (!m || go || this.C.guns.on || M.q === 'slide' && this.t >= M.end-.02)) { this.mv = null; this.rest = 0; if (M.q === 'slide' && this.me) o.crouch = !(go && this.C.g.input.is('run')); a.loco(M.q === 'dive' ? .24 : .15); }
  }
  /** turn to the target and close the last bit of distance */
  steer(dt) {
    const M = this.mv, F = M.foe, o = this.o, g = M.geo; if (M.to) { const T = M.to, dx = T[0]-o.x, dz = T[2]-o.z, d = Math.hypot(dx, dz) || 1e-3, up = this.pitch(g, M.c, M.m, T[1]), left = (g.t-this.t)/M.rate, v = left > .012 ? clamp((d-(g.r-g.hr+g.l*Math.cos(up))*this.s)/left, -1.2, 3) : 0; o.yaw = dampAngle(o.yaw, Math.atan2(dx, dz)-g.a, 24, dt); this.vx = dx/d*v; this.vz = dz/d*v; if (this.an.aim) this.an.aim.p = g.up-up; return; } if (!F || !F.alive) { if (this.yawT !== undefined) o.yaw = dampAngle(o.yaw, this.yawT, 18, dt); this.vx = Math.sin(o.yaw)*.55; this.vz = Math.cos(o.yaw)*.55; return; } if (F.inv > 0) { this.vx *= .8; this.vz *= .8; return; } F.spot(M.m.at, P3); const dx = P3[0]-o.x, dz = P3[2]-o.z, d = Math.hypot(dx, dz) || 1e-3, s = this.s, up = this.pitch(g, M.c, M.m, P3[1]), left = (g.t-this.t)/M.rate+Math.max(0, M.h0*.6-this.t)*(1/M.wind-1)/M.rate;
    o.yaw = dampAngle(o.yaw, Math.atan2(dx, dz)-g.a, 24, dt); const n = Math.min(d-(g.r-g.hr+g.l*Math.cos(up))*s-.03, M.m.at === 'lying' ? 9 : Math.hypot(F.at.x-o.x, F.at.z-o.z)-.56), v = left > .012 ? clamp(n/left, -1.4, this.me ? 6 : 4.4) : 0; this.vx = dx/d*v; this.vz = dz/d*v;
    const A = this.an.aim; if (A) A.p = g.up-up;
  }
  /** blow, dodge, stagger or run-up go on by one step; true = they decide how the body moves (vx, vz) */
  step(dt) {
    this.k = 1; if (this.slow > 0) { this.slow -= dt; this.k = .04; dt *= .04; } if (dt <= 0) return this.busy; const o = this.o; this.t0 = this.t; this.inv = Math.max(0, this.inv-dt); this.tense = Math.max(0, this.tense-dt); this.rest += dt; this.open = Math.max(0, this.open-dt); if (this.wt > 0 && !(this.mv && this.t < this.mv.cancel) && (this.wt -= dt) <= 0) this.wish = null; if (!this.guard) this.stam = Math.min(1, this.stam+dt*.3); else this.stam = Math.min(1, this.stam+dt*.07);
    const e = Math.exp(-7*dt); this.px *= e; this.pz *= e; if (Math.abs(this.px)+Math.abs(this.pz) < .05) this.px = this.pz = 0;
    const Q = this.bal; if (Q.on) { Q.step(dt); if (!this.up) return true; } if (this.stun > 0) { this.mv = null; this.rush = null; this.vx = Q.on ? Q.ux : this.px; this.vz = Q.on ? Q.uz : this.pz; if ((this.stun -= dt) <= 0) this.rest = 0; return true; } if (Q.on && !this.mv && !this.rush) { this.vx = Q.ux; this.vz = Q.uz; return Q.wild; }
    const M = this.mv; if (M) {
      const slow = M.m && this.t < M.h0*.6; if (M.wind !== 1) this.an.rate = M.rate*(slow ? M.wind : 1); this.t += dt*M.rate*(slow ? M.wind : 1);
      if (M.act && this.t >= M.h0) { const q = M.act; M.act = null; q(); if (this.mv !== M || M.m) return true; } if (M.turn) o.yaw += (this.turned(M.turn, this.t)-this.turned(M.turn, this.t0))*Math.PI/180; if (M.q) this.glide(M, dt); else if (M.path) this.along(M.path, this.t0, this.t, dt); else if (!M.m) { this.vx = damp(this.vx, 0, 14, dt); this.vz = damp(this.vz, 0, 14, dt); if (M.face) o.yaw = dampAngle(o.yaw, Math.atan2(M.face[0]-o.x, M.face[1]-o.z), 12, dt); }
      else { if (!M.said && this.t > M.h0*.62) { M.said = true; const big = M.k > 1 || M.m.heavy; this.C.play(big ? 'swing.heavy' : 'swing.light', this, big ? .7 : .5); if (big && Math.random() < .55) this.C.voice('effort', this, .5); } if (this.t < M.h1 && !M.landed) this.steer(dt); else { const q = M.landed ? 60 : 16; this.vx = damp(this.vx, 0, q, dt); this.vz = damp(this.vz, 0, q, dt); } }
      this.vx += this.px*.4; this.vz += this.pz*.4; if (this.t >= M.end-.02) { this.mv = null; this.rest = 0; } return true;
    }
    const R = this.rush; if (R) { const F = R.foe, dx = F.at.x-o.x, dz = F.at.z-o.z, d = Math.hypot(dx, dz) || 1; const G = R.n === 'grab' ? 1.05 : R.n === 'tackle' ? 1.5 : 0; if ((R.t -= dt) <= 0 || !F.alive || (G ? d < G : this.need(R.n, F) < .62)) { this.rush = null; if (!G) this.go(R.n, F, R.o); else if (R.n === 'tackle') this.C.grips.tackle(this, d < 2.4 ? F : null); else if (d < 1.4) this.C.grips.take(this, F); return true; } o.yaw = dampAngle(o.yaw, Math.atan2(dx, dz), 14, dt); R.u = Math.min(1, R.u+dt/.16); const v = 2.4+3*R.u; this.vx = dx/d*v; this.vz = dz/d*v; return true; }
    this.vx = this.px; this.vz = this.pz; return false;
  }
  /** speed along the way that belongs to a clip */
  along(p, t0, t1, dt) { const o = this.o, q = t => { let i = 0; while (i < p.length-2 && p[i+1][0] < t) i++; const a = p[i], b = p[i+1], k = clamp((t-a[0])/(b[0]-a[0] || 1)); P3[0] = a[1]+(b[1]-a[1])*k; P3[1] = a[2]+(b[2]-a[2])*k; }; q(t1); const x = P3[0], z = P3[1]; q(t0); const X = (x-P3[0])/dt*this.s, Z = (z-P3[1])/dt*this.s, c = Math.cos(o.yaw), s = Math.sin(o.yaw); this.vx = X*c+Z*s; this.vz = -X*s+Z*c; }
  turned(L, t) { let i = 0; while (i < L.length-2 && L[i+1][0] < t) i++; const a = L[i], b = L[i+1]; return a[1]+(b[1]-a[1])*clamp((t-a[0])/(b[0]-a[0] || 1)); }
  /** may something new begin now? soon = things that also cut off the start of a blow */
  free(soon) { if (this.stun > (soon ? .1 : 0) || this.slow > .03) return false; const M = this.mv; return !M || this.t >= M.cancel || soon && !!M.m && this.t < M.h0*.55; }
  // ------------------------------------------------------------------ legs
  /** steps of the stance for the way the body moves; everyday walk when nothing threatens */
  legs(vx, vz, on) {
    const a = this.an; if (!on) { a.stance(this.o.crouch ? 'low' : null); a.arms(false, false); return; } const y = this.o.yaw, c = Math.cos(y), s = Math.sin(y), l = vx*c-vz*s, f = vx*s+vz*c, m = Math.hypot(vx, vz); if (this.o.crouch) { a.stance(m < .15 ? 'low' : Math.abs(f) > Math.abs(l) ? f > 0 ? 'low' : 'lowb' : l > 0 ? 'lowl' : 'lowr'); a.arms(false, false); return; } if (m > .15) a.stance(Math.abs(f) > Math.abs(l)*(a.legs === 'f' || a.legs === 'b' ? .8 : 1.25) ? (f > 0 ? 'f' : 'b') : l > 0 ? 'l' : 'r'); else if (!a.legs || a.legs.length > 1) a.stance('f'); a.arms(m > .15 && !this.gs?.clip, this.guarding);
  }
  // ------------------------------------------------------------------ being hit
  /** gives way: zone, side (f b l r), force, push in the world; x z = push in model space */
  react(zone, side, k, wx, wz, x, z, twist) {
    const a = this.an, L = (REACT[zone === 'arm' || zone === 'back' ? 'chest' : zone] || REACT.chest)[side], n = L.find(q => a.lib.has(q)) || 'hit_react', e = this.C.lv.stun; this.mv = null; this.rush = null; this.hand = null; if (!this.me) this.wish = null; this.guard = false; a.strike(n, { rate:1.25-.10*k, fade:.05 }); a.jolt(zone, x, z, [3.4, 5.4, 7.8, 9.4][k], twist);
    this.stun = STUN[k]*(this.me ? .8*e : 1); this.tense = 4; if (!this.me) this.o.busy = this.o.P.time+this.stun; const T = [0, .10, .30, .62][k]*(ZTONE[zone] ?? .7)*(this.me ? e : 1.15-.3*this.stam); this.bal.push(wx, wz, { tone:clamp(1-T-(this.me ? 0 : .22*(1-clamp(this.o.hp/100))), .12, 1), wait:.05+.05*k, twist:twist*(1.1+.5*k) });
  }
  end() { this.bal.stop(); this.mv = null; this.rush = null; this.hand = null; this.wish = null; this.guard = false; this.tense = 0; this.foe = null; this.legs(0, 0, false); }
}
