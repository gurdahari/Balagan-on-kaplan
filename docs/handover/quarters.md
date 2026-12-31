# Quarters: the city in pieces of 256 m

The game holds only what is near. The city lies in **quarters**, squares of 256 m: `i = floor(x/256)`, `j = floor(y/256)`, `y` to the north (`z = -y` in the game), file name `i_j`, for example `-2_0`.
A thing belongs to the quarter in which its **middle** lies; lines (kerbs, walls, markings, fences) are divided by their segments. Houses reach over the line, nothing is cut through them.

## Build
`tools/map/quarters.py` is the last step of a map build (25 s; `$S/work/venv/bin/python`): it reads the finished region packs named in `tools/map/regions.json` and writes, squeezed, into `game/assets/city/`:

| file | content |
|---|---|
| `base.pack.json` (0.9 MB with the strip) | everything that stays whole: terrain, street graph, trees, tables, list of quarters, a box for every house (far view), who lives and works where |
| `q/b<I>_<J>.pack.json` | the packs of 2 x 2 quarters by key, `{"-2_0": pack, …}`, `I = floor(i/2)`; one quarter has 39 kB in the middle, 146 at most |
| `q/m<I>_<J>.json` | 4 x 4 pieces of the large map by key, webp in base64, 2 px/m, north up; `I = floor(i/4)` |
| `map.webp`, `far.webp` | the whole map at 2 m/px; the ground from far above at 2 m/px: colours of the materials with trees and dark yards, alpha = lamp light by night. Frame of both: `box` in `base.pack.json` |
| `biz.json` | all businesses for the large map: `{kinds, list:[[x, y, kind, he, en, trust]]}` |

The published page may hold 512 files, therefore several quarters share one: centre and strip together have 80. Buffers are stored with whichever of these codes makes them smallest (`tools/publish/squeeze.py`, read by `unsqueeze` in `core/util.js` and `tools/pack.py`): `d` differences over a stride, `z` signs folded, `c` columns one after the other, `q` floats as whole numbers of 1/q; heights are rounded to millimetres. `packFile(i, j)` and `mapFile(i, j)` of `world/maker.js` name the file, `fromFile(url, key)` of `core/util.js` reads one thing out of it.
`quarters.py -2_0 -1_0` writes only these packs (and the base). Region packs (`city.pack.json`, `dna.pack.json`, `places.json`, `ao.webp` of today's area) are input only: not published, not read by the game.

### A new region
One more line in `regions.json`: `{"id":1, "name":"beach", "city":…, "dna":…, "places":…, "ao":…}` (paths from the root of the repo). `id` never changes, the order does not matter for numbers.
- `city` and `dna` have exactly the buffers and meta that `build_city3.py` and `dna.py` write for region 0; `places` and `constr`, `trench` may be missing. Positions in 1/20 m (`bv cv pp`) may be `f32` instead of `i16`: `i16` ends at ±1,638 m. Everything stays in the one coordinate frame of the city (x east, y north).
- **Whole for all regions: the street graph.** `lm lp lo lc nx xw pn pe` and `names classes nsig` of ALL streets in one pack; name it with `"graph":"game/assets/city/graph.pack.json"` beside `regions`. Without that line the graph of region 0 is used. The link numbers seed kerb colours and lights.
- **Whole for all regions: the terrain.** Each region brings its window `tg` + `terrain {x0,y0,cell:32,nx,ny}` on the common raster (x0 and y0 differ by multiples of 32); the splitter joins them, the first region wins where windows overlap; so heights have to agree along the seam.
- **Who is responsible for a place** stands in `tools/map/region.py` (`PARTS`, `owner(x, y)`): 0 = x >= -1184 and y -608 to 1056, 2 = the rest east of x = -1184 (bands in the north and south, pieces of Rothschild and Ben Gurion beyond the frame), 1 = everything west of it. A thing (ground triangles by their centre, houses by their middle) is taken from that region alone, and so is the raster of the ground. The lines lie on the 32 m grid on which every region cuts its ground, so nothing overlaps. `play` = where one can be active (`areas` in the base), `data` = how far a region has houses and ground. Cars and trees of region 2 that would grow into those of region 0 at the line are left out.
- **The edge of the map:** `rim()` puts a hoarding along the outline of all regions together, 1.2 m inside, not in deep water and not through houses (but under those on columns).
- **Numbers never change**, because they seed every random look and other modules remember them: house `region*20000 + index`, prop `region*1000000 + index`, parking bay `(region*400000 + index)*4`, fence `region*100000 + index`. To rebuild a region without shuffling, give the numbers yourself: `bk` (u32 per house), `pk` (u32 per prop).
- A house on which a hand-made place stands (`meta.replaces` of `assets/landmarks/*.pack.json`: municipal number, name, or `at:x,y`) gets the flag 512 by itself. So run `quarters.py` again after a landmark changed its `replaces`.
- **Bays of the shops**: `tools/rooms/settle.mjs` decides behind which bay every business gets its room and writes `fronts.json` (`"fronts"` in `regions.json`, one table for all regions, houses and things by number): `at` and `shut` (bays), `aside` (lamps, trees, hydrants, stops that stood in front of a door and where they stand now), `inst`, `full`, `edges` (houses of `data/institutions.js` that one can enter, those that belong to one institution alone, and their walls at the gate that count as walls at the street). The splitter puts all of it into the packs, the game itself moves nothing. It reads the quarters, so the order is: `quarters.py`, `node tools/rooms/settle.mjs`, `quarters.py` again. When the number of houses has changed the old table is left out and the splitter says so.
- New kinds of ground need a colour for the map (`COL`) and for the far view (`SKIN`) in `quarters.py`.
- The last line of the output lists what was dropped and why: read it.

## Pack of a quarter
`meta`: `i, j`; `props [[name, first, count]…]`; `biz [[house, x, y, kind, he, en, trust, face, bay, width, record]…]` (house = place in this pack, `kind` in `kinds` of the base; face, bay and width only when the bay is settled; record = the row of `data/institutions.js`, only for an institution); `full [[house, record]…]` houses that belong to one institution; `shut [[house, face, bay, 1 shutter down | 2 plain wall]…]`; `lm {name: house}`. Missing buffer = nothing of the kind.
"Local" = 1/20 m from the south-west corner of the quarter, `i16`. Everything else in metres of the city.

| buffer | content |
|---|---|
| `gt` f32 ·6 | ground tiles of 128 m: `i, j` (of 128 m), first vertex, vertices, first index, indices |
| `gv` u16 ·2, `gh` i16, `gl` u8, `gi` u16 | x, y in the tile (`(v-400)/200` m), height over the terrain in mm, kind of ground, triangles (numbers within the tile) |
| `walls` f32 ·8, `wallk` u8 | retaining walls: x0 y0 x1 y1, bottom and top at both ends (over the terrain); kind |
| `cv` local, `cn` u16, `ck` u8, `cs` f32 | kerbs: points, points per piece; per segment bit 0 = pavement on the other side, bits 1–2 = paint (1 blue-white, 2 red-white); length before the piece (rhythm of the paint) |
| `marks` f32 ·7, `ml` i16 ·2 | road markings as in the region pack; level of the lane at both ends in cm |
| `ar` f32 ·4, `al` i16 ·2 | arrows and the level at their ends |
| `fn` f32 ·6, `fk` u32 | garden walls, railings, hedges; number |
| `hf` f32 ·5 | hoardings of building sites: x0 y0 x1 y1 colour |
| `bn` u16, `bv` local, `be` u8, `bm` f32 ·6 | houses: rings and points per ring, points, kind of each edge (0 yard, 1 party wall, 2 on the street line, 3 to the street but set back), measures `h floors style flags mh host` |
| `bk` u32, `bid` u32, `by` u16, `br` u8 ·3 | number, municipal number, year, tint |
| `dk` u8, `era fl add wear fin bal c1 c2` | is there a record; the record (docs/handover/facade_system.md) |
| `ad` u16 ·5 | addresses: house, street (`streets` of the base), number, edge, place on it in dm |
| `ro` u32, `ri` i16 ·7 | roof outlines: from–to per house, rows |
| `bo` f32 ·5 | places for interiors: house, edge, place on it, width, depth |
| `ov` local, `on` u16, `oh` f32 | outlines and heights of the neighbours across the line (no balcony grows into them) |
| `pp` local, `pa` i16 ·2, `pk` u32 | props: place, turn and size in 1/1000, number |
| `park` f32 ·4, `sk` u32 | parking bays; number |
| `sg` f32 ·6 | traffic lights: x, y, level, yaw, 1 = mast over the street, link of the graph |
| `ao` u8 128 × 128 | light from the sky, 2 m, first row north |

`base.pack.json`, `meta`: `q` 256, `play` (rectangle round all regions), `areas` (`play` of each region), `data`, `box` (frame of the pictures), `terrain`, `styles eras kinds streets names classes nsig trench constr mil attribution`, `quarters [[i, j, houses, boxes]…]`. Buffers: `tg`; the graph; `lk` u8, one per link: bit n = lane n is wide enough for traffic; the trees of the whole city (seen from everywhere, 6 bytes each): `tn` u16 trees per quarter, `tp` i16 ·2 local, `tk` u8 kind, `ts` u16 size in 1/1000; `sb` i16 ·8 and `sc` u8 ·4, the boxes of the far view in the order of `quarters`: middle (local), width, depth in 1/20 m, yaw in 1/10000, bottom and top over the terrain in 1/20 m, style; colour, floors. Every house with somebody in it: `wn` u16 houses per quarter, `wp` local ·2 middle, `wk` u8 0 flats, 1 offices, 2 tower, 3 hotel, `wi` u32 number.

## In the game: `g.quarters` (`game/js/world/quarters.js`)
```js
g.quarters.use({ name:'rooms', r:120,           // metres from the camera or the player to the edge of the quarter; may be a function
  get:q => fetch…,                              // optional: what has to be fetched first, a promise; load gets the result
  *load(q, got) { …; yield; …; return mine; },  // a function, or a generator that yields after about 1 ms of work
  free(q, mine) { … } });                       // everything away again: geometry, textures, colliders, listeners; may be a generator too
await g.quarters.need(x, z, 160);               // before anybody is put somewhere: resolves when all quarters within 160 m are complete
const let_go = g.quarters.hold(x, z, 200);      // keeps a place while nobody stands there (a rally); let_go() ends it
g.quarters.blind(x, z)                          // true = nothing to stand on there yet; blind(x, z, 'houses') = nothing to look at
g.on('quarter', (q, there, name) => …);         // there: `name` has just loaded; not there: `name` is about to free, its things are still in q.own[name]
g.quarters.place({ id, x, z, r, size, load(made, q), free(own, q) });   // a large hand-made place comes by its own distance
```
- `q`: `key i j`, `x0 z0 x1 z1` (corners), `x z` (middle), `meta`, `buf`, `on` (names that have loaded), `own` (what they returned), `houses` (list of its houses), `built` (`units gates shopfronts` of these).
- Users load in the order in which they signed on and free in the opposite order. Free comes 96 m later than load. At most 3 ms per frame are spent while somebody plays, 30 ms under a black screen. The camera's speed is looked 4 s ahead.
- Each thing belongs to one quarter, by its middle; `load` never asks for a neighbour, it may not be there.
- **Teleports need nothing special**: when the player stands where `blind()` is true, the game goes black and waits (`late()` in `main.js`), and `player.place()` finds the ground afterwards. Whoever puts *others* somewhere far away calls `need` or `hold` first; a vehicle over ground that is not there yet is put back on the terrain until it comes (`cars.rescue`); `g.missions.focus` adds places that a mission watches.
- Asked for something that is not loaded, the city answers "nothing there": `buildings.at()` null, `ground.surface()` 255. Terrain (`city.T`), graph (`g.graph`) and trees know everything, always.

| user | metres | what |
|---|---|---|
| `ground`, `houses`, `light`, `masts` | `g.far`: low 512, medium 640, high 900, ultra 1200 (`?far=` for tests) | streets, kerbs, markings, fences; houses with façades; lamps in the light map; high masts |
| `plants` | view distance of the preset | trees, out of the base pack (`base:true` = needs no quarter pack) |
| `signals`, `parked`, `props` | at most 330, 420, 320 to 580 | traffic lights, parked cars, street furniture |
| `trunks`, `dining` | at most 300 | colliders of trees; terraces |
| `solid` | 220 | colliders of ground, walls and houses, in pieces of 64 m |

Beyond `g.far` stands the **far view** (`world/afar.js`): one box per house and one ground plate for the whole city, 88,000 triangles, one draw call, always in memory; a quarter hides its part while it is there itself.

### Things of the whole city that other modules ask for
`g.city.meta.quarters` all quarters; `g.biz` all businesses (`biz.json`); `g.city.buf.wn wp wk wi` all houses for the lives of the people (`cityOf` in `life/citylogic.js`; never make them from `buildings.list`, or a life changes with the way somebody came); `g.props.all(name)` places of all props of a kind that are loaded; `g.buildings.list` the loaded houses, `g.buildings.rev` counts up whenever houses come or go (keep an index and make it anew when the number differs); `g.plants.kinds`; `g.dining.at` tables by shop; `g.nights.few(list, 1 | -1)` a few more lamps; `g.phys.quarter / free / patch / unpatch / forget` colliders that come and go.

### How it is made
- `world/qworker.js` (one worker) fetches the packs (the download begins with the request, the work goes in order; files stay in the worker, squeezed) and runs `world/maker.js`: triangles of ground and houses, sorted for the pools of `render/multi.js`, and the colliders. The page only copies finished blocks to the graphics card, at most 512 kB per step. So `maker.js` and the `make()` of `ground.js` and `buildings.js` with all they call may use neither the page nor three.js objects that live on the graphics card.
- Fixed colliders have no body: a common one makes Rapier go through all of its colliders after each change.
- Large hand-made places: `node tools/landmarks/far.mjs` (stage.sh runs it) makes `far.pack.json`, the far parts and the list of all parts of every place; the full pack is loaded by distance. Run it and `quarters.py` again after a change of a landmark pack.
- Pages opened with `?manual` (all test scripts) fetch every pack at the start and do everything at once on the page: `game.shot()` and `game.run()` load what is missing before they go on. To test the real way open the page without it. `?far=2000` sets the radius, `?multi=0` plays a graphics card without `WEBGL_multi_draw`. `?worker=0` makes the quarters on the page, as in a browser that cannot start the worker.
- Published the modules lie in a few files (`tools/publish/bundle.mjs`). `world/qworker.js` is a second entry there: it keeps its name beside the file that starts it and shares the common file with the page.
