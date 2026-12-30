// The faces everybody knows from a Saturday evening on Kaplan (data/figures.js): looks for a free spot for each of them, puts up what they brought along, gives them their habits and a name,
// and lets the player join in. They stand in the same tables as everybody else (crowd.js), so they arrive, march and go home with the street; `hab` holds what only they do.
import { THREE } from '../render/shared.js';
import { dist2, clamp } from '../core/util.js';
import { FIGURES, HABIT } from '../../data/figures.js';
import { LINES } from '../../data/dialogue/protest.js';
import { PLACE, FLAGS, BANDS } from '../../data/rally.js';
import { lookFor, covered, HAIR } from '../actors/looks.js';
import { Car } from '../actors/cars.js';
import { gear } from '../life/gear.js';
import { FS } from './far.js';
import { AT } from './flow.js';
import { MV } from './moves.js';
/** what one bumps into: half width, height, depth */
const SOLID = { table_round:[.27,.35,.27], crate:[.19,.13,.17], loudbox:[.61,1.06,.36], pram:[.22,.5,.44] };
const rnd = Math.random, UP = new THREE.Vector3(0, 1, 0), V = new THREE.Vector3(), W = [.93,.91,.85], K = [.05,.05,.055], METAL = [.62,.63,.66], SEEK = [0]; for (let i = 2; i < 62; i += 2) SEEK.push(i, -i);
/** things nobody else on the map has, from simple parts; metres, +y up, +z to the front */
const OWN = {
  accordion(p) { const R = [.50,.05,.07]; for (const s of [-1, 1]) { p.box(s*.125, 0, 0, .075, .33, .17, R); p.box(s*.125, 0, .087, .05, .26, .004, [.80,.70,.42], 3); } for (let i = 0; i < 9; i++) p.box(-.080+i*.02, 0, 0, .012, i&1 ? .315 : .285, i&1 ? .160 : .136, i&1 ? K : [.62,.10,.12]); p.box(-.172, 0, .045, .02, .30, .06, W); for (let i = 0; i < 11; i++) if (i%4 !== 2) p.box(-.183, -.135+i*.027, .036, .008, .013, .036, K); for (let i = 0; i < 5; i++) for (let j = 0; j < 3; j++) p.dome(.165, -.10+i*.05, -.03+j*.035, .006, .009, .009, 0, 3.14, W, 0, 5, 3); for (const s of [-1, 1]) p.tube([s*.10,.16,-.07], [s*.13,.44,-.32], .012, .012, K, 0, 5, false); },
  /** the guitar while it is played: the body in front of the belly, the neck to the left hand */
  guitar_play(p) { const T = [.80,.56,.28], D = [.32,.17,.08], a = .30, c = Math.cos(a), s = Math.sin(a), at = (l, w, z) => [-.10+l*c-w*s, -.21+l*s+w*c, .235+z]; for (const [l, r] of [[-.13,.19],[.09,.145]]) { p.tube(at(l, 0, -.045), at(l, 0, .045), r, r, D, 0, 18, false); p.tube(at(l, 0, .044), at(l, 0, .046), r, r, T, 0, 18); p.tube(at(l, 0, -.044), at(l, 0, -.046), r, r, D, 0, 18); } p.tube(at(.03, 0, .046), at(.03, 0, .0475), .045, .045, K, 0, 12); p.tube(at(.10, 0, .052), at(.60, 0, .052), .026, .022, D, 0, 6); p.tube(at(.60, 0, .052), at(.75, 0, .035), .036, .030, D, 0, 5); p.tube(at(-.20, 0, .055), at(-.20, 0, .060), .035, .035, K, 0, 6); for (let i = -1; i < 2; i++) p.tube(at(-.20, i*.011, .064), at(.62, i*.009, .076), .0012, .0012, W, 3, 3, false); p.tube(at(-.31, 0, 0), [.02,.18,-.20], .012, .012, K, 0, 4, false); },
  pram(p) { const C = [.12,.17,.30], F = [.80,.81,.84]; p.dome(0, .64, .04, .21, .23, .35, 1.57, 3.14, C, 0, 14, 5); p.dome(0, .64, -.08, .215, .27, .24, 0, 1.57, C, 0, 14, 4); p.box(0, .635, .06, .36, .02, .56, C); for (const [x, z, h] of [[-.08,.10,.10],[.09,.12,.07],[0,.24,.08],[.05,.0,.12]]) p.box(x, .645+h/2, z, .15, h, .11, F, 3); for (const x of [-1, 1]) { for (const z of [-.27, .30]) { p.tube([x*.225,.12,z], [x*.255,.12,z], .12, .12, K, 0, 14); p.tube([x*.222,.12,z], [x*.258,.12,z], .05, .05, METAL, 3, 8); p.tube([x*.21,.12,z], [x*.19,.46,-z*.35], .011, .011, METAL, 3, 5, false); } p.tube([x*.19,.52,-.22], [x*.19,1.0,-.52], .012, .012, METAL, 3, 5, false); } p.tube([-.20,1.0,-.52], [.20,1.0,-.52], .018, .018, K, 0, 6); },
  chessboard(p) { p.box(0, .01, 0, .41, .02, .41, [.30,.17,.09]); p.box(0, .0205, 0, .36, .001, .36, [.88,.80,.62]); for (let i = 0; i < 64; i++) if ((i%8+(i>>3))&1) p.box(-.1575+i%8*.045, .0212, -.1575+(i>>3)*.045, .045, .001, .045, [.24,.13,.07]); const M = [[0,0,1],[2,0,0],[6,0,1],[1,1,0],[5,1,0],[7,1,0],[3,2,0],[4,3,0],[6,3,0],[3,4,0],[5,4,0],[0,5,0],[2,6,0],[6,6,0],[1,7,1],[4,7,1],[7,7,0]]; M.forEach(([x, z, big], i) => { const X = -.1575+x*.045, Z = -.1575+z*.045, c = i < 8 ? [.10,.08,.07] : [.93,.89,.78], h = big ? .062 : .036; p.tube([X,.021,Z], [X,.021+h,Z], .013, .006, c, 0, 7, false); p.dome(X, .021+h+.005, Z, .010, .010, .010, 0, 3.14, c, 0, 7, 4); }); },
  /** louder than the van it came in */
  loudbox(p) { const B = [.045,.045,.05], C = [.13,.13,.14]; for (const [y, h, L] of [[.55, 1.08, [[-.29,.0,.24],[.29,.0,.24]]], [1.62, 1.02, [[-.30,-.22,.21],[.30,-.22,.21],[0,.28,.12],[-.36,.30,.09],[.36,.30,.09]]]]) { p.box(0, y, 0, 1.22, h, .70, B); for (const [x, v, r] of L) { p.tube([x,y+v,.352], [x,y+v,.362], r, r, METAL, 3, 18); p.tube([x,y+v,.358], [x,y+v,.366], r*.92, r*.92, C, 0, 18); p.dome(x, y+v, .362, r*.32, r*.32, .04, 0, 3.14, B, 0, 10, 5); } } p.box(0, 1.09, .36, .5, .05, .004, [.90,.72,.12], 3); },
};
export class Cast {
  constructor(r) { this.r = r; this.g = r.g; this.L = []; this.all = []; this.hab = new Map(); this.cols = []; this.lost = []; }
  // ------------------------------------------------------------------ building up
  /** before the crowd is placed: a free spot for everybody, which stays free. keep = boxes [x, z, half width, half depth, turn] that are taken already; the own ones are added */
  plan(year, keep) {
    this.clear(); const C = this.r.crowd, S = PLACE.stage, hit = (x, z, hx, hz, f) => { const c = Math.cos(f), s = Math.sin(f), nx = Math.ceil(hx/.45), nz = Math.ceil(hz/.45); for (let i = -nx; i <= nx; i++) for (let j = -nz; j <= nz; j++) { const u = i/nx*hx, v = j/nz*hz, X = x-u*c+v*s, Z = z+u*s+v*c; if (!C.free(X, Z)) return true; for (const k of keep) { const dx = X-k[0], dz = Z-k[1], co = Math.cos(k[4] || 0), si = Math.sin(k[4] || 0); if (Math.abs(dx*co-dz*si) < k[2]+.15 && Math.abs(dx*si+dz*co) < k[3]+.15) return true; } } const m = 3+Math.max(hx, hz); return BANDS.some(([d, q]) => dist2(S.x+d, q, x, z) < m*m); };
    const find = (x, z, hx, hz, f, far = 30) => { for (const dx of SEEK) if (Math.abs(dx) <= far) for (const dz of [0,.5,-.5,1,-1,1.5,-1.5]) if (!hit(x+dx, z+dz, hx, hz, f)) return [x+dx, z+dz, f]; return null; };
    for (const d of FIGURES[year] || []) { const [m, z, f] = d.at; let hx, hz, q = null, k = 1; for (; k > .72 && !q; k -= .09) { hx = d.at[3]*k; hz = d.at[4]*k; q = find(S.x-m, z, hx, hz, f, d.who.length > 6 ? 60 : 30); } k += .09; if (!q) { this.lost.push(d.id); continue; } keep.push([q[0], q[1], hx, hz, f]); const F = { d, x:q[0], z:q[1], f, y:0, s:d.who.length > 6 ? k : 1, /* a big family stands closer together where there is less room */ ids:[], way:[q], k:0, t:8+rnd()*14, up:false, put:null, A:0, ts:0, next:0, act:null }; if (d.roam) for (const o of [16, -15, 31]) { const w = find(S.x-m+o, z, hx, hz, f); if (w && F.way.every(e => Math.abs(e[0]-w[0]) > 8)) { F.way.push(w); keep.push([w[0], w[1], hx, hz, f]); } } this.L.push(F); }
  }
  /** m0 f2 … = any man up to 25, any woman from 55 on; otherwise the first of these figures that is loaded -> [figure, age] */
  av(names, r) { const C = this.r.crowd; for (const n of names.split(' ')) { const q = /^([mf])([012])$/.exec(n); if (!q) { let k = 1, b = 0; const a = this.g.bodies.av[n]; if (!a?.slots || !C.at.layer.has(n)) continue; C.looks.forEach(([L], i) => { const w = L.find(e => e[0] === a)?.[1] || 0; if (w > b) { b = w; k = i; } }); return [a, k]; } const k = +q[2], L = C.looks[k][0].filter(e => e[0].sex === q[1]); let t = r()*L.reduce((s, e) => s+e[1], 0); for (const e of L) if ((t -= e[1]) <= 0) return [e[0], k]; } return [C.pick(r()), C.age]; }
  /** after everybody else has a place, before begin(): these people join the tables, each figure as a group of its own */
  settle(r) {
    const C = this.r.crowd, lib = this.g.bodies.lib; C.hab = this.hab; this.all.length = 0; this.hab.clear();
    for (const F of this.L) {
      const d = F.d, c = Math.cos(F.f), s = Math.sin(F.f), G = C.sets.length, first = C.n;
      for (const [who, u0, v0, turn, hab, things, o1] of d.who) { const o = o1 || {};
        const u = u0*F.s, v = v0*F.s;
        const [av, age] = this.av(who, r), h = HABIT[hab], base = MV[h.base], x = F.x-u*c+v*s, z = F.z+u*s+v*c, own = o.shirt || o.tint, k = .93+r()*.14, tint = !av.tintable ? null : own ? own.map(q => clamp(q*k, 0, 255)) : own === undefined ? C.cloth(av, true) : null, y = C.level(x, z);
        const kip = o.kip && !covered(av) ? o.kip === true ? 1+Math.floor(r()*5) : o.kip : 0, a = C.add(av, x, z, F.f-turn, { role:base+1, zone:3, camp:0, seed:r(), y:o.y ? y+o.y : undefined, size:((av.sex === 'f' ? .92 : .925)+(r()+r())*.066-(age === 2 ? .018 : 0))*(o.size || 1), tone:.84+r()*.3, girth:o.girth ?? (age === 2 ? .006+r()*r()*.036 : age ? r()*r()*.026-.004 : r()*r()*.012-.005), tint, ...lookFor(this.g.bodies, av, age, r, { ...o.look, hair:o.hair && HAIR[o.hair], hat:kip > 6 }), age, kip }); if (a < 0) return;
        const on = [...(things || []), ...(C.carries(base+1) || [])], L = (h.L || []).map(([n, t, hold]) => { const q = lib.get(n, av.sex); return q && { c:q, span:1, secs:Math.max(1, Math.round(t/q.dur))*q.dur, t0:0, wear:[...on, ...(hold || [])] }; }).filter(Boolean), H = { a, F, base, L, i:L.length > 1 && !d.spin ? Math.floor(r()*L.length) : 0, till:L.length > 1 && !d.spin ? r()*7 : 1e9, on, u, v, turn, say:o.mute ? null : d.say, o, spin:false };
        if (o.flag !== undefined) { const cell = typeof o.flag === 'string' ? FLAGS[o.flag] : o.flag, w = 1.15+r()*.3, hh = w*(cell === FLAGS.IL ? .727 : .66); C.carry(a, { kind:0, cell, w, h:hh, pole:hh+1.15+r()*.4 }); } else if (o.board) C.carry(a, { sign:true, kind:1, cell:o.board, w:1.02, h:.72, pole:.66 });
        F.ids.push(a); C.fig[a] = 1; C.grp[a] = G; C.folk.used[a] = 1; C.busy[a] = 12; /* a van that settles on its springs is no reason to run */ this.hab.set(a, H); this.all.push(H);
      }
      if (d.spin) for (let i = 0; i < d.spin.n; i++) this.all[this.all.length-F.ids.length+i].spin = true; C.sets.push({ n:F.ids.length, a:first, big:F.ids.length > 6, rel:0, shirt:-1, flags:0 });
    }
  }
  /** the evening begins: tables, chairs, pots, the van. Everybody who can be asked for something gets the entry for the wheel */
  begin() {
    const g = this.g, C = this.r.crowd; for (const F of this.L) { F.y = C.level(F.x, F.z); const A = F.d.act; if (A) F.act = [{ id:'cast_'+F.d.id, he:A.he, en:A.en, best:A.best ?? 82, kind:'talk', k:.15, if:() => C.t > F.next, run:(L, t) => this.join(F, A, L, t) }]; if (F.d.car) this.park(F); }
  }
  park(F) { const g = this.g, [type, u, v, turn] = F.d.car, c = Math.cos(F.f), s = Math.sin(F.f); if (!g.look?.has(type) || !g.cars) return; const q = new Car(type, { x:F.x-u*c+v*s, z:F.z+u*s+v*c, yaw:F.f-turn, c1:[.90,.90,.87], dirt:.22 }); g.cars.ground(q); g.cars.loose.push(q); this.r.edge.cars.push(q); }
  /** where the things of a figure stand: the pack knows how each of them rests on the ground (rest = turn and height of the grip) */
  lay(F) {
    const T = this.g.things, C = this.r.crowd, c = Math.cos(F.f), s = Math.sin(F.f); if (!T.items) return; gear(T, OWN); F.put = [];
    for (const [n, u0, v0, turn, h, k = 1] of F.d.set || []) { const it = T.items[n], u = u0*F.s, v = v0*F.s; if (!it) continue; const yaw = F.f-turn, q = new THREE.Quaternion().setFromAxisAngle(UP, yaw), w = it.rest, b = it.box; let x = F.x-u*c+v*s, z = F.z+u*s+v*c, y = C.level(x, z)+h; const B = SOLID[n]; if (B && h < .1) this.cols.push(this.g.phys.box(x, y+B[1], z, B[0], B[1], B[2], yaw)); if (w) { q.multiply(new THREE.Quaternion(w[0], w[1], w[2], w[3])); V.set((b[0]+b[3])/2, (b[1]+b[4])/2, (b[2]+b[5])/2).applyQuaternion(q); x -= V.x*k; z -= V.z*k; y += w[4]*k; } else y -= b[1]*k; F.put.push({ n, x, y, z, q, k }); }
  }
  clear() { for (const c of this.cols) this.g.phys.w.removeCollider(c, false); this.cols.length = this.L.length = this.all.length = this.lost.length = 0; this.hab.clear(); }
  // ------------------------------------------------------------------ people
  /** somebody of them comes within reach of the player: a name, a part for the written lines, something to do together */
  meet(p, a) {
    const H = this.hab.get(a); if (!H) return; const d = H.F.d; p.fig = d.id; if (d.trouble) p.temper = Math.max(p.temper || 0, H.o.mood || .5); if (H.o.mute) return; const q = (LINES[d.say] || []).find(l => (!l[3]?.sex || l[3].sex === p.sex) && (!l[3]?.age || (l[3].age === 'old') === (this.r.crowd.old[a] === 2)) && l[3]?.who); if (q) p.role = q[3].who[0]; p.life = { name:d.name, tags:'figure', acts:H.F.act || [] };
  }
  /** the player joins in: a motion, something in the hand, an answer */
  join(F, A, L, t) {
    const g = this.g, C = this.r.crowd, p = t.o; F.next = C.t+(A.hp || A.give ? 45 : 12); if (A.me) L.move('player', A.me, { s:/hora/.test(A.me) ? 7 : undefined }); g.after(A.me ? .9 : .35, () => { if (p.gone) return; if (!L.say(p, A.re)) for (const q of C.full) if (q !== p && q.fig === F.d.id && L.say(q, A.re)) break; }); if (A.give) { g.after(1.1, () => { const w = L.thing(A.give); if (w && !p.gone) { L.move(p, 'give', { arms:1 }); L.hands.take(L.me, w); } }); } if (A.hp) g.player.health = Math.min(100, g.player.health+A.hp);
    if (A.cool) F.calm = true; if (A.go) { F.k = F.way.reduce((b, q, i) => q[0] > F.way[b][0] ? i : b, 0); this.stroll(F); F.t = 40; } L.like(p, .22); L.event('talk', p.x, p.z, { who:'player', to:p, k:.12, r:6, tags:'figure' }); return 1.4;
  }
  /** at the march: false = stays in the street. Whoever goes along leaves chair, pot and circle behind and is one of many */
  goes(a) { const H = this.hab.get(a), C = this.r.crowd; if (!H) return true; if (H.F.d.stay) return false; H.F.t = 1e9; if (H.base === MV.seat || H.F.d.spin || H.F.d.set && H.base !== MV.flag) { C.fig[a] = 0; H.L = []; H.spin = false; if (C.role[a] === H.base+1) C.role[a] = 0; } return true; }
  /** the next of the places of somebody who walks about; Dr. Ruth stops where a sign is */
  stroll(F) {
    const C = this.r.crowd, [x, z, f] = F.way[F.k]; F.x = x; F.z = z; for (const a of F.ids) { const H = this.hab.get(a), c = Math.cos(f), s = Math.sin(f); if (!H || C.st[a] !== AT) continue; let w = f-H.turn; if (F.d.roam === 'signs') { const Q = C.QC, n = C.find(x, z, 6, Q); let b = 1e9; for (let i = 0; i < n; i++) { const q = Q.i[i]; if (C.role[q] === MV.sign+1 && Q.d[i] < b) { b = Q.d[i]; w = Math.atan2(C.px(q)-x, C.pz(q)-z); } } } C.seat(a, x-H.u*c+H.v*s, z+H.u*s+H.v*c, w, H.base+1); C.flow.slow[a] = .82; C.flow.home(a); }
  }
  /** a ring of dancers turns to the left as long as nobody speaks: every quarter of a second each of them gets a new direction along the circle */
  turn(F, dt) {
    const C = this.r.crowd, S = F.d.spin, on = !/line|answer|stop/.test(this.r.act) && C.fear < .3 && /stage|arrive/.test(this.r.phase), w = on ? S.v/S.r : 0; F.A += (F.w || 0)*dt; if ((F.ts -= dt) > 0 && w === F.w) return; F.ts = .25; F.w = w; const c = Math.cos(F.f), s = Math.sin(F.f);
    for (let i = 0; i < S.n; i++) { const a = F.ids[i], H = this.hab.get(a), q = i*6.2832/S.n+F.A, u = Math.sin(q)*S.r, v = Math.cos(q)*S.r, X = F.x-u*c+v*s, Z = F.z+u*s+v*c; if (C.st[a] !== AT || !H.spin) continue; const j = on ? 0 : 1; if (H.i !== j) { H.i = j; H.L[j].t0 = C.t; } C.hx[a] = X; C.hz[a] = Z; C.hw[a] = F.f-q-Math.PI; C.steer(a, X, Z, (-v*c-u*s)*w, (v*s-u*c)*w, H.base+1, C.hw[a]); }
  }
  // ------------------------------------------------------------------ one frame
  update(dt) {
    const g = this.g, C = this.r.crowd, t = C.t, T = g.people.time, P = g.player.pos, cam = g.R.cam.position, live = /stage|arrive/.test(this.r.phase);
    for (let i = 0; i < this.all.length; i++) { const H = this.all[i], n = H.L.length, y = H.F.d.sync; if (n < 2) continue; if (y) { const k = Math.floor((t+(i%7)*.07)/y)%n; if (k !== H.i) { H.i = k; H.L[k].t0 = t; } continue; } /* a class: everybody the same, a moment apart */ if (t < H.till || H.spin) continue; let k = Math.floor(rnd()*n); if (k === H.i) k = (k+1)%n; H.i = k; const q = H.L[k]; q.t0 = t; H.till = t+q.secs; }
    for (const F of this.L) if (F.d.spin && dist2(F.x, F.z, cam.x, cam.z) < 140*140) this.turn(F, dt); else if (F.way.length > 1 && live && (F.t -= dt) <= 0) { F.t = 15+rnd()*18; if (C.fear < .3) { F.k = (F.k+1+Math.floor(rnd()*(F.way.length-1)))%F.way.length; this.stroll(F); } }
    if ((this.tt = (this.tt || 0)-dt) > 0) return; this.tt = .5; for (const F of this.L) { let n = 0; for (const a of F.ids) if (C.st[a] === AT && Math.abs(C.hx[a]-F.x)+Math.abs(C.hz[a]-F.z) < 14) n++; if (n || F.d.alone && live) F.up = true; else if (F.up && !this.r.course.seen(F.x, F.z)) F.up = false; }
    // whoever stands next to one of them hears him first
    if (!g.started || C.chat > T || C.fear > .3) return; let b = null, bd = 5.5*5.5; for (const p of C.full) { if (!p.fig || p.gone || p.say > T || !this.hab.get(p.crowd)?.say) continue; const d = dist2(p.x, p.z, P.x, P.z); if (d < bd && rnd() < .6) { bd = d; b = p; } } if (b && b.bark(this.hab.get(b.crowd).say)) C.chat = T+4.5+rnd()*5;
  }
  /** things on the ground, drawn between the figures of this frame */
  draw() { const T = this.g.things, c = this.g.R.cam.position; if (!T?.items) return; for (const F of this.L) { if (!F.up || !F.d.set || dist2(F.x, F.z, c.x, c.z) > 90*90) continue; if (!F.put) this.lay(F); for (const q of F.put || []) T.put(q.n, q.x, q.y, q.z, q.q, q.k); } }
}
