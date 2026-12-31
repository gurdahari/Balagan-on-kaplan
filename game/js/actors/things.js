// Everything people hold, wear and throw comes from one pack (list: docs/THINGS.md). It is fetched after the start; an item gets its mesh when it is first drawn.
//   in a hand, on a head:  bodies.attach('bat', sex, 'handR', ...) like every other prop; the far level is chosen by distance
//   on its own this frame: things.put('brick', x, y, z, quaternion) between bodies.begin() and end()
//   variants of a name:    'pistol~' far level, 'pistol#' without its moving parts, 'pistol#slide' one part (shift it with `off`)
import { THREE, U, std } from '../render/shared.js';
import { loadPack, loadBitmap } from '../core/util.js';
import { SK } from './bodies.js';
const FREE = 23, KEY = /^(\w+?)(~)?(?:#(\w*))?$/;
const BODY = `attribute vec4 aCo; attribute vec2 aUv; uniform float uTime; uniform vec4 uAq[24]; uniform vec3 uAt[24]; uniform int uBn[24]; varying vec3 vCo; varying float vLo;
void place(inout vec3 p,inout vec3 n){ int a=int(aK.w+.5); if(a==${FREE}){ p=qr(aQ,p*aP.w)+aP.xyz; n=qr(aQ,n); return; } vec4 aq=uAq[a],q; vec3 t; boneMix(uBn[a],q,t); p=qr(aQ,(qr(q,qr(aq,p+aK.xyz)+uAt[a])+t)*aP.w)+aP.xyz; n=qr(aQ,qr(q,qr(aq,n))); }
void body(inout vec3 p,inout vec3 n){ vLo=int(aK.w+.5)==${FREE}?1.:0.; float u=(floor((aCo.a*255.+.5)/16.)-1.)/14.; if(u<0.){ place(p,n); return; }
  // cloth of a flag: hangs on its pole (+Y) and blows with the wind of the world, whatever way the pole is held
  float len=length(p.xz)*aP.w,sg=p.x*n.z-p.z*n.x>0.?1.:-1.,sd=fract(aP.x*.137+aP.z*.291+aR.w); vec3 P=vec3(0.,p.y,0.),d=vec3(0.,1.,0.); place(P,d); vec3 w=normalize(vec3(-.8,0.,.45))*(.55+.35*sin(uTime*.9+aP.x*.13+aP.z*.09)),c=w-d*dot(w,d); float cl=length(c); c/=max(cl,.05);
  float hang=clamp(1.1-cl*1.3,.1,.9),ph=uTime*(6.+2.*sd)-u*5.2+sd*40.+p.y*3.,am=.13*len; vec3 m=normalize(cross(c,d)),dn=normalize(c*(1.-hang*.75)+vec3(0.,-1.,0.)*hang); p=P+dn*len+m*sin(ph)*am; n=normalize(m-c*cos(ph)*u*.6)*sg; }
`;
//            metal, rough by material: matte tint sheet metal dark label fabric rubber glass glow plastic wood food leather screen (= label that shines)
const FS = `flat varying vec4 vT; flat varying float vPt; varying vec2 vBu; varying vec3 vCo; varying float vLo; uniform sampler2D uSg,uLb;
const vec2 LK[15]=vec2[15](vec2(0.,.85),vec2(0.,.8),vec2(0.,.75),vec2(1.,.24),vec2(.7,.42),vec2(0.,.5),vec2(0.,.95),vec2(0.,.7),vec2(0.,.07),vec2(0.,.5),vec2(0.,.34),vec2(0.,.55),vec2(0.,.22),vec2(0.,.5),vec2(0.,.2));`;
const MAP = `{ float nd=length(vViewPosition); if(vLo<.5&&nd<1.15&&ign(gl_FragCoord.xy)>(nd-.5)/.65) discard; vec3 c=pow(vCo,vec3(2.2)); if(vPt==1.) c*=pow(vT.rgb,vec3(2.2)); else if(vPt==5.||vPt==14.){ vec2 lu=vec2(vBu.x,1.-vBu.y); float i=floor(mod(vT.a,2.)*255.+.5)-200.; if(i>-.5) lu=((lu*2048.-vec2(370.,1354.))/vec2(130.,150.)*142.+vec2(284.+142.*i,1906.))/2048.; /* bags of the shops: BAGS in tools/things/labels.py */ c*=texture2D(uLb,lu).rgb; } else if(vPt==2.){ float i=floor(mod(vT.a,2.)*255.+.5); c*=texture2D(uSg,(vec2(mod(i,8.),floor(i/8.))+vec2(vBu.x,1.-vBu.y))/8.).rgb; } diffuseColor.rgb=c; }`;

export class Things {
  constructor(bodies) { this.B = bodies; bodies.things = this; this.items = {}; this.made = new Map(); this.lb = { value:null }; this.ready = this.load().catch(e => console.warn('things', e)); }
  async load() {
    const B = this.B, low = B.R.q.tex < 512, [p, im] = await Promise.all([loadPack('assets/things/things.pack.json'), loadBitmap('assets/things/things.webp', low ? { resizeWidth:1024, resizeHeight:1024, resizeQuality:'high' } : {})]);
    const t = this.lb.value = new THREE.Texture(im); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8; t.needsUpdate = true;
    if (!B.signTex.value) { const w = B.signTex.value = new THREE.DataTexture(new Uint8Array([236,232,222,255]), 1, 1); w.colorSpace = THREE.SRGBColorSpace; w.needsUpdate = true; }
    const un = { ...B.un, ...B.pu, uSg:B.signTex, uLb:this.lb }, unit = p.meta.unit.toExponential(), k = (key, o, x = {}) => std({ roughness:.8, ...o }, { key, defs:{ ROOMY:'vT.a>1.5' }, uniforms:un, vs:SK + BODY, vnormal:`vec3 bp=position*${unit}; body(bp,objectNormal);`, vmain:'transformed=bp; vCo=aCo.rgb; vT=aT; vPt=mod(floor(aCo.a*255.+.5),16.); vBu=aUv;', fs:FS, map:MAP + (x.map || ''), rough:'{ vec2 q=LK[int(vPt+.5)]; metalnessFactor=q.x; roughnessFactor=q.y; }', emissive:'if(vPt==9.) totalEmissiveRadiance+=diffuseColor.rgb*1.6; else if(vPt==14.) totalEmissiveRadiance+=diffuseColor.rgb*.75;', final:x.final });
    this.mat = k('thing', {}); // glass darkens and tints what is behind it, reflections stay at full strength
    this.glass = k('thingg', { transparent:true, depthWrite:false, blending:THREE.CustomBlending, blendSrc:THREE.OneFactor, blendDst:THREE.OneMinusSrcAlphaFactor }, { map:' diffuseColor.a=clamp(1.02-.96*max(diffuseColor.r,max(diffuseColor.g,diffuseColor.b)),.06,.94);', final:'outgoingLight=totalDiffuse*diffuseColor.a+totalSpecular; diffuseColor.a=min(1.,diffuseColor.a+dot(totalSpecular,vec3(.3)));' });
    const d = this.depth = new THREE.MeshDepthMaterial(); d.onBeforeCompile = s => { Object.assign(s.uniforms, un, { uTime:U.uTime }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + SK + BODY).replace('#include <begin_vertex>', `vec3 transformed=position*${unit}; vec3 dn=normal; body(transformed,dn);`); }; d.customProgramCacheKey = () => 'thingd';
    const b = p.buf, u = new Uint16Array(b.m.length*2); for (let i = 0, k = 0; i < b.m.length; i++) if (b.m[i] === 2 || b.m[i] === 5 || b.m[i] === 14) { u[i*2] = b.uv[k++]; u[i*2+1] = b.uv[k++]; } b.uv = u; // only printed vertices carry uv in the file
    this.buf = b; this.unit = p.meta.unit; this.items = p.meta.items; return this;
  }
  has(name) { return name in this.items; }
  /** { box, mass, col:{t,c,h}, grip2, tip, tags, parts, ... } of docs/THINGS.md */
  item(name) { return this.items[name]; }
  /** vertices v0.. and index ranges [[i0, n, shift]..] of the pack -> geometry */
  geo(v0, nv, R, it) {
    const b = this.buf, cloth = it.tags.includes('flag'), P = new Int16Array(nv*4), N = new Int8Array(nv*4), C = new Uint8Array(nv*4); for (let i = 0, j = v0; i < nv; i++, j++) { P[i*4] = b.p[j*3]; P[i*4+1] = b.p[j*3+1]; P[i*4+2] = b.p[j*3+2]; N[i*4] = b.n[j*3]; N[i*4+1] = b.n[j*3+1]; N[i*4+2] = b.n[j*3+2]; C[i*4] = b.c[j*3]; C[i*4+1] = b.c[j*3+1]; C[i*4+2] = b.c[j*3+2]; C[i*4+3] = b.m[j]+(cloth && b.m[j] === 2 ? 16*(1+Math.round(b.uv[j*2]/4681)) : 0); }
    if (it.of) { const q = new THREE.Quaternion(...it.turn), v = new THREE.Vector3(), m = it.shift.map(x => x/this.unit); for (let i = 0; i < nv*4; i += 4) { v.set(P[i], P[i+1], P[i+2]).applyQuaternion(q); for (let k = 0; k < 3; k++) P[i+k] = Math.round(v.getComponent(k)+m[k]); v.set(N[i], N[i+1], N[i+2]).applyQuaternion(q); for (let k = 0; k < 3; k++) N[i+k] = Math.round(v.getComponent(k)); } } // the same model held in another way
    let n = 0; for (const r of R) n += r[1]; const X = new Uint16Array(n); n = 0; for (const [i0, k, sh] of R) for (let i = 0; i < k; i++) X[n++] = b.ix[i0+i]-sh;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 4)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('aCo', new THREE.BufferAttribute(C, 4, true)); g.setAttribute('aUv', new THREE.BufferAttribute(b.uv.slice(v0*2, (v0+nv)*2), 2, true)); g.setIndex(new THREE.BufferAttribute(X, 1)); return g;
  }
  /** opaque and glass index ranges of a variant */
  cut(key) {
    const [, name, far, part] = KEY.exec(key) || [], it = this.items[name]; if (!it) return null; const L = it.lod[far ? 1 : 0], P = far ? {} : it.parts || {}; let v0 = L.v0, nv = L.nv, R = [[L.i0, L.ni]];
    if (part) { const p = P[part]; if (!p) return null; v0 = p.v0; nv = p.nv; R = [[p.i0, p.ni]]; } else if (part === '') for (const p of Object.values(P)) R = R.flatMap(([a, n]) => p.i0 < a || p.i0 >= a+n ? [[a, n]] : [[a, p.i0-a], [p.i0+p.ni, a+n-p.i0-p.ni]]).filter(r => r[1] > 0);
    const G = L.i0+L.g0, sh = v0-L.v0, S = [], T = []; for (const [a, n] of R) { const s = Math.max(0, Math.min(n, G-a)); if (s) S.push([a, s, sh]); if (n > s) T.push([a+s, n-s, sh]); } return { it, v0, nv, S, T };
  }
  /** instanced mesh(es) of a variant, made on first use: .more = its glass, .far = far level beyond the distance .d2, nothing beyond .end */
  slot(key) {
    let s = this.made.get(key); if (s !== undefined) return s; const c = this.cut(key); if (!c) { if (this.buf) this.made.set(key, null); return null; } const b = c.it.box, size = Math.max(b[3]-b[0], b[4]-b[1], b[5]-b[2]), B = this.B;
    for (const [R, m] of [[c.T, this.glass], [c.S, this.mat]]) { if (!R.length) continue; const q = B.slot(this.geo(c.v0, c.nv, R, c.it), m, this.depth, m === this.mat && size > .12, 2); q.o.name = key; q.def = c.it.tint; q.more = s; s = q; }
    s.d2 = Math.min(16, 3.2+6*size)**2; s.end2 = Math.min(160, 8+size*170)**2; s.far = null; this.made.set(key, s); if (!key.includes('~') && !key.includes('#')) s.far = this.slot(key + '~'); return s;
  }
  /** the mesh to draw an item with at this place, null = too small to be seen */
  near(name, x, y, z) { const s = this.slot(name); if (!s) return null; const c = this.B.R.cam, p = c.position, k = c.fov/60, d = ((x-p.x)**2+(y-p.y)**2+(z-p.z)**2)*k*k; return d > s.end2 ? null : d > s.d2 && s.far ? s.far : s; }
  /** a thing on its own: place of its origin, turn (quaternion), size, colour of its tint parts, cell of the sign sheet */
  put(name, x, y, z, Q, s = 1, tint, cell = 0, room = false) { for (let p = this.near(name, x, y, z); p; p = p.more) { const o = p.at(), A = p.A; tint ||= p.def; A[o] = x; A[o+1] = y; A[o+2] = z; A[o+3] = s; A[o+4] = Q.x; A[o+5] = Q.y; A[o+6] = Q.z; A[o+7] = Q.w; A[o+8] = A[o+9] = A[o+10] = A[o+11] = A[o+12] = A[o+13] = A[o+14] = 0; A[o+15] = FREE; A[o+16] = tint ? tint[0] : 1; A[o+17] = tint ? tint[1] : 1; A[o+18] = tint ? tint[2] : 1; A[o+19] = (cell+(room ? 510 : 0))/255; } }
}
