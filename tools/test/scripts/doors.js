// Walks through every door that the landmarks name, with the keys: curl -s localhost:PORT/js --data-binary @tools/test/scripts/doors.js   (window.__doors = ['azrieli'] tests only these)
(async () => {
  const g = game, P = g.player, out = {}, want = window.__doors; if (g.state !== 'play') g.begin(); if (P.car) { P.car = null; P.mode = 'foot'; } g.run(10);
  const key = on => dispatchEvent(new KeyboardEvent(on ? 'keydown' : 'keyup', { code:'KeyW', key:'w' }));
  for (const o of g.landmarks.list) { if (want && !want.includes(o.id)) continue; const D = (Array.isArray(o.meta.spots) ? o.meta.spots : []).filter(s => s.kind === 'door'); if (!D.length) continue; const R = out[o.id] = { n:D.length, ok:0, bad:[] };
    for (const s of D) { const fx = Math.sin(s.yaw), fz = Math.cos(s.yaw), x = o.x+s.x, z = o.z+s.z; let best = -9; // yaw looks out of the house
      for (const far of [4.5, 3]) { P.place(x+fx*far, z+fz*far, s.yaw+Math.PI, o.h+s.y+.4); P.vx = P.vz = 0; g.rig.yaw = s.yaw+Math.PI; g.rig.cut?.(); g.run(12); key(1); for (let i = 0; i < 8 && best < 3; i++) { g.rig.yaw = s.yaw+Math.PI; g.run(24); best = Math.max(best, -((P.x-x)*fx+(P.z-z)*fz)); } key(0); g.run(4); if (best > 2) break; }
      if (best > 2) R.ok++; else R.bad.push([s.shop || '', +x.toFixed(1), +z.toFixed(1), +(o.h+s.y).toFixed(1), +best.toFixed(1), +P.y.toFixed(1)]); } }
  out.errs = window.__errs || null; return JSON.stringify(out);
})()
