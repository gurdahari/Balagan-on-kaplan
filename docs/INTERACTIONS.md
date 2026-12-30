# Everything can be done to everything, by everybody
`g.life` (game/js/life/engine.js, class `Life`, short `L`) knows every person, animal, vehicle, street object, tree, door, shop, wall and loose thing as a **target** with tags, and every action as a **verb** that is plain data. The player and all passers-by use the same verbs on the same targets, and every deed sends exactly **one event**. Chains of events arise by themselves: a deed changes the world (tags, things that lie around, who is angry), the change makes other verbs possible, somebody takes one.

## The core: verbs for any actor on any target
`actor` = `g.player` or a Person. `target` = a Target, or simply the Person, Car, animal or `g.player` itself.
```js
L.can(actor, 'kick', target)            // tags, state, distance: true | false
L.do(actor, 'kick', target, { cause })  // does it: motion, words, result, event; returns seconds the actor is busy, 0 = not possible
L.options(actor, target)                // [verb, ...] that are possible now; verb = { id, he, en, kind, k, rank, s, ... } of data/life.js
L.near(actor, r, f)                     // f(target, distance) for everything within r metres
L.target(obj)   L.tags(target)          // the target of an object; its tags now (a Set)
```
Every deed emits once: `g.on('deed', e)` with
`e = { verb, kind, k, r, x, y, z, by, to, what, t, ok, n, cause, depth, time }` - `kind` see below, `k` strength 0..1, `r` how far it is noticed, `by` actor, `to` the person, animal or player it is done to (or null), `what` the thing used or taken, `t` the target, `ok` did it work, `cause` the event that led to it (pass it on: `do(..., { cause:e })`), `depth` length of the chain so far.
A listener may set `e.taken = true` (I answer for the person `to`) and `e.seen = true` (I let the witnesses react); otherwise the engine gives a simple answer and a simple reaction.

**Kinds**: `talk kindness rude love play trade weird loud music food camera report theft violence gun fire look` (`look` = nobody notices).
**State of the world**: `L.mark(target, 'fallen', seconds)`, `L.unmark(target, 'fallen')` add and remove tags (`fallen mess painted open alarm wet broken dirty ...`); verbs ask for them (`tidy` needs `fallen` or `mess`, `clean` needs `painted`).
**Loose things**: `L.drop('wallet', x, y, z, { owner })`, `L.take(actor, thing)`, `L.hand(actor)` = what somebody holds. A lost wallet is a target for everybody: pick up, bring back, keep.

## How a scene (or any other system) offers its own actions
```js
// a person: put this on the Person when you create it
p.life = { name:['פסנתרן','Pianist'],        // optional, shown in the middle of the wheel
  tags:'musician busy',                      // added to the tags the engine finds by itself
  acts:[ { id:'wish', he:'לבקש שיר', en:'Ask for a song', best:80, kind:'music', k:.3, any:true, if:(L, t, a) => true, run:(L, t, a, e) => {...} } ],   // or acts:(L, t, a) => [...]
  on:(verb, L, t, a) => true };              // asked before every GENERAL verb on this person; true = "I have dealt with it"
// a thing or a place: a guitar case, a mat, an empty chair, a spot on the pavement
const s = L.spot({ x, y, z, r:1.6, name:['כיסוי של גיטרה','Guitar case'], tags:'bag money', acts:[...], on, o:anything });   // s.x s.y s.z may change; s.end() removes it
```
- `best` 0..100: the highest is what E does for the player; general verbs lie between 10 and 60 (75 and more for what is urgent: help somebody who is down).
- `any:true`: passers-by may do it as well. `a` = who does it. `kind`, `k`, `r` fill the event; without them it is `look`.
- An `id` equal to a general verb replaces it (`greet pet photo kick give hug sit steal ...`).
- Whole systems (tables, home, missions) register a provider instead: `L.first.push({ hint() -> [[key,text],...]|null, input(I) -> true when it used the key, acts?() -> [...], at?() -> {x,y,z} })`; asked in order before the engine's own targets.

## The player
**E tapped** = the most sensible action. **E held** (.3 s; phone: long press on the hint) = a wheel with all actions; with nothing near: what one can do alone. There is always an answer, never "nothing happens".

## Tools for run()
| call | does |
|---|---|
| `L.say(who, line, ms?)` | who = actor; line = `[he, en]`, `{he,en}` or the name of a list in data/lifelines.js or data/dialogue; resolves `{a\|b}` and `<a\|b>`, never the same line twice in a row |
| `L.talk([[who, he, en, {clip, wait}], ...], { then, stop })` | a conversation with the right pauses; ends by itself when somebody leaves, falls or flees |
| `L.ask([he, en], [{ he, en, run }, ...], { s:9, no })` | the player chooses an answer (mouse, 1-8, stick, finger); `no` when the time is over |
| `L.event(kind, x, z, { k, r, by, to, what, cause })` | a deed without a verb, for things scenes do themselves |
| `L.stay(p, s)` | keeps somebody there, facing the player; `L.like(p, +.2)` changes what they think of the player (-1..1), `L.like(p)` reads it |
| `L.act(actor, clip, { s, next, arms })` | motion; `L.meet(a, b, .7)` brings both face to face |
| `L.pay(n)` / `L.earn(n)` | money of the player; false when there is not enough |
| `L.day` `L.hour` | 0 Sunday .. 5 Friday 6 Saturday; same as `g.sky.hours` |

## Tags
`person man woman old police medic builder courier business sporty me` · state `walk sit stand chat asleep down dead hurt flee fight crowd phone holds angry afraid friend` · `animal cat dog` · `vehicle car bike scooter ebike bus truck taxi moving parked driver empty mine alarm dirty` · street objects from `PROPS` in data/life.js (`seat bin glass metal wood plant drink money read play climb owned ...`) · `tree` · `door shut` · `shop open shut` + kind of shop · `wall` · `thing` + tags of `ITEMS` (`food drink money owned light ...`).

**Consequences, not walls.** Lives can be lost, and then they are gone. A weapon in a crowd means panic and the special patrol unit. Limits that stay: nobody under 18, no real people, no reward for hurting anyone for who they are or what they think; animals are never hurt (the hero refuses, passers-by too); rough sleepers are never targets; one "no" to a compliment, a hug or a dance is a no: the action is gone for that person.
