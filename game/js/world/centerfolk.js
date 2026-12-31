// The visitors of Dizengoff Center: how many are where, and what they do there. They are spread over all floors in both directions, look into windows, lean on the parapets, wait at the lifts,
// sit, ride the moving stairs, go into the shops and come out with a bag; alone, in pairs and in groups of three and four. Each house stays a Place of world/inside.js (posts, seats, ways, moving stairs),
// only its walker, plan, arrive, pick and cap are replaced here. Nobody has to appear before one's eyes: the painted front of a shop hides whoever stands behind it. docs/CENTER.md
import { dist2 } from '../core/util.js';
import { GR } from '../phys/world.js';
import { gapOf } from './center.js';
/** guests on a metre of gallery at the busiest hour, the most in one house, how far from the player they are there, different figures at the same time (each costs draw calls) */
const THICK = .44, MOST = { low:150, medium:200, high:250, ultra:320 }, REACH = { low:50, medium:64, high:80, ultra:96 }, CAST = { low:13, medium:18, high:26, ultra:36 }, SIZE = 10, FLOOR = [.85, 1, .95, .9];
const any = L => L[Math.floor(Math.random()*L.length)], rnd = (a, b) => a+Math.random()*(b-a), BAGS = [[.92,.90,.86],[.10,.10,.12],[.72,.12,.12],[.12,.30,.52],[.86,.62,.18],[.55,.70,.62],[.86,.52,.62]];
const POSE = { win:['peer_in','idle_look_around','think','arms_crossed','stand_hip','phone_text','idle_pockets'], rail:['lean_rail','lean_rail','lean_rail','phone_text','look_up'], lift:['idle_waiting','look_watch','phone_text','look_up','idle_pockets'], with:['listen','talk_relaxed','talk_neutral_1','laugh_low','listen_2','phone_text','idle_look_around','talk_neutral_3','stand_hip'] }, STAY = { win:[9, 34], rail:[22, 80], lift:[14, 45] };
export class Folk {
  constructor(c) {
    this.c = c; this.g = c.g; this.cast = []; this.H = []; this.t = 0; for (const b of ['A', 'B']) { const q = c.place[b]; if (q) this.H.push(this.house(q, b)); }
  }
  /** cells of ten metres on every floor, with their windows, parapets, lifts and shop doors */
  house(q, b) {
    const L = q.L, N = q.net, K = new Map(), h = { q, b, K, L:[], sum:0 }, key = (x, y, z) => (Math.floor((y-L.h+6.4)/2.3)*512+Math.floor((x-L.x)/SIZE)+256)*512+Math.floor((z-L.z)/SIZE)+256; h.key = key;
    const into = (k, s) => { const n = N.near(s.x, s.y, s.z, 1); if (n < 0) return; const p = N.P[n], C = K.get(key(p[0], p[1], p[2])); if (!C) return; s.k = k; s.n = n; s.c = C; C[k].push(s); }, floor = y => { const v = y-L.h+.4; let f = 0; q.C.levels.forEach((l, i) => { if (v > l) f = i; }); return f; };
    N.P.forEach((p, i) => { if (!this.g.landmarks.zone(p[0], p[1]+1, p[2])?.indoor || p[1]-L.h > 11.5) return; const k = key(p[0], p[1], p[2]); let C = K.get(k); if (!C) { K.set(k, C = { x:0, y:0, z:0, len:0, q:[], n:0, f:floor(p[1]), win:[], rail:[], lift:[], door:[] }); h.L.push(C); } C.q.push(i); C.x += p[0]; C.y += p[1]; C.z += p[2]; for (const [, d, m] of N.A[i]) if (!m) C.len += Math.min(d, 4)/2; });
    for (const C of h.L) { const n = C.q.length; C.x /= n; C.y /= n; C.z /= n; C.want = Math.min(4.6, C.len*THICK*FLOOR[C.f]); }
    for (const u of this.c.C.units) { if (u.b !== b || u.street) continue; const s = Math.sin(u.yaw), k = Math.cos(u.yaw), at = (t, d) => ({ x:u.x+k*t+s*d, y:u.y+.1, z:u.z-s*t+k*d, yaw:u.yaw+Math.PI, u }), [gx, gw] = gapOf(u), half = u.W/2; into('door', at(gx, .9)); for (const [a, e] of [[-half, gx-gw], [gx+gw, half]]) if (e-a > .9) for (let i = 0, n = e-a > 3.2 ? 2 : 1; i < n; i++) into('win', at(a+(e-a)*(i+.5)/n, rnd(.85, 1.35))); }
    for (const r of L.meta.rails || []) into('rail', { x:r[0]+L.x, y:r[1]+L.h, z:r[2]+L.z, yaw:r[3] });
    for (const C of h.L) C.want *= C.rail.length || C.f === 0 && this.hall(b, C) ? 1.25 : .5;          // most of them where one sees them: round the halls
    for (const s of q.lifts) if (!s.he) for (const [t, d] of [[0, -.35], [.8, -.7], [-.8, -.6]]) into('lift', { x:s.x+Math.cos(s.yaw)*t+Math.sin(s.yaw)*d, y:s.y, z:s.z-Math.sin(s.yaw)*t+Math.cos(s.yaw)*d, yaw:s.yaw });
    Object.defineProperty(q, 'cap', { get:() => Math.round(Math.min((MOST[this.g.R.preset] || 200)*this.busy*(this.g.rally?.on ? .7 : 1), h.sum || 1e9)) });
    const plan = q.plan, arrive = q.arrive; q.pick = () => this.pick(); q.walker = (first, me) => this.walker(h, first, me); q.plan = p => p.job || p.state === 'flee' ? plan.call(q, p) : this.plan(h, p); q.arrive = p => this.arrive(h, p, arrive); return h;
  }
  hall(b, C) { return b === 'B' ? dist2(C.x, C.z, -1007, -289) < 34*34 : dist2(C.x, C.z, -1066, -272) < 40*40; }
  get busy() { return this.c.busy(); }
  /** few different figures at a time, one is exchanged now and then */
  pick() { const P = this.g.people, n = CAST[this.g.R.preset] || 16, new1 = () => { for (let i = 0; i < 14; i++) { const a = P.pick(); if (!a) return null; if (!/police|medical|construction|delivery|sports/.test(a.id) && !this.cast.includes(a)) return a; } return null; }; if (this.cast.length < n) { const a = new1(); if (a) { this.cast.push(a); return a; } } return this.cast.length ? any(this.cast) : P.pick(); }
  /** counts who is where; how many may be in each cell in reach of the player */
  count(h, me) {
    const R = REACH[this.g.R.preset] || 64, q = h.q, u = this.busy; for (const C of h.L) C.n = 0; for (const p of q.list) if (!p.job && !p.gone) { const C = h.K.get(h.key(p.x, p.y, p.z)) || p.cell; if (C) { C.n++; p.cell = C; } }
    let s = 0; h.near = h.L.filter(C => Math.hypot(C.x-me.x, C.z-me.z, (C.y-me.y)*1.2) < R); for (const C of h.near) s += C.want*u; h.sum = s; const k = s > 0 ? Math.min(1, q.cap*.94/s) : 0; for (const C of h.near) C.due = C.want*u*k;
  }
  /** the ground under a place, and whether one can walk there from the way */
  fit(h, s) { if (s.ok !== undefined) return s.ok; const q = h.q, ph = this.g.phys, a = q.net.P[s.n], d = ph.cast(s.x, a[1]+1.5, s.z, 0, -1, 0, 2.6, GR.static); if (d < 2.6) s.y = a[1]+1.5-d; return s.ok = d < 2.6 && Math.abs(s.y-a[1]) < .8 && q.free([a[0], Math.max(a[1], s.y), a[2]], [s.x, Math.max(a[1], s.y), s.z]); }
  free(h, L) { for (let i = 0; i < 5 && L.length; i++) { const s = any(L); if (!s.occ && this.fit(h, s) && !(s.u && s.k !== 'win' && (s.u.room || !this.c.opens(s.u.e || { m:s.u })))) return s; } return null; }
  dress(p, bag) { const u = Math.random(); if (bag || u < .32) p.wear = [['bag', Math.random() < .5 ? 'handL' : 'handR', null, any(BAGS)]]; else if (u < .44) p.hold(Math.random() < .6 ? 'phone_text' : 'phone_talk', 'arms'); else if (u < .54) p.wear = [['cup','handR']]; }
  /** friends beside and behind somebody */
  friends(h, p, n) { const S = Math.random() < .5 ? 1 : -1, at = [[S*.62, .08], [S*.05, .98], [S*.72, 1.02]]; for (let i = 0; i < n; i++) { const av = this.pick(); if (!av) return; const f = h.q.put(av, { state:'walk', isle:p.isle, lead:p, off:at[i][0], rear:at[i][1] }); f.x = p.x+Math.cos(p.yaw)*-f.off-Math.sin(p.yaw)*f.rear; f.z = p.z+Math.sin(p.yaw)*f.off-Math.cos(p.yaw)*f.rear; f.y = p.y; f.yaw = p.yaw; f.cell = p.cell; if (Math.random() < .35) f.wear = [['bag', f.off > 0 ? 'handL' : 'handR', null, any(BAGS)]]; } }
  walker(h, first, me) {
    const q = h.q, N = q.net; if (first && h.at !== this.g.time || !h.near) { h.at = this.g.time; if (first) this.riders(h, me); this.count(h, me); } let C = null, best = first ? .3 : .75; for (const c of h.near) { const d = (c.due-c.n)*(first ? 1 : rnd(.6, 1)); if (d > best) { best = d; C = c; } } if (!C) return false;
    const u = Math.random(), size = u < .55 ? 0 : u < .85 ? 1 : u < .95 ? 2 : 3, still = Math.random(), T = this.g.people.time; let s = null, k = null, from = null; if (first) { k = still < .30 ? 'win' : still < .46 ? 'rail' : still < .54 ? 'lift' : null; s = k && this.free(h, C[k]); if (!s) k = null; }
    let i = any(C.q), a = N.P[i]; if (!first) { from = this.free(h, C.door); if (!from) { for (let j = 0; j < 6 && q.seen(a[0], a[1], a[2]); j++) { i = any(C.q); a = N.P[i]; } if (q.seen(a[0], a[1], a[2])) return false; } }
    const av = this.pick(); if (!av) return false; const p = q.put(av, { state:'walk', isle:N.K[i], cell:C }); p.side = rnd(.3, 1.3); C.n += size+1; this.dress(p, from && Math.random() < .75);
    if (s) { p.x = s.x; p.y = s.y; p.z = s.z; p.yaw = s.yaw; s.occ = 1; p.at = s; this.stay(p, s, T, rnd(.1, 1)); } else if (from) { this.out(h, p, from); } else { const l = any(N.A[i]), b = l && !l[2] ? N.P[l[0]] : a, t = Math.random(); p.x = a[0]+(b[0]-a[0])*t+rnd(-.5, .5); p.y = a[1]+(b[1]-a[1])*t; p.z = a[2]+(b[2]-a[2])*t+rnd(-.5, .5); p.yaw = Math.random()*6.28; }
    if (size) this.friends(h, p, size); return true;
  }
  /** comes out of a shop: begins behind its painted front */
  out(h, p, s) { const u = s.u, k = Math.sin(u.yaw), c = Math.cos(u.yaw), a = [s.x-k*1.5, s.y, s.z-c*1.5]; p.x = s.x; p.y = s.y; p.z = s.z; p.yaw = u.yaw; if (!this.plan(h, p)) p.way = []; p.way.unshift(h.q.seg(a, [s.x, s.y, s.z])); p.x = a[0]; p.z = a[2]; p.v = .9; p.last = 'walk'; }
  stay(p, s, T, part = 1) { const [a, b] = STAY[s.k]; p.state = p.last = 'stay'; p.v = 0; p.until = T+rnd(a, b)*part; p.act(any(POSE[s.k]), { fade:.4 }); }
  /** the next thing somebody wants to do */
  plan(h, p) {
    const q = h.q, N = q.net, u = Math.random(), late = q.list.length > q.cap*1.1, to = (s, end = [s.x, s.y, s.z]) => { if (!q.route(p, s.n, end)) return false; p.goal = { k:s.k, s }; s.occ = (s.occ || 0)+1; p.at = s; return true; }; q.leave(p); p.goal = null; if (!h.near?.length) return false;
    const less = L => { let b = null, bw = -1e9; for (let i = 0; i < 4; i++) { const C = any(L), w = C.due-C.n+Math.random(); if (w > bw) { bw = w; b = C; } } return b; }, by = (k, r) => { const L = h.near.filter(C => C[k].length && Math.abs(C.y-p.y) < 3 && dist2(C.x, C.z, p.x, p.z) < r*r); for (let i = 0; i < 3 && L.length; i++) { const C = less(L), s = this.free(h, C[k]); if (s && Math.abs(s.y-p.y) < 2.6) return s; } return null; };
    if (u < (late ? .7 : .14)) { const s = by('door', 26); if (s) { const e = s.u, k = Math.sin(e.yaw), c = Math.cos(e.yaw); if (to(s)) { p.way.push(q.seg([s.x, s.y, s.z], [s.x-k*1.6, s.y, s.z-c*1.6])); p.goal.k = 'in'; return true; } } } else if (u < .42) { const s = by('win', 24); if (s && to(s)) return true; } else if (u < .57) { const s = by('rail', 24); if (s && to(s)) return true; } else if (u < .63) { const s = by('lift', 40); if (s && to(s)) return true; }
    else if (u < .70) { const L = q.seats.filter(s => !s.occ && Math.abs(s.y-p.y) < 1.5 && dist2(s.x, s.z, p.x, p.z) < 900 && s.y-q.L.h < 12), s = L.length && any(L); if (s) { const n = N.near(s.x, s.y, s.z, 1); if (n >= 0 && q.route(p, n, [s.x, p.y, s.z])) { p.goal = { k:'seat', s }; s.occ = 1; p.at = s; return true; } } }
    else if (u < .82) { const L = q.stairs.filter(t => { const [x, y, z] = this.foot(t); return Math.abs(y-p.y) < 1.6 && dist2(x, z, p.x, p.z) < 2500; }); if (L.length && this.ride(h, p, any(L))) return true; }
    // somewhere else, best where there are too few; some change the floor
    const up = u > .90; let b = -1, bw = -1e9; for (let i = 0; i < 12; i++) { const C = any(h.near), d = Math.hypot(C.x-p.x, C.z-p.z), dy = Math.abs(C.y-p.y); if (d < 7 || d > 58 || (up ? dy < 2.6 || dy > 6 : dy > 2.2)) continue; const w = (C.due-C.n)*1.2+Math.random()*2; if (w > bw) { bw = w; b = any(C.q); } } return b >= 0 && q.route(p, b);
  }
  /** where one steps on a moving stair, and where one leaves it */
  foot(t, end = false) { const e = t.up !== end, k = e ? -.9 : t.run+.9; return [t.x+t.dx*k, t.y+(e ? 0 : t.H), t.z+t.dz*k]; }
  ride(h, p, t) { const q = h.q, e = this.foot(t, true), n = q.net.near(e[0], e[1], e[2], 1); return n >= 0 && q.route(p, n); }
  /** some are on the moving stairs already when one comes */
  riders(h, me) { const q = h.q, u = this.busy; for (const t of q.stairs) { const f = this.foot(t), n = q.net.near(f[0], f[1], f[2], 1); if (n < 0 || Math.hypot(t.x-me.x, t.z-me.z) > 60) continue; for (let i = Math.round(rnd(1, 4)*u); i-- > 0;) { const av = this.pick(); if (!av) return; const a = q.net.P[n], p = q.put(av, { state:'walk', isle:q.net.K[n] }); p.x = a[0]; p.y = a[1]; p.z = a[2]; p.side = .2; this.dress(p); if (!this.ride(h, p, t)) { q.drop(p); break; } while (p.way.length > 1 && !p.way[0].st) p.way.shift(); const S = p.seg = p.way.shift(); p.last = 'walk'; if (!S.st) continue; const k = rnd(.08, .92)*t.run, m = t.up ? k : t.run-k; p.x = t.x+t.dx*m; p.z = t.z+t.dz*m; p.y = t.slope(m); p.yaw = Math.atan2(S.dx, S.dz); if (Math.random() < .4) { const b = this.pick(); if (b) { const o = q.put(b, { state:'walk', isle:p.isle, lead:p, off:.62*(Math.random() < .5 ? -1 : 1) }); o.x = p.x-S.dx*.84; o.z = p.z-S.dz*.84; o.y = p.y-Math.sign(S.dy)*.4; o.yaw = p.yaw; } } } } }
  arrive(h, p, old) {
    const G = p.goal, q = h.q; if (!G || !/^(win|rail|lift|in)$/.test(G.k)) { old.call(q, p); return; } p.goal = p.way = p.seg = null;
    if (G.k === 'in') { const F = q.list.filter(f => f.lead === p), s = G.s; if (s.u.room) { p.state = 'walk'; return; } for (const f of F) { f.lead = null; f.state = f.last = 'walk'; f.goal = { k:'in', s }; const k = Math.sin(s.u.yaw), c = Math.cos(s.u.yaw); f.seg = null; f.way = [q.seg([f.x, f.y, f.z], [s.x, s.y, s.z]), q.seg([s.x, s.y, s.z], [s.x-k*1.6, s.y, s.z-c*1.6])]; } q.drop(p); return; }
    p.y = G.s.y; this.stay(p, G.s, this.g.people.time);
  }
  update(dt, me) {
    if ((this.t -= dt) > 0) return; this.t = .5; for (const h of this.H) { if (!h.q.list.length && Math.hypot(h.q.L.x-me.x, h.q.L.z-me.z) > 150) continue; this.count(h, me);
      // whoever is with somebody who stands, talks with him
      for (const p of h.q.list) { if (p.lead) { const s = p.lead.state === 'stay' && p.v < .15; if (s && (!p.chat || Math.random() < .07)) { p.chat = 1; p.act(any(POSE.with), { fade:.4 }); } else if (!s && p.chat) { p.chat = 0; p.act(null); } } else if (p.chat) { p.chat = 0; p.act(null); } } }
  }
  /** for tests: who is in the house within r metres, by floor: [clockwise, the other way, standing, sitting], how many are with others, most people on an arc of 30 m */
  tell(x, y, z, r = 60) {
    const o = [0, 1, 2, 3].map(() => [0, 0, 0, 0]); let all = 0, pack = 0; for (const h of this.H) { const L = h.q.L, mid = h.b === 'A' ? [-1066, -272] : [-1007, -289]; for (const p of h.q.list) { if (p.gone) continue; const dx = p.x-x, dy = p.y+1.3-y, dz = p.z-z, d = Math.hypot(dx, dy, dz); if (d > r) continue; let f = 0; const v = p.y-L.h+.4; h.q.C.levels.forEach((l, i) => { if (v > l) f = i; }); all++; if (p.lead || h.q.list.some(w => w.lead === p)) pack++; const w = p.state === 'sit' ? 3 : p.v < .25 ? 2 : (p.x-mid[0])*Math.cos(p.yaw)-(p.z-mid[1])*Math.sin(p.yaw) > 0 ? 0 : 1; o[f][w]++; } } let arc = 0; for (const h of this.H) for (const p of h.q.list) { let n = 0; for (const w of h.q.list) if (Math.abs(w.y-p.y) < 2 && dist2(w.x, w.z, p.x, p.z) < 225) n++; arc = Math.max(arc, n); } return { all, pack, arc, floors:o };
  }
}
