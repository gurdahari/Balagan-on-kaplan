// Two-wheelers that stand in the streets: hired scooters (Lime, Bird, Dott), the green bicycles of Metrofun, private bicycles, e-bikes and mopeds. They are vehicles like the parked cars, anybody can ride away on them.
// Where they stand says the map (props of a quarter: escooters, bikeshare, ebike, moto, bikerack, see world/props.js); which ones, the number of the place.
import { THREE } from '../render/shared.js';
import { Car } from '../actors/cars.js';
import { hash } from '../core/util.js';
import { STAND } from '../../data/liveries.js';
import { pick } from './livery.js';
const KINDS = Object.keys(STAND), UP = new THREE.Vector3(0,1,0), Z = new THREE.Vector3(0,0,1), T = new THREE.Quaternion();
/** the standing two-wheelers of a quarter; what they are made of is freed like parked cars (Cars.free) */
export function* standing(C, q) {
  const own = [], b = q.buf, g = C.g, city = g.city, level = (x, z) => city.T(x, z)+(g.props?.level ? g.props.level(x, z) : .14);
  for (const [name, off, n] of q.meta.props || []) {
    const S = STAND[name], ki = KINDS.indexOf(name); if (!S) continue;
    for (let i = off; i < off+n; i++) {
      const id = b.pk[i], X = b.pp[i*2]/20, W = -b.pp[i*2+1]/20, yaw = Math.PI/2+b.pa[i*2]/1000, r = k => hash(id, 60+k), N = S.n[0]+Math.floor(r(0)*(S.n[1]-S.n[0]+1)), main = r(1), turn = r(2) < .5 ? 1 : -1;
      for (let j = 0; j < N; j++) {
        const u = k => hash(id*16+j, 70+k); if (u(0) < (S.gap || 0)) continue; const type = pick(S.types, u(1))[1]; if (!C.L.has(type)) continue; const m = C.L.model(type), z0 = S.at ? S.at[j] : (j-(N-1)/2)*S.step, slot = 3e7+ki*2e6+id*16+j; if (C.taken.has(slot)) continue;
        const fell = !S.dock && u(2) < (S.fell || 0), stray = fell || u(3) < (S.stray || 0) ? 1 : 0, lx = (S.x || 0)+(u(4)-.5)*(S.dock ? .04 : .22)+stray*(u(5)-.5)*1.1, lz = z0+(u(6)-.5)*(S.dock ? .02 : .10), s = Math.sin(yaw), k = Math.cos(yaw), x = X+lx*k+lz*s, z = W-lx*s+lz*k;
        const c = new Car(type, { x, z, yaw:yaw+(S.dock ? -1 : turn)*Math.PI/2+(u(7)-.5)*(S.dock ? .06 : stray ? 1.6 : .30), dirt:.10+u(8)*u(8)*.6, slot, bay:3, two:true, firm:S.firm ? (u(9) < .62 ? pick(S.firm, main) : pick(S.firm, u(10)))[1] : u(9) < (S.work || 0) ? undefined : null });      // null: it belongs to somebody
        c.y = level(x, z); const key = c.sq = Math.floor(x/64)*4096+Math.floor(z/64), L = C.cell.get(key) || C.cell.set(key, []).get(key); if (L.some(o => !o.two && !o.gone && C.overlap(o, c, -.05))) continue;
        if (fell) { const a = (u(11) < .5 ? 1 : -1)*1.46; c.q = new THREE.Quaternion().setFromAxisAngle(UP, c.yaw).multiply(T.setFromAxisAngle(Z, a)); c.y += m.wid*.16; c.fell = true; }
        L.push(c); C.parked.push(c); C.batch.park(c); own.push(c);
      }
    } yield;
  } return own;
}
