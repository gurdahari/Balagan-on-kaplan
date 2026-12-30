# Missions, phone, large map, saving

Files: `game/js/missions/*` (engine), `game/data/missions/*` (stories, people, places, texts), `game/js/ui/phone.js`, `game/js/ui/map2d.js`, `game/css/missions.css`, `tools/test/play.js` (plays missions by itself).

## State on 30 Dec, 13:41 UTC
* **Open:** missions one (First Shift), two (Sound Check), three (No Sides, Just Frames). Main 58acad8 is merged in. Four to seven are in `DRAFT`: four has only been started, five to seven have not been played on this state.
* Mission three was played from start to end by the test driver, calm, pictures of its key moments looked at. The driver jumps the long ways on foot, so walking through the crowd by hand has not been tried.
* Repaired on the way: a scooter whose upright body touched a wall stuck to it at full throttle (no friction on body and rider while somebody sits on it, `setRider` in `phys/bike.js`; at that wall it now covers 11 m in 3 s). The offered way back (E) did nothing, because `Missions` had two functions called `back`; it is now `again`, tested with the real key. The place to begin again is the middle of the nearest lane (`Run.lane`).
* Watchdog cases seen to work: car on its roof, dead partner, wedged vehicle with E. Not seen to work: rally in the way, no way, no progress.
* **Next step:** clumsy runs of mission one with the repairs, then missions four to seven, one after the other (`docs/SENSE.md`: companies stay together, conversations lead somewhere, a reason one can see for everything).

## How it hangs together
* `engine.js` `Missions` = `game.missions`: what is open, who waits where (`doors`), `start(id)`, win, lose, retry, give up, money, messages, music. `main.js` calls `early` (keys), `pre` (physics step), `update` (last system), `late` (camera), `hint`, `blips`, `done`.
* `run.js` `Run` = the mission being played (`missions.run`): people and vehicles `A`, flags `F`, meters `X`, checkpoint, `at(name)`, `spawn`, `drop`, `ring`, `way`, `fail(text)`.
* `steps.js` = the rules of every kind of step: go enter leave talk scene call say wait do pick collect carry follow chase lose race photo fight rally evening beat tow.
* `actors.js`: `Actor` (people: go, follow, act, pose, board, leave), `Ride` (vehicles with cargo and passengers), `Pilot` (computer driver). `nav.js` ways on foot and by car, `scene.js` cameras and spoken lines, `photo.js` camera, `marks.js` rings and arrows, `props.js` things of the story, `panel.js` everything on the screen, `save.js`.

## Writing a mission
One object in `data/missions/`, listed in `chapter1.js` (`DRAFT` there = start by name only, offered to nobody, until the test driver has finished it three times): `id title sub who at invite pay hours weather bonus steps end`. Copy `ch1_first.js`. Every step has `k` (kind) and may have `goal say time spawn drop free set meter fx after if cp hours weather music cars`. `drop` takes somebody or something away at once (only where nobody can see it), `free` lets go: people walk on as passers-by, vehicles and things stay until the player is 85 m away. `dark:1` = the step begins behind a short black-out (time passes, everybody has taken his place). `cp:{ at | in, put }` = checkpoint; after a failure all `spawn drop set meter fx` of the steps before it are done again. Spoken lines are `['mazal', 'עברית', 'English']`, 'me' = the player, who is always addressed without gender. Places by name in `places.js` ([x, z, direction, height], z = -north).

## Forgiving rules (they hold in every mission)
* `mercy`: blows cost 38 % (fights 70 %). A vehicle with `need:1` takes one third of the damage, none while nobody sits in it or in the five seconds after a breakdown; it breaks down twice (`spares`, still running) before the mission fails.
* Off the vehicle that a step asks for (`in`): clock and meters rest for up to 45 s, drivers within 30 m wait, F prefers this vehicle (`wants`), a machine that slid far away is set upright beside the player (`care`).
* Driving steps (`go`, `chase`) remember a good place every 8 s (`Run.remember`, `m.mem`): the next attempt starts there, with the bars at .6 or better.
* `chase`: the one in front slows down beyond `keep.far` and practically waits at 1.5 times that distance (`waits` = his excuses); it is lost only after 25 s beyond `lose`. When the player is ahead of him he drives on. After `max` seconds he stops waiting and drives to the end (`until`) or, without one, the chase is over; `enough` = what somebody says then, `goal2` = the new objective.
* Every failed attempt makes the step easier (`ease`, down to .52): more time, slower patrol cars, guards that look less closely, gentler bars.
* `Run.lookout` looks twice a second whether the goal can still be reached. Somebody or something the step needs is dead or gone: the mission stops at once and offers the last good place (`m_gone`). A rally begins in a mission that has none: the same after two seconds (`m_rally`). The car lies on its roof: put back on the road after three seconds. Gas without moving for five seconds, no way for four, or no progress for one minute (on foot two): the hint "E: back to the last good place" appears, and the mission goes on until it is used (`Missions.again`, costs no attempt).
* A car of a mission that waits is locked in place, whoever leans against it.
* Rally missions: the step `evening` may have `keep:[[x, z, half width, half depth, turn], ...]`, places without crowd (a lane to run along, a clear view). `stay(m)` holds the programme at the stage as long as the mission lasts.
* Nobody is sent through the army base (`nav.closed`).

## Toolbox `kit.js`
`soft` (bar for driving gently), `Goods` (things that fall off a car), `Duo` (two loudspeakers with a point in the middle), `power` (black-out of the rally), `jump` (part of the rally programme), `group` (small groups), `patrol`, `sweep` (guards; an entry of `m.guards` may have `alert` and `calm`, called when he has half seen something and when it is gone again). `m.with(key, { update(dt), gone() })` keeps something alive until the mission ends or `m.without(key)`. A choice with `free` lets the player go on driving; `hot:i` lights up one answer as a help.

## For other systems
* `game.missions.busy` = a mission runs. `game.missions.start(id)`; event `mission {id, ok}`.
* Phone: `missions.phone.add({ k, color, icon, t:{he,en}, f(phone) })` one more application, `phone.push({ title, sub, text, none, list:[{t,s,r,col,f}] })` a page, `phone.ring(who, f)`, `phone.hang()`, `phone.note(who, text)`; who = name in `cast.js` or `{he,en,col}`.
* `missions.sms(who, {he,en}, { m: mission id })`, `missions.pay(amount, {he,en})` (money with an entry in the bank), `missions.lead({x,z}, key)` way on the small map.
* Saving: own plain data under an own key of `missions.save.d`, then `missions.save.write()`; `write({ home:true })` adds notes to the saved place, after a start `game.on('spawn', at => …)` gets it.
* Being knocked out or arrested: call `missions.onDown('wasted' | 'busted')`; `true` = the mission takes care of the player.

## Testing
`node tools/test/live.mjs 8810 'manual&q=low'`, then `curl localhost:8810/js --data-binary @tools/test/play.js`, `curl localhost:8810/js -d '__bot.go("first")'` and `-d '__bot.on(900)'` until it says `end`. The script uses the player's keys; it teleports only to shorten long ways. `__bot.go(id, { bad:1, retry:9 })` drives like somebody who plays badly: late, shaky, never teleporting, falls and gets on again; every mission has to survive that.
