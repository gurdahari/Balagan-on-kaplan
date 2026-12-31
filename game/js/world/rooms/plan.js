// Where the rooms are: every shop of a street front gets a rectangle of its own behind its door, inside the outline of the house and beside the rooms of the
// other fronts. Only numbers, nothing is drawn. Room space: x to the right seen from the street, y up from the floor, z towards the street, the wall of the house at z = 0.
import { Buildings } from '../buildings.js';
import { hash, clamp } from '../../core/util.js';
import { SIZE } from '../../../data/rooms.js';
import { front } from '../places.js';
const on = Buildings.on;
/** sides and lid of the painted room, they reach a little farther to the street than the rest */
const HULL = (y, z) => [-1.8,-.1,-2.9, -1.585,3.4,z, 1.585,-.1,-2.9, 1.8,3.4,z, -1.8,y,-2.9, 1.8,3.4,z];
/** fronts of the kit (tools/facades/kit_door.py), metres of the module: z = back of the frame, doors [x of the hinge, x of the free edge, top, z of the leaf], panes [x0,y0,x1,y1], bars [x0,y0,x1,y1] of the frame that need a back, out = boxes of the painted room and the door leaf that make place for the real ones */
export const FRONT = new Proxy({
  shop_glass_a:{ z:-.128, H:2.62, col:'#4a4c4e', doors:[[1.451, .486, 2.076, -.112]], pull:.095, panes:[[-1.455,.445,-.515,2.575],[-.485,.445,.438,2.575],[.486,2.125,1.451,2.575]], bars:[[-1.5,0,-1.455,2.62],[-1.455,2.575,1.455,2.62],[-1.455,0,.438,.445],[.438,0,.486,2.575],[1.451,0,1.5,2.62],[.486,2.076,1.451,2.125],[-.515,.445,-.485,2.575]], out:[-1.8,-.05,-2.8, 1.8,3.4,-.121, ...HULL(2.70,-.105), .47,.025,-.17, 1.468,2.092,.03] },
  shop_glass_b:{ z:-.128, H:2.72, col:'#8d8d88', doors:[[-.537,-.003,2.156,-.112],[.537,.003,2.156,-.112]], pull:.072, panes:[[-1.46,.14,-.58,2.68],[.58,.14,1.46,2.68],[-.54,2.20,.54,2.68]], bars:[[-1.5,0,-1.46,2.72],[-1.46,2.68,1.46,2.72],[-1.46,0,-.58,.14],[.58,0,1.46,.14],[-.58,0,-.54,2.68],[.54,0,.58,2.68],[1.46,0,1.5,2.72],[-.54,2.156,.54,2.20]], out:[-1.8,-.05,-2.8, 1.8,3.4,-.121, ...HULL(2.80,-.105), -.545,.025,-.17, .545,2.172,.03] },
  shop_wood:{ z:-.118, H:2.60, col:'#5a3c26', wood:true, doors:[[-.486,.446,2.096,-.102]], pull:.08, panes:[[-1.5,.65,-.57,2.10],[.53,.65,1.5,2.10],[-1.5,2.155,1.5,2.54]], bars:[[-1.5,0,-.55,.65],[.51,0,1.5,.65],[-.55,0,-.486,2.6],[.446,0,.51,2.6],[-1.5,2.10,1.5,2.155],[-1.5,2.54,1.5,2.60],[-1.05,.65,-1.01,2.10],[1.0,.65,1.04,2.10]], out:[-1.8,-.05,-2.8, 1.8,3.4,-.111, ...HULL(2.63,-.095), -.50,.025,-.17, .462,2.112,.03] },
  // entrance of an office house: two leaves slide behind the fixed panes. ft = thickness of the wall here, hz = where the glass stops a body
  door_office:{ z:-.19, H:2.86, ft:.24, hz:[-.23,-.14], col:'#6b6e70', slide:.655, doors:[[-.74, -.055, 2.30, -.165],[.74, .055, 2.30, -.165]], panes:[[-1.36,.06,-.76,2.26],[.76,.06,1.36,2.26],[-1.41,2.46,1.41,2.75]], bars:[[-1.5,0,-1.41,2.86],[1.41,0,1.5,2.86],[-1.41,2.77,1.41,2.86],[-1.41,2.30,1.41,2.44],[-1.41,0,-.70,.05],[.70,0,1.41,.05],[-.76,.05,-.70,2.30],[.70,.05,.76,2.30]], out:[-1.8,-.05,-3.1, 1.8,3.4,-.246, -1.8,-.05,-3.1, -1.42,3.4,-.20, 1.42,-.05,-3.1, 1.8,3.4,-.20, -1.8,2.78,-3.1, 1.8,3.4,-.20, -.745,.024,-.186, .745,2.305,-.142] }
}, { get:(t, k) => t[k] || front(k)?.F });   // fronts of real places come from their recipes
// the same front of glass with another painted room behind it: food over a counter, goods on white shelves
FRONT.shop_glass_f = { ...FRONT.shop_glass_b, col:'#26282a' }; FRONT.shop_glass_c = FRONT.shop_glass_f; FRONT.shop_glass_m = FRONT.shop_glass_e = { ...FRONT.shop_glass_b, col:'#d3d4d2' };
/** boxes of the painted room alone, for fronts whose painted room reaches into the real one of a neighbour around the corner */
export const hull = n => FRONT[n] ? FRONT[n].out.slice(0, FRONT[n].place ? 6 : 24) : front(n)?.hull || [];
/** does this part have a painted room behind it (some fronts have only windows, no door)? */
export const painted = n => !!(FRONT[n] || front(n));
/** does the painted room behind gate G reach into the room of plan p? */
export const reaches = (p, G) => { const a = [], yaw = Math.atan2(G.nx, G.nz), c = Math.cos(yaw), s = Math.sin(yaw), w = G.o.name.startsWith('shop_') && G.w > 3.4 ? G.w/2-.1 : 1.55; for (const u of w > 1.7 ? [-w, -w/2, 0, w/2, w] : [-1.55, 0, 1.55]) for (const v of [-.2, -1.4, -2.75]) a.push(into(p, G.x+u*c+v*s, p.y, G.z-u*s+v*c)); return a.some(q => Math.abs(q[0]) < p.w/2+.05 && q[2] < 0 && q[2] > -p.d-.05); };
/** frames of the front, painted per shop (facades.js uses the same list) */
export const FRAMES = [[.20,.21,.22],[.86,.86,.84],[.30,.19,.12],[.12,.26,.22],[.42,.13,.10]];
export class Plan {
  constructor(b) {
    this.b = b; this.houses = new Map(); this.cells = new Map(); this.list = []; this.gates = new Map(); this.put(b.gates || [], b.units);
  }
  /** the shop fronts of a quarter come (openings and units as in buildings.js) */
  put(gates, units) {
    const by = new Map(); for (const G of gates) { let q = this.gates.get(G.B.id); if (!q) this.gates.set(G.B.id, q = []); q.push(G); const k = G.B.id*4096+G.f.k*64; let m = by.get(k); if (!m) by.set(k, m = []); m.push(G); }
    for (const q of units) { if (q.u.kind === 'rent' && !q.u.real) q.rent = true; const gates = (by.get(q.B.id*4096+q.f.k*64) || []).filter(G => G.f === q.f && G.o.c >= q.u.a && G.o.c < q.u.b), e = { id:q.u.id, unit:q, u:q.u, kind:q.u.kind, B:q.B, f:q.f, gates, x:q.x, z:q.z, room:null }; let h = this.houses.get(q.B.id); if (!h) this.houses.set(q.B.id, h = { B:q.B, l:[], done:false }); h.l.push(e); e.house = h; this.list.push(e); const k = this.key(q.x, q.z); let c = this.cells.get(k); if (!c) this.cells.set(k, c = []); c.push(e); }
    for (const G of gates) if (G.o.name === 'door_office' && G.B.play && !G.B.army && !G.B.lm) this.lobby(G);
  }
  /** the hall behind the glass doors of an office house: as wide as the shops beside it let it be, up to 5 m on each side of the door */
  lobby(G) { const { B, f, o } = G, W = f.W || 3.2, t = (o.a+o.b)/2; let a = Math.max(0, t-5), z = Math.min(f.L, t+5); for (const u of f.units || []) { if (u.b*W <= t+.3) a = Math.max(a, u.b*W); if (u.a*W >= t-.3) z = Math.min(z, u.a*W); } if (z-a < 2.6) return; const u = { id:4e6+B.id, kind:'lobby', he:B.name?.[0] || '', en:B.name?.[1] || '' }, q = { u, B, f, a, b:z, x:G.x, z:G.z, y:G.y }, e = { id:u.id, unit:q, u, kind:'lobby', B, f, gates:[G], x:G.x, z:G.z, room:null, lobby:true }; let h = this.houses.get(B.id); if (!h) this.houses.set(B.id, h = { B, l:[], done:false }); h.l.push(e); e.house = h; this.list.push(e); const k = this.key(G.x, G.z); let c = this.cells.get(k); if (!c) this.cells.set(k, c = []); c.push(e); }
  /** and go again; S = Set with the numbers of the houses */
  drop(S) { const K = new Set(); for (const e of this.list) if (S.has(e.B.id)) K.add(this.key(e.x, e.z)); const stay = e => !S.has(e.B.id); this.list = this.list.filter(stay); for (const k of K) { const c = this.cells.get(k).filter(stay); if (c.length) this.cells.set(k, c); else this.cells.delete(k); } for (const id of S) { this.gates.delete(id); this.houses.delete(id); } }
  key(x, z) { return Math.floor(x/32)*8192+Math.floor(z/32); }
  /** calls f(entry, square of the distance) for everything within r metres */
  near(x, z, r, f) { for (let i = Math.floor((x-r)/32); i <= Math.floor((x+r)/32); i++) for (let j = Math.floor((z-r)/32); j <= Math.floor((z+r)/32); j++) { const L = this.cells.get(i*8192+j); if (L) for (const e of L) { const d = (e.x-x)**2+(e.z-z)**2; if (d < r*r) f(e, d); } } }
  /** size and place of the room of one entry, null when there is none: { x, z, yaw, c, s, w, d, h, y, holes } */
  of(e) { if (!e.house.done) this.house(e.house); return e.plan; }
  /** a landmark stands in this low house (Sarona Market): no rooms there */
  taken(p) { return Math.hypot(p.x-261, p.z-110) < 3; }
  /** the fence of a building site stands in this room or right before its door (the records are older than the house): nobody gets in there */
  fenced(p) { for (const r of this.b.city.meta.constr || []) for (let i = 1; i < r.length; i++) { const x0 = r[i-1][0], z0 = -r[i-1][1], x1 = r[i][0], z1 = -r[i][1], L = Math.hypot(x1-x0, z1-z0); if (Math.min(x0, x1) > p.x+25 || Math.max(x0, x1) < p.x-25 || Math.min(z0, z1) > p.z+25 || Math.max(z0, z1) < p.z-25) continue; for (let t = .25; t < L; t += .5) { const a = into(p, x0+(x1-x0)*t/L, 0, z0+(z1-z0)*t/L); if (Math.abs(a[0]) < p.w/2 && a[2] < 1.6 && a[2] > -p.d) return true; } } return false; }
  // ------------------------------------------------------------------ one house: the rooms grow until they touch something, places with a recipe first to 9 m, real shops to 5 m, then the lobby, then all at the same time
  house(H) {
    H.done = true; const { B, l } = H, P = [], rank = e => e.u.pl ? 3 : e.u.real ? 2 : e.lobby ? 1 : 0; l.sort((a, b) => rank(b)-rank(a) || a.id-b.id);
    for (const e of l) {
      e.plan = null; if (e.unit.rent || !e.gates.length || e.gates.every(G => !FRONT[G.o.name])) continue; const q = e.unit, f = q.f, C = (q.a+q.b)/2, own = e.gates.filter(G => FRONT[G.o.name]), one = f.bent ? own.reduce((a, b) => Math.abs(a.o.t-C) < Math.abs(b.o.t-C) ? a : b) : null, mid = one ? one.o.t : C, o = one ? [one.x, one.z, one.nx, one.nz] : on(f, mid), nx = o[2], nz = o[3], yaw = Math.atan2(nx, nz), E = on(f, mid+.5), dir = Math.sign((E[0]-o[0])*nz-(E[1]-o[1])*nx) || 1, W = (one ? 2*Math.min(mid-q.a, q.b-mid) : q.b-q.a)-.14;
      const holes = (one ? [one] : own).map(G => ({ G, F:FRONT[G.o.name], x:dir*(G.o.t-mid), sx:G.o.sx, sy:G.o.sy })), must = holes.map(h => { const D = h.F.doors.flatMap(d => [d[0], d[1]]); return [h.x+Math.min(...D)*h.sx-.03, h.x+Math.max(...D)*h.sx+.03]; });
      const z = SIZE[e.kind] || SIZE.shop, u = hash(e.id, 401), want = z[0]+(z[1]-z[0])*u, L = this.edges(B, o[0], o[1], nx, nz), skin = one ? .36 : .12, lo = Math.min(...must.map(m => m[0])), hi = Math.max(...must.map(m => m[1])); let best = null;
      const wide = e.u.inst && B.full && z[3] > W && !one; let A = wide ? Math.max(-z[3]*.62, dir > 0 ? .07-mid : mid-f.L+.07) : -W/2, Z = wide ? Math.min(z[3]*.62, dir > 0 ? f.L-.07-mid : mid-.07) : W/2;
      if (wide) for (const o of l) if (o !== e && o.u.real && o.unit.f === f && o.gates.length) { const t = [dir*(o.unit.a-mid), dir*(o.unit.b-mid)].sort((a, b) => a-b); if (t[1] < .1) A = Math.max(A, t[1]+.07); else if (t[0] > -.1) Z = Math.min(Z, t[0]-.07); }   // the bay of a real shop in the same house stays his
      const N = wide ? 16 : one ? 12 : 6, st = wide ? .5 : .35;
      for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const x0 = A+i*st, x1 = Z-j*st; if (wide && x1-x0 > z[3]) continue; if (x0 > lo || x1 < hi || x1-x0 < 2) continue; const d = Math.min(want, this.reach(L, x0, x1, skin)-.30), k = Math.min(d, want)*(x1-x0-.4); if (d > 1.95 && (!best || k > best.k+.6)) best = { k, x0, x1, d }; } if (!best) continue;
      // the ground of a slope must not come up through the floor, and the step at the door stays one that can be climbed
      const c = Math.cos(yaw), s = Math.sin(yaw), cx = (best.x0+best.x1)/2, y = own[0].y+.035, T = (u, v) => this.b.city.T(o[0]+u*c-v*s, o[1]-u*s-v*c); if (holes.some((h, i) => { const drop = y-T((must[i][0]+must[i][1])/2, -.3)-.145; return drop > .36 || drop < -.09 || h.F.doors[0][2]*h.sy < 1.86; })) continue; for (let v = .8; v < best.d; v += .8) if (Math.max(T(best.x0, v), T(cx, v), T(best.x1, v)) > y+.19) { best.d = v-.4; break; } if (best.d < 1.95) continue;
      const top = Math.max(...holes.map(h => h.F.H*h.sy)), h = clamp(Math.min(B.gf-own[0].o.dy-.22, z[2] || 3.3), top+.08, 4.4);
      P.push({ e, yaw, c, s, x:o[0]+cx*c, z:o[1]-cx*s, w:best.x1-best.x0, want:best.d, d:2, h, y, holes:holes.map(h => ({ ...h, x:h.x-cx })), nx, nz, lo:lo-cx, hi:hi-cx });
    }
    // who has no place even for the smallest room leaves first: he must not stop the others. After the lobbies that came out too small once more
    const grow = () => { for (const [who, far] of [[p => p.e.u.pl, 9], [p => p.e.u.real, 5], [p => p.e.lobby, 7.6], [() => true, 99]]) for (let go = ok.filter(who); go.length;) { const keep = []; for (const p of go) { const w = Math.min(p.want, far); if (p.d >= w-.01) continue; const d = p.d; p.d = Math.min(w, d+.5); if (ok.some(q => q !== p && touch(p, q))) p.d = d; else keep.push(p); } go = keep; } };
    let ok = []; for (const p of P) if (!ok.some(q => touch(p, q))) ok.push(p); grow(); const n = ok.length; ok = ok.filter(p => !(p.e.lobby && (p.d < 4.4 || this.fenced(p))) && !this.taken(p)); if (ok.length < n) grow();
    // a place with a recipe is not a hole in the wall: up to 7 m, neighbours give back what they do not need
    let more = false; for (const p of ok) if (p.e.u.pl) while (p.d < Math.min(p.want, 7)-.01) { const d = p.d, B = []; p.d = Math.min(p.want, d+.5); const good = ok.every(q => { if (q === p || !touch(p, q)) return true; const D = q.d, lo = q.e.u.pl ? 6 : q.e.lobby ? 4.4 : q.e.u.real ? 4.2 : 2; B.push([q, D]); while (q.d > lo && touch(p, q)) q.d -= .25; return !touch(p, q); }); if (!good) { p.d = d; for (const [q, D] of B) q.d = D; break; } if (B.length) more = true; } for (const p of ok) if (p.e.u.pl && p.d < 4.6 && this.deepen(p, ok)) more = true; if (more) grow(); for (const p of ok) p.e.plan = p;
  }
  /** a place with a recipe that came out flat at the corner of a house: it or its neighbour gets narrower, the doors stay in; false = no way */
  deepen(p, ok) {
    const save = q => ({ q, o:{ x:q.x, z:q.z, w:q.w, d:q.d, lo:q.lo, hi:q.hi, holes:q.holes } }), undo = s => Object.assign(s.q, s.o), cut = (q, a, b) => { const m = (a+b)/2; q.x += m*q.c; q.z -= m*q.s; q.w = b-a; q.lo -= m; q.hi -= m; q.holes = q.holes.map(h => ({ ...h, x:h.x-m })); }, L = [], w = p.w/2, max = Math.min(p.want, 7); if (max < 4.6) return false;
    for (let a = -w; a <= p.lo; a += .25) for (let b = w; b >= p.hi && b-a >= 2.6; b -= .25) for (let d = max; d >= 4.6; d -= .6) L.push([a, b, d, (b-a)*d]); L.sort((a, b) => b[3]-a[3]);
    for (const [a, b, d] of L.slice(0, 400)) {
      const S = [save(p)]; cut(p, a, b); p.d = d; const good = ok.every(q => { if (q === p || !touch(p, q)) return true; const s = save(q), D = q.d, low = q.e.u.pl ? 5 : q.e.lobby ? 4.4 : q.e.u.real ? 4.2 : 2, less = () => { while (q.d > low && touch(p, q)) q.d -= .25; return !touch(p, q); }; S.push(s); if (less()) return true; if (q.e.lobby) return false; for (let t = .25; t <= 1.5; t += .25) for (const k of [0, 1]) { undo(s); const a = -q.w/2+(k ? t : 0), b = q.w/2-(k ? 0 : t); if (a > q.lo || b < q.hi || b-a < 2.2) continue; cut(q, a, b); q.d = D; if (less()) return true; } return false; });
      if (good) return true; S.reverse().forEach(undo);
    } return false;
  }
  /** an upper floor: along the side of the house where it gets largest, windows at z = 0. null when the house is too narrow */
  floor(B, n) {
    let best = null; for (const f of this.b.design(B).F) { if (f.bent || f.L < 6) continue; const W = Math.min(f.L-.5, 17), o = on(f, f.L/2), nx = o[2], nz = o[3], L = this.edges(B, o[0], o[1], nx, nz); for (const w of [W, W*.75]) { const d = Math.min(this.reach(L, -w/2, w/2)-.35, 13.5), k = Math.min(w*d, 170)+(d > 8 ? 20 : 0); if (d > 6 && w > 6 && (!best || k > best.k)) best = { k, o, w, d, nx, nz }; } }
    if (!best) return null; const { o, w, d, nx, nz } = best, yaw = Math.atan2(nx, nz); return { yaw, c:Math.cos(yaw), s:Math.sin(yaw), x:o[0], z:o[1], w, d, want:d, h:clamp(B.fh-.28, 2.6, 3.3), y:B.y0+B.gf+(n-1)*B.fh+.02, holes:[], nx, nz };
  }
  /** edges of the house seen from the middle of a front: [u0, v0, u1, v1], u along the wall, v into the house */
  edges(B, x, z, nx, nz) { const out = []; for (const R of B.arc ? [B.arc.core, ...B.rings.slice(1)] : B.rings) for (let i = 0; i < R.length; i++) { const a = R[i], b = R[(i+1)%R.length], U = p => (p[0]-x)*nz-(p[1]-z)*nx, V = p => -(p[0]-x)*nx-(p[1]-z)*nz; out.push([U(a), V(a), U(b), V(b)]); } return out; }
  /** how deep a room between x0 and x1 can be */
  reach(L, x0, x1, skin = .12) { let m = 40; const e = .03; for (const [a, b, c, d] of L) { let t0 = 0, t1 = 1; const du = c-a; if (Math.abs(du) < 1e-6) { if (a < x0+e || a > x1-e) continue; } else { const p = (x0+e-a)/du, q = (x1-e-a)/du; t0 = Math.max(0, Math.min(p, q)); t1 = Math.min(1, Math.max(p, q)); if (t0 >= t1) continue; } const v0 = b+(d-b)*t0, v1 = b+(d-b)*t1, lo = Math.min(v0, v1), up = Math.max(v0, v1); if (up < skin) continue; m = Math.min(m, Math.max(0, lo)); } return m; }
}
/** do two rooms overlap (walls of .14 m between them)? */
function touch(a, b) {
  const box = p => { const hd = p.d/2, m = .05; return [p.x-p.nx*hd, p.z-p.nz*hd, p.w/2+m, hd+m, p.c, -p.s, p.nx, p.nz]; }, A = box(a), B = box(b), dx = B[0]-A[0], dz = B[1]-A[1];
  for (const [x, z] of [[A[4],A[5]],[A[6],A[7]],[B[4],B[5]],[B[6],B[7]]]) { const R = q => q[2]*Math.abs(q[4]*x+q[5]*z)+q[3]*Math.abs(q[6]*x+q[7]*z); if (Math.abs(dx*x+dz*z) >= R(A)+R(B)-.02) return false; } return true;
}
/** room space to world and back */
export const out = (p, x, y, z) => [p.x+x*p.c+z*p.s, p.y+y, p.z-x*p.s+z*p.c];
export const into = (p, x, y, z) => { const a = x-p.x, b = z-p.z; return [a*p.c-b*p.s, y-p.y, a*p.s+b*p.c]; };
