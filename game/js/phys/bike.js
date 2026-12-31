// Two wheels. Vehicle.step() hands every type with `bike:1` over to ride(): the same Rapier body, other laws.
//  - lean: the machine tips about the line between its tyres, so the wheels keep their track while tank and rider swing in; the rate is limited
//  - steering: half of the answer comes at once from the handlebar, half together with the lean; at walking pace it is the handlebar alone
//  - grip is one budget for bend, gas and brake; the locked rear wheel (hand brake) lets the tail step out, letting go ends the slide
//  - front wheel up on hard gas, rear wheel up on hard braking, both caught by the rider; kerbs are met with a small pull at the handlebar
//  - a hard hit, a bad landing or lying flat ends the ride: `fallen`. From then on it is a loose body that slides until it rests
// Frame: n = normal of the road, h = heading along the road, l = to the left. lean > 0 = to the left, nose > 0 = up. Units SI.
// Row of data/vehicles.js: lat sideways pull in a full bend (m/s2), tilt share of the true lean that is shown, flick fastest lean (rad/s), stop braking (m/s2),
//  lift / tail [what happens by itself, with the trick key] (rad), toss speed change that throws the rider off (m/s), man [W steady, W sprint] for pedals
import { SURFACE } from '../../data/vehicles.js';
const G = 9.81, SUB = 4, UP = .34, clamp = (x, a, b) => x < a ? a : x > b ? b : x, C = 1.40, B = Math.tan(Math.PI / (2 * C)), curve = e => Math.sin(C * Math.atan(B * e));
const ID = { x:0, y:0, z:0, w:1 }, _i = { x:0, y:0, z:0 }, _t = { x:0, y:0, z:0 }, _o = { x:0, y:0, z:0 }, _d = { x:0, y:0, z:0 }, _p = { x:0, y:0, z:0 }, DOWN = { x:0, y:-1, z:0 };

/** collision shapes: a narrow body that clears the road in the deepest lean, the rider, and wheels, bars and pegs that only count when it lies on its side */
export function bikeShapes(v, add, opt) {
  const R = v.R, m = v.model, L = m.len, H = m.hei, r = m.wheels[0].r, lo = Math.max(.2, r*.95), hi = H*.78, hy = Math.max(.03, (hi-lo)/2-.06); add(R.ColliderDesc.roundCuboid(.05, hy, L/2-.06-r*.3, .06).setTranslation(0, (lo+hi)/2, 0));
  v.man = v.s.rider ? add(R.ColliderDesc.capsule(.28, .2).setTranslation(0, H*.75+.35, -.15)) : null; if (v.man && opt.rider === false) v.man.setEnabled(false);
  const S = Math.SQRT1_2, bar = (m.hands ? Math.abs(m.hands[0][0]) : .3), y1 = m.hands ? m.hands[0][1] : H*.85, z1 = m.hands ? m.hands[0][2] : .25; v.lying = [[bar-.03, .045, y1, z1], [.17, .05, lo+.06, -.05], ...m.wheels.map(w => [.025, w.r-.02, w.y, w.z, 1])].map(([a, q, y, z, disc]) => { const c = add((disc ? R.ColliderDesc.roundCylinder(a, q, .02) : R.ColliderDesc.capsule(a, q)).setRotation({ x:0, y:0, z:S, w:S }).setTranslation(0, y, z)); c.setFriction(.42); c.setEnabled(false); return c; });
}
/** masses with or without somebody in the saddle */
function weigh(v) {
  const s = v.s, m = v.model, M = v.mass, L = m.len, W = m.wid, H = m.hei; v.J = [M/12*(H*H+L*L)*.92, M/12*(W*W+L*L)*.98, M/12*(W*W+H*H)*.8]; v.body.setAdditionalMassProperties(M, { x:0, y:v.cg, z:v.zcg }, { x:v.J[0], y:v.J[1], z:v.J[2] }, ID, true);
  for (const w of v.wheels) { const f = w.front ? s.fF : s.fR; w.Fz0 = M*G*(w.front ? s.front : 1-s.front); w.k = w.Fz0/G*(2*Math.PI*f)**2; const c = 2*Math.sqrt(w.k*w.Fz0/G); w.cB = c*.42; w.cR = c*.62; w.sd = Math.min(w.Fz0/w.k*.98, .1); }
}
export function setRider(v, on) { on = !!on; if (v.manned === on) return; v.manned = on; v.mass = v.s.mass+(on ? v.s.rider || 0 : 0); v.cg = on ? v.s.cg : Math.min(v.s.cg, v.model.hei*.42); if (v.man) v.man.setEnabled(on); const M = v.R.CoefficientCombineRule; for (const c of [v.colliders?.[0], v.man]) if (c) { c.setFriction(on ? 0 : .32); c.setFrictionCombineRule(on ? M.Min : M.Average); } /* with somebody on it, it glides along walls: friction there held it for ever */ weigh(v); }
function start(v, on = v.mass > v.s.mass) {
  const W = v.wheels, q = v.two = { F:W.find(w => w.front), R:W.find(w => !w.front), nx:0, ny:1, nz:0, mu:1, hb:0, side:0, hit:0, on:0, ex:0, ey:0, ez:0, px:0, py:0, pz:0, cs:0, alat:0, burn:0, air:0, vy:0, pop:0, t:0 };
  for (const w of W) { w.raise = 0; w.rho = clamp((w.w || .1)*.45, .012, .07); w.vf = w.vl = w.e = w.ex = 0; } v.lead = 0; v.nose = 0; v.foot = 1; v.crank ??= 0; v.wet ??= 0; v.scrape = 0; v.wob = 0; v.manned = null; setRider(v, on); return q;
}
/** the ride is over: from now on the machine is a loose body */
export function drop(v, why = 'hit', side = 0) {
  if (v.fallen) return; const q = v.two || start(v); v.fallen = { why, t:0, vx:q.hit > 1 ? q.px : v.vx, vy:q.hit > 1 ? q.py : v.vy, vz:q.hit > 1 ? q.pz : v.vz, dv:q.hit }; setRider(v, false); for (const c of v.lying) c.setEnabled(true); v.parked = false; v.engineOn = false; v.body.setAngularDamping(1.1); v.body.wakeUp();
  const k = side || Math.sign(v.lean) || 1; _t.x = -v.fx*k*v.J[2]*1.6; _t.y = v.J[1]*k*.5; _t.z = -v.fz*k*v.J[2]*1.6; v.body.applyTorqueImpulse(_t, true); v.onFall?.(v, v.fallen);
}
/** back on its wheels, standing on the stand (`parked`) or held by the rider */
export function pickUp(v, parked = true) { v.fallen = null; const y = Math.atan2(v.fx, v.fz); for (const c of v.lying) c.setEnabled(false); v.body.setAngularDamping(.12); v.two = null; v.lean = 0; v.parked = parked; start(v, !parked); v.setPose(v.x, v.y+.02, v.z, y); v.scrape = 0; }

function loose(v, dt) { // lies or tumbles: only air, rolling wheels and sparks
  const f = v.fallen; f.t += dt; v.speed = Math.hypot(v.vx, v.vy, v.vz); v.grounded = 0; v.lean = Math.atan2(-v.ry, v.uy); v.slip = 0; for (const w of v.wheels) { w.hit = false; w.Fz = 0; w.slip = 0; w.om *= 1-dt*.6; w.rot += w.om*dt; w.s += (-w.sd-w.s)*dt*6; } v.steer += ((v.lean > 0 ? .5 : -.5)-v.steer)*dt*4; v.rpm *= 1-dt*2; v.we *= 1-dt*2; v.load = 0;
  if (v.uy > .45 && !v.body.isSleeping()) { const k = v.J[2]*7*(v.lean < 0 ? 1 : -1)*dt; _t.x = v.fx*k; _t.y = 0; _t.z = v.fz*k; v.body.applyTorqueImpulse(_t, true); f.still = 0; }     // nothing keeps it upright
  v.scrape = Math.abs(v.uy) < .75 && Math.abs(v.vy) < 2.5 ? v.speed : 0; f.still = v.speed < .12 && Math.abs(v.wx)+Math.abs(v.wy)+Math.abs(v.wz) < .15 ? (f.still || 0)+dt : 0; if (f.still > .4 && !v.body.isSleeping()) v.body.sleep();
}

/** highest ground under and shortly before the wheel: rolls over kerbs instead of hitting them */
function feel(v, w, dt, ax, ay, az, hx, hy, hz, V) {
  const R = v.R, W = v.world, ray = v.ray, cx = v.x+v.rx*w.x+v.ux*w.y+v.fx*w.z, cy = v.y+v.ry*w.x+v.uy*w.y+v.fy*w.z, cz = v.z+v.rz*w.x+v.uz*w.y+v.fz*w.z; w.hit = false; let s = -w.sd; _o.x = cx+ax*UP; _o.y = cy+ay*UP; _o.z = cz+az*UP; _d.x = -ax; _d.y = -ay; _d.z = -az; ray.origin = _o; ray.dir = _d; const max = UP+w.r+w.sd;
  const g = W.castRayAndGetNormal(ray, max+.25, false, undefined, v.groups, undefined, v.body, v.filter); let gs = -9; if (g) { const n = g.normal, nu = n.x*ax+n.y*ay+n.z*az; if (nu > .35) { gs = UP-g.timeOfImpact+w.r-w.rho+w.rho/nu; w.nx = n.x; w.ny = n.y; w.nz = n.z; w.nu = nu; w.other = g.collider; if (gs > -w.sd) { w.hit = true; s = gs; } } }
  if (!v.simple) {
    const rb = Math.max(w.r, .24), up = UP+rb-w.r; if (!w.ball) w.ball = new R.Ball(rb); _o.x = cx+ax*up; _o.y = cy+ay*up; _o.z = cz+az*up; const h = W.castShape(_o, ID, _d, w.ball, 0, UP+w.sd, false, undefined, v.groups, undefined, v.body, v.filter);
    if (h) { const n = h.normal1; let nx = n.x, ny = n.y, nz = n.z, nu = nx*ax+ny*ay+nz*az; if (nu < 0) { nx = -nx; ny = -ny; nz = -nz; nu = -nu; } const bs = UP-h.time_of_impact, side = Math.abs(nx*hz-nz*hx); if (nu > .12 && bs > s+.006 && side < .55 && (!w.hit || nx*w.nx+ny*w.ny+nz*w.nz < .97)) { w.hit = true; s = bs; w.other = h.collider; if (gs < -w.sd) { w.nx = 0; w.ny = 1; w.nz = 0; w.nu = Math.max(.5, ay); } } }
    // the rider sees the kerb coming and pulls: the wheel starts to rise before it touches
    let up2 = 0; const av = Math.abs(V); if (gs > -.2 && av > .5 && av < 24) { const far = clamp(av*(w.front ? .15 : .09), .16, 1.7)+w.r*.55, sg = V < 0 ? -1 : 1, bx = cx-ax*(w.r-gs), by = cy-ay*(w.r-gs), bz = cz-az*(w.r-gs); for (let j = 1; j <= 3; j++) { const d = far*j/3; _p.x = bx+hx*d*sg; _p.y = by+hy*d*sg+.5; _p.z = bz+hz*d*sg; ray.origin = _p; ray.dir = DOWN; const a = W.castRayAndGetNormal(ray, .62, false, undefined, v.groups, undefined, v.body, v.filter); if (a && a.normal.y > .85) { const step = .5-a.timeOfImpact; if (step > .035 && step < .27 && !a.collider.parent()?.isDynamic()) up2 = Math.max(up2, step*(1.12-.3*j)); } } }
    w.raise += clamp(up2-w.raise, -dt*4, dt*3.2); if (w.raise > .004 && gs > -.2 && gs+w.raise > s) { s = gs+w.raise; w.hit = true; }
  }
  w.sv = clamp((s-w.s)/dt, -6, 3.2+Math.abs(V)*.05); w.over = w.hit ? Math.max(0, s-w.sb) : 0; w.s = w.hit ? Math.min(s, w.sb+.05) : Math.max(s, w.s-2.4*dt);
}

/** one physics step of a machine that is being ridden or stands on its stand */
export function ride(v, dt) {
  const q = v.two || start(v), s = v.s, b = v.body, I = v.input, K = v.help, A = v.assist, W = v.wheels, F = q.F, R = q.R; if (v.fallen) return loose(v, dt); const M = v.mass, V = v.vlong, aV = Math.abs(V), wet = v.wet || 0, ped = s.man;
  // ---------------------------------------------------------------- hits: what changed the speed besides our own forces since the last step
  if (q.on) { const dx = v.vx-q.ex, dz = v.vz-q.ez, d = Math.hypot(dx, dz); if (q.hit < .4) { q.px = q.lx; q.py = q.ly; q.pz = q.lz; } q.hit = q.hit*(1-dt/.09)+(d > .03 ? d : 0); if (d > .25) v.wob = Math.min(1, v.wob+d*.3); } q.lx = v.vx; q.ly = v.vy; q.lz = v.vz;
  if (v.manned !== null && q.hit > (s.toss || 6)*(v.soft || 1)*(K > .95 ? 1.3 : K && K < .5 ? .85 : 1)*(v.parked || !v.manned ? .35 : 1)) { const sd = v.rx*(v.vx-q.px)+v.rz*(v.vz-q.pz); drop(v, 'hit', sd > .3 ? 1 : sd < -.3 ? -1 : 0); return loose(v, dt); }
  // ---------------------------------------------------------------- frame of the road
  let { nx, ny, nz } = q; const fn = v.fx*nx+v.fy*ny+v.fz*nz; let hx = v.fx-nx*fn, hy = v.fy-ny*fn, hz = v.fz-nz*fn, m = 1/Math.max(1e-4, Math.hypot(hx, hy, hz)); hx *= m; hy *= m; hz *= m; const lx = ny*hz-nz*hy, ly = nz*hx-nx*hz, lz = nx*hy-ny*hx, rn = v.rx*nx+v.ry*ny+v.rz*nz, un = v.ux*nx+v.uy*ny+v.uz*nz;
  const lean = Math.atan2(-rn, un > 0 ? Math.sqrt(Math.max(0, 1-rn*rn)) : -Math.sqrt(Math.max(0, 1-rn*rn))), nose = Math.asin(clamp(fn, -1, 1)), wN = v.wx*nx+v.wy*ny+v.wz*nz, wL = -(v.wx*hx+v.wy*hy+v.wz*hz), wP = -(v.wx*lx+v.wy*ly+v.wz*lz); v.lean = lean; v.nose = nose;
  if (Math.abs(lean) > 1.25 || Math.abs(nose) > 1.45) { drop(v, 'over'); return loose(v, dt); }
  let ax = nx-v.rx*rn, ay = ny-v.ry*rn, az = nz-v.rz*rn; m = 1/Math.max(1e-4, Math.hypot(ax, ay, az)); ax *= m; ay *= m; az *= m;                    // up, in the plane of the wheels
  // ---------------------------------------------------------------- wheels on the ground, springs
  let ng = 0, sum = 0, gx = 0, gy = 0, gz = 0; for (const w of W) { feel(v, w, dt, ax, ay, az, hx, hy, hz, V); if (!w.hit) { w.Fz = 0; continue; } let f = w.Fz0+w.k*w.s+clamp((w.sv > 0 ? w.cB : w.cR)*w.sv, -w.Fz0*.9, w.Fz0*(w.sv > 2.6 ? 1.1 : .8)); if (w.over > 0) f += w.k*5*w.over; else if (w.s > w.sb*.7) f += w.k*2*(w.s-w.sb*.7); w.Fz = clamp(f, 0, w.Fz0*5.5); if (w.Fz > 0) { ng++; sum += w.Fz; gx += w.nx; gy += w.ny; gz += w.nz; } }
  const was = v.grounded; v.grounded = ng; if (ng) { if (!was && q.air > .25 && v.manned && q.vy < -(8.5+2*K)) { drop(v, 'landing'); return loose(v, dt); } v.airT = q.air = 0; } else { v.airT += dt; q.air += dt; q.vy = v.vy; gx = 0; gy = 1; gz = 0; }
  { const r = ng ? dt*9 : dt*2, k = 1/Math.max(1e-4, Math.hypot(gx, gy, gz)); q.nx += (gx*k-q.nx)*r; q.ny += (gy*k-q.ny)*r; q.nz += (gz*k-q.nz)*r; const e = 1/Math.hypot(q.nx, q.ny, q.nz); q.nx *= e; q.ny *= e; q.nz *= e; }
  const on = ng/2, gnd = ng ? 1 : 0;
  // ---------------------------------------------------------------- wishes: steering, hand brake, tricks
  const full = s.lat*(.66+.41*K)*q.mu, lock = s.steer*Math.PI/180, lim = Math.min(lock, Math.atan(v.wb*full/Math.max(1, V*V))); v.lim = lim; const want = V*Math.tan(I.steer*lim)/v.wb, both = I.throttle > .5 && (I.brake > .3 || I.hand > .1) && aV < 1.6 && !ped && !v.simple; q.burn += clamp((both ? 1 : 0)-q.burn, -dt*6, dt*4);
  const hbT = I.hand > .1 && V > 2 && !both ? 1 : 0; q.hb += clamp(hbT-q.hb, -dt/.09, dt/.09); v.hb = q.hb; if (I.hand > .1) v.handT = K ? .15 : .6; else v.handT = Math.max(0, v.handT-dt); const spin = !v.simple && R.Fz > 0 && I.throttle > .6 && V > 3 ? R.slip : 0, S = v.side = clamp(v.side ?? 0, 0, 1)+clamp(q.hb*Math.min(1, Math.abs(I.steer)*2+Math.abs(v.lead)*3)-(v.side ?? 0), -dt/.09, dt/.12);
  // speed of the point the machine turns about: the rear tyre, in a slide the front tyre
  const zP = v.zr+(v.zf-v.zr)*S, dz = v.zcg-zP, ox = v.ux*v.cg+v.fx*dz, oy = v.uy*v.cg+v.fy*dz, oz = v.uz*v.cg+v.fz*dz, px = v.vx-(v.wy*oz-v.wz*oy), py = v.vy-(v.wz*ox-v.wx*oz), pz = v.vz-(v.wx*oy-v.wy*ox), pl = px*lx+py*ly+pz*lz, ph = px*hx+py*hy+pz*hz;
  const lead = ph > 1 ? -Math.atan2(pl, ph)*Math.min(1, (ph-1)/2) : 0; v.lead = lead; const swing = q.hb*I.steer*clamp(1.02-V*.027, .4, .95)*(ped ? .9 : 1)+I.steer*spin*.35*(1-K*.45);
  // full gas and full lock at speed: the rider rolls off the gas until the bend fits into a street corner
  const vc = Math.sqrt(full*10.5), turnIn = !v.simple && K && Math.abs(I.steer) > .72 && V > vc && !hbT ? 1 : 0; q.cs = clamp(q.cs+clamp(turnIn-q.cs, -dt/.16, dt/.26), 0, 1); const ease = K*q.cs*q.cs, fast = clamp((V-vc)/3, 0, 1);
  // ---------------------------------------------------------------- turning rate and lean
  const part = clamp(1-(aV-3)/11, .48, 1), wLean = aV > 2 ? G*Math.tan(clamp(lean/s.tilt, -1.1, 1.1))/V : want, wRef = (want*part+wLean*(1-part))*(1-S)+S*(aV > 2 ? q.alat/V : 0)+clamp((swing-lead)*(q.hb > .5 ? 6 : 9), -2.8, 2.8)*(V > 1.2 ? 1 : 0)+q.burn*I.steer*1.9; const pull = ped && I.throttle > .5 && I.brake > .5 && V > 1;
  const aN = clamp((wRef-wN)*(v.simple ? 14 : 19), -24, 24)*(ng ? .5+.5*on : 0), stood = aV < .85 && I.throttle < .05 && !v.parked ? 1 : 0; v.foot += clamp(stood-v.foot, -dt*4.5, dt*5); const cross = Math.atan2(ly, ny);
  const wob = v.wob > .01 ? (v.wob *= 1-dt*2.4, Math.sin((q.t += dt)*17)*v.wob*.07*Math.min(1, aV/5)) : 0, leanT = v.parked ? (v.model.parkLean || .02) : (Math.atan((want*V*(1-S)+q.alat*.8*S)/G)*s.tilt+I.steer*.07*clamp(1-aV/7, 0, 1)*Math.min(1, aV/1.2)+wob)*gnd+(gnd ? 0 : lean*.55)+.055*v.foot+cross;
  const rate = s.flick*clamp(1.12-aV/90, .62, 1)*(ng ? 1 : .5), rT = clamp((leanT-lean)*(v.parked ? 5 : 8.2), -rate, rate), aL = clamp((rT-wL)*27, -70, 70);
  // ---------------------------------------------------------------- engine, gears
  v.gearbox(dt, V); const ratio = v.gear > 0 ? s.gears[v.gear-1]*s.final : v.gear < 0 ? -(s.gears[0]*s.final*1.05) : 0, back = v.gear < 0, vmax = back ? 1.7 : (s.top/3.6)*(ped && I.sprint ? s.sprint || 1.4 : 1); let thr = v.engineOn && v.shiftT <= 0 ? I.throttle*(1-.92*ease*fast)*clamp((vmax-aV)/(s.ev ? .5 : 1.6), 0, 1) : 0; if (!both && !back) { thr *= v.tcsCut(V); if (K && !s.ev && !ped && ratio) thr *= Math.min(1, M*(s.pull || 9)*(1.25-.25*Math.min(1, K*1.2))*R.r/(Math.abs(ratio)*.92*Math.max(1, v.engineTorque(v.rpm, 1)))); }
  const hold = !v.parked && I.throttle < .02 && I.brake < .02 && aV < .9 ? 1 : 0, use = Math.min(1, Math.abs(q.alat)/(full*1.25)), left = Math.sqrt(Math.max(.3, 1-use*use)), bias = clamp(.62+.02*s.stop, .6, .86), totB = M*s.stop*(.8+.24*K)*W[0].r;
  // the pull of legs or of a small motor: strong at walking pace, then the power decides
  const cads = ped ? (I.sprint ? ped[1] : ped[0])*(1+1.1*clamp(1-aV/6.5, 0, 1)) : 0, ice = !s.ev && !ped, Ie = .02; let we = v.we, om = R.om, lastC = 0; const h = dt/SUB;
  for (const w of W) {
    w.brk = pull ? 0 : w.front ? I.brake*totB*bias : I.brake*totB*(1-bias); if (!w.front && I.hand > .1 && !both) w.brk = Math.max(w.brk, I.hand*w.Fz0*w.r*2.4); if (both) w.brk = w.front ? totB : 0; if (v.parked) w.brk = Math.max(w.brk, w.Fz0*w.r*1.2); else if (hold) w.brk = Math.max(w.brk, w.Fz0*w.r*.35); w.Fx = w.Fy = 0; w.sFx = 0; if (!w.hit || w.Fz <= 0) continue;
    const cy = w.y+w.s; w.cx = v.x+v.ux*cy+v.fx*w.z-ax*(w.r-w.rho)-nx*w.rho; w.cy = v.y+v.uy*cy+v.fy*w.z-ay*(w.r-w.rho)-ny*w.rho; w.cz = v.z+v.uz*cy+v.fz*w.z-az*(w.r-w.rho)-nz*w.rho; const cx = w.cx-v.x-v.ux*v.cg-v.fx*v.zcg, ky = w.cy-v.y-v.uy*v.cg-v.fy*v.zcg, cz = w.cz-v.z-v.uz*v.cg-v.fz*v.zcg, qx = v.vx+v.wy*cz-v.wz*ky, qy = v.vy+v.wz*cx-v.wx*cz, qz = v.vz+v.wx*ky-v.wy*cx;
    w.lx = lx; w.lz = lz; w.arm = cx*hx+ky*hy+cz*hz; w.vf = qx*hx+qy*hy+qz*hz; w.vl = qx*lx+qy*ly+qz*lz; const g = v.groundInfo ? v.groundInfo(w.cx, w.cy, w.cz, w.other) : 0, sf = SURFACE[g] || SURFACE[0]; w.surf = g; w.roll = sf.roll; w.fr = sf.mu; w.D = s.mu*sf.mu*v.muScale*(1-.3*wet)*(1+.32*K)*w.Fz*left*(w.burst ? .55 : 1); w.V = Math.abs(w.vf); w.kp = g === 5 || g === 6 || g === 7 ? .16 : .092; w.emax = 1+14*Math.min(1, Math.hypot(w.vf, w.om*w.r*.5)/3);
  }
  q.mu += (((F.Fz > 0 ? F.fr : 0)+(R.Fz > 0 ? R.fr : 0))/(ng || 1)*v.muScale*(1-.3*wet)-q.mu)*(ng ? dt*8 : 0);
  for (let i = 0; i < SUB; i++) for (const w of W) {
    let T = 0; if (!w.front && ratio && !v.dead) {
      if (ped) T = v.engineOn ? Math.min(cads/Math.max(.9, aV), s.push*M)*w.r*thr*(back ? -.5 : 1) : 0;
      else if (back) T = -Math.min(M*2.2, 420)*w.r*thr;                                                                             // backwards: the feet push
      else if (ice) { const ws = om*ratio, rpm = we*9.5493, idle = s.idle, open = v.shiftT > 0 ? 0 : 1, launch = idle*(1+2.6*thr); let Te = v.engineOn ? v.engineTorque(rpm, thr) : -s.nm*.15; if (v.engineOn && rpm < idle*1.05) Te += clamp((idle*1.05-rpm)/idle*4, 0, 1)*s.nm*.8; const cap = open*s.nm*2*clamp((rpm-idle*.92)/(launch*.7), 0, 1), lockC = Math.abs(ws)*9.5493 > idle*2.2 ? open*s.nm*2.2 : cap, Tc = clamp((we-ws)*s.nm*.16, -lockC, lockC); we += (Te-Tc)/Ie*h; if (we < 0) we = 0; T = Tc*ratio*.92; lastC = Tc; }
      else { const wm = Math.abs(om*ratio), P = s.kw*1000*v.power*(1+.35*K); T = (Math.min(s.nm*(1+.3*K), P/Math.max(1, wm))*thr-(thr < .05 && Math.abs(om) > 2 ? Math.sign(om)*s.nm*.09 : 0))*ratio*.95; we = wm; }
    } else if (!w.front && ice) { const rpm = we*9.5493; we += (v.engineOn ? v.engineTorque(rpm, I.throttle)+(rpm < s.idle ? s.nm*.5 : 0) : -s.nm*.2)/Ie*h; if (we < 0) we = 0; }
    const In = w.I+(!w.front && ice && ratio ? Ie*ratio*ratio*.22 : 0); if (!(w.Fz > 0)) { let o = w.om+T/In*h; const db = (w.brk+.6)/In*h; w.om = o > db ? o-db : o < -db ? o+db : 0; w.ux = 0; w.e = w.ex = 0; if (!w.front) om = w.om; continue; }
    const Vs = w.om*w.r-w.vf, Lx = .17; let ux = (w.ux+Vs*h)/(1+w.V*h/Lx), ex = ux/Lx/w.kp; if (Math.abs(ex) > w.emax) { ex = Math.sign(ex)*w.emax; ux = ex*Lx*w.kp; } w.ux = ux; w.ex = ex; w.e = Math.abs(ex); const dmp = w.V < 1.5 ? (1.5-w.V)/1.5 : 0, Fx = (w.e > 1e-4 ? w.D*curve(w.e)/w.e : w.D*C*B)*ex+dmp*clamp(Vs*w.Fz0*.25, -w.D*.3, w.D*.3); w.sFx += Fx;
    let Tb = w.brk; if (A.abs && !(I.hand > .1 && !w.front) && Tb > 0 && w.V > 1.6) { w.abs = clamp(w.abs+clamp((1.04+(w.vf > 0 ? ex : -ex))*22, -30, 9)*h, .06, 1); Tb *= w.abs; } else w.abs = 1; Tb += w.Fz*.012*w.roll*w.r*(w.burst ? 6 : 1); let o = w.om+(T-Fx*w.r)/In*h; const db = Tb/In*h; w.om = o > db ? o-db : o < -db ? o+db : 0; if (!w.front) om = w.om;
  }
  v.we = we; v.rpm = we*9.5493; v.load = ped ? I.throttle : clamp(lastC/(s.nm || 1), -1, 1.2);
  // ---------------------------------------------------------------- forces along the road, pitch
  let fX = 0, fY = 0, fZ = 0, tP = 0, drive = 0, slow = 0; const hc = v.cg*un; for (const w of W) { w.rot += w.om*dt; if (!(w.Fz > 0)) { w.slip = 0; continue; } const Fx = w.sFx/SUB*(1-S); w.Fx = Fx; fX += nx*w.Fz+hx*Fx; fY += ny*w.Fz+hy*Fx; fZ += nz*w.Fz+hz*Fx; tP += w.Fz*w.arm+Fx*hc; if (Fx < 0) slow -= Fx/M; else drive += Fx/M; const vs = Math.abs(w.om*w.r-w.vf); w.slip = Math.max(vs > .6 ? clamp((w.e-1.05)/2.2, 0, 1)*clamp(vs/4, 0, 1) : 0, w.front ? 0 : clamp((Math.abs(lead)-.1)/.35, 0, 1)*clamp(aV/5, 0, 1)); } v.slip = Math.max(F.slip, R.slip);
  const trick = !v.simple && (ped ? pull : I.trick) ? 1 : 0, L = s.lift || [0, 0], N = s.tail || [0, 0], low = clamp(1-Math.abs(I.steer)*1.3, 0, 1)*(1-S), up = R.Fz > 0 && (trick && I.throttle > .25 || I.brake < .1 && !I.hand) && V > .8 && !back;
  const upT = !up ? 0 : (trick && I.throttle > .25 ? L[1]*Math.min(1, .55+I.throttle*.45) : I.throttle > .9 && !v.simple ? L[0]*clamp((15-V)/7, 0, 1)*clamp(drive/7, 0, 1) : 0)*low, dnT = F.Fz > 0 && I.brake > .5 && V > 1.2 && !both && !trick || trick && I.brake > .5 && !ped ? (trick ? N[1]*clamp(V/5, 0, 1) : N[0]*clamp((V-1.5)/4, 0, 1))*low+.02 : 0;
  // the natural pitch comes from springs, gas and brake (aP); the rider adds what he wants or what he must catch (aS), and the body turns about the wheel that carries
  let aP = tP/v.J[0], aS = 0, zq = v.zr; if (upT > .01) aS = clamp((upT-nose)*34-wP*9.5, -26, 26)-Math.min(0, aP)*(F.Fz > 0 ? .3 : 1)-Math.max(0, aP)*.8; else if (dnT) { zq = v.zf; if (trick) aS = clamp((-dnT-nose)*42-wP*11, -26, 26)-aP; else if (nose < -dnT*.6) aS = Math.max(0, clamp((-dnT-nose)*60-wP*13, -30, 30)-aP); }
  else if (ng === 1) { const f = F.Fz > 0; zq = f ? v.zf : v.zr; aS = clamp(-nose*30-wP*9, -22, 22)-aP*.85; } else if (!ng) { const t = clamp(Math.atan2(v.vy, Math.max(3, aV))*.55, -.35, .3)+(I.throttle-I.brake)*(I.trick || ped ? .32 : .16); aS = clamp((t-nose)*16-wP*6, -12, 12); }
  if (q.pop > 0) { q.pop -= dt; aS += (.2-nose)*60; }
  // ---------------------------------------------------------------- put together: the servo turns about the tyres, so the body gets the matching push
  const wx = nx*wN-hx*wL, wy = ny*wN-hy*wL, wz = nz*wN-hz*wL, bx = nx*aN-hx*aL, by = ny*aN-hy*aL, bz = nz*aN-hz*aL, ix = wy*oz-wz*oy, iy = wz*ox-wx*oz, iz = wx*oy-wy*ox, ex = by*oz-bz*oy+wy*iz-wz*iy, ey = bz*ox-bx*oz+wz*ix-wx*iz, ez = bx*oy-by*ox+wx*iy-wy*ix;
  const slid = q.hb > .3 || S > .5, grip = slid ? full*.74 : full*1.45, alat = gnd*clamp(ph*wN*(1-S)-pl*(v.parked ? 20 : 14), -grip, grip);  const co = Math.cos(lead), si = Math.sin(lead), turnA = gnd*S*Math.min(1, Math.abs(lead)/.25)*Math.sign(lead)*full*.66*Math.min(1, aV/4), slowA = gnd*S*(2.6+3.4*Math.abs(si))*q.mu*Math.min(1, aV/1.5), sl = M*(alat*(1-S)+turnA*co+slowA*si+gnd*clamp(ex*lx+ey*ly+ez*lz, -30, 30)), sf = M*(slowA*-co+turnA*si+gnd*clamp(ex*hx+ey*hy+ez*hz, -14, 14)), sn = gnd*Math.max(-sum, M*clamp(ex*nx+ey*ny+ez*nz+(aS ? (aP+aS)*(v.zcg-zq) : 0), -9, 14)); fX += lx*sl+nx*sn+hx*sf; fY += ly*sl+ny*sn+hy*sf; fZ += lz*sl+nz*sn+hz*sf; F.Fy = R.Fy = sl*.5; q.alat += (alat*(1-S)+turnA-q.alat)*Math.min(1, dt*30);
  const air = .6*v.speed*s.cda; fX -= v.vx*air; fY -= v.vy*air; fZ -= v.vz*air; if (ease > .01 && ng) { const a = M*ease*clamp((V-vc)*1.7, 0, 10)*(I.throttle > .1 ? 1 : .35); fX -= hx*a; fY -= hy*a; fZ -= hz*a; }
  aP += aS; const cx = nx*aN-hx*aL-lx*aP, cy = ny*aN-hy*aL-ly*aP, cz = nz*aN-hz*aL-lz*aP, tr = (cx*v.rx+cy*v.ry+cz*v.rz)*v.J[0]*dt, tu = (cx*v.ux+cy*v.uy+cz*v.uz)*v.J[1]*dt, tf = (cx*v.fx+cy*v.fy+cz*v.fz)*v.J[2]*dt;
  _i.x = fX*dt; _i.y = fY*dt; _i.z = fZ*dt; b.applyImpulse(_i, true); _t.x = v.rx*tr+v.ux*tu+v.fx*tf; _t.y = v.ry*tr+v.uy*tu+v.fy*tf; _t.z = v.rz*tr+v.uz*tu+v.fz*tf; b.applyTorqueImpulse(_t, true); q.on = 1; q.ex = v.vx+_i.x/M; q.ez = v.vz+_i.z/M;
  // ---------------------------------------------------------------- what others look at: handlebar, pedals, g-forces
  const turn = aV > .7 ? clamp(Math.atan(v.wb*wN/Math.max(1.2, V < 0 ? -V : V))*(V < 0 ? -1 : 1), -lock, lock) : I.steer*lock*.85, bar = clamp(turn*clamp(1.15-aV/40, .6, 1)-lead*.95+wob*1.5+I.steer*.05, -lock, lock); v.steer += clamp((bar-v.steer)*dt*18, -dt*6, dt*6); F.delta = v.steer; if (ped && I.throttle > .05 && V > .2 && !back) v.crank += R.om/(v.model.crank?.ratio || 2.4)*dt;
  v.gx += ((fX*hx+fY*hy+fZ*hz)/(M*G)-v.gx)*.2; v.gy += (alat/G-v.gy)*.2; v.refY = wRef;
  if (v.parked && v.speed < .05 && Math.abs(wN) < .02 && Math.abs(wL) < .02 && ng === 2) { v.still = (v.still || 0)+dt; if (v.still > .5) { b.sleep(); v.still = 0; q.on = 0; } } else v.still = 0;
  // without a rider it rolls on for a moment and then tips over
  if (!v.manned && !v.parked && aV < 1.6) drop(v, 'tip');
}
/** bicycle, e-scooter: a jump with the machine, k 0..1 */
export function hop(v, k = 1) { const q = v.two; if (!q || v.fallen || v.grounded < 1 || q.pop > 0 || v.vy > 1) return false; q.pop = .12; const j = v.mass*(1.6+1.5*k); _i.x = 0; _i.y = j; _i.z = 0; v.body.applyImpulse(_i, true); return true; }
