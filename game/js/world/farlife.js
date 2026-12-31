// What lives far away: the heads of all street lamps with their halos, traffic lights, and cars on the streets beyond those that are really there (actors/cars.js ends about 260 m from the player).
// Lamps and signals are points in one draw call; cars are one more, and one for their lights in the evening.
import { THREE, U, std } from '../render/shared.js';
import { rng, clamp, dist2 } from '../core/util.js';
import { PAINTS } from '../../data/traffic.js';
const V3 = THREE.Vector3, F = Float32Array;
/** by the kinds of tools/map/lights.py: height of the head over the street, its size, both in metres, colour of the white and of the warm lamp */
const HEAD = [[8.62, .50, [1,.93,.80], [1,.72,.42]], [4.28, .34, [1,.80,.56]], [20.85, 1.2, [1,.96,.88]], [7.22, .48, [1,.93,.80], [1,.72,.42]], [1.6, .8, [.86,.94,1]]];
/** colour of a signal by what it shows (Graph.signal) */
const SHOW = { 0:[.10,1,.50], 1:[1,.55,.06], 2:[1,.07,.04], 2.5:[0,0,0], 3:[.10,1,.50], 4:[1,.16,.05] };
const NEAR = 236, CARS = { low:150, medium:240, high:360, ultra:520 }, REACH = { low:900, medium:1100, high:1300, ultra:1600 }, ROAD = { motorway:1, trunk:1, primary:1, secondary:.8, tertiary:.45, unclassified:.16, residential:.16 };
export class FarLife {
  constructor(g, pack) { this.g = g; this.r = rng(5150); this.n = CARS[g.R.preset] || CARS.high; this.far = REACH[g.R.preset] || REACH.high; this.uPx = { value:900 }; this.lamps(pack.buf); this.fleet(); this.beams(); }
  lamps({ p, k }) {
    const G = this.g.graph, T = this.g.city, S = this.sig = G.links.filter(l => l.sig >= 0 && l.len > 12), n = k.length, N = n+S.length, P = new F(N*3), C = new F(N*4), D = new F(N*3), at = {};
    for (let i = 0; i < n; i++) { const x = p[i*2]/10, z = p[i*2+1]/10, h = HEAD[k[i]&7], c = h[k[i]&8 ? 3 : 2] || h[2]; P[i*3] = x; P[i*3+1] = T.T(x, z)+h[0]; P[i*3+2] = z; C.set([...c, h[1]], i*4); }
    S.forEach((l, j) => { const i = n+j; G.at(l, l.len-.6, Math.max(...l.off)+2.6, at); P[i*3] = at.x; P[i*3+1] = at.y+3.3; P[i*3+2] = at.z; C.set([0,0,0,.3], i*4); D.set([-at.dx, -at.dz, 1], i*3); });
    const q = this.q = new THREE.BufferGeometry(), a = this.sc = new THREE.BufferAttribute(C, 4).setUsage(THREE.DynamicDrawUsage); q.setAttribute('position', new THREE.BufferAttribute(P, 3)); q.setAttribute('aC', a); q.setAttribute('aD', new THREE.BufferAttribute(D, 3)); this.n0 = n; this.last = new F(S.length).fill(-1);
    const m = new THREE.ShaderMaterial({ transparent:true, depthWrite:false, blending:THREE.AdditiveBlending, uniforms:{ uPx:this.uPx, uNight:U.uNight, uFogD:U.uFogD }, vertexShader:`attribute vec4 aC; attribute vec3 aD; uniform float uPx,uNight,uFogD; varying vec3 vC; varying float vK;
void main(){ vec3 w=position,e=cameraPosition-w; float L=length(e); e/=L; gl_Position=projectionMatrix*viewMatrix*vec4(w+e*min(.45,L*.03),1.);
 float core=aC.w*uPx/L,k; if(aD.z<.5) k=uNight*mix(.20,1.,smoothstep(.34,-.02,e.y))*smoothstep(7.,34.,L)*2.6;   // lamps shine down and to the side, little goes up; the ones close by are models that shine themselves
 else k=mix(.5,1.5,uNight)*smoothstep(.15,.75,dot(e.xz,aD.xy))*smoothstep(260.,330.,L);
 float px=clamp(core*7.,5.,150.); gl_PointSize=px; vK=max(core,1.7)/px; vC=aC.rgb*k*min(1.,.34+core*.6)*exp(-L*uFogD*2.); if(k<.01) gl_Position=vec4(2.,2.,2.,1.); }`,
      fragmentShader:`varying vec3 vC; varying float vK; void main(){ float r=length(gl_PointCoord*2.-1.); if(r>1.) discard; float h=1.-r; gl_FragColor=vec4(vC*(smoothstep(vK*1.6,vK*.4,r)+.15*h*h*h),1.); }` });
    const o = new THREE.Points(q, m); o.frustumCulled = false; o.renderOrder = 27; this.g.R.scene.add(o); this.dots = o;
  }
  /** a car and a bus with the same corners: aB = the place of a corner on a bus, aM what it is made of: 0 paint, 1 glass, 2 tyres and shade */
  fleet() {
    const P = [], N = [], B = [], M = [], I = [], quad = (c, b, m) => { const o = P.length/3, u = new V3().subVectors(new V3(...c[1]), new V3(...c[0])), v = new V3().subVectors(new V3(...c[2]), new V3(...c[0])), n = u.cross(v).normalize(); c.forEach((p, i) => { P.push(...p); B.push(...b[i]); N.push(n.x, n.y, n.z); M.push(m); }); I.push(o, o+1, o+2, o, o+2, o+3); };
    // a ring of walls between two outlines [half width, z back, z front] at two heights
    const ring = (y0, a, y1, b, Y0, A, Y1, C, m) => { const c = ([w, z0, z1], y) => [[w,y,z0],[w,y,z1],[-w,y,z1],[-w,y,z0]], p = c(a, y0), q = c(b, y1), s = c(A, Y0), t = c(C, Y1); for (let i = 0; i < 4; i++) { const j = (i+1)%4; quad([p[j], p[i], q[i], q[j]], [s[j], s[i], t[i], t[j]], m); } }, lid = (y, [w, z0, z1], Y, [W, Z0, Z1], m) => quad([[-w,y,z0],[-w,y,z1],[w,y,z1],[w,y,z0]], [[-W,Y,Z0],[-W,Y,Z1],[W,Y,Z1],[W,Y,Z0]], m);
    const bus = [1.27,-6,6]; ring(.16, [.84,-2.02,2.06], .38, [.88,-2.18,2.2], .2, bus, .5, bus, 2); ring(.38, [.88,-2.18,2.2], .92, [.86,-2.12,2.05], .5, bus, 1.35, bus, 0); lid(.92, [.86,-2.12,2.05], 1.35, bus, 0); ring(.92, [.80,-1.75,.95], 1.40, [.62,-1.10,.20], 1.35, bus, 2.55, bus, 1); ring(1.40, [.62,-1.10,.20], 1.46, [.60,-1.05,.12], 2.55, bus, 3.05, [1.22,-5.9,5.9], 0); lid(1.46, [.60,-1.05,.12], 3.05, [1.22,-5.9,5.9], 0);
    const q = new THREE.InstancedBufferGeometry(), n = this.n; q.setAttribute('position', new THREE.BufferAttribute(new F(P), 3)); q.setAttribute('normal', new THREE.BufferAttribute(new F(N), 3)); q.setAttribute('aB', new THREE.BufferAttribute(new F(B), 3)); q.setAttribute('aM', new THREE.BufferAttribute(new F(M), 1)); q.setIndex(I); this.A = new THREE.InstancedBufferAttribute(new F(n*4), 4).setUsage(THREE.DynamicDrawUsage); this.B = new THREE.InstancedBufferAttribute(new F(n*4), 4).setUsage(THREE.DynamicDrawUsage); q.setAttribute('iA', this.A); q.setAttribute('iB', this.B); q.instanceCount = 0; this.cq = q;
    this.uHe = { value:new THREE.Vector2() }; const mat = std({ roughness:.42, metalness:.12 }, { key:'farcar', uniforms:{ uHe:this.uHe }, vs:'attribute vec3 aB; attribute vec4 iA,iB; attribute float aM; uniform vec2 uHe; varying vec4 vF;', vnormal:'{ float c=cos(iA.w),s=sin(iA.w); vec3 n=objectNormal; objectNormal=vec3(n.x*c+n.z*s,n.y,-n.x*s+n.z*c); }',
      vmain:`{ float c=cos(iA.w),s=sin(iA.w); vec3 p=mix(position,aB,iB.w)*smoothstep(${NEAR}.,${NEAR+18}.,distance(iA.xz,uHe)); transformed=vec3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c)+iA.xyz; vF=vec4(iB.rgb,aM); }`, fs:'varying vec4 vF;', map:'diffuseColor.rgb=vF.w<.5?vF.rgb:vF.w<1.5?vec3(.030,.036,.042):vec3(.022);', rough:'roughnessFactor=vF.w<.5?.36:vF.w<1.5?.12:.95;' });
    const o = new THREE.Mesh(q, mat); o.frustumCulled = false; this.g.R.scene.add(o); this.body = o; this.cars = [...Array(n)].map((_, i) => ({ i, l:null, s:0, v:0, k:0, bus:i%19 === 7 ? 1 : 0 })); const W = PAINTS.reduce((s, p) => s+p[0], 0); for (const c of this.cars) { let w = this.r()*W, p = PAINTS[0][1]; for (const e of PAINTS) if ((w -= e[0]) < 0) { p = e[1]; break; } if (c.bus) p = [.16,.42,.20]; this.B.array.set([...p.map(v => v*v), c.bus], c.i*4); this.A.array[c.i*4+1] = -2000; } this.B.needsUpdate = true;
  }
  /** lights of these cars: a white glow in front, a red one behind, the light on the road */
  beams() {
    const q = new THREE.InstancedBufferGeometry(), P = [], E = [], I = []; for (let e = 0; e < 3; e++) { for (const [x, y] of [[-1,-1],[1,-1],[1,1],[-1,1]]) { P.push(x, y, 0); E.push(e); } I.push(e*4, e*4+1, e*4+2, e*4, e*4+2, e*4+3); } q.setAttribute('position', new THREE.BufferAttribute(new F(P), 3)); q.setAttribute('aE', new THREE.BufferAttribute(new F(E), 1)); q.setIndex(I); q.setAttribute('iA', this.A); q.setAttribute('iB', this.B); q.instanceCount = 0; this.bq = q;
    const m = new THREE.ShaderMaterial({ transparent:true, depthWrite:false, blending:THREE.AdditiveBlending, polygonOffset:true, polygonOffsetFactor:-6, polygonOffsetUnits:-6, uniforms:{ uPx:this.uPx, uNight:U.uNight, uFogD:U.uFogD, uHe:this.uHe }, vertexShader:`attribute vec4 iA,iB; attribute float aE; uniform float uPx,uFogD; uniform vec2 uHe; varying vec2 vP; varying vec3 vC; varying float vE;
void main(){ vP=position.xy; vE=aE; vec3 f=vec3(sin(iA.w),0.,cos(iA.w)),w=iA.xyz; float len=mix(2.25,6.05,iB.w),on=smoothstep(${NEAR}.,${NEAR+18}.,distance(iA.xz,uHe)),L=distance(cameraPosition,w),h=exp(-L*uFogD*2.4);
 if(aE>1.5){ vec3 r=vec3(f.z,0.,-f.x); w+=f*(len+.6+(position.y+1.)*7.5)+r*position.x*(1.1+1.3*(position.y+1.)); w.y+=.05; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); vC=vec3(.30,.27,.21)*on*h; }
 else { float s=aE<.5?1.:-1.; w+=f*len*s; w.y+=.72; vec3 v=normalize(cameraPosition-w); float k=max(dot(v,f)*s,0.); k=.06+k*sqrt(k); vec4 q=viewMatrix*vec4(w+v*.5,1.); float r=max(aE<.5?.95:.70,1.9*L/uPx); q.xy+=position.xy*r; gl_Position=projectionMatrix*q; vC=(aE<.5?vec3(3.0,2.8,2.35):vec3(1.5,.055,.035))*k*on*h*min(1.,.3+90./L*1.6); }
 if(on<.01) gl_Position=vec4(2.,2.,2.,1.); }`, fragmentShader:`varying vec2 vP; varying vec3 vC; varying float vE; void main(){ float a; if(vE<1.5){ float r=length(vP); a=pow(max(0.,1.-r),2.2)+.7*smoothstep(.34,.0,r); } else { float y=vP.y*.5+.5; a=smoothstep(0.,.12,y)*pow(1.-y,1.3)*smoothstep(1.,.1,abs(vP.x)); } gl_FragColor=vec4(vC*a,1.); }` });
    const o = new THREE.Mesh(q, m); o.frustumCulled = false; o.renderOrder = 28; this.g.R.scene.add(o); this.glow = o;
  }
  /** a car gets a new place somewhere between the traffic that is really there and the end of the view */
  seat(c, x, z) {
    const G = this.g.graph, a = this.r()*6.2832, d = Math.sqrt(NEAR**2+this.r()*(this.far**2-NEAR**2)), n = G.nearest(x+Math.cos(a)*d, z+Math.sin(a)*d, undefined, 40, l => l.go && l.len > 24 && ROAD[l.cls]); c.l = null; if (!n || this.r() > ROAD[n.l.cls] || c.bus && ROAD[n.l.cls] < .4 || this.g.cars?.eyes.dead(n.l)) return;
    const k = Math.floor(this.r()*n.l.off.length); if (!n.l.open?.[k]) return; c.l = n.l; c.k = k; c.s = clamp(n.s, 4, n.l.len-4); c.v = n.l.v*.7;
  }
  update(dt, force) {
    const g = this.g, G = g.graph, R = g.R, cam = R.cam.position; this.uPx.value = (R.H || 720)/(2*Math.tan(R.cam.fov*Math.PI/360)); this.uHe.value.set(cam.x, cam.z); const night = U.uNight.value > .25 || g.sky?.rain > .4;
    { const L = this.last, C = this.sc.array; let a = -1, b = 0; this.sig.forEach((l, i) => { const v = G.signal(l), q = v === 3 && G.time%1 > .5 ? 2.5 : v; if (q === L[i]) return; L[i] = q; C.set(SHOW[q] || SHOW[2.5], (this.n0+i)*4); if (a < 0) a = i; b = i+1; }); if (a >= 0) { this.sc.clearUpdateRanges(); this.sc.addUpdateRange((this.n0+a)*4, (b-a)*4); this.sc.needsUpdate = true; } }
    const want = Math.round(this.n*clamp((g.cars?.want ?? 16)/(R.q.traffic || 16), .12, 1)), A = this.A.array, at = this.at ||= {}, Q = new Map(), far = (this.far+80)**2; let seats = force ? 1e4 : this.full ? 4 : 40, free = 0;
    for (const c of this.cars) {
      const o = c.i*4; if (c.i >= want) { c.l = null; A[o+1] = -2000; continue; } if (c.l && (!c.l.go || !c.l.open?.[c.k])) c.l = null; if (!c.l) { free++; for (let k = force ? 12 : 1; k-- && !c.l && seats-- > 0;) this.seat(c, cam.x, cam.z); if (!c.l) { A[o+1] = -2000; continue; } }
      let l = c.l, v = l.v*.92; if (l.sig >= 0 && c.s > l.len-70 && G.light(l) > 0) { const key = l.id*8+c.k, n = Q.get(key) || 0; Q.set(key, n+1); v = Math.min(v, Math.max(0, (l.len-5-n*(c.bus ? 11 : 6.6)-c.s)*.45)); }
      c.v += clamp(v-c.v, -6*dt, 2.4*dt); c.s += c.v*dt; if (c.s >= l.len) { const N = l.next.filter(n => n.go && n.open?.some(Boolean)); if (!N.length) { c.l = null; A[o+1] = -2000; continue; } c.s -= l.len; const m = N.length > 1 && ROAD[l.cls] >= .8 ? N.filter(n => n.name === l.name) : N; l = c.l = (m.length && this.r() < .75 ? m : N)[Math.floor(this.r()*(m.length && this.r() < .75 ? m.length : N.length))] || N[0]; c.k = Math.min(c.k, l.off.length-1); if (!l.open[c.k]) c.k = l.open.findIndex(Boolean); }
      G.at(l, c.s, l.off[c.k], at); if (dist2(at.x, at.z, cam.x, cam.z) > far) { c.l = null; A[o+1] = -2000; continue; } A[o] = at.x; A[o+1] = at.y+.02; A[o+2] = at.z; A[o+3] = at.yaw;
    }
    this.full = free < want*.25; this.A.needsUpdate = true; this.cq.instanceCount = want; this.bq.instanceCount = night ? want : 0; this.glow.visible = night;
  }
}
