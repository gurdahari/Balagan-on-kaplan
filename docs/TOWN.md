# How many people, where and when

`game/data/rhythm.js` holds the rhythm of the city as numbers, `game/js/town/` makes people and cars out of it. Change numbers there, not in the code.

## The data
- **AREAS**: 47 places (streets as a line with a width, squares and buildings as a point with a radius). Each has a character and a factor; a second character can be mixed in (`add`). A street nobody has described gets its character from what stands round it (`PLAIN`: bars and restaurants, shops, offices, else a street where people live), so new quarters work without a new row.
- **KINDS**: 15 characters. One string of 24 signs (0-9 a-z = 0-35) for people walking, standing, sitting and for moving cars, for Sunday to Wednesday, Thursday, Friday and Shabbat. The days are days of the calendar: one in the morning on a Friday is the end of Thursday evening. The signs are levels; `GROW` in `js/town/rhythm.js` turns them into persons on 100 m of pavement and cars on 200 m of one lane, faster than linear, so that a quiet street is really empty.
- **COMMON** times **SHARE**: runners, dogs, bicycles, scooters, delivery riders, taxis, buses, the free weekend lines.
- **WHO**, **TYPES**, **GOALS**: who walks there at which hour, how these people look and walk, with whom, and where they go (real doors: 1,089 shops, 3,343 houses, 109 synagogues, stations, stops, parks), with opening hours.
- **TABLES**: how many tables are taken in bars, cafes and restaurants by weekday and hour (inside and outside; `Dining.busy` asks here).
- **WHEELS**: which vehicles drive when: vans and lorries before the shops open, no buses on Shabbat, shared taxis also then, riders in the evening.
- **DAYS**: what makes one Monday different from the next: every place is a little fuller or emptier, one or two are full for no reason one could name, evenings of football, people on their way to the rally of the diary (`game.rally.cal`) and home from it. Drawn from the number of the day in the diary, so a day stays the same when one loads the game again.
- **MODS**: rain, rocket alarm, football evening, holiday, rally, summer and winter. **SUNDAY**, **THURSDAY**: late people with coffee, soldiers going back and coming home.
- **LEVELS**: how many of them a quality level can carry.

## The engine
`rhythm.js` reads the rows and knows the area of every place. `ways.js` has the pavements as tables: free lanes of every stretch and the shortest way from everywhere to a goal, worked out in small portions. `goals.js` keeps some goals of every kind round the player. `town.js` counts per cell of 64 m (near the player as many as the row says, further out what the budget of the level leaves), sends people and takes them away where nobody looks (or through a door), and gives each of them one of three stages:
1. a picture that moves by itself on the graphics card (`crowd/far.js`), beyond `LEVELS.pic` metres,
2. a light figure (the body of `bodies.js`, without a mind),
3. a whole person of `people.js` with a life of his own, for the nearest, as many as `people.cap` allows.

It is the same `Person` object in all three, so clothes, step and way stay. Who belongs together (`data/company.js`, TIES) walks, waits, crosses, sits and changes stage together. `people.js` does not send walkers or guests of its own any more while the town is on (`g.town.on = false` brings the old way back). `cars.js` asks `g.town.lanes(p)` how many cars belong on the streets round the player, which street the next one gets and what it is.

For others:
- `g.town.rhythm.live.match / after / alarm / holiday` may be set to 1 or 0 by an event; the numbers follow within two seconds.
- `g.town.rhythm.v.walk[g.town.rhythm.area(x, z)]` = people on 100 m of pavement there now, `.pick(area, Math.random())` = what kind of person.
- `g.town.fresh()` after a jump of place or time (it notices jumps by itself), `g.town.tell(150)` = numbers for a test.
- A light person has `p.tw`; whoever needs a whole one near a place takes `g.people.list` as before, everybody within about 25 m is in it.
- `node tools/test/town.mjs <port>` prints the table of six places at eight times.

## Where the numbers come from
Measured or published:
- Municipal map layers, read by number only: stations of the red line (423), weekend bus lines and stops (992, 993), taxi ranks (691), loading bays (450), traffic jams of a Wednesday at 09:15 (892), bus stops (956), bus lanes (611), cycle paths (577). Credit: Tel Aviv-Yafo municipality.
- Speed on the Ayalon in the rush hour 14 km/h: [Globes](https://en.globes.co.il/en/article-average-peak-hour-speed-on-ayalon-highway-down-to-14-kmh-1001525275). Tel Aviv among the most congested cities, HaShalom interchange and Dizengoff among the worst places: [Algemeiner](https://www.algemeiner.com/?p=460897).
- Weekend lines: Friday from about 17:00-18:00 to 01:00-02:00, Saturday 09:30 to 18:00-19:00: [Time Out, 2024](https://timeout.co.il/%D7%A0%D7%A2%D7%99%D7%9D-%D7%91%D7%A1%D7%95%D7%A4%D7%A9-2903/). The light rail does not run on Shabbat and starts again after it: [Globes](https://www.globes.co.il/news/article.aspx?did=1001454372).
- Thursday, Friday and Saturday are the big nights, weekday nights are quieter: [Frommer's](https://www.frommers.com/destinations/tel-aviv/nightlife/overview). Clubs fill after two: [World Travel Guide](https://worldtravelguide.net/guides/middle-east/israel/tel-aviv/nightlife).
- Ibn Gabirol near the square is one of the most crowded stretches: [Time Out](https://timeout.co.il/%D7%90%D7%91%D7%9F-%D7%92%D7%91%D7%99%D7%A8%D7%95%D7%9C-%D7%94%D7%95%D7%9C%D7%9B%D7%99-%D7%A8%D7%92%D7%9C/).

Estimated: every curve of people on foot. No counts by hour were found; the site of the municipality and the traffic index could not be reached from here. The numbers follow from flows that are usual for such streets (a full evening on a street of bars: about 1,500 people an hour on each side at 1.2 m/s = 35 on 100 m).

## Traffic lights
| File | What |
|---|---|
| `game/data/signals.js` | seconds of green, green waves (street, speed, direction before and after 13:00), when small junctions sleep, repair times, cameras, fines and their messages |
| `game/js/world/graph.js` `tick`, `signal(l)`, `light(l)`, `man(sig, kind)`, `canWalk(e)` | the controller: what the lamps show, what a driver obeys, what the red and green man show |
| `game/js/world/junctions.js` | from the street net: which crossing obeys which junction and phase (also where the map does not say it), where a second light stands across the junction, offsets of the green waves, junctions with a camera |
| `game/js/world/signals.js` | posts, arms, heads, men, camera boxes; lenses, glow and colour on the road (three draw calls for all lamps); ticking for the blind; `fault(x, z)` after a crash |
| `game/js/town/lights.js` | the player drives through red or much too fast, somebody crosses at red and is told off (`data/dialogue/kerb.js`), light of the next junction on the small map |

A driver stops a metre behind the line, starts a moment after the one before him (seven in a hundred are looking at their phone), scooters pass between the lanes up to the line (`Cars.slip`). `Car.blocked` counts only while the light is green, so the horn comes about two seconds after it.

## Light wheels
`game/js/town/riders.js` with `game/data/riders.js`: couriers of Wolt and 10bis on e-bikes, motor scooters and kick scooters, hired scooters of Lime and Bird (one in six with two on it), bicycles. They are vehicles of `Cars` with `ai:true` and `c.rider`; how many there are says `COMMON` in `data/rhythm.js`, the most by quality `LEVELS.wheels`.
- `side(l, s)`: where one rides on a street, worked out from the ground: cycle path (surface 32) beside it or in the middle of a boulevard, else the edge of the road clear of parked cars.
- Beyond 13 m from the player they glide along the line without a body, nearer they are bodies of the physics like every other vehicle.
- A courier looks for a restaurant on the right side of the street he rides on (`doors`), gets off (`off`: he is a person with `p.job`, the machine stands there and can be taken), waits with his phone, goes in, comes out with the bag, rides on (`on`) and runs up to a house. If the machine is gone he shouts and runs after it (`gone`).

## How the cars drive
`js/actors/cars.js` (the wish: how hard to press which pedal) and `js/actors/drivers.js` (what a driver knows). Every vehicle knows **why** it is slow: `c.why` = `row` (the car ahead in the lane), `light`, `full` (the street behind the crossing is full, so he waits at the line; a share of `TEMPER.box` drives in all the same), `walk` (people on the crossing), `stop` (he stops for somebody), `halt` (closed by people), `way` (something on his line), `first` (somebody else goes first), `guard`; and `c.by` = who is in the way. A row can be followed car by car to the one who is the reason.
- `eyes.guard(c)`: the last look. Where are he and the others in the next second and a half, each on his own line? If they would touch he brakes in time. Whoever is part of a planned accident (`combat/whims.js`) does not look.
- `Cars.shove` with `touch`: whoever has touched the one in front keeps his foot on the brake for a second, so nobody is pushed along the street.
- `eyes.knot(c)`: two who block each other: one of them goes back a little and lets the other one pass. Somebody parked badly or gone away: past it on the other side when nobody comes (`eyes.pass`). Whoever still stands after that and is not seen by anybody is taken away.
- `eyes.asphalt(l)`: a lane that lies half on the pavement (the map is never exact) is moved over to the street, every 3 m; `swerve` adds it to the way round posts.
- Nobody appears in a street so fast that he cannot stop.

## Who stops in the street
`js/town/service.js`, how often: `SERVICE` in `data/traffic.js`. `c.stopAt = { l, s, k, lat, dwell }` is all the driver needs.
- **Buses and shared taxis** pull over to a stop, people get off, those who wait there get on, the bus leaves when nobody else is coming.
- **Taxis** are waved down by somebody at the kerb, or let somebody out.
- **Vans** unload in the second row with hazard lights and somebody who carries boxes to a shop.
- **Drivers who only run into a shop** (`dash`): hazard lights, second row, back with coffee, a bag or flowers on a Friday.

## The temper of the streets
`TEMPER` in `data/traffic.js`: rush hour in the morning and in the afternoon, Friday noon, an evening out, the small hours, Shabbat, the hours before the rally, an ordinary day. How close together the cars are, how fast, how soon somebody sounds his horn, how many stand in the second row, how many look for a place to park, how many drive into a full crossing. The numbers of cars themselves come from the rows of `rhythm.js`. The row in force: `g.town.service.mood`.

## Counting the traffic
`node tools/test/traffic.mjs <port> [--secs=180] [--only=0,3] [--day=2] [--h=14] [--more]` stands at ten junctions and counts real accidents, contacts, pairs that push each other, who stands for more than a minute (and why, car by car), who drives over red, who is in the air. `--more` prints every case with its place.
