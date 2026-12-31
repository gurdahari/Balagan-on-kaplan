// Many copies of the same thing (lamps, benches, tables...) with distance levels, standing where they are put. All kinds together are drawn by one swarm
// (render/swarm.js): one call per material and pass, only what the camera or the sun map can see.
import { THREE } from '../render/shared.js';
import { Swarm } from '../render/swarm.js';
const M = new THREE.Matrix4(), Qn = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3(), Yv = new THREE.Vector3(0, 1, 0), CELL = 64;
/** how broad the shadow of a geometry is: mean area seen from any side through its longest side */
function wide(g) { const p = g.attributes.position.array, I = g.index.array; let a = 0; for (let i = 0; i < I.length; i += 3) { const u = I[i]*3, v = I[i+1]*3, w = I[i+2]*3, x = p[v]-p[u], y = p[v+1]-p[u+1], z = p[v+2]-p[u+2], q = p[w]-p[u], r = p[w+1]-p[u+1], s = p[w+2]-p[u+2]; a += Math.hypot(y*s-z*r, z*q-x*s, x*r-y*q); } g.computeBoundingBox(); const b = g.boundingBox; return a/8/Math.max(b.max.x-b.min.x, b.max.y-b.min.y, b.max.z-b.min.z, .01); }
export class Fields {
  constructor(scene) { this.scene = scene; this.kinds = []; this.reach = 1; this.group = new THREE.Group(); this.group.name = 'fields'; scene.add(this.group); this.sw = new Swarm(this.group, 'field', { tx:4, cap:24000, at:{ aI:['vec4', 3] }, scale:(R, cam) => Math.max(.5, R.q.detail)*this.reach*Math.max(1, 55/cam.fov) }); }
  /** items: [{x,y,z,yaw|q,s,sx?,sy?,sz?,v?,c?}] ; levels: [{far, parts:[{geo,mat,cast,recv,depth,order}]}] nearest first ; rad, top: size for culling.
   *  Several calls with the same list of levels share the shapes; without levels nothing is drawn here (plants.js). drop(K) takes the copies away again */
  add(name, items, levels, o = {}) {
    const n = items.length, W = this.sw, K = { name, n, x:new Float32Array(n), y:new Float32Array(n), z:new Float32Array(n), hide:new Uint8Array(n), rad:o.rad ?? 3, top:o.top ?? 3, items, levels:levels.rec || (levels.rec = []), far:0, cells:new Map(), s0:-1, gone:false };
    for (const L of levels) { K.far = Math.max(K.far, L.far); if (K.levels.length < levels.length) K.levels.push({ far:L.far, meshes:L.parts.map(p => ({ geometry:p.geo, material:p.mat, castShadow:p.cast ?? true, customDepthMaterial:p.depth })) }); }
    if (levels.length) { K.q = levels.kind ??= W.kind(Math.hypot(K.rad, K.top/2), K.top/2, levels.map(L => ({ far:L.far, cast:L.parts.some(p => p.cast ?? true), wide:Math.max(...L.parts.map(p => wide(p.geo))), parts:L.parts.map(p => { const y = W.layer(p.mat, { depth:p.depth, recv:p.recv, order:p.order, name:'field' }); return [y, ...y.push(p.geo), 0, (p.cast ?? true) ? 1 : 0]; }) }))); K.s0 = n ? W.room(n) : 0; }
    items.forEach((t, i) => {
      K.x[i] = t.x; K.y[i] = t.y; K.z[i] = t.z; const k = Math.floor(t.x/CELL)*4096+Math.floor(t.z/CELL); (K.cells.get(k) || K.cells.set(k, []).get(k)).push(i); if (K.s0 < 0) return; const s = t.s ?? 1; if (t.q) Qn.copy(t.q); else Qn.setFromAxisAngle(Yv, t.yaw || 0); const e = M.compose(P.set(t.x, t.y, t.z), Qn, S.set(s*(t.sx ?? 1), s*(t.sy ?? 1), s*(t.sz ?? 1))).elements, c = t.c, a = W.add(K.q, t.x, t.y, t.z, K.s0+i), D = W.D, d = a*16;
      for (let r = 0; r < 3; r++) for (let q = 0; q < 4; q++) D[d+r*4+q] = e[q*4+r]; D[d+12] = c ? c[0] : 1; D[d+13] = c ? c[1] : 1; D[d+14] = c ? c[2] : 1; D[d+15] = t.v ?? 0; W.touch(a);
    });
    this.kinds.push(K); return K;
  }
  drop(K) { if (K.gone) return; K.gone = true; const i = this.kinds.indexOf(K); if (i >= 0) this.kinds.splice(i, 1); if (K.s0 >= 0 && K.n) this.sw.free(K.s0, K.n); this.rev = (this.rev || 0)+1; }
  hide(K, i, on = 1) { if (K.gone) return; K.hide[i] = on; if (K.s0 >= 0) this.sw.ON[K.s0+i] = on ? 0 : 1; this.rev = (this.rev || 0)+1; }
  near(K, x, z, r, f) { const a0 = Math.floor((x-r)/CELL), a1 = Math.floor((x+r)/CELL), b0 = Math.floor((z-r)/CELL), b1 = Math.floor((z+r)/CELL); for (let a = a0; a <= a1; a++) for (let b = b0; b <= b1; b++) { const c = K.cells.get(a*4096+b); if (c) for (const i of c) if (!K.hide[i] && (K.x[i]-x)**2+(K.z[i]-z)**2 < r*r) f(i); } }
  update() { this.sw.update(); }
}
