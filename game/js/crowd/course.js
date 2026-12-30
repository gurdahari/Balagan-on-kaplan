// The evening from the first people to the last cleaner. The street fills from Habima, Ibn Gabirol and Begin, the programme runs, the front of the crowd marches down to the Ayalon and sits down around a small fire,
// the police clear the road, people go home, litter and sweepers stay. Every part has its hours (data/rally.js, COURSE); the clock of the game runs along.
import { THREE, Geo } from '../render/shared.js';
import { clamp, damp, hash, dist2 } from '../core/util.js';
import { lang, t } from '../core/i18n.js';
import { PLACE, COURSE, WARM, MARCH, SIT, OVER, RETORT } from '../../data/rally.js';
import { Car } from '../actors/cars.js';
import { Cannon } from './jet.js';
import { FS } from './far.js';
import { AT, RUN, GO, PATH, OFF } from './flow.js';
import { CAMP } from './crowd.js';
import { MV } from './moves.js';
const rnd = Math.random, tr = q => q[lang() === 'en' ? 1 : 0], any = L => L[Math.floor(rnd()*L.length)], SPEED = 1/60, NONE = new THREE.Matrix4().makeScale(0, 0, 0);
/** the ways into the street, from outside to inside: [x, z, half width]; W and S come from Habima, N and I along Ibn Gabirol, B and G along Begin. People go home the same ways */
const E1 = [[-190,-62,4],[-140,-58,5],[-100,-50,5],[330,-47,4]], WAYS = {
  W:[[-664,-140,4],[-640,-136,4],[-600,-128,4],[-560,-120,4],[-500,-110,4],[-480,-105,4],[-440,-97,4],[-424,-92,4],[-404,-84,3.5],[-380,-79,4.5],[330,-79,3.5]],
  S:[[-664,-136,4],[-640,-132,4],[-600,-124,4],[-560,-117,4],[-500,-108,4],[-480,-102,4],[-440,-93,4],[-424,-86,4],[-404,-70,4],[-380,-64,4],...E1],
  N:[[-434,-260,3.5],[-428,-220,3.5],[-425,-180,3.5],[-424,-140,3.5],[-421,-110,4],[-408,-88,4],[-380,-77,4.5],[330,-77,3.5]],
  I:[[-414,80,3],[-413,0,3],[-411,-44,3],[-396,-66,4],[-380,-62,4],...E1],
  B:[[462,-300,5],[444,-260,5],[428,-220,5],[412,-180,5],[397,-140,5],[389,-118,5],[380,-98,5],[362,-80,3.5],[348,-79,2.5],[330,-79,3.5],[-380,-77,4]],
  G:[[365,80,5],[373,58,5],[383,20,4],[397,-10,4],[402,-40,5],[380,-59,5],[362,-53,3],[348,-43,2.5],[330,-46,3.5],[-100,-50,5],[-140,-57,4],[-190,-62,4],[-380,-62,4]] };
/** from the stage to the head of the ramp, both sides of the stage */
const EAST = [[410,-58,7],[440,-54,7],[500,-47,7],[560,-41,6],[598,-40,5],[611,-58,4],[612,-76,2.6]], HEADS = [[[100,-79,4.5],[330,-79,3.5],[348,-79,2.5],[366,-76,3.5],[384,-66,6],...EAST], [[100,-48,4],[330,-46.5,3.5],[348,-43,2.5],[355,-49,3],[364,-58,4],[384,-61,6],...EAST]];
/** is x, z within 9 m of the way of the march east of the stage? */
const onWay = (x, z) => { for (const H of HEADS) for (let i = 1; i < H.length; i++) { const a = H[i-1], b = H[i], X = b[0]-a[0], Z = b[1]-a[1]; if (Math.abs(X) > 200) continue; const k = clamp(((x-a[0])*X+(z-a[1])*Z)/(X*X+Z*Z || 1)); if (dist2(x, z, a[0]+X*k, a[1]+Z*k) < 81) return true; } return false; };
export class Course {
  constructor(r) { this.r = r; this.g = r.g; this.phase = null; this.t = 0; this.tk = 0; this.cannon = new Cannon(r); this.fire = null; this.cars = []; this.staff = []; }
  /** where and when somebody joins who comes at the beginning of a part */
  entry(phase = 'stage') { const c = COURSE[phase] || COURSE.stage; return { hours:c.from, at:c.at }; }
  get len() { return COURSE[this.phase]?.s || 1e9; }
  // ------------------------------------------------------------------ building up
  begin(phase = 'stage') {
    const C = this.r.crowd, W = C.flow; this.n = C.n0; this.t = this.tk = this.k = 0; this.in = {}; this.out = {}; for (const k in WAYS) { this.in[k] = W.route(WAYS[k], a => W.home(a)); this.out[k] = W.route([...WAYS[k]].reverse(), a => this.gone(a)); }
    // everybody by distance from the stage, a little mixed: the front fills first and marches first
    const K = new Float32Array(this.n); this.ord = new Int32Array(this.n); for (let a = 0; a < this.n; a++) { this.ord[a] = a; K[a] = C.ds[a]+C.F[a*FS+10]*110; } this.ord.sort((a, b) => K[a]-K[b]); this.lo = 0; this.hi = this.n; this.st = {}; this.mark = new Uint8Array(C.N); this.M = []; this.row = []; this.mi = 0; this.done = false; this.dt = this.ht = this.gt = this.gn = this.sm = 0; this.phase = null; this.ayalon();
    if (/sit|clear/.test(phase)) { this.blockade(); this.march(); this.seatAll(); } if (/home|after/.test(phase)) { this.blockade(); for (let i = 0; i < this.n; i++) if (rnd() < (phase === 'home' ? .35 : .985)) C.off(this.ord[i]); }
  }
  /** the road and the ramp from the street map: middle of the road by metres, places to sit and stand, the way down and up again */
  ayalon() {
    const G = this.g.graph, C = this.r.crowd, W = C.flow, q = this.tmp = {}, at = (l, s) => { const p = G.at(l, s, l.mid); return [p.x, p.z, p.y, p.dx, p.dz]; }, here = p => Math.hypot(p[0]-694, p[1]+330) < 9; this.road = this.ramp = this.north = null; this.seats = []; for (const l of G.links) { if (l.cls !== 'motorway') continue; const a = at(l, 0), b = at(l, l.len); if (here(a) && b[1] > a[1]) { if (l.w > 10) this.road = l; else this.ramp = l; } else if (here(b) && l.w > 10) this.north = l; } if (!this.road || !this.ramp) return;
    const down = []; for (let s = this.ramp.len-8; s > 44; s -= 13) { const p = at(this.ramp, s); down.push([p[0], p[1], 1.9, p[2]+.02]); } const y = L => L.map(q => [...q, C.level(q[0], q[1])]), up = [...down].reverse(), f = this.at(44); this.fx = f[0]; this.fz = f[1]; this.fy = f[2]; this.downR = HEADS.map(h => W.route([...y(h), ...down], a => { this.come++; W.home(a); })); this.upR = W.route([...up, ...y([[611,-58,4],[600,-40,5],[606,-10,5],[604,30,5]])], a => this.gone(a));
    for (let s = 13; s < 178; s += .92) { const p = this.at(s), core = s < 84; for (let o = -6.9; o <= 6.9; o += .92) { const h = hash(Math.round(s*9), Math.round(o*7)); if (h > (core ? .9 : s < 110 ? .5 : .22)) continue; const e = o+(hash(s*3|0, o*5|0)-.5)*.4, k = (h-.45)*.5, x = p[0]+p[4]*e+p[3]*k, z = p[1]-p[3]*e+p[4]*k, d = Math.hypot(x-this.fx, z-this.fz); if (d < 2.5) continue; this.seats.push({ x, z, yaw:d < 9 ? Math.atan2(this.fx-x, this.fz-z) : Math.atan2(-p[3], -p[4])+(h-.4)*.8, sit:s > 21 && s < 76 && h < .82, d:d+h*14 }); } } this.seats.sort((a, b) => a.d-b.d);
  }
  /** middle of the closed road at metre s, counted from the bridge towards the south: x, z, y and the direction of growing s */
  at(s) { const p = this.g.graph.at(this.road, s, this.road.mid); return [p.x, p.z, p.y, p.dx, p.dz]; }
  /** metre of a way at which it passes x inside the closed street */
  where(R, x) { for (let i = 1; i < R.n; i++) { const a = R.x[i-1], b = R.x[i]; if (R.z[i] > -90 && R.z[i-1] > -90 && R.z[i] < -40 && R.z[i-1] < -40 && Math.abs(b-a) > 30 && (x-a)*(x-b) <= 0) return R.s[i-1]+Math.abs(x-a); } return Math.abs(x-R.x[0]) < Math.abs(x-R.x[R.n-1]) ? 0 : R.len-1; }
  // ------------------------------------------------------------------ the next part
  to(phase) {
    const g = this.g, C = this.r.crowd, Q = COURSE[phase]; this.phase = phase; this.t = 0; this.k = 0; if (Q) { if (g.sky.hours < Q.from-.02 || g.sky.hours > Q.to) g.sky.hours = Q.from; g.sky.speed = Math.max(.0004, (Q.to-g.sky.hours)/Q.s); } const say = L => { C.lines = lang() === 'en' ? null : L.map(q => q[0]); };
    if (phase === 'arrive') { for (let a = 0; a < this.n; a++) C.off(a); this.fill(this.n*.09, true); this.streams(true); this.r.wait = 9; }
    else if (phase === 'march') { this.blockade(); this.march(); say(MARCH.say); this.title(MARCH); C.set('cheer'); this.r.pa(MARCH.host, 'march'); }
    else if (phase === 'sit') { say(SIT.say); this.bonfire(); this.title(SIT); this.r.wait = 2; }
    else if (phase === 'clear') { say(RETORT); this.bonfire(); this.police(); }
    else if (phase === 'home') { say(OVER.say); this.title(OVER); this.goHome(); C.song = null; C.set('calm'); this.r.wait = 1e9; }
    else if (phase === 'after') { this.r.wait = 1e9; C.song = null; C.set('calm'); this.litter(); this.cleaners(); }
  }
  title(q) { if (this.r.presence > .05) this.g.hud?.title(t(q.title), t(q.sub), 4200); }
  /** would anybody notice when somebody appears or disappears there? */
  seen(x, z, r = 78) { const c = this.g.R.cam, p = c.position, dx = x-p.x, dz = z-p.z, d = Math.hypot(dx, dz); if (d > r) return false; if (d < 9) return true; const e = c.matrixWorld.elements; return -(dx*e[8]+dz*e[10])/d > .45; }
  gone(a) { const C = this.r.crowd; if (this.seen(C.px(a), C.pz(a), 60)) C.flow.hold(a, 2+rnd()*3); else C.off(a); }
  // ------------------------------------------------------------------ people arrive
  /** as many people as should be there by now; out of sight they appear close to their place, in sight they come along the street */
  fill(want, first) {
    const C = this.r.crowd, W = C.flow; let b = first ? 1e9 : 220; while (this.lo+this.n-this.hi < want && this.lo < this.hi && b-- > 0) { const a = this.ord[this.lo++], x = C.hx[a], z = C.hz[a]; if (first) { C.back(a, x, z); C.sit(a); continue; }
      if (!this.seen(x, z)) { const w = rnd()*6.283, d = 2+rnd()*10, X = x+Math.sin(w)*d, Z = z+Math.cos(w)*d, k = C.open(X, Z); C.back(a, k ? X : x, k ? Z : z); W.home(a); continue; }
      const id = this.in[x > 120 && rnd() < .45 ? rnd() < .5 ? 'B' : 'G' : z < -64 ? rnd() < .8 ? 'W' : 'N' : rnd() < .8 ? 'S' : 'I'], R = W.routes[id], s1 = this.where(R, x), lat = rnd()*2-1; let s0 = Math.max(0, s1-14); for (let i = 0; i < 9 && s0 > 0; i++) { W.point(R, s0, lat); if (!this.seen(W.tx, W.tz)) break; s0 = Math.max(0, s0-12); } W.point(R, s0, lat); C.back(a, W.tx, W.tz); W.path(a, id, s0, lat, .95+rnd()*.25, s1); }
  }
  /** one of the latecomers starts at metre s of a way */
  enter(k, s) { if (this.hi <= this.lo) return; const C = this.r.crowd, W = C.flow, a = this.ord[--this.hi], id = this.in[k], R = W.routes[id], lat = rnd()*2-1; W.point(R, s, lat); C.back(a, W.tx, W.tz); W.path(a, id, s, lat, .92+rnd()*.3, this.where(R, C.hx[a])); }
  /** people who come on foot from outside: a steady stream; first = the ways are full of people already */
  streams(first) { if (first) { for (const [k, n, l] of [['W',150,420],['S',140,420],['N',80,200],['I',50,150],['B',70,260],['G',50,170]]) for (let i = 0; i < n; i++) this.enter(k, rnd()*l); return; } const u = rnd(); this.enter(u < .3 ? 'W' : u < .58 ? 'S' : u < .74 ? 'N' : u < .84 ? 'I' : u < .93 ? 'B' : 'G', rnd()*3); }
  // ------------------------------------------------------------------ the march
  /** no traffic on the way to the Ayalon and on the road itself; the cars in front of the bridge have to wait */
  blockade() {
    if (this.st.block) return; this.st.block = true; const r = this.r, g = this.g, G = g.graph, C = g.cars, K = r.crowd, shut = [this.road, this.ramp].filter(l => l); for (const l of G.links) { if (r.closed.has(l) || l.cls === 'motorway' && l.w < 6 || l === this.north) continue; let k = 0; for (let s = 2; s < l.len; s += 6) { const p = G.at(l, s, l.mid); if (p.x > 335 && onWay(p.x, p.z) && Math.abs(p.y-g.city.T(p.x, p.z)) < 2) k++; } if (k > 1 || k && l.len < 14) shut.push(l); } for (const l of shut) { l.open = l.open.map(() => false); r.closed.add(l); } C.flow(); for (const L of [C.traffic, C.active]) for (const c of [...L]) if (c.ai && r.closed.has(c.link)) C.remove(c); C.px = 1e9;
    // the barriers at Begin are opened, the officers there step aside
    r.edge.open(onWay); for (let a = K.n0; a < K.n; a++) if (K.camp[a] === CAMP.POLICE && K.st[a] !== OFF && onWay(K.px(a), K.pz(a))) { const up = K.hz[a] < -64; for (let z = K.hz[a]; z > -104 && z < -20; z += up ? -1 : 1) if (!onWay(K.hx[a], z) && K.open(K.hx[a], z)) { K.seat(a, K.hx[a], z, up ? 0 : Math.PI, 0); break; } K.flow.home(a); }
    const N = this.north, T = ['sedan','hatch','suv','sedan','van','taxi','hatch','pickup'].filter(q => g.look.has(q)); if (N) for (let k = 0; k < 5; k++) for (let i = 0; i < N.off.length; i++) { if (hash(k, i+3) < .14*k) continue; const p = G.at(N, N.len-5-k*7.6-hash(i, k)*1.6, N.off[i]); this.park(T[Math.floor(hash(k*5+i, 9)*T.length)], p.x, p.z, p.y, Math.atan2(p.dx, p.dz)).lights = 1; }
  }
  park(type, x, z, y, yaw, o) { const g = this.g, c = new Car(type, { x, z, yaw, dirt:.08, ...o }); c.rel = y-g.city.T(x, z); g.cars.ground(c); g.cars.loose.push(c); this.cars.push(c); return c; }
  /** everybody who marches has a place on the road */
  march() { if (this.M.length) return; const C = this.r.crowd, L = this.seats; for (let i = 0; i < this.n && this.M.length < L.length; i++) { const a = this.ord[i]; if (C.st[a] !== OFF && C.hx[a] > 96) this.M.push(a); } this.mi = this.come = 0; }
  settle(a, i) { const C = this.r.crowd, q = this.seats[i]; C.hx[a] = q.x; C.hz[a] = q.z; C.hy[a] = C.level(q.x, q.z); C.hw[a] = q.yaw; this.mark[a] = 1; if (q.sit) { C.drop(a); C.role[a] = MV.sit+1; } else if (q.d > 38 && q.d < 52 && C.role[a] < .5 && rnd() < .3) C.role[a] = MV.link+1; }
  seatAll() { const C = this.r.crowd; this.M.forEach((a, i) => { this.settle(a, i); C.sit(a); }); this.mi = this.come = this.M.length; }
  go(n) { const C = this.r.crowd, W = C.flow; while (n-- > 0 && this.mi < this.M.length) { const i = this.mi++, a = this.M[i]; if (C.st[a] === OFF) continue; const id = this.downR[C.hz[a] < -62 ? 0 : 1], s = Math.max(0, this.where(W.routes[id], C.hx[a])); this.settle(a, i); W.path(a, id, s, rnd()*2-1, 1.08+rnd()*.26); } }
  // ------------------------------------------------------------------ on the road
  /** a small fire of planks and signs inside a ring of stones; it stays small */
  bonfire() {
    if (this.fire || !this.road) return; const g = this.g, b = new Geo(), x = this.fx, y = this.fy, z = this.fz; for (let i = 0; i < 11; i++) { const a = i*2.399, r = .42+hash(i, 2)*.25, h = .10+(i%4)*.09; b.bar([x+Math.cos(a)*r, y+h*.4, z+Math.sin(a)*r], [x-Math.cos(a+.4)*r*.7, y+h+.12, z-Math.sin(a+.4)*r*.7], .035+hash(i, 5)*.02, i%3 ? [.34,.25,.16] : [.05,.045,.04], 0, 5); } for (let i = 0; i < 9; i++) { const a = i*.698; b.box(x+Math.cos(a)*.78, y-.02, z+Math.sin(a)*.78, .2, .13, .16, [.2,.19,.18], 0); }
    this.fire = { o:new THREE.Mesh(b.build(), g.landmarks.mat('plain')), k:1, t:0, e:0, on:false }; this.fire.o.castShadow = true; g.R.scene.add(this.fire.o); const L = [[x, z, 26, [190,96,34]], [x, z, 9, [220,120,46]]]; for (const s of [4, 78, 112, 150]) { const p = this.at(s); L.push([p[0], p[1], 36, s < 10 ? [92,92,88] : [44,46,52]]); } this.r.light(this.r.mastL, L);
  }
  burn(dt) {
    const f = this.fire, g = this.g, x = this.fx, y = this.fy, z = this.fz, P = g.particles; if (!f) return; const d = Math.hypot(g.R.cam.position.x-x, g.R.cam.position.z-z); f.t += dt; if (this.phase === 'home' || this.phase === 'after') f.k = Math.max(0, f.k-dt*.06); if (P && d < 120 && f.k > .02) { if (rnd() < dt*34*f.k) P.emit('fire', x+(rnd()-.5)*.7, y+.25+rnd()*.25, z+(rnd()-.5)*.7, 1, [0, 1.1+rnd(), 0], .35, { size:.9+rnd()*.7 }); if (rnd() < dt*5*f.k) P.emit('spark', x, y+.6, z, 1, [(rnd()-.5)*.8, 2.2+rnd()*1.6, (rnd()-.5)*.8], .5, { life:2.6 }); if (rnd() < dt*4) P.emit('dark', x, y+1.2, z, 1, [.2, 1.2, .1], .3, { size:.8, o:.5 }); }
    if ((f.e -= dt) <= 0) { f.e = .3; const on = f.k > .05; if (on || f.on) g.emit('fire', { id:'ayalon', x, y:y+.4, z, on }); f.on = on; }
  }
  /** the light of the fire itself */
  glow(n) { const f = this.fire; if (f && f.k > .02) { const w = .8+.2*Math.sin(f.t*13)*Math.sin(f.t*7.3); n.add(this.fx, this.fy+.7, this.fz, 2.6*f.k, 3.2*w, 1.25*w, .32*w); } }
  // ------------------------------------------------------------------ the police clear the road
  police() {
    if (!this.road) { this.done = true; return; } const C = this.r.crowd, W = C.flow, B = this.g.bodies, A = ['police_male_01','police_female_01','police_male_07'].map(n => B.av[n]).filter(a => a?.slots && C.at.layer.has(a.id)), way = []; for (let s = 206; s > 4; s -= 12) { const p = this.at(s); way.push([p[0], p[1], 6.7, p[2]+.02]); } this.pr = W.route(way, a => { W.rv[a] = 0; });
    for (let i = 0; i < 30 && A.length; i++) { const a = C.add(A[i%A.length], way[0][0], way[0][1], 0, { camp:CAMP.UNIT, zone:5, y:way[0][3], tone:1 }); if (a < 0) break; this.r.cops.kit[a] = i < 16 ? 2 : 3; C.busy[a] = 1e9; W.path(a, this.pr, i < 16 ? 26 : 23.4, i < 16 ? (i-7.5)/7.7 : (i-22.5)/7.2, 1.25); W.ar[a] = (i < 16 ? MV.shield : MV.line)+1; this.row.push(a); } this.pv = 1.25; this.stage = 0; this.say = 0;
    const p = this.at(196), c = this.park('watercannon', p[0], p[1], p[2], Math.atan2(-p[3], -p[4])); c.siren = c.lights = 1; this.cannon.use(c); for (const [s, o] of [[204, 4.4], [212, -3.6]]) { const q = this.at(s), k = this.park('police', q[0]+q[4]*o, q[1]-q[3]*o, q[2], Math.atan2(-q[3], -q[4])+(o > 0 ? .4 : -.3)); k.siren = k.lights = 1; }
  }
  /** the line walks, stops, speaks, warns, and only then pushes on with the water behind it */
  advance() {
    const C = this.r.crowd, W = C.flow, L = this.row, cp = this.r.cops, T = this.t; if (!L.length) { if (T > 20) this.done = true; return; } const a0 = L.find(a => C.st[a] === PATH), m = this.m = a0 === undefined ? this.m || 100 : 206-W.rs[a0]-(L.indexOf(a0) < 16 ? 0 : 2.6), f = this.at(clamp(m, 5, 205)); let v = this.pv; const speak = k => { if (!cp.order(k, f[0], f[1])) return false; this.say = T+11+rnd()*3; return true; };
    if (this.stage === 0) { v = 1.25; if (m < 96) { v = 0; this.stage = 1; this.n1 = 0; this.say = T+1.5; } }
    else if (this.stage === 1) { v = 0; if (T > this.say && speak('road')) { this.n1++; C.set(this.n1 > 1 ? 'chant' : 'boo'); this.g.after(4, () => { if (this.r.on) cp.answer(); }); if (this.n1 > 1) this.some(this.n1 === 2 ? .12 : .22); if (this.n1 >= 3) { this.stage = 2; this.n1 = 0; } } }
    else if (this.stage === 2) { v = 0; if (T > this.say && speak('water') && ++this.n1 >= 2) { this.stage = 3; this.wt = T+7; } }
    else if (this.stage === 3) { v = 0; if (T > this.wt) { v = .30; const q = this.at(clamp(m-9, 3, 200)); this.cannon.fire({ x:q[0], z:q[1], r:5 }); if (T > this.gt) { this.gt = T+17; const a = L[Math.floor(rnd()*L.length)], e = this.at(clamp(m-12, 3, 200)); if (C.st[a] !== OFF) cp.stun(a, e[0]+(rnd()-.5)*8, e[1]+(rnd()-.5)*8); } } if (m < 14 || this.left() < 40) { this.stage = 4; this.cannon.fire(null); this.say = T+2; } }
    else { v = 0; if (T > this.say) { speak('thanks'); this.done = true; } }
    if (v !== this.pv) { this.pv = v; for (const a of L) if (C.st[a] === PATH) { W.rv[a] = v; W.tick(a); } } const c = this.cannon.car, q = this.at(clamp(m+15, 6, 205)); this.cannon.go = c && { x:q[0], z:q[1], v:clamp(Math.hypot(q[0]-c.x, q[1]-c.z)*.35, .5, 2.2) }; if (this.stage) this.push(f, v);
  }
  left() { const C = this.r.crowd; let n = 0; for (const a of this.M) if (this.mark[a] === 1 && C.st[a] !== OFF) n++; return n; }
  /** a share of those on the road gets up and leaves */
  some(k) { const C = this.r.crowd; for (const a of this.M) if (this.mark[a] === 1 && C.st[a] === AT && rnd() < k*(C.role[a] === MV.sit+1 ? .5 : 1)) this.leave(a); }
  /** up the ramp and home; f = the place from which they run at first */
  leave(a, f) {
    const C = this.r.crowd, W = C.flow, x = C.px(a), z = C.pz(a), lat = rnd()*2-1; this.mark[a] = 2; if (C.role[a] === MV.sit+1 || C.role[a] === MV.link+1) C.role[a] = 0; W.point(W.routes[this.upR], 2, lat); C.hx[a] = W.tx; C.hz[a] = W.tz; C.hy[a] = W.ty; W.then[a] = this.upR+1; if (f) W.run(a, f[0], f[1], 1.5+rnd()*2, W.tx-x, W.tz-z); else W.home(a);
  }
  /** those in front of the shields: most get up and go, some stay down and are led away */
  push(f, v) {
    const C = this.r.crowd, W = C.flow, Q = this.Q ||= { i:new Int32Array(600), d:new Float32Array(600) }, n = C.find(f[0]-f[3]*3, f[1]-f[4]*3, 9, Q); for (let i = 0; i < n; i++) { const a = Q.i[i], s = C.st[a]; if (C.camp[a] > 1 || s === OFF || s === RUN || s === PATH || this.mark[a] === 2 && s === GO) continue; const d = -((C.px(a)-f[0])*f[3]+(C.pz(a)-f[1])*f[4]); if (d < -3 || d > 4.2 || v <= 0 && d > 1.2) continue; if (C.role[a] === MV.sit+1 && d > .6 && this.r.cops.trio.length < 3 && rnd() < .05) { const p = C.up[a] ? C.full.find(q => q.crowd === a) : C.raise(a); this.mark[a] = 2; if (p) this.r.cops.lead(p); } else if (rnd() < .25 || d < .8) this.leave(a, rnd() < .3 && f); }
    const P = this.g.player, dx = P.pos.x-f[0], dz = P.pos.z-f[1], d = -(dx*f[3]+dz*f[4]); if (!P.car && P.alive && !P.hero.rag && v > 0 && d > -1 && d < 1.1 && Math.abs(dx*f[4]-dz*f[3]) < 7) { P.vx -= f[3]*1.4; P.vz -= f[4]*1.4; this.g.rig.kick(.05); }
  }
  // ------------------------------------------------------------------ home, and what stays behind
  goHome() { const C = this.r.crowd, L = this.O2 = Int32Array.from({ length:this.n }, (_, i) => i); this.gi = 0; for (let i = this.n-1; i > 0; i--) { const j = Math.floor(rnd()*(i+1)), q = L[i]; L[i] = L[j]; L[j] = q; } for (const a of this.M) if (this.mark[a] === 1 && C.st[a] !== OFF) this.leave(a); this.litter(); for (const a of this.row) if (C.st[a] === PATH) C.flow.rv[a] = 0; this.cannon.fire(null); this.cannon.go = null; }
  homeward(n) { const C = this.r.crowd, W = C.flow; while (n-- > 0 && this.gi < this.n) { const a = this.O2[this.gi++]; if (C.st[a] === OFF || this.mark[a] || rnd() < .012) continue; const x = C.px(a), z = C.pz(a); if (!this.seen(x, z, 95) && rnd() < .8) { C.off(a); continue; } const id = this.out[x > 60 ? rnd() < .5 ? 'B' : 'G' : rnd() < .5 ? z < -64 ? 'W' : 'S' : z < -64 ? 'N' : 'I'], R = W.routes[id]; C.hx[a] = R.x[R.n-1]; C.hz[a] = R.z[R.n-1]; W.path(a, id, this.where(R, x), rnd()*2-1, .85+rnd()*.35); } }
  /** paper, cups and signs on the road, one draw call */
  litter() {
    if (this.lit) return; const C = this.r.crowd, N = 900, q = new THREE.BoxGeometry(.2, .015, .15), m = this.lit = new THREE.InstancedMesh(q, this.g.landmarks.mat('plain'), N), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), V = new THREE.Vector3(), E = new THREE.Euler(), K = [[.86,.85,.80],[.80,.14,.10],[.10,.28,.62],[.72,.60,.42],[.90,.90,.92],[.16,.40,.20]], c = new THREE.Color(), P = this.LP = new Float32Array(N*2); q.setAttribute('aL', new THREE.BufferAttribute(new Float32Array(24), 1)); q.setAttribute('color', new THREE.BufferAttribute(new Float32Array(72).fill(1), 3));
    let k = 0; for (let i = 0; i < N*6 && k < N; i++) { const s = rnd() < .1 && this.seats.length ? any(this.seats) : null, x = s ? s.x : PLACE.x0+rnd()*(PLACE.x1-PLACE.x0), z = s ? s.z : PLACE.z0+rnd()*(PLACE.z1-PLACE.z0); if (!s && !C.free(x, z)) continue; const u = rnd(), cup = u >= .5 && u < .8; E.set((rnd()-.5)*.25, rnd()*6.28, (rnd()-.5)*.25); Q.setFromEuler(E); if (u < .5) S.set(.6+rnd(), 1, .6+rnd()); else if (cup) S.set(.42, 5, .55); else S.set(2.4+rnd()*1.4, .8, 2+rnd()); V.set(x, C.level(x, z)+(cup ? .042 : .012), z); m.setMatrixAt(k, M.compose(V, Q, S)); m.setColorAt(k, c.setRGB(...K[u >= .8 ? 3 : Math.floor(rnd()*K.length)])); P[k*2] = x; P[k*2+1] = z; k++; } m.count = k; m.frustumCulled = false; m.receiveShadow = true; m.name = 'litter'; this.g.R.scene.add(m);
  }
  /** takes away what lies near a point */
  sweep(x, z, r) { const m = this.lit, L = this.LP; let n = 0; if (m) for (let i = 0; i < m.count; i++) if ((L[i*2]-x)**2+(L[i*2+1]-z)**2 < r*r) { m.setMatrixAt(i, NONE); L[i*2] = 1e9; n++; } if (n) m.instanceMatrix.needsUpdate = true; return n; }
  /** people with brooms, near the player if possible */
  cleaners() {
    const g = this.g, P = g.people, C = this.r.crowd, B = g.bodies, av = B.av.construction_male_07?.slots ? B.av.construction_male_07 : B.ready.find(a => a.sex === 'm'), c = g.started ? g.player.pos : g.R.cam.position; if (av) for (let i = 0; i < 4; i++) { let x = clamp(c.x+(i-1.5)*22+12, PLACE.x0+10, PLACE.x1-30); const z = [-78,-60,-50,-72][i]; for (let k = 0; k < 12 && !C.free(x, z); k++) x -= 1.5; const p = P.add(av, { state:'sit' }); p.x = x; p.z = z; p.y = C.level(x, z); p.yaw = -Math.PI/2; p.keep = true; p.wear = [['broom','handR']]; p.act('sweep'); p.w = 0; p.next = P.time+2+i*4; p.brain = (p, dt) => this.brush(p, dt); this.staff.push(p); }
  }
  brush(p, dt) {
    const g = this.g, P = g.people, C = this.r.crowd; if (p.state !== 'sit') { p.brain = null; p.keep = false; return; } p.v = 0; const s = Math.sin(p.yaw), c = Math.cos(p.yaw); if (C.open(p.x+s*.7, p.z+c*.7)) { p.x += s*.32*dt; p.z += c*.32*dt; } else p.yaw += Math.PI*.6; p.y = damp(p.y, C.level(p.x, p.z), 6, dt); if ((p.w -= dt) < 0) { p.w = .6; if (this.sweep(p.x+s*.8, p.z+c*.8, 1.6) && p.d2 < 900) g.particles?.emit('dust', p.x+s, p.y+.1, p.z+c, 1, [0, .2, 0], .4, { size:.4, o:.5 }); } if (p.d2 < 144 && P.time > p.next && p.say < P.time) { p.next = P.time+8+rnd()*8; p.speak(tr(any(OVER.clean))); }
  }
  // ------------------------------------------------------------------ what is heard when nobody speaks on the stage
  talk() {
    const r = this.r, C = r.crowd, p = this.phase, k = this.k++; C.song = null; const chant = L => { L = r.heard(L); r.shout(L[k%L.length], 2); }, sing = () => { C.set('sing'); C.song = r.chant = 'chant_oh'; r.reaction = 'sing'; r.say('sing'); r.wait = 15.4; }, calm = s => { r.reaction = null; C.set('calm'); r.say('gap'); r.wait = s; };
    if (p === 'arrive') { if (k%2 === 0) { C.set('calm'); r.reaction = null; r.pa(WARM[(k>>1)%WARM.length], 'warm'+k); r.wait += 6; } else if (this.t > this.len*.5) chant(); else calm(14); } else if (p === 'march') { if (k%3 === 2) calm(7); else chant(); } else if (p === 'sit') { if (k%3 === 0) sing(); else if (k%3 === 1) calm(8); else chant(); } else if (p === 'clear') { if (k%2) { C.set('boo'); r.reaction = null; r.wait = 6; } else chant(); } else r.wait = 1e9;
  }
  /** the waiting drivers have an opinion as well */
  honk() { const g = this.g, c = this.cars.length && this.t > this.ht && any(this.cars); if (!c) return; this.ht = this.t+2+rnd()*5; if (c.gone || dist2(c.x, c.z, g.R.cam.position.x, g.R.cam.position.z) > 150*150) return; g.sound.play(rnd() < .5 ? 'horn_1' : 'horn_4', { x:c.x, y:c.y+1, z:c.z, vol:.5, ref:8, dur:.4 }); }
  // ------------------------------------------------------------------ one frame
  update(dt) {
    const r = this.r, p = this.phase; if (!p) return; this.t += dt; this.burn(dt); this.cannon.update(dt); if ((this.tk -= dt) > 0) return; const h = .2-this.tk, over = this.t > this.len; this.tk = .2;
    if (p === 'arrive') { const k = clamp(this.t/(this.len*.9)); this.fill(this.n*(.09+.91*k*k*(1.8-.8*k))); this.sm += h*6; while (this.sm > 1) { this.sm--; this.streams(); } if (over && this.lo >= this.hi) r.to('stage'); }
    else if (p === 'march') { this.gn += h*this.M.length/Math.max(60, this.len*.42); const n = Math.floor(this.gn); this.gn -= n; this.go(n); if (over) r.to('sit'); }
    else if (p === 'sit') { this.go(4); this.honk(); if (over) r.to('clear'); }
    else if (p === 'clear') { this.mi = this.M.length; this.honk(); this.advance(); if (this.done && !this.dt) this.dt = this.t+8; if (this.dt && this.t > this.dt || this.t > this.len*1.8) r.to('home'); }
    else if (p === 'home') { this.homeward(Math.ceil(this.n*h/(this.len*.7))); if (over) r.to('after'); }
    else if (p === 'after' && over) { this.phase = null; r.over(); }
  }
  clear() {
    const g = this.g; g.sky.speed = SPEED; this.cannon.clear(); for (const c of this.cars) { if (c === g.player.car || c.mine) continue; if (c.v) g.cars.sleep(c); c.gone = true; const i = g.cars.loose.indexOf(c); if (i >= 0) g.cars.loose.splice(i, 1); } this.cars = []; for (const p of this.staff) if (!p.gone) g.people.remove(p); this.staff = []; if (this.fire) { this.fire.o.removeFromParent(); this.fire.o.geometry.dispose(); g.emit('fire', { id:'ayalon', x:this.fx, y:this.fy, z:this.fz, on:false }); this.fire = null; } if (this.lit) { this.lit.removeFromParent(); this.lit.dispose(); this.lit = null; } this.phase = null; this.row = []; this.M = [];
  }
}
