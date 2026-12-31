// The water cannon of the police: drives slowly, turns its turret, and throws a jet that pushes people back and wets the road.
import { THREE, U } from '../render/shared.js';
import { clamp, damp, wrap, dist2 } from '../core/util.js';
import { FS } from './far.js';
import { OFF, RUN } from './flow.js';
import { MV } from './moves.js';
const G = 9.81, V0 = 23, N = 30, NW = 220, rnd = Math.random, PIV = [0, 3.075, .95], MUZ = [0, 3.733, 2.376];
/** dark wet patches on the asphalt, a ring buffer of quads; they dry slowly */
class Wet {
  constructor(g) {
    const q = this.q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1,0,-1, -1,0,1, 1,0,1, 1,0,-1]), 3)); q.setIndex([0,1,2,0,2,3]); this.A = new THREE.InstancedBufferAttribute(new Float32Array(NW*4), 4).setUsage(THREE.DynamicDrawUsage); this.B = new THREE.InstancedBufferAttribute(new Float32Array(NW*2), 2).setUsage(THREE.DynamicDrawUsage); q.setAttribute('iA', this.A); q.setAttribute('iB', this.B); q.instanceCount = 0; this.n = this.i = 0; this.t = { value:0 };
    const m = new THREE.ShaderMaterial({ transparent:true, depthWrite:false, polygonOffset:true, polygonOffsetFactor:-4, polygonOffsetUnits:-4, uniforms:{ uT:this.t, uFogCol:U.uFogCol, uNight:U.uNight }, vertexShader:'attribute vec4 iA; attribute vec2 iB; uniform float uT; varying vec2 p; varying vec3 w; varying float a; void main(){ p=position.xz; float g=smoothstep(0.,1.6,uT-iB.x); w=vec3(iA.x+position.x*iA.w*(.55+.45*g),iA.y+.012,iA.z+position.z*iA.w*(.55+.45*g)); a=iB.y*g*smoothstep(240.,60.,uT-iB.x); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }',
      fragmentShader:'varying vec2 p; varying vec3 w; varying float a; uniform vec3 uFogCol; uniform float uNight; float h(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5);} float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);} void main(){ float r=length(p)+(n(w.xz*1.3)-.5)*.5+(n(w.xz*4.1)-.5)*.18, k=smoothstep(1.,.72,r)*a; if(k<.01) discard; vec3 v=normalize(cameraPosition-w); float f=pow(1.-clamp(v.y,0.,1.),4.); gl_FragColor=vec4(uFogCol*(.05+.5*f),k*(.52+.25*f)); }' });
    const o = this.o = new THREE.Mesh(q, m); o.frustumCulled = false; o.renderOrder = 4; o.name = 'wet'; g.R.scene.add(o);
  }
  add(x, y, z, s, k = 1) { const i = this.i; this.A.setXYZW(i, x, y, z, s); this.B.setXY(i, this.t.value, k); this.i = (i+1)%NW; this.n = Math.min(NW, this.n+1); this.q.instanceCount = this.n; this.A.needsUpdate = this.B.needsUpdate = true; }
  clear() { this.n = this.i = 0; this.q.instanceCount = 0; }
}
/** the jet itself: ribbons along the path of the water, worked out on the graphics card */
class Beam {
  constructor(g) {
    const P = [], I = []; for (let k = 0; k < 3; k++) for (let i = 0; i <= N; i++) { const o = P.length/3; P.push(i/N, -1, k, i/N, 1, k); if (i < N) I.push(o, o+1, o+3, o, o+3, o+2); } const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); q.setIndex(I); const u = this.u = { uO:{ value:new THREE.Vector3() }, uV:{ value:new THREE.Vector3() }, uA:{ value:new THREE.Vector4(1, 0, 0, 0) }, uTime:U.uTime, uFogCol:U.uFogCol };
    const m = new THREE.ShaderMaterial({ transparent:true, depthWrite:false, side:THREE.DoubleSide, uniforms:u, vertexShader:`uniform vec3 uO,uV; uniform vec4 uA; uniform float uTime; varying vec3 q; varying float vis; void main(){ float t=position.x*uA.x,k=position.z; vec3 p=uO+uV*t+vec3(0.,-${(G/2).toFixed(3)}*t*t,0.),d=normalize(uV+vec3(0.,-${G.toFixed(2)}*t,0.)); vec3 w=vec3(sin(t*7.-uTime*19.+k*2.1),cos(t*5.3-uTime*17.+k*1.3),sin(t*6.1-uTime*21.+k*4.))*.10*k*t/uA.x; p+=w; vec3 s=normalize(cross(d,cameraPosition-p)); float r=.045+(.10+.13*k)*pow(position.x,1.25)*(1.+.12*k)*2.6; q=vec3(t,position.y,k); vis=step(uA.z,t)*(1.-step(uA.y,t)); gl_Position=projectionMatrix*viewMatrix*vec4(p+s*position.y*r,1.); }`,
      fragmentShader:'varying vec3 q; varying float vis; uniform float uTime; uniform vec4 uA; uniform vec3 uFogCol; float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);} void main(){ if(vis<.5) discard; float t=q.x/uA.x,s=(q.x-uTime)*23.; float a=n(vec2(s*1.7,q.y*2.+q.z*7.))*.6+n(vec2(s*5.1,q.y*5.+q.z*3.))*.4; float e=1.-smoothstep(.25,1.,abs(q.y)+(a-.5)*.7*t); float o=e*mix(.95,.34,t)*mix(1.,.5+a,t)*(q.z<.5?1.:.55); vec3 c=mix(vec3(.80,.88,.94),vec3(.93,.96,1.),a)*(.34+uFogCol*1.5); if(o<.02) discard; gl_FragColor=vec4(c,o); }' });
    const o = this.o = new THREE.Mesh(q, m); o.frustumCulled = false; o.renderOrder = 29; o.visible = false; o.name = 'jet'; g.R.scene.add(o);
  }
}
export class Cannon {
  constructor(r) { this.r = r; this.g = r.g; this.car = null; this.on = false; this.t = 0; this.off = 9; this.T = 1; this.ix = this.iy = this.iz = 0; this.dx = 0; this.dz = 1; this.tk = 0; this.fell = 0; this.Q = { i:new Int32Array(256), d:new Float32Array(256) }; this.go = null; }
  /** takes a vehicle of the street side as its own */
  use(c) { this.car = c; if (c) { c.keep = true; c.aimYaw = 0; if (!c.view) { c.view = this.g.look.make(c.type); this.g.R.scene.add(c.view.obj); } } }
  clear() { this.fire(null); const c = this.car; if (c?.view && c !== this.g.player.car) { c.view.dispose(); c.view = null; } this.car = null; this.go = null; this.wet?.clear(); if (this.beam) this.beam.o.visible = false; this.off = 9; }
  /** opens the jet at a spot, null closes it; the aim wanders around the spot by itself */
  fire(at) { if (at) { this.at = at; if (!this.on) { this.on = true; this.t = 0; this.beam ||= new Beam(this.g); this.wet ||= new Wet(this.g); this.ax = at.x; this.az = at.z; } } else if (this.on) { this.on = false; this.off = 0; this.g.emit('jet', { id:'cannon', x:this.ix, y:this.iy, z:this.iz, on:false }); } }
  /** does the water come down within r metres of a point? */
  wets(x, z, r) { return this.on && this.t > this.T && dist2(this.ix, this.iz, x, z) < r*r; }
  /** muzzle in the world for the present turn of the turret */
  muzzle(c) { const v = c.v, yaw = c.yaw = v ? Math.atan2(v.fx, v.fz) : c.yaw, X = v?.ix ?? c.ix ?? c.x, Y = v?.iy ?? c.iy ?? c.y, Z = v?.iz ?? c.iz ?? c.z, a = c.aimYaw || 0, mz = PIV[2]+Math.cos(a)*(MUZ[2]-PIV[2]), mx = Math.sin(a)*(MUZ[2]-PIV[2]), s = Math.sin(yaw), k = Math.cos(yaw); this.mx = X+k*mx+s*mz; this.my = Y+MUZ[1]; this.mz = Z-s*mx+k*mz; }
  update(dt) {
    const c = this.car, g = this.g; if (!c || c.gone) return; if (this.wet) this.wet.t.value += dt; this.drive(dt); this.muzzle(c); const yaw = c.yaw, C = this.r.crowd, b = this.beam; let want = 0;
    if (this.on) { const w = g.time; this.ax = damp(this.ax, this.at.x+Math.sin(w*.55)*(this.at.r || 3), 2.2, dt); this.az = damp(this.az, this.at.z+Math.sin(w*.83+1)*(this.at.r || 3)*.8, 2.2, dt); want = wrap(Math.atan2(this.ax-c.x, this.az-c.z)-yaw); } c.aimYaw = (c.aimYaw || 0)+clamp(wrap(want-(c.aimYaw || 0)), -dt*.9, dt*.9); if (!b) return;
    // the turret points where it points; the distance is set by the angle of the barrel
    if (this.on) { const y = yaw+c.aimYaw, fx = Math.sin(y), fz = Math.cos(y), gy = C.level(this.ax, this.az); const d = clamp(Math.hypot(this.ax-this.mx, this.az-this.mz), 6, 44), h = gy+.4-this.my, q = V0**4-G*(G*d*d+2*h*V0*V0), a = Math.atan((V0*V0-Math.sqrt(Math.max(0, q)))/(G*d)), vh = V0*Math.cos(a); this.dx = fx; this.dz = fz; this.T = d/vh; b.u.uO.value.set(this.mx, this.my, this.mz); b.u.uV.value.set(fx*vh, V0*Math.sin(a), fz*vh); this.ix = this.mx+fx*d; this.iz = this.mz+fz*d; this.iy = gy; this.t += dt; b.u.uA.value.set(this.T, this.t, 0, 0); b.o.visible = true; } else if (b.o.visible) { this.off += dt; b.u.uA.value.z = this.off; b.u.uA.value.y = 99; if (this.off > this.T) b.o.visible = false; return; } else return;
    if (this.t < this.T) return; const P = g.particles, X = this.ix, Y = this.iy, Z = this.iz; if (rnd() < dt*26) P?.emit('water', X+(rnd()-.5)*.8, Y+.15, Z+(rnd()-.5)*.8, 2, [this.dx*3.2, 1.8+rnd()*1.6, this.dz*3.2], 2.2); if (rnd() < dt*9) P?.emit('mist', X, Y+.5, Z, 1, [this.dx*1.6, .5, this.dz*1.6], .8, { size:1.1 }); if (rnd() < dt*5) P?.emit('mist', this.mx+this.dx*(4+rnd()*9), this.my+.3, this.mz+this.dz*(4+rnd()*9), 1, [this.dx*4, -.4, this.dz*4], .4, { size:.7, o:.6 });
    if ((this.tk -= dt) > 0) return; this.tk = .1; this.hits(X, Y, Z); if ((this.k = (this.k || 0)+1)%2 === 0) g.emit('jet', { id:'cannon', x:X, y:Y, z:Z, on:true }); if (this.k%3 === 0) { const e = rnd()*2.4; this.wet.add(X+this.dx*e+(rnd()-.5)*1.6, C.level(X, Z), Z+this.dz*e+(rnd()-.5)*1.6, 1.3+rnd()*1.5, .75+rnd()*.25); }
  }
  /** those whom the water hits turn their backs, are pushed away or lose their footing */
  hits(X, Y, Z) {
    const g = this.g, C = this.r.crowd, W = C.flow, T = C.t, Q = this.Q, dx = this.dx, dz = this.dz, n = C.find(X+dx, Z+dz, 2.6, Q); let down = 0; this.fell -= .1; for (let i = 0; i < n; i++) { const a = Q.i[i], s = C.st[a]; if (s === OFF || C.camp[a] > 1) continue; C.busy[a] = 0; const px = C.px(a), pz = C.pz(a), ex = px-X, ez = pz-Z, d = Math.hypot(ex, ez); if (d < 1.3 && this.fell <= 0 && !down && rnd() < .10) { down = 1; this.fell = 2.2; const p = C.up[a] ? C.full.find(q => q.crowd === a) : C.raise(a); if (p) { C.leave(p); p.keep = false; g.people.down(p, [dx*3.4, 1.1, dz*3.4], [dz*1.6, 0, -dx*1.6]); } continue; }
      if (s === RUN && C.tm[a] > T+.6) continue; if (rnd() < .3 && C.role[a] < .5 && d > .8) { W.hold(a, 1.2+rnd(), px+dx, pz+dz, MV.wet+1); continue; } W.run(a, X, Z, 1.4+rnd()*2.2, dx+ex*.25+(rnd()-.5)*.5, dz+ez*.25+(rnd()-.5)*.5); }
    if (n && T > (this.w2 || 0)) { this.w2 = T+1.1; W.wave(X+dx*2, Z+dz*2, 7, .75); } const p = g.player, px = p.pos.x-X, pz = p.pos.z-Z, d = Math.hypot(px, pz); if (p.alive && !p.hero.rag && d < 3.4) { if (p.car) g.rig.kick(.04); else { g.rig.kick(.07); if (d < 1.5 && this.fell < 1.6 && rnd() < .16) { this.fell = 3; p.fall([dx*3.6, 1.2, dz*3.6], 0, [dz*1.5, 0, -dx*1.5]); } else { p.vx += dx*1.5; p.vz += dz*1.5; } } }
  }
  /** slowly along: this.go = { x, z, v } */
  drive(dt) {
    const c = this.car, v = c.v, o = this.go; if (!o) { if (v && !v.parked) { v.input.throttle = 0; v.input.brake = 1; } return; } const x = v ? v.x : c.x, z = v ? v.z : c.z, yaw = v ? Math.atan2(v.fx, v.fz) : c.yaw, dx = o.x-x, dz = o.z-z, d = Math.hypot(dx, dz), e = wrap(Math.atan2(dx, dz)-yaw), sp = d < 1 ? 0 : o.v;
    if (!v) { if (sp) { c.yaw = yaw+clamp(e, -dt*.5, dt*.5); c.x += Math.sin(c.yaw)*sp*dt; c.z += Math.cos(c.yaw)*sp*dt; if (c.x > 597 && c.z < -62) { c.y = this.r.crowd.level(c.x, c.z); c.nx = c.nz = 0; c.ny = 1; } else this.g.cars.ground(c); } return; }
    v.parked = false; v.engineOn = true; const I = v.input, err = sp-v.vlong; I.steer = clamp(e*1.6, -1, 1); I.throttle = sp ? clamp(err*.5, 0, .7) : 0; I.brake = !sp || err < -.4 ? clamp(sp ? -err*.6 : 1, 0, 1) : 0; I.hand = sp ? 0 : 1; v.body.wakeUp?.(); c.moved = true;
  }
}
