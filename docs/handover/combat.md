# Fighting, injuries, accidents, police (helper `combat`)

Everything hangs on `g.combat` (js/combat/combat.js), called once per frame after people and cars. Data: `game/data/weapons.js`, `injuries.js`, `crash.js`, `law.js`; lines: `game/data/dialogue/crash.js`, `fight.js`, `police.js`.

## What is where
| file | does |
|---|---|
| `fighter.js`, `body.js`, `arms.js`, `aim.js`, `loose.js`, `wheel.js`, `brains.js` | blows with hit windows, cover, dodge, counter; things in the hand, thrown, lying about; the wheel; how others fight |
| `balance.js` (`f.bal`) | the weight of a body on two feet: `push(x, z)` in m/s, steps are computed where the weight goes, a foot can be kicked away or trip, hands on a wall or a car, who cannot reach any more falls (`C.tumble`) with that speed |
| `phys/ragdoll.js` | falling body with muscles: `tone` 0 limp .. 1 awake, `sore` = where the hand goes; `room()` keeps who gets up out of walls |
| `grip.js` (`C.grips`) | collar, knee, headbutt, throw over leg or hip, into a wall, arm lock, tackle, breaking free |
| `sides.js` (`C.sides`) | friends hold their own one back, step between or join in; a stranger comes between; two seconds without a blow = over |
| `injury.js` (`g.combat.injury`) | an injury follows from the hit: `hit(w, part, side, how, J, o)`, `felt(phys.hits)` for falls and cars, `inside()` for people in a car, `dose()` for smoke, gas, water, bite, fear. `w.inj` = list, `w.ail` = what it does together (limp + = left, hop, top, arm, sit, lie, need ...). `treat(w, by)` 1 kit, 2 pharmacy or medic, 3 hospital |
| `body.js ail()` | the pose of somebody in pain; `hopping()` stands on the healthy foot |
| `marks.js`, `figure.js` | plaster, bandage, sling, crutch, props of an accident; the small figure of the player |
| `help.js` | friends kneel, somebody calls, the hurt sit up or lie; `helper`, `settle`, `slow` |
| `crash.js` (`g.combat.crash`) | the course of an accident: `L` = running ones (a pile `Q`), `log` = the last sixty, `next` = seconds until the next. `scene(Q)` is written like a script (generators, class `Threads`) |
| `whims.js` | the eleven causes; `start(kind)`, a plan that needs an opportunity in the traffic; `only` = just this one (tests) |
| `crew.js`, `rigs.js`, `rescue.js`, `drive.js` | who comes: motorbike medic, police, fire engine, tow truck, sweeper (`Unit`), ambulance with stretcher (`rescue`), the driver of all of them (`Driver`) |
| `heat.js`, `police.js` | witnesses, five levels, patrols, arrest |

## A fight
Keys, words for the help line and the three levels (`easy` is the default): `KEYS`, `LEVEL` in data/weapons.js; the level is `C.lv`, the setting `fights` in the menu. J hit (hold: heavy), K kick (hold: round), L guard, U dodge, I grab, in the hold J knee, hold J headbutt, K throw, L arm lock; running + I = tackle; L + J with a thing in the hand = throw it, L + J without = push, J at the right moment of L = counter. Who walks with the arrow keys fights with A S D W Q (`input.style`). Without a mouse the target comes from facing and movement keys (`C.face`, `choose`), the view follows only for a throw (`aim.lock`).
A blow = `C.blow(A, V, part, point, {dx dz d k m how})`: hurt, injury, push on the balance, `sides`, `provoke`. The player is never without the keys for more than about two seconds.
What GTA 6 and Red Dead 2 have and what is missing here: docs/orders/combat.md, part 4.

## How an accident goes
`Whims.start` makes a driver blind, late or rash for some seconds; the crash itself is physics. The message `crash` of cars.js opens a pile (`bang`), a car that hits somebody on foot does it through `knock` (also when it is the player). Drivers get out, injuries come from the impact, somebody calls (`calls`), the units drive in from out of sight, cars that can drive leave first, lanes with something on them are closed (`flow`: traffic changes over in time; `pass` lets cars through one by one when there is no other lane), the tow truck takes the rest, `close` tidies up.

## Guns
Order: docs/orders/guns.md. All designs are invented; no gore, nobody under 18, no reward for shooting anybody, no mission may put a gun into a rally. Data: things and prices `data/weapons.js` (rows with `gun`), `data/deal.js`, fear of the street `data/alarm.js`, police steps `data/law.js` (`FORCE`, `SHOUT`).

| file | does |
|---|---|
| `guns.js` (`C.guns`) | raise, aim, spread, recoil, magazine, reload, the way of a bullet (people by zone, car, pane, lamp, wall), water, flare. `level(f, w, x, y, z, dt)`, `shoot(f, w, T)`, `lower(f)` also serve other people. A wall, sign or front first asks `g.damage?.hit(x, y, z, nx, ny, nz, { E, r, how:'bullet', by, ... })`; without `g.damage` it draws its own dust and hole |
| `deal.js` (`C.deals`) | what the player owns (`save.d.arms`), two sellers: Nir with a table of toys (14-20 h), "Nobody" in a yard (22-4 h). `calm` = nothing of all this now (mission, heat, rally) |
| `holdup.js` (`C.holdup`) | a robbery at night `rob('me'|'other')`, the case a guard forgets `forget()` |
| `alarm.js` (`C.alarm`) | the street: `notice` (gun in the hand), `shot(e)` (cover behind cars, into open shops, shutters, traffic, soldiers and guards), `evening()` (rally) |
| `force.js` (`C.police.force`) | the police against a gun, one clock `k`: 1 call, 2 shot into the air, 3 legs, 4 body (only after he has shot); `surrender()`, `near`, `out` |

Keys: H draws and puts away, right mouse aims, left fires, R reloads, G drops it, with police near G = drop it and hands up; Tab wheel. On the glass: pads for fire, aim (a switch), reload, away, hands up (only with police near). Pad: see `KEYS.pad`.
A person who is frightened has `p.scare` (cover, back, in) and `state 'scene'`; `Alarm.free` gives him back. A closed front has `e.scare` (rooms/index.js `hour` bolts the door). Closed roads: `Alarm.links`, back to normal after `FEAR.road[1]` seconds. People run by `Alarm.ways(x, z)`: metres on foot to safety for every corner of the pavements, reckoned once per place; `people.next` follows it when `p.from.out` is there. `Alarm.shut` keeps new walkers away for 25 s.
Events: `shot` (`p` undefined = the player), `weapon` (`kind:null` for toys), `event` with `deal`, `giveup`, `car_fire`.
Test: `tools/test/guns.mjs [-v] [--short] [--only=new,hits,things,toys,deal,rob,case,street,police,rally]`.
Switch off: a seller or a case with `after:1e9` in `data/deal.js` (`SELLERS`, `HOLDUP`, `CASE`); without a gun in the game nothing of alarm and police steps ever starts (test part `new`).
Open: seen in a browser only as four still pictures (gun in both hands, crosshair, key line, pads), not in motion and not on a phone; in a street of 40 people groups of friends are still running after 14 s; the shutters rattle with the sound `impact.metal`.
For missions: a mission that must not see any of this needs nothing, `C.deals.calm` is false while it runs; to give a gun use `C.arms.give(C.arms.thing(name, { mag, am }), quiet)` (quiet = into the pocket; otherwise into the hand, on foot only), to take everything away `C.arms.lose()`.

## Rules worth keeping
- Words to somebody always through `C.line(p, kind, to, {must, loud})` (recorded kinds) or `C.tell(p, text)`; `C.remark(kind, x, z, r)` lets somebody nearby comment.
- Nothing is chosen from a list by chance: cause, impulse, part, kind. No gore, no open wounds.
- Somebody who belongs to a scene has `state 'scene'`, `p.pile`, `p.onRoad`; after it `free(p)`.
- A car of an accident has `c.piled = Q`; cars.js leaves it more room.

## Tests
Without a browser, each boots the game itself, `-v` tells more: `tools/test/fight.mjs [n]` (blows land, what they do), `keys.mjs` (every move by key, whole fights by key), `balance.mjs` (steps, falls, time until the player runs again), `brawl.mjs [n]` (several against one, friends, strangers), `law.mjs` (ticket, arrest, fight with officers), `walls.mjs` (nobody inside a wall), `climb.mjs`, `flow.mjs <port>` (traffic). They take one to four minutes; through `slot`.
`tools/test/live.mjs <port> 'manual&q=low'`, then `node tools/test/crash.mjs <port> [--from --to --minutes --out --pics --only]`: thirty accidents with the game's own trigger; `--sum=file` prints the table.
