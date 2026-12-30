// Who sits in a house: which firms on which floors. The same answer the people in the street give (life/citylogic.js), pressed into the real number of floors. For lobbies, lifts and floors.
import { City } from '../../life/citylogic.js';
import { hash } from '../../core/util.js';
import { WORK } from '../../../data/citylogic.js';
const C = new City();
/** hotel | tower | office | flat, as in cityOf() of life/citylogic.js */
export const typeOf = B => B.hotel ? 'hotel' : B.f >= 14 && B.style !== 'resi' ? 'tower' : B.com || B.style === 'office' ? 'office' : 'flat';
/** { type, guard, top, floors:[{ n, kind, firm:[he, en] }, ...] } */
export function work(B) {
  if (B.work) return B.work; const type = typeOf(B), top = Math.max(0, B.f-1), L = type === 'hotel' || !top ? [] : C.floorsOf(B.id, type).map(q => ({ n:q.floor, kind:q.kind, firm:q.firm || ['', ''] })); for (let i = L.length-1, m = top; i >= 0; i--, m--) L[i].n = Math.min(L[i].n, m); while (L.length && L[0].n < 1) L.shift();
  return B.work = { type, top, guard:type === 'tower' || type === 'hotel' || B.f >= 6 || type === 'office' && B.f > 3 && hash(B.id, 91) < .45, floors:L };
}
/** which part of the people is at work in this kind of place now: 0..1 (day 0 = Sunday, h = hour) */
export function share(kind, day, h) {
  const W = WORK[kind], H = W ? day === 5 ? W.fri : day === 6 ? W.shabbat : W.hours : day < 5 ? [8, 19] : null; if (!H) return .05; const x = H[1] > 24 && h < H[0]-1 ? h+24 : h; return x < H[0]-.5 || x > H[1]+2.5 ? .05 : x < H[0]+.6 ? .45 : x > H[1] ? .16 : x > H[1]-.8 ? .6 : x > 12.6 && x < 13.6 ? .7 : 1;
}
