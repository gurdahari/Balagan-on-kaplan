// Facades up close: when the camera comes near a building this module hangs the real three-dimensional parts of the kit
// (assets/landmarks/facade_kit.pack.json) on it: balconies, sills, awnings, bars, coolers, pipes, cables, laundry, plants, entrances,
// shop fronts, roof plant. Every part follows the layout that buildings.js composed, so it sits exactly on the painted window or door.
// The parts of one building are baked into one mesh per level (far: LOD 1, near: LOD 0) = one draw call per building in view, cut into pieces: only
// those that the camera can see are drawn, and into the near sun map those on sunny sides (the wider maps take the light version). Baking is spread over frames (budget in ms).
import { THREE, Q, std } from '../render/shared.js';
import { hash, rng, clamp, loadPack, loadJSON } from '../core/util.js';
import { Buildings, LAMP, LAMPS } from './buildings.js';
import { Signs, look } from './signs.js';
import { sight, piece, lies } from '../render/multi.js';
import { isPlace, part } from './places.js';
const on = Buildings.on, S9 = 10, NONE = { empty:true }, NOPE = 0xffffffff;
const SHADE = /^(bal_|awning|ac_|laundry|door_|heater|scaffold|pergola|water|roof_|plants|shop_|bins|gas_|electric|bougain|fin_|stair|satdish|pv_|chimney|brise|garage|shutter_wood_open|flowerbox|cornice|ledge|antenna|pipe_drain|louver)/;   // parts that cast shadows
const SMALL = /^(intercom|number_plate|camera_dome|wall_lamp|cable_box|mailboxes|meter_box|cable_run|win_sill|bike_hung|balcony_set|letterbox|pipe_gas)/;   // left out of the far level
/** the mesh of one house: b = boxes of the pieces, f = first index and number for solid parts, clear panes and shadow, side = number in D.G */
class House {
  constructor(D, np, w) { this.D = D; this.np = np; this.w = w; this.d = 0; this.b = new Float32Array(np*6); for (let i = 0; i < np*6; i++) this.b[i] = i%6 < 3 ? 1e9 : -1e9; this.f = new Uint32Array(np*6); this.side = new Uint16Array(np); }
  pick(k, cam) {
    const { D, np, b, f, side } = this, G = D.G; let n = 0; if (k > 1) return 0;
    if (k === 1) { const e = cam.matrixWorld.elements; for (let i = 0; i < np; i++) { const g = G[side[i]]; if (f[i*6+5] && (g.roof || g.bent || e[8]*g.nx+e[10]*g.nz > -.12) && lies(cam, b, i*6)) n = piece(f[i*6+4], f[i*6+5], n); } return n; }
    if (!k) sight.look(cam); const { x, y, z } = sight, see = this.see ||= new Uint8Array(np); for (let i = 0; i < np; i++) { const g = G[side[i]]; if (see[i] = k || (g.roof ? y > g.top-3 || this.d > (g.top-y)*2 : g.bent || (x-g.x)*g.nx+(z-g.z)*g.nz > -1.7) && sight.box(b, i*6) ? 1 : 0) if (f[i*6+1]) n = piece(f[i*6], f[i*6+1], n); } for (let i = 0; i < np; i++) if (see[i] && f[i*6+3]) n = piece(f[i*6+2], f[i*6+3], n); return n;
  }
}
export class Facades {
  static async load() { const [kit, open] = await Promise.all([loadPack('assets/landmarks/facade_kit.pack.json').catch(() => null), loadJSON('assets/tex/facade_open.json').catch(() => null), Buildings.load()]); return { dna:open, kit }; }
  constructor(game, dna, kit) {
    this.game = game; this.b = game.buildings; this.q = game.R.q; this.group = new THREE.Group(); this.group.name = 'facades'; game.R.scene.add(this.group); this.open = []; for (const t of dna?.tiles || []) this.open[t.i] = t; this.E = new Map(); this.near = []; this.jobs = []; this.last = null; this.stats = { near:0, jobs:0 }; if (!kit || !dna) return;
    const k = this.q.detail, o = this.q.facades || {}; this.R1 = o.far ?? 26+84*k; this.R0 = o.near ?? (k < .7 ? 11 : 7+23*k); this.cap = o.max ?? 24+Math.round(56*k); this.budget = o.ms ?? 1.6;   // metres of the far and the near level, buildings at once, milliseconds per frame
    this.prepare(kit); this.material(); this.plates();
  }
  prepare(kit) { const M = this.M = kit.meta.modules, b = kit.buf; this.K = { p:b.p, n:b.n, c:b.c, l:b.l, t:b.t, a:b.a, ix:b.ix }; this.names = Object.keys(M);
    // stairwells: 207 = thin bar that melts into the pane where it gets narrower than a pixel, 208 = their pane, which mirrors more sky; pierced screens: 41 = bar, 209 = dark behind it, both become one grey
    for (const L of M.stair_glass?.lods || []) for (let i = L.v0; i < L.v0+L.v; i++) b.l[i] = b.l[i] === 201 ? 207 : b.l[i] === 204 ? 208 : b.l[i];
    { const L = M.brise_soleil?.lods.at(-1); if (L && L.v < 200) for (let i = L.v0; i < L.v0+L.v; i++) { if (b.l[i] === 200) b.p[i*3+2] = 128; b.l[i] = b.l[i] === 200 ? 209 : b.l[i] === 9 && b.c[i*4] < 250 ? 41 : b.l[i]; } }
    this.id = new Map(this.names.map((s, i) => [s, i])); this.lv = []; for (const n of this.names) { const e = M[n], cast = SHADE.test(n), small = SMALL.test(n); for (const j of [0, 1]) { const L = e.lods[Math.min(j, e.lods.length-1)], g = /^win_frame/.test(n) ? L.g ?? L.i : L.i; this.lv.push({ v0:L.v0, v:L.v, i0:L.i0, i:g, g:Math.min(g, L.g ?? L.i), clear:!!e.clear && (L.g ?? L.i) < L.i, cast, small }); } } }
  /** a front made from a recipe (places.js) becomes a part like the others, with arrays of its own: each level is made when a house needs it, one per step */
  extra(name) { let i = this.id.get(name); if (i === undefined) { i = this.names.length; this.names.push(name); this.id.set(name, i); this.lv.push({ own:name }, { own:name }); } return i; }
  *need(D, lod) {
    const O = this.own ||= []; for (const g of D.G) for (let k = 0; k < g.n; k++) for (let i = g.a[k*S9]*2+lod, e = g.a[k*S9]*2+2; i < e; i++) { const L = this.lv[i]; if (!L.own || L.K) continue; this.lv[i] = { own:L.own, ...part(L.own, i&1) }; O.push(i); yield; }
    if (O.length < 400) return; const used = new Set(); for (const e of [...this.E.values(), { D }]) for (const g of e.D?.G || []) for (let k = 0; k < g.n; k++) used.add(g.a[k*S9]); this.own = O.filter(i => used.has(i >> 1) || (this.lv[i] = { own:this.lv[i].own }, false));   // those of streets we left give their memory back
  }
  material() {
    const T = this.b.tex, m = new Float32Array(32); T.info.forEach(k => m[k.i] = 1/k.metres); this.b.share();
    // one material for solid parts and glass: colours are premultiplied, solid = alpha 1. Drawn after everything opaque and the sky (renderOrder), so one can look through the panes
    this.mat = std({ vertexColors:true, blending:THREE.CustomBlending, blendSrc:THREE.OneFactor, blendDst:THREE.OneMinusSrcAlphaFactor }, { key:'kit5' + (Q.normals ? 1 : 0), tint:false, ao:'vColor.a', uniforms:{ mC:{value:T.c}, mN:{value:T.n}, mS:{value:m}, uNs:{value:this.b.ns}, uEve:this.b.uEve },
      vs:`attribute vec4 aK; flat varying int vL; flat varying vec3 vM; varying vec3 vWn,vW;`, vmain:`vWn=normal; vW=transformed; vL=int(aK.x+.5); vM=aK.yzw*vec3(1./255.,1./255.,1.);`,
      fs:LAMP + LAMPS + `uniform mediump sampler2DArray mC,mN; uniform float mS[32]; uniform sampler2D uNs; flat varying int vL; flat varying vec3 vM; varying vec3 vWn,vW; vec4 gNm; vec3 gT,gB,kL; int kF,kN; float kB,gBar,kM; bool gPane; int tL; vec3 gHall;
        // the street in the glass: houses opposite with their windows, trees before them, sky above
        vec3 streetIn(vec3 r){ float e=asin(clamp(r.y,-1.,1.)),az=atan(r.z,r.x)*5.1,i=floor(az*2.),s=smoothstep(.015,-.015,e-.30-.20*hash12(vec2(i,5.))),win=step(.45,fract(az*9.))*step(.45,fract(e*17.)),day=1.-uNight*.93;
         vec3 w=uFogCol*(.40+.32*hash12(vec2(i,2.)))*vec3(1.,.95,.88)*mix(1.,.30,win); float tr=smoothstep(.02,-.02,e-.08-.18*vnoise(vec2(az*3.,1.)))*step(.35,hash12(vec2(floor(az*1.3),8.))); w=mix(w,uFogCol*vec3(.15,.19,.09),tr);
         vec3 c=mix(mix(uFogCol*1.05,uFogCol*vec3(.45,.63,.95),clamp(e*.9,0.,1.)),w,s)*day; c=mix(c,uFogCol*.32*day,smoothstep(0.,-.06,e)); return c+uNight*s*(1.-tr)*win*step(.62,hash12(floor(vec2(az*9.,e*17.))))*step(0.,e)*vec3(.26,.18,.10); }
        // a shop further away than the rooms that stand there for real: walls, floor, ceiling and what belongs to the trade (places.js SEEN), p in the room, metres
        vec3 hallOf(vec3 p,int k,float hw){ int t=k%10; float r=fract(float(k)*.0381+float(t)*.617); vec3 wall=t==1?vec3(.13,.085,.06):t==0?mix(vec3(.50,.42,.33),vec3(.36,.32,.29),r):t==9?vec3(.33,.32,.30):vec3(.60,.59,.56),c;
         if(p.y<.02){ c=(t<2||t==7?mix(vec3(.24,.15,.09),vec3(.20,.19,.18),step(.5,r)):vec3(.38,.36,.33))*(.82+.18*hash12(floor(p.xz/.6))); if(t<2||t==4){ vec2 q=(fract(p.xz/vec2(1.7,1.5)+r)-.5)*vec2(1.7,1.5); c*=mix(.30,1.,smoothstep(.20,.42,length(q))); } }
         else if(p.y>3.38){ c=t==1?vec3(.07):vec3(.50); vec2 g=abs(fract(p.xz/vec2(2.1,1.5)+r)-.5)*vec2(2.1,1.5); c+=t<2?smoothstep(.16,.10,length(g))*vec3(3.4,2.5,1.5):smoothstep(.60,.56,g.x)*smoothstep(.12,.08,g.y)*vec3(2.4); }
         else { bool bk=p.z>4.38; float a=bk?p.x+20.:p.z+30.*sign(p.x)+60.,h=p.y; c=wall;
          if((t==3||t==9||t==1&&bk)&&h<2.3&&h>.30){ float y=(h-.3)/.36,w=t==1?.085:.10+.14*hash12(vec2(floor(y),float(k))),q=hash12(vec2(floor(a/w)+floor(y)*17.,float(k)+3.)); vec3 g=t==1?mix(vec3(.08,.13,.05),vec3(.30,.16,.05),q):mix(vec3(.42),.42+.42*cos(6.2832*(q*3.+vec3(0.,.33,.67))),.6)*(.30+.70*fract(q*13.)); y=fract(y); g=y<.07?vec3(.45):y>.62+.3*q?wall*.25:g*(.55+.45*y); c=mix(g,t==1?vec3(.12,.09,.05):vec3(.25,.22,.19),kM); }
          else if(t==2&&h<1.7){ float q=hash12(vec2(floor(a/.075),float(k))); c=h<.72?wall*.35:mix(mix(vec3(.05,.055,.07),vec3(.52,.49,.44),step(.45,q)),.35+.3*cos(6.2832*(q*5.+vec3(0.,.33,.67))),step(.82,q)); c=mix(c,vec3(.22,.21,.20),kM); }
          else if(t==5||t==6||t==7||t==0&&h>1.25){ float n=t==7?2.4:1.5; vec2 g=vec2(abs(fract(a/n+r)-.5)*n,abs(h-1.5)); float q=hash12(vec2(floor(a/n+r),float(k))),in1=step(g.x,n*.32)*step(g.y,.52); c=mix(c,t==6||t==0?.12+.38*(.5+.5*cos(6.2832*(q*3.+vec3(0.,.3,.6)))):vec3(.52,.56,.58),in1); }
          else if(t==8&&h<1.75){ vec2 g=vec2(fract(a/.72)-.5,fract(h/.86)-.5)*vec2(.72,.86); float d=length(g); c=d<.17?vec3(.05,.06,.07):d<.23?vec3(.36):vec3(.66); }
          if((t==0||t==1||t==4)&&bk&&h<1.05) c=t==4?vec3(.30,.27,.24):mix(vec3(.22,.13,.07),vec3(.12,.12,.12),r); }
         if(p.y>.02) c*=.55+.45*smoothstep(0.,.8,p.y); if(p.y<3.38) c*=.72+.28*smoothstep(0.,.6,3.4-p.y); if(abs(p.x)<hw-.02) c*=.70+.30*smoothstep(0.,.7,hw-abs(p.x)); if(p.z<4.38) c*=.70+.30*smoothstep(0.,.7,4.4-p.z); return c*vec3(1.,.955,.88); }`,
      map:`kF=int(vM.z+.5); kN=kF>>4; kB=0.; kL=vec3(1.); gPane=vL==204||vL==208; { float px=length(fwidth(vW))*.7; gBar=vL==207?smoothstep(.012,.036,px):0.; tL=vL==41?9:vL>63&&vL<96?vL-64:vL; kM=smoothstep(.02,.075,px); } if(uNight>.01&&kN>0&&(gPane||vL==206||vL==217||vL==207||(kF&2)!=0)){ float a=floor(vM.y*255.+.5); kB=lampOf(kN,a,a,fract(a*.171),fract(a*.313),fract(a*.217),kL)*uNight; }
       { vec3 N0=normalize(vWn); float up=abs(N0.y); if(up>.97){ gT=vec3(1.,0.,0.); gB=vec3(0.,0.,-1.); } else { gT=normalize(vec3(N0.z,0.,-N0.x)); gB=cross(N0,gT); } vec2 q=vec2(dot(vW,gT),dot(vW,gB)); vec3 col=vColor.rgb*1.301; gNm=vec4(.5,.5,.75,0.); float we=vM.x; gHall=vec3(0.);
        if(vL==217){ vec2 cs=normalize(vM.xy*2.-1.004); vec3 w=vW-cameraPosition,o=vec3(vColor.r*25.5-12.75,vColor.g*5.1,vColor.b*5.1),d=vec3(w.x*cs.x-w.z*cs.y,w.y,-(w.x*cs.y+w.z*cs.x)); d+=vec3(equal(d,vec3(0.)))*1e-5; int k=int(vColor.a*255.+.5); float hw=k>191?13.:k>127?7.4:k>63?5.2:3.6;
         vec3 iv=1./d,m=max((vec3(-hw,0.,0.)-o)*iv,(vec3(hw,3.4,4.4)-o)*iv),e=o+d*max(min(m.x,min(m.y,m.z)),0.); gHall=hallOf(e,k&63,hw); col=vec3(0.); gNm.b=1.; }
        else if(tL<32){ vec3 tc=vec3(q*mS[tL],float(tL)); vec4 c=texture(mC,tc); gNm=texture(mN,tc); vec4 n1=texture(uNs,q*.057+vM.y),n2=texture(uNs,vec2(q.x*.21+vM.y,q.y*.07)); if(tL==9||tL==10){ float lu=dot(c.rgb,vec3(.3334)); c.rgb=vec3(.81,.80,.78)*(1.+(lu-.75)*.3); c.rgb*=1.+(n1.r-.5)*(.06+.24*we); if(up<.6) c.rgb=mix(c.rgb,c.rgb*vec3(.60,.575,.54),smoothstep(.46,.86,n2.b)*we*.5); else if(N0.y>.6) c.rgb*=1.-.34*we*smoothstep(.35,.8,n1.g); } else c.rgb*=.88+.24*n1.r; if(vL>63) c.rgb/=max(textureLod(mC,tc,12.).rgb,vec3(.01)); col*=c.rgb; }
        else if(vL>209){ vec2 z=vL==210?vec2(.10):vL==211?vec2(.20,.10):vL==212?vec2(.026):vL==213?vec2(.12,40.):vL==214?vec2(40.,.12):vL==215?vec2(.60,.60):vec2(.05,40.),k=q/z; if(vL==211) k.x+=.5*mod(floor(k.y),2.); vec2 e=(.5-abs(fract(k)-.5))*z; float s=min(z.x,z.y),px=length(fwidth(q)),j=(1.-smoothstep(s*.012+.0012,s*.012+.0012+max(px,s*.02),min(e.x,e.y)))*(1.-smoothstep(.12,.45,px/s)),h=fract(sin(dot(floor(k),vec2(12.9898,78.233)))*43758.5453),lu=dot(col,vec3(.3334)); if(vL==216) col*=mix(.72+.42*sin(fract(k.x)*3.1416),1.,smoothstep(.2,.6,px/s)); else { col*=mix(1.,vL==213||vL==214?.80+.36*h:.93+.14*h,1.-smoothstep(.3,1.2,px/s)); col=mix(col,vL==213||vL==214?col*.35:lu>.22?col*.55:col+.10,j); } gNm.b=vL<213||vL==215?.24:vL==216?.40:.62; vec4 n=texture(uNs,q*.9+vM.y); col*=1.-(.05+.16*we)*smoothstep(.4,.85,n.g); }
        else { gNm.b=vL==201||vL==207?.42:vL==202?.38:vL==203?.16:gPane?.05:vL==205?.45:.82; if(!gPane){ vec4 n=texture(uNs,q*.9+vM.y); col*=1.-(.08+.22*we)*smoothstep(.4,.85,n.g)*(vL==203?.5:1.); } }
        if(vL==41) col*=mix(1.,.36,kM); else if(vL==209) col=mix(col,vec3(.22,.213,.20),kM);
        diffuseColor=vec4(col,1.); }`,
      rough:`roughnessFactor=clamp(gNm.b,.05,1.); metalnessFactor=vL==203?.8:0.;`, normal:Q.normals ? `{ vec3 tn=vec3(gNm.rg*2.-1.,1.); tn.xy*=1.1*(1.-smoothstep(12.,45.,length(vViewPosition))); vec3 wn=normalize(vWn)*(gl_FrontFacing?1.:-1.); normal=normalize((viewMatrix*vec4(normalize(gT*tn.x+gB*tn.y+wn),0.)).xyz); }` : '',
      // aK.w = 1 clear pane | 2 lit from below (lamp of the balcony underneath) | light state << 4, see buildings.js; aK.z then holds the seed of the flat
      emissive:`if(vL==217) totalEmissiveRadiance+=gHall*mix(.46,kN>12&&kN<15?(kB>.3?1.05:.06):1.05,uNight); else if(vL==206) totalEmissiveRadiance+=vColor.rgb*1.301*(uNight*(kN>12&&kN<15?(kB>.3?.42:.045):.42)+.03); if(uNight>.01){ if(vL==205){ if(kN!=14) totalEmissiveRadiance+=vec3(1.,.80,.55)*uNight*1.7; } else if(gPane&&(kF&1)==0) totalEmissiveRadiance+=kL*kB*.46; else if((kF&2)!=0&&normalize(vWn).y<-.6) totalEmissiveRadiance+=diffuseColor.rgb*vColor.a*kL*kB*.62; }`,
      final:`if(gPane||gBar>0.){ vec3 V=normalize(vViewPosition),rv=reflect(-V,normal)*mat3(viewMatrix); float fr=pow(1.-clamp(abs(dot(normal,V)),0.,1.),5.); vec3 env=streetIn(rv); vec3 sun=reflectedLight.directSpecular; if(vL>206) outgoingLight=mix(outgoingLight,vec3(.0035,.0042,.0046)*uFogCol+env*(.15+.80*fr)+sun+kL*kB*.46,gPane?1.:gBar); else if((kF&1)!=0){ float R=min(1.,1.6*(.05+.95*fr)); outgoingLight=env*R+sun+diffuseColor.rgb*uFogCol*.02; diffuseColor.a=max(R,.10); } else outgoingLight=diffuseColor.rgb*uFogCol*.10+env*(.06+.85*fr)+sun+kL*kB*.46; }` });
    this.dep = new THREE.MeshDepthMaterial(); this.dep.side = THREE.DoubleSide;
  }
  /** blue enamel plates with street name and house number: one texture, painted when a house comes near */
  plates() {
    const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 768; this.cx = cv.getContext('2d'); this.pTex = new THREE.CanvasTexture(cv); this.pTex.colorSpace = THREE.SRGBColorSpace; this.pTex.anisotropy = 4; this.slots = new Map(); this.pN = 0; const N = this.pMax = 64, a = this.pArr = new Float32Array(N*8), g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.setIndex(q.index); g.setAttribute('position', q.attributes.position); g.setAttribute('normal', q.attributes.normal); g.setAttribute('uv', q.attributes.uv); const b = this.pBuf = new THREE.InstancedInterleavedBuffer(a, 8, 1); g.setAttribute('iA', new THREE.InterleavedBufferAttribute(b, 4, 0)); g.setAttribute('iB', new THREE.InterleavedBufferAttribute(b, 4, 4)); g.instanceCount = 0;
    const m = std({ roughness:.28 }, { key:'plates', uniforms:{ tP:{value:this.pTex} }, vs:'attribute vec4 iA,iB; varying vec2 vP;', vnormal:'{ float s=sin(iA.w),c=cos(iA.w); objectNormal=vec3(s,0.,c); }', vmain:'{ float s=sin(iA.w),c=cos(iA.w); vec3 p=vec3(position.xy*iB.xy,0.); transformed=vec3(p.x*c,p.y,-p.x*s)+iA.xyz; vP=vec2((mod(iB.z,8.)+uv.x)/8.,1.-(floor(iB.z/8.)+1.-uv.y)/8.); }', fs:'uniform sampler2D tP; varying vec2 vP;', map:'diffuseColor.rgb*=texture2D(tP,vP).rgb;', emissive:'totalEmissiveRadiance+=diffuseColor.rgb*uNight*.10;' });
    const o = this.pMesh = new THREE.Mesh(g, m); o.frustumCulled = false; o.receiveShadow = true; o.name = 'plates'; o.visible = false; this.group.add(o);
  }
  plate(B) {
    const a = B.adr[0]; if (!a || B.home) return -1; const k = a.s*1000+a.no; if (this.slots.has(k)) return this.slots.get(k); const i = this.pN++%this.pMax; for (const [q, v] of this.slots) if (v === i) this.slots.delete(q); this.slots.set(k, i); const c = this.cx, X = (i%8)*128, Y = Math.floor(i/8)*96, he = (this.b.streets[a.s]?.[0] || '').replace(/^(שדרות|שד'|רחוב)\s+/, ''), en = this.b.streets[a.s]?.[1] || '';
    c.fillStyle = '#14397c'; c.fillRect(X, Y, 128, 96); c.strokeStyle = '#e9edf2'; c.lineWidth = 2.5; c.strokeRect(X+4, Y+4, 120, 88); c.fillStyle = '#f4f6f8'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '700 44px Arial, Heebo'; c.fillText(String(a.no), X+64, Y+31); c.font = '600 17px Arial, Heebo'; c.fillText(he, X+64, Y+64, 112); c.font = '500 11px Arial, Heebo'; c.fillText(en.toUpperCase(), X+64, Y+81, 112); this.pTex.needsUpdate = true; return i;
  }
  // -------------------------------------------------------------------------------------------- one building
  /** decides which part hangs where: { B, G:[{ nx, nz, x, z, bent, roof?, a:[id,x,y,z,yaw,sx,sy,sz,colour,light ...], n }], plate }. G follows the outline, so the visible sides are neighbours in the list */
  *dress(B) {
    const b = this.b, P = b.design(B), X = this.open, G = [], Y0 = B.y0, old = B.wear > .4, clean = B.reno || B.wear < .2, era = P.era, tall = B.f >= 14, pack = c => { const f = v => clamp(Math.round(v*196), 0, 255); return f(c[0])+f(c[1])*256+f(c[2])*65536; }, D = { B, G, plate:null };
    const main = pack(B.col), white = pack([1.04,1.03,1]), wc = P.white ? white : main, front = P.pal2 && B.fam !== 'S' ? pack(B.col2) : wc, lob = b.lobbyOf(B, P), door = P.door; let g = null, gasDone = false;
    const group = f => { g = G.find(q => q.f === f); if (!g) { const m = on(f, f.L/2); G.push(g = { f, nx:f.nx, nz:f.nz, x:m[0], z:m[1], bent:f.bent, a:[] }); } return g; };
    const put = (name, x, y, z, yaw, sx, sy, sz, c = 0, st = 0) => { const id = name.startsWith('shop_') && isPlace(name) ? this.extra(name) : this.id.get(name); if (id !== undefined) g.a.push(id, x, y+Y0, z, yaw, sx, sy, sz, c, st); };
    const cooler = r => { const w = clean ? 0 : B.wear*.55; return r < w ? 'ac_split_c' : r < w+(1-w)*.55 ? 'ac_split_a' : 'ac_split_b'; };   // the older the house, the more rusty ones
    /** light state of a bay for its parts: state | seed << 4 | 4096 when the light comes from below */
    const lamp = (f, k, c) => { const o = (k*f.cols+c)*4; return f.cells[o+3]>>4 | f.cells[o+2] << 4; };
    /** part on the wall of face f at t metres from its left end, y above the door, `out` in front of the wall */
    const wall = (f, name, t, y, sx = 1, sy = 1, sz = 1, c = 0, out = 0, st = 0) => { const p = on(f, t, out); put(name, p[0], y, p[1], Math.atan2(p[2], p[3]), sx, sy, sz, c, st); };
    for (const f of P.F) {
      if (f.ri > 0 && (f.L < 6 || !f.cols)) continue; group(f); const n = f.cols, W = f.W, us = W/3.2, q = rng(B.id*911+f.k*131+3), C = f.cells, street = f.role === 2, yard = !street, busy = B.shops && street, pil = !!lob && f.ri === 0, over = t => pil || !!f.over && f.over.some(o => t > o[0]-.15 && t < o[1]+.15);   // over: nothing of the wall reaches the ground here
      if (n) for (let k = 0, R = f.arc ? 1 : P.R; k < R; k++) for (let c = 0; c < n; c++) {
        if (!k && (pil || f.no?.[c])) continue; const o = (k*n+c)*4, tile = C[o]&63, mir = C[o]&64, bal = C[o]&128, y = k ? B.gf+(k-1)*B.fh : 0, vs = (k ? B.fh : Math.min(B.gf, 3.2))/3.2, h = hash(B.id*31+k*97+c*7, f.k*13+1), h2 = hash(B.id*17+k*61+c*11, f.k*7+5), h3 = hash(B.id*23+k*41+c*5, f.k*3+2), mid = (c+.5)*W, w = X[tile]?.open[0]?.r;
        if (w && !bal && B.house && (tile && tile < 4 || tile > 8 && tile < 13)) {
          const x0 = (mir ? 3.2-w[2] : w[0])*us, x1 = (mir ? 3.2-w[0] : w[2])*us, wy = y+w[1]*vs, ww = x1-x0, wh = (w[3]-w[1])*vs, cx = c*W+(x0+x1)/2, s = ww < .95 ? 'n' : ww < 1.45 ? 's' : 'm', ow = { n:.6, s:1.2, m:1.6 }[s], sx = ww/ow, sy = wh/1.2;
          wall(f, 'win_sill_'+s, cx, wy-.01, sx, 1, 1.25);
          const barred = k === 0 ? h < (clean ? .45 : .8) : k === 1 && yard ? h < .22 : false; if (barred) wall(f, (B.seed%2 ? 'bars_a_' : 'bars_b_')+s, cx, wy, sx, sy, 1);
          else if (k && !clean && !B.pres && h < (street ? .07 : .10)) wall(f, (h2 < .55 ? 'awning_fold_' : 'awning_plastic_')+s, cx, wy, sx, sy, 1, pack([[.93,.92,.88],[.90,.86,.74],[.34,.42,.36],[.62,.30,.24],[.42,.50,.60]][Math.floor(h3*5)]));
          else if (k && h2 < (street ? .06 : .03) && s !== 'n' && tile !== 11) wall(f, 'flowerbox_'+s, cx, wy, sx, 1, 1);
          // coolers beside or below the window, never on the front of a preserved house
          const pAC = B.army ? .10 : B.pres && street ? 0 : clean ? (street ? 0 : .10) : street ? .10 : f.role === 3 ? .20 : .30; if (tile === 2 || tile === 10) { const a = X[tile].out.find(v => v.k === 'box' && v.d > .3)?.r; if (a) wall(f, cooler(h2), (c+(mir ? 3.2-(a[0]+a[2])/2 : (a[0]+a[2])/2)/3.2)*W, y+a[1]*vs-.02, 1.16, 1.12, .98); }
          else if (k && h3 < pAC) { const free = mir ? x0 : W-x1, side = mir ? c*W+x0-.52 : c*W+x1+.52; if (free > .98 && h2 < .55) wall(f, cooler(h), side, wy+.1); else if (w[1] > .9) wall(f, h2 > .9 ? 'ac_window' : cooler(h), cx+(h-.5)*.4, wy-.88); }
          if (k && yard && !clean && !B.army && tile !== 10 && h > .80 && h < .80+.16*B.wear) wall(f, h2 < .5 ? 'laundry_a' : 'laundry_b', cx, wy-1.0, Math.min(1.25, ww/1.7), 1, 1);
        } else if (w && !bal && (tile === 36 || tile === 37)) { const x0 = w[0]*us, x1 = w[2]*us; wall(f, (tile === 36 ? 'shutter_wood_open_' : 'shutter_wood_closed_')+'s', mir ? (c+1)*W-(x0+x1)/2 : c*W+(x0+x1)/2, y+w[1]*vs, (x1-x0)/1.2, (w[3]-w[1])*vs/1.2, 1, pack(B.seed%3 === 0 ? [.42,.50,.40] : B.seed%3 === 1 ? [.10,.26,.17] : [.30,.42,.50])); }
        else if (tile === 6 && k && B.fam === 'A') wall(f, 'stair_glass', mid, y, Math.min(1.15, us), B.fh/3.2, 1, main, 0, 7 | B.seed << 4);
        else if (tile === 14 && k) wall(f, 'brise_soleil', mid, y, us*1.06, B.fh/3.2, 1, wc, 0, 7 | B.seed << 4);
        else if (tile === 7 || tile === 15) { if (k && yard && h < .12 && !clean) wall(f, 'ac_split_b', c*W+(mir ? W-.62*us : .62*us), y+.5); }
        else if (tile === 22 && k && !tall) { wall(f, 'ledge_window', mid, y+.86*vs, us, 1, .8); } else if (tile === 23 && k && !tall) wall(f, 'fin_vertical', c*W, y, 1, B.fh/3.2, 1);
        else if (tile === 26 && k) X[26].out.filter(v => v.k === 'box').forEach((v, i) => { if (!(C[o+1] & (v.r[1] > 1 ? 1 : 2))) wall(f, cooler(hash(B.id+k*7+c*13, i+57)), (c+(mir ? 3.2-(v.r[0]+v.r[2])/2 : (v.r[0]+v.r[2])/2)/3.2)*W+(h-.5)*.05, y+v.r[1]*vs-.02, .98, 1, .95); });
        if (!k && tile === 52) wall(f, 'electric_cabinet', c*W+.62*us, 0);
      }
      if (f.arc) { yield; continue; }
      if (n && (B.house || B.era === 'office')) { // runs over the full height
        const lift = t => over(t) ? B.gf-(f.over ? .5 : 0) : 0, run = (name, t, from = lift(t), to = B.h-B.par) => { const z = to-from, m = Math.max(1, Math.round(z/3.2)), s = z/m/3.2; for (let i = 0; i < m; i++) wall(f, name, t, from+i*z/m, 1, s, 1); }, edge = f.L > 4.5, covered = t => { const c = f.T[clamp(Math.floor(t/W), 0, n-1)]; return c === 'b' || c === 's'; };
        if (edge && (yard || !clean && q() < .55)) { const t = q() < .5 ? .28 : f.L-.38; if (!covered(t)) run('pipe_drain', t); if (yard && f.L > 9 && q() < .6) { const u = Math.round(f.L/2/W)*W+.12; if (!covered(u-.3) && !covered(u+.3)) run('pipe_drain', u); } }
        if (yard && !gasDone && edge && !B.army && q() < .8) { const t = f.L > 8 ? W*Math.round(n*.5)-.25 : f.L*.7; if (!covered(t)) { run('pipe_gas', t); gasDone = true; if (old && !over(t) && door?.f !== f) wall(f, 'gas_tanks', t+(t > f.L/2 ? -1 : 1), 0); } }
        if (!clean && edge && q() < (yard ? .7 : .35)) { const t = (1+Math.floor(q()*Math.max(1, n-1)))*W+.1; if (t < f.L-.2 && !covered(t-.25) && !covered(t+.25)) run('pipe_bundle', t); }
        if (!B.pres && old && edge && q() < .7) { const t = clamp(q()*f.L, .2, f.L-.2); if (!covered(t)) { run('cable_run', t, Math.max(lift(t), 2.4)); wall(f, 'cable_box', t, Math.max(lift(t), 2.4)+.2); } }
        if (street && f.ri === 0 && !pil && !busy && q() < .22) wall(f, 'meter_box', .55, 1.0);
        if (!clean && !B.pres && B.f > 2 && q() < .22) wall(f, 'satdish', clamp(W*(1+Math.floor(q()*n))-.2, .5, f.L-.5), B.gf+B.fh*(P.R-2)+.4);
        if (yard && !B.army && q() < .07 && f.L > 5 && !pil) wall(f, 'bougainvillea_wall', f.L*.5, 0, 1.2, 1.1, 1);
        if (yard && (era === 'b70' || B.era === 'office') && !clean && q() < .3) { const t = (1+Math.floor(q()*Math.max(1, n-1)))*W; if (!covered(t-.4) && !covered(t+.4) && t < f.L-1) wall(f, 'ac_rack3', t, B.gf+B.fh*Math.floor(q()*Math.max(1, P.R-1))); }
      }
      if (B.f > 1 && !B.tiles && B.house && f.ri === 0) { const pc = clean || hash(B.id, 44) < .5 ? white : main; for (const s of f.S) put('parapet_cap', s.a[0]+s.ux*s.L/2, B.h-.012, s.a[1]+s.uz*s.L/2, Math.atan2(s.nx, s.nz), s.L+(f.bent ? .02 : .06), 1, 1, pc); }
      if (n && (era === 'eclectic' || B.stone) && f.ri === 0 && !f.bent) { const st = era === 'eclectic' ? 'stringcourse' : 'stringcourse'; for (let k = 1; k < P.R; k++) if (street || k === 1) { const m = Math.max(1, Math.round(f.L)); for (let i = 0; i < m; i++) wall(f, st, (i+.5)*f.L/m, B.gf+(k-1)*B.fh-.1, f.L/m, 1, 1, white); } const rows = Math.floor((B.tiles ? B.h : B.h-B.par)/.5); if (f.L > 3) for (let i = 0; i < rows; i++) { const p = f.S[f.S.length-1], e = [p.a[0]+p.ux*p.L, p.a[1]+p.uz*p.L]; put('corner_quoin', e[0], i*.5, e[1], Math.atan2(f.nx, f.nz), 1, 1, 1, white); } }
      if ((B.scaf || B.site) && f.L > 3 && f.role !== 1 && f.ri === 0) for (let k = 0; k*3.2 < B.h; k++) for (let c = 0; c < n; c++) wall(f, 'scaffold', (c+.5)*W, k*3.2, us, 1, 1);
      yield;
    }
    // balconies: continuous runs, one piece per bay
    for (const { f, k, c0, c1 } of P.runs) {
      if (f.bent) continue; group(f); const y = B.gf+(k-1)*B.fh, W = f.W, added = B.add && k >= P.R-B.add, kind = added ? 'glass' : P.kind === 'none' ? 'bars' : P.kind, d = P.deep;
      for (let c = c0; c < c1; c++) {
        const st = f.closedB.get(k*256+c) || '', L0 = c === c0, R0 = c === c1-1, name = 'bal_'+(st || kind)+(L0 && R0 ? '_1' : L0 ? '_l' : R0 ? '_r' : '_m'), m = this.M[name]; if (!m) continue; const sp = m.span || [-1.6,1.6], a = c*W+(L0 ? .08 : 0), e = (c+1)*W-(R0 ? .08 : 0), sx = (e-a)/(sp[1]-sp[0]); wall(f, name, a-sp[0]*sx, y, sx, st ? (B.fh-.05)/3.2 : 1, kind === 'french' || kind === 'stone' ? 1 : d/1.2, st ? main : front, 0, st ? lamp(f, k, c) : (f.cells[((k-1)*f.cols+c)*4+3]>>4) === 15 && k > 1 ? lamp(f, k-1, c) | 4096 : 0); if (st) continue; if ((lamp(f, k, c)&15) === 15) wall(f, 'wall_lamp', a+(h0 => h0 < .5 ? .30 : W-.45)(hash(B.id*3+k, c+f.k)), y+1.95);
        const h = hash(B.id*61+k*29+c*3, f.k+50), h2 = hash(B.id*43+k*19+c*5, f.k+60), p = clean ? .30 : .42; if (h < p && d > 1.05) { const it = h2 < .30 ? 'plants_a' : h2 < .46 ? 'plants_b' : h2 < .60 ? 'plants_c' : h2 < .72 ? 'plants_d' : h2 < .86 ? 'balcony_set' : 'laundry_rack', u = on(f, (c+.5)*W+(h/p-.5)*W*.35, it === 'balcony_set' ? .05 : d-.68); put(it, u[0], y, u[1], Math.atan2(u[2], u[3]), 1, 1, 1); } else if (h > .965 && (kind === 'solid' || kind === 'curve' || kind === 'block')) { const u = on(f, (c+.5)*W, d); put('laundry_a', u[0], y+.05, u[1], Math.atan2(u[2], u[3]), 1, 1, 1); }
        if (!B.pres && !clean && h2 > .90) wall(f, 'ac_split_b', a+.55, y+1.55);
      }
    }
    yield;
    // entrance and shop fronts: real rooms behind real openings
    const S = this.plate(B); for (const o of b.fronts(B, P)) { group(o.f); const n = o.name, lit = o.lit ? lamp(...o.lit) : lamp(o.f, 0, o.c), un = o.shop && o.f.unit && o.f.units[o.f.unit[o.c]], br = un && look(un), col = br?.frame ? pack(Signs.hex(br.frame)) : o.shop ? pack([[.20,.21,.22],[.86,.86,.84],[.30,.19,.12],[.12,.26,.22],[.42,.13,.10]][Math.floor(hash(o.f.unit ? o.f.units[Math.max(0, o.f.unit[o.c])]?.id ?? B.id : B.id*3+o.c, 88)*5)]) : n === 'door_wood' ? pack([.34,.21,.12]) : wc; if (o.p) put(n, o.p[0], o.dy, o.p[1], Math.atan2(o.p[2], o.p[3]), o.sx, o.sy, 1, col, lit); else wall(o.f, n, o.t, o.dy, o.sx, o.sy, 1, col, 0, lit); if (!o.shop) { if (n !== 'door_office') wall(o.f, 'wall_lamp', clamp(o.t-(n === 'door_wood' ? 1.25 : 1.55*o.sx), .2, o.f.L-.2), 2.15); const p = on(o.f, clamp(o.t+(n === 'door_wood' ? 1.25 : n === 'door_bauhaus' ? 1.32 : 1.45*o.sx), .3, o.f.L-.3), n === 'door_block' ? .10 : .02); if (S >= 0) D.plate = [p[0], 2.05+Y0, p[1], Math.atan2(p[2], p[3]), .34, .25, S]; if (B.f > 3 && hash(B.id, 99) < .4) wall(o.f, 'camera_dome', o.t-1.2, 2.72); } }
    const at = lob?.lobby; if (at && door) { group(door.f); const yaw = Math.atan2(at.nx, at.nz), p = at.at; put('door_pilotis', p[0], 0, p[1], yaw, at.sx, at.sy, Math.min(1, (at.d-.06)/3), wc, 12); if (S >= 0) D.plate = [p[0]+at.nz*1.35+at.nx*.09, 1.95+Y0, p[1]-at.nx*1.35+at.nz*.09, yaw, .34, .25, S]; }
    yield;
    // roof
    const items = B.tower ? [] : b.roofItems(B, P); if (items.length) { const y = B.h-B.par+.05; G.push(g = { nx:0, nz:0, x:B.x, z:B.z, roof:true, top:Y0+B.h, a:[] }); for (const i of items) { const h = hash(Math.round(i.x*10), Math.round(i.z*10)), C = Math.cos(i.yaw), S = Math.sin(i.yaw);
      if (i.k === 2) put(i.w > 1.5 ? 'heater_double' : h < (clean ? .5 : .06) ? 'heater_modern' : 'heater', i.x, y, i.z, i.yaw, 1, 1, 1); else if (i.k === 3) { if (i.w > 1.7) put('roof_ac_big', i.x, y, i.z, i.yaw, i.w/2.3, 1, 1); else put(h < .3 ? 'vent_mushroom' : 'roof_ac_row', i.x, y, i.z, i.yaw, h < .3 ? 1 : i.w/3, 1, 1); } else if (i.k === 4) put('pergola', i.x, y, i.z, i.yaw, i.w/3.2, 1, i.d/3.3);
      else if (i.k === 5) { const m = Math.max(1, Math.round(i.d/2)), u = Math.max(1, Math.round(i.w/3.2)); for (let a = 0; a < m; a++) for (let b = 0; b < u; b++) { const A = (b+.5-u/2)*i.w/u, Z = (a+.5-m/2)*i.d/m; put('pv_row', i.x+A*C+Z*S, y, i.z-A*S+Z*C, i.yaw, i.w/u/3.2, 1, 1); } }
      else if (i.k === 1) { put('stairhouse_door', i.x+S*(i.d/2+.02), y, i.z+C*(i.d/2+.02), i.yaw, 1, 1, 1); if (h < .6) put('antenna_mast', i.x-S*i.d*.3, y+i.h+.1, i.z-C*i.d*.3, i.yaw, 1, 1, 1); if (h > .55) put('water_tank', i.x+C*(i.w/2+1.3), y, i.z-S*(i.w/2+1.3), i.yaw, 1, 1, 1); } } }
    D.G = G.filter(g => (g.n = g.a.length/S9) > 0); for (const g of D.G) g.a = new Float32Array(g.a); D.wear = Math.round(clamp(B.wear)*255); return D;
  }
  /** cuts every side into pieces of 14 m (houses above 20 m also by height) and sorts its parts by them: so only what the camera sees is drawn */
  cut(D) { let np = 0; for (const g of D.G) { const n = g.n, a = g.a, k = new Int32Array(n), y0 = D.B.y0; for (let i = 0; i < n; i++) { const o = i*S9, x = a[o+1]-g.x, z = a[o+3]-g.z, y = a[o+2]-y0; k[i] = (Math.floor(Math.max(0, y)/20)*64+Math.floor((g.roof ? x : x*g.nz-z*g.nx)/14)+32)*64+(g.roof ? Math.floor(z/14)+32 : 0); } g.o = Array.from(k.keys()).sort((p, q) => k[p]-k[q] || p-q); g.pc = new Uint16Array(n); let last = null; for (const i of g.o) { if (k[i] !== last) { last = k[i]; np++; } g.pc[i] = np-1; } } D.np = np; }
  /** all parts of one building in one geometry. index = solid parts, clear panes, shadow list, each piece after piece */
  *bake(D, lod) {
    if (D.np === undefined) this.cut(D); yield* this.need(D, lod); const K0 = this.K, lv = this.lv, G = D.G, m = G.length, np = D.np; let nv = 0, ni = 0, nc = 0, ns = 0;
    for (const g of G) for (let i = 0; i < g.n; i++) { const id = g.a[i*S9]*2, L = lv[id+lod]; if (lod && L.small) continue; nv += L.v; const s = L.clear ? L.g : L.i; ni += s; nc += L.i-s; if (L.cast) { if (lod) ns += L.g; else { nv += lv[id+1].v; ns += lv[id+1].g; } } }
    if (!ni) return NONE; const P = new Float32Array(nv*3), N = new Int8Array(nv*4), C = new Uint8Array(nv*4), A = new Uint8Array(nv*4), I = nv > 65535 ? new Uint32Array(ni+nc+ns) : new Uint16Array(ni+nc+ns), H = new House(D, np, I.BYTES_PER_ELEMENT), X6 = H.b, F = H.f; let v = 0, k = 0, h = ni, s = ni+nc, work = 0, row = 0; for (const g of G) { g.row = row; row += g.n*5; } const tab = H.tab = new Uint32Array(row).fill(NOPE); H.lod = lod; H.ni = ni+nc+ns;
    const put = (L, q, o, e6) => {
      const { p, n, c, l, t, a } = L.K || K0;
      const X = q[o+1], Y = q[o+2], Z = q[o+3], cy = Math.cos(q[o+4]), sy = Math.sin(q[o+4]), ax = q[o+5]*.001, ay = q[o+6]*.001, az = q[o+7]*.001, w = q[o+8], r = (w%256)/255, g = (Math.floor(w/256)%256)/255, b = Math.floor(w/65536)/255, K = 196/255, bx = .001/ax, by = .001/ay, bz = .001/az, st = q[o+9], rn = st ? st>>4&255 : Math.floor(hash(X*7, Z*7+Y)*255), cl = (L.clear ? 1 : 0) | (st&4096 ? 2 : 0) | (st&15) << 4, wr = D.wear, v0 = v;
      for (let i = L.v0, e = L.v0+L.v; i < e; i++, v++) {
        const j = i*3, v3 = v*3, v4 = v*4, x = p[j]*ax, z = p[j+2]*az, wx = P[v3] = x*cy+z*sy+X, wy = P[v3+1] = p[j+1]*ay+Y, wz = P[v3+2] = z*cy-x*sy+Z; if (wx < X6[e6]) X6[e6] = wx; if (wy < X6[e6+1]) X6[e6+1] = wy; if (wz < X6[e6+2]) X6[e6+2] = wz; if (wx > X6[e6+3]) X6[e6+3] = wx; if (wy > X6[e6+4]) X6[e6+4] = wy; if (wz > X6[e6+5]) X6[e6+5] = wz;
        const nx = n[j]*bx, ny = n[j+1]*by, nz = n[j+2]*bz, q = 127/(Math.sqrt(nx*nx+ny*ny+nz*nz)||1); N[v4] = (nx*cy+nz*sy)*q; N[v4+1] = ny*q; N[v4+2] = (nz*cy-nx*sy)*q;
        if (t[i] === 2) { C[v4] = c[j]; C[v4+1] = c[j+1]; C[v4+2] = c[j+2]; C[v4+3] = a[i]; A[v4] = l[i]; A[v4+1] = Math.round(cy*127+128); A[v4+2] = Math.round(sy*127+128); A[v4+3] = cl; continue; } if (t[i] === 1) { C[v4] = c[j]*r; C[v4+1] = c[j+1]*g; C[v4+2] = c[j+2]*b; } else { C[v4] = c[j]*K; C[v4+1] = c[j+1]*K; C[v4+2] = c[j+2]*K; } C[v4+3] = a[i]; A[v4] = l[i]; A[v4+1] = wr; A[v4+2] = rn; A[v4+3] = cl;
      } return v0; };
    for (let j = 0; j < m; j++) { const g = G[j], q = g.a; let pc = -1;
      for (const i of g.o) { const o = i*S9, id = q[o]*2, L = lv[id+lod]; if (g.pc[i] !== pc) { pc = g.pc[i]; H.side[pc] = j; F[pc*6] = k; F[pc*6+2] = h; F[pc*6+4] = s; } if (lod && L.small) continue; const u = put(L, q, o, pc*6), e = L.i0+(L.clear ? L.g : L.i), T = g.row+i*5, ix = (L.K || K0).ix; tab[T] = k; tab[T+1] = h; tab[T+2] = u; for (let x = L.i0; x < e; x++) I[k++] = ix[x]+u; for (let x = e; x < L.i0+L.i; x++) I[h++] = ix[x]+u; if (L.cast) { const R = lv[id+1], w = lod ? u : put(R, q, o, pc*6); tab[T+3] = s; tab[T+4] = w; const rx = (R.K || K0).ix; for (let x = R.i0, y = R.i0+R.g; x < y; x++) I[s++] = rx[x]+w; } F[pc*6+1] = k-F[pc*6]; F[pc*6+3] = h-F[pc*6+2]; F[pc*6+5] = s-F[pc*6+4]; if ((work += L.v) > 2500) { work = 0; yield; } } }
    const geo = new THREE.BufferGeometry(), at = (name, arr, size, nm) => { const b = new THREE.BufferAttribute(arr, size, nm); b.onUpload(function() { this.array = null; }); return name ? geo.setAttribute(name, b) : geo.setIndex(b); }; at('position', P, 3, false); at('normal', N, 4, true); at('color', C, 4, true); at('aK', A, 4, false); at('', I, 1, false);
    const B = D.B, r = Math.hypot(B.bb[2]-B.bb[0], B.bb[3]-B.bb[1], B.h+4)/2+2.5; geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(B.x, B.y0+B.h/2+1, B.z), r); const o = H.o = new THREE.Mesh(geo, this.mat); H.geo = geo; H.bytes = nv*24+I.byteLength; o.multi = H;
    o.matrixAutoUpdate = false; o.renderOrder = 1001; o.receiveShadow = true; o.castShadow = ns > 0; o.customDepthMaterial = this.dep; o.visible = false; o.name = 'fac'+B.id; this.group.add(o); this.game.damage?.dress?.(D, H); for (const L of [B.gone, B.mask]) if (L) for (const key of L.keys()) this.carve(H, D, key >> 12, key & 4095); return H;
  }
  *work(e, near) { e.D ||= yield* this.dress(e.B); if (near) e.near = yield* this.bake(e.D, 0); else e.far = yield* this.bake(e.D, 1); }
  drop(M) { if (M?.o) { this.group.remove(M.o); M.geo.dispose(); } }
  // ---- parts that are gone. g = side of the house (D.G), i = part of that side. hide() belongs to fx/damage.js, mask() to rooms behind shop fronts: a triangle is out when either of the two takes it out
  /** how: 0 whole again, 1 gone, 2 without its clear panes, or boxes [x0,y0,z0,x1,y1,z1, ...] in metres of the module: triangles inside one are gone. Stays when the house is baked again */
  hide(B, g, i, how) { this.take(B.gone ||= new Map(), B, g, i, how); }
  mask(B, g, i, how) { this.take(B.mask ||= new Map(), B, g, i, how); }
  take(L, B, g, i, how) { const k = g*4096+i, e = this.E.get(B.id); how ? L.set(k, how) : L.delete(k); if (e?.D) for (const M of [e.near, e.far]) if (M?.tab) this.carve(M, e.D, g, i); }
  /** [g, i] of the part that stands in a shop opening (buildings.gates), null as long as the house is not dressed */
  front(G) { const D = this.E.get(G.B.id)?.D; if (!D) return null; if (G.part?.D === D) return G.part.at; const n = this.id.get(G.o.name); for (let g = 0; g < D.G.length; g++) { const q = D.G[g]; if (q.f?.k !== G.f.k) continue; for (let i = 0; i < q.n; i++) { const o = i*S9; if (q.a[o] === n && Math.hypot(q.a[o+1]-G.x, q.a[o+3]-G.z) < 1) { G.part = { D, at:[g, i] }; return G.part.at; } } } return null; }
  carve(M, D, g, i) {
    const G = D.G[g]; if (!G || i >= G.n) return; const T = M.tab, r = G.a[i*S9]*2, o = G.row+i*5, L = this.lv[r+M.lod], A = M.geo.index; let { ix, p } = L.K || this.K; if (T[o] === NOPE) return; const fresh = A.array && A.array !== M.ia, I = fresh ? A.array : M.ia ||= M.w > 2 ? new Uint32Array(M.ni) : new Uint16Array(M.ni);   // fresh: not on the graphics card yet
    const k = g*4096+i, h = [D.B.gone?.get(k), D.B.mask?.get(k)], all = h.includes(1), glass = h.includes(2), box = h.filter(Array.isArray).flat();
    const within = (x, v0) => { for (let b = 0; b < box.length; b += 6) { let c = 0; for (; c < 3; c++) { const v = (ix[x+c]+v0)*3, X = p[v]*.001, Y = p[v+1]*.001, Z = p[v+2]*.001; if (X < box[b] || X > box[b+3] || Y < box[b+1] || Y > box[b+4] || Z < box[b+2] || Z > box[b+5]) break; } if (c === 3) return true; } return false; };
    const run = (from, at, n, base, v0, clear) => { for (let x = 0; x < n; x += 3) { const z = all || glass && clear || box.length && within(from+x, v0); for (let c = 0; c < 3; c++) I[at+x+c] = z ? 0 : ix[from+x+c]+base; } if (!fresh && n) A.addUpdateRange(at, n); }, solid = L.clear ? L.g : L.i;
    run(L.i0, T[o], solid, T[o+2], L.v0); if (L.clear) run(L.i0+L.g, T[o+1], L.i-L.g, T[o+2], L.v0, true); if (T[o+3] !== NOPE) { const R = this.lv[r+1]; ({ ix, p } = R.K || this.K); run(R.i0, T[o+3], R.g, T[o+4], R.v0); } if (!fresh) { A.array = I; A.needsUpdate = true; }
  }
  // -------------------------------------------------------------------------------------------- every frame
  update(cam, dt = 0, force = false) {
    if (this.game.sky) this.b.evening(this.game.sky.hours); if (!this.K) return; const c = cam.position || cam, x = c.x, y = c.y, z = c.z, l = this.last, go = force || !l || Math.hypot(x-l[0], y-l[1], z-l[2]) > 1.2; if (go) { this.last = [x, y, z]; this.scan(x, y, z); }
    const t0 = performance.now(), lim = force ? 1e9 : this.budget; let fresh = go; while (this.jobs.length && performance.now()-t0 < lim) { const j = this.jobs[0], e = j.e, k = j.near ? 'g0' : 'g1'; e[k] ||= this.work(e, j.near); if (e[k].next().done) { e[k] = null; this.jobs.shift(); fresh = true; } } if (fresh) this.show(x, y, z);
  }
  /** the houses of a quarter go */
  forget(q) { const S = new Set(q.houses); for (const B of q.houses) { const e = this.E.get(B.id); if (!e || e.B !== B) continue; this.drop(e.near); this.drop(e.far); this.E.delete(B.id); } this.jobs = (this.jobs || []).filter(j => !S.has(j.e.B)); this.near = (this.near || []).filter(e => !S.has(e.B)); }
  /** which buildings are near enough, what still has to be made, what can go */
  scan(x, y, z) {
    const R = this.R1, near = [], seen = new Set(); for (let i = Math.floor((x-R)/64); i <= Math.floor((x+R)/64); i++) for (let j = Math.floor((z-R)/64); j <= Math.floor((z+R)/64); j++) for (const B of this.b.cells.get(i*4096+j) || []) { if (seen.has(B.id) || B.skip || B.lm || !B.play) continue; seen.add(B.id); const d = Math.hypot(Math.max(B.bb[0]-x, 0, x-B.bb[2]), Math.max(B.bb[1]-z, 0, z-B.bb[3]), Math.max(0, y-B.y0-B.h)); if (d < R) near.push([d, B]); }
    near.sort((a, b) => a[0]-b[0]); if (near.length > this.cap) near.length = this.cap; const ids = new Set(); this.near = near.map(([d, B]) => { let e = this.E.get(B.id); if (!e) this.E.set(B.id, e = { B }); e.d = d; ids.add(B.id); return e; });
    for (const e of this.E.values()) if (!ids.has(e.B.id)) { const B = e.B, d = Math.hypot(Math.max(B.bb[0]-x, 0, x-B.bb[2]), Math.max(B.bb[1]-z, 0, z-B.bb[3])); e.d = d; if (e.on) { e.on = false; if (e.far?.o) e.far.o.visible = false; if (e.near?.o) e.near.o.visible = false; this.b.setDressed(B, false); } if (d > R*1.35 || this.E.size > this.cap*2.2) { this.drop(e.near); this.drop(e.far); this.E.delete(B.id); } }
    for (const e of this.near) if (e.near && e.d > this.R0*1.6) { this.drop(e.near); e.near = null; }
    this.jobs = []; for (const e of this.near) { if (!e.far) this.jobs.push({ e, near:false, p:e.d }); if (!e.near && e.d < this.R0*1.12) this.jobs.push({ e, near:true, p:e.d+12 }); } this.jobs.sort((a, b) => a.p-b.p);
  }
  /** picks the level of every building, hides the light version underneath, collects the number plates */
  show(x, y, z) {
    let plates = 0; for (const e of this.near) { const M = e.near?.o && e.d < this.R0*1.05 ? e.near : e.far?.o ? e.far : e.near?.o ? e.near : null; for (const q of [e.near, e.far]) if (q?.o) q.o.visible = q === M && !e.B.hollow; if (!M) continue; M.d = e.d; if (!e.on) { e.on = true; this.b.setDressed(e.B, true); }
      if (M === e.near && e.D.plate && plates < this.pMax) this.pArr.set(e.D.plate, plates++*8); }
    this.pMesh.geometry.instanceCount = plates; this.pMesh.visible = plates > 0; if (plates) this.pBuf.needsUpdate = true; let bytes = 0; for (const e of this.E.values()) bytes += (e.near?.bytes || 0)+(e.far?.bytes || 0); this.stats = { near:this.near.length, jobs:this.jobs.length, MB:+(bytes/1e6).toFixed(1) };
  }
}
