// Companies on wheels: a van gets the sign of its firm, a lorry its body, a taxi the sticker of its app, a bus company, line and poster (data/liveries.js).
// A vehicle keeps two things of it: c.fit = outfit (which extras of its model are drawn) and c.lv = number of the picture; the vertex shader (visual.js) finds the picture in veh_brands.webp.
import { hash } from '../core/util.js';
import { FIRMS, BUSES, OWN, POSTER, COURIER } from '../../data/liveries.js';
import { BRANDS } from '../../data/brands.js';
const HEAD = [[.03,.03,.035],[.03,.03,.035],[.85,.85,.84],[.45,.05,.05],[.10,.17,.32],[.35,.36,.38]];
const lin = v => v <= .04045 ? v/12.92 : ((v+.055)/1.055)**2.4, MEM = {}, paint = h => MEM[h] ||= [1, 3, 5].map(i => lin(parseInt(h.slice(i, i+2), 16)/255));
const SLOT = { van:'van', truck:'truck', taxi:'car', hatch:'car', sherut:'sherut', scooter:'zuz_box', escooter:'zuz_he', bicycle:'bike' };
/** these stay when the game falls back to invented names: city, fire brigade, lines of the shared taxis */
const PUBLIC = /^(city|fire|hatzala|mda|inspector|school|\d+)$/;
export const pick = (L, r) => { let s = 0; for (const q of L) s += q[0]; let t = r*s; for (const q of L) if ((t -= q[0]) <= 0) return q; return L[0]; };
export const Livery = {
  S:null, sabbath:null,                                                          // veh_brands.json; main can give a function that says whether it is the sabbath
  /** number of a picture by name */
  n(slot, id) { return this.S ? this.S.names[slot].indexOf(id)+1 : 0; },
  /** dress a vehicle; seed decides, firm (a name from the list) can be asked for, null = a private one */
  dress(c, seed = c.id, firm) {
    if (c.type === 'bus') return this.bus(c, seed); const L = FIRMS[c.type]; c.fit = null; c.lv = 0; if (!L || firm === null) { this.own(c, seed); return c; }
    const Q = firm ? L.find(q => q[1] === firm) : pick(L, hash(seed, 41)); if (!Q || !Q[2] || BRANDS.real === false && Q[1] && !PUBLIC.test(Q[1])) { this.own(c, seed); return c; }
    c.firm = Q[1]; c.fit = Q[2]; if (Q[1]) c.lv = this.n(c.type === 'truck' && Q[1] === 'shagrir' ? 'car' : SLOT[c.type], Q[1]); if (Q[3]) c.c1 = paint(Q[3]).slice(); if (Q[4]) c.c2 = paint(Q[4]).slice(); return c;
  },
  /** two-wheelers without a firm have colours of their own, not those of cars */
  own(c, seed) { const L = OWN[c.type]; if (!L) return; const k = Math.floor(hash(seed, 43)*L.length); c.c1 = paint(L[k]).slice(); c.c2 = paint(L[hash(seed, 44) < .5 ? k : (k+1)%L.length]).slice(); if (c.type === 'bicycle') { c.lv = this.n('bike', 'plain'); if (hash(seed, 45) < .35) c.fit = 'basket'; } },
  bus(c, seed) {
    const S = this.S, rest = !!this.sabbath?.(), L = BUSES.filter(q => !!q[5] === rest), Q = pick(L, hash(seed, 41)); if (!S || !Q) return c; const line = S.lines.indexOf(Q[2][Math.floor(hash(seed, 42)*Q[2].length)]), ops = S.names.bus_logo, ad = hash(seed, 46) < POSTER ? Math.floor(hash(seed, 47)*S.names.ad.length) : -1;
    c.firm = Q[1]; c.line = S.lines[line]; c.fit = ad < 0 || BRANDS.real === false ? null : 'ad'; c.lv = 1+ops.indexOf(Q[1])+ops.length*(line+S.lines.length*Math.max(0, ad)); c.c1 = paint(Q[3]).slice(); c.c2 = paint(Q[4]).slice(); return c;
  },
  /** jacket of the rider: true = 10bis, false = Wolt, null = his own clothes */
  courier(c) { return c.type === 'scooter' && c.fit === 'box' ? COURIER[c.firm] ?? null : null; },
  /** helmets on scooters and motorbikes are the law */
  helmet(c) { return /^(scooter|motorbike)$/.test(c.type) ? ['helmet_open', 'head', null, HEAD[Math.floor(hash(c.id, 48)*HEAD.length)]] : null; },
};
