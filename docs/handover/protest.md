# The Saturday evening rally on Kaplan (game/js/crowd, game/data/rally.js, slogans.js, press.js)

`game.rally.start(2023 | 2026, { phase, size })`, `game.rally.stop()`. Phases: arrive, stage, march, sit, clear, home, after, end (`rally.to(phase)`, hours in `COURSE`). 2023: against the government, 2026: against the other government; both camps have the same means.

| file | what it does |
|---|---|
| rally.js | builds and clears everything, programme (`act`: gap, line, answer, react, stop, mine), LED walls (`show`), light (`light`, `shine`, `glow`), event `rally` |
| crowd.js | tables of all people, places (`raster`, `place`), who wears and does what (`MODES`, `how`, `when`, `wears`), the figures near the camera (`skinned`), real `Person`s within reach (`promote`, `mind`) |
| far.js, atlas.js, moves.js | everybody further away as a picture; one instanced draw call; motions in `M` (rally `'r'`, street `'s'`), near variations in `VAR`; `GAIT`: how people near the camera walk while they have a way before them (state PATH), by age and belly, each clip with its own stride; `PAIR`: couples hand in hand, old couples and friends arm in arm (`C.bond(a, b)` decides, `C.pair(a, b, k)` before `flow.path`, a on the left) |
| flow.js | walking: AT, RUN, GO, PATH, OFF, ASIDE, HOLD; routes, fright |
| folk.js | circles of friends, queues at the stands, people on benches and blocks, walkers on the two free lanes, somebody who squeezes past the player |
| turns.js, data/stage.js | the programme of one evening: the host, three of nine speakers a year (`GUESTS` and the three in rally.js), the host with the song; between them `TURNS` (lost and found, front against back, other towns, thanks, a question, microphone, power cut). The last evenings are remembered in `store.get('stage')`. Speakers come up the stairs, the host stays (`turns.host`, `turns.guest`). During a mission (`tag`, `missions.run`) the five of rally.js and no turns |
| after.js | from 'home' on: volunteers with heaps of signs (whoever passes puts his sign down), from 'after' on technicians and a lorry behind the stage |
| cast.js, data/figures.js | the 24 named figures and groups of docs/PROTEST_PEOPLE.md: place on the street, things (`set`), habits (`HABIT`: base motion, clips, things in the hands), lines `t_<id>`, what the player can do with them (`act`, answers `r_<id>`); `stay` = does not march, `roam` = walks about, `spin` = ring of dancers |
| heat.js | the temperature: quarrel, push at the barriers, flare, rockets, bottle, stones, one burning patrol car (`HEAT`, `WARMTH` in rally.js of data), plain clothes, the wrong arrest; event `temperature` { k, T } |
| light.js | `SHOW`: light of stage, nearest screen and telephones; `SIDE_FS`: lamp light from the side (slope of the light map) for people, pictures and flags |
| feed.js | the live picture of whoever speaks on the LED walls (256 x 336, 12 times a second, only while a name is shown) |
| banners.js | flags and signs, one sheet of 64 cells (0-7 flags, 8.. signs) |
| small.js, data/groups.js, data/dialogue/groups.js | small gatherings anywhere in the city: 20 groups with looks, signs, flags, named figures, lines, visitors (see below) |
| calendar.js, data/calendar.js | the diary: what is on today, the rally that begins by itself on Saturday evening, blockade, strike, tent camp, feast (see below) |
| setup.js, data/setup.js | Saturday afternoon: the site from half past two on (see "The afternoon"). `rally.setup.begin(row of the diary)`, `clear()`, `hand(era)` = the evening takes over what stands |
| mates.js | friends who were torn apart by a fright: calls, telephone, reunion |
| march.js | a small gathering that walks through the streets to another place behind a long banner (see below) |
| jam.js | queues at the streets around a closed Kaplan: the cars are let through in small portions (`link.halt`) |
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
- **Marches:** `put({ ..., march:{ to:[x, z, yaw], after:75, shape } })`: after so many seconds they line up four abreast in the lane of the cars (`streets(graph, a, b)` finds the way), whoever leads in the middle of the first row, which holds the banner with the first slogan of the group; every person has a place in the column (`off` = metres behind the first row) and walks a little faster or slower to keep it (1.05 m/s). Cars wait behind the last row (`block`, asked by people.js for cars.js) and sound the horn. A patrol car with blue light drives 13 m ahead (`drive`: one of the cars of the street with way and pace given, `c.escort` ignores red lights); it joins them while nobody looks and drives on at the end. The small map moves along every 24 m (`People.recentre`). 36 m before the end everybody gets a place there, then the gathering goes on as usual for `secs`. Fright or rain on the way: they leave from where they are. Nobody near: only the metre goes on (`Stand.M.s`). The player can walk with them (deed `walk`).
- **Cost:** 30 people = 40 draw calls, 56,000 triangles (low), .1 ms a frame; `AWAKE` of them live at once (2 on low), only within 140 m of the player on low; all others are a clock.
- **For `town`:** put your own rows into `GROUPS` or call `put` with a whole row, and use `SPOTS` of data/calendar.js: 14 places that were measured (room for everybody, feet on the ground, nobody on a roadway). A new place: `$S/agents/protest/js/places.js` measures it. To take over the schedule set `game.rally.cal.on = false`.

## The diary: `game.rally.cal`
One plan a day (`S.plan`, kept in the browser's storage): small gatherings by weekday and hour (`ROWS`, `COUNT`), left and right with equal weight and a balance that is made up for on the next day (a year of 364 days gives 357 to 357), special days (`SPECIAL`: strike, tent camp for some days, Ayalon blocked, feast, a march from Habima to Kaplan: `MARCHES`), Saturday (`SATURDAY`): a rally every week, strictly in turn, the first one the right (2026), the next one the left (2023); its size follows `S.news` (a random walk), 16 of 100 with rain, about half with the other side two corners away. Nothing points to a rally: no mark on the map, no way on the road, no button (owner, 31 December 2026); while the player is there (`rally.around`) the way to the next mission is not painted either. Messages go to the phone (`NEWS`, `FROM`), the page "What's on" lists the day and marks the way; with the car radio on, news of the city come as a flash there (rustle, name of the station, subtitle; not spoken yet). The rally is built only when the player is within 430 m, in the part of the evening that belongs to the hour, and taken down after 40 s further than 950 m away. After it everybody around Kaplan is hungry (`hungry(x, z)`, used by life/house.js). In tests (`?manual`) the diary sleeps until `cal.on = true`.
- `rally.start(2026, { phase:'march', size:.25, bare:true })` = a blockade at short notice: no stage, no masts, no programme, the clock runs at a quarter.

## Companies
`C.grp[a]` = the company, `C.sets[g]` = { n, big }. `flow.bolt` lets a company run in one direction at one pace, sometimes somebody is torn off (`flow.lost`), stops (`seek`: phones or looks round), walks back and is welcomed (`found`); events `lostmate`, `foundmate` { c, a, b, x, z }; close to the player mates.js gives them words and a hug. Kinds of lines: p_lostmate, p_found, p_found_yes.

## The edges and the end of the evening
- Side streets: `WAYS` L, M (Leonardo da Vinci south, north), Q, P (the street at x -245); `course.mill` lets companies come late, go for air and come back there while the player is within 130 m. T = the railway station (whoever comes by train walks the whole way and has his place near the stage, `course.train`); `STALLS` = a seller of flags on that way; `CORNERS` = circles of friends outside the barriers, `CABINS` = toilets with a queue, `COACH` = the coach in Leonardo da Vinci street that a part of the people board on the way home (`course.bus`).
- `rally.topic`: every fifth sentence has nothing to do with the rally (`LIFE`); `folk.about` = who has a subject of his own (p_corner, p_toilet); p_bus next to the coach, p_signs at the heaps, p_dark while `rally.dead` (power cut, `power()` of missions/kit.js).
- Where few people are left, `crowd.top` lets `promote` make people up to 11 m away to persons, so that somebody can still be heard; members of a company talk to each other there (`talk.chat`).
- `rally.over()` waits (`course.wait`) as long as the player is in the street, at the latest until half past three.

### The afternoon (`rally.setup`, hours in `SITE.at`, scale k: 0 = 14:30, 1 = 18:00)
- Kaplan is closed at 14:30. The site exists only while the player is within 430 m; whoever comes at five finds what is there at five. Every beam has its hour: `Pieces` splits a finished mesh into connected parts and draws them in the order of their hours, so the stage at the end is exactly the stage of the evening.
- Lorry, flight cases that get fewer, floor (from 14:36), frame, cloth and roof, masts one after the other down to Ibn Gabirol, walls with colour bars, sound check at 17:18, sign of the evening, from 17:18 barriers and stands (`edge.build(…, slow)`: one after the other where nobody looks), two officers.
- Crew of up to twelve: carriers, fitters, riggers who move from mast to mast, a foreman, a sound engineer. Hurt somebody and another one comes after 40 s. Nobody pushes a floor through the player's feet: the crew waits and says so.
- At 18:00 `rally.start(era, { phase:'arrive', soft:true })` runs without a loading picture: nobody appears in sight, people come round the stage from Begin and along both sides of the street. 6 of 100 are there at 18:06, a third at 18:30, 7 of 10 at 19:00, everybody shortly before eight.
- Test: `node tools/test/saturday.mjs -v` (half a minute, without graphics).

### What one can see on a Saturday evening (2026; the clock of the game, one hour lasts about 1 to 6 minutes of play, see `COURSE`)
- 14:30 the street is closed: the cars on Kaplan are let out, queues grow at the streets around (jam.js), the radio has said so; the stage goes up.
- 18:00 the street fills from Habima, from both ends of Leonardo da Vinci street and from the railway station (way T, from HaShalom over the plaza of the towers); the host greets (19 lines, random start), the drums begin, sellers of flags and corn, circles of friends outside the barriers, queue at the toilets.
- 20:00 the programme: host, three of nine speakers, two or three things in between (somebody lost, front against back, a power cut with telephones, other towns), at the end the song. People come late, go for air and come back.
- 21:00 to 22:20 the march to the junction and down to the Ayalon, sitting on the road, drivers, fires of boards, police orders, mounted police, water cannon (heat by year).
- 22:30 the road is cleared; 23:05 the way home: heaps of signs with volunteers, the coach in Leonardo da Vinci street, companies who still talk, hoarse voices; 23:30 technicians carry the loudspeakers to a lorry. The stage stays until the player has left the street, at the latest until 3:30.

## For `voices`
**Ten lines that most deserve a real recording** (loudspeaker, outdoors, almost shouted; until then they are subtitles with the real crowd's answer). No political names in them. Id, speaker, characters:
1. `2026_0_0` host Itzik (m, about 45), 43
2. `2026_2_0` Major (res.) Elad Mazuz (m, about 35), 58
3. `2026_3_1` Shira, teacher from Netivot (f, about 40), 44
4. `2026_4_1` host Itzik, 40
5. `2023_0_1` host Liat (f, about 40), 55
6. `2023_1_1` Prof. Nurit Berger (f, about 65), 73
7. `2023_3_0` Tamar, student (f, 22), 76
8. `2023_4_1` host Liat, 44
9. `march2` the call to march, by both hosts, 60 each
10. `calm_stop_0` the music stops because somebody is hurt, by both hosts, 55 each (no jokes in the voice)
Together about 660 characters. The ids `march0..2`, `calm_stop_0..2`, `calm_go_0..1`, `warm0..18` are the same in both years: a recording has to say which host it is (`q.sex` = m in 2026, f in 2023).
Called without a recording, only as bubbles over claps and drums: small_neighbours small_amchai small_class small_sleep small_road small_rent small_shade small_paws small_train small_dig small_league (words and beats in `CHANTS` of data/groups.js). All lines of data/dialogue/groups.js (kinds s_*, p_lostmate, p_found, p_found_yes) are new. The news flashes on the car radio are the texts of `NEWS` (data/calendar.js) with the sender `city` or `road`: a newsreader's voice would fit there.
New on 30 Dec: 198 lines in data/dialogue/protest.js (p_*, new kinds p_bus, p_signs, p_corner, p_toilet, p_dark) and all of data/stage.js; the speech of the stage is asked for by `<year>_<id of the speaker>_<number>` (ids 0-4 in rally.js, g0-g5 in stage.js) and `turn_<kind><variant>_<number>`.
