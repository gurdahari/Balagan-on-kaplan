// Signs in the world that lead the player: glowing rings on the ground, bouncing arrows above people and cars, gates of a race.
import { THREE } from '../render/shared.js';
import { clamp } from '../core/util.js';
export const COL = { goal:[1,.66,.10], friend:[.22,.60,1], foe:[1,.16,.10], job:[.30,.88,.42], next:[1,.92,.62], mark:[.78,.40,1] };
const VS = 'varying vec2 q; varying float d; varying vec3 n; void main(){ q=uv; n=normalize(normalMatrix*normal); vec4 p=modelViewMatrix*vec4(position,1.); d=-p.z; gl_Position=projectionMatrix*p; }';
const ring = 'uniform vec3 c; uniform float t,a; varying vec2 q; varying float d; void main(){ float h=1.-q.y,w=.6+.4*sin(q.x*37.7+t*2.4),k=h*h*(.30+.20*w)+smoothstep(.055,.0,q.y)*.85; gl_FragColor=vec4(c*(1.1+1.6*k),k*a*smoothstep(.6,2.2,d)); }';
const solid = 'uniform vec3 c; uniform float a; varying float d; varying vec3 n; void main(){ float k=.62+.5*n.y+.25*n.z; gl_FragColor=vec4(c*k*1.5,a*smoothstep(.5,1.6,d)); }';
export class Marks {
  constructor(g) {
    this.g = g; this.L = new Map(); this.free = { ring:[], arrow:[] }; this.t = 0; this.root = new THREE.Group(); this.root.name = 'marks'; g.R.scene.add(this.root); const r = new THREE.CylinderGeometry(1, 1, 1, 48, 1, true); r.translate(0, .5, 0); const a = new THREE.ConeGeometry(.30, .46, 4); a.rotateX(Math.PI); a.rotateY(Math.PI/4); this.G = { ring:r, arrow:a };
  }
  make(shape) { const m = new THREE.ShaderMaterial({ transparent:true, depthWrite:false, side:shape === 'ring' ? THREE.DoubleSide : THREE.FrontSide, uniforms:{ c:{ value:new THREE.Color() }, t:{ value:0 }, a:{ value:1 } }, vertexShader:VS, fragmentShader:shape === 'ring' ? ring : solid }), o = new THREE.Mesh(this.G[shape], m); o.renderOrder = 28; o.frustumCulled = true; this.root.add(o); return o; }
  /** o: { shape:'ring'|'arrow', x, y, z, r, h, col } - the same key replaces the old sign */
  set(key, o) { let q = this.L.get(key); if (q && q.shape !== o.shape) { this.clear(key); q = null; } if (!q) { q = { shape:o.shape, o:this.free[o.shape].pop() || this.make(o.shape), k:0 }; q.o.visible = true; this.L.set(key, q); } q.x = o.x; q.z = o.z; q.y = o.y; q.r = o.r || 1.4; q.h = o.h || 1.5; q.u = q.o.material.uniforms; const c = o.col || COL.goal; q.u.c.value.setRGB(c[0], c[1], c[2]); q.on = true; return q; }
  clear(key) { const q = this.L.get(key); if (!q) return; q.o.visible = false; this.free[q.shape].push(q.o); this.L.delete(key); }
  /** remove every sign whose name starts with p */
  wipe(p = '') { for (const k of [...this.L.keys()]) if (k.startsWith(p)) this.clear(k); }
  update(dt) {
    this.t += dt; const c = this.g.R.cam.position, C = this.g.city, P = this.g.phys; for (const q of this.L.values()) { const o = q.o, d = Math.hypot(q.x-c.x, q.z-c.z); q.k = Math.min(1, q.k+dt*3); q.u.t.value = this.t; if (q.shape === 'ring') { if (q.y === undefined && (q.gy === undefined || q.gx !== q.x || d < 70 && !q.fine)) { q.gx = q.x; q.fine = d < 70; q.gy = (q.fine ? P.floor(q.x, q.z, C.T(q.x, q.z)+2.2, 5) : null) ?? C.T(q.x, q.z)+.1; } o.position.set(q.x, (q.y ?? q.gy)-.02, q.z); const r = q.r*(1+.03*Math.sin(this.t*3)); o.scale.set(r, q.h*q.k*(1+clamp((d-30)/60, 0, 2.5)), r); q.u.a.value = q.k*clamp(1.4-d/420, .25, 1); }
      else { const s = clamp(d/13, .8, 4); o.position.set(q.x, q.y+.36*s+Math.abs(Math.sin(this.t*2.6))*.16*s, q.z); o.scale.setScalar(s*q.k); o.rotation.y = this.t*1.6; q.u.a.value = .95; } o.updateMatrix(); }
  }
}
