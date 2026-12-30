// Bodies for vehicles that no pack holds: fire engine and tow truck are built on the open lorry. Sizes in metres, z forward, the bed of the lorry is 1.15 high and reaches from z -4.45 to 1.40.
import { THREE, std } from '../render/shared.js';
import { PropGeo } from '../actors/bodies.js';
const RED = [.60,.030,.022], DEEP = [.36,.02,.018], WHITE = [.86,.86,.84], GREY = [.46,.48,.50], DARK = [.07,.07,.08], STEEL = [.60,.62,.64], YEL = [.93,.80,.06], LIME = [.72,.90,.10], AMBER = [.95,.55,.03];
let MAT = null, GEO = {}, LAMP = {}, SIGN = null;
const solid = G => { const g = new THREE.BufferGeometry(), n = G.count, p = new Float32Array(n*3), q = new Float32Array(n*3), c = new Float32Array(n*3); for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) { p[i*3+j] = G.p[i*4+j]/1000; q[i*3+j] = G.n[i*4+j]/127; c[i*3+j] = Math.pow(G.c[i*4+j]/255, 2.2); } g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setIndex(G.i.slice()); g.computeBoundingSphere(); return g; };
const BUILD = {
  /** body with shutters, stripe, ladder and hose reel */
  fire(G) {
    const y0 = 1.02, y1 = 2.62, z0 = -4.44, z1 = 1.34, w = 2.34, mid = (z0+z1)/2; G.box(0, (y0+y1)/2, mid, w, y1-y0, z1-z0, RED); G.box(0, y1+.03, mid, w-.10, .06, z1-z0-.10, GREY); G.box(0, .86, mid, w-.06, .34, z1-z0-.5, DEEP);
    for (const s of [1, -1]) { for (let k = 0; k < 3; k++) { const z = z0+.95+k*1.62; G.box(s*(w/2+.004), 1.80, z, .03, 1.18, 1.42, GREY); for (let i = 0; i < 13; i++) G.box(s*(w/2+.022), 1.25+i*.09, z, .012, .070, 1.36, STEEL); G.box(s*(w/2+.034), 1.24, z, .02, .035, .5, DARK); } G.box(s*(w/2+.010), 1.115, mid, .03, .13, z1-z0-.04, YEL); G.box(s*(w/2+.014), 1.115, mid, .032, .035, z1-z0-.04, WHITE); }
    for (let k = 0; k < 8; k++) for (const s of [1, -1]) { const x = s*(.10+k*.14); if (x > w/2 || x < -w/2) continue; G.grid(1, 1, (u, v) => [x+(u-.5)*.13+(v-.5)*-s*.34, 1.10+v*.34, z0-.012], k%2 ? RED : LIME, 0, true); } G.box(0, 1.98, z0-.01, 1.5, 1.0, .03, GREY); for (let i = 0; i < 11; i++) G.box(0, 1.53+i*.09, z0-.028, 1.42, .070, .012, STEEL);
    for (const s of [-.62, -.26]) G.tube([s, y1+.18, z0+.3], [s, y1+.18, z1-.1], .028, .028, STEEL, 0, 6); for (let i = 0; i < 15; i++) G.tube([-.62, y1+.18, z0+.5+i*.36], [-.26, y1+.18, z0+.5+i*.36], .015, .015, STEEL, 0, 5, false); G.box(.46, y1+.20, -1.9, .62, .28, 2.0, DEEP); G.tube([.26, y1+.24, -.4], [.72, y1+.24, -.4], .22, .22, [.72,.52,.10], 0, 12); G.box(0, 2.74, 2.55, 1.50, .05, .34, DARK);
  },
  /** headboard, winch, deck and the two ramps at the back */
  tow(G) {
    const w = 2.36, y = 1.17; G.box(0, y-.03, -1.52, w, .07, 5.86, STEEL); for (const s of [1, -1]) { G.box(s*(w/2-.03), y+.05, -1.52, .06, .12, 5.86, AMBER); G.box(s*.62, y+.012, -1.5, .42, .018, 5.7, GREY); for (let i = 0; i < 9; i++) G.box(s*(w/2+.006), y+.05, -4.2+i*.66, .02, .09, .30, i%2 ? DARK : AMBER); G.tube([s*1.06, y, 1.30], [s*1.06, y+1.24, 1.30], .045, .045, AMBER, 0, 8); }
    G.tube([-1.06, y+1.24, 1.30], [1.06, y+1.24, 1.30], .045, .045, AMBER, 0, 8); G.tube([-1.06, y+.62, 1.30], [1.06, y+.62, 1.30], .032, .032, AMBER, 0, 8); G.box(0, y+.18, .98, .62, .30, .40, DARK); G.tube([-.24, y+.20, .98], [.24, y+.20, .98], .11, .11, STEEL, 0, 12); G.box(0, 2.74, 2.55, 1.30, .05, .30, DARK);
  },
};
/** the two ramps, lying down: they hang on the edge of the deck */
const ramps = G => { for (const s of [1, -1]) { G.box(s*.62, 0, -.93, .40, .05, 1.86, STEEL); for (let i = 0; i < 9; i++) G.box(s*.62, .032, -.12-i*.2, .38, .015, .03, DARK); } };
const LAMPS = { fire:[[[-.50, 2.83, 2.55, .44, .13, .26], [.50, 2.83, 2.55, .44, .13, .26], [-1.05, 2.70, -4.40, .16, .12, .10], [1.05, 2.70, -4.40, .16, .12, .10]], 0x1238ff], tow:[[[-.42, 2.82, 2.55, .36, .12, .24], [.42, 2.82, 2.55, .36, .12, .24], [0, 2.50, 1.30, .22, .12, .12]], 0xff8a00] };
/** plain lettering, white on red */
function sign() { if (SIGN) return SIGN; const c = document.createElement('canvas'); c.width = 512; c.height = 96; const x = c.getContext('2d'); x.fillStyle = '#a01210'; x.fillRect(0, 0, 512, 96); x.fillStyle = '#f4f1ea'; x.font = '700 62px "Heebo","Arial Hebrew",Arial,sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.direction = 'rtl'; x.fillText('כבאות והצלה  102', 256, 52); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return SIGN = std({ map:t, roughness:.5 }); }
/** a group to hang into the detailed view of the lorry; blink(k) = 0..1 for its lamps */
export function rig(kind) {
  MAT ||= std({ vertexColors:true, roughness:.45 }); if (!GEO[kind]) { const G = new PropGeo(); BUILD[kind](G); GEO[kind] = solid(G); } const g = new THREE.Group(), m = new THREE.Mesh(GEO[kind], MAT); m.castShadow = m.receiveShadow = true; g.add(m); const [B, col] = LAMPS[kind], L = [0, 1].map(() => new THREE.MeshStandardMaterial({ color:0x101014, emissive:col, emissiveIntensity:.15, roughness:.3 }));
  B.forEach(([x, y, z, w, h, d], i) => { const o = new THREE.Mesh(LAMP.g ||= new THREE.BoxGeometry(1, 1, 1), L[i%2]); o.position.set(x, y, z); o.scale.set(w, h, d); g.add(o); }); if (kind === 'tow') { if (!GEO.ramp) { const G = new PropGeo(); ramps(G); GEO.ramp = solid(G); } const r = new THREE.Mesh(GEO.ramp, MAT); r.castShadow = true; r.position.set(0, 1.17, -4.44); g.add(r); g.ramp = k => { r.rotation.x = 1.57-k*k*(3-2*k)*2.25; }; g.ramp(0); } if (kind === 'fire') for (const s of [1, -1]) { const o = new THREE.Mesh(LAMP.p ||= new THREE.PlaneGeometry(2.3, .30), sign()); o.position.set(s*1.186, 2.50, -.6); o.rotation.y = s*Math.PI/2; g.add(o); } g.blink = (t, on) => { const a = on ? (t*2.6%1 < .5 ? 1 : 0) : .5; L[0].emissiveIntensity = on ? .15+a*7 : .15; L[1].emissiveIntensity = on ? .15+(1-a)*7 : .15; }; g.free = () => { for (const l of L) l.dispose(); g.removeFromParent(); }; return g;
}
