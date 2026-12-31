# Handover: what one sees of Tel Aviv in the streets (types, rows, things lying around)

Order in force: `docs/orders/felt.md`. The measure is `tools/pulse/felt.mjs`: somebody walks three minutes, the script counts which typical sights came into view (in front, nearer than 45 m, small things 14 m, no wall between, longer than two seconds).
`slot cpu node tools/pulse/felt.mjs dizengoff:18.5:2 after` (streets: gabirol dizengoff george rothschild habima nahalat side; `before` = without all of this; `fast` = fewer whole people, for tuning).

## Types among the passers-by
- Data `game/data/types.js`: `ROLES` (figure, hair, clothes, things worn and held, ways of walking, poses, silent habits `does`, what somebody does when the player passes `pass`), `TYPES` (who belongs together, kinds of place `is`, areas `at`, hours, weekdays, share when walking, standing, sitting `go`, places of a scene `set`), `PART` = share of the companies that are a type, by kind of place.
- Engine `game/js/life/types.js`: `TypeTown` is the crowd of `js/town/town.js` with some companies being types; no second crowd. The more there are of a type, the rarer it is drawn (`draw`). `OWN` = things made here (surfboard, leaf blower, pram with a dog, cart, wheelchair).
- **Fixed places** `SPOTS`, `LAY`, `MANNER`, `LITTER`: groups that always sit somewhere, first the kids of the Center at the six street gates of Dizengoff Center (coordinates of `docs/CENTER.md`; the wall is looked for with a ray, so the old and the new house both work). `settle` puts them there before the player sees the place, `fold` makes them light again, `leave` lets them get up.
- Words: `game/data/dialogue/types.js`, written in `tools/pulse/lines/types.txt`, made with `typelines.mjs`. Kinds `ty_own ty_you ty_nice ty_bump ty_film ty_hi`. Recordings hang on the ids: add only at the end of a block.

## Things lying around
`game/data/lying.js` (46 papers, 24 stickers, 16 things), `game/js/life/lying.js`: one painted atlas, one draw call for all papers; things are ordinary props of a quarter. `pin(kind, x, y, z, yaw, width)` hangs a sheet on a wall for a while, `unpin` takes it down.

## Rows (groups that do something)
- `game/data/pulse.js`: 231 rows, only those in `LIVE` stand in the streets. `slot cpu node tools/pulse/test.mjs id id …` plays a row from the first to the last person; what passes goes into `LIVE`, then `node tools/pulse/scan.mjs` (table in `docs/PULSE.md`).
- `game/js/life/pulse.js`: finds places (`park square boulevard street shop door stop`), makes a small gathering (`crowd/small.js`, `soft:true` = no megaphone, words only when the street is quiet). `pin` in a row = sheets beside the door.
- Joining `game/js/life/pulse_game.js`: hold, beat, steady, say. Walking, F or the right mouse button ends it at once; the hero speaks only what the player has chosen.
- Not begun: the feed "העיר עכשיו" (`post` in 123 rows), visitors who argue, thirty threads, 530 of 900 lines.

`g.pulse.date`: a new game begins on Thursday, 31 December 2026.
