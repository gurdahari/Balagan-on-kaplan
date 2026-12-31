// Steps under the hero's feet: kerbs, thresholds, stairs. The character controller of the physics engine climbs them by itself, but now and then it stops at the edge of a mesh as if a wall stood there.
const HIGH = .38, LOW = .035;                                                 // metres a step may have
/** P = the player; every step with room on it and nothing over it is climbed */
export function steps(P) {
  const c = P.cc, run = c.computeColliderMovement.bind(c), end = c.computedMovement.bind(c); let w = null; c.computeColliderMovement = (col, v, ...a) => { w = v; return run(col, v, ...a); };
  c.computedMovement = () => {
    const d = end(), L = Math.hypot(w.x, w.z); if (!P.ground || L < .002 || w.y > 0 || d.y > .015 || d.x*w.x+d.z*w.z > L*L*.3) return d;
    const f = P.g.phys, ux = w.x/L, uz = w.z/L, X = P.x, Y = P.y, Z = P.z, r = P.cr, top = k => { const h = f.cast(X+ux*k, Y+HIGH+.1, Z+uz*k, 0, -1, 0, HIGH+.2); return h === Infinity ? -9 : HIGH+.1-h; }, a = top(r+.09), b = top(r+.22);
    if (a < LOW || a > HIGH || b < a-.05 || b > a+HIGH || f.cast(X+ux*(r+.1), Y+a+.05, Z+uz*(r+.1), 0, 1, 0, 2*(P.hh+r)-.05) !== Infinity || f.cast(X, Y+a+.5, Z, ux, 0, uz, r+.24) !== Infinity) return d;
    return { x:ux*Math.max(L, .03), y:a+.012, z:uz*Math.max(L, .03) };
  };
}
