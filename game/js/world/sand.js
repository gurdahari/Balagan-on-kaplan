// The shore: dry sand with prints, the band that the waves keep wet and glossy, the bed under the water with dancing light, and the breakwaters as heaps of big stones.
// The waves are those of world/surf.js, so the sand shines exactly where the water has just run off. Triangles of the kinds 38 (sand), 39 (sea bed), 40 (breakwater) have a pool of their own (world/ground.js).
import { THREE, Q, U, std, Geo } from '../render/shared.js';
import { SU, SEA_GLSL, LEVEL } from './surf.js';
import { hash } from '../core/util.js';
const UP = .14;                                                              // everything but asphalt lies so much over the terrain
const FS = `uniform mediump sampler2DArray mC,mN; flat varying int vL; varying vec3 vW,vWn; float gRo; vec3 gN;
${SEA_GLSL}
/** x: wet by one of the last waves, y: the film of water that still runs off; es = height over the still water */
vec2 washed(float es,vec2 q,vec4 F){ float op=F.z*sW.x,P=seaP(F,q)-max(F.w,0.)/(2.2*sW.y),m=floor(P),h=P-m,w=0.,f=0.;
 for(int i=0;i<3;i++){ float R=runUp(m-float(i),q.y,op)-.03; if(es<R){ float r=sqrt(max(1.-es/max(R,.02),0.)),h1=pow(max(.5-.5*r,1e-4),1.613),h2=pow(.5+.5*r,1.613),t=h+float(i); if(t>h1){ float a=max(t-h2,0.)*sW.y; w=max(w,exp(-a*.05)); f=max(f,exp(-a*.55)); } } } return vec2(w,f); }
`;
const MAP = `{ vec2 x=vec2(vW.x,-vW.z),dx=dFdx(x),dy=dFdy(x); float D=length(vViewPosition),far=smoothstep(12.,70.,D),e=vW.y-(${LEVEL.toFixed(1)}),es=e-sW.z; vec3 c; gN=normalize(vWn); gRo=.95;
 vec2 q=seaQ(vW.xz); vec4 F=seaF(q); bool on=sG.z>0.; float ma=fbm(x*.043),mb=vnoise(x*.31); vec3 b=textureGrad(mC,vec3(mat2(.788,-.616,.616,.788)*x*.148+.37,vL==2?18.:5.),dx*.148,dy*.148).rgb;
 if(vL==2){ c=b*vec3(.40,.385,.37)*(.45+.6*vnoise(x*1.1)); gRo=.85; }                       // what lies between the stones
 else {
  vec3 a=textureGrad(mC,vec3(x*.4,5.),dx*.4,dy*.4).rgb; vec2 n=textureGrad(mN,vec3(x*.4,5.),dx*.4,dy*.4).rg*2.-1.,s=-n*.6*(1.-far); float g=dot(mix(a,b,.42+.2*far),vec3(.3,.59,.11))/.432;
  c=vec3(.60,.488,.345)*mix(1.,g,.85)*(.87+.26*ma); c=mix(c,c*vec3(.92,.89,.83),mb*.7);
  float tr=smoothstep(.30,.60,vnoise(x*.055+3.)*.8+.25*vnoise(x*.4)),up=smoothstep(.40,.75,es);
  #ifdef FINE
  if(D<70.&&up>0.){ vec3 p=textureGrad(sS,x*.31,dx*.31,dy*.31).rgb,r=textureGrad(sS,mat2(.6,-.8,.8,.6)*x*.27+.41,dx*.27,dy*.27).rgb; float k=(.35+.65*tr)*up*(1.-smoothstep(25.,70.,D)),k2=k*smoothstep(.35,.9,tr); s+=((p.rg-.5)*k+(r.rg-.5)*k2*.8)*1.9; c*=1.+(p.b-.5)*1.1*k+(r.b-.5)*.8*k2; }
  #endif
  float wet=0.,film=0.;
  if(on&&es<1.5){ float Rm=(.36*sqrt(F.z*sW.x*.7)+.05)*(.75+.5*vnoise(vec2(q.y*.05,3.))),damp=1.-smoothstep(Rm*1.05,Rm*1.75+.14,es+(mb-.5)*.16);
   #ifdef FINE
   if(es>-.3&&D<180.){ vec2 w=washed(es,q,F); wet=w.x; film=w.y; }
   #endif
   wet=max(wet,1.-smoothstep(Rm*.45,Rm*1.15+.05,es+(mb-.5)*.10)); c*=mix(vec3(1.),vec3(.70,.685,.66),damp)*mix(vec3(1.),vec3(.60,.585,.565),wet);
   float line=exp(-pow((es-Rm*1.45-.07*vnoise(vec2(q.y*.22,9.)))/.055,2.)),bits=smoothstep(.66,.74,vnoise(x*19.))*smoothstep(.40,.60,vnoise(x*2.3)); c=mix(c,vec3(.085,.07,.045),line*bits*.75*(1.-far)); c=mix(c,vec3(.70,.66,.58),smoothstep(.86,.91,vnoise(x*52.+7.))*smoothstep(.35,.60,vnoise(x*1.9+4.))*exp(-pow((es-Rm*1.2)/.22,2.))*.55*(1.-smoothstep(5.,18.,D)));
   s*=1.-.85*wet; gRo=mix(gRo,.36,wet); gRo=mix(gRo,.075,film); }
  if(es<.05){ float dep=max(-es,0.); s+=sE.xy*cos(q.x*21.+10.*vnoise(x*.33)+3.5*vnoise(x*1.6))*.15*smoothstep(.08,.35,dep)*smoothstep(.30,.65,vnoise(x*.21+5.))*(1.-smoothstep(5.,16.,D)); gRo=mix(gRo,.95,smoothstep(.0,.06,dep));
   #ifdef FINE
   if(D<48.){ vec2 v=x*2.1+.6*vec2(vnoise(x*2.3+uTime*.45),vnoise(x*2.3+7.-uTime*.40)); float c1=1.-abs(2.*vnoise(v+vec2(.22,.13)*uTime)-1.),c2=1.-abs(2.*vnoise(v*1.31+vec2(4.,9.)-vec2(.17,.21)*uTime)-1.),ca=pow(c1*c2,7.)*1.9+pow(max(c1,c2),14.)*.45; c*=.92+1.8*min(ca,1.1)*exp(-dep*.45)*smoothstep(.03,.35,dep)*(1.-smoothstep(14.,48.,D)); }
   #endif
  }
  if(uWet>.01){ c*=mix(1.,.58,uWet); gRo=mix(gRo,min(gRo,.42),uWet); } gN=normalize(gN+vec3(-s.x,0.,s.y));
 }
 diffuseColor.rgb=c; }`;
/** ground of the shore; aL: 0 sand, 1 sea bed, 2 breakwater */
export const shoreMaterial = tex => std({ color:0xffffff }, { key:'shore', tint:false, uniforms:{ ...SU, mC:{ value:tex.c }, mN:{ value:tex.n } }, defs:Q.fine === 0 ? {} : { FINE:1 }, vs:'attribute float aL; flat varying int vL; varying vec3 vW,vWn;', vmain:'vL=int(aL+.5); vW=(modelMatrix*vec4(transformed,1.)).xyz; vWn=normalize(mat3(modelMatrix)*normal);', fs:FS, map:MAP, rough:'roughnessFactor=gRo;', normal:'normal=normalize((viewMatrix*vec4(gN,0.)).xyz);' });

// ---------------------------------------------------------------- the stones of the breakwaters
const STEP = 1.62, KINDS = 5, RING = Array.from({ length:16 }, (_, i) => (i&1 ? Math.sin : Math.cos)((i>>1)*Math.PI/4)*2.9);
/** points and triangles of a ball made of n times divided triangles */
function ball(n) {
  const t = (1+Math.sqrt(5))/2; let V = [[-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1]], F = [[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]];
  for (let k = 0; k < n; k++) { const M = new Map(), mid = (a, b) => { const q = a < b ? a+'_'+b : b+'_'+a; if (!M.has(q)) { M.set(q, V.length); V.push([0, 1, 2].map(i => (V[a][i]+V[b][i])/2)); } return M.get(q); }; F = F.flatMap(([a, b, c]) => { const d = mid(a, b), e = mid(b, c), f = mid(c, a); return [[a,d,f],[b,e,d],[c,f,e],[d,e,f]]; }); }
  return { V:V.map(p => { const m = Math.hypot(...p); return p.map(q => q/m); }), F };
}
/** a quarried stone: a ball cut by planes; v = which one, n = how finely */
export function stone(v, n) {
  const P = []; for (let i = 0; i < 13; i++) { const u = 2*((i+.5)/13)-1+(hash(v, i, 1)-.5)*.3, a = i*2.39996+hash(v, i, 2)*1.1, y = Math.max(-1, Math.min(1, u)), r = Math.sqrt(1-y*y); P.push([Math.cos(a)*r, y, Math.sin(a)*r, .60+.30*hash(v, i, 3)]); }
  const S = [1, .70+.18*hash(v, 7, 4), .78+.2*hash(v, 8, 4)], { V, F } = ball(n), g = new Geo(); for (const d of V) { let r = 1.05, k = -1; P.forEach((p, i) => { const c = d[0]*p[0]+d[1]*p[1]+d[2]*p[2]; if (c > .05 && p[3]/c < r) { r = p[3]/c; k = i; } }); const e = k < 0 ? d : P[k], m = [e[0]*.8+d[0]*.2, e[1]*.8+d[1]*.2, e[2]*.8+d[2]*.2], q = m.map((c, i) => c/S[i]), L = Math.hypot(...q), y = d[1]*r*S[1], c = .42+.58*Math.min(1, Math.max(0, (y+.45)/.75)); g.v(d[0]*r*S[0], y, d[2]*r*S[2], q[0]/L, q[1]/L, q[2]/L, 0, 0, [c, c, c], 0); }
  for (const f of F) g.i.push(...f); return g.build();
}
const rockMaterial = tex => std({ vertexColors:true, roughness:.9 }, { key:'rocks', tint:false, uniforms:{ ...SU, mC:{ value:tex.c } }, vs:'attribute vec4 aI; varying vec4 vI;', vmain:'vI=aI;', fs:`uniform mediump sampler2DArray mC; uniform vec4 sW; varying vec4 vI; float gRo;`,
  map:`{ vec3 wp=cameraPosition-vViewPosition*mat3(viewMatrix),px=dFdx(wp),py=dFdy(wp),a=abs(normalize(vNormal)*mat3(viewMatrix)); vec2 u,ux,uy; if(a.y>max(a.x,a.z)){ u=wp.xz; ux=px.xz; uy=py.xz; } else if(a.x>a.z){ u=wp.zy; ux=px.zy; uy=py.zy; } else { u=wp.xy; ux=px.xy; uy=py.xy; }
   vec3 t=textureGrad(mC,vec3(u*.55+vI.w*7.3,5.),ux*.55,uy*.55).rgb; float g=dot(t,vec3(.3,.59,.11))/.432,e=wp.y-(${LEVEL.toFixed(1)}),j=vnoise(u*1.7+vI.w*31.),j2=vnoise(u*4.3+vI.w*17.),hi=.40+.70*sW.x,cr=smoothstep(.07,.0,abs(vnoise(u*1.15+vI.w*11.+.35*j2)-.5))*smoothstep(.45,.7,j); vec3 c=vI.rgb*mix(1.,g,.8)*vColor.rgb*(.62+.40*j+.24*j2)*(1.-.45*cr);
   float wet=1.-smoothstep(hi*.75,hi*1.35,e+(j-.5)*.5),alg=1.-smoothstep(.10,.55,e+(j-.5)*.35); c*=mix(1.,.40,max(wet,uWet*.8)); c=mix(c,vec3(.045,.050,.024)*(.6+.8*j2)*vColor.rgb,alg*.7); gRo=mix(.92,.38,max(wet,uWet*.8)); diffuseColor.rgb=c; }`, rough:'roughnessFactor=gRo;' });
/** heaps of stones wherever the map has breakwater; one more user of the quarters (world/quarters.js) */
export class Rocks {
  constructor(g) {
    this.g = g; const low = g.R.preset === 'low', mat = this.mat = rockMaterial(g.tex), L = [[low ? 26 : 46, 2], [low ? 90 : 170, 1], [2000, 0]]; this.step = low ? 2.25 : STEP; this.size = this.step/STEP;
    this.kinds = Array.from({ length:KINDS }, (_, v) => L.map(([far, n]) => ({ far, parts:[{ geo:stone(v, n), mat, cast:n > 0 }] }))); g.quarters.use({ name:'rocks', r:g.far, load:q => this.load(q), free:(q, own) => { for (const K of own || []) g.fields.drop(K); } });
  }
  *load(q) {
    if (q.x0 > -1500) return null; const g = this.g, T = g.city, s = this.step, L = Array.from({ length:KINDS }, () => []), z0 = Math.min(q.z0, q.z1), z1 = Math.max(q.z0, q.z1); let t0 = performance.now();
    for (let j = Math.ceil(z0/s); j*s < z1; j++) { for (let i = Math.ceil(q.x0/s); i*s < q.x1; i++) {
      const X = i*s+(j&1 ? s/2 : 0), Z = j*s, k0 = g.ground.surface(X, Z); if (k0 !== 40 && k0 !== 39) continue; let n = 0; for (let a = 0; a < 8; a++) if (g.ground.surface(X+RING[a*2], Z+RING[a*2+1]) === 40) n++; if (n < (k0 === 40 ? 4 : 2)) continue; n = 0; for (let a = 0; a < 8; a++) if (g.ground.surface(X+RING[a*2]*2.6, Z+RING[a*2+1]*2.6) === 40) n++; if (n < 2) continue; const x = X+(hash(i, j, 1)-.5)*s*.6, z = Z+(hash(i, j, 2)-.5)*s*.6, y = T.T(x, z)+UP; if (y < LEVEL-1.3) continue; const big = hash(i, j, 3), r = (.66+.50*big+(big > .9 ? .45 : 0))*this.size, a = hash(i, j, 4)*6.283, b = (hash(i, j, 5)-.5)*.9, c = (hash(i, j, 6)-.5)*.9, w = .72+.50*hash(i, j, 7), k = hash(i, j, 8);
      const e = new THREE.Quaternion().setFromEuler(new THREE.Euler(b, a, c)); L[Math.floor(hash(i, j, 9)*KINDS)].push({ x, y:y+r*(.02+.22*hash(i, j, 10)), z, q:e, s:r, v:k, c:[w*(.43+.03*k), w*(.405+.005*k), w*(.350-.035*k)] });
    } if (performance.now()-t0 > 2.5) { yield; t0 = performance.now(); } }
    const own = []; for (let v = 0; v < KINDS; v++) if (L[v].length) { own.push(g.fields.add('rocks', L[v], this.kinds[v], { rad:1.7*this.size, top:1.6 })); yield; } return own;
  }
}
