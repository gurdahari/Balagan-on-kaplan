// Time of day, sun and moon, sky dome with clouds, reflections of the sky, weather.
// The clouds are those of three photographed skies (Poly Haven, CC0; tools/textures/skies.py): heaps of a fair day, small clouds under a low sun, a dull cover. A picture holds how bright and how dense
// the cloud is in every direction; colour, sun, moon and the lights of the city come from the game. The picture turns with the sun, so that the bright rims stay where the light is.
import { THREE, U, GLSL_BASE } from '../render/shared.js';
import { clamp, lerp, smooth, damp, loadBitmap } from '../core/util.js';
const c3 = (r, g, b) => new THREE.Vector3(r, g, b);
const CLOUDS = `uniform sampler2D tDay,tLow,tGrey; uniform vec4 cK; uniform vec3 cSun,cAmb,cFoot; uniform float cLow,cFlip;
vec4 clouds(vec3 d,float s){ vec2 u=vec2((atan(d.z,d.x)*.15915494-cK.z)*cFlip,clamp(.5-asin(clamp(d.y,0.,1.))*.31830989,.0006,.4994)),o=vec2(0.,.5),q=vec2(0.);
  if(cK.x<.999){ if(cLow<.999) q=vec2(texture2D(tDay,u).r,texture2D(tDay,u+o).r); if(cLow>.001) q=mix(q,vec2(texture2D(tLow,u).r,texture2D(tLow,u+o).r),cLow); } if(cK.x>.001) q=mix(q,vec2(texture2D(tGrey,u).r,1.),cK.x);
  float t=3.*q.x*q.x,al=clamp((q.y-cK.y)/(1.-cK.y),0.,1.)*(1.-cK.w*smoothstep(.10,.34,d.y)),k0=mix(.16,.36,cLow),su=max(t-k0,0.)/(1.-k0); su/=1.+su*.16;
  return vec4(cSun*su*(1.+.5*pow(s,8.))+cAmb*min(t*2.2,1.)*(.62+.38*q.x)+cFoot*(.55+.75*(1.-q.x))*mix(.6,1.,q.y),al*clamp(d.y*22.,0.,1.)); }`;
// key colours by sun height (sine): [height, zenith, horizon, sun colour, sun power, ambient, fog-sun]
const K = [
  [-.30, c3(.010,.015,.036), c3(.045,.043,.060), c3(.45,.55,.85), .10, .10, c3(.03,.035,.06)],
  [-.10, c3(.014,.026,.078), c3(.110,.078,.092), c3(.45,.55,.85), .10, .16, c3(.22,.12,.09)],
  [ .00, c3(.055,.105,.26),  c3(.66,.34,.19),   c3(1.,.38,.13),  .55, .38, c3(1.10,.46,.18)],
  [ .08, c3(.060,.145,.38),  c3(.78,.54,.35),   c3(1.,.58,.28),  2.3, .68, c3(1.25,.76,.40)],
  [ .18, c3(.060,.180,.50),  c3(.62,.60,.56),   c3(1.,.74,.47),  3.8, .85, c3(1.15,.86,.58)],
  [ .38, c3(.058,.205,.60),  c3(.45,.59,.75),   c3(1.,.86,.68),  5.1, .95, c3(.95,.90,.78)],
  [ .66, c3(.056,.210,.63),  c3(.39,.57,.79),   c3(1.,.92,.80),  5.8, 1.05, c3(.80,.85,.84)],
  [1.00, c3(.052,.200,.62),  c3(.37,.56,.79),   c3(1.,.94,.84),  6.1, 1.08, c3(.78,.84,.85)],
];
export class Sky {
  /** the three pictures of the clouds; half as wide on weak computers */
  static load(small) { return Promise.all(['day', 'low', 'grey'].map(n => loadBitmap(`assets/tex/sky_${n}.webp`, small ? { resizeWidth:2048, resizeHeight:1024, resizeQuality:'high' } : undefined).catch(() => null))); }
  constructor(R, pics = []) {
    this.R = R; const tex = b => { const t = b ? new THREE.Texture(b) : new THREE.DataTexture(new Uint8Array(4), 1, 1); if (b) t.format = THREE.RedFormat; t.wrapS = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; t.flipY = false; t.needsUpdate = true; if (b) t.onUpdate = () => { b.close?.(); t.onUpdate = null; }; return t; }; this.hours = 16.6; this.cloud = .32; this.rain = 0; this.wet = 0; this.haze = 1; this.speed = 1/60*1.0; this.target = { cloud:.32, rain:0, haze:1 };
    this.u = { zen:{value:c3(0,0,0)}, hor:{value:c3(0,0,0)}, sunc:{value:c3(0,0,0)}, moon:{value:c3(0,0,0)}, cl:{value:.3}, disc:{value:1}, nightK:{value:0}, cyc:{value:0}, lit:{value:c3(0,0,0)}, glow:{value:c3(0,0,0)}, tDay:{value:tex(pics[0])}, tLow:{value:tex(pics[1])}, tGrey:{value:tex(pics[2])}, cLow:{value:0}, cFlip:{value:1} /* a sky seen in a mirror is another sky: every other day */, cSun:{value:c3(0,0,0)}, cAmb:{value:c3(0,0,0)}, cFoot:{value:c3(0,0,0)}, cK:{value:new THREE.Vector4()} /* share of the dull sky, what thin clouds lose, direction of the sun (turns), how low they stay on clear days */ };
    const vs = `varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*1000.,1.); gl_Position=p.xyww; gl_Position.z=p.w*.999999; }`;
    const fs = env => `varying vec3 vD; uniform vec3 zen,hor,sunc,moon,lit,glow; uniform float cl,disc,nightK; ${GLSL_BASE} ${CLOUDS}
      void main(){ vec3 d=normalize(vD); float h=max(d.y,0.); vec3 c=mix(hor,zen,pow(1.-exp(-h*3.4),.72)); float s=max(dot(d,uSun),0.); c+=sunc*(pow(s,8.)*.055+pow(s,90.)*.22+pow(s,700.)*.55+pow(s,5200.)*2.6)*(1.-cl*.6); c=mix(c,hor*vec3(1.02,1.,.97),exp(-h*16.)*.65);
       ${env ? '' : `if(disc>.5) c+=sunc*smoothstep(.99978,.99994,s)*26.*(1.-smoothstep(.3,.8,cl)*.9);
       if(nightK>.02){ vec3 q=floor(d*190.); float st=hash12(q.xy+q.z*7.13); vec3 f=fract(d*190.)-.5; c+=vec3(.9,.95,1.)*step(.9965,st)*smoothstep(.34,.0,length(f))*.55*nightK*(1.-cl)*smoothstep(.02,.25,h); float m=dot(d,moon); c+=vec3(.85,.9,1.)*smoothstep(.99962,.99975,m)*(1.1+.35*vnoise(d.xy*260.))*nightK*(1.-cl*.7)+vec3(.10,.12,.18)*pow(max(m,0.),220.)*nightK; }`}
       if(d.y>.001){ vec4 q=clouds(d,s); c=mix(c,mix(hor,q.rgb,exp(-.045/d.y)),q.a); }
       ${env ? `{ float az=atan(d.z,d.x)*6.3662,id=floor(az),k=hash12(vec2(id,7.)),top=.07+.30*k*k+.06*hash12(vec2(floor(az*3.),3.)); vec3 to=normalize(vec3(-d.x,0.,-d.z)+1e-4),amb=uSky[0]*.8+hor*.10; float w=smoothstep(top+.02,top-.01,d.y),pane=step(.42,fract(az*7.))*step(.45,fract(d.y*26.));
         vec3 wall=vec3(.60,.565,.51)*(.62+.45*hash12(vec2(id,11.)))*mix(1.,.38,pane)*(uSunCol*max(dot(to,uSun),0.)*.30+amb)+glow*(1.4+2.6*pane*step(.55,hash12(floor(vec2(az*7.,d.y*26.)))))*nightK; vec3 road=vec3(.17,.17,.175)*(uSunCol*max(uSun.y,0.)*.22+amb)+glow*.8*nightK; c=mix(c,wall,w); c=mix(c,road,smoothstep(-.01,-.10,d.y)); }` : `if(d.y<0.) c=mix(c,hor*.55,smoothstep(0.,-.18,d.y));`} c+=glow*exp(-abs(d.y)*7.); gl_FragColor=vec4(c,1.); }`;
    const uni = { ...this.u, uSun:U.uSun, uTime:U.uTime, uNight:U.uNight, uWet:U.uWet, uAmb:U.uAmb, uFogD:U.uFogD, uFogH:U.uFogH, uLampK:U.uLampK, uSunCol:U.uSunCol, uFogCol:U.uFogCol, uFogSun:U.uFogSun, uGround:U.uGround, uSky:U.uSky, uIndoorCol:U.uIndoorCol, uAO:U.uAO, uLight:U.uLight, uMapR:U.uMapR, uTer:U.uTer, uTerM:U.uTerM };
    const g = new THREE.IcosahedronGeometry(1, 4); this.dome = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader:vs, fragmentShader:fs(false), uniforms:uni, side:THREE.BackSide, depthWrite:false, fog:false })); this.dome.frustumCulled = false; this.dome.renderOrder = 1000; R.scene.add(this.dome);
    this.envScene = new THREE.Scene(); const e = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader:`varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*viewMatrix*vec4(position*50.,1.); }`, fragmentShader:fs(true), uniforms:uni, side:THREE.BackSide })); this.envScene.add(e);
    this.pm = new THREE.PMREMGenerator(R.r); this.envT = -1; this.update(0, true);
  }
  get isNight() { return this.night > .5; }
  sunAt(h) { const a = (h - 12) / 24 * Math.PI * 2, lat = 32.07*Math.PI/180, dec = this.dec ?? -.12; const sy = Math.sin(lat)*Math.sin(dec) + Math.cos(lat)*Math.cos(dec)*Math.cos(a), sx = -Math.cos(dec)*Math.sin(a), sz = Math.cos(lat)*Math.sin(dec) - Math.sin(lat)*Math.cos(dec)*Math.cos(a); return new THREE.Vector3(sx, sy, -sz).normalize(); } // X east, Z south
  update(dt, force) {
    this.hours = (this.hours + dt * this.speed) % 24; const T = this.target; this.cloud = damp(this.cloud, T.cloud, .05, dt); this.rain = damp(this.rain, T.rain, .12, dt); this.R.rain = this.rain; this.haze = damp(this.haze, T.haze, .1, dt); this.wet = clamp(this.wet + dt * (this.rain > .15 ? .035 : -.006)); if (force) { this.cloud = T.cloud; this.rain = T.rain; this.haze = T.haze; }
    const at = h => { let i = 0; while (i < K.length - 2 && h > K[i+1][0]) i++; const a = K[i], b = K[i+1], t = clamp((h - a[0]) / (b[0] - a[0])); return [n => a[n].clone().lerp(b[n], t), n => lerp(a[n], b[n], t)]; };
    const d = this.sunAt(this.hours), h = d.y, [V, N] = at(h), u = this.u, cl = this.cloud, over = smooth(.55, 1, cl);
    this.night = smooth(.05, -.12, h); const zen = V(1), hor = V(2), sun = V(3), grey = c3(.36,.40,.45).multiplyScalar(clamp(h*2.2 + .12, .035, 1)); zen.lerp(grey, over*.85); hor.lerp(grey.clone().multiplyScalar(1.15), over*.8);
    const glow = c3(.120,.086,.054).multiplyScalar(this.night); u.zen.value.copy(zen); u.hor.value.copy(hor); u.glow.value.copy(glow); u.cl.value = cl; u.nightK.value = this.night; u.cyc.value += dt * .0022; u.disc.value = h > -.05 ? 1 : 0; let pow = N(4) * (1 - over*.82);
    const moon = this.sunAt((this.hours + 12.6) % 24); moon.y = Math.abs(moon.y)*.8 + .25; moon.normalize(); u.moon.value.copy(moon); const nightSun = h < -.045, dir = nightSun ? moon : d.clone(); if (!nightSun) { dir.y = Math.max(dir.y, .035); dir.normalize(); pow *= smooth(-.045, .05, h); } else pow = .16 * smooth(-.045, -.12, h) * (1 - over*.7);
    u.sunc.value.copy(nightSun ? c3(0,0,0) : sun).multiplyScalar(nightSun ? 0 : clamp(N(4)*.42, 0, 1.6)); { // the clouds: high up they see the sun a little earlier and longer than the streets do; at night the moon, and the city lights their feet
      const [V2, N2] = at(h+.04), low = h < -.07; u.cFlip.value = this.flip ? -1 : 1; u.cLow.value = smooth(.40, .20, h);
      u.cK.value.set(smooth(.50, .70, cl), clamp((.36-cl)*2.6, 0, .8), Math.atan2(d.z, d.x)/(Math.PI*2), .92*smooth(.34, .24, cl));
      u.cSun.value.copy(low ? c3(.62,.74,1).multiplyScalar(.030*smooth(-.07, -.14, h)) : V2(3).multiplyScalar(N2(4)*.205*smooth(-.07, -.01, h))).multiplyScalar(1-over*.80); u.cAmb.value.copy(hor).multiplyScalar(.62).addScaledVector(zen, .25).addScaledVector(glow, .20); u.cFoot.value.set(.110,.102,.090).multiplyScalar(clamp(h*1.8+.05)*(1-over*.6)).addScaledVector(glow, .34);
      u.lit.value.copy(u.cSun.value).multiplyScalar(.44).addScaledVector(u.cAmb.value, .75).addScaledVector(u.cFoot.value, .35); }
    this.R.setSun(dir, new THREE.Color(nightSun ? .62 : sun.x, nightSun ? .74 : sun.y, nightSun ? 1 : sun.z), pow); this.sunH = h;
    U.uAmb.value = .84; U.uTime.value += dt; U.uNight.value = this.night; U.uWet.value = this.wet; const fog = hor.clone().lerp(zen, .18); U.uFogCol.value.copy(fog).add(glow.clone().multiplyScalar(.55)); U.uFogSun.value.copy(V(6)).multiplyScalar(1-over*.7).lerp(U.uFogCol.value, over*.8); U.uFogD.value = .00015 * this.haze * (1 + this.rain*2.4 + over*.35); U.uLampK.value = this.night * 3.3 + over * .12 * (h < .25 ? 1 : 0);
    const L = N(5), ex = (this.indoor ? .82 : lerp(1.0, 1.7, this.night)) * (1 + over*.25); this.R.exposure = force ? ex : damp(this.R.exposure, ex, 1.6, dt); this.amb = L; this.R.eye?.set(lerp(.24, .052, this.night), lerp(.55, .52, this.night), lerp(1.9, 1.3, this.night), .8);
    // refresh sky reflections when the light has changed noticeably
    const key = this.hours * 6 + cl * 20; if (force || Math.abs(key - this.envT) > (Math.abs(h) < .25 ? .5 : 1.5)) { this.envT = key; const rt = this.pm.fromScene(this.envScene, 0, 1, 100); this.R.scene.environment = rt.texture; this.old?.dispose(); this.old = rt; }
    if (force || Math.abs(key - (this.irrT ?? -1)) > .08) { this.irrT = key; this.irradiance((this.envK ?? 1)*lerp(.80, 1.55, this.night));   /* by day the shade is a good deal darker than the sun */ }
  }
  /** light of the whole sky on a surface with normal n: uSky[0] + uSky[1..3].n ; the same sky as in the shader, the clouds as an even veil */
  irradiance(k) {
    const { zen:{value:z}, hor:{value:h}, sunc:{value:s}, lit:{value:l}, glow:{value:g} } = this.u, S = U.uSun.value, cl = this.cloud, k4 = this.u.cK.value, veil = lerp(.22*(1-k4.y)*(1-k4.w*.7), .60, k4.x), o = U.uSky.value, N = 96; for (const v of o) v.set(0, 0, 0);
    for (let i = 0; i < N; i++) { const y = 1-(i+.5)*2/N, r = Math.sqrt(1-y*y), a = i*2.399963, x = Math.cos(a)*r, w = Math.sin(a)*r, up = Math.max(y, 0), t = Math.pow(1-Math.exp(-up*3.4), .72), e = Math.exp(-up*16)*.65, sd = Math.max(x*S.x+y*S.y+w*S.z, 0), sg = (sd**8*.055+sd**90*.22)*(1-cl*.6), dn = y > 0 ? veil*smooth(.008, .16, y) : 0, lw = smooth(0, -.18, y), gl = Math.exp(-Math.abs(y)*7);
      for (const c of ['x','y','z']) { let q = h[c]+(z[c]-h[c])*t+s[c]*sg; q += (h[c]-q)*e; q += (l[c]-q)*dn; if (y < 0) q += (h[c]*.55-q)*lw; q = (q+g[c]*gl)*k/N; o[0][c] += q; o[1][c] += 2*q*x; o[2][c] += 2*q*y; o[3][c] += 2*q*w; } }
    for (const v of o) { const g = v.x*.2126+v.y*.7152+v.z*.0722; v.set(g+(v.x-g)*.52, g+(v.y-g)*.52, g+(v.z-g)*.52); }   // shade is blue, but the eye takes half of it away
  }
  set(hours, weather) { if (hours !== undefined) this.hours = hours; if (weather) { this.target = { clear:{cloud:.22,rain:0,haze:.9}, fair:{cloud:.38,rain:0,haze:1}, haze:{cloud:.15,rain:0,haze:2.6}, cloudy:{cloud:.72,rain:0,haze:1.3}, rain:{cloud:.95,rain:1,haze:1.8} }[weather] || this.target; this.weather = weather; } }
}
