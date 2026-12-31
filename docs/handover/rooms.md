# Handover: rooms (`g.rooms`), 31 Dec 2026, 08:00 UTC
How it works, tools, tests and all kinds: `docs/ROOMS.md`.

**Done**
- Real brands inside (`rooms/brand.js`, `kit_brand.js`, `data/goods_real.js`; ROOMS.md "Real names inside"): about 60 rooms of chains take floor, walls, counter, shelves, clothes of the staff, mark, goods and prices from `data/brands.js` `in` and `REAL`; about 170 single places keep the look of their trade and get their own letters, colour of apron and a card that fits their name (`NAMED`: a sushi bar sells sushi). Looked at from the door and the counter: McDonald's 1296, GDB 155645, Aroma 952, Super-Pharm 1283, AM:PM 291704, BBB 42874, Be 16506, Tiv Taam 161746, Shufersal 13305, Golda 78995, Arcaffe 697.
- Real places by recipe (`rooms/real.js`, `kit_real.js`; ROOMS.md "Real places by recipe"): GDB, Miznon, Bread Station, Roladin (Ibn Gabirol), Dabush (both), Dok, Benz Brothers, HaKosem and Hummus Abu Dhabi have floor, walls, counter, lamps and things of their recipe; every word of these ten recipes has its thing. 61 more recipe rooms take floor, wall, counter, light and the words that are known already. Looked at only as drawings (`tools/rooms/draw.mjs`), not in the browser.
- Quick food of chains: screens over the counter, steel line, lit pictures, columns one orders at (order, wait for the number, collect).
- Bars: five beers on tap with labels, pints, brewery signs, guests on the stools first, holding a beer; `rooms/noise.js`: voices, glasses, laughter and a song by the number of guests and the hour (measured at HaShoftim 147618: 17:00 = 21, 22:00 = 44, door from outside 16, 6 m away 9; unit: rms x 1000).
- Evening light: bars, wine bars, Italian and grill places go dim and warm from 16:40 to 18:25, others less (`MOOD` in `data/rooms.js`; ROOMS.md "Evening"). Looked at from the door at 21:00: Beerbazaar 314737, HaShoftim 147618, Gazzetta 249601, Calabria 63448.
- Chains inside Azrieli, Sarona and Sarona market sell the first thing of their row (`first()` in `goods_real.js`): 17 counters.
- Nobody stands on a terrace table any more: the waiter of a terrace (`life/house.js`) waited at a fixed place beside the door even when a table stood there, and the height of people came from a ray that also saw tables. Now `House.wait` looks for a free place and `phys.feet()` sees only ground, steps and platforms. Check over the whole city: `node tools/test/feet.mjs` (16 minutes; `0/3` one part, `--only=20-30` a stretch, `--at=x,z` one place).
- Friends of a guest walked in through the walls when they stood behind the house: now everybody who comes along sees the door (`guest()` in `folk.js`, `Come.check` in `hours.js`), and `route()` refuses who stands beside or behind the house.
- Shops: 984 of 1,001 real shops outside the landmarks have a room (79 more stand in landmarks); 17 have no free front, most of them around Dizengoff Center.
- Offices: about 500 lobbies, lift, floors with people at work, the guard and the ways past him, the desk upstairs (`data/desk.js`: water, wifi, a CV, the management comes out), people at desks who answer what is said to them, real tenants on the boards.
- Institutions: 65 of 89 houses in the play area (school 13, synagogue 23, scouts 1, community 3, health fund 6, post 2, counter 11, library 1, theatre 3, museum 2). The other 24 stand in houses without a free bay of at least 18 m² (counters 13 m²); there nothing changed.
- Every hour has its life: 35 kinds of happenings, the people come from the street, take part, go out together and talk about it (`data/hours.js`, `rooms/hours.js`, `data/dialogue/threads_places.js`).
- `node tools/rooms/walk.mjs` (no browser): 2,823 of 2,826 doors of real shops in and out on the map of 31 Dec, 07:43 (centre and the strip along the sea). Shut for the player: fish shop 1275073 in the Carmel market (its floor is .5 m over the lane and no step is built, the ground there is lower than `city.T` says), wine bar 1438049, gym 322263. In the game (`tools/test/scripts/shopdoors.js`): not repeated since the brands came in.
- `g.rooms.where(p)` = plain name of the place, the work and what is on just now, for whoever chooses words.
- Open door leaves thin out before the lens (`leaf()` in `mat.js`; a leaf that never moves has number 11).
- Garden walls open in front of institutions (`lanes` in `world/maker.js`, `parts()` in `world/ground.js`; two ways that cross the border of a quarter are in `data/home.js`).

- `node tools/test/feet.mjs`, before the strip along the sea came in: 0 of 10,371 people too high, 9 stood through something solid, 1 in an object.
- Happenings played from beginning to end in the game without a browser window: 12 of 34, nobody stuck. The other 22 are not played yet.

**Open**
- Recipe rooms in the browser: joints of the new surfaces (`mat.js`, layers 32 to 38), letters on the boards, marks on the counters, evening light and frame time have not been seen yet.
- Hummus Abu Dhabi is 3.2 x 2.0 m: the pet shop round the corner starts right beside its door, so only a counter fits. Roladin Dizengoff 49 has a recipe but no free bay in `fronts.json`; Cafe Habima has only a hatch. Bauhaus Center (2.1 m wide) and Rainbow (3.0 m deep) fall back to the small layout.
- Words of the other recipes that nothing answers to yet: `node tools/rooms/draw.mjs x.png key ...` lists them.
- Cofix has goods but no shop in the list of real places; Anita (Elazar David 16) is a sign in the landmark Sarona without a seller; Max Brenner is a stall of Sarona market and sells hot chocolate.
- Walkers in a narrow lane keep their distance from the middle of the way, not from the walls: at x -1107 z 428 they walk half a metre inside the back wall of a shop (`town/ways.js`, not ours).
- Prices with `~` in `goods_real.js` are the usual ones of 2026, not taken from the chain.
- Real floor plans are not known: size and door are real, where the counter stands is ours.
- Shifts as play (`shift` rows in `citylogic.js`, nothing reads them yet); a floor for the ministries; rooms of the kind "class" whose furniture changes by the hour (today the community centre clears its floor); stairs, flats, shelters.
- In front of three institutions the next house or a hoarding stands 5 m from the door (Belz, Joseph Bau, Clalit emergency, Dana): one comes from the side.
- The fence rings 28 and 74 of `city.meta.constr` stand round houses that are finished (their lobbies stay shut).
- `settle.mjs` does not know the walls of the landmarks: the low house in Sarona Market is taken out by hand (`taken()` in `plan.js`).
