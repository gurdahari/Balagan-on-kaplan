// The city beyond the quarters that are loaded: every house as plain boxes with a pattern of windows, the ground with a picture taken from above (assets/city/far.webp).
// One draw call. A quarter has two blocks, ground and houses; each goes in the moment in which the real thing is there, and comes back when that leaves (world/quarters.js).
import { THREE, std } from '../render/shared.js';
import { Pool } from '../render/multi.js';
const SIDE = 256, STEP = 32, LOW = .22;                                      // cells of the ground, how far it lies below the real one
const F = Float32Array, SPEC = { position:[F, 3], normal:[Int8Array, 4, true], color:[Uint8Array, 4, true], aW:[F, 3] };
/** what far houses of glass look like; every other style has the colour of its walls and single windows */
const GLASS = { glass_blue:[104,128,152], glass_grey:[122,130,134], glass_dark:[74,82,92], bronze:[112,92,70], fins:[142,150,156] };
/** geometry of all quarters: [[ground, houses], ...] in the order of meta.quarters; runs in the worker */
export function farBlocks(city, quarters) {
  const { sb, sc } = city.buf, out = [], look = city.meta.styles.map(s => GLASS[s]); let k = 0; const make = (nv, ni) => ({ P:new F(nv*3), N:new Int8Array(nv*4), C:new Uint8Array(nv*4).fill(255), W:new F(nv*3), I:new Uint32Array(ni), v:0, i:0 }), done = g => Pool.sort({ position:g.P, normal:g.N, color:g.C, aW:g.W }, g.I, new Uint8Array(g.I.length/3).fill(1), 1);
  for (const [qi, qj, , n] of quarters) {
    const x0 = qi*SIDE, z0 = -(qj+1)*SIDE, m = SIDE/STEP, g = make((m+1)**2, m*m*6); for (let j = 0; j <= m; j++) for (let i = 0; i <= m; i++) { const v = g.v++, x = x0+i*STEP, z = z0+j*STEP; g.P.set([x, city.T(x, z)-LOW, z], v*3); g.N[v*4+1] = 127; if (i < m && j < m) { g.I.set([v, v+m+1, v+m+2, v, v+m+2, v+1], g.i); g.i += 6; } }
    let b = null; if (n) { b = make(n*20, n*30); for (let e = k+n; k < e; k++) {
      const o = k*8, y0 = -sb[o+1]/20+z0+SIDE, cx = x0+sb[o]/20, w = sb[o+2]/40, d = sb[o+3]/40, a = sb[o+4]/1e4, c = Math.cos(a), s = Math.sin(a), T = city.T(cx, y0), lo = sb[o+5]/20, hi = sb[o+6]/20, fl = Math.max(1, sc[k*4+3]), P = [[-w,-d],[w,-d],[w,d],[-w,d]].map(([p, q]) => [cx+p*c-q*s, y0-(p*s+q*c)]), base = lo > .5 ? T+lo : T-1.5, top = T+hi;
      const gl = hi > 14 && look[sb[o+7]], col = gl || [sc[k*4], sc[k*4+1], sc[k*4+2]], quad = (p, nx, ny, nz, uv, kind) => { const v = b.v; p.forEach((q, i) => { b.P.set(q, (v+i)*3); b.N.set([nx, ny, nz], (v+i)*4); b.C.set(col, (v+i)*4); b.W.set([uv[i][0], uv[i][1], kind], (v+i)*3); }); b.v += 4; b.I.set([v, v+1, v+2, v, v+2, v+3], b.i); b.i += 6; };
      let u = (k*37)%101; for (let i = 0; i < 4; i++) { const p = P[i], q = P[(i+1)%4], L = Math.hypot(q[0]-p[0], q[1]-p[1]) || 1, nx = -(q[1]-p[1])/L, nz = (q[0]-p[0])/L, h0 = base-T, n4 = Math.max(1, Math.round(L/3.2)); quad([[p[0], base, p[1]], [q[0], base, q[1]], [q[0], top, q[1]], [p[0], top, p[1]]], Math.round(nx*127), 0, Math.round(nz*127), [[u, h0/hi*fl], [u+n4, h0/hi*fl], [u+n4, fl], [u, fl]], gl ? 1.3 : 1); u += n4+13; }
      quad([P[0], P[1], P[2], P[3]].map(p => [p[0], top, p[1]]), 0, 127, 0, [[0,0],[0,0],[0,0],[0,0]], 2);
    } }
    out.push([done(g), b && done(b)]);
  }
  return out;
}
export class Afar {
  /** pic: the picture of the ground; eve: how many windows are still lit (Buildings.uEve) */
  constructor(R, city, pic, eve) {
    const [x0, y0, x1, y1] = city.meta.box, t = new THREE.Texture(pic); t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = THREE.NoColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Math.min(4, R.q.aniso); t.needsUpdate = true; this.R = R; this.parts = new Map();
    this.mat = std({ vertexColors:true, roughness:.92 }, { key:'afar', tint:false, uniforms:{ uFar:{ value:t }, uBox:{ value:new THREE.Vector4(x0, -y1, 1/(x1-x0), 1/(y1-y0)) }, uEve:eve }, vs:'attribute vec3 aW; varying vec3 vK;', vmain:'vK=aW;',
      fs:`uniform sampler2D uFar; uniform vec4 uBox; uniform float uEve; varying vec3 vK; vec3 gGlow=vec3(0.),gLamp=vec3(0.);
#define AO_AT(m) .86
#define LAMP_AT(m) gLamp
float combs(vec2 x,vec2 w,vec2 a,vec2 b){ w=max(w,vec2(1e-3)); vec2 p=x-w*.5,q=x+w*.5,d=b-a; vec2 i=floor(p)*d+clamp(fract(p)-a,vec2(0.),d),j=floor(q)*d+clamp(fract(q)-a,vec2(0.),d); vec2 r=(j-i)/w; return r.x*r.y; }
float hsh(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }`,
      map:`{ vec3 wp=cameraPosition-vViewPosition*mat3(viewMatrix); vec4 fp=texture2D(uFar,(wp.xz-uBox.xy)*uBox.zw); vec2 fw=fwidth(vK.xy); gLamp=fp.a*vec3(1.,.84,.62); vec3 c=vColor.rgb*vColor.rgb;
 if(vK.z<.5) c=fp.rgb*fp.rgb; else if(vK.z>1.5) c=mix(vec3(.40,.385,.36),c,.35);
 else { bool gl=vK.z>1.15; float g=gl?combs(vK.xy,fw,vec2(.05,.12),vec2(.95,.90)):combs(vK.xy,fw,vec2(.24,.26),vec2(.76,.80)); vec2 id=floor(vK.xy); float k=.17*uEve,l=mix(step(hsh(id),k)*(.45+.55*hsh(id+7.)),k*.72,smoothstep(.6,1.6,max(fw.x,fw.y))); c=gl?mix(c*1.7,c*(.62+.5*hsh(id+3.)),g):mix(c*.88,vec3(.085,.10,.115),g*.80); if(uNight>.01) gGlow=vec3(1.,.82,.58)*g*l*uNight*.26; }
 diffuseColor.rgb=c; }`, emissive:'totalEmissiveRadiance+=gGlow;' });
    this.pool = new Pool(R, 'afar', this.mat, SPEC, { cls:[{ far:1e9, sun:[0,0,1] }], nv:16e4, ni:26e4 }); R.scene.add(this.pool.mesh); this.tex = t;
  }
  /** takes the blocks in, a quarter at a time; on(key, part): is the real thing there already? */
  *fill(quarters, L, on = () => false) { for (let n = 0; n < L.length; n++) { const [i, j] = quarters[n], key = i+'_'+j, own = []; for (let p = 0; p < 2; p++) { own[p] = L[n][p] ? yield* this.pool.put(L[n][p]) : null; } this.parts.set(key, own); for (let p = 0; p < 2; p++) if (on(key, p)) this.show(key, p, false); } }
  /** part 0: ground, 1: houses */
  show(key, part, on) { const h = this.parts.get(key)?.[part]; if (h) this.pool.show(h, on); }
}
