# The Saturday evening rally on Kaplan (game/js/crowd, game/data/rally.js, slogans.js, press.js)

`game.rally.start(2023 | 2026, { phase, size })`, `game.rally.stop()`. Phases: arrive, stage, march, sit, clear, home, after, end (`rally.to(phase)`, hours in `COURSE`). 2023: against the government, 2026: against the other government; both camps have the same means.

| file | what it does |
|---|---|
| rally.js | builds and clears everything, programme (`act`: gap, line, answer, react, stop, mine), LED walls (`show`), light (`light`, `shine`, `glow`), event `rally` |
| crowd.js | tables of all people, places (`raster`, `place`), who wears and does what (`MODES`, `how`, `when`, `wears`), the figures near the camera (`skinned`), real `Person`s within reach (`promote`, `mind`) |
| far.js, atlas.js, moves.js | everybody further away as a picture; one instanced draw call; motions in `M` (rally `'r'`, street `'s'`), near variations in `VAR` |
| flow.js | walking: AT, RUN, GO, PATH, OFF, ASIDE, HOLD; routes, fright |
| folk.js | circles of friends, queues at the stands, people on benches and blocks, walkers on the two free lanes, somebody who squeezes past the player |
| cast.js, data/figures.js | the 24 named figures and groups of docs/PROTEST_PEOPLE.md: place on the street, things (`set`), habits (`HABIT`: base motion, clips, things in the hands), lines `t_<id>`, what the player can do with them (`act`, answers `r_<id>`); `stay` = does not march, `roam` = walks about, `spin` = ring of dancers |
| heat.js | the temperature: quarrel, push at the barriers, flare, rockets, bottle, stones, one burning patrol car (`HEAT`, `WARMTH` in rally.js of data), plain clothes, the wrong arrest; event `temperature` { k, T } |
| light.js | `SHOW`: light of stage, nearest screen and telephones; `SIDE_FS`: lamp light from the side (slope of the light map) for people, pictures and flags |
| feed.js | the live picture of whoever speaks on the LED walls (256 x 336, 12 times a second, only while a name is shown) |
| banners.js | flags and signs, one sheet of 64 cells (0-7 flags, 8.. signs) |
| edge.js, cops.js, aid.js, car.js, jet.js, join.js, course.js | barriers, stands, press; police; medics; cars in the crowd; water cannon; taking part; course of the evening and the Ayalon |

- Who comes: per year `age` (from 55 on, 18 to 25), `come` (friends, big groups; the rest alone or as couples), `temperature`, `trouble` (share of people who may throw something, drawn by a number everybody carries, never by origin). `C.old[a]` 0 1 2, `C.sets[C.grp[a]]` = the group; groups arrive, march, stand and leave together (course.js `walk`, `enter`, `homeward`).
- The heat near the player is `clamp(temperature + x) * WARMTH[phase]`; x grows with every blow and falls when the player helps. `rally.heat.make('burn')` starts one of them for a test. A person who has a part gets `C.busy` and `p.busy`; `rest(p)` gives him back to the crowd.
- Moments for the player: `data/scenes/kaplan.js` (reporter, driver, father, officer on the ground), played by the scene director; helping raises `join.fame` (more people join in) whatever camp they are from.
- Numbers: `SIZE` (people per preset), `PLACE.density`, `PLACE.square` (junction with Begin behind the stage; its links are closed too, `onSquare`). Figures instead of pictures up to `crowd.near`, all triangles up to `crowd.fine`.
- `person.camp` is 'for' or 'against' (like in the written lines), `person.side` the number in `CAMP`. `rally.topic(p, m)` picks the kind of line for `p.bark`.
- A second crowd elsewhere: `CrowdAtlas.of(g, 'street')`, `new FarCrowd(R, atlas, F, T, hands, crowdSet())`, `stepOf(F, o, t, moves)`; own motion rows at the end of `M` with the last field `'s'`, and raise `NMV`.
- bodies.js: `uHr` is a vec4 (w = how bright the hair may get), `bodies.dim` = people cast no shadow (set by the rally at night), `K.tint[3]`: +1 clothes take the tint, +2 stands in a crowd, +4 looks at a telephone, +8 films. A new instance attribute for the wardrobe has to be added in feed.js too.
- Test page: `r.sound = () => {}` and `crowd.audio = false`, otherwise the beat waits for a sound that never starts.

## Where it stands (30 Dec, 14:00 UTC)
- **Done** (`90d4cee`, joined to main): the evening with 24 figures, temperature, moments, groups that stay together, the Ayalon.
- **Begun** (`aa496c3`, not started once): small gatherings, part 1 of the next step. Ready: `Crowd(g, [west, north, cells x, cells z], true)` has a grid of its own and no ears on the street; `raster(keep, [x0, z0, x1, z1])` maps any place; `types`, `faces`, `wardrobe` choose figures and clothes without a rally; `sheet(R, { signs, flags })` paints 4 x 4 or 4 x 6 pictures, Arabic too; `Banners(..., cap)`, `build(L, tex, grid)`; every raised person knows his crowd (`p.mob`).
- **Open for it:** `game/js/crowd/small.js` (class `Small`: people of one gathering with `Cast`, `Join`, `CarIn`; class `Smalls` = `g.rally.small`: `put({ type, at:[x, z, yaw], n, secs })` gives `{ phase: come stand pack go over, end(), clear() }`, event `gathering`), `game/data/groups.js` (18 groups: five of the left, five of the right, eight causes), their lines, `people.js` lines 168-175 (`p.mob` instead of `g.rally.crowd`), `join.js` `hint`, one line in `Rally.update`.
- **How they should live:** come in companies along ways found on the half-metre map (never over a roadway), chat, chant, speak, sing, argue with a visitor in a thread, pack up, leave in companies and become ordinary walkers; far from the player only their clock runs.
- **Then:** companies in a panic hold on to each other and look for each other; the calendar of evenings.
- **Seen in a picture, to repair:** raised arms (chant, cheer) bend back until the fists touch the head; they have to go up and forward.
