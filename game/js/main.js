// The game object: loads everything, owns all systems and runs the frame loop.
import { THREE, U } from './render/shared.js';
import { Renderer, PRESETS } from './render/renderer.js';
import { loadPack, loadJSON, loadBitmap, fromFile, unpack, progress, clamp, idle, Emitter } from './core/util.js';
import { store, t } from './core/i18n.js';
import { loadTextures } from './world/textures.js';
import { City } from './world/city.js';
import { Graph } from './world/graph.js';
import { Quarters, furnish, FAR } from './world/quarters.js';
import { packFile } from './world/maker.js';
import { Ground } from './world/ground.js';
import { Buildings } from './world/buildings.js';
import { Fields } from './world/field.js';
import { Plants } from './world/plants.js';
import { Props } from './world/props.js';
import { Street } from './world/street.js';
import { Dining } from './world/dining.js';
import { Yards } from './world/yards.js';
import { Sea } from './world/sea.js';
import { shoreMaterial } from './world/sand.js';
import { Signals } from './world/signals.js';
import { NightLights } from './world/nightlights.js';
import { Landmarks } from './world/landmarks.js';
import { Grass } from './world/grass.js';
import { Facades } from './world/facades.js';
import { Afar } from './world/afar.js';
import { FarLife } from './world/farlife.js';
import { Sky } from './world/sky.js';
import { VehicleLook } from './vehicles/visual.js';
import { Cars, Car } from './actors/cars.js';
import { Physics } from './phys/world.js';
import { Bodies } from './actors/bodies.js';
import { dresser } from './actors/looks.js'; import { Habits } from './actors/habits.js';
import { ways } from './actors/ways.js';
import { Things } from './actors/things.js';
import { Types, TypeTown } from './life/types.js';
import { People } from './actors/people.js';
import { Bubbles } from './ui/bubbles.js';
import { CameraRig } from './player/camera.js';
import { Input } from './player/input.js';
import { Player } from './player/player.js';
import { Sound } from './audio/audio.js';
import { Scape } from './audio/scape.js';
import { Particles, Skids } from './fx/particles.js';
import { Breakables } from './fx/breakables.js';
import { Damage } from './fx/damage.js';
import { Hud } from './ui/hud.js';
import { Touch, coarse } from './ui/touch.js';
import { Menu } from './ui/menu.js';
import { CityMap } from './ui/map2d.js';
import { Rally } from './crowd/rally.js';
import { PLACE } from '../data/rally.js';
import { Rooms } from './world/rooms/index.js';
import { Inside } from './world/inside.js';
import { Center } from './world/center.js';
import { Eating } from './life/table.js';
import { Home } from './world/home.js';
import { PURSE } from '../data/mall.js';
import { Combat } from './combat/combat.js';
import { Missions } from './missions/engine.js';
import { Bikes } from './vehicles/bikes.js';
import { Life } from './life/engine.js';
import { Director } from './life/director.js';
import { Beach } from './world/beach.js'; import { Shore } from './life/shore.js'; import { Pulse } from './life/pulse.js'; import { Lying } from './life/lying.js';
import { LiveMinds } from './life/live.js';
const HOME = [90, -70];                                                    // the camera of the first page circles here
export class Game extends Emitter {
  constructor(canvas) { super(); this.canvas = canvas; this.time = 0; this.paused = false; this.sys = []; this.state = 'load'; }
  fail(e) { this.menu ||= new Menu(this); this.menu.fail(e); }
  async start(o = {}) {
    const mark = n => (this.marks ||= []).push([n, Math.round(performance.now())]), p = new URLSearchParams(location.search), manual = o.manual || p.has('manual');
    this.menu = new Menu(this); if (!manual) this.menu.loading(); const step = async v => { this.menu.bar?.(v); if (!manual) await idle(); };
    const preset = o.preset || p.get('q') || store.get('q', null) || this.guess(); this.R = new Renderer(this.canvas, PRESETS[preset] ? preset : 'high', o.over || (p.get('over') ? Object.fromEntries(p.get('over').split(',').map(q => q.split(':')).map(([k, v]) => [k, +v])) : undefined)); mark('renderer');
    // the city comes in quarters (world/quarters.js): its worker starts on the first ones while everything else is still on the way. Tests (?manual) have all packs at hand and load at once
    const city = Promise.all([loadPack('assets/city/base.pack.json'), loadJSON('assets/tex/mat.json')]).then(async ([b, info]) => { const all = manual ? new Map(await Promise.all([...b.meta.quarters.map(async ([i, j]) => [i+'_'+j, await unpack(await fromFile(packFile(i, j), i+'_'+j))]), ...(await loadJSON('assets/landmarks/index.json')).map(async id => ['lm/'+id, await loadPack(`assets/landmarks/${id}.pack.json`)])])) : null; this.far = +p.get('far') || FAR[this.R.preset]; this.quarters = new Quarters(this, b, info, all); this.quarters.prime(...HOME, 260); return b; });
    const [pack, tex, phys, plants, lms, look, bod, fk, , pic, biz, , strand, clouds, lamps] = await Promise.all([city, loadTextures(this.R.q), Physics.create(), Plants.load(), Landmarks.load(), VehicleLook.load(), Bodies.load(), Facades.load(), Buildings.load(), loadBitmap('assets/city/far.webp'), loadJSON('assets/city/biz.json'), Street.load(this.R.q.tex < 512).catch(() => null), Beach.load(this.R.q.tex < 512).catch(() => null), Sky.load(this.R.q.tex < 512), loadPack('assets/city/lights.pack.json')]); this.biz = biz; mark('loaded'); await step(84);
    this.phys = phys; this.tex = tex; this.city = new City(pack); this.city.graph = this.graph = new Graph(this.city); mark('graph');
    Ground.shore = shoreMaterial; this.ground = new Ground(this.city, tex, this.R); await step(86); this.buildings = new Buildings(this.city, tex, this.R, this.R.q); this.buildings.paved = this.ground.under; this.facades = new Facades(this, fk.dna, fk.kit); this.afar = new Afar(this.R, this.city, pic, this.buildings.uEve); mark('buildings'); await step(88); this.landmarks = new Landmarks(this); for (const l of lms) this.landmarks.add(l); this.landmarks.stream(this.quarters); this.quarters.prime(...HOME, 260); mark('landmarks'); await step(91);
    this.fields = new Fields(this.R.scene); this.plants = plants; plants.build(this.city, tex, this.R, this.fields, lms); if (strand) Beach.trees(plants); mark('plants'); Street.init(this.R, (x, z) => this.graph.streetAt(x, z)?.[0], biz); this.props = new Props(this.city, tex, this.R, this.fields, phys); this.dining = new Dining(this); this.signals = new Signals(this); this.sys.push(this.signals); await step(93); this.sky = new Sky(this.R, clouds); this.look = look; look.init(this.R); this.groundInfo = (x, y, z) => this.ground.surfaceAt(x, y, z);
    this.input = new Input(this.canvas); this.input.sens = store.get('sens', 1); this.sound = new Sound(); this.sound.vol.master = store.get('vol', .9); this.sound.vol.music = store.get('music', .6); this.sound.vol.voice = store.get('vvoice', 1); this.sound.vol.town = store.get('vtown', .9); this.rig = new CameraRig(this.R, phys); this.rig.zoom = store.get('zoom', 1); this.R.swift = store.get('prefer', 'sharp') === 'swift'; this.rig.follow = store.get('follow', true); this.bodies = new Bodies(this.R, bod); this.things = new Things(this.bodies); this.player = new Player(this); this.particles = new Particles(this); this.skids = new Skids(this); this.breakables = new Breakables(this); this.sys.push(this.breakables, this.particles); this.damage = new Damage(this); this.sys.push(this.damage); if (look.pack) { this.cars = new Cars(this); this.sys.push(this.cars); } this.people = new People(this, this.bodies); this.town = new TypeTown(this); this.sys.push(this.people, this.town); this.nights = new NightLights(this, this.far); this.farlife = new FarLife(this, lamps); this.rally = new Rally(this); this.sys.push(this.rally); this.inside = new Inside(this); this.center = new Center(this); this.sys.push(this.inside); this.rooms = new Rooms(this); this.sys.push(this.rooms); this.player.money = PURSE; mark('cars'); furnish(this); this.lying = new Lying(this); this.sys.push(this.lying); await step(95);
    this.combat = new Combat(this); this.sys.push(this.combat); this.bikes = new Bikes(this); this.sys.push(this.bikes);
    this.scape = new Scape(this); this.map = new CityMap(this); mark('map'); this.hud = new Hud(this); this.touch = new Touch(this); this.bubbles = new Bubbles(this); this.missions = new Missions(this); this.sys.push(this.missions); this.life = new Life(this); this.sys.push(this.life); this.minds = new LiveMinds(this); this.sys.push(this.minds); this.habits = new Habits(this); this.sys.push(this.habits); this.hud.show(false); mark('systems'); this.orbit(0); await this.quarters.need(...HOME, 260); mark('city'); this.ready = true; this.state = 'home'; mark('ready'); addEventListener('resize', () => this.R.resize()); document.addEventListener('visibilitychange', () => { if (document.hidden && this.state === 'play') this.pause(); }); this.input.onLock = on => { if (!on && this.state === 'play' && this.input.device !== 'pad' && !this.input.free) this.pause(); };
    this.yards = new Yards(this); this.sys.push(this.yards, this.grass = new Grass(this)); this.sea = new Sea(this); this.sys.push(this.sea); if (strand) { this.beach = new Beach(this, strand); this.sys.push(this.beach, this.shore = new Shore(this)); }
    this.scenes = new Director(this); this.sys.push(this.scenes); this.types = new Types(this); this.sys.push(this.types); this.pulse = new Pulse(this); this.sys.push(this.pulse); this.eat = new Eating(this); this.sys.push(this.eat); this.home = new Home(this); this.sys.push(this.home);
    this.dress = dresser(this); this.way = ways(this); this.people.load().catch(e => console.warn('people', e)); if (!manual) { await step(100); this.sky.set(16.1, 'clear'); this.menu.home(); this.loop(); }
  }
  /** a careful first guess of the picture quality; the user can change it, and the picture size adapts while playing */
  guess() { if (coarse()) return 'low'; let gpu = ''; try { const c = document.createElement('canvas').getContext('webgl2'), e = c?.getExtension('WEBGL_debug_renderer_info'); gpu = String(e ? c.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''); } catch {} const cores = navigator.hardwareConcurrency || 4, mem = navigator.deviceMemory || 8; if (/swiftshader|llvmpipe|software|basic render/i.test(gpu)) return 'low'; if (/RTX|RX [67]\d{3}|RX 9\d{3}|M[2-9] (Pro|Max|Ultra)|Arc/i.test(gpu)) return 'high'; if (/GTX|RX|Radeon Pro|Apple M|Quadro|Iris.*Xe/i.test(gpu)) return 'medium'; if (/Intel|UHD|HD Graphics|Mali|Adreno|PowerVR|Vega/i.test(gpu) || cores <= 4 || mem <= 4) return 'low'; return 'medium'; }
  /** do something later, in game time (stops with the pause) */
  after(s, f) { (this.later ||= []).push([this.time+s, f]); }
  timers() { const L = this.later; if (!L?.length) return; for (let i = 0; i < L.length; i++) if (L[i][0] <= this.time) { const f = L[i][1]; L.splice(i--, 1); try { f(); } catch (e) { this.fault(e, 'later'); } } }
  /** somebody was put where the city is not loaded yet, or the loading is late: the game holds its breath behind a dark cover until everything near is there */
  late() {
    const Q = this.quarters, p = this.player.pos, c = this.R.cam.position; if (Q.packs || !this.hole && !Q.blind(p.x, p.z) && !Q.blind(c.x, c.z, 'houses')) return false;
    let v = this.veil; if (!v) { v = this.veil = document.createElement('div'); v.style.cssText = 'position:fixed;inset:0;background:#000;color:#fffa;font:600 18px sans-serif;display:grid;place-items:center;pointer-events:none;z-index:4'; document.body.appendChild(v); } if (!this.hole) { this.hole = performance.now(); v.textContent = ''; v.style.transition = 'none'; v.style.opacity = 1; } else if (performance.now()-this.hole > 1500) v.textContent = t('loading');
    Q.update(0, 25); if (Q.missing(p.x, p.z, 120) || Q.blind(c.x, c.z, 'houses')) return true; Q.settle(); this.hole = 0; v.style.transition = 'opacity .4s'; v.style.opacity = 0; return false;
  }
  // ------------------------------------------------------------------ states
  begin() { this.sound.start(); const [x, z] = this.first(), Q = this.quarters; if (!this.started) { if (Q.packs) Q.now([...Q.focus(), { x, z }]); else if (Q.missing(x, z, 200)) { this.state = 'load'; this.menu.loading(); this.menu.bar?.(60); return Q.need(x, z, 220).then(() => this.enter()); } } this.enter(); }
  /** the city round the place is there: the game begins or goes on */
  enter() { this.menu.clear(); this.state = 'play'; this.hud.show(true); this.input.wantLock = true; this.input.lock(); if (!this.started) { this.started = true; this.spawn(); this.hud.title(t('title'), t('m_chapter')); this.hints = 14; } this.rig.cut(); this.canvas.focus(); }
  /** the rally is over: the street opens again */
  homeward() { this.rally.stop(); this.resume(); this.hud.title(t('rallyover'), t('rallyoversub'), 3600); }
  /** straight into a rally evening: loads the crowd behind a cover, then puts the player on foot into the street. o: { phase:'arrive' (seven o'clock, coming from Habima) | 'stage' | 'march' | 'sit' | 'clear' | 'home', at:[x, z, yaw], hours, weather, quiet: no title } */
  async evening(year, o = {}) { if (this.rally.busy) return; if (this.rally.on) this.rally.stop(); this.state = 'load'; this.sound.start(); this.scape.pause(false); this.menu.loading(); this.menu.bar?.(12); const E = this.rally.course.entry(o.phase); this.sky.set(o.hours ?? E.hours, o.weather || 'clear'); this.started = true; const [x, z, yaw = Math.PI/2] = o.at || E.at; this.player.leaveNow?.(); this.off?.(); this.off = this.quarters.hold(x, z, 300); await this.quarters.need(x, z, 300); this.player.place(x, z, yaw); this.rig.yaw = yaw; this.rig.pitch = .1; let k = 0; const n = await this.rally.start(year, { phase:o.phase, size:o.size, keep:o.keep, tag:o.tag, step:() => { this.menu.bar?.(12+86*(1-Math.exp(-++k/60))); return idle(); } }); this.menu.clear(); this.state = 'play'; this.hud.show(true); this.input.wantLock = true; this.input.lock(); const R = this.rally.R; if (!o.quiet) this.hud.title(t(R), t(R.sub), 5200); this.hints = 0; this.rig.cut(); this.canvas.focus(); return n; }
  pause() { if (this.state !== 'play') return; this.state = 'pause'; this.input.wantLock = false; this.input.unlock(); this.menu.pause(); this.scape.pause(true); }
  resume() { this.menu.clear(); this.state = 'play'; this.scape.pause(false); this.input.wantLock = true; this.input.lock(); this.canvas.focus(); }
  /** what has to survive when a new version of the page replaces the one being played */
  snap() { if (!this.started) return this.saved || {}; this.missions.auto(); const p = this.player.pos, v = this.player.car?.v; return { v:1, x:+p.x.toFixed(1), z:+p.z.toFixed(1), car:this.player.car?.type || null, c1:this.player.car?.c1, yaw:v ? Math.atan2(v.fx, v.fz) : this.player.yaw, hours:+this.sky.hours.toFixed(2), weather:this.sky.weather || 'clear' }; }
  /** where the game begins: where it was left; somebody new a hundred metres before the kiosk, in its direction */
  first() { const D = this.missions.save.had ? this.missions.save.d : null, S = this.saved?.v === 1 ? this.saved : D?.at; return S ? [S.x, S.z] : [-204, -66]; }
  spawn() { const D = this.missions.save.had ? this.missions.save.d : null, S = this.saved?.v === 1 ? this.saved : D && { ...D.at, hours:D.hours, weather:D.weather }; if (D) { this.player.money = D.money ?? this.player.money; this.player.health = D.health || 100; } const [sx, sz] = this.first(), n = this.graph.nearest(sx, sz, undefined, 80, l => S || l.cls === 'primary' || l.cls === 'secondary') || this.graph.nearest(-204, -66); if (S) this.sky.set(S.hours, S.weather); const q = this.graph.at(n.l, clamp(n.s, 6, n.l.len-6), n.l.off[n.l.off.length > 1 ? 1 : 0]); this.player.place(q.x, q.z, q.yaw); if (this.cars) { const T = S && this.look.has(S.car) ? S.car : this.look.has('sedan') ? 'sedan' : this.cars.any; const c = new Car(T, { x:q.x, y:q.y+.05, z:q.z, yaw:q.yaw, c1:S?.c1 || [.46,.030,.020], dirt:.08 }); this.player.enter(c, true); this.cars.clear(c, 2); } this.emit('spawn', S); }
  blips() { const B = this.missions.blips(); this.combat.police.blips(B); return B; }
  loop() { let last = performance.now(); const f = t => { requestAnimationFrame(f); const dt = clamp((t - last) / 1000, .001, .1); last = t; this.ft = (this.ft || dt)*.95+dt*.05; if (this.state === 'play' || this.state === 'home') this.R.adapt(dt*1000, this.R.preset === 'low' ? 23 : 19); try { this.frame(dt); } catch (e) { this.fault(e, 'frame'); try { this.bodies.end(); this.R.render(dt, this.time, this.R.cam.position); } catch {} this.input.end(); } }; requestAnimationFrame(f); }
  /** an error in one part never stops the picture: it is written down once, the rest of the game goes on */
  fault(e, who) { const k = String(e?.stack || e).slice(0, 400), F = this.faults ||= new Map(), n = F.get(k) || 0; F.set(k, n+1); if (n) return; this.err ||= e; console.error('fault in '+who, e); (globalThis.__errs ||= []).push(who+': '+k); }
  /** one step of one system */
  part(s, dt, force) { try { s.update(dt, force); } catch (e) { this.fault(e, s.constructor?.name || 'system'); } }
  frame(dt) {
    if (this.state === 'load') return; if (this.rate) dt *= this.rate; const play = this.state === 'play', I = this.input; I.poll(); if (play && I.press('pause')) { if (!this.eat.card.shut() && !this.missions.back()) this.pause(); I.end(); return; } if (play && this.late()) { I.end(); return; } if (play) dt *= this.combat.focus.pace(dt); const quick = this.player.quick || 1; this.missions.early(dt, play); const sim = play ? dt : 0; if (this.state !== 'pause') { this.time += dt; this.timers(); }
    this.streamT = (this.streamT || 0)-dt; if (play && this.streamT <= 0) { this.streamT = .3; this.phys.focus(this.missions.focus([this.player.pos])); }
    if (play) { this.player.update(dt*quick); this.phys.update(dt, h => { this.missions.pre(h); this.cars?.pre(h); this.people.pre(h); this.player.pre(h); }, () => { this.cars?.post(); this.combat.injury.felt(this.phys.hits); }); } if (this.state !== 'pause') { this.sky.update(dt); this.graph.tick(dt); }
    this.bodies.begin(); for (const s of this.sys) this.part(s, sim); if (play) { this.player.late(dt*quick); this.missions.late(dt); } else if (this.state === 'home') this.orbit(dt); this.bodies.end(); this.bubbles.update();
    const c = this.R.cam; c.updateMatrixWorld(); if (this.state !== 'pause') this.quarters.update(dt); this.sound.listener(c); this.scape.update(sim, dt); this.world(c, dt); if (play) { this.hud.update(dt); this.tips(dt); } this.touch.update(); this.R.render(dt, this.time, this.focus || c.position); this.missions.done(); I.end();
  }
  world(c, dt, force) { if (force) this.quarters.now(); this.buildings.update(c.position); this.ground.update(c.position); this.landmarks.update(c.position, dt); this.fields.update(c, this.R.q.detail, force); this.plants.update(c, this.R.q.detail, force); this.nights.update(); this.farlife.update(dt || 0, force); this.sea?.view(c); this.facades?.update(c, dt, force); this.center?.update(dt); }
  orbit(dt) { const c = this.R.cam, a = this.oa = (this.oa ?? .6)+dt*.018, x = 90+Math.cos(a)*150, z = -70+Math.sin(a)*105; c.up.set(0,1,0); c.fov = 52; c.updateProjectionMatrix(); c.position.set(x, this.city.T(x, z)+34, z); c.lookAt(150, this.city.T(150, -70)+18, -78); }
  tips(dt) { const h = this.missions.hint() || this.player.hint(); if (this.hints > 0 && !this.touch.on) { this.hints -= dt; this.hud.hint(h || (this.missions.fresh && this.player.car ? [t('k_drive'), t('k_enter')] : ['W A S D', ...(this.player.car ? ['k_hand', 'k_cam', 'k_enter', 'k_reset'] : ['k_walk', 'k_cam', 'k_enter', 'k_map']).map(k => t(k))]).map(a => ['', a])); } else this.hud.hint(h?.length ? h : null); }
  /** still picture for tests: camera at x,y,z (y above ground) looking at a point */
  shot(x, h, z, tx, th, tz, fov = 60, hours, weather) { const c = this.R.cam, T = (a, b) => this.city.T(a, b); c.fov = fov; c.updateProjectionMatrix(); c.up.set(0, 1, 0); c.position.set(x, T(x, z) + h, z); this.quarters.now(); c.lookAt(tx, T(tx, tz) + th, tz); if (hours !== undefined || weather) this.sky.set(hours, weather); this.sky.update(0, true); this.R.first = true; c.updateMatrixWorld(); this.bodies.begin(); for (const s of this.sys) s.update(.016, true); if (this.started) this.player.hero.draw(this.player, 0); this.bodies.end(); this.world(c, .016, true); this.R.still(this.time, c.position); return { calls:this.R.calls, tris:this.R.tris }; }
  /** picture from the player's own camera, for tests */
  see() { const c = this.R.cam; this.sky.update(0, true); this.R.first = true; c.updateMatrixWorld(); this.bodies.begin(); for (const s of this.sys) s.update(0); this.player.hero.draw(this.player, 0); this.bodies.end(); this.bubbles.update(); this.hud.last = 1; this.hud.update(.05); this.world(c, .016, true); this.R.still(this.time, c.position); return { calls:this.R.calls, tris:this.R.tris, at:c.position.toArray().map(v => +v.toFixed(2)) }; }
  /** test helper: run n frames without real time */
  run(n, dt = 1/60, f) { const dt0 = dt; for (let i = 0; i < n; i++) { f?.(i); dt = dt0*this.combat.focus.pace(dt0); const quick = this.player.quick || 1; this.missions.early(dt, true); if (i%18 === 0 || this.quarters.blind(this.player.pos.x, this.player.pos.z)) this.quarters.now(); if (i%18 === 0) this.phys.focus(this.missions.focus([this.player.pos])); this.player.update(dt*quick); this.phys.update(dt, h => { this.missions.pre(h); this.cars?.pre(h); this.people.pre(h); this.player.pre(h); }, () => { this.cars?.post(); this.combat.injury.felt(this.phys.hits); }); this.graph.tick(dt); this.time += dt; this.timers(); this.bodies.begin(); for (const s of this.sys) this.part(s, dt); this.player.late(dt*quick); this.missions.late(dt); this.bodies.end(); this.missions.done(); this.input.end(); } }
}
