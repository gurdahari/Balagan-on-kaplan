// Pictures on the things of the street: posters, cash machines, lottery booths, fridges, parcel lockers, signs, parasols (assets/tex/street.webp + street.json, made by tools/street/sheet.py).
// A picture is a quad that knows its slot and its place in the row; which picture of the slot it shows says the thing that stands there (item.v, set by choose). One material for all: one draw call.
import { THREE, std } from '../render/shared.js';
import { loadBitmap, loadJSON, hash } from '../core/util.js';
import { BRANDS } from '../../data/brands.js';
const BANKS = [/לאומי/, /פועלים/, /מזרחי|טפחות/, /הבינלאומי|אוצר החייל/, /דיסקונט/], norm = s => (s || '').replace(/[׳'`]/g, '׳').replace(/["״]/g, '״'), hex = h => [1, 3, 5].map(i => { const v = parseInt(h.slice(i, i+2), 16)/255; return v <= .04045 ? v/12.92 : ((v+.055)/1.055)**2.4; });
export const Street = {
  S:null, slots:[], street:null, banks:[],
  async load(low) { const [S, im] = await Promise.all([loadJSON('assets/tex/street.json'), loadBitmap('assets/tex/street.webp', { imageOrientation:'flipY', ...(low ? { resizeWidth:1024, resizeHeight:1024, resizeQuality:'high' } : {}) })]); this.S = S; this.im = im; this.slots = Object.keys(S.slots); return this; },
  /** street(x, z) = Hebrew name of the street there; biz = list of the real shops, for the banks */
  init(R, street, biz) {
    this.street = street; const bank = biz?.kinds.indexOf('bank'); this.banks = (biz?.list || []).filter(p => p[2] === bank).map(p => [p[0], -p[1], BANKS.findIndex(e => e.test(p[3] || p[4] || ''))]).filter(p => p[2] >= 0); if (!this.S) return;
    const t = new THREE.Texture(this.im), S = this.S, W = S.size; t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Math.min(8, R.q.aniso || 4); t.needsUpdate = true;
    const A = this.slots.map(k => S.slots[k]), n = A.length; this.mat = std({ vertexColors:true, roughness:.42 }, { key:'street', tint:false, uniforms:{ uPic:{ value:t }, uPs:{ value:A.map(q => new THREE.Vector4(q[0]/W, q[1]/W, q[2]/W, q[3]/W)) }, uPn:{ value:A.map(q => new THREE.Vector2(q[4], q[5])) } },
      vs:`attribute vec4 aI; attribute float aL; uniform vec4 uPs[${n}]; uniform vec2 uPn[${n}]; varying vec2 vPu; flat varying vec2 vPl;`,
      vmain:`{ int s=int(aL+.5); vec4 S=uPs[s]; vec2 N=uPn[s]; float i=mod(floor(aI.w+.5)+floor(color.g*255.+.5),N.y); vec2 u=mix(vec2(.004),vec2(.996),uv); vPu=vec2(S.x+(mod(i,N.x)+u.x)*S.z,1.-(S.y+(floor(i/N.x+.001)+1.-u.y)*S.w)); vPl=color.rb; }`,
      fs:'varying vec2 vPu; flat varying vec2 vPl; uniform sampler2D uPic; vec3 gP;', map:'gP=texture2D(uPic,vPu).rgb; diffuseColor.rgb=gP;', emissive:'totalEmissiveRadiance+=gP*(vPl.x*(uNight*2.1+.03)+vPl.y*.9);' });
  },
  /** a picture into the geometry p: centre, width, height, direction it looks (0 = +z, PI/2 = +x); k = places further in the row, lit = light behind it at night, on = shines by day too */
  pic(p, slot, x, y, z, w, h, yaw = 0, { k = 0, lit = 0, on = 0, crop } = {}) {
    if (!p || !this.S || this.gone(slot)) return; if (BRANDS.real === false && this.S.plain[slot] >= 0) k = 0; const s = Math.sin(yaw)*w/2, c = Math.cos(yaw)*w/2, H = h/2; p.quad([x-c, y-H, z+s], [x+c, y-H, z-s], [x+c, y+H, z-s], [x-c, y+H, z+s], [lit, k/255, on], this.slots.indexOf(slot), crop || [0, 0, 1, 1]);
  },
  /** the picture must not be shown because the game runs without real names */
  gone(slot) { return !this.S || BRANDS.real === false && this.S.plain[slot] === -1; },
  number(slot, r) { const n = this.S.slots[slot][5]; return BRANDS.real === false && this.S.plain[slot] !== undefined ? Math.max(0, this.S.plain[slot]) : Math.floor(r*n)%n; },
  /** which picture and which shape a thing has, by its place */
  choose(name, t) {
    if (!this.S) { t.v = 0; return; } const r = k => hash(t.i, 20+k), u = r(0);
    if (name === 'busflag') { const he = norm(this.street?.(t.x, t.z)); t.v = Math.max(0, he ? this.S.streets.findIndex(s => s && norm(s).includes(he) || s && he.includes(norm(s))) : 0); }
    else if (name === 'atm') { let b = 5, d = 60*60; for (const q of this.banks) { const e = (q[0]-t.x)**2+(q[1]-t.z)**2; if (e < d) { d = e; b = q[2]; } } t.v = this.number('atm', 0) || (BRANDS.real === false ? 5 : b); }
    else if (name === 'busstop' || name === 'board') t.v = this.number('poster', u);
    else if (name === 'news') { t.vv = u < .5 && !this.gone('paisF') ? 1 : 0; t.v = Math.floor(r(1)*3); }
    else if (name === 'cooler') { t.vv = t.cold ?? (u < .34 ? 1 : 0); t.v = t.vv ? 3+(r(1) < .5 ? 1 : 0) : [0, 0, 1, 2][Math.floor(r(1)*4)]; t.col = hex(this.gone('fridge') ? '#d8d8d4' : this.S.fridges[t.v]); }
    else if (name === 'cabinet') { t.vv ??= u < .20 ? 2 : u < .60 ? 0 : 1; }
    else if (name === 'cage') { t.vv ??= u < .22 && !this.gone('locker') ? 1 : 0; t.v = r(1) < .6 ? 0 : 1; if (!t.vv) t.v = 0; }
    else if (name === 'sign') t.v = u < .45 ? 0 : u < .75 ? 1 : u < .85 ? 2 : 3;
    else if (name === 'escooters') t.vv = u < .34 ? 0 : 1;
  },
  /** brand of a parasol: number and colour of the cloth */
  parasol(k) { return this.gone('para') ? null : [k, hex(this.S.paras[k])]; },
};
