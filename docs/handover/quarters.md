# Quarters: the city in pieces of 256 m

The game holds only what is near. The city lies in **quarters**, squares of 256 m: `i = floor(x/256)`, `j = floor(y/256)`, `y` to the north (`z = -y` in the game), file name `i_j`, for example `-2_0`.
A thing belongs to the quarter in which its **middle** lies; lines (kerbs, walls, markings, fences) are divided by their segments. Houses reach over the line, nothing is cut through them.

## Build
`tools/map/quarters.py` is the last step of a map build (22 s): it reads the finished region packs named in `tools/map/regions.json` and writes, squeezed, into `game/assets/city/`:

| file | content |
|---|---|
| `base.pack.json` (0.4 MB) | everything that stays whole: terrain, street graph, tables, list of quarters, a box for every house (far view) |
| `q/<i>_<j>.pack.json` (45 kB on average, 85 at most) | one quarter |
| `q/<i>_<j>.webp` | its piece of the large map, 2 px/m, north up |
| `map.webp`, `far.webp` | the whole map at 2 m/px; the ground from far above at 2 m/px, colours of the materials, with trees and dark yards. Frame of both: `box` in `base.pack.json` |
| `biz.json` | all businesses for the large map: `{kinds, list:[[x, y, kind, he, en, trust]]}` |

`quarters.py -2_0 -1_0` writes only these packs (and the base). Region packs (`city.pack.json`, `dna.pack.json`, `places.json`, `ao.webp` of today's area) are input only: not published, not read by the game.

### A new region
One more line in `regions.json`: `{"id":1, "name":"beach", "city":…, "dna":…, "places":…, "ao":…}` (paths from the root of the repo). `id` never changes, the order does not matter for numbers.
- `city` and `dna` have exactly the buffers and meta that `build_city3.py` and `dna.py` write for region 0; `places` and `constr`, `trench` may be missing. Positions in 1/20 m (`bv cv pp`) may be `f32` instead of `i16`: `i16` ends at ±1,638 m. Everything stays in the one coordinate frame of the city (x east, y north).
- **Whole for all regions: the street graph.** `lm lp lo lc nx xw pn pe` and `names classes nsig` of ALL streets in one pack; name it with `"graph":"game/assets/city/graph.pack.json"` beside `regions`. Without that line the graph of region 0 is used. The link numbers seed kerb colours and lights.
- **Whole for all regions: the terrain.** Each region brings its window `tg` + `terrain {x0,y0,cell:32,nx,ny}` on the common raster (x0 and y0 differ by multiples of 32); the splitter joins them, the first region wins where windows overlap; so heights have to agree along the seam.
- `play` is the rectangle that a region is responsible for, `data` how far it has houses and ground for the view. Overlaps solve themselves: a thing (ground triangles by their centre) is taken from the first region whose `play` holds it, outside of all `play` from the first whose `data` does. Cut the ground at the seam line in both regions, else triangles across the seam overlap by their half.
- **Numbers never change**, because they seed every random look and other modules remember them: house `region*20000 + index`, prop `region*1000000 + index`, parking bay `(region*400000 + index)*4`, fence `region*100000 + index`. To rebuild a region without shuffling, give the numbers yourself: `bk` (u32 per house), `pk` (u32 per prop).
- A house on which a hand-made place stands (`meta.replaces` of `assets/landmarks/*.pack.json`: municipal number, name, or `at:x,y`) gets the flag 512 by itself. So run `quarters.py` again after a landmark changed its `replaces`.
- New kinds of ground need a colour for the map (`COL`) and for the far view (`SKIN`) in `quarters.py`.
- The last line of the output lists what was dropped and why: read it.

## Pack of a quarter
`meta`: `i, j`; `props [[name, first, count]…]`; `biz [[house, x, y, kind, he, en, trust]…]` (house = place in this pack, `kind` in `kinds` of the base); `lm {name: house}`. Missing buffer = nothing of the kind.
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

`base.pack.json`, `meta`: `q` 256, `play` (rectangle round all regions), `areas` (`play` of each region), `data`, `box` (frame of the pictures), `terrain`, `styles eras kinds streets names classes nsig trench constr attribution`, `quarters [[i, j, houses, boxes]…]`. Buffers: `tg`; the graph; `sb` i16 ·8 and `sc` u8 ·4, the boxes of the far view in the order of `quarters`: middle (local), width, depth in 1/20 m, yaw in 1/10000, bottom and top over the terrain in 1/20 m, style; colour, floors.

## In the game: `g.quarters` (`game/js/world/quarters.js`)
```js
g.quarters.use({ name:'rooms', r:120,           // metres from the camera or the player to the edge of the quarter; may be a function
  get:q => fetch…,                              // optional: what has to be fetched first, a promise; load gets the result
  *load(q, got) { …; yield; …; return mine; },  // a function, or a generator that yields after about 1 ms of work
  free(q, mine) { … } });                       // everything away again: geometry, textures, colliders, listeners
await g.quarters.need(x, z, 160);               // before anybody is put somewhere: resolves when all quarters within 160 m are complete
const let_go = g.quarters.hold(x, z, 200);      // keep a place while nobody stands there (a rally); let_go() ends it
g.on('quarter', (q, there) => …);               // after everybody has loaded; before anybody frees
```
- `q`: `key i j`, `x0 z0 x1 z1` (corners), `x z` (middle), `meta`, `buf`.
- Users load in the order in which they signed on and free in the opposite order. Free comes 96 m later than load. At most 3 ms per frame are spent while somebody plays, everything at once under a black screen.
- Each thing belongs to one quarter, by its middle; `load` never asks for a neighbour, it may not be there. What is larger than a quarter and seen from afar (hand-made places) is not hung on a quarter but loaded by its own distance: `world/landmarks.js`.
- Asked for something that is not loaded, the city answers "nothing there": `buildings.at()` null, `ground.surface()` 255. Terrain (`city.T`) and graph (`g.graph`) know everything, always.
- Pages opened with `?manual` (all test scripts) fetch every pack at the start, and `game.shot()` and `game.run()` load what is missing before they go on.
