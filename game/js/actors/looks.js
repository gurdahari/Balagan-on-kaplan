// What turns one figure into many people: another head, hair, beard, age, build, colour of the trousers. Everybody carries four whole numbers for it (K.look, made by pack());
// the shaders of the bodies (bodies.js) and of the pictures of the far crowd (crowd/atlas.js) read them. Nothing here costs a draw call.
import { clamp } from '../core/util.js';
const lin = v => (v /= 255) <= .04045 ? v/12.92 : ((v+.055)/1.055)**2.4, lum = c => c[0]*.2126+c[1]*.7152+c[2]*.0722;
/** hair, by number (K.hair): 0 = as in the picture */
export const HAIR = { own:0, black:1, dark:2, brown:3, chestnut:4, light:5, fair:6, blond:7, ginger:8, pepper:9, grey:10, white:11, platinum:12, wine:13, pink:14, blue:15 };
const HAIRS = [[0,0,0], [21,18,17], [42,30,23], [70,49,35], [90,54,36], [120,91,65], [147,115,79], [188,154,106], [148,76,40], [66,63,61], [120,117,113], [192,189,183], [205,187,150], [92,30,34], [152,108,116], [86,101,118]].map((c, i) => { const l = c.map(lin); return [...l, i ? .90-.55*Math.sqrt(lum(l)) : 0]; }); // fourth number: contrast between the strands, light hair has less
/** colours of trousers, by number: 0 = as in the picture */
export const CLOTH = { own:0, denim:1, light:2, black:3, coal:4, grey:5, beige:6, sand:7, olive:8, navy:9, brown:10, white:11, wine:12, slate:13, green:14, rust:15 };
const CLOTHS = [[0,0,0], [50,65,94], [104,126,152], [20,20,23], [54,56,61], [118,120,122], [168,146,112], [140,122,90], [74,78,52], [30,38,62], [84,60,42], [214,212,204], [104,28,40], [96,112,130], [38,60,46], [150,78,48]].map(c => [...c.map(lin), 0]);
export const BEARD = { own:0, stubble:1, moustache:2, goatee:3, short:4, full:5, long:6 };
/** the number of the colour that comes closest; T = HAIR or CLOTH, c = sRGB 0-255 */
export const nearest = (T, c) => { const L = T === HAIR ? HAIRS : CLOTHS, q = (c || [60,50,40]).map(lin); let b = 1, e = 1e9; for (let i = 1; i < (T === HAIR ? 12 : L.length); i++) { const d = L[i].slice(0, 3).reduce((s, v, k) => s+(Math.cbrt(v)-Math.cbrt(q[k]))**2, 0); if (d < e) { e = d; b = i; } } return b; };
/** look of a person -> the four numbers. head: number of another head (Bodies.heads), hide: 1 no loose hair, 2 pressed flat under a hat; bald 0-3, sides 0-3 (short, shaved, all short), vol 0-3 (flat .. big), beard, grey 0-2 (beard only: grey, white); age, belly, muscle, stoop, heavy (face) 0..1; pants; scarf, blouse: only for the woman with a covered head, three cloths by number (CLOTH) */
export const pack = (o, L = [0,0,0,1]) => { const q = (v, n = 15) => Math.round(clamp(v || 0)*n); L[0] = (o.head || 0)+64*(o.hide || 0)+256*(o.bald || 0)+1024*(o.sides || 0)+4096*(o.beard || 0)+32768*(o.grey || 0)+131072*(o.vol || 0); L[1] = q(o.age)+16*q(o.belly)+256*q(o.muscle)+4096*q(o.stoop)+262144*q(o.heavy, 3); L[2] = (o.pants || 0)+16*(o.scarf || 0)+256*(o.blouse || 0); L[3] = 1; return L; };
export const uniforms = V4 => ({ uHr:{ value:HAIRS.map(c => new V4(...c)) }, uPal:{ value:CLOTHS.map(c => new V4(...c)) } });
// uLy, a table: x = figure (0..63) or 63 + number of a head; row 0 colour of the skin, brightness of the hair on the head; row 1 for a figure brightness of loose hair, trousers, shoes, 1 = woman; for a head its layer, shift of the picture, 0, 1 = woman
// uMo, pictures in the layout of a head: 0 old man, 1 old woman, 2 long beard, 3 heavy face (metres), 4 regions: r = lost first when hair gets thin, g beard, b moustache and chin, a scalp
/** changes a vertex in the resting pose */
export const LOOK_VS = /* glsl */`
attribute vec4 aU; uniform highp sampler2D uLy; uniform highp sampler2DArray uMo; flat varying vec4 vU,vS; varying float vBy;
vec3 moOff(vec2 h,float l){ return (textureLod(uMo,vec3(h,l),0.).rgb-.50196)*.1275; }
void lookShape(inout vec3 p,inout vec3 n,float part){
  vU=aU; vBy=p.y; int a=int(aU.x+.5),b=int(aU.y+.5); float fem=texelFetch(uLy,ivec2(int(mod(aK.z,64.)+.5),1),0).w; vS=vec4(vec3(mod(aK.y,10.)),floor(aK.z*.015625+.001)+16.*fem+32.*mod(aK.z,64.)); if(a==0&&b==0) return;
  float hy=mix(1.587,1.522,fem),hz=mix(.022,-.046,fem),ax=abs(p.x); vec3 C=vec3(0.,hy+.10,hz),E=mix(vec3(.086,.116,.106),vec3(.088,.120,.110),fem);
  if(part==7.){
    vec2 h=vec2(clamp(aUv.x*2.-1.,0.,1.),aUv.y*1.28); vec4 rg=textureLod(uMo,vec3(h,4.),0.); float ag=float(b&15)/15.,hv=float((b>>18)&3)/3.; int bd=(a>>12)&7,vo=(a>>17)&3,ba=(a>>8)&3,si=(a>>10)&3;
    if(ag>0.) p+=moOff(h,fem)*ag*1.25; if(hv>0.) p+=moOff(h,3.)*hv; if(bd==6) p+=moOff(h,2.); else if(bd>=4) p+=n*rg.g*(bd==5?.010:.005);
    float up=smoothstep(hy+.03,hy+.10,p.y); if(vo>0) p+=n*rg.a*(vo==1?-.004:vo==2?.013:.030)*(.35+.65*up); if(ba>0||si>1){ float k=ba==3||si==3?1.:ba==0?0.:smoothstep(ba==1?.72:.34,ba==1?.88:.50,rg.r); vec3 d=(p-C)/E; float r=length(d); if(r>1.) p=mix(p,C+d/r*E,k*rg.a*up*.85); }
  } else if(part==4.){ int hi=(a>>6)&3; vec3 d=p-C; float r=length(d/E);
#if INF==2
    if(hi>0&&r>1.) p=C+d/r*1.03;
#else
    if(hi==1) p=C; else if(hi==2&&r>1.05) p=C+d*mix(1.05/r,min(1.,1.22/r),smoothstep(hy+.10,hy-.04,p.y));
#endif
  }
  float be=float((b>>4)&15)/15.,mu=float((b>>8)&15)/15.,st=float((b>>12)&15)/15.;
  if(be>0.&&part<3.){ float y=(p.y-mix(1.085,1.045,fem))/.135,k=exp(-y*y)*be*(1.-smoothstep(.20,.27,ax)),f=smoothstep(-.09,.10,p.z+.03*fem); p+=k*vec3(p.x*mix(.22,.34,f),-.016*f,.125*f); n=normalize(n+vec3(0.,y*k*f*.8,0.)); }
  if(mu>0.&&(part<2.||part==7.)){ vec2 sh=mix(vec2(.21,1.428),vec2(.172,1.38),fem),dr=mix(vec2(.703,-.711),vec2(.743,-.669),fem),q=vec2(ax,p.y)-sh; float s=dot(q,dr),c=dot(q,vec2(-dr.y,dr.x)),arm=step(-.10,c)*smoothstep(-.07,.05,s)*(1.-smoothstep(.38,.48,s)),nk=smoothstep(hy-.19,hy-.11,p.y)*(1.-smoothstep(hy-.05,hy+.02,p.y)); p+=n*mu*(arm*(.018-.011*smoothstep(.17,.36,s))+(1.-arm)*.012*smoothstep(1.14,1.34,p.y)*(1.-smoothstep(hy-.10,hy-.05,p.y))); p.xz+=normalize(vec2(p.x,p.z-hz+.05)+1e-4)*.015*mu*nk; }
  if(st>0.){ float k=smoothstep(hy-.58,hy-.15,p.y); p+=st*vec3(0.,-.034,.078)*k*k*(3.-2.*k); p.z-=st*.030*exp(-pow((p.y-hy+.17)/.09,2.))*smoothstep(hz-.04,hz-.14,p.z)*(1.-smoothstep(.12,.22,ax)); }
}
/* after vK, vPt and vBu are set: the brightness that belongs to this part, and the picture of another head */
void lookPart(){ int ly=int(vK.z+.5),hd=int(aU.x+.5)&63; vec4 me=texelFetch(uLy,ivec2(ly,1),0),sk=texelFetch(uLy,ivec2(ly,0),0); if(vPt==2.) vK.w=me.y; else if(vPt==3.&&aU.z>15.5) vK.w=me.z; else if(vPt==4.) vK.w=me.x; else if(vPt==5.) vK.w=me.z; else if(vPt==7.){ vK.w=sk.w; if(hd>0){ vec4 h0=texelFetch(uLy,ivec2(63+hd,0),0),h1=texelFetch(uLy,ivec2(63+hd,1),0); vK.z=h1.x; vBu.x+=h1.y; vK.w=h0.w; vS.rgb*=sk.rgb/h0.rgb; } } }
`;
/** where a head hangs further forward than the skeleton says (bent back), for things worn on it */
export const stoopOff = L => ((L[1] >> 12) & 15)/15;
/** the colour of a point. c = picture, linear; out: skin 0..1, hair 0..1, m = share of the tint. With BAKE hair and trousers come out grey, their colour is chosen later */
export const LOOK_FS = /* glsl */`
uniform sampler2DArray uAv; uniform highp sampler2D uLy; uniform highp sampler2DArray uMo; uniform vec4 uHr[16],uPal[16]; uniform vec3 uHl; flat varying vec4 vU,vS; varying float vBy;
const vec3 LU=vec3(.2126,.7152,.0722); float h21(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); } float vn(vec2 p){ vec2 i=floor(p),f=p-i; return mix(mix(h21(i),h21(i+vec2(1.,0.)),f.x),mix(h21(i+vec2(0.,1.)),h21(i+vec2(1.,1.)),f.x),f.y); }
vec3 hairCol(int k,float q){
#ifdef BAKE
  return vec3(.18)*min(pow(q,.6),1.7);
#else
  vec4 h=uHr[k]; return h.rgb*min(pow(q,h.w),1.9-.8*sqrt(dot(h.rgb,LU)));
#endif
}
// dyed hair (from pink on): the roots, single strands and everything at the nape (low) keep the natural colour, so it never is one flat colour
vec3 dyed(int k,float q,vec2 u,float low){ vec3 c=hairCol(k,q); if(k<14) return c; float w=(.30+.70*smoothstep(.22,.80,q*(.62+.76*vn(vec2(u.x*260.,u.y*14.)))))*(.80+.20*vn(vec2(u.x*19.+7.,u.y*11.)))*(1.-.92*low); return mix(hairCol(2,q)*1.15,c,w); }
vec3 figure(vec4 tx,out float skin,out float hair,out float m){
  vec3 c=tx.rgb; float L=dot(c,LU),q=L/max(vK.w,.003); skin=0.; hair=0.; m=0.; int hk=int(mod(vS.w,16.)+.5);
#ifdef BAKE
  hk=2;
#endif
  if(vK.w<.0001) hk=0;
  if(vPt==1.||vPt==3.){ m=clamp((1.-tx.a)*2.,0.,1.); int k=int(vU.z+.5); if(k>15){ float hem=.885+.012*sin(vBu.x*90.); k=vPt==3.?(k>>4)&15:vBy>hem?k>>8:k&15; c=mix(c,uPal[k].rgb*min(pow(q,.85),1.8)*(vPt==1.?vBy<.36?.45:1.-.35*smoothstep(hem-.05,hem-.004,vBy)*step(vBy,hem):1.),m); m=0.; } } // scarf, blouse, long skirt
  else if(vPt==2.){ m=clamp((1.-tx.a)*2.,0.,1.); int k=int(vU.z+.5)&15;
#ifdef BAKE
    if(vK.w>.0001){ c=vec3(.18)*min(pow(q,.6),1.9); hair=1.; m=0.; }
#else
    if(k>0&&vK.w>.0001){ c=uPal[k].rgb*min(pow(q,.6),1.9); m=0.; }
#endif
  }
  else if(vPt==0.){ skin=1.; c*=vS.rgb; }
  else if(vPt==4.){ hair=1.; c=hk>0?dyed(hk,q,vBu*vec2(2.,1.28),step(15.5,mod(vS.w,32.))*.8*smoothstep(1.605,1.665,vBy)):c*(.7+.5*vS.x); }
  else if(vPt==7.){
    vec2 u=vec2(vBu.x*2.-(vBu.x<.5?0.:1.),vBu.y*1.28); float h=clamp((1.-tx.a)*2.684,0.,1.); vec4 rg=texture(uMo,vec3(u,4.)); int a=int(vU.x+.5),b=int(vU.y+.5),hd=a&63,ba=(a>>8)&3,si=(a>>10)&3,bd=(a>>12)&7,bc=(a>>15)&3; float ag=float(b&15)/15.,nz=h21(floor(u*vec2(640.,500.))),fem=step(15.5,mod(vS.w,32.)); vec3 sk=c*vS.rgb;
    if(hd>0&&u.y>.76){ int ly=int(vS.w*.03125+.001); vec3 own=texture(uAv,vec3(.5+u.x*.5,vBu.y,float(ly))).rgb; sk=mix(sk,own*vS.rgb*texelFetch(uLy,ivec2(63+hd,0),0).rgb/max(texelFetch(uLy,ivec2(ly,0),0).rgb,vec3(.02)),smoothstep(.77,.86,u.y)); h*=1.-smoothstep(.80,.88,u.y); } // the neck stays the own one
    if(ag>0.) sk*=pow(texture(uAv,vec3(u.x*.5+.5*fem,vBu.y,uHl.x)).rgb*4.67,vec3(ag*1.2*(1.-smoothstep(.80,.92,u.y))));
    float gone=ba>0?smoothstep(-.08,.08,rg.r+(nz-.5)*.12-(ba==1?.80:ba==2?.42:-1.)):0.; if(si>0) gone=max(gone,si==3?.62:(1.-smoothstep(.12,.50,rg.r))*(si==1?.45:.82)*(.8+.4*nz)); gone*=rg.a;
    { float bk=smoothstep(.28,.31,abs(u.x-.5)),t=u.y+.05*(nz-.5); if(si>1) gone=max(gone,bk*.96*(si==2?smoothstep(.34,.54,t):smoothstep(.42,.60,t))); else if(si+ba>0) gone=max(gone,bk*(1.-rg.a)*smoothstep(.56,.68,t)); else if(hk>13) gone=max(gone,bk*(1.-rg.a)*smoothstep(.62,.72,t)); } // behind the ear and down the neck: shaved sides fade out, colour stops at the hair line
    if(gone>0.) sk=mix(sk,vS.rgb*texelFetch(uLy,ivec2(hd>0?63+hd:int(vK.z+.5),0),0).rgb*(.88+.14*nz)*(1.-.10*ag),h*gone);
    bool brow=u.y<.392&&u.y>.262&&abs(u.x-.5)<.20&&rg.a<.6; int bk=brow&&hk>11?(hk==12?6:2):hk; h*=1.-gone; c=mix(sk,hk>0?dyed(bk,brow?min(q,1.):q,u,smoothstep(.33,.47,u.y)):c,h); hair=h; if(h>.02) c*=mix(1.,.80+.40*vn(u*vec2(330.,34.)),h*step(.02,rg.a));
    if(bd>0){ vec4 bt=texture(uAv,vec3(u.x*.5,vBu.y,uHl.y)); float v=clamp((bt.a-.4)*1.667,0.,1.),st=bt.r*4.67; v*=bd==1?.30+.34*step(.45,nz):bd==2?rg.b*(1.-smoothstep(.60,.64,u.y)):bd==3?rg.b:1.; int k=bc==1?10:bc==2?11:hk>0?(hk>11?2:hk):2; c=mix(c,hairCol(k,st),v); hair=max(hair,v); }
    skin=1.-hair;
  }
  return c;
}
`;
// ------------------------------------------------------------------ who looks how
const COVER = /beanie|hood_up|cap|helmet|hijab/, MEN = [[1,.30],[2,.38],[3,.16],[4,.04],[5,.06],[6,.03],[7,.02],[8,.01]], WOMEN = [[1,.20],[2,.27],[3,.20],[4,.08],[5,.08],[6,.06],[7,.07],[8,.01],[12,.01],[13,.02]], from = (L, v) => { v *= L.reduce((s, e) => s+e[1], 0); for (const e of L) if ((v -= e[1]) <= 0) return e[0]; return L[0][0]; };
export const covered = av => COVER.test(av.tags.join());
/** a colour of hair that suits this figure; u, v = random numbers 0..1, old = grey is common */
export const hairOf = (av, u, v, old = av.tags.includes('older')) => { if (!av.hair) return 0; if (u < (old ? .42 : .06)) return v < .45 ? HAIR.white : v < .82 ? HAIR.grey : HAIR.pepper; const s = av.cols.skin; return s[0]+s[1]+s[2] < 270 ? v < .7 ? 1 : 2 : from(av.sex === 'f' ? WOMEN : MEN, v); };
const SAME = /female_adult_0[68]|^male_adult_(04|18)|police/, LONG = /^male_adult_(01|06|09)$/, POOR = /^delivery_male/, SKULL = /female_adult_(01|04|06|08|13)|business_female|^male_adult_(04|17|18)|police/; // who keeps the own head, who never shows it (a picture with dark blotches), who keeps the loose hair because the scalp below has holes, and whose loose hair reaches the neck (no shaved sides)
/** the look of one more person. age 0 up to 25, 1, 2 from 55 on; r = random numbers; o = what is certain (fields of pack(); hair = number of a colour; hat = wears something on the head) -> { hair, look } */
export const lookFor = (B, av, age, r, o = {}) => {
  const f = av.sex === 'f', q = {}, cov = covered(av), H = B.heads[av.sex], own = av.tags.includes('older'), L = age === 2 ? H.filter(h => h.old || h.id !== av.id) : H.filter(h => !h.old); let me = null;
  if (L.length > 3 && !SAME.test(av.id) && (r() < (age === 2 ? own ? .55 : .85 : .72) || POOR.test(av.id))) { let b = 1e9; for (let k = 0; k < 3; k++) { const h = L[Math.floor((age === 2 ? r()**1.5 : r())*L.length)], d = Math.abs(h.y-(B.lyA[av.i*4+1] || .3))+(age === 2 && !h.old ? .05 : 0)+r()*.12; if (d < b) { b = d; me = h; } } if (me.id !== av.id) { q.head = me.n; q.hide = f ? 0 : 1; } else me = null; }
  const bald = me ? me.bald : /bald|_14|_03/.test(av.tags.join()+av.id), hairy = me ? me.beard : /^male_adult_(04|05|17|20)|police_male|delivery/.test(av.id);
  if (age === 2) { q.age = .62+r()*.38; q.stoop = r()*r()*.9; q.belly = f ? r()*r()*.6 : r()*.75; q.heavy = r()*r(); } else if (age) { q.age = r()*r()*.45; q.belly = r()*r()*(f ? .35 : .6); q.heavy = r()*r()*.8; q.muscle = f ? 0 : r()*r()*.6; } else q.muscle = f ? 0 : r()*r()*.8;
  if (f) { if (!SKULL.test(av.id) && r() < [.08,.12,.36][age]) { q.hide = 1; q.vol = age === 2 ? 2 : 1+Math.floor(r()*2); } else if (r() < .15) q.vol = 2; }
  else { if (!cov && !SKULL.test(av.id)) { const u = r(); if (!bald) { if (age === 2) q.bald = u < .24 ? 1 : u < .56 ? 2 : u < .66 ? 3 : 0; else if (age) q.bald = u < .16 ? 1 : u < .25 ? 2 : u < .36 ? 3 : 0; else q.bald = u < .04 ? 3 : 0; } if (q.bald) q.hide = 1; else { const w = r(); q.sides = age === 2 ? w < .2 ? 1 : 0 : w < .26 ? 1 : w < (age ? .34 : .50) ? 2 : w < (age ? .44 : .58) ? 3 : 0; q.vol = q.sides === 3 ? 1 : r() < (age ? .05 : .12) ? 3 : r() < .2 ? 2 : 0; if (!me && LONG.test(av.id) && q.sides > 1) { q.sides = 1; q.vol = 0; } if (q.sides === 3) q.hide = 1; } }
    if (!hairy) { const u = r(), T = [[.30,.04,.07,.14,.04],[.34,.03,.05,.17,.08],[.26,.10,.02,.12,.10]][age]; let s = 0; q.beard = 0; for (let k = 0; k < 5; k++) if (u < (s += T[k])) { q.beard = k+1; break; } }
    if (age === 2) q.grey = r() < .6 ? 2 : 1; else if (age && r() < .15) q.grey = 1; }
  if (av.tags.includes('hijab')) { const KIN = [0,1,2,3,3,5,6,6,8,1,10,5,12,2,14,15], t = (L, ...no) => { L = L.filter(k => !no.some(n => KIN[n] === KIN[k])); return L[Math.floor(r()*L.length)]; }; q.pants = t([3,3,4,4,9,9,10,8,13,12]); q.scarf = t([6,5,11,9,12,10,13,3,8,7], q.pants); q.blouse = t([11,6,5,13,7,2,14,9,4], q.pants, q.scarf); } else if (r() < .45) q.pants = f ? [3,1,9,4,3,10][Math.floor(r()*6)] : [1,1,3,4,8,7,9,6][Math.floor(r()*8)];
  const u = r(), v = r(), hair = o.hair ?? (age === 2 && f && u > .55 ? [HAIR.wine,HAIR.wine,HAIR.chestnut,HAIR.blond,HAIR.blond,HAIR.platinum,HAIR.dark,HAIR.black][Math.floor(v*8)] : !age && u < .035 && !hairy && !q.beard ? v < .5 ? HAIR.pink : HAIR.blue : hairOf(av, age === 2 ? u*(f ? .7 : .48) : age && u < .13 ? .1 : 1, v, true)); Object.assign(q, o); if (o.hat) { q.vol = 1; if (!SKULL.test(av.id)) q.hide ||= 2; } return { hair, look:pack(q), age:q.age || 0 };
};
const ownHead = (B, av) => B.heads[av.sex].find(h => h.id === av.id)?.n || 64+av.i;
/** a face as two numbers: [whose head, head with colour and cut of the hair and the beard] */
export const face = (B, av, q) => { const L = q.look[0], h = L%64 || ownHead(B, av); return [h, h+128*(q.hair || 0)+4096*(Math.floor(L/256)%16)+65536*(Math.floor(L/4096)%8)+524288*(Math.floor(L/131072)%4)]; };
/** who looks how, and where: nobody gets the face of somebody within ten metres. Without a place (x undefined) it is one crowd that moves about */
export class Faces {
  constructor(r = 10) { this.r = r; this.m = new Map(); }
  *near(x, z) { if (x === undefined) { yield* this.m.get(0) || []; return; } const r = this.r, i = Math.floor(x/r), j = Math.floor(z/r); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const e of this.m.get((i+a)*8192+j+b) || []) if ((e.x-x)**2+(e.z-z)**2 < r*r) yield e; }
  /** how much [head, face] is like those around: 100 for each twin, a little for the same head */
  like(f, x, z) { let s = 0; for (const e of this.near(x, z)) if (e.f[0] === f[0]) s += e.f[1] === f[1] ? 100 : x === undefined ? 1 : 4/(1+Math.hypot(e.x-x, e.z-z)); return s; }
  /** figures that always keep their own head (dreadlocks, a hood, a scarf): how many of them stand around */
  same(B, av, x, z) { if (!SAME.test(av.id)) return 0; const h = ownHead(B, av); let n = 0; for (const e of this.near(x, z)) if (e.f[0] === h) n++; return n; }
  add(f, x, z) { const e = { f, x, z }, k = x === undefined ? 0 : Math.floor(x/this.r)*8192+Math.floor(z/this.r); (this.m.get(k) || this.m.set(k, []).get(k)).push(e); return e; }
  drop(e) { const L = this.m.get(0), i = L ? L.indexOf(e) : -1; if (i >= 0) L.splice(i, 1); }
  /** of up to twelve looks the one that is least like the neighbours */
  look(B, av, age, r, o, x, z) { let b = null, bs = 1e9, bf; for (let k = 0; k < 12 && bs > .5; k++) { const q = lookFor(B, av, age, r, o), f = face(B, av, q), s = this.like(f, x, z); if (s < bs) { bs = s; b = q; bf = f; } } b.seen = this.add(bf, x, z); return b; }
}
/** a look in words for somebody who stays the same person (television, neighbours): hair and beard by name, head = id of another figure, the rest as in pack() -> { hair, look } */
export const lookOf = (B, av, o) => { const h = o.head && B.heads[av.sex].find(e => e.id === o.head); return { hair:av.hair && o.hair ? HAIR[o.hair] : 0, look:pack({ ...o, head:h ? h.n : 0, beard:BEARD[o.beard] || 0, hide:av.sex === 'm' && (h || o.bald || o.sides === 3) && !SKULL.test(av.id) ? 1 : 0 }) }; };
/** everybody who joins the street gets a look; g.dress in people.js */
export const dresser = (g, F = new Faces()) => p => { const B = g.bodies, av = p.av; if (!av.hair || p.state === 'crowd' || p.k.look) return; const r = g.people.r, u = r(), age = p.age ?? (av.tags.includes('older') ? u < .6 ? 2 : 1 : u < .10 ? 2 : u < .66 ? 1 : 0), q = F.look(B, av, age, r); p.unsee = () => F.drop(q.seen); p.old = age; p.k.hair = q.hair; p.k.look = q.look; if (age === 2) p.s *= .975; };
