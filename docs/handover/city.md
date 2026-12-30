# city: state on 30 Dec, 13:45 UTC (region 1, the sea strip)

Done: repairs of region 0 (doors, Habima café, hall beside it) are in main. Parking bays: `clear.apart` spaces them by 5.6 m (726 overlapping pairs before, 0 after); comes into the game with the next build of region 0.
Data of the strip lie complete in `$S/agents/city/r1/{gis,map}`; no more requests. `tools/map/region.py` holds limits and folders of both regions (`REGION=1`), all readers (`geo gis photo city1 terrain trace_load`) use it.
New, unfinished: `tools/map/coast.py` (zones, cliff, beach, breakwaters, marina, deck of Kikar Atarim, heights every 4 m), outlines in `tools/map/inputs/coast.json`. The frame of `topo_all.png` is taller than asked (333 m in region 1, 199 m in region 0): see `region.py`.
Format: `tx`, `tf` (fine heights) and ground kinds 38 sand, 39 sea bed, 40 rock; the lines for `world/city.js` and `world/ground.js` went to `speed`.
Open: `build_ground.py`, `build_city*.py`, `sources.py`, `dna.py`, `places.py`, `quarters.py` for region 1 (guards for what only the centre has, seam at x = -1184, shops from Overture places, one `graph.pack.json`), table of places with outlines for `sea`, pictures.
Next step: look at the picture of `coast.py`, then `T` with the fine blocks in `terrain.py`, then the ground of region 1.
Then in between, when `main` says so: the list of institutions of `today` (yards, fences, gates, signs).
