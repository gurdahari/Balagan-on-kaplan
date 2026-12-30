// The live picture of whoever speaks, for the big screens of a rally: the same figure in the same moment, filmed by a camera in front of the stage.
import { THREE } from '../render/shared.js';
import { SK, BODY } from '../actors/bodies.js';
const W = 256, H = 336, FS = `precision highp float; precision highp sampler2DArray; uniform sampler2DArray uAv; varying vec2 vBu; varying vec3 vNo; flat varying float vPt,vLy; flat varying vec4 vT,vK;
void main(){ vec4 tx=texture(uAv,vec3(vBu,vLy)); if(tx.a<.35) discard; vec3 n=normalize(vNo); float k=.30+.95*max(dot(n,normalize(vec3(.45,.55,.8))),0.)+.30*max(dot(n,normalize(vec3(-.9,.35,-.1))),0.); gl_FragColor=vec4(tx.rgb*vec3(1.04,1.,.95)*k*1.15,1.); }`;
export class Feed {
  constructor(g) {
    this.g = g; const B = g.bodies; this.t = new THREE.WebGLRenderTarget(W, H, { depthBuffer:true, generateMipmaps:true, minFilter:THREE.LinearMipmapLinearFilter, magFilter:THREE.LinearFilter }); this.t.texture.colorSpace = THREE.SRGBColorSpace; this.A = new Float32Array(20); this.b = new THREE.InstancedInterleavedBuffer(this.A, 20); this.cam = new THREE.PerspectiveCamera(25, W/H, .5, 8);
    this.mat = new THREE.ShaderMaterial({ defines:{ INF:4 }, uniforms:B.un, vertexShader:SK+BODY+'varying vec3 vNo; flat varying float vLy; void main(){ vec3 p=position*.001,n=normal; body(p,n); vBu=aUv.xy; vPt=floor(aUv.z*255.+.5); vT=aT; vK=aK; vLy=mod(aK.z,64.); vNo=n; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }', fragmentShader:FS }); this.sc = new THREE.Scene(); this.k = 0; this.un = { uFeed:{ value:this.t.texture }, uFr:{ value:new THREE.Vector4() } };
  }
  /** a screen shows the picture in the part x, y, w, h of its surface (0..1, from below) */
  patch(m) { m.onBeforeCompile = s => { Object.assign(s.uniforms, this.un); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uFeed; uniform vec4 uFr;').replace('#include <map_fragment>', '#include <map_fragment>\n if(uFr.z>0.){ vec2 q=(vMapUv-uFr.xy)/uFr.zw; if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){ vec4 f=texture2D(uFeed,q); diffuseColor.rgb=mix(diffuseColor.rgb,f.rgb/max(f.a,.01)*1.25,f.a); } }'); }; m.customProgramCacheKey = () => 'ledfeed'; return m; }
  show(on) { const f = this.un.uFr.value; if (on) f.set(.60, .115, .40, .885); else f.z = 0; }
  /** p = whoever speaks; a new picture about twelve times a second */
  update(p, dt) {
    if (!this.un.uFr.value.z || !p || p.gone || !p.av?.slots || (this.k -= dt) > 0) return; this.k = .08; const av = p.av, B = this.g.bodies, lib = B.lib, c = lib.get(p.pose, p.sex) || lib.get('idle_neutral_1', p.sex), r = B.R.r, A = this.A; if (this.av !== av) { this.av = av; if (this.o) { this.sc.remove(this.o); for (const k of ['aP','aQ','aR','aK','aT']) this.o.geometry.deleteAttribute(k); } const src = av.slots[1].src, G = new THREE.InstancedBufferGeometry(); G.index = src.index; for (const k in src.attributes) G.setAttribute(k, src.attributes[k]); ['aP','aQ','aR','aK','aT'].forEach((k, i) => G.setAttribute(k, new THREE.InterleavedBufferAttribute(this.b, 4, i*4))); G.instanceCount = 1; this.o = new THREE.Mesh(G, this.mat); this.o.frustumCulled = false; this.sc.add(this.o); }
    let f = (p.t || 0)*c.fps; const n = c.frames-1; f = c.loop ? f%n : Math.min(f, n-.001); const i = f|0; A.fill(0); A[3] = 1; A[7] = 1; A[8] = c.start+i; A[9] = c.start+i+1; A[10] = f-i; A[13] = 1; A[14] = av.i; A[15] = av.lum; this.b.needsUpdate = true; const y = p.sex === 'f' ? 1.45 : 1.55; this.cam.position.set(.55, y+.06, 2.35); this.cam.lookAt(.02, y-.13, 0);
    const old = r.getRenderTarget(), ac = r.autoClear, cc = this.cc ||= new THREE.Color(), ca = r.getClearAlpha(), sh = r.shadowMap.enabled; r.getClearColor(cc); r.autoClear = true; r.shadowMap.enabled = false; r.setClearColor(0x000000, 0); r.setRenderTarget(this.t); r.render(this.sc, this.cam); r.setRenderTarget(old); r.autoClear = ac; r.setClearColor(cc, ca); r.shadowMap.enabled = sh;
  }
}
