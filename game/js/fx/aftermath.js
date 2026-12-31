// After something broke: the keeper comes out of the shop, somebody of the house comes down, people have a word about it; tape on the same day, boards or a rough patch after some days, then it is whole again.
// One short list per house and per quarter (this.D, saved in the browser) says what is broken; it is put back when the facade kit dresses the house again (dress). `update` looks once a second; nothing changes while the player looks on.
//   what is kept, lengths in cm: ['g', x,y,z, nx,nz (x100), level, bx,by, seed, day, state] pane | ['f', x,z, x0,x1, seed, day, state, how deep a car went in] shop front | ['t', side, t,y, stage, number of the material, hw,hh,lim, seed, day, state, numbers of a real opening (breach.js, pack)] wall | ['c', x,z,y, stage, nx,nz, seed, day, state] pillar | ['a', x,y,z, a, s, day] awning | ['v', x,z, u0,u1, dir, seed, day, state] fence
//   state: 0 as it broke, 1 boards or tape, 2 patched, 3 whole again (DAYS in data/materials.js)
import { store, t as tr } from '../core/i18n.js';
import { Buildings } from '../world/buildings.js';
import { clamp, dist2, hash } from '../core/util.js';
import { SAY, DAYS, MAT } from '../../data/materials.js';
import { FRONT } from '../world/rooms/plan.js';
import { MK, LAYER } from './marks.js';
const on = Buildings.on, R = Math.random, pick = a => a[Math.floor(R()*a.length)], cm = v => Math.round(v*100), MAXH = 60, MAXR = 40, NAMES = Object.keys(MAT), AWAY = 32*32, FAR = /[ftc]/;   // what one sees from far away does not wait for the facade kit
export class Aftermath {
  constructor(d) {
    const g = this.g = d.g; this.d = d; this.busy = new Map(); this.scenes = []; this.t = 1; const s = store.get('damage', null); this.D = new Map(s?.v === 2 ? s.h : []); this.day = s?.v === 2 ? s.day : 0; this.h = null; this.dirty = false; this.due = false; this.tick = 0; this.wait = []; g.on('damage', L => { this.dirty = true; this.seen(L); }); globalThis.addEventListener?.('pagehide', () => this.save());
  }
  // ------------------------------------------------------------------------------------------ people
  /** what belongs to people: the coroutines of combat/crash.js lead them (walk, line, wear, free) */
  get X() { return this.g.combat?.crash; }
  seen(L) {
    const g = this.g, B = L.B, P = g.player; if (!g.started || !this.X || L.k < .2 || !P || dist2(L.x, L.z, P.x, P.z) > 70*70) return; const key = L.shop ? 's'+L.shop.u.id : B ? 'h'+B.id : 'x'+Math.round(L.x/9)+'_'+Math.round(L.z/9), T = g.time; if (this.busy.get(key) > T || this.scenes.length > 3) return; this.busy.set(key, T+75); const Q = { folk:[], units:[], L, t:0 }, it = L.shop && this.open(L.shop) ? this.keeper(Q, L) : L.shop || !B || L.k < .3 ? null : this.resident(Q, L); if (it) this.run(Q, it); if (L.k > .3) this.run({ folk:[], units:[], L, t:0 }, this.word(L));
  }
  run(Q, it) { Q.it = it; Q.w = null; this.scenes.push(Q); }
  room(u) { return this.g.rooms?.list.find(R => R.up && R.unit === u.u) || null; }
  open(u) { const R = this.room(u); return R ? R.open && !!R.keeper?.alive : false; }
  tell(p, L) { const t = tr(pick(L)); this.g.combat.tell(p, t, true); return Math.min(4.5, 1.6+t.length*.05); }
  /** the keeper of a shop with a real room: out through the door, hands on the head, a word to whoever did it, telephone, back to work */
  *keeper(Q, L) {
    const g = this.g, X = this.X, Rm = this.room(L.shop), k = Rm?.keeper, H = Rm?.home; if (!k || !H) return; yield .7+R()*.9; if (!k.alive || k.rag || k.gone || k.own || k.foe) return; const mind = k.brain, post = k.post, way = Rm.walk([k.x, k.z], 'door'); if (!way) return; H.leave(k); X.cast(Q, k, 'keeper'); for (const q of way) { yield* X.walk(k, q[0], q[1], 2.3, .35); if (!X.ok(k)) return; }
    const s = ((k.x-L.x)*L.nz-(k.z-L.z)*L.nx) > 0 ? 1 : -1, x = L.x+L.nx*1.7+L.nz*s*.8, z = L.z+L.nz*1.7-L.nx*s*.8; yield* X.walk(k, x, z, 1.8, .4); if (!X.ok(k)) return; k.do.face = { x:L.x, z:L.z }; k.act('hands_up', { fade:.25 }); const car = L.kind === 'front' && L.by; yield this.tell(k, car ? SAY.car : SAY.shop); if (!X.ok(k)) return; k.act(null, { fade:.3 });
    const P = g.player, me = L.by === 'player' && Math.hypot(P.x-k.x, P.z-k.z) < 9; if (me) { k.do.face = P; k.gesture('argue', { mask:'upper' }); yield this.tell(k, SAY.shop); if (!X.ok(k)) return; } k.do.face = { x:L.x, z:L.z }; k.hold(R() < .5 ? 'film' : 'phone_talk', 'upper'); yield 6+R()*5; if (!X.ok(k)) return; k.hold(null); k.arms = null; this.d.clean(x, z, 1.6);
    const home = Rm.up ? Rm.walk('door', post ? [Rm.at(post.x, -post.z)[0], Rm.at(post.x, -post.z)[2]] : 'till') : null; if (home) for (const q of home) { yield* X.walk(k, q[0], q[1], 1.3, .35); if (!X.ok(k)) return; } X.free(k); if (!k.gone && Rm.up) { k.brain = mind; k.own = null; k.state = 'watch'; k.until = 0; H.post?.(k); }
  }
  /** somebody who lives there comes down to look at the wall */
  *resident(Q, L) {
    const g = this.g, X = this.X, B = L.B, W = B.quarter?.built?.ways; if (!W || !B.house && !B.home && B.com) return; yield 3+R()*4; let b = null, d = 30*30; for (let i = 0; i < W.length; i += 4) { const e = dist2(W[i], W[i+1], L.x, L.z); if (e < d && g.buildings.at(W[i]-W[i+2]*.6, W[i+1]-W[i+3]*.6) === B) { d = e; b = [W[i], W[i+1], W[i+2], W[i+3]]; } } if (!b) return; const av = g.people.pick(); if (!av) return;
    const p = g.people.add(av, { state:'watch' }); p.keep = true; p.x = b[0]+b[2]*.7; p.z = b[1]+b[3]*.7; p.yaw = Math.atan2(b[2], b[3]); p.y = g.phys.floor(p.x, p.z, g.city.T(p.x, p.z)+1.4, 4) ?? g.city.T(p.x, p.z); X.cast(Q, p, 'resident'); yield .4; yield* X.walk(p, L.x+L.nx*2, L.z+L.nz*2, 1.7, .5); if (!X.ok(p)) return; p.do.face = { x:L.x, z:L.z }; yield this.tell(p, SAY.home); if (!X.ok(p)) return; p.hold('film', 'upper'); yield 5+R()*4; if (!X.ok(p)) return; p.hold(null); p.arms = null; yield* X.walk(p, b[0]+b[2]*.6, b[1]+b[3]*.6, 1.4, .5); if (X.ok(p)) { X.free(p); p.keep = false; if (p.d2 > 60) g.people.remove(p); }
  }
  /** one or two of those who stopped to look say something */
  *word(L) { yield 1.6+R()*1.2; for (let i = 0; i < 2; i++) { const c = this.g.people.near.filter(p => p.alive && !p.rag && !p.own && !p.foe && !p.inCar && (p.state === 'watch' || p.state === 'stop' || p.state === 'walk') && dist2(p.x, p.z, L.x, L.z) < 11*11 && dist2(p.x, p.z, L.x, L.z) > 2); if (!c.length) return; const p = c.find(p => p.curious > .5) || pick(c); p.lookAt?.(L.x, L.y, L.z, 3); yield this.tell(p, SAY.see)+.8+R(); if (R() < .4) return; } }
  // ------------------------------------------------------------------------------------------ every frame, every second
  update(dt) {
    for (let i = 0; i < this.scenes.length; i++) { const Q = this.scenes[i], w = Q.w; Q.t += dt; if (typeof w === 'number' ? (Q.w = w-dt) > 0 : typeof w === 'function' && !w()) continue; let q; try { q = Q.it.next(); } catch (e) { console.warn('aftermath', e); q = { done:true }; } if (q.done || Q.t > 150) { this.scenes.splice(i--, 1); for (const p of [...Q.folk]) if (this.X.ok(p)) this.X.free(p); } else Q.w = q.value; }
    if (this.wait.length) this.early(); if ((this.t -= dt) > 0) return; this.t = 1; for (const [k, t] of this.busy) if (t < this.g.time) this.busy.delete(k); const h = this.g.sky.hours; if (this.h !== null && h < this.h-9) { this.day++; this.due = true; this.dirty = true; } this.h = h; if (this.due) this.turn(); if (this.dirty && ++this.tick > 14) { this.tick = 0; this.save(); }
  }
  // ------------------------------------------------------------------------------------------ days
  /** how far the repair is after these days */
  want(kind, day) { const a = this.day-day, q = DAYS[kind]; return a >= q[2] ? 3 : a >= q[1] ? 2 : a >= q[0] ? 1 : 0; }
  kind(S) { return S.lv > .5 ? 'pane' : 'crack'; }
  /** everything whose time has come and that the player does not see now gets boards, a patch, or is whole */
  turn() {
    const d = this.d, P = this.g.player.pos, c = this.g.R.cam, F = this.F ||= { x:0, z:0 }; let left = 0; const e = c.matrixWorld.elements; F.x = -e[8]; F.z = -e[10]; const free = (x, z) => { const dx = x-P.x, dz = z-P.z, q = dx*dx+dz*dz; if (q > AWAY || q > 100 && dx*F.x+dz*F.z < -2) return true; left++; return false; };
    for (const S of [...d.panes.values()]) { const w = this.want(this.kind(S), S.day); if (S.lv && w > (S.state || 0) && free(S.p.x, S.p.z)) this.pane(S, w); } for (const l of d.gates.values()) for (const G of l) if (G.hurt) { const w = this.want('front', G.hurt.day); if (w > G.hurt.state && free(G.x, G.z)) this.front(G, w); }
    for (const T of [...d.tears]) { const w = this.want(T.post ? 'pillar' : T.hole ? 'hole' : 'tear', T.day), p = T.post ? T.post.a : on(T.fc, T.t); if (w > T.state && (T.post || T.hole || w > 1) && free(p[0], T.post ? p[2] : p[1])) this.wall(T, w); } for (const O of [...d.fences.L]) { const w = this.want('fence', O.day), F2 = O.F, u = (O.u0+O.u1)/2; if (w > O.state && free(F2.x0+F2.ux*u, F2.z0+F2.uz*u)) this.fence(O, w); }
    for (const B of new Set(d.warped)) for (const [k, w] of B.warp || []) if (this.want('part', w.day) > 2 && free(B.x, B.z)) { B.warp.delete(k); d.redo(B); } this.due = left > 0; this.dirty = true;
  }
  pane(S, w) { const d = this.d, p = S.p; d.clean(p.x+p.nx*.8, p.z+p.nz*.8, 1.4+p.w); if (w > 2) { d.marks.fade(S.m, true); d.whole(S); return; } S.state = w; if (S.lv > .5 && !S.board) S.board = d.marks.add(MK.board, { x:p.x+p.nx*(p.part ? .03 : .01), y:p.y, z:p.z+p.nz*(p.part ? .03 : .01), nx:p.nx, nz:p.nz, w:p.w+.05, h:p.h+.05, seed:S.seed, pin:true, house:p.B, over:S.m }); }
  /** boards over a whole shop front: closed again, the room behind it as well until the glazier has been */
  front(G, w) {
    const d = this.d, H = G.hurt, g = this.g; d.clean(G.x+G.nx, G.z+G.nz, G.w/2+1.6); if (w > 2) { d.mend(G); this.bad(G, false); return; } if (H.state) { H.state = w; return; } H.state = w; this.bad(G, true); d.marks.fade(H.v, true); d.unshell(G); if (G.open) g.buildings.gate(G, false); const F = FRONT[G.o.name], sx = G.o.sx || 1, a = H.x0*sx, b = H.x1*sx, h = Math.min(G.h, F?.place ? F.H+.05 : 2.75), n = Math.max(1, Math.round((b-a)/2.44)), out = F?.place ? .05 : .03; H.b = []; for (let i = 0; i < n; i++) { const u = a+(b-a)*(i+.5)/n; H.b.push(d.marks.add(MK.board, { x:G.x+G.nz*u+G.nx*out, y:G.y+h/2, z:G.z-G.nx*u+G.nz*out, nx:G.nx, nz:G.nz, w:(b-a)/n/2+(i ? 0 : .02), h:h/2, seed:H.seed%97+i*3, pin:true, house:G.B })); }
  }
  /** the boards of a front are off (repair, or another car) */
  bare(H) { for (const m of H.b || []) this.d.marks.fade(m, true); H.b = null; H.state = 0; this.bad(H.G, false); }
  /** no real room behind boards */
  bad(G, on) { const Q = this.g.rooms, u = this.d.shopAt(G.B, G.x, G.z)?.u, e = u && Q?.plan?.list?.find(e => e.gates?.includes(G)); if (!e) return; if (on) { if (e.room?.up) Q.down(e.room); e.bad = e.shut = true; } else if (e.shut) e.bad = e.shut = false; }
  /** wall or pillar: tape, grey patch, painted */
  wall(T, w) {
    const d = this.d, M = d.marks, at = T.post ? [T.post.a[0], T.post.a[2], T.nx, T.nz] : on(T.fc, T.t); d.clean(at[0]+at[2]*.9, at[1]+at[3]*.9, 2.4); const H = T.hole; if (H) { if (w === 1) { d.breaches.shut(T); T.state = w; return; } d.breaches.close(T); Object.assign(T, { t:H.t+(H.x0+H.x1)/2, y:(H.bot+H.top)/2, hw:(H.x1-H.x0)/2, hh:(H.top-H.bot)/2 }); if (T.door) w = 3; } if (w > 2) { for (const m of T.m) M.fade(m); d.tears = d.tears.filter(t => t !== T); return; } T.state = w; if (T.post) { if (w < 2) return; for (const m of T.m) M.fade(m, true); T.m = []; const e = T.post, c = Math.cos(e.yaw), s = Math.sin(e.yaw), flat = Math.abs(T.nx*c-T.nz*s) > .7, half = flat ? e.a[5] : e.a[3], deep = (flat ? e.a[3] : e.a[5])+.005; T.m.push(M.add(MK.wall, { x:e.a[0]+T.nx*deep, y:T.y, z:e.a[2]+T.nz*deep, nx:T.nx, nz:T.nz, w:half*1.02, h:.3+T.st*.12, level:.06, layer:LAYER.breach[0], p:[9,9,999,0], col:[.55,.545,.525], house:T.B, pin:true })); return; }
    const D = T.door; if (D || T.name === 'metal') { if (w === 2 && D && T.st > 3) { for (const m of T.m) M.fade(m, true); T.m = [M.add(MK.board, { x:D.x+D.nz*D.u+D.nx*.01, y:D.y-D.h+D.gh/2+.12, z:D.z-D.nx*D.u+D.nz*.01, nx:D.nx, nz:D.nz, w:Math.min(D.gw*1.1+.1, D.w), h:D.gh/2+.12, seed:T.seed%90, pin:true, house:T.B })]; } return; }
    if (w < 2) return; for (const m of T.m) M.fade(m, true); T.m = []; const n = on(T.fc, T.t); T.m.push(M.add(MK.wall, { x:n[0], y:T.y, z:n[1], nx:n[2], nz:n[3], w:T.hw*1.2, h:T.hh*1.1, level:.06, layer:LAYER.breach[T.seed%2], p:[9,9,999,0], col:[.57,.565,.545], house:T.B, pin:true }));
  }
  fence(O, w) { const F = this.d.fences, f = O.F, u = (O.u0+O.u1)/2; this.d.clean(f.x0+f.ux*u, f.z0+f.uz*u, (O.u1-O.u0)/2+2.5); if (w > 2) F.mend(O); else { if (!O.state) F.tape(O); O.state = w; } }
  // ------------------------------------------------------------------------------------------ what is kept
  /** the short list of a house, out of what is really broken there now */
  pack(B) {
    const d = this.d, L = []; for (const S of d.panes.values()) if (S.p.B === B && S.lv) L.push(['g', cm(S.p.x), cm(S.p.y), cm(S.p.z), cm(S.p.nx), cm(S.p.nz), cm(S.lv), cm(S.bx), cm(S.by), Math.round(S.seed), S.day, S.state || 0]); for (const G of d.gates.get(B.id) || []) if (G.hurt) { const H = G.hurt; L.push(['f', cm(G.x), cm(G.z), cm(H.x0), cm(H.x1), H.seed, H.day, H.state, cm(H.deep || 0)]); }
    for (const T of d.tears) if (T.B === B) L.push(T.post ? ['c', cm(T.post.a[0]), cm(T.post.a[2]), cm(T.y), T.st, cm(T.nx), cm(T.nz), T.seed, T.day, T.state] : ['t', T.f, cm(T.t), cm(T.y), T.st, T.name === 'glass' ? 99 : NAMES.indexOf(T.name), cm(T.hw), cm(T.hh), cm(T.lim), T.seed, T.day, T.state, ...(T.hole ? d.breaches.pack(T.hole) : [])]); if (B.warp) { const G = this.g.facades.E.get(B.id)?.D?.G; for (const [k, w] of B.warp) { const a = G?.[k >> 12]?.a, o = (k & 4095)*10; if (a) L.push(['a', cm(a[o+1]), cm(a[o+2]), cm(a[o+3]), cm(w.a), w.s, w.day]); } } return L.sort((a, b) => ('fctagv'.indexOf(a[0]))-('fctagv'.indexOf(b[0]))).slice(0, MAXR);
  }
  /** everything that is broken in the loaded part of the city goes into the lists */
  gather() {
    const d = this.d, S = new Set(d.warped); for (const p of d.panes.values()) if (p.p.B) S.add(p.p.B); for (const T of d.tears) if (T.B) S.add(T.B); for (const l of d.gates.values()) for (const G of l) if (G.hurt) S.add(G.B); for (const B of this.g.buildings.list) if (B.redone) S.add(B); for (const B of S) this.keep(B); this.lines();
  }
  /** a house that was not dressed since it came keeps its old list as well */
  keep(B) { const k = 'h'+B.id, L = this.pack(B), old = B.redone ? null : this.D.get(k); this.put(k, old ? [...(B.early ? old.filter(r => !FAR.test(r[0])) : old), ...L] : L); }
  put(k, L) { this.D.delete(k); if (L.length) this.D.set(k, L); while (this.D.size > MAXH) this.D.delete(this.D.keys().next().value); }
  lines(q) { const M = new Map(); for (const O of this.d.fences.L) { const F = O.F, k = 'q'+F.q.key; if (!q || F.q === q) (M.get(k) || M.set(k, []).get(k)).push(['v', cm(F.x0), cm(F.z0), cm(O.u0), cm(O.u1), O.dir, O.seed, O.day, O.state]); } for (const F of q ? [q] : this.g.quarters.list || []) if (F.lines && !M.has('q'+F.key)) this.D.delete('q'+F.key); for (const [k, L] of M) this.put(k, L); }
  /** these houses go now */
  leave(L) { const d = this.d, S = new Set(d.warped); for (const p of d.panes.values()) S.add(p.p.B); for (const T of d.tears) S.add(T.B); for (const B of L) if (B.redone || S.has(B) || d.gates.get(B.id)?.some(G => G.hurt)) this.keep(B); d.warped = d.warped.filter(B => !L.includes(B)); }
  save() { this.gather(); this.dirty = false; if (this.D.size || store.get('damage', null)) store.set('damage', { v:2, day:this.day, h:[...this.D] }); }
  /** everything is whole at once and nothing is remembered (a new game, tests) */
  heal() { const d = this.d; for (const S of [...d.panes.values()]) { d.marks.fade(S.m, true); d.whole(S); } for (const l of d.gates.values()) for (const G of l) if (G.hurt) { d.mend(G); this.bad(G, false); } for (const T of [...d.tears]) this.wall(T, 3); for (const O of [...d.fences.L]) d.fences.mend(O); for (const B of d.warped) { B.warp = null; d.redo(B); } d.warped = []; for (const c of d.chips) d.marks.fade(c.m, true); d.chips = []; for (const f of d.floor) d.marks.fade(f.m, true); d.floor = []; d.log = []; d.pend = []; this.D.clear(); this.dirty = true; }
  /** what is there already when the game starts */
  all() { for (const q of this.g.quarters?.list || []) { if (q.lines) this.quarter(q); if (q.built) this.come(q.houses); } }
  /** the fences of a quarter have come */
  quarter(q) { const L = this.D.get('q'+q.key); if (!L) return; for (const [, x, z, u0, u1, dir, seed, day] of L) { const w = this.want('fence', day), F = q.lines.find(F => Math.abs(F.x0-x/100) < .06 && Math.abs(F.z0-z/100) < .06 && F.L > u1/100-.2); if (!F || w > 2) continue; const O = this.d.fences.open(F, (u0+u1)/200, (u1-u0)/200-.12, { dir }, true); O.seed = seed; O.day = day; this.d.fences.shape(F); if (w) this.fence(O, w); } }
  /** the facade kit has made this house: what was broken there is broken again. Called while its mesh is built (Damage.dress) */
  dress(B) { if (B.redone) return; const early = B.early; B.redone = true; this.put2(B, early ? r => !FAR.test(r[0]) : null); }
  put2(B, which) { const L = this.D.get('h'+B.id); if (!L) return; const F = this.d.spot.plan(B).F; for (const r of L) if (!which || which(r)) { try { this.again(B, F, r); } catch (e) { console.warn('damage', r[0], e); } } }
  /** houses have come: holes, burst fronts and pillars are there at once, so that one sees them from the end of the street. One house after the other, when its walls and the ground are there */
  early() { const l = this.wait; for (let i = 0; i < l.length; i++) { const B = l[i], q = B.quarter; if (B.redone || B.early || !q?.built) { l.splice(i--, 1); continue; } if (!q.solid || !q.lines) continue; l.splice(i, 1); B.early = true; this.put2(B, r => FAR.test(r[0])); return; } }
  come(L) { if (this.D.size) for (const B of L) if (this.D.has('h'+B.id)) this.wait.push(B); }
  again(B, F, r) {
    const d = this.d, k = r[0], c = r.map(v => typeof v === 'number' ? v/100 : v);
    if (k === 'f') { const w = this.want('front', r[6]), G = (d.gates.get(B.id) || []).find(G => Math.abs(G.x-c[1]) < .1 && Math.abs(G.z-c[2]) < .1); if (!G || w > 2 || G.hurt) return; G.hurt = { G, B, name:G.o.name, seed:r[5], day:r[6], state:0, x0:c[3], x1:c[4], deep:c[8] || 0 }; d.burst(G, (c[3]+c[4])/2*(G.o.sx || 1), 0, {}, true); if (w) this.front(G, w); }
    else if (k === 'g') { const kind = c[6] > .5 ? 'pane' : 'crack', w = this.want(kind, r[10]); if (w > 2) return; const p = d.spot.find(B, c[1], c[2], c[3], c[4], c[5]); if (!p || d.panes.has(p.key)) return; const S = { p, lv:c[6], e:0, m:0, bx:c[7], by:c[8], sc:null, seed:r[9], t:0, day:r[10], state:0, board:0 }; d.show(S); if (p.lamp && S.lv > .5 && r[9]%10 < 7) d.lamp(B, p.lamp, false); if (w) this.pane(S, w); }
    else if (k === 't') { const w = this.want(r.length > 12 ? 'hole' : 'tear', r[10]), f = F.find(f => f.k === r[1]); if (!f || w > 2) return; const name = r[5] === 99 ? 'glass' : NAMES[r[5]] || 'plaster', o = { B, f, t:c[2], y:c[3]-B.y0 }; d.spot.bay(o); const T = { B, f:f.k, fc:f, m:[], t:c[2], y:c[3], st:r[4], name, hw:c[6], hh:c[7], lim:c[8], seed:r[9], col:d.spot.body(MAT[name] || MAT.plaster, o), core:d.spot.core(name, B), day:r[10], state:0 }; if (r.length > 12) { if (/shutter|metal|glass/.test(name)) T.door = d.breaches.leaf(o, T.y); d.breaches.again(T, r.slice(12)); } d.tears.push(T); d.scar(T, f); if (w > 1 || w && T.hole) this.wall(T, w); }
    else if (k === 'c') { const w = this.want('pillar', r[8]); if (w > 2) return; for (const e of d.posts.keys()) if (Math.abs(e.a[0]-c[1]) < .1 && Math.abs(e.a[2]-c[2]) < .1) { const T = { post:e, B, m:[], st:r[4], y:c[3], nx:c[5], nz:c[6], name:'column', seed:r[7], day:r[8], state:0 }; d.tears.push(T); d.chipPost(T); if (w > 1) this.wall(T, w); break; } }
    else if (k === 'a' && this.want('part', r[6]) < 3) { const G = this.g.facades.E.get(B.id)?.D?.G; G?.forEach((q, i) => { for (let j = 0; j < q.n; j++) { const o = j*10; if (Math.abs(q.a[o+1]-c[1]) < .06 && Math.abs(q.a[o+2]-c[2]) < .06 && Math.abs(q.a[o+3]-c[3]) < .06 && this.g.facades.names[q.a[o]].match(/^(awning|shop_)/)) { (B.warp ||= new Map()).set(i*4096+j, { a:c[4], s:r[5], day:r[6] }); if (!d.warped.includes(B)) d.warped.push(B); } } }); }
  }
}
