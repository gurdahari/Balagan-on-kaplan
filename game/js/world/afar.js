// The city beyond the quarters that are loaded: every house as plain boxes with a pattern of windows, the ground with a picture taken from above (assets/city/far.webp).
// One draw call. A quarter has two blocks, ground and houses; each goes in the moment in which the real thing is there, and comes back when that leaves (world/quarters.js).
import { THREE, std } from '../render/shared.js';
import { Pool } from '../render/multi.js';
const SIDE = 256, STEP = 32, LOW = .22;                                      // cells of the ground, how far it lies below the real one
const F = Float32Array, SPEC = { position:[F, 3], normal:[Int8Array, 4, true], color:[Uint8Array, 4, true], aW:[F, 3] };
/** what far houses of glass look like; every other style has the colour of its walls and single windows */
const GLASS = { glass_blue:[104,128,152], glass_grey:[122,130,134], glass_dark:[74,82,92], bronze:[112,92,70], fins:[142,150,156] };
/** what a wall is, in tenths over 1: 0 flats with single windows, 1 flats with a balcony on every floor, 2 white modernism with long narrow windows, 3 a grid of offices, 4 glass */
const CLASS = { bauhaus:2, block:1, modern:1, resi:1, office:3, public:3, grid:3, stone:3, concrete:3, shed:0 };
/** geometry of all quarters: [[ground, houses], ...] in the order of meta.quarters; runs in the worker */
export function farBlocks(city, quarters) {
  const { sb, sc } = city.buf, out = [], look = city.meta.styles.map(s => GLASS[s]), cls = city.meta.styles.map(s => CLASS[s] ?? 0); let k = 0; const make = (nv, ni) => ({ P:new F(nv*3), N:new Int8Array(nv*4), C:new Uint8Array(nv*4).fill(255), W:new F(nv*3), I:new Uint32Array(ni), v:0, i:0 }), done = g => Pool.sort({ position:g.P, normal:g.N, color:g.C, aW:g.W }, g.I, new Uint8Array(g.I.length/3).fill(1), 1);
  for (const [qi, qj, , n] of quarters) {
    const x0 = qi*SIDE, z0 = -(qj+1)*SIDE, m = SIDE/STEP, g = make((m+1)**2, m*m*6); for (let j = 0; j <= m; j++) for (let i = 0; i <= m; i++) { const v = g.v++, x = x0+i*STEP, z = z0+j*STEP; g.P.set([x, city.T(x, z)-LOW, z], v*3); g.N[v*4+1] = 127; if (i < m && j < m) { g.I.set([v, v+m+1, v+m+2, v, v+m+2, v+1], g.i); g.i += 6; } }
    let b = null; if (n) { b = make(n*20, n*30); for (let e = k+n; k < e; k++) {
      const o = k*8, y0 = -sb[o+1]/20+z0+SIDE, cx = x0+sb[o]/20, w = sb[o+2]/40, d = sb[o+3]/40, a = sb[o+4]/1e4, c = Math.cos(a), s = Math.sin(a), T = city.T(cx, y0), lo = sb[o+5]/20, hi = sb[o+6]/20, fl = Math.max(1, sc[k*4+3]), P = [[-w,-d],[w,-d],[w,d],[-w,d]].map(([p, q]) => [cx+p*c-q*s, y0-(p*s+q*c)]), base = lo > .5 ? T+lo : T-1.5, top = T+hi;
      const gl = hi > 14 && look[sb[o+7]], K = cls[sb[o+7]], seed = (k*73)%256, side = (k*5)%4, col = gl || [sc[k*4], sc[k*4+1], sc[k*4+2]], quad = (p, nx, ny, nz, uv, kind, C = col) => { const v = b.v; p.forEach((q, i) => { b.P.set(q, (v+i)*3); b.N.set([nx, ny, nz], (v+i)*4); b.C.set(C, (v+i)*4); b.C[(v+i)*4+3] = seed; b.W.set([uv[i][0], uv[i][1], kind], (v+i)*3); }); b.v += 4; b.I.set([v, v+1, v+2, v, v+2, v+3], b.i); b.i += 6; };
      let u = (k*37)%101; for (let i = 0; i < 4; i++) { const p = P[i], q = P[(i+1)%4], L = Math.hypot(q[0]-p[0], q[1]-p[1]) || 1, nx = -(q[1]-p[1])/L, nz = (q[0]-p[0])/L, h0 = base-T, n4 = Math.max(1, Math.round(L/3.2)); quad([[p[0], base, p[1]], [q[0], base, q[1]], [q[0], top, q[1]], [p[0], top, p[1]]], Math.round(nx*127), 0, Math.round(nz*127), [[u, h0/hi*fl], [u+n4, h0/hi*fl], [u+n4, fl], [u, fl]], gl ? 1.4 : K === 1 ? L > 7 && (i === side || i === (side+2)%4) ? 1.1 : 1 : 1+K/10); u += n4+13; }
      quad([P[0], P[1], P[2], P[3]].map(p => [p[0], top, p[1]]), 0, 127, 0, [[-w,-d],[w,-d],[w,d],[-w,d]], 2, [Math.min(255, w*4), Math.min(255, d*4), Math.min(255, hi*2)]);
    } }
    out.push([done(g), b && done(b)]);
  }
  return out;
}
export class Afar {
  /** pic: the picture of the ground; eve: how many windows are still lit (Buildings.uEve) */
  constructor(R, city, pic, eve) {
    const [x0, y0, x1, y1] = city.meta.box, t = new THREE.Texture(pic); t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = THREE.NoColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Math.min(4, R.q.aniso); t.needsUpdate = true; this.R = R; this.parts = new Map();
    this.mat = std({ vertexColors:true, roughness:.92 }, { key:'afar', tint:false, defs:{ LITK:'.62' }, uniforms:{ uFar:{ value:t }, uBox:{ value:new THREE.Vector4(x0, -y1, 1/(x1-x0), 1/(y1-y0)) }, uEve:eve }, vs:'attribute vec3 aW; varying vec3 vK;', vmain:'vK=aW;',
      fs:`uniform sampler2D uFar; uniform vec4 uBox; uniform float uEve; varying vec3 vK; vec3 gGlow=vec3(0.),gLamp=vec3(0.); float gShade=1.;
#define AO_AT(m) (.86*gShade)
#define LAMP_AT(m) gLamp
// share of a pixel of the width w that lies between a and b of a repeated cell of the size 1
float comb(float x,float w,float a,float b){ w=max(w,1e-3); float p=x-w*.5,q=x+w*.5,d=b-a; return ((floor(q)*d+clamp(fract(q)-a,0.,d))-(floor(p)*d+clamp(fract(p)-a,0.,d)))/w; }
float hsh(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }`,
      map:`{ vec3 wp=cameraPosition-vViewPosition*mat3(viewMatrix); vec4 fp=texture2D(uFar,(wp.xz-uBox.xy)*uBox.zw); vec2 fw=fwidth(vK.xy); float sd=vColor.a,fine=smoothstep(1.5,.6,max(fw.x,fw.y)); gLamp=fp.a*vec3(1.,.84,.62); vec3 c=vColor.rgb*vColor.rgb;
 if(vK.z<.5) c=fp.rgb*fp.rgb;
 else if(vK.z>1.75){ // roof: white or grey, dirty, rim, room of the stairs, tanks and collectors of the sun
  vec2 half_=vColor.rg*63.75,p=vK.xy,e=half_-abs(p); float f=max(fwidth(p.x),fwidth(p.y)),rim=1.-smoothstep(.3,.3+f,min(e.x,e.y)); vec2 cell=floor(p/2.7+sd*9.),q=fract(p/2.7+sd*9.)-.5; float h=hsh(cell+sd*77.),m=smoothstep(2.4,.8,f),in_=smoothstep(.6,1.6,min(e.x,e.y));
  c=mix(vec3(.40,.385,.355),vec3(.62,.605,.575),fract(sd*7.31))*(.80+.32*vnoise(wp.xz*.17+sd*40.)); if(fract(sd*3.77)<.16) c=vec3(.235,.225,.215)*(.8+.4*vnoise(wp.xz*.2));
  float tank=smoothstep(.27+f*.2,.25-f*.2,length(q-vec2(.0,.2))),coll=smoothstep(.40+f*.2,.38-f*.2,abs(q.x))*smoothstep(.20+f*.2,.18-f*.2,abs(q.y+.18)),on=step(h,.30)*in_; c=mix(c,vec3(.78,.77,.74),tank*on*m); c=mix(c,vec3(.055,.065,.085),coll*on*m); c=mix(c,c*.86,(1.-m)*in_);
  vec2 s=(vec2(hsh(vec2(sd,3.)),hsh(vec2(sd,5.)))-.5)*half_; vec2 r=abs(p-s)-vec2(1.7,2.3); if(min(half_.x,half_.y)>4.5) c=mix(c,vec3(.50,.48,.445),smoothstep(f,-f,max(r.x,r.y))); c=mix(c,vec3(.60,.58,.54),rim*.8); gLamp*=0.; }
 else { float kd=floor(vK.z*10.+.5)-10.,h=wp.y-terH(wp.xz),x=vK.x,y=vK.y; vec2 id=floor(vK.xy); float r1=hsh(id),r2=hsh(id+7.),share=.40,g; c*=.80+.34*fract(sd*5.13); vec3 dark=vec3(.050,.058,.068);
  if(kd>3.5){ float row=hsh(vec2(floor(y),sd*91.)),far_=1.-fine; g=comb(x,fw.x,.04,.96)*comb(y,fw.y,.10,.92); vec3 gl=c*(.62+.24*mix(.5,r1,fine)); float fr=.10+.75*pow(1.-clamp(dot(normalize(vViewPosition),normalize(vNormal)),0.,1.),3.); gGlow+=mix(uFogCol,uFogCol*.55+vec3(.02,.05,.10)*(1.-uNight),smoothstep(0.,60.,h))*fr*.62*g*(1.-uNight*.4); c=mix(c*1.35,gl*.55,g); share=step(row,.30)*.8+.05; r1=hsh(vec2(floor(x/5.),floor(y)+sd*50.)); }
  else if(kd>2.5){ g=comb(x,fw.x,.13,.87)*comb(y,fw.y,.24,.84); c=mix(c,dark*1.5,g*.9); share=.24; }
  else if(kd>1.5){ float a=comb(y,fw.y,.36,.74),b=comb(x*.25+sd,fw.x*.25,.07,.93); g=a*b; c=mix(c*1.04,dark*1.2,g*.88); c=mix(c,c*.72,comb(y,fw.y,.74,.82)*b); share=.42; }
  else if(kd>.5){ float open_=step(.24,mix(r1,.6,1.-fine)),rail=comb(y,fw.y,.02,.36),deep=comb(y,fw.y,.36,.93)*comb(x*.5+sd,fw.x*.5,.05,.95); c=mix(c,mix(c*.80,mix(c*.34,dark,comb(x,fw.x,.22,.70)),open_),deep); c=mix(c,c*mix(1.12,.92,step(.5,fract(sd*11.7))),rail); g=deep*open_*.75; share=.46; }
  else { float sh=step(r2,.36)*fine+.36*(1.-fine); g=comb(x,fw.x,.27,.73)*comb(y,fw.y,.32,.80); c=mix(c,mix(dark,c*.62,sh),g*.92); share=.40; }
  if(kd<3.5) c*=mix(.60,1.,smoothstep(.86,1.10,y));   // open ground floors, shops, cars: a dark band along the street
  gShade=mix(.50,1.,smoothstep(0.,kd>3.5?9.:15.,h)); gLamp*=1.-smoothstep(3.5,10.5,h); float k=share*uEve,l=mix(step(r1,k)*(.45+.75*r2),k*.78,1.-fine);
  if(uNight>.01) gGlow+=mix(vec3(1.,.70,.40),vec3(.96,.97,1.),step(kd>2.5?.30:.80,fract(r2*17.3)))*g*l*uNight*LITK; }
 diffuseColor=vec4(c,1.); }`, emissive:'totalEmissiveRadiance+=gGlow;' });
    this.pool = new Pool(R, 'afar', this.mat, SPEC, { cls:[{ far:1e9, sun:[0,0,1] }], nv:16e4, ni:26e4 }); R.scene.add(this.pool.mesh); this.tex = t;
  }
  /** takes the blocks in, a quarter at a time; on(key, part): is the real thing there already? */
  *fill(quarters, L, on = () => false) { for (let n = 0; n < L.length; n++) { const [i, j] = quarters[n], key = i+'_'+j, own = []; for (let p = 0; p < 2; p++) { own[p] = L[n][p] ? yield* this.pool.put(L[n][p]) : null; } this.parts.set(key, own); for (let p = 0; p < 2; p++) if (on(key, p)) this.show(key, p, false); } }
  /** part 0: ground, 1: houses */
  show(key, part, on) { const h = this.parts.get(key)?.[part]; if (h) this.pool.show(h, on); }
}
