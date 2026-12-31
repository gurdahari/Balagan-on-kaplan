// Signs in the world that lead the player: glowing rings on the ground, bouncing arrows above people and cars, gates of a race, chevrons on the road along the way (Trail).
import { THREE } from '../render/shared.js';
import { clamp } from '../core/util.js';
export const COL = { goal:[1,.66,.10], friend:[.22,.60,1], foe:[1,.16,.10], job:[.30,.88,.42], next:[1,.92,.62], mark:[.78,.40,1], home:[.35,.82,.71] };
const VS = 'varying vec2 q; varying float d; varying vec3 n; void main(){ q=uv; n=normalize(normalMatrix*normal); vec4 p=modelViewMatrix*vec4(position,1.); d=-p.z; gl_Position=projectionMatrix*p; }';
const ring = 'uniform vec3 c; uniform float t,a; varying vec2 q; varying float d; void main(){ float h=1.-q.y,w=.6+.4*sin(q.x*37.7+t*2.4),k=h*h*(.30+.20*w)+smoothstep(.055,.0,q.y)*.85; gl_FragColor=vec4(c*(1.1+1.6*k),k*a*smoothstep(.6,2.2,d)); }';
const solid = 'uniform vec3 c; uniform float a; varying float d; varying vec3 n; void main(){ float k=.62+.5*n.y+.25*n.z; gl_FragColor=vec4(c*k*1.5,a*smoothstep(.5,1.6,d)); }';
export class Marks {
  constructor(g) {
    this.g = g; this.L = new Map(); this.free = { ring:[], arrow:[], box:[] }; this.t = 0; this.root = new THREE.Group(); this.root.name = 'marks'; g.R.scene.add(this.root); const r = new THREE.CylinderGeometry(1, 1, 1, 48, 1, true); r.translate(0, .5, 0); const a = new THREE.ConeGeometry(.30, .46, 4); a.rotateX(Math.PI); a.rotateY(Math.PI/4); const b = new THREE.CylinderGeometry(Math.SQRT1_2, Math.SQRT1_2, 1, 4, 1, true); b.rotateY(Math.PI/4); b.translate(0, .5, 0); this.G = { ring:r, arrow:a, box:b };
  }
  make(shape) { const m = new THREE.ShaderMaterial({ transparent:true, depthWrite:false, side:shape !== 'arrow' ? THREE.DoubleSide : THREE.FrontSide, uniforms:{ c:{ value:new THREE.Color() }, t:{ value:0 }, a:{ value:1 } }, vertexShader:VS, fragmentShader:shape !== 'arrow' ? ring : solid }), o = new THREE.Mesh(this.G[shape], m); o.renderOrder = 28; o.frustumCulled = true; this.root.add(o); return o; }
  /** o: { shape:'ring'|'arrow'|'box', x, y, z, r, h, col; box: w, l, yaw } - the same key replaces the old sign */
  set(key, o) { let q = this.L.get(key); if (q && q.shape !== o.shape) { this.clear(key); q = null; } if (!q) { q = { shape:o.shape, o:this.free[o.shape].pop() || this.make(o.shape), k:0 }; q.o.visible = true; this.L.set(key, q); } q.x = o.x; q.z = o.z; q.y = o.y; q.r = o.r || 1.4; q.w = o.w; q.l = o.l; q.yaw = o.yaw; q.h = o.h || 1.5; q.u = q.o.material.uniforms; const c = o.col || COL.goal; q.u.c.value.setRGB(c[0], c[1], c[2]); q.on = true; return q; }
  clear(key) { const q = this.L.get(key); if (!q) return; q.o.visible = false; this.free[q.shape].push(q.o); this.L.delete(key); }
  /** remove every sign whose name starts with p */
  wipe(p = '') { for (const k of [...this.L.keys()]) if (k.startsWith(p)) this.clear(k); }
  update(dt) {
    this.t += dt; const c = this.g.R.cam.position, C = this.g.city, P = this.g.phys; for (const q of this.L.values()) { const o = q.o, d = Math.hypot(q.x-c.x, q.z-c.z); q.k = Math.min(1, q.k+dt*3); q.u.t.value = this.t; if (q.shape !== 'arrow') { if (q.y === undefined && (q.gy === undefined || q.gx !== q.x || d < 70 && !q.fine)) { q.gx = q.x; q.fine = d < 70; q.gy = (q.fine ? P.floor(q.x, q.z, C.T(q.x, q.z)+2.2, 5) : null) ?? C.T(q.x, q.z)+.1; } o.position.set(q.x, (q.y ?? q.gy)-.02, q.z); const r = q.r*(1+.03*Math.sin(this.t*3)); if (q.shape === 'box') { o.scale.set(q.w, q.h*q.k, q.l); o.rotation.y = q.yaw; } else o.scale.set(r, q.h*q.k*(1+clamp((d-30)/60, 0, 2.5)), r); q.u.a.value = q.k*clamp(1.4-d/420, .25, 1); }
      else { const s = clamp(d/13, .8, 4); o.position.set(q.x, q.y+.36*s+Math.abs(Math.sin(this.t*2.6))*.16*s, q.z); o.scale.setScalar(s*q.k); o.rotation.y = this.t*1.6; q.u.a.value = .95; } o.updateMatrix(); }
  }
}
const TV = 'attribute vec2 k; uniform float t,a; varying float b; varying float d; void main(){ b=a*k.x*(.55+.75*pow(.5+.5*sin(t*5.2+k.y*.42),3.)); vec4 p=modelViewMatrix*instanceMatrix*vec4(position,1.); d=-p.z; gl_Position=projectionMatrix*p; }';
const TF = 'uniform vec3 c; varying float b; varying float d; void main(){ gl_FragColor=vec4(c*(.9+.7*b),min(1.,b)*.92*smoothstep(1.2,3.5,d)); }', N = 15;
/** chevrons on the road along g.route, from the player some fifty metres ahead. They are shown while they are needed: all the time for somebody who has not finished a mission yet, else when the goal is new, when somebody goes the wrong way or has not moved for a while */
export class Trail {
  constructor(g) {
    this.g = g; this.t = 0; this.on = 0; this.until = 0; this.best = 1e9; this.idle = 0; this.C = Array.from({ length:N }, () => ({ k:-1, x:1e9, y:0, z:0, a:0, r:0 })); const w = 1.05, l = 1.5, b = -.5, h = 1.35, G = new THREE.BufferGeometry(), v = [-w,0,b, 0,0,l, 0,0,l-h, -w,0,b-h, w,0,b, w,0,b-h]; /* long like the arrows that are painted on roads: seen from a low camera they look right */ G.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); G.setIndex([0,1,2, 0,2,3, 4,2,1, 4,5,2]); this.K = new THREE.InstancedBufferAttribute(new Float32Array(N*2), 2); G.setAttribute('k', this.K);
    this.m = new THREE.ShaderMaterial({ transparent:true, depthWrite:false, side:THREE.DoubleSide, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-4, uniforms:{ c:{ value:new THREE.Color(1,.62,.08) }, t:{ value:0 }, a:{ value:0 } }, vertexShader:TV, fragmentShader:TF }); const o = this.o = new THREE.InstancedMesh(G, this.m, N); o.frustumCulled = false; o.renderOrder = 27; o.visible = false; o.name = 'trail'; g.R.scene.add(o); this.M = new THREE.Matrix4();
  }
  /** show it for s seconds */
  show(s = 9) { this.until = Math.max(this.until, this.t+s); }
  /** all = always (somebody new), off = never now (a scene, a phone in front of the picture) */
  update(dt, all, off) {
    this.t += dt; const g = this.g, R = g.route, pts = R?.pts, P = g.player, p = P.pos, car = P.car?.v; this.m.uniforms.t.value = this.t; let L = 0, s0 = 0, bd = 1e9;
    if (pts?.length > 1 && !off) { for (let i = 1; i < pts.length; i++) { const a = pts[i-1], b = pts[i], dx = b[0]-a[0], dz = b[2]-a[2], l = Math.hypot(dx, dz), u = l ? clamp(((p.x-a[0])*dx+(p.z-a[2])*dz)/(l*l), 0, 1) : 0, d = Math.hypot(a[0]+dx*u-p.x, a[2]+dz*u-p.z)+L*.02; if (d < bd) { bd = d; s0 = L+l*u; } L += l; } }
    const left = L-s0, e = pts?.at(-1); if (e && (this.ex === undefined || Math.hypot(e[0]-this.ex, e[2]-this.ez) > 12)) { this.ex = e[0]; this.ez = e[2]; this.best = left; this.show(9); } else if (!e) this.ex = undefined; if (left < this.best) this.best = left; else if (left > this.best+22) { this.best = left-14; this.show(6); } const v = car ? car.speed : P.speed || 0; this.idle = e && v < .8 && left > 15 ? this.idle+dt : 0; if (this.idle > 6) this.show(4);
    const want = L > 0 && left > 5 && bd < 45 && (all || this.t < this.until); this.on = clamp(this.on+(want ? dt*2.2 : -dt*1.6), 0, 1); this.m.uniforms.a.value = this.on; this.o.visible = this.on > 0; if (!this.on || !L) return; if (R.col !== this.col) { this.col = R.col; this.m.uniforms.c.value.set(R.col || '#ffb52e'); }
    const D = car ? 5.2 : 2.1, front = car ? 5.5+v*.2 : 1.9, k0 = Math.floor((left-front)/D), S = car ? 1 : .42, T = g.city, soft = Math.min(1, dt*5); let dirty = false, seg = 1, at = 0, l1 = 0;
    for (let i = 0; i < N; i++) {
      const k = k0-i, c = this.C[((k%N)+N)%N], n = ((k%N)+N)%N; if (k < 1) { if (c.k !== -1) { c.k = -1; } this.K.setXY(n, 0, 0); continue; }
      const s = L-k*D; while (seg < pts.length && at+(l1 = Math.hypot(pts[seg][0]-pts[seg-1][0], pts[seg][2]-pts[seg-1][2])) < s) { at += l1; seg++; } const a = pts[Math.min(seg, pts.length-1)-1], b = pts[Math.min(seg, pts.length-1)], u = clamp((s-at)/(l1 || 1), 0, 1); let x = a[0]+(b[0]-a[0])*u, z = a[2]+(b[2]-a[2])*u;
      if (c.k !== k || Math.abs(c.x-x)+Math.abs(c.z-z) > .12) { const same = c.k === k && Math.abs(c.x-x)+Math.abs(c.z-z) < 6, u = same ? soft : 1, X0 = same ? c.x+(x-c.x)*u : x, Z0 = same ? c.z+(z-c.z)*u : z; { x = X0; z = Z0; } const dx = (b[0]-a[0])/(l1 || 1), dz = (b[2]-a[2])/(l1 || 1), y0 = a[1] || b[1] || T.T(x, z), H = (X, Z) => { const q = Math.max(y0, Math.abs(y0-T.T(X, Z)) < 2.5 ? T.T(X, Z) : y0); return g.phys.floor(X, Z, q+1.6, 4) ?? q; }, y1 = H(x-dx*.8, z-dz*.8), y2 = H(x+dx*.8, z+dz*.8), fy = clamp((y2-y1)/1.6, -.5, .5), f = 1/Math.hypot(1, fy); if (c.k !== k) c.a = 0; c.k = k; c.x = x; c.z = z; const X = dx*f, Y = fy*f, Z = dz*f, e = this.M.elements; /* columns: side, up, forward */ e[0] = Z/Math.hypot(X, Z)*S; e[1] = 0; e[2] = -X/Math.hypot(X, Z)*S; e[4] = -Y*X; e[5] = Math.hypot(X, Z); e[6] = -Y*Z; e[8] = X*S; e[9] = Y*S; e[10] = Z*S; e[12] = x; e[13] = Math.max(y1, y2, (y1+y2)/2)*.5+(y1+y2)*.25+.10; e[14] = z; this.o.setMatrixAt(n, this.M); dirty = true; }
      const far = (left-front)-k*D; c.a = Math.min(1, c.a+dt*3); this.K.setXY(n, c.a*clamp((k-.4)/1.5, 0, 1)*clamp(1.15-far/(N*D), 0, 1)*clamp(far/2+.4, 0, 1), k*D);
    }
    this.K.needsUpdate = true; if (dirty) this.o.instanceMatrix.needsUpdate = true;
  }
}
