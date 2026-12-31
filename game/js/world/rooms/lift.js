// Lifts, turnstiles and guards in houses where people work. The floors above exist only while somebody is there: the doors close, the cabin hums, the floor is built, player and camera are moved
// into the same place of the same cabin there, the doors open. No black screen. What is on a floor comes from firms.js, the layout from kinds_desk.js.
import { THREE } from '../../render/shared.js';
import { lang } from '../../core/i18n.js';
import { into, out } from './plan.js';
import { work } from './firms.js';
import { CAB } from './kit_desk.js';
import { GATE, RECEPTION, RIDE } from '../../../data/desk.js';
import { dampAngle } from '../../core/util.js';
const any = L => L[Math.random()*L.length|0], tr = o => o[lang() === 'en' ? 'en' : 'he'], T4 = new THREE.Matrix4();
export class Lifts {
  constructor(Q) { this.Q = Q; this.g = Q.g; this.ride = null; this.cards = new Map(); this.floors = new Map(); this.shown = null; }
  // ------------------------------------------------------------------ the number over the doors
  face(n) {
    if (!this.pic) { const c = this.pic = document.createElement('canvas'); c.width = 64; c.height = 32; this.tex = new THREE.CanvasTexture(c); this.tex.colorSpace = THREE.SRGBColorSpace; this.mat = new THREE.MeshBasicMaterial({ map:this.tex, color:new THREE.Color(1.6, 1.6, 1.6) }); this.geo = new THREE.PlaneGeometry(.24, .11); }
    if (this.shown === n) return; this.shown = n; const x = this.pic.getContext('2d'); x.fillStyle = '#120806'; x.fillRect(0, 0, 64, 32); x.fillStyle = '#ff7a3a'; x.font = 'bold 27px monospace'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(n === 0 ? 'L' : String(n), 32, 17); this.tex.needsUpdate = true;
  }
  /** a room with a cabin is there now */
  up(R) {
    const l = R.m.lift; if (!l) return; R.lift = { want:0, until:0, due:0 }; this.face(this.ride ? this.shown : R.n || 0); for (const [q, turn] of [[l.top, 0], [l.in, Math.PI]]) { const o = new THREE.Mesh(this.geo, this.mat); o.matrixAutoUpdate = o.matrixWorldAutoUpdate = false; T4.makeRotationY(turn).setPosition(q[0], q[1], q[2]); o.matrixWorld.multiplyMatrices(R.o.matrixWorld, T4); o.renderOrder = 2; R.o.add(o); (R.signs ||= []).push(o); }
  }
  ding(R, v = .55) { const l = R.m.lift, q = R.at(l.x, -l.front, 2); this.g.sound.play('elevator_ding', { x:q[0], y:q[1], z:q[2], vol:v }); }
  slide(R) { const l = R.m.lift, q = R.at(l.x, -l.front, 1.2); this.g.sound.play('sliding_door', { x:q[0], y:q[1], z:q[2], vol:.4, delay:.1 }); }
  open(R, s = 6) { const L = R.lift, was = L.want; L.due = 0; L.want = 1; L.until = this.g.time+s; if (!was) this.slide(R); }
  /** is this point inside the cabin? 2 = and clear of the doors */
  inside(R, x, y, z) { const l = R.m.lift, a = into(R.p, x, y, z), u = Math.abs(a[0]-l.x), v = a[2]-l.z; return u < CAB.w && v > CAB.z0-CAB.at && v < CAB.F-CAB.at+.05 && Math.abs(a[1]) < 1.2 ? v < CAB.z1-CAB.at-.22 ? 2 : 1 : 0; }
  // ------------------------------------------------------------------ what the player can do
  call(R, quiet) { const L = R.lift, T = this.g.time; if (!L) return; if (!quiet) this.g.sound.play('ui_click', { vol:.4 }); if (this.ride?.R === R) return; if (L.want) { this.open(R); return; } if (!L.due) L.due = T+.9+Math.random()*2.2; }
  /** somebody who waits for the lift (inn = 1) or stands in it (inn = 2) */
  queue(H, p, dt) {
    const R = H.R, L = R.lift, l = R.m.lift, g = this.g, T = g.people.time, d = L && R.doors[l.door]; if (!L) { H.drop(p, true); return; } const a = into(R.p, p.x, R.y, p.z); if (p.inn === 1) { p.yaw = dampAngle(p.yaw, R.yaw+Math.atan2(l.x-a[0], l.z-a[2]), 5, dt); if (L.want && d.ang > .85 && !this.ride) { const n = H.list.filter(q => q.inn === 2 || q.goal === 'cabin').length; if (n < 2 && H.route(p, l.x+(n ? -.42 : .42), l.z-.12)) { p.inn = 0; p.state = 'walk'; p.goal = 'cabin'; L.until = Math.max(L.until, g.time+3); return; } } if (T > p.until) { p.until = T+20; this.call(R, true); } return; }
    p.yaw = dampAngle(p.yaw, R.yaw, 5, dt); if (d.ang < .05 && this.ride?.R !== R) { if (L.at) { if (!this.ride && !this.g.life.reach_.q) this.go(R, any([...work(R.B).floors.map(f => f.n), 0].filter(n => n !== (R.n || 0)))); } else H.drop(p, true); }
  }
  /** people of the house use it too */
  traffic(dt) { for (const R of this.Q.list) { const L = R.lift; if (!L || !R.home || !R.open || (L.next = (L.next ?? 5+Math.random()*9)-dt) > 0) continue; L.next = 13+Math.random()*24; if (this.ride || L.want || L.due || L.at || !this.g.bodies.ready?.length || R.home.list.length > 24) continue; if (R !== this.Q.at && R.e.dist > 14) continue; R.home.come(); L.due = this.g.time+.4; } }
  choose(R) {
    if (this.ride) return; const W = work(R.B), L = []; if (R.n) L.push({ ...GATE.street, run:() => this.go(R, 0) }); for (const f of [...W.floors].reverse()) if (f.n !== R.n) L.push({ he:`${tr({ he:'קומה', en:'Floor' })} ${f.n} · ${(f.board || f.firm)[0]}`, en:`Floor ${f.n} · ${(f.board || f.firm)[1]}`, run:() => this.go(R, f.n) }); L.push({ ...GATE.doors, run:() => this.open(R) }); this.g.life.reach_.ask(GATE.which, L, { s:16 });
  }
  go(R, n) { if (this.ride || !R.lift) return; R.lift.want = 0; R.hold = true; this.slide(R); this.ride = { R, n, t:0, need:2.6+Math.min(5.5, Math.abs(n-(R.n || 0))*.32), e:null, to:null, from:R.n || 0 }; }
  // ------------------------------------------------------------------ every frame
  update(dt) {
    const g = this.g, T = g.time, P = g.player, Q = this.Q; for (const R of Q.list) {
      const L = R.lift; if (!L) continue; const l = R.m.lift, d = R.doors[l.door]; if (L.due && T > L.due) { this.ding(R); this.open(R); }
      const at = R === Q.at ? this.inside(R, P.x, P.y, P.z) : 0; if (L.want) { if (at === 1) L.until = Math.max(L.until, T+1.4); if (R.home) for (const p of R.home.list) if (p.goal === 'cabin') L.until = Math.max(L.until, T+.7); if (T > L.until && !(this.ride?.to === R)) { L.want = 0; this.slide(R); } } L.at = at; const shut = d.ang < .72; if (L.shut !== shut) { L.shut = shut; for (let i = 0; i < 2; i++) R.bolts[l.door+i].setEnabled(shut); }
    }
    this.check(); this.gates(dt); this.traffic(dt); if (this.led) this.lead(); const S = this.ride; if (!S) return; const R = S.R, d = R.doors?.[R.m.lift.door]; if (!R.up || !P.alive) { this.end(); return; } if (S.done) { if ((S.done += dt) > 1.2) this.end(); return; }
    if (!S.e) { if (this.inside(R, P.x, P.y, P.z) < 2 && d.ang > .5) { this.end(); this.open(R, 3); return; } if (d.ang < .03) { S.e = S.n ? this.floor(R.B, S.n) : Q.plan.list.find(e => e.lobby && e.B === R.B); if (!S.e) { this.end(); this.open(R); return; } } return; }
    S.t += dt; const k = Math.min(1, S.t/S.need); this.face(Math.round(S.from+(S.n-S.from)*k)); if (S.t > .4 && !S.said && S.need > 3) { S.said = true; if (Math.random() < .12) { S.need += 3; g.hud.toast(tr(RIDE.stuck), 3000); } }
    if (!S.e.room) { if (S.e.bad) { this.end(); this.open(R); return; } if (Q.job) Q.down(Q.job.R); Q.start(S.e); S.e.room.hold = true; } else if (S.e.room.up && S.t > S.need && !g.life.reach_.q) this.swap(R, S.e.room);
  }
  /** the player is no longer up there (a jump of a mission, a test, the hospital): the house stands again */
  check() { const R = this.Q.at; if (this.hol && (!R || R.B !== this.hol || !R.n) && !this.ride) { this.g.buildings.hollow(this.hol, false); this.g.facades.last = null; this.hol = null; } if (R?.n && !this.hol) this.hol = R.B; }
  end() { const S = this.ride; if (!S) return; S.R.hold = false; if (S.e?.room) S.e.room.hold = false; this.ride = null; }
  /** same place in the other cabin, for the player and the camera */
  swap(A, B) {
    const g = this.g, P = g.player, a = into(A.p, P.x, P.y, P.z), q = out(B.p, a[0]-A.m.lift.x+B.m.lift.x, Math.max(0, a[1]), a[2]-A.m.lift.z+B.m.lift.z), dy = B.p.yaw-A.p.yaw, v = [P.vx, P.vz], rig = g.rig; P.place(q[0], q[2], P.yaw+dy, q[1]+.005); P.vx = v[0]*Math.cos(dy)+v[1]*Math.sin(dy); P.vz = v[1]*Math.cos(dy)-v[0]*Math.sin(dy); rig.yaw += dy; rig.vy = P.y; rig.cut(); this.face(B.n || 0); this.Q.at = B; for (const p of [...(A.home?.list || [])]) if (p.inn === 2 && p.alive && !p.rag) { const b = into(A.p, p.x, A.y, p.z), c = out(B.p, b[0]-A.m.lift.x+B.m.lift.x, 0, b[2]-A.m.lift.z+B.m.lift.z), i = A.home.list.indexOf(p); A.home.list.splice(i, 1); B.home.list.push(p); p.home = B.home; p.brain = B.home.brain; p.x = c[0]; p.y = B.y; p.z = c[2]; p.yaw += dy; B.home.step1(p, 1.4); } if (!B.n || A.B !== B.B) g.buildings.hollow(A.B, false); if (B.n) g.buildings.hollow(B.B, true); g.facades.last = null; this.ride.done = .001; this.ding(B, .7); this.open(B, 7); g.emit('floor', B, B.n || 0);
  }
  /** entry of a floor, like the entries of plan.js; made when somebody goes there */
  floor(B, n) { const k = B.id*100+n; let e = this.floors.get(k); if (e?.B === B) return e; const f = work(B).floors.find(q => q.n === n), p = this.Q.plan.floor(B, n); if (!f || !p) return null; const u = { id:5e6+B.id*64+n, kind:'floor', he:f.firm[0], en:f.firm[1] }; e = { id:u.id, unit:{ u, B, y:p.y, x:p.x, z:p.z }, u, kind:'floor', B, n, work:f, gates:[], x:p.x, z:p.z, room:null, plan:p, dist:99, house:{ done:true } }; p.e = e; if (this.floors.size > 60) this.floors.clear(); this.floors.set(k, e); return e; }
  // ------------------------------------------------------------------ guard and turnstiles
  /** wings of the turnstiles: open for whoever has a card, and for a moment for whoever comes close behind */
  gates(dt) {
    const g = this.g, T = g.time, P = g.player, R = this.Q.at; for (const Q of this.Q.list) { if (!Q.m.lanes) continue; const card = this.cards.get(Q.B.id) > T || !Q.keeper || !Q.keeper.alive; Q.m.lanes.forEach((l, i) => { let w = 0; const near = (x, y, z) => { const a = into(Q.p, x, y, z); return Math.abs(a[0]-l.x) < .45 && Math.abs(a[2]-l.z) < 1.05 ? a[2]-l.z : null; }; if (Q === R) { const v = near(P.x, P.y, P.z); if (v !== null && (card || v < -.1 || l.free > T)) w = 1; } if (!w && Q.home) for (const p of Q.home.list) if (near(p.x, Q.y, p.z) !== null) { w = 1; l.free = T+1.1; break; } l.want = w; const d = Q.doors[l.door], shut = d.ang < .6; if (l.shut !== shut) { l.shut = shut; for (let j = 0; j < 2; j++) Q.bolts[l.door+j].setEnabled(shut); if (!shut) { const q = Q.at(l.x, -l.z, 1); g.sound.play('ui_click', { x:q[0], y:q[1], z:q[2], vol:.5 }); } } }); }
  }
  /** at the desk: who are you, where to */
  gate(R) {
    const g = this.g, A = this.Q.acts, p = R.keeper, P = g.player, W = work(R.B); if (!p || !p.alive || p.rag) { g.hud.toast(tr(GATE.noone)); return; } p.with = g.people.time+14; A.face(p); if (this.cards.get(R.B.id) > g.time) { A.say(p, GATE.again); return; } A.say(p, GATE.hello); const w = GATE.ways, F = W.floors, n = F.length ? any(F).n : 1, bag = A.basket.length > 0 || (P.hero.wear?.length || 0) > 1; const L = Object.entries(w).map(([k, q]) => ({ he:q.he, en:q.en, run:() => {
      if (q.nis) { if (A.poor(R, q.nis)) return; P.money = Math.round((A.cash-q.nis)*100)/100; g.sound.play('coins', { vol:.5 }); } P.hero.an.play('talk_neutral_1', { fade:.2, next:'loco' }); const tried = R.tried = (R.tried || 0)+1, ok = Math.random() < q.p*(q.food && !bag ? .35 : 1)/(tried > 2 ? 2 : 1); p.with = g.people.time+9; g.after(1.3, () => { if (p.gone || !p.alive) return; p.act(ok ? 'g_there' : 'g_what', { once:true, fade:.2 }); A.say(p, (ok ? q.yes : q.no).map(t => t.replace('{n}', n)), 'must'); if (ok) { this.cards.set(R.B.id, g.time+600); g.hud.toast(tr(GATE.pass)+n, 4200); g.sound.play('ui_confirm', { vol:.5 }); } A.event(ok ? 'visit' : 'refuse', R, .12, k); }); } })); g.life.reach_.ask(GATE.ask, L, { s:18, at:p });
  }
  /** at the desk of a firm upstairs: an appointment, a CV, a glass of water */
  reception(R) {
    const g = this.g, A = this.Q.acts, p = R.keeper, X = RECEPTION; if (!p?.alive || p.rag) { g.hud.toast(tr(X.noone)); return; } p.with = g.people.time+14; A.face(p);
    g.life.reach_.ask(X.ask, Object.entries(X.ways).map(([k, q]) => ({ he:q.he, en:q.en, run:() => { g.player.hero.an.play('talk_neutral_1', { fade:.2, next:'loco' }); p.with = g.people.time+9; const ok = Math.random() < q.p; g.after(1.2, () => { if (p.gone || !p.alive || !R.up) return; A.say(p, ok ? q.yes : q.no, 'must'); if (ok && q.hp) g.after(1.6, () => g.inside.take({ how:'drink', hold:'cup', hp:q.hp })); if (ok && q.come) g.after(3, () => this.host(R)); A.event('visit', R, .08, k); }); } })), { s:18, at:p });
  }
  /** somebody gets up from his desk and comes to the visitor */
  host(R) { const L = R.up && R.home ? R.home.list.filter(p => p.job && p !== R.keeper && p.state === 'post' && p.alive && !p.rag) : [], p = L.length && any(L), P = this.g.player; if (!p || this.Q.at !== R) return; const a = into(R.p, P.x, R.y, P.z), b = into(R.p, p.x, R.y, p.z), d = Math.hypot(b[0]-a[0], b[2]-a[2]) || 1; p.act(null); if (p.home.route(p, a[0]+(b[0]-a[0])/d*1.2, a[2]+(b[2]-a[2])/d*1.2)) { p.state = 'walk'; p.goal = 'visit'; } else p.home.idle(p); }
  /** over the gate without a card: the guard is not amused */
  hop(R, s) { const g = this.g, P = g.player, l = R.m.lanes[s.lane], d = R.at(l.x, -(l.z-1.0)), p = R.keeper; l.free = g.time+1.5; P.hero.an.play('vault', { fade:.1, next:'loco' }); g.sound.play('hit_metal_1', { vol:.4 }); P.vx = (d[0]-P.x)*1.6; P.vz = (d[2]-P.z)*1.6; this.Q.acts.event('trespass', R, .25, 'gate', p, ['law']); if (p?.alive && p.home && !p.rag) g.after(.5, () => { if (p.gone) return; this.Q.acts.say(p, GATE.stop, 'loud'); p.home.chase(p, 0); p.out = true; }); }
  /** the guard has got the player: out through the door, not shot */
  thrown(p, R) { const g = this.g, P = g.player, a = into(R.p, P.x, R.y, P.z), L = R.ways?.find(a[0], a[2], R.gate(0), -.5); p.out = false; if (!L) return; this.Q.acts.say(p, GATE.out); P.hero.an.play('stumble', { fade:.1, next:'loco' }); L.push([R.gate(0), 1.5]); this.led = { R, p, L, t:g.time+9 }; g.emit('event', { kind:'thrown_out', x:P.x, z:P.z, k:.3, who:p, to:'player', what:'lobby', tags:['room', 'lobby'], r:8 }); }
  /** the way out with a hand on the shoulder: a belt under the feet, like the moving stairs */
  lead() { const S = this.led, P = this.g.player, q = S.L[0], a = into(S.R.p, P.x, S.R.y, P.z), x = q[0]-a[0], z = q[1]-a[2], d = Math.hypot(x, z); if (!S.R.up || this.g.time > S.t || !P.alive || P.car) { this.led = null; return; } if (d < .3) { S.L.shift(); if (!S.L.length) { this.led = null; P.belt = null; } return; } const c = S.R.p.c, s = S.R.p.s, v = 2.1/d; P.belt = [(x*c+z*s)*v, (z*c-x*s)*v]; P.yaw = Math.atan2(P.belt[0], P.belt[1]); if (!S.p.gone && S.p.alive && !S.p.rag) { S.p.state = 'watch'; S.p.until = this.g.people.time+1.5; S.p.face = [P.x, P.z]; } }
}
