# City build and facade survey: handover (28 Dec 2026, 20:35 UTC)
Owner of tools/map/sources.py, build_ground.py, build_city*.py, build_all.sh and game/assets/city/city.pack.json until the stop.

## State
- `game/assets/city/city.pack.json` is the complete build of 19:17 (6192 houses, 8,837,659 bytes, md5 7eec9c7483365f344c98d4df19b7d72a). It works, and it contains NONE of the corrections below.
- No build script was changed. `tools/map/fixes.py` is new: data table only, NOT used by the build yet.
- Survey: `tools/facades/survey/` (279 records, palette.json, notes.md), copy in `tools/map/survey/` with the scripts and notes that made it (no photos). 43 records rest on photos, 234 on the aerial photo, 2 on other knowledge.

## Open, in this order
1. Heights: plug `fixes.py` in. Polygons of 16780, 43377, 31784, 16732 are not measured, 16797 is a first reading.
2. Habima: do not generate 43569, 43568, 36633; cut the holes of `cut` in habima_square.pack.json. Re-read `cut` from the pack, it was rebuilt at 20:25.
3. Rebuild, compare, drivability checks. Tell the owner of dna.py: the table is keyed per building.
4. Traces (habima, sarona final; kaplan.json was still being finished), rebuild, checks again.
5. Pictures in the game: Kaplan 2 corner, Habima Square (`node tools/test/live.mjs 8791`).
6. Survey: Ahad Ha'am 100-142, Engel, HaGilboa, Dizengoff Square ring, City Hall, Asia House, Gan Ha'ir have no records yet.

## Design that was agreed, not coded
- Random streams: seeds 3 (ground fences), 7 (build_city), 11 (build_city2), 5 (build_city3). One extra or missing random call changes styles, shops, shrubs and parking of the whole city. So keep the raw house list and all random steps as they are and apply the corrections LAST, at the end of build_city2 (new heights, split pieces, removals); style of new pieces from `random.Random(id)`.
- Replaced houses stay in the pipeline as obstacles for trees, props and walls and keep their hole in the ground (the models bring floors); leave them out only when the pack is written, with the open rooms inside them (1733, 64709, 64264 have rooms). `b['host']` is an index into the list: turn it into an object before filtering.
- 43569 is an open square: no hole, plaza ground at terrain + 0.14, no shadow block. 43568 and 36633 keep today's hole (outline shrunk .4 m, grey layer 37 at -.22); the pavilion pack brings its floor.
- Subtract the cuts exactly on their lines, after all simplification, from every surface in the mesh stage and from layer 37 (build_city.py lines 92-93). Collision uses the same mesh, so it follows.
- Inside the cuts remove 13 generated trees (garden), recycling (-575,-73.9), bin (-577.8,-89.7), sign (-562.5,-24.4), 4 + 4 walking nodes in the two ramps. A kerb touches the ramp at (-560,2). Also drop the 71 m2 house (id 0) at (-638,1).
- Splitting one id gives several houses with the same id: `dna.py survey()` keeps the last one. Agree with its owner.
- Write the pack to a temporary file and `os.replace` it.
- Traces used by the 19:17 build differ from today's files (regions 3 -> 5, areas 177 -> 946 at 20:21), so any rebuild now also brings the trace changes.

## Commands
- `nice -n 10 tools/map/build_all.sh [1-4]`: 1 ground (78 s), 2 city (17 s), 3 props (55 s), 4 pack (20 s). Needs pickles and downloaded municipal data under $S/work and $S/gis (scratch, will be lost): then run fetch_gis.py again with explicit layer numbers.
- NEVER run fetch_gis.py without arguments and never request layer 925: personal data.
- `python tools/map/fixes.py` prints the ids to drop.
- `drop()` also lists 43128, 63992 and 65447, which sources.py knows as named landmarks (sarona_mall, gov_tower, az_sarona): check that their packs are registered before leaving them out.

## Known faults
- Numeric ids in a landmark's `replaces` are ignored by buildings.js (only names count): about 37 Sarona houses, the towers 64710, 64709, 64264 and 44258, 68762, 68764 are drawn twice today.
- Heights far too low: 31064, 43566, 68235, 15643, 15670, 16780, 16797, 43377, 31784, 23817. Too high: 65515.
- Floors 40 in the city record for 5599, 5546, 5571 (really about 22-24). Ibn Gabirol 14 (31063) is a 12 m podium.
- Survey fields: `basis` photo/aerial/knowledge, `certain` lists what was really seen, `sure:false` is a guess.

## Numbers of the 19:17 build for the comparison
trees 12086, lamps 2640 + 1058, poles 572, bins 287, signs 216, recycling 33, parking 10307, links 1370, nodes 790, signal junctions 82, crosswalks 550, marks 10229, arrows 233, kerbs 444, walls 3156, fences 7686, walking nodes 13850 / edges 13901, rooms 114, ground 400397 verts.

## Coordinator's message 1 (heights and Habima), copied
> 1) Heights: a small table of overrides (id -> height, or id -> list of {polygon in map metres, height} where one footprint holds a tower and a low wing: 43566, 16780/16797, 43377, 31784, 31064+36732, 68235) with a one-line reason each, plus your general rule with the exclusions. 65515 down to about 25 m and marked as a construction site if the code knows that state (`site`). The likely ones too if the aerial photo confirms them.
> 2) Habima quarter: municipal ids 43569, 43568 and 36633 must not be generated (the models in game/assets/landmarks/habima*.pack.json stand there; every id listed in any landmark pack's meta `replaces` that is a number should be dropped at build time, so this never happens again).
> 3) habima_square.pack.json has meta `cut` = list of {k, r, z}, r = polygon in map metres: sunken garden, pool, two stairs, two car ramps. Cut these holes out of the generated ground (all layers and the layer below, 37) and out of its collision, keep the edges clean (no gap, no overlap over 2 cm). Agent ac4c9bbeffa1553dd made it and can answer questions.
> Rebuild with tools/map/build_all.sh from the first stage you need (log in $S/gis/build.log), only one build at a time and nice -n 10, because the machine is shared. dna.py belongs to agent a7583396523237edf: building order or ids may change its table, so tell that agent when the new city pack is in and check with it that dna.pack.json still fits (it is keyed per building). Compare before and after: same number of trees, lamps, parking places, links; only the named buildings differ.
> Check in the game on your own port (tools/test/live.mjs 8791): Kaplan 2 corner from the street, Habima Square, one picture each.

## Coordinator's message 2 (traces, one-way streets, outlines that are no houses), copied
> For your city build: the ground traces tools/map/trace/habima.json and sarona.json are final now (kaplan.json is still being finished by agent acb39f4618f3fb7c6). Please make the build use everything in them, after the height fixes are in: road, area, lanes, zebras, cycle crossings, objects, walls, paint, plus these extra keys: cxw painted cycle crossing (like xw), dia/yarrow yellow bus diamonds and arrows, lowlane lane inside a ramp slot, solid exact footprint with height (benches, awnings, sheds, podiums), frame portal frames of the shade structure on Habima Square (the landmark model has them, skip where `habima_square` stands), roof/trellis/slab roofs and beam grids, pit open construction shaft with depth (light-rail works, put hoardings round it), carpark/aisle, paint/bands/grate/jets/crown.
> One-way streets: north Huberman, Bilu, the street south of Marmorek at x -510; south Shmaryahu Levin; west Marmorek, Chissin, Rosenbaum; east Toscanini, Frisch, Alkoshi and the side street at Ibn Gabirol y -112. The street along the south side of Habima Square runs north-west (2, then 3 lanes). Boulevards: west roadway south, east roadway north; Ben Zion's south roadway towards the square. Dizengoff 2+2 lanes between Tarsat and Huberman, 1+1 elsewhere. At Heftman southbound must turn right and eastbound must turn left.
> Light-rail works in the 2026 photo: Ibn Gabirol south of Kaplan 2 lanes each way (outer one for buses) between hoardings and pits, the side street at y 12..34 closed; Leonardo da Vinci south of Heftman one northbound lane beside an open pit; Ahad Ha'am closed south of its zebra.
> Municipal outlines that are NOT solid buildings (roofs, slabs, shade): 36166, 36738, 43568, 43569, 1743, 1759, 5540, 5541, 5647, 66347, 36141-36143: do not generate buildings for them. Three towers 44258, 68762, 68764 have outlines about 3 m too wide on the west (real facade x about -56).
> More detail: seam script $S/trace_h/seam.py. Document new keys in docs/TRACE_FORMAT.md. Order: heights and Habima cuts first (one rebuild), traces second (another rebuild); after each rebuild run the drivability checks (all links connected, no lane through a building, traffic simulation of a minute without jams or crashes).
