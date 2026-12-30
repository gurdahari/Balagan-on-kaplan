// Small everyday things that are not in the pack of actors/things.js, modelled from simple parts and added to it under their own names, so that they can be held and lie around like all others.
// Same space as the pack: origin = grip of the right hand, +Y towards the thumb, +Z where stretched fingers point, +X out of the palm.
import { THREE } from '../render/shared.js';
import { PropGeo } from '../actors/bodies.js';
const LEATHER = [.36,.22,.13], INK = [.07,.07,.08], STEEL = [.72,.73,.75], PAPER = [.94,.93,.88], GREEN = [.20,.42,.16];
export const GEAR = {
  wallet(p) { p.box(.006, 0, .035, .022, .085, .105, LEATHER); p.box(.0175, .012, .035, .002, .05, .07, [.45,.29,.18]); p.box(.006, .0435, .035, .014, .003, .095, [.75,.78,.55]); },
  phone(p) { p.box(.004, 0, .045, .009, .074, .152, INK); p.box(.0089, 0, .045, .0012, .069, .146, [.16,.30,.44], 3); p.box(-.0015, .02, .1, .003, .024, .03, [.2,.2,.22], 3); },
  keys(p) { for (let i = 0; i < 10; i++) { const a = i/10*6.283, b = (i+1)/10*6.283; p.tube([.002, Math.cos(a)*.016, Math.sin(a)*.016], [.002, Math.cos(b)*.016, Math.sin(b)*.016], .0016, .0016, STEEL, 3, 5, false); } for (const [a, c] of [[-.5, STEEL], [.1, [.78,.62,.25]], [.7, STEEL]]) { const y = Math.sin(a), z = Math.cos(a); p.tube([.002, y*.018, z*.018], [.002, y*.062, z*.062], .0045, .003, c, 3, 5); p.dome(.002, y*.024, z*.024, .003, .011, .011, 0, 3.14, c, 3, 8, 4); } p.box(.004, -.03, -.012, .006, .03, .022, [.85,.25,.2]); },
  tote(p) { p.box(0, -.32, .02, .07, .36, .34, [1,1,1], 1); p.box(.0365, -.31, .02, .002, .16, .18, [.93,.9,.82]); for (const x of [-.03, .03]) { p.tube([x, -.15, -.07], [x*.4, .005, .0], .008, .008, [1,1,1], 1, 5, false); p.tube([x*.4, .005, .0], [x, -.15, .11], .008, .008, [1,1,1], 1, 5, false); } },
  coin(p) { p.tube([0,0,.02], [.0035,0,.02], .0145, .0145, [.80,.72,.48], 3, 16); },
  banknote(p) { p.box(.001, 0, .04, .0012, .071, .145, [.52,.66,.80]); p.box(.0018, 0, .012, .0006, .05, .04, [.36,.50,.70]); },
  leaflet(p) { p.box(.001, .02, .06, .0012, .148, .21, PAPER); for (let i = 0; i < 6; i++) p.box(.0018, .02, .13-i*.022, .0005, .11-(i%3)*.02, .006, i ? [.35,.35,.36] : [.80,.22,.14]); p.box(.0018, .02, -.015, .0005, .11, .035, [.25,.5,.72]); },
  book(p) { p.box(.012, 0, .05, .024, .125, .19, [.96,.94,.88]); for (const x of [-.001, .025]) p.box(x, 0, .05, .003, .132, .197, [1,1,1], 1); p.box(.012, -.065, .05, .028, .003, .197, [1,1,1], 1); p.box(.0268, .01, .07, .0006, .08, .05, [.95,.85,.55]); },
  flower(p) { p.tube([0,-.16,0], [.004,.17,.01], .0025, .002, GREEN, 0, 5); for (let i = 0; i < 8; i++) { const a = i/8*6.283; p.dome(.004+Math.cos(a)*.019, .175, .01+Math.sin(a)*.019, .014, .009, .014, 0, 3.14, [1,1,1], 1, 6, 4); } p.dome(.004, .18, .01, .011, .01, .011, 0, 1.8, [.92,.72,.18], 0, 8, 3); p.box(.018, .03, .0, .035, .002, .016, GREEN); },
  bouquet(p) { p.tube([0,-.17,0], [0,.06,0], .017, .05, [.86,.80,.70], 0, 10); const C = [[.93,.36,.42],[.97,.80,.30],[.96,.95,.93],[.68,.35,.70],[.95,.55,.28]]; for (let i = 0; i < 17; i++) { const a = i*2.4, r = .012*Math.sqrt(i)*1.35, y = .13-r*.8; p.tube([Math.cos(a)*r*.5, .02, Math.sin(a)*r*.5], [Math.cos(a)*r*1.5, y, Math.sin(a)*r*1.5], .002, .002, GREEN, 0, 4, false); p.dome(Math.cos(a)*r*1.5, y+.005, Math.sin(a)*r*1.5, .019, .016, .019, 0, 3.14, C[i%5], 0, 7, 4); } for (let i = 0; i < 9; i++) { const a = i*.7; p.dome(Math.cos(a)*.062, .075, Math.sin(a)*.062, .022, .010, .022, 0, 3.14, GREEN, 0, 6, 3); } },
};
/** PropGeo is in millimetres with the part in the texture coordinate; the pack wants tenths of a millimetre and the material in the alpha of the colour */
function geometry(f) {
  const p = new PropGeo(); f(p); const n = p.count, P = new Int16Array(n*4), N = new Int8Array(n*4), C = new Uint8Array(n*4), T = new Uint16Array(n*2), b = [9,9,9,-9,-9,-9]; for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) { const v = p.p[i*4+k]; P[i*4+k] = Math.round(v*10); N[i*4+k] = Math.round(p.n[i*4+k]); C[i*4+k] = Math.max(0, Math.min(255, p.c[i*4+k])); b[k] = Math.min(b[k], v/1000); b[k+3] = Math.max(b[k+3], v/1000); } C[i*4+3] = Math.round(p.u[i*4+2]/257); T[i*2] = p.u[i*4]; T[i*2+1] = p.u[i*4+1]; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 4)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('aCo', new THREE.BufferAttribute(C, 4, true)); g.setAttribute('aUv', new THREE.BufferAttribute(T, 2, true)); g.setIndex(p.i); return [g, b];
}
/** adds everything of GEAR (or of another table of the same kind) to the pack; what is not in sight costs nothing */
export function gear(T, G = GEAR) {
  for (const name in G) { if (T.items[name]) continue; const [g, box] = geometry(G[name]), z = Math.max(box[3]-box[0], box[4]-box[1], box[5]-box[2]), s = T.B.slot(g, T.mat, T.depth, z > .3, 2); s.o.name = name; s.def = null; s.more = s.far = null; s.d2 = Infinity; s.end2 = Math.min(160, 8+z*170)**2; T.made.set(name, s); T.items[name] = { box, mass:.2, tags:[], lod:[] }; }
}
