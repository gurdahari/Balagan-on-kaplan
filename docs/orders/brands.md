# Order: real brands everywhere (30 Dec 2026, 22:30 UTC) for `today` (data), `look` (shop fronts), `things` (things), `town` (vehicles), `people` (clothes), `rooms` and `center` (inside)
The owner, after playing: "Real shops and real logos are missing, for example McDonald's in the London Ministore", "bars and restaurants that exist, for example GDB", "the courier has no Wolt logo, the branding of things does not exist at all", "10bis and all of these must be taken from the internet", "these are only examples, there are a million more things".
The game is private and earns nothing; `BRANDS.real` in game/data/brands.js switches everything back to invented names if that ever changes. CREDITS: "All trademarks belong to their owners; no connection, no endorsement."

## Data (today)
`tools/map/brands.tsv` -> `game/data/brands.js`: id, he, en, colours, kind of sign (box, letters, blade, awning, neon, door sticker), logo (place in the atlas), proportion, inside colours, `plain` (invented name for the switch), source of the logo, checked on. Atlas `game/assets/tex/brands.webp` + `brands.json`, first 2048 x 2048, under 1.5 MB, every logo at least 200 px wide, white one-colour version where the sign needs it.
Where logos come from: 1. `$S/brands/npm/package/icons/*.svg` (simple-icons, CC0, 3,480 international brands: McDonald's, Burger King, Zara, H&M, Nike, adidas, Coca-Cola ...); 2. he.wikipedia.org pages of Israeli companies: picture of the info box, width 250 (other widths are refused); 3. Commons; 4. the brand's own page as WebSearch describes it: then draw the word with the nearest free font and the right colours and note `drawn`. Wikimedia answers with 429 when asked too fast: all helpers together at most one request every 3 seconds, no api.php, ten minutes of pause after a 429. `$S/brands/svg.mjs` draws SVG files to PNG with the browser that is here.
$S/brands holds wolt.svg (npm/n8n/package/dist/nodes/WoltClient) and 10bis already.

## Shop fronts (look)
A person from Tel Aviv recognises the shop from the other side of the street, by day and at night: right sign (light box, raised letters with light behind them, blade sign across the pavement, printed awning, neon), right colours of the front, window film, opening hours and stickers on the door, posters in the window, sandwich board, bins and chairs of the brand. Signs come from `brands.js` by the brand id of the place; real single places without a brand get their real name in lettering that fits their real sign (today notes colour and kind). Nothing at a place where it is not in reality. First: McDonald's and the sign of the London Ministore, GDB, then Ibn Gabirol, Dizengoff, King George, Kaplan, HaArbaa. At most four more draw calls near; sharp from 5 m, readable from 40 m.

## Things (things)
Couriers' bags and jackets (Wolt, 10bis), rented scooters and bicycles (Lime, Bird ... who has a licence in December 2026), buses (Dan ...), light rail, taxis with app stickers, shared cars, delivery vans, police and ambulance as they are, bottles, cans, snacks, cups with the name of the chain, umbrellas, freezers, fridges, lottery kiosks, cash machines, bus stop posters, billboards, shopping bags.

## Limits
No political, shameful, sexual or criminal scene tied to a brand; law firms and single doctors keep invented names; adult shops are left out; no logo of a party or of a real person.
