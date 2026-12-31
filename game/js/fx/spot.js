// What is it that was hit? The house, the side, the bay, the pane of the window, the real part (cooler, awning, shop pane ...) and the material of a point on a wall. Only asks, changes nothing.
import { Buildings } from '../world/buildings.js';
import { clamp, hash } from '../core/util.js';
import { MAT, KEEP, coreOf } from '../../data/materials.js';
import { LIST } from '../../data/institutions.js';
const on = Buildings.on, S9 = 10;
// walls of the facade atlas that are not plaster, and what fills an opening that has no pane at that spot
const WALLS = {}; export const FILL = { 4:'plastic', 12:'plastic', 18:'wood', 21:'metal', 37:'wood', 38:'wood', 45:'shutter', 46:'shutter', 49:'shutter' }; [['concrete', 22,26,33,34,39,40,56,61], ['stone', 23,24,35,36,37,38,54,60], ['metal', 25,27,28,29,30,31,32,41,42,43,44,51,53,57,58,59]].forEach(([m, ...l]) => l.forEach(i => WALLS[i] = m));
export const FINISH = ['', 'plaster', 'stone', 'tiles', 'concrete', 'plaster'];
const SAFE = new Map(); for (const q of LIST) if (KEEP.test(q.k)) for (const m of q.b || []) SAFE.set(m, Math.max(SAFE.get(m) || 0, q.full ? 2 : 1));
/** does a house belong to a synagogue, a school, a hospital, an embassy ... (2), or is one of them in it (1)? */
export const safe = B => !B ? 0 : KEEP.test(B.full?.k || '') ? 2 : SAFE.get(B.mid) || 0;
/** the same number as hash12 in the wall shader: which shutters are down */
const hash12 = (x, y) => { const f = v => v-Math.floor(v); let a = f(x*.1031), b = f(y*.1031), c = a; const d = a*(b+33.33)+b*(c+33.33)+c*(a+33.33); a += d; b += d; c += d; return f((a+b)*c); };
export class Spot {
  constructor(g) { this.g = g; this.O = {}; this.plans = new Map(); this.gl = new Map(); this.box = new Map(); }
  /** the houses of a quarter are gone: their numbers will come back with other places in the textures */
  forget(ids) { for (const id of ids) this.plans.delete(id); }
  /** the design of a house once more; at0 = first bay of each side in the layout texture, air = it stands on columns, no walls at the ground */
  plan(B) { let D = this.plans.get(B.id); if (D && D.B === B) return D; D = this.g.buildings.design(B); let b = B.lay0 ?? -1e9; for (const f of D.F) if (f.cols) { f.at0 = b; b += f.cells.length/4; } D.air = B.pil && B.f > 1 && (B.on ? Math.max(B.mh, B.host-1.2) : B.mh) < .5 && !B.shops && !B.open.length && !B.stone && B.play && !!D.main?.cols; if (this.plans.size > 40) this.plans.delete(this.plans.keys().next().value); this.plans.set(B.id, D); return D; }
  /** is there wall on side f at t metres along it and y above the door? not in the passage of an arcade */
  stands(P, f, t, y) { return f.arc ? y < P.cy+.05 : !f.over || y > P.by-.02 || !f.over.some(o => t > o[0]-.03 && t < o[1]+.03); }
  /** o = { B, f side, t metres along it, y above the door, out metres in front, k storey, c bay, tile, mir, u v place on the tile in metres, us vs its scale, i texel of the bay }; f = null when there is no wall */
  place(x, y, z, nx, nz) {
    const b = this.g.buildings, o = this.O, B = b.at(x-nx*.3, z-nz*.3) || b.at(x-nx*.9, z-nz*.9); o.B = B; o.f = null; o.tile = -1; if (!B || B.skip || !B.edges || !b.stands(B)) return o; let d0 = .9; o.y = y-B.y0;
    const D = this.plan(B), air = D.air && o.y < B.gf-.42; for (const f of D.F) if (!air || f.ri) for (const s of f.S) { if (s.nx*nx+s.nz*nz < .35) continue; const dx = x-s.a[0], dz = z-s.a[1], t = dx*s.ux+dz*s.uz, d = dx*s.nx+dz*s.nz; if (t < -.3 || t > s.L+.3 || Math.abs(d) > d0 || !this.stands(D, f, s.t+t, o.y)) continue; d0 = Math.abs(d); o.f = f; o.t = clamp(s.t+t, 0, f.L); o.out = d; }
    if (o.f) this.bay(o); return o;
  }
  bay(o) {
    const { B, f, t, y } = o, n = f.cols; o.tile = -1; o.k = 0; if (!n || y < 0 || y > (B.f > 1 ? B.h-B.par : B.gf)) return o; const rows = f.cells.length/4/n, k = o.k = y < B.gf ? 0 : Math.min(1+Math.floor((y-B.gf)/B.fh), Math.max(rows-1, 1)), W = f.W, c = o.c = clamp(Math.floor(t/W), 0, n-1), i = (k*n+c)*4; if (i >= f.cells.length) return o;
    o.i = i/4; o.tile = f.cells[i]&63; o.mir = !!(f.cells[i]&64); o.paint = f.cells[i+3]&3; o.dr = (f.cells[i+1]&15)/15; o.us = W/3.2; o.vs = (k ? B.fh : Math.min(B.gf, 3.2))/3.2; o.y1 = k ? B.gf+(k-1)*B.fh : 0; const u = (t/W-c)*3.2; o.u = o.mir ? 3.2-u : u; o.v = (y-o.y1)/o.vs; return o;
  }
  /** panes of a bay: [x0, y0, x1, y1, depth, top of the opening] in metres of the tile; what a roller shutter covers is not in it */
  rects(o) {
    const X = this.g.facades.open[o.tile]?.open || [], I = this.ti ||= this.g.buildings.tileInfo().image.data, q = o.tile*4, L = this.R4 ||= []; L.length = 0; if (o.tile < 0) return L;
    if (I[q+2] > 0) { const x0 = I[q]*3.2, x1 = I[q+1]*3.2, top = I[q+2]*3.2, s = I[256+q]*3.2, sh = I[257+q]*3.2, bot = I[259+q]*3.2, sd = o.B.seed, d2 = o.dr > .03 ? (o.dr*1.7+hash12(o.c+sd*1.3, o.k+sd*1.3)*.9)%1 : 0, gd = X[0]?.gd ?? .14; L.push([x0, bot, Math.min(x1, s), top+(bot-top)*o.dr, gd, top]); if (s < 3.2) L.push([x0+sh, bot, x1+sh, top+(bot-top)*(o.mir ? o.dr : d2), gd, top]); }
    else for (const r of X) if (r.g) L.push([...r.g, r.gd || 0, r.g[3]]); return L;
  }
  pane(o) { const L = this.rects(o); for (let j = 0; j < L.length; j++) { const r = L[j]; if (r[3]-r[1] > .1 && o.u > r[0]-.03 && o.u < r[2]+.03 && o.v > r[1]-.03 && o.v < r[3]+.02) return this.paneOf(o, r, j); } return null; }
  paneOf(o, r, j) { const { B, f } = o, um = (r[0]+r[2])/6.4, p = on(f, (o.c+(o.mir ? 1-um : um))*f.W); return { key:`${B.id}|${f.k}|${o.k}|${o.c}|${j}`, g:this.kindOf(B, o.tile), x:p[0], y:B.y0+o.y1+(r[1]+r[3])/2*o.vs, z:p[1], nx:p[2], ny:0, nz:p[3], w:(r[2]-r[0])/2*o.us, h:(r[3]-r[1])/2*o.vs, d:r[4], B, lamp:[f, o.i], what:o.tile > 41 && o.tile < 55 && !o.k ? 'shopfront' : 'window' }; }
  /** a roller door that is only drawn on the wall at t metres along side f: its middle, half width and height, depth, height of a slat; or null */
  door(B, f, t, y) { const o = { B, f, t:clamp(t, .02, f.L-.02), y:y-B.y0 }; this.bay(o); const X = this.g.facades.open[o.tile]?.open?.[0]; if (!X || FILL[o.tile] !== 'shutter') return null; const r = X.r, um = (r[0]+r[2])/6.4, m = on(f, (o.c+(o.mir ? 1-um : um))*f.W); return { x:m[0], y:B.y0+o.y1+(r[1]+r[3])/2*o.vs, z:m[1], nx:m[2], nz:m[3], w:(r[2]-r[0])/2*o.us, h:(r[3]-r[1])/2*o.vs, d:X.d, sl:(o.tile === 49 ? .149 : .1)*o.vs }; }
  kindOf(B, tile) { if (tile > 24 && tile < 32 && tile !== 26 || tile === 41) return 'tower'; if (tile > 41 && tile < 55) return hash(B.id, 71) < .6 ? 'safe' : 'web'; if (tile > 21) return B.year && B.year < 1990 || B.wear > .45 ? 'old' : 'safe'; return B.fam === 'C' || B.reno ? 'safe' : 'old'; }
  /** material of the wall at a place that is no pane */
  matter(o) {
    const B = o.B; if (o.tile < 0) return B.stone ? 'stone' : B.house || B.era === 'shed' ? 'plaster' : 'concrete'; const X = this.g.facades.open[o.tile]?.open || [];
    for (const { r } of X) if (o.u > r[0] && o.u < r[2] && o.v > r[1] && o.v < r[3]) { if (FILL[o.tile]) return FILL[o.tile]; for (const p of this.rects(o)) if (o.u > p[0] && o.u < p[2] && o.v >= p[3]) return 'plastic'; return 'metal'; }
    return WALLS[o.tile] || (o.paint ? 'plaster' : FINISH[B.fin] || 'plaster');
  }
  /** colour of the paint there, as light as it looks */
  paint(o) { const B = o.B, c = o.paint === 1 ? B.col2 : o.paint === 2 ? [1.04,1.03,1] : o.paint === 3 ? [.60,.585,.56] : B.col; return [c[0]*.8, c[1]*.8, c[2]*.78]; }
  /** the wall of a material with the colour of its house: what shows where the paint is gone */
  body(M, o) { const p = o?.B ? this.paint(o) : M.col, k = M === MAT.plaster ? .35 : M === MAT.stone || M === MAT.tiles ? .6 : .2; return [0,1,2].map(i => M.col[i]*(1-k)+p[i]*k); }
  core(name, B) { return name === 'stone' || name === 'tiles' ? 5 : name === 'concrete' || name === 'column' || !B ? 2 : coreOf(B); }
  // ------------------------------------------------------------------ parts of the kit
  /** arrays and range of a part near by; parts from recipes have arrays of their own and exist only while a house needs them */
  mesh(id) { const F = this.g.facades, q = F.lv[id*2]; return q.v === undefined ? null : q; }
  /** panes of a module of the kit: [x0,y0,z0,x1,y1,z1] in its metres */
  glassOf(id) {
    let L = this.gl.get(id); if (L) return L; const q = this.mesh(id); if (!q) return []; const { p, ix } = q.K || this.g.facades.K; L = []; if (q.clear) for (let x = q.i0+q.g; x < q.i0+q.i; x += 3) { const b = [99,99,99,-99,-99,-99]; for (let c = 0; c < 3; c++) for (let k = 0; k < 3; k++) { const w = p[(ix[x+c]+q.v0)*3+k]*.001; b[k] = Math.min(b[k], w); b[k+3] = Math.max(b[k+3], w); }
      const s = b[3]-b[0] < .05, m = L.find(m => s ? Math.abs(m[0]-b[0]) < .06 && m[3]-m[0] < .06 && b[2] < m[5]-.02 && b[5] > m[2]+.02 : m[3]-m[0] > .06 && Math.abs(m[2]-b[2]) < .06 && b[0] < m[3]-.02 && b[3] > m[0]+.02 && b[1] < m[4]-.02 && b[4] > m[1]+.02); if (m) for (let k = 0; k < 3; k++) { m[k] = Math.min(m[k], b[k]); m[k+3] = Math.max(m[k+3], b[k+3]); } else L.push(b); }
    if (this.gl.size > 300) this.gl.clear(); this.gl.set(id, L); return L;
  }
  bounds(id) { let b = this.box.get(id); if (b) return b; const q = this.mesh(id); if (!q) return null; const p = (q.K || this.g.facades.K).p; b = [99,99,99,-99,-99,-99]; for (let v = q.v0; v < q.v0+q.v; v++) for (let k = 0; k < 3; k++) { const w = p[v*3+k]*.001; b[k] = Math.min(b[k], w); b[k+3] = Math.max(b[k+3], w); } if (this.box.size > 400) this.box.clear(); this.box.set(id, b); return b; }
  /** the first real part of a house (cooler, awning, shop pane ...) on a line; e = its entry in facades.E, broken(key, x, y, z) = there is no glass any more at this point of the module */
  ray(e, x, y, z, dx, dy, dz, max, broken) {
    const F = this.g.facades, G = e.D.G, B = e.B; let best = max, H = null;
    for (let g = 0; g < G.length; g++) { const q = G[g], a = q.a; if (!q.roof && !q.bent && q.nx*dx+q.nz*dz > .35) continue; for (let i = 0; i < q.n; i++) { const o = i*S9, X = x-a[o+1], Z = z-a[o+3]; if (X*dx+Z*dz > 7 || X*X+Z*Z > 200) continue; const key = g*4096+i, how = B.gone?.get(key), msk = B.mask?.get(key); if (how === 1 || msk === 1) continue;
      const id = a[o], b = this.bounds(id); if (!b) continue; const yw = a[o+4], c = Math.cos(yw), s = Math.sin(yw), sx = 1/a[o+5], sy = 1/a[o+6], sz = 1/a[o+7], ox = (X*c-Z*s)*sx, oy = (y-a[o+2])*sy, oz = (X*s+Z*c)*sz, ex = (dx*c-dz*s)*sx, ey = dy*sy, ez = (dx*s+dz*c)*sz; let t0 = 0, t1 = best;
      for (let k = 0; k < 3; k++) { const O = k ? k > 1 ? oz : oy : ox, D = k ? k > 1 ? ez : ey : ex; if (Math.abs(D) < 1e-7) { if (O < b[k]-.004 || O > b[k+3]+.004) t1 = -1; continue; } let u = (b[k]-.004-O)/D, w = (b[k+3]+.004-O)/D; if (u > w) { const m = u; u = w; w = m; } if (u > t0) t0 = u; if (w < t1) t1 = w; } if (t0 > t1) continue;
      const L = this.mesh(id), { p, ix, l } = L.K || F.K, solid = L.i0+(L.clear ? L.g : L.i), box = Array.isArray(how) ? how : null, off = Array.isArray(msk) ? msk : null; for (let n = L.i0; n < L.i0+L.i; n += 3) { const A = (ix[n]+L.v0)*3, U = (ix[n+1]+L.v0)*3, V = (ix[n+2]+L.v0)*3, ax = p[A]*.001, ay = p[A+1]*.001, az = p[A+2]*.001, ux = p[U]*.001-ax, uy = p[U+1]*.001-ay, uz = p[U+2]*.001-az, vx = p[V]*.001-ax, vy = p[V+1]*.001-ay, vz = p[V+2]*.001-az, px = ey*vz-ez*vy, py = ez*vx-ex*vz, pz = ex*vy-ey*vx, det = ux*px+uy*py+uz*pz; if (Math.abs(det) < 1e-9) continue; const f = 1/det, tx = ox-ax, ty = oy-ay, tz = oz-az, u = (tx*px+ty*py+tz*pz)*f; if (u < 0 || u > 1) continue; const qx = ty*uz-tz*uy, qy = tz*ux-tx*uz, qz = tx*uy-ty*ux, v = (ex*qx+ey*qy+ez*qz)*f; if (v < 0 || u+v > 1) continue; const t = (vx*qx+vy*qy+vz*qz)*f; if (t < 0 || t >= best) continue;
        const clear = n >= solid, lx = ox+ex*t, ly = oy+ey*t, lz = oz+ez*t; let j = -1; if (off && inBox(off, lx, ly, lz)) continue; if (clear) { if (how === 2) continue; j = this.glassOf(id).findIndex(m => lx > m[0]-.02 && lx < m[3]+.02 && ly > m[1]-.02 && ly < m[4]+.02 && lz > m[2]-.05 && lz < m[5]+.05); if (j >= 0 && broken?.(this.key(B, g, i, j), lx, ly, lz)) continue; } else if (box && inBox(box, lx, ly, lz)) continue;
        let nx = uy*vz-uz*vy, ny = uz*vx-ux*vz, nz = ux*vy-uy*vx; nx *= sx; ny *= sy; nz *= sz; const m = 1/(Math.hypot(nx, ny, nz)||1), Nx = (nx*c+nz*s)*m, Ny = ny*m, Nz = (nz*c-nx*s)*m, k = Nx*dx+Ny*dy+Nz*dz > 0 ? -1 : 1; best = t; H = { g, i, j, id, name:F.names[id], t, clear, l:l[ix[n]+L.v0], lx, ly, lz, nx:Nx*k, ny:Ny*k, nz:Nz*k }; } } }
    if (H) { H.x = x+dx*H.t; H.y = y+dy*H.t; H.z = z+dz*H.t; } return H;
  }
  /** [group, number] of the door or shop front of the kit that stands at a point p = [x, z, nx, nz] of a wall, or null */
  leaf(e, p, y) { const r = this.ray(e, p[0]+p[2]*.8, y, p[1]+p[3]*.8, -p[2], 0, -p[3], 1.2); return r && /^(shop|door|garage)/.test(r.name) && r.lz > -.4 && r.nx*p[2]+r.nz*p[3] > .3 ? [r.g, r.i] : null; }
  /** the pane whose middle lies at this place of a house (saved places are whole centimetres), or null */
  find(B, x, y, z, nx, nz) {
    const is = p => p && Math.abs(p.x-x) < .06 && Math.abs(p.y-y) < .06 && Math.abs(p.z-z) < .06 ? p : null, e = this.g.facades.E.get(B.id); if (e?.D) for (let g = 0; g < e.D.G.length; g++) { const q = e.D.G[g], a = q.a; for (let i = 0; i < q.n; i++) { const o = i*S9; if (Math.hypot(a[o+1]-x, a[o+3]-z) > 5 || Math.abs(a[o+2]-y) > 5 || !this.mesh(a[o])) continue; const L = this.glassOf(a[o]); for (let j = 0; j < L.length; j++) { const p = is(this.partPane(e, g, i, j)); if (p) return p; } } }
    const o = this.place(x, y, z, nx, nz); if (!o.f || o.B !== B) return null; const L = this.rects(o).slice(); for (let j = 0; j < L.length; j++) { const p = is(this.paneOf(o, L[j], j)); if (p) return p; } return null;
  }
  key(B, g, i, j) { return `${B.id}|p${g}|${i}|${j}`; }
  /** the pane j of part i on side g as a pane like the others */
  partPane(e, g, i, j) {
    const F = this.g.facades, B = e.B, a = e.D.G[g].a, o = i*S9, id = a[o], b = this.glassOf(id)[j], yaw = a[o+4], c = Math.cos(yaw), s = Math.sin(yaw), side = b[3]-b[0] < .06, lx = (b[0]+b[3])/2*a[o+5], ly = (b[1]+b[4])/2*a[o+6], lz = (b[2]+b[5])/2*a[o+7], name = F.names[id], k = lx > 0 ? 1 : -1, shop = name.startsWith('shop'), air = name.startsWith('bal');
    return { key:this.key(B, g, i, j), g:shop ? hash(B.id+i, 71) < .6 ? 'safe' : 'web' : air || name === 'door_office' || name === 'door_modern' ? 'safe' : 'old', x:a[o+1]+lx*c+lz*s, y:a[o+2]+ly, z:a[o+3]+lz*c-lx*s, nx:side ? c*k : s, ny:0, nz:side ? -s*k : c, w:(side ? (b[5]-b[2])*a[o+7] : (b[3]-b[0])*a[o+5])/2, h:(b[4]-b[1])*a[o+6]/2, d:0, B, lamp:null, part:[g, i, b], back:-lz, air, what:shop ? 'shopfront' : air ? 'balcony' : 'door' };
  }
}
export const inBox = (b, x, y, z) => { for (let i = 0; i < b.length; i += 6) if (x > b[i] && x < b[i+3] && y > b[i+1] && y < b[i+4] && z > b[i+2] && z < b[i+5]) return true; return false; };
