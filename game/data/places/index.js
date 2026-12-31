// Real places with their own front: recipes for world/places.js, one file per area (format: docs/orders/real.md, words and hints at the top of world/places.js).
// A business finds its recipe by its names. at:[x, y] (metres of the map, y to the north) = only the branch near this point; without it every branch looks like this.
import gabirol from './gabirol.js';
import dizengoff from './dizengoff.js';
import east from './east.js';
const norm = s => (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f\u0591-\u05c7]/g, '').replace(/['"\u05f3\u05f4`\u2019\u2018.]/g, '').replace(/[^0-9a-z\u05d0-\u05ea]+/g, ' ').trim();
const list = {}, by = new Map(); for (const F of [east, dizengoff, gabirol]) for (const k in F) list[list[k] ? k+'2' : k] = F[k];   // two makers may use one key for two branches: both stay
for (const k in list) for (const n of [...list[k].he || [], ...list[k].en || []]) { const m = norm(n); if (m) (by.get(m) || by.set(m, []).get(m)).push(k); }
export const PLACES = { real:true, list,
  /** key of the recipe of a business or null; x, z = where it stands in the world */
  of(he, en, x, z) { if (!this.real) return null; const L = by.get(norm(he)) || by.get(norm(en)); if (!L) return null; let any = null; for (const k of L) { const a = list[k].at; if (!a) any ||= k; else if (x !== undefined && Math.hypot(a[0]-x, a[1]+z) < (a[2] || 60)) return k; } return any; } };
