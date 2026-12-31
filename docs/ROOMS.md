# Rooms behind the shop fronts (`g.rooms`)

Whoever sees a door goes through it: every shop front of the built area leads into a room of its own, without a black screen. A room is made from data and a seed when the player comes near and thrown away behind him. In the street nothing of it is loaded.

**Numbers (30 Dec 2026)**: 1,001 real shops outside the landmarks, 984 of them have a room behind their door, the others have no free front (most of them around Dizengoff Center, whose shops are entered from inside); 65 institutions; with the invented shops about 3,450 rooms of 64 kinds, and 500 lobbies of office houses. Fronts without a room are shutters or answer with a sentence (`MUTE`).

## How it works
| file | does |
|---|---|
| `game/js/world/rooms/plan.js` | where a room lies: a rectangle behind the front, inside the outline of the house, beside the rooms of the other fronts. Only numbers. `FRONT` = doors, panes and bars of the three fronts of the kit, `out()`/`into()` = room space to world and back |
| `lanes.js` | things of the street that stand in front of a door are moved aside before props and plants are built |
| `make.js` | `Make`: tools for a layout (`on`, `at`, `put`, `hit`, `spot`, `lamp`, `text`), shell, front from inside, `flaws()`; `Ways` = short ways on a 25 cm grid |
| `kinds*.js`, `tiny.js` | one generator per kind of shop. `tiny` = counter from side to side, for holes in the wall |
| `kit*.js`, `shape.js`, `mat.js`, `lay.js` | pieces of furniture and goods, geometry with baked light, materials, common parts of the layouts |
| `folk.js` | keeper, cook and customers, what they do and say |
| `act.js` | what the player does; offers go through `inside.js` (E) and `g.life.first` (wheel) |
| `index.js` | `Rooms`: which rooms exist, builds them in slices of a few ms, opens the wall, light, sound, opening hours |
| `game/data/rooms.js` | sizes, hours, Shabbat, goods with prices, deeds (`DO`), sentences |

Room space: x to the right seen from the street, y up from the floor, wall of the house at z = 0, room at z < 0.

**The hole in the wall.** The front of the facade kit stays; `facades.mask` hides only what the kit painted behind it (room and door leaf), `buildings.gate(G, true)` opens the collider. The room brings its own floor, walls, door leaves and colliders. Seen from the street one looks into the real room.

**Every shop stands at the level of its own pavement** (`buildings.js`, `level()`): on a slope the front is raised or lowered with its shop, a doorstep (`stoop`) lies in front of the door, a front on a bent wall stands on the chord.

**A layout is tried, not hoped for.** `Make.flaws()` walks through the finished room: is every place in reach, does the way of the customers cross the keeper's, does anything stand in a door or in a wall, can the player (0.6 m wide, 1.8 m tall) get to the till? If not, the same shop gets another seed, after three attempts `tiny`.

**Which bay belongs to which business** is decided once by `node tools/rooms/settle.mjs` and stored in `game/assets/city/fronts.json`: real businesses get a bay with a usable room as near as possible to their real position (788 stay, 191 move, on average 28 m), no door leads against a garden wall, a fence or the next house. Run it again after a change of `places.json`, of the houses or of the rules in `plan.js` (30 s).

## Houses where people work (lobby, lift, floors)
- **Lobby** (`kinds_desk.js`): every office house whose glass door is a `door_office` front (about 520). Sliding doors, guard at a desk, turnstiles, board with the firms, letter boxes, lift; small houses have the lift without a guard. A tower that stands behind the fence of a building site in the city data has none (`Plan.fenced`).
- **Who sits where**: `firms.js`, `work(B)` = `{ type, guard, top, floors:[{ n, kind, firm, board }] }`. Invented firms come from `data/citylogic.js`; the real tenants of 36 towers (`data/tenants.js`) stand with their real name only on the board and in the list of the lift (`board`), on the floor itself one reads what they do (`firm`), all people and everything that happens is invented. Law firms carry surnames of real people: they always get an invented name.
- **The way in** (`lift.js`, texts in `data/desk.js`, `GATE`): talk to the guard (appointment, delivery, "I work here", toilet, a coffee for ₪17), with his card the wing opens for ten minutes; slip in behind somebody; jump over the turnstile. Whoever is caught is led out by the arm, nobody gets hurt.
- **Lift**: the cabin in the lobby and the cabin on the floor are the same piece. The doors close, meanwhile the floor is built (2-3 plans per tower, 60 ms of work spread over the ride), player, camera and the people in the cabin are moved into the same place of the other cabin, the doors open. No black screen. `Lifts.go(R, n)`, `g.emit('floor', R, n)`. Upstairs the house around the floor is not drawn (`buildings.hollow`), so one sees the town through the windows.
- **Floors** (`kinds_floor.js`): plans `open`, `cubes`, `rooms`, `studio` with six looks; what a kind of work gets is one row in `FLOOR` of `data/desk.js`. People sit at their desks by the hours of `WORK` (lunch, late shift, Friday, Shabbat), go for coffee, to the printer, to the board, meet, take the lift. Things to do: coffee, wash a mug, steal the yoghurt, pull a cable in the server room, sit in the boss's chair, fire alarm, join a meeting, ping-pong ...
- **Light**: `Rooms.sight` sets the eye for all rooms (`EYE` in `index.js`): the same at noon and at night, a white table top is about 215 to 225, and `soft()` in `mat.js` keeps the place right under a lamp below white.
- **Evening** (`MOOD` in `data/rooms.js`: how much by kind, 1 = a bar; chains keep their own light): `Rooms.hour` sets `R.dusk` (all of it from 18:30 on, two fifths by day), `uMo` in `mat.js` takes the light of the lamps down round the average of the room (`level()` in `shape.js`), so the room goes to less than half and the shelf of the bar or a table under a lamp stays; the ceiling is dark, the light warmer, people as dim as the room (`glim` -> `uRoomK`), and the eye does not make it bright again (`hush` in `sight`). `m.halo(x, y, z, size, colour, strength)` puts a soft glow round a bulb or a neon sign: points, one draw call for a room.
- **Speaking**: `Folk.say(p, lines, gap, how)` goes through `life/present.js`: to the player only when he is near, faced and still there; `how` = `'self'` to the room, `'loud'` across the shop, `'must'` for a price or an answer.

## Institutions (synagogue, scouts, school, community centre, health fund, post, ministry counter, library, theatre, museum)
- **Which**: `data/institutions.js` (list of `today`). `rooms/inst.js` turns them into fronts like those of shops: kinds in `READY` get a door. `q.full` = the house belongs to them: its invented shops go, the long wall at the gate becomes a street front and the room may be wider than its bays (`plan.js`, `wide`; the bay of a real shop in the same house stays his). In a shared house the institution takes the place of an invented shop; real shops choose first (`settle.mjs`). Nothing smaller than 18 m² (counters 13 m²): then the house stays as it was.
- **Rooms**: `kinds_town.js` (one generator per kind, varied by seed), pieces in `kit_town.js`, words and hours in `data/town.js`: `OPEN` (weekday, Friday, Shabbat), `FULL` (how full at which hour: prayer times, evening classes, morning at the clinic), `WHO` (which figures come), `TOWN_SAY` (`hi idle bye` = the person in charge, `folk` = visitors), `TOWN_DO` (deeds).
- **Synagogue**: ark towards Jerusalem as far as the walls allow, platform, benches, women's side behind a lattice, books, collection box, table for the kiddush, board with the real prayer times of the house; men have their head covered (`Home.cover`). Nobody is a target in here.
- **School**: guard with a book at the door, corridor, staff room, one classroom in the evening: grown-ups only, evening classes and the polling station. **Scouts**: grown-up leaders and alumni.
- `tools/rooms/settle.mjs --kinds=library --out=FILE` tries a kind without changing the game.

## Every hour has its life (`g.rooms.hours`)
Rows in `data/hours.js`, people moved by `rooms/hours.js`. `HOURS[kind] = [days, from, to, 'event|event2', [least, most], share]`: one more row = one more evening in the city. `EVENTS[key]` = name, where they are (`at`: `seat mat any ring rows pairs hall`), motions, who leads, what is said in the room, which conversation (`dialogue/threads_places.js`, ids `pl_...`, `only:1`) follows in front of the door, what the player can join. 35 happenings: prayers, page of Talmud, evening classes, parents' evening, scouts' leaders, choir, salsa, folk dancing, rehearsal and play, guided tour, openings, quiz ...
- **Synagogues** pray at their real times (`h` in `data/institutions.js`, winter times, "on time" = 16:18), all others by the rows. `today(kind, id, day, record, area)` and `current(list, hour)` need no browser.
- **The way of the people**: half an hour (30 s) before the beginning companies and single walkers near the house, or new ones round a corner the player does not see, take the door as their goal (`Come`, shaped like a `Visit`), go in and to their places. At the end they leave in twos and threes (`By`), stand beside the door and talk about what they did there. Where no room is built (the player is more than 17 m away) they go in and come out all the same. After the foyer they go through the doors of the hall and come out when the play is over.
- Ordinary guests who leave a health fund, a post office, a ministry, a museum together talk about it, too (`AFTER`). Whole companies walk into shops as guests.
- `g.rooms.hours.of(R)` = what is on in a room (`.D.he`, `.D.en`), also `g.rooms.where(p).on`. A closed door says when it opens again; at closing time the keeper says so and the staff walks home.
- In front of institutions garden walls open on the way to the door (`lanes` in `maker.js`, `parts()` in `ground.js`).
- `node tools/rooms/hours.mjs [places] [-v]`: the week of every house, conflicts, a place for everybody.

## Where somebody is
`g.rooms.where(p)` (person or player, nothing = player): `null` in the street, else `{ kind, work, he, en, name, n, on }` (`on` = the row of `EVENTS` that is on just now, or null): `kind` = `'cafe'`, `'synagogue'`, `'lobby'`, `'floor'` ...; on a floor `work` = kind of work of `citylogic.js` (`'office_tech'`, `'law'` ...), else the same as `kind`; `he, en` = plain name of the place or the work; `name` = the sign; `n` = floor. Who works there has `p.job`. Plain names: `PLACE` in `data/rooms.js`.

## For the other parts
- `g.rooms.list` rooms that exist now, `g.rooms.at` the one the player is in, `room.unit`, `.kind`, `.keeper`, `.tables`, `.bar`, `.door`, `.till`, `.kitchen`, `.panes`; `room.walk(from, to)` = way in world points, from / to = `[x, z]`, a table, `'door' 'till' 'bar' 'kitchen' 'wc'`.
- `g.on('room', (room, what))` with what = `up` built, `down` taken away, `in` / `out` the player.
- `g.rooms.guests = room => ({ ... })` decides who sits there; tables are like those of `dining.js` (`own` = in use by somebody else).
- `g.life.first` gets the deeds of the nearest place in the room for the wheel.

## Real names inside (`rooms/brand.js`, `kit_brand.js`, `data/goods_real.js`)
- `room.br` = what `look(unit)` of `world/signs.js` knows about the shop. Two sorts: a **chain** (`data/brands.js`, has `in` = floor, wall, counter, shelf, uniform, accent) and a **single place** (its own logo from a street sheet, only the sign; `br.one`). `chain(m)` tells which.
- A chain takes everything from its row: floor and walls (`walls`), counter (`bench`: wood, steel when the colour is a grey, else paint), shelves (`shelves`), heads of the shelves and lamps (`strong`), clothes of the staff (`clothes`). A single place keeps the look of its trade and gets its own letters over the counter, its own colour on aprons, lamps and boards.
- A chain inside a landmark (Azrieli, Sarona, Sarona market) has no room of ours, but its seller sells the first thing of the chain's row (`first()` in `goods_real.js`, used by `world/inside.js`).
- The mark: `mark(m, x, y, w, h)` in the kind of light of the front (box, neon, lit letters, paint); `crest` over a counter, `finish` on the back wall when nothing else in the room shows it (`m.crests`).
- Quick food of chains (`QUICK` in `lay.js`): `K.screens` over the counter (lists and pictures from `GOODS[brand]`), `K.passline` = steel line with griddle, fryers, drinks and a warm shelf, `K.promo` lit pictures on the wall, `K.kiosk` = column one orders at (`COLUMN`: which chains have it; spot `kiosk`, order, wait for the number, collect at the counter: `act.js`). Food is drawn by `DRAW` / `WHICH` in `kit_brand.js`; a new thing on a card that should have a picture needs a word in `WHICH`.
- Goods and prices: `REAL` by brand, `SHELF` by kind of shelf; `~` = usual price, no source of the chain. Everything goes back to invented names with `BRANDS.real = false`.
- Bars: `TAP` in `kit_eat.js` = beers with label and colour, `barside(..., { taps:[...], pints:true })`, `K.beersign`. `rooms/noise.js` = what a full place sounds like: number of guests and the hour (`life(room)`), a song in bars (files of the radio), muffled in front of the door.

## Real places by recipe (`rooms/real.js`, `rooms/kit_real.js`)
- A business with a recipe (`e.u.pl` = its key in `data/places/*.js`) builds its room from the recipe's `in: { floor, wall, counter, light, what:[...] }`: `m.in` = these settings (`inside(e)`), null for everybody else. It goes before the brand: `chain(m)` is null then, only mark, goods and prices of the brand stay. Off with `PLACES.real = false`.
- Tables to extend in `real.js`: `COL` colours by word, `FLOOR`, `COUNTER`, `LIGHT` (colour of the lamps, share of light from everywhere, how far it goes down in the evening), `WORDS` = `[/words/, (I, phrase, colour) => ...]` (every line that fits a phrase is used), `ON` = things on a counter, `PUT` = what lies in the glass case, `STAND` = things on the floor that look for a place along the walls, `walls()` = things on a wall. The thing itself is built once in `kit_real.js` and every place may use it.
- What the recipe does not name is not added: no pictures, lamps over tables, strings of lights. Tables and benches come from the kind of the shop and the size of the room.
- Two recipes may have the same key in two files (two branches): the later one becomes `key2` (`index.js`).
- `node tools/rooms/draw.mjs out.png [-cols 3] [-back] [-dark] [-size 640x400] gdb miznon@x,y,z,yaw,tilt ...` draws rooms without a browser (same geometry and baked light, letters are bars) and names the words that nothing answers to ("no thing for"). Three seconds a room.
- A front with only a hatch (Cafe Habima) has no room; what one sees through it is painted by `inside()` in `world/places.js`, which knows urns, a steel espresso machine and juice in the glass case.

## A new kind of shop
1. `game/data/shops.js`: the kind with the fronts it may have. `game/data/rooms.js`: `SIZE`, `HOURS`, `GOODS` (name, price, group of the picture), sentences in `SAY`.
2. A generator in `kinds_*.js`: `KIND.x = function *(m) { const s = dress(m, [...]), ...; yield; ... }`. First back door and till (`yard`, `till`), then the pieces with `m.put(() => ...)`, which takes a piece back when it stands in something or closes a way. Needed: the spots `keep` and `till`, and at least one place with something to do (`m.spot('do', x, z, yaw, { do:'haircut' })`).
3. `node tools/rooms/settle.mjs`, then `node tools/rooms/walk.mjs 0/3 -v` (and 1/3, 2/3).

## Tests
- `node tools/rooms/walk.mjs [0/3] [-all] [-v] [-k] [id ...]` without a browser: a body like the player's walks from the pavement through every door, five steps towards the counter and out again, among the real walls, trees, posts and tables. All 976 in three minutes.
- `node tools/test/feet.mjs [0/3] [--at=x,z] [--hours=13,20.5] [-v]` goes to a door every 60 m of the whole city without a browser and counts people whose feet are more than 0.25 m above (or under) what one can walk on, and people who stand still in a table, a bench or a counter. Must end with three zeros.
- `tools/test/scripts/shopdoors.js` the same with the real player in the running game, one quarter of the city after the other (head of the file tells how); also with `tools/test/nogl.mjs`, without a browser.

## Kinds
real = businesses with a room / all of them outside the landmarks, others = invented shops, size = triangles on average. Common to all: keeper with sentences, buy, haggle, talk, steal (somebody shouts and runs), back door to the yard to shake off the police, toilet where there are seats.

| kind | real | others | size | what one can do there |
|---|---|---|---|---|
| cafe | 115/116 | 193 | 13 k | toilet, sit |
| rest | 93/94 | 171 | 5 k | toilet, sit |
| clothes | 87/90 | 83 | 10 k | shelves: clothes, try on, mirror |
| bar | 77/77 | 104 | 12 k | sit, play the guitar, toilet |
| bakery | 45/45 | 77 | 13 k | toilet, sit |
| electro | 38/40 | 88 | 10 k | shelves: electro, play a game |
| asian | 35/35 | 58 | 8 k | toilet, sit |
| gym | 30/31 | 51 | 5 k | weights, treadmill, punching bag, toilet, mat |
| street | 30/30 | 161 | 7 k | toilet, sit |
| jewels | 22/22 | 23 | 28 k | shelves: jewels, mirror |
| market | 20/21 | 105 | 30 k | shelves: sweet, snack, dry, cold, clean, greens |
| sweet | 21/21 | 42 | 13 k | toilet, sit |
| burger | 21/21 | 0 | 6 k | sit, toilet |
| pizza | 20/20 | 67 | 7 k | toilet, sit |
| bikes | 20/20 | 40 | 14 k | shelves: bikes, spin a wheel |
| shoes | 17/19 | 62 | 22 k | shelves: shoes, mirror, try shoes |
| juice | 19/19 | 49 | 13 k | toilet, sit |
| print | 17/19 | 37 | 6 k | shelves: print, play a game, copy your hand |
| home | 16/16 | 87 | 14 k | shelves: home, sofa, lie on the bed, mirror, sit |
| gallery | 15/16 | 21 | 2 k | look at art, sit |
| flowers | 14/15 | 50 | 24 k | shelves: flowers, smell |
| books | 15/15 | 19 | 12 k | shelves: books, sofa, read a page |
| bank | 15/15 | 0 | 4 k | cash machine, take a number, ask for a loan, wait |
| hummus | 14/14 | 47 | 5 k | toilet, sit |
| wine | 14/14 | 30 | 12 k | sit, toilet |
| italian | 12/13 | 0 | 4 k | toilet, sit |
| grill | 12/12 | 0 | 8 k | toilet, sit |
| gelato | 11/11 | 64 | 10 k | toilet, sit |
| pets | 11/11 | 39 | 14 k | shelves: pets, watch the fish |
| sport | 11/11 | 0 | 15 k | shelves: shoes, sport, try on, mirror, weights |
| pharm | 9/9 | 28 | 24 k | shelves: pharm, scale |
| optic | 8/9 | 24 | 22 k | shelves: optic, mirror, eye chart |
| wineshop | 9/9 | 0 | 44 k | shelves: spirit, cold, taste |
| music | 7/7 | 31 | 4 k | shelves: music, play the guitar, play the piano |
| deli | 7/7 | 24 | 18 k | shelves: dry, cold, bread |
| toys | 7/7 | 14 | 27 k | shelves: toys |
| health | 7/7 | 0 | 25 k | shelves: health, cold |
| kiosk | 6/6 | 56 | 8 k | shelves: snack, cold, coffee, scratch card |
| shawarma | 6/6 | 39 | 5 k | toilet, sit |
| bags | 5/6 | 0 | 9 k | shelves: bags, mirror |
| falafel | 5/5 | 64 | 5 k | toilet, sit |
| greens | 5/5 | 39 | 20 k | shelves: greens, dry |
| butcher | 5/5 | 28 | 15 k | shelves: dry, cold |
| fish | 2/2 | 0 | 17 k | shelves: dry, cold, watch the fish |
| cosmetics | 1/1 | 0 | 30 k | shelves: cosmetics, smell |
| hair | 0/0 | 122 | 8 k | haircut, wait |
| estate | 0/0 | 53 | 7 k | look at flats, coffee |
| nuts | 0/0 | 49 | 12 k | shelves: nuts, snack, cold |
| laundry | 0/0 | 48 | 6 k | wash, wait |
| tailor | 0/0 | 43 | 24 k | shelves: tailor, try on, mirror |
| clinic | 0/0 | 26 | 3 k | wait, take a number, eye chart, scale, massage chair |
| locks | 0/0 | 23 | 15 k | shelves: locks, copy a key |
| office | 0/0 | 16 | 6 k | say hello, coffee |
