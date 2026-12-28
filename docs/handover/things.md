# Handover: things (what people hold, wear, throw, fight with)

State: work stopped in the middle because the usage limit was near. The pack is valid and usable, but holds **25 of 160** items.

## Done (in `game/assets/things/things.pack.json`, 1.0 MB, and `things.webp`, 136 kB)
- Guns: pistol revolver smg shotgun rifle marksman taser flaregun paintgun gas_launcher; loose: mag_pistol mag_rifle shell_box casing.
- Bottles and cups: beer_bottle beer_green wine_bottle arak_bottle water_bottle soda_bottle can coffee_cup juice_cup tumbler mug.
- Every one was looked at from two sides; only pistol, smg and paintgun were looked at with the hero's hands.

## Open (nothing modelled yet)
The complete list with the exact names is `WANT` in `tools/things/build.py`; `build.py list` prints what is missing.
Whole groups are open: police, hitting, street, protest and media, everyday, food, memory, worn on the head, worn on the body.
`docs/THINGS.md` (the document the task asked for) is not written. Not done either: red back-face render, a look at LOD 1, loading the pack in the real game, hats tried on avatars.

## Known faults (`build.py check` reports 6 problems)
- pistol, taser, flaregun: about 1 % of the LOD 0 triangles look against their normals (not investigated; probably small bevels). May show as dark specks.
- LOD 1 over the budget of 300 triangles: marksman 493, revolver 334, rifle 333.
- LOD 0 over the budget of 2200: rifle 2596, marksman 2686, paintgun 2410, gas_launcher 2256, shotgun 2212. water_bottle 994 (budget 900).
- Black guns look rather dark in the preview light. Wood on the revolver grip had dark blotches from baked shade; not looked at again after the last change.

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
python build.py make [names]    # model into the cache; all 25 take about a minute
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

## Worked out for the next items (from the clips in `tools/characters`)
- Two-handed hitting (`two` in clips_fight.py): left hand .145 below the right one, shaft from y -.24 to +.62. One hand (`stick`): -.10 to +.60.
- broom: brush at y -1.305, wide along X, top at +.10, grip2 (0,-.22,0). Signs: grip2 (0,-.33,0), pole -.58 to +1.02. Big flag: pole -.25 to +1.35.
- Long guns: bore about +.10 above the grip, left hand near (0, .05, .33). Drum: origin = centre of the skin, radius .20. Phone and book: screen or pages face -Z.
- Plan: guitar held by the neck (body at y +.52), pan with its bottom to +Z, matkot and golf club face along X, shield with its normal along +Z at z +.07.
