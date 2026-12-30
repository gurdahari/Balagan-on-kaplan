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

## The people remember, and one can write to them

| File | What |
|---|---|
| `game/js/life/fame.js` | `g.fame`: what the hero did in which place (shop, floor, 30 m of street), kept over the evenings. Gives the facts `now_<deed>` (he is doing it), `once_<deed>`, `again`, `longago`, `regular`, `told`; lets somebody greet him with it (`again`), tell it elsewhere (`rumor`), and `deal(unit)` at the counter: `no` after a theft or a fight until he has said sorry there, `gift` for somebody who is liked |
| `game/js/life/ear.js` + `assets/brain/ear.json` | what somebody types → question (47), subject (61), tone, place, 64 numbers. Letters in groups, hashed; well under a millisecond; nothing leaves the computer |
| `game/js/life/talkback.js` | `g.typed`: the field (Enter while two look at each other), the answer, what the body does and what follows. `DEED`: questions that are deeds of the game go through `life.act(…, { said:seconds })`, so minds and witnesses treat them like any other deed; the rest is answered by the kinds in `ANSWER`, `%` in a line is filled by `put()` (name, job, home, way there, clock, what has happened) |
| `game/js/life/whims.js` | `g.whims`: queue behind him, taken for the waiter, looking up, running along, dancing at the red light, marks for parking, sharing an umbrella. One at a time; without a line that is true here nothing happens |
| `game/data/dialogue/talkback.js`, `fame.js`, `whims.js` | the lines. `know` = facts and opinions by subject, `need:'t_rent renter'`; both camps (`pro`, `contra`) have the same number |
| `tools/brain/ear/` | `intents.txt`, `topics.txt`, `places.txt` (add words here), `samples.mjs` (writes them the way people type), `train.py`, `build.sh`, `test.txt` (508 sentences, every second one is only counted) |

**Switches.** `ON` in `brain.js` (`fame`, `typed`, `whims`), `DO` in `whims.js` for each odd thing.

**State, 30 Dec 22:20 UTC.** 508 sentences: 91.5 % of the questions right; of the 266 that were only counted while working 89.5 %, without those that stand word for word in the lists 87.9 % (`node tools/brain/ear/test.mjs`, `--wrong all` lists the 43 wrong ones). All sentences are written by the same hand as the lists, and since that listing the counted half has been seen too: the next round needs new sentences, best from somebody else. Reading a sentence .18 ms in the browser; everything per frame .001 ms; `ear.json` 2.1 MB (1.6 packed), fetched when the field opens for the first time, 1.5 MB in memory.

Seen in the running game (key events and text put in by a script, picture of the field without the 3D scene behind it): conversations of up to seven sentences in Hebrew, one sentence in English, what has happened here, coming back to an old subject, the queue, the mistaken waiter, looking up. After an insult somebody may walk off, then the field no longer opens. **Not seen yet**: typing on a real keyboard, a touch screen, `run`, `lights`, `park`, `umbrella` (off in `DO`), `again` and `rumor` spoken by somebody, `deal` at a counter, others taking up a slogan, going along after an invitation, calling the police after a confession.

**Open.** (1) `tools/brain/ear/build.sh` once more (one minute): since the last training "קר" no longer hides in "קרה" (a question about what happened was taken for the weather). (2) `tools/brain/build.sh`: the lines that others have added since have no numbers yet; they work by their conditions, without nearness. (3) `judge.mjs` after that. (4) No button for the field on a phone screen. (5) The other one never asks back. (6) About 340 lines of answers are texts without a recording, silent subtitles.

**A new subject**: one row in `topics.txt`, some lines `need:'t_<id>'` in `talkback.js`, then `tools/brain/build.sh` and `tools/brain/ear/build.sh` (3 minutes).
