// Small gatherings: five to sixty people with a cause, signs, a megaphone and somebody who leads, anywhere in the city. They use the tables, motions, signs, named figures and the six keys of the rally
// (crowd.js, banners.js, cast.js, join.js), but a small grid of their own and no pictures for the distance; far from the player only their clock runs. Who they are and what they say: data/groups.js.
// g.rally.small.put({ type, at:[x, z, yaw], n, secs }) -> a Stand: { phase:'come' | 'stand' | 'pack' | 'go' | 'over', n, end(), clear() }; everybody can listen to the event 'gathering'. docs/handover/protest.md
import { THREE } from '../render/shared.js';
import { clamp, damp, rng, dist2, hash } from '../core/util.js';
import { lang } from '../core/i18n.js';
import { SHOUTS, KIPPOT, BEANIES, word } from '../../data/rally.js';
import { GROUPS, DEEDS, LOOK, MEMBER } from '../../data/groups.js';
import { say2 } from '../life/engine.js';
import { covered } from '../actors/looks.js';
import { Crowd, CAMP } from './crowd.js';
import { Banners, sheet } from './banners.js';
import { FS } from './far.js';
import { AT, RUN, GO, PATH, OFF, HOLD } from './flow.js';
import { MV, moves } from './moves.js';
import { Cast } from './cast.js';
import { Join } from './join.js';
import { CarIn } from './car.js';
import { March, streets, spotAt, long } from './march.js';
const rnd = Math.random, any = L => L[Math.floor(rnd()*L.length)], fr = v => v-Math.floor(v), BPM = 125, LOOP = 7.68, HS = 36, GUESTS = 3;
/** metres up to which they are drawn, kinds of figures at once, gatherings that can be awake at once */
const VIEW = { low:80, medium:110, high:150, ultra:180 }, KINDS = { low:9, medium:12, high:16, ultra:18 }, AWAKE = { low:2, medium:2, high:3, ultra:4 };
// ------------------------------------------------------------------ where they stand
/** the places of a formation, one company after the other: n people -> [[to the right, to the front, turn], ...] in metres; turn 0 looks to the front, PI at the leader's back */
const PI = Math.PI, FORM = {
  /** side by side at the kerb; the second row looks through the gaps */
  row(n) { const a = n < 9 ? n : Math.ceil(n*.56), L = []; for (let i = 0; i < n; i++) { const k = i < a ? 0 : 1, m = k ? n-a : a, j = k ? i-a : i; L.push([(j-(m-1)/2)*.80, -k*.95, 0]); } return L; },
  /** half circles around the one who leads and stands in front of them */
  arc(n) { const L = []; for (let k = 0; L.length < n; k++) { const R = 2.3+k*.95, m = Math.min(n-L.length, Math.floor(R*2.5/.76)+1); for (let i = 0; i < m; i++) { const a = m > 1 ? (i/(m-1)-.5)*Math.min(2.5, m*.78/R) : 0; L.push([Math.sin(a)*R, 1.7-Math.cos(a)*R, -a*.6]); } } return L; },
  /** one ring, or two, everybody looks at the middle */
  circle(n) { const L = [], a = n > 24 ? Math.ceil(n*.6) : n; for (let i = 0; i < n; i++) { const k = i < a ? 0 : 1, m = k ? n-a : a, R = Math.max(1.3, a*.78/(2*PI))-k*1.0, w = (k ? i-a : i)*2*PI/m; L.push([Math.sin(w)*Math.max(.7, R), Math.cos(w)*Math.max(.7, R), w+PI]); } return L; },
  /** loose clusters that talk */
  cluster(n) { const L = []; let k = 0; while (L.length < n) { const m = Math.min(n-L.length, 2+(k*7%3)), a = k*2.4, R = .4+1.35*Math.sqrt(k*1.15), X = Math.sin(a)*R*1.35, Z = Math.cos(a)*R, q = m === 2 ? .40 : .33+.095*m; for (let i = 0; i < m; i++) { const w = i*2*PI/m+k; L.push([X+Math.sin(w)*q, Z+Math.cos(w)*q, w+PI]); } k++; } return L; },
  /** one long row, for a railing */
  rail(n) { return Array.from({ length:n }, (_, i) => [(i-(n-1)/2)*.98, 0, 0]); },
};
const N1 = HS*2, DI = new Float32Array(N1*N1), FROM = new Int32Array(N1*N1);
let MOVES = null;
/** the people of one gathering */
class People extends Crowd {
  constructor(s) { const g = s.g, B = g.bodies; super(g, [0, 0, 44, 44], true); this.s = s; this.at = { mv:MOVES ||= moves(B.lib, 'r'), layer:{ has:n => !!B.av[n]?.slots, get:() => 0 } }; this.near = VIEW[g.R.preset] || 110; this.cap = { low:14, medium:22, high:32, ultra:44 }[g.R.preset] || 22; this.fine = { low:3.4, medium:4.4, high:6, ultra:7 }[g.R.preset] || 4.4; this.ban = new Banners(g.R, B.lib, this.cu, 96); this.bands = []; this.ht = 0; this.folk.gear(); this.gear(); }
  inside(x, z, m = 0) { const s = this.s; return dist2(x, z, s.x, s.z) < (s.r+m)**2; }
  eye() { return this.s.eye; }
  /** the small map and the cells around another point */
  recentre(x, z) { this.ground(x-88, z-88, 44, 44); this.head.fill(-1); this.ce.fill(-1); for (let a = 0; a < this.n; a++) if (this.st[a] !== OFF) this.link(a, this.px(a), this.pz(a)); this.raster([], [x-HS, z-HS, x+HS, z+HS]); }
  level(x, z) { const T = this.g.city.T(x, z); return this.g.phys.floor(x, z, Math.max(T, this.s.y)+1.25, 2.4) ?? T+(this.free(x, z) === 2 ? .02 : .13); }
  /** what the ears get: the same as from a rally, but thirty people are a lot when one stands next to them */
  listen(dt) {
    const H = this.hear, g = this.g; H.t0 = g.time-this.beat*60/BPM; if ((this.ht -= dt) > 0) return; this.ht = .2; const c = g.R.cam.position, D = this.sum; D.fill(0); let near = 0, all = 0;
    for (let a = 0; a < this.n; a++) { if (this.st[a] === OFF) continue; const x = this.px(a)-c.x, z = this.pz(a)-c.z, d2 = x*x+z*z, w = 1/(1+d2/170); all += w; if (d2 < 49) near++; if (d2 < 7) for (let k = 0; k < 8; k++) D[k] += w/8; else D[Math.round(Math.atan2(x, z)/.7853982+8)&7] += w; }
    for (let k = 0; k < 8; k++) H.dir[k] = 1-Math.exp(-D[k]/8); H.near = clamp(near/16); H.all = 1-Math.exp(-all/34); this.tell();
  }
  flush() { }
  clear() { this.on = false; for (const p of [...this.full]) this.g.people.remove(p); this.full.length = 0; this.ban.clear(); this.n = 0; }
  update(dt) {
    if (!this.on) return; const g = this.g, u = this.cu, L = this.live, k = 1-Math.exp(-dt*1.3), show = this.s.d < this.near+this.s.r; this.t += dt; this.beat += dt*BPM/60; this.fear = Math.max(0, this.fear-dt*.04); if (this.bars) this.follow(); if (dt > 0) { this.flow.update(dt); if (g.started) this.promote(dt); this.listen(dt); }
    L[0] += (this.lively[0]-L[0])*k; u.uCr.value.set(this.t, this.beat, this.near, L[1]); u.uSt.value.w = L[0]; this.ban.show(show); if (show) { this.skinned(g.R.cam); this.ban.flush(); }
  }
}
/** the heavy part of a gathering that is close to the player: tables, signs, figures, keys. A few of them are used again and again. For cast.js, join.js and car.js it is what a rally is */
export class Small {
  constructor(all) { this.all = all; this.r = 6; this.g = all.g; this.d = 1e9; this.eye = { x:0, z:0 }; this.crowd = new People(this); this.cast = this.crowd.cast = new Cast(this); this.join = new Join(this); this.join.need = 4; this.cars = new CarIn(this); this.edge = { cars:[] }; this.course = { presence:0, seen:(x, z, r) => all.r.course.seen(x, z, r) }; this.on = false; this.q = null; this.march = new March(this); this.crowd.topic = p => this.topic(p); }
  get phase() { const p = this.q?.phase; return p === 'come' ? 'arrive' : p === 'stand' ? 'stage' : 'home'; }
  /** a silent row: nobody chants, jumps or poses there */
  get quiet() { return !!this.o?.quiet; }
  get presence() { return this.on ? clamp(1-(this.d-this.r)/50) : 0; }
  /** a point of the formation -> world: u to the right, v to the front */
  P(u, v) { const c = this.co, s = this.si; return [this.bx-u*c+v*s, this.bz+u*s+v*c]; }
  /** the place they belong to; x, z = the middle of them, which moves during a march */
  settle(x, z, yaw) { this.x = this.bx = x; this.z = this.bz = z; this.y = this.g.city.T(x, z); this.yaw = yaw; this.co = Math.cos(yaw); this.si = Math.sin(yaw); const [a, b] = this.P(...(this.o.eye || (/arc/.test(this.q.shape) ? [0, 1.7] : /circle/.test(this.q.shape) ? [0, 0] : [0, 9]))); this.eye.x = a; this.eye.z = b; }
  form(k, n) { return FORM[k](n); }
  size() { const C = this.crowd; this.r = 2.5; for (let a = 0; a < C.n; a++) this.r = Math.max(this.r, Math.hypot(C.hx[a]-this.bx, C.hz[a]-this.bz)+1); }
  /** a car has hurt somebody, or drives into them */
  trouble(kind, x, z, k = 1) { this.g.emit('trouble', { kind, x, z, k }); if (k >= 1) this.crowd.scare(x, z, 14, 1); }
  // ------------------------------------------------------------------ building up
  /** loads who is missing, looks for free spots and puts everybody there; k = share of the people who are there already */
  async open(q, k = 1) {
    const g = this.g, B = g.bodies, C = this.crowd, o = this.o = q.o, id = this.id = (this.id || 0)+1, look = { ...LOOK, ...o.look, shirts:o.look?.shirts || [[1,60,64,80]] }; this.q = q; this.settle(...q.base); const [X0, Z0] = q.base; this.R = { era:2026, camp:o.camp, chants:o.chants || [] };
    const K3 = C.types(look, KINDS[g.R.preset] || 12), ids = K3.W.map(w => w[0].id); await B.need([...ids, ...(o.cast || []).flatMap(d => d.who.map(w => w[0])).concat((o.meet || []).map(m => m.who)).flatMap(s => s.split(' ').filter(n => !/^[mf][012]$/.test(n)).slice(0, 1))]); const sh = await sheet(this.R, { signs:o.signs, flags:o.flags }); if (this.id !== id) { sh.t.dispose(); return false; }
    const r = rng(q.seed), n = q.n, N = n+GUESTS+(o.cast || []).reduce((s, d) => s+d.who.length, 0); C.ground(X0-88, Z0-88, 44, 44); C.raster([], [X0-HS, Z0-HS, X0+HS, Z0+HS]); C.stage = this.eye; C.t = C.beat = C.fear = 0; C.bars = C.song = null; C.on = false; C.rr = r; C.room(N); C.bans = []; C.bands.length = 0; C.ours = o.camp; C.foes = o.camp === 'for' ? 'against' : 'for'; C.texts = o.signs; C.folk.used = new Uint8Array(N); C.folk.hold.clear(); C.wardrobe(look, r); C.faces(K3, ids.filter(i => B.av[i]?.slots)); C.sets = []; C.cu.uSt.value.set(X0, this.y, Z0, 0); this.cast.clear();
    const keep = []; for (const d of o.cast || []) this.seat(d, keep); this.stand(n, look, sh, r, keep); this.cast.settle(r); C.n0 = C.n; this.size(); this.guests = []; for (let i = 0; i < GUESTS; i++) this.guests.push(-1);
    this.tex = sh.t; C.own = C.bans.length; C.bans.push(o.signs.length ? { x:0, y:-50, z:0, yaw:0, size:0, seed:.37, ds:-1, sign:true, cell:8, w:sh.size[0][0], h:sh.size[0][1], pole:.66 } : { x:0, y:-50, z:0, yaw:0, size:0, seed:.37, ds:-1, sign:false, cell:0, w:1.25, h:.91, pole:2.3 }); this.cell = sh; C.ban.build(C.bans, sh.t, sh.grid); C.ban.size[C.own] = 1; C.bans = null; for (let i = 0; i < 2; i++) { C.set('calm'); C.set('calm', true); }
    this.ways(); this.cast.begin(); this.cars.reset(N); this.first = this.cast.L.find(F => F.d.lead)?.ids[0] ?? -1; this.act = 'gap'; this.wait = 3+rnd()*4; this.last = ''; this.talking = 0; this.pile = 0; this.signs = 0; this.wet = 0; this.tick = 0; this.group = []; C.on = this.on = true; for (let g = 0; g < C.sets.length; g++) this.group[g] = []; for (let a = 0; a < C.n; a++) { const s = C.grp[a]; if (s >= 0) this.group[s].push(a); else { C.grp[a] = this.group.length; this.group.push([a]); C.sets.push({ n:1, a, big:false, rel:0, shirt:-1, flags:0 }); } }
    this.deeds(); if (k < 1) this.arrive(k); if (q.phase === 'march') this.march.begin(q.M, Math.max(1, q.M.s)); return true;
  }
  /** a named figure (as in data/figures.js, but at = [right, front, turn, half width, half depth] from the middle of the gathering) */
  seat(d, keep) {
    const C = this.crowd, [u0, v0, turn = 0, hx = .5, hz = .5] = d.at, f = this.yaw-turn, c = Math.cos(f), s = Math.sin(f), ok = (x, z) => { const a = Math.ceil(hx/.45), b = Math.ceil(hz/.45); for (let i = -a; i <= a; i++) for (let j = -b; j <= b; j++) { const u = i/a*hx, v = j/b*hz, X = x-u*c+v*s, Z = z+u*s+v*c; if (C.free(X, Z) !== 1 || keep.some(k => Math.abs((X-k[0])*Math.cos(k[4])-(Z-k[1])*Math.sin(k[4])) < k[2]+.12 && Math.abs((X-k[0])*Math.sin(k[4])+(Z-k[1])*Math.cos(k[4])) < k[3]+.12)) return false; } return true; };
    for (let i = 0; i < 60; i++) { const w = i*2.4, R = .34*Math.sqrt(i), [x, z] = this.P(u0+Math.sin(w)*R, v0+Math.cos(w)*R); if (!ok(x, z)) continue; keep.push([x, z, hx, hz, f]); this.cast.L.push({ d, x, z, f, y:0, s:1, ids:[], way:[[x, z, f]], k:0, t:8, up:false, put:null, A:0, ts:0, next:0, act:null }); return true; } this.cast.lost.push(d.id); return false;
  }
  /** everybody else: companies of one to four who stand next to each other */
  stand(n, look, sh, r, keep) {
    const C = this.crowd, o = this.o, L = FORM[this.q.shape](n), X = [], Z = [], free = (x, z, m) => { if (C.free(x, z) !== 1) return false; for (let i = 0; i < X.length; i++) if (dist2(X[i], Z[i], x, z) < m*m) return false; for (const k of keep) { const dx = x-k[0], dz = z-k[1], a = Math.cos(k[4]), b = Math.sin(k[4]); if (Math.abs(dx*a-dz*b) < k[2]+.28 && Math.abs(dx*b+dz*a) < k[3]+.28) return false; } return true; }, fl = Object.entries(o.mix || { 0:1 }), fw = fl.reduce((s, q) => s+q[1], 0), met = new Map(), face1 = e => { let b = null, bs = 1e9, ba = 1; for (let k = 0; k < 7; k++) { const av = C.pick(r(), e), s = (met.get(av.id) || 0)+r()*.4; if (s < bs) { bs = s; b = av; ba = C.age; } } met.set(b.id, (met.get(b.id) || 0)+1); C.age = ba; return b; }, tone = (av, own) => { let t = null; for (let k = 0; k < 4; k++) { t = C.cloth(av, own && !(k && met.get(av.id) > 1)); const s = av.id+C.shade; if (!met.has(s)) { met.set(s, 1); break; } } return t; }, sig = o.hold ?? .4, flag = o.fly ?? .1, S = C.sets; let left = 0, g = -1, age = 1, rel = 0, two = 0;
    for (let i = 0; i < L.length; i++) {
      if (!left) { const u = r(); left = Math.min(L.length-i, u < .22 ? 1 : u < .62 ? 2 : u < .86 ? 3 : 4); two = left; g = S.length; S.push({ n:0, a:C.n, big:false, rel:0, shirt:-1, flags:0 }); const t = r(); age = t < look.age.young ? 0 : t < 1-look.age.old ? 1 : 2; rel = r() < look.kippa ? .9 : look.kippa*.2; } left--;
      const [u, v, t] = L[i]; let x, z, ok = false; for (let j = 0; j < 26 && !ok; j++) { const w = j*2.4, R = .30*Math.sqrt(j); [x, z] = this.P(u+(r()-.5)*.14+Math.sin(w)*R, v+(r()-.5)*.14+Math.cos(w)*R); ok = free(x, z, j < 16 ? .60 : .46); } if (!ok) continue; X.push(x); Z.push(z);
      const e = r() < .85 ? age : Math.floor(r()*3), av = face1(e), old = C.age, tint = tone(av, true), E = this.eye, s = (av.sex === 'f' ? .92 : .925)+(r()+r())*.066-(old === 2 ? .018 : 0), loose = this.q.shape === 'cluster', face = loose ? this.yaw-t : Math.atan2(E.x-x, E.z-z), yaw = face+(r()+r()-1)*.3, how = r(), y = C.level(x, z), bald = /bald/.test(av.tags.join()), kip = covered(av) ? 0 : av.sex === 'm' && r() < rel ? 1+Math.floor(r()*r()*KIPPOT.length) : r() < (look.hat || 0)*(bald ? 6 : 1) ? 7+Math.floor(r()*BEANIES.length) : 0;
      const a = C.add(av, x, z, yaw, { ...C.dress.look(av, old, tint, C.shade > 39 && C.shade < 99, kip > 6, x, z), role:0, zone:r() < .6 ? 0 : 1, camp:CAMP.OURS, size:s, seed:r(), y, tone:.82+r()*.32, girth:old === 2 ? .004+r()*r()*.04 : old ? r()*r()*.03-.004 : r()*r()*.014-.005, age:old, kip }); if (a < 0) break; C.grp[a] = g; S[g].n++;
      if (loose && two > 1 && how >= sig*.75) { if (how < .85) this.role(a, MV.talk); } else if (how < sig && sh.own) { const c = (this.sg = (this.sg ?? Math.floor(r()*sh.own))+1)%sh.own, [w, h] = sh.size[c]; C.carry(a, { sign:true, kind:1, cell:8+c, w, h, pole:.60+r()*.16 }); } else if (how < sig+flag) { let t = r()*fw, c = 0; for (const [k, w] of fl) if ((t -= w) <= 0) { c = +k; break; } const w = .95+r()*.4, h = w*(c ? .66 : .727), up = r() < .7; C.carry(a, { kind:up ? 2 : 0, cell:c, w, h, pole:h+1.0+r()*.7 }); if (up) this.role(a, MV.sign); } else if (how > .97) this.role(a, MV.film);
    }
  }
  role(a, m) { const C = this.crowd; C.role[a] = m+1; if (C.on) { if (C.st[a] === AT) C.sit(a); } else C.F[a*FS+7] = m+1; }
  // ------------------------------------------------------------------ ways in and out
  /** how far every metre of the small map is on foot from the middle: around walls, posts and parked cars and never over a roadway if there is another way */
  flood() {
    const C = this.crowd, Q = [], x0 = this.bx-HS+.5, z0 = this.bz-HS+.5, ok = (i, j) => { const f = i < 0 || j < 0 || i >= N1 || j >= N1 ? 0 : C.free(x0+i, z0+j); return f === 1 ? 1 : f === 2 ? 5 : 0; }; DI.fill(1e9); let s = -1; for (let k = 0; k < 90 && s < 0; k++) { const w = k*2.4, R = .5*Math.sqrt(k), i = Math.round(HS-.5+Math.sin(w)*R), j = Math.round(HS-.5+Math.cos(w)*R); if (ok(i, j)) s = i*N1+j; } if (s < 0) return false;
    DI[s] = 0; FROM[s] = -1; Q.push(s); for (let h = 0; h < Q.length; h++) { const a = Q[h], i = a/N1|0, j = a%N1, d = DI[a]; for (let k = 0; k < 8; k++) { const di = [1,-1,0,0,1,1,-1,-1][k], dj = [0,0,1,-1,1,-1,1,-1][k], c = ok(i+di, j+dj); if (!c || k > 3 && !(ok(i+di, j) && ok(i, j+dj))) continue; const b = (i+di)*N1+j+dj, e = d+(k > 3 ? 1.414 : 1)*c; if (e < DI[b]-1e-3) { DI[b] = e; FROM[b] = a; Q.push(b); } } } return true;
  }
  /** the way on foot from the middle to one metre of the map, with as few corners as possible */
  line(b) {
    const C = this.crowd, x0 = this.bx-HS+.5, z0 = this.bz-HS+.5;
    const clear = (a, b) => { const d = Math.hypot(b[0]-a[0], b[1]-a[1]), n = Math.ceil(d/.5); for (let i = 1; i < n; i++) { const x = a[0]+(b[0]-a[0])*i/n, z = a[1]+(b[1]-a[1])*i/n, nx = -(b[1]-a[1])/d*.45, nz = (b[0]-a[0])/d*.45; if (C.free(x, z) !== 1 || !C.free(x+nx, z+nz) || !C.free(x-nx, z-nz)) return false; } return true; };
    const L = []; for (let a = b; a >= 0; a = FROM[a]) L.push([x0+(a/N1|0), z0+a%N1]); L.reverse(); const M = [L[0]]; for (let i = 0; i < L.length-1;) { let j = Math.min(L.length-1, i+24); while (j > i+1 && !clear(L[i], L[j])) j--; M.push(L[j]); i = j; } return M;
  }
  /** the way on foot to a street given as points: { L, i = the point where they step on it } */
  trace(W) { const x0 = this.bx-HS+.5, z0 = this.bz-HS+.5; let b = -1, bd = 1e8, n = 0; if (this.flood()) for (let i = 0; i < Math.min(W.length, 9); i++) { const u = Math.round(W[i][0]-x0), v = Math.round(W[i][1]-z0); if (u < 0 || v < 0 || u >= N1 || v >= N1) continue; const d = DI[u*N1+v]+i*2; if (d < bd) { bd = d; b = u*N1+v; n = i; } } return b < 0 ? { L:[[this.bx, this.bz, 1]], i:0 } : { L:this.line(b).slice(0, -1).map(p => [p[0], p[1], 1.15]), i:n }; }
  /** the ways to the edge of the small map: at most five, each in both directions */
  ways() {
    this.out = []; if (!this.flood()) return;
    const E = []; for (let k = 0; k < N1; k++) for (const b of [k, (N1-1)*N1+k, k*N1, k*N1+N1-1]) if (DI[b] < 1e8) E.push([DI[b], b, Math.atan2((b/N1|0)-HS, b%N1-HS)]); E.sort((a, b) => a[0]-b[0]); const T = []; for (const e of E) { if (T.length > 4) break; if (T.every(t => Math.abs(Math.atan2(Math.sin(t[2]-e[2]), Math.cos(t[2]-e[2]))) > .8)) T.push(e); }
    for (const [, b] of T) { const M = this.line(b); if (M.length < 2) continue; const W = M.map(p => [p[0], p[1], .55]), C = this.crowd; this.out.push({ out:C.flow.route(W, a => this.away(a)), in:C.flow.route([...W].reverse(), a => C.flow.home(a)), end:M[M.length-1] }); }
  }
  /** the first k of the people stand there, the others come along the ways, company by company */
  arrive(k) {
    const C = this.crowd, W = C.flow, L = this.group.map((G, i) => i).sort(() => rnd()-.5), n = Math.round(L.length*k), lead = this.first >= 0 ? C.grp[this.first] : -1; this.due = []; if (!this.out.length) return; let t = 2; for (const [i, g] of L.entries()) { if (i < n || g === lead || this.group[g].some(a => C.fig[a] && this.cast.hab.get(a).F.d.set)) continue; for (const a of this.group[g]) C.off(a); this.due.push([C.t+t, g]); t += 2+rnd()*70/L.length; }
  }
  /** one company enters: from the end of a way that nobody looks at */
  enter(g) {
    const C = this.crowd, W = C.flow, o = this.out.filter(w => !this.course.seen(w.end[0], w.end[1], 70)), w = any(o.length ? o : this.out), R = W.routes[w.in], v = .9+rnd()*.16, G = this.group[g], two = G.length === 2 ? C.bond(G[0], G[1]) : 0; if (two) C.pair(G[0], G[1], two); G.forEach((a, i) => { const lat = two ? 0 : G.length > 1 ? (i&1 ? .75 : -.75) : rnd()*1.2-.6, s = (i>>1)*1.05; W.point(R, s, lat); C.back(a, W.tx, W.tz); W.slow[a] = 1; W.path(a, w.in, s, lat, v/W.own(a), R.len); });
  }
  /** a company goes home */
  leave(g, run) {
    const C = this.crowd, W = C.flow, G = this.group[g].filter(a => C.st[a] !== OFF && !C.up2?.has(a)); if (!G.length) return; const w = any(this.out); if (!w) { for (const a of G) this.away(a); return; } const R = W.routes[w.out], v = .9+rnd()*.14, two = G.length === 2 && !run ? C.bond(G[0], G[1]) : 0; if (two) C.pair(G[0], G[1], two); G.forEach((a, i) => { if (C.busy[a] < C.t+90) C.busy[a] = C.t+90; if (C.fig[a]) this.cast.goes(a); if (C.role[a] === MV.seat+1 || C.role[a] === MV.drum+1 || C.role[a] === MV.mega+1) C.role[a] = 0; const lat = two ? 0 : G.length > 1 ? (i&1 ? .75 : -.75) : rnd()*1.2-.6; W.lost[a] = 0; W.path(a, w.out, Math.min(R.len-1, W.metre(R, C.px(a), C.pz(a))+(run ? 1 : .5)), lat, run ? 2+v/W.own(a) : v/W.own(a)); });
  }
  /** at the end of the way: whoever is seen goes on as one of the street, the others are gone */
  away(a) {
    const C = this.crowd, g = this.g; if (!this.course.seen(C.px(a), C.pz(a), 60) || !g.started) { C.off(a); return; } const p = C.up[a] ? C.full.find(p => p.crowd === a) : C.raise(a); if (!p) { C.off(a); return; } p.busy = 0; p.stay = false; C.leave(p); p.life = null; p.mob = undefined; p.state = 'walk'; p.edge = p.nxE = null; p.act(null, { fade:.3 }); p.wear = p.wear.filter(w => !/drum|mega/.test(w[0])); const G = this.group[C.grp[a]]; if (G?.length > 1) { p.v0 = 1.28; p.side = (G.indexOf(a)&1 ? .4 : -.4); this.along(G, p); }
  }
  /** those who came together are a company of the street from here on (js/life/company.js): one pace, one way, a goodbye later */
  along(G, p) {
    const K = this.g.companies; if (!K) return; const c = G.co; if (c && !c.over && c.m.length < 4 && c.m.some(q => dist2(q.x, q.z, p.x, p.z) < 400)) { c.m.push(p); p.co = c; p.along = 0; p.cs = undefined; p.join = true; p.joinT = 0; K.bind(c); return; }
    const L = (G.left || []).filter(q => !q.gone && !q.co && q.state === 'walk' && dist2(q.x, q.z, p.x, p.z) < 400); L.push(p); G.left = L; if (L.length > 1) G.co = K.make([...L]);
  }
  // ------------------------------------------------------------------ what they do
  /** the kind of line somebody next to the player says */
  topic(p) { const o = this.o, q = this.q; if (o.soft) return q.phase === 'pack' || q.phase === 'go' ? o.bye : q.phase === 'come' && rnd() < .5 ? o.come : o.say; /* no cause, no megaphone: life/pulse.js */ if (this.g.sky.rain > .3 && rnd() < .35) return 's_wet'; if (q.phase === 'march') return rnd() < .45 ? 's_walk' : o.say; if (o.quiet) return o.say; if (q.phase === 'pack' || q.phase === 'go') return 's_bye'; if (q.phase === 'come' && rnd() < .5) return 's_come'; return rnd() < .7 ? o.say : 's_any'; }
  /** the chants of this gathering that can be heard, for the player too */
  heard() { const L = this.o.chants || [], I = this.g.sound?.idx, q = I ? L.filter(n => I[n]) : L; return q.length ? rnd() < .3 ? L : q : L.length ? L : ['chant_oh']; }
  /** the player has started something and they take it over */
  raise(kind, name) { if (this.act === 'meet' || this.act === 'speak') return false; if (kind === 'chant') this.chant(name, 2); else { this.crowd.set(kind); this.act = kind; this.wait = 5; } return true; }
  chant(id, rounds) {
    const C = this.crowd, a = this.first, b0 = Math.ceil(C.beat/4+.15)*4, w = (b0-C.beat)*60/BPM, up = a >= 0 && C.st[a] === AT; C.sing(id, b0, SHOUTS[id].bars, up ? { x:C.px(a), y:C.F[a*FS+1], z:C.pz(a), sex:C.who[a].sex, id:9200+a, a } : null); this.act = 'chant'; this.wait = w+LOOP*rounds; if (up && this.cast.hab.get(a)?.F.d.lead) this.role(a, MV.mega); this.beaters(true); this.shout(id, w);
    this.g.life?.event('chant', this.x, this.z, { k:.3, r:26, tags:'politics' });
  }
  /** the words of a chant over the heads of those who begin it */
  shout(id, w) { if (this.d > this.r+45) return; const g = this.g, en = lang() === 'en', q = SHOUTS[id], C = this.crowd, me = this.id; g.after(w, () => { if (this.id !== me || !this.on) return; const p = this.person(this.first); if (p) { g.bubbles?.say(p, en ? q.en : q.call, 2600); p.say = g.people.time+2; } if (!en && q.answer) g.after(2.1, () => { const L = C.full.filter(p => p.crowd !== this.first && !p.cop); if (this.id === me && L.length) g.bubbles?.say(any(L), q.answer, 2400); }); }); }
  beaters(on) { const C = this.crowd, L = C.bands; L.length = 0; if (on) for (const F of this.cast.L) for (const a of F.ids) if (this.cast.hab.get(a).base === MV.drum && C.st[a] === AT) { L.push({ x:C.px(a), y:C.F[a*FS+1]+1, z:C.pz(a), ids:[a] }); return; } }
  /** this person as a full one, if the player is close enough to look at him */
  person(a) { const C = this.crowd; if (a < 0 || C.st[a] === OFF || this.d > this.r+34) return null; if (C.up[a]) return C.full.find(p => p.crowd === a); return C.full.length < C.cap+2 ? C.raise(a) : null; }
  /** a line of a kind, or a text [he, en]; mega = through the megaphone, for everybody; returns the seconds it takes */
  voice(a, q, mega) {
    const g = this.g, p = this.person(a), K = g.scape?.talk; if (!p || this.o.soft && this.act !== 'meet' && K && this.d < 30 && (K.T < K.rest || K.air > .22 || K.other?.([p]))) return 0; /* a soft group is seen more than heard */ let id, text; if (typeof q === 'string') { const l = K?.L.pick(q.split(' '), p, K.ctx(p), K.V); if (!l) return 0; text = K.L.words(l, p, 'm'); id = l[0]; } else text = say2(q, p.sex); const s = 1.3+text.length*.066; p.say = g.people.time+s+.8; g.bubbles?.say(p, text, s*1000+500); g.scape?.say(p, text, { ...(id ? { id } : null), shout:!!mega, ...(mega ? { fx:'mega' } : null) }); if (mega && this.d < this.r+22) g.hud?.subtitle(say2(this.o.leader || this.o.name || MEMBER, p.sex), text, s*1000+500); return s;
  }
  /** what comes next: they chat, chant, listen to whoever leads, sing, clap, hold a silence, or somebody comes by and argues */
  go() {
    const C = this.crowd, o = this.o; if (this.act === 'speak' && this.say-- > 0) { this.wait = (this.voice(this.first, o.speech, !o.soft) || 4)+1.4; if (!this.say) this.g.after(this.wait-1, () => { if (this.act === 'speak') C.set('cheer'); }); return; } if (this.act !== 'chat' && this.act !== 'gap') { if (this.first >= 0 && C.st[this.first] === AT) this.role(this.first, this.cast.hab.get(this.first)?.base ?? MV.talk); this.beaters(false); C.song = null; this.act = 'chat'; C.set(o.quiet ? 'listen' : 'calm'); this.wait = (o.quiet ? 30 : 9)+rnd()*16; return; }
    const A = Object.entries(o.acts || { chat:2, chant:2 }).filter(([k]) => k !== this.last && (k !== 'meet' || o.meet?.length && this.d < 60 && !(o.soft && (this.g.scape?.talk?.air > .18 || rnd() < .5)))); let t = rnd()*A.reduce((s, q) => s+q[1], 0), k = 'chat'; for (const [n, w] of A) if ((t -= w) <= 0) { k = n; break; } this.last = k;
    if (k === 'chant') this.chant(any(this.heard()), 2+Math.floor(rnd()*3)); else if (k === 'speak') { this.act = 'speak'; this.say = 2+Math.floor(rnd()*2); this.wait = .8; C.set('listen'); if (this.first >= 0 && !o.soft) this.role(this.first, MV.mega); } else if (k === 'sing') { this.act = 'sing'; C.song = 'chant_oh'; C.set('sing'); this.beaters(true); this.wait = LOOP*(2+Math.floor(rnd()*2)); this.g.life?.event('sing', this.x, this.z, { k:.25, r:22, tags:'music' }); } else if (k === 'clap') { this.act = 'clap'; C.set('clap'); this.beaters(true); this.wait = 6; } else if (k === 'meet') this.meet(); else { this.act = 'chat'; C.set(o.quiet ? 'listen' : 'calm'); this.wait = 12+rnd()*18; }
  }
  // ------------------------------------------------------------------ somebody comes by
  /** a visitor (data: meet) walks up to one of them, they talk it out, he goes on. L = [['x' | 'y', he, en, { clip }], ...]: x comes, y answers */
  meet() {
    const C = this.crowd, W = C.flow, o = this.o, i = this.mi = ((this.mi ?? Math.floor(rnd()*9))+1)%o.meet.length, M = o.meet[i], w = this.out.find(w => !this.course.seen(w.end[0], w.end[1], 70)) || any(this.out), y = this.free1(); this.act = 'meet'; this.wait = 8; if (!w || y < 0) return; let a = this.guests.indexOf(-1); if (a < 0) { a = 0; } if (C.n >= C.N) return;
    const r = rnd, [av, age] = this.cast.av(M.who, r), R = W.routes[w.in], F = C.F; W.point(R, 0, 0); const b = C.add(av, W.tx, W.tz, 0, { ...C.fc.look(this.g.bodies, av, age, r, {}, W.tx, W.tz), role:0, zone:3, camp:CAMP.THEIRS, seed:r(), size:(av.sex === 'f' ? .945 : .95)+r()*.04, tint:M.tint || C.cloth(av, false), age, y:C.level(W.tx, W.tz) }); if (b < 0) return; this.guests[a] = b; C.grp[b] = this.group.length; this.group.push([b]); C.sets.push({ n:1, a:b, big:false, rel:0, shirt:-1, flags:0 }); const X = C.px(y), Z = C.pz(y), f = this.q.shape === 'circle' ? Math.atan2(X-this.x, Z-this.z) : this.yaw, x = X+Math.sin(f)*1.05, z = Z+Math.cos(f)*1.05; C.seat(b, x, z, Math.atan2(X-x, Z-z), 0); C.busy[b] = C.t+200; W.path(b, w.in, .1, 0, 1/W.own(b), Math.min(R.len, Math.max(4, W.metre(R, x, z)-1.5))); this.m = { M, a:b, y, w, t:C.t, on:false }; this.wait = 90;
  }
  /** somebody at the edge who has nothing else to do */
  free1() { const C = this.crowd, P = this.g.player.pos; if (this.o.soft && this.first >= 0 && C.st[this.first] === AT) return this.first; /* they come to whoever leads */ let b = -1, bd = 1e9; for (let a = 0; a < C.n0; a++) { if (C.st[a] !== AT || C.busy[a] > C.t || a === this.first || C.role[a] > .5 && C.role[a] !== MV.talk+1 && C.role[a] !== MV.sign+1) continue; const d = Math.sqrt(dist2(C.hx[a], C.hz[a], P.x, P.z))*.5-Math.sin(this.yaw)*(C.hx[a]-this.x)-Math.cos(this.yaw)*(C.hz[a]-this.z)+rnd()*2; if (d < bd) { bd = d; b = a; } } return b; }
  /** one step of the visit */
  visit() {
    const m = this.m, C = this.crowd, W = C.flow, g = this.g, done = () => { this.m = null; C.busy[m.y] = C.busy[m.a] = 0; for (const a of [m.a, m.y]) { const p = C.up[a] && C.full.find(p => p.crowd === a); if (p) p.busy = 0; } if (C.st[m.a] !== OFF) W.path(m.a, m.w.out, Math.max(.5, W.metre(W.routes[m.w.out], C.px(m.a), C.pz(m.a))), 0, 1/W.own(m.a)); this.wait = 2; }; if (C.st[m.a] === OFF || C.st[m.y] !== AT && C.st[m.y] !== HOLD || C.t-m.t > 110) { done(); return; } if (m.on || C.st[m.a] !== AT) return;
    m.on = true; const p = this.person(m.a), q = this.person(m.y), X = C.px(m.a), Z = C.pz(m.a), Y = C.px(m.y), V = C.pz(m.y); if (!p || !q || this.d > this.r+20) { C.role[m.a] = MV.talk+1; C.sit(m.a); W.hold(m.y, 16, X, Z, MV.talk+1); g.after(16, () => { if (this.m === m) done(); }); return; }
    this.talk(m.M.L, p, q, () => { if (this.m === m) done(); });
  }
  /** two people talk a thread out; p or q may be the player. They face each other, the others next to them listen */
  talk(L, p, q, then) {
    const g = this.g, E = g.life, T = g.people.time, me = this.id, o = [p, q], pos = u => u === 'me' ? g.player.pos : u, P = pos(p), Q = pos(q); let total = 3; for (const l of L) total += 2.2+l[1].length*.066; for (const [u, v] of [[p, Q], [q, P]]) if (u !== 'me') { u.busy = T+total+4; u.yaw = Math.atan2(v.x-u.x, v.z-u.z); u.act('listen', { fade:.3 }); u.lookAt(v.x, (v.y ?? 0)+1.6, v.z, total); } const end = () => { for (const u of o) if (u !== 'me' && !u.gone) { u.busy = 0; u.mv = -1; } if (this.id === me) then?.(); }; if (!E) { end(); return; } E.talk(L.map(([w, he, en, x]) => [w === 'x' ? p : q, he, en, x || {}]), { then:end, stop:end });
  }
  // ------------------------------------------------------------------ what the player can do with them
  deeds() {
    if (this.o.deeds) { this.acts = this.o.deeds(this); return; } const o = this.o, S = this, D = DEEDS, L = this.acts = [], put = (k, best, kind, w, run, ok) => L.push({ id:'small_'+k, he:D[k].he, en:D[k].en, best, kind, k:w, if:() => S.on && (S.q.phase === 'stand' || S.q.phase === 'march' && /ask|photo|walk/.test(k)) && (!ok || ok()), run }), toast = (k, n) => this.g.hud?.toast(say2(any(D[k].say)).replace('{n}', n), 3600);
    put('ask', 78, 'ask', .12, (E, t) => { const p = t.o; S.voice(p.crowd, S.march.on ? 's_walk' : o.what || o.say); E.like(p, .08); return 1.2; });
    if (this.q.o.march) put('walk', 88, 'help', .2, (E, t) => { S.march.me = { d:0, p:t.o }; toast('walk'); E.like(t.o, .15); return .8; }, () => S.march.on && !S.march.me);
    if (o.sign) put('sign', 84, 'help', .2, (E, t) => { const q = S.q; q.count ??= 40+Math.floor(hash(q.seed, 3)*700); E.move('player', 'use', { arms:1 }); S.g.after(1, () => { if (q.mine) toast('again', q.count); else { q.mine = true; q.count++; toast('sign', q.count); E.like(t.o, .25); } if (!t.o.gone) S.voice(t.o.crowd, 's_thanks'); }); return 1.8; });
    if (o.flyer !== false) put('flyer', 70, 'ask', .1, (E, t) => { E.move(t.o, 'give', { arms:1 }); S.g.after(.6, () => { const w = E.thing('leaflet'); if (w && !t.o.gone) E.hands.take(E.me, w); }); E.like(t.o, .1); return 1.4; }, () => S.crowd.t > (S.fl || 0) && (S.fl = 0, true));
    if (o.meet?.some(m => m.me)) put('argue', 74, 'talk', .3, (E, t) => { const M = any(o.meet.filter(m => m.me)); S.act = 'meet'; S.wait = 60; S.talk(M.L, 'me', t.o, () => { S.wait = 1; E.like(t.o, .12); }); return 2; }, () => S.act !== 'meet' && S.act !== 'speak');
    if (o.candle) put('candle', 80, 'help', .2, (E, t) => { E.move(t.o, 'give', { arms:1 }); S.g.after(.6, () => { const w = E.thing('candle'); if (w && !t.o.gone) E.hands.take(E.me, w); }); E.like(t.o, .3); S.g.after(1.6, () => toast('candle')); return 2; });
    if (!o.quiet) put('photo', 60, 'film', .12, (E, t) => { E.move('player', 'take_picture'); if (!o.quiet) { S.crowd.set('cheer'); S.act = 'clap'; S.wait = 3.5; } S.g.after(1.6, () => toast('photo', S.crowd.n0)); return 2.4; }, () => S.act !== 'meet');
  }
  /** somebody of them comes within reach of the player */
  greet(p) { if (p.crowd >= this.crowd.n0) { p.life = { name:MEMBER, tags:'figure', acts:[] }; return; } const L = p.life; p.life = { name:L?.name || this.o.member || MEMBER, tags:'figure', acts:[...(L?.acts || []), ...this.acts] }; }
  // ------------------------------------------------------------------ one frame
  update(dt) {
    if (!this.on) return; const g = this.g, C = this.crowd, q = this.q, c = g.started ? g.player.pos : g.R.cam.position; this.d = Math.sqrt(dist2(this.x, this.z, c.x, c.z)); this.course.presence = this.presence;
    if (dt > 0) {
      if (this.due?.length) for (let i = this.due.length-1; i >= 0; i--) if (this.due[i][0] < C.t) { this.enter(this.due[i][1]); this.due.splice(i, 1); }
      if (q.phase === 'stand') { if (this.m) this.visit(); if ((this.wait -= dt) < 0) this.go(); } else if (q.phase === 'march') this.march.update(dt); if (!this.o.soft) this.join.update(dt); this.cars.update(dt); this.cast.update(dt); if ((this.tick -= dt) < 0) { this.tick = .6; this.look(); if (this.o?.honk && q.phase === 'stand' && rnd() < .22) this.honk(); }
    } C.update(dt); this.cast.draw();
  }
  /** a passing car sounds the horn for them, and they answer; those who are against it do it too, only shorter */
  honk(still) {
    const g = this.g, C = this.crowd; if (this.d > 75 || !g.started) return; let b = null, bd = 26*26; for (const c of g.cars.traffic) { if (c.gone || !c.ai || c.type === 'bus' || c.type === 'police' || (c.hornT || 0) > g.time || !still && Math.abs(c.v?.speed ?? c.speed ?? 0) < 1.5) continue; const d = dist2(c.x, c.z, this.x, this.z); if (d < bd) { bd = d; b = c; } } if (!b) return; b.hornT = g.time+14; const yes = rnd() < .8, big = /truck|bus/.test(b.type), two = /scooter|moto|bike/.test(b.type), n = yes ? 2+Math.floor(rnd()*2) : 1;
    for (let i = 0; i < n; i++) g.sound?.event(big ? 'horn.big' : two ? 'horn.small' : 'horn.car', { x:b.x, y:b.y+.8, z:b.z, id:b.id, rate:.96+b.id%5*.02, delay:i*(yes ? .24 : .5), vol:.8 }); this.honks = (this.honks || 0)+1; if (yes && this.act === 'chat') { C.set('cheer'); this.act = 'clap'; this.wait = 2.8; } if (this.honks%4 === 1) this.voice(this.first, 's_honk');
  }
  /** twice a second: has fright scattered them, does it rain, is everybody gone? */
  look() {
    const C = this.crowd, q = this.q; let run = 0, here = 0; for (let a = 0; a < C.n; a++) { if (C.st[a] === OFF) continue; here++; if (C.st[a] === RUN) run++; } if (/come|stand|march/.test(q.phase)) { /* they run for good when most of them run, and for longer than the first fright; otherwise they stop, look round and come back */ this.fled = run > 3 && run > here*.45 ? (this.fled || 0)+.5 : 0; if (this.fled > 2.4 || run > here*.8 && run > 3) { this.fled = 0; this.panic = true; q.to('go'); } this.wet = this.g.sky.rain > .35 ? this.wet+.6 : 0; if (this.wet > (q.phase === 'march' ? 130 : 50) && !this.o.stay) q.end(); /* nobody goes home because of the first drops: standing for 40 s of real rain, marching for almost two minutes */ } if (q.phase === 'go' && !here && !this.due?.length) q.over();
  }
  /** the phase has changed */
  to(p) {
    if (!this.group) return; /* still loading: open() begins with the phase it finds */ const C = this.crowd, me = this.id, n = this.group.length; if (p === 'march') { if (!this.on) return; this.m = null; this.beaters(false); C.song = null; C.set('calm'); this.act = 'chat'; this.march.begin(this.q.M); } if (p === 'go' || p === 'pack') this.march.halt(); if (p === 'stand') { this.wait = 1+rnd()*3; this.act = 'chat'; }
    if (p === 'pack') { this.m = null; this.beaters(false); C.song = null; C.set('clap'); this.act = 'pack'; const soft = this.o.soft; if (this.first >= 0) { if (!soft) this.role(this.first, MV.mega); this.voice(this.first, this.o.end || 's_end', !soft); } this.g.after(5, () => { if (this.id !== me || !this.on) return; C.set('calm'); if (this.first >= 0 && C.st[this.first] === AT) this.role(this.first, MV.talk); }); }
    if (p === 'go') { this.due = []; const L = this.group.map((_, i) => i).sort(() => rnd()-.5), lead = this.first >= 0 ? C.grp[this.first] : -1; this.m = null; C.set('calm'); L.forEach((g, i) => { const t = this.panic ? 0 : g === lead ? 26 : i/n*24; this.g.after(t, () => { if (this.id === me && this.on) this.leave(g, this.panic); }); }); }
  }
  close() { if (!this.on && !this.q) return; this.id++; this.on = false; this.panic = false; this.m = null; this.due = null; this.join.clear(); this.march.stop(); this.cast.clear(); this.crowd.clear(); this.tex?.dispose(); this.tex = null; for (const c of this.edge.cars) { c.gone = true; this.g.cars.remove?.(c); } this.edge.cars.length = 0; this.q = null; this.d = 1e9; }
}
/** one gathering from the first to the last person, also while nobody is near it */
class Stand {
  constructor(all, o) { this.all = all; if (o.march) o = { ...o, cast:(o.cast || []).filter(d => !d.set && !d.spin && !d.stay) }; this.o = o; [this.x, this.z, this.yaw = 0] = o.at; this.base = [this.x, this.z, this.yaw]; /* the place they belong to */ this.y = o.y ?? all.g.city.T(this.x, this.z); const n = Array.isArray(o.n) ? o.n[0]+rnd()*(o.n[1]-o.n[0]) : o.n ?? 20; this.n = clamp(Math.round(n), o.least ?? 3, 64); this.shape = FORM[o.shape] ? o.shape : 'arc'; this.secs = o.secs ?? 900; this.t = 0; this.phase = o.now ? 'stand' : 'come'; this.seed = o.seed ?? Math.floor(rnd()*1e6); this.live = null; this.mine = false; }
  to(p) { if (this.phase === p || this.phase === 'over') return; this.phase = p; this.t = 0; this.live?.to(p); this.all.g.emit('gathering', { id:this.o.id, phase:p, x:this.x, z:this.z, n:this.n, stand:this }); }
  /** they walk to another place: o.march = { to:[x, z, yaw], after:seconds }; false = there is no way */
  off() { const M = this.M ||= { to:this.o.march.to, shape:this.o.march.shape, way:streets(this.all.g.graph, this.base, this.o.march.to), s:0 }; if (!M.way) { this.M = null; this.o.march = null; return false; } M.len = long(M.way); this.to('march'); return true; }
  arrive() { this.base = [...this.M.to]; [this.x, this.z, this.yaw] = this.base; this.o.march = null; if (this.M.shape) this.shape = this.M.shape; this.to('stand'); }
  /** they pack up and go home */
  end() { if (this.phase === 'march') this.to('go'); else if (/come|stand/.test(this.phase)) this.to('pack'); }
  over() { this.to('over'); this.all.sleep(this); }
  clear() { this.phase = 'over'; this.all.sleep(this); }
  update(dt) { this.t += dt; const p = this.phase; if (p === 'come' && this.t > 80) this.to('stand'); else if (p === 'stand' && this.o.march && this.t > (this.o.march.after ?? 90)) this.off(); else if (p === 'stand' && !this.o.march && this.t > this.secs) this.to('pack'); else if (p === 'march' && !this.live?.march.on) { this.M.s += dt*1.05; [this.x, this.z] = spotAt(this.M.way, this.M.s); if (this.M.s > this.M.len) { if (this.live) this.all.sleep(this); this.arrive(); } } else if (p === 'pack' && this.t > 9) this.live ? this.to('go') : this.over(); else if (p === 'go' && (!this.live || this.t > 150)) this.over(); }
}
/** all small gatherings of the city: g.rally.small */
export class Smalls {
  constructor(r) {
    this.r = r; const g = this.g = r.g; this.L = []; this.pool = []; this.stands = []; /* those that are there for real now: passers-by walk around them */ this.cur = null; const all = f => { for (const s of this.pool) if (s.on) f(s); }, near = (s, x, z, m) => dist2(s.x, s.z, x, z) < (s.r+m)**2;
    g.on('harm', e => all(s => { if (s.crowd.inside(e.p.x, e.p.z, 3)) s.crowd.scare(e.p.x, e.p.z, e.dead ? 16 : e.how === 'fist' ? 4 : 9, e.how === 'fist' ? .45 : .9); })); g.on('crash', (c, e) => all(s => { /* a bump makes the nearest jump aside, only a real accident frightens everybody */ if (e.dv > 2.4 && near(s, e.x, e.z, 8)) s.crowd.scare(e.x, e.z, Math.min(11, 2.5+e.dv*.8), Math.min(.7, .12+e.dv*.05)); })); g.on('weapon', e => { if (e?.kind) all(s => { if (near(s, e.x, e.z, 14)) s.crowd.scare(e.x, e.z, e.kind === 'gun' ? 30 : 12, .9); }); }); g.on('shot', e => all(s => { if (e.p === undefined && near(s, e.x, e.z, 45)) s.crowd.scare(e.x, e.z, 70, 1); }));
  }
  /** full persons of all of them, for the count of the street */
  get full() { let n = 0; for (const s of this.pool) n += s.crowd.full.length; return n; }
  /** o: { type (a ready-made group of data/groups.js, everything else overrides it), at:[x, z, yaw = where the front looks], n, secs, shape:'row' | 'arc' | 'circle' | 'cluster' | 'rail', now = everybody is there already, seed }; null when it would stand in the way of another one or of the rally */
  put(o) { const q = { ...GROUPS[o.type], id:o.type, ...o }, [x, z] = q.at; if (!q.signs || this.L.some(s => s.phase !== 'over' && dist2(s.x, s.z, x, z) < 26*26) || this.r.on && this.r.crowd.inside(x, z, 40)) return null; const s = new Stand(this, q); this.L.push(s); this.g.emit('gathering', { id:q.id, phase:s.phase, x, z, n:s.n, stand:s }); return s; }
  near(x, z, m = 30) { let b = null, bd = 1e9; for (const s of this.L) { const d = Math.sqrt(dist2(s.x, s.z, x, z)); if (d < bd && d < m) { bd = d; b = s; } } return b; }
  /** cars.js asks through people.js: who walks in the lane of the cars? */
  block(c, t) { for (const s of this.pool) if (s.on) s.march.block(c, t); }
  sleep(s) { const l = s.live; s.live = null; l?.close(); }
  async wake(s) { let l = this.pool.find(p => !p.q); if (!l) { if (this.pool.length >= (AWAKE[this.g.R.preset] || 2)) return; this.pool.push(l = new Small(this)); } s.live = l; l.q = s; const k = s.phase === 'come' ? clamp(s.t/70, .15, 1) : 1; try { if (!await l.open(s, k)) return; } catch (e) { console.error('gathering', s.o.id, e); s.clear(); } }
  clear() { for (const s of [...this.L]) s.clear(); this.L.length = 0; }
  update(dt) {
    const g = this.g, L = this.L; this.stands.length = 0; for (const s of this.pool) if (s.on && !/go|march/.test(s.q.phase)) this.stands.push(s); if (!L.length) { if (this.cur) { this.cur = null; this.ear(); if (!this.r.on) { g.rig.crowd = 0; g.bodies.lens.value = 1.15; } } return; } const c = g.started ? g.player.pos : g.R.cam.position, V = (VIEW[g.R.preset] || 110)+60; let b = null, bd = 1e9;
    for (let i = L.length-1; i >= 0; i--) { const s = L[i]; if (dt > 0) s.update(dt); if (s.phase === 'over') { L.splice(i, 1); continue; } const d = Math.sqrt(dist2(s.x, s.z, c.x, c.z)); if (!s.live && d < V && /come|stand|march/.test(s.phase) && g.people.ok) this.wake(s); else if (s.live?.on && d > V+50) this.sleep(s); const l = s.live; if (l?.on) { l.update(dt); const e = d-l.r; if (!l.o.soft && e < 60 && e-(l === this.cur ? 8 : 0) < bd) { bd = e-(l === this.cur ? 8 : 0); b = l; } } }
    if (b !== this.cur) { this.cur = b; } this.ear(); if (!this.r.on) { const P = g.player.pos, inn = b && g.started && !g.player.car && b.crowd.inside(P.x, P.z); g.rig.crowd = damp(g.rig.crowd || 0, inn ? .7 : 0, 2, dt); g.bodies.lens.value = inn ? .62 : 1.15; }
  }
  /** whose voices the sound system plays: the rally as long as one is in it, otherwise the nearest gathering */
  ear() { const g = this.g, r = this.r, b = this.cur; g.crowd = b && !(r.on && r.presence > 0) ? b.crowd : r.on ? r.crowd : undefined; }
}
