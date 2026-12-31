// What a bullet breaks in the street: the head of a street lamp. It is whole again when the quarter is loaded anew. Windows, fronts and walls: fx/damage.js.
/** street lamps: height of the light above the foot, how far out it hangs on the arm, list of the quarter that keeps the post */
const HEADS = { lamp:[8.74, 1.84, 'props'], lamp2:[4.34, 0, 'props'], pole:[7.28, 1.62, 'props'], lampH:[20.9, .5, 'masts'] };
export class Panes {
  constructor(C) { this.C = C; this.g = C.g; this.dark = new Map(); }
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
