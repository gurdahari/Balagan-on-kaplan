// helpers for automated checks (never published): import('/dev/test.js').then(m => m.lane())
import { Car } from '../js/actors/cars.js';
const g = window.game;
export async function start(h = 15.2, w = 'clear') { if (g.state !== 'play') g.begin(); for (let i = 0; i < 80 && !g.people.ok; i++) await new Promise(r => setTimeout(r, 150)); g.sky.set(h, w); g.hud.big.classList.remove('on'); g.hints = 0; g.run(10); return 'started'; }
/** the player's car on an open stretch of Kaplan, no traffic around */
export function lane(type = 'sedan', traffic = 0, x = 20, z = -58, s = 25) { const P = g.player, n = g.graph.nearest(x, z, undefined, 90, l => l.len > 70 && l.cls !== 'service') || g.graph.nearest(x, z), q = g.graph.at(n.l, Math.min(s, n.l.len-5), n.l.off[1] ?? n.l.off[0]); g.cars.density = traffic; if (!traffic) for (const c of [...g.cars.traffic]) g.cars.remove(c); g.input.down.clear(); if (P.hero.rag) { P.hero.rag.dispose(); P.hero.rag = null; } P.alive = true; P.health = 100; P.seq = null; P.up = 0; if (P.car) { if (P.car.type !== type) P.nextCar(type); P.car.v.setPose(q.x, q.y+.1, q.z, q.yaw); P.car.v.read(); } else { P.place(q.x, q.z, q.yaw); P.enter(new Car(type, { x:q.x, y:q.y+.05, z:q.z, yaw:q.yaw, c1:[.46,.03,.02], dirt:.08 }), true); } g.cars.clear(P.car, 2); g.cars.snap(P.car, true); g.rig.yaw = q.yaw; g.rig.cut(); g.run(30); return P.car; }
/** camera string for /shot around a point: angle relative to yaw, distance, height */
export const cam = (p, yaw, a, d, h = 1.6, th = .9) => [p.x+Math.sin(yaw+a)*d, h, p.z+Math.cos(yaw+a)*d, p.x, th, p.z].map(v => v.toFixed(2)).join(',');
export const key = (k, n = 1) => { g.input.hit.add(k); g.run(n); };
