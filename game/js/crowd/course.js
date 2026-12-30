// The evening from the first people to the last cleaner. The street fills from Habima, Ibn Gabirol and Begin, the programme runs, the front of the crowd marches down to the Ayalon and sits down around a small fire,
// the police clear the road, people go home, litter and sweepers stay. Every part has its hours (data/rally.js, COURSE); the clock of the game runs along.
import { THREE, Geo } from '../render/shared.js';
import { clamp, damp, hash, dist2 } from '../core/util.js';
import { lang, t } from '../core/i18n.js';
import { PLACE, COURSE, WARM, MARCH, SIT, OVER, RETORT } from '../../data/rally.js';
import { Car, pickPaint } from '../actors/cars.js';
import { Cannon } from './jet.js';
import { FS } from './far.js';
import { AT, RUN, GO, PATH, OFF } from './flow.js';
import { CAMP } from './crowd.js';
import { MV } from './moves.js';
const rnd = Math.random, tr = q => q[lang() === 'en' ? 1 : 0], any = L => L[Math.floor(rnd()*L.length)], SPEED = 1/60, NONE = new THREE.Matrix4().makeScale(0, 0, 0);
/** the ways into the street, from outside to inside: [x, z, half width]; W and S come from Habima, N and I along Ibn Gabirol, B and G along Begin. Inside the street people walk in a line along two lanes that the crowd leaves free */
const NORTH = [[-380,-79,1],[330,-79,1]], SOUTH = [[-380,-62,1],[-190,-62,1],[-100,-47.5,1],[330,-47,1]], WAYS = {
  W:[[-664,-140,4],[-640,-136,4],[-600,-128,4],[-560,-120,4],[-500,-110,4],[-480,-105,4],[-440,-97,4],[-424,-92,4],[-404,-84,3],...NORTH],
  S:[[-664,-136,4],[-640,-132,4],[-600,-124,4],[-560,-117,4],[-500,-108,4],[-480,-102,4],[-440,-93,4],[-424,-86,4],[-404,-70,3],...SOUTH],
  N:[[-434,-260,3.5],[-428,-220,3.5],[-425,-180,3.5],[-424,-140,3.5],[-421,-110,4],[-408,-88,3],...NORTH],
  I:[[-414,80,3],[-413,0,3],[-411,-44,3],[-396,-64,3],...SOUTH],
  B:[[462,-300,5],[444,-260,5],[428,-220,5],[412,-180,5],[397,-140,5],[389,-118,5],[385,-98,5],[378,-84,4],[362,-79,3],[348,-79,2.5],...[...NORTH].reverse()],
  G:[[365,80,5],[373,58,5],[383,20,4],[397,-10,4],[402,-40,5],[380,-59,5],[362,-53,3],[348,-43,2.5],...[...SOUTH].reverse()] };
/** those lanes as boxes for Crowd.raster: x, z, half length, half width, yaw */
export const LANES = [[-25, -79, 357, 1.1, 0], [-285, -62, 97, 1.1, 0], [-145, -54.75, 46, 1.1, -Math.atan2(14.5, 90)], [115, -47.2, 217, 1.1, 0]];
/** from the stage to the head of the ramp, both sides of the stage */
const EAST = [[410,-58,7],[440,-54,7],[500,-47,7],[560,-41,6],[598,-40,5],[611,-58,4],[612,-76,2.6]], HEADS = [[[100,-79,4.5],[330,-79,3.5],[348,-79,2.5],[366,-76,3.5],[384,-66,6],...EAST], [[100,-48,4],[330,-46.5,3.5],[348,-43,2.5],[355,-49,3],[364,-58,4],[384,-61,6],...EAST]];
/** is x, z within 9 m of the way of the march east of the stage? */
const onWay = (x, z, r2 = 81) => { for (const H of HEADS) for (let i = 1; i < H.length; i++) { const a = H[i-1], b = H[i], X = b[0]-a[0], Z = b[1]-a[1]; if (Math.abs(X) > 200) continue; const k = clamp(((x-a[0])*X+(z-a[1])*Z)/(X*X+Z*Z || 1)); if (dist2(x, z, a[0]+X*k, a[1]+Z*k) < r2) return true; } return false; };
export class Course {
  constructor(r) { this.r = r; this.g = r.g; this.phase = null; this.t = 0; this.tk = 0; this.cannon = new Cannon(r); this.fire = null; this.cars = []; this.staff = []; }
  /** where and when somebody joins who comes at the beginning of a part */
  entry(phase = 'stage') { const c = COURSE[phase] || COURSE.stage; return { hours:c.from, at:c.at }; }
  get len() { return COURSE[this.phase]?.s || 1e9; }
  // ------------------------------------------------------------------ building up
  begin(phase = 'stage') {
    const C = this.r.crowd, W = C.flow; this.n = C.n0; this.t = this.tk = this.k = 0; this.in = {}; this.out = {}; for (const k in WAYS) { this.in[k] = W.route(WAYS[k], a => W.home(a)); this.out[k] = W.route(WAYS[k].map(([x, z, w]) => [x, z, w === 1 ? 4 : w]).reverse(), a => this.gone(a)); } C.folk.ways = [NORTH, SOUTH].flatMap(L => [L, [...L].reverse()]).map(L => W.route(L, a => W.home(a)));
    // everybody by distance from the stage, a little mixed: the front fills first and marches first. Whoever came together stays together
    const K = new Float32Array(this.n), G = C.grp, S = C.sets || []; this.ord = new Int32Array(this.n); for (const q of S) q.k = 1e9; for (let a = 0; a < this.n; a++) { this.ord[a] = a; K[a] = C.ds[a]+C.F[a*FS+10]*110-(C.hx[a] > 356 && onWay(C.hx[a], C.hz[a], 49) ? 500 : 0); const q = S[G[a]]; if (q) q.k = Math.min(q.k, K[a]); } for (let a = 0; a < this.n; a++) { const q = S[G[a]]; if (q) K[a] = q.big ? C.ds[q.a]+C.F[q.a*FS+10]*110-(q.k < 0 ? 500 : 0) : q.k; } this.ord.sort((a, b) => K[a]-K[b] || G[a]-G[b] || a-b); this.w0 = { g:-1 }; this.lo = 0; this.hi = this.n; this.due = false; this.mark = new Uint8Array(C.N); this.M = []; this.row = []; this.mi = this.gi = 0; this.blocked = this.done = false; this.dt = this.ht = this.gn = this.gh = this.sm = 0; this.phase = null; this.O2 = null; this.gtime = 0; this.bangs = 0; C.own2 = new Map(); this.ayalon();
    if (/sit|clear/.test(phase)) { this.blockade(); this.march(); this.M.forEach((a, i) => { this.depart(a, i); this.arrived(a); C.sit(a); }); this.mi = this.M.length; } if (/march|sit|clear/.test(phase)) this.shuffle(); if (/sit|clear|home|after/.test(phase)) { this.blockade(); for (let i = 0; i < this.n; i++) { const a = this.O2 ? this.O2[i] : i; if (!this.mark[a] && rnd() < { sit:.3, clear:.5, home:.7, after:.985 }[phase]) C.off(a); } }
  }
  /** the road and the ramp from the street map: middle of the road by metres, places to sit and stand, the way down and up again */
  ayalon() {
    const G = this.g.graph, C = this.r.crowd, W = C.flow, at = (l, s) => { const p = G.at(l, s, l.mid); return [p.x, p.z, p.y, p.dx, p.dz]; }, here = p => Math.hypot(p[0]-694, p[1]+330) < 9; this.road = this.ramp = this.north = null; this.more = []; this.seats = []; this.stands = []; for (const l of G.links) { if (l.cls !== 'motorway') continue; const a = at(l, 0), b = at(l, l.len); if (here(a) && b[1] > a[1]) { if (l.w > 10) this.road = l; else this.ramp = l; } else if (here(b) && l.w > 10) this.north = l; } if (!this.road || !this.ramp) return;
    const down = []; for (let s = this.ramp.len-8; s > 44; s -= 13) { const p = at(this.ramp, s); down.push([p[0], p[1], 1.9, p[2]+.02]); } const y = L => L.map(q => [...q, C.level(q[0], q[1])]), up = [...down].reverse(), f = this.at(44); this.fx = f[0]; this.fz = f[1]; this.fy = f[2]; this.more = (this.r.R.temperature > .6 ? [[70, 3.7], [101, -3.4]] : []).map(([s, o]) => { const p = this.at(s); return [p[0]+p[4]*o, p[1]-p[3]*o, p[2]]; }); this.downR = HEADS.map(h => W.route([...y(h), ...down], a => { this.arrived(a); W.home(a); })); this.upR = W.route([...up, ...y([[611,-58,4],[600,-40,5],[606,-10,5],[604,30,5]])], a => this.gone(a));
    // which lanes lie on the far side of the road, seen from the ramp
    const q = this.at(50); this.far = this.road.off.map(o => { const p = G.at(this.road, 50, o); return (p.x-q[0])*q[4]-(p.z-q[1])*q[3] > 0; });
    for (let s = 12; s < 178; s += .92) { const p = this.at(s), core = s < 84; for (let o = -6.9; o <= 6.9; o += .92) { const h = hash(Math.round(s*9), Math.round(o*7)); if (h > (core ? .9 : s < 110 ? .5 : .22)) continue; const e = o+(hash(s*3|0, o*5|0)-.5)*.4, k = (h-.45)*.5, x = p[0]+p[4]*e+p[3]*k, z = p[1]-p[3]*e+p[4]*k, d = Math.hypot(x-this.fx, z-this.fz); if (d < 2.6 || this.more.some(q => dist2(q[0], q[1], x, z) < 4)) continue; const sit = s > 21 && s < 76 && h < .82; (sit ? this.seats : this.stands).push({ x, z, sit, d:d+h*14, yaw:d < 10 ? Math.atan2(this.fx-x, this.fz-z) : Math.atan2(-p[3], -p[4])+(h-.4)*.8 }); } } this.seats.sort((a, b) => a.d-b.d); this.stands.sort((a, b) => a.d-b.d);
  }
  /** middle of the closed road at metre s, counted from the bridge towards the south: x, z, y and the direction of growing s */
  at(s) { const p = this.g.graph.at(this.road, s, this.road.mid); return [p.x, p.z, p.y, p.dx, p.dz]; }
  /** metre of a way at which it passes x inside the closed street */
  where(R, x, z) { if (x > 356 && z !== undefined) { const s = this.r.crowd.flow.metre(R, x, z), W = this.r.crowd.flow; W.point(R, s, 0); if (dist2(W.tx, W.tz, x, z) < 45*45) return s; } for (let i = 1; i < R.n; i++) { const a = R.x[i-1], b = R.x[i]; if (R.z[i] > -90 && R.z[i-1] > -90 && R.z[i] < -40 && R.z[i-1] < -40 && Math.abs(b-a) > 30 && (x-a)*(x-b) <= 0) return R.s[i-1]+Math.abs(x-a); } return Math.abs(x-R.x[0]) < Math.abs(x-R.x[R.n-1]) ? 0 : R.len-1; }
  /** 1 on the blocked road, 0 far away from it */
  get presence() { if (!this.blocked) return 0; const c = this.g.started ? this.g.player.pos : this.g.R.cam.position, dx = Math.max(612-c.x, 0, c.x-700), dz = Math.max(-335-c.z, 0, c.z+100); return clamp(1-Math.hypot(dx, dz)/90); }
  // ------------------------------------------------------------------ the next part
  to(phase) {
    const g = this.g, r = this.r, C = r.crowd, Q = COURSE[phase]; this.phase = phase; this.t = 0; this.k = 0; if (this.free) g.sky.speed = SPEED/4; else if (Q) { if (g.sky.hours < Q.from-.02 || g.sky.hours > Q.to) g.sky.hours = Q.from; g.sky.speed = Math.max(.0004, (Q.to-g.sky.hours)/Q.s); } const say = L => { C.lines = L.map(tr); };
    if (phase === 'arrive') { this.due = true; for (let a = 0; a < this.n; a++) C.off(a); this.fill(this.n*.09, true); this.streams(true); r.bring(r.R.program[0]); r.wait = 6; }
    else if (phase === 'march') { this.blockade(); this.march(); this.shuffle(); this.litter(); say(MARCH.say); this.title(MARCH); C.set('cheer'); r.bring(r.R.program[0]); r.wait = r.pa(MARCH.host, 'march')+1; }
    else if (phase === 'sit') { say(SIT.say); this.litter(); this.bonfire(); this.drivers(); this.title(SIT); r.bring(null); r.wait = 2; }
    else if (phase === 'clear') { say(RETORT); this.litter(); this.bonfire(); this.drivers(); this.police(); }
    else if (phase === 'home') { say(OVER.say); this.litter(); this.title(OVER); this.reopen(); this.shuffle(); C.song = null; C.set('calm'); r.bring(null); r.wait = 1e9; for (const a of this.M) if (this.mark[a] === 1 && C.st[a] !== OFF) this.leave(a); }
    else if (phase === 'after') { r.wait = 1e9; C.song = null; C.set('calm'); this.litter(); this.cleaners(); }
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
      const id = this.in[x > 356 ? z < -60 ? 'B' : 'G' : x > 120 && rnd() < .45 ? rnd() < .5 ? 'B' : 'G' : z < -64 ? rnd() < .8 ? 'W' : 'N' : rnd() < .8 ? 'S' : 'I'], R = W.routes[id], s1 = this.where(R, x, z), lat = rnd()*2-1; let s0 = Math.max(0, s1-14); for (let i = 0; i < 9 && s0 > 0; i++) { W.point(R, s0, lat); if (!this.seen(W.tx, W.tz)) break; s0 = Math.max(0, s0-12); } this.walk(a, id, s0, lat); }
  }
  /** somebody sets off at metre s of a way; those who came together walk next to and behind each other, as fast as the slowest */
  walk(a, id, s, lat) {
    const C = this.r.crowd, W = C.flow, g = C.grp[a], G = this.w0, R = W.routes[id], old = C.old[a] === 2; let v = (old ? .80 : C.old[a] ? .95 : 1)+rnd()*.22; if (g >= 0) { if (G.g !== g) { G.g = g; G.id = id; G.s = s; G.lat = clamp(lat, -.6, .6); G.i = 0; const big = C.sets[g].big; G.v = (big ? .84 : old ? .82 : .92)+rnd()*.14; } const i = G.i++, w = Math.max(1, R.w[0]); id = G.id; s = Math.max(0, G.s-(i>>1)*.62-rnd()*.3); lat = clamp(G.lat+((i&1 ? 1 : -1)*(.42+rnd()*.35))/w, -1, 1); v = G.v/W.own(a); }
    const q = W.routes[id]; W.point(q, s, lat); C.back(a, W.tx, W.tz); W.path(a, id, s, lat, v, this.where(q, C.hx[a], C.hz[a]));
  }
  /** the next latecomer starts at metre s of a way, with everybody who came along; returns how many */
  enter(k, s) { if (this.hi <= this.lo) return 1; const C = this.r.crowd, g = C.grp[this.ord[this.hi-1]], lat = rnd()*2-1; let n = 0; do { const a = this.ord[--this.hi]; if (!n && C.hx[a] > 356) { k = C.hz[a] < -60 ? 'B' : 'G'; s = Math.min(s, 150); } this.walk(a, this.in[k], s, lat); n++; } while (g >= 0 && this.hi > this.lo && C.grp[this.ord[this.hi-1]] === g); return n; }
  /** people who come on foot from outside: a steady stream; first = the ways are full of people already */
  streams(first) { if (first) { for (const [k, n, l] of [['W',150,420],['S',140,420],['N',80,200],['I',50,150],['B',70,260],['G',50,170]]) for (let i = 0; i < n;) i += this.enter(k, rnd()*l); return 0; } const u = rnd(); return this.enter(u < .3 ? 'W' : u < .58 ? 'S' : u < .74 ? 'N' : u < .84 ? 'I' : u < .93 ? 'B' : 'G', rnd()*3); }
  // ------------------------------------------------------------------ the march
  /** no traffic on the way to the Ayalon and on the road itself; what comes from the north has to wait in front of the people */
  blockade() {
    if (this.blocked || !this.road) return; this.blocked = true; const r = this.r, g = this.g, G = g.graph, C = g.cars, K = r.crowd, shut = [this.road, this.ramp]; K.low = true; for (const l of G.links) { if (r.closed.has(l) || l.cls === 'motorway' && l.w < 6 || l === this.north || l === this.road) continue; let k = 0; for (let s = 2; s < l.len; s += 6) { const p = G.at(l, s, l.mid); if (p.x > 335 && onWay(p.x, p.z) && Math.abs(p.y-g.city.T(p.x, p.z)) < 2) k++; } if (k > 1 || k && l.len < 14) shut.push(l); } for (const l of shut) { l.open = l.open.map(() => false); r.closed.add(l); } C.flow(); for (const L of [C.traffic, C.active]) for (const c of [...L]) if (c.ai && (r.closed.has(c.link) || c.link === this.north)) C.remove(c); C.px = 1e9; if (this.north) { this.north.halt = this.north.off.map(() => true); this.north.go = true; }
    // the barriers at Begin are opened, the officers there step aside
    r.edge.open(onWay); for (let a = K.n0; a < K.n; a++) if (K.camp[a] === CAMP.POLICE && K.st[a] !== OFF && onWay(K.px(a), K.pz(a))) { const up = K.hz[a] < -64; for (let z = K.hz[a]; z > -104 && z < -20; z += up ? -1 : 1) if (!onWay(K.hx[a], z) && K.open(K.hx[a], z)) { K.seat(a, K.hx[a], z, up ? 0 : Math.PI, 0); break; } K.flow.home(a); }
  }
  /** cars that wait in front of the people; the ordinary traffic would need too long to pile up */
  queue() {
    const N = this.north, g = this.g, C = g.cars, G = g.graph, p = g.player.pos; if (!N || (p.x-694)**2+(p.z+330)**2 > 270*270) return; for (let i = 0; i < N.off.length; i++) { if (!N.halt?.[i]) continue; const L = N.cars[i]; let s = N.len-4; for (const c of L) if (c.speed < 3) s = Math.min(s, c.s-C.extra(c)-4.7-hash(c.id, 3)*1.6); if (s < N.len-46) continue; const T = ['sedan','hatch','suv','sedan','van','taxi','hatch','pickup','suv'].filter(q => g.look.has(q)), type = T[Math.floor(rnd()*T.length)], q = G.at(N, s, N.off[i]); if (this.seen(q.x, q.z, 70) && this.t > 3) continue; const c = new Car(type, { x:q.x, y:q.y, z:q.z, yaw:q.yaw, c1:pickPaint(rnd()), dirt:.03+rnd()*rnd()*.5, ai:true, link:N, lane:i, s, speed:0, mood:.85+rnd()*.3, blink:0 }); c.s -= C.extra(c); C.plan(c); L.push(c); C.traffic.push(c); }
  }
  park(type, x, z, y, yaw) { const g = this.g, c = new Car(type, { x, z, yaw, dirt:.08, c1:[.94,.94,.94] }); c.y = y+g.cars.lift(c); c.nx = c.nz = 0; c.ny = 1; g.cars.loose.push(c); this.cars.push(c); return c; }
  /** those who march: everybody from the front of the street, as long as there is room on the road; flags and signs stand, the others sit. The first of a group takes the next free place, the others those around it */
  march() {
    if (this.M.length || !this.road) return; const C = this.r.crowd, A = this.seats, B = this.stands; let i = 0, j = 0, G = -1, L = A, q0 = null; this.Q0 = []; for (const q of [...A, ...B]) q.a = 0;
    const next = L => { let k = L === A ? i : j; while (k < L.length && L[k].a) k++; if (L === A) i = k; else j = k; return L[k]; }, by = (L, p) => { let b = null, bd = 36; for (const q of L) { const d = q.a ? 99 : dist2(q.x, q.z, p.x, p.z); if (d < bd) { bd = d; b = q; } } return b; }; const band = new Set((C.bands || []).flatMap(b => b.ids)); let ring = 0; for (let k = 0; k < this.n; k++) { const a = this.ord[k], g = C.grp[a]; if (C.st[a] === OFF || C.hx[a] < 96 || C.fig[a] && !this.r.cast.goes(a)) continue; let q; if (band.has(a)) { const s = 88+(ring>>3)*14, w = (ring&7)*.785, p = this.at(s), R = (ring&7) ? 1.5 : 0; ring++; const x = p[0]+p[4]*(ring > 8 ? 3 : -3)+Math.sin(w)*R, z = p[1]-p[3]*(ring > 8 ? 3 : -3)+Math.cos(w)*R; q = { x, z, sit:false, yaw:R ? w+Math.PI : Math.atan2(-p[3], -p[4]), d:60, band:true }; } else { if (g < 0 || g !== G) { G = g; q0 = null; L = (C.role[a] > .5 || !next(A) || rnd() > A.length/(A.length+B.length)) && next(B) ? B : A; } q = q0 && by(L, q0) || next(L) || next(L === A ? B : A); if (!q) break; q0 ||= q; q.a = 1; } this.M.push(a); this.Q0.push(q); }
  }
  /** somebody of the march sets off: the place on the road is the new home */
  depart(a, i) { const C = this.r.crowd, q = this.Q0[i]; C.hx[a] = q.x; C.hz[a] = q.z; C.hy[a] = C.level(q.x, q.z); C.hw[a] = q.yaw; this.mark[a] = 1; (this.qi ||= new Int32Array(C.N))[a] = i; }
  /** on the road: flags are put away by those who sit down, some link their arms */
  arrived(a) { const C = this.r.crowd, q = this.Q0[this.qi[a]]; if (this.mark[a] !== 1 || !q || q.band) return; if (q.sit) { C.drop(a); C.role[a] = MV.sit+1; } else if (q.d > 38 && q.d < 52 && C.role[a] < .5 && rnd() < .3) C.role[a] = MV.link+1; }
  go(n) { const C = this.r.crowd, W = C.flow, G = this.w2 ||= {}; while (n-- > 0 && this.mi < this.M.length) { const i = this.mi++, a = this.M[i], g = C.grp[a], x = C.px(a), z = C.pz(a); if (C.st[a] === OFF) continue; this.depart(a, i);
      if (g < 0 || G.g !== g) { G.g = g; G.i = 0; G.id = this.downR[z < -62 ? 0 : 1]; G.lat = rnd()*2-1; G.v = 1.08+rnd()*.26; G.far = rnd()*Math.min(260, 40+this.t*2.4+(this.M.length-i)*.12); } /* friends keep step with each other */ const id = G.id, R = W.routes[id], k = G.i++, lat = g < 0 ? G.lat : clamp(G.lat*.7+(k&1 ? 1 : -1)*(.4+rnd()*.3)/Math.max(1, R.w[0]), -1, 1); let s = Math.max(0, this.where(R, x, z)); // out of sight the first ones have already covered a part of the way
      if (G.far && !this.seen(x, z, 110)) { const e = s+G.far; W.point(R, e, lat); if (!this.seen(W.tx, W.tz, 110)) { s = e; C.F[a*FS+1] = R.y ? W.ty : C.level(W.tx, W.tz); C.steer(a, W.tx, W.tz, 0, 0, 0); } else G.far = 0; } else G.far = 0; W.path(a, id, s, lat, g < 0 ? G.v : G.v/W.own(a)); } }
  // ------------------------------------------------------------------ on the road
  /** a small fire of planks and signs inside a ring of stones, and three old tyres that smoulder at the edge of the road */
  bonfire() {
    if (this.fire || !this.road) return; const g = this.g, b = new Geo(), x = this.fx, y = this.fy, z = this.fz; for (let i = 0; i < 11; i++) { const a = i*2.399, r = .42+hash(i, 2)*.25, h = .10+(i%4)*.09; b.bar([x+Math.cos(a)*r, y+h*.4, z+Math.sin(a)*r], [x-Math.cos(a+.4)*r*.7, y+h+.12, z-Math.sin(a+.4)*r*.7], .035+hash(i, 5)*.02, i%3 ? [.34,.25,.16] : [.05,.045,.04], 0, 5); } for (let i = 0; i < 9; i++) { const a = i*.698; b.box(x+Math.cos(a)*.78, y-.02, z+Math.sin(a)*.78, .2, .13, .16, [.2,.19,.18], 0); }
    for (const [X, Z, Y] of this.more) { for (let i = 0; i < 8; i++) { const a = i*2.399, r = .3+hash(i, 4)*.2, h = .08+(i%4)*.08; b.bar([X+Math.cos(a)*r, Y+h*.4, Z+Math.sin(a)*r], [X-Math.cos(a+.4)*r*.7, Y+h+.1, Z-Math.sin(a+.4)*r*.7], .03+hash(i, 6)*.02, i%3 ? [.34,.25,.16] : [.05,.045,.04], 0, 5); } for (let i = 0; i < 7; i++) { const a = i*.898; b.box(X+Math.cos(a)*.6, Y-.02, Z+Math.sin(a)*.6, .18, .12, .15, [.2,.19,.18], 0); } }
    const p = this.at(17), tx = this.tx = p[0]-p[4]*5.6, tz = this.tz = p[1]+p[3]*5.6, ty = this.ty = p[2]; for (let k = 0; k < 3; k++) { const X = tx+(k === 2 ? .3 : k*.1), Z = tz+(k === 2 ? .66 : 0), Y = ty+(k === 1 ? .32 : .11); for (let i = 0; i < 12; i++) { const a = i*.5236, c = (i+1)*.5236; b.bar([X+Math.cos(a)*.24, Y, Z+Math.sin(a)*.24], [X+Math.cos(c)*.24, Y, Z+Math.sin(c)*.24], .105, [.035,.034,.036], 0, 7); } }
    this.fire = { o:new THREE.Mesh(b.build(), g.landmarks.mat('plain')), k:1, t:0, e:0, on:false, wet:0 }; this.fire.o.castShadow = true; g.R.scene.add(this.fire.o); const L = [...this.more.map(q => [q[0], q[1], 14, [250,140,58]]), [x, z, 25, [250,138,54]], [x, z, 9, [255,176,84]], [tx, tz, 10, [190,96,40]]]; for (const s of [4, 34, 64, 94, 124, 154]) { const p = this.at(s); L.push([p[0], p[1], 38, s < 10 ? [186,178,160] : [150,140,120]]); } /* down in the cut lamp light counts a quarter (shared.js), so these are strong */ this.r.light(this.r.mastL, L);
  }
  burn(dt) {
    const f = this.fire, g = this.g, x = this.fx, y = this.fy, z = this.fz, P = g.particles; if (!f) return; const c = g.R.cam.position, d = Math.hypot(c.x-x, c.z-z), w = this.cannon.wets(x, z, 3); f.t += dt; if (w || this.phase === 'home' || this.phase === 'after') f.k = Math.max(0, f.k-dt*(w ? .3 : .05)); if (w && f.k > 0 && rnd() < dt*20) P?.emit('mist', x+(rnd()-.5), y+.3, z+(rnd()-.5), 1, [0, 1.6, 0], .5, { size:1.3 });
    if (P && d < 120 && f.k > .02) { if (rnd() < dt*34*f.k) P.emit('fire', x+(rnd()-.5)*.7, y+.25+rnd()*.25, z+(rnd()-.5)*.7, 1, [0, 1.1+rnd(), 0], .35, { size:.9+rnd()*.7 }); for (const q of this.more) if (rnd() < dt*20*f.k) P.emit('fire', q[0]+(rnd()-.5)*.5, q[2]+.22+rnd()*.2, q[1]+(rnd()-.5)*.5, 1, [0, .9+rnd()*.8, 0], .3, { size:.7+rnd()*.5 }); if (rnd() < dt*5*f.k) P.emit('spark', x, y+.6, z, 1, [(rnd()-.5)*.8, 2.2+rnd()*1.6, (rnd()-.5)*.8], .5, { life:2.6 }); if (rnd() < dt*3) P.emit('smoke', x, y+1.2, z, 1, [.2, 1.2, .1], .3, { size:.8, o:.4 }); if (rnd() < dt*11*f.k) P.emit('fire', this.tx+(rnd()-.5)*.5, this.ty+.3, this.tz+(rnd()-.5)*.6, 1, [0, .7+rnd()*.5, 0], .25, { size:.6 }); if (rnd() < dt*7*f.k) P.emit('dark', this.tx, this.ty+.7, this.tz, 1, [.35, 1.7, .15], .3, { size:1, o:.75 }); }
    if ((f.e -= dt) <= 0) { f.e = .3; const on = f.k > .05; if (on || f.on) g.emit('fire', { id:'ayalon', x, y:y+.4, z, on }); f.on = on; }
  }
  /** the light of the fire itself, called while the glows of the night are collected */
  glow(n) { const f = this.fire; if (f && f.k > .02) { const w = .8+.2*Math.sin(f.t*13)*Math.sin(f.t*7.3), v = .8+.2*Math.sin(f.t*9.1); n.add(this.fx, this.fy+.7, this.fz, 2.6*f.k, 3.2*w, 1.25*w, .32*w); for (const q of this.more) n.add(q[0], q[2]+.55, q[1], 1.7*f.k, 2.4*v, .94*v, .24*v); n.add(this.tx, this.ty+.5, this.tz, 1.3*f.k, 1.9*v, .7*v, .16*v); } }
  /** drivers have got out: some argue, some look at their watch, some stay for the evening */
  drivers() {
    if (this.dr || !this.north) return; const C = this.r.crowd, N = this.north, G = this.g.graph, L = SIT.drivers.map(tr), D = this.dr = []; for (let k = 0; k < 5; k++) { const i = k%Math.max(1, N.off.length-1), p = G.at(N, N.len-3-(k>>1)*6.4, (N.off[i]+N.off[i+1])/2), yaw = Math.atan2(p.dx, p.dz); for (let j = 0; j < 2; j++) { const av = C.pick(rnd()), x = p.x+p.dx*(j ? .55 : -.45), z = p.z+p.dz*(j ? .55 : -.45), a = C.add(av, x, z, j ? yaw+Math.PI : yaw, { camp:0, zone:5, y:p.y+.02, role:(k === 4 ? MV.film : j ? [MV.talk, MV.arms, MV.shout][k%3] : MV.talk)+1, tint:C.cloth(av) }); if (a < 0) return; if (!j) C.own2.set(a, L); D.push(a); } }
  }
  // ------------------------------------------------------------------ the police clear the road, one half after the other
  police() {
    if (!this.road) { this.done = true; return; } const C = this.r.crowd, W = C.flow, B = this.g.bodies, A = ['police_male_01','police_female_01','police_male_07'].map(n => B.av[n]).filter(a => a?.slots && C.at.layer.has(a.id)), way = []; for (let s = 206; s > 4; s -= 12) { const p = this.at(s); way.push([p[0], p[1], 6.9, p[2]+.02]); } this.pr = W.route(way, a => { W.rv[a] = 0; });
    this.two = [-1, 1].map(side => { const q = { side, ids:[], v:2.9, m:180 }; for (let i = 0; i < 15 && A.length; i++) { const f = i < 8, a = C.add(A[(i+side+1)%A.length], way[0][0], way[0][1], 0, { camp:CAMP.UNIT, zone:5, y:way[0][3], tone:1 }); if (a < 0) break; this.r.cops.kit[a] = f ? 2 : 3; C.busy[a] = 1e9; W.path(a, this.pr, f ? 26 : 23.6, side*(f ? (i+.55)/8.2 : (i-7.5)/7.2), 2.9); W.ar[a] = (f ? MV.shield : MV.line)+1; q.ids.push(a); this.row.push(a); } return q; }); this.stage = 0; this.say = 0; this.n1 = 0;
    const p = this.at(196), c = this.park('watercannon', p[0], p[1], p[2], Math.atan2(-p[3], -p[4])); c.siren = c.lights = 1; this.cannon.use(c); for (const [s, o] of [[205, 4.6], [213, -3.8]]) { const q = this.at(s), k = this.park('police', q[0]+q[4]*o, q[1]-q[3]*o, q[2], Math.atan2(-q[3], -q[4])+(o > 0 ? .4 : -.3)); k.siren = k.lights = 1; }
  }
  speed(q, v) { const C = this.r.crowd, W = C.flow; if (q.v === v) return; q.v = v; for (const a of q.ids) if (C.st[a] === PATH) { W.rv[a] = v; W.tick(a); } }
  /** they run in, speak three times, warn twice, and only then push on: first the far half of the road, then the half at the ramp, with the water behind them */
  advance() {
    const C = this.r.crowd, W = C.flow, cp = this.r.cops, T = this.t, [A, B] = this.two || []; if (!A?.ids.length) { if (T > 20) this.done = true; return; } for (const q of this.two) { const a = q.ids.find((a, i) => i < 8 && C.st[a] === PATH); if (a !== undefined) q.m = 206-W.rs[a]; } const f = this.at(clamp(Math.min(A.m, B.m)-2, 5, 205)), speak = k => { if (!cp.order(k, f[0], f[1])) return false; this.say = T+11+rnd()*2; return true; };
    if (this.stage === 0) { for (const q of this.two) if (q.m < 99) this.speed(q, 0); if (!A.v && !B.v) { this.stage = 1; this.say = T+1; } }
    else if (this.stage === 1) { if (T > this.say && speak('road')) { this.n1++; C.set(this.n1 > 1 ? 'chant' : 'boo'); this.g.after(4, () => { if (this.r.on) cp.answer(); }); if (this.n1 > 1) this.some(this.n1 === 2 ? .12 : .22); if (this.n1 >= 3) { this.stage = 2; this.n1 = 0; } } }
    else if (this.stage === 2) { if (T > this.say && speak('water') && ++this.n1 >= 2) { this.stage = 3; this.wt = T+6; this.gt = T+14; } }
    else if (this.stage === 3) { const w = T-this.wt; if (w > 0 && !A.end) this.speed(A, .68); if (w > 22 && !B.end) this.speed(B, .68);
      for (const q of this.two) if (!q.end && (q.m < 13 || w > 150)) { q.end = true; this.speed(q, 0); this.lanes(q.side); if (q === A) this.cordon(A); } const q = A.end || w > 12 && w%24 > 12 && B.v ? B : A; if (w > 0 && !q.end) { const e = this.at(clamp(q.m-10, 3, 200)), o = q.side*-3.3; this.cannon.fire({ x:e[0]+e[4]*o, z:e[1]-e[3]*o, r:3 }); } else if (B.end) this.cannon.fire(null); if (T > this.gt && this.bangs < 1+Math.round(this.r.R.temperature*4) && !B.end) { this.bangs++; this.gt = T+26; const L = (A.end ? B : A).ids, a = L[Math.floor(rnd()*L.length)], e = this.at(clamp((A.end ? B : A).m-12, 3, 200)); if (C.st[a] !== OFF) cp.stun(a, e[0]+(rnd()-.5)*7, e[1]+(rnd()-.5)*8); } if (A.end && B.end) { this.stage = 4; this.cannon.fire(null); this.say = T+3; } }
    else if (T > this.say && !this.done) { speak('thanks'); this.done = true; }
    const c = this.cannon.car, q = this.at(clamp(Math.max(B.m, A.end ? 0 : A.m)+13, 8, 205)); this.cannon.go = c && !this.done ? { x:q[0], z:q[1], v:clamp(Math.hypot(q[0]-c.x, q[1]-c.z)*.35, .5, 4) } : null; if (this.stage) for (const q of this.two) if (!q.end) this.push(q);
  }
  /** those who are still on the road */
  left() { const C = this.r.crowd; let n = 0; for (const a of this.M) if (this.mark[a] === 1 && C.st[a] !== OFF) n++; return n; }
  /** a share of those on the road gets up and leaves */
  some(k) { const C = this.r.crowd; let G = -1, go = false; for (const a of this.M) { if (this.mark[a] !== 1 || C.st[a] !== AT) continue; const g = C.grp[a]; if (g < 0 || g !== G) { G = g; go = rnd() < k*(C.role[a] === MV.sit+1 ? .5 : 1); } if (go) this.leave(a); } }
  /** up the ramp and home; f = the place from which they run at first */
  leave(a, f) {
    const C = this.r.crowd, W = C.flow, R = W.routes[this.upR], x = C.px(a), z = C.pz(a), g = C.grp[a], H = this.w3 ||= {}; if (g < 0 || H.g !== g) { H.g = g; H.lat = rnd()*2-1; H.v = 1+rnd()*.3; H.s = rnd()*14; } const lat = clamp(H.lat+(g < 0 ? 0 : (rnd()-.5)*.5), -1, 1); this.mark[a] = 2; if (C.role[a] === MV.sit+1 || C.role[a] === MV.link+1 || C.role[a] === MV.boo+1) C.role[a] = 0; W.point(R, H.s+(g < 0 ? 0 : rnd()), lat); C.hx[a] = W.tx; C.hz[a] = W.tz; C.hy[a] = W.ty; W.rl[a] = lat; W.rv[a] = g < 0 ? H.v : H.v/W.own(a); W.then[a] = 0; W.nxt[a] = this.upR+1; if (f) W.run(a, f[0], f[1], 1.5+rnd()*2, W.tx-x, W.tz-z); else W.home(a);
  }
  /** those in front of the shields: most get up and go, some move to the other side of the road, some stay down and are led away */
  push(q) {
    const C = this.r.crowd, W = C.flow, Q = this.Q ||= { i:new Int32Array(700), d:new Float32Array(700) }, f = this.at(clamp(q.m, 5, 205)), o = q.side*-3.4, X = f[0]+f[4]*o, Z = f[1]-f[3]*o, n = C.find(X-f[3]*2, Z-f[4]*2, 6, Q); for (let i = 0; i < n; i++) { const a = Q.i[i], s = C.st[a]; if (C.camp[a] > 1 || s === OFF || s === RUN || s === PATH || this.mark[a] === 2 && s === GO) continue; const dx = C.px(a)-f[0], dz = C.pz(a)-f[1], d = -(dx*f[3]+dz*f[4]), e = (dx*f[4]-dz*f[3])*-q.side; if (d < -2 || d > 4.2 || e < -.5 || q.v <= 0 && d > 1.2) continue; if (C.role[a] === MV.sit+1 && d > .6 && this.r.cops.trio.length < 3 && rnd() < .05) { const p = C.up[a] ? C.full.find(q => q.crowd === a) : C.raise(a); this.mark[a] = 2; if (p) this.r.cops.lead(p); } else if (rnd() < .25 || d < .8) { if (q.side < 0 && rnd() < .4) { const k = 4.6+rnd()*2.2, m = clamp(q.m-d-rnd()*8, 6, 170), g = this.at(m); if (C.role[a] === MV.sit+1) C.role[a] = rnd() < .5 ? MV.boo+1 : 0; C.hx[a] = g[0]-g[4]*k; C.hz[a] = g[1]+g[3]*k; C.hw[a] = Math.atan2(g[4], -g[3]); W.home(a); } else this.leave(a, rnd() < .3 && f); } }
    const P = this.g.player, dx = P.pos.x-f[0], dz = P.pos.z-f[1], d = -(dx*f[3]+dz*f[4]), e = (dx*f[4]-dz*f[3])*-q.side; if (!P.car && P.alive && !P.hero.rag && q.v > 0 && d > -1 && d < 1.1 && e > -.4 && e < 7) { P.vx -= f[3]*1.4; P.vz -= f[4]*1.4; this.g.rig.kick(.05); }
  }
  /** officers along the middle of the road keep the freed lanes free */
  cordon(q) { const C = this.r.crowd; q.ids.forEach((a, i) => { if (C.st[a] === OFF) return; const p = this.at(14+i*6), x = p[0]+p[4]*.5, z = p[1]-p[3]*.5; C.hx[a] = x; C.hz[a] = z; C.hy[a] = C.level(x, z); C.hw[a] = Math.atan2(-p[4], p[3]); C.role[a] = MV.line+1; C.flow.then[a] = 0; C.flow.home(a); }); }
  /** the lanes of one half are free: whoever waited there drives on */
  lanes(side) { const N = this.north, R = this.road, G = this.g.graph; R.open = R.open.map((o, i) => o || this.far[i] === side < 0); if (N?.halt) N.halt = N.halt.map((h, i) => { const p = G.at(N, N.len-1, N.off[i]), q = this.at(0); return h && ((p.x-q[0])*q[4]-(p.z-q[1])*q[3] > 0) !== side < 0; }); this.r.closed.delete(R); this.g.cars.flow(); if (N) { N.go = true; for (const L of N.cars) for (const c of L) this.g.cars.plan(c); } }
  /** all lanes and the ramp are free again */
  reopen() { if (!this.blocked) return; const C = this.r.crowd; for (const l of [this.road, this.ramp]) { l.open = l.open.map(() => true); this.r.closed.delete(l); } if (this.north) this.north.halt = null; this.g.cars.flow(); this.cannon.fire(null); this.cannon.go = null; this.row.forEach((a, i) => { if (C.st[a] === OFF) return; const p = this.at(150+(i>>1)*1.1), o = 7.4+(i&1)*.7; C.hx[a] = p[0]-p[4]*o; C.hz[a] = p[1]+p[3]*o; C.hy[a] = C.level(C.hx[a], C.hz[a]); C.role[a] = 0; C.flow.then[a] = 0; C.busy[a] = 0; C.flow.home(a); }); for (const a of this.dr || []) this.leave(a); }
  // ------------------------------------------------------------------ home, and what stays behind
  /** in which order people go home */
  shuffle() { if (this.O2) return; const L = this.O2 = Int32Array.from({ length:this.n }, (_, i) => i), G = this.r.crowd.grp, M = new Map(), K = new Float32Array(this.n); this.gi = 0; for (let a = 0; a < this.n; a++) { const g = G[a]; if (g < 0) K[a] = rnd(); else { let k = M.get(g); if (k === undefined) M.set(g, k = rnd()); K[a] = k; } } L.sort((a, b) => K[a]-K[b] || a-b); }
  homeward(n) { const C = this.r.crowd, W = C.flow; if (this.O2) while (n-- > 0 && this.gi < this.n) { const a = this.O2[this.gi++]; if (C.st[a] === OFF || this.mark[a]) continue; const x = C.px(a), z = C.pz(a), g = C.grp[a], H = this.w1 ||= {}; if (g < 0 || H.g !== g) { H.g = g; H.stay = rnd() < .012; H.off = rnd() < .8; H.id = this.out[x > 356 ? z < -60 ? 'B' : 'G' : x > 60 ? rnd() < .5 ? 'B' : 'G' : rnd() < .5 ? z < -64 ? 'W' : 'S' : z < -64 ? 'N' : 'I']; H.lat = rnd()*2-1; H.v = (C.old[a] === 2 ? .74 : .85)+rnd()*(g < 0 ? .35 : .2); } if (H.stay) continue; if (H.off && !this.seen(x, z, 95)) { C.off(a); continue; } const id = H.id, R = W.routes[id]; C.hx[a] = R.x[R.n-1]; C.hz[a] = R.z[R.n-1]; W.path(a, id, this.where(R, x, z), clamp(H.lat+(g < 0 ? 0 : (rnd()-.5)*.5), -1, 1), g < 0 ? H.v : H.v/W.own(a)); } }
  /** paper, cups and signs on the road, one draw call */
  litter() {
    if (this.lit) return; const C = this.r.crowd, N = 900, q = new THREE.BoxGeometry(.2, .015, .15), m = this.lit = new THREE.InstancedMesh(q, this.g.landmarks.mat('plain'), N), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), V = new THREE.Vector3(), E = new THREE.Euler(), K = [[.86,.85,.80],[.80,.14,.10],[.10,.28,.62],[.72,.60,.42],[.90,.90,.92],[.16,.40,.20]], c = new THREE.Color(), P = this.LP = new Float32Array(N*2); q.setAttribute('aL', new THREE.BufferAttribute(new Float32Array(24), 1)); q.setAttribute('color', new THREE.BufferAttribute(new Float32Array(72).fill(1), 3));
    let k = 0; for (let i = 0; i < N*6 && k < N; i++) { const s = rnd() < .14 && this.seats.length ? any(this.seats) : null, x = s ? s.x : PLACE.x0+rnd()*(PLACE.x1-PLACE.x0), z = s ? s.z : PLACE.z0+rnd()*(PLACE.z1-PLACE.z0); if (!s && !C.free(x, z)) continue; const u = rnd(), cup = u >= .5 && u < .8; E.set((rnd()-.5)*.25, rnd()*6.28, (rnd()-.5)*.25); Q.setFromEuler(E); if (u < .5) S.set(.6+rnd(), 1, .6+rnd()); else if (cup) S.set(.42, 5, .55); else S.set(2.4+rnd()*1.4, .8, 2+rnd()); V.set(x, C.level(x, z)+(cup ? .042 : .012), z); m.setMatrixAt(k, M.compose(V, Q, S)); m.setColorAt(k, c.setRGB(...K[u >= .8 ? 3 : Math.floor(rnd()*K.length)])); P[k*2] = x; P[k*2+1] = z; k++; } m.count = k; m.frustumCulled = false; m.receiveShadow = true; m.name = 'litter'; this.g.R.scene.add(m);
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
    const r = this.r, C = r.crowd, p = this.phase, k = this.k++, chant = L => { L = r.heard(L); r.shout(L[(k>>1)%L.length], 2); }, calm = s => { C.song = r.reaction = null; C.set('calm'); r.say('gap'); r.wait = s; }, sing = () => { C.set('sing'); C.song = r.chant = 'chant_oh'; r.reaction = 'sing'; r.say('sing'); r.wait = 15.4; };
    if (p === 'arrive') { if (k%2 === 0) { calm(0); r.wait = r.pa(WARM[(k>>1)%WARM.length], 'warm'+k)+7; } else if (this.t > this.len*.5) chant(r.R.chants); else calm(12); } else if (p === 'march') { if (k%3 === 2) calm(7); else chant(r.R.road); } else if (p === 'sit') { if (k%3 === 0) sing(); else if (k%3 === 1) calm(8); else chant(r.R.road); } else if (p === 'clear') { if (k%2) { calm(5); C.set('boo'); } else chant(r.R.road); } else r.wait = 1e9;
  }
  // ------------------------------------------------------------------ one frame
  update(dt) {
    const r = this.r, p = this.phase; if (!p) return; this.t += dt; this.burn(dt); this.cannon.update(dt); if ((this.tk -= dt) > 0) return; const h = .2-this.tk, over = this.t > this.len, drain = s => { this.gh += this.n*h/s; const n = Math.floor(this.gh); this.gh -= n; this.homeward(n); }; this.tk = .2;
    if (p === 'arrive') { const k = clamp(this.t/(this.len*.9)); this.fill(this.n*(.09+.91*k*k*(1.8-.8*k))); this.sm += h*6; while (this.sm > 1) this.sm -= this.streams(); if (over && this.lo >= this.hi) r.to('stage'); }
    else if (p === 'stage' && this.due && this.lo < this.hi) this.fill(this.n); // somebody let the programme begin early: the others hurry
    else if (p === 'march') { this.gn += h*this.M.length/Math.max(60, this.len*.42); const n = Math.floor(this.gn); this.gn -= n; this.go(n); this.queue(); if (this.t > 60) drain(1000); if (over) r.to('sit'); }
    else if (p === 'sit') { this.go(4); this.queue(); drain(900); if (over) r.to('clear'); }
    else if (p === 'clear') { this.mi = this.M.length; this.queue(); this.advance(); drain(700); if (this.done && !this.dt) this.dt = this.t+8; if (this.dt && this.t > this.dt || this.t > this.len*1.8) r.to('home'); }
    else if (p === 'home') { drain(this.len*.6); if (over) r.to('after'); }
    else if (p === 'after' && over) { this.phase = null; r.over(); }
  }
  clear() {
    const g = this.g; g.sky.speed = SPEED; this.cannon.clear(); if (this.north) this.north.halt = null; for (const c of this.cars) { if (c === g.player.car || c.mine) continue; if (c.v) g.cars.sleep(c); c.gone = true; const i = g.cars.loose.indexOf(c); if (i >= 0) g.cars.loose.splice(i, 1); } this.cars = []; for (const p of this.staff) if (!p.gone) g.people.remove(p); this.staff = []; if (this.fire) { this.fire.o.removeFromParent(); this.fire.o.geometry.dispose(); g.emit('fire', { id:'ayalon', x:this.fx, y:this.fy, z:this.fz, on:false }); this.fire = null; } if (this.lit) { this.lit.removeFromParent(); this.lit.dispose(); this.lit = null; } this.phase = null; this.row = []; this.M = []; this.dr = null; this.two = null; this.blocked = false; this.r.crowd.low = false; this.r.crowd.own2 = null;
  }
}
