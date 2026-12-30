// Around a closed Kaplan the traffic stands: at every street that ends at the closed ones the cars are let through in small portions, so that queues grow there. docs/handover/protest.md
const rnd = Math.random;
export class Jam {
  constructor(g) { this.g = g; this.L = []; }
  /** closed = the links nobody drives on now; streets that only lead there are dead ends too, so the queues stand one junction further back */
  begin(closed) {
    this.end(); const L = this.g.graph.links, S = new Set(closed); for (let k = 0, more = true; more && k < 12; k++) { more = false; for (const l of L) if (!S.has(l) && !l.go && !l.low && l.next.some(n => S.has(n))) { S.add(l); more = true; } }
    for (const l of L) if (!S.has(l) && l.go && !l.low && !l.halt && l.len > 16 && !/motorway|service/.test(l.cls) && l.next.some(n => S.has(n)) && l.next.some(n => n.go)) this.L.push({ l, t:rnd()*12, red:false });
  }
  end() { for (const q of this.L) q.l.halt = null; this.L.length = 0; }
  update(dt) { for (const q of this.L) if ((q.t -= dt) < 0) { q.red = !q.red; q.t = q.red ? 12+rnd()*9 : 5+rnd()*4; q.l.halt = q.red ? q.l.off.map(() => true) : null; } }
}
