// The sea along the strip in the game: when the water is there (world/surf.js draws it), where nobody can wade any further, and the hazy land beyond the border of the map.
// The bed under the water is the ground of the game itself (city.T); its waves and the way to the shore come from assets/sea/field.pack.json. Drawn only near the coast or from high up: on Kaplan it costs nothing.
import { THREE, std } from '../render/shared.js';
import { G } from '../phys/world.js';
import { Sea as Water, LEVEL } from './surf.js';
import { Rocks } from './sand.js';
const WADE = 1.25, NEAR = 900, READY = 1500, HIGH = 22;
const ALL = /[?&]manual\b/.test(location.search);       // tests see it complete
/** land nobody can reach: quarters, streets, gardens, flat and hazy */
const LAND = `
uniform highp sampler2D sF; uniform vec4 sG,sE; uniform vec2 sZ; uniform vec3 sO; uniform vec4 uIn;
vec4 beyond(vec2 p){ vec2 e=vec2(p.x-sO.x,-p.y-sO.y),q=vec2(dot(e,sE.xy),dot(e,sE.zw)); float h=textureLod(sF,((q-sG.xy)*sG.z+.5)*sZ,0.).x; if(h<.02||(p.x>uIn.x&&p.x<uIn.z&&p.y>uIn.y&&p.y<uIn.w)) return vec4(0.);
 float a=vnoise(p*.0042),b=vnoise(p*.021+7.),c=vnoise(p*.083); vec3 k=mix(vec3(.33,.315,.28),vec3(.115,.15,.075),smoothstep(.56,.74,a*.6+b*.4)); k*=.62+.62*c; return vec4(mix(vec3(.46,.38,.25),k,smoothstep(1.2,2.2,h)),1.); }`;
export class Sea {
  constructor(g) {
    this.g = g; const A = g.city.meta.areas.find(a => a[0] < -2000); if (!A || !g.city.tx) return; this.A = A; this.safe = null; this.water = null;
    if (g.quarters?.use && g.fields && g.tex) this.rocks = new Rocks(g);
    g.quarters?.use?.({ name:'wade', r:190, load:q => this.shallows(q), free:(q, own) => own && g.phys.free(own) });
  }
  /** fetches the water when somebody comes towards the coast */
  async load() { try { const a = await Water.load(), w = new Water(this.g, a); const j = w.settle(this.g.city), all = this.g.state !== 'play' || ALL; for (;;) { if (j.next().done) break; if (!all) await new Promise(f => setTimeout(f, 8)); } this.border(); this.water = w; } catch (e) { this.g.fault?.(e, 'sea'); } }
  border() {
    const A = this.A, mat = std({ transparent:true, roughness:.95 }, { key:'beyond', uniforms:{ ...Water.uniforms, uIn:{ value:new THREE.Vector4(A[0], -A[3], A[2], -A[1]) } }, fs:LAND, map:'{ vec3 wp=cameraPosition-vViewPosition*mat3(viewMatrix); vec4 b=beyond(wp.xz); if(b.a<.5) discard; diffuseColor=b; }' });
    const e = new THREE.PlaneGeometry(1, 1, 8, 8); e.rotateX(-Math.PI/2); const m = this.land = new THREE.Mesh(e, mat), x0 = A[0]-600, x1 = A[2]+8200, z0 = -A[3]-6200, z1 = -A[1]+6200; m.scale.set(x1-x0, 1, z1-z0); m.position.set((x0+x1)/2, LEVEL+.3, (z0+z1)/2); m.receiveShadow = false; m.frustumCulled = false; m.name = 'land beyond'; m.renderOrder = -5; m.visible = false; this.g.R.scene.add(m);
  }
  /** an invisible wall in the water where it gets too deep to wade */
  *shallows(q) {
    const T = this.g.city, H = LEVEL-WADE, P = [], I = [], n = 64, s = (q.x1-q.x0)/n, z0 = Math.min(q.z0, q.z1), V = new Float32Array((n+1)*(n+1)); let any = false; for (let j = 0; j <= n; j += 8) for (let i = 0; i <= n; i += 8) if (T.T(q.x0+i*s, z0+j*s) < LEVEL+2.5) any = true; if (!any) return null; any = false;
    for (let j = 0, v = 0; j <= n; j++) { for (let i = 0; i <= n; i++, v++) { V[v] = T.T(q.x0+i*s, z0+j*s)-H; if (V[v] < 0) any = true; } if (j%16 === 15) yield; } if (!any) return null;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const c = [[i,j],[i+1,j],[i+1,j+1],[i,j+1]], h = c.map(([a, b]) => V[b*(n+1)+a]), e = []; for (let k = 0; k < 4; k++) { const a = h[k], b = h[(k+1)%4]; if (a < 0 !== b < 0) { const t = a/(a-b), p = c[k], r = c[(k+1)%4]; e.push([q.x0+(p[0]+(r[0]-p[0])*t)*s, z0+(p[1]+(r[1]-p[1])*t)*s]); } }
      for (let k = 0; k+1 < e.length; k += 2) { const v = P.length/3, [a, b] = [e[k], e[k+1]]; if (Math.hypot(a[0]-b[0], a[1]-b[1]) < .02) continue; P.push(a[0], LEVEL-5, a[1], b[0], LEVEL-5, b[1], b[0], LEVEL+9, b[1], a[0], LEVEL+9, a[1]); I.push(v, v+1, v+2, v, v+2, v+3); } }
    if (!I.length) return null; yield; return yield* this.g.phys.quarter([{ P:new Float32Array(P), I:new Uint32Array(I), groups:G.KIN<<16|G.CAR|G.CHAR|G.PROP|G.RAG|G.KIN, tag:'water', friction:.1 }]);
  }
  update(dt) {
    if (!this.A) return; const c = this.g.R.cam.position, y = c.y-this.g.city.T(c.x, c.z), x = Math.max(this.A[0]-c.x, 0, c.x-this.A[2]), high = y > HIGH || c.y > HIGH+20; this.near = x < NEAR || high;
    if (!this.water) { if (!this.asked && (x < READY || high)) { this.asked = true; this.ready = this.load(); } } else this.water.update(dt); this.rescue();
  }
  /** fits the sheet of water to the eye, right before the picture is drawn */
  view(cam) { const w = this.water; if (!w) return; w.group.visible = this.land.visible = this.near; if (this.near) w.pick(cam); }
  /** height and push of the water for a body in it (surf.js) */
  at(x, z, o) { return this.water?.at(x, z, o) || null; }
  /** whoever got under water all the same stands on the beach again */
  rescue() { const p = this.g.player; if (!p || this.g.state !== 'play' || p.x === undefined) return; const T = this.g.city.T(p.x, p.z); if (T > LEVEL-.6 && !p.car) this.safe = [p.x, p.z]; else if (this.safe && !p.car && p.y < LEVEL-WADE-.7) p.place(...this.safe, p.yaw); }
}
