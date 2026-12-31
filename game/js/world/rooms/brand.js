// The real brand inside a real shop: its colours on floor, walls, counter and shelves, its mark over the till and on the wall one sees from the door, staff in its clothes, its own goods.
// Colours come from data/brands.js (in), goods from data/goods_real.js; with BRANDS.real = false every shop is an invented one again.
import { S } from './shape.js';
import { look, Signs } from '../signs.js';
import { GOODS } from '../../../data/rooms.js';
import { NAMED } from '../../../data/goods_real.js';
const FLOOR = { tile:S.tiles, wood:S.parquet, concrete:S.concrete, stone:S.marble, rubber:S.rubber }, rgb = s => { const v = parseInt(s.slice(1), 16); return [v>>16&255, v>>8&255, v&255]; }, hex = c => '#'+c.map(v => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('');
export const lum = s => { const [r, g, b] = rgb(s); return (.3*r+.59*g+.11*b)/255; }, woody = s => { const [r, g, b] = rgb(s), k = (r-b)/Math.max(r, 1); return r >= g && g >= b && k > .28 && k < .78 && lum(s) > .10 && lum(s) < .75; };
/** nothing inside is whiter than paint */
const paint = (s, m = 240) => { const c = rgb(s), k = Math.min(1, m/Math.max(...c, 1)); return hex(c.map(v => v*k)); };
/** a single place has only its sign (its logo from a street sheet): inside it keeps the look of its trade, with its own letters over the counter and its own colour on aprons, lamps and boards; one = 1 */
const OWN = new WeakMap(), vivid = s => { const c = rgb(s); return Math.max(...c)-Math.min(...c) > 46 && lum(s) > .10 && lum(s) < .82; }, own = b => { let r = OWN.get(b); if (!r) { const c = [b.board, b.ink2, b.ink, b.cloth, b.frame].find(q => q && vivid(q)) || '#3a3c3f'; OWN.set(b, r = { ...b, one:1, in:{ accent:c, uniform:['#1b1b1d', c] } }); } return r; };
/** the brand of a shop, or null: upper floors, lobbies and houses that belong to everybody have none */
export const brand = e => { const b = e.n || e.lobby || !e.u || e.u.inst ? null : look(e.u); return !b || b.in ? b : own(b); };
/** a chain: everything inside is in its look */
export const chain = m => m.br && !m.br.one && !m.in ? m.br : null;
/** which kind of room it is: a brand knows that better than the list of the city (a burger place entered as street food); READY = kinds that exist */
export const READY = new Set(), kindOf = e => { const b = brand(e); return b && READY.has(b.kind) && READY.has(e.kind) ? b.kind : e.kind; };
/** what is sold here: the goods of the brand, if they are known, else those of the kind */
export const sells = (m, k) => m.br && GOODS[m.br.id] ? m.br.id : KITCHEN.has(k) && dishes(m.e.u) || k;
/** cards that a name can change: a sushi bar sells sushi (NAMED in data/goods_real.js) */
const KITCHEN = new Set(['asian','meal','street','rest']), dishes = u => { if (!u?.real) return null; if (u.dishes === undefined) { const n = `${u.he || ''} ${u.en || ''}`, q = NAMED.find(q => q[0].test(n)); u.dishes = q && GOODS['~'+q[1]] ? '~'+q[1] : null; } return u.dishes; };
/** styles whose light and wood go with the brand */
export const styles = b => [lum(b.in.wall) < .35 ? 'dark' : b.in.floor[0] === 'concrete' ? 'grey' : b.in.floor[0] === 'wood' ? 'wood' : 'white'];
/** colours of a style with those of the brand over them: wood of tables and boards, dark parts, the strong colour */
export const colours = (b, s) => { const i = b.in, w = [i.counter, i.shelf, i.floor[0] === 'wood' ? i.floor[1] : null].find(c => c && woody(c)); return { wood:w || s.wood, dark:lum(i.shelf) < .35 ? i.shelf : s.dark, accent:i.accent }; };
/** floor and walls */
export const walls = (b, o) => { const i = b.in, w = paint(i.wall, 243); return { ...o, floor:[FLOOR[i.floor[0]] ?? o.floor[0], paint(i.floor[1], 232)], wall:[o.wall[0] === S.concrete ? S.concrete : S.plaster, w], sides:null, dado:null, skirt:lum(i.wall) < .35 ? '#1c1c1e' : lum(i.shelf) < .4 ? i.shelf : '#8a8780' }; };
/** colours of a counter: wood, steel (a grey one) or paint */
export const bench = b => { const c = b.in.counter, q = rgb(c), k = Math.max(...q); return [woody(c) ? S.veneer : k-Math.min(...q) < 14 && k > 110 && k < 200 ? S.metal : S.satin, paint(c, 236)]; };
/** the colour that shouts: the board of the sign, if it is neither white nor black, else the strong colour inside; letters over a colour */
export const strong = b => { const c = [b.board, b.in.accent, b.in.counter, b.ink].find(q => q && lum(q) > .09 && lum(q) < .80); return c || '#2a2c2e'; }, over = c => lum(c) < .60 ? '#ffffff' : '#1c1c1e';
/** shelves: wood stays wood, the band on top carries the strong colour */
export const shelves = (b, o) => { const c = b.in.shelf, w = woody(c), t = strong(b); return { ...o, col:paint(c, 232), wood:w, top:o.top && t, topText:over(t) }; };
/** a board in the colour of the sign with the mark of the brand; x = middle, y = lower edge, z = wall; o.bare: only the mark, in a colour that stands out from the wall */
export function mark(m, x, y, w, h, o = {}) {
  const b = m.br, g = m.g, lit = b.sign === 'box' || o.lit, z = o.z ?? 0, id = Signs.has(b.logo) ? b.logo : null, ink = b.mono ? b.ink : '#ffffff', st = lit || lum(b.ink) < .25 ? 1 : b.sign === 'neon' ? 3 : 4; if (!o.bare) { g.use(b.board, lit ? S.on : S.satin, lit ? .07 : 0).box(x-w/2, y, z, x+w/2, y+h, z+.045, 'z'); g.use(b.board, S.satin, 0); }
  const Z = z+(o.bare ? .006 : .049), H = h*(o.k || .62); if (id && !b.sub) return m.logo(id, x, y+h/2, Z, H, { col:o.col || ink, max:w*.88, st, flat:!!o.col }); if (!id) return m.text(b.word || b.he || b.en, x, y+h/2, Z, H*.80, { col:o.col || b.ink, max:w*.88, st, font:b.font });
  const r = Signs.ratio(id), a = Math.min(H*r, w*.34), t = w*.88-a-.08, s = /[\u0590-\u05FF]/.test(b.word) ? 1 : -1; m.logo(id, x+s*(w*.44-a/2), y+h/2, Z, H, { col:ink, max:a, st }); return m.text(b.word, x-s*(a+.08)/2, y+h/2, Z, H*.6, { col:b.ink, max:t, st, font:b.font });
}
/** how many times wider than high the mark is */
const broad = b => Signs.ratio(b.logo) || Math.max(1.6, Math.min(6, (b.word || b.he || b.en || '').length*.62));
/** the mark over a counter: on the wall behind it, c = place along the wall, len = length of the counter; y = lower edge */
export function crest(m, side, c, len, y = 2.38) { const h = Math.min(.46, m.h-y-.06); if (!m.br || h < .2) return; const r = broad(m.br), w = Math.min(len, Math.max(1.0, h*.62*r+.5)); m.on(side, c, 0); mark(m, 0, y, w, h); m.up(); (m.crests ||= []).push(side); }
/** when the room is ready: the wall opposite the door shows the mark too */
export function finish(m) {
  const b = m.br; if (!b && m.in?.name && !m.in.plate) return named(m); if (!b || m.crests?.includes('B')) return; const y = 2.24, h = Math.min(.62, m.h-y-.08); if (h < .22) return; const r = broad(b), w = Math.min(m.w-.3, Math.max(.8, h*.66*r+.4)); m.on('B', 0, (m.wall ?? m.z0)-m.z0); mark(m, 0, y, w, h); m.up();
}
/** a real place without a brand of its own: its name in the letters of its sign, on the first wall that has room for it */
function named(m) { const n = m.in.name, h = Math.min(.40, m.h-2.30), w = Math.min(m.w-.5, Math.max(.9, h*.62*n.text.length*.62+.3)); if (h < .2 || w < .6) return; if (!m.crests?.includes('B')) { m.on('B', 0, (m.wall ?? m.z0)-m.z0); m.text(n.text, 0, 2.26+h/2, .02, h*.72, { col:lum(m.in.wall[1]) < .4 ? '#f4efe2' : '#1f1d1a', max:w, st:4, font:'suez' }); m.up(); } }
/** shirt and apron of the staff, 0..1 */
export const clothes = (b, I) => { if (I?.wear) return I.wear; if (!b) return { shirt:null, apron:null }; const u = b.in.uniform || [], f = s => rgb(paint(s, 226)).map(v => (v/255)**1.25); return { shirt:u[0] ? f(u[0]) : null, apron:u[1] ? f(u[1]) : u[0] ? f(u[0]) : null }; };
