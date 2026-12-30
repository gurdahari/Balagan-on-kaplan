// The camera of the phone and of the press photographer: looking through the finder, zoom, judging what is in the picture, selfies.
import { THREE } from '../render/shared.js';
import { clamp, damp, dampAngle } from '../core/util.js';
import { t } from '../core/i18n.js';
const V = new THREE.Vector3(), F = new THREE.Vector3();
export class Camera {
  constructor(ms) { this.ms = ms; this.g = ms.g; this.on = false; this.z = this.zt = 1; this.cool = 0; this.max = 7; this.p = new THREE.Vector3(); }
  get can() { const P = this.g.player; return !P.car && !P.seq && P.alive && !P.hero.rag && !P.up && !this.ms.scene && !this.ms.run?.load; }
  toggle() { this.on ? this.close() : this.open(); }
  open() { if (this.on || !this.can) return false; this.ms.phone.close(); this.on = true; this.self = false; this.z = this.zt = 1; this.g.player.hero.an.layer('arms', 'take_picture', { mask:'arms', fade:.2 }); this.g.rig.pitch = clamp(this.g.rig.pitch, -.3, .3); this.g.R.first = true; this.g.sound.play('ui_click', { vol:.5 }); return true; }
  close() { if (!this.on) return; this.on = false; this.g.player.hero.an.layer('arms', null, { mask:'arms', fade:.2 }); this.ms.panel.frame(false); this.ms.panel.good(false); this.g.rig.cut(); }
  zoomBy(k) { this.zt = clamp(this.zt*(k > 0 ? 1.28 : 1/1.28), 1, this.max); }
  turn() { this.self = !this.self; this.zt = this.z = 1; this.g.player.hero.an.layer('arms', this.self ? 'selfie' : 'take_picture', { mask:'arms', fade:.2 }); this.g.R.first = true; }
  /** keys while the finder is open */
  input(I, dt) {
    if (!this.can) { this.close(); return; } if (I.wheel) this.zoomBy(-I.wheel); if (I.trig?.[1] > .4) this.zt = clamp(this.zt*(1+dt*1.6), 1, this.max); if (I.trig?.[0] > .4) this.zt = clamp(this.zt/(1+dt*1.6), 1, this.max); if (I.press('cam')) { this.turn(); I.hit.delete('KeyC'); if (I.ph) I.ph.cam = 0; } const s = 1/Math.max(1, this.z*.85); I.mx *= s; I.my *= s; if (I.ax) { I.ax[2] *= Math.sqrt(s); I.ax[3] *= Math.sqrt(s); }
    if (I.mbHit[0] || I.key('Enter') || I.key('Space') || I.ph?.jump) this.shoot(); I.mbHit = [0,0,0]; I.mb = [0,0,0]; I.hit.delete('Space'); I.hit.delete('Enter'); I.down.delete('ShiftLeft'); if (I.ph) I.ph.jump = 0; this.cool -= dt; const P = this.g.player; P.yaw = dampAngle(P.yaw, this.g.rig.yaw, 14, dt);
  }
  shoot() { if (this.cool > 0 || !this.on) return; this.cool = .55; this.g.sound.play('camera_shutter', { vol:.8 }); this.ms.panel.flash(); this.ms.save.d.stats.photos++; this.cap = null; this.want = true; this.ms.shot(this); }
  cam(c, dt) {
    const P = this.g.player, r = this.g.rig, cp = Math.cos(r.pitch), sy = Math.sin(r.yaw), cy = Math.cos(r.yaw), y = (P.rp?.y ?? P.y)+(P.crouch ? 1.15 : 1.63), x = P.rp?.x ?? P.x, z = P.rp?.z ?? P.z; this.z = damp(this.z, this.zt, 9, dt); c.up.set(0,1,0);
    if (this.self) { let d = 1.05; d = Math.min(d, Math.max(.45, this.g.phys.cast(x, y, z, sy, 0, cy, 1.4)-.2)); c.position.set(x+sy*d-cy*.18, y+.10+r.pitch*.5, z+cy*d+sy*.18); F.set(x, y+.02, z); c.lookAt(F); } else { this.p.set(x+sy*.34, y, z+cy*.34); c.position.copy(this.p); F.set(c.position.x+sy*cp, c.position.y-Math.sin(r.pitch), c.position.z+cy*cp); c.lookAt(F); }
    const f = this.self ? 62 : 2*Math.atan(Math.tan(.46)/this.z)*57.2958; if (Math.abs(c.fov-f) > .01) { c.fov = f; c.updateProjectionMatrix(); } this.ms.panel.frame(true, t(this.g.touch.on ? '' : 'm_ph_help'), this.z);
  }
  /** what the picture is worth: q = { on, h: height of the point of interest, size: height in metres, min: part of the picture, when, wait } */
  judge(q, m) {
    const c = this.g.R.cam, o = m.at(q.on), y = (o.y ?? this.g.city.T(o.x, o.z))+(q.h ?? 1.2); V.set(o.x, y, o.z); const d = V.distanceTo(c.position), f = c.fov/57.2958; F.copy(V).project(c); if (this.self || F.z > 1 || Math.abs(F.x) > (q.wide ?? .7) || Math.abs(F.y) > (q.wide ?? .72)) return { ok:false, why:'m_ph_out' };
    const k = (q.size || 1.75)/(2*d*Math.tan(f/2)); if (k < (q.min || .2)) return { ok:false, why:'m_ph_far' }; V.sub(c.position).normalize(); if (!q.through && this.g.phys.cast(c.position.x, c.position.y, c.position.z, V.x, V.y, V.z, Math.max(.2, d-(q.r || .8))) !== Infinity) return { ok:false, why:'m_ph_hidden' }; if (q.when && !q.when(m)) return { ok:false, why:q.wait || 'm_ph_moment' };
    return { ok:true, score:Math.round(clamp(1-Math.hypot(F.x, F.y)*.8)*50+clamp(k/((q.min || .2)*2))*50) };
  }
  /** right after the picture has been drawn: a small copy for the album */
  grab() { if (!this.want) return; this.want = false; const s = this.g.R.r.domElement, W = 384, H = 216, c = document.createElement('canvas'); c.width = W; c.height = H; const k = Math.max(W/s.width, H/s.height), w = W/k, h = H/k; try { c.getContext('2d').drawImage(s, (s.width-w)/2, (s.height-h)/2, w, h, 0, 0, W, H); this.ms.save.photo(c.toDataURL('image/jpeg', .72), this.cap || this.ms.where()); } catch (e) { console.warn('photo', e); } }
}
