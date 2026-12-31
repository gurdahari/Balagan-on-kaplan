// What a gun does to a street: who notices it in the hand, who shouts, where people run, how the traffic stands or turns away, how shops let their shutters down, how soldiers on leave and guards call out and take cover. Numbers and words are in data/alarm.js. The police are called through heat.js.
import { THREE, std } from '../render/shared.js';
import { clamp, damp, dampAngle, dist2 } from '../core/util.js';
import { FRONT } from '../world/rooms/plan.js';
import { GR } from '../phys/world.js';
import { goTo } from './brains.js';
import { tr } from './status.js';
import { DEED, NOTE } from '../../data/law.js';
import { KEYS } from '../../data/weapons.js';
import { FEAR, CRY, GUARDS } from '../../data/alarm.js';
const R = Math.random, any = L => L[R()*L.length|0], N = 26, M4 = new THREE.Matrix4(), QT = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), V = new THREE.Vector3(), S = new THREE.Vector3();
export class Alarm {
  constructor(C) { this.C = C; const g = this.g = C.g; this.t = 0; this.cry = 0; this.x = this.z = 0; this.last = -999; this.role = -999; this.roll = []; this.links = []; this.stats = { seen:0, cried:0, cover:0, shop:0, fled:0, stood:0 }; g.on('shot', e => this.shot(e)); g.on('spawn', () => this.reset()); }
  reset() { for (const q of this.roll) this.unlock(q); this.roll.length = 0; for (const l of this.links) l.go = l.open.some(Boolean); this.links.length = 0; this.last = -999; }
  /** may somebody be frightened by it? police, people of a scene and the crowd of a rally have their own rules */
  open(p) { return p.alive && !p.rag && !p.frozen && !p.gone && !p.duty && !p.squad && !p.mission && !p.inCar && p.crowd === undefined && !p.foe && !p.scare && !/^(scene|mission)$/.test(p.own || '') && !/^(down|up|help|sore|scene|carried)$/.test(p.state); }
  /** a real gun in the player's hand, out in the street */
  get bare() { const g = this.g, w = this.C.arms.cur; return !!w?.D.gun && !w.D.look && !g.player.car && g.player.alive && !g.rooms?.at && !g.inside?.zone?.indoor; }
  guard(p) { return /^soldier|^guard/.test(p.kind || '') || p.life?.tags === 'guard'; }
  /** does somebody at x, z (hand at height h) stand in the open for p? */
  sees(p, x, y, z, d) { const y0 = (p.y ?? y)+1.55, dy = y+1.2-y0, l = Math.hypot(d, dy) || 1; return this.g.phys.cast(p.x, y0, p.z, (x-p.x)/l, dy/l, (z-p.z)/l, l-.35, GR.ray) >= l-.45; }
  // ------------------------------------------------------------------ a gun in the hand
  /** the player walks with a gun: one after the other they see it, those who look his way first */
  notice(dt) {
    const g = this.g, P = g.player; if (g.time-this.last < 20) for (const p of g.people.near) if (!p.home && !(p.sawGun > g.time) && this.open(p) && Math.hypot(p.x-this.x, p.z-this.z) < 60) { p.sawGun = g.time+FEAR.forget; this.run(p, this.x, this.z, 9+R()*6); } if (!this.bare) { const w = this.C.arms.cur, H = g.rooms?.at?.home; if (H && w?.D.gun && !w.D.look && P.alive) { H.alarm(P.x, P.y, P.z); g.heat.glimpse(); } return; } const up = this.C.guns.on, r = up ? FEAR.aim : FEAR.see, T = g.time;
    for (const p of g.people.near) { if (p.sawGun > T || !this.open(p)) continue; const dx = P.x-p.x, dz = P.z-p.z, d = Math.hypot(dx, dz); if (d > r || Math.abs((p.y ?? P.y)-P.y) > 5) continue; const f = (Math.sin(p.yaw)*dx+Math.cos(p.yaw)*dz)/(d || 1); if (f < (d < 3 ? -1 : d < 8 ? -.5 : -.1)) continue; const k = clamp(1-d/r); if (R() > dt*(FEAR.rate[1]+(FEAR.rate[0]-FEAR.rate[1])*k*k)*(up ? 1.8 : 1)) continue; if (!this.sees(p, P.x, P.y, P.z, d)) continue; this.fright(p, P.x, P.z, d, 'gun'); }
  }
  /** one person has understood it: shouts, freezes for a moment, backs away, films from far, runs */
  fright(p, x, z, d, why) {
    const g = this.g, T = g.time; p.sawGun = T+FEAR.forget; if (why !== 'shot') g.heat.glimpse(); this.stats.seen++; p.lookAt(x, (p.y ?? 0)+1.3, z, 3); if (this.guard(p)) { this.stand(p, x, z); return; }
    if (T > this.cry && R() < .55+p.temper*.3) { this.cry = T+1.5+R()*1.6; this.stats.cried++; this.C.tell(p, tr(any(CRY[why === 'shot' ? 'shot' : 'gun'])), true); this.word(p, x, z); }
    if (why === 'gun' && p.state !== 'sit' && !p.own) { if (d > 13 && p.curious > .8 && p.courage > .35) { g.people.stop(p, 5, x, z); p.hold('film', 'upper'); p.armsEnd = g.people.time+4.6; g.after(4.8, () => this.run(p, x, z)); return; } if (d < 12 && p.courage > .5) { this.back(p, x, z); return; } if (R() < .5) { g.people.stop(p, 1.2, x, z); p.gesture(R() < .5 ? 'hands_mouth' : 'hit_react', { w:.7 }); g.after(.35+R()*.6, () => this.run(p, x, z)); return; } } this.run(p, x, z);
  }
  /** those who hear the shout turn round and see it, too */
  word(p, x, z) { const g = this.g; for (const q of g.people.near) { if (q === p || q.sawGun > g.time || !this.open(q)) continue; const d = Math.hypot(q.x-p.x, q.z-p.z); if (d > FEAR.word) continue; q.sawGun = g.time+FEAR.forget; q.lookAt(x, (q.y ?? 0)+1.2, z, 2); g.after(.25+d*.03+R()*.5, () => { if (this.open(q)) { q.sawGun = 0; this.fright(q, x, z, Math.hypot(q.x-x, q.z-z), 'word'); } }); } }
  run(p, x, z, s = 13+R()*11) { if (!this.open(p)) return; this.stats.fled++; const g = this.g; if (p.brain && p.own === 'life') { p.brain = null; p.own = null; p.fixed = false; } p.mood = 1; const W = this.ways(x, z), co = p.co; g.people.flee(p, W, s); if (co?.m) { co.turn.clear(); for (const q of co.m) this.turn(q, W); } else this.turn(p, W); }
  /** the way out: for every corner of the pavements round x, z the metres on foot until it is safe, close to the danger a metre counts more. Whoever runs follows it (people.js, next), so nobody runs in circles. Reckoned once for a place, not per person */
  ways(x, z) {
    const W = this.way, T = this.g.time; if (W && T-W.t < 30 && Math.hypot(W.x-x, W.z-z) < 9) return W; const G = this.g.graph, N = G.pn, out = new Map(), r = FEAR.safe, B = [[]]; for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) for (const n of G.pcell.get(G.key(x+i*32, z+j*32)) || []) { const d = Math.hypot(N[n].x-x, N[n].z-z); if (d >= r && d < r+40) { out.set(n, 0); B[0].push(n); } else if (d < r) for (const e of N[n].e) if (!out.has(e.to) && Math.hypot(N[e.to].x-x, N[e.to].z-z) >= r) { out.set(e.to, 0); B[0].push(e.to); } }
    for (let c = 0; c < B.length; c++) if (B[c]) for (const n of B[c]) { const a = out.get(n), p = N[n]; if (a < c) continue; for (const e of p.e) { const q = N[e.to]; if (Math.hypot(q.x-x, q.z-z) >= r) continue; const dx = q.x-p.x, dz = q.z-p.z, l = Math.hypot(dx, dz) || .01, k = clamp(((x-p.x)*dx+(z-p.z)*dz)/(l*l)), m = Math.hypot(p.x+dx*k-x, p.z+dz*k-z), v = a+l*(m < 8 ? 8 : m < 18 ? 3 : 1); if (v < (out.get(e.to) ?? 1e9)-.01) { out.set(e.to, v); (B[v|0] ||= []).push(e.to); } } }
    return this.way = { x, z, t:T, out };
  }
  /** whoever was on his way towards it turns round at once, not only at the next corner. A long edge leaves the danger behind before it ends */
  turn(p, W) { const E = p.edge; if (!E || p.state !== 'flee') return; const s = clamp((p.x-E.x)*E.dx+(p.z-E.z)*E.dz, 0, E.len), q = (W.x-E.x)*E.dx+(W.z-E.z)*E.dz, h = Math.abs((W.x-E.x)*E.nx+(W.z-E.z)*E.nz), on = h < 14, half = Math.sqrt(Math.max(0, FEAR.safe**2-h*h)), past = Math.abs(q-s)*8+60, a = (q-half > 0 ? Math.max(0, s-q+half) : s+(W.out.get(E.a) ?? 0))+(on && q < s && q > -3 ? past : 0), b = (q+half < E.len ? Math.max(0, q+half-s) : E.len-s+(W.out.get(E.b) ?? 0))+(on && q >= s && q < E.len+3 ? past : 0); if (a+2 < b) p.edge = this.g.people.edge(E.b, E.a, E.src.to === E.b ? { ...E.src, to:E.a } : E.src); p.nxE = null; p.go = false; }
  /** somebody comes near who is running from it already (town.js): he knows the ways out, too */
  join(p) { if (this.g.time-this.last > 25 || Math.hypot(p.x-this.x, p.z-this.z) > FEAR.safe) return; p.sawGun = this.g.time+FEAR.forget; this.turn(p, p.from = this.ways(this.x, this.z)); }
  /** nobody new appears where somebody has just shot */
  shut(x, z) { return this.g.time-this.last < 25 && (x-this.x)**2+(z-this.z)**2 < FEAR.safe**2; }
  /** goes backwards with the eyes on the gun, then turns and runs */
  back(p, x, z) { const g = this.g; if (p.brain && p.own !== 'life') { this.run(p, x, z); return; } const t1 = g.time+1.1+R()*1.1, own = p.scare = { k:'back' }; p.state = 'scene'; p.own = 'scene'; p.fixed = false; p.hold(null); p.act('walk_back', { fade:.15 }); p.anim().layer('arms', 'hands_up', { mask:'arms', once:false, fade:.2 }); p.brain = (_, dt) => { const a = Math.atan2(x-p.x, z-p.z); p.yaw = dampAngle(p.yaw, a, 9, dt); p.v = 1.1; this.C.slide(p, -Math.sin(a)*1.1, -Math.cos(a)*1.1, dt); if (g.time > t1) { p.anim().layer('arms', null, { fade:.2 }); this.free(p, own); this.run(p, x, z); } }; }
  free(p, own) { if (p.scare !== own) return; p.scare = null; p.brain = null; p.own = null; p.keep = false; if (!p.gone && p.state === 'scene') { p.state = 'walk'; p.edge = null; p.act(null); } }
  // ------------------------------------------------------------------ a shot
  shot(e) {
    const g = this.g, T = g.time; this.x = e.x; this.z = e.z; this.last = T; if (!e.p && g.rally?.on && g.rally.crowd.inside(e.x, e.z, FEAR.rally[0])) this.evening(true); if (T < this.role+1.3) return; this.role = T; const by = e.p, Y = by ? by.y ?? 0 : g.player.pos.y; this.doors(e.x, e.z); this.traffic(e.x, e.z); g.town?.stim('gun', e.x, e.z, FEAR.shot);
    for (const p of [...g.people.list]) { if (p === by || !this.open(p)) continue; const d = Math.hypot(p.x-e.x, p.z-e.z); if (d > FEAR.shot || Math.abs((p.y ?? Y)-Y) > 9) continue; if (p.sawGun > T && p.state === 'flee') { p.until = Math.max(p.until, g.people.time+10); continue; } p.sawGun = T+FEAR.forget; g.after(.05+d*.006+R()*.45, () => { if (this.open(p)) this.away(p, e.x, e.z, d); }); }
  }
  away(p, x, z, d) {
    const g = this.g; if (p.home) { /* whoever is in a shop stays in there, unless the shot was in there, too */ if (p.home.R && p.home.R === g.rooms?.at) this.run(p, x, z); else { p.lookAt(x, (p.y ?? 0)+1.2, z, 5); if (p.state === 'stay' && !p.job && R() < .7) p.act('cower', { fade:.2 }); } return; }
    this.stats.seen++; if (this.guard(p)) { this.stand(p, x, z); return; } if (g.time > this.cry && R() < .5) { this.cry = g.time+1.1+R()*1.4; this.stats.cried++; this.C.tell(p, tr(any(CRY.shot)), true); } const near = p.d2 < 80*80 && p.state !== 'sit' && !p.co;
    if (near && R() < FEAR.shop && this.into(p, x, z)) return; if (near && d > 4 && R() < FEAR.cover && this.hide(p, x, z)) return; this.run(p, x, z, 16+R()*12);
  }
  /** behind a parked car, on the side away from the shot */
  hide(p, x, z, f) {
    const g = this.g; let b = null, bd = FEAR.reach[0]; g.cars.nearParked(p.x, p.z, FEAR.reach[0]+2, c => { if ((c.shield || 0) > g.time || c.fire) return; const m = g.look.model(c.type), dx = c.x-x, dz = c.z-z, l = Math.hypot(dx, dz); if (l < 5) return; const ux = dx/l, uz = dz/l, s = Math.sin(c.yaw), k = Math.cos(c.yaw), side = Math.abs(ux*k-uz*s) > .45, q = side ? Math.sign(ux*k-uz*s)*(m.wid/2+.5) : 0, r = side ? (c.id%3-1)*.9 : Math.sign(ux*s+uz*k)*(m.len/2+.5), X = c.x+k*q+s*r, Z = c.z-s*q+k*r, D = Math.hypot(X-p.x, Z-p.z); if (D < bd && Math.hypot(X-x, Z-z) > 4) { bd = D; b = { c, X, Z }; } }); if (!b) return false; b.c.shield = g.time+12; this.stats.cover++;
    this.take(p, b.X, b.Z, x, z, f || 'cover_low', () => { this.free(p, p.scare); if (!f && R() < .3 && g.time-this.last > 6) { this.C.tell(p, tr(any(CRY.after))); } this.run(p, this.x || x, this.z || z, 10+R()*8); }); return true;
  }
  /** runs to a place, stays there low, then `end` */
  take(p, X, Z, x, z, clip, end, stay = FEAR.stay) {
    const g = this.g, own = p.scare = { k:'run', t:0, s:stay[0]+R()*(stay[1]-stay[0]) }; if (p.brain && p.own === 'life') p.fixed = false; if (p.spot) { p.spot.occ--; p.spot = null; } p.group = null; p.act(null); p.hold(null); p.state = 'scene'; p.own = 'scene'; p.keep = true; p.brain = (_, dt) => { own.t += dt; if (p.scare !== own) return; if (own.k === 'run') { if (goTo(this.C, p, X, Z, 4.7, dt, .45) || own.t > 5) { own.k = 'low'; own.t = 0; p.v = 0; p.act(clip, { fade:.2 }); } return; } p.v = damp(p.v, 0, 14, dt); p.yaw = dampAngle(p.yaw, Math.atan2(x-p.x, z-p.z), 8, dt); if (own.f && !own.f(dt)) return; if (own.t > own.s && g.time-this.last > 5 && !this.armed(16, p)) end(); };  return own;
  }
  /** is the player still there with the gun? */
  armed(r, p) { const P = this.g.player, w = this.C.arms.cur; return !!w?.D.gun && !w.D.look && !P.car && P.alive && Math.hypot(P.x-p.x, P.z-p.z) < r; }
  // ------------------------------------------------------------------ shops
  /** the open fronts round the shot; their shutters come down one after the other */
  doors(x, z) {
    const g = this.g, P = g.rooms?.plan, T = g.time; for (const q of this.roll) if (!q.up) q.till = Math.max(q.till, T+FEAR.shutter[1]*(.8+R()*.4)); if (!P || this.doorT > T) return; this.doorT = T+7; const L = []; P.near(x, z, FEAR.shutter[0], (e, d2) => { if (e.mall || e.lobby || e.scare || !g.rooms.opens(e.kind, e)) return; for (const G of e.gates) { const F = FRONT[G.o.name]; if (F?.panes) L.push({ e, G, F, d:Math.sqrt(d2) }); } }); L.sort((a, b) => a.d-b.d);
    for (const q of L.slice(0, N)) { if (this.roll.some(r => r.G === q.G) || this.roll.length >= N || g.rooms.at === q.G.room && q.G.room) continue; let a = 9, b = -9, h = 0; for (const s of q.F.panes) { a = Math.min(a, s[0]); b = Math.max(b, s[2]); h = Math.max(h, s[3]); } const sx = q.G.o.sx, m = (a+b)/2*sx; this.roll.push({ G:q.G, e:q.e, x:q.G.x+m*q.G.nz+q.G.nx*.07, y:q.G.y+h*(q.G.o.sy || 1)+.12, z:q.G.z-m*q.G.nx+q.G.nz*.07, w:(b-a)*sx+.14, h:h*(q.G.o.sy || 1)+.1, yaw:Math.atan2(q.G.nx, q.G.nz), k:0, at:T+2.6+q.d*.05+R()*3.2, till:T+FEAR.shutter[1]*(.8+R()*.4) }); }
  }
  unlock(q) { if (q.e.scare) { q.e.scare = 0; const o = q.G.room; if (o) this.g.rooms.hour(o); } }
  /** into an open shop, before its shutter is down: in he goes, and out again when it is over */
  into(p, x, z) {
    const g = this.g; let b = null, bd = FEAR.reach[1]; for (const q of this.roll) { if (q.k > .35 || q.up) continue; const G = q.G, D = Math.hypot(G.x-p.x, G.z-p.z), s = Math.hypot(G.x-x, G.z-z); if (D < bd && s > 3 && (s > 9 || D < 4)) { bd = D; b = q; } } if (!b) return false; this.stats.shop++; const G = b.G, X = G.x+G.nx*.35, Z = G.z+G.nz*.35, own = p.scare = { k:'in', t:0 }; if (p.spot) { p.spot.occ--; p.spot = null; } p.group = null; p.act(null); p.hold(null); p.state = 'scene'; p.own = 'scene'; p.keep = true; b.wait = (b.wait || 0)+1; const done = () => { b.wait--; };
    p.brain = (_, dt) => { own.t += dt; if (own.t > 6) { done(); this.free(p, own); this.run(p, x, z); return; } if (goTo(this.C, p, X, Z, 4.6, dt, .4)) { done(); const o = G.room; if (o?.up && o.home && !o.home.shut) { this.free(p, own); o.home.take(p); p.todo = 3; p.paid = true; if (!o.home.go(p)) o.home.drop(p, true); return; } b.n = (b.n || 0)+1; g.people.remove(p); } }; return true;
  }
  /** the noise of the slats, only of the three nearest */
  rattle(q, dt) { const P = this.g.player, d = dist2(q.x, q.z, P.x, P.z); if (d > 24*24 || (q.r = (q.r ?? R()*.2)-dt) > 0) return; q.r = .15+R()*.06; const at = { x:q.x, y:q.y-q.h*q.k, z:q.z }; if (q.k >= 1) this.C.play('impact.metal.metal', at, .3); else if ((this.rat = (this.rat || 0)+1)%3 === 0 || d < 100) this.C.play('impact.metal', at, .05, { rate:.8+R()*.3 }); }
  /** those who hid in there come out again */
  out(q) { const g = this.g, G = q.G; for (let i = 0; i < Math.min(3, q.n); i++) { const av = g.people.pick(); if (!av) return; const p = g.people.add(av, { state:'walk' }), w = (i-1)*.7; p.x = G.x+G.nx*(.6+i*.3)+G.nz*w; p.z = G.z+G.nz*(.6+i*.3)-G.nx*w; p.y = g.phys.floor(p.x, p.z, G.y+1, 2.5) ?? G.y; p.yaw = Math.atan2(G.nx, G.nz); p.edge = null; g.people.attach(p); if (!i) this.C.tell(p, tr(any(CRY.after))); } }
  shutters(dt) {
    const g = this.g, T = g.time, L = this.roll; if (!L.length && !this.mesh?.count) return; for (let i = L.length-1; i >= 0; i--) { const q = L[i]; if (!q.up && T > q.at && q.k < 1 && !(q.wait > 0 && q.k > .3 && T < q.at+6)) { if (!q.k) { q.e.scare = 1e9; if (q.G.room && g.rooms.at !== q.G.room) g.rooms.hour(q.G.room); if (R() < .3) { const k = q.G.room?.keeper; if (k?.alive && k.d2 < 900) this.C.tell(k, tr(any(CRY.shop)), true); } } q.k = Math.min(1, q.k+dt/2.2); this.rattle(q, dt); } if (T > q.till && !q.up && !this.armed(30, q)) { q.up = true; this.unlock(q); if (q.n) g.after(2.6, () => this.out(q)); } if (q.up) { this.rattle(q, dt); q.k -= dt/3.4; if (q.k <= 0) L.splice(i, 1); } }
    let o = this.mesh; if (!o) { const c = document.createElement('canvas'); c.width = 8; c.height = 128; const k = c.getContext('2d'); for (let i = 0; i < 16; i++) { const G = k.createLinearGradient(0, i*8, 0, i*8+8); G.addColorStop(0, '#5d6266'); G.addColorStop(.35, '#b9bec2'); G.addColorStop(.8, '#8f9498'); G.addColorStop(1, '#4a4e52'); k.fillStyle = G; k.fillRect(0, i*8, 8, 8); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 1.6); o = this.mesh = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).translate(0, -.5, 0), std({ map:t, roughness:.55, metalness:.25, side:THREE.DoubleSide }, { key:'shutter' }), N); o.frustumCulled = false; g.R.scene.add(o); }
    let n = 0; for (const q of L) { if (q.k <= 0) continue; QT.setFromAxisAngle(UP, q.yaw); M4.compose(V.set(q.x, q.y, q.z), QT, S.set(q.w, q.h*q.k, 1)); o.setMatrixAt(n++, M4); } o.count = n; o.visible = n > 0; o.instanceMatrix.needsUpdate = true;
  }
  // ------------------------------------------------------------------ traffic
  /** those who come towards it stand, those behind them choose another way, those who are past it drive on */
  traffic(x, z) {
    const g = this.g, K = g.cars, G = g.graph, T = g.time, r = FEAR.road[0]; this.roadT = T+FEAR.road[1]; if (!g.rally?.on) for (const l of G.near(x, z, r)) { if (!l.go || this.links.includes(l)) continue; const q = G.project(l, x, z); if (q.d > r) continue; l.go = false; this.links.push(l); }
    for (const c of K.traffic) { if (!c.ai || c.gone || c.escort || c.siren) continue; const d = Math.hypot(c.x-x, c.z-z); if (d > 75) continue; if (c.nextLink && !c.nextLink.go && this.links.includes(c.nextLink) && !this.links.includes(c.link)) K.plan(c); const s = Math.sin(c.yaw), k = Math.cos(c.yaw), f = (x-c.x)*s+(z-c.z)*k; if (d < 8 || f < -2) continue; if (Math.abs((x-c.x)*k-(z-c.z)*s) < 16) { c.held = Math.max(c.held || 0, T+5+R()*8+(d > 25 ? 5 : 0)); this.stats.stood++; } }
  }
  /** the engine of a car burns: whoever sits in it gets out and runs */
  leave(c) { const g = this.g, v = c.v, q = c.drv; if (!c.ai || !q?.av || c.out || !v || g.player.car === c) return; const w = v.model.wid/2+1, p = g.people.add(q.av, { state:'watch' }); if (q.k) p.k = q.k; p.x = v.x+v.rx*w-v.fx*.3; p.z = v.z+v.rz*w-v.fz*.3; p.y = g.phys.floor(p.x, p.z, v.y+1.5, 4) ?? v.y; p.yaw = Math.atan2(v.rx, v.rz); p.until = g.people.time+2; c.drv = null; c.doorT[0] = 1; g.after(.35, () => this.run(p, c.x, c.z, 14)); }
  // ------------------------------------------------------------------ soldiers on leave, guards
  /** calls out, runs behind a car, aims and waits. He never shoots: there are people in the street */
  stand(p, x, z) {
    const g = this.g, C = this.C, P = g.player; if (p.home) { this.C.tell(p, tr(any(GUARDS.stop)), true); return; } C.tell(p, tr(any(GUARDS.stop)), true); const go = this.hide(p, x, z, 'cover_low') || (this.take(p, p.x-(x-p.x)*.15, p.z-(z-p.z)*.15, x, z, 'crouch_idle', () => {}), true), own = p.scare; if (!go || !own) return; own.s = 9; own.gone = 0; own.said = 0; const w = C.arms.thing('pistol'), end = () => { C.guns.lower(C.of(p)); C.arms.hold(p, null); this.free(p, own); }; own.end = end;
    own.f = dt => { const f = C.of(p), d = Math.hypot(P.x-p.x, P.z-p.z), on = this.armed(45, p) && this.sees(p, P.x, P.y, P.z, d); if (f.item !== w && !own.hid) { C.arms.hold(p, w); C.tell(p, tr(any(GUARDS.cover)), true); } if (on) { own.gone = 0; own.t = Math.min(own.t, 6); C.guns.level(f, w, P.x, P.y+1.1, P.z, dt); if (d < 24 && g.time > own.said) { own.said = g.time+7+R()*5; C.tell(p, tr(any(GUARDS.stop)), true); } } else { own.gone += dt; if (own.gone > 1.5 && !own.hid) { own.hid = 1; C.guns.lower(f); C.arms.hold(p, null); C.tell(p, tr(any(d < 20 && P.alive ? GUARDS.well : GUARDS.gone)), true); } } if (own.gone > 7) { end(); g.people.attach(p); } return false; };
    if (!g.heat.level) g.after(1.5+R()*2, () => { if (!p.gone && p.alive && !g.heat.level && this.armed(60, p)) { g.heat.add(DEED.gunout, 'gunout', P.x, P.z); g.hud.toast(tr(NOTE.called), 3500); } });
  }
  // ------------------------------------------------------------------ a rally
  /** thousands of people and a gun. On the way there a warning; close to them it means panic, a silent stage and the patrol unit, and the evening is over */
  rally(dt) {
    const g = this.g, R = g.rally, P = g.player; if (!R?.on || R.fled || !this.bare) { this.eve = 0; return; } const [r, far, s] = FEAR.rally, C = R.crowd; if (!C.inside(P.x, P.z, far)) { this.eve = 0; return; } if (g.time > (this.told || 0)) { this.told = g.time+30; g.hud.toast(tr(NOTE.crowd, { key:KEYS[g.input.device === 'pad' ? 'pad' : 'letters'].holster }), 4500); } if (!C.inside(P.x, P.z, r) || (this.eve = (this.eve || 0)+dt) < s) return; this.evening();
  }
  evening(shot) { const g = this.g, R = g.rally, P = g.player, H = g.heat; if (R.flee(P.x, P.z)) { H.add(Math.max(0, 52-H.wanted), 'crowd', P.x, P.z); if (R.crowd.inside(P.x, P.z, 6)) R.cops.guilty(3, 'weapon', P.x, P.z); } if (shot) g.after(.45, () => g.police.floor('crowd')); }
  /** the first time the gun stays where it is: a slip of the finger must not end an evening of thousands */
  hush(w) { const g = this.g, R = g.rally, P = g.player; if (!w.D.gun || w.D.look || !R?.on || R.fled || P.car || g.time < (this.sure || 0) || !R.crowd.inside(P.x, P.z, FEAR.rally[0])) return false; this.sure = g.time+5; g.hud.toast(tr(NOTE.sure), 4500); return true; }
  // ------------------------------------------------------------------ frame by frame
  update(dt) {
    if (dt <= 0) return; if ((this.t -= dt) <= 0) { this.t = .2; this.notice(.2); this.rally(.2); if (this.links.length && this.g.time > this.roadT) { for (const l of this.links) l.go = l.open.some(Boolean); this.links.length = 0; } } this.shutters(dt);
  }
}
