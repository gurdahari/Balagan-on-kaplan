# Handover: rooms (`g.rooms`), 30 Dec 2026, 23:00 UTC
How it works, tools, tests and all kinds: `docs/ROOMS.md`.

**Done**
- Shops: 984 of 1,001 real shops outside the landmarks have a room (79 more stand in landmarks); 17 have no free front, most of them around Dizengoff Center.
- Offices: about 500 lobbies, lift, floors with people at work, the guard and the ways past him, the desk upstairs (`data/desk.js`: water, wifi, a CV, the management comes out), people at desks who answer what is said to them, real tenants on the boards.
- Institutions: 65 of 89 houses in the play area (school 13, synagogue 23, scouts 1, community 3, health fund 6, post 2, counter 11, library 1, theatre 3, museum 2). The other 24 stand in houses without a free bay of at least 18 m² (counters 13 m²); there nothing changed.
- Every hour has its life: 35 kinds of happenings, the people come from the street, take part, go out together and talk about it (`data/hours.js`, `rooms/hours.js`, `data/dialogue/threads_places.js`).
- `node tools/rooms/walk.mjs` (no browser): 1,049 of 1,049 doors in and out. In the game (`tools/test/scripts/shopdoors.js`): see the last commit that names the number.
- `g.rooms.where(p)` = plain name of the place, the work and what is on just now, for whoever chooses words.
- Open door leaves thin out before the lens (`leaf()` in `mat.js`; a leaf that never moves has number 11).
- Garden walls open in front of institutions (`lanes` in `world/maker.js`, `parts()` in `world/ground.js`; two ways that cross the border of a quarter are in `data/home.js`).

**Open**
- Shifts as play (`shift` rows in `citylogic.js`, nothing reads them yet); a floor for the ministries; rooms of the kind "class" whose furniture changes by the hour (today the community centre clears its floor); stairs, flats, shelters.
- In front of three institutions the next house or a hoarding stands 5 m from the door (Belz, Joseph Bau, Clalit emergency, Dana): one comes from the side.
- The fence rings 28 and 74 of `city.meta.constr` stand round houses that are finished (their lobbies stay shut).
- `settle.mjs` does not know the walls of the landmarks: the low house in Sarona Market is taken out by hand (`taken()` in `plan.js`).
