# Missions, phone, large map, saving

Files: `game/js/missions/*` (engine), `game/data/missions/*` (stories, people, places, texts), `game/js/ui/phone.js`, `game/js/ui/map2d.js`, `game/css/missions.css`, `tools/test/play.js` (plays missions by itself).

## How it hangs together
* `engine.js` `Missions` = `game.missions`: what is open, who waits where (`doors`), `start(id)`, win, lose, retry, give up, money, messages, music. `main.js` calls `early` (keys), `pre` (physics step), `update` (last system), `late` (camera), `hint`, `blips`, `done`.
* `run.js` `Run` = the mission being played (`missions.run`): people and vehicles `A`, flags `F`, meters `X`, checkpoint, `at(name)`, `spawn`, `drop`, `ring`, `way`, `fail(text)`.
* `steps.js` = the rules of every kind of step: go enter leave talk scene call say wait do pick collect carry follow chase lose race photo fight rally evening beat tow.
* `actors.js`: `Actor` (people: go, follow, act, pose, board, leave), `Ride` (vehicles with cargo and passengers), `Pilot` (computer driver). `nav.js` ways on foot and by car, `scene.js` cameras and spoken lines, `photo.js` camera, `marks.js` rings and arrows, `props.js` things of the story, `panel.js` everything on the screen, `save.js`.

## Writing a mission
One object in `data/missions/`, listed in `chapter1.js`: `id title sub who at invite pay hours weather bonus steps end`. Copy `ch1_first.js`. Every step has `k` (kind) and may have `goal say time spawn drop set meter fx after if cp hours weather music cars`. `cp:{ at | in, put }` = checkpoint; after a failure all `spawn drop set meter fx` of the steps before it are done again. Spoken lines are `['mazal', 'עברית', 'English']`, 'me' = the player, who is always addressed without gender. Places by name in `places.js` ([x, z, direction, height], z = -north).

## For other systems
* `game.missions.busy` = a mission runs. `game.missions.start(id)`; event `mission {id, ok}`.
* Phone: `missions.phone.add({ k, color, icon, t:{he,en}, f(phone) })` one more application, `phone.push({ title, sub, text, none, list:[{t,s,r,col,f}] })` a page, `phone.ring(who, f)`, `phone.hang()`, `phone.note(who, text)`; who = name in `cast.js` or `{he,en,col}`.
* `missions.sms(who, {he,en}, { m: mission id })`, `missions.pay(amount, {he,en})` (money with an entry in the bank), `missions.lead({x,z}, key)` way on the small map.
* Saving: own plain data under an own key of `missions.save.d`, then `missions.save.write()`; `write({ home:true })` adds notes to the saved place, after a start `game.on('spawn', at => …)` gets it.
* Being knocked out or arrested: call `missions.onDown('wasted' | 'busted')`; `true` = the mission takes care of the player.

## Testing
`node tools/test/live.mjs 8810 'manual&q=low'`, then `curl localhost:8810/js --data-binary @tools/test/play.js`, `curl localhost:8810/js -d '__bot.go("first")'` and `-d '__bot.on(900)'` until it says `end`. The script uses the player's keys; it teleports only to shorten long ways.
