# Handover: the pulse of the city (`g.pulse`), 30 Dec 2026

**State: the engine is written and has never been run in the city.** `LIVE` in `game/data/pulse.js` is empty, so no row plays: `update` returns in its first line until a row stands in `LIVE`. Tried: lint, the dialogue check, and the constructor with 6000 sleeping frames on a stand-in for the game. Not tried: any row, the small games, a page load, the hooks in `small.js` and `cast.js`.

1. **First step:** `slot cpu node tools/pulse/test.mjs pil_park cards salsa` (no browser). It places each row, lets it run, joins it, sends it home and looks for leftovers. What passes goes into `played.json`; then move those ids from `NEXT` to `LIVE` and run `node tools/pulse/scan.mjs` (honest table in `docs/PULSE.md`).
2. **Portions of forty:** `NEXT` holds the first 57 rows, spread over fields, hours and places. The other 173 of the 230 are data only.
3. **Engine** `game/js/life/pulse.js`: finds places (`park square boulevard street shop door stop`), chooses a row, and turns it into a small gathering with `make` and `cast`. `soft:true` in `crowd/small.js` = no megaphone, no chants, own lines and wheel.
4. **Joining** `game/js/life/pulse_game.js`: hold, beat, steady, say. Walking, F or the right mouse button ends a game at once. The hero speaks only an answer the player has chosen, and a row's success text appears only for the best answer, because it quotes it. Keep that when visitors come (`argue` on the wheel): each sentence of the hero has to be a choice, `S.talk(…, 'me', …)` does not ask.
5. **Lines:** write in `tools/pulse/lines/*.txt`, then `node tools/pulse/lines.mjs`. 370 of at least 900 are there; add only at the end of a block, recordings hang on the ids.
6. **Not begun:** posters on boards and lamp posts (`note` in 60 rows), the feed "העיר עכשיו" (`post` in 122 rows), visitors who argue (`meet`, talks `tk_*`: until `this.talks` is filled nobody comes), thirty threads, how often a line is heard.
7. **Date:** `g.pulse.date` runs from 20 December to 2 January; a new game begins on Thursday the 31st, New Year's Eve.
8. **Look at first:** milliseconds per frame, groups that stand in the way at shop doors, things that vanish while one looks (`pack`), dogs without an owner.
9. **Lines changed in files of others:** `crowd/small.js` (10 lines, behind `soft`, `least`, `deeds`, `end`; `voice` takes several kinds; none of the 20 existing gatherings uses these names), `crowd/cast.js` (2: `sync`, `alone`), `main.js` (2), `css/life.css` (4 at the end), `dialogue/index.js` (2).
