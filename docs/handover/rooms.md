# Handover: rooms (`g.rooms`), 30 Dec 2026, 17:20 UTC
How it works, tools, tests and all kinds: `docs/ROOMS.md`.

**Done**: rooms behind all real shop fronts that have a place for one (969 of 1,089; 79 more stand in landmarks), about 500 lobbies of office houses, lift, floors with people at work, the guard and the ways past him, real tenants on the boards. Light in rooms the same at every hour. Visitors of the small landmark houses (Sarona winery) find their way out again.

**Being built**: institutions (`rooms/inst.js`, `kinds_town.js`, `kit_town.js`, `data/town.js`): synagogue, scouts, school, community centre, health fund, post, library, theatre, museum, office with a counter. A kind gets doors when it stands in `READY` of `inst.js`; then run `node tools/rooms/settle.mjs`. `--kinds=... --out=FILE` tries it without changing the game.

**Open**: the door run in the browser for the new shop list (`tools/test/scripts/shopdoors.js`); shifts as play; reception desk upstairs has no talk of its own yet; the fence rings 28 and 74 of `city.meta.constr` stand round houses that are finished (their lobbies stay shut).
