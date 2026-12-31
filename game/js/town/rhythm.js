// Reads data/rhythm.js: to which area a place belongs, how many people, cars and wheels there are now, and who they are.
import { AREAS, PLAIN, KINDS, COMMON, SHARE, TABLES, WHEELS, WHO, MODS, DAYS, SUNDAY, THURSDAY, LEVELS } from '../../data/rhythm.js';
import { clamp, lerp } from '../core/util.js';
const V = s => Uint8Array.from(s, c => parseInt(c, 36)), WHAT = ['walk','stand','sit','car'], EXTRA = Object.keys(COMMON), NP = PLAIN.length, C = 32;
/** what the sign z (35) means, and how much faster than the signs the numbers grow: a quiet street is really empty */
const GROW = { walk:[48, 1.6], stand:[44, 1.5], car:[28, 1.7] };
const rows = T => Object.fromEntries(Object.entries(T).map(([k, r]) => [k, V(r)])), KIND = Object.keys(KINDS), ROW = Object.fromEntries(KIND.map(k => [k, Object.fromEntries(WHAT.map(w => [w, rows(KINDS[k][w])]))])), COM = Object.fromEntries(EXTRA.map(k => [k, rows(COMMON[k])])), TAB = Object.fromEntries(Object.keys(TABLES).map(k => [k, rows(TABLES[k])])), RAD = Object.fromEntries(Object.keys(WHEELS).map(k => [k, rows(WHEELS[k])]));
const list = s => s.split(' ').map(q => { const [a, b] = q.split(':'); return [a, +b || 1]; }), WHOS = Object.fromEntries(Object.entries(WHO).map(([k, o]) => [k, Object.fromEntries(Object.entries(o).map(([d, s]) => [d, s.split('|').map(q => { const i = q.indexOf(' '), [a, b] = q.slice(0, i).split('-'); return [+a, +b, list(q.slice(i+1))]; })]))]));
/** row of a day, 0 = Sunday */
const dayOf = d => d === 4 ? 't' : d === 5 ? 'f' : d === 6 ? 's' : 'w', segment = (L, x, y) => { let b = 1e9; for (let i = 0; i+3 < L.length; i += 2) { const ax = L[i], ay = L[i+1], dx = L[i+2]-ax, dy = L[i+3]-ay, t = clamp(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)), ex = ax+dx*t-x, ey = ay+dy*t-y, d = ex*ex+ey*ey; if (d < b) b = d; } return Math.sqrt(b); };
export class Rhythm {
  constructor(g, city) { this.g = g; this.city = city; this.cells = new Map(); this.n = AREAS.length+NP; this.v = Object.fromEntries([...WHAT, ...EXTRA].map(k => [k, new Float32Array(this.n)])); this.mix = [...AREAS.map(a => a.add ? [[a.is, 1-a.add[1]*.5], [a.add[0], a.add[1]]] : [[a.is, 1]]), ...PLAIN.map(p => [[p[0], 1]])]; this.k = [...AREAS.map(a => a.k || 1), ...PLAIN.map(() => 1)]; this.who = Array(this.n); this.level = LEVELS[g.R.preset] || LEVELS.medium; this.hour = -9; this.day = -1; this.live = { alarm:0, match:0, after:0, holiday:0 }; this.t = 0; this.shops = new Map(); if (city) { for (const s of city.shops) this.put(s.x, s.z, /^(bar|wine|rest|italian|asian|burger|pizza|grill|fish|hummus|cafe|gelato|shawarma|falafel)$/.test(s.kind) ? 1 : 0); for (const h of city.houses) if (h[3] === 'office' || h[3] === 'tower') this.put(h[0], h[1], 2); } }
  put(x, z, i) { const k = Math.floor(x/48)*4096+Math.floor(z/48); let q = this.shops.get(k); if (!q) this.shops.set(k, q = [0,0,0]); q[i]++; }
  /** number of the area at a place; those nobody has described come after the named ones */
  area(x, z) {
    const k = Math.floor(x/C)*8192+Math.floor(z/C); let a = this.cells.get(k); if (a !== undefined) return a; const X = (Math.floor(x/C)+.5)*C, Y = -(Math.floor(z/C)+.5)*C; let b = 1.15; a = -1;
    AREAS.forEach((q, i) => { const d = q.at ? Math.hypot(X-q.at[0], Y-q.at[1])/(q.r+8)*.9 : segment(q.line, X, Y)/(q.w+10); if (d < b) { b = d; a = i; } });
    if (a < 0) { const i = Math.floor(X/48), j = Math.floor(-Y/48), n = [0,0,0]; for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) { const q = this.shops.get((i+u)*4096+j+v); if (q) for (let e = 0; e < 3; e++) n[e] += q[e]*(u || v ? .6 : 1); } n[0] += n[1]; a = AREAS.length+PLAIN.findIndex(p => n[0] >= p[1] && n[1] >= p[2] && n[2] >= p[3]); }
    this.cells.set(k, a); return a;
  }
  name(i) { return AREAS[i]?.id || PLAIN[i-AREAS.length][0]; }
  /** value of a row at an hour; after midnight comes the next day of the calendar */
  at(R, day, h) { const i = Math.floor(h)%24, f = h-Math.floor(h), a = R[dayOf(day)][i], b = i < 23 ? R[dayOf(day)][i+1] : R[dayOf((day+1)%7)][0]; return a+(b-a)*f; }
  /** what this day has of its own: see DAYS */
  today(day, h) {
    const C = this.g.rally?.cal, S = C?.S, n = (S?.n ?? 0)*7+day, k = (S?.seed ?? 1)%9973, L = this.live, r = i => { const x = Math.sin(n*127.1+i*311.7+k*.731)*43758.5453; return x-Math.floor(x); }; if (this.dn !== n) { this.dn = n; const D = this.mood ||= new Float32Array(this.n); for (let i = 0; i < this.n; i++) D[i] = 1+DAYS.noise*(r(i)+r(i+500)-1); const H = DAYS.hot; for (let i = 0; i < H.n[0]+r(901)*(H.n[1]-H.n[0]+1)-.001; i++) D[Math.floor(r(910+i)*AREAS.length)] *= H.k; this.game = r(777) < DAYS.match.p[day]; }
    const M = DAYS.match; L.match = this.game && h >= M.at[0] && h < M.at[1] ? 1 : 0; L.after = this.game && h >= M.at[1] && h < M.at[1]+M.after ? 1 : 0; const q = C?.on && S.plan.find(q => q.k === 'rally' && q.s < 3), T = q ? C.now : 0; L.rally = q ? T > q.a0-DAYS.rally.before && T < q.a0+.6 ? 1 : T > q.a1-2.4 && T < q.a1-2.4+DAYS.rally.late ? 1 : 0 : 0; L.quiet = !q && C?.on && day === 6 && S.plan.some(q => q.id === 'alarm') ? 1 : 0;
    if (!this.dist) { const [x, y] = DAYS.rally.at; this.dist = Float32Array.from({ length:this.n }, (_, i) => { const a = AREAS[i]; return !a ? 9e3 : a.at ? Math.hypot(a.at[0]-x, a.at[1]-y) : segment(a.line, x, y); }); }
  }
  /** the numbers of this moment for every area; called now and then */
  update(dt, force) {
    const g = this.g, S = g.sky, h = S.hours, L = this.live, d0 = g.life?.day ?? 4; if ((this.t -= dt) > 0 && !force && Math.abs(h-this.hour) < .35 && d0 === this.d0) return false; this.t = 2; this.d0 = d0; const hol = L.holiday > 0, day = hol ? 6 : g.life?.day ?? 4, rain = clamp((S.rain-.12)/.6), summer = g.rally?.year === 2023, M = summer ? MODS.summer : MODS.winter, part = h > 6 && h < 17.5 ? 0 : h >= 17.5 && h < 22.5 ? 1 : 2, jump = Math.abs(h-this.hour) > .35 && Math.abs(h-this.hour) < 23.6 || day !== this.day && Math.abs(h-this.hour) < 23; this.hour = h; this.day = day; this.season = M.table[part]; this.today(day, h); const near = i => L.rally ? Math.max(0, 1-this.dist[i]/DAYS.rally.r) : 0, RL = MODS.rally, foot = w => w === 'walk' || w === 'stand' || w === 'sit';
    const K = k => { let v = rain ? lerp(1, MODS.rain[k] ?? 1, rain) : 1; if (L.alarm) v *= MODS.alarm[k] ?? 1; if (L.match) v *= MODS.match[k] ?? 1; if (L.after) v *= MODS.after[k] ?? 1; if (hol) v *= MODS.holiday[k] ?? 1; if (M[k]) v *= M[k][part]; return v; }, sun = day === 0 ? SUNDAY.walk.find(q => h >= q[0] && h < q[1])?.[2] || 1 : 1;
    for (const w of WHAT) { const m = K(w)*(w === 'walk' ? sun : 1), A = this.v[w]; for (let i = 0; i < this.n; i++) { let s = 0; for (const [k, q] of this.mix[i]) s += this.at(ROW[k][w], day, h)*q; A[i] = w === 'sit' ? s*this.k[i]*m : GROW[w][0]*(Math.min(40, s*this.k[i])/35)**GROW[w][1]*m; if (foot(w)) A[i] *= this.mood[i]; if (L.rally && RL[w]) A[i] *= 1+(RL[w]-1)*near(i)*1.6; if (L.quiet && foot(w)) A[i] *= .55; } }
    for (const w of EXTRA) { const m = K(w), A = this.v[w], v = this.at(COM[w], day, h); for (let i = 0; i < this.n; i++) { let s = w === 'taxi' ? 1 : 0; if (w !== 'taxi') for (const [k, q] of this.mix[i]) s += (SHARE[k][w === 'line' ? 'bus' : w] ?? 1)*q; A[i] = v*s*m; } }
    const D = day === 5 ? 'f' : day === 6 ? 's' : 'w', sold = (day === 0 ? SUNDAY.sold : day === 4 ? THURSDAY.sold : []).find(q => h >= q[0] && h < q[1])?.[2] || 1; for (let i = 0; i < this.n; i++) { const w = new Map(); for (const [k, q] of this.mix[i]) { const T = WHOS[k][D], r = T.find(e => h >= e[0] && h < e[1]) || T[T.length-1]; for (const [n, v] of r[2]) w.set(n, (w.get(n) || 0)+v*q*(n === 'sold' ? sold : 1)*(n === 'run' || n === 'dog' ? K(n) : 1)); } let s = 0; for (const v of w.values()) s += v; this.who[i] = { s, L:[...w] }; }
    return jump;
  }
  /** share of the tables taken now in a place of a kind (data/shops.js); out = those outside, which feel the season */
  tables(kind, h = this.hour, out) { const v = this.at(TAB[kind === 'bar' || kind === 'wine' ? 'bar' : /^(cafe|bakery|sweet)$/.test(kind) ? 'cafe' : 'food'], this.live.holiday ? 6 : this.g.life?.day ?? 4, h)/35; return out ? v*this.season : v; }
  /** how much more or less than usual of a kind of vehicle there is now in area i */
  wheel(type, i) { const V = this.v, S = v => v/17.5; switch (type) { case 'taxi': return S(V.taxi[i])*1.6; case 'bus': return S(V.bus[i])*1.4+S(V.line[i])*.8; case 'scooter': return .25+S(V.rider[i])*.8+S(V.scooter[i])*.5; case 'motorbike': return .5+S(V.scooter[i])*.6; default: return RAD[type] ? S(this.at(RAD[type], this.live.holiday ? 6 : this.g.life?.day ?? 4, this.hour)) : 1; } }
  /** a kind of people for this area, r = 0..1 */
  pick(i, r) { const W = this.who[i]; let t = r*W.s; for (const [n, v] of W.L) if ((t -= v) <= 0) return n; return W.L[0][0]; }
}
