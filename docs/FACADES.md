# Facades: 6,370 buildings that look real

Idea: nobody draws 6,370 buildings by hand. Every building has a record of facts ("DNA"), the game turns the record into a complete
three-dimensional facade when the player comes near, always the same one, and shows a light version from far away.

    municipal facts + aerial photo + street photos  ->  DNA  ->  rules per era and use  ->  tiles with relief + 3D parts from the kit

## Quality bar
Someone who lives in Tel Aviv should believe the street. From the pavement (1.7 m eye, 5 to 40 m away) every facade needs: real depth, a plausible
entrance, the clutter of the city (split air conditioners with pipes, trissim boxes, drainpipes, gas pipes, cables, laundry, plants, satellite dishes,
stickers, peeling paint, patched plaster), no visible repetition between neighbours, clean corners, no floating or intersecting parts, no flicker.
Tidy new towers, renovated white Bauhaus houses and tired 1960s blocks on pilotis must look clearly different from each other.
Shop names come from `places.json` (real, with the look and the mark of `game/data/brands.js`) or are invented (`game/data/shops.js`). No political content on houses (that belongs to the protest system).

## Building record in JS (game/js/world/buildings.js, `Buildings.list`)
`id` index, `rings` [[x,z]..] (three.js x/z metres, ring 0 outer), `edges` role per edge (0 back, 1 party wall/blank, 2 street front, 3 side/yard with view),
`h` height, `f` floors, `gf` ground floor height, `fh` storey height, `par` parapet height, `y0` ground level at the door, `low` lowest terrain at the walls,
`style`, `row` (index into ROWS), `seed`, `col` wall colour, `tint` roof colour, `play` inside the playable area, `shops`, `com` commercial, `tiles` hipped tile roof,
`pil` pilotis (open ground floor on columns), `pv` solar roof, `site` under construction, `on` stands on a podium, `skip`/`lm` hand-made landmark, `open` entrances to rooms.
Facade tiles: `game/assets/tex/facade.json` (64 tiles, 3.2 x 3.2 m bay); `facade_h.webp` = depth (128 = wall plane, 4 mm per step), `facade_m.webp` R = glass, G = paintable wall.
Bay `i` of an edge starts at `i*L/cols` from the edge start; storey `k>=1` starts at `y0+gf+(k-1)*fh`. The tile of a bay is chosen by `tileAt` in the shader (same integers in JS: `colType`).

City pack buffers per building (same order as the list): `bid` u32 municipal `id_binyan` (0 = not in the city's layer, 4294967295 = none), `by` u16 year (0 unknown), `br` roof colour. Municipal layer 513 (`gis.layer(513)`) has the raw facts,
layer 682 = 1,023 buildings listed for preservation, 514 = land use.

## Kit: game/assets/landmarks/facade_kit.pack.json
Written with `tools/pack.py`. meta `modules: {name: {size:[w,h,d], lods:[{v0,v,i0,i}], tint:'paint'|'free'|'none', tags:[...]}}`, lods nearest first (LOD0 up to ~40 m,
LOD1 ~40-110 m at <= 25 % of the triangles, optional LOD2). buffers `p` i16x3 millimetres (big parts: `unit` 10 = centimetres in the module entry), `n` i8x3, `c` u8x3 colour,
`l` u8 surface layer of `assets/tex/mat.json` (or 200+ = plain: 200 matt, 201 satin, 202 metal, 203 chrome, 204 glass), `t` u8 1 = multiply with the wall colour of the building, `a` u8 baked ambient occlusion, `ix` u32 relative to v0.
Origin and axes: +Z points out of the wall, X along the wall (+X = to the right seen from outside is -X here; keep parts symmetric or offer `_l`/`_r`), Y up.
* wall parts: origin on the wall plane; x = centre of the part, y = floor level of the storey (balconies, doors, pipes) or bottom of the part (windows, coolers).
* balconies are built from `_l`, `_m` (exactly 3.2 m wide, repeats) and `_r` pieces plus `_1` (single, 3.0 m), depth 1.2 m; slab top at y = 0, slab 0.16 m thick below it.
* vertical runs (drainpipe, gas pipe, cables) are exactly 3.2 m high and repeat; scaling in y between .9 and 1.35 must look fine.
* roof parts: origin on the roof surface. Ground parts (fences, gates, steps, bins): origin on the ground at the wall or plot line.

## Files and owners
* `tools/facades/kit*.py` + the pack: kit modeller. `tools/map/dna.py`, `game/assets/city/dna.pack.json`, `game/js/world/facades.js`, `game/js/world/buildings.js`: facade system.
* `tools/facades/survey/*.json`: what real photos show, one record per building: `{at:[map x, map y], id: municipal id_binyan or null, addr:'Kaplan 4', name, wall:[r,g,b], wall2, year, style, renovated, balcony:'solid|rail|glass|closed|none|curved', balconyColumns, trim, ground:'shops|pilotis|lobby|garden|blank', shutters, crown, notes, sources:[file page urls]}` (sRGB 0-255 as seen in even daylight).
* Everybody: do not commit, do not touch other people's files, keep commands under a minute, one browser per person on your own port.
