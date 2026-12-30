# Hand-modelled places

Loader: `game/js/world/landmarks.js`. File: `game/assets/landmarks/<id>.pack.json` (written with `tools/pack.py: write_pack(path, meta, buffers)`), listed in `game/assets/landmarks/index.json` (`["azrieli","habima",...]`). A place comes when the camera is nearer than its own distance (tall or wide = earlier) and goes again; until then its `far` parts stand there: they and the lists of all parts lie in `far.pack.json`, which `node tools/landmarks/far.mjs` makes out of all packs. Run it after every change of a pack (`tools/publish/stage.sh` does it too), and `tools/map/quarters.py` when `replaces` has changed. Static parts of all places are drawn together (`render/multi.js`); only what turns or belongs to the life inside is a mesh of its own (`L.parts`).

Axes: three.js, metres, **X = east, Y = up, Z = south** (map y north = -Z). `origin` = `[map x, map y, absolute height]` of local (0,0,0).
Map coordinates and real footprints: `tools/map/sources.py` (`buildings(area)`, `LAND`, `AT`), ground height `tools/map/terrain.py: T(x, y)`, aerial photo crops for reference `tools/map/aerial.py`, plan drawing `tools/map/plan.py`.

meta
* `id`, `origin`, `replaces`: list of landmark keys (see `LAND`/`AT`) or municipal building ids whose generated building disappears.
* `parts`: `[{name, kind, v0, v, i0, i, near?, far?, indoor?, seed?, cast?}]`. `near`/`far` = visible only between these distances from the origin (use a detailed part up to ~250 m and a simple one beyond; interiors `far` ~160). `indoor` = brightness 0.6..1.2 for rooms (no sun, own light).
* `zones`: `[{name, box:[x0,y0,z0,x1,y1,z1], indoor:true|false, sound:'mall'|'cafe'|'theatre'|...}]`
* `spots`: `[{kind, x, y, z, yaw, ...}]` places where people stand or things happen: `keeper` (behind a counter, `shop:'cafe'`), `customer`, `seat`, `guard` (security at an entrance), `stand`, `door`, `lift` (`to:[x,y,z]`), `escalator` (`to:[x,y,z]`), `atm`, `item` (`what`), `stage`, `view`. yaw 0 faces +Z.
* `walk`: `{nodes:[[x,y,z]..], links:[[a,b]..]}` where people may walk inside and to the doors outside.
* `colliders`: `[{c:[x,y,z], h:[hx,hy,hz], yaw?}]` boxes; and/or a collision mesh in buffers `cp` f32x3, `ci` u32 (floors, ramps, walls; escalators as ramps). Everything a body can touch needs collision; keep it simple, no thin slivers.

buffers (indices of a part are relative to its `v0`)
* `p` i16x3 centimetres, `n` i8x3 (x127), `c` u8x3 colour/tint (sRGB-ish values, multiply the texture), `l` u8, `f` i16x2 (only used by facade), `ix` u32.
* kind `world`: `l` = surface layer from `assets/tex/mat.json` (0 asphalt, 2 pavers, 4 limestone, 8 concrete, 9 plaster, 10 roof whitewash, 11 roof tiles, 12 deck, 13 terrazzo, 14 mall marble, 15 parquet, 16 carpet red, 17 ceiling panels, 18 rough stone, 26 brushed steel, 27 black stone, 28 brick, 29 white ceramic, 30 veneer ...). Mapped automatically in world space.
* kind `facade`: `l` = tile index from `assets/tex/facade.json` (one tile = 3.2 x 3.2 m bay with real relief, glass, rooms behind it and night light), `f` = bay coordinate x256 (u along the wall to the right seen from outside, v up; whole numbers = bay borders; v < 1 counts as street floor). Tint only affects painted wall.
* kind `plain`: `l` = 0 matt, 1 satin, 2 metal, 3 chrome, 4 polished stone/gloss.   kind `glass`: transparent, tinted by colour.   kind `glow`: lamps and lit signs (bright at night, indoors always).

Quality bar: recognisable at first sight to someone who lives there, correct proportions, crisp edges with small bevels or trims, enough depth (columns, mullions, ledges, soffits, railings, light strips), no flicker (no coplanar faces, at least 2 cm apart), counter-clockwise faces seen from outside, max ~250k triangles near + ~8k far per place.
Real shops with their real names and marks (`game/data/brands.js`, switch `BRANDS.real`); an invented name only where nothing is known. No portrait of a real person. No copy of a protected artwork: put an original sculpture in its place.

Look at it: `node tools/test/live.mjs 8790 'manual&id=<id>'`, then `curl 'localhost:8790/reload?page=dev/model.html'` and `curl 'localhost:8790/shot?out=/abs/file.png&cam=x,y,z,tx,ty,tz,fov,hour,clear'` (local coordinates of the first id). Use your own port; stop it with `/quit`. The computer is shared by several people: one browser each, no loops of pictures, every command under a minute.

## Life inside (`game/js/world/inside.js`, texts in `game/data/mall.js`)
- `PLACES` in `mall.js` lists the landmarks with life: azrieli, sarona_market, sarona, habima, habima_square. For each: names of the floors, sign texts, posts (keeper, guard, usher, actor), rooms that are lit as indoors.
- The pack's `meta` gives `walk` (graph for people), `shops` (names, kind, floor, place of the keeper, door, box of the room), `stairs` (moving stairs: `p` foot, `q` head, `w` width, `n` steps, `up`), `spots` (seats, counters, lifts and so on) and `signs` with `text_he` / `text_en`. The step shader draws all moving stairs in one mesh; whoever stands on one is carried.
- Number of people by quality: 70 / 150 / 230 / 310, mostly on the player's floor. Deep inside a building the city outside is drawn in a short range only (`R.deep`).
- To change what a shop sells, a price or what people say: edit `game/data/mall.js` only. No new pack is needed.
