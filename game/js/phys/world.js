// Rapier world: fixed 120 Hz steps, static city colliders, collision groups, impact events.
import RAPIER from '../lib/rapier.js';
export const H = 1 / 120;
export const G = { STATIC:1, CAR:2, CHAR:4, PROP:8, RAG:16, SENSOR:32, KIN:64, THIN:128 };
export const groups = (member, filter) => ((member << 16) | filter) >>> 0;
const S = G.STATIC|G.THIN;                                        // posts, trunks, benches are THIN: solid for everything except the camera
export const GR = {
  static: groups(G.STATIC, 0xffff), thin: groups(G.THIN, 0xffff), car: groups(G.CAR, S|G.CAR|G.PROP|G.RAG|G.KIN), char: groups(G.CHAR, G.PROP|G.SENSOR), charQ: groups(G.KIN, S|G.CAR|G.PROP|G.KIN), prop: groups(G.PROP, S|G.CAR|G.CHAR|G.PROP|G.RAG|G.KIN),
  rag: groups(G.RAG, S|G.CAR|G.PROP|G.KIN), kin: groups(G.KIN, G.CAR|G.CHAR|G.PROP|G.RAG), wheel: groups(0xffff, S|G.CAR|G.KIN), ray: groups(0xffff, S), rayAll: groups(0xffff, S|G.CAR|G.PROP|G.KIN|G.CHAR), cam: groups(0xffff, G.STATIC),
};
export class Physics {
  static async create() { const R = RAPIER.default || RAPIER; await R.init(); return new Physics(R); }
  constructor(R) { this.R = R; this.w = new R.World({ x:0, y:-9.81, z:0 }); this.w.timestep = H; this.w.numSolverIterations = 4; this.eq = new R.EventQueue(true); this.acc = 0; this.alpha = 0; this.hits = []; this.ray = new R.Ray({x:0,y:0,z:0}, {x:0,y:-1,z:0}); this.time = 0; this.slow = 1; this.scells = new Map(); this.patches = []; }
  /** triangles that stand still. What is fixed has no body: a common one would make Rapier go through all of its colliders in the step after each change (1 ms per 1,000) */
  mesh(P, I, o = {}) { const d = this.R.ColliderDesc.trimesh(P, I).setFriction(o.friction ?? .8).setRestitution(.05).setCollisionGroups(o.groups ?? GR.static); const c = this.w.createCollider(d); c.tag = o.tag; return c; }
  box(x, y, z, hx, hy, hz, yaw = 0, o = {}) { const d = this.R.ColliderDesc.cuboid(hx, hy, hz).setTranslation(x, y, z).setRotation({ x:0, y:Math.sin(yaw/2), z:0, w:Math.cos(yaw/2) }).setFriction(o.friction ?? .7).setCollisionGroups(o.groups ?? GR.static); return this.w.createCollider(d); }
  cyl(x, y, z, r, hh, o = {}) { return this.w.createCollider(this.R.ColliderDesc.cylinder(hh, r).setTranslation(x, y, z).setCollisionGroups(o.groups ?? GR.static)); }
  /** small fixed things (posts, trunks, benches): bodies exist only near `focus`, because every fixed collider costs time in each step */
  prop(kind, a, yaw = 0, o = {}) { const k = Math.floor(a[0]/64)*4096+Math.floor(a[2]/64); let c = this.scells.get(k); if (!c) this.scells.set(k, c = { x:(Math.floor(a[0]/64)+.5)*64, z:(Math.floor(a[2]/64)+.5)*64, l:[], on:null }); const e = { kind, a, yaw, o, col:null, off:false }; c.l.push(e); if (c.on) this.make(e); return e; }
  make(e) { if (e.off || e.col) return; const [x, y, z, p, q, r] = e.a, o = e.o.groups === undefined ? { ...e.o, groups:GR.thin } : e.o; e.col = e.kind === 'cyl' ? this.cyl(x, y, z, p, q, o) : this.box(x, y, z, p, q, r, e.yaw, o); e.col.item = e; }
  /** takes a list of what prop() gave out of the world for good: a quarter goes */
  forget(L) { const S = new Map(); for (const e of L) { const k = Math.floor(e.a[0]/64)*4096+Math.floor(e.a[2]/64); (S.get(k) || S.set(k, new Set()).get(k)).add(e); if (e.col) { this.w.removeCollider(e.col, false); e.col = null; } e.off = true; } for (const [k, s] of S) { const c = this.scells.get(k); if (!c) continue; c.l = c.l.filter(e => !s.has(e)); if (!c.l.length) this.scells.delete(k); } }
  /** small meshes that change (shop openings): like prop, they exist only near `focus`; unpatch takes one away for good */
  patch(x, z, P, I, o) { const e = { x, z, P, I, o, col:null, on:false }; this.patches.push(e); return e; }
  repatch(e, P, I) { e.P = P; e.I = I; if (e.on) this.setPatch(e, true); }
  setPatch(e, on) { e.on = on; if (e.col) { this.w.removeCollider(e.col, false); e.col = null; } if (on && e.I.length) e.col = this.mesh(e.P, e.I, e.o); }
  unpatch(e) { this.setPatch(e, false); const i = this.patches.indexOf(e); if (i >= 0) this.patches.splice(i, 1); }
  drop(e) { e.off = true; if (e.col) { this.w.removeCollider(e.col, false); e.col = null; } }
  focus(list, near = 92, far = 128) { for (const c of this.scells.values()) { let d = 1e9; for (const p of list) d = Math.min(d, Math.max(Math.abs(c.x-p.x), Math.abs(c.z-p.z))-32); if (!c.on && d < near) { c.on = true; for (const e of c.l) this.make(e); } else if (c.on && d > far) { c.on = null; for (const e of c.l) if (e.col) { this.w.removeCollider(e.col, false); e.col = null; } } } for (const e of this.patches) { let d = 1e9; for (const p of list) d = Math.min(d, Math.max(Math.abs(e.x-p.x), Math.abs(e.z-p.z))-32); if (!e.on && d < near) this.setPatch(e, true); else if (e.on && d > far) this.setPatch(e, false); } }
  /** rays see a new collider only after a step: a step of no length does it, before somebody is put on new ground */
  settle() { this.w.timestep = 1e-5; this.w.step(this.eq); this.eq.drainContactForceEvents(() => {}); this.w.timestep = H; }
  /** ground, walls and houses of a quarter in pieces of at most 64 m (world/maker.js); `free` takes them away again */
  *quarter(L) { const out = []; for (const s of L) { const c = this.mesh(s.P, s.I, s); c.box = s.box; out.push(c); yield; } return out; }
  *free(L) { for (const c of L) { this.w.removeCollider(c, false); yield; } }
  // cast a ray; returns distance or Infinity
  cast(x, y, z, dx, dy, dz, max, grp = GR.ray, exclude) { const r = this.ray; r.origin = { x, y, z }; r.dir = { x:dx, y:dy, z:dz }; const h = this.w.castRay(r, max, true, undefined, grp, undefined, exclude); this.last = h; return h ? h.timeOfImpact : Infinity; }
  castN(x, y, z, dx, dy, dz, max, grp = GR.ray, exclude) { const r = this.ray; r.origin = { x, y, z }; r.dir = { x:dx, y:dy, z:dz }; return this.w.castRayAndGetNormal(r, max, true, undefined, grp, undefined, exclude); }
  /** what feet stand on: ground, steps, platforms; not the table, the bench or the bollard somebody was pushed against */
  feet(x, z, y, max) { const d = this.cast(x, y, z, 0, -1, 0, max, GR.cam); return d === Infinity ? null : y-d; }
  floor(x, z, y = 60, max = 90) { const d = this.cast(x, y, z, 0, -1, 0, max); return d === Infinity ? null : y - d; }
  update(dt, pre, post) {
    this.acc = Math.min(this.acc + dt * this.slow, .1); let n = 0; while (this.acc >= H && n < 12) { pre(H); this.w.step(this.eq); this.time += H; this.eq.drainContactForceEvents(e => { const a = this.w.getCollider(e.collider1()), b = this.w.getCollider(e.collider2()); if (a && b) this.hits.push([a, b, e.totalForceMagnitude(), e.maxForceDirection()]); }); post(H); this.heard?.(this.hits); this.hits.length = 0; this.acc -= H; n++; } this.alpha = this.acc / H; this.steps = n; return n;
  }
}
