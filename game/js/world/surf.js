// The sea. One sheet of water that follows the eye (square pieces, finer when nearer), waves that come through the gaps of the breakwaters,
// break and run up the sand, foam, colour by depth, hour and weather. The same formulas in GLSL (picture) and JS (swimming, boats). See docs/SEA.md.
import { THREE, U, GLSL_PARS, Q } from '../render/shared.js';
import { loadPack, loadBitmap, clamp, lerp, smooth, damp } from '../core/util.js';
import { SEAS } from '../../data/beach.js';
export const LEVEL = -20;                                     // height of the still water in the game (0 = 20 m above the sea)
const FILES = 'assets/sea/', G = 12;                           // G: cells along one side of a piece, even
/** what the sea is made of, for every shader that needs it (water, sand, wet things) */
export const SU = { sF:{value:null}, sT:{value:null}, sS:{value:null}, sG:{value:new THREE.Vector4()}, sZ:{value:new THREE.Vector2()}, sE:{value:new THREE.Vector4()}, sO:{value:new THREE.Vector3()}, sW:{value:new THREE.Vector4(.7,7,0,0)}, sC:{value:new THREE.Vector4(.5,0,0,1)} };
export const SEA_GLSL = /* glsl */`
uniform highp sampler2D sF; uniform sampler2D sT,sS; uniform vec4 sG,sE,sW,sC; uniform vec2 sZ; uniform vec3 sO;
// sF: bed (m over still water), arrival time, how open to the waves, distance to the water line (+ in the sea) | sW: wave height outside, period, tide, clock | sC: chop, wind, rain, foam
vec2 seaQ(vec2 xz){vec2 p=vec2(xz.x-sO.x,-xz.y-sO.y);return vec2(dot(p,sE.xy),dot(p,sE.zw));}
vec4 seaF(vec2 q){return textureLod(sF,((q-sG.xy)*sG.z+.5)*sZ,0.);}
float seaP(vec4 F,vec2 q){return (sW.w-F.y-(q.x-sG.x)*sO.z)/sW.y;}
float swA(float n,float s){n=mod(n,61.);return (.5+.8*hash11(n*1.37+3.1))*(.62+.76*vnoise(vec2(s*.021+n*5.3,n*1.7)));}
/** how high wave m runs up the sand */
float runUp(float m,float s,float op){float a=op*swA(m,s);m=mod(m,61.);return (.40*sqrt(a)+.09*a)*(.60+.80*vnoise(vec2(s*.095+m*7.7,m*3.1)))*(.90+.20*vnoise(vec2(s*.8,m+.5)));}
vec4 seaWave(vec4 F,vec2 q,float P){          // height over still water, change of it per wave, foam 0..1, phase at the water line
  float n=floor(P),f=P-n,g=1.-f,dep=max(sW.z-F.x,0.),op=F.z*sW.x,sh=op*(1.+.3*exp(-dep*.9)),lim=.68*dep+.012;
  float a0=sh*swA(n,q.y),a1=sh*swA(n+1.,q.y),r0=a0/lim,r1=a1/lim,b0=smoothstep(.72,1.2,r0),b1=smoothstep(.72,1.2,r1); a0/=pow(1.+r0*r0*r0*r0,.25); a1/=pow(1.+r1*r1*r1*r1,.25);
  float wf=mix(.19,min(.19,1.1/(sW.y*sqrt(9.81*(dep+.3)))+.008),b1),wb=mix(.21,.30,b0),e0=exp(-f*f/(wb*wb)),e1=exp(-g*g/(wf*wf)),x0=exp(-3.2*f);
  float y=a0*mix(e0,x0-.04076*f,b0)+a1*e1-.24*min(sh,lim),dy=a0*mix(-2.*f/(wb*wb)*e0,-3.2*x0,b0)+a1*e1*2.*g/(wf*wf);
  float fo=max(b1*smoothstep(wf*2.1,wf*.5,g),b0*(.10+.90*exp(-f*4.2))*smoothstep(1.,.75,f)); fo*=smoothstep(.02,.16,op);
  float rk=smoothstep(.20,.42,-F.x/max(F.w,.6))*step(-3.,F.w)*smoothstep(11.,1.5,F.w); fo=max(fo,rk*(.30+.70*exp(-f*2.4))*smoothstep(.05,.7,op));
  float sp=P-max(F.w,0.)/(2.2*sW.y),m=floor(sp),h=sp-m,w=exp(-dep*5.);
  if(w>.01&&rk<.5){ float R=runUp(m,q.y,op),x=pow(h,.62),lev=(R*4.*x*(1.-x)-.03)*w,e=y+lev-min(F.x-sW.z,3.); y+=lev;
    float up=smoothstep(.0,.05,h)*smoothstep(.72,.30,h); fo=max(fo,w*smoothstep(.0,.12,op)*max(up*exp(-e*e*420.),(.62*exp(-h*2.6)+.12)*smoothstep(.0,.05,e))); }
  return vec4(y,dy,clamp(fo,0.,1.),sp);
}
`;
const VS = /* glsl */`
precision highp float; attribute vec3 iN; varying vec3 vW; varying vec2 vQ; uniform vec3 uEye; uniform float uK;
void main(){ float c=iN.z/${G}.; vec2 a=position.xz; vec2 q=iN.xy+a*c; vec3 e=vec3(uEye.x-q.x,uEye.z,uEye.y-q.y); float m=smoothstep(.68,.94,length(e)/(2.*uK*iN.z)); a-=fract(a*.5)*2.*m; q=iN.xy+a*c;
 vec4 F=seaF(q); float y=sW.z,k=1.-smoothstep(5.,11.,c); if(k>0.){ y+=seaWave(F,q,seaP(F,q)).x*k; if(F.w<3.) y=max(y,min(F.x+.018,sW.z+1.9)); }
 vQ=q; vec2 p=vec2(sO.x,sO.y)+sE.xy*q.x+sE.zw*q.y; vW=vec3(p.x,${LEVEL.toFixed(1)}+y,-p.y); gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); gl_Position.z=min(gl_Position.z,gl_Position.w*.9999983); }`;
const FS = /* glsl */`
precision highp float; precision highp sampler2DShadow; varying vec3 vW; varying vec2 vQ; uniform vec3 zen,hor,sunc,glow,moon; uniform float cl,nightK,cyc; uniform vec3 uTown;
vec3 skyR(vec3 d){ float h=max(d.y,0.); vec3 c=mix(hor,zen,pow(1.-exp(-h*3.4),.72)); float s=max(dot(d,uSun),0.); c+=sunc*(pow(s,8.)*.055+pow(s,60.)*.16)*(1.-cl*.6); c=mix(c,hor*vec3(1.02,1.,.97),exp(-h*16.)*.65);
 #ifdef CLOUDS
 { vec2 p=d.xz/(d.y+.10)*1.35+vec2(cyc*.8,cyc*.3); float n=fbm(p*.95),dn=smoothstep(.50-cl*.60,1.16-cl*.36,n+.12); c=mix(c,vec3(dot(c,vec3(.24,.60,.16))),.26); c=mix(c,hor*.62+sunc*.12,dn*smoothstep(.02,.2,d.y)*.8); } // waves blur what they mirror: soft clouds, paler blue
 #else
 c=mix(c,hor*.72+sunc*.08,smoothstep(.25,.95,cl)*.7*smoothstep(.0,.25,d.y));
 #endif
 return c+glow*exp(-abs(d.y)*7.)*1.2; }
/** rings of rain drops: slope of the water */
vec2 drops(vec2 x,float t){ vec2 c=floor(x),o=vec2(0.); vec3 r=hash32(c); float k=t*.9+r.z*7.,n=floor(k),f=k-n; r=hash32(c+n*3.7); vec2 d=fract(x)-(.28+.44*r.xy); float l=length(d)+1e-4,w=(l-f*.30)*46.; if(r.z>.75) return o; return d/l*sin(w)*exp(-w*w*.10)*(1.-f)*.55; }
vec2 det(vec2 u){return (texture2D(sT,u).rg-.5)*1.6;}
void main(){
 vec2 q=vQ; vec4 F=seaF(q); float P=seaP(F,q),px=fwidth(P); vec4 W=seaWave(F,q,P); vec3 V=cameraPosition-vW; float D=length(V); V/=D;
 float e=sW.z+W.x-F.x;
 #ifdef CLEAR
 if(e<.004) discard;
 #else
 if(F.x>sW.z+.3) discard;
 #endif
 float far=smoothstep(.18,.6,px); W.y*=1.-far; W.z=mix(W.z,W.z*.55+.03*F.z*sW.x,far);
 // slope of the waves from the change of the phase over the picture, then the small ripples
 vec2 dx=dFdx(vW.xz),dy=dFdy(vW.xz); float dt=dx.x*dy.y-dx.y*dy.x; vec2 gP=vec2(dFdx(P)*dy.y-dFdy(P)*dx.y,dFdy(P)*dx.x-dFdx(P)*dy.x)/(abs(dt)<1e-9?1e-9:dt); gP=clamp(gP,-.6,.6); vec2 S=clamp(gP*W.y,-.85,.85);
 float t=uTime,shal=smoothstep(.0,.5,e),ch=mix(.24,1.15,sC.x)*mix(.45,1.,F.z)*mix(.10,1.,shal)+sC.z*.25; vec2 x=vW.xz;
 vec2 s1=det(x*.137+vec2(.055,-.018)*t),s2=det(vec2(x.x*.8-x.y*.6,x.x*.6+x.y*.8)*.31-vec2(.047,.068)*t); S+=(s1*.62+s2*.55)*ch;
 #ifdef FINE
 S+=det(x*.031+vec2(.019,.006)*t)*.42*ch+det(x*.93+vec2(.11,-.16)*t)*.30*ch*exp(-D*.05);
 #endif
 #ifdef RAIN
 if(sC.z>.02&&D<60.) S+=(drops(x*2.6,t)+drops(x*4.1+17.3,t*1.1+3.))*sC.z*(1.-smoothstep(25.,60.,D));
 #endif
 float lost=smoothstep(4.,170.,D),v2=.0016+ch*ch*mix(.003,.034,lost); vec3 N=normalize(vec3(-S.x,1.,-S.y)); float nv=max(dot(N,V),.0);
 float sg=sqrt(v2),fr=.02+.98*pow(1.-max(nv,.03),5.*exp(-1.6*sg))/(1.+16.*v2); vec3 R=reflect(-V,N); R.y=abs(R.y)+sg*.55*(1.-nv); R=normalize(R);
 float sh=1.;
 #ifdef SHADE
 if(D<260.) sh=csmShadow(vW,vec3(0.,1.,0.));
 #endif
 vec3 sky=skyR(R),amb=skyE(vec3(0.,1.,0.)); float su=max(uSun.y,0.); vec3 lit=uSunCol*su*.318*sh+amb;
 // light of the town on the water close to the shore
 float in_=exp(-max(F.w+35.,0.)*.016)*step(-80.,F.w); vec3 town=uTown*uLampK*in_; lit+=town*.05;
 // water: sand near the shore, green over the bar, blue outside; clearer on calm days
 float dep=max(e,0.),tur=mix(.05,.66,smoothstep(.15,1.7,F.z*sW.x))*exp(-max(F.w,0.)*.012)+.03; vec3 k=vec3(.42,.115,.10)+tur*vec3(.42,.46,.66); vec3 Tc=exp(-k*dep*2.25);
 float dw=smoothstep(1.2,8.5,-F.x+max(-430.-q.x,0.)*.004); vec3 body=mix(mix(vec3(.016,.112,.110),vec3(.088,.140,.108),clamp(tur*1.15,0.,1.)),vec3(.0045,.040,.068),dw); vec3 scat=body*lit+vec3(.010,.105,.092)*uSunCol*.30*sh*clamp(W.x*.9,0.,.8)*(.35+.65*max(dot(V.xz,-normalize(uSun.xz+1e-4)),0.));
 vec3 bed=vec3(.36,.29,.19)*lit*(.72+.28*exp(-dep*2.));
 // the sun on the waves, spread like the slopes of a real sea
 vec3 Hv=normalize(uSun+V); vec2 ds=Hv.xz/max(Hv.y,.05)+S; float sv=max(v2,.0022),pd=exp(-.5*dot(ds,ds)/sv)/(6.2832*sv),vh=max(dot(V,Hv),0.); vec3 spec=uSunCol*sh*min((.02+.98*pow(1.-vh,5.))*pd/(4.*max(nv,.12)*pow(max(Hv.y,.2),4.)),32.);
 #ifdef NIGHT
 if(uNight>.03){ // lamps of the promenade: long streaks towards whoever looks along the shore or back to it
  vec2 r2=normalize(vec2(dot(vec2(R.x,-R.z),sE.xy),dot(vec2(R.x,-R.z),sE.zw))+1e-4); float w=95.-q.x; if(r2.x>.04&&w>0.){ float l=w/r2.x,s=q.y+r2.y*l,id=floor(s/23.),c=(fract(s/23.)-.5)*23.,h=R.y*l; vec3 col=mix(vec3(1.,.66,.36),vec3(.95,.95,1.),step(.62,hash11(id*.71))); spec+=col*uLampK*(.4+hash11(id))*exp(-c*c/(3.+l*l*v2*.9))*exp(-pow((h-14.)/(9.+l*sg*.8),2.))*exp(-l*.0016)*fr*1.6; } }
 #endif
 float fo=W.z*sC.w,bump=1.; { vec2 u=x*.19+vec2(.012,.02)*t+S*.02; float tx=mix(texture2D(sT,u).b,texture2D(sT,u*3.3+.31).b,.40); float wc=smoothstep(.80,.97,vnoise(x*.09+vec2(t*.35,0.))*.65+vnoise(x*vec2(.31,.23)-t*.12)*.42)*smoothstep(.45,1.,sC.y)*F.z*smoothstep(-6.,30.,F.w); fo=clamp(max(fo,wc*.8),0.,1.); float am=1.-fo*1.08,cov=smoothstep(am,am+.40,tx);
 #ifdef FINE
 // small bubbles fray the edges; light from the side gives the foam a body
 if(fo>.01&&D<160.){ float c3=texture2D(sT,u*8.7+vec2(.2,.7)-S*.05).b,k=1.-smoothstep(30.,160.,D); cov=clamp(cov-(1.-cov)*cov*2.2*(1.-c3)*k,0.,1.); vec2 l2=normalize(uSun.xz+1e-4)*.013; float ts=mix(texture2D(sT,u+l2).b,texture2D(sT,(u+l2)*3.3+.31).b,.40); bump=mix(1.,clamp(1.+(tx-ts)*2.6-.20*(1.-c3),.50,1.22),k); }
 #endif
 fo=clamp(cov*(.30+.70*fo)+smoothstep(.75,1.,fo)*.40*(.5+.5*tx),0.,1.); }
 vec3 white=mix(vec3(.50,.56,.57),vec3(.78,.81,.82),fo)*bump*(uSunCol*sh*max(dot(N,uSun)*.8+.2*su,0.)*.318+amb+town*.10);
 #ifdef CLEAR
 float Ta=dot(Tc,vec3(.30,.55,.15)),al=1.-Ta*(1.-fr); vec3 col=(1.-fr)*(scat*(1.-Tc)+(Tc-Ta)*bed)+fr*sky+spec; al=max(al,smoothstep(3.2,4.4,dep)); float th=smoothstep(.0,.035,e); col*=th; al*=th; fo*=smoothstep(.0,.014,e); col=mix(col,white,fo); al=mix(al,1.,fo);
 #else
 float al=1.; vec3 col=(1.-fr)*(scat*(1.-Tc)+Tc*bed)+fr*sky+spec; col=mix(col,white,fo);
 #endif
 // haze over the water: on a clear day the edge of the sea stays a line
 { float l=min(D,60000.),f=1.-exp(-uFogD*l*.55-pow(l*uFogD*.4,2.)); f*=mix(.50,1.,smoothstep(.00015,.00040,uFogD)); float s=pow(max(dot(-V,uSun),0.),6.); vec3 fc=mix(uFogCol,uFogSun,s); col=mix(col,fc*mix(1.,al,step(al,.999)),f); }
 gl_FragColor=vec4(max(col,0.),al);
}`;
const h11 = p => { p = p*.1031; p -= Math.floor(p); p *= p+33.33; p *= p+p; return p-Math.floor(p); };
const h12 = (x, y) => { let a = x*.1031, b = y*.1031, c = a; a -= Math.floor(a); b -= Math.floor(b); c = a; const d = a*(b+33.33)+b*(c+33.33)+c*(a+33.33); a += d; b += d; c += d; const v = (a+b)*c; return v-Math.floor(v); };
const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let f = x-i, g = y-j; f = f*f*(3-2*f); g = g*g*(3-2*g); const a = h12(i, j), b = h12(i+1, j), c = h12(i, j+1), d = h12(i+1, j+1); return a+(b-a)*f+(c-a)*g+(a-b-c+d)*f*g; };
/** the numbers of assets/sea/field.pack.json, drawn out to 2.5 m */
export class Field {
  constructor(pack) {
    const m = this.m = pack.meta, b = pack.buf, nu = m.nu, nv = m.nv, NU = this.nu = nu*2-1, NV = this.nv = nv*2-1; this.s = m.s/2; this.u0 = m.u0; this.v0 = m.v0; this.u1 = m.u0+(NU-1)*this.s; this.v1 = m.v0+(NV-1)*this.s; this.o = m.o; this.eu = m.eu; this.ev = m.ev; this.r0 = m.r0;
    const up = (a, k) => { const o = new Float32Array(NU*NV); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) o[j*2*NU+i*2] = a[j*nu+i]/k; const c = (p, q, r, s) => (9*(q+r)-p-s)/16; for (let j = 0; j < NV; j += 2) { const r = j*NU; for (let i = 1; i < NU; i += 2) o[r+i] = c(o[r+Math.max(0, i-3)], o[r+i-1], o[r+i+1], o[r+Math.min(NU-1, i+3)]); } for (let j = 1; j < NV; j += 2) { const r = j*NU, A = Math.max(0, j-3)*NU, B = r-NU, C = r+NU, D = Math.min(NV-1, j+3)*NU; for (let i = 0; i < NU; i++) o[r+i] = c(o[A+i], o[B+i], o[C+i], o[D+i]); } return o; };
    this.b = up(b.b, m.kb); this.t = up(b.t, m.kt); this.d = up(b.d, m.kd); this.a = up(b.a, 255);
    const n = NU*NV, H = new Uint16Array(n*4), f = THREE.DataUtils.toHalfFloat; for (let i = 0; i < n; i++) { H[i*4] = f(this.b[i]); H[i*4+1] = f(this.t[i]); H[i*4+2] = f(clamp(this.a[i])); H[i*4+3] = f(this.d[i]); }
    const t = this.tex = new THREE.DataTexture(H, NU, NV, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
    this.squares();
  }
  /** lowest and highest bed of squares of 16 m and up, to know where there is water */
  squares() {
    const NU = this.nu, NV = this.nv;
    this.pyr = []; const k0 = 16; let w = Math.ceil((this.u1-this.u0)/k0)+1, h = Math.ceil((this.v1-this.v0)/k0)+1, lo = new Float32Array(w*h).fill(1e9), hi = new Float32Array(w*h).fill(-1e9); this.pu = Math.floor(this.u0/k0)*k0; this.pv = Math.floor(this.v0/k0)*k0; w++; h++; lo = new Float32Array(w*h).fill(1e9); hi = new Float32Array(w*h).fill(-1e9);
    for (let j = 0; j < NV; j++) for (let i = 0; i < NU; i++) { const u = this.u0+i*this.s-this.pu, v = this.v0+j*this.s-this.pv, z = this.b[j*NU+i]; for (const a of [Math.floor(u/k0), Math.floor((u-.01)/k0)]) for (const c of [Math.floor(v/k0), Math.floor((v-.01)/k0)]) { const o = Math.max(0, c)*w+Math.max(0, a); if (z < lo[o]) lo[o] = z; if (z > hi[o]) hi[o] = z; } } this.pw = w; this.ph = h; this.lo = lo; this.hi = hi;
  }
  /** the bed is the ground of the game (city.T; sand, bed and stones lie 14 cm over it) wherever there is one; a few rows per step */
  *settle(city) { const { nu, nv, s, b, tex } = this, H = tex.image.data, f = THREE.DataUtils.toHalfFloat, p = [0, 0]; for (let j = 0; j < nv; j++) { for (let i = 0; i < nu; i++) { this.xz(this.u0+i*s, this.v0+j*s, p); if (!city.inPlay(p[0], p[1], -6)) continue; const k = j*nu+i, h = city.T(p[0], p[1])+.14-LEVEL; b[k] = h; H[k*4] = f(h); } if (j%48 === 47) yield; } tex.needsUpdate = true; this.squares(); }
  uv(x, z, o = [0, 0]) { const p = x-this.o[0], q = -z-this.o[1]; o[0] = p*this.eu[0]+q*this.eu[1]; o[1] = p*this.ev[0]+q*this.ev[1]; return o; }
  xz(u, v, o = [0, 0]) { o[0] = this.o[0]+u*this.eu[0]+v*this.ev[0]; o[1] = -(this.o[1]+u*this.eu[1]+v*this.ev[1]); return o; }
  get(A, u, v) { let i = (u-this.u0)/this.s, j = (v-this.v0)/this.s; i = i < 0 ? 0 : i > this.nu-1.001 ? this.nu-1.001 : i; j = j < 0 ? 0 : j > this.nv-1.001 ? this.nv-1.001 : j; const a = i|0, c = j|0, k = c*this.nu+a, f = i-a, g = j-c; return (A[k]*(1-f)+A[k+1]*f)*(1-g)+(A[k+this.nu]*(1-f)+A[k+this.nu+1]*f)*g; }
  /** height of sand or sea bed over the still water */
  bed(x, z) { const q = this.uv(x, z, QQ); return this.get(this.b, q[0], q[1]); }
  /** lowest and highest bed inside a square */
  range(u, v, s, o) { let a = 1e9, b = -1e9; if (u < this.u0) { b = -8; a = -9; } if (u+s > this.u0) { const i0 = clamp(Math.floor((u-this.pu)/16), 0, this.pw-2), i1 = clamp(Math.ceil((u+s-this.pu)/16)-1, i0, this.pw-2), j0 = clamp(Math.floor((v-this.pv)/16), 0, this.ph-2), j1 = clamp(Math.ceil((v+s-this.pv)/16)-1, j0, this.ph-2); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const k = j*this.pw+i; if (this.lo[k] < a) a = this.lo[k]; if (this.hi[k] > b) b = this.hi[k]; } } o[0] = a; o[1] = b; return o; }
}
const QQ = [0, 0], RG = [0, 0];
export class Sea {
  static async load() { const [f, w, s] = await Promise.all([loadPack(FILES+'field.pack.json'), loadBitmap(FILES+'water.webp'), loadBitmap(FILES+'sand.webp')]); return { f, w, s }; }
  static uniforms = SU;
  constructor(g, a) {
    this.g = g; const R = g.R, q = R.preset, F = this.f = new Field(a.f), T = b => { const t = new THREE.Texture(b); t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = R.q.aniso; t.needsUpdate = true; return t; };
    SU.sF.value = F.tex; SU.sT.value = T(a.w); SU.sS.value = T(a.s); SU.sG.value.set(F.u0, F.v0, 1/F.s, 0); SU.sZ.value.set(1/F.nu, 1/F.nv); SU.sE.value.set(...F.eu, ...F.ev); SU.sO.value.set(F.o[0], F.o[1], F.r0);
    this.k = { low:1.75, medium:2.3, high:2.9, ultra:3.6 }[q] || 2; this.min = q === 'low' ? 24 : 12; this.eye = { value:new THREE.Vector3() }; this.town = { value:new THREE.Vector3(1.5, 1.02, .62) }; this.clock = 0; this.state = { ...SEAS.fair }; this.want = this.state; this.tide = 0;
    const P = [], I = []; for (let j = 0; j <= G; j++) for (let i = 0; i <= G; i++) P.push(i, 0, j); for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const o = j*(G+1)+i; if ((i+j)&1) I.push(o, o+1, o+G+1, o+1, o+G+2, o+G+1); else I.push(o, o+1, o+G+2, o, o+G+2, o+G+1); }
    const uni = { ...U, ...SU, ...g.sky.u, uEye:this.eye, uK:{value:this.k}, uTown:this.town }, defs = { CASCADES:Q.cascades, NIGHT:1, ...(q === 'low' ? {} : { SHADE:1, FINE:1, RAIN:1 }), ...(q === 'high' || q === 'ultra' ? { CLOUDS:1 } : {}) }; const pars = GLSL_PARS+SEA_GLSL, group = this.group = new THREE.Group(); group.name = 'sea';
    const sheet = (clear, max) => { const geo = new THREE.InstancedBufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); geo.setIndex(I); const at = new THREE.InstancedBufferAttribute(new Float32Array(max*3), 3).setUsage(THREE.DynamicDrawUsage); geo.setAttribute('iN', at); geo.instanceCount = 0;
      const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ uniforms:uni, defines:{ ...defs, ...(clear ? { CLEAR:1 } : {}) }, vertexShader:VS.replace('precision highp float;', 'precision highp float; uniform float uTime;\n'+HASH+SEA_GLSL), fragmentShader:FS.replace('uniform vec3 zen', pars+'\nuniform vec3 zen'), side:THREE.DoubleSide, transparent:clear, premultipliedAlpha:clear, blending:clear ? THREE.CustomBlending : THREE.NormalBlending, blendSrc:THREE.OneFactor, blendDst:THREE.OneMinusSrcAlphaFactor, polygonOffset:clear, polygonOffsetFactor:-1, polygonOffsetUnits:-2, extensions:{ derivatives:true } })); m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = clear ? 2 : 0; m.at = at; m.max = max; m.name = clear ? 'sea shallow' : 'sea'; group.add(m); return m; };
    this.deep = sheet(false, 420); this.clear = sheet(true, 260); R.scene.add(group); this.fr = new THREE.Frustum(); this.pm = new THREE.Matrix4(); this.sp = new THREE.Sphere();
  }
  settle(city) { return this.f.settle(city); }
  /** fits the pieces of the sheet to what the eye sees */
  pick(cam) {
    const F = this.f, p = cam.position, e = F.uv(p.x, p.z), D = this.deep, C = this.clear; this.eye.value.set(e[0], e[1], p.y-LEVEL); this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); this.fr.setFromProjectionMatrix(this.pm); let nd = 0, nc = 0; const h = p.y-LEVEL, K = this.k, sp = this.sp, pl = this.fr.planes, c = sp.center, xz = [0, 0], dA = D.at.array, cA = C.at.array;
    const visit = (u, v, s) => {
      if (u >= F.u1) return; F.xz(u+s/2, v+s/2, xz); const r = s*.7072+3; for (let i = 0; i < 4; i++) { const N = pl[i].normal; if (N.x*xz[0]+N.y*LEVEL+N.z*xz[1]+pl[i].constant < -r) return; }
      if (s <= 512) { F.range(u, v, s, RG); if (RG[0] > 2.2) return; } const du = Math.max(u-e[0], 0, e[0]-u-s), dv = Math.max(v-e[1], 0, e[1]-v-s);
      if (s > this.min && du*du+dv*dv+h*h < (K*s)**2) { const t = s/2; visit(u, v, t); visit(u+t, v, t); visit(u, v+t, t); visit(u+t, v+t, t); return; }
      const cl = s <= 1024 && (F.range(u, v, s, RG), RG[1] > -3.6); if (cl) { if (nc < C.max) { const o = nc++*3; cA[o] = u; cA[o+1] = v; cA[o+2] = s; } } else if (nd < D.max) { const o = nd++*3; dA[o] = u; dA[o+1] = v; dA[o+2] = s; }
    };
    const S = this.min*4096; visit(this.min*8-S, -S/2, S); for (const [m, n] of [[D, nd], [C, nc]]) { m.geometry.instanceCount = n; m.visible = n > 0; m.at.clearUpdateRanges(); m.at.addUpdateRange(0, n*3); m.at.needsUpdate = true; } this.n = [nd, nc];
  }
  /** kind = a name from SEAS (data/beach.js); without one the season and the weather decide */
  sea(kind) { this.kind = kind || null; }
  update(dt) {
    const s = this.g.sky, k = this.kind || (this.g.year === 2023 ? 'summer' : s.rain > .3 ? 'storm' : s.cloud > .6 ? 'rough' : 'winter'), w = SEAS[k], c = this.state; this.name = k; const f = this.once ? .02 : 1e3; this.once = true; for (const q in w) if (typeof w[q] === 'number') c[q] = damp(c[q] ?? w[q], w[q], f, dt || .001); if (!dt) for (const q in w) c[q] = w[q];
    this.clock += dt; this.tide = c.tide+Math.sin((s.hours-3)/12.4*Math.PI*2)*.10; SU.sW.value.set(c.h, c.t, this.tide, this.clock+400); SU.sC.value.set(c.chop, c.wind, s.rain, c.foam);
  }
  // ------------------------------------------------------------------ the same waves for bodies in the water
  /** o: y = height of the water now, dep = water under it, vx vz = push of the water, foam ; null on dry land */
  at(x, z, o = OUT) {
    const F = this.f, q = F.uv(x, z, QQ), u = q[0], v = q[1], b = F.get(F.b, u, v), op = F.get(F.a, u, v)*SU.sW.value.x, d = F.get(F.d, u, v), T = SU.sW.value.y, P = (SU.sW.value.w-F.get(F.t, u, v)-(u-F.u0)*F.r0)/T, tide = this.tide, n = Math.floor(P), f = P-n, g = 1-f, dep = Math.max(tide-b, 0), sh = op*(1+.3*Math.exp(-dep*.9)), lim = .68*dep+.012;
    let a0 = sh*amp(n, v), a1 = sh*amp(n+1, v); const r0 = a0/lim, r1 = a1/lim, b0 = smooth(.72, 1.2, r0), b1 = smooth(.72, 1.2, r1); a0 /= Math.pow(1+r0**4, .25); a1 /= Math.pow(1+r1**4, .25); const wf = lerp(.19, Math.min(.19, 1.1/(T*Math.sqrt(9.81*(dep+.3)))+.008), b1), wb = lerp(.21, .3, b0);
    let y = a0*lerp(Math.exp(-f*f/(wb*wb)), Math.exp(-3.2*f)-.04076*f, b0)+a1*Math.exp(-g*g/(wf*wf))-.24*Math.min(sh, lim); const w = Math.exp(-dep*5), sp = P-Math.max(d, 0)/(2.2*T), m = Math.floor(sp), h = sp-m; if (w > .01) { const X = Math.pow(h, .62); y += (run(m, v, op)*4*X*(1-X)-.03)*w; }
    o.y = LEVEL+tide+y; o.dep = tide+y-b; o.bed = LEVEL+b; o.d = d; o.open = op; o.phase = f; const pu = (f < .22 ? 1-f/.22 : g < .1 ? 1 : 0)*(.35+b0)*Math.sqrt(9.81*Math.max(.1, a0))*.55-(f > .4 && f < .85 && dep < 1.6 ? .32*Math.sqrt(op) : 0); o.vx = F.eu[0]*pu; o.vz = -F.eu[1]*pu; o.foam = Math.max(b0*Math.exp(-f*4.2), b1*(g < .06 ? 1 : 0)); return o.dep > 0 ? o : null;
  }
}
const OUT = {}, m61 = n => n-61*Math.floor(n/61), amp = (n, s) => { n = m61(n); return (.5+.8*h11(n*1.37+3.1))*(.62+.76*vn(s*.021+n*5.3, n*1.7)); }, run = (m, s, op) => { const a = op*amp(m, s); m = m61(m); return (.4*Math.sqrt(a)+.09*a)*(.6+.8*vn(s*.095+m*7.7, m*3.1))*(.9+.2*vn(s*.8, m+.5)); };
const HASH = `float hash11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float hash12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vnoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),mix(hash12(i+vec2(0,1)),hash12(i+vec2(1,1)),f.x),f.y);}
`;
