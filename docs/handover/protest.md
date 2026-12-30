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
| small.js, data/groups.js, data/dialogue/groups.js | small gatherings anywhere in the city: 20 groups with looks, signs, flags, named figures, lines, visitors (see below) |
| calendar.js, data/calendar.js | the diary: what is on today, the rally that begins by itself on Saturday evening, blockade, strike, tent camp, feast (see below) |
| mates.js | friends who were torn apart by a fright: calls, telephone, reunion |
| edge.js, cops.js, aid.js, car.js, jet.js, join.js, course.js | barriers, stands, press; police; medics; cars in the crowd; water cannon; taking part; course of the evening and the Ayalon |

- Who comes: per year `age` (from 55 on, 18 to 25), `come` (friends, big groups; the rest alone or as couples), `temperature`, `trouble` (share of people who may throw something, drawn by a number everybody carries, never by origin). `C.old[a]` 0 1 2, `C.sets[C.grp[a]]` = the group; groups arrive, march, stand and leave together (course.js `walk`, `enter`, `homeward`).
- The heat near the player is `clamp(temperature + x) * WARMTH[phase]`; x grows with every blow and falls when the player helps. `rally.heat.make('burn')` starts one of them for a test. A person who has a part gets `C.busy` and `p.busy`; `rest(p)` gives him back to the crowd.
- Moments for the player: `data/scenes/kaplan.js` (reporter, driver, father, officer on the ground), played by the scene director; helping raises `join.fame` (more people join in) whatever camp they are from.
- Numbers: `SIZE` (people per preset), `PLACE.density`, `PLACE.square` (junction with Begin behind the stage; its links are closed too, `onSquare`). Figures instead of pictures up to `crowd.near`, all triangles up to `crowd.fine`.
- `person.camp` is 'for' or 'against' (like in the written lines), `person.side` the number in `CAMP`. `rally.topic(p, m)` picks the kind of line for `p.bark`.
- A second crowd elsewhere: `CrowdAtlas.of(g, 'street')`, `new FarCrowd(R, atlas, F, T, hands, crowdSet())`, `stepOf(F, o, t, moves)`; own motion rows at the end of `M` with the last field `'s'`, and raise `NMV`.
- bodies.js: `uHr` is a vec4 (w = how bright the hair may get), `bodies.dim` = people cast no shadow (set by the rally at night), `K.tint[3]`: +1 clothes take the tint, +2 stands in a crowd, +4 looks at a telephone, +8 films. A new instance attribute for the wardrobe has to be added in feed.js too.
- Test page: `r.sound = () => {}` and `crowd.audio = false`, otherwise the beat waits for a sound that never starts.

## Small gatherings: `game.rally.small`
`put({ type, at:[x, z, yaw], n, secs, shape, now, seed })` → a `Stand` { phase:'come' | 'stand' | 'pack' | 'go' | 'over', n, end(), clear(), live } or `null` (another one within 26 m, or the rally is there). `type` = a row of `GROUPS`; every field of the row can be overridden in the call, so `put({ name, look, signs, say, acts, ... , at })` without a type works as well. `yaw` = where the front looks. `shape`: row (kerb), arc (around whoever leads), circle, cluster (they talk), rail (one long row at a railing). `now:true` = everybody is there already, otherwise they come in companies for 80 s. `near(x, z, m)`, `clear()`; event `gathering` { id, phase, x, z, n, stand }.
- **What a group needs** (comment at the top of `data/groups.js`): name, look (ages, women, kippa, shirts), signs, flags, `hold`/`fly` (shares with a sign, a flag), `say`, `what`, `speech` (kinds of lines), chants, `acts` (weights of chat, chant, speak, sing, clap, meet), `cast` (figures as in figures.js, `lead:true` has the megaphone), `meet` (threads with a visitor; `me:true` = the player may say the words of x). Also: `quiet` (a silence: no chants, no keys, no jokes), `stay` (also in the rain), `sign` (petition), `candle`, `honk` (cars sound the horn).
- **What they do:** come along ways found on a half-metre map (a roadway only if there is no other way), chat, chant, listen, sing, argue with a visitor, pack up, leave in companies; who is seen at the end of the way becomes a walker of the street. A shot or a crash next to them: all run, the gathering is over. Rain for 25 s: they go. The six keys of the rally work there (`rally.join.hint` serves them), and every person offers ask, sign, flyer, argue, picture.
- **Cost:** 30 people = 40 draw calls, 56,000 triangles (low), .1 ms a frame; `AWAKE` of them live at once (2 on low), only within 140 m of the player on low; all others are a clock.
- **For `town`:** put your own rows into `GROUPS` or call `put` with a whole row, and use `SPOTS` of data/calendar.js: 14 places that were measured (room for everybody, feet on the ground, nobody on a roadway). A new place: `$S/agents/protest/js/places.js` measures it. To take over the schedule set `game.rally.cal.on = false`.

## The diary: `game.rally.cal`
One plan a day (`S.plan`, kept in the browser's storage): small gatherings by weekday and hour (`ROWS`, `COUNT`), left and right with equal weight and a balance that is made up for on the next day (a year of 364 days gives 357 to 357), special days (`SPECIAL`: strike, tent camp for some days, Ayalon blocked, feast), Saturday (`SATURDAY`): 90 of 100 have a rally, its size follows `S.news` (a random walk), 16 of 100 with rain, about half with the other side two corners away, now and then none, also because of the Home Front Command. Messages go to the phone (`NEWS`, `FROM`), the page "What's on" lists the day and marks the way. The rally is built only when the player is within 430 m, in the part of the evening that belongs to the hour, and taken down after 40 s further than 950 m away. After it everybody around Kaplan is hungry (`hungry(x, z)`, used by life/house.js). In tests (`?manual`) the diary sleeps until `cal.on = true`.
- `rally.start(2026, { phase:'march', size:.25, bare:true })` = a blockade at short notice: no stage, no masts, no programme, the clock runs at a quarter.

## Companies
`C.grp[a]` = the company, `C.sets[g]` = { n, big }. `flow.bolt` lets a company run in one direction at one pace, sometimes somebody is torn off (`flow.lost`), stops (`seek`: phones or looks round), walks back and is welcomed (`found`); events `lostmate`, `foundmate` { c, a, b, x, z }; close to the player mates.js gives them words and a hug. Kinds of lines: p_lostmate, p_found, p_found_yes.

## For `voices`
Called without a recording, only as bubbles over claps and drums: small_neighbours small_amchai small_class small_sleep small_road small_rent small_shade small_paws small_train small_dig small_league (words and beats in `CHANTS` of data/groups.js). All lines of data/dialogue/groups.js (kinds s_*, p_lostmate, p_found, p_found_yes) are new.
