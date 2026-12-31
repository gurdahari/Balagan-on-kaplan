// A wall that was hit hard enough is really open: its blocks are out of the mesh of the house and out of the collider (fx/cut.js), behind them is a dark room with rubble, feet and wheels come in.
// Every hole belongs to a torn wall (T.hole, fx/damage.js `tear`); the holes of one house share one cut and one mesh. The outline is a list of courses of blocks, for each its left and right end;
// the wall shader (fx/marks.js) reads the same list out of a small texture, so the rim of bare blocks follows the hole. Roller doors that are only drawn on the wall open in the same way, slat by slat.
// grow() makes or widens one (energy decides how big), shut() boards it up, close() mends it. Nothing is done per frame but ram(), and that only for cars that are fast enough to go through a wall.
import { THREE, std, Q } from '../render/shared.js';
import { Buildings } from '../world/buildings.js';
import { GR } from '../phys/world.js';
import { clamp, hash } from '../core/util.js';
import { CORE, MAT, HOW, HOLE } from '../../data/materials.js';
import { Cut, band } from './cut.js';
import { safe, FILL } from './spot.js';
import { MK } from './marks.js';
const on = Buildings.on, TH = .2, DEEP = [4.1, 3.4, 2.7, 2.1, 1.5, 1.05], mod2 = r => ((r%2)+2)%2, frac = v => v-Math.floor(v), hash11 = p => { p = frac(p*.1031); p *= p+33.33; p *= p+p; return frac(p); }, soft = (a, b, x) => { x = clamp((x-a)/(b-a)); return x*x*(3-2*x); };
/** a step of the outline along and up the wall, by the core (CORE in data/materials.js): the blocks as the wall shader draws them; bricks go three courses at a time */
const CELL = [[.255,.231], [.41,.21], [.30,.25], [.61,.26], [.52,.27], [.30,.25]];
const PAINT = [[.80,.77,.70], [.70,.76,.80], [.82,.72,.62], [.74,.79,.70], [.83,.80,.76], [.78,.74,.77]], FLOOR = [[13,[.66,.63,.57]], [13,[.58,.55,.50]], [15,[.50,.36,.22]], [24,[.62,.60,.56]]], WOOD = [.42,.28,.17], IRON = [.17,.09,.055];
/** quads of the rim, the room and the rubble, in the frame of a hole: u along the wall (to the right seen from the street), y up, n out of the wall */
class Geo {
  constructor() { this.P = []; this.N = []; this.C = []; this.L = []; this.I = []; this.n = 0; this.H = null; }
  v(p, x, y, z, c, a, l, s) { const H = this.H; this.P.push(H.ox+H.ux*p[0]+H.nx*p[2], p[1], H.oz+H.uz*p[0]+H.nz*p[2]); this.N.push(Math.round((H.ux*x+H.nx*z)*127), Math.round(y*127), Math.round((H.uz*x+H.nz*z)*127), 0); this.C.push(clamp(c[0])*255, clamp(c[1])*255, clamp(c[2])*255, clamp(a)*255); this.L.push(l, clamp(s)*255); return this.n++; }
  /** counter-clockwise seen from its front. a = light that comes in (one number, or one per corner), s = share of sun and street lamps */
  quad(a, b, c, d, col, l = 8, li = 1, s = 1) { const ux = b[0]-a[0], uy = b[1]-a[1], uz = b[2]-a[2], vx = d[0]-a[0], vy = d[1]-a[1], vz = d[2]-a[2]; let x = uy*vz-uz*vy, y = uz*vx-ux*vz, z = ux*vy-uy*vx; const m = Math.hypot(x, y, z); if (m < 1e-9) return; x /= m; y /= m; z /= m; const o = this.n, L = Array.isArray(li) ? li : [li, li, li, li]; [a, b, c, d].forEach((p, i) => this.v(p, x, y, z, col, L[i], l, s)); this.I.push(o, o+1, o+2, o, o+2, o+3); }
  /** a surface cut into nu x nv pieces, so that the light can fade across it */
  sheet(a, b, d, nu, nv, col, l, sun = 0) { const H = this.H, e = [0,1,2], p = (i, j) => e.map(k => a[k]+(b[k]-a[k])*i/nu+(d[k]-a[k])*j/nv), u = e.map(k => b[k]-a[k]), v = e.map(k => d[k]-a[k]), x = u[1]*v[2]-u[2]*v[1], y = u[2]*v[0]-u[0]*v[2], z = u[0]*v[1]-u[1]*v[0], m = 1/(Math.hypot(x, y, z)||1), o = this.n; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const q = p(i, j); this.v(q, x*m, y*m, z*m, col, H.li(q[0], q[1], q[2], x*m, y*m, z*m), l, sun*soft(-1.7, -.3, q[2])); } for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const k = o+j*(nu+1)+i; this.I.push(k, k+1, k+nu+2, k, k+nu+2, k+nu+1); } }
  /** a block with its middle at (u, y, n), turned by yaw and tilted; wild = its corners are knocked about. The light is that of its place */
  box(u, y, n, w, h, d, col, l = 8, yaw = 0, tilt = 0, wild = 0, seed = 0, li, sun) {
    const cy = Math.cos(yaw), sy = Math.sin(yaw), ct = Math.cos(tilt), st = Math.sin(tilt), H = this.H, q = []; for (let i = 0; i < 8; i++) { const r = k => wild ? (hash(seed+i, k)-.5)*wild : 0, x = ((i&1 ? .5 : -.5)+r(1))*w, b = ((i&2 ? .5 : -.5)+r(2))*h, z = ((i&4 ? .5 : -.5)+r(3))*d, b1 = b*ct-z*st, z1 = b*st+z*ct; q.push([u+x*cy+z1*sy, y+b1, n-x*sy+z1*cy]); }
    li ??= n > 0 ? .95 : H.li(u, y+h*.4, n, 0, .8, .6)*1.3+.02; sun ??= soft(-1.7, -.3, n); for (const [a, b, c, e, k] of [[4,5,7,6,1], [1,0,2,3,.8], [5,1,3,7,.9], [0,4,6,2,.9], [6,7,3,2,1.08], [0,1,5,4,.5]]) this.quad(q[a], q[b], q[c], q[e], col, l, li*k, sun);
  }
  /** a bent bar through some points */
  rod(L, r, col, li = .8, s = 1) { const C = [[0, 1], [.87, -.5], [-.87, -.5]]; for (let i = 0; i+1 < L.length; i++) { const a = L[i], b = L[i+1], d = [b[0]-a[0], b[1]-a[1], b[2]-a[2]], up = Math.abs(d[1]) > Math.abs(d[0])+Math.abs(d[2]), x = up ? [1,0,0] : [0,1,0], y = [d[1]*x[2]-d[2]*x[1], d[2]*x[0]-d[0]*x[2], d[0]*x[1]-d[1]*x[0]], m = 1/(Math.hypot(...y)||1), p = (o, k) => [0,1,2].map(j => o[j]+(x[j]*C[k][0]+y[j]*m*C[k][1])*r); for (let k = 0; k < 3; k++) { const e = (k+1)%3; this.quad(p(a, e), p(a, k), p(b, k), p(b, e), col, 26, li, s); } } }
  mesh(mat) { const g = new THREE.BufferGeometry(), at = (n, A, s, k) => g.setAttribute(n, new THREE.BufferAttribute(A, s, k)); at('position', Float32Array.from(this.P), 3); at('normal', Int8Array.from(this.N), 4, true); at('color', Uint8Array.from(this.C), 4, true); at('aL', Uint8Array.from(this.L), 2); g.setIndex(this.n > 65535 ? this.I : new THREE.BufferAttribute(Uint16Array.from(this.I), 1)); g.computeBoundingSphere(); const o = new THREE.Mesh(g, mat); o.name = 'breach'; o.receiveShadow = true; o.matrixAutoUpdate = false; return o; }
}
export class Breaches {
  constructor(d) {
    this.d = d; this.g = d.g; this.S = new Map(); this.rows = []; this.mat = this.material(); this.warm = 3; const G = new Geo(); G.H = { ox:0, oz:0, ux:1, uz:0, nx:0, nz:1 }; G.quad([0,-900,0], [.1,-900,0], [.1,-899.9,0], [0,-899.9,0], [1,1,1]); this.first = G.mesh(this.mat); this.first.frustumCulled = false; d.g.R.scene.add(this.first);   // the shader is made ready before the first hole
  }
  /** the surfaces of the atlas in the colour of the corner (their own mean colour is taken out), dark where no light comes in */
  material() {
    const b = this.g.buildings, m = new Float32Array(32); b.tex.info.forEach(k => m[k.i] = 1/k.metres); b.share();
    return std({ vertexColors:true, roughness:.9 }, { key:'breach'+(Q.normals ? 1 : 0), tint:false, ao:'vColor.a', sunMul:'gSu', uniforms:{ mC:{value:b.tex.c}, mN:{value:b.tex.n}, mS:{value:m}, uNs:{value:b.ns} },
      vs:'attribute vec2 aL; flat varying int vL; varying float vS; varying vec3 vW,vWn;', vmain:'vL=int(aL.x+.5); vS=aL.y/255.; vW=transformed; vWn=normal;',
      fs:'float gSu;\n#define uLampK (uLampK*(.06+.5*gSu))\nuniform mediump sampler2DArray mC,mN; uniform float mS[32]; uniform sampler2D uNs; flat varying int vL; varying float vS; varying vec3 vW,vWn; vec4 gNm; vec3 gT,gB;',
      map:`{ vec3 N0=normalize(vWn); vec2 q; if(abs(N0.y)>.9){ gT=vec3(1.,0.,0.); gB=vec3(0.,0.,-1.); q=vec2(vW.x,-vW.z); } else { gT=normalize(vec3(N0.z,0.,-N0.x)); gB=cross(N0,gT); q=vec2(dot(vW,gT),dot(vW,gB)); } gSu=vS; vec3 u=vec3(q*mS[vL],float(vL)); vec4 c=texture(mC,u); gNm=texture(mN,u); vec3 av=max(textureLod(mC,vec3(.5,.5,float(vL)),14.).rgb,vec3(.04)); vec4 n1=texture(uNs,q*.31),n2=texture(uNs,q*2.7); diffuseColor=vec4(vColor.rgb*c.rgb/av*(.78+.44*n1.g)*(.90+.2*n2.a),1.); }`,
      rough:'roughnessFactor=clamp(gNm.b,.45,1.);', normal:Q.normals ? '{ vec3 tn=vec3(gNm.rg*2.-1.,1.); tn.xy*=1.2*(1.-smoothstep(20.,60.,length(vViewPosition))); vec3 nn=normalize(gT*tn.x+gB*tn.y+normalize(vWn)); normal=normalize((viewMatrix*vec4(nn,0.)).xyz); }' : '' });
  }
  // ------------------------------------------------------------------------------------------ where and how big
  /** how many square metres fall out, for joules that the wall gets and what a square metre of it can take. Once the first blocks are out the rest is easier */
  area(j, name) { const a = j/(name === 'glass' ? HOLE.glass : (MAT[name] || MAT.plaster).nose[4]); return a > 1 ? Math.pow(a, HOLE.ease) : a; }
  /** windows, doors and fronts on a side: { a, b metres along it, u, v above the door, stay = no hole goes through it } */
  gaps(B, f, t0, t1, y0, y1) {
    const S = this.d.spot, g = this.g, L = [], o = { B, f }, row = y => y < B.gf ? 0 : 1+Math.floor((y-B.gf)/B.fh), add = (a, b, u, v, stay) => { if (b > t0 && a < t1 && v > y0 && u < y1) L.push({ a, b, u, v, stay }); };
    if (f.cols) for (let k = row(Math.max(.05, y0)); k <= row(y1); k++) for (let c = Math.max(0, Math.floor(t0/f.W)); c <= Math.min(f.cols-1, Math.floor(t1/f.W)); c++) { o.t = (c+.5)*f.W; o.y = k ? B.gf+(k-.5)*B.fh : B.gf*.4; S.bay(o); if (o.tile < 0) continue; for (const { r } of g.facades.open[o.tile]?.open || []) add(c*f.W+(o.mir ? 3.2-r[2] : r[0])*o.us, c*f.W+(o.mir ? 3.2-r[0] : r[2])*o.us, o.y1+r[1]*o.vs, o.y1+r[3]*o.vs, !k && (r[1] < .4 || FILL[o.tile] === 'shutter')); }
    for (const G of this.d.gates.get(B.id) || []) if (G.f.k === f.k) add(G.o.a, G.o.b, G.y-B.y0, G.y-B.y0+G.h, true);
    for (const q of g.facades.E.get(B.id)?.D?.G || []) if (q.f?.k === f.k) for (let i = 0; i < q.n; i++) { const o = i*10, a = q.a, n = g.facades.names[a[o]]; if (!/^(door|garage)/.test(n)) continue; const b = S.bounds(a[o]), t = this.along(f, a[o+1], a[o+3]); if (b && t !== null) add(t+b[0]*a[o+5], t+b[3]*a[o+5], a[o+2]-B.y0, a[o+2]-B.y0+b[4]*a[o+6], true); } return L;
  }
  /** a roller door, or a pane that reaches down to the floor, that is only drawn on the wall at this place; or null */
  leaf(o, y) {
    const S = this.d.spot, D = S.door(o.B, o.f, o.t, y); if (D) return D; const q = Object.assign({}, o, { y:Math.max(.3, y-o.B.y0) }); S.bay(q); if (q.k || q.tile < 0) return null; const L = S.rects(q);
    for (let j = 0; j < L.length; j++) { const r = L[j]; if (q.u < r[0] || q.u > r[2] || r[1]*q.vs > .45 || (r[3]-r[1])*q.vs < 1.7 || (r[2]-r[0])*q.us < .95) continue; const p = S.paneOf(q, r, j); return { x:p.x, y:p.y, z:p.z, nx:p.nx, nz:p.nz, w:p.w, h:p.h, d:p.d, sl:.3, glass:true }; } return null;
  }
  /** a car, or a wave, against such a pane: the whole of it is an opening then. Returns the torn wall that it counts as */
  glaze(o, h) {
    const d = this.d, { B, f } = o, y = B.y0+(h.base ?? o.y-.9)+.9, D = this.leaf(o, y); if (!D?.glass || d.kept(B, h.x, h.z)) return null; const A = this.area(h.E*(h.share ?? (HOW[h.how] || HOW.car)[1]), 'glass'); if (A < HOLE.person) return null; const t = this.along(f, D.x, D.z); let T = d.tears.find(T => T.B === B && T.f === f.k && T.name === 'glass' && Math.abs(T.t-t) < .2); if (T?.hole && !T.state) return T;
    if (T) { for (const m of T.m) d.marks.fade(m, true); T.state = 0; T.day = d.after.day; } else T = { B, f:f.k, fc:f, m:[], t, y, st:5, name:'glass', hw:D.w, hh:D.h, lim:1.5, seed:Math.floor(Math.random()*1e6), col:MAT.plaster.col, core:2, day:d.after.day, state:0, door:D, hole:null, sum:0 }; T.m = []; if (!this.grow(T, A, { how:h.how, need:h.need, t:o.t, y })) return null; if (!d.tears.includes(T)) d.tears.push(T); return T;
  }
  along(f, x, z) { for (const s of f.S) { const dx = x-s.a[0], dz = z-s.a[1], t = dx*s.ux+dz*s.uz; if (t > -.2 && t < s.L+.2 && Math.abs(dx*s.nx+dz*s.nz) < 1) return s.t+t; } return null; }
  /** the hole that A square metres make at the torn wall T, or null: public houses, bent walls, no room behind. h = { how, need:[width, height] a car wants, t, y of this blow, again:the numbers of a saved one }; old = the hole that is there already */
  plan(T, A, h = {}, old) {
    const { d, g } = this, { B, fc:f } = T, b = g.buildings, D = T.door, P = g.phys; if (!b.stands(B) || f.bent || f.arc || B.hollow || safe(B) || !B.quarter?.solid) return this.no('house'); let t = old ? old.t : T.t; if (D) t = this.along(f, D.x, D.z); const s = t === null ? null : f.S.find(s => t >= s.t-.01 && t <= s.t+s.L+.01); if (!s) return this.no('side');
    const H = { T, B, f, t, ux:s.ux, uz:s.uz, nx:s.nx, nz:s.nz, ox:s.a[0]+s.ux*(t-s.t), oz:s.a[1]+s.uz*(t-s.t), seed:T.seed, core:D ? 2 : T.core, door:!!D, glass:!!D?.glass, car:h.how === 'car' || h.how === 'lorry' || !!old?.car, win:old ? old.win : [], hid:[], row:old ? old.row : -1, state:0, A, solid:null }, X = (u, n) => H.ox+H.ux*u+H.nx*n, Z = (u, n) => H.oz+H.uz*u+H.nz*n;
    // the storey: its floor and its ceiling. At the ground the floor is as high as the pavement in front, so that wheels come in
    const y = T.y-B.y0, k = H.k = y < B.gf-.15 || B.f < 2 ? 0 : 1+Math.max(0, Math.floor((y-B.gf)/B.fh)); H.g = u => { const c = P.cast(X(u, .75), Math.max(T.y, g.city.T(X(u, .75), Z(u, .75))+.8)+.4, Z(u, .75), 0, -1, 0, 30, GR.cam); return c === Infinity ? g.city.T(X(u, .75), Z(u, .75)) : Math.max(T.y, g.city.T(X(u, .75), Z(u, .75))+.8)+.4-c; };
    if (k) { H.F = B.y0+B.gf+(k-1)*B.fh+.02; H.C = H.F+B.fh-.24; } else { H.F = old ? old.F : H.g(h.need ? h.t-t : 0)+.02; H.C = Math.min(B.y0+(B.f < 2 ? B.h-B.par-.22 : B.gf-.22), H.F+3.1); } if (H.C-H.F < 2) return this.no('low');
    // size: a car makes a gate, a ball or a wave something round
    let w = H.car ? clamp(A < 3.6 ? .8+(A-1.36)*.56 : 2.05+(A-3.6)*.33, .8, HOLE.max) : clamp(Math.sqrt(A*1.3), .55, HOLE.max), hi = H.car ? clamp(A/w*1.05, 1.76, 2.7) : A/w, L0 = -1e9, R0 = 1e9, c = 0; if (h.need) { w = Math.max(w, h.need[0]); hi = Math.max(hi, h.need[1]); c = h.t-t; } H.at = h.need ? c : old?.at || 0;
    if (D) { L0 = -D.w+.03; R0 = D.w-.03; c = D.u || 0; w = Math.min(Math.max(w, .95), 2*D.w-.1); hi = Math.min(Math.max(hi, 1.78), D.h*2-.12); H.F = Math.max(H.F, D.y-D.h-.3); if (D.glass) { w = 2*D.w-.04; hi = D.y+D.h-.02-H.F; } } else { L0 = -(t-s.t-.32); R0 = s.t+s.L-.32-t; if (old && !h.need) c = clamp(((h.t ?? t)-t)*.5, -.8, .8); }
    let y0 = H.F, y1 = H.F+hi; if (!H.car && !D) { y0 = Math.max(H.F, (h.y ?? T.y)-hi/2); if (y0-H.F < .5) y0 = H.F; y1 = y0+hi; } if (old) { y0 = Math.min(y0, old.yb); y1 = Math.max(y1, old.yt); } y1 = Math.min(y1, H.C-.08); if (y1-y0 < .4) return this.no('height');
    const G = D ? [] : this.gaps(B, f, t-w-3, t+w+3, y0-B.y0-.1, y1-B.y0+.1); for (const q of G) { q.a -= t; q.b -= t; if (!q.stay) continue; if (q.b < .12) L0 = Math.max(L0, q.b+.2); else if (q.a > -.12) R0 = Math.min(R0, q.a-.2); else return this.no('door'); }
    let l = c-w/2, r = c+w/2; if (l < L0) { r += L0-l; l = L0; } if (r > R0) { l -= r-R0; r = R0; } l = Math.max(l, L0); r = Math.min(r, R0); if (h.again) { l = old.l; r = old.r; y0 = old.yb; y1 = old.yt; } else if (old) { l = Math.min(l, old.l); r = Math.max(r, old.r); } if (r-l < (H.car ? .78 : .45)) return this.no('narrow');
    // a window that is touched falls out with its piece of wall, when there is place for that; else the hole ends before it
    for (const q of G) if (!q.stay && q.a < r+.26 && q.b > l-.26 && !H.win.some(w => Math.abs(w.a-q.a) < .05 && Math.abs(w.u-q.u) < .05)) { const a = Math.min(l, q.a-.08), e = Math.max(r, q.b+.08); if (e-a < HOLE.max+.3 && a > L0-.01 && e < R0+.01) H.win.push(q); else if (q.a > 0) r = Math.max(Math.min(r, q.a-.28), l+.4); else l = Math.min(Math.max(l, q.b+.28), r-.4); } if (r-l < (H.car ? .78 : .45)) return this.no('window');
    H.l = l; H.r = r; H.yb = y0; H.yt = y1; H.L0 = L0; H.R0 = R0; H.need = h.need || old?.need; if (H.need && (H.at-H.need[0]/2 < l-.03 || H.at+H.need[0]/2 > r+.03 || y1-y0 < H.need[1]-.03)) H.need = null; H.free = G.filter(q => !q.stay && !H.win.includes(q)); this.outline(H, D); return this.behind(H, s) ? H : this.no('room');
  }
  /** why the last one could not be (for tests) */
  no(why) { this.why = why; return null; }
  /** left and right end of every course */
  outline(H, D) {
    const { l, r, yb, yt, core, seed } = H, [cx, cy] = D ? [.1, D.sl] : CELL[core], L = H.L = [], R = H.R = [], y0 = D ? D.y-D.h : Math.floor((yb-.02)/cy)*cy, c = (l+r)/2, W = (r-l)/2, U0 = H.ox*H.ux+H.oz*H.uz, walk = yb <= H.F+.02 && W > .38, low = yb <= H.F+.02; H.y0 = y0; H.cy = cy; H.n = clamp(Math.round((yt-y0)/cy), 1, HOLE.rows);
    const snap = (x, j, s) => { if (D || core === 2 || core === 5) return x; const row = Math.round(y0/cy)+j, o = core === 4 ? hash11(row*1.7+3) : core === 0 ? .25 : .5*mod2(row), part = hash(seed+j, s+7) < .45 ? core === 1 ? 3 : 2 : 1, e = cx/part, q = (x+U0)/e+o*part; return ((s < 0 ? Math.floor(q+.35) : Math.ceil(q-.35))-o*part)*e-U0; };
    for (let j = 0; j < H.n; j++) {
      const ya = y0+j*cy, y = ya+cy/2, e = clamp((y-yb)/(yt-yb)), k = low ? 1-.46*Math.pow(clamp((e-.6)/.4), 1.5) : Math.sqrt(Math.max(.1, 1-(2*e-1)**2*.8)), q = i => hash(seed+j*3, i)-.5; let a = c-W*k*(1+q(1)*.22)-q(2)*.10, b = c+W*k*(1+q(3)*.22)+q(4)*.10; if (H.glass) { a = l; b = r; } else if (D) { const g = W*(1-.30*soft(.45, 1, e)); a = c-g-q(1)*.30; b = c+g+q(2)*.30; } a = snap(a, j, -1); b = snap(b, j, 1);
      if (walk && y < H.F+1.8) { a = Math.min(a, c-.41); b = Math.max(b, c+.41); } if (H.need && y < H.F+H.need[1]) { a = Math.min(a, H.at-H.need[0]/2); b = Math.max(b, H.at+H.need[0]/2); } a = Math.max(a, H.L0, l-.35); b = Math.min(b, H.R0, r+.35); for (const w of H.win) if (y > w.u+H.B.y0-.12 && y < w.v+H.B.y0+.12) { a = Math.min(a, w.a-.03-(q(5)+.5)*.10); b = Math.max(b, w.b+.03+(q(6)+.5)*.10); } L.push(a); R.push(Math.max(b, a+.15));
    }
    H.top = y0+H.n*cy; H.bot = low ? H.F : y0; H.area = L.reduce((s, a, j) => s+(R[j]-a)*cy, 0); H.x0 = Math.min(...L); H.x1 = Math.max(...R);
  }
  /** is this height of the wall open at u? */
  open(H, u, y, m = 0) { if (H.low && y < H.y0 && y > H.F-.4) y = H.y0+.01; const j = Math.floor((y-H.y0)/H.cy); return j >= 0 && j < H.n && u > H.L[j]-m && u < H.R[j]+m; }
  /** the room: as wide and deep as the house allows, not into a shop or a lobby that is really there, nor into the ground of a slope */
  behind(H, s) {
    const { g } = this, { B, f, t } = H, b = g.buildings, X = (u, n) => H.ox+H.ux*u+H.nx*n, Z = (u, n) => H.oz+H.uz*u+H.nz*n; let lo = H.x0-.35-hash(H.seed, 61)*1.1, hi = H.x1+.35+hash(H.seed, 62)*1.1; if (H.glass && f.W) { const c = Math.floor(t/f.W)*f.W-t; lo = Math.min(lo, c+.03); hi = Math.max(hi, c+f.W-.03); }   // entrances lie in a niche of the facade kit: the room is as wide as that
    if (!H.k) for (const G of this.d.gates.get(B.id) || []) if (G.f.k === f.k) { if (G.o.b-t < H.x0) lo = Math.max(lo, G.o.b-t+.1); else if (G.o.a-t > H.x1) hi = Math.min(hi, G.o.a-t-.1); }
    const rooms = H.k ? [] : (g.rooms?.plan?.houses.get(B.id)?.l || []), in1 = (x, z) => rooms.some(e => { const p = e.house.done && !e.unit.rent ? e.plan : null; if (!p) return false; const dx = x-p.x, dz = z-p.z, u = dx*p.c-dz*p.s, v = -(dx*p.s+dz*p.c); return Math.abs(u) < p.w/2+.1 && v > -.3 && v < p.d+.1; });
    for (const e of rooms) if (e.f.k === f.k && !e.unit.rent && e.gates.length) { const a = e.unit.a-t, c = e.unit.b-t; if (c <= H.x0+.05) lo = Math.max(lo, c+.1); else if (a >= H.x1-.05) hi = Math.min(hi, a-.1); }
    for (const wide of [1, .9, .5, 0]) { const a = Math.max(lo, H.x0-.06+(lo-H.x0+.06)*wide), c = Math.min(hi, H.x1+.06+(hi-H.x1-.06)*wide); if (a > H.x0-.02 || c < H.x1+.02) { if (wide) continue; return false; } for (const D of DEEP) { let ok = true, top = -1e9; for (let i = 0; i < 5 && ok; i++) { const u = a-.08+(c-a+.16)*i/4; for (const q of [.4, .7, 1]) { const x = X(u, -D*q-.08), z = Z(u, -D*q-.08); if (b.at(x, z) !== B || in1(x, z)) { ok = false; break; } if (!H.k) top = Math.max(top, g.city.T(x, z)); } } if (!ok || top > H.F+.34) continue; if (top > H.F-.02) H.F = top+.03; H.uL = a; H.uR = c; H.D = D; H.low = H.yb <= H.F+.06; return true; } }
    return false;
  }
  // ------------------------------------------------------------------------------------------ open, boarded up, mended
  /** the outline goes to the wall shader: first two texels = height of the first course, height of one, their number, how far the first one reaches down; then left and right ends in metres along the wall */
  tell(H) { if (H.row < 0) { let i = 0; while (this.rows[i]) i++; if (i >= HOLE.slots) return; H.row = i; } this.rows[H.row] = H; const M = this.d.marks, U0 = H.ox*H.ux+H.oz*H.uz, a = [H.y0, H.cy, H.n, H.low && !H.door ? .5 : 0]; for (let j = 0; j < H.n; j++) a.push(H.L[j]+U0, H.R[j]+U0); M.outline(H.row, a); }
  /** a torn wall gets a hole, or a bigger one. A = square metres, h as in plan(). Answers with it, null when there can be none */
  grow(T, A, h = {}) {
    const old = T.hole, H = this.plan(T, A, h, old || h.again); if (!H) return old || null; if (old) { this.unshell(old); this.show(old); } T.hole = H; this.tell(H); let S = this.S.get(T.B.id); if (!S || S.B !== T.B) this.S.set(T.B.id, S = { B:T.B, H:[], C:new Cut(this.g, T.B.quarter, T.B.slot, 'building'), mesh:null, job:0 }); S.H = S.H.filter(q => q !== old && q.T !== T); S.H.push(H); H.S = S; this.cutout(S); S.C.solid(); this.shell(H); this.hide(H); this.d.work.push(this.build(S)); return H;
  }
  cutout(S) { S.C.pieces = S.H.filter(H => H.state < 2).flatMap(H => H.L.map((l, j) => band([H.ox, H.oz], H.ux, H.uz, H.nx, H.nz, j || !H.low ? H.y0+j*H.cy : Math.min(H.F-.12, H.y0), H.y0+(j+1)*H.cy, l, H.R[j], l, H.R[j], .3, .42))); }
  *build(S) {
    const job = ++S.job, G = new Geo(); for (const H of S.H) if (!H.state) { G.H = H; H.li = this.light(H); this.rim(G, H); yield; if (S.job !== job || S.dead) return; this.room(G, H); this.rubble(G, H); yield; if (S.job !== job || S.dead) return; }
    const o = G.n ? G.mesh(this.mat) : null; if (S.C.pieces.length) yield* S.C.apply(true); if (S.job !== job || S.dead) { o?.geometry.dispose(); return; } this.lose(S); S.mesh = o; if (o) this.g.R.scene.add(o);   // wall out and room in at the same moment
  }
  lose(S) { if (S.mesh) { this.g.R.scene.remove(S.mesh); S.mesh.geometry.dispose(); S.mesh = null; } }
  /** what of the facade kit hung on this piece of wall is gone with it: windows, coolers, pipes. Again after the house was dressed anew */
  hide(H) {
    const F = this.g.facades, B = H.B, D = F.E.get(B.id)?.D, d = this.d; for (const [k, S] of d.panes) { const p = S.p; if (p.B !== B || Math.abs((p.x-H.ox)*H.nx+(p.z-H.oz)*H.nz) > .6 || !this.open(H, (p.x-H.ox)*H.ux+(p.z-H.oz)*H.uz, p.y, .1)) continue; d.marks.fade(S.m, true); if (S.board) d.marks.fade(S.board, true); d.prints(S); d.panes.delete(k); } if (!D || H.done === D) return; H.done = D; H.hid = [];
    D.G.forEach((q, g) => { if (q.f?.k !== H.f.k) return; const a = q.a; for (let i = 0; i < q.n; i++) { const o = i*10, dx = a[o+1]-H.ox, dz = a[o+3]-H.oz, u = dx*H.ux+dz*H.uz, n = dx*H.nx+dz*H.nz; if (Math.abs(u) > 6 || Math.abs(n) > 1.3 || a[o+2] > H.top+.5) continue; const b = d.spot.bounds(a[o]); if (!b) continue; const x0 = u+b[0]*a[o+5], x1 = u+b[3]*a[o+5], y0 = a[o+2]+b[1]*a[o+6], y1 = a[o+2]+b[4]*a[o+6]; if (x1 < H.x0 || x0 > H.x1 || y1 < H.bot || y0 > H.top) continue; let c = 0; for (let p = 0; p < 5; p++) for (let r = 0; r < 5; r++) if (this.open(H, x0+(x1-x0)*(p+.5)/5, y0+(y1-y0)*(r+.5)/5)) c++; const was = B.gone?.get(g*4096+i), wide = x1-x0 > 2.4 && (x0 < H.x0-.45 || x1 > H.x1+.45); if (was === 1 || c < (wide ? 2 : 8)) continue; H.hid.push([g, i, was || 0]); const sx = a[o+5], sy = a[o+6], q = [(H.x0-u)/sx-.05, (H.bot-a[o+2])/sy-.4, -3, (H.x1-u)/sx+.05, (H.top-a[o+2])/sy+.05, 3]; F.hide(B, g, i, !wide ? 1 : Array.isArray(was) ? [...was, ...q] : q); } });
  }
  /** ... and is back */
  show(H) { const D = this.g.facades.E.get(H.B.id)?.D; if (H.hid.length) for (const [g, i, w] of H.hid) D ? this.g.facades.hide(H.B, g, i, w) : w ? H.B.gone?.set(g*4096+i, w) : H.B.gone?.delete(g*4096+i); H.hid = []; H.done = null; }
  /** floor, back, sides and lid of the room, and the rubble one drives over. Boxes are thick, nobody falls out behind them */
  shell(H) {
    const P = this.g.phys, yaw = Math.atan2(H.nx, H.nz), C = H.solid = [], w = (H.uR-H.uL)/2, m = (H.uR+H.uL)/2, D = H.D, h = (H.C-H.F)/2, at = (u, y, n, hx, hy, hz) => { const c = P.box(H.ox+H.ux*u+H.nx*n, y, H.oz+H.uz*u+H.nz*n, hx, hy, hz, yaw, { friction:.75 }); c.tag = 'building'; c.gate = H.state ? null : H; C.push(c); }; if (H.state) { at((H.x0+H.x1)/2, (H.bot+H.top)/2, -.03, (H.x1-H.x0)/2, (H.top-H.bot)/2, .03); return; }
    at(m, H.F-.25, -D/2-.1, w+.3, .25, D/2+.08); at(m, H.F+h, -D-.15, w+.3, h+.2, .15); for (const s of [-1, 1]) at(m+s*(w+.15), H.F+h, -D/2, .15, h+.2, D/2); at(m, H.C+.1, -D/2-TH/2, w+.3, .1, D/2);
    const M = this.mound(H, 6, 6), V = []; for (const p of M.p) V.push(H.ox+H.ux*p[0]+H.nx*p[2], p[1]-.02, H.oz+H.uz*p[0]+H.nz*p[2]); if (!H.k) { const c = P.mesh(Float32Array.from(V), Uint32Array.from(M.i), { tag:'building', friction:.8 }); c.gate = H; C.push(c); }
  }
  unshell(H) { for (const c of H.solid || []) this.g.phys.w.removeCollider(c, false); H.solid = null; }
  /** what is kept of it (aftermath.js), and back */
  pack(H) { const c = v => Math.round(v*100); return [c(H.A), c(H.t), c(H.l), c(H.r), c(H.yb), c(H.yt), c(H.F), H.car ? 1 : 0, H.need ? c(H.need[0]) : 0, H.need ? c(H.need[1]) : 0, c(H.at)]; }
  again(T, r) { const [A, t, l, e, yb, yt, F, car, a, b, at] = r.map(v => v/100); T.sum = A > 1 ? Math.pow(A, 1/HOLE.ease) : A; return this.grow(T, A, { how:car ? 'car' : 'blast', again:{ t, l, r:e, yb, yt, F, car:!!car, need:a ? [a, b] : null, at, win:[], row:-1 } }); }
  /** boards over it, with a collider: what lay in the room is out of sight */
  shut(T) { const H = T.hole, S = H?.S; if (!H || H.state) return; H.state = 1; this.unshell(H); this.shell(H); const M = this.d.marks, w = (H.x1-H.x0)/2+.06, u = (H.x0+H.x1)/2, y0 = H.low ? H.F-.02 : H.bot-.05, y1 = H.top+.05, n = Math.max(1, Math.round(w/1.3)); for (let i = 0; i < n; i++) { const q = H.x0-.06+2*w*(i+.5)/n; T.m.push(M.add(MK.board, { x:H.ox+H.ux*q+H.nx*.03, y:(y0+y1)/2, z:H.oz+H.uz*q+H.nz*.03, nx:H.nx, nz:H.nz, w:w/n+(i ? 0 : .02), h:(y1-y0)/2, seed:(T.seed+i*3)%97, pin:true, house:T.B })); } this.d.work.push(this.build(S)); }
  /** the wall is closed again: what is left to see is a patch (aftermath.js) */
  close(T, gone) { const H = T.hole, S = H?.S; if (!H) return; T.hole = null; this.unshell(H); if (!gone) this.show(H); if (H.row >= 0 && this.rows[H.row] === H) this.rows[H.row] = null; S.H = S.H.filter(q => q !== H); if (gone) return; if (S.H.length) { this.cutout(S); S.C.solid(); this.d.work.push(this.build(S)); } else this.drop(S); }
  drop(S, gone) { S.dead = true; this.lose(S); S.C.free(gone); if (this.S.get(S.B.id) === S) this.S.delete(S.B.id); }
  /** the houses of a quarter are gone */
  leave(ids) { for (const id of ids) { const S = this.S.get(id); if (!S) continue; for (const H of S.H) { this.unshell(H); if (this.rows[H.row] === H) this.rows[H.row] = null; H.T.hole = null; } this.drop(S, true); } }
  /** the house was dressed again: its parts are new */
  dress(B) { const S = this.S.get(B.id); if (S) for (const H of S.H) if (H.state < 2) this.hide(H); }
  // ------------------------------------------------------------------------------------------ what one sees
  /** how much daylight reaches a point of the room: the hole as a lamp, and a little that is thrown back by the walls */
  light(H) { const u0 = (H.x0+H.x1)/2, y0 = (H.bot+H.top)/2, A = H.area; return (u, y, n, x, v, z) => { if (n > -.02) return .95; const a = u0-u, b = y0-y, d = -n, q = a*a+b*b+d*d, l = Math.sqrt(q), F = A*Math.max(0, (x*a+v*b+z*d)/l)*d/l/(3.1416*Math.max(q, .35)); return clamp(.012+.80*F+.05*Math.min(1, A/3)*Math.exp(n*.7), 0, .8); }; }
  /** broken blocks around the hole, the inner side of the wall */
  rim(G, H) {
    const c = CORE[H.core].c, k = H.core, th = H.door ? .03 : TH, l = k === 0 ? 28 : 8, inner = PAINT[H.seed%PAINT.length], r = (j, i) => hash(H.seed+j*7, i), tone = (j, i) => { const t = .84+.3*r(j, i); return H.door ? [.40*t,.41*t,.42*t] : [c[0]*t, c[1]*t, c[2]*t]; }, y = j => j <= 0 && H.low ? H.F-.05 : H.y0+j*H.cy;
    for (let j = 0; j < H.n; j++) {
      const a = H.L[j], b = H.R[j], y0 = y(j), y1 = y(j+1), li = [.72,.40,.40,.72]; if (y1-y0 < .01) continue;
      for (const [x, s] of [[a, 1], [b, -1]]) { const col = tone(j, s+3), end = (x, n0, n1, li, q = col) => s > 0 ? G.quad([x,y0,n0], [x,y0,n1], [x,y1,n1], [x,y1,n0], q, l, li) : G.quad([x,y0,n1], [x,y0,n0], [x,y1,n0], [x,y1,n1], q, l, [li[1], li[0], li[3], li[2]]);
        // a hollow block that broke in the middle: two shells and the dark chamber between them; else its smooth end, with the joint of mortar
        if (k === 1 && !H.door && r(j, s+9) < .62) { const x2 = x-s*(.05+.07*r(j, s+12)), q = tone(j, s+20); end(x, 0, -.032, [.75,.7,.7,.75]); end(x, -TH+.032, -TH, [.45,.4,.4,.45]); end(x2, -.032, -TH+.032, [.26,.16,.16,.26], q); const w = (n, o) => { const p = [x2,y0,n], e = [x,y0,n], f = [x,y1,n], g = [x2,y1,n]; o === s > 0 ? G.quad(p, e, f, g, q, l, [.2,.55,.55,.2]) : G.quad(e, p, g, f, q, l, [.55,.2,.2,.55]); }; w(-TH+.032, true); w(-.032, false); G.quad(...(s > 0 ? [[x2,y0,-.032], [x,y0,-.032], [x,y0,-TH+.032], [x2,y0,-TH+.032]] : [[x,y0,-.032], [x2,y0,-.032], [x2,y0,-TH+.032], [x,y0,-TH+.032]]), q, l, .3); }
        else end(x, 0, -th, li); }
      const step = (u0, u1, Y, up) => { if (u1-u0 < .004) return; const q = tone(j, 31); up ? G.quad([u0,Y,0], [u1,Y,0], [u1,Y,-th], [u0,Y,-th], q, l, [.95,.95,.6,.6]) : G.quad([u0,Y,-th], [u1,Y,-th], [u1,Y,0], [u0,Y,0], q, l, [.18,.18,.42,.42]); };
      if (j+1 < H.n) { const a2 = H.L[j+1], b2 = H.R[j+1]; if (a2 > a) step(a, Math.min(a2, b), y1, false); else step(a2, a, y1, true); if (b2 < b) step(Math.max(b2, a), b, y1, false); else step(b, b2, y1, true); } else step(a, b, y1, false); if (!j && !H.low) step(a, b, y0, true);
      if (!H.door) for (const [u0, u1] of [[H.uL, a], [b, H.uR]]) if (u1-u0 > .01) G.quad([u1,y0,-TH], [u0,y0,-TH], [u0,y1,-TH], [u1,y1,-TH], inner, 9, .16, 0);
    }
    if (!H.door) { const Y = H.y0+H.n*H.cy; G.quad([H.uR,Y,-TH], [H.uL,Y,-TH], [H.uL,H.C,-TH], [H.uR,H.C,-TH], inner, 9, .12, 0); if (!H.low) G.quad([H.uR,H.F,-TH], [H.uL,H.F,-TH], [H.uL,H.y0,-TH], [H.uR,H.y0,-TH], inner, 9, .14, 0); } else for (const [u0, u1] of [[H.uL, H.x0+.35], [H.x1-.35, H.uR]]) G.quad([u1,H.F,-TH], [u0,H.F,-TH], [u0,H.C,-TH], [u1,H.C,-TH], [.35,.35,.35], 8, .10, 0);
    // iron: what held the lintel hangs down, slats of a roller door curl inwards
    const n = H.door ? 0 : k === 1 || k === 3 ? 2 : 4; for (let i = 0; i < n; i++) { const j = H.n-1-(i%2), u = H.L[j]+(H.R[j]-H.L[j])*(.12+.76*r(i, 41)), y1 = y(j+1)+.02, h = .18+.5*r(i, 42), o = (r(i, 43)-.4)*.5, s = r(i, 44)-.5; G.rod([[u, y1, -.06-.08*r(i, 45)], [u+s*.08, y1-h*.5, -.07+o*.25], [u+s*.35, y1-h, -.06+o]], .006, IRON, .6); }
    if (H.door && !H.glass) for (let j = 0; j < H.n; j++) for (const s of [-1, 1]) { if (r(j, s+48) < .22) continue; const x = s < 0 ? H.L[j] : H.R[j], q = .05+.34*r(j, s+50)**1.6, y0 = y(j)+.004, y1 = y(j+1)-.004, n1 = -.02-q*(.5+.5*r(j, s+52)), x1 = x-s*q*(.25+.7*r(j, s+56)), d = (r(j, s+54)-.6)*.22*q/.3, t = .30+.16*r(j, s+58), C = [t, t*1.01, t*1.03], p = [[x,y0,-.01], [x1,y0+d,n1], [x1,y1+d*1.2,n1], [x,y1,-.01]]; if (s < 0) { G.quad(...p, C, 26, [.8,.45,.45,.8]); G.quad(p[1], p[0], p[3], p[2], C, 26, .3); } else { G.quad(p[1], p[0], p[3], p[2], C, 26, [.45,.8,.8,.45]); G.quad(...p, C, 26, .3); } }
  }
  /** five plain surfaces and what somebody left there */
  room(G, H) {
    const { uL, uR, F, C, D } = H, th = H.th ?? TH, s = H.seed, r = i => hash(s, i), store = H.door && !H.glass, paint = store ? [.52,.51,.48] : PAINT[s%PAINT.length], [fl, fc] = store ? [8, [.42,.41,.39]] : FLOOR[(s>>3)%FLOOR.length], w = uR-uL; G.sheet([uL,F,0], [uR,F,0], [uL,F,-D], Math.ceil(w/.8), 5, fc, fl, 1); if (H.low) G.quad([H.x0,F-.5,0], [H.x1,F-.5,0], [H.x1,F,0], [H.x0,F,0], CORE[2].c, 8, .8); G.sheet([uL,C,-D], [uR,C,-D], [uL,C,-th], Math.ceil(w/1.1), 3, [.74,.73,.70], 9); G.sheet([uL,F,-D], [uR,F,-D], [uL,C,-D], Math.ceil(w/.9), 3, paint, 9); G.sheet([uL,F,-th], [uL,F,-D], [uL,C,-th], 4, 3, paint, 9); G.sheet([uR,F,-D], [uR,F,-th], [uR,C,-D], 4, 3, paint, 9);
    const li = (u, y, n) => H.li(u, y, n, 0, 0, 1)+.01, put = (u, y, n, a, b, c, col, l, yaw = 0, tilt = 0) => G.box(u, F+y, n, a, b, c, col, l, yaw, tilt);
    if (w > 1.7) { const u = uL+.75+(w-1.5)*r(70), a = (.5+r(71)*.6)*(r(72) < .5 ? 1 : -1); G.quad([u-.42,F,-D+.012], [u+.42,F,-D+.012], [u+.42,F+2.05,-D+.012], [u-.42,F+2.05,-D+.012], [.05,.048,.045], 8, li(u, F+1, -D), 0); for (const x of [-.45, .45]) put(u+x, 1.03, -D+.03, .07, 2.1, .06, [.62,.55,.45], 30); put(u, 2.09, -D+.03, .97, .07, .06, [.62,.55,.45], 30); put(u-.42*Math.sign(a)+.41*Math.cos(a)*Math.sign(a), 1.02, -D+.05+.41*Math.abs(Math.sin(a)), .82, 2.02, .04, [.70,.62,.50], 30, a > 0 ? -a : -a); }
    if (store) { for (let i = 0; i < 4; i++) { const q = r(80+i); put(uL+.35, .25+.42*i, -D+1+(D-1.6)*r(84), .5, .03, 1.3, [.45,.46,.47], 26); if (q < .8) put(uL+.32, .45+.42*i, -D+.8+(D-1.6)*r(90+i), .36, .3, .42, [.60,.46,.30], 31, q); } return; }
    if (D < 1.9) return; const side = r(73) < .5 ? -1 : 1, e = side < 0 ? uL : uR, kind = (s>>5)%4, back = -D+.32;
    if (kind === 0) { put(e-side*.5, .24, back-.02+.68, .95, .34, 1.9, [.75,.73,.70], 23, 0, .02); put(e-side*.5, .55, -D+.06, .98, 1.05, .07, WOOD, 30); put(e-side*1.25, .22, -D+.28, .42, .44, .4, WOOD, 30); }
    else if (kind === 1) { put(e-side*.34, .44, -D+1.05, .62, .86, 1.9, [.74,.73,.70], 30); put(e-side*.33, .89, -D+1.05, .64, .035, 1.94, [.30,.29,.28], 27); put(e-side*.19, 1.75, -D+1.05, .34, .7, 1.9, [.80,.79,.76], 30); put(e-side*1.35, .9, -D+.36, .66, 1.8, .62, [.82,.82,.80], 26); }
    else if (kind === 2) { put(e-side*.47, .22, -D+1.25, .85, .40, 1.9, [.34,.38,.42], 23); put(e-side*.14, .55, -D+1.25, .22, .62, 1.9, [.33,.37,.41], 23); put(e-side*1.55, .22, -D+1.3, .6, .05, 1, WOOD, 30, .3, .5); }
    else { put(e-side*.2, 1, -D+.75, .36, 2, 1.2, WOOD, 30); for (let i = 0; i < 9; i++) put(e-side*(.2+.1*r(100+i)), .25+.42*(i%4), -D+.3+.9*r(110+i), .2, .24, .14, [[.5,.12,.1],[.12,.25,.42],[.62,.55,.4]][i%3], 31, r(120+i)); put(e-side*1.3, .36, -D+.9, .7, .04, 1.2, WOOD, 30, -.2, .32); }
    const u = (uL+uR)/2+.3, n = -D*.5, z = F+(C-F)*.72, q = H.li(u, z, n, 0, 0, 1); G.rod([[u,C,n], [u+.02,z+.1,n+.03]], .004, [.1,.1,.1], q, 0); G.box(u+.02, z, n+.03, .16, .12, .16, [.85,.84,.80], 9, .4, .5, .2, 3, q, 0);
  }
  /** the same room behind a shutter or a garage door of the facade kit that is out (damage.js, `inner`): m, w = middle and half width of the opening along the front, D = how deep */
  store(G, m, w, D) {
    const R = G.hurt, me = this, P = this.g.phys, H = { B:G.B, f:G.f, ox:G.x, oz:G.z, ux:G.nz, uz:-G.nx, nx:G.nx, nz:G.nz, seed:R.seed, core:2, door:true, k:0, F:G.y+.012, C:G.y+G.h+.22, x0:m-w, x1:m+w, bot:G.y, top:G.y+G.h-.1, area:2*w*G.h, uL:m-w-.03, uR:m+w+.03, D, low:true, th:0 }, job = R.job = {}; H.g = u => P.floor(H.ox+H.ux*u+H.nx*.7, H.oz+H.uz*u+H.nz*.7, G.y+.3, 1.5) ?? G.y;
    this.d.work.unshift((function* () { const Q = new Geo(); Q.H = H; H.li = me.light(H); me.room(Q, H); yield; me.rubble(Q, H); yield; if (R.job !== job) return; R.box = Q.mesh(me.mat); me.g.R.scene.add(R.box); })());
  }
  unstore(R) { R.job = null; if (R.box) { this.g.R.scene.remove(R.box); R.box.geometry.dispose(); R.box = null; } }
  /** surface of the heap: points [u, y, n] and triangles, higher in the middle of the hole, thin at its edge */
  mound(H, a, b) {
    const w = (H.x1-H.x0)/2+.45, c = (H.x0+H.x1)/2, up = H.k ? 0 : 1, top = H.k ? .16 : clamp(.05+.03*H.area, .06, H.need ? .11 : .2), p = [], i = [], n0 = up ? 1 : -.02, n1 = -Math.min(2.1, H.D*.8), G = []; for (let x = 0; x <= a; x++) G.push(up ? H.g(c-w+2*w*x/a) : 0);
    for (let y = 0; y <= b; y++) for (let x = 0; x <= a; x++) { const u = c-w+2*w*x/a, n = (n0+(n1-n0)*y/b)*(y ? 1 : .55+.75*hash(H.seed+x*17, 5)), e = Math.min(1, 1.6*(1-Math.abs(2*x/a-1)))*Math.exp(-(((n+.2)/.9)**2)), edge = !x || x === a || !y || y === b, f = n > 0 ? G[x]+(H.F-G[x])*soft(.7, 0, n) : H.F; p.push([u, f+(edge ? -.03 : .012+top*e*(.65+.7*hash(H.seed+x*31, y))), n]); }
    for (let y = 0; y < b; y++) for (let x = 0; x < a; x++) { const o = y*(a+1)+x; i.push(o, o+1, o+a+2, o, o+a+2, o+a+1); } return { p, i, top };
  }
  /** broken blocks inside and on the pavement */
  rubble(G, H) {
    const low = this.d.low, s = H.seed, M = this.mound(H, low ? 7 : 11, low ? 7 : 11), c = H.door ? [.45,.45,.44] : CORE[H.core].c, dust = MAT.plaster.dust, col = c.map((v, i) => (v*.42+dust[i]*.36)*[1.05,1,.90][i]), o = G.n, W = (H.x1-H.x0)/2, m = (H.x0+H.x1)/2; if (!H.door) for (const p of M.p) { const k = .82+.3*hash(s, G.n); G.v(p, 0, 1, 0, col.map(v => v*k), H.li(p[0], p[1], p[2], 0, 1, 0)*.9+.02, 5, soft(-1.7, -.3, p[2])); } if (!H.door) for (const i of M.i) G.I.push(o+i);
    const n = Math.round(clamp((H.door ? 5 : 14)+H.area*(H.door ? 2 : 13), 5, 64)*(low ? .55 : 1)); for (let i = 0; i < n; i++) {
      const r = k => hash(s+i*13, k), g = Math.abs(r(1)+r(2)+r(3)-1.5)/1.5, out = r(4) < (H.k ? .55 : .36), e = r(5), z = .05+.30*e*e*e*(H.need ? .7 : 1), u = m+(r(6)*2-1)*(W+.25), q = out ? .06+g*1.5 : -.26-g*Math.min(2.2, H.D*.7), k = .8+.4*r(7), f = out ? H.k ? H.g(u) : H.g(u)+.01 : H.F, heap = !H.k || !out ? M.top*Math.exp(-(((q+.2)/.9)**2))*.7 : .05*Math.exp(-q), wide = z*(1+r(8)*.8), flat = r(9) < .35;
      const y = f+heap+(flat ? z*.18 : z*.33), red = r(10) < .12; G.box(u, y, q, wide, flat ? z*.34 : z*.75, z*(.8+.5*r(11)), red ? PAINT[s%PAINT.length] : c.map(v => v*k), H.core === 0 && !H.door ? 28 : 8, r(12)*6.28, (r(13)-.5)*(flat ? .5 : 1.2), .42, s+i*17, out ? .85 : undefined, out ? 1 : undefined); }
  }
  // ------------------------------------------------------------------------------------------ cars
  /** before a step of the physics: a car that is fast and heavy enough to go through a wall finds it open and has lost the energy for it */
  ram(c) {
    const v = c.v, m = v.model, K = v.mass > 3500 ? HOW.lorry : HOW.car, sp2 = v.vx*v.vx+v.vz*v.vz; if (.5*v.mass*sp2*K[1] < HOLE.pass) return; const sp = Math.sqrt(sp2), dx = v.vx/sp, dz = v.vz/sp, max = m.len/2+.15+sp*.04; if (!this.g.buildings.at(v.x+dx*(max+.6), v.z+dz*(max+.6)) || c.held > this.g.time) return; const r = this.g.phys.castN(v.x, v.y+.75, v.z, dx, 0, dz, max, GR.cam); if (!r || r.collider.tag !== 'building' || r.collider.gate || Math.abs(r.normal.y) > .3) return;
    const l = Math.hypot(r.normal.x, r.normal.z)||1; let nx = r.normal.x/l, nz = r.normal.z/l; if (nx*dx+nz*dz > 0) { nx = -nx; nz = -nz; } const vn = -(v.vx*nx+v.vz*nz); if (vn < sp*.55) return; const x = v.x+dx*r.timeOfImpact, z = v.z+dz*r.timeOfImpact, d = this.d, o = d.spot.place(x, v.y+.6, z, nx, nz); if (!o.f || !o.B || Math.abs(o.out) > .4 || d.gateOf(o) || d.kept(o.B, x, z)) return; const how = v.mass > 3500 ? 'lorry' : 'car', y = v.y+.95, D = this.leaf(o, y), name = D?.glass ? 'glass' : d.spot.matter(o), E = .5*v.mass*vn*vn, wide = m.wid*Math.abs(v.fx*nx+v.fz*nz)+m.len*.4*Math.abs(v.rx*nx+v.rz*nz);
    const T0 = d.tears.find(T => T.B === o.B && T.f === o.f.k && Math.abs(T.t-o.t) < 1.5 && T.hole), have = T0?.sum || 0, A = this.area(E*K[1]+have*(D?.glass ? 0 : (MAT[name] || MAT.plaster).nose[4]), name), need = [wide+.32, (m.hei || 1.5)+.12]; if (A < need[0]*need[1]*.95) return;
    if (!T0 && !this.plan({ B:o.B, fc:o.f, t:o.t, y, seed:1, core:2, door:D }, A, { how, need, t:o.t })?.need) { c.held = this.g.time+.5; return; } c.lostAt = this.g.time;
    const T = d.wide(Object.assign({}, o), { x, y:v.y+.6, z, nx, ny:0, nz, dx:-nx, dy:0, dz:-nz, E, r:wide/2, how, by:c === this.g.player.car ? 'player' : c, c, dv:vn, vt:Math.abs(v.vx*nz-v.vz*nx), base:v.y, paint:c.c1, need })?.T, H = T?.hole; if (!H?.need) { c.lostAt = 0; c.held = this.g.time+.5; return; } c.hist?.fill(0);
    // what is left of the speed: it came in with vn, the wall took its share and the nose folded
    const v2 = Math.max(2.2, vn*Math.sqrt(Math.max(.05, 1-need[0]*need[1]/A))*.8), J = v.mass*(vn-v2); v.body.applyImpulse({ x:nx*J, y:0, z:nz*J }, true); c.hurt = (c.hurt || 0)+Math.max(1.2, vn-v2); (this.g.cars.ev ||= []).push({ c, dv:Math.max(1.2, vn-v2), x:v.x, y:v.y+.5, z:v.z, px:v.x-nx*m.len*.5, py:v.y+.6, pz:v.z-nz*m.len*.5, l:[0, .55, (v.fx*nx+v.fz*nz < 0 ? 1 : -1)*m.len/2] });
  }
  update() { if (this.warm && !--this.warm) { this.g.R.scene.remove(this.first); this.first.geometry.dispose(); this.first = null; } }
}
