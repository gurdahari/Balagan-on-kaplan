// Institutions of the real city (data/institutions.js) become fronts one can enter: the same machinery as for the real shops, only the house belongs to them.
// Used by buildings.js (records) and tools/rooms/settle.mjs.
import { LIST } from '../../../data/institutions.js';
import { ROOM } from '../../../data/town.js';
/** kinds of rooms that are finished: only these get a door (add a kind, then run tools/rooms/settle.mjs) */
export const READY = [];
/** distance of a point from the edge a-b */
const off = (x, z, a, c) => { const ux = c[0]-a[0], uz = c[1]-a[1], t = Math.max(0, Math.min(1, ((x-a[0])*ux+(z-a[1])*uz)/(ux*ux+uz*uz || 1))); return Math.hypot(x-a[0]-ux*t, z-a[1]-uz*t); };
/** rows like those of places.json: [house number, x, y north, kind, he, en, weight, record]. A house with full:1 loses its invented shops and gets a street front at the gate */
export function institutions(houses, places = [], kinds = []) {
  const by = new Map(), out = []; for (const B of houses) if (B.mid && B.play && !B.lm && !B.skip && !B.on) (by.get(B.mid) || by.set(B.mid, []).get(B.mid)).push(B);
  for (const q of LIST) {
    const room = ROOM[q.k]; if (!room || !READY.includes(room) || q.sea || !q.b?.length || q.in && !/^(synagogue|youth|post|library)$/.test(room)) continue; const [x, y] = q.g || [q.x, q.y], z = -y;
    if ((room === 'pharm' || room === 'gallery') && places.some(p => kinds[p[3]] === room && Math.hypot(p[1]-x, p[2]-y) < 40)) continue;
    let B = null, bd = 25; for (const m of q.b) for (const b of by.get(m) || []) b.rings[0].forEach((a, i, r) => { const d = off(x, z, a, r[(i+1)%r.length]); if (d < bd) { bd = d; B = b; } }); if (!B || B.f >= 9 || (q.k === 'embassy' || q.k === 'org') && (B.f > 5 || B.com)) continue;
    if (q.full) { B.full = q; front(B, x, z, q.g); } if (B.inst) continue; B.inst = q; out.push([B.mid, x, y, room, q.he, q.en || '', 200, q, B]);
  }
  return out;
}
/** the walls at the gate count as walls at the street: 2 in the list of edges */
function front(B, x, z, g) {
  const r = B.rings[0], n = r.length, E = B.edges[0], L = r.map((a, i) => { const c = r[(i+1)%n], l = Math.hypot(c[0]-a[0], c[1]-a[1]) || 1; return { i, l, d:off(x, z, a, c), nx:(c[1]-a[1])/l, nz:-(c[0]-a[0])/l }; }), area = r.reduce((s, a, i) => { const c = r[(i+1)%n]; return s+a[0]*c[1]-c[0]*a[1]; }, 0), sg = area > 0 ? 1 : -1; if (L.some(e => E[e.i] === 2 && e.d < 9 && e.l > 3.4)) return;
  const fit = e => (g ? Math.max(-.3, sg*(e.nx*g[2]-e.nz*g[3])) : 0)*6+Math.min(e.l, 9)*.9-e.d; const b = L.filter(e => e.l > 2.9).sort((a, c) => fit(c)-fit(a))[0]; if (!b) return; for (const e of L) if (e.nx*b.nx+e.nz*b.nz > .97 && Math.abs(((r[e.i][0]-r[b.i][0])*b.nx)+((r[e.i][1]-r[b.i][1])*b.nz)) < .6) E[e.i] = 2;
}
