# Handover: facades of all buildings (saved in the middle of the work, 28 Dec 2026, about 20:35 UTC)

Files: `game/js/world/buildings.js`, `game/js/world/facades.js`, `tools/map/dna.py`; made by them: `game/assets/city/dna.pack.json`, `game/assets/tex/facade_open.json`.
Houses come and go with their quarter (docs/handover/quarters.md): `tools/map/quarters.py` cuts `city.pack.json` and `dna.pack.json` into quarters, so run it after `dna.py pack`. `buildings.js` `make(q)` runs in a worker and gives finished blocks, `add(q, m)` copies them to the graphics card, `drop(q)` frees them; `facades.forget(q)` lets the baked kit of a quarter go.

## How it works
* `dna.pack.json`: one record per building (era, flags, colours, address, wear, roof contents), found by municipal id; in the quarters it stands beside the house (`dk era fl add wear fin bal c1 c2`).
* `design(B)` composes every house (columns of windows, balconies, stairs, entrance, shops), always the same for the same building. The result goes into a layout texture, 4 bytes per bay:
  R tile | 64 mirrored | 128 balcony; G shutter drop | tint << 4; B seed of the flat (offices: of the tenant); A paint | 4 slab above | 8 patch | light state << 4.
* `facades.js` bakes the kit parts of near houses into one mesh per house and level (far level up to 26+84*detail m, near level up to 7+23*detail m, 11 m at low). `setDressed` hides the light version underneath.
* Preset switch, optional: `facades:{ far, near, max, ms }` (metres, metres, houses, milliseconds per frame).

## Done
* Records for 6192 buildings, 278 with photo survey data, 2941 with an address, 522 preserved.
* Kit dressing: balconies, sills, bars, awnings, coolers, pipes, cables, laundry, entrances and shops with real rooms, house number plates, open pilotis with lobby and columns, scaffolds, roofs.
* `dna.py roofs`: heaters, solar fields and stairhouses measured from the 2026 aerial photo, 3164 buildings measured, 14313 items.
* Night: light states (flats, TV, curtain, stairs, tenants on whole floors, lift core, entrance hall, open/closed shop, balcony lamp). GLSL `lampOf` (`LAMP` in buildings.js) is shared by walls and kit; landmark packs get the same tenant logic from floor, bay and part seed. `uEve` = share of lamps on, by hour (`evening(h)`, called from facades.js). `LAMPS` lets street light fade above 4 m on walls. Towers of the city list can have a light line on the roof edge (`plinth()`).
* `replaces` of landmark packs works with names, municipal ids and `at:x,y` (map metres): 56 buildings were left out at the last load.

* Coolers (31 December): tile 26 (old offices with two coolers beside each window): which of the two are missing stands in the second byte of the bay (1 upper, 2 lower, share by house); the wall shader puts bare wall there (`gCo` in `rm()`), the kit hangs the rest. `cooler()` in `facades.js` chooses the part: the more worn the house, the more often `ac_split_c` (rusty, stains on the wall, loose pipes).

## Open
1. Budget. Goal: Kaplan x -420..440 at medium 60 draw calls and 250 k triangles for buildings + facades, low half of that. Not started in code. Measured at medium, 20:00, before that work:
   main pass 93-132 calls and 152-625 k triangles; sun shadow passes 22-37 calls and 24-195 k on top. Kit houses are only 7-13 calls and 8-40 k of it.
   The cost is the static city: 111 blocks of 256 m, each drawn as `walls` + `trim` at full detail to the horizon (all together walls 236 k, trim 565 k, small 598 k, rails 41 k, signs and awnings 65 k triangles).
   Plan: (a) near cells of 128 m with today's full detail only within about 40+230*detail m; (b) for the rest one mesh per region of about 700 m in one material without relief and rooms: outline simplified by about 1.3 m, balconies painted in the shader from the 128 bit, flat roof, heaters and stairhouses only when the camera is high; (c) leave out dressed or near houses by rewriting the tail of the index buffer instead of the `uDr` texture, then the custom depth materials can go; (d) signs and awnings as one instanced list each, nearest first; (e) near kit level only for parts within some metres of the camera height. Expected about 35 calls and 130-200 k triangles. This is an estimate, not a measurement.
2. Night: the last tuning (more lit flats, brighter rooms, softer balcony glow) was loaded without errors but not judged in several streets. Not looked at: lit balcony ceilings from below, closed shops, 23:00 and later, low preset at night. Red lamps on tower tops are not made.
3. Another helper corrects tower heights and rebuilds `city.pack.json`: afterwards run `dna.py pack`. Also run it when `tools/facades/survey/*.json` has grown, and `dna.py openings` when the kit pack or the facade tiles change.
4. Never checked: high and ultra presets, walking and collision under pilotis, scaffold sites, Sarona stone houses close up, dev/model.html after the last changes.
5. **Arcades of Ibn Gabirol** (houses of 1950 to 1975 between Kaplan and Arlozorov stand on pillars over the pavement; the most visible thing still missing on this street). `B.arcade` is read from the photo survey, nothing is built. Worked out, not written:
   * One street front per house (the one on Ibn Gabirol), depth D = 3.4 m, only houses with `B.shops`, no `B.open`, at least 9 m deep. Where the faces get their role: `f.arc = { ...f, S:` every segment moved by -D along its normal `}`; the two faces beside it get `o0` / `o1` = D (no ground floor on this piece, no shop in these bays).
   * `fronts()`: `p: f.arc ? on(f.arc, t) : ch?.p`. Kit parts, steps, gates (so also rooms and doors) and the print on the glass already follow `o.p`.
   * `shell()`: from `B.gf-.42` up wall and `solid` on `f`, below that `plain()` and `hard()` on `f.arc` with `B.gf-.3` as top (no `lid`). `shopSigns()`: all `Buildings.on(f, ...)` on `f.arc`, no awnings, no `around()`, boards at most up to the ceiling.
   * Ceiling, beam, floor (terrain + .145, with `cq`) and columns as in `pilotis()`; a closing wall where the neighbour has no arcade.
   * `facades.js`, `wall()`: everything below `B.gf-.6` on `f.arc`; pipes start at `B.gf` as with `pil`. `multi.js`, `sight.put`: leave these houses out like `pil`. `dining.js`: the floor under the arcade counts as paved.
6. Not made: fences and gates, corner balconies round the edge, survey fields `edges.bays`, `crown`, `shutters`.

## Commands
* Python with shapely, numpy, scipy, PIL: `python tools/map/dna.py openings | roofs | pack` (`pack` is the default, about 4 s).
* `roofs` needs the zoom 20 photo tiles in `$GISDATA/tiles/2026/20/{x}_{y}` (scratch only, `tools/map/aerial.py` fetches single areas); it stops after 48 s, start it again until "left 0". It writes `roofs.pkl` into the work folder. Without that file `pack` keeps the roofs that are in the present `dna.pack.json`.
* Look: `node tools/test/live.mjs 8794 'manual&q=medium'`, then `curl 'localhost:8794/shot?out=/abs/x.png&cam=x,h,z,tx,th,tz,fov,hours,weather'`, `curl localhost:8794/js -d 'JSON.stringify([window.__errs, game.facades.stats])'`, `/reload`, `/quit`.
* Good night views: `120,1.7,-66,260,12,-80,64,20.5,clear` (Kaplan east), `0,14,-40,150,10,-72,58,20.5,clear`, `60,30,40,330,75,-20,16,20.5,clear` (towers), `-839.24,1.7,313.98,-817.65,7.54,334.81,50,21,clear` (street with flats).
* Calls and triangles per mesh kind: wrap `game.R.r.renderBufferDirect`, count `geo.drawRange` / index count per `object.name` (`walls`, `trim`, `small`, `rails`, `fac<id>`, `plates`), then `game.R.render(.016, game.time, game.R.cam.position)`; the shadow pass is the one with an orthographic camera.

## Known faults
* Roof measuring finds roughly half of the solar heaters (judged by eye on two photo crops); a few boxes sit on dark courtyards; stairhouses only where a clear shadow is seen. Buildings without a measurement get a guess.
* Roller shutters flicker as fine lines at about 20 m.
* Near level of one house is 13-76 k triangles.
* Streets are too bright at night under white lamps (light map, `uLampK` 2.7 in sky.js, not my file): walls are corrected in my materials, ground, hedges and trees are not.
* Small bright windows and stars look like little crosses: sharpen filter of the renderer.
