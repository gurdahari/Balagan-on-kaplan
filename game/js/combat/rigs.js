// The two ramps of a tow truck that fold down behind its deck; the bodies of tow truck and fire engine are outfits of the lorry (data/liveries.js, tools/vehicles/liveries.py).
import { THREE, std } from '../render/shared.js';
import { PropGeo } from '../actors/bodies.js';
const STEEL = [.60,.62,.64], DARK = [.07,.07,.08]; let MAT = null, GEO = null;
const solid = G => { const g = new THREE.BufferGeometry(), n = G.count, p = new Float32Array(n*3), q = new Float32Array(n*3), c = new Float32Array(n*3); for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) { p[i*3+j] = G.p[i*4+j]/1000; q[i*3+j] = G.n[i*4+j]/127; c[i*3+j] = Math.pow(G.c[i*4+j]/255, 2.2); } g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setIndex(G.i.slice()); g.computeBoundingSphere(); return g; };
/** a group to hang into the detailed view of the lorry; ramp(k): 0 = folded up, 1 = down */
export function ramps() {
  MAT ||= std({ vertexColors:true, roughness:.45 }); if (!GEO) { const G = new PropGeo(); for (const s of [1, -1]) { G.box(s*.62, 0, -1, .40, .05, 2, STEEL); for (let i = 0; i < 10; i++) G.box(s*.62, .032, -.12-i*.2, .38, .015, .03, DARK); } GEO = solid(G); }
  const g = new THREE.Group(), r = new THREE.Mesh(GEO, MAT); r.castShadow = true; r.position.set(0, 1.25, -4.76); g.add(r); g.ramp = k => { r.rotation.x = 1.57-k*k*(3-2*k)*2.25; }; g.ramp(0); g.free = () => g.removeFromParent(); return g;
}
