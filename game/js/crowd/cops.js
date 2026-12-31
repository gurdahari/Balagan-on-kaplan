// The police at a rally: lines where the streets are closed, squads of the patrol unit that come running after violence or when a weapon is drawn, orders through a megaphone, the stun grenade,
// officers who lead somebody away. The same rules hold for both camps and in every year: people are asked, then warned, then moved; whoever hurts somebody is taken out.
import { THREE } from '../render/shared.js';
import { clamp, dist2, damp, dampAngle } from '../core/util.js';
import { lang, t } from '../core/i18n.js';
import { PLACE, ORDERS, UNIT, LED, RETORT, BUST } from '../../data/rally.js';
import { FS } from './far.js';
import { AT, GO, OFF, HOLD } from './flow.js';
import { CAMP } from './crowd.js';
import { MV } from './moves.js';
const rnd = Math.random, say = L => L[Math.floor(rnd()*L.length)][lang() === 'en' ? 1 : 0], BOYS = ['police_male_01','police_female_01','police_male_07'], UPQ = new THREE.Quaternion(), RUNV = 4.9, LEAD = .82;
/** what officers wear: 0 nothing, 1 cap, 2 helmet, shield and baton, 3 helmet and baton, 4 helmet only */
const KIT = [null, [['police_cap','head']], [['helmet_riot_down','head'],['riot_shield','handL'],['baton','handR']], [['helmet_riot','head'],['baton','handR']], [['helmet_riot','head']]];
export class Cops {
  constructor(r) {
    this.r = r; this.g = r.g; this.sq = []; this.trio = []; this.fly = []; this.base = []; this.kit = null; this.reset(); const near = (x, z) => r.on && r.crowd.near2(x, z, 12);
    this.g.on('harm', e => { const p = e.p; if (!near(p.x, p.z)) return; if (e.how === 'car') { if (e.by === 'player') this.guilty(3, 'car', p.x, p.z); } else if (e.by === 'player') this.guilty(e.dead || !/fist|kick|shove|punch/.test(e.how || 'fist') ? 3 : 1, 'fight', p.x, p.z); else this.quarrel(p, e.by); });
    this.g.on('weapon', e => { if (e?.kind && near(e.x, e.z)) this.weapon(e); }); this.g.on('shot', e => { if (e.p === undefined && near(e.x, e.z)) this.shot(e); });
  }
  reset() { for (const q of this.trio) q.end = true; this.sq.length = this.trio.length = this.fly.length = 0; this.lvl = 0; this.why = ''; this.hit = 0; this.cool = 0; this.ht = -99; this.tk = 0; this.ot = -99; this.st = {}; this.jail = null; if (this.flash) this.flash.visible = false; }
  // ------------------------------------------------------------------ where they stand
  /** places for the squads next to the closed side streets, kept free of the crowd: boxes for Crowd.raster */
  plan() {
    const C = this.r.crowd, L = this.base = [], ok = (x, z, yaw) => { const s = Math.sin(yaw), c = Math.cos(yaw); for (let o = -2; o <= 2; o += .5) for (let f = -.9; f <= .9; f += .45) if (!C.free(x+s*f+c*o, z+c*f-s*o)) return false; const e = z > (PLACE.z0+PLACE.z1)/2 ? -1 : 1; for (let q = 1; q < 16; q += .5) for (const o of [-1.4, 0, 1.4]) if (Math.abs(z+e*q+62) > 5 && !C.free(x+o, z+e*q)) return false; return true; }; // the way into the street must be free
    for (const q of [...this.r.edge.G].sort((a, b) => a.x-b.x)) { if (L.some(b => dist2(b.x, b.z, q.x, q.z) < 52*52)) continue; const s = Math.sin(q.yaw), c = Math.cos(q.yaw); for (const [f, o] of [[-4,0],[-4,3],[-4,-3],[-6,0],[-6,4],[-6,-4],[-8,0],[-5,7],[-5,-7],[-9,5],[-9,-5],[-11,0],[-12,6],[-12,-6]]) { const x = q.x+s*f+c*o, z = q.z+c*f-s*o; if (ok(x, z, q.yaw)) { L.push({ x, z, yaw:q.yaw+Math.PI, gate:q }); break; } } }
    return L.map(b => [b.x, b.z, 2.3, 1.1, b.yaw]);
  }
  /** officers and medics take their places */
  begin() {
    this.reset(); const C = this.r.crowd, B = this.g.bodies, A = BOYS.map(n => B.av[n]).filter(a => a?.slots && C.at.layer.has(a.id)), M = B.av.medical_male_02; this.kit = new Uint8Array(C.N); C.unit = UNIT.map(q => q[lang() === 'en' ? 1 : 0]); C.kit = a => KIT[this.kit[a] === 2 && C.st[a] === AT ? 3 : this.kit[a]]; if (!A.length) return; for (const b of this.base) { const s = Math.sin(b.yaw), c = Math.cos(b.yaw); for (let o = -2.75; o <= 2.75; o += .25) for (let f = -1.5; f <= 1.5; f += .25) C.allow(b.x+s*f+c*o, b.z+c*f-s*o); } let k = 0; const add = (av, x, z, yaw, camp, kit) => { const a = C.add(av, x, z, yaw, { camp, zone:5, tone:.95+rnd()*.12 }); if (a >= 0) this.kit[a] = kit; return a; };
    for (const b of this.base) { const s = Math.sin(b.yaw), c = Math.cos(b.yaw), ids = []; for (let i = 0; i < 8; i++) { const o = ((i&3)-1.5)*.95, f = i < 4 ? .5 : -.55, a = add(A[(k++)%A.length], b.x+c*o+s*f, b.z-s*o+c*f, b.yaw+(rnd()-.5)*.5, CAMP.UNIT, i < 4 ? 2 : 3); if (a >= 0) ids.push(a); } this.sq.push({ ids, x:b.x, z:b.z, gate:b.gate, state:'post', busy:0, tx:0, tz:0, t0:0, R:2.8, who:null, lane:null });
      if (M?.slots && C.at.layer.has(M.id)) for (const o of [2.9, 3.6]) { const x = b.x+c*o, z = b.z-s*o; if (C.free(x, z)) add(M, x, z, b.yaw+(rnd()-.5), CAMP.HELP, 0); } }
    for (const q of this.r.edge.G) { const s = Math.sin(q.yaw), c = Math.cos(q.yaw), n = q.big ? clamp(Math.round(q.w/2.4), 2, 6) : 1; for (let i = 0; i < n; i++) { const o = (i-(n-1)/2)*Math.min(2.1, q.w/n)+(rnd()-.5)*.5, x = q.x+c*o-s*1.3, z = q.z-s*o-c*1.3; if (C.level(x, z) > -40) add(A[(k++)%A.length], x, z, q.yaw+(rnd() < .3 ? Math.PI : 0)+(rnd()-.5)*.7, CAMP.POLICE, rnd() < .8 ? 1 : 0); } }
  }
  // ------------------------------------------------------------------ a squad on the way
  /** the nearest free squad runs to x, z and closes a ring there for some seconds, faces to the outside; who = 'player' when they are after the player */
  rush(x, z, o = {}) {
    const C = this.r.crowd, T = C.t, secs = o.secs || 34; let b = null, bd = 1e9; for (const s of this.sq) { if (s.busy > T) continue; const d = dist2(s.x, s.z, x, z); if (d < bd) { bd = d; b = s; } } if (!b) return null; b.busy = T+secs+20+Math.sqrt(bd)/RUNV; b.state = 'run'; b.t0 = T; b.secs = secs; b.R = o.R || 2.8; b.who = o.who || null; b.lead = o.lead || null; this.aim(b, x, z); b.lane = { soft:true, gone:false, v:{ x:b.x, z:b.z, vx:0, vz:0, fx:0, fz:1, vlong:0, model:{ len:4.4, wid:2.1 } } }; this.r.cars.guests.push(b.lane); return b;
  }
  /** everybody of the squad gets a place in the ring */
  aim(b, x, z) { const C = this.r.crowd, n = b.ids.length, a0 = Math.atan2(b.x-x, b.z-z); b.tx = x; b.tz = z; for (let i = 0; i < n; i++) { const a = b.ids[i]; if (C.st[a] === OFF) continue; const w = a0+((i*3%n)+.5-n/2)*6.283/n; let R = b.R; while (R > .9 && !C.open(x+Math.sin(w)*R, z+Math.cos(w)*R)) R -= .4; C.flow.send(a, x+Math.sin(w)*R, z+Math.cos(w)*R, w, (this.kit[a] === 2 ? MV.shield : MV.line)+1, b.secs, 2); } }
  squads(dt) {
    const C = this.r.crowd, T = C.t, P = this.g.player; for (const b of this.sq) {
      if (b.state === 'post') continue; let x = 0, z = 0, n = 0, m = 0, here = 0, home = 0, best = 1e9; for (const a of b.ids) { if (C.st[a] === OFF) continue; const X = C.px(a), Z = C.pz(a), d = dist2(X, Z, b.tx, b.tz); n++; if (d < best) { best = d; b.first = a; } if (d < (b.R+1.4)**2) here++; if (C.st[a] === AT) home++; } for (const a of b.ids) if (C.st[a] !== OFF && dist2(C.px(a), C.pz(a), C.px(b.first), C.pz(b.first)) < 100) { x += C.px(a); z += C.pz(a); m++; } if (!n) { b.state = 'post'; b.busy = T+120; if (b.lane) b.lane.gone = true; b.lane = null; continue; } x /= m || 1; z /= m || 1; const v = b.lane?.v;
      if (b.state === 'run') { // people open a lane in front of them; whoever they are after may have moved on
        if (b.who === 'player') { const c = P.car?.v, X = c ? c.x+c.vx*1.6 : P.pos.x, Z = c ? c.z+c.vz*1.6 : P.pos.z; if (dist2(X, Z, b.tx, b.tz) > 3 && T-b.t0 < 45 && T > (b.re || 0)) { b.re = T+.8; this.aim(b, X, Z); } } const dx = b.tx-x, dz = b.tz-z, d = Math.hypot(dx, dz) || 1; if (here >= Math.max(2, n*.55) || T-b.t0 > 50) { b.state = 'ring'; b.t1 = T; this.arrive(b); } if (v) { v.fx = dx/d; v.fz = dz/d; v.vx = v.fx*RUNV; v.vz = v.fz*RUNV; v.vlong = RUNV; v.x = x+v.fx*1.8; v.z = z+v.fz*1.8; }
        if (T > this.st.go) { this.st.go = T+2.5+rnd()*2; const p = C.full.find(p => p.side === 3 && p.say < this.g.people.time); if (p) p.speak(say(UNIT)); }
      } else if (b.state === 'ring') { if (v) { v.x = b.tx; v.z = b.tz; v.vx = v.vz = v.vlong = 0; v.fx = 0; v.fz = 1; v.model.len = v.model.wid = b.R*2-.7; } if (b.who === 'player') this.close(b, dt); if (T-b.t1 > b.secs-6) { b.state = 'back'; if (b.lane) b.lane.gone = true; b.lane = null; }
      } else if (home === n) { b.state = 'post'; b.busy = 0; b.who = null; }
    }
  }
  /** the ring stands: helpers can work inside, and whoever started it is led away */
  arrive(b) { this.g.sound.crowd || this.g.sound.play('whistle_1', { x:b.tx, y:this.g.player.pos.y+1.5, z:b.tz, vol:.5, ref:9 }); const p = this.r.heat.wrong(b) || b.lead; if (p && !p.gone && p.state !== 'down') this.lead(p); }
  back() { for (const b of this.sq) if (b.state === 'run' || b.state === 'ring') { b.state = 'back'; if (b.lane) b.lane.gone = true; b.lane = null; for (const a of b.ids) { this.r.crowd.busy[a] = 0; this.r.crowd.flow.home(a); } } }
  // ------------------------------------------------------------------ why they come
  /** the player has done something: l = 1 a brawl, 2 a drawn weapon, 3 somebody is badly hurt */
  guilty(l, why, x, z) {
    const T = this.r.crowd.t; if (this.jail) return; if (l === 1) { this.hit = T-this.ht < 14 ? this.hit+1 : 1; this.ht = T; if (this.hit < 3) return; } else this.ht = T; const first = this.lvl < l; if (first) { this.lvl = l; this.why = why; } this.cool = T+45; if (why === 'car' && T > (this.st.car || 0)) { this.st.car = T+25; this.g.heat?.add?.(60, 'crowd', x, z); } if (!first && T < (this.st.sq || 0)) return; this.st.sq = T+9; this.order(why === 'car' ? 'car' : why === 'fight' ? 'fight' : 'weapon', x, z); for (let i = 0; i < (l > 1 ? 2 : 1); i++) this.rush(x, z, { who:'player', R:3+i*1.2 }); if (why === 'fight') { this.r.crowd.scare(x, z, 9, .5); this.r.trouble('fight', x, z, l > 2 ? 1 : .5); }
  }
  /** two others fight: the squad parts them and takes the one along who hit first */
  quarrel(p, by) { const T = this.r.crowd.t; if (typeof by !== 'object' || !by || by.v?.body || T < (this.st.qu || 0)) return; this.st.qu = T+20; this.order('fight', p.x, p.z); this.rush(p.x, p.z, { lead:by }); }
  weapon(e) { const C = this.r.crowd, T = C.t; if (T > (this.st.wp || 0)) { this.st.wp = T+6; C.scare(e.x, e.z, e.kind === 'gun' ? 30 : 13, e.kind === 'gun' ? 1 : .8); C.flow.avoid(e.x, e.z, e.kind === 'gun' ? 14 : 6, 20); this.r.trouble('weapon', e.x, e.z, e.kind === 'gun' ? 1 : .5); } if (!e.p) this.guilty(2, 'weapon', e.x, e.z); }
  shot(e) { const C = this.r.crowd, T = C.t; if (T > (this.st.sh || 0)) { this.st.sh = T+1.2; C.scare(e.x, e.z, 70, 1); C.flow.avoid(e.x, e.z, 24, 30); this.r.trouble('shot', e.x, e.z, 1); } this.guilty(3, 'weapon', e.x, e.z); }
  // ------------------------------------------------------------------ the player is taken out
  /** the ring closes around the player; the police of the whole game takes over where it exists */
  close(b, dt) {
    const g = this.g, C = this.r.crowd, P = g.player, c = P.car, T = C.t; if (this.jail || !P.alive) return; const d = Math.sqrt(dist2(P.pos.x, P.pos.z, b.tx, b.tz)); if (d > b.R+2.5) { if (T-b.t0 < 70) { b.state = 'run'; b.re = 0; } return; }
    if (c?.v) { const l = c.v.body.linvel(), k = Math.exp(-dt*3.2); c.v.body.setLinvel({ x:l.x*k, y:l.y, z:l.z*k }, true); if (T-b.t1 < 1.4 || c.v.speed > .8) return; c.doorT[0] = 1; if (!P.getIn && !P.getOut) P.exit(); b.t1 = T; return; } if (T-b.t1 < 1.6) return;
    if (g.police?.enlist) { if (!b.given) { b.given = true; let k = 0; for (const a of b.ids) if (k < 3 && C.st[a] !== OFF) { const p = C.up[a] ? C.full.find(q => q.crowd === a) : C.raise(a); if (p) { g.police.enlist(p); k++; } } } return; } this.jail = { t:0, k:0, b }; const L = b.ids.filter(a => C.st[a] !== OFF).sort((p, q) => dist2(C.px(p), C.pz(p), P.pos.x, P.pos.z)-dist2(C.px(q), C.pz(q), P.pos.x, P.pos.z)), s = Math.sin(P.yaw), o = Math.cos(P.yaw); L.slice(0, 2).forEach((a, i) => { const e = i ? -.56 : .56; C.flow.send(a, P.pos.x+o*e-s*.1, P.pos.z-s*e-o*.1, P.yaw, MV.push+1, 9, 1); }); P.hero.an.play('hands_up', { fade:.25 });
  }
  /** without the police system: a short dark moment, then the player stands outside at the patrol cars */
  jailed(dt) {
    const J = this.jail, g = this.g, P = g.player; if (!J) return; J.t += dt; if (J.k === 0 && !P.car && !P.hero.rag) { P.vx = P.vz = 0; P.x = J.x ??= P.x; P.z = J.z ??= P.z; P.place2(); } if (!this.veil && typeof document !== 'undefined') { this.veil = document.createElement('div'); this.veil.style.cssText = 'position:fixed;inset:0;background:#000;opacity:0;transition:opacity .9s;pointer-events:none;z-index:4'; document.body.appendChild(this.veil); }
    if (J.k === 0 && J.t > 2.2) { J.k = 1; this.veil.style.opacity = 1; } if (J.k === 1 && J.t > 3.3) { J.k = 2; const q = J.b.gate, s = Math.sin(q.yaw), c = Math.cos(q.yaw); P.hero.an.loco(.1); P.place(q.x+s*12+c*2.4, q.z+c*12-s*2.4, q.yaw); g.rig.yaw = q.yaw; g.rig.cut(); this.back(); } if (J.k === 2 && J.t > 3.9) { J.k = 3; this.veil.style.opacity = 0; g.hud?.title(t(BUST), t(this.why === 'car' ? BUST.sub : BUST.foot), 4600); g.emit('ejected', this.why); this.lvl = 0; this.hit = 0; } if (J.k === 3 && J.t > 5.2) this.jail = null;
  }
  // ------------------------------------------------------------------ somebody is led away
  /** two officers take p (a full Person, not one of the crowd any more) by the arms and walk to the nearest patrol car; two = men in plain clothes, people of the crowd who put on a police cap for it */
  lead(p, two) {
    const C = this.r.crowd, L = two ? [...two] : []; if (p.crowd !== undefined) C.leave(p); if (p.brain) p.brain = null; p.keep = true; p.hold?.(null); p.wear = p.wear.filter(w => !/^hand/.test(w[1])); for (let k = L.length; k < 2; k++) { let b = -1, bd = 90*90; for (let a = C.n0; a < C.n; a++) { if (C.camp[a] !== CAMP.UNIT && C.camp[a] !== CAMP.POLICE || C.st[a] === OFF || L.includes(a) || this.trio.some(q => q.L.includes(a))) continue; const d = dist2(C.px(a), C.pz(a), p.x, p.z); if (d < bd) { bd = d; b = a; } } if (b >= 0) L.push(b); } if (L.length < 2) return null;
    const s = Math.sin(p.yaw), c = Math.cos(p.yaw), q = { p, L, O:[], k:'come', t:0, vx:0, vz:0, tt:0, lane:null, say:0, end:false, plain:!!two }; p.state = 'sit'; p.v = 0; p.act('cuffed', { fade:.3 }); p.brain = () => {}; L.forEach((a, i) => { const e = i ? -.62 : .62; C.flow.send(a, p.x+c*e, p.z-s*e, p.yaw, MV.line+1, 20, 1); }); this.trio.push(q); return q;
  }
  /** the patrol car to go to */
  carTo(x, z) { let b = null, bd = 1e9; for (const L of [this.r.edge.cars, this.r.course.cars]) for (const c of L) { if (c.type !== 'police' || c.gone) continue; const d = dist2(c.x, c.z, x, z); if (d < bd) { bd = d; b = c; } } return b; }
  walk(dt) {
    const g = this.g, C = this.r.crowd, P = g.people; for (let i = this.trio.length-1; i >= 0; i--) { const q = this.trio[i], p = q.p; q.t += dt; if (q.end || p.gone || p.state !== 'sit') { this.free(q); this.trio.splice(i, 1); continue; }
      if (q.k === 'come') { if (q.L.every(a => dist2(C.px(a), C.pz(a), p.x, p.z) < 1.3) || q.t > 26) { q.k = 'go'; q.t = 0; q.car = this.carTo(p.x, p.z); if (!q.car) { q.end = true; continue; } const yaw = q.yaw = p.yaw; q.O = q.L.map((a, i) => { const o = C.up[a] ? C.full.find(f => f.crowd === a) : C.raise(a); C.leave(o); o.state = 'sit'; o.keep = true; o.brain = () => {}; o.wear = q.plain ? [['police_cap','head']] : (KIT[this.kit[a]] || []).filter(w => w[1] === 'head'); o.act(i ? 'escort_r' : 'escort_l', { fade:.3 }); o.yaw = yaw; return o; }); p.act('cuffed_walk', { fade:.35 }); q.lane = { soft:true, mood:1, gone:false, v:{ x:p.x, z:p.z, vx:0, vz:0, fx:0, fz:1, vlong:0, model:{ len:1, wid:1.5 } } }; this.r.cars.guests.push(q.lane); } continue; }
      if (q.k === 'go') { const c = q.car, s = Math.sin(c.yaw), o = Math.cos(c.yaw), dx = c.x+o*1.75-s*.6-p.x, dz = c.z-s*1.75-o*.6-p.z, d = Math.hypot(dx, dz); if ((q.tt -= dt) <= 0) { q.tt = .3; if (C.flow.probe(p.x, p.z, dx/d*LEAD, dz/d*LEAD)) { q.vx = C.flow.vx; q.vz = C.flow.vz; } else { q.vx = dx/d*LEAD; q.vz = dz/d*LEAD; } } const k = Math.min(1, q.t*1.6); q.sx = damp(q.sx || 0, q.vx*k, 4, dt); q.sz = damp(q.sz || 0, q.vz*k, 4, dt); p.x += q.sx*dt; p.z += q.sz*dt; p.y = damp(p.y, C.level(p.x, p.z), 8, dt); p.yaw = dampAngle(p.yaw, Math.atan2(q.sx, q.sz), 4, dt); const S = Math.sin(p.yaw), K = Math.cos(p.yaw); q.O.forEach((f, i) => { if (f.gone) return; const e = i ? -.47 : .47; f.x = p.x+K*e-S*.06; f.z = p.z-S*e-K*.06; f.y = p.y; f.yaw = p.yaw; }); const v = q.lane.v; v.x = p.x; v.z = p.z; v.vx = q.sx; v.vz = q.sz; v.vlong = LEAD; v.fx = S; v.fz = K;
        if (q.t > q.say && p.d2 < 18*18) { q.say = q.t+3+rnd()*3; const w = C.full.find(f => f.camp < 2 && f.say < P.time && dist2(f.x, f.z, p.x, p.z) < 49); w?.speak(say(LED)); } if (q.t > 150) { q.end = true; continue; } if (d < .5) { q.k = 'in'; q.t = 0; c.doorT[0] = 1; p.act('cuffed', { fade:.3 }); q.lane.gone = true; for (const f of q.O) f.act('idle_neutral_1', { fade:.4 }); } continue; }
      if (q.t > 1.1 && !p.hid) { p.hid = true; q.car.doorT[0] = 0; this.g.people.remove(p); q.end = true; } }
  }
  /** the officers go back to where they belong */
  free(q) { const C = this.r.crowd; if (q.lane) q.lane.gone = true; q.O.forEach((o, i) => { const a = q.L[i]; if (o.gone || !this.r.on) return; if (o.state === 'sit') { const x = o.x, z = o.z, yaw = o.yaw; this.g.people.remove(o); C.back(a, x, z); C.F[a*FS+3] = yaw; } }); if (!q.O.length) for (const a of q.L) { C.busy[a] = 0; C.flow.home(a); } if (!q.p.gone && q.p.state === 'sit') { q.p.brain = null; q.p.keep = false; q.p.state = 'walk'; q.p.act(null); } }
  // ------------------------------------------------------------------ voice and noise
  /** an order through the megaphone; heard in the whole street, read by those who are close */
  order(k, x, z) {
    const g = this.g, T = this.r.crowd.t; if (T < this.ot) return false; const L = ORDERS[k], i = Math.min(L.length-1, k === 'road' || k === 'water' ? (this.st['o'+k] = (this.st['o'+k] ?? -1)+1)%L.length : Math.floor(rnd()*L.length)), q = L[i], c = g.R.cam.position, y = this.r.crowd.level(x, z)+1.8, ms = 1500+q[0].length*70; this.ot = T+ms/1000*.8; g.emit('orders', { x, y, z, text:q[0], k }); if (dist2(c.x, c.z, x, z) < 120*120) { g.hud?.subtitle(t({ he:'משטרה', en:'Police' }), q[lang() === 'en' ? 1 : 0], ms); if (!g.sound.crowd) g.scape?.announce(q[0], 'm', clamp(1.1-Math.sqrt(dist2(c.x, c.z, x, z))/130)); } return true;
  }
  /** the answer of those who stand close */
  answer() { const g = this.g, C = this.r.crowd, L = C.full.filter(p => p.side < 2 && p.say < g.people.time); if (L.length) L[Math.floor(rnd()*L.length)].speak(say(RETORT)); }
  /** a stun grenade flies from an officer to x, z: flash, bang, smoke, and everybody runs */
  stun(a, x, z) {
    const C = this.r.crowd, X = C.px(a), Z = C.pz(a), y = C.F[a*FS+1]+1.75, d = Math.hypot(x-X, z-Z) || 1, T = .7+d*.055, p = C.up[a] ? C.full.find(q => q.crowd === a) : null; if (p) { p.busy = this.g.people.time+1; p.yaw = Math.atan2(x-X, z-Z); p.gesture('throw_grenade', { mask:'upper' }); } this.fly.push({ x:X, y, z:Z, vx:(x-X)/T, vy:(C.level(x, z)-y)/T+4.9*T, vz:(z-Z)/T, t:p ? -.5 : 0, T, b:0 });
  }
  grenades(dt) {
    const g = this.g, L = this.fly, f = this.flash; if (f?.visible) { f.k += dt; const s = 1-f.k/.22; if (s <= 0) f.visible = false; else { f.scale.setScalar(9+f.k*40); f.material.opacity = s*s; f.quaternion.copy(g.R.cam.quaternion); } } for (let i = L.length-1; i >= 0; i--) { const q = L[i]; q.t += dt; if (q.t < 0) continue; q.vy -= 9.8*dt; q.x += q.vx*dt; q.y += q.vy*dt; q.z += q.vz*dt; const y = this.r.crowd.level(q.x, q.z)+.05; if (q.y < y) { q.y = y; q.vy = Math.abs(q.vy)*.32; q.vx *= .45; q.vz *= .45; if (!q.b++) g.sound.event?.('coins', { x:q.x, y:q.y, z:q.z, k:.3 }); } UPQ.setFromAxisAngle(THREE.Object3D.DEFAULT_UP, q.t*9); g.things?.put('can', q.x, q.y, q.z, UPQ, 1); if (q.t > q.T+.55) { L.splice(i, 1); this.boom(q.x, q.y, q.z); } }
  }
  boom(x, y, z) {
    const g = this.g, C = this.r.crowd, c = g.R.cam.position, d = Math.hypot(c.x-x, c.z-z); if (!this.flash) { const v = document.createElement('canvas'); v.width = v.height = 64; const q = v.getContext('2d'), G = q.createRadialGradient(32, 32, 1, 32, 32, 32); G.addColorStop(0, '#fff'); G.addColorStop(.25, 'rgba(255,250,235,.7)'); G.addColorStop(1, 'rgba(255,240,210,0)'); q.fillStyle = G; q.fillRect(0, 0, 64, 64); this.flash = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map:new THREE.CanvasTexture(v), transparent:true, depthWrite:false, depthTest:false, blending:THREE.AdditiveBlending, color:new THREE.Color(5, 4.8, 4.4) })); this.flash.renderOrder = 33; g.R.scene.add(this.flash); }
    this.flash.visible = true; this.flash.k = 0; this.flash.position.set(x, y+.6, z); g.particles?.emit('spark', x, y+.2, z, 16, [0, 2.5, 0], 6); g.particles?.emit('smoke', x, y+.3, z, 12, [0, .6, 0], 2.2, { size:1.5, life:1.8 }); g.rig.kick(clamp(1.1-d/28)*.7); g.emit('stun', { x, y, z }); if (!g.sound.crowd) g.sound.play('explosion', { x, y, z, vol:.7, ref:14, rate:1.5 }); C.scare(x, z, 24, .95); C.flow.avoid(x, z, 6, 14);
  }
  // ------------------------------------------------------------------ one frame
  update(dt) {
    const T = this.r.crowd.t; this.walk(dt); this.grenades(dt); this.jailed(dt); if (this.lvl && T > this.cool && !this.jail) { this.lvl = 0; this.hit = 0; } if ((this.tk -= dt) > 0) return; const h = .1-this.tk; this.tk = .1; this.squads(h);
  }
  clear() { for (const q of this.trio) { for (const o of q.O) if (!o.gone) this.g.people.remove(o); if (!q.p.gone) this.g.people.remove(q.p); } this.reset(); if (this.veil) this.veil.style.opacity = 0; }
}
