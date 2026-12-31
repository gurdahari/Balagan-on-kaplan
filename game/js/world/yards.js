// Yards of schools, kindergartens, scouts, homes and hospitals: fences, gates, guard's booths, courts, shade roofs, benches. And the names on the houses of institutions, in plain letters, no logos.
// Data: data/yards.js (tools/map/yards.py, from the map and the aerial view) and data/institutions.js. Comes and goes with the quarters; without them everything is built at the start.
import { YARDS, NAMES, ROOFS } from '../../data/yards.js';
import { LIST, KINDS } from '../../data/institutions.js';
import { THREE, std, Geo } from '../render/shared.js';
import { Signs } from './signs.js';
import { hash } from '../core/util.js';
const PL = 9, CO = 8, ME = 26, WO = 30, BA = 22, CV = 23, CR = 20, HE = 21, DG = Math.PI/180, R = 330;
const W1 = [1,1,1], ZINC = [.60,.63,.65], WALL = [[.90,.86,.78],[.84,.83,.80],[.92,.90,.86]], PAINT = [[.055,.155,.105],[.09,.10,.11],[.07,.16,.32],[.50,.53,.54],[.055,.155,.105]], LOG = [[.62,.44,.27],[.55,.38,.23],[.68,.50,.32]];
const COLOUR = { blue:[.10,.26,.52], green:[.09,.30,.17], red:[.50,.11,.07], grey:[.42,.44,.45], asphalt:[.20,.20,.21], white:[.86,.86,.82], yellow:[.90,.62,.10], orange:[.88,.34,.06], pink:[.80,.34,.42], sand:[.80,.70,.52] };
const RAIN = [[.05,.16,.50],[.06,.36,.50],[.12,.42,.14],[.82,.55,.08],[.62,.12,.22]];     // the painted court beside Meir Garden
const NAMED = new Set(['embassy','synagogue','kindergarten','community','clinic','healthfund','culture','gallery','museum','library','school','seniorsclub','seniorshome','religious','mikveh','youth','gov','org','babyclinic','college','mosque','theatre','sport','tourist','court','hospital','fire','cityhall']);
// ------------------------------------------------------------------ pictures drawn once: bars, wire mesh, lines of a court
const canvas = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; t.colorSpace = THREE.SRGBColorSpace; return t; };
const bars = () => { const t = canvas(128, 16, (x, w, h) => { x.clearRect(0, 0, w, h); for (let i = 0; i < 4; i++) { x.fillStyle = '#fff'; x.fillRect(14+i*32, 0, 5, h); x.fillStyle = '#bbb'; x.fillRect(17+i*32, 0, 2, h); } }); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const mesh = () => { const t = canvas(64, 64, (x, w) => { x.clearRect(0, 0, w, w); x.strokeStyle = '#fff'; x.lineWidth = 3.4; for (const o of [-w, 0, w]) { x.beginPath(); x.moveTo(o-4, -4); x.lineTo(o+w+4, w+4); x.moveTo(o+w+4, -4); x.lineTo(o-4, w+4); x.stroke(); } }); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const lines = ball => canvas(1024, 512, (x, w, h) => {
  x.clearRect(0, 0, w, h); x.strokeStyle = '#fff'; x.lineWidth = 4; const L = 28, B = 15, X = v => 10+v/L*(w-20), Y = v => 8+v/B*(h-16), arc = (cx, cy, r, a, b) => { x.beginPath(); x.ellipse(X(cx), Y(cy), r/L*(w-20), r/B*(h-16), 0, a, b); x.stroke(); }, box = (a, b, c, d) => x.strokeRect(X(a), Y(b), X(c)-X(a), Y(d)-Y(b));
  box(0, 0, L, B); x.beginPath(); x.moveTo(X(L/2), Y(0)); x.lineTo(X(L/2), Y(B)); x.stroke(); arc(L/2, B/2, 1.8, 0, 7);
  for (const s of [0, 1]) { const m = v => s ? L-v : v, a = s ? Math.PI/2 : -Math.PI/2, b = a+Math.PI; if (ball) { box(Math.min(m(0), m(5.8)), B/2-2.45, Math.max(m(0), m(5.8)), B/2+2.45); arc(m(5.8), B/2, 1.8, a, b); arc(m(1.6), B/2, 6.6, a, b); for (const y of [B/2-6.6, B/2+6.6]) { x.beginPath(); x.moveTo(X(m(0)), Y(y)); x.lineTo(X(m(1.6)), Y(y)); x.stroke(); } } else { arc(m(0), B/2, 4.6, a, b); arc(m(5), B/2, .1, 0, 7); } }
});
let MAT = null;
const mats = () => MAT ||= (() => { const v = map => std({ map, vertexColors:true, transparent:true, depthWrite:false, side:THREE.DoubleSide, roughness:.55 }, { key:'veil' }), l = map => std({ map, transparent:true, depthWrite:false, roughness:.8, opacity:.86, polygonOffset:true, polygonOffsetFactor:-3, polygonOffsetUnits:-3 }, { key:'court' });
  return { bars:v(bars()), mesh:v(mesh()), ball:l(lines(true)), kick:l(lines(false)), paint:std({ vertexColors:true, roughness:.85, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-2 }, { key:'courtc' }) }; })();
/** x, z of a point u along and v across (to the left) from x, y with the turn a in degrees; map metres in, game metres out */
const at = (x, y, a) => { const c = Math.cos(a*DG), s = Math.sin(a*DG); return (u, v) => [x+c*u-s*v, -(y+s*u+c*v)]; };
class Yard {
  constructor(g, o) { this.g = g; this.o = o; this.G = new Geo(); this.V = { bars:new Geo(), mesh:new Geo() }; this.D = { ball:new Geo(), kick:new Geo() }; this.C = new Geo(); this.S = new Signs(); this.solid = []; this.T = (x, z) => g.city.T(x, z); this.r = i => hash((Math.abs(o.g?.[0] ?? o.c?.[0]?.[0] ?? 7)*10|0)*31+i, 11); }
  block(x, y, z, hx, hy, hz, yaw = 0) { this.solid.push(this.g.phys.prop('box', [x, y, z, hx, hy, hz], yaw)); }
  /** straight piece on the terrain, cut where it bends: a, b = [x, z] */
  along(a, b, fn) { const L = Math.hypot(b[0]-a[0], b[1]-a[1]), n = Math.max(1, Math.round(L/2.5)); for (let i = 0; i < n; i++) { const p = [a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n], q = [a[0]+(b[0]-a[0])*(i+1)/n, a[1]+(b[1]-a[1])*(i+1)/n]; fn(p, q, this.T(...p)+.1, this.T(...q)+.1, i, L/n); } }
  slab(a, b, ya, yb, lo, hi, w, col, l) { const L = Math.hypot(b[0]-a[0], b[1]-a[1]) || 1, nx = -(b[1]-a[1])/L*w, nz = (b[0]-a[0])/L*w, P = (p, y, s) => [p[0]+nx*s, y, p[1]+nz*s], G = this.G; G.quad(P(a,ya+lo,1), P(b,yb+lo,1), P(b,yb+hi,1), P(a,ya+hi,1), col, l, [0,0,L,hi-lo]); G.quad(P(b,yb+lo,-1), P(a,ya+lo,-1), P(a,ya+hi,-1), P(b,yb+hi,-1), col, l, [0,0,L,hi-lo]); G.quad(P(a,ya+hi,1), P(b,yb+hi,1), P(b,yb+hi,-1), P(a,ya+hi,-1), col, l, [0,0,L,w*2]); G.quad(P(a,ya+lo,-1), P(a,ya+lo,1), P(a,ya+hi,1), P(a,ya+hi,-1), col, l); G.quad(P(b,yb+lo,1), P(b,yb+lo,-1), P(b,yb+hi,-1), P(b,yb+hi,1), col, l); }
  veil(k, a, b, ya, yb, lo, hi, col, m = .5) { const L = Math.hypot(b[0]-a[0], b[1]-a[1]); this.V[k].quad([a[0],ya+lo,a[1]], [b[0],yb+lo,b[1]], [b[0],yb+hi,b[1]], [a[0],ya+hi,a[1]], col, 0, [0,0,L/m,k === 'mesh' ? (hi-lo)/m : 1]); }
  post(x, z, h, w, col, l = ME, y0 = -.2) { this.G.box(x, this.T(x, z)+y0, z, w, h-y0, w, col, l, 0, 31); }
  fence() {
    const { s, h, f } = this.o, col = PAINT[Math.floor(this.r(1)*5)], w = WALL[Math.floor(this.r(2)*3)], foot = this.r(3) < .6 ? .42 : .14;
    for (const l of f || []) for (let i = 2; i < l.length; i += 2) {
      const a = [l[i-2], -l[i-1]], b = [l[i], -l[i+1]], L = Math.hypot(b[0]-a[0], b[1]-a[1]); if (L < .2) continue; const yaw = Math.atan2(-(b[1]-a[1]), b[0]-a[0]);
      this.along(a, b, (p, q, yp, yq, k, d) => {
        if (s === 'bars') { this.slab(p, q, yp, yq, -.4, foot, .10, w, PL); this.slab(p, q, yp, yq, foot+.06, foot+.10, .018, col, ME); this.slab(p, q, yp, yq, h-.16, h-.12, .018, col, ME); this.veil('bars', p, q, yp, yq, foot+.02, h, col); this.G.box(p[0], yp+foot-.05, p[1], .06, h-foot+.08, .06, col, ME, yaw, 31); }
        else if (s === 'mesh') { this.slab(p, q, yp, yq, -.3, .1, .07, w, CO); this.slab(p, q, yp, yq, h-.03, h+.01, .018, ZINC, ME); this.veil('mesh', p, q, yp, yq, .08, h, ZINC, .22); this.G.box(p[0], yp-.1, p[1], .05, h+.14, .05, ZINC, ME, yaw, 31); }
        else { this.slab(p, q, yp, yq, -.4, h, .13, w, s === 'low' ? CO : PL); this.slab(p, q, yp, yq, h, h+.06, .16, WALL[1], CO); if (s === 'hedge') this.slab(p, q, yp, yq, h-.05, h+.75, .30, [.62,.80,.50], HE); }
      });
      for (let i = 0, n = Math.max(1, Math.round(L/6)); i < n; i++) { const t = (i+.5)/n, x = a[0]+(b[0]-a[0])*t, z = a[1]+(b[1]-a[1])*t, H = s === 'hedge' ? h+.7 : h; this.block(x, this.T(x, z)+H/2, z, L/n/2, H/2+.3, s === 'hedge' ? .28 : .09, yaw); }
    }
    this.col = col; this.wall = w;
  }
  gate() {
    const [X, Y, nx, ny, w, kind] = this.o.g, h = Math.min(this.o.h || 2, 2.4), yaw = Math.atan2(nx, -ny), c = Math.cos(yaw), s = Math.sin(yaw), P = (u, v) => [X+c*u+s*v, -Y-s*u+c*v], G = this.G, col = this.col, y = this.T(X, -Y)+.12; // u to the right seen from outside, v outwards
    const leaf = (u, v, l, turn) => { const a = yaw+turn, p = P(u, v), q = [p[0]+Math.cos(a)*l, p[1]-Math.sin(a)*l], y1 = this.T(...q)+.12, k = this.o.s === 'mesh' ? 'mesh' : 'bars'; this.slab(p, q, y, y, .10, .15, .02, col, ME); this.slab(p, q, y, y, h-.12, h-.07, .02, col, ME); this.slab(p, q, y, y, 1.02, 1.07, .02, col, ME); this.veil(k, p, q, y, y, .1, h-.08, col, k === 'mesh' ? .22 : .5); for (const e of [p, q]) G.box(e[0], y+.08, e[1], .05, h-.14, .05, col, ME, a, 31); this.block((p[0]+q[0])/2, y+h/2, (p[1]+q[1])/2, l/2, h/2, .04, a); };
    if (kind === 'logs') return this.arch(P, yaw, w);
    const t = kind === 'bar' || kind === 'open' ? .34 : .16, H = kind === 'bar' ? 1.1 : h+.12; for (const k of [-1, 1]) { const p = P(k*(w/2+t/2), 0); G.box(p[0], y-.4, p[1], t, H+.4, t, t > .3 ? this.wall : col, t > .3 ? CO : ME, yaw, 31); if (t > .3) G.box(p[0], y+H, p[1], t+.1, .07, t+.1, WALL[1], CO, yaw, 31); this.block(p[0], y+H/2, p[1], t/2, H/2+.3, t/2, yaw); }
    if (kind === 'shut') leaf(-w/2, 0, w, 0); else if (kind === 'leaf') leaf(-w/2, -.04, w-.08, -1.75+this.r(4)*.3); else if (kind === 'open') { if (w < 6) { leaf(-w/2, -.2, w/2-.1, -1.7); leaf(w/2, -.2, w/2-.1, Math.PI+1.62); } }
    else if (kind === 'bar') { const p = P(-w/2-.62, .2), b = [p[0], y+.95, p[1]]; G.box(p[0], y, p[1], .34, 1.1, .34, [.86,.60,.08], ME, yaw); for (let i = 0; i < 9; i++) { const q = i*.5, d = 1.36, A = [b[0]+c*q*Math.cos(d), b[1]+q*Math.sin(d), b[2]-s*q*Math.cos(d)], e = q+.5, B = [b[0]+c*e*Math.cos(d), b[1]+e*Math.sin(d), b[2]-s*e*Math.cos(d)]; G.bar(A, B, .045, i%2 ? [.74,.05,.04] : [.92,.92,.90], PL, 6); } this.block(p[0], y+.55, p[1], .17, .55, .17, yaw); }
    if (kind === 'leaf' || kind === 'shut') { const p = P(w/2+.12, .10); G.box(p[0], y+1.35, p[1], .12, .20, .05, [.16,.17,.18], PL, yaw); G.box(p[0]+s*.03, y+1.38, p[1]+c*.03, .05, .05, .012, [.5,.55,.6], ME, yaw); }   // entry phone
  }
  /** the gate of a scout troop: poles lashed together with ropes, the name on a plank */
  arch(P, yaw, w) {
    const G = this.G, y = this.T(...P(0, 0))+.1, log = (a, b, r, i = 0) => G.bar(a, b, r, LOG[i%3], BA, 8), q = (u, v, h) => { const p = P(u, v); return [p[0], y+h, p[1]]; }, rope = (u, v, h) => { for (const d of [-.05, 0, .05]) G.bar(q(u-.11, v, h+d-.03), q(u+.11, v, h+d+.03), .022, [.80,.70,.50], CV, 5); }; const e = w/2+.25;
    for (const s of [-1, 1]) { log(q(s*e, 0, -.3), q(s*e, 0, 4.3), .085, 1); log(q(s*(e+1.05), 0, -.3), q(s*(e+1.05), 0, 3.5), .08, 2); for (const h of [.6, 1.7, 2.8]) log(q(s*(e-.15), .09, h), q(s*(e+1.2), .09, h), .055, h*3|0); log(q(s*e, -.09, .6), q(s*(e+1.05), -.09, 1.7), .05); log(q(s*(e+1.05), -.09, 1.7), q(s*e, -.09, 2.8), .05, 1); for (const h of [.6, 1.7, 2.8]) for (const x of [e, e+1.05]) rope(s*x, .13, h); const p = P(s*(e+.52), 0); this.block(p[0], y+2, p[1], .66, 2, .12, yaw); }
    log(q(-e-.5, .1, 3.35), q(e+.5, .1, 3.35), .075, 1); log(q(-e-.5, .1, 4.05), q(e+.5, .1, 4.05), .075, 2); for (const s of [-1, 1]) for (const h of [3.35, 4.05]) rope(s*e, .18, h); for (let i = 0; i < 5; i++) { const u = -e+.2+i*(2*e-.4)/4; log(q(u, .1, 3.35), q(u+.3*(i%2 ? -1 : 1), .1, 4.05), .035, i); }
    const c = P(0, .19), rec = LIST.find(r => r.id === this.o.id); G.box(c[0], y+3.42, c[1], w+.9, .56, .05, [.52,.36,.21], WO, yaw); if (rec) { const F = [c[0], y+3.42, c[1], yaw, .035]; this.S.text(F, 'heebo', rec.he, 0, .27, .19, w+.7, [.93,.88,.76], 1); this.S.text(F, 'assistant', rec.en, 0, .08, .11, w+.7, [.93,.88,.76], 1); }
  }
  booth() {
    const [x, y0] = this.o.b, [, , nx, ny] = this.o.g, yaw = Math.atan2(nx, -ny), z = -y0, y = this.T(x, z)+.12, c = Math.cos(yaw), s = Math.sin(yaw), G = this.G, P = (u, v) => [x+c*u+s*v, z-s*u+c*v], B = (u, v, y0, w, h, d, col, l) => { const p = P(u, v); G.box(p[0], y+y0, p[1], w, h, d, col, l, yaw); }, white = this.r(5) < .6 ? [.90,.90,.87] : [.78,.80,.80];
    B(0, 0, -.2, 1.5, .3, 1.5, WALL[1], CO); for (const u of [-.70, .70]) for (const v of [-.70, .70]) B(u, v, .1, .10, 2.2, .10, white, ME); B(0, .72, .1, 1.3, .85, .05, white, ME); B(-.72, 0, .1, .05, .85, 1.3, white, ME); B(.72, 0, .1, .05, .85, 1.3, white, ME); B(0, 0, 2.3, 1.72, .10, 1.72, white, ME); B(-.2, -.2, 2.4, .72, .26, .32, [.80,.81,.80], PL); B(0, .5, .92, 1.25, .04, .36, WOOD, WO); B(.25, -.1, .1, .42, .46, .42, [.10,.10,.11], PL); B(.25, -.28, .56, .42, .5, .06, [.10,.10,.11], PL);
    for (const [u, v, w, d] of [[0, .73, 1.3, .015], [-.73, 0, .015, 1.3], [.73, 0, .015, 1.3]]) B(u, v, .97, w, 1.30, d, [.10,.14,.16], ME); this.block(x, y+1.2, z, .75, 1.3, .75, yaw);
  }
  board() { const [x, y0, nx, ny] = this.o.n, r = LIST.find(r => r.id === this.o.id); if (!r) return; const z = -y0, yaw = Math.atan2(nx, -ny), y = this.T(x, z)+1.22, blue = this.r(6) < .55, P = [x, y, z, yaw, .045]; this.S.board(x, y, z, yaw, 1.9, .62, .04, blue ? [.02,.07,.20] : [.86,.86,.82], 1); const c = blue ? [.95,.95,.92] : [.03,.05,.10]; this.S.text(P, 'heebo', r.he, 0, .30, .17, 1.75, c, 1); this.S.text(P, 'assistant', r.en, 0, .12, .095, 1.75, c, 1); }
  court([x, y, l, w, a, col]) {
    const P = at(x, y, a), n = Math.ceil(l/2), m = Math.ceil(w/2), ball = l < 34 || w < 17, L = this.D[ball ? 'ball' : 'kick'], up = this.g.ground ? .165 : .15, h = p => this.T(...p)+up;
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const q = [[i, j], [i+1, j], [i+1, j+1], [i, j+1]].map(([i, j]) => { const p = P(i/n*l-l/2, j/m*w-w/2); return [p[0], h(p), p[1]]; }); if (col !== 'lines') this.C.quad(...q, col === 'rainbow' ? RAIN[Math.floor((j+.5)/m*5)] : COLOUR[col] || COLOUR.grey, 0, [0,0,1,1], [0,1,0]); L.quad(...q.map(p => [p[0], p[1]+.004, p[2]]), W1, 0, [i/n, j/m, (i+1)/n, (j+1)/m], [0,1,0]); }
    for (const s of [-1, 1]) { const p = P(s*(l/2+.25), 0), y = this.T(...p)+.14, G = this.G, Q = (u, v, t) => { const q = P(s*(l/2+.25-u), v); return [q[0], y+t, q[1]]; }, yaw = a*DG+(s > 0 ? -Math.PI/2 : Math.PI/2);
      if (ball) { G.bar(Q(0, 0, -.2), Q(0, 0, 2.7), .07, ZINC, ME, 8); G.bar(Q(0, 0, 2.7), Q(1.05, 0, 3.3), .055, ZINC, ME, 8); G.bar(Q(0, 0, 2.1), Q(.75, 0, 3.05), .03, ZINC, ME, 6); const b = Q(1.12, 0, 2.9); G.box(b[0], b[1], b[2], 1.8, 1.05, .04, [.93,.93,.90], PL, yaw); G.box(...Q(1.15, 0, 3.0), .6, .04, .045, [.7,.1,.05], PL, yaw); G.box(...Q(1.15, 0, 3.42), .6, .04, .045, [.7,.1,.05], PL, yaw); for (let i = 0; i < 12; i++) { const t = i/12*6.2832, e = (i+1)/12*6.2832; G.bar(Q(1.40+Math.cos(t)*.225, Math.sin(t)*.225, 3.05), Q(1.40+Math.cos(e)*.225, Math.sin(e)*.225, 3.05), .011, [.85,.25,.05], ME, 4); if (i%2) G.bar(Q(1.40+Math.cos(t)*.22, Math.sin(t)*.22, 3.04), Q(1.40+Math.cos(e+.3)*.13, Math.sin(e+.3)*.13, 2.62), .005, [.9,.9,.88], PL, 3); } this.block(p[0], y+1.4, p[1], .08, 1.5, .08); }
      if (!ball || l > 30) { for (const v of [-1.5, 1.5]) { G.bar(Q(.35, v, -.1), Q(.35, v, 2.05), .045, [.9,.9,.88], ME, 8); G.bar(Q(.35, v, 2.05), Q(-.45, v, .02), .025, [.9,.9,.88], ME, 5); } G.bar(Q(.35, -1.5, 2.05), Q(.35, 1.5, 2.05), .045, [.9,.9,.88], ME, 8); const A = Q(-.45, -1.5, 0), B = Q(-.45, 1.5, 0), C = Q(.35, 1.5, 2.02), D = Q(.35, -1.5, 2.02); this.V.mesh.quad(A, B, C, D, [.85,.85,.82], 0, [0,0,20,14]); for (const v of [-1.5, 1.5]) { const q = Q(.35, v, 1); this.block(q[0], q[1], q[2], .05, 1.05, .05); } } }
  }
  sail([x, y, l, w, a, col, e, up]) {
    const P = at(x, y, a), G = this.G, y0 = up ? this.floor(x, y, up) : null, base = (u, v) => y0 ?? this.T(...P(u, v))+.12, c = COLOUR[col] || COLOUR.white, n = 6, hy = this.r(x|0) < .5 ? 1 : -1, H = (i, j) => { const s = i/n*2-1, t = j/n*2-1; return e+.5+.45*hy*s*t-.42*(1-s*s)*(1-t*t)*(l*w > 70 ? 1.4 : 1); }, In = (s, t) => [s*(1-.06*(1-t*t))*l/2, t*(1-.06*(1-s*s))*w/2], b0 = base(0, 0);
    const V = (i, j) => { const [u, v] = In(i/n*2-1, j/n*2-1), p = P(u, v); return [p[0], b0+H(i, j), p[1]]; }; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const q = [V(i, j), V(i+1, j), V(i+1, j+1), V(i, j+1)]; G.quad(...q, c, CV); G.quad(...q.map(p => [p[0], p[1]-.012, p[2]]).reverse(), c.map(v => v*.72), CV); }
    for (const i of [0, n]) for (const j of [0, n]) { const t = V(i, j), p = P((i ? 1 : -1)*(l/2+.18), (j ? 1 : -1)*(w/2+.18)), g = up ? b0 : this.T(...p)+.05; G.bar([p[0], g-.2, p[1]], [p[0], t[1]+.12, p[1]], .055, ZINC, ME, 8); G.bar([p[0], t[1]+.04, p[1]], t, .012, ZINC, ME, 4); if (!up) this.block(p[0], g+1.5, p[1], .07, 1.6, .07); }
  }
  floor(x, y, up) { let r = null; for (const B of this.g.buildings.list) if (B && !B.skip && B.rings && inside(B.rings[0], x, -y)) r = Math.max(r ?? -1e9, B.y0+B.h); return (r ?? this.T(x, -y)+up)+.02; }
  things() {
    for (const [k, x, y0, a, w, l, h] of this.o.t || []) { const z = -y0, y = this.T(x, z)+.12, yaw = a*DG, G = this.G, P = at(x, y0, a), Q = (u, v, t) => { const p = P(u, v); return [p[0], y+t, p[1]]; }, log = (A, B, r, i = 0) => G.bar(A, B, r, LOG[i%3], BA, 8);      // a = the way it looks
      const B = (u, v, t, w, h, d, col, l) => { const p = P(u, v); G.box(p[0], y+t, p[1], w, h, d, col, l, yaw); };      // w along the look, d across
      if (k === 'bench') { for (const v of [-.62, .62]) { B(0, v, -.05, .42, .45, .07, [.20,.21,.22], ME); B(-.21, v, .35, .05, .48, .07, [.20,.21,.22], ME); } for (const u of [-.14, 0, .14]) B(u, 0, .40, .115, .04, 1.6, WOOD, WO); for (const t of [.55, .70]) B(-.25, 0, t, .035, .11, 1.6, WOOD, WO); this.block(x, y+.25, z, .22, .25, .8, yaw); }
      else if (k === 'flag') { G.cyl(x, y-.1, z, .16, .16, .3, 12, WALL[1], CO); G.cyl(x, y+.2, z, .05, .032, 6.4, 10, [.88,.89,.90], ME); G.cyl(x, y+6.6, z, .06, .06, .06, 8, [.8,.65,.25], ME); this.banner([x, y+5.35, z], yaw+.6+this.r(9)); this.block(x, y+1.5, z, .08, 1.6, .08); }
      else if (k === 'loglog') { for (let i = 0; i < 6; i++) { const t = i*60+a, q = at(x, y0, t), A = q(1.75, -.62), E = q(1.75, .62); log([A[0], y+.30, A[1]], [E[0], y+.30, E[1]], .15, i); for (const v of [-.4, .4]) { const p = q(1.75, v); G.cyl(p[0], y-.1, p[1], .12, .12, .3, 8, LOG[1], BA); } const m = q(1.75, 0); this.block(m[0], y+.22, m[1], .15, .22, .62, t*DG); } for (let i = 0; i < 9; i++) { const q = at(x, y0, i*40)(.55, 0); G.box(q[0], y-.05, q[1], .20, .20, .16, [.62,.60,.55], CO, i); } for (let i = 0; i < 5; i++) { const q = at(x, y0, i*72), p = q(.34, 0); G.bar([p[0], y, p[1]], [x, y+.42, z], .035, [.30,.21,.14], BA, 6); } }
      else if (k === 'logpile') { for (let r = 0; r < 4; r++) for (let i = 0; i < 6-r; i++) { const v = (i-(5-r)/2)*.20; log(Q(-1.3, v, .1+r*.17), Q(1.3+(i%2)*.15, v, .1+r*.17), .095, i+r); } this.block(x, y+.35, z, 1.4, .4, .6, yaw); }
      else if (k === 'shed') { B(0, 0, -.1, 3.2, 2.25, 2.2, [.42,.52,.46], CR); B(0, 0, 2.15, 3.5, .07, 2.5, [.60,.62,.62], CR); B(-.6, -1.12, .02, .95, 1.95, .05, [.30,.38,.34], ME); B(.8, -1.12, 1.2, .8, .5, .04, [.10,.13,.14], ME); this.block(x, y+1.1, z, 1.6, 1.2, 1.1, yaw); }
      else if (k === 'snada') this.tower(Q, log, x, y, z, yaw); else if (k === 'ropes') this.ropes(Q, log, x, y, z, yaw); else if (k === 'steps') this.steps(x, y0, a, w, l, h); }
  }
  /** square tower of lashed poles with a platform and a ladder */
  tower(Q, log, x, y, z, yaw) {
    const G = this.G, e = 1.25, rope = p => G.cyl(p[0], p[1]-.09, p[2], .105, .105, .18, 8, [.80,.70,.50], CV, false), C = [[-e,-e],[e,-e],[e,e],[-e,e]], up = (c, h) => Q(c[0]*(1-h*.045), c[1]*(1-h*.045), h);
    C.forEach((c, i) => { log(up(c, -.25), up(c, 5.6), .085, i); const d = C[(i+1)%4]; for (const h of [.7, 2.7, 3.85]) { log(up(c, h), up(d, h+.02), .06, i+1); rope(up(c, h)); } log(up(c, .7), up(d, 2.7), .05, i); log(up(d, .7), up(c, 2.7), .05, i+2); const p = up(c, 1.3); this.block(p[0], y+1.4, p[2], .1, 1.6, .1); });
    for (let i = 0; i < 13; i++) { const u = -1.08+i*.18; log(Q(u, -1.12, 2.80), Q(u, 1.12, 2.80), .075, i); } for (let i = 0; i < 9; i++) log(Q(1.62-i*.055, -.32, .3+i*.31), Q(1.62-i*.055, .32, .3+i*.31), .032, i); for (const v of [-.34, .34]) log(Q(1.72, v, -.1), Q(1.12, v, 3.5), .045, 1); this.block(x, y+2.8, z, 1.1, .09, 1.1, yaw);
    const m = Q(0, 0, 0), t = 6.1; C.forEach((c, i) => log(up(c, 5.45), [m[0], y+t+.5, m[2]], .045, i)); for (let i = 0; i < 4; i++) { const a = up(C[i], 5.5), b = up(C[(i+1)%4], 5.5), p = [m[0], y+t+.45, m[2]]; G.tri(a, b, p, COLOUR.sand, CV); G.tri(b, a, p, [.55,.48,.36], CV); }
  }
  /** rope bridge between two trestles, six metres */
  ropes(Q, log, x, y, z, yaw) {
    const G = this.G; for (const s of [-1, 1]) { const u = s*3; for (const v of [-1, 1]) log(Q(u, v*.75, -.2), Q(u, -v*.18, 2.5), .07, v+2); log(Q(u, -.62, .62), Q(u, .62, .62), .05); log(Q(u, 0, 2.15), Q(u+s*1.3, 0, -.1), .03, 1); const p = Q(u, 0, 1); this.block(p[0], y+1.1, p[2], .12, 1.2, .6, yaw); }
    const sag = (u, h, d) => h-d*(1-(u/3)**2), n = 14; for (const [v, h, d] of [[0,.66,.22],[-.42,1.55,.16],[.42,1.55,.16]]) for (let i = 0; i < n; i++) { const a = -3+i*6/n, b = -3+(i+1)*6/n; G.bar(Q(a, v, sag(a, h, d)), Q(b, v, sag(b, h, d)), v ? .016 : .03, [.80,.70,.50], CV, 5); if (v && i) G.bar(Q(a, v, sag(a, h, d)), Q(a, 0, sag(a, .66, .22)), .009, [.80,.70,.50], CV, 4); }
  }
  steps(x, y0, a, w, l, h) {
    const P = at(x, y0, a), z = -y0, y = this.T(x, z)+.1, n = Math.round(h/.16), G = this.G, yaw = a*DG, stone = [.74,.70,.63]; for (let i = 0; i < n; i++) { const u = (i+.5)*l/n, p = P(u, 0), t = (i+1)*h/n; G.box(p[0], y+t-.17, p[1], l/n+.02, .17, w, i%6 === 5 ? stone.map(v => v*.9) : stone, CO, yaw, 63); }
    for (let i = 0; i < 12; i++) { const u = (i+.5)*l/12, p = P(u, 0), t = (i+.5)*h/12; for (const v of [-w/2-.1, w/2+.1]) { const q = P(u, v); G.box(q[0], y-.4, q[1], l/12+.02, t+h/24+.4, .2, WALL[1], CO, yaw, 31); } }
    for (let i = 0; i < n; i++) { const p = P((i+.5)*l/n, 0), t = (i+1)*h/n; this.block(p[0], y+t/2-.1, p[1], l/n/2, t/2+.1, w/2, yaw); }
  }
  banner(p, yaw) { const c = Math.cos(yaw), s = Math.sin(yaw), W = 1.35, H = .95, G = this.G, wave = u => Math.sin(u*4.2)*.07*u, q = (u, v, o) => { const e = wave(u)+o; return [p[0]+c*u*W+s*e, p[1]+v*H-u*u*.10, p[2]-s*u*W+c*e]; }, blue = [.02,.09,.42], sheet = (u0, v0, u1, v1, col, o) => { for (const e of [1, -1]) { const a = q(u0, v0, o*e), b = q(u1, v0, o*e), k = q(u1, v1, o*e), d = q(u0, v1, o*e); e > 0 ? G.quad(a, b, k, d, col, CV) : G.quad(b, a, d, k, col, CV); } };
    for (let i = 0; i < 6; i++) { sheet(i/6, 0, (i+1)/6, 1, [.93,.93,.92], .004); sheet(i/6, .10, (i+1)/6, .24, blue, .009); sheet(i/6, .76, (i+1)/6, .90, blue, .009); } for (const f of [1, -1]) { const V = [0,1,2].map(k => [.5+.135*Math.sin(k*2.0944), .5+f*.19*Math.cos(k*2.0944)]); for (let k = 0; k < 3; k++) { const [a, b] = [V[k], V[(k+1)%3]], m = q(...a, 0), n = q(...b, 0); G.bar(m, n, .016, blue, CV, 4); } } }
  done(mat) {
    const o = new THREE.Group(), M = mats(), add = (g, m, cast, order) => { if (!g.count) return; const e = new THREE.Mesh(g.build(), m); e.castShadow = cast; e.receiveShadow = true; e.geometry.computeBoundingSphere(); if (order) e.renderOrder = order; e.matrixAutoUpdate = false; o.add(e); };
    add(this.G, mat, true); add(this.C, M.paint, false, 1); for (const k in this.D) add(this.D[k], M[k], false, 2); for (const k in this.V) add(this.V[k], M[k], false, 1001); for (const e of this.S.build()) o.add(e); o.name = 'yard'; return o;
  }
}
const WOOD = [.62,.42,.25];
const inside = (p, x, z) => { let r = false; for (let i = 0, j = p.length-1; i < p.length; j = i++) if ((p[i][1] > z) !== (p[j][1] > z) && x < (p[j][0]-p[i][0])*(z-p[i][1])/(p[j][1]-p[i][1])+p[i][0]) r = !r; return r; };
export class Yards {
  constructor(g) {
    this.g = g; this.group = new THREE.Group(); this.group.name = 'yards'; g.R.scene.add(this.group); this.on = new Set();
    const num = {}; this.P = [...YARDS.map(o => { const p = o.g || o.c?.[0] || o.r?.[0] || o.t[0].slice(1); return { x:p[0], z:-p[1], o }; }), ...NAMES.map(([id, mid, x, y]) => ({ x, z:-y, r:LIST.find(r => r.id === id), mid })).filter(p => p.r && NAMED.has(p.r.k)).map(p => (p.n = num[p.mid] = (num[p.mid] ?? -1)+1, p)), ...ROOFS.map(([he, en, mid, x, y]) => ({ x, z:-y, mid, roof:[en.toUpperCase(), he] }))];
    const Q = g.quarters, a = g.city.meta.play; if (!Q?.use) { const S = new Signs(); for (const p of this.P) if (p.x > a[0] && p.x < a[2] && -p.z > a[1] && -p.z < a[3]) p.o ? this.yard(p.o) : p.roof ? this.roof(p, S) : this.name(p.r, p.mid, S, p.n); this.letters(S); return; }
    Q.use({ name:'yards', r:R, load:q => this.load(q), free:(q, own) => this.free(own) });
  }
  *load(q) { this.by ||= this.P.reduce((m, p) => { const k = this.g.quarters.at(p.x, p.z)?.key; k && (m.get(k) || m.set(k, []).get(k)).push(p); return m; }, new Map()); const own = { m:[], solid:[] }, S = new Signs(); for (const p of this.by.get(q.key) || []) { if (p.o) { const y = this.yard(p.o); own.m.push(y.mesh); own.solid.push(...y.solid); yield; } else if (p.roof) this.roof(p, S); else this.name(p.r, p.mid, S, p.n); } const s = this.letters(S); if (s) own.m.push(s); return own; }
  free(own) { for (const m of own?.m || []) { this.group.remove(m); this.on.delete(m); m.traverse(e => e.geometry && !e.geometry.isInstancedBufferGeometry && e.geometry.dispose()); } own?.solid.length && this.g.phys.forget?.(own.solid); }
  yard(o) { const y = new Yard(this.g, o); if (o.g) { y.fence(); y.gate(); } if (o.b) y.booth(); if (o.n) y.board(); for (const c of o.c || []) y.court(c); for (const c of o.r || []) y.sail(c); y.things(); const m = y.done(this.g.ground.matD); this.group.add(m); const s = new THREE.Box3().setFromObject(m).getBoundingSphere(new THREE.Sphere()); m.userData.c = s.center; m.userData.r = s.radius; this.on.add(m); return { mesh:m, solid:y.solid }; }
  letters(S) { const L = S.build(); if (!L.length) return null; const o = new THREE.Group(); o.name = 'names'; o.add(...L); this.group.add(o); return o; }
  /** name of an institution at the main door of its house: large letters when the house belongs to it alone, else a small plate beside the door */
  name(r, mid, S, n = 0) {
    const b = this.g.buildings, H = b.list.filter(B => B && !B.skip && B.mid === mid); if (!H.length) return; const gx = r.g?.[0] ?? r.x, gz = -(r.g?.[1] ?? r.y); let best = null;
    for (const B of H) { const D = b.design(B)?.door; if (!D) continue; const p = b.constructor.on(D.f, D.t), d = Math.hypot(p[0]-gx, p[1]-gz); if (!best || d < best.d) best = { B, D, p, d }; } if (!best) return;
    const { B, D, p } = best, yaw = Math.atan2(p[2], p[3]), rx = Math.cos(yaw), rz = -Math.sin(yaw), y = this.g.city.T(p[0], p[1])+.12;
    if (r.full && !n) { const L = D.f.L, low = B.h < 6, q = [p[0], B.y0+Math.min(B.gf+.04, B.h-.78), p[1], yaw, .05], dark = [.10,.11,.13], m = Math.max(2.4, Math.min(11, 2*Math.min(D.t, L-D.t)-.3)), glass = B.f > 1 && [-1, 0, 1].some(k => 'bwWfac'.includes(D.f.T?.[D.c+k] || '-')); let w = S.text(q, 'heebo', r.he, 0, r.en ? .34 : .1, low ? .26 : .40, m, dark, glass ? 1 : 2) || m; if (r.en) w = Math.max(w, S.text(q, 'assistant', r.en, 0, 0, low ? .15 : .20, m, dark, glass ? 1 : 2) || 0); if (glass) S.board(q[0], q[1]-.12, q[2], yaw, w+.5, low ? .74 : .98, .04, [.80,.78,.72], 1); return; }      // windows above the door: the letters stand on a plain board
    const u = (D.w ?? 1.4)/2+.55, v = u+Math.floor(n/3)*.7, q = [p[0]+rx*v, y+1.38+(n%3)*.46, p[1]+rz*v]; S.board(...q, yaw, .62, .40, .025, [.80,.78,.72], 1); const P = [...q, yaw, .03]; S.text(P, 'heebo', r.he, 0, .20, .075, .56, [.05,.06,.08], 1); if (r.en) S.text(P, 'assistant', r.en, 0, .09, .050, .56, [.05,.06,.08], 1);
  }
  /** plain lit letters on the edge of a hotel's roof: English towards the sea, Hebrew towards the city */
  roof({ mid, roof }, S) {
    let B = null; for (const b of this.g.buildings.list) if (b && !b.skip && b.mid === mid && b.rings && (!B || b.h > B.h)) B = b; if (!B) return; const R = B.rings[0], n = R.length; let A = 0; for (let i = 0; i < n; i++) A += R[i][0]*R[(i+1)%n][1]-R[(i+1)%n][0]*R[i][1];
    [-1, 1].forEach((side, k) => { let w = null; for (let i = 0; i < n; i++) { const a = R[i], b = R[(i+1)%n], L = Math.hypot(b[0]-a[0], b[1]-a[1]), s = A > 0 ? 1 : -1, nx = (b[1]-a[1])/L*s, nz = -(b[0]-a[0])/L*s, v = L*(nx*side); if (nx*side > .5 && L > 5 && (!w || v > w.v)) w = { v, L, nx, nz, x:(a[0]+b[0])/2, z:(a[1]+b[1])/2 }; } if (!w) return;
      const H = Math.max(1.3, Math.min(3.2, B.h*.034)); S.text([w.x-w.nx*.25, B.y0+B.h+.35, w.z-w.nz*.25, Math.atan2(w.nx, w.nz), .08], k ? 'heebo' : 'assistant', roof[k], 0, 0, H, w.L*.86, [.95,.93,.86], 4); });
  }
  update() { const c = this.g.R.cam.position; for (const m of this.on) { const u = m.userData; m.visible = Math.hypot(c.x-u.c.x, c.z-u.c.z)-u.r < R; } }
}
