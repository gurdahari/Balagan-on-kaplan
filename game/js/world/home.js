// The hero's home: a flat on the third floor of a house over shops, reached through the entrance, up the stairs and through a door with a lock (data/home.js, geometry in flat.js, what one does there in life/athome.js, television in ui/tv.js).
// From the street only the entrance, the window frames and the balcony with its lights exist (three draw calls, as long as the house shows its real parts). The stairs are built when the player comes near, the flat when the player climbs;
// nothing of both is drawn or computed while the player is outside, and further away it is taken down again.
import { THREE, U } from '../render/shared.js';
import { clamp, damp } from '../core/util.js';
import { GR } from '../phys/world.js';
import { Signs } from './signs.js';
import { out, into } from './rooms/plan.js';
import { roomMaterials, goodsReady, LAMPS, FEET } from './rooms/mat.js';
import * as F from './flat.js';
import { HOUSE, floors } from '../../data/home.js';
import { AtHome } from '../life/athome.js';
import { TV } from '../ui/tv.js';
import { BAND } from '../ui/tvboard.js';
const PI = Math.PI, M = F.M, FN = { stairs:F.stairs, living:F.living, bed:F.bedroom, bath:F.bathroom }, V = new THREE.Vector3();
/** doors: cell, number in the shader, angle when open (metres for the one that slides), sounds */
/** share of the daylight that gets into a room */
const DAY = { stairs:.6, living:.95, bed:.7, bath:.35 };
const DOORS = { flat:{ c:'living', i:0, max:1.72, t:2.4, snd:['car_door_open','car_door_close'] }, fridge:{ c:'living', i:1, max:-1.75, t:3 }, slide:{ c:'living', i:2, max:1.0, t:2.2, slide:true }, room:{ c:'bed', i:0, max:1.55, t:2.6 }, robeL:{ c:'bed', i:1, max:-1.65, t:3 }, robeR:{ c:'bed', i:2, max:1.65, t:3 }, bath:{ c:'bath', i:0, max:-1.5, t:2.6 } };
/** the light of the television, and the sun through the panes with the shadow of the balcony above */
const EXTRA = /* glsl */`uniform vec4 uTv,uOa,uOb; uniform vec3 uTvC,uSL,uSC; uniform vec2 uSh;
vec3 more(vec3 p,vec3 n){ vec3 o=vec3(0.); if(uTv.w>.001){ vec3 d=uTv.xyz-p; float l=dot(d,d),r=sqrt(l)+1e-4; o+=uTvC*uTv.w*max(dot(n,d)/r*.8+.2,0.)*max(d.x/r,0.)/(.5+l*.6); }
 float nl=dot(n,uSL); if(uSC.r>.002&&nl>0.&&uSL.z>.04&&p.z<.02){ float t=-p.z/uSL.z,e=.008+t*.010; vec2 h=p.xy+uSL.xy*t; float k=0.; for(int i=0;i<2;i++){ vec4 q=i==0?uOa:uOb; float m=(q.x+q.y)*.5; k+=smoothstep(q.x,q.x+e,h.x)*smoothstep(q.y,q.y-e,h.x)*smoothstep(q.z,q.z+e,h.y)*smoothstep(q.w,q.w-e,h.y)*smoothstep(.02,.02+e,abs(h.x-m)); } k*=smoothstep(uSh.x+e,uSh.x-e,h.y+uSL.y/uSL.z*uSh.y); o+=uSC*nl*min(k,1.); } return o; }
`;
function materials(g) {
  const m = roomMaterials(g); Object.assign(m.u, { uTv:{value:new THREE.Vector4(0,0,0,0)}, uTvC:{value:new THREE.Color(0,0,0)}, uSL:{value:new THREE.Vector3(0,1,0)}, uSC:{value:new THREE.Color(0,0,0)}, uOa:{value:new THREE.Vector4(0,0,0,0)}, uOb:{value:new THREE.Vector4(0,0,0,0)}, uSh:{value:new THREE.Vector2(9,1.4)} });
  m.solid.fragmentShader = m.solid.fragmentShader.replace('void main(){', EXTRA+'void main(){').replace('+vec3(.010,.011,.013),o=', '+vec3(.010,.011,.013)+more(vP,N),o='); for (const q of [m.solid, m.glass]) q.vertexShader = q.vertexShader.replace('q.y*c-q.x*s)+d.xy;', 'q.y*c-q.x*s)+d.xy; p.x+=d.w;'); m.solid.name = 'home'; m.glass.name = 'homeglass'; return m;
}
const SCREEN = { vs:'varying vec2 vT; varying vec3 vN,vV; void main(){ vT=uv; vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.); vV=cameraPosition-w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
// picture, lettering above it, running text in four rows of one strip; old films lose their colour, changing the channel gives snow
  fs:`uniform sampler2D tV,tO,tK,tLu; uniform vec4 uEye; uniform float uExp; uniform float uOn,uNight,uBw,uFx,uTv; uniform vec4 uTk; uniform vec3 uFogCol; varying vec2 vT; varying vec3 vN,vV; float r2(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void main(){ vec3 V=normalize(vV); float f=pow(1.-max(dot(V,normalize(vN)),0.),4.); vec3 c=vec3(.012,.013,.015)+uFogCol*(.02+.35*f)*smoothstep(1.2,.1,vT.x*.8+(1.-vT.y)*.7)*.6; if(uOn>0.){ float t=floor(uTv*24.),n=r2(floor(vT*vec2(256.,144.))+t); vec3 p=texture2D(tV,vT).rgb;
 if(uBw>0.){ vec2 q=(vT-.5)*2.; float l=dot(p,vec3(.3,.59,.11)); l=smoothstep(.02,.95,l)*(1.-.22*dot(q,q))+(n-.5)*.07; l+=.18*step(.9985,r2(vec2(floor(vT.x*300.),t)))*step(.4,r2(vec2(t,1.))); p=vec3(l*(.96+.05*r2(vec2(t,7.))))*vec3(1.,.985,.95); }
 vec4 o=texture2D(tO,vT); p=mix(p,o.rgb,o.a); float y=vT.y*288./${BAND}.; if(uTk.w>0.&&y<1.&&vT.x>uTk.z){ float X=uTk.x+vT.x*512.; if(X>0.&&X<2048.){ vec4 k=texture2D(tK,vec2(fract(X/512.),1.-(floor(X/512.)+(1.-y))*.25)); p=mix(p,k.rgb,k.a); } } p=mix(p,vec3(n),uFx); float e=uExp*mix(1.,clamp(uEye.x*exp(-texture2D(tLu,vec2(.5)).r),uEye.y,uEye.z),uEye.w); /* the eye gets used to the dark, the screen stays as bright as it is */ c=c*.35+pow(max(p,0.),vec3(2.2))*uOn*1.05/max(e,.05); } gl_FragColor=vec4(c,1.); }` };
export class Home {
  constructor(g) {
    this.g = g; const [dx, dy, dz, nx, nz] = HOUSE.door, q = [dx, dz]; this.p = { x:dx, z:dz, y:dy, c:nz, s:nx, yaw:Math.atan2(nx, nz) }; this.Y = floors(HOUSE.gf, HOUSE.fh); this.fy = this.Y[3]+.02; const y = this.Y;
    this.group = new THREE.Group(); this.group.name = 'home'; this.group.visible = false; g.R.scene.add(this.group); this.C = {}; this.doors = {}; this.cols = []; this.job = null; this.up = 0; this.t = 0; this.lit = { stairs:0, living:0, bed:0, bath:0 }; this.lamp = { stairs:0, living:0, bed:0, bath:0 }; this.ready = false; goodsReady.then(() => { this.ready = true; }); this.stats = { ms:0, tris:0 };
    for (const k in DOORS) this.doors[k] = { k, ...DOORS[k], a:0, open:0 }; this.doors.gate = { k:'gate', a:0, open:0, max:-1.5, t:1.7, snd:['car_door_open','car_door_close'] }; this.zones = [{ name:'home', indoor:true, sound:'lobby room', L:{ id:'home', names:['חדר המדרגות','Stairwell'], h:this.p.y, x:q[0], z:q[1] }, home:this, in:(x, y, z) => this.where(x, y, z) === 'stairs' }, { name:'home', indoor:true, sound:'lobby room', L:{ id:'home', names:['הבית','Home'], h:this.p.y+this.fy, x:q[0], z:q[1] }, home:this, in:(x, y, z) => this.where(x, y, z) === 'flat' }];
    const X = [[-1.6,0],[8.6,0],[-1.6,-10.2],[8.6,-10.2]].map(([a, c]) => out(this.p, a, 0, c)), bx = X.map(q => q[0]), bz = X.map(q => q[2]); for (const z of this.zones) z.box = [Math.min(...bx), this.p.y-.2, Math.min(...bz), Math.max(...bx), this.p.y+y[4]+3, Math.max(...bz)]; g.landmarks.zones.unshift(...this.zones);
    this.at = new AtHome(this); this.tv = new TV(this); g.on('spawn', S => this.at.spawn(S)); this.stand(); g.on('quarter', (q, there, name) => { if (name === 'houses') this.stand(there ? null : q); });
  }
  /** the house itself comes and goes with its quarter (B = null while it is far away); each time it wears the painted porch again */
  stand(gone) { const b = this.g.buildings, B = b.stands(b.hero) && b.hero.quarter !== gone ? b.hero : null; if (B === this.B) return; this.B = B; this.veiled = false; }
  // ------------------------------------------------------------------ places
  /** a point of the house in the world */
  pt(x, y, z) { return out(this.p, x, y, z); }
  /** ... and of one of its rooms */
  of(c, x, y, z) { return out(this.C[c].p, x, y, z); }
  /** 'stairs', 'flat', 'balcony' or null; o = the point in house space */
  where(x, y, z, o) { const a = into(this.p, x, y, z), Y = this.fy; if (o) { o[0] = a[0]; o[1] = a[1]; o[2] = a[2]; } if (a[1] < -.4 || a[1] > this.Y[4]+2.6) return null; if (Math.abs(a[0]) < M.SW+.09 && a[2] < (a[1] < 2.62 ? -.95 : -.02) && a[2] > -M.SD-.1) return 'stairs'; if (a[1] > Y-.3 && a[1] < Y+M.H+.1 && a[0] > M.SW && a[0] < 8.4) return a[2] < -.05 && a[2] > -9.95 ? 'flat' : a[2] <= 1.55 && a[2] >= -.05 && a[0] > 4.9 ? 'balcony' : null; return null; }
  get in() { return this.spot === 'flat' || this.spot === 'stairs' || this.spot === 'balcony'; }
  /** distance of the camera behind the player (player.js) */
  get arm() { return this.spot === 'stairs' ? 1.75 : this.spot === 'flat' ? 2.15 : this.spot === 'balcony' ? 1.7 : undefined; }
  // ------------------------------------------------------------------ seen from the street
  /** porch, frames and balcony: made when the house first shows its real parts */
  front() {
    const mk = (f, cast) => { const m = F.cell({ w:3, h:16, d:6 }, 1, 908); f(m); const o = new THREE.Mesh(F.sunny(m.g), this.plain ||= F.plainMat()); this.fit(o, this.p); o.castShadow = cast; o.receiveShadow = true; return [o, m]; }, [o, m] = mk(m => F.outside(m, this.Y), true); this.out = o; o.name = 'home_front'; this.seat = m.seat; [this.shut] = mk(m => F.backs(m, this.Y), false); this.shut.name = 'home_shut';
    { const [d] = mk(m => F.gate(m), false); this.leaf = d; d.name = 'home_gate'; const c = out(this.p, .765, .16, -.925); d.position.set(...c); d.rotation.y = this.p.yaw; d.updateMatrix(); d.updateMatrixWorld(true); }
    { const G = F.cell({ w:3, h:16, d:6 }, 1, 908), g = G.g; for (const [x, y, z] of m.bulbs) { g.use('#ffcf86', 9).lathe(x, y-.035, z, [[.001, -.022], [.016, -.012], [.018, .004], [.008, .022]], 6); } this.bulbs = new THREE.Mesh(F.sunny(g), F.bulbMat()); this.fit(this.bulbs, this.p); }
    this.group.add(this.out, this.shut, this.leaf, this.bulbs); this.garden(); this.gate(); F.drop();
  }
  fit(o, p) { o.position.set(p.x, p.y, p.z); o.rotation.y = p.yaw; o.updateMatrix(); o.updateMatrixWorld(true); o.matrixAutoUpdate = false; }
  /** plants, washing and the bowl on the balcony: made again when they change */
  garden() { if (!this.out) return; const m = F.cell({ w:3, h:16, d:6 }, 1, 908); F.balcony(m, this.fy, this.at.balcony()); this.green?.geometry.dispose(); if (!this.green) { this.green = new THREE.Mesh(undefined, this.plain); this.green.castShadow = this.green.receiveShadow = true; this.fit(this.green, this.p); this.green.name = 'home_balcony'; this.group.add(this.green); } this.green.geometry = F.sunny(m.g); }
  /** colliders of the entrance: always there, so nobody walks into a hollow house */
  gate() { const { g, p } = this, B = (x0, y0, z0, x1, y1, z1, o) => { const c = out(p, (x0+x1)/2, (y0+y1)/2, (z0+z1)/2), b = g.phys.box(c[0], c[1], c[2], (x1-x0)/2, (y1-y0)/2, (z1-z0)/2, p.yaw, { groups:GR.static, tag:'home', ...o }); b.mat = 'stone'; return b; }; B(-1.6, 0, -1.0, -.28, 2.7, -.90); B(.77, 0, -1.0, 1.6, 2.7, -.90); B(-.28, 2.2, -1.0, .77, 2.7, -.90); B(-1.5, -.2, -.95, 1.5, .15, -.02); this.doors.gate.col = B(-.28, .15, -.97, .77, 2.2, -.90); this.doors.gate.col.mat = 'metal'; }
  /** the painted porch of the kit makes room for the real one */
  veil() { const f = this.g.facades, D = this.B, P = this.g.buildings.design(D), o = this.g.buildings.fronts(D, P).find(q => !q.shop && q.f.k === HOUSE.front); if (!o) return true; const q = this.pt(0, 0, 0), a = f.front({ B:D, f:{ k:HOUSE.front }, o:{ name:o.name }, x:q[0], z:q[2] }); if (!a) return false; f.mask(D, a[0], a[1], [-1.6,0,-1.02,1.6,2.75,-.93, -.24,.16,-.97,.73,2.21,-.78]); return true; }
  // ------------------------------------------------------------------ stairs and flat
  *build(flat) {
    const { g, Y } = this; for (const n of flat ? ['living','bed','bath'] : ['stairs']) {
      if (this.C[n]) continue; const c = F.cellAt(n, Y), q = out(this.p, c.x, c.y, c.z), yaw = this.p.yaw+(c.turn ? PI : 0), p = { x:q[0], y:q[1], z:q[2], yaw, c:Math.cos(yaw), s:Math.sin(yaw), w:c.w, d:c.d, h:c.h }, m = F.cell(c, g.R.preset === 'low' ? .6 : 1, 908+n.length); yield* FN[n](m, Y, this.mine); yield;
      const T = this.pool?.pop() || materials(g), u = T.u, C = { n, p, m:{ doors:m.doors, spots:m.spots, lamps:m.lamps, wins:m.wins, amb:m.amb, tv:m.tv, bed:m.bed, zap:m.zap, seats:m.tables, hits:m.hits, steps:m.steps }, T, L:[] }; u.uR.value.set(c.w/2, c.h, c.d, .05); u.uRW.value.setRGB(...m.uRW); u.uRF.value.setRGB(...m.uRF); u.uRC.value.setRGB(...m.uRC); u.uLc.value.setRGB(...m.lampCol).multiplyScalar(1.35); u.uFogCol = n === 'stairs' ? { value:new THREE.Vector3() } : U.uFogCol; const W = m.wins; u.uWin.value.set(W[0] ?? 90, W[2] ?? 91, W[1] ?? 90, W[3] ?? 91); for (let i = 0; i < LAMPS; i++) { const k = i*5; u.uLp.value[i].set(m.lamps[k] || 0, m.lamps[k+2] || 0, k < m.lamps.length ? Math.min(1, m.lamps[k+3]) : 0); } for (const f of u.uFt.value) f.z = 0; for (let i = 0; i < 4; i++) { const d = m.doors[i]; u.uDoor.value[i].set(d ? d.x : 0, d ? d.z : 0, 0, 0); } if (m.wday) { u.uOa.value.set(...m.wday[0]); u.uOb.value.set(...m.wday[1]); u.uSh.value.set(3.0025-.24, 1.40); }
      const add = (geo, mat, order) => { const o = new THREE.Mesh(geo, mat); this.fit(o, p); o.renderOrder = order; geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, c.h/2, -c.d/2), Math.hypot(c.w, c.h, c.d)/2+.3); C.L.push(o); this.group.add(o); o.visible = false; return o; }; C.solid = add((yield* m.g.build()).geo, T.solid, 0); C.tris = m.g.m/3; yield; if (m.l.m) { C.glass = add((yield* m.l.build()).geo, T.glass, 900); C.tris += m.l.m/3; } yield;
      if (m.words.length && Signs.ok) { const S = new Signs(); for (const [x, y, z, a, s, font, H, max, col, st] of m.words) { const w = out(p, x, y, z); S.text([w[0], w[1], w[2], a+yaw, 0], font, s, 0, 0, H, max, col, st); } for (const o of S.build(1).filter(Boolean)) { o.renderOrder = 901; o.visible = false; C.L.push(o); this.group.add(o); } } yield;
      C.cols = this.walls(n, m, C); this.C[n] = C; if (n === 'living') { this.screen(C); this.things(); } this.stats.tris += C.tris; yield;
    }
    this.up = flat ? 2 : Math.max(1, this.up);
  }
  /** letters on the table, food in the fridge, the plant: built again when something changes */
  things() { const C = this.C.living; if (!C) return; const c = F.cellAt('living', this.Y), m = F.cell(c, 1, 5), q = m.g; F.loose(m, this.at.state(), C.m); const it = q.build(); let r; do r = it.next(); while (!r.done); if (C.loose) { C.loose.geometry.dispose(); C.loose.geometry = r.value.geo; } else { C.loose = new THREE.Mesh(r.value.geo, C.T.solid); this.fit(C.loose, C.p); C.L.push(C.loose); this.group.add(C.loose); } C.loose.geometry.boundingSphere = C.solid.geometry.boundingSphere; C.loose.visible = C.solid.visible; if (!this.job) F.drop(); }
  screen(C) { const t = C.m.tv, geo = new THREE.PlaneGeometry(t.w, t.h), mat = this.tvMat ||= new THREE.ShaderMaterial({ uniforms:{ tV:{value:null}, tO:{value:null}, tK:{value:null}, uTk:{value:new THREE.Vector4()}, uBw:{value:0}, uFx:{value:0}, uTv:{value:0}, tLu:{value:null}, uEye:{value:this.g.R.eye}, uExp:{value:1}, uOn:{value:0}, uNight:U.uNight, uFogCol:U.uFogCol }, vertexShader:SCREEN.vs, fragmentShader:SCREEN.fs }), o = C.tv = new THREE.Mesh(geo, mat); const q = out(C.p, t.x, t.y, t.z); o.position.set(...q); o.rotation.y = C.p.yaw+t.yaw; o.updateMatrix(); o.updateMatrixWorld(true); o.matrixAutoUpdate = false; o.name = 'home_tv'; C.L.push(o); this.group.add(o); C.T.u.uTv.value.set(t.x, t.y, t.z, 0); }
  /** colliders: walls and floors stop the camera, furniture only bodies */
  walls(n, m, C) {
    const { g } = this, p = C.p, L = [], box = (x0, y0, z0, x1, y1, z1, thin, mat = 'stone') => { if (x1-x0 < .01 || y1-y0 < .01 || z1-z0 < .01) return null; const c = out(p, (x0+x1)/2, (y0+y1)/2, (z0+z1)/2), b = g.phys.box(c[0], c[1], c[2], (x1-x0)/2, (y1-y0)/2, (z1-z0)/2, p.yaw, { groups:thin ? GR.thin : GR.static, tag:'home' }); b.mat = mat; L.push(b); return b; }, T = .12;
    const wall = (s, H = []) => { const lz = s === 'L' || s === 'R', a0 = lz ? m.z0 : m.x0, a1 = lz ? 0 : m.x1, f = (a, b, u, v) => s === 'L' ? box(m.x0-T, u, a, m.x0, v, b) : s === 'R' ? box(m.x1, u, a, m.x1+T, v, b) : s === 'B' ? box(a, u, m.z0-T, b, v, m.z0) : box(a, u, 0, b, v, T); let a = a0; for (const [q, r, u, v] of H) { f(a, q, 0, m.h); if (u > .02) f(q, r, 0, u); f(q, r, v, m.h); a = r; } f(a, a1, 0, m.h); };
    if (n === 'stairs') {
      const W = M.SW, Y = this.Y, V3 = m.tri, P = new Float32Array(V3.v.length); for (let i = 0; i < P.length; i += 3) { const q = out(p, V3.v[i], V3.v[i+1], V3.v[i+2]); P[i] = q[0]; P[i+1] = q[1]; P[i+2] = q[2]; } const t = g.phys.mesh(P, new Uint32Array(V3.i), { groups:GR.static, tag:'home' }); t.mat = 'stone'; L.push(t);
      const R = [], I = [], rq = (z0, y0, z1, y1) => { const o = R.length/3; for (const [y, z] of [[y0, z0], [y1, z1], [y1+.92, z1], [y0+.92, z0]]) R.push(...out(p, 0, y, z)); I.push(o, o+1, o+2, o, o+2, o+3); }; for (const s of m.steps) { rq(s.zA, s.y, s.zM, s.ym); rq(s.zM, s.ym, M.E, s.y1); } L.push(g.phys.mesh(new Float32Array(R), new Uint32Array(I), { groups:GR.thin, tag:'home' }));
      wall('L'); wall('B'); wall('R', this.mine === 0 ? [] : [[M.DZ[0], M.DZ[1], Y[3], Y[3]+2.07]]); box(-W, m.h, m.z0, W, m.h+.1, 0); box(-W, Y[4], M.E, -.02, Y[4]+.95, M.E+.06, true, 'metal'); box(-W, 2.62, -.95, W, Y[1]-.02, 0);
    } else {
      box(m.x0-T, -.16, m.z0-T, m.x1+T, 0, .2, false, 'tiles'); box(m.x0, m.h, m.z0, m.x1, m.h+.1, .1); const H = { living:{ F:[[.53,2.70,0,2.29]], L:[[-1.77,-.87,0,2.05]], B:[[-.31,.59,0,2.12]], R:[] }, bed:{ F:[], L:[], R:[[-4.20,-3.45,0,2.04]], B:[[.635,1.535,0,2.12]] }, bath:{ F:[], L:[], B:[], R:[[-.98,-.23,0,2.04]] } }[n]; for (const s in H) wall(s, H[s]);
      if (n === 'living') { const x = m.x1; box(.15, -.16, .15, 3.5, -.02+.0, 1.58, false, 'stone'); box(.15, 0, 1.50, 3.5, 1.02, 1.58, true, 'metal'); box(.12, 0, .2, .18, 1.02, 1.58, true, 'metal'); box(3.46, 0, .2, 3.54, 2.4, 1.3, false); box(3.46, 0, 1.2, 3.54, 1.02, 1.58, true, 'metal'); }
      for (const h of m.hits) { const c = out(p, h.x, h.y, h.z), b = g.phys.box(c[0], c[1], c[2], h.hx, h.hy, h.hz, p.yaw+h.yaw, { groups:h.shell ? GR.static : GR.thin, tag:'home' }); b.mat = h.mat; L.push(b); }
    }
    for (const k in this.doors) { const d = this.doors[k], q = d.c === n && m.doors[d.i]; if (!q || k === 'fridge' || /^robe/.test(k)) continue; const e = q.dir*q.w; d.col = q.lz ? box(q.x-.03, 0, Math.min(q.z, q.z+e), q.x+.03, q.h, Math.max(q.z, q.z+e), false, 'wood') : box(Math.min(q.x, q.x+e), 0, q.z-.03, Math.max(q.x, q.x+e), q.h || 2.29, q.z+.03, d.slide, d.slide ? 'glass' : 'wood'); d.col?.setEnabled(d.open < .5); }
    return L;
  }
  down(flat) {
    const { g } = this; for (const n of flat ? ['living','bed','bath'] : ['living','bed','bath','stairs']) { const C = this.C[n]; if (!C) continue; for (const c of C.cols) g.phys.w.removeCollider(c, false); for (const o of C.L) { this.group.remove(o); o.geometry.dispose(); } (this.pool ||= []).push(C.T); this.C[n] = null; for (const k in this.doors) if (this.doors[k].c === n) { this.doors[k].col = null; this.doors[k].a = this.doors[k].open = 0; } } this.up = flat && this.C.stairs ? 1 : 0; F.drop();
  }
  // ------------------------------------------------------------------ doors and lamps
  /** opens or closes a door; returns whether it moves */
  door(k, open = !this.doors[k].open) { const d = this.doors[k]; if (!!d.open === !!open) return false; d.open = open ? 1 : 0; if (d.snd) { const q = this.doorAt(k); this.g.sound.play(d.snd[open ? 0 : 1], { x:q[0], y:q[1], z:q[2], vol:.5, rate:k === 'flat' ? .8 : .7 }); } if (open) d.col?.setEnabled(false); this.at.moved?.(k, open); return true; }
  doorAt(k) { const d = this.doors[k]; if (k === 'gate') return this.pt(.25, 1.1, -.93); const C = this.C[d.c], q = C?.m.doors[d.i]; return q ? out(C.p, q.lz ? q.x : q.x+q.dir*q.w/2, 1.1, q.lz ? q.z+q.dir*q.w/2 : q.z) : this.pt(0, 1, 0); }
  swing(dt) {
    for (const k in this.doors) { const d = this.doors[k]; if (d.a === d.open) continue; d.a = clamp(d.a+Math.sign(d.open-d.a)*dt*d.t, Math.min(d.a, d.open), Math.max(d.a, d.open)); const s = d.a*d.a*(3-2*d.a)*d.max; if (k === 'gate') { if (this.leaf) this.leaf.rotation.y = this.p.yaw+s; this.leaf?.updateMatrix(); this.leaf?.updateMatrixWorld(true); } else { const u = this.C[d.c]?.T.u.uDoor.value[d.i]; if (u) d.slide ? u.w = s : u.z = s; } if (d.a === 0) d.col?.setEnabled(true); }
  }
  light(n, on = !this.lamp[n]) { this.lamp[n] = on ? 1 : 0; }
  // ------------------------------------------------------------------ every frame
  update(dt) {
    const g = this.g; if (!g.facades?.K || !g.player) return; const P = g.player, c = g.R.cam.position, A = this.a ||= [0, 0, 0], was = this.spot; this.spot = P.car ? (into(this.p, P.pos.x, P.pos.y, P.pos.z).forEach((v, i) => { A[i] = v; }), null) : this.where(P.x, P.y+.5, P.z, A); if (was !== this.spot) this.at.cross(was, this.spot);
    this.tv.desk.update(dt); /* the news desk works also when the house is far away */ if (this.at.back) this.at.wake(); if ((this.t -= dt || .016) <= 0) {
      this.t = .2; this.at.hello(); const on = !!this.B?.worn; if ((on || this.in) && !this.out) this.front(); if (on && !this.veiled) this.veiled = this.veil(); this.group.visible = on || this.in; const d = Math.hypot(A[0], A[2]), out = !this.in;
      if (!this.job && this.ready && (on || this.want)) { if (!this.C.stairs && (d < 13 && !P.car || this.want)) this.job = this.build(false); else if (this.C.stairs && !this.C.bath && (this.in && A[1] > this.Y[1]+1.2 || this.want)) this.job = this.build(true); } if (out && !this.job && !this.want) { if (this.C.living && d > 26) this.down(true); if (this.C.stairs && d > 34) this.down(false); }
    }
    if (this.job) { const t0 = performance.now(), lim = this.fast ? 1e9 : this.in ? 5 : 2.2; let r; do r = this.job.next(); while (!r.done && performance.now()-t0 < lim); this.stats.ms = performance.now()-t0; if (r.done) { this.job = null; F.drop(); } }
    if (!this.group.visible) { U.uRoomK.value = this.g.rooms?.glim ?? 1; return; } this.swing(dt); const C = this.C, e = this.where(c.x, c.y, c.z), hi = A[1] > this.Y[2]+.8 && this.in, flat = hi && !!C.living, st = !!C.stairs && (this.spot === 'stairs' || !this.in && Math.hypot(A[0], A[2]) < 11 || this.doors.flat.a > 0 || e === 'stairs'); for (const n of F.CELLS) { const q = C[n]; if (!q) continue; const v = n === 'stairs' ? st : n === 'living' ? flat : flat && this.spot !== 'stairs'; if (q.vis !== v) { q.vis = v; for (const o of q.L) o.visible = v; } if (v) this.live(q, n, dt); }
    // people in the flat are as bright as the room they stand in
    const w = this.spot === 'flat' ? A[2] > -5.36 ? 'living' : A[0] < 3.92 ? 'bath' : 'bed' : this.spot === 'stairs' ? 'stairs' : null; U.uRoomK.value = !w ? 1 : damp(U.uRoomK.value, .10+.90*Math.max(this.lit[w], (1-U.uNight.value)*DAY[w])+(w === 'living' && this.tv.on ? .16*this.tv.lum : 0), 9, dt);
    if (this.shut) this.shut.visible = !flat && !(st && this.in); /* a loaded game can begin inside, before the front stands */ this.at.update(dt); this.tv.update(dt, flat);
  }
  /** light and shadows under the feet in one room */
  live(q, n, dt) {
    const u = q.T.u, g = this.g, P = g.player; this.lit[n] = damp(this.lit[n], this.lamp[n], 9, dt || .016); u.uR.value.w = .0+this.lit[n]; const F0 = u.uFt.value; let k = 0; const foot = (x, y, z) => { const a = into(q.p, x, y, z); if (k < FEET && Math.abs(a[1]) < .5) F0[k++].set(a[0], a[2], 1); }; if (!P.sit) foot(P.x, P.y, P.z); for (const v of this.at.guests || []) foot(v.x, v.y, v.z); while (k < FEET) F0[k++].z = 0;
    if (n === 'stairs') { const c = U.uFogCol.value, l = (c.x*.3+c.y*.59+c.z*.11)*.8; u.uFogCol.value.set(l*1.04+c.x*.2, l+c.y*.2, l*.93+c.z*.2); } // milk glass: the day comes in without the blue of the sky
    if (n === 'living' || n === 'bed') { const s = U.uSun.value, c = q.p.c, i = q.p.s; u.uSL.value.set(s.x*c-s.z*i, s.y, s.x*i+s.z*c); u.uSC.value.copy(U.uSunCol.value).multiplyScalar(s.y > .02 && n === 'living' ? .55 : 0); if (n === 'living') { u.uTv.value.w = this.tv.on ? this.tv.lum : 0; u.uTvC.value.copy(this.tv.tint); this.tvMat.uniforms.uOn.value = this.tv.on ? 1 : 0; } }
  }
}
