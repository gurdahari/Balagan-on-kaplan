// Ways through the city for missions: along the lanes for vehicles, along the pavements for people, and smooth speed profiles for computer drivers.
import { clamp, dist2 } from '../core/util.js';
/** shortest way for somebody on foot -> [[x,y,z],...]; straight when the goal is close or no pavement is near */
export function walk(g, x0, z0, x1, z1) {
  const G = g.graph, T = (x, z) => g.city.T(x, z)+.15, line = [[x0, T(x0, z0), z0], [x1, T(x1, z1), z1]], D = Math.hypot(x1-x0, z1-z0); if (D < 22) return line;
  const near = (x, z) => { let b = -1, bd = 1e9; for (let r = 1; r < 5 && b < 0; r++) for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) for (const n of G.pcell.get(G.key(x+i*32, z+j*32)) || []) { const d = dist2(G.pn[n].x, G.pn[n].z, x, z); if (d < bd && G.pn[n].e.length) { bd = d; b = n; } } return b; };
  const a = near(x0, z0), b = near(x1, z1); if (a < 0 || b < 0) return line; const N = G.pn, E = N[b], best = new Map([[a, 0]]), prev = new Map(), open = new Heap(); open.push(a, 0); let hit = false, k = 0;
  while (open.n && k++ < 9000) { const n = open.pop(); if (n === b) { hit = true; break; } const p = N[n], gn = best.get(n); for (const e of p.e) { const q = N[e.to], c = gn+Math.hypot(q.x-p.x, q.z-p.z)*(e.t ? 1.15 : 1); if (c < (best.get(e.to) ?? 1e9)) { best.set(e.to, c); prev.set(e.to, n); open.push(e.to, c+Math.hypot(q.x-E.x, q.z-E.z)); } } }
  if (!hit) return line; const L = []; for (let n = b; n !== undefined; n = prev.get(n)) L.unshift([N[n].x, T(N[n].x, N[n].z), N[n].z]);
  // no way back at either end: leave out corners that lie behind
  while (L.length > 1 && dist2(L[1][0], L[1][2], x0, z0) < dist2(L[1][0], L[1][2], L[0][0], L[0][2])*1.05) L.shift(); while (L.length > 1 && dist2(L.at(-2)[0], L.at(-2)[2], x1, z1) < dist2(L.at(-2)[0], L.at(-2)[2], L.at(-1)[0], L.at(-1)[2])*1.05) L.pop();
  return [line[0], ...L, line[1]];
}
class Heap { constructor() { this.a = []; } get n() { return this.a.length; } push(v, f) { const a = this.a; let i = a.length; a.push([f, v]); while (i) { const p = (i-1) >> 1; if (a[p][0] <= a[i][0]) break; [a[p], a[i]] = [a[i], a[p]]; i = p; } } pop() { const a = this.a, t = a[0], e = a.pop(); if (a.length) { a[0] = e; let i = 0; for (;;) { let c = i*2+1; if (c >= a.length) break; if (c+1 < a.length && a[c+1][0] < a[c][0]) c++; if (a[i][0] <= a[c][0]) break; [a[c], a[i]] = [a[i], a[c]]; i = c; } } return t[1]; } }
/** nobody is sent through the army base in the Kirya: its roads cost as much as three kilometres more */
export function closed(g) { const In = (x, y, P) => { let c = false; for (let i = 0, j = P.length-1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0]-P[i][0])*(y-P[i][1])/(P[j][1]-P[i][1])+P[i][0]) c = !c; return c; }; for (const l of g.graph.links) { const p = g.graph.at(l, l.len/2, 0); if ((g.city.meta.mil || []).some(P => In(p.x, -p.z, P))) l.toll = 3000; } }
/** way for a vehicle through a list of points [[x,z],...] -> polyline along the lanes */
export function drive(g, pts, y0, dir, o) { let out = []; for (let i = 1; i < pts.length; i++) { const [a, b] = pts[i-1], [c, d] = pts[i], L = out.length > 1 ? { x:out.at(-1)[0]-out.at(-2)[0], z:out.at(-1)[2]-out.at(-2)[2] } : dir, m = L ? Math.hypot(L.x, L.z) || 1 : 1, r = g.graph.route(a, b, c, d, i === 1 ? y0 : undefined, L && { x:L.x/m, z:L.z/m }, o); if (!r) return out.length ? out : null; out = out.concat(out.length ? r.pts.slice(1) : r.pts); } return out; }
/** nothing solid between two places near each other: three rays at the height of a bumper, and no storey between them */
export function open(g, x0, y0, z0, x1, z1) { const dx = x1-x0, dz = z1-z0, l = Math.hypot(dx, dz), y1 = g.city.T(x1, z1); if (l < 2) return true; if (Math.abs(y1-y0) > 2.6) return false; const ux = dx/l, uz = dz/l; for (const o of [0, 1.25, -1.25]) if (g.phys.cast(x0+uz*o, y0+.85, z0-ux*o, ux, (y1-y0)/l, uz, Math.max(.5, l-1.6)) !== Infinity) return false; return true; }
/** the way a driver is shown: along the streets, and straight on as soon as the goal is near, in front of him and in sight */
export function show(g, v, x, z) { const d = Math.hypot(x-v.x, z-v.z); if (d < 70 && ((x-v.x)*v.fx+(z-v.z)*v.fz > -.25*d || d < 22) && open(g, v.x, v.y, v.z, x, z)) return [[v.x, v.y, v.z], [x, g.city.T(x, z), z]]; const at = o => drive(g, [[v.x-v.fz*o, v.z+v.fx*o], [x, z]], v.y, { x:v.fx, z:v.fz }, DETOUR); let P = at(0); if (!P) return null;
  // a long way round for a short distance: the street beside this one (service lane, other side of a strip of trees) may lead there
  let L = length(P); if (L > d*3+200) for (const o of [9, -9, 17, -17]) { const Q = at(o), l = Q ? length(Q)+90 : 1e9; if (l < L && open(g, v.x, v.y, v.z, Q[0][0], Q[0][2])) { P = Q; L = l; } }
  return [...lane(cut(g, P), v), [x, 0, z]];
}
/** a player may use a small one-way street backwards when that saves him this many metres */
const DETOUR = { back:250 };
/** asphalt all the way: no strip of grass, no pavement */
const paved = (g, a, b) => { const n = Math.ceil(Math.hypot(b[0]-a[0], b[2]-a[2])/1.5); for (let i = 0; i <= n; i++) { const s = g.ground?.surface(a[0]+(b[0]-a[0])*i/n, a[2]+(b[2]-a[2])*i/n); if (s > 1 && s !== 35) return false; } return true; };
/** the net leads round every island of a big junction: straight across where nothing stands in between */
function cut(g, P) {
  const S = [0]; for (let i = 1; i < P.length; i++) S.push(S[i-1]+Math.hypot(P[i][0]-P[i-1][0], P[i][2]-P[i-1][2])); const out = [];
  for (let i = 0; i < P.length; i++) { out.push(P[i]); let b = 0; for (let j = i+2; j < P.length && S[j]-S[i] < 130; j++) { const d = Math.hypot(P[j][0]-P[i][0], P[j][2]-P[i][2]); if (d < 20 && S[j]-S[i] > Math.max(40, d*3.2) && Math.abs(P[j][1]-P[i][1]) < 1) b = j; } if (b && paved(g, P[i], P[b]) && open(g, P[i][0], P[i][1], P[i][2], P[b][0], P[b][2])) i = b-1; }
  return out;
}
/** the line begins at the car and stays in his lane as long as the street goes straight on */
function lane(P, v) {
  let b = 1e9, i0 = -1, nx = 0, nz = 0, o = 0; for (let k = 1; k < P.length && k < 24; k++) { const a = P[k-1], c = P[k], dx = c[0]-a[0], dz = c[2]-a[2], l = Math.hypot(dx, dz); if (l < .5) continue; const t = clamp(((v.x-a[0])*dx+(v.z-a[2])*dz)/(l*l), k === 1 ? -14/l : 0, 1), ex = v.x-a[0]-dx*t, ez = v.z-a[2]-dz*t, d = Math.hypot(ex, ez); if (d < b) { b = d; i0 = t < 0 ? 0 : k; nx = dz/l; nz = -dx/l; o = ex*nx+ez*nz; } }
  if (i0 < 0 || b > 7 || nx*v.fz-nz*v.fx < .9) return P; // links of the net meet with small steps to the side: only every fifth metre counts
  const K = []; let x = v.x-nx*o, z = v.z-nz*o, L = 0, e = i0; for (let k = i0; k < P.length; k++) { const dx = P[k][0]-x, dz = P[k][2]-z, l = Math.hypot(dx, dz); if (l < 5) continue; if ((dx*v.fx+dz*v.fz)/l < (l < 9 ? .86 : .94)) break; L += l; K.push([k, L]); x = P[k][0]; z = P[k][2]; e = k; }
  if (!K.length) return P; return [[v.x, v.y, v.z], ...K.map(([k, s]) => { const w = clamp((L-s)/22, 0, 1); return [P[k][0]+nx*o*w, P[k][1], P[k][2]+nz*o*w]; }), ...P.slice(e+1)];
}
export const length = P => { let L = 0; for (let i = 1; i < P.length; i++) L += Math.hypot(P[i][0]-P[i-1][0], P[i][2]-P[i-1][2]); return L; };
/** even spacing, rounded corners and the speed that every bend allows: { P:[[x,y,z,v]], S } */
export function track(P, o = {}) {
  const ds = 3, lat = o.lat || 4.2, brake = o.brake || 4.5, top = o.top || 14; let Q = []; for (let i = 0; i < P.length; i++) if (!Q.length || dist2(P[i][0], P[i][2], Q.at(-1)[0], Q.at(-1)[2]) > .25) Q.push(P[i]); if (Q.length < 2) return null;
  const even = L => { const out = [L[0]]; let left = ds; for (let i = 1; i < L.length; i++) { let a = L[i-1]; const b = L[i]; let d = Math.hypot(b[0]-a[0], b[2]-a[2]); while (d >= left) { const t = left/d; a = [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t]; out.push(a); d -= left; left = ds; } left -= d; } out.push(L.at(-1)); return out; };
  Q = even(Q); for (let k = 0; k < 3; k++) { const R = [Q[0]]; for (let i = 1; i < Q.length-1; i++) R.push([0,1,2].map(j => Q[i-1][j]*.25+Q[i][j]*.5+Q[i+1][j]*.25)); R.push(Q.at(-1)); Q = R; }
  const n = Q.length, V = new Float32Array(n).fill(top); for (let i = 2; i < n-2; i++) { const a = Q[i-2], b = Q[i], c = Q[i+2], x1 = b[0]-a[0], z1 = b[2]-a[2], x2 = c[0]-b[0], z2 = c[2]-b[2], l = (Math.hypot(x1, z1)+Math.hypot(x2, z2))/2 || 1, k = Math.abs(Math.atan2(x1*z2-z1*x2, x1*x2+z1*z2))/l; if (k > .002) V[i] = Math.min(top, Math.max(3.2, Math.sqrt(lat/k))); } V[n-1] = o.end ?? 0;
  for (let i = n-2; i >= 0; i--) V[i] = Math.min(V[i], Math.sqrt(V[i+1]**2+2*brake*Math.hypot(Q[i+1][0]-Q[i][0], Q[i+1][2]-Q[i][2]))); const S = [0]; for (let i = 1; i < n; i++) S.push(S[i-1]+Math.hypot(Q[i][0]-Q[i-1][0], Q[i][2]-Q[i-1][2])); return { P:Q, V, S, len:S[n-1], n };
}
/** nearest index on a track, searching forward from i */
export function along(K, x, z, i, w = 14) { let b = i, bd = 1e9; for (let k = Math.max(0, i-3); k < Math.min(K.n, i+w); k++) { const d = dist2(K.P[k][0], K.P[k][2], x, z); if (d < bd) { bd = d; b = k; } } return [b, Math.sqrt(bd)]; }
export const ahead = (K, i, d) => { const s = K.S[i]+d; let k = i; while (k < K.n-1 && K.S[k] < s) k++; return k; };

