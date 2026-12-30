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
The crowd is a table of thousands of rows; `Square` raises a row to a full person as long as it takes part in something and gives it back afterwards, with its mind kept under its number. Beginnings of their own (`at:'rally'`: a flag in the face, a foot, the view blocked, drumming in the ear, shells on the shoes, a flat phone among thousands, a wrong song, a sign of the other side in the middle of the crowd ...), roles from the 24 figures of `data/figures.js`, called help comes out of the crowd (mother, cousin, officer). Something strong opens a ring first, then heads turn, phones go up, the evening gets hotter (`rally.heat`) and the police sends somebody. `calm` people and flags step back. 17 beginnings in the 5 minutes of 2023, 28 in 7 minutes of 2026, none failed, .12-.2 ms per frame on average, 4 ms in the worst 1 %.

## Who they are: work, home, purse, day (`js/life/citylogic.js`, rows in `data/citylogic.js`)
* `WORK` 65 kinds of places (hours, turns, Friday, Saturday, roles, what can happen), `JOBS` 102, `HOMES`, `RIDES`, `OUT` and `AFTER` (errands and evenings), `TROUBLES` 128 and `PRIVATE` 24 (what happened today or this week), `FIRMS` invented companies, `FLOORS` which of them sit in which house.
* `new City({ shops, houses, streets, street })`, in the game `g.minds.city`. `life(seed, { sex, old, job, x, z, day, h, out, at })` gives a life that is always the same for the same number and fits the hour and the place somebody is met at: `{ job, J, work, home, love, purse, broke, shift, plan:[{ a, b, id, out, place, to, from }], lots:[{ id, h, ago, work }], tags, now }`; `floorsOf(house, type)` who sits on which floor; `lotOf(key, kind, day)` what happened in a place on a day, the same for all who work there. A real business is never named together with a trouble, only "a cafe on X Street".
* `put(mind, life, hour)`: needs by the hour, the mood that stays under everything (`mind.low`), `mind.news` = what there is to tell, tags `news low cross glad honest hiring sacked seeking`. `NEWS` (end of the data file) makes happenings of it: somebody tells it (`badnews goodnews funnynews phonerow seekhelp box`), others comfort, congratulate, envy, raise a cup, say "me too", offer a job. Words: `data/dialogue/citylife.js`, one line per happening (`cl_...`).
* For rooms: `g.minds.live(p, { at:{ key, kind, x, z }, job })` makes somebody the person who works there.
* `node tools/test/day.mjs [weekday] [people] [seed]` lives a whole day of 320 people in 2 s and prints the day of three of them. A Thursday: 63 in the street at a time, 565 chains, 60 of them because of something that happened at work or at home.

## Who walks together (`js/life/company.js`, rows in `data/company.js`)
`p.co` is the company of a person: tie, way of walking, plan. `people.js` asks it for the next stretch, the pace, the side and the kerb, so they walk one path, wait for each other, stop, flee, kneel, sit and disappear as one. Whoever takes one member away (a deed, a fight, a fall) need not care: the others wait and look, follow, help, call. Two who chat after a chain become a company too (`met`).
* **Where they go** (`visit.js`, rows `PLACES`, `PLANS`): half of the companies have a plan by tie and hour (café, bar, food, bench, shop, market, kiosk, bus stop); a conversation can give one too. `C.head('cafe')` looks for the nearest free place with room for all of them within 150 m, rather ahead than behind; the way there is the shortest one over the pavements (`flow` in `visit.js`: for every corner the next one, crossings count eight metres more), and they turn round if it is shorter that way. They leave the path when they see it, walk round the chair, sit down (`sit_down`, 1.35 s), stay 2 to 6 minutes, never get up in the middle of a loud conversation, and rise one after the other. In front of a shop they look at the window, one goes in and comes out with something in his hand, or both go in.
* **Room beside them**: `K.strip(E, s, o)` feels a stretch of pavement with rays, once for every metre and a half, and remembers it: up to a wall, a step, the kerb, the top of a low wall. Where the row does not fit they walk behind each other, and nobody is pushed off when somebody comes towards them; people who walk alone keep to the same strip.
* **Pace**: everybody has his own way of walking; in a company nobody walks slower than .96 m/s (with old people and carers .66), so that one slow walk does not make them all creep.
* **Something stays behind** (`lost.js`, rows `LOSE`): on the chair when they rise (3 of 10), or out of a pocket within sight of the player (at most every 110 s). After 13 to 29 s its owner notices, they turn round, walk back and search. If it still lies there, good; if the player has it, he is asked, and the ordinary verb "give" returns it; otherwise a phone call to cancel a card. A thing given back becomes a story (below).
* **In the crowd of a rally** (`Companies.mob`): two of the same side who stand within 1.35 m of each other near the player become a company too (`state 'crowd'`, one at a time). They stay where they stand, talk only in the breaks of the chants, and play threads with `where:['rally']` (`th_other`, `th_sign`) and the short talks of the rally that fit their side.
* **Whoever wants to use a company**: `C.stand(s)`, `C.go()`, `C.head(place, { who })`, `C.back()`, `C.round(x, z, s)`, `C.duet(p, q, 'hug')`; `p.co` is empty for people who are alone.

**They stay together.** All of a company take the same turning (`step`, `past`: a turning is forgotten only when the last of them has passed it), nobody stops in the middle of a road (`pace`), the one in front waits as soon as he is about a metre ahead of the common line. Whoever is more than 3.4 m away from the other on another stretch comes back and the others wait (`near_`). If one of them helps somebody, runs after a thief or looks at something further on, the others follow and stand beside him (`come`). Measured with ten pairs followed for 100 s each: nine at most 1.5 m apart, one 8.3 m (he kept watch at an accident); numbers in `docs/handover/minds.md`.

## Presence: near enough, face to face, in time (`js/life/present.js` = `g.present`)
Every word that is meant for somebody goes through `word(p, to, seconds, speak, o)`; `Life.say(who, kinds, 0, to)` and `Talk.line(p, row, sex, to)` do it by themselves, so new code only names the addressee; plain text: `g.present.text(p, 'טקסט')` in place of `p.speak('טקסט')` (`{ loud:'loud' }` for a call, `{ must:true }` for a line that has to be said). 0 comes back when nobody was there to say it to.
1. **Heard?** quiet 3 m, normal 4.5 m, called 12 m (`FAR`), less at a singing rally or in rain, same floor, no wall between. If not: nothing is said.
2. **Face first**: the eyes at once, the body from 60 degrees on; who walks stops for it. The voice starts when the face is within 50 degrees (`FACE`). Who cannot turn within 1.3 s makes a sound at most. People side by side in a company need no face, scene actors speak in the end (`must`).
3. **In time**: an answer starts .2 to .65 s after the last word of the other one. In passing (`passing`): a short word of `present.js` (`pr_hi`, `pr_hi_back`), .4 to .95 s after the key, both walk on; on the phone, or already past: a hand.
4. **Too late** is nothing: a look, a shrug, a word to the friend, at most one in seven calls one line after him.
5. **Left standing**: beyond 5 m, or when the other one walks off, the voice stops at the next pause, bubble and hands end, he looks after him.
6. **Bound**: whoever is spoken to stands, looks, waits about 5 s, asks once ("I am listening"), says goodbye and goes. While the player turned to him himself, `g.focus = { p, t }` for the camera.
7. **Too close** (.7 m: a look after 1 s, a word after 2), **listening** with one's nose in the talk (nearer than 1.25 m: a look after 8 s, "somebody is listening" 16 s, a word 32 s, then they walk on and speak low; from there on one may listen for as long as one likes), **followed** (look 7 s, asked 12 s, 20 s runs or gets angry).

8. **Unasked** (`asked`, `may`, `due`): the owner wants the street to leave the player in peace. A word to him is an answer (to a deed of the last 7 s, a talk of the last 20 s, a bump, a fight, a chain he has a part in), or belongs to work, a scene, a mission. Everything else is unasked: one in 2 to 3.5 minutes (`UNASKED`), within 5 m, from somebody who sees him; the rest is not said (`stats.kept`). Whoever comes up to him (met again, a lost bag, a question of a company) asks `g.present.may(p)` first and leaves it if it is not the time.
9. **Without a word** (`signs`): who comes towards him within six metres looks for a moment, one in seven nods, some look at the watch or take out the phone, a friend looks too; most do nothing. Once in 20 to 75 s for each. If the player is hurt they look longer, a hand at the mouth.

`node tools/test/hello.mjs 8777`: 40 hellos standing, 40 in passing, 20 running, 20 from behind, 20 left in the middle; it listens to `Person.speak` only. 30 Dec: 0 of 116 answers begun beyond 4.5 m (before: 7 to 9 m), 0 with the face more than 50 degrees off, .4 s after the last word when both stand (before 2.8 to 4.9 s after the key), .6 s after the key in passing; the voice stops .7 s after the player turned away.

## Conversations (`js/life/converse.js`, texts in `data/dialogue/threads_*.js`)
Most companies are not heard at all: `Talk.company(C)` draws about one in three, anew every minute or two, and after a talk near the player nobody begins for a while (`Talk.rest`). All others move their hands, laugh, look at each other (`mime`). **Whoever follows hears them** (`along`): if the player walks along with a company or stands by and looks at it for 7 s, nobody asks whether it is their turn; they talk, to the end, and go on with the next subject after a pause.
With recorded voices, what is recorded comes first (`taped`: share of recorded rows of a thread or talk); whoever stays with them gets their long story after one such talk. A thread with less than half of its rows recorded is silent as a whole (`V.mute`), little answers too: words to be read, no voice between them. Of two or more companies near the player only one is loud, and within nine metres of him one voice speaks at a time (`Talk.other`): talks wait for the other one, idle remarks are left out. Those who are not heard speak with their hands (`SILENT` in `data/company.js`).
The loud one plays one thread after the other (two to three minutes each). Between two subjects they are quiet for 20 to 40 s (`lull`: a look at each other, a hand in the hair, a word about a dog or a price on the way), then a bridge ("listen, something else") opens the next one. Small answers and what is on the way come in between; a break is not an end ("where were we", the row that was cut is said again). Nobody hears a thread twice in an evening. The rows `LINES` for all this: `data/dialogue/company.js`. While somebody of them speaks with the player, the others wait with their own talk.

The deeds of an end (`DEEDS`) are really done, one after the other: a place, a call of which one hears half, money sent by phone, a picture, a thing lent or swapped, the row of e-scooters round the corner, somebody helped up, an apology, somebody asked or confronted, the rally joined or left.

### What they have just seen (`SAW` in `data/company.js`, `see`, `recall` in `converse.js`)
Every mind keeps the heaviest thing it has seen lately (`m.seen`). Small things (somebody dances, shouts, spills his coffee) get a word between two sentences, then "where were we". What has weight takes their breath: the talk stops, and when it is a few metres and seconds behind them they speak of it, with a thread of `data/dialogue/threads_saw.js` (`only:true`, four to ten turns, two to four ends: sit down for a minute, ring home, go and eat, walk slowly). From weight 3 on (injury, shots, death) the old subject is over, below that it waits and is taken up again. New happening: a row in `SAW` and a thread `th_saw_*`.

Short talks (`TALKS`) are played by a company only if they are written for what the two are to each other: field `rel:[ties]` of the talk, or the table `REL` in `data/company.js`. All others belong to people who only meet.

### What others hear of it (`js/life/overheard.js` = `g.overheard`)
* The player within 6.5 m, on foot: the fact goes into his phone ("Overheard", with street and hour, the last twenty are saved in `save.d.heard`), and for 45 s he can **join in**: a `hero` row of the thread if there is one, else `say_join_in`. They stand still, one answers, then they go on.
* After a minute other companies tell it as a rumour. Every time one word changes (`TWISTS`) or something is added (`ADDED`), at most four times, never twice to the same people. Then a passer-by who meets the one it is about asks him ("sorry, are you not the one from the story?"), and the player can say to him that the street talks about it.
* What the player himself does in front of others (`HEARD`: gives back, helps up, dances, hits, takes, crashes) travels in the same way, and somebody who has been told knows him by it, kindly or not. It is only talk: no reward, no punishment beyond a warmer or a cooler tone (`L.like` ±.3).
* Private things (`own:1`: health, for instance) stay where they were said.

### Meeting again (`js/life/again.js` = `g.again`, rows `MEET`)
Ten people whom the player helped, paid back, kissed, robbed or hit live on: a small record each in `save.d.met` (face, build, name, character, number of the city life, so work and home are the same; what happened, where, how strong). After at least 400 s, at most every 260 s, one of them walks alone towards the player, most likely near the place where it happened or where he works; he looks, comes within 4 m, turns to him and says so (`ag_*`). Somebody who was hurt and is not brave says it from 8 m and runs; a hot temper complains or insults; a very grateful one thanks. An apology changes the record.

### How many are needed
`node tools/dialogue/need.mjs [hours]` lets somebody stroll and listen: 34 threads in an hour of pure listening. So that 19 of 20 evenings have no repetition in that hour, about 70 are needed: friends 21, couples 14, family 8, work 8, date, neighbours and tourists 4 each, carer 3; for three hours 157. Threads with a wide `tie` and no `age` help most.

### Threads: how to write one
Example that runs: `th_flat` in `threads_minds.js`. Your file: `game/data/dialogue/threads_<topic>.js`, `export const THREADS = [...]`, one import in `index.js`. Check: `node tools/dialogue/check.mjs` (0 errors), table of all: `node tools/dialogue/threads.mjs`, read one aloud: `node tools/dialogue/threads.mjs th_flat fm` (sex of a and b), play them all to their deeds with 200 random pairs each: `node tools/dialogue/play.mjs [th_id]` (0 errors; an end with 0 % is one that nobody ever hears).
```js
{ id:'th_flat', he, en,            // what it is about, a few words
  tie:['friends','couple'],        // names or groups of TIES in data/company.js: friends (friends best flatmates army study band running) family (sisters brothers parent) siblings couple (couple_new couple couple_old couple_cross) work (colleagues boss) date met neighbours tourists carer
  n:2, sex:null, age:['young','adult'], where:['street','bench','cafe','bar','rally'], hour:null, w:1,  // sex: null | 'f' | ['f','m']; age young adult old; hour [18, 2]; era 2023 | 2026 only if it needs one
  cast:{ a:'!owner' }, like:{ b:'kind>.5' },   // who can play a: must be true / is preferred
  facts:{ short:{ he:'ל{a} חסר כסף', en:'{a} is short of money' } },   // what others can hear and tell on; {a} = name, {x|y} by the sex of a, <x|y> by that of b, {c:x|y} by that of c; own:1 = private, it does not travel; of:'b' = the one it is about, when that is not a
  say:[ ['a1','a','he','en',{ gives:'short', do:'stop', mood:.4 }], ... ],
  after:'th_x', day:['fri'],       // not needed. after: it goes on with th_x another day (the player has heard that one to its end, on another day or 20 minutes ago; its facts are known, but the first lines recall them); day: only then (fri = until 20:00, sat = Friday evening to Saturday evening)
  ends:[ { id, needs:['short'], if:'b.kind>.55 !b.broke', w:1, say:[...], do:[['b','transfer'],['a','hug','b'],['both','go','cafe']], fact:'lent', next:'th_owe' }, ... ],
  hero:[ { id:'1', needs:['room'], who:'a', say:['he','en'], ans:['he','en'], do:'laugh' } ] }   // not needed, but welcome: one or two sentences the player can put in when he has heard the fact, and what a answers
```
* **Row** `[id, speaker, Hebrew, English, options]`; `{man|woman}` = the speaker, `<man|woman>` = who is spoken to, when a third one is talked about, two variants with `if:'c.man'` and `if:'c.woman'` (a line is recorded once, so `{c:he|she}` is for facts only). No names of a, b, c in what is said (a line is recorded once), names of people in the story are free. One breath: up to about 100 letters. Rows with the same id one after the other are variants; one of them without `if`, or the turn may be left out.
* **Options**: `gives:'fact'`, `mood` 0 calm to 1 furious (moves by .3 at most from line to line), `sad:1`, `at:'c'` speaks to c, `wait` seconds of silence afterwards, `to:'x9'` jumps, `if`, and `do`: what the speaker shows, words of `ACTS` (stop go laugh cry facepalm shrug count point oy phone call whisper mimic pic bag ...) or `DUETS` with whoever is spoken to (hug kiss five shake comfort push give show). `do:'stop'`: everybody stands still, `do:'go'`: on they walk.
* **Conditions** (`if cast like`), all of them must be true: `[!][a.|b.|c.]word` or `...number>.5`; without a letter it is the speaker. Numbers: brave kind hot curious greedy lawful proud funny shy anger fear joy sad guilt love hurry hunger tired lonely. Words: man woman young adult old night rain walk sit renter owner single broke student soldier badnews goodnews funnynews, every tie, every job of `data/citylogic.js`, every fact of the thread.
* **Ends**: at least two, one of them without `if` and `needs`; 2 to 6 rows; `do` = list of `[who, verb, target]`, who = a b c both all, verbs = `DEEDS`, `DUETS`, `ACTS` in `data/company.js`, `go` with a place of `PLACES`. `next` = the thread that follows at once; a thread with `needs:['th_flat.lent']` comes only to those who know that, `only:1` only by `next`.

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
