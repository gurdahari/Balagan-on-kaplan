// Dizengoff Center: boards of the houses and of every shop, and behind every shop front a painted room that is right from every side (one draw call for all 271).
// Near the player the real rooms of world/rooms take their place. Buildings: tools/landmarks/center*.py, shops: data/center.js, plan and sources: docs/CENTER.md
import { THREE, U } from '../render/shared.js';
import { hash, clamp } from '../core/util.js';
import { Signs, signsReady, marksReady, look, face } from './signs.js';
import { goodsReady, GOODS, goodsPicture } from './rooms/mat.js';
import { BRANDS } from '../../data/brands.js';
import { PLACE } from '../../data/rooms.js';
import { ORIGIN, SHOPS, TIMES } from '../../data/center.js';
import { wareOf } from '../../data/ware.js';
import { CenterIn } from './centerin.js';
export const H = 3;                                                          // height of the opening of a shop
/** what stands in the painted room: 0 racks and dolls, 1 shelves, 2 counter with kitchen, 3 tables, 4 glass cases, 5 chairs and mirrors, 6 frosted glass */
const LOOKS = { cinema:2, clothes:0, shoes:0, bags:0, sport:0, market:1, kiosk:1, nuts:1, sweet:1, wineshop:1, greens:1, pharm:1, health:1, books:1, toys:1, music:1, home:1, electro:1, print:1, pets:1, flowers:1, gallery:1, bikes:1, deli:1, falafel:2, shawarma:2, hummus:2, pizza:2, burger:2, asian:2, juice:2, gelato:2, bakery:2, street:2, cafe:3, rest:3, italian:3, grill:3, bar:3, wine:3, jewels:4, optic:4, cosmetics:4, locks:4 };
const GOOD = { market:'dry', kiosk:'bar', nuts:'snack', sweet:'bar', wineshop:'wine', pharm:'med', health:'med', books:'book', toys:'cereal', music:'record', home:'tub', electro:'ebox', print:'spine', pets:'pet_food', gallery:'art', cosmetics:'cream', shoes:'shoebox', sport:'shoebox', clothes:'fabric', bags:'fabric', deli:'can', greens:'can', flowers:'art', bikes:'ebox', laundry:'clean', tailor:'fabric', optic:'small', jewels:'small', hair:'cream', nails:'cream', phones:'phone', copy:'spine', library:'spine', clinic:'med', gym:'pet', bakery:'cereal' };
const FLOORS = ['#b9a88d', '#8f8a82', '#c9c2b4', '#a87f55', '#6e6a66', '#d8d3c8'], WALLS = ['#efeae0', '#f4f2ee', '#e6ddd0', '#dfe3e4', '#d9cfc0'];
const hx = s => Signs.hex(s);
/** hours of a shop by day, Sunday first: "9-22/9-14/17.9-23" = Sunday to Thursday / Friday / Saturday, x = closed, null = not given */
const times = t => { const [w, f, s] = t.split('/'), D = w.split(','), P = q => !q || q === 'x' ? [] : q.split('+').map(a => a.split('-').map(Number)); return [0,1,2,3,4].map(i => P(D[i] ?? D[0])).concat([f ? P(f) : null, P(s)]); };
/** opening without a door: middle and half width; the rest of the front is glass. The real room uses the same */
export const gapOf = u => { const r = hash(u.i, 21); return u.W > 6.4 ? [u.gx || 0, u.W > 10 ? 1.7 : 1.25] : u.gx !== undefined ? [u.gx, .92] : [(r < .5 ? -1 : 1)*(u.W/2-1.12-(u.W-u.w)/2), .92]; };
const VS = `attribute vec4 iA,iB,iC,iD,iE,iF,iG; varying vec3 vP; flat varying vec3 vE; flat varying vec4 vB,vC,vD,vF,vG,vH; void main(){ float s=sin(iA.w),c=cos(iA.w); vec3 l=vec3(position.x*iB.x,position.y*iB.w,0.); vP=l; vB=iB; vC=iC; vD=iD; vF=iE; vG=iF; vH=iG; vec3 e=cameraPosition-iA.xyz; vE=vec3(e.x*c-e.z*s,e.y,e.x*s+e.z*c);
 gl_Position=projectionMatrix*viewMatrix*vec4(iA.x+l.x*c,iA.y+l.y,iA.z-l.x*s,1.); }`;
const FS = `uniform sampler2D tG; uniform vec3 uLc,uFogCol; uniform float uNight,uTime,uIn; uniform vec4 uSet[176]; uniform vec2 uPic; varying vec3 vP; flat varying vec3 vE; flat varying vec4 vB,vC,vD,vF,vG,vH;
float h1(float p){ p=fract(p*.1031); p*=p+33.33; return fract(p*(p+p)); } float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 h3(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yxz+33.33); return fract((q.xxy+q.yzz)*q.zyx); }
float bx(vec3 o,vec3 i,vec3 c,vec3 h,out vec3 n){ vec3 a=(c-h-o)*i,b=(c+h-o)*i,l=min(a,b),m=max(a,b); float t=max(max(l.x,l.y),l.z); n=step(vec3(t-1e-4),l); return t>min(min(m.x,m.y),m.z)||t<0.?1e9:t; }
float gA,gD;
/** things on boards: u along the shelf, v up, both in metres; two = the second set of the shop. The size of the picture follows from the distance gD and the angle of one pixel gA */
vec3 goods(vec2 p,float s,float hh,float two){ float b=floor(vH.w/128.); int I=int((two>.5&&b>.5?b:vH.w-b*128.)*2.+.5); vec4 S=uSet[I],T=uSet[I+1]; if(T.z>0.) hh=T.z; float r=floor(p.y/hh),y=fract(p.y/hh),ww=hh*.90*uPic.x/uPic.y*S.z/max(S.w,.001),k=floor(p.x/ww),x=fract(p.x/ww),id=floor(k/(T.w>.5?1.:2.))+r*17.+s; vec3 wl=vD.rgb*.95; if(y<.06) return vG.rgb*.8; if(T.y<.5||y>.90||x<.04||x>.96) return T.w>.5?wl:vG.rgb*.22;
 float c=floor(h1(id)*T.y*.999); vec3 q=textureLod(tG,vec2(S.x+c*T.x+(x-.04)/.92*S.z,S.y+(1.-(y-.06)/.84)*S.w),log2(max(1.,S.w*uPic.y/(hh*.84)*gD*gA))-.35).rgb; return T.w>.5?q*wl:q; }
bool has(){ return uSet[int(mod(vH.w,128.)*2.+.5)+1].y>.5; }
vec3 cloth(float s){ vec3 c=h3(vec2(s,vD.w)); float l=h1(s+3.1); return l<.30?vec3(.03+.05*c.x):l<.52?vec3(.72+.12*c.x):l<.68?vec3(.09,.13,.24)*(.6+c.x):l<.80?vec3(.52,.40,.27)*(.7+.5*c.x):mix(vec3(dot(c,vec3(.33))),c,.75)*.62; }
void main(){ vec3 o=vP,d=normalize(vP-vE); d.z=min(d.z,-.002); vec3 i=1./(d+vec3(1e-6,1e-6,0.)); float W=vB.x,w=vB.y*.5,D=vB.z,Hh=vB.w,K=vC.w,sd=vD.w,lit=vG.w,t=1e9; vec3 c=vec3(0.),n; float ao=1.,em=0.;
 vec3 li=uLc*lit*uIn; float D0=distance(vP,vE); gA=max(fwidth(vP.y),1e-5)/D0; gD=D0; float gx=vH.x,gw=vH.y; bool gap=abs(vP.x-gx)<gw&&vH.z<.5; float ed=min(min(abs(abs(vP.x)-W*.5),abs(vP.x-gx+gw)),min(abs(vP.x-gx-gw),Hh-vP.y));
 if(ed<.035||(!gap&&vP.y<.09)||abs(vP.x)>w){ gl_FragColor=vec4(vF.rgb*li*.34+vF.rgb*uFogCol*.05,1.); }
 else if(K>5.5){ float g=smoothstep(.2,2.6,vP.y); gl_FragColor=vec4(mix(vD.rgb,vec3(.8),.5)*li*(.16+.26*g)*(.9+.1*h2(floor(vP.xy*220.))),1.); }
 else { vec3 A=vec3(-w,0.,-D),B=vec3(w,Hh+.25,0.); vec3 tt=(mix(A,B,step(vec3(0.),d))-o)*i; if(abs(o.x)>w) tt.x=1e9; t=min(tt.x,min(tt.y,tt.z)); vec3 q=o+d*t; float s=sd*91.; gD=D0+t;
  if(t==tt.y){ if(d.y>0.){ vec2 g=vec2(abs(fract(q.x/1.8+.5)-.5)*1.8,abs(fract(q.z/2.4)-.5)*2.4); float l=step(g.x,.09)*step(g.y,.75); c=vec3(.62); em=l*2.4; ao=.8; } else { vec2 g=abs(fract(q.xz/.6)-.5); c=vC.rgb*(.93+.10*h2(floor(q.xz/.6)))*(max(g.x,g.y)>.492?.8:1.); ao=1.05*(1.-.35*exp(-3.*min(w-abs(q.x),D+q.z))); } }
  else { bool bk=t==tt.z; float u=bk?q.x:q.z; c=vD.rgb*(.86+.14*smoothstep(0.,2.5,q.y)); ao=.78; float sh=step(.30,q.y)*step(q.y,bk?2.35:2.05);
   if(K<.5){ if(sh>.5){ float y=q.y; if(bk||h1(s+floor(u/1.7))>.35){ float r=fract((y-.3)/.95); c=r>.97?vG.rgb*.5:r<.10?vG.rgb*.2:cloth(floor(u*17.)+floor((y-.3)/.95)*7.+s)*(.55+.45*abs(sin(u*53.)))*(.72+.5*r); } } }
   else if(K<1.5) { if(sh>.5) c=goods(vec2(u,q.y-.3),s+(bk?0.:40.),.36,bk?0.:1.); } else if(K<2.5){ if(bk&&q.y>1.75&&q.y<2.55){ float m=floor(q.x/.95); vec2 f=vec2(fract(q.x/.95),(q.y-1.75)/.8); c=vF.rgb*.2; em=f.x>.04&&f.x<.96?1.:0.; c=mix(c,mix(vec3(.95,.93,.86),vec3(.10,.08,.07),step(.5,h1(s))),em); if(f.y<.72&&f.x>.12&&f.x<.62&&fract(f.y*8.)>.55) c=mix(c,vec3(.3,.28,.25),.8); if(f.x>.66&&f.x<.90&&f.y>.2&&f.y<.75) c=vec3(.62,.36,.14)*(.6+.8*h2(vec2(m,floor(f.y*4.)+s))); em*=.55; } else if(bk&&q.y>.9) c=vec3(.42,.43,.44)*(.8+.3*h2(floor(vec2(q.x*2.3,q.y*3.)))); }
   else if(K<3.5){ if(bk&&q.y>1.05&&q.y<2.3) c=goods(vec2(u,q.y-1.05),s,.42,0.)*.8; else if(!bk&&fract(u/2.2)>.3&&fract(u/2.2)<.75&&q.y>1.2&&q.y<1.95) c=h3(vec2(floor(u/2.2),s))*.5+.1; }
   else if(K<4.5){ if(q.y>.95&&q.y<2.2){ c=goods(vec2(u,q.y-.95),s,.42,bk?0.:1.)*.86+.12; em=.16; } else if(q.y<.9) c=vG.rgb*.7; } else if(has()){ if(q.y>.72&&q.y<2.12) c=goods(vec2(u,q.y-.72),s+(bk?0.:40.),.42,bk?0.:1.); } else { float f=fract(u/1.5); if(f>.12&&f<.88&&q.y>.9&&q.y<2.05) c=mix(vec3(.55,.60,.62),vD.rgb,.4)*(.8+.4*h2(floor(vec2(u*1.3,q.y*2.)))); } ao*=1.-.25*exp(-2.*q.y); }
  // furniture in the room
  vec3 C,h; float e; for(int j=0;j<5;j++){ float J=float(j),r=h1(s+J*3.7); bool on=true; C=vec3(0.,.5,-2.); h=vec3(.4);
   if(K<.5){ C=j==4?vec3((r-.5)*w*.6,.52,-D+1.1):vec3((j%2==0?-1.:1.)*w*.42,j<2?.38:.66,-1.9-floor(J*.5)*2.3); h=j==4?vec3(min(1.1,w*.5),.52,.3):j<2?vec3(min(.65,w*.26),.38,.42):vec3(min(.7,w*.28),.66,.27); on=C.z-h.z>-D+.3; }
   else if(K<1.5){ C=vec3((J-1.)*w*.62,.70,-1.6-(D-3.)*.5); h=vec3(min(.36,w*.12),.70,max(.4,(D-3.2)*.5)); on=j<3&&w>1.6&&(w>3.2||j==1||j>2); if(j==3){ C=vec3(w*(r<.5?-.55:.55),.5,-1.25); h=vec3(min(.8,w*.3),.5,.3); on=true; } }
   else if(K<2.5){ C=vec3(gx>0.?-w*.12:w*.12,.55,-min(2.2,D*.45)); h=vec3(w*.86,.55,.35); on=j==0; if(j==1){ C.y=1.24; h=vec3(w*.5,.14,.30); on=true; } if(j>1){ C=vec3((J-3.)*w*.55,.37,-1.0); h=vec3(.3,.37,.3); on=D>5.&&w>2.; } }
   else if(K<3.5){ C=vec3((J-1.)*w*.58,.37,-1.35-mod(J,2.)*1.1); h=vec3(.34,.37,.34); if(j>2){ C.x=(J-3.5)*w; C.z=-3.4; } if(j==4){ C=vec3(0.,.55,-D+1.25); h=vec3(w*.7,.55,.32); } }
   else if(K<4.5){ C=vec3((j%2==0?-1.:1.)*w*.55,.48,-1.5-floor(J*.5)*1.9); h=vec3(min(.5,w*.2),.48,.75); on=C.z-h.z>-D+.2; } else { C=vec3((j%2==0?-1.:1.)*w*.5,.42,-1.9-floor(J*.5)*1.9); h=vec3(.30,.42,.32); on=C.z-h.z>-D+.2; if(j==4){ C=vec3(0.,.52,-1.4); h=vec3(min(.9,w*.4),.52,.3); on=w>1.7; } }
   if(!on) continue; e=bx(o,i,C,h,n); if(e<t){ t=e; gD=D0+e; q=o+d*e; vec3 p=q-C; em=0.; float U=n.z>.5?p.x:p.z,V=q.y; ao=n.y>.5?1.05:n.z>.5?.74:.62; c=vG.rgb;
    if(K<.5){ if(j==4) c=vG.rgb*(n.y>.5?1.:.8); else if(j<2) c=n.y>.5?cloth(floor(p.x*4.)+floor(p.z*3.)*9.+J+s)*(.8+.3*step(.08,abs(fract(p.x*4.)-.5))):q.y>.62?cloth(floor(U*4.)+J+s):vG.rgb*.55; else c=q.y>1.27||q.y<.28?vec3(.16):cloth(floor(U*24.)+J*13.+s)*(.6+.4*abs(sin(U*75.))); }
    else if(K<1.5){ c=j==3?vF.rgb*(n.y>.5?.9:.75)+.03:n.y>.5?vG.rgb*.8:goods(vec2(U,V),s+J*7.,.35,1.); } else if(K<2.5){ c=j==0?(n.y>.5?vec3(.52,.50,.48):vG.rgb*(.8+.2*step(.12,abs(fract(p.x/.9)-.5)))):j==1?has()&&n.y<.5?goods(vec2(U,q.y-1.11),s,.26,0.):mix(vec3(.75),vec3(.72,.42,.16)*(.5+h2(floor(p.xz*9.))),.6):vec3(.46,.33,.21); if(j==1) em=.25; }
    else if(K<3.5){ c=j==4?vG.rgb*(n.y>.5?1.1:.7):n.y>.5?vec3(.50,.35,.22):vec3(.12); } else if(K<4.5){ c=q.y>.80?vec3(.72,.76,.78)*(.6+.6*h2(floor(p.xz*16.+p.y))):vD.rgb*.75; if(q.y>.8) em=.15; } else c=j==4?vG.rgb:vec3(.07)+vF.rgb*.25; } }
  // dolls in the window of a clothes shop, people as dark shapes farther in
  if(K<.5&&!gap&&D>3.){ float z=-.62,e2=(z-o.z)*i.z; vec3 p=o+d*e2; if(e2<t){ float s0=vP.x<gx-gw?-1.:1.,k=floor(p.x/.82),x=p.x-(k+.5)*.82,y=p.y-.16,r=h1(k+s*3.),a=abs(x+.015),b=0.; vec3 m=vec3(.78,.76,.72),cl=cloth(k*5.+s); float wd=y<.86?0.:y<1.02?.150:y<1.24?mix(.150,.112,(y-1.02)/.22):y<1.46?mix(.112,.178,(y-1.24)/.18):y<1.50?.12:0.; if(y>0.&&y<.88){ b=step(abs(a-.075),mix(.042,.066,y/.88)); m=r<.45?mix(m,cl,step(.06,y)):m; } if(wd>0.&&a<wd){ b=1.; m=cl; } if(y>.92&&y<1.45&&abs(a-.215+.03*(1.45-y))<.032){ b=1.; m=r>.6?cl:m; } if(r>=.45&&y>.42&&y<.98&&a<.145+.11*(.98-y)/.56){ b=1.; m=cloth(k*5.+s+1.); } if(length(vec2(x,(y-1.63)*.80))<.092||a<.042&&y>1.45&&y<1.58) { b=1.; m=vec3(.78,.76,.72); } if(y<0.&&y>-.10&&abs(p.x)<w) { b=1.; m=vG.rgb*.7; }
    if(b>.5&&h1(k*7.+s)<.86&&abs(p.x)<w-.2){ c=m; t=e2; ao=.86; em=0.; q=p; } } }
  vec3 L=c*(li*ao*mix(1.,.72,smoothstep(3.,14.,t))+em*uLc*lit*uIn*1.3+.010); L=mix(L,L*L*.6+L*.4,.15);
  if(!gap){ float f=pow(1.-abs(d.z),4.); L=L*.93+(uLc*uIn*.10+uFogCol*.10*(1.-uIn))*(.10+.9*f); float px=vP.x-gx,pw=(W*.5-abs(gx)-0.)*.5; if(h1(s+9.)<.34){ float cx=px<0.?(gx-gw-W*.5)*.5:(gx+gw+W*.5)*.5; vec2 p=(vP.xy-vec2(cx,1.5))/vec2(.60,.84)+.5; if(p.x>0.&&p.x<1.&&p.y>0.&&p.y<1.){ vec4 S=uSet[174],T=uSet[175]; L=texture2D(tG,vec2(S.x+floor(h1(s+px*0.+step(0.,px))*6.)*T.x+p.x*S.z,S.y+(1.-p.y)*S.w)).rgb*li*.62; } } }
  gl_FragColor=vec4(L,1.); }
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;
export class Center {
  constructor(g) {
    this.g = g; const L = this.L = g.landmarks.list.find(l => l.id === 'center'); if (!L) return; this.units = SHOPS.filter(r => r.length > 11).map((r, i) => this.unit(r, i)); this.stalls = SHOPS.filter(r => r.length < 12); this.by = new Map(this.units.map(u => [u.key, u])); for (const r of this.stalls) this.by.set(r[0], { key:r[0], he:r[4], en:r[5], sign:r[6], bg:r[7], fg:r[8], kind:r[3], real:true, item:r[10] });
    this.group = new THREE.Group(); this.group.name = 'center'; g.R.scene.add(this.group); this.t = 0;
    Promise.all([signsReady, marksReady]).then(() => this.boards()).catch(e => console.warn('center', e)); goodsReady.then(() => this.rooms()).catch(e => console.warn('center', e));
  }
  unit(r, i) { const [key, b, k, kind, he, en, sign, bg, fg, open, x, y, z, yaw, W, w, d, street, edge, item, gx] = r; return { i, id:9e6+i, key, b, k, kind, he, en, sign, bg, fg, open, x:x+ORIGIN[0], y:y+ORIGIN[2], z:z-ORIGIN[1], yaw, W, w, d, street, edge, item, gx, times:TIMES[key] && times(TIMES[key]), real:true, look:look({ he, en, real:true }) }; }
  /** the logo the shop shows on the Center's own page (item = its number there), or null */
  mark(u) { return u.item ? u.mark ??= face('c'+u.item) : null; }
  /** what stands on a board of w x h at P: the logo of the shop, the mark of the brand or the name in the colours of the house */
  name(S, P, u, w, h, st, o = {}) {
    const m = !o.row && !o.fg && this.mark(u); if (m) return S.mark(P, m, h, w-.10, st, hx(m.ink));
    const b = u.look ?? (u.he !== undefined ? look({ he:u.he, en:u.en, real:true }) : null), W = w-.16; if (b && !o.plain) { if (Signs.has(b.logo) || b.word) return S.mark(P, b, h, W, st, o.fg ? hx(o.fg) : hx(b.ink)); }
    let he = o.he ?? u.he, en = o.en ?? u.en; if (!BRANDS.real && u.real) { const q = PLACE[u.kind] || ['חנות', 'Shop']; he = q[0]; en = q[1][0].toUpperCase()+q[1].slice(1); } const fg = hx(o.fg || u.fg || '#ffffff'), s = o.sign || u.sign || 'both', f = o.font || 'heebo', two = s === 'both' && he && en && he !== en && h > .34, main = s === 'en' ? en || he : he || en;
    if (o.row && he && en) { S.text(P, f, he, W*.22, h*.30, h*.40, W*.46, fg, st); S.text(P, 'assistant', en, -W*.25, h*.30, h*.40, W*.42, fg, st); return; } S.text(P, HE.test(main) ? f : 'assistant', main, 0, two ? h*.44 : h*.27, h*(two ? .36 : .46), W, fg, st); if (two) S.text(P, 'assistant', en, 0, h*.14, h*.18, W, fg, st);
  }
  /** boards of the houses towards the street (meta.boards of the pack) and over the shops inside */
  boards() {
    const L = this.L, S = new Signs(), I = { A:new Signs(), B:new Signs(), M:new Signs() };
    for (const b of L.meta.boards || []) {
      const x = b.p[0]+L.x, y = b.p[1]+L.h, z = b.p[2]+L.z, w = b.w, h = b.h, P = [x, y, z, b.a, .10], u = b.key ? this.by.get(b.key) || { key:b.key, he:b.he, en:b.en } : { he:b.he, en:b.en };
      if (b.lev) { const red = hx('#e0141b'), o = [x, y, z, b.a, .10]; S.text(o, 'karantina', 'lev TEL AVIV', -w*.31, .28, 1.05, w*.36, red, 4); const c = Math.cos(b.a), s = Math.sin(b.a); S.board(x, y-.05, z, b.a, 1.9, 1.75, .12, hx('#101010'), 2); S.text([x, y, z, b.a, .15], 'icon', '♥', 0, .5, .8, 1.2, red, 4); this.heart(S, [x, y, z, b.a, .14], red); S.text(o, 'karantina', 'לב תל אביב', w*.31, .28, 1.05, w*.36, red, 4); continue; }
      if (b.be) { const p = hx('#6b2a86'); S.text(P, 'assistant', 'Be', -w*.36, .30, 1.0, 1.7, p, 4); S.text(P, 'heebo', 'בית מרקחת', w*.10, .86, .46, 4, p, 4); S.text(P, 'assistant', 'Pharmacy', w*.10, .22, .46, 4, p, 4); continue; }
      if (b.gate) { S.board(x, y, z, b.a, w, h, .08, hx('#6a1b4a'), 0); const q = [x, y, z, b.a, .092], white = [1,1,1]; S.text(q, 'heebo', 'דיזנגוף סנטר', w*.20, h*.52, h*.26, w*.5, white, 0); S.text(q, 'assistant', 'DIZENGOFF CENTER', w*.20, h*.18, h*.17, w*.5, white, 0); S.rect(q, -w*.30, h*.12, h*.76, h*.76, white, 0); S.text([x, y, z, b.a, .097], 'assistant', String(b.gate), -w*.30, h*.28, h*.44, h*.6, hx('#6a1b4a'), 0); S.text(q, 'heebo', 'שער', -w*.30+h*.82, h*.36, h*.22, h*.56, white, 0); continue; }
      const k = !b.row && !b.fg && this.mark(u) || (u.look ?? (u.he !== undefined && u.real ? look({ he:u.he, en:u.en, real:true }) : null)), bg = k?.sheet ? k.board : b.bg === null ? null : b.bg || k?.board || u.bg; if (bg) S.board(x, y, z, b.a, w, h, .08, hx(bg), b.st === 4 ? 2 : 0);
      this.name(S, bg ? [x, y, z, b.a, .092] : [x, y, z, b.a, .05], u, w, h, b.st ?? 0, b.en !== undefined || b.he !== undefined ? { he:b.he, en:b.en, fg:b.fg, font:b.font, sign:b.he && b.en ? 'both' : b.he ? 'he' : 'en', row:b.row, plain:b.key !== 'zara' && b.key !== 'castrow' || !b.key } : {});
    }
    for (const u of this.units) { if (u.street) continue; const s = I[u.b], c = this.mark(u) || u.look, bg = c?.board || u.bg, w = Math.min(u.W-.3, 6.5), h = .80, y = u.y+H-.10, x = u.x+Math.sin(u.yaw)*.06, z = u.z+Math.cos(u.yaw)*.06; s.board(x, y, z, u.yaw, w, h, .07, hx(bg), 0); this.name(s, [x, y, z, u.yaw, .082], u, w, h, 0);
      const m = this.mark(u); if (!m || !u.open) continue; const [gx, gw] = gapOf(u), W = u.W/2, a = gx-gw+W, b = W-gx-gw, p = a > b ? [(-W+gx-gw)/2, a] : [(gx+gw+W)/2, b]; if (p[1] < 1) continue;                       // once more on the glass beside the opening: letters white, a full mark on its ground
      const P = [u.x, u.y, u.z, u.yaw, .025], r = Signs.ratio(m.logo), q = Math.min(p[1]*.74, 1.7), k = Math.min(.50, q/r); if (m.thin) s.logo(P, m.logo, p[0], 1.62-k/2, k, q, 0, [.92,.92,.90], true); else { const e = m.field ? 0 : .07; s.rect(P, p[0], 1.62-k/2-e, k*r+2*e, k+2*e, hx(m.board), 0); s.logo([u.x, u.y, u.z, u.yaw, .032], m.logo, p[0], 1.62-k/2, k, q, 0); } }
    for (const b of ['A', 'B']) {                                // names of the stands in the open and the round signs on the railings
      const l = this.g.landmarks.list.find(l => l.id === 'center_'+b.toLowerCase()); if (!l) continue; const at = (q, o) => [q.p[0]+l.x, q.p[1]+l.h, q.p[2]+l.z, q.a, o];
      for (const q of l.meta.stalls || []) { const u = this.by.get(q.key); if (u) this.name(I[b], at(q, .012), u, q.w, q.h, 0); } for (const q of l.meta.labels || []) this.name(I[b], at(q, .01), { he:q.he, en:q.en, kind:'sign', fg:'#ffffff' }, q.w, q.h, 0); for (const q of l.meta.market?.boards || []) this.name(I.M, at(q, .008), { he:q.he, en:q.en, kind:'food', fg:'#f6efe0' }, q.w, q.h, 0); for (const q of l.meta.badges || []) I[b].text(at(q, .008), 'assistant', q.t, 0, -.075, .15, .26, [1,1,1], 0);
    }
    const put = (s, room, name, far) => { const G = new THREE.Group(); G.name = name; for (const m of s.build(room).filter(Boolean)) G.add(m); G.userData.far = far; this.group.add(G); return G; }; this.out = put(S, 0, 'center boards', 520); this.in = { A:put(I.A, 1, 'center A', 95), B:put(I.B, 1, 'center B', 95), M:put(I.M, 1, 'center market', 0) };
  }
  heart(S, P, c) { for (let i = 0; i < 9; i++) { const t = (i-4)/4, y = .52+.30*Math.abs(t)**1.2, top = 1.14+.10*Math.cos((Math.abs(t)-.5)*Math.PI)-.10*(Math.abs(t) > .9 ? 1 : 0); S.rect(P, t*.44, y, .115, top-y, c, 4); } }
  rooms() {
    const N = this.units.length, a = k => new THREE.InstancedBufferAttribute(new Float32Array(N*4), k), A = Array.from({ length:7 }, () => a(4)), sets = [[0,0,0,0], [0,0,0,0]], S = new Map(), k = 1/4096;
    // a set for the shader: its first picture, then step to the next, how many stand in one row, height of the shelf, does the wall show through
    const rect = name => { const c = GOODS.cells, R = GOODS.row?.[name] || [0, 0], first = (GOODS.sets[name]?.[0]?.[0] || name+'0').match(/^(\D+)(\d+)$/); if (!first) return null; const at = i => c[first[1]+(+first[2]+i)], top = GOODS.sets[name]?.length || 99, r = at(0), q = at(1); if (!r) return null; let n = 1; while (n < top && at(n) && Math.abs(at(n)[1]-r[1]) < .1 && Math.abs(at(n)[0]-r[0]-n*(q[0]-r[0])) < 2) n++; return [r.map(v => v*k), [q ? (q[0]-r[0])*k : 0, n, ...R]]; };
    const set = name => { if (!name) return 0; if (S.has(name)) return S.get(name); const r = rect(name); if (!r || sets.length > 172) return 0; sets.push(...r); S.set(name, sets.length/2-1); return sets.length/2-1; };
    this.units.forEach((u, i) => {
      const c = u.look?.in, r = k => hash(i, k), v = (n, ...q) => A[n].setXYZW(i, ...q), w = wareOf(u), k = u.open ? w.look ?? LOOKS[u.kind] ?? 5 : 6, fl = hx(w.floor || c?.floor?.[1] || FLOORS[Math.floor(r(1)*FLOORS.length)]), wa = hx(w.wall || c?.wall || WALLS[Math.floor(r(2)*WALLS.length)]), fr = hx(this.frame(u)), sh = hx(w.shelf || c?.shelf || (r(4) < .4 ? '#d9cdb8' : r(4) < .7 ? '#f0eee9' : '#3a3632')), G = u.street ? [u.gx || 0, u.W > 5 ? .92 : .5] : gapOf(u);
      v(0, u.x, u.y, u.z, u.yaw); v(1, u.W, u.w, Math.max(u.d, 1.4), H); v(2, ...fl, k); v(3, ...wa, r(5)); v(4, ...fr, 0); v(5, ...sh, 1); v(6, G[0], G[1], u.street ? 1 : 0, set(w.a || GOOD[u.kind])+128*set(w.b));
    });
    const cells = [...sets]; while (cells.length < 174) cells.push([0,0,0,0]); cells.push(...(rect('pos') || [[0,0,0,0], [0,0,0,0]]));
    const g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); q.translate(0, .5, 0); g.index = q.index; g.setAttribute('position', q.attributes.position); ['iA','iB','iC','iD','iE','iF','iG'].forEach((n, k) => g.setAttribute(n, A[k])); g.instanceCount = N; this.A = A;
    const m = new THREE.ShaderMaterial({ uniforms:{ tG:{value:goodsPicture()}, uLc:{value:new THREE.Color(1.5,1.36,1.16)}, uFogCol:U.uFogCol, uNight:U.uNight, uTime:U.uTime, uIn:{value:.55}, uSet:{value:cells.map(c => new THREE.Vector4(...c))}, uPic:{value:new THREE.Vector2(GOODS.w || 2048, GOODS.h || 2048)} }, vertexShader:VS, fragmentShader:FS }); m.name = 'mallroom';
    const o = this.mesh = new THREE.Mesh(g, m); o.name = 'center shops'; o.frustumCulled = false; o.matrixAutoUpdate = false; this.group.add(o); this.hour(true);
  }
  /** colour of the frame of a shop front, the same for the painted and the real room */
  frame(u) { const r = k => hash(u.i, k); return u.look?.frame || (r(3) < .6 ? '#1c1c1e' : r(3) < .8 ? '#c9c9c6' : u.bg); }
  /** light of the shops by the hour */
  hour(now) { const h = this.g.sky?.hours ?? 12, d = this.g.life?.day ?? 4; if (!this.A) return; let ch = false; for (const u of this.units) { const on = this.open(u, d, h) ? 1 : .10; if (this.A[5].getW(u.i) !== on) { this.A[5].setW(u.i, on); ch = true; } } if (ch) this.A[5].needsUpdate = true; }
  /** open now? The shop's own hours (its page in the list of the Center); without them the house keeps Sunday to Thursday 10-22, Friday 9-15, Saturday evening until 1; shops with a door to the street and the food keep longer */
  open(u, d, h) { const T = u.times?.[d]; if (T) return T.some(q => h >= q[0] && h < (q[1] > q[0] ? q[1] : 24)) || !!u.times[(d+6)%7]?.some(q => q[1] < q[0] && h < q[1]); const late = /cafe|bar|rest|burger|pizza|asian|street|falafel|shawarma|hummus|juice|gelato|kiosk/.test(u.kind) && u.street, x = d === 6 ? late && h >= 19.5 : d === 5 ? h >= 9 && h < 15 : h >= (u.kind === 'cafe' || u.kind === 'bakery' ? 8 : 10) && h < 22; return x || d === 0 && h < 1 || late && (d < 5 && h < 24 && h >= 9 || d === 5 && h < 16); }
  update(dt) {
    if (!this.L) return; const c = this.g.R.cam.position, d = Math.hypot(c.x-this.L.x, c.z-this.L.z); this.group.visible = d < 520; if (d > 520) return; if ((this.t -= dt || 0) <= 0) { this.t = 2; this.hour(); } if (dt > 0) { if (!this.within && this.g.rooms?.plan && this.g.inside) this.within = new CenterIn(this); this.within?.update(dt); }
    if (this.mesh) this.mesh.visible = d < 420; if (this.in) { this.in.A.visible = Math.hypot(c.x+1066, c.z+270) < 110; const b = Math.hypot(c.x+1004, c.z+292); this.in.B.visible = b < 95; this.in.M.visible = b < this.in.M.userData.far; }
  }
}
const HE = /[\u0590-\u05FF]/;
