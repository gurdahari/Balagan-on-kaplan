// What turns one figure into many people: another head, hair, beard, age, build, colour of the trousers. Everybody carries four whole numbers for it (K.look, made by pack());
// the shaders of the bodies (bodies.js) and of the pictures of the far crowd (crowd/atlas.js) read them. Nothing here costs a draw call.
import { clamp } from '../core/util.js';
import { KINDS, TOPS, CUTS, SKINS as SHARE, BRANDS, WIGS, AS, AT } from '../../data/street.js';
const lin = v => (v /= 255) <= .04045 ? v/12.92 : ((v+.055)/1.055)**2.4, lum = c => c[0]*.2126+c[1]*.7152+c[2]*.0722;
/** hair, by number (K.hair): 0 = as in the picture */
export const HAIR = { own:0, black:1, dark:2, brown:3, chestnut:4, light:5, fair:6, blond:7, ginger:8, pepper:9, grey:10, white:11, platinum:12, wine:13, pink:14, blue:15 };
const HAIRS = [[0,0,0], [50,46,45], [64,49,39], [76,54,40], [90,54,36], [120,91,65], [147,115,79], [184,151,104], [148,76,40], [72,69,67], [120,117,113], [174,171,165], [184,167,134], [92,30,34], [152,108,116], [86,101,118]].map((c, i) => { const l = c.map(lin); return [...l, i ? .95-.45*Math.sqrt(lum(l)) : 0]; }); // fourth number: contrast between the strands, light hair has less. No hair is black (3 % of the light come back) and none is paper (white: the brightest strand 57 %)
/** colours of trousers, by number: 0 = as in the picture */
export const CLOTH = { own:0, denim:1, light:2, black:3, coal:4, grey:5, beige:6, sand:7, olive:8, navy:9, brown:10, white:11, wine:12, slate:13, green:14, rust:15 };
const CLOTHS = [[0,0,0], [54,65,86], [108,126,146], [20,20,23], [50,52,57], [112,114,117], [168,148,118], [136,121,94], [72,75,54], [27,33,48], [84,60,42], [214,212,204], [104,28,40], [96,112,130], [38,60,46], [150,78,48]].map(c => [...c.map(lin), 0]);
/** skins, by number (K.look): 0 = as in the picture. The middle of this city is olive */
export const SKIN = { own:0, fair:1, light:2, olive:3, tan:4, brown:5, dark:6, deep:7 };
// as measured under white light (the light and the dark skin of a colour card lie at 194,150,130 and 115,82,68): brighter ones burn out in the sun of Tel Aviv
const SKINS = [[0,0,0], [210,166,143], [198,153,125], [180,137,106], [155,112,83], [128,89,66], [96,64,48], [70,47,38]].map(c => [...c.map(lin), 0]);
/** how the legs are dressed; whatever is cut off shows the skin. pads: warm-up trousers with a cuff */
export const LEGS = { own:0, slim:1, leggings:2, pads:3, wide:4, shorts:5, short:6, crop:7 };
/** shoes: sock = a white one that shows, slides and flops are bare feet */
export const SHOES = { own:0, white:1, black:2, grey:3, boots:4, sandals:5, flops:6, sock:7, beige:8, navy:9, red:10, slides:11 };
/** pattern of the upper garment, in a second colour (CLOTH) */
export const PATTERN = { open:7, puffer:8, tank:9, none:0, stripes:1, wide:2, block:3, raglan:4, side:5, batik:6 };
export const BEARD = { own:0, stubble:1, moustache:2, goatee:3, short:4, full:5, long:6 };
/** the number of the colour that comes closest; T = HAIR or CLOTH, c = sRGB 0-255 */
export const nearest = (T, c) => { const L = T === HAIR ? HAIRS : CLOTHS, q = (c || [60,50,40]).map(lin); let b = 1, e = 1e9; for (let i = 1; i < (T === HAIR ? 12 : L.length); i++) { const d = L[i].slice(0, 3).reduce((s, v, k) => s+(Math.cbrt(v)-Math.cbrt(q[k]))**2, 0); if (d < e) { e = d; b = i; } } return b; };
/** look of a person -> the four numbers. head: number of another head (Bodies.heads), hide: 1 no loose hair, 2 pressed flat under a hat; bald 0-3, sides 0-3 (short, shaved, all short), vol 0-3 (flat .. big), beard, grey 0-2 (beard only: grey, white); age, belly, muscle, stoop, heavy (face) 0..1; pants; scarf, blouse: only for the woman with a covered head, three cloths by number (CLOTH); skin, legs, shoes, curl 0-3; print 0-63 (assets/chars/prints_*.webp: 1-31 on the chest, from 32 on the same pictures large on the back), pattern and its colour col2 */
export const pack = (o, L = [0,0,0,0]) => { const q = (v, n = 15) => Math.round(clamp(v || 0)*n); L[0] = (o.head || 0)+64*(o.hide || 0)+256*(o.bald || 0)+1024*(o.sides || 0)+4096*(o.beard || 0)+32768*(o.grey || 0)+131072*(o.vol || 0)+524288*(o.curl || 0); L[1] = q(o.age)+16*q(o.belly)+256*q(o.muscle)+4096*q(o.stoop)+262144*q(o.heavy, 3); L[2] = (o.pants || 0)+16*(o.scarf || 0)+256*(o.blouse || 0)+4096*(o.skin || 0)+32768*(o.legs || 0)+262144*(o.shoes || 0); L[3] = (o.print || 0)+64*(o.pattern || 0)+1024*(o.col2 || 0)+16384*(o.ink || 0); return L; };
export const uniforms = V4 => ({ uHr:{ value:HAIRS.map(c => new V4(...c)) }, uPal:{ value:CLOTHS.map(c => new V4(...c)) }, uSk:{ value:SKINS.map(c => new V4(...c)) } });
// uLy, a table: x = figure (0..63) or 63 + number of a head; row 0 colour of the skin, brightness of the hair on the head; row 1 for a figure brightness of loose hair, trousers, shoes, 1 = woman; for a head its layer, shift of the picture, 0, 1 = woman
// uMo, pictures in the layout of a head: 0 old man, 1 old woman, 2 long beard, 3 heavy face (metres), 4 regions: r = lost first when hair gets thin, g beard, b moustache and chin, a scalp
/** where a point lies on the arm in the resting pose: along it from the shoulder, across, and the middle line (across, z) */
const ARM = `vec4 armAt(vec3 p,float fem){ vec2 dr=mix(vec2(.703,-.711),vec2(.743,-.669),fem),q=vec2(abs(p.x),p.y)-mix(vec2(.21,1.428),vec2(.172,1.38),fem),e=vec2(dot(q,dr),dot(q,vec2(-dr.y,dr.x))); float k=smoothstep(.10,.38,e.x); return vec4(e,mix(mix(-.034,-.012,fem),0.,k),mix(-.018,mix(-.066,-.020,smoothstep(.26,.38,e.x)),fem)); }
`;
const HEM = `float hemY(int lg,float fem){ return lg==5?mix(.485,.53,fem):lg==6?mix(.62,.735,fem):lg==7?.165:0.; }
`;
/** changes a vertex in the resting pose */
export const LOOK_VS = /* glsl */`
attribute vec4 aU; uniform highp sampler2D uLy; uniform highp sampler2DArray uMo; uniform vec4 uSk[8]; flat varying vec4 vU,vS; varying vec3 vBp;
// a bare leg: half width and depth, and where its middle is, every ten centimetres from the ground (man; a woman is a little slimmer and stands with the ankle further back)
const float LX[10]=float[10](.036,.034,.037,.050,.058,.055,.064,.074,.086,.100),LZ[10]=float[10](.060,.046,.043,.057,.066,.063,.075,.089,.106,.130),CX[10]=float[10](.124,.120,.113,.108,.105,.101,.096,.092,.089,.088),CM[10]=float[10](-.004,-.006,-.018,-.013,-.005,.009,.014,.018,.016,.012),CF[10]=float[10](-.045,-.050,-.060,-.059,-.053,-.033,-.022,-.015,-.014,-.024);
${HEM}${ARM}void cloth(inout vec3 p,vec3 n,int pa,float fem){ vec4 a=armAt(p,fem); bool arm=a.x>0.&&a.y>-.11; if(pa==8) p+=n*(arm?.009:.014)*smoothstep(.90,1.,p.y+(arm?1.:0.)); else if(pa==9&&arm){ float f=1.-.18*smoothstep(0.,.05,a.x); vec2 dr=mix(vec2(.703,-.711),vec2(.743,-.669),fem),r=mix(vec2(.21,1.428),vec2(.172,1.38),fem)+dr*a.x+vec2(-dr.y,dr.x)*(a.z+(a.y-a.z)*f); p=vec3(p.x<0.?-r.x:r.x,r.y,a.w+(p.z-a.w)*f); } }
void legShape(inout vec3 p,int lg,float fem){ float t=clamp(p.y*10.,0.,8.99),f=fract(t); int i=int(t); vec2 r=vec2(mix(LX[i],LX[i+1],f),mix(LZ[i],LZ[i+1],f))*mix(1.,.93,fem),c=vec2(sign(p.x)*mix(CX[i],CX[i+1],f),mix(mix(CM[i],CM[i+1],f),mix(CF[i],CF[i+1],f),fem)),d=p.xz-c;
  if(lg==4) d*=1.+.26*smoothstep(.82,.40,p.y); else { float y0=hemY(lg,fem),m=lg==1?.013:lg==2?.004:lg==3?mix(.004,.030,smoothstep(.115,.20,p.y)):p.y<y0-.012?.0015:lg==7?.015:9.,e=length(d/(r+m)); if(e>1.) d/=e; else if(lg==5||lg==6) d*=1.+.10*smoothstep(y0+.12,y0,p.y); }
  p.xz=c+d; }
vec3 moOff(vec2 h,float l){ return (textureLod(uMo,vec3(h,l),0.).rgb-.50196)*.1275; }
void lookShape(inout vec3 p,inout vec3 n,float part){
  vU=aU; vBp=p; int a=int(aU.x+.5),b=int(aU.y+.5),z=int(aU.z+.5),lg=(z>>15)&7,fo=(z>>18)&15; float fem=texelFetch(uLy,ivec2(int(mod(aK.z,64.)+.5),1),0).w; vS=vec4(vec3(mod(aK.y,10.)),floor(aK.z*.015625+.001)+16.*fem+32.*mod(aK.z,64.)); if(part==2.&&lg>0&&p.y<.86&&abs(p.x)<.30) legShape(p,lg,fem); if(part==5.&&(fo==5||fo==6||fo==11)) p.y=min(p.y,mix(.088,.030,smoothstep(-.01,.10,p.z+.03*fem))); if(part==1.&&aU.w>511.5) cloth(p,n,(int(aU.w+.5)>>6)&15,fem); if(a==0&&b==0) return;
  float hy=mix(1.587,1.522,fem),hz=mix(.022,-.046,fem),ax=abs(p.x); vec3 C=vec3(0.,hy+.10,hz),E=mix(vec3(.086,.116,.106),vec3(.088,.120,.110),fem);
  if(part==7.){
    vec2 h=vec2(clamp(aUv.x*2.-1.,0.,1.),aUv.y*1.28); vec4 rg=textureLod(uMo,vec3(h,4.),0.); float ag=float(b&15)/15.,hv=float((b>>18)&3)/3.; int bd=(a>>12)&7,vo=(a>>17)&3,ba=(a>>8)&3,si=(a>>10)&3;
    if(ag>0.) p+=moOff(h,fem)*ag*1.25; if(hv>0.) p+=moOff(h,3.)*hv; if(bd==6) p+=moOff(h,2.); else if(bd>=4) p+=n*rg.g*(bd==5?.010:.005);
    int cu=(a>>19)&3; float up=smoothstep(hy+.03,hy+.10,p.y); if(cu>0){ vec3 k=p*vec3(62.,58.,66.); p+=n*rg.a*(.35+.65*up)*float(cu)*(.0055+.0050*sin(k.x+sin(k.y*1.3)*1.6)*sin(k.z+k.y*.7)); } if(vo>0) p+=n*rg.a*(vo==1?-.004:vo==2?.013:.030)*(.35+.65*up); if(ba>0||si>1){ float k=ba==3||si==3?1.:ba==0?0.:smoothstep(ba==1?.72:.34,ba==1?.88:.50,rg.r); vec3 d=(p-C)/E; float r=length(d); if(r>1.) p=mix(p,C+d/r*E,k*rg.a*up*.85); }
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
void lookPart(){ int ly=int(vK.z+.5),hd=int(aU.x+.5)&63,ti=(int(aU.z+.5)>>12)&7; vec4 me=texelFetch(uLy,ivec2(ly,1),0),sk=texelFetch(uLy,ivec2(ly,0),0); if(ti>0) vS.rgb=uSk[ti].rgb*mix(1.,vS.x,.45)/max(sk.rgb,vec3(.008)); if(vPt==2.) vK.w=me.y; else if(vPt==3.&&aU.z>15.5) vK.w=me.z; else if(vPt==4.) vK.w=me.x; else if(vPt==5.) vK.w=me.z; else if(vPt==7.){ vK.w=sk.w; if(hd>0){ vec4 h0=texelFetch(uLy,ivec2(63+hd,0),0),h1=texelFetch(uLy,ivec2(63+hd,1),0); vK.z=h1.x; vBu.x+=h1.y; vK.w=h0.w; vS.rgb*=sk.rgb/h0.rgb; } } }
`;
/** where a head hangs further forward than the skeleton says (bent back), for things worn on it */
export const stoopOff = L => ((L[1] >> 12) & 15)/15;
/** the colour of a point. c = picture, linear; out: skin 0..1, hair 0..1, m = share of the tint. With BAKE hair and trousers come out grey, their colour is chosen later */
export const LOOK_FS = /* glsl */`
uniform sampler2DArray uAv; uniform highp sampler2D uLy; uniform highp sampler2DArray uMo; uniform vec4 uHr[16],uPal[16]; uniform vec3 uHl; flat varying vec4 vU,vS; varying vec3 vBp;
#define vBy vBp.y
${HEM}${ARM}const vec3 LU=vec3(.2126,.7152,.0722); float h21(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); } float vn(vec2 p){ vec2 i=floor(p),f=p-i; return mix(mix(h21(i),h21(i+vec2(1.,0.)),f.x),mix(h21(i+vec2(0.,1.)),h21(i+vec2(1.,1.)),f.x),f.y); }
vec3 hairCol(int k,float q){
#ifdef BAKE
  return vec3(.18)*min(pow(q,.6),1.7);
#else
  vec4 h=uHr[k]; return h.rgb*min(pow(q,h.w),1.9-.8*sqrt(dot(h.rgb,LU)));
#endif
}
// dyed hair (from pink on): the roots, single strands and everything at the nape (low) keep the natural colour, so it never is one flat colour
vec3 dyed(int k,float q,vec2 u,float low){ vec3 c=hairCol(k,q); if(k<14) return c; float w=(.30+.70*smoothstep(.22,.80,q*(.62+.76*vn(vec2(u.x*260.,u.y*14.)))))*(.80+.20*vn(vec2(u.x*19.+7.,u.y*11.)))*(1.-.92*low); return mix(hairCol(2,q)*1.15,c,w); }
vec3 bare(){ float n=vn(vBp.xy*vec2(70.,24.)+vBp.z*40.); return vS.rgb*texelFetch(uLy,ivec2(int(vK.z+.5),0),0).rgb*(.90+.16*n); }
// feet: 1-4, 8-10 shoes of a colour with a light sole, 5, 6, 11 the skin with straps
vec3 shoe(int k,float q,inout float skin){ float g=min(pow(q,.55),1.7),x=abs(vBp.x)-.118,z=vBp.z+.03*step(15.5,mod(vS.w,32.)); if(k==5||k==6||k==11){ float s=k==11?step(abs(z-.055),.040):k==5?max(step(abs(z-.095),.013),max(step(abs(z-.030),.011),step(.060,vBp.y)*step(vBp.y,.078))):step(abs(abs(x)-(.115-z)*.46),.0065)*step(z,.118)*step(.0,z); if(vBp.y<.016||s>.5) return k==6?vec3(.02,.024,.03):k==11?vec3(.03):vec3(.075,.040,.020); skin=1.; return bare()*(z>.115?.80+.35*step(.22,abs(fract(x*62.)-.5)):1.); }
  vec3 c=k==1||k==7?vec3(.62,.61,.58):k==2?vec3(.017):k==3?vec3(.16,.165,.17):k==4?vec3(.075,.040,.022):k==8?vec3(.42,.34,.24):k==9?vec3(.022,.035,.08):vec3(.30,.03,.03); if(k!=4&&vBp.y<.024) return vec3(.55,.54,.50)*(k==2?.10:1.); if(k==4&&abs(vBp.z+.02)<.022&&vBp.y>.05) return vec3(.02)*g; return c*g; }
// tattoos: 1 the right forearm, 2 the left arm, 3 both
void ink(inout vec3 c,int k){ float fem=step(15.5,mod(vS.w,32.)); vec4 a=armAt(vBp,fem); if(a.y<-.11||a.x<(k==1?.235:.045)||a.x>.40||k==1&&vBp.x>0.||k==2&&vBp.x<0.) return; vec2 u=vec2(atan(vBp.z-a.w,a.y-a.z)*.15915+.5,(a.x-.045)/.36); vec4 q=textureLod(uAv,vec3((float(vBp.x>0.?2:3)+u.x)*.25,u.y*.5,uHl.z+3.),clamp(log2(max(length(dFdx(vBp)),length(dFdy(vBp)))*850.),0.,5.)); c=mix(c,c*vec3(.10,.13,.15),q.a*.85*smoothstep(.40,.385,a.x)); }
float gHr=0.; // hair painted on a head: how much its strands shine
vec3 figure(vec4 tx,out float skin,out float hair,out float m){
  vec3 c=tx.rgb; float L=dot(c,LU),q=L/max(vK.w,.003); skin=0.; hair=0.; m=0.; int hk=int(mod(vS.w,16.)+.5),zz=int(vU.z+.5),lg=(zz>>15)&7,fo=(zz>>18)&15;
#ifdef BAKE
  hk=2;
#endif
  if(vK.w<.0001) hk=0;
  if(vPt==1.||vPt==3.){ m=clamp((1.-tx.a)*2.,0.,1.); int k=zz&4095; if(k>15){ float hem=.885+.012*sin(vBu.x*90.); k=vPt==3.?(k>>4)&15:vBy>hem?k>>8:k&15; c=mix(c,uPal[k].rgb*min(pow(q,.85),1.8)*(vPt==1.?vBy<.36?.45:1.-.35*smoothstep(hem-.05,hem-.004,vBy)*step(vBy,hem):1.),m); m=0.; }
    if(vPt==1.&&((int(vU.w+.5)>>6)&15)==9){ vec4 a=armAt(vBp,step(15.5,mod(vS.w,32.))); float fm=step(15.5,mod(vS.w,32.)),e=max(a.y>-.11?a.x-.004:-1.,vBy>mix(1.325,1.275,fm)?abs(vBp.x)-mix(.170,.143,fm)-.10*max(0.,vBy-mix(1.41,1.36,fm)):-1.); if(e>0.){ skin=1.; m=0.; c=bare()*mix(.5,1.,smoothstep(0.,.016,e)); int k=(int(vU.w+.5)>>14)&3; if(k>0) ink(c,k); } } } // scarf, blouse, long skirt, bare shoulders
  else if(vPt==2.){ m=clamp((1.-tx.a)*2.,0.,1.); int k=zz&15;
#ifdef BAKE
    if(vK.w>.0001){ c=vec3(.18)*min(pow(q,.6),1.9); hair=1.; m=0.; }
#else
    if(k>0&&vK.w>.0001){ c=uPal[k].rgb*min(pow(q,lg==2?.22:lg==3?.42:.6),1.9); m=0.; }
#endif
    if(lg>4){ float e=hemY(lg,step(15.5,mod(vS.w,32.)))-vBy; if(e>0.){ float so=fo==7?.245:fo>0&&(fo<4||fo>7)&&fo!=11?.150:0.; skin=1.; hair=0.; m=0.; c=vBy<so?vec3(fo==2?.02:.66)*(.86+.14*sin(vBy*900.)):bare(); c*=mix(.42,1.,smoothstep(0.,.045,e)); if(vBy<so) skin=0.; } else c*=mix(.72,1.,smoothstep(.0,.007,abs(e+.016))); }
    if(lg==3&&vBy<.135) c*=.80+.20*sin(atan(vBp.z+.02,abs(vBp.x)-.118)*46.);
  }
  else if(vPt==5.&&fo>0){ c=shoe(fo,q,skin); }
  else if(vPt==0.){ skin=1.; c*=vS.rgb; int k=(int(vU.w+.5)>>14)&3; if(k>0) ink(c,k); }
  else if(vPt==4.){ hair=1.; c=hk>0?dyed(hk,q,vBu*vec2(2.,1.28),step(15.5,mod(vS.w,32.))*.8*smoothstep(1.605,1.665,vBy)):c*(.7+.5*vS.x); }
  else if(vPt==7.){
    vec2 u=vec2(vBu.x*2.-(vBu.x<.5?0.:1.),vBu.y*1.28); float h=clamp((1.-tx.a)*2.684,0.,1.); vec4 rg=texture(uMo,vec3(u,4.)); int a=int(vU.x+.5),b=int(vU.y+.5),hd=a&63,ba=(a>>8)&3,si=(a>>10)&3,bd=(a>>12)&7,bc=(a>>15)&3,cu=(a>>19)&3; float ag=float(b&15)/15.,fem=step(15.5,mod(vS.w,32.)); vec3 sk=c*vS.rgb;
    if(hd>0&&u.y>.76){ int ly=int(vS.w*.03125+.001); vec3 own=texture(uAv,vec3(.5+u.x*.5,vBu.y,float(ly))).rgb; sk=mix(sk,own*vS.rgb*texelFetch(uLy,ivec2(63+hd,0),0).rgb/max(texelFetch(uLy,ivec2(ly,0),0).rgb,vec3(.02)),smoothstep(.77,.86,u.y)); h*=1.-smoothstep(.80,.88,u.y); } // the neck stays the own one
    if(ag>0.) sk*=pow(texture(uAv,vec3(u.x*.5+.5*fem,vBu.y,uHl.x)).rgb*4.67,vec3(ag*1.2*(1.-smoothstep(.80,.92,u.y))));
    // bald = hairs are missing (the crown first), cut = they are clipped short and the skin shines through everywhere: the sides, or all; behind the ear and down the neck clipped sides fade out and colour stops at the hair line
    float gone=ba>0?smoothstep(-.10,.10,rg.r-(ba==1?.80:ba==2?.42:-1.))*smoothstep(.02,.25,rg.a):0.,cut=si==3?.22:si>0?(1.-smoothstep(.12,.50,rg.r))*(si==1?.30:.58)*smoothstep(.02,.25,rg.a):0.;
    { float bk=smoothstep(.28,.31,abs(u.x-.5)),t=u.y; if(si>1) cut=max(cut,bk*(si==2?smoothstep(.34,.54,t):smoothstep(.42,.60,t))); else if(si+ba>0) gone=max(gone,bk*(1.-rg.a)*smoothstep(.56,.68,t)); else if(hk>13) gone=max(gone,bk*(1.-rg.a)*smoothstep(.62,.72,t)); }
    // single hairs, one picture for all heads: long ones on its left half, short ones on the right. n = the order in which they fall out, st = light and shade between them. So a thin place shows skin between hairs, and every edge ends in them
    bool brow=u.y<.392&&u.y>.262&&abs(u.x-.5)<.20&&rg.a<.6,be=rg.a<.3&&u.y>.42&&!brow,own=hd==0||texelFetch(uLy,ivec2(63+hd,1),0).z<.5; vec4 sn=textureGrad(uAv,vec3(u.x*.5+((be?bd<2||bd==4:cut>.2)?.5:0.),vBu.y,uHl.y),dFdx(vBu),dFdy(vBu)); float n=clamp((sn.a-.4)*1.667,0.,1.),st=sn.r*4.67,w=.26; if(sn.a<.3){ n=.5; st=1.; }
    // skin between hairs lies in their shade (sk)
    if(own){ if(!brow){ sk=mix(sk,vS.rgb*texelFetch(uLy,ivec2(hd>0?63+hd:int(vK.z+.5),0),0).rgb,h); q=mix(1.,q,h); h=clamp((1.-texture(uAv,vec3(vBu,vK.z),2.5).a)*2.684,0.,1.)*(1.-smoothstep(.80,.88,u.y)*step(.5,float(hd))); } st=mix(1.,st,.55); } // the picture of a figure has hair painted into it and a hard border
    h*=1.-gone; if(!brow) sk*=1.-(be?.30:.55)*h; if(be) h=clamp(h*(1.15+.9*(.5-n)),0.,1.); else if(!brow) h=smoothstep(n-w,n+w,h*(1.+2.*w)-w)*clamp(1.-cut*(.5+n),0.,1.); int bk=brow&&hk>10?(hk==11?10:hk==12?6:2):hk; q*=st; c=mix(sk,hk>0?dyed(bk,brow?min(q,1.2):q,u,smoothstep(.33,.47,u.y)):c,h); hair=h; if(cu>0&&h>.02){ float k=vn(u*vec2(118.,96.)+vn(u*vec2(60.,52.))*2.2); k=abs(k*2.-1.); c*=mix(1.,.42+1.10*k,h*min(rg.a*1.5,1.)*(.5+.17*float(cu))); }
    if(bd>0){ float r=max(rg.g,rg.b),v=bd==2?rg.b*(1.-smoothstep(.60,.64,u.y)):bd==3?rg.b:bd==4?r*.94:r,wb=bd==4?.34:.20; v=bd==1?clamp(r*.42*(1.15+1.2*(.5-n)),0.,1.):smoothstep(n-wb,n+wb,v*(1.+2.*wb)-wb); int k=bc==1?10:bc==2?11:hk>0?(hk>11?2:hk):2; c=mix(c,hairCol(k,st),v); hair=max(hair,v); }
    gHr=hair*min(st,1.6);
    skin=1.-hair;
  }
  return c;
}
// what is printed on the upper garment: g = light and shade of the cloth. Prints 1-31 on the chest, from 32 on large on the back and small above the heart
vec3 printed(vec3 c,float g,float m){ int w=int(vU.w+.5); if(w==0||m<.05||vPt!=1.) return c; int pr=w&63,pa=(w>>6)&15; float fem=step(15.5,mod(vS.w,32.)),ax=abs(vBp.x); vec2 sh=vec2(ax,vBy)-mix(vec2(.21,1.428),vec2(.172,1.38),fem),dr=mix(vec2(.703,-.711),vec2(.743,-.669),fem); float s=dot(sh,dr); bool arm=s>0.&&dot(sh,vec2(-dr.y,dr.x))>-.11;
  if(pa==7){ if(!arm&&vBp.z>-.03*fem){ float e=ax-mix(.036,.064,smoothstep(1.44,1.08,vBy))-.005*sin(vBy*21.+sign(vBp.x)*1.3); c=mix(c,uPal[(w>>10)&15].rgb*mix(1.,g,.4)*mix(.42,1.,smoothstep(0.,.020,-e)),(1.-smoothstep(-.0015,.0015,e))*m); c=mix(c,vec3(.12),step(abs(e-.005),.0024)*m*.75); } } // open over a shirt
  else if(pa==8){ float t=fract(arm?.5-s*15.:vBy*15.6),z=arm||vBp.z<0.?1.:smoothstep(.002,.005,ax); c*=mix(.44,1.16,smoothstep(0.,.5,t))*mix(1.,.5,smoothstep(.88,1.,t))*(.93+.14*vn(vec2(vBp.x*70.+vBp.z*50.,vBy*24.)))*mix(.35,1.,z); } // quilted
  else if(pa>0&&pa<7){ vec3 k=uPal[(w>>10)&15].rgb*g; float t=arm?s:vBy,e=pa==1?step(.62,fract(t*31.)):pa==2?step(.5,fract(t*9.5+.2)):pa==3?(arm?step(s,.10):step(mix(1.27,1.22,fem),vBy)):pa==4?(arm||ax>.150?1.:0.):pa==5?(arm?step(abs(dot(sh,vec2(-dr.y,dr.x))-.020),.013):0.):smoothstep(.35,.65,vn(vec2(atan(vBp.x,vBy-1.22)*2.6+length(vBp.xy-vec2(0.,1.22))*26.,length(vBp.xy-vec2(0.,1.22))*7.))); c=mix(c,k,e*m); }
  if(pr>0&&!arm&&ax<.17){ bool back=vBp.z<-.02; int t=pr-1; vec2 u=(vec2(back?-vBp.x:vBp.x,vBy)-vec2(0.,mix(back?1.285:1.265,back?1.235:1.205,fem)))/mix(back?.30:.25,back?.265:.215,fem); if(pr>31){ t=pr-32; if(!back) u=(vec2(vBp.x,vBy)-vec2(.075,mix(1.335,1.262,fem)))/.085; } else if(back) return c; u+=.5; if(u.x>.01&&u.x<.99&&u.y>.01&&u.y<.99){ vec4 q=textureLod(uAv,vec3((float(t&3)+u.x)*.25,(float((t>>2)&1)+1.-u.y)*.5,uHl.z+float(t>>3)),max(0.,log2(max(fwidth(u.x),fwidth(u.y))*256.))); c=mix(c,q.rgb*min(g,1.3),clamp((q.a-.04)*1.05,0.,1.)*m); } }
  return c; }
`;
// ------------------------------------------------------------------ who looks how
const COVER = /beanie|hood_up|cap|helmet|hijab/, MEN = [[1,.34],[2,.41],[3,.14],[4,.03],[5,.03],[6,.02],[7,.01],[8,.02]], WOMEN = [[1,.24],[2,.31],[3,.19],[4,.08],[5,.06],[6,.04],[7,.05],[8,.01],[12,.005],[13,.015]], from = (L, v) => { v *= L.reduce((s, e) => s+e[1], 0); for (const e of L) if ((v -= e[1]) <= 0) return e[0]; return L[0][0]; };
export const covered = av => COVER.test(av.tags.join());
/** a colour of hair that suits this figure; u, v = random numbers 0..1, old = grey is common */
export const hairOf = (av, u, v, old = av.tags.includes('older'), skin = 0) => { if (!av.hair) return 0; if (u < (old ? .42 : .06)) return u > .08 && u < .12 ? v < .28 ? HAIR.grey : HAIR.pepper : v < .24 ? HAIR.white : v < .60 ? HAIR.grey : HAIR.pepper; if (skin > 4 || !skin && av.cols.skin[0]+av.cols.skin[1]+av.cols.skin[2] < 270) return v < .7 ? 1 : 2; return skin === 4 ? v < .45 ? 1 : v < .9 ? 2 : 3 : from(av.sex === 'f' ? WOMEN : MEN, v); };
const SAME = /police/, LONG = /^male_adult_(01|06|09)$/, POOR = /^delivery_male/, SKULL = /female_adult_(01|04|06|08|13)|business_female|^male_adult_(04|17|18)|police/; // who keeps the own head, who never shows it (a picture with dark blotches), who keeps the loose hair because the scalp below has holes, and whose loose hair reaches the neck (no shaved sides)
const luma = SKINS.map(c => c[0]*.2126+c[1]*.7152+c[2]*.0722), any = (L, u) => L[Math.min(L.length-1, Math.floor(u*L.length))], words = s => (s || '').split(' ').filter(Boolean), by = (W, u) => { u *= W.reduce((a, b) => a+b, 0); let i = 0; while (i < W.length-1 && (u -= W[i]) > 0) i++; return i; };
/** number of a skin: figures with a dark face of their own stay dark */
export const skinOf = (av, u, W = SHARE) => { const c = av.cols.skin, y = c.map(lin).reduce((s, v, i) => s+v*[.2126,.7152,.0722][i], 0); if (y < .13) return u < .5 ? 0 : u < .8 ? 6 : u < .92 ? 7 : 5; if (y < .2) return u < .35 ? 0 : u < .55 ? 3 : u < .85 ? 4 : 5; return 1+by(W, u); };
/** the look of one more person. age 0 up to 25, 1, 2 from 55 on; r = random numbers; o = what is certain (fields of pack(); hair = number of a colour; hat = wears something on the head) -> { hair, look } */
export const lookFor = (B, av, age, r, o = {}) => {
  const f = av.sex === 'f', q = {}, cov = covered(av), H = B.heads[av.sex], own = av.tags.includes('older'), L = age === 2 ? H.filter(h => h.old || h.id !== av.id) : H.filter(h => !h.old), sk = q.skin = o.skin ?? skinOf(av, r()), yk = sk ? luma[sk] : B.lyA[av.i*4+1] || .3; let me = null;
  if (L.length > 3 && !SAME.test(av.id) && (r() < (age === 2 ? own ? .75 : .94 : own ? 1 : .90) || POOR.test(av.id))) { let b = 1e9; for (let k = 0; k < 4; k++) { const h = L[Math.floor((age === 2 ? r()**1.5 : r())*L.length)], d = Math.abs(h.y-yk)+(age === 2 && !h.old ? .05 : 0)+(h.nw ? 0 : .05)+r()*.10; if (d < b) { b = d; me = h; } } if (me.id !== av.id) { q.head = me.n; q.hide = f && !/_12$/.test(av.id) ? 0 : 1; } else me = null; }
  const bald = me ? me.bald : /bald|_14|_03/.test(av.tags.join()+av.id), hairy = me ? me.beard : /^male_adult_(04|05|17|20)|police_male|delivery/.test(av.id);
  if (age === 2) { q.age = .62+r()*.38; q.stoop = r()*r()*.9; q.belly = f ? r()*r()*.6 : r()*.75; q.heavy = r()*r(); } else if (age) { q.age = r()*r()*.45; q.belly = r()*r()*(f ? .35 : .6); q.heavy = r()*r()*.8; q.muscle = f ? 0 : r()*r()*.6; } else q.muscle = f ? 0 : r()*r()*.8;
  if (f) { if (!SKULL.test(av.id) && r() < [.08,.12,.36][age]) { q.hide = 1; q.vol = age === 2 ? 2 : 1+Math.floor(r()*2); } else if (r() < .15) q.vol = 2; }
  else { if (!cov && !SKULL.test(av.id)) { const u = r(); if (!bald) { if (age === 2) q.bald = u < .24 ? 1 : u < .56 ? 2 : u < .68 ? 3 : 0; else if (age) q.bald = u < .14 ? 1 : u < .24 ? 2 : u < .39 ? 3 : 0; else q.bald = u < .06 ? 3 : 0; } if (q.bald) q.hide = 1; else { const w = r(); q.sides = age === 2 ? w < .2 ? 1 : 0 : w < .26 ? 1 : w < (age ? .34 : .50) ? 2 : w < (age ? .44 : .58) ? 3 : 0; q.vol = q.sides === 3 ? 1 : r() < (age ? .05 : .12) ? 3 : r() < .2 ? 2 : 0; if (!me && LONG.test(av.id) && q.sides > 1) { q.sides = 1; q.vol = 0; } if (q.sides === 3) q.hide = 1; if (r() < (age === 2 ? .16 : .24)) { q.curl = 1+Math.floor(r()*3); q.vol = q.sides > 1 ? q.vol || 1 : Math.max(q.vol || 0, 2); } } if (o.cut && !bald && (age < 2 || r() < .4)) { const c = CUTS[o.cut] || {}; q.bald = q.sides = q.vol = q.curl = q.hide = 0; Object.assign(q, c); if (LONG.test(av.id) && !me && q.sides > 1) q.sides = 1; if (q.bald || q.sides === 3 || me) q.hide = 1; } }
    if (!hairy) { const u = r(), T = o.beards || [[.34,.04,.05,.15,.05],[.34,.04,.06,.20,.11],[.24,.12,.04,.12,.10]][age]; let s = 0; q.beard = 0; for (let k = 0; k < 5; k++) if (u < (s += T[k])) { q.beard = k+1; break; } }
    if (age === 2) q.grey = r() < .6 ? 2 : 1; else if (age && r() < .15) q.grey = 1; }
  if (av.tags.includes('hijab')) { const KIN = [0,1,2,3,3,5,6,6,8,1,10,5,12,2,14,15], t = (L, ...no) => { L = L.filter(k => !no.some(n => KIN[n] === KIN[k])); return L[Math.floor(r()*L.length)]; }; q.pants = t([3,3,4,4,9,9,10,8,13,12]); q.scarf = t([6,5,11,9,12,10,13,3,8,7], q.pants); q.blouse = t([11,6,5,13,7,2,14,9,4], q.pants, q.scarf); } else if (r() < .45) q.pants = f ? [3,1,9,4,3,10][Math.floor(r()*6)] : [1,1,3,4,8,7,9,6][Math.floor(r()*8)];
  const u = r(), v = r(), hair = o.hair ?? (age === 2 && f && u > .55 ? [HAIR.wine,HAIR.wine,HAIR.chestnut,HAIR.blond,HAIR.blond,HAIR.platinum,HAIR.dark,HAIR.black][Math.floor(v*8)] : !age && u < .035 && !hairy && !q.beard ? v < .5 ? HAIR.pink : HAIR.blue : hairOf(av, age === 2 ? u*(f ? .7 : .48) : age && u < (f ? .07 : .17) ? .1 : 1, v, true, q.skin)); Object.assign(q, o); if (o.hat) { q.vol = 1; if (!SKULL.test(av.id)) q.hide ||= 2; } return { hair, look:pack(q), age:q.age || 0 };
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
  add(f, x, z) { const e = { f, x, z }, k = x === undefined ? 0 : Math.floor(x/this.r)*8192+Math.floor(z/this.r), L = this.m.get(k) || this.m.set(k, []).get(k); L.push(e); if (x === undefined && L.length > 64) L.shift(); return e; } // in the street only the last ones count: light figures come and go without a word, and a list that grows makes every new one slower
  drop(e) { const L = this.m.get(0), i = L ? L.indexOf(e) : -1; if (i >= 0) L.splice(i, 1); }
  /** of up to twelve looks the one that is least like the neighbours */
  look(B, av, age, r, o, x, z) { const w = o?.wig ? wigOf({}, av, age, o, o.hat ? [['cap','head']] : [], r) : null; if (w) o = { ...o, ...bareHead(av) }; let b = null, bs = 1e9, bf; for (let k = 0; k < 12 && bs > .5; k++) { const q = lookFor(B, av, age, r, o), f = face(B, av, q), s = this.like(f, x, z); if (s < bs) { bs = s; b = q; bf = f; } } b.seen = this.add(bf, x, z); if (w) { b.wig = w; b.hair ||= av.hairOwn || 2; } return b; }
}
/** a look in words for somebody who stays the same person (television, neighbours): hair and beard by name, head = id of another figure, the rest as in pack() -> { hair, look } */
export const lookOf = (B, av, o) => { const h = o.head && B.heads[av.sex].find(e => e.id === o.head); return { hair:av.hair && o.hair ? HAIR[o.hair] : 0, look:pack({ ...o, head:h ? h.n : 0, beard:BEARD[o.beard] || 0, hide:av.sex === 'm' && (h || o.bald || o.sides === 3) && !SKULL.test(av.id) ? 1 : 0 }) }; };
const SUM = KINDS.map(k => Object.values(k.on).reduce((a, b) => a+b, 0)), open = (k, h) => !k.h || (k.h[0] < k.h[1] ? h >= k.h[0] && h < k.h[1] : h >= k.h[0] || h < k.h[1]);
/** how often a kind is seen with this figure now; office = among offices, age = already certain */
/** W = [table of a type, table of a place], each { kind: factor, '*': factor }, or nothing */
const much = (W, id) => { let f = 1; if (W) for (const T of W) if (T) f *= T[id] ?? T['*'] ?? 1; return f; }, TAB = new Map(), tab = s => { if (!s) return null; let t = TAB.get(s); if (!t) TAB.set(s, t = Object.fromEntries(s.split(' ').map(q => q.split(':')).map(([k, v]) => [k, +v]))); return t; };
/** the tables of data/street.js for somebody of the town: type = name in AS, area = row of AREAS or null */
export const whoIs = (type, area) => [tab(AS[type]), area ? tab(AT[area.id] || AT[area.is]) : null];
const often = (k, i, id, h, office, age, W) => { const e = k.on[id]; return !e || !open(k, h) || k.brand && !BRANDS.real || age !== undefined && !k.age[age] ? 0 : (k.w[office ? 1 : 0])*(W ? much(W, k.id) : 1)*(k.bare && (h < 9 || h > 16.5) ? .5 : 1)*(k.sex === 'f' ? 1.24 : 1)*(k.peak ? k.peak.some(q => h >= q[0] && h < q[1]) ? 1.8 : .55 : 1)*e/SUM[i]*(age === undefined ? 1 : k.age[age]/(k.age[0]+k.age[1]+k.age[2])); };
/** how often a figure is seen now among those who come here for this: all its kinds together, null = no kind knows it */
export const shareOf = (av, h, who, age) => { let s = 0, any = false; KINDS.forEach((k, i) => { if (k.on[av.id]) { any = true; s += often(k, i, av.id, h, false, age, who); } }); return any ? s : null; };
/** weights of the figures from the kinds of people (data/people.js, MIX): O keeps what no kind knows */
export const mixOf = (h, office, O) => { for (const id in O) if (KINDS.some(k => k.on[id])) O[id] = 0; KINDS.forEach((k, i) => { for (const id in k.on) O[id] = (O[id] || 0)+often(k, i, id, h, office); }); return O; };
/** a kind of person for this figure: null if it wears a uniform */
export const kindOf = (av, h, office, r, age, who) => { let s = 0; const W = KINDS.map((k, i) => { const w = often(k, i, av.id, h, office, age, who); s += w; return w; }); if (!s) return who ? kindOf(av, h, office, r, age) : null; return KINDS[by(W, r())]; };
const paint = (L, r) => { const c = L[by(L.map(e => e[0]), r())]; return [c[1]/255, c[2]/255, c[3]/255, 1]; }, bright = t => (t[0]*.3+t[1]*.59+t[2]*.11), DARKINK = new Set([1,3,6,9,12]), ANYINK = new Set([4,10,14,24,25]), fits = (n, dark) => { const t = n < 32 ? n-1 : n-32; return ANYINK.has(t) || DARKINK.has(t) !== dark; }, COLOURS = { tote:[[.78,.75,.68],[.12,.12,.13],[.40,.42,.32],[.62,.36,.26]], backpack:[[.07,.07,.08],[.12,.14,.20],[.24,.26,.20],[.30,.31,.33],[.36,.22,.16]], sling_bag:[[.05,.05,.06],[.05,.05,.06],[.22,.23,.17],[.35,.30,.24]], cap:[[.07,.07,.08],[.10,.13,.22],[.60,.57,.50],[.26,.28,.20]], beanie:[[.07,.07,.08],[.24,.25,.27],[.42,.20,.14],[.20,.24,.20]], bucket_hat:[[.62,.58,.46],[.10,.13,.22],[.74,.72,.66]], towel:[[.20,.42,.50],[.74,.50,.26],[.76,.74,.68]], yoga_mat:[[.38,.26,.44],[.16,.34,.36],[.12,.12,.14]], headscarf:[[.16,.18,.30],[.42,.18,.24],[.50,.44,.36],[.20,.34,.34]], handbag_worn:[[.07,.07,.08],[.34,.20,.12],[.54,.46,.36]] };
/** dresses p as this kind of person: cloth, look, hair, things */
/** what lies under such hair: no loose hair of the figure, a flat scalp */
const bareHead = av => ({ hide:/female_adult_08/.test(av.id) ? 0 : 1, vol:0, sides:0, bald:0, curl:0, cut:null });
/** hair that the figure itself does not have (data/street.js WIGS), or null */
const wigOf = (K, av, age, o, W, r) => {
  const f = av.sex === 'f', army = /soldier/.test(K.id || ''); if (K.brand || covered(av) || av.id.startsWith('police') || army && !f) return null; const on = W.find(w => w[1] === 'head')?.[0] || '', T = WIGS[K.wig || (army ? 'tied' : f ? 'f'+age : 'm'+age)]; if (K.id === 'black') return r() < .7 ? 'm_side' : null;
  if (!T || /scarf|helmet|kippah|hat_black/.test(on) || o.bald) return null; const dark = o.skin >= 6; let s = 0; const w = T.on.map(([n, v]) => { const c = /curl|afro|locks/.test(n) ? dark ? 2.4 : 1 : dark ? .35 : 1; v *= c; if (on && /bun|afro|m_curls|knot/.test(n) || SKULL.test(av.id) && /adult|knot|bun|low|afro/.test(n) || n === av.id) v = 0; s += v; return v; }); if (!s || r() >= T.p) return null; let t = r()*s; for (let i = 0; i < w.length; i++) if ((t -= w[i]) <= 0) return T.on[i][0]; return null;
};
/** x, z = where somebody of a crowd stands (nobody near has the same face); p.fix = the colour of the upper garment is given; o = what is certain */
export const dressAs = (g, p, K, F, r = g.people.r, x, z, o = {}) => {
  const B = g.bodies, av = p.av, f = av.sex === 'f', A = K.age, age = p.age ?? by(A, r()), sun = g.sky.hours > 7.5 && g.sky.hours < 17.3 && g.sky.rain < .1, T = [].concat(K.top || 'city'), k = p.k; if (K.skin) o.skin = skinOf(av, r(), K.skin);
  if (K.pants) o.pants = CLOTH[any(words(K.pants), r())] || 0; if (K.legs && av.cols.lum?.bottom) o.legs = LEGS[any(words(K.legs), r())] || 0; if (K.shoes) o.shoes = SHOES[any(words(K.shoes), r())] || 0; if (/_04$|_15$|delivery/.test(av.id) && f || /delivery/.test(av.id)) { o.shoes = 0; if (o.legs > 4) o.legs = 1; } if (o.legs > 4 && !o.shoes) o.shoes = 1; if (/female_adult_12|male_adult_01|sports|female_adult_15/.test(av.id)) { o.legs = o.legs === 2 ? 2 : 0; if (/_12|_01|sports/.test(av.id) && o.shoes > 4 && o.shoes !== 7) o.shoes = 1; } if (o.legs < 5 && (o.shoes === 6 || o.shoes === 11) && r() < .6) o.shoes = 1;
  if (K.cut) o.cut = any(words(K.cut), r()); if (K.beard) o.beards = K.beard.slice(1); if (K.black) o.hair = r() < .7 ? 1 : 2; if (K.dyed && r() < K.dyed) o.hair = any([14,15,13,12,14], r());
  if (K.id !== 'site' && !p.fix) { if (av.tintable && r() < (K.dye ?? .94)) k.tint = paint(TOPS[any(T, r())] || TOPS.city, r); if (K.top === 'olive' || K.top === 'white') { k.tint = paint(TOPS[K.top], r); if (K.id.startsWith('soldier')) o.pants = CLOTH.olive; } } const dark = !k.tint || bright(k.tint) < .42;
  if (K.pat && r() < K.pat[0] && (/open|puffer/.test(K.pat[1]) ? k.tint && !(K.pat[1] === 'open' && /_04|_18/.test(av.id)) : !/_04|_12|_05/.test(av.id))) { o.pattern = PATTERN[any(words(K.pat[1]), r())]; o.col2 = CLOTH[any(words(K.pat[2]), r())] || 11; if (o.col2 === 11 && !dark) o.col2 = 9; } if (K.print && k.tint && r() < K.print[0] && /_(16|09|06|20|18|08|17)$|sports/.test(av.id) && !/male_adult_08$/.test(av.id.replace('female_adult_08', ''))) { const L = K.brand || K.vest ? BRANDS.real || !K.vest ? K.print[1] : K.print[1].slice(0, 1) : K.print[1].filter(n => fits(n, dark)); if (L.length) { o.print = any(L, r()); if (o.pattern && o.pattern !== 5) o.pattern = 0; } } if (K.vest && k.tint) { o.pattern = PATTERN.raglan; o.col2 = CLOTH[any(words(K.vest), r())] || 5; }
  if (/male_adult_(16|09|17|08)$/.test(av.id) && !/^male_adult_(17|08)$/.test(av.id) && !/hood/.test(av.tags.join())) { if (K.tank && age < 2 && r() < K.tank) { o.pattern = 9; if (o.print > 31) o.print = 0; } if (K.ink && r() < K.ink*[1,.8,.12][age]) o.ink = 1+Math.floor(r()*3); } if (K.card && k.tint && !o.pattern && r() < K.card) o.print = r() < .6 ? 25 : 26;
  const W = []; for (const [n, at, c, when, col, off] of K.wear || []) { if (when === 'sun' && !sun || when === 'cold' && sun && r() < .6 || r() > c || W.some(w => w[1] === at) || at === 'head' && covered(av)) continue; W.push([n, at, off || null, any(col || COLOURS[n] || [null], r())]); if (at === 'head' && /cap|hat|beanie|scarf/.test(n)) o.hat = 1; } if (o.hat && o.cut && /big|wild|curls|full/.test(o.cut)) o.cut = 'short';
  if (!av.hair) return null; const wig = wigOf(K, av, age, o, W, r); if (wig && wig !== 'm_side') Object.assign(o, bareHead(av)); const q = F.look(B, av, age, r, o, x, z); if (wig) { k.wig = wig; q.hair ||= av.hairOwn || 2; } p.wear.push(...W); p.unsee = () => F.drop(q.seen); p.old = age; p.kind = K.id; k.hair = q.hair; k.look = q.look; if (age === 2) p.s *= .975; return q;
};
/** everybody who joins the street gets a look; g.dress in people.js */
export const dresser = (g, F = new Faces()) => { let at = -9; const D = p => { const av = p.av, r = g.people.r; if (p.state === 'crowd' || p.k.look) return; const K = kindOf(av, g.sky.hours, D.office, r, p.age, D.who); if (K && dressAs(g, p, K, F, r)) return; if (!av.hair) return; const u = r(), age = p.age ?? (av.tags.includes('older') ? u < .6 ? 2 : 1 : u < .10 ? 2 : u < .66 ? 1 : 0), q = F.look(g.bodies, av, age, r); p.unsee = () => F.drop(q.seen); p.old = age; p.k.hair = q.hair; p.k.look = q.look; if (age === 2) p.s *= .975; };
  /** how somebody looks who brings food, for whoever sits on a scooter or a bicycle: { k, wear, kind } with k as in people.js and the bag on the back; ten = 10bis instead of Wolt */
  D.courier = (av, ten = Math.random() < .3) => { const K = KINDS.find(k => k.id === (ten ? 'courier10' : 'courier')), q = { av, wear:[], s:1, k:{ girth:0, tone:.9+Math.random()*.2, tint:null, seed:Math.random() } }; dressAs(g, q, K, F, Math.random); q.unsee?.(); if (!q.wear.some(w => w[1] === 'head') && !covered(av)) q.wear.push(['helmet_bike','head',null,[.10,.11,.12]]); return { k:q.k, wear:q.wear, kind:K.id }; };
  /** the shares of the figures follow the hour; called now and then by people.js */
  D.hour = M => { if (Math.abs(g.sky.hours-at) > .4) { at = g.sky.hours; mixOf(at, false, M.street); mixOf(at, true, M.office); } }; return D; };
// ------------------------------------------------------------------ a crowd
const APART = /^(soldier|courier|guard|sweep|site|beach|shore|tourist)/, PUFFER = /^quilt/;
/** who comes to a gathering in the evening: the kinds of people of the street without uniforms, working and beach clothes; warm = not in winter */
export class CrowdDress {
  constructor(g, F, r, warm, h = 20) { this.g = g; this.F = F; this.r = r; this.warm = warm; this.h = h; this.L = KINDS.map(k => APART.test(k.id) || warm && PUFFER.test(k.id) ? null : { ...k, wear:[] }); this.W = new Map(); }
  kind(av, age) { const key = av.i*3+age; let w = this.W.get(key); if (!w) { let s = 0; const a = []; this.L.forEach((k, i) => { const v = k ? often(KINDS[i], i, av.id, this.h, false, age) : 0; if (v > 0) a.push([k, s += v]); }); this.W.set(key, w = { a, s }); } const t = this.r()*w.s; for (const e of w.a) if (t <= e[1]) return e[0]; return null; }
  /** tint = [r, g, b] 0-255 or null, own = it is a shirt of the gathering (otherwise the colours of the street, in winter), hat = a knitted hat -> { hair, look, wig, tint, age } */
  look(av, age, tint, own, hat, x, z) {
    const r = this.r, K = this.kind(av, age); if (!K) return { ...this.F.look(this.g.bodies, av, age, r, { hat, wig:1 }, x, z), tint }; const free = !own && (!this.warm || PUFFER.test(K.id)), p = { av, age, wear:[], s:1, fix:!free, k:{ tint:tint && !free ? [tint[0]/255, tint[1]/255, tint[2]/255, 1] : null } }, o = hat ? { hat:1 } : {};
    // on a cool evening the shirt of the gathering is worn under an open jacket as often as over the pullover
    if (own && tint && !this.warm && !/_04$|_18$/.test(av.id) && !covered(av) && r() < .5) { o.col2 = nearest(CLOTH, tint); p.k.tint = paint(TOPS.dark, r); }
    const q = dressAs(this.g, p, o.col2 ? { ...K, pat:null, print:null, card:0 } : own ? { ...K, pat:null, print:null, card:0 } : K, this.F, r, x, z, o); if (!q) return { hair:0, look:null, tint }; if (o.col2) q.look[3] = PATTERN.open*64+o.col2*1024; const t = p.k.tint; return { hair:q.hair, look:q.look, seen:q.seen, wig:p.k.wig || null, tint:t ? [t[0]*255, t[1]*255, t[2]*255] : null };
  }
}
/** hair in the pictures of far people (far.js): 0 only what is painted on the head, 1 long, 2 curls, 3 bob, 4 round and big, 5 knot on top, 6 tied low, 7 tail; for the pieces of hair and for the loose hair of the figures themselves */
export const FARHAIR = { f_waves:1, f_long:1, f_curls:2, f_bob:3, f_afro:4, f_bun:5, f_low:6, m_curls:2, m_locks:2, m_knot:5, female_adult_15:1 };
const OWNHAIR = { female_adult_12:7, female_adult_17:6, female_adult_15:1, female_adult_05:3 };
/** the number of the skin that comes closest to the own one of a figure */
const skinNo = av => av.sno ??= (() => { const c = av.cols.skin.map(lin), y = c[0]*.2126+c[1]*.7152+c[2]*.0722; let b = 1; for (let i = 1; i < 8; i++) if (Math.abs(Math.cbrt(luma[i])-Math.cbrt(y)) < Math.abs(Math.cbrt(luma[b])-Math.cbrt(y))) b = i; return b; })();
/** can the loose hair be taken off a figure for its picture? */
export const loose = av => av.sex === 'f' && !SKULL.test(av.id) && !covered(av) && !!av.hair;
/** all that a flat picture shows of a look, in one whole number: skin (3 bits), hair (3), beard (1), pattern of the upper garment (2: open, block, stripes), its second colour (4), legs (3), shoes (4) */
export const farLook = (av, l, wig) => { const sk = (l ? l[2]>>12&7 : 0) || skinNo(av), pa = l ? l[3]>>6&15 : 0, cu = wig ? FARHAIR[wig] || 0 : loose(av) && !(l && l[0]>>6&3) ? OWNHAIR[av.id] || 0 : 0, bd = av.sex === 'm' && l && (l[0]>>12&7) > 3 ? 1 : 0; return sk+8*cu+64*bd+128*(pa === 7 ? 1 : pa === 3 ? 2 : pa && pa < 7 ? 3 : 0)+(l ? 512*(l[3]>>10&15)+8192*(l[2]>>15&7)+65536*(l[2]>>18&15) : 0); };
