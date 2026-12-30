// who leaves the ground without a reason: watches every vehicle with a body while the game runs. window.FLY = { go(seconds), log }
window.FLY = (() => {
  const g = game, C = g.cars, P = g.player, log = [], seen = new Map(); let T0 = 0;
  const near = (c, r = 6) => { const L = []; for (const o of C.active) if (o !== c && Math.hypot(o.x-c.x, o.z-c.z) < r) L.push(o.type+(o.ai ? '*' : '')+(o.v && C.overlap(c, o, 0) ? '!' : '')); return L.slice(0, 5).join(','); };
  const look = dt => {
    for (const c of C.active) { const v = c.v; if (!v || v.body.isSleeping()) continue; const lv = v.body.linvel(), av = v.body.angvel(), h = v.y-g.city.T(v.x, v.z), sp = Math.hypot(av.x, av.z);
      const s = seen.get(c) || { t:g.time, y:v.y, vy:0, kin:null, last:-9 }; seen.set(c, s); const jump = lv.y-s.vy; s.vy = lv.y;
      if (g.time-s.t < .05) s.first = 1; const up = lv.y > 2.6 || jump > 2 || h > 1.6 && lv.y > .8;
      if (up && g.time-s.last > 4) { s.last = g.time; log.push({ t:+(g.time-T0).toFixed(1), type:c.type, ai:!!c.ai, parked:c.slot !== undefined, mine:c === P.car, x:Math.round(v.x), z:Math.round(v.z), h:+h.toFixed(2), vy:+lv.y.toFixed(1), jump:+jump.toFixed(1), spin:+sp.toFixed(1), kmh:Math.round(Math.hypot(lv.x, lv.z)*3.6), age:+(g.time-s.t).toFixed(2), wheels:v.wheels.filter(w => w.hit).length, near:near(c), hurt:+(c.hurt || 0).toFixed(1), ev:(C.ev || []).filter(e => e.c === c).map(e => +e.dv.toFixed(1)).slice(0, 3) }); if (s.log) s.log = 0; }
    }
    if (seen.size > 400) for (const [c] of seen) if (!c.v) seen.delete(c);
  };
  return { log, go(s = 20) { T0 ||= g.time; const t = performance.now(); let n = 0; while (n < s*30 && performance.now()-t < 48000) { g.run(1, 1/30); look(1/30); n++; } return { sec:+(n/30).toFixed(1), real:Math.round((performance.now()-t)/1000), n:C.active.length, traffic:C.traffic.length, fly:log.length }; },
    /** where all the parked cars near a point overlap with something fixed, with each other or with trees */
    at(x, z) { P.car && P.leaveNow?.(); P.place(x, z, 0); g.run(4); } };
})(); 'fly loaded'
