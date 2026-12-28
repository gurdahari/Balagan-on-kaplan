// Driving tests without graphics: node tools/test/drive.mjs [types...]
import RAPIER from '/tmp/claude-0/s/565722510795/scratchpad/work/js/node_modules/@dimforge/rapier3d-compat/dist/rapier.mjs';
import { Vehicle } from '../../game/js/phys/vehicle.js';
import { ASSIST } from '../../game/data/vehicles.js';
await RAPIER.init(); const R = RAPIER, H = 1/120;
function floor(w) { const n = 24, st = 128, v = [], ix = []; for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) v.push((i-n/2)*st, 0, (j-n/2)*st+800); for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const a = i*(n+1)+j, b = a+1, c = a+n+1, d = c+1; ix.push(a,b,c,c,b,d); } return w.createCollider(R.ColliderDesc.trimesh(new Float32Array(v), new Uint32Array(ix)).setFriction(.8)); }
function mk(type, bumps) { const w = new R.World({ x:0, y:-9.81, z:0 }); w.timestep = H; floor(w); if (bumps) bumps(w); const v = new Vehicle(R, w, type, null, { x:0, y:.05, z:0 }, 0); v.assist = ASSIST.normal; return { w, v }; }
const run = (o, t, f) => { const n = Math.round(t/H); for (let i = 0; i < n; i++) { const r = f(o.v, i*H); if (r) return i*H; o.v.step(H); o.w.step(); } return NaN; };
const types = process.argv.slice(2).length ? process.argv.slice(2) : ['hatch','sedan','suv','ev','sport','police','van','bus','truck','watercannon','scooter','motorbike','escooter'];
const rows = [];
for (const t of types) {
  const r = { type:t }; let o = mk(t);
  run(o, 2, v => { v.drive(0,0,0,0); }); r.rest = +o.v.y.toFixed(3); r.drift = +Math.hypot(o.v.x, o.v.z).toFixed(3);
  // acceleration
  o = mk(t); run(o, 1, v => { v.drive(0,0,0,0); }); const z0 = o.v.z; let t50, t100, d400; run(o, 60, (v, s) => { v.drive(1,0,0,0); if (!t50 && v.vlong > 13.89) t50 = s; if (!t100 && v.vlong > 27.78) t100 = s; if (!d400 && v.z - z0 > 400) d400 = s; return t100 && d400 && s > 45; }); r.t50 = t50?.toFixed(1); r.t100 = t100?.toFixed(1); r.d400 = d400?.toFixed(1); r.vmax = (o.v.vlong*3.6).toFixed(0); r.latDrift = o.v.x.toFixed(1);
  // braking from 100 (or top)
  o = mk(t); run(o, .6, v => v.drive(0,0,0,0)); const v0 = Math.min(100, o.v.s.top*.9)/3.6; o.v.setSpeed(v0); run(o, .4, v => v.drive(.2,0,0,0)); o.v.setSpeed(v0); const zb = o.v.z; let yb = 0; const tb = run(o, 15, v => { v.drive(0,1,0,0); yb = Math.max(yb, Math.abs(v.beta)); return v.vlong < .25; }); r.brake = `${(v0*3.6).toFixed(0)}:${(o.v.z-zb).toFixed(1)}m`;
  // skidpad: hold a speed and turn in slowly, best lateral g
  o = mk(t); run(o, .6, v => v.drive(0,0,0,0)); const vs = Math.min(18, o.v.s.top*.7/3.6); o.v.setSpeed(vs); let g = 0, up = 1; run(o, 9, (v, s) => { const e = vs - v.vlong; v.drive(Math.max(0, Math.min(1, e*.5+.25)), 0, Math.min(1, s/4), 0); if (s > 3) g += (Math.abs(v.gy) - g)*.01; up = Math.min(up, v.up); }); r.latG = g.toFixed(2); r.roll = (Math.acos(Math.min(1, up))*57.3).toFixed(1);
  // lane change at 80 km/h
  o = mk(t); run(o, .6, v => v.drive(0,0,0,0)); const vl = Math.min(22.2, o.v.s.top*.8/3.6); o.v.setSpeed(vl); let mb = 0, mu = 1; run(o, 5, (v, s) => { v.drive(.3, 0, s < .6 ? 1 : s < 1.6 ? -1 : s < 2.1 ? .8 : 0, 0); mb = Math.max(mb, Math.abs(v.beta)); mu = Math.min(mu, v.up); }); r.moose = `b${(mb*57.3).toFixed(0)} up${mu.toFixed(2)}`;
  // handbrake turn
  o = mk(t); run(o, .6, v => v.drive(0,0,0,0)); const vh = Math.min(16.7, o.v.s.top*.7/3.6); o.v.setSpeed(vh); let yaw = 0; run(o, 3.5, (v, s) => { v.drive(0, 0, 1, s < 1.6 ? 1 : 0); yaw += v.yawRate*H; }); r.hand = (yaw*57.3).toFixed(0) + 'deg';
  // kerb 14 cm at 40 km/h head-on and at 30 degrees
  o = mk(t, w => w.createCollider(R.ColliderDesc.cuboid(30, .07, 20).setTranslation(0, .07, 35))); run(o, .6, v => v.drive(0,0,0,0)); o.v.setSpeed(Math.min(11.1, o.v.s.top*.7/3.6)); let mxy = 0, mv = 1e9; run(o, 3, (v, s) => { v.drive(.2,0,0,0); mxy = Math.max(mxy, v.y); if (s > .1) mv = Math.min(mv, v.vlong); }); r.kerb = `y${mxy.toFixed(2)} v${(mv*3.6).toFixed(0)} up${o.v.up.toFixed(2)}`;
  rows.push(r);
}
console.table(rows);
// speed of the simulation
{ const w = new R.World({ x:0,y:-9.81,z:0 }); w.timestep = H; floor(w); const vs = []; for (let i = 0; i < 12; i++) { const v = new Vehicle(R, w, 'sedan', null, { x:i*6, y:.05, z:0 }, 0); vs.push(v); } const t0 = performance.now(); for (let i = 0; i < 1200; i++) { for (const v of vs) { v.drive(.6,0,.1,0); v.step(H); } w.step(); } console.log('12 cars, per 60 Hz frame (2 steps):', ((performance.now()-t0)/600).toFixed(2), 'ms'); }
