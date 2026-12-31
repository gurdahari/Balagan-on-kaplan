// Who sits in a house: which firms on which floors. The same answer the people in the street give (life/citylogic.js), pressed into the real number of floors. For lobbies, lifts and floors.
import { City } from '../../life/citylogic.js';
import { hash } from '../../core/util.js';
import { WORK, FIRMS } from '../../../data/citylogic.js';
import { TOWERS, OFFICES } from '../../../data/tenants.js';
import { FLOOR } from '../../../data/desk.js';
const C = new City();
/** marks for the board of the lobby (those of the real tenants come with data/tenants.js) */
const SIGN = { 'Check Point':'checkpoint', WeWork:'wework', Deloitte:'deloitte', EY:'ey', KPMG:'kpmg', PwC:'pwc', 'Bank Leumi':'leumi', 'Bank Hapoalim':'hapoalim', 'Mizrahi Tefahot':'mizrahi.s', 'First International Bank':'fibi.s', 'Bank Yahav':'yahav' };
const REAL = new Map(); for (const T of TOWERS) if (T.use !== 'site') for (const b of T.b) REAL.set(b, T);
/** the real tenants of a tower (data/tenants.js): their names stand on the board of the lobby, in the list of the lift and on the wall of the floor; people and everything that happens there are invented.
 *  Law firms carry the surnames of real people: they get an invented name everywhere */
function tenants(B, top, L) {
  const T = REAL.get(B.mid)?.t || OFFICES[B.mid]; if (!T || top < 2) return L; const used = new Set(), out = [];
  for (const q of T) { if (q.st === 'soon' || !FLOOR[q.k] || out.length > 14 || out.length >= top) continue; let n = parseInt(q.fl) || 0; if (n < 1 || n > top) n = 2+Math.floor(hash(B.id*17+out.length, 77)*(top-2)); for (let i = 0; i < top && used.has(n); i++) n = n%top+1; used.add(n); const F = FIRMS[q.k] || [], no = q.k === 'law'; out.push(no ? { n, kind:q.k, firm:F[Math.floor(hash(B.id*3+n, 78)*F.length)] || q.w } : { n, kind:q.k, firm:[q.he, q.en], mark:q.m }); }
  for (const f of L) if ((out.length < 5 || !REAL.has(B.mid)) && !used.has(f.n)) out.push(f); return out.sort((a, b) => a.n-b.n);
}
/** hotel | tower | office | flat, as in cityOf() of life/citylogic.js */
export const typeOf = B => B.hotel || REAL.get(B.mid)?.use === 'hotel' ? 'hotel' : B.f >= 14 && B.style !== 'resi' ? 'tower' : B.com || B.style === 'office' ? 'office' : 'flat';
/** { type, guard, top, floors:[{ n, kind, firm:[he, en] }, ...] } */
export function work(B) {
  if (B.work) return B.work; const type = typeOf(B), top = Math.max(0, B.f-1), L = type === 'hotel' || !top ? [] : C.floorsOf(B.id, type).map(q => ({ n:q.floor, kind:q.kind, firm:q.firm || ['', ''], mark:SIGN[q.firm?.[1]] })); for (let i = L.length-1, m = top; i >= 0; i--, m--) L[i].n = Math.min(L[i].n, m); while (L.length && L[0].n < 1) L.shift();
  return B.work = { name:REAL.get(B.mid), type, top, guard:type === 'tower' || type === 'hotel' || B.f >= 6 || type === 'office' && B.f > 3 && hash(B.id, 91) < .45, floors:tenants(B, top, L) };
}
/** which part of the people is at work in this kind of place now: 0..1 (day 0 = Sunday, h = hour) */
export function share(kind, day, h) {
  const W = WORK[kind], H = W ? day === 5 ? W.fri : day === 6 ? W.shabbat : W.hours : day < 5 ? [8, 19] : null; if (!H) return .05; const x = H[1] > 24 && h < H[0]-1 ? h+24 : h; return x < H[0]-.5 || x > H[1]+2.5 ? .05 : x < H[0]+.6 ? .45 : x > H[1] ? .16 : x > H[1]-.8 ? .6 : x > 12.6 && x < 13.6 ? .7 : 1;
}
