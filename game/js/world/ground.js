// Streets, pavements, squares, boulevards, trench, bridges, kerbs and painted markings.
import { CELLARS } from '../../data/cellars.js';
import { THREE, U, Q, std, lit, Geo, GLSL_PARS } from '../render/shared.js';
import { Pool } from '../render/multi.js';
import { hash } from '../core/util.js';
import { WAY } from '../../data/home.js';
import { LAWN } from './grass.js';
import { park, clear } from './park.js';
import { WAVES } from '../../data/park.js';
import { SOIL, around, fill } from './feet.js';
import { bare, feet as mine } from './beachtrees.js';
const ONE = [[0, 1]];
const CH = 256, SIDE = 256;                                                  // render chunk, side of a quarter in metres
export const ORIGIN = 0;
/** the "world" material: picks one of 32 surface materials per vertex, mapped in world space */
export function worldMaterial(tex, opt = {}) {
  const metres = new Float32Array(32); tex.info.forEach(m => metres[m.i] = 1 / m.metres);
  return std({ color:0xffffff, vertexColors:true, side: opt.double ? THREE.DoubleSide : THREE.FrontSide, ...(opt.mat || {}) }, {
    uniforms:{ mC:{value:tex.c}, mN:{value:tex.n}, mS:{value:metres}, mRd:{value:tex.rd} }, under: opt.under ?? 1, indoor: opt.indoor, key:'world' + (opt.indoor || '') + (opt.key || '') + (opt.uvLocal ? 'L' : '') + (opt.inst ? 'I' : ''), defs: { ...(opt.uvLocal ? { UVL:1 } : {}), ...(opt.defs || {}) },
    vs:`${opt.inst ? 'attribute vec4 aI;' : ''} attribute float aL; flat varying int vL; varying vec3 vW; varying vec3 vWn; ${opt.uvLocal ? 'varying vec2 vUvL;' : ''}`,
    vmain:`${opt.inst ? 'vColor.rgb*=aI.rgb;' : ''} vL=int(aL+.5); { vec4 w4=vec4(transformed,1.); vec3 wn=normal;
     #ifdef USE_INSTANCING
      w4=instanceMatrix*w4; wn=mat3(instanceMatrix)*wn;
     #endif
     vW=(modelMatrix*w4).xyz; vWn=normalize(mat3(modelMatrix)*wn); } ${opt.uvLocal ? 'vUvL=uv;' : ''}`,
    fs:`${LAWN} const int WN=${WAVES.length}; const vec2 WV[${WAVES.length}]=vec2[${WAVES.length}](${WAVES.map(w => `vec2(${w[0].toFixed(1)},${w[1].toFixed(1)})`).join(',')}); uniform mediump sampler2DArray mC,mN; uniform sampler2D mRd; uniform float mS[32]; flat varying int vL; varying vec3 vW; varying vec3 vWn; vec4 gNm; vec3 gT,gB; ${opt.uvLocal ? 'varying vec2 vUvL;' : ''}
     vec2 wuv(out vec3 T,out vec3 B){ vec3 a=abs(vWn); 
      #ifdef UVL
       vec3 dp1=dFdx(vW),dp2=dFdy(vW); vec2 d1=dFdx(vUvL),d2=dFdy(vUvL); vec3 q2=cross(dp2,vWn),q1=cross(vWn,dp1); T=normalize(q2*d1.x+q1*d2.x+vec3(1e-6,0.,0.)); B=normalize(q2*d1.y+q1*d2.y+vec3(0.,1e-6,0.)); return vUvL;
      #endif
      if(a.y>.55){T=vec3(1.,0.,0.);B=vec3(0.,0.,-1.);return vec2(vW.x,-vW.z);} vec3 h=normalize(vec3(-vWn.z,0.,vWn.x)); T=-h; B=vec3(0.,1.,0.); return vec2(dot(vW,T),vW.y); }`,
    map:`{ vec2 uvw=wuv(gT,gB); int L=vL; int T=L==64?2:L==65?8:L; float s=mS[min(T,31)]*(L==64?1.7:1.); vec2 u1=vec2(uvw.x,-uvw.y)*s; /* row 0 of the pictures is their top */ vec4 c=texture(mC,vec3(u1,float(T))); vec4 n=texture(mN,vec3(u1,float(T))); if(L==62){ c=vec4(.73,.73,.72,1.); n=vec4(.5,.5,.42,1.); } else if(L==63){ c=vec4(.30,.33,.34,1.); n=vec4(.5,.5,.07,1.); } /* 62: smooth paint, plastic; 63: glass one cannot see through; 65: the stone of a step, clean concrete */
      float far=smoothstep(14.,60.,length(vViewPosition)); float ma=fbm(uvw*.043),mb=vnoise(uvw*.31);
      if(L==64){ /* the promenade by the sea: small dark stones with light curves */ vec2 p=vec2(uvw.x+2166.,uvw.y),q=vec2(p.x*.95186-p.y*.30650,p.x*.30650+p.y*.95186); float g=dot(c.rgb,vec3(.3,.59,.11)),w=0.,fx=fwidth(q.x)+fwidth(q.y); for(int i=0;i<6;i++){ float f=float(i),o=91.+f*6.6+3.4*sin(q.y/(13.+2.3*f)+f*2.1)+1.6*sin(q.y/5.7+f*4.); w=max(w,(1.-smoothstep(.15,.17+fx,abs(q.x-o)))*(.2+.8*smoothstep(-.4,.5,sin(q.y/(21.+f*3.)+f)))); } c.rgb=g*mix(vec3(.62,.625,.64),vec3(1.42,1.40,1.36),w)*(.90+.20*ma); }
      if(L==64&&uvw.x*.30650+uvw.y*.95186<-1260.){ /* Charles Clore: grey waves three metres wide that run from circle to circle (data/park.js) */ vec2 p=vec2(uvw.x+2166.,uvw.y),q=vec2(p.x*.95186-p.y*.30650,p.x*.30650+p.y*.95186); float s0=0.; for(int i=0;i<WN;i++){ vec2 d=q-WV[i]; float r=length(d); s0+=exp(-r*.42); } float f=-log(s0+1e-9)/.42+.9*sin(q.y*.11+q.x*.05),fx=fwidth(f)*.6+.03,m=abs(fract(f/5.4+.22)*2.-1.),dk=smoothstep(.5-fx*.5,.5+fx*.5,m),g=dot(texture(mC,vec3(u1,2.)).rgb,vec3(.3,.59,.11)); c.rgb=g*mix(vec3(1.62,1.50,1.32),vec3(.80,.82,.84),dk)*(.90+.20*ma); }
      if(L<8||L==19||L==32){ vec2 u2=mat2(.788,-.616,.616,.788)*uvw*s*.37+.37; vec3 c2=texture(mC,vec3(u2,float(L))).rgb; if(L<2||L>4) c.rgb=mix(c.rgb,c2,.42+.2*far); }
      if(vW.y<-19.4) c.rgb*=mix(.56,1.,smoothstep(-19.95,-19.45,vW.y));      // wet sand
      #ifdef USE_COLOR_ALPHA
      float feet=1.-vColor.a;      // bare earth around a trunk, shade in a tree pit (world/feet.js)
      #else
      float feet=0.;
      #endif
      if(L==0||L==1){ c.rgb*=vec3(1.34,1.33,1.31); float w=smoothstep(.52,.75,fbm(uvw*.11+7.)); c.rgb*=mix(1.,.80,w)*(.90+.26*ma); c.rgb=mix(c.rgb,c.rgb*vec3(1.05,1.02,.97),mb); }
      else if(L==6){ float g=dot(c.rgb,vec3(.3,.59,.11)); vec4 lw=lawn(uvw); lw.w=max(lw.w,smoothstep(.22,.60,feet+(mb-.5)*.30+(vnoise(uvw*6.3)-.5)*.34)); c.rgb=mix(c.rgb*1.12,g*lw.rgb*1.15,.62); c.rgb=mix(c.rgb,vec3(.27,.215,.145)*(.55+4.2*g),lw.w*.80)*(1.-.35*feet*feet); }
      else if(vWn.y>.5&&(L<8||feet>.001)) c.rgb*=(.86+.28*ma-.06*smoothstep(.6,.85,mb))*(1.-.50*feet*feet);
      else if(L==11){ /* roof tiles: every few tiles another firing; soot, lichen and rain run down the slope */ vec2 sd=normalize(vWn.xz+1e-4),sq=vec2(dot(vW.xz,vec2(-sd.y,sd.x)),vW.y); float g=dot(c.rgb,vec3(.3,.59,.11)),t1=vnoise(sq*vec2(3.6,4.4)),t2=vnoise(sq*vec2(1.05,1.7)+9.),run=fbm(vec2(sq.x*.85,sq.y*.42)+3.); c.rgb=mix(c.rgb,g*vec3(1.24,.95,.78),.34)*(.46+.28*t1+.24*t2+.26*ma); c.rgb=mix(c.rgb,g*vec3(.60,.59,.53),smoothstep(.46,.74,run)*.62); }
      else if(L==8) c.rgb*=.80+.34*fbm(vec2(uvw.x*.25,uvw.y*.07))-.10*smoothstep(.55,.8,vnoise(vec2(uvw.x*2.1,uvw.y*.12)));
      #ifndef INDOOR
       if(abs(vWn.y)<.5&&L<62&&L!=0){ // outer walls: rain has run down them, the foot is splashed, no two metres have quite the same colour
        float hg=vW.y-terH(vW.xz),st=vnoise(vec2(uvw.x*2.3,uvw.y*.13))*.6+vnoise(vec2(uvw.x*.62+4.,uvw.y*.10))*.4,sp=smoothstep(1.5+.8*mb,.0,hg)*step(-.8,hg); c.rgb*=(.80+.18*ma+.12*mb)*(1.-.22*smoothstep(.50,.86,st)); c.rgb=mix(c.rgb,c.rgb*vec3(.66,.60,.52),sp*.62); }
       if(vWn.y>.7&&(L<5||L==64)){ // repairs, cracks, lids, oil on the street; other stones, gum and stains on the pavement. The picture lies along the streets: near the sea they follow the shore
        vec2 rq=(uvw.x<-1000.?mat2(.9519,-.3065,.3065,.9519):mat2(.9976,-.0699,.0699,.9976))*uvw*.025; vec3 rd=texture(mRd,rq).rgb;
        if(L<2){ c.rgb*=rd.r*2.06; float sm=rd.g-.5; n.b=clamp(n.b-sm*1.15,.12,1.); n.rg=mix(n.rg,vec2(.5),smoothstep(.10,.30,sm)); } else c.rgb*=mix(1.,rd.b*2.,L==64?.75:.9); }
      #endif
      diffuseColor.rgb*=c.rgb; gNm=n; 
      #ifndef INDOOR
       if(uWet>.01&&vWn.y>.7){ float pud=smoothstep(.56,.70,fbm(uvw*.16+3.)+uWet*.17-.12*float(L>5&&L<8)); float wt=uWet*(L==6?.35:1.); diffuseColor.rgb*=mix(1.,.56,wt); gNm.b=mix(gNm.b,.34,wt*.75); gNm.b=mix(gNm.b,.045,pud*uWet); gNm.rg=mix(gNm.rg,vec2(.5),pud*uWet); }
      #endif
    }`,
    rough:`roughnessFactor=clamp(gNm.b,.04,1.);`,
    normal: Q.normals ? `{ vec3 tn=vec3(gNm.rg*2.-1.,1.); tn.xy*=1.25*(1.-smoothstep(25.,90.,length(vViewPosition))); vec3 wn=normalize(vWn*(gl_FrontFacing?1.:-1.)); vec3 nn=normalize(gT*tn.x+gB*tn.y+wn); normal=normalize((viewMatrix*vec4(nn,0.)).xyz); }` : '',
  });
}
const F3 = Float32Array, NO = [Int16Array, 4, true], CO = [Uint8Array, 4, true];
/** what the corners carry, per pool */
const SPEC = { ground:{ position:[F3, 3], normal:NO, color:CO, aL:[F3, 1] }, shore:{ position:[F3, 3], normal:NO, color:CO, aL:[F3, 1] }, solid:{ position:[F3, 3], normal:NO, color:CO, aL:[F3, 1] }, kerbs:{ position:[F3, 3], normal:NO, color:CO, aL:[F3, 1], uv:[F3, 2] }, marks:{ position:[F3, 3], normal:NO, uv:[F3, 2], aK:[F3, 3] } };
/** the ground is open over the cellars one can walk into (data/cellars.js: convex pieces [x0, z0, x1, z1, ...]): cuts them out of a tile, exactly along their edges */
function dig(t) {
  const x0 = t.i*128-2, z1 = -t.j*128+2, C = CELLARS.filter(c => c.box[0] < x0+132 && c.box[2] > x0 && c.box[1] < z1 && c.box[3] > z1-132).flatMap(c => c.pieces); return C.length ? carve(t, C) : t;
}
/** convex holes c = { p:[x, z, ...], x0, x1, z0, z1, ok: kinds of ground that are cut (all) } */
function carve(t, C) {
  const { P, H, L, ix } = t, V = [], N = [], I = [], half = (p, ax, az, dx, dz) => { const A = [], B = []; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i+1)%p.length], u = (a[0]-ax)*dz-(a[2]-az)*dx, v = (b[0]-ax)*dz-(b[2]-az)*dx; (u >= 0 ? A : B).push(a); if (u*v < 0) { const k = u/(u-v), m = a.map((q, j) => q+(b[j]-q)*k); A.push(m); B.push(m); } } return [A, B]; }, size = p => { let s = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i+1)%p.length]; s += a[0]*b[2]-b[0]*a[2]; } return Math.abs(s)/2; };
  for (let k = 0; k < ix.length; k += 3) {
    const tri = [0, 1, 2].map(i => { const v = ix[k+i]; return [P[v*3], P[v*3+1], P[v*3+2], H[v]]; }), kind = L[ix[k]], X = tri.map(p => p[0]), Z = tri.map(p => p[2]), lo = Math.min(...X), hi = Math.max(...X), zl = Math.min(...Z), zh = Math.max(...Z); let R = [tri], hit = false;
    for (const c of C) { if (c.ok && !c.ok.has(kind) || c.x0 > hi || c.x1 < lo || c.z0 > zh || c.z1 < zl) continue; const out = []; for (const p of R) { let q = p; const cut = []; for (let i = 0; i < c.p.length && q.length > 2; i += 2) { const j = (i+2)%c.p.length, [a, b] = half(q, c.p[i], c.p[i+1], c.p[j]-c.p[i], c.p[j+1]-c.p[i+1]); if (b.length > 2) cut.push(b); q = a; } if (q.length > 2 && size(q) > .002) { hit = true; out.push(...cut); } else out.push(p); } R = out; }
    if (!hit) { I.push(ix[k], ix[k+1], ix[k+2]); continue; } for (const p of R) { if (size(p) < .002) continue; const n = L.length+V.length; for (const q of p) { V.push(q); N.push(L[ix[k]]); } for (let i = 1; i+1 < p.length; i++) I.push(n, n+i, n+i+1); }
  }
  const n = L.length, p = new Float32Array((n+V.length)*3), h = new Float32Array(n+V.length), l = new Uint8Array(n+V.length); p.set(P); h.set(H); l.set(L); V.forEach((q, i) => { p.set(q.slice(0, 3), (n+i)*3); h[n+i] = q[3]; l[n+i] = N[i]; }); return { ...t, P:p, H:h, L:l, ix:new Uint32Array(I) };
}
/** the promenade between Aviv beach and Gordon, in the frame of data/beach.js: small dark stones with light curves instead of slabs */
const prom = (x, z) => { const u = (x+2166)*.95186+z*.30650, v = (x+2166)*.30650-z*.95186; return u > 84 && u < 134 && v > -560 && v < 1420 || u < 130 && v > -1700 && v < -696; };
/** the part of a tile that is shore (sand, sea bed, breakwater: kinds 38 to 40) or the part that is not; null when there is none */
function shore(t, sea) {
  const { P, H, L, ix } = t; let n = 0; for (let k = 0; k < ix.length; k += 3) if (L[ix[k]] > 37 && L[ix[k]] < 41) n++; if (!n) return sea ? null : t; if (n*3 === ix.length) return sea ? t : null;
  const I = [], V = [], at = new Map(); for (let k = 0; k < ix.length; k += 3) if ((L[ix[k]] > 37 && L[ix[k]] < 41) === sea) for (let i = 0; i < 3; i++) { const v = ix[k+i]; let o = at.get(v); if (o === undefined) { at.set(v, o = V.length); V.push(v); } I.push(o); }
  const p = new Float32Array(V.length*3), h = new Float32Array(V.length), l = new Uint8Array(V.length); const e = t.S && new Uint8Array(V.length); V.forEach((v, i) => { p[i*3] = P[v*3]; p[i*3+1] = P[v*3+1]; p[i*3+2] = P[v*3+2]; h[i] = H[v]; l[i] = L[v]; if (e) e[i] = t.S[v]; }); return { ...t, P:p, H:h, L:l, S:e, ix:new Uint32Array(I) };
}
export class Ground {
  /** what makes the material of the shore (world/sand.js); set before the ground is built, not needed in the worker */
  static shore = null;
  /** bare: only makes the geometry of quarters (world/maker.js, in a worker) */
  constructor(city, tex, R, bare) {
    this.city = city; this.tex = tex; this.group = new THREE.Group(); this.group.name = 'ground'; this.grids = new Map(); this.under = new Set(); /* square metres of the passages under houses (buildings.js) */ this.li = this.lj = 1e9; this.lg = null; this.mat = worldMaterial(tex); this.matD = worldMaterial(tex, { double:true, key:'D' }); this.matS = bare ? { shore:true } : (Ground.shore || worldMaterial)(tex); if (bare) return;
    R.scene.add(this.group); const none = new Float32Array(0), keep = city.buf; city.buf = { cn:none, cv:none, marks:none }; this.kerbs(); this.marks(); city.buf = keep; const cls = sun => [{ far:1e9, sun }, { far:900, sun:[1,1,0] }, { far:190, sun:[1,0,0] }], mk = (n, mat, sun, nv, ni, order) => { const p = new Pool(R, n, mat, SPEC[n], { cls:cls(sun), order, nv, ni }); this.group.add(p.mesh); return p; };
    this.pools = { ground:mk('ground', this.mat, [0,0,0], 3e5, 6e5), shore:mk('shore', this.matS, [0,0,0], 5e4, 1e5), solid:mk('solid', this.matD, [1,1,0], 2e4, 3e4), kerbs:mk('kerbs', this.kerbMat, [0,0,0], 1e5, 15e4), marks:mk('marks', this.markMat, [0,0,0], 3e4, 5e4, 1) };
  }
  /** a quarter as blocks for the pools, its raster of surface kinds and the triangles that carry weight */
  make(q) {
    clear(q); this.q = q; this.city.buf = { ar:[], marks:[], cn:[], cv:[], walls:[], wallk:[], fn:[], hf:[], gt:[], ...q.buf }; this.group.clear(); this.level(); this.tiles = this.decode(); this.raster(); this.meshes(); this.walls(); this.kerbs(); this.marks(); this.fences(); this.arrows(); const o = this.join(); this.group.clear(); return o;
  }
  /** a quarter comes, a quarter goes */
  *add(q, m) { this.grids.set(q.i*4096+q.j, m.grid); this.li = 1e9; const own = q.ground = {}; for (const k in this.pools) if (m[k]) own[k] = yield* this.pools[k].put(m[k]); }
  drop(q) { this.grids.delete(q.i*4096+q.j); this.li = 1e9; for (const k in q.ground) this.pools[k].drop(q.ground[k]); q.ground = null; }
  decode() {
    const b = this.city.buf, out = [], gt = b.gt, feet = this.trees ? around(this.trees.list, this.trees.b, this.q).filter(o => !bare(o.x, o.z)) : []; for (let k = 0; k < gt.length; k += 6) { const [i, j, v0, nv, i0, ni] = gt.subarray(k, k + 6), P = new Float32Array(nv*3), Hr = new Float32Array(nv), L = new Uint8Array(nv), ix = new Uint32Array(ni); for (let v = 0; v < nv; v++) { const x = P[v*3] = i*128 + (b.gv[(v0+v)*2] - 400) / 200, z = P[v*3+2] = -(j*128 + (b.gv[(v0+v)*2+1] - 400) / 200); Hr[v] = b.gh[v0+v] / 1000; P[v*3+1] = Hr[v] + this.city.T0(x, z); L[v] = b.gl[v0+v]; } for (let t = 0; t < ni; t++) ix[t] = b.gi[i0+t]; let t = park(dig({ i, j, P, H:Hr, L, ix }), this.city); const X = i*128, Z = -j*128, F = feet.filter(o => o.x1 > X-2 && o.x0 < X+130 && o.z0 < Z+2 && o.z1 > Z-130).concat(this.trees ? mine(t) : []); if (F.length) t = fill(carve(t, F), F, (x, z) => this.city.T(x, z)); out.push(t); }
    return out;
  }
  // 1 m grid of surface kinds of the quarter: 255 = nothing (building)
  raster() {
    const W = this.gw = SIDE, H = this.gh = SIDE; this.gx = this.q.x0; this.gz = this.q.z0; const g = this.grid = new Uint8Array(W*H).fill(255);
    for (const pass of [0, 1]) for (const t of this.tiles) for (let k = 0; k < t.ix.length; k += 3) { if (t.L[t.ix[k]] === 37 || t.L[t.ix[k]] === 52) continue; const a = t.ix[k]*3, b = t.ix[k+1]*3, c = t.ix[k+2]*3, P = t.P, low = (t.H[a/3]+t.H[b/3]+t.H[c/3])/3 < -.3; if (low !== !!pass) continue;
      const ax = P[a]-this.gx, az = P[a+2]-this.gz, bx = P[b]-this.gx, bz = P[b+2]-this.gz, cx = P[c]-this.gx, cz = P[c+2]-this.gz, mz = Math.max(0, Math.ceil(Math.min(az,bz,cz)-.5)), Mz = Math.min(H-1, Math.floor(Math.max(az,bz,cz)-.5)), d = (bz-cz)*(ax-cx)+(cx-bx)*(az-cz); if (Math.abs(d) < 1e-6) continue;
      for (let z = mz; z <= Mz; z++) { const pz = z+.5; let lo = 1e9, hi = -1e9; for (const [px,pz0,qx,qz] of [[ax,az,bx,bz],[bx,bz,cx,cz],[cx,cz,ax,az]]) if ((pz0<=pz&&qz>pz)||(qz<=pz&&pz0>pz)) { const x = px+(pz-pz0)/(qz-pz0)*(qx-px); lo = Math.min(lo,x); hi = Math.max(hi,x); } for (let x = Math.max(0, Math.ceil(lo-.5)); x < Math.min(W, hi-.5); x++) { const o = z*W+x; if (pass === 0 && low) continue; if (pass === 1 && !low) continue; g[o] = pass ? (g[o] === 255 ? t.L[t.ix[k]] : g[o]) : t.L[t.ix[k]]; } } }
    for (let i = 0; i < g.length; i++) if (g[i] === 53) g[i] = 7;   // light earth of world/park.js
  }
  /** surface type under a wheel or foot (index of SURFACE in data/vehicles.js) */
  /** what wheels roll on: sand, sea bed and breakwaters (38 to 40) are like loose earth */
  surfaceAt(x, y, z) { const c = this.surface(x, z); return c === 255 ? 0 : c > 37 ? 7 : c; }
  surface(x, z) { const i = Math.floor(x/SIDE), j = Math.floor(z/SIDE); if (i !== this.li || j !== this.lj) { this.li = i; this.lj = j; this.lg = this.grids.get(i*4096-j-1); } const c = this.lg ? this.lg[(Math.floor(z)-j*SIDE)*SIDE+Math.floor(x)-i*SIDE] : 255; return c === 255 && this.under.size && this.under.has(Math.floor(x)*65536+Math.floor(z)) ? 2 : c; }
  meshes() {
    const map = new Map(); for (const t of this.tiles) { const k = Math.floor(t.i/2) + ',' + Math.floor(t.j/2); (map.get(k) || map.set(k, []).get(k)).push(t); }
    for (const [, all] of map) for (const sea of [false, true]) {
      const ts = all.map(t => shore(t, sea)).filter(t => t); if (!ts.length) continue;
      let nv = 0, ni = 0; for (const t of ts) { nv += t.L.length; ni += t.ix.length; } const P = new Float32Array(nv*3), N = new Float32Array(nv*3), L = new Uint8Array(nv), C = new Uint8Array(nv*4), I = new Uint32Array(ni); let v0 = 0, i0 = 0;
      for (const t of ts) { P.set(t.P, v0*3); L.set(t.L, v0); for (let a = 0; a < t.L.length; a++) C[(v0+a)*4+3] = 255-(t.S?.[a] || 0); for (let a = 0; a < t.ix.length; a++) I[i0+a] = t.ix[a]+v0; v0 += t.L.length; i0 += t.ix.length; }
      const HH = new Float32Array(nv); { let o = 0; for (const t of ts) { HH.set(t.H, o); o += t.L.length; } }
      for (let a = 0; a < ni; a += 3) { const i0 = I[a], i1 = I[a+1], i2 = I[a+2], q = i0*3, r = i1*3, s = i2*3; if (Math.abs(HH[i0]-HH[i1]) + Math.abs(HH[i0]-HH[i2]) < .004) { if (P[q+2]*0 === 0) { const a2 = (P[r+2]-P[q+2])*(P[s]-P[q])-(P[r]-P[q])*(P[s+2]-P[q+2]), f = Math.sign(a2)*Math.min(1, Math.abs(a2)*4+1e-4);        /* slivers count little */ for (const e of [q,r,s]) { const n = this.city.normal(P[e], P[e+2]); N[e] += n[0]*f; N[e+1] += n[1]*f; N[e+2] += n[2]*f; } } continue; }
        const ux = P[r]-P[q], uy = P[r+1]-P[q+1], uz = P[r+2]-P[q+2], vx = P[s]-P[q], vy = P[s+1]-P[q+1], vz = P[s+2]-P[q+2]; let x = uy*vz-uz*vy, y = uz*vx-ux*vz, z = ux*vy-uy*vx; const m = Math.hypot(x,y,z)||1, w = Math.abs(y) < m*.02 ? 1e-6/m : Math.min(1/m, 4); x *= w; y *= w; z *= w; for (const e of [q,r,s]) { N[e] += x; N[e+1] += y; N[e+2] += z; } }
      for (let v = 0; v < nv; v++) { const m = Math.hypot(N[v*3], N[v*3+1], N[v*3+2]) || 1; N[v*3] /= m; N[v*3+1] /= m; N[v*3+2] /= m; const l = L[v]; let c = [255,255,255]; if (l === 32) { L[v] = 0; c = [214,108,78]; } else if (l === 33) { L[v] = 25; c = [255,255,255]; } else if (l === 34) { L[v] = 8; c = [208,202,190]; } else if (l === 7) c = [235,214,186]; else if (l === 35) { L[v] = 1; c = [232,228,222]; } else if (l === 36) { L[v] = 13; c = [60,110,120]; } else if (l === 37) { L[v] = 8; c = [96,92,84]; } else if (l > 37 && l < 41) { L[v] = l-38; c = [255,255,255]; } else if (l === 4 && prom(P[v*3], P[v*3+2])) L[v] = 64; else if (l === 52) { L[v] = 18; c = [236,222,196]; } else if (l === 53) { L[v] = 5; c = [226,164,118]; } else if (l > 40 && l < 48) { c = SOIL[l][1]; L[v] = SOIL[l][0]; } C.set(c, v*4); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 4, true)); g.setAttribute('aL', new THREE.BufferAttribute(L, 1)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, sea ? this.matS : this.mat); m.receiveShadow = true; m.matrixAutoUpdate = false; this.group.add(m);
    }
  }
  chunked(add) { // helper: distribute geometry builders over chunks
    const m = new Map(); return { at:(x, z) => { const k = Math.floor(x/CH)*4096 + Math.floor(z/CH); let g = m.get(k); if (!g) m.set(k, g = new Geo()); return g; }, all:() => [...m.values()] };
  }
  /** what stays of a wall from one point to another (P = pieces [from, to] in metres) when the way from the door of an institution to the street is open: this.lanes = [[x, z, nx, nz, half width], ...], set by maker.js; hedges and garden walls also leave the fronts of the shops free (this.shops) */
  parts(x0, z0, x1, z1, L, P = [[0, L]], ways = this.lanes) { const ux = (x1-x0)/L, uz = (z1-z0)/L; for (const [x, z, nx, nz, half = 1.15] of ways || []) { const D = nx*uz-nz*ux; if (Math.abs(D) < .35) continue; const s = ((x0-x)*uz-(z0-z)*ux)/D; if (s < .3 || s > 7.5) continue; const t = (x+nx*s-x0)*ux+(z+nz*s-z0)*uz, w = half/Math.abs(D); if (t > -w && t < L+w) P = P.flatMap(([a, b]) => [[a, Math.min(b, t-w)], [Math.max(a, t+w), b]]).filter(q => q[1]-q[0] > .15); } return P; }
  walls() {
    const b = this.city.buf, w = b.walls, B = this.chunked(), S = this.chunked(), at = (x, z) => { const i = Math.floor(x-this.gx), j = Math.floor(z-this.gz); return i >= 0 && j >= 0 && i < SIDE && j < SIDE ? this.grid[j*SIDE+i] : 255; }, sea = k => k > 37 && k < 41; this.wallTris = [];
    for (let k = 0; k < b.wallk.length; k++) for (const [pa, pb] of (b.wallk[k] === 2 && this.lanes?.length ? (q => this.parts(q[0], -q[1], q[2], -q[3], 1e-9+Math.hypot(q[2]-q[0], q[3]-q[1])).map(p => p.map(v => v/(1e-9+Math.hypot(q[2]-q[0], q[3]-q[1])))))(w.subarray(k*8, k*8+4)) : ONE)) { let [x0,y0,x1,y1,b0,t0,b1,t1] = w.subarray(k*8, k*8+8); if (pa > 0 || pb < 1) [x0,y0,x1,y1,b0,t0,b1,t1] = [x0+(x1-x0)*pa, y0+(y1-y0)*pa, x0+(x1-x0)*pb, y0+(y1-y0)*pb, b0+(b1-b0)*pa, t0+(t1-t0)*pa, b0+(b1-b0)*pb, t0+(t1-t0)*pb]; const kind = b.wallk[k], z0 = -y0, z1 = -y1, L = Math.hypot(x1-x0, z1-z0); if (L < .05) continue; { const p = this.city.T(x0, z0), q = this.city.T(x1, z1); b0 += p; t0 += p; b1 += q; t1 += q; } const g = B.at(x0, z0), nx = -(z1-z0)/L, nz = (x1-x0)/L;
      if (kind === 2) { const t = .11, c = [.93,.92,.90], X = (x, z, s, y) => [x+nx*t*s, y, z+nz*t*s]; g.quad(X(x0,z0,1,b0),X(x1,z1,1,b1),X(x1,z1,1,t1),X(x0,z0,1,t0),c,8); g.quad(X(x1,z1,-1,b1),X(x0,z0,-1,b0),X(x0,z0,-1,t0),X(x1,z1,-1,t1),c,8); g.quad(X(x0,z0,1,t0),X(x1,z1,1,t1),X(x1,z1,-1,t1),X(x0,z0,-1,t0),c,8);
        this.wallTris.push([X(x0,z0,1,b0),X(x1,z1,1,b1),X(x1,z1,1,t1),X(x0,z0,1,t0)],[X(x1,z1,-1,b1),X(x0,z0,-1,b0),X(x0,z0,-1,t0),X(x1,z1,-1,t1)],[X(x0,z0,1,t0),X(x1,z1,1,t1),X(x1,z1,-1,t1),X(x0,z0,-1,t0)]); }
      else { const c = kind === 3 ? [.86,.86,.84] : [.80,.79,.76], q = [[x0,b0,z0],[x1,b1,z1],[x1,t1,z1],[x0,t0,z0]], X = (x0+x1)/2, Z = (z0+z1)/2; if (Math.max(t0-b0, t1-b1) < .32 && sea(at(X+nx*.8, Z+nz*.8)) && sea(at(X-nx*.8, Z-nz*.8))) { /* a step inside the sand is sand */ const s = S.at(x0, z0), k = at(X+nx*.8, Z+nz*.8)-38, up = [0,1,0]; s.quad(...q, [1,1,1], k, [0,0,1,1], up); s.quad(...q.slice().reverse(), [1,1,1], k, [0,0,1,1], up); } else g.quad(...q, Math.max(t0-b0, t1-b1) < .32 ? [.94,.93,.91] : c, Math.max(t0-b0, t1-b1) < .32 ? 65 : 8); this.wallTris.push(q); } }
    for (const [D, mat] of [[B, this.matD], [S, this.matS]]) for (const g of D.all()) { if (!g.count) continue; const m = new THREE.Mesh(g.build(), mat); m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; this.group.add(m); }
  }
  kerbs() { // painted Israeli kerbs: red-white no stopping, blue-white paid parking, grey elsewhere
    const b = this.city.buf, B = new Map(); let o = 0, seg = 0; const H = .145, Wd = .16;
    const mat = this.kerbMat = std({ vertexColors:true, roughness:.85 }, { key:'kerb', uniforms:{ mC:{value:this.tex.c}, mN:{value:this.tex.n} }, vs:`varying vec2 vK; varying vec3 vWp;`, vmain:`vK=uv; vWp=transformed;`, fs:`uniform mediump sampler2DArray mC; varying vec2 vK; varying vec3 vWp;`,
      map:`{ vec3 k=texture(mC,vec3(vWp.xz*.33+vWp.y,8.)).rgb; float st=step(.5,fract(vK.x*.5)); float wear=smoothstep(.62,.36,vnoise(vWp.xz*7.)*.6+vnoise(vWp.xz*1.3)*.5+.10); vec3 paint=vK.y<.5?vec3(1.):vK.y<1.5?mix(vec3(.93),vec3(.10,.27,.62),st):vK.y<2.5?mix(vec3(.93),vec3(.70,.10,.09),st):vec3(1.); float j=smoothstep(.0,.03,abs(fract(vK.x)-.5)-.47); float on=step(.5,vK.y); vec3 cc=mix(k*1.05,paint*(.72+.3*k),on*wear); diffuseColor.rgb*=cc*(1.-.45*j); }` });
    for (let k = 0; k < b.cn.length; k++) { const n = b.cn[k]; let s = b.cs[k]; for (let i = 0; i < n-1; i++) { const how = b.ck[seg++], x0 = b.cv[(o+i)*2]/20, z0 = -b.cv[(o+i)*2+1]/20, x1 = b.cv[(o+i+1)*2]/20, z1 = -b.cv[(o+i+1)*2+1]/20, L = Math.hypot(x1-x0, z1-z0); if (L < .02) continue; const key = Math.floor(x0/CH)*4096+Math.floor(z0/CH); let g = B.get(key); if (!g) B.set(key, g = new Geo());
        // which side is the pavement?
        let nx = -(z1-z0)/L, nz = (x1-x0)/L; if (how&1) { nx = -nx; nz = -nz; }
        const kind = how >> 1; const e = Wd, Ya = this.city.T(x0, z0), Yb = this.city.T(x1, z1), A = [x0-nx*.02, Ya-.03, z0-nz*.02], D = [x1-nx*.02, Yb-.03, z1-nz*.02], A2 = [x0, Ya+H, z0], D2 = [x1, Yb+H, z1], A3 = [x0+nx*e, Ya+H, z0+nz*e], D3 = [x1+nx*e, Yb+H, z1+nz*e], uv = [s, kind, s+L, kind], flip = (z1-z0)*nx-(x1-x0)*nz > 0;
        if (flip) { g.quad(D, A, A2, D2, [1,1,1], 0, [s+L,kind,s,kind]); g.quad(D2, A2, A3, D3, [1,1,1], 0, [s+L,kind,s,kind]); } else { g.quad(A, D, D2, A2, [1,1,1], 0, uv); g.quad(A2, D2, D3, A3, [1,1,1], 0, uv); } s += L; } o += n; }
    for (const g of B.values()) { const m = new THREE.Mesh(g.build(), mat); m.receiveShadow = true; m.matrixAutoUpdate = false; this.group.add(m); }
  }
  /** painted lines. Kinds: 0 line, 1 dashed (3 m of 9), 2 double, 3 stop line, 4 zebra, 5 yellow, 6 cycle crossing (green with white squares), 7 yellow dashed, 8 and 9 parts of arrows, white and yellow.
   *  Seen from far away a pattern melts into its mean and a thin line gets paler instead of thinner than a pixel, so nothing crumbles or flickers. aK = kind+width/10, length, dash offset; normal = direction across */
  marks() {
    const b = this.city.buf, M = b.marks, B = new Map();
    const mat = std({ color:0xffffff, roughness:.62, transparent:true, polygonOffset:true, polygonOffsetFactor:-3, polygonOffsetUnits:-6, depthWrite:false }, { key:'marks', uniforms:{ mRd:{value:this.tex.rd} }, vs:`uniform vec2 uRes; varying vec2 vK; varying vec3 vWp; varying float vD2,vPl; flat varying float vKk; flat varying float vW; attribute vec3 aK;`, vnormal:`vec3 mA=objectNormal; objectNormal=vec3(0.,1.,0.);`,
      vmain:`vK=uv; vWp=transformed; vKk=floor(aK.x+.001); vW=fract(aK.x+.001)*10.; vD2=aK.z; vPl=1.; if(vW>.01&&vW<.6&&dot(mA,mA)>.5){ float px=distance(cameraPosition,transformed)*2./(projectionMatrix[1][1]*uRes.y)*.9; if(px>vW){ transformed+=mA*(uv.y<.5?1.:-1.)*(px-vW)*.5; vPl=vW/px; } }`,
      fs:`uniform sampler2D mRd; varying vec2 vK; varying vec3 vWp; varying float vD2,vPl; flat varying float vKk; flat varying float vW;
        float bars(float x,float duty,float w){ w=max(w,1e-4); vec2 q=vec2(x-w*.5,x+w*.5),i=floor(q)*duty+min(fract(q),vec2(duty)); return clamp((i.y-i.x)/w,0.,1.); }`,
      map:`{ float a=vPl,fx=fwidth(vK.x),fy=fwidth(vK.y),fw=max(length(dFdx(vWp.xz)),length(dFdy(vWp.xz))); int k=int(vKk+.5); vec3 col=k==5||k==7||k==9?vec3(.80,.56,.10):vec3(.78,.78,.76); vec2 rq=(vWp.x<-1000.?mat2(.9519,-.3065,.3065,.9519):mat2(.9976,-.0699,.0699,.9976))*vec2(vWp.x,-vWp.z)*.025; float rd=texture2D(mRd,rq).r; // cracks and new asphalt go through the paint
        if(k==1||k==7) a*=bars((vK.x+vD2)/9.,k==1?.34:.333,fx/9.); else if(k==2) a*=mix(smoothstep(.30-fy*.5,.30+fy*.5,abs(vK.y-.5)),.40,smoothstep(.25,.6,fy)); else if(k==4) a*=bars(vK.x/1.05+.25,.5,fx/1.05);
        else if(k==6){ float e=min(vK.y,1.-vK.y)*vW,we=fy*vW; col=mix(vec3(.075,.215,.115),col,bars(vK.x,.5,fx)*(1.-smoothstep(.5-we*.5,.5+we*.5+.001,e))); }
        float w=mix(vnoise(vWp.xz*9.),.5,smoothstep(.03,.09,fw))*.45+mix(vnoise(vWp.xz*2.1),.5,smoothstep(.12,.40,fw))*.40+vnoise(vWp.xz*.35)*.32; a*=.95-smoothstep(.52,1.,w)*.66; a*=smoothstep(.20,.36,rd)*(1.-.35*smoothstep(.60,.72,rd)); if(a<.01) discard; diffuseColor=vec4(col*(.62+.36*rd+.22*mix(vnoise(vWp.xz*23.),.5,smoothstep(.012,.04,fw))),a); }` }); this.markMat = mat;
    for (let k = 0; k < M.length; k += 7) { const [x0,y0,x1,y1,w,kind,d] = M.subarray(k, k+7), z0 = -y0, z1 = -y1, L = Math.hypot(x1-x0, z1-z0); if (L < .05) continue; const W = kind === 2 ? .34 : w, ax = -(z1-z0)/L, az = (x1-x0)/L, nx = ax*W/2, nz = az*W/2; const key = Math.floor(x0/CH)*4096+Math.floor(z0/CH); let g = B.get(key); if (!g) B.set(key, g = { p:[], n:[], u:[], k:[], i:[] });
      const la = this.markY(x0, z0), lb = Math.abs(la) < .05 && L < 14 ? la : this.markY(x1, z1);
      for (const q of W > .3 ? this.city.split([[x0+nx,z0+nz,0,0],[x1+nx,z1+nz,L,0],[x1-nx,z1-nz,L,1],[x0-nx,z0-nz,0,1]]) : [[[x0+nx,z0+nz,0,0],[x1+nx,z1+nz,L,0],[x1-nx,z1-nz,L,1],[x0-nx,z0-nz,0,1]]]) { const o = g.p.length/3; for (const p of q) { g.p.push(p[0], this.city.T(p[0], p[1]) + la + (lb-la)*p[2]/L + .012, p[1]); g.n.push(ax, 0, az); g.u.push(p[2], p[3]); g.k.push(kind+Math.min(W, 9.9)/10, L, d); } for (let i = 1; i < q.length-1; i++) g.i.push(o, o+i, o+i+1); } }
    for (const g of B.values()) this.paint(g);
  }
  paint(g) { const q = new THREE.BufferGeometry(), F = (n, a, s) => q.setAttribute(n, new THREE.BufferAttribute(new Float32Array(a), s)); F('position', g.p, 3); F('normal', g.n, 3); F('uv', g.u, 2); F('aK', g.k, 3); q.setIndex(g.i); const m = new THREE.Mesh(q, this.markMat); m.receiveShadow = true; m.matrixAutoUpdate = false; m.renderOrder = 1; this.group.add(m); }
  /** front garden walls, railings and hedges along the plots, and hoardings round building sites; collected per chunk */
  fences() {
    const F = this.city.buf.fn, B = new Map(), at = (x, z) => { const k = Math.floor(x/CH)*4096+Math.floor(z/CH); let g = B.get(k); if (!g) B.set(k, g = [new Geo(), new Geo()]); return g; }, T = (x, z) => this.city.T(x, z); this.fenceTris = [];
    const seg = (x0, z0, x1, z1, fn) => { const c = this.city.crease(x0, z0, x1, z1); for (let i = 1; i < c.length; i++) { const a = [x0+(x1-x0)*c[i-1], z0+(z1-z0)*c[i-1]], b = [x0+(x1-x0)*c[i], z0+(z1-z0)*c[i]]; fn(a, b, T(...a), T(...b)); } };
    // sloping box between two points: lo/hi above ground, half width w, offset o to the side
    const slab = (g, a, b, ya, yb, lo, hi, w, col, l, nx, nz, ends) => { const P = (p, y, s) => [p[0]+nx*w*s, y, p[1]+nz*w*s]; g.quad(P(a,ya+lo,1),P(b,yb+lo,1),P(b,yb+hi,1),P(a,ya+hi,1),col,l); g.quad(P(b,yb+lo,-1),P(a,ya+lo,-1),P(a,ya+hi,-1),P(b,yb+hi,-1),col,l); g.quad(P(a,ya+hi,1),P(b,yb+hi,1),P(b,yb+hi,-1),P(a,ya+hi,-1),col,l); if (ends) { g.quad(P(a,ya+lo,-1),P(a,ya+lo,1),P(a,ya+hi,1),P(a,ya+hi,-1),col,l); g.quad(P(b,yb+lo,1),P(b,yb+lo,-1),P(b,yb+hi,-1),P(b,yb+hi,1),col,l); } };
    for (let k = 0; k < F.length; k += 6) {
      const x0 = F[k], z0 = -F[k+1], x1 = F[k+2], z1 = -F[k+3], h = F[k+4], kind = F[k+5], L = Math.hypot(x1-x0, z1-z0); if (L < .15) continue; const nx = -(z1-z0)/L, nz = (x1-x0)/L, [g, m] = at(x0, z0), nr = this.city.buf.fk[k/6], j = hash(nr*6, 3)*.16, wall = [[.98,.94,.86],[.94,.92,.88],[.90,.84,.74],[1,.98,.95]][nr%4].map(v => v-j), hd = [.62+j*1.6,.80+j,.50+j], ht = ((WAY.x-x0)*(x1-x0)+(WAY.z-z0)*(z1-z0))/L, open = this.parts(x0, z0, x1, z1, L, Math.abs((WAY.x-x0)*nx+(WAY.z-z0)*nz) < .7 && ht > -WAY.w && ht < L+WAY.w ? [[0, ht-WAY.w], [ht+WAY.w, L]] : [[0, L]], [...this.lanes || [], ...this.shops || []]); /* way to the hero's door */
      for (const [u, v] of open) if (v-u > .15) seg(x0+(x1-x0)*u/L, z0+(z1-z0)*u/L, x0+(x1-x0)*v/L, z0+(z1-z0)*v/L, (a, b, ya, yb) => { if (kind < 2) { slab(g, a, b, ya, yb, -.15, h, .09, wall, 9, nx, nz, 1); slab(g, a, b, ya, yb, h, h+.05, .125, [.88,.86,.82], 8, nx, nz, 1); } if (kind === 1) slab(g, a, b, ya, yb, h-.1, h+.55+j, .27, hd, 21, nx, nz, 1); if (kind === 3) slab(g, a, b, ya, yb, .05, h, .34, hd, 21, nx, nz, 1);
        if (kind === 2) { slab(g, a, b, ya, yb, -.15, .32, .08, wall, 9, nx, nz, 1); for (const y of [.42, h-.04]) m.bar([a[0],ya+y,a[1]],[b[0],yb+y,b[1]],.02,[.16,.18,.17],26,4); const n = Math.max(1, Math.round(Math.hypot(b[0]-a[0], b[1]-a[1])/.16)); for (let i = 0; i < n; i++) { const t = (i+.5)/n, x = a[0]+(b[0]-a[0])*t, z = a[1]+(b[1]-a[1])*t, y = ya+(yb-ya)*t; m.bar([x,y+.34,z],[x,y+h+.05,z],.009,[.16,.18,.17],26,3); } }
        this.fenceTris.push([[a[0],ya-.2,a[1]],[b[0],yb-.2,b[1]],[b[0],yb+Math.max(h,.5),b[1]],[a[0],ya+Math.max(h,.5),a[1]]]); });
    }
    // building sites: corrugated hoarding with a coloured band
    const S = this.city.buf.hf; for (let i = 0; i < S.length; i += 5) { { const x0 = S[i], z0 = -S[i+1], x1 = S[i+2], z1 = -S[i+3], c = [[.80,.84,.86],[.30,.48,.66],[.86,.87,.85],[.35,.55,.42]][S[i+4]], L = Math.hypot(x1-x0, z1-z0); if (L < .5) continue; const nx = -(z1-z0)/L, nz = (x1-x0)/L, [g] = at(x0, z0); seg(x0, z0, x1, z1, (a, b, ya, yb) => { slab(g, a, b, ya, yb, -.1, 2.35, .03, c, 20, nx, nz, 0); slab(g, a, b, ya, yb, 2.35, 2.42, .05, [.5,.5,.5], 26, nx, nz, 0); this.fenceTris.push([[a[0],ya-.2,a[1]],[b[0],yb-.2,b[1]],[b[0],yb+2.4,b[1]],[a[0],ya+2.4,a[1]]]); }); } }
    for (const [g, m] of B.values()) for (const [q, near] of [[g, 0], [m, 1]]) if (q.count) { const o = new THREE.Mesh(q.build(), this.mat); o.castShadow = o.receiveShadow = true; o.geometry.computeBoundingSphere(); o.userData.far = near ? 190 : 900; this.group.add(o); }
  }
  /** arrows on the lanes, from the aerial photo: 0 ahead, 1 left, 2 right, 3 ahead and left, 4 ahead and right, 5 both sides, 6 diamond; +8 = the same in yellow (bus lane) */
  arrows() {
    const A = this.city.buf.ar; if (!A || !A.length) return; const g = { p:[], n:[], u:[], k:[], i:[] }, T = (x, z) => this.city.T(x, z)+this.markY(x, z)+.013;
    const shaft = [[-.075,0],[.075,0],[.075,3.0],[-.075,3.0]], head = [[-.30,3.0],[.30,3.0],[0,4.4]], side = s => [[[s*.07,1.35],[s*.75,2.15],[s*.75,2.35],[s*.0,1.62]],[[s*.62,1.80],[s*1.25,2.55],[s*.62,2.75]]], O = [[0,1.0],[.55,2.2],[0,3.4],[-.55,2.2]], N = [[0,1.36],[.385,2.2],[0,3.04],[-.385,2.2]], rim = O.map((p, i) => [p, O[(i+1)%4], N[(i+1)%4], N[i]]);
    for (let k = 0; k < A.length; k += 4) { const x = A[k], z = -A[k+1], d = A[k+2], t = A[k+3]&7, kind = A[k+3] > 7 ? 9 : 8, fx = Math.cos(d), fz = -Math.sin(d), parts = t === 6 ? rim.slice() : [shaft]; if (t === 0 || t === 3 || t === 4) parts.push(head); if (t === 1 || t === 3 || t === 5) parts.push(...side(1)); if (t === 2 || t === 4 || t === 5) parts.push(...side(-1));
      for (const p of parts) { const o = g.p.length/3, up = p.reduce((a, q, i) => { const r = p[(i+1)%p.length]; return a+q[0]*r[1]-r[0]*q[1]; }, 0) > 0; for (const [u, v] of up ? p.slice().reverse() : p) { const X = x+fx*(v-2.2)+fz*u, Z = z+fz*(v-2.2)-fx*u; g.p.push(X, T(X, Z), Z); g.n.push(0, 0, 0); g.u.push(v, .5); g.k.push(kind, 1, 0); } for (let i = 1; i < p.length-1; i++) g.i.push(o, o+i, o+i+1); } }
    this.paint(g);
  }
  /** the finished meshes become one block per pool (render/multi.js); fences are seen up to 900 m, railings up to 190 m */
  join() {
    const M = new Map(), out = { grid:this.grid }; for (const o of this.group.children) { const at = o.geometry.attributes, k = at.aK ? 'marks' : o.material === this.mat ? 'ground' : o.material === this.matS ? 'shore' : o.material === this.matD ? 'solid' : 'kerbs'; (M.get(k) || M.set(k, []).get(k)).push(o); }
    for (const [k, L] of M) out[k] = Pool.gather(L, SPEC[k], o => o.material === this.matD ? 1 : o.geometry.attributes.aK ? 2 : o.userData.far ? o.userData.far > 500 ? 4 : 8 : 0, 3); return out;
  }
  update() {}
  /** level of the nearest lane over the terrain (0 on streets, down to -7 on the motorway), taken from the levels that the splitter wrote at the ends of the markings and arrows (tools/map/quarters.py) */
  level() {
    const b = this.city.buf, S = this.lv = []; const put = (x0, y0, x1, y1, a, c) => S.push([x0, -y0, x1-x0, y0-y1, a/100, (c-a)/100, 1/((x1-x0)**2+(y1-y0)**2 || 1)]); let any = false; for (const n of ['ml', 'al']) if (b[n]) for (let i = 0; i < b[n].length; i++) if (b[n][i]) any = true; this.flat = !any; if (!any) return;
    for (let k = 0, i = 0; k < b.marks.length; k += 7, i += 2) put(b.marks[k], b.marks[k+1], b.marks[k+2], b.marks[k+3], b.ml[i], b.ml[i+1]); for (let k = 0, i = 0; k < b.ar.length; k += 4, i += 2) { const c = Math.cos(b.ar[k+2])*2.2, s = Math.sin(b.ar[k+2])*2.2; put(b.ar[k]-c, b.ar[k+1]-s, b.ar[k]+c, b.ar[k+1]+s, b.al[i], b.al[i+1]); }
  }
  markY(x, z) { if (this.flat) return 0; let best = 1e9, y = 0; for (const s of this.lv) { const t = Math.min(1, Math.max(0, ((x-s[0])*s[2]+(z-s[1])*s[3])*s[6])), d = (x-s[0]-s[2]*t)**2+(z-s[1]-s[3]*t)**2; if (d < best) { best = d; y = s[4]+s[5]*t; } } return y; }
}
