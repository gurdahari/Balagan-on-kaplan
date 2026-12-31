// What belongs to a junction with traffic lights: which crossings its lights rule, where the lamps for people on foot and across the junction stand, green waves, the hours when it only flashes amber.
import { hash } from '../core/util.js';
import { WAVES, NIGHT, CAMERA } from '../../data/signals.js';
const cut = (ax, az, bx, bz, p, q) => { const rx = bx-ax, rz = bz-az, sx = q[0]-p[0], sz = q[2]-p[2], d = rx*sz-rz*sx; if (Math.abs(d) < 1e-6) return null; const t = ((p[0]-ax)*sz-(p[2]-az)*sx)/d, u = ((p[0]-ax)*rz-(p[2]-az)*rx)/d; return t >= 0 && t <= 1 && u >= 0 && u <= 1 ? [t, u] : null; };
/** the direction of a street at a junction gives its phase: that of the approach which lies most parallel */
function phase(G, sig, dx, dz) { let b = 0, bw = -1; for (const l of G.inSig[sig]) { const e = G.at(l, l.len, 0, {}), w = Math.abs(e.dx*dx+e.dz*dz); if (w > bw) { bw = w; b = l.ph; } } return b; }
/** every crossing within reach of a junction with lights obeys them. Gives the list [{ a, b (corners of the pavement graph), sig, ph (phase of the road that is crossed) }] and writes sig and kind into the graph */
export function crossings(G) {
  G.inSig = G.sig.map(() => []); for (const l of G.links) if (l.sig >= 0) G.inSig[l.sig].push(l); const L = [];
  G.pn.forEach((n, i) => { for (const e of n.e) { if (!e.t || e.to < i) continue; const m = G.pn[e.to]; let sig = e.s, ph = -1, bd = 1e9; for (const l of G.near((n.x+m.x)/2, (n.z+m.z)/2, 32)) { const out = G.nodes[l.a].sig; if (l.sig < 0 && out < 0 || sig >= 0 && e.s >= 0 && l.sig !== sig && out !== sig) continue; for (let k = 0; k < l.P.length-1; k++) { const p = l.P[k], q = l.P[k+1], x = cut(n.x, n.z, m.x, m.z, p, q); if (!x) continue; const s = l.S[k]+(l.S[k+1]-l.S[k])*x[1], a = l.len-s; if (l.sig >= 0 && a < 26 && a < bd) { bd = a; sig = l.sig; ph = l.ph; } if (out >= 0 && s < 26 && s < bd) { bd = s; sig = out; ph = G.inSig[out].length ? phase(G, out, (q[0]-p[0])/(l.S[k+1]-l.S[k] || 1), (q[2]-p[2])/(l.S[k+1]-l.S[k] || 1)) : 0; } } }
    if (sig < 0) continue; if (ph < 0) ph = e.t === 1 ? 0 : 1; const r = m.e.find(q => q.to === i && q.t); for (const q of [e, r]) if (q) { q.s = sig; q.t = ph === 0 ? 1 : 2; } L.push({ a:i, b:e.to, sig, ph }); } });
  return L;
}
/** the second light of an approach stands across the junction, where whoever waits in front looks anyway: [{ l, n (the street straight on, or null), a (end of the approach) }] */
export function repeaters(G) {
  const L = []; for (const l of G.links) {
    if (l.sig < 0 || l.len < 12) continue; let n = l, way = l.len-(l.stop || l.len-3); for (let k = 0; k < 4 && n; k++) { const e = G.at(n, n.len, 0, {}); let b = null, bw = .6; for (const q of n.next) { const s = G.at(q, Math.min(4, q.len/2), 0, {}), w = Math.abs(Math.atan2(Math.sin(s.yaw-e.yaw), Math.cos(s.yaw-e.yaw))); if (w < bw) { bw = w; b = q; } } n = b; if (!n) break; if (n.len > 18 && G.nodes[n.b].sig !== l.sig || n.len > 40) break; way += n.len; if (way > 58) n = null; }
    const a = n ? G.at(n, 8, n.mid+n.w/2+.6, {}) : G.at(l, l.len, 0, {}), t = G.at(l, Math.max(0, (l.stop || l.len-3)-7), l.off[l.off.length-1], {}); if (!n) { a.x += a.dx*10; a.z += a.dz*10; } if (way < 62) L.push({ l, n, way, x:a.x, z:a.z, dx:a.dx, dz:a.dz, tx:t.x, tz:t.z });
  } return L;
}
/** green waves: whoever drives with the wave meets green at every junction. pm = the direction of the afternoon */
export function coordinate(G, pm = false) {
  const done = new Set(); for (const w of WAVES) {
    const L = []; G.sig.forEach((s, i) => { const I = G.inSig[i].filter(l => w.names.includes(G.names[l.name]?.[0])); if (!I.length || done.has(i)) return; const e = G.at(I[0], I[0].len, 0, {}); L.push({ i, x:e.x, z:e.z, ph:I.filter(l => l.ph === 0).length*2 >= I.length ? 0 : 1 }); });
    const d = pm ? w.pm : w.am, k = { n:q => q.z, s:q => -q.z, e:q => -q.x, w:q => q.x }[d]; L.sort((a, b) => k(b)-k(a)); let m = 0; L.forEach((q, j) => { if (j) m += Math.hypot(q.x-L[j-1].x, q.z-L[j-1].z); const s = G.sig[q.i]; s.t = (q.ph ? s.G[0]+6 : 0)-m/w.v+2; done.add(q.i); });
  }
}
/** does this junction sleep now? */
export function asleep(G, i, day, h) { if (h >= NIGHT.to || h < (day === 5 || day === 6 || day === 0 ? NIGHT.late : NIGHT.from)) return false; const s = G.sig[i]; return !(s.big ??= G.inSig[i].some(l => NIGHT.big.includes(l.cls) || l.off.length > 2)); }
/** junctions with a camera for red lights, by the names of the two streets that meet there: sig.cam */
export function cameras(G) { G.inSig.forEach((L, i) => { const N = new Set(L.map(l => G.names[l.name]?.[0])); G.sig[i].cam = CAMERA.some(p => p.every(n => N.has(n))); }); }
