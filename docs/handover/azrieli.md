# Handover: Azrieli (towers, mall, bridges, roof garden) and the Spiral tower

State saved in a hurry on 2026-12-28 about 20:35 UTC. Sources: `tools/landmarks/`. Results: `game/assets/landmarks/azrieli.pack.json` (about 17.5 MB), `spiral.pack.json` (about 6 MB), both listed in `index.json`.

## Rebuild
Python needs numpy, scipy, numba, shapely 2.x, mapbox_earcut, Pillow. It was `/tmp/claude-0/s/565722510795/scratchpad/work/venv/bin/python` (scratch, will be gone).

    cd /home/user/balagan/tools/landmarks
    python azrieli.py                       # full lit pack, about 20 s, writes azrieli.pack.json and registers it
    python azrieli.py -out=_try -dark towers shell bridges roof mall     # fast test pack without baked light, any subset of stages; never register _try, delete it afterwards
    python spiral.py                        # 2 s; -out=_try for a test

Look at it: `node tools/test/live.mjs 8791 'manual&id=azrieli'`, then `curl 'localhost:8791/reload?page=dev/model.html%3Fid%3Dazrieli'` and `/shot?out=/abs.png&cam=x,y,z,tx,ty,tz,fov,hour,clear` (local coordinates).

Helpers in `tools/landmarks/dev/` (copied from scratch, paths inside still point to the scratch folder: change `D=` in sheet.py):
* `sheet.py out.jpg 2 'cam' 'cam'...` contact sheet. `NOSUN=1` for interiors, `LOW=6` (interiors) or `LOW=1.75` (street) lowers the viewer's flat ground.
* `walk.mjs pack.json ground.json 60` walks a 1.8 m, 0.3 m radius capsule along every walk link with Rapier (needs `@dimforge/rapier3d-compat`). `ground.py` makes ground.json.
* `near.py`, `lost.py`, `walkplan.py`, `prof3.py`: obstacles near a point, unconnected nodes, plan of the walk graph, triangles per function.

Caches: `tools/map/terrain.py` reads `terrain.pkl` from the scratch folder `work/`. A copy is in `tools/landmarks/dev/terrain.pkl`; put it back at the path `W` in terrain.py if it is missing. Nothing else is cached.

## Files
`kit.py` geometry kit (usage note at its top; still to be added there: bake.py, `furniture.DET`, `shops.unit`, `railing(twin=)`), `bake.py` light for rooms, `furniture.py`, `shops.py` shop rooms. `azrieli_plan` real outlines and levels (0 / 5.7 / 11.4 / 17.1 m), `_towers`, `_shell` (street walls, arcades, glass hall, video walls), `_bridges`, `_doors` (entrances, security, car park), `_roof`, `_rooms` (plan of the shops), `_mall` (floors, openings, moving stairs), `_fit` (furniture, food court, cinema), `_walk` (automatic walk graph, zones), `azrieli.py` puts them together. `spiral.py` is one file.
kit_sarona.py, furn_sarona.py, sarona*, habima*, kaplan_towers.py belong to other modellers.

## Done
* Three towers on the municipal footprints, near and far versions, crowns lit at night.
* Mall shell, glass hall at Kaplan/Begin, west, south-east and east entrances with steps and ramps, both bridges with far versions, car park entrance, roof garden with dome, star skylights, ball court and theatre.
* Interior on three levels: 48 entries in `meta.shops`, food court, cinema foyer, information desk, kiosks, lifts, escalators, security check at the public entrances, baked light.
* Spiral: 50 of 88 floors, core ahead, glass to about floor 27, nets, screens, hoist, two cranes (the upper one turns through part key `spin`), yard, hoarding.

## How the interior is meant to be used
* `meta.shops`: `{id, he, en, kind, level, keeper:[x,y,z,yaw], door, box}`. Put a keeper at `keeper`, sell by `kind` when the player is inside `box`. `lobby` and `wc` entries are not shops (`wc` has keeper null).
* `meta.signs`: the pack only has empty boards. The game must draw the text: position = centre of the board surface, `yaw`, `w`, `h`, `bg`, `fg`; the name comes from `shops[shop]`, or from `text_he` / `text_en` on boards that are not shops. The game did not draw them when this was written.
* `spots`: keeper, customer, seat, guard, stand, door, lift (`to`, `levels`), escalator (`to`, `up`), atm, item, stage, view. Escalators are ramps in the collision; `walk.moving` lists their links.
* `meta.trees` = `[[x,y,z,species,scale,yaw]]`, local coordinates, species as in `game/js/world/plants.js`. Not drawn until plants.js reads them, so the roof beds look sparse.

## Open
1. Triangle tower lobby: walk nodes 238 <-> 239 near local (-24, 0, 49) run into the barrier (the 2 stuck walks in the last test). Shorten `inner` for lobbies.
2. L3: shop fronts are 4.4 m high, the ceiling was at 4.5; check that no thin line of sky is left above them.
3. A few unconnected islands in the walk graph (toilets on L3 among them), see `dev/lost.py`.
4. Exclude or mark `wc` and `lobby` in `meta.shops`.
5. azrieli has about 410k triangles, above the 250k guideline; the interior is split into parts with short `far`.
6. Spiral: the step of the snail curve is hard to see from the street. Planned and NOT built: a white edge about 1.5 m high climbing along the terraces, in `floors()` from `plan(i-1,.42)[0]` at z0+.5 to `plan(i,.42)[0]` one floor higher, glass below it, up to floor 28.
7. The shell_far group has no glass hall.

## Not checked
* Neither pack was seen in the full game page, with the real terrain, trees and street lamps; only in dev/model.html.
* The last azrieli build (crown light, video walls, light lines, far bridges) was viewed only as a partial unlit test pack.
* No check for coplanar faces was run. Shop kinds never seen close up: cafe, bakery, ice cream, bank, salon, tea, agency, gym, display windows.
* Spiral seen from outside only: not the top deck, the yard, the gate or the cabins from near. Its shape is an own interpretation; the aerial photo shows only the base, and 50 floors comes from the task.
* Wikimedia refused further downloads (429), so details rest on the aerial photo and a few pictures.

## Wishes for the game code
* `render/shared.js`: indoor parts still get direct sun without shadow; add `&& !defined( INDOOR )` to the RE_Direct condition.
* The generated 24 m building at map (541, 332) (Overture, id 0) is not in the 2026 aerial photo, which shows site cabins there; it touches the Spiral's yard and should go.
* The generator's street-level station deck duplicates the covered east bridge.
* near/far is measured from the landmark's origin; an optional LOD centre per part would let more of the interior be hidden.

## Cameras (local x,y,z -> target, fov)
azrieli: corner -98,1.6,78 -> -76,3.4,62 (65); west entrance -30,.4,-79.5 -> -14,1.6,-79.8 (70); promenade 7,1.65,-15 -> 7,2.2,-60 (70); food court 3.5,13.05,-83 -> 9.3,12.3,-103 (75); roof 60,70,-150 -> 10,17,-20 (60); all three towers -190,1.6,120 -> -20,60,20 (60).
spiral: -200,1.6,-160 -> 0,100,0 (62); 170,1.6,40 -> 0,110,0 (65).
