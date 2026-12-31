# Handover: facade kit (balconies, windows, clutter, entrances, structure, roof, street edge)

State of 28 December 2026, 20:29 UTC. Output: `game/assets/landmarks/facade_kit.pack.json`, 176 modules, 93883 + 13612 triangles (LOD0 + LOD1), 4.46 MB, written by a complete build of the scripts that are in `tools/facades/` now. Contract: `docs/FACADES.md`.

## Files

`tools/facades/kit.py` (core: geometry, shading, finishing), `kit_ao.c` (ambient occlusion, compiled with gcc on first use), `kit_mats.py` (materials, foliage), `kit_balcony.py`, `kit_window.py`, `kit_clutter.py`, `kit_room.py` (rooms and goods behind glass), `kit_door.py` (entrances, shops), `kit_struct.py`, `kit_roof.py`, `kit_street.py`, `kit_build.py`, `kit_check.py`; viewer `game/dev/kit.html`. `tools/facades/survey/` is not part of the kit.

Nothing of the kit lives only in the scratchpad: it has no textures of its own and uses the layers of `game/assets/tex/mat.json`.

## Build

```
python3 -m venv venv && venv/bin/pip install numpy==2.5.5 shapely==2.2.0 mapbox_earcut==2.1.0 pillow     # gcc is needed too
cd tools/facades
export KIT_CACHE=/tmp/facade_kit_cache.pkl
../../venv/bin/python kit_build.py                 # everything, about 70 s, writes the pack (temporary file, then rename)
../../venv/bin/python kit_build.py -w bal_ door_   # only these parts, the others come from the cache; without a cache they are built as well
../../venv/bin/python kit_build.py bal_            # build and count only, writes nothing
../../venv/bin/python kit_check.py [prefixes]      # coplanar faces
```
A `!` in the output = LOD1 has more than a quarter of the LOD0 triangles.

## Look at it

`node tools/test/live.mjs 8793 'manual'`, then
```
curl "localhost:8793/reload?page=dev/kit.html"
curl localhost:8793/js -d "(async()=>{ await game.load(); return JSON.stringify(game.show('door_')) })()"
curl "localhost:8793/shot?out=/tmp/a.jpg&cam=x,y,z,tx,ty,tz,fov,hour,clear"
curl localhost:8793/quit
```
`game.show(pattern, opts)` lays parts out, `game.house(list, opts)` puts them on a wall: `[name, x, y, z, yaw, scaleY, free, trim]`; `lod:1` in opts shows the far models. Scene for near against far, camera `-7,4,42,-7,4.2,0,22,14.5,clear` and `10,4,42,10,4.2,0,22,14.5,clear`, opts `{wall:[.90,.86,.77],free:[.45,.55,.48],w:44,h:14}`:
```
[['bal_curve_1',-12.8,3.2],['bal_solid_1',-9.6,3.2],['bal_pipe_1',-6.4,3.2],['bal_bars_1',-3.2,3.2],['bal_glass_1',0,3.2],['bal_block_1',3.2,3.2],['bal_trissim_1',6.4,3.2],['bal_alu_1',9.6,3.2],['bal_french_1',12.8,3.2],['bal_stone_1',16,3.2],['door_bauhaus',-12.8,0],['door_block',-9.6,0],['door_pilotis',-6.4,0],['door_modern',-3.2,0],['door_office',0,0],['door_wood',3.2,0],['shop_glass_a',6.4,0],['shop_glass_b',9.6,0],['shop_wood',12.8,0],['shop_shutter',16,0],['ac_split_a',-12.8,7.3],['ac_split_b',-11.2,7.3],['ac_window',-9.6,7.3],['ac_rack3',-7.6,7.1],['laundry_a',-5.2,7.3],['laundry_b',-3.0,7.5],['laundry_rack',-.8,6.5],['tris_half_s',1.0,7.3],['tris_full_m',2.9,7.3],['awning_fold_s',5,7.3],['awning_plastic_s',7,7.3],['shutter_wood_open_s',9.6,7.3],['flowerbox_m',12.4,7.3],['bars_b_s',14.4,7.3],['satdish',16.4,7.3],['bougainvillea_wall',-15.6,0,.3],['bougainvillea_wall',19.2,0,.3]]
```

## Conventions beyond docs/FACADES.md

- `_l` = left end seen from outside (+X = right). `origin` floor, ground, roof, part or opening (then `opening:[w,h]`). Balconies: origin mid-bay on the slab, `span`.
- `hole:[x0,y0,x1,y1]` on entrances and shops: the wall of the bay must be left open there (metres, centred on the bay, y from the ground). The room behind is closed at the back and sides.
- `sign:[x0,y0,x1,y1,z]` = free area for a shop sign; `face` of number_plate = area for the number; `steps` = height of the steps; `closed` = balcony closed with shutters or windows.
- `t` 1 = wall colour (tint paint) or free colour (tint free), 2 = trim. Glass triangles are last in each LOD (`lods[].g`).
- Layer 205 lamp: emissive = c x (uNight x 4.5 + .04); layer 206 room behind glass: emissive = c x (uNight x .6 + .03).

## Done

- All families at least in their second version. Entrances and shops have real depth with goods, stairs, lamps, letter boxes.
- Far models reworked last. Mean colour near against far, measured from two pictures: 22 of 37 parts within 3 levels of 255, the other 15 between 3 and 8; largest gaps door_pilotis -8, door_bauhaus -6, shop_glass_b -6, satdish +6, laundry_a +6.

## Open

- After that measurement six tones of far models were changed (room light, dish, bougainvillea leaves, trissim, opening of bal_alu, wooden shutters). They are in the pack but nobody has looked at them in a picture.
- `game/js/world/facades.js`, text search at about 20:29 UTC: `hole`, `sign`, `steps`, `opening`, `face` do not occur. Without `hole` the wall covers the rooms behind entrances and shops. Not mentioned there either: tris_* (roller shutters), door_modern, door_service, garage_ramp, all shop_*, col_*, beam_edge, cornice_stone, louver_panel, vent_pipe, roof_hatch, roof_rail, roof_planter, roof_chairs, chimney_steel, fence_*, gate_steel, bin*, letterbox_row (names put together at run time would not be found this way).
- At night the recess around an entrance lamp stays dark, because only layers 205 and 206 glow. A small warm light or light pool at the entrance lamps would solve it.
- Comparison with real photos: Wikimedia Commons answered HTTP 429 three times, then I stopped. Shapes rest mainly on general knowledge.

## Known faults

- `kit_check.py` on this pack: 9 parts with small coplanar overlaps that may flicker. New and largest: shop_glass_a LOD0, 81 cm2, goods on the shelves that run into each other (since `rr` in `shop_glass_a` fixes their arrangement; another seed or more spacing should do). The rest is 1 to 25 cm2 each: flowerbox_n, ac_split_a, laundry_rack LOD1, door_wood, stair_glass, antenna_mast LOD1, roof_chairs LOD1, fence_wall_bars.
- LOD0 above the planned budget: bike_hung, ac_split_a, ac_split_b, ac_rack3, heater, bal_stone, flowerbox_m, plants_a, bougainvillea_wall, roof_planter, gas_tanks, laundry_a, balcony_set, door_pilotis, shop_wood, shop_terrace_deck, stairhouse_door, bins, fence_wall_bars, fence_hedge_box (numbers below).
- LOD1 above a quarter: awning_plastic_n (32 of 120); win_sill, beam_edge, parapet_cap, stringcourse are above it too, but have 12 triangles or fewer.
- Weakest looks: bougainvillea and other foliage from afar (coarse leaves), roll shutters from afar (flat, no slats), plants within 2 m.

## Parts (width x height x depth in metres of the largest variant; triangles LOD0/LOD1 per variant)

| part | variants | size | triangles |
|---|---|---|---|
| bal_curve | l m r 1 | 3.20 x 1.16 x 1.29 | 385/96, 156/36, 384/96, 630/140 |
| bal_solid | l m r 1 | 3.20 x 1.18 x 1.29 | 305/70, 177/40, 305/70, 393/94 |
| bal_pipe | l m r 1 | 3.20 x 1.18 x 1.29 | 544/80, 274/42, 544/80, 756/114 |
| bal_bars | l m r 1 | 3.20 x 1.22 x 1.20 | 396/78, 314/48, 393/78, 460/106 |
| bal_glass | l m r 1 | 3.24 x 1.24 x 1.21 | 445/90, 328/54, 445/89, 492/116 |
| bal_block | l m r 1 | 3.20 x 1.36 x 1.26 | 297/58, 216/42, 298/58, 367/71 |
| bal_trissim | l m r 1 | 3.20 x 3.21 x 1.29 | 622/94, 478/60, 628/96, 760/126 |
| bal_alu | l m r 1 | 3.20 x 3.21 x 1.29 | 529/102, 402/64, 531/108, 646/146 |
| bal_french | l m r 1 | 3.20 x 1.09 x 0.35 | 548/84, 490/54, 548/84, 436/102 |
| bal_stone | l m r 1 | 3.20 x 1.55 x 1.23 | 1106/178, 834/134, 1106/178, 1306/216 |
| win_frame | s m n d | 1.60 x 2.20 x 0.06 | 171/20, 169/20, 86/18, 169/20 |
| win_sill | s m n d | 1.70 x 0.04 x 0.08 | 24/10, 24/10, 24/10, 24/10 |
| tris_half | s m n d | 1.60 x 2.20 x 0.04 | 160/20, 156/20, 168/20, 176/20 |
| tris_full | s m n d | 1.60 x 2.20 x 0.04 | 212/20, 212/20, 212/20, 276/20 |
| tris_low | s m n d | 1.60 x 2.20 x 0.04 | 198/20, 202/20, 192/20, 262/20 |
| tris_box | s m n d | 1.64 x 0.23 x 0.08 | 54/10, 54/10, 54/10, 54/10 |
| awning_fold | s m n d | 1.88 x 0.74 x 0.79 | 268/56, 246/56, 238/56, 246/56 |
| awning_plastic | s m n d | 1.86 x 0.43 x 0.62 | 156/32, 180/32, 120/32, 180/32 |
| bars_a | s m n d | 1.67 x 2.18 x 0.07 | 164/22, 188/26, 134/14, 200/26 |
| bars_b | s m n d | 1.72 x 2.30 x 0.25 | 262/34, 280/40, 232/26, 280/40 |
| flowerbox | s m n d | 1.59 x 0.53 x 0.31 | 710/141, 1102/171, 343/65, 890/168 |
| shutter_wood_open | s m n d | 3.23 x 2.20 x 0.14 | 455/68, 456/68, 228/34, 682/68 |
| shutter_wood_closed | s m n d | 1.65 x 2.19 x 0.04 | 455/68, 455/68, 288/34, 682/68 |
| ac_split_a | - | 0.97 x 1.57 x 0.43 | 721/86 |
| ac_split_b | - | 1.10 x 1.73 x 0.47 | 911/78 |
| ac_split_c | - | 0.99 x 2.13 x 0.44 | 949/92 |
| ac_window | - | 0.66 x 0.90 x 0.44 | 228/54 |
| ac_rack3 | - | 1.01 x 2.83 x 0.43 | 1559/222 |
| pipe_drain | - | 0.56 x 3.20 x 0.15 | 558/8 |
| pipe_gas | - | 0.35 x 3.20 x 0.08 | 390/6 |
| pipe_bundle | - | 0.34 x 3.20 x 0.14 | 499/20 |
| cable_run | - | 0.17 x 3.20 x 0.03 | 367/6 |
| cable_box | - | 0.28 x 0.64 x 0.10 | 347/10 |
| meter_box | - | 0.71 x 1.20 x 0.20 | 535/32 |
| electric_cabinet | - | 0.96 x 1.52 x 0.39 | 474/28 |
| gas_tanks | - | 1.04 x 1.73 x 0.57 | 1463/114 |
| satdish | - | 0.75 x 1.22 x 0.70 | 651/61 |
| antenna | - | 1.10 x 2.45 x 0.60 | 384/52 |
| laundry_a | - | 1.80 x 0.88 x 0.50 | 1254/82 |
| laundry_b | - | 1.80 x 1.27 x 0.45 | 960/58 |
| laundry_rack | - | 1.16 x 0.93 x 0.66 | 792/94 |
| plants_a | - | 1.24 x 1.05 x 0.49 | 1358/214 |
| plants_b | - | 1.01 x 0.71 x 0.42 | 829/195 |
| plants_c | - | 1.06 x 1.34 x 0.73 | 644/80 |
| plants_d | - | 0.82 x 1.81 x 0.30 | 700/156 |
| balcony_set | - | 1.93 x 0.86 x 0.62 | 1158/149 |
| bike_hung | - | 1.70 x 0.91 x 0.59 | 1610/90 |
| camera_dome | - | 0.12 x 0.31 x 0.23 | 418/22 |
| wall_lamp | - | 0.24 x 0.42 x 0.10 | 320/15 |
| number_plate | - | 0.34 x 0.24 x 0.01 | 68/12 |
| intercom | - | 0.16 x 0.37 x 0.05 | 532/20 |
| mailboxes | - | 0.83 x 0.58 x 0.24 | 182/30 |
| bougainvillea_wall | - | 2.43 x 2.99 x 0.40 | 1690/404 |
| door_bauhaus | - | 2.84 x 2.93 x 2.50 | 1258/230 |
| door_block | - | 3.20 x 2.88 x 1.70 | 1365/166 |
| door_pilotis | - | 3.40 x 2.86 x 3.40 | 2111/370 |
| door_modern | - | 3.28 x 3.10 x 3.55 | 1612/338 |
| door_office | - | 3.50 x 3.31 x 4.35 | 1237/308 |
| door_wood | - | 2.04 x 3.23 x 0.99 | 867/207 |
| door_service | - | 1.14 x 2.17 x 0.51 | 400/97 |
| garage_ramp | - | 3.20 x 2.72 x 0.82 | 378/50 |
| shop_shutter | - | 3.20 x 3.12 x 0.45 | 404/96 |
| shop_glass_a | - | 3.20 x 3.16 x 2.93 | 1835/418 |
| shop_glass_b | - | 3.20 x 3.18 x 2.93 | 1789/364 |
| shop_wood | - | 3.29 x 3.23 x 2.99 | 2327/532 |
| shop_terrace_deck | - | 3.20 x 1.02 x 2.01 | 1824/244 |
| col_round | - | 0.36 x 3.20 x 0.35 | 140/16 |
| col_square | - | 0.34 x 3.20 x 0.34 | 80/8 |
| col_v | - | 1.83 x 3.20 x 0.36 | 158/16 |
| beam_edge | - | 1.00 x 0.30 x 0.08 | 12/8 |
| parapet_cap | - | 1.00 x 0.09 x 0.27 | 22/10 |
| cornice_stone | - | 1.00 x 0.32 x 0.24 | 95/10 |
| stringcourse | - | 1.00 x 0.12 x 0.06 | 10/6 |
| corner_quoin | - | 0.44 x 0.49 x 0.44 | 40/8 |
| fin_vertical | - | 0.10 x 3.20 x 0.32 | 74/6 |
| ledge_window | - | 3.20 x 0.16 x 0.18 | 38/6 |
| louver_panel | - | 0.60 x 0.45 x 0.05 | 132/4 |
| brise_soleil | - | 1.71 x 3.20 x 0.17 | 828/38 |
| stair_glass | - | 1.46 x 3.21 x 0.15 | 284/24 |
| scaffold | - | 3.20 x 3.27 x 1.22 | 782/12 |
| heater | - | 1.32 x 2.01 x 2.45 | 740/110 |
| heater_double | - | 2.16 x 2.01 x 2.45 | 838/127 |
| heater_modern | - | 2.14 x 1.59 x 2.86 | 659/81 |
| roof_ac_big | - | 2.56 x 1.76 x 1.24 | 1320/56 |
| roof_ac_row | - | 3.12 x 0.75 x 0.60 | 1266/152 |
| vent_pipe | - | 0.27 x 1.03 x 0.27 | 328/21 |
| vent_mushroom | - | 0.62 x 0.61 x 0.61 | 422/18 |
| roof_hatch | - | 1.10 x 0.36 x 1.18 | 176/28 |
| stairhouse_door | - | 1.40 x 2.38 x 0.46 | 618/26 |
| antenna_mast | - | 2.59 x 4.00 x 2.39 | 657/129 |
| water_tank | - | 1.86 x 1.93 x 1.30 | 848/128 |
| pergola | - | 3.20 x 2.63 x 3.30 | 644/152 |
| roof_rail | - | 3.20 x 1.07 x 0.10 | 126/30 |
| roof_planter | - | 1.41 x 1.32 x 0.56 | 1686/329 |
| roof_chairs | - | 2.00 x 1.01 x 1.11 | 820/130 |
| pv_row | - | 3.20 x 0.55 x 1.75 | 586/46 |
| chimney_steel | - | 1.56 x 2.58 x 1.44 | 536/72 |
| fence_wall | - | 3.20 x 0.92 x 0.25 | 402/12 |
| fence_wall_bars | - | 3.20 x 1.48 x 0.24 | 990/56 |
| fence_hedge_box | - | 3.24 x 1.33 x 0.78 | 1024/20 |
| gate_steel | - | 1.32 x 1.77 x 0.20 | 741/64 |
| bin_green | - | 0.63 x 1.06 x 0.86 | 855/12 |
| bin_orange | - | 0.63 x 1.08 x 0.86 | 855/12 |
| bins_niche | - | 3.20 x 1.56 x 1.02 | 651/50 |
| letterbox_row | - | 1.66 x 1.25 x 0.27 | 424/44 |
| step_1 | - | 3.20 x 0.16 x 0.30 | 40/6 |
| step_2 | - | 3.20 x 0.32 x 0.60 | 80/16 |
| step_3 | - | 3.20 x 0.48 x 0.90 | 120/24 |
