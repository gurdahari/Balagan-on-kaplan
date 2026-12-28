# Hand-modelled places

Loader: `game/js/world/landmarks.js`. File: `game/assets/landmarks/<id>.pack.json` (written with `tools/pack.py: write_pack(path, meta, buffers)`), listed in `game/assets/landmarks/index.json` (`["azrieli","habima",...]`).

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
No logos and no advertising of real companies; shop names inside places are invented unless `places.json` knows them. No portrait of a real person. No copy of a protected artwork: put an original sculpture in its place.

Look at it: `node tools/test/live.mjs 8790 'manual&id=<id>'`, then `curl 'localhost:8790/reload?page=dev/model.html'` and `curl 'localhost:8790/shot?out=/abs/file.png&cam=x,y,z,tx,ty,tz,fov,hour,clear'` (local coordinates of the first id). Use your own port; stop it with `/quit`. The computer is shared by several people: one browser each, no loops of pictures, every command under a minute.
