import RAPIER from '/tmp/claude-0/s/565722510795/scratchpad/work/js/node_modules/@dimforge/rapier3d-compat/dist/rapier.mjs';
import { Vehicle } from '../../game/js/phys/vehicle.js';
await RAPIER.init(); const R = RAPIER, H = 1/120;
const kmh = +(process.argv[2]||40), ang = +(process.argv[3]||0)*Math.PI/180, type = process.argv[4]||'sedan';
const w = new R.World({ x:0,y:-9.81,z:0 }); w.timestep = H; w.createCollider(R.ColliderDesc.cuboid(4000,1,4000).setTranslation(0,-1,0));
w.createCollider(R.ColliderDesc.cuboid(60,.07,20).setTranslation(0,.07,30).setRotation({x:0,y:Math.sin(ang/2),z:0,w:Math.cos(ang/2)}));
const v = new Vehicle(R, w, type, null, {x:0,y:.05,z:0}, 0); for (let i=0;i<60;i++){v.drive(0,0,0,0);v.step(H);w.step();} v.setSpeed(kmh/3.6); let n=0, last=1e9;
for (let i=0;i<360;i++){ v.drive(.25,0,0,0); v.step(H); const f=v.wheels[0], r=v.wheels[2]; if (v.z>6 && n<46 && (i%2===0)) { console.log(v.z.toFixed(2),'v',(v.vlong*3.6).toFixed(1),'y',v.y.toFixed(3),'pitch',(Math.asin(v.fy)*57.3).toFixed(1),'F s',f.s.toFixed(3),'Fz',(f.Fz/f.Fz0).toFixed(1),'nu',(f.nu||0).toFixed(2),'| R s',r.s.toFixed(3),'Fz',(r.Fz/r.Fz0).toFixed(1),'nu',(r.nu||0).toFixed(2)); n++; } w.step(); }
console.log('end v', (v.vlong*3.6).toFixed(1), 'y', v.y.toFixed(2), 'x', v.x.toFixed(2), 'z', v.z.toFixed(2));
