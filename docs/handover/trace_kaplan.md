# Handover: tools/map/trace/kaplan.json
State saved 2026-12-28. The file is valid (all rings simple, areas inside the region, no lane against the traffic) and covers the whole area asked for.
Source: `tools/map/trace/kaplan_src/` (one python file per zone, coordinates read from the 2026 aerial photo). Rebuild: run `publish.py` there with a python that has shapely. `render.py` draws the JSON as a plan, `v.py` / `strip.py` lay it over the photo (they need the photo tiles of `tools/map/aerial.py`), `kinks.py` lists sharp corners. A rebuild from this copy is not byte-identical to the saved file: the region outline differs by about 5 m2 and the asphalt by less than 0.1 m2, because the layer extracts are rounded. `v.py`, `strip.py` and `img.py` have the photo tile folder written in as `G` at the top (a temporary folder that will be gone; set it to the folder `aerial.py` uses). `l513.json` / `l574.json` there are extracts of the municipal building and tree-canopy layers.

## Finished and checked against the photo (about 0.1-0.3 m, places under trees are estimated)
- Kaplan from the Ibn Gabirol junction to Begin, the Begin / Kaplan / HaShalom junction, Begin north and south, the sunken road with its ramps and tunnels.
- HaShalom east: both car park ramps, tower driveways, station junction, bridge, junction east of the bridge (x up to 760).

## Open
- Not redrawn after the last look: small zigzag in the lanes at (470,324.4), (352..356,-128..-123), (556..562,404..408) and in a dashed line at (433.5,126.4).
- The four curved steps of the terrace at the south-west corner (line `STEP` in zj2.py, going down to the east, 0.6 m in all) are not in the JSON; `step` is empty.
- Optional: rows of bollards along the kerbs, planted bed west of the footbridge, trees at the north-west corner. No lanes are drawn across the main junction itself.
- The pedestrian and cycle layout on the bridge is a temporary works layout (orange markings, barriers). Turn arrows of the four lanes on the south leg of the junction east of the bridge are partly inferred.

## Additions to the format (optional keys, safe to ignore)
- `xwr` [{i,r,bar}]: true outline of a skewed zebra, i = index in `xw`, bar = direction of the bars. `paint` [{k:cycle|hatch|white,r}]: colour or hatching on asphalt. `dia` [[x,y,dir]]: yellow bus lane diamonds.
- `line`: `dash:true` on yellow = dashed bus lane line, `guide:true` = guide line inside a junction, `works:true` = temporary. `lane.turn`: SR, L... `merge` [[x,y,dir]]: the 6 painted merge arrows, kept out of `arrow` because build_city.py stops with an error on any single-letter kind other than S, L, R.
- `low` [{k:open|covered|ramp,r,z0,z1,dir}] with `lowroad`, `lowarea`, `lowline`, `lowlane`, `lowarrow`, `lowpaint`: the level below. Inside a low ring that is not covered there is neither road nor pavement at street level. `mouth` [{p,z,h,dir,k:in|out}]: tunnel opening in a wall. `roof` [{k,r,h}]: canopy or bridge, h = height of its underside. `step` [{p,w,n,h}].
- Wall kinds: parapet, barrier, fence, hoarding, security (army base; `gate:true` = gate), retaining, wall, low, railing. Extra area kinds: metal (gratings), cobble.

## Facts the game should respect
- Kaplan / Begin junction. Kaplan eastbound arrives with 5 lanes: L, S, S, bus, R. HaShalom westbound 5: bus (S+R), S, S, L, L. Begin southbound 5: bus (S+R), bus, S, L, L. Begin northbound (south leg) 4: L, L, S, bus, plus a separate right-turn roadway with 2 lanes. From the east a separate slip lane turns right into Begin north.
- Kaplan has one bus lane each way for most of its length. West of about x -255 the street is narrowed by light rail works.
- Zebras cross every leg of the main junction. There is no crossing over Begin at the side street near y -120, and none over HaShalom at the junction east of the bridge.
- Sunken road under Begin: 3 + 3 lanes, starts at about y 243 in the north and y -74 in the south, covered between y 95 and y 33, about 6 m deep at the deepest point (depths are estimated from shadows). Right exits to tunnels: southbound to the west just south of the junction, northbound to the east at y 100-112; ways in at y -63..-82 (southbound) and y 133-147 (northbound).
- Car park ramps: two on Kaplan (x 193-226 down to the west, x 184-218 up to the east), two on HaShalom (x 472-504 and x 485-512, both up to the east).
- One-way: station junction (x 590-612), north leg southbound (highway exit: 2 right, 2 left), south leg southbound (on-ramp, 2 lanes and a bus bay). Junction east of the bridge (x 720-745): both legs northbound (south leg = highway exit, north leg = on-ramp). The towers' way out (x 545-553) is right turn only, the way in is next to it (x 553-562).
- Levels: the bridge lies about 6-8 m above highway, railway and stream. The court of the towers' car park (x 570-590, y 75-92) and the lane leading to it are about 2 m lower than the plaza; the JSON has them at street level. The ground of the army base is out of scope, only its outer wall is drawn.

## Lanes at the edge of the region (made from the JSON: "in" drives into the region)
- near (-447,98): 2 in, 1 out
- near (-426,118): 3 in, 2 out
- near (-414,40): 2 in, 1 out
- near (-247,102): 2 in, 1 out
- near (-247,38): 2 in, 2 out
- near (-142,102): 2 in, 1 out
- near (-137,40): 3 in, 1 out
- near (-15,97): 1 in, 1 out
- near (92,86): 1 in, 0 out
- near (179,99): 2 in, 0 out
- near (238,-227): 1 in, 4 out, 2 of them bus
- near (261,-228): 3 in, 0 out, 2 of them bus
- near (374,-122): 2 in, 1 out
- near (439,324): 1 in, 1 out
- near (510,246): 1 in, 1 out
- near (539,435): 3 in, 2 out, 1 of them bus
- near (548,134): 1 in, 1 out
- near (564,435): 0 in, 3 out
- near (571,390): 2 in, 2 out
- near (603,-32): 0 in, 2 out
- near (610,119): 5 in, 0 out
- near (724,-55): 4 in, 0 out
- near (733,28): 0 in, 5 out
- near (760,-45): 0 in, 1 out
- near (760,-20): 5 in, 3 out
