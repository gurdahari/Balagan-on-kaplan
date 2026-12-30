// Traffic lights at the real signal junctions. Israeli sequence: red, red+amber, green, flashing green, amber.
import { THREE, U, Geo, std } from '../render/shared.js';
import { worldMaterial } from './ground.js';
import { dist2 } from '../core/util.js';
const PL = 9, ME = 26, DK = [.10,.11,.11], GR = [.50,.52,.53];
function head(g, x, y, z, s = 1) { g.box(x, y, z, .30*s, .94*s, .20*s, DK, PL); g.box(x, y-.05, z-.11*s, .48*s, 1.06*s, .02, DK, PL); for (let i = 0; i < 3; i++) { const Y = y+(.15+i*.31)*s, r = .125*s; for (let k = 0; k < 9; k++) { const a = -.35+k/9*3.85, b = -.35+(k+1)/9*3.85, c = [x+Math.cos(a)*r, Y+Math.sin(a)*r], d = [x+Math.cos(b)*r, Y+Math.sin(b)*r]; g.quad([c[0],c[1],z+.10*s],[d[0],d[1],z+.10*s],[d[0],d[1],z+.27*s],[c[0],c[1],z+.27*s],DK,PL); } } }
export class Signals {
  constructor(g) {
    this.g = g; this.lamps = [];
    const mk = big => { const a = new Geo(); a.cyl(0, 0, 0, big ? .11 : .06, big ? .085 : .055, big ? 6.3 : 3.45, 9, GR, ME); a.box(0, 0, 0, .34, .05, .34, GR, ME); head(a, 0, 2.62, .12); if (big) { a.bar([0,6.15,0],[4.1,6.35,0],.05,GR,ME,7); head(a, 3.6, 5.52, .12, 1.15); a.bar([3.6,6.33,0],[3.6,6.4,.05],.04,GR,ME,5); } return a.build(); }; const mat = worldMaterial(g.tex, { inst:1, key:'prop' });
    this.kinds = [0, 1].map(big => [{ far:330, parts:[{ geo:mk(big), mat, cast:true }] }]);
    // the lit lamps: discs whose colour follows the controller
    const c = new THREE.CircleGeometry(.108, 12), M = this.mat = new THREE.ShaderMaterial({ uniforms:{ uNight:U.uNight }, vertexShader:`attribute vec3 aC; varying vec3 vC; varying vec2 vU; void main(){ vC=aC; vU=uv; gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.); }`, fragmentShader:`uniform float uNight; varying vec3 vC; varying vec2 vU; void main(){ float r=length(vU-.5)*2.; vec2 d=fract(vU*9.)-.5; float led=smoothstep(.55,.15,length(d))*.55+.45; gl_FragColor=vec4(vC*mix(led,1.,.3)*(1.-.35*r*r)*(3.6-1.2*uNight),1.); }` });
    this.cap = 360; this.im = new THREE.InstancedMesh(c, M, this.cap*3); this.col = new THREE.InstancedBufferAttribute(new Float32Array(this.cap*9), 3); this.im.geometry.setAttribute('aC', this.col); this.im.frustumCulled = false; this.im.count = 0; g.R.scene.add(this.im); this.near = []; this.px = 1e9;
  }
  /** the posts of a quarter; where they stand is worked out by tools/map/quarters.py: at the kerb beside the stop line */
  load(q) {
    const g = this.g, sg = q.buf.sg || [], L = [[], []], own = { K:[], E:[], lamps:[] }; for (let i = 0; i < sg.length; i += 6) { const x = sg[i], z = -sg[i+1], big = sg[i+4], l = g.graph.links[sg[i+5]], it = { x, y:g.city.T(x, z)+sg[i+2]+.14, z, yaw:sg[i+3] }, c = Math.cos(it.yaw), n = Math.sin(it.yaw), lamp = (px, py, pz, k) => own.lamps.push({ x:x+px*c+pz*n, y:it.y+py, z:z-px*n+pz*c, yaw:it.yaw, l, k }); L[big].push(it); lamp(0, 2.62, .12, 1); if (big) lamp(3.6, 5.52, .12, 1.15); }
    L.forEach((it, big) => { if (!it.length) return; const F = g.fields.add(big ? 'sigmast' : 'siglight', it, this.kinds[big], { rad:big ? 5 : 2, top:big ? 6 : 3 }); own.K.push(F); it.forEach((t, i) => own.E.push(g.phys.prop('cyl', [t.x, t.y+1.7, t.z, big ? .12 : .07, 1.7], 0, { K:F, i, brk:big ? null : 'siglight' }))); });
    this.lamps.push(...own.lamps); this.px = 1e9; return own;
  }
  free(own) { const g = this.g, S = new Set(own.lamps); for (const K of own.K) g.fields.drop(K); g.phys.forget(own.E); this.lamps = this.lamps.filter(q => !S.has(q)); this.px = 1e9; }
  update(dt, force) {
    const p = this.g.R.cam.position; if (force || Math.hypot(p.x-this.px, p.z-this.pz) > 12) { this.px = p.x; this.pz = p.z; this.near = this.lamps.filter(q => dist2(q.x, q.z, p.x, p.z) < 260*260).slice(0, this.cap); const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0,1,0), S = new THREE.Vector3(), P = new THREE.Vector3(); let i = 0; for (const q of this.near) for (let k = 0; k < 3; k++) { Q.setFromAxisAngle(Y, q.yaw); M.compose(P.set(q.x+Math.sin(q.yaw)*.112*q.k, q.y+(.15+k*.31)*q.k, q.z+Math.cos(q.yaw)*.112*q.k), Q, S.set(q.k, q.k, q.k)); this.im.setMatrixAt(i++, M); } this.im.count = i; this.im.instanceMatrix.needsUpdate = true; }
    const A = this.col.array, G = this.g.graph; let i = 0; for (const q of this.near) { const s = G.signal(q.l), on = [s === 0 || s === 3 && Math.floor(G.time*2)%2 === 0, s === 1 || s === 4, s === 2 || s === 4]; const C = [[.05,.95,.42],[1,.58,.06],[1,.07,.035]]; for (let k = 0; k < 3; k++) { const f = on[k] ? 1 : .012; A[i++] = C[k][0]*f; A[i++] = C[k][1]*f; A[i++] = C[k][2]*f; } } this.col.needsUpdate = true;
  }
}
