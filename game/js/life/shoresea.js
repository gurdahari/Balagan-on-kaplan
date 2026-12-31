// Surfers: a set of waves that rise, break in the middle and run out as foam, and people who sit behind them on their boards, take one, stand up, ride along the shoulder, fall or turn out, and paddle back.
// All waves are one mesh (one draw call); the same formula gives the surfers their height.
import { THREE, std, U } from '../render/shared.js';
import { clamp, damp, dampAngle, smooth } from '../core/util.js';
import { Group, LV } from './shorebase.js';
const R = Math.random, TAU = Math.PI*2, MAX = 4, HALF = 34, BACK = 5.2, FRONT = 2.3, UP = new THREE.Vector3(0, 1, 0), Q1 = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), AX = new THREE.Vector3();
const FROM = -118, LINE = -90, BREAK = -82, END = -9;            // metres before the water line: where a wave rises, where the surfers wait, where it breaks, where it is over
const VS = `
uniform vec4 uWv[${MAX}]; uniform vec4 uWo; uniform vec2 uWn; varying vec4 vSw;
void swell(vec3 a,out vec3 p,out vec3 n){ vec4 w=uWv[int(a.y+.5)]; float s=a.x,q=a.z*${HALF.toFixed(1)},k=s<0.?${BACK.toFixed(1)}:${FRONT.toFixed(1)},f=exp(-s*s/(k*k)),d=abs(q-w.w*.35),g=smoothstep(${HALF.toFixed(1)},14.,d),A=w.y,h=A*f*g;
 float ds=-2.*s/(k*k)*h; vec2 I=uWo.zw,N=uWn; p=vec3(uWo.x+I.x*(w.x+s)+N.x*q,${LV.toFixed(1)}+.035+h,uWo.y+I.y*(w.x+s)+N.y*q); n=normalize(vec3(-ds*I.x,1.,-ds*I.y)); vSw=vec4(s,q-w.w,h,w.z); }`;
const FS = `varying vec4 vSw; float gFo;
vec4 swellCol(vec3 wp){ vec2 p=wp.xz; float s=vSw.x,q=vSw.y,h=vSw.z,w=vSw.w,t=uTime,b=w>.1?smoothstep(w,w-5.,abs(q)):0.; vec2 e=p+.35*vec2(vnoise(p*1.3+t*.3),vnoise(p*1.3+9.-t*.3)); float n=vnoise(p*3.1+vec2(t*.6,0.))*.55+vnoise(p*8.3-t*.7)*.45,m=vnoise(p*.62+3.),r1=1.-abs(2.*vnoise(e*2.1+vec2(t*.12,4.))-1.),r2=1.-abs(2.*vnoise(e*4.9-t*.1)-1.),far=smoothstep(.02,.16,fwidth(p.x)+fwidth(p.y));
 float lace=mix(smoothstep(.74,.97,r1*.62+r2*.38)+.35*smoothstep(.80,.98,r2),.26,far),roll=b*smoothstep(-2.4,-.5,s)*smoothstep(5.2,2.4,s),tr=b*smoothstep(-13.5,-2.5,s)*smoothstep(.2,-2.2,s)*smoothstep(.20,.62,m+.35*smoothstep(-8.,-2.,s))*lace,lip=smoothstep(.45,1.,h)*smoothstep(-1.,-.1,s)*smoothstep(.9,.2,s)*smoothstep(.45,.72,n)*.7;
 gFo=clamp(roll*(.45+.75*n)+tr*.75+lip,0.,1.); vec3 o=mix(vec3(.028,.110,.130),vec3(.050,.225,.205),clamp(h*.8,0.,1.)*smoothstep(-1.5,1.6,s)); o*=.88+.24*n; return vec4(mix(o,vec3(.93,.96,.97),gFo),max(smoothstep(.03,.24,h),gFo)*smoothstep(14.,10.,abs(s))); }`;
export class Surf extends Group {
  constructor(S, d) {
    super(S, d); this.least = 1; const a = .35, c = Math.cos(a), s = Math.sin(a), I = this.I = [.95186*c+.30650*s, .30650*c-.95186*s], N = this.N = [.30650*c-.95186*s, -.95186*c-.30650*s], T = S.g.city; let k = 0; while (k < 170 && T.T(d.x+I[0]*k, d.z+I[1]*k) < LV) k++; this.o = [d.x+I[0]*k, d.z+I[1]*k];
    this.W = []; this.next = 0; this.un = { uWv:{ value:Array.from({ length:MAX }, () => new THREE.Vector4(0, 0, 0, 0)) }, uWo:{ value:new THREE.Vector4(this.o[0], this.o[1], I[0], I[1]) }, uWn:{ value:new THREE.Vector2(N[0], N[1]) } }; this.build();
    const col = [[.20,.50,.72],[.90,.45,.20],[.95,.80,.25],[.30,.62,.50],[.80,.25,.30],[.92,.92,.90]]; for (let i = 0; i < d.want; i++) { const p = this.man(this.x, this.z, 0); if (!p) break; const h = p.sh; p.fixed = true; h.st = 'wait'; h.c = LINE+(R()-.5)*8; h.q = (i-(d.want-1)/2)*6+(R()-.5)*3; h.tint = col[i%col.length]; h.t = R()*4; h.b = { x:0, y:0, z:0, yaw:0 }; p.act('surf_sit', { at:R()*4 }); }
    for (let i = 0; i < 2; i++) { this.rise(); this.W.at(-1).c = FROM+30+i*38; } this.step0();
  }
  build() {
    const X = [-14,-10.5,-8,-6,-4.4,-3.1,-2,-1.1,-.4,.2,.7,1.2,1.8,2.6,3.8,5.6], NZ = 30, P = [], J = []; for (let k = 0; k < MAX; k++) for (let j = 0; j <= NZ; j++) for (let i = 0; i < X.length; i++) { P.push(X[i], k, j/NZ*2-1); if (i && j) { const a = P.length/3-1, w = X.length; J.push(a-w-1, a-1, a, a-w-1, a, a-w); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => i%3 === 1 ? 1 : 0), 3)); g.setIndex(J);
    const m = std({ transparent:true, depthWrite:false, side:THREE.DoubleSide, roughness:.2 }, { key:'swell', uniforms:this.un, vs:VS, vnormal:'vec3 swP,swN; swell(position,swP,swN); objectNormal=swN;', vmain:'transformed=swP;', fs:FS, map:'{ vec3 wp=cameraPosition-vViewPosition*mat3(viewMatrix); vec4 c=swellCol(wp); if(c.a<.01) discard; diffuseColor=c; }', rough:'roughnessFactor=mix(.17,.85,gFo);' });
    const e = this.mesh = new THREE.Mesh(g, m); e.name = 'swell'; e.frustumCulled = false; e.renderOrder = -4; e.receiveShadow = false; e.matrixAutoUpdate = false; this.g.R.scene.add(e);
  }
  /** their time is over: they paddle in, one after the other, and walk away over the sand */
  end() { if (this.over) return; if (!this.m.length) { this.drop(); return; } if (this.bye) return; this.bye = true; for (const p of this.m) if (p.sh) p.sh.late = R()*9; }
  rise() { this.W.push({ c:FROM, a:0, v:0, A:.75+R()*.55, q0:(R()-.5)*22, w:0, l:null, r:null }); }
  /** height of the water here, over the level of the sea */
  height(c, q) { let y = 0; for (const w of this.W) { const s = c-w.c; if (s < -14 || s > 6) continue; const k = s < 0 ? BACK : FRONT; y += w.a*Math.exp(-s*s/(k*k))*(1-smooth(14, HALF, Math.abs(q-w.q0*.35))); } return y; }
  world(c, q, out) { out.x = this.o[0]+this.I[0]*c+this.N[0]*q; out.z = this.o[1]+this.I[1]*c+this.N[1]*q; }
  step0() { for (const p of this.m) { this.world(p.sh.c, p.sh.q, p); p.y = LV; } }
  update(dt) {
    const L = this.W; if ((this.next -= dt) < 0 && L.length < MAX) { this.rise(); this.next = 6.5+R()*6; } for (let i = L.length-1; i >= 0; i--) { const w = L[i]; w.v = w.c < -30 ? 4.6 : 3.2; w.c += w.v*dt; w.a = w.A*smooth(FROM, BREAK-4, w.c)*(1-.62*smooth(BREAK+18, -34, w.c))*(1-smooth(-24, END, w.c)); w.w = w.c > BREAK ? Math.min(HALF, (w.c-BREAK)*.62) : 0; if (w.c > END) L.splice(i, 1); }
    const V = this.un.uWv.value; for (let i = 0; i < MAX; i++) { const w = L[i]; if (w) V[i].set(w.c, w.a, w.w, w.q0); else V[i].set(0, 0, 0, 0); } this.mesh.visible = this.d2 === undefined || this.d2 < 420*420;
    for (const p of this.m) { const h = p.sh, b = h?.b; if (!b || !this.near2) continue; this.S.put('board', b.x, b.y, b.z, Q1.setFromAxisAngle(UP, b.yaw).multiply(Q2.setFromAxisAngle(AX.set(1, 0, 0), b.tip || 0)), h.tint); } this.near2 = this.d2 === undefined || this.d2 < 170*170;
  }
  /** looks and moves along the way (dc inland, dq along the shore) */
  yaw(dc, dq) { return Math.atan2(this.I[0]*dc+this.N[0]*dq, this.I[1]*dc+this.N[1]*dq); }
  step(p, dt) {
    const h = p.sh, t = this.S.time; p.v = 0; h.t -= dt; let dc = 0, dq = 0, face = null; if (this.bye && h.st !== 'in' && !/up|ride|fall|under|paddle/.test(h.st) && (h.late -= dt) < 0) { h.st = 'in'; p.act('surf_paddle', { fade:.6 }); }
    if (h.st === 'in') { dc = 2.1; face = this.yaw(1, 0); if (h.c > -2.5) { this.m.splice(this.m.indexOf(p), 1); this.S.home(p); if (!this.m.length) { this.over = true; this.done(); } return; } }
    else if (h.st === 'wait') { face = this.yaw(-1, Math.sin(h.i*2.1)*.5); dq = Math.sin(t*.3+h.i)*.12; const w = this.W.find(w => w.c < h.c-9 && w.c > h.c-15 && !w[h.q > w.q0 ? 'l' : 'r']); if (w && h.t < 0) { if (R() < .62) { h.dir = h.q > w.q0 ? 1 : -1; w[h.dir > 0 ? 'l' : 'r'] = p; h.w = w; h.st = 'paddle'; h.sp = .4; p.act('surf_paddle', { fade:.5 }); } else h.t = 3; } }
    else if (h.st === 'paddle') { const w = h.w; h.sp = Math.min(3.6, h.sp+1.5*dt); dc = h.sp; face = this.yaw(1, 0); if (w.c > h.c-1.4) { h.st = 'up'; h.t = 1; h.vq = 0; this.S.play(p, 'surf_up', 'surf_ride', .1); } }
    else if (h.st === 'up' || h.st === 'ride') {
      const w = h.w, L = this.W.includes(w); if (!L) { h.st = 'out'; p.act('surf_paddle', { fade:.4 }); return; } if (h.st === 'up' && h.t < 0) { h.st = 'ride'; h.t = 4+R()*5; if (this.near) this.say(p, 'sea_surf', .2); }
      const c1 = w.c+1.25, q1 = w.q0+h.dir*(w.w+2.6); dc = (c1-h.c)*3.2+w.v; h.vq = damp(h.vq, clamp((q1-h.q)*1.6, -1.2, 4.2)*(h.st === 'up' ? .3 : 1), 3, dt); dq = h.vq; face = this.yaw(Math.max(1.4, dc*.75), dq*1.15);
      if (h.st === 'ride' && (h.t < 0 || w.c > -30 || Math.abs(h.q) > HALF-3)) { if (R() < .5) { h.st = 'fall'; h.t = .92; this.S.play(p, 'surf_fall', null, .08); h.b.go = [this.I[0]*w.v*.8, this.I[1]*w.v*.8]; } else { h.st = 'out'; h.t = 0; p.act('surf_paddle', { fade:.6 }); } } }
    else if (h.st === 'fall') { dc = 1.4; if (h.t < 0) { h.st = 'under'; h.t = 1.1+R(); this.g.sound && this.S.sound('step_wet_1', p.x, LV, p.z, .5, .6); } }
    else if (h.st === 'under') { if (h.t < 0) { h.st = 'out'; h.b.go = null; p.act('surf_paddle'); } }
    else { const c1 = h.c1 ??= LINE+(R()-.5)*8, side = h.q < 0 ? -1 : 1, q1 = h.q2 ??= side*(9+R()*17), dx = c1-h.c, dy = q1-h.q, d = Math.hypot(dx, dy), v = 1.7; if (d < 1) { h.st = 'wait'; h.c1 = h.q2 = undefined; h.t = 2+R()*6; p.act('surf_sit', { fade:.6 }); } else { dc = dx/d*v; dq = dy/d*v; face = this.yaw(dc, dq); } }
    // nobody drifts onto the board of another
    if (h.st !== 'under') for (const o of this.m) { const e = o.sh; if (o === p || !e) continue; const a = h.c-e.c, b = h.q-e.q, d = Math.hypot(a, b); if (d < 2.8) { const k = (2.8-d)*1.6; dq += (b || h.i-e.i) > 0 ? k : -k; if (h.st === 'out' || h.st === 'wait') dc += a > 0 ? k*.4 : -k*.4; } }
    h.c += dc*dt; h.q += dq*dt; this.world(h.c, h.q, p); if (face !== null) p.yaw = dampAngle(p.yaw, face, h.st === 'ride' || h.st === 'up' ? 5 : 1.6, dt); const y = this.height(h.c, h.q), b = h.b, under = h.st === 'under'; p.y = LV+.07+y+Math.sin(t*1.1+h.i*1.7)*.035-(under ? 2.4 : 0);
    if (b.go) { b.x += b.go[0]*dt; b.z += b.go[1]*dt; b.y = LV+.08+y*.6; b.yaw += dt*.8; if (under) { h.c += ((b.x-this.o[0])*this.I[0]+(b.z-this.o[1])*this.I[1]-h.c)*Math.min(1, dt*2); h.q += ((b.x-this.o[0])*this.N[0]+(b.z-this.o[1])*this.N[1]-h.q)*Math.min(1, dt*2); } } else { b.x = p.x; b.y = p.y; b.z = p.z; b.yaw = p.yaw; b.tip = damp(b.tip || 0, h.st === 'ride' || h.st === 'up' ? .10 : 0, 4, dt); }
  }
  bumped() {}
  done() { this.g.R.scene.remove(this.mesh); this.mesh.geometry.dispose(); this.mesh.material.dispose(); for (const p of this.m) if (p.sh) p.sh.b = null; }
}
