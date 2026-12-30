// The picture of the television: stage sets, figures, the big screen behind them, pictures of the game for the news, a second camera above the junction. What is shown when is decided in ui/tv.js.
// Only drawn while the television is on and the player is in the flat: 512 x 288, twelve times a second.
import { THREE } from '../render/shared.js';
import { SK, BODY } from '../actors/bodies.js'; import { LOOK_FS, lookOf } from '../actors/looks.js';
import { SETS, build } from './tvsets.js';
export const W = 512, H = 288;
const LIN = 'vec3 lin(vec3 c){ return pow(max(c,0.),vec3(2.2)); } vec4 scr(vec3 c){ c=1.-exp(-c*1.18); return vec4(pow(c,vec3(.4545)),1.); }\n';
// the big screen (or what is outside the window): a picture, or a moving pattern in the colours of the channel; the same function feeds the reflections on desk and floor
const WALL = LIN+`uniform sampler2D uW; uniform vec4 uWr,uWv; uniform float uWz,uWk,uPat,uT; uniform vec3 uCa,uCb;
float h1(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
vec3 town(vec3 c,vec2 p,float n,float amp,vec3 w,vec3 lit){ float i=floor(p.x*n),h=h1(vec2(i,n))*amp-.18; if(p.y<h){ vec2 q=vec2(fract(p.x*n)*4.,(h-p.y)*n*3.); c=w*(.75+.25*h1(vec2(i,2.))); vec2 f=fract(q); if(f.x>.3&&f.x<.75&&f.y>.3&&f.y<.75) c=h1(floor(q)+i)>.55?lit:w*.45; } return c; }
vec3 wall(vec2 q){ if(uWk>1.01) return texture2D(uW,uWv.xy+q*uWv.zw).rgb*(uWk-1.); if(uWk>.5) return lin(texture2D(uW,uWv.xy+q*uWv.zw).rgb)*1.25; vec2 p=(q-.5)*vec2(uWr.z/uWr.w,1.); vec3 a=lin(uCa),b=lin(uCb);
 if(uPat<1.5){ float s=0.; for(int i=0;i<4;i++){ float f=float(i),y=p.y+.30*sin(p.x*1.3+f*1.7+uT*.07*(1.+f*.3))-(f-1.5)*.17; s+=.0032/(abs(y)+.006); } return a*(.5+.6*q.y)+b*s*.20; }
 if(uPat<3.5){ float s=smoothstep(.44,.48,abs(fract(p.x*1.6+p.y*1.1-uT*.35)-.5)),r=smoothstep(.06,.0,abs(fract(p.x*.7-p.y*1.4+uT*.22)-.5)); return a*(.6+.8*q.x)+b*(s*.45+r*.22); }
 if(uPat<4.5) return town(mix(vec3(.62,.80,.95),vec3(.16,.42,.85),q.y)*1.1,p,5.,.42,vec3(.80,.76,.66),vec3(.12,.16,.2));
 if(uPat<5.5) return town(mix(vec3(1.05,.66,.36),vec3(.22,.36,.62),smoothstep(.25,.75,q.y)),p,9.,.34,vec3(.30,.27,.30),vec3(1.1,.8,.4));
 if(uPat<6.5) return b*(.5+.5*sin(atan(p.y,p.x)*18.+uT*2.))+a; vec3 c=vec3(.03,.035,.045)+vec3(.55,.52,.45)*.035/(dot(p-vec2(.22,.26),p-vec2(.22,.26))+.02); float k=floor(q.x*46.); c+=.16*step(.93,h1(vec2(k,floor(q.y*7.+uT*9.+h1(vec2(k,3.))*30.))))*vec3(.8,.85,.9); return c; }
`, LIGHT = 'uniform vec3 uKc,uKd,uFc,uAc;';
const SET = { vs:'attribute vec4 color; attribute vec2 aE; varying vec4 vC; varying vec2 vE; varying vec3 vN,vP; void main(){ vC=color; vE=aE; vN=normal; vP=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }',
  fs:WALL+LIGHT+`uniform vec4 uSh[6]; varying vec4 vC; varying vec2 vE; varying vec3 vN,vP;
void main(){ vec3 n=normalize(vN),V=normalize(cameraPosition-vP),c=lin(vC.rgb),l=uAc*(.75+.35*n.y)+uKc*max(dot(n,uKd),0.)+uFc*max(dot(n,normalize(vec3(-uKd.x*1.4,.35,.5))),0.); float ao=vC.a; if(n.y>.9&&vP.y<.25) for(int i=0;i<6;i++){ vec2 d=vP.xz-uSh[i].xy; ao*=1.-uSh[i].z*exp(-dot(d,d)*9.); }
 vec3 o=c*l*ao+c*vE.y*8.; if(vE.x>.2){ vec3 r=reflect(-V,n); float f=.04+.5*pow(1.-max(dot(n,V),0.),4.); if(r.z<-.02){ float t=(uWz-vP.z)/r.z; vec2 q=((vP+r*t).xy-uWr.xy)/uWr.zw+.5; if(t>0.&&q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.) o+=wall(q)*f*vE.x*1.5; } o+=uKc*pow(max(dot(r,uKd),0.),50.)*.22*vE.x; } gl_FragColor=scr(o); }` };
// figures: the same bodies and motions as in the street, with their own light and a jaw that moves while they speak
const SKIN = { vs:SK+BODY+`uniform vec3 uJw; varying vec3 vNo,vPo; void main(){ vec3 p=position*.001,n=normal; float pt=floor(aUv.z*255.+.5); if(aR.w>0.&&(pt<.5||pt==7.)) p.y-=aR.w*uJw.z*smoothstep(uJw.x+.004,uJw.x-.012,p.y)*smoothstep(uJw.x-.10,uJw.x-.05,p.y)*smoothstep(uJw.y-.085,uJw.y-.025,p.z); body(p,n); vBu=aUv.xy; vPt=pt; vT=aT; vK=aK; vK.z=mod(aK.z,64.); lookPart(); vNo=n; vPo=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
  fs:'precision highp sampler2DArray;'+LIN+LIGHT+'varying vec2 vBu; varying vec3 vNo,vPo; flat varying float vPt; flat varying vec4 vT,vK;'+LOOK_FS+`
void main(){ vec4 tx=texture(uAv,vec3(vBu,vK.z)); if(tx.a<.35) discard; float sk,hr,m; vec3 c=figure(tx,sk,hr,m); m*=vT.a; if(m>0.) c=mix(c,lin(vT.rgb)*clamp(pow(dot(tx.rgb,LU)/max(vK.w,.004),.72),0.,2.2),m);
 vec3 n=normalize(vNo),V=normalize(cameraPosition-vPo),l=uAc*(.8+.3*n.y)+uKc*(max(dot(n,uKd),0.)*.85+.06)+uFc*max(dot(n,normalize(vec3(-uKd.x*1.4,.25,.45))),0.); gl_FragColor=scr(c*l*1.12+uKc*pow(1.-max(dot(n,V),0.),3.)*(.5+.5*n.y)*.07); }` };
// what somebody holds: modelled around the hand, y = along the grip
const HELD = { vs:SK+`attribute vec3 color; uniform vec4 uAq[24]; uniform vec3 uAt[24]; uniform int uBn[24]; varying vec3 vNo,vPo,vCo; void main(){ int a=int(aK.w+.5); vec4 q; vec3 t; boneMix(uBn[a],q,t); vec3 g=qr(uAq[a],position+aK.xyz)+uAt[a],p=qr(aQ,(qr(q,g)+t)*aP.w)+aP.xyz; vNo=qr(aQ,qr(q,qr(uAq[a],normal))); vCo=color.r>.99&&color.g<.01?aT.rgb:color; vPo=p; vBu=vec2(0.); vPt=0.; vT=aT; vK=aK; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
  fs:LIN+LIGHT+'varying vec3 vNo,vPo,vCo; void main(){ vec3 n=normalize(vNo); gl_FragColor=scr(lin(vCo)*(uAc+uKc*max(dot(n,uKd),0.)+uFc*.4)); }' };
const FULL = { vs:'varying vec2 vQ; void main(){ vQ=uv; gl_Position=vec4(position.xy,0.,1.); }', fs:LIN+'uniform sampler2D uP; uniform vec4 uV; uniform float uHdr,uDim; varying vec2 vQ; void main(){ vec3 c=texture2D(uP,uV.xy+vQ*uV.zw).rgb; if(uHdr>0.) c=scr(c*uHdr).rgb; gl_FragColor=vec4(c*uDim,1.); }' };
const NAMES = ['aP','aQ','aR','aK','aT','aU'], N = 24, SAME = { hair:0, look:[0,0,0,1] }, Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0);
class Figure {
  constructor(S) { this.S = S; this.A = new Float32Array(N); this.b = new THREE.InstancedInterleavedBuffer(this.A, N); this.b.setUsage(THREE.DynamicDrawUsage); const B = S.g.bodies; this.m = new THREE.ShaderMaterial({ defines:{ INF:4 }, uniforms:{ ...S.un, ...B.un, uJw:{ value:new THREE.Vector3() } }, vertexShader:SKIN.vs, fragmentShader:SKIN.fs }); this.o = null; this.held = null; this.reset(); }
  reset() { this.c = this.old = null; this.t = 0; this.w = 1; this.jaw = 0; this.name = ''; this.x = this.y = this.z = this.yaw = 0; }
  wrap(src) { const G = new THREE.InstancedBufferGeometry(); G.index = src.index; for (const k in src.attributes) G.setAttribute(k, src.attributes[k]); return G; }
  /** look = { hair, beard, age ... } as in lookOf() */
  dress(av, tint, mic, look) {
    if (this.av !== av) { this.av = av; const G = this.wrap(av.slots[1].src); NAMES.forEach((k, i) => G.setAttribute(k, new THREE.InterleavedBufferAttribute(this.b, 4, i*4))); G.instanceCount = 1; if (!this.o) { this.o = new THREE.Mesh(G, this.m); this.o.frustumCulled = false; this.o.matrixAutoUpdate = false; } else this.o.geometry = G; this.m.uniforms.uJw.value.copy(this.S.mouth(av)); this.c = this.old = null; }
    const A = this.A, k = look ? lookOf(this.S.g.bodies, av, look) : SAME; A[3] = 1; A[13] = 1; A[14] = av.i+64*k.hair; A[15] = av.lum; A.set(k.look, 20); if (tint && av.tintable !== false) { A[16] = tint[0]/255; A[17] = tint[1]/255; A[18] = tint[2]/255; A[19] = 1; } else A[19] = 0;
    if (mic) { if (!this.held) { this.ha = new Float32Array(N); this.hb = new THREE.InstancedInterleavedBuffer(this.ha, N); this.hb.setUsage(THREE.DynamicDrawUsage); const G = this.wrap(this.S.micGeo()); NAMES.forEach((k, i) => G.setAttribute(k, new THREE.InterleavedBufferAttribute(this.hb, 4, i*4))); G.instanceCount = 1; this.held = new THREE.Mesh(G, this.S.heldMat()); this.held.frustumCulled = false; this.held.matrixAutoUpdate = false; } this.mic = mic; } else this.mic = null; return this;
  }
  /** motion with a soft change from the one before */
  play(name, o = {}) { const c = this.S.lib.get(name, this.av.sex) || this.S.lib.get('idle_neutral_1', this.av.sex); if (this.c === c && !o.again) return this; this.old = this.c && !o.cut ? this.c : null; this.of = this.f || 0; this.w = this.old ? 0 : 1; this.c = c; this.name = name; this.t = o.at ?? (c.loop ? Math.random()*c.dur : 0); this.rate = o.rate || 1; return this; }
  get done() { return !this.c.loop && this.t >= this.c.dur; }
  put(x, z, yaw, y = 0) { this.x = x; this.y = y; this.z = z; this.yaw = yaw; return this; }
  step(dt) {
    const c = this.c, A = this.A, n = c.frames-1; this.t += dt*this.rate; this.w = Math.min(1, this.w+dt/.32); let f = this.t*c.fps; f = c.loop ? f%n : Math.min(f, n-.001); this.f = f; const i = f|0; if (this.old && this.w < 1) { const k = this.w*this.w*(3-2*this.w); A[8] = this.old.start+Math.min(this.old.frames-1, Math.round(this.of)); A[9] = c.start+Math.round(f); A[10] = k; } else { A[8] = c.start+i; A[9] = c.start+i+1; A[10] = f-i; }
    Q.setFromAxisAngle(UP, this.yaw); A[0] = this.x; A[1] = this.y; A[2] = this.z; A[4] = Q.x; A[5] = Q.y; A[6] = Q.z; A[7] = Q.w; A[11] = this.jaw; this.b.needsUpdate = true;
    if (this.mic) { const h = this.ha; h.set(A); h[11] = 0; h[12] = h[13] = h[14] = 0; h[15] = this.S.g.bodies.att['handR'+this.av.sex]; h[16] = this.mic[0]; h[17] = this.mic[1]; h[18] = this.mic[2]; h[19] = 1; this.hb.needsUpdate = true; }
  }
  free() { this.o?.geometry.dispose(); this.m.dispose(); this.held?.geometry.dispose(); }
}
export class Stage {
  constructor(g) {
    this.g = g; const o = { depthBuffer:true, minFilter:THREE.LinearFilter, magFilter:THREE.LinearFilter, generateMipmaps:false, samples:g.R.preset === 'low' ? 2 : 4 }; this.t = new THREE.WebGLRenderTarget(W, H, o); this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(30, W/H, .1, 60);
    const V = (...a) => ({ value:new THREE.Vector3(...a) }), V4 = (...a) => ({ value:new THREE.Vector4(...a) }); this.un = { uW:{ value:null }, uWr:V4(0, 0, 1, 1), uWv:V4(0, 0, 1, 1), uWz:{ value:-2 }, uWk:{ value:0 }, uPat:{ value:0 }, uT:{ value:0 }, uCa:V(), uCb:V(), uKc:V(1, 1, 1), uKd:V(0, 1, 0), uFc:V(), uAc:V(), uSh:{ value:Array.from({ length:6 }, () => new THREE.Vector4()) } };
    this.setMat = new THREE.ShaderMaterial({ uniforms:this.un, vertexShader:SET.vs, fragmentShader:SET.fs }); this.wallMat = new THREE.ShaderMaterial({ uniforms:this.un, vertexShader:'varying vec2 vQ; void main(){ vQ=uv; gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }', fragmentShader:WALL+'varying vec2 vQ; void main(){ gl_FragColor=scr(wall(vQ)); }' });
    this.full = new THREE.ShaderMaterial({ uniforms:{ uP:{ value:null }, uV:V4(0, 0, 1, 1), uHdr:{ value:0 }, uDim:{ value:1 } }, vertexShader:FULL.vs, fragmentShader:FULL.fs, depthTest:false, depthWrite:false }); this.set = new THREE.Mesh(new THREE.BufferGeometry(), this.setMat); this.wall = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), this.wallMat); this.set.frustumCulled = this.wall.frustumCulled = false; this.scene.add(this.set, this.wall); this.geo = {}; this.mo = new Map(); this.figs = []; this.live = []; this.shots = []; this.sn = 0; this.cc = new THREE.Color();
  }
  get lib() { return this.g.bodies.lib; }
  get tex() { return this.t.texture; }
  /** height of the mouth, front of the face and how far the jaw drops, read from the mesh in its rest pose */
  mouth(av) {
    let m = this.mo.get(av); if (m) return m; const G = av.slots[1].src.attributes, P = G.position.array, T = G.aUv.array, B = this.g.bodies, h = B.pu.uAt.value[B.att['head'+av.sex]].y*1000; let y = 0, z = -1e9; for (let i = 0; i < P.length; i += 4) if ((T[i+2] < 128 || T[i+2] === 1799) && P[i+1] > h-95 && P[i+1] < h+60 && P[i+2] > z) { z = P[i+2]; y = P[i+1]; } // tip of the nose; parts 0 skin, 7 head
    this.mo.set(av, m = new THREE.Vector3((y-34)/1000, (z-16)/1000, .013)); return m;
  }
  /** a microphone with the cube of a channel; the red parts take its colour */
  micGeo() {
    if (this.mg) return this.mg; const P = [], N = [], C = [], I = [], ring = (y0, r0, y1, r1, c, n = 12) => { const o = P.length/3; for (let i = 0; i <= n; i++) { const a = i/n*Math.PI*2, x = Math.cos(a), z = Math.sin(a); P.push(x*r0, y0, z*r0, x*r1, y1, z*r1); N.push(x, 0, z, x, 0, z); C.push(...c, ...c); } for (let i = 0; i < n; i++) { const k = o+i*2; I.push(k, k+1, k+2, k+1, k+3, k+2); } }, D = [.05,.05,.055]; ring(-.05, .012, .085, .015, D); ring(.085, .015, .104, .024, D); ring(.104, .024, .138, .026, [.10,.10,.11]); ring(.138, .026, .157, .016, [.10,.10,.11]); ring(.157, .016, .162, .002, [.10,.10,.11]);
    for (const [ax, s] of [[0, 1], [0, -1], [2, 1], [2, -1]]) { const o = P.length/3, a = .029; for (const [u, v] of [[-a, .036], [a, .036], [a, .088], [-a, .088]]) { P.push(ax ? u*s : a*s, v, ax ? a*s : -u*s); N.push(ax ? 0 : s, 0, ax ? s : 0); C.push(1, 0, 0); } I.push(o, o+1, o+2, o, o+2, o+3); }
    const G = this.mg = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); G.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); G.setIndex(I); return G;
  }
  heldMat() { const B = this.g.bodies; return this.hm ||= new THREE.ShaderMaterial({ uniforms:{ ...this.un, ...B.un, uAq:B.pu.uAq, uAt:B.pu.uAt, uBn:B.pu.uBn }, vertexShader:HELD.vs, fragmentShader:HELD.fs, side:THREE.DoubleSide }); }
  /** the figure for a part: the wanted one, or while it is still loading somebody of the same sex */
  avatar(id) { const L = this.g.bodies.ready, a = L.find(q => q.id === id); if (a?.slots) return a; const s = /female/.test(id) ? 'f' : 'm'; return L.find(q => q.sex === s && q.slots && !/police|medical|construction/.test(q.id)) || L.find(q => q.slots); }
  /** changes the set and the people in it; L = [{ key, av, tint, mic, look, x, z, y, yaw }] */
  stage(name, n, c, L) {
    const s = SETS[name], k = name+(n || ''), u = this.un; if (this.now !== k) { this.now = k; this.set.geometry = this.geo[k] ||= build(name, this.g.look || this.g.vlook, n); const w = s.wall; this.wall.position.set(w[0], w[1], w[4]); this.wall.scale.set(w[2], w[3], 1); u.uWr.value.set(w[0], w[1], w[2], w[3]); u.uWz.value = w[4]; u.uPat.value = s.pat; u.uKc.value.set(...s.key); u.uKd.value.set(...s.dir).normalize(); u.uFc.value.set(...s.fill); u.uAc.value.set(...s.amb); }
    if (c) for (const [q, h] of [[u.uCa.value, c[0]], [u.uCb.value, c[1]]]) { const v = parseInt(h.slice(1), 16); q.set((v >> 16)/255, (v >> 8 & 255)/255, (v & 255)/255); }
    for (const f of this.live) { this.scene.remove(f.o); if (f.held) this.scene.remove(f.held); } const was = this.live; this.live = L.map((q, i) => { const av = this.avatar(q.av); let f = was.find(f => f.key === q.key && f.av === av) || this.figs.find(f => !f.busy && f.av === av) || this.figs.find(f => !f.busy) || (this.figs.push(new Figure(this)), this.figs.at(-1)); if (f.key !== q.key) { f.reset(); f.key = q.key; } f.busy = 1; f.dress(av, q.tint, q.mic, q.look); f.put(q.x, q.z, q.yaw, q.y); if (!f.c) f.play(q.clip || 'idle_neutral_1', { cut:true }); this.scene.add(f.o); if (f.mic) this.scene.add(f.held); return f; }); for (const f of this.figs) f.busy = this.live.includes(f); return this.live;
  }
  /** the picture on the big screen; null = pattern of the channel; k = size of the part that is shown, x y = where it lies 0..1 */
  screen(t, k = 1, x = .5, y = .5) { const u = this.un; u.uW.value = t; u.uWk.value = t ? 1 : 0; u.uWv.value.set((1-k)*x, (1-k)*y, k, k); }
  /** the picture on the big screen is light, not yet a photograph (second camera): k = exposure */
  hot(k) { if (k && this.un.uWk.value) this.un.uWk.value = 1+k; }
  /** draws the stage from c = [x, y, z, looks at x, y, z, angle, lean] */
  film(c, dt, T) {
    const u = this.un, r = this.g.R.r, cam = this.cam; u.uT.value = T; for (let i = 0; i < 6; i++) { const f = this.live[i]; u.uSh.value[i].set(f ? f.x : 0, f ? f.z : 0, f ? .55 : 0, 0); if (f) f.step(dt); } cam.position.set(c[0], c[1], c[2]); cam.up.set(Math.sin(c[7] || 0), Math.cos(c[7] || 0), 0); cam.lookAt(c[3], c[4], c[5]); if (cam.fov !== c[6]) { cam.fov = c[6]; cam.updateProjectionMatrix(); }
    this.pass(() => { r.setRenderTarget(this.t); r.clear(); r.render(this.scene, cam); });
  }
  /** a whole picture instead of the stage: snapshot, board or second camera; part of it as in screen() */
  show(t, k = 1, x = .5, y = .5, hdr = 0, dim = 1) { const u = this.full.uniforms; u.uP.value = t; u.uV.value.set((1-k)*x, (1-k)*y, k, k); u.uHdr.value = hdr; u.uDim.value = dim; this.pass(() => this.g.R.fs(this.full, this.t)); }
  pass(f) { const r = this.g.R.r, old = r.getRenderTarget(), ac = r.autoClear, ca = r.getClearAlpha(), sh = r.shadowMap.enabled, au = r.shadowMap.autoUpdate; r.getClearColor(this.cc); r.autoClear = false; r.shadowMap.enabled = false; r.setClearColor(0x000000, 1); f(); r.setRenderTarget(old); r.autoClear = ac; r.setClearColor(this.cc, ca); r.shadowMap.enabled = sh; r.shadowMap.autoUpdate = au; }
  /** keeps the last picture of the game as a small photograph; returns its number */
  snap() { const R = this.g.R, n = this.sn++, i = n%8, q = this.shots[i] ||= { t:new THREE.WebGLRenderTarget(384, 216, { depthBuffer:false, minFilter:THREE.LinearFilter, magFilter:THREE.LinearFilter, generateMipmaps:false }) }; q.n = n; const u = this.full.uniforms; u.uP.value = R.ldr.texture; u.uV.value.set(0, 0, 1, 1); u.uHdr.value = 0; u.uDim.value = 1; this.pass(() => R.fs(this.full, q.t)); return n; }
  photo(n) { const q = n >= 0 && this.shots[n%8]; return q && q.n === n ? q.t.texture : null; }
  /** second camera in the real town: c = [x, y, z, looks at x, y, z, angle] */
  outside(c) { const R = this.g.R, r = R.r, t = this.lt ||= new THREE.WebGLRenderTarget(384, 216, { type:THREE.HalfFloatType, depthBuffer:true, minFilter:THREE.LinearFilter, magFilter:THREE.LinearFilter, generateMipmaps:false }), cam = this.lc ||= new THREE.PerspectiveCamera(40, 16/9, .5, 1500); cam.position.set(c[0], c[1], c[2]); cam.lookAt(c[3], c[4], c[5]); cam.fov = c[6]; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); this.pass(() => { r.setRenderTarget(t); r.clear(); r.render(R.scene, cam); }); return t.texture; }
  /** everything that is only needed in the flat */
  close() { for (const f of this.live) { this.scene.remove(f.o); if (f.held) this.scene.remove(f.held); } for (const f of this.figs) f.free(); this.figs.length = this.live.length = 0; for (const k in this.geo) this.geo[k].dispose(); this.geo = {}; this.now = null; this.set.geometry = new THREE.BufferGeometry(); this.lt?.dispose(); this.lt = null; this.t.dispose(); }
}
