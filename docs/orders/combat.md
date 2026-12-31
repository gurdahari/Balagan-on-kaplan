# combat: accidents, injuries of every kind, help that comes (30 Dec, 13:15)

The owner, today: "There are bugs where cars start flying into the air for no reason. There may be an accident now and then, and then an ambulance comes and all that." And: "Also kinds of injuries in a very broad and very random way, so almost every injury that is physically possible." And: "Their physical space of actions has to be very big: climbing, crawling, kinds of blows, everything, and different movement for different characters."

Read `docs/SENSE.md` first (new, the general rule), then your own handover. Merge `origin/main`. The flying cars are repaired by `main` (`Cars.fits`, `seat`, `tame`: a car takes over speed only from its engine, a slope or whoever hits it); keep that when you touch cars.

## 1. Injuries (`js/combat/injury.js`, `game/data/injuries.js`)
Nothing is chosen from a list by chance: an injury **follows from the hit**: which body part (you know the zone, for falls the ragdoll part that touches first), how (blunt, edge, point, fall, crushed, twisted, heat, glass, smoke, tear gas, water cannon, electric, animal), how hard (impulse in N·s, height of the fall, speed of the car), against what (kerb, bonnet, window, asphalt, water), clothing and helmet, age. Chance only spreads the thresholds of a person.
* About 40 kinds as data rows `{ part, how, from, to, he, en, shows, heals, needs }`: bruise, graze, cut lip, nosebleed, black eye, tooth out, concussion, broken nose, jaw, collarbone, rib, wrist, finger, arm, sprained ankle, twisted knee, broken leg, torn muscle, back pain, wind knocked out, burn, glass splinters, stab, graze shot, shot, ringing ears, tear gas eyes, faint, heat stroke, electric shock, dog bite, panic attack, heart trouble of an older man at the rally ...
* What it does: limp left or right, cannot run, holds the arm, holds the ribs, bent over, hops on one leg, sits on the kerb, crawls, lies and lifts a hand, sees double (player: picture swims), hears muffled (player: sound dull), drops what is held, cannot climb or strike with that arm. Several at once add up. They last: a limp stays the evening, a bandage or a sling stays on.
* What one sees: stain on the clothes at that place, plaster, bandage, sling, crutch, ice pack, neck collar. **Never gore**: no open wounds, no severed parts, no close-up.
* The player has the same injuries: a small figure in the corner shows where, and treatment changes it: pharmacy (SuperPharm-like, invented name), first-aid kit from a car, a passer-by who is a nurse, ambulance, hospital. Painkillers hide the limp for ten minutes.
* Tell the minds: `g.emit('event', { kind:'injury', ... })` with part and kind, so that friends kneel, somebody calls 101, somebody films, somebody faints.

## 2. Accidents
* Every ten to twenty minutes of play, never next to a mission, an accident **from a cause**: a driver on the phone, somebody runs a red light, a scooter against the flow, a door opens into a bicycle, oil or rain on the road, a taxi stops suddenly, a delivery rider between two buses, an old driver mixes up the pedals and ends in a shop front (ask `damage` rows), a cat runs across. The cause is a wish or a delay of the driver in `cars.js` (`town` owns it, a few lines are fine), the rest is physics: no scripted crash.
* After it: both get out, look at the damage, shout or ask "are you all right", photograph plates and papers, warning triangle and yellow vest, somebody directs the traffic, a jam builds up behind, hooting, onlookers, somebody says he saw everything. Small ones end with an exchange of numbers. Hurt people: injuries from 1, bystanders help, 101.
* **Who comes, by what happened:** ambulance (you have the crew), motorbike medic first within a minute (invented volunteer service), intensive-care van for bad ones, police car and officer who takes statements and a breath test, fire engine with a hydraulic tool when a door does not open or something burns, tow truck that really takes the car away, street sweeper for glass and oil. Sirens and right of way: cars pull over, people look.
* A crash of the player is the same: exchange numbers, pay, argue, or drive off (heat, witnesses with the plate, the insurance rings later).

## 3. Body
* Player and anybody whose body can: **climb** (wall up to 2.4 m, fence, car roof, kiosk, container, scaffold, ladder, big ficus, low roof, balcony by a drainpipe), hang and shuffle, drop and roll, **vault** barriers, benches and bonnets, slide over a bonnet, **crawl** and lie flat (under a barrier, a parked lorry, a shutter half down), squeeze through a gap, balance on a wall, swing from a branch, swim later with the sea. E or jump does the obvious one; no new keys on the phone.
* **Blows**: slap, backhand, jab, hook, uppercut, elbow, knee, low kick, front kick, headbutt, push with both hands, trip, tackle, grab the collar, arm lock, throw over the hip, choke hold broken off, bite, kick from the ground, blow with a bag, a helmet, a flag pole, a tray, a baguette. Who does what depends on the person: trained (krav maga, boxing), drunk, afraid, old, heavy, small and quick, somebody who only pushes and shouts. Data row per style in `game/data/fighters.js`.
* The motions themselves come from `people` (`docs/MOTIONS.md`, same day): order there what is missing, use a mix of existing clips until it exists. Test the feeling with the physics first.

Steps and pushes: first 1 and 2 together with a script `tools/test/crash.mjs` (30 accidents from different causes in fast motion: who was hurt where, who came, did the street become free again, did anything leave the ground without reason), then 3. Report after each. Texts as `LINES` in `game/data/dialogue/crash.js` (about 250: drivers, medics, police, witnesses, callers on 101).

## 4. Physics of blows, compared with what is known of GTA 6 and Red Dead 2 (30 Dec, 22:15)
Known of them: hold block and timed parry, grapples and throws that use the surroundings, tackle, stamina, and bodies that balance, stagger, brace a fall and hold on to things. Order = what a player notices first.
1. Balance lost and won back, steps made where the weight goes: **have** since 30 Dec (`balance.js`; before: a clip of staggering).
2. Falling with muscles: arms go to the ground, head tucked in, knees bend; on the ground a hand on the sore place: **have** (`ragdoll.js`, `tone`); before: a sack.
3. A push goes on after the hit: wall, car, bench, bin, table, kerb, somebody behind each answer differently: **have** (`Balance.wall`, `crowd`, `lift`; `Combat.slammed`).
4. Hands that catch hold of a wall or a car before the body does: **have** (`Balance.pose`).
5. Weight, speed and tiredness of the one who strikes are in the blow: **have** (`Combat.weight`).
6. Grab the collar, drag, knee, headbutt, throw over leg or hip, into the wall, arm lock, break free, tackle: **have** (`grip.js`).
7. The part that was hit gives way while the rest goes on (springs on seven bones, a kicked leg flies away): **have**.
8. Legs that go weak after a hit to the head, longer for the tired, old, drunk: **have** (`tone`, `able`).
9. Guard, timed counter, dodge in four directions, hits measured with the real fist: have since 29 Dec.
10. Injury follows from place and force, hand on it, limp, stains, bruises: have (`injury.js`, `marks.js`).
11. Slow coming to after a knock-out: turns the head, sits up, holds the head, walks off swaying: *missing*.
12. Dust and dirt of the street on the clothes after a fall: *missing* (`marks.js` can paint it, nobody asks for it).
13. Tiredness that shows: slower blows, hands on the knees after the fight: *partly* (`stam` weakens blows and steps).
14. Shop window gives way to a body: *missing* until `damage` is joined (the call is there).
15. A friend who catches somebody who falls: *partly* (he takes a part of the push).
16. Things at hand in a hold (bottle, chair): *missing*. 17. Fight on stairs: *missing*, stairs count as kerbs.
18. Choke hold and bite: left out on purpose.
