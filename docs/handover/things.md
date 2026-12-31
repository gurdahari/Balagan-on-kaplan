# Handover: things (what people hold, wear, throw; what stands in the street; real names)

State 31 Dec 2026. The pack holds 238 items (`game/assets/things/things.pack.json`, labels `things.webp`), drawn by `js/actors/things.js`.
Vehicles in company colours: see [vehicles.md](vehicles.md). List of the real brands: `game/data/brands.js` (`list` = shops, `things` = brands of things), signs in `tools/map/logos/png`.

## Things of the street (`js/world/street.js`, `js/world/props.js`, pictures `assets/tex/street.webp` + `street.json`)
One sheet of 2048 x 2048 with all printed faces, one material (`Street.mat`), one draw call per kind of thing. Made by `tools/street/sheet.py [preview.png]`; the slots and their cells are in `street.json`.
- **What there is:** 17 posters + a plain one at bus stops and billboards, line boards with the real street name, cash machines (Leumi, Hapoalim, Mizrahi-Tefahot, FIBI, Discount, general), fridges (Coca-Cola, Neviot, Pepsi), ice cream chests (Nestle, Strauss),
  booths of Mifal HaPais and newspaper kiosks, red mail boxes and parcel lockers of Israel Post, BoxIt lockers, cabinets of the electricity company and Bezeq, bins and cages with their labels, parking signs, totems of Metrofun and of the scooter bays, parasols with seven beer and cola brands, red Coca-Cola napkin holders.
- `pic(p, slot, x, y, z, w, h, yaw, { k, lit, on })` puts a cell on a model (5th parameter of the models in `props.js`). `choose(name, thing)` picks picture and shape by the place, `t.vv` = shape, `t.v` = picture.
- **Beside the doors of shops** (`Props.fronts`): cash machines at every bank and where the map has one, fridges and ice cream chests at kiosks, markets and cheap kitchens (`COLD` = share per kind of shop), mail box and locker at the post office. They keep clear of the doors; the terraces plan around them.
- Surfaces 62 and 63 of the world material (`ground.js`) are smooth paint and dark glass without a picture; the props used the plaster picture before and looked like stone.
- **Parasols and napkin holders:** `js/world/dining.js`. **Shopping bags:** cells `BAGS` in `tools/things/labels.py`, `bagOf()` in `js/actors/ways.js` (cell 200 + i of a held `shopping_bag`).
- **Switch:** `BRANDS.real = false` hides every picture with a brand (`plain` in `street.json`: -1 = nothing, else the neutral cell) and gives plain bags. The labels on bottles, cans and boxes of `things.webp` and names in texts have no plain version.

## Real names in texts
Commercials on television (Wolt, Coca-Cola, Leumi, Gett, Neviot, with their marks), menus (Coca-Cola, Goldstar, Elite Arak), the bank on the phone, the letters at home (Israel Electric, municipality, Mei Avivim), the football match on television, the volunteer medics at an accident (United Hatzalah), the Wolt scooters of the missions, and the firms on office floors, lobby boards and in talk about work (`FIRMS` in `data/citylogic.js`).
Invented on purpose stay: law firms, architects, dentists, clinics, massage, driving schools (surnames, bodies), the channels and radio stations of the game (they bring invented and political news), the towing firm of chapter 1 and everything else in missions, the goofy goods of the shopping channel.
**Left because they are recorded** (`assets/voice/voice.json`): the scene about the hired scooter called "Move": `sc_zuz_ejeil h7kns zi3d1 3k9kz lmwh5 u7i6o tisjq zy6k6 i64dj` (`data/scenes/quarrels.js`).

## Rules
Real names only where nothing shameful, criminal or political happens. New marks only from public repositories, npm packages or the brand's own page, otherwise drawn by hand and noted as `drawn`; Wikimedia is closed for programs.

## Format (`balagan-pack-1`, read with `loadPack`)
Buffers shared by all items: `p` i16x3, `n` i8x3, `c` u8x3 (sRGB, ambient occlusion multiplied in), `m` u8 material id, `uv` u16x2 (/65535), `ix` u16.
Three points differ from the original order or were left open there; they were sent to main and not answered:
1. **`p` is in tenths of a millimetre**: metres = p * `meta.unit` (0.0001). Whole millimetres were too coarse for guns and rims.
2. `ix` is relative to `v0` of its `lod` entry.
3. Moving parts lie **inside** lod[0]: `parts.x.v0/i0` are absolute, the index values stay relative to `lod[0].v0`. Leave the range out of the body when it is drawn separately.
- `meta.items[name]`: `lod:[{v0,nv,i0,ni,g0}, ...]`, `box`, `mass` kg, `col:{t,c,h[,ax]}`, `grip2`, `tip`, `tags`, `parts`, on bottles `neck` (where to hold one that is used as a club, turned over).
- `g0` = number of indices before the first glass triangle; glass (material 8) always comes last.
- `parts.x.kind`: `slide` (along `axis` by `travel`), `turn` (about `axis` through `pivot` by `angle`, radians), `loose` (bottle cap, hide once open), `fill` (liquid, hide when empty).
- Materials: 0 matte 1 tint 2 printed sheet 3 polished metal 4 dark metal 5 label (things.webp) 6 fabric 7 rubber 8 glass 9 glow 10 plastic 11 wood 12 food gloss 13 leather. All vertices of a triangle share one id.
- uv v = 0 is the BOTTOM of the picture; colour = picture * `c`. Surfaces are closed or have two layers, so back-face culling can stay on.

Item space: origin = centre of the right hand's grip, +Y towards the thumb, +Z where stretched fingers point, +X out of the palm. Things worn: origin = joint, rest pose, +Z forward.

## Rebuild
Python with numpy, scipy, shapely, numba, mapbox_earcut, pillow with raqm (was `$S/work/venv/bin/python`, S = the session scratch folder). No Blender needed.
```
cd tools/things
python build.py make [names]    # model into the cache
python build.py labels          # things.webp
python build.py pack            # collects EVERYTHING that is in the cache, so run make for all items first
python build.py check           # exit code 1 while there are problems
python view.py out.png names --views 35,20/215,15 [--lod 1] [--back] [--hands 2]    # preview sheet, software renderer
python prof.py names            # triangles per piece
```
- Cache: `$BALAGAN_THINGS_WORK/cache/*.pkl`, default in the session scratch folder. It is NOT in the repo and will be gone: run `make` without names, then `pack`. Changing a label's size moves the others: `labels`, then `make` for the items that use labels.
- In the repo because they came from the scratch folder: `ttf/` (Hebrew + Latin merged by `fonts.py` from @fontsource packages) and `handR.npz` (hero's right hand, written by `hand.py`).

## Files
`kit.py` modelling kit, `bake.py` shade, welding, item class, `labels.py` pictures, `guns.py`, `bottles.py`, `build.py`, `view.py`, `prof.py`, `hand.py`, `fonts.py`.
New item: a function with `@item(name, mass, 'tags', 'box|cyl|ball')` in one of the modules listed in `build.py` (`police melee street protest daily food head body` are loaded as soon as the files exist).
