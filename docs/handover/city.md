# city: state on 30 Dec, night
Design, commands and files: `city_build.md`. Cutting and loading by quarters: `quarters.md`.

**In the game:** the centre and the sea strip from the Hilton beach to Charles Clore, one map: one street graph, one walking net, one set of quarters (`tools/map/regions.json` lists both regions). Beaches, sea bed, promenade with steps, cliff, marina, breakwaters, water with waves and foam (`game/js/world/sea.js`), hotels with their names on the roof, streets, houses, businesses, trees; yards, gates, booths, courts, shade roofs and names of the institutions; ToHa 2 (`tools/landmarks/toha2.py`), city hall terrace, Bikurim school.

**Build everything again:** `both.sh` (see `city_build.md`), then `check.py` for each region and `gaps.py` for the strip (jumps in the sand). Whoever changes `places_list.tsv`, `places_fix.json` or a rule in `settle.mjs` only needs `PLACES=1 tools/map/both.sh 4 4`.

**Next, needs an order:** what stands under "Known and left" in `city_build.md`; for `sea`: umbrellas, lifeguard huts, boats, swimmers, sounds, Opera Tower and hotels as landmarks (places in `tools/map/regions/beach/sites.json`).
