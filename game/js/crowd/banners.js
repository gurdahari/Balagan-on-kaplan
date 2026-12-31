// Flags and signs above a crowd: one draw call for all of them. The hands that hold them are taken from the motion clips, so poles and boards stay in the hands at every distance.
import { THREE, U, std } from '../render/shared.js';
import { Skel, NB, NQ, B } from '../actors/anim.js';
import { SLOGANS } from '../../data/slogans.js';
import { PICK } from './far.js';
import { MV } from './moves.js';
import { SHOW, SIDE_FS, side } from './light.js';
const BS = 16, PH = 8, COLS = 8, CS = 256, CLIPS = ['flag_big','sign_pump','walk_flag','walk_sign',['flag_up','hold_sign']], NEAR = 2048;   // numbers per banner; phases per swing; the sheet has 8 x 8 pictures; how the hands move: swung, pushed up, walking with a flag and with a sign, held still
const FONT = { 'heavy-sans':['800','Heebo'], 'condensed-sans':['700','Karantina'], 'round-sans':['400','Secular One'], serif:['800','Heebo'], stencil:['700','Karantina'], brush:['400','Rubik Dirt'], handwritten:['700','Amatic SC'] };
const PLAIN = [['#ffffff','#111111','heavy-sans'],['#1f49b5','#ffffff','heavy-sans'],['#fdfdf8','#1b3fae','condensed-sans'],['#ffe31a','#101010','heavy-sans'],['#ffffff','#c8202c','condensed-sans'],['#141416','#ffffff','heavy-sans'],['#f4f1e6','#1a1a1a','handwritten'],['#ffffff','#1a1a1a','round-sans']];
/** breaks a slogan without a known layout into lines of similar length */
const lines = (s, asp) => { const w = s.split(/\s+/), split = n => { const L = [], per = s.length/n; let cur = ''; for (const q of w) { if (cur && (cur+' '+q).length > per*1.2 && L.length < n-1) { L.push(cur); cur = q; } else cur = cur ? cur+' '+q : q; } L.push(cur); return L; }; let best = null, bs = 0; for (let n = 1; n <= Math.min(5, w.length); n++) { const L = split(n), k = Math.min(1/L.length, asp/(Math.max(...L.map(q => q.length))*.50)); if (k > bs) { bs = k; best = L; } } return best; };
const star = (x, cx, cy, r, lw, col) => { x.strokeStyle = col; x.lineWidth = lw; x.lineJoin = 'miter'; for (const s of [1, -1]) { x.beginPath(); for (let i = 0; i < 3; i++) { const a = i*2.0944; x.lineTo(cx+Math.sin(a)*r, cy-s*Math.cos(a)*r); } x.closePath(); x.stroke(); } };
/** Arabic letters: a font of the game, otherwise the one of the device */
const AR = '"Cairo", "Noto Sans Arabic", "Segoe UI", Tahoma, Arial, sans-serif', ARAB = /[\u0600-\u06ff]/;
/** N x N pictures: 0-5 flags, 6 and 7 for single figures, from 8 on the signs of this rally, then those of the counter rally; returns the size of each sign in metres and how many belong to the rally.
 *  o (small gatherings): { signs:[...like SLOGANS], flags:[{ bg, fg, text } | { bands:[...] }] in the cells 1-7 } on a sheet of 4 x 4 pictures, or 4 x 6 */
export async function sheet(R, o = null) {
  const N = o ? 4 : COLS, M = o ? o.signs.length > 8 ? 6 : 4 : COLS, cv = document.createElement('canvas'); cv.width = CS*N; cv.height = CS*M; const x = cv.getContext('2d'), at = (i, f) => { x.save(); x.beginPath(); x.rect(i%N*CS, (i/N|0)*CS, CS, CS); x.clip(); x.translate(i%N*CS, (i/N|0)*CS); f(); x.restore(); }; if (o && [...o.signs.map(q => q.look?.lines?.join('') || q.he), ...(o.flags || []).map(f => f?.text || '')].some(t => ARAB.test(t))) await document.fonts.load('800 40px "Cairo"', 'سلام').catch(() => {}); await Promise.all(Object.values(FONT).map(([w, f]) => Promise.all([document.fonts.load(`${w} 40px "${f}"`, 'אבג'), document.fonts.load(`${w} 40px "${f}"`, 'ABC')]).catch(() => {})));
  x.fillStyle = '#ddd'; x.fillRect(0, 0, CS*N, CS*M); const S = CS, blue = '#1447b8', band = (cols) => cols.forEach((c, i) => { x.fillStyle = c; x.fillRect(0, i*S/cols.length, S, S/cols.length+1); });
  at(0, () => { x.fillStyle = '#f6f6f4'; x.fillRect(0, 0, S, S); x.fillStyle = blue; x.fillRect(0, S*.094, S, S*.156); x.fillRect(0, S*.75, S, S*.156); x.translate(S/2, S/2); x.scale(8/11, 1); star(x, 0, 0, S*.172, S*.034, blue); });
  if (o) (o.flags || []).forEach((f, i) => { if (f) at(i+1, () => cloth(x, S, f)); }); else {
  at(1, () => band(['#e40303','#ff8c00','#ffed00','#008026','#24408e','#732982']));
  at(2, () => { x.fillStyle = '#ee3d8f'; x.fillRect(0, 0, S, S); }); at(3, () => { x.fillStyle = '#121214'; x.fillRect(0, 0, S, S); }); at(4, () => { x.fillStyle = '#1b4fc0'; x.fillRect(0, 0, S, S); x.translate(S/2, S/2); x.scale(8/11, 1); star(x, 0, 0, S*.2, S*.04, '#ffffff'); }); at(5, () => { x.fillStyle = '#f4f4f0'; x.fillRect(0, 0, S, S); x.fillStyle = blue; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `700 ${S*.62}px Karantina`; x.fillText('קפלן', S/2, S*.52, S*.9); });
  // two of the figures (data/figures.js) bring their own: the five colours of the Druze community and the sign of the tycoon
  at(6, () => { band(['#d8202f','#f6d21f','#1d4fb8','#f6f6f2']); x.fillStyle = '#1a8a3c'; x.beginPath(); x.moveTo(0, 0); x.lineTo(S*.42, S/2); x.lineTo(0, S); x.closePath(); x.fill(); });
  at(7, () => { x.fillStyle = '#ffffff'; x.fillRect(0, 0, S, S); x.scale(.7, 1); const W = S/.7; x.fillStyle = '#14233f'; x.textAlign = 'center'; x.textBaseline = 'middle'; for (const [q, y, f] of [['שוויון',.30,.40],['לכולם*',.62,.36],['*בכפוף לתנאים',.88,.12]]) { x.font = `800 ${S*f}px Heebo`; x.fillText(q, W/2, S*y, W*.92); } });
  }
  const of = c => SLOGANS.filter(s => s.era === R.era && s.camp === c && s.kind.some(k => k === 'sign' || k === 'banner') && s.len <= 13 && !s.names), own = o ? o.signs : of(R.camp).slice(0, 32), L = o ? own.slice(0, N*M-8) : [...own, ...of(R.camp === 'for' ? 'against' : 'for')].slice(0, N*N-8), size = []; L.forEach((s, i) => { const lk = s.look, p = PLAIN[(i*5+3)%PLAIN.length], [bg, fg, ty] = lk ? [lk.bg, lk.fg, lk.type] : p, shape = lk ? lk.shape : s.he.length > 26 ? 'placard' : s.he.length < 9 ? 'rect' : 'wide', [w, h] = shape === 'wide' || shape === 'flag' ? [1.12, .56] : shape === 'placard' ? [.70, .90] : shape === 'round' ? [.70, .70] : [.88, .68], T = lk ? lk.lines : lines(s.he.replace(/\s[-–]\s/g, ' '), w/h); size.push([w, h]);
    at(8+i, () => { x.fillStyle = bg; x.fillRect(0, 0, S, S); const W = S*w/h; x.scale(h/w, 1); const [wt0, fam] = FONT[ty] || FONT['heavy-sans'], n = T.length, m = S*.07, H = (S-2*m)/n; x.fillStyle = fg; x.textAlign = 'center'; x.textBaseline = 'middle'; T.forEach((t, k) => { const ar = ARAB.test(t), F = ar ? AR : `"${fam}"`, wt = ar ? 800 : wt0; let f = H*(ar ? .78 : fam === 'Karantina' || fam === 'Amatic SC' ? 1.16 : .86); x.font = `${wt} ${f}px ${F}`; const q = x.measureText(t).width; if (q > W*.9) { f *= W*.9/q; x.font = `${wt} ${f}px ${F}`; } if (lk?.accent && k === n-1 && n > 1) x.fillStyle = lk.accent; x.fillText(t, W/2, m+H*(k+.53)); if (ty === 'brush') { x.strokeStyle = x.fillStyle; x.lineWidth = f*.05; x.strokeText(t, W/2, m+H*(k+.53)); } x.fillStyle = fg; }); if (!lk && i%3 === 0) { x.strokeStyle = fg; x.lineWidth = S*.022; x.strokeRect(S*.035, S*.035, W-S*.07, S*.93); } }); });
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.flipY = false; return { t, size, own:Math.min(own.length, L.length), len:L.map(s => s.len ?? s.he.split(' ').length), grid:[N, M] };
}
/** a flag with bands, or with a word on it */
const cloth = (x, S, f) => { if (f.bands) f.bands.forEach((c, i) => { x.fillStyle = c; x.fillRect(0, i*S/f.bands.length, S, S/f.bands.length+1); }); else { x.fillStyle = f.bg; x.fillRect(0, 0, S, S); } if (f.star) { x.save(); x.translate(S/2, S/2); x.scale(8/11, 1); star(x, 0, 0, S*.2, S*.04, f.star); x.restore(); } if (!f.text) return; const L = f.text.split('|'), h = S*.8/L.length; x.fillStyle = f.fg; x.textAlign = 'center'; x.textBaseline = 'middle'; x.save(); x.scale(.72, 1); L.forEach((t, i) => { const F = ARAB.test(t) ? AR : f.font || 'Heebo'; let q = h*.8; x.font = `800 ${q}px ${F}`; const w = x.measureText(t).width; if (w > S/.72*.88) { q *= S/.72*.88/w; x.font = `800 ${q}px ${F}`; } x.fillText(t, S/.72/2, S*.1+h*(i+.52)); }); x.restore(); };
const VS = PICK + /* glsl */`
attribute vec4 iP,bB,bC,bD; uniform vec3 uBp[${CLIPS.length*PH*2}]; uniform float uNr; uniform vec4 uLk; varying vec2 vUv2; flat varying vec2 vB;
vec3 rotY(vec3 p,float a){ float c=cos(a),s=sin(a); return vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s); }
void hand(int o,float c,inout vec3 g,inout vec3 d,inout vec3 v,float w){ float q=fract(c)*${PH}.; int i=int(q)%${PH},j=(i+1)%${PH}; float f=q-floor(q); vec3 a=uBp[o+i*2+1],b=uBp[o+j*2+1]; g+=mix(uBp[o+i*2],uBp[o+j*2],f)*w; d+=mix(a,b,f)*w; v+=(b-a)*w; }
// kind 0 = flag that is swung, 1 = sign, 2 = flag held upright; iP place and turn, bB size seed picture kind, bC width height pole(above the right hand) distance to the stage (-1 = the player's own), bD speed since camp+.99*step
vec3 banner(out vec3 nor){
  nor=vec3(0.,1.,0.); vec4 A=iP; A.xz+=bD.xy*clamp(uCr.x-bD.z,0.,2.); float sd=bB.y,sz=bB.x,part=position.x; int kind=int(bB.w+.5); vUv2=position.yz; vB=vec2(part,bB.z); vec2 lk=A.xz-cameraPosition.xz; float far=dot(lk,lk); if(sz<.01||far<uNr) return vec3(0.,-9999.,0.);
  bool go=dot(bD.xy,bD.xy)>.04,own=bC.w<0.; int m=go?(kind==0?${MV.walkflag}:${MV.walksign}):kind==0?${MV.flag}:${MV.sign}; float live=go||own?1.:smoothstep(-.05,.05,(bD.w>=1.?uCr.w:uSt.w)-fract(sd*43.1)); vec3 g=vec3(0.),d=g,v=g;
  hand((go?(kind==0?2:3):kind==0?0:1)*${PH*2},crStep(m,sd,bC.w,bD.xyz,fract(bD.w),sz),g,d,v,live); if(live<1.) hand(${4*PH*2},crCyc(${MV.hold},sd,bC.w),g,d,v,1.-live);
  d=rotY(normalize(d),A.w); v=rotY(v,A.w); vec3 P=A.xyz+rotY(g*sz,A.w); float w=bC.x,h=bC.y,L=bC.z;
  // what hangs in the view: close to the lens or between it and the player a flag is rolled up and a sign turned edgewise
  vec3 wind=normalize(vec3(-.8,0.,.45))*(.55+.35*sin(uTime*.9+A.x*.13+A.z*.09)),q=P+d*(L+(kind==1?.4*h:-.5*h))+(kind==1?vec3(0.):wind*.5*w)-cameraPosition; float roll=0.; if(!own&&far<64.){ float f=clamp(dot(q.xz,uLk.xy),0.,uLk.z); roll=1.-smoothstep(1.7,3.1,length(q-vec3(uLk.x,uCr2.z,uLk.y)*f)); }
  if(part<.5){ vec3 p=P+d*(position.z*(L+.3)-.3); float D=distance(p,cameraPosition),r=.0135*smoothstep(.25,.7,D)*(1.-smoothstep(70.,110.,D)); vec3 e=normalize(cross(d,vec3(.01,.01,1.01))),b=cross(d,e); if(position.y>1.5){ e=normalize(cross(d,cameraPosition-p)); nor=normalize(cross(e,d)); return p+e*(position.y-2.5)*2.*r*1.3; } float a=position.y*6.2831853; nor=e*cos(a)+b*sin(a); return p+nor*r; }
  if(kind!=1){
    vec3 c=wind-v*2.6*(.7+.6*fract(sd*7.1)); c-=d*dot(c,d); float cl=length(c); c/=max(cl,.05); float room=(P.y-A.y+d.y*(L-h)-2.08)/w,hang=clamp(min(1.1-cl*1.3,room*.72),.06,.9),u=position.y,k=position.z; vec3 n=normalize(cross(c,d)),dn=normalize(c*(1.-hang*.75)+vec3(0.,-1.,0.)*hang); float ph=uTime*(6.+2.*fract(sd*3.7))-u*5.2+sd*40.+k*1.3,am=.13*u*w*(1.-.5*hang)*(1.-roll);
    float lo=max(0.,u-roll*1.02); vec3 pole=P+d*(L-(1.-k)*h),e=normalize(cross(d,vec3(.01,.01,1.01))),b=cross(d,e); float a=u*8.4+sd*9.,ro=roll<.001?0.:(.018+.016*u)*min(1.,roll*4.); vec3 rd=e*cos(a)+b*sin(a); nor=normalize(mix(n-c*cos(ph)*am*4.2,rd,step(.5,roll))); return pole+rd*ro+dn*lo*w*.97+n*sin(ph)*am; }
  vec3 fw=vec3(sin(A.w),0.,cos(A.w)); fw=normalize(fw-d*dot(fw,d)); vec3 r=cross(d,fw),t=normalize(q-d*dot(q,d)); r=normalize(mix(r,dot(r,t)<0.?-t:t,roll)+vec3(1e-4)); fw=cross(r,d); nor=fw; return P+d*(L-.1+position.z*h)+r*(position.y-.5)*w+fw*.018;
}
`;
/** the shape of one banner: x = 0 pole, 1 cloth or board; y, z along and across it. far = few triangles, the pole is a ribbon that faces the camera (y from 2) */
const shape = far => { const P = [], ix = [], quad = (a, nu) => { for (const t of [a, a+1, a+nu+2, a, a+nu+2, a+nu+1]) ix.push(t); }, grid = (x, nu, nv, y0 = 0) => { const o = P.length/3; for (let v = 0; v <= nv; v++) for (let u = 0; u <= nu; u++) P.push(x, y0+u/nu, v/nv); for (let v = 0; v < nv; v++) for (let u = 0; u < nu; u++) quad(o+v*(nu+1)+u, nu); }; if (far) { grid(0, 1, 1, 2); grid(1, 3, 1); } else { grid(0, 5, 1); grid(1, 9, 2); } return [new Float32Array(P), ix]; };
export class Banners {
  /** set = crowdSet() of the crowd these belong to, cap = how many can be close to the camera */
  constructor(R, lib, set, cap = NEAR) { this.R = R; this.lib = lib; this.set = set; this.cap = cap; const tab = []; for (const name of CLIPS) tab.push(...this.swing(name)); this.tab = tab; this.mesh = null; }
  /** the raised hand, eight times per swing */
  hand(name) { return this.swing(name).filter((v, i) => !(i&1)); }
  /** where the right hand is and where the pole points, eight times per swing: position, direction. Clips made for a pole say how it lies in the hand */
  swing(name) {
    const lib = this.lib, c = [].concat(name).map(n => lib.get(n, 'm')).find(Boolean) || lib.get('hold_sign', 'm'), sk = c.sk, q = new Float32Array(NQ+3), G = new Float32Array(NB*7), out = [], V = a => new THREE.Vector3(...a), pole = c.prop?.bone === 'handR' ? c.prop : null; for (let i = 0; i < PH; i++) {
      lib.sample(c, i/PH*c.dur, q); sk.fk(q, [q[NQ], q[NQ+1], q[NQ+2]], null, G); const o = B.handR*7, r = V([G[o+4], G[o+5], G[o+6]]), H = new THREE.Quaternion(G[o], G[o+1], G[o+2], G[o+3]); if (pole) { out.push(V(pole.p).applyQuaternion(H).add(r), V([0, 1, 0]).applyQuaternion(new THREE.Quaternion(...pole.q)).applyQuaternion(H).normalize()); continue; }
      const tip = (h, f) => { const a = V([G[h*7+4], G[h*7+5], G[h*7+6]]); return a.clone().add(a.sub(V([G[f*7+4], G[f*7+5], G[f*7+6]])).normalize().multiplyScalar(.085)); }, a = tip(B.handR, B.foreR), b = tip(B.handL, B.foreL); out.push(a.y > b.y ? a : b, V([0, 1, 0]));
    } return out;
  }
  /** L: [{ x, y, z, yaw, size, seed, ds, kind, cell, w, h, pole, camp }] */
  build(L, tex, grid = [COLS, COLS]) {
    this.clear(); const n = this.n = L.length, A = this.A = new Float32Array(n*BS); this.size = new Float32Array(L.map(b => b.size || 1)); this.lo = 1e9; this.hi = -1; L.forEach((b, i) => A.set([b.x, b.y, b.z, b.yaw, b.size, b.seed, b.cell, b.kind ?? (b.sign ? 1 : 0), b.w, b.h, b.pole, b.ds, 0, 0, 0, b.camp ? 1 : 0], i*BS));
    const mk = (far, A, name) => { const [P, ix] = shape(far), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(P.length).fill(.57), 3)); g.setIndex(ix); const I = new THREE.InstancedInterleavedBuffer(A, BS); I.setUsage(THREE.DynamicDrawUsage); ['iP','bB','bC','bD'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(I, 4, i*4))); g.instanceCount = 0; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
      const nr = { value:0 }, mat = std({ roughness:.86, side:THREE.DoubleSide }, { key:'banners', uniforms:{ ...this.set, ...SHOW, uBp:{ value:this.tab }, uSheet:{ value:tex }, uSn:{ value:new THREE.Vector2(...grid) }, uNr:nr }, vs:'uniform float uTime;' + VS, vnormal:'vec3 bn; vec3 bp=banner(bn); objectNormal=bn;', vmain:'transformed=bp;', fs:'uniform sampler2D uSheet; uniform vec2 uSn; varying vec2 vUv2; flat varying vec2 vB;'+SIDE_FS, emissive:side(), map:`{ vec3 c=vec3(.46,.40,.32); if(vB.x>.5){ vec2 uv=vUv2; if(vB.y>7.5&&!gl_FrontFacing) uv.x=1.-uv.x; vec2 cell=vec2(mod(vB.y,uSn.x),floor(vB.y/uSn.x)); c=texture2D(uSheet,(cell+.012+vec2(uv.x,1.-uv.y)*.976)/uSn,-.7).rgb; } diffuseColor.rgb=c; }` });
      const o = new THREE.Mesh(g, mat); o.frustumCulled = false; o.castShadow = false; o.receiveShadow = true; o.matrixAutoUpdate = false; o.name = name; this.R.scene.add(o); return { o, g, I, nr, A }; };
    const f = mk(true, A, 'banners'); this.mesh = f.o; this.I = f.I; this.nr = f.nr; f.g.instanceCount = n; this.N = mk(false, new Float32Array(this.cap*BS), 'bannersnear'); this.k = 0;
  }
  /** those close to the camera are drawn from a second small table with finer cloth: r = up to which distance */
  start(r) { this.nr.value = r*r; this.r2 = r*r; this.k = 0; }
  take(i, dx = 0, dz = 0) { const k = this.k; if (k >= this.cap) return; this.k++; const A = this.A, D = this.N.A, o = i*BS, q = k*BS; for (let j = 0; j < BS; j++) D[q+j] = A[o+j]; D[q] += dx; D[q+2] += dz; }
  show(on) { if (!this.mesh) return; this.mesh.visible = on; if (!on) this.N.o.visible = false; }
  /** let go of a flag, or take it up again */
  hide(i, on = true) { if (i < 0 || !this.A) return; this.A[i*BS+4] = on ? 0 : this.size[i]; this.dirt(i); }
  move(i, x, y, z, yaw, vx = 0, vz = 0, t = 0, step = 0) { if (i < 0 || !this.A) return; const A = this.A, o = i*BS; A[o+15] = Math.floor(A[o+15])+.99*step; A[o] = x; A[o+1] = y; A[o+2] = z; A[o+3] = yaw; A[o+12] = vx; A[o+13] = vz; A[o+14] = t; this.dirt(i); }
  dirt(i) { if (i < this.lo) this.lo = i; if (i > this.hi) this.hi = i; }
  /** sends what has changed, once per frame */
  flush() { const N = this.N; if (!N) return; N.g.instanceCount = this.k; N.o.visible = this.k > 0; if (this.k) this.range(N.I, 0, this.k); if (this.hi < 0) return; this.range(this.I, this.lo, this.hi+1); this.lo = 1e9; this.hi = -1; }
  range(I, a, b) { const r = I.updateRanges, q = I.one ||= { start:0, count:0 }; r.length = 0; q.start = a*BS; q.count = (b-a)*BS; r.push(q); I.needsUpdate = true; }
  clear() { if (!this.mesh) return; for (const o of [this.mesh, this.N.o]) { o.removeFromParent(); o.geometry.dispose(); o.material.dispose(); } this.mesh = this.N = null; }
}
