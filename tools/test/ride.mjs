// Measures how vehicles ride and drive, without a browser: node tools/test/ride.mjs [game folder] [types|cars|bikes] [tests] [fps=60] [wet=0] [json]
//   node tools/test/ride.mjs game bikes            table of every two-wheeler
//   node tools/test/ride.mjs game cars print       exact end positions of the same drive with every car: compare two versions with diff
// Keys go through the same smoothing as in player.js, physics runs at 120 steps a second, `fps` = pictures a second.
import { resolve } from 'path'; import { pathToFileURL } from 'url'; import { readFileSync } from 'fs';
const arg = process.argv.slice(2), opt = Object.fromEntries(arg.filter(a => /=/.test(a)).map(a => a.split('='))), pos = arg.filter(a => !/=/.test(a)), root = resolve(pos[0] || 'game'), get = f => import(pathToFileURL(resolve(root, f)).href);
const R0 = await get('js/lib/rapier.js'), R = R0.default || R0; await R.init(); const { Vehicle } = await get('js/phys/vehicle.js'), { SPEC, ASSIST, spec } = await get('data/vehicles.js'), clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const types = JSON.parse(readFileSync(resolve(opt.pack || new URL('../../game/assets/vehicles/vehicles.pack.json', import.meta.url).pathname), 'utf8')).meta.types, H = 1/120, FPS = +(opt.fps || 60), WET = +(opt.wet || 0), HELP = opt.help || 'normal', D = 57.29578;
const bikes = Object.keys(SPEC).filter(k => spec(k).bike), cars = Object.keys(SPEC).filter(k => !spec(k).bike && types[k] && k !== 'cart'), want = pos[1] || 'bikes', list = want === 'bikes' ? bikes : want === 'cars' ? cars : want.split(','), tests = pos[2] ? pos[2].split(',') : null;
const groups = (m, f) => ((m << 16) | f) >>> 0, CAR = groups(2, 0xffff), WHEEL = groups(0xffff, 1|2|64|128), ST = groups(1, 0xffff);

/** a world with a flat road; o.kerb = [z, height] a pavement that starts there */
class Pad {
  constructor(type, o = {}) {
    this.w = new R.World({ x:0, y:-9.81, z:0 }); this.w.timestep = H; this.w.numSolverIterations = 4; this.acc = 0; this.t = 0; this.eq = new R.EventQueue(true); const box = (x, y, z, a, b, c, q) => this.w.createCollider(R.ColliderDesc.cuboid(a, b, c).setTranslation(x, y, z).setRotation(q || { x:0, y:0, z:0, w:1 }).setFriction(.8).setCollisionGroups(ST)); box(0, -.5, 0, 3000, .5, 3000); if (o.kerb) box(0, o.kerb[1]/2-.5, o.kerb[0]+500, 900, o.kerb[1]/2+.5, 500); if (o.wall) box(0, 1.5, o.wall+.5, 50, 1.5, .5); if (o.ramp) { const a = o.ramp[1]; box(0, -Math.cos(a)*.5, o.ramp[0]+Math.sin(a)*200, 900, .5, 200*1.02, { x:-Math.sin(a/2), y:0, z:0, w:Math.cos(a/2) }); }
    const v = this.v = new Vehicle(R, this.w, type, types[type], { x:0, y:.05, z:0 }, o.yaw || 0, { groups:CAR, wheelGroups:WHEEL, groundInfo:() => 0, ccd:true }); v.assist = ASSIST[HELP]; v.help = v.assist.help; if (o.setup) o.setup(v); if (WET) v.muScale = 1-.3*WET; if (WET) v.wet = WET; this.fwd = this.back = this.steer = 0; v.read(); this.run(.5, {}); }
  /** one picture: k = { gas, brake, steer (+1 = left), hand, stick } */
  frame(k) { const dt = 1/FPS, v = this.v, f = k.gas || 0, b = k.brake || 0; this.fwd = f > this.fwd ? Math.min(f, this.fwd+dt*6) : Math.max(f, this.fwd-dt*9); this.back = b > this.back ? Math.min(b, this.back+dt*7) : Math.max(b, this.back-dt*12);
    const s = k.steer || 0, q = this.steer, sp = Math.abs(v.vlong), up = k.analog ? 18 : Math.abs(q) < .5 ? 15 : 9.5-Math.min(3.5, sp*.08), r = s*q < 0 ? 17 : Math.abs(s) < Math.abs(q) ? 12 : up; this.steer = q+clamp(s-q, -r*dt, r*dt); if (v.rider) v.rider(k, dt); v.drive(this.fwd, this.back, this.steer, k.hand ? 1 : 0); if (k.sprint !== undefined) v.input.sprint = k.sprint; if (k.hop !== undefined) v.input.hop = k.hop;
    this.acc = Math.min(this.acc+dt, .1); while (this.acc >= H-1e-9) { v.step(H); this.w.step(this.eq); this.acc -= H; } v.read(); this.t += dt; }
  /** runs `s` seconds; k may be a function of the time since the start; f is called after every picture and stops the run when it returns true */
  run(s, k, f) { const n = Math.round(s*FPS); for (let i = 0; i < n; i++) { this.frame(typeof k === 'function' ? k(i/FPS) : k); if (f && f((i+1)/FPS)) return (i+1)/FPS; } return s; }
  speed(v) { this.v.read(); this.v.setSpeed(v/3.6); this.v.read(); }
  get yaw() { return Math.atan2(this.v.fx, this.v.fz); }
  /** keys that hold a speed */
  hold(v) { const d = v/3.6-this.v.vlong; return { gas:clamp(.18+d*.9), brake:clamp(-d*.25-.1) }; }
  free() { this.w.free(); }
}
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), lean = v => Math.atan2(v.ry, v.uy)*D, n1 = (x, d = 1) => x === null || x === undefined || !Number.isFinite(x) ? '-' : x.toFixed(d), pitch = v => Math.asin(clamp(v.fy, -1, 1))*D;

const T = {
  /** steady turn with the key held: radius, lean, slip angle, time until 90 % of the turning is reached */
  turn(type, kmh) {
    const p = new Pad(type), v = p.v; p.speed(kmh); p.run(1, () => p.hold(kmh)); let r = 0, l = 0, b = 0, w = 0, n = 0, first = null; const log = []; let last = p.yaw; p.run(5, () => ({ ...p.hold(kmh), steer:1 }), t => { const y = p.yaw, d = wrap(y-last)*FPS; last = y; log.push([t, d]); if (t > 3.4) { w += d; r += v.speed/Math.max(.001, Math.abs(d)); l += lean(v); b += v.beta*D; n++; } }); w /= n; r /= n; for (const [t, d] of log) if (Math.abs(d) > Math.abs(w)*.9) { first = t; break; } const end = v.speed*3.6; p.free(); return { r, w:w*D, lean:l/n, beta:b/n, t90:first, v:end };
  },
  /** gas held + key: time and speed when the direction has changed by 90 degrees, way sideways */
  corner(type, kmh) { const p = new Pad(type), v = p.v; p.speed(kmh); p.run(.6, { gas:1 }); const y0 = p.yaw, x0 = v.x, z0 = v.z, v0 = v.speed*3.6; let a = 0, last = y0, bm = 0; const t = p.run(8, { gas:1, steer:-1 }, () => { a += wrap(p.yaw-last); last = p.yaw; bm = Math.max(bm, Math.abs(v.beta)); return Math.abs(a) > Math.PI/2; }), f = (v.x-x0)*Math.sin(y0)+(v.z-z0)*Math.cos(y0); const o = { t:t < 8 ? t : null, v0, v:v.speed*3.6, fwd:f, beta:bm*D, up:v.up }; p.free(); return o; },
  /** full left, then full right: seconds until the machine turns the other way with 80 % of the full rate */
  flick(type, kmh) { const p = new Pad(type), v = p.v; p.speed(kmh); p.run(1, () => p.hold(kmh)); let last = p.yaw, w0 = 0, n = 0; p.run(2.2, () => ({ ...p.hold(kmh), steer:1 }), t => { const d = wrap(p.yaw-last)*FPS; last = p.yaw; if (t > 1.6) { w0 += d; n++; } }); w0 /= n; let z = null, bm = 0; const l0 = lean(v), t = p.run(4, () => ({ ...p.hold(kmh), steer:-1 }), t => { const d = wrap(p.yaw-last)*FPS; last = p.yaw; bm = Math.max(bm, Math.abs(v.beta)); if (z === null && lean(v)*l0 < 0) z = t; return d*Math.sign(w0) < -.8*Math.abs(w0); }); const o = { t:t < 4 ? t : null, zero:z, lean0:l0, lean1:lean(v), beta:bm*D }; p.free(); return o; },
  /** a short tap on the key: how much the direction changes and how long it takes until it runs straight again */
  tap(type, kmh) { const p = new Pad(type), v = p.v; p.speed(kmh); p.run(1, () => p.hold(kmh)); const y0 = p.yaw; let last = y0, calm = 0, end = null, first = null; p.run(3, t => ({ ...p.hold(kmh), steer:t < .15 ? 1 : 0 }), t => { const d = Math.abs(wrap(p.yaw-last)*FPS)*D; last = p.yaw; if (first === null && d > 3) first = t; if (t > .16) { if (d < 2.5 && Math.abs(lean(v)) < 4) { if (!calm) end = t; calm++; } else calm = 0; } }); const o = { deg:wrap(p.yaw-y0)*D, settle:calm ? end-.15 : null, first }; p.free(); return o; },
  accel(type) { const p = new Pad(type), v = p.v, at = {}, x0 = v.z; let pm = 0, wheel = 0; p.run(28, { gas:1 }, t => { const k = v.speed*3.6; pm = Math.max(pm, pitch(v)); if (!v.wheels[0].hit) wheel += 1/FPS; for (const g of [15, 25, 50, 80, 100]) if (!at[g] && k >= g) at[g] = t; return false; }); const o = { at, top:v.speed*3.6, pitch:pm, wheel, side:v.x }; p.free(); return o; },
  brake(type, kmh, k = { brake:1 }) { const p = new Pad(type), v = p.v; p.speed(kmh); p.run(.8, () => p.hold(kmh)); const z0 = v.z, v0 = v.speed*3.6; let pm = 0, rear = 0; const t = p.run(12, k, () => { pm = Math.min(pm, pitch(v)); if (!v.wheels[1].hit) rear += 1/FPS; return v.vlong < .3; }), o = { d:Math.hypot(v.z-z0, v.x), t:t < 12 ? t : null, v0, pitch:pm, rear, up:v.up, yaw:p.yaw*D }; p.free(); return o; },
  /** hand brake and key for .9 s, then only gas: widest slip angle, turn, seconds until it runs straight again */
  slide(type, kmh, hold = .9) { const p = new Pad(type), v = p.v; p.speed(kmh); p.run(.8, () => p.hold(kmh)); let bm = 0, y0 = p.yaw; p.run(hold, { hand:1, steer:1 }, () => { bm = Math.max(bm, Math.abs(v.beta)); }); const v1 = v.speed*3.6, turned = wrap(p.yaw-y0)*D, b1 = v.beta*D; let low = 1; const t = p.run(4, { gas:1 }, () => { low = Math.min(low, v.up); return Math.abs(v.beta) < .06 && Math.abs(v.yawRate) < .12 && Math.abs(lean(v)) < 8; }); const o = { beta:bm*D, b1, turned, v1, end:t < 4 ? t : null, low }; p.free(); return o; },
  /** over a pavement edge of h metres, at an angle (degrees from straight on) */
  kerb(type, kmh, h = .14, ang = 0) { const a = ang/D, p = new Pad(type, { kerb:[14, h], yaw:a }), v = p.v; p.speed(kmh); const v0 = kmh; let low = 1, pm = 0, ym = 0, st = 0; p.run(3.2+40/kmh, () => p.hold(kmh), t => { low = Math.min(low, Math.cos(lean(v)/D)); pm = Math.max(pm, Math.abs(pitch(v))); ym = Math.max(ym, v.y); return v.z > 24; }); const o = { on:v.z > 15 && v.y > h*.6, v:v.speed*3.6, low, pitch:pm, ym, yaw:(p.yaw-a)*D, z:v.z }; p.free(); return o; },
  /** smallest circle at walking pace: width between the tracks */
  uturn(type, kmh = 7) { const p = new Pad(type), v = p.v; p.speed(kmh); p.run(.5, () => p.hold(kmh)); let last = p.yaw, a = 0, x0 = v.x, z0 = v.z; const t = p.run(14, () => ({ ...p.hold(kmh), steer:1 }), () => { a += wrap(p.yaw-last); last = p.yaw; return Math.abs(a) > Math.PI; }), o = { t:t < 14 ? t : null, d:Math.hypot(v.x-x0, v.z-z0), lean:lean(v) }; p.free(); return o; },
  /** standing: does it fall, does it creep? */
  stand(type) { const p = new Pad(type), v = p.v; let low = 1; p.run(4, {}, () => { low = Math.min(low, v.up); }); const o = { up:low, off:Math.hypot(v.x, v.z), lean:lean(v) }; p.free(); return o; },
  /** steering with a stick at part deflection: turning rate in degrees per second for 25, 50, 75, 100 % */
  stick(type, kmh) { return [.25, .5, .75, 1].map(s => { const p = new Pad(type); p.speed(kmh); p.run(.6, () => p.hold(kmh)); let last = 0, w = 0, n = 0; p.run(2.4, () => ({ ...p.hold(kmh), steer:s, analog:1 }), t => { const d = wrap(p.yaw-last)*FPS; last = p.yaw; if (t > 1.6) { w += d; n++; } }); p.free(); return w/n*D; }); },
};
/** the same mixed drive with every car, printed with full precision */
function print(type) { const out = []; for (const help of ['easy', 'normal', 'pro']) { const p = new Pad(type, { kerb:[160, .14] }), v = p.v; v.assist = ASSIST[help]; v.help = v.assist.help; const k = t => t < 4 ? { gas:1 } : t < 5 ? { gas:1, steer:1 } : t < 6 ? { gas:1, steer:-1 } : t < 7 ? { brake:1 } : t < 9 ? { gas:1, steer:.4 } : t < 10 ? { hand:1, steer:-1 } : t < 12 ? { gas:1 } : t < 14 ? { brake:1, steer:.2 } : t < 16 ? { brake:1 } : {}; p.run(18, k); out.push([type, help, v.x, v.y, v.z, v.fx, v.fz, v.vx, v.vz, v.rpm, v.gear, v.health].map(q => typeof q === 'number' ? q.toPrecision(12) : q).join(' ')); p.free(); } return out.join('\n'); }

if (tests?.[0] === 'print') { for (const k of list) console.log(print(k)); process.exit(); }
const all = {}, on = n => !tests || tests.includes(n), row = (n, s) => console.log('  '+n.padEnd(9)+s);
for (const k of list) {
  const s = spec(k), top = s.top, sp = [15, 30, 60, 100].filter(q => q < top*1.02 || q === 15), o = all[k] = {}; console.log(`== ${k}  (${s.mass}+${s.rider || 0} kg, top ${top}, ${FPS} pictures/s${WET ? ', wet' : ''}, help ${HELP})`);
  if (on('stand')) { const r = o.stand = T.stand(k); row('stand', `leans ${n1(r.lean)}°, creeps ${n1(r.off, 2)} m`); }
  if (on('uturn')) { const r = o.uturn = T.uturn(k); row('u-turn', `7 km/h: ${n1(r.d)} m wide in ${n1(r.t)} s, lean ${n1(Math.abs(r.lean), 0)}°`); }
  if (on('turn')) { o.turn = sp.map(q => T.turn(k, q)); row('circle', o.turn.map((r, i) => `${sp[i]}: r ${n1(r.r)} m, ${n1(Math.abs(r.w), 0)}°/s, lean ${n1(Math.abs(r.lean), 0)}°, slip ${n1(Math.abs(r.beta), 0)}°, in ${n1(r.t90, 2)} s (at ${n1(r.v, 0)})`).join(' | ')); }
  if (on('corner')) { o.corner = sp.map(q => T.corner(k, q)); row('gas+key', o.corner.map((r, i) => `${n1(r.v0, 0)}: 90° in ${n1(r.t, 2)} s, ${n1(r.fwd, 0)} m on, ends at ${n1(r.v, 0)}, slip ${n1(r.beta, 0)}°`).join(' | ')); }
  if (on('flick')) { o.flick = sp.map(q => T.flick(k, q)); row('flick', o.flick.map((r, i) => `${sp[i]}: ${n1(r.t, 2)} s, upright after ${n1(r.zero, 2)}, lean ${n1(r.lean0, 0)} -> ${n1(r.lean1, 0)}`).join(' | ')); }
  if (on('tap')) { o.tap = sp.map(q => T.tap(k, q)); row('tap .15 s', o.tap.map((r, i) => `${sp[i]}: ${n1(r.deg)}°, starts ${n1(r.first, 2)}, straight after ${n1(r.settle, 2)} s`).join(' | ')); }
  if (on('stick')) { o.stick = sp.map(q => T.stick(k, q)); row('stick', o.stick.map((r, i) => `${sp[i]}: ${r.map(w => n1(w, 0)).join('/')} °/s`).join(' | ')); }
  if (on('accel')) { const r = o.accel = T.accel(k); row('gas', Object.entries(r.at).map(([a, b]) => `0-${a} ${n1(b)} s`).join(', ')+`, top ${n1(r.top, 0)}, front up ${n1(r.pitch, 0)}° for ${n1(r.wheel)} s, drifts ${n1(r.side, 2)} m`); }
  if (on('brake')) { o.brake = [25, 50, 100].filter(q => q <= top*1.02).map(q => T.brake(k, q)); row('brake', o.brake.map(r => `${n1(r.v0, 0)}: ${n1(r.d)} m, ${n1(r.t, 2)} s, nose ${n1(r.pitch, 0)}°, rear up ${n1(r.rear, 2)} s`).join(' | ')); o.hand = [25, 50].filter(q => q <= top*1.02).map(q => T.brake(k, q, { hand:1 })); row('hand', o.hand.map(r => `${n1(r.v0, 0)}: ${n1(r.d)} m, turned ${n1(r.yaw, 0)}°`).join(' | ')); }
  if (on('slide')) { o.slide = [25, 50, 80].filter(q => q <= top*1.02).map(q => T.slide(k, q)); row('slide', o.slide.map((r, i) => `${[25, 50, 80][i]}: slip ${n1(r.beta, 0)}°, turned ${n1(Math.abs(r.turned), 0)}°, at ${n1(r.v1, 0)}, straight after ${n1(r.end, 2)} s, upright ${n1(r.low, 2)}`).join(' | ')); }
  if (on('kerb')) { const L = [[8, .14, 0], [15, .14, 0], [30, .14, 0], [50, .14, 0], [15, .14, 60], [30, .14, 70], [20, .10, 78]].filter(q => q[0] <= top*1.02); o.kerb = L.map(q => T.kerb(k, ...q)); row('kerb', o.kerb.map((r, i) => `${L[i][0]}@${L[i][2]}°: ${r.on ? 'up' : 'NO'} ${n1(r.v, 0)} km/h, tilt ${n1(r.low, 2)}, pitch ${n1(r.pitch, 0)}°, top ${n1(r.ym, 2)}, turned ${n1(r.yaw, 0)}°`).join(' | ')); }
}
if (arg.includes('json')) console.log(JSON.stringify(all));
