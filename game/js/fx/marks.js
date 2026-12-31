// What a blow leaves behind. Marks: chips, holes, cracks, stains, broken panes on walls, one instanced quad each. Bits: plaster, brick, glass, splinters that fall and stay.
// One draw call each, none while there is nothing to show; the pools never grow.
import { THREE, std, U, Q, atlasArray } from '../render/shared.js';
import { GR } from '../phys/world.js';
import { loadBitmap } from '../core/util.js';
export const MK = { wall:0, glass:1, stain:2, scrape:3, crack:4, dent:5, hole:6, soot:7, board:8, plate:9, tape:10, spill:11 };
/** layers of assets/tex/damage.webp (tools/textures/marks.py) */
export const LAYER = { flake:[0,1,2,3], breach:[4,5], star:6, long:7, bullet:[8,9], splash:[10,11], scrape:12, soot:13, wood:14, dent:15 };
const S = 24, W = 16, TMP = new THREE.Vector3();
export class Marks {
  constructor(g) {
    this.g = g; const low = g.R.q.detail < .7, n = this.n = low ? 256 : 640; this.a = new Float32Array(n*S); this.used = new Uint8Array(n); this.age = new Float64Array(n); this.pin = new Uint8Array(n); this.gen = new Uint32Array(n).fill(1); this.own = new Array(n).fill(null); this.house = new Array(n).fill(null); this.lost = null; this.top = 0; this.live = 0; this.warm = 3;
    const q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1,-1,0, 1,-1,0, 1,1,0, -1,1,0]), 3)); q.setAttribute('normal', new THREE.BufferAttribute(new Float32Array([0,0,1,0,0,1,0,0,1,0,0,1]), 3)); q.setIndex([0,1,2,0,2,3]); q.instanceCount = 0;
    const b = this.buf = new THREE.InstancedInterleavedBuffer(this.a, S, 1).setUsage(THREE.DynamicDrawUsage); 'ABCDEF'.split('').forEach((c, i) => q.setAttribute('i'+c, new THREE.InterleavedBufferAttribute(b, 4, i*4)));
    this.tex = { value:null }; const o = this.mesh = new THREE.Mesh(q, this.material()); o.name = 'marks'; o.frustumCulled = false; o.receiveShadow = true; o.matrixAutoUpdate = false; o.renderOrder = 3; g.R.scene.add(o);
    const t = new THREE.DataArrayTexture(new Uint8Array(4), 1, 1, 1); t.needsUpdate = true; this.tex.value = t; loadBitmap('assets/tex/damage.webp').then(m => { this.tex.value = atlasArray(m, 4, 4, low ? 128 : 256, false, 2); m.close?.(); }, () => null);
  }
  /** iA: x y z roll | iB: normal, kind | iC: half width, half height, birth, seed | iD: colour, level | iE: four numbers of the kind | iF: fades from this time on, layer, slot of the building + 1 (its real parts are shown: then a hole is a hole), one more number.
   *  wall: iE = depth where the core begins, where the hole begins, metres along the wall of a concrete column (999 none), kind of core (CORE in data/materials.js). glass: iE = point of the blow, depth of the pane behind the wall (-1: nothing behind it but the world), how it breaks (GLASS.how); iF.w = rim of the quad, with a building: how far it lies behind the wall */
  material() {
    const b = this.g.buildings; b.share(); return std({ roughness:.9, transparent:true, depthWrite:false, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-4 }, { key:'marks'+(Q.relief ? 1 : 0), tint:false, defs:Q.relief ? { RELIEF:1 } : {}, uniforms:{ tM:this.tex, uNs:{value:b.ns}, uDr:b.uDr },
      vs:`attribute vec4 iA,iB,iC,iD,iE,iF; uniform float uTime; uniform highp sampler2D uDr; varying vec2 vQ; varying vec3 vW; flat varying vec4 vB,vC,vD,vE,vF; flat varying vec3 vT;`, vnormal:'objectNormal=iB.xyz;',
      vmain:`{ vec3 N=iB.xyz,T=abs(N.y)>.7?vec3(1.,0.,0.):normalize(vec3(N.z,0.,-N.x)),B=cross(N,T); float c=cos(iA.w),s=sin(iA.w); vec2 p=position.xy*iC.xy; vec3 w=iA.xyz+T*(p.x*c-p.y*s)+B*(p.x*s+p.y*c); w+=N*(.003+.0007*length(cameraPosition-w)); if(iF.x>0.&&uTime>iF.x+3.||iC.x<=0.) w=vec3(0.,-900.,0.);
       transformed=w; vW=w; vQ=position.xy*.5+.5; vB=iB; vC=iC; vD=iD; vE=iE; vF=iF; vT=T*c+B*s; if(iF.z>.5){ int k=int(iF.z+.5)-1; vF.z=texelFetch(uDr,ivec2(k&127,k>>7),0).r>.5?1.:0.; if(vF.z<.5&&w.y>-800.){ transformed+=N*iF.w; vW=transformed; } vF.w=0.; } }`,
      fs:`uniform mediump sampler2DArray tM; uniform sampler2D uNs; varying vec2 vQ; varying vec3 vW; flat varying vec4 vB,vC,vD,vE,vF; flat varying vec3 vT; float gH,gRo,gOv,gGl; vec3 gEm;
       vec3 tx(vec2 q,float l){ return texture(tM,vec3(q.x,1.-q.y,l)).rgb; }
       float line(float d,float w){ float p=fwidth(d); return 1.-smoothstep(w,w+p*1.3+.0006,d); }
       vec3 core(vec2 w,int k,out vec2 id,out vec2 f,out float mo){ vec2 bs=k==0?vec2(.255,.077):k==1?vec2(.41,.21):k==2?vec2(2.4,1.2):k==3?vec2(.61,.26):k==4?vec2(.52,.27):vec2(9.); vec2 g=w/bs; float r=floor(g.y); g.x+=k==4?hash11(r*1.7+3.):.5*mod(r,2.); id=floor(g); f=g-id; vec2 e=min(f,1.-f)*bs; float j=k==0?.005:k==1?.006:k==3?.0015:k==4?.011:0.; mo=j>0.?1.-smoothstep(j,j+.006,min(e.x,e.y)+(texture(uNs,w*5.).a-.5)*.006):0.;
        vec3 c=k==0?vec3(.63,.61,.55):k==1?vec3(.40,.395,.38):k==2?vec3(.42,.41,.39):k==3?vec3(.74,.74,.70):k==4?vec3(.60,.49,.33):vec3(.47,.46,.43); c*=(.80+.38*hash12(id+vC.w))*(.80+.42*texture(uNs,w*2.3).a); return mix(c,vec3(.50,.48,.44)*(.8+.4*texture(uNs,w*4.1).a),mo); }
       // glass broken from the point c: distance to the nearest crack, one number per shard, middle of the shard
       float shard(vec2 d,float N,float sd,float grow,out float id,out vec2 mid){ float u=(atan(d.y,d.x)*.1591549+.5)*N,k=floor(u);
        #define RAY(i) ((i)+.74*(hash12(vec2(mod(i,N),sd))-.5))
        float a=RAY(k),b=RAY(k+1.); if(u<a){ b=a; k-=1.; a=RAY(k); } else if(u>b){ a=b; k+=1.; b=RAY(k+1.); } a=(a/N-.5)*6.2831853; b=(b/N-.5)*6.2831853; vec2 e0=vec2(cos(a),sin(a)),e1=vec2(cos(b),sin(b)); float s=min(abs(d.x*e0.y-d.y*e0.x),abs(d.x*e1.y-d.y*e1.x)),r=vC.y*grow*.30,k1=mod(k+1.,N); k=mod(k,N); float r0=0.,q0=0.; id=0.; mid=vec2(0.);
        for(int j=0;j<7;j++){ float J=float(j),h=hash12(vec2(k*3.1+J*17.,sd+3.)),w=.55+.9*hash12(vec2(k+J*31.,sd+11.)),w1=.55+.9*hash12(vec2(k1+J*31.,sd+11.)); float ra=r*w,rb=r*w1; vec2 p0=e0*ra,p1=e1*rb,t=p1-p0; float x=(t.x*(d.y-p0.y)-t.y*(d.x-p0.x))/max(length(t),1e-4); if(h<.80||j==0){ s=min(s,abs(x)); if(x>0.){ mid=(e0*(ra+q0)+e1*(rb+r0))*.25; id=hash12(vec2(k*7.+J,sd+23.)); return s; } q0=ra; r0=rb; } r*=1.62; } mid=(e0+e1)*.5*(q0+r*.5); id=hash12(vec2(k*7.+9.,sd+29.)); return s; }`,
      map:`{ int kind=int(vB.w+.5); vec3 N=vB.xyz,B=cross(N,vT),V=normalize(vW-cameraPosition); float dist=length(vW-cameraPosition),lv=vD.a,age=uTime-vC.z,al=0.; vec2 pv=vec2(dot(V,vT),dot(V,B))/max(-dot(V,N),.16); vec3 WT=abs(N.y)>.7?vec3(1.,0.,0.):normalize(vec3(N.z,0.,-N.x)); vec2 wp=abs(N.y)>.7?vW.xz:vec2(dot(vW,WT),vW.y),lp=(vQ-.5)*2.*vC.xy; vec3 col=vD.rgb; vec4 n1=texture(uNs,wp*.93+vC.w*.13),n2=texture(uNs,wp*4.3); gH=0.; gRo=.92; gOv=0.; gGl=0.; gEm=vec3(0.);
       if(kind==0||kind==6||kind==9){ // broken out of the wall
        bool pl=kind==9; vec3 m=pl?vec3(1.,0.,.5):tx(vQ,vF.y); float rag=pl?0.:(n1.g-.5)*.10+(n2.a-.5)*.09,d=m.r+rag*step(.012,m.r)-lv,w=fwidth(d)+.003; vec2 up=vQ+(vec2(vT.y,B.y)*.020+vec2(.006,0.))/(2.*vC.xy); float du=pl?(max(up.x,up.y)<1.?1.:0.)-lv:tx(up,vF.y).r+rag-lv; al=smoothstep(-w,w,d); int k=int(vE.w+.5);
        vec2 id,f; float mo; vec3 cc=core(wp,k,id,f,mo); float bare=smoothstep(vE.x-w,vE.x+w+.01,d+(n1.a-.5)*.06),rim=1.-smoothstep(0.,.045,d); vec3 bc=vD.rgb*(.74+.50*n1.a)*(.90+.2*m.b); col=mix(bc,cc,bare); col=mix(col,vD.rgb*1.28,rim*.75*(1.-bare)); gH=-.010*smoothstep(0.,.05,d)-.016*bare*(1.-.6*mo)-.02*d*(.6+.8*m.b)+n2.a*.0035;
        // hollow blocks show their chambers where the front shell is gone
        if(k==1){ float o=smoothstep(vE.x+.10+(m.b-.5)*.10,vE.x+.14,d)*(1.-mo),ch=1.-smoothstep(.30,.36,abs(fract(f.x*3.)-.5)); col*=mix(1.,mix(.92,.16,ch),o*step(.10,f.y)); gH-=.05*ch*o; }
        float cx=wp.x-vE.z,fr=vE.z<900.?step(abs(cx),.145):0.; if(fr>.5){ vec3 c2=vec3(.40,.395,.375)*(.78+.5*n1.a)*(1.-.10*step(.5,fract(wp.y/.11))); float o=smoothstep(vE.x+.12,vE.x+.17,d+(n1.r-.5)*.16); float r1=line(abs(abs(cx)-.085),.007),r2=line(abs(fract(wp.y/.19)-.5)*.19,.0045)*step(abs(cx),.10); c2=mix(c2*mix(1.,.72,o),vec3(.20,.105,.055)*(.7+.6*n2.a),max(r1,r2)*o); col=mix(col,c2,bare); gH-=.012*o; }
        float hl=vE.y+(hash12(id+vC.w*1.7)-.5)*.26,ho=(1.-fr)*step(hl,d); if(k==2||k==5) ho*=step(vE.y,d); if(ho>.5){ // through the wall: its thickness, then the dark room
         vec2 wq=wp+pv*.20,i2,f2; float m2; vec3 c2=core(wq,k,i2,f2,m2); float d2=tx(vQ+pv*.20/(2.*vC.xy),vF.y).r+rag-lv,in2=step(vE.y+(hash12(i2+vC.w*1.7)-.5)*.26,d2); col=mix(c2*vec3(.30,.29,.27)*(.5+.5*n2.a),vec3(.012,.011,.010),in2); gH=0.; gEm=uFogCol*.010*in2*(1.-uNight); }
        float sh=smoothstep(.0,.05,d)*(1.-smoothstep(-.03,.03,du)); col*=1.-.55*sh; float bs=smoothstep(vE.x,vE.x+.05,d)*(1.-smoothstep(vE.x-.02,vE.x+.03,du)); col*=1.-.40*bs*(1.-ho);
        float ck=smoothstep(.80-fwidth(m.g),.86+fwidth(m.g),m.g)*(1.-al); if(kind==6){ float c0=smoothstep(.50,.66,d+lv); if(vE.w>5.5){ col=mix(vec3(.78,.79,.80)*(.8+.3*n2.a),vec3(.012),smoothstep(.44,.56,d+lv)); gRo=.35; gH=-.004*d; } else col=mix(col,vec3(.03,.028,.026),c0); } col=mix(col,vec3(.13,.12,.11),ck); al=max(al,ck*.70); if(al<.01) discard; }
       else if(kind==1){ // pane: what is left of it, behind it the dark room
        vec2 p=lp,h=vC.xy-vF.w;
        #ifdef RELIEF
        p+=pv*max(vE.z,0.)*(1.-smoothstep(46.,72.,dist));
        #endif
        if(abs(p.x)>h.x||abs(p.y)>h.y) discard; int how=int(vE.w+.5); float id; vec2 mid; vec2 d=p-vE.xy; float rf=min(h.x-abs(p.x),h.y-abs(p.y)),s=shard(d,how==2?23.:how==1?17.:15.,vC.w,how==2?.55:1.,id,mid),px=length(fwidth(p)),r=length(d); vec2 c=mid+vE.xy; float fd=min(min(h.x-abs(c.x),h.y-c.y),(c.y+h.y)*.55); bool gone;
        if(how==1) gone=lv>.5&&rf>.008+.03*n2.g*n2.a; else if(how==2) gone=lv>.75&&r<h.y*(.10+.9*(lv-.75))*(.8+.5*id); else gone=id*.62+1.5*fd/h.y>1.6-lv*1.65||r<.05*lv;
        if(gone){ if(vF.z>.5||vE.z<0.) discard; vec3 q=vec3(p,0.),rd=vec3(pv,1.); float X=vC.x+.8,F=-vC.y-(vC.y<1.?.92:.15),C=vC.y+.5,t=min(min(((pv.x>0.?X:-X)-p.x)/(abs(pv.x)<1e-3?1e-3:pv.x),((pv.y>0.?C:F)-p.y)/(abs(pv.y)<1e-3?1e-3:pv.y)),3.4); q+=rd*t; bool back=t>3.39; vec3 rc=back?vec3(.40,.37,.33):q.y<F+.01?vec3(.30,.24,.19):vec3(.44,.42,.39); if(back){ vec2 g=q.xy*vec2(1.1,.9)+vC.w; float hh=hash12(floor(g)); rc*=hh>.5?.45+.4*hh:1.; } float li=exp(-q.z*.85); al=1.; col=vec3(0.); gEm=rc*uFogCol*(.015+.12*li)*(1.-uNight*.97); gRo=1.; }
        else { float ln=line(s,.0008+px*.35); if(how==1){ vec2 g=floor(p/.011); ln=max(ln,.55*step(.42,hash12(g))*step(.5,lv)); } if(how==2) ln=max(ln,smoothstep(h.y*.16,0.,r)*(.45+.55*n2.a)); float tl=hash11(id*91.+2.); gGl=1.; col=mix(vec3(.55,.62,.62),vec3(1.),ln); al=clamp(ln*.80+(how==1&&lv>.5?.5:.05+.16*tl*step(.02,lv)),0.,.95); gRo=.12; gEm=uFogCol*(ln*.42+max(tl-.35,0.)*.10); } }
       else if(kind==2){ float m=tx(vQ,vF.y).r,k=smoothstep(0.,2.6,age),d=m+(n2.g-.5)*.05*step(.02,m)-mix(.62,.07,k),wet=exp(-age/(70.+vE.x)); al=smoothstep(0.,.10,d)*(.30+.34*wet)*lv; gRo=mix(.85,.16,wet); col*=.75+.4*n1.a; }
       else if(kind==3){ vec2 q=vec2(vQ.x*vC.x*2./1.1+vC.w,vQ.y); float m=tx(q,vF.y).r+(n2.a-.5)*.10,e=smoothstep(0.,.07,vQ.x)*smoothstep(1.,.93,vQ.x),d=m*e-(1.-lv)*.6; al=smoothstep(.10,.32,d)*.86; col=mix(col,vE.rgb,smoothstep(.55,.62,d)); gH=-.004*smoothstep(.5,.7,d); gRo=.6; }
       else if(kind==4){ float m=tx(vQ,vF.y).g,w=fwidth(m),t=mix(.96,.80,lv); al=smoothstep(t-w,t+w+.02,m)*.82*(1.-smoothstep(45.,90.,dist)); col=vec3(.10,.095,.09); }
       else if(kind==5){ vec3 m=tx(vQ,vF.y); gH=-m.r*vE.x; gOv=1.; al=1.; col=vec3(.5); gGl=smoothstep(.72,.9,m.g)*vE.y; }
       else if(kind==7){ float m=tx(vQ,vF.y).r; al=smoothstep(.02,.75,m+(n1.g-.5)*.2)*lv; col=vec3(.016,.015,.014); }
       else if(kind==8){ vec2 e=vC.xy-abs(lp); float gr=texture(uNs,vec2(wp.x*.32+vC.w,wp.y*4.5)).a,kn=texture(uNs,wp*vec2(.9,1.7)+vC.w).g; col=vec3(.56,.42,.26)*(.74+.42*gr)*(.82+.36*kn); vec2 g=abs(fract(lp/.61+.5)-.5)*.61; float sc=1.-smoothstep(.006,.010,length(vec2(e.x-.045,g.y))); sc=max(sc,1.-smoothstep(.006,.010,length(vec2(g.x,e.y-.045)))); col*=1.-.75*sc; float jn=abs(fract(lp.x/1.22+.5)-.5)*1.22; col*=1.-.7*step(1.3,vC.x)*(1.-smoothstep(.003,.007,jn)); col*=1.-.5*(1.-smoothstep(.0,.012,min(e.x,e.y))); al=1.; gRo=.86; gH=gr*.001; }
       else if(kind==10){ float st=step(.5,fract(lp.x/.16+lp.y/.16*.6)); col=mix(vec3(.80,.80,.78),vec3(.62,.03,.025),st); al=.92; gRo=.4; gH=.004*sin(lp.x*9.+vC.w)*sin(lp.x*2.3); }
       else if(kind==11){ // on the ground: crumbs of glass (vE.x 0) or rubble (1), thinning out towards the rim
        float rr=length(lp/vC.xy)+(n1.g-.5)*.35,den=(1.-smoothstep(.15,1.,rr))*lv,av=0.; bool gl=vE.x<.5; al=0.; col=vD.rgb; float br=1.; for(int s=0;s<3;s++){ float c=gl?(s==0?.010:s==1?.017:.031):(s==0?.016:s==1?.034:.075); vec2 g=wp/c+float(s)*7.3,i=floor(g),f=fract(g)-.5; vec3 h=hash32(i+vC.w+float(s)*37.); f-=(h.xy-.5)*.5; float a=h.x*6.28,ca=cos(a),sa=sin(a); f=vec2(f.x*ca-f.y*sa,f.x*sa+f.y*ca); float on=step(h.z,den*(s==0?.75:s==1?.5:gl?.16:.22)),sz=.16+.20*h.y,d=max(abs(f.x),abs(f.y)*(1.+h.x)+f.x*.35),px=fwidth(g.x)+fwidth(g.y),m=on*(1.-smoothstep(sz-px*.4,sz+px*.4,d)); av+=den*(s==0?.75:.4)*.22*smoothstep(.5,1.6,px); m*=1.-smoothstep(.5,1.6,px); if(m>al){ al=m; br=.55+.75*hash12(i*1.3+3.); gH=m*c*.35; } } 
        if(gl){ gGl=1.; gRo=.10; al=max(al*.85,av*.8); gEm=uFogCol*(.20+.42*br*br)*col*1.3; } else { float du=den*(.20+.5*n2.a)*.55; col*=br*(.75+.3*n2.a); al=max(max(al,av),du); } if(al<.01) discard; }
       if(vF.x>0.) al*=1.-smoothstep(vF.x,vF.x+3.,uTime); diffuseColor=vec4(col,al); }`,
      rough:'roughnessFactor=gRo; metalnessFactor=0.;', emissive:'totalEmissiveRadiance+=gEm;',
      normal:`vec3 nF=normal; { vec3 P=-vViewPosition,dx=dFdx(P),dy=dFdy(P),r1=cross(dy,normal),r2=cross(normal,dx); float dt=dot(dx,r1); vec2 dh=vec2(dFdx(gH),dFdy(gH)); normal=normalize(abs(dt)*normal-sign(dt)*(dh.x*r1+dh.y*r2)); }`,
      final:`if(gOv>.5){ vec3 L=normalize((viewMatrix*vec4(uSun*.9+vec3(0.,.55,0.),0.)).xyz); float s=dot(normal-nF,L)*1.5; outgoingLight=s>0.?uFogCol*.85+uSunCol*.12:vec3(0.); diffuseColor.a*=clamp(abs(s)*1.4,0.,.72); outgoingLight=mix(outgoingLight,uFogCol*.8,gGl*.6); diffuseColor.a=max(diffuseColor.a,gGl*.5); } else if(gGl>.5){ outgoingLight=reflectedLight.directSpecular*1.5+gEm+uFogCol*.05+uLampK*vec3(.05,.045,.035); }` });
  }
  /** a new mark; o = { x,y,z, nx,ny,nz, w,h (half sizes), roll, col, level, p:[4], layer, seed, B, q, pin, own, house }. Returns its number; house = goes when the quarter of that house goes; own is handed to `lost` when the pool is full and it has to go */
  add(kind, o) {
    let i = 0; const n = this.n; while (i < n && this.used[i]) i++; if (i === n) { i = this.oldest(); this.drop(i); } this.live++; this.used[i] = 1; this.pin[i] = o.pin ? 1 : 0; this.own[i] = o.own || null; this.house[i] = o.house || o.B || null; this.age[i] = this.g.time; const a = this.a, k = i*S, p = o.p, c = o.col;
    a[k] = o.x; a[k+1] = o.y; a[k+2] = o.z; a[k+3] = o.roll || 0; a[k+4] = o.nx; a[k+5] = o.ny || 0; a[k+6] = o.nz; a[k+7] = kind; a[k+8] = o.w; a[k+9] = o.h; a[k+10] = U.uTime.value; a[k+11] = o.seed ?? Math.random()*97; a[k+12] = c ? c[0] : .6; a[k+13] = c ? c[1] : .57; a[k+14] = c ? c[2] : .5; a[k+15] = o.level ?? 0; a[k+16] = p ? p[0] : 0; a[k+17] = p ? p[1] : 0; a[k+18] = p ? p[2] : 0; a[k+19] = p ? p[3] : 0; a[k+20] = 0; a[k+21] = o.layer ?? 0; a[k+22] = o.B ? o.B.slot+1 : 0; a[k+23] = o.q ?? 0;
    this.touch(i); if (this.live > n*.94) this.drop(this.oldest(true), true); return this.gen[i]*1024+i;
  }
  /** is that mark still there? */
  ok(m) { return m > 0 && this.used[m%1024] === 1 && this.gen[m%1024] === Math.floor(m/1024); }
  /** the oldest mark; broken panes are kept longer than chips and scratches */
  oldest(fresh) { let b = 0, bt = 1e18; for (let i = 0; i < this.n; i++) { if (!this.used[i] || fresh && this.a[i*S+20]) continue; const t = this.age[i]+(this.pin[i] ? 1e6 : 0); if (t < bt) { bt = t; b = i; } } return b; }
  drop(i, slow) { const o = this.own[i], m = this.gen[i]*1024+i; this.own[i] = null; this.fade(m, !slow); if (o) this.lost?.(o); }
  touch(i) { this.top = Math.max(this.top, i+1); this.buf.addUpdateRange(i*S, S); this.buf.needsUpdate = true; this.mesh.geometry.instanceCount = this.top; this.mesh.visible = true; }
  set(m, level) { if (this.ok(m)) { this.a[(m%1024)*S+15] = level; this.touch(m%1024); } }
  /** lets a mark vanish within three seconds, or at once */
  fade(m, now) { if (!this.ok(m)) return; const i = m%1024; if (now) { this.free(i); return; } if (!this.a[i*S+20]) { this.a[i*S+20] = U.uTime.value; this.touch(i); this.g.after(3.2, () => { if (this.ok(m)) this.free(i); }); } }
  /** the houses with these numbers are gone, and what was on their walls */
  leave(S) { for (let i = 0; i < this.top; i++) if (this.used[i] && this.house[i] && S.has(this.house[i].id)) this.free(i); }
  free(i) { this.used[i] = 0; this.gen[i]++; this.own[i] = this.house[i] = null; this.live--; this.a[i*S+8] = 0; this.touch(i); while (this.top && !this.used[this.top-1]) this.top--; this.mesh.geometry.instanceCount = this.top; if (!this.live) this.mesh.visible = false; }
  update() { if (this.warm) this.mesh.visible = --this.warm > 0 || this.live > 0; }   // the shader is made ready before the first blow
}
/** kinds of pieces. s = shape: 0 lump, 1 glass, 2 sheet, 3 stick; m = sound of the loose body; a b = size in metres; flat = thickness as a share of it */
export const BIT = { plaster:{ s:0, m:'stone', a:.012, b:.07, flat:.3 }, concrete:{ s:0, m:'stone', a:.01, b:.06, flat:.6 }, stone:{ s:0, m:'stone', a:.012, b:.08, flat:.35 }, glass:{ s:1, m:'glass', a:.012, b:.10, flat:.06 }, crumb:{ s:1, m:'glass', a:.006, b:.016, flat:.6 }, metal:{ s:2, m:'metal', a:.01, b:.06, flat:.1 }, splinter:{ s:3, m:'wood', a:.02, b:.16, flat:.35 }, plastic:{ s:2, m:'plastic', a:.02, b:.09, flat:.1 }, leaf:{ s:2, m:'paper', a:.02, b:.05, flat:.05 }, brick:{ s:0, m:'stone', a:.10, b:.20, flat:.5 } };
export class Bits {
  constructor(g) {
    this.g = g; const low = g.R.q.detail < .7, n = this.n = low ? 220 : 620; this.maxBody = low ? 24 : 40; this.a = new Float32Array(n*W); this.v = new Float32Array(n*7); this.st = new Uint8Array(n); this.age = new Float32Array(n); this.body = new Array(n).fill(null); this.fly = []; this.next = 0; this.top = 0; this.bodies = 0; this.warm = 3;
    const box = new THREE.BoxGeometry(1, 1, 1).toNonIndexed(), q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', box.attributes.position); q.setAttribute('normal', box.attributes.normal); q.instanceCount = 0; const b = this.buf = new THREE.InstancedInterleavedBuffer(this.a, W, 1).setUsage(THREE.DynamicDrawUsage); 'ABCD'.split('').forEach((c, i) => q.setAttribute('i'+c, new THREE.InterleavedBufferAttribute(b, 4, i*4)));
    const m = std({ roughness:.9 }, { key:'bits', tint:false, uniforms:{ uNs:{value:g.buildings.ns} }, vs:`attribute vec4 iA,iB,iC,iD; flat varying vec4 vD; varying vec3 vL; float hv(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}`,
      // every corner is moved by its own amount, so no two pieces look alike; panes become triangles, sticks taper
      vmain:`{ float sh=iD.w,sd=iC.w,ci=dot(step(vec3(0.),position),vec3(1.,2.,4.)); vec3 p=position,j=vec3(hv(vec2(ci,sd)),hv(vec2(ci+9.,sd)),hv(vec2(ci+18.,sd)))-.5; if(sh<.5) p+=j*vec3(.62,.62,.62); else if(sh<1.5){ vec2 k=vec2(step(0.,p.y)*2.+step(0.,p.x),sd),e=vec2(hv(k+vec2(0.,5.)),hv(k+vec2(0.,7.)))-.5; p.xy+=e*.4; if(position.y>0.) p.x=hv(vec2(3.,sd))-.5+position.x*.10; } else if(sh<2.5){ p.xy+=j.xy*.3; p.z+=(p.x*p.x-.1)*(hv(vec2(1.,sd))-.5)*9.; } else p.yz*=.35+.65*(.5-p.x);
       p*=iC.xyz; vec4 q=iB; transformed=iA.xyz+p+2.*cross(q.xyz,cross(q.xyz,p)+q.w*p); vD=vec4(iD.rgb,sh); vL=p; }`,
      fs:'uniform sampler2D uNs; flat varying vec4 vD; varying vec3 vL;', map:'{ float n=texture(uNs,(vL.xy+vL.zx)*5.).a; diffuseColor.rgb=vD.rgb*(vD.w>.5&&vD.w<1.5?1.:.66+.66*n); }', rough:'roughnessFactor=vD.w<.5?.95:vD.w<1.5?.08:vD.w<2.5?.45:.9;', normal:'normal=normalize(cross(dFdx(-vViewPosition),dFdy(-vViewPosition)));',
      final:'if(vD.w>.5&&vD.w<1.5){ vec3 e=normalize(vViewPosition); float f=pow(1.-clamp(abs(dot(normal,e)),0.,1.),3.); outgoingLight=vD.rgb*uFogCol*.16+uFogCol*(.10+.75*f)+reflectedLight.directSpecular*2.+uLampK*vec3(.05,.045,.035); }' });
    const o = this.mesh = new THREE.Mesh(q, m); o.name = 'bits'; o.frustumCulled = false; o.receiveShadow = true; o.matrixAutoUpdate = false; g.R.scene.add(o);
  }
  /** one piece; real = with a Rapier body (big pieces, as long as there are places) */
  one(kind, x, y, z, vx, vy, vz, sx, sy, sz, c, fall, real) {
    const K = BIT[kind], i = this.next; this.next = (i+1)%this.n; this.drop(i); if (this.st[i] !== 1) this.fly.push(i); const a = this.a, k = i*W, r = Math.random, t = .82+r()*.36; a[k] = x; a[k+1] = y; a[k+2] = z; TMP.set(r()-.5, r()-.5, r()-.5).normalize(); const an = r()*3, s = Math.sin(an/2); a[k+4] = TMP.x*s; a[k+5] = TMP.y*s; a[k+6] = TMP.z*s; a[k+7] = Math.cos(an/2); a[k+8] = sx; a[k+9] = sy; a[k+10] = sz; a[k+11] = r()*90; a[k+12] = c[0]*t; a[k+13] = c[1]*t; a[k+14] = c[2]*t; a[k+15] = K.s;
    const v = this.v, m = i*7, w = Math.min(14, .5/Math.max(sx, sy)); v[m] = vx; v[m+1] = vy; v[m+2] = vz; v[m+3] = (r()-.5)*w; v[m+4] = (r()-.5)*w; v[m+5] = (r()-.5)*w; v[m+6] = y-fall; this.st[i] = 1; this.age[i] = 0; this.top = Math.max(this.top, i+1);
    if (real && this.bodies < this.maxBody) { const P = this.g.phys, R = P.R, b = P.w.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(x, y, z).setRotation({ x:a[k+4], y:a[k+5], z:a[k+6], w:a[k+7] }).setLinvel(vx, vy, vz).setAngvel({ x:v[m+3], y:v[m+4], z:v[m+5] }).setLinearDamping(.08).setAngularDamping(.9).setDominanceGroup(-1)); P.w.createCollider(R.ColliderDesc.cuboid(sx*.42, sy*.42, Math.max(.008, sz*.42)).setDensity(K.s === 0 ? 1700 : K.s === 1 ? 2500 : 700).setFriction(.8).setRestitution(.12).setCollisionGroups(GR.prop), b); b.userData = { mat:K.m, bit:true }; this.body[i] = b; this.bodies++; }
    return i;
  }
  /** n pieces of a kind from an area w x h of a wall; v = speed away from it */
  burst(kind, n, x, y, z, nx, ny, nz, w, h, v, c, o = {}) {
    const K = BIT[kind], r = Math.random, tx = Math.abs(ny) > .7 ? 1 : nz, tz = Math.abs(ny) > .7 ? 0 : -nx, k = this.g.R.q.detail < .7 ? .6 : 1, big = o.size || 1, up = o.up ?? .6, fall = o.fall ?? this.below(x+nx*.4, y, z+nz*.4); n = Math.max(1, Math.round(n*k));
    for (let i = 0; i < n; i++) { const e = r(), s = (K.a+(K.b-K.a)*e*e*e)*big, a = (r()-.5)*w, b = (r()-.5)*h, u = v*(.25+r()*.9)*(1.25-.6*e), t = (r()-.5)*v*.9; this.one(kind, x+tx*a+nx*.05, y+b, z+tz*a+nz*.05, nx*u+tx*t+(o.vx || 0)*r(), ny*u+(r()-.25)*v*up, nz*u+tz*t+(o.vz || 0)*r(), s*(1+r()*.7), s*(.7+r()*.6), Math.max(.004, s*K.flat*(.6+r()*.8)), c, fall+b, s > .075 && K.s !== 1 || o.real); }
    this.mesh.visible = true;
  }
  /** how far it is down to something solid */
  below(x, y, z) { const f = this.g.phys.cast(x, y+.05, z, 0, -1, 0, 60); return f === Infinity ? y-this.g.city.T(x, z) : f-.05; }
  drop(i) { const b = this.body[i]; if (b) { this.g.phys.w.removeRigidBody(b); this.body[i] = null; this.bodies--; } }
  update(dt) {
    if (this.warm) this.mesh.visible = --this.warm > 0 || this.top > 0; const F = this.fly; if (!F.length || !dt) return; const a = this.a, v = this.v, h = Math.min(dt, .05); let lo = 1e9, hi = -1, n = 0;
    for (let q = 0; q < F.length; q++) { const i = F[q], k = i*W, m = i*7; if (this.st[i] !== 1) continue; if (i < lo) lo = i; if (i > hi) hi = i; const t = this.age[i] += h, b = this.body[i];
      if (b) { const p = b.translation(), r = b.rotation(); a[k] = p.x; a[k+1] = p.y; a[k+2] = p.z; a[k+4] = r.x; a[k+5] = r.y; a[k+6] = r.z; a[k+7] = r.w; if (t > .8 && b.isSleeping() || t > 4 || p.y < v[m+6]-30) { this.drop(i); this.st[i] = 2; continue; } F[n++] = i; continue; }
      const light = a[k+15] === 2 ? 1.6 : a[k+15] === 1 ? .25 : .12, d = Math.exp(-light*h); v[m] *= d; v[m+2] *= d; v[m+1] = v[m+1]*d-9.81*h; a[k] += v[m]*h; a[k+1] += v[m+1]*h; a[k+2] += v[m+2]*h; const rest = a[k+10]*.5+.002; let x = a[k+4], y = a[k+5], z = a[k+6], w = a[k+7]; const X = v[m+3]*h*.5, Y = v[m+4]*h*.5, Z = v[m+5]*h*.5, nx = x+X*w+Y*z-Z*y, ny = y+Y*w+Z*x-X*z, nz = z+Z*w+X*y-Y*x, nw = w-X*x-Y*y-Z*z, l = 1/Math.hypot(nx, ny, nz, nw); x = nx*l; y = ny*l; z = nz*l; w = nw*l;
      if (a[k+1] < v[m+6]+rest && v[m+1] < 0) {
        if (t < 90) { const f = this.g.phys.floor(a[k], a[k+2], a[k+1]+.55, 3); v[m+6] = f === null ? this.g.city.T(a[k], a[k+2]) : f; this.age[i] = 100; }   // the real ground is looked up once, where it lands
        if (a[k+1] < v[m+6]+rest) { a[k+1] = v[m+6]+rest; if (v[m+1] < -1.4) { v[m+1] *= -.24; v[m] *= .55; v[m+2] *= .55; v[m+3] *= .6; v[m+4] *= .6; v[m+5] *= .6; } else { const c = Math.atan2(y, w), sc = Math.sin(c), cc = Math.cos(c); if (a[k+15] === 0) { a[k+4] = 0; a[k+5] = sc; a[k+6] = 0; a[k+7] = cc; } else { a[k+4] = .7071*cc; a[k+5] = .7071*sc; a[k+6] = -.7071*sc; a[k+7] = .7071*cc; } this.st[i] = 2; continue; } } }
      a[k+4] = x; a[k+5] = y; a[k+6] = z; a[k+7] = w; if (t > 8 && t < 90) { this.st[i] = 2; continue; } F[n++] = i; }
    F.length = n; if (hi >= 0) { this.buf.addUpdateRange(lo*W, (hi-lo+1)*W); this.buf.needsUpdate = true; this.mesh.geometry.instanceCount = this.top; this.mesh.visible = true; }
  }
  /** sweeps the ground around a point; returns how many pieces lay there */
  sweep(x, z, r) { let any = 0; const a = this.a; for (let i = 0; i < this.top; i++) { const k = i*W, dx = a[k]-x, dz = a[k+2]-z; if (this.st[i] && dx*dx+dz*dz < r*r) { this.drop(i); this.st[i] = 0; a[k+1] = -900; any++; } } if (any) { this.fly = this.fly.filter(i => this.st[i] === 1); while (this.top && !this.st[this.top-1]) this.top--; this.buf.addUpdateRange(0, this.n*W); this.buf.needsUpdate = true; this.mesh.geometry.instanceCount = this.top; if (!this.top) this.mesh.visible = false; } return any; }
}
