// Light at night: a map of everything that shines on the street (lamps, shop windows), beams and glows of vehicles.
import { THREE, U } from '../render/shared.js';
import { hash } from '../core/util.js';
import { sub } from '../render/multi.js';
import { KINDS } from '../../data/shops.js';
const M2 = 2, SIDE = 256, C = SIDE/M2, REACH = 44, STEP = 64;                 // metres per pixel of the maps, side of a quarter in metres and pixels, radius of the widest lamp
/** how strong a lamp is from its foot to its edge */
const FALL = Float32Array.from({ length:STEP+1 }, (_, i) => { const f = d => Math.pow(1+(d/.36)**2, -1.5); return (f(i/STEP)-f(1))/(1-f(1))*.68; });
/** many lamps close together brighten the street less and less, like the eye sees it */
const EYE = Uint8Array.from({ length:256 }, (_, i) => { const v = i/127.5; return Math.min(255, 255*1.12*v/(v+.74)); });
const LAMP = { white:[23, [196,180,150]], warm:[20, [190,128,66]], small:[12, [150,116,74]], tall:[44, [205,198,180]], stop:[8, [190,190,180]], shop:[8, [150,122,86]], eat:[8, [92,66,39]], shut:[7, [75,60,42]], arc:[6.5, [118,96,66]] };
export class NightLights {
  /** r: radius of loaded houses in metres. Two maps wrap around the whole world (what comes takes the place of what lies far behind): U.uLight, light on the street, and U.uAO, open sky over the street */
  constructor(g, r) { this.g = g; this.maps(r); this.glows(); }
  maps(r) {
    const R = this.g.R.r, N = this.N = Math.ceil((2*r+SIDE+2*96+2*REACH)/SIDE), n = this.px = N*C, tex = (d, f) => { const t = new THREE.DataTexture(d, n, n, f, THREE.UnsignedByteType); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = false; t.needsUpdate = true; R.initTexture(t); t.image = { width:n, height:n, data:null }; return t; };
    this.sum = new Uint16Array(n*n*3); U.uLight.value = this.t = tex(new Uint8Array(n*n*4), THREE.RGBAFormat); U.uAO.value = this.ao = tex(new Uint8Array(n*n).fill(255), THREE.RedFormat); U.uMapR.value.set(0, 0, 1/(N*SIDE), 1/(N*SIDE));
  }
  /** adds a round pool of light (s = 1) or takes it away again (s = -1), number by number */
  pool([x, z, r, c], s) {
    const n = this.px, S = this.sum, X = x/M2, Z = z/M2, q = r/M2, k = STEP/q; for (let j = Math.floor(Z-q); j <= Z+q; j++) { const dz = j+.5-Z, v = ((j%n)+n)%n*n; for (let i = Math.floor(X-q); i <= X+q; i++) { const dx = i+.5-X, d = Math.sqrt(dx*dx+dz*dz)*k; if (d >= STEP) continue; const a = FALL[d|0], o = (v+((i%n)+n)%n)*3; S[o] += s*Math.round(c[0]*a); S[o+1] += s*Math.round(c[1]*a); S[o+2] += s*Math.round(c[2]*a); } }
  }
  /** makes the pixels of a square anew; corners in metres */
  show(x0, z0, x1, z1) {
    const n = this.px, S = this.sum, r = this.g.R.r, gl = r.getContext(), cut = (a, b) => { const L = []; a = Math.floor(a/M2); b = Math.ceil(b/M2); if (b-a >= n) return [[0, n]]; while (a < b) { const s = ((a%n)+n)%n, l = Math.min(b-a, n-s); L.push([s, l]); a += l; } return L; };
    for (const [y, h] of cut(z0, z1)) for (const [x, w] of cut(x0, x1)) { const D = new Uint8Array(w*h*4); for (let j = 0, o = 0; j < h; j++) { let q = ((y+j)*n+x)*3; for (let i = 0; i < w; i++, o += 4, q += 3) { D[o] = EYE[Math.min(255, S[q])]; D[o+1] = EYE[Math.min(255, S[q+1])]; D[o+2] = EYE[Math.min(255, S[q+2])]; D[o+3] = 255; } } sub(r, this.t, x, y, w, h, gl.RGBA, gl.UNSIGNED_BYTE, D); }
  }
  /** what shines on the street in a quarter: lamps out of the pack, shop windows and terraces out of the houses */
  *load(q) {
    const b = q.buf, L = [], put = (k, x, z) => L.push([x, z, ...LAMP[k]]), r = this.g.R.r, gl = r.getContext(), at = v => ((v%this.N)+this.N)%this.N; if (b.ao) sub(r, this.ao, at(q.i)*C, at(-q.j-1)*C, C, C, gl.RED, gl.UNSIGNED_BYTE, b.ao);
    for (const [n, off, m] of q.meta.props || []) if (n === 'lamp' || n === 'lamp2' || n === 'lampH' || n === 'busstop') for (let i = off; i < off+m; i++) { const x = b.pp[i*2]/20, z = -b.pp[i*2+1]/20, yaw = Math.PI/2+b.pa[i*2]/1000; if (n === 'lamp') put(b.pa[i*2+1] >= 2000 || hash(b.pk[i], 3) < .55 ? 'white' : 'warm', x+Math.sin(yaw)*1.5, z+Math.cos(yaw)*1.5); else put(n === 'lamp2' ? 'small' : n === 'lampH' ? 'tall' : 'stop', x, z); }
    for (const s of q.built.shopfronts) { const x = s.x ?? (s.p0 ? (s.p0[0]+s.p1[0])/2 : s[0]), z = s.z ?? (s.p0 ? (s.p0[1]+s.p1[1])/2 : s[1]); if (Number.isFinite(x) && Number.isFinite(z) && hash(Math.round(x*7), Math.round(z*3)) < .75) put('shop', x+(s.nx ?? 0)*2.5, z+(s.nz ?? 0)*2.5); } for (let i = 0, D = q.built.lit || []; i < D.length; i += 2) put('arc', D[i], D[i+1]); for (const u of q.built.units) if (u.u.open) put(KINDS[u.u.kind].dine ? 'eat' : 'shut', u.x+u.nx*2.2, u.z+u.nz*2.2);
    yield; yield* this.sums(q, L, 1); return L;
  }
  *free(q, L) { yield* this.sums(q, L, -1); }
  /** the lamps of a quarter, and the pixels round it, a strip at a time */
  *sums(q, L, s) { let n = 0; for (const l of L) { this.pool(l, s); if (++n%40 === 0) yield; } const z0 = q.z0-REACH, h = (SIDE+2*REACH)/4; for (let i = 0; i < 4; i++) { yield; this.show(q.x0-REACH, z0+i*h, q.x1+REACH, z0+(i+1)*h); } }
  /** a few pools of light here and there: [[x, z, radius, [r, g, b]]] */
  *few(L, s) { for (const l of L || []) { this.pool(l, s); this.show(l[0]-l[2], l[1]-l[2], l[0]+l[2], l[1]+l[2]); yield; } }
  /** extra light for an event; null = back to normal */
  event(L) { for (const [K, s] of [[this.more, -1], [L, 1]]) for (const _ of this.few(K, s)); this.more = L; }
  glows(cap = 420) {
    this.cap = cap; const q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]), 3)); q.setIndex([0,1,2,0,2,3]); this.A = new THREE.InstancedBufferAttribute(new Float32Array(cap*4), 4).setUsage(THREE.DynamicDrawUsage); this.B = new THREE.InstancedBufferAttribute(new Float32Array(cap*4), 4).setUsage(THREE.DynamicDrawUsage); this.C = new THREE.InstancedBufferAttribute(new Float32Array(cap*4), 4).setUsage(THREE.DynamicDrawUsage); q.setAttribute('gA', this.A); q.setAttribute('gB', this.B); q.setAttribute('gC', this.C); q.instanceCount = 0; this.q = q;
    // gA = position, size ; gB = colour, kind (0 glow facing the camera, 1 pool on the road) ; gC = direction, facing power
    const m = new THREE.ShaderMaterial({ transparent:true, depthWrite:false, blending:THREE.AdditiveBlending, polygonOffset:true, polygonOffsetFactor:-6, polygonOffsetUnits:-6, vertexShader:`attribute vec4 gA,gB,gC; varying vec2 p; varying vec3 c; varying float k; void main(){ p=position.xy; k=gB.w; c=gB.rgb; vec3 w=gA.xyz; if(k<.5){ vec3 v=normalize(cameraPosition-w); float f=gC.w>.5?pow(clamp(dot(v,gC.xyz),0.,1.),1.5):1.; c*=f; float d=length(cameraPosition-w); vec4 q=viewMatrix*vec4(w+v*min(.35,d*.05),1.); q.xy+=position.xy*gA.w*(.6+d*.012)*(.45+.55*f); gl_Position=projectionMatrix*q; } else { vec3 f=vec3(gC.x,0.,gC.z),r=vec3(f.z,0.,-f.x); w+=f*(position.y+1.)*gA.w+r*position.x*gA.w*(.30+.26*(position.y+1.)*.5); w.y+=.03; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); } }`, fragmentShader:`varying vec2 p; varying vec3 c; varying float k; void main(){ float a; if(k<.5){ float r=length(p); a=pow(max(0.,1.-r),2.6)+.7*smoothstep(.2,.0,r); } else { float y=p.y*.5+.5; a=smoothstep(0.,.14,y)*pow(1.-y,1.25)*smoothstep(1.,.12,abs(p.x)); a+=.55*exp(-(pow((abs(p.x)-.42)*5.,2.)+pow((y-.26)*7.,2.)))*smoothstep(1.,.7,abs(p.x)); } gl_FragColor=vec4(c*a,1.); }` });
    const o = new THREE.Mesh(q, m); o.frustumCulled = false; o.renderOrder = 28; this.g.R.scene.add(o); this.mesh = o;
  }
  add(x, y, z, s, r, g, b, k = 0, dx = 0, dy = 0, dz = 0, f = 0) { const n = this.n; if (n >= this.cap) return; const i = n*4, A = this.A.array, B = this.B.array, C = this.C.array; A[i] = x; A[i+1] = y; A[i+2] = z; A[i+3] = s; B[i] = r; B[i+1] = g; B[i+2] = b; B[i+3] = k; C[i] = dx; C[i+1] = dy; C[i+2] = dz; C[i+3] = f; this.n++; }
  car(c, near) {
    const m = this.g.look.model(c.type), v = c.v; let fx, fy, fz, ux = 0, uy = 1, uz = 0; if (v) { fx = v.fx; fy = v.fy; fz = v.fz; ux = v.ux; uy = v.uy; uz = v.uz; } else { fx = Math.sin(c.yaw); fy = 0; fz = Math.cos(c.yaw); } const X = c.ix ?? c.x, Y = c.iy ?? c.y, Z = c.iz ?? c.z, rx = uy*fz-uz*fy, ry = uz*fx-ux*fz, rz = ux*fy-uy*fx, P = p => [X+rx*p[0]+ux*p[1]+fx*p[2], Y+ry*p[0]+uy*p[1]+fy*p[2], Z+rz*p[0]+uz*p[1]+fz*p[2]];
    if (c.lights) { for (const h of m.headlights || []) { const p = P(h); this.add(...p, .55, 2.6, 2.4, 2.05, 0, fx, fy, fz, 1); } for (const h of m.taillights || []) { const p = P(h), k = c.brake > 0 && c.brake < 2 ? 1.1 : .38; this.add(...p, .27, 2.0*k, .07*k, .05*k, 0, -fx, -fy, -fz, 1); } if (near && c !== this.g.player.car) this.add(X+fx*m.len*.5, this.g.phys.last ? Y : Y, Z+fz*m.len*.5, 6.2, .34, .31, .25, 1, fx, 0, fz); }
    else if (c.brake > 0 && c.brake < 2) for (const h of m.taillights || []) this.add(...P(h), .3, 1.3, .04, .03, 0, -fx, -fy, -fz, 1);
    if (c.siren) { const t = this.g.time; for (const s of m.sirens || []) { const blue = s[0] > 0, on = blue ? (t*2.2)%1 < .5 && (t*8.8)%1 > .25 : (t*2.2+.5)%1 < .5 && (t*8.8+.5)%1 > .25; if (on) this.add(...P(s), 1.5, blue ? .15 : 3.2, blue ? .5 : .1, blue ? 4.2 : .08); } }
  }
  update() {
    const g = this.g, R = g.R, cam = R.cam.position, night = U.uNight.value; this.n = 0; const C = g.cars, d2 = c => (c.x-cam.x)**2+(c.z-cam.z)**2; if (C) { for (const c of C.active) if (c.lights || c.brake || c.siren) this.car(c, night > .3 && d2(c) < 90*90); for (const c of C.traffic) if (!c.v && c.lights && d2(c) < 380*380) this.car(c, night > .3 && d2(c) < 90*90); for (const c of C.loose) if (!c.v && !c.gone && c.siren && d2(c) < 460*460) this.car(c, false); }
    g.rally?.glow?.(this); g.combat?.guns.glow(this);
    this.q.instanceCount = this.n; if (this.n) for (const a of [this.A, this.B, this.C]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n*4); a.needsUpdate = true; }
    // the player's own beams are a real light
    const pc = g.player?.car, s = R.spot; if (pc?.lights && pc.v) { const v = pc.v, m = g.look.model(pc.type), l = m.len*.5; s.position.set((v.ix ?? v.x)+v.fx*l+v.ux*.75, (v.iy ?? v.y)+v.fy*l+v.uy*.75, (v.iz ?? v.z)+v.fz*l+v.uz*.75); s.target.position.copy(s.position).add(new THREE.Vector3(v.fx*20, v.fy*20-1.7, v.fz*20)); s.target.updateMatrixWorld(); s.intensity = 40+night*120; } else s.intensity = 0;
  }
}
