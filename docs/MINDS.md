# Minds: how chains of happenings arise by themselves

Nobody writes the stories. There are people with a character, a few general rules for what a happening does to somebody, and a list of deeds. What somebody does is a happening again, for others.

**happening → what it means to me → feelings → the most useful deed (with a little chance) → happening**

| File | What it holds |
|---|---|
| `game/data/minds.js` | All rules as data: `KINDS` (112 happenings: meaning, metres, sentence), `DEEDS` (83 deeds), `WORLD` (11 accidents nobody wants), `GOODS`, `FURNITURE`, `ROLES`, `STARTS` |
| `game/js/life/minds.js` | The engine: `Mind`, `Minds`, `tie`. Pure numbers, no three.js, the same in the test and in the game |
| `game/js/life/live.js` | `g.minds`: the running game as the street of the engine. Who is near, walking there, motion, words, things, the question to the player; drivers get out in the middle of the road (`out back enter`, the car waits as `c.out`), cats and dogs act through `L.animalDo` |
| `game/data/mindmoves.js` | How each deed looks and sounds, what strangers are called by their looks, what people carry, what the player is asked; `WHEELS` names a driver by the car; `PACE` how often something begins |
| `game/js/life/ears.js` | Older messages (`harm crash smash horn bump crime weapon panic`, rain) become happenings |
| `game/js/life/tell.js` | A happening as a sentence, a chain as a story, Hebrew and English |
| `game/js/life/street.js` | A street of numbers: for the test, and for what happens where the player is not |
| `game/data/dialogue/minds.js`, `deeds.js` | What people say while they do it: `dm_<deed>`, `do_<deed>` |

## The one language of happenings
`g.emit('event', { kind, x, y, z, k, r, who, to, what, tags, by })`: `k` strength (.1 a look, .3 a rude word, .5 a shove, .8 a blow, 1 death), `r` metres (left out = the usual ones), `who` / `to` = Person, `'player'`, car, animal or null, `by` = the happening it came from. `kind` is a word of `KINDS` or `SAME`. Everything `life`, `scenes` and the minds do goes out like this, so whoever wants to know what is going on listens to `event`. The minds set `e.taken` (they answer for `to`) and `e.seen` (they do the witnesses); a sender who sets both only wants feelings to change.

## A mind
`g.minds.of(person)` makes it when it is first needed: traits 0..1 (`brave kind hot curious greedy lawful proud funny shy`), needs (`hurry hunger tired lonely broke`), feelings that fade (`anger fear joy sad guilt love wonder`), ties to others (-1..1, couple friend family colleague pet), things in hand and pocket, the last six happenings with the face that did them. Feelings, ties and memory stay as long as the person is in the street; whoever helped or hurt somebody is treated accordingly when they meet again.

| Call | |
|---|---|
| `of(p)`, `knows(p, q)`, `ties(p)` | the mind, what p thinks of q (-1..1), whom p knows |
| `feel(p, 'joy', .3)`, `tie(p, q, 'couple', .7)` | change it from outside |
| `free(p)`, `best(f(mind, p), x, z, r)` | can p be taken for something; who suits best |
| `will(p, verb, who)` | would p agree to be hugged, photographed, ...; undefined = no opinion |
| `begin(kind)` | start something near the player now (for tests) |
| `stories`, `tales` | the last chains near the player and far away: `{ he, en, hour, place, n, who, end }` |

`p.own = 'mind'` and `p.brain` belong to the minds only while somebody carries out a deed; everything else (missions, scenes, fights, crowd) goes first.

## Adding something
* **A beginning**: one row in `STARTS`; the street picks one every 8-20 seconds near the player as long as fewer than `PACE.live` chains are going on. Everything after it is decided by the people.
* **A deed**: one row in `DEEDS`: `at` (who it is done to: who to self hurt mate thing any cop crowd ...), `on` (after which happenings, empty = any), `if` (conditions), `w` (weights: which feelings, traits, needs make it useful), `min` (threshold; lower = more often), `does` (what changes), sentence in both languages; one row in `MOVES` (motion), a few lines `dm_...`. Then `node tools/test/chains.mjs 1000 --he` and read.
* **A happening**: one row in `KINDS`: what it means (`pain loss rude good law risk fun show noise warm need loot mess`, 0..1). No deed has to know it: whoever is touched by "loss" will react.
* **A thing**: `GOODS` with tags (`drink food soft gift lend loot music roll wind`). Deeds ask for tags, never for a thing.
* **A role**: `ROLES`: tags, traits, things.

## In the middle of a rally (`js/life/kaplan.js`, rows in `data/kaplan.js`)
The crowd is a table of thousands of rows; `Square` raises a row to a full person as long as it takes part in something and gives it back afterwards, with its mind kept under its number. Beginnings of their own (`at:'rally'`: a flag in the face, a foot, the view blocked, drumming in the ear, shells on the shoes, a flat phone among thousands, a wrong song, a sign of the other side in the middle of the crowd ...), roles from the 24 figures of `data/figures.js`, called help comes out of the crowd (mother, cousin, officer). Something strong opens a ring first, then heads turn, phones go up, the evening gets hotter (`rally.heat`) and the police sends somebody. `calm` people and flags step back. 13 beginnings in the 5 minutes of 2023, 28 in 7 minutes of 2026, none failed, .12-.2 ms per frame on average, 4 ms in the worst 1 %.

## Who they are: work, home, purse, day (`js/life/citylogic.js`, rows in `data/citylogic.js`)
* `WORK` 65 kinds of places (hours, turns, Friday, Saturday, roles, what can happen), `JOBS` 102, `HOMES`, `RIDES`, `OUT` and `AFTER` (errands and evenings), `TROUBLES` 128 and `PRIVATE` 24 (what happened today or this week), `FIRMS` invented companies, `FLOORS` which of them sit in which house.
* `new City({ shops, houses, streets, street })`, in the game `g.minds.city`. `life(seed, { sex, old, job, x, z, day, h, out, at })` gives a life that is always the same for the same number and fits the hour and the place somebody is met at: `{ job, J, work, home, love, purse, broke, shift, plan:[{ a, b, id, out, place, to, from }], lots:[{ id, h, ago, work }], tags, now }`; `floorsOf(house, type)` who sits on which floor; `lotOf(key, kind, day)` what happened in a place on a day, the same for all who work there. A real business is never named together with a trouble, only "a cafe on X Street".
* `put(mind, life, hour)`: needs by the hour, the mood that stays under everything (`mind.low`), `mind.news` = what there is to tell, tags `news low cross glad honest hiring sacked seeking`. `NEWS` (end of the data file) makes happenings of it: somebody tells it (`badnews goodnews funnynews phonerow seekhelp box`), others comfort, congratulate, envy, raise a cup, say "me too", offer a job. Words: `data/dialogue/citylife.js`, one line per happening (`cl_...`).
* For rooms: `g.minds.live(p, { at:{ key, kind, x, z }, job })` makes somebody the person who works there.
* `node tools/test/day.mjs [weekday] [people] [seed]` lives a whole day of 320 people in 2 s and prints the day of three of them. A Thursday: 63 in the street at a time, 565 chains, 60 of them because of something that happened at work or at home.

## What keeps it decent
Nothing in the rules knows a group, an origin or an opinion. Whoever hurts somebody feels guilt or gets the bill; there is no gain in it. Of 866 quarrels in 3000 chains 13 % came to a push or a blow, 1 % ended with one, 38 % ended with something friendly (calming, joke, forgiving, truce, thanks). Every step is weaker than the one before, everybody does the same thing to the same person once per chain, at most 26 deeds, 10 people (plus whoever is called: mother, cousin, police) and 170 seconds.

## Numbers (`node tools/test/chains.mjs`, 30 Dec 2026)
| | 10 000 beginnings | evening of 6 h, 150 people (`--evening 6`) |
|---|---|---|
| chains, different ones | 8 521 different (5 383 sequences of verbs), 1 842 beginnings nobody cared about | 1 444 chains, 1 157 different; an earlier chain comes again in 19.9 %, among those with an answer 8.2 % |
| length | 5.1 happenings, longest 26, 3.3 people, 15 s | 4.5 happenings, longest 26, 3.1 people |
| end by themselves | 99.8 %, 22 stopped by a limit, 0 loops | 99.9 %, never the same person the same thing twice |
| time | about 1 ms for a whole chain | 0.004 ms per frame |

`--grow` changes one thing at a time and estimates how many chains are likely: 10 deeds 10^0.8, 20: 10^1.3, 40: 10^2.7, 60: 10^4.4, all 83: 10^6.4. Without the deed "apology" 10^6.0, nobody with a phone 10^6.2, everybody equally kind 10^5.8, everybody of the same character 10^2.9: characters matter more than deeds.

The bridge to the game (`live.js`): 0.08 ms per frame with 150 people near the player (test in node); in the running game at `low`, 60-100 people in the world, .02-.05 ms on average and .5 ms in 99 % of the frames, walking and speaking included.

## Open
* The lines `dm_...` (68 kinds, about 230 lines) and `do_...` have no recorded voices yet.
* Ripples beyond the moment (gossip that travels, a video of it, the news, somebody who comes back another day) are the next steps; `tales` already collects what happened far away. The name of the event for `scenes` comes with them.
* People in rooms and on chairs join from where they are; they do not get up.
