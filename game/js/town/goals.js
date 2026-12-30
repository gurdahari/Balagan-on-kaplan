// Where the people in the streets go: real doors of shops, houses, offices and institutions round the player, each with the shortest way to it from everywhere.
import { GOALS, TYPES } from '../../data/rhythm.js';
import { LIST } from '../../data/institutions.js';
const KEYS = Object.keys(GOALS), dayKey = d => d === 4 ? 't' : d === 5 ? 'f' : d === 6 ? 's' : 'w';
const TO = Object.fromEntries(Object.entries(TYPES).map(([k, t]) => [k, t.to.split(' ').map(q => { const [a, b] = q.split(':'); return [a, +b || 1]; })]));
export class Goals {
  constructor(g, ways, city) {
    this.g = g; this.ways = ways; this.all = {}; this.pool = {}; this.list = []; this.tick = 0;
    for (const k of KEYS) { const G = GOALS[k], L = this.all[k] = []; this.pool[k] = []; if (G.shops) { const S = new Set(G.shops.split(' ')); for (const s of city?.shops || []) if (S.has(s.kind)) L.push([s.x, s.z, 1]); } if (G.houses) { const S = new Set(G.houses.split(' ')); for (const h of city?.houses || []) if (S.has(h[3])) L.push([h[0], h[1], h[3] === 'tower' ? 5 : 1]); } if (G.inst) { const S = new Set(G.inst.split(' ')); for (const q of LIST) if (S.has(q.k)) L.push([q.g ? q.g[0] : q.x, -(q.g ? q.g[1] : q.y), q.full ? 1.5 : 1]); } if (G.at) for (const p of G.at) L.push([p[0], -p[1], 1]); }
  }
  /** is this kind of place open? */
  open(k, day, h) { const o = GOALS[k].open; if (!o) return true; const t = (d, H) => { const q = o[dayKey(d)] === undefined ? o.w : o[dayKey(d)]; return q && H >= q[0] && H < q[1]; }; return t(day, h) || t((day+6)%7, h+24); }
  /** keeps some goals of every kind round the player; those far behind go. all = everything at once, otherwise one new goal per call */
  refresh(P, R, all, day, h) {
    const W = this.ways; for (let i = this.list.length-1; i >= 0; i--) { const q = this.list[i], d = Math.hypot(q.x-P.x, q.z-P.z); if (d > GOALS[q.k].far+R*1.5 || all && !q.T.done) { q.T.off = true; q.off = true; this.list.splice(i, 1); const L = this.pool[q.k]; L.splice(L.indexOf(q), 1); } }
    const n = all ? KEYS.length : 6; for (let i = 0; i < n; i++) { const k = KEYS[all ? i : (this.tick++)%KEYS.length], G = GOALS[k], L = this.pool[k]; if (k === 'stop') { this.stops(P, R); } const A = this.all[k]; if (!this.open(k, day, h) && L.length > 1) continue; for (let e = 0; L.length < G.n && e < (all ? 24 : 6); e++) { const c = this.choose(A, P, G.far, L); if (!c) break; const node = W.near(c[0], c[1], 90); if (node < 0) { c[3] = 1; continue; } const d = Math.hypot(c[0]-P.x, c[1]-P.z), q = { k, x:c[0], z:c[1], node, stay:G.stay || null, T:W.tree(node, (d+R)*1.42+90), src:c, far:G.far }; L.push(q); this.list.push(q); if (!all) return; } }
  }
  stops(P, R) { const S = this.g.props?.all('busstop') || []; if (this.nst === S.length && this.sx === P.x) return; this.nst = S.length; this.sx = P.x; this.all.stop = S.map(b => b.go ||= [b.x+Math.sin(b.yaw)*.9, b.z+Math.cos(b.yaw)*.9, 1]); }
  /** one of the candidates, the nearer the likelier, none that is taken already */
  choose(A, P, far, L) { let b = null, bw = 0; for (let i = 0, n = Math.min(A.length, 60); i < n; i++) { const c = A[Math.floor(Math.random()*A.length)]; if (c[3]) continue; const d = Math.hypot(c[0]-P.x, c[1]-P.z); if (d > far) continue; const w = c[2]*(.25+Math.random())*(1.15-d/far); if (w > bw && !L.some(q => q.src === c || (q.x-c[0])**2+(q.z-c[1])**2 < 90)) { bw = w; b = c; } } return b; }
  /** a goal for somebody of a kind who stands at a node; not the one he comes from */
  pick(type, n, day, h, not) {
    const L = TO[type] || TO.home; let b = null, bw = 0; for (const [k, w] of L) { if (!this.open(k, day, h)) continue; for (const q of this.pool[k]) { if (q === not || !q.T.done) continue; const d = q.T.d[n]; if (d > 60000 || d < 25 || d > q.far*1.7) continue; const v = w/GOALS[k].n*(.15+Math.random())*(1.25-d/(q.far*1.8)); if (v > bw) { bw = v; b = q; } } } return b;
  }
}
