# Eating out (and later the hero's home with the television)

State: every place with tables outside (`g.dining.at`: building unit -> tables) is a working house as soon as the player is within 34 m; nothing is written by hand per restaurant. Home and television do not exist yet.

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
