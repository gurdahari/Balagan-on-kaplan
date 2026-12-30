// A stairwell for houses that have no inside of their own: the same kind as in the hero's house (world/flat.js), with other names on the doors.
// Built under a black screen when somebody comes in, high above the town so that nothing stands in its way, and taken down when he leaves.
import { THREE, U } from '../render/shared.js';
import { Home } from '../world/home.js';
import * as F from '../world/flat.js';
import { into } from '../world/rooms/plan.js';
import { SIGNS, floors } from '../../data/home.js';
const UP = 160, M = F.M;
export class Well {
  /** D: the door in the street { x, z, nx, nz }; o: { doors: 8 names like SIGNS.doors (two per floor from the first on), stairs, board, dark: the light does not work } */
  constructor(g, D, o = {}) {
    this.g = g; this.D = D; const y = g.city.T(D.x, D.z)+UP, H = this.H = Object.create(Home.prototype), l = Math.hypot(D.nx, D.nz) || 1, nx = D.nx/l, nz = D.nz/l;
    Object.assign(H, { g, p:{ x:D.x, y, z:D.z, c:nz, s:nx, yaw:Math.atan2(nx, nz) }, Y:floors(3.3, 3.0), fy:1e6, C:{}, doors:{}, cols:[], stats:{ ms:0, tris:0 }, lit:{ stairs:0 }, lamp:{ stairs:o.dark ? 0 : 1 }, at:{ guests:[] }, mine:0, up:0, job:null, group:new THREE.Group() }); H.group.name = 'well'; g.R.scene.add(H.group); this.Y = H.Y; this.p = H.p;
    // both stairwells share the tools of flat.js: whatever the hero's house is building at this moment is finished first
    const own = g.home; if (own?.job) { let r; do r = own.job.next(); while (!r.done); own.job = null; F.drop(); }
    const S = { ...SIGNS }; if (o.doors) SIGNS.doors = o.doors; if (o.board) SIGNS.board = o.board; if (o.stairs) SIGNS.stairs = o.stairs; try { const it = H.build(false); let r; do r = it.next(); while (!r.done); } finally { Object.assign(SIGNS, S); F.drop(); }
    this.C = H.C.stairs; for (const o of this.C.L) o.visible = true;
    // the way out: the closed door with the daylight behind it, and something solid in the opening
    { const m = F.cell({ w:3, h:16, d:6 }, 1, 908); F.gate(m); const d = this.leaf = new THREE.Mesh(F.sunny(m.g), F.plainMat()), c = H.pt(.765, .16, -.925); d.position.set(...c); d.rotation.y = H.p.yaw; d.updateMatrixWorld(true); H.group.add(d); F.drop(); const q = this.day = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 3), new THREE.MeshBasicMaterial({ color:'#cfd6d8', side:THREE.DoubleSide, fog:false, toneMapped:false })), e = H.pt(0, 1.5, -.5); q.position.set(...e); q.rotation.y = H.p.yaw; q.updateMatrixWorld(true); H.group.add(q); const b = H.pt(0, 1.3, -.82); this.wall = g.phys.box(b[0], b[1], b[2], 1.4, 1.4, .06, H.p.yaw, { tag:'home' }); }
    const X = [[-1.6,0],[1.6,0],[-1.6,-6],[1.6,-6]].map(([a, c]) => H.pt(a, 0, c)), x = X.map(q => q[0]), z = X.map(q => q[2]); this.zone = { name:'well', indoor:true, sound:'lobby room', L:{ id:'well', names:['חדר המדרגות', 'Stairwell'], h:y, x:D.x, z:D.z }, box:[Math.min(...x), y-.5, Math.min(...z), Math.max(...x), y+this.Y[4]+3, Math.max(...z)], in:(x, y, z) => this.in(x, y, z) }; g.landmarks.zones.unshift(this.zone);
    // the camera keeps close, as on the hero's own stairs
    Object.defineProperty(own, 'arm', { configurable:true, get:() => 1.75 }); this.update(0);
  }
  /** a point of the stairwell in the world, x to the right seen from the street, z towards the street */
  pt(x, y, z) { return this.H.pt(x, y, z); }
  in(x, y, z) { const a = into(this.p, x, y, z); return Math.abs(a[0]) < M.SW+.1 && a[2] < .1 && a[2] > -M.SD-.1 && a[1] > -.4 && a[1] < this.Y[4]+2.7; }
  get out() { const D = this.D, y = this.p.yaw; return { x:D.x+Math.sin(y)*1.3, z:D.z+Math.cos(y)*1.3, yaw:y }; }
  light(on) { this.H.lamp.stairs = on ? 1 : 0; }
  /** in front of a flat: floor 1..4, side -1 left (seen from the street), 1 right; o = distance from the door */
  door(k, side = 1, o = .62) { const q = this.pt(side*(M.SW-o), this.Y[k], (M.DZ[0]+M.DZ[1])/2); return { x:q[0], y:q[1], z:q[2], yaw:this.p.yaw-side*Math.PI/2 }; }
  update(dt) { this.H.live(this.C, 'stairs', dt); const n = U.uNight.value; this.day.material.color.setRGB(.80-.74*n, .84-.77*n, .86-.74*n); }
  gone() {
    const g = this.g, P = g.player, p = P.pos; if (this.C && !P.car && this.in(p.x, p.y+.5, p.z)) { const o = this.out; g.missions.stand(o.x, o.z, o.yaw); } if (!this.C) return; for (const c of this.C.cols) g.phys.w.removeCollider(c, false); g.phys.w.removeCollider(this.wall, false); for (const o of this.H.group.children) o.geometry.dispose(); g.R.scene.remove(this.H.group); (g.home.pool ||= []).push(this.C.T); this.C = null; const Z = g.landmarks.zones, i = Z.indexOf(this.zone); if (i >= 0) Z.splice(i, 1); delete g.home.arm;
  }
}
