// The city in pieces of 256 m: what is near is loaded, what lies behind is freed (docs/handover/quarters.md).
//   g.quarters.use({ name, r, get(q), load(q, got), free(q, mine) })   something that belongs to a quarter; r = metres from the camera, the player ... to the edge of the quarter
//   g.quarters.place({ id, x, z, r, size, load(made, q), free(own, q) })  a landmark: comes when somebody is nearer than r to its middle; size = metres from there to its furthest corner
//   await g.quarters.need(x, z, r)                                    before somebody is put somewhere       const off = g.quarters.hold(x, z, r)   keeps a place while nobody stands there
// A worker (qworker.js) makes the geometry; what is left for the page is cut into small steps, at most `ms` milliseconds of them per frame while somebody plays.
import { standing } from '../vehicles/hire.js';
import { base } from '../core/util.js';
import { Maker, SIDE, frame, parts, always } from './maker.js';
import { Q } from '../render/shared.js';
const LAG = 96, AHEAD = 4, ASK = 3, idle = () => new Promise(r => setTimeout(r, 0));   // metres that something stays longer than it needs to; seconds looked ahead; quarters in the worker at the same time
const gap = (q, x, z) => Math.hypot(Math.max(q.x0-x, 0, x-q.x1), Math.max(q.z0-z, 0, z-q.z1));
export class Quarters {
  /** base: base pack, info: materials of the ground (tex/mat.json); packs: Map with all packs = test mode, everything happens at once on this page */
  constructor(g, pack, info, packs = null) {
    this.g = g; this.users = []; this.holds = new Set(); this.list = pack.meta.quarters.map(([i, j, houses, boxes]) => ({ ...frame(i, j), houses:null, n:houses, boxes, state:0, own:{}, on:new Set(), d:1e9, e:1e9, meta:null, buf:null, made:null })); this.all = this.list.slice(); this.lone = []; this.map = new Map(this.list.map(q => [q.i*4096+q.j, q])); { let t = 0; this.list.forEach((q, n) => { q.t0 = t; q.tn = pack.buf.tn[n]; t += q.tn; }); } this.job = null; this.asked = 0; this.ms = 3; this.last = null; this.vx = this.vz = 0; this.t = 0; this.busy = false; this.packs = packs; this.time = { load:0, long:0, made:0, bytes:0, n:0 };
    const bare = { meta:{ terrain:pack.meta.terrain, areas:pack.meta.areas, styles:pack.meta.styles, eras:pack.meta.eras, kinds:pack.meta.kinds, quarters:pack.meta.quarters }, buf:{ tg:pack.buf.tg, tx:pack.buf.tx, tf:pack.buf.tf, sb:pack.buf.sb, sc:pack.buf.sc, tn:pack.buf.tn, tp:pack.buf.tp, tk:pack.buf.tk, ts:pack.buf.ts, tu:pack.buf.tu, th:pack.buf.th, ta:pack.buf.ta, td:pack.buf.td } }, quality = { ...Q };
    if (packs) { this.maker = new Maker(bare, info, quality); this.far = this.maker.far(); this.ready = Promise.resolve(); return; }
    this.ready = new Promise((ok, no) => {
      const first = { base:bare, info, quality }, told = m => { if (m.ready) { this.up = true; ok(); } else if (m.far) this.far = m.far; else if (m.err && !m.key) no(new Error(m.err)); else this.came(m); };
      const here = why => { console.warn('no worker for the quarters, the page makes them itself:', String(why)); const wait = [first]; this.w = { postMessage:d => wait.push(d) }; import('./qworker.js').then(({ serve }) => { const f = serve(told); this.w = { postMessage:f }; wait.forEach(d => f(d)); }).catch(no); };     // slower, but it plays
      if (/[?&]worker=0/.test(location.search)) { here('test'); return; }
      try { const w = this.w = new Worker(new URL('./qworker.js', import.meta.url), { type:'module' }); w.onmessage = e => told(e.data); w.onerror = e => { if (!this.up) { w.terminate(); here(e.message || 'it does not start'); } }; w.postMessage(first); } catch (e) { here(e); }
    });
  }
  use(u) { u.r ??= 300; this.users.push(u); return u; }
  place(o) { const q = { key:'lm/'+o.id, lone:o.id, size:o.size || 0, x0:o.x, x1:o.x, z0:o.z, z1:o.z, state:0, own:{}, on:new Set(), d:1e9, e:1e9, made:null, users:[{ name:'landmarks', r:o.r, raw:'all', load:q => o.load(q.made.all, q), free:(q, own) => o.free(own, q) }] }; this.all.push(q); this.lone.push(q); }
  of(q) { return q.users || this.users; }
  at(x, z) { return this.map.get(Math.floor(x/SIDE)*4096-Math.floor(z/SIDE)-1) || null; }
  /** is the quarter of this place complete for `name` (all users: leave it out)? */
  has(x, z, name) { const q = this.at(x, z); return !q || (name ? q.on.has(name) : this.users.every(u => q.on.has(u.name) || q.e >= this.reach(u))); }
  reach(u) { return typeof u.r === 'function' ? u.r() : u.r; }
  hold(x, z, r = 200) { const h = { x, z, r }; this.holds.add(h); this.t = 0; return () => { this.holds.delete(h); }; }
  /** where somebody is, looks or is about to be */
  focus() { const g = this.g, L = [g.R.cam.position]; if (g.player?.pos) L.push(g.player.pos); return g.missions?.focus ? g.missions.focus(L) : L; }
  // ---------------------------------------------------------------- distances
  look(F) {
    for (const q of this.all) { let d = 1e9, e = 1e9; for (let i = 0; i < F.length; i++) { const p = F[i], a = gap(q, p.x, p.z); if (a < e) e = a; if (i < 2) { const b = Math.min(a, gap(q, p.x+this.vx*AHEAD, p.z+this.vz*AHEAD)*.8+a*.2, gap(q, p.x+this.vx*AHEAD/2, p.z+this.vz*AHEAD/2)); if (b < d) d = b; } else if (a < d) d = a; } q.d = d; q.e = e; q.h = 1e9; q.k = 0; for (const h of this.holds) { const a = Math.max(0, gap(q, h.x, h.z)-(q.size || 0)); if (a < h.r) { q.h = Math.min(q.h, a); q.k = Math.max(q.k, 1); } } }
  }
  /** asks for what will be needed first, before anybody is there to take it */
  prime(x, z, r) { if (this.packs) return; for (const q of this.all.map(q => [gap(q, x, z), q]).filter(e => e[0] < r).sort((a, b) => a[0]-b[0])) if (q[1].state === 0) this.ask(q[1]); }
  wants(q, u, r = this.reach(u)) { return q.d < r || q.k && q.h < r; }
  /** the next thing to do: the nearest quarter first, there in the order of the users. Things that are out of reach go when nothing is missing; after a jump, when they are far out, they go first and leave their room to what comes */
  next() {
    const R0 = this.users.map(u => this.reach(u)); let best = null, bd = 1e9, ask = null, ad = 1e9; const gone = this.gone(R0, 64); if (gone) return gone;
    for (const q of this.all) {
      const d = Math.min(q.d, q.h), U = this.of(q), R = q.lone ? [U[0].r] : R0; for (let i = 0; i < U.length; i++) {
        const u = U[i]; if (q.on.has(u.name) || !this.wants(q, u, R[i])) continue; if (!u.base) {
          if (q.state === 0 || u.raw && q.state === 2 && !q.made[u.raw]) { if (d < ad) { ad = d; ask = q; } break; } if (q.state !== 2) break;
          if (u.get && !u.sync) { const w = q.wait ||= {}; if (!w[u.name]) { const e = w[u.name] = { ok:false, v:null }; Promise.resolve(u.get(q)).then(v => { e.v = v; e.ok = true; }, x => { console.warn(u.name, q.key, x); e.ok = true; }); } if (!w[u.name].ok) continue; }
        } if (d < bd) { bd = d; best = { q, u }; } break;
      }
    }
    if (ask && this.packs) { this.ask(ask); return this.next(); } if (ask && this.asked < ASK) this.ask(ask); if (best) return best;
    return this.gone(R0, 0);
  }
  /** the next thing that nobody needs any more; far: metres that it has to lie beyond its reach */
  gone(R0, far) {
    for (const q of this.all) { if (!q.on.size && q.state !== 2) continue; const U = this.of(q), R = q.lone ? [U[0].r] : R0, out = i => q.e > R[i]+LAG+far && !(q.k && q.h < R[i]) && q.d > R[i]; if (q.state === 2 && U.every((u, i) => u.base || !q.on.has(u.name) && out(i))) { this.drop(q); continue; } for (let i = U.length-1; i >= 0; i--) if (q.on.has(U[i].name) && out(i)) return { q, u:U[i], free:true }; }
    return null;
  }
  ask(q) { if (this.packs) { const p = this.packs.get(q.key); if (!p) { q.state = 3; return; } const t = performance.now(), m = q.lone ? { key:q.key, ...parts(p, q => !always(q)) } : this.maker.make({ ...frame(q.i, q.j), meta:p.meta, buf:{ ...p.buf } }); m.ms = performance.now()-t; q.state = 1; this.asked++; this.came(m); return; } this.asked++; q.state = 1; this.w.postMessage({ key:q.key, lone:q.lone }); }
  came(m) { const q = this.all.find(q => q.key === m.key); this.asked--; if (m.err) { console.warn('quarter', m.key, m.err); q.state = 0; q.bad = (q.bad || 0)+1; if (q.bad > 2) q.state = 3; return; } this.time.made += m.ms || 0; this.time.bytes += m.size || 0; this.time.n++; q.meta = m.meta; q.buf = m.buf; q.made = q.lone ? { all:m } : m; q.solid = m.solid; q.state = 2; }
  drop(q) { q.state = 0; q.meta = q.buf = q.made = q.solid = q.wait = null; }
  /** works for at most ms milliseconds; false when there was nothing to do */
  step(ms) {
    const t0 = performance.now(); let t1 = t0, did = false; for (;;) { if (!this.job && this.far && this.g.afar) { this.job = { q:null, u:{ name:'far' }, it:this.g.afar.fill(this.list.map(q => [q.i, q.j]), this.far, (k, p) => this.list.some(q => q.key === k && q.on.has(p ? 'houses' : 'ground'))) }; this.far = null; } if (!this.job) { const n = this.next(); if (!n) break; const { q, u, free } = n; if (free) this.g.emit(q.lone ? 'landmark' : 'quarter', q, false, u.name); const r = free ? u.free?.(q, q.own[u.name]) : u.load(q, q.wait?.[u.name]?.v); this.job = { q, u, free, it:r && typeof r.next === 'function' ? r : { next:() => ({ done:true, value:r }) } }; }
      const { q, u, it, free } = this.job, r = it.next(); did = true; if (r.done && !q) this.job = null; else if (r.done) { this.job = null; if (free) { delete q.own[u.name]; q.on.delete(u.name); if (q.state === 2 && this.of(q).every(u => u.base || !q.on.has(u.name))) this.drop(q); } else { q.own[u.name] = r.value; q.on.add(u.name); if (q.wait) delete q.wait[u.name]; if (u.raw) q.made[u.raw] = null; } if (u.name === 'solid' || q.lone) this.moved = true; if (!free) this.g.emit(q.lone ? 'landmark' : 'quarter', q, true, u.name); } this.log(u, t1); t1 = performance.now(); if (t1-t0 >= ms) break; } return did;
  }
  /** is there nothing to stand on (name = 'solid') or to look at ('houses') at this place yet? */
  blind(x, z, name = 'solid') { const q = this.at(x, z); if (q && q.state !== 3 && !q.on.has(name)) return true; if (name === 'solid') for (const l of this.lone) if (l.state !== 3 && !l.on.size && gap(l, x, z) < l.size) return true; return false; }
  /** the longest single step of every user, for the tests */
  log(u, t) { const d = performance.now()-t, s = this.time; s.load += d; if (d > s.long) { s.long = d; s.who = u.name; } if (d > (u.long || 0)) u.long = d; }
  missing(x, z, r) { for (const q of this.all) { const a = Math.max(0, gap(q, x, z)-(q.size || 0)); if (a < r && q.state !== 3) for (const u of this.of(q)) if (a < this.reach(u) && !q.on.has(u.name)) return true; } return false; }
  // ---------------------------------------------------------------- called from outside
  /** once per frame */
  update(dt, ms = this.ms) {
    if (this.packs) return; const c = this.g.R.cam.position, l = this.last; if (l && dt > 0) { const dx = c.x-l.x, dz = c.z-l.z, k = Math.min(1, dt*2); if (Math.hypot(dx, dz) < 12) { this.vx += (dx/dt-this.vx)*k; this.vz += (dz/dt-this.vz)*k; const v = Math.hypot(this.vx, this.vz); if (v > 45) { this.vx *= 45/v; this.vz *= 45/v; } } else this.vx = this.vz = 0; } this.last = { x:c.x, z:c.z }; this.t -= dt; if (this.t <= 0 || !dt) { this.t = .2; this.look(this.focus()); } this.step(ms);
  }
  /** new colliders count from here on */
  settle() { if (this.moved) { this.moved = false; this.g.phys.settle(); } }
  /** everything within r metres of a place is there when the promise resolves */
  async need(x, z, r = 160, o = {}) { const off = this.hold(x, z, Math.max(r, 200)); if (this.packs) { this.now([...this.focus(), { x, z }]); off(); return; } await this.ready; for (;;) { this.look(this.focus()); if (!this.missing(x, z, r)) break; if (!this.step(o.ms || 30) && !this.asked) await new Promise(r => setTimeout(r, 15)); else await idle(); } this.settle(); setTimeout(off, 4000); }
  /** test mode: loads and frees everything for these places at once; without places: for where everybody is now */
  now(F) { if (!this.packs) return; this.vx = this.vz = 0; this.look(F || this.focus()); while (this.step(1e9)); this.settle(); }
  stats() { const n = {}; for (const u of this.users) n[u.name] = this.list.filter(q => q.on.has(u.name)).length+' / '+(u.long || 0).toFixed(1); return { ...this.time, loaded:this.list.filter(q => q.on.size).length, on:n }; }
}
/** metres to which houses, ground and trees are there as they are; beyond that stands the far view (world/afar.js) */
export const FAR = { low:512, medium:640, high:900, ultra:1200 };
/** what the game itself hangs on the quarters, in the order in which it comes */
export function furnish(g) {
  g.on('quarter', (q, there, name) => { if (name === 'houses') g.R.stale = true; }); g.on('landmark', () => { g.R.stale = true; });
  g.buildings.phys = g.phys; const Q = g.quarters, r = g.far, near = Math.min(r, 520*g.R.q.detail+60), P = g.phys;
  Q.use({ name:'ground', r, raw:'ground', load:function* (q) { yield* g.ground.add(q, q.made.ground); g.afar.show(q.key, 0, false); }, free:q => { g.ground.drop(q); g.afar.show(q.key, 0, true); } });
  Q.use({ name:'houses', r, raw:'houses', load:q => g.buildings.add(q, q.made.houses, () => g.afar.show(q.key, 1, false)), free:q => { g.facades?.forget(q); g.buildings.drop(q); g.afar.show(q.key, 1, true); } });
  Q.use({ name:'light', r, load:q => g.nights.load(q), free:(q, L) => g.nights.free(q, L) });
  Q.use({ name:'plants', r:g.R.q.view, base:true, load:q => g.plants.load(q), free:(q, own) => g.plants.free(own) });
  Q.use({ name:'masts', r, load:q => g.props.load(q, n => n === 'lampH'), free:(q, own) => g.props.free(own) });
  Q.use({ name:'signals', r:Math.min(r, 330), load:q => g.signals.load(q), free:(q, own) => g.signals.free(own) });
  Q.use({ name:'props', r:near, load:q => g.props.load(q, n => n !== 'lampH'), free:(q, own) => g.props.free(own) });
  Q.use({ name:'fronts', r:Math.min(near, 300), load:q => g.props.fronts(q), free:(q, own) => g.props.free(own) });
  Q.use({ name:'trunks', r:Math.min(near, 300), load:q => g.plants.trunks(q.own.plants, P), free:(q, L) => P.forget(L) });
  Q.use({ name:'dining', r:Math.min(near, 300), load:q => g.dining.load(q), free:(q, own) => g.dining.free(own) });
  if (g.cars) { Q.use({ name:'parked', r:Math.min(r, 420), load:q => g.cars.load(q), free:(q, own) => g.cars.free(own) }); Q.use({ name:'two-wheelers', r:Math.min(r, g.R.q.tex < 512 ? 180 : 260), load:q => standing(g.cars, q), free:(q, own) => g.cars.free(own) }); }
  Q.use({ name:'solid', r:220, load:q => P.quarter(q.solid), free:(q, own) => P.free(own) });
}
