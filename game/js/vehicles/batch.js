// Draws all vehicles that are not taken apart with one swarm (render/swarm.js): one call for paint, one for glass per pass. Vertices are those of the pack; the levels are
// index lists (tools/vehicles/levels.mjs). Wheels, handlebars and side stands turn in the vertex shader, so a car is one copy with eight texels:
// 0-2 matrix, 3 lights brake blink dirt, 4 second colour siren, 5 first colour steering angle, 6 height of the four wheels, 7 their turn.
import { THREE } from '../render/shared.js';
import { Swarm } from '../render/swarm.js';
import { FITS } from '../../data/liveries.js';
const Q = new THREE.Quaternion(), QL = new THREE.Quaternion(), UP = new THREE.Vector3(0,1,0), Z = new THREE.Vector3(0,0,1), N = new THREE.Vector3(), wheel = n => /^wheel/.test(n), glass = n => /glass/.test(n), fork = n => /^steer/.test(n), FAR = [.09, .16, .33], FB = [.05, .09, .18];   // how wrong the three far levels look (their panes are opaque)
const VS = `uniform highp sampler2D uPT; vec3 swL, swO; mat3 swR; vec4 swC;
mat3 swA(vec3 a,float t){ float s=sin(t), c=cos(t); vec3 k=a*(1.-c); return mat3(k.x*a.x+c,k.x*a.y+s*a.z,k.x*a.z-s*a.y,k.y*a.x-s*a.z,k.y*a.y+c,k.y*a.z+s*a.x,k.z*a.x+s*a.y,k.z*a.y-s*a.x,k.z*a.z+c); }`;
const MAIN = `swC=swT(5); swR=mat3(1.); swO=vec3(0.); if(swP>0){ vec4 a=texelFetch(uPT,ivec2(0,swP),0), b=texelFetch(uPT,ivec2(1,swP),0), c=texelFetch(uPT,ivec2(2,swP),0); int t=int(a.w+.5), j=int(b.w+.5);
 if(t<4){ float r=swT(7)[j]; swR=swA(vec3(1.,0.,0.),t==2?-r:r); if(t==2) swR=mat3(-1.,0.,0.,0.,1.,0.,0.,0.,-1.)*swR; swO=a.xyz; swO.y+=swT(6)[j]; if(c.w>.5){ if(t<3) swR=swA(vec3(0.,1.,0.),swC.w)*swR; else { mat3 f=swA(c.xyz,swC.w); swR=f*swR; swO=f*(swO-b.xyz)+b.xyz; } } }
 else { swR=swA(c.xyz,t==4?swC.w:c.w); swO=b.xyz-swR*b.xyz; } }`;
export class CarBatch {
  /** tol: how many pixels a level may be wrong by; max: metres after which no car is drawn */
  constructor(L, scene, max = 420) {
    this.L = L; this.k = {}; this.tol = 1; const pk = L.pack, parts = [[0,0,0,0, 0,0,0,0, 0,0,0,0]], b = pk?.buf, nv = b ? b.m.length : 0, P = new Int16Array(nv*4), No = new Int8Array(nv*4), I = [], geo = new THREE.BufferGeometry(); this.max = max;
    for (let i = 0; i < nv; i++) { P[i*4] = b.p[i*3]; P[i*4+1] = b.p[i*3+1]; P[i*4+2] = b.p[i*3+2]; P[i*4+3] = b.m[i]; No[i*4] = b.n[i*3]; No[i*4+1] = b.n[i*3+1]; No[i*4+2] = b.n[i*3+2]; }
    const ib = new THREE.InterleavedBuffer(P, 4); geo.setAttribute('position', new THREE.InterleavedBufferAttribute(ib, 3, 0)); geo.setAttribute('aM', new THREE.InterleavedBufferAttribute(ib, 1, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(No, 4, true)); if (b) geo.setAttribute('aU2', new THREE.BufferAttribute(b.uv, 2, true));
    const t = this.table = { value:null }, W = this.sw = new Swarm(new THREE.Group(), 'veh', { tx:8, dyn:192, cap:8192, err:true, at:{ aS:['vec4', 3], aC2:['vec4', 4] }, uniforms:{ uPT:t }, vs:VS, main:MAIN, nrm:'objectNormal=swR*objectNormal;', pos:'transformed*=.001; swL=transformed; transformed=swR*transformed+swO;\n#ifdef USE_COLOR\n vColor=swC.rgb;\n#endif', fix:v => v.replace('vL3=transformed', 'vL3=swL'), scale:(R, cam) => R.H/(2*Math.tan(cam.fov*Math.PI/360))*this.tol }); scene.add(W.group); W.group.name = 'vehicles';
    const paint = W.layer(L.mat, { geo, name:'veh' }), pane = W.layer(L.glass, { geo, name:'veh:glass', order:4 }), run = f => { const s = I.length; f(); return [s, I.length-s]; };
    for (const n in L.types) {
      const T = L.types[n], A = T.meshes, lv = T.lv, bike = T.wheels.length === 2, whole = f => run(() => { for (const q in A) if (f(q)) { const m = A[q]; for (let i = 0; i < m.i; i++) I.push(b.ix[m.i0+i]+m.v0); } }), at = lv.v.flatMap(([v, n]) => Array.from({ length:n }, (_, i) => v+i)), less = ([s, c]) => run(() => { for (let i = s; i < s+c; i++) I.push(at[b.lx[i]]); }), part = (...a) => parts.push(a)-1, skip = q => q === 'lod' || q === 'stand' || A[q].spin && !bike || /rotor/.test(q);
      const full = { hull:whole(q => !wheel(q) && !skip(q) && !glass(q) && !(bike && fork(q))), glass:whole(q => glass(q) && !(bike && fork(q))), fork:bike ? whole(fork) : [0, 0] }, near = lv.near.map(g => { const o = {}; for (const q in g) if (q !== 'err') o[q] = less(g[q]); return o; }); for (const q of T.wheels) full[q.mesh || 'wheel'] ||= whole(e => e === (q.mesh || 'wheel'));
      const st = A.steer, s = bike && st?.pivot, ax = s ? N.set(...st.axis).normalize().toArray() : [0,1,0], pv = s || [0,0,0], sd = A.stand, sdA = sd ? N.set(...sd.axis).normalize().toArray() : null, sdR = sd ? whole(q => q === 'stand') : null, fold = 0, out = sd ? part(0,0,0,5, ...sd.pivot,0, ...sdA,sd.open || 0) : 0, turn = s ? part(0,0,0,4, ...pv,0, ...ax,1) : 0;
      const WH = T.wheels.map((w, i) => [w.mesh || 'wheel', part(w.x, w.y, w.z, bike ? 3 : w.x > .01 ? 1 : 2, ...pv, i, ...ax, bike ? w.parent ? 1 : 0 : w.steer ? 1 : 0), part(w.x, w.y, w.z, bike ? 3 : 1, 0,0,0, i, 0,1,0, 0)]);
      const level = (g, rest) => { const o = [[paint, ...g.hull]]; if (g.glass?.[1]) o.push([pane, ...g.glass, 0, 0]); if (g.fork?.[1]) o.push([paint, ...g.fork, rest ? 0 : turn]); if (sd) o.push([paint, ...sdR, rest ? out : fold]); for (const [q, a, c] of WH) if (g[q]) o.push([paint, ...g[q], rest ? c : a]); return o; }, far = [whole(q => q === 'lod'), ...lv.far.map(([f, c]) => less([f, c]))].map((g, i) => ({ err:(bike ? FB : FAR)[i], cast:true, parts:[[paint, ...g]] })), open = run(() => { const m = A.lod; for (let i = m.i0; i < m.i0+m.i; i += 3) if (b.m[b.ix[i]+m.v0] !== 15) I.push(b.ix[i]+m.v0, b.ix[i+1]+m.v0, b.ix[i+2]+m.v0); }), sh = bike ? near.length-1 : 0, sun = [{ err:lv.near[sh].err, cast:true, parts:level(near[sh], true) }, { err:.035, cast:true, parts:[[paint, ...open]] }, ...far.slice(1).map((l, i) => ({ ...l, err:[.07, .12][i] }))];   // the sun shines through the panes
      // those that stand (two-wheelers by the hundred) get along with half the detail
      // a vehicle with an outfit (c.fit, data/liveries.js) is a kind of its own: the same levels and the extras of the model, those far away in their cheap form
      const X = T.extras || {}, ex = {}, put = q => ex[q] ||= run(() => { const m = X[q]; for (let i = 0; i < m.i; i++) I.push(b.ix[m.i0+i]+m.v0); }), kinds = (L = []) => {
        L = L.filter(q => X[q]); const hei = Math.max(T.hei, ...L.map(q => X[q].aabb[4])), r = Math.hypot(T.len, T.wid, hei)/2+.1, A = rest => L.map(q => [paint, ...put(q), bike && fork(q) && !rest ? turn : 0]), B = L.map(q => [paint, ...put(X[q+'_far'] ? q+'_far' : q)]), add = (l, P) => ({ ...l, parts:[...l.parts, ...P] });
        const make = (rest, K = rest ? .5 : 1) => W.kind(r, hei/2, [{ err:0, cast:true, parts:[...level(full, rest), ...A(rest)] }, ...near.map((g, i) => ({ err:lv.near[i].err*K, cast:true, parts:[...level(g, rest), ...(i ? B : A(rest))] })), ...far.map(l => add({ ...l, err:l.err*K }, B))], max, sun.map((l, i) => add({ ...l, err:l.err*K }, i ? B : A(true)))), q = make(false); return { go:q, rest:bike ? make(true) : q };
      };
      this.k[n] = { m:T, bike, ...kinds(), fit:Object.fromEntries(Object.entries(FITS[n] || {}).map(([k, L]) => [k, kinds(L)])) };
    }
    geo.setIndex(new THREE.BufferAttribute(Uint32Array.from(I), 1)); const p = new Float32Array(parts.length*12); parts.forEach((a, i) => p.set(a, i*12)); const x = t.value = new THREE.DataTexture(p, 3, parts.length, THREE.RGBAFormat, THREE.FloatType); x.needsUpdate = true;
  }
  write(i, k, c, x, y, z, q, rest) {
    const D = this.sw.D, o = i*32, a = q.x, b = q.y, d = q.z, w = q.w, v = c.v, W = c.wheels; D[o] = 1-2*(b*b+d*d); D[o+1] = 2*(a*b-d*w); D[o+2] = 2*(a*d+b*w); D[o+3] = x; D[o+4] = 2*(a*b+d*w); D[o+5] = 1-2*(a*a+d*d); D[o+6] = 2*(b*d-a*w); D[o+7] = y; D[o+8] = 2*(a*d-b*w); D[o+9] = 2*(b*d+a*w); D[o+10] = 1-2*(a*a+b*b); D[o+11] = z;
    D[o+12] = c.lights; D[o+13] = c.brake; D[o+14] = c.blink; D[o+15] = c.dirt; D[o+16] = c.c2[0]; D[o+17] = c.c2[1]; D[o+18] = c.c2[2]; D[o+19] = c.siren+2*(c.lv || 0); D[o+20] = c.c1[0]; D[o+21] = c.c1[1]; D[o+22] = c.c1[2]; D[o+23] = k.bike ? rest ? 0 : v?.steer || 0 : W?.[0]?.delta || 0;
    for (let j = 0; j < 4; j++) { const e = W?.[j]; D[o+24+j] = e ? e.s : 0; D[o+28+j] = e ? e.rot : c.spin || j; }
  }
  /** a vehicle of this frame at x, y, z, turned by q or standing upright with c.yaw */
  add(c, x = c.x, y = c.y, z = c.z, q = c.q) { const k = this.k[c.type]; if (!k) return; const rest = k.bike && (c.v ? !!c.v.parked : !c.ai), K = c.fit && k.fit[c.fit] || k, i = this.sw.next(rest ? K.rest : K.go, x, y, z); if (i >= 0) this.write(i, k, c, x, y, z, q || this.lean(c, k, rest), rest); }
  lean(c, k, rest) { if (c.nx !== undefined) Q.setFromUnitVectors(UP, N.set(c.nx, c.ny, c.nz)).multiply(QL.setFromAxisAngle(UP, c.yaw)); else Q.setFromAxisAngle(UP, c.yaw); if (rest) Q.multiply(QL.setFromAxisAngle(Z, -(k.m.parkLean || 0))); return Q; }
  /** a parked vehicle: written once, and again after it has been moved */
  park(c) { const k = this.k[c.type], W = this.sw; if (!k) return; if (c.si === undefined) c.si = W.add((c.fit && k.fit[c.fit] || k).rest, c.x, c.y, c.z); else W.move(c.si, c.x, c.y, c.z); this.write(c.si, k, c, c.x, c.y, c.z, c.q || this.lean(c, k, k.bike), k.bike); W.touch(c.si); W.ON[c.si] = c.v || c.gone ? 0 : 1; }
  leave(c) { if (c.si !== undefined) this.sw.free(c.si, 1); c.si = undefined; }
  begin() { this.sw.begin(); }
  end() { this.sw.update(); }
}
