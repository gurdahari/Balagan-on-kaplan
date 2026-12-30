# city: state on 30 Dec, evening
Design, commands and files: `city_build.md`. Cutting and loading by quarters: `quarters.md`.

**Done:** region 1 (Hilton beach to Charles Clore: beaches, promenade with steps, cliff, marina, breakwaters, streets, houses, businesses, trees, walking net), joined with the centre in one street graph; yards, gates, booths, courts, shade roofs and names of the institutions in both regions; ToHa 2 (`tools/landmarks/toha2.py`), city hall terrace, Bikurim school; lanes that hung over a kerb.

**Region 1 is built but not switched on:** the game without the loading by quarters (`work/speed`) knows neither the fine heights nor the ground kinds 38-40. After that branch is merged:
1. `cp tools/map/regions.new.json tools/map/regions.json`
2. in `tools/map`: `python quarters.py`, `node ../rooms/settle.mjs`, `python quarters.py`
3. `node tools/landmarks/far.mjs` (ToHa 2 is new)

**Next, needs an order:** what stands under "Known and left" in `city_build.md`; things for `sea` (water, umbrellas, hotels as landmarks) have their places in `tools/map/regions/beach/sites.json`.
