// Hand-made places (Azrieli, Habima, Sarona...), format: docs/LANDMARKS.md. What is seen from far away and all tables are there from the start (assets/landmarks/far.pack.json, made by tools/landmarks/far.mjs);
// the rest of a place (assets/landmarks/<id>.pack.json) comes when somebody gets near and goes when nobody is left (world/quarters.js). The parts of one material are one draw call for all places.
import { THREE, std } from '../render/shared.js';
import { worldMaterial } from './ground.js';
import { Pool } from '../render/multi.js';
import { loadPack, loadJSON } from '../core/util.js';
import { parts, always, LOOKS } from './maker.js';
export class Landmarks {
  constructor(g) { this.g = g; this.list = []; this.zones = []; this.mats = {}; this.pools = {}; }
  /** all places: [{ meta, buf, n }], buf shared; n = corners in the whole pack, 0 = the whole pack is here already because far.pack.json does not know it */
  static async load() {
    let ids = [], far = null; try { ids = await loadJSON('assets/landmarks/index.json'); far = await loadPack('assets/landmarks/far.pack.json'); } catch (e) { if (!ids.length) return []; }
    return (await Promise.all(ids.map(id => { const m = far?.meta.list.find(m => m.id === id); return m ? { meta:m, buf:far.buf, n:m.n } : loadPack(`assets/landmarks/${id}.pack.json`).then(p => ({ ...p, n:0 }), e => (console.warn('landmark', id, e.message), null)); }))).filter(Boolean);
  }
  mat(kind, indoor) {
    const key = kind + (indoor || ''); if (this.mats[key]) return this.mats[key]; const { tex, buildings } = this.g; let m;
    if (kind === 'world') m = worldMaterial(tex, { key:'lm', indoor, double:true });
    else if (kind === 'facade') m = buildings.facadeMat({ side:THREE.DoubleSide, vertexColors:true }, { lut:buildings.lut, shop:new Float32Array(16) });
    else if (kind === 'glass') m = std({ vertexColors:true, roughness:.04, transparent:true, opacity:.30, depthWrite:false, side:THREE.DoubleSide }, { key:'lmglass' + (indoor || ''), indoor, final:`{ float fr=pow(1.-abs(dot(normal,normalize(vViewPosition))),4.); diffuseColor.a=mix(.24,.85,fr); outgoingLight+=uFogCol*fr*.5; }` });
    else if (kind === 'glow') m = std({ vertexColors:true, roughness:.4 }, { key:'lmglow' + (indoor || ''), indoor, emissive: indoor ? 'totalEmissiveRadiance+=vColor.rgb*1.5;' : 'totalEmissiveRadiance+=vColor.rgb*(uNight*4.5+.06);' });
    else m = std({ vertexColors:true, side:THREE.DoubleSide }, { key:'lmplain' + (indoor || ''), indoor, vs:'attribute float aL; flat varying float vS;', vmain:'vS=aL;', fs:'flat varying float vS;', rough:'{ int k=int(vS+.5); roughnessFactor=k==0?.86:k==1?.42:k==2?.34:k==3?.10:k==4?.16:.6; metalnessFactor=k==2||k==3?.9:0.; }' });
    return this.mats[key] = m;
  }
  pool(s) { return this.pools[s.key] ||= (() => { const p = new Pool(this.g.R, 'lm '+s.key, this.mat(s.kind, s.indoor), LOOKS[s.kind] || LOOKS.other, { cls:[], back:s.kind === 'glass', order:s.kind === 'glass' ? 5 : 0 }); p.outside = s.kind === 'world' && !s.indoor; this.g.R.scene.add(p.mesh); return p; })(); }
  add(pack) {
    const { meta:m, n } = pack, [ox, oy, h] = m.origin, G = new THREE.Group(); G.position.set(ox, h, -oy); G.name = m.id; G.updateMatrixWorld(); this.g.R.scene.add(G); const L = { id:m.id, meta:m, G, cls:[], parts:[], there:!n, n, x:ox, z:-oy, h };   // parts: single meshes, also those that others hang in (inside.js): { o, near, far, spin }
    for (const z of m.zones || []) this.zones.push({ ...z, L, box:[z.box[0]+ox, z.box[1]+h, z.box[2]-oy, z.box[3]+ox, z.box[4]+h, z.box[5]-oy] }); this.list.push(L);
    const it = this.fill(L, parts(pack, n ? always : undefined), !n); while (!it.next().done); return L;
  }
  /** geometry, and with `all` what can be touched, comes: made = what parts() of world/maker.js gives */
  *fill(L, made, all) {
    const own = { put:[], cls:[], parts:[], solid:[] }; if (L.n && all && made.n !== L.n) console.warn(`${L.id}.pack.json is newer than far.pack.json: node tools/landmarks/far.mjs`);
    for (const s of made.sets) { const p = this.pool(s), at = s.cls.map(c => p.add(c)), k = s.block.gk; for (let i = 0; i < k.length; i++) k[i] = at[k[i]]; own.put.push([p, yield* p.put(s.block)]); own.cls.push(...s.cls); }
    for (const { p, P, N, C, L:l, I } of made.spin) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3, true)); g.setAttribute('color', new THREE.BufferAttribute(C, 3, true)); g.setAttribute('aL', new THREE.BufferAttribute(l, 1)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); const o = new THREE.Mesh(g, this.mat(p.kind, p.indoor)); o.name = p.name; o.castShadow = p.cast ?? (p.kind !== 'glass' && p.kind !== 'glow' && !p.indoor); o.receiveShadow = true; o.visible = false; L.G.add(o); own.parts.push({ o, near:p.near || 0, far:p.far || 5000, spin:p.spin }); yield; }
    const ph = this.g.phys; if (all && ph) { own.solid = yield* ph.quarter(made.solid); let i = 0; for (const c of L.meta.colliders || []) { own.solid.push(ph.box(c.c[0]+L.x, c.c[1]+L.h, c.c[2]+L.z, ...c.h, c.yaw || 0)); if (++i%16 === 0) yield; } }
    L.cls.push(...own.cls); L.parts.push(...own.parts); if (all) L.there = true; return own;
  }
  *clear(L, own) { L.there = false; for (const c of own.cls) { c.on = false; c.idle = true; } const C = new Set(own.cls), S = new Set(own.parts); L.cls = L.cls.filter(c => !C.has(c)); L.parts = L.parts.filter(q => !S.has(q)); for (const [p, h] of own.put) p.drop(h); for (const q of own.parts) { q.o.removeFromParent(); q.o.geometry.dispose(); } yield* this.g.phys.free(own.solid); }
  /** the near part of every place comes and goes from here on */
  stream(Q) { for (const L of this.list) if (L.n) Q.place({ id:L.id, x:L.x, z:L.z, size:L.meta.size, r:Math.max(...L.meta.reach.map(Number))+70, load:m => this.fill(L, m, true), free:own => this.clear(L, own) }); }
  /** world position of a local point of a landmark */
  at(L, p) { return [p[0]+L.x, p[1]+L.h, p[2]+L.z]; }
  zone(x, y, z) { for (const q of this.zones) { const b = q.box; if (x > b[0] && x < b[3] && y > b[1] && y < b[4] && z > b[2] && z < b[5] && (!q.in || q.in(x, y, z))) return q; } return null; }
  update(p, dt = 0) { for (const L of this.list) { const d = Math.hypot(L.x-p.x, L.z-p.z); for (const c of L.cls) c.on = d < c.to && (d >= c.near || !L.there); for (const q of L.parts) { q.o.visible = d < q.far && (q.near ? d >= q.near || !L.there : L.there || q.far >= 5000); if (q.spin && dt) q.o.rotation.y += q.spin*dt; } } }
}
