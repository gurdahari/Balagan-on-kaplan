// The Saturday afternoon on Kaplan. From half past two the street is closed and the evening is built: a lorry is unloaded, the stage grows from the floor to the roof, the masts with loudspeakers and screens go up one after the
// other down to Ibn Gabirol, somebody checks the sound, then come barriers, stands and officers, and at six the first people. What stands at the end is the stage of the evening itself: rally.js takes it over as it is.
// Everything follows the clock (k = 0 at SATURDAY.build, 1 at SATURDAY.from): whoever comes at five finds what is there at five. Places, hours and what the crew says: data/setup.js.
import { THREE, Geo } from '../render/shared.js';
import { clamp, damp, dampAngle, dist2, hash, loadPack } from '../core/util.js';
import { lang } from '../core/i18n.js';
import { gear } from '../missions/props.js';
import { Car } from '../actors/cars.js';
import { PLACE, RALLIES, WARM } from '../../data/rally.js';
import { SITE } from '../../data/setup.js';
const rnd = Math.random, any = L => L[Math.floor(rnd()*L.length)], tr = q => q[lang() === 'en' ? 1 : 0], tick = () => new Promise(r => setTimeout(r, 0)), STEEL = [.62,.63,.65], CASE = [.07,.07,.08], RED = [.72,.08,.07], WHITE = [.92,.92,.90];
/** a mesh that can be drawn piece by piece. Points at the same place belong together, so a beam or a loudspeaker always comes as a whole; when(x0, y0, z0, x1, y1, z1) = the hour of a piece on the scale of k */
export class Pieces {
  constructor(mesh, when) {
    const g = this.g = mesh.geometry, P = g.attributes.position.array, I = g.index.array, V = P.length/3, n = I.length/3, U = new Int32Array(V), root = a => { while (U[a] !== a) a = U[a] = U[U[a]]; return a; }, same = new Map(); this.mesh = mesh;
    for (let a = 0; a < V; a++) { const k = (Math.round(P[a*3]*200)*2097152+Math.round(P[a*3+1]*200))*2097152+Math.round(P[a*3+2]*200), b = same.get(k); if (b === undefined) { same.set(k, a); U[a] = a; } else U[a] = b; }
    for (let t = 0; t < n; t++) { const a = root(I[t*3]); U[root(I[t*3+1])] = a; U[root(I[t*3+2])] = a; }
    const no = new Map(), B = [], of = new Int32Array(n); for (let t = 0; t < n; t++) { const r = root(I[t*3]); let c = no.get(r); if (c === undefined) { c = B.length; no.set(r, c); B.push([1e9, 1e9, 1e9, -1e9, -1e9, -1e9, 0]); } of[t] = c; const b = B[c]; b[6]++; for (let j = 0; j < 3; j++) { const v = I[t*3+j]*3; for (let q = 0; q < 3; q++) { const u = P[v+q]; if (u < b[q]) b[q] = u; if (u > b[q+3]) b[q+3] = u; } } }
    const T = B.map(b => when(b[0], b[1], b[2], b[3], b[4], b[5])), O = B.map((_, i) => i).sort((a, b) => T[a]-T[b] || a-b), at = new Int32Array(B.length); let s = 0; this.T = new Float32Array(O.length); this.E = new Int32Array(O.length); O.forEach((c, i) => { at[c] = s; s += B[c][6]*3; this.T[i] = T[c]; this.E[i] = s; });
    const J = new I.constructor(I.length); for (let t = 0; t < n; t++) { const c = of[t], o = at[c]; at[c] += 3; J[o] = I[t*3]; J[o+1] = I[t*3+1]; J[o+2] = I[t*3+2]; } I.set(J); g.index.needsUpdate = true; this.i = -1; this.draw(0);
  }
  /** everything whose hour has come; returns how many pieces are new */
  draw(k) { let a = 0, b = this.T.length; while (a < b) { const m = a+b >> 1; if (this.T[m] <= k) a = m+1; else b = m; } const was = this.i; if (a === was) return 0; this.i = a; const n = a ? this.E[a-1] : 0; this.g.setDrawRange(0, n); this.mesh.visible = n > 0; return was < 0 ? 0 : a-was; }
  whole() { this.g.setDrawRange(0, Infinity); this.mesh.visible = true; }
}
export class Setup {
  constructor(r) { this.r = r; this.g = r.g; this.on = this.busy = false; this.id = 0; this.P = []; this.cars = []; this.k = 0; this.t = 0; }
  floor(x, z) { return this.g.phys.floor(x, z, this.g.city.T(x, z)+1.2, 2) ?? this.g.city.T(x, z)+.02; }
  seen(x, z, r = 95) { return this.r.course.seen(x, z, r); }
  // ------------------------------------------------------------------ the site
  /** the player comes near on a Saturday afternoon: everything is there as it should be at this hour. plan = the row of the diary, with b0 (begin) and a0 (the first people) */
  async begin(plan) {
    const g = this.g, r = this.r; if (this.on || this.busy || r.on || r.busy) return; const id = ++this.id, off = () => { if (id === this.id && !r.on && !r.busy) return false; this.strip(); this.busy = false; return true; }; this.busy = true; this.plan = plan; r.pack ||= await loadPack('assets/event/event.pack.json'); gear(g.bodies); await g.bodies.need(['construction_male_07','police_male_01']).catch(() => {}); await tick(); if (off()) return;
    const era = this.era = plan.era || 2023; r.R = RALLIES[era]; r.closed = new Set(r.kaplan()); r.crowd.raster(); await tick(); if (off()) return; this.T = r.masts(); this.Sp = r.edge.spots(r.crowd); r.led = r.screen(); this.card(0); this.stage = r.rig(); this.stage.power.value = 0; await tick(); if (off()) return; r.towers(this.T, true); this.O = [r.T, r.TS].filter(Boolean); r.T = r.TS = null; for (const o of this.O) o.visible = false;
    // the hour of every beam: the floor first, from left to right, then the four towers and the roof from below, then what hangs in them
    const Q = SITE.at, L = this.stage.levels.flatMap(l => l.G.children), up = []; for (const o of L) o.visible = false; this.S = PLACE.stage; const M = [], main = this.stage.levels[0].G.children.reduce((a, b) => b.geometry.index.count > a.geometry.index.count ? b : a), P0 = main.geometry.attributes.position; for (let i = 0; i < P0.count; i += 7) if (P0.getY(i) > 1.9) up.push(P0.getY(i)); up.sort((a, b) => a-b); const share = y => { let a = 0, b = up.length; while (a < b) { const m = a+b >> 1; if (up[m] < y) a = m+1; else b = m; } return a/Math.max(1, up.length); };
    const sheet = (x0, y0, z0, x1, y1, z1) => { const e = [x1-x0, y1-y0, z1-z0].sort((a, b) => b-a); return e[0]*e[1] > 5; }, frame = (x0, y0, z0, x1, y1, z1) => y1 > 2.2 && sheet(x0, y0, z0, x1, y1, z1) ? Q.cover[0]+(Q.cover[1]-Q.cover[0])*clamp(1-y0/9) /* cloth and roof when the frame stands, from above */ : y1 < 2.15 ? Q.floor[0]+(Q.floor[1]-Q.floor[0])*clamp(((x0+x1)/2+8)/16*.8+clamp(y0/1.7)*.2) : Q.frame[0]+(Q.frame[1]-Q.frame[0])*share(y0);
    for (const o of L) { const m = o.material, n = Object.entries(this.stage.pm || {}).find(q => q[1] === m)?.[0], t = m === r.led.m ? Q.screen : n ? Q[n] ?? Q.cloth : 0, lamp = o.renderOrder === 5 ? Q.glass : !o.castShadow && !t ? Q.lamps : 0; M.push(new Pieces(o, t ? () => t : lamp ? (x0, y0) => lamp+.05*clamp(y0/8) : frame)); await tick(); if (off()) return; }
    const mast = (x, z) => { let b = 0, d = 1e9; this.T.forEach((q, i) => { const e = dist2(q.x, q.z, x, z); if (e < d) { d = e; b = i; } }); return b; }, [ir, sc] = this.O; if (ir) M.push(new Pieces(ir, (a, b, c, d, e, f) => { const i = mast((a+d)/2, (c+f)/2); return this.mt(i)+Q.mast[2]*clamp((b-this.T[i].y)/7.1)*.94; })); if (sc) M.push(new Pieces(sc, (a, b, c, d, e, f) => this.mt(mast((a+d)/2, (c+f)/2))+Q.mast[2]));
    this.M = M; this.feet = this.T.map(() => null); this.yard(); this.busy = false; this.on = true; this.k = -1; this.solid = this.dressed = this.lit = this.said = false; this.show = 0; this.fresh = 0; this.clank = 1; this.t = 0; this.hidden = [...g.cars.parked, ...g.cars.loose].filter(c => !c.gone && r.within(c.x, c.z) && c !== g.player?.car);
  }
  /** when the mast i is begun: from the stage towards Ibn Gabirol, the two on the junction last */
  mt(i) { const Q = SITE.at.mast; return Q[0]+(Q[1]-Q[0])*i/Math.max(1, this.T.length-1); }
  /** what was put up disappears */
  strip() { const w = this.g.phys.w; this.stage?.clear(); this.stage = null; for (const c of (this.feet || []).flat()) if (c) w.removeCollider(c, false); this.feet = null; for (const o of this.O || []) { o.removeFromParent(); o.geometry.dispose(); } this.O = null; this.M = []; this.pile(false); }
  pile(on) { const H = this.heap; if (on || !H) return; H.o.removeFromParent(); H.o.geometry.dispose(); for (const c of H.c) this.g.phys.w.removeCollider(c, false); this.heap = null; }
  /** taken away again: a mission needs the street, or the player has gone far away */
  clear() { this.id++; if (!this.on) return; const r = this.r, g = this.g; this.on = false; this.strip(); this.leave(true); r.edge.clear(); for (const c of r.hid || []) c.gone = false; r.hid = []; g.cars.px = 1e9; if (this.lit) g.nights.event(null); this.lit = false; }
  /** the people come: everything is finished and belongs to the evening now */
  hand(era) {
    if (!this.on || this.era !== era) { this.clear(); return null; } const r = this.r, off = c => { if (c.v) this.g.cars.sleep(c); c.gone = true; r.hid.push(c); }; this.at(1, true); for (const q of this.M) q.whole(); this.stage.power.value = 1; r.stage = this.stage; [r.T, r.TS] = this.O; r.feet = this.feet.flat().filter(Boolean); this.stage = this.O = this.feet = null; this.M = []; this.pile(false); r.edge.rest(); r.hid ||= []; for (const c of this.hidden) if (!c.gone && c !== this.g.player.car && !c.mine) off(c);
    this.on = this.lit = false; for (const c of this.cars) if (c.stay) r.edge.cars.push(c); this.cars = this.cars.filter(c => !c.stay); this.leave(false); return { T:this.T, Sp:this.Sp };
  }
  /** the crew goes home: now = at once, otherwise when nobody looks */
  leave(now) { const g = this.g; if (!now) { for (const p of this.P) p.home = true; return; } for (const p of this.P) if (!p.gone) g.people.remove(p); this.P = []; for (const c of this.cars) this.off(c); this.cars = []; }
  off(c) { const C = this.g.cars; if (c === this.g.player.car || c.mine) return; if (c.v) C.sleep(c); c.gone = true; const i = C.loose.indexOf(c); if (i >= 0) C.loose.splice(i, 1); }
  // ------------------------------------------------------------------ things
  /** flight cases and pieces of truss beside the lorry, fewer with every hour; cones and tape round the site */
  yard() {
    const g = this.g, G = new Geo(), Y = SITE.yard, y = this.floor(...Y.at), n = [], put = (x, z, w, h, d, col, yaw, b) => { const C = Math.cos(yaw), S = Math.sin(yaw); G.box(x, y+b, z, w, h, d, col, 0, yaw); for (const s of [-1, 1]) for (const e of [.02, h-.05]) G.box(x+S*s*(d/2+.004), y+b+e, z+C*s*(d/2+.004), w*.99, .03, .012, STEEL, 0, yaw); };
    for (let i = 0; i < Y.cases; i++) { const row = i>>2; n.push(G.i.length); put(Y.at[0]+(i%4-1.5)*1.34+(hash(i, 3)-.5)*.2, Y.at[1]+(row%2 ? .62 : -.62)+(hash(i, 5)-.5)*.1, 1.16, .68, .58, i%5 === 3 ? [.10,.16,.34] : CASE, (hash(i, 7)-.5)*.16, (row>>1)*.70); }
    for (let i = 0; i < Y.truss; i++) { n.push(G.i.length); const X = Y.at[0]-4.6-(i%3)*.44, Z = Y.at[1], b = Math.floor(i/3)*.36+.04, L = 1.5; for (const [u, v] of [[-.15,0],[.15,0],[-.15,.3],[.15,.3]]) G.bar([X+u, y+b+v, Z-L], [X+u, y+b+v, Z+L], .024, STEEL, 0, 5); for (let k = 0; k < 6; k++) { const z = Z-L+k*.5; G.bar([X-.15, y+b, z], [X+.15, y+b+.3, z+.5], .011, STEEL, 0, 3); G.bar([X+.15, y+b, z+.5], [X-.15, y+b+.3, z], .011, STEEL, 0, 3); } }
    const all = G.i.length; for (const [x, z] of SITE.cones) { const h = this.floor(x, z); G.box(x, h, z, .36, .03, .36, [.10,.10,.10], 0); G.cyl(x, h+.03, z, .13, .025, .62, 9, [.90,.26,.06], 0); G.cyl(x, h+.30, z, .096, .066, .12, 9, WHITE, 0, false); }
    for (let i = 0; i+1 < SITE.cones.length; i++) { const [a, b] = SITE.cones[i], [d, e] = SITE.cones[i+1], ha = this.floor(a, b), hb = this.floor(d, e), q = u => [a+(d-a)*u, ha+(hb-ha)*u+.60-.10*Math.sin(u*Math.PI), b+(e-b)*u]; for (let k = 0; k < 10; k++) { const [x0, h0, z0] = q(k/10), [x1, h1, z1] = q((k+1)/10), col = k&1 ? WHITE : RED; G.quad([x0,h0-.07,z0], [x1,h1-.07,z1], [x1,h1,z1], [x0,h0,z0], col, 0); G.quad([x1,h1-.07,z1], [x0,h0-.07,z0], [x0,h0,z0], [x1,h1,z1], col, 0); } }
    const base = G.i.length-all; G.i = [...G.i.slice(all), ...G.i.slice(0, all)]; const o = new THREE.Mesh(G.build(), g.landmarks.mat('plain')); o.castShadow = o.receiveShadow = true; g.R.scene.add(o); this.heap = { o, base, n:[...n, all], c:[] }; // cones first, then the pile: it gets smaller from its end
  }
  // ------------------------------------------------------------------ the clock
  /** the state of the site at the hour k; hard = everything at once, whether somebody looks or not */
  at(k, hard) {
    const g = this.g, r = this.r, Q = SITE.at, first = this.k < 0, P = g.player.pos, S = this.S; k = Math.max(k, this.k); // the clock was put back: what stands, stands
    if (!hard && !first && !this.solid && k > Q.floor[0] && Math.abs(P.x-S.x) < 7 && Math.abs(P.z-S.z) < 9) { k = this.k; if (!(this.nag > g.time)) { this.nag = g.time+8; this.call(any(SITE.say.away)); } } // nobody gets a floor pushed through his feet: the crew waits
    let n = 0; for (const q of this.M) n += q.draw(k); this.k = k; if (!first && !hard) this.fresh += n; if (!this.solid && (hard || k > Q.floor[0]+.02)) { this.solid = true; this.stage.solid(); }
    this.T.forEach((q, i) => { if (!this.feet[i] && k > this.mt(i)+.004 && (hard || first || Math.abs(P.x-q.x) > 2.2 || Math.abs(P.z-q.z) > 4)) this.feet[i] = r.foot(q); });
    const H = this.heap; if (H) { const u = clamp((k-Q.yard[0])/(Q.yard[1]-Q.yard[0])), i = Math.ceil((1-u)*(H.n.length-1)); H.o.geometry.setDrawRange(0, H.base+H.n[i]); if (i > 6 !== H.c.length > 0) { if (H.c.length) { for (const c of H.c) g.phys.w.removeCollider(c, false); H.c = []; } else H.c.push(g.phys.box(SITE.yard.at[0], this.floor(...SITE.yard.at)+.5, SITE.yard.at[1], 2.7, .5, .95, 0)); } }
    if (k > Q.test && !this.show) { this.show = 1; this.card(1); } if (k > Q.title && this.show < 2) { this.show = 2; r.show('', tr(SITE.title), true); } if (!this.lit && k > Q.light && g.sky.night > .05) { this.lit = true; r.light(this.T); } if (k > Q.edge && !this.dressed) { this.dressed = true; r.edge.build(r.closed, this.Sp, !(first || hard)); }
  }
  /** a picture for the walls that are not yet in use: 0 dark, 1 colour bars */
  card(n) { const { x, c, T } = this.r.led, W = c.width, H = c.height; x.fillStyle = '#020203'; x.fillRect(0, 0, W, H); if (n) { ['#c8c8c8','#c8c800','#00c8c8','#00c800','#c800c8','#c80000','#0000c8'].forEach((q, i) => { x.fillStyle = q; x.fillRect(i*W/7, 0, W/7+1, H*.72); }); for (let i = 0; i < 9; i++) { const v = Math.round(i*31.8); x.fillStyle = `rgb(${v},${v},${v})`; x.fillRect(i*W/9, H*.72, W/9+1, H*.28); } x.fillStyle = '#0b0b0e'; x.fillRect(W*.2, H*.30, W*.6, H*.24); x.fillStyle = '#f4f4f4'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.direction = 'rtl'; x.font = `800 ${H*.15}px Heebo`; x.fillText(SITE.card, W/2, H*.425, W*.56); } this.r.led.key = 'card'+n; T.needsUpdate = true; }
  // ------------------------------------------------------------------ people and lorries
  call(q, p = this.boss) { if (!p || p.gone || p.state !== 'sit') return; p.act('shout', { fade:.2 }); p.wt = this.g.people.time+3; p.speak(tr(q)); }
  /** somebody of the crew; stagehands wear black, three of them a vest and a helmet */
  man(q, x, z) {
    const g = this.g, B = g.bodies, L = B.ready.filter(a => a.sex === 'm' && a.tintable && !/older|kid|police|business|medical/.test(a.id+a.tags.join())), own = q.job === 'cop' ? B.av.police_male_01 : q.vest ? B.av.construction_male_07 : null, av = own?.slots ? own : L[(SITE.crew.indexOf(q)*5+3)%Math.max(1, L.length)] || B.ready[0]; if (!av) return null;
    const p = g.people.add(av, { state:'sit' }); p.x = x; p.z = z; p.y = this.floor(x, z); p.yaw = q.yaw ?? -Math.PI/2; p.keep = true; p.job = q.job; p.post = q; p.wear = []; if (av !== own) p.k = { ...p.k, tint:[.045,.045,.05,1] }; p.next = g.people.time+2+rnd()*7; p.brain = (o, dt) => this.mind(o, dt); this.P.push(p); if (q.job === 'boss') this.boss = p; return p;
  }
  /** where the crew is needed at this hour; nobody comes out of the air in front of the player */
  crew() {
    const k = this.k, W = SITE.crew.filter(q => k >= q.k[0] && k < q.k[1]), have = new Set(this.P.map(p => p.post)); for (const p of this.P) if (!p.home && !W.includes(p.post)) p.home = true; if (!this.g.people.ok) return;
    for (const q of W) { if (have.has(q) || q.off > this.g.time) continue; const at = q.at || this.mastAt(q.mast); if (!at) continue; if (this.seen(...at, 70) && (q.late = (q.late || 0)+1) < 12) continue; q.late = 0; this.man(q, ...at); }
  }
  /** the mast that is being built: where its crew stands (s = left or right of it) */
  mastAt(s) { let i = -1; this.T.forEach((_, j) => { if (this.k >= this.mt(j)-.004) i = j; }); if (i < 0 || this.k > this.mt(this.T.length-1)+SITE.at.mast[2]+.01) return null; const q = this.T[i]; return [q.x-1.7*q.f, q.z+s*2.1]; }
  /** one step to a place; true when there */
  go(p, x, z, v, dt) {
    const dx = x-p.x, dz = z-p.z, d = Math.hypot(dx, dz), P = this.g.player, T = this.g.people.time; if (d < .22) { p.v = 0; return true; } const f = ((P.pos.x-p.x)*dx+(P.pos.z-p.z)*dz)/d; if (!P.car && f > 0 && f < 1.2 && dist2(P.pos.x, P.pos.z, p.x, p.z) < 1.5) { p.v = damp(p.v, 0, 12, dt); if (T > (p.nag || 0) && p.say < T) { p.nag = T+6; p.speak(tr(any(SITE.say.way))); } return false; }
    const k = Math.min(1, v*dt/d); p.x += dx*k; p.z += dz*k; if ((p.ft = (p.ft || 0)-dt) < 0) { p.ft = .2; p.fy = this.floor(p.x, p.z); } p.y = damp(p.y, p.fy, 9, dt); p.v = damp(p.v, v, 8, dt); p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 7, dt); return false;
  }
  mind(p, dt) {
    const g = this.g, T = g.people.time, q = p.post, me = g.player.pos; if (p.state !== 'sit') { p.brain = null; p.keep = false; p.wear = []; q.off = g.time+40; this.P.splice(this.P.indexOf(p), 1); return; } // somebody was hurt or runs away: another one comes later
    if (p.home) { if (p.load !== undefined || !p.off) { p.load = undefined; p.off = true; p.wear = []; p.hold(null); p.act(null, { fade:.25 }); } if (!this.seen(p.x, p.z, 80) || this.go(p, ...SITE.home, 1.35, dt)) g.people.remove(p); return; }
    if (p.job === 'carry') { if (p.till > T) { p.v = 0; return; } if (p.till) { p.till = 0; p.load = !p.load; p.wear = p.load ? [any(SITE.load)] : []; p.act(null, { fade:.25 }); if (p.load) p.hold('carry_walk', 'arms'); else { p.hold(null); if (p.d2 < 1600) g.sound.play(any(['metal_drop_1','metal_drop_2','hit_wood_2']), { x:p.x, y:p.y+.4, z:p.z, vol:.35, ref:7 }); } return; } const [x, z] = p.load ? q.to : q.at; if (this.go(p, x, z, p.load ? .98 : 1.35, dt)) { p.till = T+(p.load ? 1.1 : 1.8)+rnd()*1.2; p.act(p.load ? 'carry' : 'crouch_idle', { fade:.25 }); } }
    else if (p.job === 'mast') { const at = this.mastAt(q.mast); if (!at) return; if (Math.hypot(at[0]-p.x, at[1]-p.z) > .3) { if (p.there) { p.there = false; p.act(null, { fade:.25 }); } this.go(p, ...at, 1.35, dt); } else { p.there = true; p.v = 0; p.yaw = dampAngle(p.yaw, q.mast > 0 ? Math.PI : 0, 4, dt); this.work(p, T); } }
    else { p.v = 0; const near = p.job !== 'fix' && p.d2 < 9 && !g.player.car; p.yaw = dampAngle(p.yaw, near ? Math.atan2(me.x-p.x, me.z-p.z) : q.yaw, 3.5, dt); this.work(p, T); }
    if (p.d2 < 130 && T > p.next && p.say < T) { p.next = T+9+rnd()*13; const L = SITE.say[p.job] || SITE.say.fix; let i; do i = Math.floor(rnd()*L.length); while (i === this.li && L.length > 1); this.li = i; p.speak(tr(L[i])); }
  }
  /** hands never rest: another movement every few seconds, with the sound of the tool */
  work(p, T) { if (T < (p.wt || 0)) return; p.wt = T+3.5+rnd()*5; const c = any(SITE.clips[p.job] || SITE.clips.fix); p.act(c, { fade:.35 }); if (c === 'repair' && p.d2 < 3600) { this.g.sound.play(any(SITE.tools), { x:p.x, y:p.y+1, z:p.z, vol:.42, ref:8, rate:.92+rnd()*.16 }); if (rnd() < .4 && this.k < SITE.at.frame[1]) for (let i = 0; i < 7; i++) this.g.particles?.emit('spark', p.x+Math.sin(p.yaw)*.5, p.y+1, p.z+Math.cos(p.yaw)*.5, 1, [(rnd()-.5)*2, .8+rnd()*1.4, (rnd()-.5)*2], .4, { life:.7 }); } }
  /** a lorry and a van in front of the stage while they are unloaded, one lorry behind it for the whole evening */
  lorries() {
    const g = this.g, C = g.cars, P = g.player.pos; for (const q of SITE.cars) { const c = this.cars.find(c => c.spot === q), here = this.k >= q.k[0] && this.k < q.k[1]; if (here && !c && !q.no) { if (!g.look.has(q.type) || dist2(P.x, P.z, ...q.at) < 49 || this.seen(...q.at, 120) && (q.late = (q.late || 0)+1) < 14) continue; q.late = 0; const n = new Car(q.type, { x:q.at[0], z:q.at[1], yaw:q.yaw, c1:q.c, dirt:.12 }); C.ground(n); C.loose.push(n); n.spot = q; n.stay = q.stay; this.cars.push(n); } else if (!here && c && (!this.seen(c.x, c.z, 130) || c === g.player.car || c.mine)) { this.off(c); this.cars.splice(this.cars.indexOf(c), 1); } }
  }
  // ------------------------------------------------------------------ one frame
  update(dt) {
    if (!(dt > 0)) return; const g = this.g, r = this.r; if (!this.on) { if (this.P.length) this.P = this.P.filter(p => !p.gone); if (this.cars.length && (this.t -= dt) < 0) { this.t = 1; for (const c of [...this.cars]) if (!this.seen(c.x, c.z, 130)) { this.off(c); this.cars.splice(this.cars.indexOf(c), 1); } } return; }
    this.stage.update(g.R.cam.position); r.edge.update(dt); if ((this.t -= dt) > 0) return; this.t = .4; const q = this.plan, p = g.player.pos, S = this.S; this.at(clamp((r.cal.now-q.b0)/(q.a0-q.b0))); this.P = this.P.filter(p => !p.gone); this.crew(); this.lorries();
    // parked cars are towed away while nobody looks
    if (this.hidden.length) { r.hid ||= []; this.hidden = this.hidden.filter(c => { if (c.gone || c === g.player.car || c.mine) return false; if (this.seen(c.x, c.z, 140) && this.k < .97) return true; if (c.v) g.cars.sleep(c); c.gone = true; r.hid.push(c); g.cars.px = 1e9; return false; }); }
    // a new beam is heard when it falls into its place, the whole site from afar
    if ((this.clank -= .4) < 0 && this.k < SITE.at.frame[1]+.04) { this.clank = .9+rnd()*2.6; const m = rnd() < .35 && this.mastAt(1), x = m ? m[0] : S.x+(rnd()-.5)*8, z = m ? m[1] : S.z+(rnd()-.5)*12; if (dist2(p.x, p.z, x, z) < 170*170) g.sound.play(any(this.fresh ? SITE.noise : SITE.tools), { x, y:g.city.T(x, z)+1+rnd()*5, z, vol:.55, ref:16, roll:1, rate:.94+rnd()*.12 }); this.fresh = 0; }
    if (this.k > SITE.at.check && !this.said && r.street0 > .1) { this.said = true; g.sound.play('megaphone_squeal', { x:S.x, y:this.stage.y+5, z:S.z, vol:.5, ref:40, roll:1 }); g.after(1.6, () => { if (this.on) r.pa(WARM[0], 'warm0'); }); }
  }
}
