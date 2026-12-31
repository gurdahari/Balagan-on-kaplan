# Characters: figures, looks, motions

Contract: `docs/ASSET_FORMATS.md` ("Conventions", "Characters"). Scripts `tools/characters/`, results `game/assets/chars/`, code `game/js/actors/{bodies,looks,anim,gait,ways,habits,over}.js`, tables `game/data/{gaits,habits}.js`. Source: Microsoft Rocketbox (MIT), adults only.

## What is there
* 35 figures `av_<id>.pack.json/.webp` (three levels of detail: 4900 / 1480 / 490 triangles) and `hero.pack.json`, `hero_c.webp`, `hero_n.webp`.
* `heads.pack.json`, `heads_*.webp`: the heads (32 faces of nobody and seven Rocketbox heads that stay, `KEEP` in `build_heads.py`), the folds of an old man and an old woman, a beard, and the table of regions and shapes.
* `clips.pack.json`: all motions (names, seconds, speed: `chars.json`, written by `write_index.py`; catalogue: `docs/MOTIONS.md`).

## One figure, many people (`looks.js`)
Everybody carries four whole numbers (`K.look`, made by `pack({...})`) and a colour of hair (`K.hair`); no draw call, no triangle more.
* `head` = another head: all Rocketbox heads share one layout of picture and mesh, so every head lies at the same place of its picture (`head_map.warp`) and fits on every body of the same sex. `Bodies.heads.m/f` lists them. The colour of the skin is matched.
* `hide` 1 takes the loose hair off (the scalp below is there at every level), 2 presses it flat under a hat; `bald` 0-3, `sides` 0-3, `vol` 0-3, `beard` 0-6, `grey` (beard only).
* `age` paints folds, bags and spots and lets skin sink; `belly`, `muscle`, `stoop`, `heavy` 0..1 change the build; `pants` = colour of the trousers.
* `lookFor(B, av, age, r, fixed)` rolls a look: age 0 up to 25, 1, 2 from 55 on. The street gets it through `g.dress` (people.js), the rally in `crowd.js` and `cast.js`; a named figure may fix fields with `look:{...}` in `game/data/figures.js`.
* `Faces` (looks.js) remembers who looks how and where: of up to twelve looks the one least like the neighbours is taken, so nobody has the same head, hair and beard as somebody within ten metres (street: `g.dress`, forgets with `p.unsee()`; rally: `crowd.fc.look(...)`). `people.pick()` takes of three figures the one seen least.
* Dyed hair (`HAIR.pink`, `HAIR.blue`) keeps its roots and strands and stops at the hair line; the woman with a covered head wears three cloths (`scarf`, `blouse`, `pants`).
* Hair is one thing now: loose hair (part 4), hair painted on the head, brows and beard (alpha of the picture of the head, part 7) take the same colour, always relative to the mean brightness of that hair (`cols.lum`).
* **Who is in the street** (`game/data/street.js`): `KINDS` = about 35 kinds of people (tee, hoodie, track, quilt, tech, office, hip, soldier, pension, courier, guard, ... jeans, leggings, cover, granny, art ...) with their share in streets and among offices, hours and peaks, figures, ages, colours (`TOPS`), trousers, legs, shoes, cut, beards, print, pattern (`open` = open over a shirt, `puffer`, `tank` ...), `ink` tattoos, `card` badge on a string, things worn (`wear`). `dressAs(g, p, KIND, faces)` puts one on, `kindOf` rolls it, `D.hour` keeps the shares of the figures in step with the clock, `g.dress.courier(av, ten)` is for riders. `BRANDS.real = false` takes the couriers and the guards' vests of real companies out. `bare:1` = short sleeves or legs, half as many when it gets cool; `vest` = a waistcoat over a shirt with sleeves of one of these colours (guards, street cleaners).
* **Who goes where** (`AS`, `AT` in street.js; `whoIs(type, area)` in looks.js): `AS` says for every type of walker of `data/rhythm.js` (office, night, pray, sold ...) which kinds he can be, `AT` what is more or less frequent in a street or a kind of place. `town.person()` puts both into `g.dress.who` before it dresses somebody, so an office worker has no tracksuit and soldiers wear the uniform figures. Who comes without them (rooms, cafes, missions) is drawn from the whole street.
* **On duty** (`ROLES`, `TYPES` in `data/types.js`): `guard`, `guard_o` stand at the gates of the Center and of every institution whose `who` names a guard, while it is open (`GATE` in `js/life/types.js`, no weapon); `sweeper` = street cleaner with broom and vest, mostly in the morning.
* **Skin first**: `skinOf` rolls one of seven skins (`SKINS`), then a head of about that brightness is looked for and recoloured. `LEGS`, `SHOES`, `PATTERN` are names for numbers in `pack()`.
* **Prints** (`prints_0-3.webp`, `tools/characters/prints.py`): 32 pictures; number 1-31 on the chest, 32 + n large on the back and small above the heart; 25, 26 badges, 27, 28 tattoos for the arms.
* **Hair as a piece of its own** (`k.wig`; `WIGS` in street.js; `hair.pack.json`, `hair_0.webp`, `tools/characters/hair_make.py`): waves, long, curls, bob, buns, a man's knot, curls, sidelocks, or the loose hair of `female_adult_15`; drawn by `people.js wig()` and the crowd, own loose hair hidden.
* **Faces of nobody** (`tools/characters/facelist.py`, `faces/`, `faces.py`): front pictures of invented adults, brought into the common layout of the heads with 468 landmarks (light of the picture mostly taken out, towards the temples nearly all of it, skin set to one of the seven), then `build_heads.py` as usual. The head layers have at most 63 heads in all. Of every face several pictures were drawn; only those of clearly grown-up people came in, and none that looked like somebody known.
* **Far away one stays who one is** (`farLook(av, look, wig)` in looks.js -> twelfth float of a person in `far.js`): skin, cut of hair (seven shapes drawn round the head, `CUT`), beard, open jacket, block or stripes with a second colour, bare legs, shoes. `atlas.js` bakes every figure with skin 3 and without loose hair; `info` and `heads()` hold brightness, sex and the place of the head in every cell. The rally (`CrowdDress` in looks.js, `crowd.dress`) wears what the street wears in that season, half of the shirts of the gathering under an open jacket on a cool evening.
* Far crowd: hair and trousers are grey in the baked pictures and coloured per person; older, heavier people have pictures of their own (`atlas.take(av, lod, true)`).

## Rebuild
Folder W (session scratchpad `chars/`): `rawclips`, `rawav` (npz), `mo` (npm meshoptimizer@1.3.0). Python A = Blender's `bpy`, Python B = numpy, scipy, pillow, opencv, shapely.
```
A tools/characters/extract_clips.py <Assets/Animations> W/rawclips ; A tools/characters/extract_avatars.py W/rawav <avatar folders>
B tools/characters/build_clips.py W/rawclips W/rawav <out> --quiet ; B tools/characters/check_clips.py W/rawav <out>      # wants "problems: 0"
B tools/characters/build_avatars.py W/rawav <out>/clips.pack.json <out> <ids...> --meshopt W/mo                             # about 1 minute each on a free machine; --hero male_adult_17
B tools/characters/build_heads.py <folder with Assets/Avatars> <folder of av_*.webp> game/assets/chars                      # after the figures: takes painted eyes from them
B tools/characters/write_index.py game/assets/chars
B tools/characters/prints.py <fonts, OFL> game/assets/chars ; B tools/characters/hair_make.py game/assets/chars
C tools/characters/faces.py W/rawav <face_landmarker.task> <folder with Assets/Avatars> <out>      # C = Python 3.12 with mediapipe; then build_heads.py '<folder with Assets/Avatars>:<out>' ...
```
A new figure needs a raw npz and its labels in `avatar_labels.py` (LABEL; BALD = scalp is hair only where it looks like it; BEARD = there is one).

## Motions
`pose.py` = authoring kit (docstring lists all channels; also `path`, `lf2/rf2`, `lhs/rhs`, `gait`, `extra`, `points`, `ends`, `on`, `follow`, `exact`, `fem`, `turn`, `phase`, `lift`). Sources: `clips_mocap.py` (Rocketbox recordings), `clips_author.py`, `clips_more.py`, `clips_fight.py`, `clips_protest.py`, `clips_street.py`, `clips_daily.py`, `clips_scene.py`. Every authored clip exists for man and woman.
Pack: rotations as smallest three (`rot3`), read with `rig.read_clips`; `thin()` leaves out frames that a straight line replaces.
Meta: `hit:[t0,t1]`, `part`, `cancel`, `path` [[t,x,z]..], `grip2`, `beats`, `hits`, `sound`, `strike`, `dir`, `lectern`, `hop`, `props`, `lift` (height of the other person), `mate` clips start together with the same `phase`.
Newer parts: `clips_climb.py` (walls, falls, crawling), `clips_holds.py` (grips, throws), `clips_pairs.py`, `clips_small.py`, `clips_habits.py` (kerb, car, low wall, dog, trolley). Newer meta: `obstacle{height,near,far,thin,under}`, `kerb` [distance of the edge, depth of the road], `back`, `seat` [height, distance of the edge], `rail`, `side`, `to` (what follows).
`build_clips.py --only a,b` + `patch_clips.py` put single clips into the pack that is there (seconds instead of five minutes); the rest stays bit for bit.
**Grown motions** (`gait.js` + `data/gaits.js`): 120 walks, runs, stands and sits are made in the game out of a clip of the pack and a row of numbers (step, lift, lean, side, hands on the hips, on a cane, on a rail ...) at the first use; ask for them only with `lib.get(name, sex)`.
**Ways of being** (`ways.js`): `g.way(p)` gives everybody a row of `WAYS` by age, body, clothes, hour, rain and character: walk, idle, run, how he sits and what he carries; `g.way(p, 'tipsy')` or a mood changes it. `manner()` adds small differences of the bones per person.
**Feet**: `Animator.stand()` once a frame before `update`: whoever stands keeps both feet on their spot (`plant`) and follows with one small step after the other when the body turns or is pushed; the body turns no faster than the feet can. `an.nudge = [0|1, out, up, weight]` shifts a hand (a rail of another height).
**Habits** (`habits.js` + `data/habits.js`): sit on the kerb or a low wall, lean on a car, tie a shoe, over a fence to the way behind it, over the sleeping dog, hold the rail, trolley up the kerb, squeeze through a gap, wait on one leg. One row each: place, how often an hour, for whom, motions. `ABLE` = what a body can climb and how it gets up. The place is measured from the colliders (`over.js`), so new quarters work by themselves. A person in a habit has `p.own = 'life'`, `p.brain`, `state 'rest'` and `p.fixed` (no floor, no pushing) while he sits or climbs. `on` = in passing, without stopping (a sip, a yawn, a look at the watch). `boost` raises the frequency where few people are, so that something is always going on; `g.habits.count` counts. Tie `movers` in `data/company.js`: two carry a mattress, a door, a painting or a sofa (`WAYS.haul.load`, `WAYS.sofa.load`, drawn in `Habits.carry`, falls into the physics when one of them is hit). Way `pram` = `push:'pram_goods'`, an old pram full of shopping (nobody lies in it). `puddles.js`: puddles when it is wet, always at the same places; people jump over them, cars splash (event `splash`).
Preview: `tools/characters/preview/` (`au.py` draws authored clips in 1-3 s without building the pack).

## Known faults
* Fingers are merged: a pointing hand shows a relaxed one. In `roll` and `land_roll` the hands are 60-67 mm in the ground for a few frames. `kneel_help` and `check_pulse` reach 8-14 % too far.
* The hero and the policewoman have pictures of their own: no other head, no hair colour. `female_adult_08` has no scalp under her hair, `female_adult_06` and `male_adult_18` are covered.
* 100STYLE (zenodo.org) is not reachable from this machine.
