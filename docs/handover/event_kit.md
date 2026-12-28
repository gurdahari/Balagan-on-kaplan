# Handover: event kit, Sarona, Kaplan towers

Python: any venv with numpy, shapely, Pillow, mapbox_earcut (was scratchpad/work/venv). No caches are needed, all scripts are deterministic. Nothing was committed by this agent.

## Event kit (docs/EVENT_KIT.md, tools/event/)
Rebuild all: `python tools/event/build.py` (2 s). Only some items for a look: `python tools/event/build.py stage_a` -> /tmp/event_part.pack.json. Triangles per piece: `python tools/event/view/prof.py stage_a 0`.
Files: `kit_event.py` (frames that lean, levels of detail, writer, truss, scaffold, stairs, deck, cloth, LED back), `gear.py` (lamps, line array, bass, wedges, lectern with microphones, drums, amps, keyboard, guitars, cases, pit fence, flagpole), `stages.py`, `street.py` (list `ITEMS`: name, distances, meta), `view/` (viewer page, server, picture sheet).

DONE: `stage_a` (72,655 / 13,432 / 2,814 triangles, 34 lights, 21 spots, 70 boxes), seen by day from the crowd, the wing, behind and on deck: good.
Changed after the last picture and NOT looked at: purlins shortened (they poked through the canopy), pit fence sheet darker, deck lighter. The evening look has not been seen at all, collision and spots were not tested by walking.
OPEN, first drop (these block the coordinator): stage_b, screen_tower, pa_tower, light_mast, barrier (last level under 40 triangles), barrier_plastic.
OPEN, second drop: press_riser, camera_jib, generator_trailer, toilets, gazebo + table, merch_table, first_aid_tent, cable_ramp (function `cableramp` in stages.py exists), sign_trailer, speaker_truck_load, light_balloon, bonfire (fresh, burnt), pallet, tyre, dumpster_green, wheelie_bin, flag_pole_row (`flagpole` exists), drone, folding_chair, megaphone_pole, cardboard figure on a cart.
Plans: stage_b 18 x 12 m, deck 1.9 m, silver .52 truss, flat roof 9.6-10.3 m, screen `main` 16 x 6.5 plus `left`/`right` 4.5 x 6 at x = +-13, closed steps 9 m wide in front, `skirtL`/`skirtR`, 5 flagpoles in front of each side tower. screen_tower: scaffold 5.14 x 2.07 m, screen 5 x 3 from y = 3, print below, concrete blocks. pa_tower: scaffold 2.07 m square, 6.5 m, 6 elements, 2 bass boxes, stay wires to 4 blocks. light_mast: generator trailer, telescopic mast 9 m, 4 floods. barrier: 2.3 x 1.1 m, 20 bars, pitch 2.34. barrier_plastic: 1.5 x .9 x .5 m, red and white, dyn.
Truck bed for speaker_truck_load: y 1.154, z -4.36..1.44, width 2.26 (vehicles.pack.json, `truck.bed`).

## Sarona and Kaplan towers (tools/landmarks/, packs in game/assets/landmarks/, all three in index.json)
* `sarona.pack.json` (`python tools/landmarks/sarona.py`): 34 houses, 6 enterable (cafe, restaurant, wine, design, museum, visitors), garden; 274,542 triangles, checker passed. The pack is OLDER than the code (`free` refactoring, cheaper goods): rebuild and check.
* `sarona_market.pack.json` (`sarona_market.py`): hall with 34 stalls, podium, tower lobby; 171,622 triangles, 346 spots. Walk graph fully connected; the pack checker was not run on this last build.
* `kaplan_towers.pack.json` (`kaplan_towers.py`): gindi x3, canarit x3, government tower, marganit, matkal, twisted az_sarona; 68,879 triangles near; checker not run on this last build.
Never checked: night in market and lobby, real walking through the doors, far versions beyond 700 m.

OPEN in kaplan_towers.py:
1. matkal: on the east/west sides the opening reaches one grid row below the roof frame (hr = g0+5*m), round shaft r 7 m in brushed metal (layer 26), floor height 4.3 so that the top is about 107 m.
2. Da Vinci pair (68140 h 134.3, 68143 h 134.5, 43 floors; outlines from tools/map/sources.py): 21 x 28.3 m plus 3.2 m east bay, white slab band at every floor, blue-grey glass, tall dark slots near both ends of the west side, louvred crown. Podiums 68138 (33.2 m), 68139, 68141 (29.6 m): white framed, 8 floors, round a court. Good free photos on Commons: "Demonstrating against judicial reform 080423 04.jpg", "... 230323 04.jpg", "Da Vinci Towers 01.jpg". Then add 68143, 68140, 68138, 68139, 68141 to `replaces`.
3. Street wall of the base along the south side of Kaplan (3 m, concrete panels, coping, wires), closed: map lines are in tools/map/trace/kaplan.json ('security', 'barrier', 'booth'); gates near x 90-99, y 86.5 and x 173.8-181.5, y 97; booth at (184.2, 81.6). Not checked: buildings touching the wall, traffic links through the gates. The municipal photo is blurred over the base on purpose: only silhouettes from street photos, no details.
4. Marganit is lit blue under its platforms at night.

Needed in the game code: the loader hides generated buildings only by landmark key. For municipal ids and `at:x,y` entries of `replaces`, `buildings.js` `decode()` needs, after `if (this.skip.has(k)) this.lm[k].skip = true; }`, the lines that tools/event/view/view.mjs patches in memory (search `B.mid`). Without them the old blocks stay visible inside the new towers.
Doubts: the real Sarona Market may sit in the podium near (81, -188), the order named sarona_mall. Commons answers often with 429; thumb.wikimedia.org is blocked by the proxy.
Good cameras (map x, y, height -> target): (88,47,1.7)->(60,26,3); (-30,48,1.7)->(-44,26,2.5); (60,80,28)->(100,-20,4) 16 h; (150,60,1.7)->(252,-80,90) fov 62; (118,-30,1.7)->(30,-120,48) fov 62; market (252,8,1.7)->(252,-26,5); lobby (270,-127,2)->(268.5,-104,3).
