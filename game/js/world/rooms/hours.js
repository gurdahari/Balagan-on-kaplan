// Every hour has its life: who comes to a house when, what they do there together, what they talk about when they come out again. The timetable and all words are rows in data/hours.js.
// This file moves the people: they come from the street (whole companies too), go in through the door, take their places, stay until the end, go out in twos and threes and stand beside the door for a while. Where no room is built (the house is far away) they go in and come out all the same. Explained in docs/ROOMS.md
import { clamp, damp, dampAngle, dist2, hash } from '../../core/util.js';
import { GR } from '../../phys/world.js';
import { HOURS, EVENTS, AFTER } from '../../../data/hours.js';
import { WHO } from '../../../data/town.js';
import { MIX } from '../../../data/people.js';
import { TIES } from '../../../data/company.js';
import { out } from './plan.js';
const any = L => L[Math.random()*L.length|0], lift = s => s.sit ? (s.h || .46)-.55 : s.src?.up || 0, TAU = Math.PI*2, PRAYER = /^(shacharit|mincha|arvit|shabbat)$/, SIT = ['sit_look','sit_relaxed','sit_table_look'], clock = h => { const m = Math.round(h*12)*5; return `${Math.floor(m/60)}:${String(m%60).padStart(2, '0')}`; };
/** hours: so long before the beginning the first ones come; the prayer at sunset in December */
export const BEFORE = .9, SUNSET = 16.3;

// ------------------------------------------------------------------ the timetable (no browser needed: tools/rooms/hours.mjs prints it)
/** the real times of a synagogue out of its record ('weekday: שחרית-6:20, מנחה-בזמן; Shabbat: ...'), those of the winter: [[key, from, to]] */
export function prayers(h, day) {
  const L = [], s = h.split(';').map(q => q.trim()).find(q => q.startsWith(day === 6 ? 'Shabbat' : 'weekday')); if (!s) return L; const C = [...s.matchAll(/שחרית|מנחה|ערבית/g)];
  C.forEach((m, i) => {
    const t = s.slice(m.index+m[0].length, C[i+1]?.index ?? s.length).replace(/ק\s*\d+:\d+/g, ' '); if (/א-ד/.test(t) && day > 3 || /ה'/.test(t) && day !== 4) return; const at = [...t.matchAll(/(\d+):(\d+)/g)].map(q => +q[1]+q[2]/60), key = m[0] === 'שחרית' ? day === 6 ? 'shabbat' : 'shacharit' : m[0] === 'מנחה' ? 'mincha' : 'arvit';
    if (/בזמן/.test(t)) at.push(key === 'arvit' ? 17.3 : day === 6 ? 15.9 : SUNSET); if (/נץ/.test(t)) at.push(6.3); for (const a of at) L.push([key, a, a+(key === 'shabbat' ? 2.6 : key === 'shacharit' ? .85 : key === 'arvit' ? .5 : a < 15 ? .4 : .9)]);
  });
  L.sort((a, b) => a[1]-b[1]); L.forEach((q, i) => { if (L[i+1]) q[2] = Math.min(q[2], L[i+1][1]); }); return L.filter(q => q[2]-q[1] > .29);
}
/** what happens in a house on a day of the week, one after the other: [{ key, from, to, n }] */
export function today(kind, id, day, rec, area = 99) {
  if (area < 20 && !rec) return [];   // a shop as small as that has no room for a class
  const L = [], put = (key, from, to, n) => { if (!L.some(q => from < q.to-.02 && to > q.from+.02)) L.push({ key, from, to, n }); }, some = (r, i) => r[4][0]+Math.floor(hash(id, 80+i*7+day)*(r[4][1]-r[4][0]+1)), rows = (HOURS[kind] || []).map((r, i) => { const W = r[3].split('|'); return [r[0].includes(day) && hash(id, 40+i) < (r[5] ?? 1), W[(Math.floor(hash(id, 60+i)*97)+day)%W.length], r[1], r[2], some(r, i)]; }).filter(q => q[0]);
  const real = kind === 'synagogue' && rec?.h ? prayers(rec.h, day) : []; for (const q of rows) if (q[1] === 'kabbalat') put(...q.slice(1)); for (const [k, a, b] of real) put(k, a, b, 7+Math.floor(hash(id, a*10+day)*4));
  for (const [, key, from, to, n] of rows) { if (real.length && PRAYER.test(key) && !(key === 'shabbat' && !real.some(q => q[0] === key))) continue; const S = key === 'kiddush' && L.find(q => q.key === 'shabbat'); put(key, S ? S.to : from, S ? S.to+1 : to, n); } return L.sort((a, b) => a.from-b.from);
}
/** the one that is on, or that begins within the next half hour */
export const current = (L, h) => { for (let i = 0; i < L.length; i++) { const q = L[i]; if (h < q.to && h >= Math.max(q.from-BEFORE, L[i-1]?.to ?? 0)) return q; } return null; };

// ------------------------------------------------------------------ places in a room
/** the floor one can walk on from the door: on[k] = 1, D[k] = metres to the next thing */
export function floor(R) {
  const W = R.ways, { nx, nz, a } = W, n = nx*nz, c = W.pos(0)[1]-W.pos(nx)[1], D = new Float32Array(n), on = new Uint8Array(n), s = W.free(R.gate(0), -.6), Q = [s]; if (s < 0) return null; on[s] = 1;
  for (let h = 0; h < Q.length; h++) { const k = Q[h], i = k%nx; for (const m of [i ? k-1 : -1, i < nx-1 ? k+1 : -1, k-nx, k+nx]) if (m >= 0 && m < n && !on[m] && !a[m]) { on[m] = 1; Q.push(m); } }
  for (let k = 0; k < n; k++) { const i = k%nx, j = (k-i)/nx; D[k] = a[k] ? 0 : !i || !j || i === nx-1 || j === nz-1 ? 1 : Math.min(D[k-1], D[k-nx], D[k-nx-1]+.41, D[k-nx+1]+.41)+1; } for (let k = n-1; k >= 0; k--) { const i = k%nx, j = (k-i)/nx; if (D[k] && i < nx-1 && j < nz-1 && i) D[k] = Math.min(D[k], D[k+1]+1, D[k+nx]+1, D[k+nx+1]+1.41, D[k+nx-1]+1.41); } for (let k = 0; k < n; k++) D[k] *= c; return { W, on, D, n };
}
/** n places for what E does in room R: { x, z, yaw, sit, h, sex, src }, in the order in which they are taken. head = place of the one who leads, c = the middle, r = radius of a ring that is free all round */
export function places(R, E, n) {
  const F = floor(R), S = R.m.spots, L = [], out = { L, head:null, c:[0, -R.d/2], r:0 }; if (!F || E.at === 'hall') return out; const { W, on, D } = F, took = []; for (const s of S) if (s.name === 'till' || s.name === 'keep' || s.name === 'staff') took.push([s.x, s.z, .55]); took.push([R.gate(0), -.5, 1]);
  const near = (x, z, gap = .6, far = 2.8, clear = .1) => { let b = null, d = far*far; for (let k = 0; k < F.n; k++) { if (!on[k] || D[k] < clear) continue; const p = W.pos(k); if (p[1] > -.9) continue; const e = (p[0]-x)**2+(p[1]-z)**2; if (e < d && !took.some(t => Math.hypot(t[0]-p[0], t[1]-p[1]) < Math.max(gap, t[2] || 0))) { d = e; b = p; } } return b; };
  const stand = (x, z, yaw, o = {}) => { const p = near(x, z, o.gap, o.far, o.clear); if (!p) return null; took.push(p); const s = { x:p[0], z:p[1], yaw:typeof yaw === 'function' ? yaw(p) : yaw, ...o }; if (o.keep !== false) L.push(s); return s; }, to = (x, z) => p => Math.atan2(x-p[0], z-p[1]);
  // the largest free place of the room, rather in its middle than at the door
  let b = -1, bd = -1; for (let k = 0; k < F.n; k++) { if (!on[k]) continue; const p = W.pos(k), v = D[k]-(p[1] > -1.6 ? 1 : 0)-Math.abs(p[1]+R.d*.5)*.03; if (v > bd) { bd = v; b = k; } } const c = b < 0 ? out.c : W.pos(b), free = b < 0 ? 0 : D[b]; out.c = c;
  if (E.at === 'seat' || E.at === 'mat') {
    const seats = S.filter(s => (E.at === 'mat' ? s.do === 'stretch' : s.sit && !/sofa|nap/.test(s.do || '')) && !s.p).map((s, i) => [hash(R.id, i+(E.at === 'seat' ? 3 : 0)), s]).sort((a, b) => a[0]-b[0]).map(q => q[1]), up = E.at === 'mat' ? 0 : Math.round(n*(E.stand || 0)); let k = 0;
    for (const s of seats) { if (L.length >= n) break; if (k < up) { let done = false; const f = [Math.sin(s.yaw), Math.cos(s.yaw)]; for (const [a, b] of [[0, .5], [.6, 0], [-.6, 0], [0, -.65]]) { const x = s.x+f[0]*b+f[1]*a, z = s.z+f[1]*b-f[0]*a, p = near(x, z, .55, .34, .05); if (p) { took.push(p); L.push({ x:p[0], z:p[1], yaw:s.yaw, sex:s.sex, src:s }); done = true; break; } } if (done) { k++; continue; } } L.push(E.at === 'mat' ? { x:s.x, z:s.z, yaw:s.yaw, src:s } : { x:s.x, z:s.z, yaw:s.yaw, sit:true, h:s.h, sex:s.sex, src:s }); took.push([s.x, s.z]); }
    // no seat left: one stands and looks where the others look
    const yaw = seats[0]?.yaw ?? 0; while (L.length < n && stand(c[0]+(Math.random()-.5)*2, c[1]+(Math.random()-.5)*2, yaw, { gap:.7 })); const T = S.find(s => s.teacher), h = L.length ? L[0] : { x:c[0], z:c[1] }; out.head = E.lead && (T && !T.p ? { x:T.x, z:T.z, yaw:T.yaw } : stand(h.x+Math.sin(yaw)*2, h.z+Math.cos(yaw)*2, to(c[0], c[1]), { keep:false, far:6 })); return out;
  }
  if (E.at === 'any') { const Q = S.filter(s => (s.folk || s.name === 'look') && !s.p && !s.occ && s.do !== 'boxing'); for (let i = 0; i < Q.length && L.length < n*.6; i++) { const s = Q[(i*7+R.id)%Q.length]; if (L.some(q => q.src === s || Math.hypot(q.x-s.x, q.z-s.z) < .5)) continue; L.push({ x:s.x, z:s.z, yaw:s.yaw, sit:s.sit, h:s.h, sex:s.sex, clips:s.sit ? null : s.clips, src:s }); took.push([s.x, s.z]); } for (let i = 0; L.length < n && i < n*2; i++) { const a = stand(c[0]+(hash(R.id, i)-.5)*R.w*.8, c[1]+(hash(R.id, i+50)-.5)*R.d*.8, 0, { gap:.75, far:4 }); if (!a) break; const m = L.length < n && stand(a.x+.8, a.z, to(a.x, a.z), { gap:.62, far:1.1 }); a.yaw = m ? Math.atan2(m.x-a.x, m.z-a.z) : hash(R.id, i+9)*TAU; } return out; }
  if (E.at === 'pairs') { for (let i = 0; L.length+1 < n+n%2 && i < n; i++) { const a = i*2.4, r = Math.sqrt(i)*.85, q = near(c[0]+Math.sin(a)*r, c[1]+Math.cos(a)*r, .95, 3, .3); if (!q) break; const y = hash(R.id, i+20)*TAU, x = Math.sin(y)*.36, z = Math.cos(y)*.36; took.push([q[0], q[1], 1.15]); L.push({ x:q[0]-x, z:q[1]-z, yaw:y }, { x:q[0]+x, z:q[1]+z, yaw:y+Math.PI }); } out.head = E.lead && stand(c[0], c[1]-2, to(c[0], c[1]), { keep:false, far:5 }); return out; }
  if (E.at === 'rows') { const d = E.front ? 1 : -1, w = Math.min(4, Math.max(2, Math.floor(R.w/1.1))), k = Math.ceil(n/w), z0 = clamp(c[1]-d*.4, -R.d+1, -1.8); out.head = E.lead && stand(c[0], z0+d*1.5, d > 0 ? Math.PI : 0, { keep:false, far:3 }); for (let i = 0; i < n; i++) { const row = Math.floor(i/w), m = Math.min(w, n-row*w); stand(c[0]+(i%w-(m-1)/2)*.72, z0-d*row*.85, d > 0 ? 0 : Math.PI, { gap:.62, far:3.4 }); } return out; }
  // a ring; when the free place is too small for it everybody stands as near to it as he can
  const N = n+(E.lead && !E.mid ? 1 : 0), want = Math.max(E.turn ? 1.15 : .95, N*(E.turn ? .78 : .74)/TAU), whole = free-.12 >= want; if (whole) out.r = want; if (E.mid && E.lead) out.head = stand(c[0]+.5, c[1], to(c[0]-.2, c[1]), { keep:false, far:1.5 }); if (E.lies) { const q = { x:c[0]-.1, z:c[1], yaw:Math.PI/2, clips:[E.lies], lies:true }; took.push([q.x, q.z, .7]); L.push(q); }
  for (let i = 0; i < N && L.length < n+(E.lead && !E.mid ? 1 : 0); i++) { const a = i*TAU/N+hash(R.id, 31)*TAU, s = stand(c[0]+Math.sin(a)*want, c[1]+Math.cos(a)*want, to(c[0], c[1]), { gap:whole ? .45 : .6, far:whole ? .5 : 3.6 }); if (!s) continue; if (whole && W.open(c[0]+Math.sin(a)*want, c[1]+Math.cos(a)*want)) { s.x = c[0]+Math.sin(a)*want; s.z = c[1]+Math.cos(a)*want; s.a = a; s.yaw = a+Math.PI; } else out.r = 0; }
  if (E.lead && !E.mid && L.length) { out.head = L.shift(); if (!E.turn) for (const s of L) s.yaw = Math.atan2((out.head.x*2+c[0])/3-s.x, (out.head.z*2+c[1])/3-s.z); } return out;
}

// ------------------------------------------------------------------ two or three who go out together
class By {
  constructor(H, m, o) { this.H = H; this.m = m; this.o = o; this.got = []; this.t = 1e9; this.a0 = Math.random()*6.283; this.q = null; for (const p of m) p.pairOf = this; H.by.push(this); }
  /** where p stands when he is out: in the ring beside the door in which they will talk */
  spot(p) { const { d } = this.o, H = this.H, q = this.q ||= H.aside(d, 34) || [d.x+d.nx*2.4, d.z+d.nz*2.4], w = this.m.indexOf(p)/this.m.length*6.283+this.a0; return [q[0]+Math.sin(w)*.55, q[1]+Math.cos(w)*.55]; }
  /** p stands in front of the door and waits for the others; they come, too */
  came(p) { const T = this.H.T; p.state = 'watch'; p.until = 1e9; p.face = null; p.act(null); if (!this.got.length) { this.t = T+11; for (const q of this.m) if (q !== p && q.home && q.state === 'stay' && q.until > T+3) { q.until = T+Math.random()*2; q.todo = 0; q.paid = true; } } this.got.push(p); }
  tick(T) {
    this.m = this.m.filter(p => !p.gone && p.alive && !p.rag && p.pairOf === this && p.state !== 'flee' && p.home); const n = this.m.length; if (!n) return true; const L = this.got.filter(p => this.m.includes(p)); if (!L.length && T < this.t || L.length < n && T < this.t) return false;
    for (const p of this.m) p.pairOf = null; for (const p of L) p.home.free(p); this.H.gather(L, { ...this.o, q:this.q, a0:this.a0 }); return true;
  }
}
/** some on their way to a house; for a company it looks like the Visit of life/visit.js */
class Come {
  constructor(E, m, C) { this.E = E; this.m = m; this.C = C || null; this.k = 'way'; this.end = E.H.T+110; this.flow = E.flow; const G = { x:E.d.x+E.d.nx*.6, z:E.d.z+E.d.nz*.6, on:true, flow:E.flow }; if (C) { C.visit?.drop(); C.visit = this; C.goal = G; C.plan = null; } else m[0].goal = G; E.way.push(this); }
  check(T) {
    const E = this.E; if (this.k !== 'way') return false; for (const p of this.m) if (p.gone || !p.alive || p.rag || p.foe) { this.drop(); return false; } if (T > this.end || E.over) { this.drop(); return false; } let ok = false, all = true;
    for (const p of this.m) { if (this.C ? this.C.busy(p) : p.brain || p.own || p.home || p.state !== 'walk') return false; const d = dist2(p.x, p.z, E.d.x, E.d.z), s = d < 9 || d < E.r2 && !p.edge?.t && this.sees(p); if (s) ok = true; else if (d > 30 || !this.sees(p)) all = false; } if (!ok || !all) return false; this.k = 'in'; this.off(); if (this.C) { this.C.visit = null; this.C.end(); } for (const p of this.m) { p.goal = null; E.take(p); } return true;
  }
  sees(p) { const d = this.E.d, dx = d.x+d.nx*.5-p.x, dz = d.z+d.nz*.5-p.z, D = Math.hypot(dx, dz) || 1; return this.E.H.g.phys.cast(p.x, (p.y ?? d.y)+1, p.z, dx/D, 0, dz/D, D-.3, GR.cam) === Infinity; }
  off() { const i = this.E.way.indexOf(this); if (i >= 0) this.E.way.splice(i, 1); }
  abort() { this.drop(); }
  drop() { this.k = 'off'; this.off(); const C = this.C; if (!C) { if (!this.m[0].gone) this.m[0].goal = null; return; } if (C.visit === this) { C.visit = null; if (!C.over && C.m[0]) C.goal = C.K.goal(C.m[0]); } }
}

// ------------------------------------------------------------------ one happening in one house
class Event {
  constructor(H, e, q) {
    this.H = H; this.e = e; this.q = q; this.D = EVENTS[q.key]; this.m = []; this.way = []; this.go = []; this.L = []; this.next = this.word = this.beat = 0; this.over = false; this.a = 0; this.dir = 1; this.day = H.day; const p = e.plan, h = H.h, g = p.holes[Math.floor((p.holes.length-1)/2)], d = out(p, g.x, 0, 0); this.d = { x:d[0], y:p.y, z:d[2], nx:p.nx, nz:p.nz }; this.r2 = (H.gap(this.d)+2.5)**2;
    this.n = Math.max(2, Math.round(q.n*H.size)); this.inn = Math.round(this.n*(h > q.from+.12 ? 1 : H.sees(this) ? 0 : clamp(.2+(h-q.from+BEFORE)/BEFORE*.65, 0, 1)));
  }
  get R() { const R = this.e.room; return R?.up && R.home ? R : null; }
  /** how many are still to come */
  get left() { let n = this.n-this.inn-this.m.length-this.go.length; for (const c of this.way) n -= c.m.length; return n; }
  /** a few times a second; false = this happening is over and everybody has gone */
  tick(h) {
    const R = this.R, T = this.H.T, q = this.q; if (R !== this.R0) { this.R0 = R; if (R) this.enter(R); else this.hush(); } this.go = this.go.filter(p => !p.gone && p.brain); for (const c of [...this.way]) if (!c.C) c.check(T); else if (c.C.over || c.C.visit !== c) c.off();
    if (!this.over && (h >= q.to || h < q.from-BEFORE-.2 || this.day !== this.H.day)) this.finish(h); if (this.over) { if (this.inn > 0 && T > this.next) { this.next = T+2.2+Math.random()*3; this.emerge(R); } return this.inn > 0 || this.m.length > 0; }
    if (h < q.from+.25 && T > this.next && this.r2 < 200) { this.next = T+1.2+Math.random()*2.6; if (this.left > 0) this.call(); } else if (h > q.from && h < q.from+.25 && !R && this.left > 0) this.inn += this.left; if (R) this.on(R, h, T); return true;
  }
  /** the room has just been built: everybody who is in the house gets a body and a place */
  enter(R) { const n = this.inn, D = this.D; const p = places(R, D, this.n+(D.join && D.at === 'seat' ? 1 : 0)); this.L = p.L; this.head = p.head; this.c = p.c; this.rr = p.r; this.d.x = R.door.x; this.d.z = R.door.z; if (this.over) return; this.deed(R); if (D.at === 'hall') return; if (D.lead && this.head) this.leader(R); this.inn = 0; for (let i = 0; i < n; i++) if (!this.fill(R)) break; }
  /** somebody who is here already */
  fill(R) { const av = this.H.pick(this.e.kind); if (!av) return null; const p = R.home.add(av, { state:'stay' }), s = this.free(p); if (!s) { R.home.drop(p, true); return null; } const q = R.at(s.x, -s.z); p.x = q[0]; p.y = R.y+lift(s); p.z = q[2]; p.yaw = R.yaw+s.yaw; this.own(p, s); this.settle(p); return p; }
  own(p, s) { p.ev = this; p.at = s; s.occ = 1; if (s.src) s.src.occ = (s.src.occ || 0)+1; p.paid = true; p.todo = 0; this.m.push(p); }
  free(p) { return this.L.find(s => !s.occ && (!s.sex || s.sex === p.sex) && !(s.src?.occ > 0)); }
  /** he is at his place */
  settle(p) { p.state = 'stay'; p.v = 0; p.until = this.over ? this.H.T+1+Math.random()*3 : 1e9; p.goal = null; this.pose(p, .4); }
  pose(p, fade = .5) { const s = p.at, D = this.D; if (!s) return; p.act(this.clip && !s.sit && !s.lies ? this.clip : any(s.clips || (s.sit ? D.sits || SIT : D.pose)), { fade }); p.swap = this.H.T+7+Math.random()*12; }
  leader(R) { const g = this.H.g, D = this.D.lead, A = (g.bodies.ready || []).filter(a => (!D.sex || a.sex === D.sex) && (D.cast ? D.cast.test(a.id) : !/police|medical|construction|delivery|sports/.test(a.id))), av = A.length && any(A); if (!av) return; const s = { ...this.head, name:'lead', clips:D.clips, folk:false }, p = R.home.add(av, { state:'post', job:'lead', post:s, next:0, swap:0, rest:1e9 }), q = R.at(s.x, -s.z); p.x = q[0]; p.y = R.y; p.z = q[2]; p.yaw = R.yaw+s.yaw; s.p = p; p.ev = this; this.lead = p; R.home.idle(p); }
  /** what the player can do with them */
  deed(R) { const J = this.D.join; if (!J || this.D.at === 'hall') return; let s = this.D.at === 'seat' ? this.L.pop() : null; if (!s) { const F = { x:this.c[0], z:this.c[1], yaw:0 }; s = this.D.at === 'ring' && this.L.length > 2 ? this.L.pop() : F; } const sit = !!s.sit && /^sit/.test(J.clip); this.j = { name:'do', do:'join', deed:sit ? { ...J, sit:true } : J, x:s.x, z:s.z, yaw:s.yaw, h:s.h, sit, r:1.5 }; R.m.spots.push(this.j); }
  // ---------------------------------------------------------------- while it goes on
  on(R, h, T) {
    const D = this.D, H = this.H, F = H.Q.folk, P = H.g.player, near = H.Q.at === R || dist2(P.x, P.z, this.d.x, this.d.z) < 100, runs = h >= this.q.from; if (runs && !this.snd && D.music) this.snd = H.g.sound.loop(D.music, { vol:.34, x:R.x, y:R.y+1.6, z:R.z, bus:'world' }); this.live = runs;
    if (D.sync && runs && T > this.beat) { this.beat = T+9+Math.random()*4; this.clip = D.pose[this.k = ((this.k ?? -1)+1)%D.pose.length]; this.dir = /_r$/.test(this.clip) ? -1 : 1; for (const p of this.m) if (p.state === 'stay' && !p.at?.sit) this.pose(p, .35); } else for (const p of this.m) if (p.state === 'stay' && T > (p.swap || 0) && !this.clip) this.pose(p);
    if (runs && near && T > this.word && F.quiet < T) { const p = this.voice(R); this.word = T+9+Math.random()*12; if (p) F.say(p, D.says, 6, 'self'); }
  }
  /** who speaks for all: the one who leads, the teacher, who has the desk, or anybody */
  voice(R) { const ok = p => p && !p.gone && p.alive && !p.rag && (p.state === 'post' || p.state === 'stay'); if (ok(this.lead)) return this.lead; const t = R.m.spots.find(s => s.teacher)?.p; return ok(t) ? t : ok(R.keeper) ? R.keeper : this.m.find(ok); }
  frame(dt) { if (!this.D.turn || !this.live || !this.rr || this.over) return; this.a += dt*.20*this.dir; for (const s of this.L) if (s.a !== undefined) { const a = s.a+this.a; s.x = this.c[0]+Math.sin(a)*this.rr; s.z = this.c[1]+Math.cos(a)*this.rr; s.yaw = a+Math.PI; } }
  hush() { this.snd?.stop(1.2); this.snd = null; this.clip = null; this.j = null; }
  // ---------------------------------------------------------------- they come
  /** somebody sets out for this house: a company or one alone who is near, or new ones round the corner whom the player has not seen come */
  call() {
    const H = this.H, g = H.g, P = g.people, K = g.companies, d = this.d, left = this.left, own = !!WHO[this.e.kind] || this.D.old !== undefined; if (g.rally?.on && dist2(g.player.x, g.player.z, d.x, d.z) > 60*60) return; const W = this.flow ??= K?.flow(d.x, d.z, 170, 14) || false;
    if (!own && K && Math.random() < .55) for (const C of K.L) { const p = C.m[0]; if (C.over || C.visit || C.state !== 'walk' || C.conv?.on || C.m.length > left+1 || !p) continue; const e = dist2(p.x, p.z, d.x, d.z); if (e > 48*48 || e < 64 || C.m.some(p => C.busy(p) || p.state !== 'walk') || Math.random() < .5 || !C.lead(d, 14)) continue; return new Come(this, C.m, C); }
    const n = K && left > 1 ? Math.random() < .35 && left > 2 ? 3 : Math.random() < .7 ? 2 : 1 : 1, S = W && H.corner(W, (this.q.from-H.h)*60-4-Math.random()*24, n > 1 ? .7 : 1.15), m = []; if (!S) return; for (let i = 0; i < n; i++) { const av = H.pick(this.e.kind, this.D.old); if (!av) break; const p = P.add(av, { edge:S.E }); g.way?.(p); m.push(p); } if (!m.length) return; const E = S.E, yaw = Math.atan2(E.dx, E.dz), C = m.length > 1 ? K.make(m, H.tie(m, this.D.tie), { goal:{ x:d.x, z:d.z } }) : null;
    m.forEach((p, i) => { const [f, o] = C ? C.slot(i) : [0, .3], q = clamp(S.s+f, .05, E.len-.05), w = (C ? C.side : 0)+o; p.x = E.x+E.dx*q+E.nx*w; p.z = E.z+E.dz*q+E.nz*w; p.yaw = yaw; p.cs = q; p.v = C ? C.v0 : 1.2; if (i) p.arms = null; }); if (C) { C.v = C.v0; C.ref = S.s; } new Come(this, m, C);
  }
  /** p stands at the door and goes in: to his place when the room is there, otherwise he is simply gone */
  take(p) {
    const R = this.R; if (!R) { this.vanish(p); return; } const s = this.free(p); if (!s) return; R.home.take(p); this.own(p, s); if (!R.home.route(p, s.x, s.z)) { R.home.free(p); return; } p.state = 'walk'; p.goal = 'ev'; this.H.g.emit('event', { kind:'enter', x:p.x, z:p.z, k:.05, who:p, to:null, what:R.kind, tags:['room'], r:5 });
  }
  /** the last metres to a door behind which no room is built, too far away to look in */
  vanish(p) { const d = this.d, P = this.H.g.people; let t = 0; p.edge = null; p.state = 'watch'; p.until = 1e9; p.own = 'room'; p.hold(null); this.go.push(p); p.brain = (p, dt) => { const dx = d.x+d.nx*.3-p.x, dz = d.z+d.nz*.3-p.z, D = Math.hypot(dx, dz) || 1; t += dt; if (this.R && !this.over && D > 1) { p.brain = null; p.own = null; this.take(p); return; } if (D < .3 || t > 16) { if (!this.over) this.inn++; P.remove(p); return; } p.v = damp(p.v, Math.min(1.3, D*2+.3), 5, dt); p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 8, dt); p.x += dx/D*p.v*dt; p.z += dz/D*p.v*dt; }; }
  // ---------------------------------------------------------------- they go
  /** the end: into the hall, or out in twos and threes */
  finish(h) {
    this.over = true; const R = this.R, H = this.H, T = H.T, D = this.D, j = this.j; this.hush(); if (R && j) { const i = R.m.spots.indexOf(j); if (i >= 0) R.m.spots.splice(i, 1); } if (R && D.clap && dist2(H.g.player.x, H.g.player.z, R.x, R.z) < 400) H.g.sound.play('crowd_applause_loop', { x:R.x, y:R.y+1, z:R.z, vol:.45, dur:4.5 }); const L = this.m.filter(p => p.state !== 'flee').sort((a, b) => a.x+a.z*.7-b.x-b.z*.7), l = this.lead; if (l) { this.lead = null; l.post.p = null; l.job = null; l.post = null; l.ev = null; l.at = null; l.state = 'stay'; l.todo = 0; l.paid = true; l.until = T+4+L.length; }
    const N = D.then === 'hall' && current(H.today(this.e), h+.01); if (N && h < N.to) { const E = H.begin(this.e, N); E.inn = this.inn; this.inn = 0; const s = R?.m.spots.find(s => s.do === 'peek'); L.forEach((p, i) => { p.into = E; p.todo = 0; const go = () => { if (p.gone || p.ev !== this) return; R.home.leave(p); if (s && R.home.route(p, s.x+(Math.random()-.5)*.5, s.z)) { p.act(null); p.state = 'walk'; p.goal = 'hall'; } else { E.inn++; R.home.drop(p, true); } }; H.g.after(.4+i*.55, go); }); return; }
    for (let i = 0, k = 0; i < L.length; k++) { const n = L.length-i === 3 ? 3 : L.length-i < 3 ? L.length-i : Math.random() < .4 ? 3 : 2, m = L.slice(i, i+n), t = T+.6+k*2.6+Math.random(); i += n; m.forEach((p, j) => { p.todo = 0; p.paid = true; if (p.state === 'stay') p.until = t+j*.7; }); if (m.length > 1) new By(H, m, this.side()); }
  }
  side() { return { d:this.d, tie:this.D.tie, talk:this.D.talk }; }
  /** a few come out of the hall or, where no room is built, out of the house */
  emerge(R) {
    const H = this.H, g = H.g, n = Math.min(this.inn, Math.random() < .35 ? 3 : 2), m = []; this.inn -= n; const s = R?.m.spots.find(s => s.do === 'peek' || s.name === 'hide'), d = this.d; for (let i = 0; i < n; i++) { const av = H.pick(this.e.kind, this.D.old); if (!av) return; if (R) { const p = R.home.add(av, { state:'watch' }), q = R.at((s ? s.x : R.gate(0))+(i-.5)*.5, s ? -s.z : R.d-.8); p.x = q[0]; p.y = R.y; p.z = q[2]; p.yaw = R.yaw; p.todo = 0; p.paid = true; p.until = H.T+.3+i*.8; m.push(p); } else { const p = g.people.add(av, { state:'watch' }), w = (i-(n-1)/2)*.7; p.x = d.x+d.nx*(.6+i*.3)+d.nz*w; p.z = d.z+d.nz*(.6+i*.3)-d.nx*w; p.y = g.city.T(p.x, p.z)+.14; p.yaw = Math.atan2(d.nx, d.nz); p.state = 'walk'; p.edge = null; g.people.attach(p); m.push(p); } }
    if (R) { if (m.length > 1) new By(H, m, this.side()); } else H.gather(m, this.side());
  }
  /** p has left the room, whyever */
  lost(p) { const i = this.m.indexOf(p); if (i >= 0) this.m.splice(i, 1); if (p.at?.src) p.at.src.occ = Math.max(0, (p.at.src.occ || 1)-1); p.ev = null; if (p === this.lead) this.lead = null; else if (i >= 0 && p.home?.shut && !this.over) this.inn++; }
  /** nobody is near any more */
  drop() { this.over = true; this.hush(); for (const c of [...this.way]) c.drop(); this.inn = 0; }
}

// ------------------------------------------------------------------ all of them
export class Hours {
  constructor(Q) { this.Q = Q; this.g = Q.g; this.ev = []; this.by = []; this.t = this.far = 0; this.size = { low:1, medium:1.15, high:1.35, ultra:1.6 }[Q.g.R.preset] || 1; this.mix = {}; }
  get T() { return this.g.people.time; }
  get h() { return this.g.sky.hours; }
  get day() { return this.g.life?.day ?? 4; }
  /** the programme of a house today */
  today(e) { const d = this.day; if (e.prog?.d !== d) e.prog = { d, L:HOURS[e.kind] ? today(e.kind, e.id, d, e.u?.inst, (p => p ? p.w*p.d : 0)(this.Q.plan.of(e))) : [] }; return e.prog.L; }
  now(e) { return current(this.today(e), this.h); }
  /** what is on in a room just now (Event), or null */
  of(R) { return this.ev.find(E => E.e === R.e && !E.over) || null; }
  /** does a house open its door because of what is on? also a little longer than that */
  open(e, day = this.day, h = this.h) { const L = day === this.day ? this.today(e) : HOURS[e.kind] ? today(e.kind, e.id, day, e.u?.inst, e.plan ? e.plan.w*e.plan.d : 0) : []; return L.some(q => h >= q.from-BEFORE && h < q.to+.3); }
  /** for the board beside the door: ['18:00  Hebrew for beginners', ...], what is still to come first */
  board(e) { const L = this.today(e).filter(q => q.key !== 'show'); return L.slice(Math.max(0, Math.min(L.length-5, L.findIndex(q => q.to > this.h)))).slice(0, 5).map(q => `${clock(q.from)}  ${EVENTS[q.key].he}`); }
  begin(e, q) { const E = new Event(this, e, q); this.ev.push(E); return E; }
  pick(kind, old) { const M = this.mix[kind] ||= { ...MIX.street, ...(WHO[kind] || {}) }; let a = null; for (let i = 0; i < 9; i++) { a = this.g.people.pick(M); if (!a || !/^(police|medical|construction|delivery|sports)/.test(a.id) && (old === undefined || !!a.tags?.includes?.('older') === old)) return a; } return a; }
  /** the tie of the row when it fits these people */
  tie(m, t) { const K = this.g.companies, D = TIES[t]; return D && (!K.fits || K.fits(D, m)) ? t : null; }
  /** metres from a door to the nearest pavement one walks on */
  gap(d) { const G = this.g.graph; let b = 1e9; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const n of G.pcell.get(G.key(d.x+i*32, d.z+j*32)) || []) for (const e of G.pn[n].e) { const a = G.pn[n], c = G.pn[e.to], ux = c.x-a.x, uz = c.z-a.z, t = clamp(((d.x-a.x)*ux+(d.z-a.z)*uz)/(ux*ux+uz*uz || 1), 0, 1); b = Math.min(b, Math.hypot(d.x-a.x-ux*t, d.z-a.z-uz*t)); } return Math.max(2.5, b); }
  /** a stretch of pavement that nobody looks at, about as far from the door (W = flow to it) as one walks in t seconds with v m/s: { E, s } */
  corner(W, t, v) {
    if (t*v > 92) return null; const g = this.g, P = g.graph.pn, L = [], want = Math.max(20, t*v); for (const [n, r] of W.D) { const m = W.N.get(n), e = r > 18 && r < 104 && P[n].e.find(e => e.to === m); if (e && !e.t) L.push([Math.abs(r-want)+Math.random()*9, n, e]); } L.sort((a, b) => a[0]-b[0]);
    for (let k = 0; k < 9 && k < L.length; k++) { const [, n, e] = L[k], E = g.people.edge(n, e.to, e), s = Math.min(E.len-.2, 1+Math.random()*3); if (E.len > 1.5 && this.unseen(E.x+E.dx*s, E.z+E.dz*s)) return { E, s }; } return null;
  }
  /** does the player look into the room of this happening just now? */
  sees(E) { const g = this.g; return !!E.R && (this.Q.at === E.R || dist2(g.player.x, g.player.z, E.d.x, E.d.z) < 400 && !this.unseen(E.d.x+E.d.nx, E.d.z+E.d.nz)); }
  /** does the player see somebody who stands there? */
  unseen(x, z) { const g = this.g, c = g.R.cam, o = c.position, dx = x-o.x, dz = z-o.z, d = Math.hypot(dx, dz); if (d < 13) return false; if (d > 120) return true; const m = c.matrixWorld.elements; if ((-dx*m[8]-dz*m[10])/d < .3*Math.hypot(m[8], m[10])) return true; const dy = g.city.T(x, z)+1.5-o.y, D = Math.hypot(d, dy); return g.phys.cast(o.x, o.y, o.z, dx/D, dy/D, dz/D, D-1, GR.cam) < D-1.5; }
  /** they stand beside the door and talk about it, then they walk on together */
  gather(L, { d, tie, talk, q, a0 }) {
    const K = this.g.companies; L = L.filter(p => !p.gone && p.alive && !p.co && !p.own && !p.brain); if (!K || L.length < 2) return; const C = K.make(L, this.tie(L, tie), { state:'stand', at:[L[0].x, L[0].z] }), T = this.T, th = talk && any(talk.filter(k => !(this.told?.[k] > T))); if (th) (this.told ||= {})[th] = T+260; /* one of the groups tells it, the others have their own subjects */ if (q ||= this.aside(d, 16)) { C.round(q[0], q[1], 16+Math.random()*16); if (a0 !== undefined) C.a0 = a0; } else C.walkOn(); if (th) { C.conv = { on:false, G:[], i:0, facts:new Set(), mood:.25, phase:'rest', cast:null, th:null, last:null, end:0, left:0, next:th }; C.t_ = this.T+1.5; C.tell = true; C.tellT = this.T+60; }
  }
  /** a free place beside a door where nobody is in the way, kept for t seconds */
  aside(d, t) { this.stood = (this.stood || []).filter(s => s[2] > this.T); const S = this.g.scenes?.stage; for (const f of [1.8, 2.6, 1.3, 3.4]) for (const s of Math.random() < .5 ? [2.3, -2.3, 3.6, -3.6, 5, -5] : [-2.3, 2.3, -3.6, 3.6, -5, 5]) { const x = d.x+d.nx*f+d.nz*s, z = d.z+d.nz*f-d.nx*s; if (this.stood?.some(q => q[2] > this.T && dist2(q[0], q[1], x, z) < 4.4) || S && !S.free(x, z, .9)) continue; this.stood.push([x, z, this.T+t]); return [x, z]; } return null; }
  /** two guests of a house leave together and talk about it outside */
  pair(H, p) { const A = AFTER[H.R.kind]; if (!A || p.pairOf || p.ev || p.job || Math.random() > .65) return; const q = H.list.find(q => q !== p && !q.job && !q.ev && !q.pairOf && !q.inn && q.state === 'stay' && q.at); if (!q) return; q.until = Math.min(q.until, this.T+1); q.todo = 0; q.paid = true; const h = this.h; new By(this, [p, q], this.about(H.R)); }
  about(R) { const h = this.h, A = AFTER[R.kind]?.find(q => h >= q[0] && h < q[1]); return { d:{ x:R.door.x, z:R.door.z, nx:R.p.nx, nz:R.p.nz }, tie:null, talk:A ? A[2] : null }; }
  /** a whole company goes in as guests and comes out together */
  party(H, m, tie) { new By(this, m, { ...this.about(H.R), tie }); }
  update(dt) {
    for (const E of this.ev) if (E.D.turn) E.frame(dt); if ((this.t -= dt) > 0) return; this.t = .3; const P = this.g.player, h = this.h, T = this.T;
    if ((this.far -= .3) <= 0) { this.far = 1.5; this.Q.plan.near(P.x, P.z, 78, e => { if (!HOURS[e.kind] || e.bad || this.ev.some(E => E.e === e && !E.over) || !this.Q.plan.of(e)) return; const q = this.now(e); if (q) this.begin(e, q); }); }
    for (let i = this.ev.length-1; i >= 0; i--) { const E = this.ev[i]; let on = dist2(P.x, P.z, E.d.x, E.d.z) < 118*118; if (!on) E.drop(); else on = E.tick(h); if (!on) this.ev.splice(this.ev.indexOf(E), 1); } for (let i = this.by.length-1; i >= 0; i--) if (this.by[i].tick(T)) this.by.splice(i, 1);
  }
}
