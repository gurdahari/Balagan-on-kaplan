# Handover: everything can be done to everything (`g.life`)
Player and passers-by use the same verbs on the same targets; every deed sends exactly one event. Rules, scenes and tools: docs/INTERACTIONS.md. What Tel Aviv is made of: docs/ATMOSPHERE.md.

| file | holds |
|---|---|
| `game/data/life.js` | all plain data: VERBS, PROPS (street objects), TREES, ITEMS (loose things), GOODS (what a kind of shop sells at its front), PETS (cats and dogs), REPLIES and NEXT (what E offers after a deed), CATS (groups of the wheel), SHOUTS, names |
| `game/js/life/engine.js` | `Life`: targets and tags, `can options act near`, events, talking, motion, money, calendar (`L.day` 0 = Sunday) |
| `target.js` `find.js` | what a target is; finding what is near and what the player means |
| `verbs.js` | `DO[id](L, a, t, e, v)`: what a verb does beyond motion, words and event |
| `react.js` | `will` (does he want it?), `answer`, `witness`: simple versions, used only when nobody sets `e.taken` / `e.seen` |
| `hands.js` `gear.js` | things in hands and on the ground; small models |
| `animals.js` + `assets/life` | cats (at bins, benches, on parked cars) and dogs on the leash: behaviour, bones, drawing. Model: `tools/life/animals.py`. `L.pets.put('dog', x, z, { owner:p })`; its own deeds (bark, lick, pee, grab food, break loose): `L.animalDo` |
| `reach.js` + `css/life.css` | key E, wheel, `L.ask` |
| `game/data/dialogue/life.js`, `life_things.js`, `game/data/lifetexts.js` | spoken lines (`l_*`), texts one reads |

**Add a verb**: one row in VERBS `id:v('עברית', 'English', 'tags it is for', { not, kind, k, r, rank, d, clip, s, say, ans:[yes, no], like, need })` (fields are explained at the top of the file). Only if it changes the world, add `DO.id`; it may set `e.ok e.what e.k e.kind`, return `false` (did not work), seconds, or nothing. Add its lines, its group in CATS.
**Add a target**: street object: a row in PROPS under the name of its kind in world/props.js, tags decide which verbs fit. Person or place with own actions: `p.life = { name, tags, acts, on }`, `L.spot({...})`. Loose thing: a row in ITEMS, then `L.drop('wallet', x, y, z, { owner:p })`, `L.take(who, 'coffee')`.
**Add a reaction**: general: `g.on('event', e => ...)`, set `e.taken = true` to answer for `e.to`, `e.seen = true` to let the witnesses react yourself. For one verb: `L.on('pet', e => ...)`. Simple ones: lines `ans` of the verb and `MOVE`/`SEE` in react.js. What the player is offered afterwards: REPLIES (after something was done to him), NEXT (after an answer).
**A passer-by does one**: `L.options(p, target)` -> verbs possible now, best first; `L.act(p, 'pet', cat, { by:e })` -> seconds it takes, 0 = not possible (too far, busy, wrong state). `by` = the event that led to it, so chains stay connected. `target` may be a Person, `'player'`, a Car, an animal or a Target from `L.near(p, 6, (t, d) => ...)`. Consent: `g.minds.will(p, verb, who)` is asked first if it exists.
**Event**: `{ kind, verb, t, who, to, what, x, y, z, k, r, tags, ok, n, by }`; who/to = Person, animal, car or 'player'; `ok` = welcome or successful; `n` = how often the player did it to this target. Shove, trip and hit send theirs when the arm starts; the blow itself comes .2-.4 s later through `g.combat` as `harm` of the same pair.

**Tests** (game open on a port, see tools/test/live.mjs): `node tools/life/check.mjs` = data without a browser; `node tools/life/all.mjs 8812 [part]` = every verb on every kind of target by the player and by passers-by: errors, reactions, one event each; part `keys` = tap, hold, choice, sitting.
**In files of others**: main.js (creates it after the missions), player.js (`g.life.input`, `g.life.hint`), touch.js (E is held as long as the finger is down), game.css (import), dialogue/index.js (import), audio/talk.js (the hero has the subtitle, everybody else a bubble), fx/breakables.js (`live[].e`).
