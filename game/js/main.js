// The game object: loads everything, owns all systems and runs the frame loop.
import { THREE, U } from './render/shared.js';
import { Renderer, PRESETS } from './render/renderer.js';
import { loadPack, progress, clamp } from './core/util.js';
import { loadTextures } from './world/textures.js';
import { City } from './world/city.js';
import { Graph } from './world/graph.js';
import { Ground } from './world/ground.js';
import { Buildings } from './world/buildings.js';
import { Fields } from './world/field.js';
import { Plants } from './world/plants.js';
import { Props } from './world/props.js';
import { Landmarks } from './world/landmarks.js';
import { Sky } from './world/sky.js';
import { VehicleLook } from './vehicles/visual.js';
import { Cars } from './actors/cars.js';
import { Physics } from './phys/world.js';
import { CameraRig } from './player/camera.js';
import { Input } from './player/input.js';
export class Game {
  constructor(canvas) { this.canvas = canvas; this.time = 0; this.paused = false; this.sys = []; }
  async start(o = {}) {
    const mark = n => (this.marks ||= []).push([n, Math.round(performance.now())]);
    const p = new URLSearchParams(location.search), preset = o.preset || p.get('q') || 'high'; this.R = new Renderer(this.canvas, PRESETS[preset] ? preset : 'high', o.over); mark('renderer');
    const [pack, tex, phys, plants, lms, look] = await Promise.all([loadPack('assets/city/city.pack.json'), loadTextures(this.R.q), Physics.create(), Plants.load(), Landmarks.load(), VehicleLook.load()]); mark('loaded');
    this.phys = phys; this.tex = tex; this.city = new City(pack); this.city.graph = this.graph = new Graph(this.city); mark('graph');
    this.ground = new Ground(this.city, tex, this.R); mark('ground'); this.buildings = new Buildings(this.city, tex, this.R, this.R.q, lms.flatMap(l => l.meta.replaces || [])); mark('buildings'); phys.city(this.ground, this.buildings); mark('physics'); this.landmarks = new Landmarks(this); for (const l of lms) this.landmarks.add(l);
    this.fields = new Fields(this.R.scene); this.plants = plants; plants.build(this.city, tex, this.R, this.fields); mark('plants'); this.props = new Props(this.city, tex, this.R, this.fields, phys); mark('props'); this.sky = new Sky(this.R); this.look = look; look.init(this.R); this.groundInfo = (x, y, z) => this.ground.surfaceAt ? this.ground.surfaceAt(x, y, z) : 0; if (look.pack) { this.cars = new Cars(this); this.sys.push(this.cars); } mark('cars'); this.rig = new CameraRig(this.R, phys); this.input = new Input(this.canvas); mark('ready'); this.ready = true; addEventListener('resize', () => this.R.resize());
    if (!o.manual && !p.has('manual')) this.loop();
  }
  loop() { let last = performance.now(); const f = t => { requestAnimationFrame(f); const dt = clamp((t - last) / 1000, .001, .1); last = t; if (!this.paused) this.frame(dt); }; requestAnimationFrame(f); }
  frame(dt) { this.time += dt; this.sky.update(dt); this.graph.tick(dt); for (const s of this.sys) s.update(dt); const c = this.R.cam; c.updateMatrixWorld(); this.buildings.update(c.position); this.ground.update(c.position); this.landmarks.update(c.position, dt); this.fields.update(c, this.R.q.detail); this.R.render(dt, this.time, this.focus || this.R.cam.position); }
  /** still picture for tests: camera at x,y,z (y above ground) looking at a point */
  shot(x, h, z, tx, th, tz, fov = 60, hours, weather) { const c = this.R.cam, T = (a, b) => this.city.T(a, b); c.fov = fov; c.updateProjectionMatrix(); c.up.set(0, 1, 0); c.position.set(x, T(x, z) + h, z); c.lookAt(tx, T(tx, tz) + th, tz); if (hours !== undefined || weather) this.sky.set(hours, weather); this.sky.update(0, true); this.R.first = true; this.focus = c.position; c.updateMatrixWorld(); this.buildings.update(c.position); this.ground.update(c.position); this.landmarks.update(c.position); for (const s of this.sys) s.update(.016, true); this.fields.update(c, this.R.q.detail, true); this.R.render(.016, this.time, c.position); return { calls:this.R.calls, tris:this.R.tris }; }
}
