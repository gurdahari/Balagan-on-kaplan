# Handover: rooms (`g.rooms`), 30 Dec 2026, 18:15 UTC
How it works, tools, tests and all kinds: `docs/ROOMS.md`.

**Done**
- Shops: 984 of 1,001 real shops outside the landmarks have a room (79 more stand in landmarks); 17 have no free front, most of them around Dizengoff Center.
- Offices: about 500 lobbies, lift, floors with people at work, the guard and the ways past him, real tenants on the boards.
- Institutions: 65 of 89 houses in the play area (school 13, synagogue 23, scouts 1, community 3, health fund 6, post 2, counter 11, library 1, theatre 3, museum 2). The other 24 stand in houses without a free bay of at least 18 m² (counters 13 m²); there nothing changed.
- `node tools/rooms/walk.mjs` (no browser): 1,049 of 1,049 doors in and out.
- `g.rooms.where(p)` = plain name of the place and the work for whoever chooses words.
- Leaves of street trees no longer hang into a room (`uRoom` in `plants.js`).

**Open**: shifts as play; the reception desk upstairs has no talk of its own yet; a floor for the ministries; rooms of the kind "class" whose furniture changes by the hour; stairs, flats, shelters. The fence rings 28 and 74 of `city.meta.constr` stand round houses that are finished (their lobbies stay shut).
