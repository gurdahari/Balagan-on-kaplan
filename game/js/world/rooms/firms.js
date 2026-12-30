// Who sits in a house: which firms on which floors, always the same for the same house. Answers for lobbies, lifts and floors (lift.js, kinds_desk.js).
import { FLOOR, NAMES } from '../../../data/desk.js';
import { hash } from '../../core/util.js';
const OFFICE = /^(office|glass|bronze|fins|grid|public|concrete)/;
/** tower | office | flat: what the house is */
export const typeOf = B => B.f >= 12 || B.tower ? 'tower' : OFFICE.test(B.style) || !B.house ? 'office' : 'flat';
/** { type, guard, floors:[{ n, kind, firm:[he, en] }, ...] } */
export function work(B) {
  if (B.work) return B.work; const type = typeOf(B), top = Math.max(0, B.f-1), n = Math.min(top, type === 'tower' ? 7 : B.f > 6 ? 5 : 4), L = [], used = new Set(), own = work.of?.(B.id, type, n);
  for (let i = 0; i < n; i++) { const u = k => hash(B.id*17+i, k); let q = own?.[i]; if (!q || !FLOOR[q.kind]) { const E = Object.entries(FLOOR), w = type === 'tower' ? 0 : 1; let t = u(5)*E.reduce((s, [, f]) => s+f.w[w], 0), kind = 'office_tech'; for (const [k, f] of E) if ((t -= f.w[w]) <= 0) { kind = k; break; } const N = NAMES[kind]; let j = Math.floor(u(6)*N.length); for (let k = 0; k < N.length && used.has(N[j][0]); k++) j = (j+1)%N.length; q = { kind, firm:N[j] }; } used.add(q.firm[0]); L.push({ n:Math.max(1, Math.min(top, Math.round((i+.4+u(7)*.5)*top/n))), kind:q.kind, firm:q.firm }); }
  for (let i = 1; i < L.length; i++) if (L[i].n <= L[i-1].n) L[i].n = L[i-1].n+1; while (L.length && L[L.length-1].n > top) L.pop(); return B.work = { type, guard:B.f >= 6 || type !== 'flat' && B.f > 3 && hash(B.id, 91) < .45, floors:L };
}
