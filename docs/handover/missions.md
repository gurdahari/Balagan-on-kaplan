# Missions, phone, large map, saving

Files: `game/js/missions/*` (engine), `game/data/missions/*` (stories, people, places, texts), `game/js/ui/phone.js`, `game/js/ui/map2d.js`, `game/css/missions.css`, `tools/test/play.js` (plays missions by itself).

## State on 31 Dec, 05:15 UTC
Two strands run side by side, each offers one mission at a time. **Main story** (`CHAPTER1`): first, sound, frames, generator, pulse, switch, heat. It still lacks 8 "Say yes" (rally), 9 "A million people" (helicopter), 10 "The last siren". **City** (`CITY` in `city.js`, opens after `first`): `door` (courier), `flat` (viewing of a flat), `center` (kids of the Center), `sofa` (the influencer moves house), `space` (a mother keeps a parking space). All five are offered. `draft:1` in a mission = start by name only, offered to nobody, until the test driver has finished it three times: **set it before the first push of a new story** (the sofa went to `main` without it once and broke at its eighth step). After `door` the endless courier job opens (blue application in the phone).
The Center is played outside only: at the gates and on the bridge. When its inside stands, `center` can go in.
Names: a shop, restaurant or corner in a new story has to exist at that place (`tools/map/places_list.tsv`, docs/orders/real.md). The five city stories name one, Mr. Marak, Ibn Gabirol 1. The kiosk of Savta Mazal at Kaplan is invented (main story, from the beginning): the coordinator decides.
Not explained: once in about 37 deliveries the test driver stood beside his scooter for ever and did not get on. `care` in `shift.js` now makes F mean the scooter when another car is nearer, and replaces it after three seconds beside it without an offer (`m.F.bikes` counts that; not triggered in a test yet). `ten.log` of a test writes the state of the scooter at a hold-up (`BIKE`).
Quarters: a retry or a checkpoint far away stays under the black screen until the city there has loaded (`cover(f, at)`, `Run.spot`); a thing of a mission (`Thing`) that was put where nothing was loaded yet finds the ground later (`air`); people do that by themselves when somebody comes near, vehicles through `cars.rescue`.

## How it hangs together
* `engine.js` `Missions` = `game.missions`: what is open, who waits where (`doors`), `start(id)`, win, lose, retry, give up, money, messages, music. `main.js` calls `early` (keys), `pre` (physics step), `update` (last system), `late` (camera), `hint`, `blips`, `done`.
* `run.js` `Run` = the mission being played (`missions.run`): people and vehicles `A`, flags `F`, meters `X`, checkpoint, `at(name)`, `spawn`, `drop`, `ring`, `way`, `fail(text)`.
* `steps.js` = the rules of every kind of step: go enter leave talk scene call say wait do pick collect carry follow chase lose race photo fight rally evening beat tow.
* More kinds of steps, each explained above its code: `city.js` buzz (find the bell of a house), counter (order in a shop), climb (a staircase that really stands there), `shift.js` the endless job, `well.js` the staircase itself; `town.js` pass (get past somebody with the right sentence), spoil, whistle, shadow; `street.js` haul (two carry a long thing), reserve (keep a parking space with the body), flag (stop a car that goes round the block), parkin (into a space between two cars); `outing.js` sitby (a bench with a friend).
* Nobody has to guess and nobody gets stuck: `arm(m, r, from)` lets the reach grow with the seconds, `buzz` shows an arrow over the door, a hint with metres after 20 s and lights up the right bell, `counter` lets the kitchen bring it out when the front cannot be reached for 22 s.
* `feed.js` = "Balcony", the feed of the phone: every fifth of a second a small cut of the drawn picture goes into a ring (`draw`, called after drawing; it slows down by itself where that costs more than 2.5 ms); when something is worth it (`saw(kind, { sure, cap, c })`) the last six seconds become a clip with a sentence and comments that arrive minute by minute. Kinds, sentences, regulars: `data/missions/feed.js`. Six clips stay in memory, nine posts with one still picture each are saved. A finished mission is posted with its `tale` as title and its `fame` as comments. A post with more than 500 views makes three passers-by say that they saw it.
* What stays in the city: `SETS` in `data/missions/places.js` puts things at a place while the player is near; `need:'sofa'` = only after that mission, `bench` = the people of the street sit down on it.
* `outing.js` = going out with a friend from the contacts: he waits on the nearest free bench, E cracks sunflower seeds, he talks about whoever walks by at that moment (`SAY`, by what they do: phone, run, pair, dog, car, any). `soft:true` on a mission = no result panel, nothing counted.
* `actors.js`: `Actor` (people: go, follow, act, pose, board, leave), `Ride` (vehicles with cargo and passengers), `Pilot` (computer driver). `nav.js` ways on foot and by car, `scene.js` cameras and spoken lines, `photo.js` camera, `marks.js` rings, arrows and `Trail` (chevrons on the road along `g.route`: always until three missions are finished (`green`), else nine seconds for a new goal, and when somebody goes the wrong way or stands still), `props.js` things of the story, `panel.js` everything on the screen, `save.js`.

## Writing a mission
One object in `data/missions/`, listed in `chapter1.js` (`DRAFT` there = start by name only, offered to nobody, until the test driver has finished it three times): `id title sub who at invite pay hours weather bonus steps end`. Copy `ch1_first.js`. Every step has `k` (kind) and may have `goal say time spawn drop free set meter fx after if cp hours weather music cars`. `drop` takes somebody or something away at once (only where nobody can see it), `free` lets go: people walk on as passers-by, vehicles and things stay until the player is 85 m away. `dark:1` = the step begins behind a short black-out (time passes, everybody has taken his place). `cp:{ at | in, put }` = checkpoint; after a failure all `spawn drop set meter fx` of the steps before it are done again. `say` is spoken when the step begins; lines at other moments of a step need another name (`tells`). Spoken lines are `['mazal', 'עברית', 'English']`, 'me' = the player, who is always addressed without gender. `tale:[[he, en], ...]` = what strangers tell each other after the mission (goes into `g.overheard`; `{he|she}` = the player), `fame:[[he, en], ...]` = what passers-by say to the player himself, one every few minutes, after the newest mission. `later:{ gift:'food'|'heal'|'repair', say:[[lines], ...] }` = the host stays in the city as a friend (`Missions.pals`, `greet`): he remains where the last scene ended, later he stands at his usual place, E = a few words, at most every seven minutes something on the house. Places by name in `places.js` ([x, z, direction, height], z = -north).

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

* What a finished mission leaves behind: `tale` (two sentences for strangers in the street, `g.overheard`), `fame` (what passers-by say to the player), `later` (what the friend says, gift), and in `data/missions/after.js` a letter for the mailbox, a line for the television's running text and `twist` = how the story is told wrong (words of `tale` that change in both languages). `CALL` there = the friend's call after mission one: she lays the way home if asked to. The home stands on the small map.
* The way shown to a driver (`nav.show`): no turning on the spot (`graph.turn` makes sharp turns dear), small one-way streets backwards when that saves 250 m (`graph.back`, for players only), straight across a big junction instead of round its islands (`cut`), the service lane beside when the way would be three times as long as the distance.
* Age, hair, beard and build of the cast: `look` in `cast.js`, words of `actors/looks.js`.
* The first minute (`Missions.first`, `fresh`): a new game begins in a car a hundred metres before the kiosk, on its side of Kaplan; a goal line says where to, the chevrons show it, a ring on the road before the kiosk (`road` of the mission) shows where to stop and get out, then the view turns to the kiosk and the line says "talk to Savta Mazal".
* Guards (`m.guards`, filled with `G(who, reach, eyes)` in `ch1_switch.js`): `alert` when he has half seen something, `calm` when it is gone, `look` = he comes and searches instead of catching (`chances`, two per attempt, more after failures). Nobody is caught in the first two seconds of a step. `m.flops` = failures in a row at the present checkpoint: mission six sends help after the third one.

## Toolbox `kit.js`
`soft` (bar for driving gently), `Goods` (things that fall off a car), `Duo` (two loudspeakers with a point in the middle), `power` (black-out of the rally), `jump` (part of the rally programme), `group` (small groups), `patrol`, `sweep`, `search` (guards; an entry of `m.guards` may have `alert` and `calm`, called when he has half seen something and when it is gone again). `getin(m, who, car, seat)` = somebody walks round the car to his door and gets in. `m.with(key, { update(dt), gone() })` keeps something alive until the mission ends or `m.without(key)`. A choice with `free` lets the player go on driving; `hot:i` lights up one answer as a help.

## For other systems
* `game.missions.busy` = a mission runs. `game.missions.start(id)`; event `mission {id, ok}`.
* Phone: `missions.phone.add({ k, color, icon, t:{he,en}, f(phone) })` one more application, `phone.push({ title, sub, text, none, clip:f(element), list:[{t,s,r,col,th,f}] })` a page, `phone.ring(who, f)`, `phone.hang()`, `phone.note(who, text)`; who = name in `cast.js` or `{he,en,col}`.
* Something worth a clip: `missions.feed.saw('dance')`, with a sentence of your own `saw('self', { sure:1, cap:[he, en], c:[[who, he, en]] })`.
* `missions.sms(who, {he,en}, { m: mission id })`, `missions.pay(amount, {he,en})` (money with an entry in the bank), `missions.lead({x,z}, key)` way on the small map.
* Saving: own plain data under an own key of `missions.save.d`, then `missions.save.write()`; `write({ home:true })` adds notes to the saved place, after a start `game.on('spawn', at => …)` gets it.
* Being knocked out or arrested: call `missions.onDown('wasted' | 'busted')`; `true` = the mission takes care of the player.

## Testing
`node tools/test/live.mjs 8810 'manual&q=low'`, then `curl localhost:8810/js --data-binary @tools/test/play.js`, `curl localhost:8810/js -d '__bot.go("first")'` and `-d '__bot.on(900)'` until it says `end`. The script uses the player's keys; it teleports only to shorten long ways. `__bot.go(id, { bad:1, retry:9 })` drives like somebody who plays badly: late, shaky, never teleporting, falls and gets on again; every mission has to survive that. `wrong:1` = he also gives a wrong answer first. The same with the game without pictures (`tools/test/nogl.mjs`), five times faster; take `TypeTown` out of `game.sys` there, it costs most of the time.
Saved and loaded: at a checkpoint copy `missions.save.d`, leave the mission, put the copy back, `missions.goOn()`.

## The forty lines that carry the story, in order of weight
Mission, speaker (key in `cast.js`), line as it stands in the data. The task and the turn of every mission come first, mission one before all others because everybody hears it. Lines of `me` are left out: the hero stays silent text.
1. first, mazal: השליח שלי ברח עם הטחינה, והערב כל קפלן רעב. שני הצדדים.
2. first, mazal: ברור שהוא ריק. שלושים שנה גדי שולח אליי גנבים, ושלושים שנה אני רק מחליפה פתק.
3. first, mazal: סוף סוף. פנים שאפשר לסמוך עליהן, פחות או יותר. ידיים נקיות?
4. first, mazal: פלאפל נשאר חם שתי דקות. אחרי זה הוא כדור פטאנק.
5. first, mazal: וכלל ברזל: לא שואלים לקוח למי הוא מצביע. שואלים רק עם חריף או בלי.
6. first, rafi: כמון... כוסברה... שלושה עשר גרם... ומה זה, פתק? ״המתכון של מזל״?!
7. first, rafi: עכשיו הוא חלק מהעתיד שלי! גדי, אני בדרך!
8. first, mazal: הפתק שלי?! כדי להגיע לעזריאלי הוא חייב לעבור לידי. רק לדחוף אותו לכיוון שלי, אני כבר אסתדר.
9. first, mazal: לטגן טרי, ולהגיש לכולם. בוא, חמוד, לשבת. גם מרגלים צריכים לאכול.
10. call, shaked: בתל אביב? עוד לפני שזה נגמר. ויש גם בית, למי ששכח: ליד הבימה, קומה שלישית, בלי מעלית. לסמן את הדרך?
11. sound, moti: הערב הזמינו אצלי סטריאו, בקפלן. צריך להעמיס, לנסוע כמו עם עוגת קצפת, ולהעמיד.
12. sound, moti: רגע, רגע. זה מוטי, מהטלפון. לשירה הולכת רק שולה. יפה עוברת את הכביש, ליאיר עם התוף.
13. sound, moti: עשרים שנה אני בהגברה. צד אחד לבד זה רעש. שני צדדים, זה כבר מוזיקה.
14. frames, dubi: את מה שכולם מסתכלים עליו. ואז להסתובב. התמונה הטובה תמיד מאחורי הגב.
15. frames, dubi: אין במה. אין הגברה. ותראו מה הם עושים... לא לזוז. לצלם.
16. generator, moti: הערב יש לי שתי במות בקפלן, אחת מכל צד, וגנרטור אחד. כלומר היה.
17. generator, moti: יש רק בעיה אחת. הוא מחזיק מיקרופון אחד. שניים ביחד, הנתיך קופץ.
18. pulse, roni: שמתם לב? כשהם רבים, הדופק יורד. כשיש שקט, הוא עולה. אז רק לא שקט. לזרוק להם נושאים, אני עם המוניטור.
19. pulse, hana: היו לך ידיים קרות. לקחתי את זה ממך עוד בקפלן. כל הדרך זה הלב שלי, טיפש.
20. switch, samira: שתי הזמנות, אותו יום, אותו גודל. והעובד שלי הדביק את הכתובות הפוך.
21. switch, samira: הזמינו מאותו אתר. תבנית מספר שבע: ״רק אנחנו מאחדים״. יש גם בוורוד, לוועדי בתים.
22. heat, rita: סדאן כסופה, על המדרכה מול שרונה, מהצהריים. שני המחנות התקשרו להתלונן. אותו משפט בדיוק: ״זה בטח שלהם״.
23. heat, gabi: כי זו השינה הכי טובה שהייתה לי בארבע שנים. שם יש שני מחנות עם תופים. כאן יש מנוע ושתיקה.
24. heat, rita: גבי?! לא להעיר אותו! הוא לא ישן לילה שלם מאז ינואר 2023!
25. first, dor: אותו דגל אני מוכר לשני הצדדים. חצי מנופפים ביד ימין, חצי ביד שמאל. ספק אחד.
26. first, yair: עם חריף, ברור. ואם עוברים ליד דוכן הדגלים, לא מילה לדור. הוא חושב שאני מזמין סושי.
27. sound, moti: מצוין. תכירו: זאת שולה, וזאת יפה. שני רמקולים, עשרים שנה ביחד, אף פעם לא נפרדו ללילה.
28. sound, moti: סטריאו זה שני צדדים. יש פה שני צדדים. איפה הבעיה?
29. sound, shira: שיהיה ברור: אנחנו לא ביחד. אנחנו רק עומדים באותו מקום.
30. sound, yair: בדיוק. במקרה. באותו קצב.
31. frames, dubi: ארבעים שנה אני מצלם את הרחוב הזה. השלטים מתחלפים. הנעליים אותן נעליים.
32. frames, dubi: הם סוחבים את הגנרטור?! רגע... מי מחובר לגנרטור?
33. frames, dubi: האחים טנדר. עמוד ראשון. הכותרת כבר מוכנה: ״הכוח בידי העם״.
34. generator, moti: הנה המפתח. זה האוטו של אחותי. קוראים לה תקווה.
35. generator, tomer: הוא לקח אותו ב־2019, ״לחמש דקות״. בחמש הדקות האלה היו שש מערכות בחירות.
36. generator, moti: היסטוריה. שבעים ושמונה שנים חיכינו לזה, וכל מה שהיה צריך זה נתיך חלש.
37. pulse, shimon: איזה חזה? זאת הייתה שווארמה! תסתכלו עליה!
38. pulse, cop: שני הצדדים. כל צד מוחה נגד החסימה של הצד השני.
39. switch, samira: צריך להחליף. בשקט, בלי שאף סדרן ישים לב. ובלי להציץ!
40. switch, ofer: ברור. אנחנו שומרים שלא יוציאו. מי ישמור שלא יכניסו?
