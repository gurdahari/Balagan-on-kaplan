// What an injury leaves on somebody to be seen: a stain, a graze, a bruise, soot, wet clothes, and what is put on top of it: plaster, bandage, plaster cast. Painted by the body shader
// (actors/bodies.js) in the rest pose, so that it moves with skin and clothes; one row of a small table per person. Collar, sling and the like are worn things.
import { THREE, std } from '../render/shared.js';
import { PropGeo } from '../actors/bodies.js';
import { spot } from './body.js';
const ROWS = 48, PER = 6, KIND = { stain:1, graze:2, bruise:3, plaster:4, red:5, soot:6, wet:7, dirt:10, band:8, cast:9 };
// radius in metres of a mark on the face and elsewhere; half the length of a bandage
const SIZE = { stain:[.020,.055], graze:[.03,.085], bruise:[.024,.06], plaster:[.020,.032], red:[.03,.07], soot:[.09,.2], wet:[.2,1.1], dirt:[.03,.11], band:[.022,.062], cast:[.03,.125] };
/** the lines the body shader needs: tables and the painting itself */
export class Marks {
  constructor(B) { this.B = B; this.A = new Float32Array(PER*2*ROWS*4); const t = this.tex = new THREE.DataTexture(this.A, PER*2, ROWS, THREE.RGBAFormat, THREE.FloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; B.un.uMk.value = t; this.own = new Array(ROWS).fill(null); }
  /** the row of somebody; the one who is furthest away gives his up when all are taken */
  row(w, x, z) { let i = this.own.indexOf(w); if (i > 0) return i; let b = 1, bd = -1; for (i = 1; i < ROWS; i++) { const o = this.own[i]; if (!o || o.gone) { b = i; break; } const d = (o.x-x)**2+(o.z-z)**2; if (d > bd) { bd = d; b = i; } } const o = this.own[b], k = o && look(o); if (k) k.mark = 0; this.own[b] = w; return b; }
  free(w) { const i = this.own.indexOf(w), k = look(w); if (i > 0) this.own[i] = null; if (k) k.mark = 0; }
  /** L = [kind, part, side, strength 0..1], the most important first */
  paint(w, sk, L, x, z) {
    if (!L.length) { this.free(w); return; } const r = this.row(w, x, z), A = this.A; let o = r*PER*8; for (let i = 0; i < PER; i++, o += 8) { const m = L[i]; if (!m) { A[o+3] = 0; continue; } const [kind, part, side, k] = m, S = spot(sk, part, side), face = /head|brow|eye|nose|mouth|ear|neck/.test(part), z = SIZE[kind][face ? 0 : 1]*(kind === 'band' || kind === 'cast' ? 1 : .7+.4*k), band = kind === 'band' || kind === 'cast'; A[o] = S.p[0]; A[o+1] = S.p[1]; A[o+2] = S.p[2]; A[o+3] = z; let ax = S.ax; if (kind === 'band' && /head|brow|eye|ear/.test(part)) { ax = [0, .985, -.17]; const h = spot(sk, 'head', side); A[o] = 0; A[o+2] = h.p[2]; A[o+1] = h.p[1]-(part === 'eye' ? .055 : .02); } if (kind === 'cast' && part === 'wrist') { const f = spot(sk, 'fore', side); A[o] = f.p[0]; A[o+1] = f.p[1]; A[o+2] = f.p[2]; } A[o+4] = ax[0]; A[o+5] = ax[1]; A[o+6] = ax[2]; A[o+7] = KIND[kind]+Math.min(.98, band ? face ? .16 : S.r : .1+.85*k); }
    this.tex.needsUpdate = true; const k = look(w); if (k) k.mark = r;
  }
}
const look = w => w.hero ? w.hero.k : w.k;
// ---------------------------------------------------------------------- worn things
const WHITE = [.87,.86,.82], BLUE = [.30,.46,.68], STEEL = [.62,.64,.66], GOLD = [.86,.68,.30], ICE = [.62,.80,.90], ORANGE = [1,.42,.05], LIME = [.80,.95,.10], SILVER = [.80,.82,.84];
const FLAT = {}, GEO = {}; let MAT = null;
/** one of the things above lying or standing on the road by itself */
export function ground(B, name, x, y, z, yaw = 0, k = 1) {
  wearables(B); const G = FLAT[name]; if (!G) return null; if (!GEO[name]) { const g = GEO[name] = new THREE.BufferGeometry(), n = G.count, p = new Float32Array(n*3), q = new Float32Array(n*3), c = new Float32Array(n*3); for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) { p[i*3+j] = G.p[i*4+j]/1000; q[i*3+j] = G.n[i*4+j]/127; c[i*3+j] = Math.pow(G.c[i*4+j]/255, 2.2); } g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setIndex(G.i.slice()); }
  const o = new THREE.Mesh(GEO[name], MAT ||= std({ vertexColors:true, roughness:.55 })); o.position.set(x, y, z); o.rotation.y = yaw; o.scale.setScalar(k); o.castShadow = name !== 'i_glass'; o.receiveShadow = true; return o;
}
/** registers what can be put on somebody: name, place, offset; made here because no pack holds it */
export function wearables(B) {
  const P = B.props; if (P.i_collar) return; const add = (n, f) => { const G = new PropGeo(); f(G); B.prop(n, G); if (/triangle|glass|sand|jaws/.test(n)) FLAT[n] = G; };
  // neck: a stiff ring, higher under the chin
  add('i_collar', G => { G.grid(16, 3, (u, v) => { const a = -u*6.2832, c = Math.cos(a), s = Math.sin(a), r = .072+.006*v; return [s*r, -.045+v*(.062+.018*Math.max(0, c)), c*r*1.05+.006]; }, WHITE); G.grid(16, 1, (u, v) => { const a = -u*6.2832; return [Math.sin(a)*.080, -.018+v*.016, Math.cos(a)*.084+.006]; }, BLUE); });
  // sling: a cloth pouch around the forearm in front of the chest and the band around the neck; L = left arm (their +x)
  for (const [n, m] of [['i_slingL', 1], ['i_slingR', -1]]) add(n, G => { G.grid(9, 5, (u, v) => { const x = m*(.185-u*.30), sag = Math.sin(v*Math.PI); return [x, -.055-.125*v-.035*u*v, .150+.075*sag+.02*(1-u)]; }, BLUE); G.grid(9, 5, (u, v) => { const x = m*(.185-u*.30), sag = Math.sin(v*Math.PI); return [x, -.055-.125*v-.035*u*v, .150-.035*sag+.02*(1-u)]; }, BLUE, 0, true); G.tube([m*-.10, -.06, .165], [m*-.060, .19, .055], .014, .012, BLUE, 0, 6); G.tube([m*.17, -.05, .155], [m*.066, .195, .040], .014, .012, BLUE, 0, 6); G.tube([m*.066, .195, .040], [0, .205, -.075], .012, .012, BLUE, 0, 6); G.tube([0, .205, -.075], [m*-.060, .19, .055], .012, .012, BLUE, 0, 6); });
  // crutch: grip in the fist, cuff around the forearm, rubber foot
  add('i_crutch', G => { G.tube([0, -.82, 0], [0, .02, 0], .011, .011, STEEL, 3, 8); G.tube([0, -.84, 0], [0, -.79, 0], .019, .015, [.06,.06,.06], 0, 8); G.tube([0, 0, -.045], [0, 0, .075], .015, .015, [.08,.08,.09], 0, 8); G.tube([0, .02, 0], [0, .24, -.055], .010, .010, STEEL, 3, 8); G.grid(10, 1, (u, v) => { const a = -2.5+u*5; return [Math.sin(a)*.052, .20+v*.05, -.055+Math.cos(a)*.052]; }, [.10,.10,.11]); });
  add('i_ice', G => { G.dome(0, 0, 0, .062, .030, .050, 0, 3.1416, ICE, 0, 10, 6); });
  add('i_tissue', G => { G.dome(0, 0, 0, .032, .026, .030, 0, 3.1416, WHITE, 0, 7, 4); });
  add('i_mask', G => { G.grid(10, 5, (u, v) => { const a = -1.35+u*2.7, r = .046*(1-.45*v); return [Math.sin(a)*r, .028-.075*v-.01*Math.cos(a), .088+Math.cos(a)*r*(.8+.35*Math.sin(v*2.6))]; }, [.72,.86,.80]); G.tube([.045, .02, .10], [.078, .05, 0], .003, .003, WHITE, 0, 4); G.tube([-.045, .02, .10], [-.078, .05, 0], .003, .003, WHITE, 0, 4); G.dome(0, -.075, .125, .024, .034, .024, 0, 3.1416, [.80,.90,.86], 0, 8, 5); });
  // a rescue blanket around the shoulders, crinkled gold outside
  add('i_foil', G => { G.grid(20, 9, (u, v) => { const a = -.55-u*5.18, c = Math.sin(u*61+v*17)*.010+Math.sin(u*23-v*31)*.008, r = (.17+.115*Math.min(1, v*2.4)+.04*v)+c; return [Math.sin(a)*r*1.18, .165-.02*Math.cos(a)-v*.74-c, Math.cos(a)*r*.86-.01, v*.3]; }, (u, v) => Math.sin(u*71+v*43) > .1 ? GOLD : [.93,.80,.45], 3); });
  // yellow and orange safety vests with grey stripes, open at the front
  for (const [n, C] of [['i_vest', LIME], ['i_vest_o', ORANGE]]) add(n, G => { const skin = (y0, y1, c, d) => G.grid(18, 2, (u, v) => { const a = -.22-u*5.84, y = y0+(y1-y0)*v, q = (y+.42)/.56, w = .172+.030*Math.sin(Math.min(1, q)*2.4)+d; return [Math.sin(a)*w*1.10, y, Math.cos(a)*(w*.80)-.012]; }, c); skin(-.42, .02, C, 0); skin(-.31, -.255, SILVER, .0035); skin(-.17, -.115, SILVER, .0035); for (const m of [1,-1]) { G.grid(5, 7, (u, v) => { const a = v*Math.PI, x = m*(.075+u*.075); return [x, .02+Math.sin(a)*(.135-.045*u), Math.cos(a)*.142-.018]; }, C); G.grid(2, 7, (u, v) => { const a = v*Math.PI, x = m*(.098+u*.034); return [x, .023+Math.sin(a)*(.128+.004), Math.cos(a)*.1455-.018]; }, SILVER); } });
  // things on the ground and in hands
  add('i_triangle', G => { const h = .40, w = .44, y = .06, R = [.85,.06,.04], c = [[-w/2, y], [w/2, y], [0, y+h]]; for (let i = 0; i < 3; i++) { const a = c[i], b = c[(i+1)%3], mx = 0, my = y+h/3, sh = (p, k) => [p[0]+(mx-p[0])*k, p[1]+(my-p[1])*k]; for (const [k0, k1, z, col] of [[0, .26, .006, R], [.05, .20, .011, [1,.25,.12]]]) for (const s of [1, -1]) { const p0 = sh(a, k0), p1 = sh(b, k0), p2 = sh(b, k1), p3 = sh(a, k1), o = G.count; for (const q of [p0, p1, p2, p3]) G.v(q[0], q[1], z*s, 0, 0, s, col, 3); if (s > 0) G.i.push(o, o+1, o+2, o, o+2, o+3); else G.i.push(o, o+2, o+1, o, o+3, o+2); } } for (const s of [1,-1]) G.tube([s*.16, .055, 0], [s*.20, 0, s*.14], .007, .007, STEEL, 0, 5); G.tube([-.13, .055, 0], [-.05, 0, -.17], .007, .007, STEEL, 0, 5); });
  add('i_breath', G => { G.box(0, .02, 0, .062, .13, .032, [.10,.11,.12]); G.box(0, .045, .017, .044, .034, .002, [.35,.75,.45]); G.tube([0, .085, 0], [0, .135, 0], .006, .006, WHITE, 0, 6); });
  add('i_board', G => { G.box(0, 0, 0, .23, .32, .008, [.35,.23,.13]); G.box(0, -.012, .006, .20, .27, .003, WHITE); G.box(0, .14, .010, .09, .03, .012, STEEL, 3); });
  add('i_plate', G => { G.box(0, 0, 0, .52, .115, .006, [.92,.72,.06]); });
  // hydraulic spreader of the fire brigade: body with two handles, two arms
  add('i_jaws', G => { G.tube([0, 0, -.20], [0, 0, .16], .062, .052, [.80,.10,.06], 0, 10); G.tube([0, .02, -.14], [0, .15, -.10], .013, .013, [.08,.08,.08], 0, 6); G.tube([0, .15, -.10], [0, .15, .06], .014, .014, [.08,.08,.08], 0, 6); for (const s of [1,-1]) { G.tube([s*.02, 0, .15], [s*.085, 0, .30], .024, .020, STEEL, 3, 7); G.tube([s*.085, 0, .30], [s*.030, 0, .50], .020, .011, STEEL, 3, 7); } G.tube([0, -.02, -.20], [0, -.10, -.46], .012, .012, [.10,.10,.10], 0, 6); });
  // glass and sand on the road: a flat heap that gets smaller
  add('i_glass', G => { for (let i = 0; i < 46; i++) { const a = i*2.399, r = .16*Math.sqrt(i), x = Math.sin(a)*r, z = Math.cos(a)*r, s = .012+.016*((i*37)%11)/11, h = (i*53)%7*.9; G.grid(1, 1, (u, v) => [x+(u-.5)*s*2*Math.cos(h)-(v-.5)*s*Math.sin(h), .006+.004*((i*13)%5)/5+.006*u, z+(u-.5)*s*2*Math.sin(h)+(v-.5)*s*Math.cos(h)], [.62,.76,.74], 3, true); } });
  add('i_sand', G => { G.dome(0, 0, 0, 1, .045, 1, 0, 1.5708, (u, v) => Math.sin(u*90+v*50) > 0 ? [.66,.55,.38] : [.60,.49,.33], 0, 18, 5); });
}
/** what somebody wears for which treatment: prop, place, offset, slot of the hand that holds it */
export const WORN = { collar:['i_collar', 'head', [0, -.052, .012]], mask:['i_mask', 'head', [0, 0, 0]], foil:['i_foil', 'chest', [0, 0, 0]], slingL:['i_slingL', 'chest', [0, 0, 0]], slingR:['i_slingR', 'chest', [0, 0, 0]] };
