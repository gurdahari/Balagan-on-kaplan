# Characters: figures, looks, motions

Contract: `docs/ASSET_FORMATS.md` ("Conventions", "Characters"). Scripts `tools/characters/`, results `game/assets/chars/`, code `game/js/actors/{bodies,looks,anim}.js`. Source: Microsoft Rocketbox (MIT), adults only.

## What is there
* 35 figures `av_<id>.pack.json/.webp` (three levels of detail: 4900 / 1480 / 490 triangles) and `hero.pack.json`, `hero_c.webp`, `hero_n.webp`.
* `heads.pack.json`, `heads_0..12.webp`: 22 more heads, the folds of an old man and an old woman, a beard, and the table of regions and shapes.
* `clips.pack.json`: all motions (names, seconds, speed: `chars.json`, written by `write_index.py`; catalogue: `docs/MOTIONS.md`).

## One figure, many people (`looks.js`)
Everybody carries four whole numbers (`K.look`, made by `pack({...})`) and a colour of hair (`K.hair`); no draw call, no triangle more.
* `head` = another head: all Rocketbox heads share one layout of picture and mesh, so every head lies at the same place of its picture (`head_map.warp`) and fits on every body of the same sex. `Bodies.heads.m/f` lists them. The colour of the skin is matched.
* `hide` 1 takes the loose hair off (the scalp below is there at every level), 2 presses it flat under a hat; `bald` 0-3, `sides` 0-3, `vol` 0-3, `beard` 0-6, `grey` (beard only).
* `age` paints folds, bags and spots and lets skin sink; `belly`, `muscle`, `stoop`, `heavy` 0..1 change the build; `pants` = colour of the trousers.
* `lookFor(B, av, age, r, fixed)` rolls a look: age 0 up to 25, 1, 2 from 55 on. The street gets it through `g.dress` (people.js), the rally in `crowd.js` and `cast.js`; a named figure may fix fields with `look:{...}` in `game/data/figures.js`.
* Hair is one thing now: loose hair (part 4), hair painted on the head, brows and beard (alpha of the picture of the head, part 7) take the same colour, always relative to the mean brightness of that hair (`cols.lum`).
* Far crowd: hair and trousers are grey in the baked pictures and coloured per person; older, heavier people have pictures of their own (`atlas.take(av, lod, true)`).

## Rebuild
Folder W (session scratchpad `chars/`): `rawclips`, `rawav` (npz), `mo` (npm meshoptimizer@1.3.0). Python A = Blender's `bpy`, Python B = numpy, scipy, pillow, opencv, shapely.
```
A tools/characters/extract_clips.py <Assets/Animations> W/rawclips ; A tools/characters/extract_avatars.py W/rawav <avatar folders>
B tools/characters/build_clips.py W/rawclips W/rawav <out> --quiet ; B tools/characters/check_clips.py W/rawav <out>      # wants "problems: 0"
B tools/characters/build_avatars.py W/rawav <out>/clips.pack.json <out> <ids...> --meshopt W/mo                             # about 1 minute each on a free machine; --hero male_adult_17
B tools/characters/build_heads.py <folder with Assets/Avatars> <folder of av_*.webp> game/assets/chars                      # after the figures: takes painted eyes from them
B tools/characters/write_index.py game/assets/chars
```
A new figure needs a raw npz and its labels in `avatar_labels.py` (LABEL; BALD = scalp is hair only where it looks like it; BEARD = there is one).

## Motions
`pose.py` = authoring kit (docstring lists all channels; also `path`, `lf2/rf2`, `lhs/rhs`, `gait`, `extra`, `points`, `ends`, `on`, `follow`, `exact`, `fem`, `turn`, `phase`, `lift`). Sources: `clips_mocap.py` (Rocketbox recordings), `clips_author.py`, `clips_more.py`, `clips_fight.py`, `clips_protest.py`, `clips_street.py`, `clips_daily.py`, `clips_scene.py`. Every authored clip exists for man and woman.
Pack: rotations as smallest three (`rot3`), read with `rig.read_clips`; `thin()` leaves out frames that a straight line replaces.
Meta: `hit:[t0,t1]`, `part`, `cancel`, `path` [[t,x,z]..], `grip2`, `beats`, `hits`, `sound`, `strike`, `dir`, `lectern`, `hop`, `props`, `lift` (height of the other person), `mate` clips start together with the same `phase`.
Preview: `tools/characters/preview/` (`au.py` draws authored clips in 1-3 s without building the pack).

## Known faults
* Fingers are merged: a pointing hand shows a relaxed one. In `roll` and `land_roll` the hands are 60-67 mm in the ground for a few frames. `kneel_help` and `check_pulse` reach 8-14 % too far.
* The hero and the policewoman have pictures of their own: no other head, no hair colour. `female_adult_08` has no scalp under her hair, `female_adult_06` and `male_adult_18` are covered.
* 100STYLE (zenodo.org) is not reachable from this machine.
