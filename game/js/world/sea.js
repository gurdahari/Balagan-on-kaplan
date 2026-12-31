// The sea along the strip: one surface at level -20 with the colour of its depth, small waves, breakers and foam on the beach; and where nobody can wade any further.
// The depth comes from the fine heights of the terrain (city.T), the ground under it is part of the quarters (kinds 38 sand, 39 sea bed, 40 rock). Drawn only near the coast or from high up: on Kaplan it costs nothing.
import { THREE, std } from '../render/shared.js';
import { G } from '../phys/world.js';
const LEVEL = -20, STEP = 4, WADE = 1.25, NEAR = 900, HIGH = 22, SIZE = 256, FOAM = [-.956, -.292];       // FOAM: the way out to sea, x and z
const SAND = [[0,3,7,12,20,35,55,80,140], [0,.24,.58,.95,1.3,1.6,1.85,2.02,2.25]], BED = [[0,4,9,17,28,40,56,90,140,220,350,520], [0,.30,.62,1,1.2,1.25,1.6,2.4,3.3,4.5,6.4,8.4]];       // as in tools/map/coast.py: metres from the water line, height
const ALL = /[?&]manual\b/.test(location.search);       // tests see it complete
const line = ([X, H], h) => { let i = 1; while (i < H.length-1 && H[i] < h) i++; const t = (h-H[i-1])/(H[i]-H[i-1]); return X[i-1]+(X[i]-X[i-1])*Math.min(t, 1); };
/** a patch of sea that repeats: slopes in red and green, height in blue */
function waves(n) {
  const S = Float32Array.from({ length:n }, (_, i) => Math.sin(i/n*2*Math.PI)), H = new Float32Array(n*n), X = new Float32Array(n*n), Z = new Float32Array(n*n), D = new Uint16Array(n*n*4); let q = 7, m = 0, e = 0; const r = () => (q = q*16807%2147483647)/2147483647;
  for (let w = 0; w < 52; w++) { const k = 2+26*r()**1.5, a = (r()+r()+r()-1.5)*1.7, kx = Math.round(k*Math.cos(a)), kz = Math.round(k*Math.sin(a)), l = Math.hypot(kx, kz); if (!l) continue; const A = 1/l**1.35, o = r()*n|0;
    for (let j = 0, v = 0; j < n; j++) for (let i = 0; i < n; i++, v++) { const t = kx*i+kz*j+o; H[v] += A*S[t&(n-1)]; const c = A*S[(t+n/4)&(n-1)]; X[v] += c*kx; Z[v] += c*kz; } }
  for (let v = 0; v < n*n; v++) { m += X[v]*X[v]+Z[v]*Z[v]; e += H[v]*H[v]; } m = Math.sqrt(m/n/n)*3.2; e = Math.sqrt(e/n/n)*3; const b = v => THREE.DataUtils.toHalfFloat(v*.5+.5);
  for (let v = 0; v < n*n; v++) { D[v*4] = b(X[v]/m); D[v*4+1] = b(Z[v]/m); D[v*4+2] = b(H[v]/e); D[v*4+3] = b(1); }
  const t = new THREE.DataTexture(D, n, n, THREE.RGBAFormat, THREE.HalfFloatType); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}
const FS = `
#define AO_AT(m) .96
#define LAMP_AT(m) texture2D(uLight,m).rgb
uniform sampler2D uWav; uniform highp sampler2D uDep; uniform vec4 uDepB; vec2 gS; float gF,gR,gA;
vec3 sea(vec3 wp,float L){
 vec2 p=wp.xz,u=(p-uDepB.xy)*uDepB.zw,d=texture2D(uDep,u).rg;
 float t=uTime,dp=max(-d.r,0.),s=d.g;
 vec3 a=texture2D(uWav,p*.0135-vec2(.041,.006)*t).rgb,b=texture2D(uWav,p*.037-vec2(.055,-.017)*t).rgb,c=texture2D(uWav,p.yx*.131-vec2(.034,.098)*t).rgb;
 float calm=.35+.65*smoothstep(.2,2.6,dp),up=abs(normalize(cameraPosition-wp).y);
 gS=((a.rg-.5)*.34+(b.rg-.5)*.30)*calm+(c.gr-.5)*.26; gS*=.30+.70*smoothstep(0.,.22,up);
 float f=s/9.5+t*.15+1.5*vnoise(vec2(p.y*.027,t*.013)),n=(b.b-.5)*.10+(c.b-.5)*.07,w=fract(f+n),id=floor(f+n),q=smoothstep(.34,.66,vnoise(vec2(p.y*.021+id*7.3,id*3.1))),zone=smoothstep(52.,30.,s)*smoothstep(-1.,4.,s)*step(dp,2.2);
 float lace=smoothstep(.40,.72,b.b*.55+c.b*.45),fine=smoothstep(.34,.60,c.b*.6+texture2D(uWav,p*.31+vec2(.02,.03)*t).b*.4);
 float m=max(length(dFdx(p)),length(dFdy(p))),k=smoothstep(.12,1.1,m),k2=smoothstep(1.,5.,m); lace=mix(lace,.42,k); fine=mix(fine,.5,k); zone*=1.-.72*k2;      // m = metres per pixel: far away only the average is left
 gF=zone*q*(smoothstep(.13,.03,w)*smoothstep(.0,.012,w)*(.30+.70*fine)+smoothstep(.62,.06,w)*lace*fine*.85); gS+=vec2(${FOAM})*zone*q*(smoothstep(.0,.05,w)*smoothstep(.40,.05,w)*.42-smoothstep(.90,1.,w)*.50);
 gF=max(gF,smoothstep(.20,.03,dp)*(.35+.65*fine)*smoothstep(-3.,.5,s)); gF=max(gF,smoothstep(.80,.93,a.b*.62+b.b*.38)*fine*.55*(1.-k2)*smoothstep(1.5,4.,dp)); gF=clamp(gF,0.,1.)*.92;
 vec3 o=mix(vec3(.014,.062,.086),vec3(.050,.185,.185),exp(-dp*.33)); o=mix(o,vec3(.27,.245,.175),exp(-dp*2.6)); o*=.91+.18*a.b;
 gA=max(clamp(dp/.22,0.,1.),gF*step(.001,dp)); gR=mix(.17+.17*smoothstep(25.,1100.,L),.85,gF);
 if(d.r>0.){ gS=vec2(0.); gR=.95; gA=u.y<0.||u.y>1.||u.x>1.?1.:0.;      // land nobody can reach, flat and hazy: quarters, streets, gardens
  float a=vnoise(p*.0042),b=vnoise(p*.021+7.),c=vnoise(p*.083); vec3 k=mix(vec3(.33,.315,.28),vec3(.115,.15,.075),smoothstep(.56,.74,a*.6+b*.4)); k*=.62+.62*c; return mix(vec3(.46,.38,.25),k,smoothstep(1.2,2.2,d.r)); }
 return mix(o,vec3(.80,.83,.83),gF);
}`;
export class Sea {
  constructor(g) {
    this.g = g; const A = g.city.meta.areas.find(a => a[0] < -2000); if (!A || !g.city.tx) return; this.A = A; this.nx = Math.ceil((A[2]-A[0])/STEP); this.nz = Math.ceil((A[3]-A[1])/STEP);
    this.data = new Uint16Array(this.nx*this.nz*2); this.job = null; this.safe = null; this.t = 0;
    g.quarters?.use?.({ name:'wade', r:190, load:q => this.shallows(q), free:(q, own) => own && g.phys.free(own) });
  }
  /** heights over the water and metres from the water line, every 4 m, a few rows per frame */
  *depth() { const h = THREE.DataUtils.toHalfFloat, { A, nx, nz, data } = this, T = this.g.city; for (let j = 0, v = 0; j < nz; j++) { for (let i = 0; i < nx; i++, v += 2) { const y = Math.max(-9, Math.min(4, T.T(A[0]+(i+.5)*STEP, -A[3]+(j+.5)*STEP)-LEVEL)); data[v] = h(y); data[v+1] = h(y < 0 ? line(BED, -y) : -line(SAND, y)); } if (j%8 === 7) yield; } }
  build() {
    const { A, nx, nz } = this, d = new THREE.DataTexture(this.data, nx, nz, THREE.RGFormat, THREE.HalfFloatType); d.magFilter = d.minFilter = THREE.LinearFilter; d.needsUpdate = true;
    const mat = std({ transparent:true, roughness:.1 }, { key:'sea', uniforms:{ uWav:{ value:waves(SIZE) }, uDep:{ value:d }, uDepB:{ value:new THREE.Vector4(A[0], -A[3], 1/(nx*STEP), 1/(nz*STEP)) } }, fs:FS,
      map:'{ vec3 wp=cameraPosition-vViewPosition*mat3(viewMatrix); diffuseColor.rgb=sea(wp,length(vViewPosition)); diffuseColor.a=gA; if(gA<.01) discard; }', rough:'roughnessFactor=gR;', normal:'normal=normalize((viewMatrix*vec4(-gS.x,1.,-gS.y,0.)).xyz);' });
    const e = new THREE.PlaneGeometry(1, 1, 32, 32); e.rotateX(-Math.PI/2); const m = this.mesh = new THREE.Mesh(e, mat), x0 = A[0]-6200, x1 = A[2]+8200, z0 = -A[3]-6200, z1 = -A[1]+6200; m.scale.set(x1-x0, 1, z1-z0); m.position.set((x0+x1)/2, LEVEL, (z0+z1)/2); m.receiveShadow = true; m.frustumCulled = false; m.name = 'sea'; m.renderOrder = -5; m.visible = false; this.g.R.scene.add(m);
    this.g.R.r.compileAsync?.(m, this.g.R.cam, this.g.R.scene).catch(() => {});
  }
  /** an invisible wall in the water where it gets too deep to wade */
  *shallows(q) {
    const T = this.g.city, H = LEVEL-WADE, P = [], I = [], n = 64, s = (q.x1-q.x0)/n, z0 = Math.min(q.z0, q.z1), V = new Float32Array((n+1)*(n+1)); let any = false; for (let j = 0; j <= n; j += 8) for (let i = 0; i <= n; i += 8) if (T.T(q.x0+i*s, z0+j*s) < LEVEL+2.5) any = true; if (!any) return null; any = false;
    for (let j = 0, v = 0; j <= n; j++) { for (let i = 0; i <= n; i++, v++) { V[v] = T.T(q.x0+i*s, z0+j*s)-H; if (V[v] < 0) any = true; } if (j%16 === 15) yield; } if (!any) return null;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const c = [[i,j],[i+1,j],[i+1,j+1],[i,j+1]], h = c.map(([a, b]) => V[b*(n+1)+a]), e = []; for (let k = 0; k < 4; k++) { const a = h[k], b = h[(k+1)%4]; if (a < 0 !== b < 0) { const t = a/(a-b), p = c[k], r = c[(k+1)%4]; e.push([q.x0+(p[0]+(r[0]-p[0])*t)*s, z0+(p[1]+(r[1]-p[1])*t)*s]); } }
      for (let k = 0; k+1 < e.length; k += 2) { const v = P.length/3, [a, b] = [e[k], e[k+1]]; if (Math.hypot(a[0]-b[0], a[1]-b[1]) < .02) continue; P.push(a[0], LEVEL-5, a[1], b[0], LEVEL-5, b[1], b[0], LEVEL+9, b[1], a[0], LEVEL+9, a[1]); I.push(v, v+1, v+2, v, v+2, v+3); } }
    if (!I.length) return null; yield; return yield* this.g.phys.quarter([{ P:new Float32Array(P), I:new Uint32Array(I), groups:G.KIN<<16|G.CAR|G.CHAR|G.PROP|G.RAG|G.KIN, tag:'water', friction:.1 }]);
  }
  update(dt) {
    if (!this.A) return; const c = this.g.R.cam.position, y = c.y-this.g.city.T(c.x, c.z), x = Math.max(this.A[0]-c.x, 0, c.x-this.A[2]), near = x < NEAR || y > HIGH || c.y > HIGH+20;
    if (!this.mesh) { if (!near && !this.job) return; this.job ||= this.depth(); const all = this.g.state !== 'play' || ALL; let r; do r = this.job.next(); while (all && !r.done); if (!r.done) return; this.job = null; this.build(); }
    this.t += dt; this.mesh.visible = near; this.mesh.position.y = LEVEL+.04*Math.sin(this.t*.94)+.025*Math.sin(this.t*.41+1); this.rescue();
  }
  /** whoever got under water all the same stands on the beach again */
  rescue() { const p = this.g.player; if (!p || this.g.state !== 'play' || p.x === undefined) return; const T = this.g.city.T(p.x, p.z); if (T > LEVEL-.6 && !p.car) this.safe = [p.x, p.z]; else if (this.safe && !p.car && p.y < LEVEL-WADE-.7) p.place(...this.safe, p.yaw); }
}
