# Every building has a life (concept, 30 Dec 2026)

The owner: "one can also enter buildings where people work, for example Nvidia Israel, that is only one example of many ... widen the concept to the broad sense of the example."

So this is not a list of extra rooms. It is one rule for the whole map:

> **Every building has a purpose, everybody in the street has a place they come from and a place they go to, and whatever goes on in there can be watched, joined, disturbed or stolen, with consequences outside.**

Nothing is a dead front any more: a door leads somewhere, or somebody says why not ("only with an appointment, sweetheart").

## Three parts, all of them data
**1. Place** (what the building is) → **2. Role** (who one is there) → **3. Day** (when who does what). The rest is found by the people themselves (`game/data/minds.js`): a layoff at eleven makes a sad person in the café at noon, a quarrel at the bus stop at one and a new face on Kaplan on Saturday. Nobody writes that chain.

```js
// game/data/citylogic.js, one row = one more kind of place in the whole city
office_tech:{ he:'חברת הייטק', in:['tower','office'], hours:[8,20], fri:null, shabbat:false,
  rooms:'lobby lift open meeting kitchen server terrace',            // parts of the room kit
  roles:{ guard:1, desk:1, coder:.6, boss:.05, cleaner:.04, courier:.02, guest:.05 },
  day:[[8.5,'arrive'],[10,'meeting'],[12.7,'lunch'],[16,'cake'],[18.5,'leave']],
  gate:'badge',                                                      // open | queue | badge | appointment | staff | closed
  trouble:['leak','layoff','no_coffee','free_pizza','lift_stuck'],    // happenings that may start here, words of minds.js
  shift:{ he:'לבדוק אפליקציה ליום אחד', pay:220, play:'spot' } },
```
A role says what somebody wears and holds, how they talk, what they earn, where they live and what they do afterwards: `coder:{ holds:'badge laptop', talk:'coder', earns:1100, home:'flat', after:['gym','bar','kaplan'], mind:{ tired:.3, proud:.2 } }`.

## Fields of life and their places
| Field | Places (all of them enterable, order = order of work) |
|---|---|
| **Work at a desk** | high-tech floor, start-up in a flat, co-working, law office, accountants, bank, insurance, advertising agency, architect, call centre, estate office |
| **Work with hands** | workshop, garage, restaurant kitchen, bakery at 4 a.m., laundry, tailor, print shop, storeroom, building site and crane, street cleaning depot, courier hub |
| **News and stage** | newsroom, studio, radio, podcast cellar, theatre from behind, rehearsal room, gallery, cinema, club, recording studio |
| **State and city** | ministry counter, municipal office, court, police station, post, licensing office, welfare, polling station on its day. The military base stays closed: guards only |
| **Health and body** | clinic, emergency room, dentist, pharmacy, laboratory, Pilates, gym, massage, tattoo, hairdresser |
| **Learning** | college lecture hall, language class for new immigrants, driving school, library, coding course, choir. Adults only |
| **Faith and meaning** | synagogue between two towers, church, prayer room, meditation, fortune teller, bar mitzvah hall (the hall, not the party) |
| **Home** | stairwell, flat of a couple, shared flat of four, old lady with forty cats, luxury flat nobody lives in, roof with a hammock, storage cellar, shelter, house committee meeting |
| **Money and trade** | shops, market stall, exchange office, pawn shop, jeweller's back room, supermarket storeroom, auction |
| **On the way** | light rail station, train platform, bus depot, multi-storey car park, petrol station, bicycle repair, taxi office, helipad |
| **Night** | bar, cocktail place behind a fridge door, dance floor, karaoke, kiosk, casino in a flat (raided), bakery with the night shift |
| **Under and above** | machine rooms, sewers, cable shafts, roofs with solar fields, billboards from behind, building cranes, the terrace nobody knows |

## What can be done in every one of them
*Look, talk, buy, work a shift, queue and push in, get past the gate* (appointment, delivery, borrowed badge, staff door, roof), *help, disturb* (alarm, power, coffee machine), *take something, hide, sleep, meet somebody again whom one knows from the street*. After that the place remembers: barred, hired, promoted, sued, or "your usual?".

**Work as play:** every field has at least one shift of two to four minutes with a small skill, a boss with moods, tips, promotion after three good ones, and one absurd day.

## Names
Outside: the name of a business that really sits there, with its real mark where we have one (checked list of helper `today`, `game/data/brands.js`). Inside: real companies too since 31 December (order of the owner, `FIRMS`, `data/tenants.js`), people and events invented; law firms, architects, doctors and the channels of the game's own news keep invented names, and nothing bad is ever told with the name of a company. If the game is ever sold, the names outside change too (`signs` are data).

## Budget
Nothing of an inside is loaded in the street. A tower has two to four floor plans, filled when the lift arrives. At most one inside with up to 30 people at a time. A place nobody has built yet gets a gate with a person and a sentence, so that no door is mute.

## Who does what
- `rooms`: `citylogic.js`, room kit, gates, shifts; first field: work at a desk, then with hands, then state and health.
- `minds`: roles give needs, traits and a day; the place where somebody works is part of what they remember and tell.
- `town`: people come out of these doors in the morning, at noon and in the evening; empty offices on Friday evening, full bars.
- `scenes`, `talk1`, `talk2`: quarrels and joys with a place of work. `missions`: jobs from the shifts. `indoor`: home and restaurants stay there.
- `today`: which businesses, offices and institutions really are at which address in December 2026.
