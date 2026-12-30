# The light AI of the street: which line belongs to this moment

It writes nothing. It chooses from the written lines, and it keeps quiet when none of them belongs here.

| File | What |
|---|---|
| `game/js/life/situation.js` | `Senses.of(p, to, C)` works out what is true for a person at the moment he opens his mouth: some 250 facts and 290 kinds of happenings, each with a weight (street, shops within 7 m, benches, trees, crossing, works, hour, weekday, weather, who he is and how he feels, who stands opposite, what has happened within 40 m and two minutes). Fixed things are kept per 2 m cell for 25 s |
| `game/data/brain/truth.js` | what a line needs: `KIND` (whole kinds), `SEEN` (what a kind is about), `LINE` (by hand), `RULES` (words of the English text). `"a|b !c"` = (a or b) and not c |
| `game/js/life/brain.js` | `Brain.pick(kinds, p, C, V)`, the choice. `Lines.pick` in `js/audio/lines.js` hands everything to it; `Lines.plain` is the old choice, kept for the comparison |
| `game/assets/brain/lines.json` | 64 small numbers per line and per fact (base64 in JSON, below 700 KB: the page service does not hand out `.bin` to people from outside), loaded when somebody speaks for the first time |
| `game/data/dialogue/place.js` | about 550 lines that belong to a place, an hour, a happening: remarks (`mutter`), greetings, bumps, horns, accidents, tables, and since the people act on each other all the time, the words of their deeds (`pld_*`). A deed asks for `do_<deed>` and `dm_<deed>`; one of the two names is always free, that is where the new ones stand |
| `tools/brain/` | `atoms.mjs` the facts in words, `texts.mjs` + `embed.py` + `pack.py` = `build.sh`, `judge.mjs` the test, `scenes.mjs` 200 built moments, `live.js` + `live.mjs` moments of the running game |

**How a line wins.** Not true here and now = out. Then: tied to something that is here (`tie`), near in meaning to everything that is true (`near`), fits the mood, the role, the humour of the person (`odd`: the crooked lines of a kind, only when they hang on something real), not heard in the last ten minutes, not the same thought as one of the last ten lines, recorded, in his own voice. The weights are `K` at the top of `brain.js`. `IDLE` = kinds that are talk for its own sake: there a line must be tied to something or the person says nothing. When something bad has just happened (`hot`) small talk speaks of that or not at all.

**New lines.** Write `{ need:'rain stop' }` into the line when it is only true somewhere; the words are the ids in `atoms.mjs`. Without `need` the rules of `truth.js` look at the kind and at the English text. `tools/dialogue/check.mjs` knows every fact and complains about unknown ones. A line that is not yet in `lines.json` works (truth and ties), only without nearness; from time to time run `tools/brain/build.sh` (about 30 minutes for all lines, seconds for a few new ones: finished vectors are kept).

**New facts.** One row in `atoms.mjs`, one `S.set('id', weight)` in `situation.js`.

**Test.** `node tools/brain/judge.mjs` (table), `--read 0 50 --more` (read them yourself: the rules only find what somebody thought of), `--list 250` (lines worth recording, most used first → `tools/brain/record.txt`; half of what the street says are deeds, how often each: `node tools/test/chains.mjs 3000 2026 --use`). `node tools/test/live.mjs 8824 'manual&q=low'` and then `node tools/brain/live.mjs 8824` record a hundred fresh moments of the running game (4 minutes).

**Whose words.** `data/mindmoves.js` names further kinds for a deed. They must be words of the person who does it: somebody who says sorry must not get the lines of the one who forgives.
