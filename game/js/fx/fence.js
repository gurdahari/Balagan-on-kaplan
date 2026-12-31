// Garden walls, railings, hedges and the hoardings of building sites: a fast car goes through them. The quarter brings their lines (buf.fn, buf.hf), kept here in squares of 32 m and looked up before every step of the physics, so that the car is not stopped as if by a rock.
// Walls lose blocks course by course, railings and sheets bend over (fx/cut.js moves their corners). An opening lives in d.fences.L until somebody has repaired it.
import { clamp, hash } from '../core/util.js';
import { FENCES, MAT, CORE } from '../../data/materials.js';
import { Cut, band, above } from './cut.js';
import { MK } from './marks.js';
const CELL = 32, COURSE = .21, key = (x, z) => Math.floor(x/CELL)*4096+Math.floor(z/CELL), soft = t => t*t*(3-2*t), GREY = [.62,.61,.58];
export class Fences {
  constructor(d) { this.d = d; this.g = d.g; this.cells = new Map(); this.L = []; for (const q of d.g.quarters?.all || []) if (q.on?.has('ground')) this.come(q); }
  come(q) {
    if (!q.buf || q.lines) return; const own = q.lines = [], add = (x0, y0, x1, y1, h, kind) => { const z0 = -y0, z1 = -y1, L = Math.hypot(x1-x0, z1-z0); if (L < .4) return; const F = { q, x0, z0, L, h, kind, ux:(x1-x0)/L, uz:(z1-z0)/L, nx:-(z1-z0)/L, nz:(x1-x0)/L, open:null, cut:null, c:[] }; own.push(F); const S = new Set(); for (let t = 0; t <= L+CELL/3; t += CELL/3) { const u = Math.min(t, L); S.add(key(x0+F.ux*u, z0+F.uz*u)); } for (const k of S) (this.cells.get(k) || this.cells.set(k, []).get(k)).push(F); F.c = [...S]; };
    const f = q.buf.fn, s = q.buf.hf; if (f) for (let i = 0; i < f.length; i += 6) add(f[i], f[i+1], f[i+2], f[i+3], f[i+4], f[i+5]); if (s) for (let i = 0; i < s.length; i += 5) add(s[i], s[i+1], s[i+2], s[i+3], 2.4, 4);
  }
  go(q) { if (!q.lines) return; const S = new Set(); for (const F of q.lines) { for (const k of F.c) S.add(k); F.cut?.free(true); } for (const k of S) { const l = this.cells.get(k)?.filter(F => F.q !== q); if (l?.length) this.cells.set(k, l); else this.cells.delete(k); } this.L = this.L.filter(O => O.F.q !== q); q.lines = null; }
  /** the ground under a point of a line */
  y(F, u) { return this.g.city.T(F.x0+F.ux*u, F.z0+F.uz*u); }
  /** before a step of the physics: is this car about to go through one? */
  ram(c) { const v = c.v; if (v.mass < 500 || !this.cells.size) return; const a = key(v.x, v.z), b = key(v.x+v.vx*.25, v.z+v.vz*.25), L = this.cells.get(a); if (L) this.look(c, L); if (b !== a) { const M = this.cells.get(b); if (M) this.look(c, M); } }
  look(c, L) {
    const v = c.v, m = v.model; for (const F of L) {
      const dx = v.x-F.x0, dz = v.z-F.z0, d = dx*F.nx+dz*F.nz; if (d > 9 || d < -9) continue; const s = d > 0 ? 1 : -1, vn = -s*(v.vx*F.nx+v.vz*F.nz); if (vn < 2.2) continue; const u = dx*F.ux+dz*F.uz, a = Math.abs(v.fx*F.nx+v.fz*F.nz), b = Math.abs(v.rx*F.nx+v.rz*F.nz), gap = d*s-(a*m.len+b*m.wid)/2, hw = (a*m.wid+b*m.len)/2; if (gap > vn*.018+.06 || gap < -m.len || u+hw < 0 || u-hw > F.L) continue; const K = FENCES[F.kind], E = .5*v.mass*vn*vn, need = K.need*clamp(F.kind < 2 ? F.h : 1, .5, 2); if (E < need || F.open?.some(o => u-hw > o.u0-.15 && u+hw < o.u1+.15 && o.state < 3)) continue;
      const P = this.g.phys, y = this.y(F, clamp(u, 0, F.L)), k = u-hw*.6 < 0 ? .4 : 0, hit = [0, -.6, .6].some(q => { const w = clamp(u+hw*q+k, .05, F.L-.05), x = F.x0+F.ux*w, z = F.z0+F.uz*w, r = P.castN(x+F.nx*s*.5, y+.3, z+F.nz*s*.5, -F.nx*s, 0, -F.nz*s, 1); return r && !r.collider.tag && !r.collider.item && !r.collider.parent(); }); if (!hit || Math.abs(v.y-y) > 1.9) continue;   // a gap for a lane or a path
      const M = K.m*2*hw*(F.kind < 2 ? F.h : 1), v1 = vn*v.mass/(v.mass+M), v2 = Math.sqrt(Math.max(.2, v1*v1-need*.6/v.mass)), J = v.mass*(vn-v2), sx = F.nx*s, sz = F.nz*s; v.body.applyImpulse({ x:sx*J, y:0, z:sz*J }, true); c.hurt = (c.hurt || 0)+Math.max(1, vn-v2); (this.g.cars.ev ||= []).push({ c, dv:Math.max(1, vn-v2), x:v.x, y:v.y+.5, z:v.z, px:v.x-sx*m.len*.5, py:v.y+.55, pz:v.z-sz*m.len*.5, l:[0, .55, (v.fx*sx+v.fz*sz < 0 ? 1 : -1)*m.len/2] });
      this.open(F, u, hw, { dir:-s, v:vn, vx:v.vx, vz:v.vz, by:c === this.g.player.car ? 'player' : c, lorry:v.mass > 3500 }); }
  }
  /** an opening of half width hw at u metres along the line. h = { dir: +1 falls along the normal, v m/s, vx vz, by }; quiet: puts back what was broken before */
  open(F, u, hw, h = {}, quiet) {
    let a = Math.max(0, u-hw-.12), b = Math.min(F.L, u+hw+.12), O = F.open?.find(o => a < o.u1+.5 && b > o.u0-.5); if (a < .45) a = 0; if (b > F.L-.45) b = F.L; if (O) { O.u0 = Math.min(O.u0, a); O.u1 = Math.max(O.u1, b); } else { O = { F, u0:a, u1:b, dir:h.dir || 1, seed:Math.floor(Math.random()*1e6), day:this.d.after?.day ?? 0, state:0, m:[] }; (F.open ||= []).push(O); this.L.push(O); } this.shape(F); if (!quiet) this.fall(F, O, (a+b)/2, h); return O;
  }
  /** what flies, what is heard, what is told */
  fall(F, O, u, h) {
    const g = this.g, d = this.d, K = FENCES[F.kind], x = F.x0+F.ux*u, z = F.z0+F.uz*u, y = this.y(F, u), nx = F.nx*O.dir, nz = F.nz*O.dir, w = O.u1-O.u0, b = d.bits, P = g.particles, o = { vx:(h.vx || 0)*.35, vz:(h.vz || 0)*.35 }, at = { x, y:y+.6, z, k:clamp(.35+(h.v || 6)*.05) };
    if (F.kind < 3) { b.burst(F.kind < 2 ? 'block' : 'brick', F.kind < 2 ? 15 : 4, x, y+.4, z, nx, 0, nz, w, F.kind < 2 ? F.h*.9 : .3, 2.2, CORE[1].c, { ...o, size:F.kind < 2 ? 1.2 : 1, real:true }); if (F.kind < 2) b.burst('brick', 16, x, y+.3, z, nx, 0, nz, w, F.h*.8, 2, CORE[1].c, { ...o, size:.6 }); b.burst('concrete', F.kind < 2 ? 34 : 12, x, y+.4, z, nx, 0, nz, w, F.h*.8, 2.4, MAT.block.col, { ...o, size:1.6 }); P.emit('dust', x+nx*.4, y+.5, z+nz*.4, F.kind < 2 ? 22 : 9, [nx*2, .7, nz*2], 1.5, { w, h:F.h*.7, size:1, c:MAT.block.dust, life:1.6 }); for (const s of [-.3, .35]) g.after(.4, () => d.spill(x+F.ux*s*w+nx*.7, y+.2, z+F.uz*s*w+nz*.7, .7+w*.12, 1, MAT.block.col)); g.sound.event(h.lorry || h.v > 13 ? 'impact.car.stone.big' : 'impact.car.stone', at); }
    if (F.kind === 1 || F.kind === 3) { P.emit('leaf', x, y+.9, z, 26, [nx*2, 1.2, nz*2], 1.6, { w, fall:1 }); if (F.kind === 3) g.sound.event('impact.car.light', at); } if (F.kind === 2 || F.kind === 4) { b.burst('metal', 9, x, y+.8, z, nx, 0, nz, w, F.h*.7, 2, F.kind === 4 ? [.6,.62,.64] : [.17,.18,.18], { ...o, size:1.8 }); P.emit('spark', x, y+.4, z, 10, [nx*2, 1, nz*2], 2.4); g.sound.event('impact.car.metal', at); }
    g.people?.upset?.(x, z); O.log = d.note({ what:'fence', mat:K.mat === 'leaf' ? 'wood' : K.mat === 'metal' ? 'metal' : 'stone', x, y:y+.6, z, nx, nz, k:clamp(.3+w*.08), r:26, value:Math.round(K.value*w), B:g.buildings.at(x-F.nx*4, z-F.nz*4) || g.buildings.at(x+F.nx*4, z+F.nz*4) || null, by:h.by ?? null, how:'car', kind:'fence', w:w/2, h:F.h/2, fence:O }, O.log);
  }
  /** cuts the line anew with all of its openings */
  shape(F) {
    const L = (F.open || []).filter(o => o.state < 3), d = this.d; if (!L.length) { F.cut?.free(); F.cut = null; return; } const C = F.cut ||= new Cut(this.g, F.q, -1, undefined), { ux, uz, nx, nz } = F, o0 = [F.x0, F.z0]; C.pieces = []; C.more = []; const y0 = u => this.y(F, clamp(u, 0, F.L)); C.skip = (a, b, c) => { const X = (a[0]+b[0]+c[0])/3, Z = (a[2]+b[2]+c[2])/3; return Math.max(a[1], b[1], c[1]) < y0((X-F.x0)*ux+(Z-F.z0)*uz)+.10; };
    for (const O of L) { let n = 0; const r = (a, b) => a+(b-a)*hash(O.seed, ++n), a = O.u0, b = O.u1, m = (a+b)/2, w = b-a, ga = y0(a), gb = y0(b), k = (gb-ga)/Math.max(.1, w), lo = Math.min(ga, gb), hi = Math.max(ga, gb), gy = u => ga+k*(u-a), end0 = a <= .01, end1 = b >= F.L-.01;
      if (F.kind < 3) { const top = hi-lo+(F.kind === 2 ? .33 : F.h+.07), out = F.kind === 1 ? .15 : .14, W = .09, q = (p, u, s, y) => p.push([F.x0+ux*u+nx*W*s, y, F.z0+uz*u+nz*W*s]); let pl = 0, pr = 0;
        for (let i = 0, y = 0; y < top; i++, y += COURSE) { const e = Math.min(top, y+COURSE), l = end0 ? -.16 : a-i*.03-(r(0, 1) < .5 ? .205 : 0), R = end1 ? F.L+.16 : b+i*.03+(r(0, 1) < .5 ? .205 : 0); C.pieces.push(above(band(o0, ux, uz, nx, nz, lo+y, lo+e, l, R, l, R, out, out), ux, uz, F.x0*ux+F.z0*uz+a, ga+.03, k));
          for (const [on, u, s, p] of [[!end0, l, 1, pl], [!end1, R, -1, pr]]) if (on) { const c = CORE[1].c.map(v => v*r(.85, 1.15)), Q = []; const y1 = Math.max(lo+y, gy(u)-.02), y2 = lo+e-(e === top && F.kind !== 2 ? .055 : 0); if (y2 > y1) { q(Q, u, s, y1); q(Q, u, -s, y1); q(Q, u, -s, y2); q(Q, u, s, y2); C.more.push({ p:Q, c, l:8 }); } if (i && Math.abs(u-p) > .02) { const up = (u-p)*s < 0, H = lo+y, x0 = up ? u : p, x1 = up ? p : u, T = []; q(T, x0, up ? 1 : -1, H); q(T, x1, up ? 1 : -1, H); q(T, x1, up ? -1 : 1, H); q(T, x0, up ? -1 : 1, H); if (s < 0) T.reverse(); C.more.push({ p:T, c, l:8 }); } } pl = l; pr = R; }
        if (F.kind === 1) C.pieces.push(above(this.piece(band(o0, ux, uz, nx, nz, lo+F.h-.12, hi+F.h+.85, a-.3, b+.3, a-.3, b+.3, .3, .3)), ux, uz, F.x0*ux+F.z0*uz+a, ga+.1, k)); }
      if (F.kind > 1) { // bends over: most in the middle of the opening, nothing any more at the ends
        const side = F.kind === 4 ? 1.15 : .8, foot = F.kind === 2 ? .30 : 0, H = F.kind === 4 ? 2.5 : F.h+.12, A = F.kind === 4 ? 1.49 : 1.40, da = end0 ? 0 : side, db = end1 ? 0 : side, dir = O.dir, sd = O.seed%50, fall = u => soft(clamp(u < a ? 1-(a-u)/side : u > b ? 1-(u-b)/side : 1)), bend = (x, y, z) => { const X = x-F.x0, Z = z-F.z0, u = X*ux+Z*uz, D = X*nx+Z*nz, g = gy(u)+foot, h = y-g; if (h <= 0 && F.kind !== 3) return [x, y, z]; const t = fall(u); if (F.kind === 3) { const s = 1-.78*t; return [x+nx*D*t*.5, g+Math.max(0, h)*s, z+nz*D*t*.5]; } const e = A*t, w = t*(.05*Math.sin(u*3.1+sd)+.03*Math.sin(u*7.7+h*3+sd)), sn = Math.sin(e), cs = Math.cos(e), N = D*cs+dir*h*sn+w*dir, Y = Math.max(h*cs-dir*D*sn+Math.abs(w)*.6, .02); return [x+nx*(N-D), g+Y, z+nz*(N-D)]; };
        const n1 = Math.ceil((w+da+db)/.34); for (let i = 0; i < n1; i++) { const u = a-da+(w+da+db)*i/n1, v = a-da+(w+da+db)*(i+1)/n1, t = F.kind === 3 ? .4 : .16, c = above(band(o0, ux, uz, nx, nz, lo+foot, hi+H, u, v, u, v, t, t), ux, uz, F.x0*ux+F.z0*uz+a, ga+foot+.02, k); c.bend = bend; c.skin = (u+v)/2 < a-.35 || (u+v)/2 > b+.35; C.pieces.push(c); } }
    }
    C.solid(); d.work.push(C.apply(true));
  }
  piece(c) { c.skin = true; return c; }
  /** everything stands again */
  mend(O) { const F = O.F; for (const m of O.m) this.d.marks.fade(m); O.m = []; O.state = 3; F.open = F.open.filter(o => o !== O); this.L = this.L.filter(o => o !== O); this.shape(F); }
  /** barrier tape across an opening, seen from both sides */
  tape(O) { const F = O.F, u = (O.u0+O.u1)/2, w = (O.u1-O.u0)/2+.1, x = F.x0+F.ux*u, z = F.z0+F.uz*u, y = this.y(F, u); for (const s of [-1, 1]) for (const h of [.72, 1.02]) O.m.push(this.d.marks.add(MK.tape, { x:x+F.nx*s*.02, y:y+h, z:z+F.nz*s*.02, nx:F.nx*s, nz:F.nz*s, w, h:.04, roll:.02*s*(h > .9 ? 1 : -1), level:1 })); }
}
