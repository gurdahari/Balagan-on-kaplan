# Fighting, injuries, accidents, police (helper `combat`)

Everything hangs on `g.combat` (js/combat/combat.js), called once per frame after people and cars. Data: `game/data/weapons.js`, `injuries.js`, `crash.js`, `law.js`; lines: `game/data/dialogue/crash.js`, `fight.js`, `police.js`.

## What is where
| file | does |
|---|---|
| `fighter.js`, `body.js`, `arms.js`, `aim.js`, `loose.js`, `wheel.js`, `brains.js` | blows with hit windows, cover, dodge, counter; things in the hand, thrown, lying about; the wheel; how others fight |
| `injury.js` (`g.combat.injury`) | an injury follows from the hit: `hit(w, part, side, how, J, o)`, `felt(phys.hits)` for falls and cars, `inside()` for people in a car, `dose()` for smoke, gas, water, bite, fear. `w.inj` = list, `w.ail` = what it does together (limp + = left, hop, top, arm, sit, lie, need ...). `treat(w, by)` 1 kit, 2 pharmacy or medic, 3 hospital |
| `body.js ail()` | the pose of somebody in pain; `hopping()` stands on the healthy foot |
| `marks.js`, `figure.js` | plaster, bandage, sling, crutch, props of an accident; the small figure of the player |
| `help.js` | friends kneel, somebody calls, the hurt sit up or lie; `helper`, `settle`, `slow` |
| `crash.js` (`g.combat.crash`) | the course of an accident: `L` = running ones (a pile `Q`), `log` = the last sixty, `next` = seconds until the next. `scene(Q)` is written like a script (generators, class `Threads`) |
| `whims.js` | the eleven causes; `start(kind)`, a plan that needs an opportunity in the traffic; `only` = just this one (tests) |
| `crew.js`, `rigs.js`, `rescue.js`, `drive.js` | who comes: motorbike medic, police, fire engine, tow truck, sweeper (`Unit`), ambulance with stretcher (`rescue`), the driver of all of them (`Driver`) |
| `heat.js`, `police.js` | witnesses, five levels, patrols, arrest |

## How an accident goes
`Whims.start` makes a driver blind, late or rash for some seconds; the crash itself is physics. The message `crash` of cars.js opens a pile (`bang`), a car that hits somebody on foot does it through `knock` (also when it is the player). Drivers get out, injuries come from the impact, somebody calls (`calls`), the units drive in from out of sight, cars that can drive leave first, lanes with something on them are closed (`flow`: traffic changes over in time; `pass` lets cars through one by one when there is no other lane), the tow truck takes the rest, `close` tidies up.

## Rules worth keeping
- Words to somebody always through `C.line(p, kind, to, {must, loud})` (recorded kinds) or `C.tell(p, text)`; `C.remark(kind, x, z, r)` lets somebody nearby comment.
- Nothing is chosen from a list by chance: cause, impulse, part, kind. No gore, no open wounds.
- Somebody who belongs to a scene has `state 'scene'`, `p.pile`, `p.onRoad`; after it `free(p)`.
- A car of an accident has `c.piled = Q`; cars.js leaves it more room.

## Tests
`tools/test/live.mjs <port> 'manual&q=low'`, then `node tools/test/crash.mjs <port> [--from --to --minutes --out --pics --only]`: thirty accidents with the game's own trigger; `--sum=file` prints the table.
