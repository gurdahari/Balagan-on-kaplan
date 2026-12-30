// Finds what is near somebody: people, animals, vehicles, street objects, trees, doors, shops, walls, places of scenes and loose things.
import { wrap, dist2 } from '../core/util.js';
import { GR } from '../phys/world.js';
import { Buildings } from '../world/buildings.js';
import { Target } from './target.js';
import { PROPS, TREES, WHO } from '../../data/life.js';
/** things that are street furniture without a collision body of their own in the list of solids */
const SOFT = ['atm', 'busstop', 'sheet', 'bowl', 'bread', 'bookseat', 'cup'];
export class Finder {
  constructor(L) { this.L = L; this.g = L.g; this.fine = new Map(); this.doors = new WeakMap(); this.shops = null; this.left = 0; this.W = new Target('wall', {}, WHO.wall, ['wall']); }
  // ------------------------------------------------------------------ street objects and trees
  /** solids of a 64 m cell sorted into squares of 8 m */
  cell(k) { const C = this.g.phys.scells.get(k); if (!C) return null; let F = this.fine.get(k); if (!F || F.l !== C.l || F.n !== C.l.length) { F = new Map(); F.l = C.l; F.n = C.l.length; for (const e of C.l) if (e.o.K) { const q = Math.floor(e.a[0]/8)*16384+Math.floor(e.a[2]/8), l = F.get(q); l ? l.push(e) : F.set(q, [e]); } this.fine.set(k, F); } return F; }
  props(x, z, r, f) {
    const R = r+1.4; for (let i = Math.floor((x-R)/8); i <= Math.floor((x+R)/8); i++) for (let j = Math.floor((z-R)/8); j <= Math.floor((z+R)/8); j++) { const l = this.cell(Math.floor(i/8)*4096+Math.floor(j/8))?.get(i*16384+j); if (l) for (const e of l) { if (dist2(e.a[0], e.a[2], x, z) > R*R) continue; const t = this.prop(e.o.K, e.o.i, e); if (t && (!e.off || this.wreck(t, e))) f(t); } }
    const P = this.g.props, F = this.g.fields; for (const n of SOFT) for (const K of P.k[n] || []) F.near(K, x, z, R+1, i => { const t = this.prop(K, i); if (t) f(t); }); for (const q of this.g.plants.kinds || []) if (q.k === 7 || q.k === 8) F.near(q.K, x, z, R, i => { const t = this.prop(q.K, i); if (t) f(t); });
  }
  /** something that was knocked over lies somewhere near its place until somebody puts it back; what was carried away is gone */
  wreck(t, e) { const d = this.g.breakables.live.find(q => q.e === e); if (!d) return false; const p = d.b.translation(); t.x = p.x; t.y = p.y; t.z = p.z; if (!t.mk?.has('fallen')) this.L.mark(t, 'fallen'); return true; }
  prop(K, i, e) {
    const L = K.tg ||= []; let t = L[i]; if (t !== undefined) return t; const tree = /^tree/.test(K.name), it = K.items[i], D = tree ? TREES[/^[a-z]+/.exec(this.g.plants.models[it.m]?.name || 'ficus')[0]] || TREES.ficus : PROPS[K.name]; if (!D) return L[i] = null;
    t = L[i] = new Target(tree ? 'tree' : 'prop', { K, i, e, it, kind:K.name }, tree ? [D[0], D[1]] : [D.he, D.en], tree ? ['tree', ...D[2].split(' ').filter(Boolean)] : ['prop', K.name, ...D.tags.split(' ')]); t.best = tree ? 'hugit' : D.best; t.x = it.x; t.y = it.y; t.z = it.z; t.yaw = it.yaw || 0;
    if (e?.kind === 'cyl') t.r = e.a[3]; else if (e) { t.x = e.a[0]; t.z = e.a[2]; t.box = [e.a[3], e.a[5], e.yaw]; } else if (K.name === 'busstop') t.box = [2, .72, t.yaw]; else t.r = .4; return t;
  }
  // ------------------------------------------------------------------ houses
  /** entrances of houses; the place of at most one new house is worked out per search */
  entrances(x, z, r, f) {
    const C = this.g.buildings.cells; let left = 1; for (let i = Math.floor((x-r)/64); i <= Math.floor((x+r)/64); i++) for (let j = Math.floor((z-r)/64); j <= Math.floor((z+r)/64); j++) for (const B of C.get(i*4096+j) || []) {
      if (B.skip || x < B.bb[0]-r || x > B.bb[2]+r || z < B.bb[1]-r || z > B.bb[3]+r) continue; let t = this.doors.get(B); if (t === undefined) { if (!left--) continue; this.doors.set(B, t = this.door(B)); } if (t && dist2(t.x, t.z, x, z) < (r+1)*(r+1)) f(t); }
  }
  door(B) { const D = this.g.buildings.design(B).door; if (!D || B.site) return null; const [x, z, nx, nz] = Buildings.on(D.f, D.t, 0), t = new Target('door', { B, nx, nz }, WHO.door, ['door']); t.x = x; t.z = z; t.y = B.y0; t.r = .8; t.yaw = Math.atan2(nx, nz); t.best = 'ring'; return t; }
  units(x, z, r, f) {
    if (this.srev !== this.g.buildings.rev) { this.srev = this.g.buildings.rev; this.shops = new Map(); for (const q of this.g.buildings.units || []) { const k = Math.floor(q.x/32)*8192+Math.floor(q.z/32), l = this.shops.get(k); l ? l.push(q) : this.shops.set(k, [q]); } }
    for (let i = Math.floor((x-r-2)/32); i <= Math.floor((x+r+2)/32); i++) for (let j = Math.floor((z-r-2)/32); j <= Math.floor((z+r+2)/32); j++) for (const q of this.shops.get(i*8192+j) || []) if (dist2(q.x, q.z, x, z) < (r+2.4)*(r+2.4)) { let t = q.tg; if (!t) { t = q.tg = new Target('shop', q, [q.u.he, q.u.en || q.u.he], ['shop', q.u.kind]); t.x = q.x; t.z = q.z; t.y = q.y ?? q.B.y0; t.r = 1.5; t.yaw = Math.atan2(q.nx, q.nz); t.best = 'window'; } f(t); }
  }
  /** the wall of a house in front of a point, null if there is none */
  wall(x, y, z, dx, dz, max = 1.5) { const P = this.g.phys, d = P.cast(x, y+1.1, z, dx, 0, dz, max, GR.ray); if (!(d < max)) return null; const hx = x+dx*d, hz = z+dz*d; if (this.g.ground.surface(hx+dx*.35, hz+dz*.35) !== 255) return null; const t = this.W, B = this.g.buildings.at(hx+dx*.5, hz+dz*.5); if (t.o.B !== B) { t.did = t.mk = t.no = null; t.o = { B }; } t.x = hx; t.y = y; t.z = hz; t.r = 0; t.yaw = Math.atan2(-dx, -dz); return t; }
  // ------------------------------------------------------------------ everything
  /** f(target, distance to its surface) for everything within r metres of a */
  near(a, r, f) {
    const L = this.L, g = this.g, x = a.x, z = a.z, go = t => { if (t === a) return; const d = L.gap(a, t); if (d <= r) f(t, d); }; const R2 = (r+.4)*(r+.4);
    for (const p of g.people.near) if (!p.gone && !p.inCar && dist2(p.x, p.z, x, z) < R2) go(L.target(p)); if (!a.me && !g.player.car) go(L.target('player')); for (const q of L.animals) if (dist2(q.x, q.z, x, z) < R2) go(L.target(q)); for (const s of L.spots) if (dist2(s.x, s.z, x, z) < (r+s.r)**2) go(s); for (const t of L.loose) if (dist2(t.x, t.z, x, z) < R2) go(t);
    const C = g.cars, c = q => { if (!q.gone && q !== g.player.car && dist2(q.x, q.z, x, z) < (r+7)**2) go(L.target(q)); }; for (const q of C.active) c(q); for (const q of C.traffic) if (!q.v) c(q); C.nearParked(x, z, r+3.4, q => { if (!q.v) c(q); });
    this.props(x, z, r, go); this.entrances(x, z, r+1, go); this.units(x, z, r, go);
  }
  /** what the player means: the best thing in view and within reach */
  aim() {
    const L = this.L, g = this.g, P = g.player, a = L.target('player'), yaw = g.rig.yaw, C = this.C ||= []; C.length = 0;
    this.near(a, 3.2, (t, d) => { const reach = L.reach(t); if (d > reach) return; const q = this.point(a, t), dx = q[0]-a.x, dz = q[1]-a.z, near = Math.hypot(dx, dz) < .3, y = Math.atan2(dx, dz), w = near ? 0 : Math.abs(wrap(y-yaw)), b = near ? 0 : Math.abs(wrap(y-P.yaw)); if (w > 1.25 && !(d < .7 && b < 1)) return; C.push([L.pull(t)-d*.34-Math.min(w, b+.25)*.62+(t === L.focus ? .16 : 0), t]); });
    const w = this.wall(a.x, a.y, a.z, Math.sin(P.yaw), Math.cos(P.yaw), 1.25); if (w) C.push([.12+(w === L.focus ? .1 : 0), w]); C.sort((p, q) => q[0]-p[0]); return C.length ? C[0][1] : null;
  }
  /** the point of a target that is nearest to somebody, into O */
  point(a, t) {
    const O = this.O ||= [0, 0], m = t.k === 'vehicle' ? this.g.look.model(t.o.type) : null; if (t.k === 'door' || t.k === 'shop') { const s = Math.sin(t.yaw), c = Math.cos(t.yaw), d = (a.x-t.x)*s+(a.z-t.z)*c; O[0] = a.x-s*d; O[1] = a.z-c*d; return O; } if (!m && !t.box) { O[0] = t.x; O[1] = t.z; return O; }
    const hx = m ? m.wid/2 : t.box[0], hz = m ? m.len/2 : t.box[1], q = m ? t.yaw : t.box[2], c = Math.cos(q), s = Math.sin(q), dx = a.x-t.x, dz = a.z-t.z, lx = Math.max(-hx, Math.min(hx, dx*c-dz*s)), lz = Math.max(-hz, Math.min(hz, dx*s+dz*c)); O[0] = t.x+lx*c+lz*s; O[1] = t.z-lx*s+lz*c; return O;
  }
}
