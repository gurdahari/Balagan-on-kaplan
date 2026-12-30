# Minds: how chains of happenings arise by themselves

Nobody writes the stories. There are people with a character, a few general rules for what a happening does to somebody, and a list of deeds. What somebody does is a happening again, for others.

**happening → what it means to me → feelings → the most useful deed (with a little chance) → happening**

| File | What it holds |
|---|---|
| `game/data/minds.js` | All rules as data: `KINDS` (107 happenings: meaning, metres, sentence), `DEEDS` (89 deeds), `WORLD` (11 accidents nobody wants), `GOODS`, `FURNITURE`, `ROLES`, `STARTS` |
| `game/js/life/minds.js` | The engine: `Mind`, `Minds`, `tie`. Pure numbers, no three.js, the same in the test and in the game |
| `game/js/life/live.js` | `g.minds`: the running game as the street of the engine. Who is near, walking there, motion, words, things, the question to the player |
| `game/data/mindmoves.js` | How each deed looks and sounds, what strangers are called by their looks, what people carry, what the player is asked |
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
* **A deed**: one row in `DEEDS`: `at` (who it is done to: who to self hurt mate thing any cop crowd ...), `on` (after which happenings, empty = any), `if` (conditions), `w` (weights: which feelings, traits, needs make it useful), `min` (threshold; lower = more often), `does` (what changes), sentence in both languages; one row in `MOVES` (motion), a few lines `dm_...`. Then `node tools/test/chains.mjs 1000 --he` and read.
* **A happening**: one row in `KINDS`: what it means (`pain loss rude good law risk fun show noise warm need loot mess`, 0..1). No deed has to know it: whoever is touched by "loss" will react.
* **A thing**: `GOODS` with tags (`drink food soft gift lend loot music roll wind`). Deeds ask for tags, never for a thing.
* **A role**: `ROLES`: tags, traits, things. The next step (`docs/CITY_LOGIC.md`: work and home) belongs here: a role gives needs, traits and things, what happened at work is a happening the person brings along.

## What keeps it decent
Nothing in the rules knows a group, an origin or an opinion. Whoever hurts somebody feels guilt or gets the bill; there is no gain in it. Quarrels end more often with an apology, a laugh or leaving than with a blow. Every step is weaker than the one before, everybody does the same thing to the same person once per chain, at most 26 deeds, 10 people and 170 seconds.

## Numbers (`node tools/test/chains.mjs`, 30 Dec 2026)
