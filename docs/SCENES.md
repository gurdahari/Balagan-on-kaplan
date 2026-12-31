# Street scenes: how they work and how to write one
Little plays of real life in Tel Aviv near the player: no marker, no mission. They happen whether the player reacts or not; who steps in changes the end, and people remember it.

* `game/data/scenes/*.js` the scenes, plain data: `love quarrels work trouble joy absurd rally` (`index.js` collects them). A new scene = one more object in one of these lists, about twenty lines, no code.
* `game/js/life/director.js` chooses a scene that fits hour, weekday, weather and era, finds a place near the player, casts it, runs it, remembers it. `stage.js` finds places and bodies, `actor.js` is one person of a scene, `script.js` turns the text into steps and hands all lines to the dialogue index, so that they are recorded with the others.
* `node tools/test/scenes.mjs` checks the structure (roles, verbs, blocks, ends), `--list` prints the table below. `node tools/dialogue/check.mjs` checks the texts. `tools/test/scripts/scenes.js` plays them in the running game, see the end.

## A scene
```js
{ id:'keys_drain', name:['מגנט בכיס','A magnet in the pocket'], w:3, at:'kerb', when:{ hours:[8, 25] }, kind:'found',
  cast:{ a:{ who:'resident', sex:'any', age:'young', at:[-.4, -.1], hand:'keys', to:'b', mood:.5 }, b:{ who:'grandpa', sex:'m', age:'old', far:true, to:'a' } },
  play:{ start:['wait .8', 'a lose keys', ['a','לא. לא, לא, לא.',"No. No, no, no."], 'b go a 1.2', ['b','מה נפל?',"What fell?"]],
         archive:[['b','רגע. אלה שלי!',"Wait. These are mine!",{ shout:true }], 'end archive'],
         gum:[['a','יש לך מסטיק?',"Have you got gum?",{ to:'me' }], 'end gum'] },
  can:[['a','gum','להציע מסטיק על שרוך','Suggest chewing gum on a shoelace',{ say:['אפשר מסטיק על שרוך.',"Try gum on a shoelace."] }]],
  ends:{ archive:{}, gum:{ like:{ a:.7 }, later:{ a:['המפתחות עדיין דביקים!',"The keys are still sticky!"] } } } }
```
**Top:** `w` how often (3 usual, 1 rare) · `at` kinds of place, any of: `cafe bar food` (terrace, with seats), `bench stop door shop pavement kerb car ebike square park rally` · `unit` kinds of shop (`bakery kiosk grocery` ...) · `when:{ hours:[from, to over 24], days:[0..6], rain, era, rally:true | anywhere }` · `dist:[near, far]` metres from the player, `near` = starts when the player is so close (21) · `room` free circle · `high:9` the house is at least so high · `set:{ thing:[side, out, turn, height] }` things that stand there (the scene then begins out of sight) · `rope` · `ties:[['a','b','couple',.8]]` · `kind`, `k` the event told on the bus if the script tells none.
**Places** have a frame: `side` along the wall, `out` away from it, in metres; turn 0 looks out. At a kerb and at a car keep `out` below 0.
**Cast:** `who` = persona of `dialogue/cast.js` (voice) · `sex:'m' 'f' 'any' '!a' '=a'` · `age`, `look` (tags of the bodies), `av` one body, `tint` · `at:[side, out, turn]` or `sit:0` · `pose` what the body does when nothing is said, `hand:'thing'` (`lh` = left), `wear:{ head, back, chest }` · `far:true` comes later: sets out in time, waits ten metres off for the cue; with `inside:true` through the door · `to` whom he talks to and looks at · `mood` 0 calm to 1 furious (chooses gestures) · `voice:'a'` = only heard, from the phone of a; `voice:[side, height]` = a neighbour upstairs.
**Lines:** `[role, 'עברית', "English", { to, mood, shout, any, do:'motion', over, w }]`; role `me` = the player, `*` = a bystander. The rules of the text are those of `docs/DIALOGUE.md`.
**Steps** (a word, then what it needs; `&` at the end = do not wait for it; `a+b` = both):
* person: `do clip s` `pose clip` `arms clip` `freeze clip t` `go b 1.1` / `go 2,.5` `run` `back` `flee 28` `in` (into the house) `leave` / `leave run` `sit` `stand` `look b s` `face b` `hold thing` `lose thing` `drop thing` `pick thing else` `throw thing b` `bin thing` `give thing b` `grab thing b` `pair b hug_long` (two bodies, partner first) `shove b` `fight b s` `fall` `rise` `follow b` `mood .6`
* bystanders: `* watch 3 12` = three people for twelve seconds; also `film laugh clap talk side shock dance phone police`
* stage: `wait 2` `near 7` `event kind k who whom what` `sound name role` `pay 20 else` `earn 20` `hand thing a` (the player gives it back) `slide thing side,out,height s` `swap a b` `gone thing` `down thing side,out height` `end name` `> block` `?close block` (`rain night rally seen close car friday bin`, `!` = not, or a chance like `?.4`)
* `['ask','a','he',"en",[['הציון','Label','block',[sayHe, sayEn]]],{ s:9, no:'block' }]` = a question to the player.
A block that does not end flows into the next one.
**The player:** `can:[[role(s), block, label he, en, { say, do, in:'block', has:'loose thing', best, stay }]]` shows on E and in the wheel, only while everybody it needs is there. `on:{ kind, mean, film, police, or one verb of data/life.js, back }` = general deeds (hug, insult, photo ...; `back` = gives back what belongs to that person). `felled:{ t:'block' }` = goes on when the player brings t down.
**Ends:** `like:{ a:.5 }` what they think of the player afterwards; `later:{ a:[he, en] }` = this person comes by some scenes later and says so.

## What the director takes care of
Nobody appears before the player's eyes: bodies are placed out of sight, passers-by are taken, or somebody comes round a corner or out of a door. Nobody stands on the road. Out of the player's sight they walk faster. A scene begins when the player can see it (or is within 7 m) and the person who opens it is there; before that it is given up without a word when he walks away. While somebody speaks in a scene, other talk within 12 m waits. Two scenes are at least 34 m apart; no scene comes back within an hour of real time nor within the last thirty. `low` allows one scene (and one everyday scene, `stay:true`) at a time. A shot, a crash, a blow or a player who walks away breaks a scene off: everybody goes on living as a passer-by. During missions and in houses it waits. Every scene sends at least one `event` with `scene:id`; `g.on('scene', ({ id, end, touched }) => ...)` tells the end.
For missions and tests: `g.scenes.force(id, { r:[8, 30], place })`.

## Checking
`node tools/test/live.mjs 8816 'manual&q=low'`, then send `tools/test/scripts/scenes.js` to `/js`. `T.report('id,id', { hard:true })` plays every choice, reaction and answer, then a player who leaves and a shot; it names ends never reached and people never given back. `T.play(4)` = the director alone while the player strolls: what came, how it ended, what it cost. `T.show(id, { b:'block', i:3 })` = a camera at eye height for a picture. `T.real(id, { b:'block', i:3, r:2.4, side:.4 })` = the same as the player sees it, with bubbles (then `/shot`). `T.names()` = motions and things that scenes name and the game does not have (sounds: `tools/test/scenes.mjs`). In the quick tests the physics stand still, so whoever falls is only seen lying after `game.run`.

## List
67 scenes, 1453 lines (30 Dec 2026). Each one was played by script to every end with every choice, reaction and answer, then with a player who leaves in the middle and with a shot: no error, nobody left behind.

| id | name | where and when | the player can | ends |
|---|---|---|---|---|
| `stood_up` | Stood up | cafe bar; 17-24 h | Sit down for a moment and listen; Say you saw their date coming; Ask if the chair is free; reacts to: kind | gift, bin, chair, kind |
| `two_dates` | Two dates, one Daniel | cafe bar; 18-1 h | Tell them what you saw; Warn him | wine, warned |
| `voice_note` | A voice message | bench; 9-1 h, dry | Give advice; Ask them to turn it down; reacts to: kind | sent, onion |
| `proposal` | A proposal | square park pavement; 11-24 h, dry | Shout: say yes!; Tell them to get up; reacts to: film | think, yes |
| `dog_custody` | Custody of the dog | bench pavement park; 8-23 h, dry | Give a ruling; Ask who wanted a dog in the first place | friday, winter, cat |
| `wrong_photo` | Not the one in the picture | cafe bar; 17-1 h | Say that you are Noam; Say what everybody thinks | stay, gone |
| `rain_makeup` | Making up in the rain | stop pavement kerb; rain | Offer to share the umbrella; Say there is another bus | dry |
| `ghosted` | I thought you were dead | pavement square kerb; 9-1 h | Take sides | back, sorry |
| `old_flame` | Ruti from the trip to Eilat | bench; 8-19 h, dry | Offer to take their picture; reacts to: film | sit, photo |
| `flowers_wrong` | I know what I did | door; 10-21 h | Buy them the bouquet (₪80); Advise him to apologise for everything | even, kept |
| `breakup_rent` | Splitting up slowly | bench; 10-1 h, dry, 2026 | Ask why they are splitting up at all; Say that you need a room | lease, album, team |
| `full_stop` | Fine, full stop | cafe bar; 10-1 h | Say that a full stop means the end; Suggest that he just likes grammar | exclamation, blocked, grammar |
| `parking_guard` | She holds the space | kerb; 8-23 h | Stand next to her; Send him round the corner | mum, son, corner |
| `one_minute` | Only a minute | car; 9-19 h, So-Th | Vouch for him; Pay the ticket for him (₪250); Praise the inspector | paper, witness, paid, praise |
| `oat_milk` | The last oat milk | shop (grocery market greens health kiosk); 8-21 h | Suggest sharing it; Mention that there is regular milk | spilled, united, morning |
| `just_a_question` | Only a question | shop (bakery); 8-19 h | Ask them to let him go first; Claim that you were first | queue, thirty, space |
| `no_dog` | I have no dog | pavement park; 7-24 h | Call the dog; Hand over a bag | picked, bag |
| `zuz` | Move | ebike; 8-23 h, 2026 | Move the scooter; Suggest that he rides it | pushed, lifted |
| `rent_rise` | It is the market | door; 9-21 h, not Sa, 2026 | Pretend to be a city inspector; Offer more | mum, city, bid |
| `bill_split` | Splitting the bill | food cafe bar; 12-1 h | Add the seven shekels; Suggest splitting it equally | week, seven, three |
| `granny_sofa` | Grandma's sofa | bench; 9-22 h, dry | Offer to carry the sofa | alive, mover |
| `drip` | It drips | door; 8-23 h | Suggest a bucket; Shout up about a pipe | sport, bucket, scam |
| `brothers` | Two brothers | bench square stop pavement; 9-1 h, dry | Say that he is right; Say that he is right; Ask what their mother would say | smoke |
| `on_speaker` | Mum on speaker | stop bench; 7-23 h | Testify that she has eaten | friday, all |
| `taxi_route` | Via Bat Yam | kerb; 8-2 h | Suggest a compromise | sequel, half |
| `doughnut` | The dough slept for twenty hours | shop (bakery); 8-21 h, 2026 | Ask for her recipe; Buy two, one for her (₪76) | allright, treat, hired |
| `puddle` | Puddle crossing | kerb; 7-22 h, rain | Pay for both of you (₪10); Tell her about a dry crossing | season, dry, branch |
| `fired_email` | Exciting news | bench; 9-20 h, So-Th, dry | Offer a job; Encourage a review; reacts to: kind | light, falafel, review, kind |
| `startup_closes` | Three weeks left | cafe; 9-19 h, So-Th | Invest (₪50); Ask what the app does | coffee, invest |
| `first_day` | First day | cafe food; 9-23 h | Help to pick it up; Give a tip (₪20) | crash, help, tip |
| `wrong_food` | Baked sushi | door; 12-24 h | Check the address; Buy the schnitzel (₪40) | dinner, sold |
| `interview` | A quiet study | bench; 9-18 h, So-Th, dry | Step into the picture and recommend; Ask if the bench is free | penguins, reference, bench |
| `tour_guide` | The first traffic jam | square pavement; 9-18 h, dry | Confirm the story | local, source |
| `parking_flat` | A flat with sky | kerb pavement; 9-19 h, not Sa, dry, 2026 | Say that it is taken; Mention that it is a city parking space | taken, tenant, rival |
| `busker_duel` | My corner | square pavement; 10-1 h, dry | Suggest that they play together; Give a coin (₪10) | duet |
| `faint` | The celery fast | pavement square; 9-20 h, dry | Buy him a sweet drink (₪12); Call an ambulance; reacts to: film | fed, healed, sweet |
| `purse_left` | The knee has retired | bench; 8-23 h, dry | Give the wallet back; reacts to: back | back, gone, returned, stolen |
| `bag_snatcher` | Nothing but chargers | pavement stop; 9-4 h | Give the bag back; Stand in his way; Call the police; reacts to: back; can be brought down | chargers, caught, stolen |
| `bus_fare` | The train to Haifa | stop pavement; 8-24 h | Give her twenty (₪20); Ask where he really needs to go (₪35) | lent, paid, bed |
| `keys_drain` | A magnet in the pocket | kerb; 8-1 h | Suggest chewing gum on a shoelace; Suggest a locksmith | archive, gum, climbed |
| `locked_out` | The man with the trombone | door; 6-1 h | Ring every bell; Vouch that he lives here | trombone, buzz |
| `fender` | Filming each other | car; 8-24 h | Say that the scratch is old; reacts to: film | again, witness, pose |
| `lost_grandpa` | Row seven | bench; 9-22 h, dry | Say that he does not look lost; Bring them popcorn (₪15) | cinema |
| `birthday` | Surprise | cafe pavement square; 17-1 h | Sing for him; Say that it was all planned | birthday, sung, slice |
| `stranger_dance` | The battery died | square pavement; 10-4 h | Join in; reacts to: dance | two, party |
| `soldier_home` | Not until Friday | door; 8-23 h | Help with the bag; Offer to film the moment; reacts to: film | home, filmed, schnitzel |
| `got_flat` | With a window | pavement door; 9-22 h, 2026 | Ask where they are going to sleep; Give money for a plant (₪30) | window, shelf, plant |
| `found_cat` | That is not Miki | pavement door; 7-1 h | Open a tin of tuna (₪9); Insist that it is Miki | adopted, tuna, miki |
| `old_couple` | Our song | square pavement; 16-24 h, dry | Ask what their secret is; Hum them a tune; reacts to: film | song |
| `lottery` | The machine beeped | shop (kiosk grocery market); 8-22 h, not Sa | Congratulate and bring luck | falafel, number |
| `driving_test` | Tuesdays | car kerb; 8-17 h, So-Th | Ask for a lift; Ask about parking | tuesday, lift, holon |
| `piano_rope` | Two hundred and eighty kilos | door; 8-18 h, So-Th, dry | Shout "Watch out!"; Pull the rope with them | view, fall, inside |
| `dress_bus` | A green wedding | stop; 14-19 h, So-Th | Pay for their taxi (₪60); Congratulate the bride | rabbi, taxi |
| `air_guitar` | Case sold separately | square pavement; 10-2 h, dry | Buy the guitar (₪50); Apologise for stepping on it | browse, sold, blues |
| `film_shoot` | I never loved hummus | square pavement; 8-24 h, dry | answer when asked | wrap, paid, star |
| `statue` | The statue is ringing | square pavement; 10-22 h, dry | Put a coin in the hat (₪10); Out-stand him | mum, coin, duel |
| `blender_deal` | Four speeds | pavement square; 17-4 h | Ask whether everything is all right; Offer more (₪150); reacts to: police | deal, light, sold, raid |
| `queue_nothing` | This queue is moving | shop door; 9-21 h, not Sa | Spread a rumour; Say that there is nothing here | wife, rumour, closed |
| `assistant` | I added context | bench pavement stop; 9-2 h, 2026 | Suggest that he calls her; Ask what she thinks of you | running, call, roast |
| `split_family` | The same sandwich | pavement square; rally | Ask who is right; reacts to: film | rice, photo |
| `kiss_crowd` | Both called Noam | pavement square; rally | Cheer them on; reacts to: film | kiss |
| `lost_phone` | An excellent torch | pavement square; rally | Say where the phone is; Ring the lost phone | torch, told, rang |
| `wrong_rally` | The corn is neutral | pavement square; rally | Say that the band is about to come on; Say that the concert is across town | corn, band, across |
| `drum_tired` | One in your heart | pavement door; rally | Suggest a deal: till eleven, then tea; Suggest that she has a go | heart, tea, drummer |
| `flag_tangle` | Straight ahead. Together. | square pavement; rally | Offer scissors; Suggest that both turn with their eyes shut | light, agreed, secret |
| `water_seller` | The thirsty side | pavement square; rally | Buy water (₪8); Ask who buys more | thirsty, bought, wise |
| `short_speech` | Ninety seconds | pavement door square; rally | Advise her to speak to one person; Applaud | short, one |
