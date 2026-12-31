# Vehicles: handover

Sources `tools/vehicles/`, helpers `tools/vehicles/dev/`, fonts (OFL) `tools/vehicles/fonts/`, results `game/assets/vehicles/`.

## Company colours (31 Dec 2026)
* `game/data/liveries.js`: which firm drives what and how often (`FIRMS` per type, `OWN` private colours, `BUSES` lines and companies, `COURIER`, `STAND` = what stands on the hire places of the map), `FITS` = outfits (extra meshes) per type.
* `js/vehicles/livery.js`: `Livery.dress(car, seed, firm)`: firm `undefined` = drawn by weight, `null` = private, a name of `FIRMS` = that company. `new Car(type, { ..., firm })` calls it for traffic and parked cars. `Livery.courier(car)`: jacket of the rider (true 10bis, false Wolt, null his own clothes); `Livery.helmet`.
* `assets/vehicles/veh_brands.webp` + `.json`: 140 cells (`tools/vehicles/brands.py [preview]`), the shader finds the cell by `c.lv` (packed with the siren in `aC2.a`, see `batch.js`). Slots: truck, van, bus_logo, ad, zuz_he, bike, led, zuz_box, car. Order of a slot = order of the names in `brands.py`.
* Extra meshes (sign, box, app, share, num, tow, refuse, fire ...): `tools/vehicles/liveries.py [types]` (bpy), then `pack_vehicles.py`, then `node tools/vehicles/levels.mjs`.
* **Fire engine** = truck with the outfit `fire`, tow truck = `tow` (firm `shagrir`); `combat/crew.js` and `data/crash.js` use them, `combat/rigs.js` only keeps the folding ramps.
* **Hired two-wheelers** stand where the map has places (`js/vehicles/hire.js`); one can ride away on them. Couriers and hired scooters in the traffic: give `firm:'lime'|'bird'|'dott'` to an `escooter`, `'lime'|'metrofun'` to a `bicycle`, `'wolt'|'10bis'|'dominos'|...` to a `scooter`, `null` to a private one, and no colours of your own.
* `BRANDS.real = false` leaves only public ones (police, ambulance, fire brigade, city, school, line numbers).
* **Levels:** the vertices of a type are numbered mesh after mesh (`lv.v`). Before, police car and ambulance lost their marks and the light bar beyond five metres, because their parts lay more than 65535 vertices apart. Standing two-wheelers change to a coarser level at half the distance, cast the shadow of their coarsest level only, and show up to 180 m on "low" (`quarters.js`), 260 m above it.
* `Cars.blocked` (a parked car inside a bin or kiosk is taken away) leaves two-wheelers out: they stand in racks and docks on purpose, and waking them there throws nothing into the air (measured at a dock on Begin).
* **Vehicles of missions:** `firm:'wolt'` in the cast (`missions/actors.js` hands it on). Without `firm` a mission car keeps its own colours and never gets a sign.
* **Cost** on ten streets ("low", 13 h): before 86.9 draw calls and 340,000 triangles, now 89.6 and 360,000.

## State
* `vehicles.pack.json` (6.7 MB) is the last working pack: 20 types, all with baked occlusion and LOD:
  sedan hatch suv ev sport taxi police van sherut bus truck pickup ambulance watercannon scooter motorbike policebike escooter bicycle heli.
* `veh_decals.webp` (0.168 MB, now lossless) is newer than the pack and fits it. Only change: `train_num` has dark digits.
* Checked by rendering from the pack: the 17 types of the first two batches. ev, pickup and heli were rendered from the build cache only.
* Driver fit from the pack passes for all types that have a steering wheel.

## Open
1. **train_car / train_loco** (`trains.py`): both build, shape and livery looked right, but only without occlusion, and they are NOT in the pack.
   Not looked at: the last edits of train_loco (roof colour cut at z = 10.56, mask outline, lamp end), both LODs, doors open, cab interior.
   LOD 916 / 1062 triangles (target 900). train_loco takes the meshes mid, doors*, wheel from the cache of train_car: build train_car first.
2. **cart** (shopping trolley): no code. Idea: thin bars, 4 castors, handle, child seat, decal `cart`, about 1.5k triangles.
3. **kiosk_truck** (falafel truck): no code. Idea: like `sherut` in `boxcars.py` (shares doors, bumpers, hood, wheel, steer with the van), hinged mesh `flap`
   on the right (-X, kerb) side, counter, kitchen, decals `falafel` and `menu`.
4. Size: folder limit 6 MB, 5.47 MB used. Estimate for both trains 0.35 MB. To make room: LODs of scooter, motorbike, policebike, bicycle, heli, bus (1040-1540 triangles).
5. Rebuild sedan hatch suv sport, then taxi police: `finish.car_lod` and `carbuild.py` changed after they were built; look at body and LOD again.
   `boxy.py` and `panels.py` also got new options after the box vehicles were built (meant to be off by default, not re-tested on them).
6. Final check from the pack, `docs/ASSET_FORMATS.md` does not yet describe the format changes below.

## Rebuild
Needs a Python with `bpy` 5.3.1 and numpy, scipy, shapely, pillow (may be a second venv, given by BALAGAN_PYLIB). At most 2 jobs at a time.

    export BALAGAN_PYLIB=<venv>/lib/python3.13/site-packages
    export BALAGAN_VEH_BUILD=<cache folder>        # one pickle per type, about 23 MB in all
    PY=<bpy venv>/bin/python
    $PY tools/vehicles/build_vehicle.py sedan hatch suv sport ev pickup van bus truck watercannon scooter motorbike escooter bicycle heli train_car
    $PY tools/vehicles/build_vehicle.py taxi police sherut ambulance policebike train_loco    # these use the caches of the first line
    $PY tools/vehicles/pack_vehicles.py > pack.log     # packs every type found in the cache
    python tools/vehicles/decals.py                    # atlas

`-noao` before the type names = quick build without occlusion. Never pack such a cache. 10-30 s per type.

## Caches
They were in the session scratchpad `/tmp/claude-0/s/565722510795/scratchpad/veh/` (`build/` = pickles) and are lost with it; the commands above make them again.
The pickles of train_car and train_loco left there are `-noao`: rebuild both before packing.
Preview: `dev/web.py TYPE "az,el,dist,fov,tx,ty,tz;..." street [pack noao cmp open=1 out=name]`. Set BALAGAN_VEH_WORK to a folder with `web/` holding
`dev/view.html`, `three.module.js`, `three.core.js` (r180) and a copy of the atlas; needs google-chrome. Other helpers still contain the old scratch paths.

## Format changes against docs/ASSET_FORMATS.md
`ix` is u16; optional equipment in `types.<t>.extras`; more meshes (bumperF, bumperR, hood, trunk, steer, wheelR, turret, rotor, tailrotor ...) with
`pivot, axis, open` or `slide` and `parent`; uv.x of non-decal vertices = occlusion; full list in `NOTES` in `pack_vehicles.py` (also in the pack's meta).

## Known faults
* Triangle counts are above the brief: cars 10.8-13.6k without wheels, bus 13.9k, heli 13.8k.
* heli: the LOD has no rotors (draw meshes `rotor`, `tailrotor`); small dent in the reflection at the rear deck corner of ev; hard lower door crease on sport.
* Flat parts seen exactly edge-on (train seats, ceilings) can show a one pixel line in the preview.
