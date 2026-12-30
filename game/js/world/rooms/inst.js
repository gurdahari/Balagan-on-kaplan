// Institutions of the real city (data/institutions.js) become fronts one can enter: the same machinery as for the real shops, only the house belongs to them.
// Used by buildings.js (records) and tools/rooms/settle.mjs.
import { LIST } from '../../../data/institutions.js';
import { ROOM } from '../../../data/town.js';
/** kinds of rooms that are finished: only these get a door (add a kind, then run tools/rooms/settle.mjs) */
export const READY = ['synagogue','youth','school','community','healthfund','post','bureau','library','theatre','museum','pharm','gallery'];
/** distance of a point from the edge a-b */
const off = (x, z, a, c) => { const ux = c[0]-a[0], uz = c[1]-a[1], t = Math.max(0, Math.min(1, ((x-a[0])*ux+(z-a[1])*uz)/(ux*ux+uz*uz || 1))); return Math.hypot(x-a[0]-ux*t, z-a[1]-uz*t); };
/** rows like those of places.json: [house number, x, y north, kind, he, en, weight, record]. A house with full:1 loses its invented shops and gets a street front at the gate. own = only those that own their house (first round of settle.mjs) */
export function institutions(houses, places = [], kinds = [], own) {
  const by = new Map(), out = []; for (const B of houses) if (B.mid && B.play && !B.lm && !B.skip && !B.on) (by.get(B.mid) || by.set(B.mid, []).get(B.mid)).push(B);
  for (const q of LIST) {
    const room = ROOM[q.k]; if (!room || !READY.includes(room) || q.sea || !q.b?.length || q.in && !/^(synagogue|youth|post|library)$/.test(room)) continue; const [x, y] = q.g || [q.x, q.y], z = -y;
    if ((room === 'pharm' || room === 'gallery') && places.some(p => kinds[p[3]] === room && Math.hypot(p[1]-x, p[2]-y) < 40)) continue;
    let B = null, bd = 25; for (const m of q.b) for (const b of by.get(m) || []) b.rings[0].forEach((a, i, r) => { const d = off(x, z, a, r[(i+1)%r.length]); if (d < bd) { bd = d; B = b; } }); if (!B || B.f >= 9 || (q.k === 'embassy' || q.k === 'org') && (B.f > 5 || B.com)) continue;
    if (B.inst || own && !q.full) continue; B.inst = q; let at = null; if (q.full) { B.full = q; at = front(B, x, z, q.g); } out.push([B.mid, at ? at[0] : x, at ? -at[1] : y, room, q.he, q.en || '', 200, q, B]);
  }
  return out;
}
/** the house belongs to the institution: the wall at the gate, long and turned to it, counts as a wall at the street (2 in the list of edges). Gives the place of the door on it */
function front(B, x, z, g) {
  const r = B.rings[0], n = r.length, E = B.edges[0], area = r.reduce((s, a, i) => { const c = r[(i+1)%n]; return s+a[0]*c[1]-c[0]*a[1]; }, 0), sg = area > 0 ? 1 : -1, W = [];
  r.forEach((a, i) => { const c = r[(i+1)%n], l = Math.hypot(c[0]-a[0], c[1]-a[1]) || 1, nx = sg*(c[1]-a[1])/l, nz = -sg*(c[0]-a[0])/l; if (E[i] === 1) return; let w = W.find(w => w.nx*nx+w.nz*nz > .97 && Math.abs((a[0]-w.x)*w.nx+(a[1]-w.z)*w.nz) < .6); if (!w) W.push(w = { x:a[0], z:a[1], nx, nz, l:0, d:99, on:0, I:[] }); w.l += l; w.d = Math.min(w.d, off(x, z, a, c)); w.on |= E[i] === 2; w.I.push(i); });
  const fit = w => (g ? Math.max(-.3, w.nx*g[2]-w.nz*g[3])*6 : 0)+Math.min(w.l, 12)*.9-w.d+(w.on ? 2 : 0)-(w.l < 3.5 ? 9 : 0); const w = W.sort((a, b) => fit(b)-fit(a))[0]; if (!w) return null;
  // along the wall: the point nearest to the gate, not at the very corner
  let b = null, bd = 1e9; for (const i of w.I) { E[i] = 2; const a = r[i], c = r[(i+1)%n], l = Math.hypot(c[0]-a[0], c[1]-a[1]) || 1, m = Math.min(l/2, 2.4), t = Math.max(m, Math.min(l-m, ((x-a[0])*(c[0]-a[0])+(z-a[1])*(c[1]-a[1]))/l))/l, q = [a[0]+(c[0]-a[0])*t, a[1]+(c[1]-a[1])*t], d = Math.hypot(q[0]-x, q[1]-z)-Math.min(l, 6); if (d < bd) { bd = d; b = q; } } return b.map(v => Math.round(v*100)/100);
}
