// Cats and dogs: who they are, what they do, how they move and how they are drawn.
//   L.pets.put('dog', x, z, { yaw, owner:person, who:index in PETS, st:'sit' }) -> animal      .drop(a)      .scare(x, z, r)
//   a.on(what, actor)   what = pet feed come play talk shoo; actor = a target of the engine (L.target(person), 'player')
// Drawing: two levels of each kind, one instanced mesh per level, the bones of all animals in one small texture, feet placed by inverse kinematics. Model: tools/life/animals.py
// Nobody can hurt them: they step aside, run from noise and cars, and come back later.
import { THREE, std } from '../render/shared.js';
import { loadPack, clamp, damp, wrap, dist2, hash } from '../core/util.js';
import { PETS } from '../../data/life.js';
import { GR } from '../phys/world.js';
const MAX = 28, R = Math.random, { sin, cos, atan2, acos, sqrt, abs, exp, hypot, PI } = Math, any = l => l[Math.floor(R()*l.length)];
// ---------------------------------------------------------------- poses: numbers of a body, lengths in shoulder heights, angles + = nose or toes down
const K = { y:0, z:1, pit:2, sp:3, sy:4, roll:5, nk:6, hd:7, hy:8, hr:9, ear:10, t1:11, t2:12, t3:13, ty:14 }, F = 15, PN = F+12, LEG = { f:[0, 1], b:[2, 3], fl:[0], fr:[1], bl:[2], br:[3] };
const pose = (...os) => { const P = new Float32Array(PN); for (const o of os) for (const k in o) if (k in K) P[K[k]] = o[k]; else for (const l of LEG[k]) for (let j = 0; j < 3; j++) P[F+l*3+j] = o[k][j]; return P; };
const low = { t1:-.9, t2:.3, t3:.75 }, curl = { t1:1, t2:1.05, t3:1.05 };
const POSE = {
  cat:{ stand:pose(low, { hd:.05 }), happy:pose({ t1:1.35, t2:.15, t3:-.55, nk:-.05, hd:.1 }), sit:pose({ y:-.68, pit:-.535, sp:-.1, nk:.38, hd:.25, t1:-.12, t2:.62, t3:.05, ty:.62, f:[-.16, 0, 0], b:[.5, 0, 1.25] }), lie:pose({ y:-.74, pit:-.03, nk:-.02, hd:.05, t1:-.8, t2:.66, t3:-.06, ty:.5, f:[.3, 0, 1.2], b:[.5, 0, 1.25] }),
    sleep:pose({ y:-.75, sy:.75, sp:.1, nk:.62, hd:.35, hy:1.5, hr:.25, t1:-.85, t2:.85, ty:-1, f:[.2, 0, 1.2], b:[.5, 0, 1.25] }), groom:pose({ y:-.68, pit:-.5, sp:.1, nk:.75, hd:.55, hy:.25, t1:-.15, t2:.62, ty:.6, f:[-.16, 0, 0], fl:[.36, .78, -.9], b:[.5, 0, 1.25] }), stretch:pose({ y:.02, pit:.42, sp:-.05, nk:-.6, hd:-.1, t1:.7, t2:.5, t3:.3, f:[1.05, 0, .5], b:[-.1, 0, -.1] }),
    eat:pose({ y:-.42, pit:.14, nk:.95, hd:.5, t1:-.7, t2:.6, ty:.3, f:[.05, 0, 0], b:[.32, 0, .3] }), alert:pose({ nk:-.22, hd:.18, t1:-.5, t2:-.1, t3:.6 }), arch:pose({ y:.14, pit:-.42, sp:.85, nk:-.05, hd:.15, ear:-1, t1:1.25, t2:.2, t3:.1, f:[-.22, 0, 0], b:[.22, 0, .1] }), pounce:pose({ y:-.42, pit:.12, nk:-.15, hd:.05, t1:-.2, t2:.1, f:[.25, 0, .3], b:[.25, 0, .4] }), run:pose({ nk:.12, hd:0, ear:-.5, t1:.1, t2:-.2, t3:.1 }) },
  dog:{ stand:pose(curl, { nk:.05, hd:.08 }), happy:pose(curl, { nk:-.1, hd:.02 }), sit:pose({ y:-.80, pit:-.72, sp:-.05, nk:.5, hd:.3, t1:.1, t2:.45, ty:.2, f:[-.27, 0, 0], b:[.43, 0, 1.25] }), lie:pose({ y:-.83, pit:-.10, nk:0, hd:.12, t1:-.6, t2:.6, ty:.4, f:[.55, 0, 1.2], b:[.45, 0, 1.25] }),
    sleep:pose({ y:-.84, pit:.02, nk:.85, hd:-.55, hr:.2, ear:-.4, t1:-.65, t2:.65, ty:.7, f:[.6, 0, 1.2], b:[.45, 0, 1.25] }), groom:pose({ y:-.80, pit:-.68, sp:.1, sy:.3, nk:.4, hd:.35, hy:.8, hr:.5, t1:.1, t2:.45, ty:.2, f:[-.27, 0, 0], b:[.43, 0, 1.25], bl:[.8, 1.1, .2] }), stretch:pose({ y:.02, pit:.5, sp:0, nk:-.75, hd:-.1, ...curl, f:[1.05, 0, .6], b:[-.05, 0, -.1] }),
    eat:pose(low, { pit:.3, sp:.2, nk:1.05, hd:.5, t1:.6, t2:.7, t3:.6, f:[.1, 0, 0] }), alert:pose(curl, { nk:-.25, hd:.15 }), arch:pose({ y:-.1, pit:.05, nk:.2, hd:.1, ear:-1, t1:-1.2, t2:-.2 }), pounce:pose({ y:.02, pit:.5, nk:-.75, hd:-.1, ...curl, f:[1, 0, .6], b:[-.05, 0, -.1] }), pee:pose(curl, { roll:-.10, nk:-.1, hd:.1, br:[-.05, .42, -.5] }), paw:pose({ y:-.80, pit:-.72, sp:-.05, nk:.42, hd:.22, t1:.1, t2:.45, ty:.2, f:[-.27, 0, 0], fr:[.55, .85, -.3], b:[.43, 0, 1.25] }), run:pose({ nk:.12, hd:0, ear:-.5, t1:.3, t2:.2, t3:.2 }) },
};
const REST = { cat:['sit', 'sit', 'lie', 'lie', 'groom', 'sleep', 'stretch', 'stand'], dog:['sit', 'lie', 'stand', 'groom'] }, UP = new Set(['stand', 'happy', 'alert', 'eat', 'arch', 'run', 'stretch', 'pounce']);
// ---------------------------------------------------------------- bones
const Q = new Float64Array(26*4), X = new Float64Array(26*3), A4 = [0, 0, 0, 1], B4 = [0, 0, 0, 1], C4 = [0, 0, 0, 1], V3 = [0, 0, 0];
const mul = (o, a, b) => { const x = a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], y = a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], z = a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], w = a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]; o[0] = x; o[1] = y; o[2] = z; o[3] = w; return o; };
/** turn around the own axes: pitch, then yaw, then roll */
const euler = (o, p, y, r = 0) => { o[0] = sin(p/2); o[1] = 0; o[2] = 0; o[3] = cos(p/2); if (y) { C4[0] = 0; C4[1] = sin(y/2); C4[2] = 0; C4[3] = cos(y/2); mul(o, o, C4); } if (r) { C4[0] = 0; C4[1] = 0; C4[2] = sin(r/2); C4[3] = cos(r/2); mul(o, o, C4); } return o; };
const turn = (q, x, y, z) => { const a = q[0], b = q[1], c = q[2], w = q[3], tx = 2*(b*z-c*y), ty = 2*(c*x-a*z), tz = 2*(a*y-b*x); V3[0] = x+w*tx+b*tz-c*ty; V3[1] = y+w*ty+c*tx-a*tz; V3[2] = z+w*tz+a*ty-b*tx; return V3; };
class Bones {
  constructor(meta) {
    this.B = meta.bones; this.i = {}; meta.bones.forEach((b, i) => { this.i[b[0]] = i; }); const I = this.i, p = n => this.B[I[n]][2], leg = (S, a, b, c, d) => { const A = p(a+S), M = p(b+S), W = p(c+S), E = p(d+S); return { ids:[I[a+S], I[b+S], I[c+S], I[d+S]], par:this.B[I[a+S]][1], A, W, E, l1:hypot(M[2]-A[2], M[1]-A[1]), l2:hypot(W[2]-M[2], W[1]-M[1]), r1:atan2(M[2]-A[2], A[1]-M[1]), r2:atan2(W[2]-M[2], M[1]-W[1]), v:hypot(E[2]-W[2], E[1]-W[1]), rv:atan2(E[2]-W[2], W[1]-E[1]) }; };
    this.H = p('armL')[1]; this.legs = [leg('L', 'arm', 'fore', 'hand', 'paw'), leg('R', 'arm', 'fore', 'hand', 'paw'), leg('L', 'thigh', 'shin', 'foot', 'toes'), leg('R', 'thigh', 'shin', 'foot', 'toes')]; this.tall = p('head')[1]+(p('head')[1]-p('neck')[1])*.8;
  }
  /** rotation of bone i = that of its parent times q */
  hang(i, q) { const b = this.B[i], j = b[1], P = this.B[j][2], a = A4; a[0] = Q[j*4]; a[1] = Q[j*4+1]; a[2] = Q[j*4+2]; a[3] = Q[j*4+3]; const v = turn(a, b[2][0]-P[0], b[2][1]-P[1], b[2][2]-P[2]); X[i*3] = X[j*3]+v[0]; X[i*3+1] = X[j*3+1]+v[1]; X[i*3+2] = X[j*3+2]+v[2]; if (q) { mul(B4, a, q); for (let k = 0; k < 4; k++) Q[i*4+k] = B4[k]; } }
  flat(i, a, x, y, z) { Q[i*4] = sin(a/2); Q[i*4+1] = Q[i*4+2] = 0; Q[i*4+3] = cos(a/2); X[i*3] = x; X[i*3+1] = y; X[i*3+2] = z; }
  /** pose -> bones in row r of the texture */
  solve(P, D, r) {
    const I = this.i, H = this.H, h = this.B[0][2], q = D4; euler(q, P[2], 0, P[5]); for (let k = 0; k < 4; k++) Q[k] = q[k]; X[0] = 0; X[1] = h[1]+P[0]*H; X[2] = h[2]+P[1]*H;
    this.hang(I.chest, euler(q, P[3], P[4])); this.hang(I.neck, euler(q, P[6], P[8]*.45)); this.hang(I.head, euler(q, P[7], P[8]*.55, P[9])); this.hang(I.earL, euler(q, P[10]*.75, 0, -P[10]*.3)); this.hang(I.earR, euler(q, P[10]*.75, 0, P[10]*.3)); this.hang(I.tail1, euler(q, P[11], P[14])); this.hang(I.tail2, euler(q, P[12], P[14])); this.hang(I.tail3, euler(q, P[13], P[14]));
    for (let l = 0; l < 4; l++) {
      const L = this.legs[l], [a, b, c, d] = L.ids, back = l > 1, o = F+l*3; this.hang(a, null); const x = X[a*3], Sy = X[a*3+1], Sz = X[a*3+2]; let Ez = L.E[2]+P[o]*H, Ey = L.E[1]+P[o+1]*H, tv = L.rv+P[o+2], Wz = Ez-L.v*sin(tv), Wy = Ey+L.v*cos(tv); let dz = Wz-Sz, dy = Sy-Wy, m = clamp(hypot(dz, dy), abs(L.l1-L.l2)+.002*H, (L.l1+L.l2)*.998); const f = atan2(dz, dy), g = acos(clamp((L.l1*L.l1+m*m-L.l2*L.l2)/(2*L.l1*m), -1, 1)); let t1 = back ? f+g : f-g, Mz = Sz+L.l1*sin(t1), My = Sy-L.l1*cos(t1); const low = .1*H;
      if (!back && My < low && Sy > low) { const u = clamp((Sy-low)/L.l1, -1, 1); t1 = -acos(u); Mz = Sz+L.l1*sin(t1); My = low; } const t2 = atan2(Wz-Mz, My-Wy); Wz = Mz+L.l2*sin(t2); Wy = My-L.l2*cos(t2); Ez = Wz+L.v*sin(tv); Ey = Wy-L.v*cos(tv);
      this.flat(a, L.r1-t1, x, Sy, Sz); this.flat(b, L.r2-t2, x, My, Mz); this.flat(c, L.rv-tv, x, Wy, Wz); this.flat(d, back ? 0 : (P[o+1] > .05 ? .9*Math.min(1, P[o+1]*1.6) : 0), x, Ey, Ez);
    }
    for (let i = 0, o = r*D.w*4; i < this.B.length; i++, o += 8) { const p = this.B[i][2], q = A4; for (let k = 0; k < 4; k++) D.a[o+k] = q[k] = Q[i*4+k]; const v = turn(q, p[0], p[1], p[2]); D.a[o+4] = X[i*3]-v[0]; D.a[o+5] = X[i*3+1]-v[1]; D.a[o+6] = X[i*3+2]-v[2]; }
  }
}
const D4 = [0, 0, 0, 1];
// ---------------------------------------------------------------- drawing
const VS = `attribute vec4 aP,aK,aA,aB,aC,aJ,aW; attribute vec2 aO; uniform highp sampler2D uBo; varying vec3 vR; varying vec3 vRn; varying vec2 vO; flat varying vec4 vA,vB,vC; flat varying float vS;
vec3 qr(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
void body(inout vec3 p,inout vec3 n){ int r=int(aK.z+.5); vec3 P=vec3(0.),N=P; for(int i=0;i<4;i++){ float w=aW[i]; if(w<=0.) continue; int c=int(aJ[i]+.5)*2; vec4 q=texelFetch(uBo,ivec2(c,r),0); P+=w*(qr(q,p)+texelFetch(uBo,ivec2(c+1,r),0).xyz); N+=w*qr(q,n); }
 float s=aK.x,c=aK.y; P*=aP.w; p=vec3(P.x*c+P.z*s,P.y,P.z*c-P.x*s)+aP.xyz; n=normalize(vec3(N.x*c+N.z*s,N.y,N.z*c-N.x*s)); }`;
const FS = `varying vec3 vR; varying vec3 vRn; varying vec2 vO; flat varying vec4 vA,vB,vC; flat varying float vS; uniform vec4 uEy; uniform float uNo; float gE;
float n3(vec3 p){ float k=floor(p.z)*17.; return mix(vnoise(p.xy+k),vnoise(p.xy+k+17.),smoothstep(0.,1.,fract(p.z))); }`;
// pattern: 0 plain, 1 stripes, 2 patches, 3 dark back
const MAP = `{ vec3 p=vR*vC.w,c=vA.rgb,b=vB.rgb; float m=vO.y,pt=vA.a,n=n3(p*3.1+vS),f=n3(p*vec3(34.,30.,15.)),side=abs(vRn.x); gE=0.;
 if(m<.5||m>2.5){ if(pt==1.){ float s=p.y<.62?p.y*27.:p.z*20.+p.y*3.; c=mix(c,b,smoothstep(-.1,.8,sin(s+n*5.2))*(.25+.42*smoothstep(.3,.8,p.y))+.30*smoothstep(1.02,1.2,p.y)*smoothstep(.2,-.3,p.z-.5)); } else if(pt==2.) c=mix(c,b,smoothstep(.50,.56,n3(p*1.65+vS*1.7))); else if(pt==3.) c=mix(c,b,smoothstep(.78,1.12,p.y+n*.22)*smoothstep(-.4,.35,vRn.y+.2));
  float w=1.-smoothstep(.17,.36,p.y+n*.12); w=max(w,smoothstep(.15,.62,-vRn.y)*smoothstep(.45,.6,p.y)); w=max(w,smoothstep(.55,.72,p.z)*smoothstep(-.05,.35,vRn.z)*(1.-smoothstep(1.12,1.32,p.y+n*.15))); w=max(w,1.-smoothstep(.12,.30,length(p-vec3(0.,uNo,uEy.z*vC.w+.06)))); c=mix(c,vec3(.93,.90,.85),w*vB.a); if(m>2.5) c=mix(c,vec3(.80,.55,.50),.6); c*=.80+.40*f; float fz=1.-abs(dot(normalize(vNormal),normalize(vViewPosition))); c*=1.+fz*fz*.45; c*=mix(.42,1.,vO.x); }
 else if(m<1.5){ vec3 e=vR-uEy.xyz*vec3(vR.x<0.?-1.:1.,1.,1.); e/=uEy.w; float r=length(e.xy-vec2(sign(vR.x)*.22,.05)); float pu=uEy.x*vC.w>.1?length(vec2((e.x-sign(vR.x)*.22)*(uNight>.4?1.6:3.4),(e.y-.05)*1.15)):r*1.25; c=mix(vC.rgb*(.65+.6*r),vec3(.02),1.-smoothstep(.50,.62,pu)); c=mix(c,vec3(.03),smoothstep(.80,.96,r)); gE=r<.8?1.:0.; }
 else c=vC.a>3.5?vec3(.42,.22,.20):vec3(.035,.03,.03); diffuseColor.rgb=pow(max(c,0.),vec3(2.2)); }`;
export class Animals {
  constructor(L) {
    this.L = L; this.g = L.g; this.list = L.animals; this.n = 0; this.t = 0; this.homes = new Map(); this.leash = []; this.on = true; const low = this.g.R.q.detail < .7; this.cap = low ? { cat:6, dog:3, r:46 } : { cat:10, dog:5, r:60 }; this.free = Array.from({ length:MAX }, (_, i) => MAX-1-i);
    const g = this.g, boom = (x, z, r) => { if (Number.isFinite(x)) this.scare(x, z, r); }; g.on('crash', c => boom(c?.x ?? c?.v?.x, c?.z ?? c?.v?.z, 26)); g.on('smash', (k, x, z) => boom(x, z, 18)); g.on('shot', e => boom(e?.x, e?.z, 60)); g.on('panic', e => boom(e?.x, e?.z, 30)); g.on('event', e => { if (/^(shot|crash|alarm|shout|shove|hit|topple|smash|spill)$/.test(e.kind)) boom(e.x, e.z, e.kind === 'shout' ? 7 : e.kind === 'shot' ? 60 : 13); });
    this.ready = this.load().catch(e => { console.warn('animals', e); });
  }
  async load() {
    const p = await loadPack('assets/life/animals.pack.json'), low = this.g.R.q.detail < .7; this.B = {}; this.M = {}; this.w = 50; const D = this.D = { w:this.w, a:new Float32Array(this.w*MAX*4) }, T = this.T = new THREE.DataTexture(D.a, this.w, MAX, THREE.RGBAFormat, THREE.FloatType); T.minFilter = T.magFilter = THREE.NearestFilter; T.generateMipmaps = false; T.needsUpdate = true;
    for (const k of ['cat', 'dog']) {
      const B = this.B[k] = new Bones(p.meta[k]), un = { uBo:{ value:T }, uEy:{ value:new THREE.Vector4(...p.meta[k].eye) }, uNo:{ value:p.meta[k].nose[1]/B.H } }; const mat = std({ roughness:.8 }, { key:'pet', uniforms:un, vs:VS, vnormal:'vec3 bp=position*5e-5; vR=bp; vRn=normal; body(bp,objectNormal);', vmain:'transformed=bp; vO=vec2(aO.x/255.,aO.y); vA=aA; vB=aB; vC=aC; vS=aK.w;', fs:FS, map:MAP, rough:'roughnessFactor=vO.y>1.5&&vO.y<2.5?.35:vO.y>.5&&vO.y<1.5?.06:.86; metalnessFactor=0.;', emissive:'totalEmissiveRadiance+=diffuseColor.rgb*gE*uNight*.55;' });
      const dep = new THREE.MeshDepthMaterial(); dep.onBeforeCompile = s => { Object.assign(s.uniforms, un); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n'+VS).replace('#include <begin_vertex>', 'vec3 transformed=position*5e-5,dn=vec3(0.,1.,0.); body(transformed,dn);'); }; dep.customProgramCacheKey = () => 'petd';
      this.M[k] = [low ? 1 : 0, 2].map((l, i) => {
        const g = new THREE.InstancedBufferGeometry(), b = n => p.buf[k+l+n], A = {}; g.setAttribute('position', new THREE.BufferAttribute(b('p'), 4)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(b('n').buffer, b('n').byteOffset, b('n').length), 4, true)); g.setAttribute('aJ', new THREE.BufferAttribute(b('b'), 4)); g.setAttribute('aW', new THREE.BufferAttribute(b('w'), 4, true)); g.setAttribute('aO', new THREE.BufferAttribute(b('c'), 2)); g.setIndex(new THREE.BufferAttribute(b('t'), 1));
        for (const n of ['aP', 'aK', 'aA', 'aB', 'aC']) { const q = A[n] = new THREE.InstancedBufferAttribute(new Float32Array(MAX*4), 4); q.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, q); } g.instanceCount = 0; const m = new THREE.Mesh(g, mat); m.name = 'pets '+k+l; m.frustumCulled = false; m.matrixAutoUpdate = false; m.visible = false; m.receiveShadow = true; m.castShadow = i === 0; m.customDepthMaterial = dep; this.g.R.scene.add(m); return { m, g, A, n:0 };
      });
    }
    const G = new THREE.BufferGeometry(), n = 8*7*2; this.lp = new Float32Array(n*3); G.setAttribute('position', new THREE.BufferAttribute(this.lp, 3).setUsage(THREE.DynamicDrawUsage)); const nn = new Float32Array(n*3); for (let i = 0; i < n; i++) nn[i*3+1] = 1; G.setAttribute('normal', new THREE.BufferAttribute(nn, 3)); this.line = new THREE.LineSegments(G, std({ color:0x7a1f1c, roughness:.7 }, { key:'leash' })); this.line.name = 'leashes'; this.line.frustumCulled = false; this.line.matrixAutoUpdate = false; this.line.visible = false; this.g.R.scene.add(this.line); this.up = true;
  }
  // -------------------------------------------------------------- who is there
  put(kind, x, z, o = {}) {
    if (!this.free.length) this.drop(this.list.reduce((a, b) => a.d2 > b.d2 ? a : b)); const L = PETS[kind], i = o.who ?? Math.floor(R()*L.length), w = L[i % L.length], a = new Pet(this, kind, w, x, z, o); a.row = this.free.pop(); this.list.push(a); return a;
  }
  drop(a) { const i = this.list.indexOf(a); if (i < 0) return; this.list.splice(i, 1); this.free.push(a.row); a.gone = true; a.purr?.stop(.2); a.purr = null; if (a.home) this.homes.set(a.home.key, a.trust); if (a.owner?.dog === a) a.owner.dog = null; }
  /** a loud noise: whoever is near runs away */
  scare(x, z, r) { for (const a of this.list) { const d = dist2(a.x, a.z, x, z); if (d < r*r) a.flee(x, z, 1+(1-sqrt(d)/r)*1.4); } }
  /** cats live at bins, benches and on parked cars, always the same one at the same place; some people walk a dog */
  settle(first) {
    const g = this.g, p = g.player.pos, C = this.cap, r = C.r; let cats = 0, dogs = 0; for (let i = this.list.length-1; i >= 0; i--) { const a = this.list[i]; if (a.keep) continue; if (a.d2 > (r+16)**2 || a.owner?.gone) { if (a.d2 > 26*26) { this.drop(a); continue; } a.owner = null; } a.kind === 'cat' ? cats++ : dogs++; }
    const far = d => first || d > 24*24; if (cats < C.cat && !g.player.indoors) {
      const P = g.phys, night = g.sky.night > .5 ? 1.5 : 1; let b = null; const taken = k => this.list.some(a => a.home?.key === k);
      for (let i = Math.floor((p.x-r)/64); i <= Math.floor((p.x+r)/64) && !b; i++) for (let j = Math.floor((p.z-r)/64); j <= Math.floor((p.z+r)/64) && !b; j++) for (const e of P.scells.get(i*4096+j)?.l || []) { const K = e.o?.K, h = K && HOME[K.name]; if (!h || e.off || hash(e.o.i*7+3, K.name.length*31) > h[0]*night) continue; const it = K.items[e.o.i], d = dist2(it.x, it.z, p.x, p.z), key = K.name+e.o.i; if (d > r*r || !far(d) || taken(key)) continue; b = { key, x:it.x, z:it.z, y:it.y, top:h[1], n:e.o.i }; break; }
      if (!b) g.cars.nearParked(p.x, p.z, r, c => { if (b || c.v || c === g.player.car || !/sedan|hatch|suv/.test(c.type)) return; const h = hash(Math.round(c.x*3), Math.round(c.z*3)); if (h > .05*night) return; const key = 'car'+Math.round(c.x)+','+Math.round(c.z), d = dist2(c.x, c.z, p.x, p.z); if (!far(d) || taken(key)) return; const m = g.look.model(c.type), s = -m.len*.06; b = { key, x:c.x+sin(c.yaw)*s, z:c.z+cos(c.yaw)*s, y:c.y ?? 0, top:m.hei-.02, n:Math.round(h*1e6), car:c }; });
      if (b) { const up = b.top > 0 && hash(b.n, 5) < .8, side = hash(b.n, 9)*6.28; let x = b.x, z = b.z; if (!up) for (let k = 0; k < 6; k++) { const a = side+k, X = b.x+sin(a)*1.3, Z = b.z+cos(a)*1.3; if (this.stand(X, Z)) { x = X; z = Z; break; } } const a = this.put('cat', x, z, { who:Math.floor(hash(b.n, 17)*997), yaw:hash(b.n, 3)*6.28, st:up ? any(['lie', 'lie', 'sleep', 'groom']) : any(['sit', 'lie', 'groom']), y:up ? b.y+b.top : undefined }); a.home = b; a.up = up; a.trust = this.homes.get(b.key) ?? .2+hash(b.n, 21)*.4; a.T = 10+R()*30; return true; }
    }
    if (dogs < C.dog && g.bodies.ready) for (const q of g.people.near) if (!q.dog && q.state === 'walk' && !q.mission && !q.own && !q.life && !q.job && !q.keep && hash(q.id ?? 0, 77) < .13) { const d = dist2(q.x, q.z, p.x, p.z); if (!far(d) || d > r*r) continue; const a = this.put('dog', q.x-cos(q.yaw)*.6, q.z+sin(q.yaw)*.6, { owner:q, yaw:q.yaw, y:q.y0, who:Math.floor(hash(q.id, 13)*997) }); a.trust = .5; q.dog = a; return true; }
    return false;
  }
  /** may an animal stand here: no house, no carriageway */
  stand(x, z) { const s = this.g.ground.surface(x, z); return s !== 255 && s > 1; }
  // -------------------------------------------------------------- every frame
  update(dt) {
    const g = this.g; if (!this.up || !g.started) return; const p = g.player.pos, cam = g.R.cam.position; if ((this.t -= dt) <= 0 && this.on) { this.t = .5; if (!this.filled) { this.filled = true; for (let i = 0; i < 6 && this.settle(true); i++); } else this.settle(false); }
    for (const k in this.M) for (const m of this.M[k]) m.n = 0; let any = 0, ln = 0; for (let i = this.list.length-1; i >= 0; i--) {
      const a = this.list[i]; a.d2 = dist2(a.x, a.z, p.x, p.z); a.step(dt); if (a.gone) continue; const dx = a.x-cam.x, dz = a.z-cam.z, c = dx*dx+dz*dz; if (c > 72*72) continue; const M = this.M[a.kind][c < (a.kind === 'cat' ? 9 : 13)**2 ? 0 : 1], n = M.n++, A = M.A, B = this.B[a.kind]; if (c < 40*40 || !a.drawn) { B.solve(a.P, this.D, a.row); a.drawn = true; any = 1; }
      const k = n*4; A.aP.array.set([a.x, a.y, a.z, a.size], k); A.aK.array.set([sin(a.yaw), cos(a.yaw), a.row, a.seed], k); A.aA.array.set(a.ca, k); A.aB.array.set(a.cb, k); const C = a.cc; C[3] = 1/B.H; A.aC.array.set(C, k); if (a.owner && !a.owner.gone && ln < 8 && c < 26*26) ln = this.rope(a, ln);
    }
    if (any) this.T.needsUpdate = true; for (const k in this.M) for (const m of this.M[k]) { m.m.visible = m.n > 0; m.g.instanceCount = m.n; if (m.n) for (const q in m.A) m.A[q].needsUpdate = true; } if (this.line.visible = ln > 0) { this.line.geometry.setDrawRange(0, ln*14); this.line.geometry.attributes.position.needsUpdate = true; }
  }
  rope(a, n) { const o = a.owner, s = sin(o.yaw), c = cos(o.yaw), x0 = o.x-c*.3+s*.08, z0 = o.z+s*.3+c*.08, y0 = (o.y ?? o.y0)+.86, H = this.B.dog.H*a.size, x1 = a.x+sin(a.yaw)*H*.55, z1 = a.z+cos(a.yaw)*H*.55, y1 = a.y+H*1.25, sag = Math.max(.02, 1.5-hypot(x1-x0, y1-y0, z1-z0))*.32, L = this.lp; let k = n*42; for (let i = 0; i < 7; i++) for (const t of [i/7, (i+1)/7]) { L[k++] = x0+(x1-x0)*t; L[k++] = y0+(y1-y0)*t-sag*4*t*(1-t); L[k++] = z0+(z1-z0)*t; } return n+1; }
}
// share of places with a cat, height it lies on (0 = beside it)
const HOME = { greenbin:[.8, 0], cage:[.8, 0], bench:[.12, .46], cabinet:[.32, 0], planter:[.2, 0], shelter:[.9, 0], bin:[.14, 0], playground:[.6, 0], motopark:[.1, 0], recycling:[.5, 0] };
const hex = (s, a) => [parseInt(s.slice(0, 2), 16)/255, parseInt(s.slice(2, 4), 16)/255, parseInt(s.slice(4, 6), 16)/255, a];
let NR = 0;
// ---------------------------------------------------------------- one animal
class Pet {
  constructor(S, kind, w, x, z, o) {
    this.S = S; this.id = 90000+NR; this.busy = false; this.animal = this.kind = kind; this.w = w; this.name = [w.he, w.en]; this.sex = w.sex || 'm'; this.x = x; this.z = z; this.y = o.y ?? S.g.phys.floor(x, z, S.g.player.pos.y+2.2, 6) ?? 0; this.ty = this.y; this.yaw = o.yaw ?? R()*6.28; this.size = w.s || 1; this.seed = (NR++*7.31) % 97; this.owner = o.owner || null; this.keep = o.keep; this.trust = .4; this.v = 0; this.ph = R(); this.d2 = 0; this.time = 0; this.T = 2+R()*6; this.st = o.st || (this.owner ? 'follow' : 'sit'); this.pose = this.st === 'follow' ? 'stand' : this.st; this.fy = 0; this.wag = 0; this.look = null; this.lookT = 0; this.tags = [];
    this.ca = hex(w.a, w.p || 0); this.cb = hex(w.b || w.a, w.w || 0); this.cc = hex(w.e || (kind === 'cat' ? 'c8b13a' : '4a2c14'), 0); const B = POSE[kind][this.pose] || POSE[kind].stand; this.P = Float32Array.from(B); this.G = new Float32Array(PN);
  }
  get bones() { return this.S.B[this.kind]; } get leash() { return !!this.owner; }
  free(x, z) { return this.S.stand(x, z); }
  /** walks or runs to a place; then does f */
  go(x, z, v, f, st = 'go') { this.st = st; this.tx = x; this.tz = z; this.tv = v; this.then = f || null; this.goT = this.time+hypot(x-this.x, z-this.z)/v+2.5; this.up && this.hop(); }
  /** down from a car or a bench */
  hop() { if (!this.up) return; this.up = false; const dx = this.tx-this.x, dz = this.tz-this.z, d = hypot(dx, dz) || 1, k = Math.min(1, 1.5/d); let x = this.x+dx*k, z = this.z+dz*k; const y = this.S.g.phys.floor(x, z, this.y+.4, 4) ?? this.y; this.jump = { t:0, d:.38, x0:this.x, y0:this.y, z0:this.z, x1:x, y1:y, z1:z, h:.22 }; }
  rest(st, T) { this.st = this.pose = st; this.v = 0; this.T = this.time+(T ?? 8+R()*25); this.then = null; }
  flee(x, z, k = 1) {
    if (this.st === 'flee' && this.time < this.goT-1.5) return; if (this.owner) { this.pose = 'arch'; this.poseT = this.time+2.5; this.lookAt({ x, z }, 3); if (R() < .6) this.voice(); return; } if (this.purr) { this.purr.stop(.2); this.purr = null; } let b = null, bs = -1e9; const a0 = atan2(this.x-x, this.z-z), P = this.S.g.phys;
    for (let i = 0; i < 9; i++) { const a = a0+(i%2 ? -1 : 1)*Math.ceil(i/2)*.42, r = 7+R()*6, dx = sin(a), dz = cos(a), d = Math.min(r, P.cast(this.x, this.y+.28, this.z, dx, 0, dz, r+.4, GR.ray)-.4), X = this.x+dx*d, Z = this.z+dz*d; if (d < 1.2 || !this.free(X, Z)) continue; const s = d-i*.7; if (s > bs) { bs = s; b = [X, Z]; } } if (!b) b = [this.x+sin(a0)*3, this.z+cos(a0)*3]; this.go(b[0], b[1], this.kind === 'cat' ? 5.2*Math.min(1.25, k) : 5, () => this.rest('alert', 5+R()*8), 'flee');
  }
  lookAt(o, T = 2) { this.look = o; this.lookT = this.time+T; }
  voice(n) { const S = this.S.g.sound, o = { x:this.x, y:this.y+.25, z:this.z, vol:this.kind === 'cat' ? .8 : clamp(.5+this.size*.4), ref:3, rate:this.kind === 'dog' ? clamp(1.5-this.size*.45, .85, 1.45) : .95+R()*.15 }; S?.play?.(n || (this.kind === 'cat' ? 'cat_meow_'+(1+Math.floor(R()*3)) : 'dog_bark_'+(1+Math.floor(R()*2))), o); this.mouth = this.time+.35; }
  strike(st, T) { this.pose = st; this.poseT = this.time+T; }
  // -------------------------------------------------------------- what one can do with it
  on(what, who) {
    const cat = this.kind === 'cat', S = this.S, dx = who.x-this.x, dz = who.z-this.z, d = hypot(dx, dz) || 1; this.lookAt(who, 4); this.fan = who; const near = () => this.go(who.x-dx/d*.55, who.z-dz/d*.55, cat ? .9 : 2.2, () => this.rest(cat ? 'happy' : 'sit', 5));
    if (what === 'pet') {
      if (cat && R() > .35+this.trust) { this.trust += .06; if (R() < .4) this.voice(); this.walkOff(who, 2.5); return; } this.trust = Math.min(1, this.trust+.12); if (!this.up) this.yaw += clamp(wrap(atan2(dx, dz)+(cat ? .9 : 0)-this.yaw), -1.2, 1.2); this.st = 'petted'; this.T = this.time+3.4; this.pose = this.up ? this.pose : cat ? 'happy' : this.trust > .8 && R() < .5 ? 'paw' : 'sit'; this.wag = 1; this.v = 0; if (cat && !this.purr) this.purr = S.g.sound?.loop?.('cat_purr_loop', { x:this.x, y:this.y+.2, z:this.z, vol:.9, ref:1.6 });
    } else if (what === 'feed') { this.trust = Math.min(1, this.trust+.35); this.go(who.x-dx/d*.45, who.z-dz/d*.45, cat ? 1.3 : 2.6, () => { this.rest('eat', 6); this.next = () => { this.fanT = this.time+60; this.rest('sit', 4); }; }); }
    else if (what === 'come') { if (!cat || this.trust > .75 || R() < .3+(this.fanT > this.time ? .6 : 0)) near(); else { this.lookAt(who, 1.6); later(S.g, 1.7, () => { this.look = null; if (!this.up && this.st !== 'flee') this.strike('groom', 6); }); } }
    else if (what === 'play') { this.trust = Math.min(1, this.trust+.08); this.wag = 1; this.st = 'play'; this.v = 0; this.T = this.time+3.4; this.strike('pounce', .9); if (!cat) this.voice(); later(S.g, .9, () => { if (this.st !== 'play' || this.gone) return; const a = R()*6.28; this.go(who.x+sin(a)*1.7, who.z+cos(a)*1.7, 3.4, () => { this.strike('pounce', 1); this.st = 'play'; this.T = this.time+1.4; }); }); }
    else if (what === 'talk') { this.tilt = this.time+2.4; later(S.g, 1.2, () => { if (!this.gone) this.voice(); }); }
    else if (what === 'shoo') { this.trust = Math.max(0, this.trust-.25); if (this.owner) { this.strike('arch', 3); return; } if (cat && R() < .3 && !this.up) { this.strike('arch', 1.1); this.voice(); later(S.g, 1, () => { if (!this.gone) this.flee(who.x, who.z); }); } else this.flee(who.x, who.z); }
  }
  /** what a mind has decided for it (deeds of data/minds.js for dogs and cats); to has x and z; seconds it takes, -2 = not possible now */
  deed(id, to) {
    if (this.busy || this.up && id !== 'barks') return -2; const S = this.S, x = to?.x ?? this.x, z = to?.z ?? this.z, dx = x-this.x, dz = z-this.z, d = hypot(dx, dz) || 1, o = this.owner, o2 = { x, z }, done = s => { this.busy = true; later(S.g, s, () => { this.busy = false; }); return s; }; if (id === 'barks') { this.lookAt(o2, 2.4); this.strike('alert', 1.9); if (!o) this.yaw = atan2(dx, dz); for (const t of [.1, .55, 1.05]) later(S.g, t, () => { if (!this.gone) this.voice(); }); return done(2); }
    if (id === 'bolt') { if (o) this.loose(16); this.flee(x+(d < .1 ? R()-.5 : 0), z+(d < .1 ? R()-.5 : 0), 1.2); return done(2.6); } if (o && dist2(x, z, o.x, o.z) > 9) return -2;
    if (id === 'licks') { this.go(x-dx/d*.5, z-dz/d*.5, 2.4, () => { this.wag = 1; this.lookAt(o2, 2.5); this.rest('happy', 2.6); }); return done(d/2.4+2.6); } if (id === 'pees') { this.go(x-dx/d*.45, z-dz/d*.45, 1.8, () => { this.yaw += 1.57; this.rest('pee', 2.2); }); return done(d/1.8+2.4); }
    if (id === 'grabfood') { this.go(x-dx/d*.4, z-dz/d*.4, 3.6, () => { const h = S.L.held.get(to?.p || to); if (h?.has?.('food')) S.L.hands.lose(h); this.strike('pounce', .5); this.wag = 1; if (o) this.rest('eat', 4); else this.go(this.x-dx/d*5, this.z-dz/d*5, 4, () => this.rest('eat', 5)); }); return done(d/3.6+1.6); } return -2;
  }
  /** off the leash; comes back to its owner by itself after some seconds */
  loose(s) { const o = this.owner; if (!o) return; this.owner = null; o.dog = null; this.home = { key:'loose'+this.seed, x:this.x, z:this.z, top:0 }; later(this.S.g, s, () => { if (this.gone || o.gone || !o.alive || o.dog || dist2(o.x, o.z, this.x, this.z) > 45*45) return; this.go(o.x, o.z, 4.2, () => { if (!o.gone && !o.dog) { this.owner = o; o.dog = this; this.home = null; this.wag = 1; } }); }); }
  walkOff(who, r) { const a = atan2(this.x-who.x, this.z-who.z)+(R()-.5)*1.6; for (let i = 0; i < 6; i++) { const b = a+i*1.05, x = this.x+sin(b)*r, z = this.z+cos(b)*r; if (this.free(x, z)) { this.go(x, z, .8, () => this.rest(any(['sit', 'groom', 'lie']))); return; } } this.rest('sit'); }
  // -------------------------------------------------------------- mind
  step(dt) {
    this.time += dt; const T = this.time, S = this.S, g = S.g, cat = this.kind === 'cat', P = g.player; if (this.jump) { const j = this.jump; j.t += dt/j.d; const t = Math.min(1, j.t); this.x = j.x0+(j.x1-j.x0)*t; this.z = j.z0+(j.z1-j.z0)*t; this.y = j.y0+(j.y1-j.y0)*t+j.h*4*t*(1-t); this.ty = j.y1; if (t >= 1) this.jump = null; }
    if ((this.think = (this.think ?? R()*.3)-dt) <= 0) { this.think = .24; this.mind(T, g, cat, P); } const hold = this.poseT > T;
    if (this.owner && this.st !== 'petted' && this.st !== 'play' && this.st !== 'go') this.heel(dt, T);
    else if (this.st === 'go' || this.st === 'flee') { const dx = this.tx-this.x, dz = this.tz-this.z, d = hypot(dx, dz), y = atan2(dx, dz), w = wrap(y-this.yaw); this.yaw = wrap(this.yaw+clamp(w, -dt*(4+this.tv*1.6), dt*(4+this.tv*1.6))); const v = this.tv*(abs(w) > 1 ? .35 : 1)*Math.min(1, .35+d*1.4); this.v = damp(this.v, v, 7, dt); if (!this.jump) { this.x += sin(this.yaw)*this.v*dt; this.z += cos(this.yaw)*this.v*dt; } if (d < .12+this.v*.05 || T > this.goT) { const f = this.then; this.then = null; this.v *= .5; this.rest('stand', 1.5); f?.(); } }
    else { this.v = damp(this.v, 0, 9, dt); if (this.st === 'petted' && T > this.T) { this.purr?.stop(.6); this.purr = null; this.rest(this.up ? 'lie' : 'sit', 6+R()*8); if (this.kind === 'cat' && !this.up && this.trust > .7 && R() < .5) this.strike('stretch', 1.8); } else if (this.st === 'play' && T > this.T) this.rest('stand', 3); }
    if (!this.jump && !this.up) { if (this.v > .05 && (this.fy -= dt) <= 0) { this.fy = .14; const y = g.phys.floor(this.x, this.z, this.y+.75, 3); if (y !== null) this.ty = y; } this.y = damp(this.y, this.ty, 14, dt); } this.body(dt, T, hold);
  }
  mind(T, g, cat, P) {
    if (this.up) { const c = this.home?.car; if (c && (c.gone || c.v || c.speed > .3) || P.sit && dist2(P.pos.x, P.pos.z, this.x, this.z) < .8) { this.home.car = null; this.flee(P.pos.x, P.pos.z); return; } }
    // cars and running people: out of the way
    if (this.st !== 'flee' && this.d2 < 40*40) { for (const L of [g.cars.active, g.cars.traffic]) for (const c of L) { const v = c.v ? c.v.speed : c.speed || 0; if (v < 2.5 || c.gone) continue; const d = dist2(c.x, c.z, this.x, this.z); if (d < 30 && !this.up && !this.S.stand(this.x, this.z) || d < 9) { this.flee(c.x, c.z); return; } } if (!this.owner && this.d2 < 5 && P.speed > 3.4 && this.trust < .9) { this.flee(P.pos.x, P.pos.z); return; } }
    if (this.fanT > T && this.fan && !this.owner && this.st !== 'go' && this.st !== 'petted' && this.st !== 'eat' && this.st !== 'flee') { const d = hypot(this.fan.x-this.x, this.fan.z-this.z); if (d > 2.6 && d < 26) { this.go(this.fan.x+(R()-.5)*1.6, this.fan.z+(R()-.5)*1.6, d > 6 ? 2.8 : 1.2, () => this.rest(cat ? 'happy' : 'sit', 3)); return; } }
    if (this.d2 < 16 && this.pose !== 'sleep' && this.lookT < T && R() < .5) this.lookAt(P.pos, 1.5+R()*2); if (this.lookT < T) this.look = null; if (this.d2 < 6 && !cat && this.trust > .3) this.wag = Math.max(this.wag, .6); if (cat && this.d2 < 5 && !this.said && this.trust > .45 && R() < .05) { this.said = T+20; this.voice(); } if (this.said < T) this.said = 0;
    if (this.owner || T < this.T || this.st === 'go' || this.st === 'flee' || this.st === 'petted' || this.st === 'play') return; if (this.next) { const f = this.next; this.next = null; f(); return; }
    if (this.up) { this.rest(any(['lie', 'lie', 'sleep', 'groom']), 14+R()*30); return; } const h = this.home || (this.home = { key:'free'+this.seed, x:this.x, z:this.z, top:0 }); if (R() < .45 && this.d2 > 5) { for (let i = 0; i < 6; i++) { const a = R()*6.28, r = 1.5+R()*4, x = h.x+sin(a)*r, z = h.z+cos(a)*r, dx = x-this.x, dz = z-this.z, d = hypot(dx, dz); if (d < .8 || !this.free(x, z) || g.phys.cast(this.x, this.y+.22, this.z, dx/d, 0, dz/d, d+.3, GR.ray) < d+.3) continue; this.go(x, z, .55+R()*.3, () => this.rest(any(REST[this.kind]))); return; } } this.rest(any(REST[this.kind]));
  }
  /** beside whoever holds the leash */
  heel(dt, T) {
    const o = this.owner; if (o.gone) { this.owner = null; this.home = null; this.rest('sit', 4); return; } const s = sin(o.yaw), c = cos(o.yaw), v = o.state === 'walk' || o.state === 'flee' ? o.v ?? o.speed ?? 1.3 : 0, a = this.lead ?? (v > .2 ? .55 : .35), sd = this.side ?? .62, tx = o.x-c*sd+s*a, tz = o.z+s*sd+c*a, dx = tx-this.x, dz = tz-this.z, d = hypot(dx, dz); if (d > 7) { this.x = tx; this.z = tz; this.y = this.ty = o.y ?? o.y0; return; }
    if (d > .32 || v > .3) { const w = wrap((d > .5 ? atan2(dx, dz) : o.yaw)-this.yaw); this.yaw = wrap(this.yaw+clamp(w, -dt*5, dt*5)); this.v = damp(this.v, clamp(v+(dx*sin(this.yaw)+dz*cos(this.yaw))*1.6, 0, 6), 6, dt); this.x += sin(this.yaw)*this.v*dt+dx*dt*.6; this.z += cos(this.yaw)*this.v*dt+dz*dt*.6; this.still = 0; if (!(this.poseT > T)) this.pose = 'stand'; }
    else { this.v = damp(this.v, 0, 8, dt); this.still = (this.still || 0)+dt; if (this.still > 2.5 && this.pose === 'stand' && !(this.poseT > T)) this.pose = any(['sit', 'sit', 'lie', 'stand']); else if (this.still > .4 && this.still < 2.4 && !(this.poseT > T) && hash(Math.floor(T/6), this.row) < .5) this.pose = 'eat'; }
  }
  // -------------------------------------------------------------- body
  body(dt, T, hold) {
    const Z = POSE[this.kind], B = this.bones, H = B.H*this.size, cat = this.kind === 'cat', v = this.v, G = this.G, P = this.P, mv = v > .06, name = this.jump ? 'run' : mv ? v > 2.6 ? 'run' : this.fanT > T || this.wag > .5 ? 'happy' : 'stand' : this.poseT > T || this.st !== 'follow' || this.owner ? this.pose : 'stand', S = Z[name] || Z.stand; G.set(S); const t = T+this.seed;
    G[0] += sin(t*2.1)*.008; if (this.wag > 0) this.wag = Math.max(0, this.wag-dt*.22); if (!cat) { G[14] += sin(t*(9+this.wag*7))*this.wag*.42; G[4] += sin(t*(9+this.wag*7))*this.wag*.05; if (this.w.ear) G[10] += this.w.ear; if (this.w.tail && name !== 'sit' && name !== 'lie') { G[11] += this.w.tail; } } else { G[14] += sin(t*.9)*.16+sin(t*2.3)*.05; G[13] += sin(t*1.7)*.12; } if (sin(t*.83)*sin(t*1.37) > .93) G[10] -= .5; if (this.st === 'petted') { G[7] += sin(t*2.6)*.10; G[9] += sin(t*1.9)*.16; if (cat) G[0] += .04; } if (this.tilt > T) G[9] += .42; if (name === 'groom') { G[7] += sin(t*7)*.13; G[F+1] += sin(t*7)*.05; } if (name === 'eat') { G[7] += sin(t*9)*.05; } if (this.mouth > T) G[7] -= .16;
    if (this.look && name !== 'sleep' && name !== 'eat' && name !== 'groom') { const o = this.look, dx = o.x-this.x, dz = o.z-this.z, w = wrap(atan2(dx, dz)-this.yaw); if (abs(w) < 2) { G[8] = clamp(w, -1.25, 1.25); const e = clamp(atan2((o.y ?? this.y)+1.5-this.y-H*1.4, hypot(dx, dz)), -.3, 1); G[6] -= e*.35; G[7] -= e*.45; } }
    if (mv) {
      const u = v/this.size/(cat ? 1 : 1.75), run = clamp((u-1.5)/1.6), trot = clamp((u-.75)/.5)*(1-run), len = (.42+u*.30)*(cat ? 1 : 1.75), ds = .64-.16*trot-.34*run, amp = Math.min(1, u*3); this.ph = (this.ph+v/this.size/len*dt) % 1; const w = this.ph*2*PI, st = len*ds/B.H, lift = (.16+.22*trot+.5*run)*amp;
      for (let l = 0; l < 4; l++) { const o = F+l*3, walk = [.25, .75, 0, .5][l], tr = [.5, 0, 0, .5][l], ga = [.5, .62, 0, .12][l], f = (this.ph+walk+(wr(tr-walk))*trot+wr(ga-walk)*run+2) % 1; if (f < ds) { G[o] = st*(.5-f/ds); G[o+1] = 0; G[o+2] = 0; } else { const k = (f-ds)/(1-ds), e = k*k*(3-2*k); G[o] = st*(e-.5); G[o+1] = sin(k*PI)*lift; G[o+2] = -sin(Math.min(1, k*1.25)*PI)*(l < 2 ? 1.05 : -.75)*Math.min(1, amp); } if (l < 2) G[o] -= .04; }
      G[0] += sin(w*2)*(.015+.03*trot)-run*.06+sin(w)*.07*run; G[2] += sin(w+.6)*.17*run+sin(w*2)*.012; G[3] += sin(w+2.2)*.30*run; G[4] += sin(w)*.05*(1-run); G[6] -= sin(w+.6)*.12*run; for (let i = 0; i < PN; i++) P[i] += (G[i]-P[i])*(1-exp(-dt*(i < F ? 9 : 26+v*6)));
    } else { const k = 1-exp(-dt*(hold ? 9 : 5.5)); for (let i = 0; i < PN; i++) P[i] += (G[i]-P[i])*k; }
  }
}
const wr = a => a > .5 ? a-1 : a < -.5 ? a+1 : a, later = (g, t, f) => g.after(t, f);
