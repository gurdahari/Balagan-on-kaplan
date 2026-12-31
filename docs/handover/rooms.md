# Handover: rooms (`g.rooms`), 31 Dec 2026, 03:30 UTC
How it works, tools, tests and all kinds: `docs/ROOMS.md`.

**Done**
- Real brands inside (`rooms/brand.js`, `kit_brand.js`, `data/goods_real.js`; ROOMS.md "Real names inside"): about 60 rooms of chains take floor, walls, counter, shelves, clothes of the staff, mark, goods and prices from `data/brands.js` `in` and `REAL`; about 170 single places keep the look of their trade and get their own letters, colour of apron and a card that fits their name (`NAMED`: a sushi bar sells sushi). Looked at from the door and the counter: McDonald's 1296, GDB 155645, Aroma 952, Super-Pharm 1283, AM:PM 291704, BBB 42874, Be 16506, Tiv Taam 161746, Shufersal 13305, Golda 78995, Arcaffe 697.
- Quick food of chains: screens over the counter, steel line, lit pictures, columns one orders at (order, wait for the number, collect).
- Bars: five beers on tap with labels, pints, brewery signs, guests on the stools first, holding a beer; `rooms/noise.js`: voices, glasses, laughter and a song by the number of guests and the hour (measured at HaShoftim 147618: 17:00 = 21, 22:00 = 44, door from outside 16, 6 m away 9; unit: rms x 1000).
- Nobody stands on a terrace table any more: the waiter of a terrace (`life/house.js`) waited at a fixed place beside the door even when a table stood there, and the height of people came from a ray that also saw tables. Now `House.wait` looks for a free place and `phys.feet()` sees only ground, steps and platforms. Check: `node tools/test/feet.mjs 0/3` (1/3, 2/3).
- Shops: 984 of 1,001 real shops outside the landmarks have a room (79 more stand in landmarks); 17 have no free front, most of them around Dizengoff Center.
- Offices: about 500 lobbies, lift, floors with people at work, the guard and the ways past him, the desk upstairs (`data/desk.js`: water, wifi, a CV, the management comes out), people at desks who answer what is said to them, real tenants on the boards.
- Institutions: 65 of 89 houses in the play area (school 13, synagogue 23, scouts 1, community 3, health fund 6, post 2, counter 11, library 1, theatre 3, museum 2). The other 24 stand in houses without a free bay of at least 18 m² (counters 13 m²); there nothing changed.
- Every hour has its life: 35 kinds of happenings, the people come from the street, take part, go out together and talk about it (`data/hours.js`, `rooms/hours.js`, `data/dialogue/threads_places.js`).
- `node tools/rooms/walk.mjs` (no browser): 1,049 of 1,049 doors in and out. In the game (`tools/test/scripts/shopdoors.js`): see the last commit that names the number.
- `g.rooms.where(p)` = plain name of the place, the work and what is on just now, for whoever chooses words.
- Open door leaves thin out before the lens (`leaf()` in `mat.js`; a leaf that never moves has number 11).
- Garden walls open in front of institutions (`lanes` in `world/maker.js`, `parts()` in `world/ground.js`; two ways that cross the border of a quarter are in `data/home.js`).

**Open**
- Cofix has goods but no shop in the list of real places; Anita (Elazar David 16) and Max Brenner (Kalman Magen 3) stand inside the landmark Sarona, where no room of ours exists.
- Prices with `~` in `goods_real.js` are the usual ones of 2026, not taken from the chain.
- Real floor plans are not known: size and door are real, where the counter stands is ours.
- Shifts as play (`shift` rows in `citylogic.js`, nothing reads them yet); a floor for the ministries; rooms of the kind "class" whose furniture changes by the hour (today the community centre clears its floor); stairs, flats, shelters.
- In front of three institutions the next house or a hoarding stands 5 m from the door (Belz, Joseph Bau, Clalit emergency, Dana): one comes from the side.
- The fence rings 28 and 74 of `city.meta.constr` stand round houses that are finished (their lobbies stay shut).
- `settle.mjs` does not know the walls of the landmarks: the low house in Sarona Market is taken out by hand (`taken()` in `plan.js`).
