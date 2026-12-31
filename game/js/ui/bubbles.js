// Speech bubbles that hang above heads. Text always goes in as plain text.
import { el } from './hud.js';
import { THREE } from '../render/shared.js';
const V = new THREE.Vector3();
export class Bubbles {
  constructor(g) { this.g = g; this.root = el('bubs', document.getElementById('hud')); this.l = []; }
  /** p needs x, y, z and height; the same speaker replaces the previous line */
  say(p, text, ms = 3000, cls = '') { let b = this.l.find(q => q.p === p); if (!b) { if (this.l.length > 6) this.drop(this.l[0]); b = { p, e:el('bub', this.root) }; b.e.dir = 'auto'; this.l.push(b); } b.e.className = 'bub ' + cls; b.e.textContent = text; b.far = !!(cls || p.mission || p.duty || p.crowd !== undefined); b.w = b.e.offsetWidth/2+8; b.h = b.e.offsetHeight+14; b.end = this.g.time+ms/1000; return b; }
  drop(b) { b.e.remove(); this.l.splice(this.l.indexOf(b), 1); }
  clear(p) { for (const b of [...this.l]) if (!p || b.p === p) this.drop(b); }
  /** the corner with the small map stays free: [left, top, right, bottom], looked up once a second */
  corner() { const T = this.g.time; if (!(T < this.mt)) { this.mt = T+1; const r = document.querySelector('#hud .mm')?.getBoundingClientRect(), s = document.getElementById('hud'); this.mr = r && r.width > 20 && !s.classList.contains('scene') ? [r.left-6, r.top-6, r.right+6, r.bottom+99] : null; } return this.mr; }
  /** the nearest speaker keeps his place, whoever would cover him or the small map moves up */
  update() {
    if (!this.l.length) return; const c = this.g.R.cam, w = innerWidth, h = innerHeight, T = this.g.time, dt = Math.min(.1, Math.max(0, T-(this.t0 ?? T))), P = [], m = this.corner(), H = this.g.home?.spot, fy = H && H !== 'balcony' ? this.g.player.y : null; this.t0 = T; if (m) P.push(m); // fy: in the hero's flat nobody from the street below
    for (const b of [...this.l].sort((a, b) => (a.d ?? 99)-(b.d ?? 99))) {
      const p = b.p; if (T > b.end || p.gone) { this.drop(b); continue; } V.set(p.x, (p.y ?? 0)+(p.state === 'down' ? .5 : p.state === 'sit' ? 1.45 : (p.height || 1.78))+.16, p.z); const d = b.d = V.distanceTo(c.position); V.project(c); const on = V.z < 1 && d < (b.far ? 30 : 13) /* what strangers say is read only from near */ && Math.abs(V.x) < 1.1 && Math.abs(V.y) < 1.15 && (fy === null || Math.abs((p.y ?? 0)-fy) < 3); b.e.style.visibility = on ? 'visible' : 'hidden'; if (!on) { b.up = undefined; continue; }
      const s = Math.max(.72, Math.min(1.1, 7/(d+2))), W = b.w*s, H = b.h*s, x = Math.max(W, Math.min(w-W, (V.x*.5+.5)*w)), y = Math.max(H, (.5-V.y*.5)*h); let up = 0; for (let k = 0; k < 5; k++) { const q = P.find(q => x-W < q[2] && x+W > q[0] && y-up-H < q[3] && y-up > q[1]); if (!q) break; up = y-q[1]+2; } up = Math.min(up, y-H);
      b.up = b.up === undefined ? up : b.up+(up-b.up)*(1-Math.exp(-9*dt)); const Y = y-b.up; P.push([x-W+6, y-up-H+6, x+W-6, y-up]); b.e.style.transform = `translate(-50%,-100%) translate(${x.toFixed(1)}px,${Y.toFixed(1)}px) scale(${s.toFixed(3)})`; b.e.style.zIndex = String(1000-Math.round(d*10));
    }
  }
}
