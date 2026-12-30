// What people hold and what lies on the ground: picking up, putting down, throwing, losing.
import { THREE } from '../render/shared.js';
import { dist2 } from '../core/util.js';
import { gear } from './gear.js';
const R = Math.random, Q = new THREE.Quaternion(), QY = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), V = new THREE.Vector3(), MAX = 40;
const LIE = { flat:new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), Math.PI/2), side:new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI/2), up:new THREE.Quaternion() };
/** how a model rests on the ground; the rest stands upright */
const POSE = { wallet:'flat', phone:'flat', keys:'flat', tote:'flat', coin:'flat', banknote:'flat', leaflet:'flat', book:'flat', flower:'side', bouquet:'side', matkot:'flat', umbrella_closed:'side', beer_bottle:'side', pastry:'flat', pita:'flat' };
export class Hands {
  constructor(L) { this.L = L; this.g = L.g; this.low = new Map(); L.g.things.ready.then(() => gear(L.g.things)); }
  /** height of the origin above the ground when the thing rests in its pose */
  rest(model) { let h = this.low.get(model); if (h !== undefined) return h; const it = this.g.things.items[model], b = it?.box; if (!b) return .05; const q = LIE[POSE[model] || 'up']; h = 0; for (let i = 0; i < 8; i++) { V.set(b[i&1 ? 3 : 0], b[i&2 ? 4 : 1], b[i&4 ? 5 : 2]).applyQuaternion(q); h = Math.max(h, -V.y); } this.low.set(model, h); return h; }
  floor(x, y, z) { return this.g.phys.floor(x, z, (y ?? this.g.city.T(x, z))+1.2, 4) ?? this.g.city.T(x, z)+.14; }
  /** puts a thing down at a place; v = [x, y, z] speed when it is thrown, f(thing) when it lands */
  drop(t, x, y, z, v, f) {
    if (!t) return null; if (t.held) this.off(t); const L = this.L; t.x = x; t.z = z; t.y = v ? y : this.floor(x, y, z); t.yaw = R()*6.28; t.v = v || null; t.land = f || null; t.t0 = L.time; t.due = -1; if (!L.loose.includes(t)) L.loose.push(t); if (L.loose.length > MAX) { const i = L.loose.findIndex(q => !q.keep); if (i >= 0) L.loose.splice(i, 1); } return t;
  }
  take(a, t) {
    if (!a || !t) return null; const L = this.L, had = L.held.get(a.o); if (had) this.drop(had, a.x+(R()-.5)*.5, a.y, a.z+(R()-.5)*.5); this.lose(t); t.held = a; t.v = null; t.due = -1; L.held.set(a.o, t); const w = t.w = [t.model, 'handR', null, t.tint || null, 0]; if (a === L.me) { const C = this.g.combat?.arms; if (C?.cur) C.equip(null); a.o.hero.wear = a.o.hero.wear.filter(q => !(q.got && q[1] === 'handR')); a.o.hero.wear.push(w); } else a.o.wear.push(w); return t;
  }
  /** out of the world or out of the hand */
  lose(t) { if (t.held) this.off(t); const i = this.L.loose.indexOf(t); if (i >= 0) this.L.loose.splice(i, 1); if (this.L.focus === t) this.L.focus = null; }
  off(t) { const a = t.held; if (!a) return; t.held = null; if (this.L.held.get(a.o) === t) this.L.held.delete(a.o); const b = a === this.L.me ? a.o.hero : a.o; b.wear = b.wear.filter(w => w !== t.w); t.w = null; }
  update(dt) {
    const L = this.L, P = this.g.player.pos; for (const [o, t] of L.held) { if (o === this.g.player) { if (o.hero.rag || this.g.combat?.arms?.cur || o.hero.wear.some(q => q.got && q[1] === 'handR')) this.drop(t, P.x+Math.sin(o.yaw)*.4, P.y, P.z+Math.cos(o.yaw)*.4); continue; } if (o.gone) this.lose(t); else if (o.rag) this.drop(t, o.x+.4, o.y0, o.z+.3); }
    for (let i = L.loose.length-1; i >= 0; i--) { const t = L.loose[i], v = t.v; if (v) { v[1] -= 9.8*dt; t.x += v[0]*dt; t.y += v[1]*dt; t.z += v[2]*dt; t.yaw += dt*9; if (v[1] < 0) { const y = this.g.phys.floor(t.x, t.z, t.y+.6, .7+Math.abs(v[1]*dt)) ?? (t.y < this.g.city.T(t.x, t.z) ? this.g.city.T(t.x, t.z) : null); if (y !== null && t.y <= y+.05) { t.y = y; t.v = null; const f = t.land; t.land = null; f ? f(t) : 0; } } continue; } if (!t.keep && L.time-t.t0 > (t.nis ? 150 : 60) && dist2(t.x, t.z, P.x, P.z) > 45*45) L.loose.splice(i, 1); }
  }
  draw() { const c = this.g.R.cam.position, T = this.g.things; if (!T.items || !this.L.loose.length) return; for (const t of this.L.loose) { if (dist2(t.x, t.z, c.x, c.z) > 34*34) continue; const p = POSE[t.model] || 'up'; QY.setFromAxisAngle(UP, t.yaw); Q.copy(QY).multiply(LIE[p]); T.put(t.model, t.x, t.y+(t.v ? 0 : this.rest(t.model)), t.z, Q, 1, t.tint); } }
}
