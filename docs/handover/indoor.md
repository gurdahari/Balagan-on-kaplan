# Eating out, and the hero's home with the television

State: every place with tables outside (`g.dining.at`: building unit -> tables) is a working house as soon as the player is within 34 m; nothing is written by hand per restaurant. The hero's home with the television: second half of this page.

| File | What |
|---|---|
| `js/world/dining.js` | the tables: position, model, seats (`tb`), bare version without painted meals, parasols, free ground |
| `js/life/house.js` | `House` = one place with a waiter (errands with priorities, ways round the tables: A* on a 25 cm grid), `Tab` = one table and the plates on it, `Party` = guests: read, order, eat, talk, pay, go |
| `js/life/table.js` | `Eating` (`g.eat`) = the player: host, booking, bribe, bar, menu, bites, sips, waiter talk, neighbours, politics, friend, bill, split, washing up, running away, debts, drunkenness |
| `js/life/dishes.js` | the food as geometry with bites; one mesh per table (`Board`), one per moving plate (`Served`) |
| `js/ui/card.js`, `css/dining.css` | menu, bill and short questions |
| `data/menu.js` | 118 dishes with prices, 19 kinds of kitchens, texts, 194 lines (`data/dialogue/table.js` hands them to the voices) |

**Numbers.** Houses awake at the same time: 2 / 3 / 4 / 6 (low to ultra). A guest's evening takes about 90 to 150 s, the kitchen 10 to 18 s for the player. Table for the player when all are taken: the guests who are nearly done get up (20 to 40 s).

**The action key.** `g.eat` stands in `g.life.first` (`js/life/reach.js`): `hint()`, `input(I)`, `acts()` (its lines in the wheel), `sits()` = the player sits at a table and the key belongs to it, `modal()` = a menu, a bill or a question is open and takes all keys (Escape closes it).

**For others.** `g.eat.feed(hp)`, `drink(strength)`, `togo(kind, person)`, `house(unit)` with `tabs`, `p` (waiter), `best(n)`, `visit(tab, f)`, `job(k, steps)`. A guest or waiter in use has `p.own = 'life'`. Everything that happens is one `g.emit('event', {kind, how, ...})`: `kind` is a word the minds know (`MEANS` in `table.js`), `how` my own: order, chat, complain, compliment, spill, drunk, stumble, share, toast, argue, quarrel, peace, tip, no_tip, bill_fight, unpaid, dash, paid_debt, bribe, booking, no_show, join. Saved in `save.d.indoor`: bookings, debts, day, meals.

**Tests.** `node tools/test/tables.mjs <kind> <seed> [-v]` plays four evenings (pay, split, wash up, run) without a browser in a few seconds and lists what went wrong. `tools/test/scripts/table.js` does the same with keys in the real game (`EVE.all(place, how)`).

**Prices of December 2026** (dishes usual for the kind of place, never the menu of a real one; the card says so): hummus 30-46 (maariv.co.il/economy/tech/article-1372378), beer 34, main course 68-138, cocktail 49 (ynetnews.com/food/article/rk900bscm11g), ramen 60-65 (timeout.co.il, best value restaurants in Tel Aviv), breakfast 40-70, business lunch about 108 (expatistan.com, daily menu Tel Aviv). From 12 to 17 h the cheapest starter with every main course is free (business lunch).

**Open.** New guests are passers-by within 17 m (`House.invite`) or appear at tables out of view (`people.dine`): a terrace that empties while the player looks at it can stay empty for a while. The queue at the waiter gets long in places with five full tables (food for guests up to a minute). Rooms: `House` knows only the terrace; an inside with tables needs `tables`, `door` and free ground in the same form. Some places that are open show a closed roller shutter (`shop_shutter` in `buildings.js`, when a glass front has no space), for example place 0 of Ibn Gabirol.

## The hero's home

| File | What |
|---|---|
| `js/world/flat.js` | geometry in "house space" (x right seen from the street, y up from the pavement, z towards the street, 0 = middle of the entrance): stairwell, living room, bedroom, bathroom, balcony; uses furniture and shapes of `rooms/` |
| `js/world/home.js` | `Home` (`g.home`): builds stairs and flat in slices when somebody comes near, doors, lamps, light, sound zones, the screen; `spot` = 'stairs', 'flat', 'balcony' or null; `of(cell, x, y, z)` and `pt(x, y, z)` give world points |
| `js/life/athome.js` | `AtHome` (`g.home.at`): everything one does there; saved as `save.d.home` (`d`) |
| `js/ui/tv.js` | the programme: `Desk` (stories from the event bus, with photograph), `Chan` (queue of beats per channel, runs on although nobody looks), `TV` (director: which figure, camera, board) |
| `js/ui/tvstage.js`, `tvsets.js`, `tvboard.js` | small stage with up to five figures (512 x 288, 12 pictures a second), eleven sets, lettering and boards |
| `js/audio/tune.js` | small sounds and jingles made on the spot |
| `data/home.js`, `data/tv.js`, `data/dialogue/home.js`, `data/dialogue/tv.js` | texts, channels, figures; 133 and 311 lines for the voices |

**A new line for the television:** id = show _ round _ number + letter of the speaker (`dk_crash_2r`); all lines of a round are said in order, `open` and `close` are alternatives, `era` in the options limits a line. A new round `dk_<kind>` needs an entry in `STORY` (weight, headline), an event kind in `FROM` (`tv.js`) and, when `data/press.js` has no headline of that kind, one in `HEADS` (`data/tv.js`). `sober:1` = no joke before or after it. Real events only from `docs/PLAN.md`, in `ARCHIVE`.

**Pictures of the news:** 0.3 s after a deed the last picture of the game is copied (384 x 216, ring of eight, not saved); a story without one shows the map. While a rally runs, `TV.lens` draws the town with a second camera from the bridge over Kaplan (4 a second, 2 at `low`).

**For others:** `g.home.tv.desk.story(kind, x, z, mine)` puts something on the evening news; `g.home.at.bell(kind)` sends a visitor to the intercom; a new letter is an entry in `LETTERS` (`data/home.js`), `g.home.at.d.q.push({ k:kind })` lets it come next morning.

**People on television** wear a look of their own (`look` in `WHO`, words of `actors/looks.js`: hair, beard, age, grey, bald, belly ...), so one figure can be three persons. The stage has its own small shader for figures (`SKIN` in `tvstage.js`): when the layout of an instance in `bodies.js` or the parts of a head change, `N`, `NAMES`, `SKIN` and `mouth()` must follow.

**Stairwell.** By day it lives from the pierced wall on every landing and a window of frosted glass above every half landing (`pane`, `frosted`, `yard` in `flat.js`: `yard` adds the daylight of openings in the back wall, which `Shape.light` does not know). In the dark `AtHome.minute()` rules: a switch glows on every floor (E), the light comes on by itself when the hero comes in from the street or has climbed 1.1 m without it, also for a visitor on his way up; after 60 seconds it clicks off and whoever stands there says something (`hm_dark`, `vs_dark`).

**Sofa and bed.** `P.sit.s.view` replaces the place the camera turns round (`o`: height, arm, angle); `g.home.at.near` = close to the screen or across the room (C). The rig looks 0.18 m below the height it is given. E changes the channel, moving gets up: `life.input(dt, sits)` tells `reach.js` that the hero sits only where one of `life.first` owns the key (`sits()`: table, sofa, bed, balcony chair); everywhere else a tap on E still gets up.

**Tests** (page with `?manual`): `game.home.want = true; game.run(200)` builds the flat from afar; `game.home.at.sit(0)` sits down, `game.home.tv.power(true, true)`, `game.home.tv.go(3)`. `game.run()` draws nothing: call `game.see()` before something is photographed. The clock stands still in `game.run()`, it runs in the real loop.

**Numbers (low, 30 Dec).** From outside the house adds 5 draw calls and 4,200 triangles while its parts are loaded; inside 11 calls and 19,800 triangles; a picture of the television 2 to 7 calls and at most 18,000 triangles, 12 a second; the live camera with a full rally 216 calls and 3.1 million triangles, at most twice a second. Memory of the page unchanged after ten minutes of television in both eras (11 channels, 55 s each, no error).

**News rules.** A person hit by a car (`hit`) and a death are `sober` (1, 2): plain words, no photograph, first in the programme, nobody is asked anything, the hero makes no remark; after a death the bulletin holds no funny item at all. Two cars and a wall get different headlines (`what:'car'` of the event). Pictures of other people's deeds only when they happen within 45 m and the camera looks that way.

**Open.** The recordings (all lines still use the replacement voice). Friends other than Shaked do not come up. No second flat: another one needs its own `flat.js` plan and a second `Home`. The hero cannot cook more than shakshuka.
