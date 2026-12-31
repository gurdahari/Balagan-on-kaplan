# Buildings and things that break (helper `damage`)

Rule of the owner (docs/orders/damage.md): everything can break, it only depends on logical physics. So every blow is an energy in joule and every material has a strength. A punch or a kick does nothing to a house.
Step 1 is done (this document). Steps 2 (strong means: excavator with a ball, gas, tanker, holes over storeys) and 3 (tape, fire engine, scaffolding) are open.

## One entrance
`g.damage.hit(x, y, z, nx, ny, nz, { E, r, how, by, ... })` or the same as one object `{ x, y, z, nx, ny, nz, E, ... }`. how = fist foot thing bullet car lorry blast; E joule; r metres; by = 'player', Person, car or null. Answers `{ mat, broke, open }`: open = a bullet or a thing goes on through it. `g.damage.blast(x, y, z, E, { by, not, fire })` for a pressure wave (`fx/blast.js`). Vehicles come by themselves: `sweep(c)` (fronts, fences, called by breakables.js) and the message `crash`.
What broke is told once: `g.emit('event', { kind:'broken', what, mat, value, B, shop, id, ... })`; alarm of the shop, keeper, witnesses and police listen to it. `near(x, z, r)` = what is broken there.

| file | does |
|---|---|
| `game/data/materials.js` | strength and look of all materials (`MAT`: J that chip, `nose` = J per square metre of the five stages of a wall), parts (`PARTS`), fences, glass, days until repair (`DAYS`), prices |
| `game/js/fx/damage.js` (`g.damage`) | what a blow does: `glass`, `chip`, `part`, `burst` (front of a shop), `tear` + `scar` (wall), `pillar`, `dentLeaf` (doors, shutters), `shell` (floor and walls behind a front that is out) |
| `spot.js` | only asks: which house, side, bay, pane, part of the kit, material is at a point; `door()` = roller door that is only drawn on the wall |
| `marks.js` (`g.damage.marks`, `.bits`) | all marks in ONE draw call (kinds `MK`, shader), loose pieces and rubble in one more; at most 40 real bodies, they sleep after 4 s |
| `cut.js` | takes pieces out of the pools of houses and ground (reads the triangles back from the graphics card over some frames) and out of the colliders |
| `fence.js` | garden walls, hedges, railings, hoardings: the lines come with the quarter (`q.buf.fn/hf`) |
| `aftermath.js` (`g.damage.after`) | the short list per house (localStorage `bk.damage`), boards, patches, repair by days; `heal()` = everything whole at once |
| `tools/textures/marks.py` | draws `game/assets/tex/damage.webp` (about 45 s) |

## How things break
* **Wall**: five stages: scratch, flakes, plaster off, blocks bare and cracks, hole with a dim room behind it. The hole is a picture on the wall (a car does not get in). The core belongs to the year of the house (`coreOf`): hollow blocks, silicate bricks, sandstone, concrete; at an axis of the facade a concrete column with rusty bars comes to light. `clear()` moves the hole to where the wall is free: never over a window, a door, a corner or the roof.
* **Front of a shop, entrance, garage of the kit**: goes out above `PARTS.front/wood/shutter`; real opening, one can drive and walk in. Real rooms (world/rooms) are told by the uniform `uCr`: the front of the room is lifted out, furniture in the way is flattened, plants stay. Next day boards and room shut, days later everything as before.
* **Roller doors that are only drawn** (2600 in the city): torn slats and a dark room as a mark, then a board.
* **Panes**: old glass falls in shards, safety glass in crumbs, web glass holds with cracks; one owner per pane (`panes`), also for shots.
* **Synagogue, school, hospital, embassy, court ...** (`KEEP` in materials.js, `safe(B)` in spot.js, `kept()`): glass breaks, plaster comes off, no front goes out and no wall opens. Shops of others in the same house break as everywhere.
* **Pressure wave** (`fx/blast.js`, numbers `WAVE` and `GAS`): walls close by, people, cars and loose things at once, then fronts, then pane after pane at the speed of sound; one ray per pane, a wall in between leaves an eighth. At most 60 panes (weak computers 25). Users: a burnt out car (`guns.js boom(c)`, 0.5 MJ, panes within some metres), a gas bottle (20 MJ).
* **Fences, kiosk, bus stop**: cut open or knocked over; **pillars of an arcade** are chipped and carry on.

## From afar
Marks are drawn at every distance (thin cracks fade between 45 and 90 m). Beyond the reach of the kit (68-110 m) a house has only its painted wall: `distant(G)` puts a dark opening there (glass kind, `how` 4), it is thrown away in the shader as soon as the house is dressed (`uDr`). Broken panes do the same. Pieces of cut fences vanish at the same distance as their neighbours (`Rest` in cut.js).

## Lines in files of others
main.js (creates it), breakables.js `sweep` (first line) and `BRK`, props.js (three boxes of a bus stop share `o.all`), maker.js (`fn`, `hf` stay), facades.js `bake()` (`damage.dress`), rooms/index.js (doors that are out), rooms/mat.js (`uCr`), combat/guns.js `ray()`, combat/panes.js (only lamps), combat/heat.js `phone()` (a keeper in a scene is no witness), tools/test/{nogl,guns}.mjs.

## Test
`node tools/test/damage.mjs [-v] [--only=blows,cars,low,kept,blast,street,corners,rooms,days]`: hits by numbers and with real cars at ten kinds of fronts, low houses with corrected heights, institutions, street furniture and fences, shops at corners and behind pillars, a room that is open, five days. About 100 s in all. `node tools/test/guns.mjs --only=things` for shots.
When nothing breaks a frame costs 0.0002 ms. In the worst frame of a crash the breaking itself takes 0.6 ms (pillar) to 4.3 ms (shop front from a photo), measured in Node on this computer, without the graphics card; not measured on a weak computer.

## Not done, ideas for step 2
* `fx/breach.js`: one material and one mesh per damaged house for holes over storeys (rim, slab edges, bent bars, dark rooms, heap), `Cut` on walls, trim and rails, kit parts away with `facades.hide(B, g, i, 1)`. The drawn roller doors can become real openings with the same code.
* A pillar is only gone by a lorry of 80 km/h and more; concrete never by a car. `safe(B)` > 0: no hole, no fall, also not by gas.
