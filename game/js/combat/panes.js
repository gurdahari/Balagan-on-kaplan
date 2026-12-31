// What a bullet breaks in the street: the glass of a shop front, the head of a street lamp. The first hole only cracks a pane, then it comes down and the alarm of the shop rings. Everything is whole again when the quarter is loaded anew.
import { FRONT } from '../world/rooms/plan.js';
/** street lamps: height of the light above the foot, how far out it hangs on the arm, list of the quarter that keeps the post */
const HEADS = { lamp:[8.74, 1.84, 'props'], lamp2:[4.34, 0, 'props'], pole:[7.28, 1.62, 'props'], lampH:[20.9, .5, 'masts'] }, HOLDS = 950, RING = 38;
export class Panes {
  constructor(C) { this.C = C; this.g = C.g; this.open = new Set(); this.dark = new Map(); this.g.on('room', (R, how) => { if (how === 'up') for (const h of R.p.holes || []) if (this.open.has(h.G)) this.clear(R, h); }); }
  // ------------------------------------------------------------------ shop fronts
  /** the front whose glass is at this place: { G, R, h }, null = a wall. K = the collider that was hit */
  find(K, x, y, z) {
    const R = K.room, P = this.g.rooms?.plan; if (R?.up) { if (K.mat !== 'glass') return null; const i = R.cols.indexOf(K), n = R.m.hits.length, h = i < n ? R.m.hits[i].front : R.m.doors[i-n]?.hole; return h?.G && !h.G.mall ? { G:h.G, R, h } : null; }
    let b = null; P?.near(x, z, 14, e => { if (b) return; for (const G of e.gates) { const F = FRONT[G.o.name]; if (!F?.panes || G.mall) continue; const dx = x-G.x, dz = z-G.z, u = (dx*G.nz-dz*G.nx)/G.o.sx, v = (y-G.y)/(G.o.sy || 1), d = dx*G.nx+dz*G.nz; if (Math.abs(d) < .7 && Math.abs(u) < 1.8 && F.panes.some(q => u > q[0]-.03 && u < q[2]+.03 && v > q[1]-.03 && v < q[3]+.03)) { b = { G, R:null, h:null }; return; } } }); return b;
  }
  /** a bullet with e joule: 0 = no glass here, 1 = through the pane, 2 = the glass has gone already */
  hit(K, x, y, z, dx, dy, dz, N, e, by) {
    const q = this.find(K, x, y, z); if (!q) return 0; const G = q.G, C = this.C; if (this.open.has(G)) return 2; G.shot = (G.shot || 0)+e; C.play('bullet.glass', { x, y, z }, .8); this.g.particles.emit('glass', x, y, z, 6, [dx*1.2+N.x*.6, .5, dz*1.2+N.z*.6], 1.1, { fall:1.4 }); if (G.shot < HOLDS) { C.guns.hole(x, y, z, N, .085, [.55,.62,.64]); C.guns.hole(x, y, z, N, .02); return 1; } this.fall(G, q.R, q.h, dx, dz, by); return 1;
  }
  /** the whole front comes down */
  fall(G, R, h, dx = 0, dz = 0, by) {
    const g = this.g, f = g.facades.front(G), F = FRONT[G.o.name], sx = G.o.sx, sy = G.o.sy || 1, k = 'shop'+G.B.id+'.'+G.f.k; if (!f) return false; this.open.add(G); g.facades.hide(G.B, f[0], f[1], 2); if (R) this.clear(R, h);
    for (const q of F.panes) for (let i = Math.min(16, 4+(q[2]-q[0])*(q[3]-q[1])*7|0); i > 0; i--) { const u = (q[0]+(q[2]-q[0])*Math.random())*sx, v = (q[1]+(q[3]-q[1])*Math.random())*sy; g.particles.emit('glass', G.x+u*G.nz, G.y+v, G.z-u*G.nx, 1, [dx*1.1+G.nx*.4, -.2, dz*1.1+G.nz*.4], .7, { size:1.5, fall:v }); }
    const at = { x:G.x+G.nx*.2, y:G.y+1.3, z:G.z+G.nz*.2 }; this.C.play('glass.shatter', at, 1); g.emit('smash', 'window', G.x+G.nx*.4, G.z+G.nz*.4); if (by === 'player') g.emit('crime', { kind:'vandal', by, x:G.x, z:G.z, value:1200 }); g.after(.7, () => g.sound.event?.('alarm', { key:k, on:true, ...at, k:.7 })); g.after(RING, () => g.sound.event?.('alarm', { key:k, on:false })); return true;
  }
  /** nothing stops a body or a bullet where the glass was */
  clear(R, h) { R.m.hits.forEach((q, i) => { if (q.front === h && q.mat === 'glass') R.cols[i].setEnabled(false); }); }
  // ------------------------------------------------------------------ lamps
  /** the lamp whose head the line meets within s metres: { n, K, i, x, y, z }, null = none */
  lamp(x, y, z, dx, dy, dz, s) {
    const g = this.g, L = g.props?.k, B = this.b ||= {}; if (!L || dy < .015) return null; let bu = s+.5, found = false; for (const n in HEADS) { const [hy, r] = HEADS[n], R = (n === 'lampH' ? 1 : .34)**2; for (const K of L[n] || []) for (let t = 0; t < s+8; t += 14) g.fields.near(K, x+dx*t, z+dz*t, 10, i => { const T = K.items[i], sn = Math.sin(T.yaw), c = Math.cos(T.yaw); for (let k = 0; k < (n === 'lamp' && T.vv ? 2 : 1); k++) { const a = n === 'lampH' ? 0 : k ? -r : r, X = T.x+sn*a-x, Y = T.y+hy-y, Z = T.z+c*a-z, u = X*dx+Y*dy+Z*dz; if (u < 0 || u > bu || (X-dx*u)**2+(Y-dy*u)**2+(Z-dz*u)**2 > R) continue; bu = u; found = true; B.n = n; B.K = K; B.i = i; B.x = X+x; B.y = Y+y; B.z = Z+z; } }); } return found ? B : null;
  }
  /** a bullet flies this way: is there a lamp in it? */
  lamps(x, y, z, dx, dy, dz, s) { const L = this.lamp(x, y, z, dx, dy, dz, s); if (L) this.out(L.n, L.K, L.i); return !!L; }
  /** one lamp goes out: a dark copy takes its place, its light leaves the map of the street */
  out(n, K, i) {
    const g = this.g, T = K.items[i], [hy, r, own] = HEADS[n], Q = g.quarters.at(T.x, T.z), O = Q?.own[own], L = Q?.own.light, s = Math.sin(T.yaw), c = Math.cos(T.yaw), a = n === 'lampH' ? 0 : r, at = { x:T.x+s*a, y:T.y+hy, z:T.z+c*a }; if (!O?.K) return; this.C.play('glass.break', at, .8); g.particles.emit('glass', at.x, at.y, at.z, 12, [0, -.4, 0], 1.1, { fall:hy }); g.particles.emit('spark', at.x, at.y, at.z, 9, [0, .6, 0], 1.6);
    const key = n+(T.vv || 0), lv = this.dark.get(key) || g.props.shapes(n, T.vv || 0).map(q => ({ far:q.far, parts:q.parts.map(p => ({ ...p, mat:p.mat === g.props.glow ? g.props.mat : p.mat })) })); this.dark.set(key, lv); const D = g.fields.add(n, [T], lv, { rad:K.rad, top:K.top }); O.K.push(D); g.fields.hide(K, i); for (const e of g.phys.scells.get(Math.floor(T.x/64)*4096+Math.floor(T.z/64))?.l || []) if (e.o.K === K && e.o.i === i) { e.o.K = D; e.o.i = 0; }
    if (L) { const p = n === 'lamp' ? 1.5 : 0, j = L.findIndex(l => Math.abs(l[0]-T.x-s*p) < .3 && Math.abs(l[1]-T.z-c*p) < .3); if (j >= 0) { const [l] = L.splice(j, 1); g.nights.pool(l, -1); g.nights.show(l[0]-l[2], l[1]-l[2], l[0]+l[2], l[1]+l[2]); } }
  }
}
