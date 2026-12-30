# Missions, phone, large map, saving

Files: `game/js/missions/*` (engine), `game/data/missions/*` (stories, people, places, texts), `game/js/ui/phone.js`, `game/js/ui/map2d.js`, `game/css/missions.css`, `tools/test/play.js` (plays missions by itself).

## State on 30 Dec, 21:40 UTC
Merged with `work/join` 484c5bc (quarters, institutions, home, marches). Open for players (`CHAPTER1`): first, sound, frames, generator, pulse. By name only (`DRAFT`): switch, heat (`game.missions.start('heat')`).
Quarters: a retry or a checkpoint far away stays under the black screen until the city there has loaded (`cover(f, at)`, `Run.spot`); a thing of a mission (`Thing`) that was put where nothing was loaded yet finds the ground later (`air`); people do that by themselves when somebody comes near, vehicles through `cars.rescue`.

## How it hangs together
* `engine.js` `Missions` = `game.missions`: what is open, who waits where (`doors`), `start(id)`, win, lose, retry, give up, money, messages, music. `main.js` calls `early` (keys), `pre` (physics step), `update` (last system), `late` (camera), `hint`, `blips`, `done`.
* `run.js` `Run` = the mission being played (`missions.run`): people and vehicles `A`, flags `F`, meters `X`, checkpoint, `at(name)`, `spawn`, `drop`, `ring`, `way`, `fail(text)`.
* `steps.js` = the rules of every kind of step: go enter leave talk scene call say wait do pick collect carry follow chase lose race photo fight rally evening beat tow.
* `actors.js`: `Actor` (people: go, follow, act, pose, board, leave), `Ride` (vehicles with cargo and passengers), `Pilot` (computer driver). `nav.js` ways on foot and by car, `scene.js` cameras and spoken lines, `photo.js` camera, `marks.js` rings, arrows and `Trail` (chevrons on the road along `g.route`: always for somebody who has finished no mission yet, else nine seconds for a new goal, and when somebody goes the wrong way or stands still), `props.js` things of the story, `panel.js` everything on the screen, `save.js`.

## Writing a mission
One object in `data/missions/`, listed in `chapter1.js` (`DRAFT` there = start by name only, offered to nobody, until the test driver has finished it three times): `id title sub who at invite pay hours weather bonus steps end`. Copy `ch1_first.js`. Every step has `k` (kind) and may have `goal say time spawn drop free set meter fx after if cp hours weather music cars`. `drop` takes somebody or something away at once (only where nobody can see it), `free` lets go: people walk on as passers-by, vehicles and things stay until the player is 85 m away. `dark:1` = the step begins behind a short black-out (time passes, everybody has taken his place). `cp:{ at | in, put }` = checkpoint; after a failure all `spawn drop set meter fx` of the steps before it are done again. Spoken lines are `['mazal', 'עברית', 'English']`, 'me' = the player, who is always addressed without gender. `tale:[[he, en], ...]` = what strangers tell each other after the mission (goes into `g.overheard`; `{he|she}` = the player), `fame:[[he, en], ...]` = what passers-by say to the player himself, one every few minutes, after the newest mission. `later:{ gift:'food'|'heal'|'repair', say:[[lines], ...] }` = the host stays in the city as a friend (`Missions.pals`, `greet`): he remains where the last scene ended, later he stands at his usual place, E = a few words, at most every seven minutes something on the house. Places by name in `places.js` ([x, z, direction, height], z = -north).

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
* Lines outside of a scene go through the gate for words (`g.present.word`, `Talk.next`): whoever stands near turns to the player first; beyond nine metres he is on the phone and the subtitle says so.

* The first minute (`Missions.first`, `fresh`): a new game begins in a car a hundred metres before the kiosk, on its side of Kaplan; a goal line says where to, the chevrons show it, a ring on the road before the kiosk (`road` of the mission) shows where to stop and get out, then the view turns to the kiosk and the line says "talk to Savta Mazal".
* Guards (`m.guards`, filled with `G(who, reach, eyes)` in `ch1_switch.js`): `alert` when he has half seen something, `calm` when it is gone, `look` = he comes and searches instead of catching (`chances`, two per attempt, more after failures). Nobody is caught in the first two seconds of a step. `m.flops` = failures in a row at the present checkpoint: mission six sends help after the third one.

## Toolbox `kit.js`
`soft` (bar for driving gently), `Goods` (things that fall off a car), `Duo` (two loudspeakers with a point in the middle), `power` (black-out of the rally), `jump` (part of the rally programme), `group` (small groups), `patrol`, `sweep`, `search` (guards; an entry of `m.guards` may have `alert` and `calm`, called when he has half seen something and when it is gone again). `getin(m, who, car, seat)` = somebody walks round the car to his door and gets in. `m.with(key, { update(dt), gone() })` keeps something alive until the mission ends or `m.without(key)`. A choice with `free` lets the player go on driving; `hot:i` lights up one answer as a help.

## For other systems
* `game.missions.busy` = a mission runs. `game.missions.start(id)`; event `mission {id, ok}`.
* Phone: `missions.phone.add({ k, color, icon, t:{he,en}, f(phone) })` one more application, `phone.push({ title, sub, text, none, list:[{t,s,r,col,f}] })` a page, `phone.ring(who, f)`, `phone.hang()`, `phone.note(who, text)`; who = name in `cast.js` or `{he,en,col}`.
* `missions.sms(who, {he,en}, { m: mission id })`, `missions.pay(amount, {he,en})` (money with an entry in the bank), `missions.lead({x,z}, key)` way on the small map.
* Saving: own plain data under an own key of `missions.save.d`, then `missions.save.write()`; `write({ home:true })` adds notes to the saved place, after a start `game.on('spawn', at => …)` gets it.
* Being knocked out or arrested: call `missions.onDown('wasted' | 'busted')`; `true` = the mission takes care of the player.

## Testing
`node tools/test/live.mjs 8810 'manual&q=low'`, then `curl localhost:8810/js --data-binary @tools/test/play.js`, `curl localhost:8810/js -d '__bot.go("first")'` and `-d '__bot.on(900)'` until it says `end`. The script uses the player's keys; it teleports only to shorten long ways. `__bot.go(id, { bad:1, retry:9 })` drives like somebody who plays badly: late, shaky, never teleporting, falls and gets on again; every mission has to survive that.
