// Runs in the page of live.mjs after tools/test/sense.js: walks through streets and hours, lets the street talk as it does by itself and makes happen what a player makes happen; writes down every question for a line
// (kinds, person, facts, answer) for judge.mjs, and how long the choice took. LIVE.scene(i) -> how many so far, LIVE.take() -> everything.
(() => {
  const g = window.game, T = g.scape.talk, B = T.L.mind, P = g.player, own = Object.getPrototypeOf(B).pick, out = [], ms = [], R = Math.random; let on = false, where = '';
  B.pick = function (kinds, p, C = {}, V) { const t = performance.now(), q = own.call(this, kinds, p, C, V); ms.push(performance.now()-t); if (on) out.push({ call:kinds.join(','), where, S:(C.S || this.X.S).plain, p:{ id:p.id ?? 0, sex:p.sex, role:T.L.role(p), temper:p.temper, mood:p.mood, vid:p.vid }, C:{ night:C.night, era:C.era, camp:C.camp, place:C.place, mood:C.mood, role:C.role, short:C.short }, id:q?.[0] || null }); return q; };
  /** street, weekday (0 = Sunday), hour, weather */
  const SCENES = [['דיזנגוף', 4, 19.6, 'clear'], ['דיזנגוף', 5, 12.2, 'clear'], ['רוטשילד', 5, 10, 'fair'], ['רוטשילד', 1, 23.4, 'clear'], ['אבן גבירול', 3, 9, 'cloudy'], ['אבן גבירול', 2, 16.2, 'rain'], ['קפלן', 1, 8.4, 'fair'], ['קפלן', 6, 19.4, 'clear'], ['אבן גבירול', 6, 11, 'clear'], ['דיזנגוף', 6, 23, 'clear'], ['מנחם בגין', 0, 17.8, 'cloudy'], ['הארבעה', 3, 13, 'fair'], ['קרליבך', 2, 2.4, 'clear'], ['דיזנגוף', 0, 8.2, 'rain'], ['לינקולן', 4, 15, 'clear'], ['רוטשילד', 6, 17.9, 'cloudy']];
  const near = r => g.people.near.filter(p => p.alive && !p.gone && !p.rag && !p.home && p.d2 < r*r && Math.abs((p.y ?? 0)-P.pos.y) < 2.5), pick = L => L[R()*L.length|0], ev = (kind, p, o) => g.emit('event', { kind, x:p.x, y:p.y ?? 0, z:p.z, k:.6, who:null, to:null, what:null, tags:'', ok:true, n:1, ...o });
  const DO = {
    mutter(p) { return T.L.pick(['mutter', ...KM], p, T.ctx(p), T.V); }, greet:p => T.bark(p, 'greet'), wait:p => T.bark(p, 'wait'), police:p => g.people.near.some(q => (q.av?.id || '').startsWith('police') && q.d2 < 600) && T.bark(p, 'police'), rain:p => g.sky.rain > .15 && T.bark(p, 'rain'),
    table:p => { const L = near(26).filter(q => q.state === 'sit'); return L.length && T.bark(pick(L), 'table'); }, bar:p => { const L = near(26).filter(q => q.state === 'sit'); return g.sky.isNight && L.length && T.bark(pick(L), 'bar'); },
    near:p => wheel(() => { ev('near', p, { who:'player', to:p }); T.bark(p, 'near'); }), horn:p => wheel(() => { ev('horn', p, { who:'player', to:p }); T.bark(p, 'horn'); }), bump(p) { ev('bump', p, { who:'player', to:p, acc:true }); const v = P.vx; P.vx = 4; T.bark(p, 'bump'); P.vx = v; }, crash(p) { ev('crash', p, { acc:true, k:.7 }); T.bark(p, 'crash'); }, hurt(p) { ev('fall', p, { k:.7 }); T.bark(p, 'hurt'); }, hitme(p) { ev('blow', p, { who:'player', to:p, k:.6 }); T.bark(p, 'hitme'); },
  };
  /** as if the player sat in the nearest car */
  const wheel = f => { const c = g.cars.active.filter(c => c.v || c.ai).sort((a, b) => Math.hypot(a.x-P.pos.x, a.z-P.pos.z)-Math.hypot(b.x-P.pos.x, b.z-P.pos.z))[0], was = P.car; if (!c) return; P.car = c; try { f(); } finally { P.car = was; } };
  let KM = []; import('/js/audio/lines.js').then(m => { KM = m.KINDS.mutter.slice(1); });
  window.LIVE = {
    n:SCENES.length, ms,
    scene(i) { const [name, d, h, w] = SCENES[i]; g.life.day = d; g.sky.set(h, w); on = false; const s = window.SENSE.go(name, h); if (!s) return 'no street '+name; g.sky.set(h, w); g.life.day = d; where = `${name} ${d} ${h} ${w}`; for (let k = 0; k < 6; k++) { g.run(60, 1/20); g.sky.update(1, true); } g.sky.hours = h; g.sky.update(.1, true); on = true; const L = Object.keys(DO), a = out.length; for (let k = 0; k < 13; k++) { g.run(50, 1/25); const N = near(20); if (!N.length) continue; const p = pick(N); p.say = 0; try { DO[k%3 === 0 ? 'mutter' : L[(k*5+i*3)%L.length]](p); } catch (e) { return 'ERR '+e.stack.slice(0, 400); } } on = false; return `${where}: ${out.length-a}, near ${near(20).length}`; },
    take() { return out; },
    /** how long looking around and choosing take: [new spot, known spot, choice alone], middle of n times */
    cost(n = 150) { const N = near(40), X = B.X, m = f => { const L = []; for (let i = 0; i < n; i++) { const p = N[i%N.length], t = performance.now(); f(p); L.push(performance.now()-t); } L.sort((a, b) => a-b); return [L[n>>1], L[n*.9|0]].map(v => +v.toFixed(3)); }; if (!N.length) return 'nobody here'; const a = m(p => { X.cells.clear(); X.of(p, null, {}); }), b = m(p => X.of(p, null, {})), S = X.of(N[0], null, {}), c = m(p => own.call(B, ['mutter', ...KM], p, { S, mood:.3 }, T.V)); return { people:N.length, newspot:a, knownspot:b, choice:c }; },
    /** ten minutes of a street by itself, with the old or the new choice: how many lines, how many of them again */
    async quiet(name, h, sec, old) { const L = T.L, mind = L.mind; if (old) L.mind = null; const s = window.SENSE.go(name, h); if (!s) return 'no street'; window.SENSE.step(sec); const r = window.SENSE.w.report(); L.mind = mind; return { old:!!old, lines:r.lines, again:r.again, echo:r.echo, sec:r.seconds }; }, time() { const L = [...ms].sort((a, b) => a-b), n = L.length; return { n, mean:+(L.reduce((a, b) => a+b, 0)/n).toFixed(3), half:+L[n>>1]?.toFixed(3), of95:+L[n*.95|0]?.toFixed(3), most:+L[n-1]?.toFixed(2) }; },
  };
  return 'ok';
})()
