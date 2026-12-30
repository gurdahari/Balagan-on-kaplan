// Puddles: after rain they stand in the gutter at the crossings and here and there on the pavement; in the morning somebody has washed the floor of the shop on to the street.
// Always at the same places (hash of the way), only near the player. Who walks towards one jumps over it or goes round it (habits.js), a car that drives through one wets whoever stands beside it.
import { THREE } from '../render/shared.js';
import { damp, hash, dist2, smooth } from '../core/util.js';
const { sin, cos, atan2, abs, hypot, min, PI } = Math, NMAX = 26, FAR = 52, M4 = new THREE.Matrix4(), P = new THREE.Vector3(), S = new THREE.Vector3(), Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0);
/** a flat blot, about 1 m in radius, with a soft bulgy edge */
const blot = () => { const n = 30, V = [0,0,0], N = [0,1,0], C = [1,1,1,1], I = []; for (const [k, a] of [[.80,1],[1,0]]) for (let i = 0; i < n; i++) { const t = i/n*2*PI, r = k*(1+.13*sin(2*t+1)+.09*sin(3*t+4)+.06*sin(5*t)+.03*sin(9*t)); V.push(sin(t)*r, 0, cos(t)*r); N.push(0,1,0); C.push(1,1,1,a); } for (let i = 0; i < n; i++) { const j = (i+1)%n; I.push(0, 1+i, 1+j, 1+i, 1+n+i, 1+n+j, 1+i, 1+n+j, 1+j); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I); return g; };
export class Puddles {
  constructor(g) { this.g = g; this.L = []; this.T = 0; this.t = 0; this.a = 0; this.wash = 0; }
  make() { const m = this.m = new THREE.InstancedMesh(blot(), new THREE.MeshStandardMaterial({ color:0x0e1114, roughness:.05, metalness:0, vertexColors:true, transparent:true, opacity:0, depthWrite:false, envMapIntensity:1.5, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-2 }), NMAX); m.count = 0; m.frustumCulled = false; m.renderOrder = 2; m.castShadow = false; m.receiveShadow = true; this.g.R.scene.add(m); }
  update(dt) {
    const g = this.g, w = smooth(.22, .55, g.sky.wet), h = g.sky.hours, on = w > 0 || h > 7 && h < 10.5; this.T += dt; if (!on && !this.L.length) return; if ((this.t -= dt) <= 0) { this.t = 1.7; this.look(w > 0, on); }
    if (!this.L.length) return; const o = w > 0 ? .36+.40*w : .46; this.a = damp(this.a, o, .8, dt); if (this.m) this.m.material.opacity = this.a; this.cars();
  }
  /** which ones are near now */
  look(wet, on) {
    const g = this.g, p = g.player.pos, N = g.graph, L = this.L; for (let i = L.length-1; i >= 0; i--) if (!on || L[i].dry === wet && wet || dist2(L[i].x, L[i].z, p.x, p.z) > (FAR+8)**2) L.splice(i, 1); if (!on || g.player.indoors) { this.draw(); return; }
    const has = k => L.some(q => q.id === k); for (let i = -2; i < 3; i++) for (let j = -2; j < 3; j++) for (const n of N.pcell.get(N.key(p.x+i*32, p.z+j*32)) || []) { if (L.length >= NMAX) break; if (dist2(N.pn[n].x, N.pn[n].z, p.x, p.z) > FAR*FAR) continue;
      for (const e of N.pn[n].e) { const id = n*32768+e.to, r = hash(n*17+3, e.to); if (L.length >= NMAX || has(id)) continue;
        if (e.t) { if (!wet || r > .5) continue; const E = g.people.edge(n, e.to, e), k = this.kerb(E); if (!k) continue; const b = .34+hash(n, 7)*.12; L.push({ id, x:k[0]+E.dx*(b+.04), z:k[1]+E.dz*(b+.04), y:k[2], a:atan2(E.dx, E.dz), rx:.7+hash(n, 9)*.7, rz:b, E, gutter:1 }); }
        else if (e.to > n && (wet ? r < .16 : r < .022)) { const E = g.people.edge(n, e.to, e); if (E.len < 8) continue; const s = E.len*(.3+hash(n, 11)*.4), o = (hash(n, 5)-.5)*1.1, x = E.x+E.dx*s+E.nx*o, z = E.z+E.dz*s+E.nz*o, y = g.phys.floor(x, z, g.city.T(x, z)+1, 2.4); if (y === null || abs(y-g.city.T(x, z)-.14) > .12) continue; const f = [0, 1, 2, 3].every(q => { const v = g.phys.floor(x+sin(q*PI/2)*.5, z+cos(q*PI/2)*.5, y+.6, 1.2); return v !== null && abs(v-y) < .03; }); if (f) L.push({ id, x, z, y, a:atan2(E.dx, E.dz), rx:.45+hash(n, 9)*.5, rz:.36+hash(n, 7)*.16, E, dry:!wet }); } } }
    this.draw();
  }
  /** where the way over the road leaves the pavement: [x, z, height of the road] */
  kerb(E) { const g = this.g; let y = g.phys.floor(E.x, E.z, g.city.T(E.x, E.z)+1, 2.4); if (y === null) return null; for (let d = .1; d < min(4, E.len/2); d += .1) { const x = E.x+E.dx*d, z = E.z+E.dz*d, f = g.phys.floor(x, z, y+.5, 1.4); if (f === null) return null; if (y-f > .07) return y-f < .22 ? [x, z, f] : null; y = f; } return null; }
  draw() { if (!this.m) { if (!this.L.length) return; this.make(); } const m = this.m; this.L.forEach((q, i) => m.setMatrixAt(i, M4.compose(P.set(q.x, q.y+.012, q.z), Q.setFromAxisAngle(UP, q.a), S.set(q.rx, 1, q.rz)))); m.count = this.L.length; m.instanceMatrix.needsUpdate = true; }
  /** the one in the way of somebody who walks along E, nearer than r: [it, metres to its near edge, metres to the side] */
  ahead(p, E, r = 2.2) { for (const q of this.L) { const dx = q.x-p.x, dz = q.z-p.z, f = dx*E.dx+dz*E.dz; if (f < .5 || f > r+1) continue; const o = dx*E.nx+dz*E.nz; if (abs(o) > q.rx+.1) continue; const e = f-q.rz; if (e < r && e > .15) return [q, e, o]; } return null; }
  cars() {
    const g = this.g; for (const q of this.L) { if (!q.gutter || (q.sT || 0) > this.T) continue; for (const c of g.cars.active) { const v = c.v; if (!v || abs(v.speed) < 5) continue; const dx = q.x-c.x, dz = q.z-c.z, f = dx*v.fx+dz*v.fz, o = dx*v.fz-dz*v.fx; if (abs(f) > 1.9 || abs(o) > 1.15) continue; q.sT = this.T+2.5; this.splash(q, c); break; } }
  }
  splash(q, c) {
    const g = this.g, k = min(1, abs(c.v.speed)/14); g.sound.event?.('water.splash', { x:q.x, y:q.y, z:q.z, k }); for (let i = 0; i < 3; i++) g.particles?.emit('mist', q.x+(Math.random()-.5)*q.rx, q.y+.2, q.z+(Math.random()-.5)*.5, 4, [-q.E.dx*1.8, 1.6+k, -q.E.dz*1.8], .5, { size:.35, o:.5 });
    let w = null; for (const p of g.people.near) { if (p.rag || !p.alive || !/^(walk|stand|watch|chat|post)$/.test(p.state) || hypot(p.x-q.x, p.z-q.z) > 1.6+k) continue; if (!p.brain && !p.co) { p.act(Math.random() < .5 ? 'wipe_face' : 'g_what', { once:true, next:'loco', fade:.12 }); p.lookAt(c.x, 1, c.z, 3); } if (!w) { w = p; p.bark('splash', 1); } p.mood = .9; } g.emit('event', { kind:'splash', x:q.x, z:q.z, k:.2+.3*k, r:12, who:null, to:w, what:'puddle', tags:'funny car' });
  }
}
