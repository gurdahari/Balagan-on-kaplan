// The way to every door stays free: lamps, trees, hydrants, bus stops and parked bikes that stand in front of a shop door in the municipal data (it is only exact
// to about a metre) are moved aside before anything is built from them.
import { FRONT } from './plan.js';
import { COL } from '../props.js';
const PAVED = new Set([2,3,4,8,12,34,35]), key = (x, z) => Math.floor(x/8)*8192+Math.floor(z/8);
/** doors of all fronts: { x, z = middle of the door at the wall, nx, nz = to the street, w = half width } */
export const lanes = b => (b.gates || []).filter(G => FRONT[G.o.name]).map(G => { const D = FRONT[G.o.name].doors.flatMap(d => [d[0], d[1]]).map(v => v*G.o.sx), m = (Math.min(...D)+Math.max(...D))/2; return { x:G.x+m*G.nz, z:G.z-m*G.nx, nx:G.nx, nz:G.nz, w:Math.min((Math.max(...D)-Math.min(...D))/2, .5) }; });
/** changes the positions in the city's own list, so everybody who reads it (props, plants, stops) sees the same */
export function clearDoors(city, ground, b) {
  const buf = city.buf, pp = buf.pp, L = lanes(b), cell = new Map(); let moved = 0; const left = [];
  for (const l of L) { const k = key(l.x, l.z); (cell.get(k) || cell.set(k, []).get(k)).push(l); }
  // half sizes along and away from the wall; turned things take a little more
  const size = (c, yaw, l) => { if (c.length === 2) return [c[0], c[0]]; const s = Math.sin(yaw-Math.atan2(l.nx, l.nz)), k = Math.cos(yaw-Math.atan2(l.nx, l.nz)), a = Math.abs(s), e = Math.abs(k); return [c[0]*e+c[2]*a, c[0]*a+c[2]*e]; };
  const hit = (x, z, c, yaw) => { const i0 = Math.floor(x/8), j0 = Math.floor(z/8); let best = null, d0 = 9; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const l of cell.get((i0+i)*8192+j0+j) || []) { const dx = x-l.x, dz = z-l.z, u = dx*l.nz-dz*l.nx, v = dx*l.nx+dz*l.nz; if (v < -.6 || v > 4) continue; const [a, e] = size(c, yaw, l); if (Math.abs(u) < l.w+.32+a && v-e < 1.85) { const d = Math.abs(u)+v; if (d < d0) { d0 = d; best = l; } } } return best; };
  for (const [name, off, n] of city.meta.props) {
    const C = name === 'tree' ? [.35, 1] : COL[name] === 'stop' ? [2.1, 1.2, .72] : COL[name]; if (!C) continue;
    for (let i = off; i < off+n; i++) {
      const x = pp[i*2]/20, z = -pp[i*2+1]/20, k = Math.round(buf.pa[i*2]/1000), yaw = Math.PI/2+buf.pa[i*2]/1000; if (name === 'tree' && k > 6) continue; const l = hit(x, z, C, yaw); if (!l) continue; let done = false; const v0 = (x-l.x)*l.nx+(z-l.z)*l.nz, need = Math.max(0, size(C, yaw, l)[1]+.12-v0);
      search: for (let r = .25; r < 3.3; r += .25) for (const a of [0, Math.PI, .6, Math.PI-.6, 1.1, Math.PI-1.1, 1.571]) { const u = Math.cos(a)*r, v = Math.max(need, Math.sin(a)*r), X = x+u*l.nz+v*l.nx, Z = z-u*l.nx+v*l.nz; if (!PAVED.has(ground.surface(X, Z)) || hit(X, Z, C, yaw)) continue; pp[i*2] = Math.round(X*20); pp[i*2+1] = Math.round(-Z*20); done = true; moved++; break search; }
      if (!done) left.push([name, i]);
    }
  }
  return { moved, left };
}
