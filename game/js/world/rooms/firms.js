// Who sits in a house: which firms on which floors. The same answer the people in the street give (life/citylogic.js), pressed into the real number of floors. For lobbies, lifts and floors.
import { City } from '../../life/citylogic.js';
import { hash } from '../../core/util.js';
const C = new City();
/** hotel | tower | office | flat, as in cityOf() of life/citylogic.js */
export const typeOf = B => B.hotel ? 'hotel' : B.f >= 14 && B.style !== 'resi' ? 'tower' : B.com || B.style === 'office' ? 'office' : 'flat';
/** { type, guard, top, floors:[{ n, kind, firm:[he, en] }, ...] } */
export function work(B) {
  if (B.work) return B.work; const type = typeOf(B), top = Math.max(0, B.f-1), L = type === 'hotel' || !top ? [] : C.floorsOf(B.id, type).map(q => ({ n:q.floor, kind:q.kind, firm:q.firm || ['', ''] })); for (let i = L.length-1, m = top; i >= 0; i--, m--) L[i].n = Math.min(L[i].n, m); while (L.length && L[0].n < 1) L.shift();
  return B.work = { type, top, guard:type === 'tower' || type === 'hotel' || B.f >= 6 || type === 'office' && B.f > 3 && hash(B.id, 91) < .45, floors:L };
}
