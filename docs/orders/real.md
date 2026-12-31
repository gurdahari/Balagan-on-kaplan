# Order "real": every shop is the real one (31 Dec 2026, 04:25 UTC). Goes before everything else

What the owner said this morning after playing (translated): "In the Center there are shops that exist, and again you invent names!" - "Not only there: real logos in all of Tel Aviv. **Everything has to be identical, this is the most important thing.**" - "GDB is not next to McDonald's. Why don't you look at pictures where exactly it is and build it one to one? This is only an example, all shops and places. Your helper just wings it." - "GDB is hamburgers." - "**Every shop or restaurant looks different as a building.** Not each single one, but relatively many, at least the best known ones of Tel Aviv."

## Four things have to be true of a business
| | what | where it is written |
|---|---|---|
| 1 | it exists today, under this name | `tools/map/places_list.tsv`, `malls.tsv` (source, date) |
| 2 | it stands where it really stands | address and metres from the source, not from memory |
| 3 | its board carries its real logo | `tools/signs/logos.tsv` -> sheets `game/assets/tex/logos_*.webp` |
| 4 | its front looks like the real front | known places: a recipe in `game/data/places/*.js`; the others: one of many kinds of front that suits the trade |

**Nothing from memory, nothing "in the style of".** Whoever writes a colour, a sign or a window has looked at a picture or a description of that place and writes the source down (`src`, `seen`, `sure`: photo, text or trade). When nothing can be found: the real name in plain letters on a plain board (`sure:'trade'`), no made-up logo.

## Sources
The network of the environment is **open to all public sites since 31 Dec 04:02 UTC** (approved by the owner). `curl` works; the WebFetch tool still has the old list, so use `curl` + the Read tool for pictures. Generic client only: no names, no e-mail, no project name. A few requests at a time, robots.txt first, a refusal (403, captcha) is final: never get around it.
- **Open and good:** `wolt.com` and its public records (name, address, metres, logo, hours: already collected, see below) · **`eatintlv.com/listing/<name>/`** (guide with about 1,600 places: address, hours, a picture each; pictures on `cdn.eatintlv.com`, at least ten seconds between two of them, only of places we build) · **`www.gillespudlowski.com`** (food critic, 376 articles on Tel Aviv, about a hundred of 2026, most with a picture of the front) · `wanderlog.com/place/details/...` (text only) · `www.atly.com/location/<Name>.md` (how a place feels, hours, address) · the places' own sites · `www.ynet.co.il`, `xnet.ynet.co.il` (design articles with pictures of the inside and the front), `food.walla.co.il`, `www.globes.co.il`, `www.bvd.co.il`, `www.secrettelaviv.com`, `www.telavivian.com`, `www.rest.co.il`, `www.dizengof-center.co.il`, `media.getmood.io` · architects' pages (dezeen, archdaily, behance) through a web search.
- **Closed, do not ask:** Google Maps and Street View by program (their rules forbid collecting), Facebook, Instagram, Wikimedia, foursquare.com (login since December 2026), www.mako.co.il (block page), hashulchan.co.il, spottedbylocals.com, mucca.com, restaurantguru.com, easy.co.il, timeout.co.il, israelhayom.co.il, tripadvisor.com, haaretz.co.il, saloona.co.il, www.calcalist.co.il, www.flickr.com, itin-dev.wanderlogstatic.com (pictures of wanderlog: its robots.txt forbids programs; the coordinator had looked at three of them before reading it, they are deleted).
- Pictures of places are **only looked at**: they stay in `$S/agents/<you>/real/`, never in the repo, never in the game. Logos go into the game as small cells of a sheet; trademarks belong to their owners (CREDITS).

Already there (`R=$S/agents/main/real`, `DC=$S/agents/main/dc`):
- `$R/wolt/area_all.json`: 604 businesses inside our map with name, address, metres (x east, y north, our origin), kind, hours, address of the logo (358) and of a picture.
- `$DC/list.json` + `$DC/img/`: the Center's own list, 284 shops with building, floor and category, 258 pictures (nearly all are logos, about twelve are photos of the shop: use those for the front).

## The recipe of a front (`game/data/places/<street>.js`)
One entry per place. Metres; x = from the middle of the front, positive to the right **seen from the street**; y = from the pavement. The builder (`game/js/world/places.js`, helper `look`) turns it into geometry of the quarter, without extra draw calls; it fits the recipe to the width the house gives it.
```js
gdb: { he:['GDB'], en:['GDB','GDB Burger'], src:['https://...'], seen:'2026-12-31', sure:'photo', w:6.4,
  skin:['paint','#141414'],                       // wall of the ground floor: plaster paint tile brick wood metal concrete stone marble mosaic glass; colour; {g:'#joint', s:.10}
  base:['#101010',.2],                            // plinth: colour, height
  open:[ { t:'hatch', x:-.8, w:3.2, y:1.0, h:1.5, frame:'#0c0c0c', bar:['steel',.40] },     // serving window with a counter
         { t:'door', x:2.1, w:.95, h:2.3, frame:'#0c0c0c', leaf:'glass' },                  // leaf glass wood metal none; double:1; grid:[columns,rows]
         { t:'window', x:0, w:2, y:.5, h:2, frame:'#222', grid:[3,4], arch:0, film:'#..', fold:0 } ],   // fold:1 = folded open to the street
  sign:{ t:'painted', x:0, y:2.7, w:6, h:.5, board:'#141414', ink:'#ffffff', logo:'gdb', text:'WE LIKE YOU, TOO', font:'gveret', repeat:1 },   // box letters halo panel neon painted none; several: [ ... ]
  blade:{ x:3, y:2.6, w:.6, h:.6, board:'#111', logo:'gdb' },
  awning:{ t:'drop', x:0, w:6, y:2.6, d:1.4, c:'#141414', stripes:null, text:null },           // drop box round
  lamps:[ ['string',-2.8,2.55,2.8] , ['goose',0,3.0,'#ffd9a0'] ],                             // string (x0,y,x1) goose globe spot tube lantern
  deck:{ w:6, d:1.8, c:'#7a5a3c' }, rail:null,
  out:[ ['table',-2,2.2,0,'#2a211b'], ['chair',-2.6,2.2,90,'#6b5140'], ['menu',2.6,.4,0] ],    // stool table hightable chair bench sofa planter tree chalk menu crate barrel heater umbrella rope fridge rack bike: x, metres out, turn, colour
  wall:[ ['menu',1.2,1.2,.6,.9,'#111','text'] ],                                              // menu poster mirror shelf mural clock fan pipe vine tiles meat bottles: x y w h colour text
  in:{ floor:['tile','#3a3a3a'], wall:'#1a1a1a', counter:'steel', light:'warm', what:['open kitchen','steel trays on the counter'] } }
```
Leave out what does not exist there; do not fill a front with things nobody has seen. Real corner places have a second side: `side:{...}` with the same words.

## Who does what
- **today**: the register. All businesses of the map against Wolt's list and the own sites: existence, name, address, metres, no doubles; missing ones added; a logo file for each (`tools/signs/logos.tsv`: key, he, en, picture or address, source, date). Then a table with the coverage per street.
- **center**: every shop of the Center like the Center's own list: names, floor, building; logos on all boards; the twelve shop photos.
- **main (coordinator)**: sheets of logos (`tools/signs/sheet.py`), drawing them (`signs.js`).
- **look**: the builder of fronts and many more kinds of ordinary fronts, so that neighbours do not look alike; the arcades of Ibn Gabirol belong to it: real fronts there stand in the shade behind pillars.
- **gabirol / dizengoff / east** (three new posts): pictures and recipes of the best known places, about twenty each. *gabirol* = Ibn Gabirol from Marmorek to Rabin Square and City Garden; *dizengoff* = Dizengoff, the square, King George, Bograshov, Frishman, Sheinkin; *east* = HaArba'a, Carlebach, HaHashmonaim, Begin, Habima, Rothschild, Marmorek, Weizmann, Sarona.
- **rooms**: the inside of the same places after the recipes' `in`.
Everybody else goes on, but whoever meets an invented name, logo or company replaces it.
