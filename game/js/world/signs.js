// Every text on the street: letters from one distance-field picture (tools/signs/letters.py), sharp at every distance, one draw call per block of the city.
// A sign is a board (box) plus letters; both are instances. Styles of letters: 0 foil on a light box, 1 painted, 2 raised letters, 3 neon, 4 lit letters, 5 letters with light behind them.
// Far away the letters of a board grow until they fill it and the small line below them goes (`grow`), so a name stays readable; on the small presets letters are drawn on the finished picture (`Q.crisp`, renderer.over).
import { THREE, U, Q, V, GRADE, std } from '../render/shared.js';
import { hash, loadJSON, loadBitmap, clamp } from '../core/util.js';
import { KINDS, PAL, NEON, LOOK } from '../../data/shops.js';
import { BRANDS } from '../../data/brands.js';
import { FRONTS } from '../../data/fronts.js';
import { PAPER, BIG, WORD, GLOW, CHALK } from '../../data/windows.js';
import { HOURS, SHABBAT } from '../../data/rooms.js';
let A = null, tex = null, L = null, texL = null, X = null; const M = {};                // L = marks of the real brands: one picture, colour and distance to the edge (tools/signs/mark.py); X = sheets of the logos of single shops (tools/signs/sheet.py), each loaded only while one of its boards is in view
const page = typeof document !== 'undefined';                                 // the maker of quarters works without a page: it needs only the measures of the letters
export const signsReady = Promise.all([loadJSON('assets/tex/letters.json'), page && loadBitmap('assets/tex/letters.webp')]).then(([j, b]) => {
  for (const f in j.fonts) { const g = j.fonts[f], h = c => g[c] ? (g[c][4]-2*j.pad-1)/j.em : .7; M[f] = { g, he:h('ה'), up:h('E') }; } A = j; if (!b) return;
  const cv = document.createElement('canvas'); cv.width = j.w; cv.height = j.h; const x = cv.getContext('2d', { willReadFrequently:true }), d = new Uint8Array(j.w*j.h), S = 512; x.drawImage(b, 0, 0); for (let y = 0; y < j.h; y += S) { const p = x.getImageData(0, y, j.w, Math.min(S, j.h-y)).data, o = y*j.w; for (let i = 0, n = p.length/4; i < n; i++) d[o+i] = p[i*4]; }
  tex = new THREE.DataTexture(d, j.w, j.h, THREE.RedFormat, THREE.UnsignedByteType); tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter; tex.generateMipmaps = true; tex.anisotropy = 8; tex.needsUpdate = true;
}).catch(e => console.warn('letters', e));
export const marksReady = Promise.all([loadJSON('assets/tex/brands.json'), page && loadBitmap('assets/tex/brands.webp'), loadJSON('assets/tex/logos.json').catch(() => null)]).then(([j, b, x]) => { X = x;
  if (b) { texL = new THREE.Texture(b); texL.colorSpace = THREE.SRGBColorSpace; texL.flipY = false; texL.generateMipmaps = true; texL.minFilter = THREE.LinearMipmapLinearFilter; texL.anisotropy = 8; texL.needsUpdate = true; } L = j;
}).catch(e => console.warn('brands', e));
const cellX = (id, first) => { if (!X || !id) return null; const f = X.sheets[first]?.cells[id]; if (f) return [first, f]; for (const n in X.sheets) { const c = X.sheets[n].cells[id]; if (c) return [n, c]; } return null; };
/** how the board of a single shop looks: the ground of its own logo picture; field = the picture fills the board. id = cell of a sheet of logos */
export function face(id) { const c = BRANDS.real && cellX(id)?.[1]; return c ? { id, logo:id, board:c[4], ink:c[5], field:!!c[6], thin:!c[6] && c[7] < 50, sign:'box', single:true, sheet:true } : null; }
/** the logo a shop of the street shows on its own page (tools/signs/street.py), as the look of its front; the kind of sign differs from shop to shop */
function street(u) { const k = X?.names && (X.names[BRANDS.norm(u.he)] || X.names[BRANDS.norm(u.en)]), c = k && face(k); if (!c) return null; let h = 7; for (const q of k) h = h*31+q.charCodeAt(0) >>> 0; const r = h%100, pale = lum(hx(c.board)) > .75; return { ...c, word:u.he || u.en, sign:c.field ? 'box' : r < 45 ? 'box' : r < 75 ? 'panel' : pale && r < 88 ? 'panel' : 'letters', blade:h%3 === 0 }; }
const LOGO = { all:{}, blank:null,                                            // textures of the sheets: come with the first board that is drawn, go a minute after the last one
  of(name) { return this.all[name] ||= { u:{ value:this.blank ||= new THREE.DataTexture(new Uint8Array(4), 1, 1) }, t:0, on:0 }; },
  use(name) { const o = this.of(name); o.t = performance.now(); if (o.on) return; o.on = 1; this.tick ||= setInterval(() => { const now = performance.now(); for (const k in this.all) { const q = this.all[k]; if (q.on === 2 && now-q.t > 6e4) { q.u.value.dispose(); q.u.value = this.blank; q.on = 0; } } }, 15e3);
    const half = (Q.detail ?? 1) < .6, j = X.sheets[name]; loadBitmap(`assets/tex/${/\d_/.test(name) ? 'q/' : 'logos_'}${name}.webp`, half ? { resizeWidth:j.w/2, resizeHeight:j.h/2, resizeQuality:'high' } : undefined).then(b => { const t = new THREE.Texture(b); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8; t.needsUpdate = true; o.u.value = t; o.on = 2; }).catch(e => { console.warn('logos', name, e); o.on = 3; }); } };
/** the look of a real shop, or null: u = { he, en, real } */
const looks = new Map();
export function look(u) { if (!u.real) return null; const k = u.he+'|'+u.en; let r = looks.get(k); if (r === undefined) { const id = BRANDS.of(u.he, u.en); r = id ? { id, ...BRANDS.list[id] } : street(u) || FRONTS.of(u.he, u.en); looks.set(k, r); } return BRANDS.real ? r : null; }
/** names on the signs: with BRANDS.real = false a real brand gets its invented name */
export const names = u => { if (BRANDS.real || !u.real) return u; const p = BRANDS.list[BRANDS.of(u.he, u.en)]?.plain; return p ? { ...u, he:p[0], en:p[1] } : u; };
const FAT = { bellefair:.10, amatic:.10, gveret:.11, solitreo:.09, assistant:.08, miriam:.05, frank:.03, karantina:.02 };   // thin fonts get thicker letters
const HE = /[\u0590-\u05FF]/, LA = /[A-Za-z0-9\u00C0-\u024F]/, MIR = { '(':')', ')':'(', '/':'\\' };
/** characters in the order they stand from left to right */
export function visual(s) {
  const c = [...s]; if (!HE.test(s)) return c; const n = c.length, L = c.map(k => HE.test(k) ? 1 : LA.test(k) ? 2 : 0); for (let i = 0; i < n; i++) if (!L[i]) { let a = i-1, b = i+1; while (b < n && !L[b]) b++; L[i] = a >= 0 && L[a] === 2 && b < n && L[b] === 2 ? 2 : 1; }
  const o = []; for (let i = n-1; i >= 0;) { if (L[i] === 2) { let j = i; while (j > 0 && L[j-1] === 2) j--; for (let q = j; q <= i; q++) o.push(c[q]); i = j-1; } else { o.push(MIR[c[i]] && c[i] !== '/' ? MIR[c[i]] : c[i]); i--; } } return o;
}
const cache = new Map();
/** letters of one line in em: { w, q:[x, y of the upper edge, w, h, atlas x y w h ...] } */
export function line(font, s) {
  const k = font+s; let r = cache.get(k); if (r) return r; const F = M[font]?.g || {}, B = M.heebo.g, q = []; let x = 0; for (const c of font === 'icon' ? [s] : visual(s)) { const g = F[c] || B[c]; if (!g) continue; if (g.length > 1) q.push(x+g[5]/1000, g[6]/1000, g[3]/A.em, g[4]/A.em, g[1], g[2], g[3], g[4]); x += g[0]/1000; } cache.set(k, r = { w:x, q }); return r;
}
const SOLID = [839/2048, 18/1536, .5/2048, .5/1536];                          // a spot of the letter picture that is full
// panes of the fronts of the kit (metres of the module, tools/facades/kit_door.py): the one beside the door carries the opening hours
const PANES = { shop_glass_a:{ door:[-.485,.445,.438,2.575], panes:[[-1.455,.445,-.515,2.575],[-.485,.445,.438,2.575]] }, shop_glass_b:{ door:[.58,.14,1.46,2.68], panes:[[-1.46,.14,-.58,2.68],[.58,.14,1.46,2.68]] }, shop_wood:{ door:[.53,.65,1.0,2.10], panes:[[-1.01,.65,-.57,2.10],[1.04,.65,1.5,2.10]] } }; PANES.shop_glass_f = PANES.shop_glass_c = PANES.shop_glass_e = PANES.shop_glass_m = PANES.shop_glass_b;
const FIELD = new Set('cafecafe lehamim shilav steimatzky holmesplace mobicell superpharm pelephone golda bug'.split(' '));   // marks with a ground of their own: they keep their colours on the glass
const FILM = /^(market|pharm|electro|bank|home|print)$/;                       // large shops with a band of coloured film on the glass
const LIT = { box:0, letters:4, halo:5, panel:1, neon:3, awning:1 };          // kind of sign -> style of its letters
const lum = c => c[0]*.3+c[1]*.6+c[2]*.1;
const hx = s => { const v = parseInt(s.slice(1), 16); return [v>>16&255, v>>8&255, v&255].map(c => Math.pow(c/255, 2.2)); };
export class Signs {
  constructor(sheet = null) { this.b = []; this.t = []; this.p = []; this.sheet = sheet; }   // boards, letters and marks, small print on the windows; sheet = the one sheet of logos this collection uses (the first logo decides)
  static get ok() { return !!A; }
  /** the sheet of a quarter of the city, if one of its shops has its own logo */
  static sheet(key) { return X?.sheets[key] ? key : null; }
  /** board: x y z = middle of its lower edge on the wall; st 0 light box, 1 panel with lamps above, 2 dark metal, 8 = hangs across the pavement; glow = colour of the letters */
  board(x, y, z, yaw, w, h, d, col, st, glow = [0,0,0], tilt = 0) { this.b.push(x, y, z, yaw, w, h, d, st, ...col, tilt, ...glow, 0); }
  /** one line of text in the plane of a board: u v = middle and base line in metres from the middle of the lower edge, H = height of the letters */
  text(P, font, s, u, v, H, max, col, st) {
    const L = line(font, s), m = M[font] || M.heebo, he = HE.test(s); let em = font === 'icon' ? H : H/(he ? m.he : m.up); if (L.w*em > max) em = max/L.w; const cap = font === 'icon' ? em*.8 : em*(he ? m.he : m.up), [x, y, z, yaw, o, tilt = 0] = P, c = Math.cos(yaw), k = Math.sin(yaw), q = L.q, X0 = u-L.w*em/2, ct = Math.cos(tilt), kt = Math.sin(tilt);
    for (let i = 0; i < q.length; i += 8) { const w = q[i+2]*em, h = q[i+3]*em, X = X0+q[i]*em+w/2, Y0 = v+q[i+1]*em-h/2, Y = Y0*ct+o*kt, O = o*ct-Y0*kt; this.t.push(x+X*c+O*k, y+Y, z-X*k+O*c, yaw, w, h, st, FAT[font] || 0, q[i+4]/A.w, q[i+5]/A.h, q[i+6]/A.w, q[i+7]/A.h, ...col, tilt, 0, 0, 1, cap); } return L.w*em;
  }
  /** plain rectangle in the plane of the letters (paper, sticker): u v = middle and lower edge */
  rect(P, u, v, w, h, col, st = 1) { const [x, y, z, yaw, o] = P, C = Math.cos(yaw), S = Math.sin(yaw); this.t.push(x+u*C+o*S, y+v+h/2, z-u*S+o*C, yaw, w, h, st, 0, ...SOLID, ...col, 0, 0, 0, 1, 9); }
  /** folding board on the pavement, two sides with chalk letters: L = lines, the first one large */
  chalk(x, y, z, yaw, L, frame = [.16,.09,.05]) {
    const t = .20; for (const a of [yaw, yaw+Math.PI]) { const c = Math.cos(a), k = Math.sin(a), X = x+k*.21, Z = z+c*.21; this.board(X-k*.02, y+.02, Z-c*.02, a, .58, .98, .02, frame, 2, undefined, t); this.board(X, y+.10, Z, a, .50, .82, .006, [.022,.026,.024], 2, undefined, t); const P = [X, y+.10, Z, a, .010, t]; let v = .60; L.forEach((s, i) => { this.text(P, i ? 'gveret' : 'amatic', s, 0, v, i ? .062 : .105, .44, i ? [.80,.78,.70] : [.95,.86,.55], 1); v -= i ? .125 : .16; }); }
  }
  /** the mark of a brand in the plane of a board: u v = middle and lower edge, H = height, max = widest; returns its width (0 = there is none). flat = only its shape, in the colour col */
  logo(P, id, u, v, H, max, st, col = [1,1,1], flat = false) {
    let c = L?.cells[id], j = L, two = 0; if (!c) { const q = cellX(id, this.sheet); if (!q || this.sheet && this.sheet !== q[0]) return 0; this.sheet = q[0]; j = X.sheets[q[0]]; c = q[1]; two = 64; } const p = L.pad, [X0, Y, w, h] = c, [x, y, z, yaw, o] = P, k = Math.min(H/h, max/w), C = Math.cos(yaw), S = Math.sin(yaw);
    this.t.push(x+u*C+o*S, y+v+H/2, z-u*S+o*C, yaw, (w+2*p)*k, (h+2*p)*k, st+(flat ? 48 : 16)+two, 0, (X0-p)/j.w, (Y-p)/j.h, (w+2*p)/j.w, (h+2*p)/j.h, ...col, 0, 0, 0, 1, h*k*.7); return w*k;
  }
  /** the letters and marks written on a board since number i may grow with the distance until they fill it: W wide, h high; a line much smaller than the largest one disappears instead */
  grow(P, i, W, h) {
    const t = this.t, [x, y, z, yaw] = P, C = Math.cos(yaw), S = Math.sin(yaw); let H = 0, a = 1e9, b = -1e9, c = 1e9, d = -1e9; for (let k = i; k < t.length; k += 20) H = Math.max(H, t[k+19]); const big = k => t[k+19] > H*.55;
    for (let k = i; k < t.length; k += 20) if (big(k)) { const u = (t[k]-x)*C-(t[k+2]-z)*S, v = t[k+1]-y, w = t[k+4]*.42; a = Math.min(a, u-w); b = Math.max(b, u+w); c = Math.min(c, v-t[k+5]*.36); d = Math.max(d, v+t[k+5]*.36); }
    const g = Math.max(1, Math.min(1.7, W/2/Math.max(-a, b, .01), h*.80/(d-c))), m = (c+d)/2, f = g > 1.01 ? (h/2-m*g)/(1-g) : m; for (let k = i; k < t.length; k += 20) { if (!big(k)) { t[k+18] = 0; continue; } t[k+16] = (t[k]-x)*C-(t[k+2]-z)*S; t[k+17] = t[k+1]-y-f; t[k+18] = g; }
  }
  static hex(s) { return hx(s); }
  static has(id) { return !!(L?.cells[id] || cellX(id)); }
  /** height to width of a mark */
  static ratio(id) { const c = L?.cells[id] || cellX(id)?.[1]; return c ? c[2]/c[3] : 0; }
  /** the sign of a real shop as it stands in the street (data/brands.js); s as in shop() */
  brand(s, b) {
    const g = hx(b.board), ink = hx(b.ink), k = b.sign, P = [s.x, s.y, s.z, s.yaw, s.z1+.012], dim = k === 'letters' && lum(ink) < .14 && lum(g) > .3, lt = dim ? 5 : LIT[k] ?? 2, W = s.w-.24;   // dark letters on a light ground do not shine themselves: light behind them and lamps over the board
    if (k === 'box') this.board(s.x, s.y, s.z, s.yaw, s.w, s.h, s.z1, g, 0); else if (k === 'panel' || dim) this.board(s.x, s.y, s.z, s.yaw, s.w, s.h, s.z1, g, 1); else if (k !== 'glass' && k !== 'awning') this.board(s.x, s.y, s.z, s.yaw, s.w, s.h, s.z1, g, 2, k === 'neon' ? ink : k === 'halo' ? [1,.78,.48] : [0,0,0]);
    if (k !== 'glass' && k !== 'awning') { const i = this.t.length; this.mark(P, b, s.h, W, lt, ink); this.grow(P, i, W, s.h); }
    if (s.blade) { const [x, y, z, yaw] = s.blade, Y = yaw+Math.PI/2, m = b.sym || b.logo, r = Signs.ratio(m) || 2.2, w = r > 1.6 ? .86 : .62, h = r > 1.6 ? .44 : .62; this.board(x, y, z, Y, w, h, .10, g, 8); for (const [a, o] of [[Y, .102], [Y+Math.PI, .002]]) { const Q = [x, y, z, a, o]; if (!m || !this.logo(Q, m, 0, h*.14, h*.72, w*.84, 0, b.mono ? ink : [1,1,1])) this.text(Q, b.font || 'heebo', b.word, 0, h*.36, h*.34, w*.84, ink, k === 'neon' ? 3 : 0); } }
  }
  /** folding board for a shop without tables outside, at the edge of its front */
  easel(x, y, z, yaw, u) { const T = CHALK[u.kind] || CHALK.any, i = Math.floor(hash(u.id*3+1, 77)*T.length); if (A) this.chalk(x, y, z, yaw, T[i], hash(u.id, 78) < .5 ? undefined : [.03,.03,.035]); }
  /** letters or a mark on a wall without a shop (data/wallsigns.js); x y z = middle of the lower edge */
  wall(x, y, z, yaw, b) {
    if (!A) return; const ink = hx(b.ink || '#ffffff'), lt = LIT[b.sign] ?? 4, H = b.H, max = b.w || 20, W = b.logo ? Math.min(max, H*(Signs.ratio(b.logo) || 1)) : Math.min(max, line(b.font || 'heebo', b.word).w*H/(HE.test(b.word) ? M[b.font || 'heebo'].he : M[b.font || 'heebo'].up)), d = b.board ? .14 : .05, P = [x, y, z, yaw, d+.012];
    if (b.board) this.board(x, y-H*(b.word2 ? .95 : .4), z, yaw, W+H*1.1, H*(b.word2 ? 2.2 : 1.7), d, hx(b.board), b.sign === 'box' ? 0 : b.sign === 'panel' ? 1 : 2, b.sign === 'neon' ? ink : [0,0,0]);
    if (b.logo) this.logo(P, b.logo, 0, 0, H, max, lt, b.mono ? ink : [1,1,1]); else this.text(P, b.font || 'heebo', b.word, 0, 0, H, max, ink, lt); if (b.word2) this.text(P, b.font2 || 'assistant', b.word2, 0, -H*.62, H*.40, W, ink, lt);
  }
  /** what stands on the board: the mark, the mark with the word beside it (sub), or only the word */
  mark(P, b, h, W, lt, ink) {
    const f = b.font || 'heebo', he = HE.test(b.word || ''), c = b.mono ? ink : [1,1,1]; if (b.sheet) { const r = Signs.ratio(b.logo), H = b.field ? h*.97 : Math.min(h*(r < 1.6 ? .90 : r < 3 ? .82 : r < 5 ? .72 : .62), W*.92/r); return this.logo(P, b.logo, 0, (h-H)/2, H, W, lt, c); } if (Signs.has(b.logo) && !b.sub) { const H = h*(b.word && Signs.ratio(b.logo) < 2.6 ? .76 : .60), w = Math.min(W, H*Signs.ratio(b.logo)), q = w/Signs.ratio(b.logo); return this.logo(P, b.logo, 0, (h-q)/2, q, W, lt, c); }
    if (!Signs.has(b.logo)) {
      const two = b.word2, a = b.icon ? h*.72 : 0, H = h*(two ? .40 : .44), y = h*(two ? .43 : .28), t = this.text(P, f, b.word || b.he || b.en, -a/2, y, H, W-a, ink, lt); if (a) this.text(P, 'icon', b.icon, Math.min(t, W-a)/2+h*.10, h*.16, h*.68, 9, b.ink2 ? hx(b.ink2) : ink, lt);
      if (two) this.text(P, 'assistant', two, -a/2, h*.14, h*.15, W*.9, b.ink2 && (b.single || lum(hx(b.ink2)) > .02) ? hx(b.ink2) : ink, lt === 3 ? 4 : lt); return t;
    } const H = h*.42, a = h*.70*Signs.ratio(b.logo), w = Math.min(line(f, b.word).w*H/(he ? M[f].he : M[f].up), W-a-h*.3), T = a+h*.22+w, side = he ? 1 : -1;
    this.logo(P, b.logo, side*(T-a)/2, h*.15, h*.70, W, lt, c); return this.text(P, f, b.word, -side*(T-w)/2, h*.29, H, w, ink, lt);
  }
  /** a shop sign above a front. s = { x y z (middle, lower edge, wall) yaw w h z1, u:{ kind, he, en, real, id }, kit, off, blade } */
  shop(s) {
    if (!A) return; if (s.br) return this.brand(s, s.br); const u = names(s.u), K = KINDS[u.kind] || KINDS.home, r = i => hash(u.id*31+7, i), pick = (a, i) => a[Math.floor(r(i)*a.length)], main = u.he && (!u.en || !u.real || r(1) < .72) ? u.he : u.en || u.he, sub = main === u.he ? u.en : u.he, font = pick(K.f, 2), night = K.late > .6, late = K.dine || u.kind === 'bar';
    const V = LOOK[u.kind]; let [bg, fg] = pick(V?.c || PAL, 3).map(hx), st = r(4); const [m0, m1, m2] = V?.m || [.3,.3,.2], mode = u.kind === 'rent' ? 'plain' : late && r(13) < (V?.neon ?? .2) ? 'neon' : st < m0 ? 'box' : st < m0+m1 ? 'panel' : st < m0+m1+m2 ? 'raised' : 'halo';
    const P = [s.x, s.y, s.z, s.yaw, s.z1+.012], W = mode === 'plain' ? s.w*.62-.12 : s.w-.16; let lt = 0; if (mode === 'plain') { this.board(s.x, s.y, s.z, s.yaw, s.w*.62, s.h*.9, s.z1, hx('#f6f4ee'), 1); fg = hx('#c0201b'); lt = 1; }
    else if (mode === 'neon') { bg = hx(pick(['#141416','#1d1a18','#10201c','#241318'], 5)); fg = hx(pick(NEON, 6)); this.board(s.x, s.y, s.z, s.yaw, s.w, s.h, s.z1, bg, 2, fg); lt = 3; }
    else if (mode === 'box') { this.board(s.x, s.y, s.z, s.yaw, s.w, s.h, s.z1, bg, s.off ? 1 : 0); lt = s.off ? 1 : 0; }
    else if (mode === 'panel') { this.board(s.x, s.y, s.z, s.yaw, s.w, s.h, s.z1, bg, 1); lt = 1; }
    else { this.board(s.x, s.y, s.z, s.yaw, s.w, s.h, s.z1, V ? bg : mode === 'halo' ? hx(pick(['#26282b','#3a332c','#e9e4d8','#5b5f5e'], 7)) : hx(pick(['#d9d4c8','#2a2c2f','#efece4','#4b3a2c','#8c8f8e'], 7)), 2, mode === 'halo' ? [1,.78,.48] : [0,0,0]); const dark = this.b[this.b.length-8] < .2; if (!V) fg = mode === 'halo' ? (dark ? hx('#efe9dc') : hx('#2b2420')) : dark ? hx(pick(['#f3efe6','#e9b949','#e8e6e2','#ff8d5c'], 8)) : hx(pick(['#1c1c1e','#8a1f1b','#1c4a3a','#1d3557'], 8)); lt = mode === 'halo' ? 5 : s.off || !night ? 2 : 4; }
    const two = sub && sub !== main && s.h > .3, ic = r(9) < .30 && A.icons[u.kind] && s.w > 2.2, H = s.h*(two ? .47 : .60), wI = ic ? s.h*.95 : 0, side = r(10) < .5 ? -1 : 1, um = -side*wI/2, mx = W-wI-.12, i0 = this.t.length; const wt = this.text(P, font, main, um, two ? s.h*.40 : s.h*.21, H, mx, fg, lt, u.id); if (two) this.text(P, HE.test(sub) ? 'assistant' : font === 'karantina' || font === 'amatic' ? 'heebo' : 'assistant', HE.test(sub) ? sub : sub.toUpperCase(), um, s.h*.13, s.h*.165, mx*.86, fg, lt === 3 ? 4 : lt, u.id); if (ic) this.text(P, 'icon', A.icons[u.kind], um+side*(Math.min(wt, mx)/2+wI*.62), s.h*.16, s.h*.70, 9, fg, lt, u.id); this.grow(P, i0, W-.10, s.h);
    if (s.blade) { const [x, y, z, yaw] = s.blade, sq = .62, bl = lt === 3 || r(11) < .5 ? hx(pick(['#141416','#1c2b26','#2a1416'], 12)) : bg, li = bl === bg ? (lt === 4 ? 0 : lt) : 3, col = li === 3 ? hx(pick(NEON, 6)) : fg, Y = yaw+Math.PI/2; this.board(x, y, z, Y, sq, sq, .09, bl, li === 3 ? 10 : 8, li === 3 ? col : [0,0,0]); for (const [a, o] of [[Y, .092], [Y+Math.PI, .002]]) { const Q = [x, y, z, a, o]; this.text(Q, 'icon', A.icons[u.kind] || 'storefront', 0, sq*.40, sq*.42, 9, col, li); this.text(Q, font, main.length < 13 ? main : K.w, 0, sq*.14, sq*.17, sq*.86, col, li); } }
  }
  /** what is stuck on the glass of one front of the kit: opening hours beside the door, a sheet of paper, large words, the mark of the brand. P = its foot in the middle and the plane of the glass, sx sy = its scale, i = bay of the shop */
  window(P, front, sx, sy, u, br, i) {
    const G = typeof front === 'string' ? PANES[front] : front; if (!A || !G?.panes.length || u.kind === 'rent') return; const own = this.t; this.t = this.p; const r = k => hash(u.id*17+k, 60+i), white = [.90,.90,.88], q = (p, k) => (p[0]+(p[2]-p[0])*k)*sx, wide = p => (p[2]-p[0])*sx, D = G.door, he = s => HE.test(s) ? 'heebo' : 'assistant'; let line = (s, x, y, H, max, col = white, st = 1) => this.text(P, he(s), s, x, y*sy, H, max, col, st);
    if (i === 0) {   // opening hours, true ones: the doors of the rooms keep them too
      const H = HOURS[u.kind] || [9, 20], t = h => { h %= 24; return String(Math.floor(h)).padStart(2, '0')+':'+String(Math.round(h%1*60)).padStart(2, '0'); }, T = (a, b) => t(a)+'-'+t(b), x = q(D, .5), m = Math.min(.44, wide(D)*.8); let y = 1.66;
      const L = H[1]-H[0] >= 24 ? [WORD.always] : SHABBAT.includes(u.kind) ? [WORD.all, T(...H)] : [WORD.week+' '+T(...H), WORD.fri+' '+T(H[0], 15), H[1] > 20 ? WORD.eve+' '+T(19.5, H[1]) : WORD.sat+' '+WORD.closed];
      line(WORD.hours, x, y, .034, m); for (const s of L) line(s, x, y -= .058, .030, m); y -= .17; const pay = (KINDS[u.kind]?.dine || u.kind === 'market' ? ['wolt', 'tenbis', 'cibus'] : []).filter(k => Signs.ratio(k) && r(20+k.length) < .8); pay.forEach((k, j) => this.logo(P, k, x+(j-(pay.length-1)/2)*.13, y*sy, .10, .115, 1)); const card = ['isracard', 'visa', 'mastercard', 'amex', 'bit'].filter(k => Signs.ratio(k) && r(30+k.length) < .7); card.forEach((k, j) => this.logo(P, k, x+(j-(card.length-1)/2)*.085, (y-.07)*sy, .045, .075, 1));
    }
    if (br && FILM.test(u.kind)) { const c = hx(br.in?.accent || br.ink), light = lum(c) > .45; for (const p of G.panes) { this.rect(P, q(p, .5), 2.04*sy, wide(p), .20*sy, c); if (Signs.ratio(br.logo) > 1.6 && !FIELD.has(br.logo)) this.logo(P, br.logo, q(p, .5), 2.075*sy, .13*sy, wide(p)*.6, 1, light ? [.05,.05,.06] : white, true); } }
    if (br && i%2 === 0 && !FILM.test(u.kind)) { const p = G.panes[0]; const plain = !FIELD.has(br.logo); this.logo(P, br.logo, q(p, .5), 1.32*sy, .30, wide(p)*.66, 1, plain ? white : undefined, plain); }
    else if (r(1) < .42 && BIG[u.kind]) { const s = BIG[u.kind][Math.floor(r(2)*BIG[u.kind].length)], p = G.panes[0], red = /SALE|%|1\+1|עונה/.test(s) && r(3) < .7; line(s, q(p, .5), r(4) < .5 ? .62+G.panes[0][1]*.6 : 1.94, .13, wide(p)*.80, red ? [.72,.04,.04] : white); }
    if (r(5) < .17) { const p = G.panes[r(6) < .5 ? 0 : G.panes.length-1], s = PAPER[Math.floor(r(7)*PAPER.length)], x = q(p, .3+.4*r(8)), y = (1.18+.3*r(9))*sy; this.rect(P, x, y, .297, .21, [.86,.85,.80]); this.text(P, 'heebo', s[0], x, y+.115, .042, .26, [.05,.05,.06], 1); this.text(P, 'gveret', s[1], x, y+.048, .026, .26, [.10,.12,.30], 1); }
    if (i === 0 && GLOW.test(u.kind) && r(10) < .4) { const p = G.panes[0], x = q(p, .5), c = r(11) < .6 ? [1,.10,.06] : [.10,.85,.35]; this.rect(P, x, 2.02*Math.min(1, sy), .46, .19, [.02,.02,.025]); line(WORD.open, x, 2.075*Math.min(1, sy), .085, .4, c, 3); }
    this.t = own;
  }
  /** room = 1: letters under the lamps of a building, day and night the same */
  static mats(room, sheet = '') {
    const key = (room ? 'r' : 'm')+sheet, all = this.all ||= {}; if (all[key]) return all[key]; const base = sheet && this.mats(room); const vP = 'attribute vec4 iP,iS,iC;', rot = 'float s=sin(iP.w),c=cos(iP.w);';
    const board = base ? base.board : std({ roughness:.5 }, { key:'sboard'+(room ? 'R' : ''), indoor:room ? 1.7 : 0, vs:vP+'attribute vec4 iG; varying vec4 vC; varying vec3 vG; varying float vF; varying vec2 vQ; flat varying vec2 vW;', vnormal:`{ ${rot} float ct=cos(iC.w),kt=sin(iC.w); vec3 m=vec3(normal.x,normal.y*ct+normal.z*kt,normal.z*ct-normal.y*kt); objectNormal=vec3(m.x*c+m.z*s,m.y,m.z*c-m.x*s); }`, vmain:`{ ${rot} vec3 p=position*iS.xyz; float ct=cos(iC.w),kt=sin(iC.w); p=vec3(p.x,p.y*ct+p.z*kt,p.z*ct-p.y*kt); transformed=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)+iP.xyz; vC=vec4(iC.rgb,mod(iS.w,8.)); vG=iG.rgb; vF=abs(normal.z); vQ=vec2(uv.x*iS.x,uv.y); vW=iS.xy; }`,
      fs:'varying vec4 vC; varying vec3 vG; varying float vF; varying vec2 vQ; flat varying vec2 vW; float edge(){ float q=min(min(vQ.x,vW.x-vQ.x),min(vQ.y,1.-vQ.y)*vW.y),w=max(fwidth(q),.004); return vC.a<.5&&vF>.5?clamp((.019-q)/w+.5,0.,1.)*min(1.,.038/w):0.; }', map:`{ float n=vnoise(vec2(vQ.x*9.,vQ.y*5.)); diffuseColor.rgb*=vF>.5?vC.rgb*(.94+.10*n)*(vC.a>1.5?.92+.12*vQ.y:1.):vC.rgb*.55; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.31,.32),edge()); }`, rough:'roughnessFactor=vC.a<.5?.32:vC.a<1.5?.7:.42;',
      emissive:room ? 'if(vF>.5&&vC.a<.5) totalEmissiveRadiance+=vC.rgb*(.42+.12*smoothstep(0.,.35,vQ.y)*smoothstep(1.,.65,vQ.y))*(1.-edge());' : `if(vF>.5&&uNight>.01){ if(vC.a<.5) totalEmissiveRadiance+=vC.rgb*uNight*(.50+.14*smoothstep(0.,.35,vQ.y)*smoothstep(1.,.65,vQ.y))*(1.-edge()); else { float l=.35+.65*vnoise(vec2(vQ.x*1.3+3.,1.)); if(vC.a<1.5) totalEmissiveRadiance+=vC.rgb*vec3(1.,.82,.6)*uNight*.42*l*(.25+.75*vQ.y*vQ.y); totalEmissiveRadiance+=vG*(.10+.9*vC.rgb)*uNight*.30*exp(-4.*(vQ.y-.5)*(vQ.y-.5)); } }` });
    const fine = Q.crisp && !room, PX = fine ? '(1./uOut.w)' : 'uRes.y';   // fine: a second pass over the finished picture, with its own look at the depth of the world and its own grading
    const text = std({ roughness:.45, transparent:true, depthWrite:false, depthTest:!fine, polygonOffset:!fine, polygonOffsetFactor:-2, polygonOffsetUnits:-2 }, { key:'stext'+(room ? 'R' : fine ? 'F' : ''), indoor:room ? 1.7 : 0, uniforms:{ tL:{value:tex}, tB:{value:texL || tex}, tC:LOGO.of(sheet).u, ...(fine ? V : {}) }, vs:vP+'attribute vec4 iU,iG; uniform vec2 uRes; uniform vec4 uOut; varying vec2 vU; flat varying vec4 vC; flat varying vec2 vS2; flat varying vec4 vR; flat varying float vK;', vnormal:`{ ${rot} float ct=cos(iC.w),kt=sin(iC.w); objectNormal=vec3(s*ct,kt,c*ct); }`,
      vmain:`{ ${rot} float px=iG.w*projectionMatrix[1][1]*.5*${PX}/max(-(modelViewMatrix*vec4(iP.xyz,1.)).z,.1),g=clamp(8./px,1.,max(iG.z,1.)); vK=iG.z<.5?smoothstep(3.2,4.6,px):smoothstep(1.3,2.4,px*g); if(vK<=0.) g=0.;   // px = height of the letters on the screen
       vec2 p=position.xy*iS.xy*g; float kt=-p.y*sin(iC.w); transformed=vec3(p.x*c+kt*s,p.y*cos(iC.w),-p.x*s+kt*c)+iP.xyz; if(g>1.) transformed+=vec3(iG.x*c,iG.y,-iG.x*s)*(g-1.); vU=iU.xy+vec2(uv.x,1.-uv.y)*iU.zw; vC=iC; vS2=iS.zw; vR=vec4(iU.xy,iU.xy+iU.zw); }`,
      fs:(fine ? GRADE+`uniform highp sampler2D tDepth; uniform vec2 uNF,uJit; uniform vec4 uOut;
       float seen(){ float z=1./gl_FragCoord.w,b=.05+.003*z+fwidth(z)*1.6/max(uOut.y*uOut.w,.2); vec2 p=gl_FragCoord.xy*uOut.zw*uOut.xy-uJit-.5,f=fract(p); ivec2 i=ivec2(floor(p)),m=ivec2(uOut.xy)-1; vec4 d=vec4(texelFetch(tDepth,clamp(i,ivec2(0),m),0).r,texelFetch(tDepth,clamp(i+ivec2(1,0),ivec2(0),m),0).r,texelFetch(tDepth,clamp(i+ivec2(0,1),ivec2(0),m),0).r,texelFetch(tDepth,clamp(i+1,ivec2(0),m),0).r);
        d=step(vec4(z-b),uNF.x*uNF.y/(uNF.y-d*(uNF.y-uNF.x))); return mix(mix(d.x,d.y,f.x),mix(d.z,d.w,f.x),f.y); }\n` : '')+'uniform sampler2D tL,tB,tC; varying vec2 vU; flat varying vec4 vC; flat varying vec2 vS2; flat varying vec4 vR; flat varying float vK; float gA,gH; vec3 gC;\n#define tw (vS2.x>63.5)\n#define sx mod(vS2.x,64.)\n#define mk (sx>15.5)\n#define vS mod(vS2.x,16.)\n vec2 sz(){ return tw?vec2(textureSize(tC,0)):vec2(textureSize(tB,0)); } vec4 lg(vec2 q){ vec2 h=.6/sz(); q=clamp(q,vR.xy+h,vR.zw-h); if(tw) return texture2D(tC,q); return texture2D(tB,q); } float sd(vec2 q){ if(mk) return lg(q).a; vec2 h=.6/vec2(2048.,1536.); return texture2D(tL,clamp(q,vR.xy+h,vR.zw-h)).r+vS2.y; }\n float near(vec2 q){ vec2 h; if(mk){ h=.6/sz(); q=clamp(q,vR.xy+h,vR.zw-h); if(tw) return texture2D(tC,q,-1.58).a; return texture2D(tB,q,-1.58).a; } h=.6/vec2(2048.,1536.); return texture2D(tL,clamp(q,vR.xy+h,vR.zw-h),-1.58).r+vS2.y; }',
      map:`{ ${fine ? 'float sn=seen(); if(sn<.02) discard;' : 'const float sn=1.;'} float d=sd(vU),w=clamp(fwidth(d)*.7,.012,.45); vec2 gx=dFdx(vU),gy=dFdy(vU),ts=mk?sz():vec2(2048.,1536.); float px=max(length(gx*ts),length(gy*ts)); gH=0.;
       if(px<2.) gA=smoothstep(.5-w,.5+w,d); else { float t=clamp(.016*px,.03,.24),e=.5-(mk?.05:.10)*smoothstep(2.,8.,px),a=0.; for(int j=0;j<9;j++) a+=smoothstep(e-t,e+t,near(vU+gx*(float(j%3)-1.)*.333+gy*(float(j/3)-1.)*.333)); gA=a/9.; }   // small on the screen: nine points of the pixel in a finer mipmap = the true cover of the pixel, so nothing breaks up or flickers
      gC=vC.rgb; if(mk&&sx<31.5) gC*=lg(vU).rgb; vec3 col=gC; float al=gA; 
       if(vS>1.5&&vS<2.5||vS>3.5){ vec2 o=mk?vec2(1.6,2.4)/sz():vec2(2.2,3.4)/vec2(2048.,1536.); float s=smoothstep(.36,.62,sd(vU-o))*.5*(1.-uNight*.6); col*=mix(.70,1.,smoothstep(.5,.66,d)); al=max(gA,s); col*=gA/max(al,.001); } if(vS>4.5){ gH=smoothstep(.02,.5,d)*(1.-gA)*uNight; al=max(al,gH*.75); }
       if(vS>2.5&&vS<3.5){ float t=smoothstep(.34,.5,d)*(1.-smoothstep(.60,.80,d)*.55); gH=smoothstep(.0,.46,d); gH*=gH*.55*uNight; al=clamp(max(t,gH),0.,1.); gA=t; col=mix(vec3(.85),col,.55); }
       al*=sn*vK; if(al<.012) discard; diffuseColor=vec4(col,al); }`,
      emissive:room ? 'totalEmissiveRadiance+=gC*(vS>3.5?1.5:.42);' : `{ vec3 c=gC; if(vS<.5) totalEmissiveRadiance+=c*uNight*.62; else if(vS<1.5) totalEmissiveRadiance+=c*vec3(1.,.86,.66)*uNight*.30; else if(vS<2.5) totalEmissiveRadiance+=c*uNight*.10*gA; else if(vS<3.5) totalEmissiveRadiance+=(mix(c,vec3(1.),.35*gA)*(uNight*2.1+.22)*gA+c*gH*1.3); else if(vS<4.5) totalEmissiveRadiance+=c*uNight*1.35*gA; else totalEmissiveRadiance+=vec3(1.,.74,.42)*gH*1.7+c*uNight*.12*gA; }`,
      patch:fine ? sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <tonemapping_fragment>', '').replace('#include <colorspace_fragment>', '').replace('#include <premultiplied_alpha_fragment>', 'gl_FragColor.rgb=grade(gl_FragColor.rgb,gl_FragCoord.xy*uOut.zw);'); } : null });
    return all[key] = { board, text };
  }
  /** the two meshes of this collection */
  build(room) {
    const mk = (arr, geo, mat, names) => { const st = names.length*4, n = arr.length/st; if (!n) return null; const g = new THREE.InstancedBufferGeometry(); g.setIndex(geo.index); for (const k of ['position','normal','uv']) g.setAttribute(k, geo.attributes[k]); const b = new THREE.InstancedInterleavedBuffer(new Float32Array(arr), st, 1); names.forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(b, 4, i*4))); g.instanceCount = n; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < arr.length; i += st) { x0 = Math.min(x0, arr[i]); x1 = Math.max(x1, arr[i]); y0 = Math.min(y0, arr[i+1]); y1 = Math.max(y1, arr[i+1]); z0 = Math.min(z0, arr[i+2]); z1 = Math.max(z1, arr[i+2]); } const c = new THREE.Vector3((x0+x1)/2, (y0+y1)/2, (z0+z1)/2); g.boundingSphere = new THREE.Sphere(c, Math.hypot(x1-x0, y1-y0, z1-z0)/2+6); const o = new THREE.Mesh(g, mat); o.matrixAutoUpdate = false; o.receiveShadow = true; o.userData.x = c.x; o.userData.z = c.z; o.userData.r = Math.hypot(x1-x0, z1-z0)/2; return o; };
    const m = Signs.mats(room, this.sheet || ''), sheet = this.sheet; if (!Signs.geo) { const g = new THREE.BoxGeometry(1, 1, 1); g.translate(0, .5, .5); Signs.geo = [g, new THREE.PlaneGeometry(1, 1)]; }
    const a = mk(this.b, Signs.geo[0], m.board, ['iP','iS','iC','iG']), [t, e] = [this.t, this.p].map(l => A && l.length ? mk(l, Signs.geo[1], m.text, ['iP','iS','iU','iC','iG']) : null); if (Q.crisp && !room) for (const o of [t, e]) o?.layers.set(5); if (e) { e.name = 'print'; e.renderOrder = 1002; } if (a) { a.name = 'boards'; a.castShadow = false; } if (t) { t.name = 'letters'; t.renderOrder = 1002; } if (sheet) for (const o of [t, e]) if (o) o.onBeforeRender = () => LOGO.use(sheet); return [a, t, e].filter(Boolean);
  }
}
