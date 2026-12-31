// Something one can do something to. k = person animal vehicle prop tree door shop wall spot thing; o = the object behind it.
export class Target {
  constructor(k, o, name, tags = []) { this.k = k; this.o = o; this.name = name; this.base = tags; this.T = new Set(tags); this.due = -1; this.mk = null; this.did = null; this.no = null; this.x = this.y = this.z = this.yaw = 0; this.r = .25; this.busy = 0; }
  has(tag) { return this.T.has(tag); }
}
/** what lies around, is carried, given, lost and found */
export class Thing extends Target {
  constructor(id, D, o) { super('thing', null, [D.he, D.en], ['thing', id, ...(typeof D.tags === 'string' ? D.tags.split(' ') : D.tags || [])]); this.id = id; this.model = D.model; this.nis = D.nis; this.r = .15; this.owner = null; this.held = null; this.t0 = 0; Object.assign(this, o); this.o = this; }
}
